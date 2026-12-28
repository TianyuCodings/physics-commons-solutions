#!/usr/bin/env python3
"""
Verification suite for PC-001010: Primordial versus astrophysical magnetization
of cosmic voids.

Reproduces and asserts every theorem, corollary, buoyancy-generalized HJB bound,
sensitivity sweep, numerical convergence check, and table entry in SOLUTION.md
using only Python 3 stdlib, numpy, and scipy (zero network access).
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
    """Exact open-FRW spherical void matched in cosmic age to Delta_v(0)."""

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
            self.om_kv = brentq(f_age, 0.0, 10.0, xtol=1e-13, rtol=1e-13)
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
        # Exact smooth substitution s = a'^(-1/2): da'/(a'^3 Hv) = 2 ds / (H0 sqrt(Om + Okv/s^2 + Ol/s^6))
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
        Exact 3-state Pontryagin/HJB adjoint solution WITH evacuated-baryon
        self-gravity buoyancy (+0.25 Omega_b H0^2 m_s y / a_v) in the zero-halo
        limit (M_halo = 0). Returns (a_star_b, lU_max [s^2], x_ratio, asym_ratio).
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
        # Verify lJ - Hv*lU <= 0 strictly for all a_v <= a_star_b
        assert np.all(diff[i0:] <= 1e-12 * np.abs(sol.y[1, i0:]))
        res = (a_star_b, lU_max, x_ratio, asym_ratio)
        self._buoy_cache[key] = res
        return res

    def x_max_twozone(self, E_erg, z_obs, omega_w=1.0, x_w_cMpc=1.5):
        """Exact Generalized Theorem 1 ceiling (cMpc) for two-zone profile w(y)."""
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


def verify_hjb_and_odes(void):
    """Verify analytical HJB conditions, EdS limit, buoyancy HJB, and RK45 ODE sharpness."""
    print("=" * 78)
    print("SECTION 1: EVOLVING SPHERICAL VOID & GENERALIZED THEOREM 1 VERIFICATION")
    print("=" * 78)
    print(f"Cosmology: H0={H0_KMS} km/s/Mpc, Om={OM_M}, Ol={OM_L}, Ob={OM_B}, "
          f"f_b={F_B:.5f}, t0={T0_GYR:.4f} Gyr")
    print(f"Mean baryon density: rho_b,0 = {RHO_B0:.3e} g/cm^3 ({RHO_B0_MSUN_MPC3:.3e} Msun/Mpc^3)")
    print(f"Fiducial void: Delta_v(0)={void.delta_v0:.2f}, a_v(0)={void.a_v0:.5f}, "
          f"Omega_k,v={void.om_kv:.5f}, a_acc={void.a_acc:.5f}")

    # 1a. Verify exact EdS limit (Om=1, Okv=0, Ol=0): a_* = a_o/4, M_v = 0.5 a_o^(1/2) / H0
    av_o_eds = 1.0
    Psi_eds = lambda a: quad(lambda ap: 1.0 / (ap**3 * H0_S * ap**(-1.5)), a, av_o_eds, epsrel=1e-13)[0]
    a_star_eds = brentq(lambda a: a**2 * H0_S * a**(-1.5) * Psi_eds(a) - 1.0, 1e-6, 0.999)
    Mv_eds = a_star_eds * Psi_eds(a_star_eds)
    assert abs(a_star_eds - 0.25) < 1e-11
    assert abs(Mv_eds / (0.5 / H0_S) - 1.0) < 1e-11
    print(f"EdS exact check: a_*/a_o = {a_star_eds:.12f} (exact 0.25), "
          f"M_v/(0.5 H0^-1) = {Mv_eds*2*H0_S:.12f} (exact 1.0)")

    # 1b. Verify HJB analytical inequalities across z_obs in [0, 0.75, 1.5, 2.5]
    print("\nVoid evolution & Theorem 1 scale factors (E_ref = 2e57 erg):")
    print(f"{'z_obs':>6} {'Delta_v':>8} {'Hv/H':>7} {'a_v(z)':>8} {'a_*':>8} {'z_*':>7} "
          f"{'M_v [1e17s]':>12} {'x_max [cMpc]':>13}")
    E_ref = 2.0e57
    for z in [0.0, 0.75, 1.5, 2.5]:
        av_o, a_star, M_v, K_x = void.thm1_params(z)
        assert a_star < void.a_acc, f"a_*={a_star} must be < a_acc={void.a_acc}"
        grid_lo = np.linspace(1e-3 * a_star, a_star * (1.0 - 1e-6), 40)
        for av in grid_lo:
            g_val = av**2 * void.Hv(av) * void.Psi(av, av_o)
            alp = void.alpha(av)
            assert g_val > 1.0, f"g({av})={g_val} <= 1 on (0, a_*)"
            assert alp > 1.0, f"alpha({av})={alp} <= 1 on (0, a_*)"
            assert alp * g_val > 1.0, "Phi'(a_v) <= 0 on (0, a_*)"
        grid_hi = np.linspace(a_star * (1.0 + 1e-6), av_o * (1.0 - 1e-6), 40)
        for av in grid_hi:
            g_val = av**2 * void.Hv(av) * void.Psi(av, av_o)
            assert g_val < 1.0, f"g({av})={g_val} >= 1 on (a_*, a_vo)"
        t_star = void.tv(a_star)
        a_cos_star = brentq(lambda a: cosmic_time_a(a) - t_star, 1e-5, 1.0)
        z_star = 1.0 / a_cos_star - 1.0
        x_ref = K_x * (E_ref**0.2)
        print(f"{z:6.2f} {void.delta_v(z):8.4f} {void.Hv_over_H(z):7.4f} {av_o:8.4f} "
              f"{a_star:8.5f} {z_star:7.2f} {M_v/1e17:12.5f} {x_ref:13.4f}")

    # 1c. Exact RK45 ODE verification of sharpness (gamma=5/3 impulsive at a_*) and strict bounds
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

    print("\nRK45 ODE verification of Generalized Theorem 1 sharpness & strict inequalities:")
    for z in [0.0, 1.5, 2.5]:
        x_th = void.x_max_twozone(E_ref, z, omega_w=1.0)
        x_ode = run_blast_ode(E_ref, z, gamma_ad=5.0/3.0, eta_sh=1.0, omega_w=1.0)
        x_ode_lo = run_blast_ode(E_ref, z, gamma_ad=5.0/3.0, eta_sh=1.0, omega_w=1.0, rtol=1e-7)
        rel_err = abs(x_ode - x_th) / x_th
        tol_err = abs(x_ode - x_ode_lo) / x_ode
        assert rel_err < 1e-6, f"Sharpness failed at z={z}: rel_err={rel_err}"
        assert tol_err < 1e-6, f"ODE convergence failed at z={z}: tol_err={tol_err}"
        x_cr = run_blast_ode(E_ref, z, gamma_ad=4.0/3.0, eta_sh=1.0, omega_w=1.0)
        assert x_cr < x_th, "CR bubble must satisfy strict inequality"
        print(f"  Homogeneous z={z:3.1f}: Thm1={x_th:.6f}, RK45(5/3)={x_ode:.6f} "
              f"(rel_err={rel_err:.2e}, tol_conv={tol_err:.2e}), RK45(4/3 CR)={x_cr:.6f} ({x_cr/x_th:.4f}x)")

    # 1d. Exact 3-state Pontryagin/HJB evacuated-baryon self-gravity buoyancy verification (M_halo = 0)
    asym_exact = F_B / (6.0 - 5.0 * F_B)
    print(f"\nEvacuated-baryon self-gravity buoyancy (M_halo=0; exact a_v->0 limit f_b/(6-5f_b)={asym_exact:.5f}):")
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
            assert rel_b < 1e-7, f"Buoyancy HJB sharpness failed at z={z}: rel={rel_b}"
            print(f"  z={z:4.2f}: a*_b={a_star_b:.5f}, HJB_b={x_hjb_b:.6f}, RK45_b={x_ode_b:.6f} "
                  f"(rel_err={rel_b:.2e}), boost={x_ratio:.5f}x (+{(x_ratio-1)*100:.2f}%), asym={asym_num:.5f}")
        else:
            print(f"  z={z:4.2f}: a*_b={a_star_b:.5f}, HJB_b={x_hjb_b:.6f}, "
                  f"boost={x_ratio:.5f}x (+{(x_ratio-1)*100:.2f}%), asym={asym_num:.5f}")

    # 1e. Two-zone dense-wall breakout sharpness at z=0 for E = 1e59, 1e60 erg
    print("\nTwo-zone dense-wall breakout quintic (Corollary 2) vs RK45:")
    for E_test in [1.0e59, 1.0e60]:
        for ow in [3.0, 10.0]:
            x_th = void.x_max_twozone(E_test, 0.0, omega_w=ow, x_w_cMpc=1.5)
            x_ode = run_blast_ode(E_test, 0.0, gamma_ad=5.0/3.0, eta_sh=1.0, omega_w=ow, x_w_cMpc=1.5)
            rel_err = abs(x_ode - x_th) / x_th
            assert rel_err < 5e-4, f"Two-zone sharpness failed: E={E_test}, ow={ow}, rel={rel_err}"
            print(f"  Two-zone z=0, E={E_test:.0e}, ow={ow:4.1f}: Quintic={x_th:.5f}, "
                  f"RK45={x_ode:.5f} (rel_err={rel_err:.2e})")

    # 1f. Continuous MD14 Castor-McCray-Weaver CR wind ODE (gamma=4/3, radiative outer shock eta_sh=0)
    def run_continuous_weaver_cr(E_tot_zobs, z_obs, gamma_ad=4.0/3.0, T_void_K=0.0):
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

    print("\nContinuous MD14 SFRD Castor-McCray-Weaver CR wind vs Theorem 1 ceiling (E_ref=2e57 erg):")
    weaver_ratios = {}
    for z in [0.0, 0.75, 1.5, 2.5]:
        x_th = void.x_max_twozone(E_ref, z)
        x_w0 = run_continuous_weaver_cr(E_ref, z, gamma_ad=4.0/3.0, T_void_K=0.0)
        x_w4 = run_continuous_weaver_cr(E_ref, z, gamma_ad=4.0/3.0, T_void_K=1.0e4)
        assert x_w4 <= x_w0 < x_th
        weaver_ratios[z] = (x_w0 / x_th, x_w4 / x_th)
        print(f"  z={z:4.2f}: Thm1={x_th:.4f} cMpc | Weaver CR(P0=0)={x_w0:.4f} ({x_w0/x_th:.3f}x) | "
              f"Weaver CR(T=1e4K)={x_w4:.4f} ({x_w4/x_th:.3f}x)")
    return weaver_ratios, buoy_ratios


# =============================================================================
# 3. MADAU & DICKINSON (2014) SFRD/SN/SMBH & HOYLE+ (2005) VOID/WALL LFs
# =============================================================================
def psi_md14(z):
    """Madau & Dickinson (2014, arXiv:1403.0007) Eq. 15 SFRD [Msun yr^-1 Mpc^-3] (Salpeter)."""
    return 0.015 * (1.0 + z)**2.7 / (1.0 + ((1.0 + z) / 2.9)**5.6)


def cum_sfrd_md14(z_obs, z_max=30.0):
    """Cumulative comoving stellar mass formed up to z_obs [Msun Mpc^-3] (Salpeter)."""
    val, _ = quad(
        lambda z: psi_md14(z) / ((1.0 + z) * H_bg_s(1.0 / (1.0 + z)) * YR_S),
        z_obs, z_max, epsabs=1e-10, epsrel=1e-10
    )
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


# SDSS DR7 partitioned void radius distribution (matching Lark+ 2026 Fig. 4 / Pan+ 2012)
def sdss_void_pdf(R):
    """Volume-weighted SDSS DR7 void radius pdf peaking at R=22.4 Mpc (Lark+ 2026 Fig. 4)."""
    mu = np.log(23.1)
    sig = 0.175
    return np.exp(-0.5 * ((np.log(R) - mu) / sig)**2) / (R * sig * np.sqrt(2.0 * np.pi))


R_DIST_GRID = np.linspace(14.0, 38.0, 61)
R_DIST_PDF = sdss_void_pdf(R_DIST_GRID)
R_DIST_PDF /= np.trapezoid(R_DIST_PDF, R_DIST_GRID)


def sphere_overlap_vol_vec(r, xb, rho):
    """Vectorized exact 3D intersection volume of spheres of radii xb (array) and rho separated by r."""
    xb = np.asarray(xb, dtype=float)
    out = np.zeros_like(xb)
    active = (xb > 0.0) & (rho > 0.0) & (r < xb + rho)
    in_rho = active & (r + xb <= rho)
    out[in_rho] = (4.0 * np.pi / 3.0) * xb[in_rho]**3
    in_xb = active & (~in_rho) & (r + rho <= xb)
    out[in_xb] = (4.0 * np.pi / 3.0) * rho**3
    part = active & (~in_rho) & (~in_xb)
    xp = xb[part]
    out[part] = (np.pi * (xp + rho - r)**2 * (r**2 + 2.0 * r * (xp + rho) - 3.0 * (xp - rho)**2)) / (12.0 * r)
    return out


def shell_intersection_vol_vec(r, xb_arr, R, R_out):
    """Exact 3D volume of B(r, xb) intersected with spherical wall shell [R, R_out]."""
    return sphere_overlap_vol_vec(r, xb_arr, R_out) - sphere_overlap_vol_vec(r, xb_arr, R)


# =============================================================================
# 4. COROLLARIES 1-3: COLLIMATION, COCOONS & UNIVERSAL NUCLEAR-METALLICITY
# =============================================================================
def verify_corollaries(void):
    print("\n" + "=" * 78)
    print("SECTION 2: COROLLARIES 1-3 (COLLIMATION, COCOONS & NUCLEAR-METALLICITY)")
    print("=" * 78)

    # Corollary 1a: Rigid biconical jet collimation penalty
    print("Rigid biconical jet collimation penalty (V_jet <= f_Omega^(2/5) V_sph):")
    for f_om in [0.5, 0.1, 0.05, 0.01]:
        len_boost = f_om**(-0.2)
        vol_pen = f_om**(0.4)
        assert abs(f_om * len_boost**3 - vol_pen) < 1e-14
        print(f"  f_Omega={f_om:4.2f}: reach boost={len_boost:.3f}x, volume penalty={vol_pen:.3f}x")

    # Corollary 1b: Exact 3D laterally expanding spheroidal cocoon penalty via S^2 Holder inequality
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

    # Corollary 3: Universal nuclear energy-to-metal ratio from MD14 Sec. 2 & Eq. 16
    k_CC = 0.0068      # Msun^-1 (MD14 Eq. 16, Salpeter 8-40 Msun)
    E_SN = 1.0e51      # erg
    y_Z_salp = 0.019   # MD14 Sec. 2 metal yield per locked stellar mass (Salpeter, Hirschi+ 2005)
    y_Z_z0 = 0.015     # MD14 Sec. 2 zero-metallicity yield (Salpeter, Chieffi & Limongi 2004)
    R_ret_salp = 0.27  # MD14 Sec. 2 return fraction (Salpeter)
    eps_Z_pop2 = (k_CC * E_SN) / (y_Z_salp * (1.0 - R_ret_salp))
    eps_Z_z0 = (k_CC * E_SN) / (y_Z_z0 * (1.0 - R_ret_salp))
    eps_Z_pop3 = 5.0e52 / 100.0  # Pair-instability SN: ~5e52 erg / ~100 Msun metals
    Z_sun = 0.02       # MD14 Sec. 2 canonical solar metallicity scale
    mu_ion = 0.60

    # Verify Schaye+ (2003, astro-ph/0306469) lognormal mean at void-edge log10(delta) = -0.5, z = 3:
    # median [C/H] = -3.47 + 0.65*(log_d - 0.5), sigma = 0.76 - 0.23*(log_d - 0.5)
    med_c_void = -3.47 + 0.65 * (-0.5 - 0.5)
    sig_c_void = 0.76 - 0.23 * (-0.5 - 0.5)
    mean_c_void = 10.0**(med_c_void + 0.5 * (sig_c_void**2) * math.log(10.0))
    assert abs(mean_c_void - 1.02e-3) < 5e-5

    def e_avail_eV(Z_ratio_sun, eps_w, eps_Z=eps_Z_pop2):
        return (eps_w * (eps_Z / MSUN_G) * (Z_ratio_sun * Z_sun) * M_P) / EV_ERG

    print(f"\nNuclear energy-to-metal ratio: Pop II (MD14 Z_sun) = {eps_Z_pop2:.3e} erg/Msun, "
          f"Z=0 CC (CL04) = {eps_Z_z0:.3e} erg/Msun, Pop III PISN = {eps_Z_pop3:.3e} erg/Msun")
    print(f"Schaye+ (2003) lognormal mean [C/H] at log10(delta)=-0.5 (delta=0.32, z=3): "
          f"{mean_c_void:.2e} solar C (median 10^{med_c_void:.2f}, sigma={sig_c_void:.2f})")

    for T_v, tlbl in [(1.0e4, "T_v=1e4 K (fiducial Ly-a)"), (5.0e3, "T_v=5000 K (delta=0.25 void)")]:
        h_cr_eV = (4.0 * K_B * T_v / mu_ion) / EV_ERG       # gamma = 4/3 (CR / magnetic / radiation)
        h_th_eV = (2.5 * K_B * T_v / mu_ion) / EV_ERG       # gamma = 5/3 (thermal gas)
        h_pdv_eV = (1.0 * K_B * T_v / mu_ion) / EV_ERG      # bare P0 dV mechanical work floor
        print(f"\nPost-reionization (z<7, {tlbl}, mu=0.60): "
              f"h_CR={h_cr_eV:.3f}, h_th={h_th_eV:.3f}, bare P0*dV={h_pdv_eV:.3f} eV/baryon")
        for Z_sun_frac, zlbl in [(1.0e-3, "1.0e-3 Zsun (void fid)"),
                                 (1.585e-3, "1.6e-3 Zsun (Schaye03 full-IGM mean)"),
                                 (3.0e-3, "3.0e-3 Zsun (alpha-enh/2x sys upper)")]:
            for ew in ([0.10, 0.20, 0.30] if T_v == 1.0e4 else [0.10]):
                ea = e_avail_eV(Z_sun_frac, ew)
                f_cr = min(1.0, ea / h_cr_eV)
                f_th = min(1.0, ea / h_th_eV)
                f_pdv = min(1.0, ea / h_pdv_eV)
                if T_v == 1.0e4 and ew == 0.10 and Z_sun_frac <= 1.6e-3:
                    assert f_cr < 0.15, f"Post-reionization CR bound failed at Z={Z_sun_frac}"
                print(f"  {zlbl:38s}, eps_w={ew:.2f}: e_avail={ea:.3f} eV/b -> "
                      f"f_in(CR)<={f_cr:.3f}, f_in(th)<={f_th:.3f}, bare_PdV<={f_pdv:.3f}")

    # Minimum Z_void required to fill void interior f_in = 0.462 (needed for f_tot=0.65 at fs=0.35):
    h_cr_10k = (4.0 * K_B * 1.0e4 / mu_ion) / EV_ERG
    h_th_10k = (2.5 * K_B * 1.0e4 / mu_ion) / EV_ERG
    f_in_req_065 = (0.65 - 0.35) / 0.65
    Z_req_cr = (f_in_req_065 * h_cr_10k) / e_avail_eV(1.0, 0.10)
    Z_req_th = (f_in_req_065 * h_th_10k) / e_avail_eV(1.0, 0.10)
    print(f"  To reach f_in={f_in_req_065:.3f} at T_v=1e4K, eps_w=0.10 requires "
          f"Z_void >= {Z_req_cr:.2e} Zsun (CR) / {Z_req_th:.2e} Zsun (thermal)")

    # Pre-reionization (z > 7, P_0 = 0): Theorem 1 + Holder inequality bound
    rho_b_void_Msun_Mpc3 = void.delta_v0 * RHO_B0_MSUN_MPC3
    print(f"\nPre-reionization (z>7, P_0=0) Theorem 1 + Holder ceiling (rho_b,void = {rho_b_void_Msun_Mpc3:.3e} Msun/Mpc^3):")
    for z_obs in [0.0, 1.5, 2.5]:
        _, _, _, K_x = void.thm1_params(z_obs)
        for Z_sun_frac in [1.0e-3, 1.585e-3]:
            u_E = 0.10 * eps_Z_pop3 * (Z_sun_frac * Z_sun) * rho_b_void_Msun_Mpc3
            row = [f"  z={z_obs:3.1f}, Z={Z_sun_frac:.2e} Zsun:"]
            for n_src in [0.008, 0.1, 1.0, 10.0]:
                Q_max = (4.0 * np.pi / 3.0) * (K_x**3) * (n_src**0.4) * (u_E**0.6)
                f_max = 1.0 - np.exp(-Q_max)
                x_b = (3.0 * Q_max / (4.0 * np.pi * n_src))**(1.0 / 3.0)
                row.append(f"n={n_src:g}->f<={f_max:.3f}(xb={x_b:.2f})")
            print("  ".join(row))


# =============================================================================
# 5. COSMIC OUTFLOW BUDGET + EXACT 3D CURVED-SHELL BOOLEAN PENETRATION
# =============================================================================
def compute_outflow_filling(void, z_obs, eps_w=0.10, eps_AGN=0.0, rho_BH0=4.6e5,
                            M_agn_cut_5lh=-20.0, agn_slope=1.16, fs=0.35,
                            R_mode="sdss", omega_w=1.0, x_w_cMpc=1.5,
                            radius_scale=1.0, M_faint=-13.0, n_M=240, n_r=120):
    """
    Exact volume-conserving 3D spherical-shell + void-interior Boolean coverage.
    Every galaxy in Hoyle+ (2005) is conserved identically across void + wall volumes.
    """
    sfrd0 = cum_sfrd_md14(0.0)
    sfrd_z = cum_sfrd_md14(z_obs)
    f_z = sfrd_z / sfrd0
    k_CC = 0.0068
    u_SN_bar = eps_w * k_CC * sfrd_z * 1.0e51
    u_AGN_bar = eps_AGN * rho_BH0 * f_z * MSUN_G * (C_CGS**2) if eps_AGN > 0.0 else 0.0

    Lv_tot, _ = quad(lambda M: schechter_phi(M, HOYLE_VOID) * L_r_of_M(M), -26.0, -10.0)
    Lw_tot, _ = quad(lambda M: schechter_phi(M, HOYLE_WALL) * L_r_of_M(M), -26.0, -10.0)
    L_bar = Lv_tot + Lw_tot

    M_grid = np.linspace(-25.0, M_faint, n_M)
    phi_v_loc = schechter_phi(M_grid, HOYLE_VOID) / (1.0 - fs)
    phi_w_loc = schechter_phi(M_grid, HOYLE_WALL) / fs

    E_SN_g = (u_SN_bar / L_bar) * L_r_of_M(M_grid)
    if u_AGN_bar > 0.0:
        if M_agn_cut_5lh is None:
            E_AGN_g = (u_AGN_bar / L_bar) * L_r_of_M(M_grid)
        else:
            M_cut = M_agn_cut_5lh + 5.0 * np.log10(h)
            wt_fn = lambda M: (L_r_of_M(M)**agn_slope) if M <= M_cut else 0.0
            Wv, _ = quad(lambda M: schechter_phi(M, HOYLE_VOID) * wt_fn(M), -26.0, M_cut)
            Ww, _ = quad(lambda M: schechter_phi(M, HOYLE_WALL) * wt_fn(M), -26.0, M_cut)
            W_bar = Wv + Ww
            E_AGN_g = np.array([(u_AGN_bar / W_bar) * wt_fn(M) for M in M_grid])
    else:
        E_AGN_g = np.zeros_like(M_grid)

    E_tot_g = E_SN_g + E_AGN_g
    xb_void = np.array([void.x_max_twozone(E, z_obs, omega_w=1.0) * radius_scale for E in E_tot_g])
    xb_wall = np.array([void.x_max_twozone(E, z_obs, omega_w=omega_w, x_w_cMpc=x_w_cMpc) * radius_scale for E in E_tot_g])

    Q_in = float(np.trapezoid(phi_v_loc * (4.0 * np.pi / 3.0) * xb_void**3, M_grid))
    f_in = 1.0 - math.exp(-Q_in)

    def wall_cov_for_R(R):
        R_out = R * (1.0 - fs)**(-1.0 / 3.0)
        r_g = np.linspace(1e-6 * R, R, n_r)
        xb_max = float(np.max(xb_wall))
        Pw = np.zeros_like(r_g)
        for i, r in enumerate(r_g):
            if R - r < xb_max:
                V_int = shell_intersection_vol_vec(r, xb_wall, R, R_out)
                Q_w = float(np.trapezoid(phi_w_loc * V_int, M_grid))
                Pw[i] = 1.0 - math.exp(-Q_w)
        return float(np.trapezoid(3.0 * (r_g**2 / R**3) * Pw, r_g))

    if R_mode == "sdss":
        fw_arr = np.array([wall_cov_for_R(R) for R in R_DIST_GRID])
        f_wall = float(np.trapezoid(R_DIST_PDF * fw_arr, R_DIST_GRID))
    else:
        f_wall = wall_cov_for_R(float(R_mode))

    f_void = 1.0 - (1.0 - f_in) * (1.0 - f_wall)
    f_tot = fs + (1.0 - fs) * f_void
    return f_in, f_wall, f_void, f_tot


def fs_nexus_cautun14(z):
    """Cautun et al. (2014, arXiv:1401.7866) Fig. 24 NEXUS+ non-void volume fraction f_s(z) (linearly extrapolated above z=2)."""
    z_pts = np.array([0.0, 0.5, 1.0, 1.5, 2.0, 3.0])
    fs_pts = np.array([0.23, 0.27, 0.31, 0.35, 0.39, 0.47])
    return float(np.interp(z, z_pts, fs_pts))


# =============================================================================
# 6. PILLAR II: PURE MARKOVIAN TURBULENT DIFFUSION & HIGH-Z VOVK (2025) LOS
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


def diffusion_f_tot(ds, Bmin_cG, nG=5.0e-3, fs=0.35, xi_src=1.0, n_mult=3,
                    R_mode="sdss", B_G=1.0e-6, r_G_Mpc=7.0e-3):
    """Exact Lark, Durrer & Schober (2026, arXiv:2611.35097) Eqs. (10), (20), (25)-(31) filling fraction."""
    if ds <= 0.0:
        return fs, 0.0, 0.0, 0.0
    rs = math.sqrt(2.0 * ds)
    arg = math.sqrt(2.0 / (3.0 * np.pi)) * (B_G / Bmin_cG) * (r_G_Mpc / rs)**n_mult * xi_src
    if arg <= 1.0:
        return fs, 0.0, 0.0, 0.0
    Lam = math.log(arg)
    rth = rs * math.sqrt(2.0 * Lam)
    f_in = 1.0 - math.exp(-nG * (4.0 * np.pi / 3.0) * rth**3)
    if R_mode == "sdss":
        fshell_arr = 1.0 - np.maximum(0.0, 1.0 - rth / R_DIST_GRID)**3
        f_shell = float(np.trapezoid(R_DIST_PDF * fshell_arr, R_DIST_GRID))
    else:
        f_shell = 1.0 - max(0.0, 1.0 - rth / float(R_mode))**3
    f_void = 1.0 - (1.0 - f_shell) * (1.0 - f_in)
    f_tot = fs + (1.0 - fs) * f_void
    return f_tot, rth, f_shell, f_in


def ebl_pp_los_average(f_of_z_fn, z_src, tau0=3.0, beta_ebl=1.5):
    """
    Exact EBL pair-production-weighted LOS average of f_tot(z) along a blazar
    sightline to z_src: p_pp(z) proportional to (d tau / dz) exp(-tau(z_src, z)),
    normalized over z in [0, z_src].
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


def main():
    t_start = time.time()
    void = BirkhoffVoid(delta_v0=0.20)
    weaver_ratios, buoy_ratios = verify_hjb_and_odes(void)
    verify_corollaries(void)

    # =========================================================================
    # SECTION 3: COSMIC OUTFLOW BUDGETS & SENSITIVITY SWEEPS
    # =========================================================================
    print("\n" + "=" * 78)
    print("SECTION 3: COHERENT OUTFLOW FILLING CEILINGS (EXACT 3D SPHERICAL SHELL)")
    print("=" * 78)

    sfrd0 = cum_sfrd_md14(0.0)
    n_sn0 = 0.0068 * sfrd0
    rho_bh_md14 = sfrd0 / 3300.0
    print(f"MD14 cosmic budgets (z=0): cum_SFRD={sfrd0:.4e} Msun/Mpc^3, "
          f"n_SN(0)={n_sn0:.3e} Mpc^-3, rho_BH(MD14 Fig.15)={rho_bh_md14:.3e} Msun/Mpc^3")

    # Quadrature & faint-end convergence checks on 3D spherical shell Boolean model
    _, _, _, ft_lo = compute_outflow_filling(void, 0.0, eps_w=0.10, eps_AGN=0.0, n_M=120, n_r=60)
    _, _, _, ft_hi = compute_outflow_filling(void, 0.0, eps_w=0.10, eps_AGN=0.0, n_M=360, n_r=180)
    _, _, _, ft_m10 = compute_outflow_filling(void, 0.0, eps_w=0.10, eps_AGN=0.0, M_faint=-10.0)
    quad_err = abs(ft_hi - ft_lo)
    assert quad_err < 5e-4, f"Quadrature convergence error too large: {quad_err}"
    print(f"Quadrature convergence check (n_M=120,n_r=60 vs 360,180): |df| = {quad_err:.2e}")
    print(f"Faint-end cutoff check (M_faint=-13 vs -10, z=0 SN+CR): {ft_hi:.4f} vs {ft_m10:.4f} (+{ft_m10-ft_hi:.4f})")

    # Verify Hoyle+ 2005 local densities and cosmic luminosity fractions
    nv15 = quad(lambda M: schechter_phi(M, HOYLE_VOID), -26.0, -15.0)[0]
    nv13 = quad(lambda M: schechter_phi(M, HOYLE_VOID), -26.0, -13.0)[0]
    assert abs(nv15 - 4.539e-3) < 1e-5 and abs(nv13 - 7.782e-3) < 1e-5
    Lv_tot = quad(lambda M: schechter_phi(M, HOYLE_VOID) * L_r_of_M(M), -26.0, -10.0)[0]
    Lw_tot = quad(lambda M: schechter_phi(M, HOYLE_WALL) * L_r_of_M(M), -26.0, -10.0)[0]
    L_bar = Lv_tot + Lw_tot
    print(f"Hoyle+ 2005 check: raw n_v(<-15)={nv15:.3e} (Lark+26 Tab.2: 4.5e-3), "
          f"n_v(<-13)={nv13:.3e} (7.8e-3), L_bar={L_bar:.3e} Lsun/Mpc^3, f_L,void={Lv_tot/L_bar:.4f}")

    scenarios = [
        ("SN+CR Thm1 (eps_w=0.10, ZERO loss)",  0.10, 0.00, 4.6e5,       -20.0, 1.0,  "thm1"),
        ("SN+CR Thm1 + zero-halo buoyancy",     0.10, 0.00, 4.6e5,       -20.0, 1.0,  "buoy"),
        ("SN+CR Weaver CR (eps_w=0.10, P0=0)",  0.10, 0.00, 4.6e5,       -20.0, 1.0,  "weaver"),
        ("SN+CR Thm1 (eps_w=0.30, extreme)",    0.30, 0.00, 4.6e5,       -20.0, 1.0,  "thm1"),
        ("SN+CR+AGN Thm1 (MD14 BH, M<-20.0)",   0.10, 0.01, rho_bh_md14, -20.0, 1.0,  "thm1"),
        ("SN+CR+AGN Thm1 (Shankar BH, M<-20)",  0.10, 0.01, 4.6e5,       -20.0, 1.0,  "thm1"),
        ("SN+CR+AGN Thm1 (Shankar, ow=10)",     0.10, 0.01, 4.6e5,       -20.0, 10.0, "thm1"),
        ("SN+CR+AGN Thm1 (Holder ALL dwarfs)",  0.10, 0.01, 4.6e5,       None,  1.0,  "thm1"),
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

    # Key assertions on coherent outflows
    assert outflow_results["SN+CR Thm1 (eps_w=0.10, ZERO loss)"][0.0][3] < 0.65
    assert outflow_results["SN+CR Thm1 + zero-halo buoyancy"][0.0][3] < 0.65
    assert outflow_results["SN+CR Weaver CR (eps_w=0.10, P0=0)"][0.0][3] < 0.55
    assert outflow_results["SN+CR+AGN Thm1 (Shankar BH, M<-20)"][1.5][3] < 0.60
    assert outflow_results["SN+CR+AGN Thm1 (Holder ALL dwarfs)"][1.5][3] < 0.70
    assert outflow_results["SN+CR+AGN Thm1 (Shankar BH, M<-20)"][2.5][3] < 0.50

    # Sensitivity sweep over Delta_v(0) in {0.10, 0.20, 0.30} and R in {15, 22.5, 35} Mpc
    print("\nSensitivity sweep (SN+CR Thm1 eps_w=0.10 at z=0 and SN+CR+AGN Shankar M<-20 at z=1.5):")
    for dv in [0.10, 0.20, 0.30]:
        v_tmp = BirkhoffVoid(delta_v0=dv)
        _, _, _, f0 = compute_outflow_filling(v_tmp, 0.0, eps_w=0.10, eps_AGN=0.0, fs=0.35)
        _, _, _, f15 = compute_outflow_filling(v_tmp, 1.5, eps_w=0.10, eps_AGN=0.01, rho_BH0=4.6e5, M_agn_cut_5lh=-20.0, fs=0.35)
        print(f"  Delta_v(0)={dv:.2f}: z=0 SN+CR f_tot={f0:.3f} | z=1.5 SN+CR+AGN f_tot={f15:.3f}")
    for R_fix in [15.0, 22.5, 35.0]:
        _, _, _, f0 = compute_outflow_filling(void, 0.0, eps_w=0.10, eps_AGN=0.0, fs=0.35, R_mode=R_fix)
        _, _, _, f15 = compute_outflow_filling(void, 1.5, eps_w=0.10, eps_AGN=0.01, rho_BH0=4.6e5, M_agn_cut_5lh=-20.0, fs=0.35, R_mode=R_fix)
        print(f"  Fixed R={R_fix:4.1f} Mpc: z=0 SN+CR f_tot={f0:.3f} | z=1.5 SN+CR+AGN f_tot={f15:.3f}")

    # =========================================================================
    # SECTION 4: PILLAR II — PURE MARKOVIAN DIFFUSION & VOVK (2025) LOS CLOSURE
    # =========================================================================
    print("\n" + "=" * 78)
    print("SECTION 4: PURE MARKOVIAN DIFFUSION & HIGH-Z VOVK (2025) LOS CLOSURE")
    print("=" * 78)

    # 4a. Exact reproduction of Lark, Durrer & Schober (2026, arXiv:2611.35097) Table 3 at z=0
    ds_lark0 = ds_const_eta(4.3, 2.0, 0.0)
    qH_lark = (ds_lark0 / 4.3) / (T0_GYR / MPC_PER_KMS_GYR)
    rs_lark = math.sqrt(2.0 * ds_lark0)
    ft_lark, rth_lark, fsh_lark, fin_lark = diffusion_f_tot(
        ds_lark0, Bmin_cG=3.0e-17, nG=5.0e-3, fs=0.35, xi_src=1.0, R_mode="sdss"
    )
    Lam_lark = (rth_lark / rs_lark)**2 / 2.0
    assert abs(qH_lark - 2.28) < 0.02
    assert abs(rs_lark - 0.52) < 0.02
    assert abs(Lam_lark - 10.5) < 0.1
    assert abs(rth_lark - 2.4) < 0.05
    assert abs(ft_lark - 0.65) < 0.015
    print(f"Lark+ 2026 exact z=0 reproduction (Tab. 3: eta=4.3, z_i=2.0, Bmin=3e-17, nG=5e-3, fs=0.35):")
    print(f"  q_H={qH_lark:.2f} (2.28), r_*={rs_lark:.2f} (0.52), Lambda={Lam_lark:.1f} (10.5), "
          f"r_mag={rth_lark:.2f} (2.4), f_shell={fsh_lark:.2f} (0.28), f_in={fin_lark:.2f} (0.25), f_tot={ft_lark:.3f} (0.65)")

    # 4b. Exact reproduction of Yamashita+ (2026, arXiv:2607.09484) z=0 screening length & z=0 f_tot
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
    print(f"Yamashita+ 2026 exact z=0 reproduction: 2*pi/k_s(z_i=10/2) = {lam_s_y10:.2f}/{lam_s_y2:.2f} Mpc "
          f"(h=0.677; {lam_s_y10_67:.2f}/{lam_s_y2_67:.2f} Mpc at h=0.67; paper: ~7 / ~6.4 Mpc)")
    print(f"Yamashita+ 2026 z=0 filling (Bmin=3e-17): z_i=2.0 -> f_tot={ft_y2_z0:.3f} (r_mag={rth_y2_z0:.2f}, f_in={fin_y2_z0:.3f}) | "
          f"z_i=10.0 -> f_tot={ft_y10_z0:.3f} (r_mag={rth_y10_z0:.2f})")

    # 4c. Exact EBL pair-production-weighted LOS averaging along all 9 Vovk (2025) Table 2 blazars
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
    f_agn_curve = np.array([compute_outflow_filling(void, z, eps_w=0.10, eps_AGN=0.01, rho_BH0=4.6e5, M_agn_cut_5lh=-20.0, fs=0.35)[3] for z in z_curve])
    f_hold_curve = np.array([compute_outflow_filling(void, z, eps_w=0.10, eps_AGN=0.01, rho_BH0=4.6e5, M_agn_cut_5lh=None, fs=0.35)[3] for z in z_curve])

    print("\nPair-production-weighted LOS filling fraction along all 9 Vovk (2025) Table 2 blazars (tau0=3.0, beta_EBL=1.5):")
    print(f"{'Blazar':16s} {'z':>4} {'<z_pp>':>6} {'Vovk(fig/txt)':>13} "
          f"{'SN+CR':>6} {'+AGN':>6} {'Hold':>6} {'Lark2.0':>7} {'Lark2.6':>7} {'Lark5.6':>7} {'Yama2.0':>7} {'Yama5.6':>7}")
    los_summary = {}
    for name, z_s, f_fig, f_txt, bmin in vovk_blazars:
        f_sn_los, z_pp = ebl_pp_los_average(lambda z: float(np.interp(z, z_curve, f_sn_curve)), z_s)
        f_agn_los, _ = ebl_pp_los_average(lambda z: float(np.interp(z, z_curve, f_agn_curve)), z_s)
        f_h_los, _ = ebl_pp_los_average(lambda z: float(np.interp(z, z_curve, f_hold_curve)), z_s)
        f_l20, _ = ebl_pp_los_average(lambda z: diffusion_f_tot(ds_const_eta(4.3, 2.0, z), bmin, nG=5.0e-3, fs=0.35)[0], z_s)
        f_l26, _ = ebl_pp_los_average(lambda z: diffusion_f_tot(ds_const_eta(4.3, 2.6, z), bmin, nG=5.0e-3, fs=0.35)[0], z_s)
        f_l56, _ = ebl_pp_los_average(lambda z: diffusion_f_tot(ds_const_eta(4.3, 5.6, z), bmin, nG=5.0e-3, fs=0.35)[0], z_s)
        f_y20, _ = ebl_pp_los_average(lambda z: diffusion_f_tot(ds_yamashita_tng50(2.0, z), bmin, nG=5.0e-3, fs=0.35)[0], z_s)
        f_y56, _ = ebl_pp_los_average(lambda z: diffusion_f_tot(ds_yamashita_tng50(5.6, z), bmin, nG=5.0e-3, fs=0.35)[0], z_s)
        los_summary[name] = (z_pp, f_sn_los, f_agn_los, f_h_los, f_l20, f_l26, f_l56, f_y20, f_y56)
        print(f"{name:16s} {z_s:4.2f} {z_pp:6.2f} {f_fig:5.3f}/{f_txt:5.2f}   "
              f"{f_sn_los:6.3f} {f_agn_los:6.3f} {f_h_los:6.3f} {f_l20:7.3f} {f_l26:7.3f} {f_l56:7.3f} {f_y20:7.3f} {f_y56:7.3f}")

    for bname in ["RBS 1432", "Ton 396"]:
        _, fsn, fagn, fh, fl20, fl26, fl56, fy20, fy56 = los_summary[bname]
        assert fsn < 0.50 and fagn < 0.65 and fh < 0.75, f"Outflows exceeded Vovk at {bname}"
        assert fl20 < 0.60 and fl26 < 0.70 and fy20 < 0.80, f"Fiducial diffusion exceeded Vovk at {bname}"
    assert los_summary["RX J1117.9+5356"][4] < 0.45 and los_summary["RX J1117.9+5356"][5] < 0.55

    # 4d. Robustness to tau0, realistic evolving EBL (beta_EBL=3.0 vs conservative 1.5),
    # multipole geometry (n=2, 3, 4), and full Vovk fig-vff.pdf B-contour scan
    print("\nHigh-z robustness on RBS 1432 (z=1.51, Vovk f>0.875) & GB6 J0045+2127 (z=2.07):")
    for beta_t, blbl in [(1.5, "beta=1.5 (cons.)"), (3.0, "beta=3.0 (F08/SL21)")]:
        for tau_t in [1.5, 3.0, 5.0]:
            f151, z151 = ebl_pp_los_average(
                lambda z: diffusion_f_tot(ds_const_eta(4.3, 2.0, z), 5.0e-18, nG=5.0e-3, fs=0.35)[0],
                1.51, tau0=tau_t, beta_ebl=beta_t
            )
            f151_y, _ = ebl_pp_los_average(
                lambda z: diffusion_f_tot(ds_yamashita_tng50(2.0, z), 5.0e-18, nG=5.0e-3, fs=0.35)[0],
                1.51, tau0=tau_t, beta_ebl=beta_t
            )
            f151_max, _ = ebl_pp_los_average(
                lambda z: diffusion_f_tot(ds_const_eta(4.3, 2.6, z), 5.0e-18, nG=7.8e-3, fs=fs_nexus_cautun14(z), xi_src=3.6)[0],
                1.51, tau0=tau_t, beta_ebl=beta_t
            )
            f207_max, z207 = ebl_pp_los_average(
                lambda z: diffusion_f_tot(ds_const_eta(4.3, 2.6, z), 3.5e-18, nG=7.8e-3, fs=fs_nexus_cautun14(z), xi_src=3.6)[0],
                2.07, tau0=tau_t, beta_ebl=beta_t
            )
            assert f151_max < 0.80 and f151_y < 0.85
            print(f"  {blbl:19s} tau0={tau_t:3.1f}: z=1.51 (<z_pp>={z151:.2f}) Lark2.0={f151:.3f}, "
                  f"Yama2.0={f151_y:.3f}, max-boost={f151_max:.3f} | z=2.07 (<z_pp>={z207:.2f}) max-boost={f207_max:.3f}")

    print("\nMultipole geometry sweep on RBS 1432 (z=1.51, tau0=3.0, beta=1.5 / 3.0):")
    for n_m, mlbl in [(2, "tor. quad (n=2)"), (3, "dipole (n=3)"), (4, "pol. quad (n=4)")]:
        for zi in [2.0, 2.6]:
            fl15, _ = ebl_pp_los_average(lambda z: diffusion_f_tot(ds_const_eta(4.3, zi, z), 5.0e-18, n_mult=n_m)[0], 1.51, tau0=3.0, beta_ebl=1.5)
            fl30, _ = ebl_pp_los_average(lambda z: diffusion_f_tot(ds_const_eta(4.3, zi, z), 5.0e-18, n_mult=n_m)[0], 1.51, tau0=3.0, beta_ebl=3.0)
            fy15, _ = ebl_pp_los_average(lambda z: diffusion_f_tot(ds_yamashita_tng50(zi, z), 5.0e-18, n_mult=n_m)[0], 1.51, tau0=3.0, beta_ebl=1.5)
            fy30, _ = ebl_pp_los_average(lambda z: diffusion_f_tot(ds_yamashita_tng50(zi, z), 5.0e-18, n_mult=n_m)[0], 1.51, tau0=3.0, beta_ebl=3.0)
            assert fl15 < 0.70
            if zi == 2.0:
                assert fy15 < 0.85
            print(f"  {mlbl:16s} z_i={zi:3.1f}: Lark={fl15:.3f}/{fl30:.3f} | Yama={fy15:.3f}/{fy30:.3f}")

    print("\nFull Vovk fig-vff.pdf z in [1,2] B-contour scan (RBS 1432, tau0=3.0, beta=1.5):")
    vovk_12_contour = [
        (1.2e-18, 0.995), (1.6e-18, 0.935), (2.5e-18, 0.900),
        (5.0e-18, 0.875), (1.0e-17, 0.890), (2.0e-17, 0.910), (5.0e-17, 0.968),
    ]
    gaps_l20 = []
    for B_c, f_req_c in vovk_12_contour:
        fl20, _ = ebl_pp_los_average(lambda z: diffusion_f_tot(ds_const_eta(4.3, 2.0, z), B_c)[0], 1.51, tau0=3.0, beta_ebl=1.5)
        fl26, _ = ebl_pp_los_average(lambda z: diffusion_f_tot(ds_const_eta(4.3, 2.6, z), B_c)[0], 1.51, tau0=3.0, beta_ebl=1.5)
        fy20, _ = ebl_pp_los_average(lambda z: diffusion_f_tot(ds_yamashita_tng50(2.0, z), B_c)[0], 1.51, tau0=3.0, beta_ebl=1.5)
        gap = f_req_c - fl20
        gaps_l20.append((gap, B_c))
        assert fl20 < f_req_c and fl26 < f_req_c and fy20 < f_req_c
        print(f"  B={B_c:.1e} cG: Vovk>={f_req_c:.3f} | Lark2.0={fl20:.3f} (gap +{gap:.3f}) | "
              f"Lark2.6={fl26:.3f} (gap +{f_req_c-fl26:.3f}) | Yama2.0={fy20:.3f} (gap +{f_req_c-fy20:.3f})")
    assert min(gaps_l20)[1] == 5.0e-18, "Minimum gap must occur at B=5.0e-18 cG"

    # 4e. Exact inversion: required pure Markovian diffusivity eta_req^high-z to satisfy Vovk z in [1,2] (f>0.875)
    print("\nRequired pure Markovian diffusivity eta_req [Mpc km/s] to clear Vovk z in [1,2] (f>0.875 at RBS 1432):")
    for zi in [2.0, 2.6, 5.6]:
        for nG_val, nlbl in [(5.0e-3, "nG=5.0e-3 (fid)  "),
                             (7.8e-3, "nG=7.8e-3 (M<-13)"),
                             (1.0e-2, "nG=1.0e-2 (Tab.1)")]:
            def residual(eta_val):
                f_los, _ = ebl_pp_los_average(
                    lambda z: diffusion_f_tot(ds_const_eta(eta_val, zi, z), 5.0e-18, nG=nG_val, fs=0.35)[0],
                    1.51, tau0=3.0
                )
                return f_los - 0.875
            eta_req = brentq(residual, 1.0, 500.0, xtol=1e-4)
            boost = eta_req / 4.3
            if zi == 2.0 and nG_val == 5.0e-3:
                assert boost > 5.0
            elif zi == 2.6 and nG_val == 5.0e-3:
                assert boost > 3.0
            elif zi == 5.6 and nG_val == 5.0e-3:
                assert boost > 1.2
            print(f"  z_i={zi:3.1f}, {nlbl}: eta_req = {eta_req:6.2f} Mpc km/s ({boost:5.1f}x Lark+26 z=0 fiducial 4.3)")

    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
