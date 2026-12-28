#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-000810 (PC-810):
"Age of Earth's inner core and power source of the early geodynamo"

Dependencies: Python 3 standard library, numpy, scipy only. No network calls.
Reproduces every quantitative result, table, bound, and assertion in SOLUTION.md.
"""

import time
import numpy as np
from scipy.integrate import cumulative_trapezoid, quad, solve_ivp
from scipy.optimize import brentq

t_global_start = time.time()

# ==============================================================================
# 0. PUBLISHED PHYSICAL CONSTANTS & POLYNOMIALS (VERBATIM FROM OPENED SOURCES)
# ==============================================================================
G = 6.67259e-11                # Davies (2015) parameters_core.f90 [m^3 kg^-1 s^-2]
KB = 1.3806488e-23             # Boltzmann constant [J K^-1]
EV_TO_J = 1.602176565e-19      # eV to J
NA = 6.02214129e23             # Avogadro constant [mol^-1]
PI = np.pi
SEC_PER_YR = 365.0 * 86400.0
SEC_PER_MYR = 1.0e6 * SEC_PER_YR
SEC_PER_GYR = 1.0e9 * SEC_PER_YR
T_AGE_EARTH = 4.5 * SEC_PER_GYR
LAM_K40 = np.log(2.0) / (1.248e9 * SEC_PER_YR)  # Davies (2015) parameters_core.f90 (t1/2 = 1.248 Gyr)

R_CMB = 3480.0e3               # Core radius [m] (PREM / Davies 2015)
R_IC_NOW = 1221.0e3            # Present inner core radius [m] (PREM / Davies 2015 / NREE 2025)
P_CMB_D15 = 139.0e9            # CMB pressure in Davies (2015) th_drho=*.in [Pa]
CP_CORE = 715.0                # Core specific heat capacity [J kg^-1 K^-1] (Davies 2015 Table 1)
L_FIXED = 750.0e3              # Fixed latent heat [J kg^-1] (Davies 2015 core_model.f90 / DD23)

# PREM density polynomial coefficients from Davies (2015) th_drho=*.in (r in km):
RHO_OC_BASE = (12581.0, -0.198444, -8.94481e-5, -2.14483e-8)
RHO_IC_BASE = (13088.0, 0.0, -2.17528e-4)

# Pure-Fe melting curve & entropy of melting (Alfe et al. 2002 fit in Davies 2015 th_drho=*.in, P in GPa):
TM_ALFE_POLY = (1445.18, 34.5262, -0.131194, 0.000307266, -2.73634e-7)
DS_ALFE_POLY = (1.91122, -0.0119061, 7.09023e-5, -1.94169e-7, 1.9541e-10)  # [k_B / atom]

# Partitioning thermodynamic parameters (Alfe et al. 2002 / Davies 2015 core_model.f90):
# (dmu_eV, lam_l_eV, lam_s_eV)
PART_O = (-2.6, 3.25, 0.0)
PART_SI = (-0.05, 3.6, 2.7)

# Atomic masses [g/mol] and compositional expansivities:
A_FE, A_O, A_SI, A_C = 55.845, 15.999, 28.0855, 12.011
ALPHA_C_O = 1.10               # Davies (2015) Table 1
ALPHA_C_SI = 0.87              # Davies (2015) Table 1; Wilson et al. (2022)
ALPHA_C_C = 1.282              # Mita et al. (2024) Table 3 / Umemoto & Hirose (2020)

# Three benchmark compositions & exact radial polynomials from Davies (2015) OSF th_drho=*.in & NREE (2025):
COMPOSITIONS = {
    'drho=0.6': dict(
        label='Fe0.82O0.08Si0.10',
        xO_now=0.08, xSi_now=0.10,
        t_poly=(1.0, -2.34716e-8, -2.39387e-8, -2.5568e-14),
        k_poly=(170.337, -0.00290733, -4.43112e-6),
        Tm_man_init=3400.0,
        Tcmb_in=4192.0,
    ),
    'drho=0.8': dict(
        label='Fe0.79O0.13Si0.08',
        xO_now=0.13, xSi_now=0.08,
        t_poly=(1.0, 3.00531e-6, -2.57791e-8, 2.8425e-13),
        k_poly=(154.922, 0.000836542, -4.86819e-6),
        Tm_man_init=3400.0,
        Tcmb_in=4046.0,
    ),
    'drho=1.0': dict(
        label='Fe0.81O0.17Si0.02',
        xO_now=0.17, xSi_now=0.02,
        t_poly=(1.0, 2.0096e-8, -2.39873e-8, -1.48852e-14),
        k_poly=(162.242, -0.0058497, -3.40406e-6),
        Tm_man_init=3000.0,
        Tcmb_in=3898.0,
    ),
}

# Mantle DB14 constants (Driscoll & Bercovici 2014; Driscoll & Davies 2023 Appendix A; Leeds driscol_bercovici14/main.py):
R_SURF = 6371.0e3
D_MAN = R_SURF - R_CMB
R_AV = 0.5 * (R_SURF + R_CMB)
ALPHA_M, G_M, KAPPA_M, CP_M, RAC = 3.0e-5, 9.8, 1.0e-6, 1265.0, 660.0
K_UM, K_LM, T_SURF = 4.2, 10.0, 290.0
AV_M, RG, M_MAN = 3.0e5, 8.31446261815324, 4.06e24
ETA_U = np.exp(-(R_SURF - R_AV) * ALPHA_M * G_M / CP_M)
ETA_L = np.exp(-(R_CMB - R_AV) * ALPHA_M * G_M / CP_M)
C_U_MAN = 4.0 * PI * R_SURF**2 * K_UM * (ALPHA_M * G_M / (KAPPA_M * RAC))**(1.0 / 3.0)
C_L_MAN = 4.0 * PI * R_CMB**2 * K_LM * (ALPHA_M * G_M / (KAPPA_M * RAC))**(1.0 / 3.0)


def eval_poly(coeffs, x):
    val = np.zeros_like(x, dtype=float) if isinstance(x, np.ndarray) else 0.0
    for p, c in enumerate(coeffs):
        val = val + c * (x ** p)
    return val


def eval_poly_deriv(coeffs, x):
    val = np.zeros_like(x, dtype=float) if isinstance(x, np.ndarray) else 0.0
    for p in range(1, len(coeffs)):
        val = val + p * coeffs[p] * (x ** (p - 1))
    return val


def mole_to_mass_OSi(xO, xSi):
    xFe = 1.0 - xO - xSi
    mbar = xFe * A_FE + xO * A_O + xSi * A_SI
    return (xO * A_O) / mbar, (xSi * A_SI) / mbar


def mass_to_mole_OSi(cO, cSi):
    cFe = 1.0 - cO - cSi
    nO, nSi, nFe = cO / A_O, cSi / A_SI, cFe / A_FE
    nt = nO + nSi + nFe
    return nO / nt, nSi / nt


def mole_to_mass_C(xC):
    mbar = (1.0 - xC) * A_FE + xC * A_C
    return (xC * A_C) / mbar


def mass_to_mole_C(cC):
    nC, nFe = cC / A_C, (1.0 - cC) / A_FE
    return nC / (nC + nFe)


def solve_alfe_partitioning(xl, TmFe, dS_kB, part_params):
    """Solve Alfe et al. (2002) / Davies (2015) core_model.f90 chemical equilibrium for x_s given x_l."""
    if xl <= 1.0e-12:
        return 0.0
    dmu, lam_l, lam_s = part_params
    kBT_eV = KB * TmFe / EV_TO_J

    def f(xs):
        return dmu + lam_l * xl - lam_s * xs - kBT_eV * np.log(xs / xl) * (dS_kB + (xs - xl)) / dS_kB

    lo = max(1.0e-15, xl * 1.0e-8)
    hi = min(0.99, max(xl * 2.0, 0.25))
    return brentq(f, lo, hi, xtol=1e-13)


def core_mass_at(r0_oc, ri_m):
    rik, rck = ri_m / 1.0e3, R_CMB / 1.0e3
    i0, _, i2 = RHO_IC_BASE
    _, r1, r2, r3 = RHO_OC_BASE
    M_ic = 4.0 * PI * 1.0e9 * (i0 * rik**3 / 3.0 + i2 * rik**5 / 5.0) if ri_m > 0 else 0.0
    F_oc = lambda x: 4.0 * PI * 1.0e9 * (r0_oc * x**3 / 3.0 + r1 * x**4 / 4.0 + r2 * x**5 / 5.0 + r3 * x**6 / 6.0)
    M_oc = F_oc(rck) - F_oc(rik)
    return M_ic + M_oc, M_ic, M_oc


M_CORE_TOT, M_IC_NOW, M_OC_NOW = core_mass_at(RHO_OC_BASE[0], R_IC_NOW)


def rho0_oc_conserved(ri_m):
    """Exact rho0_oc(r_i) conserving total core mass M_CORE_TOT (Davies 2015 core_model.f90 lines 838-852)."""
    rik, rck = ri_m / 1.0e3, R_CMB / 1.0e3
    i0, _, i2 = RHO_IC_BASE
    _, r1, r2, r3 = RHO_OC_BASE
    M_ic = 4.0 * PI * 1.0e9 * (i0 * rik**3 / 3.0 + i2 * rik**5 / 5.0) if ri_m > 0 else 0.0
    rem = lambda x: 4.0 * PI * 1.0e9 * (r1 * x**4 / 4.0 + r2 * x**5 / 5.0 + r3 * x**6 / 6.0)
    V_oc_m3 = (4.0 * PI / 3.0) * (rck**3 - rik**3) * 1.0e9
    return (M_CORE_TOT - M_ic - (rem(rck) - rem(rik))) / V_oc_m3


class CoreModel:
    """Self-consistent Davies (2015) / NREE (2025) 1D hydrostatic & thermodynamic core model."""

    def __init__(self, comp_key, k_cmb=70.0, L_mode='Tm_dS', P_cmb=P_CMB_D15,
                 static_P=False, k_radial=False, Tm_shift=0.0):
        self.comp_key = comp_key
        self.cfg = COMPOSITIONS[comp_key]
        self.k_cmb = k_cmb
        self.L_mode = L_mode
        self.P_cmb = P_cmb
        self.static_P = static_P
        self.k_radial = k_radial
        self.Tm_shift = Tm_shift

        self.r = np.linspace(0.0, R_CMB, 1741)  # 2 km radial grid
        self.rk = self.r / 1.0e3
        self.t_poly = self.cfg['t_poly']
        self.k_poly = self.cfg['k_poly']
        self.f_ad = eval_poly(self.t_poly, self.rk)
        self.df_ad_dr = eval_poly_deriv(self.t_poly, self.rk) / 1.0e3
        self.f_cmb = self.f_ad[-1]

        # Present-day & all-liquid hydrostatic profiles
        self.rho_now, self.g_now, self.psi_now, self.P_now = self._hydro_profiles(R_IC_NOW)
        self.rho_liq, self.g_liq, self.psi_liq, self.P_liq = self._hydro_profiles(0.0)

        # Solve Alfe (2002) solid-liquid partitioning at present-day ICB conditions
        P_icb_now_GPa = np.interp(R_IC_NOW, self.r, self.P_now) / 1.0e9
        TmFe_now = eval_poly(TM_ALFE_POLY, P_icb_now_GPa)
        dS_now = eval_poly(DS_ALFE_POLY, P_icb_now_GPa)
        self.xO_now = self.cfg['xO_now']
        self.xSi_now = self.cfg['xSi_now']
        self.xO_s = solve_alfe_partitioning(self.xO_now, TmFe_now, dS_now, PART_O)
        self.xSi_s = solve_alfe_partitioning(self.xSi_now, TmFe_now, dS_now, PART_SI)
        self.cO_now, self.cSi_now = mole_to_mass_OSi(self.xO_now, self.xSi_now)
        self.cO_s, self.cSi_s = mole_to_mass_OSi(self.xO_s, self.xSi_s)

        # Exact bulk (pre-nucleation) mass fractions from global solute conservation
        self.cO_pre = (M_OC_NOW * self.cO_now + M_IC_NOW * self.cO_s) / M_CORE_TOT
        self.cSi_pre = (M_OC_NOW * self.cSi_now + M_IC_NOW * self.cSi_s) / M_CORE_TOT
        self.xO_pre, self.xSi_pre = mass_to_mole_OSi(self.cO_pre, self.cSi_pre)

        # All-liquid thermodynamic & entropy structural constants
        self.C_cen = np.trapezoid(4.0 * PI * self.r**2 * self.rho_liq * CP_CORE * self.f_ad, self.r)
        self.C_cmb = self.C_cen / self.f_cmb
        self.S0 = np.trapezoid(4.0 * PI * self.r**2 * self.rho_liq * CP_CORE * (self.f_ad / self.f_cmb - 1.0), self.r)
        self.R0 = np.trapezoid(4.0 * PI * self.r**2 * self.rho_liq * (1.0 - self.f_cmb / self.f_ad), self.r) / M_CORE_TOT
        self.I_rhopsi_abs = np.trapezoid(4.0 * PI * self.r**2 * self.rho_liq * (-self.psi_liq), self.r)

        # Conduction entropy per unit k_CMB (uniform k and Davies 2015 radial k(r) shape)
        k_rad_prof = eval_poly(self.k_poly, self.rk)
        self.k_cmb_d15_native = k_rad_prof[-1]
        k_shape_rad = k_rad_prof / self.k_cmb_d15_native
        self.Ek_unif_per_k = np.trapezoid(4.0 * PI * self.r**2 * (self.df_ad_dr / self.f_ad)**2, self.r)
        self.Ek_rad_per_k = np.trapezoid(4.0 * PI * self.r**2 * k_shape_rad * (self.df_ad_dr / self.f_ad)**2, self.r)
        # Present-day Ek with native Davies radial k(r) (for Table 3 benchmark)
        self.Ek_d15_native = self.k_cmb_d15_native * self.Ek_rad_per_k

        # Tabulate EL(ri), Eg(ri), Tc_eq(ri), Cr(ri) on ri in [0, 2200 km]
        self.ri_tab = np.linspace(0.0, 2200.0e3, 221)  # 10 km steps (verified identical to 5 km to <0.02 K)
        nt = len(self.ri_tab)
        self.Mic_tab = np.zeros(nt)
        self.P_icb_tab = np.zeros(nt)
        self.EL_tab = np.zeros(nt)
        self.Eg_tab = np.zeros(nt)
        self.dEL_dri_tab = np.zeros(nt)
        self.dEg_dri_tab = np.zeros(nt)
        self.f_icb_tab = eval_poly(self.t_poly, self.ri_tab / 1.0e3)
        self.Tc_eq_tab = np.zeros(nt)

        for idx, ri in enumerate(self.ri_tab):
            _, Mic, Moc = core_mass_at(rho0_oc_conserved(ri), ri)
            self.Mic_tab[idx] = Mic
            rho, g, psi, P = self._hydro_profiles(ri)
            P_use = self.P_now if static_P else P
            P_icb = np.interp(ri, self.r, P_use)
            self.P_icb_tab[idx] = P_icb
            Pg = P_icb / 1.0e9
            TmFe = eval_poly(TM_ALFE_POLY, Pg) + self.Tm_shift
            dS = eval_poly(DS_ALFE_POLY, Pg)
            rik = ri / 1.0e3
            rho_ic_b = RHO_IC_BASE[0] + RHO_IC_BASE[2] * rik**2
            L_loc = L_FIXED if L_mode == 'fixed' else TmFe * dS * KB * NA * 1000.0 / A_FE
            self.dEL_dri_tab[idx] = 4.0 * PI * ri**2 * rho_ic_b * L_loc

            mask = self.r >= ri
            psi_icb = np.interp(ri, self.r, psi)
            I_oc = np.trapezoid(4.0 * PI * self.r[mask]**2 * rho[mask] * psi[mask], self.r[mask]) - Moc * psi_icb
            cO_l = (M_CORE_TOT * self.cO_pre - Mic * self.cO_s) / Moc
            cSi_l = (M_CORE_TOT * self.cSi_pre - Mic * self.cSi_s) / Moc
            Cc_O = 4.0 * PI * ri**2 * rho_ic_b * (cO_l - self.cO_s) / Moc
            Cc_Si = 4.0 * PI * ri**2 * rho_ic_b * (cSi_l - self.cSi_s) / Moc
            self.dEg_dri_tab[idx] = (ALPHA_C_O * Cc_O + ALPHA_C_SI * Cc_Si) * I_oc

            if idx > 0:
                dr = self.ri_tab[idx] - self.ri_tab[idx - 1]
                self.EL_tab[idx] = self.EL_tab[idx - 1] + 0.5 * (self.dEL_dri_tab[idx] + self.dEL_dri_tab[idx - 1]) * dr
                self.Eg_tab[idx] = self.Eg_tab[idx - 1] + 0.5 * (self.dEg_dri_tab[idx] + self.dEg_dri_tab[idx - 1]) * dr

            xO_l, xSi_l = mass_to_mole_OSi(cO_l, cSi_l)
            Tm_eq = TmFe + (TmFe / dS) * ((self.xO_s - xO_l) + (self.xSi_s - xSi_l))
            self.Tc_eq_tab[idx] = Tm_eq / self.f_icb_tab[idx]

        dTcmb_dri = np.gradient(self.Tc_eq_tab * self.f_cmb, self.ri_tab)
        self.Cr_tab = np.where(dTcmb_dri < -1.0e-12, 1.0 / dTcmb_dri, 0.0)
        self.Cr_tab[0] = self.Cr_tab[1]

    def _hydro_profiles(self, ri_m):
        rik = ri_m / 1.0e3
        r0 = rho0_oc_conserved(ri_m)
        _, r1, r2, r3 = RHO_OC_BASE
        i0, _, i2 = RHO_IC_BASE
        rho_oc = r0 + r1 * self.rk + r2 * self.rk**2 + r3 * self.rk**3
        rho_ic = i0 + i2 * self.rk**2
        rho = np.where(self.r <= ri_m, rho_ic, rho_oc) if ri_m > 0 else rho_oc.copy()
        Mic_f = lambda x: 4.0 * PI * 1.0e9 * (i0 * x**3 / 3.0 + i2 * x**5 / 5.0)
        Moc_f = lambda x: 4.0 * PI * 1.0e9 * (r0 * x**3 / 3.0 + r1 * x**4 / 4.0 + r2 * x**5 / 5.0 + r3 * x**6 / 6.0)
        M_enc = np.where(self.r <= ri_m, Mic_f(self.rk), Mic_f(rik) + Moc_f(self.rk) - Moc_f(rik)) if ri_m > 0 else Moc_f(self.rk)
        g = np.zeros_like(self.r)
        nz = self.r > 0
        g[nz] = G * M_enc[nz] / (self.r[nz]**2)
        psi0 = np.concatenate([[0.0], cumulative_trapezoid(g, self.r)])
        psi = psi0 - psi0[-1]
        irg = np.concatenate([[0.0], cumulative_trapezoid(rho * g, self.r)])
        P = self.P_cmb + (irg[-1] - irg)
        return rho, g, psi, P

    def Tm_at_P(self, P_pa, cO, cSi):
        xO, xSi = mass_to_mole_OSi(cO, cSi)
        Pg = P_pa / 1.0e9
        TmFe = eval_poly(TM_ALFE_POLY, Pg) + self.Tm_shift
        dS = eval_poly(DS_ALFE_POLY, Pg)
        return TmFe + (TmFe / dS) * ((self.xO_s - xO) + (self.xSi_s - xSi))

    def dT_for_r_rec(self, r_rec, phi=0.0):
        """Exact central supercooling dT required to produce recalescence radius r_rec."""
        P0_pre = self.P_now[0] if self.static_P else self.P_liq[0]
        Tm0_pre = self.Tm_at_P(P0_pre, self.cO_pre, self.cSi_pre)
        Tc_post = np.interp(r_rec, self.ri_tab, self.Tc_eq_tab)
        EL = np.interp(r_rec, self.ri_tab, self.EL_tab)
        Eg = np.interp(r_rec, self.ri_tab, self.Eg_tab)
        Tc_pre = Tc_post - (1.0 - phi) * (EL + Eg) / self.C_cen
        return Tm0_pre - Tc_pre, Tc_post - Tc_pre, EL, Eg

    def solve_recalescence(self, T_c_pre, mode='recalescence', phi=0.0):
        if mode == 'no_recalescence':
            P_ref = self.P_now if self.static_P else self.P_liq
            def res(ri):
                P_i = np.interp(ri, self.r, P_ref)
                f_i = eval_poly(self.t_poly, ri / 1.0e3)
                return T_c_pre * f_i - self.Tm_at_P(P_i, self.cO_pre, self.cSi_pre)
            if res(0.0) >= 0.0:
                return 0.0, T_c_pre
            if res(2199.0e3) < 0.0:
                return 2199.0e3, T_c_pre
            return brentq(res, 0.0, 2199.0e3), T_c_pre
        else:
            def res(ri):
                Tc_post = np.interp(ri, self.ri_tab, self.Tc_eq_tab)
                EL = np.interp(ri, self.ri_tab, self.EL_tab)
                Eg = np.interp(ri, self.ri_tab, self.Eg_tab)
                return self.C_cen * (Tc_post - T_c_pre) - (1.0 - phi) * (EL + Eg)
            if res(0.0) <= 0.0:
                return 0.0, T_c_pre
            if res(2199.0e3) > 0.0:
                return 2199.0e3, np.interp(2199.0e3, self.ri_tab, self.Tc_eq_tab)
            r_rec = brentq(res, 0.0, 2199.0e3)
            return r_rec, np.interp(r_rec, self.ri_tab, self.Tc_eq_tab)


# ==============================================================================
# SECTION 1: BENCHMARKS & CONSERVATION VERIFICATION
# ==============================================================================
print("================================================================================")
print("SECTION 1: DAVIES (2015) BENCHMARK & GLOBAL CONSERVATION CHECKS")
print("================================================================================")

cm08_dyn = CoreModel('drho=0.8', k_cmb=70.0, L_mode='Tm_dS', static_P=False)
rho0_liq = rho0_oc_conserved(0.0)
assert abs(rho0_liq - 12606.643) < 0.005, f"rho0_oc(0) mismatch: {rho0_liq}"
assert abs(cm08_dyn.Ek_d15_native / 1.0e6 - 542.0) < 2.0, f"Ek benchmark mismatch: {cm08_dyn.Ek_d15_native/1e6}"
assert abs(cm08_dyn.C_cmb / 1.0e27 - 1.62) < 0.02, f"|Qs~| benchmark mismatch: {cm08_dyn.C_cmb/1e27}"

dP_center_GPa = (cm08_dyn.P_now[0] - cm08_dyn.P_liq[0]) / 1.0e9
# Non-adiabatic inner-core excess thermal energy check (if newly frozen IC stays at Tm(r) instead of Ta_post(r)):
mask_ic = cm08_dyn.r <= R_IC_NOW
Tc_now = np.interp(R_IC_NOW, cm08_dyn.ri_tab, cm08_dyn.Tc_eq_tab)
Tm_ic_prof = np.array([cm08_dyn.Tm_at_P(p, cm08_dyn.cO_now, cm08_dyn.cSi_now) for p in cm08_dyn.P_now[mask_ic]])
Ta_ic_prof = Tc_now * cm08_dyn.f_ad[mask_ic]
dU_ic_ex = np.trapezoid(4.0 * PI * cm08_dyn.r[mask_ic]**2 * cm08_dyn.rho_now[mask_ic] * CP_CORE * (Tm_ic_prof - Ta_ic_prof), cm08_dyn.r[mask_ic])
dT_ic_ex = dU_ic_ex / cm08_dyn.C_cen
# Adiabatic pressure-work ratio dE_P/dE_L (Gubbins et al. 2003 / Davies 2015: alpha_T * T * Delta_P / (rho * L)):
# Using Davies (2015) Table 1: alpha_T ~ 1.0e-5 K^-1, Delta_rho/rho_ic ~ 0.045, volume contraction dV_ic / V_ic ~ 0.045
# More directly from Davies (2015) Table 3: QP + QPL = 0.0497 * QL -> ~+4.97% of dT_L
dT_Pwork_est = 0.0497 * (np.interp(R_IC_NOW, cm08_dyn.ri_tab, cm08_dyn.EL_tab) / cm08_dyn.C_cen)

# Conservation check of solve_recalescence at dT = 60 K
Tm0_pre_08 = cm08_dyn.Tm_at_P(cm08_dyn.P_liq[0], cm08_dyn.cO_pre, cm08_dyn.cSi_pre)
r60, Tc_post_60 = cm08_dyn.solve_recalescence(Tm0_pre_08 - 60.0, mode='recalescence')
EL60 = np.interp(r60, cm08_dyn.ri_tab, cm08_dyn.EL_tab)
Eg60 = np.interp(r60, cm08_dyn.ri_tab, cm08_dyn.Eg_tab)
E_lhs = cm08_dyn.C_cen * (Tc_post_60 - (Tm0_pre_08 - 60.0))
E_rhs = EL60 + Eg60
rel_err_rec = abs(E_lhs - E_rhs) / E_rhs
assert rel_err_rec < 1.0e-10, f"Recalescence conservation failed: {rel_err_rec}"

print(f"Total core mass M_c          = {M_CORE_TOT:.6e} kg  (M_ic = {M_IC_NOW:.6e} kg, {100*M_IC_NOW/M_CORE_TOT:.2f}%)")
print(f"All-liquid rho0_oc(0)        = {rho0_liq:.3f} kg/m^3  (Davies 2015 E.in: 12606.643)")
print(f"Davies (2015) Table 3 Ek     = {cm08_dyn.Ek_d15_native/1e6:.2f} MW/K  (published: 542 MW/K; k_cmb={cm08_dyn.k_cmb_d15_native:.2f} W/m/K)")
print(f"Davies (2015) Table 3 |Qs~|  = {cm08_dyn.C_cmb/1e27:.4f}e27 J/K  (published: 1.62e27 J/K)")
print(f"Hydrostatic pressure shift   = P_now(0)={cm08_dyn.P_now[0]/1e9:.2f} GPa vs P_liq(0)={cm08_dyn.P_liq[0]/1e9:.2f} GPa (dP = -{dP_center_GPa:.2f} GPa)")
print(f"Recalescence energy residual = {rel_err_rec:.2e} (< 1e-10 verified)")
print(f"Non-adiabatic IC excess dT   = {dT_ic_ex:.2f} K (upper bound if IC frozen at Tm(r) rather than Ta_post(r))")
print(f"Pressure-work sensitivity    = +{dT_Pwork_est:.2f} K (from Davies 2015 Table 3 ratio (QP+QPL)/QL = 4.97%)")

# ==============================================================================
# SECTION 2: PILLAR 1 — RECALESCENCE DECOMPOSITION, IMIC MAPPING & MELTING CURVES
# ==============================================================================
print("\n================================================================================")
print("SECTION 2: PILLAR 1 — RECALESCENCE SUPERCOOLING CEILINGS & MELTING CURVES")
print("================================================================================")

rec_results = {}
for L_mode in ['Tm_dS', 'fixed']:
    print(f"\nTable 2A — Additive decomposition of dT_max at r_rec = 1221 km (L_mode = {L_mode}):")
    print(f"  {'Comp':8s} | {'NREE_stat':>9s} | {'dT_comp':>7s} | {'dT_L':>6s} | {'dT_g':>6s} | {'Rec_statP':>9s} | {'dT_P_hyd':>8s} | {'Rec_dynP':>8s} | {'phi=10%':>7s} | {'Iso_dynP':>8s}")
    for ck in ['drho=0.6', 'drho=0.8', 'drho=1.0']:
        cm_s = CoreModel(ck, L_mode=L_mode, static_P=True)
        cm_d = CoreModel(ck, L_mode=L_mode, static_P=False)
        f1221 = eval_poly(cm_s.t_poly, R_IC_NOW / 1.0e3)
        Tm0_s = cm_s.Tm_at_P(cm_s.P_now[0], cm_s.cO_pre, cm_s.cSi_pre)
        Tm1221_cpre_s = cm_s.Tm_at_P(np.interp(R_IC_NOW, cm_s.r, cm_s.P_now), cm_s.cO_pre, cm_s.cSi_pre)
        Tm1221_cnow_s = cm_s.Tm_at_P(np.interp(R_IC_NOW, cm_s.r, cm_s.P_now), cm_s.cO_now, cm_s.cSi_now)
        dT_nree = Tm0_s - Tm1221_cpre_s / f1221
        dT_comp = (Tm1221_cpre_s - Tm1221_cnow_s) / f1221
        EL = np.interp(R_IC_NOW, cm_d.ri_tab, cm_d.EL_tab)
        Eg = np.interp(R_IC_NOW, cm_d.ri_tab, cm_d.Eg_tab)
        dT_L = EL / cm_d.C_cen
        dT_g = Eg / cm_d.C_cen
        dT_rec_stat = dT_nree + dT_comp + dT_L + dT_g
        Tm0_d = cm_d.Tm_at_P(cm_d.P_liq[0], cm_d.cO_pre, cm_d.cSi_pre)
        dT_P_hyd = Tm0_d - Tm0_s
        dT_rec_dyn = dT_rec_stat + dT_P_hyd
        dT_rec_phi10 = dT_rec_dyn - 0.10 * (dT_L + dT_g)
        # Extreme isothermal supercooled inner core (pre-ICN core isothermal at T_icb_now inside r_ic):
        # T_iso_pre = Tm1221_cnow - (EL+Eg)/C_cen -> dT_iso = Tm0_d - T_iso_pre
        dT_iso_dyn = (Tm0_d - Tm1221_cnow_s) + (dT_L + dT_g)
        # Verify exact match with dT_for_r_rec(1221 km)
        dT_chk, _, _, _ = cm_d.dT_for_r_rec(R_IC_NOW, phi=0.0)
        assert abs(dT_chk - dT_rec_dyn) < 0.05, f"Decomposition mismatch: {dT_chk} vs {dT_rec_dyn}"
        rec_results[(L_mode, ck)] = dict(
            nree=dT_nree, comp=dT_comp, L=dT_L, g=dT_g,
            statP=dT_rec_stat, Phyd=dT_P_hyd, dynP=dT_rec_dyn, phi10=dT_rec_phi10, iso=dT_iso_dyn,
            EL=EL, Eg=Eg, Tcmb_now=np.interp(R_IC_NOW, cm_d.ri_tab, cm_d.Tc_eq_tab) * cm_d.f_cmb
        )
        print(f"  {ck:8s} | {dT_nree:9.1f} | {dT_comp:+7.1f} | {dT_L:+6.1f} | {dT_g:+6.1f} | {dT_rec_stat:9.1f} | {dT_P_hyd:+8.1f} | {dT_rec_dyn:8.1f} | {dT_rec_phi10:7.1f} | {dT_iso_dyn:8.1f}")

# Assert inverted drho=1.0 ordering without recalescence (highest drho gives LOWEST static dT_max!)
# vs strictly monotonic increasing ordering with recalescence conservation (drho=0.6 < 0.8 < 1.0)!
assert rec_results[('Tm_dS', 'drho=1.0')]['nree'] < rec_results[('Tm_dS', 'drho=0.6')]['nree']
assert rec_results[('Tm_dS', 'drho=1.0')]['nree'] < rec_results[('Tm_dS', 'drho=0.8')]['nree']
assert rec_results[('Tm_dS', 'drho=0.6')]['dynP'] < rec_results[('Tm_dS', 'drho=0.8')]['dynP'] < rec_results[('Tm_dS', 'drho=1.0')]['dynP']
assert rec_results[('Tm_dS', 'drho=0.6')]['statP'] < rec_results[('Tm_dS', 'drho=0.8')]['statP'] < rec_results[('Tm_dS', 'drho=1.0')]['statP']

# Table 2B: IMIC radius (300-750 km) and half-radius (610.5 km) mapping for drho=0.8
print("\nTable 2B — Supercooling dT(r_rec) & energy budget fraction (drho=0.8, L=Tm*dS, dynP vs NREE statP):")
cm08_stat = CoreModel('drho=0.8', L_mode='Tm_dS', static_P=True)
dE_post_0 = cm08_dyn.C_cen * rec_results[('Tm_dS', 'drho=0.8')]['dynP']
print(f"  Total post-ICN energy budget (dT=0, dynP, L=Tm*dS): dE_post(0) = {dE_post_0/1e29:.3f} x 10^29 J")
print(f"  {'r_rec (km)':>10s} | {'Vol%':>5s} | {'dT_NREE(K)':>10s} | {'dT_rec_dyn(K)':>13s} | {'dT_rec_stat(K)':>14s} | {'dT_jump(K)':>10s} | {'E_lost_NREE%':>12s}")
for rk_val in [300.0, 500.0, 610.5, 750.0, 900.0, 1100.0, 1221.0]:
    rm = rk_val * 1.0e3
    vol_pct = 100.0 * (rk_val / 1221.0)**3
    # Static NREE dT for r_sc = rm
    f_r = eval_poly(cm08_stat.t_poly, rk_val)
    Tm0_s = cm08_stat.Tm_at_P(cm08_stat.P_now[0], cm08_stat.cO_pre, cm08_stat.cSi_pre)
    Tmr_s = cm08_stat.Tm_at_P(np.interp(rm, cm08_stat.r, cm08_stat.P_now), cm08_stat.cO_pre, cm08_stat.cSi_pre)
    dT_nree_r = Tm0_s - Tmr_s / f_r
    dT_dyn_r, dT_jmp_r, EL_r, Eg_r = cm08_dyn.dT_for_r_rec(rm)
    dT_stat_r, _, _, _ = cm08_stat.dT_for_r_rec(rm)
    e_lost_pct = 100.0 * (EL_r + Eg_r) / dE_post_0
    print(f"  {rk_val:10.1f} | {vol_pct:5.1f} | {dT_nree_r:10.1f} | {dT_dyn_r:13.1f} | {dT_stat_r:14.1f} | {dT_jmp_r:+10.1f} | {e_lost_pct:12.1f}%")

# Table 2C: Alternative published melting curves (verbatim from opened sources):
# 1) Sinmyo et al. (2019) from Wilson et al. (2023a, Fig. 7): Tm(330)=5450 K, Tm(360)-Tm(330)=323 K -> dTm/dP=10.767 K/GPa
# 2) Wilson et al. (2025b, Fig. 1 & Table 1) Fe0.90C0.10: Tm(360)=5338 K, Tm(330)=5000 K -> dTm/dP=11.267 K/GPa,
#    k_D = x_l/x_s = 4 (x_s = 0.25 x_l), dTm/dx_C = -13000 K/mol frac, alpha_c,C = 1.282 (Mita 2024 Table 3 / Umemoto & Hirose 2020)
# 3) Extrapolated Fe0.85C0.15 (Wilson et al. 2025b Fig. 3 lower panel, dT_req=266 K): same slope & k_D=4, x_C=0.15
# 4) Mita et al. (2024, arXiv:2405.09890) Fe-FeH eutectic at 330 GPa: Tm(330)=4700 K, Simon-Glatzel slope ~8.8 K/GPa (p. 6)
print("\nTable 2C — Self-consistent recalescence ceilings across published melting curves (dynP, phi=0):")
P_now_0 = cm08_dyn.P_now[0] / 1.0e9
P_liq_0 = cm08_dyn.P_liq[0] / 1.0e9
P_now_1221 = np.interp(R_IC_NOW, cm08_dyn.r, cm08_dyn.P_now) / 1.0e9
P_now_610 = np.interp(610.5e3, cm08_dyn.r, cm08_dyn.P_now) / 1.0e9
# Note: in PREM/Davies, P_liq(0)-P_now(1221) = 33.92 GPa (vs P_now(0)-P_now(1221)=34.99 GPa? Wait: compute exact!)
dP_dyn_full = P_liq_0 - P_now_1221
dP_stat_full = P_now_0 - P_now_1221
f1221_08 = eval_poly(cm08_dyn.t_poly, 1221.0)
f610_08 = eval_poly(cm08_dyn.t_poly, 610.5)
dP_dyn_half = P_liq_0 - np.interp(610.5e3, cm08_dyn.ri_tab, cm08_dyn.P_icb_tab) / 1.0e9

def eval_linear_alloy_ceiling(name, Tm_icb, dTm_dP, dTm_dx, x_now, kD, alpha_c, A_solute, L_Jkg=L_FIXED):
    """Exact self-consistent recalescence ceiling for a linear-slope alloy (e.g., Wilson 2025b Fe-C, Sinmyo 2019)."""
    def x_to_c(x):
        return (x * A_solute) / ((1.0 - x) * A_FE + x * A_solute)
    def c_to_x(c):
        nX, nFe = c / A_solute, (1.0 - c) / A_FE
        return nX / (nX + nFe)
    x_s = x_now / kD if kD < 1e9 else 0.0
    c_now, c_s = x_to_c(x_now), x_to_c(x_s)
    c_pre = (M_OC_NOW * c_now + M_IC_NOW * c_s) / M_CORE_TOT
    x_pre = c_to_x(c_pre)

    # Full r_rec = 1221 km and half r_rec = 610.5 km
    out = {}
    for tag, r_rec_m, f_r, dP_dyn in [('1221', R_IC_NOW, f1221_08, dP_dyn_full), ('610.5', 610.5e3, f610_08, dP_dyn_half)]:
        _, Mic, Moc = core_mass_at(rho0_oc_conserved(r_rec_m), r_rec_m)
        c_post = (M_CORE_TOT * c_pre - Mic * c_s) / Moc
        x_post = c_to_x(c_post)
        # EL and Eg integrated up to r_rec_m
        ri_arr = np.linspace(0.0, r_rec_m, 101)
        dEL = np.zeros_like(ri_arr)
        dEg = np.zeros_like(ri_arr)
        for j, rv in enumerate(ri_arr):
            _, Mj, Moj = core_mass_at(rho0_oc_conserved(rv), rv)
            rhoj, _, psij, _ = cm08_dyn._hydro_profiles(rv)
            rik = rv / 1.0e3
            rho_b = RHO_IC_BASE[0] + RHO_IC_BASE[2] * rik**2
            dEL[j] = 4.0 * PI * rv**2 * rho_b * L_Jkg
            mask = cm08_dyn.r >= rv
            psi_b = np.interp(rv, cm08_dyn.r, psij)
            I_oc = np.trapezoid(4.0 * PI * cm08_dyn.r[mask]**2 * rhoj[mask] * psij[mask], cm08_dyn.r[mask]) - Moj * psi_b
            cj = (M_CORE_TOT * c_pre - Mj * c_s) / Moj
            Cc = 4.0 * PI * rv**2 * rho_b * (cj - c_s) / Moj
            dEg[j] = alpha_c * Cc * I_oc
        EL_v = np.trapezoid(dEL, ri_arr)
        Eg_v = np.trapezoid(dEg, ri_arr)
        dT_Lg = (EL_v + Eg_v) / cm08_dyn.C_cen
        # Melting temperature at r_rec (post-recalescence) vs r=0 (pre-nucleation):
        # At r=1221, Tm_post = Tm_icb. At r=610.5, P is higher by (P_icb(610.5) - P_now_1221) and x_post is lower than x_now.
        P_r_GPa = np.interp(r_rec_m, cm08_dyn.ri_tab, cm08_dyn.P_icb_tab) / 1.0e9
        Tm_post_r = Tm_icb + dTm_dP * (P_r_GPa - P_now_1221) + dTm_dx * (x_post - x_now)
        Tm_pre_0 = Tm_icb + dTm_dP * (P_liq_0 - P_now_1221) + dTm_dx * (x_pre - x_now)
        dT_ad = (Tm_pre_0 - Tm_post_r / f_r) + dT_Lg
        dT_iso = (Tm_pre_0 - Tm_post_r) + dT_Lg
        out[tag] = (dT_ad, dT_iso, dT_Lg, (Tm_pre_0 - Tm_post_r / f_r))
    return out

sinmyo = eval_linear_alloy_ceiling('Sinmyo (2019) + 13% O', 5450.0, 323.0 / 30.0, -4500.0, 0.13, 65.0, ALPHA_C_O, A_O, L_FIXED)
feC10_L75 = eval_linear_alloy_ceiling('Fe0.90C0.10 (Wilson 2025b, L=0.75)', 5000.0, 338.0 / 30.0, -13000.0, 0.10, 4.0, ALPHA_C_C, A_C, L_FIXED)
feC10_LTm = eval_linear_alloy_ceiling('Fe0.90C0.10 (Wilson 2025b, L=Tm*dS)', 5000.0, 338.0 / 30.0, -13000.0, 0.10, 4.0, ALPHA_C_C, A_C, 5000.0 * 1.15 * KB * NA * 1000.0 / A_FE)
feC15_L75 = eval_linear_alloy_ceiling('Fe0.85C0.15 (extrap, L=0.75)', 4350.0, 338.0 / 30.0, -13000.0, 0.15, 4.0, ALPHA_C_C, A_C, L_FIXED)
feC15_LTm = eval_linear_alloy_ceiling('Fe0.85C0.15 (extrap, L=Tm*dS)', 4350.0, 338.0 / 30.0, -13000.0, 0.15, 4.0, ALPHA_C_C, A_C, 4350.0 * 1.15 * KB * NA * 1000.0 / A_FE)
feH_mita = eval_linear_alloy_ceiling('Fe-FeH eutectic (Mita 2024)', 4700.0, 8.8, -1440.0 * (1.008 / 55.845 * 100.0), 0.10, 1.0, 0.0, 1.008, L_FIXED)

print(f"  {'Alloy / Melting Curve':38s} | {'Ad(1221)':>8s} | {'Iso(1221)':>9s} | {'Ad(610.5)':>9s} | {'Iso(610.5)':>10s} | {'dT_L+g(1221)':>12s}")
for nm, res in [
    ('Sinmyo (2019) + 13 mol% O (L=0.75)', sinmyo),
    ('Fe0.90C0.10 (Wilson 2025b, L=0.75)', feC10_L75),
    ('Fe0.90C0.10 (Wilson 2025b, L=Tm*dS)', feC10_LTm),
    ('Fe0.85C0.15 (extrap, L=0.75)', feC15_L75),
    ('Fe0.85C0.15 (extrap, L=Tm*dS)', feC15_LTm),
    ('Fe-FeH eutectic (Mita 2024, D_H=1)', feH_mita),
]:
    print(f"  {nm:38s} | {res['1221'][0]:8.1f} | {res['1221'][1]:9.1f} | {res['610.5'][0]:9.1f} | {res['610.5'][1]:10.1f} | {res['1221'][2]:+12.1f}")

assert feC10_LTm['1221'][0] < 325.0, "Fe0.90C0.10 adiabatic ceiling should be well below 414 K"
assert feC10_LTm['610.5'][0] < 80.0 and feC10_LTm['610.5'][1] < 130.0

# ==============================================================================
# SECTION 3: PILLAR 2 — EXACT FUBINI-CNT 2D SPHERICAL+TEMPORAL NUCLEATION AUDIT
# ==============================================================================
print("\n================================================================================")
print("SECTION 3: PILLAR 2 — EXACT FUBINI-CNT AUDIT OF WILSON (2025b) & ZHAI (2026)")
print("================================================================================")

# Verbatim Table 1 of Wilson et al. (2025b, Nat. Commun. 16:7685, p. 3):
WILSON25_T1 = [
    ('Fe0.95C0.05', 6.48e-23, 1.35e10, 2.0e9, 1.0e-6, 5.0e-7, 1.005, 0.010, 5866.0, 580.0, 97.0, 71.0),
    ('Fe0.90C0.10', 1.51e-22, 1.55e10, 2.5e9, 1.0e-6, 5.0e-7, 1.005, 0.004, 5338.0, 481.0, 95.0, 67.0),
]
I_WILSON_BOX = 3.1e34  # s m^3 (Wilson et al. 2025b Fig. 3 dashed line: half IC radius for 1 Gyr)


def tau_w_cnt(dT, tau0, hf, hc, gamma, Tm):
    """Wilson et al. (2025b) Eqs. (10), (11), (16)."""
    T = Tm - dT
    gsl = hf * (dT / Tm) * (1.0 - hc * dT)
    dG = (16.0 * PI / 3.0) * gamma**3 / (gsl**2)
    expo = dG / (KB * T)
    return np.inf if expo > 700.0 else tau0 * np.exp(expo)


def expected_nuclei_fubini(dT_peak, R_cool_K_Gyr, Delta_beta, tau0, hf, hc, gamma, Tm, r_cap=R_IC_NOW):
    """Exact 1D Fubini reduction of N_nuc = int_0^{t_p} dt int_0^{min(r_sc(t), r_cap)} 4*pi*r^2 / tau_w(dT_loc) dr."""
    R_cool = R_cool_K_Gyr / SEC_PER_GYR
    pref = 4.0 * PI / (3.0 * R_cool * (Delta_beta**1.5))
    cap = Delta_beta * (r_cap**2)
    def integ(x):
        if x <= 1.0:
            return 0.0
        tw = tau_w_cnt(x, tau0, hf, hc, gamma, Tm)
        return 0.0 if not np.isfinite(tw) else (min(dT_peak - x, cap)**1.5) / tw
    pts = sorted(set([max(1.0, dT_peak - s) for s in [200, 100, 50, 20, 10, 5, 2, 1, 0.2] if 1.0 < dT_peak - s < dT_peak]))
    val, _ = quad(integ, 1.0, dT_peak, points=pts, epsabs=0.0, epsrel=1e-11, limit=200)
    return pref * val


# Check exact reproduction of Wilson et al. (2025b) Table 1 boxcar thresholds
for name, tau0, hf, dhf, hc, dhc, gam, dgam, Tm, pub, pub_p, pub_m in WILSON25_T1:
    dT_box = brentq(lambda x: np.log10(tau_w_cnt(x, tau0, hf, hc, gam, Tm)) - np.log10(I_WILSON_BOX), 100.0, 1500.0)
    dT_hf_lo = brentq(lambda x: np.log10(tau_w_cnt(x, tau0, hf + dhf, hc, gam, Tm)) - np.log10(I_WILSON_BOX), 100.0, 1500.0)
    dT_hf_hi = brentq(lambda x: np.log10(tau_w_cnt(x, tau0, hf - dhf, hc, gam, Tm)) - np.log10(I_WILSON_BOX), 100.0, 1500.0)
    assert abs(dT_box - pub) < 1.5, f"Boxcar CNT mismatch for {name}: {dT_box} vs {pub}"
    print(f"Boxcar CNT reproduction ({name}): {dT_box:.1f} (+{dT_hf_hi-dT_box:.1f}/-{dT_box-dT_hf_lo:.1f}) K [lo={dT_hf_lo:.1f} K] | Published: {pub:.0f} (+{pub_p:.0f}/-{pub_m:.0f}) K")

# Compute exact Delta_beta for Fe0.90C0.10 (Wilson 2025b Fig. 1: Tm(360)=5338, Tm(330)=5000 -> dTm/dP=11.267 K/GPa)
# Adiabatic gradient at r <= 1221 km for Tm(1221)=5000 K using Davies f_ad(1221)=0.96574 -> Ta(0)-Ta(1221)=177.4 K over dP=33.92 GPa
_, tau0_10, hf_10, dhf_10, hc_10, dhc_10, gam_10, dgam_10, Tm_10, _, _, _ = WILSON25_T1[1]
dP_liq_ic = (cm08_dyn.P_liq[0] - np.interp(R_IC_NOW, cm08_dyn.r, cm08_dyn.P_liq)) / 1.0e9
dTm_ic_feC = (338.0 / 30.0) * dP_liq_ic
dTa_ic_feC = 5000.0 * (1.0 / f1221_08 - 1.0)
beta_ad_feC = (dTm_ic_feC - dTa_ic_feC) / (R_IC_NOW**2)
beta_iso_feC = dTm_ic_feC / (R_IC_NOW**2)

# Verify Fubini 1D reduction against independent 2D Gauss-Legendre quadrature at dT = 500 K
N_fub_chk = expected_nuclei_fubini(500.0, 100.0, beta_ad_feC, tau0_10, hf_10, hc_10, gam_10, Tm_10)
ug, uw = np.polynomial.legendre.leggauss(64)
rg, rw = np.polynomial.legendre.leggauss(64)
u_vals = 0.5 * (500.0 - 400.0) * ug + 0.5 * (500.0 + 400.0)
u_wts = 0.5 * (500.0 - 400.0) * uw
R_cool_chk = 100.0 / SEC_PER_GYR
N_2d_chk = 0.0
for u, wu in zip(u_vals, u_wts):
    rhi = min(R_IC_NOW, np.sqrt(max(u - 400.0, 0.0) / beta_ad_feC))
    rv = 0.5 * rhi * (rg + 1.0)
    rwv = 0.5 * rhi * rw
    for r_v, wr in zip(rv, rwv):
        tw = tau_w_cnt(u - beta_ad_feC * r_v**2, tau0_10, hf_10, hc_10, gam_10, Tm_10)
        N_2d_chk += wu * wr * 4.0 * PI * r_v**2 / (R_cool_chk * tw)
fub_rel_err = abs(N_fub_chk - N_2d_chk) / N_fub_chk
assert fub_rel_err < 1.0e-12, f"Fubini 1D vs 2D Gauss error too large: {fub_rel_err}"
print(f"Fubini 1D vs 2D Gauss-Legendre check (dT=500 K): rel_err = {fub_rel_err:.2e} (< 1e-12 verified)")

print(f"\nTable 3A — Exact 2D spherical+temporal CNT nucleation thresholds for Fe0.90C0.10 (Wilson 2025b Table 1):")
print(f"  {'Profile':10s} | {'R_cool(K/Gyr)':>13s} | {'N':>2s} | {'dT_nom(K)':>9s} | {'Shift_nom':>9s} | {'dT_1sig_lo(K)':>13s} | {'I_eff(s m^3)':>12s} | {'I_box/I_eff':>11s}")
cnt_results = {}
for plab, beta in [('Adiabatic', beta_ad_feC), ('Isothermal', beta_iso_feC)]:
    for R_cool_g in [50.0, 100.0, 200.0]:
        for N_tgt in [1, 2]:
            dT_n = brentq(lambda x: np.log(expected_nuclei_fubini(x, R_cool_g, beta, tau0_10, hf_10, hc_10, gam_10, Tm_10)) - np.log(N_tgt), 300.0, 700.0)
            dT_l = brentq(lambda x: np.log(expected_nuclei_fubini(x, R_cool_g, beta, tau0_10, hf_10 + dhf_10, hc_10, gam_10, Tm_10)) - np.log(N_tgt), 250.0, 700.0)
            I_eff = N_tgt * tau_w_cnt(dT_n, tau0_10, hf_10, hc_10, gam_10, Tm_10)
            cnt_results[(plab, R_cool_g, N_tgt)] = (dT_n, dT_l, I_eff)
            print(f"  {plab:10s} | {R_cool_g:13.1f} | {N_tgt:2d} | {dT_n:9.1f} | {dT_n-481.9:+9.1f} | {dT_l:13.1f} | {I_eff:12.2e} | {I_WILSON_BOX/I_eff:11.1e}")

# Assert that even the 1-sigma lower bound exceeds Wilson et al.'s 420 K non-self-consistent cap!
assert cnt_results[('Adiabatic', 100.0, 2)][1] > 420.0
assert cnt_results[('Isothermal', 100.0, 2)][1] > 420.0

# Self-consistency summary against Fe0.90C0.10 recalescence ceiling & Zhai (2026) Fe80Ni20 (250 K):
dT_feC10_req_ad_lo = cnt_results[('Adiabatic', 100.0, 2)][1]
dT_feC10_req_iso_lo = cnt_results[('Isothermal', 100.0, 2)][1]
print(f"\nSelf-consistency audit:")
print(f"  Fe0.90C0.10 adiabatic recalescence ceiling (1221 km, L=0.75..Tm*dS): {feC10_L75['1221'][0]:.1f}..{feC10_LTm['1221'][0]:.1f} K vs 1-sig 2D CNT req {dT_feC10_req_ad_lo:.1f} K (deficit >= {dT_feC10_req_ad_lo - feC10_LTm['1221'][0]:.1f} K)")
print(f"  Fe0.90C0.10 half-radius (610.5 km) ceiling: {feC10_L75['610.5'][0]:.1f}..{feC10_LTm['610.5'][0]:.1f} K (ad) / {feC10_L75['610.5'][1]:.1f}..{feC10_LTm['610.5'][1]:.1f} K (iso)")
tau_frac_iso_feC = max(0.0, 1.0 - dT_feC10_req_iso_lo / feC10_LTm['1221'][1])
print(f"  Fe0.90C0.10 extreme isothermal ceiling (1221 km, L=Tm*dS): {feC10_LTm['1221'][1]:.1f} K -> reaching {dT_feC10_req_iso_lo:.1f} K forces tau_IC/tau_IC(0) <= {tau_frac_iso_feC:.3f} (<= {tau_frac_iso_feC*700:.0f} Ma)")
print(f"  Zhai et al. (2026) Fe80Ni20 bcc + fluctuations (~250 K): exceeds dynP adiabatic Alfe ceilings ({rec_results[('Tm_dS','drho=0.6')]['dynP']:.1f}..{rec_results[('Tm_dS','drho=1.0')]['dynP']:.1f} K) by {250-rec_results[('Tm_dS','drho=1.0')]['dynP']:.1f}..{250-rec_results[('Tm_dS','drho=0.6')]['dynP']:.1f} K")

# ==============================================================================
# SECTION 4: PILLAR 3 — MANTLE-INDEPENDENT GRONWALL & WIEDEMANN-FRANZ BOUNDS
# ==============================================================================
print("\n================================================================================")
print("SECTION 4: PILLAR 3 — MANTLE-INDEPENDENT GRONWALL & BERNOULLI BOUNDS + k_crit")
print("================================================================================")

# Structural constants for drho=0.8 all-liquid core:
S0 = cm08_dyn.S0
C_cmb = cm08_dyn.C_cmb
R0 = cm08_dyn.R0
I_rhopsi = cm08_dyn.I_rhopsi_abs
To_now_08 = rec_results[('Tm_dS', 'drho=0.8')]['Tcmb_now']
To_nuc_08 = cm08_dyn.Tm_at_P(cm08_dyn.P_liq[0], cm08_dyn.cO_pre, cm08_dyn.cSi_pre) * cm08_dyn.f_cmb
print(f"All-liquid structural constants (drho=0.8):")
print(f"  S0 = {S0:.4e} J/K | C_cmb = {C_cmb:.4e} J/K | R0 = {R0:.5f} | int|psi|rho dV = {I_rhopsi:.4e} J")
print(f"  Ek/k_CMB = {cm08_dyn.Ek_unif_per_k/1e6:.4f} (uniform k) / {cm08_dyn.Ek_rad_per_k/1e6:.4f} (Davies radial k) MW/K per (W/m/K)")
print(f"  To_now = {To_now_08:.1f} K | To_nuc(dT=0, dynP) = {To_nuc_08:.1f} K")

# Dimensionless exsolution leverage Lambda_ppt = P_ppt / S0
print("\nDimensionless exsolution leverage Lambda_ppt = P_ppt / S0 (Si: alpha_ppt=0.87, Wilson 2022):")
for C_ppt in [3.0e-6, 1.0e-5, 2.0e-5]:
    P_ppt = ALPHA_C_SI * C_ppt * I_rhopsi
    print(f"  C_Si = {C_ppt:.1e} K^-1 -> P_ppt = {P_ppt:.4e} J/K -> Lambda_ppt = {P_ppt/S0:.3f}")


def gronwall_const_k(To_pre, tau_ic_Gyr, t_pm_Gyr, k_cmb, Ej_MWK=0.0, Qr0_TW=0.0,
                     C_ppt=0.0, alpha_ppt=ALPHA_C_SI, radial_k=True, Ea_MWK=0.0):
    """Exact analytical Gronwall lower bound on T_CMB(t_pm) for constant k (with monotonic-cooling clamp for high Qr0)."""
    dt_s = (t_pm_Gyr - tau_ic_Gyr) * SEC_PER_GYR
    tau_s = tau_ic_Gyr * SEC_PER_GYR
    t_s = t_pm_Gyr * SEC_PER_GYR
    Ek = k_cmb * (cm08_dyn.Ek_rad_per_k if radial_k else cm08_dyn.Ek_unif_per_k)
    P_ppt = alpha_ppt * C_ppt * I_rhopsi
    S_eff = S0 + P_ppt
    gam = (Ek + (Ea_MWK + Ej_MWK) * 1.0e6) / S_eff
    beta_r = R0 * (Qr0_TW * 1.0e12) / S_eff
    if abs(LAM_K40 - gam) < 1.0e-22:
        return To_pre * np.exp(gam * dt_s) - beta_r * dt_s * np.exp(gam * t_s)
    return To_pre * np.exp(gam * dt_s) - (beta_r / (LAM_K40 - gam)) * (
        np.exp(LAM_K40 * t_s) - np.exp(gam * dt_s + LAM_K40 * tau_s)
    )


def bernoulli_wf_k(To_pre, To_ref, tau_ic_Gyr, t_pm_Gyr, k0_cmb, Ej_MWK=0.0, Qr0_TW=0.0,
                   C_ppt=0.0, alpha_ppt=ALPHA_C_SI, radial_k=True, Ea_MWK=0.0):
    """Exact Wiedemann-Franz k(T) = k0*(T/To_ref) lower bound (closed-form Bernoulli for Qr0=0; RK45 for Qr0>0)."""
    tau_s = tau_ic_Gyr * SEC_PER_GYR
    t_s = t_pm_Gyr * SEC_PER_GYR
    dt_s = t_s - tau_s
    Ek0 = k0_cmb * (cm08_dyn.Ek_rad_per_k if radial_k else cm08_dyn.Ek_unif_per_k)
    P_ppt = alpha_ppt * C_ppt * I_rhopsi
    S_eff = S0 + P_ppt
    a = (Ea_MWK + Ej_MWK) * 1.0e6 / S_eff
    b = Ek0 / (S_eff * To_ref)
    if Qr0_TW == 0.0:
        if a > 0.0:
            denom = 1.0 - (b / a) * To_pre * (np.exp(a * dt_s) - 1.0)
            return (To_pre * np.exp(a * dt_s) / denom) if denom > 0.0 else np.inf
        else:
            denom = 1.0 - b * To_pre * dt_s
            return (To_pre / denom) if denom > 0.0 else np.inf
    else:
        beta_r = R0 * (Qr0_TW * 1.0e12) / S_eff
        sol = solve_ivp(lambda s, y: [a * y[0] + b * y[0]**2 - beta_r * np.exp(LAM_K40 * s)],
                        [tau_s, t_s], [To_pre], rtol=1e-12, atol=1e-12)
        return sol.y[0, -1]


# Verify both closed-form Gronwall & Bernoulli against RK45 to < 1e-12
T_g_test = gronwall_const_k(To_nuc_08, 0.6, 3.5, 70.0, Ej_MWK=200.0, Qr0_TW=1.3, C_ppt=1.0e-5)
Ek_t = 70.0 * cm08_dyn.Ek_rad_per_k
S_eff_t = S0 + ALPHA_C_SI * 1.0e-5 * I_rhopsi
sol_g = solve_ivp(
    lambda s, y: [((Ek_t + 200e6) * y[0] - R0 * 1.3e12 * np.exp(LAM_K40 * s)) / S_eff_t],
    [0.6 * SEC_PER_GYR, 3.5 * SEC_PER_GYR], [To_nuc_08], rtol=1e-13, atol=1e-13
)
err_gron = abs(T_g_test - sol_g.y[0, -1]) / T_g_test
assert err_gron < 1.0e-12, f"Gronwall vs RK45 error: {err_gron}"

T_wf_test = bernoulli_wf_k(To_nuc_08, To_now_08, 0.6, 3.5, 70.0, Ej_MWK=200.0, Qr0_TW=0.0)
sol_b = solve_ivp(
    lambda s, y: [(200e6 * y[0] + Ek_t * y[0]**2 / To_now_08) / S0],
    [0.6 * SEC_PER_GYR, 3.5 * SEC_PER_GYR], [To_nuc_08], rtol=1e-13, atol=1e-13
)
err_bern = abs(T_wf_test - sol_b.y[0, -1]) / T_wf_test
assert err_bern < 1.0e-12, f"Bernoulli WF vs RK45 error: {err_bern}"
print(f"\nAnalytical vs RK45 verification: Gronwall rel_err = {err_gron:.2e}, Bernoulli WF rel_err = {err_bern:.2e}")

print(f"\nTable 4A — Mantle-independent lower bounds on T_CMB(3.5 Ga) & T_CMB(4.2 Ga) [drho=0.8, tau_IC=0.6 Ga, radial k]:")
print(f"  {'Scenario':40s} | {'T_3.5(const k)':>14s} | {'T_3.5(WF k~T)':>13s} | {'T_4.2(const k)':>14s}")
gron_rows = [
    ("k=30,  pure secular, Ej>=0",           30.0,   0.0, 0.0, 0.0),
    ("k=50,  pure secular, Ej>=0",           50.0,   0.0, 0.0, 0.0),
    ("k=50,  pure secular, Ej>=200 MW/K",    50.0, 200.0, 0.0, 0.0),
    ("k=70,  pure secular, Ej>=0",           70.0,   0.0, 0.0, 0.0),
    ("k=70,  pure secular, Ej>=100 MW/K",    70.0, 100.0, 0.0, 0.0),
    ("k=70,  pure secular, Ej>=200 MW/K",    70.0, 200.0, 0.0, 0.0),
    ("k=100, pure secular, Ej>=0",          100.0,   0.0, 0.0, 0.0),
    ("k=100, pure secular, Ej>=200 MW/K",   100.0, 200.0, 0.0, 0.0),
    ("k=70  + 40K(1.3 TW), Ej>=0",           70.0,   0.0, 1.3, 0.0),
    ("k=70  + 40K(1.3 TW), Ej>=200 MW/K",    70.0, 200.0, 1.3, 0.0),
    ("k=100 + 40K(1.3 TW), Ej>=0",          100.0,   0.0, 1.3, 0.0),
    ("k=100 + 40K(1.3 TW), Ej>=200 MW/K",   100.0, 200.0, 1.3, 0.0),
    ("k=70  + SiO2(1e-5), Ej>=0",            70.0,   0.0, 0.0, 1.0e-5),
    ("k=70  + SiO2(1e-5), Ej>=200 MW/K",     70.0, 200.0, 0.0, 1.0e-5),
    ("k=100 + SiO2(1e-5), Ej>=0",           100.0,   0.0, 0.0, 1.0e-5),
    ("k=100 + SiO2(1e-5), Ej>=200 MW/K",    100.0, 200.0, 0.0, 1.0e-5),
    ("k=100 + SiO2(1e-5) + 40K(1.3), Ej>=200", 100.0, 200.0, 1.3, 1.0e-5),
    ("k=100 + SiO2(2e-5) + 40K(1.3), Ej>=200", 100.0, 200.0, 1.3, 2.0e-5),
]
gron_map = {}
for lab, kv, ejv, qrv, cpv in gron_rows:
    t35_c = gronwall_const_k(To_nuc_08, 0.6, 3.5, kv, ejv, qrv, cpv, radial_k=True)
    t35_w = bernoulli_wf_k(To_nuc_08, To_now_08, 0.6, 3.5, kv, ejv, qrv, cpv, radial_k=True)
    t42_c = gronwall_const_k(To_nuc_08, 0.6, 4.2, kv, ejv, qrv, cpv, radial_k=True)
    gron_map[lab] = (t35_c, t35_w, t42_c)
    print(f"  {lab:40s} | {t35_c:12.1f} K | {t35_w:11.1f} K | {t42_c:12.1f} K")

# Assert key mantle-independent impossibility results (T_CMB(3.5 Ga) > 4500 K):
assert gron_map["k=70,  pure secular, Ej>=0"][0] > 4800.0
assert gron_map["k=70  + 40K(1.3 TW), Ej>=0"][0] > 4550.0
assert gron_map["k=100, pure secular, Ej>=200 MW/K"][0] > 5500.0

# Exact Critical Conductivity k_crit where d(T_CMB^min)/d(delta_T) flips sign!
# From T_CMB^min = (To_nuc - f_cmb*dT) * exp(gam * (t_pm - tau_IC(0)*(1 - dT/dT_max))),
# note that d(ln T_CMB^min)/d(dT)|_{dT=0} = -f_cmb/To_nuc + gam * tau_IC(0)/dT_max
# Since tau_IC(0)/dT_max = C_cen / Q_cmb_bar = (f_cmb * C_cmb) / Q_cmb_bar:
#   Sign flip <=> gam * (f_cmb * C_cmb / Q_cmb_bar) = f_cmb / To_nuc
#             <=> E_tot_crit = (S_eff / C_cmb) * (Q_cmb_bar / To_nuc)  !!
Q_bar_post = 9.2e12  # NREE (2025) drho=0.8 present-day Q_CMB = 9.1-9.2 TW
E_tot_crit = (S0 / C_cmb) * (Q_bar_post / To_nuc_08)
k_crit_rad = E_tot_crit / cm08_dyn.Ek_rad_per_k
k_crit_unif = E_tot_crit / cm08_dyn.Ek_unif_per_k
# Verify exact numerical derivative sign flip at k_crit_rad!
dT_max_08 = rec_results[('Tm_dS', 'drho=0.8')]['dynP']
tau0_exact = (cm08_dyn.C_cen * dT_max_08 / Q_bar_post) / SEC_PER_GYR
eps = 1.0
def T35_of_dT(k_val, dT_val):
    To_pre = To_nuc_08 - cm08_dyn.f_cmb * dT_val
    tau_dT = tau0_exact * (1.0 - dT_val / dT_max_08)
    return gronwall_const_k(To_pre, tau_dT, 3.5, k_val, Ej_MWK=0.0, radial_k=True)
slope_below = (T35_of_dT(k_crit_rad - 10.0, eps) - T35_of_dT(k_crit_rad - 10.0, 0.0)) / eps
slope_at    = (T35_of_dT(k_crit_rad, eps) - T35_of_dT(k_crit_rad, 0.0)) / eps
slope_above = (T35_of_dT(k_crit_rad + 10.0, eps) - T35_of_dT(k_crit_rad + 10.0, 0.0)) / eps
assert slope_below < 0.0 and abs(slope_at) < 0.05 and slope_above > 0.0
print(f"\nCritical Conductivity Theorem (Q_cmb_post = 9.2 TW, drho=0.8, pure secular, Ej=0):")
print(f"  E_tot,crit = {E_tot_crit/1e6:.2f} MW/K -> k_crit = {k_crit_rad:.2f} W/m/K (radial k) / {k_crit_unif:.2f} W/m/K (uniform k)")
print(f"  dT_3.5^min/d(dT) check: at k_crit-10: {slope_below:+.3f}, at k_crit: {slope_at:+.4f}, at k_crit+10: {slope_above:+.3f}")

# ==============================================================================
# SECTION 5: PILLAR 4 — COUPLED DB14 + DAVIES (2015) EVOLUTION AUDIT
# ==============================================================================
print("\n================================================================================")
print("SECTION 5: PILLAR 4 — COUPLED DB14 + DAVIES (2015) THERMAL EVOLUTION AUDIT")
print("================================================================================")


def calibrate_vref_leeds(Tm_cal=2320.0, Qs_cal=38.0e12):
    Ta_u = Tm_cal * ETA_U
    du = 4.0 * PI * R_SURF**2 * K_UM * (Ta_u - T_SURF) / Qs_cal
    nu_u = (du / D_MAN)**3 * (D_MAN**3) * ALPHA_M * G_M * (Ta_u - T_SURF) / (KAPPA_M * RAC)
    return nu_u * 10.0 / np.exp(AV_M / (RG * Tm_cal))


VREF_LEEDS = calibrate_vref_leeds(2320.0, 38.0e12)


def run_coupled(cm, T_cmb_init, f_visco, delta_T=0.0, rec_mode='recalescence',
                Qr0_m_TW=13.0, Trad_m_Gyr=2.30, Qr0_c_TW=0.0, C_ppt=0.0,
                alpha_ppt=ALPHA_C_SI, dt_Myr=5.0, phi=0.0, k_cmb_override=None):
    Tm_man = cm.cfg['Tm_man_init']
    dt = dt_Myr * SEC_PER_MYR
    nsteps = int(round(T_AGE_EARTH / dt))
    T_c = T_cmb_init / cm.f_cmb
    ri = 0.0
    nucleated = False
    t_nuc = None
    r_rec_init = 0.0
    dT_cmb_jump = 0.0
    P0_trig = cm.P_now[0] if cm.static_P else cm.P_liq[0]
    T_c_trigger = cm.Tm_at_P(P0_trig, cm.cO_pre, cm.cSi_pre) - delta_T
    k_use = cm.k_cmb if k_cmb_override is None else k_cmb_override
    Ek = k_use * (cm.Ek_rad_per_k if cm.k_radial else cm.Ek_unif_per_k)
    P_ppt = alpha_ppt * C_ppt * cm.I_rhopsi_abs
    Trad_sec = Trad_m_Gyr * SEC_PER_GYR
    inv_MmCpm = 1.0 / (M_MAN * CP_M)
    f_cmb = cm.f_cmb
    min_Ej_35 = 1.0e99
    T_cmb_35 = np.nan

    for step in range(nsteps):
        t = step * dt
        age_sec = T_AGE_EARTH - t
        T_cmb = T_c * f_cmb
        if abs(t - 1.0 * SEC_PER_GYR) <= 0.5 * dt:
            T_cmb_35 = T_cmb

        Ta_u = Tm_man * ETA_U
        Ta_l = Tm_man * ETA_L
        nu_u = VREF_LEEDS * np.exp(AV_M / (RG * Tm_man)) * 0.1
        nu_l = nu_u * f_visco
        dT_u = max(Ta_u - T_SURF, 1.0)
        dT_l = T_cmb - Ta_l
        Q_surf = C_U_MAN * (dT_u**(4.0 / 3.0)) * (nu_u**(-1.0 / 3.0))
        Q_cmb = (1.0 if dT_l >= 0.0 else -1.0) * C_L_MAN * (max(abs(dT_l), 1.0)**(4.0 / 3.0)) * (nu_l**(-1.0 / 3.0))

        Qr_m = (Qr0_m_TW * 1.0e12) * np.exp(age_sec / Trad_sec)
        Qr_c = (Qr0_c_TW * 1.0e12) * np.exp(LAM_K40 * age_sec)
        Er_c = cm.R0 * Qr_c / T_cmb

        Qs_t = -cm.C_cmb
        Es_t = -cm.S0 / T_cmb
        Qppt_t = -P_ppt
        Eppt_t = -P_ppt / T_cmb
        if nucleated and ri > 0.0 and ri < 2190.0e3:
            Cr = np.interp(ri, cm.ri_tab, cm.Cr_tab)
            QL_t = np.interp(ri, cm.ri_tab, cm.dEL_dri_tab) * Cr
            Qg_t = np.interp(ri, cm.ri_tab, cm.dEg_dri_tab) * Cr
            T_icb = T_c * np.interp(ri, cm.ri_tab, cm.f_icb_tab)
            EL_t = QL_t * (1.0 / T_cmb - 1.0 / T_icb)
            Eg_t = Qg_t / T_cmb
        else:
            Cr = QL_t = Qg_t = EL_t = Eg_t = 0.0

        dTcmb_dt = (Q_cmb - Qr_c) / (Qs_t + QL_t + Qg_t + Qppt_t)
        Ej = (Es_t + EL_t + Eg_t + Eppt_t) * dTcmb_dt + Er_c - Ek
        if t >= 1.0 * SEC_PER_GYR and Ej < min_Ej_35:
            min_Ej_35 = Ej

        Tm_man += (Qr_m + Q_cmb - Q_surf) * inv_MmCpm * dt
        T_c += (dTcmb_dt / f_cmb) * dt
        if nucleated:
            ri = max(ri, min(2199.0e3, ri + Cr * dTcmb_dt * dt))
        elif T_c <= T_c_trigger:
            nucleated = True
            t_nuc = t
            T_cmb_before = T_c * f_cmb
            r_rec_init, T_c_after = cm.solve_recalescence(T_c, mode=rec_mode, phi=phi)
            ri = r_rec_init
            T_c = T_c_after
            dT_cmb_jump = (T_c_after * f_cmb) - T_cmb_before

    return dict(
        ri_km=ri / 1.0e3,
        tau_ic_Ma=(T_AGE_EARTH - t_nuc) / SEC_PER_MYR if t_nuc is not None else 0.0,
        r_rec_km=r_rec_init / 1.0e3,
        Tm_now=Tm_man,
        Q_surf_TW=Q_surf / 1.0e12,
        Q_cmb_TW=Q_cmb / 1.0e12,
        T_cmb_now=T_c * f_cmb,
        T_cmb_35=T_cmb_35,
        min_Ej_35_MWK=min_Ej_35 / 1.0e6,
        dT_cmb_jump=dT_cmb_jump,
    )


def find_marginal_nree(cm, delta_T, rec_mode, Ej_min=0.0, Qr0_c_TW=0.0, C_ppt=0.0,
                       fv_lo=1.0, fv_hi=20.0, T_init_cap=7000.0, phi=0.0, k_cmb_override=None):
    """Exact monotonicity-based 1D root-finder along the ri=1221 km manifold (zero grid-skipping).
    1) Locate exact fv_min in [fv_lo, fv_hi] where T_CMB(4.5 Ga) <= T_init_cap gives ri = 1221 km.
    2) Because min_Ej_35(fv) decreases monotonically with fv along ri = 1221 km, locate the exact
       upper dynamo limit fv_ej in [fv_min, fv_hi] where min_Ej_35 >= Ej_min (returning None if
       even fv_min fails min_Ej_35 >= Ej_min).
    3) Because Q_surf_TW(fv) decreases monotonically with fv, the feasible mantle-constraint window
       is a single subinterval of [fv_min, fv_ej]; locate its upper endpoint (coldest T_CMB_35).
    """
    kw = dict(delta_T=delta_T, rec_mode=rec_mode, Qr0_c_TW=Qr0_c_TW, C_ppt=C_ppt,
              phi=phi, k_cmb_override=k_cmb_override)

    def eval_on_manifold(fv):
        r_lo = run_coupled(cm, 3500.0, fv, **kw)['ri_km'] - 1221.0
        r_hi = run_coupled(cm, T_init_cap, fv, **kw)['ri_km'] - 1221.0
        if not (r_lo >= 0.0 and r_hi <= 0.0):
            return None
        T0 = brentq(lambda T: run_coupled(cm, T, fv, **kw)['ri_km'] - 1221.0, 3500.0, T_init_cap, xtol=0.5)
        res = run_coupled(cm, T0, fv, **kw)
        res['fv'] = fv
        res['T_init'] = T0
        return res

    def mantle_ok(r):
        return r is not None and 2270.0 <= r['Tm_now'] <= 2370.0 and 36.0 <= r['Q_surf_TW'] <= 40.0

    # Step 1: exact fv_min where T0 hits T_init_cap
    f7_lo = run_coupled(cm, T_init_cap, fv_lo, **kw)['ri_km'] - 1221.0
    f7_hi = run_coupled(cm, T_init_cap, fv_hi, **kw)['ri_km'] - 1221.0
    if f7_lo <= 0.0:
        fv_min = fv_lo
    elif f7_hi > 0.0:
        return None
    else:
        fv_min = brentq(lambda fv: run_coupled(cm, T_init_cap, fv, **kw)['ri_km'] - 1221.0, fv_lo, fv_hi, xtol=1e-3) + 1e-3

    r_min = eval_on_manifold(fv_min)
    if r_min is None or r_min['min_Ej_35_MWK'] < Ej_min:
        return None  # Dynamo fails even at hottest allowed T0 = 7000 K

    # Step 2: find exact upper dynamo boundary fv_ej in [fv_min, fv_hi] where min_Ej_35 >= Ej_min
    a_ej, r_ej = fv_min, r_min
    b_ej = min(fv_hi, max(fv_min * 1.25, fv_min + 0.5))
    while b_ej < fv_hi:
        rb = eval_on_manifold(b_ej)
        if rb is not None and rb['min_Ej_35_MWK'] >= Ej_min:
            a_ej, r_ej = b_ej, rb
            b_ej = min(fv_hi, b_ej * 1.45)
        else:
            break
    else:
        rb = eval_on_manifold(fv_hi)
        if rb is not None and rb['min_Ej_35_MWK'] >= Ej_min:
            a_ej, r_ej = fv_hi, rb
            b_ej = fv_hi
    if b_ej > a_ej:
        for _ in range(9):
            m = 0.5 * (a_ej + b_ej)
            rm = eval_on_manifold(m)
            if rm is not None and rm['min_Ej_35_MWK'] >= Ej_min:
                a_ej, r_ej = m, rm
            else:
                b_ej = m

    # Step 3: check mantle constraints at upper (coldest) dynamo limit a_ej
    if mantle_ok(r_ej):
        return r_ej
    # If Q_surf < 36 or Tm < 2270 at a_ej (mantle too cold at high fv), bisect downward on [fv_min, a_ej]
    if r_ej['Q_surf_TW'] < 36.0 or r_ej['Tm_now'] < 2270.0:
        lo, hi = fv_min, a_ej
        best = r_min if mantle_ok(r_min) else None
        for _ in range(9):
            m = 0.5 * (lo + hi)
            rm = eval_on_manifold(m)
            if rm is None:
                hi = m
            elif rm['Q_surf_TW'] < 36.0 or rm['Tm_now'] < 2270.0:
                hi = m
            elif rm['Q_surf_TW'] > 40.0 or rm['Tm_now'] > 2370.0:
                lo = m
            else:
                best = rm
                lo = m  # push fv as high (coldest T3.5) as mantle constraint allows
        return best
    return None  # even at highest allowed fv (a_ej), mantle is still hotter than 2370 K / 40 TW


# 5A: NREE (2025) Fig. 3 calibration check across drho = 0.6, 0.8, 1.0 at delta_T=0, k=70
print("Table 5A — Coupled DB14+D15 baseline reproduction of NREE (2025) Fig. 3 (delta_T=0, k=70, dynP, L=Tm*dS):")
print(f"  {'Comp':8s} | {'fv':>5s} | {'T0(K)':>5s} | {'T3.5(K)':>7s} | {'tau(Ma)':>7s} | {'Qcmb(TW)':>8s} | {'Tcmb0(K)':>8s} | {'Tm0(K)':>6s} | {'Qs0(TW)':>7s}")
cm_cache = {'drho=0.8': cm08_dyn}
for ck in ['drho=0.6', 'drho=0.8', 'drho=1.0']:
    if ck not in cm_cache:
        cm_cache[ck] = CoreModel(ck, k_cmb=70.0, L_mode='Tm_dS', static_P=False)
    s = find_marginal_nree(cm_cache[ck], 0.0, 'recalescence', k_cmb_override=70.0)
    assert s is not None, f"Baseline failed for {ck}"
    print(f"  {ck:8s} | {s['fv']:5.2f} | {s['T_init']:5.0f} | {s['T_cmb_35']:7.0f} | {s['tau_ic_Ma']:7.0f} | {s['Q_cmb_TW']:8.2f} | {s['T_cmb_now']:8.0f} | {s['Tm_now']:6.0f} | {s['Q_surf_TW']:7.1f}")

# 5B: Apples-to-apples NREE Fig. 6 comparison: No-Recalescence (statP) vs Conserving (statP & dynP)
print("\nTable 5B — Apples-to-apples NREE Fig. 6 sweep (drho=0.8, k=70, L=Tm*dS): No-Rec vs Conserving Recalescence:")
print(f"  {'Model':22s} | {'dT(K)':>5s} | {'fv':>5s} | {'T0(K)':>5s} | {'T3.5(K)':>7s} | {'r_rec(km)':>9s} | {'tau(Ma)':>7s} | {'Qcmb':>5s} | {'dTjmp':>6s}")
coupled_table = {}
for label, cm_u, mode, dTs in [
    ("NREE no-rec (statP)", cm08_stat, 'no_recalescence', [0, 20, 40, 50, 60]),
    ("Conserving (statP)",  cm08_stat, 'recalescence',    [0, 20, 40, 60, 80, 100, 120, 140]),
    ("Conserving (dynP)",   cm08_dyn,  'recalescence',    [0, 20, 40, 60, 80, 100, 120]),
]:
    for dT in dTs:
        s = find_marginal_nree(cm_u, float(dT), mode, k_cmb_override=70.0)
        coupled_table[(label, dT)] = s
        if s is None:
            print(f"  {label:22s} | {dT:5d} | --- INFEASIBLE (T_init > 7000 K cap or Ej < 0) ---")
        else:
            print(f"  {label:22s} | {dT:5d} | {s['fv']:5.2f} | {s['T_init']:5.0f} | {s['T_cmb_35']:7.0f} | "
                  f"{s['r_rec_km']:9.1f} | {s['tau_ic_Ma']:7.0f} | {s['Q_cmb_TW']:5.2f} | {s['dT_cmb_jump']:+6.1f}")

# Assert refutation of NREE's dT > 40 K => tau_IC < 300 Ma claim AND dual-ceiling discovery!
assert coupled_table[("NREE no-rec (statP)", 60)] is None
assert coupled_table[("Conserving (statP)", 60)]['tau_ic_Ma'] > 600.0
assert coupled_table[("Conserving (dynP)", 60)]['tau_ic_Ma'] > 500.0
assert 700.0 <= coupled_table[("Conserving (dynP)", 60)]['r_rec_km'] <= 800.0
assert coupled_table[("Conserving (dynP)", 100)]['tau_ic_Ma'] > 350.0
assert coupled_table[("Conserving (dynP)", 120)] is None  # dual ceiling at k=70, T0<=7000 K!

# Find exact coupled dynamo-cap supercooling dT_max^dyn for drho=0.8 (statP and dynP)
def max_coupled_dT(cm_u, mode, lo=0.0, hi=180.0):
    for _ in range(8):
        mid = 0.5 * (lo + hi)
        if find_marginal_nree(cm_u, mid, mode, k_cmb_override=70.0) is not None:
            lo = mid
        else:
            hi = mid
    return lo

dT_norec_cap_statP = max_coupled_dT(cm08_stat, 'no_recalescence', 40.0, 60.0)
dT_dyn_cap_statP = max_coupled_dT(cm08_stat, 'recalescence', 120.0, 175.0)
dT_dyn_cap_dynP = max_coupled_dT(cm08_dyn, 'recalescence', 100.0, 125.0)
print(f"\nDual-Ceiling Summary (drho=0.8, k=70, T_CMB(4.5 Ga) <= 7000 K):")
print(f"  NREE no-recalescence (statP):    core ceiling = {rec_results[('Tm_dS','drho=0.8')]['nree']:.1f} K | coupled dynamo cap = {dT_norec_cap_statP:.1f} K")
print(f"  Conserving recalescence (statP): core ceiling = {rec_results[('Tm_dS','drho=0.8')]['statP']:.1f} K | coupled dynamo cap = {dT_dyn_cap_statP:.1f} K")
print(f"  Conserving recalescence (dynP):  core ceiling = {rec_results[('Tm_dS','drho=0.8')]['dynP']:.1f} K | coupled dynamo cap = {dT_dyn_cap_dynP:.1f} K")

# 5C: Coupled power-source feasibility matrix (k, Ej_min, 40K, SiO2) at dT=0 and dT=60 K
print("\nTable 5C — Coupled DB14+D15 power-source feasibility matrix (drho=0.8, dynP, L=Tm*dS, recalescence):")
print(f"  {'Scenario':38s} | {'dT=0 (T0 / T3.5 / tau / fv)':30s} | {'dT=60 K (T3.5 / tau / fv)':26s}")
scen_list = [
    ("Pure secular, k=30,  Ej>=0",          30.0,   0.0, 0.0, 0.0),
    ("Pure secular, k=50,  Ej>=0",          50.0,   0.0, 0.0, 0.0),
    ("Pure secular, k=70,  Ej>=0",          70.0,   0.0, 0.0, 0.0),
    ("Pure secular, k=70,  Ej>=100 MW/K",   70.0, 100.0, 0.0, 0.0),
    ("Pure secular, k=100, Ej>=0",         100.0,   0.0, 0.0, 0.0),
    ("k=70 + 40K(1.3 TW), Ej>=0",           70.0,   0.0, 1.3, 0.0),
    ("k=70 + 40K(1.3 TW), Ej>=100 MW/K",    70.0, 100.0, 1.3, 0.0),
    ("k=100 + 40K(1.3 TW), Ej>=0",         100.0,   0.0, 1.3, 0.0),
    ("k=70 + SiO2(1e-5), Ej>=0",            70.0,   0.0, 0.0, 1.0e-5),
    ("k=70 + SiO2(1e-5), Ej>=200 MW/K",     70.0, 200.0, 0.0, 1.0e-5),
    ("k=100 + SiO2(1e-5), Ej>=0",          100.0,   0.0, 0.0, 1.0e-5),
    ("k=100 + SiO2(1e-5) + 40K, Ej>=200",  100.0, 200.0, 1.3, 1.0e-5),
]
scen_res = {}
for lab, kv, ejm, qrc, cppt in scen_list:
    s0 = find_marginal_nree(cm08_dyn, 0.0, 'recalescence', Ej_min=ejm, Qr0_c_TW=qrc, C_ppt=cppt, k_cmb_override=kv)
    s60 = find_marginal_nree(cm08_dyn, 60.0, 'recalescence', Ej_min=ejm, Qr0_c_TW=qrc, C_ppt=cppt, k_cmb_override=kv)
    scen_res[lab] = (s0, s60)
    c0 = f"{s0['T_init']:.0f}K / {s0['T_cmb_35']:.0f}K / {s0['tau_ic_Ma']:.0f}Ma / {s0['fv']:.2f}" if s0 else "INFEASIBLE"
    c6 = f"{s60['T_cmb_35']:.0f}K / {s60['tau_ic_Ma']:.0f}Ma / {s60['fv']:.2f}" if s60 else "INFEASIBLE"
    print(f"  {lab:38s} | {c0:30s} | {c6:26s}")

# Assert key coupled power-source findings & critical-conductivity sign-flip in coupled evolution!
assert scen_res["Pure secular, k=50,  Ej>=0"][1]['T_cmb_35'] <= scen_res["Pure secular, k=50,  Ej>=0"][0]['T_cmb_35'] + 2.0
assert scen_res["Pure secular, k=70,  Ej>=0"][1]['T_cmb_35'] > scen_res["Pure secular, k=70,  Ej>=0"][0]['T_cmb_35'] + 100.0
assert scen_res["Pure secular, k=70,  Ej>=100 MW/K"][0] is None
assert scen_res["Pure secular, k=100, Ej>=0"][0] is None
assert scen_res["k=70 + 40K(1.3 TW), Ej>=100 MW/K"][0] is None
assert scen_res["k=70 + SiO2(1e-5), Ej>=200 MW/K"][1] is not None
assert scen_res["k=100 + SiO2(1e-5), Ej>=0"][1] is not None

# 5D: Audit of Driscoll & Davies (2023) Fig. 10 low-Tm hot-core solution (Tm_cen = 5545 K, k=70, Q_c,rad=0)
print("\nTable 5D — Audit of Driscoll & Davies (2023) Fig. 10 low-Tm hot-core scenario (Tm_cen=5545 K, k=70, Qr_c=0):")
cm08_dd23 = CoreModel('drho=0.8', k_cmb=70.0, L_mode='fixed', static_P=False, Tm_shift=-228.0)
for dT_val in [0.0, 20.0, 40.0, 60.0]:
    for ej_val in [0.0, 100.0]:
        s = find_marginal_nree(cm08_dd23, dT_val, 'recalescence', Ej_min=ej_val, k_cmb_override=70.0)
        st = f"T0={s['T_init']:.0f}K, T3.5={s['T_cmb_35']:.0f}K, tau={s['tau_ic_Ma']:.0f}Ma, fv={s['fv']:.2f}, Tcmb0={s['T_cmb_now']:.0f}K" if s else "INFEASIBLE (T0>7000K)"
        print(f"  DD23 low-Tm (5545K), dT={dT_val:4.1f} K, Ej>={ej_val:5.1f} MW/K: {st}")

elapsed = time.time() - t_global_start
print("\n================================================================================")
print(f"ALL ASSERTIONS PASSED CLEANLY. Total runtime: {elapsed:.2f} s")
print("================================================================================")
