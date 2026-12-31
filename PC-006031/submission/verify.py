#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-6031 (PC-006031):
Pressure-temperature coordinates of the MgO B1-B2-liquid triple point and B1-B2
transition boundary via thermodynamically consistent 3-phase Gibbs free energy
Bayesian inversion and finite-strain Buerger continuum mechanics.

Dependencies: Python 3 standard library, numpy, scipy only (no network, no numba).
All embedded datasets are extracted verbatim from opened primary sources listed in SOLUTION.md.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import math
import multiprocessing as mp
import time
import warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize, differential_evolution, brentq
from scipy.special import log_ndtr

warnings.filterwarnings("ignore", category=RuntimeWarning)

T_START_GLOBAL = time.time()

# Physical constants (CODATA 2018)
R_GAS = 8.314462618e-3             # kJ / (mol K)
N_ATOM = 2                         # atoms per MgO formula unit
M_MGO = 40.3044                    # g / mol
HA_TO_KJMOL = 27.211386245988 * 96.48533212
A3_TO_CM3 = 0.602214076            # (A^3 / f.u.) -> (cm^3 / mol)
T_REF_L = 3000.0                   # Reference isotherm temperature for liquid EOS (K)

# ==============================================================================
# EMBEDDED REAL DATASETS FROM PRIMARY OPENED SOURCES
# ==============================================================================

# 1. Zhang, Paul, Hu, & Morales (2023), PRB 107, 224109 (arXiv:2307.01359), Table I:
#    AFQMC CBS/TDL cold-curve energies per MgO formula unit: (V [A^3], E_HF [Ha], E_corr [Ha], sigma [Ha])
AFQMC_B1_TABLE1 = np.array([
    [ 7.2559, -69.17120, -0.62318, 0.00014],
    [ 8.1877, -69.37202, -0.61553, 0.00012],
    [ 9.1961, -69.51994, -0.60913, 0.00012],
    [10.2840, -69.62762, -0.60393, 0.00013],
    [11.4546, -69.70457, -0.59993, 0.00013],
    [12.7107, -69.75801, -0.59671, 0.00012],
    [14.0555, -69.79346, -0.59415, 0.00027],
    [15.4919, -69.81513, -0.59388, 0.00032],
    [17.0231, -69.82624, -0.59213, 0.00015],
    [18.6519, -69.82929, -0.59054, 0.00014],
    [20.3814, -69.82618, -0.59089, 0.00019],
    [22.2147, -69.81840, -0.59072, 0.00017],
])

AFQMC_B2_TABLE1 = np.array([
    [ 6.3976, -68.99477, -0.63091, 0.00011],
    [ 7.2559, -69.22190, -0.62235, 0.00011],
    [ 8.1877, -69.39028, -0.61602, 0.00011],
    [ 9.1961, -69.51385, -0.61053, 0.00012],
    [10.2840, -69.60320, -0.60677, 0.00012],
    [11.4546, -69.66637, -0.60334, 0.00015],
    [12.7107, -69.70948, -0.60184, 0.00015],
    [14.0555, -69.73719, -0.59967, 0.00016],
    [15.4919, -69.75310, -0.59856, 0.00014],
    [17.0231, -69.75998, -0.59841, 0.00015],
    [18.6519, -69.75994, -0.59909, 0.00019],
    [20.3814, -69.75465, -0.60084, 0.00030],
    [22.2147, -69.74539, -0.60147, 0.00028],
])

# 2. Bausch et al. (2026), PRB 114, 274108 (Zenodo 10.5281/zenodo.23404812):
#    20 isochore thermal Gruneisen parameters gamma_th = V * (dP/dE)_V from 120-pt QMC-DFTMD B1 grid (300-4000 K)
BAUSCH_GAMMA_ISO = np.array([
    [ 5.75767, 0.92157], [ 5.92701, 0.94222], [ 6.10661, 0.95823], [ 6.29745, 0.96959],
    [ 6.50059, 0.98101], [ 6.71727, 1.00528], [ 6.94890, 1.03262], [ 7.19708, 1.05588],
    [ 7.46364, 1.07856], [ 7.75070, 1.09069], [ 8.06073, 1.11557], [ 8.39659, 1.13962],
    [ 8.76166, 1.16465], [ 9.15992, 1.19698], [ 9.59611, 1.22617], [10.07591, 1.26598],
    [10.60622, 1.31120], [11.19546, 1.36530], [11.85402, 1.42810], [12.59489, 1.51584],
])

# 3. Audited equilibrium B1-liquid melting brackets from Dong et al. (2025) HP-PEDPM MgO.csv
B1_MELT_P = np.array([0.0, 3.0, 11.0, 27.0, 40.0, 15.3, 21.5, 25.6, 31.5, 39.0, 45.3, 52.0, 77.0, 83.0, 99.0, 120.0, 238.2, 246.0])
B1_MELT_T = np.array([3125., 3450., 3700., 4750., 5800., 4150., 4550., 4900., 5130., 5250., 5600., 5880., 6700., 6900., 7200., 7500., 8900., 9500.])
B1_MELT_S = np.array([75., 250., 250., 350., 400., 200., 220., 290., 150., 300., 190., 400., 450., 450., 500., 500., 400., 300.])

# 4. Equilibrium B2-liquid melting constraints from Smith et al. (2026) PRX 16, 041019 & Hansen et al. (2021) PRB 104, 014106 Table I
B2_MELT_P = np.array([490.0, 525.5, 572.0, 1218.0, 1449.0, 1950.0])
B2_MELT_T = np.array([12700., 12931., 13200., 14700., 15100., 17600.])
B2_MELT_S = np.array([500., 420., 600., 1300., 1200., 1700.])

# Hansen et al. (2021) Table I one-sided B2-solid (Shot 29751) & pure-liquid (Shot 30306) bounds
HANSEN_BND_P = np.array([1170.0, 2109.0])
HANSEN_BND_T = np.array([12900.0, 26200.0])
HANSEN_BND_S = np.array([1200.0, 3400.0])
HANSEN_BND_SGN = np.array([1.0, -1.0])  # +1 solid stable (GL>G2), -1 liquid stable (G2>GL)

# 5. Pure-liquid principal Hugoniot P-T (Smith 2026 complete melt, Hansen 2021/McWilliams 2012 968 GPa, Ye 2024 1500 GPa)
LIQ_HUG_P = np.array([572.0, 968.0, 1500.0])
LIQ_HUG_T = np.array([13200.0, 26200.0, 47000.0])
LIQ_HUG_S = np.array([600.0, 1500.0, 3000.0])

# Pure-liquid densities (Ye 2024 Sec. III A / Fig. 6 2.5x rho0 at 1500 GPa, Hansen 2021 Table I Shot 30306)
LIQ_RHO_P = np.array([1500.0, 2109.0])
LIQ_RHO_T = np.array([47000.0, 26200.0])
LIQ_RHO_R = np.array([8.96, 11.84])
LIQ_RHO_S = np.array([0.35, 1.20])

# 6. Static & ramp solid B1/B2 stability bounds:
#    Dubrovinskaia et al. (2019) arXiv:1904.00476 (RT static B1 at 429(10) GPa, B2 at 562(10) GPa)
#    Bausch et al. (2026) PRB 114, 274108 Z3866 ramp adiabat (pure B1 to 400(10) GPa at 3815 K)
SOLID_BND_P = np.array([429.0, 562.0, 400.0])
SOLID_BND_T = np.array([300.0, 300.0, 3815.0])
SOLID_BND_S = np.array([10.0, 10.0, 10.0])
SOLID_BND_SGN = np.array([1.0, -1.0, 1.0])  # +1 B1 stable (G2>G1), -1 B2 stable (G1>G2)

HUG_P_NODES = np.array([260.0, 300.0, 340.0, 380.0, 420.0, 460.0])
Q_B1_P = np.concatenate([[0.0], B1_MELT_P, SOLID_BND_P, HUG_P_NODES])
Q_B2_P = np.concatenate([B2_MELT_P, HANSEN_BND_P, SOLID_BND_P, HUG_P_NODES])
Q_LIQ_P = np.concatenate([B1_MELT_P, B2_MELT_P, HANSEN_BND_P, LIQ_HUG_P, LIQ_RHO_P])
Q_LIQ_T = np.concatenate([B1_MELT_T, B2_MELT_T, HANSEN_BND_T, LIQ_HUG_T, LIQ_RHO_T])

BOUNDS_13 = [(-6.0, 6.0), (6.20, 7.50), (0.75, 1.35), (0.0, 3.0),
             (-5.0, 2.0), (1.30, 1.80), (0.45, 2.80), (0.70, 1.90), (0.5, 4.0),
             (0.70, 1.35), (0.10, 2.00), (0.10, 1.40), (-3.0, 25.0)]

U_BOUNDS_12 = [(6.5, 14.5), (6.20, 7.50), (0.75, 1.35), (0.0, 3.0),
               (1.30, 1.80), (0.45, 2.80), (0.70, 1.90), (0.5, 4.0),
               (0.70, 1.35), (0.10, 2.00), (0.10, 1.40), (-3.0, 25.0)]

def get_bounds(regime):
    bounds = list(BOUNDS_13)
    if regime == 'IIIb': bounds[3] = (0.0, 3.5)
    if regime == 'IIIa': bounds.append((0.0, 8.0))
    elif regime == 'IIIb': bounds.append((0.0, 10.0))
    return bounds

# ==============================================================================
# DEBYE INTEGRAL TABLE & STATELESS EOS FUNCTIONS
# ==============================================================================
_GL40_X, _GL40_W = np.polynomial.legendre.leggauss(40)
_GL40_U = 0.5 * (_GL40_X + 1.0)
_GL40_WU = 0.5 * _GL40_W
_X_TAB = np.linspace(0.0, 50.0, 2501)

def _debye3_exact(x):
    if x < 1e-4:
        return 1.0 - 0.375*x + 0.05*x*x - (x**4)/1680.0
    if x > 50.0:
        return (np.pi**4 / 5.0) / (x**3)
    t = x * _GL40_U
    return 3.0 * float(np.dot((t**3) / np.expm1(t), _GL40_WU)) / (x*x)

_D3_TAB = np.array([_debye3_exact(x) for x in _X_TAB])
_DD3_TAB = np.array([-0.375 if x == 0.0 else (3.0 / np.expm1(x) - 3.0 * d / x) for x, d in zip(_X_TAB, _D3_TAB)])

def debye3_vec(x):
    x = np.asarray(x, dtype=float)
    out = np.empty_like(x)
    m_lo = x < 1e-4; m_hi = x >= 50.0; m_mid = ~(m_lo | m_hi)
    if np.any(m_lo):
        xl = x[m_lo]; out[m_lo] = 1.0 - 0.375*xl + 0.05*xl*xl - (xl**4)/1680.0
    if np.any(m_hi):
        xh = x[m_hi]; out[m_hi] = 19.481818206800487 / (xh * xh * xh)
    if np.any(m_mid):
        xm = x[m_mid]; u = xm * 50.0; i = u.astype(np.int64); t = u - i; t2 = t*t; t3 = t2*t
        out[m_mid] = ((2*t3 - 3*t2 + 1)*_D3_TAB[i] + (t3 - 2*t2 + t)*0.02*_DD3_TAB[i]
                      + (-2*t3 + 3*t2)*_D3_TAB[i+1] + (t3 - t2)*0.02*_DD3_TAB[i+1])
    return out

def bm4_vec(V, p):
    E0, V0, B0, Bp, a2 = p
    r = (V0 / V)**(1.0/3.0); r2 = r * r
    f = 0.5 * (r2 - 1.0); a1 = 1.5 * (Bp - 4.0)
    f2 = f * f; f3 = f2 * f
    E = E0 + 9.0 * B0 * V0 * (0.5*f2 + (a1/3.0)*f3 + (a2/4.0)*f3*f)
    df = -(1.0/3.0) * r2 / V
    d2f = (5.0/9.0) * r2 / (V * V)
    poly = f + a1*f2 + a2*f3
    dpoly = 1.0 + 2.0*a1*f + 3.0*a2*f2
    c = -9.0 * B0 * V0
    return E, c * poly * df, c * (dpoly * df * df + poly * d2f)

def vinet_vec(V, E0, V0, K0, Kp):
    x = (V / V0)**(1.0/3.0); eta = 1.5 * (Kp - 1.0); omx = 1.0 - x
    ex = np.exp(np.clip(eta * omx, -50.0, 50.0))
    E = E0 + (9.0 * K0 * V0 / (eta*eta)) * (1.0 + (eta*omx - 1.0) * ex)
    P = 3.0 * K0 * (omx / (x*x)) * ex
    dPdx = 3.0 * K0 * ex * ((x - 2.0) / (x*x*x) - eta * omx / (x*x))
    return E, P, dPdx * (x / (3.0 * V))

def gamma_vec(V, V0, g0, ginf, beta):
    x = V / V0; xb = x**beta; dg = g0 - ginf
    return ginf + dg * xb, -ginf * np.log(x) + (dg / beta) * (1.0 - xb), dg * beta * xb / V

def newton_vec(P_dP_fn, P, T, V0, V_min=2.0, V_max=None):
    """Stateless, deterministic Newton-Raphson volume solver (zero mutable global cache)."""
    P = np.asarray(P, dtype=float); T = np.asarray(T, dtype=float)
    if V_max is None: V_max = V0 * 1.85
    V = np.clip(V0 * 0.92 * (1.0 + np.maximum(P, 0.0) / 35.0)**(-0.24), V_min * 1.05, V_max * 0.95)
    for _ in range(25):
        pv, dp = P_dP_fn(V, T)
        diff = pv - P
        if np.all(np.abs(diff) < 1e-11 * np.maximum(1.0, np.abs(P))) and np.all(dp < -1e-12):
            return V, True
        bad_dp = dp >= -1e-12
        if np.any(bad_dp):
            V = np.where(bad_dp, np.maximum(V_min * 1.02, 0.82 * V), V)
            continue
        step = diff / dp
        V_new = V - np.clip(step, -0.35 * V, 0.35 * V)
        V_new = np.where(V_new <= V_min, 0.5*(V + V_min), V_new)
        V_new = np.where(V_new >= V_max, 0.5*(V + V_max), V_new)
        V = V_new
    pv, dp = P_dP_fn(V, T)
    ok = bool(np.all(np.abs(pv - P) < 1e-8 * np.maximum(1.0, np.abs(P))) and np.all(dp < -1e-12))
    return V, ok

class SolidPhase:
    def __init__(self, bm4, th0, g0, ginf, beta, a_anh=0.0, m_anh=1.0, dE=0.0):
        self.bm4 = bm4.copy(); self.bm4[0] += dE
        self.V0 = bm4[1]; self.th0 = th0
        self.g0 = g0; self.ginf = ginf; self.beta = beta
        self.a_anh = a_anh; self.m_anh = m_anh

    def F_P_S_U_vec(self, V, T):
        V = np.asarray(V, dtype=float); T = np.asarray(T, dtype=float)
        Ec, Pc, _ = bm4_vec(V, self.bm4)
        g, lnr, _ = gamma_vec(V, self.V0, self.g0, self.ginf, self.beta)
        th = self.th0 * np.exp(lnr)
        T_safe = np.maximum(T, 1e-6)
        x = th / T_safe; D3 = debye3_vec(x)
        ln1m = np.where(x < 50.0, np.log(-np.expm1(-np.minimum(x, 50.0))), 0.0)
        zpe = (9.0/8.0) * N_ATOM * R_GAS * th
        F_vib = np.where(T < 1e-6, zpe, zpe + N_ATOM * R_GAS * T_safe * (3.0*ln1m - D3))
        E_vib = np.where(T < 1e-6, zpe, zpe + 3.0 * N_ATOM * R_GAS * T_safe * D3)
        S_vib = np.where(T < 1e-6, 0.0, (E_vib - F_vib) / T_safe)
        P_vib = (g / V) * E_vib
        if self.a_anh != 0.0:
            c = 1.5 * N_ATOM * R_GAS * self.a_anh * ((V / self.V0)**self.m_anh)
            F_anh = -c * T * T; S_anh = 2.0 * c * T; E_anh = c * T * T
            P_anh = (self.m_anh * c / V) * T * T
        else:
            F_anh = S_anh = E_anh = P_anh = 0.0
        return Ec + F_vib + F_anh, Pc + P_vib + P_anh, S_vib + S_anh, Ec + E_vib + E_anh

    def P_dP_vec(self, V, T):
        _, Pc, dPc = bm4_vec(V, self.bm4)
        g, lnr, dgdV = gamma_vec(V, self.V0, self.g0, self.ginf, self.beta)
        th = self.th0 * np.exp(lnr); dthdV = -g * th / V
        T_safe = np.maximum(T, 1e-6); x = th / T_safe; D3 = debye3_vec(x)
        zpe = (9.0/8.0) * N_ATOM * R_GAS * th
        E_vib = np.where(T < 1e-6, zpe, zpe + 3.0 * N_ATOM * R_GAS * T_safe * D3)
        x_c = np.clip(x, 1e-4, 50.0)
        dD3dx = np.where(x < 1e-4, -0.375, np.where(x < 50.0, 3.0/np.expm1(x_c) - 3.0*D3/x_c, -3.0*D3/x_c))
        dEv_dth = np.where(T < 1e-6, (9.0/8.0)*N_ATOM*R_GAS, N_ATOM*R_GAS*(9.0/8.0 + 3.0*dD3dx))
        P_vib = (g / V) * E_vib
        dPv = ((dgdV * V - g) / (V * V)) * E_vib + (g / V) * dEv_dth * dthdV
        if self.a_anh != 0.0:
            c = 1.5 * N_ATOM * R_GAS * self.a_anh * ((V / self.V0)**self.m_anh)
            P_anh = (self.m_anh * c / V) * T * T; dPa = P_anh * (self.m_anh - 1.0) / V
        else:
            P_anh = dPa = 0.0
        return Pc + P_vib + P_anh, dPc + dPv + dPa

    def G_V_S_U_vec(self, P, T):
        V, ok = newton_vec(self.P_dP_vec, P, T, self.V0)
        if not ok: return None
        F, _, S, U = self.F_P_S_U_vec(V, T)
        return F + P * V, V, S, U

    def G_V_S_U(self, P, T):
        res = self.G_V_S_U_vec(np.array([P]), np.array([T]))
        if res is None: raise ValueError(f"Solid Newton fail P={P}, T={T}")
        return float(res[0][0]), float(res[1][0]), float(res[2][0]), float(res[3][0])

class LiquidPhase:
    def __init__(self, F0, V0, K0, Kp, S0, Cv0_ratio, g0, ginf, beta=1.5, c_el=0.0, m_el=0.5, c_RT=0.0, m_RT=0.5):
        self.F0 = F0; self.V0 = V0; self.K0 = K0; self.Kp = Kp
        self.S0 = S0; self.Cv0 = Cv0_ratio * 3.0 * N_ATOM * R_GAS
        self.g0 = g0; self.ginf = ginf; self.beta = beta
        self.c_el = c_el; self.m_el = m_el; self.c_RT = c_RT; self.m_RT = m_RT

    def F_P_S_U_vec(self, V, T):
        dT = T - T_REF_L
        Fref, Pref, _ = vinet_vec(V, self.F0, self.V0, self.K0, self.Kp)
        g, lnr, _ = gamma_vec(V, self.V0, self.g0, self.ginf, self.beta)
        F_th = -self.S0 * dT - self.Cv0 * (T * np.log(T / T_REF_L) - dT) + self.Cv0 * dT * lnr
        S_th = self.S0 + self.Cv0 * np.log(T / T_REF_L) - self.Cv0 * lnr
        P_th = (g / V) * self.Cv0 * dT
        vr = (V / self.V0)**self.m_el
        F_el = -0.5 * self.c_el * vr * (dT * dT)
        S_el = self.c_el * vr * dT
        P_el = 0.5 * self.c_el * self.m_el * vr / V * (dT * dT)
        if self.c_RT != 0.0:
            vrr = (V / self.V0)**self.m_RT; tr = T / T_REF_L
            hT = 2.5 * ((5.0/3.0)*T_REF_L*(tr**0.6 - 1.0) - dT)
            F_rt = self.c_RT * vrr * hT
            S_rt = -2.5 * self.c_RT * vrr * (tr**(-0.4) - 1.0)
            P_rt = -self.c_RT * self.m_RT * vrr / V * hT
        else:
            F_rt = S_rt = P_rt = 0.0
        F = Fref + F_th + F_el + F_rt; P = Pref + P_th + P_el + P_rt; S = S_th + S_el + S_rt
        return F, P, S, F + T * S

    def P_dP_vec(self, V, T):
        dT = T - T_REF_L
        _, Pref, dPref = vinet_vec(V, self.F0, self.V0, self.K0, self.Kp)
        g, _, dgdV = gamma_vec(V, self.V0, self.g0, self.ginf, self.beta)
        P_th = (g / V) * self.Cv0 * dT
        dP_th = ((dgdV * V - g) / (V * V)) * self.Cv0 * dT
        vr = (V / self.V0)**self.m_el
        P_el = 0.5 * self.c_el * self.m_el * vr / V * (dT * dT)
        dP_el = P_el * (self.m_el - 1.0) / V
        if self.c_RT != 0.0:
            vrr = (V / self.V0)**self.m_RT; tr = T / T_REF_L
            hT = 2.5 * ((5.0/3.0)*T_REF_L*(tr**0.6 - 1.0) - dT)
            P_rt = -self.c_RT * self.m_RT * vrr / V * hT
            dP_rt = P_rt * (self.m_RT - 1.0) / V
        else:
            P_rt = dP_rt = 0.0
        return Pref + P_th + P_el + P_rt, dPref + dP_th + dP_el + dP_rt

    def G_V_S_U_vec(self, P, T):
        V, ok = newton_vec(self.P_dP_vec, P, T, self.V0)
        if not ok: return None
        F, _, S, U = self.F_P_S_U_vec(V, T)
        return F + P * V, V, S, U

    def G_V_S_U(self, P, T):
        res = self.G_V_S_U_vec(np.array([P]), np.array([T]))
        if res is None: raise ValueError(f"Liquid Newton fail P={P}, T={T}")
        return float(res[0][0]), float(res[1][0]), float(res[2][0]), float(res[3][0])

# ==============================================================================
# MODULE-LEVEL CALIBRATION (NEEDED FOR PICKLE/FORK WORKERS)
# ==============================================================================
def _fit_bm4_afqmc(tab, E_ref_ha):
    V = tab[:, 0] * A3_TO_CM3
    E = (tab[:, 1] + tab[:, 2] - E_ref_ha) * HA_TO_KJMOL
    sig = tab[:, 3] * HA_TO_KJMOL
    p0 = np.array([E.min(), 11.0, 165.0, 4.1, -0.2])
    r = minimize(lambda p: float(np.sum(((bm4_vec(V, p)[0] - E) / sig)**2)), p0,
                 method='Nelder-Mead', options={'maxiter': 15000, 'xatol': 1e-10, 'fatol': 1e-10})
    r = minimize(lambda p: float(np.sum(((bm4_vec(V, p)[0] - E) / sig)**2)), r.x, method='BFGS')
    rms_mha = math.sqrt(float(np.mean((bm4_vec(V, r.x)[0] - E)**2))) / HA_TO_KJMOL * 1000.0
    return r.x, rms_mha

_p_b1_raw, _ = _fit_bm4_afqmc(AFQMC_B1_TABLE1, 0.0)
E_B1_MIN_HA = _p_b1_raw[0] / HA_TO_KJMOL
P_BM4_B1, RMS_B1 = _fit_bm4_afqmc(AFQMC_B1_TABLE1, E_B1_MIN_HA)
P_BM4_B2, RMS_B2 = _fit_bm4_afqmc(AFQMC_B2_TABLE1, E_B1_MIN_HA)

_res_g = minimize(
    lambda p: float(np.sum((p[1] + (p[0] - p[1])*(BAUSCH_GAMMA_ISO[:,0]/P_BM4_B1[1])**p[2] - BAUSCH_GAMMA_ISO[:,1])**2)),
    [1.40, 0.65, 1.3], bounds=[(1.0, 2.0), (0.3, 1.2), (0.4, 5.0)]
)
G0_B1, GINF_B1, BETA_B1 = [float(x) for x in _res_g.x]
RMS_GAMMA = math.sqrt(_res_g.fun / len(BAUSCH_GAMMA_ISO))
TH0_B1 = brentq(lambda th: SolidPhase(P_BM4_B1, th, G0_B1, GINF_B1, BETA_B1).G_V_S_U(0.0, 298.15)[2]*1000.0 - 26.95, 650.0, 950.0)

# Exact 19-knot 1D cubic splines for B1 (depends only on scalar a_B1) and B1 principal Hugoniot T_H(P; a_B1)
_A_KNOTS = np.linspace(0.0, 3.6, 19)
_B1_G_TAB = np.zeros((len(_A_KNOTS), len(Q_B1_P)))
_B1_V_TAB = np.zeros((len(_A_KNOTS), len(Q_B1_P)))
_B1_S_TAB = np.zeros((len(_A_KNOTS), len(Q_B1_P)))
_B1_U_TAB = np.zeros((len(_A_KNOTS), len(Q_B1_P)))
_TH_B1_TAB = np.zeros((len(_A_KNOTS), len(HUG_P_NODES)))
for _ia, _ab in enumerate(_A_KNOTS):
    _b1 = SolidPhase(P_BM4_B1, TH0_B1, G0_B1, GINF_B1, BETA_B1, a_anh=_ab*1e-5, m_anh=1.0)
    _, _v0, _, _u0 = _b1.G_V_S_U(0.0, 300.0)
    for _ip, _P in enumerate(HUG_P_NODES):
        _TH_B1_TAB[_ia, _ip] = brentq(
            lambda T: (_b1.G_V_S_U(_P, T)[3] - _u0) - 0.5*_P*(_v0 - _b1.G_V_S_U(_P, T)[1]),
            3000.0, 18000.0, xtol=1e-7)
    _qt = np.concatenate([[300.0], B1_MELT_T, SOLID_BND_T, _TH_B1_TAB[_ia]])
    _G, _V, _S, _U = _b1.G_V_S_U_vec(Q_B1_P, _qt)
    _B1_G_TAB[_ia], _B1_V_TAB[_ia], _B1_S_TAB[_ia], _B1_U_TAB[_ia] = _G, _V, _S, _U

CS_B1_G = CubicSpline(_A_KNOTS, _B1_G_TAB, axis=0)
CS_B1_V = CubicSpline(_A_KNOTS, _B1_V_TAB, axis=0)
CS_B1_S = CubicSpline(_A_KNOTS, _B1_S_TAB, axis=0)
CS_B1_U = CubicSpline(_A_KNOTS, _B1_U_TAB, axis=0)
CS_TH   = CubicSpline(_A_KNOTS, _TH_B1_TAB, axis=0)

# Fixed constant (stateless!) initial guess for B2 Newton to accelerate convergence without path dependence
_b2_nom = SolidPhase(P_BM4_B2, 685.0, 1.20, 1.05, 2.5)
V_B2_INIT = _b2_nom.G_V_S_U_vec(Q_B2_P, np.concatenate([B2_MELT_T, HANSEN_BND_T, SOLID_BND_T, CS_TH(0.5)]))[1]

def make_phases(theta, c_RT=0.0):
    dE = theta[0]; th0_b2 = theta[1]*100.0; ginf_b2 = theta[2]; a_b1 = theta[3]*1e-5
    b1 = SolidPhase(P_BM4_B1, TH0_B1, G0_B1, GINF_B1, BETA_B1, a_anh=a_b1, m_anh=1.0)
    b2 = SolidPhase(P_BM4_B2, th0_b2, ginf_b2 + 0.15, ginf_b2, 2.5, a_anh=0.0, m_anh=1.0, dE=dE)
    liq = LiquidPhase(theta[4]*100.0, theta[5]*10.0, theta[6]*30.0, theta[7]*5.0,
                      theta[8]*0.1, theta[9], theta[10], theta[11], 1.5, c_el=theta[12]*1e-6, m_el=0.5, c_RT=c_RT)
    return b1, b2, liq

# ==============================================================================
# EXACT NON-SPLINE LOG-POSTERIOR (AUDIT) & FAST BATCH LOG-POSTERIOR + CONSTRAINTS
# ==============================================================================
def eval_lp_exact_parts(theta, regime, use_priors=True, use_solid_bounds=True,
                        b2_sig_override=None, hansen_sig_override=None, c_RT=0.0, bounds_override=None):
    """Pure non-spline reference evaluation returning itemized log-posterior components."""
    bounds = get_bounds(regime) if bounds_override is None else bounds_override
    for v, (lo, hi) in zip(theta, bounds):
        if v < lo - 1e-9 or v > hi + 1e-9:
            return None
    dE, th2s, gb2, ab1 = theta[0], theta[1], theta[2], theta[3]
    cvr, g0L, giL = theta[9], theta[10], theta[11]
    t0 = theta[13] if regime in ('IIIa', 'IIIb') else 0.0

    lp_prior = 0.0
    if use_priors:
        lp_prior = -0.5 * ((dE / 1.8)**2 + ((th2s - 6.85) / 0.22)**2 + ((gb2 - 1.05) / 0.10)**2
                           + ((cvr - 1.0) / 0.22)**2 + ((g0L - 0.80) / 0.45)**2 + ((giL - 0.65) / 0.30)**2)
        if regime == 'IIIb':
            lp_prior += -0.5 * ((ab1 - 1.8) / 0.5)**2

    b1, b2, liq = make_phases(theta, c_RT=c_RT)
    _, v0_a, _, u0_a = b1.G_V_S_U(0.0, 300.0)
    T_hug = np.array([brentq(lambda T: (b1.G_V_S_U(P, T)[3] - u0_a) - 0.5*P*(v0_a - b1.G_V_S_U(P, T)[1]),
                             3000.0, 18000.0, xtol=1e-7) for P in HUG_P_NODES])
    r1 = b1.G_V_S_U_vec(Q_B1_P, np.concatenate([[300.0], B1_MELT_T, SOLID_BND_T, T_hug]))
    r2 = b2.G_V_S_U_vec(Q_B2_P, np.concatenate([B2_MELT_T, HANSEN_BND_T, SOLID_BND_T, T_hug]))
    rl = liq.G_V_S_U_vec(Q_LIQ_P, Q_LIQ_T)
    if r1 is None or r2 is None or rl is None: return None

    b2_s = B2_MELT_S if b2_sig_override is None else b2_sig_override
    hb_s = HANSEN_BND_S if hansen_sig_override is None else hansen_sig_override

    dS1 = rl[2][:18] - r1[2][1:19]; dV1 = rl[1][:18] - r1[1][1:19]
    if np.any(dS1 <= 1e-4) or np.any(dV1 <= 0.0): return None
    lp_b1m = -0.5 * float(np.sum(((rl[0][:18] - r1[0][1:19]) / (dS1 * B1_MELT_S))**2))

    dS2 = rl[2][18:24] - r2[2][:6]; dV2 = rl[1][18:24] - r2[1][:6]
    if np.any(dS2 <= 1e-4) or np.any(dV2 <= 0.0): return None
    lp_b2m = -0.5 * float(np.sum(((rl[0][18:24] - r2[0][:6]) / (dS2 * b2_s))**2))

    dSh = rl[2][24:26] - r2[2][6:8]
    if np.any(dSh <= 1e-4): return None
    lp_hb = float(np.sum(log_ndtr(HANSEN_BND_SGN * (rl[0][24:26] - r2[0][6:8]) / (dSh * hb_s))))

    VL_h, UL_h = rl[1][26:29], rl[3][26:29]
    dE_rh = (UL_h - r1[3][0]) - 0.5 * LIQ_HUG_P * (r1[1][0] - VL_h)
    Cv_eff = liq.Cv0 + liq.c_el * ((VL_h / liq.V0)**liq.m_el) * (LIQ_HUG_T - T_REF_L)
    if c_RT != 0.0: Cv_eff = Cv_eff + c_RT * ((VL_h / liq.V0)**0.5) * ((LIQ_HUG_T / T_REF_L)**(-0.4))
    if np.any(Cv_eff <= 0.01): return None
    lp_lh = -0.5 * float(np.sum((dE_rh / (Cv_eff * LIQ_HUG_S))**2))
    lp_lr = -0.5 * float(np.sum(((M_MGO / rl[1][29:31] - LIQ_RHO_R) / LIQ_RHO_S)**2))

    dVs = r1[1][19:22] - r2[1][8:11]
    if np.any(dVs <= 1e-4): return None
    lp_sb = float(np.sum(log_ndtr(SOLID_BND_SGN * (r2[0][8:11] - r1[0][19:22]) / (dVs * SOLID_BND_S)))) if use_solid_bounds else 0.0

    lp_sh = 0.0
    if regime in ('II', 'IIIa', 'IIIb'):
        dG_h = r2[0][11:17] - r1[0][22:28]
        V1_h = r1[1][22:28]; V2_h = r2[1][11:17]
        idx = np.where(dG_h[:-1] * dG_h[1:] <= 0)[0]
        if len(idx) > 0:
            i = idx[0]; frac = -dG_h[i] / (dG_h[i+1] - dG_h[i])
            P_H12 = HUG_P_NODES[i] + frac * 40.0
            V1_c = V1_h[i] + frac*(V1_h[i+1] - V1_h[i]); V2_c = V2_h[i] + frac*(V2_h[i+1] - V2_h[i])
        elif dG_h[0] < 0:
            sl = (dG_h[1] - dG_h[0]) / 40.0
            if sl >= -1e-6: return None
            P_H12 = HUG_P_NODES[0] - dG_h[0] / sl; V1_c, V2_c = V1_h[0], V2_h[0]
        else:
            sl = (dG_h[-1] - dG_h[-2]) / 40.0
            if sl >= -1e-6: return None
            P_H12 = HUG_P_NODES[-1] - dG_h[-1] / sl; V1_c, V2_c = V1_h[-1], V2_h[-1]
        if V1_c <= V2_c: return None
        V_lm = (V1_c - V2_c) / math.log(V1_c / V2_c)
        A_bm = ((2.0/3.0) * math.log(2.0) * V_lm) / (V1_c - V2_c) - (2.0/3.0)
        P_onset = P_H12 - A_bm * t0
        lp_sh += float(log_ndtr((P_onset - 295.0) / 20.0)) + float(log_ndtr((343.0 - P_onset) / 20.0))
        lp_sh -= 0.5 * ((P_onset - 320.0) / 20.0)**2
        if regime in ('IIIa', 'IIIb'):
            lp_sh += float(log_ndtr((425.0 - P_H12) / 20.0))

    tot = lp_prior + lp_b1m + lp_b2m + lp_hb + lp_lh + lp_lr + lp_sb + lp_sh
    return {
        'tot': tot, 'prior': lp_prior, 'b1m': lp_b1m, 'b2m': lp_b2m,
        'hb': lp_hb, 'lh': lp_lh, 'lr': lp_lr, 'sb': lp_sb, 'sh': lp_sh,
        'melt_hug': lp_b1m + lp_b2m + lp_hb + lp_lh + lp_lr
    }

def eval_lp_and_cons_batch(thetas, regime, use_priors=True, use_solid_bounds=True,
                           b2_sig_override=None, hansen_sig_override=None, c_RT=0.0,
                           bounds_override=None, soft_penalty=False, return_cons=False):
    """
    Stateless, vectorized log-posterior (and optional 21 smooth inequality constraints) for shape (W, D).
    Matches eval_lp_exact_parts to ~1e-11 (or ~1e-7 for high-a_B1 Hugoniot interpolation).
    """
    thetas = np.atleast_2d(np.asarray(thetas, dtype=float))
    W, D = thetas.shape
    bounds = get_bounds(regime) if bounds_override is None else bounds_override
    lo = np.array([b[0] for b in bounds]); hi = np.array([b[1] for b in bounds])

    if not soft_penalty and not return_cons:
        in_b = np.all((thetas >= lo) & (thetas <= hi), axis=1)
        out_lp = np.full(W, -np.inf)
        if not np.any(in_b): return out_lp
        idx_ok = np.where(in_b)[0]
        th = thetas[idx_ok]
        pen = np.zeros(len(idx_ok))
    else:
        idx_ok = np.arange(W)
        pen = 1e4 * np.sum(np.maximum(0.0, lo[None, :] - thetas)**2 + np.maximum(0.0, thetas - hi[None, :])**2, axis=1) if soft_penalty else np.zeros(W)
        th = np.clip(thetas, lo[None, :], hi[None, :])
        if return_cons:
            th[:, 0] = thetas[:, 0]
            th[:, 4] = thetas[:, 4]
        out_lp = np.full(W, -1e6)

    M = len(idx_ok)
    dE   = th[:, 0]; th2s = th[:, 1]; gb2  = th[:, 2]; ab1  = th[:, 3]
    F0L  = th[:, 4] * 100.0; V0L  = th[:, 5] * 10.0; K0L  = th[:, 6] * 30.0; KpL  = th[:, 7] * 5.0
    S0L  = th[:, 8] * 0.1;   cvr  = th[:, 9];        g0L  = th[:, 10];       giL  = th[:, 11]
    cel  = th[:, 12] * 1e-6; t0_s = th[:, 13] if D == 14 else np.zeros(M)

    lp = np.zeros(M)
    if use_priors:
        lp = -0.5 * ((dE / 1.8)**2 + ((th2s - 6.85) / 0.22)**2 + ((gb2 - 1.05) / 0.10)**2
                     + ((cvr - 1.0) / 0.22)**2 + ((g0L - 0.80) / 0.45)**2 + ((giL - 0.65) / 0.30)**2)
        if regime == 'IIIb':
            lp = lp - 0.5 * ((ab1 - 1.8) / 0.5)**2

    G1 = CS_B1_G(ab1); V1 = CS_B1_V(ab1); S1 = CS_B1_S(ab1); U1 = CS_B1_U(ab1)
    T_hug = CS_TH(ab1)

    # B2 (M, 17)
    P2 = Q_B2_P[None, :]
    T2 = np.concatenate([
        np.broadcast_to(B2_MELT_T, (M, 6)),
        np.broadcast_to(HANSEN_BND_T, (M, 2)),
        np.broadcast_to(SOLID_BND_T, (M, 3)),
        T_hug
    ], axis=1)
    V2 = np.broadcast_to(V_B2_INIT, (M, 17)).copy()
    V0_2, B0_2, Bp_2, a2_2, E0_2 = P_BM4_B2[1], P_BM4_B2[2], P_BM4_B2[3], P_BM4_B2[4], P_BM4_B2[0]
    a1_2 = 1.5*(Bp_2 - 4.0); c_bm2 = -9.0*B0_2*V0_2
    th0_2 = (th2s * 100.0)[:, None]; ginf_2 = gb2[:, None]
    dg_2 = 0.15; beta_2 = 2.5; V_min2 = 2.0; V_max2 = V0_2 * 1.85
    tol2 = 1e-11 * np.maximum(1.0, np.abs(P2))
    for _ in range(16):
        r = (V0_2/V2)**(1.0/3.0); r2 = r*r; f = 0.5*(r2-1.0); f2 = f*f; f3 = f2*f
        df = -(1.0/3.0)*r2/V2; d2f = (5.0/9.0)*r2/(V2*V2)
        poly = f + a1_2*f2 + a2_2*f3; dpoly = 1.0 + 2.0*a1_2*f + 3.0*a2_2*f2
        Pc = c_bm2*poly*df; dPc = c_bm2*(dpoly*df*df + poly*d2f)
        xv = V2/V0_2; xb = xv**beta_2
        gv = ginf_2 + dg_2*xb; lnr = -ginf_2*np.log(xv) + (dg_2/beta_2)*(1.0-xb)
        dgdV = dg_2*beta_2*xb/V2
        th_v = th0_2*np.exp(lnr); dthdV = -gv*th_v/V2
        xd = th_v/T2; D3 = debye3_vec(xd)
        zpe = (9.0/8.0)*N_ATOM*R_GAS*th_v
        Ev = zpe + 3.0*N_ATOM*R_GAS*T2*D3
        xc = np.clip(xd, 1e-4, 50.0)
        dD3dx = np.where(xd < 1e-4, -0.375, np.where(xd < 50.0, 3.0/np.expm1(xc) - 3.0*D3/xc, -3.0*D3/xc))
        dEv_dth = N_ATOM*R_GAS*(9.0/8.0 + 3.0*dD3dx)
        Pv = (gv/V2)*Ev; dPv = ((dgdV*V2 - gv)/(V2*V2))*Ev + (gv/V2)*dEv_dth*dthdV
        pv = Pc + Pv; dp = dPc + dPv; diff = pv - P2
        if np.max(np.abs(diff) - tol2) <= 0.0 and np.max(dp) < -1e-12: break
        bad = dp >= -1e-12
        step = np.where(bad, 0.0, diff / np.where(bad, -1.0, dp))
        V_new = np.where(bad, np.maximum(V_min2*1.02, 0.82*V2), V2 - np.clip(step, -0.35*V2, 0.35*V2))
        V_new = np.where(V_new <= V_min2, 0.5*(V2 + V_min2), V_new)
        V_new = np.where(V_new >= V_max2, 0.5*(V2 + V_max2), V_new)
        V2 = V_new
    ok2 = np.all((np.abs(diff) < 1e-6 * np.maximum(1.0, np.abs(P2))) & (dp < -1e-12), axis=1)
    r = (V0_2/V2)**(1.0/3.0); r2 = r*r; f = 0.5*(r2-1.0); f2 = f*f; f3 = f2*f
    Ec2 = (E0_2 + dE[:, None]) + 9.0*B0_2*V0_2*(0.5*f2 + (a1_2/3.0)*f3 + (a2_2/4.0)*f3*f)
    xv = V2/V0_2; xb = xv**beta_2; lnr = -ginf_2*np.log(xv) + (dg_2/beta_2)*(1.0-xb)
    th_v = th0_2*np.exp(lnr); xd = th_v/T2; D3 = debye3_vec(xd)
    ln1m = np.where(xd < 50.0, np.log(-np.expm1(-np.minimum(xd, 50.0))), 0.0)
    zpe = (9.0/8.0)*N_ATOM*R_GAS*th_v
    Fv2 = zpe + N_ATOM*R_GAS*T2*(3.0*ln1m - D3); Ev2 = zpe + 3.0*N_ATOM*R_GAS*T2*D3
    S2 = (Ev2 - Fv2)/T2; G2 = Ec2 + Fv2 + P2*V2

    # Liquid (M, 31)
    PL = Q_LIQ_P[None, :]; TL = Q_LIQ_T[None, :]
    dTL = TL - T_REF_L; lnTL = np.log(TL / T_REF_L)
    V0L_c = V0L[:, None]; K0L_c = K0L[:, None]; KpL_c = KpL[:, None]
    F0L_c = F0L[:, None]; S0L_c = S0L[:, None]
    Cv0_c = (cvr * 3.0 * N_ATOM * R_GAS)[:, None]
    g0L_c = g0L[:, None]; giL_c = giL[:, None]; dgL_c = g0L_c - giL_c
    cel_c = cel[:, None]; eta_c = 1.5*(KpL_c - 1.0)
    V_minL = 2.0; V_maxL = V0L_c * 1.85
    VL = np.clip(V0L_c * 0.92 * (1.0 + np.maximum(PL, 0.0)/35.0)**(-0.24), V_minL*1.05, V_maxL*0.95)
    tolL = 1e-11 * np.maximum(1.0, np.abs(PL))
    if c_RT != 0.0:
        trL = TL / T_REF_L
        hTL = 2.5*((5.0/3.0)*T_REF_L*(trL**0.6 - 1.0) - dTL)
        srtL = -2.5*c_RT*(trL**(-0.4) - 1.0)
    for _ in range(25):
        xv = VL/V0L_c; x13 = xv**(1.0/3.0); omx = 1.0 - x13
        ex = np.exp(np.clip(eta_c*omx, -50.0, 50.0)); x2 = x13*x13
        Pref = 3.0*K0L_c*(omx/x2)*ex
        dPdx = 3.0*K0L_c*ex*((x13-2.0)/(x2*x13) - eta_c*omx/x2)
        dPref = dPdx*(x13/(3.0*VL))
        xb = xv**1.5; gv = giL_c + dgL_c*xb; dgdV = dgL_c*1.5*xb/VL
        Pth = (gv/VL)*Cv0_c*dTL; dPth = ((dgdV*VL - gv)/(VL*VL))*Cv0_c*dTL
        vr = np.sqrt(xv); Pel = 0.5*cel_c*0.5*vr/VL*(dTL*dTL); dPel = Pel*(-0.5)/VL
        if c_RT != 0.0:
            Prt = -c_RT*0.5*vr/VL*hTL; dPrt = Prt*(-0.5)/VL
        else:
            Prt = dPrt = 0.0
        pv = Pref + Pth + Pel + Prt; dp = dPref + dPth + dPel + dPrt; diff = pv - PL
        if np.max(np.abs(diff) - tolL) <= 0.0 and np.max(dp) < -1e-12: break
        bad = dp >= -1e-12
        step = np.where(bad, 0.0, diff / np.where(bad, -1.0, dp))
        V_new = np.where(bad, np.maximum(V_minL*1.02, 0.82*VL), VL - np.clip(step, -0.35*VL, 0.35*VL))
        V_new = np.where(V_new <= V_minL, 0.5*(VL + V_minL), V_new)
        V_new = np.where(V_new >= V_maxL, 0.5*(VL + V_maxL), V_new)
        VL = V_new
    okL = np.all((np.abs(diff) < 1e-6 * np.maximum(1.0, np.abs(PL))) & (dp < -1e-12), axis=1)
    ok = ok2 & okL
    xv = VL/V0L_c; x13 = xv**(1.0/3.0); omx = 1.0 - x13
    ex = np.exp(np.clip(eta_c*omx, -50.0, 50.0))
    Fref = F0L_c + (9.0*K0L_c*V0L_c/(eta_c*eta_c))*(1.0 + (eta_c*omx - 1.0)*ex)
    xb = xv**1.5; lnr = -giL_c*np.log(xv) + (dgL_c/1.5)*(1.0-xb)
    Fth = -S0L_c*dTL - Cv0_c*(TL*lnTL - dTL) + Cv0_c*dTL*lnr
    Sth = S0L_c + Cv0_c*lnTL - Cv0_c*lnr
    vr = np.sqrt(xv); Fel = -0.5*cel_c*vr*(dTL*dTL); Sel = cel_c*vr*dTL
    if c_RT != 0.0:
        Frt = c_RT*vr*hTL; Srt = vr*srtL
    else:
        Frt = Srt = 0.0
    FL = Fref + Fth + Fel + Frt; SL = Sth + Sel + Srt; UL = FL + TL*SL; GL = FL + PL*VL

    b2_s = B2_MELT_S if b2_sig_override is None else b2_sig_override
    hb_s = HANSEN_BND_S if hansen_sig_override is None else hansen_sig_override

    V0_amb = V1[:, 0:1]; U0_amb = U1[:, 0:1]
    dS1 = SL[:, :18] - S1[:, 1:19]; dV1 = VL[:, :18] - V1[:, 1:19]
    if soft_penalty:
        v1_def = np.maximum(0.0, 2e-4 - dV1); s1_def = np.maximum(0.0, 2e-4 - dS1)
        pen += 1e6*(np.sum(v1_def**2, axis=1) + np.sum(s1_def**2, axis=1)) + 1e3*(np.sum(v1_def, axis=1) + np.sum(s1_def, axis=1))
        dS1_s = np.maximum(dS1, 2e-4)
    elif return_cons:
        dS1_s = np.maximum(dS1, 1e-4)
    else:
        ok &= np.all((dS1 > 1e-4) & (dV1 > 0.0), axis=1)
        dS1_s = np.where(dS1 > 1e-4, dS1, 1.0)
    lp -= 0.5 * np.sum(((GL[:, :18] - G1[:, 1:19]) / (dS1_s * B1_MELT_S[None, :]))**2, axis=1)

    dS2 = SL[:, 18:24] - S2[:, :6]; dV2 = VL[:, 18:24] - V2[:, :6]
    if soft_penalty:
        v2_def = np.maximum(0.0, 2e-4 - dV2); s2_def = np.maximum(0.0, 2e-4 - dS2)
        pen += 1e6*(np.sum(v2_def**2, axis=1) + np.sum(s2_def**2, axis=1)) + 1e3*(np.sum(v2_def, axis=1) + np.sum(s2_def, axis=1))
        dS2_s = np.maximum(dS2, 2e-4)
    elif return_cons:
        dS2_s = np.maximum(dS2, 1e-4)
    else:
        ok &= np.all((dS2 > 1e-4) & (dV2 > 0.0), axis=1)
        dS2_s = np.where(dS2 > 1e-4, dS2, 1.0)
    lp -= 0.5 * np.sum(((GL[:, 18:24] - G2[:, :6]) / (dS2_s * b2_s[None, :]))**2, axis=1)

    dSh = SL[:, 24:26] - S2[:, 6:8]
    if soft_penalty:
        sh_def = np.maximum(0.0, 2e-4 - dSh)
        pen += 1e6*np.sum(sh_def**2, axis=1) + 1e3*np.sum(sh_def, axis=1)
        dSh_s = np.maximum(dSh, 2e-4)
    elif return_cons:
        dSh_s = np.maximum(dSh, 1e-4)
    else:
        ok &= np.all(dSh > 1e-4, axis=1)
        dSh_s = np.where(dSh > 1e-4, dSh, 1.0)
    lp += np.sum(log_ndtr(HANSEN_BND_SGN[None, :] * (GL[:, 24:26] - G2[:, 6:8]) / (dSh_s * hb_s[None, :])), axis=1)

    VL_h = VL[:, 26:29]; UL_h = UL[:, 26:29]
    dE_rh = (UL_h - U0_amb) - 0.5 * LIQ_HUG_P[None, :] * (V0_amb - VL_h)
    Cv_eff = Cv0_c + cel_c * np.sqrt(VL_h / V0L_c) * (LIQ_HUG_T[None, :] - T_REF_L)
    if c_RT != 0.0:
        Cv_eff = Cv_eff + c_RT * np.sqrt(VL_h / V0L_c) * ((LIQ_HUG_T[None, :] / T_REF_L)**(-0.4))
    if soft_penalty:
        pen += 1e4 * np.sum(np.maximum(0.0, 0.015 - Cv_eff)**2, axis=1)
        Cv_s = np.maximum(Cv_eff, 0.015)
    elif return_cons:
        Cv_s = np.maximum(Cv_eff, 0.01)
    else:
        ok &= np.all(Cv_eff > 0.01, axis=1)
        Cv_s = np.where(Cv_eff > 0.01, Cv_eff, 1.0)
    lp -= 0.5 * np.sum((dE_rh / (Cv_s * LIQ_HUG_S[None, :]))**2, axis=1)
    lp -= 0.5 * np.sum(((M_MGO / VL[:, 29:31] - LIQ_RHO_R[None, :]) / LIQ_RHO_S[None, :])**2, axis=1)

    dVs = V1[:, 19:22] - V2[:, 8:11]
    ok &= np.all(dVs > 1e-4, axis=1)
    if use_solid_bounds:
        lp += np.sum(log_ndtr(SOLID_BND_SGN[None, :] * (G2[:, 8:11] - G1[:, 19:22]) / (np.where(dVs > 1e-4, dVs, 1.0) * SOLID_BND_S[None, :])), axis=1)

    if regime in ('II', 'IIIa', 'IIIb'):
        dG_h = G2[:, 11:17] - G1[:, 22:28]
        V1_h = V1[:, 22:28]; V2_h = V2[:, 11:17]
        P_H12 = np.zeros(M); V1_c = np.zeros(M); V2_c = np.zeros(M)
        for m in range(M):
            if not ok[m]: continue
            dg = dG_h[m]
            idx = np.where(dg[:-1] * dg[1:] <= 0)[0]
            if len(idx) > 0:
                i = idx[0]; frac = -dg[i] / (dg[i+1] - dg[i])
                P_H12[m] = HUG_P_NODES[i] + frac * 40.0
                V1_c[m] = V1_h[m, i] + frac*(V1_h[m, i+1] - V1_h[m, i])
                V2_c[m] = V2_h[m, i] + frac*(V2_h[m, i+1] - V2_h[m, i])
            elif dg[0] < 0:
                sl = (dg[1] - dg[0]) / 40.0
                if sl >= -1e-6: ok[m] = False; continue
                P_H12[m] = HUG_P_NODES[0] - dg[0] / sl; V1_c[m] = V1_h[m, 0]; V2_c[m] = V2_h[m, 0]
            else:
                sl = (dg[-1] - dg[-2]) / 40.0
                if sl >= -1e-6: ok[m] = False; continue
                P_H12[m] = HUG_P_NODES[-1] - dg[-1] / sl; V1_c[m] = V1_h[m, -1]; V2_c[m] = V2_h[m, -1]
            if V1_c[m] <= V2_c[m]: ok[m] = False; continue
        v1_s = np.where(ok, V1_c, 6.0); v2_s = np.where(ok, V2_c, 5.5)
        V_lm = (v1_s - v2_s) / np.log(v1_s / v2_s)
        A_bm = ((2.0/3.0) * math.log(2.0) * V_lm) / (v1_s - v2_s) - (2.0/3.0)
        P_onset = P_H12 - A_bm * t0_s
        lp += log_ndtr((P_onset - 295.0) / 20.0) + log_ndtr((343.0 - P_onset) / 20.0)
        lp -= 0.5 * ((P_onset - 320.0) / 20.0)**2
        if regime in ('IIIa', 'IIIb'):
            lp += log_ndtr((425.0 - P_H12) / 20.0)

    if return_cons:
        cons = np.concatenate([
            dV2 - 1e-4, dV1[:, [0, 17]] - 1e-4,
            dS2 - 2e-4, dS1[:, [0, 17]] - 2e-4,
            dSh - 2e-4, Cv_eff - 0.015
        ], axis=1)
        return np.where(ok, lp, -1e6), np.where(ok[:, None], cons, -1.0), ok

    if soft_penalty:
        out_lp[idx_ok] = np.where(ok, lp - pen, -1e6 - pen)
    else:
        out_lp[idx_ok] = np.where(ok, lp, -np.inf)
    return out_lp

# ==============================================================================
# VECTORIZED & BULLETPROOF OBSERVABLES / TRIPLE-POINT EXTRACTOR
# ==============================================================================
def _solid_GVS_batch(P, T, bm4, th0, g0, ginf, beta, a_anh, dE, m_anh=1.0):
    P = np.asarray(P, dtype=float); T = np.asarray(T, dtype=float)
    E0, V0, B0, Bp, a2 = bm4[0], bm4[1], bm4[2], bm4[3], bm4[4]
    a1 = 1.5*(Bp - 4.0); c_bm = -9.0*B0*V0; dg = g0 - ginf
    V_min = 2.0; V_max = V0 * 1.85
    V = np.clip(V0 * 0.92 * (1.0 + np.maximum(P, 0.0)/35.0)**(-0.24), V_min*1.05, V_max*0.95)
    tol = 1e-10 * np.maximum(1.0, np.abs(P)); T_safe = np.maximum(T, 1e-6)
    for _ in range(22):
        r = (V0/V)**(1.0/3.0); r2 = r*r; f_s = 0.5*(r2-1.0); f2 = f_s*f_s; f3 = f2*f_s
        df = -(1.0/3.0)*r2/V; d2f = (5.0/9.0)*r2/(V*V)
        poly = f_s + a1*f2 + a2*f3; dpoly = 1.0 + 2.0*a1*f_s + 3.0*a2*f2
        Pc = c_bm*poly*df; dPc = c_bm*(dpoly*df*df + poly*d2f)
        xv = V/V0; xb = xv**beta
        gv = ginf + dg*xb; lnr = -ginf*np.log(xv) + (dg/beta)*(1.0-xb)
        dgdV = dg*beta*xb/V
        th_v = th0*np.exp(lnr); dthdV = -gv*th_v/V
        xd = th_v/T_safe; D3 = debye3_vec(xd)
        zpe = (9.0/8.0)*N_ATOM*R_GAS*th_v
        Ev = zpe + 3.0*N_ATOM*R_GAS*T_safe*D3
        xc = np.clip(xd, 1e-4, 50.0)
        dD3dx = np.where(xd < 1e-4, -0.375, np.where(xd < 50.0, 3.0/np.expm1(xc) - 3.0*D3/xc, -3.0*D3/xc))
        dEv_dth = N_ATOM*R_GAS*(9.0/8.0 + 3.0*dD3dx)
        Pv = (gv/V)*Ev; dPv = ((dgdV*V - gv)/(V*V))*Ev + (gv/V)*dEv_dth*dthdV
        c_anh = 1.5*N_ATOM*R_GAS*a_anh*((V/V0)**m_anh)
        P_anh = (m_anh*c_anh/V)*T*T; dPa = P_anh*(m_anh - 1.0)/V
        pv = Pc + Pv + P_anh; dp = dPc + dPv + dPa; diff = pv - P
        if np.max(np.abs(diff) - tol) <= 0.0 and np.max(dp) < -1e-12: break
        bad = dp >= -1e-12
        step = np.where(bad, 0.0, diff / np.where(bad, -1.0, dp))
        V_new = np.where(bad, np.maximum(V_min*1.02, 0.82*V), V - np.clip(step, -0.35*V, 0.35*V))
        V_new = np.where(V_new <= V_min, 0.5*(V + V_min), V_new)
        V_new = np.where(V_new >= V_max, 0.5*(V + V_max), V_new)
        V = V_new
    ok = (np.abs(diff) < 1e-6 * np.maximum(1.0, np.abs(P))) & (dp < -1e-12)
    r = (V0/V)**(1.0/3.0); r2 = r*r; f_s = 0.5*(r2-1.0); f2 = f_s*f_s; f3 = f2*f_s
    Ec = (E0 + dE) + 9.0*B0*V0*(0.5*f2 + (a1/3.0)*f3 + (a2/4.0)*f3*f_s)
    xv = V/V0; xb = xv**beta; lnr = -ginf*np.log(xv) + (dg/beta)*(1.0-xb)
    th_v = th0*np.exp(lnr); xd = th_v/T_safe; D3 = debye3_vec(xd)
    ln1m = np.where(xd < 50.0, np.log(-np.expm1(-np.minimum(xd, 50.0))), 0.0)
    zpe = (9.0/8.0)*N_ATOM*R_GAS*th_v
    Fv = zpe + N_ATOM*R_GAS*T_safe*(3.0*ln1m - D3); Ev = zpe + 3.0*N_ATOM*R_GAS*T_safe*D3
    Sv = (Ev - Fv)/T_safe
    c_anh = 1.5*N_ATOM*R_GAS*a_anh*((V/V0)**m_anh)
    return Ec + Fv - c_anh*T*T + P*V, V, Sv + 2.0*c_anh*T, ok

def _liq_GVS_batch(P, T, F0, V0, K0, Kp, S0, Cv0, g0, ginf, cel, c_RT=0.0):
    P = np.asarray(P, dtype=float); T = np.asarray(T, dtype=float)
    dT = T - T_REF_L; lnT = np.log(T / T_REF_L)
    dg = g0 - ginf; eta = 1.5*(Kp - 1.0)
    V_min = 2.0; V_max = V0 * 1.85
    V = np.clip(V0 * 0.92 * (1.0 + np.maximum(P, 0.0)/35.0)**(-0.24), V_min*1.05, V_max*0.95)
    tol = 1e-10 * np.maximum(1.0, np.abs(P))
    if c_RT != 0.0:
        tr = T / T_REF_L; hT = 2.5*((5.0/3.0)*T_REF_L*(tr**0.6 - 1.0) - dT)
    for _ in range(25):
        xv = V/V0; x13 = xv**(1.0/3.0); omx = 1.0 - x13
        ex = np.exp(np.clip(eta*omx, -50.0, 50.0)); x2 = x13*x13
        Pref = 3.0*K0*(omx/x2)*ex
        dPdx = 3.0*K0*ex*((x13-2.0)/(x2*x13) - eta*omx/x2)
        dPref = dPdx*(x13/(3.0*V))
        xb = xv**1.5; gv = ginf + dg*xb; dgdV = dg*1.5*xb/V
        Pth = (gv/V)*Cv0*dT; dPth = ((dgdV*V - gv)/(V*V))*Cv0*dT
        vr = np.sqrt(xv); Pel = 0.5*cel*0.5*vr/V*(dT*dT); dPel = Pel*(-0.5)/V
        if c_RT != 0.0:
            Prt = -c_RT*0.5*vr/V*hT; dPrt = Prt*(-0.5)/V
        else:
            Prt = dPrt = 0.0
        pv = Pref + Pth + Pel + Prt; dp = dPref + dPth + dPel + dPrt; diff = pv - P
        if np.max(np.abs(diff) - tol) <= 0.0 and np.max(dp) < -1e-12: break
        bad = dp >= -1e-12
        step = np.where(bad, 0.0, diff / np.where(bad, -1.0, dp))
        V_new = np.where(bad, np.maximum(V_min*1.02, 0.82*V), V - np.clip(step, -0.35*V, 0.35*V))
        V_new = np.where(V_new <= V_min, 0.5*(V + V_min), V_new)
        V_new = np.where(V_new >= V_max, 0.5*(V + V_max), V_new)
        V = V_new
    ok = (np.abs(diff) < 1e-6 * np.maximum(1.0, np.abs(P))) & (dp < -1e-12)
    xv = V/V0; x13 = xv**(1.0/3.0); omx = 1.0 - x13
    ex = np.exp(np.clip(eta*omx, -50.0, 50.0))
    Fref = F0 + (9.0*K0*V0/(eta*eta))*(1.0 + (eta*omx - 1.0)*ex)
    xb = xv**1.5; lnr = -ginf*np.log(xv) + (dg/1.5)*(1.0-xb)
    Fth = -S0*dT - Cv0*(T*lnT - dT) + Cv0*dT*lnr
    Sth = S0 + Cv0*lnT - Cv0*lnr
    vr = np.sqrt(xv); Fel = -0.5*cel*vr*(dT*dT); Sel = cel*vr*dT
    if c_RT != 0.0:
        Frt = c_RT*vr*hT; Srt = -2.5*c_RT*vr*(tr**(-0.4) - 1.0)
    else:
        Frt = Srt = 0.0
    return Fref + Fth + Fel + Frt + P*V, V, Sth + Sel + Srt, ok

def find_tp_robust_scalar(theta, c_RT=0.0):
    b1, b2, liq = make_phases(theta, c_RT=c_RT)
    for P0, T0 in [(340.0, 9900.0), (270.0, 9300.0), (420.0, 10800.0), (480.0, 11800.0),
                   (220.0, 8600.0), (580.0, 13000.0), (750.0, 14500.0), (180.0, 7800.0)]:
        P, T = P0, T0
        for _ in range(30):
            try:
                G1, V1, S1, _ = b1.G_V_S_U(P, T)
                G2, V2, S2, _ = b2.G_V_S_U(P, T)
                GL, VL, SL, _ = liq.G_V_S_U(P, T)
            except Exception: break
            r1 = G2 - G1; r2 = GL - G1
            if abs(r1) < 1e-9 and abs(r2) < 1e-9:
                return P, T, G1, V1, S1, G2, V2, S2, GL, VL, SL
            J00, J01 = V2 - V1, -(S2 - S1); J10, J11 = VL - V1, -(SL - S1)
            det = J00*J11 - J01*J10
            if abs(det) < 1e-14: break
            dP = -(J11*r1 - J01*r2) / det; dT = -(-J10*r1 + J00*r2) / det
            sc = min(1.0, 60.0 / max(abs(dP), 1e-9), 1200.0 / max(abs(dT), 1e-9))
            P = min(max(P + sc*dP, 40.0), 1200.0); T = min(max(T + sc*dT, 3500.0), 22000.0)
    def Tm1(P):
        Ts = np.linspace(3500.0, 20000.0, 35)
        vals = []
        for t in Ts:
            try: vals.append(liq.G_V_S_U(P, t)[0] - b1.G_V_S_U(P, t)[0])
            except Exception: vals.append(np.nan)
        for i in range(len(Ts)-1):
            if np.isfinite(vals[i]) and np.isfinite(vals[i+1]) and vals[i]*vals[i+1] <= 0:
                return brentq(lambda t: liq.G_V_S_U(P, t)[0] - b1.G_V_S_U(P, t)[0], Ts[i], Ts[i+1], xtol=1e-6)
        return np.nan
    Ps = np.linspace(100.0, 1000.0, 45)
    dg_vals = []
    for p in Ps:
        t = Tm1(p)
        if np.isnan(t): dg_vals.append(np.nan)
        else:
            try: dg_vals.append(b2.G_V_S_U(p, t)[0] - b1.G_V_S_U(p, t)[0])
            except Exception: dg_vals.append(np.nan)
    for i in range(len(Ps)-1):
        if np.isfinite(dg_vals[i]) and np.isfinite(dg_vals[i+1]) and dg_vals[i]*dg_vals[i+1] <= 0:
            P = brentq(lambda p: b2.G_V_S_U(p, Tm1(p))[0] - b1.G_V_S_U(p, Tm1(p))[0], Ps[i], Ps[i+1], xtol=1e-7)
            T = Tm1(P)
            G1, V1, S1, _ = b1.G_V_S_U(P, T); G2, V2, S2, _ = b2.G_V_S_U(P, T); GL, VL, SL, _ = liq.G_V_S_U(P, T)
            return P, T, G1, V1, S1, G2, V2, S2, GL, VL, SL
    return None

def safe_root(func, grid, xtol=1e-4):
    vals, xs = [], []
    for x in grid:
        try: vals.append(func(x)); xs.append(x)
        except Exception: pass
    for i in range(len(vals)-1):
        if vals[i] * vals[i+1] <= 0:
            return brentq(func, xs[i], xs[i+1], xtol=xtol)
    return np.nan

def extract_observables_batch(thetas, regime, c_RT=0.0):
    """Vectorized exact triple-point & thermodynamic-closure extraction for N draws (N, D)."""
    thetas = np.atleast_2d(np.asarray(thetas, dtype=float))
    N, D = thetas.shape
    dE = thetas[:, 0]; th0_2 = thetas[:, 1]*100.0; ginf_2 = thetas[:, 2]; a_b1 = thetas[:, 3]*1e-5
    F0L = thetas[:, 4]*100.0; V0L = thetas[:, 5]*10.0; K0L = thetas[:, 6]*30.0; KpL = thetas[:, 7]*5.0
    S0L = thetas[:, 8]*0.1; Cv0L = thetas[:, 9]*3.0*N_ATOM*R_GAS
    g0L = thetas[:, 10]; giL = thetas[:, 11]; cel = thetas[:, 12]*1e-6
    t0_s = thetas[:, 13] if D == 14 else np.zeros(N)

    P = np.full(N, 330.0); T = np.full(N, 9800.0)
    done = np.zeros(N, dtype=bool)
    G1 = np.zeros(N); V1 = np.zeros(N); S1 = np.zeros(N)
    G2 = np.zeros(N); V2 = np.zeros(N); S2 = np.zeros(N)
    GL = np.zeros(N); VL = np.zeros(N); SL = np.zeros(N)

    for _ in range(25):
        act = np.where(~done)[0]
        if len(act) == 0: break
        Pa = P[act]; Ta = T[act]
        g1, v1, s1, ok1 = _solid_GVS_batch(Pa, Ta, P_BM4_B1, TH0_B1, G0_B1, GINF_B1, BETA_B1, a_b1[act], 0.0)
        g2, v2, s2, ok2 = _solid_GVS_batch(Pa, Ta, P_BM4_B2, th0_2[act], ginf_2[act]+0.15, ginf_2[act], 2.5, 0.0, dE[act])
        gl, vl, sl, okl = _liq_GVS_batch(Pa, Ta, F0L[act], V0L[act], K0L[act], KpL[act], S0L[act], Cv0L[act], g0L[act], giL[act], cel[act], c_RT=c_RT)
        r1 = g2 - g1; r2 = gl - g1
        conv = ok1 & ok2 & okl & (np.abs(r1) < 1e-9) & (np.abs(r2) < 1e-9)
        if np.any(conv):
            ci = act[conv]; done[ci] = True
            G1[ci], V1[ci], S1[ci] = g1[conv], v1[conv], s1[conv]
            G2[ci], V2[ci], S2[ci] = g2[conv], v2[conv], s2[conv]
            GL[ci], VL[ci], SL[ci] = gl[conv], vl[conv], sl[conv]
        rem = ~conv
        if not np.any(rem): break
        ri = act[rem]
        J00 = v2[rem] - v1[rem]; J01 = -(s2[rem] - s1[rem])
        J10 = vl[rem] - v1[rem]; J11 = -(sl[rem] - s1[rem])
        det = J00*J11 - J01*J10
        good_d = ok1[rem] & ok2[rem] & okl[rem] & (np.abs(det) > 1e-14)
        det_s = np.where(good_d, det, 1.0)
        dP = np.where(good_d, -(J11*r1[rem] - J01*r2[rem]) / det_s, 0.0)
        dT = np.where(good_d, -(-J10*r1[rem] + J00*r2[rem]) / det_s, 0.0)
        sc = np.minimum(1.0, np.minimum(60.0/np.maximum(np.abs(dP), 1e-9), 1200.0/np.maximum(np.abs(dT), 1e-9)))
        P[ri] = np.clip(P[ri] + sc*dP, 40.0, 1200.0)
        T[ri] = np.clip(T[ri] + sc*dT, 3500.0, 22000.0)

    n_fallback = int(np.sum(~done))
    for i in np.where(~done)[0]:
        res = find_tp_robust_scalar(thetas[i], c_RT=c_RT)
        if res is None:
            raise RuntimeError(f"Triple point failed for draw {i}")
        P[i], T[i], G1[i], V1[i], S1[i], G2[i], V2[i], S2[i], GL[i], VL[i], SL[i] = res

    P_tp = P; T_tp = T
    dPdT_tp = (S2 - S1) / (V2 - V1) * 1000.0
    m1 = (VL - V1) / (SL - S1); m2 = (VL - V2) / (SL - S2)
    schrein_rhs = (1.0/m2) - ((VL - V1)/(V1 - V2))*(1.0/m1 - 1.0/m2)
    schrein_err = np.abs(dPdT_tp/1000.0 - schrein_rhs)

    def solve_P12_batch(T_q, P_init):
        Pq = np.asarray(P_init, dtype=float).copy()
        Tq = np.broadcast_to(np.asarray(T_q, dtype=float), (N,))
        for _ in range(14):
            g1, v1, _, _ = _solid_GVS_batch(Pq, Tq, P_BM4_B1, TH0_B1, G0_B1, GINF_B1, BETA_B1, a_b1, 0.0)
            g2, v2, _, _ = _solid_GVS_batch(Pq, Tq, P_BM4_B2, th0_2, ginf_2+0.15, ginf_2, 2.5, 0.0, dE)
            diff = g2 - g1
            if np.max(np.abs(diff)) < 1e-10: break
            Pq = np.clip(Pq - diff / (v2 - v1), 40.0, 1200.0)
        return Pq

    P300 = solve_P12_batch(300.0, np.full(N, 490.0))
    P1500 = solve_P12_batch(1500.0, np.full(N, 470.0))
    P6000 = solve_P12_batch(6000.0, np.full(N, 400.0))
    P_tm = solve_P12_batch(T_tp - 0.5, P_tp)
    P_tp_p = solve_P12_batch(T_tp + 0.5, P_tp)
    cc_err = np.abs(dPdT_tp - (P_tp_p - P_tm) * 1000.0)
    dPdT_avg = (P_tp - P300) / (T_tp - 300.0) * 1000.0
    dPdT_15_60 = (P6000 - P1500) / 4.5

    G1_all = CS_B1_G(thetas[:, 3]); V1_all = CS_B1_V(thetas[:, 3]); T_hug = CS_TH(thetas[:, 3])
    G2_h = np.zeros((N, 6)); V2_h = np.zeros((N, 6))
    for k in range(6):
        g2k, v2k, _, _ = _solid_GVS_batch(np.full(N, HUG_P_NODES[k]), T_hug[:, k],
                                          P_BM4_B2, th0_2, ginf_2+0.15, ginf_2, 2.5, 0.0, dE)
        G2_h[:, k] = g2k; V2_h[:, k] = v2k
    G1_h = G1_all[:, 22:28]; V1_h = V1_all[:, 22:28]
    dG_h = G2_h - G1_h
    P_H12 = np.zeros(N); V1_c = np.zeros(N); V2_c = np.zeros(N)
    for m in range(N):
        dg = dG_h[m]
        idx = np.where(dg[:-1] * dg[1:] <= 0)[0]
        if len(idx) > 0:
            i = idx[0]; fr = -dg[i] / (dg[i+1] - dg[i])
            P_H12[m] = HUG_P_NODES[i] + fr * 40.0
            V1_c[m] = V1_h[m, i] + fr*(V1_h[m, i+1] - V1_h[m, i])
            V2_c[m] = V2_h[m, i] + fr*(V2_h[m, i+1] - V2_h[m, i])
        elif dg[0] < 0:
            sl = (dg[1] - dg[0]) / 40.0
            P_H12[m] = HUG_P_NODES[0] - dg[0] / sl; V1_c[m] = V1_h[m, 0]; V2_c[m] = V2_h[m, 0]
        else:
            sl = (dg[-1] - dg[-2]) / 40.0
            P_H12[m] = HUG_P_NODES[-1] - dg[-1] / sl; V1_c[m] = V1_h[m, -1]; V2_c[m] = V2_h[m, -1]
    V_lm = (V1_c - V2_c) / np.log(V1_c / V2_c)
    A_bm = ((2.0/3.0)*math.log(2.0)*V_lm) / (V1_c - V2_c) - 2.0/3.0

    return {
        'P_tp': P_tp, 'T_tp': T_tp, 'dPdT_tp': dPdT_tp, 'dPdT_avg': dPdT_avg, 'dPdT_15_60': dPdT_15_60,
        'm1': m1, 'm2': m2, 'P300': P300, 'P6000': P6000, 'P_H12': P_H12, 'A_bm': A_bm,
        'a_b1': thetas[:, 3], 't0': t0_s, 'dV12_pct': (V2 - V1)/V1*100.0, 'dS12': (S2 - S1)*1000.0,
        'schrein_err': schrein_err, 'cc_err': cc_err, 'n_fallback': n_fallback
    }

def extract_single_full_hug(theta, regime, c_RT=0.0):
    o = {k: float(v[0]) if isinstance(v, np.ndarray) else v for k, v in extract_observables_batch(theta[None, :], regime, c_RT=c_RT).items()}
    b1, b2, liq = make_phases(theta, c_RT=c_RT)
    _, V0_amb, _, U0_amb = b1.G_V_S_U(0.0, 300.0)
    def TH(phase, p, tlo, thi):
        return safe_root(lambda t: (phase.G_V_S_U(p, t)[3] - U0_amb) - 0.5*p*(V0_amb - phase.G_V_S_U(p, t)[1]),
                         np.geomspace(tlo, thi, 14), xtol=1e-2)
    o['P_Hm0'] = safe_root(lambda p: liq.G_V_S_U(p, TH(b2, p, 5000, 22000))[0] - b2.G_V_S_U(p, TH(b2, p, 5000, 22000))[0], np.linspace(340, 660, 12), xtol=1e-2)
    o['T_Hm0'] = TH(b2, o['P_Hm0'], 5000, 22000) if not np.isnan(o['P_Hm0']) else np.nan
    o['P_Hm1'] = safe_root(lambda p: liq.G_V_S_U(p, TH(liq, p, 7000, 28000))[0] - b2.G_V_S_U(p, TH(liq, p, 7000, 28000))[0], np.linspace(450, 780, 12), xtol=1e-2)
    o['T_Hm1'] = TH(liq, o['P_Hm1'], 7000, 28000) if not np.isnan(o['P_Hm1']) else np.nan
    return o

# ==============================================================================
# GLOBAL OPTIMIZATION: VECTORIZED DE + CENTRAL-DIFFERENCE SLSQP
# ==============================================================================
def slsqp_central_map(x0, regime, use_priors=True, use_solid_bounds=True,
                      b2_sig_override=None, hansen_sig_override=None, c_RT=0.0,
                      bounds_override=None, maxiter=250):
    bounds = get_bounds(regime) if bounds_override is None else bounds_override
    D = len(bounds)
    lo = np.array([b[0] for b in bounds]); hi = np.array([b[1] for b in bounds])
    v_cache = {'x': None, 'f': None, 'c': None}
    j_cache = {'x': None, 'df': None, 'dc': None}

    def _val(x):
        x = np.clip(np.asarray(x, dtype=float), lo, hi)
        if v_cache['x'] is not None and np.array_equal(x, v_cache['x']): return
        lp, cons, _ = eval_lp_and_cons_batch(x[None, :], regime, use_priors=use_priors, use_solid_bounds=use_solid_bounds,
                                             b2_sig_override=b2_sig_override, hansen_sig_override=hansen_sig_override,
                                             c_RT=c_RT, bounds_override=bounds, return_cons=True)
        v_cache['x'] = x.copy(); v_cache['f'] = float(-lp[0]); v_cache['c'] = cons[0]

    def _jac(x, eps=1e-5):
        x = np.clip(np.asarray(x, dtype=float), lo, hi)
        if j_cache['x'] is not None and np.array_equal(x, j_cache['x']): return
        _val(x)
        X = np.repeat(x[None, :], 2*D, axis=0)
        hs = np.empty(D)
        for j in range(D):
            h = min(eps, 0.5*(hi[j] - x[j]), 0.5*(x[j] - lo[j]))
            if h < 1e-8:
                h = eps if x[j] + eps <= hi[j] else -eps
                X[2*j, j] += h; X[2*j+1, j] = x[j]; hs[j] = h
            else:
                X[2*j, j] += h; X[2*j+1, j] -= h; hs[j] = 2.0 * h
        lp, cons, _ = eval_lp_and_cons_batch(X, regime, use_priors=use_priors, use_solid_bounds=use_solid_bounds,
                                             b2_sig_override=b2_sig_override, hansen_sig_override=hansen_sig_override,
                                             c_RT=c_RT, bounds_override=bounds, return_cons=True)
        j_cache['x'] = x.copy()
        j_cache['df'] = (-lp[0::2] - (-lp[1::2])) / hs
        j_cache['dc'] = ((cons[0::2] - cons[1::2]) / hs[:, None]).T

    x_cur = np.clip(x0, lo, hi)
    for eps_g in (1e-5, 1e-6):
        v_cache['x'] = None; j_cache['x'] = None
        r = minimize(lambda x: (_val(x), v_cache['f'])[1], x_cur, method='SLSQP',
                     jac=lambda x, e=eps_g: (_jac(x, e), j_cache['df'])[1], bounds=bounds,
                     constraints={'type': 'ineq', 'fun': lambda x: (_val(x), v_cache['c'])[1],
                                  'jac': lambda x, e=eps_g: (_jac(x, e), j_cache['dc'])[1]},
                     options={'maxiter': maxiter, 'ftol': 1e-12})
        xc = np.clip(r.x, lo, hi)
        lpc = float(eval_lp_and_cons_batch(xc[None, :], regime, use_priors=use_priors, use_solid_bounds=use_solid_bounds,
                                           b2_sig_override=b2_sig_override, hansen_sig_override=hansen_sig_override,
                                           c_RT=c_RT, bounds_override=bounds, soft_penalty=False)[0])
        if np.isfinite(lpc):
            x_cur = xc
    lp_fin = float(eval_lp_and_cons_batch(x_cur[None, :], regime, use_priors=use_priors, use_solid_bounds=use_solid_bounds,
                                          b2_sig_override=b2_sig_override, hansen_sig_override=hansen_sig_override,
                                          c_RT=c_RT, bounds_override=bounds, soft_penalty=False)[0])
    return lp_fin, x_cur

def _run_map_seed_task(args):
    regime, seed, use_priors, use_solid_bounds = args
    bounds = get_bounds(regime)
    def f_vec(X):
        return -eval_lp_and_cons_batch(X.T, regime, use_priors=use_priors, use_solid_bounds=use_solid_bounds, soft_penalty=True)
    res = differential_evolution(
        f_vec, bounds, strategy='best1bin', maxiter=220, popsize=12,
        tol=1e-4, mutation=(0.5, 1.0), recombination=0.8,
        seed=seed, updating='deferred', vectorized=True, polish=False
    )
    best_lp, best_x = slsqp_central_map(res.x, regime, use_priors=use_priors, use_solid_bounds=use_solid_bounds, maxiter=250)
    for k0_try, v0_try, ab_try in [(2.78, 1.38, 0.0 if regime != 'IIIb' else 1.6),
                                   (2.20, 1.44, 0.0 if regime != 'IIIb' else 1.6)]:
        c = best_x.copy(); c[5] = v0_try; c[6] = k0_try; c[3] = ab_try
        lpc, xc = slsqp_central_map(c, regime, use_priors=use_priors, use_solid_bounds=use_solid_bounds, maxiter=250)
        if np.isfinite(lpc) and lpc > best_lp:
            best_lp, best_x = lpc, xc
    return regime, seed, best_lp, best_x

# ==============================================================================
# EXACT-BIJECTION FULL-13-PARAMETER PROFILE OPTIMIZER IN P_tp
# ==============================================================================
def u_to_theta_batch(U, P_star):
    """Exact bijection (P_star, U[W,12]) -> theta[W,13] enforcing G1=G2=GL at (P_star, U[:,0]*1000)."""
    U = np.atleast_2d(np.asarray(U, dtype=float))
    W = U.shape[0]
    P_arr = np.full(W, P_star); T_tp = U[:, 0] * 1000.0
    th2s = U[:, 1]; gb2 = U[:, 2]; ab1 = U[:, 3]
    V0L = U[:, 4]*10.0; K0L = U[:, 5]*30.0; KpL = U[:, 6]*5.0
    S0L = U[:, 7]*0.1; Cv0 = U[:, 8]*3.0*N_ATOM*R_GAS; g0L = U[:, 9]; giL = U[:, 10]; cel = U[:, 11]*1e-6

    G1, V1, S1, ok1 = _solid_GVS_batch(P_arr, T_tp, P_BM4_B1, TH0_B1, G0_B1, GINF_B1, BETA_B1, ab1*1e-5, 0.0)
    G2_0, V2, S2, ok2 = _solid_GVS_batch(P_arr, T_tp, P_BM4_B2, th2s*100.0, gb2+0.15, gb2, 2.5, 0.0, 0.0)
    GL_0, VL, SL, okL = _liq_GVS_batch(P_arr, T_tp, 0.0, V0L, K0L, KpL, S0L, Cv0, g0L, giL, cel)

    ok = ok1 & ok2 & okL & (V1 > V2) & (VL > V1) & (SL > S1) & (SL > S2)
    th = np.zeros((W, 13))
    th[:, 0] = G1 - G2_0
    th[:, 1:4] = U[:, 1:4]
    th[:, 4] = (G1 - GL_0) / 100.0
    th[:, 5:13] = U[:, 4:12]
    return th, ok

def slsqp_central_profile(u0, P_star, use_priors=True, use_solid_bounds=True,
                          u_bounds=None, th_bounds=None, maxiter=160, two_pass=False):
    ub = U_BOUNDS_12 if u_bounds is None else u_bounds
    tb = BOUNDS_13 if th_bounds is None else th_bounds
    D = len(ub)
    lo = np.array([b[0] for b in ub]); hi = np.array([b[1] for b in ub])
    v_cache = {'u': None, 'f': None, 'c': None}
    j_cache = {'u': None, 'df': None, 'dc': None}

    def _eval_u(U):
        th, ok_b = u_to_theta_batch(U, P_star)
        lp, cons_p, ok_p = eval_lp_and_cons_batch(th, 'I', use_priors=use_priors, use_solid_bounds=use_solid_bounds,
                                                  bounds_override=tb, return_cons=True)
        ok = ok_b & ok_p
        box_c = np.column_stack([th[:, 0] - (tb[0][0] + 1e-7), (tb[0][1] - 1e-7) - th[:, 0],
                                 th[:, 4] - (tb[4][0] + 1e-7), (tb[4][1] - 1e-7) - th[:, 4]])
        cons = np.hstack([cons_p, box_c])
        return np.where(ok, lp, -1e6), np.where(ok[:, None], cons, -1.0), ok

    def _val(u):
        u = np.clip(np.asarray(u, dtype=float), lo, hi)
        if v_cache['u'] is not None and np.array_equal(u, v_cache['u']): return
        lp, cons, _ = _eval_u(u[None, :])
        v_cache['u'] = u.copy(); v_cache['f'] = float(-lp[0]); v_cache['c'] = cons[0]

    def _jac(u, eps=1e-5):
        u = np.clip(np.asarray(u, dtype=float), lo, hi)
        if j_cache['u'] is not None and np.array_equal(u, j_cache['u']): return
        _val(u)
        U = np.repeat(u[None, :], 2*D, axis=0)
        hs = np.empty(D)
        for j in range(D):
            h = min(eps, 0.5*(hi[j] - u[j]), 0.5*(u[j] - lo[j]))
            if h < 1e-8:
                h = eps if u[j] + eps <= hi[j] else -eps
                U[2*j, j] += h; U[2*j+1, j] = u[j]; hs[j] = h
            else:
                U[2*j, j] += h; U[2*j+1, j] -= h; hs[j] = 2.0 * h
        lp, cons, _ = _eval_u(U)
        j_cache['u'] = u.copy()
        j_cache['df'] = (-lp[0::2] - (-lp[1::2])) / hs
        j_cache['dc'] = ((cons[0::2] - cons[1::2]) / hs[:, None]).T

    u_cur = np.clip(u0, lo, hi)
    best_lp = -np.inf; best_th = None; best_u = u_cur.copy()
    passes = ((1e-5, 1e-10), (1e-6, 1e-11)) if two_pass else ((1e-5, 1e-9),)
    for eps_g, ftol in passes:
        v_cache['u'] = None; j_cache['u'] = None
        r = minimize(lambda u: (_val(u), v_cache['f'])[1], u_cur, method='SLSQP',
                     jac=lambda u, e=eps_g: (_jac(u, e), j_cache['df'])[1], bounds=ub,
                     constraints={'type': 'ineq', 'fun': lambda u: (_val(u), v_cache['c'])[1],
                                  'jac': lambda u, e=eps_g: (_jac(u, e), j_cache['dc'])[1]},
                     options={'maxiter': maxiter, 'ftol': ftol})
        uc = np.clip(r.x, lo, hi)
        th, ok_b = u_to_theta_batch(uc[None, :], P_star)
        if ok_b[0]:
            lp = float(eval_lp_and_cons_batch(th, 'I', use_priors=use_priors, use_solid_bounds=use_solid_bounds,
                                              bounds_override=tb, soft_penalty=False)[0])
            if np.isfinite(lp) and lp > best_lp:
                best_lp = lp; best_th = th[0]; best_u = uc.copy(); u_cur = uc.copy()
    return best_lp, best_th, best_u

def _march_profile_branch(args):
    P_seq, u_start, up, usb, reverse_polish = args
    out = []
    u_cur = u_start.copy()
    for Pt in P_seq:
        lp, th, u_new = slsqp_central_profile(u_cur, Pt, use_priors=up, use_solid_bounds=usb, maxiter=160, two_pass=False)
        if not np.isfinite(lp) or th is None:
            _, lp, th, u_new = _de_profile_verify_task((Pt, 777, up, usb))
        if np.isfinite(lp) and th is not None:
            u_cur = u_new.copy()
        out.append([Pt, lp, th, u_new])
    if reverse_polish and len(out) >= 2:
        for i in range(len(out) - 2, -1, -1):
            u_prev = out[i + 1][3]
            if u_prev is None: continue
            Pt = out[i][0]
            lp_n, th_n, u_n = slsqp_central_profile(u_prev, Pt, use_priors=up, use_solid_bounds=usb, maxiter=140, two_pass=False)
            if np.isfinite(lp_n) and th_n is not None and lp_n > out[i][1] + 1e-5:
                out[i] = [Pt, lp_n, th_n, u_n]
    return out

def _de_profile_verify_task(args):
    Pt, seed, up, usb = args
    def f_vec(X):
        th, ok = u_to_theta_batch(X.T, Pt)
        vals = eval_lp_and_cons_batch(th, 'I', use_priors=up, use_solid_bounds=usb, soft_penalty=True)
        return np.where(ok, -vals, 1e6)
    res = differential_evolution(f_vec, U_BOUNDS_12, maxiter=220, popsize=12, seed=seed,
                                 updating='deferred', vectorized=True, polish=False)
    lp, th, u = slsqp_central_profile(res.x, Pt, use_priors=up, use_solid_bounds=usb, maxiter=200, two_pass=True)
    return Pt, lp, th, u

# ==============================================================================
# LONG-CHAIN HYBRID ENSEMBLE MCMC (STRETCH + DE-MC) & CONVERGENCE DIAGNOSTICS
# ==============================================================================
def integrated_autocorr_time_ensemble(chain_2d, c=5.0):
    """
    Goodman & Weare (2010) / Sokal (1989) automatic-window integrated autocorrelation time tau_int
    on ensemble chain of shape (n_steps, n_walkers), centered by global ensemble mean
    (conservative: detects any inter-walker non-mixing).
    """
    n_steps, _ = chain_2d.shape
    var_glob = float(np.var(chain_2d))
    if var_glob <= 1e-30:
        return 1.0
    nfft = 1 << (2 * n_steps - 1).bit_length()
    xc = chain_2d - np.mean(chain_2d)
    f = np.fft.rfft(xc, n=nfft, axis=0)
    acov = np.mean(np.fft.irfft(f * np.conjugate(f), n=nfft, axis=0)[:n_steps], axis=1) / n_steps
    acf = acov / max(float(acov[0]), 1e-30)
    taus = 2.0 * np.cumsum(acf) - 1.0
    idx = np.where(np.arange(n_steps) >= c * taus)[0]
    tau = float(taus[idx[0]]) if len(idx) > 0 else float(taus[n_steps // 2])
    return max(1.0, tau)

def rhat_split_proper(ensembles_list):
    """
    Conservative split-chain Gelman-Rubin R_hat across independent ensembles and their first/second halves:
    R_hat = sqrt(1 + Var(split_means) / Mean(split_vars)). Never artificially shrunk by walker count.
    """
    splits = []
    for ens in ensembles_list:
        h = ens.shape[0] // 2
        splits.append(ens[:h].ravel())
        splits.append(ens[h:2*h].ravel())
    means = np.array([np.mean(s) for s in splits])
    vars_ = np.array([np.var(s, ddof=1) for s in splits])
    W = float(np.mean(vars_))
    if W <= 1e-30: return 1.0
    return float(math.sqrt(1.0 + float(np.var(means, ddof=1)) / W))

def _run_mcmc_chain_task(args):
    reg, x_map, n_walkers, n_burn, n_prod, seed, use_solid_bounds = args
    t0 = time.time()
    rng = np.random.default_rng(seed)
    d_dim = len(x_map)
    bounds = get_bounds(reg)
    lo = np.array([b[0] for b in bounds]); hi = np.array([b[1] for b in bounds])

    eps = np.array([0.35, 0.07, 0.035, 0.35, 0.05, 0.035, 0.12, 0.05, 0.05, 0.04, 0.08, 0.05, 0.7]
                   + ([0.9] if d_dim == 14 else []))
    W = np.zeros((n_walkers, d_dim)); lp = np.zeros(n_walkers)
    lp_map = float(eval_lp_and_cons_batch(x_map[None, :], reg, use_solid_bounds=use_solid_bounds, soft_penalty=False)[0])
    W[0] = x_map.copy(); lp[0] = lp_map
    filled = 1; scale = 0.8
    for _ in range(40):
        need = n_walkers - filled
        if need <= 0: break
        batch_n = max(need * 6, 64)
        cands = x_map[None, :] + rng.normal(0.0, scale * eps[None, :], size=(batch_n, d_dim))
        cands[:, 3] = rng.uniform(0.01, 2.2, size=batch_n) if reg != 'IIIb' else rng.uniform(0.6, 2.8, size=batch_n)
        if d_dim == 14:
            cands[:, 13] = rng.uniform(0.05, 6.5 if reg == 'IIIa' else 8.5, size=batch_n)
        cands = np.clip(cands, lo[None, :] + 1e-5, hi[None, :] - 1e-5)
        lp_c = eval_lp_and_cons_batch(cands, reg, use_solid_bounds=use_solid_bounds, soft_penalty=False)
        good = np.where(np.isfinite(lp_c) & (lp_c > lp_map - 20.0))[0]
        for gi in good:
            if filled >= n_walkers: break
            W[filled] = cands[gi]; lp[filled] = lp_c[gi]; filled += 1
        scale *= 0.90
    while filled < n_walkers:
        W[filled] = x_map.copy(); lp[filled] = lp_map; filled += 1

    half = n_walkers // 2
    samples = np.zeros((n_prod, n_walkers, d_dim))
    a_stretch = 1.55
    gamma_demc = 0.65 * (2.38 / math.sqrt(2.0 * d_dim))
    acc_tot = 0; prop_tot = 0
    idx_a = np.arange(0, half); idx_b = np.arange(half, n_walkers)

    for step in range(n_burn + n_prod):
        use_demc = (step % 2 == 1)
        for s_idx in (0, 1):
            a_idx = idx_a if s_idx == 0 else idx_b
            b_idx = idx_b if s_idx == 0 else idx_a
            if not use_demc:
                p_idx = b_idx[rng.integers(0, half, size=half)]
                u = rng.random(half)
                z = ((a_stretch - 1.0) * u + 1.0)**2 / a_stretch
                xj = W[p_idx]
                props = xj + z[:, None] * (W[a_idx] - xj)
                log_hastings = (d_dim - 1.0) * np.log(z)
            else:
                r1 = rng.integers(0, half, size=half)
                r2 = (r1 + rng.integers(1, half, size=half)) % half
                p1 = b_idx[r1]; p2 = b_idx[r2]
                hop = rng.random(half) < 0.05
                gam = np.where(hop, 1.0, gamma_demc * rng.uniform(0.6, 1.4, size=half))
                props = W[a_idx] + gam[:, None] * (W[p1] - W[p2])
                log_hastings = np.zeros(half)
            lpp = eval_lp_and_cons_batch(props, reg, use_solid_bounds=use_solid_bounds, soft_penalty=False)
            log_acc = log_hastings + (lpp - lp[a_idx])
            accept = np.isfinite(lpp) & (np.log(rng.random(half)) < log_acc)
            if np.any(accept):
                acc_w = a_idx[accept]
                W[acc_w] = props[accept]; lp[acc_w] = lpp[accept]
            if step >= n_burn:
                prop_tot += half; acc_tot += int(np.sum(accept))
        if step >= n_burn:
            samples[step - n_burn] = W
    return reg, seed, time.time() - t0, acc_tot / max(prop_tot, 1), samples

def _map_parallel(fn, tasks, max_w=12):
    n_w = min(len(tasks), max_w, os.cpu_count() or 1)
    if n_w > 1 and "fork" in mp.get_all_start_methods():
        with ProcessPoolExecutor(max_workers=n_w, mp_context=mp.get_context("fork")) as ex:
            return list(ex.map(fn, tasks))
    return [fn(t) for t in tasks]

# ==============================================================================
# MAIN VERIFICATION SUITES (1-5)
# ==============================================================================
if __name__ == '__main__':
    # --------------------------------------------------------------------------
    # SUITE 1: AFQMC COLD-CURVE BM4 FITS & BAUSCH (2026) B1 THERMAL CALIBRATION
    # --------------------------------------------------------------------------
    print("=== SUITE 1: AFQMC COLD-CURVE FITS & BAUSCH (2026) B1 CALIBRATION ===", flush=True)
    assert RMS_B1 < 0.45 and RMS_B2 < 0.45, f"AFQMC BM4 RMS too high: {RMS_B1}, {RMS_B2}"
    def _static_dH(P):
        v1 = brentq(lambda v: bm4_vec(np.array([v]), P_BM4_B1)[1][0] - P, 2.5, 11.5)
        v2 = brentq(lambda v: bm4_vec(np.array([v]), P_BM4_B2)[1][0] - P, 2.5, 11.2)
        return (bm4_vec(np.array([v2]), P_BM4_B2)[0][0] + P*v2) - (bm4_vec(np.array([v1]), P_BM4_B1)[0][0] + P*v1)
    P_tr_0K_stat = brentq(_static_dH, 400.0, 580.0, xtol=1e-8)
    V1_0K_stat = brentq(lambda v: bm4_vec(np.array([v]), P_BM4_B1)[1][0] - P_tr_0K_stat, 2.5, 11.5)
    V2_0K_stat = brentq(lambda v: bm4_vec(np.array([v]), P_BM4_B2)[1][0] - P_tr_0K_stat, 2.5, 11.2)
    assert abs(P_tr_0K_stat - 499.2) < 0.5
    assert RMS_GAMMA < 0.015
    b1_amb = SolidPhase(P_BM4_B1, TH0_B1, G0_B1, GINF_B1, BETA_B1)
    _, _, S0_298, _ = b1_amb.G_V_S_U(0.0, 298.15)
    rho0_300 = M_MGO / b1_amb.G_V_S_U(0.0, 300.0)[1]
    assert abs(rho0_300 - 3.584) < 0.005
    print(f"  AFQMC B1 BM4: V0={P_BM4_B1[1]:.4f} cm3/mol, B0={P_BM4_B1[2]:.2f} GPa, B0'={P_BM4_B1[3]:.4f}, a2={P_BM4_B1[4]:+.4f} (RMS={RMS_B1:.3f} mHa)")
    print(f"  AFQMC B2 BM4: E0={P_BM4_B2[0]:.3f} kJ/mol, V0={P_BM4_B2[1]:.4f} cm3/mol, B0={P_BM4_B2[2]:.2f} GPa, B0'={P_BM4_B2[3]:.4f}, a2={P_BM4_B2[4]:+.4f} (RMS={RMS_B2:.3f} mHa)")
    print(f"  0 K Static B1-B2: P_tr={P_tr_0K_stat:.2f} GPa (Zhang 2023 Table II: 499.2 GPa), V1={V1_0K_stat/A3_TO_CM3:.3f} A3, V2={V2_0K_stat/A3_TO_CM3:.3f} A3 (dV/V={(V2_0K_stat-V1_0K_stat)/V1_0K_stat*100:.2f}%)")
    print(f"  Bausch (2026) B1 gamma(V): g0={G0_B1:.4f}, ginf={GINF_B1:.4f}, beta={BETA_B1:.4f} (RMS={RMS_GAMMA:.4f})")
    print(f"  B1 Debye calibration: th0_B1={TH0_B1:.2f} K -> S(298.15K)={S0_298*1000:.2f} J/molK, rho(300K)={rho0_300:.4f} g/cc (expt 3.584)")

    # --------------------------------------------------------------------------
    # SUITE 2: EXACT THERMODYNAMIC, SPLINE, BUERGER & SMITH EQ. (1) CHECKS
    # --------------------------------------------------------------------------
    print("\n=== SUITE 2: THERMODYNAMIC IDENTITIES, SPLINE, BUERGER & SMITH EQ.(1) CHECKS ===", flush=True)
    d3_err = max(abs(float(debye3_vec(np.array([x]))[0]) - _debye3_exact(x)) for x in np.geomspace(1e-5, 60.0, 200))
    assert d3_err < 1e-10
    s_chk = SolidPhase(P_BM4_B1, TH0_B1, G0_B1, GINF_B1, BETA_B1, a_anh=1.5e-5)
    l_chk = LiquidPhase(-210.0, 15.2, 48.0, 6.0, 0.175, 1.02, 0.85, 0.62, 1.5, c_el=3.5e-6, c_RT=0.02)
    max_maxwell_P = max_maxwell_S = 0.0
    for ph in (s_chk, l_chk):
        v0 = np.array([6.0]); t0 = np.array([9500.0])
        F0, P0, S0, U0 = ph.F_P_S_U_vec(v0, t0)
        P_chk, dP_chk = ph.P_dP_vec(v0, t0)
        P_fd = -(ph.F_P_S_U_vec(v0 + 1e-6, t0)[0][0] - ph.F_P_S_U_vec(v0 - 1e-6, t0)[0][0]) / 2e-6
        S_fd = -(ph.F_P_S_U_vec(v0, t0 + 1e-3)[0][0] - ph.F_P_S_U_vec(v0, t0 - 1e-3)[0][0]) / 2e-3
        dP_fd = (ph.F_P_S_U_vec(v0 + 1e-6, t0)[1][0] - ph.F_P_S_U_vec(v0 - 1e-6, t0)[1][0]) / 2e-6
        max_maxwell_P = max(max_maxwell_P, abs(P0[0] - P_fd))
        max_maxwell_S = max(max_maxwell_S, abs(S0[0] - S_fd))
        assert abs(P0[0] - P_fd) < 1e-6 and abs(S0[0] - S_fd) < 1e-8 and abs(P0[0] - P_chk[0]) < 1e-10 and abs(dP_chk[0] - dP_fd) < 1e-4
    # Verify 19-knot B1 cubic spline error at off-knot a_B1 midpoints
    max_spl_g = max_spl_th = 0.0
    for ab in (0.10, 0.70, 1.50, 2.70):
        b1_e = SolidPhase(P_BM4_B1, TH0_B1, G0_B1, GINF_B1, BETA_B1, a_anh=ab*1e-5)
        _, v0_e, _, u0_e = b1_e.G_V_S_U(0.0, 300.0)
        th_e = np.array([brentq(lambda T: (b1_e.G_V_S_U(P, T)[3] - u0_e) - 0.5*P*(v0_e - b1_e.G_V_S_U(P, T)[1]), 3000.0, 18000.0, xtol=1e-7) for P in HUG_P_NODES])
        max_spl_th = max(max_spl_th, float(np.max(np.abs(CS_TH(ab) - th_e))))
        G_e = b1_e.G_V_S_U_vec(Q_B1_P, np.concatenate([[300.0], B1_MELT_T, SOLID_BND_T, th_e]))[0]
        max_spl_g = max(max_spl_g, float(np.max(np.abs(CS_B1_G(ab) - G_e))))
    assert max_spl_th < 1e-3 and max_spl_g < 1e-4
    print(f"  Debye D3 table max err: {d3_err:.2e}; Maxwell max |dP|={max_maxwell_P:.2e} GPa, |dS|={max_maxwell_S:.2e} kJ/(mol K)")
    print(f"  B1 19-knot cubic spline max err: |dT_H|={max_spl_th:.2e} K, |dG1|={max_spl_g:.2e} kJ/mol")

    # Finite-strain Buerger continuum mechanics
    def _h_over_r(alpha_rad):
        c = math.cos(alpha_rad)
        return math.sqrt((3.0 + 6.0*c) / ((2.0/3.0)*(1.0 - c)))
    aspect_ratio = _h_over_r(math.pi/2.0) / _h_over_r(math.pi/3.0)
    assert abs(aspect_ratio - 0.5) < 1e-15
    J_test, P_m_test, t_test = 0.96, 340.0, 5.0
    lam_perp = (2.0 * J_test)**(1.0/3.0); lam_par = 0.5 * lam_perp
    assert abs(lam_par * lam_perp**2 - J_test) < 1e-15
    s_grid = np.linspace(0.0, 1.0, 10001)
    J_s = J_test**s_grid
    sig_par = P_m_test + (2.0/3.0)*t_test; sig_perp = P_m_test - (1.0/3.0)*t_test
    w_num = float(np.trapezoid(-J_s * (sig_par*math.log(lam_par) + 2.0*sig_perp*math.log(lam_perp)), s_grid))
    J_lm = (1.0 - J_test) / (-math.log(J_test))
    w_exact = P_m_test*(1.0 - J_test) + (2.0/3.0)*math.log(2.0)*J_lm*t_test
    assert abs(w_num - w_exact) < 1e-10
    variants = np.array([[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]], dtype=float) / math.sqrt(3.0)
    for nvec, expected in [
        (np.array([1,1,1])/math.sqrt(3.0), [1.0, -1/3, -1/3, -1/3]),
        (np.array([1,0,0], dtype=float),   [0.0, 0.0, 0.0, 0.0]),
        (np.array([1,1,0])/math.sqrt(2.0), [0.5, 0.5, -0.5, -0.5]),
    ]:
        p2s = sorted([0.5*(3.0*float(np.dot(nvec, u))**2 - 1.0) for u in variants], reverse=True)
        assert np.allclose(p2s, sorted(expected, reverse=True), atol=1e-14)
    A_bm_ref = ((2.0/3.0)*math.log(2.0)*J_lm) / (1.0 - J_test) - 2.0/3.0
    f_relax_ref = 6.0 / (2.0 * 250.0 * math.log(2.0))
    print(f"  Finite-strain Buerger: lam_111/lam_perp={aspect_ratio:.6f} (exact 1/2), |w_num - w_exact|={abs(w_num-w_exact):.2e}")
    print(f"  Buerger amplification A_BM(dV/V=-4.0%)={A_bm_ref:.2f} (1D relaxation fraction at t0=6 GPa, G=250 GPa: f_B2*={f_relax_ref*100:.2f}%)")

    def smith_eq1_corr(P): return 12931.0 * ((P - 525.5) / 310.0 + 1.0)**0.162
    T_s266, T_s490, T_s572, T_s1950 = smith_eq1_corr(266.0), smith_eq1_corr(490.0), smith_eq1_corr(572.0), smith_eq1_corr(1950.0)
    dTdP_s266 = 12931.0*(0.162/310.0)*((266.0-525.5)/310.0 + 1.0)**(0.162 - 1.0)
    dTdP_s525 = 12931.0*(0.162/310.0)
    assert abs(T_s266 - 9637.5) < 1.0 and abs(T_s490 - 12679.0) < 2.0 and abs(T_s572 - 13227.0) < 2.0
    print(f"  Smith (2026) Eq.(1) with '+1': T(266)={T_s266:.0f} K (pole at 215.5 GPa -> dT/dP={dTdP_s266:.1f} K/GPa), T(490)={T_s490:.0f}, T(572)={T_s572:.0f} (dT/dP_525={dTdP_s525:.2f}), T(1950)={T_s1950:.0f} K")

    # --------------------------------------------------------------------------
    # SUITE 3: MULTI-SEED GLOBAL MAP OPTIMIZATION (DE + CENTRAL-DIFF SLSQP)
    # --------------------------------------------------------------------------
    print("\n=== SUITE 3: MULTI-SEED GLOBAL MAP SOLUTIONS (3 INDEPENDENT SEEDS x 4 REGIMES), RESIDUALS & HUGONIOT ===", flush=True)
    t3 = time.time()
    map_tasks = [(reg, sd, True, True) for reg in ['I', 'II', 'IIIa', 'IIIb'] for sd in (42, 999, 2026)]
    map_results = _map_parallel(_run_map_seed_task, map_tasks, max_w=12)
    by_reg = {}
    for reg, sd, lp, x in map_results:
        by_reg.setdefault(reg, []).append((sd, lp, x))

    maps = {}
    map_lps = {}
    for reg in ['I', 'II', 'IIIa', 'IIIb']:
        items = sorted(by_reg[reg], key=lambda t: -t[1])
        best_sd, best_lp, best_x = items[0]
        lps_3 = [t[1] for t in items]
        ptps_3 = [float(extract_observables_batch(t[2][None, :], reg)['P_tp'][0]) for t in items]
        d_lp_3 = max(lps_3) - min(lps_3)
        d_ptp_3 = max(ptps_3) - min(ptps_3)
        assert d_lp_3 < 1e-3 and d_ptp_3 < 0.05, f"Multi-seed MAP disagreement in {reg}: dlogP={d_lp_3}, dP={d_ptp_3}"
        parts_ex = eval_lp_exact_parts(best_x, reg, use_priors=True, use_solid_bounds=True)
        assert parts_ex is not None and abs(parts_ex['tot'] - best_lp) < 1e-4
        obs = extract_single_full_hug(best_x, reg)
        assert obs['schrein_err'] < 1e-13 and obs['cc_err'] < 1e-3
        maps[reg] = best_x; map_lps[reg] = parts_ex['tot']
        print(f"  MAP {reg:4s} | logP={parts_ex['tot']:7.3f} (3-seed spread: dlogP={d_lp_3:.1e}, dP={d_ptp_3:.3f} GPa) | "
              f"TP=({obs['P_tp']:5.1f} GPa, {obs['T_tp']:5.0f} K) | dP/dT(tp={obs['dPdT_tp']:+5.1f}, avg={obs['dPdT_avg']:+5.1f}, 1.5-6k={obs['dPdT_15_60']:+5.1f}) | "
              f"m1={obs['m1']:4.1f} m2={obs['m2']:4.1f} | Hug(B12={obs['P_H12']:5.1f}, B2m={obs['P_Hm0']:5.1f}/{obs['T_Hm0']:5.0f}, Comp={obs['P_Hm1']:5.1f}/{obs['T_Hm1']:5.0f}) | "
              f"aB1={obs['a_b1']:.2f} t0={obs['t0']:.2f} | schr={obs['schrein_err']:.1e}", flush=True)

    # Residual audit across all 29 data points at MAP I & MAP II
    for reg in ('I', 'II'):
        b1, b2, liq = make_phases(maps[reg])
        _, V0_a, _, U0_a = b1.G_V_S_U(0.0, 300.0)
        z_all = []
        for P, T, s in zip(B1_MELT_P, B1_MELT_T, B1_MELT_S):
            Tm = safe_root(lambda t: liq.G_V_S_U(P,t)[0] - b1.G_V_S_U(P,t)[0], np.linspace(max(1800,T*0.6), T*1.4, 14))
            z_all.append((Tm - T)/s)
        for P, T, s in zip(B2_MELT_P, B2_MELT_T, B2_MELT_S):
            Tm = safe_root(lambda t: liq.G_V_S_U(P,t)[0] - b2.G_V_S_U(P,t)[0], np.linspace(T*0.6, T*1.4, 14))
            z_all.append((Tm - T)/s)
        for P, T, s in zip(LIQ_HUG_P, LIQ_HUG_T, LIQ_HUG_S):
            Th = safe_root(lambda t: (liq.G_V_S_U(P,t)[3]-U0_a) - 0.5*P*(V0_a-liq.G_V_S_U(P,t)[1]), np.geomspace(T*0.5, T*1.5, 14))
            z_all.append((Th - T)/s)
        for P, T, r, s in zip(LIQ_RHO_P, LIQ_RHO_T, LIQ_RHO_R, LIQ_RHO_S):
            z_all.append((M_MGO/liq.G_V_S_U(P,T)[1] - r)/s)
        chi2_29 = float(np.sum(np.array(z_all)**2)); max_z = float(np.max(np.abs(z_all)))
        assert max_z < 2.2 and chi2_29 < 16.0
        print(f"  Residual audit MAP {reg}: 29 data pts, chi2={chi2_29:.2f}, max|z|={max_z:.2f} sigma", flush=True)
    print(f"  Suite 3 completed in {time.time()-t3:.1f} s.", flush=True)

    # --------------------------------------------------------------------------
    # SUITE 4: LONG-CHAIN HYBRID ENSEMBLE MCMC (2x48 WALKERS, 2000 BURN + 4000 PROD)
    # --------------------------------------------------------------------------
    N_WALKERS, N_BURN, N_PROD, THIN = 48, 2000, 4000, 20
    print(f"\n=== SUITE 4: LONG-CHAIN HYBRID ENSEMBLE MCMC (2x{N_WALKERS} WALKERS, {N_BURN} BURN + {N_PROD} PROD = {2*N_WALKERS*N_PROD:,} DRAWS/REGIME) ===", flush=True)
    t4 = time.time()
    mcmc_tasks = []
    for idx, reg in enumerate(['I', 'II', 'IIIa', 'IIIb']):
        mcmc_tasks.append((reg, maps[reg], N_WALKERS, N_BURN, N_PROD, 2026 + idx*37, True))
        mcmc_tasks.append((reg, maps[reg], N_WALKERS, N_BURN, N_PROD, 9091 + idx*37, True))
    # Also run Regime I ablation without static/ramp solid bounds (Dubrovinskaia 2019 & Bausch 2026)
    mcmc_tasks.append(('I', maps['I'], N_WALKERS, N_BURN, N_PROD, 3031, False))
    mcmc_tasks.append(('I', maps['I'], N_WALKERS, N_BURN, N_PROD, 8081, False))
    mcmc_raw = _map_parallel(_run_mcmc_chain_task, mcmc_tasks, max_w=10)

    mcmc_groups = [
        ('I',                  'I',    mcmc_raw[0], mcmc_raw[1]),
        ('I (no static/ramp)', 'I',    mcmc_raw[8], mcmc_raw[9]),
        ('II',                 'II',   mcmc_raw[2], mcmc_raw[3]),
        ('IIIa',               'IIIa', mcmc_raw[4], mcmc_raw[5]),
        ('IIIb',               'IIIb', mcmc_raw[6], mcmc_raw[7]),
    ]

    for label, reg_key, (_, sd1, dt1, acc1, s1), (_, sd2, dt2, acc2, s2) in mcmc_groups:
        acc = 0.5 * (acc1 + acc2)
        D = s1.shape[2]
        taus_p = [0.5*(integrated_autocorr_time_ensemble(s1[:, :, j]) + integrated_autocorr_time_ensemble(s2[:, :, j])) for j in range(D)]
        rhats_p = [rhat_split_proper([s1[:, :, j], s2[:, :, j]]) for j in range(D)]
        s1_t = s1[::THIN]; s2_t = s2[::THIN]
        n_t, n_w = s1_t.shape[0], s1_t.shape[1]
        o1 = extract_observables_batch(s1_t.reshape(-1, D), reg_key)
        o2 = extract_observables_batch(s2_t.reshape(-1, D), reg_key)

        P1 = o1['P_tp'].reshape(n_t, n_w); P2 = o2['P_tp'].reshape(n_t, n_w)
        T1 = o1['T_tp'].reshape(n_t, n_w); T2 = o2['T_tp'].reshape(n_t, n_w)
        S1 = o1['dPdT_tp'].reshape(n_t, n_w); S2 = o2['dPdT_tp'].reshape(n_t, n_w)

        tau_P = 0.5*(integrated_autocorr_time_ensemble(P1) + integrated_autocorr_time_ensemble(P2)) * THIN
        tau_T = 0.5*(integrated_autocorr_time_ensemble(T1) + integrated_autocorr_time_ensemble(T2)) * THIN
        tau_S = 0.5*(integrated_autocorr_time_ensemble(S1) + integrated_autocorr_time_ensemble(S2)) * THIN
        rh_P = rhat_split_proper([P1, P2]); rh_T = rhat_split_proper([T1, T2]); rh_S = rhat_split_proper([S1, S2])
        ess_P = (2 * n_w * N_PROD) / tau_P
        ess_min_p = (2 * n_w * N_PROD) / max(taus_p)
        max_schr = max(float(np.max(o1['schrein_err'])), float(np.max(o2['schrein_err'])))
        max_cc = max(float(np.max(o1['cc_err'])), float(np.max(o2['cc_err'])))

        assert 0.15 <= acc <= 0.55, f"Bad acc={acc} for {label}"
        assert max(rhats_p) < 1.05 and max(rh_P, rh_T, rh_S) < 1.05, f"Poor Rhat for {label}"
        assert ess_min_p >= 200 and ess_P >= 600, f"Low ESS for {label}: {ess_min_p}, {ess_P}"
        assert max_schr < 1e-13 and max_cc < 1e-3, f"Closure error for {label}: schr={max_schr}, cc={max_cc}"

        def qstr(key, fmt=".1f", sign=False):
            arr = np.concatenate([o1[key], o2[key]])
            p025, p16, p50, p84, p975 = np.percentile(arr, [2.5, 15.865, 50.0, 84.135, 97.5])
            f0 = ("+" + fmt) if sign else fmt
            return f"{p50:{f0}} (+{p84-p50:{fmt}}/-{p50-p16:{fmt}}) [95%: {p025:{f0}}..{p975:{f0}}]"

        print(f"\n  REGIME {label} (acc={acc:.3f} | Split Rhat[P,T,dP/dT]=[{rh_P:.4f},{rh_T:.4f},{rh_S:.4f}], max param Rhat={max(rhats_p):.4f} | |dMean|={abs(P1.mean()-P2.mean()):.2f} GPa, {abs(T1.mean()-T2.mean()):.1f} K):", flush=True)
        print(f"    Autocorr tau_int   : params med={np.median(taus_p):.1f}, max={max(taus_p):.1f} steps (min ESS={ess_min_p:.0f}) | [P_tp,T_tp,dP/dT]=[{tau_P:.1f},{tau_T:.1f},{tau_S:.1f}] steps (ESS_P={ess_P:.0f})", flush=True)
        print(f"    P_tp (GPa)         : {qstr('P_tp', '.1f')}")
        print(f"    T_tp (K)           : {qstr('T_tp', '.0f')}")
        print(f"    dP/dT_tp (MPa/K)   : {qstr('dPdT_tp', '.1f', sign=True)}")
        print(f"    dP/dT_avg (MPa/K)  : {qstr('dPdT_avg', '.1f', sign=True)}")
        print(f"    dP/dT_1.5-6k(MPa/K): {qstr('dPdT_15_60', '.1f', sign=True)}")
        print(f"    P(300K), P(6000K)  : {qstr('P300', '.1f')} | {qstr('P6000', '.1f')}")
        print(f"    m1, m2 (K/GPa)     : m1={qstr('m1', '.1f')} | m2={qstr('m2', '.1f')}")
        print(f"    P_H12 (GPa)        : {qstr('P_H12', '.1f')} | a_B1(1e-5)={qstr('a_b1', '.2f')} | t0(GPa)={qstr('t0', '.2f')} | A_bm={qstr('A_bm', '.2f')}")
        print(f"    dV12(%), dS12      : {qstr('dV12_pct', '.2f')}% | {qstr('dS12', '.2f')} J/molK")
        print(f"    Max closure errors : Schreinemakers={max_schr:.2e} GPa/K, Clausius-Clapeyron={max_cc:.2e} MPa/K (N={2*n_t*n_w:,}, fb={o1['n_fallback']+o2['n_fallback']})", flush=True)
    print(f"\n  Suite 4 completed in {time.time()-t4:.1f} s.", flush=True)

    # --------------------------------------------------------------------------
    # SUITE 5: SENSITIVITIES & TRUE FULL-13-PARAMETER PROFILES IN P_tp
    # --------------------------------------------------------------------------
    print("\n=== SUITE 5: EOS / DATASET SENSITIVITY & TRUE FULL-13-PARAMETER PROFILES IN P_tp ===", flush=True)
    t5 = time.time()

    # 5a-c. EOS & dataset sensitivity MAPs via central-diff SLSQP
    lp_rt, x_rt = slsqp_central_map(maps['I'], 'I', c_RT=0.015, maxiter=200)
    o_rt = extract_single_full_hug(x_rt, 'I', c_RT=0.015)

    b2_nomid = B2_MELT_S.copy(); b2_nomid[1] = 1e6
    lp_nm, x_nm = slsqp_central_map(maps['I'], 'I', b2_sig_override=b2_nomid, maxiter=200)
    o_nm = extract_single_full_hug(x_nm, 'I')

    b2_nohan = B2_MELT_S.copy(); b2_nohan[3:] = 1e6
    lp_nh, x_nh = slsqp_central_map(maps['I'], 'I', b2_sig_override=b2_nohan, hansen_sig_override=np.array([1e6, 1e6]), maxiter=200)
    o_nh = extract_single_full_hug(x_nh, 'I')

    print(f"  Sensitivity (RT liquid c_RT=0.015): logP={lp_rt:6.2f}, TP=({o_rt['P_tp']:.1f} GPa, {o_rt['T_tp']:.0f} K), dP/dT_avg={o_rt['dPdT_avg']:+.1f} MPa/K")
    print(f"  Sensitivity (no Smith 525.5 mid)  : logP={lp_nm:6.2f}, TP=({o_nm['P_tp']:.1f} GPa, {o_nm['T_tp']:.0f} K), dP/dT_avg={o_nm['dPdT_avg']:+.1f} MPa/K")
    print(f"  Sensitivity (Smith-only B2 melt)  : logP={lp_nh:6.2f}, TP=({o_nh['P_tp']:.1f} GPa, {o_nh['T_tp']:.0f} K), dP/dT_avg={o_nh['dPdT_avg']:+.1f} MPa/K", flush=True)

    # 5d. TRUE full-13-parameter profiles in P_tp across [240, 490] GPa via exact bijection + outward SLSQP continuation
    P_grid = [240.0, 265.0, 280.0, 300.0, 320.0, 345.0, 370.0, 400.0, 425.0, 450.0, 462.0, 475.0, 490.0]
    ablation_maps = _map_parallel(_run_map_seed_task, [('I', 42, True, False), ('I', 42, False, False)], max_w=2)
    ref_configs = [
        ("[A] Full Regime I (melting + liq Hug/rho + static/ramp bounds + Gaussian priors)", True, True, map_lps['I'], maps['I'], False),
        ("[B] Regime I WITHOUT static/ramp bounds (melting + liq Hug/rho + Gaussian priors)", True, False, ablation_maps[0][2], ablation_maps[0][3], False),
        ("[C] PURE melting + liquid Hug/rho ONLY (no static/ramp bounds, no Gaussian priors)", False, False, ablation_maps[1][2], ablation_maps[1][3], True),
    ]

    branch_tasks = []
    for _, up, usb, _, rx, rev_p in ref_configs:
        o_r = extract_observables_batch(rx[None, :], 'I')
        Ptp_r, Ttp_r = float(o_r['P_tp'][0]), float(o_r['T_tp'][0])
        u_r = np.concatenate([[Ttp_r/1000.0], rx[1:4], rx[5:13]])
        i0 = int(np.argmin(np.abs(np.array(P_grid) - Ptp_r)))
        branch_tasks.append((list(reversed(P_grid[:i0+1])), u_r, up, usb, rev_p))
        branch_tasks.append((P_grid[i0:], u_r, up, usb, rev_p))

    # Run all 6 profile branches + 3 independent global DE cross-checks (Regime I at 265 & 462 GPa; Pure-data [C] at 462 GPa) in parallel!
    de_chk_tasks = [(265.0, 777, True, True), (462.0, 777, True, True), (462.0, 777, False, False)]
    n_w_p = min(9, os.cpu_count() or 1)
    if n_w_p > 1 and "fork" in mp.get_all_start_methods():
        with ProcessPoolExecutor(max_workers=n_w_p, mp_context=mp.get_context("fork")) as ex:
            fut_b = [ex.submit(_march_profile_branch, bt) for bt in branch_tasks]
            fut_d = [ex.submit(_de_profile_verify_task, dt) for dt in de_chk_tasks]
            branch_res = [f.result() for f in fut_b]
            de_chk_res = [f.result() for f in fut_d]
    else:
        branch_res = [_march_profile_branch(bt) for bt in branch_tasks]
        de_chk_res = [_de_profile_verify_task(dt) for dt in de_chk_tasks]

    prof_by_idx = {}
    for idx, (tag, up, usb, ref_lp, ref_x, _) in enumerate(ref_configs):
        by_P = {}
        for Pt, lp, th, u in branch_res[2*idx] + branch_res[2*idx + 1]:
            if Pt not in by_P or lp > by_P[Pt][0]:
                by_P[Pt] = (lp, th, u)
        prof_by_idx[idx] = by_P
        o_ref = extract_observables_batch(ref_x[None, :], 'I')
        ref_lp_ex = eval_lp_exact_parts(ref_x, 'I', use_priors=up, use_solid_bounds=usb)['tot']
        max_p = max(v[0] for v in by_P.values())
        ref_lp_use = max(ref_lp_ex, max_p)
        print(f"\n  {tag}", flush=True)
        print(f"  Global MAP: logP={ref_lp_use:.3f} at P_tp={float(o_ref['P_tp'][0]):.2f} GPa, T_tp={float(o_ref['T_tp'][0]):.1f} K", flush=True)
        print("  P_star   P_chk    T_tp   logP    2*dLnP  sqrt |  prior  melt+H  solidB |   dE    th2   gb2   aB1", flush=True)
        for Pt in P_grid:
            lp, th, u = by_P[Pt]
            o_p = extract_observables_batch(th[None, :], 'I')
            Pchk, Tchk = float(o_p['P_tp'][0]), float(o_p['T_tp'][0])
            assert abs(Pchk - Pt) < 1e-4, f"Profile constraint drift at {Pt}: {Pchk}"
            parts = eval_lp_exact_parts(th, 'I', use_priors=up, use_solid_bounds=usb)
            assert parts is not None and abs(parts['tot'] - lp) < 1e-4
            d2 = max(0.0, 2.0 * (ref_lp_use - parts['tot']))
            print(f"  {Pt:6.1f}  {Pchk:6.2f}  {Tchk:6.1f}  {parts['tot']:7.3f}  {d2:6.2f}  {math.sqrt(d2):4.2f} | "
                  f"{parts['prior']:+6.2f}  {parts['melt_hug']:+6.2f}  {parts['sb']:+6.2f} | "
                  f"{th[0]:+5.2f} {th[1]*100:5.1f} {th[2]:5.2f} {th[3]:5.2f}", flush=True)

    # Verify independent global DE cross-checks match outward continuation
    print("\n  Independent global DE+SLSQP profile cross-checks:", flush=True)
    for (Pt, _, up, usb), (_, lp_de, th_de, _) in zip(de_chk_tasks, de_chk_res):
        idx_c = 0 if (up and usb) else 2
        tag_c = "[A] Full Regime I" if idx_c == 0 else "[C] Pure-data only"
        ref_c = map_lps['I'] if idx_c == 0 else eval_lp_exact_parts(ref_configs[2][4], 'I', use_priors=False, use_solid_bounds=False)['tot']
        lp_cont = prof_by_idx[idx_c][Pt][0]
        assert abs(lp_de - lp_cont) < 0.03, f"Profile DE mismatch ({tag_c}) at {Pt}: DE={lp_de}, cont={lp_cont}"
        print(f"    {tag_c:18s} P_tp={Pt:5.1f} GPa: continuation={lp_cont:.4f} vs global DE={lp_de:.4f} (|diff|={abs(lp_de-lp_cont):.2e}, 2*dLnP={2*(ref_c-lp_de):.2f})", flush=True)

    # Box-bound sensitivity check on K0_L upper bound (84 -> 120 GPa) at P_tp = 462 GPa
    ub_wide = list(U_BOUNDS_12); ub_wide[5] = (0.45, 4.00)
    tb_wide = list(BOUNDS_13); tb_wide[6] = (0.45, 4.00)
    u462_init = prof_by_idx[0][462.0][2]
    lp_462_w, th_462_w, _ = slsqp_central_profile(u462_init, 462.0, True, True, u_bounds=ub_wide, th_bounds=tb_wide, maxiter=200, two_pass=True)
    lp_map_w, x_map_w = slsqp_central_map(maps['I'], 'I', bounds_override=tb_wide, maxiter=200)
    print(f"  Liquid K0_L<=120 GPa box-bound check: MAP logP={lp_map_w:.4f} (K0_L={x_map_w[6]*30:.1f} GPa), "
          f"462 GPa logP={lp_462_w:.4f} (K0_L={th_462_w[6]*30:.1f} GPa) -> 2*dLnP={2*(lp_map_w-lp_462_w):.2f} ({math.sqrt(2*(lp_map_w-lp_462_w)):.2f} sigma)", flush=True)

    print(f"  Suite 5 completed in {time.time()-t5:.1f} s.", flush=True)
    elapsed = time.time() - T_START_GLOBAL
    print(f"\nALL 5 VERIFICATION SUITES PASSED (EXIT 0) IN {elapsed:.1f} s.", flush=True)
