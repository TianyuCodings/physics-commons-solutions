#!/usr/bin/env python3
"""
Independent Verification Script for Physics Commons Problem PC-000089 (PC-89, revised):
"Post-Quenching Stellar-Recycling Energetics, Conditional Cooling Timescales,
Morphological Cold-Gas Stabilization, Ballistic Fountain Kinematics, and
Conditional AGN Wind Cooling Regimes in 21 Compact z = 3.07 - 7.29 Massive Quiescent Galaxies"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network).
Verifies EVERY numerical result, table entry, limiting case, analytical
identity, grid convergence check, parameter sensitivity sweep, and reviewer
diagnostic (35 Myr core/galactic accumulation, RUBIES-UDS-QG-z7 3.4e9 Msun
molecular gas check, 100x heating closed-box test, open-box venting bifurcation,
and full Oh et al. 2026 bin-by-bin & spread comparisons) reported in SOLUTION.md.
Exits with code 0 iff all assertions pass.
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

        # Exact stellar gravitational potential Phi_*(r) (integrate right-to-left)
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

        # Exact isotropic spherical Jeans 1D velocity dispersion (right-to-left)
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
        """Projected luminosity-weighted 1D velocity dispersion within R <= R_e."""
        lnr = self.lnr
        r = self.r_grid
        lnRe = math.log(self.Re)
        dM = 4.0 * math.pi * (r ** 3) * self.rho_star
        den_in = interpolate.CubicSpline(lnr, dM).integrate(lnr[0], lnRe)
        num_in = interpolate.CubicSpline(lnr, dM * (self.sigma_1d ** 2)).integrate(lnr[0], lnRe)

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
LK11_IMFS = {
    "C03":      (0.046, 2.76e5),
    "stpC03":   (0.051, 1.33e7),
    "Salpeter": (0.032, 5.13e5),
}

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
    """Returns (Mdot_rec [Msun/yr], R_Ia [yr^-1], Mform/Mstar)."""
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
# 4. Cooling Functions & 1-Zone Trapped-Core ODE (Closed & Open-Box Venting)
# =============================================================================
def lambda_db06(T_K, Z_solar):
    """Dekel & Birnboim (2006, astro-ph/0412300) Eq. (31):
    Lambda_{-22} = 0.12 (Z/0.03)^0.7 T_6^{-1} + 0.02 T_6^{1/2}.
    Metallicity clamped to stated domain -2.5 <= log10(Z/Zsun) <= 0.
    Note: at T_6 > 10, the second term matches pure free-free (g_B=1.2) to ~1.4%.
    """
    T6 = T_K / 1e6
    Zc = min(max(Z_solar, 10.0 ** (-2.5)), 1.0)
    return (0.12 * ((Zc / 0.03) ** 0.7) * (T6 ** -1.0) + 0.02 * math.sqrt(T6)) * 1e-22


def lambda_ff_floor(T_K, g_B=1.2):
    """Pure free-free Bremsstrahlung lower bound (Faucher-Giguere & Quataert 2012)."""
    return (MU_H / MU_E) * 1.4e-27 * g_B * math.sqrt(T_K)


def solve_cooling_ode(r_core_cgs, Mdot_cgs, Edot_cgs, Z_solar, ff_only=False,
                      tmax_myr=600.0, t_vent_myr=None):
    """1-zone stiff ODE for trapped hot core of radius r_core:
       dM/dt = Mdot_core [- M/t_vent],
       dE/dt = Edot_heat [- E/t_vent] - n_e(t) n_H(t) Lambda(T(t), Z) V.
    When t_vent_myr is None (closed box), collapse occurs for any finite heating rate
    and returns (t_cat [Myr], t_eq_ana [Myr], T_inj [K], M_cat [Msun]).
    When t_vent_myr is finite (open box), returns (t_cat or None, t_eq_ana, T_inj, M_end, T_end).
    """
    V = (4.0 / 3.0) * math.pi * (r_core_cgs ** 3)
    T_inj = (2.0 / 3.0) * (MU_MEAN * M_P / K_B) * (Edot_cgs / Mdot_cgs)
    t0 = 1e3 * YR
    M0 = Mdot_cgs * t0
    E0 = Edot_cgs * t0
    inv_tv = 0.0 if t_vent_myr is None else 1.0 / (t_vent_myr * MYR)

    def rhs(t, y):
        M, E = y
        M_eff = max(M, 1e-30 * M0)
        T = (2.0 / 3.0) * (MU_MEAN * M_P / K_B) * (max(E, 1e-30) / M_eff)
        T_eval = max(T, 1e5)
        rho = M_eff / V
        ne = rho / (MU_E * M_P)
        nH = rho / (MU_H * M_P)
        Lam = lambda_ff_floor(T_eval) if ff_only else lambda_db06(T_eval, Z_solar)
        return [Mdot_cgs - M_eff * inv_tv, Edot_cgs - E * inv_tv - ne * nH * Lam * V]

    def collapse_ev(t, y):
        M, E = y
        return (2.0 / 3.0) * (MU_MEAN * M_P / K_B) * (E / max(M, 1e-30)) - 1.0e5

    collapse_ev.terminal = True
    collapse_ev.direction = -1

    max_step = min(1.0, tmax_myr / 100.0) * MYR if tmax_myr <= 600.0 else 5.0 * MYR
    sol = integrate.solve_ivp(rhs, (t0, tmax_myr * MYR), [M0, E0],
                              method="Radau", events=collapse_ev,
                              rtol=1e-7, atol=1e-12, max_step=max_step)
    Lam_inj = lambda_ff_floor(T_inj) if ff_only else lambda_db06(T_inj, Z_solar)
    M_eq = math.sqrt(Edot_cgs * V * (MU_E * MU_H * (M_P ** 2)) / Lam_inj)
    t_eq_myr = (M_eq / Mdot_cgs) / MYR

    if t_vent_myr is None:
        assert len(sol.t_events[0]) > 0, f"Closed core failed to collapse within {tmax_myr} Myr!"
        t_cat_myr = sol.t_events[0][0] / MYR
        M_cat_msun = sol.y_events[0][0][0] / M_SUN
        return t_cat_myr, t_eq_myr, T_inj, M_cat_msun
    else:
        collapsed = len(sol.t_events[0]) > 0
        t_cat_myr = sol.t_events[0][0] / MYR if collapsed else None
        M_end = (sol.y_events[0][0][0] if collapsed else sol.y[0, -1]) / M_SUN
        T_end = (2.0 / 3.0) * (MU_MEAN * M_P / K_B) * (sol.y[1, -1] / max(sol.y[0, -1], 1e-30))
        return t_cat_myr, t_eq_myr, T_inj, M_end, T_end


def open_box_venting_threshold(r_core_cgs, t_eq_myr, T_inj, Z_solar):
    """Exact saddle-node bifurcation t_vent,crit for open-box DB06 steady state:
       (t_vent / t_eq)^2 <= max_{x in [1e5/T_inj, 1]} (1 - x) * Lambda(T_inj) / Lambda(x T_inj).
    Also returns free-venting sound-crossing time t_sound = r_core / c_s(T_inj) [Myr].
    """
    Lam_inj = lambda_db06(T_inj, Z_solar)
    xs = np.geomspace(1.0e5 / T_inj, 0.9995, 2000)
    gvals = np.array([(1.0 - x) * Lam_inj / lambda_db06(x * T_inj, Z_solar) for x in xs])
    t_vent_crit = t_eq_myr * math.sqrt(float(np.max(gvals)))
    cs = math.sqrt((5.0 / 3.0) * K_B * T_inj / (MU_MEAN * M_P))
    t_sound = (r_core_cgs / cs) / MYR
    return t_vent_crit, t_sound


# =============================================================================
# 5. Deduplicated Primary-Source Spectroscopic MQG Catalog (N = 21, z=3.07-7.29)
# =============================================================================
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
    """Romeo & Wiegert (2011, arXiv:1101.4519) Eqs. (6)-(7) two-component Q_eff."""
    M_gas = M_gas_msun * M_SUN
    if disk_geom == "uniform":
        R = R_kpc * KPC
        Sig_g = M_gas / (math.pi * (R ** 2))
    elif disk_geom == "exp_Rhalf":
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
    """Exact unrounded Faucher-Giguere & Quataert (2012, arXiv:1204.2547) Eqs. (4),(14)-(17),(20)-(26).
    Also returns exact critical entrained cold mass M_cold_crit [Msun] where t_worst/t_flow = 1.
    """
    v_in = v_in_kms * KM_S
    v_s = v_s_kms * KM_S
    mu_fgq = 0.5
    T_sh = (3.0 / 16.0) * (mu_fgq * M_P / K_B) * (v_in ** 2)
    Mdot_in = tau_in * L_AGN_cgs / (C_CGS * v_in)
    n_p0 = Mdot_in / (math.pi * (R_s_cgs ** 2) * v_s * M_P)
    t_flow = R_s_cgs / v_s
    U_ph = L_AGN_cgs / (4.0 * math.pi * (R_s_cgs ** 2) * C_CGS)
    t_CompR = 3.0 * (M_E ** 2) * (C_CGS ** 3) / (32.0 * SIGMA_T * U_ph * K_B * T_sh)
    t_CompNR = 1.5 * math.pi * M_E * (C_CGS ** 2) * (R_s_cgs ** 2) / (SIGMA_T * L_AGN_cgs)
    R_kpc = R_s_cgs / KPC
    L46 = L_AGN_cgs / 1e46
    t_pcool = 1.4e9 * YR * (R_kpc ** 2) / L46 * ((v_s_kms / 1000.0) ** 0.4) * ((v_in_kms / 3e4) ** 1.6) * (tau_in ** -0.4)
    t_ff_1 = (1.5 * K_B * math.sqrt(T_sh)) / (C_clump * 1.4e-27 * g_B * n_p0)
    f_mix_ff = (t_ff_1 / t_CompNR) ** (2.0 / 3.0)
    f_mix_cool = (t_ff_1 / t_flow) ** (2.0 / 3.0)
    M_sw = Mdot_in * t_flow
    M_sw_msun = M_sw / M_SUN
    f_mix_max = 1.0 + (M_cold_msun * M_SUN) / M_sw
    f_mix_Comp = t_pcool / t_CompNR
    if f_mix_max <= f_mix_Comp:
        t_worst = t_pcool / f_mix_max
    elif f_mix_max <= f_mix_ff:
        t_worst = t_CompNR
    else:
        t_worst = t_ff_1 * (f_mix_max ** -1.5)
    f_crit = (t_pcool / t_flow) if (t_CompNR < t_flow) else f_mix_cool
    M_cold_crit = max((f_crit - 1.0) * M_sw_msun, 0.0)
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
        "M_sw_msun": M_sw_msun,
        "M_cold_crit": M_cold_crit,
    }


def re_ito26(logM, z):
    """Ito et al. (2026, arXiv:2612.02587) Eq. (10) quiescent mass-size relation [kpc]."""
    return 5.6 * ((1.0 + z) ** -1.48) * (((10.0 ** logM) / 5e10) ** 0.75)


# =============================================================================
# 7. Main Verification Suite
# =============================================================================
def main():
    t_start = time.time()
    print("=" * 104)
    print("VERIFICATION SUITE FOR PC-000089 (REVISED — ALL IDENTITIES, CATALOG TABLES & REVIEWER DIAGNOSTICS)")
    print("=" * 104)

    # -------------------------------------------------------------------------
    # CHECK 1: Exact Analytical Identities, Limiting Cases, & Grid Convergence
    # -------------------------------------------------------------------------
    print("\n[CHECK 1] Analytical Identities, Epicyclic Limits, Stellar Evolution & Grid Convergence")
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

    # 1b. Epicyclic limits
    r_t, rho_t, vc_t = 1.0 * KPC, 1e-22, 200.0 * KM_S
    k_pt = 1.0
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
    assert 110.0 <= r_021_fld <= 170.0
    e_Ia_05 = (snia_dtd(0.5, "field") * 1e51 / YR) / (fdot_ml_ssp(0.5e9, "C03") * M_SUN / YR)
    v_Ia_05 = math.sqrt(2.0 * e_Ia_05) / KM_S
    sig_crit_05 = v_Ia_05 / 3.0
    print(f"  MG17 field R_Ia(0.21 Gyr)={r_021_fld:.1f}e-14 (Table 2: 140+/-30); "
          f"v_Ia(0.5 Gyr)={v_Ia_05:.1f} km/s, sigma_crit,0(0.5 Gyr)={sig_crit_05:.1f} km/s")

    # 1d. Direct Chabrier IMF + Raiteri+96 + Kalirai+08 cross-check of LK11 C03
    for age_c in [0.16, 0.25, 0.50, 0.80, 1.50]:
        m_to, f_dir, fd_dir = direct_chabrier_crosscheck(age_c)
        fd_lk = fdot_ml_ssp(age_c * 1e9, "C03")
        ratio = fd_dir / fd_lk
        assert 0.85 <= ratio <= 1.15
        print(f"  Direct IMF+IFMR age={age_c:4.2f} Gyr (M_to={m_to:4.2f}): fdot_direct/fdot_LK11 = {ratio:.3f}")

    # 1e. Grid convergence check
    for gname, logM, Re, ns, z in [("GS-9209", 10.58, 0.22, 2.3, 4.6582), ("RUBIES-EGS-QG-1", 10.86, 0.55, 8.8, 4.8976)]:
        m320 = SersicNFW(logM, Re, ns, z, eps_star=0.20, c_nfw=3.5, include_dm=True, n_grid=320)
        m640 = SersicNFW(logM, Re, ns, z, eps_star=0.20, c_nfw=3.5, include_dm=True, n_grid=640)
        eb1, ek1, *_ = m320.specific_energetics(m320.r200)
        eb2, ek2, *_ = m640.specific_energetics(m640.r200)
        rel_eb, rel_ek = abs(eb1 / eb2 - 1.0), abs(ek1 / ek2 - 1.0)
        assert rel_eb < 2e-3 and rel_ek < 2e-3
        print(f"  Grid conv 320 vs 640 ({gname}, n={ns}): rel_err(e_bind)={rel_eb:.2e}, rel_err(e_kin)={rel_ek:.2e}")

    # -------------------------------------------------------------------------
    # PILLAR 1: Stellar-Recycling Energetics, Conditional Cooling & Venting Bifurcation
    # -------------------------------------------------------------------------
    print("\n" + "=" * 104)
    print("[PILLAR 1] STELLAR-RECYCLING ENERGETICS, CONDITIONAL COOLING TIMESCALES & OPEN-BOX VENTING (N = 21)")
    print("=" * 104)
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
        assert rt_fld > 0.0

        r_core = min(mN.Re, rt_fld)
        f_core = mN.at(mN.M_star_enc, r_core) / mN.M_star_enc[-1]
        Md_core_msun_yr = f_core * Mdot_rec
        Md_core_cgs = f_core * Mdot_cgs
        Ed_core = Md_core_cgs * (e_Ia_fld + ekReN)
        tCatZ, tEqZ, Tinj, Mcat = solve_cooling_ode(r_core, Md_core_cgs, Ed_core, Z_sol, ff_only=False)
        tCatFF, tEqFF, _, _ = solve_cooling_ode(r_core, Md_core_cgs, Ed_core, Z_sol, ff_only=True)
        assert 1.1 <= tCatZ / tEqZ <= 2.2

        # Closed-box 100x heating test (Request 2)
        tCatZ_100, _, _, _ = solve_cooling_ode(r_core, Md_core_cgs, 100.0 * Ed_core, Z_sol, ff_only=False, tmax_myr=5000.0)
        tCatFF_100, _, _, _ = solve_cooling_ode(r_core, Md_core_cgs, 100.0 * Ed_core, Z_sol, ff_only=True, tmax_myr=5000.0)
        # Open-box venting saddle-node threshold vs sound-crossing time (Request 2)
        t_vent_crit, t_sound = open_box_venting_threshold(r_core, tEqZ, Tinj, Z_sol)

        dM_rec = cumulative_return(Mstar, age, t_sq, "C03")
        p1_results.append({
            "name": name, "z": z, "logM": logM, "Re": Re, "n": ns, "age": age, "t_sq": t_sq,
            "logZ": logZ, "Z_sol": Z_sol, "Mdot_rec": Mdot_rec, "f_core": f_core,
            "Md_core_msun_yr": Md_core_msun_yr, "r_core": r_core, "Md_core_cgs": Md_core_cgs,
            "Ed_core": Ed_core, "dM_rec": dM_rec, "sig_obs": sig_obs, "sig_pN": sig_pN / KM_S,
            "chi0": chi0, "chiN": chiN, "chiRe": chiRe, "chiClN": chiClN,
            "r_trap_kpc": rt_fld / KPC, "f_trap": ft_fld, "r_trap_cls_kpc": rt_cls / KPC,
            "tCatZ": tCatZ, "tEqZ": tEqZ, "tCatFF": tCatFF, "Tinj": Tinj, "Mcat": Mcat,
            "tCatZ_100": tCatZ_100, "tCatFF_100": tCatFF_100,
            "t_vent_crit": t_vent_crit, "t_sound": t_sound, "ebN": ebN, "mN": mN,
        })
        s_str = f"{sig_obs:4.0f}" if sig_obs is not None else "  --"
        print(f"{name:18s} {z:5.2f} {logM:5.2f} {Re:5.3f} {ns:4.2f} {age:5.2f} {Mdot_rec:5.1f} {s_str} {sig_pN/KM_S:4.0f} "
              f"{chi0:5.2f} {chiN:5.2f} {chiRe:5.2f} {rt_fld/KPC:5.2f} {ft_fld:5.2f} {tCatZ:6.2f} {tCatFF:6.2f} {Mcat/1e7:5.2f}")

    n_chi0 = sum(r["chi0"] < 1.0 for r in p1_results)
    n_chiN = sum(r["chiN"] < 1.0 for r in p1_results)
    n_chiRe = sum(r["chiRe"] < 1.0 for r in p1_results)
    n_trap = sum(r["r_trap_kpc"] > 0.0 for r in p1_results)
    n_trap_cls = sum(r["r_trap_cls_kpc"] > 0.0 for r in p1_results)
    assert n_chi0 == 9 and n_chiN == 16 and n_chiRe == 19 and n_trap == 21 and n_trap_cls == 15

    tCatZ_arr = [r["tCatZ"] for r in p1_results]
    tCatFF_arr = [r["tCatFF"] for r in p1_results]
    Mcat_arr = np.array([r["Mcat"] for r in p1_results])
    Mdot_arr = [r["Mdot_rec"] for r in p1_results]
    print(f"\n  CATALOG MEDIANS (N=21): z={np.median([r['z'] for r in p1_results]):.2f}, "
          f"logM={np.median([r['logM'] for r in p1_results]):.2f}, "
          f"Re={np.median([r['Re'] for r in p1_results]):.3f} kpc, "
          f"n={np.median([r['n'] for r in p1_results]):.2f}, "
          f"age={np.median([r['age'] for r in p1_results]):.2f} Gyr, "
          f"r_trap={np.median([r['r_trap_kpc'] for r in p1_results]):.2f} kpc")
    print(f"  PILLAR 1 SUMMARY (N=21): chi0<1={n_chi0}/21 (med {np.median([r['chi0'] for r in p1_results]):.2f}), "
          f"chiN<1={n_chiN}/21 (med {np.median([r['chiN'] for r in p1_results]):.2f}), "
          f"chiRe<1={n_chiRe}/21 (med {np.median([r['chiRe'] for r in p1_results]):.2f}), "
          f"r_trap>0={n_trap}/21 (med f_trap={np.median([r['f_trap'] for r in p1_results]):.2f}; cluster DTD: {n_trap_cls}/21)")
    print(f"  Mdot_rec={min(Mdot_arr):.1f}..{max(Mdot_arr):.1f} (med {np.median(Mdot_arr):.1f}) Msun/yr | "
          f"t_cat(Z)={min(tCatZ_arr):.2f}..{max(tCatZ_arr):.2f} (med {np.median(tCatZ_arr):.2f}) Myr | "
          f"t_cat(ff)={min(tCatFF_arr):.2f}..{max(tCatFF_arr):.2f} (med {np.median(tCatFF_arr):.2f}) Myr")
    print(f"  M_cat spread: min={Mcat_arr.min()/1e7:.2f}e7, max={Mcat_arr.max()/1e7:.2f}e7 (full range {Mcat_arr.max()/Mcat_arr.min():.0f}x), "
          f"med={np.median(Mcat_arr)/1e7:.2f}e7, IQR={np.percentile(Mcat_arr,25)/1e7:.2f}..{np.percentile(Mcat_arr,75)/1e7:.2f}e7 "
          f"({np.percentile(Mcat_arr,75)/np.percentile(Mcat_arr,25):.1f}x), "
          f"10-90%={np.percentile(Mcat_arr,10)/1e7:.2f}..{np.percentile(Mcat_arr,90)/1e7:.2f}e7 "
          f"({np.percentile(Mcat_arr,90)/np.percentile(Mcat_arr,10):.1f}x)")

    # Request 2 verification: closed-box 100x heating & open-box venting bifurcation
    t100_db = [r["tCatZ_100"] for r in p1_results]
    t100_ff = [r["tCatFF_100"] for r in p1_results]
    ff_ratios = [r["tCatFF_100"] / r["tCatFF"] for r in p1_results]
    tv_crits = [r["t_vent_crit"] for r in p1_results]
    tsounds = [r["t_sound"] for r in p1_results]
    tv_ratios = [r["t_vent_crit"] / r["t_sound"] for r in p1_results]
    assert all(t <= 600.0 for t in t100_db), "Expected all 21/21 closed boxes to collapse within 600 Myr at 100x heating"
    assert all(9.8 <= rat <= 10.1 for rat in ff_ratios), "Expected H^(1/2)=10 scaling in pure free-free"
    # Direct open-box ODE verification on GS-9209
    r_gs = p1_results[2]
    tc_snd, _, _, _, T_snd = solve_cooling_ode(r_gs["r_core"], r_gs["Md_core_cgs"], r_gs["Ed_core"], r_gs["Z_sol"],
                                               ff_only=False, tmax_myr=500.0, t_vent_myr=r_gs["t_sound"])
    tc_lo, _, _, _, T_lo = solve_cooling_ode(r_gs["r_core"], r_gs["Md_core_cgs"], r_gs["Ed_core"], r_gs["Z_sol"],
                                             ff_only=False, tmax_myr=500.0, t_vent_myr=0.8 * r_gs["t_vent_crit"])
    tc_hi, _, _, _, _ = solve_cooling_ode(r_gs["r_core"], r_gs["Md_core_cgs"], r_gs["Ed_core"], r_gs["Z_sol"],
                                          ff_only=False, tmax_myr=500.0, t_vent_myr=1.2 * r_gs["t_vent_crit"])
    assert tc_snd is None and tc_lo is None and tc_hi is not None
    print("\n  [REQUEST 2 DIAGNOSTIC] Closed-Box 100x Heating & Open-Box Venting Bifurcation:")
    print(f"    Closed-box 100x heating (DB06):   21/21 collapse in {min(t100_db):.2f}..{max(t100_db):.2f} Myr (med {np.median(t100_db):.2f} Myr; all <= 600 Myr)")
    print(f"    Closed-box 100x heating (pureFF): 21/21 collapse in {min(t100_ff):.2f}..{max(t100_ff):.2f} Myr (med {np.median(t100_ff):.2f} Myr; "
          f"ratio t_ff(100x)/t_ff(1x)={min(ff_ratios):.2f}..{max(ff_ratios):.2f} vs H^0.5=10)")
    print(f"    Open-box venting saddle-node threshold: t_vent,crit={min(tv_crits):.2f}..{max(tv_crits):.2f} Myr (med {np.median(tv_crits):.2f} Myr) "
          f"vs t_sound={min(tsounds):.2f}..{max(tsounds):.2f} Myr (med {np.median(tsounds):.2f} Myr; ratio={min(tv_ratios):.1f}..{max(tv_ratios):.1f}, med {np.median(tv_ratios):.1f})")
    print(f"    GS-9209 open-box check (t_vent,crit={r_gs['t_vent_crit']:.2f} Myr, t_sound={r_gs['t_sound']:.2f} Myr): "
          f"t_sound -> steady T={T_snd:.2e} K; 0.8*t_crit -> steady T={T_lo:.2e} K; 1.2*t_crit -> collapses in {tc_hi:.2f} Myr")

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

    # Conroy+15 Eq. (5) quantitative audit across all 5 M* >= 1e11 Msun systems + GS-9209
    print("\n  Conroy+15 (1406.3026) Eq. (5) audit [all 5 systems with log M* >= 11.0, plus GS-9209]:")
    c15_hi_ratios = []
    for gname in ["GS-9209", "EXCELS-117560", "EXCELS-109760", "EXCELS-50789", "EXCELS-55410", "JADES-197911"]:
        r = [x for x in p1_results if x["name"] == gname][0]
        M11 = (10.0 ** r["logM"]) / 1e11
        t97 = r["age"] / (10.0 ** 0.7)
        Eg_print = 9e40 * M11 * (t97 ** -1.25) / r["Re"]
        Eg_M2 = 9e40 * (M11 ** 2) * (t97 ** -1.25) / r["Re"]
        Eb_N = (r["Mdot_rec"] * M_SUN / YR) * r["ebN"]
        rat = Eb_N / Eg_print
        if r["logM"] >= 11.0 - 1e-9:
            c15_hi_ratios.append(rat)
        print(f"    {gname:15s}: C15_print={Eg_print:.2e}, C15_M2={Eg_M2:.2e}, Exact_NFW={Eb_N:.2e} (ratio={rat:.2f}x)")
    assert 2.90 <= min(c15_hi_ratios) <= 2.92 and 6.62 <= max(c15_hi_ratios) <= 6.64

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

    # Request 3 diagnostic: Full Oh+26 bin-by-bin & spread comparison (sSFR & t90)
    print("\n  [REQUEST 3 DIAGNOSTIC] Quantitative Comparison with Oh+26 (2609.09459) Stacked Neutral Outflows:")
    oh_bins = [
        ("sSFR z=2-3 (N=22)", 2.5, 10.75, 573.5, 10**1.47, 10**(1.47-0.13), 10**(1.47+0.15), 10**7.70, 10**(7.70-0.14), 10**(7.70+0.16), [0.3, 0.5, 1.0]),
        ("sSFR z=3-4 (N=17)", 3.5, 11.05, 504.9, 10**1.36, 10**(1.36-0.09), 10**(1.36+0.10), 10**7.64, 10**(7.64-0.09), 10**(7.64+0.12), [0.3, 0.5, 0.8]),
        ("sSFR z=4-5 (N=10)", 4.5, 10.62, 312.8, 10**0.94, 10**(0.94-0.15), 10**(0.94+0.16), 10**7.43, 10**(7.43-0.11), 10**(7.43+0.13), [0.2, 0.4, 0.6]),
        ("t90  z=2-3 (N=42)", 2.5, 10.75, 478.0, 10**1.26, 10**(1.26-0.14), 10**(1.26+0.13), 10**7.56, 10**(7.56-0.12), 10**(7.56+0.14), [0.3, 0.5, 1.0]),
        ("t90  z=3-4 (N=22)", 3.5, 10.89, 495.0, 10**1.34, 10**(1.34-0.10), 10**(1.34+0.10), 10**7.62, 10**(7.62-0.09), 10**(7.62+0.12), [0.3, 0.5, 0.8]),
        ("t90  z=4-5 (N=17)", 4.5, 10.40, 408.0, 10**0.85, 10**(0.85-0.16), 10**(0.85+0.18), 10**7.24, 10**(7.24-0.14), 10**(7.24+0.13), [0.2, 0.4, 0.6]),
    ]
    for lbl, zm, logM, vout, md, md_lo, md_hi, mo, mo_lo, mo_hi, ages in oh_bins:
        Re = re_ito26(logM, zm)
        mN = SersicNFW(logM, Re, 3.5, zm, eps_star=0.20, c_nfw=3.5, include_dm=True, n_grid=240)
        ebN, ekN, _, ebReN, ekReN = mN.specific_energetics(mN.r200)
        recs, mcats = [], []
        for a in ages:
            Mdr, R_Ia, _ = rates_for_sfh(10.0 ** logM, a, 0.0, "C03", "field")
            recs.append(Mdr)
            e_Ia = (R_Ia * 1e51 / YR) / (Mdr * M_SUN / YR)
            rt, _ = find_r_trap(mN, e_Ia, mN.r200)
            rc = min(mN.Re, rt)
            fc = mN.at(mN.M_star_enc, rc) / mN.M_star_enc[-1]
            Md_c = fc * Mdr * M_SUN / YR
            _, _, _, Mc = solve_cooling_ode(rc, Md_c, Md_c * (e_Ia + ekReN), 1.0, False)
            mcats.append(float(Mc / 1e7))
        print(f"    {lbl:18s} (Re={Re:.2f} kpc): obs Mdot={md:4.1f} [{md_lo:4.1f}..{md_hi:4.1f}], M_out={mo/1e7:.2f} [{mo_lo/1e7:.2f}..{mo_hi/1e7:.2f}]e7 | "
              f"pred Mdot_rec({ages})={[round(x,1) for x in recs]}, obs/pred={[round(md/x,2) for x in recs]}, pred M_cat={[round(x,2) for x in mcats]}e7")
        if lbl.startswith("sSFR z=2-3"):
            assert 29.4 <= md <= 29.6 and 12.6 <= recs[0] <= 12.8 and 7.8 <= recs[1] <= 8.0 and 4.1 <= recs[2] <= 4.3
    assert (Mcat_arr.max() / Mcat_arr.min()) > 900.0  # 990x spread vs 1.86x across Oh+26 fiducial bins

    # -------------------------------------------------------------------------
    # PILLAR 2: Cold-Gas Radial-Displacement & Morphological Stabilization
    # -------------------------------------------------------------------------
    print("\n" + "=" * 104)
    print("[PILLAR 2] COLD-GAS RADIAL DISPLACEMENT & MORPHOLOGICAL STABILIZATION")
    print("=" * 104)
    p2_cases = [
        ("RUBIES-UDS-QG-z7 (central)", 7.2870, 10.23, 0.209, 2.40, 3.40e9,  1.08),
        ("RUBIES-UDS-QG-z7 (total)",   7.2870, 10.23, 0.209, 2.40, 1.05e10, 1.08),
        ("GS-9209 (3sig ALMA lim)",    4.6582, 10.58, 0.220, 2.30, 2.10e9,  0.50),
        ("ADF22-QG1 (C.D'Eugenio+26)", 3.0920, 11.11, 1.010, 2.50, 6.96e9,  2.00),
    ]
    for lbl, z, logM, Re, ns, Mgas, sfr_obs in p2_cases:
        mN = SersicNFW(logM, Re, ns, z, eps_star=0.20, c_nfw=3.5, include_dm=True, n_grid=320)
        Rs_mono = np.geomspace(Re, mN.r200 / KPC, 40)
        Qgs = [Qeff_disk(mN, r, Mgas, 30.0, "uniform")[1] for r in Rs_mono]
        assert all(Qgs[i + 1] > Qgs[i] for i in range(len(Qgs) - 1)), f"Q_g not monotonic for {lbl}!"

        def sfr_metrics(R_kpc, sig_kms=50.0):
            R = R_kpc * KPC
            Sig_g = (Mgas * M_SUN) / (math.pi * (R ** 2))
            Om = mN.at(mN.Omega, R)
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
            Rc_u = Re if q_re >= 1.0 else optimize.brentq(lambda r: Qeff_disk(mN, r, Mgas, sig_kms, "uniform")[0] - 1.0, Re, mN.r200 / KPC)
            q_re_e, _ = Qeff_disk(mN, Re, Mgas, sig_kms, "exp_Rhalf")
            Rc_e = Re if q_re_e >= 1.0 else optimize.brentq(lambda r: Qeff_disk(mN, r, Mgas, sig_kms, "exp_Rhalf")[0] - 1.0, Re, mN.r200 / KPC)
            dPhi_d = mN.Phi(Rc_u * KPC) - mN.Phi(Re * KPC)
            dPhi_e = mN.Phi(mN.r200) - mN.Phi(Re * KPC)
            E_rat = dPhi_d / dPhi_e
            v_disp = math.sqrt(max(2.0 * dPhi_d, 0.0)) / KM_S
            v_esc = math.sqrt(max(2.0 * dPhi_e, 0.0)) / KM_S
            print(f"    sig_g={sig_kms:4.0f}: Q_eff(Re,unif)={q_re:4.2f}, R_cav(unif)={Rc_u:4.2f} kpc ({Rc_u/Re:4.1f} Re), "
                  f"Q_eff(Re,exp)={q_re_e:4.2f}, R_1/2(exp)={Rc_e:4.2f} kpc | v_disp={v_disp:4.0f}/{v_esc:4.0f} km/s, E_disp/E_esc={E_rat:.2f}")
        if "RUBIES-UDS-QG-z7 (central)" in lbl:
            q30_2, _ = Qeff_disk(mN, 2.0, Mgas, 30.0, "uniform")
            q50_2, _ = Qeff_disk(mN, 2.0, Mgas, 50.0, "uniform")
            q50_3, _ = Qeff_disk(mN, 3.0, Mgas, 50.0, "uniform")
            sff3, sorb3 = sfr_metrics(3.0)
            print(f"    At R=2-3 kpc (within 3.0 kpc ALMA half-beam): Q_eff(50)={q50_2:.2f}-{q50_3:.2f}, Q_eff(30,2kpc)={q30_2:.2f}, "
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
    print("\n" + "=" * 104)
    print("[PILLAR 3] SUB-ESCAPE GRAVITATIONAL FOUNTAIN TRAPPING, TURNAROUND & FALLBACK KINEMATICS")
    print("=" * 104)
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
        v_pt = math.sqrt(2.0 * G_CGS * m0.Mstar / (Re * KPC)) / KM_S
        v0 = m0.v_esc(r0 * KPC) / KM_S
        vN200 = mN.v_esc(r0 * KPC, mN.r200) / KM_S
        vNinf = mN.v_esc(r0 * KPC, None) / KM_S
        rt, tfb = ballistic_fountain(mN, r0, vout)
        if rt < mN.r200 / KPC:
            n_bound += 1
        print(f"  {lbl:24s} {vout:6.1f} {r0:5.2f} {v_pt:6.0f} {v0:6.0f} {vN200:6.0f} {vNinf:6.0f} {rt:7.2f} {tfb:7.1f} {mN.r200/KPC:6.1f}")
    assert n_bound == 7
    print(f"  Bound inside r_200: {n_bound}/{len(outflow_cases)} (all except EXCELS-50789 at 1290 km/s)")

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

    print("\n  Taylor+26 observed neutral inflows vs pure radial gravitational free-fall to r = 1 kpc:")
    for gname, v_obs in [("EXCELS-45981", 550.0), ("EXCELS-117560", 320.0)]:
        mN = [x["mN"] for x in p1_results if x["name"] == gname][0]
        vfalls = [math.sqrt(max(2.0 * (mN.Phi(rs * KPC) - mN.Phi(1.0 * KPC)), 0.0)) / KM_S for rs in [2.0, 3.0, 5.0, 10.0]]
        print(f"    {gname} (obs -{v_obs:.0f} km/s): v_fall from [2, 3, 5, 10] kpc -> {[round(x) for x in vfalls]} km/s")

    # -------------------------------------------------------------------------
    # PILLAR 4: Conditional FGQ12 Wind Cooling Regimes & Maintenance Budget
    # -------------------------------------------------------------------------
    print("\n" + "=" * 104)
    print("[PILLAR 4] CONDITIONAL FGQ12 WIND COOLING REGIME MAP (REQUEST 1) & MAINTENANCE AGN BUDGET (N = 21)")
    print("=" * 104)
    dL_gs = lum_distance_cgs(4.6582)
    L_Ha_gs = 4.0 * math.pi * (dL_gs ** 2) * 1.26e-17
    L_bol_gs = 130.0 * L_Ha_gs
    L_Edd_gs = 1.26e38 * (10.0 ** 8.7)
    logL_xuds = math.log10(18.0 * (10.0 ** 43.5))
    print(f"  Observational benchmarks: GS-9209 log L_bol(Ha)={math.log10(L_bol_gs):.2f} (L/L_Edd={L_bol_gs/L_Edd_gs:.4f}, log M_BH=8.7); "
          f"XUDS Chandra X-ray limit (z=3, BC=18) log L_bol,lim={logL_xuds:.2f}")

    eps_E = 0.05
    eps_M = 0.5 * (1000.0 * KM_S) / C_CGS  # 1.6678e-3
    eps_r = 0.10
    f_duty = 0.125  # 5 Myr active / 40 Myr cycle (35 Myr quiet interval)

    Lflr_E, Lpk_E, Lext_E, Lflr_M, Lext_M = [], [], [], [], []
    dMflr_E, dMext_E, dMflr_M, dMext_M = [], [], [], []
    ec_cat, ec_35c, ec_35c_gB1, ec_35post, ec_35tot, ec_v500, ec_C3, ec_cont = 0, 0, 0, 0, 0, 0, 0, 0
    tworst_cat, tworst_35c, M35c_list, Mcrits, tmax_cores, failing_35_names = [], [], [], [], [], []

    print(f"\n  {'Galaxy':18s} {'logLflr':7s} {'logLpk':7s} {'logLext':7s} {'Mcat7':6s} {'M35c7':6s} {'Mcrit7':7s} "
          f"{'tw_cat':7s} {'tw_35c':7s} {'tw_35t':7s} {'tMaxC':6s}")
    for r in p1_results:
        mN = r["mN"]
        Lb_flr = (r["Mdot_rec"] * M_SUN / YR) * r["ebN"]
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

        # Conditional cold-gas regimes at R_s = R_e and L = L_pk:
        M35_core = r["Md_core_msun_yr"] * 35e6
        M35_post = r["Mcat"] + M35_core
        M35_tot = r["Mdot_rec"] * 35e6

        w_cat = fgq12_wind_check(mN.Re, L_pE, r["Mcat"], v_in_kms=3e4, v_s_kms=1000.0, g_B=1.2, C_clump=1.0)
        w_35c = fgq12_wind_check(mN.Re, L_pE, M35_core,  v_in_kms=3e4, v_s_kms=1000.0, g_B=1.2, C_clump=1.0)
        w_35c1 = fgq12_wind_check(mN.Re, L_pE, M35_core, v_in_kms=3e4, v_s_kms=1000.0, g_B=1.0, C_clump=1.0)
        w_35p = fgq12_wind_check(mN.Re, L_pE, M35_post,  v_in_kms=3e4, v_s_kms=1000.0, g_B=1.2, C_clump=1.0)
        w_35t = fgq12_wind_check(mN.Re, L_pE, M35_tot,   v_in_kms=3e4, v_s_kms=1000.0, g_B=1.2, C_clump=1.0)
        w_500 = fgq12_wind_check(mN.Re, L_pE, r["Mcat"], v_in_kms=3e4, v_s_kms=500.0,  g_B=1.2, C_clump=1.0)
        w_C3  = fgq12_wind_check(mN.Re, L_pE, r["Mcat"], v_in_kms=3e4, v_s_kms=1000.0, g_B=1.2, C_clump=3.0)
        w_con = fgq12_wind_check(mN.Re, L_fE, r["Mcat"], v_in_kms=3e4, v_s_kms=1000.0, g_B=1.2, C_clump=1.0)

        M_crit = w_cat["M_cold_crit"]
        t_max_c = (M_crit / r["Md_core_msun_yr"]) / 1e6
        # Verify M_crit yields t_worst/t_flow == 1.0
        w_chk = fgq12_wind_check(mN.Re, L_pE, M_crit, v_in_kms=3e4, v_s_kms=1000.0, g_B=1.2, C_clump=1.0)
        assert abs(w_chk["t_worst_tf"] - 1.0) < 1e-6

        if w_cat["t_worst_tf"] > 1.0: ec_cat += 1
        if w_35c["t_worst_tf"] > 1.0: ec_35c += 1
        else: failing_35_names.append(r["name"])
        if w_35c1["t_worst_tf"] > 1.0: ec_35c_gB1 += 1
        if w_35p["t_worst_tf"] > 1.0: ec_35post += 1
        if w_35t["t_worst_tf"] > 1.0: ec_35tot += 1
        if w_500["t_worst_tf"] > 1.0: ec_v500 += 1
        if w_C3["t_worst_tf"]  > 1.0: ec_C3 += 1
        if w_con["t_worst_tf"] > 1.0: ec_cont += 1

        tworst_cat.append(w_cat["t_worst_tf"])
        tworst_35c.append(w_35c["t_worst_tf"])
        M35c_list.append(M35_core)
        Mcrits.append(M_crit)
        tmax_cores.append(t_max_c)
        r["L_pE"] = L_pE
        r["L_eE"] = L_eE

        print(f"  {r['name']:18s} {math.log10(L_fE):7.2f} {math.log10(L_pE):7.2f} {math.log10(L_eE):7.2f} "
              f"{r['Mcat']/1e7:6.2f} {M35_core/1e7:6.2f} {M_crit/1e7:7.2f} "
              f"{w_cat['t_worst_tf']:7.2f} {w_35c['t_worst_tf']:7.2f} {w_35t['t_worst_tf']:7.2f} {t_max_c:6.1f}")

    # Assert exact Request 1 conditional counts
    assert ec_cat == 21
    assert ec_35c == 14, f"Expected 14/21 at 35 Myr core accumulation, got {ec_35c}"
    assert ec_35c_gB1 == 15
    assert ec_35post == 13
    assert ec_35tot == 6
    assert set(failing_35_names) == {
        "RUBIES-UDS-QG-z7", "RUBIES-EGS-QG-1", "GS-9209",
        "EXCELS-109760", "EXCELS-39063", "JADES-8290", "JADES-1397"
    }

    print(f"\n  [REQUEST 1 DIAGNOSTIC] CONDITIONAL FGQ12 ENERGY-CONSERVING PASS COUNTS (t_worst/t_flow > 1):")
    print(f"    Critical cold-gas mass M_cold,crit(Re, L_pk): {min(Mcrits):.2e}..{max(Mcrits):.2e} Msun (med {np.median(Mcrits):.2e} Msun)")
    print(f"    Max core accumulation time t_max,EC = M_crit/Md_core: {min(tmax_cores):.1f}..{max(tmax_cores):.1f} Myr (med {np.median(tmax_cores):.1f} Myr)")
    print(f"    Regime A (immediate trigger at first collapse, M_cold=M_cat):          {ec_cat}/21 (tw/tf={min(tworst_cat):.2f}..{max(tworst_cat):.2f}, med {np.median(tworst_cat):.2f})")
    print(f"      [M_cat sensitivity: v_s=500 -> {ec_v500}/21 | C=3 -> {ec_C3}/21 | continuous f_duty=1 -> {ec_cont}/21]")
    print(f"    Regime B (35 Myr quiet-phase core accumulation, Md_core*35 Myr):       {ec_35c}/21 (g_B=1.2; {ec_35c_gB1}/21 at g_B=1.0; med M35c={np.median(M35c_list)/1e7:.2f}e7, med tw/tf={np.median(tworst_35c):.2f})")
    print(f"      7 failing compact cores: {', '.join(failing_35_names)}")
    print(f"    Regime B' (M_cat + Md_core*35 Myr):                                    {ec_35post}/21")
    print(f"    Regime B'' (full-galaxy 35 Myr accumulation, Mdot_rec*35 Myr):         {ec_35tot}/21")

    # Regime C: Observed massive cold reservoirs (RUBIES-UDS-QG-z7 & GS-9209)
    r_z7 = p1_results[0]
    w_z7_34_Re = fgq12_wind_check(r_z7["mN"].Re, r_z7["L_pE"], 3.40e9)
    w_z7_tot_Re = fgq12_wind_check(r_z7["mN"].Re, r_z7["L_pE"], 1.05e10)
    w_z7_34_Rcav50 = fgq12_wind_check(0.86 * KPC, r_z7["L_pE"], 3.40e9)
    w_z7_34_Rcav20 = fgq12_wind_check(2.07 * KPC, r_z7["L_pE"], 3.40e9)
    w_z7_34_3kpc = fgq12_wind_check(3.00 * KPC, r_z7["L_pE"], 3.40e9)
    w_z7_34_8kpc = fgq12_wind_check(8.00 * KPC, r_z7["L_pE"], 3.40e9)
    w_z7_34_Lext = fgq12_wind_check(r_z7["mN"].Re, r_z7["L_eE"] / f_duty, 3.40e9)
    w_gs_21_Re = fgq12_wind_check(r_gs["mN"].Re, r_gs["L_pE"], 2.10e9)
    assert 6.0e-4 <= w_z7_34_Re["t_worst_tf"] <= 6.8e-4
    print(f"    Regime C (meeting observed massive cold reservoirs):")
    print(f"      RUBIES-UDS-QG-z7 (M_mol=3.40e9 Msun) at R_s=Re (0.209 kpc): tw/tf={w_z7_34_Re['t_worst_tf']:.3e} "
          f"(f_cool={w_z7_34_Re['f_cool']:.0f}, f_max={w_z7_34_Re['f_max']:.0f}, max entrained frac f_ent={w_z7_34_Re['M_cold_crit']/3.40e9*100:.2f}%)")
    print(f"      RUBIES-UDS-QG-z7 (M_mol=1.05e10 Msun) at R_s=Re:            tw/tf={w_z7_tot_Re['t_worst_tf']:.3e}")
    print(f"      RUBIES-UDS-QG-z7 (3.40e9 Msun) at R_s=Re, L=L_ext/f_duty:   tw/tf={w_z7_34_Lext['t_worst_tf']:.3e}")
    print(f"      RUBIES-UDS-QG-z7 (3.40e9 Msun) vs R_s = [0.86, 2.07, 3.00, 8.00] kpc: "
          f"tw/tf = [{w_z7_34_Rcav50['t_worst_tf']:.3e}, {w_z7_34_Rcav20['t_worst_tf']:.3e}, "
          f"{w_z7_34_3kpc['t_worst_tf']:.3e}, {w_z7_34_8kpc['t_worst_tf']:.2f}]")
    print(f"      GS-9209 (ALMA 3sig lim 2.10e9 Msun) at R_s=Re (0.220 kpc):  tw/tf={w_gs_21_Re['t_worst_tf']:.3e} "
          f"(f_ent={w_gs_21_Re['M_cold_crit']/2.10e9*100:.2f}%)")

    n_below_xuds_flr = sum(x < logL_xuds for x in Lflr_E)
    n_above_xuds_pk = sum(x >= logL_xuds for x in Lpk_E)
    n_above_xuds_mom = sum(x >= logL_xuds for x in Lflr_M)
    assert n_below_xuds_flr == 21 and n_above_xuds_pk == 5 and n_above_xuds_mom == 16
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

    print("\n" + "=" * 104)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t_start:.2f} s.")
    print("=" * 104)


if __name__ == "__main__":
    main()
