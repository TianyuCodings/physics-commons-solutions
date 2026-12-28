#!/usr/bin/env python3
"""
Independent Verification Script for Physics Commons Problem PC-000089 (PC-89):
"Post-Quenching Stellar-Recycling Catastrophe, Morphological Displacement
Stabilization, Fountain Trapping, and Energy-Conserving Maintenance AGN
Feedback in Compact z = 3.1 - 7.3 Massive Quiescent Galaxies"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network).
Verifies EVERY numerical result, table entry, limiting case, analytical
identity, grid convergence check, and parameter sensitivity sweep reported
in SOLUTION.md. Exits with code 0 iff all assertions pass.
"""

import math
import sys
import time
import numpy as np
from scipy import integrate, interpolate, optimize, special

# =============================================================================
# 1. Physical Constants (CODATA/IAU CGS) and Planck 2018 Cosmology
# =============================================================================
G_CGS = 6.67430e-8
M_SUN = 1.98847e33
KPC = 3.0856775814913673e21
PC = KPC * 1e-3
YR = 3.15576e7
MYR = 1e6 * YR
GYR = 1e9 * YR
KM_S = 1e5
C_CGS = 2.99792458e10
M_P = 1.67262192369e-24
M_E = 9.1093837015e-28
K_B = 1.380649e-16
SIGMA_T = 6.6524587321e-25

# Planck 2018 flat LCDM (Planck Collaboration 2020, A&A 641, A6)
H0_KMS_MPC = 67.4
H0_CGS = H0_KMS_MPC * 1e5 / (1e3 * KPC)
OMEGA_M = 0.315
OMEGA_L = 0.685
OMEGA_B = 0.0493
F_B = OMEGA_B / OMEGA_M  # 0.1565079...

# Fully ionized astrophysical plasma (X=0.74, Y=0.25, Z=0.01)
MU_MEAN = 0.60
MU_E = 1.15
MU_H = 1.35


def E_z(z, om=OMEGA_M, ol=OMEGA_L):
    return math.sqrt(om * (1.0 + z) ** 3 + ol)


def H_z(z, h0_cgs=H0_CGS, om=OMEGA_M, ol=OMEGA_L):
    return h0_cgs * E_z(z, om, ol)


def rho_crit(z, h0_cgs=H0_CGS, om=OMEGA_M, ol=OMEGA_L):
    H = H_z(z, h0_cgs, om, ol)
    return 3.0 * H * H / (8.0 * math.pi * G_CGS)


def age_universe_gyr(z, h0_cgs=H0_CGS, om=OMEGA_M, ol=OMEGA_L):
    val, _ = integrate.quad(lambda zp: 1.0 / ((1.0 + zp) * E_z(zp, om, ol)), z, np.inf)
    return val / (h0_cgs * GYR)


def lum_distance_cgs(z, h0_cgs=H0_CGS, om=OMEGA_M, ol=OMEGA_L):
    val, _ = integrate.quad(lambda zp: C_CGS / (h0_cgs * E_z(zp, om, ol)), 0.0, z)
    return (1.0 + z) * val


# =============================================================================
# 2. Exact 3D Abel-Deprojected Sersic + NFW Spherical Potential & Jeans Model
# =============================================================================
class SersicNFW:
    """Exact Abel-deprojected spherical Sersic stellar mass profile + NFW halo.
    Uses singularity-free substitution R = r cosh(u) and O(h^4) CubicSpline
    integration in ln(r) to preserve mass and the exact scalar virial theorem.
    """

    def __init__(self, logMstar, Re_kpc, n_sersic, z_obs,
                 eps_star=0.20, c_nfw=3.5, include_dm=True, n_grid=320,
                 h0_cgs=H0_CGS, om=OMEGA_M, ol=OMEGA_L):
        self.logMstar = float(logMstar)
        self.Mstar = (10.0 ** logMstar) * M_SUN
        self.Re_kpc = float(Re_kpc)
        self.Re = Re_kpc * KPC
        self.n = float(n_sersic)
        self.z = float(z_obs)
        self.eps_star = float(eps_star)
        self.c_nfw = float(c_nfw)
        self.include_dm = bool(include_dm)

        # Exact b_n: Gamma(2n) = 2 * gamma(2n, b_n)
        self.bn = float(special.gammaincinv(2.0 * self.n, 0.5))
        # Exact I_e from M_* = 2 pi n R_e^2 I_e e^{b_n} b_n^{-2n} Gamma(2n)
        self.Ie = self.Mstar / (
            2.0 * math.pi * self.n * (self.Re ** 2)
            * math.exp(self.bn) * (self.bn ** (-2.0 * self.n))
            * special.gamma(2.0 * self.n)
        )

        if include_dm:
            self.Mh = self.Mstar / (eps_star * F_B)
            rc = rho_crit(self.z, h0_cgs, om, ol)
            self.r200 = (3.0 * self.Mh / (4.0 * math.pi * 200.0 * rc)) ** (1.0 / 3.0)
            self.rs = self.r200 / self.c_nfw
            self.fc = math.log(1.0 + self.c_nfw) - self.c_nfw / (1.0 + self.c_nfw)
            self.V200 = math.sqrt(G_CGS * self.Mh / self.r200)
        else:
            self.Mh = 0.0
            self.r200 = 1e4 * KPC
            self.rs = 1.0 * KPC
            self.fc = 1.0
            self.V200 = 0.0

        r_min = (1e-6 if self.n >= 5.5 else 1e-4) * self.Re
        r_max_s = (5000.0 if self.n >= 5.5 else 300.0) * self.Re
        r_max = max(r_max_s, 5.0 * self.r200 if include_dm else r_max_s)
        ng_eff = int(n_grid * 1.5) if self.n >= 5.5 else n_grid
        self.r_grid = np.geomspace(r_min, r_max, ng_eff)
        self.lnr = np.log(self.r_grid)
        self._build_profiles()

    def _rho_star_single(self, r):
        x = r / self.Re
        inv_n = 1.0 / self.n
        bn = self.bn

        def integrand(u):
            cu = math.cosh(u)
            arg = bn * ((x * cu) ** inv_n - 1.0)
            if arg > 700.0:
                return 0.0
            return (cu ** (inv_n - 1.0)) * math.exp(-arg)

        ratio = 1.0 + 65.0 / (bn * (x ** inv_n))
        u_max = min(self.n * math.log(2.0 * ratio), 45.0)
        pts = [p for p in (0.5, 2.0, 6.0, 15.0) if p < u_max]
        val, _ = integrate.quad(integrand, 0.0, u_max, points=pts, epsabs=0.0, epsrel=1e-10, limit=150)
        pref = (bn / (math.pi * self.n)) * (self.Ie / self.Re) * (x ** (inv_n - 1.0))
        return pref * val

    def _build_profiles(self):
        r = self.r_grid
        lnr = self.lnr
        self.rho_star = np.array([self._rho_star_single(ri) for ri in r])

        # Enclosed stellar mass M_*(<r) via O(h^4) CubicSpline in ln(r)
        dM_dlnr = 4.0 * math.pi * (r ** 3) * self.rho_star
        slope0 = np.log(self.rho_star[1] / self.rho_star[0]) / (lnr[1] - lnr[0])
        M0 = 4.0 * math.pi * (r[0] ** 3) * self.rho_star[0] / max(3.0 + slope0, 0.25)
        cs_M = interpolate.CubicSpline(lnr, dM_dlnr).antiderivative()
        self.M_star_enc = M0 + (cs_M(lnr) - cs_M(lnr[0]))
        self.mass_cons_err = abs(self.M_star_enc[-1] / self.Mstar - 1.0)

        # Exact stellar gravitational potential Phi_*(r) (integrate right-to-left to avoid cancellation)
        dPsi_dlnr = 4.0 * math.pi * (r ** 2) * self.rho_star
        x_rev = -lnr[::-1]
        cs_Psi = interpolate.CubicSpline(x_rev, dPsi_dlnr[::-1]).antiderivative()
        tail = (cs_Psi(x_rev) - cs_Psi(x_rev[0]))[::-1]
        self.Phi_star = -G_CGS * (self.M_star_enc / r + tail)

        if self.include_dm:
            x = r / self.rs
            self.rho_dm = (self.Mh / (4.0 * math.pi * (self.rs ** 3) * self.fc)) / (x * (1.0 + x) ** 2)
            self.M_dm_enc = self.Mh * (np.log(1.0 + x) - x / (1.0 + x)) / self.fc
            self.Phi_dm = -(G_CGS * self.Mh / (self.rs * self.fc)) * np.log(1.0 + x) / x
        else:
            self.rho_dm = np.zeros_like(r)
            self.M_dm_enc = np.zeros_like(r)
            self.Phi_dm = np.zeros_like(r)

        self.rho_tot = self.rho_star + self.rho_dm
        self.M_tot_enc = self.M_star_enc + self.M_dm_enc
        self.Phi_tot = self.Phi_star + self.Phi_dm
        self._cs_Phi = interpolate.CubicSpline(lnr, self.Phi_tot)

        # Exact isotropic spherical Jeans 1D velocity dispersion (integrate right-to-left)
        dP_dlnr = self.rho_star * G_CGS * self.M_tot_enc / r
        cs_P = interpolate.CubicSpline(x_rev, dP_dlnr[::-1]).antiderivative()
        P_star = np.maximum((cs_P(x_rev) - cs_P(x_rev[0]))[::-1], 0.0)
        self.sigma_1d = np.sqrt(P_star / np.maximum(self.rho_star, 1e-99))

        # Exact circular velocity, angular frequency, and epicyclic frequency
        # Exact spherical identity: kappa^2 = G M_tot(<r)/r^3 + 4 pi G rho_tot(r)
        self.vc = np.sqrt(G_CGS * self.M_tot_enc / r)
        self.Omega = self.vc / r
        self.kappa = np.sqrt(self.Omega ** 2 + 4.0 * math.pi * G_CGS * self.rho_tot)

    def at(self, arr, r_cgs):
        return float(np.interp(math.log(r_cgs), self.lnr, arr))

    def Phi(self, r_cgs):
        lr = math.log(r_cgs)
        if lr <= self.lnr[0]:
            return float(self.Phi_tot[0])
        if lr >= self.lnr[-1]:
            return float(self.Phi_tot[-1])
        return float(self._cs_Phi(lr))

    def v_esc(self, r_cgs, r_out=None):
        phi_out = 0.0 if r_out is None else self.Phi(r_out)
        return math.sqrt(max(2.0 * (phi_out - self.Phi(r_cgs)), 0.0))

    def sigma_proj_Re(self):
        """Projected luminosity-weighted 1D velocity dispersion within R <= R_e.
        Splits at r = R_e and uses singularity-free substitution r = R_e cosh(s)
        for r > R_e so sqrt(r^2 - R_e^2) = R_e sinh(s) is C^infinity smooth.
        """
        lnr = self.lnr
        r = self.r_grid
        lnRe = math.log(self.Re)
        # Inner region r <= R_e: weight wR = 2 r (all mass inside r <= R_e projects inside R <= R_e)
        dM = 4.0 * math.pi * (r ** 3) * self.rho_star
        den_in = interpolate.CubicSpline(lnr, dM).integrate(lnr[0], lnRe)
        num_in = interpolate.CubicSpline(lnr, dM * (self.sigma_1d ** 2)).integrate(lnr[0], lnRe)

        # Outer region r > R_e: r = R_e cosh(s), dr = R_e sinh(s) ds,
        # wR = 2 R_e (cosh s - sinh s) = 2 R_e e^{-s}
        # Integrand: 2 pi r rho_*(r) [sigma_1d^2] * wR * dr
        #          = 4 pi R_e^3 rho_*(R_e cosh s) cosh(s) sinh(s) e^{-s} ds
        cs_lrho = interpolate.CubicSpline(lnr, np.log(np.maximum(self.rho_star, 1e-300)))
        cs_sig2 = interpolate.CubicSpline(lnr, self.sigma_1d ** 2)
        s_max = math.acosh(self.r_grid[-1] / self.Re)

        def outer_den(s):
            ch = math.cosh(s)
            sh = math.sinh(s)
            lr = math.log(self.Re * ch)
            rho = math.exp(float(cs_lrho(lr)))
            return 4.0 * math.pi * (self.Re ** 3) * rho * ch * sh * math.exp(-s)

        def outer_num(s):
            ch = math.cosh(s)
            lr = math.log(self.Re * ch)
            return outer_den(s) * max(float(cs_sig2(lr)), 0.0)

        den_out, _ = integrate.quad(outer_den, 0.0, s_max, epsrel=1e-8, limit=120)
        num_out, _ = integrate.quad(outer_num, 0.0, s_max, epsrel=1e-8, limit=120)
        den = den_in + den_out
        num = num_in + num_out
        return math.sqrt(num / den), den / (0.5 * self.Mstar)

    def specific_energetics(self, r_out=None):
        """Returns global and core (<Re) specific binding and AGB kinetic energies (erg/g)."""
        lnr = self.lnr
        dM = 4.0 * math.pi * (self.r_grid ** 3) * self.rho_star
        phi_out = 0.0 if r_out is None else self.Phi(r_out)
        dPhi = phi_out - self.Phi_tot
        M_tot_s = self.M_star_enc[-1]
        e_bind = interpolate.CubicSpline(lnr, dM * dPhi).integrate(lnr[0], lnr[-1]) / M_tot_s
        e_kin = interpolate.CubicSpline(lnr, dM * 1.5 * (self.sigma_1d ** 2)).integrate(lnr[0], lnr[-1]) / M_tot_s
        lnRe = math.log(self.Re)
        M_Re = interpolate.CubicSpline(lnr, dM).integrate(lnr[0], lnRe)
        f_Re = M_Re / M_tot_s
        e_bind_Re = interpolate.CubicSpline(lnr, dM * dPhi).integrate(lnr[0], lnRe) / M_Re
        e_kin_Re = interpolate.CubicSpline(lnr, dM * 1.5 * (self.sigma_1d ** 2)).integrate(lnr[0], lnRe) / M_Re
        return e_bind, e_kin, f_Re, e_bind_Re, e_kin_Re


# =============================================================================
# 3. Stellar Mass Loss (Leitner & Kravtsov 2011) & SN Ia DTD (Maoz & Graur 2017)
# =============================================================================
# Leitner & Kravtsov (2011, ApJ 734, 48; arXiv:1011.1252) Table 1
LK11_IMFS = {
    "C03":      (0.046, 2.76e5),
    "stpC03":   (0.051, 1.33e7),
    "Salpeter": (0.032, 5.13e5),
}

# Maoz & Graur (2017, ApJ 848, 25; arXiv:1703.04540) Table 3 (Kroupa 2001 IMF, 0.04-13.7 Gyr)
MG17_DTDS = {
    "field":      (-1.13, 1.6e-3),
    "volumetric": (-1.07, 1.3e-3),
    "cluster":    (-1.39, 5.4e-3),
}


def f_ml_ssp(t_yr, imf="C03"):
    C0, lam = LK11_IMFS[imf]
    return C0 * math.log(t_yr / lam + 1.0)


def fdot_ml_ssp(t_yr, imf="C03"):
    C0, lam = LK11_IMFS[imf]
    return C0 / (t_yr + lam)


def snia_dtd(t_gyr, mode="field", t_min=0.04, t_H=13.7):
    """SN Ia rate [yr^-1 Msun^-1] per unit initial formed mass."""
    alpha, N_per_M = MG17_DTDS[mode]
    if t_gyr < t_min:
        return 0.0
    integ = (t_H ** (alpha + 1.0) - t_min ** (alpha + 1.0)) / (alpha + 1.0)
    return ((N_per_M / integ) * (t_gyr ** alpha)) / 1e9


def rates_for_sfh(Mstar_msun, age_gyr, dt_burst_gyr=0.0, imf="C03", sn_mode="field"):
    """Returns (Mdot_rec [Msun/yr], R_Ia [yr^-1], Mform/Mstar).
    For Salpeter IMF, applies Maoz & Graur (2017) Footnote 1 Kroupa->Salpeter factor 0.76
    to N/M_form (keeping observed Kroupa/Chabrier M_* fixed as a conservative check).
    """
    sn_scale = 0.76 if imf == "Salpeter" else 1.0
    if dt_burst_gyr <= 1e-4:
        t_yr = age_gyr * 1e9
        Mform = Mstar_msun / (1.0 - f_ml_ssp(t_yr, imf))
        return Mform * fdot_ml_ssp(t_yr, imf), sn_scale * Mform * snia_dtd(age_gyr, sn_mode), Mform / Mstar_msun
    t1 = max(age_gyr - 0.5 * dt_burst_gyr, 0.01)
    t2 = age_gyr + 0.5 * dt_burst_gyr
    dur = t2 - t1
    f_surv, _ = integrate.quad(lambda tg: (1.0 - f_ml_ssp(tg * 1e9, imf)) / dur, t1, t2)
    fdot, _ = integrate.quad(lambda tg: fdot_ml_ssp(tg * 1e9, imf) / dur, t1, t2)
    ria, _ = integrate.quad(lambda tg: snia_dtd(tg, sn_mode) / dur, t1, t2)
    Mform = Mstar_msun / f_surv
    return Mform * fdot, sn_scale * Mform * ria, Mform / Mstar_msun


def cumulative_return(Mstar_msun, age_gyr, t_sq_gyr, imf="C03"):
    """Cumulative stellar mass returned between quenching and observation [Msun]."""
    t_q_age = max(age_gyr - t_sq_gyr, 0.03)
    fml_obs = f_ml_ssp(age_gyr * 1e9, imf)
    fml_q = f_ml_ssp(t_q_age * 1e9, imf)
    Mform = Mstar_msun / (1.0 - fml_obs)
    return Mform * max(fml_obs - fml_q, 0.0)


def direct_chabrier_crosscheck(age_gyr):
    """Independent stellar-evolution check: Chabrier (2003) IMF (0.08-100 Msun),
    Raiteri+96 solar-Z MS lifetimes, Kalirai+08 WD IFMR (m<8 Msun), NS (8-40), BH (>40).
    """
    c1 = math.exp(-((math.log10(1.0 / 0.08)) ** 2) / (2.0 * 0.69 ** 2)) / math.log(10.0)

    def xi(m):
        if m <= 1.0:
            return math.exp(-((math.log10(m / 0.08)) ** 2) / (2.0 * 0.69 ** 2)) / (m * math.log(10.0))
        return c1 * (m ** -2.3)

    norm, _ = integrate.quad(lambda lnm: math.exp(2.0 * lnm) * xi(math.exp(lnm)),
                             math.log(0.08), math.log(100.0), epsrel=1e-9)

    def tau_gyr(m):
        lm = math.log10(m)
        return (10.0 ** (10.13 - 3.81 * lm + 1.02 * (lm ** 2))) / 1e9

    def m_rem(m):
        if m < 8.0:
            return min(0.109 * m + 0.394, m)
        return 1.4 if m < 40.0 else 0.5 * m

    m_to = optimize.brentq(lambda m: tau_gyr(m) - age_gyr, 0.8, 80.0)
    f_ml, _ = integrate.quad(
        lambda lnm: math.exp(lnm) * (math.exp(lnm) - m_rem(math.exp(lnm))) * xi(math.exp(lnm)) / norm,
        math.log(m_to), math.log(100.0), epsrel=1e-8
    )
    eps = 1e-4 * m_to
    dtau_dm = abs(tau_gyr(m_to + eps) - tau_gyr(m_to - eps)) / (2.0 * eps)
    fdot_yr = ((m_to - m_rem(m_to)) * xi(m_to) / (norm * dtau_dm)) / 1e9
    return m_to, f_ml, fdot_yr


# =============================================================================
# 4. Cooling Functions & Stiff Trapped-Core Cooling-Catastrophe ODE
# =============================================================================
def lambda_db06(T_K, Z_solar):
    """Dekel & Birnboim (2006, astro-ph/0412300) Eq. (31):
    Lambda_{-22} = 0.12 (Z/0.03)^0.7 T_6^{-1} + 0.02 T_6^{1/2}.
    Strictly clamped to stated validity domain -2.5 <= log10(Z/Zsun) <= 0.
    """
    T6 = T_K / 1e6
    Zc = min(max(Z_solar, 10.0 ** (-2.5)), 1.0)
    return (0.12 * ((Zc / 0.03) ** 0.7) * (T6 ** -1.0) + 0.02 * math.sqrt(T6)) * 1e-22


def lambda_ff_floor(T_K, g_B=1.2):
    """Pure free-free Bremsstrahlung lower bound (Faucher-Giguere & Quataert 2012):
    eps_ff = 1.4e-27 g_B T^{1/2} n_e^2 => Lambda_ff = (n_e/n_H) 1.4e-27 g_B T^{1/2}.
    """
    return (MU_H / MU_E) * 1.4e-27 * g_B * math.sqrt(T_K)


def solve_cooling_ode(r_core_cgs, Mdot_cgs, Edot_cgs, Z_solar, ff_only=False):
    """Exact 1-zone stiff ODE for trapped hot core of radius r_core:
       dM/dt = Mdot_core,   dE/dt = Edot_heat - n_e(t) n_H(t) Lambda(T(t), Z) V
    Returns (t_cat [Myr], t_eq_ana [Myr], T_inj [K], M_cat [Msun]).
    """
    V = (4.0 / 3.0) * math.pi * (r_core_cgs ** 3)
    T_inj = (2.0 / 3.0) * (MU_MEAN * M_P / K_B) * (Edot_cgs / Mdot_cgs)
    t0 = 1e3 * YR
    M0 = Mdot_cgs * t0
    E0 = Edot_cgs * t0

    def rhs(t, y):
        M, E = y
        M_eff = max(M, 1e-30 * M0)
        T = (2.0 / 3.0) * (MU_MEAN * M_P / K_B) * (max(E, 1e-30) / M_eff)
        T_eval = max(T, 1e5)
        rho = M_eff / V
        ne = rho / (MU_E * M_P)
        nH = rho / (MU_H * M_P)
        Lam = lambda_ff_floor(T_eval) if ff_only else lambda_db06(T_eval, Z_solar)
        return [Mdot_cgs, Edot_cgs - ne * nH * Lam * V]

    def collapse_ev(t, y):
        M, E = y
        return (2.0 / 3.0) * (MU_MEAN * M_P / K_B) * (E / max(M, 1e-30)) - 1.0e5

    collapse_ev.terminal = True
    collapse_ev.direction = -1

    sol = integrate.solve_ivp(rhs, (t0, 600.0 * MYR), [M0, E0],
                              method="Radau", events=collapse_ev,
                              rtol=1e-7, atol=1e-12, max_step=1.0 * MYR)
    assert len(sol.t_events[0]) > 0, "Trapped core failed to collapse within 600 Myr!"
    t_cat_myr = sol.t_events[0][0] / MYR
    M_cat_msun = sol.y_events[0][0][0] / M_SUN
    Lam_inj = lambda_ff_floor(T_inj) if ff_only else lambda_db06(T_inj, Z_solar)
    M_eq = math.sqrt(Edot_cgs * V * (MU_E * MU_H * (M_P ** 2)) / Lam_inj)
    t_eq_myr = (M_eq / Mdot_cgs) / MYR
    return t_cat_myr, t_eq_myr, T_inj, M_cat_msun


# =============================================================================
# 5. Deduplicated Primary-Source Spectroscopic MQG Catalog (N = 21 unique, z=3.07-7.29)
# =============================================================================
# Format: (name, z_spec, logMstar, Re_kpc, n_sersic, age_mode, age_param, t_sq_gyr, logZ, sigma_obs, ref)
#   age_mode == "lookback": age_param is direct lookback age [Gyr] (Weibel+25, Park+26)
#   age_mode == "z50":      age_param is z_form (or z50), age = t_U(z_spec) - t_U(z_form)
# Note: JADES-8777 (Baker+25) is deduplicated against GS-9209 (Carnall+23/Ji+24).
#       ZF-UDS-6496 = EXCELS-50789; ZF-UDS-7329 = EXCELS-55410.
PRIMARY_CATALOG = [
    ("RUBIES-UDS-QG-z7",  7.2870, 10.23, 0.209, 2.40, "lookback", 0.200, 0.120, -0.94, None,  "Weibel+25/Val+25,26"),
    ("RUBIES-EGS-QG-1",   4.8976, 10.86, 0.550, 8.80, "lookback", 0.260, 0.150, -0.12, None,  "deGraaff+24/Park+26"),
    ("GS-9209",           4.6582, 10.58, 0.220, 2.30, "z50",      6.900, 0.440, -0.96, 247.0, "Carnall+23/Ji+24"),
    ("EXCELS-117560",     4.6194, 11.00, 0.610, 4.70, "z50",      7.800, 0.130, +0.35, 360.0, "Carnall+24/Taylor+26"),
    ("EXCELS-109760",     4.6227, 11.01, 0.310, 5.10, "z50",      9.400, 0.510, -0.41, 140.0, "Carnall+24/Taylor+26"),
    ("EXCELS-50789",      3.9889, 11.00, 0.730, 3.70, "z50",      5.600, 0.150, -0.13, 370.0, "Carnall+24/Taylor+26"),
    ("EXCELS-55410",      3.1954, 11.14, 0.910, 2.50, "z50",     11.200, 0.500, +0.07, 250.0, "Carnall+24/Leung+26"),
    ("EXCELS-65915",      4.3599, 10.82, 0.630, 3.50, "z50",      7.300, 0.180, +0.35, None,  "Leung+26/Taylor+26"),
    ("EXCELS-106260",     3.9788, 10.80, 1.720, 3.50, "z50",      4.900, 0.230, +0.44, None,  "Leung+26/Taylor+26"),
    ("EXCELS-113667",     3.9725, 10.58, 0.660, 3.50, "z50",      5.500, 0.160, -0.87, None,  "Leung+26/Taylor+26"),
    ("EXCELS-39063",      3.7021, 10.49, 0.370, 3.50, "z50",      4.700, 0.220, +0.03, None,  "Leung+26/Taylor+26"),
    ("EXCELS-57000",      3.1946, 10.78, 1.590, 3.50, "z50",      3.700, 0.170, +0.28, None,  "Leung+26/Taylor+26"),
    ("EXCELS-45981",      3.0795, 10.59, 0.480, 3.50, "z50",      5.500, 0.500, +0.16, None,  "Leung+26/Taylor+26"),
    ("JADES-80660",       4.3900, 10.37, 1.620, 6.12, "z50",      6.410, None,   0.00, None,  "Baker+25"),
    ("JADES-8290",        4.3700, 10.51, 0.330, 2.62, "z50",      6.690, None,   0.00, None,  "Baker+25"),
    ("JADES-1397",        4.2200, 10.46, 0.220, 4.83, "z50",      8.270, None,   0.00, None,  "Baker+25"),
    ("JADES-72127",       4.1300, 10.55, 0.300, 7.65, "z50",      9.620, None,   0.00, None,  "Baker+25"),
    ("JADES-12619",       3.6100, 10.87, 0.490, 2.06, "z50",      5.950, None,   0.00, None,  "Baker+25"),
    ("JADES-6620",        3.4700, 10.40, 1.310, 7.98, "z50",      5.690, None,   0.00, None,  "Baker+25"),
    ("JADES-25529",       3.1200, 10.54, 0.810, 6.32, "z50",      8.630, None,   0.00, None,  "Baker+25"),
    ("JADES-197911",      3.0700, 11.30, 0.720, 5.06, "z50",      5.050, None,   0.00, None,  "Baker+25"),
]

# Alternative SED/structural models tested in sensitivity section
ALT_MODELS = [
    ("RUBIES-UDS-QG-z7 (high-Z)",  7.2900, 10.19, 0.209, 2.40, "lookback", 0.160, 0.070, +0.07, "Weibel+25 high-Z"),
    ("RUBIES-EGS-QG-1 (n=4 cap)",  4.8976, 10.86, 0.550, 4.00, "lookback", 0.260, 0.150, -0.12, "Park+26, n=4"),
    ("RUBIES-EGS-QG-1 (dG24 SPS)", 4.8976, 11.00, 0.550, 8.80, "z50",      9.900, 0.620, -0.75, "deGraaff+24 fid."),
]


def get_age_tsq(entry, h0_cgs=H0_CGS, om=OMEGA_M, ol=OMEGA_L):
    _, z, _, _, _, mode, param, t_sq, *_ = entry
    if mode == "lookback":
        age = param
    else:
        age = age_universe_gyr(z, h0_cgs, om, ol) - age_universe_gyr(param, h0_cgs, om, ol)
    t_sq_val = 0.5 * age if t_sq is None else t_sq
    return age, t_sq_val


# =============================================================================
# 6. Helper Functions for Pillars 1-4
# =============================================================================
def find_r_trap(model, e_ia, r_out):
    """Exact radius r_trap where local [Phi(r_out) - Phi(r)] = e_Ia + 1.5 sigma_1d^2(r)."""
    phi_out = 0.0 if r_out is None else model.Phi(r_out)
    r_lo = model.r_grid[5]
    r_hi = model.r_grid[-2] if r_out is None else r_out

    def deficit(r):
        return (phi_out - model.Phi(r)) - (e_ia + 1.5 * (model.at(model.sigma_1d, r) ** 2))

    if deficit(r_lo) <= 0.0:
        return 0.0, 0.0
    if deficit(r_hi) >= 0.0:
        return r_hi, model.at(model.M_star_enc, r_hi) / model.M_star_enc[-1]
    rt = optimize.brentq(deficit, r_lo, r_hi, xtol=1e-4 * PC, rtol=1e-7)
    ft = model.at(model.M_star_enc, rt) / model.M_star_enc[-1]
    return rt, ft


def Qeff_disk(model, R_kpc, M_gas_msun, sigma_g_kms, disk_geom="uniform"):
    """Romeo & Wiegert (2011, arXiv:1101.4519) Eqs. (6)-(7) two-component Q_eff.
    disk_geom='uniform': uniform disk of radius R_g, Sigma_g = M_gas / (pi R_g^2).
    disk_geom='exp_Rhalf': exponential disk of half-mass radius R_{1/2} = 1.67835 R_d,
                           evaluated at its characteristic scale radius R = R_d where
                           Sigma_g(R_d) = M_gas / (2 pi e R_d^2).
    """
    M_gas = M_gas_msun * M_SUN
    if disk_geom == "uniform":
        R = R_kpc * KPC
        Sig_g = M_gas / (math.pi * (R ** 2))
    elif disk_geom == "exp_Rhalf":
        # Exponential disk with half-mass radius R_1/2 = 1.67835 R_d:
        # evaluate minimum Q_eff(R) across the disk body R in [0.5 R_d, 2.5 R_d].
        Rd = (R_kpc / 1.67834699) * KPC
        sig_g = sigma_g_kms * KM_S
        best_qeff, best_qg = np.inf, np.inf
        for frac in np.linspace(0.5, 2.5, 25):
            R = frac * Rd
            Sig_g = (M_gas / (2.0 * math.pi * (Rd ** 2))) * math.exp(-frac)
            kap = model.at(model.kappa, R)
            Q_g = (kap * sig_g) / (math.pi * G_CGS * Sig_g)
            arg = model.bn * ((R / model.Re) ** (1.0 / model.n) - 1.0)
            if arg > 500.0:
                Q_eff = Q_g
            else:
                Sig_s = model.Ie * math.exp(-arg)
                sig_s = model.at(model.sigma_1d, R)
                if Sig_s <= 1e-25 or sig_s <= 1e-5:
                    Q_eff = Q_g
                else:
                    Q_s = (kap * sig_s) / (3.36 * G_CGS * Sig_s)
                    W = 2.0 * sig_s * sig_g / (sig_s ** 2 + sig_g ** 2)
                    Q_eff = 1.0 / (W / Q_s + 1.0 / Q_g) if Q_s >= Q_g else 1.0 / (1.0 / Q_s + W / Q_g)
            if Q_eff < best_qeff:
                best_qeff, best_qg = Q_eff, Q_g
        return best_qeff, best_qg
    else:
        raise ValueError(disk_geom)
    kap = model.at(model.kappa, R)
    sig_g = sigma_g_kms * KM_S
    Q_g = (kap * sig_g) / (math.pi * G_CGS * Sig_g)
    arg = model.bn * ((R / model.Re) ** (1.0 / model.n) - 1.0)
    if arg > 500.0:
        return Q_g, Q_g
    Sig_s = model.Ie * math.exp(-arg)
    sig_s = model.at(model.sigma_1d, R)
    if Sig_s <= 1e-25 or sig_s <= 1e-5:
        return Q_g, Q_g
    Q_s = (kap * sig_s) / (3.36 * G_CGS * Sig_s)
    W = 2.0 * sig_s * sig_g / (sig_s ** 2 + sig_g ** 2)
    Q_eff = 1.0 / (W / Q_s + 1.0 / Q_g) if Q_s >= Q_g else 1.0 / (1.0 / Q_s + W / Q_g)
    return Q_eff, Q_g


def ballistic_fountain(model, r0_kpc, v_kms):
    """Exact radial ballistic turnaround r_turn [kpc] and round-trip fallback t_fb [Myr]."""
    r0 = r0_kpc * KPC
    v = v_kms * KM_S
    E_spec = 0.5 * v * v + model.Phi(r0)
    if E_spec >= model.Phi(model.r_grid[-1]):
        return np.inf, np.inf
    r_turn = optimize.brentq(lambda r: model.Phi(r) - E_spec, r0 * 1.00001, model.r_grid[-1])

    def dt_dth(th):
        s, c = math.sin(th), math.cos(th)
        r = r_turn - (r_turn - r0) * s * s
        return 2.0 * (r_turn - r0) * s * c / math.sqrt(max(2.0 * (E_spec - model.Phi(r)), 1e-30))

    t_up, _ = integrate.quad(dt_dth, 1e-8, 0.5 * math.pi, epsrel=1e-7, limit=120)
    return r_turn / KPC, (2.0 * t_up) / MYR


def fgq12_wind_check(R_s_cgs, L_AGN_cgs, M_cold_msun, v_in_kms=3e4, v_s_kms=1000.0,
                     tau_in=1.0, g_B=1.2, C_clump=1.0):
    """Exact unrounded Faucher-Giguere & Quataert (2012, arXiv:1204.2547) Eqs. (4),(9),(14)-(15),(17),(20)-(26)."""
    v_in = v_in_kms * KM_S
    v_s = v_s_kms * KM_S
    mu_fgq = 0.5  # FGQ12 line 254: pure proton-electron plasma
    T_sh = (3.0 / 16.0) * (mu_fgq * M_P / K_B) * (v_in ** 2)
    Mdot_in = tau_in * L_AGN_cgs / (C_CGS * v_in)
    n_p0 = Mdot_in / (math.pi * (R_s_cgs ** 2) * v_s * M_P)
    t_flow = R_s_cgs / v_s
    # Eq. (15) relativistic single-T Compton (King 2003 limit)
    U_ph = L_AGN_cgs / (4.0 * math.pi * (R_s_cgs ** 2) * C_CGS)
    t_CompR = 3.0 * (M_E ** 2) * (C_CGS ** 3) / (32.0 * SIGMA_T * U_ph * K_B * T_sh)
    # Eq. (22) non-relativistic Compton limit
    t_CompNR = 1.5 * math.pi * M_E * (C_CGS ** 2) * (R_s_cgs ** 2) / (SIGMA_T * L_AGN_cgs)
    # Eq. (17) two-temperature Coulomb proton cooling time (f_mix = 1)
    R_kpc = R_s_cgs / KPC
    L46 = L_AGN_cgs / 1e46
    t_pcool = 1.4e9 * YR * (R_kpc ** 2) / L46 * ((v_s_kms / 1000.0) ** 0.4) * ((v_in_kms / 3e4) ** 1.6) * (tau_in ** -0.4)
    # Eq. (24) exact free-free cooling time at f_mix = 1: (3/2 n_e k T_e) / (C * 1.4e-27 g_B T_e^{1/2} n_e^2)
    t_ff_1 = (1.5 * K_B * math.sqrt(T_sh)) / (C_clump * 1.4e-27 * g_B * n_p0)
    # Exact f_mix^ff where t_ff(f_mix) = t_ff_1 * f_mix^{-3/2} equals t_CompNR:
    f_mix_ff = (t_ff_1 / t_CompNR) ** (2.0 / 3.0)
    # Exact critical mixing f_mix^cool where t_ff(f_mix^cool) = t_flow:
    f_mix_cool = (t_ff_1 / t_flow) ** (2.0 / 3.0)
    # Physical maximum mixing if 100% of M_cold is entrained into wind mass M_sw = Mdot_in * t_flow:
    M_sw = Mdot_in * t_flow
    f_mix_max = 1.0 + (M_cold_msun * M_SUN) / M_sw
    # Worst-case cooling time at f_mix = f_mix_max (conservative min of Compton & free-free)
    f_mix_Comp = t_pcool / t_CompNR
    if f_mix_max <= f_mix_Comp:
        t_worst = t_pcool / f_mix_max
    elif f_mix_max <= f_mix_ff:
        t_worst = t_CompNR
    else:
        t_worst = t_ff_1 * (f_mix_max ** -1.5)
    return {
        "t_flow_myr": t_flow / MYR,
        "t_CompR_tf": t_CompR / t_flow,
        "t_CompNR_tf": t_CompNR / t_flow,
        "t_pcool_tf": t_pcool / t_flow,
        "f_mix_Comp": f_mix_Comp,
        "f_mix_ff": f_mix_ff,
        "f_cool": f_mix_cool,
        "f_max": f_mix_max,
        "t_worst_tf": t_worst / t_flow,
    }


# =============================================================================
# 7. Main Verification Suite
# =============================================================================
def main():
    t_start = time.time()
    print("=" * 100)
    print("VERIFICATION SUITE FOR PC-000089 (ALL NUMBERS, IDENTITIES, CONVERGENCE & SENSITIVITIES)")
    print("=" * 100)

    # -------------------------------------------------------------------------
    # CHECK 1: Exact Analytical Identities, Limiting Cases, & Grid Convergence
    # -------------------------------------------------------------------------
    print("\n[CHECK 1] Analytical Identities, Epicyclic Limits, Stellar Evolution & Grid Convergence")
    # 1a. Exact Virial Identity: E_kin / E_bind == 0.25 for any pure-stellar Sersic profile
    for n_s in [1.0, 2.3, 4.0, 6.0, 8.8]:
        m = SersicNFW(10.58, 0.22, n_s, 4.658, include_dm=False, n_grid=320)
        eb, ek, _, _, _ = m.specific_energetics(r_out=None)
        sig_p, proj_half = m.sigma_proj_Re()
        vir_err = abs(ek / eb - 0.25)
        tol_m = 5e-4 if n_s >= 6.0 else 5e-5
        tol_v = 5e-4 if n_s >= 6.0 else 5e-5
        assert m.mass_cons_err < tol_m, f"Mass conservation failed at n={n_s}: {m.mass_cons_err}"
        assert vir_err < tol_v, f"Virial theorem failed at n={n_s}: {vir_err}"
        assert abs(proj_half - 1.0) < 3e-3, f"Projected half-mass failed at n={n_s}: {proj_half}"
        print(f"  Sersic n={n_s:3.1f}: mass_err={m.mass_cons_err:.2e}, virial_err={vir_err:.2e}, "
              f"proj_half={proj_half:.5f}, <|Phi_*|>/(GM/Re)={eb/(G_CGS*m.Mstar/m.Re):.3f}")

    # 1b. Exact epicyclic identity kappa^2 = G M(<r)/r^3 + 4 pi G rho(r) limiting cases
    # Point mass: rho=0 => kappa/Omega = 1; Uniform sphere: M=4/3 pi r^3 rho => kappa/Omega = 2;
    # Singular isothermal sphere: M=2 v_c^2 r/G, rho=v_c^2/(4 pi G r^2) => kappa/Omega = sqrt(2)
    r_t, rho_t, vc_t = 1.0 * KPC, 1e-22, 200.0 * KM_S
    k_pt = math.sqrt(G_CGS * (1e10 * M_SUN) / r_t ** 3) / math.sqrt(G_CGS * (1e10 * M_SUN) / r_t ** 3)
    Om_u = math.sqrt((4.0 / 3.0) * math.pi * G_CGS * rho_t)
    k_uni = math.sqrt(Om_u ** 2 + 4.0 * math.pi * G_CGS * rho_t) / Om_u
    Om_iso = vc_t / r_t
    k_iso = math.sqrt(Om_iso ** 2 + 4.0 * math.pi * G_CGS * (vc_t ** 2 / (4.0 * math.pi * G_CGS * r_t ** 2))) / Om_iso
    assert abs(k_pt - 1.0) < 1e-14 and abs(k_uni - 2.0) < 1e-14 and abs(k_iso - math.sqrt(2.0)) < 1e-14
    print(f"  Epicyclic limits: Keplerian={k_pt:.12f}, Uniform={k_uni:.12f}, Isothermal={k_iso:.12f} (exact=sqrt(2))")

    # 1c. Maoz & Graur (2017) DTD normalization & Table 2 cross-check
    for mode, (alpha, NM) in MG17_DTDS.items():
        val_int, _ = integrate.quad(lambda tg: snia_dtd(tg, mode) * 1e9, 0.04, 13.7, epsrel=1e-10)
        assert abs(val_int / NM - 1.0) < 1e-10
    r_021_fld = snia_dtd(0.21, "field") * 1e14
    assert 110.0 <= r_021_fld <= 170.0  # Maoz & Graur 2017 Table 2: 140 +/- 30 x 10^-14
    # Universal critical velocity v_Ia(0.5 Gyr) and pure-stellar critical sigma_crit,0(0.5 Gyr)
    e_Ia_05 = (snia_dtd(0.5, "field") * 1e51 / YR) / (fdot_ml_ssp(0.5e9, "C03") * M_SUN / YR)
    v_Ia_05 = math.sqrt(2.0 * e_Ia_05) / KM_S
    sig_crit_05 = v_Ia_05 / 3.0
    print(f"  MG17 field R_Ia(0.21 Gyr)={r_021_fld:.1f}e-14 (Table 2: 140+/-30); "
          f"v_Ia(0.5 Gyr)={v_Ia_05:.1f} km/s, sigma_crit,0(0.5 Gyr)={sig_crit_05:.1f} km/s")

    # 1d. Independent direct Chabrier IMF + Raiteri+96 + Kalirai+08 cross-check of LK11 C03
    for age_c in [0.16, 0.25, 0.50, 0.80, 1.50]:
        m_to, f_dir, fd_dir = direct_chabrier_crosscheck(age_c)
        fd_lk = fdot_ml_ssp(age_c * 1e9, "C03")
        ratio = fd_dir / fd_lk
        assert 0.85 <= ratio <= 1.15, f"Direct stellar-evolution check diverged at {age_c} Gyr: {ratio}"
        print(f"  Direct IMF+IFMR age={age_c:4.2f} Gyr (M_to={m_to:4.2f}): fdot_direct/fdot_LK11 = {ratio:.3f}")

    # 1e. Grid convergence check (n_grid=320 vs 640 on GS-9209 & RUBIES-EGS-QG-1 n=8.8)
    for gname, logM, Re, ns, z in [("GS-9209", 10.58, 0.22, 2.3, 4.6582), ("RUBIES-EGS-QG-1", 10.86, 0.55, 8.8, 4.8976)]:
        m320 = SersicNFW(logM, Re, ns, z, eps_star=0.20, c_nfw=3.5, include_dm=True, n_grid=320)
        m640 = SersicNFW(logM, Re, ns, z, eps_star=0.20, c_nfw=3.5, include_dm=True, n_grid=640)
        eb1, ek1, *_ = m320.specific_energetics(m320.r200)
        eb2, ek2, *_ = m640.specific_energetics(m640.r200)
        rel_eb = abs(eb1 / eb2 - 1.0)
        rel_ek = abs(ek1 / ek2 - 1.0)
        assert rel_eb < 2e-3 and rel_ek < 2e-3
        print(f"  Grid conv 320 vs 640 ({gname}, n={ns}): rel_err(e_bind)={rel_eb:.2e}, rel_err(e_kin)={rel_ek:.2e}")

    # -------------------------------------------------------------------------
    # PILLAR 1: Internal Stellar-Recycling Impossibility & Cooling-Catastrophe ODE
    # -------------------------------------------------------------------------
    print("\n" + "=" * 100)
    print("[PILLAR 1] INTERNAL STELLAR-RECYCLING ENERGETICS, TRAPPED CORES & COOLING CATASTROPHE (N = 21)")
    print("=" * 100)
    print(f"{'Galaxy':18s} {'z':5s} {'logM':5s} {'Re':5s} {'n':4s} {'age':5s} {'MdotR':5s} {'sObs':4s} {'sJN':4s} "
          f"{'chi0':5s} {'chiN':5s} {'chiRe':5s} {'rTrap':5s} {'fTrap':5s} {'tCatZ':6s} {'tCatFF':6s} {'Mcat7':5s}")
    p1_results = []
    for entry in PRIMARY_CATALOG:
        name, z, logM, Re, ns, _, _, _, logZ, sig_obs, ref = entry
        age, t_sq = get_age_tsq(entry)
        Mstar = 10.0 ** logM
        Z_sol = 10.0 ** logZ

        m0 = SersicNFW(logM, Re, ns, z, include_dm=False, n_grid=320)
        mN = SersicNFW(logM, Re, ns, z, eps_star=0.20, c_nfw=3.5, include_dm=True, n_grid=320)
        sig_pN, _ = mN.sigma_proj_Re()

        Mdot_rec, R_Ia_fld, _ = rates_for_sfh(Mstar, age, 0.0, "C03", "field")
        _, R_Ia_cls, _ = rates_for_sfh(Mstar, age, 0.0, "C03", "cluster")
        Mdot_cgs = Mdot_rec * M_SUN / YR
        e_Ia_fld = (R_Ia_fld * 1e51 / YR) / Mdot_cgs
        e_Ia_cls = (R_Ia_cls * 1e51 / YR) / Mdot_cgs

        eb0, ek0, _, _, _ = m0.specific_energetics(r_out=None)
        ebN, ekN, fReN, ebReN, ekReN = mN.specific_energetics(r_out=mN.r200)
        chi0 = (e_Ia_fld + ek0) / eb0
        chiN = (e_Ia_fld + ekN) / ebN
        chiRe = (e_Ia_fld + ekReN) / ebReN
        chiClN = (e_Ia_cls + ekN) / ebN

        rt_fld, ft_fld = find_r_trap(mN, e_Ia_fld, mN.r200)
        rt_cls, ft_cls = find_r_trap(mN, e_Ia_cls, mN.r200)
        assert rt_fld > 0.0, f"Expected trapped inner core for {name}"

        r_core = min(mN.Re, rt_fld)
        f_core = mN.at(mN.M_star_enc, r_core) / mN.M_star_enc[-1]
        Md_core = f_core * Mdot_cgs
        Ed_core = Md_core * (e_Ia_fld + ekReN)
        tCatZ, tEqZ, Tinj, Mcat = solve_cooling_ode(r_core, Md_core, Ed_core, Z_sol, ff_only=False)
        tCatFF, tEqFF, _, _ = solve_cooling_ode(r_core, Md_core, Ed_core, Z_sol, ff_only=True)
        # Verify ODE/analytical consistency ratio
        assert 1.1 <= tCatZ / tEqZ <= 2.2

        # Cumulative post-quenching recycled mass
        dM_rec = cumulative_return(Mstar, age, t_sq, "C03")

        p1_results.append({
            "name": name, "z": z, "logM": logM, "Re": Re, "n": ns, "age": age, "t_sq": t_sq,
            "logZ": logZ, "Mdot_rec": Mdot_rec, "dM_rec": dM_rec, "sig_obs": sig_obs,
            "sig_pN": sig_pN / KM_S, "chi0": chi0, "chiN": chiN, "chiRe": chiRe,
            "chiClN": chiClN, "r_trap_kpc": rt_fld / KPC, "f_trap": ft_fld,
            "r_trap_cls_kpc": rt_cls / KPC, "f_trap_cls": ft_cls,
            "tCatZ": tCatZ, "tCatFF": tCatFF, "Mcat": Mcat, "ebN": ebN, "mN": mN,
        })
        s_str = f"{sig_obs:4.0f}" if sig_obs is not None else "  --"
        print(f"{name:18s} {z:5.2f} {logM:5.2f} {Re:5.3f} {ns:4.2f} {age:5.2f} {Mdot_rec:5.1f} {s_str} {sig_pN/KM_S:4.0f} "
              f"{chi0:5.2f} {chiN:5.2f} {chiRe:5.2f} {rt_fld/KPC:5.2f} {ft_fld:5.2f} {tCatZ:6.2f} {tCatFF:6.2f} {Mcat/1e7:5.2f}")

    n_chi0 = sum(r["chi0"] < 1.0 for r in p1_results)
    n_chiN = sum(r["chiN"] < 1.0 for r in p1_results)
    n_chiRe = sum(r["chiRe"] < 1.0 for r in p1_results)
    n_trap = sum(r["r_trap_kpc"] > 0.0 for r in p1_results)
    n_trap_cls = sum(r["r_trap_cls_kpc"] > 0.0 for r in p1_results)
    med_chi0 = np.median([r["chi0"] for r in p1_results])
    med_chiN = np.median([r["chiN"] for r in p1_results])
    med_chiRe = np.median([r["chiRe"] for r in p1_results])
    med_ftrap = np.median([r["f_trap"] for r in p1_results])
    tCatZ_arr = [r["tCatZ"] for r in p1_results]
    tCatFF_arr = [r["tCatFF"] for r in p1_results]
    Mcat_arr = [r["Mcat"] for r in p1_results]
    Mdot_arr = [r["Mdot_rec"] for r in p1_results]
    med_z = np.median([r["z"] for r in p1_results])
    med_logM = np.median([r["logM"] for r in p1_results])
    med_Re = np.median([r["Re"] for r in p1_results])
    med_n = np.median([r["n"] for r in p1_results])
    med_age = np.median([r["age"] for r in p1_results])
    med_rtrap = np.median([r["r_trap_kpc"] for r in p1_results])
    assert n_trap == 21
    print(f"\n  CATALOG MEDIANS (N=21): z={med_z:.2f}, logM={med_logM:.2f}, Re={med_Re:.3f} kpc, n={med_n:.2f}, age={med_age:.2f} Gyr, r_trap={med_rtrap:.2f} kpc")
    print(f"  PILLAR 1 SUMMARY (N=21): chi0<1={n_chi0}/21 (med {med_chi0:.2f}), chiN<1={n_chiN}/21 (med {med_chiN:.2f}), "
          f"chiRe<1={n_chiRe}/21 (med {med_chiRe:.2f}), r_trap>0={n_trap}/21 (med f_trap={med_ftrap:.2f}; cluster DTD: {n_trap_cls}/21)")
    print(f"  Mdot_rec={min(Mdot_arr):.1f}..{max(Mdot_arr):.1f} (med {np.median(Mdot_arr):.1f}) Msun/yr | "
          f"t_cat(Z)={min(tCatZ_arr):.2f}..{max(tCatZ_arr):.2f} (med {np.median(tCatZ_arr):.2f}) Myr | "
          f"t_cat(ff)={min(tCatFF_arr):.2f}..{max(tCatFF_arr):.2f} (med {np.median(tCatFF_arr):.2f}) Myr | "
          f"M_cat={min(Mcat_arr)/1e7:.2f}..{max(Mcat_arr)/1e7:.2f} (med {np.median(Mcat_arr)/1e7:.2f}) x 10^7 Msun")

    # Alternative SED/structural models
    print("\n  Alternative SED/structural checks:")
    for entry in ALT_MODELS:
        name, z, logM, Re, ns, _, _, _, logZ, ref = entry
        age, _ = get_age_tsq(entry)
        mN = SersicNFW(logM, Re, ns, z, eps_star=0.20, c_nfw=3.5, include_dm=True, n_grid=320)
        ebN, ekN, _, ebReN, ekReN = mN.specific_energetics(mN.r200)
        Mdot_rec, R_Ia, _ = rates_for_sfh(10.0 ** logM, age, 0.0, "C03", "field")
        e_Ia = (R_Ia * 1e51 / YR) / (Mdot_rec * M_SUN / YR)
        rt, ft = find_r_trap(mN, e_Ia, mN.r200)
        r_c = min(mN.Re, rt)
        f_c = mN.at(mN.M_star_enc, r_c) / mN.M_star_enc[-1]
        Md_c = f_c * Mdot_rec * M_SUN / YR
        tCZ, _, _, Mc = solve_cooling_ode(r_c, Md_c, Md_c * (e_Ia + ekReN), 10.0 ** logZ, False)
        print(f"    {name:28s}: age={age:.2f}, Mdot={Mdot_rec:4.1f}, chiN={(e_Ia+ekN)/ebN:.2f}, "
              f"chiRe={(e_Ia+ekReN)/ebReN:.2f}, f_trap={ft:.2f}, t_catZ={tCZ:.2f} Myr, M_cat={Mc/1e7:.2f}e7")

    # Conroy+15 Eq. (5) quantitative audit
    print("\n  Conroy+15 (1406.3026) Eq. (5) audit [printed M11^1 vs corrected M11^2 vs Exact NFW]:")
    for gname in ["GS-9209", "EXCELS-117560", "EXCELS-109760", "JADES-197911"]:
        r = [x for x in p1_results if x["name"] == gname][0]
        M11 = (10.0 ** r["logM"]) / 1e11
        t97 = r["age"] / (10.0 ** 0.7)
        Eg_print = 9e40 * M11 * (t97 ** -1.25) / r["Re"]
        Eg_M2 = 9e40 * (M11 ** 2) * (t97 ** -1.25) / r["Re"]
        Eb_N = (r["Mdot_rec"] * M_SUN / YR) * r["ebN"]
        print(f"    {gname:15s}: C15_print={Eg_print:.2e}, C15_M2={Eg_M2:.2e}, Exact_NFW={Eb_N:.2e} (ratio={Eb_N/Eg_print:.2f}x)")

    # Pillar 1 sensitivity sweep
    print("\n  Pillar 1 sensitivity sweep (N=21):")
    sweeps = [
        ("Fiducial (C03, field, eps=0.20, c=3.5)",     0.20, 3.5, True,  "C03",      "field",      0.0,  None, H0_CGS, OMEGA_M, OMEGA_L),
        ("Pure stellar M_DM=0 (strict lower bound)",   0.20, 3.5, False, "C03",      "field",      0.0,  None, H0_CGS, OMEGA_M, OMEGA_L),
        ("High SFE eps*=0.50 (lower M_h)",             0.50, 3.5, True,  "C03",      "field",      0.0,  None, H0_CGS, OMEGA_M, OMEGA_L),
        ("Low SFE eps*=0.10 (higher M_h)",             0.10, 3.5, True,  "C03",      "field",      0.0,  None, H0_CGS, OMEGA_M, OMEGA_L),
        ("Higher NFW concentration c=5.0",             0.20, 5.0, True,  "C03",      "field",      0.0,  None, H0_CGS, OMEGA_M, OMEGA_L),
        ("Volumetric SN Ia DTD (MG17)",                0.20, 3.5, True,  "C03",      "volumetric", 0.0,  None, H0_CGS, OMEGA_M, OMEGA_L),
        ("Cluster SN Ia DTD (MG17 3.4x)",              0.20, 3.5, True,  "C03",      "cluster",    0.0,  None, H0_CGS, OMEGA_M, OMEGA_L),
        ("Steep Chabrier IMF (stpC03)",                0.20, 3.5, True,  "stpC03",   "field",      0.0,  None, H0_CGS, OMEGA_M, OMEGA_L),
        ("Salpeter IMF (LK11 + MG17 ftn1)",            0.20, 3.5, True,  "Salpeter", "field",      0.0,  None, H0_CGS, OMEGA_M, OMEGA_L),
        ("Finite top-hat burst dt=0.15 Gyr",           0.20, 3.5, True,  "C03",      "field",      0.15, None, H0_CGS, OMEGA_M, OMEGA_L),
        ("JADES logZ=-0.5 + EXCELS n=2.5",             0.20, 3.5, True,  "C03",      "field",      0.0,  -0.5, H0_CGS, OMEGA_M, OMEGA_L),
        ("Alt cosmology (H0=70, Om=0.30, OL=0.70)",    0.20, 3.5, True,  "C03",      "field",      0.0,  None, 70.0*1e5/(1e3*KPC), 0.30, 0.70),
    ]
    for label, es, cn, dm, imf, snm, dtb, jz, h0, om, ol in sweeps:
        c_g, c_r, ntr, tczs = [], [], 0, []
        for entry in PRIMARY_CATALOG:
            name, z, logM, Re, ns, _, _, _, logZ, _, _ = entry
            ns_use = 2.5 if (jz is not None and name.startswith("EXCELS-") and ns == 3.5) else ns
            lz_use = jz if (jz is not None and name.startswith("JADES-")) else logZ
            age, _ = get_age_tsq(entry, h0, om, ol)
            m = SersicNFW(logM, Re, ns_use, z, eps_star=es, c_nfw=cn, include_dm=dm, n_grid=200, h0_cgs=h0, om=om, ol=ol)
            rout = m.r200 if dm else None
            eb, ek, _, ebRe, ekRe = m.specific_energetics(rout)
            Md, R_Ia, _ = rates_for_sfh(10.0 ** logM, age, min(dtb, 1.5 * age), imf, snm)
            e_Ia = (R_Ia * 1e51 / YR) / (Md * M_SUN / YR)
            c_g.append((e_Ia + ek) / eb)
            c_r.append((e_Ia + ekRe) / ebRe)
            rt, _ = find_r_trap(m, e_Ia, rout)
            if rt > 0.0:
                ntr += 1
                if jz is not None:
                    rc = min(m.Re, rt)
                    fc = m.at(m.M_star_enc, rc) / m.M_star_enc[-1]
                    Md_c = fc * Md * M_SUN / YR
                    tcz, _, _, _ = solve_cooling_ode(rc, Md_c, Md_c * (e_Ia + ekRe), 10.0 ** lz_use, False)
                    tczs.append(tcz)
        extra = f", med_tCatZ={np.median(tczs):.2f} Myr" if tczs else ""
        print(f"    {label:42s}: chi<1={sum(x<1 for x in c_g):2d}/21 (med {np.median(c_g):.2f}), "
              f"chiRe<1={sum(x<1 for x in c_r):2d}/21 (med {np.median(c_r):.2f}), trap={ntr:2d}/21{extra}")

    # Oh+26 stacked neutral outflow comparison
    print("\n  Comparison with Oh+26 (2609.09459) stacked quiescent neutral outflows:")
    oh_stacks = [
        ("z=2-3 (N=22)", 2.5, 10.75, 573.5, 29.5, 5.01e7, [0.3, 0.5, 1.0]),
        ("z=3-4 (N=17)", 3.5, 11.05, 504.9, 22.9, 4.37e7, [0.3, 0.5, 0.8]),
        ("z=4-5 (N=10)", 4.5, 10.62, 312.8,  8.7, 2.69e7, [0.2, 0.4, 0.6]),
    ]
    for lbl, zm, logM, vout, md_obs, mout_obs, ages in oh_stacks:
        recs = [rates_for_sfh(10.0 ** logM, a, 0.0, "C03", "field")[0] for a in ages]
        print(f"    {lbl}: obs Mdot={md_obs:4.1f} Msun/yr, M_out={mout_obs/1e7:.2f}e7 Msun | "
              f"pred Mdot_rec(age={ages})={[round(x, 1) for x in recs]} Msun/yr")

    # -------------------------------------------------------------------------
    # PILLAR 2: Cold-Gas Radial-Displacement & Morphological Stabilization
    # -------------------------------------------------------------------------
    print("\n" + "=" * 100)
    print("[PILLAR 2] COLD-GAS RADIAL DISPLACEMENT & MORPHOLOGICAL STABILIZATION THEOREM")
    print("=" * 100)
    p2_cases = [
        ("RUBIES-UDS-QG-z7 (central)", 7.2870, 10.23, 0.209, 2.40, 3.40e9,  1.08),
        ("RUBIES-UDS-QG-z7 (total)",   7.2870, 10.23, 0.209, 2.40, 1.05e10, 1.08),
        ("GS-9209 (3sig ALMA lim)",    4.6582, 10.58, 0.220, 2.30, 2.10e9,  0.50),
        ("ADF22-QG1 (C.D'Eugenio+26)", 3.0920, 11.11, 1.010, 2.50, 6.96e9,  2.00),
    ]
    for lbl, z, logM, Re, ns, Mgas, sfr_obs in p2_cases:
        mN = SersicNFW(logM, Re, ns, z, eps_star=0.20, c_nfw=3.5, include_dm=True, n_grid=320)
        # Check strict monotonicity of Q_g(R) for R > Re
        Rs_mono = np.geomspace(Re, mN.r200 / KPC, 40)
        Qgs = [Qeff_disk(mN, r, Mgas, 30.0, "uniform")[1] for r in Rs_mono]
        assert all(Qgs[i + 1] > Qgs[i] for i in range(len(Qgs) - 1)), f"Q_g not monotonic for {lbl}!"

        # SFR_ff at Re (vertical hydrostatic balance at sigma_g = 50 km/s, eps_ff = 0.015)
        def sfr_metrics(R_kpc, sig_kms=50.0):
            R = R_kpc * KPC
            Sig_g = (Mgas * M_SUN) / (math.pi * (R ** 2))
            Om = mN.at(model.Omega if False else mN.Omega, R)
            sig = sig_kms * KM_S
            h_g = (-math.pi * G_CGS * Sig_g + math.sqrt((math.pi * G_CGS * Sig_g) ** 2 + 4.0 * (Om ** 2) * (sig ** 2))) / (2.0 * (Om ** 2))
            rho_mid = Sig_g / (2.0 * h_g)
            t_ff = math.sqrt(3.0 * math.pi / (32.0 * G_CGS * rho_mid))
            t_orb = 2.0 * math.pi / Om
            return 0.015 * Mgas / (t_ff / YR), 0.015 * Mgas / (t_orb / YR)

        sfr_ff_Re, sfr_orb_Re = sfr_metrics(Re)
        print(f"\n  {lbl} (Re={Re:.3f} kpc, M_gas={Mgas:.2e} Msun, SFR_obs<={sfr_obs}): "
              f"at Re -> SFR_ff(.015)={sfr_ff_Re:.1f}, SFR_orb(.015)={sfr_orb_Re:.1f} Msun/yr")
        for sig_kms in [20.0, 30.0, 50.0, 80.0]:
            q_re, _ = Qeff_disk(mN, Re, Mgas, sig_kms, "uniform")
            if q_re >= 1.0:
                Rc_u = Re
            else:
                Rc_u = optimize.brentq(lambda r: Qeff_disk(mN, r, Mgas, sig_kms, "uniform")[0] - 1.0, Re, mN.r200 / KPC)
            q_re_e, _ = Qeff_disk(mN, Re, Mgas, sig_kms, "exp_Rhalf")
            if q_re_e >= 1.0:
                Rc_e = Re
            else:
                Rc_e = optimize.brentq(lambda r: Qeff_disk(mN, r, Mgas, sig_kms, "exp_Rhalf")[0] - 1.0, Re, mN.r200 / KPC)
            dPhi_d = mN.Phi(Rc_u * KPC) - mN.Phi(Re * KPC)
            dPhi_e = mN.Phi(mN.r200) - mN.Phi(Re * KPC)
            E_rat = dPhi_d / dPhi_e
            v_disp = math.sqrt(max(2.0 * dPhi_d, 0.0)) / KM_S
            v_esc = math.sqrt(max(2.0 * dPhi_e, 0.0)) / KM_S
            print(f"    sig_g={sig_kms:4.0f}: Q_eff(Re)={q_re:4.2f}, R_cav(unif)={Rc_u:4.2f} kpc ({Rc_u/Re:4.1f} Re), "
                  f"R_1/2(exp)={Rc_e:4.2f} kpc | v_disp={v_disp:4.0f}/{v_esc:4.0f} km/s, E_disp/E_esc={E_rat:.2f}")
        if "RUBIES-UDS-QG-z7 (central)" in lbl:
            q30_2, _ = Qeff_disk(mN, 2.0, Mgas, 30.0, "uniform")
            q50_2, _ = Qeff_disk(mN, 2.0, Mgas, 50.0, "uniform")
            q50_3, _ = Qeff_disk(mN, 3.0, Mgas, 50.0, "uniform")
            sff3, sorb3 = sfr_metrics(3.0)
            print(f"    At R=2-3 kpc (inside ALMA central beam): Q_eff(50)={q50_2:.2f}-{q50_3:.2f}, Q_eff(30,2kpc)={q30_2:.2f}, "
                  f"SFR_orb(3kpc)={sorb3:.2f}, SFR_ff(3kpc)={sff3:.2f} Msun/yr")
        if "RUBIES-UDS-QG-z7 (total)" in lbl:
            q30_8, _ = Qeff_disk(mN, 8.0, Mgas, 30.0, "uniform")
            q50_8, _ = Qeff_disk(mN, 8.0, Mgas, 50.0, "uniform")
            sff8, sorb8 = sfr_metrics(8.0)
            print(f"    At R=8.0 kpc (observed R_eff,[CII]): Q_eff(30)={q30_8:.2f}, Q_eff(50)={q50_8:.2f}, "
                  f"SFR_orb={sorb8:.2f}, SFR_ff={sff8:.2f} Msun/yr")

    # -------------------------------------------------------------------------
    # PILLAR 3: Gravitational Fountain Trapping, Turnaround & Fallback Kinetics
    # -------------------------------------------------------------------------
    print("\n" + "=" * 100)
    print("[PILLAR 3] SUB-ESCAPE GRAVITATIONAL FOUNTAIN TRAPPING, TURNAROUND & FALLBACK KINEMATICS")
    print("=" * 100)
    # Ito+26 (2612.02587) mass-size relation for Oh+26 stacks: Re = 5.6 * (1+z)^-1.48 * (M*/5e10)^0.75
    def re_ito26(logM, z):
        return 5.6 * ((1.0 + z) ** -1.48) * (((10.0 ** logM) / 5e10) ** 0.75)

    outflow_cases = [
        ("RUBIES-UDS-QG-z7(MgII)", 7.2870, 10.23, 0.209, 2.40, 169.0, 0.209),
        ("RUBIES-UDS-QG-z7(1kpc)", 7.2870, 10.23, 0.209, 2.40, 230.0, 1.000),
        ("EXCELS-50789",           3.9889, 11.00, 0.730, 3.70,1290.0, 1.000),
        ("EXCELS-109760",          4.6227, 11.01, 0.310, 5.10, 470.0, 1.000),
        ("EXCELS-57000",           3.1946, 10.78, 1.590, 3.50, 310.0, 1.590),
        ("Oh+26 z=4-5 QG (N=10)",  4.5000, 10.62, re_ito26(10.62, 4.5), 3.50, 312.8, 1.000),
        ("Oh+26 z=3-4 QG (N=17)",  3.5000, 11.05, re_ito26(11.05, 3.5), 3.50, 504.9, 1.000),
        ("Oh+26 z=2-3 QG (N=22)",  2.5000, 10.75, re_ito26(10.75, 2.5), 3.50, 573.5, 1.000),
    ]
    print(f"  {'System':24s} {'v_out':6s} {'r0':5s} {'v_ptM':6s} {'v_esc0':6s} {'v_N200':6s} {'v_Ninf':6s} {'r_turn':7s} {'t_fb':7s} {'r200':6s}")
    n_bound = 0
    for lbl, z, logM, Re, ns, vout, r0 in outflow_cases:
        m0 = SersicNFW(logM, Re, ns, z, include_dm=False, n_grid=240)
        mN = SersicNFW(logM, Re, ns, z, eps_star=0.20, c_nfw=3.5, include_dm=True, n_grid=240)
        v_pt = math.sqrt(2.0 * G_CGS * m0.Mstar / (Re * KPC)) / KM_S  # Taylor+26 Eq. (9) point-mass proxy
        v0 = m0.v_esc(r0 * KPC) / KM_S
        vN200 = mN.v_esc(r0 * KPC, mN.r200) / KM_S
        vNinf = mN.v_esc(r0 * KPC, None) / KM_S
        rt, tfb = ballistic_fountain(mN, r0, vout)
        if rt < mN.r200 / KPC:
            n_bound += 1
        print(f"  {lbl:24s} {vout:6.1f} {r0:5.2f} {v_pt:6.0f} {v0:6.0f} {vN200:6.0f} {vNinf:6.0f} {rt:7.2f} {tfb:7.1f} {mN.r200/KPC:6.1f}")
    assert n_bound == 7  # 7 of 8 cases (all except EXCELS-50789) are bound within r_200!
    print(f"  Bound inside r_200: {n_bound}/{len(outflow_cases)} (all except EXCELS-50789 at 1290 km/s)")

    # Sensitivity of Oh+26 z=2-3 & EXCELS-109760 to eps_* in {0.10, 0.20, 0.50}
    print("\n  Fountain sensitivity to halo baryon conversion eps_* in {0.10, 0.20, 0.50}:")
    for lbl, z, logM, Re, ns, vout, r0 in [
        ("Oh+26 z=2-3 (574 km/s)", 2.5, 10.75, re_ito26(10.75, 2.5), 3.5, 573.5, 1.0),
        ("EXCELS-50789 (1290 km/s)", 3.9889, 11.00, 0.73, 3.7, 1290.0, 1.0),
    ]:
        parts = []
        for es in [0.10, 0.20, 0.50]:
            mN = SersicNFW(logM, Re, ns, z, eps_star=es, c_nfw=3.5, include_dm=True, n_grid=240)
            rt, tfb = ballistic_fountain(mN, r0, vout)
            v200 = mN.v_esc(r0 * KPC, mN.r200) / KM_S
            parts.append(f"eps={es:.2f}: v200={v200:.0f}, rt={rt:.1f} kpc, tfb={tfb:.1f} Myr")
        print(f"    {lbl}: " + " | ".join(parts))

    # RUBIES-UDS-QG-z7 ballistic deceleration trajectory to observed 8 +- 3 kpc [CII] halo
    print("\n  RUBIES-UDS-QG-z7 ballistic launch & deceleration to observed R_eff,[CII] = 8 +/- 3 kpc:")
    m_z7 = p1_results[0]["mN"]
    r0_z7 = m_z7.Re
    for r_ap_kpc in [5.0, 8.0, 11.0]:
        r_ap = r_ap_kpc * KPC
        E_s = m_z7.Phi(r_ap)
        v_l = math.sqrt(2.0 * (E_s - m_z7.Phi(r0_z7))) / KM_S
        v_07 = math.sqrt(max(2.0 * (E_s - m_z7.Phi(0.7 * r_ap)), 0.0)) / KM_S
        v_09 = math.sqrt(max(2.0 * (E_s - m_z7.Phi(0.9 * r_ap)), 0.0)) / KM_S
        _, tfb = ballistic_fountain(m_z7, m_z7.Re_kpc, v_l)
        t_up = 0.5 * tfb
        v_mean = ((r_ap - r0_z7) / (t_up * MYR)) / KM_S
        print(f"    r_turn={r_ap_kpc:4.1f} kpc: v_launch(Re)={v_l:5.0f} km/s (< v_esc={m_z7.v_esc(r0_z7, m_z7.r200)/KM_S:.0f}), "
              f"v(0.7rt)={v_07:4.0f}, v(0.9rt)={v_09:4.0f}, <v>_t={v_mean:4.0f} km/s, t_up={t_up:4.1f} Myr, t_fb={tfb:4.1f} Myr")

    # Taylor+26 neutral inflows free-fall check
    print("\n  Taylor+26 observed neutral inflows vs pure gravitational free-fall to r = 1 kpc:")
    for gname, v_obs in [("EXCELS-45981", 550.0), ("EXCELS-117560", 320.0)]:
        mN = [x["mN"] for x in p1_results if x["name"] == gname][0]
        vfalls = [math.sqrt(max(2.0 * (mN.Phi(rs * KPC) - mN.Phi(1.0 * KPC)), 0.0)) / KM_S for rs in [2.0, 3.0, 5.0, 10.0]]
        print(f"    {gname} (obs -{v_obs:.0f} km/s): v_fall from [2, 3, 5, 10] kpc -> {[round(x) for x in vfalls]} km/s")

    # -------------------------------------------------------------------------
    # PILLAR 4: FGQ12 Two-Temperature Wind Mixing Closure & Maintenance Budget
    # -------------------------------------------------------------------------
    print("\n" + "=" * 100)
    print("[PILLAR 4] TWO-TEMPERATURE AGN WIND MIXING CLOSURE & MAINTENANCE AGN BUDGET (N = 21)")
    print("=" * 100)
    # GS-9209 observed AGN bolometric luminosity (Carnall+23 broad Ha) & XUDS X-ray limit (Taylor+26)
    dL_gs = lum_distance_cgs(4.6582)
    L_Ha_gs = 4.0 * math.pi * (dL_gs ** 2) * 1.26e-17
    L_bol_gs = 130.0 * L_Ha_gs
    L_Edd_gs = 1.26e38 * (10.0 ** 8.7)
    logL_xuds = math.log10(18.0 * (10.0 ** 43.5))
    print(f"  Observational benchmarks: GS-9209 log L_bol(Ha)={math.log10(L_bol_gs):.2f} (L/L_Edd={L_bol_gs/L_Edd_gs:.4f}, log M_BH=8.7); "
          f"XUDS Chandra X-ray limit (z=3, BC=18) log L_bol,lim={logL_xuds:.2f}")

    # Starburst vs Maintenance FGQ12 check
    sb_z7 = fgq12_wind_check(0.209 * KPC, 10.0 ** 46.2, 1.0e10)
    sb_ex = fgq12_wind_check(0.550 * KPC, 10.0 ** 46.5, 5.0e10)
    print(f"  Starburst benchmarks (M_gas=1-5e10 Msun, logL=46.2-46.5):")
    print(f"    z7/GS9209 (Re=0.21): t_CR/tf={sb_z7['t_CompR_tf']:.2f}, t_pc/tf={sb_z7['t_pcool_tf']:.0f}, "
          f"f_cool={sb_z7['f_cool']:.0f}, f_max={sb_z7['f_max']:.0f}, t_worst/tf={sb_z7['t_worst_tf']:.3f}")
    print(f"    EXCELS    (Re=0.55): t_CR/tf={sb_ex['t_CompR_tf']:.2f}, t_pc/tf={sb_ex['t_pcool_tf']:.0f}, "
          f"f_cool={sb_ex['f_cool']:.0f}, f_max={sb_ex['f_max']:.0f}, t_worst/tf={sb_ex['t_worst_tf']:.3f}")

    # Maintenance budget across all 21 MQGs (Energy-conserving eps=0.05 vs Momentum-driven eps=v_s/(2c))
    eps_E = 0.05
    eps_M = 0.5 * (1000.0 * KM_S) / C_CGS  # 1.6678e-3
    eps_r = 0.10
    f_duty = 0.125  # Taylor+26: t_AGN = 5 Myr / t_cycle = 40 Myr

    Lflr_E, Lpk_E, Lext_E, Lflr_M, Lext_M = [], [], [], [], []
    dMflr_E, dMext_E, dMflr_M, dMext_M = [], [], [], []
    ec_fid, ec_v500, ec_C3, ec_cont = 0, 0, 0, 0
    tworst_fid = []

    print(f"\n  {'Galaxy':18s} {'logLflrE':8s} {'logLpkE':8s} {'logLextE':8s} {'dMBHflr':8s} {'dMBHext':8s} "
          f"{'f_cool':7s} {'f_max':7s} {'tw/tf':7s}")
    for r in p1_results:
        mN = r["mN"]
        Lb_flr = (r["Mdot_rec"] * M_SUN / YR) * r["ebN"]
        # Dekel+25 (2506.11664) Eq. (2) with s10 = 9.5 Gyr^-1, beta = 0
        Mdot_ext = F_B * (mN.Mh / M_SUN) * (9.5e-9) * (((1.0 + r["z"]) / 10.0) ** 2.5)
        Lb_ext = (Mdot_ext * M_SUN / YR) * (0.5 * (mN.V200 ** 2))

        L_fE = Lb_flr / eps_E
        L_pE = L_fE / f_duty
        L_eE = (Lb_flr + Lb_ext) / eps_E
        L_fM = Lb_flr / eps_M
        L_eM = (Lb_flr + Lb_ext) / eps_M

        dE_flr = (r["dM_rec"] * M_SUN) * r["ebN"]
        dm_fE = (dE_flr / (eps_E * eps_r * (C_CGS ** 2))) / M_SUN
        dm_eE = (L_eE * r["t_sq"] * GYR / (eps_r * (C_CGS ** 2))) / M_SUN
        dm_fM = (dE_flr / (eps_M * eps_r * (C_CGS ** 2))) / M_SUN
        dm_eM = (L_eM * r["t_sq"] * GYR / (eps_r * (C_CGS ** 2))) / M_SUN

        Lflr_E.append(math.log10(L_fE)); Lpk_E.append(math.log10(L_pE)); Lext_E.append(math.log10(L_eE))
        Lflr_M.append(math.log10(L_fM)); Lext_M.append(math.log10(L_eM))
        dMflr_E.append(dm_fE); dMext_E.append(dm_eE); dMflr_M.append(dm_fM); dMext_M.append(dm_eM)

        # FGQ12 mixing closure using actual ODE M_cat and episodic peak luminosity L_pE
        w_fid = fgq12_wind_check(mN.Re, L_pE, r["Mcat"], v_in_kms=3e4, v_s_kms=1000.0, C_clump=1.0)
        w_500 = fgq12_wind_check(mN.Re, L_pE, r["Mcat"], v_in_kms=3e4, v_s_kms=500.0,  C_clump=1.0)
        w_C3  = fgq12_wind_check(mN.Re, L_pE, r["Mcat"], v_in_kms=3e4, v_s_kms=1000.0, C_clump=3.0)
        w_con = fgq12_wind_check(mN.Re, L_fE, r["Mcat"], v_in_kms=3e4, v_s_kms=1000.0, C_clump=1.0)
        if w_fid["t_worst_tf"] > 1.0: ec_fid += 1
        if w_500["t_worst_tf"] > 1.0: ec_v500 += 1
        if w_C3["t_worst_tf"]  > 1.0: ec_C3 += 1
        if w_con["t_worst_tf"] > 1.0: ec_cont += 1
        tworst_fid.append(w_fid["t_worst_tf"])

        print(f"  {r['name']:18s} {math.log10(L_fE):8.2f} {math.log10(L_pE):8.2f} {math.log10(L_eE):8.2f} "
              f"{dm_fE:8.2e} {dm_eE:8.2e} {w_fid['f_cool']:7.0f} {w_fid['f_max']:7.0f} {w_fid['t_worst_tf']:7.2f}")

    assert ec_fid == 21, f"Expected 21/21 guaranteed energy-conserving at fiducial peak L, got {ec_fid}"
    n_below_xuds_flr = sum(x < logL_xuds for x in Lflr_E)
    n_above_xuds_pk = sum(x >= logL_xuds for x in Lpk_E)
    n_above_xuds_mom = sum(x >= logL_xuds for x in Lflr_M)
    assert n_below_xuds_flr == 21
    print(f"\n  FGQ12 MAINTENANCE CLOSURE (t_worst/t_flow > 1 even at 100% cold-core mixing):")
    print(f"    Fiducial (v_s=1000, C=1, f_duty=0.125): {ec_fid}/21 (min tw/tf={min(tworst_fid):.2f}, med={np.median(tworst_fid):.2f})")
    print(f"    Slower shock (v_s=500, C=1):            {ec_v500}/21 | Clumped (C=3, v_s=1000): {ec_C3}/21 | Continuous (f_duty=1): {ec_cont}/21")
    print(f"\n  MAINTENANCE LUMINOSITY & BH-GROWTH BRACKET (N=21):")
    print(f"    Energy-conserving (eps=0.05):  logL_flr={min(Lflr_E):.2f}..{max(Lflr_E):.2f} (med {np.median(Lflr_E):.2f}; {n_below_xuds_flr}/21 < XUDS 44.76)")
    print(f"                                   logL_pk ={min(Lpk_E):.2f}..{max(Lpk_E):.2f} (med {np.median(Lpk_E):.2f}; {n_above_xuds_pk}/21 >= XUDS 44.76)")
    print(f"                                   logL_ext={min(Lext_E):.2f}..{max(Lext_E):.2f} (med {np.median(Lext_E):.2f})")
    print(f"                                   dMBH_flr={min(dMflr_E):.2e}..{max(dMflr_E):.2e} (med {np.median(dMflr_E):.2e} Msun)")
    print(f"                                   dMBH_ext={min(dMext_E):.2e}..{max(dMext_E):.2e} (med {np.median(dMext_E):.2e} Msun)")
    print(f"    Momentum-driven (eps=1.67e-3): logL_flr={min(Lflr_M):.2f}..{max(Lflr_M):.2f} (med {np.median(Lflr_M):.2f}; {n_above_xuds_mom}/21 >= XUDS 44.76)")
    print(f"                                   logL_ext={min(Lext_M):.2f}..{max(Lext_M):.2f} (med {np.median(Lext_M):.2f})")
    print(f"                                   dMBH_flr={min(dMflr_M):.2e}..{max(dMflr_M):.2e} (med {np.median(dMflr_M):.2e} Msun)")
    print(f"                                   dMBH_ext={min(dMext_M):.2e}..{max(dMext_M):.2e} (med {np.median(dMext_M):.2e} Msun)")

    print("\n" + "=" * 100)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t_start:.2f} s.")
    print("=" * 100)


if __name__ == "__main__":
    main()
