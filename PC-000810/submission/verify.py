#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-000810 (PC-810):
"Age of Earth's inner core and power source of the early geodynamo"

Revision Round 2 — Addressing all Issue #11605 reviewer requests:
  1. Unified inner-core growth-law comparison (Round-2 Request #1):
     - Refactors run_coupled() to decouple post-ICN growth law (growth_law='eq' using Cr_tab
       & Tc_eq_rev with outer-core compositional liquidus depression dT_m/dc != 0, vs.
       growth_law='pre' using Cr_pre & Tc_pre_rev with dT_m/dc = 0 as in Davies 2015 Eq. 3 /
       Greenwood et al. 2021 Eq. 9 / Leeds default use_new_Cr=False) from recalescence physics.
     - Table 5A compares rec(eta=1), no-rec(comp-eq), no-rec(stall-clean), and no-rec(Fate B,
       eta=0) under ONE unified equilibrium growth law (Cr_tab & Tc_eq_rev), verifying exact
       agreement at dT = 0 K (verified to <= 1 Myr at dt = 1 Myr) and demonstrating that
       no-rec(comp-eq) stays strictly > 300 Ma at dT = 40-60 K for all three compositions
       (drho=0.8 at 60 K: 425-480 Ma; direct swap check: 435-490 Ma).
     - Table 5A-GL isolates the growth-law effect separately (Cr_tab/Tc_eq vs. Cr_pre/Tc_pre:
       60-250 Myr shift at dT = 0 K, and fair rec_pre vs. no-rec_pre comparison under Growth
       Law B), cleanly separating pure thermal recalescence, fast-phase solute export, and
       growth-law dT_m/dc sensitivity.
     - Table 5C likewise compares Davies (2015) statP and dynP rec(eta=1) vs. no-rec(comp-eq)
       vs. no-rec(Fate B, eta=0) under ONE unified growth law (Cr_tab & Tc_eq_rev), reporting
       the Growth Law B 0 K baseline shift separately.
  2. Preserves and updates all Round-1 reconciliations:
     - Parameter bridge between Davies (2015) and Wilson et al. (2025a) (Table 1A) & 5-term
       additive ceiling decomposition (Table 1B); direct hydrostatic pressure-work integral.
     - Incomplete mushy-zone latent-heat redistribution across eta in [0, 1] (Tables 2A, 2B, 5B).
     - Exact 2D Fubini-CNT audit of Wilson et al. (2025b, Eqs. 7-16, Table 1) & Zhai et al. (2026)
       (Table 3A).
     - Age-conditional Gronwall/Bernoulli bounds across tau_IC in [0.5, 1.5] Ga & k_crit theorem
       (Tables 4A, 4B).
     - Exact joint IMIC (300-750 km) + paleomagnetic age intervals (Table 5D: 60 K on Davies
       dynP gives 767.3 km [1 Myr coupled: 768.6 km], strictly OUTSIDE 300-750 km) & power-source
       feasibility matrix (Tables 5E, 5F).

Dependencies: Python 3 standard library, numpy, scipy only. Zero network or file I/O.
"""

import time
import numpy as np
from scipy.integrate import cumulative_trapezoid, quad, solve_ivp
from scipy.optimize import brentq

t_global_start = time.time()

# ==============================================================================
# 0. PUBLISHED PHYSICAL CONSTANTS & POLYNOMIALS (VERBATIM FROM OPENED SOURCES)
# ==============================================================================
G_D15 = 6.67259e-11            # Davies (2015) parameters_core.f90 [m^3 kg^-1 s^-2]
G_LDS = 6.67e-11               # Leeds thermal_history davies_greenwood21_params.py
KB = 1.3806488e-23             # Boltzmann constant [J K^-1]
EV_TO_J = 1.602176565e-19      # eV to J
NA = 6.02214129e23             # Avogadro constant [mol^-1]
PI = np.pi
SEC_PER_YR = 365.0 * 86400.0
SEC_PER_MYR = 1.0e6 * SEC_PER_YR
SEC_PER_GYR = 1.0e9 * SEC_PER_YR
T_AGE_EARTH = 4.5 * SEC_PER_GYR
LAM_K40 = np.log(2.0) / (1.248e9 * SEC_PER_YR)  # Davies (2015) t1/2 = 1.248 Gyr

R_CMB = 3480.0e3               # Core radius [m] (PREM / Davies 2015 / Wilson 2025a)
R_IC_NOW = 1221.0e3            # Present inner core radius [m]
P_CMB_D15 = 139.0e9            # CMB pressure [Pa]
CP_CORE = 715.0                # Core specific heat capacity [J kg^-1 K^-1]
ALPHA_T_D15 = 1.35e-5          # Thermal expansivity [K^-1] (Davies 2015 PEPI Table 1)
L_FIXED = 750.0e3              # Fixed latent heat [J kg^-1] (Davies 2015 / Wilson 2025a SI Note 6)

# PREM density polynomials (r in km):
RHO_OC_D15 = (12581.0, -0.198444, -8.94481e-5, -2.14483e-8)
RHO_IC_D15 = (13088.0, 0.0, -2.17528e-4)
RHO_OC_LDS = (12581.5, -1263.8 / 6371.0, -3642.6 / 6371.0**2, -5528.1 / 6371.0**3)
RHO_IC_LDS = (13088.5, 0.0, -8838.1 / 6371.0**2)

# Pure-Fe melting curves (P in GPa) & entropy of melting (k_B / atom):
# (a) Davies (2015) th_drho=*.in 4th-order fit to Alfe et al. (2002):
TM_ALFE_D15 = (1445.18, 34.5262, -0.131194, 0.000307266, -2.73634e-7)
# (b) Leeds thermal_history davies_greenwood21_params.py 3rd-order Alfe et al. (2002) fit
#     (converted verbatim from Pa: [1498.55, 2.73351e-8, -6.64736e-20, 7.94628e-32]):
TM_ALFE_LDS = (1498.55, 27.3351, -0.0664736, 7.94628e-5)
DS_ALFE_POLY = (1.91122, -0.0119061, 7.09023e-5, -1.94169e-7, 1.9541e-10)

# Leeds universal cubic adiabat (r in km; converted verbatim from [1, 0, -2.52083167e-14, 7.75340296e-22] in m):
FAD_LDS_KM = (1.0, 0.0, -2.52083167e-8, 7.75340296e-13)

# Partitioning chemical potential parameters (dmu_eV, lam_l_eV, lam_s_eV):
PART_O = (-2.6, 3.25, 0.0)
PART_SI_G21 = (-0.05, 3.6, 2.7)    # Davies (2015) core_model.f90 & Greenwood (2021) Table 2
PART_SI_DG21 = (-0.25, 3.5, 0.0)   # Leeds davies_greenwood21_params.py

# Atomic masses [g/mol] and compositional expansivities:
MM_D15 = (55.845, 15.999, 28.0855)
MM_LDS = (56.0, 16.0, 28.0)        # Leeds mm = [56, 16, 28]
A_FE, A_O, A_SI, A_C = 55.845, 15.999, 28.0855, 12.011
ALPHA_C_O = 1.10
ALPHA_C_SI = 0.87
ALPHA_C_C = 1.282

# Benchmark compositions from Davies (2015) OSF th_drho=*.in & Wilson et al. (2025a):
COMPOSITIONS = {
    'drho=0.6': dict(
        label='Fe0.82O0.08Si0.10',
        xO_now=0.08, xSi_now=0.10,
        t_poly_d15=(1.0, -2.34716e-8, -2.39387e-8, -2.5568e-14),
        k_poly_d15=(170.337, -0.00290733, -4.43112e-6),
        Tm_man_init=3400.0,
    ),
    'drho=0.8': dict(
        label='Fe0.79O0.13Si0.08',
        xO_now=0.13, xSi_now=0.08,
        t_poly_d15=(1.0, 3.00531e-6, -2.57791e-8, 2.8425e-13),
        k_poly_d15=(154.922, 0.000836542, -4.86819e-6),
        Tm_man_init=3400.0,
    ),
    'drho=1.0': dict(
        label='Fe0.81O0.17Si0.02',
        xO_now=0.17, xSi_now=0.02,
        t_poly_d15=(1.0, 2.0096e-8, -2.39873e-8, -1.48852e-14),
        k_poly_d15=(162.242, -0.0058497, -3.40406e-6),
        Tm_man_init=3000.0,
    ),
}

# Mantle DB14 constants (Driscoll & Bercovici 2014; Leeds driscol_bercovici14/main.py):
R_SURF = 6371.0e3
D_MAN = R_SURF - R_CMB
R_AV = 0.5 * (R_SURF + R_CMB)
ALPHA_M, KAPPA_M, CP_M, RAC = 3.0e-5, 1.0e-6, 1265.0, 660.0
K_UM, K_LM, T_SURF = 4.2, 10.0, 290.0
AV_M, RG, M_MAN = 3.0e5, 8.31446261815324, 4.06e24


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


def mole_to_mass_OSi(xO, xSi, mm=MM_D15):
    a_fe, a_o, a_si = mm
    xFe = 1.0 - xO - xSi
    mbar = xFe * a_fe + xO * a_o + xSi * a_si
    return (xO * a_o) / mbar, (xSi * a_si) / mbar


def mass_to_mole_OSi(cO, cSi, mm=MM_D15):
    a_fe, a_o, a_si = mm
    cFe = 1.0 - cO - cSi
    nO, nSi, nFe = cO / a_o, cSi / a_si, cFe / a_fe
    nt = nO + nSi + nFe
    return nO / nt, nSi / nt


def solve_alfe_partitioning(xl, TmFe, dS_kB, part_params):
    """Solve Alfe et al. (2002) chemical-potential balance for solid mole fraction x_s."""
    if xl <= 1.0e-12:
        return 0.0
    dmu, lam_l, lam_s = part_params
    kBT_eV = KB * TmFe / EV_TO_J

    def f(xs):
        return dmu + lam_l * xl - lam_s * xs - kBT_eV * np.log(xs / xl) * (dS_kB + (xs - xl)) / dS_kB

    lo = max(1.0e-15, xl * 1.0e-8)
    hi = min(0.99, max(xl * 2.0, 0.25))
    return brentq(f, lo, hi, xtol=1e-13)


class CoreModel:
    """Unified 1D hydrostatic & thermodynamic core model supporting BOTH:
      - family='leeds': Reconciled Leeds thermal_history / Wilson et al. (2025a) parameterization
        (3rd-order Alfe Tm, universal cubic adiabat, static P_liq or dynamic P, DG21 or G21 Si).
      - family='d15': Davies (2015) OSF th_drho=*.in parameterization
        (4th-order Alfe Tm, comp-specific adiabats, dynamic P or static P_now, G21 Si).
    Includes exact two-zone incomplete latent-heat redistribution for eta in [0, 1] and supports
    both equilibrium (Cr_tab/Tc_eq) and non-depressing (Cr_pre/Tc_pre) growth laws.
    """

    def __init__(self, comp_key, family='d15', k_cmb=70.0, L_mode='Tm_dS', P_mode='dyn',
                 pSi=None, k_radial=False, Tm_shift=0.0):
        self.comp_key = comp_key
        self.family = family
        self.cfg = COMPOSITIONS[comp_key]
        self.k_cmb = k_cmb
        self.L_mode = L_mode
        self.P_mode = P_mode  # 'dyn', 'P_now', or 'P_liq'
        self.k_radial = k_radial
        self.Tm_shift = Tm_shift

        if family == 'leeds':
            self.G = G_LDS
            self.tm_poly = TM_ALFE_LDS
            self.t_poly = FAD_LDS_KM
            self.rho_oc_b = RHO_OC_LDS
            self.rho_ic_b = RHO_IC_LDS
            self.mm = MM_LDS
            self.pSi = PART_SI_DG21 if pSi is None else pSi
            self.conserve_mass = (P_mode == 'dyn')
        else:
            self.G = G_D15
            self.tm_poly = TM_ALFE_D15
            self.t_poly = self.cfg['t_poly_d15']
            self.rho_oc_b = RHO_OC_D15
            self.rho_ic_b = RHO_IC_D15
            self.mm = MM_D15
            self.pSi = PART_SI_G21 if pSi is None else pSi
            self.conserve_mass = True

        self.r = np.linspace(0.0, R_CMB, 1741)  # 2 km grid
        self.rk = self.r / 1.0e3
        self.f_ad = eval_poly(self.t_poly, self.rk)
        self.df_ad_dr = eval_poly_deriv(self.t_poly, self.rk) / 1.0e3
        self.f_cmb = self.f_ad[-1]

        # Reference masses at present day (ri = 1221 km)
        self.M_tot, self.M_ic_now, self.M_oc_now = self._mass_at(self.rho_oc_b[0], R_IC_NOW, 1.0)

        # Present-day & all-liquid hydrostatic profiles
        self.rho_now, self.g_now, self.psi_now, self.P_now = self._hydro(R_IC_NOW, 1.0)
        self.rho_liq, self.g_liq, self.psi_liq, self.P_liq = self._hydro(0.0, 0.0)

        # Partitioning at present-day ICB conditions
        P_ref_icb = self.P_liq if P_mode == 'P_liq' else self.P_now
        Pg_icb = np.interp(R_IC_NOW, self.r, P_ref_icb) / 1.0e9
        TmFe_now = eval_poly(self.tm_poly, Pg_icb) + self.Tm_shift
        dS_now = eval_poly(DS_ALFE_POLY, Pg_icb)
        self.xO_now = self.cfg['xO_now']
        self.xSi_now = self.cfg['xSi_now']
        self.xO_s = solve_alfe_partitioning(self.xO_now, TmFe_now, dS_now, PART_O)
        self.xSi_s = solve_alfe_partitioning(self.xSi_now, TmFe_now, dS_now, self.pSi)
        self.cO_now, self.cSi_now = mole_to_mass_OSi(self.xO_now, self.xSi_now, self.mm)
        self.cO_s, self.cSi_s = mole_to_mass_OSi(self.xO_s, self.xSi_s, self.mm)

        # Bulk (pre-nucleation) mass fractions by exact solute conservation
        self.cO_pre = (self.M_oc_now * self.cO_now + self.M_ic_now * self.cO_s) / self.M_tot
        self.cSi_pre = (self.M_oc_now * self.cSi_now + self.M_ic_now * self.cSi_s) / self.M_tot
        self.xO_pre, self.xSi_pre = mass_to_mole_OSi(self.cO_pre, self.cSi_pre, self.mm)

        # All-liquid structural thermodynamic & entropy constants
        self.C_cen = np.trapezoid(4.0 * PI * self.r**2 * self.rho_liq * CP_CORE * self.f_ad, self.r)
        self.C_cmb = self.C_cen / self.f_cmb
        self.S0 = np.trapezoid(4.0 * PI * self.r**2 * self.rho_liq * CP_CORE * (self.f_ad / self.f_cmb - 1.0), self.r)
        self.R0 = np.trapezoid(4.0 * PI * self.r**2 * self.rho_liq * (1.0 - self.f_cmb / self.f_ad), self.r) / self.M_tot
        self.I_rhopsi_abs = np.trapezoid(4.0 * PI * self.r**2 * self.rho_liq * (-self.psi_liq), self.r)

        # Conduction entropy per unit k_CMB (uniform k and Davies 2015 radial k shape)
        self.k_poly = self.cfg['k_poly_d15']
        k_rad_prof = eval_poly(self.k_poly, self.rk)
        self.k_cmb_d15_native = k_rad_prof[-1]
        k_shape_rad = k_rad_prof / self.k_cmb_d15_native
        self.Ek_unif_per_k = np.trapezoid(4.0 * PI * self.r**2 * (self.df_ad_dr / self.f_ad)**2, self.r)
        self.Ek_rad_per_k = np.trapezoid(4.0 * PI * self.r**2 * k_shape_rad * (self.df_ad_dr / self.f_ad)**2, self.r)
        self.Ek_d15_native = self.k_cmb_d15_native * self.Ek_rad_per_k

        # Growth Law B (pre-nucleation / fixed-composition liquidus, dT_m/dc = 0):
        # Tc_pre_stat_r(r) = Tm(P_ref(r), c_pre) / f_ad(r)
        P_stat = self.P_liq if P_mode == 'P_liq' else (self.P_now if P_mode == 'P_now' else self.P_liq)
        self.Tm_pre_stat_r = self.Tm_at_P_arr(P_stat, self.cO_pre, self.cSi_pre)
        self.Tc_pre_stat_r = self.Tm_pre_stat_r / self.f_ad
        dTc_pre_dri = np.gradient(self.Tc_pre_stat_r, self.r)
        self.Cr_pre_stat = np.where(dTc_pre_dri < -1.0e-12, 1.0 / (dTc_pre_dri * self.f_cmb), 0.0)
        self.Cr_pre_stat[0] = self.Cr_pre_stat[1]

        # Growth Law A (equilibrium liquidus WITH outer-core compositional depression dT_m/dc != 0):
        # Tabulate EL(ri), Eg(ri), Tc_eq(ri), Cr_tab(ri) on ri in [0, 2200 km]
        self.ri_tab = np.linspace(0.0, 2200.0e3, 221)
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
            rho, g, psi, P = self._hydro(ri, 1.0)
            r0 = self._r0_for(ri, 1.0)
            _, Mic, _ = self._mass_at(r0, ri, 1.0)
            Moc = self.M_tot - Mic  # exact mass conservation for solute balance even under static P_liq
            self.Mic_tab[idx] = Mic
            P_use = self.P_liq if P_mode == 'P_liq' else (self.P_now if P_mode == 'P_now' else P)
            Pi = np.interp(ri, self.r, P_use)
            self.P_icb_tab[idx] = Pi
            Pg = Pi / 1.0e9
            TmFe = eval_poly(self.tm_poly, Pg) + self.Tm_shift
            dS = eval_poly(DS_ALFE_POLY, Pg)
            rik = ri / 1.0e3
            rho_ic_b = self.rho_ic_b[0] + self.rho_ic_b[2] * rik**2
            cO_l = (self.M_tot * self.cO_pre - Mic * self.cO_s) / Moc
            cSi_l = (self.M_tot * self.cSi_pre - Mic * self.cSi_s) / Moc
            xO_l, xSi_l = mass_to_mole_OSi(cO_l, cSi_l, self.mm)
            Tm_eq = TmFe + (TmFe / dS) * ((self.xO_s - xO_l) + (self.xSi_s - xSi_l))
            self.Tc_eq_tab[idx] = Tm_eq / self.f_icb_tab[idx]

            # Note: Davies (2015) uses TmFe*dS, Leeds uses Tm_eq*dS when L_mode=='Tm_dS'; both use 750 kJ/kg when fixed
            T_for_L = Tm_eq if family == 'leeds' else TmFe
            L_loc = L_FIXED if L_mode == 'fixed' else T_for_L * dS * KB * NA * 1000.0 / self.mm[0]
            self.dEL_dri_tab[idx] = 4.0 * PI * ri**2 * rho_ic_b * L_loc

            mask = self.r >= ri
            psi_icb = np.interp(ri, self.r, psi)
            I_oc = np.trapezoid(4.0 * PI * self.r[mask]**2 * rho[mask] * psi[mask], self.r[mask]) - Moc * psi_icb
            Cc_O = 4.0 * PI * ri**2 * rho_ic_b * (cO_l - self.cO_s) / Moc
            Cc_Si = 4.0 * PI * ri**2 * rho_ic_b * (cSi_l - self.cSi_s) / Moc
            self.dEg_dri_tab[idx] = (ALPHA_C_O * Cc_O + ALPHA_C_SI * Cc_Si) * I_oc

            if idx > 0:
                dr = self.ri_tab[idx] - self.ri_tab[idx - 1]
                self.EL_tab[idx] = self.EL_tab[idx - 1] + 0.5 * (self.dEL_dri_tab[idx] + self.dEL_dri_tab[idx - 1]) * dr
                self.Eg_tab[idx] = self.Eg_tab[idx - 1] + 0.5 * (self.dEg_dri_tab[idx] + self.dEg_dri_tab[idx - 1]) * dr

        dTcmb_dri = np.gradient(self.Tc_eq_tab * self.f_cmb, self.ri_tab)
        self.Cr_tab = np.where(dTcmb_dri < -1.0e-12, 1.0 / dTcmb_dri, 0.0)
        self.Cr_tab[0] = self.Cr_tab[1]
        # Precomputed reversed arrays for fast monotonic radius inversion
        self._Tc_pre_rev = self.Tc_pre_stat_r[::-1].copy()
        self._r_rev = self.r[::-1].copy()
        self._Tc_eq_rev = self.Tc_eq_tab[::-1].copy()
        self._ri_rev = self.ri_tab[::-1].copy()
        self._tz_cache = {}

    def _mass_at(self, r0_oc, ri_m, fs=1.0):
        rik, rck = ri_m / 1.0e3, R_CMB / 1.0e3
        i0, _, i2 = self.rho_ic_b
        _, r1, r2, r3 = self.rho_oc_b
        F_ic = lambda x: 4.0 * PI * 1.0e9 * (i0 * x**3 / 3.0 + i2 * x**5 / 5.0)
        F_oc = lambda x: 4.0 * PI * 1.0e9 * (r0_oc * x**3 / 3.0 + r1 * x**4 / 4.0 + r2 * x**5 / 5.0 + r3 * x**6 / 6.0)
        M_in = (fs * F_ic(rik) + (1.0 - fs) * F_oc(rik)) if ri_m > 0 else 0.0
        M_oc = F_oc(rck) - F_oc(rik)
        return M_in + M_oc, M_in, M_oc

    def _r0_for(self, ri_m, fs=1.0):
        if not self.conserve_mass:
            return self.rho_oc_b[0]
        rik, rck = ri_m / 1.0e3, R_CMB / 1.0e3
        i0, _, i2 = self.rho_ic_b
        _, r1, r2, r3 = self.rho_oc_b
        M_s_in = fs * 4.0 * PI * 1.0e9 * (i0 * rik**3 / 3.0 + i2 * rik**5 / 5.0) if ri_m > 0 else 0.0
        rem = lambda x: 4.0 * PI * 1.0e9 * (r1 * x**4 / 4.0 + r2 * x**5 / 5.0 + r3 * x**6 / 6.0)
        rem_tot = (1.0 - fs) * rem(rik) + (rem(rck) - rem(rik))
        V_liq = (4.0 * PI / 3.0) * 1.0e9 * ((1.0 - fs) * rik**3 + (rck**3 - rik**3))
        return (self.M_tot - M_s_in - rem_tot) / V_liq

    def _hydro(self, ri_m, fs=1.0):
        r0 = self._r0_for(ri_m, fs)
        _, r1, r2, r3 = self.rho_oc_b
        i0, _, i2 = self.rho_ic_b
        rho_oc = r0 + r1 * self.rk + r2 * self.rk**2 + r3 * self.rk**3
        rho_ic = i0 + i2 * self.rk**2
        rho_mush = fs * rho_ic + (1.0 - fs) * rho_oc
        rho = np.where(self.r <= ri_m, rho_mush, rho_oc) if ri_m > 0 else rho_oc.copy()
        M_enc = np.concatenate([[0.0], cumulative_trapezoid(4.0 * PI * self.r**2 * rho, self.r)])
        g = np.zeros_like(self.r)
        nz = self.r > 0
        g[nz] = self.G * M_enc[nz] / (self.r[nz]**2)
        psi0 = np.concatenate([[0.0], cumulative_trapezoid(g, self.r)])
        psi = psi0 - psi0[-1]
        irg = np.concatenate([[0.0], cumulative_trapezoid(rho * g, self.r)])
        return rho, g, psi, P_CMB_D15 + (irg[-1] - irg)

    def Tm_at_P(self, P_pa, cO, cSi):
        xO, xSi = mass_to_mole_OSi(cO, cSi, self.mm)
        Pg = P_pa / 1.0e9
        TmFe = eval_poly(self.tm_poly, Pg) + self.Tm_shift
        dS = eval_poly(DS_ALFE_POLY, Pg)
        return TmFe + (TmFe / dS) * ((self.xO_s - xO) + (self.xSi_s - xSi))

    def Tm_at_P_arr(self, P_arr, cO, cSi):
        xO, xSi = mass_to_mole_OSi(cO, cSi, self.mm)
        Pg = P_arr / 1.0e9
        TmFe = eval_poly(self.tm_poly, Pg) + self.Tm_shift
        dS = eval_poly(DS_ALFE_POLY, Pg)
        return TmFe + (TmFe / dS) * ((self.xO_s - xO) + (self.xSi_s - xSi))

    def dT_for_r_rec(self, r_rec, phi=0.0):
        """Full core-wide adiabatic recalescence supercooling (equilibrated IC, eta=1 end-member)."""
        P0_pre = self.P_now[0] if self.P_mode == 'P_now' else self.P_liq[0]
        Tm0_pre = self.Tm_at_P(P0_pre, self.cO_pre, self.cSi_pre)
        Tc_post = np.interp(r_rec, self.ri_tab, self.Tc_eq_tab)
        EL = np.interp(r_rec, self.ri_tab, self.EL_tab)
        Eg = np.interp(r_rec, self.ri_tab, self.Eg_tab)
        Tc_pre = Tc_post - (1.0 - phi) * (EL + Eg) / self.C_cen
        return Tm0_pre - Tc_pre, Tc_post - Tc_pre, EL, Eg

    def two_zone_dT(self, r_rapid, eta, phi_min=0.0):
        """Exact two-zone (mush + outer core) energy- and solute-conserving balance for fast-phase
        latent-heat/solute redistribution efficiency eta in [0, 1] and self-consistent mush density/P.
        - eta = 0: purely local adiabatic mushy freezing; zero heat/solute leaves r <= r_rapid;
                   outer core stays at (Tc_pre, c_pre); r_rapid = r_sc(dT); f_s = c_p*dT_loc/L << 1.
        - eta = 1: full core-wide redistribution of (1-phi_min) solidification (with exact non-adiabatic
                   mush thermal energy dU_mush included).
        """
        P0_pre = self.P_now[0] if self.P_mode == 'P_now' else self.P_liq[0]
        Tm0_pre = self.Tm_at_P(P0_pre, self.cO_pre, self.cSi_pre)
        if r_rapid <= 0.0:
            return dict(dT=0.0, Tc_pre=Tm0_pre, Tc_post=Tm0_pre, dT_jmp=0.0,
                        f_s_loc=0.0, f_s_tot=0.0, phi=1.0, r_eq=0.0)
        f_r = eval_poly(self.t_poly, r_rapid / 1.0e3)
        Mic = np.interp(r_rapid, self.ri_tab, self.Mic_tab)
        f_exp = eta * (1.0 - phi_min)
        cO_oc = (self.M_tot * self.cO_pre - f_exp * Mic * self.cO_s) / (self.M_tot - f_exp * Mic)
        cSi_oc = (self.M_tot * self.cSi_pre - f_exp * Mic * self.cSi_s) / (self.M_tot - f_exp * Mic)
        EL_full = np.interp(r_rapid, self.ri_tab, self.EL_tab)
        Eg_full = np.interp(r_rapid, self.ri_tab, self.Eg_tab)
        r_in = np.append(self.r[self.r < r_rapid], r_rapid)
        r_oc = np.insert(self.r[self.r > r_rapid], 0, r_rapid)
        rho_in = np.interp(r_in, self.r, self.rho_liq)
        fad_in = np.interp(r_in, self.r, self.f_ad)
        rho_oc = np.interp(r_oc, self.r, self.rho_liq)
        fad_oc = np.interp(r_oc, self.r, self.f_ad)
        C_oc = np.trapezoid(4.0 * PI * r_oc**2 * rho_oc * CP_CORE * fad_oc, r_oc)
        C_in_f = np.trapezoid(4.0 * PI * r_in**2 * rho_in * CP_CORE * fad_in, r_in)
        fs_est = max(0.02, f_exp)
        for _ in range(3):
            if self.P_mode == 'P_liq':
                P_prof = self.P_liq
            elif self.P_mode == 'P_now':
                P_prof = self.P_now
            else:
                _, _, _, P_prof = self._hydro(r_rapid, fs_est)
            P_r = np.interp(r_rapid, self.r, P_prof)
            Tc_post = self.Tm_at_P(P_r, cO_oc, cSi_oc) / f_r
            P_in = np.interp(r_in, self.r, P_prof)
            Tm_in = self.Tm_at_P_arr(P_in, cO_oc, cSi_oc)
            U_Tm_in = np.trapezoid(4.0 * PI * r_in**2 * rho_in * CP_CORE * Tm_in, r_in)
            Tc_pre = (C_oc * Tc_post - eta * (1.0 - phi_min) * (EL_full + Eg_full) + eta * U_Tm_in) / (C_oc + eta * C_in_f)
            dU_mush = U_Tm_in - C_in_f * Tc_pre
            f_s_loc = dU_mush / EL_full if EL_full > 0 else 0.0
            fs_est = min(1.0 - phi_min, max(0.0, f_s_loc + eta * (1.0 - phi_min - f_s_loc)))
        return dict(
            dT=Tm0_pre - Tc_pre,
            Tc_pre=Tc_pre,
            Tc_post=Tc_post,
            dT_jmp=Tc_post - Tc_pre,
            f_s_loc=f_s_loc,
            f_s_tot=fs_est,
            phi=1.0 - fs_est,
            r_eq=r_rapid * (max(fs_est, 0.0) ** (1.0 / 3.0)),
        )

    def invert_two_zone_r(self, dT_target, eta, phi_min=0.0):
        """Return rapid mush/solid outer radius r_rapid (in m) for central supercooling dT_target."""
        if dT_target <= 0.0:
            return 0.0, self.two_zone_dT(0.0, eta, phi_min)
        hi_r = 1500.0e3
        res_hi = self.two_zone_dT(hi_r, eta, phi_min)
        if res_hi['dT'] < dT_target:
            return hi_r, res_hi
        r_sol = brentq(lambda rv: self.two_zone_dT(rv, eta, phi_min)['dT'] - dT_target, 1.0e3, hi_r, xtol=50.0)
        return r_sol, self.two_zone_dT(r_sol, eta, phi_min)

    def _get_tz_table(self, eta, phi_min=0.0):
        key = (round(eta, 6), round(phi_min, 6))
        if key not in self._tz_cache:
            r_grid = np.linspace(0.0, 1500.0e3, 61)
            dT_arr = np.zeros_like(r_grid)
            Tcp_arr = np.zeros_like(r_grid)
            for idx, rv in enumerate(r_grid):
                info = self.two_zone_dT(rv, eta, phi_min)
                dT_arr[idx] = info['dT']
                Tcp_arr[idx] = info['Tc_post']
            self._tz_cache[key] = (r_grid, dT_arr, Tcp_arr)
        return self._tz_cache[key]

    def solve_recalescence(self, T_c_pre, mode='recalescence', growth_law='eq', phi=0.0, eta=1.0):
        """Solve fast-phase solidification radius and post-ICN central temperature.
        Decouples recalescence mode from post-ICN growth_law ('eq' vs 'pre'):
          - mode='recalescence', growth_law='eq':  energy+solute balance on Tc_eq_tab (eta in [0, 1]).
          - mode='recalescence', growth_law='pre': thermal recalescence balance on Tc_pre_stat_r (dTm/dc=0).
          - mode='no_recalescence_eq':   no thermal jump (Tc_post = Tc_pre), equilibrium solute rejection
                                         to Tc_eq_tab (r_init inverted on Tc_eq_rev, zero stall artifact).
          - mode='no_recalescence_stall_clean' / 'no_recalescence_stall_swap' / 'no_recalescence_pre':
                                         no thermal jump, r_init = r_sc inverted on Tc_pre_stat_r.
        """
        if mode == 'no_recalescence_eq':
            if T_c_pre >= self.Tc_eq_tab[0]:
                return 0.0, T_c_pre
            if T_c_pre <= self.Tc_eq_tab[-1]:
                return float(self.ri_tab[-1]), T_c_pre
            r_eq = float(np.interp(T_c_pre, self._Tc_eq_rev, self._ri_rev))
            return r_eq, T_c_pre
        elif mode in ('no_recalescence_pre', 'no_recalescence_stall_clean', 'no_recalescence_stall_swap'):
            if T_c_pre >= self.Tc_pre_stat_r[0]:
                return 0.0, T_c_pre
            if T_c_pre <= np.interp(2199.0e3, self.r, self.Tc_pre_stat_r):
                return 2199.0e3, T_c_pre
            r_sc = brentq(lambda rv: T_c_pre - np.interp(rv, self.r, self.Tc_pre_stat_r), 0.0, 2199.0e3)
            return r_sc, T_c_pre
        elif mode == 'recalescence' and growth_law == 'pre':
            def res_pre(ri):
                Tc_post = np.interp(ri, self.r, self.Tc_pre_stat_r)
                EL = np.interp(ri, self.ri_tab, self.EL_tab)
                Eg = np.interp(ri, self.ri_tab, self.Eg_tab)
                return self.C_cen * (Tc_post - T_c_pre) - (1.0 - phi) * (EL + Eg)
            if res_pre(0.0) <= 0.0:
                return 0.0, T_c_pre
            if res_pre(2199.0e3) > 0.0:
                return 2199.0e3, float(np.interp(2199.0e3, self.r, self.Tc_pre_stat_r))
            r_rec = brentq(res_pre, 0.0, 2199.0e3)
            return r_rec, float(np.interp(r_rec, self.r, self.Tc_pre_stat_r))
        elif eta == 1.0:
            def res(ri):
                Tc_post = np.interp(ri, self.ri_tab, self.Tc_eq_tab)
                EL = np.interp(ri, self.ri_tab, self.EL_tab)
                Eg = np.interp(ri, self.ri_tab, self.Eg_tab)
                return self.C_cen * (Tc_post - T_c_pre) - (1.0 - phi) * (EL + Eg)
            if res(0.0) <= 0.0:
                return 0.0, T_c_pre
            if res(2199.0e3) > 0.0:
                return 2199.0e3, float(np.interp(2199.0e3, self.ri_tab, self.Tc_eq_tab))
            r_rec = brentq(res, 0.0, 2199.0e3)
            return r_rec, float(np.interp(r_rec, self.ri_tab, self.Tc_eq_tab))
        else:
            P0_pre = self.P_now[0] if self.P_mode == 'P_now' else self.P_liq[0]
            dT_pre = self.Tm_at_P(P0_pre, self.cO_pre, self.cSi_pre) - T_c_pre
            if dT_pre <= 0.0:
                return 0.0, T_c_pre
            r_grid, dT_arr, Tcp_arr = self._get_tz_table(eta, phi)
            if dT_pre >= dT_arr[-1]:
                return float(r_grid[-1]), float(Tcp_arr[-1])
            r_rec = float(np.interp(dT_pre, dT_arr, r_grid))
            Tc_post = float(np.interp(r_rec, r_grid, Tcp_arr))
            return r_rec, Tc_post


# ==============================================================================
# SECTION 1: BENCHMARKS & BASELINE RECONCILIATION WITH WILSON ET AL. (2025a)
# ==============================================================================
print("================================================================================")
print("SECTION 1: BENCHMARKS & RECONCILIATION WITH WILSON ET AL. (2025a) REVIEW")
print("================================================================================")

cm08_d15_dyn = CoreModel('drho=0.8', family='d15', k_cmb=70.0, L_mode='Tm_dS', P_mode='dyn')
rho0_liq = cm08_d15_dyn._r0_for(0.0, 0.0)
assert abs(rho0_liq - 12606.643) < 0.005, f"rho0_oc(0) mismatch: {rho0_liq}"
assert abs(cm08_d15_dyn.Ek_d15_native / 1.0e6 - 542.0) < 2.0
assert abs(cm08_d15_dyn.C_cmb / 1.0e27 - 1.62) < 0.02

dP_center_GPa = (cm08_d15_dyn.P_now[0] - cm08_d15_dyn.P_liq[0]) / 1.0e9
mask_ic = cm08_d15_dyn.r <= R_IC_NOW
Tc_now_d15 = np.interp(R_IC_NOW, cm08_d15_dyn.ri_tab, cm08_d15_dyn.Tc_eq_tab)
Tm_ic_prof = cm08_d15_dyn.Tm_at_P_arr(cm08_d15_dyn.P_now[mask_ic], cm08_d15_dyn.cO_now, cm08_d15_dyn.cSi_now)
Ta_ic_prof = Tc_now_d15 * cm08_d15_dyn.f_ad[mask_ic]
dU_ic_ex = np.trapezoid(4.0 * PI * cm08_d15_dyn.r[mask_ic]**2 * cm08_d15_dyn.rho_now[mask_ic] * CP_CORE * (Tm_ic_prof - Ta_ic_prof), cm08_d15_dyn.r[mask_ic])
dT_ic_ex = dU_ic_ex / cm08_d15_dyn.C_cen
# Direct hydrostatic adiabatic-compression integral int alpha_T * Ta * (P_now - P_liq) dV / C_cen:
Ta_full_d15 = Tc_now_d15 * cm08_d15_dyn.f_ad
dE_Pwork = np.trapezoid(4.0 * PI * cm08_d15_dyn.r**2 * ALPHA_T_D15 * Ta_full_d15 * (cm08_d15_dyn.P_now - cm08_d15_dyn.P_liq), cm08_d15_dyn.r)
dT_Pwork_est = dE_Pwork / cm08_d15_dyn.C_cen

# Conservation check at dT = 60 K
Tm0_pre_08 = cm08_d15_dyn.Tm_at_P(cm08_d15_dyn.P_liq[0], cm08_d15_dyn.cO_pre, cm08_d15_dyn.cSi_pre)
r60_chk, Tc_post_60 = cm08_d15_dyn.solve_recalescence(Tm0_pre_08 - 60.0, mode='recalescence')
EL60 = np.interp(r60_chk, cm08_d15_dyn.ri_tab, cm08_d15_dyn.EL_tab)
Eg60 = np.interp(r60_chk, cm08_d15_dyn.ri_tab, cm08_d15_dyn.Eg_tab)
rel_err_rec = abs(cm08_d15_dyn.C_cen * (Tc_post_60 - (Tm0_pre_08 - 60.0)) - (EL60 + Eg60)) / (EL60 + Eg60)
assert rel_err_rec < 1.0e-10

print(f"Total core mass M_c          = {cm08_d15_dyn.M_tot:.6e} kg  (M_ic = {cm08_d15_dyn.M_ic_now:.6e} kg, {100*cm08_d15_dyn.M_ic_now/cm08_d15_dyn.M_tot:.2f}%)")
print(f"All-liquid rho0_oc(0)        = {rho0_liq:.3f} kg/m^3  (Davies 2015 E.in: 12606.643)")
print(f"Davies (2015) Table 3 Ek     = {cm08_d15_dyn.Ek_d15_native/1e6:.2f} MW/K  (published: 542 MW/K; k_cmb={cm08_d15_dyn.k_cmb_d15_native:.2f} W/m/K)")
print(f"Davies (2015) Table 3 |Qs~|  = {cm08_d15_dyn.C_cmb/1e27:.4f}e27 J/K  (published: 1.62e27 J/K)")
print(f"Hydrostatic pressure shift   = P_now(0)={cm08_d15_dyn.P_now[0]/1e9:.2f} GPa vs P_liq(0)={cm08_d15_dyn.P_liq[0]/1e9:.2f} GPa (dP = -{dP_center_GPa:.2f} GPa)")
print(f"Recalescence energy residual = {rel_err_rec:.2e} (< 1e-10 verified)")
print(f"Non-adiabatic IC excess dT   = {dT_ic_ex:.2f} K | Hydrostatic P-work int(aT*Ta*dP*dV)/C_cen = +{dT_Pwork_est:.2f} K (Davies 2015 Table 4: Q_P+Q_PL=1.06 TW -> +26 Myr)")

# Table 1A: Exact step-by-step parameter bridge for drho=0.6 (Davies 2015 60.8 K -> Wilson 2025a 77-79 K)
cm06_d15_stat = CoreModel('drho=0.6', family='d15', L_mode='Tm_dS', P_mode='P_now')
cm06_lds_g21 = CoreModel('drho=0.6', family='leeds', L_mode='fixed', P_mode='P_liq', pSi=PART_SI_G21)
cm06_lds_dg21 = CoreModel('drho=0.6', family='leeds', L_mode='fixed', P_mode='P_liq', pSi=PART_SI_DG21)

def static_ceiling_step(r_grid, P_prof, tm_poly, fad_poly, xO, xSi, pSi, mm):
    P0 = P_prof[0] / 1.0e9
    P1 = np.interp(R_IC_NOW, r_grid, P_prof) / 1.0e9
    Tf0, Tf1 = eval_poly(tm_poly, P0), eval_poly(tm_poly, P1)
    dS0, dS1 = eval_poly(DS_ALFE_POLY, P0), eval_poly(DS_ALFE_POLY, P1)
    xOs = solve_alfe_partitioning(xO, Tf1, dS1, PART_O)
    xSis = solve_alfe_partitioning(xSi, Tf1, dS1, pSi)
    cO_n, cSi_n = mole_to_mass_OSi(xO, xSi, mm)
    cO_s, cSi_s = mole_to_mass_OSi(xOs, xSis, mm)
    f_ic = cm08_d15_dyn.M_ic_now / cm08_d15_dyn.M_tot
    cO_p = (1.0 - f_ic) * cO_n + f_ic * cO_s
    cSi_p = (1.0 - f_ic) * cSi_n + f_ic * cSi_s
    xOp, xSip = mass_to_mole_OSi(cO_p, cSi_p, mm)
    Tm0 = Tf0 + (Tf0 / dS0) * ((xOs - xOp) + (xSis - xSip))
    Tm1 = Tf1 + (Tf1 / dS1) * ((xOs - xOp) + (xSis - xSip))
    f1 = eval_poly(fad_poly, 1221.0)
    Tcmb_now = (Tf1 + (Tf1 / dS1) * ((xOs - xO) + (xSis - xSi))) / f1 * eval_poly(fad_poly, 3480.0)
    return Tm0 - Tm1 / f1, Tcmb_now, Tf0 - Tf1

r_g = cm06_d15_stat.r
b0 = static_ceiling_step(r_g, cm06_d15_stat.P_now, TM_ALFE_D15, COMPOSITIONS['drho=0.6']['t_poly_d15'], 0.08, 0.10, PART_SI_G21, MM_D15)
b1 = static_ceiling_step(r_g, cm06_d15_stat.P_now, TM_ALFE_LDS, COMPOSITIONS['drho=0.6']['t_poly_d15'], 0.08, 0.10, PART_SI_G21, MM_D15)
b2 = static_ceiling_step(r_g, cm06_lds_dg21.P_liq, TM_ALFE_LDS, COMPOSITIONS['drho=0.6']['t_poly_d15'], 0.08, 0.10, PART_SI_G21, MM_D15)
b3 = static_ceiling_step(r_g, cm06_lds_dg21.P_liq, TM_ALFE_LDS, FAD_LDS_KM, 0.08, 0.10, PART_SI_G21, MM_D15)
b4 = static_ceiling_step(r_g, cm06_lds_dg21.P_liq, TM_ALFE_LDS, FAD_LDS_KM, 0.08, 0.10, PART_SI_DG21, MM_LDS)
assert abs(b0[0] - 60.8) < 0.3
assert 76.5 <= b3[0] <= 79.5 and 76.5 <= b4[0] <= 79.5

print("\nTable 1A — Step-by-step parameter reconciliation for drho=0.6 static no-recalescence ceiling:")
print(f"  Step 0 (Davies 2015: 4th-ord Tm, P_now, D15 adiabat, G21 Si):  {b0[0]:5.1f} K  (dTmFe={b0[2]:5.1f} K, Tcmb0={b0[1]:.0f} K)")
print(f"  Step 1 (+ Leeds 3rd-order Alfe 2002 Tm_Fe polynomial):         {b1[0]:5.1f} K  ({b1[0]-b0[0]:+5.1f} K, dTmFe={b1[2]:5.1f} K)")
print(f"  Step 2 (+ Leeds static all-liquid P_liq(r), dP=31.90 GPa):     {b2[0]:5.1f} K  ({b2[0]-b1[0]:+5.1f} K, dTmFe={b2[2]:5.1f} K)")
print(f"  Step 3 (+ Leeds universal cubic adiabat f_ad(1221)=0.96383):   {b3[0]:5.1f} K  ({b3[0]-b2[0]:+5.1f} K, Tcmb0={b3[1]:.0f} K)")
print(f"  Step 4 (+ Leeds DG21 Si chem potentials & mm=[56,16,28]):      {b4[0]:5.1f} K  ({b4[0]-b3[0]:+5.1f} K, Tcmb0={b4[1]:.0f} K)")
print(f"  Published Wilson et al. (2025a, p. 145) drho=0.6 ceiling:       77   K  (Tcmb0 = 4360 K)")

# Table 1B: Full additive decomposition on BOTH Reconciled Leeds AND Davies (2015) baselines
print("\nTable 1B — Additive decomposition of dT_max at r_rec = 1221 km (eta = 1 end-member vs eta = 0):")
rec_results = {}
for fam_lbl, fam, L_m, P_stat_m, pSi in [
    ("Leeds / Wilson25 (L=750, P_liq -> dynP)",  'leeds', 'fixed', 'P_liq', PART_SI_DG21),
    ("Leeds / Wilson25 (L=Tm*dS, P_liq -> dynP)",'leeds', 'Tm_dS', 'P_liq', PART_SI_DG21),
    ("Davies 2015 (L=Tm*dS, P_now -> dynP)",     'd15',   'Tm_dS', 'P_now', PART_SI_G21),
    ("Davies 2015 (L=750, P_now -> dynP)",       'd15',   'fixed', 'P_now', PART_SI_G21),
]:
    print(f"\n  [{fam_lbl}]")
    print(f"  {'Comp':8s} | {'NoRec_st':>8s} | {'dT_comp':>7s} | {'dT_L':>6s} | {'dT_g':>6s} | {'Rec_statP':>9s} | {'dT_Phyd':>7s} | {'Rec_dynP':>8s} | {'phi=10%':>7s} | {'Iso_dynP':>8s}")
    for ck in ['drho=0.6', 'drho=0.8', 'drho=1.0']:
        cm_s = CoreModel(ck, family=fam, L_mode=L_m, P_mode=P_stat_m, pSi=pSi)
        cm_d = CoreModel(ck, family=fam, L_mode=L_m, P_mode='dyn', pSi=pSi)
        f1221 = eval_poly(cm_s.t_poly, 1221.0)
        P_st = cm_s.P_liq if P_stat_m == 'P_liq' else cm_s.P_now
        Tm0_s = cm_s.Tm_at_P(P_st[0], cm_s.cO_pre, cm_s.cSi_pre)
        Tm1_pre_s = cm_s.Tm_at_P(np.interp(R_IC_NOW, cm_s.r, P_st), cm_s.cO_pre, cm_s.cSi_pre)
        Tm1_now_s = cm_s.Tm_at_P(np.interp(R_IC_NOW, cm_s.r, P_st), cm_s.cO_now, cm_s.cSi_now)
        dT_norec = Tm0_s - Tm1_pre_s / f1221
        dT_comp = (Tm1_pre_s - Tm1_now_s) / f1221
        EL_s = np.interp(R_IC_NOW, cm_s.ri_tab, cm_s.EL_tab)
        Eg_s = np.interp(R_IC_NOW, cm_s.ri_tab, cm_s.Eg_tab)
        dT_L = EL_s / cm_s.C_cen
        dT_g = Eg_s / cm_s.C_cen
        dT_rec_stat = dT_norec + dT_comp + dT_L + dT_g
        dT_rec_dyn, _, EL_d, Eg_d = cm_d.dT_for_r_rec(R_IC_NOW, phi=0.0)
        dT_Phyd = dT_rec_dyn - dT_rec_stat
        dT_phi10, _, _, _ = cm_d.dT_for_r_rec(R_IC_NOW, phi=0.10)
        Tm0_d = cm_d.Tm_at_P(cm_d.P_liq[0], cm_d.cO_pre, cm_d.cSi_pre)
        Tm1_now_d = cm_d.Tm_at_P(np.interp(R_IC_NOW, cm_d.r, cm_d.P_now), cm_d.cO_now, cm_d.cSi_now)
        dT_iso_dyn = (Tm0_d - Tm1_now_d) + (EL_d + Eg_d) / cm_d.C_cen
        rec_results[(fam, L_m, ck)] = dict(
            norec=dT_norec, comp=dT_comp, L=dT_L, g=dT_g,
            statP=dT_rec_stat, Phyd=dT_Phyd, dynP=dT_rec_dyn, phi10=dT_phi10, iso=dT_iso_dyn,
            Tcmb_now=np.interp(R_IC_NOW, cm_d.ri_tab, cm_d.Tc_eq_tab) * cm_d.f_cmb,
        )
        print(f"  {ck:8s} | {dT_norec:8.1f} | {dT_comp:+7.1f} | {dT_L:+6.1f} | {dT_g:+6.1f} | {dT_rec_stat:9.1f} | {dT_Phyd:+7.1f} | {dT_rec_dyn:8.1f} | {dT_phi10:7.1f} | {dT_iso_dyn:8.1f}")

# Verify ordering properties on BOTH baselines:
assert rec_results[('leeds', 'fixed', 'drho=0.6')]['norec'] > rec_results[('leeds', 'fixed', 'drho=0.8')]['norec'] > rec_results[('leeds', 'fixed', 'drho=1.0')]['norec']
assert rec_results[('leeds', 'fixed', 'drho=0.6')]['dynP'] < rec_results[('leeds', 'fixed', 'drho=0.8')]['dynP'] < rec_results[('leeds', 'fixed', 'drho=1.0')]['dynP']
assert rec_results[('d15', 'Tm_dS', 'drho=0.6')]['dynP'] < rec_results[('d15', 'Tm_dS', 'drho=0.8')]['dynP'] < rec_results[('d15', 'Tm_dS', 'drho=1.0')]['dynP']

# ==============================================================================
# SECTION 2: INCOMPLETE LATENT-HEAT REDISTRIBUTION & MUSHY-ZONE PHYSICS
# ==============================================================================
print("\n================================================================================")
print("SECTION 2: INCOMPLETE LATENT-HEAT REDISTRIBUTION & MUSHY-ZONE SENSITIVITY")
print("================================================================================")

L_over_cp_750 = L_FIXED / CP_CORE
L_Tm_dS_08 = (np.interp(R_IC_NOW, cm08_d15_dyn.ri_tab, cm08_d15_dyn.EL_tab) / cm08_d15_dyn.M_ic_now)
L_over_cp_TdS = L_Tm_dS_08 / CP_CORE
kappa_70 = 70.0 / (12800.0 * CP_CORE)
kappa_100 = 100.0 / (12800.0 * CP_CORE)
tau_cond_300 = (300.0e3)**2 / (PI**2 * kappa_70) / SEC_PER_MYR
tau_cond_750 = (750.0e3)**2 / (PI**2 * kappa_70) / SEC_PER_MYR
tau_cond_1221 = (1221.0e3)**2 / (PI**2 * kappa_70) / SEC_PER_MYR
l_diff_1e2 = np.sqrt(kappa_70 * 1.0e2 * SEC_PER_YR) / 1.0e3
l_diff_1e5 = np.sqrt(kappa_70 * 1.0e5 * SEC_PER_YR) / 1.0e3
V_D_lasbleis = 1.1e-9  # m/s (Lasbleis et al. 2020)
tau_comp_lasbleis = R_IC_NOW / V_D_lasbleis / SEC_PER_MYR

print(f"Stefan temperature L/c_p: {L_over_cp_750:.1f} K (L=750 kJ/kg) | {L_over_cp_TdS:.1f} K (L=Tm*dS, avg {L_Tm_dS_08/1e3:.0f} kJ/kg)")
print(f"Purely local adiabatic center solid fraction f_s = c_p*dT/L:")
print(f"  at dT=100 K: {100*100/L_over_cp_750:.1f}% (L=750) / {100*100/L_over_cp_TdS:.1f}% (L=Tm*dS)")
print(f"  at dT=200 K: {100*200/L_over_cp_750:.1f}% (L=750) / {100*200/L_over_cp_TdS:.1f}% (L=Tm*dS)")
print(f"Thermal diffusivity kappa_th = {kappa_70:.2e} (k=70) to {kappa_100:.2e} m^2/s (k=100)")
print(f"Conductive timescale r^2/(pi^2*kappa) [k=70]: {tau_cond_300:.1f} Myr (300 km), {tau_cond_750:.1f} Myr (750 km), {tau_cond_1221:.1f} Myr (1221 km)")
print(f"Conductive length sqrt(kappa*t) [k=70]: {l_diff_1e2:.2f} km (10^2 yr) to {l_diff_1e5:.2f} km (10^5 yr)")
print(f"Lasbleis et al. (2020) viscous compaction scale R_ic/V_D = {tau_comp_lasbleis:.1f} Myr (requires dR_ic/dt < 0.03*V_D for phi < 10%)")

cm06_lds_p = CoreModel('drho=0.6', family='leeds', L_mode='fixed', P_mode='P_liq')
cm08_lds_p = CoreModel('drho=0.8', family='leeds', L_mode='fixed', P_mode='P_liq')
cm10_lds_p = CoreModel('drho=1.0', family='leeds', L_mode='fixed', P_mode='P_liq')
cm08_lds_d = CoreModel('drho=0.8', family='leeds', L_mode='fixed', P_mode='dyn')

print("\nTable 2A — Incomplete fast-phase latent-heat redistribution (two-zone conservation model, eta in [0, 1]):")
eta_summary = {}
for lbl, cm_u in [
    ("Reconciled Leeds drho=0.6 (L=750, P_liq)",  cm06_lds_p),
    ("Reconciled Leeds drho=0.8 (L=750, P_liq)",  cm08_lds_p),
    ("Reconciled Leeds drho=1.0 (L=750, P_liq)",  cm10_lds_p),
    ("Reconciled Leeds drho=0.8 (L=750, dynP)",   cm08_lds_d),
    ("Davies 2015      drho=0.8 (L=Tm*dS, dynP)", cm08_d15_dyn),
]:
    print(f"\n  [{lbl}]")
    print(f"  {'eta':>4s} | {'dT_max(1221)':>12s} | {'f_s(1221)':>9s} | {'phi_mush':>8s} | {'r_eq(1221)':>10s} | {'IMIC 300-750 km dT':>19s} | {'r_mush(50K)':>11s} | {'r_mush(60K)':>11s}")
    prev_dT = -1.0
    for eta in [0.00, 0.25, 0.50, 0.75, 1.00]:
        r1221 = cm_u.two_zone_dT(R_IC_NOW, eta)
        r300 = cm_u.two_zone_dT(300.0e3, eta)
        r750 = cm_u.two_zone_dT(750.0e3, eta)
        assert r1221['dT'] > prev_dT, "dT_max must increase strictly with eta"
        prev_dT = r1221['dT']
        if r1221['dT'] >= 50.0:
            rm50, _ = cm_u.invert_two_zone_r(50.0, eta)
            s50 = f"{rm50/1e3:8.1f} km"
        else:
            rm50 = np.nan
            s50 = "  >1221 km "
        if r1221['dT'] >= 60.0:
            rm60, _ = cm_u.invert_two_zone_r(60.0, eta)
            s60 = f"{rm60/1e3:8.1f} km"
        else:
            rm60 = np.nan
            s60 = "  >1221 km "
        eta_summary[(lbl, eta)] = dict(dT_max=r1221['dT'], fs=r1221['f_s_tot'], phi=r1221['phi'],
                                       r_eq=r1221['r_eq']/1e3, dT300=r300['dT'], dT750=r750['dT'],
                                       rm50=rm50/1e3 if np.isfinite(rm50) else np.nan,
                                       rm60=rm60/1e3 if np.isfinite(rm60) else np.nan)
        print(f"  {eta:4.2f} | {r1221['dT']:10.1f} K | {100*r1221['f_s_tot']:7.1f}% | {100*r1221['phi']:6.1f}% | {r1221['r_eq']/1e3:7.1f} km | {r300['dT']:6.1f} - {r750['dT']:6.1f} K | {s50:>11s} | {s60:>11s}")

assert abs(eta_summary[("Reconciled Leeds drho=0.6 (L=750, P_liq)", 0.00)]['dT_max'] - rec_results[('leeds', 'fixed', 'drho=0.6')]['norec']) < 0.2
assert abs(eta_summary[("Reconciled Leeds drho=0.8 (L=750, P_liq)", 0.00)]['dT_max'] - rec_results[('leeds', 'fixed', 'drho=0.8')]['norec']) < 0.2
assert eta_summary[("Reconciled Leeds drho=0.8 (L=750, P_liq)", 0.00)]['fs'] < 0.05

# Table 2B: Multi-alloy melting curves (comparing eta=1 upper ceiling vs eta=0 purely local mush ceiling)
print("\nTable 2B — Self-consistent ceilings across published melting curves (dynP, eta=1 vs eta=0):")
P_liq_0 = cm08_d15_dyn.P_liq[0] / 1.0e9
P_now_1221 = np.interp(R_IC_NOW, cm08_d15_dyn.r, cm08_d15_dyn.P_now) / 1.0e9
f1221_08 = eval_poly(cm08_d15_dyn.t_poly, 1221.0)
f610_08 = eval_poly(cm08_d15_dyn.t_poly, 610.5)

def eval_linear_alloy_ceiling(Tm_icb, dTm_dP, dTm_dx, x_now, kD, alpha_c, A_solute, L_Jkg=L_FIXED):
    def x_to_c(x):
        return (x * A_solute) / ((1.0 - x) * A_FE + x * A_solute)
    def c_to_x(c):
        nX, nFe = c / A_solute, (1.0 - c) / A_FE
        return nX / (nX + nFe)
    x_s = x_now / kD if kD < 1e9 else 0.0
    c_now, c_s = x_to_c(x_now), x_to_c(x_s)
    c_pre = (cm08_d15_dyn.M_oc_now * c_now + cm08_d15_dyn.M_ic_now * c_s) / cm08_d15_dyn.M_tot
    x_pre = c_to_x(c_pre)
    out = {}
    for tag, r_rec_m, f_r in [('1221', R_IC_NOW, f1221_08), ('610.5', 610.5e3, f610_08)]:
        _, Mic, Moc = cm08_d15_dyn._mass_at(cm08_d15_dyn._r0_for(r_rec_m, 1.0), r_rec_m, 1.0)
        c_post = (cm08_d15_dyn.M_tot * c_pre - Mic * c_s) / Moc
        x_post = c_to_x(c_post)
        ri_arr = np.linspace(0.0, r_rec_m, 81)
        dEL = np.zeros_like(ri_arr)
        dEg = np.zeros_like(ri_arr)
        for j, rv in enumerate(ri_arr):
            rhoj, _, psij, _ = cm08_d15_dyn._hydro(rv, 1.0)
            _, Mj, Moj = cm08_d15_dyn._mass_at(cm08_d15_dyn._r0_for(rv, 1.0), rv, 1.0)
            rho_b = RHO_IC_D15[0] + RHO_IC_D15[2] * (rv / 1.0e3)**2
            dEL[j] = 4.0 * PI * rv**2 * rho_b * L_Jkg
            mask = cm08_d15_dyn.r >= rv
            psi_b = np.interp(rv, cm08_d15_dyn.r, psij)
            I_oc = np.trapezoid(4.0 * PI * cm08_d15_dyn.r[mask]**2 * rhoj[mask] * psij[mask], cm08_d15_dyn.r[mask]) - Moj * psi_b
            cj = (cm08_d15_dyn.M_tot * c_pre - Mj * c_s) / Moj
            Cc = 4.0 * PI * rv**2 * rho_b * (cj - c_s) / Moj
            dEg[j] = alpha_c * Cc * I_oc
        dT_Lg = (np.trapezoid(dEL, ri_arr) + np.trapezoid(dEg, ri_arr)) / cm08_d15_dyn.C_cen
        P_r_GPa = np.interp(r_rec_m, cm08_d15_dyn.ri_tab, cm08_d15_dyn.P_icb_tab) / 1.0e9
        P_r_liq = np.interp(r_rec_m, cm08_d15_dyn.r, cm08_d15_dyn.P_liq) / 1.0e9
        Tm_post_r = Tm_icb + dTm_dP * (P_r_GPa - P_now_1221) + dTm_dx * (x_post - x_now)
        Tm_pre_r_eta0 = Tm_icb + dTm_dP * (P_r_liq - P_now_1221) + dTm_dx * (x_pre - x_now)
        Tm_pre_0 = Tm_icb + dTm_dP * (P_liq_0 - P_now_1221) + dTm_dx * (x_pre - x_now)
        dT_ad_eta1 = (Tm_pre_0 - Tm_post_r / f_r) + dT_Lg
        dT_ad_eta0 = Tm_pre_0 - Tm_pre_r_eta0 / f_r
        dT_iso_eta1 = (Tm_pre_0 - Tm_post_r) + dT_Lg
        out[tag] = (dT_ad_eta1, dT_ad_eta0, dT_iso_eta1, dT_Lg)
    return out

sinmyo = eval_linear_alloy_ceiling(5450.0, 323.0 / 30.0, -4500.0, 0.13, 65.0, ALPHA_C_O, A_O, L_FIXED)
feC10_L75 = eval_linear_alloy_ceiling(5000.0, 338.0 / 30.0, -13000.0, 0.10, 4.0, ALPHA_C_C, A_C, L_FIXED)
feC10_LTm = eval_linear_alloy_ceiling(5000.0, 338.0 / 30.0, -13000.0, 0.10, 4.0, ALPHA_C_C, A_C, 5000.0 * 1.15 * KB * NA * 1000.0 / A_FE)
feC15_L75 = eval_linear_alloy_ceiling(4350.0, 338.0 / 30.0, -13000.0, 0.15, 4.0, ALPHA_C_C, A_C, L_FIXED)
feH_mita = eval_linear_alloy_ceiling(4700.0, 8.8, -1440.0 * (1.008 / 55.845 * 100.0), 0.10, 1.0, 0.0, 1.008, L_FIXED)

print(f"  {'Alloy / Melting Curve':38s} | {'Ad(1221,e=1)':>12s} | {'Ad(1221,e=0)':>12s} | {'Iso(1221,e=1)':>13s} | {'Ad(610.5,e=1)':>13s} | {'dT_L+g':>7s}")
for nm, res in [
    ('Sinmyo (2019) + 13 mol% O (L=0.75)', sinmyo),
    ('Fe0.90C0.10 (Wilson 2025b, L=0.75)', feC10_L75),
    ('Fe0.90C0.10 (Wilson 2025b, L=Tm*dS)', feC10_LTm),
    ('Fe0.85C0.15 (extrap, L=0.75)', feC15_L75),
    ('Fe-FeH eutectic (Mita 2024, D_H=1)', feH_mita),
]:
    print(f"  {nm:38s} | {res['1221'][0]:10.1f} K | {res['1221'][1]:10.1f} K | {res['1221'][2]:11.1f} K | {res['610.5'][0]:11.1f} K | {res['1221'][3]:+6.1f}K")

assert feC10_LTm['1221'][0] < 325.0 and feC10_LTm['1221'][1] < 210.0

# ==============================================================================
# SECTION 3: PILLAR 2 — EXACT FUBINI-CNT 2D SPHERICAL+TEMPORAL NUCLEATION AUDIT
# ==============================================================================
print("\n================================================================================")
print("SECTION 3: PILLAR 2 — EXACT FUBINI-CNT AUDIT OF WILSON (2025b) & ZHAI (2026)")
print("================================================================================")

# Wilson et al. (2025b, Nat. Commun. 16, 7685; Author Correction Eqs. 7-16) Table 1:
WILSON25_T1 = [
    ('Fe0.95C0.05', 6.48e-23, 1.35e10, 2.0e9, 1.0e-6, 5.0e-7, 1.005, 0.010, 5866.0, 580.0, 97.0, 71.0),
    ('Fe0.90C0.10', 1.51e-22, 1.55e10, 2.5e9, 1.0e-6, 5.0e-7, 1.005, 0.004, 5338.0, 481.0, 95.0, 67.0),
]
I_WILSON_BOX = 3.1e34  # s m^3


def tau_w_cnt(dT, tau0, hf, hc, gamma, Tm):
    T = Tm - dT
    gsl = hf * (dT / Tm) * (1.0 - hc * dT)
    dG = (16.0 * PI / 3.0) * gamma**3 / (gsl**2)
    expo = dG / (KB * T)
    return np.inf if expo > 700.0 else tau0 * np.exp(expo)


def expected_nuclei_fubini(dT_peak, R_cool_K_Gyr, Delta_beta, tau0, hf, hc, gamma, Tm, r_cap=R_IC_NOW):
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


for name, tau0, hf, dhf, hc, dhc, gam, dgam, Tm, pub, pub_p, pub_m in WILSON25_T1:
    dT_box = brentq(lambda x: np.log10(tau_w_cnt(x, tau0, hf, hc, gam, Tm)) - np.log10(I_WILSON_BOX), 100.0, 1500.0)
    dT_hf_lo = brentq(lambda x: np.log10(tau_w_cnt(x, tau0, hf + dhf, hc, gam, Tm)) - np.log10(I_WILSON_BOX), 100.0, 1500.0)
    dT_hf_hi = brentq(lambda x: np.log10(tau_w_cnt(x, tau0, hf - dhf, hc, gam, Tm)) - np.log10(I_WILSON_BOX), 100.0, 1500.0)
    assert abs(dT_box - pub) < 1.5
    print(f"Boxcar CNT reproduction ({name}): {dT_box:.1f} (+{dT_hf_hi-dT_box:.1f}/-{dT_box-dT_hf_lo:.1f}) K [lo={dT_hf_lo:.1f} K] | Published: {pub:.0f} (+{pub_p:.0f}/-{pub_m:.0f}) K")

_, tau0_10, hf_10, dhf_10, hc_10, dhc_10, gam_10, dgam_10, Tm_10, _, _, _ = WILSON25_T1[1]
dP_liq_ic = (cm08_d15_dyn.P_liq[0] - np.interp(R_IC_NOW, cm08_d15_dyn.r, cm08_d15_dyn.P_liq)) / 1.0e9
dTm_ic_feC = (338.0 / 30.0) * dP_liq_ic
dTa_ic_feC = 5000.0 * (1.0 / f1221_08 - 1.0)
beta_ad_feC = (dTm_ic_feC - dTa_ic_feC) / (R_IC_NOW**2)
beta_iso_feC = dTm_ic_feC / (R_IC_NOW**2)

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
assert fub_rel_err < 1.0e-12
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

dT_feC10_ad_lo = cnt_results[('Adiabatic', 100.0, 2)][1]
dT_feC10_iso_lo = cnt_results[('Isothermal', 100.0, 2)][1]
assert dT_feC10_ad_lo > 420.0 and dT_feC10_iso_lo > 420.0
tau_frac_iso_feC = max(0.0, 1.0 - dT_feC10_iso_lo / feC10_LTm['1221'][2])
print(f"\nSelf-consistency audit (even at optimistic eta=1 end-member; eta<1 only increases deficit):")
print(f"  Fe0.90C0.10 adiabatic ceiling (1221 km): {feC10_L75['1221'][0]:.1f}..{feC10_LTm['1221'][0]:.1f} K (eta=1) / {feC10_LTm['1221'][1]:.1f} K (eta=0) vs 1-sig 2D CNT {dT_feC10_ad_lo:.1f} K (deficit >= {dT_feC10_ad_lo - feC10_LTm['1221'][0]:.1f} K)")
print(f"  Fe0.90C0.10 half-radius (610.5 km, eta=1): {feC10_L75['610.5'][0]:.1f}..{feC10_LTm['610.5'][0]:.1f} K (ad) / {feC10_L75['610.5'][2]:.1f}..{feC10_LTm['610.5'][2]:.1f} K (iso)")
print(f"  Fe0.90C0.10 extreme isothermal ceiling (1221 km, eta=1): {feC10_LTm['1221'][2]:.1f} K -> reaching {dT_feC10_iso_lo:.1f} K forces tau_IC/tau_IC(0) <= {tau_frac_iso_feC:.3f} (<= {tau_frac_iso_feC*700:.0f} Ma)")
print(f"  Zhai et al. (2026) Fe80Ni20 bcc (~250 K): exceeds dynP adiabatic ceilings (D15: {rec_results[('d15','Tm_dS','drho=0.6')]['dynP']:.1f}..{rec_results[('d15','Tm_dS','drho=1.0')]['dynP']:.1f} K; Leeds L=750: {rec_results[('leeds','fixed','drho=0.6')]['dynP']:.1f}..{rec_results[('leeds','fixed','drho=1.0')]['dynP']:.1f} K)")

# ==============================================================================
# SECTION 4: PILLAR 3 — AGE-CONDITIONAL GRONWALL & WIEDEMANN-FRANZ BOUNDS
# ==============================================================================
print("\n================================================================================")
print("SECTION 4: PILLAR 3 — AGE-CONDITIONAL GRONWALL & BERNOULLI BOUNDS + k_crit")
print("================================================================================")

S0 = cm08_d15_dyn.S0
C_cmb = cm08_d15_dyn.C_cmb
R0 = cm08_d15_dyn.R0
I_rhopsi = cm08_d15_dyn.I_rhopsi_abs
To_now_08 = rec_results[('d15', 'Tm_dS', 'drho=0.8')]['Tcmb_now']
To_nuc_08 = cm08_d15_dyn.Tm_at_P(cm08_d15_dyn.P_liq[0], cm08_d15_dyn.cO_pre, cm08_d15_dyn.cSi_pre) * cm08_d15_dyn.f_cmb
print(f"All-liquid structural constants (Davies 2015 drho=0.8):")
print(f"  S0 = {S0:.4e} J/K | C_cmb = {C_cmb:.4e} J/K | R0 = {R0:.5f} | int|psi|rho dV = {I_rhopsi:.4e} J")
print(f"  Ek/k_CMB = {cm08_d15_dyn.Ek_unif_per_k/1e6:.4f} (uniform k) / {cm08_d15_dyn.Ek_rad_per_k/1e6:.4f} (Davies radial k) MW/K per (W/m/K)")
print(f"  To_now = {To_now_08:.1f} K | To_nuc(dT=0, dynP) = {To_nuc_08:.1f} K")

print("\nDimensionless exsolution leverage Lambda_ppt = P_ppt / S0 (Si: alpha_ppt=0.87, Wilson 2022):")
for C_ppt in [3.0e-6, 1.0e-5, 2.0e-5]:
    P_ppt = ALPHA_C_SI * C_ppt * I_rhopsi
    print(f"  C_Si = {C_ppt:.1e} K^-1 -> P_ppt = {P_ppt:.4e} J/K -> Lambda_ppt = {P_ppt/S0:.3f}")


def gronwall_const_k(To_pre, tau_ic_Gyr, t_pm_Gyr, k_cmb, Ej_MWK=0.0, Qr0_TW=0.0,
                     C_ppt=0.0, alpha_ppt=ALPHA_C_SI, radial_k=True, Ea_MWK=0.0):
    dt_s = (t_pm_Gyr - tau_ic_Gyr) * SEC_PER_GYR
    tau_s = tau_ic_Gyr * SEC_PER_GYR
    t_s = t_pm_Gyr * SEC_PER_GYR
    Ek = k_cmb * (cm08_d15_dyn.Ek_rad_per_k if radial_k else cm08_d15_dyn.Ek_unif_per_k)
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
    tau_s = tau_ic_Gyr * SEC_PER_GYR
    t_s = t_pm_Gyr * SEC_PER_GYR
    dt_s = t_s - tau_s
    Ek0 = k0_cmb * (cm08_d15_dyn.Ek_rad_per_k if radial_k else cm08_d15_dyn.Ek_unif_per_k)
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


T_g_test = gronwall_const_k(To_nuc_08, 0.6, 3.5, 70.0, Ej_MWK=200.0, Qr0_TW=1.3, C_ppt=1.0e-5)
Ek_t = 70.0 * cm08_d15_dyn.Ek_rad_per_k
S_eff_t = S0 + ALPHA_C_SI * 1.0e-5 * I_rhopsi
sol_g = solve_ivp(
    lambda s, y: [((Ek_t + 200e6) * y[0] - R0 * 1.3e12 * np.exp(LAM_K40 * s)) / S_eff_t],
    [0.6 * SEC_PER_GYR, 3.5 * SEC_PER_GYR], [To_nuc_08], rtol=1e-13, atol=1e-13
)
err_gron = abs(T_g_test - sol_g.y[0, -1]) / T_g_test
assert err_gron < 1.0e-12

T_wf_test = bernoulli_wf_k(To_nuc_08, To_now_08, 0.6, 3.5, 70.0, Ej_MWK=200.0, Qr0_TW=0.0)
sol_b = solve_ivp(
    lambda s, y: [(200e6 * y[0] + Ek_t * y[0]**2 / To_now_08) / S0],
    [0.6 * SEC_PER_GYR, 3.5 * SEC_PER_GYR], [To_nuc_08], rtol=1e-13, atol=1e-13
)
err_bern = abs(T_wf_test - sol_b.y[0, -1]) / T_wf_test
assert err_bern < 1.0e-12
print(f"\nAnalytical vs RK45 verification: Gronwall rel_err = {err_gron:.2e}, Bernoulli WF rel_err = {err_bern:.2e}")

print(f"\nTable 4A — Pre-ICN mantle-independent lower bounds conditional on tau_IC = 0.6 Ga [drho=0.8, radial k]:")
print(f"  {'Scenario':40s} | {'T_3.5(const k)':>14s} | {'T_3.5(WF k~T)':>13s} | {'T_4.2(const k)':>14s}")
gron_rows = [
    ("k=30,  pure secular, Ej>=0",             30.0,   0.0, 0.0, 0.0),
    ("k=50,  pure secular, Ej>=0",             50.0,   0.0, 0.0, 0.0),
    ("k=50,  pure secular, Ej>=200 MW/K",      50.0, 200.0, 0.0, 0.0),
    ("k=70,  pure secular, Ej>=0",             70.0,   0.0, 0.0, 0.0),
    ("k=70,  pure secular, Ej>=100 MW/K",      70.0, 100.0, 0.0, 0.0),
    ("k=70,  pure secular, Ej>=200 MW/K",      70.0, 200.0, 0.0, 0.0),
    ("k=100, pure secular, Ej>=0",            100.0,   0.0, 0.0, 0.0),
    ("k=100, pure secular, Ej>=200 MW/K",     100.0, 200.0, 0.0, 0.0),
    ("k=70  + 40K(1.3 TW), Ej>=0",             70.0,   0.0, 1.3, 0.0),
    ("k=70  + 40K(1.3 TW), Ej>=200 MW/K",      70.0, 200.0, 1.3, 0.0),
    ("k=100 + 40K(1.3 TW), Ej>=0",            100.0,   0.0, 1.3, 0.0),
    ("k=100 + 40K(1.3 TW), Ej>=200 MW/K",     100.0, 200.0, 1.3, 0.0),
    ("k=70  + SiO2(1e-5), Ej>=0",              70.0,   0.0, 0.0, 1.0e-5),
    ("k=70  + SiO2(1e-5), Ej>=200 MW/K",       70.0, 200.0, 0.0, 1.0e-5),
    ("k=100 + SiO2(1e-5), Ej>=0",             100.0,   0.0, 0.0, 1.0e-5),
    ("k=100 + SiO2(1e-5), Ej>=200 MW/K",      100.0, 200.0, 0.0, 1.0e-5),
    ("k=100 + SiO2(1e-5) + 40K(1.3), Ej>=200",100.0, 200.0, 1.3, 1.0e-5),
    ("k=100 + SiO2(2e-5) + 40K(1.3), Ej>=200",100.0, 200.0, 1.3, 2.0e-5),
]
for lab, kv, ejv, qrv, cpv in gron_rows:
    t35_c = gronwall_const_k(To_nuc_08, 0.6, 3.5, kv, ejv, qrv, cpv, radial_k=True)
    t35_w = bernoulli_wf_k(To_nuc_08, To_now_08, 0.6, 3.5, kv, ejv, qrv, cpv, radial_k=True)
    t42_c = gronwall_const_k(To_nuc_08, 0.6, 4.2, kv, ejv, qrv, cpv, radial_k=True)
    print(f"  {lab:40s} | {t35_c:12.1f} K | {t35_w:11.1f} K | {t42_c:12.1f} K")

print("\nTable 4B — Age-conditional T_CMB(3.5 Ga) lower bounds across tau_IC in [0.5, 1.5] Ga (const k, radial k):")
tau_grid = [0.5, 0.6, 0.8, 1.0, 1.2, 1.5]
hdr_t = " | ".join(f"{t:.1f} Ga" for t in tau_grid)
print(f"  {'Scenario':34s} | {hdr_t} | {'tau*(4500K)':>11s} | {'WF tau*(4500)':>13s}")
age_scenarios = [
    ("k=50,  pure secular, Ej>=0",         50.0,   0.0, 0.0, 0.0),
    ("k=70,  pure secular, Ej>=0",         70.0,   0.0, 0.0, 0.0),
    ("k=70,  pure secular, Ej>=200",       70.0, 200.0, 0.0, 0.0),
    ("k=70  + 40K(1.3 TW), Ej>=0",         70.0,   0.0, 1.3, 0.0),
    ("k=70  + 40K(1.3 TW), Ej>=200",       70.0, 200.0, 1.3, 0.0),
    ("k=100, pure secular, Ej>=0",        100.0,   0.0, 0.0, 0.0),
    ("k=100 + 40K(1.3 TW), Ej>=0",        100.0,   0.0, 1.3, 0.0),
    ("k=100 + 40K(1.3 TW), Ej>=200",      100.0, 200.0, 1.3, 0.0),
    ("k=70  + SiO2(1e-5), Ej>=0",          70.0,   0.0, 0.0, 1.0e-5),
    ("k=100 + SiO2(1e-5), Ej>=200",       100.0, 200.0, 0.0, 1.0e-5),
]
for lab, kv, ejv, qrv, cpv in age_scenarios:
    vals = [gronwall_const_k(To_nuc_08, tv, 3.5, kv, ejv, qrv, cpv, radial_k=True) for tv in tau_grid]
    f_c = lambda tv: gronwall_const_k(To_nuc_08, tv, 3.5, kv, ejv, qrv, cpv, radial_k=True) - 4500.0
    f_w = lambda tv: bernoulli_wf_k(To_nuc_08, To_now_08, tv, 3.5, kv, ejv, qrv, cpv, radial_k=True) - 4500.0
    tc_str = f"{brentq(f_c, 0.0, 3.4):.2f} Ga" if f_c(0.0) > 0 and f_c(3.4) < 0 else ("<0.0 Ga" if f_c(0.0) <= 0 else ">3.4 Ga")
    tw_str = f"{brentq(f_w, 0.0, 3.4):.2f} Ga" if f_w(0.0) > 0 and f_w(3.4) < 0 else ("<0.0 Ga" if f_w(0.0) <= 0 else ">3.4 Ga")
    row_s = " | ".join(f"{v:6.1f}" for v in vals)
    print(f"  {lab:34s} | {row_s} | {tc_str:>11s} | {tw_str:>13s}")

t_r3_06 = gronwall_const_k(To_nuc_08, 0.6, 3.5, 70.0, 0.0, 1.3, 0.0, radial_k=True)
t_r3_10 = gronwall_const_k(To_nuc_08, 1.0, 3.5, 70.0, 0.0, 1.3, 0.0, radial_k=True)
t_r3_15 = gronwall_const_k(To_nuc_08, 1.5, 3.5, 70.0, 0.0, 1.3, 0.0, radial_k=True)
assert abs(t_r3_06 - 4580.3) < 0.5 and abs(t_r3_10 - 4499.4) < 0.5 and abs(t_r3_15 - 4406.6) < 0.5

Q_bar_post = 9.2e12
E_tot_crit = (S0 / C_cmb) * (Q_bar_post / To_nuc_08)
k_crit_rad = E_tot_crit / cm08_d15_dyn.Ek_rad_per_k
k_crit_unif = E_tot_crit / cm08_d15_dyn.Ek_unif_per_k
dT_max_08 = rec_results[('d15', 'Tm_dS', 'drho=0.8')]['dynP']
tau0_exact = (cm08_d15_dyn.C_cen * dT_max_08 / Q_bar_post) / SEC_PER_GYR
def T35_of_dT(k_val, dT_val):
    return gronwall_const_k(To_nuc_08 - cm08_d15_dyn.f_cmb * dT_val, tau0_exact * (1.0 - dT_val / dT_max_08), 3.5, k_val, radial_k=True)
slope_below = T35_of_dT(k_crit_rad - 10.0, 1.0) - T35_of_dT(k_crit_rad - 10.0, 0.0)
slope_at = T35_of_dT(k_crit_rad, 1.0) - T35_of_dT(k_crit_rad, 0.0)
slope_above = T35_of_dT(k_crit_rad + 10.0, 1.0) - T35_of_dT(k_crit_rad + 10.0, 0.0)
assert slope_below < 0.0 and abs(slope_at) < 0.05 and slope_above > 0.0
To_nuc_lds08 = cm08_lds_p.Tm_at_P(cm08_lds_p.P_liq[0], cm08_lds_p.cO_pre, cm08_lds_p.cSi_pre) * cm08_lds_p.f_cmb
E_crit_lds = (cm08_lds_p.S0 / cm08_lds_p.C_cmb) * (Q_bar_post / To_nuc_lds08)
k_crit_lds = E_crit_lds / cm08_lds_p.Ek_unif_per_k
print(f"\nCritical Conductivity Theorem (Q_cmb_post = 9.2 TW, drho=0.8, pure secular, Ej=0):")
print(f"  Davies (2015): E_tot,crit = {E_tot_crit/1e6:.2f} MW/K -> k_crit = {k_crit_rad:.2f} (radial k) / {k_crit_unif:.2f} W/m/K (uniform k)")
print(f"  Leeds  (2025): E_tot,crit = {E_crit_lds/1e6:.2f} MW/K -> k_crit = {k_crit_lds:.2f} W/m/K (uniform k)")
print(f"  dT_3.5^min/d(dT) check: at k_crit-10: {slope_below:+.3f}, at k_crit: {slope_at:+.4f}, at k_crit+10: {slope_above:+.3f}")

# ==============================================================================
# SECTION 5: PILLAR 4 — COUPLED DB14 EVOLUTION (UNIFIED GROWTH-LAW COMPARISON)
# ==============================================================================
print("\n================================================================================")
print("SECTION 5: PILLAR 4 — COUPLED DB14 EVOLUTION (UNIFIED GROWTH LAW & ISOLATION)")
print("================================================================================")


def make_mantle_consts(g_m):
    eta_u = np.exp(-(R_SURF - R_AV) * ALPHA_M * g_m / CP_M)
    eta_l = np.exp(-(R_CMB - R_AV) * ALPHA_M * g_m / CP_M)
    c_u = 4.0 * PI * R_SURF**2 * K_UM * (ALPHA_M * g_m / (KAPPA_M * RAC))**(1.0 / 3.0)
    c_l = 4.0 * PI * R_CMB**2 * K_LM * (ALPHA_M * g_m / (KAPPA_M * RAC))**(1.0 / 3.0)
    Ta_u = 2320.0 * eta_u
    du = 4.0 * PI * R_SURF**2 * K_UM * (Ta_u - T_SURF) / 38.0e12
    nu_u = (du**3) * ALPHA_M * g_m * (Ta_u - T_SURF) / (KAPPA_M * RAC)
    vref = nu_u * 10.0 / np.exp(AV_M / (RG * 2320.0))
    return eta_u, eta_l, c_u, c_l, vref


MAN_D15 = make_mantle_consts(9.8)
MAN_LDS = make_mantle_consts(10.0)


def run_coupled(cm, T_cmb_init, f_visco, delta_T=0.0, rec_mode='recalescence',
                growth_law='eq', Qr0_m_TW=13.0, Trad_m_Gyr=2.30, Qr0_c_TW=0.0,
                C_ppt=0.0, alpha_ppt=ALPHA_C_SI, dt_Myr=5.0, phi=0.0, eta=1.0,
                fate='A', k_cmb_override=None, man_consts=None):
    """Coupled core-mantle forward integration over 4.5 Gyr with explicit growth-law separation.

    growth_law:
      - 'eq':  Unified Equilibrium Growth Law A (Cr_tab & Tc_eq_rev, WITH outer-core
               compositional liquidus depression dT_m/dc != 0).
      - 'pre': Non-Depressing Growth Law B (Cr_pre & Tc_pre_rev, OMITTING dT_m/dc from Cr and
               r_i(T_c), as in Davies 2015 Eq. 3 / Greenwood et al. 2021 Eq. 9 / Leeds default).

    rec_mode:
      - 'recalescence': Fast-phase thermal+solute recalescence (eta in [0, 1], fate='A' or 'B').
                        Works identically under growth_law='eq' or growth_law='pre'.
      - 'no_recalescence_eq':          Unified growth_law='eq', NO thermal recalescence jump
                                       (Tc_post=Tc_pre), fast-phase solute rejected to Tc_eq.
      - 'no_recalescence_stall_clean': Unified growth_law='eq', NO thermal jump, r_init=r_sc on
                                       Tc_pre_stat_r, Cr=0 while Tc > Tc_eq(r_sc).
      - 'no_recalescence_stall_swap':  Unified growth_law='eq', direct swap keeping r_init=r_sc
                                       with active Cr_tab during stall (reproduces reviewer check).
      - 'no_recalescence_pre':         Growth Law B (Cr_pre & Tc_pre_rev), NO thermal jump.
    """
    eta_u, eta_l, c_u, c_l, vref = (MAN_LDS if cm.family == 'leeds' else MAN_D15) if man_consts is None else man_consts
    Tm_man = cm.cfg['Tm_man_init']
    dt = dt_Myr * SEC_PER_MYR
    nsteps = int(round(T_AGE_EARTH / dt))
    T_c = T_cmb_init / cm.f_cmb
    ri = 0.0
    nucleated = False
    t_nuc = None
    r_rec_init = 0.0
    dT_cmb_jump = 0.0
    P0_trig = cm.P_now[0] if cm.P_mode == 'P_now' else cm.P_liq[0]
    T_c_trigger = cm.Tm_at_P(P0_trig, cm.cO_pre, cm.cSi_pre) - delta_T
    k_use = cm.k_cmb if k_cmb_override is None else k_cmb_override
    Ek = k_use * (cm.Ek_rad_per_k if cm.k_radial else cm.Ek_unif_per_k)
    P_ppt = alpha_ppt * C_ppt * cm.I_rhopsi_abs
    Trad_sec = Trad_m_Gyr * SEC_PER_GYR
    inv_MmCpm = 1.0 / (M_MAN * CP_M)
    f_cmb = cm.f_cmb
    inv_f_cmb = 1.0 / f_cmb
    min_Ej_35 = 1.0e99
    T_cmb_35 = np.nan
    E_mush_rem = 0.0
    fg_mush = 0.0
    dTc_offset_B = 0.0

    Cr_tab = cm.Cr_tab
    Cr_pre = cm.Cr_pre_stat
    Tc_eq_tab = cm.Tc_eq_tab
    dEL_tab = cm.dEL_dri_tab
    dEg_tab = cm.dEg_dri_tab
    f_icb_tab = cm.f_icb_tab
    Tc_pre_rev = cm._Tc_pre_rev
    r_rev = cm._r_rev
    Tc_eq_rev = cm._Tc_eq_rev
    ri_rev = cm._ri_rev
    n_ri_m1 = len(Cr_tab) - 1
    n_r_m1 = len(Cr_pre) - 1
    C_cmb = cm.C_cmb
    S0 = cm.S0
    R0 = cm.R0
    use_pre_gl = (growth_law == 'pre') or (rec_mode == 'no_recalescence_pre')
    is_stall_clean = (rec_mode == 'no_recalescence_stall_clean')
    exp_f = np.exp
    Qr0_m_W = Qr0_m_TW * 1.0e12
    Qr0_c_W = Qr0_c_TW * 1.0e12
    AV_over_RG = AV_M / RG
    inv_Trad = 1.0 / Trad_sec
    one_third = 1.0 / 3.0
    four_third = 4.0 / 3.0
    t_1Gyr = 1.0 * SEC_PER_GYR
    half_dt = 0.5 * dt

    for step in range(nsteps):
        t = step * dt
        age_sec = T_AGE_EARTH - t
        T_cmb = T_c * f_cmb
        if abs(t - t_1Gyr) <= half_dt:
            T_cmb_35 = T_cmb

        Ta_u = Tm_man * eta_u
        Ta_l = Tm_man * eta_l
        nu_u = vref * exp_f(AV_over_RG / Tm_man) * 0.1
        nu_l = nu_u * f_visco
        dT_u = Ta_u - T_SURF
        if dT_u < 1.0:
            dT_u = 1.0
        dT_l = T_cmb - Ta_l
        abs_dTl = dT_l if dT_l >= 0.0 else -dT_l
        if abs_dTl < 1.0:
            abs_dTl = 1.0
        Q_surf = c_u * (dT_u ** four_third) * (nu_u ** (-one_third))
        Q_cmb = (c_l if dT_l >= 0.0 else -c_l) * (abs_dTl ** four_third) * (nu_l ** (-one_third))

        Qr_m = Qr0_m_W * exp_f(age_sec * inv_Trad)
        Qr_c = Qr0_c_W * exp_f(LAM_K40 * age_sec) if Qr0_c_W > 0.0 else 0.0
        Er_c = R0 * Qr_c / T_cmb if Qr0_c_W > 0.0 else 0.0

        Qs_t = -C_cmb
        Es_t = -S0 / T_cmb
        Qppt_t = -P_ppt
        Eppt_t = -P_ppt / T_cmb

        if nucleated and ri < 2190.0e3:
            u = ri * 1.0e-4  # ri / 10 km
            iu = int(u)
            if iu >= n_ri_m1:
                iu = n_ri_m1 - 1
                fu = 1.0
            else:
                fu = u - iu
            f_icb = f_icb_tab[iu] + fu * (f_icb_tab[iu + 1] - f_icb_tab[iu])
            if E_mush_rem > 0.0:
                dE_step = (Q_cmb - Qr_c) * dt
                if dE_step < 0.0:
                    dE_step = 0.0
                if dE_step >= E_mush_rem:
                    E_mush_rem = 0.0
                else:
                    E_mush_rem -= dE_step
                dTcmb_dt = 0.0
                T_icb = T_c * f_icb
                Ej = (Q_cmb - Qr_c) * ((1.0 - fg_mush) * (1.0 / T_cmb - 1.0 / T_icb) + fg_mush / T_cmb) + Er_c - Ek
            else:
                if use_pre_gl:
                    ur = ri * 5.0e-4  # ri / 2 km
                    ir = int(ur)
                    if ir >= n_r_m1:
                        ir = n_r_m1 - 1
                        fr = 1.0
                    else:
                        fr = ur - ir
                    Cr = Cr_pre[ir] + fr * (Cr_pre[ir + 1] - Cr_pre[ir])
                elif is_stall_clean and T_c > (Tc_eq_tab[iu] + fu * (Tc_eq_tab[iu + 1] - Tc_eq_tab[iu])):
                    Cr = 0.0
                else:
                    Cr = Cr_tab[iu] + fu * (Cr_tab[iu + 1] - Cr_tab[iu])
                dEL = dEL_tab[iu] + fu * (dEL_tab[iu + 1] - dEL_tab[iu])
                dEg = dEg_tab[iu] + fu * (dEg_tab[iu + 1] - dEg_tab[iu])
                QL_t = dEL * Cr
                Qg_t = dEg * Cr
                T_icb = T_c * f_icb
                EL_t = QL_t * (1.0 / T_cmb - 1.0 / T_icb)
                Eg_t = Qg_t / T_cmb
                dTcmb_dt = (Q_cmb - Qr_c) / (Qs_t + QL_t + Qg_t + Qppt_t)
                Ej = (Es_t + EL_t + Eg_t + Eppt_t) * dTcmb_dt + Er_c - Ek
        else:
            Cr = 0.0
            dTcmb_dt = (Q_cmb - Qr_c) / (Qs_t + Qppt_t)
            Ej = (Es_t + Eppt_t) * dTcmb_dt + Er_c - Ek

        if t >= t_1Gyr and Ej < min_Ej_35:
            min_Ej_35 = Ej

        Tm_man += (Qr_m + Q_cmb - Q_surf) * inv_MmCpm * dt
        T_c += (dTcmb_dt * inv_f_cmb) * dt
        if nucleated:
            if E_mush_rem == 0.0:
                if use_pre_gl:
                    ri_new = float(np.interp(T_c, Tc_pre_rev, r_rev))
                else:
                    ri_new = float(np.interp(T_c - dTc_offset_B, Tc_eq_rev, ri_rev))
                if ri_new > ri:
                    ri = ri_new if ri_new < 2199.0e3 else 2199.0e3
        elif T_c <= T_c_trigger:
            nucleated = True
            t_nuc = t
            T_cmb_before = T_c * f_cmb
            r_rec_init, T_c_after = cm.solve_recalescence(
                T_c, mode=rec_mode, growth_law=('pre' if use_pre_gl else 'eq'), phi=phi, eta=eta
            )
            ri = r_rec_init
            T_c = T_c_after
            dT_cmb_jump = (T_c_after * f_cmb) - T_cmb_before
            if (rec_mode == 'recalescence') and (not use_pre_gl) and eta < 1.0 and r_rec_init > 0.0:
                EL_r = float(np.interp(r_rec_init, cm.ri_tab, cm.EL_tab))
                Eg_r = float(np.interp(r_rec_init, cm.ri_tab, cm.Eg_tab))
                Tc_eq_r = float(np.interp(r_rec_init, cm.ri_tab, cm.Tc_eq_tab))
                if fate == 'A':
                    E_tot_to_eq = (1.0 - phi) * (EL_r + Eg_r) - cm.C_cen * (Tc_eq_r - (T_cmb_before * inv_f_cmb))
                    E_mush_rem = E_tot_to_eq if E_tot_to_eq > 0.0 else 0.0
                    fg_mush = Eg_r / (EL_r + Eg_r) if (EL_r + Eg_r) > 0.0 else 0.0
                    T_c = Tc_eq_r
                else:
                    dTc_offset_B = T_c_after - Tc_eq_r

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


def find_feasible_window(cm, delta_T, rec_mode='recalescence', growth_law='eq',
                         Ej_min=0.0, Qr0_c_TW=0.0, C_ppt=0.0,
                         Qr0_m_TW=13.0, Trad_m_Gyr=2.30, fv_lo=1.0, fv_hi=20.0,
                         T_init_cap=7000.0, phi=0.0, eta=1.0, fate='A',
                         k_cmb_override=None, dt_Myr=5.0, return_both=False):
    """Exact monotonicity-based root-finder along ri=1221 km manifold, rejecting discontinuous
    last-step overshoots (r_rec_km > 1222.0 or |ri_km - 1221.0| > 6.0)."""
    kw = dict(delta_T=delta_T, rec_mode=rec_mode, growth_law=growth_law,
              Qr0_m_TW=Qr0_m_TW, Trad_m_Gyr=Trad_m_Gyr,
              Qr0_c_TW=Qr0_c_TW, C_ppt=C_ppt, phi=phi, eta=eta, fate=fate,
              k_cmb_override=k_cmb_override, dt_Myr=dt_Myr)

    def eval_on_manifold(fv):
        r_lo = run_coupled(cm, 3500.0, fv, **kw)['ri_km'] - 1221.0
        r_hi = run_coupled(cm, T_init_cap, fv, **kw)['ri_km'] - 1221.0
        if not (r_lo >= 0.0 and r_hi <= 0.0):
            return None
        T0 = brentq(lambda T: run_coupled(cm, T, fv, **kw)['ri_km'] - 1221.0, 3500.0, T_init_cap, xtol=1.0)
        res = run_coupled(cm, T0, fv, **kw)
        if abs(res['ri_km'] - 1221.0) > 6.0 or res['r_rec_km'] > 1222.0:
            return None
        res['fv'] = fv
        res['T_init'] = T0
        return res

    def mantle_ok(r):
        return r is not None and 2270.0 <= r['Tm_now'] <= 2370.0 and 36.0 <= r['Q_surf_TW'] <= 40.0

    f7_lo = run_coupled(cm, T_init_cap, fv_lo, **kw)['ri_km'] - 1221.0
    f7_hi = run_coupled(cm, T_init_cap, fv_hi, **kw)['ri_km'] - 1221.0
    if f7_lo <= 0.0:
        fv_min = fv_lo
    elif f7_hi > 0.0:
        return (None, None) if return_both else None
    else:
        fv_min = brentq(lambda fv: run_coupled(cm, T_init_cap, fv, **kw)['ri_km'] - 1221.0, fv_lo, fv_hi, xtol=1e-3) + 1e-3
        while fv_min < fv_hi and run_coupled(cm, T_init_cap, fv_min, **kw)['ri_km'] > 1221.0:
            fv_min += 5e-3

    r_min = eval_on_manifold(fv_min)
    if r_min is None or r_min['min_Ej_35_MWK'] < Ej_min:
        return (None, None) if return_both else None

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

    r_best_hi = None
    if mantle_ok(r_ej):
        r_best_hi = r_ej
    elif r_ej['Q_surf_TW'] < 36.0 or r_ej['Tm_now'] < 2270.0:
        lo, hi = fv_min, a_ej
        best = r_min if mantle_ok(r_min) else None
        for _ in range(9):
            m = 0.5 * (lo + hi)
            rm = eval_on_manifold(m)
            if rm is None or rm['Q_surf_TW'] < 36.0 or rm['Tm_now'] < 2270.0:
                hi = m
            elif rm['Q_surf_TW'] > 40.0 or rm['Tm_now'] > 2370.0:
                lo = m
            else:
                best = rm
                lo = m
        r_best_hi = best

    if not return_both:
        return r_best_hi
    if r_best_hi is None:
        return None, None
    r_best_lo = r_min if mantle_ok(r_min) else r_best_hi
    if not mantle_ok(r_min) and (r_min['Q_surf_TW'] > 40.0 or r_min['Tm_now'] > 2370.0):
        lo, hi = fv_min, r_best_hi['fv']
        best_l = r_best_hi
        for _ in range(8):
            m = 0.5 * (lo + hi)
            rm = eval_on_manifold(m)
            if rm is not None and mantle_ok(rm):
                best_l = rm
                hi = m
            else:
                lo = m
        r_best_lo = best_l
    return r_best_lo, r_best_hi


def fmt_rng(pair):
    if pair is None or pair[0] is None:
        return "   INFEASIBLE   "
    t0, t1 = pair[0]['tau_ic_Ma'], pair[1]['tau_ic_Ma']
    return f"{min(t0, t1):4.0f} - {max(t0, t1):4.0f} Ma"


# ------------------------------------------------------------------------------
# Table 5A: UNIFIED Equilibrium Growth Law A (Cr_tab & Tc_eq_rev) on Reconciled Leeds
# ------------------------------------------------------------------------------
print("Table 5A — UNIFIED Equilibrium Growth Law A (Cr_tab & Tc_eq_rev, dTm/dc != 0) on Reconciled Leeds")
print("  (k=70, L=750, P_liq, Trad=2.50 Gyr, Qr0_m=15 TW): pure recalescence vs. no-recalescence comparison")
print(f"  {'Comp':8s} | {'dT':>3s} | {'rec(eta=1)':>16s} | {'no-rec(comp-eq)':>16s} | {'no-rec(stall-cl)':>16s} | {'no-rec(FateB e=0)':>17s} | {'r_rec/r_eq/r_sc (km)':>21s}")

lds_unified = {}
for ck, cm_l in [('drho=0.6', cm06_lds_p), ('drho=0.8', cm08_lds_p), ('drho=1.0', cm10_lds_p)]:
    dT_list = [0, 40, 50, 60, 77] if ck == 'drho=0.6' else [0, 40, 50, 60]
    for dT in dT_list:
        p_rec = find_feasible_window(cm_l, float(dT), 'recalescence', 'eq', Qr0_m_TW=15.0, Trad_m_Gyr=2.50, eta=1.0, k_cmb_override=70.0, return_both=True)
        p_neq = find_feasible_window(cm_l, float(dT), 'no_recalescence_eq', 'eq', Qr0_m_TW=15.0, Trad_m_Gyr=2.50, k_cmb_override=70.0, return_both=True)
        p_nst = find_feasible_window(cm_l, float(dT), 'no_recalescence_stall_clean', 'eq', Qr0_m_TW=15.0, Trad_m_Gyr=2.50, k_cmb_override=70.0, return_both=True)
        p_nf0 = find_feasible_window(cm_l, float(dT), 'recalescence', 'eq', Qr0_m_TW=15.0, Trad_m_Gyr=2.50, eta=0.0, fate='B', k_cmb_override=70.0, return_both=True)
        lds_unified[(ck, dT)] = dict(rec=p_rec, neq=p_neq, nst=p_nst, nf0=p_nf0)
        r1 = f"{p_rec[1]['r_rec_km']:5.0f}" if p_rec[1] else "  INF"
        r2 = f"{p_neq[1]['r_rec_km']:5.0f}" if p_neq[1] else "  INF"
        r3 = f"{p_nf0[1]['r_rec_km']:5.0f}" if p_nf0[1] else "  INF"
        print(f"  {ck:8s} | {dT:3d} | {fmt_rng(p_rec):>16s} | {fmt_rng(p_neq):>16s} | {fmt_rng(p_nst):>16s} | {fmt_rng(p_nf0):>17s} | {r1}/{r2}/{r3}")
    # Also verify rec(eta=1) high-dT points (80, 100, 120 K)
    hi_str = []
    for dT in [80, 100, 120]:
        p_hi = find_feasible_window(cm_l, float(dT), 'recalescence', 'eq', Qr0_m_TW=15.0, Trad_m_Gyr=2.50, eta=1.0, k_cmb_override=70.0, return_both=True)
        lds_unified[(ck, dT)] = dict(rec=p_hi)
        hi_str.append(f"{dT}K: {p_hi[0]['tau_ic_Ma']:.0f}-{p_hi[1]['tau_ic_Ma']:.0f} Ma (r={p_hi[1]['r_rec_km']:.0f} km)" if p_hi[0] else f"{dT}K: INF")
    print(f"    [rec(eta=1) high-dT] " + " | ".join(hi_str))

# Reviewer's exact direct-swap check (Cr_tab & Tc_eq_rev with r_init = r_sc, active Cr_tab during stall):
swap_strs = []
for dT in [0, 40, 50, 60]:
    p_sw = find_feasible_window(cm08_lds_p, float(dT), 'no_recalescence_stall_swap', 'eq', Qr0_m_TW=15.0, Trad_m_Gyr=2.50, k_cmb_override=70.0, return_both=True)
    swap_strs.append(f"{dT}K: {p_sw[0]['tau_ic_Ma']:.0f}-{p_sw[1]['tau_ic_Ma']:.0f} Ma")
    if dT == 60:
        assert 425.0 <= p_sw[0]['tau_ic_Ma'] <= 445.0 and 480.0 <= p_sw[1]['tau_ic_Ma'] <= 500.0
print("  [Reviewer direct-swap check, drho=0.8 (Cr_tab/Tc_eq + r_sc): " + " | ".join(swap_strs) + "]")

# Strict 0 K unity assertions under Growth Law A (both 5 Myr and 1 Myr step!)
for ck in ['drho=0.6', 'drho=0.8', 'drho=1.0']:
    base_lo = lds_unified[(ck, 0)]['rec'][0]['tau_ic_Ma']
    base_hi = lds_unified[(ck, 0)]['rec'][1]['tau_ic_Ma']
    for kmode in ['neq', 'nst', 'nf0']:
        assert abs(lds_unified[(ck, 0)][kmode][0]['tau_ic_Ma'] - base_lo) <= 5.0
        assert abs(lds_unified[(ck, 0)][kmode][1]['tau_ic_Ma'] - base_hi) <= 5.0
    # Under unified Growth Law A, no-rec(comp-eq) stays strictly > 300 Ma at 40, 50, 60 K for ALL 3 compositions!
    for dT in [40, 50, 60]:
        assert lds_unified[(ck, dT)]['neq'][0]['tau_ic_Ma'] > 300.0, f"{ck} dT={dT} neq unexpectedly <= 300 Ma"

# Exact 1 Myr step unity check at dT = 0 K (drho=0.8) across rec(eta=1) vs no-rec(comp-eq):
_s0 = lds_unified[('drho=0.8', 0)]['rec'][1]
_t0_rec1 = brentq(lambda T: run_coupled(cm08_lds_p, T, _s0['fv'], delta_T=0.0, rec_mode='recalescence', growth_law='eq', Qr0_m_TW=15.0, Trad_m_Gyr=2.50, k_cmb_override=70.0, dt_Myr=1.0)['ri_km'] - 1221.0, _s0['T_init']-50, _s0['T_init']+50, xtol=0.2)
_t0_neq1 = brentq(lambda T: run_coupled(cm08_lds_p, T, _s0['fv'], delta_T=0.0, rec_mode='no_recalescence_eq', growth_law='eq', Qr0_m_TW=15.0, Trad_m_Gyr=2.50, k_cmb_override=70.0, dt_Myr=1.0)['ri_km'] - 1221.0, _s0['T_init']-50, _s0['T_init']+50, xtol=0.2)
_r0_rec1 = run_coupled(cm08_lds_p, _t0_rec1, _s0['fv'], delta_T=0.0, rec_mode='recalescence', growth_law='eq', Qr0_m_TW=15.0, Trad_m_Gyr=2.50, k_cmb_override=70.0, dt_Myr=1.0)
_r0_neq1 = run_coupled(cm08_lds_p, _t0_neq1, _s0['fv'], delta_T=0.0, rec_mode='no_recalescence_eq', growth_law='eq', Qr0_m_TW=15.0, Trad_m_Gyr=2.50, k_cmb_override=70.0, dt_Myr=1.0)
assert abs(_r0_rec1['tau_ic_Ma'] - _r0_neq1['tau_ic_Ma']) <= 1.0
print(f"  [1 Myr unity check at dT=0 K, drho=0.8 (fv={_s0['fv']:.2f}): rec(e=1) = {_r0_rec1['tau_ic_Ma']:.0f} Ma vs no-rec(comp-eq) = {_r0_neq1['tau_ic_Ma']:.0f} Ma (diff = {abs(_r0_rec1['tau_ic_Ma']-_r0_neq1['tau_ic_Ma']):.0f} Myr)]")

# ------------------------------------------------------------------------------
# Table 5A-GL: ISOLATED GROWTH-LAW EFFECT (Growth Law B: Cr_pre & Tc_pre_rev, dTm/dc = 0)
# ------------------------------------------------------------------------------
print("\nTable 5A-GL — Growth-Law Effect Isolated: Non-Depressing Growth Law B (Cr_pre & Tc_pre_rev, dTm/dc = 0)")
print("  Comparing rec_pre(eta=1) vs. no-rec_pre on Growth Law B AND quantifying the 0 K shift vs. Growth Law A:")
print(f"  {'Comp':8s} | {'dT':>3s} | {'rec_pre(eta=1)':>16s} | {'no-rec_pre':>16s} | {'0K shift (B - A)':>18s} | {'r_rec_pre/r_sc (km)':>19s}")

lds_pre = {}
for ck, cm_l in [('drho=0.6', cm06_lds_p), ('drho=0.8', cm08_lds_p), ('drho=1.0', cm10_lds_p)]:
    dT_list = [0, 40, 50, 60, 77] if ck == 'drho=0.6' else [0, 40, 50, 60]
    for dT in dT_list:
        p_rp = find_feasible_window(cm_l, float(dT), 'recalescence', 'pre', Qr0_m_TW=15.0, Trad_m_Gyr=2.50, eta=1.0, k_cmb_override=70.0, return_both=True)
        p_np = find_feasible_window(cm_l, float(dT), 'no_recalescence_pre', 'pre', Qr0_m_TW=15.0, Trad_m_Gyr=2.50, k_cmb_override=70.0, return_both=True)
        lds_pre[(ck, dT)] = dict(rec=p_rp, norec=p_np)
        if dT == 0:
            dlo = p_np[0]['tau_ic_Ma'] - lds_unified[(ck, 0)]['rec'][0]['tau_ic_Ma']
            dhi = p_np[1]['tau_ic_Ma'] - lds_unified[(ck, 0)]['rec'][1]['tau_ic_Ma']
            sh_s = f"{dlo:+.0f} to {dhi:+.0f} Myr"
            assert abs(p_rp[0]['tau_ic_Ma'] - p_np[0]['tau_ic_Ma']) <= 5.0
            assert abs(p_rp[1]['tau_ic_Ma'] - p_np[1]['tau_ic_Ma']) <= 5.0
        else:
            sh_s = "        ---       "
        r1 = f"{p_rp[1]['r_rec_km']:5.0f}" if p_rp[1] else "  INF"
        r2 = f"{p_np[1]['r_rec_km']:5.0f}" if p_np[1] else "  INF"
        print(f"  {ck:8s} | {dT:3d} | {fmt_rng(p_rp):>16s} | {fmt_rng(p_np):>16s} | {sh_s:>18s} | {r1} / {r2}")

# 1 Myr convergence check at dT=50 K for drho=0.8 no-rec_pre
_s50 = lds_pre[('drho=0.8', 50)]['norec'][0]
_T0_50 = brentq(lambda T: run_coupled(cm08_lds_p, T, _s50['fv'], delta_T=50.0, rec_mode='no_recalescence_pre', growth_law='pre',
                                      Qr0_m_TW=15.0, Trad_m_Gyr=2.50, k_cmb_override=70.0, dt_Myr=1.0)['ri_km'] - 1221.0,
                _s50['T_init'] - 100.0, _s50['T_init'] + 100.0, xtol=0.5)
_r50_1m = run_coupled(cm08_lds_p, _T0_50, _s50['fv'], delta_T=50.0, rec_mode='no_recalescence_pre', growth_law='pre',
                      Qr0_m_TW=15.0, Trad_m_Gyr=2.50, k_cmb_override=70.0, dt_Myr=1.0)
print(f"  [1 Myr check, drho=0.8 no-rec_pre at dT=50 K: tau_IC = {_r50_1m['tau_ic_Ma']:.0f} Ma, r_sc = {_r50_1m['r_rec_km']:.1f} km]")
assert _r50_1m['tau_ic_Ma'] < 300.0
assert lds_pre[('drho=0.6', 77)]['norec'][0] is not None

# Clean three-component factor breakdown at drho=0.8, dT=60 K:
_rec60 = lds_unified[('drho=0.8', 60)]['rec']
_neq60 = lds_unified[('drho=0.8', 60)]['neq']
_nf060 = lds_unified[('drho=0.8', 60)]['nf0']
_rp60  = lds_pre[('drho=0.8', 60)]['rec']
_np60  = lds_pre[('drho=0.8', 60)]['norec']
print(f"\n  Factor decomposition at drho=0.8, dT=60 K (from rec(e=1) {_rec60[0]['tau_ic_Ma']:.0f}-{_rec60[1]['tau_ic_Ma']:.0f} Ma to no-rec_pre {_np60[0]['tau_ic_Ma']:.0f}-{_np60[1]['tau_ic_Ma']:.0f} Ma):")
print(f"    (1) Omit thermal recalescence only (fixed Growth Law A):  {_rec60[0]['tau_ic_Ma']:.0f}-{_rec60[1]['tau_ic_Ma']:.0f} -> {_neq60[0]['tau_ic_Ma']:.0f}-{_neq60[1]['tau_ic_Ma']:.0f} Ma  ({_neq60[0]['tau_ic_Ma']-_rec60[0]['tau_ic_Ma']:+.0f} to {_neq60[1]['tau_ic_Ma']-_rec60[1]['tau_ic_Ma']:+.0f} Myr; stays >300 Ma)")
print(f"    (2) Also omit fast-phase solute export (Fate B, eta=0):   {_neq60[0]['tau_ic_Ma']:.0f}-{_neq60[1]['tau_ic_Ma']:.0f} -> {_nf060[0]['tau_ic_Ma']:.0f}-{_nf060[1]['tau_ic_Ma']:.0f} Ma  ({_nf060[0]['tau_ic_Ma']-_neq60[0]['tau_ic_Ma']:+.0f} to {_nf060[1]['tau_ic_Ma']-_neq60[1]['tau_ic_Ma']:+.0f} Myr; crosses <300 Ma at 60 K)")
_d3_a = _np60[0]['tau_ic_Ma'] - _nf060[0]['tau_ic_Ma']
_d3_b = _np60[1]['tau_ic_Ma'] - _nf060[1]['tau_ic_Ma']
_d3_lo, _d3_hi = (min(_d3_a, _d3_b), max(_d3_a, _d3_b)) if abs(_d3_a) <= abs(_d3_b) else (_d3_b, _d3_a)
print(f"    (3) Also switch Growth Law A -> B (omit dTm/dc in Cr):    {_nf060[0]['tau_ic_Ma']:.0f}-{_nf060[1]['tau_ic_Ma']:.0f} -> {_np60[0]['tau_ic_Ma']:.0f}-{_np60[1]['tau_ic_Ma']:.0f} Ma  ({_d3_b:+.0f} to {_d3_a:+.0f} Myr; or {_rp60[0]['tau_ic_Ma']-_rec60[0]['tau_ic_Ma']:+.0f} to {_rp60[1]['tau_ic_Ma']-_rec60[1]['tau_ic_Ma']:+.0f} Myr with rec)")

# ------------------------------------------------------------------------------
# Table 5B: Incomplete Redistribution eta in [0, 1] (Fate A vs Fate B, ALL on Unified Growth Law A)
# ------------------------------------------------------------------------------
print("\nTable 5B — Coupled Reconciled Leeds (drho=0.8, k=70, L=750, P_liq, UNIFIED Growth Law A) across eta:")
print(f"  {'eta':>4s} | {'dT=50K FateA tau':>16s} | {'dT=50K FateB tau':>16s} | {'dT=60K FateA tau':>16s} | {'dT=60K FateB tau':>16s} | {'r_rapid(60K)':>12s}")
for eta in [0.00, 0.25, 0.50, 0.75, 1.00]:
    if eta == 1.00:
        r50A = r50B = lds_unified[('drho=0.8', 50)]['rec']
        r60A = r60B = lds_unified[('drho=0.8', 60)]['rec']
    elif eta == 0.00:
        r50A = find_feasible_window(cm08_lds_p, 50.0, 'recalescence', 'eq', Qr0_m_TW=15.0, Trad_m_Gyr=2.50, eta=0.0, fate='A', k_cmb_override=70.0, return_both=True)
        r50B = lds_unified[('drho=0.8', 50)]['nf0']
        r60A = find_feasible_window(cm08_lds_p, 60.0, 'recalescence', 'eq', Qr0_m_TW=15.0, Trad_m_Gyr=2.50, eta=0.0, fate='A', k_cmb_override=70.0, return_both=True)
        r60B = lds_unified[('drho=0.8', 60)]['nf0']
    else:
        r50A = find_feasible_window(cm08_lds_p, 50.0, 'recalescence', 'eq', Qr0_m_TW=15.0, Trad_m_Gyr=2.50, eta=eta, fate='A', k_cmb_override=70.0, return_both=True)
        r50B = find_feasible_window(cm08_lds_p, 50.0, 'recalescence', 'eq', Qr0_m_TW=15.0, Trad_m_Gyr=2.50, eta=eta, fate='B', k_cmb_override=70.0, return_both=True)
        r60A = find_feasible_window(cm08_lds_p, 60.0, 'recalescence', 'eq', Qr0_m_TW=15.0, Trad_m_Gyr=2.50, eta=eta, fate='A', k_cmb_override=70.0, return_both=True)
        r60B = find_feasible_window(cm08_lds_p, 60.0, 'recalescence', 'eq', Qr0_m_TW=15.0, Trad_m_Gyr=2.50, eta=eta, fate='B', k_cmb_override=70.0, return_both=True)
    rr60 = f"{r60A[1]['r_rec_km']:8.1f} km" if r60A[1] else "  >1221 km"
    print(f"  {eta:4.2f} | {fmt_rng(r50A):>16s} | {fmt_rng(r50B):>16s} | {fmt_rng(r60A):>16s} | {fmt_rng(r60B):>16s} | {rr60:>12s}")

# ------------------------------------------------------------------------------
# Table 5C: Davies (2015) coupled DB14 baseline (UNIFIED Growth Law A + separate Growth Law B shift)
# ------------------------------------------------------------------------------
print("\nTable 5C — Davies (2015) coupled DB14 baseline (drho=0.8, k=70, L=Tm*dS, Trad=2.30 Gyr, Qr0_m=13 TW):")
print("  UNIFIED Growth Law A (Cr_tab & Tc_eq_rev) across statP and dynP (all modes agree at dT = 0 K):")
cm08_d15_stat = CoreModel('drho=0.8', family='d15', k_cmb=70.0, L_mode='Tm_dS', P_mode='P_now')
print(f"  {'Model (Growth Law A)':25s} | {'dT(K)':>5s} | {'fv':>5s} | {'T0(K)':>5s} | {'T3.5(K)':>7s} | {'r_rec(km)':>9s} | {'tau(Ma)':>7s} | {'Qcmb':>5s} | {'dTjmp':>6s}")
d15_coupled = {}
for label, cm_u, mode, eta_v, fate_v, dTs in [
    ("D15 statP rec(e=1)",       cm08_d15_stat, 'recalescence',       1.0, 'A', [0, 20, 40, 50, 60, 80, 100, 120, 140]),
    ("D15 statP no-rec(comp-eq)",cm08_d15_stat, 'no_recalescence_eq', 1.0, 'A', [0, 20, 40, 50, 60]),
    ("D15 statP no-rec(FateB0)", cm08_d15_stat, 'recalescence',       0.0, 'B', [0, 20, 40, 50, 60]),
    ("D15 dynP  rec(e=1)",       cm08_d15_dyn,  'recalescence',       1.0, 'A', [0, 20, 40, 55, 60, 80, 100, 120]),
    ("D15 dynP  no-rec(comp-eq)",cm08_d15_dyn,  'no_recalescence_eq', 1.0, 'A', [0, 20, 40, 50, 60]),
    ("D15 dynP  no-rec(FateB0)", cm08_d15_dyn,  'recalescence',       0.0, 'B', [0, 20, 40, 50]),
]:
    for dT in dTs:
        s = find_feasible_window(cm_u, float(dT), mode, 'eq', eta=eta_v, fate=fate_v, k_cmb_override=70.0)
        d15_coupled[(label, dT)] = s
        if s is None:
            print(f"  {label:25s} | {dT:5d} | --- INFEASIBLE (r_init > 1221 km, T_init > 7000 K, or Ej < 0) ---")
        else:
            print(f"  {label:25s} | {dT:5d} | {s['fv']:5.2f} | {s['T_init']:5.0f} | {s['T_cmb_35']:7.0f} | "
                  f"{s['r_rec_km']:9.1f} | {s['tau_ic_Ma']:7.0f} | {s['Q_cmb_TW']:5.2f} | {s['dT_cmb_jump']:+6.1f}")

# Assert exact 0 K agreement on Davies 2015 statP and dynP under unified Growth Law A!
assert abs(d15_coupled[("D15 statP rec(e=1)", 0)]['tau_ic_Ma'] - d15_coupled[("D15 statP no-rec(comp-eq)", 0)]['tau_ic_Ma']) <= 5.0
assert abs(d15_coupled[("D15 statP rec(e=1)", 0)]['tau_ic_Ma'] - d15_coupled[("D15 statP no-rec(FateB0)", 0)]['tau_ic_Ma']) <= 5.0
assert abs(d15_coupled[("D15 dynP  rec(e=1)", 0)]['tau_ic_Ma'] - d15_coupled[("D15 dynP  no-rec(comp-eq)", 0)]['tau_ic_Ma']) <= 5.0
assert abs(d15_coupled[("D15 dynP  rec(e=1)", 0)]['tau_ic_Ma'] - d15_coupled[("D15 dynP  no-rec(FateB0)", 0)]['tau_ic_Ma']) <= 5.0

# Report Growth Law B (Cr_pre/Tc_pre) baseline shift on Davies 2015 separately:
s_d15_st_pre0 = find_feasible_window(cm08_d15_stat, 0.0, 'no_recalescence_pre', 'pre', k_cmb_override=70.0)
s_d15_dy_pre0 = find_feasible_window(cm08_d15_dyn,  0.0, 'no_recalescence_pre', 'pre', k_cmb_override=70.0)
s_d15_st_pre40 = find_feasible_window(cm08_d15_stat, 40.0, 'no_recalescence_pre', 'pre', k_cmb_override=70.0)
s_d15_st_pre50 = find_feasible_window(cm08_d15_stat, 50.0, 'no_recalescence_pre', 'pre', k_cmb_override=70.0)
print(f"  [Separate Growth Law B (Cr_pre/Tc_pre) shift on D15 at dT=0 K: statP {s_d15_st_pre0['tau_ic_Ma']:.0f} Ma ({s_d15_st_pre0['tau_ic_Ma']-d15_coupled[('D15 statP rec(e=1)',0)]['tau_ic_Ma']:+.0f} Myr vs Law A); dynP {s_d15_dy_pre0['tau_ic_Ma']:.0f} Ma ({s_d15_dy_pre0['tau_ic_Ma']-d15_coupled[('D15 dynP  rec(e=1)',0)]['tau_ic_Ma']:+.0f} Myr)]")
_s40p = f"{s_d15_st_pre40['tau_ic_Ma']:.0f} Ma (r={s_d15_st_pre40['r_rec_km']:.1f} km)" if s_d15_st_pre40 else "INFEASIBLE"
_s50p = f"{s_d15_st_pre50['tau_ic_Ma']:.0f} Ma (r={s_d15_st_pre50['r_rec_km']:.1f} km)" if s_d15_st_pre50 else "INFEASIBLE"
print(f"  [D15 statP no-rec_pre (Law B): 40 K -> {_s40p}; 50 K -> {_s50p}]")

def max_coupled_dT(cm_u, mode, lo, hi, Qr0_m=13.0, Trad_m=2.30):
    for _ in range(7):
        mid = 0.5 * (lo + hi)
        if find_feasible_window(cm_u, mid, mode, 'eq', Qr0_m_TW=Qr0_m, Trad_m_Gyr=Trad_m, k_cmb_override=70.0) is not None:
            lo = mid
        else:
            hi = mid
    return lo

dT_cap_d15_stat = max_coupled_dT(cm08_d15_stat, 'recalescence', 120.0, 175.0)
dT_cap_d15_dyn = max_coupled_dT(cm08_d15_dyn, 'recalescence', 100.0, 125.0)
dT_cap_lds_p = max_coupled_dT(cm08_lds_p, 'recalescence', 140.0, 212.0, Qr0_m=15.0, Trad_m=2.50)
print(f"\nDual-Ceiling Summary (drho=0.8, k=70, T_CMB(4.5 Ga) <= 7000 K, eta=1 end-member):")
print(f"  Reconciled Leeds (L=750, P_liq): core ceiling = {rec_results[('leeds','fixed','drho=0.8')]['statP']:.1f} K | coupled dynamo cap = {dT_cap_lds_p:.1f} K")
print(f"  Davies 2015 (L=Tm*dS, statP):    core ceiling = {rec_results[('d15','Tm_dS','drho=0.8')]['statP']:.1f} K | coupled dynamo cap = {dT_cap_d15_stat:.1f} K")
print(f"  Davies 2015 (L=Tm*dS, dynP):     core ceiling = {rec_results[('d15','Tm_dS','drho=0.8')]['dynP']:.1f} K | coupled dynamo cap = {dT_cap_d15_dyn:.1f} K")

# ------------------------------------------------------------------------------
# Table 5D: Exact Joint IMIC (300-750 km) + Age Window Supercooling Intervals
# ------------------------------------------------------------------------------
print("\nTable 5D — Exact supercooling intervals where BOTH seismic IMIC (300-750 km) AND age window hold (drho=0.8, k=70):")
dT300_d15, _, _, _ = cm08_d15_dyn.dT_for_r_rec(300.0e3)
dT750_d15, _, _, _ = cm08_d15_dyn.dT_for_r_rec(750.0e3)
r60_exact_d15, _ = cm08_d15_dyn.solve_recalescence(Tm0_pre_08 - 60.0, mode='recalescence')
def polish_1myr(cm_u, dT_v):
    s5 = find_feasible_window(cm_u, dT_v, 'recalescence', 'eq', k_cmb_override=70.0, dt_Myr=5.0)
    T0_1 = brentq(lambda T: run_coupled(cm_u, T, s5['fv'], delta_T=dT_v, rec_mode='recalescence', growth_law='eq',
                                        k_cmb_override=70.0, dt_Myr=1.0)['ri_km'] - 1221.0,
                  s5['T_init'] - 100.0, s5['T_init'] + 100.0, xtol=0.5)
    return run_coupled(cm_u, T0_1, s5['fv'], delta_T=dT_v, rec_mode='recalescence', growth_law='eq', k_cmb_override=70.0, dt_Myr=1.0)

d15_300 = polish_1myr(cm08_d15_dyn, dT300_d15)
d15_54 = polish_1myr(cm08_d15_dyn, 54.0)
d15_545 = polish_1myr(cm08_d15_dyn, 54.5)
d15_567 = polish_1myr(cm08_d15_dyn, dT750_d15)
d15_60_1m = polish_1myr(cm08_d15_dyn, 60.0)
d15_12 = polish_1myr(cm08_d15_dyn, 12.2)
assert d15_567['r_rec_km'] <= 752.0 and d15_60_1m['r_rec_km'] > 750.0
dT_ediac_lo = 54.0 + (54.5 - 54.0) * (d15_54['tau_ic_Ma'] - 565.0) / max(d15_54['tau_ic_Ma'] - d15_545['tau_ic_Ma'], 0.1)
dT_broad_lo = dT300_d15 + (12.2 - dT300_d15) * (d15_300['tau_ic_Ma'] - 750.0) / max(d15_300['tau_ic_Ma'] - d15_12['tau_ic_Ma'], 1.0)
d15_edlo = polish_1myr(cm08_d15_dyn, dT_ediac_lo)
d15_brlo = polish_1myr(cm08_d15_dyn, dT_broad_lo)
print(f"  Davies 2015 dynP (eta=1, L=Tm*dS):")
print(f"    IMIC 300-750 km exact interval:       dT in [{dT300_d15:4.1f}, {dT750_d15:4.1f}] K  (at 60 K: r_rec = {r60_exact_d15/1e3:.1f} km [1Myr coupled: {d15_60_1m['r_rec_km']:.1f} km] > 750 km -> OUTSIDE IMIC)")
print(f"    Coupled tau_IC (1 Myr step):          dT={dT_ediac_lo:.1f} K -> {d15_edlo['tau_ic_Ma']:.0f} Ma (r={d15_edlo['r_rec_km']:.1f} km); dT={dT750_d15:.1f} K -> {d15_567['tau_ic_Ma']:.0f} Ma (r={d15_567['r_rec_km']:.1f} km); dT=60.0 K -> {d15_60_1m['tau_ic_Ma']:.0f} Ma")
print(f"    Joint IMIC + Ediacaran (530-565 Ma):  dT in [{dT_ediac_lo:4.1f}, {dT750_d15:4.1f}] K (narrow ~{dT750_d15-dT_ediac_lo:.1f} K overlap; 60 K lies OUTSIDE IMIC)")
print(f"    Joint IMIC + broad (450-750 Ma):      dT in [{dT_broad_lo:4.1f}, {dT750_d15:4.1f}] K (at dT={dT_broad_lo:.1f} K: tau={d15_brlo['tau_ic_Ma']:.0f} Ma, r={d15_brlo['r_rec_km']:.1f} km)")
for eta in [0.00, 0.50, 1.00]:
    es = eta_summary[("Reconciled Leeds drho=0.8 (L=750, P_liq)", eta)]
    rA_lo3, rA_hi3 = find_feasible_window(cm08_lds_p, es['dT300'], 'recalescence', 'eq', Qr0_m_TW=15.0, Trad_m_Gyr=2.50, eta=eta, fate='A', k_cmb_override=70.0, return_both=True)
    rA_lo7, rA_hi7 = find_feasible_window(cm08_lds_p, es['dT750'], 'recalescence', 'eq', Qr0_m_TW=15.0, Trad_m_Gyr=2.50, eta=eta, fate='A', k_cmb_override=70.0, return_both=True)
    print(f"  Reconciled Leeds P_liq (eta={eta:4.2f}, L=750, Growth Law A):")
    if eta < 1.00:
        rB_lo3, rB_hi3 = find_feasible_window(cm08_lds_p, es['dT300'], 'recalescence', 'eq', Qr0_m_TW=15.0, Trad_m_Gyr=2.50, eta=eta, fate='B', k_cmb_override=70.0, return_both=True)
        rB_lo7, rB_hi7 = find_feasible_window(cm08_lds_p, es['dT750'], 'recalescence', 'eq', Qr0_m_TW=15.0, Trad_m_Gyr=2.50, eta=eta, fate='B', k_cmb_override=70.0, return_both=True)
        print(f"    IMIC 300-750 km interval:             dT in [{es['dT300']:4.1f}, {es['dT750']:4.1f}] K | FateA tau(300->750): {rA_lo3['tau_ic_Ma']:.0f}-{rA_hi3['tau_ic_Ma']:.0f} -> {rA_lo7['tau_ic_Ma']:.0f}-{rA_hi7['tau_ic_Ma']:.0f} Ma | FateB: {rB_lo3['tau_ic_Ma']:.0f}-{rB_hi3['tau_ic_Ma']:.0f} -> {rB_lo7['tau_ic_Ma']:.0f}-{rB_hi7['tau_ic_Ma']:.0f} Ma")
        if eta == 0.00:
            rn_lo3, rn_hi3 = find_feasible_window(cm08_lds_p, es['dT300'], 'no_recalescence_eq', 'eq', Qr0_m_TW=15.0, Trad_m_Gyr=2.50, k_cmb_override=70.0, return_both=True)
            rn_lo7, rn_hi7 = find_feasible_window(cm08_lds_p, es['dT750'], 'no_recalescence_eq', 'eq', Qr0_m_TW=15.0, Trad_m_Gyr=2.50, k_cmb_override=70.0, return_both=True)
            rp_lo3, rp_hi3 = find_feasible_window(cm08_lds_p, es['dT300'], 'no_recalescence_pre', 'pre', Qr0_m_TW=15.0, Trad_m_Gyr=2.50, k_cmb_override=70.0, return_both=True)
            rp_lo7, rp_hi7 = find_feasible_window(cm08_lds_p, es['dT750'], 'no_recalescence_pre', 'pre', Qr0_m_TW=15.0, Trad_m_Gyr=2.50, k_cmb_override=70.0, return_both=True)
            print(f"      [no-rec(comp-eq, Law A): tau(300->750) = {rn_lo3['tau_ic_Ma']:.0f}-{rn_hi3['tau_ic_Ma']:.0f} -> {rn_lo7['tau_ic_Ma']:.0f}-{rn_hi7['tau_ic_Ma']:.0f} Ma]")
            print(f"      [no-rec_pre (Law B, dTm/dc=0): tau(300->750) = {rp_lo3['tau_ic_Ma']:.0f}-{rp_hi3['tau_ic_Ma']:.0f} -> {rp_lo7['tau_ic_Ma']:.0f}-{rp_hi7['tau_ic_Ma']:.0f} Ma]")
    else:
        print(f"    IMIC 300-750 km interval:             dT in [{es['dT300']:4.1f}, {es['dT750']:4.1f}] K | coupled tau(300->750): {rA_lo3['tau_ic_Ma']:.0f}-{rA_hi3['tau_ic_Ma']:.0f} -> {rA_lo7['tau_ic_Ma']:.0f}-{rA_hi7['tau_ic_Ma']:.0f} Ma")

# ------------------------------------------------------------------------------
# Table 5E: Coupled DB14+D15 power-source feasibility matrix & Table 5F DD23 Fig. 10 audit
# ------------------------------------------------------------------------------
print("\nTable 5E — Coupled DB14+D15 power-source feasibility matrix (drho=0.8, dynP, L=Tm*dS, eta=1, Growth Law A):")
print(f"  {'Scenario':38s} | {'dT=0 (T0 / T3.5 / tau / fv)':30s} | {'dT=55 K (T3.5 / tau / fv)':26s}")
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
    s0 = find_feasible_window(cm08_d15_dyn, 0.0, 'recalescence', 'eq', Ej_min=ejm, Qr0_c_TW=qrc, C_ppt=cppt, k_cmb_override=kv)
    s55 = find_feasible_window(cm08_d15_dyn, 55.0, 'recalescence', 'eq', Ej_min=ejm, Qr0_c_TW=qrc, C_ppt=cppt, k_cmb_override=kv)
    scen_res[lab] = (s0, s55)
    c0 = f"{s0['T_init']:.0f}K / {s0['T_cmb_35']:.0f}K / {s0['tau_ic_Ma']:.0f}Ma / {s0['fv']:.2f}" if s0 else "INFEASIBLE"
    c5 = f"{s55['T_cmb_35']:.0f}K / {s55['tau_ic_Ma']:.0f}Ma / {s55['fv']:.2f}" if s55 else "INFEASIBLE"
    print(f"  {lab:38s} | {c0:30s} | {c5:26s}")

assert scen_res["Pure secular, k=50,  Ej>=0"][1]['T_cmb_35'] <= scen_res["Pure secular, k=50,  Ej>=0"][0]['T_cmb_35'] + 2.0
assert scen_res["Pure secular, k=70,  Ej>=0"][1]['T_cmb_35'] > scen_res["Pure secular, k=70,  Ej>=0"][0]['T_cmb_35'] + 90.0
assert scen_res["Pure secular, k=70,  Ej>=100 MW/K"][0] is None
assert scen_res["Pure secular, k=100, Ej>=0"][0] is None
assert scen_res["k=70 + 40K(1.3 TW), Ej>=100 MW/K"][0] is None
assert scen_res["k=70 + SiO2(1e-5), Ej>=200 MW/K"][1] is not None
assert scen_res["k=100 + SiO2(1e-5), Ej>=0"][1] is not None

print("\nTable 5F — Audit of Driscoll & Davies (2023) Fig. 10 low-Tm hot-core scenario (Tm_cen=5545 K, k=70, Qr_c=0):")
cm08_dd23 = CoreModel('drho=0.8', family='d15', k_cmb=70.0, L_mode='fixed', P_mode='dyn', Tm_shift=-228.0)
for dT_val in [0.0, 20.0, 40.0, 55.0]:
    for ej_val in [0.0, 100.0]:
        s = find_feasible_window(cm08_dd23, dT_val, 'recalescence', 'eq', Ej_min=ej_val, k_cmb_override=70.0)
        st = f"T0={s['T_init']:.0f}K, T3.5={s['T_cmb_35']:.0f}K, tau={s['tau_ic_Ma']:.0f}Ma, fv={s['fv']:.2f}, Tcmb0={s['T_cmb_now']:.0f}K" if s else "INFEASIBLE (T0>7000K)"
        print(f"  DD23 low-Tm (5545K), dT={dT_val:4.1f} K, Ej>={ej_val:5.1f} MW/K: {st}")

elapsed = time.time() - t_global_start
print("\n================================================================================")
print(f"ALL ASSERTIONS PASSED CLEANLY. Total runtime: {elapsed:.2f} s")
print("================================================================================")
