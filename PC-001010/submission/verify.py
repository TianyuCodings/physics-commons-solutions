#!/usr/bin/env python3
"""
Verification suite for PC-001010 (Revision Round 2): Primordial versus
astrophysical magnetization of cosmic voids.

Reproduces and asserts every theorem, corollary, buoyancy-generalized HJB bound,
conditional outflow ceiling, critical efficiency/density threshold (including
explicit void-density dependence Delta_v(0) and critical Delta_v,crit(0)),
epoch-restricted Corollary 3 nuclear-metallicity bounds (Schaye et al. 2003
measured epoch z in [1.8, 4.1] vs. Stocke et al. 2007 arXiv:0708.4362 z <= 0.1
void-absorber upper limits), pure Markovian diffusion boundaries across
z_i in {2.0, 2.6, 3.0, 4.0, 5.6, 10.0, inf} and n_G in {2.5e-3, 5.0e-3,
7.8e-3, 1.0e-2} Mpc^-3, continuous stellar-mass-assembly dipole sensitivity
check, numerical convergence check, and published-paper benchmark in
SOLUTION.md, CHANGES.md, and README.md using only Python 3 stdlib, numpy,
and scipy (zero network access).
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import math
import time
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

# =============================================================================
# 1. PHYSICAL & COSMOLOGICAL CONSTANTS (Planck 2018 / Lark+ 2026, arXiv:2611.35097)
# =============================================================================
H0_KMS = 67.7                  # km s^-1 Mpc^-1
h = H0_KMS / 100.0             # 0.677
OM_M = 0.31
OM_L = 0.69
OM_B = 0.049
F_B = OM_B / OM_M              # Cosmic baryon fraction 0.15806

MPC_CM = 3.085677581491367e24  # cm / Mpc
YR_S = 3.15576e7               # s / Julian yr
GYR_S = 1.0e9 * YR_S           # s / Gyr
MSUN_G = 1.98847e33            # g / Msun
C_CGS = 2.99792458e10          # cm / s
G_CGS = 6.67430e-8             # cm^3 g^-1 s^-2
K_B = 1.380649e-16             # erg / K
M_P = 1.67262192369e-24        # g
EV_ERG = 1.602176634e-12       # erg / eV

H0_S = H0_KMS * 1.0e5 / MPC_CM # s^-1
RHO_CRIT0 = 3.0 * H0_S**2 / (8.0 * np.pi * G_CGS)
RHO_B0 = OM_B * RHO_CRIT0      # g cm^-3 (cosmic mean baryon density at z=0)
RHO_B0_MSUN_MPC3 = RHO_B0 * (MPC_CM**3) / MSUN_G
MPC_PER_KMS_GYR = MPC_CM / (1.0e5 * GYR_S)  # 977.7922 Gyr / (Mpc / (km/s))


def H_bg_s(a):
    """Flat LCDM Hubble rate H(a) in s^-1."""
    return H0_S * np.sqrt(OM_M / a**3 + OM_L)


def H_bg_kms(z):
    """Flat LCDM Hubble rate H(z) in km s^-1 Mpc^-1."""
    return H0_KMS * np.sqrt(OM_M * (1.0 + z)**3 + OM_L)


def cosmic_time_a(a):
    """Cosmic time t(a) in s from Big Bang to scale factor a."""
    val, _ = quad(lambda ap: 1.0 / (ap * H_bg_s(ap)), 0.0, a, epsabs=1e-12, epsrel=1e-12)
    return val


T0_S = cosmic_time_a(1.0)
T0_GYR = T0_S / GYR_S


# =============================================================================
# 2. OPEN-FRW EVOLVING SPHERICAL VOID (BIRKHOFF MODEL) & THEOREM 1
# =============================================================================
class BirkhoffVoid:
    """Open-FRW spherical void matched in cosmic age to Delta_v(0)."""

    def __init__(self, delta_v0=0.20):
        self.delta_v0 = float(delta_v0)
        self.a_v0 = self.delta_v0**(-1.0 / 3.0)
        if abs(self.delta_v0 - 1.0) < 1e-12:
            self.om_kv = 0.0
        else:
            def f_age(okv):
                val, _ = quad(
                    lambda a: 1.0 / (a * H0_S * np.sqrt(OM_M / a**3 + okv / a**2 + OM_L)),
                    0.0, self.a_v0, epsabs=1e-12, epsrel=1e-12
                )
                return val - T0_S
            self.om_kv = brentq(f_age, 0.0, 30.0, xtol=1e-13, rtol=1e-13)
        self.a_acc = (OM_M / (2.0 * OM_L))**(1.0 / 3.0)
        self._av_cache = {}
        self._thm1_cache = {}
        self._buoy_cache = {}

    def Hv(self, av):
        return H0_S * np.sqrt(OM_M / av**3 + self.om_kv / av**2 + OM_L)

    def alpha(self, av):
        """Logarithmic Hubble slope -d ln H_v / d ln a_v."""
        num = 1.5 * OM_M / av**3 + self.om_kv / av**2
        den = OM_M / av**3 + self.om_kv / av**2 + OM_L
        return num / den

    def tv(self, av):
        val, _ = quad(lambda a: 1.0 / (a * self.Hv(a)), 0.0, av, epsabs=1e-12, epsrel=1e-12)
        return val

    def av_of_z(self, z):
        key = round(float(z), 8)
        if key in self._av_cache:
            return self._av_cache[key]
        if z == 0.0:
            res = self.a_v0
        else:
            tz = cosmic_time_a(1.0 / (1.0 + z))
            res = brentq(lambda av: self.tv(av) - tz, 1e-6, self.a_v0, xtol=1e-13, rtol=1e-13)
        self._av_cache[key] = res
        return res

    def delta_v(self, z):
        av = self.av_of_z(z)
        a = 1.0 / (1.0 + z)
        return (a / av)**3

    def Hv_over_H(self, z):
        av = self.av_of_z(z)
        return self.Hv(av) / H_bg_s(1.0 / (1.0 + z))

    def Psi(self, av, av_o):
        s_lo = av_o**(-0.5)
        s_hi = av**(-0.5)
        val, _ = quad(
            lambda s: 2.0 / (H0_S * math.sqrt(OM_M + self.om_kv / (s * s) + OM_L / (s**6))),
            s_lo, s_hi, epsabs=1e-14, epsrel=1e-13
        )
        return val

    def thm1_params(self, z_obs):
        """Return (a_v(z_obs), a_*, M_v [s], K_x [cMpc / erg^(1/5)])."""
        key = round(float(z_obs), 8)
        if key in self._thm1_cache:
            return self._thm1_cache[key]
        av_o = self.av_of_z(z_obs)
        g_fn = lambda av: av**2 * self.Hv(av) * self.Psi(av, av_o) - 1.0
        a_star = brentq(g_fn, 1e-6, av_o * (1.0 - 1e-9), xtol=1e-13, rtol=1e-13)
        M_v = a_star * self.Psi(a_star, av_o)
        K_x = (1.0 + z_obs) * av_o * ((15.0 / (4.0 * np.pi)) * (M_v**2) / RHO_B0)**0.2 / MPC_CM
        res = (av_o, a_star, M_v, K_x)
        self._thm1_cache[key] = res
        return res

    def thm1_buoyancy_params(self, z_obs):
        """
        3-state Pontryagin/HJB adjoint solution WITH evacuated-baryon self-gravity
        buoyancy (+0.25 Omega_b H0^2 m_s y / a_v) in the zero-halo limit (M_halo=0).
        """
        key = round(float(z_obs), 8)
        if key in self._buoy_cache:
            return self._buoy_cache[key]
        av_o, _, M_v, _ = self.thm1_params(z_obs)

        def adj_rhs(av, y):
            lI, lJ, lU = y
            hv = self.Hv(av)
            dt_da = 1.0 / (av * hv)
            mub = 0.25 * OM_B * (H0_S**2) / av
            return [
                (-5.0 * mub * lJ) * dt_da,
                (-(lI + mub * lU) / (av**2)) * dt_da,
                (-2.0 * max(0.0, lJ - hv * lU)) * dt_da,
            ]

        sol = solve_ivp(adj_rhs, [av_o, 1e-6], [1.0, 0.0, 0.0],
                        method="RK45", rtol=1e-12, atol=1e-20, max_step=0.005)
        assert sol.success
        diff = sol.y[1] - np.array([self.Hv(a) for a in sol.t]) * sol.y[2]
        neg_idx = np.where((diff <= 0.0) & (np.arange(len(diff)) > 2))[0]
        i0 = int(neg_idx[0])
        a1, a2 = sol.t[i0 - 1], sol.t[i0]
        d1, d2 = diff[i0 - 1], diff[i0]
        a_star_b = a1 + (a2 - a1) * (-d1) / (d2 - d1)
        lU_max = float(sol.y[2, -1])
        x_ratio = (lU_max / (M_v**2))**0.2
        asym_ratio = float(sol.y[1, -1] / (self.Hv(sol.t[-1]) * lU_max))
        assert np.all(diff[i0:] <= 1e-12 * np.abs(sol.y[1, i0:]))
        res = (a_star_b, lU_max, x_ratio, asym_ratio)
        self._buoy_cache[key] = res
        return res

    def x_max_twozone(self, E_erg, z_obs, omega_w=1.0, x_w_cMpc=1.5):
        """Theorem 1 ceiling (cMpc) for two-zone profile w(y)."""
        if E_erg <= 0.0:
            return 0.0
        _, _, _, K_x = self.thm1_params(z_obs)
        x_hom = K_x * (E_erg**0.2)
        if omega_w <= 1.0 + 1e-12:
            return x_hom
        if x_hom**5 <= omega_w * (x_w_cMpc**5):
            return x_hom / (omega_w**0.2)
        f_q = lambda x: x**5 + (omega_w - 1.0) * (2.5 * x_w_cMpc**3 * x**2 - 1.5 * x_w_cMpc**5) - x_hom**5
        return brentq(f_q, x_w_cMpc, x_hom, xtol=1e-12, rtol=1e-12)

    def x_max_twozone_vec(self, E_arr, z_obs, omega_w=1.0, x_w_cMpc=1.5):
        """Vectorized Theorem 1 ceiling (cMpc) for two-zone profile w(y)."""
        E_arr = np.asarray(E_arr, dtype=float)
        _, _, _, K_x = self.thm1_params(z_obs)
        x_hom = np.where(E_arr > 0.0, K_x * np.maximum(E_arr, 0.0)**0.2, 0.0)
        if omega_w <= 1.0 + 1e-12:
            return x_hom
        thresh = (omega_w**0.2) * x_w_cMpc
        out = np.where(x_hom <= thresh, x_hom / (omega_w**0.2), x_hom)
        mask = x_hom > thresh
        if np.any(mask):
            xh = x_hom[mask]
            rhs = xh**5 + 1.5 * (omega_w - 1.0) * (x_w_cMpc**5)
            c2 = 2.5 * (omega_w - 1.0) * (x_w_cMpc**3)
            x = np.maximum(x_w_cMpc, xh * 0.95)
            for _ in range(12):
                f = x**5 + c2 * x**2 - rhs
                df = 5.0 * x**4 + 2.0 * c2 * x
                dx = f / df
                x -= dx
                if np.max(np.abs(dx / x)) < 1e-13:
                    break
            out[mask] = x
        return out


# =============================================================================
# 3. MADAU & DICKINSON (2014) SFRD/SN/SMBH & HOYLE+ (2005) VOID/WALL LFs
# =============================================================================
def psi_md14(z):
    """Madau & Dickinson (2014, arXiv:1403.0007) Eq. 15 SFRD [Msun yr^-1 Mpc^-3] (Salpeter)."""
    return 0.015 * (1.0 + z)**2.7 / (1.0 + ((1.0 + z) / 2.9)**5.6)


_CUM_SFRD_CACHE = {}


def cum_sfrd_md14(z_obs, z_max=30.0):
    """Cumulative comoving stellar mass formed up to z_obs [Msun Mpc^-3] (Salpeter)."""
    key = (round(float(z_obs), 8), round(float(z_max), 8))
    if key in _CUM_SFRD_CACHE:
        return _CUM_SFRD_CACHE[key]
    val, _ = quad(
        lambda z: psi_md14(z) / ((1.0 + z) * H_bg_s(1.0 / (1.0 + z)) * YR_S),
        z_obs, z_max, epsabs=1e-10, epsrel=1e-10
    )
    _CUM_SFRD_CACHE[key] = val
    return val


# Hoyle et al. (2005, astro-ph/0309728) Table 1 Schechter LF parameters (per TOTAL volume)
HOYLE_VOID = (0.0019, -19.74, -1.18)  # (Phi*/h^3 [Mpc^-3], M*-5logh, alpha)
HOYLE_WALL = (0.0142, -20.62, -1.19)
M_SUN_R = 4.65


def schechter_phi(M, params):
    phi_h3, Mstar_5lh, alpha = params
    phi_star = phi_h3 * (h**3)
    Mstar = Mstar_5lh + 5.0 * np.log10(h)
    x = 10.0**(-0.4 * (M - Mstar))
    return 0.4 * np.log(10.0) * phi_star * (x**(alpha + 1.0)) * np.exp(-x)


def L_r_of_M(M):
    return 10.0**(-0.4 * (M - M_SUN_R))


LV_TOT = quad(lambda M: schechter_phi(M, HOYLE_VOID) * L_r_of_M(M), -26.0, -10.0)[0]
LW_TOT = quad(lambda M: schechter_phi(M, HOYLE_WALL) * L_r_of_M(M), -26.0, -10.0)[0]
L_BAR_TOT = LV_TOT + LW_TOT
_W_BAR_CACHE = {}


def get_W_bar(M_agn_cut_5lh, agn_slope):
    key = (round(float(M_agn_cut_5lh), 6), round(float(agn_slope), 6))
    if key not in _W_BAR_CACHE:
        M_cut = M_agn_cut_5lh + 5.0 * np.log10(h)
        wt_fn = lambda M: L_r_of_M(M)**agn_slope
        Wv, _ = quad(lambda M: schechter_phi(M, HOYLE_VOID) * wt_fn(M), -26.0, M_cut)
        Ww, _ = quad(lambda M: schechter_phi(M, HOYLE_WALL) * wt_fn(M), -26.0, M_cut)
        _W_BAR_CACHE[key] = (M_cut, Wv + Ww)
    return _W_BAR_CACHE[key]


# SDSS DR7 partitioned void radius distribution (matching Lark+ 2026 Fig. 4 / Pan+ 2012)
def sdss_void_pdf(R):
    mu = np.log(23.1)
    sig = 0.175
    return np.exp(-0.5 * ((np.log(R) - mu) / sig)**2) / (R * sig * np.sqrt(2.0 * np.pi))


R_DIST_GRID = np.linspace(14.0, 38.0, 61)
R_DIST_PDF = sdss_void_pdf(R_DIST_GRID)
R_DIST_PDF /= np.trapezoid(R_DIST_PDF, R_DIST_GRID)


def sphere_overlap_vol_2d(r_col, xb_row, rho):
    """3D intersection volume of spheres of radii xb_row (1, nM) and rho separated by r_col (nr, 1)."""
    r = r_col
    xb = xb_row
    out = np.zeros((r.shape[0], xb.shape[1]), dtype=float)
    active = (xb > 0.0) & (rho > 0.0) & (r < xb + rho)
    in_rho = active & (r + xb <= rho)
    in_xb = active & (~in_rho) & (r + rho <= xb)
    part = active & (~in_rho) & (~in_xb)
    if np.any(in_rho):
        out[in_rho] = (4.0 * np.pi / 3.0) * np.broadcast_to(xb**3, out.shape)[in_rho]
    if np.any(in_xb):
        out[in_xb] = (4.0 * np.pi / 3.0) * (rho**3)
    if np.any(part):
        rp = np.broadcast_to(r, out.shape)[part]
        xp = np.broadcast_to(xb, out.shape)[part]
        out[part] = (np.pi * (xp + rho - rp)**2 * (rp**2 + 2.0 * rp * (xp + rho) - 3.0 * (xp - rho)**2)) / (12.0 * rp)
    return out


def compute_outflow_filling(void, z_obs, eps_w=0.10, eps_AGN=0.0, rho_BH0=4.6e5,
                            M_agn_cut_5lh=-20.0, agn_slope=1.16, fs=0.35,
                            R_mode="sdss", omega_w=1.0, x_w_cMpc=1.5,
                            radius_scale=1.0, agn_radius_scale=1.0,
                            M_faint=-13.0, n_M=240, n_r=120):
    """
    Volume-conserving 3D spherical-shell + void-interior Boolean coverage.
    Every galaxy in Hoyle+ (2005) is conserved identically across void + wall volumes.
    When agn_radius_scale < 1 (Corollary 1 prolate cocoon volume penalty), the
    volume-equivalent penalty is applied solely to the AGN energy component
    (E_eff = E_SN + agn_radius_scale^5 * E_AGN), keeping SN+CR winds spherical.
    """
    sfrd0 = cum_sfrd_md14(0.0)
    sfrd_z = cum_sfrd_md14(z_obs)
    f_z = sfrd_z / sfrd0
    k_CC = 0.0068
    u_SN_bar = eps_w * k_CC * sfrd_z * 1.0e51
    u_AGN_bar = eps_AGN * rho_BH0 * f_z * MSUN_G * (C_CGS**2) if eps_AGN > 0.0 else 0.0

    M_grid = np.linspace(-25.0, M_faint, n_M)
    phi_v_loc = schechter_phi(M_grid, HOYLE_VOID) / (1.0 - fs)
    phi_w_loc = schechter_phi(M_grid, HOYLE_WALL) / fs
    L_M = L_r_of_M(M_grid)

    E_SN_g = (u_SN_bar / L_BAR_TOT) * L_M
    if u_AGN_bar > 0.0:
        if M_agn_cut_5lh is None:
            E_AGN_g = (u_AGN_bar / L_BAR_TOT) * L_M
        else:
            M_cut, W_bar = get_W_bar(M_agn_cut_5lh, agn_slope)
            E_AGN_g = np.where(M_grid <= M_cut, (u_AGN_bar / W_bar) * (L_M**agn_slope), 0.0)
    else:
        E_AGN_g = np.zeros_like(M_grid)

    E_tot_g = E_SN_g + (agn_radius_scale**5) * E_AGN_g
    xb_void = void.x_max_twozone_vec(E_tot_g, z_obs, omega_w=1.0) * radius_scale
    xb_wall = void.x_max_twozone_vec(E_tot_g, z_obs, omega_w=omega_w, x_w_cMpc=x_w_cMpc) * radius_scale

    Q_in = float(np.trapezoid(phi_v_loc * (4.0 * np.pi / 3.0) * xb_void**3, M_grid))
    f_in = 1.0 - math.exp(-Q_in)

    xb_max = float(np.max(xb_wall))
    xb_row = xb_wall[None, :]
    dM = M_grid[1] - M_grid[0]
    wM = np.full(n_M, dM, dtype=float)
    wM[0] *= 0.5
    wM[-1] *= 0.5
    phi_w_wM = phi_w_loc * wM
    u_r = np.linspace(1e-6, 1.0, n_r)

    def wall_cov_for_R(R):
        R_out = R * (1.0 - fs)**(-1.0 / 3.0)
        r_g = u_r * R
        active_r = (R - r_g) < xb_max
        Pw = np.zeros(n_r, dtype=float)
        if np.any(active_r):
            r_col = r_g[active_r, None]
            V_int = sphere_overlap_vol_2d(r_col, xb_row, R_out) - sphere_overlap_vol_2d(r_col, xb_row, R)
            Q_w = V_int @ phi_w_wM
            Pw[active_r] = 1.0 - np.exp(-Q_w)
        return float(np.trapezoid(3.0 * (u_r**2) * Pw, u_r))

    if R_mode == "sdss":
        fw_arr = np.array([wall_cov_for_R(R) for R in R_DIST_GRID])
        f_wall = float(np.trapezoid(R_DIST_PDF * fw_arr, R_DIST_GRID))
    else:
        f_wall = wall_cov_for_R(float(R_mode))

    f_void = 1.0 - (1.0 - f_in) * (1.0 - f_wall)
    f_tot = fs + (1.0 - fs) * f_void
    return f_in, f_wall, f_void, f_tot


def fs_nexus_cautun14(z):
    """Cautun et al. (2014, arXiv:1401.7866) Fig. 24 NEXUS+ non-void volume fraction f_s(z)."""
    z_pts = np.array([0.0, 0.5, 1.0, 1.5, 2.0, 3.0])
    fs_pts = np.array([0.23, 0.27, 0.31, 0.35, 0.39, 0.47])
    return float(np.interp(z, z_pts, fs_pts))


def run_continuous_weaver_cr_void(void, E_tot_zobs, z_obs, gamma_ad=4.0/3.0, T_void_K=0.0):
    """Continuous MD14 Castor-McCray-Weaver CR wind ODE in any BirkhoffVoid."""
    av_o = void.av_of_z(z_obs)
    z_start = 15.0
    av_start = void.av_of_z(z_start)
    sfrd_norm = cum_sfrd_md14(z_obs, z_max=z_start)
    av_tab = np.geomspace(av_start, av_o, 250)
    t_tab = np.array([void.tv(av) for av in av_tab])
    a_tab = np.array([
        1.0 / (1.0 + z_obs) if i == len(t_tab) - 1 else brentq(lambda a: cosmic_time_a(a) - tv, 1e-5, 1.05)
        for i, tv in enumerate(t_tab)
    ])
    z_tab = np.maximum(0.0, 1.0 / a_tab - 1.0)
    y0 = 2.0e-3 * MPC_CM / ((1.0 + z_obs) * av_o)
    gam_fac = 3.0 * (gamma_ad - 1.0)
    mu_mol = 0.60

    def rhs(av, state):
        y, p, Eb = state
        y = max(y, 1e15)
        Eb = max(Eb, 0.0)
        hv = void.Hv(av)
        dt_da = 1.0 / (av * hv)
        z_cur = float(np.interp(av, av_tab, z_tab))
        L_t = (E_tot_zobs / sfrd_norm) * (psi_md14(z_cur) / YR_S)
        ms = (4.0 * np.pi / 3.0) * RHO_B0 * y**3
        yd = p / (ms * av**2)
        P0 = ((RHO_B0 / av**3) * K_B * T_void_K / (mu_mol * M_P)) if (T_void_K > 0.0 and z_cur < 7.0) else 0.0
        dp_dt = gam_fac * Eb / y - 4.0 * np.pi * (av**3) * (y**2) * P0
        dEb_dt = L_t - gam_fac * Eb * (hv + yd / y)
        return [yd * dt_da, dp_dt * dt_da, dEb_dt * dt_da]

    sol = solve_ivp(rhs, [av_start, av_o], [y0, 0.0, 0.0], method="RK45",
                    rtol=1e-7, atol=1e-12, max_step=0.02)
    assert sol.success
    return (1.0 + z_obs) * av_o * sol.y[0, -1] / MPC_CM


# =============================================================================
# 4. PURE MARKOVIAN TURBULENT DIFFUSION, CONTINUOUS-ASSEMBLY CHECK & VOVK LOS
# =============================================================================
def ds_const_eta(eta_mpckms, zi, zobs):
    if zobs >= zi:
        return 0.0
    val, _ = quad(lambda z: eta_mpckms * (1.0 + z) / H_bg_kms(z), zobs, zi, epsrel=1e-11)
    return val


def ds_yamashita_tng50(zi, zobs, h_val=h):
    """Yamashita, Tashiro & Ichiki (2026, arXiv:2607.09484) Eq. (22): 1.1e5 (1+z)^-2.3 kpc km/s."""
    if zobs >= zi:
        return 0.0
    H0_loc = 100.0 * h_val
    val, _ = quad(
        lambda z: 110.0 * (1.0 + z)**(-2.3) * (1.0 + z) / (H0_loc * math.sqrt(OM_M * (1.0 + z)**3 + OM_L)),
        zobs, zi, epsrel=1e-11
    )
    return val


def ftot_from_rmag(rth, nG=5.0e-3, fs=0.35, R_mode="sdss"):
    if rth <= 0.0:
        return fs, 0.0, 0.0, 0.0
    f_in = 1.0 - math.exp(-nG * (4.0 * np.pi / 3.0) * rth**3)
    if R_mode == "sdss":
        fshell_arr = 1.0 - np.maximum(0.0, 1.0 - rth / R_DIST_GRID)**3
        f_shell = float(np.trapezoid(R_DIST_PDF * fshell_arr, R_DIST_GRID))
    else:
        f_shell = 1.0 - max(0.0, 1.0 - rth / float(R_mode))**3
    f_void = 1.0 - (1.0 - f_shell) * (1.0 - f_in)
    f_tot = fs + (1.0 - fs) * f_void
    return f_tot, rth, f_shell, f_in


def diffusion_f_tot(ds, Bmin_cG, nG=5.0e-3, fs=0.35, xi_src=1.0, n_mult=3,
                    R_mode="sdss", B_G=1.0e-6, r_G_Mpc=7.0e-3):
    """Lark, Durrer & Schober (2026, arXiv:2611.35097) Eqs. (10), (20), (25)-(31) filling fraction."""
    if ds <= 0.0:
        return fs, 0.0, 0.0, 0.0
    rs = math.sqrt(2.0 * ds)
    arg = math.sqrt(2.0 / (3.0 * np.pi)) * (B_G / Bmin_cG) * (r_G_Mpc / rs)**n_mult * xi_src
    if arg <= 1.0:
        return fs, 0.0, 0.0, 0.0
    Lam = math.log(arg)
    rth = rs * math.sqrt(2.0 * Lam)
    return ftot_from_rmag(rth, nG=nG, fs=fs, R_mode=R_mode)


def F_lark(u, n):
    return math.erfc(u / 2.0) + (u / math.sqrt(math.pi)) * math.exp(-0.25 * u * u) * (1.0 + u * u / n)


def rmag_weighted_dipole(eta_fn, zi, zobs, Bmin_cG, w_fn, B_G=1.0e-6, r_G_Mpc=7.0e-3):
    """
    Time-dependent dipole Green's-kernel integral (Lark+ 2026 Eq. 15 /
    Seller & Sigl 2026 Eq. 3) with smooth source amplitude history m(z') = w_fn(z') m_0.
    """
    if zobs >= zi:
        return 0.0
    m = B_G * (r_G_Mpc**3) / math.sqrt(2.0)
    zp = np.linspace(zobs, zi, 200)
    integrand_ds = np.array([eta_fn(z) * (1.0 + z) / H_bg_kms(z) for z in zp])
    dz = np.diff(zp)
    sig = np.concatenate(([0.0], np.cumsum(0.5 * (integrand_ds[:-1] + integrand_ds[1:]) * dz)))
    ds_tot = float(sig[-1])
    if ds_tot <= 0.0:
        return 0.0
    s_pos = sig[1:]
    w_pos = np.array([w_fn(z) for z in zp[1:]])

    def B_of_r(r):
        u = r / np.sqrt(s_pos)
        expf = np.exp(-0.25 * u * u)
        kr = (u**3 / (2.0 * math.sqrt(math.pi) * s_pos)) * expf
        kt = ((u**5 / 8.0 - u**3 / 2.0) / (math.sqrt(math.pi) * s_pos)) * expf
        Ir = float(np.trapezoid(w_pos * kr, s_pos))
        It = float(np.trapezoid(w_pos * kt, s_pos))
        return (m / r**3) * math.sqrt((1.0 / 3.0) * Ir**2 + (2.0 / 3.0) * It**2)

    _, r_hi, _, _ = diffusion_f_tot(ds_tot, Bmin_cG, B_G=B_G, r_G_Mpc=r_G_Mpc)
    if r_hi <= 1e-3 or B_of_r(1e-2) <= Bmin_cG:
        return 0.0
    return brentq(lambda r: B_of_r(r) - Bmin_cG, 1e-2, max(r_hi * 1.2, 0.1), xtol=1e-4)


def ebl_pp_los_average(f_of_z_fn, z_src, tau0=3.0, beta_ebl=1.5):
    """
    EBL pair-production-weighted LOS average of f_tot(z) along a blazar sightline
    to z_src: p_pp(z) proportional to (d tau / dz) exp(-tau(z_src, z)).
    """
    def rate(z):
        return (1.0 + z)**(beta_ebl - 1.0) / H_bg_kms(z)
    z_g = np.linspace(0.0, z_src, 80)
    r_g = np.array([rate(z) for z in z_g])
    cum_from_0 = np.array([0.0] + [float(np.trapezoid(r_g[:i+1], z_g[:i+1])) for i in range(1, len(z_g))])
    norm_r = cum_from_0[-1]
    tau_from_src = tau0 * (1.0 - cum_from_0 / norm_r)
    dtau_dz = tau0 * (r_g / norm_r)
    w_pp = dtau_dz * np.exp(-tau_from_src)
    w_norm = float(np.trapezoid(w_pp, z_g))
    f_g = np.array([f_of_z_fn(z) for z in z_g])
    f_los = float(np.trapezoid(w_pp * f_g, z_g)) / w_norm
    z_mean = float(np.trapezoid(w_pp * z_g, z_g)) / w_norm
    return f_los, z_mean


# =============================================================================
# 5. SECTION VERIFICATION ROUTINES
# =============================================================================
def verify_hjb_and_odes(void):
    print("=" * 78)
    print("SECTION 1: EVOLVING SPHERICAL VOID & GENERALIZED THEOREM 1 VERIFICATION")
    print("=" * 78)
    print(f"Cosmology: H0={H0_KMS} km/s/Mpc, Om={OM_M}, Ol={OM_L}, Ob={OM_B}, "
          f"f_b={F_B:.5f}, t0={T0_GYR:.4f} Gyr")
    print(f"Mean baryon density: rho_b,0 = {RHO_B0:.3e} g/cm^3 ({RHO_B0_MSUN_MPC3:.3e} Msun/Mpc^3)")
    print(f"Fiducial void: Delta_v(0)={void.delta_v0:.2f}, a_v(0)={void.a_v0:.5f}, "
          f"Omega_k,v={void.om_kv:.5f}, a_acc={void.a_acc:.5f}")

    # 1a. Einstein-de Sitter analytical limit
    av_o_eds = 1.0
    Psi_eds = lambda a: quad(lambda ap: 1.0 / (ap**3 * H0_S * ap**(-1.5)), a, av_o_eds, epsrel=1e-13)[0]
    a_star_eds = brentq(lambda a: a**2 * H0_S * a**(-1.5) * Psi_eds(a) - 1.0, 1e-6, 0.999)
    Mv_eds = a_star_eds * Psi_eds(a_star_eds)
    assert abs(a_star_eds - 0.25) < 1e-11
    assert abs(Mv_eds / (0.5 / H0_S) - 1.0) < 1e-11
    print(f"EdS analytical check: a_*/a_o = {a_star_eds:.12f} (0.25), "
          f"M_v/(0.5 H0^-1) = {Mv_eds*2*H0_S:.12f} (1.0)")

    # 1b. HJB sign conditions across z_obs
    print("\nVoid evolution & Theorem 1 scale factors (E_ref = 2e57 erg):")
    print(f"{'z_obs':>6} {'Delta_v':>8} {'Hv/H':>7} {'a_v(z)':>8} {'a_*':>8} {'z_*':>7} "
          f"{'M_v [1e17s]':>12} {'x_max [cMpc]':>13}")
    E_ref = 2.0e57
    for z in [0.0, 0.75, 1.5, 2.0, 2.5]:
        av_o, a_star, M_v, K_x = void.thm1_params(z)
        assert a_star < void.a_acc
        for av in np.linspace(1e-3 * a_star, a_star * (1.0 - 1e-6), 40):
            g_val = av**2 * void.Hv(av) * void.Psi(av, av_o)
            alp = void.alpha(av)
            assert g_val > 1.0 and alp > 1.0 and alp * g_val > 1.0
        for av in np.linspace(a_star * (1.0 + 1e-6), av_o * (1.0 - 1e-6), 40):
            assert av**2 * void.Hv(av) * void.Psi(av, av_o) < 1.0
        t_star = void.tv(a_star)
        a_cos_star = brentq(lambda a: cosmic_time_a(a) - t_star, 1e-5, 1.0)
        z_star = 1.0 / a_cos_star - 1.0
        x_ref = K_x * (E_ref**0.2)
        print(f"{z:6.2f} {void.delta_v(z):8.4f} {void.Hv_over_H(z):7.4f} {av_o:8.4f} "
              f"{a_star:8.5f} {z_star:7.2f} {M_v/1e17:12.5f} {x_ref:13.4f}")

    # 1c. RK45 ODE verification
    def run_blast_ode(E_inj, z_obs, gamma_ad=5.0/3.0, eta_sh=1.0, omega_w=1.0,
                      x_w_cMpc=1.5, av_inj=None, include_buoy=False, rtol=1e-10):
        av_o, a_star, _, _ = void.thm1_params(z_obs)
        av_i = a_star if av_inj is None else av_inj
        y_w = (x_w_cMpc * MPC_CM) / ((1.0 + z_obs) * av_o)
        y0 = 1.0e-4 * MPC_CM / ((1.0 + z_obs) * av_o)
        ms0 = (4.0 * np.pi / 3.0) * RHO_B0 * omega_w * y0**3
        Eb0 = 0.5 * E_inj
        K0 = 0.5 * E_inj
        yd0 = math.sqrt(2.0 * K0 / ms0) / av_i
        p0 = ms0 * (av_i**2) * yd0
        gam_fac = 3.0 * (gamma_ad - 1.0)

        def rhs(av, state):
            y, p, Eb = state
            hv = void.Hv(av)
            dt_da = 1.0 / (av * hv)
            if omega_w <= 1.0 + 1e-12 or y < y_w:
                w = omega_w
                ms = (4.0 * np.pi / 3.0) * RHO_B0 * omega_w * y**3
            else:
                w = 1.0
                ms = (4.0 * np.pi / 3.0) * RHO_B0 * ((omega_w - 1.0) * y_w**3 + y**3)
            dms_dy = 4.0 * np.pi * RHO_B0 * w * y**2
            yd = p / (ms * av**2)
            buoy = (0.25 * OM_B * (H0_S**2) * ms * y / av) if include_buoy else 0.0
            dp_dt = gam_fac * Eb / y + buoy
            dEb_dt = -gam_fac * Eb * (hv + yd / y) + eta_sh * 0.5 * dms_dy * yd * (av * yd)**2
            return [yd * dt_da, dp_dt * dt_da, dEb_dt * dt_da]

        sol = solve_ivp(rhs, [av_i, av_o], [y0, p0, Eb0], method="RK45",
                        rtol=rtol, atol=1e-14, max_step=0.015)
        assert sol.success
        return (1.0 + z_obs) * av_o * sol.y[0, -1] / MPC_CM

    print("\nRK45 ODE verification of Theorem 1 sharpness & strict inequalities:")
    for z in [0.0, 1.5, 2.5]:
        x_th = void.x_max_twozone(E_ref, z, omega_w=1.0)
        x_ode = run_blast_ode(E_ref, z, gamma_ad=5.0/3.0, eta_sh=1.0, omega_w=1.0)
        x_ode_lo = run_blast_ode(E_ref, z, gamma_ad=5.0/3.0, eta_sh=1.0, omega_w=1.0, rtol=1e-7)
        rel_err = abs(x_ode - x_th) / x_th
        tol_err = abs(x_ode - x_ode_lo) / x_ode
        assert rel_err < 1e-6 and tol_err < 1e-6
        x_cr = run_blast_ode(E_ref, z, gamma_ad=4.0/3.0, eta_sh=1.0, omega_w=1.0)
        assert x_cr < x_th
        print(f"  Homogeneous z={z:3.1f}: Thm1={x_th:.6f}, RK45(5/3)={x_ode:.6f} "
              f"(rel_err={rel_err:.2e}, tol_conv={tol_err:.2e}), RK45(4/3 CR)={x_cr:.6f} ({x_cr/x_th:.4f}x)")

    # 1d. Zero-halo buoyancy HJB adjoint
    asym_exact = F_B / (6.0 - 5.0 * F_B)
    print(f"\nEvacuated-baryon self-gravity buoyancy (M_halo=0; a_v->0 limit f_b/(6-5f_b)={asym_exact:.5f}):")
    buoy_ratios = {}
    for z in [0.0, 0.75, 1.5, 2.5]:
        a_star_b, lU_max, x_ratio, asym_num = void.thm1_buoyancy_params(z)
        buoy_ratios[z] = x_ratio
        av_o = void.av_of_z(z)
        x_hjb_b = (1.0 + z) * av_o * ((15.0 / (4.0 * np.pi)) * (lU_max * E_ref) / RHO_B0)**0.2 / MPC_CM
        assert asym_num < 0.05 and abs(asym_num - asym_exact) < 1e-3
        if z in [0.0, 1.5, 2.5]:
            x_ode_b = run_blast_ode(E_ref, z, gamma_ad=5.0/3.0, eta_sh=1.0,
                                    av_inj=a_star_b, include_buoy=True, rtol=1e-11)
            rel_b = abs(x_ode_b - x_hjb_b) / x_hjb_b
            assert rel_b < 1e-7
            print(f"  z={z:4.2f}: a*_b={a_star_b:.5f}, HJB_b={x_hjb_b:.6f}, RK45_b={x_ode_b:.6f} "
                  f"(rel_err={rel_b:.2e}), boost={x_ratio:.5f}x (+{(x_ratio-1)*100:.2f}%), asym={asym_num:.5f}")
        else:
            print(f"  z={z:4.2f}: a*_b={a_star_b:.5f}, HJB_b={x_hjb_b:.6f}, "
                  f"boost={x_ratio:.5f}x (+{(x_ratio-1)*100:.2f}%), asym={asym_num:.5f}")

    # 1e. Two-zone dense-wall breakout quintic
    print("\nTwo-zone dense-wall breakout quintic (Corollary 2) vs RK45:")
    for E_test in [1.0e59, 1.0e60]:
        for ow in [3.0, 10.0]:
            x_th = void.x_max_twozone(E_test, 0.0, omega_w=ow, x_w_cMpc=1.5)
            x_vec = float(void.x_max_twozone_vec(np.array([E_test]), 0.0, omega_w=ow, x_w_cMpc=1.5)[0])
            x_ode = run_blast_ode(E_test, 0.0, gamma_ad=5.0/3.0, eta_sh=1.0, omega_w=ow, x_w_cMpc=1.5)
            rel_err = abs(x_ode - x_th) / x_th
            assert abs(x_vec - x_th) / x_th < 1e-12 and rel_err < 5e-4
            print(f"  Two-zone z=0, E={E_test:.0e}, ow={ow:4.1f}: Quintic={x_th:.5f}, "
                  f"RK45={x_ode:.5f} (rel_err={rel_err:.2e})")

    # 1f. Continuous MD14 Castor-McCray-Weaver CR wind ODE
    print("\nContinuous MD14 SFRD Castor-McCray-Weaver CR wind vs Theorem 1 ceiling (E_ref=2e57 erg):")
    weaver_ratios = {}
    for z in [0.0, 0.75, 1.5, 2.5]:
        x_th = void.x_max_twozone(E_ref, z)
        x_w0 = run_continuous_weaver_cr_void(void, E_ref, z, gamma_ad=4.0/3.0, T_void_K=0.0)
        x_w4 = run_continuous_weaver_cr_void(void, E_ref, z, gamma_ad=4.0/3.0, T_void_K=1.0e4)
        assert x_w4 <= x_w0 < x_th
        weaver_ratios[z] = (x_w0 / x_th, x_w4 / x_th)
        print(f"  z={z:4.2f}: Thm1={x_th:.4f} cMpc | Weaver CR(P0=0)={x_w0:.4f} ({x_w0/x_th:.3f}x) | "
              f"Weaver CR(T=1e4K)={x_w4:.4f} ({x_w4/x_th:.3f}x)")
    return weaver_ratios, buoy_ratios


def verify_corollaries(void):
    print("\n" + "=" * 78)
    print("SECTION 2: COROLLARIES 1-3 (COLLIMATION, COCOONS & EPOCH-SCOPED METALLICITY)")
    print("=" * 78)

    # Corollary 1a: Rigid biconical jet collimation penalty
    print("Rigid biconical jet collimation penalty (V_jet <= f_Omega^(2/5) V_sph):")
    for f_om in [0.5, 0.1, 0.05, 0.01]:
        len_boost = f_om**(-0.2)
        vol_pen = f_om**(0.4)
        assert abs(f_om * len_boost**3 - vol_pen) < 1e-14
        print(f"  f_Omega={f_om:4.2f}: reach boost={len_boost:.3f}x, volume penalty={vol_pen:.3f}x")

    # Corollary 1b: Laterally expanding prolate spheroidal cocoon penalty
    print("\nLaterally expanding prolate spheroidal cocoon penalty (aspect ratio lam = a/b):")
    for lam in [1.0, 2.0, 3.0, 5.0, 10.0]:
        e2 = 1.0 - 1.0 / (lam**2)
        integ_num, _ = quad(lambda mu: (1.0 - e2 * mu**2)**(-2.5), 0.0, 1.0, epsrel=1e-13)
        ratio_I_num = (lam**(-5.0 / 3.0)) * integ_num
        ratio_I_exact = (lam**(4.0 / 3.0) + 2.0 * lam**(-2.0 / 3.0)) / 3.0
        assert abs(ratio_I_num - ratio_I_exact) / ratio_I_exact < 1e-12
        vol_pen = ratio_I_exact**(-0.6)
        assert vol_pen <= 1.0 + 1e-15
        print(f"  lam={lam:4.1f}: I_coc/I_sph={ratio_I_exact:.4f} (quad diff={abs(ratio_I_num-ratio_I_exact):.1e}) "
              f"-> V_coc/V_sph <= {vol_pen:.3f}")

    # Corollary 3: Universal nuclear energy-to-metal ratio (MD14 Sec. 2 & Eq. 16)
    k_CC = 0.0068
    E_SN = 1.0e51
    y_Z_salp = 0.019
    y_Z_z0 = 0.015
    R_ret_salp = 0.27
    eps_Z_pop2 = (k_CC * E_SN) / (y_Z_salp * (1.0 - R_ret_salp))
    eps_Z_z0 = (k_CC * E_SN) / (y_Z_z0 * (1.0 - R_ret_salp))
    eps_Z_pop3 = 5.0e52 / 100.0
    Z_sun_md14 = 0.020
    Z_sun_ag89 = 0.0189
    Z_sun_gs98 = 0.0169
    Z_sun_asplund09 = 0.0134
    Z_sun_asplund05 = 0.0122
    mu_ion = 0.60

    # Carbon-to-total-metal conversion constants (Schaye+ 03 uses AG89 (C/H)_sun = 10^-3.45)
    A_C = 12.011
    X_IGM = 0.753           # Primordial hydrogen mass fraction (Y_p = 0.247)
    CH_SUN_SCHAYE = 10.0**(-3.45)
    Z_C_PER_CH = A_C * X_IGM * CH_SUN_SCHAYE  # 3.209e-3 absolute C mass frac per unit 10^[C/H]
    fC_AG89 = (A_C * 0.7068 * CH_SUN_SCHAYE) / Z_sun_ag89  # 0.1594
    fC_A09 = (A_C * 0.7381 * 10.0**(-3.57)) / Z_sun_asplund09  # 0.1781

    def e_avail_abs_eV(Z_abs, eps_w, eps_Z=eps_Z_pop2):
        """Available wind energy [eV/baryon] from scale-independent total metal mass fraction Z_abs = M_Z/M_b."""
        return (eps_w * (eps_Z / MSUN_G) * Z_abs * M_P) / EV_ERG

    def e_avail_eV(Z_ratio_sun, eps_w, eps_Z=eps_Z_pop2, Z_sun=Z_sun_md14):
        return e_avail_abs_eV(Z_ratio_sun * Z_sun, eps_w, eps_Z=eps_Z)

    h_cr_10k = (4.0 * K_B * 1.0e4 / mu_ion) / EV_ERG
    h_th_10k = (2.5 * K_B * 1.0e4 / mu_ion) / EV_ERG
    h_pdv_10k = (1.0 * K_B * 1.0e4 / mu_ion) / EV_ERG

    f_in_req_065 = (0.65 - 0.35) / 0.65   # 0.4615 (z=0)
    f_in_req_0875 = (0.875 - 0.35) / 0.65 # 0.8077 (z in [1,2], fig-vff)
    f_in_req_0560 = (0.560 - 0.35) / 0.65 # 0.3231 (z in [2,3], fig-vff)
    f_in_req_0780 = (0.780 - 0.35) / 0.65 # 0.6615 (z in [2,3], text)

    print(f"\nNuclear energy-to-metal ratio: Pop II (MD14 Z_sun) = {eps_Z_pop2:.3e} erg/Msun, "
          f"Z=0 CC (CL04) = {eps_Z_z0:.3e} erg/Msun, Pop III PISN = {eps_Z_pop3:.3e} erg/Msun")
    print(f"Carbon-to-total-metal conversion for Schaye+ 03 ([C/H] on AG89 (C/H)_sun=10^-3.45, X_IGM={X_IGM}):")
    print(f"  Z_C,abs = {Z_C_PER_CH:.4e} * 10^[C/H]; Z_abs = (Z_C,abs/f_C):")
    for clbl, fC_val in [("Exact AG89 solar (f_C=0.1594, X_IGM/X_sun=1.065)", fC_AG89),
                         ("Canonical MD14 Z_sun=0.020 baseline", Z_C_PER_CH / Z_sun_md14),
                         ("Asplund+09 solar (f_C=0.1781)", fC_A09),
                         ("CC-SN alpha-enh [O/C]~+0.25 (f_C=0.11)", 0.11),
                         ("CC-SN strong alpha-enh (f_C=0.10)", 0.10),
                         ("Pure Pop III PISN (f_C=0.05)", 0.05)]:
        k_c = Z_C_PER_CH / fC_val
        f_cr_z2 = e_avail_abs_eV(k_c * 7.643e-4, 0.10) / h_cr_10k
        f_th_z2 = e_avail_abs_eV(k_c * 7.643e-4, 0.10) / h_th_10k
        f_cr_z3 = e_avail_abs_eV(k_c * 1.019e-3, 0.10) / h_cr_10k
        f_th_z3 = e_avail_abs_eV(k_c * 1.019e-3, 0.10) / h_th_10k
        if fC_val >= 0.10:
            assert f_cr_z3 < f_in_req_0560 and f_th_z3 < f_in_req_0560
        print(f"    {clbl:48s}: k={k_c:.5f} ({k_c/Z_sun_md14:.3f}x) -> "
              f"z=2.0: {f_cr_z2:.3f}/{f_th_z2:.3f} | z=3.0: {f_cr_z3:.3f}/{f_th_z3:.3f}")

    # 2a. Schaye et al. (2003, astro-ph/0306469) DIRECTLY MEASURED EPOCH z in [1.8, 4.1]
    print("\n--- Corollary 3A: Schaye et al. (2003) MEASURED EPOCH z in [1.8, 4.1] ---")
    print("  (Schaye+ 03 Sec. 6 explicitly warns fits are valid on z=1.8-4.1, log(delta)=-0.5-1.8")
    print("   and extrapolations outside this range could be inaccurate.)")
    for z_s in [1.8, 2.0, 2.5, 3.0, 4.0]:
        med_v = -3.47 + 0.08 * (z_s - 3.0) + 0.65 * (-0.5 - 0.5)
        sig_v = 0.76 + 0.02 * (z_s - 3.0) - 0.23 * (-0.5 - 0.5)
        mean_v = 10.0**(med_v + 0.5 * (sig_v**2) * math.log(10.0))
        ea_v = e_avail_eV(mean_v, 0.10)
        f_cr_v = ea_v / h_cr_10k
        f_th_v = ea_v / h_th_10k
        if abs(z_s - 3.0) < 1e-6:
            assert abs(mean_v - 1.019e-3) < 2e-5
        assert f_cr_v < f_in_req_0560 and f_th_v < f_in_req_0560
        print(f"  z={z_s:3.1f} (log delta=-0.5): med=10^{med_v:.2f}, sig={sig_v:.2f}, "
              f"mean={mean_v:.3e} Zsun -> f_in(CR)<={f_cr_v:.3f}, f_in(th)<={f_th_v:.3f}")

    # Required post-reionization absolute total metal mass fractions Z_abs,req & solar-scale equivalents
    print("\nPost-reionization required Z_abs,req = M_Z/M_b thresholds (eps_w=0.10, T_v=1e4 K):")
    for lbl, f_req in [("z=0 (f_tot=0.65 -> f_in=0.462)", f_in_req_065),
                       ("z in [2,3] fig (f_tot=0.560 -> f_in=0.323)", f_in_req_0560),
                       ("z in [2,3] txt (f_tot=0.780 -> f_in=0.662)", f_in_req_0780),
                       ("z in [1.8,2] fig (f_tot=0.875 -> f_in=0.808)", f_in_req_0875)]:
        Zabs_cr = (f_req * h_cr_10k) / e_avail_abs_eV(1.0, 0.10)
        Zabs_th = (f_req * h_th_10k) / e_avail_abs_eV(1.0, 0.10)
        print(f"  {lbl:44s}: Z_abs={Zabs_cr:.3e}/{Zabs_th:.3e} | "
              f"Z_0.02={Zabs_cr/Z_sun_md14:.3e}/{Zabs_th/Z_sun_md14:.3e} | "
              f"Z_A05={Zabs_cr/Z_sun_asplund05:.3e}/{Zabs_th/Z_sun_asplund05:.3e}")

    Zabs_req_065_cr = (f_in_req_065 * h_cr_10k) / e_avail_abs_eV(1.0, 0.10)
    Zabs_req_065_th = (f_in_req_065 * h_th_10k) / e_avail_abs_eV(1.0, 0.10)
    assert abs(Zabs_req_065_cr - 1.030e-4) < 5e-7 and abs(Zabs_req_065_th - 6.438e-5) < 5e-7
    assert abs((Zabs_req_065_cr / Z_sun_md14) / 1e-3 - 5.15) < 0.02
    assert abs((Zabs_req_065_cr / Z_sun_asplund05) / 1e-3 - 8.44) < 0.02

    # Post-reionization parametric grid (valid directly at z in [1.8, 4.1]; assumption-only if extrapolated to z=0)
    for T_v, tlbl in [(1.0e4, "T_v=1e4 K (fiducial Ly-a)"), (5.0e3, "T_v=5000 K (delta=0.25 void)")]:
        h_cr_eV = (4.0 * K_B * T_v / mu_ion) / EV_ERG
        h_th_eV = (2.5 * K_B * T_v / mu_ion) / EV_ERG
        h_pdv_eV = (1.0 * K_B * T_v / mu_ion) / EV_ERG
        print(f"\nPost-reionization cavity enthalpy ({tlbl}, mu=0.60): "
              f"h_CR={h_cr_eV:.3f}, h_th={h_th_eV:.3f}, bare P0*dV={h_pdv_eV:.3f} eV/baryon")
        for Z_sun_frac, zlbl in [(1.0e-3, "1.0e-3 Zsun (Schaye03 z=3 void-edge)"),
                                 (1.585e-3, "1.6e-3 Zsun (Schaye03 full-IGM mean)"),
                                 (3.0e-3, "3.0e-3 Zsun (alpha-enh/2x sys upper)")]:
            for ew in ([0.10, 0.20, 0.30] if T_v == 1.0e4 else [0.10]):
                ea = e_avail_eV(Z_sun_frac, ew)
                f_cr = min(1.0, ea / h_cr_eV)
                f_th = min(1.0, ea / h_th_eV)
                f_pdv = min(1.0, ea / h_pdv_eV)
                if T_v == 1.0e4 and ew == 0.10 and Z_sun_frac <= 1.6e-3:
                    assert f_cr < 0.15
                print(f"  {zlbl:38s}, eps_w={ew:.2f}: e_avail={ea:.3f} eV/b -> "
                      f"f_in(CR)<={f_cr:.3f}, f_in(th)<={f_th:.3f}, bare_PdV<={f_pdv:.3f}")

    # 2b. Stocke et al. (2007, arXiv:0708.4362) DIRECT z <= 0.1 VOID-ABSORBER LIMITS -> z=0 IS OPEN!
    # Evaluated SELF-CONSISTENTLY on Stocke's native Asplund+ 2005 scale (Z_sun=0.0122) AND on
    # Stocke Sec. 4's explicitly shifted GS98/AG89 carbon (-0.13 dex) & oxygen (-0.17 dex) scales.
    print("\n--- Corollary 3B: Stocke et al. (2007, arXiv:0708.4362) z <= 0.1 Void Limits (SELF-CONSISTENT) ---")
    stocke_scales = [
        ("Native Asplund+ 05 (Z_sun=0.0122, unshifted)",         Z_sun_asplund05, 0.00),
        ("GS98 C-shifted (-0.13 dex, Z_sun=0.0169)",             Z_sun_gs98,     -0.13),
        ("Canonical MD14/AG89 C-shifted (-0.13 dex, Z_sun=0.020)", Z_sun_md14,   -0.13),
        ("Canonical MD14/AG89 O-shifted (-0.17 dex, Z_sun=0.020)", Z_sun_md14,   -0.17),
    ]
    for zscale_lbl, zsun_val, dlog in stocke_scales:
        zreq_cr_s = Zabs_req_065_cr / zsun_val
        zreq_th_s = Zabs_req_065_th / zsun_val
        print(f"  [{zscale_lbl}: Z_req(0.462) = {zreq_cr_s:.3e} CR / {zreq_th_s:.3e} th]")
        for logZ0, slbl in [(-2.2, "lower -1sig"), (-1.8, "central limit"), (-1.4, "upper +1sig")]:
            logZ = logZ0 + dlog
            Z_val = 10.0**logZ
            Z_abs = Z_val * zsun_val
            ea = e_avail_abs_eV(Z_abs, 0.10)
            f_cr_raw = ea / h_cr_10k
            f_th_raw = ea / h_th_10k
            f_cr = min(1.0, f_cr_raw)
            f_th = min(1.0, f_th_raw)
            if logZ0 >= -1.8:
                # Central and +1sig limits strictly exceed f_in=0.462 on ALL consistent solar scales!
                assert f_cr > f_in_req_065 and f_th > f_in_req_065
            else:
                # Lower -1sig edge sits slightly below 0.462 for CR (0.345-0.419) and above for thermal (0.552-0.671)
                assert f_cr < f_in_req_065 and f_th > f_in_req_065
            print(f"    {slbl:14s} (10^{logZ:5.2f} Zsun, Z_abs={Z_abs:.3e}): e_avail={ea:5.2f} eV/b -> "
                  f"f_in(CR)<={f_cr:.3f}, f_in(th)<={f_th:.3f} | "
                  f"Z_abs/Z_req={Z_abs/Zabs_req_065_cr:.2f}x (CR) / {Z_abs/Zabs_req_065_th:.2f}x (th)")

    # 2c. Pre-reionization (z > 7, P_0 = 0): Theorem 1 + Holder inequality & critical n_src / eps_w
    rho_b_void_Msun_Mpc3 = void.delta_v0 * RHO_B0_MSUN_MPC3
    print(f"\nPre-reionization (z>7, P_0=0) Theorem 1 + Holder ceiling (rho_b,void = {rho_b_void_Msun_Mpc3:.3e} Msun/Mpc^3):")
    for z_obs in [0.0, 1.5, 2.0, 2.5]:
        _, _, _, K_x = void.thm1_params(z_obs)
        if z_obs == 0.0:
            z_entries = [
                ("1.0e-3 Z0.02 (assump. Schaye)", 1.0e-3 * Z_sun_md14, False),
                ("1.6e-3 Z0.02 (assump. Schaye)", 1.585e-3 * Z_sun_md14, False),
                ("10^-2.2 ZA05 (Stocke -1sig)",   (10.0**-2.2) * Z_sun_asplund05, True),
                ("10^-1.8 ZA05 (Stocke central)", (10.0**-1.8) * Z_sun_asplund05, True),
            ]
        else:
            z_entries = [
                ("1.0e-3 Z0.02 (Schaye)", 1.0e-3 * Z_sun_md14, False),
                ("1.6e-3 Z0.02 (Schaye)", 1.585e-3 * Z_sun_md14, False),
            ]
        for zlbl, Z_abs, is_stocke in z_entries:
            u_E = 0.10 * eps_Z_pop3 * Z_abs * rho_b_void_Msun_Mpc3
            row = [f"  z={z_obs:3.1f}, {zlbl:30s} (Z_abs={Z_abs:.2e}):"]
            for n_src in [0.1, 1.0, 10.0]:
                Q_max = (4.0 * np.pi / 3.0) * (K_x**3) * (n_src**0.4) * (u_E**0.6)
                f_max = 1.0 - np.exp(-Q_max)
                x_b = (3.0 * Q_max / (4.0 * np.pi * n_src))**(1.0 / 3.0)
                if z_obs == 0.0 and n_src == 10.0:
                    assert f_max > f_in_req_065, "z=0 minihalo ceiling at n=10 must exceed 0.462 (OPEN)"
                if z_obs == 0.0 and is_stocke and Z_abs > 1.5e-4 and n_src == 1.0:
                    assert f_max > f_in_req_065, "z=0 minihalo ceiling under Stocke central exceeds 0.462 already at n=1"
                if z_obs in [2.0, 2.5] and Z_abs <= 3.5e-5 and n_src <= 10.0:
                    assert f_max < f_in_req_0560, "Measured Schaye epoch z=2.0-2.5 Pop III stays < 0.323 for n<=10"
                row.append(f"n={n_src:g}->f<={f_max:.3f}(xb={x_b:.2f})")
            print("  ".join(row))

    print("\nPre-reionization Pop III critical source density n_src,crit (eps_w=0.10) & critical eps_w (n=1, 10):")
    pop3_specs = [
        (0.0, f_in_req_065,  "z=0 [assump. Schaye] (0.462)",  Z_sun_md14,      [1.0e-3, 1.585e-3, 3.0e-3]),
        (0.0, f_in_req_065,  "z=0 [Stocke07 A05] (0.462)",    Z_sun_asplund05, [10.0**-2.2, 10.0**-1.8, 10.0**-1.4]),
        (1.5, f_in_req_0875, "z=1.5 [extrap. Schaye] (0.808)",Z_sun_md14,      [1.0e-3, 1.585e-3, 3.0e-3]),
        (2.0, f_in_req_0875, "z=2.0 [Schaye meas.] (0.808)",  Z_sun_md14,      [1.0e-3, 1.585e-3, 3.0e-3]),
        (2.0, f_in_req_0560, "z=2.0 [Schaye meas.] (0.323)",  Z_sun_md14,      [1.0e-3, 1.585e-3, 3.0e-3]),
        (2.5, f_in_req_0560, "z=2.5 [Schaye meas.] (0.323)",  Z_sun_md14,      [1.0e-3, 1.585e-3, 3.0e-3]),
        (2.5, f_in_req_0780, "z=2.5 [Schaye meas.] (0.662)",  Z_sun_md14,      [1.0e-3, 1.585e-3, 3.0e-3]),
    ]
    for z_obs, f_req_in, lbl, zsun_loc, Z_vals in pop3_specs:
        _, _, _, K_x = void.thm1_params(z_obs)
        Q_req = -math.log(1.0 - f_req_in)
        for Z_sun_frac in Z_vals:
            Z_abs = Z_sun_frac * zsun_loc
            u_E = 0.10 * eps_Z_pop3 * Z_abs * rho_b_void_Msun_Mpc3
            n_crit = (Q_req / ((4.0 * np.pi / 3.0) * (K_x**3) * (u_E**0.6)))**2.5
            xb_crit = (3.0 * Q_req / (4.0 * np.pi * n_crit))**(1.0 / 3.0)
            ew_n1 = 0.10 * (Q_req / ((4.0 * np.pi / 3.0) * (K_x**3) * (u_E**0.6)))**(5.0 / 3.0)
            ew_n10 = 0.10 * (Q_req / ((4.0 * np.pi / 3.0) * (K_x**3) * (10.0**0.4) * (u_E**0.6)))**(5.0 / 3.0)
            if z_obs == 0.0 and zsun_loc == Z_sun_md14 and abs(Z_sun_frac - 1.585e-3) < 1e-5:
                assert 3.9 < n_crit < 4.2
            if z_obs == 0.0 and zsun_loc == Z_sun_asplund05 and abs(Z_sun_frac - 10.0**-1.8) < 1e-5:
                assert 0.25 < n_crit < 0.29
            if z_obs == 2.0 and f_req_in == f_in_req_0560 and abs(Z_sun_frac - 1.585e-3) < 1e-5:
                assert 15.0 < n_crit < 17.0
            print(f"  {lbl:32s} Z={Z_sun_frac:.2e} (Z_abs={Z_abs:.2e}): n_crit={n_crit:7.2f} Mpc^-3 (xb={xb_crit:.3f} cMpc) "
                  f"| ew_crit(n=1/10)={ew_n1:.3f}/{ew_n10:.3f}")


def compute_agn_critical_eps_all(void, rho_BH0, M_agn_cut_5lh, omega_w=1.0,
                                 agn_radius_scale=1.0, eps_w=0.10, fs=0.35, tau0=3.0):
    """
    Fast, accurate joint inversion for critical eps_AGN crossing:
      - f_tot(z=0) = 0.65
      - f_LOS(Ton 116, z=1.06, beta=1.5) = 0.875
      - f_LOS(RBS 1432, z=1.51, beta=1.5) = 0.875
      - f_LOS(RBS 1432, z=1.51, beta=3.0) = 0.875
    """
    e_z0 = brentq(
        lambda e: compute_outflow_filling(void, 0.0, eps_w=eps_w, eps_AGN=e, rho_BH0=rho_BH0,
                                          M_agn_cut_5lh=M_agn_cut_5lh, fs=fs, omega_w=omega_w,
                                          agn_radius_scale=agn_radius_scale)[3] - 0.65,
        1e-5, 2.0, xtol=1e-5
    )

    z_g = np.linspace(0.0, 1.52, 9)
    e_tab = np.array([0.005, 0.012, 0.025, 0.05, 0.10, 0.18, 0.30, 0.55])

    def eval_three(e):
        fc = np.array([
            compute_outflow_filling(void, z, eps_w=eps_w, eps_AGN=e, rho_BH0=rho_BH0,
                                    M_agn_cut_5lh=M_agn_cut_5lh, fs=fs, omega_w=omega_w,
                                    agn_radius_scale=agn_radius_scale)[3]
            for z in z_g
        ])
        fn = lambda z: float(np.interp(z, z_g, fc))
        return (
            ebl_pp_los_average(fn, 1.06, tau0=tau0, beta_ebl=1.5)[0],
            ebl_pp_los_average(fn, 1.51, tau0=tau0, beta_ebl=1.5)[0],
            ebl_pp_los_average(fn, 1.51, tau0=tau0, beta_ebl=3.0)[0],
        )

    tab_vals = np.array([eval_three(e) for e in e_tab])

    roots = []
    specs = [(0, 1.06, 1.5), (1, 1.51, 1.5), (2, 1.51, 3.0)]
    for col, zs, beta in specs:
        y = tab_vals[:, col] - 0.875
        idx = int(np.where(y >= 0.0)[0][0])
        lo, hi = float(e_tab[max(0, idx - 1)]), float(e_tab[idx])

        def res_single(e):
            fc = np.array([
                compute_outflow_filling(void, z, eps_w=eps_w, eps_AGN=e, rho_BH0=rho_BH0,
                                        M_agn_cut_5lh=M_agn_cut_5lh, fs=fs, omega_w=omega_w,
                                        agn_radius_scale=agn_radius_scale)[3]
                for z in z_g
            ])
            return ebl_pp_los_average(lambda z: float(np.interp(z, z_g, fc)), zs, tau0=tau0, beta_ebl=beta)[0] - 0.875

        e_r = brentq(res_single, lo, hi, xtol=1e-4, rtol=2e-3)
        assert abs(res_single(e_r)) < 5e-4
        roots.append(e_r)

    return e_z0, roots[0], roots[1], roots[2]


def main():
    t_start = time.time()
    void = BirkhoffVoid(delta_v0=0.20)
    weaver_ratios, buoy_ratios = verify_hjb_and_odes(void)
    verify_corollaries(void)

    # =========================================================================
    # SECTION 3: CONDITIONAL OUTFLOW CEILINGS, EFFICIENCY & VOID-DENSITY THRESHOLDS
    # =========================================================================
    print("\n" + "=" * 78)
    print("SECTION 3: CONDITIONAL OUTFLOW CEILINGS, EFFICIENCIES & VOID-DENSITY BOUNDARIES")
    print("=" * 78)

    sfrd0 = cum_sfrd_md14(0.0)
    n_sn0 = 0.0068 * sfrd0
    rho_bh_md14 = sfrd0 / 3300.0
    print(f"MD14 cosmic budgets (z=0): cum_SFRD={sfrd0:.4e} Msun/Mpc^3, "
          f"n_SN(0)={n_sn0:.3e} Mpc^-3, rho_BH(MD14 Fig.15)={rho_bh_md14:.3e} Msun/Mpc^3")

    # Quadrature & faint-end convergence checks
    _, _, _, ft_lo = compute_outflow_filling(void, 0.0, eps_w=0.10, eps_AGN=0.0, n_M=120, n_r=60)
    _, _, _, ft_hi = compute_outflow_filling(void, 0.0, eps_w=0.10, eps_AGN=0.0, n_M=360, n_r=180)
    _, _, _, ft_m10 = compute_outflow_filling(void, 0.0, eps_w=0.10, eps_AGN=0.0, M_faint=-10.0)
    quad_err = abs(ft_hi - ft_lo)
    assert quad_err < 5e-4
    print(f"Quadrature convergence check (n_M=120,n_r=60 vs 360,180): |df| = {quad_err:.2e}")
    print(f"Faint-end cutoff check (M_faint=-13 vs -10, z=0 SN+CR): {ft_hi:.4f} vs {ft_m10:.4f} (+{ft_m10-ft_hi:.4f})")

    nv15 = quad(lambda M: schechter_phi(M, HOYLE_VOID), -26.0, -15.0)[0]
    nv13 = quad(lambda M: schechter_phi(M, HOYLE_VOID), -26.0, -13.0)[0]
    assert abs(nv15 - 4.539e-3) < 1e-5 and abs(nv13 - 7.782e-3) < 1e-5
    print(f"Hoyle+ 2005 check: raw n_v(<-15)={nv15:.3e} (Lark+26 Tab.2: 4.5e-3), "
          f"n_v(<-13)={nv13:.3e} (7.8e-3), L_bar={L_BAR_TOT:.3e} Lsun/Mpc^3, f_L,void={LV_TOT/L_BAR_TOT:.4f}")

    scenarios = [
        ("SN+CR Thm1 (eps_w=0.10, ZERO loss)",     0.10, 0.00, 4.6e5,       -20.0, 1.0,  "thm1"),
        ("SN+CR Thm1 + zero-halo buoyancy",        0.10, 0.00, 4.6e5,       -20.0, 1.0,  "buoy"),
        ("SN+CR Weaver CR (eps_w=0.10, P0=0)",     0.10, 0.00, 4.6e5,       -20.0, 1.0,  "weaver"),
        ("SN+CR Thm1 (eps_w=0.30)",                0.30, 0.00, 4.6e5,       -20.0, 1.0,  "thm1"),
        ("SN+CR Thm1 (eps_w=1.00, energy limit)",  1.00, 0.00, 4.6e5,       -20.0, 1.0,  "thm1"),
        ("SN+CR+AGN Thm1 (MD14 BH, M<-20, e=.01)", 0.10, 0.01, rho_bh_md14, -20.0, 1.0,  "thm1"),
        ("SN+CR+AGN Thm1 (Shankar M<-20, e=.01)",  0.10, 0.01, 4.6e5,       -20.0, 1.0,  "thm1"),
        ("SN+CR+AGN Thm1 (Shankar M<-20, ow=10)",  0.10, 0.01, 4.6e5,       -20.0, 10.0, "thm1"),
        ("SN+CR+AGN Thm1 (Shankar M<-20, e=.05)",  0.10, 0.05, 4.6e5,       -20.0, 1.0,  "thm1"),
        ("SN+CR+AGN Thm1 (Holder dwarf, e=.01)",   0.10, 0.01, 4.6e5,       None,  1.0,  "thm1"),
        ("SN+CR+AGN Thm1 (Holder dwarf, e=.05)",   0.10, 0.05, 4.6e5,       None,  1.0,  "thm1"),
    ]
    outflow_results = {}
    for label, ew, eagn, rbh, mcut, ow, mode in scenarios:
        print(f"\n--- {label} ---")
        outflow_results[label] = {}
        for z in [0.0, 0.75, 1.5, 2.5]:
            rscale = weaver_ratios[z][0] if mode == "weaver" else (buoy_ratios[z] if mode == "buoy" else 1.0)
            fi, fw, fv, ft_35 = compute_outflow_filling(
                void, z, eps_w=ew, eps_AGN=eagn, rho_BH0=rbh,
                M_agn_cut_5lh=mcut, fs=0.35, R_mode="sdss", omega_w=ow, radius_scale=rscale
            )
            fs_n = fs_nexus_cautun14(z)
            _, _, _, ft_nex = compute_outflow_filling(
                void, z, eps_w=ew, eps_AGN=eagn, rho_BH0=rbh,
                M_agn_cut_5lh=mcut, fs=fs_n, R_mode="sdss", omega_w=ow, radius_scale=rscale
            )
            outflow_results[label][z] = (fi, fw, fv, ft_35, ft_nex)
            print(f"  z={z:4.2f}: f_in={fi:.3f}, f_wall={fw:.3f}, f_void={fv:.3f} "
                  f"-> f_tot(fs=0.35)={ft_35:.3f} | NEXUS+(fs={fs_n:.2f})={ft_nex:.3f}")

    # Conditional assertions on z=0 at fiducial Delta_v(0)=0.20
    assert outflow_results["SN+CR Thm1 (eps_w=0.10, ZERO loss)"][0.0][3] < 0.65
    assert outflow_results["SN+CR Thm1 + zero-halo buoyancy"][0.0][3] < 0.65
    assert outflow_results["SN+CR Weaver CR (eps_w=0.10, P0=0)"][0.0][3] < 0.55
    assert outflow_results["SN+CR Thm1 (eps_w=0.30)"][0.0][3] > 0.65  # OPEN at eps_w=0.30
    assert outflow_results["SN+CR+AGN Thm1 (MD14 BH, M<-20, e=.01)"][0.0][3] > 0.77  # OPEN at z=0
    assert outflow_results["SN+CR+AGN Thm1 (Holder dwarf, e=.01)"][0.0][3] > 0.92   # OPEN at z=0

    # Critical SN wind efficiency eps_w,crit at z=0 (f=0.65 and 0.67) across Delta_v(0)
    print("\nCritical SN+CR wind efficiency eps_w,crit at z=0 (eps_AGN=0) across Delta_v(0):")
    for dv in [0.10, 0.15, 0.20, 0.30]:
        v_tmp = BirkhoffVoid(delta_v0=dv)
        ew65_35 = brentq(lambda ew: compute_outflow_filling(v_tmp, 0.0, eps_w=ew, eps_AGN=0.0, fs=0.35)[3] - 0.65, 0.005, 2.0, xtol=1e-5)
        ew67_35 = brentq(lambda ew: compute_outflow_filling(v_tmp, 0.0, eps_w=ew, eps_AGN=0.0, fs=0.35)[3] - 0.67, 0.005, 2.0, xtol=1e-5)
        ew65_23 = brentq(lambda ew: compute_outflow_filling(v_tmp, 0.0, eps_w=ew, eps_AGN=0.0, fs=0.23)[3] - 0.65, 0.005, 2.0, xtol=1e-5)
        if abs(dv - 0.20) < 1e-6:
            ew65_w35 = brentq(lambda ew: compute_outflow_filling(v_tmp, 0.0, eps_w=ew, eps_AGN=0.0, fs=0.35, radius_scale=weaver_ratios[0.0][0])[3] - 0.65, 0.01, 5.0, xtol=1e-5)
            ew65_w23 = brentq(lambda ew: compute_outflow_filling(v_tmp, 0.0, eps_w=ew, eps_AGN=0.0, fs=0.23, radius_scale=weaver_ratios[0.0][0])[3] - 0.65, 0.01, 5.0, xtol=1e-5)
            assert 0.15 < ew65_35 < 0.16 and 0.44 < ew65_w35 < 0.46
            print(f"  Delta_v(0)={dv:.2f}: Thm1 eps_w,crit(0.65/0.67)={ew65_35:.3f}/{ew67_35:.3f} (fs=0.35) | "
                  f"NEXUS+={ew65_23:.3f} | Weaver CR(0.65)={ew65_w35:.3f} (fs=0.35) / {ew65_w23:.3f} (NEXUS+)")
        elif abs(dv - 0.10) < 1e-6:
            wr10 = run_continuous_weaver_cr_void(v_tmp, 2.0e57, 0.0, gamma_ad=4.0/3.0, T_void_K=0.0) / v_tmp.x_max_twozone(2.0e57, 0.0)
            ew65_w10_35 = brentq(lambda ew: compute_outflow_filling(v_tmp, 0.0, eps_w=ew, eps_AGN=0.0, fs=0.35, radius_scale=wr10)[3] - 0.65, 0.01, 5.0, xtol=1e-5)
            ew65_w10_23 = brentq(lambda ew: compute_outflow_filling(v_tmp, 0.0, eps_w=ew, eps_AGN=0.0, fs=0.23, radius_scale=wr10)[3] - 0.65, 0.01, 5.0, xtol=1e-5)
            _, _, _, fw10_35 = compute_outflow_filling(v_tmp, 0.0, eps_w=0.10, eps_AGN=0.0, fs=0.35, radius_scale=wr10)
            _, _, _, fw10_23 = compute_outflow_filling(v_tmp, 0.0, eps_w=0.10, eps_AGN=0.0, fs=0.23, radius_scale=wr10)
            assert ew65_35 < 0.10 and fw10_35 < 0.65
            print(f"  Delta_v(0)={dv:.2f}: Thm1 eps_w,crit(0.65/0.67)={ew65_35:.3f}/{ew67_35:.3f} (fs=0.35) | "
                  f"NEXUS+={ew65_23:.3f} | Weaver CR(eps_w=0.10)={fw10_35:.3f}/{fw10_23:.3f}, eps_w,crit={ew65_w10_35:.3f}/{ew65_w10_23:.3f}")
        else:
            print(f"  Delta_v(0)={dv:.2f}: Thm1 eps_w,crit(0.65/0.67)={ew65_35:.3f}/{ew67_35:.3f} (fs=0.35) | "
                  f"NEXUS+={ew65_23:.3f}")

    # Void-density sweep & exact critical Delta_v,crit(0) at fiducial eps_w = 0.10 (Reviewer Point 2!)
    print("\nVoid-density dependence of fiducial SN+CR (eps_w=0.10, eps_AGN=0) & critical Delta_v,crit(0):")
    for fs_val, flbl in [(0.35, "fs=0.35"), (0.23, "NEXUS+ fs=0.23")]:
        dv65 = brentq(lambda dv: compute_outflow_filling(BirkhoffVoid(delta_v0=dv), 0.0, eps_w=0.10, eps_AGN=0.0, fs=fs_val)[3] - 0.65, 0.04, 0.50, xtol=1e-5)
        dv67 = brentq(lambda dv: compute_outflow_filling(BirkhoffVoid(delta_v0=dv), 0.0, eps_w=0.10, eps_AGN=0.0, fs=fs_val)[3] - 0.67, 0.04, 0.50, xtol=1e-5)
        if fs_val == 0.35:
            assert abs(dv65 - 0.1351) < 5e-4 and abs(dv67 - 0.1161) < 5e-4
        else:
            assert abs(dv65 - 0.0849) < 5e-4
        print(f"  Critical Delta_v,crit(0) at eps_w=0.10 ({flbl:14s}): f_tot=0.65 -> {dv65:.4f} | f_tot=0.67 -> {dv67:.4f}")

    for dv in [0.08, 0.10, 0.135, 0.15, 0.20, 0.30]:
        v_tmp = BirkhoffVoid(delta_v0=dv)
        fi0, fw0, fv0, f0_35 = compute_outflow_filling(v_tmp, 0.0, eps_w=0.10, eps_AGN=0.0, fs=0.35)
        _, _, _, f0_23 = compute_outflow_filling(v_tmp, 0.0, eps_w=0.10, eps_AGN=0.0, fs=0.23)
        _, _, _, f15_agn = compute_outflow_filling(v_tmp, 1.5, eps_w=0.10, eps_AGN=0.01, rho_BH0=4.6e5, M_agn_cut_5lh=-20.0, fs=0.35)
        if abs(dv - 0.10) < 1e-6:
            assert abs(f0_35 - 0.6900) < 5e-4 and f0_35 > 0.65
            _, _, b10, _ = v_tmp.thm1_buoyancy_params(0.0)
            _, _, _, f0_35_b = compute_outflow_filling(v_tmp, 0.0, eps_w=0.10, eps_AGN=0.0, fs=0.35, radius_scale=b10)
            assert abs(f0_35_b - 0.6928) < 5e-4
            print(f"  Delta_v(0)={dv:5.3f}: f_in={fi0:.3f}, f_wall={fw0:.3f} -> z=0 SN+CR f_tot={f0_35:.3f} "
                  f"(buoy={f0_35_b:.3f}, OPEN >0.65!) | NEXUS+={f0_23:.3f} | z=1.5 AGN(.01)={f15_agn:.3f}")
        else:
            tag = "OPEN >0.65" if f0_35 > 0.65 else "below 0.65"
            print(f"  Delta_v(0)={dv:5.3f}: f_in={fi0:.3f}, f_wall={fw0:.3f} -> z=0 SN+CR f_tot={f0_35:.3f} "
                  f"({tag}) | NEXUS+={f0_23:.3f} | z=1.5 AGN(.01)={f15_agn:.3f}")

    # Verify high-z (z in [1,2]) behavior at deep-void Delta_v(0) = 0.10
    v10 = BirkhoffVoid(delta_v0=0.10)
    z_out_grid = np.linspace(0.0, 2.0, 21)
    print("\nDeep-void Delta_v(0)=0.10 high-z check along Ton 116 / RBS 1432 (fs=0.35, tau0=3.0, beta=1.5):")
    for lbl, ew, eagn, mcut in [("Pure SN+CR (eps_w=0.10)",             0.10, 0.00, -20.0),
                                ("Pure SN+CR (eps_w=1.00, energy lim)", 1.00, 0.00, -20.0),
                                ("Shankar Massive AGN (eps_AGN=0.01)",  0.10, 0.01, -20.0),
                                ("Shankar Massive AGN (eps_AGN=0.05)",  0.10, 0.05, -20.0)]:
        fc = np.array([compute_outflow_filling(v10, z, eps_w=ew, eps_AGN=eagn, rho_BH0=4.6e5, M_agn_cut_5lh=mcut, fs=0.35)[3] for z in z_out_grid])
        f_ton, _ = ebl_pp_los_average(lambda z: float(np.interp(z, z_out_grid, fc)), 1.06, tau0=3.0, beta_ebl=1.5)
        f_rbs, _ = ebl_pp_los_average(lambda z: float(np.interp(z, z_out_grid, fc)), 1.51, tau0=3.0, beta_ebl=1.5)
        if eagn == 0.0:
            assert f_ton < 0.875 and f_rbs < 0.875, "Pure SN+CR even at Delta_v=0.10 & eps_w=1.00 stays < 0.875"
        print(f"  {lbl:36s}: z=0={fc[0]:.3f} | Ton116={f_ton:.3f} | RBS1432={f_rbs:.3f}")

    # AGN efficiency sweep at z in [1,2] across all 5 Vovk blazars (fiducial Delta_v(0)=0.20)
    vovk_12_list = [
        ("Ton 116",        1.06),
        ("GB6 J1424+3615", 1.09),
        ("TXS 0628-240",   1.24),
        ("RBS 1432",       1.51),
        ("Ton 396",        1.52),
    ]
    print("\nConditional AGN efficiency sweep across Vovk z in [1,2] blazars (Delta_v(0)=0.20, eps_w=0.10, Shankar BH, fs=0.35, tau0=3.0, beta=1.5):")
    for clbl, mcut in [("Massive-host AGN (M_r-5logh<-20)", -20.0),
                       ("All-dwarf Holder AGN (all M_r<-13)", None)]:
        print(f"  {clbl}:")
        for eagn in [0.005, 0.01, 0.02, 0.05, 0.10, 0.20]:
            fc = np.array([compute_outflow_filling(void, z, eps_w=0.10, eps_AGN=eagn, rho_BH0=4.6e5, M_agn_cut_5lh=mcut, fs=0.35)[3] for z in z_out_grid])
            vals = [ebl_pp_los_average(lambda z: float(np.interp(z, z_out_grid, fc)), zs, tau0=3.0, beta_ebl=1.5)[0] for _, zs in vovk_12_list]
            if mcut is None and abs(eagn - 0.05) < 1e-6:
                assert all(v > 0.91 and v < 0.96 for v in vals), f"All-dwarf eps=0.05 check: {vals}"
            if mcut == -20.0 and abs(eagn - 0.05) < 1e-6:
                assert all(v < 0.875 for v in vals), f"Massive-host eps=0.05 check: {vals}"
            print(f"    eps_AGN={eagn:5.3f}: z=0={fc[0]:.3f} | Ton116={vals[0]:.3f} GB6={vals[1]:.3f} "
                  f"TXS={vals[2]:.3f} RBS1432={vals[3]:.3f} Ton396={vals[4]:.3f}")

    # Pure SN+CR at z in [1,2] up to absolute energy-conservation limit eps_w = 1.00
    print("\nPure SN+CR (eps_AGN=0) across Vovk z in [1,2] up to energy limit eps_w=1.00 (Delta_v(0)=0.20, fs=0.35, tau0=3.0, beta=1.5):")
    for ew in [0.10, 0.30, 0.50, 1.00]:
        fc = np.array([compute_outflow_filling(void, z, eps_w=ew, eps_AGN=0.0, fs=0.35)[3] for z in z_out_grid])
        f_ton, _ = ebl_pp_los_average(lambda z: float(np.interp(z, z_out_grid, fc)), 1.06, tau0=3.0, beta_ebl=1.5)
        f_rbs, _ = ebl_pp_los_average(lambda z: float(np.interp(z, z_out_grid, fc)), 1.51, tau0=3.0, beta_ebl=1.5)
        assert f_ton < 0.875 and f_rbs < 0.875, "Pure SN+CR even at eps_w=1.00 must stay < 0.875"
        print(f"  eps_w={ew:.2f}: z=0={fc[0]:.3f} | Ton116={f_ton:.3f} | RBS1432={f_rbs:.3f}")

    # Critical eps_AGN thresholds across host-mass, BH-density, wall-confinement, and cocoon-collimation cases
    print("\nCritical eps_AGN thresholds to cross f=0.65 (z=0) and f_LOS=0.875 (Ton 116 / RBS 1432, Delta_v(0)=0.20, eps_w=0.10, fs=0.35):")
    lam3_sc = (3.0 / (3.0**(4.0 / 3.0) + 2.0 * 3.0**(-2.0 / 3.0)))**0.2
    lam5_sc = (3.0 / (5.0**(4.0 / 3.0) + 2.0 * 5.0**(-2.0 / 3.0)))**0.2
    agn_crit_configs = [
        ("MD14 BH, Massive M<-20 (iso, ow=1)",       rho_bh_md14, -20.0,  1.0, 1.0),
        ("Shankar BH, Massive M<-20 (iso, ow=1)",    4.6e5,       -20.0,  1.0, 1.0),
        ("Shankar BH, Massive M<-20 (fil, ow=10)",   4.6e5,       -20.0, 10.0, 1.0),
        ("Shankar BH, Massive M<-20 (cocoon lam=3)", 4.6e5,       -20.0,  1.0, lam3_sc),
        ("Shankar BH, Massive M<-20 (cocoon lam=5)", 4.6e5,       -20.0,  1.0, lam5_sc),
        ("MD14 BH, All-dwarf Holder (iso, ow=1)",    rho_bh_md14,  None,  1.0, 1.0),
        ("Shankar BH, All-dwarf Holder (iso, ow=1)", 4.6e5,        None,  1.0, 1.0),
        ("Shankar BH, All-dwarf Holder (fil ow=10)", 4.6e5,        None, 10.0, 1.0),
        ("Shankar BH, All-dwarf Holder (lam=5)",     4.6e5,        None,  1.0, lam5_sc),
    ]
    for lbl, rbh, mcut, ow, rsc in agn_crit_configs:
        e_z0, e_ton, e_rbs15, e_rbs30 = compute_agn_critical_eps_all(
            void, rbh, mcut, omega_w=ow, agn_radius_scale=rsc, eps_w=0.10, fs=0.35, tau0=3.0
        )
        print(f"  {lbl:42s}: z=0(0.65)={e_z0:.4f} | Ton116={e_ton:.4f} | RBS1432(b1.5/b3.0)={e_rbs15:.4f}/{e_rbs30:.4f}")

    # Fixed void-radius sensitivity sweep
    print("\nFixed void-radius sensitivity sweep (Delta_v(0)=0.20):")
    for R_fix in [15.0, 22.5, 35.0]:
        _, _, _, f0 = compute_outflow_filling(void, 0.0, eps_w=0.10, eps_AGN=0.0, fs=0.35, R_mode=R_fix)
        _, _, _, f15 = compute_outflow_filling(void, 1.5, eps_w=0.10, eps_AGN=0.01, rho_BH0=4.6e5, M_agn_cut_5lh=-20.0, fs=0.35, R_mode=R_fix)
        print(f"  Fixed R={R_fix:4.1f} Mpc: z=0 SN+CR f_tot={f0:.3f} | z=1.5 SN+CR+AGN f_tot={f15:.3f}")

    # =========================================================================
    # SECTION 4: PURE MARKOVIAN DIFFUSION BOUNDARIES & VOVK (2025) LOS
    # =========================================================================
    print("\n" + "=" * 78)
    print("SECTION 4: PURE MARKOVIAN DIFFUSION BOUNDARIES & HIGH-Z VOVK (2025) LOS")
    print("=" * 78)

    # 4a. Reproduction of Lark, Durrer & Schober (2026, arXiv:2611.35097) Table 3 at z=0
    ds_lark0 = ds_const_eta(4.3, 2.0, 0.0)
    qH_lark = (ds_lark0 / 4.3) / (T0_GYR / MPC_PER_KMS_GYR)
    rs_lark = math.sqrt(2.0 * ds_lark0)
    ft_lark, rth_lark, fsh_lark, fin_lark = diffusion_f_tot(
        ds_lark0, Bmin_cG=3.0e-17, nG=5.0e-3, fs=0.35, xi_src=1.0, R_mode="sdss"
    )
    Lam_lark = (rth_lark / rs_lark)**2 / 2.0
    assert abs(qH_lark - 2.28) < 0.02 and abs(rs_lark - 0.52) < 0.02
    assert abs(Lam_lark - 10.5) < 0.1 and abs(rth_lark - 2.4) < 0.05 and abs(ft_lark - 0.65) < 0.015
    print(f"Lark+ 2026 z=0 reproduction (Tab. 3: eta=4.3, z_i=2.0, Bmin=3e-17, nG=5e-3, fs=0.35):")
    print(f"  q_H={qH_lark:.2f} (2.28), r_*={rs_lark:.2f} (0.52), Lambda={Lam_lark:.1f} (10.5), "
          f"r_mag={rth_lark:.2f} (2.4), f_shell={fsh_lark:.2f} (0.28), f_in={fin_lark:.2f} (0.25), f_tot={ft_lark:.3f} (0.65)")

    # 4b. Reproduction of Yamashita+ (2026, arXiv:2607.09484) z=0 screening length & z=0 f_tot
    ds_y10 = ds_yamashita_tng50(10.0, 0.0, h_val=h)
    ds_y2 = ds_yamashita_tng50(2.0, 0.0, h_val=h)
    lam_s_y10 = 2.0 * np.pi * math.sqrt(ds_y10)
    lam_s_y2 = 2.0 * np.pi * math.sqrt(ds_y2)
    lam_s_y10_67 = 2.0 * np.pi * math.sqrt(ds_yamashita_tng50(10.0, 0.0, h_val=0.67))
    lam_s_y2_67 = 2.0 * np.pi * math.sqrt(ds_yamashita_tng50(2.0, 0.0, h_val=0.67))
    ft_y2_z0, rth_y2_z0, _, fin_y2_z0 = diffusion_f_tot(ds_y2, 3.0e-17, nG=5.0e-3, fs=0.35)
    ft_y10_z0, rth_y10_z0, _, _ = diffusion_f_tot(ds_y10, 3.0e-17, nG=5.0e-3, fs=0.35)
    assert abs(lam_s_y10 - 7.0) < 0.2 and abs(lam_s_y2 - 6.4) < 0.2
    assert abs(ft_y2_z0 - 0.992) < 0.002 and abs(ft_y10_z0 - 0.997) < 0.002
    print(f"Yamashita+ 2026 z=0 reproduction: 2*pi/k_s(z_i=10/2) = {lam_s_y10:.2f}/{lam_s_y2:.2f} Mpc "
          f"(h=0.677; {lam_s_y10_67:.2f}/{lam_s_y2_67:.2f} Mpc at h=0.67; paper: ~7 / ~6.4 Mpc)")
    print(f"Yamashita+ 2026 z=0 filling (Bmin=3e-17): z_i=2.0 -> f_tot={ft_y2_z0:.3f} (r_mag={rth_y2_z0:.2f}, f_in={fin_y2_z0:.3f}) | "
          f"z_i=10.0 -> f_tot={ft_y10_z0:.3f} (r_mag={rth_y10_z0:.2f})")

    # 4c. EBL pair-production-weighted LOS averaging along all 9 Vovk (2025) Table 2 blazars
    vovk_blazars = [
        ("KUV 00311-1938", 0.61, 0.435, 0.65, 1.5e-18),
        ("GB6 J1037+5711", 0.83, 0.435, 0.65, 1.5e-18),
        ("Ton 116",        1.06, 0.875, 0.87, 5.0e-18),
        ("GB6 J1424+3615", 1.09, 0.875, 0.87, 5.0e-18),
        ("TXS 0628-240",   1.24, 0.875, 0.87, 5.0e-18),
        ("RBS 1432",       1.51, 0.875, 0.96, 5.0e-18),
        ("Ton 396",        1.52, 0.875, 0.87, 5.0e-18),
        ("GB6 J0045+2127", 2.07, 0.560, 0.78, 3.5e-18),
        ("RX J1117.9+5356",2.95, 0.560, 0.78, 3.5e-18),
    ]

    z_curve = np.linspace(0.0, 3.0, 25)
    f_sn_curve = np.array([compute_outflow_filling(void, z, eps_w=0.10, eps_AGN=0.0, fs=0.35)[3] for z in z_curve])
    f_agn01_curve = np.array([compute_outflow_filling(void, z, eps_w=0.10, eps_AGN=0.01, rho_BH0=4.6e5, M_agn_cut_5lh=-20.0, fs=0.35)[3] for z in z_curve])
    f_agn05_curve = np.array([compute_outflow_filling(void, z, eps_w=0.10, eps_AGN=0.05, rho_BH0=4.6e5, M_agn_cut_5lh=-20.0, fs=0.35)[3] for z in z_curve])
    f_hold01_curve = np.array([compute_outflow_filling(void, z, eps_w=0.10, eps_AGN=0.01, rho_BH0=4.6e5, M_agn_cut_5lh=None, fs=0.35)[3] for z in z_curve])
    f_hold05_curve = np.array([compute_outflow_filling(void, z, eps_w=0.10, eps_AGN=0.05, rho_BH0=4.6e5, M_agn_cut_5lh=None, fs=0.35)[3] for z in z_curve])

    print("\nTable 4: Pair-production-weighted LOS filling fraction along all 9 Vovk (2025) blazars (tau0=3.0, beta_EBL=1.5, nG=5e-3, fs=0.35):")
    print(f"{'Blazar':16s} {'z':>4} {'<z_pp>':>6} {'Vovk(fig/txt)':>13} "
          f"{'SN':>5} {'A.01':>5} {'A.05':>5} {'H.01':>5} {'H.05':>5} | "
          f"{'L2.0':>5} {'L2.6':>5} {'L5.6':>5} {'L10':>5} | {'Y2.0':>5} {'Y2.6':>5} {'Y5.6':>5} {'Y10':>5}")
    los_summary = {}
    for name, z_s, f_fig, f_txt, bmin in vovk_blazars:
        f_sn, z_pp = ebl_pp_los_average(lambda z: float(np.interp(z, z_curve, f_sn_curve)), z_s)
        f_a01, _ = ebl_pp_los_average(lambda z: float(np.interp(z, z_curve, f_agn01_curve)), z_s)
        f_a05, _ = ebl_pp_los_average(lambda z: float(np.interp(z, z_curve, f_agn05_curve)), z_s)
        f_h01, _ = ebl_pp_los_average(lambda z: float(np.interp(z, z_curve, f_hold01_curve)), z_s)
        f_h05, _ = ebl_pp_los_average(lambda z: float(np.interp(z, z_curve, f_hold05_curve)), z_s)
        l_vals = [ebl_pp_los_average(lambda z, zi=zi: diffusion_f_tot(ds_const_eta(4.3, zi, z), bmin, nG=5.0e-3, fs=0.35)[0], z_s)[0]
                  for zi in [2.0, 2.6, 5.6, 10.0]]
        y_vals = [ebl_pp_los_average(lambda z, zi=zi: diffusion_f_tot(ds_yamashita_tng50(zi, z), bmin, nG=5.0e-3, fs=0.35)[0], z_s)[0]
                  for zi in [2.0, 2.6, 5.6, 10.0]]
        los_summary[name] = (z_pp, f_sn, f_a01, f_a05, f_h01, f_h05, l_vals, y_vals)
        print(f"{name:16s} {z_s:4.2f} {z_pp:6.2f} {f_fig:5.3f}/{f_txt:5.2f}   "
              f"{f_sn:5.3f} {f_a01:5.3f} {f_a05:5.3f} {f_h01:5.3f} {f_h05:5.3f} | "
              f"{l_vals[0]:5.3f} {l_vals[1]:5.3f} {l_vals[2]:5.3f} {l_vals[3]:5.3f} | "
              f"{y_vals[0]:5.3f} {y_vals[1]:5.3f} {y_vals[2]:5.3f} {y_vals[3]:5.3f}")

    # Verify BOTH excluded low-z_i cases AND OPEN high-z_i cases
    for bname, _ in vovk_12_list:
        _, fsn, fa01, fa05, fh01, fh05, lv, yv = los_summary[bname]
        assert fsn < 0.51 and fa01 < 0.70 and fa05 < 0.85 and fh01 < 0.81
        assert fh05 > 0.91  # OPEN at eps_AGN=0.05 in all-dwarf case
        assert lv[0] < 0.61 and lv[1] < 0.67 and lv[2] < 0.85
        assert lv[3] > 0.875  # OPEN for Lark at z_i=10
        assert yv[0] < 0.875  # Below 0.875 for Yama at z_i=2.0
        assert yv[2] > 0.875 and yv[3] > 0.875  # OPEN for Yama at z_i=5.6 and z_i=10

    # 4d. Complete required diffusivity table eta_req (ALL 24 rows, zero omissions)
    print("\nTable 5a: Complete required constant diffusivity eta_req [Mpc km/s] to clear Vovk z in [1,2] (f>0.875):")
    for zi in [2.0, 2.6, 3.0, 4.0, 5.6, 10.0]:
        for nG_val in [2.5e-3, 5.0e-3, 7.8e-3, 1.0e-2]:
            e15 = brentq(lambda e: ebl_pp_los_average(lambda z: diffusion_f_tot(ds_const_eta(e, zi, z), 5.0e-18, nG=nG_val, fs=0.35)[0], 1.51, tau0=3.0, beta_ebl=1.5)[0] - 0.875, 0.1, 500.0, xtol=1e-4)
            e30 = brentq(lambda e: ebl_pp_los_average(lambda z: diffusion_f_tot(ds_const_eta(e, zi, z), 5.0e-18, nG=nG_val, fs=0.35)[0], 1.51, tau0=3.0, beta_ebl=3.0)[0] - 0.875, 0.1, 500.0, xtol=1e-4)
            eton = brentq(lambda e: ebl_pp_los_average(lambda z: diffusion_f_tot(ds_const_eta(e, zi, z), 5.0e-18, nG=nG_val, fs=0.35)[0], 1.06, tau0=3.0, beta_ebl=1.5)[0] - 0.875, 0.1, 500.0, xtol=1e-4)
            status = "OPEN (<=4.3)" if e15 <= 4.3 else "BELOW 0.875 at eta=4.3"
            if zi == 5.6 and abs(nG_val - 7.8e-3) < 1e-6:
                assert abs(e15 - 4.07) < 0.02
            if zi == 5.6 and abs(nG_val - 1.0e-2) < 1e-6:
                assert abs(e15 - 3.44) < 0.02
            if zi == 10.0 and abs(nG_val - 5.0e-3) < 1e-6:
                assert abs(e15 - 3.26) < 0.02
            print(f"  z_i={zi:4.1f}, nG={nG_val:.1e}: RBS1432 eta_req={e15:6.2f} ({e15/4.3:4.2f}x) "
                  f"[beta=3: {e30:6.2f} ({e30/4.3:4.2f}x)] | Ton116={eton:6.2f} | {status}")

    # 4e. Critical onset redshift z_i,crit across all 4 diffusivity benchmarks
    print("\nTable 5b: Critical onset redshift z_i,crit where f_LOS crosses 0.875 (tau0=3.0, beta=1.5, n=3):")
    for mname, fn in [("Ghosh+ web (eta=3.3)",      lambda zi, z: ds_const_eta(3.3, zi, z)),
                      ("Lark+ fid (eta=4.3)",       lambda zi, z: ds_const_eta(4.3, zi, z)),
                      ("Ghosh+ outflow (eta=10.0)", lambda zi, z: ds_const_eta(10.0, zi, z)),
                      ("Yamashita+ TNG50",          lambda zi, z: ds_yamashita_tng50(zi, z))]:
        for nG_val in [2.5e-3, 5.0e-3, 7.8e-3, 1.0e-2]:
            outs = []
            for bname, zs in [("Ton 116", 1.06), ("RBS 1432", 1.51)]:
                def res_z(zi):
                    return ebl_pp_los_average(lambda z: diffusion_f_tot(fn(zi, z), 5.0e-18, nG=nG_val, fs=0.35)[0], zs, tau0=3.0, beta_ebl=1.5)[0] - 0.875
                if res_z(1.01) >= 0.0:
                    zc = 1.01
                elif res_z(30.0) <= 0.0:
                    zc = float("inf")
                else:
                    zc = brentq(res_z, 1.01, 30.0, xtol=1e-4)
                outs.append(f"{bname}={zc:5.2f}" if math.isfinite(zc) else f"{bname}=inf")
            print(f"  {mname:26s} nG={nG_val:.1e}: " + " | ".join(outs))

    # Asymptotic z_i -> inf ceiling of Yamashita TNG50
    f_yinf_25, _ = ebl_pp_los_average(lambda z: diffusion_f_tot(ds_yamashita_tng50(1000.0, z), 5.0e-18, nG=2.5e-3, fs=0.35)[0], 1.51, tau0=3.0, beta_ebl=1.5)
    f_yinf_50, _ = ebl_pp_los_average(lambda z: diffusion_f_tot(ds_yamashita_tng50(1000.0, z), 5.0e-18, nG=5.0e-3, fs=0.35)[0], 1.51, tau0=3.0, beta_ebl=1.5)
    assert f_yinf_25 < 0.875 and f_yinf_50 > 0.875
    print(f"  Yamashita TNG50 asymptotic ceiling (z_i->inf) on RBS 1432: nG=2.5e-3 -> {f_yinf_25:.3f} (<0.875) | nG=5.0e-3 -> {f_yinf_50:.3f} (>0.875)")

    # 4f. Multipole geometry sweep
    print("\nMultipole geometry sweep on RBS 1432 (z=1.51, tau0=3.0, beta=1.5 / 3.0, nG=5e-3):")
    for n_m, mlbl in [(2, "tor. quad (n=2)"), (3, "dipole (n=3)"), (4, "pol. quad (n=4)")]:
        for zi in [2.0, 2.6, 5.6, 10.0]:
            fl15, _ = ebl_pp_los_average(lambda z: diffusion_f_tot(ds_const_eta(4.3, zi, z), 5.0e-18, n_mult=n_m)[0], 1.51, tau0=3.0, beta_ebl=1.5)
            fl30, _ = ebl_pp_los_average(lambda z: diffusion_f_tot(ds_const_eta(4.3, zi, z), 5.0e-18, n_mult=n_m)[0], 1.51, tau0=3.0, beta_ebl=3.0)
            fy15, _ = ebl_pp_los_average(lambda z: diffusion_f_tot(ds_yamashita_tng50(zi, z), 5.0e-18, n_mult=n_m)[0], 1.51, tau0=3.0, beta_ebl=1.5)
            fy30, _ = ebl_pp_los_average(lambda z: diffusion_f_tot(ds_yamashita_tng50(zi, z), 5.0e-18, n_mult=n_m)[0], 1.51, tau0=3.0, beta_ebl=3.0)
            if n_m == 4:
                assert fl15 < 0.875 and fy15 < 0.875
            print(f"  {mlbl:16s} z_i={zi:4.1f}: Lark={fl15:.3f}/{fl30:.3f} | Yama={fy15:.3f}/{fy30:.3f}")

    # 4g. tau0, beta_EBL, and full Vovk fig-vff.pdf B-contour scan
    print("\nEBL & tau0 robustness on RBS 1432 (z=1.51) & GB6 J0045+2127 (z=2.07) in low-z_i regime:")
    for beta_t, blbl in [(1.5, "beta=1.5 (cons.)"), (3.0, "beta=3.0 (F08/SL21)")]:
        for tau_t in [1.5, 3.0, 5.0]:
            f151, z151 = ebl_pp_los_average(lambda z: diffusion_f_tot(ds_const_eta(4.3, 2.0, z), 5.0e-18)[0], 1.51, tau0=tau_t, beta_ebl=beta_t)
            f151_y, _ = ebl_pp_los_average(lambda z: diffusion_f_tot(ds_yamashita_tng50(2.0, z), 5.0e-18)[0], 1.51, tau0=tau_t, beta_ebl=beta_t)
            f151_max, _ = ebl_pp_los_average(lambda z: diffusion_f_tot(ds_const_eta(4.3, 2.6, z), 5.0e-18, nG=7.8e-3, fs=fs_nexus_cautun14(z), xi_src=3.6)[0], 1.51, tau0=tau_t, beta_ebl=beta_t)
            f207_max, z207 = ebl_pp_los_average(lambda z: diffusion_f_tot(ds_const_eta(4.3, 2.6, z), 3.5e-18, nG=7.8e-3, fs=fs_nexus_cautun14(z), xi_src=3.6)[0], 2.07, tau0=tau_t, beta_ebl=beta_t)
            assert f151_max < 0.80 and f151_y < 0.85
            print(f"  {blbl:19s} tau0={tau_t:3.1f}: z=1.51 (<z_pp>={z151:.2f}) Lark2.0={f151:.3f}, "
                  f"Yama2.0={f151_y:.3f}, max-boost={f151_max:.3f} | z=2.07 (<z_pp>={z207:.2f}) max-boost={f207_max:.3f}")

    print("\nFull Vovk fig-vff.pdf z in [1,2] B-contour scan (RBS 1432, tau0=3.0, beta=1.5):")
    vovk_12_contour = [
        (1.2e-18, 0.989), (1.6e-18, 0.933), (2.5e-18, 0.900),
        (5.0e-18, 0.875), (1.0e-17, 0.891), (2.0e-17, 0.911), (5.0e-17, 0.967),
    ]
    gaps_l20 = []
    for B_c, f_req_c in vovk_12_contour:
        fl20, _ = ebl_pp_los_average(lambda z: diffusion_f_tot(ds_const_eta(4.3, 2.0, z), B_c)[0], 1.51, tau0=3.0, beta_ebl=1.5)
        fl26, _ = ebl_pp_los_average(lambda z: diffusion_f_tot(ds_const_eta(4.3, 2.6, z), B_c)[0], 1.51, tau0=3.0, beta_ebl=1.5)
        fy20, _ = ebl_pp_los_average(lambda z: diffusion_f_tot(ds_yamashita_tng50(2.0, z), B_c)[0], 1.51, tau0=3.0, beta_ebl=1.5)
        fy56, _ = ebl_pp_los_average(lambda z: diffusion_f_tot(ds_yamashita_tng50(5.6, z), B_c)[0], 1.51, tau0=3.0, beta_ebl=1.5)
        fl10, _ = ebl_pp_los_average(lambda z: diffusion_f_tot(ds_const_eta(4.3, 10.0, z), B_c)[0], 1.51, tau0=3.0, beta_ebl=1.5)
        gap = f_req_c - fl20
        gaps_l20.append((gap, B_c))
        assert fl20 < f_req_c and fl26 < f_req_c and fy20 < f_req_c
        print(f"  B={B_c:.1e} cG: Vovk>={f_req_c:.3f} | Lark2.0={fl20:.3f} | Lark2.6={fl26:.3f} | "
              f"Yama2.0={fy20:.3f} | Yama5.6={fy56:.3f} | Lark10={fl10:.3f}")
    assert min(gaps_l20)[1] == 5.0e-18

    # 4h. Model-dependent continuous stellar-mass-assembly sensitivity check
    print("\nModel-dependent physical sensitivity check: cosmic stellar-mass assembly & continuous dipole turn-on:")
    for z in [2.0, 2.6, 5.6, 10.0]:
        t_gyr = cosmic_time_a(1.0 / (1.0 + z)) / GYR_S
        fz = cum_sfrd_md14(z, z_max=30.0) / sfrd0
        print(f"  z={z:4.1f}: t_cosmic={t_gyr:.3f} Gyr | MD14 assembled stellar fraction rho_*(z)/rho_*(0) = {fz*100:.3f}%")

    # Verify Green's kernel derivative identity against exact Lark+ Eq. (22)
    r_chk, ds_chk = 2.0, 0.15
    I_rad, _ = quad(lambda s: ((r_chk / math.sqrt(s))**3 / (2.0 * math.sqrt(math.pi) * s)) * math.exp(-0.25 * r_chk**2 / s), 1e-9, ds_chk, epsrel=1e-11)
    I_tan, _ = quad(lambda s: (((r_chk / math.sqrt(s))**5 / 8.0 - (r_chk / math.sqrt(s))**3 / 2.0) / (math.sqrt(math.pi) * s)) * math.exp(-0.25 * r_chk**2 / s), 1e-9, ds_chk, epsrel=1e-11)
    u_chk = r_chk / math.sqrt(ds_chk)
    err_rad = abs(I_rad - (3.0 * F_lark(u_chk, 6.0) - F_lark(u_chk, 2.0)))
    err_tan = abs(I_tan - F_lark(u_chk, 2.0))
    assert err_rad < 1e-12 and err_tan < 1e-12
    print(f"  Green-kernel identity check vs Lark+ Eq. (22): err_rad={err_rad:.2e}, err_tan={err_tan:.2e}")

    z_sfr_tab = np.linspace(0.0, 15.0, 301)
    w_sfr_tab = np.array([cum_sfrd_md14(z, z_max=30.0) / sfrd0 for z in z_sfr_tab])
    w_M = lambda z: float(np.interp(z, z_sfr_tab, w_sfr_tab))

    zg_w = np.linspace(0.0, 1.52, 17)
    for lbl, eta_fn in [("Lark eta=4.3", lambda z: 4.3), ("Yamashita TNG50", lambda z: 110.0 * (1.0 + z)**(-2.3))]:
        for zi in [5.6, 10.0]:
            r_arr = np.array([rmag_weighted_dipole(eta_fn, zi, z, 5.0e-18, w_M) for z in zg_w])
            fg_const = np.array([ftot_from_rmag(r, nG=5.0e-3, fs=0.35)[0] for r in r_arr])
            fg_evol = np.array([ftot_from_rmag(r, nG=5.0e-3 * w_M(z), fs=0.35)[0] for r, z in zip(r_arr, zg_w)])
            fc_ton, _ = ebl_pp_los_average(lambda z: float(np.interp(z, zg_w, fg_const)), 1.06, tau0=3.0, beta_ebl=1.5)
            fc_rbs, _ = ebl_pp_los_average(lambda z: float(np.interp(z, zg_w, fg_const)), 1.51, tau0=3.0, beta_ebl=1.5)
            fe_ton, _ = ebl_pp_los_average(lambda z: float(np.interp(z, zg_w, fg_evol)), 1.06, tau0=3.0, beta_ebl=1.5)
            fe_rbs, _ = ebl_pp_los_average(lambda z: float(np.interp(z, zg_w, fg_evol)), 1.51, tau0=3.0, beta_ebl=1.5)
            assert fc_rbs < 0.875 and fe_rbs < 0.875
            print(f"  {lbl:16s} z_i={zi:4.1f} w_M(z') dipole: [const nG] Ton116={fc_ton:.3f} RBS1432={fc_rbs:.3f} "
                  f"| [nG*w_M(z)] Ton116={fe_ton:.3f} RBS1432={fe_rbs:.3f}")

    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
