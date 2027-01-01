#!/usr/bin/env python3
"""
Verification suite for PC-008667 (PC-8667):
Physical prediction of wringing-film length drift L(t) - L(t_0) after gauge-block
thermal equilibration (revised submission addressing issue #13085 review).

Self-contained: Python stdlib + numpy + scipy only. Zero network or external file I/O.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")
os.environ.setdefault("OMP_NUM_THREADS", "4")
os.environ.setdefault("MKL_NUM_THREADS", "4")

import time
import numpy as np
from scipy.special import exp1, erf, erfc, lambertw
from scipy.optimize import brentq
from scipy.integrate import solve_ivp
from scipy.sparse import diags, kron, eye as speye, csc_matrix
from scipy.sparse.linalg import spsolve, factorized

# =============================================================================
# 0. Physical Constants & Model Parameters (with explicit SOURCED vs CHOSEN provenance)
# =============================================================================
# SOURCED (SI exact / ISO 3650):
K_B = 1.380649e-23      # J/K (SI exact)
N_A = 6.02214076e23     # 1/mol (SI exact)
R_GAS = K_B * N_A       # 8.314462618 J/(mol*K)
T_REF = 293.15          # K (20.0 C, ISO 3650 & NIST Monograph 180)
G_ACC = 9.80665         # m/s^2 (SI standard gravity)
YEAR_S = 365.25 * 86400.0

# SOURCED (ISO 3650 rectangular cross-section: L_n <= 10 mm -> 9x30 mm; L_n > 10 mm -> 9x35 mm):
W_ISO = 9.0e-3
LY_SHORT = 30.0e-3
LY_LONG = 35.0e-3
A0_SHORT = W_ISO * LY_SHORT      # 2.70e-4 m^2 = 2.70 cm^2
P_SHORT = 2.0 * (W_ISO + LY_SHORT)  # 78.0 mm

# Gauge-block materials:
#   SOURCED: E_plane from NIST Monograph 180 Appendix D (V_i = (1-nu^2)/(pi*E) in 10^-8 mm^2/N:
#            steel 139, ceramic 139, Cr3C2 86, WC 40); steel E=210 GPa, rho=7800 kg/m^3 from NIST Ch. 3 Eq. 3.8.
#   CHOSEN/UNSOURCED (representative handbook/phenomenological values, NOT individually measured for gauge-block grades):
#            H_p, A_H, m_creep (order-of-magnitude motivated by Baumberger & Caroli 2006 "few 10^-2"),
#            individual E, nu, rho for non-steel materials & fused silica.
MATERIALS = {
    "steel": {
        "name": "52100 Steel",
        "E_plane": 1.0 / (np.pi * 139e-14),  # 229.00 GPa (SOURCED: NIST App. D V=139)
        "E": 210.0e9, "nu": 0.29, "rho": 7800.0,
        "H_p": 7.8e9, "m_creep": 0.015, "A_H": 2.0e-19,
    },
    "ceramic": {
        "name": "ZrO2 Ceramic",
        "E_plane": 1.0 / (np.pi * 139e-14),  # 229.00 GPa (SOURCED: NIST App. D V=139)
        "E": 208.0e9, "nu": 0.30, "rho": 6050.0,
        "H_p": 12.5e9, "m_creep": 0.002, "A_H": 1.0e-19,
    },
    "Cr3C2": {
        "name": "Chrome Carbide",
        "E_plane": 1.0 / (np.pi * 86e-14),   # 370.13 GPa (SOURCED: NIST App. D V=86)
        "E": 345.0e9, "nu": 0.26, "rho": 7000.0,
        "H_p": 15.0e9, "m_creep": 0.002, "A_H": 1.5e-19,
    },
    "WC": {
        "name": "Tungsten Carbide",
        "E_plane": 1.0 / (np.pi * 40e-14),   # 795.77 GPa (SOURCED: NIST App. D V=40)
        "E": 755.0e9, "nu": 0.22, "rho": 14800.0,
        "H_p": 16.0e9, "m_creep": 0.001, "A_H": 2.0e-19,
    },
    "silica": {
        "name": "Fused Silica",
        "E_plane": 72.0e9 / (1.0 - 0.17**2), # 74.14 GPa (CHOSEN standard optical silica)
        "E": 72.0e9, "nu": 0.17, "rho": 2200.0,
        "H_p": 9.0e9, "m_creep": 0.005, "A_H": 6.5e-20,
    },
}

# Fluid thermophysical properties at T = 293.15 K:
#   SOURCED (NIST Chemistry WebBook saturation tables at 293.15 K):
#            gamma, eta, rho_l, p_sat, rho_v, M for water (C7732185), n-heptane (C142825),
#            n-decane (C124185), and n-dodecane (C112403).
#   CHOSEN/UNSOURCED (representative values):
#            all properties of light_mineral_oil and heavy_oil_grease; binary air diffusivities D_air;
#            contact angles theta_deg; ambient vapor activities RH_amb.
FLUIDS = {
    "water": {
        "gamma": 0.072736, "eta": 1.0016e-3, "rho_l": 998.16, "p_sat": 2339.3, "rho_v": 0.017314,
        "M": 0.018015, "D_air": 2.42e-5, "theta_deg": 20.0, "RH_amb": 0.45,
    },
    "n_heptane": {
        "gamma": 0.020235, "eta": 0.41186e-3, "rho_l": 683.75, "p_sat": 4729.6, "rho_v": 0.19555,
        "M": 0.10020, "D_air": 7.0e-6, "theta_deg": 5.0, "RH_amb": 1e-6,
    },
    "n_decane": {
        "gamma": 0.023860, "eta": 0.91238e-3, "rho_l": 730.33, "p_sat": 127.80, "rho_v": 7.4635e-3,
        "M": 0.14228, "D_air": 5.6e-6, "theta_deg": 5.0, "RH_amb": 1e-6,
    },
    "n_dodecane": {
        "gamma": 0.025390, "eta": 1.4866e-3, "rho_l": 749.36, "p_sat": 11.684, "rho_v": 8.1659e-4,
        "M": 0.17033, "D_air": 5.0e-6, "theta_deg": 5.0, "RH_amb": 1e-6,
    },
    "light_mineral_oil": {
        "gamma": 0.028, "eta": 0.025, "rho_l": 850.0, "p_sat": 1.0e-2, "rho_v": 1.0e-6,
        "M": 0.300, "D_air": 3.5e-6, "theta_deg": 5.0, "RH_amb": 1e-6,
    },
    "heavy_oil_grease": {
        "gamma": 0.030, "eta": 0.50, "rho_l": 870.0, "p_sat": 1.0e-4, "rho_v": 1.0e-8,
        "M": 0.400, "D_air": 3.0e-6, "theta_deg": 5.0, "RH_amb": 1e-6,
    },
}

# =============================================================================
# 1. Analytical Building Blocks: Saint-Venant Factor & 2D Bruggeman Flow Factors
# =============================================================================
def rect_squeeze_factor(lam, n_terms=100):
    """Exact Saint-Venant Fourier series for 2D rectangular squeeze flow on [-a,a]x[-b,b]."""
    lam = max(float(lam), 1.0 / float(lam))
    k = np.arange(n_terms)
    m = 2 * k + 1
    return float(1.0 - (192.0 / (np.pi**5 * lam)) * np.sum(np.tanh(m * np.pi * lam / 2.0) / (m**5)))

def solve_2d_poisson_cR(lam, nx=65, ny=None):
    """Direct 2D finite-difference Poisson PDE verification of c_R(lam)."""
    if ny is None:
        ny = max(65, int(round(65 * min(lam, 3.5))))
    hx = 2.0 / (nx + 1)
    hy = (2.0 * lam) / (ny + 1)
    Dx = diags([1.0, -2.0, 1.0], [-1, 0, 1], shape=(nx, nx), format="csc") / (hx**2)
    Dy = diags([1.0, -2.0, 1.0], [-1, 0, 1], shape=(ny, ny), format="csc") / (hy**2)
    L2 = kron(speye(ny, format="csc"), Dx, format="csc") + kron(Dy, speye(nx, format="csc"), format="csc")
    P = spsolve(L2, -np.ones(nx * ny)).reshape((ny, nx))
    P_pad = np.zeros((ny + 2, nx + 2))
    P_pad[1:-1, 1:-1] = P
    avg_P = np.trapezoid(np.trapezoid(P_pad, dx=hx, axis=1), dx=hy, axis=0) / (4.0 * lam)
    return float(3.0 * avg_P)

# 2D Bruggeman effective-medium flow factors phi_p (Poiseuille u^3) and phi_g (Knudsen u^2)
_ZS = np.linspace(-6.0, 6.0, 401)
_DZ = _ZS[1] - _ZS[0]
_PDF = np.exp(-0.5 * _ZS**2) / np.sqrt(2.0 * np.pi)

def bruggeman_flow_factors_solve(x, f_c=0.50):
    g = (1.0 - f_c) / f_c
    A_c = 0.5 * erfc(x / np.sqrt(2.0))
    if A_c >= f_c - 1e-9:
        return 0.0, 0.0
    h_pos = np.maximum(0.0, x + _ZS)
    u_mean = np.sum(h_pos * _PDF) * _DZ
    out = []
    for n in (3, 2):
        kn = h_pos**n
        keff = brentq(lambda ke: np.sum(_PDF * (kn - ke) / (kn + g * ke)) * _DZ, 1e-15, np.max(kn) + 1e-12)
        out.append(float(keff / (u_mean**n)))
    return out[0], out[1]

_X_GRID = np.concatenate([np.linspace(0.05, 1.0, 40), np.linspace(1.05, 6.0, 100), np.geomspace(6.2, 40.0, 40)])
_PHIP_GRID = np.zeros_like(_X_GRID)
_PHIG_GRID = np.zeros_like(_X_GRID)
for _i, _xv in enumerate(_X_GRID):
    _PHIP_GRID[_i], _PHIG_GRID[_i] = bruggeman_flow_factors_solve(_xv, f_c=0.50)

def flow_factors(u, h_rms):
    x = u / h_rms
    if x >= 40.0:
        return float(1.0 - 1.5 / x**2), float(1.0 - 1.0 / x**2)
    if x <= _X_GRID[0]:
        return 1e-6, 1e-6
    return float(np.interp(x, _X_GRID, _PHIP_GRID)), float(np.interp(x, _X_GRID, _PHIG_GRID))

# Yang-Persson spectral contact mechanics integral (arXiv:1004.1037 Appendix A, gamma_P = 0.45)
def persson_spectral_u_of_p(p_arr, E_star, h_rms=6e-9, lam0=5e-6, H=0.8, lam1=5e-9, gamma_P=0.45, n_q=300):
    q0 = 2.0 * np.pi / lam0
    q1 = 2.0 * np.pi / lam1
    qs = np.geomspace(q0, q1, n_q)
    C0 = (h_rms**2 * H) / (np.pi * q0**2 * (1.0 - (q0 / q1)**(2.0 * H)))
    Cq = C0 * (qs / q0)**(-2.0 * (H + 1.0))
    lnq = np.log(qs)
    dlnq = np.diff(lnq)
    f3 = qs**4 * Cq
    I3 = np.zeros(n_q)
    I3[1:] = np.cumsum(0.5 * (f3[:-1] + f3[1:]) * dlnq)
    w = np.zeros(n_q)
    w[1:] = (np.pi * I3[1:])**(-0.5)
    us = []
    for p in p_arr:
        arg = (w[1:] * p / E_star)**2
        e1 = exp1(np.clip(arg, 1e-300, 700.0))
        val = gamma_P * np.sqrt(np.pi) * (qs[1:]**3 * Cq[1:]) * w[1:] * 0.5 * e1
        us.append(np.trapezoid(val, lnq[1:]))
    return np.array(us)

# =============================================================================
# 2. Unified Thermodynamically Closed Coupled Rigid-Block Wringing-Film ODE Model
# =============================================================================
class UnifiedWringingModel:
    def __init__(self, mat1="steel", mat2="steel", fluid="light_mineral_oil",
                 W=W_ISO, Ly=LY_SHORT, L_block=25.0e-3,
                 h_rms=6.0e-9, lam0=5.0e-6, alpha=2.0,
                 alpha_bev=1.0e-3, w_bev=0.5e-3, L_bl=5.0e-3,
                 chi_pl=0.5, tau_creep=1.0,
                 RH_override=None, eta_override=None, rho_v_override=None,
                 V_nv=0.0, use_short_core=False,
                 bridge_mode=False, f_br_0=0.0, f_br_eq=0.0, c_br=0.0, tau_nucl=60.0):
        self.m1, self.m2 = MATERIALS[mat1], MATERIALS[mat2]
        self.fl = dict(FLUIDS[fluid])
        if RH_override is not None:
            self.fl["RH_amb"] = RH_override
        if eta_override is not None:
            self.fl["eta"] = eta_override
        if rho_v_override is not None:
            self.fl["rho_v"] = rho_v_override

        self.E_star = 1.0 / (1.0 / self.m1["E_plane"] + 1.0 / self.m2["E_plane"])
        self.H_eff = min(self.m1["H_p"], self.m2["H_p"])
        self.A_H = np.sqrt(self.m1["A_H"] * self.m2["A_H"])
        self.m_creep = 0.5 * (self.m1["m_creep"] + self.m2["m_creep"])
        self.chi_pl = chi_pl
        self.tau_creep = tau_creep

        self.W, self.Ly, self.L_block = W, Ly, L_block
        self.a, self.b = W / 2.0, Ly / 2.0
        self.A0 = W * Ly
        self.P = 2.0 * (W + Ly)
        self.p_ext = self.m1["rho"] * G_ACC * L_block

        self.h_rms = h_rms
        self.alpha = alpha
        self.u0 = h_rms / alpha
        self.q0 = 2.0 * np.pi / lam0
        self.beta = 0.4 * self.q0 * h_rms  # Persson (2008) arXiv:0805.0684 Eq. 14
        self.p_c = self.beta * self.E_star
        self.use_short_core = use_short_core
        self.u_pl = 0.45 * h_rms

        self.alpha_bev = alpha_bev
        self.w_bev = w_bev
        self.L_bl = L_bl
        self.cos_t = np.cos(np.radians(self.fl["theta_deg"]))
        self.g_cos = self.fl["gamma"] * self.cos_t
        self.v_m = self.fl["M"] / (self.fl["rho_l"] * N_A)
        self.v_bar = np.sqrt(8.0 * K_B * T_REF / (np.pi * self.fl["M"] / N_A))
        self.V_nv = V_nv

        self.bridge_mode = bridge_mode
        self.f_br_0 = f_br_0
        self.f_br_eq = f_br_eq
        self.c_br = c_br
        self.tau_nucl = tau_nucl
        if bridge_mode:
            wfl = FLUIDS["water"]
            g_w = wfl["gamma"] * np.cos(np.radians(wfl["theta_deg"]))
            vm_w = wfl["M"] / (wfl["rho_l"] * N_A)
            rh = max(min(self.fl["RH_amb"], 0.99), 0.05)
            self.d_K = -2.0 * g_w * vm_w / (K_B * T_REF * np.log(rh))
            self.p_br_unit = 2.0 * g_w / self.d_K
        else:
            self.d_K = 0.0
            self.p_br_unit = 0.0

    def creep_factor(self, t):
        return 1.0 + self.chi_pl * self.m_creep * np.log(1.0 + max(t, 0.0) / self.tau_creep)

    def p_cont(self, u, t):
        cf = self.creep_factor(t)
        p_exp = (self.p_c / cf) * np.exp(-u / self.u0)
        if self.use_short_core:
            p_core = (self.H_eff / cf) * np.exp(-(u / self.u_pl)**2)
            return p_exp + p_core
        return p_exp

    def p_vdw(self, u):
        return self.A_H / (6.0 * np.pi * u**3)

    def p_micro_bridges(self, t):
        if not self.bridge_mode:
            return 0.0
        f_br = min(self.f_br_eq, self.f_br_0 + self.c_br * np.log(1.0 + max(t, 0.0) / self.tau_nucl))
        return f_br * self.p_br_unit

    def meniscus_state(self, u, V_liq):
        V_gap = self.A0 * u
        if V_liq >= V_gap:
            V_exc = V_liq - V_gap
            V_bev_max = self.P * (u * self.w_bev + 0.5 * self.alpha_bev * self.w_bev**2)
            if V_exc <= V_bev_max:
                h_men = np.sqrt(u**2 + 2.0 * self.alpha_bev * V_exc / self.P)
                s_bev = (h_men - u) / self.alpha_bev
            else:
                h_edge = u + self.alpha_bev * self.w_bev
                V_fil = V_exc - V_bev_max
                c_fil = 1.0 - np.pi / 4.0
                r_edge = h_edge / (2.0 * self.cos_t)
                r_men = np.sqrt(r_edge**2 + V_fil / (c_fil * self.P))
                h_men = 2.0 * self.cos_t * r_men
                s_bev = self.w_bev
            return 1.0, 0.0, h_men, -2.0 * self.g_cos / h_men, s_bev
        else:
            f_w = max(V_liq / V_gap, 1e-6)
            disc = max((self.a + self.b)**2 - 4.0 * self.a * self.b * (1.0 - f_w), 0.0)
            delta_d = 0.5 * ((self.a + self.b) - np.sqrt(disc))
            return f_w, delta_d, u, -2.0 * self.g_cos / u, 0.0

    def grand_potential(self, u, V_liq, t):
        """Interfacial grand potential omega(u, V_liq, t) [J/m^2] (Lyapunov function of the coupled ODE)."""
        cf = self.creep_factor(t)
        w_el = (self.p_c / cf) * self.u0 * np.exp(-u / self.u0)
        if self.use_short_core:
            w_el += (self.H_eff / cf) * (0.5 * np.sqrt(np.pi) * self.u_pl) * erfc(u / self.u_pl)
        w_ext = self.p_ext * u
        w_vdw = -self.A_H / (12.0 * np.pi * u**2)
        f_w, _, _, _, s_bev = self.meniscus_state(u, V_liq)
        V_gap = self.A0 * u
        if V_liq <= V_gap:
            w_wet = -2.0 * self.g_cos * f_w
        else:
            V_exc = V_liq - V_gap
            V_bev_max = self.P * (u * self.w_bev + 0.5 * self.alpha_bev * self.w_bev**2)
            if V_exc <= V_bev_max:
                w_wet = -2.0 * self.g_cos * (1.0 + self.P * s_bev / self.A0)
            else:
                h_edge = u + self.alpha_bev * self.w_bev
                r_edge = h_edge / (2.0 * self.cos_t)
                c_fil = 1.0 - np.pi / 4.0
                V_fil = V_exc - V_bev_max
                r_men = np.sqrt(r_edge**2 + V_fil / (c_fil * self.P))
                w_wet = (-2.0 * self.g_cos * (1.0 + self.P * self.w_bev / self.A0)
                         - (2.0 * self.fl["gamma"] * c_fil * self.P / self.A0) * (r_men - r_edge))
        V_vol = max(V_liq - self.V_nv, 1e-30)
        dmu = K_B * T_REF * np.log(1.0 / max(self.fl["RH_amb"], 1e-12))
        w_chem = (dmu / self.v_m) * (V_vol / self.A0)
        if self.V_nv > 0.0:
            x_v = V_vol / V_liq
            x_nv = self.V_nv / V_liq
            w_mix = (K_B * T_REF / (self.v_m * self.A0)) * (
                V_vol * np.log(max(x_v, 1e-30)) + self.V_nv * np.log(max(x_nv, 1e-30))
            )
        else:
            w_mix = 0.0
        return float(w_el + w_ext + w_vdw + w_wet + w_chem + w_mix)

    def rhs(self, t, y):
        u, V_liq = y[0], max(y[1], self.V_nv + 1e-22)
        f_w, delta_d, h_men, p_men, s_bev = self.meniscus_state(u, V_liq)
        phip, phig = flow_factors(u, self.h_rms)
        a_w = max(self.a - delta_d, 1e-6)
        b_w = max(self.b - delta_d, 1e-6)
        cR_w = rect_squeeze_factor(b_w / a_w)

        area_fac = f_w + (self.P * s_bev) / self.A0
        p_net = self.p_cont(u, t) + area_fac * p_men - self.p_vdw(u) - self.p_ext - self.p_micro_bridges(t)
        R_hyd = max(4.0 * cR_w * self.fl["eta"] * f_w * (a_w**2) / (u**3 * phip), 1e4)
        du_dt = p_net / R_hyd

        V_vol = max(V_liq - self.V_nv, 0.0)
        if self.bridge_mode or V_vol <= 1e-22:
            dV_dt = 0.0
        else:
            x_vol = V_vol / V_liq
            RH_K = x_vol * np.exp(-2.0 * self.g_cos * self.v_m / (h_men * K_B * T_REF))
            drho_v = self.fl["rho_v"] * (RH_K - self.fl["RH_amb"])
            D_K_slit = 0.5 * self.v_bar * u
            D_eff_slit = 1.0 / (1.0 / self.fl["D_air"] + 1.0 / D_K_slit)
            P_eff = 4.0 * (a_w + b_w)
            res_slit = delta_d / max(0.5 * (self.P + P_eff) * u * phig * D_eff_slit, 1e-30)
            h_edge = u + self.alpha_bev * self.w_bev
            if s_bev < self.w_bev:
                h_avg_b = 0.5 * (max(h_men, u) + h_edge)
                D_K_b = 0.5 * self.v_bar * h_avg_b
                D_eff_b = 1.0 / (1.0 / self.fl["D_air"] + 1.0 / D_K_b)
                res_bev = (self.w_bev - s_bev) / (self.P * h_avg_b * D_eff_b)
            else:
                res_bev = 0.0
            res_ext = np.log(2.0 * self.L_bl / max(h_edge, 1e-9)) / (np.pi * self.P * self.fl["D_air"])
            dV_dt = -(drho_v / self.fl["rho_l"]) / (res_slit + res_bev + res_ext)
        return [du_dt, dV_dt]

    def run(self, u_init, V_init, t_end=10.0*86400.0, t0=3600.0):
        t_eval = np.unique(np.concatenate([
            np.geomspace(1.0, t0, 50),
            np.geomspace(t0, t_end, 300),
        ]))
        sol = solve_ivp(self.rhs, (0.0, t_end), [u_init, V_init], method="Radau",
                        t_eval=t_eval, rtol=1e-9, atol=[1e-14, 1e-21])
        assert sol.success, f"ODE solver failed: {sol.message}"
        u_t0 = float(np.interp(t0, sol.t, sol.y[0]))
        return sol, u_t0

# =============================================================================
# 3. 1D Hermite Beam & Two-Way Coupled 2D Nonlinear Kirchhoff-Love Plate (BFS C^1 FEM)
# =============================================================================
def hermite_1d_mats(L):
    M = (L / 420.0) * np.array([
        [156,    22*L,  54,   -13*L],
        [22*L,  4*L*L, 13*L, -3*L*L],
        [54,     13*L, 156,   -22*L],
        [-13*L,-3*L*L,-22*L,  4*L*L],
    ])
    K1 = (1.0 / (30.0 * L)) * np.array([
        [ 36,    3*L, -36,    3*L],
        [3*L,  4*L*L, -3*L,  -L*L],
        [-36,   -3*L,  36,   -3*L],
        [3*L,   -L*L, -3*L, 4*L*L],
    ])
    K2 = (1.0 / (L**3)) * np.array([
        [ 12,   6*L, -12,   6*L],
        [6*L, 4*L*L,-6*L, 2*L*L],
        [-12,  -6*L,  12,  -6*L],
        [6*L, 2*L*L,-6*L, 4*L*L],
    ])
    xi, wt = np.polynomial.legendre.leggauss(4)
    s = 0.5 * (xi + 1.0)
    w = 0.5 * wt * L
    H = np.array([[1 - 3*t**2 + 2*t**3, L*(t - 2*t**2 + t**3), 3*t**2 - 2*t**3, L*(-t**2 + t**3)] for t in s]).T
    Hpp = np.array([[(-6 + 12*t)/L**2, (-4 + 6*t)/L, (6 - 12*t)/L**2, (-2 + 6*t)/L] for t in s]).T
    C = (Hpp * w) @ H.T
    f_vec = np.array([L/2.0, L*L/12.0, L/2.0, -L*L/12.0])
    return M, K1, K2, C, f_vec

def solve_beam_winkler_1d(half_span, H_blk, dry_frac, E=210e9, nu=0.29, p_cap=1.0e6, u0=3.0e-9, nx=64):
    """Linearized 1D Euler-Bernoulli Winkler beam (C^1 Hermite FEM) for patch-testing & 1D comparison."""
    D_b = E * H_blk**3 / (12.0 * (1.0 - nu**2))
    k_c = p_cap / u0
    L = half_span / nx
    M1, _, K2_1, _, f1 = hermite_1d_mats(L)
    ndof = 2 * (nx + 1)
    K = np.zeros((ndof, ndof))
    F = np.zeros(ndof)
    x_m = (1.0 - dry_frac) * half_span
    for e in range(nx):
        xa, xb = e * L, (e + 1) * L
        frac_dry = 1.0 - max(0.0, min(xb, x_m) - xa) / L
        idx = slice(2*e, 2*e + 4)
        K[idx, idx] += D_b * K2_1 + k_c * M1
        F[idx] += (frac_dry * p_cap) * f1
    K[1, :] = 0.0; K[:, 1] = 0.0; K[1, 1] = 1.0; F[1] = 0.0
    sol = np.linalg.solve(K, F)
    l_el = (4.0 * D_b / k_c)**0.25
    return float(sol[0]), float(sol[-2]), float(dry_frac * u0), float(l_el)

class NonlinearKirchhoffPlate2D:
    """
    Bogner-Fox-Schmit (BFS) 16-DOF C^1 rectangular Kirchhoff-Love plate on quarter-domain [0,a]x[0,b]
    with symmetry BCs at x=0, y=0 and natural free-edge BCs at x=a, y=b.
    DOFs per node: [w, w_x, w_y, w_xy] -> local offset ld = dx + 2*dy.
    """
    def __init__(self, a, b, H_blk, E=210e9, nu=0.29, nx=8, ny=14):
        self.a, self.b, self.H_blk = a, b, H_blk
        self.E, self.nu = E, nu
        self.D_b = E * H_blk**3 / (12.0 * (1.0 - nu**2))
        self.nx, self.ny = nx, ny
        self.Lx, self.Ly = a / nx, b / ny

        Mx, K1x, K2x, Cx, fx = hermite_1d_mats(self.Lx)
        My, K1y, K2y, Cy, fy = hermite_1d_mats(self.Ly)
        self.Me = np.kron(Mx, My)
        self.fe_unit = np.kron(fx, fy)
        Ke_b = self.D_b * (
            np.kron(K2x, My) + np.kron(Mx, K2y)
            + nu * (np.kron(Cx, Cy.T) + np.kron(Cx.T, Cy))
            + 2.0 * (1.0 - nu) * np.kron(K1x, K1y)
        )

        # CRITICAL DOF mapping: ld = dx + 2*dy -> 0:w, 1:w_x, 2:w_y, 3:w_xy
        loc_map = [(ix, iy, dx + 2*dy) for ix in (0, 1) for dx in (0, 1) for iy in (0, 1) for dy in (0, 1)]
        self.ndof = 4 * (nx + 1) * (ny + 1)
        self.n_elem = nx * ny
        self.gdofs = np.zeros((self.n_elem, 16), dtype=int)
        self.elem_xy = np.zeros((self.n_elem, 4))
        rows, cols, vals_b, vals_m = [], [], [], []
        idx_e = 0
        for i in range(nx):
            for j in range(ny):
                gd = [4 * ((i + ix) * (ny + 1) + (j + iy)) + ld for (ix, iy, ld) in loc_map]
                self.gdofs[idx_e] = gd
                self.elem_xy[idx_e] = [i*self.Lx, (i+1)*self.Lx, j*self.Ly, (j+1)*self.Ly]
                rows.append(np.repeat(gd, 16)); cols.append(np.tile(gd, 16))
                vals_b.append(Ke_b.ravel()); vals_m.append(self.Me.ravel())
                idx_e += 1
        self.rr_all = np.concatenate(rows)
        self.cc_all = np.concatenate(cols)
        self.K_b = csc_matrix((np.concatenate(vals_b), (self.rr_all, self.cc_all)), shape=(self.ndof, self.ndof))
        self.M_glob = csc_matrix((np.concatenate(vals_m), (self.rr_all, self.cc_all)), shape=(self.ndof, self.ndof))

        bc = set()
        for j in range(ny + 1):
            bc.add(4*j + 1); bc.add(4*j + 3)                  # x=0: w_x = 0, w_xy = 0
        for i in range(nx + 1):
            n0 = i * (ny + 1)
            bc.add(4*n0 + 2); bc.add(4*n0 + 3)                # y=0: w_y = 0, w_xy = 0
        self.bc_dofs = np.array(sorted(bc), dtype=int)
        self.free_dofs = np.setdiff1d(np.arange(self.ndof), self.bc_dofs)

        # 2x2 Gauss-Legendre quadrature per element for nonlinear Yang-Persson foundation
        xi2, w2 = np.polynomial.legendre.leggauss(2)
        s2 = 0.5 * (xi2 + 1.0); wt2 = 0.5 * w2
        def h1d(s, L):
            return np.array([1 - 3*s**2 + 2*s**3, L*(s - 2*s**2 + s**3), 3*s**2 - 2*s**3, L*(-s**2 + s**3)])
        Nq, wq = [], []
        for qx in range(2):
            hx = h1d(s2[qx], self.Lx)
            for qy in range(2):
                hy = h1d(s2[qy], self.Ly)
                Nq.append(np.kron(hx, hy))
                wq.append(wt2[qx] * wt2[qy] * self.Lx * self.Ly)
        self.Nq = np.array(Nq)
        self.wq = np.array(wq)
        self.NNq = np.einsum("qi,qj->qij", self.Nq, self.Nq)

    def solve_linear_winkler(self, delta_d, p_cap, u0, load_1d_x=False, nu_override=None):
        """Linearized 2D Winkler plate solve (supports 1D x-load patch test when load_1d_x=True)."""
        k_c = p_cap / u0
        if nu_override is not None:
            # Rebuild with same D_b but custom nu for exact 1D-beam reduction patch test
            Mx, K1x, K2x, Cx, _ = hermite_1d_mats(self.Lx)
            My, K1y, K2y, Cy, _ = hermite_1d_mats(self.Ly)
            Ke_b = self.D_b * (
                np.kron(K2x, My) + np.kron(Mx, K2y)
                + nu_override * (np.kron(Cx, Cy.T) + np.kron(Cx.T, Cy))
                + 2.0 * (1.0 - nu_override) * np.kron(K1x, K1y)
            )
            K_b = csc_matrix((np.tile(Ke_b.ravel(), self.n_elem), (self.rr_all, self.cc_all)), shape=(self.ndof, self.ndof))
        else:
            K_b = self.K_b
        K = K_b + k_c * self.M_glob
        x_m = max(self.a - delta_d, 0.0)
        y_m = self.b if load_1d_x else max(self.b - delta_d, 0.0)
        wx = np.clip((np.minimum(self.elem_xy[:, 1], x_m) - self.elem_xy[:, 0]) / self.Lx, 0.0, 1.0)
        wy = np.ones(self.n_elem) if load_1d_x else np.clip((np.minimum(self.elem_xy[:, 3], y_m) - self.elem_xy[:, 2]) / self.Ly, 0.0, 1.0)
        f_dry = 1.0 - wx * wy
        F = np.zeros(self.ndof)
        np.add.at(F, self.gdofs, (f_dry[:, None] * p_cap) * self.fe_unit[None, :])
        sol = np.zeros(self.ndof)
        sol[self.free_dofs] = spsolve(K[self.free_dofs][:, self.free_dofs], F[self.free_dofs])
        return float(sol[0]), float(np.mean(f_dry) * u0)

    def _eval_u_perim(self, sol_vec, x_m, y_m):
        xs = np.linspace(0.0, self.a, self.nx + 1)
        ys = np.linspace(0.0, self.b, self.ny + 1)
        ix = min(int(x_m / self.Lx), self.nx - 1)
        iy = min(int(y_m / self.Ly), self.ny - 1)
        sx = (x_m - xs[ix]) / self.Lx
        sy = (y_m - ys[iy]) / self.Ly
        def h1d(s, L):
            return np.array([1 - 3*s**2 + 2*s**3, L*(s - 2*s**2 + s**3), 3*s**2 - 2*s**3, L*(-s**2 + s**3)])
        w_sum, L_sum = 0.0, 0.0
        if y_m > 1e-9:
            hx_m = h1d(sx, self.Lx)
            vals = []
            for yp in np.linspace(0.0, y_m, 12):
                jy = min(int(yp / self.Ly), self.ny - 1)
                sy_p = (yp - ys[jy]) / self.Ly
                vals.append(float(np.dot(np.kron(hx_m, h1d(sy_p, self.Ly)), sol_vec[self.gdofs[ix * self.ny + jy]])))
            w_sum += y_m * float(np.mean(vals)); L_sum += y_m
        if x_m > 1e-9:
            hy_m = h1d(sy, self.Ly)
            vals = []
            for xp in np.linspace(0.0, x_m, 12):
                jx = min(int(xp / self.Lx), self.nx - 1)
                sx_p = (xp - xs[jx]) / self.Lx
                vals.append(float(np.dot(np.kron(h1d(sx_p, self.Lx), hy_m), sol_vec[self.gdofs[jx * self.ny + iy]])))
            w_sum += x_m * float(np.mean(vals)); L_sum += x_m
        return max(w_sum / max(L_sum, 1e-12), 1.5e-9)

    def solve_nonlinear_self_consistent(self, delta_d, g_cos, p_c, u0, c_f, p_ext, A_H, sol_init=None, use_perim_meniscus=False):
        """
        Nonlinear 2D Kirchhoff-Love plate on Yang-Persson exponential contact + van der Waals
        with self-consistent meniscus suction p_men = 2*g_cos / h_men (h_men = u_wet_avg or local perimeter u(dOmega_w)).
        """
        x_m = max(self.a - delta_d, 0.0)
        y_m = max(self.b - delta_d, 0.0)
        wx = np.clip((np.minimum(self.elem_xy[:, 1], x_m) - self.elem_xy[:, 0]) / self.Lx, 0.0, 1.0)
        wy = np.clip((np.minimum(self.elem_xy[:, 3], y_m) - self.elem_xy[:, 2]) / self.Ly, 0.0, 1.0)
        w_el = wx * wy
        fw_area = float(np.mean(w_el))

        if fw_area <= 1e-12 or fw_area >= 1.0 - 1e-12:
            u_uni = brentq(lambda u: (p_c/c_f)*np.exp(-u/u0) - fw_area*2.0*g_cos/u - A_H/(6*np.pi*u**3) - p_ext, 1e-9, 150e-9)
            sol = np.zeros(self.ndof)
            sol[0::4] = u_uni
            V_tot = 4.0 * self.a * self.b * u_uni
            return sol, float(u_uni), float(u_uni), float(fw_area * V_tot), float(u_uni), float(u_uni)

        if sol_init is None:
            u_rig = brentq(lambda u: (p_c/c_f)*np.exp(-u/u0) - fw_area*2.0*g_cos/u - A_H/(6*np.pi*u**3) - p_ext, 1e-9, 150e-9)
            sol = np.zeros(self.ndof)
            sol[0::4] = u_rig
        else:
            sol = sol_init.copy()

        du_full = np.zeros(self.ndof)
        converged = False
        for _ in range(50):
            ue = sol[self.gdofs]
            uq = np.maximum(ue @ self.Nq.T, 1.5e-9)
            V_wet_q = np.sum(w_el[:, None] * uq * self.wq[None, :])
            A_wet_q = np.sum(w_el) * self.Lx * self.Ly
            h_men_eff = self._eval_u_perim(sol, x_m, y_m) if use_perim_meniscus else (V_wet_q / A_wet_q)
            p_men_mag = 2.0 * g_cos / h_men_eff

            pc_v = (p_c / c_f) * np.exp(-uq / u0)
            pvdw_v = A_H / (6.0 * np.pi * uq**3)
            f_v = pc_v - w_el[:, None] * p_men_mag - pvdw_v - p_ext
            df_du = -(pc_v / u0) + 3.0 * pvdw_v / uq

            Re = -np.einsum("eq,q,qi->ei", f_v, self.wq, self.Nq)
            Je = -np.einsum("eq,q,qij->eij", df_du, self.wq, self.NNq)
            R = self.K_b @ sol
            np.add.at(R, self.gdofs, Re)
            J = self.K_b + csc_matrix((Je.ravel(), (self.rr_all, self.cc_all)), shape=(self.ndof, self.ndof))
            du_free = spsolve(J[self.free_dofs][:, self.free_dofs], -R[self.free_dofs])
            du_full[:] = 0.0
            du_full[self.free_dofs] = du_free
            max_step_w = float(np.max(np.abs(du_full[0::4])))
            sol[self.free_dofs] += min(1.0, (2.5 * u0) / max(max_step_w, 1e-30)) * du_free
            if max_step_w < 1e-13:
                converged = True
                break
        assert converged, f"2D plate Newton did not converge (H={self.H_blk*1e3} mm, dd={delta_d*1e3} mm)"

        ue = sol[self.gdofs]
        uq = ue @ self.Nq.T
        V_tot_q = float(np.sum(uq * self.wq[None, :]))
        V_wet_q = float(np.sum(w_el[:, None] * uq * self.wq[None, :]))
        A_wet_q = float(np.sum(w_el) * self.Lx * self.Ly)
        V_dry_q = V_tot_q - V_wet_q
        A_dry_q = self.a * self.b - A_wet_q
        u_ctr = float(sol[0])
        u_mean = V_tot_q / (self.a * self.b)
        u_men_out = self._eval_u_perim(sol, x_m, y_m) if use_perim_meniscus else (V_wet_q / max(A_wet_q, 1e-18))
        u_dry_avg = V_dry_q / max(A_dry_q, 1e-18) if A_dry_q > 1e-18 else u_mean
        return sol, u_ctr, u_mean, 4.0 * V_wet_q, u_men_out, u_dry_avg

def run_coupled_2d_plate_ode(H_mm, fluid_name, t_out, rho_v_ov=None, fw0=0.95, nx=8, ny=14,
                             use_perim_meniscus=False, h_rms=6e-9, m_creep_scale=1.0, theta_deg_ov=None):
    """
    Two-way coupled time-dependent 2D nonlinear Kirchhoff-Love plate + evaporation/creep ODE:
      - Precomputes 2D deformed plate manifold (V_wet, h_men, u_dry_avg) vs delta_d;
      - Integrates dV_liq/dt using deformed dry-rim slit gap u_dry_avg(t) & meniscus h_men(t);
      - Re-solves 2D nonlinear plate at EVERY output time t with c_f(t) and V_liq(t).
    """
    mod = UnifiedWringingModel("steel", "steel", fluid_name, h_rms=h_rms, L_block=H_mm*1e-3,
                               rho_v_override=rho_v_ov, V_nv=0.0)
    if m_creep_scale != 1.0:
        mod.m_creep *= m_creep_scale
    if theta_deg_ov is not None:
        mod.fl["theta_deg"] = theta_deg_ov
        mod.cos_t = np.cos(np.radians(theta_deg_ov))
        mod.g_cos = mod.fl["gamma"] * mod.cos_t
    plate = NonlinearKirchhoffPlate2D(mod.a, mod.b, H_mm*1e-3, nx=nx, ny=ny)

    cf_ref = mod.creep_factor(min(10.0 * 86400.0, 0.5 * float(t_out[-1])))
    dd_grid = np.linspace(0.0, mod.a, 25)
    V_grid, uw_grid, ud_grid, uc_grid = np.zeros(25), np.zeros(25), np.zeros(25), np.zeros(25)
    sp = None
    for k, dd in enumerate(dd_grid):
        sp, uc, _, Vw, uw, ud = plate.solve_nonlinear_self_consistent(
            dd, mod.g_cos, mod.p_c, mod.u0, cf_ref, mod.p_ext, mod.A_H, sol_init=sp, use_perim_meniscus=use_perim_meniscus
        )
        V_grid[k], uw_grid[k], ud_grid[k], uc_grid[k] = Vw, uw, ud, uc
    V_rev, dd_rev, uw_rev, ud_rev = V_grid[::-1], dd_grid[::-1], uw_grid[::-1], ud_grid[::-1]

    disc0 = max((mod.a + mod.b)**2 - 4.0 * mod.a * mod.b * (1.0 - fw0), 0.0)
    dd0 = 0.5 * ((mod.a + mod.b) - np.sqrt(disc0))
    V_init = float(np.interp(dd0, dd_grid, V_grid))

    def dV_dt(t, y):
        V_liq = y[0]
        if V_liq <= 1e-21:
            return [0.0]
        dd = float(np.interp(V_liq, V_rev, dd_rev))
        h_men = float(np.interp(V_liq, V_rev, uw_rev))
        u_dry = float(np.interp(V_liq, V_rev, ud_rev))
        RH_K = np.exp(-2.0 * mod.g_cos * mod.v_m / (h_men * K_B * T_REF))
        drho_v = mod.fl["rho_v"] * max(RH_K - mod.fl["RH_amb"], 0.0)
        _, phig = flow_factors(u_dry, mod.h_rms)
        D_eff_slit = 1.0 / (1.0 / mod.fl["D_air"] + 1.0 / (0.5 * mod.v_bar * u_dry))
        a_w, b_w = max(mod.a - dd, 1e-6), max(mod.b - dd, 1e-6)
        P_eff = 4.0 * (a_w + b_w)
        res_slit = dd / max(0.5 * (mod.P + P_eff) * u_dry * phig * D_eff_slit, 1e-30)
        h_edge = u_dry + mod.alpha_bev * mod.w_bev
        h_avg_b = 0.5 * (max(h_men, u_dry) + h_edge)
        D_eff_b = 1.0 / (1.0 / mod.fl["D_air"] + 1.0 / (0.5 * mod.v_bar * h_avg_b))
        res_bev = mod.w_bev / (mod.P * h_avg_b * D_eff_b)
        res_ext = np.log(2.0 * mod.L_bl / max(h_edge, 1e-9)) / (np.pi * mod.P * mod.fl["D_air"])
        return [-(drho_v / mod.fl["rho_l"]) / (res_slit + res_bev + res_ext)]

    def ev_dry(t, y):
        return y[0] - 1e-21
    ev_dry.terminal = True
    ev_dry.direction = -1

    sol = solve_ivp(dV_dt, (0.0, float(t_out[-1])), [V_init], method="Radau", events=ev_dry,
                    dense_output=True, rtol=1e-7, atol=1e-22)
    assert sol.success, f"Coupled 2D plate ODE failed: {sol.message}"
    t_dry = float(sol.t[-1])

    u_ctr_nm = np.zeros(len(t_out))
    dd_mm = np.zeros(len(t_out))
    sp = None
    for k, tp in enumerate(t_out):
        Vt = float(sol.sol(tp)[0]) if tp <= t_dry else 0.0
        cf = mod.creep_factor(tp)
        if Vt <= 1e-21:
            dd_k = mod.a
        else:
            dd_k = float(np.interp(Vt, V_rev, dd_rev))
            sp, uc, _, Vw, _, _ = plate.solve_nonlinear_self_consistent(
                dd_k, mod.g_cos, mod.p_c, mod.u0, cf, mod.p_ext, mod.A_H, sol_init=sp, use_perim_meniscus=use_perim_meniscus
            )
            if abs(Vw - Vt) / max(Vt, 1e-20) > 1e-3:
                def f_dd(d_try):
                    _, _, _, Vw_t, _, _ = plate.solve_nonlinear_self_consistent(
                        d_try, mod.g_cos, mod.p_c, mod.u0, cf, mod.p_ext, mod.A_H, sol_init=sp, use_perim_meniscus=use_perim_meniscus
                    )
                    return Vw_t - Vt
                lo, hi = max(0.0, dd_k - 0.5e-3), min(mod.a, dd_k + 0.5e-3)
                if f_dd(lo) * f_dd(hi) <= 0.0:
                    dd_k = brentq(f_dd, lo, hi, xtol=1e-7)
        sp, uc, _, _, _, _ = plate.solve_nonlinear_self_consistent(
            dd_k, mod.g_cos, mod.p_c, mod.u0, cf, mod.p_ext, mod.A_H, sol_init=sp, use_perim_meniscus=use_perim_meniscus
        )
        u_ctr_nm[k] = uc * 1e9
        dd_mm[k] = dd_k * 1e3
    dip_nm = float(np.min(uc_grid - uc_grid[0]) * 1e9)
    return u_ctr_nm, dd_mm, dip_nm

# =============================================================================
# 4. Run All Verification Groups
# =============================================================================
def main():
    t_start = time.perf_counter()
    n_pass = 0
    n_total = 0

    def check(cond, msg):
        nonlocal n_pass, n_total
        n_total += 1
        tag = "[PASS]" if cond else "[FAIL]"
        print(f"  {tag} {msg}")
        if not cond:
            raise AssertionError(f"Check failed: {msg}")
        n_pass += 1

    print("=" * 80)
    print("PC-008667 VERIFICATION SUITE (REVISED): WRINGING-FILM POST-EQUILIBRATION DRIFT")
    print("=" * 80)

    # --- GROUP 0: Explicit Parameter Provenance Audit ---
    print("\n[Group 0] Parameter Provenance Summary (Sourced vs Chosen/Unsourced)")
    print("  SOURCED: SI exact (k_B, N_A, g, T_ref=293.15 K); ISO 3650 (9x30 & 9x35 mm);")
    print("           NIST Mono 180 (w_bev=0.5 mm p.15/18, steel E=210 GPa & rho=7800 kg/m^3 p.26,")
    print("           App. D V_i=139/139/86/40e-8 mm^2/N); NIST WebBook 293.15 K saturation")
    print("           (water, n-heptane, n-decane, n-dodecane); Persson 2008 (alpha~2, beta~0.4*q0*h_rms).")
    print("  CHOSEN / UNSOURCED: h_rms (3-12 nm, base 6 nm; Scen IV 8 nm), lam0=5 um, H=0.8, lam1=5 nm,")
    print("           gamma_P=0.45, u_pl=0.45*h_rms; H_p, A_H, m_creep (0.001-0.015), chi_pl (0.5/0.8),")
    print("           tau_creep=1 s; alpha_bev (1.0-1.5e-3), L_bl=5 mm, theta_deg (20/5 deg), D_air;")
    print("           all mineral-oil/grease properties; humid bridge coeffs (f_br_0, f_br_eq, c_br, tau_nucl);")
    print("           scenario initial conditions (u_init, V_init, V_nv, eta_override, t0=1 h).")

    # --- GROUP 1: Geometry & Bruggeman Flow Factors ---
    print("\n[Group 1] 2D Rectangular Saint-Venant Factor & Bruggeman Flow Factors")
    for name, lam in [("Square 1:1", 1.0), ("Rect 2:1", 2.0), ("ISO 9x30mm", 30.0/9.0), ("ISO 9x35mm", 35.0/9.0)]:
        c_ana = rect_squeeze_factor(lam)
        c_pde = solve_2d_poisson_cR(lam, nx=65)
        rel = abs(c_pde - c_ana) / c_ana
        check(rel < 1e-3, f"c_R({name}, lam={lam:.3f}): analytic={c_ana:.6f}, 2D-PDE={c_pde:.6f}, rel_err={rel:.2e}")

    phip20, phig20 = bruggeman_flow_factors_solve(20.0, f_c=0.50)
    tripp_p20 = 1.0 - 1.5 / 20.0**2
    tripp_g20 = 1.0 - 1.0 / 20.0**2
    check(abs(phip20 - tripp_p20) < 1e-4, f"Bruggeman phi_p(20)={phip20:.6f} matches Tripp 1-1.5/x^2={tripp_p20:.6f}")
    check(abs(phig20 - tripp_g20) < 1e-4, f"Bruggeman phi_g(20)={phig20:.6f} matches 1-1.0/x^2={tripp_g20:.6f}")
    phip0, phig0 = bruggeman_flow_factors_solve(0.0, f_c=0.50)
    check(phip0 == 0.0 and phig0 == 0.0, "Percolation cutoff: phi_p(0)=phi_g(0)=0 at A_c=0.50")

    # --- GROUP 2: Yang-Persson Spectral Law, Lambert-W Equilibria & Contact-Area Diagnostic ---
    print("\n[Group 2] Yang-Persson Spectral Law, Lambert-W_{-1} Equilibria & Contact-Area Audit")
    Es_st = 1.0 / (2.0 * np.pi * 139e-14)
    ps_spec = np.geomspace(1e4, 2.5e7, 10)
    us_spec = persson_spectral_u_of_p(ps_spec, Es_st, h_rms=6e-9, lam0=5e-6, gamma_P=0.45)
    sl, ic = np.polyfit(us_spec / 6e-9, np.log(ps_spec / Es_st), 1)
    p_fit = np.exp(ic) * Es_st * np.exp(sl * us_spec / 6e-9)
    max_spec_err = float(np.max(np.abs(ps_spec / p_fit - 1.0)))
    check(max_spec_err < 5e-3, f"Yang-Persson spectral integral vs exponential [0.01-25 MPa]: alpha={-sl:.3f}, beta={np.exp(ic):.4e}, max_rel_err={max_spec_err:.2e}")

    h_rms = 6.0e-9
    u0 = h_rms / 2.0
    q0 = 2.0 * np.pi / 5.0e-6
    beta = 0.4 * q0 * h_rms
    p_c = beta * Es_st
    g_oil = FLUIDS["light_mineral_oil"]["gamma"] * np.cos(np.radians(5.0))

    fw_t = 0.30
    C_num = 2.0 * g_oil / (p_c * u0)
    u_W_fw = float(np.real(-u0 * lambertw(-fw_t * C_num, k=-1)))
    u_num_fw = brentq(lambda u: p_c * np.exp(-u / u0) - fw_t * 2.0 * g_oil / u, 1e-9, 100e-9, xtol=1e-22, rtol=1e-14)
    check(abs(u_W_fw - u_num_fw) < 1e-20, f"Fixed-f_w Lambert-W_-1: u_W={u_W_fw*1e9:.6f} nm vs root={u_num_fw*1e9:.6f} nm (err={abs(u_W_fw-u_num_fw):.1e} m)")

    h_liq = 5.0e-9
    K_V = np.sqrt(2.0 * g_oil * h_liq / p_c) / (2.0 * u0)
    u_W_V = float(np.real(-2.0 * u0 * lambertw(-K_V, k=-1)))
    u_num_V = brentq(lambda u: p_c * np.exp(-u / u0) - 2.0 * g_oil * h_liq / u**2, 2.0 * u0, 100e-9, xtol=1e-22, rtol=1e-14)
    check(abs(u_W_V - u_num_V) < 1e-20, f"Fixed-volume Lambert-W_-1 (h_liq=5nm): u_W={u_W_V*1e9:.6f} nm vs root={u_num_V*1e9:.6f} nm")

    eps = 1e-5
    u_plus = float(np.real(-2.0 * u0 * lambertw(-K_V * np.exp(0.25 * eps), k=-1)))
    u_minus = float(np.real(-2.0 * u0 * lambertw(-K_V * np.exp(-0.25 * eps), k=-1)))
    du_dln_num = (u_plus - u_minus) / eps
    du_dln_ana = -u0 / (1.0 - 2.0 * u0 / u_W_V)
    check(abs(du_dln_num - du_dln_ana) / abs(du_dln_ana) < 1e-8,
          f"Constant-V elastocapillary sensitivity d(u)/d(ln h_liq): num={du_dln_num*1e9:.4f} nm, ana={du_dln_ana*1e9:.4f} nm")

    # Explicit contact-area audit (honestly quantifying the 30x mechanical-vs-electrical discrepancy!)
    fw_rb = h_liq / u_W_V
    p_rb = 2.0 * g_oil * h_liq / u_W_V**2
    F_rb = p_rb * A0_SHORT
    A_pl_cm2 = (F_rb / MATERIALS["steel"]["H_p"]) * 1e4
    qs = np.geomspace(q0, 2.0 * np.pi / 5.0e-9, 500)
    C0 = (h_rms**2 * 0.8) / (np.pi * q0**2 * (1.0 - (q0 / qs[-1])**(1.6)))
    Cq = C0 * (qs / q0)**(-3.6)
    G_full = (np.pi / 4.0) * Es_st**2 * np.trapezoid(qs**4 * Cq, np.log(qs))
    A_el_cm2 = float(erf(p_rb / (2.0 * np.sqrt(G_full))) * A0_SHORT * 1e4)
    ratio_pl_nist = A_pl_cm2 / 1.0e-5
    ratio_el_nist = A_el_cm2 / 1.0e-5
    # Holm constriction area for R = 0.003 Ohm, rho_e = 2.2e-7 Ohm*m (N=1 vs N=10 spots)
    rho_e_st, R_nist = 2.2e-7, 0.003
    A_holm_1 = np.pi * rho_e_st**2 / (4.0 * 1 * R_nist**2) * 1e4
    A_holm_10 = np.pi * rho_e_st**2 / (4.0 * 10 * R_nist**2) * 1e4
    print(f"  Illustrative trace-oil state (h_liq=5 nm, chosen): u_eq={u_W_V*1e9:.2f} nm, f_w={fw_rb:.2f}, F_adh={F_rb:.1f} N")
    print(f"  Contact-area audit vs NIST Mono 180 electrical area (~1e-5 cm^2 from R~0.003 Ohm):")
    print(f"    Mechanical plastic limit A_pl = F_adh/H_p = {A_pl_cm2:.2e} cm^2 ({ratio_pl_nist:.1f}x LARGER than 1e-5 cm^2)")
    print(f"    Persson elastic limit    A_el             = {A_el_cm2:.2e} cm^2 ({ratio_el_nist:.1f}x LARGER than 1e-5 cm^2)")
    print(f"    Holm electrical spots (R=0.003 Ohm, rho_e=2.2e-7): N=1 -> {A_holm_1:.2e} cm^2, N=10 -> {A_holm_10:.2e} cm^2")
    check(25.0 < ratio_pl_nist < 35.0 and ratio_el_nist > ratio_pl_nist,
          f"Discrepancy quantified transparently: A_pl={A_pl_cm2:.2e} cm^2 is {ratio_pl_nist:.1f}x NIST 1e-5 cm^2 (NOT claimed consistent)")

    # --- GROUP 3: Closed-Form Timescales & Block-Width Invariance of Lambda_evap ---
    print("\n[Group 3] Closed-Form Timescales at T = 293.15 K (ISO 9x30 mm Steel-Steel, h_rms=6 nm)")
    cR_iso = rect_squeeze_factor(LY_SHORT / W_ISO)
    a_iso = W_ISO / 2.0
    print(f"  {'Fluid':18s} | {'u_eq(nm)':>8s} | {'tau_sq(h)':>9s} | {'tau_imb(h)':>10s} | {'tau_evap(d)':>11s} | {'Lam_evap':>9s}")
    for fname, fl in FLUIDS.items():
        g_cos = fl["gamma"] * np.cos(np.radians(fl["theta_deg"]))
        p_ext = MATERIALS["steel"]["rho"] * G_ACC * 25e-3
        u_eq = brentq(lambda u: p_c * np.exp(-u / u0) - (p_ext + 2.0 * g_cos / u), 1e-9, 100e-9)
        p_eq = 2.0 * g_cos / u_eq + p_ext
        phip, phig = flow_factors(u_eq, h_rms)
        stiff = 1.0 - (u0 / u_eq) * (2.0 * g_cos / u_eq) / p_eq
        tau_sq = (4.0 * fl["eta"] * a_iso**2 * cR_iso * u0) / (u_eq**3 * phip * p_eq * stiff)
        tau_imb = (6.0 * fl["eta"] * a_iso**2) / (u_eq * phip * g_cos)
        v_bar = np.sqrt(8.0 * K_B * T_REF / (np.pi * fl["M"] / N_A))
        D_eff = 1.0 / (1.0 / fl["D_air"] + 1.0 / (0.5 * v_bar * u_eq))
        v_m = fl["M"] / (fl["rho_l"] * N_A)
        RH_K = np.exp(-2.0 * g_cos * v_m / (u_eq * K_B * T_REF))
        drho_v = fl["rho_v"] * max(RH_K - fl["RH_amb"], 0.0)
        tau_evap = (fl["rho_l"] * a_iso**2) / (2.0 * D_eff * phig * drho_v)
        lam_ev = tau_evap / tau_sq
        print(f"  {fname:18s} | {u_eq*1e9:8.2f} | {tau_sq/3600:9.3f} | {tau_imb/3600:10.3f} | {tau_evap/86400:11.3f} | {lam_ev:9.2e}")
        a_alt = 7.5e-3
        tau_sq_alt = tau_sq * (a_alt / a_iso)**2
        tau_ev_alt = tau_evap * (a_alt / a_iso)**2
        if fname == "water":
            check(abs((tau_ev_alt / tau_sq_alt) / lam_ev - 1.0) < 1e-14,
                  f"Algebraic block-width a^2 cancellation in Lambda_evap (water: {lam_ev:.2e})")
            check(1.0 <= tau_evap/86400.0 <= 20.0, f"Water Knudsen evaporation timescale in day range ({tau_evap/86400:.2f} d)")
        if fname == "n_heptane":
            check(0.1 <= tau_evap/86400.0 <= 2.0, f"n-Heptane (petrol ether) evaporation timescale ({tau_evap/86400:.2f} d)")
        if fname == "heavy_oil_grease":
            check(tau_sq/3600.0 >= 1.0 and tau_evap/86400.0 > 1e6,
                  f"Heavy oil/grease squeeze-out ({tau_sq/3600:.2f} h at f_w=1) & non-volatility")

    # --- GROUP 4: Illustrative Qualitative NIST Scenarios, Lyapunov Decay & Analytic t_rev ---
    print("\n[Group 4] Illustrative Parameter-Regime Scenarios (Qualitative NIST Mono 180 Signatures)")
    t0 = 3600.0
    t_end = 10.0 * 86400.0

    # I-a: Heavy oil/grease squeeze-out + creep (Monotonic Shrink)
    m1a = UnifiedWringingModel("steel", "steel", "heavy_oil_grease", h_rms=6e-9, eta_override=1.0)
    s1a, u1a = m1a.run(26.0e-9, 0.25 * A0_SHORT * 26.0e-9, t_end=t_end, t0=t0)
    dL1a = (s1a.y[0, s1a.t >= t0] - u1a) * 1e9
    check(np.all(np.diff(dL1a) <= 1e-9) and dL1a[-1] < -2.0,
          f"Scenario I-a [chosen eta=1 Pa*s, u0=26nm, fw0=0.25]: monotonic shrink, dL(10d)={dL1a[-1]:+.2f} nm")

    # I-b: Dry/humid steel Kelvin-bridge aging + creep (Monotonic Shrink)
    m1b = UnifiedWringingModel("steel", "steel", "water", h_rms=6e-9, RH_override=0.50,
                               bridge_mode=True, f_br_0=0.002, f_br_eq=0.025, c_br=0.0020, tau_nucl=60.0)
    u1b_i = brentq(lambda u: m1b.p_cont(u, 0.0) - m1b.p_ext - m1b.p_vdw(u) - m1b.p_micro_bridges(0.0), 1e-9, 100e-9)
    s1b, u1b = m1b.run(u1b_i, 1e-20, t_end=t_end, t0=t0)
    dL1b = (s1b.y[0, s1b.t >= t0] - u1b) * 1e9
    check(np.all(np.diff(dL1b) <= 1e-9) and dL1b[-1] < -1.5,
          f"Scenario I-b [chosen RH=50%, c_br=0.002, f_br=0.002->0.025]: monotonic shrink, dL(10d)={dL1b[-1]:+.2f} nm")

    # II-a: Pre-equilibrated water + 15% oil trace drying at 45% RH (Monotonic Grow)
    m2a = UnifiedWringingModel("steel", "steel", "water", h_rms=6e-9, RH_override=0.45, V_nv=0.15*A0_SHORT*12e-9)
    u2a_i = brentq(lambda u: m2a.p_cont(u, 0.0) - m2a.p_ext - m2a.p_vdw(u) - 0.90*2.0*m2a.g_cos/u, 1e-9, 100e-9)
    s2a, u2a = m2a.run(u2a_i, 0.90 * A0_SHORT * u2a_i, t_end=t_end, t0=t0)
    dL2a = (s2a.y[0, s2a.t >= t0] - u2a) * 1e9
    check(np.all(np.diff(dL2a) >= -1e-9) and dL2a[-1] > 4.0,
          f"Scenario II-a [chosen water+15% oil, RH=45%, fw0=0.90]: monotonic grow, dL(10d)={dL2a[-1]:+.2f} nm")

    # II-b: Edge-oil fillet imbibition (Monotonic Grow)
    m2b = UnifiedWringingModel("steel", "steel", "heavy_oil_grease", h_rms=6e-9, eta_override=1.5)
    s2b, u2b = m2b.run(13.5e-9, 3.0 * A0_SHORT * 13.5e-9, t_end=t_end, t0=t0)
    dL2b = (s2b.y[0, s2b.t >= t0] - u2b) * 1e9
    check(np.all(np.diff(dL2b) >= -1e-9) and dL2b[-1] > 5.0,
          f"Scenario II-b [chosen eta=1.5 Pa*s, u0=13.5nm, Phi0=3.0]: monotonic grow, dL(10d)={dL2b[-1]:+.2f} nm")

    # IIIa: Slightly flooded n-dodecane + oil trace bevel+slit drying (SHRINK -> GROW)
    m3a = UnifiedWringingModel("steel", "steel", "n_dodecane", h_rms=6e-9, alpha_bev=1.5e-3, V_nv=0.20*A0_SHORT*14e-9)
    s3a, u3a = m3a.run(22.0e-9, 2.2 * A0_SHORT * 14.0e-9, t_end=30.0*86400.0, t0=t0)
    ts3a = s3a.t[s3a.t >= t0]
    dL3a = (s3a.y[0, s3a.t >= t0] - u3a) * 1e9
    idx_min3a = int(np.argmin(dL3a))
    check(0 < idx_min3a < len(dL3a) - 1 and dL3a[idx_min3a] < -5.0 and dL3a[-1] - dL3a[idx_min3a] > 2.0,
          f"Scenario IIIa [chosen C12+oil, u0=22nm, Phi0~2.3]: SHRINK->GROW min={dL3a[idx_min3a]:+.2f} nm @{ts3a[idx_min3a]/86400:.2f}d -> dL(30d)={dL3a[-1]:+.2f} nm")

    # IIIp: Pure n-dodecane (V_nv = 0, SHRINK -> GROW)
    m3p = UnifiedWringingModel("steel", "steel", "n_dodecane", h_rms=6e-9, alpha_bev=1.5e-3, V_nv=0.0)
    s3p, u3p = m3p.run(22.0e-9, 2.2 * A0_SHORT * 14.0e-9, t_end=30.0*86400.0, t0=t0)
    dL3p = (s3p.y[0, s3p.t >= t0] - u3p) * 1e9
    idx_min3p = int(np.argmin(dL3p))
    check(0 < idx_min3p < len(dL3p) - 1 and dL3p[idx_min3p] < -5.0 and dL3p[-1] > dL3p[idx_min3p] + 2.0,
          f"Scenario IIIp [chosen pure C12, u0=22nm, Phi0~2.3]: SHRINK->GROW min={dL3p[idx_min3p]:+.2f} nm -> dL(30d)={dL3p[-1]:+.2f} nm")

    # IV: Over-compressed steel + heavy oil + Brechet-Estrin creep (GROW -> SHRINK) + Lambert-W t_rev
    m4 = UnifiedWringingModel("steel", "steel", "heavy_oil_grease", h_rms=8e-9, eta_override=1.5, chi_pl=0.8)
    fw4 = 0.30
    u4_eq = brentq(lambda u: m4.p_cont(u, t0) - m4.p_ext - m4.p_vdw(u) - fw4*2.0*m4.g_cos/u, 1e-9, 100e-9)
    du4_i = -2.0e-9
    s4, u4 = m4.run(u4_eq + du4_i, fw4 * A0_SHORT * u4_eq, t_end=15.0*86400.0, t0=t0)
    ts4 = s4.t[s4.t >= t0]
    dL4 = (s4.y[0, s4.t >= t0] - u4) * 1e9
    idx_max4 = int(np.argmax(dL4))
    t_rev_num = float(ts4[idx_max4])
    p_cap4 = fw4 * 2.0 * m4.g_cos / u4_eq
    p_eq4 = m4.p_cont(u4_eq, t_rev_num)
    stiff_V4 = 1.0 - 2.0 * (m4.u0 / u4_eq) * (p_cap4 / p_eq4)
    phip4, _ = flow_factors(u4_eq, m4.h_rms)
    disc4 = (m4.a + m4.b)**2 - 4.0 * m4.a * m4.b * (1.0 - fw4)
    dd4 = 0.5 * ((m4.a + m4.b) - np.sqrt(disc4))
    aw4, bw4 = m4.a - dd4, m4.b - dd4
    tau_sq4 = (4.0 * rect_squeeze_factor(bw4 / aw4) * m4.fl["eta"] * fw4 * aw4**2 * m4.u0) / (u4_eq**3 * phip4 * p_eq4 * stiff_V4)
    M_cr4 = (m4.chi_pl * m4.m_creep) / m4.creep_factor(t_rev_num) / stiff_V4
    t_rev_ana = float(np.real(-tau_sq4 * lambertw(-M_cr4 / (abs(du4_i) / m4.u0), k=-1)))
    check(0 < idx_max4 < len(dL4) - 1 and dL4[idx_max4] > 0.2 and dL4[-1] < dL4[idx_max4] - 0.15,
          f"Scenario IV [chosen h_rms=8nm, eta=1.5, chi_pl=0.8, du0=-2nm]: GROW->SHRINK peak={dL4[idx_max4]:+.2f} nm @{t_rev_num/3600:.2f}h -> dL(15d)={dL4[-1]:+.2f} nm")
    check(abs(t_rev_ana / t_rev_num - 1.0) < 0.08,
          f"Analytic Lambert-W_-1 t_rev={t_rev_ana/3600:.2f} h vs ODE={t_rev_num/3600:.2f} h (ratio={t_rev_ana/t_rev_num:.3f})")

    # V: Three-phase GROW -> SHRINK -> GROW
    m5 = UnifiedWringingModel("steel", "steel", "n_dodecane", h_rms=6e-9, eta_override=0.25, alpha_bev=1.5e-3, V_nv=0.20*A0_SHORT*14e-9)
    s5, u5 = m5.run(13.0e-9, 3.5 * A0_SHORT * 14.0e-9, t_end=30.0*86400.0, t0=t0)
    ts5 = s5.t[s5.t >= t0]
    dL5 = (s5.y[0, s5.t >= t0] - u5) * 1e9
    idx_pk5 = int(np.argmax(dL5[:len(dL5)//2]))
    idx_tr5 = idx_pk5 + int(np.argmin(dL5[idx_pk5:]))
    check(dL5[idx_pk5] > 1.5 and dL5[idx_tr5] < -0.8 and dL5[-1] > dL5[idx_tr5] + 2.0,
          f"Scenario V [chosen C12+oil, eta=0.25, u0=13nm, Phi0~3.7]: 3-phase peak={dL5[idx_pk5]:+.2f}nm @{ts5[idx_pk5]/86400:.2f}d -> trough={dL5[idx_tr5]:+.2f}nm @{ts5[idx_tr5]/86400:.2f}d -> dL(30d)={dL5[-1]:+.2f}nm")

    # Thermodynamic Grand-Potential Lyapunov Check across all 7 closed trajectories
    for name, mod, sol in [("I-a", m1a, s1a), ("II-a", m2a, s2a), ("II-b", m2b, s2b),
                           ("IIIa", m3a, s3a), ("IIIp", m3p, s3p), ("IV", m4, s4), ("V", m5, s5)]:
        om = np.array([mod.grand_potential(sol.y[0, j], sol.y[1, j], sol.t[j]) for j in range(len(sol.t))])
        max_inc = float(np.max(np.diff(om)))
        check(max_inc <= 1e-13, f"Lyapunov dOmega/dt <= 0 [{name:4s}]: max(dOmega)={max_inc:+.3e} J/m^2")

    # Variational identity checks
    u_chk, t_chk = 15.0e-9, 3600.0
    du_fd, dV_fd = 1e-13, 1e-17
    for label_reg, V_chk in [("slit", 0.5 * A0_SHORT * u_chk), ("bevel", 1.8 * A0_SHORT * u_chk)]:
        domega_du = (m3a.grand_potential(u_chk + du_fd, V_chk, t_chk) - m3a.grand_potential(u_chk - du_fd, V_chk, t_chk)) / (2.0 * du_fd)
        f_w_c, _, h_men_c, p_men_c, s_bev_c = m3a.meniscus_state(u_chk, V_chk)
        p_net_c = m3a.p_cont(u_chk, t_chk) + (f_w_c + m3a.P * s_bev_c / m3a.A0) * p_men_c - m3a.p_vdw(u_chk) - m3a.p_ext
        check(abs(-domega_du - p_net_c) / abs(p_net_c) < 1e-6,
              f"Variational identity -d(omega)/du == p_net ({label_reg}): rel_err={abs(-domega_du-p_net_c)/abs(p_net_c):.2e}")
        dOmega_dV = m3a.A0 * (m3a.grand_potential(u_chk, V_chk + dV_fd, t_chk) - m3a.grand_potential(u_chk, V_chk - dV_fd, t_chk)) / (2.0 * dV_fd)
        x_v_c = (V_chk - m3a.V_nv) / V_chk
        RH_K_c = x_v_c * np.exp(-2.0 * m3a.g_cos * m3a.v_m / (h_men_c * K_B * T_REF))
        mu_drive = (K_B * T_REF / m3a.v_m) * np.log(RH_K_c / m3a.fl["RH_amb"])
        check(abs(dOmega_dV - mu_drive) / abs(mu_drive) < 1e-6,
              f"Variational identity A0*d(omega)/dV == (kT/v_m)ln(RH_K/RH_amb) ({label_reg}): rel_err={abs(dOmega_dV-mu_drive)/abs(mu_drive):.2e}")

    # U-shaped quasi-static equilibrium valley u_eq(Phi)
    u_flush = brentq(lambda u: m3p.p_cont(u, t0) - m3p.p_ext - m3p.p_vdw(u) - 2.0*m3p.g_cos/u, 1e-9, 100e-9)
    u_val = {}
    for phi_v in [0.2, 0.5, 1.0, 2.0, 4.0]:
        V_v = phi_v * A0_SHORT * u_flush
        def p_bal(u, V_fix=V_v):
            fw_v, _, _, pm_v, sb_v = m3p.meniscus_state(u, V_fix)
            return m3p.p_cont(u, t0) + (fw_v + m3p.P * sb_v / m3p.A0) * pm_v - m3p.p_vdw(u) - m3p.p_ext
        u_val[phi_v] = brentq(p_bal, 2.0 * m3p.u0, 100e-9) * 1e9
    check(u_val[0.2] > u_val[0.5] > u_val[1.0] and u_val[4.0] > u_val[2.0] > u_val[1.0],
          f"U-shaped valley u_eq(Phi) [nm]: Phi=0.2:{u_val[0.2]:.2f} > 0.5:{u_val[0.5]:.2f} > 1.0:{u_val[1.0]:.2f} < 2.0:{u_val[2.0]:.2f} < 4.0:{u_val[4.0]:.2f}")

    # --- GROUP 5: Time-Dependent 2D Rectangular Spatial PDE vs Reduced Saint-Venant ODE ---
    print("\n[Group 5] Time-Dependent 2D Rectangular Spatial PDE Validation (Scenario IIIa, 10 d)")
    nx_p, ny_p = 35, 65
    hx_p, hy_p = 2.0 / (nx_p + 1), 2.0 / (ny_p + 1)
    Dx = diags([1.0, -2.0, 1.0], [-1, 0, 1], shape=(nx_p, nx_p), format="csc") / (hx_p**2)
    Dy = diags([1.0, -2.0, 1.0], [-1, 0, 1], shape=(ny_p, ny_p), format="csc") / (hy_p**2)
    Ix, Iy = speye(nx_p, format="csc"), speye(ny_p, format="csc")
    lams_tab = np.linspace(1.0, 6.0, 26)
    cR_2d_tab = np.zeros_like(lams_tab)
    for k, lv in enumerate(lams_tab):
        L2 = kron(Iy, Dx, format="csc") + (1.0 / lv**2) * kron(Dy, Ix, format="csc")
        P = factorized(L2)(-np.ones(nx_p * ny_p)).reshape((ny_p, nx_p))
        Pp = np.zeros((ny_p + 2, nx_p + 2)); Pp[1:-1, 1:-1] = P
        cR_2d_tab[k] = 3.0 * np.trapezoid(np.trapezoid(Pp, dx=hx_p, axis=1), dx=hy_p, axis=0) / 4.0

    def rhs_2d_pde(t, y):
        u, V_liq = y[0], max(y[1], m3a.V_nv + 1e-22)
        f_w, dd, h_men, p_men, s_bev = m3a.meniscus_state(u, V_liq)
        phip, _ = flow_factors(u, m3a.h_rms)
        aw, bw = max(m3a.a - dd, 1e-6), max(m3a.b - dd, 1e-6)
        lam_w = max(bw / aw, aw / bw)
        cR_w = float(np.interp(min(lam_w, 6.0), lams_tab, cR_2d_tab))
        p_net = m3a.p_cont(u, t) + (f_w + m3a.P * s_bev / m3a.A0) * p_men - m3a.p_vdw(u) - m3a.p_ext
        R_hyd = max(4.0 * cR_w * m3a.fl["eta"] * f_w * (aw**2) / (u**3 * phip), 1e4)
        _, dV_dt = m3a.rhs(t, y)
        return [p_net / R_hyd, dV_dt]

    te_pde = np.geomspace(1.0, 10.0 * 86400.0, 150)
    s_ode_cmp = solve_ivp(m3a.rhs, (0.0, 10.0*86400.0), [22e-9, 2.2*A0_SHORT*14e-9], method="Radau", t_eval=te_pde, rtol=1e-9, atol=[1e-14, 1e-21])
    s_pde_cmp = solve_ivp(rhs_2d_pde, (0.0, 10.0*86400.0), [22e-9, 2.2*A0_SHORT*14e-9], method="Radau", t_eval=te_pde, rtol=1e-9, atol=[1e-14, 1e-21])
    max_pde_diff = float(np.max(np.abs(s_ode_cmp.y[0] - s_pde_cmp.y[0])) * 1e9)
    check(max_pde_diff < 1e-3, f"2D spatial PDE vs reduced ODE max |u_PDE - u_ODE| = {max_pde_diff:.3e} nm (< 1e-3 nm)")

    # --- GROUP 6: Two-Way Coupled Time-Dependent 2D Nonlinear Kirchhoff-Love Plate + Drift ODE ---
    print("\n[Group 6] Two-Way Coupled Time-Dependent 2D Nonlinear Kirchhoff Plate + ODE (9x30 mm)")
    # 6.1 Exact 1D-beam reduction & full-dry patch tests for 2D BFS plate FEM
    w1d_patch, _, _, _ = solve_beam_winkler_1d(4.5e-3, 5.0e-3, 0.1, nx=16)
    pl_patch = NonlinearKirchhoffPlate2D(4.5e-3, 15.0e-3, 5.0e-3, nx=16, ny=4)
    w2d_patch, _ = pl_patch.solve_linear_winkler(0.1 * 4.5e-3, 1.0e6, 3.0e-9, load_1d_x=True, nu_override=0.0)
    w2d_dry, _ = pl_patch.solve_linear_winkler(4.5e-3, 1.0e6, 3.0e-9)
    check(abs(w2d_patch - w1d_patch) * 1e9 < 1e-6,
          f"2D BFS plate 1D-reduction patch test (nu=0): 1D={w1d_patch*1e9:+.6f} nm vs 2D={w2d_patch*1e9:+.6f} nm (diff={abs(w2d_patch-w1d_patch)*1e9:.2e} nm)")
    check(abs(w2d_dry - 3.0e-9) * 1e9 < 1e-6,
          f"2D BFS plate full-dry rigid shift patch test: w(0,0)={w2d_dry*1e9:.8f} nm vs exact 3.00000000 nm")

    # 6.2 Day-scale (1 h -> 30 d) coupled 2D nonlinear plate + ODE for n-dodecane (f_w0 = 0.95)
    print("  [6a] Day-scale two-way coupled 2D plate + ODE (n-dodecane, f_w0=0.95, 1h -> 30d):")
    t_30d = np.array([3600.0, 86400.0, 3*86400.0, 5*86400.0, 30*86400.0])
    mod_rig_d = UnifiedWringingModel("steel", "steel", "n_dodecane", h_rms=6e-9, V_nv=0.0)
    u_i_d = brentq(lambda u: mod_rig_d.p_cont(u, 0.0) - mod_rig_d.p_ext - mod_rig_d.p_vdw(u) - 0.95*2*mod_rig_d.g_cos/u, 2*mod_rig_d.u0, 100e-9)
    sol_rd, _ = mod_rig_d.run(u_i_d, 0.95 * A0_SHORT * u_i_d, t_end=30*86400.0, t0=3600.0)
    ur_30d = np.interp(t_30d, sol_rd.t, sol_rd.y[0]) * 1e9
    print(f"    Rigid ODE  | u(1h,1d,5d,30d)=({ur_30d[0]:.2f},{ur_30d[1]:.2f},{ur_30d[3]:.2f},{ur_30d[4]:.2f}) nm | dL(30d)={ur_30d[-1]-ur_30d[0]:+.2f} nm")
    day_res = {}
    for H_mm in [0.5, 5.0, 9.0, 25.0, 50.0]:
        nx_h, ny_h = (16, 28) if H_mm < 1.0 else (8, 14)
        uc_d, dd_d, dip_d = run_coupled_2d_plate_ode(H_mm, "n_dodecane", t_30d, fw0=0.95, nx=nx_h, ny=ny_h)
        day_res[H_mm] = (uc_d, dd_d, dip_d)
        print(f"    H={H_mm:4.1f} mm | u(1h,1d,5d,30d)=({uc_d[0]:.2f},{uc_d[1]:.2f},{uc_d[3]:.2f},{uc_d[4]:.2f}) nm | dd(30d)={dd_d[-1]:.2f} mm | 2D-dip={dip_d:+.3f} nm | dL(30d)={uc_d[-1]-uc_d[0]:+.2f} nm")

    # Verify genuine day-scale 2D coupled predictions
    dL_5 = day_res[5.0][0][-1] - day_res[5.0][0][0]
    dL_9 = day_res[9.0][0][-1] - day_res[9.0][0][0]
    dL_25 = day_res[25.0][0][-1] - day_res[25.0][0][0]
    dL_50 = day_res[50.0][0][-1] - day_res[50.0][0][0]
    dL_rig = ur_30d[-1] - ur_30d[0]
    check(dL_5 < dL_9 < dL_25 < dL_50 and abs(dL_50 - dL_rig) < 0.35,
          f"Monotonic convergence to rigid ODE over 30 d: dL(5,9,25,50mm)=({dL_5:+.2f},{dL_9:+.2f},{dL_25:+.2f},{dL_50:+.2f}) nm -> rigid={dL_rig:+.2f} nm")
    check(day_res[5.0][2] < -0.10 and day_res[9.0][2] > -0.02,
          f"2D nonlinear plate negative-lever dip is sub-nm at H=5 mm ({day_res[5.0][2]:+.3f} nm) and vanishes at H=9 mm ({day_res[9.0][2]:+.3f} nm)")
    check(abs(day_res[0.5][0][3] - day_res[0.5][0][0]) < 0.25 and day_res[0.5][1][-1] > day_res[25.0][1][-1] + 1.0,
          f"H=0.5 mm exhibits early center screening (|dL(5d)|={abs(day_res[0.5][0][3]-day_res[0.5][0][0]):.2f} nm) + accelerated dry-rim recession (dd(30d)={day_res[0.5][1][-1]:.2f} vs {day_res[25.0][1][-1]:.2f} mm)")

    # 6.3 6-Year (1 h -> 6 yr) coupled 2D plate + ODE test vs Alvarez et al. (2018)
    print("  [6b] 6-year coupled 2D plate + ODE vs Alvarez et al. (2018) (obs: 0.5mm ~0, 5mm +3, 9mm -3 nm/yr):")
    t_6yr = np.array([3600.0, 86400.0, 10*86400.0, 100*86400.0,
                      1.0*YEAR_S, 2.0*YEAR_S, 3.0*YEAR_S, 4.0*YEAR_S, 5.0*YEAR_S, 6.0*YEAR_S])
    yrs_reg = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0])
    pub_max_abs_slope = 0.0
    tuned_slopes = {}
    for lbl, fl_n, rv_ov in [
        ("Water (45% RH, WebBook)", "water", None),
        ("n-Dodecane (WebBook)", "n_dodecane", None),
        ("Light mineral oil (rho_v=1e-6)", "light_mineral_oil", None),
        ("Tuned 4-yr oil (rho_v=5e-5, artificial)", "n_dodecane", 5.0e-5),
        ("Tuned 12-yr oil (rho_v=1.5e-5, artificial)", "n_dodecane", 1.5e-5),
    ]:
        print(f"    {lbl}:")
        sl_map = {}
        for H_mm in [0.5, 5.0, 9.0, 25.0]:
            nx_h, ny_h = (8, 12) if H_mm < 1.0 else (6, 10)
            uc_y, dd_y, dip_y = run_coupled_2d_plate_ode(H_mm, fl_n, t_6yr, rho_v_ov=rv_ov, fw0=0.95, nx=nx_h, ny=ny_h)
            slope_1_6 = float(np.polyfit(yrs_reg, uc_y[4:], 1)[0])
            sl_map[H_mm] = slope_1_6
            if rv_ov is None:
                pub_max_abs_slope = max(pub_max_abs_slope, abs(slope_1_6))
            print(f"      H={H_mm:4.1f}mm | dd[1y,6y]=({dd_y[4]:.2f},{dd_y[9]:.2f})mm | uc[1h,1y,6y]=({uc_y[0]:.2f},{uc_y[4]:.2f},{uc_y[9]:.2f})nm | slope(1-6y)={slope_1_6:+6.3f} nm/yr")
        if rv_ov is not None:
            tuned_slopes[rv_ov] = sl_map

    check(pub_max_abs_slope < 0.05,
          f"Alvarez et al. falsification (published fluids): max |slope(1-6yr)|={pub_max_abs_slope:.4f} nm/yr (<< |3| nm/yr obs)")
    check(tuned_slopes[5.0e-5][5.0] > 0.0 and tuned_slopes[5.0e-5][9.0] > 0.0
          and tuned_slopes[1.5e-5][5.0] > 0.0 and tuned_slopes[1.5e-5][9.0] > 0.0,
          f"Alvarez et al. falsification (tuned multi-yr oil): 5mm & 9mm BOTH drift positive ({tuned_slopes[1.5e-5][5.0]:+.2f}, {tuned_slopes[1.5e-5][9.0]:+.2f} nm/yr; never opposite signs)")
    check(tuned_slopes[1.5e-5][25.0] > tuned_slopes[1.5e-5][5.0] and tuned_slopes[1.5e-5][25.0] > tuned_slopes[1.5e-5][9.0],
          f"Alvarez et al. falsification (thickness ordering): H=25 mm ({tuned_slopes[1.5e-5][25.0]:+.3f} nm/yr) drifts MORE than 5-9 mm during partial drying")

    # 6.4 Local meniscus-perimeter sensitivity check: h_men = u(dOmega_w) vs interior mean u_wet_avg
    perim_30d, perim_6y, perim_dips = {}, {}, {}
    for H_mm in [5.0, 9.0, 25.0]:
        uc_p30, _, dp_p = run_coupled_2d_plate_ode(H_mm, "n_dodecane", t_30d, fw0=0.95, nx=8, ny=14, use_perim_meniscus=True)
        uc_p6y, _, _ = run_coupled_2d_plate_ode(H_mm, "n_dodecane", t_6yr, rho_v_ov=1.5e-5, fw0=0.95, nx=6, ny=10, use_perim_meniscus=True)
        perim_30d[H_mm] = float(uc_p30[-1] - uc_p30[0])
        perim_6y[H_mm] = float(np.polyfit(yrs_reg, uc_p6y[4:], 1)[0])
        perim_dips[H_mm] = dp_p
    check(perim_30d[5.0] < perim_30d[9.0] < perim_30d[25.0] and perim_dips[5.0] >= -0.01
          and 0.0 < perim_6y[5.0] < perim_6y[9.0] < perim_6y[25.0],
          f"Local perimeter h_men=u(dOmega_w) check: 30d dL=({perim_30d[5.0]:+.2f},{perim_30d[9.0]:+.2f},{perim_30d[25.0]:+.2f}) nm, "
          f"5mm dip={perim_dips[5.0]:+.3f} nm, 6yr slopes=({perim_6y[5.0]:+.3f},{perim_6y[9.0]:+.3f},{perim_6y[25.0]:+.3f}) nm/yr")

    # 6.5 2D BFS FEM mesh-convergence check at H=5 mm: (6,10) vs (8,14) vs (12,20)
    uc_610_30, _, dip_610 = run_coupled_2d_plate_ode(5.0, "n_dodecane", t_30d, fw0=0.95, nx=6, ny=10)
    dL5_610 = float(uc_610_30[-1] - uc_610_30[0])
    uc_814_6y, _, _ = run_coupled_2d_plate_ode(5.0, "n_dodecane", t_6yr, rho_v_ov=1.5e-5, fw0=0.95, nx=8, ny=14)
    sl5_814 = float(np.polyfit(yrs_reg, uc_814_6y[4:], 1)[0])
    uc_1220_30, _, dip_1220 = run_coupled_2d_plate_ode(5.0, "n_dodecane", t_30d, fw0=0.95, nx=12, ny=20)
    dL5_1220 = float(uc_1220_30[-1] - uc_1220_30[0])
    uc_1220_6y, _, _ = run_coupled_2d_plate_ode(5.0, "n_dodecane", t_6yr, rho_v_ov=1.5e-5, fw0=0.95, nx=12, ny=20)
    sl5_1220 = float(np.polyfit(yrs_reg, uc_1220_6y[4:], 1)[0])
    sl5_610 = tuned_slopes[1.5e-5][5.0]
    rel_30d = abs(dL5_1220 - dL_5) / abs(dL5_1220)
    rel_6yr = abs(sl5_1220 - sl5_814) / abs(sl5_1220)
    check(rel_30d < 0.03 and rel_6yr < 0.02 and abs(dip_1220 - day_res[5.0][2]) < 0.005,
          f"2D BFS mesh convergence (H=5 mm, 6x10 -> 8x14 -> 12x20): 30d dL=({dL5_610:+.3f},{dL_5:+.3f},{dL5_1220:+.3f}) nm "
          f"[rel={100*rel_30d:.2f}%], dip=({dip_610:+.3f},{day_res[5.0][2]:+.3f},{dip_1220:+.3f}) nm, "
          f"6yr slope=({sl5_610:+.4f},{sl5_814:+.4f},{sl5_1220:+.4f}) nm/yr [rel={100*rel_6yr:.2f}%]")

    # 6.6 Unsourced-parameter robustness of 6-year Alvarez falsification (rho_v=1.5e-5, H=5,9,25 mm)
    print("  [6c] Unsourced-parameter robustness of 6-year Alvarez falsification (rho_v=1.5e-5, 6x10 BFS):")
    all_rob_ok = True
    for p_lbl, p_kw in [
        ("h_rms=3 nm  ", dict(h_rms=3e-9)),
        ("h_rms=12 nm ", dict(h_rms=12e-9)),
        ("m_creep x3  ", dict(m_creep_scale=3.0)),
        ("theta=45 deg", dict(theta_deg_ov=45.0)),
    ]:
        rob_sl, rob_dip = {}, {}
        for H_mm in [5.0, 9.0, 25.0]:
            uc_r, _, dp_r = run_coupled_2d_plate_ode(H_mm, "n_dodecane", t_6yr, rho_v_ov=1.5e-5, fw0=0.95, nx=6, ny=10, **p_kw)
            rob_sl[H_mm] = float(np.polyfit(yrs_reg, uc_r[4:], 1)[0])
            rob_dip[H_mm] = dp_r
        # Falsification invariant: never opposite-sign +-3 nm/yr at 5 vs 9 mm, 9 mm dip == 0, and 25 mm never stays stable when 5 mm drifts >= 0.5 nm/yr
        inv_ok = (rob_sl[9.0] > -0.02 and abs(rob_dip[9.0]) < 0.01
                  and not (rob_sl[5.0] > 0.5 and rob_sl[9.0] < -0.5)
                  and (abs(rob_sl[5.0]) < 0.5 or rob_sl[25.0] > 0.70 * rob_sl[5.0]))
        all_rob_ok = all_rob_ok and inv_ok
        print(f"    {p_lbl} | slopes(5,9,25mm)=({rob_sl[5.0]:+.3f},{rob_sl[9.0]:+.3f},{rob_sl[25.0]:+.3f}) nm/yr | 2D-dip(5,9mm)=({rob_dip[5.0]:+.3f},{rob_dip[9.0]:+.3f}) nm")
    check(all_rob_ok, "Alvarez falsification robust across all 4 unsourced-parameter perturbations (no opposite-sign 5/9mm drift, 9mm dip=0.000 nm)")

    # --- GROUP 7: Cross-Material, Cross-Roughness, Regime Map & Lipus et al. Sensitivity ---
    print("\n[Group 7] Cross-Material, Cross-Roughness, Regime Map & Lipus et al. Sensitivity")
    print(f"  {'Pair':14s} | {'E*(GPa)':>7s} | {'u_eq,oil':>8s} | {'tau_sq(h)':>9s} | {'Creep10d':>8s} | {'DryReb':>7s}")
    u_wc_check, u_st_check = 0.0, 0.0
    for m1, m2, lbl in [("steel","steel","Steel/Steel"), ("ceramic","ceramic","ZrO2/ZrO2"),
                        ("Cr3C2","Cr3C2","Cr3C2/Cr3C2"), ("WC","WC","WC/WC"),
                        ("steel","silica","Steel/Quartz")]:
        mo = UnifiedWringingModel(m1, m2, "heavy_oil_grease", h_rms=6e-9, eta_override=1.0, use_short_core=True)
        ue = brentq(lambda u: mo.p_cont(u, t0) - mo.p_ext - mo.p_vdw(u) - 0.30*2.0*mo.g_cos/u, 1e-9, 100e-9)
        pe = 0.30 * 2.0 * mo.g_cos / ue + mo.p_ext + mo.p_vdw(ue)
        pp, _ = flow_factors(ue, 6e-9)
        st = 1.0 - (mo.u0 / ue) * (0.30 * 2.0 * mo.g_cos / ue) / pe
        tsq = (4.0 * 1.0 * a_iso**2 * cR_iso * 0.30 * mo.u0) / (ue**3 * pp * pe * st)
        dcr = -mo.u0 * ((mo.chi_pl * mo.m_creep) / st) * np.log(240.0) * 1e9
        mw = UnifiedWringingModel(m1, m2, "water", h_rms=6e-9, RH_override=0.45, use_short_core=True)
        uw9 = brentq(lambda u: mw.p_cont(u, t0) - mw.p_ext - mw.p_vdw(u) - 0.90*2.0*mw.g_cos/u, 1e-9, 100e-9)
        uw2 = brentq(lambda u: mw.p_cont(u, t0) - mw.p_ext - mw.p_vdw(u) - 0.20*2.0*mw.g_cos/u, 1e-9, 100e-9)
        print(f"  {lbl:14s} | {mo.E_star/1e9:7.1f} | {ue*1e9:6.2f}nm | {tsq/3600:9.2f} | {dcr:+6.2f}nm | {(uw2-uw9)*1e9:+5.2f}nm")
        if lbl == "Steel/Steel": u_st_check = ue
        if lbl == "WC/WC": u_wc_check = ue
    check(u_wc_check > u_st_check + 3.0e-9, f"Stiffness ordering verified: u_eq(WC)={u_wc_check*1e9:.2f} nm > u_eq(Steel)={u_st_check*1e9:.2f} nm")

    # Cross-roughness sensitivity (h_rms = 3, 6, 12 nm)
    print(f"  Roughness sweep (Steel/Steel, heavy oil f_w=0.30, lam0=5 um):")
    tsq_r = []
    for hr_nm in [3.0, 6.0, 12.0]:
        mr = UnifiedWringingModel("steel", "steel", "heavy_oil_grease", h_rms=hr_nm*1e-9, eta_override=1.0)
        ue = brentq(lambda u: mr.p_cont(u, t0) - mr.p_ext - mr.p_vdw(u) - 0.30*2.0*mr.g_cos/u, 1e-9, 120e-9)
        pe = 0.30 * 2.0 * mr.g_cos / ue + mr.p_ext + mr.p_vdw(ue)
        pp, _ = flow_factors(ue, hr_nm*1e-9)
        st = 1.0 - (mr.u0 / ue) * (0.30 * 2.0 * mr.g_cos / ue) / pe
        tsq = (4.0 * 1.0 * a_iso**2 * cR_iso * 0.30 * mr.u0) / (ue**3 * pp * pe * st)
        tsq_r.append(tsq / 3600.0)
        print(f"    h_rms={hr_nm:4.1f} nm -> u_eq={ue*1e9:5.2f} nm, tau_sq={tsq/3600:6.2f} h, rebound(0.9->0.2) ~ +{mr.u0*np.log(4.5)*1e9:.2f} nm")
    check(tsq_r[0] > tsq_r[1] > tsq_r[2], f"Smoother faces squeeze slower: tau_sq(3nm)={tsq_r[0]:.2f}h > (6nm)={tsq_r[1]:.2f}h > (12nm)={tsq_r[2]:.2f}h")

    # Lipus et al. (2022) Table 7 initial-condition sensitivity check (EXPLICITLY NOT a validation test!)
    print("  Lipus et al. (2022) Table 7 sensitivity audit (0.32 -> 0.31 um, 55 nm CMC; NOT a validation test):")
    V_lip_fixed = 3.0 * A0_SHORT * 200.0e-9
    mod_lip_30 = UnifiedWringingModel("steel", "steel", "heavy_oil_grease", h_rms=8e-9, eta_override=1.0, L_block=25e-3)
    s_l200, u1_200 = mod_lip_30.run(200.0e-9, V_lip_fixed, t_end=16.0*3600.0, t0=3600.0)
    s_l300, u1_300 = mod_lip_30.run(300.0e-9, V_lip_fixed, t_end=16.0*3600.0, t0=3600.0)
    dL_200 = (s_l200.y[0, -1] - u1_200) * 1e9
    dL_300 = (s_l300.y[0, -1] - u1_300) * 1e9
    # Also check ISO 3650 9x35 mm cross-section (appropriate for 25 mm blocks) across eta in [0.5, 5.0] Pa*s
    A0_35 = W_ISO * LY_LONG
    V_lip_35 = 3.0 * A0_35 * 200.0e-9
    spread_35 = []
    for u_i_nm in [200.0, 300.0]:
        for eta_v in [0.5, 1.0, 5.0]:
            m_l35 = UnifiedWringingModel("steel", "steel", "heavy_oil_grease", W=W_ISO, Ly=LY_LONG,
                                         h_rms=8e-9, eta_override=eta_v, L_block=25e-3)
            sl_35, u1_35 = m_l35.run(u_i_nm * 1e-9, V_lip_35, t_end=16.0*3600.0, t0=3600.0)
            spread_35.append((sl_35.y[0, -1] - u1_35) * 1e9)
    print(f"    Fixed V (9x30, eta=1 Pa*s): u_init=200 nm -> dL={dL_200:+.2f} nm; u_init=300 nm -> dL={dL_300:+.2f} nm (ratio={dL_300/dL_200:.2f}x)")
    print(f"    ISO 9x35 mm (25 mm blocks), u_init in [200,300] nm, eta in [0.5,5] Pa*s: dL spans [{min(spread_35):+.2f}, {max(spread_35):+.2f}] nm")
    check(abs(dL_300 / dL_200) > 2.5 and (max(spread_35) - min(spread_35)) > 50.0,
          f"Lipus et al. non-validation confirmed: >3x sensitivity to unmeasured u_init ({dL_200:+.2f} vs {dL_300:+.2f} nm), total spread {max(spread_35)-min(spread_35):.1f} nm")

    # Compact 2D Regime Phase Map verification (G, S->G, G->S->G coexistence)
    m_map = UnifiedWringingModel("steel", "steel", "n_dodecane", h_rms=6e-9, eta_override=0.10, alpha_bev=1.5e-3, V_nv=0.15*A0_SHORT*14e-9)
    u_map_eq = brentq(lambda u: m_map.p_cont(u, t0) - m_map.p_ext - m_map.p_vdw(u) - 2.0*m_map.g_cos/u, 1e-9, 100e-9)
    found_codes = set()
    for xi, phi in [(0.0, 0.4), (1.0, 1.0), (0.0, 2.5)]:
        sol_m, ut0_m = m_map.run(max(u_map_eq + xi*m_map.u0, 1.5*m_map.h_rms), phi*A0_SHORT*u_map_eq, t_end=30.0*86400.0, t0=t0)
        dL_m = (sol_m.y[0, sol_m.t >= t0] - ut0_m) * 1e9
        seq, lv, cd = [], dL_m[0], 0
        for v in dL_m[1:]:
            if abs(v - lv) >= 0.08:
                d = 1 if v > lv else -1
                if d != cd:
                    seq.append("G" if d > 0 else "S"); cd = d
                lv = v
        found_codes.add("->".join(seq))
    check(found_codes == {"G", "S->G", "G->S->G"}, f"2D Regime Map coexistence verified: {sorted(found_codes)}")

    elapsed = time.perf_counter() - t_start
    print("\n" + "=" * 80)
    print(f"ALL {n_pass}/{n_total} CHECKS PASSED in {elapsed:.2f} s.")
    print("=" * 80)

if __name__ == "__main__":
    main()
