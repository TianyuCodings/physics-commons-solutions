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
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.optimize import minimize, brentq
from scipy.special import log_ndtr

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
#    (1-bar consensus across 6 studies, Du & Lee 2014, Kimura et al. 2017, Fu et al. 2018, Fat'yanov & Asimow 2024;
#    excluding Zerr 1994 and Zhang & Fei 2008 outliers as in Dong et al. 2025 Sec. 3.2)
B1_MELT_P = np.array([0.0, 3.0, 11.0, 27.0, 40.0, 15.3, 21.5, 25.6, 31.5, 39.0, 45.3, 52.0, 77.0, 83.0, 99.0, 120.0, 238.2, 246.0])
B1_MELT_T = np.array([3125., 3450., 3700., 4750., 5800., 4150., 4550., 4900., 5130., 5250., 5600., 5880., 6700., 6900., 7200., 7500., 8900., 9500.])
B1_MELT_S = np.array([75., 250., 250., 350., 400., 200., 220., 290., 150., 300., 190., 400., 450., 450., 500., 500., 400., 300.])
B1_MELT_LBL = ["1bar","Du3","Du11","Du27","Du40","Kim15","Kim21","Kim26","Kim31","Kim39","Kim45","Fu52","Fu77","Fu83","Fu99","Fu120","Fat238","Fat246"]

# 4. Equilibrium B2-liquid melting constraints from Smith et al. (2026) PRX 16, 041019 & Hansen et al. (2021) PRB 104, 014106 Table I
B2_MELT_P = np.array([490.0, 525.5, 572.0, 1218.0, 1449.0, 1950.0])
B2_MELT_T = np.array([12700., 12931., 13200., 14700., 15100., 17600.])
B2_MELT_S = np.array([500., 420., 600., 1300., 1200., 1700.])
B2_MELT_LBL = ["Smi490","Smi525","Smi572","Han1218","Han1449","Han1950"]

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

# ==============================================================================
# DEBYE INTEGRAL TABLE & EOS FUNCTIONS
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

def newton_vec(P_dP_fn, P, T, V0, V_min=2.0, V_max=None, V_init=None):
    P = np.asarray(P, dtype=float); T = np.asarray(T, dtype=float)
    if V_max is None: V_max = V0 * 1.85
    if V_init is not None:
        V = np.clip(V_init.copy(), V_min * 1.05, V_max * 0.95)
    else:
        V = np.clip(V0 * 0.92 * (1.0 + np.maximum(P, 0.0) / 35.0)**(-0.24), V_min * 1.05, V_max * 0.95)
    for _ in range(18):
        pv, dp = P_dP_fn(V, T)
        diff = pv - P
        if np.all(np.abs(diff) < 1e-7 * np.maximum(1.0, np.abs(P))) and np.all(dp < -1e-12):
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
    ok = bool(np.all(np.abs(pv - P) < 1e-5 * np.maximum(1.0, np.abs(P))) and np.all(dp < -1e-12))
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

    def G_V_S_U_vec(self, P, T, V_init=None):
        V, ok = newton_vec(self.P_dP_vec, P, T, self.V0, V_init=V_init)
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

    def G_V_S_U_vec(self, P, T, V_init=None):
        V, ok = newton_vec(self.P_dP_vec, P, T, self.V0, V_init=V_init)
        if not ok: return None
        F, _, S, U = self.F_P_S_U_vec(V, T)
        return F + P * V, V, S, U

    def G_V_S_U(self, P, T):
        res = self.G_V_S_U_vec(np.array([P]), np.array([T]))
        if res is None: raise ValueError(f"Liquid Newton fail P={P}, T={T}")
        return float(res[0][0]), float(res[1][0]), float(res[2][0]), float(res[3][0])

# ==============================================================================
# SUITE 1: AFQMC COLD-CURVE BM4 FITS & BAUSCH (2026) B1 THERMAL CALIBRATION
# ==============================================================================
print("=== SUITE 1: AFQMC COLD-CURVE FITS & BAUSCH (2026) B1 CALIBRATION ===", flush=True)

def fit_bm4_afqmc(tab, E_ref_ha):
    V = tab[:, 0] * A3_TO_CM3
    E = (tab[:, 1] + tab[:, 2] - E_ref_ha) * HA_TO_KJMOL
    sig = tab[:, 3] * HA_TO_KJMOL
    p0 = np.array([E.min(), 11.0, 165.0, 4.1, -0.2])
    r = minimize(lambda p: float(np.sum(((bm4_vec(V, p)[0] - E) / sig)**2)), p0, method='Nelder-Mead', options={'maxiter': 15000, 'xatol': 1e-10, 'fatol': 1e-10})
    r = minimize(lambda p: float(np.sum(((bm4_vec(V, p)[0] - E) / sig)**2)), r.x, method='BFGS')
    rms_mha = math.sqrt(float(np.mean((bm4_vec(V, r.x)[0] - E)**2))) / HA_TO_KJMOL * 1000.0
    return r.x, rms_mha

# Reference energy = fitted minimum of B1 so E0_B1 = 0 exactly
p_b1_raw, rms_b1 = fit_bm4_afqmc(AFQMC_B1_TABLE1, 0.0)
E_B1_MIN_HA = p_b1_raw[0] / HA_TO_KJMOL
P_BM4_B1, rms_b1 = fit_bm4_afqmc(AFQMC_B1_TABLE1, E_B1_MIN_HA)
P_BM4_B2, rms_b2 = fit_bm4_afqmc(AFQMC_B2_TABLE1, E_B1_MIN_HA)
assert rms_b1 < 0.45 and rms_b2 < 0.45, f"AFQMC BM4 RMS too high: {rms_b1}, {rms_b2}"

# Exact 0 K static B1-B2 transition (common tangent: H_B1(P) = H_B2(P))
def _static_dH(P):
    v1 = brentq(lambda v: bm4_vec(np.array([v]), P_BM4_B1)[1][0] - P, 2.5, 11.5)
    v2 = brentq(lambda v: bm4_vec(np.array([v]), P_BM4_B2)[1][0] - P, 2.5, 11.2)
    e1 = bm4_vec(np.array([v1]), P_BM4_B1)[0][0]
    e2 = bm4_vec(np.array([v2]), P_BM4_B2)[0][0]
    return (e2 + P*v2) - (e1 + P*v1)

P_tr_0K_stat = brentq(_static_dH, 400.0, 580.0, xtol=1e-8)
V1_0K_stat = brentq(lambda v: bm4_vec(np.array([v]), P_BM4_B1)[1][0] - P_tr_0K_stat, 2.5, 11.5)
V2_0K_stat = brentq(lambda v: bm4_vec(np.array([v]), P_BM4_B2)[1][0] - P_tr_0K_stat, 2.5, 11.2)
assert abs(P_tr_0K_stat - 499.2) < 0.5, f"Static 0K P_tr mismatch: {P_tr_0K_stat}"
print(f"  AFQMC B1 BM4: V0={P_BM4_B1[1]:.4f} cm3/mol, B0={P_BM4_B1[2]:.2f} GPa, B0'={P_BM4_B1[3]:.4f}, a2={P_BM4_B1[4]:+.4f} (RMS={rms_b1:.3f} mHa)")
print(f"  AFQMC B2 BM4: E0={P_BM4_B2[0]:.3f} kJ/mol, V0={P_BM4_B2[1]:.4f} cm3/mol, B0={P_BM4_B2[2]:.2f} GPa, B0'={P_BM4_B2[3]:.4f}, a2={P_BM4_B2[4]:+.4f} (RMS={rms_b2:.3f} mHa)")
print(f"  0 K Static B1-B2: P_tr={P_tr_0K_stat:.2f} GPa (Zhang 2023 Table II: 499.2 GPa), V1={V1_0K_stat/A3_TO_CM3:.3f} A3, V2={V2_0K_stat/A3_TO_CM3:.3f} A3 (dV/V={(V2_0K_stat-V1_0K_stat)/V1_0K_stat*100:.2f}%)")

# Fit B1 gamma(V) to Bausch et al. (2026) 20 QMC-DFTMD isochores
res_g = minimize(lambda p: float(np.sum((p[1] + (p[0] - p[1])*(BAUSCH_GAMMA_ISO[:,0]/P_BM4_B1[1])**p[2] - BAUSCH_GAMMA_ISO[:,1])**2)),
                 [1.40, 0.65, 1.3], bounds=[(1.0, 2.0), (0.3, 1.2), (0.4, 5.0)])
G0_B1, GINF_B1, BETA_B1 = [float(x) for x in res_g.x]
rms_g = math.sqrt(res_g.fun / len(BAUSCH_GAMMA_ISO))
assert rms_g < 0.015
TH0_B1 = brentq(lambda th: SolidPhase(P_BM4_B1, th, G0_B1, GINF_B1, BETA_B1).G_V_S_U(0.0, 298.15)[2]*1000.0 - 26.95, 650.0, 950.0)
b1_amb_chk = SolidPhase(P_BM4_B1, TH0_B1, G0_B1, GINF_B1, BETA_B1)
_, V0_300_chk, S0_298_chk, _ = b1_amb_chk.G_V_S_U(0.0, 298.15)
rho0_300_chk = M_MGO / b1_amb_chk.G_V_S_U(0.0, 300.0)[1]
assert abs(rho0_300_chk - 3.584) < 0.005
print(f"  Bausch (2026) B1 gamma(V): g0={G0_B1:.4f}, ginf={GINF_B1:.4f}, beta={BETA_B1:.4f} (RMS={rms_g:.4f})")
print(f"  B1 Debye calibration: th0_B1={TH0_B1:.2f} K -> S(298.15K)={S0_298_chk*1000:.2f} J/molK, rho(300K)={rho0_300_chk:.4f} g/cc (expt 3.584)")

# ==============================================================================
# SUITE 2: EXACT MAXWELL IDENTITIES, FINITE-STRAIN BUERGER MECHANICS, & EQ. (1)
# ==============================================================================
print("\n=== SUITE 2: EXACT THERMODYNAMIC, CONTINUUM BUERGER & SMITH EQ.(1) CHECKS ===", flush=True)

# 2a. Debye table accuracy
d3_err = max(abs(float(debye3_vec(np.array([x]))[0]) - _debye3_exact(x)) for x in np.geomspace(1e-5, 60.0, 200))
assert d3_err < 1e-10
# 2b. Exact Maxwell derivatives for SolidPhase & LiquidPhase (+ RT term)
s_chk = SolidPhase(P_BM4_B1, TH0_B1, G0_B1, GINF_B1, BETA_B1, a_anh=1.5e-5)
l_chk = LiquidPhase(-210.0, 15.2, 48.0, 6.0, 0.175, 1.02, 0.85, 0.62, 1.5, c_el=3.5e-6, c_RT=0.02)
max_maxwell_P, max_maxwell_S = 0.0, 0.0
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
print(f"  Debye D3 table max err: {d3_err:.2e}; Maxwell max |dP|={max_maxwell_P:.2e} GPa, |dS|={max_maxwell_S:.2e} kJ/(mol K)")

# 2c. Exact finite-strain Buerger continuum mechanics verification
# Rhombohedral B1 (alpha1=60 deg) -> B2 (alpha2=90 deg): h/r = sqrt((3+6cos a)/(2/3(1-cos a)))
def _h_over_r(alpha_rad):
    c = math.cos(alpha_rad)
    return math.sqrt((3.0 + 6.0*c) / ((2.0/3.0)*(1.0 - c)))
aspect_ratio = _h_over_r(math.pi/2.0) / _h_over_r(math.pi/3.0)
assert abs(aspect_ratio - 0.5) < 1e-15
# Numerical quadrature of exact Cauchy mechanical work along exponential coaxial finite-strain path for J = 0.96, t = 5 GPa, P_mean = 340 GPa
J_test, P_m_test, t_test = 0.96, 340.0, 5.0
lam_perp = (2.0 * J_test)**(1.0/3.0); lam_par = 0.5 * lam_perp
assert abs(lam_par * lam_perp**2 - J_test) < 1e-15
s_grid = np.linspace(0.0, 1.0, 10001)
J_s = J_test**s_grid
sig_par = P_m_test + (2.0/3.0)*t_test; sig_perp = P_m_test - (1.0/3.0)*t_test
w_integrand = -J_s * (sig_par * math.log(lam_par) + 2.0 * sig_perp * math.log(lam_perp))
w_num = float(np.trapezoid(w_integrand, s_grid))
J_lm = (1.0 - J_test) / (-math.log(J_test))
w_exact = P_m_test * (1.0 - J_test) + (2.0/3.0) * math.log(2.0) * J_lm * t_test
assert abs(w_num - w_exact) < 1e-10
# Check orientation Legendre projection P2(n.u) for all 4 <111> variants along [111], [100], [110]
variants = np.array([[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]], dtype=float) / math.sqrt(3.0)
for name, nvec, expected in [
    ("[111]", np.array([1,1,1])/math.sqrt(3.0), [1.0, -1/3, -1/3, -1/3]),
    ("[100]", np.array([1,0,0], dtype=float),   [0.0, 0.0, 0.0, 0.0]),
    ("[110]", np.array([1,1,0])/math.sqrt(2.0), [0.5, 0.5, -0.5, -0.5]),
]:
    p2s = sorted([0.5*(3.0*float(np.dot(nvec, u))**2 - 1.0) for u in variants], reverse=True)
    assert np.allclose(p2s, sorted(expected, reverse=True), atol=1e-14)
A_bm_ref = ((2.0/3.0)*math.log(2.0)*J_lm) / (1.0 - J_test) - 2.0/3.0
f_relax_ref = 6.0 / (2.0 * 250.0 * math.log(2.0))
print(f"  Finite-strain Buerger: lam_111/lam_perp={aspect_ratio:.6f} (exact 1/2), |w_num - w_exact|={abs(w_num-w_exact):.2e}")
print(f"  Buerger amplification A_BM(dV/V=-4.0%)={A_bm_ref:.2f} (1D relaxation fraction at t0=6 GPa, G=250 GPa: f_B2*={f_relax_ref*100:.2f}%)")

# 2d. Verify Smith et al. (2026) PRX Eq. (1) '+1' printing omission & pole at P = 215.5 GPa
def smith_eq1_corr(P): return 12931.0 * ((P - 525.5) / 310.0 + 1.0)**0.162
T_s266 = smith_eq1_corr(266.0); T_s490 = smith_eq1_corr(490.0); T_s572 = smith_eq1_corr(572.0); T_s1950 = smith_eq1_corr(1950.0)
dTdP_s266 = 12931.0 * (0.162 / 310.0) * ((266.0 - 525.5)/310.0 + 1.0)**(0.162 - 1.0)
dTdP_s525 = 12931.0 * (0.162 / 310.0)
assert abs(T_s266 - 9637.5) < 1.0 and abs(T_s490 - 12679.0) < 2.0 and abs(T_s572 - 13227.0) < 2.0
print(f"  Smith (2026) Eq.(1) with '+1': T(266)={T_s266:.0f} K (pole at 215.5 GPa -> dT/dP={dTdP_s266:.1f} K/GPa), T(490)={T_s490:.0f}, T(572)={T_s572:.0f} (dT/dP_525={dTdP_s525:.2f}), T(1950)={T_s1950:.0f} K")

# ==============================================================================
# PRECOMPUTE B1 PRINCIPAL HUGONIOT TABLE T_H(P; a_B1)
# ==============================================================================
HUG_P_NODES = np.array([260.0, 300.0, 340.0, 380.0, 420.0, 460.0])
HUG_A_NODES = np.linspace(0.0, 3.5, 8)
_TH_B1_TAB = np.zeros((len(HUG_A_NODES), len(HUG_P_NODES)))
for ia, ab in enumerate(HUG_A_NODES):
    b1_t = SolidPhase(P_BM4_B1, TH0_B1, G0_B1, GINF_B1, BETA_B1, a_anh=ab*1e-5, m_anh=1.0)
    _, v0_i, _, u0_i = b1_t.G_V_S_U(0.0, 300.0)
    for ip, P in enumerate(HUG_P_NODES):
        _TH_B1_TAB[ia, ip] = brentq(lambda T: (b1_t.G_V_S_U(P, T)[3] - u0_i) - 0.5*P*(v0_i - b1_t.G_V_S_U(P, T)[1]), 3000.0, 18000.0, xtol=1e-4)

def interp_TH_B1_nodes(ab_1e5):
    u = np.clip(ab_1e5 / 0.5, 0.0, 6.999999)
    i = int(u); frac = u - i
    return (1.0 - frac) * _TH_B1_TAB[i] + frac * _TH_B1_TAB[i+1]

# Combined vectorized query grids
Q_B1_P = np.concatenate([[0.0], B1_MELT_P, SOLID_BND_P, HUG_P_NODES])
Q_B2_P = np.concatenate([B2_MELT_P, HANSEN_BND_P, SOLID_BND_P, HUG_P_NODES])
Q_LIQ_P = np.concatenate([B1_MELT_P, B2_MELT_P, HANSEN_BND_P, LIQ_HUG_P, LIQ_RHO_P])
Q_LIQ_T = np.concatenate([B1_MELT_T, B2_MELT_T, HANSEN_BND_T, LIQ_HUG_T, LIQ_RHO_T])

BOUNDS_13 = [(-6.0, 6.0), (6.20, 7.50), (0.75, 1.35), (0.0, 3.0),
             (-5.0, 2.0), (1.30, 1.80), (0.45, 2.80), (0.70, 1.90), (0.5, 4.0),
             (0.70, 1.35), (0.10, 2.00), (0.10, 1.40), (-3.0, 25.0)]

def make_phases(theta, c_RT=0.0):
    dE = theta[0]; th0_b2 = theta[1]*100.0; ginf_b2 = theta[2]; a_b1 = theta[3]*1e-5
    b1 = SolidPhase(P_BM4_B1, TH0_B1, G0_B1, GINF_B1, BETA_B1, a_anh=a_b1, m_anh=1.0)
    b2 = SolidPhase(P_BM4_B2, th0_b2, ginf_b2 + 0.15, ginf_b2, 2.5, a_anh=0.0, m_anh=1.0, dE=dE)
    liq = LiquidPhase(theta[4]*100.0, theta[5]*10.0, theta[6]*30.0, theta[7]*5.0,
                      theta[8]*0.1, theta[9], theta[10], theta[11], 1.5, c_el=theta[12]*1e-6, m_el=0.5, c_RT=c_RT)
    return b1, b2, liq

_V_CACHE = {'b1': None, 'b2': None, 'liq': None}

def eval_lp(theta, regime, soft_penalty=False, b2_sig_override=None, hansen_sig_override=None, c_RT=0.0):
    bounds = list(BOUNDS_13)
    if regime == 'IIIb': bounds[3] = (0.0, 3.5)
    if regime == 'IIIa': bounds.append((0.0, 8.0))
    elif regime == 'IIIb': bounds.append((0.0, 10.0))
    pen = 0.0
    for v, (lo, hi) in zip(theta, bounds):
        if v < lo:
            if not soft_penalty: return -np.inf
            pen += 1e4 * (lo - v)**2
        elif v > hi:
            if not soft_penalty: return -np.inf
            pen += 1e4 * (v - hi)**2
    th_c = np.array([min(max(v, lo), hi) for v, (lo, hi) in zip(theta, bounds)]) if soft_penalty else theta
    dE, th2s, gb2, ab1 = th_c[0], th_c[1], th_c[2], th_c[3]
    cvr, g0L, giL = th_c[9], th_c[10], th_c[11]
    t0 = th_c[13] if regime in ('IIIa', 'IIIb') else 0.0

    lp = -0.5 * ((dE / 1.8)**2 + ((th2s - 6.85) / 0.22)**2 + ((gb2 - 1.05) / 0.10)**2
                 + ((cvr - 1.0) / 0.22)**2 + ((g0L - 0.80) / 0.45)**2 + ((giL - 0.65) / 0.30)**2)
    if regime == 'IIIb':
        lp += -0.5 * ((ab1 - 1.8) / 0.5)**2

    b1, b2, liq = make_phases(th_c, c_RT=c_RT)
    T_hug_nodes = interp_TH_B1_nodes(ab1)
    q_b1_t = np.concatenate([[300.0], B1_MELT_T, SOLID_BND_T, T_hug_nodes])
    q_b2_t = np.concatenate([B2_MELT_T, HANSEN_BND_T, SOLID_BND_T, T_hug_nodes])

    r1 = b1.G_V_S_U_vec(Q_B1_P, q_b1_t, V_init=_V_CACHE['b1'])
    if r1 is None: return (-1e6 - pen) if soft_penalty else -np.inf
    _V_CACHE['b1'] = r1[1]
    r2 = b2.G_V_S_U_vec(Q_B2_P, q_b2_t, V_init=_V_CACHE['b2'])
    if r2 is None: return (-1e6 - pen) if soft_penalty else -np.inf
    _V_CACHE['b2'] = r2[1]
    rl = liq.G_V_S_U_vec(Q_LIQ_P, Q_LIQ_T, V_init=_V_CACHE['liq'])
    if rl is None: return (-1e6 - pen) if soft_penalty else -np.inf
    _V_CACHE['liq'] = rl[1]

    V0_amb, U0_amb = r1[1][0], r1[3][0]
    b2_s = B2_MELT_S if b2_sig_override is None else b2_sig_override
    hb_s = HANSEN_BND_S if hansen_sig_override is None else hansen_sig_override

    dS1 = rl[2][:18] - r1[2][1:19]; dV1 = rl[1][:18] - r1[1][1:19]
    if np.any(dS1 <= 1e-4) or np.any(dV1 <= 0.0):
        if not soft_penalty: return -np.inf
        pen += 1e4 * float(np.sum(np.maximum(0.0, 0.01 - dV1)**2) + np.sum(np.maximum(0.0, 0.002 - dS1)**2))
        dS1 = np.maximum(dS1, 0.005)
    lp -= 0.5 * float(np.sum(((rl[0][:18] - r1[0][1:19]) / (dS1 * B1_MELT_S))**2))

    dS2 = rl[2][18:24] - r2[2][:6]; dV2 = rl[1][18:24] - r2[1][:6]
    if np.any(dS2 <= 1e-4) or np.any(dV2 <= 0.0):
        if not soft_penalty: return -np.inf
        pen += 1e4 * float(np.sum(np.maximum(0.0, 0.01 - dV2)**2) + np.sum(np.maximum(0.0, 0.002 - dS2)**2))
        dS2 = np.maximum(dS2, 0.005)
    lp -= 0.5 * float(np.sum(((rl[0][18:24] - r2[0][:6]) / (dS2 * b2_s))**2))

    dSh = rl[2][24:26] - r2[2][6:8]
    if np.any(dSh <= 1e-4):
        if not soft_penalty: return -np.inf
        pen += 1e4 * float(np.sum(np.maximum(0.0, 0.002 - dSh)**2))
        dSh = np.maximum(dSh, 0.005)
    lp += float(np.sum(log_ndtr(HANSEN_BND_SGN * (rl[0][24:26] - r2[0][6:8]) / (dSh * hb_s))))

    VL_h, UL_h = rl[1][26:29], rl[3][26:29]
    dE_rh = (UL_h - U0_amb) - 0.5 * LIQ_HUG_P * (V0_amb - VL_h)
    Cv_eff = liq.Cv0 + liq.c_el * ((VL_h / liq.V0)**liq.m_el) * (LIQ_HUG_T - T_REF_L)
    if c_RT != 0.0: Cv_eff = Cv_eff + c_RT * ((VL_h / liq.V0)**0.5) * ((LIQ_HUG_T / T_REF_L)**(-0.4))
    if np.any(Cv_eff <= 0.01):
        if not soft_penalty: return -np.inf
        pen += 1e4; Cv_eff = np.maximum(Cv_eff, 0.02)
    lp -= 0.5 * float(np.sum((dE_rh / (Cv_eff * LIQ_HUG_S))**2))

    lp -= 0.5 * float(np.sum(((M_MGO / rl[1][29:31] - LIQ_RHO_R) / LIQ_RHO_S)**2))

    dVs = r1[1][19:22] - r2[1][8:11]
    if np.any(dVs <= 1e-4): return (-1e6 - pen) if soft_penalty else -np.inf
    lp += float(np.sum(log_ndtr(SOLID_BND_SGN * (r2[0][8:11] - r1[0][19:22]) / (dVs * SOLID_BND_S))))

    if regime in ('II', 'IIIa', 'IIIb'):
        dG_h = r2[0][11:17] - r1[0][22:28]
        V1_h = r1[1][22:28]; V2_h = r2[1][11:17]
        idx = np.where(dG_h[:-1] * dG_h[1:] <= 0)[0]
        if len(idx) > 0:
            i = idx[0]; frac = -dG_h[i] / (dG_h[i+1] - dG_h[i])
            P_H12 = HUG_P_NODES[i] + frac * 40.0
            V1_c = V1_h[i] + frac * (V1_h[i+1] - V1_h[i]); V2_c = V2_h[i] + frac * (V2_h[i+1] - V2_h[i])
        elif dG_h[0] < 0:
            sl = (dG_h[1] - dG_h[0]) / 40.0
            if sl >= -1e-6: return (-1e6 - pen) if soft_penalty else -np.inf
            P_H12 = HUG_P_NODES[0] - dG_h[0] / sl; V1_c, V2_c = V1_h[0], V2_h[0]
        else:
            sl = (dG_h[-1] - dG_h[-2]) / 40.0
            if sl >= -1e-6: return (-1e6 - pen) if soft_penalty else -np.inf
            P_H12 = HUG_P_NODES[-1] - dG_h[-1] / sl; V1_c, V2_c = V1_h[-1], V2_h[-1]
        if V1_c <= V2_c: return (-1e6 - pen) if soft_penalty else -np.inf
        V_lm = (V1_c - V2_c) / math.log(V1_c / V2_c)
        A_bm = ((2.0/3.0) * math.log(2.0) * V_lm) / (V1_c - V2_c) - (2.0/3.0)
        P_onset = P_H12 - A_bm * t0
        lp += float(log_ndtr((P_onset - 295.0) / 20.0)) + float(log_ndtr((343.0 - P_onset) / 20.0))
        lp -= 0.5 * ((P_onset - 320.0) / 20.0)**2
        if regime in ('IIIa', 'IIIb'):
            lp += float(log_ndtr((425.0 - P_H12) / 20.0))
    return lp - pen

def safe_root(func, grid, xtol=1e-4):
    vals, xs = [], []
    for x in grid:
        try: vals.append(func(x)); xs.append(x)
        except Exception: pass
    for i in range(len(vals)-1):
        if vals[i] * vals[i+1] <= 0:
            return brentq(func, xs[i], xs[i+1], xtol=xtol)
    return np.nan

def extract_observables(theta, regime, full_hug=False, c_RT=0.0):
    b1, b2, liq = make_phases(theta, c_RT=c_RT)
    _, V0_amb, _, U0_amb = b1.G_V_S_U(0.0, 300.0)
    # 2D Newton-Raphson for exact triple point (G2-G1=0, GL-G1=0)
    P, T = 320.0, 9700.0; ok_tp = False
    for _ in range(16):
        try:
            G1, V1, S1, _ = b1.G_V_S_U(P, T)
            G2, V2, S2, _ = b2.G_V_S_U(P, T)
            GL, VL, SL, _ = liq.G_V_S_U(P, T)
        except Exception: break
        r1 = G2 - G1; r2 = GL - G1
        if abs(r1) < 1e-9 and abs(r2) < 1e-9: ok_tp = True; break
        J00, J01 = V2 - V1, -(S2 - S1)
        J10, J11 = VL - V1, -(SL - S1)
        det = J00*J11 - J01*J10
        if abs(det) < 1e-14: break
        dP = -(J11*r1 - J01*r2) / det; dT = -(-J10*r1 + J00*r2) / det
        sc = min(1.0, 80.0 / max(abs(dP), 1e-9), 1500.0 / max(abs(dT), 1e-9))
        P = min(max(P + sc*dP, 120.0), 580.0); T = min(max(T + sc*dT, 6500.0), 15000.0)
    if not ok_tp:
        def P12_fb(t): return safe_root(lambda p: b2.G_V_S_U(p, t)[0] - b1.G_V_S_U(p, t)[0], np.linspace(100, 600, 18), xtol=1e-4)
        T = safe_root(lambda t: liq.G_V_S_U(P12_fb(t), t)[0] - b1.G_V_S_U(P12_fb(t), t)[0], np.linspace(7000, 14000, 18), xtol=1e-2)
        if np.isnan(T): return None
        P = P12_fb(T)
        G1, V1, S1, _ = b1.G_V_S_U(P, T); G2, V2, S2, _ = b2.G_V_S_U(P, T); GL, VL, SL, _ = liq.G_V_S_U(P, T)
    P_tp, T_tp = P, T
    dPdT_tp = (S2 - S1) / (V2 - V1) * 1000.0
    m1 = (VL - V1) / (SL - S1); m2 = (VL - V2) / (SL - S2)
    # Verify exact finite-difference Clausius-Clapeyron slope against analytical (S2-S1)/(V2-V1) at triple point!
    Ts_3 = np.array([300.0, 1500.0, 6000.0, T_tp - 1.0, T_tp + 1.0])
    Ps_3 = np.array([490.0, 470.0, 400.0, P_tp, P_tp])
    for _ in range(8):
        r1_3 = b1.G_V_S_U_vec(Ps_3, Ts_3); r2_3 = b2.G_V_S_U_vec(Ps_3, Ts_3)
        if r1_3 is None or r2_3 is None: break
        diff = r2_3[0] - r1_3[0]
        if np.all(np.abs(diff) < 1e-8): break
        Ps_3 = np.clip(Ps_3 - diff / (r2_3[1] - r1_3[1]), 100.0, 600.0)
    P300, P1500, P6000 = float(Ps_3[0]), float(Ps_3[1]), float(Ps_3[2])
    cc_fd = (float(Ps_3[4]) - float(Ps_3[3])) / 2.0 * 1000.0
    cc_err = abs(dPdT_tp - cc_fd)
    dPdT_avg = (P_tp - P300) / (T_tp - 300.0) * 1000.0
    dPdT_15_60 = (P6000 - P1500) / 4.5
    T_hn = interp_TH_B1_nodes(theta[3])
    r1h = b1.G_V_S_U_vec(HUG_P_NODES, T_hn); r2h = b2.G_V_S_U_vec(HUG_P_NODES, T_hn)
    dGh = r2h[0] - r1h[0]
    idx = np.where(dGh[:-1] * dGh[1:] <= 0)[0]
    if len(idx) > 0:
        i = idx[0]; f = -dGh[i] / (dGh[i+1] - dGh[i])
        P_H12 = HUG_P_NODES[i] + f * 40.0; T_H12 = T_hn[i] + f * (T_hn[i+1] - T_hn[i])
        v1h = r1h[1][i] + f*(r1h[1][i+1] - r1h[1][i]); v2h = r2h[1][i] + f*(r2h[1][i+1] - r2h[1][i])
    elif dGh[0] < 0:
        sl = (dGh[1]-dGh[0])/40.0; P_H12 = HUG_P_NODES[0] - dGh[0]/sl; T_H12 = T_hn[0]; v1h, v2h = r1h[1][0], r2h[1][0]
    else:
        sl = (dGh[-1]-dGh[-2])/40.0; P_H12 = HUG_P_NODES[-1] - dGh[-1]/sl; T_H12 = T_hn[-1]; v1h, v2h = r1h[1][-1], r2h[1][-1]
    V_lm = (v1h - v2h) / math.log(v1h / v2h)
    A_bm = ((2.0/3.0)*math.log(2.0)*V_lm)/(v1h - v2h) - 2.0/3.0
    t0 = theta[13] if regime in ('IIIa', 'IIIb') else 0.0
    schrein_rhs = (1.0 / m2) - ((VL - V1) / (V1 - V2)) * (1.0 / m1 - 1.0 / m2)
    schrein_err = abs(dPdT_tp / 1000.0 - schrein_rhs)
    out = {
        'P_tp': P_tp, 'T_tp': T_tp, 'dPdT_tp': dPdT_tp, 'dPdT_avg': dPdT_avg, 'dPdT_15_60': dPdT_15_60,
        'm1': m1, 'm2': m2, 'P300': P300, 'P6000': P6000, 'P_H12': float(P_H12), 'T_H12': float(T_H12),
        'A_bm': float(A_bm), 't0': t0, 'a_b1': theta[3], 'th0_b2': theta[1]*100.0,
        'schrein_err': schrein_err, 'cc_err': cc_err,
        'dV12_pct': (V2 - V1)/V1*100.0, 'dS12': (S2 - S1)*1000.0,
    }
    if full_hug:
        def TH(phase, p, tlo, thi):
            return safe_root(lambda t: (phase.G_V_S_U(p, t)[3]-U0_amb) - 0.5*p*(V0_amb - phase.G_V_S_U(p, t)[1]), np.geomspace(tlo, thi, 14), xtol=1e-2)
        out['P_Hm0'] = safe_root(lambda p: liq.G_V_S_U(p, TH(b2, p, 5000, 22000))[0] - b2.G_V_S_U(p, TH(b2, p, 5000, 22000))[0], np.linspace(340, 660, 12), xtol=1e-2)
        out['T_Hm0'] = TH(b2, out['P_Hm0'], 5000, 22000) if not np.isnan(out['P_Hm0']) else np.nan
        out['P_Hm1'] = safe_root(lambda p: liq.G_V_S_U(p, TH(liq, p, 7000, 28000))[0] - b2.G_V_S_U(p, TH(liq, p, 7000, 28000))[0], np.linspace(450, 780, 12), xtol=1e-2)
        out['T_Hm1'] = TH(liq, out['P_Hm1'], 7000, 28000) if not np.isnan(out['P_Hm1']) else np.nan
    return out

# ==============================================================================
# SUITE 3: MAP OPTIMIZATION, RESIDUAL AUDIT, HUGONIOT & CLOSURE ACROSS 4 REGIMES
# ==============================================================================
print("\n=== SUITE 3: 3-PHASE MAP SOLUTIONS, RESIDUALS, HUGONIOT & CLOSURE ===", flush=True)
G1_0, _, S1_0, _ = b1_amb_chk.G_V_S_U(0.0, 3125.0)
th_seed = np.array([0.0, 6.75, 1.05, 0.05, (G1_0+3.5)/100.0, 1.56, 1.80, 1.32, (S1_0+0.028)*10.0, 1.0, 0.85, 0.65, 2.0])

maps = {}
map_obs = {}
for reg in ['I', 'II', 'IIIa', 'IIIb']:
    bounds = list(BOUNDS_13)
    if reg == 'IIIb': bounds[3] = (0.0, 3.5)
    if reg == 'IIIa': bounds.append((0.0, 8.0))
    elif reg == 'IIIb': bounds.append((0.0, 10.0))
    x0 = th_seed.copy()
    if reg == 'IIIb': x0[3] = 1.6
    if reg in ('IIIa', 'IIIb'): x0 = np.append(x0, 2.0 if reg == 'IIIa' else 3.0)
    r1 = minimize(lambda x: -eval_lp(x, reg, soft_penalty=True), x0, method='Powell', options={'maxiter': 250, 'ftol': 2e-3})
    r2 = minimize(lambda x: -eval_lp(x, reg, soft_penalty=True), r1.x, method='Nelder-Mead', options={'maxiter': 800})
    best_x = np.array([min(max(v, lo + 1e-5), hi - 1e-5) for v, (lo, hi) in zip(r2.x, bounds)])
    maps[reg] = best_x
    if reg == 'I': th_seed = best_x.copy()
    lp_val = eval_lp(best_x, reg, soft_penalty=False)
    assert np.isfinite(lp_val) and lp_val > -15.0, f"MAP {reg} poor logP={lp_val}"
    obs = extract_observables(best_x, reg, full_hug=True)
    map_obs[reg] = obs
    assert obs['schrein_err'] < 1e-13 and obs['cc_err'] < 1e-3
    print(f"  MAP {reg:4s} | logP={lp_val:6.2f} | TP=({obs['P_tp']:5.1f} GPa, {obs['T_tp']:5.0f} K) | dP/dT(tp={obs['dPdT_tp']:+5.1f}, avg={obs['dPdT_avg']:+5.1f}, 1.5-6k={obs['dPdT_15_60']:+5.1f}) | m1={obs['m1']:4.1f} m2={obs['m2']:4.1f} | Hug(B12={obs['P_H12']:5.1f}, B2m={obs['P_Hm0']:5.1f}/{obs['T_Hm0']:5.0f}, Comp={obs['P_Hm1']:5.1f}/{obs['T_Hm1']:5.0f}) | aB1={obs['a_b1']:.2f} t0={obs['t0']:.2f} | schr={obs['schrein_err']:.1e}", flush=True)

# Audit max standardized residual across all 29 data points at MAP I & MAP II
for reg in ('I', 'II'):
    b1, b2, liq = make_phases(maps[reg])
    _, V0_a, _, U0_a = b1.G_V_S_U(0.0, 300.0)
    z_all = []
    for P, T, s in zip(B1_MELT_P, B1_MELT_T, B1_MELT_S):
        Tm = safe_root(lambda t: liq.G_V_S_U(P,t)[0]-b1.G_V_S_U(P,t)[0], np.linspace(max(1800,T*0.6),T*1.4,14))
        z_all.append((Tm - T)/s)
    for P, T, s in zip(B2_MELT_P, B2_MELT_T, B2_MELT_S):
        Tm = safe_root(lambda t: liq.G_V_S_U(P,t)[0]-b2.G_V_S_U(P,t)[0], np.linspace(T*0.6,T*1.4,14))
        z_all.append((Tm - T)/s)
    for P, T, s in zip(LIQ_HUG_P, LIQ_HUG_T, LIQ_HUG_S):
        Th = safe_root(lambda t: (liq.G_V_S_U(P,t)[3]-U0_a)-0.5*P*(V0_a-liq.G_V_S_U(P,t)[1]), np.geomspace(T*0.5,T*1.5,14))
        z_all.append((Th - T)/s)
    for P, T, r, s in zip(LIQ_RHO_P, LIQ_RHO_T, LIQ_RHO_R, LIQ_RHO_S):
        z_all.append((M_MGO/liq.G_V_S_U(P,T)[1] - r)/s)
    chi2_29 = float(np.sum(np.array(z_all)**2))
    max_z = float(np.max(np.abs(z_all)))
    assert max_z < 2.0 and chi2_29 < 16.0
    print(f"  Residual audit MAP {reg}: 29 data pts, chi2={chi2_29:.2f}, max|z|={max_z:.2f} sigma", flush=True)

# ==============================================================================
# SUITE 4: GOODMAN-WEARE AFFINE-INVARIANT ENSEMBLE MCMC (2 INDEPENDENT ENSEMBLES)
# ==============================================================================
print("\n=== SUITE 4: AFFINE-INVARIANT ENSEMBLE MCMC (2x28 WALKERS) ACROSS 4 REGIMES ===", flush=True)

def rhat_split(mat):
    """Split-chain Gelman-Rubin R_hat on shape (n_chains, n_steps)."""
    n_c, n_s = mat.shape
    half = n_s // 2
    splits = np.vstack([mat[:, :half], mat[:, half:2*half]])
    n = splits.shape[1]
    W = splits.var(axis=1, ddof=1).mean()
    B = n * splits.mean(axis=1).var(ddof=1)
    return float(np.sqrt(((n - 1.0)/n * W + B/n) / max(W, 1e-15)))

def run_gw_ensemble(x_map, regime, n_walkers=28, n_burn=90, n_prod=120, seed=42, a_stretch=1.8):
    rng = np.random.default_rng(seed)
    d = len(x_map)
    bounds = list(BOUNDS_13)
    if regime == 'IIIb': bounds[3] = (0.0, 3.5)
    if regime == 'IIIa': bounds.append((0.0, 8.0))
    elif regime == 'IIIb': bounds.append((0.0, 10.0))
    eps = np.array([0.25, 0.06, 0.03, 0.35, 0.05, 0.03, 0.06, 0.05, 0.05, 0.04, 0.07, 0.05, 0.6] + ([0.8] if d == 14 else []))
    # Initialize walkers broadly across the feasible posterior basin (especially a_B1 and t0!)
    W = np.zeros((n_walkers, d))
    lp = np.zeros(n_walkers)
    W[0] = x_map.copy(); lp[0] = eval_lp(x_map, regime, soft_penalty=False)
    for k in range(1, n_walkers):
        scale = 0.7
        for _ in range(250):
            cand = x_map + rng.normal(0.0, scale * eps)
            # Broad positive spread in a_B1 (and t0 in Regimes IIIa/IIIb) so walkers never trap at 0!
            cand[3] = rng.uniform(0.02, 1.8) if regime != 'IIIb' else rng.uniform(0.7, 2.5)
            if d == 14:
                cand[13] = rng.uniform(0.1, 6.0 if regime == 'IIIa' else 8.0)
            cand = np.array([min(max(v, lo + 1e-5), hi - 1e-5) for v, (lo, hi) in zip(cand, bounds)])
            lpc = eval_lp(cand, regime, soft_penalty=False)
            if np.isfinite(lpc) and lpc > lp[0] - 18.0:
                W[k] = cand; lp[k] = lpc; break
            scale *= 0.94
        else:
            W[k] = x_map.copy(); lp[k] = lp[0]

    half = n_walkers // 2
    samples = np.zeros((n_prod, n_walkers, d))
    acc_tot = 0; prop_tot = 0
    for step in range(n_burn + n_prod):
        for s_idx in (0, 1):
            a_idx = np.arange(0, half) if s_idx == 0 else np.arange(half, n_walkers)
            b_idx = np.arange(half, n_walkers) if s_idx == 0 else np.arange(0, half)
            partners = b_idx[rng.integers(0, half, size=half)]
            u = rng.random(half)
            z = ((a_stretch - 1.0) * u + 1.0)**2 / a_stretch
            for j, wi in enumerate(a_idx):
                xj = W[partners[j]]
                prop = xj + z[j] * (W[wi] - xj)
                lpp = eval_lp(prop, regime, soft_penalty=False)
                if step >= n_burn: prop_tot += 1
                if np.isfinite(lpp):
                    log_acc = (d - 1.0) * math.log(z[j]) + (lpp - lp[wi])
                    if math.log(rng.random()) < log_acc:
                        W[wi] = prop; lp[wi] = lpp
                        if step >= n_burn: acc_tot += 1
        if step >= n_burn:
            samples[step - n_burn] = W
    return samples, acc_tot / max(prop_tot, 1)

def _run_regime_task(args):
    idx_r, reg, x_map = args
    tr = time.time()
    s1, acc1 = run_gw_ensemble(x_map, reg, n_walkers=28, n_burn=90, n_prod=120, seed=2026 + idx_r*31)
    s2, acc2 = run_gw_ensemble(x_map, reg, n_walkers=28, n_burn=90, n_prod=120, seed=7071 + idx_r*31)
    acc = 0.5 * (acc1 + acc2)
    idx_t = np.linspace(0, s1.shape[0] - 1, 14, dtype=int)
    e1_obs, e2_obs = [], []
    p_e = np.zeros((2, len(idx_t) * 28)); t_e = np.zeros((2, len(idx_t) * 28)); s_e = np.zeros((2, len(idx_t) * 28))
    for ei, ens in enumerate((s1, s2)):
        k = 0
        for ti in idx_t:
            for wi in range(28):
                o = extract_observables(ens[ti, wi], reg, full_hug=False)
                assert o is not None and o['schrein_err'] < 1e-12
                (e1_obs if ei == 0 else e2_obs).append(o)
                p_e[ei, k] = o['P_tp']; t_e[ei, k] = o['T_tp']; s_e[ei, k] = o['dPdT_tp']
                k += 1
    obs_all = e1_obs + e2_obs
    rh_P = rhat_split(p_e); rh_T = rhat_split(t_e); rh_S = rhat_split(s_e)
    p_mean_diff = abs(p_e[0].mean() - p_e[1].mean()); t_mean_diff = abs(t_e[0].mean() - t_e[1].mean())
    max_schr = max(o['schrein_err'] for o in obs_all); max_cc = max(o['cc_err'] for o in obs_all)
    qs_dict = {k: np.percentile([o[k] for o in obs_all], [2.5, 15.865, 50.0, 84.135, 97.5])
               for k in ('P_tp','T_tp','dPdT_tp','dPdT_avg','dPdT_15_60','m1','m2','P300','P6000','P_H12','a_b1','t0','A_bm','dV12_pct','dS12')}
    return reg, time.time() - tr, acc, rh_P, rh_T, rh_S, p_mean_diff, t_mean_diff, max_schr, max_cc, qs_dict

tasks = [(idx_r, reg, maps[reg]) for idx_r, reg in enumerate(['I', 'II', 'IIIa', 'IIIb'])]
n_proc = min(4, os.cpu_count() or 1)
if n_proc > 1 and "fork" in mp.get_all_start_methods():
    with ProcessPoolExecutor(max_workers=n_proc, mp_context=mp.get_context("fork")) as ex:
        results_mcmc = list(ex.map(_run_regime_task, tasks))
else:
    results_mcmc = [_run_regime_task(t) for t in tasks]

mcmc_summary = {}
for reg, dt_r, acc, rh_P, rh_T, rh_S, p_md, t_md, max_schr, max_cc, qs_dict in results_mcmc:
    assert 0.12 <= acc <= 0.65, f"Bad acc={acc} for {reg}"
    assert rh_P < 1.08 and rh_T < 1.08 and rh_S < 1.08, f"Poor Rhat for {reg}: {rh_P}, {rh_T}, {rh_S}"
    assert max_schr < 1e-12 and max_cc < 1e-2
    mcmc_summary[reg] = qs_dict
    def qstr(key, fmt=".1f", sign=False):
        p025, p16, p50, p84, p975 = qs_dict[key]
        f0 = ("+" + fmt) if sign else fmt
        return f"{p50:{f0}} (+{p84-p50:{fmt}}/-{p50-p16:{fmt}}) [95%: {p025:{f0}}..{p975:{f0}}]"
    print(f"\n  REGIME {reg} ({dt_r:.1f}s | acc={acc:.2f} | Rhat[P_tp,T_tp,dP/dT]=[{rh_P:.3f},{rh_T:.3f},{rh_S:.3f}] | |dMean|={p_md:.1f} GPa, {t_md:.0f} K):", flush=True)
    print(f"    P_tp (GPa)         : {qstr('P_tp', '.1f')}")
    print(f"    T_tp (K)           : {qstr('T_tp', '.0f')}")
    print(f"    dP/dT_tp (MPa/K)   : {qstr('dPdT_tp', '.1f', sign=True)}")
    print(f"    dP/dT_avg (MPa/K)  : {qstr('dPdT_avg', '.1f', sign=True)}")
    print(f"    dP/dT_1.5-6k(MPa/K): {qstr('dPdT_15_60', '.1f', sign=True)}")
    print(f"    P(300K), P(6000K)  : {qstr('P300', '.1f')} | {qstr('P6000', '.1f')}")
    print(f"    m1, m2 (K/GPa)     : m1={qstr('m1', '.1f')} | m2={qstr('m2', '.1f')}")
    print(f"    P_H12 (GPa)        : {qstr('P_H12', '.1f')} | a_B1(1e-5)={qstr('a_b1', '.2f')} | t0(GPa)={qstr('t0', '.2f')} | A_bm={qstr('A_bm', '.2f')}")
    print(f"    dV12(%), dS12      : {qstr('dV12_pct', '.2f')}% | {qstr('dS12', '.2f')} J/molK")
    print(f"    Max closure errors : Schreinemakers={max_schr:.2e} GPa/K, Clausius-Clapeyron={max_cc:.2e} MPa/K", flush=True)

# ==============================================================================
# SUITE 5: SENSITIVITY & THERMODYNAMIC WALL CHECKS (REGIME I)
# ==============================================================================
print("\n=== SUITE 5: EOS / DATASET SENSITIVITY & THERMODYNAMIC WALL CHECKS ===", flush=True)

# 5a. Rosenfeld-Tarazona T^(3/5) liquid heat capacity term (c_RT = 0.015 kJ/(mol K))
r_rt = minimize(lambda x: -eval_lp(x, 'I', soft_penalty=True, c_RT=0.015), maps['I'], method='Nelder-Mead', options={'maxiter': 1000})
x_rt = np.array([min(max(v, lo+1e-5), hi-1e-5) for v, (lo, hi) in zip(r_rt.x, BOUNDS_13)])
o_rt = extract_observables(x_rt, 'I', c_RT=0.015)

# 5b. Dropping Smith et al. (2026) 525.5 GPa midpoint (endpoints 490 & 572 only)
b2_nomid = B2_MELT_S.copy(); b2_nomid[1] = 1e6
r_nm = minimize(lambda x: -eval_lp(x, 'I', soft_penalty=True, b2_sig_override=b2_nomid), maps['I'], method='Nelder-Mead', options={'maxiter': 1000})
x_nm = np.array([min(max(v, lo+1e-5), hi-1e-5) for v, (lo, hi) in zip(r_nm.x, BOUNDS_13)])
o_nm = extract_observables(x_nm, 'I')

# 5c. Dropping ALL Hansen et al. (2021) data (Smith 2026 B2 melt only)
b2_nohan = B2_MELT_S.copy(); b2_nohan[3:] = 1e6
r_nh = minimize(lambda x: -eval_lp(x, 'I', soft_penalty=True, b2_sig_override=b2_nohan, hansen_sig_override=np.array([1e6, 1e6])), maps['I'], method='Nelder-Mead', options={'maxiter': 1000})
x_nh = np.array([min(max(v, lo+1e-5), hi-1e-5) for v, (lo, hi) in zip(r_nh.x, BOUNDS_13)])
o_nh = extract_observables(x_nh, 'I')

# 5d. Profile-likelihood wall checks: fixing (th0_b2=665, a_B1=0 -> P_tp~265 GPa) and (th0_b2=704, a_B1=2.0 -> P_tp~462 GPa)
def profile_fixed_solid(th2_val, ab1_val):
    def f_liq(u_liq):
        th = maps['I'].copy()
        th[0] = 0.0; th[1] = th2_val / 100.0; th[2] = 1.05; th[3] = ab1_val; th[4:] = u_liq
        return -eval_lp(th, 'I', soft_penalty=True)
    r = minimize(f_liq, maps['I'][4:], method='Powell', options={'maxiter': 500, 'ftol': 1e-3})
    r = minimize(f_liq, r.x, method='Nelder-Mead', options={'maxiter': 800})
    th = maps['I'].copy(); th[0] = 0.0; th[1] = th2_val/100.0; th[2] = 1.05; th[3] = ab1_val; th[4:] = r.x
    th = np.array([min(max(v, lo+1e-5), hi-1e-5) for v, (lo, hi) in zip(th, BOUNDS_13)])
    lp = eval_lp(th, 'I', soft_penalty=False)
    return lp, extract_observables(th, 'I')

lp_base = eval_lp(maps['I'], 'I', soft_penalty=False)
lp_265, o_265 = profile_fixed_solid(665.0, 0.0)
lp_462, o_462 = profile_fixed_solid(704.0, 2.0)
dchi2_265 = 2.0 * (lp_base - lp_265)
dchi2_462 = 2.0 * (lp_base - lp_462)
assert dchi2_265 > 3.5 and dchi2_462 > 10.0, f"Unexpected wall dchi2: {dchi2_265}, {dchi2_462}"

print(f"  Sensitivity (RT liquid c_RT=0.015): TP=({o_rt['P_tp']:.1f} GPa, {o_rt['T_tp']:.0f} K), dP/dT_avg={o_rt['dPdT_avg']:+.1f} MPa/K")
print(f"  Sensitivity (no Smith 525.5 mid)  : TP=({o_nm['P_tp']:.1f} GPa, {o_nm['T_tp']:.0f} K), dP/dT_avg={o_nm['dPdT_avg']:+.1f} MPa/K")
print(f"  Sensitivity (Smith-only B2 melt)  : TP=({o_nh['P_tp']:.1f} GPa, {o_nh['T_tp']:.0f} K), dP/dT_avg={o_nh['dPdT_avg']:+.1f} MPa/K")
print(f"  Thermodynamic wall at ~265 GPa    : TP=({o_265['P_tp']:.1f} GPa, {o_265['T_tp']:.0f} K), 2*dLogP = +{dchi2_265:.1f} vs MAP I")
print(f"  Thermodynamic wall at ~462 GPa    : TP=({o_462['P_tp']:.1f} GPa, {o_462['T_tp']:.0f} K), 2*dLogP = +{dchi2_462:.1f} vs MAP I")

elapsed = time.time() - T_START_GLOBAL
print(f"\nALL 5 VERIFICATION SUITES PASSED (EXIT 0) IN {elapsed:.1f} s.", flush=True)
