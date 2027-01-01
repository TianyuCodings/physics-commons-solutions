#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-5796 (PC-005796):
"Low-energy cosmic-ray release from supernova remnants entering the radiative phase."

Dependencies: Python 3 standard library, numpy, scipy only (zero network calls).
Reproduces every analytical theorem, hydrodynamic benchmark, coupled 1D spherical
(r, p_n, t) CR Fokker-Planck + two-fluid ion-neutral damped Alfven wave PDE result,
E_rec transport ratios, E_min sensitivity sweep, integral-limit-independent spectral
diagnostics, Voyager 1 / Tatischeff et al. (2021) Table 2 slope comparison, parameter
sensitivity sweep, and grid-refinement convergence check reported in SOLUTION.md.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import erf, digamma

def _effective_cpus():
    """Return cgroup-aware usable CPU count without oversubscribing container quotas."""
    n = len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else (os.cpu_count() or 1)
    try:
        with open("/sys/fs/cgroup/cpu.max") as f:
            parts = f.read().split()
            if len(parts) == 2 and parts[0] != "max":
                q, p = int(parts[0]), int(parts[1])
                if q > 0 and p > 0:
                    n = min(n, max(1, q // p))
    except OSError:
        try:
            with open("/sys/fs/cgroup/cpu/cpu.cfs_quota_us") as fq, open("/sys/fs/cgroup/cpu/cpu.cfs_period_us") as fp:
                q, p = int(fq.read().strip()), int(fp.read().strip())
                if q > 0 and p > 0:
                    n = min(n, max(1, q // p))
        except OSError:
            pass
    return max(1, n)

# ==============================================================================
# Physical Constants (CGS)
# ==============================================================================
c = 2.99792458e10
m_p = 1.67262192e-24
m_e = 9.10938370e-28
e_cgs = 4.80320425e-10
hbar = 1.054571817e-27
k_B = 1.380649e-16
eV = 1.602176634e-12
MeV = 1.0e6 * eV
GeV = 1.0e9 * eV
yr = 3.15576e7
kyr = 1.0e3 * yr
pc = 3.08567758e18
M_sun = 1.98847e33
sigma_T = 6.65245873e-25
alpha_f = 1.0 / 137.035999
mb = 1.0e-27
chi_He = 0.10
mu_H = 1.0 + 4.0 * chi_He  # 1.40 mass per H nucleus

# (name, Z, A, Q_hot_1e6K, Q_hot_1e7K) anchored to Tatischeff et al. (2021) Table 3
SPECIES = [
    ("H",   1,  1,  1.0,  1.0),
    ("He",  2,  4,  2.0,  2.0),
    ("C",   6, 12,  4.4,  6.0),
    ("O",   8, 16,  6.0,  8.0),
    ("Ne", 10, 20,  7.9,  9.8),
    ("Si", 14, 28,  7.4, 12.5),
    ("Fe", 26, 56,  9.2, 19.4),
]

# Precompute Bloch B'(y) = 2[psi(1) - Re psi(1 + iy)] on fine log grid (<1e-8 error)
_Y_BLOCH = np.concatenate([[0.0], np.geomspace(1e-5, 200.0, 2000)])
_BP_BLOCH = 2.0 * (digamma(1.0) - np.real(digamma(1.0 + 1j * _Y_BLOCH)))

def bloch_Bprime(y):
    return np.interp(y, _Y_BLOCH, _BP_BLOCH)

# ==============================================================================
# MODULE 1: Radiative SNR Hydrodynamics, Magnetically-Limited Shell Collapse,
#           and Non-Equilibrium H Cooling & Self-Shielded Recombination
# ==============================================================================
def cooling_function_cie(T):
    """Smooth solar-metallicity CIE cooling curve Lambda(T) [erg cm^3 s^-1]."""
    T_cl = np.maximum(T, 100.0)
    logT = np.log10(T_cl)
    lam_metal = 1.1e-22 * (T_cl / 1.0e6) ** (-0.7)
    lam_ff = 2.3e-24 * (T_cl / 1.0e6) ** 0.5
    lam_hi = np.sqrt(lam_metal**2 + lam_ff**2)
    lam_hi = 1.0 / (1.0 / lam_hi + 1.0 / 6.0e-22)
    w_hi = 0.5 * (1.0 + np.tanh((logT - 4.75) / 0.25))
    lam_lya = 2.0e-22 * np.exp(-1.18e5 / T_cl) * (1.0e4 / T_cl) ** 0.5
    lam_fs = 2.0e-26 * np.exp(-92.0 / T_cl) * (T_cl / 1000.0) ** 0.2
    return w_hi * lam_hi + (1.0 - w_hi) * (lam_lya + lam_fs)

def alpha_B_H(T):
    """Case-B radiative recombination coefficient for H+ [cm^3 s^-1]."""
    T4 = np.clip(T / 1.0e4, 0.01, 100.0)
    return 2.54e-13 * (T4 ** (-0.8163 - 0.0208 * np.log(T4)))

def q_coll_H(T):
    """Collisional ionization rate coefficient H0 + e -> H+ + 2e [cm^3 s^-1]."""
    T = np.maximum(T, 100.0)
    return 5.85e-11 * np.sqrt(T) / (1.0 + np.sqrt(T / 1.0e5)) * np.exp(-157809.1 / T)

def rankine_hugoniot(M, gamma=5.0 / 3.0):
    M2 = np.maximum(M, 1.0) ** 2
    r_sub = ((gamma + 1.0) * M2) / ((gamma - 1.0) * M2 + 2.0)
    T2_T1 = (((gamma - 1.0) * M2 + 2.0) * (2.0 * gamma * M2 - (gamma - 1.0))) / (((gamma + 1.0) ** 2) * M2)
    return r_sub, T2_T1

def shock_ionizing_photon_flux(v_sh, n_H0, eta_rad=1.0):
    """Radiative-shock LyC ionizing photon flux (calibrated to Sarkar et al. 2021)."""
    v100 = v_sh / 1.0e7
    U_ion = 0.35 * (v100 ** 2.3) * 0.5 * (1.0 + np.tanh((v100 - 0.85) / 0.15))
    return eta_rad * U_ion * n_H0 * v_sh

def shell_compression_ratio(v_sh, n_H0, B_0, T_sh, x_i, f_B_perp=2.0 / 3.0, r_sub_min=1.05):
    """Exact magnetically-limited shell compression chi_sh from total pressure balance."""
    rho_0 = mu_H * m_p * n_H0
    P_ram = rho_0 * v_sh**2
    P_th_c = n_H0 * (1.0 + x_i + chi_He) * k_B * T_sh
    P_mag_c = f_B_perp * (B_0**2) / (8.0 * np.pi)
    if P_mag_c > 1e-30:
        disc = P_th_c**2 + 4.0 * P_mag_c * (P_ram + P_mag_c)
        chi = (-P_th_c + np.sqrt(disc)) / (2.0 * P_mag_c)
    else:
        chi = P_ram / max(P_th_c, 1e-30)
    return np.maximum(chi, r_sub_min)

class RadiativeSNR:
    """1D spherical SNR hydro (FE -> ST -> Rapid Cooling -> PDS -> MCS) + NEI shell recombination."""
    def __init__(self, name, E_SN=1.0e51, M_ej_Msun=1.4, n_H0=1.0, B_0_uG=5.0,
                 T_0=8000.0, x_i0=0.9, f_B_perp=2.0 / 3.0, T_floor=1000.0):
        self.name = name
        self.E_SN = E_SN
        self.M_ej = M_ej_Msun * M_sun
        self.n_H0 = n_H0
        self.rho_0 = mu_H * m_p * n_H0
        self.B_0 = B_0_uG * 1.0e-6
        self.T_0 = T_0
        self.x_i0 = x_i0
        self.f_B_perp = f_B_perp
        self.T_floor = min(T_floor, T_0)
        self.P_0 = n_H0 * (1.0 + x_i0 + chi_He) * k_B * T_0
        self.c_s0 = np.sqrt((5.0 / 3.0) * self.P_0 / self.rho_0)
        self.E51 = E_SN / 1.0e51
        self.t_tr = 2.83e4 * (self.E51 ** (4.0 / 17.0)) * (n_H0 ** (-9.0 / 17.0)) * yr
        self.t_sf_cioffi = 3.61e4 * (self.E51 ** (3.0 / 14.0)) * (n_H0 ** (-4.0 / 7.0)) * yr
        self.R_ST_tr = (2.026 * E_SN / self.rho_0) ** 0.2 * (self.t_tr ** 0.4)
        self.v_ST_tr = 0.4 * self.R_ST_tr / self.t_tr
        self.is_radiative = bool(self.v_ST_tr > 2.0 * self.c_s0)
        self._solve_evolution()

    def _f_sh_smooth(self, t):
        if not self.is_radiative:
            return 0.0
        tau = t / self.t_tr
        return 0.90 * 0.5 * (1.0 + np.tanh((tau - 1.35) / 0.30))

    def _solve_evolution(self):
        R_0 = (3.0 * self.M_ej / (4.0 * np.pi * self.rho_0)) ** (1.0 / 3.0)
        v_ej = np.sqrt(2.0 * self.E_SN / self.M_ej)
        t_FE = R_0 / v_ej
        t_start = max(0.35 * t_FE, 100.0 * yr)
        if self.is_radiative:
            t_fade_est = 4.5e5 * (self.E51 ** 0.32) * (self.n_H0 ** (-0.37)) * yr
            t_end = max(12.0 * self.t_sf_cioffi, min(t_fade_est, 1.0e6 * yr))
        else:
            t_end = 3.5e5 * yr

        R_ref, P_ref, E_ref, t_ref = 10.0 * pc, 1.0e5 * M_sun * 1.0e5, self.E_SN, kyr
        f_m_ST, alpha_P_ST = 0.4168, 0.7894

        R_init = v_ej * t_start / (1.0 + (t_start / (0.75 * t_FE)) ** 2) ** 0.3
        v_init = v_ej / (1.0 + (t_start / (0.75 * t_FE)) ** 2) ** 0.3
        M_sw0 = (4.0 * np.pi / 3.0) * self.rho_0 * R_init**3
        P_init = (self.M_ej + f_m_ST * M_sw0) * v_init
        E_bub0 = max(self.E_SN - 0.5 * (self.M_ej + f_m_ST * M_sw0) * v_init**2, 0.1 * self.E_SN)
        _, T2_T1_0 = rankine_hugoniot(v_init / self.c_s0)
        T_2_init = self.T_0 * T2_T1_0

        def rhs(tau_kyr, u):
            t = tau_kyr * t_ref
            R = max(u[0], 1e-4) * R_ref
            P_mom = max(u[1], 1e-6) * P_ref
            E_bub = max(u[2], 1e-6) * E_ref
            T_sh = np.exp(np.clip(u[3], np.log(self.T_floor * 0.8), np.log(1e10)))
            x_i = np.clip(u[4], 1e-5, 1.0)

            M_sw = (4.0 * np.pi / 3.0) * self.rho_0 * R**3
            f_sh = self._f_sh_smooth(t)
            w_rad = f_sh / 0.90
            f_m = f_m_ST + (1.0 - f_m_ST) * w_rad
            alpha_P = alpha_P_ST + (1.0 - alpha_P_ST) * w_rad
            v = P_mom / (self.M_ej + f_m * M_sw)

            V_snr = (4.0 * np.pi / 3.0) * R**3
            P_bub = (2.0 / 3.0) * E_bub / V_snr
            P_ext = self.P_0 + self.f_B_perp * (self.B_0**2) / (8.0 * np.pi)

            dP_raw = 4.0 * np.pi * R**2 * (alpha_P * P_bub - P_ext)
            v_floor = max(1.0 * self.c_s0, 1.5e6)
            w_brake = 0.5 * (1.0 + np.tanh((v - v_floor) / (0.25 * v_floor)))
            dP_dt = w_brake * dP_raw if dP_raw < 0 else dP_raw

            H_shock = 0.5 * f_m * (v**2) * (4.0 * np.pi * R**2 * self.rho_0 * v)
            frac_to_bub = 1.0 - w_rad
            r_sub, T2_T1 = rankine_hugoniot(max(v / self.c_s0, 1.0))
            T_2 = self.T_0 * T2_T1

            n_bub = max(self.n_H0 * (1.0 - f_sh), 0.05 * self.n_H0)
            T_bub = max(P_bub / (n_bub * (2.0 + chi_He) * k_B), self.T_0)

            if self.is_radiative:
                L_bub = V_snr * (n_bub**2) * (1.0 + 2.0 * chi_He) * cooling_function_cie(T_bub)
                E_bub_floor = 0.22 * self.E_SN * (self.R_ST_tr / max(R, self.R_ST_tr))**2
                w_cool_avail = 0.5 * (1.0 + np.tanh((E_bub - E_bub_floor) / (0.04 * self.E_SN)))
                EM_outer = 2.07 * V_snr * (self.n_H0**2) * ((1.0 - 0.85 * w_rad) ** 1.5)
                L_outer = w_cool_avail * EM_outer * (1.0 + 2.0 * chi_He) * cooling_function_cie(max(T_2, 2.0e4))
                L_shock_rad = (1.0 - frac_to_bub) * max(H_shock - P_ext * 4.0 * np.pi * R**2 * v, 0.0)
                L_tot_rad = L_bub + L_outer + L_shock_rad
            else:
                L_bub = 2.07 * V_snr * (self.n_H0**2) * (1.0 + 2.0 * chi_He) * cooling_function_cie(max(T_2, T_bub))
                L_outer = 0.0
                L_tot_rad = L_bub

            dE_bub_dt = -2.0 * alpha_P * E_bub * (v / R) + frac_to_bub * H_shock - L_bub - L_outer

            chi_raw = shell_compression_ratio(v, self.n_H0, self.B_0, T_sh, x_i, self.f_B_perp, r_sub_min=r_sub)
            chi_eff = r_sub + w_rad * (chi_raw - r_sub)
            n_sh = chi_eff * self.n_H0
            n_e_sh = n_sh * x_i

            lam_sh = cooling_function_cie(T_sh)
            lam_fl = cooling_function_cie(self.T_floor)
            denom_th = 1.5 * (1.0 + x_i + chi_He) * k_B * T_sh
            cool_rate = (n_e_sh * lam_sh + n_sh * (1.0 - x_i) * 2.0e-26 * np.exp(-92.0 / T_sh)) / denom_th
            heat_rate = (n_e_sh * lam_fl + n_sh * (1.0 - x_i) * 2.0e-26 * np.exp(-92.0 / self.T_floor)) / denom_th
            dlnT_dt = (1.0 - w_rad) * ((T_2 / T_sh - 1.0) / max(0.1 * t, 50.0 * yr)) + w_rad * (heat_rate - cool_rate)

            N_sh = max(max(f_sh, 0.1) * self.n_H0 * R / 3.0, 1.0e15)
            sigma_ph = 6.3e-18
            tau_LyC = sigma_ph * (1.0 - x_i) * N_sh
            f_shield = (1.0 - np.exp(-min(tau_LyC, 500.0))) / tau_LyC if tau_LyC > 1e-4 else 1.0
            t_cool_2 = 1.5 * (2.0 + chi_He) * k_B * T_2 / max(4.0 * self.n_H0 * cooling_function_cie(T_2), 1e-40)
            eta_rad_sh = min(1.0, (R / max(v, 1e4)) / max(t_cool_2, 1.0)) if self.is_radiative else 0.0
            Phi_sh = shock_ionizing_photon_flux(v, self.n_H0, eta_rad=eta_rad_sh)
            Phi_bub = 0.15 * L_bub / (4.0 * np.pi * R**2 * 25.0 * eV)
            q_ph = sigma_ph * (Phi_sh + Phi_bub) * f_shield + 1.0e-16

            rec_rate = alpha_B_H(T_sh) * n_sh * (x_i ** 2)
            ion_rate = (q_coll_H(T_sh) * n_e_sh + q_ph) * (1.0 - x_i)
            dx_i_dt = (1.0 - w_rad) * ((0.9995 - x_i) / max(0.05 * t, 50.0 * yr)) + w_rad * (ion_rate - rec_rate)

            return [v * (t_ref / R_ref), dP_dt * (t_ref / P_ref), dE_bub_dt * (t_ref / E_ref),
                    dlnT_dt * t_ref, dx_i_dt * t_ref, L_tot_rad * (t_ref / E_ref)]

        u0 = [R_init / R_ref, P_init / P_ref, E_bub0 / E_ref, np.log(max(T_2_init, self.T_floor)), 0.9995, 0.0]
        tau_eval = np.geomspace(t_start / t_ref, t_end / t_ref, 1200)
        sol = solve_ivp(rhs, (t_start / t_ref, t_end / t_ref), u0, method="Radau", t_eval=tau_eval, rtol=1e-7, atol=1e-9)
        assert sol.success, f"Hydro ODE failed for {self.name}: {sol.message}"

        self.t = sol.t * t_ref
        self.R_sh = sol.y[0] * R_ref
        self.P_mom = sol.y[1] * P_ref
        self.E_bub = sol.y[2] * E_ref
        self.T_sh = np.exp(sol.y[3])
        self.x_i_sh = np.clip(sol.y[4], 1e-5, 1.0)
        self.E_rad = sol.y[5] * E_ref

        self.M_sw = (4.0 * np.pi / 3.0) * self.rho_0 * self.R_sh**3
        self.f_sh = np.array([self._f_sh_smooth(ti) for ti in self.t])
        w_rad = self.f_sh / 0.90
        f_m = f_m_ST + (1.0 - f_m_ST) * w_rad
        self.v_sh = self.P_mom / (self.M_ej + f_m * self.M_sw)
        self.P_bub = (2.0 / 3.0) * self.E_bub / ((4.0 * np.pi / 3.0) * self.R_sh**3)
        self.M_mach = np.maximum(self.v_sh / self.c_s0, 1.0)
        self.r_sub, T2_T1 = rankine_hugoniot(self.M_mach)
        self.T_2 = self.T_0 * T2_T1

        chi_raw = np.array([shell_compression_ratio(vi, self.n_H0, self.B_0, Ti, xi, self.f_B_perp, r_sub_min=rs)
                            for vi, Ti, xi, rs in zip(self.v_sh, self.T_sh, self.x_i_sh, self.r_sub)])
        self.chi_sh = self.r_sub + w_rad * (chi_raw - self.r_sub)
        self.n_sh = self.chi_sh * self.n_H0
        f_mass_zone = np.maximum(self.f_sh, 0.50)
        self.dR_sh = np.minimum(f_mass_zone * self.R_sh / (3.0 * self.chi_sh), 0.15 * self.R_sh)
        self.R_in = self.R_sh - self.dR_sh

        V_in = (4.0 * np.pi / 3.0) * self.R_in**3
        M_in = np.maximum((1.0 - f_mass_zone) * self.M_sw, 0.05 * self.M_sw)
        self.n_bub = M_in / (mu_H * m_p * V_in)
        self.T_bub = np.maximum(self.P_bub / (self.n_bub * (2.0 + chi_He) * k_B), self.T_0)

        B_comp = self.B_0 * np.sqrt((1.0 - self.f_B_perp) + self.f_B_perp * self.chi_sh**2)
        B_bell = np.sqrt(8.0 * np.pi * 0.5 * 33.0 * (self.v_sh / c) * 0.02 * self.rho_0 * self.v_sh**2 / 10.0)
        self.B_sh = np.maximum(B_comp, B_bell)
        self.B_bub = np.maximum(self.B_0, self.B_0 * np.sqrt(11.0) * (self.n_bub / (4.0 * self.n_H0)) ** (2.0 / 3.0))

        # Upstream UV photoionization precursor (Sarkar et al. 2021 Sec. 3.4)
        t_cool_2 = 1.5 * (2.0 + chi_He) * k_B * self.T_2 / np.maximum(4.0 * self.n_H0 * cooling_function_cie(self.T_2), 1e-40)
        eta_rad = np.minimum(1.0, (self.R_sh / np.maximum(self.v_sh, 1e4)) / np.maximum(t_cool_2, 1.0)) if self.is_radiative else np.zeros_like(self.t)
        Phi_sh = shock_ionizing_photon_flux(self.v_sh, self.n_H0, eta_rad=eta_rad**2)
        dt = np.diff(self.t, prepend=self.t[0])
        N_uv_cum = np.cumsum(4.0 * np.pi * (self.R_sh ** 2) * Phi_sh * dt)
        self.N_uv_tot = float(N_uv_cum[-1])
        if self.x_i0 < 0.99 and self.is_radiative:
            r_if = (self.R_ST_tr**3 + 3.0 * N_uv_cum / (4.0 * np.pi * self.n_H0 * (1.0 - self.x_i0))) ** (1.0 / 3.0)
            self.r_if = np.maximum(r_if, self.R_sh)
        else:
            self.r_if = self.R_sh.copy()
        x_up = np.zeros_like(self.t)
        x_up[0] = self.x_i0
        for k in range(1, len(self.t)):
            dt_k = self.t[k] - self.t[k - 1]
            U_k = Phi_sh[k] / max(self.n_H0 * self.v_sh[k], 1.0)
            if U_k > 0.3:
                x_up[k] = min(1.0, self.x_i0 + (1.0 - self.x_i0) * min(U_k, 1.0))
            elif self.R_sh[k] < self.r_if[k] and x_up[k - 1] > self.x_i0:
                aB = alpha_B_H(max(self.T_0, 8000.0))
                dx = max(x_up[k - 1] - self.x_i0, 0.0)
                x_up[k] = self.x_i0 + dx / (1.0 + aB * self.n_H0 * dx * dt_k)
            else:
                x_up[k] = self.x_i0
        self.x_i_up = x_up

# ==============================================================================
# MODULE 2: Microphysics & Coupled 1D Spherical CR + Two-Fluid Wave PDE Solver
# ==============================================================================
def beta_gamma_E_from_pn(p_n):
    x = p_n / (m_p * c)
    gamma = np.sqrt(1.0 + x**2)
    beta = x / gamma
    return beta, gamma, (m_p * c**2 * x**2 / (gamma + 1.0)) / MeV

def pn_from_E_MeVn(E_MeVn):
    E_erg = np.asarray(E_MeVn, dtype=float) * MeV
    gamma = 1.0 + E_erg / (m_p * c**2)
    return m_p * c * np.sqrt(np.maximum(0.0, (E_erg / (m_p * c**2)) * (gamma + 1.0)))

def Q_brown_moak(beta, Z, use_Zeff=True):
    """Mannheim & Schlickeiser (1994) Eq. 4.34 effective charge."""
    if not use_Zeff:
        return np.full_like(beta, float(Z), dtype=float)
    if Z == 1:
        return np.maximum(1.0 - np.exp(-137.0 * beta), 0.2)
    return np.clip(Z * (1.0 - 1.034 * np.exp(-137.0 * beta * (Z ** (-0.688)))), 1.0, float(Z))

def Q_eff_species(beta, Z, Q_hot_1e6, Q_hot_1e7, x_i, T, use_Zeff=True):
    Q_bm = Q_brown_moak(beta, Z, use_Zeff=use_Zeff)
    if not use_Zeff:
        return np.broadcast_to(Q_bm, np.broadcast(beta, x_i, T).shape).copy()
    logT = np.log10(np.maximum(T, 1e3))
    w_hot = 0.5 * (1.0 + np.tanh((logT - 5.3) / 0.35)) * (x_i ** 4)
    w_1e7 = np.clip((logT - 6.0) / 1.0, 0.0, 1.0)
    Q_th = Q_hot_1e6 + w_1e7 * (Q_hot_1e7 - Q_hot_1e6)
    return np.maximum(Q_bm, w_hot * Q_th)

def precompute_neutral_and_nuclear_rates(pn_c, Z, A, use_Zeff=True):
    beta, gamma, E_MeVn = beta_gamma_E_from_pn(pn_c)
    beta = np.maximum(beta, 1e-6)
    Q_bm = Q_brown_moak(beta, Z, use_Zeff=use_Zeff)
    M = A * m_p
    Q_max = (2.0 * m_e * c**2 * beta**2 * gamma**2) / (1.0 + 2.0 * gamma * m_e / M + (m_e / M)**2)
    B_prime = bloch_Bprime(alpha_f * Q_bm / beta)
    beta0 = 0.01
    Q_bm0 = float(Q_brown_moak(np.array([beta0]), Z, use_Zeff=use_Zeff)[0])
    Bp0 = float(bloch_Bprime(alpha_f * Q_bm0 / beta0))

    rates_s = []
    for z_s, I_s_eV in [(1.0, 19.0), (2.0, 44.0)]:
        I_s = I_s_eV * eV
        B_s = np.log(np.maximum(1.0, 2.0 * m_e * c**2 * beta**2 * Q_max / (I_s**2 * np.maximum(1.0 - beta**2, 1e-12)))) - 2.0 * beta**2
        L_bb = np.maximum(0.0, B_s + B_prime)
        dE_hi = (0.75 * c * sigma_T * m_e * c**2 / beta) * (Q_bm**2) * z_s * L_bb
        L0 = max(1.0, np.log(4.0 * (m_e * c**2)**2 * (beta0**4) / (I_s**2)) + Bp0)
        dE_lo = (0.75 * c * sigma_T * m_e * c**2 / beta0) * (Q_bm0**2) * z_s * L0 * (beta / beta0)**2
        dE_tot_per_n = (dE_hi * dE_lo) / np.sqrt(dE_hi**2 + dE_lo**2 + 1e-300)
        rates_s.append(dE_tot_per_n / (float(A) * beta * c))

    dpn_per_nHI, dpn_per_nHeI = rates_s
    if A == 1:
        dpn_per_nH_pp = (0.65 * c * 3.0e-26 * (E_MeVn * MeV) * np.where(E_MeVn > 280.0, 1.0, 0.0)) / (beta * c)
        frag_per_nH = np.zeros_like(pn_c)
    else:
        dpn_per_nH_pp = np.zeros_like(pn_c)
        sig_hi = 45.0 * (A ** 0.7) * (1.0 + 0.016 * np.sin(1.3 - 2.63 * np.log(A))) * mb
        T_MeV = np.maximum(E_MeVn, 1.0)
        mod = np.where(E_MeVn < 2000.0, 1.0 - 0.62 * np.exp(-T_MeV / 200.0) * np.sin(10.9 * (T_MeV ** (-0.28))), 1.0)
        frag_per_nH = 1.3 * beta * c * np.where(E_MeVn > 10.0, sig_hi * np.maximum(mod, 0.1), 0.0)
    return dpn_per_nHI, dpn_per_nHeI, dpn_per_nH_pp, frag_per_nH

def fast_loss_rates(beta_c, gamma_c, Z, A, Q_hot6, Q_hot7, n_H, x_i, T, precomp, use_Zeff=True):
    dpn_per_nHI, dpn_per_nHeI, dpn_per_nH_pp, frag_per_nH = precomp
    beta, gamma = beta_c[None, :], gamma_c[None, :]
    Q_eff = Q_eff_species(beta, Z, Q_hot6, Q_hot7, x_i, T, use_Zeff=use_Zeff)
    He_ion = np.where(T > 3.5e4, 1.0, 0.0)
    n_e = n_H * (x_i + 2.0 * chi_He * He_ion)
    n_HI = n_H * np.maximum(0.0, 1.0 - x_i)
    n_HeI = n_H * chi_He * (1.0 - He_ion)

    beta_e = np.sqrt(2.0 * k_B * T / (m_e * c**2))
    x = beta / beta_e
    M = A * m_p
    W_e = np.maximum(erf(x) - (2.0 / np.sqrt(np.pi)) * (1.0 + m_e / M) * x * np.exp(-np.minimum(x**2, 200.0)), 0.0)
    omega_p = np.sqrt(4.0 * np.pi * np.maximum(n_e, 1e-12) * e_cgs**2 / m_e)
    lnL_coul = np.clip(np.log(2.0 * m_e * (beta**2 + beta_e**2) * (c**2) * gamma / (hbar * omega_p)) - 0.5 * beta**2, 10.0, 45.0)
    dpn_coul = ((1.5 * sigma_T * m_e * c**2 * lnL_coul) / (float(A) * (beta**2))) * (Q_eff**2) * n_e * W_e

    abs_dpn_dt = dpn_coul + n_HI * dpn_per_nHI[None, :] + n_HeI * dpn_per_nHeI[None, :] + n_H * dpn_per_nH_pp[None, :]
    return abs_dpn_dt, n_H * frag_per_nH[None, :], Q_eff

def solve_two_fluid_alfven_vec(k_grid, B, n_H, x_i, T, polish=True):
    """Exact cubic two-fluid ion-neutral Alfven dispersion relation (Recchia et al. 2022 Eq. 4; Pinto & Galli 2008)."""
    sv_Hp_H = 0.649e-9 * (np.maximum(T, 100.0) ** 0.375)
    sv_Hp_He = 1.48e-9
    He_neut = np.where(T > 3.5e4, 0.0, 1.0)
    x_nH = np.maximum(0.0, 1.0 - x_i)
    n_i = np.maximum(n_H * x_i, 1e-12 * n_H)
    nu_in = (0.5 * x_nH * sv_Hp_H + (4.0 * chi_He * He_neut / 5.0) * sv_Hp_He) * n_H
    eps = x_i / np.maximum(x_nH + 4.0 * chi_He * He_neut, 1e-12)
    v_Ai = B / np.sqrt(4.0 * np.pi * m_p * n_i)
    v_An = B / np.sqrt(4.0 * np.pi * mu_H * m_p * n_H)
    w_k = k_grid * v_Ai

    a2 = -nu_in * (1.0 + eps)
    a1 = w_k**2
    a0 = -nu_in * eps * a1
    p = a1 - (a2**2) / 3.0
    q = (2.0 * a2**3) / 27.0 - (a2 * a1) / 3.0 + a0
    disc = (0.5 * q)**2 + (p / 3.0)**3

    is_evan = (disc <= 0.0) & (nu_in > 1e-25) & (eps < 0.125)
    sqrt_disc = np.sqrt(np.maximum(disc, 0.0))
    u_c = np.cbrt(-0.5 * q + sqrt_disc)
    v_c = np.cbrt(-0.5 * q - sqrt_disc)
    denom_uv = u_c**2 - u_c * v_c + v_c**2
    u_plus_v = np.where(denom_uv > 1e-300, -q / np.maximum(denom_uv, 1e-300), u_c + v_c)
    gamma_prop = -0.5 * u_plus_v - a2 / 3.0
    omega_prop = (0.5 * np.sqrt(3.0)) * np.abs(u_c - v_c)

    omega_r = omega_prop.copy()
    Gamma_IN = np.maximum(gamma_prop, 0.0)
    if np.any(is_evan):
        p_e = p[is_evan]
        q_e = q[is_evan]
        a2_e = np.broadcast_to(a2, is_evan.shape)[is_evan]
        r_tri = np.sqrt(np.maximum(-p_e / 3.0, 1e-300))
        phi = np.arccos(np.clip(-0.5 * q_e / np.maximum(r_tri**3, 1e-300), -1.0, 1.0)) / 3.0
        r1 = 2.0 * r_tri * np.cos(phi) - a2_e / 3.0
        r2 = 2.0 * r_tri * np.cos(phi + 2.0 * np.pi / 3.0) - a2_e / 3.0
        r3 = 2.0 * r_tri * np.cos(phi + 4.0 * np.pi / 3.0) - a2_e / 3.0
        omega_r[is_evan] = 0.0
        Gamma_IN[is_evan] = np.maximum(np.minimum(r1, np.maximum(r2, r3)), 0.0)

    if polish:
        w_c = omega_r - 1j * Gamma_IN
        for _ in range(2):
            P = w_c * (w_c**2 - w_k**2) + 1j * nu_in * ((1.0 + eps) * w_c**2 - eps * w_k**2)
            dP = 3.0 * w_c**2 - w_k**2 + 2j * nu_in * (1.0 + eps) * w_c
            w_c = np.where(nu_in > 1e-25, w_c - P / np.where(np.abs(dP) > 1e-300, dP, 1.0), w_c)
        omega_r = np.where(is_evan, 0.0, np.maximum(np.real(w_c), 0.0))
        Gamma_IN = np.maximum(-np.imag(w_c), 0.0)

    Gamma_IN = np.where(nu_in < 1e-25, 0.0, Gamma_IN)
    v_A_eff = np.where(nu_in < 1e-25, v_An, omega_r / np.maximum(k_grid, 1e-30))
    return omega_r, Gamma_IN, v_A_eff, nu_in, eps, is_evan

def solve_tridiag_vec(a, b, c_diag, d):
    N = b.shape[0]
    cp = np.empty_like(c_diag)
    dp = np.empty_like(d)
    cp[0] = c_diag[0] / b[0]
    dp[0] = d[0] / b[0]
    for i in range(1, N):
        denom = b[i] - a[i] * cp[i - 1]
        cp[i] = c_diag[i] / denom
        dp[i] = (d[i] - a[i] * dp[i - 1]) / denom
    x = np.empty_like(d)
    x[-1] = dp[-1]
    for i in range(N - 2, -1, -1):
        x[i] = dp[i] - cp[i] * x[i + 1]
    return x

def run_snr_cr_simulation(
    snr: RadiativeSNR,
    species_list=SPECIES,
    alpha_dsa=4.2,
    xi_CR_0=0.01,
    xi_vel_beta=0.0,
    radiative_dsa="active",
    kappa_geom=1.0 / 3.0,
    ism_diff_model="kraichnan",
    chi_esc=0.15,
    use_Zeff=True,
    N_cav=28, N_sh=36, N_up=24,
    N_p=100,
    N_t=400,
):
    t0_wall = time.time()
    Nr = N_cav + N_sh + N_up
    E_min_grid, E_max_grid = 5.0e-3, 1.0e5
    pn_edges = np.geomspace(pn_from_E_MeVn(E_min_grid), pn_from_E_MeVn(E_max_grid), N_p + 1)
    pn_c = np.sqrt(pn_edges[:-1] * pn_edges[1:])
    dP_nuc = (4.0 * np.pi / 3.0) * (pn_edges[1:]**3 - pn_edges[:-1]**3)
    dlnp = np.log(pn_edges[1:] / pn_edges[:-1])
    beta_c, gamma_c, E_c = beta_gamma_E_from_pn(pn_c)
    _, _, E_f = beta_gamma_E_from_pn(pn_edges)
    dE_bin = E_f[1:] - E_f[:-1]

    t_start = max(0.5 * kyr, snr.t[0])
    t_stop = snr.t[-1]
    t_grid = np.geomspace(t_start, t_stop, N_t + 1)

    u1_b = np.linspace(0.0, 1.0, N_cav + 1)[:-1]
    u2_b = np.linspace(0.0, 1.0, N_sh + 1)[:-1]
    s2_b = 1.0 - (1.0 - u2_b) ** 1.35
    u3_b = np.linspace(0.0, 1.0, N_up + 1) ** 1.6

    def build_mesh(R_in, R_sh):
        return np.concatenate([R_in * u1_b, R_in + s2_b * (R_sh - R_in), R_sh + (chi_esc * R_sh) * u3_b])

    def ih(arr):
        return np.interp(t_grid, snr.t, arr)

    R_sh_t, R_in_t, v_sh_t = ih(snr.R_sh), ih(snr.R_in), ih(snr.v_sh)
    r_sub_t, chi_sh_t, f_sh_t = ih(snr.r_sub), ih(snr.chi_sh), ih(snr.f_sh)
    n_sh_t, T_sh_t, x_i_sh_t, B_sh_t = ih(snr.n_sh), ih(snr.T_sh), ih(snr.x_i_sh), ih(snr.B_sh)
    n_bub_t, T_bub_t, B_bub_t, P_bub_t = ih(snr.n_bub), ih(snr.T_bub), ih(snr.B_bub), ih(snr.P_bub)
    x_i_up_t, r_if_t, M_mach_t = ih(snr.x_i_up), ih(snr.r_if), ih(snr.M_mach)

    def D_ISM_func(R_GV, beta_val):
        if ism_diff_model == "tatischeff21":
            return 1.1e28 * (beta_val ** (-0.5)) * (R_GV ** 0.63) / (1.0 + (R_GV / 312.0) ** 3.0) ** 0.1
        return 1.0e28 * beta_val * ((R_GV / 10.0) ** 0.5)

    R_p_GV = pn_c * c / GeV
    log_Rw = np.log(R_p_GV)

    def shock_injection_spectrum(k_step, Z, A, Q_hot6, Q_hot7):
        v_s, R_s, r_s, M_s, t_cur, x_up = v_sh_t[k_step], R_sh_t[k_step], r_sub_t[k_step], M_mach_t[k_step], t_grid[k_step], x_i_up_t[k_step]
        v_Ai_up = snr.B_0 / np.sqrt(4.0 * np.pi * m_p * max(snr.n_H0 * x_up, 1e-12 * snr.n_H0))
        if M_s < 2.0 or (x_up < 0.5 and v_s < 1.25 * v_Ai_up):
            return np.zeros(N_p), np.zeros(N_p), 0.0, False
        if radiative_dsa == "quenched" and snr.is_radiative and (t_cur > snr.t_sf_cioffi):
            return np.zeros(N_p), np.zeros(N_p), 0.0, False

        if radiative_dsa == "hard" and snr.is_radiative and f_sh_t[k_step] > 0.2:
            alpha = alpha_dsa - 0.7 * (f_sh_t[k_step] / 0.9)
        else:
            alpha = max(alpha_dsa, 3.0 * r_s / max(r_s - 1.0, 0.2))

        xi_t = np.clip(xi_CR_0 * ((v_s / 1.0e8) ** xi_vel_beta), 1e-5, 0.10)
        E_inj_MeVn = np.clip(2.0 * m_p * (v_s**2) / MeV, E_min_grid, 0.5)
        pn_inj = pn_from_E_MeVn(E_inj_MeVn)

        R_bell_GV = 2.0e4 * (xi_t / 0.01) * ((v_s / 1e8) ** 2) * (R_s / (10.0 * pc)) * np.sqrt(snr.n_H0)
        R_age_GV = (e_cgs * B_sh_t[k_step] / c) * (v_s**2 * t_cur / 10.0) * (c / GeV)
        R_max_GV = min(R_bell_GV, R_age_GV, 1.0e5)
        if x_up < 0.995:
            T4_up = max(snr.T_0 / 1.0e4, 0.1)
            R_in_GV = 4.7 * (xi_t / 0.01) * ((v_s / 1.0e7) ** 3) * (T4_up ** (-0.4)) * (np.sqrt(max(x_up, 1e-4)) / max(1.0 - x_up, 1e-4)) / np.sqrt(snr.n_H0)
            R_max_GV = min(R_max_GV, R_in_GV)
        if R_max_GV < 1.0e-4:
            return np.zeros(N_p), np.zeros(N_p), R_max_GV, False

        mask_p = pn_c >= pn_inj
        if not np.any(mask_p):
            return np.zeros(N_p), np.zeros(N_p), R_max_GV, False

        shape_p_ref = np.where(mask_p, (pn_c / (m_p * c)) ** (-alpha), 0.0)
        I_P_ref = (1.0 / 3.0) * np.sum(dP_nuc * shape_p_ref * pn_c * beta_c * c)
        A_p = (xi_t * snr.rho_0 * v_s**2) / I_P_ref

        shape_p = shape_p_ref * np.exp(-np.minimum(R_p_GV / R_max_GV, 100.0))
        dP_sh_dlnp_p = (1.0 / 3.0) * (A_p * shape_p * dP_nuc / dlnp) * (pn_c * beta_c * c)

        Q_sh_s = Q_eff_species(beta_c, Z, Q_hot6, Q_hot7, x_i_sh_t[k_step], T_sh_t[k_step], use_Zeff=use_Zeff)
        shape_s = shape_p_ref * np.exp(-np.minimum((A / Q_sh_s) * R_p_GV / R_max_GV, 100.0))
        S_bin = (4.0 * np.pi * R_s**2) * (v_s / r_s) * (A_p * shape_s) * dP_nuc
        return S_bin, dP_sh_dlnp_p, R_max_GV, True

    I_wave_history = np.zeros((N_t, Nr, N_p), dtype=np.float32)
    vA_drift_history = np.zeros((N_t, Nr, N_p), dtype=np.float32)
    phi_sub_history = np.zeros((N_t, N_p), dtype=np.float32)
    v_eff_sh_history = np.zeros((N_t, N_p), dtype=np.float32)

    r_f_all = [build_mesh(R_in_t[k], R_sh_t[k]) for k in range(N_t + 1)]
    V_c_all = [(4.0 * np.pi / 3.0) * (r_f_all[k][1:]**3 - r_f_all[k][:-1]**3) for k in range(N_t + 1)]
    i_up0 = N_cav + N_sh
    results = {}

    for sp_idx, (sp_name, Z, A, Q_hot6, Q_hot7) in enumerate(species_list):
        is_proton = (sp_idx == 0)
        precomp = precompute_neutral_and_nuclear_rates(pn_c, Z, A, use_Zeff=use_Zeff)
        N_cell = np.zeros((Nr, N_p), dtype=np.float64)
        if is_proton:
            I_wave = np.full((Nr, N_p), 1.0e-4, dtype=np.float64)

        N_inj_cum = np.zeros(N_p)
        N_esc_cum = np.zeros(N_p)
        N_therm_cum = 0.0
        N_frag_cum = 0.0

        snap_times_kyr = [15.0, 30.0, 50.0, 80.0, 130.0, 200.0, 300.0]
        snap_indices = {int(np.argmin(np.abs(t_grid[:-1] - ts * kyr))): ts for ts in snap_times_kyr if ts * kyr <= t_stop * 1.02}
        snapshots = {}

        for k in range(N_t):
            dt = t_grid[k + 1] - t_grid[k]
            t_mid = 0.5 * (t_grid[k] + t_grid[k + 1])
            r_f, r_f_new = r_f_all[k], r_f_all[k + 1]
            V_c, V_c_new = V_c_all[k], V_c_all[k + 1]
            r_f_mid = 0.5 * (r_f + r_f_new)
            r_c_mid = 0.5 * (r_f_mid[:-1] + r_f_mid[1:])
            dr_c = r_f_mid[1:] - r_f_mid[:-1]
            w_f = (r_f_new - r_f) / dt
            A_f = 4.0 * np.pi * (r_f_mid ** 2)

            R_in_m = 0.5 * (R_in_t[k] + R_in_t[k + 1])
            R_sh_m = 0.5 * (R_sh_t[k] + R_sh_t[k + 1])
            v_sh_m = 0.5 * (v_sh_t[k] + v_sh_t[k + 1])
            r_sub_m = 0.5 * (r_sub_t[k] + r_sub_t[k + 1])
            chi_sh_m = 0.5 * (chi_sh_t[k] + chi_sh_t[k + 1])
            f_sh_m = 0.5 * (f_sh_t[k] + f_sh_t[k + 1])
            n_sh_m = 0.5 * (n_sh_t[k] + n_sh_t[k + 1])
            T_sh_m = 0.5 * (T_sh_t[k] + T_sh_t[k + 1])
            x_sh_m = 0.5 * (x_i_sh_t[k] + x_i_sh_t[k + 1])
            B_sh_m = 0.5 * (B_sh_t[k] + B_sh_t[k + 1])
            n_bub_m = 0.5 * (n_bub_t[k] + n_bub_t[k + 1])
            T_bub_m = 0.5 * (T_bub_t[k] + T_bub_t[k + 1])
            B_bub_m = 0.5 * (B_bub_t[k] + B_bub_t[k + 1])
            x_up_m = 0.5 * (x_i_up_t[k] + x_i_up_t[k + 1])
            r_if_m = 0.5 * (r_if_t[k] + r_if_t[k + 1])

            n_H_c, T_c, x_i_c, B_c, kappa_c = (np.empty((Nr, 1)) for _ in range(5))
            n_H_c[:N_cav, 0], T_c[:N_cav, 0], x_i_c[:N_cav, 0], B_c[:N_cav, 0], kappa_c[:N_cav, 0] = n_bub_m, T_bub_m, 0.9999, B_bub_m, 1.0 / 3.0

            s_sh = (r_c_mid[N_cav:i_up0] - R_in_m) / max(R_sh_m - R_in_m, 1e12)
            delta_cool = 0.08 if f_sh_m > 0.5 else 0.40
            w_bulk = 0.5 * (1.0 + np.tanh(((1.0 - delta_cool) - s_sh) / (0.35 * delta_cool)))
            n_H_c[N_cav:i_up0, 0] = r_sub_m * snr.n_H0 + w_bulk * (n_sh_m - r_sub_m * snr.n_H0)
            T_2_m = snr.T_0 * (1.0 + 0.1875 * (v_sh_m / snr.c_s0) ** 2)
            T_c[N_cav:i_up0, 0] = np.exp(np.log(max(T_2_m, T_sh_m)) + w_bulk * (np.log(T_sh_m) - np.log(max(T_2_m, T_sh_m))))
            x_i_c[N_cav:i_up0, 0] = 0.999 + w_bulk * (x_sh_m - 0.999)
            B_c[N_cav:i_up0, 0], kappa_c[N_cav:i_up0, 0] = B_sh_m, kappa_geom

            r_up = r_c_mid[i_up0:]
            n_H_c[i_up0:, 0], T_c[i_up0:, 0] = snr.n_H0, snr.T_0
            w_if = 0.5 * (1.0 + np.tanh((r_if_m - r_up) / (0.05 * R_sh_m)))
            x_i_c[i_up0:, 0] = snr.x_i0 + w_if * (x_up_m - snr.x_i0)

            U_B0 = (snr.B_0 ** 2) / (8.0 * np.pi)
            U_B_bell_up = 1.5 * (v_sh_m / c) * xi_CR_0 * snr.rho_0 * (v_sh_m ** 2) / 10.0
            bell_active = (U_B_bell_up > U_B0)
            B_up_eff = np.sqrt(8.0 * np.pi * U_B_bell_up) if bell_active else snr.B_0
            B_c[i_up0:, 0] = snr.B_0 + np.exp(-(r_up - R_sh_m) / (0.05 * R_sh_m)) * (B_up_eff - snr.B_0)
            kappa_c[i_up0:, 0] = 1.0 / 3.0

            u_f = np.zeros(Nr + 1)
            u_f[:i_up0] = v_sh_m * (1.0 - 1.0 / max(chi_sh_m, r_sub_m)) * (r_f_mid[:i_up0] / max(R_sh_m, 1e12))
            dlnP_bub_dt = np.log(max(P_bub_t[k + 1], 1e-30) / max(P_bub_t[k], 1e-30)) / dt
            dln_n_sh_dt = np.log(max(n_sh_t[k + 1], 1e-30) / max(n_sh_t[k], 1e-30)) / dt
            div_u = np.zeros((Nr, 1))
            div_u[:N_cav, 0] = max(-0.6 * dlnP_bub_dt, 0.0)
            w_rad_ad = np.clip(f_sh_m / 0.5, 0.0, 1.0)
            div_u[N_cav:i_up0, 0] = (1.0 - w_rad_ad) * max(-0.6 * dlnP_bub_dt, 0.0) + w_rad_ad * (-dln_n_sh_dt)

            S_bin, dP_sh_dlnp_p, _, is_act = shock_injection_spectrum(k, Z, A, Q_hot6, Q_hot7)

            if is_proton:
                r_L_w = (R_p_GV[None, :] * GeV) / (e_cgs * B_c)
                _, Gamma_IN, v_A_eff, nu_in, eps_in, is_evan = solve_two_fluid_alfven_vec(1.0 / r_L_w, B_c, n_H_c, x_i_c, T_c, polish=False)
                v_An = B_c / np.sqrt(4.0 * np.pi * mu_H * m_p * n_H_c)
                L_inj_c = np.empty((Nr, 1))
                L_inj_c[:N_cav, 0], L_inj_c[N_cav:i_up0, 0], L_inj_c[i_up0:, 0] = R_in_m, max(R_sh_m - R_in_m, 0.1 * pc), 50.0 * pc
                Gamma_FG = np.sqrt((v_An ** 3) / (L_inj_c * r_L_w * np.maximum(v_A_eff, 1.0e4)))
                weakly_ion = (nu_in > 1e-22) & (eps_in < 0.125)
                arg_l = np.maximum(2.0 * eps_in * nu_in / np.maximum(v_An, 1.0e3), 1e-30)
                inv_lmin = np.sqrt(L_inj_c) * (arg_l ** 1.5) * np.sqrt(1.0 + 1.0 / (arg_l * L_inj_c))
                l_min = np.where(weakly_ion, 1.0 / np.maximum(inv_lmin, 1e-30), 0.0)
                Gamma_lin = Gamma_IN + np.where(r_L_w > l_min, Gamma_FG, 0.0)
                a_NLL = 0.5 * np.sqrt(0.5 * np.pi * k_B * T_c / m_p) / r_L_w

                D_B_w = (1.0 / 3.0) * beta_c[None, :] * c * r_L_w
                I_bg_ism = np.clip((4.0 / np.pi) * D_B_w / D_ISM_func(R_p_GV[None, :], beta_c[None, :]), 1e-10, 0.5)

                U_B = (B_c ** 2) / (8.0 * np.pi)
                v_eff_pre = np.maximum(v_sh_m - v_A_eff, 0.0)
                Gamma_CR_sh = np.where(is_evan, 0.0, (np.pi / 8.0) * (v_A_eff * v_eff_pre / np.maximum(D_B_w, 1e10)) * (dP_sh_dlnp_p[None, :] / U_B))
                I_res_sat = np.minimum(0.5, 2.0 * (v_eff_pre / np.maximum(v_A_eff, 1e4)) * xi_CR_0)
                if bell_active:
                    I_res_sat = np.maximum(I_res_sat, min(0.8, 0.3 * (U_B_bell_up / U_B0)))
                I_sh_res_eq = np.where(Gamma_CR_sh > Gamma_lin, np.minimum(I_res_sat, (Gamma_CR_sh - Gamma_lin) / np.maximum(a_NLL, 1e-30)), 0.0) if is_act else np.zeros((Nr, N_p))

                D_pre0 = (1.0 / 3.0) * (4.0 / np.pi) * D_B_w[i_up0, :] / np.maximum(I_sh_res_eq[i_up0, :], I_bg_ism[i_up0, :])
                phi_pre_p = np.log(np.maximum(1.0, Gamma_CR_sh[i_up0, :] / np.maximum(Gamma_lin[i_up0, :], 1e-30)))
                x_d_p = (D_pre0 / np.maximum(v_eff_pre[i_up0, :], 1e4)) * phi_pre_p
                L_pre_p = np.maximum(x_d_p, 0.05 * R_sh_m) if bell_active else x_d_p
                frac_sub = np.exp(-np.minimum(L_pre_p / max(r_c_mid[i_up0] - R_sh_m, 1e12), 50.0))
                phi_sub_p = np.where((I_sh_res_eq[i_up0, :] > 0.0) & (v_eff_pre[i_up0, :] > 0.0), phi_pre_p * frac_sub, 0.0)
                w_pre_rp = np.where(L_pre_p[None, :] > 1e10, np.exp(-np.minimum((r_up[:, None] - R_sh_m) / np.maximum(L_pre_p[None, :], 1e10), 100.0)), 0.0)

                Q_bg = np.zeros((Nr, N_p))
                I_up_t = np.maximum(np.where(r_L_w[i_up0:, :] > l_min[i_up0:, :], I_bg_ism[i_up0:, :], 1e-8), I_sh_res_eq[i_up0:, :] * w_pre_rp)
                Q_bg[i_up0:, :] = 2.0 * (Gamma_lin[i_up0:, :] + a_NLL[i_up0:, :] * I_up_t) * I_up_t
                I_cav_t = np.maximum(I_bg_ism[:N_cav, :], (1.0 - f_sh_m) * I_sh_res_eq[:N_cav, :] * 0.5)
                Q_bg[:N_cav, :] = 2.0 * (Gamma_lin[:N_cav, :] + a_NLL[:N_cav, :] * I_cav_t) * I_cav_t
                I_sh_t = np.maximum(np.where(r_L_w[N_cav:i_up0, :] > l_min[N_cav:i_up0, :], I_bg_ism[N_cav:i_up0, :], 0.0), (1.0 - w_bulk[:, None]) * I_sh_res_eq[N_cav:i_up0, :])
                Q_bg[N_cav:i_up0, :] = 2.0 * (Gamma_lin[N_cav:i_up0, :] + a_NLL[N_cav:i_up0, :] * I_sh_t) * I_sh_t

                P_CR_p = ((1.0 / 3.0) * (N_cell / V_c[:, None]) * (pn_c * beta_c * c / dlnp)[None, :]) / U_B
                dP_dr = np.zeros_like(P_CR_p)
                dP_dr[1:-1, :] = (P_CR_p[2:, :] - P_CR_p[:-2, :]) / (r_c_mid[2:, None] - r_c_mid[:-2, None])
                dP_dr[0, :] = (P_CR_p[1, :] - P_CR_p[0, :]) / (r_c_mid[1] - r_c_mid[0])
                dP_dr[-1, :] = -P_CR_p[-1, :] / (r_f_mid[-1] - r_c_mid[-1])
                S_CR = np.where(is_evan, 0.0, np.maximum(0.0, -v_A_eff * dP_dr))

                S_tot = S_CR + Q_bg
                D_ric = np.sqrt(Gamma_lin**2 + 2.0 * a_NLL * S_tot)
                I_eq = S_tot / np.maximum(Gamma_lin + D_ric, 1e-30)
                abs_I_neg = (Gamma_lin + D_ric) / np.maximum(2.0 * a_NLL, 1e-300)
                rf = ((I_wave - I_eq) / (I_wave + abs_I_neg)) * np.exp(-np.minimum(2.0 * D_ric * dt, 100.0))
                I_new = (I_eq + rf * abs_I_neg) / np.maximum(1.0 - rf, 1e-12)
                lin_mask = (2.0 * a_NLL * np.maximum(I_wave, I_eq)) < 1e-6 * np.maximum(Gamma_lin, 1e-30)
                I_wave = np.clip(np.where(lin_mask, I_eq + (I_wave - I_eq) * np.exp(-np.minimum(2.0 * Gamma_lin * dt, 100.0)), I_new), 1e-12, 1.0)

                L_free_w = np.empty((Nr, 1))
                L_free_w[:N_cav, 0], L_free_w[N_cav:i_up0, 0], L_free_w[i_up0:, 0] = R_in_m, max(R_sh_m - R_in_m, 0.2 * pc), max(chi_esc * R_sh_m, 1.0 * pc)
                D_qlt_w = (4.0 / np.pi) * D_B_w / np.maximum(I_wave, 1e-12)
                D_free_w = (1.0 / 3.0) * beta_c[None, :] * c * L_free_w
                vA_drift_p = v_A_eff * (S_CR / np.maximum(S_tot, 1e-30)) * (D_free_w / (D_qlt_w + D_free_w))

                I_wave_history[k] = I_wave.astype(np.float32)
                vA_drift_history[k] = vA_drift_p.astype(np.float32)
                phi_sub_history[k] = phi_sub_p.astype(np.float32)
                v_eff_sh_history[k] = v_eff_pre[i_up0, :].astype(np.float32)

            abs_dpn_dt, inv_tau_frag, Q_eff = fast_loss_rates(beta_c, gamma_c, Z, A, Q_hot6, Q_hot7, n_H_c, x_i_c, T_c, precomp, use_Zeff=use_Zeff)
            R_sp_GV = (A / Q_eff) * R_p_GV[None, :]
            D_B_sp = (1.0 / 3.0) * beta_c[None, :] * c * ((R_sp_GV * GeV) / (e_cgs * B_c))

            if is_proton:
                I_sp, vA_sp, phi_sub_sp, v_eff_sp = I_wave, vA_drift_p, phi_sub_p, v_eff_pre[i_up0, :]
            else:
                I_h = I_wave_history[k].astype(np.float64)
                vA_h = vA_drift_history[k].astype(np.float64)
                log_Rsp = np.clip(np.log(R_sp_GV), log_Rw[0], log_Rw[-1])
                idx_hi = np.clip(np.searchsorted(log_Rw, log_Rsp), 1, N_p - 1)
                idx_lo = idx_hi - 1
                w_int = (log_Rsp - log_Rw[idx_lo]) / (log_Rw[idx_hi] - log_Rw[idx_lo])
                rows = np.arange(Nr)[:, None]
                I_sp = np.exp((1.0 - w_int) * np.log(I_h[rows, idx_lo]) + w_int * np.log(I_h[rows, idx_hi]))
                vA_sp = (1.0 - w_int) * vA_h[rows, idx_lo] + w_int * vA_h[rows, idx_hi]
                phi_h = phi_sub_history[k].astype(np.float64)
                veff_h = v_eff_sh_history[k].astype(np.float64)
                phi_sub_sp = (1.0 - w_int[i_up0]) * phi_h[idx_lo[i_up0]] + w_int[i_up0] * phi_h[idx_hi[i_up0]]
                v_eff_sp = (1.0 - w_int[i_up0]) * veff_h[idx_lo[i_up0]] + w_int[i_up0] * veff_h[idx_hi[i_up0]]

            D_qlt = (4.0 / np.pi) * D_B_sp / np.maximum(I_sp, 1e-12)
            L_free = np.empty((Nr, 1))
            L_free[:N_cav, 0], L_free[N_cav:i_up0, 0], L_free[i_up0:, 0] = R_in_m, max(R_sh_m - R_in_m, 0.2 * pc), max(chi_esc * R_sh_m, 1.0 * pc)
            D_free = (1.0 / 3.0) * beta_c[None, :] * c * L_free
            D_rr = kappa_c * (D_qlt * D_free) / (D_qlt + D_free)

            if is_act:
                N_cell[i_up0 - 1, :] += S_bin * dt
                N_inj_cum += S_bin * dt

            v_rel_f = np.zeros((Nr + 1, N_p))
            vA_face = 0.5 * (vA_sp[:-1, :] + vA_sp[1:, :])
            sqrt_kap_f = np.sqrt(0.5 * (kappa_c[:-1, :] + kappa_c[1:, :]))
            vA_out_f = np.zeros_like(vA_face)
            vA_out_f[N_cav - 1:, :] = sqrt_kap_f[N_cav - 1:, :] * vA_face[N_cav - 1:, :]
            v_rel_f[1:Nr, :] = (u_f[1:Nr, None] + vA_out_f) - w_f[1:Nr, None]
            v_rel_f[Nr, :] = np.maximum(0.0, (u_f[Nr] + np.sqrt(kappa_c[-1, 0]) * vA_sp[-1, :]) - w_f[Nr])

            dr_int = r_c_mid[1:] - r_c_mid[:-1]
            D_face = (2.0 * D_rr[:-1, :] * D_rr[1:, :]) / np.maximum(D_rr[:-1, :] + D_rr[1:, :], 1e-30)
            G_f = A_f[1:Nr, None] * D_face / dr_int[:, None]
            pre_mask = (phi_sub_sp > 1e-4) & (v_eff_sp > 0.0)
            if np.any(pre_mask):
                G_pre = A_f[i_up0] * v_eff_sp[pre_mask] / np.expm1(np.minimum(phi_sub_sp[pre_mask], 40.0))
                G_grid_sh = G_f[i_up0 - 1, pre_mask]
                G_f[i_up0 - 1, pre_mask] = (G_grid_sh * G_pre) / np.maximum(G_grid_sh + G_pre, 1e-30)
            G_out = A_f[Nr] * D_rr[-1, :] / (0.5 * dr_c[-1])

            C_pos = A_f[1:Nr, None] * np.maximum(v_rel_f[1:Nr, :], 0.0)
            C_neg = A_f[1:Nr, None] * np.maximum(-v_rel_f[1:Nr, :], 0.0)
            C_out = A_f[Nr] * v_rel_f[Nr, :]

            a_tri = np.zeros((Nr, N_p))
            b_tri = np.broadcast_to(V_c_new[:, None], (Nr, N_p)).copy()
            c_tri = np.zeros((Nr, N_p))
            b_tri[:-1, :] += dt * (C_pos + G_f)
            c_tri[:-1, :] -= dt * (C_neg + G_f)
            a_tri[1:, :] -= dt * (C_pos + G_f)
            b_tri[1:, :] += dt * (C_neg + G_f)
            b_tri[-1, :] += dt * (C_out + G_out)

            f_new = np.maximum(solve_tridiag_vec(a_tri, b_tri, c_tri, N_cell), 0.0)
            F_out_step = (C_out + G_out) * f_new[-1, :]
            N_esc_cum += F_out_step * dt
            N_cell = f_new * V_c_new[:, None]

            abs_dpn_f = np.empty((Nr, N_p + 1))
            abs_dpn_f[:, 1:-1] = np.sqrt(abs_dpn_dt[:, :-1] * abs_dpn_dt[:, 1:])
            abs_dpn_f[:, 0], abs_dpn_f[:, -1] = abs_dpn_dt[:, 0], abs_dpn_dt[:, -1]
            p_dot_f = -(pn_edges[None, :] / 3.0) * div_u - abs_dpn_f
            S_p_f = 4.0 * np.pi * (pn_edges[None, :] ** 2)

            r_up_m = S_p_f[:, 1:-1] * np.maximum(p_dot_f[:, 1:-1], 0.0) / dP_nuc[None, :-1]
            r_dn_m = S_p_f[:, 1:-1] * np.maximum(-p_dot_f[:, 1:-1], 0.0) / dP_nuc[None, 1:]
            r_th_m = S_p_f[:, 0] * np.maximum(-p_dot_f[:, 0], 0.0) / dP_nuc[0]

            ap = np.zeros((N_p, Nr))
            bp = np.ones((N_p, Nr)) + dt * inv_tau_frag.T
            cp = np.zeros((N_p, Nr))
            bp[:-1, :] += dt * r_up_m.T
            cp[:-1, :] -= dt * r_dn_m.T
            ap[1:, :] -= dt * r_up_m.T
            bp[1:, :] += dt * r_dn_m.T
            bp[0, :] += dt * r_th_m

            N_cell = np.maximum(solve_tridiag_vec(ap, bp, cp, N_cell.T).T, 0.0)
            N_therm_cum += float(np.sum(r_th_m * N_cell[:, 0]) * dt)
            N_frag_cum += float(np.sum(inv_tau_frag * N_cell) * dt)

            if k in snap_indices:
                snapshots[snap_indices[k]] = {
                    "t_kyr": float(t_mid / kyr), "x_i_sh": float(x_sh_m),
                    "R_sh_pc": float(R_sh_m / pc), "v_sh_kms": float(v_sh_m / 1e5),
                    "F_esc": F_out_step / dE_bin,
                }

        tot_inj = float(np.sum(N_inj_cum))
        tot_rem = float(np.sum(N_cell))
        tot_esc = float(np.sum(N_esc_cum))
        cons_err = abs(tot_inj - (tot_rem + tot_esc + N_therm_cum + N_frag_cum)) / max(tot_inj, 1.0)
        N_rem_bin = np.sum(N_cell, axis=0)
        results[sp_name] = {
            "Z": Z, "A": A, "E_MeVn": E_c, "dE_bin": dE_bin, "pn_c": pn_c, "beta_c": beta_c,
            "dNdE_inj": N_inj_cum / dE_bin, "dNdE_esc_cont": N_esc_cum / dE_bin,
            "dNdE_tot_rel": (N_esc_cum + N_rem_bin) / dE_bin,
            "dNdE_rem_cav": np.sum(N_cell[:N_cav, :], axis=0) / dE_bin,
            "cons_err": cons_err, "snapshots": snapshots,
        }
    return {"snr": snr, "species": results, "elapsed": time.time() - t0_wall}

# ==============================================================================
# MODULE 3: Spectral Diagnostics (Integral-Limit-Independent & E_min-Parametric)
# ==============================================================================
def compute_E_eff_tat(E, dE, pn, beta, spec, gamma_he, E_min_int=0.1):
    """Exact sharp lower cutoff of the 1 GeV/n-anchored power law matching N(>=E_min_int)."""
    i_ref = int(np.argmin(np.abs(E - 1000.0)))
    N_tot = float(np.sum(spec[E >= E_min_int] * dE[E >= E_min_int]))
    N_rel_norm = N_tot / max(spec[i_ref], 1e-300)
    g_use = gamma_he if (np.isfinite(gamma_he) and gamma_he > 3.2) else 4.2
    pl_shape = (pn**2 / beta) * ((pn / pn[i_ref]) ** (-g_use))
    pl_spec = spec[i_ref] * (pl_shape / pl_shape[i_ref])
    cum_pl = np.cumsum((pl_spec * dE)[::-1])[::-1]
    if N_tot <= cum_pl[-1]:
        E_eff = float(E[-1])
    elif N_tot >= cum_pl[0]:
        E_eff = float(E[0])
    else:
        idx_t = int(np.clip(np.searchsorted(-cum_pl, -N_tot), 1, len(E) - 1))
        f_t = (np.log(N_tot) - np.log(cum_pl[idx_t])) / max(np.log(cum_pl[idx_t - 1]) - np.log(cum_pl[idx_t]), 1e-30)
        E_eff = float(np.exp(np.log(E[idx_t]) + f_t * (np.log(E[idx_t - 1]) - np.log(E[idx_t]))))
    return E_eff, N_rel_norm

def compute_spectral_metrics(sp_res, which="tot_rel", E_min_int=0.1):
    E, dE, pn, beta = sp_res["E_MeVn"], sp_res["dE_bin"], sp_res["pn_c"], sp_res["beta_c"]
    spec = sp_res["dNdE_esc_cont"] if which == "esc_cont" else sp_res["dNdE_tot_rel"]
    inj = sp_res["dNdE_inj"]
    i_ref = int(np.argmin(np.abs(E - 1000.0)))
    T_ref = max(spec[i_ref] / max(inj[i_ref], 1e-100), 1e-30)

    f_eff = (beta / (pn ** 2)) * np.maximum(spec, 1e-300)
    def fit_gamma(E1, E2):
        m = (E >= E1) & (E <= E2) & (spec > 1e-200)
        return float(-np.polyfit(np.log(pn[m]), np.log(f_eff[m]), 1)[0]) if np.sum(m) >= 3 else np.nan

    gamma_3_30 = fit_gamma(3.0, 30.0)
    gamma_10_100 = fit_gamma(10.0, 100.0)
    gamma_3_160 = fit_gamma(3.0, 160.0)
    gamma_he = fit_gamma(500.0, 3000.0)
    g_use = gamma_he if (np.isfinite(gamma_he) and gamma_he > 3.2) else 4.2

    E_eff_tat, N_rel_norm = compute_E_eff_tat(E, dE, pn, beta, spec, gamma_he, E_min_int=E_min_int)

    # Integral-limit-independent phase-space attenuation metrics on [0.01, 1000] MeV/n
    sub = (E >= 0.01) & (E <= 1000.0) & (inj > 1e-100)
    Es = E[sub]
    f_norm = f_eff * ((pn / pn[i_ref]) ** g_use)
    fn_sub = f_norm[sub] / max(f_norm[i_ref], 1e-300)
    i_min = int(np.argmin(fn_sub))
    f_norm_min = float(fn_sub[i_min])
    E_dip = float(Es[i_min])

    def find_fcross(thr):
        # Strictly return np.nan if f_norm never drops below thr (no clamping artifact!)
        for idx in range(len(Es) - 1, 0, -1):
            if fn_sub[idx] >= thr and fn_sub[idx - 1] < thr:
                frac = (thr - fn_sub[idx - 1]) / max(fn_sub[idx] - fn_sub[idx - 1], 1e-30)
                return float(np.exp(np.log(Es[idx - 1]) + frac * (np.log(Es[idx]) - np.log(Es[idx - 1]))))
        return np.nan

    E_f50 = find_fcross(0.50)
    E_f10 = find_fcross(0.10)
    dex_w = float(np.log10(E_f50 / E_f10)) if (np.isfinite(E_f50) and np.isfinite(E_f10)) else np.nan
    m_lo = (E >= 0.1) & (E <= 1.0) & (spec > 1e-200)
    lo_slope = float(np.polyfit(np.log(E[m_lo]), np.log(spec[m_lo]), 1)[0]) if np.sum(m_lo) >= 3 else np.nan
    return {
        "E_f50": E_f50, "E_f10": E_f10, "dex_w": dex_w,
        "f_norm_min": f_norm_min, "E_dip": E_dip,
        "E_eff_tat": E_eff_tat, "N_rel_norm": N_rel_norm,
        "gamma_3_30": gamma_3_30, "gamma_10_100": gamma_10_100,
        "gamma_3_160": gamma_3_160, "gamma_he": gamma_he,
        "lo_slope": lo_slope, "T_1GeV": float(T_ref),
    }

def fmt_opt(val, width=6, prec=2):
    if np.isfinite(val):
        return f"{val:{width}.{prec}f}"
    return f"{'none':>{width}s}"

def _worker(task):
    tag, snr_kwargs, sim_kwargs, keep_snaps = task
    snr = RadiativeSNR(**snr_kwargs)
    sim = run_snr_cr_simulation(snr, **sim_kwargs)
    metrics_tot = {n: compute_spectral_metrics(sim["species"][n], "tot_rel", E_min_int=0.1) for n, *_ in SPECIES if n in sim["species"]}
    metrics_esc = {n: compute_spectral_metrics(sim["species"][n], "esc_cont", E_min_int=0.1) for n, *_ in SPECIES if n in sim["species"]}
    max_cons = max(sim["species"][n]["cons_err"] for n in sim["species"])
    compact = {}
    for n in sim["species"]:
        sp = sim["species"][n]
        compact[n] = {k: sp[k] for k in ("E_MeVn", "dE_bin", "pn_c", "beta_c", "dNdE_tot_rel", "dNdE_esc_cont", "dNdE_inj", "dNdE_rem_cav")}
        if keep_snaps:
            compact[n]["snapshots"] = sp["snapshots"]
    return {
        "tag": tag, "max_cons": max_cons, "metrics_tot": metrics_tot, "metrics_esc": metrics_esc,
        "compact": compact, "is_radiative": snr.is_radiative, "t_sf_kyr": snr.t_sf_cioffi / kyr,
        "N_uv_tot": snr.N_uv_tot, "R_30": float(np.interp(30.0 * kyr, snr.t, snr.R_sh) / pc),
        "R_130": float(np.interp(130.0 * kyr, snr.t, snr.R_sh) / pc),
        "Erad_frac": float(snr.E_rad[-1] / snr.E_SN),
    }

def main():
    t0 = time.time()
    print("=" * 98)
    print("PC-5796 VERIFICATION SUITE: LOW-ENERGY COSMIC-RAY RELEASE FROM RADIATIVE SNRs")
    print("=" * 98)

    # ------------------------------------------------------------------
    # PART 1: Exact Analytical Theorems & Microphysical Operator Checks
    # ------------------------------------------------------------------
    print("\n[1] ANALYTICAL THEOREMS & MICROPHYSICS CHECKS")
    B_t, n_t, T_t = 30.0e-6, 20.0, 3000.0
    k_vals = np.geomspace(1e-18, 1e-8, 400)[None, :]
    x_test = np.array([0.02, 0.08, 0.12, 0.34, 0.70])[:, None]
    omega_r, Gamma_IN, v_A_eff, nu_in, eps, is_evan = solve_two_fluid_alfven_vec(
        k_vals, np.full_like(x_test, B_t), np.full_like(x_test, n_t), x_test, np.full_like(x_test, T_t), polish=True
    )
    w_k = k_vals * (B_t / np.sqrt(4.0 * np.pi * m_p * n_t * x_test))
    w_c = omega_r - 1j * Gamma_IN
    poly = w_c * (w_c**2 - w_k**2) + 1j * nu_in * ((1.0 + eps) * w_c**2 - eps * w_k**2)
    scale = np.maximum(np.abs(w_c)**3, np.abs(w_k)**3) + nu_in * np.maximum(np.abs(w_c)**2, w_k**2)
    max_resid = float(np.max(np.abs(poly) / scale))
    assert max_resid < 1e-14, f"Cubic residual too large: {max_resid}"
    assert bool(np.any(is_evan[0])) and bool(np.any(is_evan[1])) and not bool(np.any(is_evan[3])) and not bool(np.any(is_evan[4]))

    # Non-monotonic shell transparency window x_i* = (1 + c_He)/3 (Theorem 1)
    c_He = (8.0 * chi_He / 5.0) * (1.48e-9 / (0.649e-9 * (T_t ** 0.375)))
    xi_star_exact = (1.0 + c_He) / 3.0
    xi_scan = np.linspace(0.01, 0.99, 10000)
    k_1MeV = 1.0 / ((pn_from_E_MeVn(1.0) * c) / (e_cgs * B_t))
    _, G_sc, vA_sc, _, _, _ = solve_two_fluid_alfven_vec(
        np.full_like(xi_scan, k_1MeV), np.full_like(xi_scan, B_t), np.full_like(xi_scan, n_t), xi_scan, np.full_like(xi_scan, T_t)
    )
    xi_star_num = float(xi_scan[np.argmin(vA_sc / np.maximum(2.0 * G_sc, 1e-30))])
    assert abs(xi_star_num - xi_star_exact) < 5e-4
    print(f"  Theorem 1 (Two-Fluid Cubic): max rel residual = {max_resid:.3e} (<1e-14), evanescence strictly eps<1/8 = True")
    print(f"  Theorem 1 (Transparency min): x_i* exact = {xi_star_exact:.5f}, numerical = {xi_star_num:.5f} (pure H = 1/3)")

    # Bethe-Bloch / Coulomb stopping check (Mannheim & Schlickeiser 1994)
    E_b = np.array([0.1, 1.0, 10.0, 100.0])
    pn_b = pn_from_E_MeVn(E_b)
    beta_b, gamma_b, _ = beta_gamma_E_from_pn(pn_b)
    pre_H = precompute_neutral_and_nuclear_rates(pn_b, 1, 1, True)
    S_rho = (pre_H[0] * beta_b * c / MeV) / (beta_b * c * m_p)  # MeV cm^2 / g in neutral H
    dpn_ion, _, _ = fast_loss_rates(beta_b, gamma_b, 1, 1, 1.0, 1.0, np.array([[1.0]]), np.array([[1.0]]), np.array([[8000.0]]), pre_H, True)
    dpn_neu, _, _ = fast_loss_rates(beta_b, gamma_b, 1, 1, 1.0, 1.0, np.array([[1.0]]), np.array([[0.0]]), np.array([[8000.0]]), pre_H, True)
    ion_neu = dpn_ion[0] / dpn_neu[0]
    assert 640.0 < S_rho[1] < 710.0 and 98.0 < S_rho[2] < 106.0 and 14.5 < S_rho[3] < 16.0
    print(f"  Stopping S/rho(H0) [MeV cm^2/g]: 0.1M={S_rho[0]:.1f}, 1M={S_rho[1]:.1f}, 10M={S_rho[2]:.1f}, 100M={S_rho[3]:.1f}; Ion/Neut(1-100M)={ion_neu[1]:.2f}x, {ion_neu[2]:.2f}x, {ion_neu[3]:.2f}x")

    # Pure-cooling exact Green's function verification of Step E FV operator & fill-in below E_*
    N_pt = 200
    pn_et = pn_from_E_MeVn(np.geomspace(1e-3, 1e3, N_pt + 1))
    pn_ct = np.sqrt(pn_et[:-1] * pn_et[1:])
    dP_t = (4.0 * np.pi / 3.0) * (pn_et[1:]**3 - pn_et[:-1]**3)
    _, _, E_ct = beta_gamma_E_from_pn(pn_ct)
    beta_ft, _, E_ft = beta_gamma_E_from_pn(pn_et)
    dE_t = E_ft[1:] - E_ft[:-1]
    s_idx, E_star_t = 1.6, 15.0
    K_cool = (2.0 / 3.0) * (E_star_t ** 1.5)
    abs_dp_f = (K_cool * (E_ft ** (-0.5)) * MeV) / (beta_ft * c)
    S_pf = 4.0 * np.pi * (pn_et ** 2)
    r_dn_t, r_th_t = S_pf[1:-1] * abs_dp_f[1:-1] / dP_t[1:], S_pf[0] * abs_dp_f[0] / dP_t[0]
    dt_t = 1.0 / 400.0
    ap_t, bp_t, cp_t = np.zeros((N_pt, 1)), np.ones((N_pt, 1)), np.zeros((N_pt, 1))
    cp_t[:-1, 0], bp_t[1:, 0], bp_t[0, 0] = -dt_t * r_dn_t, 1.0 + dt_t * r_dn_t, 1.0 + dt_t * r_th_t
    N_mat = ((E_ct ** (-s_idx)) * dE_t)[:, None]
    for _ in range(400):
        N_mat = solve_tridiag_vec(ap_t, bp_t, cp_t, N_mat)
    dNdE_num = N_mat[:, 0] / dE_t
    dNdE_ex = (E_ct ** 0.5) * ((E_ct ** 1.5 + E_star_t ** 1.5) ** (-(2.0 * s_idx + 1.0) / 3.0))
    m_chk = (E_ct >= 0.05) & (E_ct <= 50.0)
    max_cool_err = float(np.max(np.abs(dNdE_num[m_chk] - dNdE_ex[m_chk]) / dNdE_ex[m_chk]))
    slope_lo = float(np.polyfit(np.log(E_ct[(E_ct >= 0.05) & (E_ct <= 1.0)]), np.log(dNdE_num[(E_ct >= 0.05) & (E_ct <= 1.0)]), 1)[0])
    # Exact analytical Green's function turnover ratios for s=1.6 (alpha=4.2)
    q_exp = (2.0 * s_idx + 1.0) / 3.0  # 1.4
    r_f50_ex = (2.0 ** (1.0 / q_exp) - 1.0) ** (-2.0 / 3.0)
    r_f10_ex = (10.0 ** (1.0 / q_exp) - 1.0) ** (-2.0 / 3.0)
    frac_below_Estar = 1.0 - 2.0 ** (-(2.0 * s_idx - 2.0) / 3.0)
    assert max_cool_err < 0.05 and abs(slope_lo - 0.50) < 0.02
    print(f"  Theorem 3 (Pure-Cooling Green's Fn): max rel err (0.05-50 MeV) = {max_cool_err*100:.2f}%, low-E slope = {slope_lo:+.3f} (exact +0.500)")
    print(f"  Theorem 3 (Fill-in below E_*, s=1.6): E_f50/E_* = {r_f50_ex:.3f}, E_f10/E_* = {r_f10_ex:.3f}, dex = {np.log10(r_f50_ex/r_f10_ex):.2f}, frac(E<E_*) = {frac_below_Estar*100:.1f}%")

    # Theorem 2 (Shell-Recombination Electron Column Bound & Characteristic Stopping Scale E_rec)
    C_stop = (9.0 / 4.0) * sigma_T * m_e * (c ** 4) * 30.0 * np.sqrt(0.5 * m_p)
    E_rec_map = {}
    print("  Theorem 2 (Shell-Recombination Column Bound Sigma_rec = int n_e dt [t_tr -> x_i=0.15] -> scale E_rec, NOT a release floor):")
    for lbl, rkey, kw in [
        ("Fiducial (n=1.0)", "Fiducial", dict(name="Fid", n_H0=1.0, B_0_uG=5.0, T_0=8000.0, x_i0=0.9)),
        ("WIM (n=0.35)",     "WIM",      dict(name="WIM", n_H0=0.35, B_0_uG=5.0, T_0=8000.0, x_i0=0.8)),
        ("WNM (n=0.35)",     "WNM",      dict(name="WNM", n_H0=0.35, B_0_uG=5.0, T_0=8000.0, x_i0=0.02)),
        ("W44 (n=7.0)",      "W44",      dict(name="W44", E_SN=1.8e51, M_ej_Msun=10.0, n_H0=7.0, B_0_uG=5.0, T_0=1000.0, x_i0=0.01, T_floor=200.0)),
    ]:
        s = RadiativeSNR(**kw)
        i_tr = int(np.argmin(np.abs(s.t - s.t_tr)))
        idx_r = np.where((s.t > s.t_tr) & (s.x_i_sh <= 0.15))[0]
        i_end = int(idx_r[0]) if len(idx_r) > 0 else len(s.t) - 1
        Sig_ode = float(np.sum(0.5 * (s.n_sh[i_tr:i_end] * s.x_i_sh[i_tr:i_end] + s.n_sh[i_tr + 1:i_end + 1] * s.x_i_sh[i_tr + 1:i_end + 1]) * np.diff(s.t[i_tr:i_end + 1])))
        Sig_cb = float(np.log(1.0 / s.x_i_sh[i_end]) / alpha_B_H(5000.0))
        E_H_cb = float((C_stop * Sig_cb) ** (2.0 / 3.0) / MeV)
        E_H_ode = float((C_stop * Sig_ode) ** (2.0 / 3.0) / MeV)
        E_rec_map[rkey] = (E_H_ode, E_H_cb, Sig_ode, Sig_cb)
        assert Sig_ode >= Sig_cb
        print(f"    {lbl:17s}: t(x=0.15)={s.t[i_end]/kyr:5.1f} kyr | Sigma_ODE={Sig_ode:.2e} >= CaseB={Sig_cb:.2e} cm^-3 s -> E_rec(H)={E_H_ode:4.1f}, O={E_H_ode*4**(2/3):5.1f}, Fe_bare={E_H_ode*(26**2/56)**(2/3):5.1f} MeV/n (pure Case-B H={E_H_cb:.1f})")

    # ------------------------------------------------------------------
    # PART 2-7: Parallel Coupled 7-Species PDE Benchmarks, Sensitivities & Convergence
    # ------------------------------------------------------------------
    fid_kw = dict(name="Fiducial", n_H0=1.0, B_0_uG=5.0, T_0=8000.0, x_i0=0.9)
    wim_kw = dict(name="WIM", n_H0=0.35, B_0_uG=5.0, T_0=8000.0, x_i0=0.8)
    wnm_kw = dict(name="WNM", n_H0=0.35, B_0_uG=5.0, T_0=8000.0, x_i0=0.02)
    w44_kw = dict(name="W44", E_SN=1.8e51, M_ej_Msun=10.0, n_H0=7.0, B_0_uG=5.0, T_0=1000.0, x_i0=0.01, T_floor=200.0)
    him_kw = dict(name="HIM", n_H0=0.01, B_0_uG=5.0, T_0=4.0e6, x_i0=1.0, T_floor=4.0e6)
    dsb_kw = dict(name="DenseSB", n_H0=0.05, B_0_uG=5.0, T_0=2.0e6, x_i0=1.0, T_floor=2.0e6)

    tasks = [
        ("C2_Fid_Fine",          fid_kw, dict(radiative_dsa="active", N_cav=42, N_sh=54, N_up=36, N_p=150, N_t=600), False),
        ("C4_WNM_Fine",          wnm_kw, dict(radiative_dsa="active", N_cav=42, N_sh=54, N_up=36, N_p=150, N_t=600), False),
        ("B1_Fiducial_Active",   fid_kw, dict(radiative_dsa="active"), True),
        ("B2_Fiducial_Quenched", fid_kw, dict(radiative_dsa="quenched"), False),
        ("B3_WIM_Active",        wim_kw, dict(radiative_dsa="active"), False),
        ("B4_WNM_Active",        wnm_kw, dict(radiative_dsa="active"), True),
        ("B5_W44_Active",        w44_kw, dict(radiative_dsa="active"), False),
        ("B6_HIM_Tat21",         him_kw, dict(radiative_dsa="active"), False),
        ("B7_DenseSB_n005",      dsb_kw, dict(radiative_dsa="active"), False),
        ("S1_Fid_BareQ",         fid_kw, dict(radiative_dsa="active", use_Zeff=False), False),
        ("S2_Fid_Kap1.0_Par",    fid_kw, dict(radiative_dsa="active", kappa_geom=1.0), False),
        ("S3_Fid_Kap0.05_Tan",   fid_kw, dict(radiative_dsa="active", kappa_geom=0.05), False),
        ("S4_Fid_HardDSA",       fid_kw, dict(radiative_dsa="hard"), False),
        ("S5_Fid_XiVel1",        fid_kw, dict(radiative_dsa="active", xi_vel_beta=1.0), False),
        ("S6_Fid_Tat21Diff",     fid_kw, dict(radiative_dsa="active", ism_diff_model="tatischeff21"), False),
        ("S7_Fid_B0_3uG",        dict(name="FidB3", n_H0=1.0, B_0_uG=3.0, T_0=8000.0, x_i0=0.9), dict(radiative_dsa="active"), False),
        ("S8_Fid_B0_10uG",       dict(name="FidB10", n_H0=1.0, B_0_uG=10.0, T_0=8000.0, x_i0=0.9), dict(radiative_dsa="active"), False),
        ("S9_Fid_ChiEsc025",     fid_kw, dict(radiative_dsa="active", chi_esc=0.25), False),
        ("S10_HIM_BareQ",        him_kw, dict(radiative_dsa="active", use_Zeff=False), False),
        ("C1_Fid_Coarse",        fid_kw, dict(radiative_dsa="active", N_cav=21, N_sh=27, N_up=18, N_p=75, N_t=300), False),
        ("C3_WNM_Coarse",        wnm_kw, dict(radiative_dsa="active", N_cav=21, N_sh=27, N_up=18, N_p=75, N_t=300), False),
    ]

    n_workers = min(21, _effective_cpus())
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        all_res = list(ex.map(_worker, tasks))
    rmap = {r["tag"]: r for r in all_res}

    # Verify exact machine-precision particle conservation across ALL 21 runs (147 species PDEs)
    worst_cons = max(r["max_cons"] for r in all_res)
    assert worst_cons < 1e-12, f"Conservation error too large: {worst_cons}"

    # Verify hydro benchmark against Sarkar et al. (2021) for Fiducial n=1
    b1 = rmap["B1_Fiducial_Active"]
    assert 19.0 < b1["R_30"] < 21.0 and 27.5 < b1["R_130"] < 31.0 and 1.5e60 < b1["N_uv_tot"] < 2.5e60
    print(f"\n[2] HYDRO BENCHMARK & MACHINE-PRECISION CONSERVATION")
    print(f"  Fiducial n=1 vs Sarkar+21: R(30kyr)={b1['R_30']:.2f} pc (ref 20.0), R(130kyr)={b1['R_130']:.2f} pc (ref 29.0), N_uv={b1['N_uv_tot']:.2e} (ref 2.0e60), E_rad/E={b1['Erad_frac']:.2f}")
    print(f"  Max particle-conservation error across all 21 runs (147 species PDEs): {worst_cons:.2e} (<1e-12)")

    print(f"\n[3] 7-SPECIES BENCHMARK MATRIX (E_f50, E_f10, dex, f_min, E_Tat(E_min=0.1) [MeV/n] & SLOPES)")
    for tag in ["B1_Fiducial_Active", "B2_Fiducial_Quenched", "B3_WIM_Active", "B4_WNM_Active", "B5_W44_Active", "B6_HIM_Tat21", "B7_DenseSB_n005"]:
        r = rmap[tag]
        print(f"\n  --- {tag} (rad={r['is_radiative']}, t_sf={r['t_sf_kyr']:.1f} kyr, cons={r['max_cons']:.2e}) ---")
        for lbl, md in [("tot_rel", r["metrics_tot"]), ("esc_cont", r["metrics_esc"])]:
            print(f"  [{lbl:8s}] Spec |  E_f50 |  E_f10 |   dex | f_min@E_dip  | E_Tat(0.1) | g(3-30) | g(10-100) | g(3-160) | g_he | T(1G)")
            for sp, *_ in SPECIES:
                m = md[sp]
                print(f"             {sp:4s} | {fmt_opt(m['E_f50'],6,2)} | {fmt_opt(m['E_f10'],6,2)} | {fmt_opt(m['dex_w'],5,2)} | "
                      f"{m['f_norm_min']:5.3f}@{m['E_dip']:6.3f} | {m['E_eff_tat']:10.3f} | "
                      f"{m['gamma_3_30']:7.2f} | {m['gamma_10_100']:9.2f} | {m['gamma_3_160']:8.2f} | {m['gamma_he']:4.2f} | {m['T_1GeV']:5.2f}")
            if tag == "B6_HIM_Tat21" and lbl == "tot_rel":
                print("             Note: H, He have NO intrinsic 50% turnover (f_min=0.90, 1.00); E_Tat(0.1) is E_min-controlled (see [6a]).")
            else:
                print(f"             Split (E_min=0.1): E_Tat(O)/E_Tat(H)={md['O']['E_eff_tat']/max(md['H']['E_eff_tat'],1e-6):.2f}x, E_Tat(Fe)/E_Tat(H)={md['Fe']['E_eff_tat']/max(md['H']['E_eff_tat'],1e-6):.2f}x")

    # Core assertions on radiative vs superbubble spectral morphology
    for rtag in ["B1_Fiducial_Active", "B2_Fiducial_Quenched", "B3_WIM_Active", "B4_WNM_Active", "B5_W44_Active"]:
        mt = rmap[rtag]["metrics_tot"]
        assert mt["H"]["E_eff_tat"] > 5.0 and mt["O"]["E_eff_tat"] > 25.0 and mt["Fe"]["E_eff_tat"] > 50.0
        assert mt["Fe"]["E_eff_tat"] > 4.0 * mt["H"]["E_eff_tat"]
        assert np.isfinite(mt["H"]["dex_w"]) and mt["H"]["dex_w"] > 0.50
    # B6_HIM: H and He genuinely have NO 50% turnover; C, O, Fe have partial Chandrasekhar dip (E_f50 finite, E_f10 none)
    b6t = rmap["B6_HIM_Tat21"]["metrics_tot"]
    assert np.isnan(b6t["H"]["E_f50"]) and np.isnan(b6t["He"]["E_f50"]) and b6t["H"]["f_norm_min"] > 0.85
    assert np.isfinite(b6t["O"]["E_f50"]) and np.isfinite(b6t["Fe"]["E_f50"]) and np.isnan(b6t["Fe"]["E_f10"])
    # B7_DenseSB_n005: ALL species have genuine E_f50 and E_f10 turnovers
    b7t = rmap["B7_DenseSB_n005"]["metrics_tot"]
    for sp, *_ in SPECIES:
        assert np.isfinite(b7t[sp]["E_f50"]) and np.isfinite(b7t[sp]["E_f10"])
    assert 0.1 < b7t["H"]["E_eff_tat"] < 3.0

    # [3b] Exact Ratios to Shell-Recombination Stopping Scale E_rec (Reviewer Point 3)
    print(f"\n[3b] EXACT TRANSPORT RATIOS TO SHELL-RECOMBINATION SCALE E_rec (NOT A FLOOR)")
    rad_erec_runs = [
        ("B1_Fiducial_Active",   "Fiducial"),
        ("B2_Fiducial_Quenched", "Fiducial"),
        ("B3_WIM_Active",        "WIM"),
        ("B4_WNM_Active",        "WNM"),
        ("B5_W44_Active",        "W44"),
        ("S6_Fid_Tat21Diff",     "Fiducial"),
    ]
    print("  Run                  | Which    | E_rec(H) | E_f50/E_rec (H, He, O, Fe_bare)  | E_Tat(0.1)/E_rec (H, He, O, Fe_bare)")
    for tag, rkey in rad_erec_runs:
        E_H_ode, E_H_cb, _, _ = E_rec_map[rkey]
        for lbl, md in [("tot_rel", rmap[tag]["metrics_tot"]), ("esc_cont", rmap[tag]["metrics_esc"])]:
            rf50 = []
            rtat = []
            for sp, Z, A in [("H", 1, 1), ("He", 2, 4), ("O", 8, 16), ("Fe", 26, 56)]:
                E_rec_sp = E_H_ode * ((Z**2 / A) ** (2.0 / 3.0))
                rf50.append(md[sp]["E_f50"] / E_rec_sp)
                rtat.append(md[sp]["E_eff_tat"] / E_rec_sp)
            print(f"  {tag:20s} | {lbl:8s} | {E_H_ode:8.2f} | "
                  f"{rf50[0]:5.2f}, {rf50[1]:5.2f}, {rf50[2]:5.2f}, {rf50[3]:5.2f}     | "
                  f"{rtat[0]:5.2f}, {rtat[1]:5.2f}, {rtat[2]:5.2f}, {rtat[3]:5.2f}")
    # Assert quantitatively that WIM, WNM, and S6_Fid_Tat21Diff tot_rel H lie well below E_rec
    for tag, rkey in [("B3_WIM_Active", "WIM"), ("B4_WNM_Active", "WNM"), ("S6_Fid_Tat21Diff", "Fiducial")]:
        E_H_ode = E_rec_map[rkey][0]
        mh = rmap[tag]["metrics_tot"]["H"]
        assert mh["E_f50"] / E_H_ode < 0.60 and mh["E_eff_tat"] / E_H_ode < 0.50

    print(f"\n[4] TIME-RESOLVED ESCAPE SPECTRUM EVOLUTION (Fiducial n=1 & WNM n=0.35)")
    for tag in ["B1_Fiducial_Active", "B4_WNM_Active"]:
        print(f"  --- {tag} ---")
        print("  t(kyr) | x_sh  | R(pc) | v(km/s) | E_pk_H | E_pk_O | E_pk_Fe | dlnF/dlnE(1-10M) H / O | F_H(10M) | F_O(10M)")
        H, O, Fe = rmap[tag]["compact"]["H"], rmap[tag]["compact"]["O"], rmap[tag]["compact"]["Fe"]
        E = H["E_MeVn"]
        j10 = int(np.argmin(np.abs(E - 10.0)))
        m1_10 = (E >= 1.0) & (E <= 10.0)
        m_le = (E >= 0.05) & (E <= 2000.0)
        for ts in sorted(H["snapshots"].keys()):
            sh, so, sfe = H["snapshots"][ts], O["snapshots"][ts], Fe["snapshots"][ts]
            fh, fo, ffe = sh["F_esc"], so["F_esc"], sfe["F_esc"]
            epk_h = E[m_le][np.argmax(E[m_le] * fh[m_le])]
            epk_o = E[m_le][np.argmax(E[m_le] * fo[m_le])]
            epk_fe = E[m_le][np.argmax(E[m_le] * ffe[m_le])]
            sl_h = float(np.polyfit(np.log(E[m1_10]), np.log(np.maximum(fh[m1_10], 1e-300)), 1)[0])
            sl_o = float(np.polyfit(np.log(E[m1_10]), np.log(np.maximum(fo[m1_10], 1e-300)), 1)[0])
            print(f"  {sh['t_kyr']:6.1f} | {sh['x_i_sh']:.3f} | {sh['R_sh_pc']:5.1f} | {sh['v_sh_kms']:7.1f} | "
                  f"{epk_h:6.1f} | {epk_o:6.1f} | {epk_fe:7.1f} | {sl_h:+7.2f} / {sl_o:+6.2f} | {fh[j10]:8.2e} | {fo[j10]:8.2e}")

    print(f"\n[5] PHYSICAL SENSITIVITY SWEEPS [tot_rel, E_min=0.1 MeV/n]")
    print("  Run                  | H E_f50 | O E_f50 | Fe E_f50 | Fe/H(f50) | H E_Tat | O E_Tat | Fe E_Tat | Fe f_min | gO(10-100)")
    for tag in ["B1_Fiducial_Active", "S1_Fid_BareQ", "S2_Fid_Kap1.0_Par", "S3_Fid_Kap0.05_Tan",
                "S4_Fid_HardDSA", "S5_Fid_XiVel1", "S6_Fid_Tat21Diff", "S7_Fid_B0_3uG", "S8_Fid_B0_10uG",
                "S9_Fid_ChiEsc025", "B6_HIM_Tat21", "S10_HIM_BareQ"]:
        mt = rmap[tag]["metrics_tot"]
        ratio_f50 = mt["Fe"]["E_f50"] / mt["H"]["E_f50"] if (np.isfinite(mt["H"]["E_f50"]) and np.isfinite(mt["Fe"]["E_f50"])) else np.nan
        print(f"  {tag:20s} | {fmt_opt(mt['H']['E_f50'],7,2)} | {fmt_opt(mt['O']['E_f50'],7,2)} | {fmt_opt(mt['Fe']['E_f50'],8,2)} | "
              f"{fmt_opt(ratio_f50,9,2)} | {mt['H']['E_eff_tat']:7.2f} | {mt['O']['E_eff_tat']:7.2f} | {mt['Fe']['E_eff_tat']:8.2f} | "
              f"{mt['Fe']['f_norm_min']:8.4f} | {mt['O']['gamma_10_100']:10.2f}")
    # Verify B0-invariance (<16% across 3.3x B0) and integral-limit-independent HIM partial-ionization shift for Fe
    assert abs(rmap["S7_Fid_B0_3uG"]["metrics_tot"]["Fe"]["E_eff_tat"] - rmap["S8_Fid_B0_10uG"]["metrics_tot"]["Fe"]["E_eff_tat"]) / rmap["B1_Fiducial_Active"]["metrics_tot"]["Fe"]["E_eff_tat"] < 0.16
    assert rmap["S10_HIM_BareQ"]["metrics_tot"]["Fe"]["E_f50"] / rmap["B6_HIM_Tat21"]["metrics_tot"]["Fe"]["E_f50"] > 2.5
    assert rmap["B6_HIM_Tat21"]["metrics_tot"]["Fe"]["f_norm_min"] / rmap["S10_HIM_BareQ"]["metrics_tot"]["Fe"]["f_norm_min"] > 15.0
    assert rmap["S10_HIM_BareQ"]["metrics_tot"]["Fe"]["E_eff_tat"] / rmap["B6_HIM_Tat21"]["metrics_tot"]["Fe"]["E_eff_tat"] > 3.5

    # ------------------------------------------------------------------
    # PART 6: E_min Sensitivity, Integral-Limit-Independent Flux Ratios,
    #         Abundance Bias, and Honest Voyager 1 / Tat21 Table 2 Comparison
    # ------------------------------------------------------------------
    print(f"\n[6a] LOWER-INTEGRATION-LIMIT (E_min) SENSITIVITY OF E_eff_Tat AND B(H/Fe) [tot_rel]")
    E_min_vals = [0.01, 0.03, 0.10, 0.30, 1.00]
    sens_tags = ["B1_Fiducial_Active", "B2_Fiducial_Quenched", "B3_WIM_Active", "B4_WNM_Active",
                 "B5_W44_Active", "S6_Fid_Tat21Diff", "B7_DenseSB_n005", "B6_HIM_Tat21", "S10_HIM_BareQ"]
    emin_store = {}
    for Emin in E_min_vals:
        print(f"  --- E_min = {Emin:.2f} MeV/n ---")
        emin_store[Emin] = {}
        for tag in sens_tags:
            cs = rmap[tag]["compact"]
            E, dE, pn, beta = cs["H"]["E_MeVn"], cs["H"]["dE_bin"], cs["H"]["pn_c"], cs["H"]["beta_c"]
            et, nr = {}, {}
            for sp in ("H", "He", "O", "Fe"):
                g_he = rmap[tag]["metrics_tot"][sp]["gamma_he"]
                et[sp], nr[sp] = compute_E_eff_tat(E, dE, pn, beta, cs[sp]["dNdE_tot_rel"], g_he, E_min_int=Emin)
            B_HFe = nr["H"] / nr["Fe"]
            split_FeH = et["Fe"] / et["H"]
            emin_store[Emin][tag] = (et["H"], et["O"], et["Fe"], split_FeH, B_HFe)
            print(f"    {tag:20s}: E_Tat H={et['H']:6.3f}, O={et['O']:7.3f}, Fe={et['Fe']:7.3f} | Fe/H={split_FeH:6.2f}x | B(H/Fe)={B_HFe:5.2f}x")
    # Assert radiative B1-B4 converge to <2% across E_min=0.01..0.10, while B6_HIM tracks E_min
    for tag in ["B1_Fiducial_Active", "B2_Fiducial_Quenched", "B3_WIM_Active", "B4_WNM_Active"]:
        h01, _, fe01, _, b01 = emin_store[0.01][tag]
        h10, _, fe10, _, b10 = emin_store[0.10][tag]
        assert abs(h10 - h01) / h01 < 0.01 and abs(b10 - b01) / b01 < 0.01
    assert abs(emin_store[0.03]["B6_HIM_Tat21"][0] - 0.03) / 0.03 < 0.05
    assert abs(emin_store[0.10]["B6_HIM_Tat21"][0] - 0.10) / 0.10 < 0.05
    assert emin_store[0.01]["B6_HIM_Tat21"][4] > 2.5 * emin_store[0.10]["B6_HIM_Tat21"][4]

    print(f"\n[6b] INTEGRAL-LIMIT-INDEPENDENT DIFFERENTIAL FLUX RATIOS R_diff(H/Fe; E) & ABUNDANCE BIAS (E_min=0.1)")
    him_c, wim_c = rmap["B6_HIM_Tat21"]["compact"], rmap["B3_WIM_Active"]["compact"]
    E, dE, pn, beta = him_c["H"]["E_MeVn"], him_c["H"]["dE_bin"], him_c["H"]["pn_c"], him_c["H"]["beta_c"]
    i1G = int(np.argmin(np.abs(E - 1000.0)))
    pl_norm = ((pn**2 / beta) * ((pn / pn[i1G]) ** (-4.2)))
    pl_norm /= pl_norm[i1G]
    N_pl_01 = float(np.sum(pl_norm[E >= 0.1] * dE[E >= 0.1]))
    N_pl_30 = float(np.sum(pl_norm[E >= 3.0] * dE[E >= 3.0]))
    E_probes = [0.1, 0.3, 1.0, 3.0, 10.0]
    j_probes = [int(np.argmin(np.abs(E - ep))) for ep in E_probes]
    print(f"  Exact probe bin centers [MeV/n]: {[round(float(E[j]), 3) for j in j_probes]}")
    print("  Run                  | R_diff(H/Fe) @ 0.1 / 0.3 / 1.0 / 3.0 / 10 MeV/n | B(H/Fe,0.1) | B(He/Fe,0.1) | B(O/Fe,0.1) | N_H(>0.1)/N_PL(0.1, 3.0)")
    for tag in ["B1_Fiducial_Active", "B2_Fiducial_Quenched", "B3_WIM_Active", "B4_WNM_Active", "B5_W44_Active", "S6_Fid_Tat21Diff", "B7_DenseSB_n005", "B6_HIM_Tat21"]:
        cs = rmap[tag]["compact"]
        sh_n = cs["H"]["dNdE_tot_rel"] / cs["H"]["dNdE_tot_rel"][i1G]
        sfe_n = cs["Fe"]["dNdE_tot_rel"] / cs["Fe"]["dNdE_tot_rel"][i1G]
        rdiffs = [float(sh_n[j] / max(sfe_n[j], 1e-30)) for j in j_probes]
        Nr_sp = {sp: float(np.sum(cs[sp]["dNdE_tot_rel"][E >= 0.1] * dE[E >= 0.1]) / cs[sp]["dNdE_tot_rel"][i1G]) for sp in ("H", "He", "O", "Fe")}
        note = " [E_min-ctrl]" if tag == "B6_HIM_Tat21" else ""
        print(f"  {tag:20s} | {rdiffs[0]:5.2f} / {rdiffs[1]:5.2f} / {rdiffs[2]:5.2f} / {rdiffs[3]:5.2f} / {rdiffs[4]:5.2f}       | "
              f"{Nr_sp['H']/Nr_sp['Fe']:10.2f}x | {Nr_sp['He']/Nr_sp['Fe']:11.2f}x | {Nr_sp['O']/Nr_sp['Fe']:10.2f}x | "
              f"{Nr_sp['H']/N_pl_01:5.3f}, {Nr_sp['H']/N_pl_30:5.3f}{note}")
    s6m = rmap["S6_Fid_Tat21Diff"]["metrics_tot"]
    print(f"  S6_Fid_Tat21Diff He  : E_f50={s6m['He']['E_f50']:.2f}, E_eff_Tat(0.1)={s6m['He']['E_eff_tat']:.2f} MeV/n")

    print("\n[6c] HONEST COMPARISON OF LOW-ENERGY SLOPES VS. TATISCHEFF ET AL. (2021) TABLE 2")
    print("  Tat21 Table 2 inferred source slopes (E <= E_break): H = 4.10 +- 0.03 [4.07, 4.13], He = 3.98 +0.08/-0.20 [3.78, 4.06], O = 3.32 +0.18/-0.24 [3.08, 3.50]")
    tat_ranges = {"H": (4.07, 4.13), "He": (3.78, 4.06), "O": (3.08, 3.50)}
    def in_1sig(gdict):
        flags = []
        for sp in ("H", "He", "O"):
            lo, hi = tat_ranges[sp]
            flags.append(f"{sp}:{'IN' if (lo <= gdict[sp] <= hi) else 'OUT'}")
        return ",".join(flags)

    for tag in ["B1_Fiducial_Active", "B3_WIM_Active", "B4_WNM_Active", "B5_W44_Active", "S6_Fid_Tat21Diff", "B7_DenseSB_n005", "B6_HIM_Tat21"]:
        mt = rmap[tag]["metrics_tot"]
        g330 = {sp: mt[sp]["gamma_3_30"] for sp in ("H", "He", "O", "Fe")}
        g10100 = {sp: mt[sp]["gamma_10_100"] for sp in ("H", "He", "O")}
        g3160 = {sp: mt[sp]["gamma_3_160"] for sp in ("H", "He", "O")}
        print(f"  {tag:20s} | (3-30) H={g330['H']:.2f} He={g330['He']:.2f} O={g330['O']:.2f} Fe={g330['Fe']:.2f} [{in_1sig(g330)}] | "
              f"(10-100) H={g10100['H']:.2f} He={g10100['He']:.2f} O={g10100['O']:.2f} | (3-160) H={g3160['H']:.2f} He={g3160['He']:.2f} O={g3160['O']:.2f}")

    print("  Two-component composite a_SB*HIM(n=0.01) + (1-a_SB)*WIM(n=0.35):")
    for a_SB in [1.0, 0.80, 0.72, 0.50, 0.25, 0.0]:
        g330, g10100, g3160 = {}, {}, {}
        for sp_n in ("H", "He", "O", "Fe"):
            sh, sw = him_c[sp_n]["dNdE_tot_rel"], wim_c[sp_n]["dNdE_tot_rel"]
            smix = a_SB * (sh / sh[i1G]) + (1.0 - a_SB) * (sw / sw[i1G])
            m = compute_spectral_metrics({"E_MeVn": E, "dE_bin": dE, "pn_c": pn, "beta_c": beta, "dNdE_tot_rel": smix, "dNdE_esc_cont": smix, "dNdE_inj": him_c[sp_n]["dNdE_inj"]}, "tot_rel", E_min_int=0.1)
            g330[sp_n], g10100[sp_n], g3160[sp_n] = m["gamma_3_30"], m["gamma_10_100"], m["gamma_3_160"]
        print(f"    a_SB={a_SB:4.2f}          | (3-30) H={g330['H']:.2f} He={g330['He']:.2f} O={g330['O']:.2f} Fe={g330['Fe']:.2f} [{in_1sig(g330)}] | "
              f"(10-100) H={g10100['H']:.2f} He={g10100['He']:.2f} O={g10100['O']:.2f} | (3-160) H={g3160['H']:.2f} He={g3160['He']:.2f} O={g3160['O']:.2f}")
        if a_SB in (0.72, 0.80):
            # Explicitly verify that the composite falls outside Tat21 Table 2 1-sigma for He and O
            assert g330["He"] > tat_ranges["He"][1] and g330["O"] > tat_ranges["O"][1]
    # Explicitly verify that DenseSB falls below Tat21 Table 2 1-sigma for all three in 3-30 MeV/n
    for sp in ("H", "He", "O"):
        assert rmap["B7_DenseSB_n005"]["metrics_tot"][sp]["gamma_3_30"] < tat_ranges[sp][0]

    print(f"\n[7] GRID REFINEMENT CONVERGENCE (0.75x vs 1.0x vs 1.5x in N_r, N_p, N_t; E_min=0.1)")
    for lbl, ct, bt, ft in [("Fiducial Active", "C1_Fid_Coarse", "B1_Fiducial_Active", "C2_Fid_Fine"),
                             ("WNM Active",      "C3_WNM_Coarse", "B4_WNM_Active",      "C4_WNM_Fine")]:
        print(f"  --- {lbl} [tot_rel] ---")
        for sp_n in ("H", "He", "O", "Fe"):
            mc, mb, mf = rmap[ct]["metrics_tot"][sp_n], rmap[bt]["metrics_tot"][sp_n], rmap[ft]["metrics_tot"][sp_n]
            re_f50 = abs(mb["E_f50"] - mf["E_f50"]) / max(mf["E_f50"], 1e-6) * 100.0
            re_tat = abs(mb["E_eff_tat"] - mf["E_eff_tat"]) / max(mf["E_eff_tat"], 1e-6) * 100.0
            assert re_f50 < 10.0 and re_tat < 10.0, f"Convergence check failed for {lbl} {sp_n}"
            print(f"    {sp_n:2s}: E_f50={mc['E_f50']:6.2f}/{mb['E_f50']:6.2f}/{mf['E_f50']:6.2f} ({re_f50:4.2f}%), "
                  f"E_Tat(0.1)={mc['E_eff_tat']:6.2f}/{mb['E_eff_tat']:6.2f}/{mf['E_eff_tat']:6.2f} ({re_tat:4.2f}%), "
                  f"g(10-100)={mc['gamma_10_100']:.2f}/{mb['gamma_10_100']:.2f}/{mf['gamma_10_100']:.2f}")

    print(f"\nALL VERIFICATION CHECKS PASSED (elapsed = {time.time() - t0:.2f} s).")

if __name__ == "__main__":
    main()
