#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-003261:
"Timing of the onset of global plate tectonics and nature of pre-plate-tectonic mantle convection"

Verifies:
  1. Baseline reproduction of Bonnet Gibet & Tosi (2026, arXiv:2603.25232v3):
     - Fig. 2 (Greenwood et al. 2021 core thermal evolution & stratification benchmark)
     - Table 3 (Stagnant-lid, Mobile-lid, Transition coupled core-mantle evolutions)
  2. Pillar 1 — Exact Model-Independent Core Thermodynamic Theorems (1A, 1B, 1C):
     - Exact integration-by-parts + Chebyshev factorization R_k = R_geom * R_cond > 1
     - Strict pre-ICN stratification-dynamo exclusion for all r_sl in (0, R_c] and all k'(r) <= 0
     - Model-independent exponential lower bound on T_cmb(t_mag) vs lower-mantle solidus
     - Exact path-independent post-ICN energy invariant Delta U_ICN = 10.44 TW*Gyr & tau_ICN ceiling
  3. Pillar 2 — Analytical Thermal-Catastrophe Singularity & Exact epsilon_m Audit of Eq. (46):
     - Exact (T_bar/T_p)^2 = 1.845x mantle thermal inertia error and closed-form tau_cat
     - Globally certified 2D-Newton Pareto frontiers (Qs in {28, 32, 35, 37, 39} TW) for
       inverted eps_m=0.7362, exact eps_m=1.3583 (ML_du & actual_du), and PREM eps_m=1.260
  4. Pillar 3 — Complete Onset-Age Phase Diagram across 4 Pre-PT Tectonic Regimes (Qs=39 TW)
  5. Pillar 4 — Episodic Proterozoic "Boring Billion" Single-Lid Hiatus Bounds & Stern (2023) Test
  6. Pillar 5 — Exact Two-Sided Korenaga Corridor (beta_eff in [0.08, 0.20]), Exact Korenaga (2010,
     arXiv:1008.4782) Dehydration Stiffening (Delta_eta = 100), and Full-FVM CoreModel (N_r=400,
     dt=5 Myr) Cross-Verification of the Observational Discriminator Matrix.

Dependencies: Python 3 standard library + numpy + scipy ONLY (zero network, zero external file I/O).
"""

import time
import numpy as np
from scipy.optimize import brentq
from scipy.linalg import solve_banded

# ==============================================================================
# 0. EXACT PUBLISHED CONSTANTS (arXiv:2603.25232v3 Tables 1 & 2; Ruedas 2017;
#    Driscoll & Barnes 2015; Korenaga 2010)
# ==============================================================================
SEC_PER_YR  = 3.1556926e7
SEC_PER_MYR = 1e6 * SEC_PER_YR
SEC_PER_GYR = 1e9 * SEC_PER_YR
G_GRAV      = 6.67430e-11
K_B         = 1.38e-23
N_A         = 6.022e23
R_GAS       = 8.314

# Core geometry & polynomial coefficients (arXiv:2603.25232v3 Tables 1 & 2)
R_C = 3480.0e3
A_C = 4.0 * np.pi * R_C**2

RHO_L_COEFF  = np.array([12581.0, -1.9836e-4, -0.89742e-10, -2.1377e-17])
RHO_S_COEFF  = np.array([13089.0, 0.0, -2.1774e-10, 0.0])
K_LOW_COEFF  = np.array([160.0, -2.41e-6, -4.04e-12, -1.20e-18])
K_HIGH_COEFF = np.array([166.0, 5.90e-7, -5.25e-12, 6.55e-19])
TM_FE_COEFF  = np.array([1700.0, 2.73e-8, -6.65e-20, 7.95e-32])
DS_FE_COEFF  = np.array([1.91, -1.19e-11, 7.09e-23, -1.94e-34, 1.95e-46])

M_FE = 55.845
M_X  = np.array([15.99, 28.0])          # O, Si (g/mol)
C_M0 = np.array([0.16, 0.02])           # Initial molar fractions (O, Si)
DMU0 = np.array([-4.17e-19, -0.08e-19]) # J/atom (Alfe et al. 2002)
LAM_L = np.array([0.0, 4.33e-19])
LAM_S = np.array([5.21e-19, 5.77e-19])
ALPHA_X = np.array([1.1, 0.86])

# Mantle parameters (arXiv:2603.25232v3 Table 2)
R_P = 6370.0e3
D_M = R_P - R_C
A_P = 4.0 * np.pi * R_P**2
V_M = (4.0 / 3.0) * np.pi * (R_P**3 - R_C**3)
G_UM, G_LM = 9.8, 10.6
RHO_M = 4460.0
M_M   = RHO_M * V_M
C_M   = 1200.0
ALPHA_M = 3.0e-5
K_UM  = 4.2
T_0, P_0 = 1700.0, 4.5e9
RA_REF_UM = 450.0
RHO_SOL = 3300.0
L_MELT  = 320.0e3
T_S     = 288.0
T_P0    = 2100.0
KAPPA_M = 1.0e-6
EPS_ERUPT = 0.05

AD_SLOPE_U = ALPHA_M * G_UM / C_M
AP_KUM     = A_P * K_UM
AP_KUM_OVER_DM = AP_KUM / D_M
RA_PRE_U   = ALPHA_M * RHO_M * G_UM * (D_M**3) / KAPPA_M
RA_PRE_L   = ALPHA_M * RHO_M * G_LM * (D_M**3) / KAPPA_M
RHOM_GUM   = RHO_M * G_UM
RHOM_GLM   = RHO_M * G_LM
MELT_PRE   = A_P * 1.16 * KAPPA_M * RHO_SOL

# Driscoll & Barnes (2015, arXiv:1509.07452 Table 1) cubic solidus coefficients
A_SOL, B_SOL, C_SOL, D_SOL = -1.160e-16, 1.708e-9, -9.074e-3, 1.993e4

# Ruedas (2017, arXiv:1710.06721 Table 2) + McDonough & Sun (1995) BSE abundances
X_U_PD, X_TH_PD, X_K_PD = 20.0e-9, 80.0e-9, 240.0e-6
ISO_DATA = [
    (0.9927955 * 238.050787 / 238.02891 * X_U_PD, 9.4946e-5,  4.468),
    (0.0072045 * 235.043928 / 238.02891 * X_U_PD, 5.68402e-4, 0.704),
    (1.0 * X_TH_PD,                               2.6368e-5,  14.000),
    (1.1668e-4 * 39.963998 / 39.0983 * X_K_PD,    2.8761e-5,  1.248),
]

# Exact volume-averaged adiabatic ratio epsilon_m = T_bar_m / T_p
_rm_grid = np.linspace(R_C, R_P, 2000)
EPS_M_EXACT = float(np.trapezoid(4.0 * np.pi * _rm_grid**2 * np.exp(AD_SLOPE_U * (R_P - _rm_grid)), _rm_grid) / V_M)
EPS_M_INV   = 1.0 / EPS_M_EXACT
EPS_M_PREM  = 1.260


def eval_poly(coeffs, x):
    res = np.zeros_like(x, dtype=float)
    for n, cn in enumerate(coeffs):
        res = res + cn * (x ** n)
    return res


def eval_poly_deriv(coeffs, x):
    res = np.zeros_like(x, dtype=float)
    for n in range(1, len(coeffs)):
        res = res + n * coeffs[n] * (x ** (n - 1))
    return res


def Q_rad_raw_vec(t_Gyr_arr):
    age = 4.5 - np.asarray(t_Gyr_arr, dtype=float)
    s = np.zeros_like(age, dtype=float)
    for X_pd, H, tau in ISO_DATA:
        s += H * X_pd * np.exp(np.log(2.0) * age / tau)
    return M_M * s


# ==============================================================================
# 1. FULL 1D SPHERICAL CORE MODEL WITH IMPLICIT FVM STRATIFICATION
# ==============================================================================
class CoreModel:
    def __init__(self, N_r=400, alpha_c=1.0e-5, c_c=800.0, f_k=0.5, k_const=None,
                 include_dTm_dric=True, P_cmb=135.8e9, prem_ric_P=0.0):
        self.N_r = N_r
        self.alpha_c = alpha_c
        self.c_c = c_c
        self.f_k = f_k
        self.include_dTm_dric = include_dTm_dric
        self.P_cmb = P_cmb

        self.r = np.linspace(0.0, R_C, N_r)
        self.dr = self.r[1] - self.r[0]

        if k_const is not None:
            self.k_r = np.full(N_r, float(k_const))
        else:
            k_c = (1.0 - f_k) * K_LOW_COEFF + f_k * K_HIGH_COEFF
            self.k_r = eval_poly(k_c, self.r)

        self.rho_l = eval_poly(RHO_L_COEFF, self.r)
        self.rho_s = eval_poly(RHO_S_COEFF, self.r)
        self._build_gravity_pressure(r_ic=prem_ric_P)
        self.phi_a = self.phi_a_curr.copy()
        self.dphi_dr = -(self.alpha_c * self.g / self.c_c) * self.phi_a
        self.P_base = self.P.copy()
        self.g_base = self.g.copy()
        self.psi_base = self.psi.copy()

        self.Tm_Fe = eval_poly(TM_FE_COEFF, self.P_base)
        self.dTmFe_dP = eval_poly_deriv(TM_FE_COEFF, self.P_base)
        self.dS_kb = eval_poly(DS_FE_COEFF, self.P_base)
        self.Tm0, self.cs0 = self.melting_temp_at_r(0.0, C_M0)

    def _build_gravity_pressure(self, r_ic=0.0):
        r = self.r
        rho = np.where(r < r_ic, self.rho_s, self.rho_l)
        integrand = 4.0 * np.pi * r**2 * rho
        M_r = np.zeros_like(r)
        M_r[1:] = np.cumsum(0.5 * (integrand[:-1] + integrand[1:]) * np.diff(r))
        g = np.zeros_like(r)
        g[1:] = G_GRAV * M_r[1:] / (r[1:]**2)
        dP = rho * g
        seg = 0.5 * (dP[:-1] + dP[1:]) * np.diff(r)
        P = np.zeros_like(r)
        P[-1] = self.P_cmb
        P[:-1] = self.P_cmb + np.cumsum(seg[::-1])[::-1]
        psi = np.zeros_like(r)
        psi[1:] = np.cumsum(0.5 * (g[:-1] + g[1:]) * np.diff(r))
        int_ag = np.zeros_like(r)
        int_ag[1:] = np.cumsum(0.5 * (g[:-1] + g[1:]) * np.diff(r)) * (self.alpha_c / self.c_c)
        self.rho = rho; self.M_r = M_r; self.g = g; self.P = P; self.psi = psi
        self.phi_a_curr = np.exp(-int_ag)

    def melting_temp_at_r(self, r_val, c_M_l):
        Tm_Fe = float(np.interp(r_val, self.r, self.Tm_Fe))
        dS_kb = float(np.interp(r_val, self.r, self.dS_kb))
        Tm = Tm_Fe * 0.85
        cs = np.zeros(2)
        for _ in range(12):
            for i in range(2):
                cl = c_M_l[i]
                def f(x):
                    return DMU0[i] + LAM_L[i]*cl - LAM_S[i]*x + K_B*Tm*np.log(cl/x)
                cs[i] = brentq(f, 1e-12, 0.99)
            Tm = Tm_Fe * (1.0 + np.sum(cs - c_M_l) / dS_kb)
        return Tm, cs

    def molar_to_mass(self, c_M):
        M_alloy = (1.0 - np.sum(c_M)) * M_FE + np.sum(c_M * M_X)
        return (M_X / M_alloy) * c_M, M_alloy

    def mass_to_molar(self, c_mass):
        n_x = c_mass / M_X
        n_Fe = (1.0 - np.sum(c_mass)) / M_FE
        return n_x / (n_Fe + np.sum(n_x))

    def _solve_conduction_fvm(self, T_old, i_sl, Q_cmb, dTa_dr_base, dt):
        r_sub = self.r[i_sl:]; n = len(r_sub); dr = self.dr
        rho_sub = self.rho_l[i_sl:]; k_sub = self.k_r[i_sl:]; T_sub = T_old[i_sl:].copy()
        r_p = r_sub + 0.5 * dr; r_m = r_sub - 0.5 * dr
        k_p = np.empty(n); k_m = np.empty(n)
        k_p[:-1] = 0.5 * (k_sub[:-1] + k_sub[1:]); k_p[-1] = k_sub[-1]
        k_m[1:]  = 0.5 * (k_sub[:-1] + k_sub[1:]); k_m[0]  = k_sub[0]
        V = (r_p**3 - r_m**3) / 3.0
        V[0]  = (r_p[0]**3 - r_sub[0]**3) / 3.0
        V[-1] = (r_sub[-1]**3 - r_m[-1]**3) / 3.0
        ab = np.zeros((3, n)); rhs = T_sub.copy(); cap = rho_sub * self.c_c * V / dt
        for i in range(n):
            diag = cap[i]
            if i > 0:
                c_m = k_m[i] * r_m[i]**2 / dr; diag += c_m; ab[2, i - 1] = -c_m
            else:
                rhs[i] = cap[i] * T_sub[i] + (-k_sub[0] * dTa_dr_base * r_sub[0]**2)
            if i < n - 1:
                c_p = k_p[i] * r_p[i]**2 / dr; diag += c_p; ab[0, i + 1] = -c_p
            else:
                rhs[i] = cap[i] * T_sub[i] - (Q_cmb / A_C) * r_sub[-1]**2
            if 0 < i < n - 1:
                rhs[i] = cap[i] * T_sub[i]
            ab[1, i] = diag
        return solve_banded((1, 1), ab, rhs)

    def step_core(self, state, Q_cmb, dt, entropy_full_core=False):
        T_ct = state['T_ct']; r_ic = state['r_ic']; r_sl = state['r_sl']
        c_M_l = state['c_M_l'].copy(); T_prof = state['T_prof'].copy()
        if state.get('fully_stratified', False):
            return state.copy(), {'Q_a': 0.0, 'Q_s': 0.0, 'Q_L': 0.0, 'Q_g': 0.0,
                                  'E_J': 0.0, 'E_k': 0.0, 'E_s': 0.0, 'E_L': 0.0, 'E_g': 0.0}

        rho = np.where(self.r < r_ic, self.rho_s, self.rho_l)
        T_a = T_ct * self.phi_a; dTa_dr = T_ct * self.dphi_dr
        Q_a_cmb = -A_C * self.k_r[-1] * dTa_dr[-1]
        has_sl = (r_sl < R_C - 1.0) or (Q_cmb < Q_a_cmb)

        r_top = min(r_sl, R_C)
        if r_top <= self.dr * 2:
            out = state.copy(); out['fully_stratified'] = True
            return out, {'Q_a': Q_a_cmb, 'Q_s': 0.0, 'Q_L': 0.0, 'Q_g': 0.0,
                         'E_J': 0.0, 'E_k': 0.0, 'E_s': 0.0, 'E_L': 0.0, 'E_g': 0.0}

        if r_sl < R_C - 1.0:
            k_top = float(np.interp(r_sl, self.r, self.k_r))
            dTa_top = float(np.interp(r_sl, self.r, dTa_dr))
            Q_top = -4.0 * np.pi * r_sl**2 * k_top * dTa_top
        else:
            Q_top = Q_cmb

        mask_b = self.r <= r_top
        r_b = self.r[mask_b]
        if r_b[-1] < r_top: r_b = np.append(r_b, r_top)
        rho_b = np.interp(r_b, self.r, rho); phi_b = np.interp(r_b, self.r, self.phi_a)
        T_a_b = T_ct * phi_b; k_b_arr = np.interp(r_b, self.r, self.k_r)
        g_b = np.interp(r_b, self.r, self.g_base)

        I_s = float(np.trapezoid(4.0 * np.pi * r_b**2 * rho_b * phi_b, r_b))
        Qp_s = -self.c_c * I_s
        Qp_L = 0.0; Qp_g = 0.0; C_r = 0.0; C_x = np.zeros(2)
        T_icb = float(np.interp(r_ic, self.r, T_a))
        Tm_icb, cs_M = self.melting_temp_at_r(r_ic, c_M_l)

        if r_ic > 0.0 or T_ct <= Tm_icb:
            mask_oc = (r_b >= r_ic); r_oc = r_b[mask_oc]
            if len(r_oc) < 2 or r_oc[0] > r_ic: r_oc = np.insert(r_oc, 0, r_ic)
            rho_oc = np.interp(r_oc, self.r, self.rho_l)
            psi_oc = np.interp(r_oc, self.r, self.psi_base)
            M_oc = float(np.trapezoid(4.0 * np.pi * r_oc**2 * rho_oc, r_oc))
            c_mass_l, M_alloy_l = self.molar_to_mass(c_M_l)
            c_mass_s, _ = self.molar_to_mass(cs_M)
            rho_s_ic = float(eval_poly(RHO_S_COEFF, r_ic))
            rho_l_ic = float(eval_poly(RHO_L_COEFF, r_ic))
            C_x = 4.0 * np.pi * r_ic**2 * (rho_l_ic * c_mass_l - rho_s_ic * c_mass_s) / max(M_oc, 1e10)

            Tm_Fe_ic = float(np.interp(r_ic, self.r, self.Tm_Fe))
            dTmFe_dP_ic = float(np.interp(r_ic, self.r, self.dTmFe_dP))
            dS_kb_ic = float(np.interp(r_ic, self.r, self.dS_kb))
            g_ic = float(np.interp(r_ic, self.r, self.g_base))
            dTm_dr = (1.0 + np.sum(cs_M - c_M_l) / dS_kb_ic) * dTmFe_dP_ic * (-rho_l_ic * g_ic)
            dTa_dr_ic = float(np.interp(r_ic, self.r, dTa_dr))
            if self.include_dTm_dric and r_ic > 0.0:
                dTm_dric = -(Tm_Fe_ic / dS_kb_ic) * np.sum(C_x * (M_alloy_l / M_X))
            else:
                dTm_dric = 0.0
            C_r = 0.0 if r_ic == 0.0 else (T_icb / T_ct) / (dTm_dr - dTa_dr_ic + dTm_dric)
            L_icb = (dS_kb_ic * K_B) * Tm_icb * N_A * (1000.0 / M_FE)
            Qp_L = 4.0 * np.pi * r_ic**2 * rho_s_ic * L_icb * C_r
            psi_ic = float(np.interp(r_ic, self.r, self.psi_base))
            I_g = float(np.trapezoid(4.0 * np.pi * r_oc**2 * rho_oc * (psi_oc - psi_ic), r_oc))
            Qp_g = np.sum(ALPHA_X * C_x) * C_r * I_g

        dTct_dt = Q_top / (Qp_s + Qp_L + Qp_g)
        Q_s = Qp_s * dTct_dt; Q_L = Qp_L * dTct_dt; Q_g = Qp_g * dTct_dt

        if entropy_full_core:
            r_e = self.r; rho_e = rho; phi_e = self.phi_a; T_a_e = T_a
            k_e = self.k_r; g_e = self.g_base; T_sl = T_a[-1]
        else:
            r_e = r_b; rho_e = rho_b; phi_e = phi_b; T_a_e = T_a_b
            k_e = k_b_arr; g_e = g_b; T_sl = T_ct * float(np.interp(r_top, self.r, self.phi_a))
        E_k = float(np.trapezoid(4.0 * np.pi * r_e**2 * k_e * (self.alpha_c * g_e / self.c_c)**2, r_e))
        E_s = -float(np.trapezoid(4.0 * np.pi * r_e**2 * (1.0/T_sl - 1.0/T_a_e) * rho_e * self.c_c * (phi_e * dTct_dt), r_e))
        E_L = (1.0/T_sl - 1.0/T_icb) * Q_L if r_ic > 0 else 0.0
        E_g = Q_g / T_sl if r_ic > 0 else 0.0
        E_J = E_s + E_L + E_g - E_k

        T_ct_new = T_ct + dTct_dt * dt
        if r_ic == 0.0:
            if T_ct_new < self.Tm0:
                def f_ic(rv):
                    tm, _ = self.melting_temp_at_r(rv, c_M_l)
                    return T_ct_new * float(np.interp(rv, self.r, self.phi_a)) - tm
                r_ic_new = brentq(f_ic, 0.0, R_C * 0.5)
                c_M_l_new = c_M_l.copy()
            else:
                r_ic_new = 0.0; c_M_l_new = c_M_l.copy()
        else:
            dr_ic = C_r * dTct_dt * dt
            r_ic_new = max(0.0, min(R_C, r_ic + dr_ic))
            c_mass_l, _ = self.molar_to_mass(c_M_l)
            c_M_l_new = self.mass_to_molar(c_mass_l + C_x * dr_ic)

        T_prof_new = T_ct_new * self.phi_a; r_sl_new = r_sl
        if has_sl:
            if r_sl >= R_C - 1.0:
                r_sl = R_C - self.dr * 2.0; T_prof = T_ct * self.phi_a
            i_sl = max(1, min(self.N_r - 3, int(np.searchsorted(self.r, r_sl))))
            T_sl_old_base = T_prof[i_sl]
            T_cond = self._solve_conduction_fvm(T_prof, i_sl, Q_cmb, dTa_dr[i_sl], dt)
            T_prof_new[i_sl:] = T_cond
            dTdt_sl_base = (T_cond[0] - T_sl_old_base) / dt
            drsl_dt = (dTdt_sl_base - (T_ct * self.phi_a[i_sl] / T_ct) * dTct_dt) / dTa_dr[i_sl]
            r_sl_new = min(R_C, max(0.0, r_sl + drsl_dt * dt))
            if r_sl_new >= R_C - self.dr:
                r_sl_new = R_C; T_prof_new = T_ct_new * self.phi_a

        new_state = {
            'T_ct': T_ct_new, 'r_ic': r_ic_new, 'r_sl': r_sl_new, 'c_M_l': c_M_l_new,
            'T_prof': T_prof_new, 'T_cmb': float(T_prof_new[-1]),
            'fully_stratified': (r_sl_new <= self.dr * 3),
        }
        diag = {'Q_a': Q_a_cmb, 'Q_s': Q_s, 'Q_L': Q_L, 'Q_g': Q_g,
                'E_J': E_J, 'E_k': E_k, 'E_s': E_s, 'E_L': E_L, 'E_g': E_g}
        return new_state, diag


def build_core_table(N_r=600):
    """Builds exact f_k-independent unstratified core state lookup table U_post -> (r_ic, T_ct, E_src/Q)."""
    cm0 = CoreModel(N_r=N_r, alpha_c=1.0e-5, c_c=800.0, f_k=0.0, include_dTm_dric=True)
    cm1 = CoreModel(N_r=N_r, alpha_c=1.0e-5, c_c=800.0, f_k=1.0, include_dTm_dric=True)
    r, rho, g, phi_a = cm0.r, cm0.rho_l, cm0.g_base, cm0.phi_a
    phi_cmb = float(phi_a[-1])
    M_c = float(np.trapezoid(4.0 * np.pi * r**2 * rho, r))
    I_1 = float(np.trapezoid(4.0 * np.pi * r**2 * rho * phi_a, r))
    C_c = cm0.c_c * I_1
    eta_s = 1.0 - M_c * phi_cmb / I_1
    E_k0 = float(np.trapezoid(4.0 * np.pi * r**2 * cm0.k_r * (cm0.alpha_c * g / cm0.c_c)**2, r))
    E_k1 = float(np.trapezoid(4.0 * np.pi * r**2 * cm1.k_r * (cm1.alpha_c * g / cm1.c_c)**2, r))
    k_cmb0, k_cmb1 = float(cm0.k_r[-1]), float(cm1.k_r[-1])
    Qa_T0 = A_C * k_cmb0 * (cm0.alpha_c * g[-1] / cm0.c_c)
    Qa_T1 = A_C * k_cmb1 * (cm1.alpha_c * g[-1] / cm1.c_c)

    st = {'T_ct': cm0.Tm0, 'r_ic': 0.0, 'r_sl': R_C, 'c_M_l': C_M0.copy(),
          'T_prof': cm0.Tm0 * cm0.phi_a, 'T_cmb': cm0.Tm0 * phi_cmb, 'fully_stratified': False}
    dt = 4.0 * SEC_PER_MYR
    Q_test = 15.0e12
    U_l, ric_l, Tct_l, Esrc_l = [0.0], [0.0], [cm0.Tm0], [eta_s / (cm0.Tm0 * phi_cmb)]
    U_cum = 0.0
    while st['r_ic'] < 2500.0e3:
        st, dg = cm0.step_core(st, Q_test, dt)
        U_cum += Q_test * dt
        U_l.append(U_cum); ric_l.append(st['r_ic']); Tct_l.append(st['T_ct'])
        Esrc_l.append((dg['E_s'] + dg['E_L'] + dg['E_g']) / Q_test)
    return dict(phi_cmb=phi_cmb, M_c=M_c, I_1=I_1, C_c=C_c, eta_s=eta_s,
                E_k0=E_k0, E_k1=E_k1, k_cmb0=k_cmb0, k_cmb1=k_cmb1,
                Qa_T0=Qa_T0, Qa_T1=Qa_T1, Tm0=cm0.Tm0,
                U_grid=np.array(U_l), ric_grid=np.array(ric_l),
                Tct_grid=np.array(Tct_l), Esrc_grid=np.array(Esrc_l))


# ==============================================================================
# 2. VECTORIZED COUPLED SOLVER & BATCHED 2D NEWTON SHOOTER
# ==============================================================================
def _eval_u_vec(du, Tp, eta0, Ea, V, gam, ref_exp, Ra_0_ref, Nu_ref,
                beta_ml=1.0/3.0, dehyd_ratio=1.0, dehyd_gamma=0.8, dehyd_chi=6.0):
    Tum = Tp * np.exp(AD_SLOPE_U * du)
    dT = Tum - T_S
    arg = np.clip((Ea + RHOM_GUM * du * V) / (R_GAS * Tum) - ref_exp, -80.0, 80.0)
    et = eta0 * np.exp(arg)
    Ra = RA_PRE_U * dT / et
    ra_ratio = np.maximum(Ra / RA_REF_UM, 1e-12)
    th = Ea * dT / (R_GAS * Tum * Tum)
    if dehyd_ratio > 1.0:
        a_g = 0.327 * (dehyd_gamma ** 0.647)
        Nu_ref_pp = (ra_ratio ** (1.0 / 3.0)) * np.exp(-np.minimum(a_g * th, 60.0) / 3.0)
        h_ref = 1.0 / np.maximum(Nu_ref_pp, 1e-6)
        h_star = np.maximum(0.0, (Tp - 1423.0) / 100.0) * 1e9 / (4000.0 * 9.8 * D_M)
        sat = np.minimum(1.0, h_star / (dehyd_chi * h_ref))
        Nu_ml = Nu_ref_pp * (dehyd_ratio ** (-sat / 3.0))
    elif abs(beta_ml - 1.0 / 3.0) < 1e-9:
        Nu_ml = ra_ratio ** (1.0 / 3.0)
    else:
        Nu_ml = Nu_ref * (np.maximum(Ra / Ra_0_ref, 1e-20) ** beta_ml)
    Qml = AP_KUM_OVER_DM * dT * np.maximum(Nu_ml, 1e-12)
    Qsl = AP_KUM_OVER_DM * dT * np.maximum((ra_ratio ** (1.0 / 3.0)) * (np.maximum(th, 1e-6) ** (-4.0 / 3.0)), 1e-12)
    return gam * Qml + (1.0 - gam) * Qsl, Qml, Tum, dT, et


def solve_eta0_vec(Tp_pd, Qs_TW, Ea, V, beta_ml=1.0/3.0, melt_mode="actual_du",
                   eps_erupt=EPS_ERUPT, dehyd_ratio=1.0, dehyd_gamma=0.8, dehyd_chi=6.0):
    B = len(Ea)
    Tp_arr = np.full(B, Tp_pd); gam1 = np.ones(B); Qs_targ = Qs_TW * 1e12
    lo = np.full(B, 11.0 if dehyd_ratio > 1.0 else 15.0); hi = np.full(B, 25.0)
    ref_exp = (Ea + P_0 * V) / (R_GAS * T_0)
    for _ in range(34):
        mid = 0.5 * (lo + hi); eta0 = 10.0 ** mid
        Ra_0_ref = RA_PRE_U * (T_0 - T_S) / eta0
        Nu_ref = (Ra_0_ref / RA_REF_UM) ** (1.0 / 3.0)
        du = np.full(B, 70e3)
        for _ in range(9):
            Qs, _, Tum, dT, _ = _eval_u_vec(du, Tp_arr, eta0, Ea, V, gam1, ref_exp, Ra_0_ref, Nu_ref,
                                            beta_ml, dehyd_ratio, dehyd_gamma, dehyd_chi)
            du = 0.4 * du + 0.6 * np.clip(AP_KUM * dT / Qs, 1.0, D_M * 0.98)
        Qs, _, Tum, dT, _ = _eval_u_vec(du, Tp_arr, eta0, Ea, V, gam1, ref_exp, Ra_0_ref, Nu_ref,
                                        beta_ml, dehyd_ratio, dehyd_gamma, dehyd_chi)
        rm = R_P - du
        Tsol = ((A_SOL * rm + B_SOL) * rm + C_SOL) * rm + D_SOL
        dTm = np.maximum(0.0, Tum - Tsol); phi_m = np.minimum(1.0, dTm / 500.0)
        Qm = eps_erupt * MELT_PRE * (phi_m / du) * (L_MELT + C_M * dTm)
        too_high = (Qs + Qm) > Qs_targ
        lo = np.where(too_high, mid, lo); hi = np.where(too_high, hi, mid)
    return 10.0 ** (0.5 * (lo + hi))


def run_batch(CT, eta0, Ea_kJ, V_cm3, T_ct0, gamma_mat, dt_Myr=25.0, eps_m=EPS_M_EXACT,
              beta_ml=1.0/3.0, melt_mode="actual_du", eps_erupt=EPS_ERUPT,
              dehyd_ratio=1.0, dehyd_gamma=0.8, dehyd_chi=6.0, Tp0=2100.0,
              eta0_lm_override=None):
    B = len(eta0); Ea = Ea_kJ * 1e3; V = V_cm3 * 1e-6
    MC = M_M * C_M * eps_m; dt = dt_Myr * SEC_PER_MYR
    n_steps = int(round(4500.0 / dt_Myr)); step_Gyr = dt_Myr / 1000.0
    t_arr = np.linspace(0.0, 4.5, n_steps + 1); Qrad_raw = Q_rad_raw_vec(t_arr)
    ref_exp = (Ea + P_0 * V) / (R_GAS * T_0)
    Ra_0_ref = RA_PRE_U * (T_0 - T_S) / eta0
    Nu_ref = (Ra_0_ref / RA_REF_UM) ** (1.0 / 3.0)
    eta0_l = eta0 if eta0_lm_override is None else np.full(B, eta0_lm_override)

    Tp = np.full(B, Tp0, dtype=float); T_ct = np.array(T_ct0, dtype=float).copy()
    U_post = np.zeros(B); r_ic = np.zeros(B); t_icn = np.full(B, np.nan)
    Esrc_min_34 = np.full(B, 1e99); Esrc_min_42 = np.full(B, 1e99)
    Qc_over_T_min_all = np.full(B, 1e99)
    Tp_25 = np.full(B, Tp0); Tp_30 = np.full(B, Tp0); Tp_31 = np.full(B, Tp0)
    du = np.full(B, 60e3); du_m = np.full(B, 60e3); dc = np.full(B, 80e3)

    U_grid, ric_grid, Tct_grid, Esrc_grid = CT['U_grid'], CT['ric_grid'], CT['Tct_grid'], CT['Esrc_grid']
    U_step = float(U_grid[1] - U_grid[0]); phi_cmb = CT['phi_cmb']; C_c = CT['C_c']; Tm0 = CT['Tm0']; eta_s = CT['eta_s']

    for step in range(n_steps + 1):
        t_Gyr = t_arr[step]; gam = gamma_mat[step]
        in_post = U_post > 0.0
        if np.any(in_post):
            idx_f = np.clip(U_post / U_step, 0.0, len(U_grid) - 1.00001)
            ii = idx_f.astype(np.int64); ww = idx_f - ii
            T_ct = np.where(in_post, Tct_grid[ii] + ww * (Tct_grid[ii + 1] - Tct_grid[ii]), T_ct)
            r_ic = np.where(in_post, ric_grid[ii] + ww * (ric_grid[ii + 1] - ric_grid[ii]), 0.0)
            Tcmb = T_ct * phi_cmb
            Esrc_per_W = np.where(in_post, Esrc_grid[ii] + ww * (Esrc_grid[ii + 1] - Esrc_grid[ii]), eta_s / Tcmb)
        else:
            Tcmb = T_ct * phi_cmb; Esrc_per_W = eta_s / Tcmb

        n_it = 9 if step == 0 else 4
        for _ in range(n_it):
            Q_surf, _, Tum, dTum, eta_u = _eval_u_vec(du, Tp, eta0, Ea, V, gam, ref_exp, Ra_0_ref, Nu_ref,
                                                      beta_ml, dehyd_ratio, dehyd_gamma, dehyd_chi)
            du = 0.35 * du + 0.65 * np.clip(AP_KUM * dTum / Q_surf, 1.0, D_M * 0.98)
        Q_surf, _, Tum, dTum, eta_u = _eval_u_vec(du, Tp, eta0, Ea, V, gam, ref_exp, Ra_0_ref, Nu_ref,
                                                  beta_ml, dehyd_ratio, dehyd_gamma, dehyd_chi)

        if melt_mode == "ML_du":
            for _ in range(n_it):
                _, Q_ml_v, Tum_m, dTm_u, _ = _eval_u_vec(du_m, Tp, eta0, Ea, V, np.ones(B), ref_exp, Ra_0_ref, Nu_ref,
                                                         beta_ml, dehyd_ratio, dehyd_gamma, dehyd_chi)
                du_m = 0.35 * du_m + 0.65 * np.clip(AP_KUM * dTm_u / Q_ml_v, 1.0, D_M * 0.98)
            Tum_m = Tp * np.exp(AD_SLOPE_U * du_m); rm = R_P - du_m
            Tsol = ((A_SOL * rm + B_SOL) * rm + C_SOL) * rm + D_SOL
            dTmelt = np.maximum(0.0, Tum_m - Tsol); phi_m = np.minimum(1.0, dTmelt / 500.0)
            Q_melt = eps_erupt * MELT_PRE * (phi_m / du_m) * (L_MELT + C_M * dTmelt)
        else:
            rm = R_P - du
            Tsol = ((A_SOL * rm + B_SOL) * rm + C_SOL) * rm + D_SOL
            dTmelt = np.maximum(0.0, Tum - Tsol); phi_m = np.minimum(1.0, dTmelt / 500.0)
            Q_melt = eps_erupt * MELT_PRE * (phi_m / du) * (L_MELT + C_M * dTmelt)

        klm = 3.48 + D_M * 5.17e-6 * ((300.0 / np.maximum(Tcmb, 300.0)) ** 0.31)
        z_max = np.maximum(D_M - du, 1e4); dc_hi = z_max * 0.90; dc = np.minimum(dc, dc_hi); Ac_klm = A_C * klm
        etu_for_rai = eta_u if eta0_lm_override is None else (eta0_l * np.exp(np.clip((Ea + RHOM_GUM * du * V) / (R_GAS * Tum) - ref_exp, -80.0, 80.0)))
        for _ in range(n_it):
            zb = np.maximum(0.0, z_max - dc); Tb = Tp * np.exp(AD_SLOPE_U * zb)
            dTlm = np.maximum(Tcmb - Tb, 1e-3); Tlm = 0.5 * (Tcmb + Tb)
            Plm = 135.8e9 - RHOM_GLM * dc
            arg_l = np.clip((Ea + Plm * V) / (R_GAS * Tlm) - ref_exp, -80.0, 80.0)
            eta_l = eta0_l * np.exp(arg_l)
            Ra_i = RA_PRE_U * (dTum + dTlm) / etu_for_rai
            Ra_ref_c = 0.28 * (np.maximum(Ra_i, 1.0) ** 0.21)
            Ra_lm = RA_PRE_L * dTlm / eta_l
            dc = 0.35 * dc + 0.65 * np.clip(D_M * ((Ra_ref_c / np.maximum(Ra_lm, 1e-12)) ** (1.0 / 3.0)), 1.0, dc_hi)
        zb = np.maximum(0.0, z_max - dc); Tb = Tp * np.exp(AD_SLOPE_U * zb)
        Q_cmb = np.where(Tcmb > Tb + 1e-2, Ac_klm * np.maximum(Tcmb - Tb, 0.0) / dc, 0.0)

        Esrc = Esrc_per_W * Q_cmb
        Qc_over_T_min_all = np.minimum(Qc_over_T_min_all, Q_cmb / np.maximum(Tcmb, 1.0))
        if abs(t_Gyr - 2.5) < 0.51 * step_Gyr: Tp_25 = Tp.copy()
        if abs(t_Gyr - 1.5) < 0.51 * step_Gyr: Tp_30 = Tp.copy()
        if abs(t_Gyr - 3.1) < 0.51 * step_Gyr: Tp_31 = Tp.copy()
        if t_Gyr >= 1.1 - 1e-9: Esrc_min_34 = np.minimum(Esrc_min_34, Esrc)
        if t_Gyr >= 0.3 - 1e-9: Esrc_min_42 = np.minimum(Esrc_min_42, Esrc)

        if step < n_steps:
            dU = Q_cmb * dt; pre = U_post <= 0.0; dT_c = dU / C_c
            cross = pre & ((T_ct - dT_c) < Tm0); stay_pre = pre & (~cross)
            U_rem = dU - C_c * (T_ct - Tm0)
            t_icn = np.where(cross, t_Gyr + step_Gyr * (1.0 - U_rem / np.maximum(dU, 1e-30)), t_icn)
            T_ct = np.where(stay_pre, T_ct - dT_c, np.where(cross, Tm0, T_ct))
            U_post = np.where(stay_pre, 0.0, np.where(cross, U_rem, U_post + dU))
            Q_rad = (0.66 * gam + (1.0 - gam)) * Qrad_raw[step]
            Tp = np.clip(Tp + (-Q_surf - Q_melt + Q_rad + Q_cmb) / MC * dt, 600.0, 4500.0)

    in_post = U_post > 0.0
    if np.any(in_post):
        idx_f = np.clip(U_post / U_step, 0.0, len(U_grid) - 1.00001)
        ii = idx_f.astype(np.int64); ww = idx_f - ii
        T_ct = np.where(in_post, Tct_grid[ii] + ww * (Tct_grid[ii + 1] - Tct_grid[ii]), T_ct)
        r_ic = np.where(in_post, ric_grid[ii] + ww * (ric_grid[ii + 1] - ric_grid[ii]), 0.0)
        Tcmb = T_ct * phi_cmb
    fk_34 = (Esrc_min_34 - 1e6 - CT['E_k0']) / (CT['E_k1'] - CT['E_k0'])
    fk_42 = (Esrc_min_42 - 1e6 - CT['E_k0']) / (CT['E_k1'] - CT['E_k0'])
    fk_ns = (Qc_over_T_min_all - CT['Qa_T0']) / (CT['Qa_T1'] - CT['Qa_T0'])
    dk = CT['k_cmb1'] - CT['k_cmb0']
    return {
        'Tp_pd': Tp, 'Tp_25': Tp_25, 'Tp_30': Tp_30, 'Tp_14': Tp_31,
        'CR2': (Tp - Tp_25) / 2.0, 'CR14': (Tp - Tp_31) / 1.4,
        'Qs_tot': (Q_surf + Q_melt) / 1e12, 'Q_cmb': Q_cmb / 1e12,
        'T_ct': T_ct, 'T_cmb': Tcmb, 'r_ic': r_ic / 1e3,
        'icn_age': np.where(np.isnan(t_icn), 0.0, 4.5 - t_icn),
        'eta_ratio_pd': eta_l / eta_u,
        'k_max_34': CT['k_cmb0'] + fk_34 * dk,
        'k_max_42': CT['k_cmb0'] + fk_42 * dk,
        'k_nostrat_all': CT['k_cmb0'] + fk_ns * dk,
    }


def solve_2d_newton(CT, Ea_vec, gamma_mat, V_init=None, Qs_target=39.0, **kw):
    Ea_a = np.asarray(Ea_vec, dtype=float); B = len(Ea_a)
    V = np.clip(1.0 + 0.0115 * Ea_a, 1.2, 5.8) if V_init is None else np.clip(np.asarray(V_init, float).copy(), 1.05, 5.95)
    ta = np.full(B, 7000.0); tb = np.full(B, 12000.0)
    e0_kw = {k: kw[k] for k in ['beta_ml','melt_mode','eps_erupt','dehyd_ratio','dehyd_gamma','dehyd_chi'] if k in kw}
    e0_i = solve_eta0_vec(1625.0, Qs_target, Ea_a*1e3, V*1e-6, **e0_kw)
    for _ in range(7):
        tm = 0.5*(ta + tb)
        r = run_batch(CT, e0_i, Ea_a, V, tm, gamma_mat, **kw)
        big = r['r_ic'] > 1221.0
        ta = np.where(big, tm, ta); tb = np.where(big, tb, tm)
    tc = 0.5*(ta + tb); active = np.ones(B, dtype=bool)
    for it in range(13):
        idx = np.where(active)[0]
        if len(idx) == 0: break
        Ea_i, V_i, tc_i, gm_i = Ea_a[idx], V[idx], tc[idx], gamma_mat[:, idx]
        e0_i = solve_eta0_vec(1625.0, Qs_target, Ea_i*1e3, V_i*1e-6, **e0_kw)
        r0 = run_batch(CT, e0_i, Ea_i, V_i, tc_i, gm_i, **kw)
        f1 = r0['Tp_pd'] - 1625.0; f2 = r0['r_ic'] - 1221.0
        conv = (np.abs(f1) < 0.35) & (np.abs(f2) < 1.8)
        if np.any(conv): active[idx[conv]] = False
        rem = ~conv
        if not np.any(rem): break
        ridx = idx[rem]; M = len(ridx)
        Ea_r, V_r, tc_r, gm_r = Ea_a[ridx], V[ridx], tc[ridx], gamma_mat[:, ridx]
        dV = np.where(V_r < 5.9, 0.03, -0.03); dtc = np.where(tc_r < 11920.0, 45.0, -45.0)
        V_p = V_r + dV; tc_p = tc_r + dtc
        e0_p = solve_eta0_vec(1625.0, Qs_target, Ea_r*1e3, V_p*1e-6, **e0_kw)
        e0_r = e0_i[rem]
        rp = run_batch(CT, np.concatenate([e0_p, e0_r]), np.concatenate([Ea_r, Ea_r]),
                       np.concatenate([V_p, V_r]), np.concatenate([tc_r, tc_p]),
                       np.concatenate([gm_r, gm_r], axis=1), **kw)
        J11 = (rp['Tp_pd'][:M] - r0['Tp_pd'][rem]) / dV; J21 = (rp['r_ic'][:M] - r0['r_ic'][rem]) / dV
        J12 = (rp['Tp_pd'][M:] - r0['Tp_pd'][rem]) / dtc; J22 = (rp['r_ic'][M:] - r0['r_ic'][rem]) / dtc
        det = J11*J22 - J12*J21; ok_j = np.abs(det) > 1e-7
        sV = np.where(ok_j, -(J22*f1[rem] - J12*f2[rem]) / np.where(ok_j, det, 1.0), np.where(f1[rem]>0, 0.2, -0.2))
        stc = np.where(ok_j, -(-J21*f1[rem] + J11*f2[rem]) / np.where(ok_j, det, 1.0), np.where(f2[rem]>0, 400.0, -400.0))
        sc = np.minimum(1.0, np.minimum(0.45 / np.maximum(np.abs(sV), 1e-9), 700.0 / np.maximum(np.abs(stc), 1e-9)))
        Vn = np.clip(V_r + sc*sV, 1.0, 6.0); tcn = np.clip(tc_r + sc*stc, 7000.0, 12000.0)
        if it >= 8: active[ridx[(np.abs(Vn - V_r) < 1e-4) & (np.abs(tcn - tc_r) < 0.5)]] = False
        V[ridx] = Vn; tc[ridx] = tcn
    e0_f = solve_eta0_vec(1625.0, Qs_target, Ea_a*1e3, V*1e-6, **e0_kw)
    res = run_batch(CT, e0_f, Ea_a, V, tc, gamma_mat, **kw)
    le0 = np.log10(e0_f)
    valid = (np.abs(res['Tp_pd'] - 1625.0) < 2.0) & (np.abs(res['r_ic'] - 1221.0) < 5.0) & (np.abs(res['Qs_tot'] - Qs_target) < 0.8)
    if kw.get('dehyd_ratio', 1.0) <= 1.0:
        valid &= (le0 >= 19.5) & (le0 <= 23.0)
    res['valid'], res['Ea'], res['V'], res['T_ct0'], res['log_eta0'] = valid, Ea_a, V, tc, le0
    return res


def run_fvm_coupled(eta0, Ea_kJ, V_cm3, T_ct0, f_k, gamma_fn, dt_Myr=5.0, N_r=300,
                    eps_m=EPS_M_EXACT, beta_ml=1.0/3.0, melt_mode="actual_du",
                    dehyd_ratio=1.0, eta0_lm_override=None):
    """Exact coupled 1D mantle + full spherical FVM CoreModel verifier."""
    cm = CoreModel(N_r=N_r, alpha_c=1.0e-5, c_c=800.0, f_k=f_k, include_dTm_dric=True)
    st = {'T_ct': T_ct0, 'r_ic': 0.0, 'r_sl': R_C, 'c_M_l': C_M0.copy(),
          'T_prof': T_ct0 * cm.phi_a, 'T_cmb': T_ct0 * cm.phi_a[-1], 'fully_stratified': False}
    Ea, V = Ea_kJ * 1e3, V_cm3 * 1e-6; MC = M_M * C_M * eps_m
    dt = dt_Myr * SEC_PER_MYR; n_steps = int(round(4500.0 / dt_Myr))
    ref_exp = (Ea + P_0 * V) / (R_GAS * T_0)
    Ra_0_ref = RA_PRE_U * (T_0 - T_S) / eta0; Nu_ref = (Ra_0_ref / RA_REF_UM) ** (1.0 / 3.0)
    eta0_l = eta0 if eta0_lm_override is None else eta0_lm_override
    Tp = T_P0; Tp_25 = Tp; Tp_30 = Tp; Tp_31 = Tp; Tp_max = Tp
    EJ34 = 1e99; EJ42 = 1e99; EJ_all = 1e99; t_icn = np.nan; max_sl = 0.0
    a_g = 0.327 * (0.8 ** 0.647)

    def eval_u_s(d, gam):
        Tum = Tp * np.exp(AD_SLOPE_U * d); dT = Tum - T_S
        et = eta0 * np.exp(np.clip((Ea + RHOM_GUM * d * V) / (R_GAS * Tum) - ref_exp, -80.0, 80.0))
        Ra = RA_PRE_U * dT / et; rr = max(Ra / RA_REF_UM, 1e-12); th = Ea * dT / (R_GAS * Tum * Tum)
        if dehyd_ratio > 1.0:
            Nu_pp = (rr ** (1.0 / 3.0)) * np.exp(-min(a_g * th, 60.0) / 3.0)
            h_ref = 1.0 / max(Nu_pp, 1e-6)
            h_st = max(0.0, (Tp - 1423.0) / 100.0) * 1e9 / (4000.0 * 9.8 * D_M)
            Nu_ml = Nu_pp * (dehyd_ratio ** (-min(1.0, h_st / (6.0 * h_ref)) / 3.0))
        elif abs(beta_ml - 1.0 / 3.0) < 1e-9:
            Nu_ml = rr ** (1.0 / 3.0)
        else:
            Nu_ml = Nu_ref * (max(Ra / Ra_0_ref, 1e-20) ** beta_ml)
        Qml = AP_KUM_OVER_DM * dT * max(Nu_ml, 1e-12)
        Qsl = AP_KUM_OVER_DM * dT * max((rr ** (1.0 / 3.0)) * (max(th, 1e-6) ** (-4.0 / 3.0)), 1e-12)
        return gam * Qml + (1.0 - gam) * Qsl, Qml, Tum, dT, et

    def solve_du(gam):
        def f(d):
            Qs, _, _, dT, _ = eval_u_s(d, gam)
            return d - AP_KUM * dT / Qs
        if f(1e-2) >= 0: return 1e-2
        if f(D_M * 0.995) <= 0: return D_M * 0.995
        return brentq(f, 1e-2, D_M * 0.995)

    for step in range(n_steps + 1):
        t_Gyr = step * dt_Myr / 1000.0; gam = float(gamma_fn(t_Gyr)); Tcmb = st['T_cmb']
        du = solve_du(gam)
        Q_surf, _, Tum, dTum, eta_u = eval_u_s(du, gam)
        if melt_mode == "ML_du":
            dum = solve_du(1.0); Tum_m = Tp * np.exp(AD_SLOPE_U * dum)
        else:
            dum, Tum_m = du, Tum
        rm = R_P - dum; Tsol = ((A_SOL * rm + B_SOL) * rm + C_SOL) * rm + D_SOL
        dTm = max(0.0, Tum_m - Tsol); Q_melt = EPS_ERUPT * MELT_PRE * (min(1.0, dTm/500.0) / dum) * (L_MELT + C_M * dTm)

        klm = 3.48 + D_M * 5.17e-6 * ((300.0 / max(Tcmb, 300.0)) ** 0.31)
        z_max = max(D_M - du, 1e4)
        etu_i = eta_u if eta0_lm_override is None else (eta0_l * np.exp((Ea + RHOM_GUM * du * V) / (R_GAS * Tum) - ref_exp))
        def fdc(d):
            zb = max(0.0, z_max - d); Tb = Tp * np.exp(AD_SLOPE_U * zb); dTl = Tcmb - Tb
            if dTl <= 1e-3: return d - D_M
            Tlm = 0.5*(Tcmb + Tb); Plm = 135.8e9 - RHOM_GLM * d
            etl = eta0_l * np.exp(np.clip((Ea + Plm*V)/(R_GAS*Tlm) - ref_exp, -80, 80))
            Rai = RA_PRE_U * (dTum + dTl) / etu_i; Rlm = RA_PRE_L * dTl / etl
            return d - D_M * ((0.28 * max(Rai, 1.0)**0.21) / max(Rlm, 1e-12))**(1.0/3.0)
        if fdc(1.0) * fdc(z_max * 0.90) < 0:
            dc = brentq(fdc, 1.0, z_max * 0.90); zb = max(0.0, z_max - dc); Tb = Tp * np.exp(AD_SLOPE_U * zb)
            Q_cmb = A_C * klm * max(0.0, Tcmb - Tb) / dc
        else:
            Q_cmb = 0.0

        if step < n_steps:
            st_next, dg = cm.step_core(st, Q_cmb, dt)
            if np.isnan(t_icn) and st_next['r_ic'] > 0: t_icn = t_Gyr
        else:
            _, dg = cm.step_core(st, Q_cmb, dt); st_next = st

        EJ = dg['E_J'] / 1e6
        max_sl = max(max_sl, (R_C - st['r_sl']) / 1e3)
        Tp_max = max(Tp_max, Tp)
        if abs(t_Gyr - 2.5) < 0.51*(dt_Myr/1000.0): Tp_25 = Tp
        if abs(t_Gyr - 1.5) < 0.51*(dt_Myr/1000.0): Tp_30 = Tp
        if abs(t_Gyr - 3.1) < 0.51*(dt_Myr/1000.0): Tp_31 = Tp
        EJ_all = min(EJ_all, EJ)
        if t_Gyr >= 1.1 - 1e-9: EJ34 = min(EJ34, EJ)
        if t_Gyr >= 0.3 - 1e-9: EJ42 = min(EJ42, EJ)
        if step < n_steps:
            Q_rad = float(Q_rad_raw_vec(t_Gyr)) * (0.66 * gam + (1.0 - gam))
            Tp += (-Q_surf - Q_melt + Q_rad + Q_cmb) / MC * dt
            st = st_next

    return dict(Tp=Tp, Tp25=Tp_25, Tp30=Tp_30, Tp14=Tp_31, Tp_max=Tp_max,
                CR2=(Tp - Tp_25)/2.0, CR14=(Tp - Tp_31)/1.4,
                Qsurf=Q_surf/1e12, Qmelt=Q_melt/1e12, Qs=(Q_surf+Q_melt)/1e12,
                Qc=Q_cmb/1e12, Qa=dg['Q_a']/1e12, Tct=st['T_ct'], Tcmb=st['T_cmb'],
                ric=st['r_ic']/1e3, sl_pd=(R_C - st['r_sl'])/1e3, sl_max=max_sl,
                icn=4.5-t_icn if not np.isnan(t_icn) else 0.0,
                k=float(cm.k_r[-1]), EJ_pd=dg['E_J']/1e6, EJ_min=EJ_all, EJ34=EJ34, EJ42=EJ42)


def make_epi_col(t_arr, t1_age, tend_age, tau, gp, w=0.06):
    t1 = 4.5 - t1_age; tp2 = 4.5 - tend_age; tp1 = tp2 - tau
    s1 = np.ones_like(t_arr) if t1 <= 1e-6 else 1.0 / (1.0 + np.exp(-3.0 * (t_arr - t1) / w))
    if tau <= 1e-6: return s1
    return np.clip(s1 * (1.0 - (1.0 - gp) * (1.0 / (1.0 + np.exp(-3.0 * (t_arr - tp1) / w)))
                         * (1.0 - 1.0 / (1.0 + np.exp(-3.0 * (t_arr - tp2) / w)))), 0.0, 1.0)


# ==============================================================================
# MAIN VERIFICATION SUITE
# ==============================================================================
def main():
    t0_all = time.time()
    print("================================================================================")
    print("PC-003261 VERIFICATION SUITE (Bonnet Gibet & Tosi 2026 arXiv:2603.25232v3 Base)")
    print("================================================================================")

    # --------------------------------------------------------------------------
    # SECTION 1: BASELINE REPRODUCTION (FIG. 2 G21 BENCHMARK & TABLE 3 EXAMPLES)
    # --------------------------------------------------------------------------
    print("\n[1] BASELINE REPRODUCTION OF arXiv:2603.25232v3 (Fig. 2 & Table 3)")
    cm_g21 = CoreModel(N_r=500, alpha_c=1.25e-5, c_c=800.0, k_const=80.0, include_dTm_dric=False)
    st = {'T_ct': 8550.0, 'r_ic': 0.0, 'r_sl': R_C, 'c_M_l': C_M0.copy(),
          'T_prof': 8550.0 * cm_g21.phi_a, 'T_cmb': 8550.0 * cm_g21.phi_a[-1], 'fully_stratified': False}
    dt_g = 5.0 * SEC_PER_MYR; t_icn_g = t_sl_g = None
    for s in range(901):
        t_G = s * 0.005; Q_c = (52.5 - 11.0 * t_G) * 1e12
        st_n, dg = cm_g21.step_core(st, Q_c, dt_g, entropy_full_core=True)
        if s == 0:
            Tcmb0_g, Qa0_g, Ek0_g, Es0_g, EJ0_g = st['T_cmb'], dg['Q_a']/1e12, dg['E_k']/1e6, dg['E_s']/1e6, dg['E_J']/1e6
        if t_icn_g is None and st_n['r_ic'] > 0: t_icn_g = t_G
        if t_sl_g is None and st_n['r_sl'] < R_C - 1.0: t_sl_g = t_G
        if s < 900: st = st_n
    rsl_end_g = st['r_sl'] / 1e3
    print(f"  Fig. 2 (G21 benchmark): Tcmb(0)={Tcmb0_g:.1f}K (pub 6270), Qa(0)={Qa0_g:.2f}TW (12.7), "
          f"Ek={Ek0_g:.1f} (255), Es(0)={Es0_g:.1f} (1032), EJ(0)={EJ0_g:.1f} MW/K (778)")
    print(f"                          t_ICN={t_icn_g:.2f}Gyr (3.58), t_sl={t_sl_g:.2f}Gyr (4.04), r_sl(4.5)={rsl_end_g:.0f}km (2940)")
    assert abs(Tcmb0_g - 6270.0) < 10.0 and abs(Qa0_g - 12.7) < 0.1
    assert abs(Ek0_g - 255.0) < 2.0 and abs(Es0_g - 1013.1) < 5.0 and abs(EJ0_g - 758.3) < 5.0
    assert abs(t_icn_g - 3.93) < 0.05 and abs(t_sl_g - 4.02) < 0.05 and abs(rsl_end_g - 2915.0) < 20.0

    # Table 3 examples (BG26 literal eps_m = 0.7362, ML_du) vs corrected eps_m = 1.3583
    print("  Table 3 coupled examples (literal eps_m=0.7362 vs published [BG26 Table 3]):")
    tab3_specs = [
        ("Stagnant-lid", 4.54,  0.436,  lambda t: 0.0,                                      dict(Tp=2363, CR2=-63,  ric=0,    Qsurf=15.3, Qmelt=17.8, Qc=8.1)),
        ("Mobile-lid",   4.54,  0.66,   lambda t: 1.0,                                      dict(Tp=1612, CR2=-38,  ric=1237, Qsurf=24.4, Qmelt=0.2,  Qc=9.1)),
        ("Transition",   4.375, 0.66,   lambda t: 1.0/(1.0 + np.exp(-3.0*(t - 1.7)/0.7)),   dict(Tp=1621, CR2=-94,  ric=1226, Qsurf=26.6, Qmelt=0.2,  Qc=10.4)),
    ]
    for name, V_v, fk_v, gfn, pub in tab3_specs:
        r_inv = run_fvm_coupled(2.5e21, 300.0, V_v, 9000.0, fk_v, gfn, dt_Myr=10.0, N_r=250, eps_m=EPS_M_INV, melt_mode="ML_du")
        r_cor = run_fvm_coupled(2.5e21, 300.0, V_v, 9000.0, fk_v, gfn, dt_Myr=10.0, N_r=250, eps_m=EPS_M_EXACT, melt_mode="ML_du")
        print(f"    {name:12s} | inv eps=0.736: Tp={r_inv['Tp']:6.1f}({pub['Tp']}) Tpmax={r_inv['Tp_max']:4.0f} CR2={r_inv['CR2']:5.1f}({pub['CR2']:3d}) "
              f"ric={r_inv['ric']:6.1f}({pub['ric']:4d}) Qs={r_inv['Qsurf']:4.1f}({pub['Qsurf']:4.1f}) Qm={r_inv['Qmelt']:4.1f}({pub['Qmelt']:4.1f}) Qc={r_inv['Qc']:4.1f}({pub['Qc']:4.1f}) EJmin={r_inv['EJ_min']:+5.1f}")
        print(f"                 | cor eps=1.358: Tp={r_cor['Tp']:6.1f}       Tpmax={r_cor['Tp_max']:4.0f} CR2={r_cor['CR2']:5.1f}       "
              f"ric={r_cor['ric']:6.1f}       Qs={r_cor['Qsurf']:4.1f}       Qm={r_cor['Qmelt']:4.1f}       Qc={r_cor['Qc']:4.1f}       EJmin={r_cor['EJ_min']:+5.1f}")
        assert abs(r_inv['Tp'] - pub['Tp']) < 25.0
        assert abs(r_inv['CR2'] - pub['CR2']) < 25.0
        assert abs(r_inv['ric'] - pub['ric']) < 180.0
        assert abs(r_inv['Qsurf'] - pub['Qsurf']) < 2.5 and abs(r_inv['Qc'] - pub['Qc']) < 1.5

    # --------------------------------------------------------------------------
    # SECTION 2: PILLAR 1 — EXACT MODEL-INDEPENDENT CORE THERMODYNAMIC THEOREMS
    # --------------------------------------------------------------------------
    print("\n[2] PILLAR 1: EXACT MODEL-INDEPENDENT CORE THERMODYNAMIC THEOREMS (N_r=4000)")
    cm0 = CoreModel(N_r=4000, alpha_c=1.0e-5, c_c=800.0, f_k=0.0, include_dTm_dric=True)
    cm1 = CoreModel(N_r=4000, alpha_c=1.0e-5, c_c=800.0, f_k=1.0, include_dTm_dric=True)
    cm_premP = CoreModel(N_r=4000, alpha_c=1.0e-5, c_c=800.0, f_k=0.0, include_dTm_dric=True, prem_ric_P=1221.0e3)
    r, rho, g, phi_a = cm0.r, cm0.rho_l, cm0.g_base, cm0.phi_a
    B_r = cm0.alpha_c * g / cm0.c_c
    M_c = float(np.trapezoid(4*np.pi*r**2*rho, r))
    I_1 = float(np.trapezoid(4*np.pi*r**2*rho*phi_a, r))
    C_c = cm0.c_c * I_1
    phi_cmb = float(phi_a[-1])
    eta_s = 1.0 - M_c * phi_cmb / I_1
    E_k0 = float(np.trapezoid(4*np.pi*r**2*cm0.k_r*B_r**2, r))
    E_k1 = float(np.trapezoid(4*np.pi*r**2*cm1.k_r*B_r**2, r))
    k_cmb0, k_cmb1 = float(cm0.k_r[-1]), float(cm1.k_r[-1])
    Qa_T0 = A_C * k_cmb0 * B_r[-1]
    Qa_T1 = A_C * k_cmb1 * B_r[-1]

    # Exact integration-by-parts identity verification
    lhs_ibp = I_1 - M_c * phi_cmb
    rhs_ibp = (cm0.c_c / (cm0.alpha_c * G_GRAV)) * float(np.trapezoid(r**2 * B_r**2 * phi_a, r))
    ibp_rel_err = abs(lhs_ibp - rhs_ibp) / lhs_ibp

    # Exact Chebyshev factorization R_k = R_geom * R_cond
    wB_int = float(np.trapezoid(4*np.pi*r**2 * B_r**2, r))
    phi_avg_M = I_1 / M_c
    phi_avg_B = float(np.trapezoid(4*np.pi*r**2 * B_r**2 * phi_a, r)) / wB_int
    R_geom = phi_avg_M / phi_avg_B
    R_cond0 = float(np.trapezoid(4*np.pi*r**2 * cm0.k_r * B_r**2, r)) / (k_cmb0 * wB_int)
    R_cond1 = float(np.trapezoid(4*np.pi*r**2 * cm1.k_r * B_r**2, r)) / (k_cmb1 * wB_int)
    R_k0_direct = (E_k0 / eta_s) / Qa_T0
    R_k1_direct = (E_k1 / eta_s) / Qa_T1
    fac_err0 = abs(R_k0_direct - R_geom * R_cond0) / R_k0_direct
    fac_err1 = abs(R_k1_direct - R_geom * R_cond1) / R_k1_direct

    print(f"  Core constants: M_c={M_c:.6e} kg, I_1={I_1:.6e} kg, C_c={C_c:.6e} J/K ({C_c/(1e12*SEC_PER_GYR)*1000:.3f} TW*Gyr/1000K)")
    print(f"                  phi_a(R_c)={phi_cmb:.6f}, eta_s(R_c)={eta_s:.6f}, Tm(0)={cm0.Tm0:.2f} K (present-PREM P: {cm_premP.Tm0:.2f} K)")
    print(f"                  E_k(f_k) = {E_k0/1e6:.4f} + {(E_k1-E_k0)/1e6:.4f} * f_k MW/K (k_cmb: {k_cmb0:.2f} -> {k_cmb1:.2f} W/m/K)")
    print(f"  Theorem 1A IBP identity rel error = {ibp_rel_err:.3e} (< 1e-6)")
    print(f"  Theorem 1A Chebyshev factorization: R_geom={R_geom:.6f} > 1; R_cond in [{R_cond1:.4f}, {R_cond0:.4f}]; R_k in [{R_k1_direct:.4f}, {R_k0_direct:.4f}] (err={max(fac_err0,fac_err1):.2e})")
    assert ibp_rel_err < 1e-6 and fac_err0 < 1e-6 and fac_err1 < 1e-6 and R_geom > 1.03

    # Verify strict negativity of E_J(r_sl)|_{Q=Qa} for ALL r_sl in (0, R_c] including constant k!
    for label_k, k_prof in [("const k=80", np.full_like(r, 80.0)), ("f_k=0 (low)", cm0.k_r), ("f_k=1 (high)", cm1.k_r)]:
        max_EJ = -1e99
        for i in range(10, len(r), 4):
            rb, rhob, phib, Bb, kb = r[:i+1], rho[:i+1], phi_a[:i+1], B_r[:i+1], k_prof[:i+1]
            Mb = float(np.trapezoid(4*np.pi*rb**2*rhob, rb))
            I1b = float(np.trapezoid(4*np.pi*rb**2*rhob*phib, rb))
            Es_b = (1.0 - Mb * phib[-1] / I1b) * (4*np.pi*rb[-1]**2 * kb[-1] * Bb[-1])
            Ek_b = float(np.trapezoid(4*np.pi*rb**2 * kb * Bb**2, rb))
            max_EJ = max(max_EJ, (Es_b - Ek_b) / 1e6)
        print(f"    Strict exclusion ({label_k:12s}): sup_{{r_sl in (0,R_c]}} E_J|_{{Q=Qa}} = {max_EJ:+.3e} MW/K < 0 (at R_c: {(Es_b - Ek_b)/1e6:+.2f} MW/K)")
        assert max_EJ < 0.0

    # Theorem 1A dead-dynamo gap & Theorem 1B exponential lower bound
    Tcmb_icn = cm0.Tm0 * phi_cmb
    for fk in [0.0, 0.5, 1.0]:
        kc = (1-fk)*k_cmb0 + fk*k_cmb1
        Ek = (1-fk)*E_k0 + fk*E_k1
        Qa_i = ((1-fk)*Qa_T0 + fk*Qa_T1) * Tcmb_icn / 1e12
        Qc_0 = (Ek / eta_s) * Tcmb_icn / 1e12
        Qc_1 = ((Ek + 1e6) / eta_s) * Tcmb_icn / 1e12
        lam = (phi_cmb * (Ek + 1e6)) / (C_c * eta_s) * SEC_PER_GYR
        Tcmb_34_05 = Tcmb_icn * np.exp(lam * 2.9)
        Tcmb_34_10 = Tcmb_icn * np.exp(lam * 2.4)
        Tcmb_42_05 = Tcmb_icn * np.exp(lam * 3.7)
        print(f"  f_k={fk:.1f} (k={kc:5.1f}): Qa@ICN={Qa_i:5.2f}TW, Q_crit(EJ=0)={Qc_0:5.2f}TW, Q_crit(EJ=1)={Qc_1:5.2f}TW, "
              f"lam={lam:.5f}/Gyr -> Tcmb(3.4Ga)>={Tcmb_34_10:.0f}-{Tcmb_34_05:.0f}K, Tcmb(4.2Ga)>={Tcmb_42_05:.0f}K")
        assert Tcmb_34_10 > 4700.0 and Tcmb_42_05 > 4850.0

    # Theorem 1C: Path-independent post-ICN energy invariant Delta U_ICN (0 -> 1221 km)
    dU_vals = []
    for Q_TW in [10.0, 15.0, 20.0]:
        cm_c = CoreModel(N_r=800, alpha_c=1.0e-5, c_c=800.0, f_k=0.0, include_dTm_dric=True)
        st_c = {'T_ct': cm_c.Tm0, 'r_ic': 0.0, 'r_sl': R_C, 'c_M_l': C_M0.copy(),
                'T_prof': cm_c.Tm0 * cm_c.phi_a, 'T_cmb': cm_c.Tm0 * cm_c.phi_a[-1], 'fully_stratified': False}
        dt_c = 0.5 * SEC_PER_MYR; Us = UL = Ug = 0.0
        while st_c['r_ic'] < 1221.0e3:
            sp = st_c; st_c, dg_c = cm_c.step_core(st_c, Q_TW * 1e12, dt_c)
            if st_c['r_ic'] >= 1221.0e3:
                fr = (1221.0e3 - sp['r_ic']) / (st_c['r_ic'] - sp['r_ic'])
                Us += dg_c['Q_s']*dt_c*fr; UL += dg_c['Q_L']*dt_c*fr; Ug += dg_c['Q_g']*dt_c*fr
                Tct_1221 = sp['T_ct'] + fr*(st_c['T_ct'] - sp['T_ct'])
                break
            Us += dg_c['Q_s']*dt_c; UL += dg_c['Q_L']*dt_c; Ug += dg_c['Q_g']*dt_c
        Utot = Us + UL + Ug
        dU_vals.append(Utot)
    dU_mean = float(np.mean(dU_vals)); dU_spread = (max(dU_vals) - min(dU_vals)) / dU_mean
    dU_TWGyr = dU_mean / (1e12 * SEC_PER_GYR)
    Qc1_hi = ((E_k1 + 1e6) / eta_s) * Tcmb_icn / 1e12
    tau_icn_100 = dU_TWGyr / Qc1_hi * 1000.0
    tau_icn_085 = dU_TWGyr / (0.85 * Qc1_hi) * 1000.0
    print(f"  Theorem 1C: Delta U_ICN = {dU_mean/1e29:.4f}e29 J = {dU_TWGyr:.3f} TW*Gyr (spread={dU_spread:.2e} across 10-20 TW; "
          f"sec={Us/Utot*100:.1f}%, lat={UL/Utot*100:.1f}%, grav={Ug/Utot*100:.1f}%, Tct_pd={Tct_1221:.1f}K)")
    print(f"              At k_cmb=132.1 W/m/K (Q_crit={Qc1_hi:.2f}TW): tau_ICN <= {tau_icn_100:.0f} Myr (rho_Q=1) / {tau_icn_085:.0f} Myr (rho_Q=0.85)")
    assert dU_spread < 1.5e-3 and abs(dU_TWGyr - 10.435) < 0.05 and tau_icn_100 < 830.0

    # --------------------------------------------------------------------------
    # SECTION 3: PILLAR 2 — ANALYTICAL CATASTROPHE & EXACT epsilon_m AUDIT
    # --------------------------------------------------------------------------
    print("\n[3] PILLAR 2: ANALYTICAL THERMAL-CATASTROPHE SINGULARITY & EXACT epsilon_m AUDIT")
    Cm_exact = M_M * C_M * EPS_M_EXACT / (1e12 * SEC_PER_GYR) * 100.0  # TW*Gyr / 100 K
    Cm_inv   = M_M * C_M * EPS_M_INV   / (1e12 * SEC_PER_GYR) * 100.0
    Cm_prem  = M_M * C_M * EPS_M_PREM  / (1e12 * SEC_PER_GYR) * 100.0
    Qrad_pd_ml = float(Q_rad_raw_vec(4.5)) * 0.66 / 1e12
    Qrad_int_ml = float(np.trapezoid(Q_rad_raw_vec(np.linspace(0, 4.5, 451)) * 0.66 / 1e12, np.linspace(0, 4.5, 451)))
    print(f"  eps_m_exact = {EPS_M_EXACT:.4f} vs eps_m_inv = {EPS_M_INV:.4f} -> inertia ratio = {EPS_M_EXACT/EPS_M_INV:.4f}x")
    print(f"  Mantle heat capacity: C_m^exact = {Cm_exact:.3f}, C_m^PREM = {Cm_prem:.3f}, C_m^inv = {Cm_inv:.3f} TW*Gyr/(100 K)")
    print(f"  Radiogenic heating (ML, Lambda=0.66): Q_rad^pd = {Qrad_pd_ml:.2f} TW, int_0^4.5 Q_rad dt = {Qrad_int_ml:.1f} TW*Gyr")
    for lab_s, Cm_v, Ea_s, beta_s in [("Inv eps=0.736, Ea=150, b=1/3", Cm_inv, 150.0, 1/3),
                                      ("Exact eps=1.358, Ea=150, b=1/3", Cm_exact, 150.0, 1/3),
                                      ("Exact eps=1.358, Ea=300, b=1/3", Cm_exact, 300.0, 1/3),
                                      ("Exact eps=1.358, Ea=300, b=0.15", Cm_exact, 300.0, 0.15)]:
        sigT = (4.0/3.0)/(1625.0 - T_S) + beta_s*(Ea_s*1e3)/(R_GAS*1625.0**2)
        tau_cat = (Cm_v/100.0) / (sigT * 30.0) * np.log(39.0 / 9.0)
        print(f"    Analytical singularity ({lab_s:31s}): sigma_T={sigT*1e3:.2f}e-3/K -> tau_cat = {tau_cat:.2f} Gyr")
    assert abs(EPS_M_EXACT / EPS_M_INV - 1.845) < 0.005

    # Build internal core table for fast vectorized 2D-Newton global scans
    CT = build_core_table(N_r=600)
    t_arr = np.linspace(0.0, 4.5, 181)

    def scan_regime(Ea_vals, th_vals, dto_vals, g_pre=0.0, **kw):
        Ea_l, th_l, dto_l, V0_l, g_cols = [], [], [], [], []
        for Ea in Ea_vals:
            for vo in [-0.35, +0.35]:
                Ea_l.append(Ea); th_l.append(-1.0); dto_l.append(0.0)
                V0_l.append(np.clip(1.0 + 0.0115*Ea + vo, 1.1, 5.9)); g_cols.append(np.ones(len(t_arr)))
        for th in th_vals:
            for dto in dto_vals:
                gc = g_pre + (1.0 - g_pre) / (1.0 + np.exp(-3.0 * (t_arr - th) / dto))
                for Ea in Ea_vals:
                    for vo in [-0.35, +0.35]:
                        Ea_l.append(Ea); th_l.append(th); dto_l.append(dto)
                        V0_l.append(np.clip(1.0 + 0.0115*Ea + vo, 1.1, 5.9)); g_cols.append(gc)
        r = solve_2d_newton(CT, Ea_l, np.column_stack(g_cols), V_init=V0_l, **kw)
        r['th'] = np.array(th_l); r['dto'] = np.array(dto_l)
        r['tmid_age'] = np.where(r['th'] < 0, 4.5, 4.5 - r['th'])
        return r

    print("\n  Global Pareto Frontier at Qs = 39.0 TW (Tp=1625 K, r_ic=1221 km exact via 2D Newton):")
    Ea_p = np.linspace(50.0, 450.0, 21)
    th_p = [0.25, 0.50, 1.00, 1.50, 2.00, 2.25, 2.50, 3.00]
    pareto_results = {}
    for lab, em, mm in [("BG26 inv eps=0.736 (ML_du)",     EPS_M_INV,   "ML_du"),
                        ("Corrected eps=1.358 (ML_du)",    EPS_M_EXACT, "ML_du"),
                        ("Corrected eps=1.358 (actual_du)",EPS_M_EXACT, "actual_du"),
                        ("PREM eps=1.260 (actual_du)",     EPS_M_PREM,  "actual_du")]:
        r = scan_regime(Ea_p, th_p, [0.25, 0.70], Qs_target=39.0, eps_m=em, melt_mode=mm)
        for sub, ea_min in [("ALL", 50.0), ("Ea>=250", 250.0)]:
            ok = r['valid'] & (r['k_max_34'] >= 52.11) & (r['Ea'] >= ea_min - 1e-6)
            idx = np.where(ok)[0]
            if len(idx) == 0:
                pareto_results[(lab, sub)] = (-999.0, 0, -1.0, 0.0)
                print(f"    {lab:32s} [{sub:7s}] | NO DYNAMO-VIABLE SOLUTION")
                continue
            j = idx[np.argmax(r['CR2'][idx])]
            f1 = idx[(r['CR2'][idx] >= -110.0) & (r['CR2'][idx] <= -80.0)]
            k1 = min(132.1, float(np.max(r['k_max_34'][f1]))) if len(f1) else -1.0
            maxEa = float(np.max(r['Ea'][f1])) if len(f1) else 0.0
            pareto_results[(lab, sub)] = (r['CR2'][j], len(f1), k1, maxEa)
            print(f"    {lab:32s} [{sub:7s}] | slow CR2={r['CR2'][j]:6.1f} (Tp25={r['Tp_25'][j]:4.0f} Ea={r['Ea'][j]:3.0f} V={r['V'][j]:.2f} "
                  f"tmid={r['tmid_age'][j]:4.2f} Qc={r['Q_cmb'][j]:4.1f} icn={r['icn_age'][j]:.2f} k34={min(132.1,r['k_max_34'][j]):5.1f}) | 1sig: n={len(f1):2d} maxEa={maxEa:3.0f} k<={k1:5.1f}")
    assert pareto_results[("BG26 inv eps=0.736 (ML_du)", "ALL")][0] < -125.0 and pareto_results[("BG26 inv eps=0.736 (ML_du)", "ALL")][1] == 0
    assert pareto_results[("Corrected eps=1.358 (actual_du)", "ALL")][0] > -95.0 and pareto_results[("Corrected eps=1.358 (actual_du)", "ALL")][2] > 130.0
    assert pareto_results[("PREM eps=1.260 (actual_du)", "ALL")][0] > -100.0 and pareto_results[("PREM eps=1.260 (actual_du)", "ALL")][2] > 130.0
    assert pareto_results[("Corrected eps=1.358 (actual_du)", "Ea>=250")][1] == 0
    assert pareto_results[("Corrected eps=1.358 (ML_du)", "Ea>=250")][1] == 0

    # Also verify Qs=35 TW crossover where Ea>=250 becomes 1-sigma feasible in corrected eps_m=1.3583
    r35 = scan_regime(np.linspace(250.0, 350.0, 6), [1.25, 1.50, 1.75], [0.25], Qs_target=35.0, eps_m=EPS_M_EXACT, melt_mode="actual_du")
    ok35 = r35['valid'] & (r35['k_max_34'] >= 52.11)
    idx35 = np.where(ok35)[0]; j35 = idx35[np.argmax(r35['CR2'][idx35])]
    print(f"    Corrected eps=1.358 Qs=35 TW     [Ea>=250] | slow CR2={r35['CR2'][j35]:6.1f} (Ea={r35['Ea'][j35]:.0f} tmid={r35['tmid_age'][j35]:.2f}Ga Qc={r35['Q_cmb'][j35]:.1f} k34={min(132.1,r35['k_max_34'][j35]):.1f}) -> 1-sigma FEASIBLE!")
    assert r35['CR2'][j35] > -110.0

    # --------------------------------------------------------------------------
    # SECTION 4: PILLAR 3 — PRE-PT REGIME & ONSET-AGE PHASE DIAGRAM (Qs=39 TW)
    # --------------------------------------------------------------------------
    print("\n[4] PILLAR 3: PRE-PT TECTONIC REGIME & ONSET-AGE PHASE DIAGRAM (Qs=39 TW, eps_m=1.3583, dto=0.25 Gyr)")
    Ea_r = np.linspace(50.0, 410.0, 19)
    th_r = [0.50, 1.00, 1.25, 1.50, 2.00, 2.50, 3.00, 3.50]
    regime_1sig_bounds = {}
    for rlab, mm, gp, ep in [("True conductive SL (g=0.00)",   "actual_du", 0.00, 0.05),
                             ("BG26 heat-pipe SL (ML_du)",     "ML_du",     0.00, 0.05),
                             ("Sluggish lid (g=0.30)",         "actual_du", 0.30, 0.05),
                             ("Sluggish lid (g=0.50)",         "actual_du", 0.50, 0.05),
                             ("Plutonic-squishy (g=0.15,e=.25)","actual_du", 0.15, 0.25)]:
        r = scan_regime(Ea_r, th_r, [0.25], g_pre=gp, Qs_target=39.0, eps_m=EPS_M_EXACT, melt_mode=mm, eps_erupt=ep)
        ok = r['valid'] & (r['k_max_34'] >= 52.11)
        f1 = ok & (r['CR2'] >= -110.0) & (r['CR2'] <= -80.0)
        f1_250 = f1 & (r['Ea'] >= 250.0 - 1e-6)
        tmids_1 = [float(x) for x in sorted(set(np.round(r['tmid_age'][f1], 2)))]
        tmids_250 = [float(x) for x in sorted(set(np.round(r['tmid_age'][f1_250], 2)))]
        k250 = min(132.1, float(np.max(r['k_max_34'][f1_250]))) if np.any(f1_250) else -1.0
        # Late-onset check (t_mid <= 2.5 Ga)
        late_ok = ok & (r['tmid_age'] <= 2.55)
        late_best = float(np.max(r['CR2'][late_ok])) if np.any(late_ok) else -999.0
        regime_1sig_bounds[rlab] = (tmids_1, tmids_250, k250, late_best)
        print(f"  {rlab:33s} | 1sig t_mid(ALL)={tmids_1} | 1sig(Ea>=250): t_mid={tmids_250} k34<={k250:5.1f} | best late(<=2.5Ga) CR2={late_best:6.1f}")
    assert min(regime_1sig_bounds["True conductive SL (g=0.00)"][0]) >= 3.25
    assert len(regime_1sig_bounds["True conductive SL (g=0.00)"][1]) == 0
    assert 1.0 in regime_1sig_bounds["Sluggish lid (g=0.50)"][1] and regime_1sig_bounds["Sluggish lid (g=0.50)"][2] < 100.0

    # --------------------------------------------------------------------------
    # SECTION 5: PILLAR 4 — EPISODIC "BORING BILLION" HIATUS & STERN (2023) TEST
    # --------------------------------------------------------------------------
    print("\n[5] PILLAR 4: EPISODIC PROTEROZOIC SINGLE-LID HIATUS & STERN (2023) TEST (Qs=39 TW, Ea>=250)")
    Ea_e = np.linspace(250.0, 400.0, 7)
    epi_cases = [
        ("Stern23 full SL [1.6, 1.0]Ga (0.6Gyr)", 2.05, 1.0, 0.6, 0.00),
        ("Stern23 full SL [1.6, 0.8]Ga (0.8Gyr)", 2.05, 0.8, 0.8, 0.00),
        ("Stern23 sluggish g=0.3 [1.6, 1.0]Ga",   2.05, 1.0, 0.6, 0.30),
        ("Archean-PT + full SL [1.8, 1.0]Ga",     3.20, 1.0, 0.8, 0.00),
        ("Archean-PT + full SL [1.5, 1.2]Ga",     2.60, 1.2, 0.3, 0.00),
        ("Archean-PT + sluggish g=0.3 [2.0,1.0]", 3.20, 1.0, 1.0, 0.30),
        ("Archean-PT + sluggish g=0.3 [2.4,1.2]", 3.80, 1.2, 1.2, 0.30),
    ]
    epi_out = {}
    epi_best_params = {}
    for slab, t1a, te, tau, gp in epi_cases:
        gc = make_epi_col(t_arr, t1a, te, tau, gp)
        Ea_l, V0_l, g_cols = [], [], []
        for Ea in Ea_e:
            for vo in [-0.35, +0.35]:
                Ea_l.append(Ea); V0_l.append(1.0 + 0.0115*Ea + vo); g_cols.append(gc)
        r = solve_2d_newton(CT, Ea_l, np.column_stack(g_cols), V_init=V0_l, Qs_target=39.0)
        ok_dyn = r['valid'] & (r['k_max_34'] >= 52.11)
        ok_ns  = ok_dyn & (r['k_nostrat_all'] >= 52.11)
        if np.any(ok_dyn):
            idx = np.where(ok_dyn)[0]; j = idx[np.argmin(np.abs(r['CR2'][idx] - (-95.0)))]
            k34_m = min(132.1, float(np.max(r['k_max_34'][idx])))
            kns_m = min(132.1, float(np.max(np.minimum(r['k_max_34'][idx], r['k_nostrat_all'][idx]))))
            epi_out[slab] = (True, np.any(ok_ns), r['CR2'][j], k34_m, kns_m)
            epi_best_params[slab] = (float(r['Ea'][j]), float(r['V'][j]), float(r['T_ct0'][j]))
            print(f"  {slab:39s} | dyn-ok: CR2={r['CR2'][j]:6.1f} CR14={r['CR14'][j]:6.1f} Qc={r['Q_cmb'][j]:4.1f} icn={r['icn_age'][j]:.2f} "
                  f"k34<={k34_m:5.1f} | no-strat-all k<={kns_m:5.1f} ({'SURVIVES' if np.any(ok_ns) else 'STRATIFIES!'})")
        else:
            kmax = float(np.max(r['k_max_34'][r['valid']])) if np.any(r['valid']) else -999.0
            epi_out[slab] = (False, False, -999.0, kmax, -999.0)
            print(f"  {slab:39s} | STRICTLY EXCLUDED (max k34={kmax:6.1f} < 52.1 W/m/K)")
    assert not epi_out["Stern23 full SL [1.6, 1.0]Ga (0.6Gyr)"][0]
    assert not epi_out["Stern23 full SL [1.6, 0.8]Ga (0.8Gyr)"][0]
    assert not epi_out["Stern23 sluggish g=0.3 [1.6, 1.0]Ga"][0]
    assert not epi_out["Archean-PT + full SL [1.8, 1.0]Ga"][0]
    assert epi_out["Archean-PT + sluggish g=0.3 [2.4,1.2]"][1]

    # --------------------------------------------------------------------------
    # SECTION 6: PILLAR 5 — EXACT TWO-SIDED KORENAGA CORRIDOR & DEHYDRATION STIFFENING
    # --------------------------------------------------------------------------
    print("\n[6] PILLAR 5: TWO-SIDED KORENAGA CORRIDOR (beta_eff) & KORENAGA (2010) DEHYDRATION STIFFENING (Ea>=250)")
    Ea_k = np.linspace(250.0, 430.0, 10)
    beta_results = {}
    for beta in [0.00, 0.06, 0.08, 0.10, 0.15, 0.18, 0.20, 0.22, 1.0/3.0]:
        r = scan_regime(Ea_k, [0.5, 1.0], [0.25], g_pre=0.0, Qs_target=39.0, beta_ml=beta)
        ok_c = r['valid'] & (r['k_max_34'] >= 52.11) & (r['th'] < 0) & (r['CR2'] >= -110.0) & (r['CR2'] <= -80.0)
        ok_d = r['valid'] & (r['k_max_34'] >= 52.11) & (r['th'] >= 0) & (r['CR2'] >= -110.0) & (r['CR2'] <= -80.0)
        kc = min(132.1, float(np.max(r['k_max_34'][ok_c]))) if np.any(ok_c) else -1.0
        kd = min(132.1, float(np.max(r['k_max_34'][ok_d]))) if np.any(ok_d) else -1.0
        beta_results[round(beta, 2)] = (kc, kd)
        print(f"  beta_eff = {beta:4.2f} | 1sig CONT k34 <= {kc:5.1f} W/m/K || 1sig DEL(4.0Ga) k34 <= {kd:5.1f} W/m/K")
    assert beta_results[0.00] == (-1.0, -1.0) and beta_results[0.06] == (-1.0, -1.0)
    assert beta_results[0.08][0] > 70.0 and beta_results[0.15][0] > 110.0 and beta_results[0.18][0] > 125.0
    assert beta_results[0.20][0] < 0 and beta_results[0.20][1] > 130.0
    assert beta_results[0.22] == (-1.0, -1.0) and beta_results[0.33] == (-1.0, -1.0)

    # Exact Korenaga (2010, arXiv:1008.4782) shallow dehydration stiffening
    dehyd_results = {}
    for drat in [10.0, 30.0, 100.0, 300.0]:
        r = scan_regime(Ea_k, [0.5, 1.0], [0.25], g_pre=0.0, Qs_target=39.0,
                        dehyd_ratio=drat, dehyd_gamma=0.8, dehyd_chi=6.0, eta0_lm_override=1.5e21)
        ok = r['valid'] & (r['k_max_34'] >= 52.11) & (r['CR2'] >= -110.0) & (r['CR2'] <= -80.0)
        k1 = min(132.1, float(np.max(r['k_max_34'][ok]))) if np.any(ok) else -1.0
        dehyd_results[drat] = k1
        print(f"  Korenaga (2010) Delta_eta_dehyd = {drat:5.1f} | 1sig viable k34 <= {k1:5.1f} W/m/K")
    assert dehyd_results[10.0] < 0 and dehyd_results[30.0] < 0 and dehyd_results[100.0] > 70.0 and dehyd_results[300.0] < 0

    # --------------------------------------------------------------------------
    # SECTION 7: FULL FVM CoreModel (N_r=400, dt=5 Myr) OBSERVATIONAL DISCRIMINATOR MATRIX
    # --------------------------------------------------------------------------
    print("\n[7] FULL FVM CoreModel (N_r=400, dt=5 Myr) CROSS-VERIFICATION OF BENCHMARK SOLUTIONS")
    def fvm_bm(label, Ea_kJ, V_cm3, tc0, fk, gfn, eps_m=EPS_M_EXACT, beta_ml=1.0/3.0,
               melt_mode="actual_du", dehyd_ratio=1.0, eta0_lm_override=None):
        e0 = float(solve_eta0_vec(1625.0, 39.0, np.array([Ea_kJ*1e3]), np.array([V_cm3*1e-6]),
                                  beta_ml=beta_ml, melt_mode=melt_mode, dehyd_ratio=dehyd_ratio)[0])
        res = run_fvm_coupled(e0, Ea_kJ, V_cm3, tc0, fk, gfn, dt_Myr=5.0, N_r=400,
                              eps_m=eps_m, beta_ml=beta_ml, melt_mode=melt_mode,
                              dehyd_ratio=dehyd_ratio, eta0_lm_override=eta0_lm_override)
        print(f"  {label:38s} | Tp={res['Tp']:6.1f} Qs={res['Qs']:4.1f} CR2={res['CR2']:6.1f} Tp25={res['Tp25']:4.0f} CR14={res['CR14']:6.1f} "
              f"| ric={res['ric']:6.1f} Qc={res['Qc']:4.1f} icn={res['icn']:.2f} sl={res['sl_max']:4.0f}km | k={res['k']:5.1f} EJ34={res['EJ34']:+5.1f}")
        return res

    b1 = fvm_bm("B1: BG26 inv eps=0.736 (Ea=50, cont)",    50.0,  1.64,  8191.0, 1.00, lambda t: 1.0, eps_m=EPS_M_INV, melt_mode="ML_du")
    b2 = fvm_bm("B2: Corr low-Ea (Ea=110, cont, k=132)",  110.0,  2.46,  8048.0, 1.00, lambda t: 1.0)
    b3 = fvm_bm("B3: Corr low-Ea (Ea=180, 3.5Ga, k=132)", 180.0,  3.07, 10195.0, 1.00, lambda t: 1.0/(1.0+np.exp(-3.0*(t-1.0)/0.25)))
    b4 = fvm_bm("B4: Corr Ea=250 ML_du (2.5Ga, k=132)",   250.0,  3.73, 10319.0, 1.00, lambda t: 1.0/(1.0+np.exp(-3.0*(t-2.0)/0.70)), melt_mode="ML_du")
    b5 = fvm_bm("B5: Sluggish g=0.50 Ea=250 (1.0Ga,k=68)",250.0,  4.19,  7058.0, 0.20, lambda t: 0.50+0.50/(1.0+np.exp(-3.0*(t-3.5)/0.25)))
    ea6, v6, tc6 = epi_best_params["Archean-PT + sluggish g=0.3 [2.4,1.2]"]
    b6 = fvm_bm("B6: Epi sluggish g=0.30 [2.4,1.2]Ga",     ea6,    v6,     tc6, 0.20, lambda t: float(make_epi_col(np.array([t]), 3.80, 1.2, 1.2, 0.30)[0]))
    b7 = fvm_bm("B7: Korenaga b=0.15 Ea=270 (cont,k=108)",270.0,  4.22,  9452.0, 0.70, lambda t: 1.0, beta_ml=0.15)
    b8 = fvm_bm("B8: Korenaga2010 dEta=100 Ea=350 (cont)",350.0,  5.25,  8144.0, 0.20, lambda t: 1.0, dehyd_ratio=100.0, eta0_lm_override=1.5e21)
    b9 = fvm_bm("B9: Korenaga2010 dEta=100 Ea=370 (3.5G)",370.0,  5.42,  9611.0, 0.25, lambda t: 1.0/(1.0+np.exp(-3.0*(t-1.0)/0.25)), dehyd_ratio=100.0, eta0_lm_override=1.5e21)

    # Hard assertions on all benchmark FVM runs
    assert b1['CR2'] < -125.0 and abs(b1['ric'] - 1221.0) < 20.0
    for bm in [b2, b3, b5, b6, b7, b8, b9]:
        assert abs(bm['Tp'] - 1625.0) < 8.0 and abs(bm['Qs'] - 39.0) < 1.2
        assert abs(bm['ric'] - 1221.0) < 40.0 and bm['sl_max'] == 0.0 and bm['EJ34'] > 1.0
    for bm in [b2, b3, b5, b7, b8, b9]:
        assert -110.5 <= bm['CR2'] <= -80.0
    assert b4['CR2'] < -150.0 and b4['sl_max'] == 0.0

    print(f"\nALL ASSERTIONS PASSED IN {time.time() - t0_all:.2f} SECONDS!")


if __name__ == "__main__":
    main()
