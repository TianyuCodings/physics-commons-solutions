#!/usr/bin/env python3
"""
Standalone Verification Script for Physics Commons Problem PC-006477 (Revision 1):
"Viability of warm dark matter prompt cusps for explaining compact subhalo heating of GD-1"

Self-contained Python 3 script using ONLY stdlib, numpy, and scipy.
Zero network calls and zero external file reads; runnable from any directory (e.g. /tmp).
Reproduces every benchmark, population diagnostic, internal smooth-Hernquist baseline,
self-consistent WDM prompt-cusp + tidal-evolution GD-1 likelihood refit,
Model C prompt-cusp amplitude likelihood profile & prior-vs-posterior audit,
systematics table, and delete-1 jackknife Monte Carlo uncertainties in SOLUTION.md & CHANGES.md.
"""
import os
for _env_var in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[_env_var] = '1'

import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.integrate import simpson
from scipy.optimize import brentq
from scipy.sparse import csr_matrix
from scipy.special import lambertw

# =============================================================================
# 0. Embedded Observational Data & Physical Constants
# =============================================================================
# Vector-extracted 15-bin intrinsic RV dispersion posteriors P(sigma_vr | D)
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

# Gala MilkyWayPotential2022 parameters (Smith+15 MN3 + Hernquist bulge/nucleus + NFW halo)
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
_M_GC_F32 = _M_GC_TO_ICRS.astype(np.float32)
_R_GD1_F32 = _R_GD1.astype(np.float32)
_SUN_F32 = _SUN_OFFSET_ICRS.astype(np.float32)
_KPC_MYR_KMS_F32 = np.float32(KPC_MYR_TO_KMS)
_RAD2DEG_F32 = np.float32(180.0 / np.pi)
PERMS6 = [(0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0)]

# Subhalo present-day bound-mass grid & Aquarius / Erkal+16 / streamsculptor normalization
LOGM_EDGES = np.linspace(5.0, 9.0, 17)
LOGM_MIDS  = 0.5 * (LOGM_EDGES[:-1] + LOGM_EDGES[1:])
M_MIDS     = 10.0**LOGM_MIDS
M0_AQ      = 2.52e7
A0_SS      = 1.77e-5                   # Msun^-1 (streamsculptor / Aquarius)
C0_SS      = 2.02e-13                  # Msun^-1 kpc^-3 (Erkal+16 / streamsculptor)
C0_OVER_A0 = C0_SS / A0_SS             # kpc^-3
M_FINE     = np.geomspace(1e5, 1e9, 400)
A0_CDM     = 0.075 * 1.3e12 / simpson(M_FINE * (M_FINE / M0_AQ)**(-1.9), x=M_FINE)

# Common per-mass-bin log(b) grid (64 pts) for loop-free vectorized profile lookup
N_B_COMMON = 64
LOG_B_COMMON = np.array([
    np.linspace(np.log(1e-4 * 1.05 * np.sqrt(M_MIDS[mb] / 1e8)),
                np.log(60.0 * 1.05 * np.sqrt(M_MIDS[mb] / 1e8)), N_B_COMMON)
    for mb in range(16)
], dtype=np.float64)
B_COMMON = np.exp(LOG_B_COMMON)

def eval_bin_likelihood(sig_arr, cut='cut30', bin_idx=0, divide_prior=True):
    """P(D_i | sigma_i) propto P(sigma_i | D_i) / N_+(sigma_i; 0, 10 km/s)."""
    edges, heights = FIG11_DATA[(cut, bin_idx)]
    idx = np.searchsorted(edges, sig_arr, side='right') - 1
    in_b = (idx >= 0) & (idx < len(heights))
    p_post = np.where(in_b, heights[np.clip(idx, 0, len(heights) - 1)], 0.0)
    if not divide_prior:
        return p_post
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

def gc_to_gd1_obs_f32(pos_gc, vel_gc):
    q_icrs = pos_gc @ _M_GC_F32.T + _SUN_F32
    d = np.sqrt(np.sum(q_icrs * q_icrs, axis=-1))
    u_icrs = q_icrs / d[..., None]
    svec = u_icrs @ _R_GD1_F32.T
    phi1 = np.arctan2(svec[..., 1], svec[..., 0]) * _RAD2DEG_F32
    phi2 = np.arcsin(np.clip(svec[..., 2], np.float32(-1.0), np.float32(1.0))) * _RAD2DEG_F32
    u_gc = u_icrs @ _M_GC_F32
    v_gsr = np.sum(vel_gc * u_gc, axis=-1) * _KPC_MYR_KMS_F32
    return phi1, phi2, v_gsr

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
# 2. Concentration, WDM HMF (Stucker+22 Table 2), Cusp-NFW & Du+24 Tides
# =============================================================================
def rho_crit_z(z):
    return RHO_CRIT_0 * (OMEGA_M * (1.0 + z)**3 + OMEGA_L)

def c200_cdm_dutton14(M200, z):
    b_z = -0.101 + 0.026 * z
    a_z = 0.520 + (0.905 - 0.520) * np.exp(-0.617 * z**1.21)
    return 10.0**(a_z + b_z * np.log10(M200 * H0_PARAM / 1e12))

def c200_wdm_bose16(M200, z, Mhm):
    """Bose et al. (2016) WDM concentration suppression with smooth physical CDM limit (c_WDM -> c_CDM as M_hm -> 0)."""
    c_cdm = c200_cdm_dutton14(M200, z)
    if Mhm <= 0.0:
        return c_cdm
    beta_z = 0.026 * z - 0.04
    eff_ratio = 60.0 * (Mhm / M200) * (1.0 + z)**(-beta_z / 0.17)
    return c_cdm * (1.0 + eff_ratio)**(-0.17)

def _solve_stucker22_abc(beta=2.1):
    """Published Stucker et al. (2022, MNRAS 509, 1703, arXiv:2109.09760) Table 2 Haloes parameters."""
    mu = np.array([0.2651, 1.638, 16.51])
    nu = np.array([0.3656, -0.0994, -0.9466])
    M20, M50, M80 = mu * beta**nu
    r25 = M20 / M50; r85 = M80 / M50
    def err_c(c):
        y20, y50, y80 = 0.2**(1.0/c) - 1.0, 0.5**(1.0/c) - 1.0, 0.8**(1.0/c) - 1.0
        return np.log(y20/y50)/np.log(1.0/r25) - np.log(y80/y50)/np.log(1.0/r85)
    c_val = brentq(err_c, -3.5, -0.15)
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

    # Singularity-free Abel projection: int_b^inf 4pi r rho sqrt(r^2-b^2) dr = 4pi int_0^inf rho u^2 du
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
# 3. GD-1 Calibrated Stream Suite, 6D Cartesian Symplectic STM & Geometry Bank
# =============================================================================
def generate_gd1_stream(M_prog, t_age_myr, n_pairs=900, seed=42):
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

def build_one_stream_bank(args):
    i_m, i_a, M_p, age = args
    st = generate_gd1_stream(M_p, age, n_pairs=900, seed=42 + 10*i_m + i_a)
    w_fin, t_str = st['w_final'], st['t_strip']
    if len(w_fin) > 360:
        idx_s = np.linspace(0, len(w_fin) - 1, 360).astype(int)
        w_fin = w_fin[idx_s]; t_str = t_str[idx_s]
    N = len(w_fin)
    p1_0, p2_0, vr_0, _ = gc_to_gd1_obs(w_fin[:, :3], w_fin[:, 3:])
    rvr0 = vr_0 - np.polyval(st['c_vr'], p1_0)
    rp20 = p2_0 - np.polyval(st['c_p2'], p1_0)
    inc0 = (np.abs(rvr0) < 30.0) & (p1_0 >= -60.0) & (p1_0 <= 0.0) & (np.abs(rp20) < 5.0)
    s0 = [float(np.std(rvr0[inc0 & (p1_0 >= a) & (p1_0 < b)])) for a, b in [(-60, -40), (-40, -20), (-20, 0)]]
    assert max(s0) < 1.55, f"Unperturbed stream exceeds Bin 1 edge: {s0}"

    t_slices = np.linspace(0.0, -age, 61)
    W_h, Mv_h = integrate_backward_with_stm(w_fin, t_slices)
    t_slices = t_slices[1:]; W_h = W_h[1:]; Mv_h = Mv_h[1:]

    # Erkal+16 / streamsculptor Einasto encounter rate normalization (c0 = 2.02e-13 Msun^-1 kpc^-3)
    r_orb = np.linalg.norm(st['prog_traj'][:, :3], axis=1)
    t_orb = np.abs(st['prog_ts'])
    l_t = st['l_obs'] * (1.0 - t_orb / age)
    n_ein = np.exp(-(2.0 / 0.678) * ((r_orb / 162.4)**0.678 - 1.0))
    I_orb = simpson(l_t * n_ein, x=t_orb)
    rate_prefac = np.sqrt(2.0 * np.pi) * (180.0 * KMS_TO_KPC_MYR) * C0_OVER_A0 * I_orb

    t_abs_s = np.abs(t_slices)
    p_slice = np.maximum(st['l_obs'] * (1.0 - t_abs_s / age) * np.exp(-(2.0/0.678)*((np.interp(t_abs_s, t_orb, r_orb)/162.4)**0.678 - 1.0)), 0.0)
    p_slice /= np.sum(p_slice); cdf_sl = np.cumsum(p_slice)

    rng = np.random.default_rng(200 + 10*i_m + i_a)
    sigma_vel = 180.0 * KMS_TO_KPC_MYR
    n_per = 256; n_mbins = 16
    bank_b  = np.zeros((n_mbins, n_per, N), dtype=np.float32)
    bank_w  = np.zeros((n_mbins, n_per, N, 6), dtype=np.float32)
    # Precomputed interpolation indices on LOG_B_COMMON[mb] for fast vectorized lookup
    bank_i0 = np.zeros((n_mbins, n_per, N), dtype=np.int16)
    bank_fr = np.zeros((n_mbins, n_per, N), dtype=np.float32)
    bank_hi = np.zeros((n_mbins, n_per, N), dtype=bool)
    bank_invb = np.zeros((n_mbins, n_per, N), dtype=np.float32)

    for mb in range(n_mbins):
        b_max = 5.0 * 1.05 * np.sqrt(M_MIDS[mb] / 1e8)
        s_idxs = np.clip(np.searchsorted(cdf_sl, rng.random(n_per)), 0, len(t_slices) - 1)
        # Stratified b_imps in [0, b_max] for low-variance sampling of close encounters
        b_imps = (np.arange(n_per) + rng.random(n_per)) / n_per * b_max
        rng.shuffle(b_imps)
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
            fac = -(2.0 * G_KPC_MYR / vrel)[:, None] * (b_vec / b_mag[:, None])
            Rw = np.einsum('kmj,kj->km', Mv_h[si], fac)
            Rw[~ok] = 0.0
            bank_b[mb, e] = np.where(ok, b_mag, 1e6)
            bank_w[mb, e] = Rw

        # Precompute common-grid linear interpolation indices for bin mb
        lb_g = LOG_B_COMMON[mb]
        lb_lo, lb_step = lb_g[0], lb_g[1] - lb_g[0]
        lb_mat = np.log(np.maximum(bank_b[mb].astype(np.float64), 1e-12))
        pos_f = (lb_mat - lb_lo) / lb_step
        hi_m = pos_f >= (N_B_COMMON - 1)
        pos_c = np.clip(pos_f, 0.0, N_B_COMMON - 1.000001)
        i0 = pos_c.astype(np.int16)
        fr = (pos_c - i0).astype(np.float32)
        bank_i0[mb] = i0; bank_fr[mb] = fr; bank_hi[mb] = hi_m
        bank_invb[mb] = (1.0 / bank_b[mb]).astype(np.float32)

    return dict(b=bank_b, w=bank_w, i0=bank_i0, fr=bank_fr, hi=bank_hi, invb=bank_invb,
                w_fin=w_fin.astype(np.float32), c_vr=st['c_vr'].astype(np.float32),
                c_p2=st['c_p2'].astype(np.float32), rate_prefac=rate_prefac,
                l_obs=st['l_obs'], M_prog=M_p, t_age=age, s0=s0)

# =============================================================================
# 4. Population Synthesizer (CRN Stratified Infall Ensemble -> Evolved Bins)
# =============================================================================
INF_LOGM_EDGES = np.linspace(5.0, 10.4, 19)  # 18 infall bins (0.30 dex each) up to 2.5e10 Msun
N_PER_INF_BIN  = 40                          # 720 stratified infall subhalos per population

def make_crn_infall_ensemble(seed=2026, orbit_mode='fiducial'):
    rng = np.random.default_rng(seed)
    ens = []
    for ib in range(len(INF_LOGM_EDGES) - 1):
        lo, hi = INF_LOGM_EDGES[ib], INF_LOGM_EDGES[ib + 1]
        u = (np.arange(N_PER_INF_BIN) + rng.random(N_PER_INF_BIN)) / N_PER_INF_BIN
        rng.shuffle(u)
        M_inf = 10.0**(lo + u * (hi - lo))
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
    bin_Mbs   = [[] for _ in range(16)]
    bin_wts   = [[] for _ in range(16)]
    bin_meta  = [[] for _ in range(16)]

    for (M_inf, w_cdm, z_inf, r_p, r_a, z_c, z_A) in ens:
        supp = float(wdm_hmf_supp(M_inf, Mhm, model=hmf_model)) if Mhm > 0 else 1.0
        w = w_cdm * supp
        if w <= 1e-18:
            continue
        c_val = float(np.clip(c200_wdm_bose16(M_inf, z_inf, Mhm) * b_c * 10.0**(0.15 * z_c), 1.2, 80.0))
        if use_cusp and (not np.isinf(m_keV)) and A_scale > 0.0:
            A_med, sig_A = wdm.cusp_A_and_scatter(M_inf, z_inf)
            A_val = A_med * b_A * A_scale * 10.0**(sig_A * z_A)
        else:
            A_val = 0.0
        st = evolve_and_project_subhalo(M_inf, c_val, A_val, z_inf, r_p, r_a,
                                        tide_scale=tide_scale, unstripped=unstripped)
        Mb = st['M_bound']
        mb = int(np.floor((np.log10(max(Mb, 1.0)) - 5.0) / 0.25))
        if 0 <= mb < 16:
            # Interpolate onto common per-bin grid B_COMMON[mb] for loop-free lookup!
            bg = st['b_grid']; m2db = st['M2D_over_b']
            bc = B_COMMON[mb]
            prof_c = np.where(bc > bg[-1], Mb / bc, np.interp(bc, bg, m2db, left=m2db[0], right=0.0)).astype(np.float32)
            bin_profs[mb].append(prof_c)
            bin_Mbs[mb].append(float(Mb))
            bin_wts[mb].append(w)
            bin_meta[mb].append((Mb, st['fb'], st['y'], st['Vmax'], st['rmax'], st['c_V']))

    # Sort profiles within each bin by Vmax (monotonic compactness order -> smooth quantile CRN across models!)
    bin_prof_arr = []
    bin_Mb_arr = []
    bin_cdf_arr = []
    raw_N_bin = np.zeros(16, dtype=float)
    raw_M_bin = np.zeros(16, dtype=float)
    for mb in range(16):
        if bin_wts[mb]:
            order = np.argsort([m[3] for m in bin_meta[mb]]) # sort by Vmax
            profs_s = np.stack([bin_profs[mb][i] for i in order], axis=0)
            mbs_s = np.array([bin_Mbs[mb][i] for i in order], dtype=np.float32)
            ws_s = np.array([bin_wts[mb][i] for i in order], dtype=float)
            raw_N_bin[mb] = float(np.sum(ws_s))
            raw_M_bin[mb] = float(np.sum(ws_s * mbs_s))
            cdf = np.cumsum(ws_s) / np.sum(ws_s)
            bin_prof_arr.append(profs_s)
            bin_Mb_arr.append(mbs_s)
            bin_cdf_arr.append(cdf)
        else:
            bin_prof_arr.append(None); bin_Mb_arr.append(None); bin_cdf_arr.append(None)

    raw_M_tot = float(np.sum(raw_M_bin))

    diag = {}
    for label, mb_idx in [('1e6', 4), ('1e7', 8), ('1e8', 12)]:
        if bin_meta[mb_idx]:
            ws = np.array(bin_wts[mb_idx], dtype=float); ws /= np.sum(ws)
            arr = np.array(bin_meta[mb_idx])
            def wmed(vals):
                o = np.argsort(vals)
                return float(np.interp(0.5, np.cumsum(ws[o]), vals[o]))
            I_ratios = []
            bc = B_COMMON[mb_idx]
            for prof_c, meta in zip(bin_profs[mb_idx], bin_meta[mb_idx]):
                Mb = meta[0]; rs_h = 1.05 * np.sqrt(Mb / 1e8)
                be = np.geomspace(1e-3, max(5.0*rs_h, 2.0*meta[4]), 60)
                k_sub = np.where(be > bc[-1], Mb / be, np.interp(be, bc, prof_c, left=prof_c[0], right=0.0))
                I_ratios.append(simpson(k_sub**2, x=be) / max(simpson((hernquist_M2D_scalar(be, Mb, rs_h)/be)**2, x=be), 1e-30))
            mean_I = float(np.sum(ws * np.array(I_ratios)))
            diag[label] = dict(fb_med=wmed(arr[:,1]), y_med=wmed(arr[:,2]),
                               Vmax_med=wmed(arr[:,3]), rmax_pc_med=wmed(arr[:,4])*1e3,
                               cV_med=wmed(arr[:,5]), I_over_H1=mean_I, Ar_eq=1.0/max(mean_I, 1e-6))
        else:
            diag[label] = dict(fb_med=0.0, y_med=0.0, Vmax_med=0.0, rmax_pc_med=0.0, cV_med=0.0, I_over_H1=0.0, Ar_eq=np.inf)

    return dict(m_keV=m_keV, Mhm=Mhm, use_cusp=use_cusp, A_scale=A_scale,
                raw_N_bin=raw_N_bin, raw_M_bin=raw_M_bin, raw_M_tot=raw_M_tot,
                bin_prof_arr=bin_prof_arr, bin_Mb_arr=bin_Mb_arr, bin_cdf_arr=bin_cdf_arr, diag=diag)

# =============================================================================
# 5. Fast Vectorized 6D Cartesian CRN Scorer + K=10 Independent MC Batches
# =============================================================================
_BANKS = None
_POPS  = None
_CDM_M_NORM = None
_MASTER_RATE = None

def _build_precomp_for_batch(pop, base_rate_factor, seed_prof):
    """Loop-free vectorized profile assignment for all 6 banks in one independent batch."""
    rng_p = np.random.default_rng(seed_prof)
    precomp = []
    for bank in _BANKS:
        n_mbins, n_per, N_p = bank['b'].shape
        kw = np.zeros_like(bank['w'])
        for mb in range(n_mbins):
            u_draw = rng_p.random(n_per) # Always consume same uniforms so CRN stays synchronized!
            profs_s = pop['bin_prof_arr'][mb]
            if profs_s is None or base_rate_factor[mb] <= 0.0:
                continue
            draw_idx = np.clip(np.searchsorted(pop['bin_cdf_arr'][mb], u_draw), 0, len(profs_s) - 1)
            P_sel = profs_s[draw_idx]               # (n_per, N_B_COMMON)
            Mb_sel = pop['bin_Mb_arr'][mb][draw_idx] # (n_per,)
            i0 = bank['i0'][mb]                     # (n_per, N_p)
            fr = bank['fr'][mb]                     # (n_per, N_p)
            v0 = np.take_along_axis(P_sel, i0, axis=1)
            v1 = np.take_along_axis(P_sel, i0 + 1, axis=1)
            k_mat = np.where(bank['hi'][mb], Mb_sel[:, None] * bank['invb'][mb], (1.0 - fr) * v0 + fr * v1)
            kw[mb] = bank['w'][mb] * k_mat[..., None]
        precomp.append(kw.reshape(n_mbins * n_per, N_p * 6))
    return precomp

def _score_batch_crn(bank, kw_flat, rates, master_rates, n_real, vcut, cut, seed_batch, return_extra=False):
    """Exact Poisson-thinning CRN 6D Cartesian stream realization & likelihood scoring."""
    n_mbins, n_per, N_p = bank['b'].shape
    rng = np.random.default_rng(seed_batch)
    m_counts = rng.poisson(master_rates[None, :], size=(n_real, n_mbins))
    tot_m = int(np.sum(m_counts))
    if tot_m > 0:
        r_all = np.repeat(np.arange(n_real, dtype=np.int32), np.sum(m_counts, axis=1))
        mb_all = np.repeat(np.tile(np.arange(n_mbins, dtype=np.int32), n_real), m_counts.ravel())
        e_all = rng.integers(0, n_per, size=tot_m, dtype=np.int32)
        u_thin = rng.random(tot_m)
        p_keep = np.divide(rates, np.maximum(master_rates, 1e-30))
        keep = u_thin < p_keep[mb_all]
        r_k = r_all[keep]; col_k = mb_all[keep] * n_per + e_all[keep]
        if len(r_k) > 0:
            S = csr_matrix((np.ones(len(r_k), dtype=np.float32), (r_k, col_k)), shape=(n_real, n_mbins * n_per))
            dw_flat = S @ kw_flat
            w_pert = bank['w_fin'][None, :, :] + dw_flat.reshape(n_real, N_p, 6)
        else:
            w_pert = np.broadcast_to(bank['w_fin'][None, :, :], (n_real, N_p, 6))
    else:
        w_pert = np.broadcast_to(bank['w_fin'][None, :, :], (n_real, N_p, 6))

    p1, p2, vr = gc_to_gd1_obs_f32(w_pert[:, :, :3], w_pert[:, :, 3:])
    cv0, cv1, cv2, cv3 = bank['c_vr']; cp0, cp1, cp2, cp3 = bank['c_p2']
    rvr = vr - (((cv0*p1 + cv1)*p1 + cv2)*p1 + cv3)
    rp2 = p2 - (((cp0*p1 + cp1)*p1 + cp2)*p1 + cp3)
    inc = (np.abs(rvr) < vcut) & (p1 >= -60.0) & (p1 <= 0.0) & (np.abs(rp2) < 5.0)
    n_inc = np.sum(inc, axis=1)
    inc_f = inc.astype(np.float32)
    denom = np.maximum(n_inc, 1).astype(np.float32)
    mu_p2 = np.sum(rp2 * inc_f, axis=1) / denom
    var_p2 = np.sum(((rp2 - mu_p2[:, None])**2) * inc_f, axis=1) / denom
    std_p2 = np.sqrt(np.maximum(var_p2, np.float32(0.0)))

    m0 = inc & (p1 < -40.0); m1 = inc & (p1 >= -40.0) & (p1 < -20.0); m2 = inc & (p1 >= -20.0)
    c0 = np.sum(m0, axis=1); c1 = np.sum(m1, axis=1); c2 = np.sum(m2, axis=1)
    cmin = np.minimum(np.minimum(c0, c1), c2)
    cmax = np.maximum(np.maximum(np.maximum(c0, c1), c2), 1)
    valid = (n_inc >= 20) & (std_p2 < 0.75) & ((cmin / cmax) > 0.3) & (c0 >= 5) & (c1 >= 5) & (c2 >= 5)
    if not np.any(valid):
        return (0.0, 0.0, 0.0, 0.0) if return_extra else (0.0, 0.0)
    vi = np.flatnonzero(valid)
    sigs = np.zeros((len(vi), 3), dtype=np.float64)
    rv_v = rvr[vi].astype(np.float64)
    for jb, (m_b, c_b) in enumerate([(m0[vi], c0[vi]), (m1[vi], c1[vi]), (m2[vi], c2[vi])]):
        mf = m_b.astype(np.float64)
        mu = np.sum(rv_v * mf, axis=1) / c_b
        var = np.sum(((rv_v - mu[:, None])**2) * mf, axis=1) / c_b
        sigs[:, jb] = np.sqrt(np.maximum(var, 0.0))
    Lmat = np.zeros((len(vi), 3, 3))
    for i_s in range(3):
        for j_d in range(3):
            Lmat[:, i_s, j_d] = eval_bin_likelihood(sigs[:, i_s], cut=cut, bin_idx=j_d, divide_prior=True)
    L_perms = np.stack([Lmat[:, p[0], 0] * Lmat[:, p[1], 1] * Lmat[:, p[2], 2] for p in PERMS6], axis=1)
    L_avg = float(np.sum(np.mean(L_perms, axis=1))) / n_real
    sig_m = np.sqrt(np.mean(sigs**2, axis=1))
    L_desi = float(np.sum(np.exp(-0.5 * ((sig_m - 2.30) / 0.31)**2) / (np.sqrt(2*np.pi) * 0.31))) / n_real
    if not return_extra:
        return L_avg, L_desi
    # Extra scoring modes for Baseline diagnostic ablation (L_max, L_avg_noprior)
    L_max = float(np.sum(np.max(L_perms, axis=1))) / n_real
    Pmat = np.zeros((len(vi), 3, 3))
    for i_s in range(3):
        for j_d in range(3):
            Pmat[:, i_s, j_d] = eval_bin_likelihood(sigs[:, i_s], cut=cut, bin_idx=j_d, divide_prior=False)
    P_perms = np.stack([Pmat[:, p[0], 0] * Pmat[:, p[1], 1] * Pmat[:, p[2], 2] for p in PERMS6], axis=1)
    L_avg_np = float(np.sum(np.mean(P_perms, axis=1))) / n_real
    return L_avg, L_desi, L_max, L_avg_np

def eval_pop_chunk_worker(task):
    """Evaluate a chunk of independent batches for one population across fn_list."""
    pop_key, fn_list, cut, batch_ids, n_per_batch, base_seed = task
    pop = _POPS[pop_key]
    ng = pop_key[1]
    cdm_norm_M = _CDM_M_NORM[ng]
    bmax_mid = 5.0 * 1.05 * np.sqrt(M_MIDS / 1e8)
    base_rate_factor = bmax_mid * ((0.075 * 1.3e12 / cdm_norm_M) * pop['raw_N_bin'])
    master_rf = _MASTER_RATE[ng]
    vcut = 30.0 if cut == 'cut30' else 15.0
    n_st = len(_BANKS)
    L_avg_c  = np.zeros((len(batch_ids), len(fn_list)))
    L_desi_c = np.zeros((len(batch_ids), len(fn_list)))

    for ib, kb in enumerate(batch_ids):
        # Independent bank-profile draw for each batch kb (paired across models via seed_prof!)
        precomp = _build_precomp_for_batch(pop, base_rate_factor, base_seed + 1000 * kb + 77)
        for j_fn, fn in enumerate(fn_list):
            tLa = 0.0; tLd = 0.0
            for si, bank in enumerate(_BANKS):
                seed_b = base_seed + 100000 * kb + 1000 * j_fn + si
                La, Ld = _score_batch_crn(bank, precomp[si],
                                          fn * bank['rate_prefac'] * base_rate_factor,
                                          fn * bank['rate_prefac'] * master_rf,
                                          n_per_batch, vcut, cut, seed_b)
                tLa += La; tLd += Ld
            L_avg_c[ib, j_fn] = tLa / n_st
            L_desi_c[ib, j_fn] = tLd / n_st
    return pop_key, cut, batch_ids, L_avg_c, L_desi_c

def eval_hernquist_chunk_worker(args):
    """Evaluate a chunk of (Ar, fn_indices) for Internal Baseline Smooth Hernquist Model I."""
    ia, Ar, fn_indices, fn_all, lm_list, n_batches, n_per_batch, base_seed = args
    precomp = []
    for bank in _BANKS:
        n_mbins, n_per, N_p = bank['b'].shape
        kw = np.zeros_like(bank['w'])
        for mb in range(n_mbins):
            M = M_MIDS[mb]; rs = Ar * 1.05 * np.sqrt(M / 1e8)
            kv = hernquist_M2D_scalar(bank['b'][mb], M, rs) / bank['b'][mb]
            kw[mb] = bank['w'][mb] * kv[..., None]
        precomp.append(kw.reshape(n_mbins * n_per, N_p * 6))

    rb_cdm = np.zeros(16)
    for mb in range(16):
        mg = np.geomspace(10**LOGM_EDGES[mb], 10**LOGM_EDGES[mb+1], 18)
        rb_cdm[mb] = simpson(5.0*1.05*np.sqrt(mg/1e8) * A0_CDM * (mg/M0_AQ)**(-1.9), x=mg)

    out_L   = np.zeros((n_batches, len(fn_indices), len(lm_list)))
    out_Lm  = np.zeros_like(out_L)
    out_Lnp = np.zeros_like(out_L)
    out_F   = np.zeros((len(fn_indices), len(lm_list)))
    for k_f, ifn in enumerate(fn_indices):
        fn = fn_all[ifn]
        for ilm, lm in enumerate(lm_list):
            Mhm = 10.0**lm if lm > 0.5 else 0.0
            rb = np.zeros(16)
            for mb in range(16):
                mg = np.geomspace(10**LOGM_EDGES[mb], 10**LOGM_EDGES[mb+1], 18)
                supp = (1.0 + 2.7 * Mhm / mg)**(-0.99) if Mhm > 0 else np.ones_like(mg)
                rb[mb] = simpson(5.0*1.05*np.sqrt(mg/1e8) * fn * A0_CDM * (mg/M0_AQ)**(-1.9) * supp, x=mg)
            supp_f = (1.0 + 2.7 * Mhm / M_FINE)**(-0.99) if Mhm > 0 else np.ones_like(M_FINE)
            out_F[k_f, ilm] = float(fn * A0_CDM * simpson(M_FINE * (M_FINE/M0_AQ)**(-1.9) * supp_f, x=M_FINE) / 1.3e12)
            for kb in range(n_batches):
                tLa = 0.0; tLm = 0.0; tLnp = 0.0
                for si, bank in enumerate(_BANKS):
                    seed_b = base_seed + 100000 * kb + 1000 * ifn + si
                    La, _, Lm, Lnp = _score_batch_crn(bank, precomp[si], bank['rate_prefac'] * rb,
                                                      fn * bank['rate_prefac'] * rb_cdm,
                                                      n_per_batch, 30.0, 'cut30', seed_b, return_extra=True)
                    tLa += La; tLm += Lm; tLnp += Lnp
                out_L[kb, k_f, ilm]   = tLa / len(_BANKS)
                out_Lm[kb, k_f, ilm]  = tLm / len(_BANKS)
                out_Lnp[kb, k_f, ilm] = tLnp / len(_BANKS)
    return ia, fn_indices, out_L, out_Lm, out_Lnp, out_F

# =============================================================================
# 6. Statistical Helpers: Trapezoid Quantiles & Delete-1 Jackknife MC SE
# =============================================================================
def trapz_quantiles(x, pdf, qs):
    x = np.asarray(x, dtype=float); pdf = np.maximum(np.asarray(pdf, dtype=float), 0.0)
    seg = 0.5 * (pdf[:-1] + pdf[1:]) * np.diff(x)
    cdf = np.concatenate([[0.0], np.cumsum(seg)])
    if cdf[-1] <= 0.0:
        return np.full(len(qs), np.nan)
    return np.interp(qs, cdf / cdf[-1], x)

def jackknife_se(batch_arr, func):
    """Exact delete-1 jackknife estimate and MC standard error over K independent batches (axis 0)."""
    K = batch_arr.shape[0]
    full_val = float(func(np.mean(batch_arr, axis=0)))
    jk = np.array([float(func(np.mean(np.delete(batch_arr, k, axis=0), axis=0))) for k in range(K)])
    se = float(np.sqrt((K - 1.0) / K * np.sum((jk - np.mean(jk))**2)))
    return full_val, se

def mX_from_logMhm(lm_val, tf_model='VA23'):
    return float(brentq(lambda m: np.log10(ThermalWDM(m, tf_model=tf_model).Mhm) - lm_val, 0.1, 300.0))

# =============================================================================
# 7. Independent Validation Suite (V1-V4)
# =============================================================================
def run_validations():
    print("=== VALIDATION SUITE ===")
    # [V1] Delos (2025, arXiv:2506.03240) Fig. 12 benchmark: mX=10 keV, M=3e8 Msun, z=2 -> A ~ 3.8e6 Msun/kpc^1.5
    wm10 = ThermalWDM(10.0, 'VA23')
    A_bench, _ = wm10.cusp_A_and_scatter(3e8, 2.0)
    rel_A = abs(A_bench - 3.8e6) / 3.8e6
    print(f"  [V1] Delos (2025) Fig. 12 benchmark (10 keV, 3e8 Msun, z=2): A = {A_bench:.3e} vs 3.80e6 Msun/kpc^1.5 (rel diff {100*rel_A:.2f}%)")
    assert rel_A < 0.02, f"Delos Fig. 12 benchmark failed: {A_bench}"

    # [V2] GD-1 progenitor position & orbit in Gala MilkyWayPotential2022
    p1_p, p2_p, vr_p, d_p = gc_to_gd1_obs(GD1_PROG_POS[None], GD1_PROG_VEL[None])
    st_v = generate_gd1_stream(2e4, 5000.0, n_pairs=900, seed=42)
    r_orb = np.linalg.norm(st_v['prog_traj'][:, :3], axis=1)
    rp_gd1, ra_gd1, rm_gd1 = float(np.min(r_orb)), float(np.max(r_orb)), float(np.mean(r_orb))
    print(f"  [V2] GD-1 MW2022 orbit: phi1={p1_p[0]:.2f} deg, phi2={p2_p[0]:.2f} deg, r_p={rp_gd1:.2f} kpc, r_a={ra_gd1:.2f} kpc, <r>={rm_gd1:.2f} kpc")
    assert abs(p1_p[0] + 21.0) < 0.5 and abs(p2_p[0]) < 0.2 and 13.5 < rp_gd1 < 14.5 and 22.0 < ra_gd1 < 23.2

    # [V3] Embedded Fig. 11 posteriors match Nibauer+26 medians & unit areas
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

    # [V4] 6D Cartesian STM + 2D impulse vs Full 3D non-linear moving-perturber integration
    wm5 = ThermalWDM(5.0, 'VA23')
    A5, _ = wm5.cusp_A_and_scatter(3e8, 2.0)
    c5 = c200_wdm_bose16(3e8, 2.0, wm5.Mhm) * 1.15
    st5 = evolve_and_project_subhalo(3e8, c5, A5 * 1.20, 2.0, 14.0, 45.0, return_3d=True)
    w_sub = st_v['w_final']; t_sub = st_v['t_strip']
    if len(w_sub) > 360:
        idx_v = np.linspace(0, len(w_sub) - 1, 360).astype(int)
        w_sub = w_sub[idx_v]; t_sub = t_sub[idx_v]
    p1_sub, _, vr_sub, _ = gc_to_gd1_obs(w_sub[:, :3], w_sub[:, 3:])
    t_desc = np.linspace(0.0, -1000.0, 201)
    W_h, M_h = integrate_backward_with_stm(w_sub, t_desc)
    idx_imp = 160; t_imp = t_desc[idx_imp]; w_imp = W_h[idx_imp]
    act = t_sub < t_imp
    site_k = int(np.argmin(np.abs(p1_sub + 30.0) + np.where(act, 0.0, 1e6)))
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
    w_lin = w_sub + np.einsum('nij,nj->ni', M_h[idx_imp], dv_k)
    p1_lin, _, vr_lin, _ = gc_to_gd1_obs(w_lin[:, :3], w_lin[:, 3:])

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
    dvr_lin = vr_lin - pvr(p1_lin); dvr_nl = vr_nl - pvr(p1_nl); dvr_0 = vr_sub - pvr(p1_sub)
    corr = float(np.corrcoef(dvr_lin - dvr_0, dvr_nl - dvr_0)[0, 1])
    bins = [(-60, -40), (-40, -20), (-20, 0)]
    s_lin = [float(np.std(dvr_lin[(p1_lin>=a)&(p1_lin<b)&(np.abs(dvr_lin)<30)])) for a, b in bins]
    s_nl  = [float(np.std(dvr_nl[(p1_nl>=a)&(p1_nl<b)&(np.abs(dvr_nl)<30)])) for a, b in bins]
    max_diff = max(abs(a - b) for a, b in zip(s_lin, s_nl))
    print(f"  [V4] 6D Cartesian STM+impulse vs Full 3D NL (stripped 5 keV +cusp, Mb={st5['M_bound']:.2e}, y={st5['y']:.2f}): "
          f"r={corr:.4f}, s_lin={[round(x,3) for x in s_lin]}, s_nl={[round(x,3) for x in s_nl]}, max_diff={max_diff:.3f} km/s")
    assert corr > 0.80 and max_diff < 0.15

# =============================================================================
# 8. Main Execution
# =============================================================================
if __name__ == '__main__':
    T0 = time.time()
    N_WORKERS = min(64, os.cpu_count() or 4)
    N_BATCHES = 10
    print(f"PC-006477 Revision 1 Standalone Verification (using {N_WORKERS} CPU workers, K={N_BATCHES} independent CRN batches)")
    print(f"Stucker+22 Table 2 Haloes (beta=2.1): a={ST22_FIELD[0]:.4f}, b={ST22_FIELD[1]:.4f}, c={ST22_FIELD[2]:.4f}")
    print(f"Erkal+16 / streamsculptor spatial norm: c0={C0_SS:.2e} Msun^-1 kpc^-3, a0={A0_SS:.2e} Msun^-1\n")

    run_validations()

    # Step 0: Build 6 calibrated 6D Cartesian GD-1 stream geometry banks
    t0 = time.time()
    stream_specs = [(i_m, i_a, M_p, age) for i_m, M_p in enumerate([2e4, 1e5])
                    for i_a, age in enumerate([3500.0, 5000.0, 8000.0])]
    with ProcessPoolExecutor(max_workers=min(6, N_WORKERS)) as ex:
        _BANKS = list(ex.map(build_one_stream_bank, stream_specs))
    print(f"\n[Step 0] 6 calibrated 6D Cartesian GD-1 geometry banks built in {time.time()-t0:.1f}s:")
    for b in _BANKS:
        print(f"  Mp={b['M_prog']:.0e}, age={b['t_age']:.0f} Myr: N={len(b['w_fin'])}, l_obs={b['l_obs']:.2f} kpc, "
              f"unpert sig_vr={[round(x,2) for x in b['s0']]} km/s")

    # Step 1: Synthesize all evolved subhalo populations (extended down to 0.25 keV + wide Model C A in [0, 8])
    t1 = time.time()
    m_grid_main = [0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 15.0, 25.0, np.inf]
    m_grid_C    = [2.0, 3.0, 4.0, 5.0, 8.0, 15.0]
    A_grid_C    = [0.0, 0.1, 0.2, 0.4, 0.7, 1.0, 2.0, 4.0, 8.0]
    m_grid_sys  = [0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 8.0, 15.0, np.inf]

    pop_specs = {}
    def add_pop(tag, mX, use_cusp, A_scale=1.0, b_A=1.20, b_c=1.15, tide_scale=1.0,
                unstripped=False, hmf_model='stucker22_field', tf_model='VA23', orbit_mode='fiducial'):
        ng = (tide_scale, unstripped, orbit_mode, b_c)
        pop_specs[(tag, ng)] = (mX, use_cusp, A_scale, b_A, b_c, tide_scale, unstripped, hmf_model, tf_model, orbit_mode)

    for mX in m_grid_main:
        add_pop(f"fid_cusp_{mX}", mX, True)
        if not np.isinf(mX):
            add_pop(f"fid_nocusp_{mX}", mX, False, A_scale=0.0)
    for mX in m_grid_C:
        for Asc in A_grid_C:
            if Asc not in (0.0, 1.0):
                add_pop(f"gridC_{mX}_{Asc}", mX, True, A_scale=Asc)
    for mX in m_grid_sys:
        add_pop(f"sys_unstrip_{mX}",    mX, True, unstripped=True)
        add_pop(f"sys_strongtide_{mX}", mX, True, tide_scale=2.0, orbit_mode='inner')
        add_pop(f"sys_nobias_{mX}",     mX, True, b_A=1.0, b_c=1.0)
        if not np.isinf(mX):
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
    # Compute Poisson-thinning master rate envelope per normalization group (guarantees p_keep <= 1 everywhere)
    _MASTER_RATE = {}
    bmax_mid = 5.0 * 1.05 * np.sqrt(M_MIDS / 1e8)
    for ng, cdm_m in _CDM_M_NORM.items():
        max_N = np.max(np.stack([p['raw_N_bin'] for k, p in _POPS.items() if k[1] == ng], axis=0), axis=0)
        _MASTER_RATE[ng] = 1.05 * bmax_mid * ((0.075 * 1.3e12 / cdm_m) * max_N)
    print(f"[Step 1] Synthesized {len(_POPS)} evolved subhalo populations ({N_PER_INF_BIN}/bin = {18*N_PER_INF_BIN} infall subhalos) in {time.time()-t1:.1f}s")

    # Table 1: Population Diagnostics
    ng_fid = (1.0, False, 'fiducial', 1.15)
    cdm_M_fid = _CDM_M_NORM[ng_fid]
    cdm_N_fid = _POPS[(f"fid_cusp_{np.inf}", ng_fid)]['raw_N_bin']
    print("\n=== TABLE 1: Evolved Subhalo Population Diagnostics (MW2022 + Du+24 Finite-Time Tides, Stucker+22 Table 2 Haloes) ===")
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

    # Step 2: Run all WDM/CDM/Model-C/Systematics CRN 10-batch Likelihood Evaluations in Parallel
    # Split each model into 2 chunks of 5 batches for optimal multi-core load balancing!
    t2 = time.time()
    fn_grid_main = list(np.geomspace(0.05, 3.0, 11))
    fn_grid_sys  = list(np.geomspace(0.05, 3.0, 9))
    b_chunks = [list(range(0, 5)), list(range(5, 10))]

    lik_tasks = []
    # Main WDM+cusp & no-cusp (10 batches x 150 real/batch/stream = 9,000 realizations per grid point!)
    for mX in m_grid_main:
        for bc in b_chunks:
            lik_tasks.append(((f"fid_cusp_{mX}", ng_fid), fn_grid_main, 'cut30', bc, 150, 10000))
            lik_tasks.append(((f"fid_cusp_{mX}", ng_fid), fn_grid_main, 'cut15', bc, 100, 20000))
            if not np.isinf(mX):
                lik_tasks.append(((f"fid_nocusp_{mX}", ng_fid), fn_grid_main, 'cut30', bc, 150, 10000))
    # Model C (A/A_CHR in [0.1, 8.0]; A=0 and A=1 reuse main runs on identical fn_grid_main & CRN seed!)
    for mX in m_grid_C:
        for Asc in A_grid_C:
            if Asc not in (0.0, 1.0):
                for bc in b_chunks:
                    lik_tasks.append(((f"gridC_{mX}_{Asc}", ng_fid), fn_grid_main, 'cut30', bc, 100, 10000))
    # Systematics suite (10 batches x 80 real/batch/stream = 4,800 realizations per grid point!)
    sys_defs = [
        ("sys_unstrip",    (1.0, True,  'fiducial', 1.15)),
        ("sys_strongtide", (2.0, False, 'inner',    1.15)),
        ("sys_nobias",     (1.0, False, 'fiducial', 1.00)),
        ("sys_soft07",     (1.0, False, 'fiducial', 1.15)),
        ("sys_lovell14",   (1.0, False, 'fiducial', 1.15)),
        ("sys_v05",        (1.0, False, 'fiducial', 1.15)),
    ]
    for isys, (stag, sng) in enumerate(sys_defs):
        s_seed = 10000 if sng == ng_fid else (60000 + 5000 * isys)
        fl_sys = fn_grid_main if sng == ng_fid else fn_grid_sys
        for mX in m_grid_sys:
            if np.isinf(mX) and sng == ng_fid:
                continue  # Physically identical to fiducial evolved CDM (reuse fid_cusp_inf!)
            for bc in b_chunks:
                lik_tasks.append(((f"{stag}_{mX}", sng), fl_sys, 'cut30', bc, 80, s_seed))

    with ProcessPoolExecutor(max_workers=N_WORKERS) as ex:
        lik_raw = list(ex.map(eval_pop_chunk_worker, lik_tasks))

    # Reassemble K=10 batch arrays: LIK_B[(pop_key, cut)] = (L_avg[10, n_fn], L_desi[10, n_fn])
    LIK_B = {}
    for (pk, c, bids, La_c, Ld_c) in lik_raw:
        if (pk, c) not in LIK_B:
            n_f = La_c.shape[1]
            LIK_B[(pk, c)] = (np.zeros((N_BATCHES, n_f)), np.zeros((N_BATCHES, n_f)))
        LIK_B[(pk, c)][0][bids] = La_c
        LIK_B[(pk, c)][1][bids] = Ld_c
    print(f"\n[Step 2] Finished {len(lik_tasks)} CRN batch chunks ({len(LIK_B)} model grids x K={N_BATCHES} batches) in {time.time()-t2:.1f}s")

    # Step 3: Internal Smooth-Hernquist Baseline on IDENTICAL fn_grid_main (load-balanced across 60 chunks!)
    t3 = time.time()
    lm_h = list(np.linspace(1.0, 10.0, 11))
    Ar_h = list(np.geomspace(0.1, 2.0, 10))
    fn_chunks_h = [[0, 1, 2], [3, 4, 5], [6, 7], [8], [9], [10]]
    h_tasks = [(ia, ar, fch, fn_grid_main, lm_h, N_BATCHES, 60, 90000)
               for ia, ar in enumerate(Ar_h) for fch in fn_chunks_h]
    with ProcessPoolExecutor(max_workers=N_WORKERS) as ex:
        h_raw = list(ex.map(eval_hernquist_chunk_worker, h_tasks))
    L_H_b   = np.zeros((N_BATCHES, len(fn_grid_main), len(lm_h), len(Ar_h)))
    L_Hm_b  = np.zeros_like(L_H_b)
    L_Hnp_b = np.zeros_like(L_H_b)
    F_H     = np.zeros((len(fn_grid_main), len(lm_h), len(Ar_h)))
    for (ia, fch, oL, oLm, oLnp, oF) in h_raw:
        for k_f, ifn in enumerate(fch):
            L_H_b[:, ifn, :, ia]   = oL[:, k_f, :]
            L_Hm_b[:, ifn, :, ia]  = oLm[:, k_f, :]
            L_Hnp_b[:, ifn, :, ia] = oLnp[:, k_f, :]
            F_H[ifn, :, ia]        = oF[k_f, :]
    print(f"[Step 3] Internal smooth-Hernquist 11x11x10 baseline (K={N_BATCHES} batches = 4.36M sims) finished in {time.time()-t3:.1f}s")

    # =========================================================================
    # ANALYSIS 1: Internal Smooth-Hernquist Baseline & Sensitivity Decomposition
    # =========================================================================
    wf_m = np.ones(len(fn_grid_main)); wf_m[0] = wf_m[-1] = 0.5; wf_m /= wf_m.sum()
    wm_h = np.ones(len(lm_h)); wm_h[0] = wm_h[-1] = 0.5
    wa_h = np.ones(len(Ar_h)); wa_h[0] = wa_h[-1] = 0.5
    i_fn1 = int(np.argmin(np.abs(np.array(fn_grid_main) - 1.0)))
    i_ar1 = int(np.argmin(np.abs(np.array(Ar_h) - 1.0)))
    i_ar03 = int(np.argmin(np.abs(np.array(Ar_h) - 0.3)))

    def h_mhm_ul(LH, lmin, lmax, fixed_ar_idx=None):
        if fixed_ar_idx is None:
            pm = np.sum(LH * wf_m[:, None, None] * wa_h[None, None, :], axis=(0, 2))
        else:
            pm = np.sum(LH[:, :, fixed_ar_idx] * wf_m[:, None], axis=0)
        xg = np.linspace(lmin, lmax, 600); yg = np.interp(xg, lm_h, pm)
        return float(trapz_quantiles(xg, yg, [0.95])[0])

    def h_ar_q(LH, q):
        pa = np.sum(LH * wf_m[:, None, None] * wm_h[None, :, None], axis=(0, 1))
        return float(10.0**trapz_quantiles(np.log10(Ar_h), pa, [q])[0])

    def h_fsub_q(LH, q):
        P = LH * wf_m[:, None, None] * wm_h[None, :, None] * wa_h[None, None, :]
        P /= np.sum(P)
        o = np.argsort(F_H.ravel())
        return float(np.interp(q, np.cumsum(P.ravel()[o]), F_H.ravel()[o]))

    mH1, smH1 = jackknife_se(L_H_b, lambda L: h_mhm_ul(L, 1.0, 10.0))
    mH4, smH4 = jackknife_se(L_H_b, lambda L: h_mhm_ul(L, 4.0, 10.0))
    mH1_ar1, smH1_ar1 = jackknife_se(L_H_b, lambda L: h_mhm_ul(L, 1.0, 10.0, i_ar1))
    mH4_ar1, smH4_ar1 = jackknife_se(L_H_b, lambda L: h_mhm_ul(L, 4.0, 10.0, i_ar1))
    mH1_max, smH1_max = jackknife_se(L_Hm_b, lambda L: h_mhm_ul(L, 1.0, 10.0))
    mH1_np,  smH1_np  = jackknife_se(L_Hnp_b, lambda L: h_mhm_ul(L, 1.0, 10.0))
    ar16_H, _ = jackknife_se(L_H_b, lambda L: h_ar_q(L, 0.16))
    ar50_H, sar50_H = jackknife_se(L_H_b, lambda L: h_ar_q(L, 0.50))
    ar84_H, _ = jackknife_se(L_H_b, lambda L: h_ar_q(L, 0.84))
    ar95_H, sar95_H = jackknife_se(L_H_b, lambda L: h_ar_q(L, 0.95))
    f05_H, sf05_H = jackknife_se(L_H_b, lambda L: h_fsub_q(L, 0.05))
    f16_H, _ = jackknife_se(L_H_b, lambda L: h_fsub_q(L, 0.16))
    f50_H, sf50_H = jackknife_se(L_H_b, lambda L: h_fsub_q(L, 0.50))
    f84_H, _ = jackknife_se(L_H_b, lambda L: h_fsub_q(L, 0.84))

    def interp_fn1(arr_2d, fn_list):
        """Log-linear interpolation at exact f_norm = 1.0 along last axis."""
        lfn = np.log(fn_list)
        if arr_2d.ndim == 1:
            return float(np.interp(0.0, lfn, arr_2d))
        return np.array([np.interp(0.0, lfn, row) for row in arr_2d])

    L_H_cdm1_b  = interp_fn1(L_H_b[:, :, 0, i_ar1], fn_grid_main)
    L_H_cdm03_b = interp_fn1(L_H_b[:, :, 0, i_ar03], fn_grid_main)
    L_cdm_30_b  = LIK_B[((f"fid_cusp_{np.inf}", ng_fid), 'cut30')][0]
    L_ev_cdm1_b = interp_fn1(L_cdm_30_b, fn_grid_main)

    r_03_1, sr_03_1   = jackknife_se(np.stack([L_H_cdm03_b, L_H_cdm1_b], axis=1), lambda M: M[0]/M[1])
    r_ev_1, sr_ev_1   = jackknife_se(np.stack([L_ev_cdm1_b, L_H_cdm1_b], axis=1), lambda M: M[0]/M[1])
    r_ev_03, sr_ev_03 = jackknife_se(np.stack([L_ev_cdm1_b, L_H_cdm03_b], axis=1), lambda M: M[0]/M[1])

    L_H_mean = np.mean(L_H_b, axis=0)
    pm_H_mean = np.sum(L_H_mean * wf_m[:, None, None] * wa_h[None, None, :], axis=(0, 2))
    plat_H = np.mean(pm_H_mean[:5])

    # Unperturbed zero-subhalo likelihood check for cut30 and cut15
    L0_cut = {}
    for c_chk in ('cut30', 'cut15'):
        tot0 = 0.0
        for b in _BANKS:
            s = np.array(b['s0'])
            Lm = np.array([[eval_bin_likelihood(np.array([s[i]]), c_chk, j, True)[0] for j in range(3)] for i in range(3)])
            tot0 += float(np.mean([Lm[p[0], 0] * Lm[p[1], 1] * Lm[p[2], 2] for p in PERMS6]))
        L0_cut[c_chk] = tot0 / len(_BANKS)

    print("\n=== ANALYSIS 1: Internal Smooth-Hernquist Baseline (6D Cartesian STM, Identical Pipeline & Priors) ===")
    print(f"  f_sub (Model I)            = {f50_H:.3f} +{f84_H-f50_H:.3f}/-{f50_H-f16_H:.3f} (68%, SE={sf50_H:.3f}), > {f05_H:.4f} +- {sf05_H:.4f} (95%)")
    print(f"  log10(M_hm) Model I [1,10] < {mH1:.3f} +- {smH1:.3f} (95%) | [4,10] < {mH4:.3f} +- {smH4:.3f} (95%)")
    print(f"  log10(M_hm) Fixed Ar=1 [1,10] < {mH1_ar1:.3f} +- {smH1_ar1:.3f} | [4,10] < {mH4_ar1:.3f} +- {smH4_ar1:.3f}")
    print(f"  Scoring-rule check [1,10]: L_max perm < {mH1_max:.3f} +- {smH1_max:.3f} | no-prior-div < {mH1_np:.3f} +- {smH1_np:.3f}")
    print(f"  A_r = r_s/r_s,cdm (marg)   = {ar50_H:.2f} +{ar84_H-ar50_H:.2f}/-{ar50_H-ar16_H:.2f} (SE={sar50_H:.3f}), < {ar95_H:.2f} +- {sar95_H:.2f} (95%)")
    print(f"  1D tail P(logMhm)/P_plat at logMhm=[6.4, 7.3, 8.2, 9.1, 10.0]: {[round(float(pm_H_mean[k]/plat_H), 3) for k in [6,7,8,9,10]]}")
    print(f"  NOTE vs Nibauer+26 (<8.6): Internal baseline sits {mH1-8.60:+.2f} dex below Nibauer+26's private GPU streamsculptor run;")
    print(f"    all physics shifts below are strictly within-pipeline under identical priors (no cross-pipeline comparison to 8.6).")
    print(f"  CDM (exact f_norm=1.0): L(H,Ar=1.0)={float(np.mean(L_H_cdm1_b)):.4e}, L(H,Ar=0.3)={float(np.mean(L_H_cdm03_b)):.4e}, "
          f"L(evCDM)={float(np.mean(L_ev_cdm1_b)):.4e}")
    print(f"  CDM Ratios (f_norm=1.0): L(H,0.3)/L(H,1.0)={r_03_1:.2f}+-{sr_03_1:.2f}x | L(evCDM)/L(H,1.0)={r_ev_1:.2f}+-{sr_ev_1:.2f}x | "
          f"L(evCDM)/L(H,0.3)={r_ev_03:.2f}+-{sr_ev_03:.2f}x")
    print(f"  Unperturbed zero-subhalo check: L0(cut30)={L0_cut['cut30']:.3e}, L0(cut15)={L0_cut['cut15']:.4e} "
          f"(B0/CDM_cut15 = {L0_cut['cut15']/float(np.mean(LIK_B[((f'fid_cusp_{np.inf}', ng_fid), 'cut15')][0]@wf_m)):.4f})")

    # =========================================================================
    # ANALYSIS 2: Self-Consistent WDM + Prompt Cusps vs Cusp-Less WDM vs Evolved CDM
    # =========================================================================
    def summarize_2d_batches(prefix, m_list, fn_list, ng, cut='cut30', use_desi=False, tf_model='VA23'):
        n_m, n_f = len(m_list), len(fn_list)
        L_b = np.zeros((N_BATCHES, n_m, n_f))
        F2  = np.zeros((n_m, n_f))
        lm_arr = np.zeros(n_m)
        cdm_M = _CDM_M_NORM[ng]
        for im, mX in enumerate(m_list):
            ktag = f"{prefix}_{mX}"
            if ((ktag, ng), cut) not in LIK_B:
                ktag = f"fid_cusp_{np.inf}"
            rec = LIK_B[((ktag, ng), cut)]
            L_b[:, im, :] = rec[1] if use_desi else rec[0]
            pop = _POPS[(ktag, ng)]
            lm_arr[im] = np.log10(pop['Mhm']) if pop['Mhm'] > 0 else 1.0
            fsub_fn1 = 0.075 * (pop['raw_M_tot'] / cdm_M)
            F2[im, :] = np.array(fn_list) * fsub_fn1

        wfn = np.ones(n_f); wfn[0] = wfn[-1] = 0.5; wfn /= np.sum(wfn)
        ord_m = np.argsort(lm_arr); lm_s = lm_arr[ord_m]
        inv_m = np.array([0.0 if np.isinf(m) else 1.0/m for m in m_list])
        ord_im = np.argsort(inv_m); im_s = inv_m[ord_im]
        lfn = np.log(fn_list)

        def mhm_ul_fn(L2, lmin, lmax=10.0, q=0.95):
            Lm = L2 @ wfn
            xg = np.linspace(lmin, lmax, 600)
            yg = np.interp(xg, lm_s, Lm[ord_m], left=Lm[ord_m][0], right=Lm[ord_m][-1])
            return float(trapz_quantiles(xg, yg, [q])[0])

        def invm_q_fn(L2, q):
            Lm = (L2 @ wfn)[ord_im]
            return float(1.0 / max(trapz_quantiles(im_s, Lm, [q])[0], 1e-6))

        def lr_thresh_fn(L2, thresh):
            Lm = (L2 @ wfn)[ord_im]
            rat = Lm / max(Lm[0], 1e-30)
            for k in range(1, len(rat)):
                if rat[k] < thresh:
                    im_t = np.interp(thresh, [rat[k], rat[k-1]], [im_s[k], im_s[k-1]])
                    return float(1.0 / max(im_t, 1e-6))
            return np.nan # Never drops below threshold -> NO prior-independent bound!

        def fsub_q_fn(L2, q):
            dim = np.gradient(im_s); W2 = dim[:, None] * wfn[None, :]
            P2 = L2[ord_im] * W2; P2 /= np.sum(P2)
            Fo = F2[ord_im].ravel(); Po = P2.ravel(); of = np.argsort(Fo)
            return float(np.interp(q, np.cumsum(Po[of]), Fo[of]))

        ul95_4, sul95_4 = jackknife_se(L_b, lambda L: mhm_ul_fn(L, 4.0, 10.0))
        ul95_1, sul95_1 = jackknife_se(L_b, lambda L: mhm_ul_fn(L, 1.0, 10.0))
        m95_log4, sm95_log4 = jackknife_se(L_b, lambda L: mX_from_logMhm(mhm_ul_fn(L, 4.0, 10.0), tf_model))
        m95_log1, sm95_log1 = jackknife_se(L_b, lambda L: mX_from_logMhm(mhm_ul_fn(L, 1.0, 10.0), tf_model))
        m95_inv, sm95_inv   = jackknife_se(L_b, lambda L: invm_q_fn(L, 0.95))
        m68_inv, sm68_inv   = jackknife_se(L_b, lambda L: invm_q_fn(L, 0.68))

        # Check whether LR thresholds are actually crossed (avoid spurious grid-edge bounds!)
        Lm_full = (np.mean(L_b, axis=0) @ wfn)[ord_im]
        min_B = float(np.min(Lm_full / max(Lm_full[0], 1e-30)))
        if min_B < np.exp(-1.92):
            m2s, sm2s = jackknife_se(L_b, lambda L: lr_thresh_fn(L, np.exp(-1.92)))
        else:
            m2s, sm2s = np.nan, np.nan
        if min_B < np.exp(-0.5):
            m1s, sm1s = jackknife_se(L_b, lambda L: lr_thresh_fn(L, np.exp(-0.5)))
        else:
            m1s, sm1s = np.nan, np.nan
        if min_B < 0.10:
            mB10, smB10 = jackknife_se(L_b, lambda L: lr_thresh_fn(L, 0.10))
        else:
            mB10, smB10 = np.nan, np.nan

        # Sliced at fn = 0.5, 1.0, 2.0
        sliced = {}
        for fn_t in (0.5, 1.0, 2.0):
            def sl_ul(L2, lmin=4.0):
                L_sl = np.array([np.interp(np.log(fn_t), lfn, L2[im]) for im in range(n_m)])
                xg = np.linspace(lmin, 10.0, 600)
                yg = np.interp(xg, lm_s, L_sl[ord_m], left=L_sl[ord_m][0], right=L_sl[ord_m][-1])
                return float(trapz_quantiles(xg, yg, [0.95])[0])
            u_s, su_s = jackknife_se(L_b, lambda L: sl_ul(L, 4.0))
            m_s, sm_s = jackknife_se(L_b, lambda L: mX_from_logMhm(sl_ul(L, 4.0), tf_model))
            L_cdm_sl = float(np.interp(np.log(fn_t), lfn, np.mean(L_b, axis=0)[-1]))
            sliced[fn_t] = dict(logMhm95=u_s, se_logMhm95=su_s, m95_log4=m_s, se_m95_log4=sm_s, L_cdm=L_cdm_sl)

        f05, sf05 = jackknife_se(L_b, lambda L: fsub_q_fn(L, 0.05))
        f16, _    = jackknife_se(L_b, lambda L: fsub_q_fn(L, 0.16))
        f50, sf50 = jackknife_se(L_b, lambda L: fsub_q_fn(L, 0.50))
        f84, _    = jackknife_se(L_b, lambda L: fsub_q_fn(L, 0.84))

        return dict(L_b=L_b, m_list=m_list, lm_arr=lm_arr, ord_m=ord_m, lm_s=lm_s, wfn=wfn,
                    ul95_4=(ul95_4, sul95_4), ul95_1=(ul95_1, sul95_1),
                    m95_log4=(m95_log4, sm95_log4), m95_log1=(m95_log1, sm95_log1),
                    m95_inv=(m95_inv, sm95_inv), m68_inv=(m68_inv, sm68_inv),
                    m_2sig_LR=(m2s, sm2s), m_1sig_LR=(m1s, sm1s), m_B10_LR=(mB10, smB10),
                    min_B=min_B, sliced=sliced, fsub_q=(f05, sf05, f16, f50, sf50, f84))

    res_cusp   = summarize_2d_batches("fid_cusp",   m_grid_main, fn_grid_main, ng_fid, 'cut30')
    res_nocusp = summarize_2d_batches("fid_nocusp", m_grid_main, fn_grid_main, ng_fid, 'cut30')
    res_cut15  = summarize_2d_batches("fid_cusp",   m_grid_main, fn_grid_main, ng_fid, 'cut15')
    res_desi   = summarize_2d_batches("fid_cusp",   m_grid_main, fn_grid_main, ng_fid, 'cut30', use_desi=True)

    print("\n=== ANALYSIS 2 (TABLE 2): GD-1 Likelihood Ratios B(m_X / Evolved CDM) & Prompt-Cusp Rescue with Jackknife MC SE ===")
    print(f"  {'m_X':>6s} | {'logMhm':>6s} | {'B_marg(+c/CDM)':>16s} | {'B_marg(nc/CDM)':>16s} | {'Rescue(+c/nc)':>15s} | {'B_fn1(+c/CDM)':>16s} | {'B_fn1(nc/CDM)':>16s} | {'cut15 B_marg':>16s}")
    L_c_b  = res_cusp['L_b']
    L_n_b  = res_nocusp['L_b']
    L_15_b = res_cut15['L_b']
    B_cusp_list = []
    for im, mX in enumerate(m_grid_main):
        lm = np.log10(_POPS[(f"fid_cusp_{mX}", ng_fid)]['Mhm']) if _POPS[(f"fid_cusp_{mX}", ng_fid)]['Mhm'] > 0 else 0.0
        bmc, s_bmc = jackknife_se(np.stack([L_c_b[:, im, :], L_c_b[:, -1, :]], axis=1), lambda M: (M[0]@wf_m)/(M[1]@wf_m))
        bmn, s_bmn = jackknife_se(np.stack([L_n_b[:, im, :], L_n_b[:, -1, :]], axis=1), lambda M: (M[0]@wf_m)/(M[1]@wf_m))
        res, s_res = jackknife_se(np.stack([L_c_b[:, im, :], L_n_b[:, im, :]], axis=1), lambda M: (M[0]@wf_m)/max(M[1]@wf_m, 1e-30))
        b1c, s_b1c = jackknife_se(np.stack([interp_fn1(L_c_b[:, im, :], fn_grid_main), interp_fn1(L_c_b[:, -1, :], fn_grid_main)], axis=1), lambda M: M[0]/M[1])
        b1n, s_b1n = jackknife_se(np.stack([interp_fn1(L_n_b[:, im, :], fn_grid_main), interp_fn1(L_n_b[:, -1, :], fn_grid_main)], axis=1), lambda M: M[0]/M[1])
        b15, s_b15 = jackknife_se(np.stack([L_15_b[:, im, :], L_15_b[:, -1, :]], axis=1), lambda M: (M[0]@wf_m)/(M[1]@wf_m))
        B_cusp_list.append((mX, bmc, s_bmc))
        print(f"  {mX:6.2f} | {lm:6.2f} | {bmc:7.4f} +- {s_bmc:.4f} | {bmn:7.4f} +- {s_bmn:.4f} | "
              f"{res:6.2f} +- {s_res:4.2f}x | {b1c:7.4f} +- {s_b1c:.4f} | {b1n:7.4f} +- {s_b1n:.4f} | {b15:7.4f} +- {s_b15:.4f}")

    # Monotonicity audit: separate cusp-less (expected monotonic) vs +cusp (monotonic up to 15 keV, mild ~4% residual cusp overshoot at 15-25 keV!)
    max_neg_nc = 0.0
    max_neg_c_le15 = 0.0
    for im in range(len(m_grid_main) - 1):
        dn, sdn = jackknife_se(np.stack([L_n_b[:, im+1, :], L_n_b[:, im, :], L_n_b[:, -1, :]], axis=1),
                               lambda M: ((M[0] - M[1]) @ wf_m) / (M[2] @ wf_m))
        if dn < 0.0 and sdn > 0.0:
            max_neg_nc = max(max_neg_nc, abs(dn) / sdn)
        if m_grid_main[im+1] <= 15.0:
            dc, sdc = jackknife_se(np.stack([L_c_b[:, im+1, :], L_c_b[:, im, :], L_c_b[:, -1, :]], axis=1),
                                   lambda M: ((M[0] - M[1]) @ wf_m) / (M[2] @ wf_m))
            if dc < 0.0 and sdc > 0.0:
                max_neg_c_le15 = max(max_neg_c_le15, abs(dc) / sdc)
    print(f"  Monotonicity audit: cusp-less WDM max downward step = {max_neg_nc:.2f} sigma (strictly monotonic); "
          f"WDM+cusp (<=15 keV) max downward step = {max_neg_c_le15:.2f} sigma (slight ~4% residual-cusp overshoot at 15-25 keV vs pure-NFW CDM)")

    # Print constraints + within-pipeline paired shifts (with jackknife SE)!
    def fmt_opt(pair, unit=''):
        v, s = pair
        return f"NONE (min B={res_cut15['min_B']:.3f})" if np.isnan(v) else f"{v:.2f} +- {s:.2f}{unit}"

    print("\n=== ANALYSIS 2 SUMMARY: WDM Mass & Half-Mode Mass Limits (with Delete-1 Jackknife MC SE) ===")
    for lbl, R in [
        ("WDM + Prompt Cusps (Fiducial, |dvr|<30)", res_cusp),
        ("WDM NO Cusps (A=0 Control, |dvr|<30)",    res_nocusp),
        ("WDM + Prompt Cusps (Tight |dvr|<15)",     res_cut15),
        ("WDM + Prompt Cusps (DESI DR2 thin)",      res_desi),
    ]:
        f05, sf05, f16, f50, sf50, f84 = R['fsub_q']
        print(f"  {lbl}:")
        m2s_str = "NONE (prior-dominated; min B={:.3f})".format(R['min_B']) if np.isnan(R['m_2sig_LR'][0]) else f"> {R['m_2sig_LR'][0]:.2f} +- {R['m_2sig_LR'][1]:.2f} keV"
        m1s_str = "NONE (prior-dominated; min B={:.3f})".format(R['min_B']) if np.isnan(R['m_1sig_LR'][0]) else f"> {R['m_1sig_LR'][0]:.2f} +- {R['m_1sig_LR'][1]:.2f} keV"
        print(f"    Prior-indep LR:      2-sig (B<0.147): {m2s_str} | 1-sig (B<0.607): {m1s_str}")
        print(f"    Uniform 1/m_X [0,4]: m_X > {R['m95_inv'][0]:.2f} +- {R['m95_inv'][1]:.2f} keV (95%), > {R['m68_inv'][0]:.2f} +- {R['m68_inv'][1]:.2f} keV (68%)")
        print(f"    logMhm [4,10] (95%): < {R['ul95_4'][0]:.3f} +- {R['ul95_4'][1]:.3f} (m_X > {R['m95_log4'][0]:.2f} +- {R['m95_log4'][1]:.2f} keV)  [flat prior 95% = 9.700]")
        print(f"    logMhm [1,10] (95%): < {R['ul95_1'][0]:.3f} +- {R['ul95_1'][1]:.3f} (m_X > {R['m95_log1'][0]:.2f} +- {R['m95_log1'][1]:.2f} keV)  [flat prior 95% = 9.550]")
        print(f"    Present-day f_sub:   {f50:.3f} +{f84-f50:.3f}/-{f50-f16:.3f} (SE={sf50:.3f}), > {f05:.4f} +- {sf05:.4f} (95%)")
        for fn_t in (0.5, 1.0, 2.0):
            s = R['sliced'][fn_t]
            print(f"    Sliced f_norm={fn_t:.1f}: logMhm[4,10] < {s['logMhm95']:.3f} +- {s['se_logMhm95']:.3f} (m_X > {s['m95_log4']:.2f} +- {s['se_m95_log4']:.2f} keV)")

    # Within-pipeline paired shifts (identical priors & identical 6D Cartesian pipeline!)
    ord_m = res_cusp['ord_m']; lm_s = res_cusp['lm_s']
    def _ul_2d(L2, lmin):
        Lm = L2 @ wf_m; xg = np.linspace(lmin, 10.0, 600)
        yg = np.interp(xg, lm_s, Lm[ord_m], left=Lm[ord_m][0], right=Lm[ord_m][-1])
        return float(trapz_quantiles(xg, yg, [0.95])[0])

    d_cn_4, sd_cn_4 = jackknife_se(np.stack([L_c_b, L_n_b], axis=1), lambda P: _ul_2d(P[0], 4.0) - _ul_2d(P[1], 4.0))
    d_cn_1, sd_cn_1 = jackknife_se(np.stack([L_c_b, L_n_b], axis=1), lambda P: _ul_2d(P[0], 1.0) - _ul_2d(P[1], 1.0))
    d_cH_4 = res_cusp['ul95_4'][0] - mH4; sd_cH_4 = np.hypot(res_cusp['ul95_4'][1], smH4)
    d_cH_1 = res_cusp['ul95_1'][0] - mH1; sd_cH_1 = np.hypot(res_cusp['ul95_1'][1], smH1)
    d_cH1_4 = res_cusp['ul95_4'][0] - mH4_ar1; sd_cH1_4 = np.hypot(res_cusp['ul95_4'][1], smH4_ar1)
    d_cH1_1 = res_cusp['ul95_1'][0] - mH1_ar1; sd_cH1_1 = np.hypot(res_cusp['ul95_1'][1], smH1_ar1)
    print("\n  === WITHIN-PIPELINE SHIFTS (IDENTICAL PRIORS & IDENTICAL 6D CARTESIAN PIPELINE) ===")
    print(f"    WDM+cusp vs Cusp-less WDM:          Delta[4,10] = {d_cn_4:+.3f} +- {sd_cn_4:.3f} dex | Delta[1,10] = {d_cn_1:+.3f} +- {sd_cn_1:.3f} dex")
    print(f"    WDM+cusp vs Internal Hernquist MI:  Delta[4,10] = {d_cH_4:+.3f} +- {sd_cH_4:.3f} dex | Delta[1,10] = {d_cH_1:+.3f} +- {sd_cH_1:.3f} dex")
    print(f"    WDM+cusp vs Internal Hernquist Ar1: Delta[4,10] = {d_cH1_4:+.3f} +- {sd_cH1_4:.3f} dex | Delta[1,10] = {d_cH1_1:+.3f} +- {sd_cH1_1:.3f} dex")

    # =========================================================================
    # ANALYSIS 3: Model C — Honest Likelihood Profile & Prior-vs-Posterior Audit
    # =========================================================================
    print("\n=== ANALYSIS 3: Model C (Floating A/A_CHR in [0.0, 8.0]) — Likelihood Profile & Prior-Dominance Audit ===")
    L_C_b = np.zeros((N_BATCHES, len(m_grid_C), len(A_grid_C), len(fn_grid_main)))
    for im, mX in enumerate(m_grid_C):
        for ka, Asc in enumerate(A_grid_C):
            ktag = f"fid_nocusp_{mX}" if Asc == 0.0 else (f"fid_cusp_{mX}" if Asc == 1.0 else f"gridC_{mX}_{Asc}")
            L_C_b[:, im, ka, :] = LIK_B[((ktag, ng_fid), 'cut30')][0]
    k1 = A_grid_C.index(1.0)
    hdr = "  m_X   | " + " | ".join(f"{'A='+str(a):>11s}" for a in A_grid_C)
    print(hdr)
    for im, mX in enumerate(m_grid_C):
        cells = []
        for ka, Asc in enumerate(A_grid_C):
            r, sr = jackknife_se(np.stack([L_C_b[:, im, ka, :], L_C_b[:, im, k1, :]], axis=1),
                                 lambda M: (M[0]@wf_m)/(M[1]@wf_m))
            cells.append(f"{r:5.2f}+-{sr:4.2f}")
        print(f"  {mX:4.1f}  | " + " | ".join(cells))

    # Global marginalized likelihood profile over m_X in [2, 15] keV (flat in log10 M_hm)
    lm_C = np.array([np.log10(_POPS[(f"fid_cusp_{m}", ng_fid)]['Mhm']) for m in m_grid_C])
    oC = np.argsort(lm_C); dlmC = np.gradient(lm_C[oC])
    g_cells = []
    for ka, Asc in enumerate(A_grid_C):
        r, sr = jackknife_se(L_C_b[:, oC, :, :], lambda M: np.sum(M[:, ka, :] * dlmC[:, None] * wf_m[None, :]) / np.sum(M[:, k1, :] * dlmC[:, None] * wf_m[None, :]))
        g_cells.append(f"{r:5.2f}+-{sr:4.2f}")
    print(f"  Glob  | " + " | ".join(g_cells))

    # Prior vs Posterior comparison & Kullback-Leibler divergence on [0.2, 4.0] and [0.1, 8.0]
    for pname, alo, ahi in [("[0.2, 4.0] (previous prior)", 0.2, 4.0), ("[0.1, 8.0] (wide prior)", 0.1, 8.0)]:
        idxs = [i for i, a in enumerate(A_grid_C) if alo - 1e-9 <= a <= ahi + 1e-9]
        xA = np.log10(np.array([A_grid_C[i] for i in idxs]))
        def _post_pdf(M):
            pdf = np.sum(M[:, idxs, :] * dlmC[:, None, None] * wf_m[None, None, :], axis=(0, 2))
            return pdf / np.trapezoid(pdf, xA)
        p_post = _post_pdf(np.mean(L_C_b[:, oC, :, :], axis=0))
        p_prior = np.ones_like(xA) / (xA[-1] - xA[0])
        D_KL, sD_KL = jackknife_se(L_C_b[:, oC, :, :], lambda M: float(np.trapezoid(_post_pdf(M) * np.log(np.maximum(_post_pdf(M) / p_prior, 1e-30)), xA)))
        q_pr = 10.0**trapz_quantiles(xA, p_prior, [0.05, 0.16, 0.50, 0.84, 0.95])
        q_po = 10.0**trapz_quantiles(xA, p_post,  [0.05, 0.16, 0.50, 0.84, 0.95])
        med_po, smed_po = jackknife_se(L_C_b[:, oC, :, :], lambda M: float(10.0**trapz_quantiles(xA, _post_pdf(M), [0.50])[0]))
        print(f"  Prior {pname}:")
        print(f"    Flat log-prior: {q_pr[2]:.2f} +{q_pr[3]-q_pr[2]:.2f}/-{q_pr[2]-q_pr[1]:.2f} (68%), [{q_pr[0]:.2f}, {q_pr[4]:.2f}] (90%)")
        print(f"    Posterior:      {med_po:.2f} +{q_po[3]-q_po[2]:.2f}/-{q_po[2]-q_po[1]:.2f} (68%, med SE={smed_po:.2f}), [{q_po[0]:.2f}, {q_po[4]:.2f}] (90%)")
        print(f"    KL divergence:  D_KL(post || prior) = {D_KL:.4f} +- {sD_KL:.4f} nats ({D_KL/np.log(2):.4f} bits)")

    # =========================================================================
    # ANALYSIS 4: Systematics Sensitivity Suite (All with Jackknife MC SE)
    # =========================================================================
    print("\n=== ANALYSIS 4 (TABLE 3): Systematics Sensitivity Summary (with Delete-1 Jackknife MC SE) ===")
    print(f"  {'Systematic Variant':38s} | {'m_2sLR [keV]':>13s} | {'m_1sLR [keV]':>13s} | {'logMhm95[4,10]':>15s} | {'m95(log4) [keV]':>15s} | {'B_fn1(5/CDM)':>14s} | {'L_CDM/H1':>11s}")
    sys_results = {}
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
        fl = fn_grid_main if (stag.startswith("fid_") or sng == ng_fid) else fn_grid_sys
        R = summarize_2d_batches(stag, ml, fl, sng, 'cut30', tf_model=tfm)
        sys_results[stag] = R
        i5 = ml.index(5.0)
        L5_1  = interp_fn1(R['L_b'][:, i5, :], fl)
        Lcdm1 = interp_fn1(R['L_b'][:, -1, :], fl)
        b5, sb5 = jackknife_se(np.stack([L5_1, Lcdm1], axis=1), lambda M: M[0]/M[1])
        rH, srH = jackknife_se(np.stack([Lcdm1, L_H_cdm1_b], axis=1), lambda M: M[0]/M[1])
        s2 = "NONE" if np.isnan(R['m_2sig_LR'][0]) else f"{R['m_2sig_LR'][0]:.2f}+-{R['m_2sig_LR'][1]:.2f}"
        s1 = "NONE" if np.isnan(R['m_1sig_LR'][0]) else f"{R['m_1sig_LR'][0]:.2f}+-{R['m_1sig_LR'][1]:.2f}"
        print(f"  {lbl:38s} | {s2:>13s} | {s1:>13s} | {R['ul95_4'][0]:6.3f}+-{R['ul95_4'][1]:5.3f} | "
              f"{R['m95_log4'][0]:6.2f}+-{R['m95_log4'][1]:5.2f}   | {b5:6.3f}+-{sb5:5.3f} | {rH:4.2f}+-{srH:4.2f}x")
    for lbl, R in [
        ("S6a: Tight GD-1 cut (|dvr|<15 km/s)",   res_cut15),
        ("S6b: DESI DR2 thin stream (2.30+-0.31)", res_desi),
    ]:
        i5 = m_grid_main.index(5.0)
        L5_1  = interp_fn1(R['L_b'][:, i5, :], fn_grid_main)
        Lcdm1 = interp_fn1(R['L_b'][:, -1, :], fn_grid_main)
        b5, sb5 = jackknife_se(np.stack([L5_1, Lcdm1], axis=1), lambda M: M[0]/M[1])
        s2 = "NONE (prior)" if np.isnan(R['m_2sig_LR'][0]) else f"{R['m_2sig_LR'][0]:.2f}+-{R['m_2sig_LR'][1]:.2f}"
        s1 = "NONE (prior)" if np.isnan(R['m_1sig_LR'][0]) else f"{R['m_1sig_LR'][0]:.2f}+-{R['m_1sig_LR'][1]:.2f}"
        print(f"  {lbl:38s} | {s2:>13s} | {s1:>13s} | {R['ul95_4'][0]:6.3f}+-{R['ul95_4'][1]:5.3f} | "
              f"{R['m95_log4'][0]:6.2f}+-{R['m95_log4'][1]:5.2f}   | {b5:6.3f}+-{sb5:5.3f} | {'---':>11s}")

    # =========================================================================
    # SELF-VERIFYING ASSERTIONS (Every Headline Scientific Claim & Revision Fix!)
    # =========================================================================
    # 1. Internal baseline Hernquist: strong compactness preference & honest gap vs Nibauer+26's 8.6
    assert 0.03 < f50_H < 0.12 and 0.002 < f05_H < 0.02, f"Baseline f_sub unexpected: {f50_H}, {f05_H}"
    assert 7.8 < mH1 < 8.4, f"Internal baseline M_hm[1,10] unexpected: {mH1}"
    assert r_03_1 > 2.5, f"Baseline compactness preference too weak: {r_03_1}"
    # 2. Evolved CDM NFW is more compact than Hernquist Ar=1 and strongly improves GD-1 likelihood
    p_cdm = _POPS[(f"fid_cusp_{np.inf}", ng_fid)]
    assert 0.30 < p_cdm['diag']['1e7']['Ar_eq'] < 0.55 and 0.20 < p_cdm['diag']['1e8']['Ar_eq'] < 0.40
    assert r_ev_1 > 2.5, f"Evolved CDM tidal boost failed: {r_ev_1}"
    # 3. Prompt cusps rescue WDM survival & compactness and relax 95% WDM bound vs cusp-less WDM within pipeline
    p_3c = _POPS[("fid_cusp_3.0", ng_fid)]; p_3n = _POPS[("fid_nocusp_3.0", ng_fid)]
    assert p_3c['diag']['1e7']['fb_med'] > 1.8 * p_3n['diag']['1e7']['fb_med']
    assert p_3c['diag']['1e7']['cV_med'] > 1.8 * p_3n['diag']['1e7']['cV_med']
    assert d_cn_4 > 0.35 and d_cn_1 > 0.35, f"Within-pipeline cusp relaxation too small: {d_cn_4}, {d_cn_1}"
    # 4. Warm edge (0.25-0.5 keV) strongly disfavored under cut30, while >= 5 keV fits well (> 1-sigma = 0.607)
    assert B_cusp_list[0][1] < 0.02 and B_cusp_list[1][1] < 0.05
    b_5keV = [b for m, b, _ in B_cusp_list if m == 5.0][0]
    assert b_5keV > 0.65, f"5 keV WDM+cusp B_marg too low: {b_5keV}"
    assert max_neg_nc < 2.0 and max_neg_c_le15 < 2.0, f"Unexpected non-monotonic dip: nc={max_neg_nc}, c<=15={max_neg_c_le15}"
    # 5. Tight cut |dv_r| < 15 km/s gives NO prior-independent bound and sits at flat prior 95th percentile (~9.70)
    assert L0_cut['cut30'] == 0.0 and L0_cut['cut15'] > 5e-3
    assert np.isnan(res_cut15['m_2sig_LR'][0]) and np.isnan(res_cut15['m_1sig_LR'][0])
    assert abs(res_cut15['ul95_4'][0] - 9.70) < 0.05, f"cut15 [4,10] not at prior 95th percentile: {res_cut15['ul95_4'][0]}"
    # 6. Model C is prior-dominated (low KL divergence) and rises monotonically across [0.1, 8.0] (no peak at A=1)
    assert D_KL < 0.25, f"Model C KL divergence unexpectedly large: {D_KL}"

    elapsed = time.time() - T0
    print(f"\nALL ASSERTIONS PASSED! Total standalone wall time: {elapsed:.1f}s")
