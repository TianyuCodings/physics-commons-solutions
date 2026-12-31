#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-008306:
  "Relative erosion of initially smooth molybdenum and tungsten under type-I ELMs"

Dependencies: Python 3 standard library, numpy, scipy only (no network, no external files).

Computes and verifies:
  1. Critically evaluated solid+liquid W & Mo thermophysical properties (300 - 12000 K),
     H(T) <-> T(H) inversion accuracy, and Clausius-Clapeyron consistency.
  2. Four independent published benchmarks:
       (a) Analytical two-region Neumann Stefan problem;
       (b) L. Zhang et al., Nucl. Fusion 63, 076010 (2023), Tables 3-4 (100 us CPF on W & Mo);
       (c) Sinclair et al., Sci. Rep. 7, 12273 (2017) (1 ms flat-top laser on 0.5 mm Mo);
       (d) Paschalidis et al., arXiv:2406.10435 (2024), Table I (ITER 7 mm W monoblock).
  3. Strong-evaporation spatial & temporal grid convergence (F_HF = 80, 180, 2000 MJ m^-2 s^-1/2).
  4. Single-pulse nonlinear melting thresholds F_m(T_0) across tau_p in [0.1, 1.0] ms and
     square / Fundamenski-Eich waveforms.
  5. Single-pulse evaporative and shallow-water melt-motion (TEMHD, pressure-gradient, recoil)
     mass-loss ratios R = dm_Mo / dm_W and evaporative mass-loss inversion F_inv(tau_p, T_0).
  5b. High-flux evaporation sweep (F_HF up to 2000-3000 MJ m^-2 s^-1/2), crossing flux F_{1.393}
      where R_z,evap drops below the fixed-6000/7200 K reference 1.393, and self-consistent
      flux-dependent energy-limited ratio R_evap^EL(q_abs).
  5c. Sinclair (2017) 1 ms regime (F_HF = 35-57, Q = 1.11-1.80 MJ/m^2) at explicit initial
      temperatures T_0 = 300 K, 700 K, and 1000 K (both 0.5 mm radiative foil and 5 mm bulk).
  5d. Logarithmic-slope audit d ln(dm)/dQ vs Sinclair (2017) (2.69) and Klimov (2009) (3.5)
      at tau_p = 1.0 ms and 0.5 ms over Q = 1.2-1.8 MJ/m^2.
  6. TEMHD thermionic work-function / space-charge sensitivity and Funada-Joseph viscous
     Kelvin-Helmholtz splashing stability (Purdue DOE DE-FG02-08ER54979, 2014).
  7. Multi-pulse train evolution (N = 1..50 pulses) on actively cooled 7 mm ITER-like
     monoblocks and passively/radiatively cooled 2 mm bulk plates.
  8. Full physical uncertainty & sensitivity envelope (f_ret, k_l_Mo, P_v, W Wilthan-cp P_v).
"""

import math
import time
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.linalg import solve_banded
from scipy.optimize import brentq
from scipy.special import erf, erfc

# =============================================================================
# PHYSICAL CONSTANTS
# =============================================================================
R_GAS = 8.31446261815324     # J / (mol K)
SIGMA_SB = 5.670374419e-8    # W / (m^2 K^4)
E_CHARGE = 1.602176634e-19   # C
K_BOLTZ = 1.380649e-23       # J / K
L0_LORENZ = 2.443e-8         # W Ohm K^-2
P_ATM = 101325.0             # Pa
P_BAR = 1.0e5                # Pa
T_REF = 298.15               # K

# =============================================================================
# VERBATIM PUBLISHED THERMOPHYSICAL DATA TABLES
# =============================================================================

# Desai (1987), JPCRD 16, 91-108, Table 14: Mo solid C_p [J/(mol K)] & H-H(298.15) [J/mol]
_MO_DESAI_T_S = np.array([
    298.15, 300.0, 350.0, 400.0, 450.0, 500.0, 550.0, 600.0, 650.0, 700.0,
    750.0, 800.0, 850.0, 900.0, 950.0, 1000.0, 1100.0, 1200.0, 1300.0, 1400.0,
    1500.0, 1600.0, 1700.0, 1800.0, 1900.0, 2000.0, 2100.0, 2200.0, 2300.0,
    2400.0, 2500.0, 2600.0, 2700.0, 2800.0, 2897.0
], dtype=float)
_MO_DESAI_CP_S = np.array([
    23.900, 23.918, 24.555, 25.078, 25.507, 25.874, 26.192, 26.470, 26.721, 26.960,
    27.197, 27.432, 27.671, 27.905, 28.139, 28.380, 28.900, 29.481, 30.129, 30.849,
    31.647, 32.500, 33.398, 34.367, 35.415, 36.540, 37.748, 39.074, 40.503,
    42.058, 43.830, 45.900, 48.390, 51.485, 55.058
], dtype=float)
_MO_DESAI_H_S = np.array([
    0.0, 44.0, 1257.0, 2498.0, 3763.0, 5047.0, 6349.0, 7666.0, 8996.0, 10338.0,
    11691.0, 13057.0, 14435.0, 15824.0, 17226.0, 18638.0, 21502.0, 24420.0, 27400.0, 30449.0,
    33573.0, 36780.0, 40074.0, 43462.0, 46951.0, 50548.0, 54261.0, 58102.0, 62079.0,
    66206.0, 70499.0, 74982.0, 79692.0, 84681.0, 89844.0
], dtype=float)

# Ho, Powell & Liley (1972), JPCRD 1(2), 279-421, p. 365: Mo solid k [W/(m K)]
# (consistent within 7.9-11% (2sigma) over 1800-2800 K and 1.1% at 2736 K with H. B. Schonfeld et al., arXiv:2604.09873, 2026)
_MO_HPL_T_S = np.array([
    250.0, 298.2, 300.0, 350.0, 400.0, 500.0, 600.0, 700.0, 800.0, 900.0,
    1000.0, 1100.0, 1200.0, 1300.0, 1400.0, 1500.0, 1600.0, 1700.0, 1800.0,
    1900.0, 2000.0, 2200.0, 2400.0, 2600.0, 2800.0, 2897.0
], dtype=float)
_MO_HPL_K_S = np.array([
    140.0, 138.0, 138.0, 136.0, 134.0, 130.0, 126.0, 122.0, 118.0, 115.0,
    112.0, 108.0, 105.0, 103.0, 100.0, 98.0, 96.0, 94.4, 92.9,
    91.5, 90.3, 88.2, 86.6, 85.2, 84.0, 83.4
], dtype=float)

# Desai, Chu, James & Ho (1984), JPCRD 13, 1069-1096, Table 3: Mo expansion 1+dL/L0 = rho_corr/rho_uncorr
_MO_EXP_T = np.array([
    293.0, 500.0, 600.0, 700.0, 800.0, 900.0, 1000.0, 1100.0, 1200.0,
    1300.0, 1400.0, 1500.0, 1600.0, 1700.0, 1800.0, 1900.0, 2000.0,
    2200.0, 2400.0, 2600.0, 2800.0, 2894.0
], dtype=float)
_MO_EXP_RATIO = np.array([
    5.34/5.34, 10.57/10.56, 13.17/13.15, 15.81/15.78, 18.50/18.45,
    21.23/21.16, 24.00/23.91, 26.81/26.69, 29.66/29.51, 32.54/32.35,
    35.46/35.23, 38.42/38.14, 41.41/41.08, 44.43/44.04, 47.48/47.02,
    50.56/50.03, 53.67/53.06, 59.98/59.18, 66.40/65.37, 72.93/71.61,
    79.57/77.90, 82.73/80.86
], dtype=float)

# Desai (1987), Table 16: Mo vapor pressure Delta_G & Delta_H [J/mol] (1 atm reference; avoids
# NIST-JANAF Mo1(l) 5000 K row sign typo; uniform 200 K liquid grid gives T_b = 4983.4 K)
_MO_VP_T_S = np.array([
    1000., 1200., 1400., 1600., 1800., 2000., 2200., 2400., 2600., 2700., 2800., 2897.
], dtype=float)
_MO_VP_DG_S = np.array([
    507675., 478469., 449553., 420924., 392586., 364540.,
    336798., 309367., 282259., 268833., 255493., 242644.
], dtype=float)
_MO_VP_DH_S = np.array([
    654451., 652827., 650958., 648799., 646316., 643482.,
    640267., 636633., 632509., 630210., 627711., 625086.
], dtype=float)

_MO_VP_T_L = np.array([
    2897., 3000., 3200., 3400., 3600., 3800., 4000., 4200., 4400., 4600., 4800., 5000.
], dtype=float)
_MO_VP_DG_L = np.array([
    242644., 230460., 206945., 183578., 160318., 137140., 114012.,
    90895., 67769., 44602., 21377., -1935.
], dtype=float)
_MO_VP_DH_L = np.array([
    585986., 584461., 581925., 579798., 578133., 576975., 576364.,
    576329., 576888., 578054., 579825., 582200.
], dtype=float)

# NIST-JANAF 4th ed. (Chase 1998) Mo1(g) C_p [J/(mol K)] for >5000 K Gibbs-Helmholtz extension
_MO_JANAF_T_EXT = np.array([5000., 5100., 5200., 5300., 5400., 5500., 5600., 5700., 5800., 5900., 6000.])
_MO_JANAF_CPG_EXT = np.array([53.713, 55.185, 56.640, 58.072, 59.485, 60.874, 62.239, 63.577, 64.887, 66.164, 67.413])

# NIST-JANAF 4th ed. (Chase 1998) W1(g) - W1(s,l) Delta_G & Delta_H [J/mol] (1 bar reference)
_W_VP_T_S = np.array([1000., 1500., 2000., 2500., 2800., 3000., 3200., 3400., 3500., 3600.], dtype=float)
_W_VP_DG_S = np.array([710.019, 638.808, 567.392, 496.110, 453.459, 425.085, 396.786, 368.595, 354.553, 340.558]) * 1e3
_W_VP_DH_S = np.array([851.892, 852.978, 852.935, 851.915, 851.086, 850.209, 848.813, 846.688, 845.246, 843.431]) * 1e3

_W_VP_T_L = np.arange(3700.0, 6001.0, 100.0)
_W_VP_DG_L = np.array([
    326.810, 313.838, 300.846, 287.831, 274.792, 261.726, 248.634, 235.512,
    222.362, 209.181, 195.969, 182.726, 169.451, 156.144, 142.806, 129.435,
    116.034, 102.601, 89.137, 75.643, 62.119, 48.565, 34.983, 21.373
], dtype=float) * 1e3
_W_VP_DH_L = np.array([
    806.403, 807.141, 807.977, 808.909, 809.931, 811.038, 812.227, 813.489,
    814.820, 816.213, 817.661, 819.158, 820.696, 822.271, 823.876, 825.505,
    827.152, 828.814, 830.484, 832.159, 833.835, 835.508, 837.175, 838.834
], dtype=float) * 1e3


def _build_mo_vp_liquid_extended():
    t_ext = np.arange(5000.0, 12001.0, 100.0)
    cpg_interp = PchipInterpolator(_MO_JANAF_T_EXT, _MO_JANAF_CPG_EXT, extrapolate=True)
    cp_l = 40.350
    dh_5000, dg_5000 = 582200.0, -1935.0
    ds_5000 = (dh_5000 - dg_5000) / 5000.0
    t_fine = np.linspace(5000.0, 12000.0, 7001)
    cpg_fine = np.where(t_fine <= 6000.0, cpg_interp(np.minimum(t_fine, 6000.0)), _MO_JANAF_CPG_EXT[-1])
    dcp = cpg_fine - cp_l
    dt = t_fine[1] - t_fine[0]
    dh_fine = dh_5000 + np.concatenate([[0.0], np.cumsum(0.5 * (dcp[:-1] + dcp[1:]) * dt)])
    ds_fine = ds_5000 + np.concatenate([[0.0], np.cumsum(0.5 * (dcp[:-1]/t_fine[:-1] + dcp[1:]/t_fine[1:]) * dt)])
    dg_fine = dh_fine - t_fine * ds_fine
    idx = np.searchsorted(t_fine, t_ext[1:])
    return (np.concatenate([_MO_VP_T_L, t_ext[1:]]),
            np.concatenate([_MO_VP_DG_L, dg_fine[idx]]),
            np.concatenate([_MO_VP_DH_L, dh_fine[idx]]))


def _build_w_vp_extended(wilthan_cp_adjust=False):
    dg_3695 = _W_VP_DG_L[0] - 5.0 * (_W_VP_DG_L[1] - _W_VP_DG_L[0]) / 100.0
    dh_3695 = _W_VP_DH_L[0] - 5.0 * (_W_VP_DH_L[1] - _W_VP_DH_L[0]) / 100.0
    t_l = np.concatenate([[3695.0], _W_VP_T_L])
    dg_l = np.concatenate([[dg_3695], _W_VP_DG_L])
    dh_l = np.concatenate([[dh_3695], _W_VP_DH_L])
    t_ext = np.arange(6100.0, 12001.0, 100.0)
    dcp_ext = 52.097 - 35.564
    dh_6000, dg_6000 = dh_l[-1], dg_l[-1]
    ds_6000 = (dh_6000 - dg_6000) / 6000.0
    dh_ext = dh_6000 + dcp_ext * (t_ext - 6000.0)
    ds_ext = ds_6000 + dcp_ext * np.log(t_ext / 6000.0)
    dg_ext = dh_ext - t_ext * ds_ext
    t_all = np.concatenate([t_l, t_ext])
    dg_all = np.concatenate([dg_l, dg_ext])
    dh_all = np.concatenate([dh_l, dh_ext])
    if wilthan_cp_adjust:
        dcp_w = 51.3 - 35.564
        dh_all = dh_all - dcp_w * (t_all - 3695.0)
        ds_corr = -dcp_w * np.log(t_all / 3695.0)
        dg_all = dg_all - dcp_w * (t_all - 3695.0) - t_all * ds_corr
    return t_all, dg_all, dh_all


_MO_VP_T_LEXT, _MO_VP_DG_LEXT, _MO_VP_DH_LEXT = _build_mo_vp_liquid_extended()
_W_VP_T_LEXT, _W_VP_DG_LEXT, _W_VP_DH_LEXT = _build_w_vp_extended(False)
_W_VP_T_LWIL, _W_VP_DG_LWIL, _W_VP_DH_LWIL = _build_w_vp_extended(True)


# =============================================================================
# MATERIAL CLASS (FAST PRECOMPUTED LOOKUPS FOR C-SPEED np.interp INSIDE NEWTON)
# =============================================================================
class Material:
    def __init__(self, name, *, kl_scale=1.0, pv_scale=1.0, wf_ev=None,
                 a_eff_si=None, w_wilthan_pv=False):
        self.name = name
        self.kl_scale = float(kl_scale)
        self.pv_scale = float(pv_scale)
        self.w_wilthan_pv = bool(w_wilthan_pv)

        if name == 'W':
            self.M = 0.18384
            self.Tm = 3695.0
            self.dh_f = 52300.0 / self.M
            self.rho0 = 19250.0
            self.wf_ev = 4.55 if wf_ev is None else float(wf_ev)
            self.a_eff = 60.0e4 if a_eff_si is None else float(a_eff_si)
            self._p_ref = P_BAR
            t_s_join = np.concatenate([_W_VP_T_S, [3695.0]])
            dg_s_join = np.concatenate([_W_VP_DG_S, [_W_VP_DG_LEXT[0]]])
            dh_s_3695 = _W_VP_DH_S[-1] + 0.95 * (_W_VP_DH_S[-1] - _W_VP_DH_S[-2])
            dh_s_join = np.concatenate([_W_VP_DH_S, [dh_s_3695]])
            dg_s_sp = PchipInterpolator(t_s_join, dg_s_join)
            dh_s_sp = PchipInterpolator(t_s_join, dh_s_join)
            if self.w_wilthan_pv:
                dg_l_sp = PchipInterpolator(_W_VP_T_LWIL, _W_VP_DG_LWIL)
                dh_l_sp = PchipInterpolator(_W_VP_T_LWIL, _W_VP_DH_LWIL)
            else:
                dg_l_sp = PchipInterpolator(_W_VP_T_LEXT, _W_VP_DG_LEXT)
                dh_l_sp = PchipInterpolator(_W_VP_T_LEXT, _W_VP_DH_LEXT)
        elif name == 'Mo':
            self.M = 0.09595
            self.Tm = 2897.0
            self.dh_f = 39100.0 / self.M
            self.rho0 = 10220.0
            self.wf_ev = 4.55 if wf_ev is None else float(wf_ev)
            self.a_eff = 60.0e4 if a_eff_si is None else float(a_eff_si)
            self._p_ref = P_ATM
            dt = _MO_EXP_T - 293.0
            A = np.column_stack([dt, dt**2, dt**3])
            self._mo_exp_coef, _, _, _ = np.linalg.lstsq(A, _MO_EXP_RATIO - 1.0, rcond=None)
            self._mo_T_lut = np.linspace(250.0, self.Tm, 2648)
            cp_sp = PchipInterpolator(_MO_DESAI_T_S, _MO_DESAI_CP_S)
            h_sp = PchipInterpolator(_MO_DESAI_T_S, _MO_DESAI_H_S)
            k_sp = PchipInterpolator(_MO_HPL_T_S, _MO_HPL_K_S)
            self._mo_cp_lut = cp_sp(np.clip(self._mo_T_lut, 298.15, self.Tm)) / self.M
            self._mo_k_lut = k_sp(self._mo_T_lut)
            self._mo_h_sp = h_sp
            dg_s_sp = PchipInterpolator(_MO_VP_T_S, _MO_VP_DG_S)
            dh_s_sp = PchipInterpolator(_MO_VP_T_S, _MO_VP_DH_S)
            dg_l_sp = PchipInterpolator(_MO_VP_T_LEXT, _MO_VP_DG_LEXT)
            dh_l_sp = PchipInterpolator(_MO_VP_T_LEXT, _MO_VP_DH_LEXT)
        else:
            raise ValueError(name)

        self._vp_Ts0 = 1000.0
        self._vp_Ts_n = int(self.Tm - 1000.0)
        self._vp_Ts = np.linspace(1000.0, self.Tm, self._vp_Ts_n + 1)
        self._vp_dgs = dg_s_sp(self._vp_Ts)
        self._vp_dhs = dh_s_sp(self._vp_Ts) / self.M
        self._vp_Tl0 = self.Tm
        self._vp_Tl_n = int(11900.0 - self.Tm)
        self._vp_Tl = np.linspace(self.Tm, 11900.0, self._vp_Tl_n + 1)
        self._vp_dgl = dg_l_sp(self._vp_Tl)
        self._vp_dhl = dh_l_sp(self._vp_Tl) / self.M
        self._evap_pref = math.sqrt(self.M / (2.0 * math.pi * R_GAS))
        self._wf_over_k = self.wf_ev * E_CHARGE / K_BOLTZ
        self._two_k_over_e = 2.0 * K_BOLTZ / E_CHARGE

        self._Ts_grid = np.linspace(T_REF, self.Tm, 2001)
        if self.name == 'W':
            cp_v = self.cp_solid(self._Ts_grid)
            dt_g = self._Ts_grid[1] - self._Ts_grid[0]
            self._Hs_grid = np.concatenate([[0.0], np.cumsum(0.5 * (cp_v[:-1] + cp_v[1:]) * dt_g)])
        else:
            self._Hs_grid = self._mo_h_sp(self._Ts_grid) / self.M
        self.hs_tm = float(self._Hs_grid[-1])
        self.hl_tm = self.hs_tm + self.dh_f
        self.cp_l_const = float(self.cp_liquid(self.Tm))
        inv_sp = PchipInterpolator(self._Hs_grid, self._Ts_grid)
        self._H_inv_n = 4000
        self._H_inv_grid = np.linspace(0.0, self.hs_tm, self._H_inv_n + 1)
        self._inv_dh_s = self._H_inv_n / self.hs_tm
        self._T_inv_grid = inv_sp(self._H_inv_grid)
        self._dTdh_inv_grid = 1.0 / self.cp_solid(self._T_inv_grid)
        self._kappa_s_inv_grid = self.rho_solid(self._T_inv_grid) * self.k_solid(self._T_inv_grid)
        self._dT_inv_diff = np.append(np.diff(self._T_inv_grid), 0.0)
        self._ddTdh_inv_diff = np.append(np.diff(self._dTdh_inv_grid), 0.0)
        self._dkappa_s_inv_diff = np.append(np.diff(self._kappa_s_inv_grid), 0.0)
        self._cp_ref = float(self.cp_solid(T_REF))
        self._inv_cp_ref = 1.0 / self._cp_ref
        self._inv_cp_l = 1.0 / self.cp_l_const
        self._inv_dh_f = 1.0 / self.dh_f
        self._inv_rho_s_tm = 1.0 / float(self.rho_solid(self.Tm))
        self._inv_rho_l_tm = 1.0 / float(self.rho_liquid(self.Tm))
        self._k_s_tm = float(self.k_solid(self.Tm))
        self._k_l_tm = float(self.k_liquid(self.Tm))
        self._Tl_n = int(12000.0 - self.Tm)
        self._Tl_lut = np.linspace(self.Tm, 12000.0, self._Tl_n + 1)
        self._rho_l_lut = self.rho_liquid(self._Tl_lut)
        self._kappa_l_lut = self._rho_l_lut * self.k_liquid(self._Tl_lut)
        self._drho_l_diff = np.append(np.diff(self._rho_l_lut), 0.0)
        self._dkappa_l_diff = np.append(np.diff(self._kappa_l_lut), 0.0)

    def eval_thermal_state(self, h, dT_mush=0.0):
        h_min = float(h.min())
        h_max = float(h.max())
        if h_min >= 0.0 and h_max < self.hs_tm:
            x = h * self._inv_dh_s
            idx = x.astype(np.intp)
            frac = x - idx
            T = self._T_inv_grid[idx] + frac * self._dT_inv_diff[idx]
            dTdh = self._dTdh_inv_grid[idx] + frac * self._ddTdh_inv_diff[idx]
            kappa = self._kappa_s_inv_grid[idx] + frac * self._dkappa_s_inv_diff[idx]
            return T, None, dTdh, kappa

        n = h.shape[0]
        T = np.empty(n, dtype=float)
        phi = np.zeros(n, dtype=float)
        dTdh = np.empty(n, dtype=float)
        kappa = np.empty(n, dtype=float)

        m_s = h < self.hs_tm
        if h_max < self.hs_tm:
            m_pos = h >= 0.0
            if np.any(m_pos):
                x = h[m_pos] * self._inv_dh_s
                idx = x.astype(np.intp)
                frac = x - idx
                T[m_pos] = self._T_inv_grid[idx] + frac * self._dT_inv_diff[idx]
                dTdh[m_pos] = self._dTdh_inv_grid[idx] + frac * self._ddTdh_inv_diff[idx]
                kappa[m_pos] = self._kappa_s_inv_grid[idx] + frac * self._dkappa_s_inv_diff[idx]
            m_neg = ~m_pos
            if np.any(m_neg):
                T[m_neg] = T_REF + h[m_neg] * self._inv_cp_ref
                dTdh[m_neg] = self._inv_cp_ref
                kappa[m_neg] = self._kappa_s_inv_grid[0]
            return T, None, dTdh, kappa

        if np.any(m_s):
            hs = h[m_s]
            if h_min >= 0.0:
                x = hs * self._inv_dh_s
                idx = x.astype(np.intp)
                frac = x - idx
                T[m_s] = self._T_inv_grid[idx] + frac * self._dT_inv_diff[idx]
                dTdh[m_s] = self._dTdh_inv_grid[idx] + frac * self._ddTdh_inv_diff[idx]
                kappa[m_s] = self._kappa_s_inv_grid[idx] + frac * self._dkappa_s_inv_diff[idx]
            else:
                xc = np.maximum(hs, 0.0) * self._inv_dh_s
                idx = xc.astype(np.intp)
                frac = xc - idx
                Ts = np.where(hs < 0.0, T_REF + hs * self._inv_cp_ref,
                              self._T_inv_grid[idx] + frac * self._dT_inv_diff[idx])
                T[m_s] = Ts
                dTdh[m_s] = np.where(hs < 0.0, self._inv_cp_ref,
                                     self._dTdh_inv_grid[idx] + frac * self._ddTdh_inv_diff[idx])
                kappa[m_s] = np.where(hs < 0.0, self._kappa_s_inv_grid[0],
                                      self._kappa_s_inv_grid[idx] + frac * self._dkappa_s_inv_diff[idx])

        m_l = h > self.hl_tm
        if np.any(m_l):
            Tl = self.Tm + dT_mush + (h[m_l] - self.hl_tm) * self._inv_cp_l
            T[m_l] = Tl
            phi[m_l] = 1.0
            dTdh[m_l] = self._inv_cp_l
            xl = np.clip(Tl - self.Tm, 0.0, float(self._Tl_n))
            il = xl.astype(np.intp)
            fl = xl - il
            kappa[m_l] = self._kappa_l_lut[il] + fl * self._dkappa_l_diff[il]

        m_m = (~m_s) & (~m_l)
        if np.any(m_m):
            f = (h[m_m] - self.hs_tm) * self._inv_dh_f
            phi[m_m] = f
            T[m_m] = self.Tm + dT_mush * f
            dTdh[m_m] = dT_mush * self._inv_dh_f
            rho_m = 1.0 / ((1.0 - f) * self._inv_rho_s_tm + f * self._inv_rho_l_tm)
            k_m = (1.0 - f) * self._k_s_tm + f * self._k_l_tm
            kappa[m_m] = rho_m * k_m
        return T, phi, dTdh, kappa

    def fast_rho_liquid(self, T_sub):
        xl = np.clip(T_sub - self.Tm, 0.0, float(self._Tl_n))
        il = xl.astype(np.intp)
        return self._rho_l_lut[il] + (xl - il) * self._drho_l_diff[il]

    def cp_solid(self, T):
        T = np.asarray(T, dtype=float)
        if self.name == 'W':
            c1 = (21.868372 + 8.068661e-3 * T - 3.756196e-6 * T**2
                  + 1.075862e-9 * T**3 + 1.406637e4 / np.maximum(T, 200.0)**2)
            c2 = 2.022 + 1.315e-2 * T
            return np.where(T <= 3080.0, c1, c2) / self.M
        return np.interp(T, self._mo_T_lut, self._mo_cp_lut)

    def cp_liquid(self, T):
        T = np.asarray(T, dtype=float)
        val = (51.3 if self.name == 'W' else 40.350) / self.M
        return np.full_like(T, val, dtype=float)

    def h_of_T(self, T):
        T = np.asarray(T, dtype=float)
        hs = np.interp(np.minimum(T, self.Tm), self._Ts_grid, self._Hs_grid)
        hl = self.hl_tm + self.cp_l_const * np.maximum(T - self.Tm, 0.0)
        return np.where(T < self.Tm, hs, hl)

    def T_and_phi_of_h(self, h, dT_mush=0.0):
        h_arr = np.asarray(h, dtype=float)
        scalar = h_arr.ndim == 0
        h_arr = np.atleast_1d(h_arr)
        T = np.empty_like(h_arr)
        phi = np.empty_like(h_arr)
        dTdh = np.empty_like(h_arr)

        m_s = h_arr < self.hs_tm
        m_l = h_arr > self.hl_tm
        m_m = (~m_s) & (~m_l)

        if np.any(m_s):
            hs_sub = h_arr[m_s]
            Ts = np.where(hs_sub < 0.0,
                          T_REF + hs_sub / self._cp_ref,
                          np.interp(hs_sub, self._H_inv_grid, self._T_inv_grid))
            T[m_s] = Ts
            phi[m_s] = 0.0
            dTdh[m_s] = 1.0 / self.cp_solid(np.maximum(Ts, 250.0))
        if np.any(m_m):
            f = (h_arr[m_m] - self.hs_tm) / self.dh_f
            phi[m_m] = f
            T[m_m] = self.Tm + dT_mush * f
            dTdh[m_m] = dT_mush / self.dh_f
        if np.any(m_l):
            T[m_l] = self.Tm + dT_mush + (h_arr[m_l] - self.hl_tm) / self.cp_l_const
            phi[m_l] = 1.0
            dTdh[m_l] = 1.0 / self.cp_l_const
        if scalar:
            return float(T[0]), float(phi[0]), float(dTdh[0])
        return T, phi, dTdh

    def rho_solid(self, T):
        T = np.asarray(T, dtype=float)
        if self.name == 'W':
            dt = T - 293.15
            return (19.25 - 2.66207e-4 * dt - 3.0595e-9 * dt**2 - 9.5185e-12 * dt**3) * 1e3
        dt = np.clip(T, 250.0, self.Tm) - 293.0
        c1, c2, c3 = self._mo_exp_coef
        return 10220.0 / (1.0 + c1 * dt + c2 * dt**2 + c3 * dt**3)**3

    def rho_liquid(self, T):
        T = np.asarray(T, dtype=float)
        if self.name == 'W':
            dt = np.maximum(T - self.Tm, 0.0)
            return np.maximum((16.267 - 7.679e-4 * dt - 8.091e-8 * dt**2) * 1e3, 10000.0)
        return np.maximum(10220.0 / (0.969 + 5.768e-5 * np.maximum(T, self.Tm)), 6000.0)

    def rho(self, T, phi=None):
        T = np.asarray(T, dtype=float)
        if phi is None:
            return np.where(T < self.Tm, self.rho_solid(T), self.rho_liquid(T))
        phi = np.asarray(phi, dtype=float)
        rs = self.rho_solid(np.minimum(T, self.Tm))
        rl = self.rho_liquid(np.maximum(T, self.Tm))
        return 1.0 / ((1.0 - phi) / rs + phi / rl)

    def rho_el_liquid(self, T):
        T = np.asarray(T, dtype=float)
        if self.name == 'W':
            dt = np.maximum(T - self.Tm, 0.0)
            return (135.0 - 1.855e-3 * dt + 4.420e-6 * dt**2) * 1e-8
        return (0.93106 + 3.95726e-5 * np.maximum(T, self.Tm)) * 1e-6

    def k_solid(self, T):
        T = np.asarray(T, dtype=float)
        if self.name == 'W':
            return (149.441 - 45.466e-3 * T + 13.193e-6 * T**2
                    - 1.484e-9 * T**3 + 3.866e6 / np.maximum(T, 200.0)**2)
        return np.interp(T, self._mo_T_lut, self._mo_k_lut)

    def k_liquid(self, T):
        T = np.asarray(T, dtype=float)
        if self.name == 'W':
            dt_c = np.minimum(np.maximum(T - self.Tm, 0.0), 2775.0)
            return self.kl_scale * (66.6212 + 0.02086 * dt_c - 3.7585e-6 * dt_c**2)
        T_c = np.clip(T, self.Tm, 6500.0)
        return self.kl_scale * (L0_LORENZ * T_c / self.rho_el_liquid(T_c))

    def k(self, T, phi=None):
        T = np.asarray(T, dtype=float)
        if phi is None:
            return np.where(T < self.Tm, self.k_solid(T), self.k_liquid(T))
        phi = np.asarray(phi, dtype=float)
        return (1.0 - phi) * self.k_solid(np.minimum(T, self.Tm)) + phi * self.k_liquid(np.maximum(T, self.Tm))

    def vapor_pressure_and_dhv(self, T):
        T_arr = np.asarray(T, dtype=float)
        T_c = np.clip(T_arr, 1000.0, 11900.0)
        is_liq = T_c >= self.Tm
        dg = np.where(is_liq,
                      np.interp(T_c, self._vp_Tl, self._vp_dgl),
                      np.interp(T_c, self._vp_Ts, self._vp_dgs))
        dhv = np.where(is_liq,
                       np.interp(T_c, self._vp_Tl, self._vp_dhl),
                       np.interp(T_c, self._vp_Ts, self._vp_dhs))
        pv = np.where(T_arr < 1000.0, 0.0, self.pv_scale * self._p_ref * np.exp(-dg / (R_GAS * T_c)))
        return pv, dhv

    def evap_flux(self, T, f_ret=0.18):
        T_arr = np.asarray(T, dtype=float)
        pv, dhv = self.vapor_pressure_and_dhv(T_arr)
        m_dot = (1.0 - f_ret) * pv * np.sqrt(self.M / (2.0 * np.pi * R_GAS * np.maximum(T_arr, 300.0)))
        return m_dot, m_dot * dhv

    def scalar_surface_evap_and_deriv(self, T0, f_ret):
        if T0 <= 1100.0:
            return 0.0, 0.0, 0.0, 0.0
        Tc = 11900.0 if T0 > 11900.0 else T0
        if Tc >= self.Tm:
            x = Tc - self._vp_Tl0
            idx = int(x)
            if idx >= self._vp_Tl_n:
                dg, dhv = float(self._vp_dgl[-1]), float(self._vp_dhl[-1])
            else:
                frac = x - idx
                dg = float(self._vp_dgl[idx]) + frac * (float(self._vp_dgl[idx + 1]) - float(self._vp_dgl[idx]))
                dhv = float(self._vp_dhl[idx]) + frac * (float(self._vp_dhl[idx + 1]) - float(self._vp_dhl[idx]))
        else:
            x = Tc - self._vp_Ts0
            idx = int(x)
            if idx >= self._vp_Ts_n:
                dg, dhv = float(self._vp_dgs[-1]), float(self._vp_dhs[-1])
            else:
                frac = x - idx
                dg = float(self._vp_dgs[idx]) + frac * (float(self._vp_dgs[idx + 1]) - float(self._vp_dgs[idx]))
                dhv = float(self._vp_dhs[idx]) + frac * (float(self._vp_dhs[idx + 1]) - float(self._vp_dhs[idx]))
        pv = self.pv_scale * self._p_ref * math.exp(-dg / (R_GAS * Tc))
        m_dot = (1.0 - f_ret) * pv * self._evap_pref / math.sqrt(Tc)
        q_evap = m_dot * dhv
        dlnm_dT = (dhv * self.M) / (R_GAS * Tc * Tc) - 0.5 / Tc
        return m_dot, q_evap, m_dot * dlnm_dT, q_evap * dlnm_dT

    def scalar_emittance(self, T0):
        if self.name == 'W':
            if T0 < 2000.0:
                f = max(0.0, min(1.0, (T0 - 300.0) / 1700.0))
                return 0.04 + (0.3181 - 0.04) * f
            return 0.2627 + 2.770e-5 * (self.Tm if T0 > self.Tm else T0)
        if T0 < 1900.0:
            f = max(0.0, min(1.0, (T0 - 300.0) / 1600.0))
            return 0.05 + (0.2552 - 0.05) * f
        return 0.1210 + 7.061e-5 * (self.Tm if T0 > self.Tm else T0)

    def scalar_thermionic_and_deriv(self, T0, j_lim):
        if T0 <= 1000.0:
            return 0.0, 0.0, 0.0
        expo = -self._wf_over_k / T0
        j_rd = self.a_eff * T0 * T0 * math.exp(expo if expo > -200.0 else -200.0)
        v_eff = self.wf_ev + self._two_k_over_e * T0
        if j_lim is not None and j_rd >= j_lim:
            return j_lim, j_lim * v_eff, j_lim * self._two_k_over_e
        dj_dT = j_rd * (2.0 / T0 + self._wf_over_k / (T0 * T0))
        return j_rd, j_rd * v_eff, dj_dT * v_eff + j_rd * self._two_k_over_e

    def emittance(self, T):
        T = np.asarray(T, dtype=float)
        if self.name == 'W':
            eps_hi = 0.2627 + 2.770e-5 * np.minimum(T, self.Tm)
            eps_lo = 0.04 + (0.3181 - 0.04) * np.clip((T - 300.0) / 1700.0, 0.0, 1.0)
            return np.where(T < 2000.0, eps_lo, eps_hi)
        eps_hi = 0.1210 + 7.061e-5 * np.minimum(T, self.Tm)
        eps_lo = 0.05 + (0.2552 - 0.05) * np.clip((T - 300.0) / 1600.0, 0.0, 1.0)
        return np.where(T < 1900.0, eps_lo, eps_hi)

    def thermionic(self, T, j_lim=None):
        T = np.asarray(T, dtype=float)
        T_safe = np.maximum(T, 300.0)
        expo = -self.wf_ev * E_CHARGE / (K_BOLTZ * T_safe)
        j_rd = np.where(T < 800.0, 0.0, self.a_eff * T_safe**2 * np.exp(np.maximum(expo, -200.0)))
        j_esc = j_rd if j_lim is None else np.minimum(j_rd, j_lim)
        return j_esc, j_esc * (self.wf_ev + 2.0 * K_BOLTZ * T_safe / E_CHARGE)

    def sigma_liquid(self, T):
        T = np.asarray(T, dtype=float)
        dt = np.maximum(T - self.Tm, 0.0)
        if self.name == 'W':
            return np.maximum(2.48 - 0.31e-3 * dt, 0.1), -0.31e-3
        return np.maximum(2.29 - 0.26e-3 * dt, 0.1), -0.26e-3

    def mu_liquid(self, T):
        T_c = np.maximum(np.asarray(T, dtype=float), self.Tm)
        if self.name == 'W':
            return 0.16e-3 * np.exp(3.9713 * self.Tm / T_c)
        return 0.27e-3 * np.exp(73000.0 / (R_GAS * T_c))


# =============================================================================
# 1D CONSERVATIVE LAGRANGIAN-MASS-COORDINATE ENTHALPY PDE SOLVER
# =============================================================================
def make_stretched_grid(thickness, dz0=0.4e-6, nz=120):
    n_int = nz - 1
    if dz0 * n_int >= thickness:
        return np.linspace(0.0, thickness, nz)
    r = brentq(lambda r: dz0 * (r**n_int - 1.0) / (r - 1.0) - thickness, 1.0 + 1e-9, 2.0, xtol=1e-12)
    zeta = np.concatenate([[0.0], np.cumsum(dz0 * (r ** np.arange(n_int)))])
    zeta[-1] = thickness
    return zeta


class ThermalSolver1D:
    def __init__(self, material, thickness, nz=120, dz0=0.4e-6,
                 f_ret=0.18, evap_on=True, rad_on=True, thermionic_on=False,
                 j_lim=None, T_amb=300.0, back_bc='adiabatic', h_conv=0.0,
                 T_cool=373.15, dT_mush=0.05):
        self.mat = material
        self.thickness = float(thickness)
        self.nz = int(nz)
        self.f_ret = float(f_ret)
        self.evap_on = bool(evap_on)
        self.rad_on = bool(rad_on)
        self.thermionic_on = bool(thermionic_on)
        self.j_lim = j_lim
        self.T_amb = float(T_amb)
        self.back_bc = back_bc
        self.h_conv = float(h_conv)
        self.T_cool = float(T_cool)
        self.dT_mush = float(dT_mush)

        self.zeta = make_stretched_grid(self.thickness, dz0=dz0, nz=self.nz)
        self.mu = self.mat.rho0 * self.zeta
        self.dmu_face = np.diff(self.mu)
        self.dmu_cv = np.empty(self.nz, dtype=float)
        self.dmu_cv[0] = 0.5 * self.dmu_face[0]
        self.dmu_cv[1:-1] = 0.5 * (self.dmu_face[:-1] + self.dmu_face[1:])
        self.dmu_cv[-1] = 0.5 * self.dmu_face[-1]

    def _surface_terms(self, T0):
        T0_f = float(T0)
        m_dot = q_evap_lat = q_rad = j_esc = q_th = dm_dT = dq_dT = 0.0
        if self.evap_on and T0_f > 1100.0:
            m_dot, q_evap_lat, dm_dT, dq_dT = self.mat.scalar_surface_evap_and_deriv(T0_f, self.f_ret)
        if self.rad_on:
            eps0 = self.mat.scalar_emittance(T0_f)
            q_rad = eps0 * SIGMA_SB * (T0_f**4 - self.T_amb**4)
            dq_dT += 4.0 * eps0 * SIGMA_SB * T0_f**3
        if self.thermionic_on and T0_f > 1000.0:
            j_esc, q_th, dqt0 = self.mat.scalar_thermionic_and_deriv(T0_f, self.j_lim)
            dq_dT += dqt0
        q_loss = q_evap_lat + q_rad + q_th
        return m_dot, q_evap_lat, q_rad, j_esc, q_th, q_loss, dm_dT, dq_dT

    def _back_flux(self, TN):
        TN_f = float(TN)
        if self.back_bc == 'adiabatic':
            return 0.0, 0.0
        if self.back_bc == 'convective':
            return self.h_conv * (TN_f - self.T_cool), self.h_conv
        if self.back_bc == 'radiative':
            eps = self.mat.scalar_emittance(TN_f)
            return eps * SIGMA_SB * (TN_f**4 - self.T_amb**4), 4.0 * eps * SIGMA_SB * TN_f**3
        if self.back_bc == 'dirichlet':
            h_big = 1.0e11
            return h_big * (TN_f - self.T_cool), h_big
        raise ValueError(self.back_bc)

    def _eval_residual(self, h, h_old, inv_dt, q_abs):
        T, phi, dTdh, kappa = self.mat.eval_thermal_state(h, dT_mush=self.dT_mush)
        kL, kR = kappa[:-1], kappa[1:]
        G = (2.0 * kL * kR / (kL + kR)) / self.dmu_face
        q_face = G * (T[:-1] - T[1:])
        m_dot, q_evap_lat, q_rad, j_esc, q_th, q_loss, dm_dT, dq_dT = self._surface_terms(T[0])
        q_back, dq_back_dT = self._back_flux(T[-1])

        R = self.dmu_cv * inv_dt * (h - h_old)
        R[:-1] += q_face
        R[1:] -= q_face
        R[0] -= (q_abs - q_loss)
        R[-1] += q_back
        if m_dot > 0.0:
            R[:-1] -= m_dot * (h[1:] - h[:-1])
        scale = np.maximum(abs(q_abs) + abs(q_loss) + 1.0,
                           self.dmu_cv * inv_dt * np.maximum(np.abs(h), 1e4))
        return (R, float(np.max(np.abs(R) / scale)), T, phi, dTdh, G,
                m_dot, q_evap_lat, q_rad, j_esc, q_th, q_back, dm_dT, dq_dT, dq_back_dT)

    def step(self, h_old, dt, q_abs, max_iter=35, rtol=1e-7, _depth=0):
        nz = self.nz
        dmu_cv = self.dmu_cv
        inv_dt = 1.0 / dt
        h = h_old.copy()
        ab = np.zeros((3, nz), dtype=float)
        rhs2 = np.empty((nz, 2), dtype=float)
        converged = False

        for it in range(max_iter):
            (R, err, T, phi, dTdh, G, m_dot, q_evap_lat, q_rad, j_esc, q_th,
             q_back, dm_dT, dq_dT, dq_back_dT) = self._eval_residual(h, h_old, inv_dt, q_abs)
            if err < rtol and it > 0:
                converged = True
                break
            ab.fill(0.0)
            ab[1, :] = dmu_cv * inv_dt
            GdT_L = G * dTdh[:-1]
            GdT_R = G * dTdh[1:]
            ab[1, :-1] += GdT_L
            ab[1, 1:] += GdT_R
            ab[0, 1:] = -GdT_R
            ab[2, :-1] = -GdT_L
            ab[1, 0] += dq_dT * dTdh[0]
            ab[1, -1] += dq_back_dT * dTdh[-1]
            if m_dot > 0.0:
                ab[1, :-1] += m_dot
                ab[0, 1:] -= m_dot
            if dm_dT > 0.0:
                dm_dh0 = dm_dT * dTdh[0]
                ab[1, 0] -= dm_dh0 * (h[1] - h[0])
                rhs2[:, 0] = -R
                rhs2[0, 1] = 0.0
                rhs2[-1, 1] = 0.0
                rhs2[1:-1, 1] = -dm_dh0 * (h[2:] - h[1:-1])
                sol = solve_banded((1, 1), ab, rhs2,
                                   overwrite_ab=True, overwrite_b=True, check_finite=False)
                y, z = sol[:, 0], sol[:, 1]
                dh = y - (y[0] / (1.0 + z[0])) * z
            else:
                dh = solve_banded((1, 1), ab, -R, overwrite_ab=True, overwrite_b=True, check_finite=False)
            dT0_est = abs(dh[0] * max(dTdh[0], 1.0 / self.mat.cp_l_const))
            alpha = 1.0 if dT0_est <= 250.0 else 250.0 / dT0_est
            if it >= 10:
                alpha *= 0.5
            h = np.maximum(h + alpha * dh, -5e4)

        if (not converged) and _depth < 6:
            h_mid, d1 = self.step(h_old, 0.5 * dt, q_abs, max_iter=max_iter, rtol=rtol, _depth=_depth + 1)
            h_new, d2 = self.step(h_mid, 0.5 * dt, q_abs, max_iter=max_iter, rtol=rtol, _depth=_depth + 1)
            for key in ('m_dot', 'q_evap_lat', 'q_evap_adv', 'q_rad', 'q_th', 'j_esc', 'q_back'):
                d2[key] = 0.5 * (d1[key] + d2[key])
            d2['res'] = max(d1['res'], d2['res'])
            return h_new, d2

        if not converged:
            (_, err, T, phi, _, _, m_dot, q_evap_lat, q_rad, j_esc, q_th,
             q_back, _, _, _) = self._eval_residual(h, h_old, inv_dt, q_abs)

        if phi is None:
            h_melt = 0.0
            T_melt_avg = float(T[0])
        else:
            m_pos = phi > 0.0
            if np.any(m_pos):
                w_m = phi[m_pos] * dmu_cv[m_pos]
                T_m = T[m_pos]
                rho_l_m = self.mat.fast_rho_liquid(T_m)
                h_melt = float(np.sum(w_m / rho_l_m))
                m_molten = float(np.sum(w_m))
                T_melt_avg = float(np.sum(w_m * T_m) / m_molten) if m_molten > 1e-12 else float(T[0])
            else:
                h_melt = 0.0
                T_melt_avg = float(T[0])
        return h, {
            'T_s': float(T[0]), 'T_back': float(T[-1]), 'h_melt': h_melt, 'T_melt_avg': T_melt_avg,
            'm_dot': float(m_dot), 'q_evap_lat': float(q_evap_lat), 'q_evap_adv': float(m_dot * (h[0] - h[-1])),
            'q_rad': float(q_rad), 'q_th': float(q_th), 'j_esc': float(j_esc), 'q_back': float(q_back), 'res': err
        }

    def steady_state_initial(self, q_inter, tol=1e-6):
        q_net = q_inter
        T_prof = np.full(self.nz, self.T_cool, dtype=float)
        for _ in range(30):
            T_prof[-1] = self.T_cool + (q_net / self.h_conv if self.back_bc == 'convective' else 0.0)
            for i in range(self.nz - 2, -1, -1):
                Tm_est = T_prof[i + 1]
                for _sub in range(3):
                    dT = q_net * self.dmu_face[i] / (float(self.mat.rho(Tm_est)) * float(self.mat.k(Tm_est)))
                    Tm_est = T_prof[i + 1] + 0.5 * dT
                T_prof[i] = T_prof[i + 1] + dT
            q_loss = self._surface_terms(T_prof[0])[5]
            q_net_new = q_inter - q_loss
            if abs(q_net_new - q_net) < tol * max(abs(q_inter), 1.0):
                break
            q_net = 0.5 * (q_net + q_net_new)
        return self.mat.h_of_T(T_prof)

    def run_pulse(self, h_init, t_grid, q_func):
        h = h_init.copy()
        n_steps = len(t_grid) - 1
        T_s = np.empty(n_steps + 1)
        h_melt = np.empty(n_steps + 1)
        T_melt_avg = np.empty(n_steps + 1)
        T0, phi0, _ = self.mat.T_and_phi_of_h(h, dT_mush=self.dT_mush)
        T_s[0] = T0[0]
        h_melt[0] = float(np.sum(phi0 * self.dmu_cv / self.mat.rho_liquid(np.maximum(T0, self.mat.Tm))))
        T_melt_avg[0] = T0[0]

        U_init = float(np.sum(self.dmu_cv * h))
        E_in = E_ev_lat = E_ev_adv = E_rad = E_th = E_back = m_evap = 0.0
        for k in range(n_steps):
            dt = float(t_grid[k + 1] - t_grid[k])
            q_abs = float(q_func(0.5 * (t_grid[k] + t_grid[k + 1])))
            h, d = self.step(h, dt, q_abs)
            T_s[k + 1] = d['T_s']
            h_melt[k + 1] = d['h_melt']
            T_melt_avg[k + 1] = d['T_melt_avg']
            E_in += q_abs * dt
            E_ev_lat += d['q_evap_lat'] * dt
            E_ev_adv += d['q_evap_adv'] * dt
            E_rad += d['q_rad'] * dt
            E_th += d['q_th'] * dt
            E_back += d['q_back'] * dt
            m_evap += d['m_dot'] * dt

        dU = float(np.sum(self.dmu_cv * h)) - U_init
        E_out = dU + E_ev_lat + E_ev_adv + E_rad + E_th + E_back
        rel_eb_err = abs(E_in - E_out) / max(abs(E_in), 1.0)
        h_th = 1.0e-7
        dt_arr = np.diff(t_grid)
        h0_s, h1_s = h_melt[:-1], h_melt[1:]
        m_both = (h0_s > h_th) & (h1_s > h_th)
        m_fall = (h0_s > h_th) & (h1_s <= h_th)
        m_rise = (h0_s <= h_th) & (h1_s > h_th)
        tau_lt = float(
            np.sum(dt_arr[m_both])
            + np.sum(dt_arr[m_fall] * (h0_s[m_fall] - h_th) / (h0_s[m_fall] - h1_s[m_fall]))
            + np.sum(dt_arr[m_rise] * (h1_s[m_rise] - h_th) / (h1_s[m_rise] - h0_s[m_rise]))
        )
        return h, {
            't': t_grid, 'T_s': T_s, 'h_melt': h_melt, 'T_melt_avg': T_melt_avg,
            'T_max': float(np.max(T_s)), 'h_max': float(np.max(h_melt)),
            'tau_lt': tau_lt, 'm_evap': float(m_evap)
        }, {'E_in': E_in, 'rel_err': rel_eb_err}


# =============================================================================
# WAVEFORMS, SHALLOW-WATER MELT MOTION & FUNADA-JOSEPH K-H STABILITY
# =============================================================================
def fundamenski_eich_shape(t, tau):
    if t <= 1e-12:
        return 0.0
    u = tau / t
    if u > 20.0:
        return 0.0
    return (1.0 + u**2) * (u**2) * np.exp(-u**2) / (0.75 * np.sqrt(np.pi) * tau)


def zhang_cpf_waveform():
    t_pts = np.array([
        0., 5., 10., 15., 20., 25., 30., 35., 40., 45., 50., 60., 70., 80.,
        90., 100., 110., 120., 130., 140., 150.
    ]) * 1e-6
    f_raw = np.array([
        0., 2700., 5100., 7300., 9200., 10500., 11400., 11900., 12100., 12050.,
        11800., 10800., 9400., 7600., 5800., 4200., 2700., 1600., 800., 300., 0.
    ], dtype=float)
    f_norm = f_raw / np.trapezoid(f_raw, t_pts)
    return lambda t: float(np.interp(t, t_pts, f_norm, left=0.0, right=0.0))


def make_single_pulse_grid(tau_p, shape='square'):
    if shape == 'square':
        return np.concatenate([
            np.linspace(0.0, tau_p, 81),
            np.linspace(tau_p, 5.0 * tau_p, 51)[1:],
            np.geomspace(5.0 * tau_p, 25.0 * tau_p, 26)[1:]
        ])
    return np.concatenate([
        np.linspace(0.0, 2.5 * tau_p, 101),
        np.linspace(2.5 * tau_p, 10.0 * tau_p, 46)[1:],
        np.geomspace(10.0 * tau_p, 40.0 * tau_p, 26)[1:]
    ])


def integrate_shallow_water(mat, hist, mode='temhd', B=5.0, j_lim=15.0e6,
                            F_const=1.0e5, L_char=12.0e-3, c_recoil=1.0):
    t, h_arr, Ts_arr, Tav_arr = hist['t'], hist['h_melt'], hist['T_s'], hist['T_melt_avg']
    u = u_max = flux_int = 0.0
    for k in range(len(t) - 1):
        dt = float(t[k + 1] - t[k])
        hm = 0.5 * (h_arr[k] + h_arr[k + 1])
        if hm < 1.0e-7:
            u = 0.0
            continue
        Ts = 0.5 * (Ts_arr[k] + Ts_arr[k + 1])
        Tav = max(0.5 * (Tav_arr[k] + Tav_arr[k + 1]), mat.Tm)
        rho_l = float(mat.rho_liquid(Tav))
        mu_l = float(mat.mu_liquid(Tav))
        if mode == 'temhd':
            F = float(mat.thermionic(Ts, j_lim=j_lim)[0]) * B
        elif mode == 'pressure':
            F = F_const
        elif mode == 'recoil':
            F = c_recoil * 0.54 * float(mat.vapor_pressure_and_dhv(Ts)[0]) / L_char
        else:
            raise ValueError(mode)
        gamma = 3.0 * mu_l / (rho_l * hm * hm)
        a = F / rho_l
        u_term = a / gamma
        gdt = gamma * dt
        if gdt > 50.0:
            u_new = u_avg = u_term
        elif gdt < 1e-6:
            u_new = u + (a - gamma * u) * dt
            u_avg = 0.5 * (u + u_new)
        else:
            ex = np.exp(-gdt)
            u_new = u * ex + u_term * (1.0 - ex)
            u_avg = u_term + (u - u_term) * (1.0 - ex) / gdt
        u = u_new
        if u > u_max:
            u_max = u
        flux_int += rho_l * hm * u_avg * dt
    return flux_int / L_char, u_max


def funada_joseph_kh(mat, h_m, T_m_avg, dV_vals,
                     rho_p=1.67e-7, mu_p=1.0e-5, h_p=1.0e-2, g=9.81):
    rho_m = float(mat.rho_liquid(T_m_avg))
    mu_m = float(mat.mu_liquid(T_m_avg))
    gamma = float(mat.sigma_liquid(T_m_avg)[0])
    k_grid = np.geomspace(2.0 * np.pi / 5.0e-2, 2.0 * np.pi / 5.0e-6, 4000)
    coth_m = 1.0 / np.tanh(np.minimum(k_grid * h_m, 50.0))
    coth_p = 1.0 / np.tanh(np.minimum(k_grid * h_p, 50.0))
    rmp, rpp = rho_m * coth_m, rho_p * coth_p
    mmp, mpp = mu_m * coth_m, mu_p * coth_p
    denom_v = rmp * mpp**2 + rpp * mmp**2
    dV_crit = np.sqrt((mmp + mpp)**2 * (g * (rho_m - rho_p) / k_grid + gamma * k_grid) / denom_v)
    i_min = int(np.argmin(dV_crit))
    out = {}
    for dV in dV_vals:
        rad = ((k_grid**2) * denom_v / ((mmp + mpp)**2 * (rmp + rpp)) * (dV**2)
               - (k_grid * g * (rho_m - rho_p) + (k_grid**3) * gamma) / (rmp + rpp))
        if np.max(rad) <= 0.0:
            out[dV] = (0.0, np.inf)
        else:
            sig = np.sqrt(np.maximum(rad, 0.0))
            im = int(np.argmax(sig))
            out[dV] = (float(sig[im]), float(2.0 * np.pi / k_grid[im]))
    return float(dV_crit[i_min]), float(2.0 * np.pi / k_grid[i_min]), out


# =============================================================================
# CONSTANT-PROPERTY MATERIAL FOR ANALYTICAL NEUMANN STEFAN BENCHMARK
# =============================================================================
class ConstMaterial:
    def __init__(self, Tm, dh_f, rho, cp_s, cp_l, k_s, k_l):
        self.Tm, self.dh_f, self.rho0 = Tm, dh_f, rho
        self.cp_s, self.cp_l_const, self.k_s, self.k_l = cp_s, cp_l, k_s, k_l
        self.hs_tm = cp_s * (Tm - T_REF)
        self.hl_tm = self.hs_tm + dh_f

    def h_of_T(self, T):
        T = np.asarray(T, dtype=float)
        return np.where(T < self.Tm, self.cp_s * (T - T_REF), self.hl_tm + self.cp_l_const * (T - self.Tm))

    def T_and_phi_of_h(self, h, dT_mush=0.0):
        h = np.atleast_1d(np.asarray(h, dtype=float))
        T, phi, dTdh = np.empty_like(h), np.empty_like(h), np.empty_like(h)
        ms, ml = h < self.hs_tm, h > self.hl_tm
        mm = (~ms) & (~ml)
        T[ms], phi[ms], dTdh[ms] = T_REF + h[ms] / self.cp_s, 0.0, 1.0 / self.cp_s
        f = (h[mm] - self.hs_tm) / self.dh_f
        T[mm], phi[mm], dTdh[mm] = self.Tm + dT_mush * f, f, dT_mush / self.dh_f
        T[ml], phi[ml], dTdh[ml] = self.Tm + dT_mush + (h[ml] - self.hl_tm) / self.cp_l_const, 1.0, 1.0 / self.cp_l_const
        return T, phi, dTdh

    def rho(self, T, phi=None): return np.full_like(np.asarray(T, dtype=float), self.rho0)
    def rho_liquid(self, T): return np.full_like(np.asarray(T, dtype=float), self.rho0)
    def fast_rho_liquid(self, T_sub): return np.full_like(T_sub, self.rho0)
    def k(self, T, phi=None):
        T = np.asarray(T, dtype=float)
        return np.where(T < self.Tm, self.k_s, self.k_l) if phi is None else (1.0 - phi) * self.k_s + phi * self.k_l
    def eval_thermal_state(self, h, dT_mush=0.0):
        T, phi, dTdh = self.T_and_phi_of_h(h, dT_mush=dT_mush)
        kappa = self.rho0 * ((1.0 - phi) * self.k_s + phi * self.k_l)
        return T, phi, dTdh, kappa
    def emittance(self, T): return np.zeros_like(np.asarray(T, dtype=float))
    def scalar_emittance(self, T0): return 0.0


# =============================================================================
# MAIN VERIFICATION PIPELINE
# =============================================================================
def fmt_r(x):
    if np.isnan(x): return "    n/a"
    if np.isinf(x): return "    inf"
    if x >= 1e4: return f"{x:8.1e}"
    if x >= 100: return f"{x:8.1f}"
    return f"{x:8.2f}"


def main():
    t_start = time.time()
    W = Material('W')
    Mo = Material('Mo')
    W_wil = Material('W', w_wilthan_pv=True)
    RHO_RATIO = W.rho0 / Mo.rho0

    # -------------------------------------------------------------------------
    # SECTION 1: THERMOPHYSICAL SELF-CONSISTENCY & VAPOR PRESSURE CONTRAST
    # -------------------------------------------------------------------------
    print("=" * 88)
    print("1. THERMOPHYSICAL PROPERTY CONSISTENCY & VAPOR PRESSURE CONTRAST (W vs Mo)")
    print("=" * 88)
    for m in (W, Mo):
        T_test = np.array([300., 1000., 2000., m.Tm - 1., m.Tm + 1., 4500., 5500.])
        T_back = m.T_and_phi_of_h(m.h_of_T(T_test), dT_mush=0.0)[0]
        err_T = float(np.max(np.abs(T_back - T_test)))
        T_cc = np.linspace(m.Tm + 100., 5000., 20)
        pv_p = m.vapor_pressure_and_dhv(T_cc + 1.0)[0]
        pv_m = m.vapor_pressure_and_dhv(T_cc - 1.0)[0]
        dhv = m.vapor_pressure_and_dhv(T_cc)[1]
        cc_err = float(np.max(np.abs((np.log(pv_p) - np.log(pv_m)) / 2.0 - (dhv * m.M) / (R_GAS * T_cc**2))
                              / ((dhv * m.M) / (R_GAS * T_cc**2))))
        assert err_T < 2e-3, f"H<->T error {err_T}"
        assert cc_err < 5e-4, f"Clausius-Clapeyron error {cc_err}"
        print(f"  {m.name:>2}: Tm={m.Tm:.0f} K, dh_f={m.dh_f/1e3:.2f} kJ/kg, rho_l(Tm)={m.rho_liquid(m.Tm):.1f} kg/m^3, "
              f"k_s/k_l(Tm)={m.k_solid(m.Tm):.2f}/{m.k_liquid(m.Tm):.2f} W/mK, mu(Tm)={m.mu_liquid(m.Tm)*1e3:.2f} mPa.s, "
              f"H<->T={err_T:.1e} K, CC_err={cc_err:.1e}")

    Tb_mo = brentq(lambda T: Mo.vapor_pressure_and_dhv(T)[0] - P_ATM, 4500., 5500.)
    Tb_w = brentq(lambda T: W.vapor_pressure_and_dhv(T)[0] - P_ATM, 5500., 6600.)
    Tb_ww = brentq(lambda T: W_wil.vapor_pressure_and_dhv(T)[0] - P_ATM, 5500., 6600.)
    assert abs(Tb_mo - 4983.4) < 1.0
    print(f"  Normal boiling points (1 atm): Mo={Tb_mo:.1f} K (Desai 1987: 4983 K), "
          f"W(JANAF)={Tb_w:.1f} K, W(Wilthan-cp)={Tb_ww:.1f} K")
    print(f"  {'T[K]':>6} {'Pv_Mo[Pa]':>11} {'Pv_W[Pa]':>11} {'Pv_Mo/Pv_W':>11} {'mdot_Mo/W':>10} {'dhv_Mo/W':>9}")
    for T in (2900., 3000., 3700., 4000., 4500., 5000., 6000.):
        pm, dhm = Mo.vapor_pressure_and_dhv(T)
        pw, dhw = W.vapor_pressure_and_dhv(T)
        mm, _ = Mo.evap_flux(T)
        mw, _ = W.evap_flux(T)
        print(f"  {T:6.0f} {pm:11.3e} {pw:11.3e} {pm/pw:11.1f} {mm/mw:10.1f} {dhm/dhw:9.3f}")

    # -------------------------------------------------------------------------
    # SECTION 2: FOUR INDEPENDENT PUBLISHED BENCHMARKS
    # -------------------------------------------------------------------------
    print("\n" + "=" * 88)
    print("2. FOUR INDEPENDENT VALIDATION BENCHMARKS")
    print("=" * 88)

    # 2a) Analytical two-region Neumann Stefan problem
    Tm_c, T0_c, Tw_c = 3695.0, 1000.0, 5000.0
    rho_c, cp_s_c, cp_l_c, k_s_c, k_l_c, L_c = 18000.0, 180.0, 279.0, 100.0, 70.0, 284486.0
    a_s, a_l = k_s_c / (rho_c * cp_s_c), k_l_c / (rho_c * cp_l_c)
    nu = np.sqrt(a_l / a_s)
    Ste_l, Ste_s = cp_l_c * (Tw_c - Tm_c) / L_c, cp_s_c * (Tm_c - T0_c) / L_c
    lam = brentq(lambda x: Ste_l / (np.exp(x**2) * erf(x)) - Ste_s / (nu * np.exp((nu*x)**2) * erfc(nu*x)) - x*np.sqrt(np.pi), 1e-4, 5.0)
    t_end = 1.0e-3
    s_ex = 2.0 * lam * np.sqrt(a_l * t_end)
    C_q = k_l_c * (Tw_c - Tm_c) / (np.sqrt(np.pi * a_l) * erf(lam))
    cm = ConstMaterial(Tm_c, L_c, rho_c, cp_s_c, cp_l_c, k_s_c, k_l_c)
    sv = ThermalSolver1D(cm, thickness=3.0e-3, nz=140, dz0=0.4e-6, evap_on=False, rad_on=False)
    h = cm.h_of_T(np.full(sv.nz, T0_c))
    U0, E_in = float(np.sum(sv.dmu_cv * h)), 0.0
    t_g = t_end * (np.linspace(0.0, 1.0, 401)**2)
    for k in range(400):
        dt = t_g[k + 1] - t_g[k]
        q_avg = 2.0 * C_q / (np.sqrt(t_g[k + 1]) + np.sqrt(t_g[k]))
        h, diag = sv.step(h, dt, q_avg)
        E_in += q_avg * dt
    eb_s = abs((float(np.sum(sv.dmu_cv * h)) - U0) - E_in) / E_in
    s_err = abs(diag['h_melt'] - s_ex) / s_ex
    T_err = abs(diag['T_s'] - Tw_c) / (Tw_c - T0_c)
    assert s_err < 3e-3 and T_err < 1e-3 and eb_s < 1e-13
    print(f"  [2a] Neumann Stefan (analytical s={s_ex*1e6:.3f} um, Tw=5000 K): "
          f"s_num={diag['h_melt']*1e6:.3f} um (err={s_err*100:.3f}%), Ts={diag['T_s']:.2f} K (err={T_err*100:.3f}%), EB={eb_s:.1e}")

    # 2b) L. Zhang et al. (Nucl. Fusion 63, 076010, 2023) Tables 3-4
    f_cpf = zhang_cpf_waveform()
    t_z = np.concatenate([np.linspace(0.0, 150e-6, 121), np.linspace(150e-6, 400e-6, 41)[1:]])
    z_ref = {('W', 20): (1369., 0.), ('W', 50): (3100., 0.), ('W', 80): (4512., 10.),
             ('Mo', 20): (1396., 0.), ('Mo', 50): (3003., 2.), ('Mo', 80): (4279., 23.)}
    print("  [2b] Zhang et al. (2023) 100 us CPF on 2 mm W & Mo (Part A: no-evap vs Table 4):")
    for name, mat in (('W', W), ('Mo', Mo)):
        sz = ThermalSolver1D(mat, thickness=2.0e-3, nz=110, dz0=0.35e-6, evap_on=False, rad_on=False)
        h0 = mat.h_of_T(np.full(sz.nz, 298.0))
        pts = []
        for eps_c in (20, 50, 80):
            _, hst, eb = sz.run_pulse(h0, t_z, lambda t, e=eps_c*1e4: e * f_cpf(t))
            tr, dr = z_ref[(name, eps_c)]
            rel = abs(hst['T_max'] - tr) / tr
            assert rel < 0.065 and eb['rel_err'] < 1e-12
            pts.append(f"{eps_c}J/cm2: {hst['T_max']:.0f}K({tr:.0f}K,{100*(hst['T_max']-tr)/tr:+.1f}%), Dm={hst['h_max']*1e6:.1f}({dr:.0f})um")
        eps_m = brentq(lambda ec: sz.run_pulse(h0, t_z[:125], lambda t, e=ec*1e4: e*f_cpf(t))[1]['T_max'] - mat.Tm, 35., 75., xtol=0.1)
        ref_m = 61.0 if name == 'W' else 46.0
        assert abs(eps_m - ref_m) / ref_m < 0.035
        print(f"       {name:>2}: " + " | ".join(pts) + f" | melt onset={eps_m:.2f} ({ref_m:.0f}) J/cm2")

    z_ev = {}
    for eps_c in (50, 80):
        for name, mat in (('W', W), ('Mo', Mo)):
            sz = ThermalSolver1D(mat, thickness=2.0e-3, nz=110, dz0=0.35e-6, f_ret=0.18, evap_on=True, rad_on=True)
            _, hst, eb = sz.run_pulse(mat.h_of_T(np.full(sz.nz, 298.0)), t_z, lambda t, e=eps_c*1e4: e * f_cpf(t))
            assert eb['rel_err'] < 1e-8
            z_ev[(name, eps_c)] = hst
    r_z50 = z_ev[('Mo', 50)]['m_evap'] / z_ev[('W', 50)]['m_evap']
    r_z80 = z_ev[('Mo', 80)]['m_evap'] / z_ev[('W', 80)]['m_evap']
    print(f"       With evap (f_ret=0.18): 50 J/cm2 -> R_evap={r_z50:.1f}x; "
          f"80 J/cm2 -> Mo={z_ev[('Mo',80)]['m_evap']*1e3:.3f} g/m2 ({z_ev[('Mo',80)]['h_max']*1e6:.1f} um), "
          f"W={z_ev[('W',80)]['m_evap']*1e3:.4f} g/m2 ({z_ev[('W',80)]['h_max']*1e6:.1f} um), R_evap={r_z80:.1f}x")

    # 2c) Sinclair et al. (Sci. Rep. 7, 12273, 2017) 1 ms flat-top on 0.5 mm Mo & W foil
    ss_mo = ThermalSolver1D(Mo, thickness=0.5e-3, nz=110, dz0=0.4e-6, f_ret=0.18, back_bc='radiative')
    ss_w = ThermalSolver1D(W, thickness=0.5e-3, nz=110, dz0=0.4e-6, f_ret=0.18, back_bc='radiative')
    t_s = np.linspace(0.0, 1.0e-3, 101)
    q_m_300 = brentq(lambda qm: ss_mo.run_pulse(Mo.h_of_T(np.full(ss_mo.nz, 300.0)), t_s, lambda t, q=qm*1e9: q)[1]['T_max'] - Mo.Tm, 0.8, 1.5, xtol=1e-3)
    q_m_700 = brentq(lambda qm: ss_mo.run_pulse(Mo.h_of_T(np.full(ss_mo.nz, 700.0)), t_s, lambda t, q=qm*1e9: q)[1]['T_max'] - Mo.Tm, 0.7, 1.4, xtol=1e-3)
    q_w_300 = brentq(lambda qm: ss_w.run_pulse(W.h_of_T(np.full(ss_w.nz, 300.0)), t_s, lambda t, q=qm*1e9: q)[1]['T_max'] - W.Tm, 1.2, 2.0, xtol=1e-3)
    q_w_700 = brentq(lambda qm: ss_w.run_pulse(W.h_of_T(np.full(ss_w.nz, 700.0)), t_s, lambda t, q=qm*1e9: q)[1]['T_max'] - W.Tm, 1.0, 1.8, xtol=1e-3)
    assert 1.25 < q_m_300 < 1.32 and 1.05 < q_m_700 < 1.15
    print(f"  [2c] Sinclair et al. (2017) 1 ms flat-top on 0.5 mm foil: "
          f"Mo melt onset = {q_m_300:.3f} MJ/m2 (F={q_m_300/np.sqrt(1e-3):.2f}, T0=300 K; Sinclair ~1.2), "
          f"{q_m_700:.3f} MJ/m2 (F={q_m_700/np.sqrt(1e-3):.2f}, T0=700 K; 100-shot ~1.0); "
          f"W = {q_w_300:.3f} (300 K), {q_w_700:.3f} MJ/m2 (700 K)")

    # 2d) Paschalidis et al. (arXiv:2406.10435, 2024) Table I — ITER 7 mm W monoblock
    ne, Te, R_geo, a0, tau_e = 0.89, 4.7, 6.2, np.deg2rad(4.2), 200e-6
    tab1 = [('Nom', 1., 3732, 8, 508), ('Nom', 10., 1944, 0, 541),
            ('Wor', 5., 5714, 65, 560), ('Wor', 10., 4563, 33, 565),
            ('Wor', 15., 4043, 13, 572), ('Wor', 20., 3871, 6, 575)]
    print("  [2d] Paschalidis et al. (2024) Table I — 7 mm W monoblock (1D vs 2D MEMENTO):")
    for lbl, f_elm, ts_r, h_r, tp_r in tab1:
        dE = 100.0 * (30.0 / f_elm) / 350.0
        if lbl == 'Nom':
            ep_perp = 0.28 * (ne**0.75) * (Te**0.98) * (dE**0.52) * R_geo * 1e6 * np.sin(a0)
        else:
            ep_perp = 0.42 * (ne**0.90) * (Te**1.08) * (dE**0.68) * (R_geo**1.4) * 1e6 * np.sin(a0)
        sp = ThermalSolver1D(W, thickness=7.0e-3, nz=100, dz0=0.45e-6, f_ret=0.18,
                             evap_on=True, rad_on=True, thermionic_on=True, j_lim=15e6,
                             back_bc='dirichlet', T_cool=float(tp_r))
        h_st = sp.steady_state_initial(6.0e6 + f_elm * ep_perp)
        T_per = 1.0 / f_elm
        tg = np.concatenate([np.linspace(0.0, 2.0e-3, 81),
                             np.geomspace(2.0e-3, min(T_per, 20e-3), 16)[1:],
                             np.geomspace(20e-3, T_per, 16)[1:] if T_per > 20e-3 else np.array([])])
        for _ in range(4):
            h_st, hst, eb = sp.run_pulse(h_st, tg, lambda t, ep=ep_perp: 6.0e6 + ep * fundamenski_eich_shape(t, tau_e))
        rel_ts = (hst['T_max'] - ts_r) / ts_r
        assert abs(rel_ts) < 0.085 and eb['rel_err'] < 1e-8
        print(f"       {lbl} {f_elm:2.0f} Hz (ep={ep_perp/1e6:.3f} MJ/m2): "
              f"Ts={hst['T_max']:4.0f} K (ref {ts_r:4d} K, {rel_ts*100:+5.1f}%), h={hst['h_max']*1e6:5.1f} um (ref {h_r:2d} um)")

    # -------------------------------------------------------------------------
    # SECTION 3: STRONG-EVAPORATION GRID & TIMESTEP CONVERGENCE
    # -------------------------------------------------------------------------
    print("\n" + "=" * 88)
    print("3. STRONG-EVAPORATION GRID & TIMESTEP CONVERGENCE (square 0.5 ms, T0=1000 K)")
    print("=" * 88)
    for F_hf in (80.0, 180.0, 2000.0):
        qw = (F_hf * 1e6 * np.sqrt(0.5e-3)) / 0.5e-3
        q_f = lambda t, q=qw: q if t <= 0.5e-3 else 0.0
        r_vals = []
        grids = (((90, 0.5e-6, 50, 30, 15), (140, 0.35e-6, 100, 60, 30), (200, 0.25e-6, 150, 90, 45))
                 if F_hf < 500.0 else
                 ((115, 0.4e-6, 80, 50, 25), (160, 0.3e-6, 160, 50, 25), (220, 0.2e-6, 240, 50, 25)))
        for nz, dz0, n1, n2, n3 in grids:
            tg = np.concatenate([np.linspace(0., 0.5e-3, n1 + 1),
                                 np.linspace(0.5e-3, 2.5e-3, n2 + 1)[1:],
                                 np.geomspace(2.5e-3, 12.5e-3, n3 + 1)[1:]])
            out = {}
            max_eb = 0.0
            for nm, mt in (('Mo', Mo), ('W', W)):
                sc = ThermalSolver1D(mt, thickness=5.0e-3, nz=nz, dz0=dz0, f_ret=0.18)
                _, hs, eb = sc.run_pulse(mt.h_of_T(np.full(sc.nz, 1000.0)), tg, q_f)
                assert eb['rel_err'] < 1e-8, f"F={F_hf} {nm} nz={nz} eb={eb['rel_err']}"
                max_eb = max(max_eb, eb['rel_err'])
                out[nm] = hs
            r_ev = out['Mo']['m_evap'] / out['W']['m_evap']
            rz_ev = r_ev * RHO_RATIO
            r_vals.append(r_ev)
            print(f"  F={F_hf:4.0f} (nz={nz:3d}, nt={len(tg)-1:3d}): "
                  f"Mo={out['Mo']['m_evap']*1e3:8.3f}, W={out['W']['m_evap']*1e3:8.3f} g/m2 -> "
                  f"R_evap={r_ev:.4f}, Rz_evap={rz_ev:.4f} (EB={max_eb:.1e})")
        assert abs(r_vals[-1] - r_vals[-2]) / r_vals[-1] < 0.006

    # -------------------------------------------------------------------------
    # SECTION 4: NONLINEAR MELTING THRESHOLDS F_m(T0) (SQUARE & EICH)
    # -------------------------------------------------------------------------
    print("\n" + "=" * 88)
    print("4. NONLINEAR MELTING THRESHOLDS F_m = eps_abs / sqrt(tau_p) [MJ m^-2 s^-1/2]")
    print("=" * 88)
    print(f"  {'Shape':>6} {'tau[ms]':>7} {'T0[K]':>6} {'Fm_Mo':>7} {'Fm_W':>7} {'Fm_Mo/Fm_W':>11} {'eps_m_Mo':>9} {'eps_m_W':>9}")
    fm_ratios = {}
    for shape in ('square', 'eich'):
        for tau_p in (0.1e-3, 0.5e-3, 1.0e-3):
            t_list = (300., 600., 1000., 1500.) if abs(tau_p - 0.5e-3) < 1e-9 else (300., 1000.)
            tg = np.linspace(0.0, tau_p if shape == 'square' else 2.2 * tau_p, 81)
            for T0 in t_list:
                fm = {}
                for nm, mt in (('Mo', Mo), ('W', W)):
                    sm = ThermalSolver1D(mt, thickness=4.0e-3, nz=100, dz0=0.4e-6, f_ret=0.18)
                    h0 = mt.h_of_T(np.full(sm.nz, T0))
                    def exc(F):
                        eps = F * 1e6 * np.sqrt(tau_p)
                        qf = (lambda t, q=eps/tau_p: q if t <= tau_p else 0.0) if shape == 'square' else (lambda t, e=eps: e*fundamenski_eich_shape(t, tau_p))
                        return sm.run_pulse(h0, tg, qf)[1]['T_max'] - mt.Tm
                    fm[nm] = brentq(exc, 15.0, 140.0, xtol=0.08)
                rat = fm['Mo'] / fm['W']
                fm_ratios.setdefault(T0, []).append(rat)
                print(f"  {shape:>6} {tau_p*1e3:7.2f} {T0:6.0f} {fm['Mo']:7.2f} {fm['W']:7.2f} {rat:11.4f} "
                      f"{fm['Mo']*np.sqrt(tau_p):9.3f} {fm['W']*np.sqrt(tau_p):9.3f}")
    for T0 in (300., 1000.):
        spread = (max(fm_ratios[T0]) - min(fm_ratios[T0])) / np.mean(fm_ratios[T0])
        assert spread < 0.003, f"Spread {spread} at T0={T0}"
    print(f"  -> Verified waveform & tau_p invariance of Fm_Mo/Fm_W: "
          f"300 K = {np.mean(fm_ratios[300.]):.4f}, 1000 K = {np.mean(fm_ratios[1000.]):.4f} (max spread < 0.2%)")

    # -------------------------------------------------------------------------
    # SECTION 5: SINGLE-PULSE EROSION MAP & EVAPORATIVE INVERSION F_inv
    # -------------------------------------------------------------------------
    print("\n" + "=" * 88)
    print("5. SINGLE-PULSE EROSION RATIOS (T0 = 1000 K, f_ret = 0.18) & INVERSION F_inv")
    print("=" * 88)
    F_grid = [35., 40., 45., 50., 55., 60., 70., 80., 100., 120., 150., 200., 250., 300.]
    cache_05ms = {}
    for tau_p in (0.1e-3, 0.5e-3, 1.0e-3):
        print(f"\n  --- Square pulse tau_p = {tau_p*1e3:.1f} ms, T0 = 1000 K ---")
        print(f"  {'F_HF':>5} {'eps':>5} {'TsMo':>5} {'TsW':>5} {'hMo':>5} {'hW':>5} "
              f"{'mEvMo':>8} {'mEvW':>8} {'R_evap':>8} {'Rz_ev':>8} {'R_TEMHD':>8} {'R_press':>8} {'R_recoil':>8}")
        tg = make_single_pulse_grid(tau_p, 'square')
        sM = ThermalSolver1D(Mo, thickness=5.0e-3, nz=115, dz0=0.4e-6, f_ret=0.18)
        sW = ThermalSolver1D(W, thickness=5.0e-3, nz=115, dz0=0.4e-6, f_ret=0.18)
        h0M, h0W = Mo.h_of_T(np.full(sM.nz, 1000.0)), W.h_of_T(np.full(sW.nz, 1000.0))
        for F_hf in F_grid:
            eps = F_hf * 1e6 * np.sqrt(tau_p)
            qf = lambda t, q=eps/tau_p: q if t <= tau_p else 0.0
            _, hm, ebm = sM.run_pulse(h0M, tg, qf)
            _, hw, ebw = sW.run_pulse(h0W, tg, qf)
            if abs(tau_p - 0.5e-3) < 1e-9:
                cache_05ms[F_hf] = (hm, hw)
            assert ebm['rel_err'] < 1e-8 and ebw['rel_err'] < 1e-8
            R_ev = hm['m_evap'] / hw['m_evap']
            Rz_ev = R_ev * RHO_RATIO
            assert Rz_ev > 1.50, f"Volume recession ratio dropped below 1.50 for F<=300: {Rz_ev}"
            dmt_m, _ = integrate_shallow_water(Mo, hm, mode='temhd', B=5.0, j_lim=15e6)
            dmt_w, _ = integrate_shallow_water(W, hw, mode='temhd', B=5.0, j_lim=15e6)
            R_t = dmt_m / dmt_w if dmt_w > 1e-18 else np.inf
            dmp_m, _ = integrate_shallow_water(Mo, hm, mode='pressure')
            dmp_w, _ = integrate_shallow_water(W, hw, mode='pressure')
            R_p = dmp_m / dmp_w if dmp_w > 1e-18 else np.inf
            dmr_m, _ = integrate_shallow_water(Mo, hm, mode='recoil')
            dmr_w, _ = integrate_shallow_water(W, hw, mode='recoil')
            R_r = dmr_m / dmr_w if dmr_w > 1e-18 else np.inf
            print(f"  {F_hf:5.0f} {eps/1e6:5.2f} {hm['T_max']:5.0f} {hw['T_max']:5.0f} "
                  f"{hm['h_max']*1e6:5.1f} {hw['h_max']*1e6:5.1f} {hm['m_evap']*1e3:8.2e} {hw['m_evap']*1e3:8.2e} "
                  f"{fmt_r(R_ev)} {fmt_r(Rz_ev)} {fmt_r(R_t)} {fmt_r(R_p)} {fmt_r(R_r)}")

    print("\n  Evaporative mass-loss inversion F_inv (where dm_evap_Mo == dm_evap_W):")
    print(f"  {'Shape':>6} {'tau[ms]':>7} {'T0[K]':>6} {'F_inv':>8} {'eps_inv[MJ/m2]':>15} {'q_inv[GW/m2]':>13} {'TsMo':>6} {'TsW':>6}")
    for shape in ('square', 'eich'):
        for tau_p in (0.1e-3, 0.5e-3, 1.0e-3):
            for T0 in (300.0, 1000.0):
                tg = make_single_pulse_grid(tau_p, shape)
                sM = ThermalSolver1D(Mo, thickness=5.0e-3, nz=110, dz0=0.4e-6, f_ret=0.18)
                sW = ThermalSolver1D(W, thickness=5.0e-3, nz=110, dz0=0.4e-6, f_ret=0.18)
                h0M, h0W = Mo.h_of_T(np.full(sM.nz, T0)), W.h_of_T(np.full(sW.nz, T0))
                last = {'F': None}
                def lrat(F):
                    eps = F * 1e6 * np.sqrt(tau_p)
                    qf = (lambda t, q=eps/tau_p: q if t <= tau_p else 0.0) if shape == 'square' else (lambda t, e=eps: e*fundamenski_eich_shape(t, tau_p))
                    _, hm, _ = sM.run_pulse(h0M, tg, qf)
                    _, hw, _ = sW.run_pulse(h0W, tg, qf)
                    last['F'], last['pair'] = F, (hm, hw)
                    return np.log(hm['m_evap'] / hw['m_evap'])
                lo, hi = (170., 190.) if shape == 'square' else (378., 408.)
                F_inv = brentq(lrat, lo, hi, xtol=0.6)
                if last['F'] is None or abs(last['F'] - F_inv) > 0.6:
                    lrat(F_inv)
                hm, hw = last['pair']
                if shape == 'square':
                    assert 170.0 < F_inv < 192.0
                else:
                    assert 375.0 < F_inv < 410.0
                eps_inv = F_inv * np.sqrt(tau_p)
                print(f"  {shape:>6} {tau_p*1e3:7.2f} {T0:6.0f} {F_inv:8.2f} {eps_inv:15.3f} "
                      f"{eps_inv/(tau_p*1e3):13.2f} {hm['T_max']:6.0f} {hw['T_max']:6.0f}")

    # -------------------------------------------------------------------------
    # SECTION 5b: HIGH-FLUX ENERGY-LIMITED DRIFT & CROSSING OF FIXED-T 1.393
    # -------------------------------------------------------------------------
    print("\n" + "=" * 88)
    print("5b. HIGH-FLUX EVAPORATION REGIME (F_HF = 500..2000) & CROSSING OF FIXED-T 1.393")
    print("=" * 88)
    Htot_Mo_ref = Mo.vapor_pressure_and_dhv(6000.)[1] + (Mo.h_of_T(6000.) - Mo.h_of_T(1000.))
    Htot_W_ref = W.vapor_pressure_and_dhv(7200.)[1] + (W.h_of_T(7200.) - W.h_of_T(1000.))
    R_ev_ref = Htot_W_ref / Htot_Mo_ref
    Rz_ev_ref = R_ev_ref * RHO_RATIO
    cpg_mo = _MO_JANAF_CPG_EXT[-1] / Mo.M
    cpg_w = 52.097 / W.M
    dH_w_base = (52.097 - 35.564 + 51.3) / W.M
    print(f"  Fixed-T local reference (6000 K / 7200 K, T0=1000 K): Htot_Mo={Htot_Mo_ref/1e6:.2f}, "
          f"Htot_W={Htot_W_ref/1e6:.2f} MJ/kg -> R_ev={R_ev_ref:.4f}, Rz_ev={Rz_ev_ref:.4f}")
    print(f"  High-T (>6000 K) dH_tot/dT_s: Mo={cpg_mo:.1f} (=cp_g_Mo), "
          f"W_base(JANAF+Tolias)={dH_w_base:.1f} (ratio={cpg_mo/dH_w_base:.2f}x; +85.6 J/kgK cp_l offset), "
          f"W_wil(Kirchhoff-consistent)={cpg_w:.1f} (=cp_g_W, ratio={cpg_mo/cpg_w:.2f}x)")

    print("\n  Transient solver crossing flux F_{1.393} where Rz_evap == 1.3932 & sub-critical bound at F=2000 (square) / 6000 (Eich):")
    print(f"  {'Shape':>6} {'tau[ms]':>7} {'T0[K]':>6} {'F_1.393':>8} {'q_c[GW/m2]':>11} {'TsMo_c':>6} {'TsW_c':>6} | "
          f"{'F_hi':>5} {'Rev_hi':>7} {'Rz_hi':>7} {'TsMo_hi':>7} {'TsW_hi':>7}")
    for shape in ('square', 'eich'):
        for tau_p in (0.1e-3, 0.5e-3, 1.0e-3):
            for T0 in (300.0, 1000.0):
                tg = make_single_pulse_grid(tau_p, shape)
                sM = ThermalSolver1D(Mo, thickness=5.0e-3, nz=115, dz0=0.4e-6, f_ret=0.18)
                sW = ThermalSolver1D(W, thickness=5.0e-3, nz=115, dz0=0.4e-6, f_ret=0.18)
                h0M, h0W = Mo.h_of_T(np.full(sM.nz, T0)), W.h_of_T(np.full(sW.nz, T0))
                cache_c = {}
                def diff_rz(F):
                    eps = F * 1e6 * np.sqrt(tau_p)
                    qf = (lambda t, q=eps/tau_p: q if t <= tau_p else 0.0) if shape == 'square' else (lambda t, e=eps: e*fundamenski_eich_shape(t, tau_p))
                    _, hm, ebm = sM.run_pulse(h0M, tg, qf)
                    _, hw, ebw = sW.run_pulse(h0W, tg, qf)
                    assert ebm['rel_err'] < 1e-7 and ebw['rel_err'] < 1e-7
                    rz = (hm['m_evap'] / hw['m_evap']) * RHO_RATIO
                    cache_c[F] = (hm, hw, rz)
                    return rz - Rz_ev_ref
                lo, hi = (450.0, 1400.0) if shape == 'square' else (1500.0, 12000.0)
                Fc = brentq(diff_rz, lo, hi, xtol=1.0)
                diff_rz(Fc)
                hm_c, hw_c, _ = cache_c[Fc]
                F_hi = 2000.0 if shape == 'square' else 6000.0
                diff_rz(F_hi)
                hm_h, hw_h, rz_h = cache_c[F_hi]
                rev_h = rz_h / RHO_RATIO
                if shape == 'square':
                    assert rz_h > 1.32 and rz_h < Rz_ev_ref
                    if abs(tau_p - 0.5e-3) < 1e-9 and abs(T0 - 1000.0) < 1.0:
                        assert abs(rz_h - 1.3530) < 0.002
                q_c = (Fc * np.sqrt(tau_p)) / (tau_p * 1e3)
                print(f"  {shape:>6} {tau_p*1e3:7.2f} {T0:6.0f} {Fc:8.1f} {q_c:11.2f} {hm_c['T_max']:6.0f} {hw_c['T_max']:6.0f} | "
                      f"{F_hi:5.0f} {rev_h:7.4f} {rz_h:7.4f} {hm_h['T_max']:7.0f} {hw_h['T_max']:7.0f}")

    # Verify melt-motion ratios at F_HF = 500..3000 (square 0.5 ms, T0 = 1000 K), plus Kirchhoff-consistent W_wil
    tg05 = np.concatenate([np.linspace(0., 0.5e-3, 161), np.linspace(0.5e-3, 2.5e-3, 51)[1:], np.geomspace(2.5e-3, 12.5e-3, 26)[1:]])
    sM160 = ThermalSolver1D(Mo, thickness=5.0e-3, nz=160, dz0=0.3e-6, f_ret=0.18)
    sW160 = ThermalSolver1D(W, thickness=5.0e-3, nz=160, dz0=0.3e-6, f_ret=0.18)
    sWw160 = ThermalSolver1D(W_wil, thickness=5.0e-3, nz=160, dz0=0.3e-6, f_ret=0.18)
    h0M160 = Mo.h_of_T(np.full(160, 1000.0))
    h0W160 = W.h_of_T(np.full(160, 1000.0))
    h0Ww160 = W_wil.h_of_T(np.full(160, 1000.0))
    print("\n  High-flux square 0.5 ms, T0=1000 K (evaporation + shallow-water melt ratios + Kirchhoff-consistent W_wil, nz=160):")
    print(f"  {'F_HF':>5} {'q[GW/m2]':>9} {'TsMo':>5} {'TsW':>5} {'R_evap':>7} {'Rz_ev':>7} {'R_TEMHD':>8} {'R_press':>8} {'R_recoil':>8} | {'Rz_Wwil':>7} {'TsWwil':>6}")
    for F_hf in (500.0, 1000.0, 2000.0, 3000.0):
        eps = F_hf * 1e6 * np.sqrt(0.5e-3)
        qf = lambda t, q=eps/0.5e-3: q if t <= 0.5e-3 else 0.0
        _, hm, ebm = sM160.run_pulse(h0M160, tg05, qf)
        _, hw, ebw = sW160.run_pulse(h0W160, tg05, qf)
        _, hww, ebww = sWw160.run_pulse(h0Ww160, tg05, qf)
        assert ebm['rel_err'] < 1e-8 and ebw['rel_err'] < 1e-8 and ebww['rel_err'] < 1e-8
        rev = hm['m_evap'] / hw['m_evap']
        rz = rev * RHO_RATIO
        rz_ww = (hm['m_evap'] / hww['m_evap']) * RHO_RATIO
        rt = integrate_shallow_water(Mo, hm, mode='temhd', B=5.0, j_lim=15e6)[0] / integrate_shallow_water(W, hw, mode='temhd', B=5.0, j_lim=15e6)[0]
        rp = integrate_shallow_water(Mo, hm, mode='pressure')[0] / integrate_shallow_water(W, hw, mode='pressure')[0]
        rr = integrate_shallow_water(Mo, hm, mode='recoil')[0] / integrate_shallow_water(W, hw, mode='recoil')[0]
        assert rz > 1.33 and rz_ww > 1.28 and rt > 1.10 and rp > 1.10 and rr > 1.02
        print(f"  {F_hf:5.0f} {eps/(0.5e-3*1e9):9.2f} {hm['T_max']:5.0f} {hw['T_max']:5.0f} "
              f"{rev:7.4f} {rz:7.4f} {rt:8.3f} {rp:8.3f} {rr:8.3f} | {rz_ww:7.4f} {hww['T_max']:6.0f}")
    def _diff_rz_ww(F):
        eps = F * 1e6 * np.sqrt(0.5e-3)
        qf = lambda t, q=eps/0.5e-3: q if t <= 0.5e-3 else 0.0
        _, hm, _ = sM160.run_pulse(h0M160, tg05, qf)
        _, hww, _ = sWw160.run_pulse(h0Ww160, tg05, qf)
        return (hm['m_evap'] / hww['m_evap']) * RHO_RATIO - Rz_ev_ref
    Fc_ww = brentq(_diff_rz_ww, 400.0, 900.0, xtol=1.0)
    print(f"  -> Kirchhoff-consistent W_wil crossing of 1.3932 (square 0.5 ms, T0=1000 K): F_1.393 = {Fc_ww:.1f} MJ m^-2 s^-1/2")

    # Self-consistent steady-evaporation energy-limited curve R_evap^EL(q_abs) at T0 = 1000 K
    print("\n  Self-consistent energy-limited curve R_evap^EL(q_abs) = Htot_W(TsW(q)) / Htot_Mo(TsMo(q)) (T0=1000 K, f_ret=0.18):")
    print(f"  {'q[GW/m2]':>9} {'TsMo':>6} {'TsW':>6} {'HtotMo':>8} {'HtotW':>8} {'Rev_EL':>8} {'Rz_EL':>8}")
    for q_gw in (5.0, 10.0, 20.0, 40.0, 60.0, 90.0, 150.0, 250.0):
        q = q_gw * 1e9
        Tm_q = brentq(lambda T: float(Mo.evap_flux(T, 0.18)[0] * (Mo.vapor_pressure_and_dhv(T)[1] + Mo.h_of_T(T) - Mo.h_of_T(1000.))) - q, 4500., 11800.)
        Tw_q = brentq(lambda T: float(W.evap_flux(T, 0.18)[0] * (W.vapor_pressure_and_dhv(T)[1] + W.h_of_T(T) - W.h_of_T(1000.))) - q, 5500., 11800.)
        hm_q = float(Mo.vapor_pressure_and_dhv(Tm_q)[1] + Mo.h_of_T(Tm_q) - Mo.h_of_T(1000.))
        hw_q = float(W.vapor_pressure_and_dhv(Tw_q)[1] + W.h_of_T(Tw_q) - W.h_of_T(1000.))
        rev_el = hw_q / hm_q
        print(f"  {q_gw:9.1f} {Tm_q:6.0f} {Tw_q:6.0f} {hm_q/1e6:8.3f} {hw_q/1e6:8.3f} {rev_el:8.4f} {rev_el*RHO_RATIO:8.4f}")

    # -------------------------------------------------------------------------
    # SECTION 5c: SINCLAIR (2017) 1 ms REGIME AT EXPLICIT T0 = 300, 700, 1000 K
    # -------------------------------------------------------------------------
    print("\n" + "=" * 88)
    print("5c. SINCLAIR (2017) 1 ms FLAT-TOP REGIME (F_HF = 35-57) AT T0 = 300, 700, 1000 K")
    print("=" * 88)
    tg1 = make_single_pulse_grid(1.0e-3, 'square')
    for thick, bc, tlbl in ((0.5e-3, 'radiative', '0.5 mm radiative foil (Sinclair geometry)'),
                            (5.0e-3, 'adiabatic', '5.0 mm bulk adiabatic')):
        for T0 in (300.0, 700.0, 1000.0):
            print(f"\n  --- {tlbl}, T0 = {T0:.0f} K, tau_p = 1.0 ms ---")
            sM = ThermalSolver1D(Mo, thickness=thick, nz=115, dz0=0.4e-6, f_ret=0.18, back_bc=bc)
            sW = ThermalSolver1D(W, thickness=thick, nz=115, dz0=0.4e-6, f_ret=0.18, back_bc=bc)
            h0M, h0W = Mo.h_of_T(np.full(sM.nz, T0)), W.h_of_T(np.full(sW.nz, T0))
            print(f"  {'F_HF':>6} {'Q[MJ/m2]':>8} {'TsMo':>5} {'TsW':>5} {'hMo':>5} {'hW':>5} {'mEvMo':>8} {'mEvW':>8} {'R_evap':>9} {'R_recoil':>9} {'R_press':>9}")
            for F_hf in (35.0, 40.0, 44.27, 50.0, 55.0, 56.92, 57.0):
                Q = F_hf * np.sqrt(1e-3)
                qf = lambda t, q=Q*1e9: q if t <= 1e-3 else 0.0
                _, hm, ebm = sM.run_pulse(h0M, tg1, qf)
                _, hw, ebw = sW.run_pulse(h0W, tg1, qf)
                assert ebm['rel_err'] < 1e-8 and ebw['rel_err'] < 1e-8
                Rev = hm['m_evap'] / hw['m_evap']
                dmrM = integrate_shallow_water(Mo, hm, mode='recoil')[0]
                dmrW = integrate_shallow_water(W, hw, mode='recoil')[0]
                Rr = dmrM / dmrW if dmrW > 1e-18 else (np.inf if dmrM > 1e-18 else np.nan)
                dmpM = integrate_shallow_water(Mo, hm, mode='pressure')[0]
                dmpW = integrate_shallow_water(W, hw, mode='pressure')[0]
                Rp = dmpM / dmpW if dmpW > 1e-18 else (np.inf if dmpM > 1e-18 else np.nan)
                if T0 == 300.0 and F_hf in (35.0, 40.0):
                    assert hm['h_max'] == 0.0 and hw['h_max'] == 0.0, "At T0=300 K neither metal melts at F=35-40"
                if T0 == 300.0 and thick > 1e-3 and F_hf == 35.0:
                    assert 15000.0 < Rev < 16500.0
                if T0 == 300.0 and thick > 1e-3 and F_hf == 57.0:
                    assert 110.0 < Rev < 125.0
                rev_str = f"{Rev:9.1f}" if Rev >= 100.0 else f"{Rev:9.2f}"
                print(f"  {F_hf:6.2f} {Q:8.3f} {hm['T_max']:5.0f} {hw['T_max']:5.0f} {hm['h_max']*1e6:5.1f} {hw['h_max']*1e6:5.1f} "
                      f"{hm['m_evap']*1e3:8.2e} {hw['m_evap']*1e3:8.2e} {rev_str} {fmt_r(Rr):>9} {fmt_r(Rp):>9}")

    # -------------------------------------------------------------------------
    # SECTION 5d: LOGARITHMIC-SLOPE AUDIT vs SINCLAIR (2.69) & KLIMOV (3.5)
    # -------------------------------------------------------------------------
    print("\n" + "=" * 88)
    print("5d. LOGARITHMIC-SLOPE AUDIT d ln(dm)/dQ OVER Q = 1.2-1.8 MJ/m^2 (Sinclair 2.69 / Klimov 3.5)")
    print("=" * 88)
    Qs = np.linspace(1.2, 1.8, 7)
    for tau_ms, label in ((1.0, "1.0 ms square (Sinclair pulse width)"), (0.5, "0.5 ms square (Klimov QSPA-T pulse width)")):
        tau_p = tau_ms * 1e-3
        tg = make_single_pulse_grid(tau_p, 'square')
        for T0 in ((300.0, 700.0, 1000.0) if tau_ms == 1.0 else (300.0, 1000.0)):
            sM = ThermalSolver1D(Mo, thickness=5.0e-3, nz=115, dz0=0.4e-6, f_ret=0.18)
            sW = ThermalSolver1D(W, thickness=5.0e-3, nz=115, dz0=0.4e-6, f_ret=0.18)
            h0M, h0W = Mo.h_of_T(np.full(sM.nz, T0)), W.h_of_T(np.full(sW.nz, T0))
            mM, mW, hM, hW, pM, pW, rM, rW = [[] for _ in range(8)]
            for Q in Qs:
                qf = lambda t, q=Q*1e6/tau_p: q if t <= tau_p else 0.0
                _, hm, _ = sM.run_pulse(h0M, tg, qf)
                _, hw, _ = sW.run_pulse(h0W, tg, qf)
                mM.append(hm['m_evap']); mW.append(hw['m_evap'])
                hM.append(hm['h_max']); hW.append(hw['h_max'])
                pM.append(integrate_shallow_water(Mo, hm, mode='pressure')[0])
                pW.append(integrate_shallow_water(W, hw, mode='pressure')[0])
                rM.append(integrate_shallow_water(Mo, hm, mode='recoil')[0])
                rW.append(integrate_shallow_water(W, hw, mode='recoil')[0])
            mM, mW = np.array(mM), np.array(mW)
            gm, gw = np.gradient(np.log(mM), Qs), np.gradient(np.log(mW), Qs)
            olm, olw = float(np.polyfit(Qs, np.log(mM), 1)[0]), float(np.polyfit(Qs, np.log(mW), 1)[0])
            olm14, olw14 = float(np.polyfit(Qs[2:], np.log(mM[2:]), 1)[0]), float(np.polyfit(Qs[2:], np.log(mW[2:]), 1)[0])
            if tau_ms == 1.0:
                assert gm.min() > 6.5 and gw.min() > 8.0, "Pure 1D evaporation slopes must vastly exceed 2.69 and 3.5"
            print(f"  {label}, T0={T0:.0f} K:")
            print(f"    dln(m_evap)/dQ: Mo=[{gm.min():.2f}, {gm.max():.2f}] (OLS 1.2-1.8: {olm:.2f}; 1.4-1.8: {olm14:.2f}) | "
                  f"W=[{gw.min():.2f}, {gw.max():.2f}] (OLS 1.2-1.8: {olw:.2f}; 1.4-1.8: {olw14:.2f}) (MJ/m2)^-1")
            hM, pM, rM = np.array(hM), np.array(pM), np.array(rM)
            if np.all(hM[2:] > 1e-6):
                print(f"    Mo molten (1.4-1.8): OLS dln(h_max)/dQ={np.polyfit(Qs[2:], np.log(hM[2:]), 1)[0]:.2f}, "
                      f"dln(dm_press)/dQ={np.polyfit(Qs[2:], np.log(pM[2:]), 1)[0]:.2f}, "
                      f"dln(dm_recoil)/dQ={np.polyfit(Qs[2:], np.log(rM[2:]), 1)[0]:.2f}")
            hW, pW, rW = np.array(hW), np.array(pW), np.array(rW)
            if np.all(hW[2:] > 1e-6):
                print(f"    W  molten (1.4-1.8): OLS dln(h_max)/dQ={np.polyfit(Qs[2:], np.log(hW[2:]), 1)[0]:.2f}, "
                      f"dln(dm_press)/dQ={np.polyfit(Qs[2:], np.log(pW[2:]), 1)[0]:.2f}, "
                      f"dln(dm_recoil)/dQ={np.polyfit(Qs[2:], np.log(rW[2:]), 1)[0]:.2f}")

    # -------------------------------------------------------------------------
    # SECTION 6: TEMHD THERMIONIC SENSITIVITY & FUNADA-JOSEPH K-H SPLASHING
    # -------------------------------------------------------------------------
    print("\n" + "=" * 88)
    print("6. TEMHD THERMIONIC SENSITIVITY & FUNADA-JOSEPH VISCOUS K-H SPLASHING")
    print("=" * 88)
    mo_415 = Material('Mo', wf_ev=4.15, a_eff_si=55e4)
    mo_460 = Material('Mo', wf_ev=4.60, a_eff_si=60e4)
    print(f"  {'F_HF':>5} | {'Jlim=15(4.15)':>13} {'Jlim=15(4.55)':>13} {'Jlim=15(4.60)':>13} {'Jlim=5(4.55)':>12} {'NoLim(4.55)':>11}")
    hm80, hw80 = cache_05ms[80.0]
    for F_hf in (55., 60., 70., 80., 100., 120., 150.):
        hm, hw = cache_05ms[F_hf]
        dw15 = integrate_shallow_water(W, hw, mode='temhd', B=5.0, j_lim=15e6)[0]
        dw5 = integrate_shallow_water(W, hw, mode='temhd', B=5.0, j_lim=5e6)[0]
        dwinf = integrate_shallow_water(W, hw, mode='temhd', B=5.0, j_lim=None)[0]
        r415 = integrate_shallow_water(mo_415, hm, mode='temhd', B=5.0, j_lim=15e6)[0] / dw15
        r455 = integrate_shallow_water(Mo, hm, mode='temhd', B=5.0, j_lim=15e6)[0] / dw15
        r460 = integrate_shallow_water(mo_460, hm, mode='temhd', B=5.0, j_lim=15e6)[0] / dw15
        rj5 = integrate_shallow_water(Mo, hm, mode='temhd', B=5.0, j_lim=5e6)[0] / dw5
        rinf = integrate_shallow_water(Mo, hm, mode='temhd', B=5.0, j_lim=None)[0] / dwinf
        assert r455 > 1.3 and r460 > 1.3
        print(f"  {F_hf:5.0f} | {r415:13.2f} {r455:13.2f} {r460:13.2f} {rj5:12.2f} {rinf:11.2f}")

    print("\n  Funada-Joseph viscous K-H stability (Purdue DOE 2014 Eqs. V.1-V.2):")
    for nm, mt, Tev in (('W', W, 3800.), ('Mo', Mo, 3000.)):
        dvc, lamc, res = funada_joseph_kh(mt, 200e-6, Tev, [1000., 5000.])
        print(f"    Matched h=200 um, {nm:>2}: dV_crit={dvc:5.1f} m/s (lam={lamc*1e3:.2f} mm), "
              f"1/sig(1km/s)={1e3/res[1000.][0]:.3f} ms, 1/sig(5km/s)={1e6/res[5000.][0]:.2f} us (lam={res[5000.][1]*1e6:.1f} um)")
    kh_w = funada_joseph_kh(W, hw80['h_max'], 0.5*(W.Tm + hw80['T_max']), [1000., 2000., 5000.])
    kh_m = funada_joseph_kh(Mo, hm80['h_max'], 0.5*(Mo.Tm + hm80['T_max']), [1000., 2000., 5000.])
    assert kh_m[0] < 0.70 * kh_w[0]
    ef_ratio = (kh_m[2][1000.][0] * hm80['tau_lt']) / (kh_w[2][1000.][0] * hw80['tau_lt'])
    assert ef_ratio > 4.0
    print(f"    Matched F=80 ELM: dV_crit Mo={kh_m[0]:.1f} vs W={kh_w[0]:.1f} m/s ({100*(kh_m[0]/kh_w[0]-1):.1f}%), "
          f"sig*tau_lt(1km/s) Mo={kh_m[2][1000.][0]*hm80['tau_lt']:.1f} vs W={kh_w[2][1000.][0]*hw80['tau_lt']:.1f} ({ef_ratio:.2f}x)")

    # -------------------------------------------------------------------------
    # SECTION 7: MULTI-PULSE TRAIN EVOLUTION (N = 1..50 PULSES)
    # -------------------------------------------------------------------------
    print("\n" + "=" * 88)
    print("7. MULTI-PULSE EVOLUTION (7 mm ACTIVELY COOLED MONOBLOCK & 2 mm RADIATIVE PLATE)")
    print("=" * 88)
    q_sust = {}
    for nm, mt in (('W', W), ('Mo', Mo)):
        ss7 = ThermalSolver1D(mt, thickness=7.0e-3, nz=95, dz0=0.5e-6, evap_on=False, rad_on=True,
                              back_bc='convective', h_conv=5.0e4, T_cool=373.15)
        q_sust[nm] = brentq(lambda qm: mt.T_and_phi_of_h(ss7.steady_state_initial(qm*1e6))[0][0] - mt.Tm, 10., 50., xtol=0.02)
    assert abs(q_sust['Mo'] / q_sust['W'] - 0.697) < 0.01
    print(f"  Steady-state sustained-melting flux (7 mm, h_conv=50 kW/m2K): "
          f"Mo={q_sust['Mo']:.2f} vs W={q_sust['W']:.2f} MW/m2 (ratio={q_sust['Mo']/q_sust['W']:.3f})")

    def run_train(mat, solver, h_init, n_p, T_per, q_inter, eps_p, tau_p, shape):
        if shape == 'eich':
            t_act, t1 = 2.0e-3, np.linspace(0.0, 2.0e-3, 71)
            qf = lambda t: q_inter + eps_p * fundamenski_eich_shape(t, tau_p)
        else:
            t_act = 2.5 * tau_p
            t1 = np.concatenate([np.linspace(0., tau_p, 51), np.linspace(tau_p, t_act, 26)[1:]])
            qf = lambda t, qw=eps_p/tau_p: q_inter + (qw if t <= tau_p else 0.0)
        t2_e = min(T_per, 20e-3)
        tg = np.concatenate([t1,
                             np.geomspace(t_act, t2_e, 28)[1:] if t2_e > t_act else np.array([]),
                             np.geomspace(20e-3, T_per, 28)[1:] if T_per > 20e-3 else np.array([])])
        h = h_init.copy()
        Tb, Tm_a, hm_a, tl_a, ev_a, ml_a, pr_a = [np.empty(n_p) for _ in range(7)]
        max_eb = 0.0
        for n in range(n_p):
            Tb[n] = float(mat.T_and_phi_of_h(h)[0][0])
            h, hst, eb = solver.run_pulse(h, tg, qf)
            Tm_a[n], hm_a[n], tl_a[n], ev_a[n] = hst['T_max'], hst['h_max'], hst['tau_lt'], hst['m_evap']
            ml_a[n] = integrate_shallow_water(mat, hst, mode='temhd', B=5.0, j_lim=15e6)[0]
            pr_a[n] = integrate_shallow_water(mat, hst, mode='pressure')[0]
            max_eb = max(max_eb, eb['rel_err'])
        assert max_eb < 1e-7
        return {'Tb': Tb, 'Tm': Tm_a, 'hm': hm_a, 'tl': tl_a,
                'ev_c': np.cumsum(ev_a), 'ml_c': np.cumsum(ml_a), 'pr_c': np.cumsum(pr_a)}

    cases_mp = [
        ("7mm active: 6 MW/m2, 10 Hz, 1.0 MJ/m2 (ratchet Mo-only)", 7e-3, 6e6, 10., 1.0e6, 200e-6, 'eich', 'convective', True, 50, [0, 4, 9, 19, 49]),
        ("7mm active: 6 MW/m2, 10 Hz, 1.5 MJ/m2 (ITER Wor 10Hz)",   7e-3, 6e6, 10., 1.5e6, 200e-6, 'eich', 'convective', True, 50, [0, 4, 9, 19, 49]),
        ("7mm active: 6 MW/m2, 20 Hz, 1.1 MJ/m2 (ITER Wor 20Hz)",   7e-3, 6e6, 20., 1.1e6, 200e-6, 'eich', 'convective', True, 50, [0, 4, 9, 19, 49]),
        ("7mm active: 12 MW/m2, 10 Hz, 1.5 MJ/m2 (U-shaped R_mlt)", 7e-3, 12e6, 10., 1.5e6, 200e-6, 'eich', 'convective', True, 50, [0, 4, 9, 19, 49]),
        ("7mm active: 12 MW/m2, 10 Hz, 1.8 MJ/m2 (tau_lt runaway)", 7e-3, 12e6, 10., 1.8e6, 200e-6, 'eich', 'convective', True, 35, [0, 4, 9, 19, 34]),
        ("2mm radiative: 0 MW/m2, 1 Hz, 1.0 MJ/m2 (lab plate)",     2e-3, 0.0,  1., 1.0e6, 500e-6, 'square', 'radiative', False, 30, [0, 2, 4, 9, 19, 29]),
    ]
    for title, d_th, qi, f_elm, ep, tp, sh, bc, th_on, n_p, show_idx in cases_mp:
        print(f"\n  --- {title} ---")
        res = {}
        for nm, mt in (('Mo', Mo), ('W', W)):
            sm = ThermalSolver1D(mt, thickness=d_th, nz=90, dz0=0.45e-6, f_ret=0.18,
                                 evap_on=True, rad_on=True, thermionic_on=th_on, j_lim=15e6,
                                 back_bc=bc, h_conv=5.0e4, T_cool=373.15)
            h_in = sm.steady_state_initial(qi) if bc == 'convective' else mt.h_of_T(np.full(sm.nz, 300.0))
            res[nm] = run_train(mt, sm, h_in, n_p, 1.0/f_elm, qi, ep, tp, sh)
        rm, rw = res['Mo'], res['W']
        mkey = 'ml_c' if th_on else 'pr_c'
        mlbl = 'R_mlt(N)' if th_on else 'R_prs(N)'
        print(f"  {'N':>3} | {'TbMo':>5} {'TbW':>5} {'hMo':>6} {'hW':>6} {'tlMo[ms]':>8} {'tlW[ms]':>7} | {'CumEvMo':>8} {'CumEvW':>8} {'R_ev(N)':>8} {mlbl:>8}")
        for idx in show_idx:
            ev_m, ev_w = rm['ev_c'][idx], rw['ev_c'][idx]
            ml_m, ml_w = rm[mkey][idx], rw[mkey][idx]
            rev = ev_m / ev_w if ev_w > 1e-25 else np.inf
            rml = ml_m / ml_w if ml_w > 1e-18 else (np.inf if ml_m > 1e-18 else np.nan)
            print(f"  {idx+1:3d} | {rm['Tb'][idx]:5.0f} {rw['Tb'][idx]:5.0f} {rm['hm'][idx]*1e6:6.1f} {rw['hm'][idx]*1e6:6.1f} "
                  f"{rm['tl'][idx]*1e3:8.2f} {rw['tl'][idx]*1e3:7.2f} | {ev_m*1e3:8.2e} {ev_w*1e3:8.2e} {fmt_r(rev)} {fmt_r(rml)}")
        if "ratchet Mo-only" in title:
            assert rm['hm'][0] == 0.0 and rw['hm'][0] == 0.0 and rm['hm'][-1] > 20e-6 and rw['hm'][-1] == 0.0
        if "U-shaped" in title:
            r1 = rm['ml_c'][0] / rw['ml_c'][0]
            r10 = rm['ml_c'][9] / rw['ml_c'][9]
            r50 = rm['ml_c'][49] / rw['ml_c'][49]
            assert r10 < r1 and r50 > r10, f"Expected U-shaped R_mlt: {r1}, {r10}, {r50}"
        if "tau_lt runaway" in title:
            assert rm['tl'][-1] / rw['tl'][-1] > 12.0

    # -------------------------------------------------------------------------
    # SECTION 8: FULL UNCERTAINTY & SENSITIVITY ENVELOPE (consistent nz=115)
    # -------------------------------------------------------------------------
    print("\n" + "=" * 88)
    print("8. UNCERTAINTY & SENSITIVITY ENVELOPE (square tau_p=0.5 ms, T0=1000 K, nz=115)")
    print("=" * 88)
    tau_p = 0.5e-3
    tg = make_single_pulse_grid(tau_p, 'square')
    configs = [
        ("Baseline (f_ret=0.18, JANAF W)",     0.18, 0.18, 1.00, 1.00, 1.00, False),
        ("Vacuum Langmuir (f_ret=0.0)",        0.00, 0.00, 1.00, 1.00, 1.00, False),
        ("Moderate redepos (f_ret=0.50)",      0.50, 0.50, 1.00, 1.00, 1.00, False),
        ("Strong redepos (f_ret=0.80)",        0.80, 0.80, 1.00, 1.00, 1.00, False),
        ("Extreme redepos (f_ret=0.90)",       0.90, 0.90, 1.00, 1.00, 1.00, False),
        ("k_l_Mo -15% (0.85x)",                0.18, 0.18, 0.85, 1.00, 1.00, False),
        ("k_l_Mo +15% (1.15x)",                0.18, 0.18, 1.15, 1.00, 1.00, False),
        ("Pv_Mo -25%, Pv_W +25% (low)",        0.18, 0.18, 1.00, 0.75, 1.25, False),
        ("Pv_Mo +25%, Pv_W -25% (high)",       0.18, 0.18, 1.00, 1.25, 0.75, False),
        ("W Wilthan-cp Pv (lower Pv_W)",       0.18, 0.18, 1.00, 1.00, 1.00, True),
        ("Asymmetric f_ret (Mo=0.50, W=0.18)", 0.50, 0.18, 1.00, 1.00, 1.00, False),
    ]
    print(f"  {'Configuration':<35} | {'R_ev(55)':>8} {'R_ev(80)':>8} {'R_ev(120)':>9} {'R_ev(200)':>9} | {'R_TEMHD(80)':>11}")
    env_all = []
    s8_cache = {}
    for lbl, fm_r, fw_r, klm, pvm, pvw, wwil in configs:
        mM = Material('Mo', kl_scale=klm, pv_scale=pvm)
        mW = Material('W', pv_scale=pvw, w_wilthan_pv=wwil)
        sM = ThermalSolver1D(mM, thickness=5.0e-3, nz=115, dz0=0.4e-6, f_ret=fm_r)
        sW = ThermalSolver1D(mW, thickness=5.0e-3, nz=115, dz0=0.4e-6, f_ret=fw_r)
        h0M, h0W = mM.h_of_T(np.full(sM.nz, 1000.0)), mW.h_of_T(np.full(sW.nz, 1000.0))
        revs, rt80 = [], np.nan
        for F_hf in (55., 80., 120., 200.):
            qw = (F_hf * 1e6 * np.sqrt(tau_p)) / tau_p
            qf = lambda t, q=qw: q if t <= tau_p else 0.0
            keyM = ('Mo', fm_r, klm, pvm, False, F_hf)
            keyW = ('W', fw_r, 1.0, pvw, wwil, F_hf)
            if keyM not in s8_cache:
                s8_cache[keyM] = sM.run_pulse(h0M, tg, qf)[1]
            if keyW not in s8_cache:
                s8_cache[keyW] = sW.run_pulse(h0W, tg, qf)[1]
            hm, hw = s8_cache[keyM], s8_cache[keyW]
            revs.append(hm['m_evap'] / hw['m_evap'])
            if abs(F_hf - 80.0) < 1e-6:
                rt80 = (integrate_shallow_water(mM, hm, mode='temhd', B=5.0, j_lim=15e6)[0]
                        / integrate_shallow_water(mW, hw, mode='temhd', B=5.0, j_lim=15e6)[0])
        env_all.append((revs[0], revs[1], revs[2], revs[3], rt80))
        print(f"  {lbl:<35} | {revs[0]:8.1f} {revs[1]:8.2f} {revs[2]:9.2f} {revs[3]:9.2f} | {rt80:11.2f}")
    r55_lo, r55_hi = min(x[0] for x in env_all), max(x[0] for x in env_all)
    r80_lo, r80_hi = min(x[1] for x in env_all), max(x[1] for x in env_all)
    r120_lo, r120_hi = min(x[2] for x in env_all), max(x[2] for x in env_all)
    r200_lo, r200_hi = min(x[3] for x in env_all), max(x[3] for x in env_all)
    rt_lo, rt_hi = min(x[4] for x in env_all), max(x[4] for x in env_all)
    assert r80_lo > 7.0 and rt_lo > 3.0
    print(f"  -> Uncertainty envelopes: F=55 [{r55_lo:.1f}, {r55_hi:.1f}], F=80 [{r80_lo:.2f}, {r80_hi:.2f}], "
          f"F=120 [{r120_lo:.2f}, {r120_hi:.2f}], F=200 [{r200_lo:.2f}, {r200_hi:.2f}], R_TEMHD(80) [{rt_lo:.2f}, {rt_hi:.2f}]")

    elapsed = time.time() - t_start
    print("\n" + "=" * 88)
    print(f"ALL VERIFICATION ASSERTIONS PASSED (exit 0). Total runtime: {elapsed:.2f} s")
    print("=" * 88)


if __name__ == '__main__':
    main()
