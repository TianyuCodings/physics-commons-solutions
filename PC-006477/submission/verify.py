#!/usr/bin/env python3
"""
Standalone Verification Script for Physics Commons Problem PC-006477:
"Viability of warm dark matter prompt cusps for explaining compact subhalo heating of GD-1"

Self-contained Python 3 script using ONLY stdlib, numpy, and scipy.
Zero network calls and zero external file reads; runnable from any directory (e.g. /tmp).
Reproduces every benchmark, population diagnostic, baseline Hernquist refit,
self-consistent WDM prompt-cusp + tidal-evolution GD-1 likelihood refit,
joint abundance + internal-structure refit, and systematics table in SOLUTION.md.
"""
import os
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.integrate import simpson
from scipy.optimize import brentq
from scipy.special import lambertw

# =============================================================================
# 0. Embedded Observational Data & Physical Constants
# =============================================================================
# Exact vector-extracted 15-bin intrinsic RV dispersion posteriors P(sigma_vr | D)
# from Fig. 11 of Nibauer et al. (2026, ApJ, arXiv:2510.02247), normalized to unit area.
# Bins: 0 -> phi1 in [-60,-40] deg, 1 -> [-40,-20] deg, 2 -> [-20,0] deg.
FIG11_DATA = {
    ('cut30', 0): (
        np.array([4.9e-05, 0.497761, 0.995473, 1.493185, 1.990897, 2.488609, 2.986321, 3.484033,
                  3.981745, 4.479457, 4.977169, 5.474881, 5.972594, 6.470306, 6.968018, 7.46573]),
        np.array([0.296691, 0.309416, 0.292673, 0.295352, 0.275929, 0.231727, 0.158057, 0.07568,
                  0.042863, 0.021431, 0.006697, 0.00067, 0.00067, 0.00067, 0.00067]),
    ),
    ('cut30', 1): (
        np.array([1.604484, 1.983362, 2.362239, 2.741116, 3.119994, 3.498871, 3.877749, 4.256626,
                  4.635503, 5.014381, 5.393258, 5.772136, 6.151013, 6.529891, 6.908768, 7.287645]),
        np.array([0.024634, 0.04047, 0.069504, 0.097657, 0.112613, 0.193554, 0.250741, 0.372152,
                  0.46717, 0.452213, 0.285932, 0.152204, 0.08622, 0.026394, 0.007918]),
    ),
    ('cut30', 2): (
        np.array([0.00281, 0.56469, 1.126569, 1.688449, 2.250328, 2.812207, 3.374087, 3.935966,
                  4.497846, 5.059725, 5.621604, 6.183484, 6.745363, 7.307243, 7.869122, 8.431001]),
        np.array([0.109751, 0.054579, 0.088987, 0.102632, 0.155431, 0.223654, 0.280013, 0.29959,
                  0.245011, 0.129921, 0.06585, 0.017204, 0.005339, 0.001186, 0.000593]),
    ),
    ('cut15', 0): (
        np.array([0.000119, 0.340684, 0.68125, 1.021816, 1.362381, 1.702947, 2.043512, 2.384078,
                  2.724643, 3.065209, 3.405774, 3.74634, 4.086905, 4.427471, 4.768036, 5.108602]),
        np.array([0.341589, 0.298523, 0.35627, 0.331801, 0.31712, 0.34844, 0.299502, 0.234903,
                  0.179114, 0.109622, 0.051874, 0.040129, 0.013703, 0.009788, 0.003915]),
    ),
    ('cut15', 1): (
        np.array([0.005482, 0.333888, 0.662295, 0.990701, 1.319108, 1.647514, 1.975921, 2.304327,
                  2.632733, 2.96114, 3.289546, 3.617953, 3.946359, 4.274766, 4.603172, 4.931578]),
        np.array([0.163415, 0.15834, 0.173565, 0.219241, 0.19894, 0.311606, 0.353221, 0.402956,
                  0.412091, 0.333936, 0.20097, 0.07714, 0.03248, 0.00609, 0.001015]),
    ),
    ('cut15', 2): (
        np.array([0.003186, 0.436405, 0.869624, 1.302843, 1.736062, 2.169281, 2.6025, 3.035719,
                  3.468938, 3.902157, 4.335376, 4.768595, 5.201814, 5.635033, 6.068252, 6.501471]),
        np.array([0.160812, 0.163889, 0.198514, 0.214672, 0.297001, 0.310082, 0.347784, 0.263916,
                  0.173123, 0.098488, 0.043858, 0.025391, 0.007694, 0.002308, 0.000769]),
    ),
}

G_KPC_MYR = 4.498502151469554e-12      # kpc^3 / (Msun * Myr^2)
G_KPC_KMS = 4.30091727003628e-6        # kpc (km/s)^2 / Msun
KPC_MYR_TO_KMS = 977.7922216807891
KMS_TO_KPC_MYR = 1.0 / KPC_MYR_TO_KMS

# Planck 2018 cosmology (matching Delos 2025 & Nibauer et al. 2026)
H0_PARAM = 0.6736
OMEGA_M = 0.3089
OMEGA_B = 0.04886
OMEGA_L = 1.0 - OMEGA_M
N_S = 0.9665
SIGMA8_TARGET = 0.8102
RHO_CRIT_0 = 2.77536627e11 * H0_PARAM**2 * 1e-9   # Msun / kpc^3
RHO_M_0_KPC = OMEGA_M * RHO_CRIT_0
RHO_M_0_MPC = RHO_M_0_KPC * 1e9

# Gala MilkyWayPotential2022 exact parameters (Smith+15 MN3 + Hernquist bulge/nucleus + NFW halo)
_K_POS = np.array([
    [ 0.0036, -0.0330,  0.1117, -0.1335,  0.1749],
    [-0.0131,  0.1090, -0.3035,  0.2921, -5.7976],
    [-0.0048,  0.0454, -0.1425,  0.1012,  6.7120],
    [-0.0158,  0.0993, -0.2070, -0.7089,  0.6445],
    [-0.0319,  0.1514, -0.1279, -0.9325,  2.6836],
    [-0.0326,  0.1816, -0.2943, -0.6329,  2.3193],
])
_hzR = 0.3 / 2.6
_bhR = -0.033 * _hzR**3 + 0.262 * _hzR**2 + 0.659 * _hzR
_p_mn = _K_POS @ np.array([_bhR**4, _bhR**3, _bhR**2, _bhR, 1.0])
MN3_MS = _p_mn[:3] * 4.7717e10
MN3_AS = _p_mn[3:] * 2.6
MN3_B  = _bhR * 2.6
BULGE_M, BULGE_C = 5.0e9, 1.0
NUCL_M,  NUCL_C  = 1.8142e9, 0.0688867
HALO_M,  HALO_RS = 5.5427e11, 15.626

# Present-day GD-1 progenitor from jnibauer/streamsculptor/data/GD1_prog/GD1_progenitor.npy
GD1_PROG_POS = np.array([-11.884314467132922, 1.6121265209422777, 7.149883147073372])
GD1_PROG_VEL = np.array([-19.086396385998487, -46.824424039081734, -22.13835529046558]) * 4.740470463533348 * KMS_TO_KPC_MYR
GD1_PROG_W0  = np.concatenate([GD1_PROG_POS, GD1_PROG_VEL])

# Astropy v4.0 Galactocentric <-> ICRS <-> Koposov+10 GD-1 (phi1, phi2) frame
_ALPHA_GC = np.deg2rad(266.4051)
_DELTA_GC = np.deg2rad(-28.936175)
_D_GC = 8.122
_Z_SUN = 0.0208
_ETA_GC = np.deg2rad(58.5986320306)
_R1 = np.array([[np.cos(_DELTA_GC), 0, np.sin(_DELTA_GC)], [0, 1, 0], [-np.sin(_DELTA_GC), 0, np.cos(_DELTA_GC)]])
_R2 = np.array([[np.cos(_ALPHA_GC), np.sin(_ALPHA_GC), 0], [-np.sin(_ALPHA_GC), np.cos(_ALPHA_GC), 0], [0, 0, 1]])
_R3 = np.array([[1, 0, 0], [0, np.cos(_ETA_GC), np.sin(_ETA_GC)], [0, -np.sin(_ETA_GC), np.cos(_ETA_GC)]])
_R_GC = _R3 @ (_R1 @ _R2)
_TH_SUN = np.arcsin(_Z_SUN / _D_GC)
_H_GC = np.array([[np.cos(_TH_SUN), 0, np.sin(_TH_SUN)], [0, 1, 0], [-np.sin(_TH_SUN), 0, np.cos(_TH_SUN)]])
_M_GC_TO_ICRS = _R_GC.T @ _H_GC.T
_R_GD1 = np.array([
    [-0.4776303088, -0.1738432154,  0.8611897727],
    [ 0.5108445890, -0.8524449229,  0.1112450420],
    [ 0.7147776536,  0.4930681392,  0.4959603976],
])
_SUN_OFFSET_ICRS = _R_GC.T @ np.array([_D_GC, 0.0, 0.0])
PERMS6 = [(0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0)]

def eval_bin_likelihood(sig_arr, cut='cut30', bin_idx=0):
    """P(D_i | sigma_i) propto P(sigma_i | D_i) / N_+(sigma_i; 0, 10 km/s)."""
    edges, heights = FIG11_DATA[(cut, bin_idx)]
    idx = np.searchsorted(edges, sig_arr, side='right') - 1
    in_b = (idx >= 0) & (idx < len(heights))
    p_post = np.where(in_b, heights[np.clip(idx, 0, len(heights) - 1)], 0.0)
    prior = np.exp(-0.5 * (sig_arr / 10.0)**2)
    return p_post / np.maximum(prior, 1e-12)

def gc_to_gd1_obs(pos_gc, vel_gc):
    q_icrs = pos_gc @ _M_GC_TO_ICRS.T + _SUN_OFFSET_ICRS
    d = np.linalg.norm(q_icrs, axis=-1)
    u_icrs = q_icrs / d[..., None]
    svec = u_icrs @ _R_GD1.T
    phi1 = np.rad2deg(np.arctan2(svec[..., 1], svec[..., 0]))
    phi2 = np.rad2deg(np.arcsin(np.clip(svec[..., 2], -1.0, 1.0)))
    u_gc = u_icrs @ _M_GC_TO_ICRS
    v_gsr = np.sum(vel_gc * u_gc, axis=-1) * KPC_MYR_TO_KMS
    return phi1, phi2, v_gsr, d

def mw2022_acc_vec(pos):
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    R2 = x*x + y*y
    r2 = R2 + z*z
    r = np.sqrt(r2)
    ax = np.zeros_like(x); ay = np.zeros_like(y); az = np.zeros_like(z)
    zb = np.sqrt(z*z + MN3_B*MN3_B)
    for mi, ai in zip(MN3_MS, MN3_AS):
        s = ai + zb
        fac = -G_KPC_MYR * mi / (R2 + s*s)**1.5
        ax += fac * x; ay += fac * y; az += fac * z * (s / zb)
    for mi, ci in [(BULGE_M, BULGE_C), (NUCL_M, NUCL_C)]:
        fac = -G_KPC_MYR * mi / (r * (r + ci)**2)
        ax += fac * x; ay += fac * y; az += fac * z
    u = r / HALO_RS
    dphi = G_KPC_MYR * HALO_M * (np.log1p(u) - u / (1.0 + u)) / (r2 * r)
    ax -= dphi * x; ay -= dphi * y; az -= dphi * z
    return np.stack([ax, ay, az], axis=-1)

def mw2022_tidal_tensor_vec(pos):
    N = pos.shape[0]
    J = np.zeros((N, 3, 3))
    eps = 1e-4
    for j in range(3):
        p_p = pos.copy(); p_p[:, j] += eps
        p_m = pos.copy(); p_m[:, j] -= eps
        J[:, :, j] = (mw2022_acc_vec(p_p) - mw2022_acc_vec(p_m)) / (2.0 * eps)
    return 0.5 * (J + np.swapaxes(J, 1, 2))

def hernquist_M2D_scalar(b, M, rs):
    s = b / rs
    out = np.empty_like(s)
    m1 = s < 1.0 - 1e-6
    m2 = s > 1.0 + 1e-6
    m3 = ~(m1 | m2)
    s1 = s[m1]
    out[m1] = M * s1*s1 * (1.0 - np.arccosh(1.0 / s1) / np.sqrt(1.0 - s1*s1)) / (s1*s1 - 1.0)
    s2 = s[m2]
    out[m2] = M * s2*s2 * (1.0 - np.arccos(1.0 / s2) / np.sqrt(s2*s2 - 1.0)) / (s2*s2 - 1.0)
    out[m3] = M / 3.0
    return out

# =============================================================================
# 1. Cosmology, WDM Power Spectrum & Delos (2025) Cusp-Halo Relation
# =============================================================================
def growth_D(a):
    a = np.asarray(a, dtype=float)
    def _single(av):
        t = np.linspace(0.0, av, 160)
        t[0] = 1e-12
        E = np.sqrt(OMEGA_M / t**3 + OMEGA_L)
        return 2.5 * OMEGA_M * np.sqrt(OMEGA_M / av**3 + OMEGA_L) * simpson(1.0 / (t * E)**3, x=t)
    if a.ndim == 0:
        return float(_single(float(a)))
    return np.array([_single(float(x)) for x in a])

D_Z0 = growth_D(1.0)
_A_COSMO = np.geomspace(1e-4, 1.0, 500)
_D_COSMO = growth_D(_A_COSMO) / D_Z0
_LNA_COSMO = np.log(_A_COSMO)
_LND_COSMO = np.log(_D_COSMO)

def transfer_eh98(k_mpc, omh2, fb):
    s = 44.5 * np.log(9.83 / omh2) / np.sqrt(1.0 + 10.0 * (fb * omh2)**0.75)
    alpha_G = 1.0 - 0.328 * np.log(431.0 * omh2) * fb + 0.38 * np.log(22.3 * omh2) * fb**2
    gamma_eff = omh2 * (alpha_G + (1.0 - alpha_G) / (1.0 + (0.43 * k_mpc * s)**4))
    q = k_mpc * (2.7255 / 2.7)**2 / gamma_eff
    L0 = np.log(2.0 * np.e + 1.8 * q)
    C0 = 14.2 + 731.0 / (1.0 + 62.5 * q)
    return L0 / (L0 + C0 * q**2)

def lookback_time_myr(z):
    if z <= 0.0:
        return 0.0
    H0_myr = (100.0 * H0_PARAM / 1e3) / KPC_MYR_TO_KMS
    zg = np.linspace(0.0, z, 150)
    Ez = np.sqrt(OMEGA_M * (1.0 + zg)**3 + OMEGA_L)
    return float(simpson(1.0 / ((1.0 + zg) * Ez), x=zg) / H0_myr)

class ThermalWDM:
    """Vogel & Abazajian (2023) [or Viel+05] spin-1/2 thermal WDM + Delos (2025) cusp-halo relation."""
    def __init__(self, m_keV, tf_model='VA23'):
        self.m_keV = float(m_keV)
        self.tf_model = tf_model
        omega_X = (OMEGA_M - OMEGA_B) * H0_PARAM**2
        if np.isinf(self.m_keV):
            self.alpha = 0.0; self.nu = 1.049; self.khm = np.inf; self.Mhm = 0.0
            self.s0_z0 = np.inf; self.s2_z0 = np.inf
            return
        if tf_model == 'VA23':
            self.nu = 1.049
            alpha_h = 0.0437 * (self.m_keV)**(-1.188) * (omega_X / 0.12)**0.2463 * (H0_PARAM / 0.6736)**2.012
            self.alpha = alpha_h / H0_PARAM
        elif tf_model == 'V05':
            self.nu = 1.12
            self.alpha = 0.070 * (self.m_keV)**(-1.11) * (omega_X / 0.1225)**0.11
        else:
            raise ValueError(tf_model)
        self.khm = (2.0**(self.nu / 5.0) - 1.0)**(1.0 / (2.0 * self.nu)) / self.alpha
        self.Mhm = (4.0 * np.pi / 3.0) * RHO_M_0_MPC * (np.pi / self.khm)**3

        k = np.exp(np.arange(np.log(1e-5), np.log(1e3 * self.khm), 0.02))
        H_mpc = 100.0 * H0_PARAM / 299792.458
        T_cdm = (k / H_mpc)**2 * transfer_eh98(k, OMEGA_M * H0_PARAM**2, OMEGA_B / OMEGA_M)
        P_cdm = (k / 0.05)**(N_S - 1.0) * T_cdm**2
        x8 = k * 8.0 / H0_PARAM
        W8 = np.where(x8 <= 0.16, 1.0 - x8**2/10.0 + x8**4/280.0, 3.0/x8**3 * (np.sin(x8) - x8*np.cos(x8)))
        s8 = np.sqrt(simpson(P_cdm * W8**2, x=np.log(k)))
        P_cdm *= (SIGMA8_TARGET / s8)**2
        T_wdm = (1.0 + (self.alpha * k)**(2.0 * self.nu))**(-5.0 / self.nu)
        P_wdm = P_cdm * T_wdm**2
        self.s0_z0 = float(np.sqrt(simpson(P_wdm, x=np.log(k))))
        self.s2_z0 = float(np.sqrt(simpson(P_wdm * k**4, x=np.log(k))))
        self.mass_unit = RHO_M_0_MPC * (self.s0_z0 / self.s2_z0)**1.5
        self._lns0_grid = np.log(self.s0_z0 * _D_COSMO)

        self.a_c, self.b_c, self.C_c, self.p_c, self.kap = 24.0, 7.3364, 0.8, 1.9, 4.5
        self.A_pre = self.a_c * (self.a_c / (self.C_c * self.b_c**self.p_c))**(1.0 / (2.0 * self.p_c - 1.0))

    def cusp_A_and_scatter(self, M, z):
        if np.isinf(self.m_keV):
            return 0.0, 0.0
        a = 1.0 / (1.0 + z)
        Da = float(np.exp(np.interp(np.log(a), _LNA_COSMO, _LND_COSMO)))
        s0 = self.s0_z0 * Da
        fac = (2.0 * self.p_c - 1.0) * self.kap / 3.0
        arg = fac * (self.b_c * self.C_c**2 / self.a_c**2)**(1.0/3.0) * (np.exp(self.kap / s0) * M / self.mass_unit)**((2.0*self.p_c - 1.0)/3.0)
        w = float(np.real(lambertw(arg)))
        s0_coll = fac / w
        a_coll = float(np.exp(np.interp(np.log(s0_coll), self._lns0_grid, _LNA_COSMO, left=np.nan, right=np.nan)))
        if np.isfinite(a_coll) and a_coll <= a:
            rho_c = RHO_M_0_MPC * a_coll**(-3)
            Da_c = float(np.exp(np.interp(np.log(a_coll), _LNA_COSMO, _LND_COSMO)))
            s2_c = self.s2_z0 * Da_c / a_coll**2
            A_mpc = self.A_pre * rho_c * s0_coll**((9.0 - 6.0*self.p_c)/(4.0 - 8.0*self.p_c)) / s2_c**0.75
        else:
            rho_a = RHO_M_0_MPC * a**(-3)
            s2_a = self.s2_z0 * Da / a**2
            A_mpc = self.C_c * rho_a**(1.0 - self.p_c) * s0**(2.25 - 1.5*self.p_c) * s2_a**(1.5*self.p_c - 0.75) * M**self.p_c
        return float(A_mpc * 10.0**(-4.5)), float(0.195 * np.exp(-1.0 / max(s0, 1e-3)))

# =============================================================================
# 2. Concentration, WDM HMF, Cusp-NFW & Finite-Time Du+24 Tidal Evolution
# =============================================================================
def rho_crit_z(z):
    return RHO_CRIT_0 * (OMEGA_M * (1.0 + z)**3 + OMEGA_L)

def c200_cdm_dutton14(M200, z):
    b_z = -0.101 + 0.026 * z
    a_z = 0.520 + (0.905 - 0.520) * np.exp(-0.617 * z**1.21)
    return 10.0**(a_z + b_z * np.log10(M200 * H0_PARAM / 1e12))

def c200_wdm_bose16(M200, z, Mhm):
    c_cdm = c200_cdm_dutton14(M200, z)
    if Mhm <= 0.0:
        return c_cdm
    return c_cdm * (1.0 + 60.0 * Mhm / M200)**(-0.17) * (1.0 + z)**(0.026 * z - 0.04)

def _solve_stucker22_abc(beta=2.1):
    mu = np.array([0.1469, 0.9999, 10.89])
    nu = np.array([0.4207, -0.0241, -0.9587])
    M20, M50, M80 = mu * beta**nu
    r25 = M20 / M50; r85 = M80 / M50
    def err_c(c):
        y20, y50, y80 = 0.2**(1.0/c) - 1.0, 0.5**(1.0/c) - 1.0, 0.8**(1.0/c) - 1.0
        return np.log(y20/y50)/np.log(1.0/r25) - np.log(y80/y50)/np.log(1.0/r85)
    c_val = brentq(err_c, -2.5, -0.15)
    b_val = np.log((0.2**(1.0/c_val)-1.0)/(0.5**(1.0/c_val)-1.0)) / np.log(1.0/r25)
    a_val = M50 * (0.5**(1.0/c_val) - 1.0)**(1.0/b_val)
    return float(a_val), float(b_val), float(c_val)

ST22_FIELD = _solve_stucker22_abc(2.1)

def wdm_hmf_supp(M, Mhm, model='stucker22_field'):
    if Mhm <= 0.0:
        return 1.0
    if model == 'stucker22_field':
        a, b, c = ST22_FIELD
        return (1.0 + (a * Mhm / M)**b)**c
    elif model == 'lovell14':
        return (1.0 + 2.7 * Mhm / M)**(-0.99)
    raise ValueError(model)

def cnfw_mass_dimless(x, y):
    if y <= 1e-8:
        return np.log1p(x) - x / (1.0 + x)
    if y >= 1.0 - 1e-10:
        return 2.0 * np.arcsinh(np.sqrt(x)) - 2.0 * np.sqrt(x / (1.0 + x))
    c = np.sqrt(1.0 - y*y)
    z = np.sqrt(x / (x + y*y))
    return 2.0 * np.arcsinh(np.sqrt(x) / y) - np.sqrt(x * (x + y*y)) / (1.0 + x) - (2.0 - y*y) / c * np.arctanh(c * z)

def solve_cnfw_params(M200, c200, A, z):
    R200 = (3.0 * M200 / (4.0 * np.pi * 200.0 * rho_crit_z(z)))**(1.0 / 3.0)
    if A <= 0.0:
        r_s = R200 / c200
        rho_s = M200 / (4.0 * np.pi * r_s**3 * (np.log1p(c200) - c200 / (1.0 + c200)))
        return r_s, rho_s, 0.0, R200
    target = M200 / (4.0 * np.pi * A * R200**1.5)
    def resid(y):
        gy = 0.5 * (1.0 - 1.5*y*y + np.sqrt(1.0 - y*y + 2.25*y**4))
        x200 = c200 * gy
        return cnfw_mass_dimless(x200, y) / (y * x200**1.5) - target
    if resid(1.0) >= 0.0:
        def resid_y1(x200):
            return cnfw_mass_dimless(x200, 1.0) / x200**1.5 - target
        x_lo = 1e-5
        if resid_y1(x_lo) <= 0.0:
            x200 = x_lo
        else:
            x_hi = max(0.5 * c200, 1.0)
            while resid_y1(x_hi) > 0.0 and x_hi < 1e8:
                x_hi *= 2.0
            x200 = brentq(resid_y1, x_lo, x_hi)
        r_s = R200 / x200
        return r_s, A / r_s**1.5, 1.0, R200
    y_lo = 1e-7
    while resid(y_lo) < 0.0 and y_lo > 1e-14:
        y_lo *= 0.1
    y = brentq(resid, y_lo, 1.0)
    gy = 0.5 * (1.0 - 1.5*y*y + np.sqrt(1.0 - y*y + 2.25*y**4))
    r_s = R200 / (c200 * gy)
    return r_s, A / (y * r_s**1.5), y, R200

def du24_ft(fb, gamma_eff):
    x = float(np.clip(fb, 1e-4, 1.0))
    ft1  = (1.0 + 1.436)   * x**(-0.2491) / (1.0 + 1.436   * x**(-0.4982))
    ft15 = (1.0 + 0.08093) * x**(0.08491) / (1.0 + 0.08093 * x**(0.16982))
    w = float(np.clip((gamma_eff - 1.0) / 0.5, 0.0, 1.0))
    return (1.0 - w) * ft1 + w * ft15

# Precompute inclination-averaged sphericalized MW2022 potential & tidal eigenvalue
R_MW_GRID = np.geomspace(0.5, 350.0, 180)
ACC_MW_GRID = np.zeros_like(R_MW_GRID)
LAM_MW_GRID = np.zeros_like(R_MW_GRID)
for _i, _rv in enumerate(R_MW_GRID):
    _as, _ls = [], []
    for _cth in (0.2, 0.5, 0.8):
        _th = np.arcsin(_cth)
        _pos = np.array([[_rv * np.cos(_th), 0.0, _rv * np.sin(_th)]])
        _acc = mw2022_acc_vec(_pos)[0]
        _rh = _pos[0] / _rv
        _ar = -float(np.dot(_acc, _rh))
        _J = mw2022_tidal_tensor_vec(_pos)[0]
        _lr = max(float(_rh @ _J @ _rh), 0.1 * _ar / _rv)
        _as.append(_ar); _ls.append(_lr + 0.5 * (_ar / _rv))
    ACC_MW_GRID[_i] = np.mean(_as)
    LAM_MW_GRID[_i] = np.mean(_ls)
PHI_MW_GRID = np.zeros_like(R_MW_GRID)
for _i in range(1, len(R_MW_GRID)):
    PHI_MW_GRID[_i] = PHI_MW_GRID[_i - 1] + 0.5 * (ACC_MW_GRID[_i] + ACC_MW_GRID[_i - 1]) * (R_MW_GRID[_i] - R_MW_GRID[_i - 1])

def get_orbit_lam(r_p, r_a, t_tot, n_steps=80, tide_scale=1.0):
    if r_a <= r_p * 1.02:
        return t_tot / n_steps, np.full(n_steps, float(np.interp(r_p, R_MW_GRID, LAM_MW_GRID)) * tide_scale)
    Phi_p = float(np.interp(r_p, R_MW_GRID, PHI_MW_GRID))
    Phi_a = float(np.interp(r_a, R_MW_GRID, PHI_MW_GRID))
    L2 = 2.0 * (Phi_a - Phi_p) / (1.0 / r_p**2 - 1.0 / r_a**2)
    u = np.linspace(0.0, np.pi, 41)
    um = 0.5 * (u[:-1] + u[1:]); du = np.diff(u)
    r_m = 0.5*(r_a + r_p) - 0.5*(r_a - r_p)*np.cos(um)
    Phi_m = np.interp(r_m, R_MW_GRID, PHI_MW_GRID) - Phi_p
    vr_m = np.sqrt(np.maximum(L2/r_p**2 - 2.0*Phi_m - L2/r_m**2, 1e-18))
    t_half = np.concatenate([[0.0], np.cumsum(0.5*(r_a - r_p)*np.sin(um)*du/vr_m)])
    r_u = 0.5*(r_a + r_p) - 0.5*(r_a - r_p)*np.cos(u)
    T_r = 2.0 * t_half[-1]
    ts = np.linspace(0.0, t_tot, n_steps)
    phase = (ts + 0.5 * T_r) % T_r
    pf = np.where(phase <= 0.5 * T_r, phase, T_r - phase)
    r_t = np.interp(pf, t_half, r_u)
    return ts[1] - ts[0], np.interp(r_t, R_MW_GRID, LAM_MW_GRID) * tide_scale

B_NORM_GRID = np.geomspace(1e-3, 80.0, 48)

def evolve_and_project_subhalo(M200, c200, A_kpc, z_acc, r_p, r_a, tide_scale=1.0, unstripped=False, return_3d=False):
    rs, rhos, y, r200 = solve_cnfw_params(M200, c200, A_kpc, z_acc)
    r_g = np.geomspace(1e-4 * r200, 1.5 * r200, 120)
    x_g = r_g / rs
    rho_init = rhos * np.sqrt(y**2 + x_g) / (x_g**1.5 * (1.0 + x_g)**2)
    lnr = np.log(r_g); dlnr = np.diff(lnr)
    ig = 4.0 * np.pi * r_g**3 * rho_init
    M_init = np.zeros_like(r_g)
    M_init[0] = (4.0 * np.pi / (3.0 - (1.5 if y > 0.05 else 1.0))) * r_g[0]**3 * rho_init[0]
    M_init[1:] = M_init[0] + np.cumsum(0.5 * (ig[:-1] + ig[1:]) * dlnr)
    scale_m = M200 / float(np.interp(np.log(r200), lnr, M_init))
    rho_init *= scale_m; M_init *= scale_m
    x_in = 0.02 * r200 / rs
    gamma_eff = float(np.clip(1.5 - 0.5 * x_in / (y**2 + x_in), 1.0, 1.5))

    if unstripped:
        fb = 1.0; M_bound = M200
        rho_fin = np.where(r_g <= r200, rho_init, rho_init * (r200 / r_g)**3)
        ig_f = 4.0 * np.pi * r_g**3 * rho_fin
        M_enc = np.zeros_like(r_g); M_enc[0] = M_init[0]
        M_enc[1:] = M_enc[0] + np.cumsum(0.5 * (ig_f[:-1] + ig_f[1:]) * dlnr)
        nf = M200 / M_enc[-1]; rho_fin *= nf; M_enc *= nf
    else:
        lam_init = G_KPC_MYR * M_init / r_g**3
        dt, lam_t = get_orbit_lam(r_p, r_a, lookback_time_myr(z_acc), n_steps=80, tide_scale=tide_scale)
        fb = 1.0
        for k in range(len(lam_t) - 1):
            lam_ext = 0.5 * (lam_t[k] + lam_t[k + 1])
            ft_k = du24_ft(fb, gamma_eff)
            lam_cur = ft_k * lam_init
            if lam_cur[0] <= lam_ext:
                Mrt = ft_k * M_init[0]
            elif lam_cur[-1] >= lam_ext:
                Mrt = ft_k * M_init[-1]
            else:
                ln_rt = float(np.interp(np.log(lam_ext), np.log(lam_cur[::-1]), lnr[::-1]))
                Mrt = ft_k * float(np.interp(ln_rt, lnr, M_init))
            M_cur = fb * M200
            if M_cur > Mrt:
                T_dyn = (0.5 * np.pi) / np.sqrt(lam_ext)
                fb = max((Mrt + (M_cur - Mrt) * np.exp(-0.55 * dt / T_dyn)) / M200, 1e-4)
        M_bound = fb * M200
        ft = du24_ft(fb, gamma_eff)
        def mass_of_rte(ln_rte):
            rf = rho_init * ft / (1.0 + (r_g / np.exp(ln_rte))**3)
            ig2 = 4.0 * np.pi * r_g**3 * rf
            return (4.0*np.pi/(3.0 - (1.5 if y > 0.05 else 1.0)))*r_g[0]**3*rf[0] + float(np.sum(0.5*(ig2[:-1]+ig2[1:])*dlnr))
        lo_l, hi_l = np.log(1e-4 * r200), np.log(20.0 * r200)
        if M_bound <= mass_of_rte(lo_l):
            rte = np.exp(lo_l)
        elif M_bound >= mass_of_rte(hi_l):
            rte = np.exp(hi_l)
        else:
            rte = np.exp(brentq(lambda lr: mass_of_rte(lr) - M_bound, lo_l, hi_l, xtol=1e-4))
        rho_fin = rho_init * ft / (1.0 + (r_g / rte)**3)
        ig_f = 4.0 * np.pi * r_g**3 * rho_fin
        M_enc = np.zeros_like(r_g)
        M_enc[0] = (4.0 * np.pi / (3.0 - (1.5 if y > 0.05 else 1.0))) * r_g[0]**3 * rho_fin[0]
        M_enc[1:] = M_enc[0] + np.cumsum(0.5 * (ig_f[:-1] + ig_f[1:]) * dlnr)
        nf = M_bound / max(M_enc[-1], 1e-30); rho_fin *= nf; M_enc *= nf

    v_circ = np.sqrt(G_KPC_KMS * M_enc / r_g)
    im = int(np.argmax(v_circ))
    Vmax = float(v_circ[im]); rmax = float(r_g[im])
    c_V = 2.0 * (Vmax / (0.1 * H0_PARAM * rmax))**2

    # Exact singularity-free Abel projection: int_b^inf 4pi r rho sqrt(r^2-b^2) dr = 4pi int_0^inf rho u^2 du
    b_grid = B_NORM_GRID * rmax
    M2D = np.empty_like(b_grid)
    r_max_g = r_g[-1]
    for ib, bv in enumerate(b_grid):
        if bv >= r_max_g:
            M2D[ib] = M_bound
            continue
        m = r_g > bv
        rr = np.concatenate([[bv], r_g[m]])
        rh = np.concatenate([[float(np.interp(np.log(bv), lnr, rho_fin))], rho_fin[m]])
        u = np.sqrt(np.maximum(rr**2 - bv**2, 0.0))
        integ = 4.0 * np.pi * rh * u**2
        M2D[ib] = max(M_bound - float(np.sum(0.5 * (integ[:-1] + integ[1:]) * np.diff(u))), 0.0)
    M2D = np.minimum(np.maximum.accumulate(M2D), M_bound)
    out = dict(M_bound=M_bound, fb=fb, y=y, Vmax=Vmax, rmax=rmax, c_V=c_V,
               b_grid=b_grid, M2D_over_b=M2D / b_grid)
    if return_3d:
        out['r'] = r_g; out['M_enc'] = M_enc; out['M2D'] = M2D
    return out

# =============================================================================
# 3. GD-1 Calibrated Stream Suite, Symplectic STM & Encounter Geometry Bank
# =============================================================================
def generate_gd1_stream(M_prog, t_age_myr, n_pairs=450, seed=42):
    rng = np.random.default_rng(seed)
    n_grid = int(round(t_age_myr / 2.0))
    dt = -t_age_myr / n_grid
    prog_traj = np.zeros((n_grid + 1, 6))
    prog_traj[0] = GD1_PROG_W0.copy()
    q = GD1_PROG_W0[:3].copy(); p = GD1_PROG_W0[3:].copy()
    cbrt2 = 2.0**(1.0/3.0); w1 = 1.0/(2.0 - cbrt2); w0 = -cbrt2 * w1
    cs = [0.5*w1, 0.5*(w0+w1), 0.5*(w0+w1), 0.5*w1]; ds = [w1, w0, w1]
    for i in range(n_grid):
        for c_k, d_k in zip(cs[:3], ds):
            q += c_k * dt * p; p += d_k * dt * mw2022_acc_vec(q[None])[0]
        q += cs[3] * dt * p
        prog_traj[i + 1, :3] = q; prog_traj[i + 1, 3:] = p

    t_strip_pairs = np.linspace(-t_age_myr, -200.0, n_pairs)
    idx_f = (-t_strip_pairs) / (t_age_myr / n_grid)
    idx0 = np.clip(np.floor(idx_f).astype(int), 0, n_grid - 1)
    frac = idx_f - idx0
    w_prog_s = (1.0 - frac[:, None]) * prog_traj[idx0] + frac[:, None] * prog_traj[idx0 + 1]

    pos_s = w_prog_s[:, :3]; vel_s = w_prog_s[:, 3:]
    r_mag = np.linalg.norm(pos_s, axis=1)
    r_hat = pos_s / r_mag[:, None]
    L_vec = np.cross(pos_s, vel_s); L_mag = np.linalg.norm(L_vec, axis=1)
    z_hat = L_vec / L_mag[:, None]; phi_hat = np.cross(z_hat, r_hat)
    Omega = L_mag / r_mag**2
    J_s = mw2022_tidal_tensor_vec(pos_s)
    d2phi_rad = np.einsum('ni,nij,nj->n', r_hat, J_s, r_hat)
    r_t = (G_KPC_MYR * M_prog / np.maximum(Omega**2 + d2phi_rad, 1e-8))**(1.0/3.0)
    v_esc = Omega * r_t

    w_init_list = []
    t_strip_all = np.concatenate([t_strip_pairs, t_strip_pairs])
    for sign in (-1.0, +1.0):
        kr  = rng.normal(1.6, 0.30, n_pairs)
        kvr = rng.normal(0.0, 0.45, n_pairs)
        kvt = rng.normal(0.3, 0.30, n_pairs)
        kz  = rng.normal(0.0, 0.35, n_pairs)
        kvz = rng.normal(0.0, 0.45, n_pairs)
        dq = sign * (kr * r_t)[:, None] * r_hat + (kz * r_t)[:, None] * z_hat
        dp = (sign * kvr * v_esc)[:, None] * r_hat + (sign * kvt * v_esc)[:, None] * phi_hat + (kvz * v_esc)[:, None] * z_hat
        w_init_list.append(np.hstack([pos_s + dq, vel_s + dp]))
    w_init_all = np.vstack(w_init_list)

    n_steps = 360
    dt_p = (-t_strip_all) / n_steps
    q = w_init_all[:, :3].copy(); p = w_init_all[:, 3:].copy()
    for _ in range(n_steps):
        for c_k, d_k in zip(cs[:3], ds):
            q += (c_k * dt_p)[:, None] * p; p += (d_k * dt_p)[:, None] * mw2022_acc_vec(q)
        q += (cs[3] * dt_p)[:, None] * p
    w_final = np.hstack([q, p])
    phi1, phi2, v_gsr, d = gc_to_gd1_obs(w_final[:, :3], w_final[:, 3:])

    sel0 = (phi1 >= -65.0) & (phi1 <= 5.0) & (np.abs(phi2) < 3.0)
    p1_s, p2_s, vr_s = phi1[sel0], phi2[sel0], v_gsr[sel0]
    m_fit = (p1_s >= -60.0) & (p1_s <= 0.0)
    for _ in range(3):
        c_vr = np.polyfit(p1_s[m_fit], vr_s[m_fit], 3)
        c_p2 = np.polyfit(p1_s[m_fit], p2_s[m_fit], 3)
        poly_vr = np.poly1d(c_vr); poly_p2 = np.poly1d(c_p2)
        m_fit = (p1_s >= -60.0) & (p1_s <= 0.0) & (np.abs(vr_s - poly_vr(p1_s)) < 5.0) & (np.abs(p2_s - poly_p2(p1_s)) < 1.5)
    keep = sel0 & (np.abs(v_gsr - poly_vr(phi1)) < 5.0) & (np.abs(phi2 - poly_p2(phi1)) < 1.5)
    w_k, t_k = w_final[keep], t_strip_all[keep]
    p1_k, p2_k, vr_k = phi1[keep], phi2[keep], v_gsr[keep]
    pts_arc = [np.mean(w_k[(p1_k >= a) & (p1_k < a + 5), :3], axis=0)
               for a in np.linspace(-65, 0, 14) if np.any((p1_k >= a) & (p1_k < a + 5))]
    l_obs = float(np.sum(np.linalg.norm(np.diff(np.array(pts_arc), axis=0), axis=1)))
    return dict(w_final=w_k, t_strip=t_k, phi1=p1_k, phi2=p2_k, v_gsr=vr_k,
                c_vr=c_vr, c_p2=c_p2, l_obs=l_obs,
                prog_ts=np.linspace(0.0, -t_age_myr, n_grid + 1), prog_traj=prog_traj,
                M_prog=M_prog, t_age=t_age_myr)

def integrate_backward_with_stm(w_final, t_save_desc):
    N = w_final.shape[0]; K = len(t_save_desc)
    W_hist = np.zeros((K, N, 6)); Mv_hist = np.zeros((K, N, 6, 3))
    W_hist[0] = w_final.copy(); Mv_hist[0, :, 3:, :] = np.eye(3)[None, :, :]
    q = w_final[:, :3].copy(); p = w_final[:, 3:].copy()
    A = np.broadcast_to(np.eye(3), (N, 3, 3)).copy()
    B = np.zeros((N, 3, 3)); C = np.zeros((N, 3, 3))
    D = np.broadcast_to(np.eye(3), (N, 3, 3)).copy()
    for m in range(K - 1):
        t_cur, t_nxt = t_save_desc[m], t_save_desc[m + 1]
        n_sub = max(1, int(np.ceil(abs(t_nxt - t_cur) / 5.0)))
        dt = (t_nxt - t_cur) / n_sub
        for _ in range(n_sub):
            q += 0.5*dt*p; A += 0.5*dt*C; B += 0.5*dt*D
            acc = mw2022_acc_vec(q); J = mw2022_tidal_tensor_vec(q)
            p += dt*acc
            C += dt*np.einsum('nij,njk->nik', J, A)
            D += dt*np.einsum('nij,njk->nik', J, B)
            q += 0.5*dt*p; A += 0.5*dt*C; B += 0.5*dt*D
        W_hist[m + 1, :, :3] = q; W_hist[m + 1, :, 3:] = p
        Mv_hist[m + 1, :, :3, :] = -np.swapaxes(B, 1, 2)
        Mv_hist[m + 1, :, 3:, :] =  np.swapaxes(A, 1, 2)
    return W_hist, Mv_hist

LOGM_EDGES = np.linspace(5.0, 9.0, 17)
LOGM_MIDS  = 0.5 * (LOGM_EDGES[:-1] + LOGM_EDGES[1:])
M_MIDS     = 10.0**LOGM_MIDS
M0_AQ      = 2.52e7
M_FINE     = np.geomspace(1e5, 1e9, 400)
A0_CDM     = 0.075 * 1.3e12 / simpson(M_FINE * (M_FINE / M0_AQ)**(-1.9), x=M_FINE)

def build_one_stream_bank(args):
    i_m, i_a, M_p, age = args
    st = generate_gd1_stream(M_p, age, n_pairs=450, seed=42 + 10*i_m + i_a)
    w_fin, t_str = st['w_final'], st['t_strip']
    if len(w_fin) > 450:
        idx_s = np.linspace(0, len(w_fin) - 1, 450).astype(int)
        w_fin = w_fin[idx_s]; t_str = t_str[idx_s]
    p1_0, p2_0, vr_0, _ = gc_to_gd1_obs(w_fin[:, :3], w_fin[:, 3:])
    # Observable Jacobian J_obs = d(phi1, phi2, v_gsr) / dw
    N = len(w_fin); J_obs = np.zeros((N, 3, 6))
    eps = np.array([1e-4, 1e-4, 1e-4, 1e-6, 1e-6, 1e-6])
    for j in range(6):
        wp = w_fin.copy(); wp[:, j] += eps[j]
        wm = w_fin.copy(); wm[:, j] -= eps[j]
        p1p, p2p, vrp, _ = gc_to_gd1_obs(wp[:, :3], wp[:, 3:])
        p1m, p2m, vrm, _ = gc_to_gd1_obs(wm[:, :3], wm[:, 3:])
        J_obs[:, 0, j] = (p1p - p1m) / (2.0 * eps[j])
        J_obs[:, 1, j] = (p2p - p2m) / (2.0 * eps[j])
        J_obs[:, 2, j] = (vrp - vrm) / (2.0 * eps[j])

    t_slices = np.linspace(0.0, -age, 61)
    W_h, Mv_h = integrate_backward_with_stm(w_fin, t_slices)
    t_slices = t_slices[1:]; W_h = W_h[1:]; K_h = np.einsum('kom,skmj->skoj', J_obs, Mv_h[1:])

    r_orb = np.linalg.norm(st['prog_traj'][:, :3], axis=1)
    t_orb = np.abs(st['prog_ts'])
    l_t = st['l_obs'] * (1.0 - t_orb / age)
    n_ein = np.exp(-(2.0 / 0.678) * ((r_orb / 162.4)**0.678 - 1.0))
    r_chk = np.linspace(0.0, 245.0, 1000)
    V_ein = simpson(4.0 * np.pi * r_chk**2 * np.exp(-(2.0 / 0.678) * ((r_chk / 162.4)**0.678 - 1.0)), x=r_chk)
    I_orb = simpson(l_t * n_ein, x=t_orb)
    rate_prefac = np.sqrt(2.0 * np.pi) * (180.0 * KMS_TO_KPC_MYR) * (1.0 / V_ein) * I_orb

    t_abs_s = np.abs(t_slices)
    p_slice = np.maximum(st['l_obs'] * (1.0 - t_abs_s / age) * np.exp(-(2.0/0.678)*((np.interp(t_abs_s, t_orb, r_orb)/162.4)**0.678 - 1.0)), 0.0)
    p_slice /= np.sum(p_slice); cdf_sl = np.cumsum(p_slice)

    rng = np.random.default_rng(200 + 10*i_m + i_a)
    sigma_vel = 180.0 * KMS_TO_KPC_MYR
    n_per = 160; n_mbins = 16
    bank_b  = np.zeros((n_mbins, n_per, N), dtype=np.float32)
    bank_p1 = np.zeros((n_mbins, n_per, N), dtype=np.float32)
    bank_p2 = np.zeros((n_mbins, n_per, N), dtype=np.float32)
    bank_vr = np.zeros((n_mbins, n_per, N), dtype=np.float32)

    for mb in range(n_mbins):
        b_max = 5.0 * 1.05 * np.sqrt(M_MIDS[mb] / 1e8)
        s_idxs = np.clip(np.searchsorted(cdf_sl, rng.random(n_per)), 0, len(t_slices) - 1)
        b_imps = rng.random(n_per) * b_max
        perp_angs = rng.random(n_per) * (2.0 * np.pi)
        w_perps = np.sqrt(rng.chisquare(3, size=n_per)) * sigma_vel * rng.choice([-1.0, 1.0], size=n_per)
        w_pars = rng.normal(0.0, sigma_vel, size=n_per)
        for e in range(n_per):
            si = s_idxs[e]; t_imp = t_slices[si]
            act = t_str < t_imp; act_idx = np.flatnonzero(act)
            if len(act_idx) < 5:
                bank_b[mb, e, :] = 1e6; continue
            site_k = act_idx[rng.integers(0, len(act_idx))]
            w_all = W_h[si]; x_site = w_all[site_k, :3]; v_site = w_all[site_k, 3:]
            T_hat = v_site / np.linalg.norm(v_site)
            B_hat = np.cross(x_site, v_site); B_hat /= np.linalg.norm(B_hat)
            N_hat = np.cross(B_hat, T_hat)
            ca, sa = np.cos(perp_angs[e]), np.sin(perp_angs[e])
            b_hat = ca * N_hat + sa * B_hat; vp_hat = -sa * N_hat + ca * B_hat
            X_sub = x_site + b_imps[e] * b_hat
            V_sub = w_pars[e] * T_hat + w_perps[e] * vp_hat
            dx = w_all[:, :3] - X_sub[None, :]; dv = w_all[:, 3:] - V_sub[None, :]
            vrel2 = np.sum(dv**2, axis=1); vrel = np.sqrt(np.maximum(vrel2, 1e-12))
            dt_ca = -np.sum(dx * dv, axis=1) / np.maximum(vrel2, 1e-12)
            b_vec = dx + dv * dt_ca[:, None]
            b_mag = np.sqrt(np.sum(b_vec**2, axis=1) + 1e-10)
            ok = act & (np.abs(dt_ca) < 125.0)
            R_obs = -np.einsum('koj,kj->ko', K_h[si], b_vec / b_mag[:, None]) * (2.0 * G_KPC_MYR / vrel)[:, None]
            R_obs[~ok] = 0.0
            bank_b[mb, e] = np.where(ok, b_mag, 1e6)
            bank_p1[mb, e] = R_obs[:, 0]; bank_p2[mb, e] = R_obs[:, 1]; bank_vr[mb, e] = R_obs[:, 2]

    return dict(b=bank_b, p1=bank_p1, p2=bank_p2, vr=bank_vr,
                phi1_0=p1_0, phi2_0=p2_0, vr_0=vr_0, c_vr=st['c_vr'], c_p2=st['c_p2'],
                rate_prefac=rate_prefac, l_obs=st['l_obs'], M_prog=M_p, t_age=age)

# =============================================================================
# 4. Population Synthesizer (CRN Infall Ensemble -> Present-Day Evolved Bins)
# =============================================================================
INF_LOGM_EDGES = np.linspace(5.0, 10.4, 19)  # 18 infall bins (0.30 dex each) up to 2.5e10 Msun
N_PER_INF_BIN  = 28

def make_crn_infall_ensemble(seed=2026, orbit_mode='fiducial'):
    rng = np.random.default_rng(seed)
    ens = []
    for ib in range(len(INF_LOGM_EDGES) - 1):
        lo, hi = INF_LOGM_EDGES[ib], INF_LOGM_EDGES[ib + 1]
        M_inf = 10.0**rng.uniform(lo, hi, size=N_PER_INF_BIN)
        w_cdm = (M_inf / M0_AQ)**(-0.9) * (hi - lo) / N_PER_INF_BIN
        z_inf = np.clip(np.exp(rng.normal(np.log(2.8), 0.30, size=N_PER_INF_BIN)) - 1.0, 0.5, 4.0)
        if orbit_mode == 'fiducial':
            r_p = rng.uniform(6.0, 18.5, size=N_PER_INF_BIN)
            eta = rng.uniform(0.15, 0.50, size=N_PER_INF_BIN)
        else:
            r_p = rng.uniform(4.0, 15.0, size=N_PER_INF_BIN)
            eta = rng.uniform(0.12, 0.45, size=N_PER_INF_BIN)
        r_a = np.clip(r_p / eta, 23.0, 140.0)
        z_c = rng.normal(0.0, 1.0, size=N_PER_INF_BIN)
        z_A = rng.normal(0.0, 1.0, size=N_PER_INF_BIN)
        for j in range(N_PER_INF_BIN):
            ens.append((float(M_inf[j]), float(w_cdm[j]), float(z_inf[j]),
                        float(r_p[j]), float(r_a[j]), float(z_c[j]), float(z_A[j])))
    return ens

CRN_ENS_FID   = make_crn_infall_ensemble(2026, 'fiducial')
CRN_ENS_INNER = make_crn_infall_ensemble(2027, 'inner')

def synthesize_population(args):
    m_keV, use_cusp, A_scale, b_A, b_c, tide_scale, unstripped, hmf_model, tf_model, orbit_mode = args
    ens = CRN_ENS_FID if orbit_mode == 'fiducial' else CRN_ENS_INNER
    wdm = ThermalWDM(m_keV, tf_model=tf_model)
    Mhm = wdm.Mhm

    bin_profs = [[] for _ in range(16)]
    bin_wts   = [[] for _ in range(16)]
    bin_meta  = [[] for _ in range(16)]

    for (M_inf, w_cdm, z_inf, r_p, r_a, z_c, z_A) in ens:
        supp = float(wdm_hmf_supp(M_inf, Mhm, model=hmf_model)) if Mhm > 0 else 1.0
        w = w_cdm * supp
        if w <= 1e-18:
            continue
        c_val = float(np.clip(c200_wdm_bose16(M_inf, z_inf, Mhm) * b_c * 10.0**(0.15 * z_c), 1.2, 80.0))
        if use_cusp and (not np.isinf(m_keV)):
            A_med, sig_A = wdm.cusp_A_and_scatter(M_inf, z_inf)
            A_val = A_med * b_A * A_scale * 10.0**(sig_A * z_A)
        else:
            A_val = 0.0
        st = evolve_and_project_subhalo(M_inf, c_val, A_val, z_inf, r_p, r_a,
                                        tide_scale=tide_scale, unstripped=unstripped)
        Mb = st['M_bound']
        mb = int(np.floor((np.log10(max(Mb, 1.0)) - 5.0) / 0.25))
        if 0 <= mb < 16:
            bin_profs[mb].append((st['b_grid'].astype(np.float32), st['M2D_over_b'].astype(np.float32)))
            bin_wts[mb].append(w)
            bin_meta[mb].append((Mb, st['fb'], st['y'], st['Vmax'], st['rmax'], st['c_V']))

    raw_N_bin = np.array([sum(ws) for ws in bin_wts], dtype=float)
    raw_M_bin = np.array([sum(w * m[0] for w, m in zip(ws, ms)) for ws, ms in zip(bin_wts, bin_meta)], dtype=float)
    raw_M_tot = float(np.sum(raw_M_bin))

    diag = {}
    for label, mb_idx in [('1e6', 4), ('1e7', 8), ('1e8', 12)]:
        if bin_meta[mb_idx]:
            ws = np.array(bin_wts[mb_idx]); ws /= np.sum(ws)
            arr = np.array(bin_meta[mb_idx])
            def wmed(vals):
                o = np.argsort(vals)
                return float(np.interp(0.5, np.cumsum(ws[o]), vals[o]))
            I_ratios = []
            for (bg, m2db), meta in zip(bin_profs[mb_idx], bin_meta[mb_idx]):
                Mb = meta[0]; rs_h = 1.05 * np.sqrt(Mb / 1e8)
                be = np.geomspace(1e-3, max(5.0*rs_h, bg[-1]), 60)
                k_sub = np.where(be > bg[-1], Mb / be, np.interp(be, bg, m2db, left=m2db[0], right=0.0))
                I_ratios.append(simpson(k_sub**2, x=be) / max(simpson((hernquist_M2D_scalar(be, Mb, rs_h)/be)**2, x=be), 1e-30))
            mean_I = float(np.sum(ws * np.array(I_ratios)))
            diag[label] = dict(fb_med=wmed(arr[:,1]), y_med=wmed(arr[:,2]),
                               Vmax_med=wmed(arr[:,3]), rmax_pc_med=wmed(arr[:,4])*1e3,
                               cV_med=wmed(arr[:,5]), I_over_H1=mean_I, Ar_eq=1.0/max(mean_I, 1e-6))
        else:
            diag[label] = dict(fb_med=0.0, y_med=0.0, Vmax_med=0.0, rmax_pc_med=0.0, cV_med=0.0, I_over_H1=0.0, Ar_eq=np.inf)

    return dict(m_keV=m_keV, Mhm=Mhm, use_cusp=use_cusp, A_scale=A_scale,
                raw_N_bin=raw_N_bin, raw_M_bin=raw_M_bin, raw_M_tot=raw_M_tot,
                bin_profs=bin_profs, bin_wts=bin_wts, diag=diag)

# =============================================================================
# 5. Fast Vectorized Geometry-Bank Likelihood Workers (Horner poly + CRN scatter)
# =============================================================================
_BANKS = None
_POPS  = None
_CDM_M_NORM = None

def _score_realizations(bank, dp1_b, dp2_b, dvr_b, rates, n_real, vcut, cut, rng):
    n_mbins, n_per, N_p = bank['b'].shape
    p1_0, p2_0, vr_0 = bank['phi1_0'], bank['phi2_0'], bank['vr_0']
    cv0, cv1, cv2, cv3 = bank['c_vr']
    cp0, cp1, cp2, cp3 = bank['c_p2']
    counts = rng.poisson(rates[None, :], size=(n_real, n_mbins))
    sigs = np.zeros((n_real, 3))
    valid = np.zeros(n_real, dtype=bool)
    for r in range(n_real):
        dp1 = np.zeros(N_p); dp2 = np.zeros(N_p); dvr = np.zeros(N_p)
        row = counts[r]
        for mb in range(n_mbins):
            c = row[mb]
            if c == 1:
                ix = rng.integers(0, n_per)
                dp1 += dp1_b[mb, ix]; dp2 += dp2_b[mb, ix]; dvr += dvr_b[mb, ix]
            elif c > 1:
                idxs = rng.integers(0, n_per, size=c)
                dp1 += np.sum(dp1_b[mb, idxs], axis=0)
                dp2 += np.sum(dp2_b[mb, idxs], axis=0)
                dvr += np.sum(dvr_b[mb, idxs], axis=0)
        p1 = p1_0 + dp1; p2 = p2_0 + dp2; vr = vr_0 + dvr
        res_vr = vr - (((cv0*p1 + cv1)*p1 + cv2)*p1 + cv3)
        res_p2 = p2 - (((cp0*p1 + cp1)*p1 + cp2)*p1 + cp3)
        in_cut = (np.abs(res_vr) < vcut) & (p1 >= -60.0) & (p1 <= 0.0) & (np.abs(res_p2) < 5.0)
        if np.count_nonzero(in_cut) < 20 or np.std(res_p2[in_cut]) >= 0.75:
            continue
        p1_c = p1[in_cut]; rv_c = res_vr[in_cut]
        m0 = p1_c < -40.0; m1 = (p1_c >= -40.0) & (p1_c < -20.0); m2 = p1_c >= -20.0
        c0 = int(np.count_nonzero(m0)); c1 = int(np.count_nonzero(m1)); c2 = int(np.count_nonzero(m2))
        cmax = max(c0, c1, c2, 1)
        if min(c0, c1, c2) / cmax <= 0.3:
            continue
        sigs[r, 0] = np.std(rv_c[m0]) if c0 >= 5 else 0.0
        sigs[r, 1] = np.std(rv_c[m1]) if c1 >= 5 else 0.0
        sigs[r, 2] = np.std(rv_c[m2]) if c2 >= 5 else 0.0
        valid[r] = True

    if not np.any(valid):
        return 0.0, 0.0, 0.0, 0, np.empty(0)
    sv = sigs[valid]
    Lmat = np.zeros((len(sv), 3, 3))
    for i_s in range(3):
        for j_d in range(3):
            Lmat[:, i_s, j_d] = eval_bin_likelihood(sv[:, i_s], cut=cut, bin_idx=j_d)
    L_perms = np.stack([Lmat[:, p[0], 0] * Lmat[:, p[1], 1] * Lmat[:, p[2], 2] for p in PERMS6], axis=1)
    L_avg = float(np.sum(np.mean(L_perms, axis=1))) / n_real
    L_fix = float(np.sum(Lmat[:, 0, 0] * Lmat[:, 1, 1] * Lmat[:, 2, 2])) / n_real
    sig_m = np.sqrt(np.mean(sv**2, axis=1))
    L_desi = float(np.sum(np.exp(-0.5 * ((sig_m - 2.30) / 0.31)**2) / (np.sqrt(2*np.pi) * 0.31))) / n_real
    return L_avg, L_fix, L_desi, int(np.count_nonzero(valid)), np.max(sv, axis=1)

def eval_pop_likelihood_worker(task):
    pop_key, fn_list, cut, n_real, seed = task
    pop = _POPS[pop_key]
    cdm_norm_M = _CDM_M_NORM[pop_key[1]]
    f_sub_fn1 = 0.075 * (pop['raw_M_tot'] / cdm_norm_M)
    bmax_mid = 5.0 * 1.05 * np.sqrt(M_MIDS / 1e8)
    base_rate_factor = bmax_mid * ((0.075 * 1.3e12 / cdm_norm_M) * pop['raw_N_bin'])

    rng_bank = np.random.default_rng(seed + 777)
    precomp = []
    for bank in _BANKS:
        n_mbins, n_per, N_p = bank['b'].shape
        dp1_b = np.zeros_like(bank['p1']); dp2_b = np.zeros_like(bank['p2']); dvr_b = np.zeros_like(bank['vr'])
        for mb in range(n_mbins):
            profs = pop['bin_profs'][mb]
            if not profs or base_rate_factor[mb] <= 0.0:
                continue
            ws = np.array(pop['bin_wts'][mb], dtype=float); ws /= np.sum(ws)
            draw_idx = np.clip(np.searchsorted(np.cumsum(ws), rng_bank.random(n_per)), 0, len(profs) - 1)
            b_mat = bank['b'][mb]; k_mat = np.empty_like(b_mat)
            for e in range(n_per):
                bg, m2db = profs[draw_idx[e]]
                Mb_val = float(bg[-1] * m2db[-1])
                be = b_mat[e]
                k_mat[e] = np.where(be > bg[-1], Mb_val / be, np.interp(be, bg, m2db, left=m2db[0], right=0.0))
            dp1_b[mb] = bank['p1'][mb] * k_mat; dp2_b[mb] = bank['p2'][mb] * k_mat; dvr_b[mb] = bank['vr'][mb] * k_mat
        precomp.append((dp1_b, dp2_b, dvr_b))

    vcut = 30.0 if cut == 'cut30' else 15.0
    out_fn = {}
    n_st = len(_BANKS)
    for j_fn, fn in enumerate(fn_list):
        rng = np.random.default_rng(seed + 10000 * (j_fn + 1))
        tLa = 0.0; tLf = 0.0; tLd = 0.0; p_cnt = 0; ms_list = []
        for si, bank in enumerate(_BANKS):
            dp1_b, dp2_b, dvr_b = precomp[si]
            La, Lf, Ld, pc, ms = _score_realizations(bank, dp1_b, dp2_b, dvr_b, fn * bank['rate_prefac'] * base_rate_factor, n_real, vcut, cut, rng)
            tLa += La; tLf += Lf; tLd += Ld; p_cnt += pc
            if len(ms):
                ms_list.append(ms)
        all_ms = np.concatenate(ms_list) if ms_list else np.array([0.0])
        out_fn[float(fn)] = dict(
            L_avg=tLa/n_st, L_fix=tLf/n_st, L_desi=tLd/n_st,
            pass_frac=p_cnt/(n_st*n_real), f_sub=float(fn * f_sub_fn1),
            med_max_sig=float(np.median(all_ms)), p95_max_sig=float(np.percentile(all_ms, 95))
        )
    return pop_key, cut, out_fn

def eval_hernquist_chunk_worker(args):
    Ar, fn_chunk, logMhm_list, n_real, seed = args
    precomp = []
    for bank in _BANKS:
        n_mbins = 16
        dp1_b = np.zeros_like(bank['p1']); dp2_b = np.zeros_like(bank['p2']); dvr_b = np.zeros_like(bank['vr'])
        for mb in range(n_mbins):
            M = M_MIDS[mb]; rs = Ar * 1.05 * np.sqrt(M / 1e8)
            kv = hernquist_M2D_scalar(bank['b'][mb], M, rs) / bank['b'][mb]
            dp1_b[mb] = bank['p1'][mb] * kv; dp2_b[mb] = bank['p2'][mb] * kv; dvr_b[mb] = bank['vr'][mb] * kv
        precomp.append((dp1_b, dp2_b, dvr_b))
    out = {}
    idx = 0; n_st = len(_BANKS)
    for fn in fn_chunk:
        for lm in logMhm_list:
            idx += 1
            rng = np.random.default_rng(seed + idx)
            Mhm = 10.0**lm if lm > 0.5 else 0.0
            rb = np.zeros(16)
            for mb in range(16):
                mg = np.geomspace(10**LOGM_EDGES[mb], 10**LOGM_EDGES[mb+1], 18)
                supp = (1.0 + 2.7 * Mhm / mg)**(-0.99) if Mhm > 0 else np.ones_like(mg)
                rb[mb] = simpson(5.0*1.05*np.sqrt(mg/1e8) * fn * A0_CDM * (mg/M0_AQ)**(-1.9) * supp, x=mg)
            supp_f = (1.0 + 2.7 * Mhm / M_FINE)**(-0.99) if Mhm > 0 else np.ones_like(M_FINE)
            f_sub = float(fn * A0_CDM * simpson(M_FINE * (M_FINE/M0_AQ)**(-1.9) * supp_f, x=M_FINE) / 1.3e12)
            tLa = 0.0
            for si, bank in enumerate(_BANKS):
                dp1_b, dp2_b, dvr_b = precomp[si]
                La, _, _, _, _ = _score_realizations(bank, dp1_b, dp2_b, dvr_b, bank['rate_prefac'] * rb, n_real, 30.0, 'cut30', rng)
                tLa += La
            out[(float(fn), float(lm))] = (tLa / n_st, f_sub)
    return float(Ar), out

def trapz_quantiles(x, pdf, qs):
    x = np.asarray(x, dtype=float); pdf = np.maximum(np.asarray(pdf, dtype=float), 0.0)
    seg = 0.5 * (pdf[:-1] + pdf[1:]) * np.diff(x)
    cdf = np.concatenate([[0.0], np.cumsum(seg)])
    if cdf[-1] <= 0.0:
        return np.full(len(qs), np.nan)
    return np.interp(qs, cdf / cdf[-1], x)

# =============================================================================
# 6. Validation Suite (Orbit, Delos Fig. 12, Fig. 11, STM vs Full 3D NL)
# =============================================================================
def run_validations():
    print("=== VALIDATION SUITE ===")
    # (V1) Delos (2025, arXiv:2506.03240) Fig. 12 benchmark: mX=10 keV, M=3e8 Msun, z=2 -> A ~ 3.8e6 Msun/kpc^1.5
    wm10 = ThermalWDM(10.0, 'VA23')
    A_bench, _ = wm10.cusp_A_and_scatter(3e8, 2.0)
    rel_A = abs(A_bench - 3.8e6) / 3.8e6
    print(f"  [V1] Delos (2025) Fig. 12 benchmark (10 keV, 3e8 Msun, z=2): A = {A_bench:.3e} vs 3.80e6 Msun/kpc^1.5 (rel diff {100*rel_A:.2f}%)")
    assert rel_A < 0.02, f"Delos Fig. 12 benchmark failed: {A_bench}"

    # (V2) GD-1 progenitor position & orbit in Gala MilkyWayPotential2022
    p1_p, p2_p, vr_p, d_p = gc_to_gd1_obs(GD1_PROG_POS[None], GD1_PROG_VEL[None])
    st_v = generate_gd1_stream(2e4, 5000.0, n_pairs=450, seed=42)
    r_orb = np.linalg.norm(st_v['prog_traj'][:, :3], axis=1)
    rp_gd1, ra_gd1, rm_gd1 = float(np.min(r_orb)), float(np.max(r_orb)), float(np.mean(r_orb))
    print(f"  [V2] GD-1 MW2022 orbit: phi1={p1_p[0]:.2f} deg, phi2={p2_p[0]:.2f} deg, r_p={rp_gd1:.2f} kpc, r_a={ra_gd1:.2f} kpc, <r>={rm_gd1:.2f} kpc")
    assert abs(p1_p[0] + 21.0) < 0.5 and abs(p2_p[0]) < 0.2 and 13.5 < rp_gd1 < 14.5 and 22.0 < ra_gd1 < 23.2

    # (V3) Embedded Fig. 11 posteriors match Nibauer+26 medians & unit areas
    for cut in ('cut30', 'cut15'):
        meds = []
        for bi in range(3):
            e, h = FIG11_DATA[(cut, bi)]
            area = float(np.sum(h * np.diff(e)))
            assert abs(area - 1.0) < 1e-3, f"Fig 11 area error: {area}"
            cdf = np.concatenate([[0.0], np.cumsum(h * np.diff(e))])
            meds.append(float(np.interp(0.5, cdf / cdf[-1], e)))
        print(f"  [V3] Embedded Fig. 11 ({cut}) medians = {[round(m, 2) for m in meds]} km/s (unit area verified)")
    assert abs(meds[1] - 2.25) < 0.05

    # (V4) Linear STM + exact 2D projected-mass impulse vs FULL 3D non-linear moving-perturber integration
    # Test a tidally-stripped 5 keV WDM prompt-cusp subhalo (M_inf=3e8, z_acc=2, orbit 14/45 kpc, b=80 pc, t=-800 Myr)
    wm5 = ThermalWDM(5.0, 'VA23')
    A5, _ = wm5.cusp_A_and_scatter(3e8, 2.0)
    c5 = c200_wdm_bose16(3e8, 2.0, wm5.Mhm) * 1.15
    st5 = evolve_and_project_subhalo(3e8, c5, A5 * 1.20, 2.0, 14.0, 45.0, return_3d=True)
    t_desc = np.linspace(0.0, -1000.0, 201)
    W_h, M_h = integrate_backward_with_stm(st_v['w_final'], t_desc)
    idx_imp = 160; t_imp = t_desc[idx_imp]; w_imp = W_h[idx_imp]
    act = st_v['t_strip'] < t_imp
    site_k = int(np.argmin(np.abs(st_v['phi1'] + 30.0) + np.where(act, 0.0, 1e6)))
    x_s, v_s = w_imp[site_k, :3], w_imp[site_k, 3:]
    T_hat = v_s / np.linalg.norm(v_s)
    B_hat = np.cross(x_s, v_s); B_hat /= np.linalg.norm(B_hat)
    N_hat = np.cross(B_hat, T_hat)
    X_sub0 = x_s + 0.08 * N_hat; V_sub0 = v_s + (220.0 * KMS_TO_KPC_MYR) * B_hat

    dx = w_imp[:, :3] - X_sub0[None, :]; dv = w_imp[:, 3:] - V_sub0[None, :]
    vrel2 = np.sum(dv**2, axis=1); vrel = np.sqrt(np.maximum(vrel2, 1e-12))
    dt_ca = -np.sum(dx * dv, axis=1) / np.maximum(vrel2, 1e-12)
    b_vec = dx + dv * dt_ca[:, None]; b_mag = np.sqrt(np.sum(b_vec**2, axis=1) + 1e-10)
    M2D_v = np.interp(b_mag, st5['b_grid'], st5['M2D'], left=0.0, right=st5['M_bound'])
    dv_k = np.where((act & (np.abs(dt_ca) < 125.0))[:, None], -(2.0*G_KPC_MYR*M2D_v/(b_mag**2*vrel))[:, None]*b_vec, 0.0)
    w_lin = st_v['w_final'] + np.einsum('nij,nj->ni', M_h[idx_imp], dv_k)
    p1_lin, _, vr_lin, _ = gc_to_gd1_obs(w_lin[:, :3], w_lin[:, 3:])

    # Full 3D non-linear integration from t=-900 Myr to t=0
    idx_st = 180; t_start = t_desc[idx_st]; q = W_h[idx_st, :, :3].copy(); p = W_h[idx_st, :, 3:].copy()
    cbrt2 = 2.0**(1.0/3.0); w1 = 1.0/(2.0-cbrt2); w0 = -cbrt2*w1
    cs = [0.5*w1, 0.5*(w0+w1), 0.5*(w0+w1), 0.5*w1]; ds = [w1, w0, w1]
    qs, ps = X_sub0.copy(), V_sub0.copy(); dt_sb = (t_start - t_imp) / 80
    for _ in range(80):
        for c_k, d_k in zip(cs[:3], ds):
            qs += c_k*dt_sb*ps; ps += d_k*dt_sb*mw2022_acc_vec(qs[None])[0]
        qs += cs[3]*dt_sb*ps
    n_fw = 720; dt_fw = (-t_start) / n_fw
    for step in range(n_fw):
        on = abs(t_start + step * dt_fw - t_imp) < 120.0
        for c_k, d_k in zip(cs[:3], ds):
            q += c_k*dt_fw*p; qs += c_k*dt_fw*ps
            a_tot = mw2022_acc_vec(q)
            if on:
                dd = q[act] - qs[None, :]; rr = np.sqrt(np.sum(dd**2, axis=1) + 1e-8)
                Mr = np.interp(rr, st5['r'], st5['M_enc'], left=0.0, right=st5['M_bound'])
                a_tot[act] += -(G_KPC_MYR * Mr / rr**3)[:, None] * dd
            p += d_k*dt_fw*a_tot; ps += d_k*dt_fw*mw2022_acc_vec(qs[None])[0]
        q += cs[3]*dt_fw*p; qs += cs[3]*dt_fw*ps
    p1_nl, _, vr_nl, _ = gc_to_gd1_obs(q, p)
    pvr = np.poly1d(st_v['c_vr'])
    dvr_lin = vr_lin - pvr(p1_lin); dvr_nl = vr_nl - pvr(p1_nl); dvr_0 = st_v['v_gsr'] - pvr(st_v['phi1'])
    corr = float(np.corrcoef(dvr_lin - dvr_0, dvr_nl - dvr_0)[0, 1])
    bins = [(-60, -40), (-40, -20), (-20, 0)]
    s_lin = [float(np.std(dvr_lin[(p1_lin>=a)&(p1_lin<b)&(np.abs(dvr_lin)<30)])) for a, b in bins]
    s_nl  = [float(np.std(dvr_nl[(p1_nl>=a)&(p1_nl<b)&(np.abs(dvr_nl)<30)])) for a, b in bins]
    max_diff = max(abs(a - b) for a, b in zip(s_lin, s_nl))
    print(f"  [V4] STM+impulse vs Full 3D NL (stripped 5 keV +cusp, Mb={st5['M_bound']:.2e}, y={st5['y']:.2f}): "
          f"r={corr:.4f}, s_lin={[round(x,3) for x in s_lin]}, s_nl={[round(x,3) for x in s_nl]}, max_diff={max_diff:.3f} km/s")
    assert corr > 0.80 and max_diff < 0.20

# =============================================================================
# 7. Main Execution: Baseline + WDM Prompt-Cusp Refit + Joint Structure + Systematics
# =============================================================================
if __name__ == '__main__':
    T0 = time.time()
    N_WORKERS = min(64, os.cpu_count() or 4)
    print(f"PC-006477 Standalone Verification (using {N_WORKERS} CPU workers)")
    print(f"Stucker+22 field HMF parameters (beta=2.1): a={ST22_FIELD[0]:.4f}, b={ST22_FIELD[1]:.4f}, c={ST22_FIELD[2]:.4f}\n")

    run_validations()

    # Step 0: Build 6 calibrated GD-1 stream geometry banks in parallel!
    t0 = time.time()
    stream_specs = [(i_m, i_a, M_p, age) for i_m, M_p in enumerate([2e4, 1e5])
                    for i_a, age in enumerate([3500.0, 5000.0, 8000.0])]
    with ProcessPoolExecutor(max_workers=min(6, N_WORKERS)) as ex:
        _BANKS = list(ex.map(build_one_stream_bank, stream_specs))
    print(f"\n[Step 0] 6 calibrated GD-1 geometry banks built in {time.time()-t0:.1f}s")

    # Step 1: Synthesize all evolved subhalo populations (extended down to m_X = 0.5 keV!)
    t1 = time.time()
    m_grid_main = [0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 15.0, 25.0, np.inf]
    m_grid_C    = [2.0, 3.0, 4.0, 5.0, 8.0, 15.0]
    A_grid_C    = [0.2, 0.4, 0.7, 1.0, 2.0, 4.0]
    m_grid_sys  = [0.6, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 8.0, 15.0, np.inf]

    pop_specs = {}
    def add_pop(tag, mX, use_cusp, A_scale=1.0, b_A=1.20, b_c=1.15, tide_scale=1.0,
                unstripped=False, hmf_model='stucker22_field', tf_model='VA23', orbit_mode='fiducial'):
        ng = (tide_scale, unstripped, orbit_mode, b_c)
        pop_specs[(tag, ng)] = (mX, use_cusp, A_scale, b_A, b_c, tide_scale, unstripped, hmf_model, tf_model, orbit_mode)

    for mX in m_grid_main:
        add_pop(f"fid_cusp_{mX}", mX, True)
        if not np.isinf(mX):
            add_pop(f"fid_nocusp_{mX}", mX, False)
    for mX in m_grid_C:
        for Asc in A_grid_C:
            add_pop(f"gridC_{mX}_{Asc}", mX, True, A_scale=Asc)
    for mX in m_grid_sys:
        add_pop(f"sys_unstrip_{mX}",    mX, True, unstripped=True)
        add_pop(f"sys_strongtide_{mX}", mX, True, tide_scale=2.0, orbit_mode='inner')
        add_pop(f"sys_nobias_{mX}",     mX, True, b_A=1.0, b_c=1.0)
        add_pop(f"sys_soft07_{mX}",     mX, True, A_scale=0.7)
        add_pop(f"sys_lovell14_{mX}",   mX, True, hmf_model='lovell14')
        add_pop(f"sys_v05_{mX}",        mX, True, tf_model='V05')

    keys_list = list(pop_specs.keys())
    with ProcessPoolExecutor(max_workers=N_WORKERS) as ex:
        pop_res = list(ex.map(synthesize_population, [pop_specs[k] for k in keys_list]))
    _POPS = dict(zip(keys_list, pop_res))
    _CDM_M_NORM = {}
    for k, pop in _POPS.items():
        if np.isinf(pop['m_keV']) and k[1] not in _CDM_M_NORM:
            _CDM_M_NORM[k[1]] = float(pop['raw_M_tot'])
    print(f"[Step 1] Synthesized {len(_POPS)} evolved subhalo populations in {time.time()-t1:.1f}s")

    # Table 1: Population Diagnostics
    ng_fid = (1.0, False, 'fiducial', 1.15)
    cdm_M_fid = _CDM_M_NORM[ng_fid]
    cdm_N_fid = _POPS[(f"fid_cusp_{np.inf}", ng_fid)]['raw_N_bin']
    print("\n=== TABLE 1: Evolved Subhalo Population Diagnostics (MW2022 + Du+24 Finite-Time Tides) ===")
    print(f"{'Model':21s} | {'logMhm':>6s} | {'fsub/CDM':>8s} | {'N7/CDM':>6s} | {'fb(1e7)':>7s} | {'y(1e7)':>6s} | {'Vmax7':>5s} | {'rmax7':>6s} | {'cV(1e7)':>8s} | {'Ar_eq7':>6s} | {'Ar_eq8':>6s}")
    for tag, label in [
        (f"fid_cusp_{np.inf}", "CDM NFW (evolved)"),
        ("fid_cusp_1.0",  "WDM 1.0 keV +cusp"), ("fid_nocusp_1.0", "WDM 1.0 keV NOcusp"),
        ("fid_cusp_2.0",  "WDM 2.0 keV +cusp"), ("fid_nocusp_2.0", "WDM 2.0 keV NOcusp"),
        ("fid_cusp_3.0",  "WDM 3.0 keV +cusp"), ("fid_nocusp_3.0", "WDM 3.0 keV NOcusp"),
        ("fid_cusp_4.0",  "WDM 4.0 keV +cusp"), ("fid_nocusp_4.0", "WDM 4.0 keV NOcusp"),
        ("fid_cusp_5.0",  "WDM 5.0 keV +cusp"), ("fid_nocusp_5.0", "WDM 5.0 keV NOcusp"),
        ("fid_cusp_6.0",  "WDM 6.0 keV +cusp"), ("fid_nocusp_6.0", "WDM 6.0 keV NOcusp"),
        ("fid_cusp_8.0",  "WDM 8.0 keV +cusp"), ("fid_cusp_10.0",  "WDM 10 keV +cusp"),
        ("fid_cusp_15.0", "WDM 15 keV +cusp"),  ("fid_cusp_25.0",  "WDM 25 keV +cusp"),
    ]:
        p = _POPS[(tag, ng_fid)]; d7 = p['diag']['1e7']; d8 = p['diag']['1e8']
        lm = np.log10(p['Mhm']) if p['Mhm'] > 0 else 0.0
        n7r = p['raw_N_bin'][8] / max(cdm_N_fid[8], 1e-30)
        print(f"{label:21s} | {lm:6.2f} | {p['raw_M_tot']/cdm_M_fid:8.4f} | {n7r:6.3f} | "
              f"{d7['fb_med']:7.4f} | {d7['y_med']:6.2f} | {d7['Vmax_med']:5.2f} | {d7['rmax_pc_med']:5.1f}p | "
              f"{d7['cV_med']:8.1e} | {d7['Ar_eq']:6.2f} | {d8['Ar_eq']:6.2f}")

    # Step 2: Run all WDM/CDM/Model-C/Systematics GD-1 Likelihood Evaluations in Parallel
    t2 = time.time()
    fn_grid_main = list(np.geomspace(0.05, 3.0, 11))
    fn_grid_C    = list(np.geomspace(0.08, 3.0, 8))
    fn_grid_sys  = list(np.geomspace(0.05, 3.0, 9))

    lik_tasks = []
    for i, mX in enumerate(m_grid_main):
        lik_tasks.append(((f"fid_cusp_{mX}", ng_fid), fn_grid_main, 'cut30', 500, 10000 + 100*i))
        lik_tasks.append(((f"fid_cusp_{mX}", ng_fid), fn_grid_main, 'cut15', 360, 20000 + 100*i))
        if not np.isinf(mX):
            lik_tasks.append(((f"fid_nocusp_{mX}", ng_fid), fn_grid_main, 'cut30', 500, 30000 + 100*i))
    idx_c = 0
    for mX in m_grid_C:
        for Asc in A_grid_C:
            idx_c += 1
            lik_tasks.append(((f"gridC_{mX}_{Asc}", ng_fid), fn_grid_C, 'cut30', 300, 40000 + 100*idx_c))
    # Also evaluate CDM on fn_grid_C for exact Model C comparison
    lik_tasks.append(((f"fid_cusp_{np.inf}", ng_fid), fn_grid_C, 'cut30', 400, 55000))
    sys_defs = [
        ("sys_unstrip",    (1.0, True,  'fiducial', 1.15)),
        ("sys_strongtide", (2.0, False, 'inner',    1.15)),
        ("sys_nobias",     (1.0, False, 'fiducial', 1.00)),
        ("sys_soft07",     (1.0, False, 'fiducial', 1.15)),
        ("sys_lovell14",   (1.0, False, 'fiducial', 1.15)),
        ("sys_v05",        (1.0, False, 'fiducial', 1.15)),
    ]
    idx_s = 0
    for stag, sng in sys_defs:
        for mX in m_grid_sys:
            idx_s += 1
            lik_tasks.append(((f"{stag}_{mX}", sng), fn_grid_sys, 'cut30', 320, 60000 + 100*idx_s))

    with ProcessPoolExecutor(max_workers=N_WORKERS) as ex:
        lik_raw = list(ex.map(eval_pop_likelihood_worker, lik_tasks))
    LIK = {}
    for (k, c, v) in lik_raw:
        if (k, c) in LIK:
            LIK[(k, c)].update(v)
        else:
            LIK[(k, c)] = v
    print(f"\n[Step 2] Finished {len(lik_tasks)} WDM/CDM/Model-C/Systematics likelihood blocks in {time.time()-t2:.1f}s")

    # Step 3: Baseline Nibauer+26 Model I Hernquist Reproduction (parallelized across 50 chunks!)
    t3 = time.time()
    fn_h = list(np.geomspace(0.03, 3.0, 10))
    lm_h = list(np.linspace(1.0, 10.0, 11))
    Ar_h = list(np.geomspace(0.1, 2.0, 10))
    h_tasks = []
    for ia, ar in enumerate(Ar_h):
        for ic in range(5):
            h_tasks.append((ar, fn_h[2*ic:2*ic+2], lm_h, 250, 90000 + 500*ia + 50*ic))
    with ProcessPoolExecutor(max_workers=N_WORKERS) as ex:
        h_chunks = list(ex.map(eval_hernquist_chunk_worker, h_tasks))
    h_res = {float(ar): {} for ar in Ar_h}
    for ar, d in h_chunks:
        h_res[ar].update(d)
    print(f"[Step 3] Baseline Hernquist 10x11x10 grid finished in {time.time()-t3:.1f}s")

    # =========================================================================
    # ANALYSIS 1: Baseline Hernquist Reproduction
    # =========================================================================
    L_H = np.zeros((len(fn_h), len(lm_h), len(Ar_h)))
    F_H = np.zeros_like(L_H)
    for k_a, ar in enumerate(Ar_h):
        for i_f, fn in enumerate(fn_h):
            for j_m, lm in enumerate(lm_h):
                L_H[i_f, j_m, k_a], F_H[i_f, j_m, k_a] = h_res[ar][(fn, lm)]
    wf = np.ones(len(fn_h)); wf[0] = wf[-1] = 0.5
    wm = np.ones(len(lm_h)); wm[0] = wm[-1] = 0.5
    wa = np.ones(len(Ar_h)); wa[0] = wa[-1] = 0.5
    P_H = (L_H * wf[:, None, None] * wm[None, :, None] * wa[None, None, :])
    P_H /= np.sum(P_H)
    mhm95_H = float(trapz_quantiles(lm_h, np.sum(L_H * wf[:, None, None] * wa[None, None, :], axis=(0, 2)), [0.95])[0])
    ar16_H, ar50_H, ar84_H, ar95_H = 10.0**trapz_quantiles(np.log10(Ar_h), np.sum(L_H * wf[:, None, None] * wm[None, :, None], axis=(0, 1)), [0.16, 0.50, 0.84, 0.95])
    ord_f = np.argsort(F_H.ravel())
    f05_H, f16_H, f50_H, f84_H = np.interp([0.05, 0.16, 0.50, 0.84], np.cumsum(P_H.ravel()[ord_f]), F_H.ravel()[ord_f])
    i_fn1_h = int(np.argmin(np.abs(np.array(fn_h) - 1.0)))
    i_ar1_h = int(np.argmin(np.abs(np.array(Ar_h) - 1.0)))
    i_ar03_h = int(np.argmin(np.abs(np.array(Ar_h) - 0.3)))
    L_H_cdm1, L_H_cdm03 = float(L_H[i_fn1_h, 0, i_ar1_h]), float(L_H[i_fn1_h, 0, i_ar03_h])

    print("\n=== ANALYSIS 1: Baseline Nibauer+26 Model I (Smooth Hernquist) Reproduction ===")
    print(f"  f_sub = {f50_H:.3f} +{f84_H-f50_H:.3f}/-{f50_H-f16_H:.3f} (68%), >{f05_H:.4f} (95%)  [Nibauer+26: 0.05 +0.08/-0.03, >0.005]")
    print(f"  log10(M_hm/Msun) < {mhm95_H:.2f} (95%, prior [1,10])                           [Nibauer+26: < 8.6]")
    print(f"  r_s/r_s,cdm (marg) = {ar50_H:.2f} +{ar84_H-ar50_H:.2f}/-{ar50_H-ar16_H:.2f}, < {ar95_H:.2f} (95%)   [Nibauer+26: < 1.0 (95%)]")
    for f_tgt, hw in [(0.015, 0.008), (0.060, 0.020), (0.075, 0.025), (0.150, 0.045)]:
        sl = (F_H >= f_tgt - hw) & (F_H <= f_tgt + hw)
        pm = np.array([np.sum((L_H * wf[:, None, None] * wa[None, None, :])[:, j, :][sl[:, j, :]]) for j in range(len(lm_h))])
        pa = np.array([np.sum((L_H * wf[:, None, None] * wm[None, :, None])[:, :, k][sl[:, :, k]]) for k in range(len(Ar_h))])
        m95_s = float(trapz_quantiles(lm_h, pm, [0.95])[0])
        a16, a50, a84, a95 = 10.0**trapz_quantiles(np.log10(Ar_h), pa, [0.16, 0.50, 0.84, 0.95])
        print(f"  Sliced f_sub~{f_tgt:.3f}: log10(M_hm) < {m95_s:.2f} (95%) | r_s/r_s,cdm = {a50:.2f} +{a84-a50:.2f}/-{a50-a16:.2f} (<{a95:.2f} 95%)")
    print(f"  Hernquist CDM (f_norm~1): L(Ar=1.0)={L_H_cdm1:.4e}, L(Ar=0.3)={L_H_cdm03:.4e}, Ratio={L_H_cdm03/L_H_cdm1:.2f}x")

    # =========================================================================
    # ANALYSIS 2: Primary WDM + Prompt Cusps vs Cusp-Less WDM vs Evolved CDM
    # =========================================================================
    def mX_from_logMhm(lm_val, tf_model='VA23'):
        return float(brentq(lambda m: np.log10(ThermalWDM(m, tf_model=tf_model).Mhm) - lm_val, 0.2, 200.0))

    def summarize_2d(prefix, m_list, fn_list, ng, cut='cut30', use_desi=False, tf_model='VA23'):
        L2 = np.zeros((len(m_list), len(fn_list)))
        F2 = np.zeros_like(L2)
        lm_arr = np.zeros(len(m_list))
        for im, mX in enumerate(m_list):
            ktag = f"{prefix}_{mX}"
            if ((ktag, ng), cut) not in LIK:
                ktag = f"fid_cusp_{np.inf}"
            rec = LIK[((ktag, ng), cut)]
            lm_arr[im] = np.log10(_POPS[(ktag, ng)]['Mhm']) if _POPS[(ktag, ng)]['Mhm'] > 0 else 1.0
            for j, fn in enumerate(fn_list):
                d = rec[float(fn)]
                L2[im, j] = d['L_desi'] if use_desi else d['L_avg']
                F2[im, j] = d['f_sub']
        wfn = np.ones(len(fn_list)); wfn[0] = wfn[-1] = 0.5; wfn /= np.sum(wfn)
        L_marg = L2 @ wfn
        L_cdm_marg = float(L_marg[-1])

        ord_m = np.argsort(lm_arr); lm_s = lm_arr[ord_m]; L_s = L_marg[ord_m]
        def mhm_ul(lm_min, lm_max=10.0, q=0.95):
            xg = np.linspace(lm_min, lm_max, 600)
            yg = np.interp(xg, lm_s, L_s, left=L_s[0], right=L_s[-1])
            return float(trapz_quantiles(xg, yg, [q])[0])
        ul95_4 = mhm_ul(4.0, 10.0, 0.95); ul68_4 = mhm_ul(4.0, 10.0, 0.68)
        ul95_1 = mhm_ul(1.0, 10.0, 0.95)

        # Uniform 1/m_X prior over full extended range [0, 1/m_min] (interior to grid!)
        inv_m = np.array([0.0 if np.isinf(m) else 1.0/m for m in m_list])
        ord_im = np.argsort(inv_m); im_s = inv_m[ord_im]; Lim_s = L_marg[ord_im]
        inv95, inv68 = trapz_quantiles(im_s, Lim_s, [0.95, 0.68])

        # Prior-independent likelihood-ratio 2-sigma bound: -2 Delta ln L = 3.84 -> L/L_CDM = exp(-1.92) = 0.1466
        # and 1-sigma bound: L/L_CDM = exp(-0.5) = 0.6065, plus 1:10 Jeffreys threshold (0.10)
        def lr_mass_thresh(L_vec_im, thresh):
            rat = L_vec_im / max(L_vec_im[0], 1e-30)
            # Find first index where rat drops below thresh (from CDM upward in 1/m_X)
            for k in range(1, len(rat)):
                if rat[k] < thresh:
                    im_t = np.interp(thresh, [rat[k], rat[k-1]], [im_s[k], im_s[k-1]])
                    return float(1.0 / max(im_t, 1e-6))
            return float(1.0 / im_s[-1])

        m_1sig_LR = lr_mass_thresh(Lim_s, np.exp(-0.5))
        m_2sig_LR = lr_mass_thresh(Lim_s, np.exp(-1.92))
        m_B10_LR  = lr_mass_thresh(Lim_s, 0.10)

        sliced = {}
        lfn = np.log(fn_list)
        for fn_t in (0.5, 1.0, 2.0):
            L_sl = np.array([np.interp(np.log(fn_t), lfn, L2[im]) for im in range(len(m_list))])
            xg = np.linspace(4.0, 10.0, 600)
            yg = np.interp(xg, lm_s, L_sl[ord_m], left=L_sl[ord_m][0], right=L_sl[ord_m][-1])
            u95 = float(trapz_quantiles(xg, yg, [0.95])[0])
            im95 = float(trapz_quantiles(im_s, L_sl[ord_im], [0.95])[0])
            sliced[fn_t] = dict(
                logMhm95=u95, m95_log4=mX_from_logMhm(u95, tf_model), m95_inv=float(1.0/im95),
                m_2sig_LR=lr_mass_thresh(L_sl[ord_im], np.exp(-1.92)),
                m_1sig_LR=lr_mass_thresh(L_sl[ord_im], np.exp(-0.5)),
                L_cdm=float(L_sl[-1])
            )

        # Marginalized f_sub (under uniform 1/m_X x log-uniform f_norm)
        dim = np.gradient(im_s); W2 = dim[:, None] * wfn[None, :]
        P2 = L2[ord_im] * W2; P2 /= np.sum(P2)
        Fo = F2[ord_im].ravel(); Po = P2.ravel(); of = np.argsort(Fo)
        f05, f16, f50, f84 = np.interp([0.05, 0.16, 0.50, 0.84], np.cumsum(Po[of]), Fo[of])

        return dict(m_list=m_list, lm_arr=lm_arr, L_marg=L_marg, L_cdm_marg=L_cdm_marg, L2=L2,
                    ul95_4=ul95_4, ul68_4=ul68_4, ul95_1=ul95_1,
                    m95_log4=mX_from_logMhm(ul95_4, tf_model), m95_log1=mX_from_logMhm(ul95_1, tf_model),
                    m95_inv=float(1.0/inv95), m68_inv=float(1.0/inv68),
                    m_1sig_LR=m_1sig_LR, m_2sig_LR=m_2sig_LR, m_B10_LR=m_B10_LR,
                    sliced=sliced, fsub_q=(float(f05), float(f16), float(f50), float(f84)))

    res_cusp   = summarize_2d("fid_cusp",   m_grid_main, fn_grid_main, ng_fid, 'cut30')
    res_nocusp = summarize_2d("fid_nocusp", m_grid_main, fn_grid_main, ng_fid, 'cut30')
    res_cut15  = summarize_2d("fid_cusp",   m_grid_main, fn_grid_main, ng_fid, 'cut15')
    res_desi   = summarize_2d("fid_cusp",   m_grid_main, fn_grid_main, ng_fid, 'cut30', use_desi=True)

    L_ev_cdm1 = res_cusp['sliced'][1.0]['L_cdm']
    print("\n=== ANALYSIS 2: Physically Consistent WDM + Prompt Cusps vs Cusp-Less WDM vs Evolved CDM NFW ===")
    print(f"  [Discovery 1] Tidal stripping of CDM NFW vs Unstripped Hernquist (at f_norm=1.0):")
    print(f"    L(Hernquist CDM, Ar=1.0)    = {L_H_cdm1:.4e}")
    print(f"    L(Hernquist Compact, Ar=0.3)= {L_H_cdm03:.4e}  (vs H1: {L_H_cdm03/L_H_cdm1:.2f}x)")
    print(f"    L(Evolved CDM NFW, Du+24)   = {L_ev_cdm1:.4e}  (vs H1: {L_ev_cdm1/L_H_cdm1:.2f}x, vs H0.3: {L_ev_cdm1/L_H_cdm03:.2f}x)")

    print(f"\n  [Discovery 2] Bayes Factors B(m_X / Evolved CDM) & Prompt-Cusp Rescue Factor B(+cusp / NOcusp):")
    print(f"  {'m_X [keV]':>9s} | {'logMhm':>6s} | {'B_marg(+c/CDM)':>14s} | {'B_marg(nc/CDM)':>14s} | {'B_marg(+c/nc)':>13s} | {'B_fn1(+c/CDM)':>13s} | {'B_fn1(nc/CDM)':>13s} | {'B_fn1(+c/nc)':>12s} | {'medMaxSig':>9s}")
    i_fn1 = int(np.argmin(np.abs(np.array(fn_grid_main) - 1.0)))
    for im, mX in enumerate(m_grid_main):
        lm = res_cusp['lm_arr'][im]
        bmc = res_cusp['L_marg'][im] / res_cusp['L_cdm_marg']
        bmn = res_nocusp['L_marg'][im] / res_nocusp['L_cdm_marg']
        b1c = res_cusp['L2'][im, i_fn1] / res_cusp['L2'][-1, i_fn1]
        b1n = res_nocusp['L2'][im, i_fn1] / res_nocusp['L2'][-1, i_fn1]
        msig = LIK[((f"fid_cusp_{mX}", ng_fid), 'cut30')][float(fn_grid_main[i_fn1])]['med_max_sig']
        print(f"  {mX:9.2f} | {lm:6.2f} | {bmc:14.4f} | {bmn:14.4f} | {bmc/max(bmn,1e-12):12.2f}x | "
              f"{b1c:13.4f} | {b1n:13.4f} | {b1c/max(b1n,1e-12):11.2f}x | {msig:6.2f} km/s")

    print(f"\n  [Discovery 3] WDM Mass & Half-Mode Mass Constraints (Fully Interior to 0.5-inf keV Grid):")
    for lbl, R in [
        ("WDM + Prompt Cusps (Fiducial, |dvr|<30)", res_cusp),
        ("WDM NO Cusps (A=0 Control, |dvr|<30)",    res_nocusp),
        ("WDM + Prompt Cusps (Tight |dvr|<15)",     res_cut15),
        ("WDM + Prompt Cusps (DESI DR2 thin)",      res_desi),
    ]:
        f05, f16, f50, f84 = R['fsub_q']
        print(f"  {lbl}:")
        print(f"    Prior-indep LR:       m_X > {R['m_2sig_LR']:.2f} keV (2-sig, B<0.147), > {R['m_B10_LR']:.2f} keV (B<0.10), > {R['m_1sig_LR']:.2f} keV (1-sig, B<0.607)")
        print(f"    Uniform 1/m_X prior:  m_X > {R['m95_inv']:.2f} keV (95%), > {R['m68_inv']:.2f} keV (68%)")
        print(f"    logMhm prior [4,10]:  log10(Mhm) < {R['ul95_4']:.2f} (95%, m_X > {R['m95_log4']:.2f} keV) | [1,10]: < {R['ul95_1']:.2f} (m_X > {R['m95_log1']:.2f} keV)")
        print(f"    Present-day f_sub:    {f50:.3f} +{f84-f50:.3f}/-{f50-f16:.3f} (68%), > {f05:.4f} (95%)")
        for fn_t in (0.5, 1.0, 2.0):
            s = R['sliced'][fn_t]
            print(f"    Sliced f_norm={fn_t:.1f}: logMhm< {s['logMhm95']:.2f} (m>{s['m95_log4']:.2f} [log4] | >{s['m95_inv']:.2f} [1/m] | >{s['m_2sig_LR']:.2f} [2s LR] | >{s['m_1sig_LR']:.2f} [1s LR])")

    # =========================================================================
    # ANALYSIS 3: Joint Abundance & Internal-Structure Refit (Model C)
    # =========================================================================
    print("\n=== ANALYSIS 3: Joint Abundance & Internal-Structure Refit (Model C: m_X, f_norm, A/A_CHR) ===")
    L3 = np.zeros((len(m_grid_C), len(fn_grid_C), len(A_grid_C)))
    for im, mX in enumerate(m_grid_C):
        for ka, Asc in enumerate(A_grid_C):
            rec = LIK[((f"gridC_{mX}_{Asc}", ng_fid), 'cut30')]
            for jf, fn in enumerate(fn_grid_C):
                L3[im, jf, ka] = rec[float(fn)]['L_avg']
    wfnC = np.ones(len(fn_grid_C)); wfnC[0] = wfnC[-1] = 0.5
    lm_C = np.array([np.log10(ThermalWDM(m).Mhm) for m in m_grid_C])
    oC = np.argsort(lm_C); dlmC = np.gradient(lm_C[oC])
    pdf_A_all = np.sum(L3[oC] * dlmC[:, None, None] * wfnC[None, :, None], axis=(0, 1))
    A16, A50, A84, A05, A95 = 10.0**trapz_quantiles(np.log10(A_grid_C), pdf_A_all, [0.16, 0.50, 0.84, 0.05, 0.95])
    print(f"  Global marginalized A/A_CHR (m_X in [2,15] keV): {A50:.2f} +{A84-A50:.2f}/-{A50-A16:.2f} (68%), [{A05:.2f}, {A95:.2f}] (90%)")
    j1C = int(np.argmin(np.abs(np.array(fn_grid_C) - 1.0)))
    L_cdm_C1 = LIK[((f"fid_cusp_{np.inf}", ng_fid), 'cut30')][float(fn_grid_C[j1C])]['L_avg']
    k1 = A_grid_C.index(1.0); k2 = A_grid_C.index(2.0); k4 = A_grid_C.index(4.0)
    for im, mX in enumerate(m_grid_C):
        pA = L3[im].T @ (wfnC / np.sum(wfnC))
        q16, q50, q84 = 10.0**trapz_quantiles(np.log10(A_grid_C), pA, [0.16, 0.50, 0.84])
        print(f"    m_X={mX:4.1f} keV: A/A_CHR = {q50:.2f} +{q84-q50:.2f}/-{q50-q16:.2f} (68%) | "
              f"at fn=1: B(A=1/CDM)={L3[im,j1C,k1]/L_cdm_C1:.3f}, B(A=2/CDM)={L3[im,j1C,k2]/L_cdm_C1:.3f}, B(A=4/CDM)={L3[im,j1C,k4]/L_cdm_C1:.3f}")

    # =========================================================================
    # ANALYSIS 4: Systematics Sensitivity Summary (All Interior to Grid!)
    # =========================================================================
    print("\n=== ANALYSIS 4: Systematics Sensitivity Summary ===")
    print(f"  {'Systematic Variant':38s} | {'m_2sLR':>7s} | {'m_1sLR':>7s} | {'m95(1/m)':>8s} | {'logMhm95[4]':>11s} | {'m95(log4)':>9s} | {'B_fn1(5/CDM)':>12s} | {'L_CDM/H1':>8s}")
    for lbl, stag, sng, tfm in [
        ("Fiducial (Du+24 tides, bias ON, St22)", "fid_cusp",       ng_fid, 'VA23'),
        ("Cusp-less WDM control (A=0)",           "fid_nocusp",     ng_fid, 'VA23'),
        ("S1: Unstripped pre-infall cusp-NFW",    "sys_unstrip",    (1.0, True,  'fiducial', 1.15), 'VA23'),
        ("S2: Strong tides (2x, inner orbits)",   "sys_strongtide", (2.0, False, 'inner',    1.15), 'VA23'),
        ("S3: Pre-infall bias OFF (bA=bc=1)",     "sys_nobias",     (1.0, False, 'fiducial', 1.00), 'VA23'),
        ("S4: Merger-softened cusps (0.7x A)",    "sys_soft07",     (1.0, False, 'fiducial', 1.15), 'VA23'),
        ("S5a: Lovell+14 SHMF (vs Stucker+22)",   "sys_lovell14",   (1.0, False, 'fiducial', 1.15), 'VA23'),
        ("S5b: Viel+05 transfer (vs VA23)",       "sys_v05",        (1.0, False, 'fiducial', 1.15), 'V05'),
    ]:
        ml = m_grid_main if stag.startswith("fid_") else m_grid_sys
        fl = fn_grid_main if stag.startswith("fid_") else fn_grid_sys
        R = summarize_2d(stag, ml, fl, sng, 'cut30', tf_model=tfm)
        i5 = ml.index(5.0); j1 = int(np.argmin(np.abs(np.array(fl) - 1.0)))
        b5 = R['L2'][i5, j1] / R['L2'][-1, j1]
        print(f"  {lbl:38s} | {R['m_2sig_LR']:5.2f}kV | {R['m_1sig_LR']:5.2f}kV | {R['m95_inv']:6.2f}kV | "
              f"{R['ul95_4']:11.2f} | {R['m95_log4']:7.2f}kV | {b5:12.3f} | {R['sliced'][1.0]['L_cdm']/L_H_cdm1:7.2f}x")
    for lbl, R in [
        ("S6a: Tight GD-1 cut (|dvr|<15 km/s)",   res_cut15),
        ("S6b: DESI DR2 thin stream (2.30+-0.31)", res_desi),
    ]:
        i5 = m_grid_main.index(5.0); j1 = int(np.argmin(np.abs(np.array(fn_grid_main) - 1.0)))
        b5 = R['L2'][i5, j1] / R['L2'][-1, j1]
        print(f"  {lbl:38s} | {R['m_2sig_LR']:5.2f}kV | {R['m_1sig_LR']:5.2f}kV | {R['m95_inv']:6.2f}kV | "
              f"{R['ul95_4']:11.2f} | {R['m95_log4']:7.2f}kV | {b5:12.3f} | {'---':>8s}")

    # =========================================================================
    # SELF-VERIFYING ASSERTIONS (Every Headline Scientific Claim!)
    # =========================================================================
    # 1. Baseline Hernquist reproduction matches Nibauer+26 Model I
    assert 0.03 < f50_H < 0.10 and 0.002 < f05_H < 0.015, f"Baseline f_sub mismatch: {f50_H}, {f05_H}"
    assert 7.5 < mhm95_H < 8.9, f"Baseline M_hm mismatch: {mhm95_H}"
    assert L_H_cdm03 > 1.2 * L_H_cdm1, f"Baseline compactness preference lost: {L_H_cdm03/L_H_cdm1}"
    # 2. Evolved CDM NFW is more compact than Hernquist A_r=1 and improves GD-1 likelihood
    p_cdm = _POPS[(f"fid_cusp_{np.inf}", ng_fid)]
    assert 0.30 < p_cdm['diag']['1e7']['Ar_eq'] < 0.55 and 0.20 < p_cdm['diag']['1e8']['Ar_eq'] < 0.40
    assert L_ev_cdm1 > 1.2 * L_H_cdm1, f"Evolved CDM tidal boost failed: {L_ev_cdm1/L_H_cdm1}"
    # 3. Prompt cusps rescue WDM survival & compactness at 2-5 keV and relax 95% WDM bound vs cusp-less WDM
    p_3c = _POPS[("fid_cusp_3.0", ng_fid)]; p_3n = _POPS[("fid_nocusp_3.0", ng_fid)]
    assert p_3c['diag']['1e7']['fb_med'] > 1.8 * p_3n['diag']['1e7']['fb_med']
    assert p_3c['diag']['1e7']['cV_med'] > 1.8 * p_3n['diag']['1e7']['cV_med']
    assert res_cusp['ul95_4'] > res_nocusp['ul95_4'] + 0.15, "Prompt cusps should relax M_hm upper limit vs cusp-less WDM"
    assert res_cusp['m95_log4'] < res_nocusp['m95_log4'], "Prompt cusps should relax m_X lower limit vs cusp-less WDM"
    # 4. Warm masses <= 0.5 keV are strongly disfavored (interior to grid!) while >= 5 keV fit cleanly (B > 0.75)
    assert res_cusp['L_marg'][0] / res_cusp['L_cdm_marg'] < 0.15, "Warm edge (0.5 keV) not sufficiently suppressed"
    i_5 = m_grid_main.index(5.0)
    assert res_cusp['L_marg'][i_5] / res_cusp['L_cdm_marg'] > 0.75, "5 keV WDM+cusp should fit GD-1 well"
    # 5. Delos (2025) theoretical cusp amplitude A/A_CHR = 1 lies inside 68% CI of Model C
    assert A16 < 1.0 < A84, f"Theoretical A/A_CHR=1 outside 68% CI: [{A16}, {A84}]"

    elapsed = time.time() - T0
    print(f"\nALL ASSERTIONS PASSED! Total standalone wall time: {elapsed:.1f}s")
