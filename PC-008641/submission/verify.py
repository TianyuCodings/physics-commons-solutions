#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-008641 (PC-8641):
Dependence of the pulsar timing superstring spectrum on reconnection probability.

Self-contained Python 3 (stdlib + numpy + scipy only; no network calls).
Reproduces every analytical identity, literature benchmark, accepted-#12054 cross-check,
ablation ladder, physical Type IIB (p,q) iso-P11 survey, sensitivity suite,
Spin(4N) delayed-scaling theorem, Type IIB stability proof, 14-bin NG15 2-parameter
template inference bias, inverse physical dictionary, and LVK O3 25 Hz check reported
in SOLUTION.md.
"""

import math
import os
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq, minimize
from scipy.special import zeta

T0_WALL = time.time()

# ==============================================================================
# 0. Physical & Cosmological Constants (Planck 2018 + Marfatia & Zhou 2312.10455)
# ==============================================================================
MPC_M = 3.0856775814913673e22
H0_SI = 67.4e3 / MPC_M           # 2.184284e-18 s^-1
H_HUB = 0.674
OM_M, OM_L, OM_R = 0.315, 0.685, 9.15e-5
T0_GEV = 2.7255 * 8.617333262e-14
T_PL_S = 5.391247e-44
YR_S = 365.25 * 86400.0
T_NG15_S = 16.03 * YR_S
FREQS_NG15 = np.arange(1, 15, dtype=float) / T_NG15_S     # 1.98 - 27.7 nHz
FREQS_5 = np.array([1.0, 3.0, 10.0, 30.0, 100.0]) * 1e-9  # #12054 5-freq grid
FREQS_PTA6 = np.array([1.0, 2.0, 3.2, 10.0, 31.7, 100.0]) * 1e-9
LVK_O3_25HZ_H2 = 7.8e-9                                   # 2312.10455 Sec. 4 / Abbott+21

# Figueroa et al. (2307.02399) Table I CS-S posterior:
# log10(Gmu) = -11.83 (+0.27 / -0.15), log10(p) = -2.63 (+0.49 / -0.31)
GMU_FIG_BEST = 10.0**(-11.83)           # 1.4791e-12
GMU_FIG_LO   = 10.0**(-11.83 - 0.15)    # 1.0471e-12
GMU_FIG_HI   = 10.0**(-11.83 + 0.27)    # 2.7542e-12
P_FIG_BEST   = 10.0**(-2.63)            # 2.3442e-3


def C_dof(z):
    """Smooth SM g_*(z)/g_*(0) * (h_*(z)/h_*(0))^(-4/3) fit (2312.10455 Eq. 2.3)."""
    x = np.log(np.maximum(1.0 + z, 1.0) * T0_GEV)
    def sig(y):
        return 1.0 / (1.0 + np.exp(-np.clip(y, -60.0, 60.0)))
    return (1.0
            - 0.05 * sig(29.30 + 8.73 * x)
            - 0.12 * sig(38.50 + 10.08 * x)
            - 0.09 * sig(12.89 + 9.29 * x)
            - 0.28 * sig(10.14 + 12.70 * x)
            - 0.042 * sig(-0.52 + 5.66 * x)
            - 0.03 * sig(-7.64 + 4.82 * x))


class Cosmology:
    """Full LambdaCDM (+ optional SM C(z)) lookup tables with dt = d(ln a)/H(a)."""
    def __init__(self, use_dof=True, z_max=1e25, n_grid=8000):
        self.use_dof = use_dof
        self.lna = np.linspace(-np.log(1.0 + z_max), 0.0, n_grid)
        self.a = np.exp(self.lna)
        z = 1.0 / self.a - 1.0
        c_val = C_dof(z) if use_dof else np.ones_like(z)
        self.H = H0_SI * np.sqrt(OM_L + OM_M * (1.0 + z)**3 + OM_R * c_val * (1.0 + z)**4)
        self.lnH = np.log(self.H)
        t_init = 0.5 / self.H[0]
        dt = 0.5 * (1.0 / self.H[:-1] + 1.0 / self.H[1:]) * np.diff(self.lna)
        self.t = np.concatenate([[t_init], t_init + np.cumsum(dt)])
        self.lnt = np.log(self.t)
        self.t0 = float(self.t[-1])
        self.z_eq = OM_M / OM_R - 1.0
        self.t_eq = float(np.exp(np.interp(-np.log(1.0 + self.z_eq), self.lna, self.lnt)))
        # Strict two-term upper bound a(t)^3 <= C_RD * t^(3/2) + C_MD * t^2 on [t_min, t0]
        mask_rd = self.t <= self.t_eq
        mask_md = self.t >= self.t_eq
        self.C_RD = float(np.max(self.a[mask_rd]**3 / (self.t[mask_rd]**1.5))) * 1.001
        self.C_MD = float(np.max(self.a[mask_md]**3 / (self.t[mask_md]**2.0))) * 1.001
        assert np.all(self.a**3 <= self.C_RD * self.t**1.5 + self.C_MD * self.t**2), \
            "LambdaCDM a(t)^3 upper bound violated"

    def a_of_t(self, t):
        return np.exp(np.interp(np.log(t), self.lnt, self.lna))

    def H_of_t(self, t):
        return np.exp(np.interp(np.log(t), self.lnt, self.lnH))


COSMO_FULL = Cosmology(use_dof=True)
COSMO_NODF = Cosmology(use_dof=False)


# ==============================================================================
# 1. Microphysics: JJP/HH Reconnection & Kinematic Constraints (0712.0808, 1012.5014)
# ==============================================================================
SPECIES_7 = [(1, 0), (0, 1), (1, 1), (2, 1), (1, 2), (3, 1), (1, 3)]
_V_GRID = np.linspace(1e-3, 1.0 - 1e-3, 120)
_A_GRID = np.linspace(1e-3, 0.5 * np.pi - 1e-3, 120)
_VV, _AA = np.meshgrid(_V_GRID, _A_GRID, indexing="ij")
_SIN_A, _COS_A = np.sin(_AA), np.cos(_AA)
_V2 = _VV**2
_G2 = 1.0 - _V2
_SQRT_G2 = np.sqrt(_G2)


_S_MASK_CACHE = {}
_P_F_CACHE = {}


def compute_S(mu1, mu2, mu3, vbar=0.9, sig2=0.25):
    """Kinematic Y-junction probability S_{12}^3 (0712.0808 Eq. 51; 1012.5014 Eq. 21)."""
    if mu3 >= mu1 + mu2 or mu1 >= mu2 + mu3 or mu2 >= mu1 + mu3:
        return 0.0
    key = (round(float(mu1), 8), round(float(mu2), 8), round(float(mu3), 8))
    mask = _S_MASK_CACHE.get(key)
    if mask is None:
        mup, mum = mu1 + mu2, mu1 - mu2
        A1 = mup**2 * _COS_A**2 * (mu3**2 - mup**2 * _SIN_A**2 - mum**2 * _COS_A**2)
        A2 = 2.0 * mup**2 * mum**2 * _COS_A**2 - mu3**4 - (2.0 * _COS_A**2 - 1.0) * mup**2 * mu3**2
        A3 = mu3**4 - mup**2 * mum**2
        mask = (A1 * _G2**2 + A2 * _G2 + A3) < 0.0
        _S_MASK_CACHE[key] = mask
    wt_v = np.exp(-(_V_GRID - vbar)**2 / sig2) * _V_GRID**2
    wt_a = np.sin(_A_GRID)
    return float(np.sum((mask * wt_v[:, None]) * wt_a[None, :]) / (np.sum(wt_v) * np.sum(wt_a)))


def compute_P_ij(i, j, gs, w_vol, vbar=0.9, sig2=0.25):
    """Angle- & velocity-averaged JJP/HH reconnection probability P_{ij} (1012.5014 Table I)."""
    pi, qi = SPECIES_7[i]
    pj, qj = SPECIES_7[j]
    key = (min(i, j), max(i, j), round(float(gs), 8))
    F_clip = _P_F_CACHE.get(key)
    if F_clip is None:
        if qi == 0 and qj == 0:
            F = gs**2 * (1.0 - _COS_A * _SQRT_G2)**2 / (8.0 * _SIN_A * _VV * _SQRT_G2)
        elif qi == 0 or qj == 0:
            p, q = (pj, qj) if qi == 0 else (pi, qi)
            denom = np.sqrt(_G2 * (gs**2 * p**2 + q**2))
            F = gs * (q**2 * _V2 + (gs * p - _COS_A * denom)**2) / (8.0 * _SIN_A * _VV * denom)
        else:
            a_coef = np.sqrt(gs) / (2.0 * np.pi**0.75 * _AA**0.75)
            e1 = np.exp(np.minimum(2.0 * np.sqrt(2.0 / 3.0) * (_AA / _VV), 500.0))
            e2 = np.exp(-4.0 * np.sqrt(np.pi) * _AA**1.5 / gs * np.exp(-4.0 * np.sqrt(2.0 / 3.0) * (_AA / _VV)))
            F_DD = np.minimum(a_coef * e1 * e2, 1.0)
            F = 1.0 - (1.0 - F_DD)**(qi * qj)
        F_clip = np.minimum(F, 1.0)
        _P_F_CACHE[key] = F_clip
    if qi == 0 and qj == 0:
        V = w_vol
    elif qi == 0 or qj == 0:
        p, q = (pj, qj) if qi == 0 else (pi, qi)
        V = min((p**2 + (q / gs)**2)**0.75 * w_vol, 8.0 * w_vol, 1.0)
    else:
        V = min(((pi**2 + (qi / gs)**2) * (pj**2 + (qj / gs)**2))**0.75 * w_vol, 1.0)
    wt_v = np.exp(-(_V_GRID - vbar)**2 / sig2) * _V_GRID**2
    wt_a = np.sin(_A_GRID)
    return float(V * np.sum((F_clip * wt_v[:, None]) * wt_a[None, :]) / (np.sum(wt_v) * np.sum(wt_a)))


def build_channels_pq(n_spec=3):
    sp = SPECIES_7[:n_spec]
    lookup = {(s1 * p, s2 * q): idx for idx, (p, q) in enumerate(sp)
              for s1 in (1, -1) for s2 in (1, -1)}
    ch = []
    for i in range(n_spec):
        for j in range(i + 1, n_spec):
            ks = set()
            for cand in [(sp[i][0] + sp[j][0], sp[i][1] + sp[j][1]),
                         (sp[i][0] - sp[j][0], sp[i][1] - sp[j][1])]:
                if cand in lookup and lookup[cand] not in (i, j):
                    ks.add(lookup[cand])
            for k in sorted(ks):
                ch.append((i, j, k))
    return ch


def k_vos(v):
    """Martins & Shellard (2000) momentum parameter (2312.10455 Eq. 2.6; 2503.10361 Eq. 2.4)."""
    return (2.0 * np.sqrt(2.0) / np.pi) * (1.0 - v**2) * (1.0 + 2.0 * np.sqrt(2.0) * v**3) * (1.0 - 8.0 * v**6) / (1.0 + 8.0 * v**6)


def k_vos_ms02(v):
    """Martins & Shellard (2002) simplified k(v) used in Nakamura & Yamada (2512.16821 Eq. 3.3)."""
    return (2.0 * np.sqrt(2.0) / np.pi) * (1.0 - 8.0 * v**6) / (1.0 + 8.0 * v**6)


V_R_GAUGE = brentq(lambda v: k_vos(v) * (1.0 - v**2) - 0.23 * v**2, 0.1, 1.0 / np.sqrt(2.0) - 1e-12)
XI_R_GAUGE = k_vos(V_R_GAUGE) / V_R_GAUGE
GAM_R_GAUGE = 1.0 / np.sqrt(1.0 - V_R_GAUGE**2)
ALPHA_L = 0.1 / XI_R_GAUGE  # 0.3688563...


# ==============================================================================
# 2. VOS Solvers (1-Scale Standard + 2-Scale Extended) & Vectorized GW Engine
# ==============================================================================
def solve_vos_1scale(gs=0.1, w_vol=1.0, n_spec=3, nu=1.0 / 3.0, B=0.0, c0=0.23,
                     single_p=None, cosmo=COSMO_FULL, t_start=1e-10,
                     custom_c=None, custom_d=None, custom_mu=None, rd_only=False):
    """Solve 1-scale multi-tension VOS across full cosmological history."""
    if single_p is not None:
        n_spec = 1
        mu_rel = np.array([1.0])
        P_self = np.array([single_p])
        c_arr = np.array([c0 * single_p**nu])
        d_ch = []
        v_s = brentq(lambda v: k_vos(v) * (1.0 - v**2) - c_arr[0] * v**2, 0.01, 1.0 / np.sqrt(2.0) - 1e-12)
        y_rd = np.array([k_vos(v_s) / v_s, v_s])
    elif custom_c is not None:
        n_spec = len(custom_c)
        mu_rel = np.array(custom_mu, dtype=float)
        P_self = np.array([(c / c0)**(1.0 / nu) for c in custom_c])
        c_arr = np.array(custom_c, dtype=float)
        d_ch = list(custom_d)
        def rhs_rd_c(z, y):
            xi = np.maximum(y[:n_spec], 1e-12)
            v = np.clip(y[n_spec:], 1e-6, 0.999999)
            junc = np.zeros(n_spec)
            vb_arr = np.zeros(n_spec)
            for (i, j, k, dijk) in d_ch:
                D = dijk * np.hypot(v[i], v[j]) / (xi[i] * xi[j] * (xi[i] + xi[j]))
                junc[i] += D; junc[j] += D; junc[k] -= D
                if B != 0.0:
                    vb_arr[k] += B * D * ((mu_rel[i] + mu_rel[j] - mu_rel[k]) / mu_rel[k]) * (xi[k]**2 / v[k])
            return np.r_[0.5 * (1.0 + v**2) * xi - xi + 0.5 * c_arr * v + 0.5 * junc * xi**3,
                         (1.0 - v**2) * (k_vos(v) / xi - v + vb_arr)]
        sol_rd = solve_ivp(rhs_rd_c, (0.0, 200.0), np.r_[np.linspace(0.05, 0.5, n_spec), np.full(n_spec, 0.65)],
                           method="Radau", rtol=1e-11, atol=1e-13)
        y_rd = sol_rd.y[:, -1]
    else:
        mu_rel = np.array([math.sqrt(p**2 + (q / gs)**2) for p, q in SPECIES_7[:n_spec]])
        channels = build_channels_pq(n_spec)
        v_g = np.full(n_spec, 0.65)
        for _ in range(3):
            P_self = np.array([compute_P_ij(i, i, gs, w_vol, math.sqrt(2.0) * v_g[i]) for i in range(n_spec)])
            c_arr = c0 * P_self**nu
            d_ch = []
            for (i, j, k) in channels:
                vb = math.hypot(v_g[i], v_g[j])
                Pij = compute_P_ij(i, j, gs, w_vol, vb)
                Sijk = compute_S(mu_rel[i], mu_rel[j], mu_rel[k], vb)
                if Sijk > 0.0:
                    d_ch.append((i, j, k, (Pij**nu) * Sijk))
            def rhs_rd(z, y):
                xi = np.maximum(y[:n_spec], 1e-12)
                v = np.clip(y[n_spec:], 1e-6, 0.999999)
                junc = np.zeros(n_spec)
                vb_arr = np.zeros(n_spec)
                for (i, j, k, dijk) in d_ch:
                    D = dijk * np.hypot(v[i], v[j]) / (xi[i] * xi[j] * (xi[i] + xi[j]))
                    junc[i] += D; junc[j] += D; junc[k] -= D
                    if B != 0.0:
                        vb_arr[k] += B * D * ((mu_rel[i] + mu_rel[j] - mu_rel[k]) / mu_rel[k]) * (xi[k]**2 / v[k])
                return np.r_[0.5 * (1.0 + v**2) * xi - xi + 0.5 * c_arr * v + 0.5 * junc * xi**3,
                             (1.0 - v**2) * (k_vos(v) / xi - v + vb_arr)]
            y0 = np.r_[np.linspace(0.05, 0.5, n_spec), v_g]
            sol_rd = solve_ivp(rhs_rd, (0.0, 80.0), y0, method="BDF", rtol=1e-9, atol=1e-11)
            y_rd = sol_rd.y[:, -1]
            v_g = y_rd[n_spec:]

    if rd_only:
        return {
            "mode": "1scale", "mu_rel": mu_rel, "P_self": P_self, "c_arr": c_arr, "d_ch": d_ch,
            "xi_rd": y_rd[:n_spec], "v_rd": y_rd[n_spec:], "cosmo": cosmo,
        }

    lnt_start = math.log(t_start)
    lnt_end = math.log(cosmo.t0)
    # Fast uniform lnt lookup for ht = H(t)*t during ODE integration
    lnt_tab = np.linspace(lnt_start - 1.0, lnt_end + 0.1, 2000)
    ht_tab = np.exp(np.interp(lnt_tab, cosmo.lnt, cosmo.lnH) + lnt_tab)
    lnt0_t = float(lnt_tab[0])
    inv_dt = (len(lnt_tab) - 1) / float(lnt_tab[-1] - lnt_tab[0])
    n_tab_m2 = len(lnt_tab) - 2

    def rhs_cosmo(lnt, y):
        pos = (lnt - lnt0_t) * inv_dt
        idx = int(pos)
        if idx < 0:
            ht = float(ht_tab[0])
        elif idx > n_tab_m2:
            ht = float(ht_tab[-1])
        else:
            frac = pos - idx
            ht = float(ht_tab[idx] * (1.0 - frac) + ht_tab[idx + 1] * frac)
        xi = np.maximum(y[:n_spec], 1e-12)
        v = np.clip(y[n_spec:], 1e-6, 0.999999)
        junc = np.zeros(n_spec)
        vb_arr = np.zeros(n_spec)
        for (i, j, k, dijk) in d_ch:
            D = dijk * np.hypot(v[i], v[j]) / (xi[i] * xi[j] * (xi[i] + xi[j]))
            junc[i] += D; junc[j] += D; junc[k] -= D
            if B != 0.0:
                vb_arr[k] += B * D * ((mu_rel[i] + mu_rel[j] - mu_rel[k]) / mu_rel[k]) * (xi[k]**2 / v[k])
        return np.r_[ht * (1.0 + v**2) * xi - xi + 0.5 * c_arr * v + 0.5 * junc * xi**3,
                     (1.0 - v**2) * (k_vos(v) / xi - 2.0 * ht * v + vb_arr)]

    lnt_eval = np.linspace(lnt_start, lnt_end, 1000)
    sol = solve_ivp(rhs_cosmo, (lnt_start, lnt_end), y_rd, t_eval=lnt_eval, method="BDF", rtol=1e-7, atol=1e-9)
    xi_h, v_h = sol.y[:n_spec], sol.y[n_spec:]
    return {
        "mode": "1scale", "mu_rel": mu_rel, "P_self": P_self, "c_arr": c_arr, "d_ch": d_ch,
        "lnt": lnt_eval, "xi": xi_h, "v": v_h, "dxi_dlnt": np.gradient(xi_h, lnt_eval, axis=1),
        "xi_rd": y_rd[:n_spec], "v_rd": y_rd[n_spec:], "cosmo": cosmo,
    }


def solve_vos_2scale_typeiib(gs, w_vol, wiggly_N=1, cosmo=COSMO_FULL, t_start=1e-10, hist_gauge_ref=None):
    """Extended 2-scale VOS (astro-ph/0512582 Eqs. 2,4-5; 2512.16821 Eq. 3.25) for 3-sp Type IIB."""
    mu_rel = np.array([1.0, 1.0 / gs, math.sqrt(1.0 + 1.0 / gs**2)])
    c_xi_rd = XI_R_GAUGE
    v_s_rd = V_R_GAUGE  # satisfies k_vos(v_s_rd)/XI_R_GAUGE = v_s_rd identically!
    def Peff(P):
        return (1.0 - (1.0 - P)**wiggly_N) if wiggly_N > 1 else P
    P_self = np.array([compute_P_ij(i, i, gs, w_vol, math.sqrt(2.0) * v_s_rd) for i in range(3)])
    Peff_self = np.array([Peff(p) for p in P_self])
    d_ch = []
    for (i, j, k) in [(0, 1, 2), (0, 2, 1), (1, 2, 0)]:
        Pij = compute_P_ij(i, j, gs, w_vol, math.sqrt(2.0) * v_s_rd)
        Sijk = compute_S(mu_rel[i], mu_rel[j], mu_rel[k], math.sqrt(2.0) * v_s_rd)
        d_ch.append((i, j, k, Peff(Pij) * Sijk))

    # Solve RD scaling for gamma_i = L_i/t
    def rhs_rd(tau, g):
        g = np.maximum(g, 1e-12)
        junc = np.zeros(3)
        for (i, j, k, dk) in d_ch:
            D_rate = dk * math.sqrt(2.0) * v_s_rd * c_xi_rd
            junc[i] += D_rate / g[j]**2
            junc[j] += D_rate / g[i]**2
            junc[k] -= D_rate * g[k]**2 / (g[i]**2 * g[j]**2)
        return 0.5 * g * ((1.0 + v_s_rd**2) - 2.0 + Peff_self * 0.23 * c_xi_rd * v_s_rd / g**2 + junc)
    sol_rd = solve_ivp(rhs_rd, (0.0, 200.0), [0.02, 0.3, 0.5], method="Radau", rtol=1e-11, atol=1e-13)
    g_rd = sol_rd.y[:, -1]

    # Evolve full LambdaCDM using c_xi(t) = xi_gauge(t) (exact gauge correlation length!)
    hist_g_local = hist_gauge_ref if hist_gauge_ref is not None else solve_vos_1scale(single_p=1.0, cosmo=cosmo, t_start=t_start)
    lnt_g_loc, xi_g_loc, v_g_loc = hist_g_local["lnt"], hist_g_local["xi"][0], hist_g_local["v"][0]

    def rhs_cosmo(lnt, g):
        t = math.exp(lnt)
        ht = float(cosmo.H_of_t(t)) * t
        cxi = float(np.interp(lnt, lnt_g_loc, xi_g_loc))
        v = float(np.interp(lnt, lnt_g_loc, v_g_loc))
        g = np.maximum(g, 1e-12)
        junc = np.zeros(3)
        for (i, j, k, dk) in d_ch:
            D_rate = dk * math.sqrt(2.0) * v * cxi
            junc[i] += D_rate / g[j]**2
            junc[j] += D_rate / g[i]**2
            junc[k] -= D_rate * g[k]**2 / (g[i]**2 * g[j]**2)
        return 0.5 * g * (2.0 * ht * (1.0 + v**2) - 2.0 + Peff_self * 0.23 * cxi * v / g**2 + junc)

    lnt_eval = np.linspace(math.log(t_start), math.log(cosmo.t0), 1000)
    sol = solve_ivp(rhs_cosmo, (lnt_eval[0], lnt_eval[-1]), g_rd, t_eval=lnt_eval, method="BDF", rtol=1e-7, atol=1e-9)
    cxi_h = np.interp(lnt_eval, lnt_g_loc, xi_g_loc)
    v_h = np.interp(lnt_eval, lnt_g_loc, v_g_loc)
    return {
        "mode": "2scale", "mu_rel": mu_rel, "P_self": P_self, "Peff_self": Peff_self,
        "lnt": lnt_eval, "gamma": sol.y, "cxi": cxi_h, "v": v_h, "g_rd": g_rd, "cosmo": cosmo,
    }


def compute_omega_gw(freqs, Gmu1, hist, alpha_mode="fixed_0.1", Gamma=50.0, q_harm=4.0 / 3.0,
                     F_c=0.1, J_max=100, n_emit=3, n_t=1200, use_gamma=True,
                     t_min_em=1e-6, return_tail_bound=False):
    """Vectorized GW spectrum Omega_GW(f) (2312.10455 Eq. 2.23; 2503.10361 Eq. 2.13-2.14)."""
    cosmo = hist["cosmo"]
    freqs = np.asarray(freqs, dtype=float)
    lnt_int = np.linspace(math.log(t_min_em), math.log(cosmo.t0), n_t)
    t_em = np.exp(lnt_int)                  # (n_t,)
    a_em = cosmo.a_of_t(t_em)               # (n_t,)

    f_min_grid = float(np.min(freqs)) / J_max * 0.99
    f_max_grid = float(np.max(freqs)) * 1.01
    lnf_grid = np.linspace(math.log(f_min_grid), math.log(f_max_grid), 240)
    f_grid = np.exp(lnf_grid)               # (n_f,)

    n_sp = min(n_emit, len(hist["mu_rel"]))
    om_species = np.zeros((n_sp, len(freqs)))
    tail_upper = np.zeros((n_sp, len(freqs)))
    lnt_h = hist["lnt"]
    t_h_min = math.exp(lnt_h[0])
    norm_harm = float(zeta(q_harm))
    j_arr = np.arange(1, J_max + 1, dtype=float)
    w_j = j_arr**(-q_harm) / norm_harm

    # Vectorized outer grid: (n_f, n_t)
    l_em_2d = 2.0 * a_em[None, :] / f_grid[:, None]
    t_em_2d = t_em[None, :]
    a_em_2d = a_em[None, :]

    for sp in range(n_sp):
        Gmu = Gmu1 * hist["mu_rel"][sp]
        if hist["mode"] == "1scale":
            c_i = hist["c_arr"][sp]
            xi_h, v_h, dxi_h = hist["xi"][sp], hist["v"][sp], hist["dxi_dlnt"][sp]
            xi_rd_i = hist["xi_rd"][sp]
            if alpha_mode == "fixed_0.1":
                alpha_val = 0.1
                tb = (l_em_2d + Gamma * Gmu * t_em_2d) / (alpha_val + Gamma * Gmu)
                valid = (tb > t_h_min) & (tb < t_em_2d)
                K_max = alpha_val + Gamma * Gmu
            elif alpha_mode == "small_2GGmu":
                alpha_val = 2.0 * Gamma * Gmu
                tb = (l_em_2d + Gamma * Gmu * t_em_2d) / (alpha_val + Gamma * Gmu)
                valid = (tb > t_h_min) & (tb < t_em_2d)
                K_max = alpha_val + Gamma * Gmu
            elif alpha_mode == "alphaL_0.37":
                tb = (l_em_2d + Gamma * Gmu * t_em_2d) / (ALPHA_L * xi_rd_i + Gamma * Gmu)
                for _ in range(5):
                    xi_tmp = np.interp(np.log(np.clip(tb, t_h_min, cosmo.t0)), lnt_h, xi_h)
                    tb = (l_em_2d + Gamma * Gmu * t_em_2d) / (ALPHA_L * xi_tmp + Gamma * Gmu)
                valid = (tb > t_h_min) & (tb < t_em_2d)
                K_max = float(np.max(ALPHA_L * xi_h)) + Gamma * Gmu
            else:
                raise ValueError(f"Unknown alpha_mode {alpha_mode}")

            om1 = np.zeros_like(f_grid)
            if np.any(valid):
                tb_v = tb[valid]
                lntb = np.log(tb_v)
                xi_b = np.interp(lntb, lnt_h, xi_h)
                v_b = np.interp(lntb, lnt_h, v_h)
                gam_b = (1.0 / np.sqrt(1.0 - v_b**2)) if use_gamma else np.ones_like(v_b)
                a_b = cosmo.a_of_t(tb_v)
                if alpha_mode == "alphaL_0.37":
                    dxi_b = np.interp(lntb, lnt_h, dxi_h)
                    denom = (ALPHA_L * xi_b) * np.maximum(ALPHA_L * (xi_b + dxi_b) + Gamma * Gmu, 1e-30)
                else:
                    denom = alpha_val * (alpha_val + Gamma * Gmu)
                a_em_v = np.broadcast_to(a_em_2d, tb.shape)[valid]
                t_em_v = np.broadcast_to(t_em_2d, tb.shape)[valid]
                n_v = F_c * (c_i * v_b / (gam_b * xi_b**3)) * (a_b / a_em_v)**3 / (denom * tb_v**4)
                integ = np.zeros_like(tb)
                integ[valid] = t_em_v * (a_em_v**5) * n_v
                om1 = (16.0 * np.pi / 3.0) * (Gmu / H0_SI)**2 * (Gamma / f_grid) * np.trapezoid(integ, lnt_int, axis=1)

            if return_tail_bound:
                gam_h = (1.0 / np.sqrt(1.0 - v_h**2)) if use_gamma else np.ones_like(v_h)
                if alpha_mode == "alphaL_0.37":
                    den_h = (ALPHA_L * xi_h) * np.maximum(ALPHA_L * (xi_h + dxi_h) + Gamma * Gmu, 1e-30)
                else:
                    den_h = alpha_val * (alpha_val + Gamma * Gmu)
                M_i = float(np.max(F_c * (c_i * v_h / (gam_h * xi_h**3)) / den_h))
                # Analytic positive tail upper bound for j > J_max in full LambdaCDM!
                # Omega_i^{tail}(f) <= (8*pi/(3*H0^2)) * Gmu^2 * (Gamma/zeta(q)) * M_i * int dt [ ... ]
                # Using a(t_b)^3 <= C_RD * t_b^(3/2) + C_MD * t_b^2 and t_b >= 2*a(t)/(K_max*(f/j)):
                s_rd = (1.0 / (q_harm + 0.5)) * (J_max**(-(q_harm + 0.5)))
                s_md = (1.0 / q_harm) * (J_max**(-q_harm))
                int_rd = float(np.trapezoid(t_em * (a_em**(-0.5)), lnt_int))
                int_md = float(np.trapezoid(t_em * np.ones_like(a_em), lnt_int))
                pref = (8.0 * np.pi / (3.0 * H0_SI**2)) * (Gmu**2) * (Gamma / norm_harm) * M_i
                for fi_idx, f_obs in enumerate(freqs):
                    term_rd = cosmo.C_RD * (K_max**2.5) * ((f_obs / 2.0)**1.5) * s_rd * int_rd
                    term_md = cosmo.C_MD * (K_max**2.0) * (f_obs / 2.0) * s_md * int_md
                    tail_upper[sp, fi_idx] = pref * (term_rd + term_md)

        else:
            # 2-scale extended VOS: l_b = alpha_L * xi(t_b) = 0.1 * t_b (horizon-scale correlation length!)
            alpha_val = 0.1
            Peff_i = hist["Peff_self"][sp]
            g_h, cxi_h, v_h = hist["gamma"][sp], hist["cxi"], hist["v"]
            tb = (l_em_2d + Gamma * Gmu * t_em_2d) / (alpha_val + Gamma * Gmu)
            valid = (tb > t_h_min) & (tb < t_em_2d)
            om1 = np.zeros_like(f_grid)
            if np.any(valid):
                tb_v = tb[valid]; lntb = np.log(tb_v)
                g_b = np.interp(lntb, lnt_h, g_h)
                cxi_b = np.interp(lntb, lnt_h, cxi_h)
                v_b = np.interp(lntb, lnt_h, v_h)
                gam_b = 1.0 / np.sqrt(1.0 - v_b**2)
                a_b = cosmo.a_of_t(tb_v)
                denom = alpha_val * (alpha_val + Gamma * Gmu)
                a_em_v = np.broadcast_to(a_em_2d, tb.shape)[valid]
                t_em_v = np.broadcast_to(t_em_2d, tb.shape)[valid]
                n_v = F_c * (Peff_i * 0.23 * cxi_b * v_b / (gam_b * g_b**4)) * (a_b / a_em_v)**3 / (denom * tb_v**4)
                integ = np.zeros_like(tb)
                integ[valid] = t_em_v * (a_em_v**5) * n_v
                om1 = (16.0 * np.pi / 3.0) * (Gmu / H0_SI)**2 * (Gamma / f_grid) * np.trapezoid(integ, lnt_int, axis=1)

        # Interpolate om1(f_obs/j) cleanly (preserving exact zeros for small-loop cutoff!)
        pos_mask = om1 > 0.0
        for fi_idx, f_obs in enumerate(freqs):
            fj = f_obs / j_arr
            if not np.any(pos_mask):
                om_species[sp, fi_idx] = 0.0
            else:
                ln_fj = np.log(fj)
                # Interpolate directly in linear space near zeros, log space where strictly positive
                if np.all(pos_mask):
                    val_j = np.exp(np.interp(ln_fj, lnf_grid, np.log(om1)))
                else:
                    val_j = np.interp(ln_fj, lnf_grid, om1, left=0.0, right=0.0)
                om_species[sp, fi_idx] = float(np.sum(w_j * val_j))

    if return_tail_bound:
        return om_species, tail_upper
    return om_species


def compute_omega_25hz(Gmu1, hist, alpha_mode="fixed_0.1", Gamma=50.0, q_harm=4.0 / 3.0,
                       F_c=0.1, M_sum=200, n_emit=3):
    """High-frequency LVK 25 Hz Omega_GW(25 Hz)*h^2 with discrete+continuous harmonic sum."""
    cosmo = hist["cosmo"]
    f_obs = 25.0
    norm_harm = float(zeta(q_harm))
    j_disc = np.arange(1, M_sum + 1, dtype=float)
    lnj_cont = np.linspace(math.log(M_sum + 0.5), math.log(1e7), 350)
    j_cont = np.exp(lnj_cont)
    lnf_grid = np.linspace(math.log(f_obs / 1e7), math.log(f_obs), 200)
    f_grid = np.exp(lnf_grid)
    lnt_h = hist["lnt"]
    total_h2 = 0.0

    for sp in range(min(n_emit, len(hist["mu_rel"]))):
        Gmu = Gmu1 * hist["mu_rel"][sp]
        t_fri = T_PL_S / (Gmu**2)
        t_min_em = max(t_fri * 10.0, 1e-20)
        lnt_int = np.linspace(math.log(t_min_em), math.log(cosmo.t0), 1800)
        t_em = np.exp(lnt_int); a_em = cosmo.a_of_t(t_em)
        l_em_2d = 2.0 * a_em[None, :] / f_grid[:, None]
        t_em_2d = t_em[None, :]; a_em_2d = a_em[None, :]

        if hist["mode"] == "1scale":
            c_i = hist["c_arr"][sp]
            xi_h, v_h, dxi_h = hist["xi"][sp], hist["v"][sp], hist["dxi_dlnt"][sp]
            xi_rd_i = hist["xi_rd"][sp]
            if alpha_mode == "fixed_0.1":
                alpha_val = 0.1
                tb = (l_em_2d + Gamma * Gmu * t_em_2d) / (alpha_val + Gamma * Gmu)
                valid = (tb > t_fri) & (tb < t_em_2d)
            else:
                tb = (l_em_2d + Gamma * Gmu * t_em_2d) / (ALPHA_L * xi_rd_i + Gamma * Gmu)
                for _ in range(5):
                    xi_tmp = np.interp(np.log(np.clip(tb, math.exp(lnt_h[0]), cosmo.t0)), lnt_h, xi_h)
                    tb = (l_em_2d + Gamma * Gmu * t_em_2d) / (ALPHA_L * xi_tmp + Gamma * Gmu)
                valid = (tb > t_fri) & (tb < t_em_2d)
            om1 = np.zeros_like(f_grid)
            if np.any(valid):
                tb_v = tb[valid]; lntb = np.log(tb_v)
                xi_b = np.interp(lntb, lnt_h, xi_h)
                v_b = np.interp(lntb, lnt_h, v_h)
                gam_b = 1.0 / np.sqrt(1.0 - v_b**2)
                a_b = cosmo.a_of_t(tb_v)
                if alpha_mode == "alphaL_0.37":
                    dxi_b = np.interp(lntb, lnt_h, dxi_h)
                    denom = (ALPHA_L * xi_b) * np.maximum(ALPHA_L * (xi_b + dxi_b) + Gamma * Gmu, 1e-30)
                else:
                    denom = alpha_val * (alpha_val + Gamma * Gmu)
                a_em_v = np.broadcast_to(a_em_2d, tb.shape)[valid]
                t_em_v = np.broadcast_to(t_em_2d, tb.shape)[valid]
                n_v = F_c * (c_i * v_b / (gam_b * xi_b**3)) * (a_b / a_em_v)**3 / (denom * tb_v**4)
                integ = np.zeros_like(tb)
                integ[valid] = t_em_v * (a_em_v**5) * n_v
                om1 = (16.0 * np.pi / 3.0) * (Gmu / H0_SI)**2 * (Gamma / f_grid) * np.trapezoid(integ, lnt_int, axis=1)
        else:
            alpha_val = 0.1
            Peff_i = hist["Peff_self"][sp]
            g_h, cxi_h, v_h = hist["gamma"][sp], hist["cxi"], hist["v"]
            tb = (l_em_2d + Gamma * Gmu * t_em_2d) / (alpha_val + Gamma * Gmu)
            valid = (tb > t_fri) & (tb < t_em_2d)
            om1 = np.zeros_like(f_grid)
            if np.any(valid):
                tb_v = tb[valid]; lntb = np.log(tb_v)
                g_b = np.interp(lntb, lnt_h, g_h)
                cxi_b = np.interp(lntb, lnt_h, cxi_h)
                v_b = np.interp(lntb, lnt_h, v_h)
                gam_b = 1.0 / np.sqrt(1.0 - v_b**2)
                a_b = cosmo.a_of_t(tb_v)
                denom = alpha_val * (alpha_val + Gamma * Gmu)
                a_em_v = np.broadcast_to(a_em_2d, tb.shape)[valid]
                t_em_v = np.broadcast_to(t_em_2d, tb.shape)[valid]
                n_v = F_c * (Peff_i * 0.23 * cxi_b * v_b / (gam_b * g_b**4)) * (a_b / a_em_v)**3 / (denom * tb_v**4)
                integ = np.zeros_like(tb)
                integ[valid] = t_em_v * (a_em_v**5) * n_v
                om1 = (16.0 * np.pi / 3.0) * (Gmu / H0_SI)**2 * (Gamma / f_grid) * np.trapezoid(integ, lnt_int, axis=1)

        om_disc = float(np.sum(j_disc**(-q_harm) * np.interp(np.log(f_obs / j_disc), lnf_grid, om1))) / norm_harm
        om_cont = float(np.trapezoid(j_cont**(1.0 - q_harm) * np.interp(np.log(f_obs / j_cont), lnf_grid, om1), lnj_cont)) / norm_harm
        total_h2 += (om_disc + om_cont) * (H_HUB**2)
    return total_h2


# ==============================================================================
# SECTION 1: Cosmology, 1012.5014 Microphysics, 2312.10455 Discrepancy, #12054 Check
# ==============================================================================
print("=" * 88)
print("SECTION 1: BENCHMARKS, 2312.10455 sqrt(xi_i/xi_r) DISCREPANCY & #12054 ABLATION LADDER")
print("=" * 88)

C_BOS = 0.1 * 0.23 * V_R_GAUGE * math.sqrt(0.1) / (GAM_R_GAUGE * XI_R_GAUGE**3)
print(f"Cosmology (Planck 2018 + SM C(z)): t0 = {COSMO_FULL.t0:.4e} s ({COSMO_FULL.t0/(YR_S*1e9):.3f} Gyr), "
      f"z_eq = {COSMO_FULL.z_eq:.1f}, t_eq = {COSMO_FULL.t_eq:.4e} s")
print(f"  C_dof(0) = {C_dof(0.0):.4f}, C_dof(1e15) = {C_dof(1e15):.4f}")
print(f"Gauge RD VOS: xi_r = {XI_R_GAUGE:.6f}, v_r = {V_R_GAUGE:.6f}, gamma_r = {GAM_R_GAUGE:.6f}, "
      f"alpha_L = {ALPHA_L:.6f}, C_BOS = {C_BOS:.5f}")
assert abs(XI_R_GAUGE - 0.271108) < 1e-5
assert abs(V_R_GAUGE - 0.662062) < 1e-5
assert abs(C_BOS - 0.1811) < 5e-4

# 1a. Verify 1012.5014 Table II & Table III reproduction
TAB_1012 = [
    (0.04, 1.0, (0.02, 0.13, 0.13), (0.05, 0.08, 0.55)),
    (0.10, 1.0, (0.03, 0.16, 0.16), (0.04, 0.11, 0.62)),
    (0.20, 1.0, (0.05, 0.19, 0.19), (0.03, 0.14, 0.63)),
    (0.50, 1.0, (0.10, 0.21, 0.21), (0.02, 0.21, 0.54)),
    (0.90, 1.0, (0.15, 0.22, 0.22), (0.02, 0.31, 0.45)),
    (0.10, 0.1, (0.02, 0.16, 0.16), (0.04, 0.10, 0.62)),
    (0.50, 0.1, (0.05, 0.20, 0.21), (0.01, 0.15, 0.54)),
]
max_err_c, max_err_d = 0.0, 0.0
for gs, wv, c_ref, d_ref in TAB_1012:
    h_chk = solve_vos_1scale(gs, wv, n_spec=3, nu=1.0 / 3.0, rd_only=True)
    c_calc = h_chk["c_arr"]
    d_calc = [d[3] for d in h_chk["d_ch"]]
    max_err_c = max(max_err_c, float(np.max(np.abs(c_calc - np.array(c_ref)))))
    max_err_d = max(max_err_d, float(np.max(np.abs(np.array(d_calc) - np.array(d_ref)))))
print(f"1012.5014 Table III / 2312.10455 Table 1 reproduction max abs diff: c_i={max_err_c:.4f} (<0.01), d_ijk={max_err_d:.4f} (<0.04)")
assert max_err_c < 0.01 and max_err_d < 0.04

# 1b. Exact algebraic check of 2312.10455 Eq. (2.16) vs Eq. (2.18)/(3.8)/(3.11) [59th eq]
print("\n[1b] Marfatia & Zhou (2312.10455) Eq. (2.16) vs Eqs. (2.18)/(3.8)/(3.11) [Eq. 59] Discrepancy:")
MZ_BENCH = [
    (0.04, 1.0, (0.02, 0.13, 0.13), (0.05, 0.08, 0.55), (71.3, 0.116, 0.0543)),
    (0.10, 1.0, (0.03, 0.16, 0.16), (0.04, 0.11, 0.62), (33.8, 0.180, 0.0336)),
    (0.20, 1.0, (0.05, 0.19, 0.19), (0.03, 0.14, 0.63), (12.9, 0.332, 0.0220)),
    (0.50, 1.0, (0.10, 0.21, 0.21), (0.02, 0.21, 0.54), (3.62, 0.703, 0.00975)),
    (0.04, 0.1, (0.01, 0.13, 0.13), (0.05, 0.07, 0.55), (238.0, 0.101, 0.0602)),
    (0.10, 0.1, (0.02, 0.16, 0.16), (0.04, 0.10, 0.62), (73.6, 0.156, 0.0365)),
]
for gs, wv, c_t, d_t, N_pub in MZ_BENCH:
    mu_t = [1.0, 1.0 / gs, math.sqrt(1.0 + 1.0 / gs**2)]
    d_ch = [(0, 1, 2, d_t[0]), (0, 2, 1, d_t[1]), (1, 2, 0, d_t[2])]
    h_mz = solve_vos_1scale(custom_c=c_t, custom_d=d_ch, custom_mu=mu_t, rd_only=True)
    xi, v = h_mz["xi_rd"], h_mz["v_rd"]
    gam = 1.0 / np.sqrt(1.0 - v**2)
    N_01 = (np.array(c_t) / 0.23) * ((v / gam) / (V_R_GAUGE / GAM_R_GAUGE)) * (XI_R_GAUGE / xi)**3
    # Exact Eq. (2.16) at alpha_L = 0.1/xi_r (in alpha_L*xi_i >> Gamma*Gmu_i limit):
    N_aL = (np.array(c_t) / 0.23) * ((v / gam) / (V_R_GAUGE / GAM_R_GAUGE)) * (XI_R_GAUGE / xi)**2.5
    # Verify exact algebraic identity N_aL / N_01 == sqrt(xi_i / xi_r)
    assert np.allclose(N_aL / N_01, np.sqrt(xi / XI_R_GAUGE), rtol=1e-12)
    boost_21 = math.sqrt(xi[1] / xi[0])
    boost_31 = math.sqrt(xi[2] / xi[0])
    print(f"  gs={gs:4.2f} w={wv:3.1f} | xi=({xi[0]:.4f},{xi[1]:.4f},{xi[2]:.4f}) | "
          f"N^(0.1)=({N_01[0]:5.1f},{N_01[1]:.3f},{N_01[2]:.4f}) | "
          f"N^(aL)=({N_aL[0]:5.1f},{N_aL[1]:.3f},{N_aL[2]:.4f}) | "
          f"boost(D/F,FD/F)=({boost_21:.2f}x,{boost_31:.2f}x)")

# 1c. Exact reproduction of accepted issue #12054
print("\n[1c] Exact Reproduction of Accepted Issue #12054 (Gmu1=1e-11, piecewise rad/mat, no 1/gamma_v):")
def run_12054(p_val=0.007, nu=1.0 / 3.0, multi=False, cross=False, shrink=False, J=24):
    t0_12 = 4.35e17; te_12 = 1.6e12; H0_12 = 2.0 / (3.0 * t0_12)
    def a_12(t):
        return np.where(t >= te_12, (t / t0_12)**(2.0 / 3.0), (te_12 / t0_12)**(2.0 / 3.0) * np.sqrt(t / te_12))
    if multi or cross:
        gs = 0.1
        g_arr = 1e-11 * np.array([1.0, 1.0 / gs, math.sqrt(1.0 + 1.0 / gs**2)])
        p_arr = np.array([p_val, 0.3, 0.2])
        eta = 0.1 if cross else 0.0
        Pmat = np.array([[0.0, 0.1, 0.05], [0.1, 0.0, 0.2], [0.05, 0.2, 0.0]])
    else:
        g_arr = np.array([1e-11]); p_arr = np.array([p_val]); eta = 0.0; Pmat = np.zeros((1, 1))
    ns = len(g_arr)
    def C_vec(x, v):
        C = 0.23 * (p_arr**nu) * v
        if eta > 0.0:
            for i in range(ns):
                for j in range(ns):
                    if i != j:
                        C[i] += eta * x[i] * Pmat[i, j] * np.hypot(v[i], v[j]) / x[j]
        return C
    def rhs_rd(z, y):
        x, v = np.maximum(y[:ns], 1e-12), np.clip(y[ns:], 1e-6, 0.999999)
        return np.r_[x * (0.5 * (1.0 + v**2) - 1.0) + 0.5 * C_vec(x, v), (1.0 - v**2) * (k_vos(v) / x - v)]
    sol_rd = solve_ivp(rhs_rd, (0.0, 200.0), np.r_[np.full(ns, 0.2), np.full(ns, 0.65)],
                       method="Radau", rtol=1e-11, atol=1e-13)
    y_rd = sol_rd.y[:, -1]
    lnt_m = np.linspace(math.log(te_12), math.log(t0_12), 1000)
    def rhs_md(lnt, y):
        x, v = np.maximum(y[:ns], 1e-12), np.clip(y[ns:], 1e-6, 0.999999)
        return np.r_[x * ((2.0 / 3.0) * (1.0 + v**2) - 1.0) + 0.5 * C_vec(x, v),
                     (1.0 - v**2) * (k_vos(v) / x - (4.0 / 3.0) * v)]
    sol_m = solve_ivp(rhs_md, (lnt_m[0], lnt_m[-1]), y_rd, t_eval=lnt_m, method="Radau", rtol=1e-10, atol=1e-12)
    Q_rd = C_vec(y_rd[:ns], y_rd[ns:]) / (y_rd[:ns]**3)
    Q_m = np.array([C_vec(sol_m.y[:ns, k], sol_m.y[ns:, k]) / (sol_m.y[:ns, k]**3) for k in range(len(lnt_m))]).T
    lnt_int = np.linspace(math.log(1e-5), math.log(t0_12), 2001)
    t_em = np.exp(lnt_int); a_em = a_12(t_em)
    j_arr = np.arange(1, J + 1, dtype=float)
    Gj = 50.0 * j_arr**(-4.0 / 3.0) / np.sum(j_arr**(-4.0 / 3.0))
    om_tot = np.zeros(len(FREQS_5))
    for i in range(ns):
        gi = g_arr[i]; gam_i = 50.0 * gi
        alp = 0.1 * (y_rd[i] / XI_R_GAUGE) if shrink else 0.1
        Ki = alp + gam_i
        for fi, f in enumerate(FREQS_5):
            ell = 2.0 * j_arr[:, None] * a_em[None, :] / f
            tb = (ell + gam_i * t_em[None, :]) / Ki
            ok = (tb > 0.0) & (tb <= t_em[None, :])
            if not np.any(ok):
                continue
            tbv = tb[ok]
            Qb = np.where(tbv <= te_12, Q_rd[i], np.interp(np.log(np.maximum(tbv, te_12)), lnt_m, Q_m[i]))
            ab = a_12(tbv)
            a_em_v = np.broadcast_to(a_em[None, :], tb.shape)[ok]
            t_em_v = np.broadcast_to(t_em[None, :], tb.shape)[ok]
            nv = Qb * (ab / a_em_v)**3 / (alp * Ki * tbv**4)
            integ = np.zeros_like(tb)
            integ[ok] = t_em_v * (a_em_v**4) * ell[ok] * nv
            val = float(np.sum(Gj * np.trapezoid(integ, lnt_int, axis=1)))
            om_tot[fi] += (8.0 * np.pi / (3.0 * H0_12**2)) * (gi**2) * val
    return om_tot

om_g_12054 = run_12054(1.0)
CHECKS_12054 = [
    ("p=0.001 F nu=1/3", dict(p_val=0.001, nu=1.0 / 3.0), (15.154, 15.154, 1.0000)),
    ("p=0.007 F nu=1/3", dict(p_val=0.007, nu=1.0 / 3.0), (7.503, 7.503, 1.0000)),
    ("p=0.001 Size nu=1/3", dict(p_val=0.001, nu=1.0 / 3.0, shrink=True), (44.286, 44.291, 1.0001)),
    ("p=0.007 Multi nu=1/3", dict(p_val=0.007, nu=1.0 / 3.0, multi=True), (0.731, 4.837, 2.5724)),
    ("p=0.007 Cross nu=1/3", dict(p_val=0.007, nu=1.0 / 3.0, cross=True), (1.314, 6.801, 2.2750)),
    ("p=0.001 F nu=1/2", dict(p_val=0.001, nu=0.5), (1.583, 1.583, 1.0000)),
    ("p=0.007 Multi nu=1/2", dict(p_val=0.007, nu=0.5, multi=True), (0.395, 1.307, 1.8197)),
]
for lbl, kw, (rmin_e, rmax_e, sh_e) in CHECKS_12054:
    om = run_12054(**kw)
    E = om / om_g_12054
    r = (1.0 / kw["p_val"]) / E
    sh = math.sqrt(float(np.max(E) / np.min(E)))
    print(f"  #12054 {lbl:22s} | (1/p)/E=[{r.min():6.3f}, {r.max():6.3f}] | shape={sh:.4f}")
    assert abs(r.min() - rmin_e) < 0.005 and abs(r.max() - rmax_e) < 0.005 and abs(sh - sh_e) < 0.002

# 1d. Step-by-step Ablation Ladder from #12054 -> Physical Type IIB (p,q)
print("\n[1d] Step-by-Step Ablation Ladder (#12054 Multi p=0.007, nu=1/3 -> Physical Type IIB):")
hist_gauge = solve_vos_1scale(single_p=1.0, cosmo=COSMO_FULL)
om_g_5_1e11 = compute_omega_gw(FREQS_5, 1e-11, hist_gauge, alpha_mode="fixed_0.1", n_emit=1)[0]
om_g_5_1e11_nogam = compute_omega_gw(FREQS_5, 1e-11, hist_gauge, alpha_mode="fixed_0.1", n_emit=1, use_gamma=False)[0]
om_g_5_fig = compute_omega_gw(FREQS_5, GMU_FIG_BEST, hist_gauge, alpha_mode="fixed_0.1", n_emit=1)[0]

# Step 0: #12054 Multi (p=0.007, gs=0.1, P22=0.3, P33=0.2, no Y-junc, no 1/gamma, piecewise, Gmu1=1e-11, alpha=0.1)
om_s0 = run_12054(p_val=0.007, nu=1.0 / 3.0, multi=True, J=24)
E_s0 = om_s0 / om_g_12054
# Step 1: Switch to full LambdaCDM + SM C(z) & J=100, still no 1/gamma_v, uncoupled (P22=0.3, P33=0.2)
h_unc = solve_vos_1scale(custom_c=[0.23 * 0.007**(1.0 / 3.0), 0.23 * 0.3**(1.0 / 3.0), 0.23 * 0.2**(1.0 / 3.0)],
                         custom_d=[], custom_mu=[1.0, 10.0, math.sqrt(101.0)])
om_s1 = np.sum(compute_omega_gw(FREQS_5, 1e-11, h_unc, alpha_mode="fixed_0.1", n_emit=3, use_gamma=False), axis=0)
E_s1 = om_s1 / om_g_5_1e11_nogam
# Step 2: Add loop Lorentz factor 1/gamma(v_i)
om_s2 = np.sum(compute_omega_gw(FREQS_5, 1e-11, h_unc, alpha_mode="fixed_0.1", n_emit=3, use_gamma=True), axis=0)
E_s2 = om_s2 / om_g_5_1e11
# Step 3: Replace uncoupled toy species with Physical Type IIB JJP/HH + Y-junctions at same P11=0.007 (gs=0.13, w=0.95)
w_gs13_p007 = 0.007 / compute_P_ij(0, 0, 0.13, 1.0, 0.99)
h_phys_p007 = solve_vos_1scale(0.13, w_gs13_p007, n_spec=3, nu=1.0 / 3.0)
p_act_s3 = h_phys_p007["P_self"][0]
om_s3_sp = compute_omega_gw(FREQS_5, 1e-11, h_phys_p007, alpha_mode="fixed_0.1", n_emit=3)
om_s3 = np.sum(om_s3_sp, axis=0); E_s3 = om_s3 / om_g_5_1e11
# Step 4: Move tension from 1e-11 to actual 2307.02399 best fit Gmu1 = 1.48e-12
om_s4_sp = compute_omega_gw(FREQS_5, GMU_FIG_BEST, h_phys_p007, alpha_mode="fixed_0.1", n_emit=3)
om_s4 = np.sum(om_s4_sp, axis=0); E_s4 = om_s4 / om_g_5_fig
# Step 5: Upgrade loop size from unphysical fixed alpha=0.1 to physical alpha_i = 0.369*xi_i(t_b)
om_s5_sp = compute_omega_gw(FREQS_5, GMU_FIG_BEST, h_phys_p007, alpha_mode="alphaL_0.37", n_emit=3)
om_s5 = np.sum(om_s5_sp, axis=0); E_s5 = om_s5 / om_g_5_fig
# Step 6: Also evaluate at Figueroa best-fit p = 0.00234 (gs=0.08, w=0.83) with alpha_L = 0.369*xi_i
w_gs08_pfig = P_FIG_BEST / compute_P_ij(0, 0, 0.08, 1.0, 0.99)
h_phys_pfig = solve_vos_1scale(0.08, w_gs08_pfig, n_spec=3, nu=1.0 / 3.0)
p_act_s6 = h_phys_pfig["P_self"][0]
om_s6_sp = compute_omega_gw(FREQS_5, GMU_FIG_BEST, h_phys_pfig, alpha_mode="alphaL_0.37", n_emit=3)
om_s6 = np.sum(om_s6_sp, axis=0); E_s6 = om_s6 / om_g_5_fig

for st_lbl, E_v, p_v in [
    ("Step 0: #12054 Multi (Gmu=1e-11, p=0.007)", E_s0, 0.007),
    ("Step 1: + LambdaCDM+C(z) & J=100", E_s1, 0.007),
    ("Step 2: + 1/gamma(v_i) Lorentz boost", E_s2, 0.007),
    (f"Step 3: + Phys Type IIB Y-junc (gs=.13,w={w_gs13_p007:.2f})", E_s3, p_act_s3),
    ("Step 4: + 2307.02399 tension Gmu1=1.48e-12", E_s4, p_act_s3),
    ("Step 5: + Phys alpha_i=0.369*xi_i (p=0.007)", E_s5, p_act_s3),
    ("Step 6: Phys aL at best-fit p=0.00234 (gs=.08)", E_s6, p_act_s6),
]:
    r = (1.0 / p_v) / E_v
    sh = math.sqrt(float(np.max(E_v) / np.min(E_v)))
    sw = "YES" if (r.min() < 1.0 < r.max()) else "NO"
    print(f"  {st_lbl:46s} | E(1,100)=({E_v[0]:5.1f},{E_v[-1]:5.1f}) | (1/p)/E=[{r.min():5.2f},{r.max():5.2f}] | shape={sh:.3f} | sign-switch={sw}")
assert math.sqrt(float(np.max(E_s3) / np.min(E_s3))) < 1.18
assert math.sqrt(float(np.max(E_s6) / np.min(E_s6))) > 1.70


# ==============================================================================
# SECTION 2: Exact 5-Factor Decomposition, Four VOS/Chopping Prescriptions & Small-Loop Cutoff
# ==============================================================================
print("\n" + "=" * 88)
print("SECTION 2: EXACT 5-FACTOR DECOMPOSITION, FOUR VOS PRESCRIPTIONS & SMALL-LOOP CUTOFF")
print("=" * 88)

# 2a. Verify exact 5-factor decomposition R(f) = Omega_phys / ((1/p)*Omega_gauge) at f=1 nHz and 30 nHz
# Use Step 6 (Gmu1=1.48e-12, gs=0.08, w=0.83, P11=0.00234, alpha_L=0.369*xi_i)
h_1sp_pfig = solve_vos_1scale(single_p=p_act_s6, nu=1.0 / 3.0)
def N1_rd_formula(h):
    v = h["v_rd"][0]; xi = h["xi_rd"][0]; gam = 1.0 / math.sqrt(1.0 - v**2)
    return (h["c_arr"][0] / 0.23) * ((v / gam) / (V_R_GAUGE / GAM_R_GAUGE)) * (XI_R_GAUGE / xi)**3

N1_1sp = N1_rd_formula(h_1sp_pfig)
N1_mul = N1_rd_formula(h_phys_pfig)
om_1sp_a01 = compute_omega_gw(FREQS_5, GMU_FIG_BEST, h_1sp_pfig, alpha_mode="fixed_0.1", n_emit=1)[0]
om_mul_a01_F = compute_omega_gw(FREQS_5, GMU_FIG_BEST, h_phys_pfig, alpha_mode="fixed_0.1", n_emit=3)[0]
om_mul_aL_sp = om_s6_sp
print(f"5-Factor Decomposition at Gmu1={GMU_FIG_BEST:.2e}, gs=0.08, w={w_gs08_pfig:.4f}, P11={p_act_s6:.5f} (alphaL=0.369*xi_i):")
for idx_f, f_ghz in [(0, "1 nHz"), (3, "30 nHz")]:
    R_tot = om_s6[idx_f] / ((1.0 / p_act_s6) * om_g_5_fig[idx_f])
    F_chop  = p_act_s6 * N1_1sp
    F_junc  = N1_mul / N1_1sp
    F_size  = om_mul_aL_sp[0, idx_f] / om_mul_a01_F[idx_f]
    F_cosmo = (om_mul_a01_F[idx_f] / om_g_5_fig[idx_f]) / N1_mul
    F_heavy = om_s6[idx_f] / om_mul_aL_sp[0, idx_f]
    prod = F_chop * F_junc * F_size * F_cosmo * F_heavy
    assert abs(prod - R_tot) / R_tot < 1e-12
    print(f"  f={f_ghz:6s}: F_chop={F_chop:.4f} * F_junc={F_junc:.4f} * F_size={F_size:.4f} "
          f"(sqrt(xi1/xir)={math.sqrt(h_phys_pfig['xi_rd'][0]/XI_R_GAUGE):.4f}) * "
          f"F_cosmo={F_cosmo:.4f} * F_heavy={F_heavy:.4f} = R={R_tot:.5f} (1/R={(1/R_tot):.2f})")

# 2b. Single-species scaling across ALL FOUR VOS/chopping prescriptions
print("\n[2b] Single-Species F-String Ratio (1/p)/E_F Across All 4 VOS/Chopping Prescriptions (Gmu1=1.48e-12, 10 nHz):")
for p_val in [0.001, P_FIG_BEST, 0.007]:
    h_13 = solve_vos_1scale(single_p=p_val, nu=1.0 / 3.0)
    h_12 = solve_vos_1scale(single_p=p_val, nu=0.5)
    E_13_01 = float(compute_omega_gw([10e-9], GMU_FIG_BEST, h_13, alpha_mode="fixed_0.1", n_emit=1)[0, 0] / om_g_5_fig[2])
    E_13_aL = float(compute_omega_gw([10e-9], GMU_FIG_BEST, h_13, alpha_mode="alphaL_0.37", n_emit=1)[0, 0] / om_g_5_fig[2])
    E_12_01 = float(compute_omega_gw([10e-9], GMU_FIG_BEST, h_12, alpha_mode="fixed_0.1", n_emit=1)[0, 0] / om_g_5_fig[2])
    E_12_aL = float(compute_omega_gw([10e-9], GMU_FIG_BEST, h_12, alpha_mode="alphaL_0.37", n_emit=1)[0, 0] / om_g_5_fig[2])
    # Exact 2-scale extended VOS single-species: E_F = 1/P_eff(p)
    E_2sc_bare = 1.0 / p_val
    E_2sc_wig  = 1.0 / (1.0 - (1.0 - p_val)**10)
    print(f"  p={p_val:.5f} (1/p={1/p_val:6.1f}) | 1sc nu=1/3 (a=0.1,aL): ({(1/p_val)/E_13_01:5.2f},{(1/p_val)/E_13_aL:5.2f}) | "
          f"1sc nu=1/2 (a=0.1,aL): ({(1/p_val)/E_12_01:4.2f},{(1/p_val)/E_12_aL:4.2f}) | "
          f"2sc (bare,wig10): ({(1/p_val)/E_2sc_bare:.2f},{(1/p_val)/E_2sc_wig:.2f})")

# 2c. Exact Small-Loop Kinematic Cutoff Theorem (alpha_i = 2*Gamma*Gmu_i, 2503.10361)
print("\n[2c] Small-Loop Kinematic Cutoff Theorem (alpha_i = 2*Gamma*Gmu_i, f_min,i = 1/(Gamma*Gmu_i*t0)):")
for Gmu1, gs in [(GMU_FIG_BEST, 0.08), (1e-11, 0.10)]:
    fmin_1 = 1.0 / (50.0 * Gmu1 * COSMO_FULL.t0)
    fmin_2 = fmin_1 * gs
    om_g_sm = compute_omega_gw(FREQS_NG15, Gmu1, hist_gauge, alpha_mode="small_2GGmu", n_emit=1)[0]
    w_r = min(P_FIG_BEST / compute_P_ij(0, 0, gs, 1.0, 0.99), 1.0)
    h_sm = solve_vos_1scale(gs, w_r, n_spec=3, nu=1.0 / 3.0)
    om_sp_sm = compute_omega_gw(FREQS_NG15, Gmu1, h_sm, alpha_mode="small_2GGmu", n_emit=3)
    n_zero_g = int(np.sum(om_g_sm == 0.0))
    n_pos_hvy = int(np.sum(np.sum(om_sp_sm[1:], axis=0) > 0.0))
    print(f"  Gmu1={Gmu1:.2e}, gs={gs:.2f}: f_min,F={fmin_1*1e9:.2f} nHz, f_min,D={fmin_2*1e9:.2f} nHz | "
          f"NG15 bins (1.98-27.7 nHz) where gauge==0: {n_zero_g}/14, heavy>0: {n_pos_hvy}/14")
    if Gmu1 == GMU_FIG_BEST:
        assert n_zero_g == 14 and n_pos_hvy >= 13


# ==============================================================================
# SECTION 3: Full Physical Type IIB (p,q) Iso-P11 Manifold Survey
# ==============================================================================
print("\n" + "=" * 88)
print("SECTION 3: FULL PHYSICAL TYPE IIB (p,q) ISO-P11 MANIFOLD SURVEY (p in [0.001, 0.007])")
print("=" * 88)

# Compute exact physical minimum g_{s,min}(P11) where w=1
for pt in [0.001, P_FIG_BEST, 0.007]:
    gs_min = brentq(lambda g: compute_P_ij(0, 0, g, 1.0, 0.99) - pt, 0.01, 0.5)
    print(f"  Physical w<=1 boundary: P11 = {pt:.5f} => g_{{s,min}}(w=1) = {gs_min:.4f}")

# Cache gauge spectra across all tensions on FREQS_5 and FREQS_NG15
GAUGE_CACHE_5 = {}
GAUGE_CACHE_NG15 = {}
for gm in [GMU_FIG_LO, GMU_FIG_BEST, GMU_FIG_HI, 1e-11]:
    GAUGE_CACHE_5[gm] = compute_omega_gw(FREQS_5, gm, hist_gauge, alpha_mode="fixed_0.1", n_emit=1)[0]
    GAUGE_CACHE_NG15[gm] = compute_omega_gw(FREQS_NG15, gm, hist_gauge, alpha_mode="fixed_0.1", n_emit=1)[0]

def summarize_spectrum(om_sp, om_g, p_act, freqs):
    om_tot = np.sum(om_sp, axis=0)
    E = om_tot / om_g
    ratio = (1.0 / p_act) / E
    sh = math.sqrt(float(np.max(E) / np.min(E)))
    hvy0 = float((om_tot[0] - om_sp[0, 0]) / om_tot[0])
    hvy_end = float((om_tot[-1] - om_sp[0, -1]) / om_tot[-1])
    # Effective spectral index gamma = 5 - d ln Omega / d ln f between endpoints of NG15 or 1-30 nHz
    i1, i2 = (0, len(freqs) - 1) if len(freqs) == 14 else (0, 3)
    gam_g = 5.0 - math.log(om_g[i2] / om_g[i1]) / math.log(freqs[i2] / freqs[i1])
    gam_s = 5.0 - math.log(om_tot[i2] / om_tot[i1]) / math.log(freqs[i2] / freqs[i1])
    return E, ratio, sh, hvy0, hvy_end, gam_s - gam_g

# 3a. Primary iso-P11 survey (nu=1/3, Gmu1 = 1.48e-12 vs 1e-11, fixed_0.1 vs alphaL_0.37)
print("\n[3a] Physical Type IIB 3-species (nu=1/3) along Iso-P11 curves (1-100 nHz and 14-bin NG15):")
ISO_POINTS = [
    (0.001,      [0.06, 0.12, 0.25, 0.50, 0.90]),
    (P_FIG_BEST, [0.08, 0.15, 0.25, 0.50, 0.90]),
    (0.007,      [0.13, 0.25, 0.50, 0.90]),
]
HIST_CACHE = {}
FREQS_BOTH = np.r_[FREQS_5, FREQS_NG15]
for Gmu1, tag in [(GMU_FIG_BEST, "Gmu1=1.48e-12 (2307.02399 best fit)"), (1e-11, "Gmu1=1.00e-11 (2312.10455/#12054)")]:
    print(f"\n  --- {tag} ---")
    for pt, gs_list in ISO_POINTS:
        for gs in gs_list:
            w_r = pt / compute_P_ij(0, 0, gs, 1.0, 0.99)
            assert w_r <= 1.0
            key = (round(pt, 6), gs, "1/3")
            if key not in HIST_CACHE:
                HIST_CACHE[key] = solve_vos_1scale(gs, w_r, n_spec=3, nu=1.0 / 3.0)
            h = HIST_CACHE[key]
            p_act = h["P_self"][0]
            for am in ["fixed_0.1", "alphaL_0.37"]:
                om_both = compute_omega_gw(FREQS_BOTH, Gmu1, h, alpha_mode=am, n_emit=3)
                om5, om14 = om_both[:, :5], om_both[:, 5:]
                E5, r5, sh5, hvy1, _, _ = summarize_spectrum(om5, GAUGE_CACHE_5[Gmu1], p_act, FREQS_5)
                E14, r14, sh14, hvy2, hvy28, dgam14 = summarize_spectrum(om14, GAUGE_CACHE_NG15[Gmu1], p_act, FREQS_NG15)
                print(f"  p={p_act:.4f} gs={gs:4.2f} w={w_r:.4f} {am:11s} | "
                      f"5f:(1/p)/E=[{r5.min():5.2f},{r5.max():5.2f}] sh5={sh5:.3f} hvy1={hvy1:.2f} | "
                      f"NG15:sh14={sh14:.3f} dgam={dgam14:+.3f}")
                if Gmu1 == 1e-11 and am == "fixed_0.1":
                    assert sh5 < 1.18 and r5.min() > 5.0  # No sign switch, collapse vs #12054's 2.57!

# 3b. Tension 68% CL bracket [1.05e-12, 2.75e-12] at worst-case small-gs points
print("\n[3b] Tension 68% CL Bracket [1.05e-12, 2.75e-12] (nu=1/3, alphaL=0.369*xi_i, worst-case small gs):")
for pt, gs in [(0.001, 0.06), (P_FIG_BEST, 0.08), (0.007, 0.13)]:
    h = HIST_CACHE[(round(pt, 6), gs, "1/3")]
    p_act = h["P_self"][0]
    row = []
    for gm in [GMU_FIG_LO, GMU_FIG_BEST, GMU_FIG_HI, 1e-11]:
        om_both = compute_omega_gw(FREQS_BOTH, gm, h, alpha_mode="alphaL_0.37", n_emit=3)
        om5, om14 = om_both[:, :5], om_both[:, 5:]
        _, r5, sh5, hvy1, _, _ = summarize_spectrum(om5, GAUGE_CACHE_5[gm], p_act, FREQS_5)
        _, _, sh14, _, _, dgam14 = summarize_spectrum(om14, GAUGE_CACHE_NG15[gm], p_act, FREQS_NG15)
        row.append(f"Gmu={gm:.2e}:sh5={sh5:.3f}/sh14={sh14:.3f}/hvy1={hvy1:.2f}/dg={dgam14:+.3f}")
    print(f"  p={p_act:.4f} gs={gs:.2f} | " + " ; ".join(row))

# 3c. Alternative chopping law nu=1/2 AND 2-scale extended VOS (bare & wiggly N=10) at Gmu1=1.48e-12
print("\n[3c] Alternative Chopping (nu=1/2) & Extended 2-Scale VOS (Bare & Wiggly N=10) at Gmu1=1.48e-12:")
for pt, gs in [(0.001, 0.06), (0.001, 0.50), (P_FIG_BEST, 0.08), (P_FIG_BEST, 0.50), (0.007, 0.13), (0.007, 0.50)]:
    w_r = pt / compute_P_ij(0, 0, gs, 1.0, 0.99)
    # nu = 1/2
    h12 = solve_vos_1scale(gs, w_r, n_spec=3, nu=0.5)
    p12 = h12["P_self"][0]
    for am in ["fixed_0.1", "alphaL_0.37"]:
        om5 = compute_omega_gw(FREQS_5, GMU_FIG_BEST, h12, alpha_mode=am, n_emit=3)
        _, r5, sh5, hvy1, _, _ = summarize_spectrum(om5, GAUGE_CACHE_5[GMU_FIG_BEST], p12, FREQS_5)
        print(f"  nu=1/2 {am:11s} p={p12:.4f} gs={gs:4.2f} w={w_r:.4f} | (1/p)/E=[{r5.min():5.2f},{r5.max():5.2f}] | sh5={sh5:.3f} | hvy1={hvy1:.2f}")
    # 2-scale extended VOS (bare N=1 and wiggly N=10)
    for wigN in [1, 10]:
        h2s = solve_vos_2scale_typeiib(gs, w_r, wiggly_N=wigN, hist_gauge_ref=hist_gauge)
        p2s = h2s["P_self"][0]
        om5 = compute_omega_gw(FREQS_5, GMU_FIG_BEST, h2s, n_emit=3)
        _, r5, sh5, hvy1, _, _ = summarize_spectrum(om5, GAUGE_CACHE_5[GMU_FIG_BEST], p2s, FREQS_5)
        lbl2 = "2sc-bare" if wigN == 1 else "2sc-wig10"
        print(f"  {lbl2:18s} p={p2s:.4f} gs={gs:4.2f} w={w_r:.4f} | (1/p)/E=[{r5.min():5.2f},{r5.max():5.2f}] | sh5={sh5:.3f} | hvy1={hvy1:.2f}")


# ==============================================================================
# SECTION 4: Full Sensitivity Suite & Convergence + Positive Analytic Tail Bound
# ==============================================================================
print("\n" + "=" * 88)
print("SECTION 4: SENSITIVITY SUITE (N=7, 2503.10361 BRACKET, B>0, KINKS, COSMO, TAIL BOUND)")
print("=" * 88)

# Reference benchmark: Gmu1=1.48e-12, p=0.00234, gs=0.08, w=0.830, alphaL=0.369*xi_i
h_ref = HIST_CACHE[(round(P_FIG_BEST, 6), 0.08, "1/3")]
p_ref = h_ref["P_self"][0]
om_ref5 = compute_omega_gw(FREQS_5, GMU_FIG_BEST, h_ref, alpha_mode="alphaL_0.37", n_emit=3)
E_ref5, r_ref5, sh_ref5, hvy_ref1, _, _ = summarize_spectrum(om_ref5, GAUGE_CACHE_5[GMU_FIG_BEST], p_ref, FREQS_5)

# 4a. N=7 (1012.5014 exact equations)
h_7sp = solve_vos_1scale(0.08, w_gs08_pfig, n_spec=7, nu=1.0 / 3.0)
om_7sp5 = compute_omega_gw(FREQS_5, GMU_FIG_BEST, h_7sp, alpha_mode="alphaL_0.37", n_emit=7)
_, r_7, sh_7, hvy_7, _, _ = summarize_spectrum(om_7sp5, GAUGE_CACHE_5[GMU_FIG_BEST], h_7sp["P_self"][0], FREQS_5)

# 4b. 2503.10361 Fig. 1 enhanced-D/FD bracket at gs=0.04, w=1 (xi2=0.29, xi3=0.31 vs 3sp xi2=0.45, xi3=0.58)
h_gs04 = solve_vos_1scale(0.04, 1.0, n_spec=3, nu=1.0 / 3.0)
om_gs04_3sp = compute_omega_gw(FREQS_5, GMU_FIG_BEST, h_gs04, alpha_mode="alphaL_0.37", n_emit=3)
_, r_04_3, sh_04_3, hvy_04_3, _, _ = summarize_spectrum(om_gs04_3sp, GAUGE_CACHE_5[GMU_FIG_BEST], h_gs04["P_self"][0], FREQS_5)
# Rescale xi_2, xi_3 histories by (0.29/xi2_rd, 0.31/xi3_rd) to bracket 2503.10361 Fig. 1 solid curve!
h_gs04_enh = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in h_gs04.items()}
sc2 = 0.29 / h_gs04["xi_rd"][1]; sc3 = 0.31 / h_gs04["xi_rd"][2]
h_gs04_enh["xi"][1] *= sc2; h_gs04_enh["xi"][2] *= sc3
h_gs04_enh["xi_rd"][1] *= sc2; h_gs04_enh["xi_rd"][2] *= sc3
h_gs04_enh["dxi_dlnt"][1] *= sc2; h_gs04_enh["dxi_dlnt"][2] *= sc3
om_gs04_enh = compute_omega_gw(FREQS_5, GMU_FIG_BEST, h_gs04_enh, alpha_mode="alphaL_0.37", n_emit=3)
_, r_04_e, sh_04_e, hvy_04_e, _, _ = summarize_spectrum(om_gs04_enh, GAUGE_CACHE_5[GMU_FIG_BEST], h_gs04["P_self"][0], FREQS_5)

# 4c. B = 0.5 and B = 1.0
h_B05 = solve_vos_1scale(0.08, w_gs08_pfig, n_spec=3, nu=1.0 / 3.0, B=0.5)
om_B05 = compute_omega_gw(FREQS_5, GMU_FIG_BEST, h_B05, alpha_mode="alphaL_0.37", n_emit=3)
_, r_B05, sh_B05, hvy_B05, _, _ = summarize_spectrum(om_B05, GAUGE_CACHE_5[GMU_FIG_BEST], h_B05["P_self"][0], FREQS_5)

h_B10 = solve_vos_1scale(0.08, w_gs08_pfig, n_spec=3, nu=1.0 / 3.0, B=1.0)
om_B10 = compute_omega_gw(FREQS_5, GMU_FIG_BEST, h_B10, alpha_mode="alphaL_0.37", n_emit=3)
_, r_B10, sh_B10, hvy_B10, _, _ = summarize_spectrum(om_B10, GAUGE_CACHE_5[GMU_FIG_BEST], h_B10["P_self"][0], FREQS_5)

# 4d. Kinks (q=5/3) vs Cusps (q=4/3)
om_g_kink = compute_omega_gw(FREQS_5, GMU_FIG_BEST, hist_gauge, alpha_mode="fixed_0.1", q_harm=5.0 / 3.0, n_emit=1)[0]
om_kink = compute_omega_gw(FREQS_5, GMU_FIG_BEST, h_ref, alpha_mode="alphaL_0.37", q_harm=5.0 / 3.0, n_emit=3)
_, r_knk, sh_knk, hvy_knk, _, _ = summarize_spectrum(om_kink, om_g_kink, p_ref, FREQS_5)

# 4e. Cosmology without SM C(z)
hist_g_nodf = solve_vos_1scale(single_p=1.0, cosmo=COSMO_NODF)
om_g_nodf = compute_omega_gw(FREQS_5, GMU_FIG_BEST, hist_g_nodf, alpha_mode="fixed_0.1", n_emit=1)[0]
h_nodf = solve_vos_1scale(0.08, w_gs08_pfig, n_spec=3, nu=1.0 / 3.0, cosmo=COSMO_NODF)
om_nodf = compute_omega_gw(FREQS_5, GMU_FIG_BEST, h_nodf, alpha_mode="alphaL_0.37", n_emit=3)
_, r_nodf, sh_nodf, hvy_nodf, _, _ = summarize_spectrum(om_nodf, om_g_nodf, h_nodf["P_self"][0], FREQS_5)

for lbl, r_v, sh_v, hvy_v in [
    (f"Base 3-sp (gs=.08,w={w_gs08_pfig:.2f},B=0,q=4/3,C(z))", r_ref5, sh_ref5, hvy_ref1),
    ("7-sp exact 1012.5014 equations",          r_7,    sh_7,    hvy_7),
    ("3-sp B = 0.5",                            r_B05,  sh_B05,  hvy_B05),
    ("3-sp B = 1.0",                            r_B10,  sh_B10,  hvy_B10),
    ("3-sp Kinks (q = 5/3 vs gauge kinks)",     r_knk,  sh_knk,  hvy_knk),
    ("3-sp LambdaCDM without SM C(z)",          r_nodf, sh_nodf, hvy_nodf),
    ("gs=.04,w=1 3-sp (P11=6.7e-4)",            r_04_3, sh_04_3, hvy_04_3),
    ("gs=.04,w=1 2503.10361 Fig.1 D/FD bracket", r_04_e, sh_04_e, hvy_04_e),
]:
    print(f"  {lbl:42s} | (1/p)/E=[{r_v.min():5.2f},{r_v.max():5.2f}] | sh5={sh_v:.3f} | hvy1={hvy_v:.2f}")

# 4f. Numerical convergence + strict positive analytic harmonic-tail bound in LambdaCDM
om_ref_nt2400 = compute_omega_gw(FREQS_5, GMU_FIG_BEST, h_ref, alpha_mode="alphaL_0.37", n_emit=3, n_t=2400)
om_ref_J1000, tail_J1000 = compute_omega_gw(FREQS_5, GMU_FIG_BEST, h_ref, alpha_mode="alphaL_0.37", n_emit=3, J_max=1000, return_tail_bound=True)
om_g_J1000, tail_g_J1000 = compute_omega_gw(FREQS_5, GMU_FIG_BEST, hist_gauge, alpha_mode="fixed_0.1", n_emit=1, J_max=1000, return_tail_bound=True)
rel_nt = float(np.max(np.abs(np.sum(om_ref_nt2400, axis=0) - np.sum(om_ref5, axis=0)) / np.sum(om_ref5, axis=0)))
rel_J  = float(np.max(np.abs(np.sum(om_ref_J1000, axis=0) - np.sum(om_ref5, axis=0)) / np.sum(om_ref5, axis=0)))
# Strict tail enclosure for E = Omega_tot / Omega_gauge at J=1000:
om_tot_J = np.sum(om_ref_J1000, axis=0)
tail_tot_J = np.sum(tail_J1000, axis=0)
E_lo = om_tot_J / (om_g_J1000[0] + tail_g_J1000[0])
E_hi = (om_tot_J + tail_tot_J) / om_g_J1000[0]
sh_lo = math.sqrt(float(E_lo[0] / E_hi[-1]))
sh_hi = math.sqrt(float(E_hi[0] / E_lo[-1]))
print(f"  Convergence: n_t (1200->2400) max rel diff = {rel_nt:.2e}; J_max (100->1000) max rel diff = {rel_J:.2e}")
print(f"  Positive analytic tail bound (J=1000): max tail/sum = {float(np.max(tail_tot_J/om_tot_J)):.2e}; "
      f"strict shape enclosure = [{sh_lo:.4f}, {sh_hi:.4f}]")
assert rel_nt < 2e-3 and rel_J < 2e-3 and (sh_hi - sh_lo) < 0.01


# ==============================================================================
# SECTION 5: Spin(4N) Delayed-Scaling Riccati Theorem (2512.16821) vs Type IIB Stability
# ==============================================================================
print("\n" + "=" * 88)
print("SECTION 5: SPIN(4N) DELAYED-SCALING RICCATI THEOREM (2512.16821) VS TYPE IIB STABILITY")
print("=" * 88)

C_XI_NY = 0.27; C_NY = 0.23; D_NY = 0.23
V_S_NY = brentq(lambda v: k_vos_ms02(v) / C_XI_NY - v, 0.1, 0.99)
OMV2_NY = 1.0 - V_S_NY**2
print(f"Spin(4N) Extended VOS RD velocity (2512.16821 Eq. 3.3): v_s = {V_S_NY:.6f}, 1-v_s^2 = {OMV2_NY:.6f}")

def spin4n_exact(Ploop, P1, P3):
    Al = Ploop * C_NY * C_XI_NY * V_S_NY
    A1 = math.sqrt(2.0) * P1 * D_NY * C_XI_NY * V_S_NY
    A3 = math.sqrt(2.0) * P3 * D_NY * C_XI_NY * V_S_NY
    u1s = (Al + A3) / OMV2_NY
    alpha = A3 / (u1s**2)
    beta = OMV2_NY * (2.0 * A1 / (Al + A3) - 1.0)
    lam3 = math.sqrt(beta**2 + 4.0 * alpha * Al)
    lam3_formula = OMV2_NY * math.sqrt((1.0 - 2.0 * A1 / (Al + A3))**2 + 4.0 * A3 * Al / ((Al + A3)**2))
    assert abs(lam3 - lam3_formula) < 1e-14
    u3s = (beta + lam3) / (2.0 * alpha)
    # Scaling enhancement of species 1 and 3 relative to gauge (gamma_g = C_XI_NY, Ploop=1):
    E1_sc = Ploop * (C_XI_NY**4) / (u1s**2)
    E3_sc = Ploop * (C_XI_NY**4) / (u3s**2)
    return math.sqrt(u1s), math.sqrt(u3s), lam3, E1_sc, E3_sc

tau_eq_high = math.log(COSMO_FULL.t_eq / 1e-35)  # T_PT ~ 10^14 GeV
print(f"High-scale e-folds to equality (t_PT = 1e-35 s -> t_eq): Delta ln t_eq = {tau_eq_high:.2f}")
for Ploop in [0.001, P_FIG_BEST, 0.007]:
    # Branch r >= 1: worst case at P3 = 1.0, critical 2A1 = Al + A3
    P3_hi = 1.0
    P1_crit_hi = (Ploop / math.sqrt(2.0) + P3_hi) / 2.0
    g1h, g3h, lam_hi, E1_hi, E3_hi = spin4n_exact(Ploop, P1_crit_hi, P3_hi)
    # Also check scaling amplitude jump across 2A1 = Al+A3 on r>=1 branch (P1 = 0.05 vs P1 = 0.95 at P3=0.5)
    _, _, _, _, E3_below = spin4n_exact(Ploop, 0.05, 0.5)
    _, _, _, _, E3_above = spin4n_exact(Ploop, 0.95, 0.5)
    # Branch r << 1: P3 = 1e-7, critical 2A1 = Al + A3
    P3_lo = 1e-7
    P1_crit_lo = (Ploop / math.sqrt(2.0) + P3_lo) / 2.0
    g1l, g3l, lam_lo, E1_lo, E3_lo = spin4n_exact(Ploop, P1_crit_lo, P3_lo)
    print(f"  Ploop={Ploop:.5f} | r>=1 max tau (P3=1): lam3={lam_hi:.5f}, tau={1/lam_hi:5.1f} ef | "
          f"r<<1 (P3=1e-7): lam3={lam_lo:.5f}, tau={1/lam_lo:6.1f} ef | "
          f"Jump(P3=.5, P1=.05->.95): E3={E3_below:6.1f}->{E3_above:.3e}")
    assert 1.0 / lam_hi < 34.0  # Strict upper bound <= 33.5 e-folds on r>=1 branch!

# Verify exact Riccati decay rate against full 4D ODE integration + full LambdaCDM PTA spectrum!
Ploop_ds, P3_ds = P_FIG_BEST, 1e-7
P1_ds = (Ploop_ds / math.sqrt(2.0) + P3_ds) / 2.0
g1s_ds, g3s_ds, lam3_ds, _, _ = spin4n_exact(Ploop_ds, P1_ds, P3_ds)

def c_xi_ny(ht):
    frac = np.clip((ht - 0.5) / (2.0 / 3.0 - 0.5), 0.0, 1.0)
    return 0.27 + (0.62 - 0.27) * frac

def rhs_ny_rd(tau, y):
    g1, g3, v1, v3 = y
    v12 = math.sqrt(2.0) * v1; v13 = math.hypot(v1, v3)
    dg1 = 0.5 * g1 * ((1.0 + v1**2) - 2.0 + Ploop_ds * C_XI_NY * C_NY * v1 / g1**2 + P3_ds * D_NY * v12 * C_XI_NY / g1**2)
    dg3 = 0.5 * g3 * ((1.0 + v3**2) - 2.0 + Ploop_ds * C_XI_NY * C_NY * v3 / g3**2
                      + 2.0 * P1_ds * D_NY * v13 * C_XI_NY / g1**2 - P3_ds * D_NY * v12 * C_XI_NY * g3**2 / g1**4)
    return [dg1, dg3, (1.0 - v1**2) * (k_vos_ms02(v1) / C_XI_NY - v1), (1.0 - v3**2) * (k_vos_ms02(v3) / C_XI_NY - v3)]

sol_pert = solve_ivp(rhs_ny_rd, (0.0, 100.0), [g1s_ds, g3s_ds * 0.999, V_S_NY, V_S_NY],
                     method="Radau", rtol=1e-12, atol=1e-14, t_eval=[0.0, 100.0])
lam3_ode = -math.log((g3s_ds**2 - sol_pert.y[1, -1]**2) / (g3s_ds**2 - (g3s_ds * 0.999)**2)) / 100.0
assert abs(lam3_ode - lam3_ds) / lam3_ds < 1e-3
print(f"  Riccati eigenvalue ODE check: analytic = {lam3_ds:.8f}, ODE = {lam3_ode:.8f}, rel_err = {abs(lam3_ode-lam3_ds)/lam3_ds:.2e}")

def solve_ny_cosmo(g1_i, g3_i, lnt_PT=math.log(1e-35)):
    def rhs(lnt, y):
        t = math.exp(lnt)
        ht = 0.5 if t < 1e-10 else float(COSMO_FULL.H_of_t(t)) * t
        cxi = float(c_xi_ny(ht))
        g1, g3 = max(y[0], 1e-9), max(y[1], 1e-9)
        v1, v3 = min(max(y[2], 1e-5), 0.99999), min(max(y[3], 1e-5), 0.99999)
        v12 = math.sqrt(2.0) * v1; v13 = math.hypot(v1, v3)
        dg1 = 0.5 * g1 * (2.0 * ht * (1.0 + v1**2) - 2.0 + Ploop_ds * cxi * C_NY * v1 / g1**2 + P3_ds * D_NY * v12 * cxi / g1**2)
        dg3 = 0.5 * g3 * (2.0 * ht * (1.0 + v3**2) - 2.0 + Ploop_ds * cxi * C_NY * v3 / g3**2
                          + 2.0 * P1_ds * D_NY * v13 * cxi / g1**2 - P3_ds * D_NY * v12 * cxi * g3**2 / g1**4)
        return [dg1, dg3, (1.0 - v1**2) * (k_vos_ms02(v1) / cxi - 2.0 * ht * v1),
                (1.0 - v3**2) * (k_vos_ms02(v3) / cxi - 2.0 * ht * v3)]
    lnt_ev = np.linspace(lnt_PT, math.log(COSMO_FULL.t0), 1400)
    sol = solve_ivp(rhs, (lnt_PT, math.log(COSMO_FULL.t0)), [g1_i, g3_i, V_S_NY, V_S_NY],
                    t_eval=lnt_ev, method="Radau", rtol=1e-10, atol=1e-12)
    return lnt_ev, sol.y

lnt_ds, y_ds = solve_ny_cosmo(0.1, 0.1)
lnt_sc, y_sc = solve_ny_cosmo(g1s_ds, g3s_ds)
cxi_ev = c_xi_ny(np.where(np.exp(lnt_ds) < 1e-10, 0.5, COSMO_FULL.H_of_t(np.exp(lnt_ds)) * np.exp(lnt_ds)))
h_ny_ns = {"mode": "2scale", "mu_rel": np.array([1.0, 1.0]), "P_self": np.array([Ploop_ds, Ploop_ds]),
           "Peff_self": np.array([Ploop_ds, Ploop_ds]), "lnt": lnt_ds,
           "gamma": np.vstack([y_ds[0], y_ds[1]]), "cxi": cxi_ev, "v": y_ds[3], "cosmo": COSMO_FULL}
h_ny_sc = {"mode": "2scale", "mu_rel": np.array([1.0, 1.0]), "P_self": np.array([Ploop_ds, Ploop_ds]),
           "Peff_self": np.array([Ploop_ds, Ploop_ds]), "lnt": lnt_sc,
           "gamma": np.vstack([y_sc[0], y_sc[1]]), "cxi": cxi_ev, "v": y_sc[3], "cosmo": COSMO_FULL}
om_ny_ns = compute_omega_gw(FREQS_5, GMU_FIG_BEST, h_ny_ns, n_emit=2)
om_ny_sc = compute_omega_gw(FREQS_5, GMU_FIG_BEST, h_ny_sc, n_emit=2)
rat_sp3 = om_ny_ns[1] / om_ny_sc[1]
sh_sp3 = math.sqrt(float(rat_sp3.max() / rat_sp3.min()))
rat_tot_eq = (2.0 * om_ny_sc[0] + om_ny_ns[1]) / (2.0 * om_ny_sc[0] + om_ny_sc[1])
print(f"  Non-scaling Spin(4N) PTA (Ploop=0.00234, P3=1e-7, t_PT=1e-35 s):")
print(f"    Species-3 ns/sc ratio at [1,3,10,30,100] nHz: {np.round(rat_sp3, 3)} (shape={sh_sp3:.3f})")
print(f"    Total (mu1=mu2=mu3) ns/sc ratio: {np.round(rat_tot_eq, 5)} (sp1+2 dominates by ~{float(2*om_ny_sc[0,0]/om_ny_sc[1,0]):.0f}x)")
assert rat_sp3.min() > 5.0 and rat_tot_eq.max() < 1.002

# Type IIB (p,q) Jacobian stability proof across 20 (gs, w) points (N=3) + N=7 check
lam_min_3, lam_max_3 = 1e9, 0.0
for gs in [0.04, 0.10, 0.25, 0.50, 0.90]:
    for wv in [0.001, 0.01, 0.1, 1.0]:
        h_j = solve_vos_1scale(gs, wv, n_spec=3, nu=1.0 / 3.0, rd_only=True)
        y_s = np.r_[h_j["xi_rd"], h_j["v_rd"]]
        c_a, d_c = h_j["c_arr"], h_j["d_ch"]
        def rhs_j(y):
            xi, v = np.maximum(y[:3], 1e-12), np.clip(y[3:], 1e-6, 0.999999)
            junc = np.zeros(3)
            for (i, j, k, dk) in d_c:
                D = dk * np.hypot(v[i], v[j]) / (xi[i] * xi[j] * (xi[i] + xi[j]))
                junc[i] += D; junc[j] += D; junc[k] -= D
            return np.r_[0.5 * (1.0 + v**2) * xi - xi + 0.5 * c_a * v + 0.5 * junc * xi**3,
                         (1.0 - v**2) * (k_vos(v) / xi - v)]
        Jmat = np.zeros((6, 6)); eps = 1e-7
        for m in range(6):
            yp = y_s.copy(); yp[m] += eps
            ym = y_s.copy(); ym[m] -= eps
            Jmat[:, m] = (rhs_j(yp) - rhs_j(ym)) / (2.0 * eps)
        lm = float(np.min(-np.real(np.linalg.eigvals(Jmat))))
        lam_min_3 = min(lam_min_3, lm); lam_max_3 = max(lam_max_3, lm)
print(f"  Type IIB 3-species RD Jacobian stability (20 (gs,w) points): min Re(-lambda) in [{lam_min_3:.4f}, {lam_max_3:.4f}] "
      f"=> tau_relax in [{1/lam_max_3:.2f}, {1/lam_min_3:.2f}] e-folds")
assert lam_min_3 > 0.20


# ==============================================================================
# SECTION 6: 14-Bin NG15 2-Parameter Template Bias, Inverse Dictionary & LVK 25 Hz Check
# ==============================================================================
print("\n" + "=" * 88)
print("SECTION 6: 14-BIN NG15 2-PARAM TEMPLATE BIAS, INVERSE DICTIONARY & LVK O3 25 Hz CHECK")
print("=" * 88)

# Precompute 14-bin gauge template library on log10(Gmu) in [-13.0, -9.5] with CubicSpline
LOG_GMU_GRID = np.linspace(-13.0, -9.5, 36)
LN_OMG_NG15 = np.log(np.array([
    compute_omega_gw(FREQS_NG15, 10.0**lg, hist_gauge, alpha_mode="fixed_0.1", n_emit=1, n_t=1000)[0]
    for lg in LOG_GMU_GRID
]))
LN_OMG_SPLINE = CubicSpline(LOG_GMU_GRID, LN_OMG_NG15, axis=0)

def fit_2param_ng15(om_target, weights=None):
    ln_t = np.log(om_target)
    w = np.ones_like(ln_t) if weights is None else np.asarray(weights, dtype=float)
    w = w / np.sum(w)
    def eval_lg(lg):
        ln_g = LN_OMG_SPLINE(lg)
        shift = float(np.sum(w * (ln_t - ln_g)))
        res = ln_t - (ln_g + shift)
        return float(np.sqrt(np.sum(w * res**2))), shift, float(np.exp(np.max(np.abs(res))))
    losses = [eval_lg(lg)[0] for lg in LOG_GMU_GRID]
    bi = int(np.argmin(losses))
    lo, hi = LOG_GMU_GRID[max(0, bi - 2)], LOG_GMU_GRID[min(len(LOG_GMU_GRID) - 1, bi + 2)]
    opt = minimize(lambda x: eval_lg(float(x[0]))[0], [LOG_GMU_GRID[bi]], bounds=[(lo, hi)], method="L-BFGS-B")
    lg_b = float(opt.x[0])
    rms, shift, mfac = eval_lg(lg_b)
    return 10.0**lg_b, math.exp(-shift), rms, mfac

# LVK O3 25 Hz check for Figueroa et al. (2307.02399) simplified template!
hist_gauge_early = solve_vos_1scale(single_p=1.0, cosmo=COSMO_FULL, t_start=1e-22)
om_g_25_fig = compute_omega_25hz(GMU_FIG_BEST, hist_gauge_early, alpha_mode="fixed_0.1", n_emit=1)
om_fig_25_best = (1.0 / P_FIG_BEST) * om_g_25_fig
om_fig_25_p001 = (1.0 / 0.001) * om_g_25_fig
om_fig_25_p007 = (1.0 / 0.007) * om_g_25_fig
print(f"LVK 25 Hz Gauge (Gmu=1.48e-12): Omega*h^2 = {om_g_25_fig:.3e}")
print(f"  2307.02399 1/p template at 25 Hz: p=0.00234 => {om_fig_25_best:.3e} ({om_fig_25_best/LVK_O3_25HZ_H2:.2f}x LVK O3 7.8e-9); "
      f"p=0.001 => {om_fig_25_p001:.3e}; p=0.007 => {om_fig_25_p007:.3e}")
assert om_fig_25_best > LVK_O3_25HZ_H2

# 6a. Forward 2-parameter template inference bias (uniform 14-bin & low-freq 5-bin weighted)
print("\n[6a] Forward 14-Bin NG15 2-Parameter Template Fit (Gmu_inf, p_inf) & LVK 25 Hz:")
W_LOW5 = np.array([1.0] * 5 + [0.0] * 9)
EARLY_CACHE = {
    gs: solve_vos_1scale(gs, P_FIG_BEST / compute_P_ij(0, 0, gs, 1.0, 0.99), n_spec=3, nu=1.0 / 3.0, t_start=1e-22)
    for gs in [0.08, 0.25, 0.50]
}
for Gmu1 in [GMU_FIG_BEST, 1e-11]:
    for gs in [0.08, 0.25, 0.50]:
        h = HIST_CACHE[(round(P_FIG_BEST, 6), gs, "1/3")]
        p_act = h["P_self"][0]
        h_early = EARLY_CACHE[gs]
        for am in ["fixed_0.1", "alphaL_0.37"]:
            om14 = np.sum(compute_omega_gw(FREQS_NG15, Gmu1, h, alpha_mode=am, n_emit=3), axis=0)
            gm_inf, p_inf, rms, mfac = fit_2param_ng15(om14)
            gm_inf5, p_inf5, _, _ = fit_2param_ng15(om14, weights=W_LOW5)
            om25 = compute_omega_25hz(Gmu1, h_early, alpha_mode=am, n_emit=3)
            print(f"  Gmu1={Gmu1:.2e} gs={gs:.2f} {am:11s} | 14bin: Gmu_inf/Gmu1={gm_inf/Gmu1:4.2f}, p_inf={p_inf:.4f} ({p_inf/p_act:5.1f}x), maxerr={mfac:.3f} | "
                  f"5bin: Gmu_inf/Gmu1={gm_inf5/Gmu1:4.2f} | Om25h2={om25:.2e}")

# 6b. Inverse Physical Dictionary: matching 2307.02399 best-fit NG15 spectrum!
print("\n[6b] Inverse Physical Dictionary: Matching 2307.02399 NG15 Spectrum (Gmu=1.48e-12, p=0.00234):")
om_target_ng15 = (1.0 / P_FIG_BEST) * GAUGE_CACHE_NG15[GMU_FIG_BEST]
ln_target = np.log(om_target_ng15)

# (i) At FIXED physical P11 = 0.00234, find Gmu1 that matches mean NG15 log-amplitude!
print("  (i) Fixed physical P11 = 0.00234, solving for required fundamental tension Gmu1:")
for gs, nu_v, am in [(0.08, 1.0 / 3.0, "fixed_0.1"), (0.08, 1.0 / 3.0, "alphaL_0.37"),
                     (0.25, 1.0 / 3.0, "alphaL_0.37"), (0.08, 0.5, "alphaL_0.37")]:
    if nu_v == 1.0 / 3.0 and gs in EARLY_CACHE:
        h_inv = EARLY_CACHE[gs]
    else:
        h_inv = solve_vos_1scale(gs, P_FIG_BEST / compute_P_ij(0, 0, gs, 1.0, 0.99), n_spec=3, nu=nu_v, t_start=1e-22)
    def diff_mean_ln(lg):
        om = np.sum(compute_omega_gw(FREQS_NG15, 10.0**lg, h_inv, alpha_mode=am, n_emit=3, n_t=700), axis=0)
        return float(np.mean(np.log(om) - ln_target))
    lg_req = brentq(diff_mean_ln, -12.5, -9.5, xtol=5e-4)
    gmu_req = 10.0**lg_req
    om_req = np.sum(compute_omega_gw(FREQS_NG15, gmu_req, h_inv, alpha_mode=am, n_emit=3), axis=0)
    res_max = float(np.exp(np.max(np.abs(np.log(om_req) - ln_target))))
    om25_req = compute_omega_25hz(gmu_req, h_inv, alpha_mode=am, n_emit=3)
    assert om25_req < LVK_O3_25HZ_H2
    print(f"    nu={nu_v:.3f} gs={gs:.2f} {am:11s} => Gmu1_req = {gmu_req:.2e} (log10={lg_req:.2f}, +{lg_req+11.83:.2f} dex vs 2307.02399) | "
          f"14bin_maxerr={res_max:.3f} | Om25h2={om25_req:.2e} (PASS LVK)")

# (ii) At FIXED tension Gmu1 = 1.48e-12 (gs = 0.25), find physical P11 (via w) required to match NG15 amplitude!
print("  (ii) Fixed tension Gmu1 = 1.48e-12 (gs = 0.25), solving for required physical P11 (via w):")
P11_gs25_w1 = compute_P_ij(0, 0, 0.25, 1.0, 0.99)
for nu_v, am in [(1.0 / 3.0, "fixed_0.1"), (1.0 / 3.0, "alphaL_0.37"), (0.5, "fixed_0.1"), (0.5, "alphaL_0.37")]:
    def diff_ln_p(log10_p):
        p_try = 10.0**log10_p
        w_try = p_try / P11_gs25_w1
        h_try = solve_vos_1scale(0.25, w_try, n_spec=3, nu=nu_v)
        om = np.sum(compute_omega_gw(FREQS_NG15, GMU_FIG_BEST, h_try, alpha_mode=am, n_emit=3, n_t=600), axis=0)
        return float(np.mean(np.log(om) - ln_target))
    lp_req = brentq(diff_ln_p, -6.5, -2.0, xtol=3e-3)
    p_req = 10.0**lp_req
    w_req = p_req / P11_gs25_w1
    h_req = solve_vos_1scale(0.25, w_req, n_spec=3, nu=nu_v, t_start=1e-22)
    om25_p = compute_omega_25hz(GMU_FIG_BEST, h_req, alpha_mode=am, n_emit=3)
    assert om25_p > LVK_O3_25HZ_H2
    print(f"    nu={nu_v:.3f} {am:11s} => P11_req = {p_req:.3e} (w = {w_req:.3e}, factor {P_FIG_BEST/p_req:6.1f}x smaller than p_eff) | "
          f"Om25h2={om25_p:.2e} (FAIL LVK)")

print("\n" + "=" * 88)
print(f"ALL ASSERTIONS PASSED CLEANLY. Total runtime: {time.time() - T0_WALL:.2f} s")
print("=" * 88)
