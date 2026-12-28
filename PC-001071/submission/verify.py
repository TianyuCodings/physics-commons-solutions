#!/usr/bin/env python3
"""
Standalone Offline Verification Suite for Physics Commons PC-001071 (PC-1071):
"Internal energy focusing in single-bubble sonoluminescence"

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access.
Reproduces all derivations, conservation laws, 3-grid convergence tests,
6-mode causal ablations, 25-point stable SBSL phase diagram & unified analytical
shock/focusing criterion, liquid-shock vs SL energy decorrelation, and
self-consistent 1D compressible NS + Kirkwood-Bethe liquid shell XFEL inline
holography forward predictions tested against Hoeppe et al. (2024).
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import solve_banded
from scipy.special import j0, j1, jn_zeros, spherical_jn

# =============================================================================
# 1. PHYSICAL CONSTANTS, GAS / WATER / X-RAY DATABASES
# =============================================================================
R_U = 8.31446261815324
K_B = 1.380649e-23
N_A = 6.02214076e23
H_PLANCK = 6.62607015e-34
M_E = 9.1093837015e-31
E_CHARGE = 1.602176634e-19
C_LIGHT = 2.99792458e8
R_E = 2.8179403262e-15

GAS_DB = {
    "He": dict(M=4.0026e-3,   b_m=2.370e-5, mu0=1.99e-5, kappa0=0.1560,  s_visc=0.68, I_ion=24.587, I_ion2=54.418, g_ratio=4.0,  Z=2),
    "Ne": dict(M=20.1797e-3,  b_m=1.709e-5, mu0=3.18e-5, kappa0=0.0493,  s_visc=0.66, I_ion=21.565, I_ion2=40.963, g_ratio=12.0, Z=10),
    "Ar": dict(M=39.948e-3,   b_m=3.219e-5, mu0=2.27e-5, kappa0=0.0178,  s_visc=0.72, I_ion=15.760, I_ion2=27.630, g_ratio=12.0, Z=18),
    "Kr": dict(M=83.798e-3,   b_m=3.978e-5, mu0=2.55e-5, kappa0=0.00949, s_visc=0.75, I_ion=14.000, I_ion2=24.360, g_ratio=12.0, Z=36),
    "Xe": dict(M=131.293e-3,  b_m=5.105e-5, mu0=2.32e-5, kappa0=0.00569, s_visc=0.78, I_ion=12.130, I_ion2=21.210, g_ratio=12.0, Z=54),
}

H2O_PROPS = dict(
    M=18.01528e-3, b_m=3.049e-5, mu0=1.00e-5, kappa0=0.0190, s_visc=0.90,
    theta_vib=(2295.0, 5255.0, 5400.0),
    D1_K=5.12 * E_CHARGE / K_B,
    D2_K=4.39 * E_CHARGE / K_B,
    I_H_eV=13.598, Z=10,
)

XRAY_FF = {
    "H2O": {8.0: (10.05, 0.032), 12.0: (10.02, 0.013), 18.0: (10.01, 0.0055)},
    "He":  {8.0: (2.00, 0.0001), 12.0: (2.00, 0.00004), 18.0: (2.00, 0.00001)},
    "Ne":  {8.0: (10.09, 0.078), 12.0: (10.05, 0.033), 18.0: (10.02, 0.014)},
    "Ar":  {8.0: (18.23, 0.84),  12.0: (18.18, 0.37),  18.0: (18.11, 0.16)},
    "Kr":  {8.0: (34.40, 2.20),  12.0: (32.50, 1.00),  18.0: (35.50, 2.70)},
    "Xe":  {8.0: (51.85, 11.70), 12.0: (53.20, 5.55),  18.0: (53.75, 2.55)},
}

MOLAR_MASS = {k: v["M"] for k, v in GAS_DB.items()}
MOLAR_MASS["H2O"] = H2O_PROPS["M"]


def water_props(T_w=293.15):
    T_c = T_w - 273.15
    rho0 = 999.84 - 0.068 * T_c - 0.0045 * (T_c - 4.0) ** 2
    mu_l = 2.414e-5 * 10.0 ** (247.8 / (T_w - 140.0))
    sigma_s = 0.07564 - 0.000148 * T_c
    pv = 610.94 * np.exp(17.625 * T_c / (T_c + 243.04))
    c0 = 1402.4 + 5.037 * T_c - 0.058 * T_c**2 + 3.34e-4 * T_c**3
    n_tait = 7.0
    P0 = 1.01325e5
    B_tait = rho0 * c0**2 / n_tait - P0
    kappa_l = 0.569 + 0.0018 * T_c
    cp_l = 4184.0
    return dict(
        T_w=T_w, rho0=rho0, mu_l=mu_l, sigma_s=sigma_s, pv=pv,
        c0=c0, n_tait=n_tait, B_tait=B_tait, P0=P0,
        kappa_l=kappa_l, cp_l=cp_l,
    )


# =============================================================================
# 2. REAL-GAS EQUATION OF STATE & TRANSPORT (CARNAHAN-STARLING / ABEL-NOBLE)
# =============================================================================
class GasEOS:
    def __init__(
        self, species="Ar", chi_v=0.0, chemistry=False, ionization=False,
        eos_type="carnahan_starling", gamma_override=None, s_visc_override=None,
        enskog=True,
    ):
        self.species = species
        self.g = GAS_DB[species]
        self.chi_v = float(chi_v)
        self.chemistry = bool(chemistry)
        self.ionization = bool(ionization)
        self.eos_type = str(eos_type)
        self.enskog = bool(enskog)

        self.M_mix = (1.0 - self.chi_v) * self.g["M"] + self.chi_v * H2O_PROPS["M"]
        self.R_spec = R_U / self.M_mix
        self.b_m = (1.0 - self.chi_v) * self.g["b_m"] + self.chi_v * H2O_PROPS["b_m"]
        self.b = self.b_m / self.M_mix

        if gamma_override is not None:
            self.cv_base_over_R = 1.0 / (gamma_override - 1.0)
            self.gamma0 = gamma_override
        else:
            self.cv_base_over_R = (1.0 - self.chi_v) * 1.5 + self.chi_v * 3.0
            self.gamma0 = 1.0 + 1.0 / self.cv_base_over_R
        self.cv_base = self.cv_base_over_R * self.R_spec

        self.mu0 = (1.0 - self.chi_v) * self.g["mu0"] + self.chi_v * H2O_PROPS["mu0"]
        self.kappa0 = (1.0 - self.chi_v) * self.g["kappa0"] + self.chi_v * H2O_PROPS["kappa0"]
        if s_visc_override is not None:
            self.s_visc = float(s_visc_override)
        else:
            self.s_visc = (1.0 - self.chi_v) * self.g["s_visc"] + self.chi_v * H2O_PROPS["s_visc"]

        self.is_simple = (self.chi_v == 0.0) and (not self.chemistry) and (not self.ionization)
        self.I_ion_K = self.g["I_ion"] * E_CHARGE / K_B
        self.I_ion2_K = self.g["I_ion2"] * E_CHARGE / K_B
        self.g_ratio = self.g["g_ratio"]
        self.saha_prefac = (2.0 * np.pi * M_E * K_B / (H_PLANCK**2)) ** 1.5
        self.rho_max_safe = (3.40 / self.b) if self.eos_type == "carnahan_starling" else (0.9997 / self.b)

    def Z_and_detaZ(self, rho):
        if self.eos_type == "carnahan_starling":
            eta = np.minimum(np.maximum(0.25 * self.b * rho, 0.0), 0.85)
            om = 1.0 - eta
            eta2 = eta * eta
            eta3 = eta2 * eta
            om3 = om * om * om
            Z = (1.0 + eta + eta2 - eta3) / om3
            detaZ = (1.0 + 4.0 * eta + 4.0 * eta2 - 4.0 * eta3 + eta2 * eta2) / (om3 * om)
            return Z, detaZ
        om = np.maximum(1.0 - self.b * rho, 1e-6)
        inv = 1.0 / om
        return inv, inv * inv

    def rho_from_p_T(self, p, T, n_factor=1.0, rho_guess=None):
        target = p / np.maximum(n_factor * self.R_spec * T, 1e-12)
        if self.eos_type != "carnahan_starling":
            return target / (1.0 + self.b * target)
        y_tgt = 0.25 * self.b * target
        if rho_guess is not None:
            eta = np.minimum(np.maximum(0.25 * self.b * rho_guess, 1e-14), 0.84)
        else:
            eta = np.minimum(np.maximum(y_tgt / (1.0 + 4.0 * y_tgt), 1e-14), 0.80)
        inv_y = 1.0 / np.maximum(y_tgt, 1e-14)
        for _ in range(8):
            om = 1.0 - eta
            eta2 = eta * eta
            eta3 = eta2 * eta
            om3 = om * om * om
            f = eta * (1.0 + eta + eta2 - eta3) / om3 - y_tgt
            err = float((np.abs(f) * inv_y).max()) if np.ndim(f) else abs(float(f)) * float(inv_y)
            if err < 1e-12:
                break
            df = (1.0 + 4.0 * eta + 4.0 * eta2 - 4.0 * eta3 + eta2 * eta2) / (om3 * om)
            step = np.minimum(np.maximum(f / df, -0.3 * eta), 0.5 * (0.85 - eta))
            eta = np.minimum(np.maximum(eta - step, 1e-15), 0.845)
        return 4.0 * eta / self.b

    def _dissoc_ion(self, rho, T):
        T_safe = np.maximum(T, 100.0)
        T_max = float(T_safe.max()) if np.ndim(T_safe) else float(T_safe)
        do_chem = self.chemistry and self.chi_v > 0.0 and T_max > 1500.0
        do_ion = self.ionization and T_max > 3500.0
        if (not do_chem) and (not do_ion):
            return 0.0, 0.0, 0.0, 1.0, 0.0
        n_tot0 = np.maximum(rho * (N_A / self.M_mix), 1e10)
        alpha_d1 = 0.0
        alpha_d2 = 0.0
        alpha_i1 = 0.0
        alpha_i2 = 0.0

        if do_chem:
            n_v = np.maximum(self.chi_v * n_tot0, 1e10)
            r1 = 3.0e31 * np.exp(-np.minimum(H2O_PROPS["D1_K"] / T_safe, 200.0)) / n_v
            alpha_d1 = 2.0 * r1 / (r1 + np.sqrt(r1 * r1 + 4.0 * r1) + 1e-30)
            r2 = 1.5e31 * np.exp(-np.minimum(H2O_PROPS["D2_K"] / T_safe, 200.0)) / n_v
            alpha_d2 = alpha_d1 * (2.0 * r2 / (r2 + np.sqrt(r2 * r2 + 4.0 * r2) + 1e-30))

        if do_ion:
            n_g = np.maximum((1.0 - self.chi_v) * n_tot0, 1e10)
            T15 = T_safe ** 1.5
            rg = self.g_ratio * self.saha_prefac * T15 * np.exp(-np.minimum(self.I_ion_K / T_safe, 200.0)) / n_g
            alpha_ig1 = 2.0 * rg / (rg + np.sqrt(rg * rg + 4.0 * rg) + 1e-30)
            if T_max > 12000.0:
                rg2 = 3.0 * self.saha_prefac * T15 * np.exp(-np.minimum(self.I_ion2_K / T_safe, 200.0)) / np.maximum(n_g * (alpha_ig1 + 1e-6), 1e10)
                alpha_ig2 = alpha_ig1 * (rg2 / (1.0 + rg2))
            else:
                alpha_ig2 = 0.0
            if self.chi_v > 0.0 and self.chemistry:
                n_h = np.maximum(self.chi_v * (alpha_d1 + alpha_d2) * n_tot0, 1e10)
                I_H_K = H2O_PROPS["I_H_eV"] * E_CHARGE / K_B
                rh = self.saha_prefac * T15 * np.exp(-np.minimum(I_H_K / T_safe, 200.0)) / n_h
                alpha_ih = 2.0 * rh / (rh + np.sqrt(rh * rh + 4.0 * rh) + 1e-30)
                alpha_i1 = (1.0 - self.chi_v) * alpha_ig1 + self.chi_v * (alpha_d1 + alpha_d2) * alpha_ih
                alpha_i2 = (1.0 - self.chi_v) * alpha_ig2
            else:
                alpha_i1 = (1.0 - self.chi_v) * alpha_ig1
                alpha_i2 = (1.0 - self.chi_v) * alpha_ig2

        alpha_i_tot = alpha_i1 + alpha_i2
        n_factor = 1.0 + self.chi_v * (alpha_d1 + alpha_d2) + alpha_i_tot
        return alpha_d1, alpha_d2, alpha_i_tot, n_factor, alpha_i2

    def _e_and_nf(self, rho, T):
        T_safe = np.maximum(T, 50.0)
        T_max = float(T_safe.max()) if np.ndim(T_safe) else float(T_safe)
        if T_max <= 350.0:
            return self.cv_base * T_safe, 1.0
        alpha_d1, alpha_d2, alpha_i_tot, nf, alpha_i2 = self._dissoc_ion(rho, T_safe)
        alpha_i1 = alpha_i_tot - alpha_i2
        if self.chi_v > 0.0:
            if isinstance(alpha_d1, float) and isinstance(alpha_i_tot, float):
                tr_rot = self.cv_base * T_safe
                e_chem = 0.0
            else:
                tr_rot = (
                    (1.0 - self.chi_v) * 1.5
                    + self.chi_v * (3.0 * (1.0 - alpha_d1) + 2.5 * (alpha_d1 - alpha_d2) + 1.5 * (alpha_d1 + 2.0 * alpha_d2))
                    + 1.5 * alpha_i_tot
                ) * self.R_spec * T_safe
                e_chem = self.chi_v * self.R_spec * (alpha_d1 * H2O_PROPS["D1_K"] + alpha_d2 * H2O_PROPS["D2_K"])
            e_vib = (
                2295.0 / np.expm1(np.minimum(2295.0 / T_safe, 200.0))
                + 5255.0 / np.expm1(np.minimum(5255.0 / T_safe, 200.0))
                + 5400.0 / np.expm1(np.minimum(5400.0 / T_safe, 200.0))
            ) * (self.chi_v * (1.0 - alpha_d1) * self.R_spec)
        else:
            tr_rot = (self.cv_base_over_R + 1.5 * alpha_i_tot) * self.R_spec * T_safe
            e_vib = 0.0
            e_chem = 0.0
        e = tr_rot + e_vib + e_chem + (alpha_i1 * self.I_ion_K + alpha_i2 * self.I_ion2_K) * self.R_spec
        return e, nf

    def p_e_from_rho_T(self, rho, T):
        Z, _ = self.Z_and_detaZ(rho)
        if self.is_simple:
            return rho * self.R_spec * T * Z, self.cv_base * T
        T_safe = np.maximum(T, 50.0)
        e, nf = self._e_and_nf(rho, T_safe)
        p = nf * rho * self.R_spec * T_safe * Z
        return p, e

    def e_from_rho_T(self, rho, T):
        if self.is_simple:
            return self.cv_base * T
        return self._e_and_nf(rho, T)[0]

    def cv_from_rho_T(self, rho, T):
        T_max = float(T.max()) if np.ndim(T) else float(T)
        if self.is_simple or T_max < 345.0:
            return np.full_like(T, self.cv_base)
        e0 = self.e_from_rho_T(rho, T)
        dT = np.maximum(1e-4 * T, 0.1)
        e1 = self.e_from_rho_T(rho, T + dT)
        return np.maximum((e1 - e0) / dT, self.cv_base)

    def p_from_rho_T(self, rho, T):
        return self.p_e_from_rho_T(rho, T)[0]

    def T_from_rho_e(self, rho, e, T_guess=None):
        e_max = float(e.max()) if np.ndim(e) else float(e)
        if self.is_simple or e_max < self.cv_base * 345.0:
            return np.maximum(e / self.cv_base, 20.0)
        T = np.maximum(e / self.cv_base, 100.0) if T_guess is None else np.maximum(np.asarray(T_guess, dtype=float), 50.0)
        inv_e = 1.0 / np.maximum(np.abs(e), 1.0)
        for _ in range(7):
            e_cur = self._e_and_nf(rho, T)[0]
            res = e_cur - e
            if float((np.abs(res) * inv_e).max()) < 1e-9:
                break
            dT = np.maximum(1e-4 * T, 0.05)
            cv = np.maximum((self._e_and_nf(rho, T + dT)[0] - e_cur) / dT, 0.5 * self.cv_base)
            step = np.minimum(np.maximum(res / cv, -0.5 * T), 0.8 * T)
            T = np.maximum(T - step, 20.0)
        return T

    def thermo_from_rho_e(self, rho, e, T_guess=None):
        T = self.T_from_rho_e(rho, e, T_guess)
        Z, detaZ = self.Z_and_detaZ(rho)
        T_max = float(T.max()) if np.ndim(T) else float(T)
        if self.is_simple or T_max < 345.0:
            p = rho * self.R_spec * T * Z
            c2 = self.R_spec * T * (detaZ + (self.gamma0 - 1.0) * Z * Z)
            c = np.sqrt(np.maximum(c2, 1.0))
            return T, p, c, np.full_like(T, self.cv_base), c2 * rho / np.maximum(p * Z, 1e-6)
        e_cur, nf = self._e_and_nf(rho, T)
        p = nf * rho * self.R_spec * T * Z
        dT = np.maximum(1e-4 * T, 0.1)
        e_p, nf_p_T = self._e_and_nf(rho, T + dT)
        p_p = nf_p_T * rho * self.R_spec * (T + dT) * Z
        cv = np.maximum((e_p - e_cur) / dT, self.cv_base)
        dp_dT = (p_p - p) / dT
        if T_max > 1500.0:
            drho = np.maximum(1e-4 * rho, 1e-9)
            _, _, _, nf_p, _ = self._dissoc_ion(rho + drho, T)
            dp_drho = nf * self.R_spec * T * detaZ + ((nf_p - nf) / drho) * rho * self.R_spec * T * Z
        else:
            dp_drho = self.R_spec * T * detaZ
        c2 = dp_drho + (T / (rho * rho * cv)) * (dp_dT * dp_dT)
        c = np.sqrt(np.maximum(c2, 1.0))
        return T, p, c, cv, c2 * rho / np.maximum(p * Z, 1e-6)

    def transport(self, rho, T):
        T_safe = np.maximum(T, 30.0)
        ratio = (T_safe / 300.0) ** self.s_visc
        mu = self.mu0 * ratio
        kappa = self.kappa0 * ratio
        if self.enskog:
            eta = np.clip(0.25 * self.b * rho, 0.0, 0.68)
            g_cs = (1.0 - 0.5 * eta) / ((1.0 - eta) ** 3)
            brho = self.b * rho
            mu = mu * (1.0 / g_cs + 0.8 * brho + 0.761 * g_cs * brho * brho)
            kappa = kappa * (1.0 / g_cs + 1.2 * brho + 0.755 * g_cs * brho * brho)
        if self.ionization and float(np.max(T_safe)) > 5000.0:
            _, _, alpha_i, _, alpha_i2 = self._dissoc_ion(rho, T_safe)
            n_tot0 = np.maximum(rho * N_A / self.M_mix, 1e10)
            n_e = alpha_i * n_tot0
            lam_D = 69.0 * np.sqrt(T_safe / np.maximum(n_e, 1e10))
            Lambda = 12.0 * np.pi * np.maximum(n_e, 1e10) * (lam_D ** 3)
            lnL = np.maximum(2.0, 0.5 * np.log(1.0 + Lambda * Lambda))
            Z_bar = np.where(alpha_i > 1e-6, (alpha_i + alpha_i2) / np.maximum(alpha_i, 1e-6), 1.0)
            kappa_sp = 1.84e-10 * (T_safe ** 2.5) / (Z_bar * lnL)
            sigma_ei = 2.9e-10 * lnL / (T_safe * T_safe)
            alpha_neut = np.maximum(1.0 - (alpha_i - alpha_i2), 0.0)
            blend = 1.0 + (alpha_neut / np.maximum(alpha_i, 1e-30)) * (1.0e-19 / np.maximum(sigma_ei, 1e-30))
            kappa = kappa + np.where(alpha_i > 1e-8, kappa_sp / blend, 0.0)
        return mu, kappa


def minmod(a, b):
    return 0.5 * (np.sign(a) + np.sign(b)) * np.minimum(np.abs(a), np.abs(b))


# =============================================================================
# 3. GILMORE / KELLER-MIKSIS LIQUID DYNAMICS & ALE HLLC COMPRESSIBLE NS SOLVER
# =============================================================================
def find_Rmax_state(Rn, Pa, nu_a, T_w=293.15, gamma_init=1.6667, h_ratio=8.86, liquid_model="gilmore"):
    wp = water_props(T_w)
    P0, rho0, mu_l, sigma_s, pv = wp["P0"], wp["rho0"], wp["mu_l"], wp["sigma_s"], wp["pv"]
    n_t, B_t, c0 = wp["n_tait"], wp["B_tait"], wp["c0"]
    omega = 2.0 * np.pi * nu_a
    T_ac = 1.0 / nu_a
    h = Rn / h_ratio if h_ratio > 0 else 0.0
    pg0 = P0 + 2.0 * sigma_s / Rn - pv

    def rhs(t, y):
        R, U = y
        R = max(R, h * 1.0005 + 1e-11)
        vr = (Rn**3 - h**3) / (R**3 - h**3)
        if R >= Rn:
            pg = pg0 * vr
            dpg_dR = -3.0 * pg0 * vr * (R**2) / (R**3 - h**3)
        else:
            pg = pg0 * (vr ** gamma_init)
            dpg_dR = -3.0 * gamma_init * pg0 * (vr ** gamma_init) * (R**2) / (R**3 - h**3)
        p_inf = P0 - Pa * np.sin(omega * t)
        dp_inf_dt = -Pa * omega * np.cos(omega * t)
        p_L = pg + pv - 2.0 * sigma_s / R - 4.0 * mu_l * U / R
        rL = max((p_L + B_t) / (P0 + B_t), 1e-6)
        rinf = max((p_inf + B_t) / (P0 + B_t), 1e-6)
        H = (n_t / (n_t - 1.0)) * ((P0 + B_t) / rho0) * (rL ** ((n_t - 1.0) / n_t) - rinf ** ((n_t - 1.0) / n_t))
        C = np.sqrt(max(c0**2 * rL ** ((n_t - 1.0) / n_t), 1.0))
        rho_L = rho0 * (rL ** (1.0 / n_t))
        rho_inf = rho0 * (rinf ** (1.0 / n_t))
        dpL_exp = (dpg_dR + 2.0 * sigma_s / (R**2) + 4.0 * mu_l * U / (R**2)) * U
        dH_exp = dpL_exp / rho_L - dp_inf_dt / rho_inf
        lhs = (1.0 - U / C) * R + (1.0 - U / C) * (4.0 * mu_l / (rho_L * C))
        rhs_v = (1.0 + U / C) * H + (1.0 - U / C) * (R / C) * dH_exp - 1.5 * (1.0 - U / (3.0 * C)) * U * U
        return [U, rhs_v / lhs]

    sol = solve_ivp(rhs, [0.0, 2.3 * T_ac], [Rn, 0.0], method="RK45", rtol=1e-8, atol=1e-11, max_step=T_ac / 400.0)
    mask = (sol.t >= T_ac) & (sol.t <= 2.15 * T_ac)
    ts, Rs, Us = sol.t[mask], sol.y[0, mask], sol.y[1, mask]
    i_max = int(np.argmax(Rs))
    t_max, R_max = ts[i_max], Rs[i_max]
    for j in range(max(0, i_max - 2), min(len(ts) - 1, i_max + 2)):
        if Us[j] >= 0.0 and Us[j + 1] <= 0.0 and Us[j] != Us[j + 1]:
            t_max = ts[j] + (Us[j] / (Us[j] - Us[j + 1])) * (ts[j + 1] - ts[j])
            R_max = max(Rs[j], Rs[j + 1])
            break
    return dict(t_max=float(t_max), R_max=float(R_max))


def liquid_accel(R, U, pw, dpw_dt, t, Pa, omega, wp, liquid_model="gilmore"):
    P0, rho0, mu_l, sigma_s = wp["P0"], wp["rho0"], wp["mu_l"], wp["sigma_s"]
    n_t, B_t, c0 = wp["n_tait"], wp["B_tait"], wp["c0"]
    p_inf = P0 - Pa * np.sin(omega * t)
    dp_inf_dt = -Pa * omega * np.cos(omega * t)
    p_L = pw - 2.0 * sigma_s / R - 4.0 * mu_l * U / R
    if liquid_model == "gilmore":
        rL = max((p_L + B_t) / (P0 + B_t), 1e-6)
        rinf = max((p_inf + B_t) / (P0 + B_t), 1e-6)
        H = (n_t / (n_t - 1.0)) * ((P0 + B_t) / rho0) * (rL ** ((n_t - 1.0) / n_t) - rinf ** ((n_t - 1.0) / n_t))
        C = np.sqrt(max(c0**2 * rL ** ((n_t - 1.0) / n_t), 1.0))
        rho_L = rho0 * (rL ** (1.0 / n_t))
        rho_inf = rho0 * (rinf ** (1.0 / n_t))
        dpL_exp = dpw_dt + (2.0 * sigma_s / (R**2) + 4.0 * mu_l * U / (R**2)) * U
        dH_exp = dpL_exp / rho_L - dp_inf_dt / rho_inf
        lhs = (1.0 - U / C) * R + (1.0 - U / C) * (4.0 * mu_l / (rho_L * C))
        rhs_v = (1.0 + U / C) * H + (1.0 - U / C) * (R / C) * dH_exp - 1.5 * (1.0 - U / (3.0 * C)) * U * U
        return rhs_v / lhs, p_L, H, C, rho_L
    dpL_exp = dpw_dt + (2.0 * sigma_s / (R**2) + 4.0 * mu_l * U / (R**2)) * U
    lhs = (1.0 - U / c0) * R + (4.0 * mu_l / (rho0 * c0))
    rhs_v = (1.0 + U / c0) * (p_L - p_inf) / rho0 + (R / (rho0 * c0)) * (dpL_exp - dp_inf_dt) - 1.5 * (1.0 - U / (3.0 * c0)) * U * U
    return rhs_v / lhs, p_L, (p_L - p_inf) / rho0, c0, rho0


def hllc_ale_flux(rhoL, uL, pL, eL, cL, rhoR, uR, pR, eR, cR, w):
    EL = rhoL * (eL + 0.5 * uL * uL)
    ER = rhoR * (eR + 0.5 * uR * uR)
    SL = np.minimum(uL - cL, uR - cR)
    SR = np.maximum(uL + cL, uR + cR)
    denom = rhoL * (SL - uL) - rhoR * (SR - uR)
    denom = np.where(np.abs(denom) < 1e-30, -1e-30, denom)
    Sstar = (pR - pL + rhoL * uL * (SL - uL) - rhoR * uR * (SR - uR)) / denom
    duL, duR = uL - w, uR - w
    FL_m, FL_u, FL_e = rhoL * duL, rhoL * uL * duL + pL, EL * duL + pL * uL
    FR_m, FR_u, FR_e = rhoR * duR, rhoR * uR * duR + pR, ER * duR + pR * uR
    dSL = np.where(np.abs(SL - Sstar) < 1e-30, -1e-30, SL - Sstar)
    dSR = np.where(np.abs(SR - Sstar) < 1e-30, 1e-30, SR - Sstar)
    rho_sL = rhoL * (SL - uL) / dSL
    rho_sR = rhoR * (SR - uR) / dSR
    dSuL = np.where(np.abs(SL - uL) < 1e-30, -1e-30, SL - uL)
    dSuR = np.where(np.abs(SR - uR) < 1e-30, 1e-30, SR - uR)
    E_sL = rho_sL * (EL / rhoL + (Sstar - uL) * (Sstar + pL / (rhoL * dSuL)))
    E_sR = rho_sR * (ER / rhoR + (Sstar - uR) * (Sstar + pR / (rhoR * dSuR)))
    FsL_m = FL_m + (SL - w) * (rho_sL - rhoL)
    FsL_u = FL_u + (SL - w) * (rho_sL * Sstar - rhoL * uL)
    FsL_e = FL_e + (SL - w) * (E_sL - EL)
    FsR_m = FR_m + (SR - w) * (rho_sR - rhoR)
    FsR_u = FR_u + (SR - w) * (rho_sR * Sstar - rhoR * uR)
    FsR_e = FR_e + (SR - w) * (E_sR - ER)
    Fm = np.where(w <= SL, FL_m, np.where(w <= Sstar, FsL_m, np.where(w <= SR, FsR_m, FR_m)))
    Fu = np.where(w <= SL, FL_u, np.where(w <= Sstar, FsL_u, np.where(w <= SR, FsR_u, FR_u)))
    Fe = np.where(w <= SL, FL_e, np.where(w <= Sstar, FsL_e, np.where(w <= SR, FsR_e, FR_e)))
    return Fm, Fu, Fe


def solve_homobaric_collapse(
    Rn, Pa, nu_a, T_w, species="Ar", chi_v=0.15, chemistry=True, ionization=True,
    eos_type="carnahan_starling", s_visc_override=None, enskog=True, adiab_wall=False,
    N=100, liquid_model="gilmore", conjugate_liquid_T=True, t_rebound_extra=1.5e-9,
    snapshot_radii=None, R_start_override=None, t_start_override=None, stop_at_Mach=None,
    save_handoff_Mach=None,
):
    eos = GasEOS(species, chi_v, chemistry, ionization, eos_type, None, s_visc_override, enskog)
    wp = water_props(T_w)
    P0, sigma_s, omega = wp["P0"], wp["sigma_s"], 2.0 * np.pi * nu_a
    pg_eq = P0 + 2.0 * sigma_s / Rn
    rho_eq = float(eos.rho_from_p_T(pg_eq, T_w))
    M_gas_exact = (4.0 * np.pi / 3.0) * (Rn**3) * rho_eq

    if R_start_override is not None and t_start_override is not None:
        R, t = float(R_start_override), float(t_start_override)
    else:
        ref = find_Rmax_state(Rn, Pa, nu_a, T_w, eos.gamma0, (1.0 / (eos.b * rho_eq)) ** (1.0 / 3.0), liquid_model)
        R, t = ref["R_max"], ref["t_max"]
    U_w = 0.0
    xi_f0 = np.linspace(0.0, 1.0, N + 1)
    m_i = M_gas_exact * (xi_f0[1:]**3 - xi_f0[:-1]**3)
    T = np.full(N, T_w)
    rho = np.full(N, M_gas_exact / ((4.0 * np.pi / 3.0) * R**3))
    p = float(eos.p_from_rho_T(rho[0], T[0]))

    def solve_p_from_R_T(R_val, T_vec, p_guess, rho_prev=None):
        V_target = (4.0 * np.pi / 3.0) * (R_val**3)
        if eos.eos_type != "carnahan_starling":
            V_free = V_target - eos.b * M_gas_exact
            if eos.is_simple:
                p_sol = eos.R_spec * float(np.sum(m_i * T_vec)) / V_free
                return p_sol, p_sol / (eos.R_spec * T_vec + eos.b * p_sol)
            p_cur = max(p_guess, 1.0)
            for _ in range(8):
                rho_cur = p_cur / (eos.R_spec * T_vec + eos.b * p_cur)
                _, _, _, nf, _ = eos._dissoc_ion(rho_cur, T_vec)
                p_next = eos.R_spec * float(np.sum(m_i * nf * T_vec)) / V_free
                if abs(p_next - p_cur) <= 1e-11 * max(p_cur, 1.0):
                    p_cur = p_next
                    break
                p_cur = 0.5 * (p_cur + p_next)
            return p_cur, p_cur / (nf * eos.R_spec * T_vec + eos.b * p_cur)
        p_cur = max(float(p_guess), 1.0)
        rho_cur = rho_prev
        for _ in range(10):
            if eos.is_simple:
                nf = 1.0
            else:
                rho_est = (M_gas_exact / V_target) * np.ones_like(T_vec) if rho_cur is None else rho_cur
                _, _, _, nf, _ = eos._dissoc_ion(rho_est, T_vec)
            rho_cur = eos.rho_from_p_T(p_cur, T_vec, n_factor=nf, rho_guess=rho_cur)
            V_cur = float(np.sum(m_i / rho_cur))
            if abs(V_cur - V_target) <= 1e-11 * V_target:
                break
            Z, detaZ = eos.Z_and_detaZ(rho_cur)
            dV_dlnp = -float(np.sum((m_i / rho_cur) * (Z / detaZ)))
            p_cur *= np.exp(np.clip(-(V_cur - V_target) / min(dV_dlnp, -1e-30), -1.5, 1.5))
        return p_cur, rho_cur

    p, rho = solve_p_from_R_T(R, T, p)
    e = eos.e_from_rho_T(rho, T)

    use_liq_T = (not adiab_wall) and conjugate_liquid_T
    N_l = 24 if use_liq_T else 0
    if use_liq_T:
        eta_f = np.linspace(0.0, 1.0, N_l + 1)
        y_f = 4.0e-6 * (np.exp(4.0 * eta_f) - 1.0) / (np.exp(4.0) - 1.0)
        y_c = 0.5 * (y_f[:-1] + y_f[1:])
        T_l = np.full(N_l, T_w)
    else:
        T_l = None

    ab_T = np.zeros((3, N + N_l))
    dp_dt_est = 0.0
    R_min_seen, t_Rmin, passed_min = R, t, False
    peak = dict(T_core=T_w, T_mass_avg=T_w, rho_core=float(rho[0]), p_core=p, profile_at_Tcore=None, profile_at_Rmin=None)
    snaps = {}
    snap_targets = sorted([float(x) for x in snapshot_radii], reverse=True) if snapshot_radii else []
    next_snap_idx = 0
    hist_t, hist_L = [], []
    stop_state = None
    R_floor = (M_gas_exact / (0.98 * eos.rho_max_safe * (4.0 * np.pi / 3.0))) ** (1.0 / 3.0)

    for step in range(200000):
        dt = min(0.0025 * R / max(abs(U_w), 1e-2), 2e-9)
        if R < 0.35 * Rn:
            dt = min(dt, 1e-11)
        if passed_min and (t - t_Rmin) >= t_rebound_extra:
            break
        V_i_old, p_old = m_i / rho, p
        a1, _, _, _, _ = liquid_accel(R, U_w, p_old, dp_dt_est, t, Pa, omega, wp, liquid_model)
        R1 = max(R + dt * U_w + 0.5 * dt * dt * a1, R_floor)
        U1 = U_w + dt * a1
        p1, rho1 = solve_p_from_R_T(R1, T, p_old, rho)
        T1 = T.copy()
        for _ in range(4):
            p_chk = p1
            e1 = np.maximum(e - 0.5 * (p_old + p1) * (m_i / rho1 - V_i_old) / m_i, 1.0)
            T1 = eos.T_from_rho_e(rho1, e1, T1)
            p1, rho1 = solve_p_from_R_T(R1, T1, p1, rho1)
            if abs(p1 - p_chk) <= 1e-7 * p1:
                break
        a2, _, _, _, _ = liquid_accel(R1, U1, p1, (p1 - p_old) / max(dt, 1e-18), t + dt, Pa, omega, wp, liquid_model)
        R_new = max(R + 0.5 * dt * (U_w + U1), R_floor)
        U_new = U_w + 0.5 * dt * (a1 + a2)
        p_new, rho_new = solve_p_from_R_T(R_new, T1, p1, rho1)
        T_new = T1.copy()
        for _ in range(4):
            p_chk = p_new
            e_new = np.maximum(e - 0.5 * (p_old + p_new) * (m_i / rho_new - V_i_old) / m_i, 1.0)
            T_new = eos.T_from_rho_e(rho_new, e_new, T_new)
            p_new, rho_new = solve_p_from_R_T(R_new, T_new, p_new, rho_new)
            if abs(p_new - p_chk) <= 1e-7 * p_new:
                break

        V_i_new = m_i / rho_new
        r_f = np.zeros(N + 1)
        r_f[1:] = (np.cumsum(V_i_new) / (4.0 * np.pi / 3.0)) ** (1.0 / 3.0)
        r_f[-1] = R_new
        r_c = 0.5 * (r_f[:-1] + r_f[1:])
        A_f = 4.0 * np.pi * (r_f**2)

        if not adiab_wall:
            cv_loc = eos.cv_from_rho_T(rho_new, T_new)
            _, kappa = eos.transport(rho_new, T_new)
            kappa_f = 2.0 * kappa[:-1] * kappa[1:] / np.maximum(kappa[:-1] + kappa[1:], 1e-30)
            G_gas = A_f[1:-1] * kappa_f / np.maximum(r_c[1:] - r_c[:-1], 1e-15)
            cap_g = m_i * cv_loc
            r_lf = R_new + y_f
            V_l = (4.0 * np.pi / 3.0) * (r_lf[1:]**3 - r_lf[:-1]**3)
            A_lf = 4.0 * np.pi * (r_lf**2)
            cap_l = wp["rho0"] * wp["cp_l"] * V_l
            G_iface = A_f[-1] / (max(R_new - r_c[-1], 1e-15) / kappa[-1] + y_c[0] / wp["kappa_l"])
            G_liq = A_lf[1:-1] * wp["kappa_l"] / (y_c[1:] - y_c[:-1])
            G_far = A_lf[-1] * wp["kappa_l"] / (y_f[-1] - y_c[-1])
            G_all = np.concatenate([G_gas, [G_iface], G_liq])
            cap_all = np.concatenate([cap_g, cap_l])
            ab_T.fill(0.0)
            diag = cap_all / dt
            diag[:-1] += G_all
            diag[1:] += G_all
            diag[-1] += G_far
            rhs_T = (cap_all / dt) * np.concatenate([T_new, T_l])
            rhs_T[-1] += G_far * T_w
            ab_T[0, 1:] = -G_all
            ab_T[1, :] = diag
            ab_T[2, :-1] = -G_all
            T_all_new = solve_banded((1, 1), ab_T, rhs_T, overwrite_ab=False, overwrite_b=True, check_finite=False)
            T_cond = np.maximum(T_all_new[:N], 20.0)
            T_l = np.maximum(T_all_new[N:], 20.0)
            q_int = G_gas * (T_cond[1:] - T_cond[:-1]) * dt
            q_wall = G_iface * (T_l[0] - T_cond[-1]) * dt
            dE_th = np.zeros(N)
            dE_th[:-1] += q_int
            dE_th[1:] -= q_int
            dE_th[-1] += q_wall
            p_fin, rho_fin = solve_p_from_R_T(R_new, T_cond, p_new, rho_new)
            T_fin = T_cond.copy()
            for _ in range(3):
                p_chk = p_fin
                e_fin = np.maximum(e_new + (dE_th - 0.5 * (p_new + p_fin) * (m_i / rho_fin - V_i_new)) / m_i, 1.0)
                T_fin = eos.T_from_rho_e(rho_fin, e_fin, T_fin)
                p_fin, rho_fin = solve_p_from_R_T(R_new, T_fin, p_fin, rho_fin)
                if abs(p_fin - p_chk) <= 1e-7 * p_fin:
                    break
            p_new, rho_new, e_new, T_new = p_fin, rho_fin, e_fin, T_fin
            V_i_new = m_i / rho_new
            r_f[1:] = (np.cumsum(V_i_new) / (4.0 * np.pi / 3.0)) ** (1.0 / 3.0)
            r_f[-1] = R_new
            r_c = 0.5 * (r_f[:-1] + r_f[1:])

        dp_dt_est = (p_new - p_old) / max(dt, 1e-18)
        R, U_w, p, rho, e, T = R_new, U_new, p_new, rho_new, e_new, T_new
        t += dt

        if (stop_at_Mach is not None or (save_handoff_Mach is not None and stop_state is None)) and U_w < 0.0:
            c_est = np.sqrt(eos.gamma0 * eos.R_spec * float(np.mean(T)))
            m_tgt = stop_at_Mach if stop_at_Mach is not None else save_handoff_Mach
            if abs(U_w) / max(c_est, 1.0) >= m_tgt:
                stop_state = dict(R=R, U_w=U_w, t=t, xi=r_c / R, rho=rho.copy(), T=T.copy(), T_l=T_l.copy() if T_l is not None else None)
                if stop_at_Mach is not None:
                    break

        T_mavg = float(np.sum(T * m_i) / M_gas_exact)
        if R < R_min_seen:
            R_min_seen, t_Rmin = R, t
            peak["profile_at_Rmin"] = dict(t=t, R=R, U_w=U_w, r=r_c.copy(), xi=r_c / R, rho=rho.copy(), T=T.copy())
        elif (not passed_min) and U_w > 0.0 and R > 1.02 * R_min_seen:
            passed_min = True
        if T[0] > peak["T_core"]:
            peak["T_core"] = float(T[0])
            peak["profile_at_Tcore"] = dict(t=t, R=R, U_w=U_w, r=r_c.copy(), xi=r_c / R, rho=rho.copy(), T=T.copy())
        if T_mavg > peak["T_mass_avg"]:
            peak["T_mass_avg"] = T_mavg
        if rho[0] > peak["rho_core"]:
            peak["rho_core"] = float(rho[0])
        if p > peak["p_core"]:
            peak["p_core"] = float(p)
        while (not passed_min) and next_snap_idx < len(snap_targets) and R <= snap_targets[next_snap_idx]:
            snaps[snap_targets[next_snap_idx]] = dict(t=t, R=R, U_w=U_w, r=r_c.copy(), xi=r_c / R, rho=rho.copy(), T=T.copy())
            next_snap_idx += 1
        if step % 3 == 0:
            n_a = rho * N_A / eos.M_mix
            if eos.ionization:
                _, _, alpha_i_d, _, _ = eos._dissoc_ion(rho, T)
            else:
                n_g = np.maximum((1.0 - eos.chi_v) * n_a, 1e10)
                rg = eos.g_ratio * eos.saha_prefac * (np.maximum(T, 300.0) ** 1.5) * np.exp(-np.minimum(eos.I_ion_K / np.maximum(T, 300.0), 200.0)) / n_g
                alpha_i_d = (1.0 - eos.chi_v) * (2.0 * rg / (rg + np.sqrt(rg * rg + 4.0 * rg) + 1e-30))
            n_e = alpha_i_d * n_a
            Ts = np.maximum(T, 300.0)
            L_brem = float(1.42e-40 * np.sum((n_e * n_e) * np.sqrt(Ts) * (np.exp(-20550.0 / Ts) - np.exp(-71950.0 / Ts)) * V_i_new))
            hist_t.append(t)
            hist_L.append(L_brem)

    E_rad = float(np.trapezoid(hist_L, hist_t)) if len(hist_t) > 5 else 0.0
    return dict(eos=eos, wp=wp, R_min=R_min_seen, peak=peak, E_rad=E_rad, snaps=snaps, stop_state=stop_state)


def solve_bubble_collapse(
    Rn, Pa, nu_a, T_w, species="Ar", chi_v=0.15, chemistry=True, ionization=True,
    eos_type="carnahan_starling", s_visc_override=None, enskog=True, mode="ns_full",
    N=100, liquid_model="gilmore", conjugate_liquid_T=True, cfl=0.35,
    t_rebound_extra=1.5e-9, snapshot_radii=None, R_start_override=None,
    t_start_override=None, init_state=None, branch_R=None, handoff_Mach=0.06,
    handoff_state=None,
):
    eos = GasEOS(species, chi_v, chemistry, ionization, eos_type, None, s_visc_override, enskog)
    wp = water_props(T_w)
    P0, sigma_s, omega = wp["P0"], wp["sigma_s"], 2.0 * np.pi * nu_a
    pg_eq = P0 + 2.0 * sigma_s / Rn
    rho_eq = float(eos.rho_from_p_T(pg_eq, T_w))
    M_gas_exact = (4.0 * np.pi / 3.0) * (Rn**3) * rho_eq

    if R_start_override is not None and t_start_override is not None:
        R, t = float(R_start_override), float(t_start_override)
    else:
        ref = find_Rmax_state(Rn, Pa, nu_a, T_w, eos.gamma0, (1.0 / (eos.b * rho_eq)) ** (1.0 / 3.0), liquid_model)
        R, t = ref["R_max"], ref["t_max"]
    U_w = 0.0

    xi_f = np.linspace(0.0, 1.0, N + 1)
    xi_c = 0.5 * (xi_f[:-1] + xi_f[1:])
    dxi = xi_f[1:] - xi_f[:-1]
    vol_unit = (4.0 * np.pi / 3.0) * (xi_f[1:]**3 - xi_f[:-1]**3)
    area_unit = 4.0 * np.pi * (xi_f**2)

    if init_state is None and (handoff_state is not None or (handoff_Mach > 0.0 and mode in ("ns_full", "conductive"))):
        if handoff_state is not None:
            hs = handoff_state
        else:
            ho = solve_homobaric_collapse(
                Rn, Pa, nu_a, T_w, species, chi_v, chemistry, ionization, eos_type,
                s_visc_override, enskog, False, N, liquid_model, conjugate_liquid_T,
                R_start_override=R, t_start_override=t, stop_at_Mach=handoff_Mach,
            )
            hs = ho["stop_state"]
        R, U_w, t = float(hs["R"]), float(hs["U_w"]), float(hs["t"])
        rho = np.interp(xi_c, hs["xi"], hs["rho"])
        rho *= M_gas_exact / float(np.sum(rho * vol_unit * (R**3)))
        T = np.interp(xi_c, hs["xi"], hs["T"])
        u = xi_c * U_w
        e = eos.e_from_rho_T(rho, T)
        if np.ndim(e) == 0:
            e = np.full(N, float(e))
        init_T_l = hs.get("T_l")
    elif init_state is not None:
        R, U_w, t = float(init_state["R"]), float(init_state["U_w"]), float(init_state["t"])
        rho, u, T, e = init_state["rho"].copy(), init_state["u"].copy(), init_state["T"].copy(), init_state["e"].copy()
        M_gas_exact = float(np.sum(rho * vol_unit * (R**3)))
        init_T_l = init_state.get("T_l")
    else:
        rho = np.full(N, M_gas_exact / ((4.0 * np.pi / 3.0) * R**3))
        u = np.zeros(N)
        T = np.full(N, T_w)
        e = eos.e_from_rho_T(rho, T)
        if np.ndim(e) == 0:
            e = np.full(N, float(e))
        init_T_l = None

    use_visc = mode in ("viscous", "ns_adiab_wall", "ns_full")
    use_cond = mode in ("conductive", "ns_adiab_wall", "ns_full")
    adiab_wall = mode in ("euler", "viscous", "ns_adiab_wall")
    use_liq_T = use_cond and (not adiab_wall) and conjugate_liquid_T

    N_l = 24 if use_liq_T else 0
    if use_liq_T:
        eta_f = np.linspace(0.0, 1.0, N_l + 1)
        y_f = 4.0e-6 * (np.exp(4.0 * eta_f) - 1.0) / (np.exp(4.0) - 1.0)
        y_c = 0.5 * (y_f[:-1] + y_f[1:])
        T_l = init_T_l.copy() if init_T_l is not None else np.full(N_l, T_w)
    else:
        T_l = None

    T, p, c, cv, g_eff = eos.thermo_from_rho_e(rho, e, T)
    pw_prev, dpw_dt_filt = float(p[-1]), 0.0
    E_init_tot = float(np.sum(rho * (e + 0.5 * u * u) * vol_unit * (R**3)))
    W_pv_cum = W_visc_cum = Q_wall_cum = 0.0
    R_min_seen, t_Rmin, passed_min, U_max_inward = R, t, False, 0.0

    peak = dict(
        T_core=float(T[0]), T_mass_avg=float(T[0]), rho_core=float(rho[0]),
        p_core=float(p[0]), p_wall=float(p[-1]), M_gas_max=0.0,
        S_kin_max=0.0, Re_ac_focus=0.0, max_dp_dr_norm=0.0, max_shock_jump_p=1.0,
        profile_at_Tcore=None, profile_at_Rmin=None,
    )
    snaps = {}
    snap_targets = sorted([float(x) for x in snapshot_radii], reverse=True) if snapshot_radii else []
    next_snap_idx = 0
    branch_state_saved = None
    hist = {k: [] for k in ["t", "R", "U_w", "rho_avg", "p_core", "p_wall", "p_L", "H_liq", "L_brem"]}
    ab_v = np.zeros((3, N))
    ab_T = np.zeros((3, N + N_l))

    def compute_hyperbolic_rhs(rho_s, u_s, e_s, T_s, R_s, U_s, R_new, dt_s, pre_thermo=None):
        if pre_thermo is not None:
            T_loc, p_loc, c_loc = pre_thermo
        else:
            T_loc, p_loc, c_loc, _, _ = eos.thermo_from_rho_e(rho_s, e_s, T_s)
        rho_ext = np.empty(N + 2); rho_ext[1:-1] = rho_s; rho_ext[0] = rho_s[0]; rho_ext[-1] = rho_s[-1]
        u_ext = np.empty(N + 2); u_ext[1:-1] = u_s; u_ext[0] = -u_s[0]; u_ext[-1] = 2.0 * U_s - u_s[-1]
        p_ext = np.empty(N + 2); p_ext[1:-1] = p_loc; p_ext[0] = p_loc[0]; p_ext[-1] = p_loc[-1]
        drho = minmod(rho_ext[1:-1] - rho_ext[:-2], rho_ext[2:] - rho_ext[1:-1])
        du = minmod(u_ext[1:-1] - u_ext[:-2], u_ext[2:] - u_ext[1:-1])
        dp = minmod(p_ext[1:-1] - p_ext[:-2], p_ext[2:] - p_ext[1:-1])

        rho_cap = eos.rho_max_safe
        rhoL_int = np.clip(rho_s[:-1] + 0.5 * drho[:-1], 1e-12, rho_cap)
        rhoR_int = np.clip(rho_s[1:] - 0.5 * drho[1:], 1e-12, rho_cap)
        uL_int, uR_int = u_s[:-1] + 0.5 * du[:-1], u_s[1:] - 0.5 * du[1:]

        if eos.is_simple:
            pL_int = np.maximum(p_loc[:-1] + 0.5 * dp[:-1], 1e-6)
            pR_int = np.maximum(p_loc[1:] - 0.5 * dp[1:], 1e-6)
            ZL, detaZL = eos.Z_and_detaZ(rhoL_int)
            ZR, detaZR = eos.Z_and_detaZ(rhoR_int)
            TL_int = pL_int / (rhoL_int * eos.R_spec * ZL)
            TR_int = pR_int / (rhoR_int * eos.R_spec * ZR)
            eL_int, eR_int = eos.cv_base * TL_int, eos.cv_base * TR_int
            cL_int = np.sqrt(np.maximum(eos.R_spec * TL_int * (detaZL + (eos.gamma0 - 1.0) * ZL * ZL), 1.0))
            cR_int = np.sqrt(np.maximum(eos.R_spec * TR_int * (detaZR + (eos.gamma0 - 1.0) * ZR * ZR), 1.0))
        else:
            T_ext = np.empty(N + 2); T_ext[1:-1] = T_loc; T_ext[0] = T_loc[0]; T_ext[-1] = T_loc[-1]
            dT_sl = minmod(T_ext[1:-1] - T_ext[:-2], T_ext[2:] - T_ext[1:-1])
            TL_int = np.maximum(T_loc[:-1] + 0.5 * dT_sl[:-1], 20.0)
            TR_int = np.maximum(T_loc[1:] - 0.5 * dT_sl[1:], 20.0)
            pL_int, eL_int = eos.p_e_from_rho_T(rhoL_int, TL_int)
            pR_int, eR_int = eos.p_e_from_rho_T(rhoR_int, TR_int)
            ZL, detaZL = eos.Z_and_detaZ(rhoL_int)
            ZR, detaZR = eos.Z_and_detaZ(rhoR_int)
            Zc, detaZc = eos.Z_and_detaZ(rho_s)
            fL = (detaZL / np.maximum(ZL, 1.0)) / np.maximum(detaZc[:-1] / np.maximum(Zc[:-1], 1.0), 1.0)
            fR = (detaZR / np.maximum(ZR, 1.0)) / np.maximum(detaZc[1:] / np.maximum(Zc[1:], 1.0), 1.0)
            cL_int = np.sqrt(np.maximum(c_loc[:-1]**2 * (pL_int / p_loc[:-1]) * (rho_s[:-1] / rhoL_int) * fL, 1.0))
            cR_int = np.sqrt(np.maximum(c_loc[1:]**2 * (pR_int / p_loc[1:]) * (rho_s[1:] / rhoR_int) * fR, 1.0))

        A_eff = (4.0 * np.pi / 3.0) * (xi_f**2) * (R_new**2 + R_new * R_s + R_s**2)
        w_eff = xi_f * ((R_new - R_s) / dt_s)
        Fm_int, Fu_int, Fe_int = hllc_ale_flux(rhoL_int, uL_int, pL_int, eL_int, cL_int, rhoR_int, uR_int, pR_int, eR_int, cR_int, w_eff[1:-1])

        w_wall = w_eff[-1]
        rhoL_w = min(max(rho_s[-1] + 0.5 * drho[-1], 1e-12), rho_cap)
        uL_w = u_s[-1] + 0.5 * du[-1]
        pL_w = max(p_loc[-1] + 0.5 * dp[-1], 1e-6)
        Zw, detaZw = eos.Z_and_detaZ(rhoL_w)
        if eos.is_simple:
            Tw_f = pL_w / (rhoL_w * eos.R_spec * Zw)
            cL_w = (max(eos.R_spec * Tw_f * (detaZw + (eos.gamma0 - 1.0) * Zw * Zw), 1.0)) ** 0.5
        else:
            Zc_w, detaZc_w = eos.Z_and_detaZ(rho_s[-1])
            fW = (detaZw / max(Zw, 1.0)) / max(detaZc_w / max(Zc_w, 1.0), 1.0)
            cL_w = float(c_loc[-1]) * (max((pL_w / p_loc[-1]) * (rho_s[-1] / rhoL_w) * fW, 0.01)) ** 0.5
        du_w = uL_w - w_wall
        pw_star = max(pL_w + rhoL_w * du_w * (cL_w + du_w + abs(du_w)), 1e-6)

        AFm, AFu, AFe = np.zeros(N + 1), np.zeros(N + 1), np.zeros(N + 1)
        AFm[1:-1] = A_eff[1:-1] * Fm_int
        AFu[1:-1] = A_eff[1:-1] * Fu_int
        AFe[1:-1] = A_eff[1:-1] * Fe_int
        AFu[-1] = A_eff[-1] * pw_star
        AFe[-1] = A_eff[-1] * pw_star * w_wall

        dM = -dt_s * (AFm[1:] - AFm[:-1])
        dMom = -dt_s * (AFu[1:] - AFu[:-1]) + dt_s * p_loc * (A_eff[1:] - A_eff[:-1])
        dE = -dt_s * (AFe[1:] - AFe[:-1])
        return dM, dMom, dE, pw_star, A_eff[-1] * pw_star * w_wall * dt_s

    def implicit_viscous_step(rho_s, u_s, e_s, T_s, R_s, U_s, dt_s):
        r_c, r_f, V = xi_c * R_s, xi_f * R_s, vol_unit * (R_s**3)
        mu, _ = eos.transport(rho_s, T_s)
        mu_f = 2.0 * mu[:-1] * mu[1:] / np.maximum(mu[:-1] + mu[1:], 1e-30)
        C_int = (16.0 * np.pi / 3.0) * mu_f * (r_f[1:-1]**4) / (r_c[1:] - r_c[:-1])
        C_wall = (16.0 * np.pi / 3.0) * mu[-1] * (R_s**4) / (R_s - r_c[-1])
        I_i = rho_s * (r_c**2) * V
        v_old, v_w = u_s / r_c, U_s / R_s
        ab_v.fill(0.0)
        diag = I_i / dt_s
        diag[:-1] += C_int
        diag[1:] += C_int
        diag[-1] += C_wall
        ab_v[0, 1:] = -C_int
        ab_v[1, :] = diag
        ab_v[2, :-1] = -C_int
        rhs = (I_i / dt_s) * v_old
        rhs[-1] += C_wall * v_w
        v_new = solve_banded((1, 1), ab_v, rhs, overwrite_ab=False, overwrite_b=True, check_finite=False)
        u_new = v_new * r_c
        Q_int = dt_s * C_int * ((v_new[1:] - v_new[:-1]) ** 2)
        Q_wall = dt_s * C_wall * ((v_w - v_new[-1]) ** 2)
        d_int_E = 0.5 * rho_s * V * ((u_new - u_s) ** 2)
        d_int_E[:-1] += 0.5 * Q_int
        d_int_E[1:] += 0.5 * Q_int
        d_int_E[-1] += Q_wall
        return u_new, e_s + d_int_E / (rho_s * V), dt_s * C_wall * (v_w - v_new[-1]) * v_w

    def implicit_thermal_step(rho_s, e_s, T_s, T_l_s, R_s, dt_s):
        r_c, V, A_f = xi_c * R_s, vol_unit * (R_s**3), area_unit * (R_s**2)
        cv_loc = eos.cv_from_rho_T(rho_s, T_s)
        _, kappa = eos.transport(rho_s, T_s)
        kappa_f = 2.0 * kappa[:-1] * kappa[1:] / np.maximum(kappa[:-1] + kappa[1:], 1e-30)
        G_gas = A_f[1:-1] * kappa_f / (r_c[1:] - r_c[:-1])
        cap_g = rho_s * cv_loc * V
        if not use_liq_T:
            ab_g = np.zeros((3, N))
            diag = cap_g / dt_s
            diag[:-1] += G_gas
            diag[1:] += G_gas
            rhs = (cap_g / dt_s) * T_s
            G_wall = A_f[-1] * kappa[-1] / (R_s - r_c[-1]) if (not adiab_wall) else 0.0
            diag[-1] += G_wall
            rhs[-1] += G_wall * T_w
            ab_g[0, 1:] = -G_gas
            ab_g[1, :] = diag
            ab_g[2, :-1] = -G_gas
            T_new = np.maximum(solve_banded((1, 1), ab_g, rhs, overwrite_ab=True, overwrite_b=True, check_finite=False), 20.0)
            q_int = G_gas * (T_new[1:] - T_new[:-1]) * dt_s
            q_wall = G_wall * (T_w - T_new[-1]) * dt_s if (not adiab_wall) else 0.0
            dE_th = np.zeros(N); dE_th[:-1] += q_int; dE_th[1:] -= q_int; dE_th[-1] += q_wall
            return np.maximum(e_s + dE_th / (rho_s * V), 1.0), T_new, T_l_s, q_wall
        r_lf = R_s + y_f
        V_l = (4.0 * np.pi / 3.0) * (r_lf[1:]**3 - r_lf[:-1]**3)
        A_lf = 4.0 * np.pi * (r_lf**2)
        cap_l = wp["rho0"] * wp["cp_l"] * V_l
        G_iface = A_f[-1] / ((R_s - r_c[-1]) / kappa[-1] + y_c[0] / wp["kappa_l"])
        G_liq = A_lf[1:-1] * wp["kappa_l"] / (y_c[1:] - y_c[:-1])
        G_far = A_lf[-1] * wp["kappa_l"] / (y_f[-1] - y_c[-1])
        G_all = np.concatenate([G_gas, [G_iface], G_liq])
        cap_all = np.concatenate([cap_g, cap_l])
        ab_T.fill(0.0)
        diag = cap_all / dt_s
        diag[:-1] += G_all
        diag[1:] += G_all
        diag[-1] += G_far
        rhs = (cap_all / dt_s) * np.concatenate([T_s, T_l_s])
        rhs[-1] += G_far * T_w
        ab_T[0, 1:] = -G_all
        ab_T[1, :] = diag
        ab_T[2, :-1] = -G_all
        T_all_new = solve_banded((1, 1), ab_T, rhs, overwrite_ab=False, overwrite_b=True, check_finite=False)
        T_new = np.maximum(T_all_new[:N], 20.0)
        T_l_new = np.maximum(T_all_new[N:], 20.0)
        q_int = G_gas * (T_new[1:] - T_new[:-1]) * dt_s
        q_wall = G_iface * (T_l_new[0] - T_new[-1]) * dt_s
        dE_th = np.zeros(N); dE_th[:-1] += q_int; dE_th[1:] -= q_int; dE_th[-1] += q_wall
        return np.maximum(e_s + dE_th / (rho_s * V), 1.0), T_new, T_l_new, q_wall

    step = 0
    dxi_min = float(dxi.min())
    while step < 300000:
        max_wave = float((np.abs(u - xi_c * U_w) + c).max())
        dt = min(cfl * dxi_min * R / max(max_wave, 1.0), 0.005 * R / max(abs(U_w), 1e-3), 2e-9)
        if passed_min and (t - t_Rmin) >= t_rebound_extra:
            break
        accepted = False
        pre_th = (T, p, c)
        for _ in range(8):
            V_tot0 = (4.0 * np.pi / 3.0) * (R**3)
            a1, _, _, _, _ = liquid_accel(R, U_w, pw_prev, dpw_dt_filt, t, Pa, omega, wp, liquid_model)
            V_tot1 = max(V_tot0 + dt * (4.0 * np.pi * R * R * U_w), (4.0 * np.pi / 3.0) * 1e-27)
            R1 = (V_tot1 / (4.0 * np.pi / 3.0)) ** (1.0 / 3.0)
            U1 = U_w + dt * a1
            dM1, dMom1, dE1, pw1, Wpv1 = compute_hyperbolic_rhs(rho, u, e, T, R, U_w, R1, dt, pre_th)
            V0, V1 = vol_unit * (R**3), vol_unit * (R1**3)
            M0, Mom0, Etot0 = rho * V0, rho * u * V0, rho * (e + 0.5 * u * u) * V0
            M1, Mom1, Etot1 = M0 + dM1, Mom0 + dMom1, Etot0 + dE1
            rho1 = M1 / V1
            if np.any(rho1 <= 0.0) or np.any(rho1 >= eos.rho_max_safe):
                dt *= 0.4; continue
            u1 = Mom1 / M1
            e1 = Etot1 / M1 - 0.5 * u1 * u1
            if np.any(e1 <= 1.0):
                dt *= 0.4; continue

            a2, _, _, _, _ = liquid_accel(R1, U1, pw1, (pw1 - pw_prev) / max(dt, 1e-18), t + dt, Pa, omega, wp, liquid_model)
            V_tot2 = max(V_tot1 + dt * (4.0 * np.pi * R1 * R1 * U1), (4.0 * np.pi / 3.0) * 1e-27)
            R2 = (V_tot2 / (4.0 * np.pi / 3.0)) ** (1.0 / 3.0)
            U2 = U1 + dt * a2
            dM2, dMom2, dE2, pw2, Wpv2 = compute_hyperbolic_rhs(rho1, u1, e1, T, R1, U1, R2, dt)
            R_avg = (0.5 * (V_tot0 + V_tot2) / (4.0 * np.pi / 3.0)) ** (1.0 / 3.0)
            U_new = 0.5 * (U_w + U2)
            M_new = 0.5 * (M0 + M1 + dM2)
            Mom_new = 0.5 * (Mom0 + Mom1 + dMom2)
            Etot_new = 0.5 * (Etot0 + Etot1 + dE2)
            rho_new = M_new / (vol_unit * (R_avg**3))
            if np.any(rho_new <= 0.0) or np.any(rho_new >= eos.rho_max_safe):
                dt *= 0.4; continue
            u_new = Mom_new / M_new
            e_new = Etot_new / M_new - 0.5 * u_new * u_new
            if np.any(e_new <= 1.0):
                dt *= 0.4; continue
            accepted = True
            break
        if not accepted:
            raise RuntimeError(f"Positivity failure at R={R:.3e}, max(b*rho)={np.max(eos.b*rho):.4f}")

        W_pv_cum += -0.5 * (Wpv1 + Wpv2)
        pw_new = 0.5 * (pw1 + pw2)
        dpw_dt_filt = 0.5 * dpw_dt_filt + 0.5 * ((pw_new - pw_prev) / max(dt, 1e-18))
        pw_prev, R, U_w = pw_new, R_avg, U_new
        t += dt
        rho, u, e = rho_new, u_new, e_new
        if use_visc or use_cond:
            T = eos.T_from_rho_e(rho, e, T)
        if use_visc:
            u, e, W_vs = implicit_viscous_step(rho, u, e, T, R, U_w, dt)
            W_visc_cum += W_vs
            if use_cond:
                T = eos.T_from_rho_e(rho, e, T)
        if use_cond:
            e, T, T_l, Q_ws = implicit_thermal_step(rho, e, T, T_l, R, dt)
            Q_wall_cum += Q_ws
        step += 1

        T, p, c, cv, g_eff = eos.thermo_from_rho_e(rho, e, T)
        V_cur = vol_unit * (R**3)
        V_tot = (4.0 * np.pi / 3.0) * (R**3)
        M_tot = float(np.sum(rho * V_cur))
        T_mavg = float(np.sum(T * rho * V_cur) / M_tot)
        p_avg = float(np.sum(p * V_cur) / V_tot)
        c_avg = float(np.sum(c * V_cur) / V_tot)
        M_wall = abs(U_w) / max(c_avg, 1.0)
        dr_mid = (xi_c[1:] - xi_c[:-1]) * R
        dp_dr_norm = float(np.max(np.abs(p[1:] - p[:-1]) / dr_mid) * (R / max(p_avg, 1.0)))
        p_jump = float(np.max(np.maximum(p[3:], p[:-3]) / np.maximum(np.minimum(p[3:], p[:-3]), 1.0)))

        if -U_w > U_max_inward:
            U_max_inward = float(-U_w)
        if M_wall > peak["M_gas_max"]:
            peak["M_gas_max"] = float(M_wall)
            mu_l_loc, kap_loc = eos.transport(rho, T)
            D_ac = (4.0 / 3.0) * mu_l_loc / rho + np.maximum(g_eff - 1.0, 0.05) / np.maximum(g_eff, 1.05) * kap_loc / np.maximum(rho * cv, 1e-12)
            peak["Re_ac_focus"] = float(c_avg * R / max(float(np.sum(D_ac * V_cur) / V_tot), 1e-15))
        if U_w < 0.0 and R < 2.5 * Rn:
            c_in = float(np.mean(c[xi_c < 0.25]))
            c_out = float(np.mean(c[xi_c > 0.70]))
            S_kin_cur = (abs(U_w) + c_out) / max(c_in, 1.0)
            if S_kin_cur > peak["S_kin_max"]:
                peak["S_kin_max"] = float(S_kin_cur)
        if R < R_min_seen:
            R_min_seen, t_Rmin = R, t
            peak["profile_at_Rmin"] = dict(t=t, R=R, U_w=U_w, xi=xi_c.copy(), r=xi_c * R, rho=rho.copy(), T=T.copy(), p=p.copy())
        elif (not passed_min) and U_w > 0.0 and R > 1.02 * R_min_seen:
            passed_min = True
        if T[0] > peak["T_core"]:
            peak["T_core"] = float(T[0])
            peak["profile_at_Tcore"] = dict(t=t, R=R, U_w=U_w, xi=xi_c.copy(), r=xi_c * R, rho=rho.copy(), T=T.copy(), p=p.copy())
        if T_mavg > peak["T_mass_avg"]:
            peak["T_mass_avg"] = T_mavg
        if rho[0] > peak["rho_core"]:
            peak["rho_core"] = float(rho[0])
        if p[0] > peak["p_core"]:
            peak["p_core"] = float(p[0])
        if dp_dr_norm > peak["max_dp_dr_norm"]:
            peak["max_dp_dr_norm"] = dp_dr_norm
        if p_jump > peak["max_shock_jump_p"]:
            peak["max_shock_jump_p"] = p_jump

        if branch_R is not None and branch_state_saved is None and (not passed_min) and R <= branch_R:
            branch_state_saved = dict(R=R, U_w=U_w, t=t, rho=rho.copy(), u=u.copy(), T=T.copy(), e=e.copy(), T_l=T_l.copy() if T_l is not None else None)
        while (not passed_min) and next_snap_idx < len(snap_targets) and R <= snap_targets[next_snap_idx]:
            snaps[snap_targets[next_snap_idx]] = dict(t=t, R=R, U_w=U_w, xi=xi_c.copy(), r=xi_c * R, rho=rho.copy(), T=T.copy(), p=p.copy())
            next_snap_idx += 1

        near_coll = (R < 3.0 * Rn) or (passed_min and (t - t_Rmin) < 5e-9)
        if step % (4 if near_coll else 40) == 0 or (abs(U_w) > 500 and step % 2 == 0):
            n_a = rho * N_A / eos.M_mix
            if eos.ionization:
                _, _, alpha_i_d, _, _ = eos._dissoc_ion(rho, T)
            else:
                n_g = np.maximum((1.0 - eos.chi_v) * n_a, 1e10)
                rg = eos.g_ratio * eos.saha_prefac * (np.maximum(T, 300.0) ** 1.5) * np.exp(-np.minimum(eos.I_ion_K / np.maximum(T, 300.0), 200.0)) / n_g
                alpha_i_d = (1.0 - eos.chi_v) * (2.0 * rg / (rg + np.sqrt(rg * rg + 4.0 * rg) + 1e-30))
            n_e = alpha_i_d * n_a
            Ts = np.maximum(T, 300.0)
            L_brem = float(1.42e-40 * np.sum((n_e * n_e) * np.sqrt(Ts) * (np.exp(-20550.0 / Ts) - np.exp(-71950.0 / Ts)) * V_cur))
            _, p_L_c, H_c, _, _ = liquid_accel(R, U_w, pw_prev, dpw_dt_filt, t, Pa, omega, wp, liquid_model)
            hist["t"].append(t); hist["R"].append(R); hist["U_w"].append(U_w)
            hist["rho_avg"].append(M_tot / V_tot); hist["p_core"].append(float(p[0])); hist["p_wall"].append(float(p[-1]))
            hist["p_L"].append(float(p_L_c)); hist["H_liq"].append(float(H_c)); hist["L_brem"].append(L_brem)

    V_fin = vol_unit * (R**3)
    mass_rel_err = abs(float(np.sum(rho * V_fin)) - M_gas_exact) / M_gas_exact
    E_fin = float(np.sum(rho * (e + 0.5 * u * u) * V_fin))
    E_budget = E_init_tot + W_pv_cum + W_visc_cum + Q_wall_cum
    energy_rel_err = abs(E_fin - E_budget) / max(abs(E_fin), abs(W_pv_cum), abs(E_init_tot), 1e-30)
    for k in hist:
        hist[k] = np.array(hist[k], dtype=float)
    E_rad = float(np.trapezoid(hist["L_brem"], hist["t"])) if len(hist["t"]) > 5 else 0.0
    G_h = hist["R"] * (hist["H_liq"] + 0.5 * hist["U_w"] ** 2)
    E_sw = float((4.0 * np.pi * wp["rho0"] / wp["c0"]) * np.trapezoid(G_h * G_h, hist["t"])) if len(hist["t"]) > 5 else 0.0
    return dict(
        eos=eos, wp=wp, steps=step, t_Rmin=t_Rmin, R_min=R_min_seen, U_max_inward=U_max_inward,
        mass_rel_err=mass_rel_err, energy_rel_err=energy_rel_err, peak=peak,
        E_rad=E_rad, E_sw=E_sw, snaps=snaps, branch_state=branch_state_saved, hist=hist,
    )


# =============================================================================
# 4. EXACT ABEL + FRESNEL-HANKEL XFEL FORWARD MODEL & KIRKWOOD-BETHE SHELL
# =============================================================================
def xray_wavelength(E_keV):
    lam = H_PLANCK * C_LIGHT / (E_keV * 1e3 * E_CHARGE)
    return lam, 2.0 * np.pi / lam


def delta_beta_from_rho(rho, species, E_keV, chi_v=0.0):
    lam, _ = xray_wavelength(E_keV)
    pref = R_E * (lam**2) / (2.0 * np.pi)
    if species == "H2O" or chi_v >= 1.0:
        f1, f2 = XRAY_FF["H2O"][float(E_keV)]
        n_m = rho * N_A / MOLAR_MASS["H2O"]
        return pref * n_m * f1, pref * n_m * f2
    f1_g, f2_g = XRAY_FF[species][float(E_keV)]
    f1_v, f2_v = XRAY_FF["H2O"][float(E_keV)]
    M_mix = (1.0 - chi_v) * MOLAR_MASS[species] + chi_v * MOLAR_MASS["H2O"]
    n_t = rho * N_A / M_mix
    return pref * n_t * ((1.0 - chi_v) * f1_g + chi_v * f1_v), pref * n_t * ((1.0 - chi_v) * f2_g + chi_v * f2_v)


def abel_transform_piecewise_linear(r_nodes, f_nodes, s_grid):
    r0, r1 = r_nodes[:-1], r_nodes[1:]
    f0, f1 = f_nodes[:-1], f_nodes[1:]
    slope = (f1 - f0) / np.maximum(r1 - r0, 1e-30)
    intercept = f0 - slope * r0
    out = np.zeros_like(s_grid, dtype=float)
    for j in range(len(r0)):
        if r1[j] <= 0.0:
            continue
        mask = s_grid < r1[j]
        if not np.any(mask):
            continue
        s = s_grid[mask]
        a, b, s2 = np.maximum(r0[j], s), r1[j], s * s
        sq_a = np.sqrt(np.maximum(a * a - s2, 0.0))
        sq_b = np.sqrt(np.maximum(b * b - s2, 0.0))
        I1 = sq_b - sq_a
        ratio = np.where(a + sq_a > 0.0, (b + sq_b) / np.maximum(a + sq_a, 1e-30), 1.0)
        I2 = 0.5 * (b * sq_b - a * sq_a + s2 * np.log(np.maximum(ratio, 1.0)))
        out[mask] += 2.0 * (intercept[j] * I1 + slope[j] * I2)
    return out


class RadialFresnelPropagator:
    def __init__(self, R_fov=45e-6, M_pts=1024):
        j_zeros = jn_zeros(0, M_pts + 1)
        alpha, alpha_max = j_zeros[:-1], j_zeros[-1]
        self.r_grid = (alpha / alpha_max) * R_fov
        self.k_grid = alpha / R_fov
        self.j1_abs = np.abs(j1(alpha))
        self.T = (2.0 / alpha_max) * j0(np.outer(alpha, alpha) / alpha_max) / np.outer(self.j1_abs, self.j1_abs)

    def propagate(self, psi_obj, E_keV, z_eff):
        _, k = xray_wavelength(E_keV)
        spec = self.T @ ((psi_obj - 1.0) / self.j1_abs)
        psi_det = 1.0 + (self.T @ (np.exp(-0.5j * z_eff * (self.k_grid**2) / k) * spec)) * self.j1_abs
        return np.abs(psi_det) ** 2, psi_det


def compute_kirkwood_bethe_liquid_shell(hist, wp, t_eval, r_max_shell=15e-6):
    t_h, R_h, U_h, H_h = hist["t"], hist["R"], hist["U_w"], hist["H_liq"]
    rho0, c0, n_t, B_t, P0 = wp["rho0"], wp["c0"], wp["n_tait"], wp["B_tait"], wp["P0"]
    R_eval = float(np.interp(t_eval, t_h, R_h))
    tau_min = max(t_h[0], t_eval - r_max_shell / c0)
    taus = np.unique(np.clip(t_eval - max(t_eval - tau_min, 1e-12) * (np.linspace(0.0, 1.0, 160) ** 3), t_h[0], t_eval))[::-1]
    R_tau = np.interp(taus, t_h, R_h)
    U_tau = np.interp(taus, t_h, U_h)
    H_tau = np.interp(taus, t_h, H_h)
    G_tau = R_tau * (H_tau + 0.5 * U_tau * U_tau)
    dt_tot = t_eval - taus
    r, u = R_tau.copy(), U_tau.copy()

    def kb_deriv(rv, uv):
        hv = G_tau / np.maximum(rv, 1e-10) - 0.5 * uv * uv
        c2 = np.maximum(c0 * c0 + (n_t - 1.0) * hv, 1e4)
        cv = np.sqrt(c2)
        denom = np.where(np.abs(cv - uv) < 10.0, 10.0, cv - uv)
        return uv + cv, ((cv + uv) * G_tau / (rv * rv) - 2.0 * c2 * uv / rv) / denom

    for _ in range(60):
        h_s = dt_tot / 60.0
        dr1, du1 = kb_deriv(r, u)
        dr2, du2 = kb_deriv(r + 0.5 * h_s * dr1, u + 0.5 * h_s * du1)
        dr3, du3 = kb_deriv(r + 0.5 * h_s * dr2, u + 0.5 * h_s * du2)
        dr4, du4 = kb_deriv(r + h_s * dr3, u + h_s * du3)
        r = r + (h_s / 6.0) * (dr1 + 2.0 * dr2 + 2.0 * dr3 + dr4)
        u = u + (h_s / 6.0) * (du1 + 2.0 * du2 + 2.0 * du3 + du4)

    h_fin = G_tau / np.maximum(r, 1e-10) - 0.5 * u * u
    rho_fin = rho0 * (np.maximum(1.0 + (n_t - 1.0) * h_fin / (c0 * c0), 0.1) ** (1.0 / (n_t - 1.0)))
    p_fin = (P0 + B_t) * ((rho_fin / rho0) ** n_t) - B_t

    r_out, rho_out, p_out = [R_eval], [float(rho_fin[0])], [float(p_fin[0])]
    r_cur_max = R_eval
    for k in range(1, len(r)):
        if r[k] > r_cur_max + 1e-11 and r[k] <= r_max_shell:
            r_out.append(float(r[k])); rho_out.append(float(rho_fin[k])); p_out.append(float(p_fin[k]))
            r_cur_max = r[k]
    if r_out[-1] < r_max_shell:
        r_out.append(float(r_max_shell)); rho_out.append(float(rho0)); p_out.append(float(P0))
    return np.array(r_out), np.array(rho_out), np.array(p_out)


def forward_hologram(r_gas, rho_gas, R_bub, species, E_keV, z_eff, prop, wp, chi_v=0.15, r_liq=None, rho_liq=None):
    dw, bw = delta_beta_from_rho(wp["rho0"], "H2O", E_keV)
    _, k = xray_wavelength(E_keV)
    dg, bg = delta_beta_from_rho(rho_gas, species, E_keV, chi_v=chi_v)
    rg_n = np.concatenate([[0.0], r_gas, [R_bub * (1.0 - 1e-7)]])
    dd_g = np.concatenate([[dg[0] - dw], dg - dw, [dg[-1] - dw]])
    db_g = np.concatenate([[bg[0] - bw], bg - bw, [bg[-1] - bw]])
    if r_liq is not None and rho_liq is not None:
        dl, bl = delta_beta_from_rho(rho_liq, "H2O", E_keV)
        rl_n = np.maximum(r_liq, R_bub * (1.0 + 1e-7)); rl_n[0] = R_bub * (1.0 + 1e-7)
        r_all = np.concatenate([rg_n, rl_n])
        dd_all = np.concatenate([dd_g, dl - dw])
        db_all = np.concatenate([db_g, bl - bw])
    else:
        r_all = np.concatenate([rg_n, [R_bub * (1.0 + 1e-7)]])
        dd_all = np.concatenate([dd_g, [0.0]])
        db_all = np.concatenate([db_g, [0.0]])
    phi_re = k * abel_transform_piecewise_linear(r_all, dd_all, prop.r_grid)
    phi_im = k * abel_transform_piecewise_linear(r_all, db_all, prop.r_grid)
    I_norm, _ = prop.propagate(np.exp(-1.0j * phi_re - phi_im), E_keV, z_eff)
    Imax, Imin = float(np.max(I_norm)), float(np.min(I_norm))
    return dict(phi_re=phi_re, I_norm=I_norm, C_M=(Imax - Imin) / (Imax + Imin))


# =============================================================================
# 5. PARALLEL WORKER TASKS FOR VERIFICATION MODULES
# =============================================================================
def _worker_ns(args):
    tag, kw = args
    r = solve_bubble_collapse(**kw)
    pk = r["peak"]
    return tag, dict(
        R_min=r["R_min"], U_max=r["U_max_inward"], M_wall=pk["M_gas_max"],
        S_kin=pk["S_kin_max"], Re_ac=pk["Re_ac_focus"], T_core=pk["T_core"],
        T_avg=pk["T_mass_avg"], rho_core=pk["rho_core"], p_core=pk["p_core"],
        dp_norm=pk["max_dp_dr_norm"], p_jump=pk["max_shock_jump_p"],
        E_rad=r["E_rad"], E_sw=r["E_sw"], m_err=r["mass_rel_err"], E_err=r["energy_rel_err"],
    )


def _worker_phase(cfg):
    lbl, Rn, Pa, nu_a, Tw, sp, chi_v, chem, ion, ensk, Rmax, tmax, snap_Rs = cfg
    kw_base = dict(Rn=Rn, Pa=Pa, nu_a=nu_a, T_w=Tw, species=sp, chi_v=chi_v, chemistry=chem,
                   ionization=ion, eos_type="carnahan_starling", enskog=ensk, N=100,
                   R_start_override=Rmax, t_start_override=tmax, snapshot_radii=snap_Rs)
    rh = solve_homobaric_collapse(t_rebound_extra=0.08e-9, save_handoff_Mach=0.06, **kw_base)
    rn = solve_bubble_collapse(mode="ns_full", handoff_Mach=0.06, handoff_state=rh["stop_state"],
                               t_rebound_extra=0.60e-9, **kw_base)
    pk, pkh = rn["peak"], rh["peak"]
    Gamma_NL = 1.25 if (chem and chi_v > 0) else 0.5 * (rn["eos"].gamma0 + 1.0)
    Pi_sh = 0.5 * Gamma_NL * pk["Re_ac_focus"] * max(0.0, pk["S_kin_max"] - 1.0)
    out = dict(
        label=lbl, sp=sp, chi_v=chi_v, R_min=rn["R_min"], U_max=rn["U_max_inward"],
        M_wall=pk["M_gas_max"], S_kin=pk["S_kin_max"], Re_ac=pk["Re_ac_focus"], Pi_sh=Pi_sh,
        T_core=pk["T_core"], T_avg=pk["T_mass_avg"], T_hom=pkh["T_core"],
        T_ratio=pk["T_core"] / pkh["T_core"], rho_ratio=pk["rho_core"] / pkh["rho_core"],
        dp_norm=pk["max_dp_dr_norm"], p_jump=pk["max_shock_jump_p"], E_rad=rn["E_rad"],
        E_sw=rn["E_sw"], m_err=rn["mass_rel_err"], E_err=rn["energy_rel_err"],
    )
    if snap_Rs is not None:
        out["xfel_bundle"] = (rn, rh)
    return out


def _make_unif_branch(kw_sp):
    r0 = solve_bubble_collapse(mode="ns_full", N=100, handoff_Mach=0.06, branch_R=2.0 * 1.72e-6, **kw_sp)
    bs = r0["branch_state"]
    xf = np.linspace(0, 1, 101); xc = 0.5 * (xf[:-1] + xf[1:])
    vu = (4.0 * np.pi / 3.0) * (xf[1:]**3 - xf[:-1]**3)
    M_tot = float(np.sum(bs["rho"] * vu * bs["R"]**3))
    rho_u = M_tot / ((4.0 * np.pi / 3.0) * bs["R"]**3)
    e_u = float(r0["eos"].e_from_rho_T(np.array([rho_u]), np.array([310.0]))[0])
    return dict(R=bs["R"], U_w=bs["U_w"], t=bs["t"], rho=np.full(100, rho_u), u=xc * bs["U_w"],
                T=np.full(100, 310.0), e=np.full(100, e_u), T_l=bs["T_l"].copy())


# =============================================================================
# 6. MAIN VERIFICATION RUNNER
# =============================================================================
def main():
    t0_all = time.time()
    n_workers = min(os.cpu_count() or 1, 8)
    print(f"PC-001071 Standalone Verification Suite (workers={n_workers})")

    # -------------------------------------------------------------------------
    # MODULE 1: Exact Analytical Unit Tests & Hoeppe (2024) XFEL Calibration
    # -------------------------------------------------------------------------
    print("\n[Module 1] Analytical Viscous Eigenmode, Handoff Invariance & Hoeppe (2024) XFEL Calibration")
    # 1a. Exact spherical Bessel j1 viscous decay eigenmode
    kR = 4.493409457909064
    R_e, rho0_e, mu0_e = 1.0e-6, 10.0, 1.0e-4
    lam_ex = (4.0 / 3.0) * (mu0_e / rho0_e) * ((kR / R_e) ** 2)
    T_end = 0.5 / lam_ex
    N_e = 100
    xi_f = np.linspace(0.0, 1.0, N_e + 1); xi_c = 0.5 * (xi_f[:-1] + xi_f[1:])
    r_f, r_c = xi_f * R_e, xi_c * R_e
    V_e = (4.0 * np.pi / 3.0) * (r_f[1:]**3 - r_f[:-1]**3)
    u_e = 100.0 * spherical_jn(1, (kR / R_e) * r_c); u0_e = u_e.copy()
    e_e = np.full(N_e, 1e5)
    E0_e = float(np.sum(rho0_e * (e_e + 0.5 * u_e * u_e) * V_e))
    C_int = (16.0 * np.pi / 3.0) * mu0_e * (r_f[1:-1]**4) / (r_c[1:] - r_c[:-1])
    C_wall = (16.0 * np.pi / 3.0) * mu0_e * (R_e**4) / (R_e - r_c[-1])
    I_i = rho0_e * (r_c**2) * V_e
    dt_e = T_end / 200
    ab = np.zeros((3, N_e))
    for _ in range(200):
        v_old = u_e / r_c
        ab.fill(0.0)
        diag = I_i / dt_e; diag[:-1] += C_int; diag[1:] += C_int; diag[-1] += C_wall
        ab[0, 1:] = -C_int; ab[1, :] = diag; ab[2, :-1] = -C_int
        v_new = solve_banded((1, 1), ab, (I_i / dt_e) * v_old)
        u_new = v_new * r_c
        Q_int = dt_e * C_int * ((v_new[1:] - v_new[:-1]) ** 2)
        Q_wall = dt_e * C_wall * (v_new[-1] ** 2)
        dE_i = 0.5 * rho0_e * V_e * ((u_new - u_e) ** 2)
        dE_i[:-1] += 0.5 * Q_int; dE_i[1:] += 0.5 * Q_int; dE_i[-1] += Q_wall
        e_e += dE_i / (rho0_e * V_e); u_e = u_new
    u_ex = u0_e * np.exp(-lam_ex * T_end)
    err_eig = float(np.linalg.norm(u_e - u_ex) / np.linalg.norm(u_ex))
    err_E_eig = abs(float(np.sum(rho0_e * (e_e + 0.5 * u_e * u_e) * V_e)) - E0_e) / E0_e
    assert err_eig < 1e-3, f"Viscous eigenmode L2 error too large: {err_eig}"
    assert err_E_eig < 1e-14, f"Viscous energy conservation violated: {err_E_eig}"
    print(f"  Spherical j1 viscous eigenmode: L2_err={err_eig:.2e}, E_cons_err={err_E_eig:.2e} [PASS]")

    # 1b. QDHT Unitarity & Hoeppe et al. (2024) Fig. 2(d) & Fig. 6(c)-(d) verification
    prop = RadialFresnelPropagator(R_fov=45e-6, M_pts=1024)
    unit_err = float(np.max(np.abs(prop.T.T @ prop.T - np.eye(1024))))
    assert unit_err < 1e-12, f"QDHT non-unitary: {unit_err}"
    wp_h = water_props(305.65)
    z_eff_18 = (9.876 - 0.1025) / (9.876 / 0.1025)
    lam8, _ = xray_wavelength(8.0)
    z_eff_8 = (71e-9) ** 2 / (lam8 * 0.0015)

    rg83 = np.linspace(0, 8.3e-6, 40)
    h_fig2 = forward_hologram(rg83, np.zeros_like(rg83), 8.3e-6, "Ar", 18.0, z_eff_18, prop, wp_h, chi_v=0.0)
    phi0_fig2 = abs(float(h_fig2["phi_re"][0]))
    rg05 = np.linspace(0, 0.5e-6, 40)
    h_05_18 = forward_hologram(rg05, np.zeros_like(rg05), 0.5e-6, "Ar", 18.0, z_eff_18, prop, wp_h, chi_v=0.0)
    rg07 = np.linspace(0, 0.7e-6, 40)
    h_07_8 = forward_hologram(rg07, np.zeros_like(rg07), 0.7e-6, "Ar", 8.0, z_eff_8, prop, wp_h, chi_v=0.0)
    assert 1.02 < phi0_fig2 < 1.12, f"Fig 2d phase mismatch: {phi0_fig2}"
    assert h_05_18["C_M"] < 0.01, f"Fig 6d R=0.5um 18keV contrast expected <1%: {h_05_18['C_M']}"
    assert 0.088 < h_07_8["C_M"] < 0.102, f"Fig 6d R=0.7um 8keV contrast mismatch: {h_07_8['C_M']}"
    print(f"  QDHT unitarity={unit_err:.1e} | Hoeppe Fig 2d |phi(0)|={phi0_fig2:.3f} rad | Fig 6d CM(0.5um,18keV)={h_05_18['C_M']*100:.2f}%, CM(0.7um,8keV)={h_07_8['C_M']*100:.2f}% [PASS]")

    # Precompute periodic R_max states once
    ref_h172 = find_Rmax_state(1.72e-6, 1.72e5, 87.6e3, 305.65, 1.65, 8.86)
    ref_h150 = find_Rmax_state(1.72e-6, 1.50e5, 87.6e3, 305.65, 1.65, 8.86)
    ref_c120 = find_Rmax_state(4.5e-6,  1.20e5, 26.5e3, 293.15, 5/3,  8.86)
    ref_c130 = find_Rmax_state(4.5e-6,  1.30e5, 26.5e3, 293.15, 5/3,  8.86)
    ref_c135 = find_Rmax_state(4.5e-6,  1.35e5, 26.5e3, 293.15, 5/3,  8.86)
    ref_c145 = find_Rmax_state(4.5e-6,  1.45e5, 26.5e3, 293.15, 5/3,  8.86)

    # -------------------------------------------------------------------------
    # MODULE 2 & 3: Mesh Convergence (N=100,200,400), Handoff, Sensitivities & Uniform-T Ablation
    # -------------------------------------------------------------------------
    print("\n[Module 2 & 3] 3-Grid Convergence (N=100,200,400), Handoff Invariance, Sensitivity & Uniform-T Ablations")
    kw_h_ar = dict(Rn=1.72e-6, Pa=1.72e5, nu_a=87.6e3, T_w=305.65, species="Ar", chi_v=0.15,
                   chemistry=True, ionization=True, eos_type="carnahan_starling", enskog=True,
                   t_rebound_extra=0.08e-9, R_start_override=18.0e-6, t_start_override=ref_h172["t_max"])
    kw_h_xe = {**kw_h_ar, "species": "Xe"}

    # Start longest convergence job immediately in parallel with branch preparation!
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        fut_c400 = ex.submit(_worker_ns, ("conv_Ar_400", dict(mode="ns_full", N=400, handoff_Mach=0.06, **kw_h_ar)))
        fut_bs_ar = ex.submit(_make_unif_branch, kw_h_ar)
        fut_bs_xe = ex.submit(_make_unif_branch, kw_h_xe)
        bs_ar_u = fut_bs_ar.result()
        bs_xe_u = fut_bs_xe.result()

        ns_jobs = [
            # Longest N=200 & handoff_00 jobs first (N=100 baselines reused directly from phase_cfgs!)
            ("conv_Xe_200",    dict(mode="ns_full", N=200, handoff_Mach=0.06, **kw_h_xe)),
            ("conv_Ar_200",    dict(mode="ns_full", N=200, handoff_Mach=0.06, **kw_h_ar)),
            ("conv_C26_200",   dict(mode="ns_full", N=200, handoff_Mach=0.06, Rn=4.5e-6, Pa=1.30e5, nu_a=26.5e3, T_w=293.15, species="Ar", chi_v=0.15, chemistry=True, ionization=True, eos_type="carnahan_starling", enskog=True, t_rebound_extra=0.08e-9, R_start_override=ref_c130["R_max"], t_start_override=ref_c130["t_max"])),
            ("handoff_00",     dict(mode="ns_full", N=100, handoff_Mach=0.00, **kw_h_ar)),
            # Transport s-exponent sensitivity
            ("sens_s050",      dict(mode="ns_full", N=100, handoff_Mach=0.06, s_visc_override=0.50, **kw_h_ar)),
            ("sens_s100",      dict(mode="ns_full", N=100, handoff_Mach=0.06, s_visc_override=1.00, **kw_h_ar)),
            # Dry Ar EOS sensitivity (Abel-Noble vs Carnahan-Starling)
            ("sens_AN_dry",    dict(mode="ns_full", N=100, handoff_Mach=0.06, **{**kw_h_ar, "chi_v": 0.0, "chemistry": False, "ionization": False, "enskog": False, "eos_type": "abel_noble"})),
            ("sens_CS_dry",    dict(mode="ns_full", N=100, handoff_Mach=0.06, **{**kw_h_ar, "chi_v": 0.0, "chemistry": False, "ionization": False, "enskog": False, "eos_type": "carnahan_starling"})),
            # Clean Uniform-T Causal Ablation on Ar & Xe
            ("abl_Ar_euler",   dict(mode="euler",         N=100, init_state=bs_ar_u, **{**kw_h_ar, "enskog": False})),
            ("abl_Ar_visc_d",  dict(mode="viscous",       N=100, init_state=bs_ar_u, **{**kw_h_ar, "enskog": False})),
            ("abl_Ar_visc_e",  dict(mode="viscous",       N=100, init_state=bs_ar_u, **kw_h_ar)),
            ("abl_Ar_ns_ad",   dict(mode="ns_adiab_wall", N=100, init_state=bs_ar_u, **kw_h_ar)),
            ("abl_Ar_ns_full", dict(mode="ns_full",       N=100, init_state=bs_ar_u, **kw_h_ar)),
            ("abl_Xe_euler",   dict(mode="euler",         N=100, init_state=bs_xe_u, **{**kw_h_xe, "enskog": False})),
            ("abl_Xe_visc_d",  dict(mode="viscous",       N=100, init_state=bs_xe_u, **{**kw_h_xe, "enskog": False})),
            ("abl_Xe_visc_e",  dict(mode="viscous",       N=100, init_state=bs_xe_u, **kw_h_xe)),
            ("abl_Xe_ns_ad",   dict(mode="ns_adiab_wall", N=100, init_state=bs_xe_u, **kw_h_xe)),
            ("abl_Xe_ns_full", dict(mode="ns_full",       N=100, init_state=bs_xe_u, **kw_h_xe)),
        ]

        # -------------------------------------------------------------------------
        # MODULE 4 & 5: 25-Point Stable SBSL Phase Diagram + XFEL Snapshot Bundles
        # -------------------------------------------------------------------------
        phase_cfgs = [
            ("26.5k_1.20_He",    4.5e-6, 1.20e5, 26.5e3, 293.15, "He", 0.15, True, True, True, ref_c120["R_max"], ref_c120["t_max"], None),
            ("26.5k_1.20_Ar",    4.5e-6, 1.20e5, 26.5e3, 293.15, "Ar", 0.15, True, True, True, ref_c120["R_max"], ref_c120["t_max"], None),
            ("26.5k_1.20_Xe",    4.5e-6, 1.20e5, 26.5e3, 293.15, "Xe", 0.15, True, True, True, ref_c120["R_max"], ref_c120["t_max"], None),
            ("26.5k_1.30_He",    4.5e-6, 1.30e5, 26.5e3, 293.15, "He", 0.15, True, True, True, ref_c130["R_max"], ref_c130["t_max"], None),
            ("26.5k_1.30_Ne",    4.5e-6, 1.30e5, 26.5e3, 293.15, "Ne", 0.15, True, True, True, ref_c130["R_max"], ref_c130["t_max"], None),
            ("26.5k_1.30_Ar",    4.5e-6, 1.30e5, 26.5e3, 293.15, "Ar", 0.15, True, True, True, ref_c130["R_max"], ref_c130["t_max"], None),
            ("26.5k_1.30_Kr",    4.5e-6, 1.30e5, 26.5e3, 293.15, "Kr", 0.15, True, True, True, ref_c130["R_max"], ref_c130["t_max"], None),
            ("26.5k_1.30_Xe",    4.5e-6, 1.30e5, 26.5e3, 293.15, "Xe", 0.15, True, True, True, ref_c130["R_max"], ref_c130["t_max"], None),
            ("26.5k_1.35_Ar",    4.5e-6, 1.35e5, 26.5e3, 293.15, "Ar", 0.15, True, True, True, ref_c135["R_max"], ref_c135["t_max"], None),
            ("26.5k_1.35_Kr",    4.5e-6, 1.35e5, 26.5e3, 293.15, "Kr", 0.15, True, True, True, ref_c135["R_max"], ref_c135["t_max"], None),
            ("26.5k_1.35_Xe",    4.5e-6, 1.35e5, 26.5e3, 293.15, "Xe", 0.15, True, True, True, ref_c135["R_max"], ref_c135["t_max"], [2.0e-6, 1.0e-6, 0.7e-6]),
            ("26.5k_1.45_Ar",    4.5e-6, 1.45e5, 26.5e3, 293.15, "Ar", 0.15, True, True, True, ref_c145["R_max"], ref_c145["t_max"], None),
            ("87.6k_1.50_Ar",    1.72e-6, 1.50e5, 87.6e3, 305.65, "Ar", 0.15, True, True, True, ref_h150["R_max"], ref_h150["t_max"], None),
            ("87.6k_1.50_Xe",    1.72e-6, 1.50e5, 87.6e3, 305.65, "Xe", 0.15, True, True, True, ref_h150["R_max"], ref_h150["t_max"], None),
            ("87.6k_1.72_He",    1.72e-6, 1.72e5, 87.6e3, 305.65, "He", 0.15, True, True, True, 18.0e-6, ref_h172["t_max"], None),
            ("87.6k_1.72_Ne",    1.72e-6, 1.72e5, 87.6e3, 305.65, "Ne", 0.15, True, True, True, 18.0e-6, ref_h172["t_max"], None),
            ("87.6k_1.72_Ar",    1.72e-6, 1.72e5, 87.6e3, 305.65, "Ar", 0.15, True, True, True, 18.0e-6, ref_h172["t_max"], [1.5e-6, 0.8e-6, 0.5e-6, 0.3e-6]),
            ("87.6k_1.72_Kr",    1.72e-6, 1.72e5, 87.6e3, 305.65, "Kr", 0.15, True, True, True, 18.0e-6, ref_h172["t_max"], None),
            ("87.6k_1.72_Xe",    1.72e-6, 1.72e5, 87.6e3, 305.65, "Xe", 0.15, True, True, True, 18.0e-6, ref_h172["t_max"], [1.5e-6, 0.8e-6, 0.5e-6, 0.3e-6]),
            ("87.6k_1.72_Ar_v00",1.72e-6, 1.72e5, 87.6e3, 305.65, "Ar", 0.00, False,True, True, 18.0e-6, ref_h172["t_max"], None),
            ("87.6k_1.72_Ar_v05",1.72e-6, 1.72e5, 87.6e3, 305.65, "Ar", 0.05, True, True, True, 18.0e-6, ref_h172["t_max"], None),
            ("87.6k_1.72_Ar_v30",1.72e-6, 1.72e5, 87.6e3, 305.65, "Ar", 0.30, True, True, True, 18.0e-6, ref_h172["t_max"], None),
            ("87.6k_1.72_Xe_v00",1.72e-6, 1.72e5, 87.6e3, 305.65, "Xe", 0.00, False,True, True, 18.0e-6, ref_h172["t_max"], None),
            ("87.6k_1.72_Xe_v05",1.72e-6, 1.72e5, 87.6e3, 305.65, "Xe", 0.05, True, True, True, 18.0e-6, ref_h172["t_max"], None),
            ("87.6k_1.72_Xe_v30",1.72e-6, 1.72e5, 87.6e3, 305.65, "Xe", 0.30, True, True, True, 18.0e-6, ref_h172["t_max"], None),
        ]

        fut_ns = [fut_c400] + [ex.submit(_worker_ns, j) for j in ns_jobs]
        fut_ph = [ex.submit(_worker_phase, c) for c in phase_cfgs]
        ns_res = dict(f.result() for f in fut_ns)
        ph_res = [f.result() for f in fut_ph]

    ph_map = {d["label"]: d for d in ph_res}
    ns_res["conv_Ar_100"] = ph_map["87.6k_1.72_Ar"]
    ns_res["conv_Xe_100"] = ph_map["87.6k_1.72_Xe"]
    ns_res["conv_C26_100"] = ph_map["26.5k_1.30_Ar"]

    # --- Assertions for Module 2: Conservation, Handoff & 3-Grid Convergence ---
    for tag, d in ns_res.items():
        assert d["m_err"] < 1e-13, f"{tag} mass conservation error {d['m_err']}"
        assert d["E_err"] < 1e-12, f"{tag} energy conservation error {d['E_err']}"
    # Handoff invariance
    d0, d6 = ns_res["handoff_00"], ns_res["conv_Ar_100"]
    assert abs(d0["T_core"] - d6["T_core"]) / d0["T_core"] < 1e-3, "Handoff Mach invariance failed!"
    assert abs(d0["R_min"] - d6["R_min"]) / d0["R_min"] < 1e-3, "Handoff R_min invariance failed!"
    print(f"  Handoff invariance (Mach 0.00 vs 0.06): Tcore={d0['T_core']:.0f} vs {d6['T_core']:.0f} K, Rmin={d0['R_min']*1e9:.2f} vs {d6['R_min']*1e9:.2f} nm [PASS]")

    # 3-grid convergence Hoeppe Ar: smooth wave (p_jump - 1 halves as N doubles!)
    a100, a200, a400 = ns_res["conv_Ar_100"], ns_res["conv_Ar_200"], ns_res["conv_Ar_400"]
    rel_T_200_400 = abs(a400["T_core"] - a200["T_core"]) / a400["T_core"]
    rel_R_200_400 = abs(a400["R_min"] - a200["R_min"]) / a400["R_min"]
    assert rel_T_200_400 < 0.025, f"Hoeppe Ar T_core convergence {rel_T_200_400}"
    assert rel_R_200_400 < 0.005, f"Hoeppe Ar R_min convergence {rel_R_200_400}"
    assert (a100["p_jump"] - 1.0) > 1.5 * (a200["p_jump"] - 1.0) > 2.2 * (a400["p_jump"] - 1.0), "Ar smooth-wave jump halving failed!"
    print(f"  3-Grid Hoeppe Ar (N=100,200,400): Tcore={a100['T_core']:.0f},{a200['T_core']:.0f},{a400['T_core']:.0f} K (200->400 diff {rel_T_200_400*100:.2f}%), 3-cell jmp={a100['p_jump']:.2f}->{a200['p_jump']:.2f}->{a400['p_jump']:.2f} [PASS]")

    # 2-grid convergence Classic 26.5 kHz Ar & Hoeppe Xe shock
    c100, c200 = ns_res["conv_C26_100"], ns_res["conv_C26_200"]
    assert abs(c200["T_core"] - c100["T_core"]) / c200["T_core"] < 0.025
    x100, x200 = ns_res["conv_Xe_100"], ns_res["conv_Xe_200"]
    assert abs(x200["R_min"] - x100["R_min"]) / x200["R_min"] < 0.005
    assert abs(x200["T_avg"] - x100["T_avg"]) / x200["T_avg"] < 0.03
    assert x100["dp_norm"] > 5000 and x200["dp_norm"] > 20000 and x200["p_jump"] > 20
    print(f"  Classic 26.5kHz Ar (N=100,200): Tcore={c100['T_core']:.0f}->{c200['T_core']:.0f} K | Hoeppe Xe shock (N=100,200): Tcore={x100['T_core']:.0f}->{x200['T_core']:.0f} K, Tavg={x100['T_avg']:.0f}->{x200['T_avg']:.0f} K [PASS]")

    # Transport & EOS sensitivities
    s50, s72, s100 = ns_res["sens_s050"]["T_core"], a100["T_core"], ns_res["sens_s100"]["T_core"]
    assert abs(s50 - s100) / s72 < 0.08
    an_d, cs_d = ns_res["sens_AN_dry"], ns_res["sens_CS_dry"]
    assert abs(an_d["T_core"] - cs_d["T_core"]) / cs_d["T_core"] < 0.03
    print(f"  Sensitivities: s in [0.5,1.0] -> Tcore={s50:.0f},{s72:.0f},{s100:.0f} K; dry Ar AN vs CS -> {an_d['T_core']:.0f} vs {cs_d['T_core']:.0f} K [PASS]")

    # --- Assertions for Module 3: Clean Uniform-T Causal Ablation Hierarchy ---
    for sp_lbl, pfx in [("Ar", "abl_Ar"), ("Xe", "abl_Xe")]:
        eul = ns_res[f"{pfx}_euler"]["T_core"]
        vd = ns_res[f"{pfx}_visc_d"]["T_core"]
        ve = ns_res[f"{pfx}_visc_e"]["T_core"]
        nad = ns_res[f"{pfx}_ns_ad"]["T_core"]
        nfu = ns_res[f"{pfx}_ns_full"]["T_core"]
        # Strict dissipation hierarchy + wall-cooling collapse amplification!
        assert eul > vd > ve > nad, f"{sp_lbl} dissipation hierarchy failed: {eul}, {vd}, {ve}, {nad}"
        assert nfu > nad, f"{sp_lbl} wall-cooling collapse amplification failed: {nfu} vs {nad}"
        assert ns_res[f"{pfx}_ns_full"]["R_min"] < ns_res[f"{pfx}_ns_ad"]["R_min"]
        print(f"  Ablation {sp_lbl}: Euler({eul:.0f}K) > ViscDil({vd:.0f}K) > ViscEnsk({ve:.0f}K) > NS_Adiab({nad:.0f}K) < NS_Full({nfu:.0f}K, wall-cooling amplification) [PASS]")

    # --- Assertions for Module 4: 25-Point Phase Diagram, Unified Criterion & E_sw/E_rad Decorrelation ---
    print("\n[Module 4] 25-Point Phase Diagram, Analytical Focusing Law & Unified Shock Criterion")
    for d in ph_res:
        assert d["m_err"] < 1e-13 and d["E_err"] < 1e-12
    smooth = [d for d in ph_res if d["dp_norm"] < 100.0]
    shocks = [d for d in ph_res if d["dp_norm"] >= 100.0]
    assert len(smooth) == 21 and len(shocks) == 4, f"Expected 21 smooth + 4 shock, got {len(smooth)} + {len(shocks)}"
    # 100% classification accuracy of unified criterion (S_kin > 3.21 AND Pi_sh > 400)
    for d in ph_res:
        pred = (d["S_kin"] > 3.21) and (d["Pi_sh"] > 400.0)
        actual = d["dp_norm"] >= 100.0
        assert pred == actual, f"Criterion mismatch on {d['label']}: S_kin={d['S_kin']}, Pi_sh={d['Pi_sh']}, dp={d['dp_norm']}"
    # Confirm Xe_v05 borderline case: high M_wall > 1.7 yet no shock because Pi_sh < 400!
    xe05 = ph_map["87.6k_1.72_Xe_v05"]
    assert xe05["M_wall"] > 1.70 and xe05["Pi_sh"] < 300.0 and xe05["dp_norm"] < 30.0
    # Smooth-wave linear Riemann-invariant scaling: T_core / T_hom ~ 1 + 0.528 * M_wall (<10% MAPE)
    Mw_s = np.array([d["M_wall"] for d in smooth])
    Tr_s = np.array([d["T_ratio"] for d in smooth])
    a_lin = float(np.sum(Mw_s * (Tr_s - 1.0)) / np.sum(Mw_s**2))
    mape = float(np.mean(np.abs(Tr_s - (1.0 + a_lin * Mw_s)) / Tr_s)) * 100.0
    assert mape < 10.0, f"Smooth-wave scaling MAPE too high: {mape:.2f}%"
    print(f"  Unified Shock Criterion (S_kin>3.21 & Pi_sh>400): 25/25 (100.0%) [PASS]")
    print(f"  Smooth-wave scaling (n=21): T_core/T_hom = 1 + {a_lin:.3f}*M_wall (MAPE={mape:.2f}%) [PASS]")

    # Liquid-shock vs SL energy decorrelation under water-vapor sweep (0 -> 5 -> 15 -> 30%)
    ar_v = [ph_map[k] for k in ["87.6k_1.72_Ar_v00", "87.6k_1.72_Ar_v05", "87.6k_1.72_Ar", "87.6k_1.72_Ar_v30"]]
    xe_v = [ph_map[k] for k in ["87.6k_1.72_Xe_v00", "87.6k_1.72_Xe_v05", "87.6k_1.72_Xe", "87.6k_1.72_Xe_v30"]]
    assert all(ar_v[i]["E_sw"] < ar_v[i + 1]["E_sw"] for i in range(3)), "Ar E_sw should rise with chi_v"
    assert all(ar_v[i]["E_rad"] > ar_v[i + 1]["E_rad"] for i in range(3)), "Ar E_rad should drop with chi_v"
    assert all(xe_v[i]["E_sw"] < xe_v[i + 1]["E_sw"] for i in range(3)), "Xe E_sw should rise with chi_v"
    assert all(xe_v[i]["E_rad"] > xe_v[i + 1]["E_rad"] for i in range(3)), "Xe E_rad should drop with chi_v"
    print(f"  Liquid-shock vs SL decorrelation (chi_v 0->30%): Ar E_sw {ar_v[0]['E_sw']*1e9:.2f}->{ar_v[-1]['E_sw']*1e9:.2f} nJ while E_rad drops {ar_v[0]['E_rad']/max(ar_v[-1]['E_rad'],1e-25):.0e}x; Xe E_sw {xe_v[0]['E_sw']*1e9:.2f}->{xe_v[-1]['E_sw']*1e9:.2f} nJ while E_rad drops {xe_v[0]['E_rad']/xe_v[-1]['E_rad']:.1f}x [PASS]")

    # --- Assertions for Module 5: Forward XFEL Holography + Kirkwood-Bethe Liquid Shell ---
    print("\n[Module 5] Self-Consistent Forward XFEL Phase-Contrast Modeling (18 keV & 8 keV)")
    xi_f100 = np.linspace(0, 1, 101)
    vol_u100 = (4.0 * np.pi / 3.0) * (xi_f100[1:]**3 - xi_f100[:-1]**3)

    def eval_xfel_snap(r_ns, r_hm, sp, p_ns, p_hm, E_keV, z_eff):
        R_cur = p_ns["R"]
        M_ns = float(np.sum(p_ns["rho"] * vol_u100 * R_cur**3))
        rho_hm_raw = np.interp(p_ns["xi"], p_hm["xi"], p_hm["rho"]) * (p_hm["R"] / R_cur) ** 3
        rho_hm_ex = rho_hm_raw * (M_ns / float(np.sum(rho_hm_raw * vol_u100 * R_cur**3)))
        rho_unif = np.full_like(p_ns["rho"], M_ns / ((4.0 * np.pi / 3.0) * R_cur**3))
        r_liq, rho_liq, p_liq = compute_kirkwood_bethe_liquid_shell(r_ns["hist"], r_ns["wp"], p_ns["t"])
        h_ns_L = forward_hologram(p_ns["r"], p_ns["rho"], R_cur, sp, E_keV, z_eff, prop, r_ns["wp"], 0.15, r_liq, rho_liq)
        h_ns_g = forward_hologram(p_ns["r"], p_ns["rho"], R_cur, sp, E_keV, z_eff, prop, r_ns["wp"], 0.15)
        h_hm_L = forward_hologram(p_ns["r"], rho_hm_ex,   R_cur, sp, E_keV, z_eff, prop, r_ns["wp"], 0.15, r_liq, rho_liq)
        h_un_L = forward_hologram(p_ns["r"], rho_unif,    R_cur, sp, E_keV, z_eff, prop, r_ns["wp"], 0.15, r_liq, rho_liq)
        return dict(
            CM_L=h_ns_L["C_M"], CM_g=h_ns_g["C_M"], I0_L=float(h_ns_L["I_norm"][0]),
            dI_hm=float(np.max(np.abs(h_ns_L["I_norm"] - h_hm_L["I_norm"]))),
            dI_un=float(np.max(np.abs(h_ns_L["I_norm"] - h_un_L["I_norm"]))),
            dI_sh=float(np.max(np.abs(h_ns_L["I_norm"] - h_ns_g["I_norm"]))),
            rho_lmax=float(np.max(rho_liq)),
        )

    # 5a. Hoeppe 87.6 kHz Ar (including +0.5 ns outgoing liquid shock)
    r_ns_ha, r_hm_ha = ph_map["87.6k_1.72_Ar"]["xfel_bundle"]
    s_ha_08_18 = eval_xfel_snap(r_ns_ha, r_hm_ha, "Ar", r_ns_ha["snaps"][0.8e-6], r_hm_ha["snaps"][0.8e-6], 18.0, z_eff_18)
    s_ha_min_18 = eval_xfel_snap(r_ns_ha, r_hm_ha, "Ar", r_ns_ha["peak"]["profile_at_Rmin"], r_hm_ha["peak"]["profile_at_Rmin"], 18.0, z_eff_18)
    s_ha_min_8  = eval_xfel_snap(r_ns_ha, r_hm_ha, "Ar", r_ns_ha["peak"]["profile_at_Rmin"], r_hm_ha["peak"]["profile_at_Rmin"], 8.0, z_eff_8)
    t_post_ha = r_ns_ha["t_Rmin"] + 0.5e-9
    R_post_ha = float(np.interp(t_post_ha, r_ns_ha["hist"]["t"], r_ns_ha["hist"]["R"]))
    rho_post_ha = float(np.interp(t_post_ha, r_ns_ha["hist"]["t"], r_ns_ha["hist"]["rho_avg"]))
    rl_p, rhol_p, pl_p = compute_kirkwood_bethe_liquid_shell(r_ns_ha["hist"], r_ns_ha["wp"], t_post_ha)
    rg_p = np.linspace(0, R_post_ha, 40)
    h_p18_L = forward_hologram(rg_p, np.full_like(rg_p, rho_post_ha), R_post_ha, "Ar", 18.0, z_eff_18, prop, r_ns_ha["wp"], 0.15, rl_p, rhol_p)
    h_p18_g = forward_hologram(rg_p, np.full_like(rg_p, rho_post_ha), R_post_ha, "Ar", 18.0, z_eff_18, prop, r_ns_ha["wp"], 0.15)
    h_p8_L  = forward_hologram(rg_p, np.full_like(rg_p, rho_post_ha), R_post_ha, "Ar", 8.0, z_eff_8, prop, r_ns_ha["wp"], 0.15, rl_p, rhol_p)
    h_p8_g  = forward_hologram(rg_p, np.full_like(rg_p, rho_post_ha), R_post_ha, "Ar", 8.0, z_eff_8, prop, r_ns_ha["wp"], 0.15)
    dI_sh_p18 = float(np.max(np.abs(h_p18_L["I_norm"] - h_p18_g["I_norm"])))
    dI_sh_p8  = float(np.max(np.abs(h_p8_L["I_norm"] - h_p8_g["I_norm"])))
    assert s_ha_08_18["dI_hm"] < 1e-4, f"Hoeppe Ar R=0.8um 18keV dI_hm={s_ha_08_18['dI_hm']}"
    assert s_ha_min_18["CM_g"] < 0.001 and s_ha_min_18["CM_L"] > 0.015 and s_ha_min_18["I0_L"] < 0.985
    assert s_ha_min_8["CM_L"] > 0.04 and s_ha_min_8["dI_sh"] > 50.0 * s_ha_min_8["CM_g"]
    assert s_ha_min_8["rho_lmax"] > 1500.0
    assert dI_sh_p18 > 0.035 and dI_sh_p8 > 0.12
    print(f"  Hoeppe 87.6kHz Ar: R=0.8um dI_hm={s_ha_08_18['dI_hm']*100:.4f}% (18keV); R_min CM_g={s_ha_min_18['CM_g']*100:.2f}% vs CM_L={s_ha_min_18['CM_L']*100:.2f}% (18keV) & {s_ha_min_8['CM_L']*100:.2f}% (8keV, I0={s_ha_min_8['I0_L']:.3f}, rho_lmax={s_ha_min_8['rho_lmax']:.0f}); +0.5ns sh dI={dI_sh_p18*100:.2f}%(18keV)/{dI_sh_p8*100:.2f}%(8keV) [PASS]")

    # 5b. Hoeppe 87.6 kHz Xe
    r_ns_hx, r_hm_hx = ph_map["87.6k_1.72_Xe"]["xfel_bundle"]
    s_hx_min_8 = eval_xfel_snap(r_ns_hx, r_hm_hx, "Xe", r_ns_hx["peak"]["profile_at_Rmin"], r_hm_hx["peak"]["profile_at_Rmin"], 8.0, z_eff_8)
    assert s_hx_min_8["CM_g"] > 5.0 * s_ha_min_8["CM_g"]
    print(f"  Hoeppe 87.6kHz Xe: R_min 8keV CM_g={s_hx_min_8['CM_g']*100:.2f}% ({s_hx_min_8['CM_g']/s_ha_min_8['CM_g']:.1f}x Ar), CM_L={s_hx_min_8['CM_L']*100:.2f}% [PASS]")

    # 5c. Classic 26.5 kHz Xe (Pa=1.35 bar): Pre-minimum wave-launching window R in [1.0, 2.0] um!
    r_ns_cx, r_hm_cx = ph_map["26.5k_1.35_Xe"]["xfel_bundle"]
    s_cx_20_8 = eval_xfel_snap(r_ns_cx, r_hm_cx, "Xe", r_ns_cx["snaps"][2.0e-6], r_hm_cx["snaps"][2.0e-6], 8.0, z_eff_8)
    s_cx_10_8 = eval_xfel_snap(r_ns_cx, r_hm_cx, "Xe", r_ns_cx["snaps"][1.0e-6], r_hm_cx["snaps"][1.0e-6], 8.0, z_eff_8)
    s_cx_min_8 = eval_xfel_snap(r_ns_cx, r_hm_cx, "Xe", r_ns_cx["peak"]["profile_at_Rmin"], r_hm_cx["peak"]["profile_at_Rmin"], 8.0, z_eff_8)
    s_cx_Tc_8 = eval_xfel_snap(r_ns_cx, r_hm_cx, "Xe", r_ns_cx["peak"]["profile_at_Tcore"], r_hm_cx["peak"]["profile_at_Tcore"], 8.0, z_eff_8)
    th, Rh, Uh = r_ns_cx["hist"]["t"], r_ns_cx["hist"]["R"], r_ns_cx["hist"]["U_w"]
    m12 = (Uh < 0) & (Rh >= 1.0e-6) & (Rh <= 2.0e-6)
    dt_12_ns = float(np.max(th[m12]) - np.min(th[m12])) * 1e9
    assert s_cx_20_8["dI_hm"] > 0.015 and s_cx_10_8["dI_hm"] > 0.008 and s_cx_20_8["dI_un"] > 0.04
    assert s_cx_min_8["CM_g"] > 0.06 and s_cx_min_8["I0_L"] < 0.82
    assert dt_12_ns > 0.8
    print(f"  Classic 26.5kHz Xe (8keV): R=2.0um dI_hm={s_cx_20_8['dI_hm']*100:.2f}% (dI_un={s_cx_20_8['dI_un']*100:.2f}%), R=1.0um dI_hm={s_cx_10_8['dI_hm']*100:.2f}%, window={dt_12_ns:.2f}ns; R_min CM_g={s_cx_min_8['CM_g']*100:.2f}%, CM_L={s_cx_min_8['CM_L']*100:.2f}%, I0={s_cx_min_8['I0_L']:.3f}; T_core dI_hm={s_cx_Tc_8['dI_hm']*100:.2f}% [PASS]")

    elapsed = time.time() - t0_all
    assert elapsed < 300.0, f"Runtime exceeded 5-min limit: {elapsed:.1f}s"
    print(f"\nALL VERIFICATION ASSERTIONS PASSED (wall-clock: {elapsed:.2f} s < 300 s).")


if __name__ == "__main__":
    main()
