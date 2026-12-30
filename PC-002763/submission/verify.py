#!/usr/bin/env python3
"""
verify.py — Standalone numerical verification for Physics Commons PC-002763:
Self-consistent inflationary generation of scale-invariant primordial magnetic fields.

Dependencies: Python 3 standard library, numpy, scipy only. No network access.
Expected runtime: ~70-95 seconds. Exits with code 0 iff all assertions pass.

Single-real-scalar quintessential-tracker SU(2)_L x U(1)_Y gauge-invariant Lagrangian:
  L = (M_Pl^2 / 2) R - xi_H R |H_SM|^2 - (1/2)(d_mu phi)^2 - V(phi)
      - (1/2)(d_mu chi)^2 - (1/2) m_chi^2 chi^2
      - (1/2)(d_mu S)^2 - (1/2) xi_S R S^2 - (1/2) m_S^2(phi) S^2 - mu_{chi S} chi S^2
      - (1 / (4 Lambda_gamma)) S Y_{mu nu} Y^{mu nu} + L_SM (excl. Y kinetic)
      - (1/4) I_Y^2(phi) Y_{mu nu} Y^{mu nu} - (gamma / 4) I_Y^2(phi) Y_{mu nu} ~Y^{mu nu}

Key design features:
  1. Smooth C^infty potential V(phi) = V_0 (1 + exp(beta phi/M_Pl))^(-n)
                                     + rho_tr (1 + exp(alpha (phi - phi_tr)/M_Pl))^(-1):
     Single continuous coupled FLRW + phi + chi ODE from N = -65 through N = 0 (brief kination)
     and curvaton MD tracker (Omega_phi = 3/alpha^2) into SM RD tracker (Omega_phi = 4/alpha^2),
     with strictly monotone d(phi)/dN > 0 everywhere and zero piecewise gluing.
  2. Explicit closed-form C^infty kinetic function I_Y(phi) = sqrt(1 + exp(2 U(phi))) >= 1
     defined purely as a function of phi (NOT N), with zero C^0/C^1 kink anywhere.
     Below EWSB (N > N_EW), tree-level Z-boson decoupling gives:
       I_EM(phi) = sqrt(cos^2(theta_W) I_Y^2(phi) + sin^2(theta_W)) >= 1.
  3. High EFT cutoff M_cut ~ 2e17 GeV at N_RH (Lambda_{gamma,phi}^today > 1e45 GeV) and heavy
     portal/curvaton masses (m_chi = 240 MeV, m_{S,0} = 100 MeV >> T_max ~ 5 MeV) eliminate
     phi/S thermalization, LEP Z -> gamma + inv, LHC mono-photon, fifth-force, and dot_alpha bounds.
  4. Dense >= 400-point Schwinger audit across ALL epochs N in [N_IR, N_FINAL] (pre-EWSB,
     post-EWSB Stage 3, and post-RH conductivity turn-on) on BOTH gamma = 0 and gamma = 1.0.
  5. Proposition 4 audits the SM Z-boson 1-loop Coleman-Weinberg potential for kinetic couplings
     that modify m_Z(phi) (Delta V_CW^(Z) = 6.09e4 GeV^4 at mu=m_Z, 2.70e4 GeV^4 at mu=m_W,
     mu-independent d^3 V / d(I_Y^-2)^3 = +8.12e3 GeV^4; checked in both MS-bar and on-shell s_W^2),
     quantifying the ~10^-13 counterterm tuning when I_Y relaxes to O(1) post-EWSB at MeV scales,
     and verifying via slow-roll integral + full coupled ODE why a prompt transition at H_trans
     does not occur (I_Y ~ 4.18e5, |dV_CW/dV_bare| ~ 3.2e-9, ~4.8e4 vacuum-driven e-folds).
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import math
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
from scipy.special import hankel1

T_START_WALL = time.time()

# ==============================================================================
# 1. Physical Constants (Heaviside-Lorentz natural units, energy in GeV)
# ==============================================================================
M_PL = 2.435323e18          # Reduced Planck mass [GeV]
T0 = 2.34865e-13            # Present CMB temperature 2.7255 K [GeV]
MPC_INV = 6.39493e-39       # 1 Mpc^-1 in GeV (hbar c / Mpc)
GAUSS_TO_GEV2 = 1.9537e-20  # 1 G in HL GeV^2 (checked via B_c = m_e^2/e = 4.414e13 G)
ALPHA_EM = 1.0 / 137.035999
E_EM = math.sqrt(4.0 * math.pi * ALPHA_EM)  # 0.3028221
SIN2_TW = 0.23122           # sin^2(theta_W)
COS2_TW = 1.0 - SIN2_TW     # cos^2(theta_W) = 0.76878
COS_TW = math.sqrt(COS2_TW) # cos(theta_W)   = 0.87680
TAN2_TW = SIN2_TW / COS2_TW # tan^2(theta_W) = 0.30076
G_Y = E_EM / COS_TW         # SM U(1)_Y coupling g' = e / cos(theta_W) = 0.34537
M_E = 5.1099895e-4          # Electron mass [GeV]
M_H = 125.25                # Higgs mass [GeV]
M_Z = 91.1876               # Z boson mass [GeV]
M_W = 80.377                # W boson mass [GeV]
GAMMA_Z = 2.4952            # Z boson total width [GeV]
V_EW = 246.22               # Electroweak Higgs vev [GeV]
T_EW = 160.0                # EW crossover temperature [GeV]
P_ZETA_OBS = 2.10e-9        # Standard CMB scalar amplitude A_s
G_STAR_S0 = 3.9091          # Present entropy dof
G_STAR_RH = 10.75           # SM relativistic dof at T ~ 4-20 MeV
B_CMB_G = 3.24e-6           # Equivalent magnetic field of CMB energy density today [G]
ETA_B_OBS = 8.6e-11         # Observed baryon-to-entropy ratio n_B / s
BETA_ISO_MAX = 0.038        # Standard 95% CL upper bound on uncorrelated baryon isocurvature
ZETA3 = 1.2020569           # Riemann zeta(3)
H0_YR_INV = 6.9e-11         # Present Hubble rate H_0 in yr^-1 (h ~ 0.674)

# Unit conversion self-check against QED Schwinger critical field B_c = m_e^2 / e:
B_CRIT_G = (M_E**2 / E_EM) / GAUSS_TO_GEV2
assert abs(B_CRIT_G / 4.414e13 - 1.0) < 1e-3, f"Unit check failed: B_c = {B_CRIT_G:.4e} G"


class FastUniformSpline:
    """C^2 CubicSpline evaluator on a uniform grid in 4 FLOPs (no SciPy call overhead)."""
    def __init__(self, x, y):
        cs = CubicSpline(x, y)
        self.x0 = float(x[0])
        self.dx = float(x[1] - x[0])
        self.inv_dx = 1.0 / self.dx
        self.n_seg = len(x) - 1
        self.c0, self.c1, self.c2, self.c3 = cs.c[0], cs.c[1], cs.c[2], cs.c[3]
        self.y_last = float(y[-1])

    def __call__(self, xv):
        pos = (xv - self.x0) * self.inv_dx
        if pos <= 0.0:
            return float(self.c3[0])
        if pos >= self.n_seg:
            return self.y_last
        i = int(pos)
        dt = (pos - i) * self.dx
        return ((self.c0[i] * dt + self.c1[i]) * dt + self.c2[i]) * dt + self.c3[i]


def S_smooth(z, w):
    """C^infty antiderivative of 0.5*(1 + tanh(z/w)): 0.5*(z + w*ln(2*cosh(z/w)))."""
    u = z / w
    au = abs(u)
    return 0.5 * (z + w * (au + math.log1p(math.exp(-2.0 * au))))


def dS_smooth(z, w):
    """First and second derivatives of S_smooth(z, w) with respect to z."""
    t = math.tanh(z / w)
    return 0.5 * (1.0 + t), 0.5 * (1.0 - t * t) / w


# ==============================================================================
# 2. Quintessential Tracker SU(2)_L x U(1)_Y Magnetogenesis Model Class
# ==============================================================================
# Cache continuous FLRW + tracker + curvaton backgrounds by physical parameters (5x speedup):
_BG_TRACKER_CACHE = {}

class QuintessentialTrackerMagnetogenesis:
    def __init__(self, H_piv=2.5e10, T_RH=6.6e-3, m_chi=0.24, m_S0=0.10,
                 beta=0.086, n_exp=600, alpha=30.0,
                 k_IR_Mpc=0.03, k_1_Mpc=40.0, p1=None, p_kin=1.10, p3=1.25,
                 delta_N=0.20, u_rh=0.50, w_S=0.02,
                 Gamma_chi_over_H=10.0, Gamma_S_over_H=100.0,
                 S_schw_min_target=125.0, p2_override=None):
        self.H_piv = H_piv
        self.T_RH = T_RH
        self.m_chi = m_chi
        self.m_S0 = m_S0
        self.beta = beta
        self.n_exp = n_exp
        self.alpha = alpha
        self.k_IR_Mpc = k_IR_Mpc
        self.k_1_Mpc = k_1_Mpc
        self.p_kin = p_kin
        self.p3 = p3
        self.delta_N = delta_N
        self.u_rh = u_rh
        self.w_S = w_S
        self.Gamma_chi_over_H = Gamma_chi_over_H
        self.Gamma_S_over_H = Gamma_S_over_H
        self.S_schw_min_target = S_schw_min_target

        self.rho_rh_nom = (math.pi**2 / 30.0) * G_STAR_RH * T_RH**4
        self.H_rh_nom = math.sqrt(self.rho_rh_nom / (3.0 * M_PL**2))

        # Two-pass self-consistent anchoring of N_pivot (k = 0.05 Mpc^-1) and r_dec (cached):
        bg_key = (H_piv, T_RH, m_chi, beta, n_exp, alpha)
        if bg_key not in _BG_TRACKER_CACHE:
            self._solve_background(N_piv_guess=56.0, r_dec_guess=0.9967)
            N_piv_1 = self._find_N_exit(0.05)
            self._solve_background(N_piv_guess=-N_piv_1, r_dec_guess=self.r_dec)
            _BG_TRACKER_CACHE[bg_key] = {k: getattr(self, k) for k in [
                'x_end_ref', 'V0', '_lnV0', 'H_end', 'rho_end', 'chi_star', 'rho_chi_0',
                'x_tr', 'rho_tr', '_ln_rtr', 'N_RH', 'N_FINAL',
                'max_friedmann_res', 'max_raychaudhuri_res', 'min_dphi_dN',
                'x_sp', 'u_sp', 'd2x_sp', 'lnH_sp', 'eps_sp',
                'N_EW', 'N_osc', 'N_dom', 'H_dom',
                'K_rh', 'V_rh', 'rho_phi_rh', 'rho_chi_rh', 'r_dec', 'f_NL_curv',
                'Omega_GW_rh', 'Delta_Neff_GW', 'a_rh_over_a0', 'a_end_over_a0', 'a_final_over_a0'
            ]}
        else:
            for k, v in _BG_TRACKER_CACHE[bg_key].items():
                setattr(self, k, v)
            self.H_sp = lambda N: math.exp(self.lnH_sp(N))

        self.N_pivot = self._find_N_exit(0.05)
        self.N_IR = self._find_N_exit(k_IR_Mpc)
        self.N_1  = self._find_N_exit(k_1_Mpc)
        self.dN1 = self.N_1 - self.N_IR
        self.N_2 = -self.N_1

        # Slow-roll inflationary & curvaton observables at CMB pivot k = 0.05 Mpc^-1:
        H_p = self.H_sp(self.N_pivot)
        eps_p = self.eps_sp(self.N_pivot)
        deps_dN = (self.eps_sp(self.N_pivot + 0.05) - self.eps_sp(self.N_pivot - 0.05)) / 0.10
        self.eps_pivot = eps_p
        self.eta_chi = m_chi**2 / (3.0 * H_p**2)
        self.n_s = 1.0 - 2.0 * eps_p + 2.0 * self.eta_chi
        self.alpha_s = -2.0 * deps_dN / (1.0 - eps_p)
        self.r_tensor = (2.0 * H_p**2) / (math.pi**2 * M_PL**2 * P_ZETA_OBS)
        self.P_zeta_phi_over_obs = (H_p**2 / (8.0 * math.pi**2 * eps_p * M_PL**2)) / P_ZETA_OBS

        # Field-space anchors for the explicit closed-form C^infty I_Y(phi):
        self.x_IR = self.x_sp(self.N_IR)
        self.x_1 = self.x_sp(self.N_1)
        self.x_end = self.x_sp(0.0)
        self.x_dom = self.x_sp(self.N_dom)
        self.x_RH = self.x_sp(self.N_RH)
        self.q_IR = self._q_sr(self.x_IR)
        self.q_1 = self._q_sr(self.x_1)
        self.q_end = self._q_sr(self.x_end)
        self.x_sw = self.x_tr + 0.25  # smooth tracker slope switch after dphi/dN settles onto tracker
        self.w_kin = 0.60
        self.w_tr = 0.20

        # Compensate slow-roll tilt and dq/dN at band midpoint for nearly scale-invariant spectrum:
        N_mid = 0.5 * (self.N_IR + self.N_1)
        self.eps_mid = self.eps_sp(N_mid)
        _, dq_dx_mid, _ = self._q_sr_derivs(self.x_sp(N_mid))
        self.dq_dN_mid = dq_dx_mid * self.u_sp(N_mid)
        self.p1 = (3.0 * (1.0 - self.eps_mid) / self.dq_dN_mid) if p1 is None else p1

        # Heavy portal scalar S parameters (m_{S,0} >> T_max => zero thermalization!):
        self.dmS2 = 0.5 * m_chi**2 - 2.0 * m_S0**2
        assert self.dmS2 > 0.0, "Require m_S0 < m_chi / 2!"
        self.beta_S_inf = math.sqrt(1.0 - 4.0 * m_S0**2 / m_chi**2)
        G_chi_0 = self.Gamma_chi_over_H * self.H_rh_nom
        self.mu_chiS = math.sqrt(8.0 * math.pi * m_chi * G_chi_0 / self.beta_S_inf)
        G_S_0 = self.Gamma_S_over_H * self.H_rh_nom
        self.Lambda_gamma = COS2_TW * math.sqrt(m_S0**3 / (64.0 * math.pi * G_S_0))

        # EFT derivative scale M_cut of I_Y(phi) = sqrt(1 + exp(-2(phi - phi_*)/M_cut)) for phi > phi_dom:
        self.M_cut = (3.0 / (self.alpha * self.p3)) * M_PL
        self.I_Y_rh = math.sqrt(1.0 + math.exp(2.0 * u_rh))
        self.I_EM_rh = math.sqrt(COS2_TW * self.I_Y_rh**2 + SIN2_TW)
        self.E_target_rh = (math.pi * M_E**2 / (E_EM * S_schw_min_target)) * self.I_EM_rh

        if p2_override is not None:
            self.p2 = p2_override
        else:
            H_1 = self.H_sp(self.N_1)
            rho_E_1_est = (225.0 / (8.0 * math.pi**2)) * H_1**4 * (math.exp(2.0 * self.dN1) - 1.0)
            E_rms_1_est = math.sqrt(2.0 * rho_E_1_est)
            s3_shift = (p_kin - 2.0) * self.N_dom + (p3 - 2.0) * (self.N_RH - self.N_dom)
            self.p2 = 2.0 + (math.log(self.E_target_rh * (self.I_EM_rh / COS_TW) / E_rms_1_est) - s3_shift) / self.N_2

        self._update_U_anchor()
        self._solve_post_rh_boltzmann()
        self._compute_particle_physics_bounds()

    def _dlnV_inf(self, x):
        z = self.beta * x
        if z > 50.0: return -self.n_exp * self.beta
        if z < -50.0: return -self.n_exp * self.beta * math.exp(z)
        return -self.n_exp * self.beta / (1.0 + math.exp(-z))

    def _V_inf_dimless(self, x):
        z = self.beta * x
        if z > 50.0: return math.exp(-self.n_exp * z)
        if z < -50.0: return 1.0
        return (1.0 + math.exp(z))**(-self.n_exp)

    def _q_sr(self, x):
        nb = self.n_exp * self.beta
        return -(1.0 / nb) * ((self.x_end_ref - x) + (math.exp(-self.beta * x) - math.exp(-self.beta * self.x_end_ref)) / self.beta)

    def _q_sr_derivs(self, x):
        nb = self.n_exp * self.beta
        em = math.exp(-self.beta * x)
        q = -(1.0 / nb) * ((self.x_end_ref - x) + (em - math.exp(-self.beta * self.x_end_ref)) / self.beta)
        dq = (1.0 + em) / nb
        d2q = -(self.beta / nb) * em
        return q, dq, d2q

    def _w_chi(self, lnH):
        z = (lnH - math.log(self.m_chi)) / 0.25
        if z > 20.0: return -1.0
        if z < -20.0: return 0.0
        return -0.5 * (1.0 + math.tanh(z))

    def _V_and_dV(self, x):
        z1 = self.beta * x
        if z1 > 50.0:
            lnV1 = self._lnV0 - self.n_exp * z1; dl1 = -self.n_exp * self.beta
        elif z1 < -50.0:
            lnV1 = self._lnV0; dl1 = -self.n_exp * self.beta * math.exp(z1)
        else:
            lnV1 = self._lnV0 - self.n_exp * math.log1p(math.exp(z1))
            dl1 = -self.n_exp * self.beta / (1.0 + math.exp(-z1))
        V1 = math.exp(lnV1) if lnV1 > -700.0 else 0.0
        dV1 = V1 * dl1

        if self.rho_tr > 0.0:
            z2 = self.alpha * (x - self.x_tr)
            if z2 > 50.0:
                lnV2 = self._ln_rtr - z2; dl2 = -self.alpha
            elif z2 < -50.0:
                lnV2 = self._ln_rtr; dl2 = -self.alpha * math.exp(z2)
            else:
                lnV2 = self._ln_rtr - math.log1p(math.exp(z2))
                dl2 = -self.alpha / (1.0 + math.exp(-z2))
            V2 = math.exp(lnV2) if lnV2 > -700.0 else 0.0
            dV2 = V2 * dl2
        else:
            V2 = dV2 = 0.0
        return V1 + V2, dV1 + dV2

    def _solve_background(self, N_piv_guess, r_dec_guess):
        nb = self.n_exp * self.beta
        x_end_sr = -math.log(nb / math.sqrt(2.0) - 1.0) / self.beta
        self.x_end_ref = x_end_sr
        def N_sr_0(x):
            return (1.0 / nb) * ((x_end_sr - x) + (math.exp(-self.beta * x) - math.exp(-self.beta * x_end_sr)) / self.beta)
        x_68 = brentq(lambda x: N_sr_0(x) - 68.0, -500.0, x_end_sr - 0.1)
        u_68 = -self._dlnV_inf(x_68)

        def rhs_i(N, y):
            x, u = y
            eps = 0.5 * u * u
            return [u, -(3.0 - eps) * (u + self._dlnV_inf(x))]
        def ev_end(N, y): return 0.5 * y[1]**2 - 1.0
        ev_end.terminal = True; ev_end.direction = 1

        sol_i = solve_ivp(rhs_i, [0.0, 85.0], [x_68, u_68], method='DOP853',
                          events=ev_end, rtol=1e-13, atol=1e-15, dense_output=True)
        assert sol_i.success and len(sol_i.t_events[0]) == 1
        N_tot_i = float(sol_i.t_events[0][0])
        x_end_act, _ = sol_i.y_events[0][0]
        self.x_end_ref = float(x_end_act)
        x_p, u_p = sol_i.sol(N_tot_i - N_piv_guess)
        eps_p = 0.5 * u_p**2
        self.V0 = self.H_piv**2 * M_PL**2 * (3.0 - eps_p) / self._V_inf_dimless(float(x_p))
        self._lnV0 = math.log(self.V0)
        self.H_end = math.sqrt(self.V0 * self._V_inf_dimless(float(x_end_act)) / (2.0 * M_PL**2))
        self.rho_end = 3.0 * M_PL**2 * self.H_end**2

        self.chi_star = (r_dec_guess * self.H_piv) / (3.0 * math.pi * math.sqrt(P_ZETA_OBS))
        self.rho_chi_0 = 0.5 * self.m_chi**2 * self.chi_star**2

        # Locate kination freeze-out point x_freeze and rho_dom:
        self.rho_tr = 0.0; self.x_tr = 0.0; self._ln_rtr = -1e9
        x_i, u_i = sol_i.sol(N_tot_i - 65.0)
        V_i, _ = self._V_and_dV(float(x_i))
        H_i = math.sqrt((V_i + self.rho_chi_0) / (M_PL**2 * (3.0 - 0.5 * u_i**2)))
        K_i = 0.5 * M_PL**2 * H_i**2 * u_i**2
        y0_K = [float(x_i), math.log(K_i), math.log(self.rho_chi_0)]

        def rhs_K(N, y):
            x, lnK, lnrc = y
            K = math.exp(lnK)
            rc = math.exp(lnrc)
            V, dV = self._V_and_dV(x)
            rtot = K + V + rc
            H = math.sqrt(rtot / (3.0 * M_PL**2))
            u = math.sqrt(6.0 * K / rtot)
            wc = self._w_chi(math.log(H))
            return [u, -6.0 - (u / K) * dV, -3.0 * (1.0 + wc)]

        sol0 = solve_ivp(rhs_K, [-65.0, 24.0], y0_K, method='DOP853', rtol=1e-11, atol=1e-13, max_step=0.15)
        assert sol0.success
        x_freeze = float(sol0.y[0, -1])
        rho_dom0 = 1e15
        for k in range(len(sol0.t)):
            xv, lnK, lnrc = sol0.y[:, k]
            V, _ = self._V_and_dV(xv)
            if math.exp(lnrc) >= math.exp(lnK) + V:
                rho_dom0 = 2.0 * math.exp(lnrc)
                break

        # Full continuous coupled FLRW + phi + chi ODE with tracker active:
        self.x_tr = x_freeze - 0.20
        self.rho_tr = 0.10 * (3.0 / self.alpha**2) * rho_dom0
        self._ln_rtr = math.log(self.rho_tr)

        V_i2, _ = self._V_and_dV(float(x_i))
        H_i2 = math.sqrt((V_i2 + self.rho_chi_0) / (M_PL**2 * (3.0 - 0.5 * u_i**2)))
        K_i2 = 0.5 * M_PL**2 * H_i2**2 * u_i**2
        y0_K2 = [float(x_i), math.log(K_i2), math.log(self.rho_chi_0)]

        def ev_rh(N, y):
            x, lnK, lnrc = y
            V, _ = self._V_and_dV(x)
            return math.log((math.exp(lnK) + V + math.exp(lnrc)) / self.rho_rh_nom)
        ev_rh.terminal = True; ev_rh.direction = -1

        sol_full = solve_ivp(rhs_K, [-65.0, 60.0], y0_K2, method='DOP853', events=ev_rh,
                             rtol=1e-12, atol=1e-14, max_step=0.10, dense_output=True)
        assert sol_full.success and len(sol_full.t_events[0]) == 1
        self.N_RH = float(sol_full.t_events[0][0])
        self.N_FINAL = self.N_RH + 5.0

        # Build high-resolution uniform splines and audit Friedmann + Raychaudhuri constraints:
        N_grid = np.linspace(-65.0, self.N_RH, 10001)
        vals = sol_full.sol(N_grid)
        xs, lnKs, lnrcs = vals[0], vals[1], vals[2]
        Ks = np.exp(lnKs)
        rcs = np.exp(lnrcs)
        Vs = np.zeros_like(xs)
        dVs = np.zeros_like(xs)
        for i in range(len(xs)):
            Vs[i], dVs[i] = self._V_and_dV(float(xs[i]))
        rtots = Ks + Vs + rcs
        Hs = np.sqrt(rtots / (3.0 * M_PL**2))
        us = np.sqrt(6.0 * Ks / rtots)
        wcs = np.array([self._w_chi(math.log(h)) for h in Hs])
        epss = 3.0 * (Ks + 0.5 * (1.0 + wcs) * rcs) / rtots
        d2xs = -(3.0 - epss) * us - dVs / (M_PL**2 * Hs**2)

        fres = np.abs(3.0 * M_PL**2 * Hs**2 - rtots) / rtots
        # 4th-order cubic-spline Raychaudhuri check: |d(ln H)/dN + eps_H|
        dlnH_cs = CubicSpline(N_grid, np.log(Hs)).derivative()(N_grid)
        ray_res = np.abs(dlnH_cs + epss)
        self.max_friedmann_res = float(np.max(fres))
        self.max_raychaudhuri_res = float(np.max(ray_res[5:-5]))
        self.min_dphi_dN = float(np.min(us))

        self.x_sp = FastUniformSpline(N_grid, xs)
        self.u_sp = FastUniformSpline(N_grid, us)
        self.d2x_sp = FastUniformSpline(N_grid, d2xs)
        self.lnH_sp = FastUniformSpline(N_grid, np.log(Hs))
        self.eps_sp = FastUniformSpline(N_grid, epss)
        self.H_sp = lambda N: math.exp(self.lnH_sp(N))

        self.N_EW = float(np.interp(math.log(M_H), np.log(Hs)[::-1], N_grid[::-1]))
        self.N_osc = float(np.interp(math.log(self.m_chi), np.log(Hs)[::-1], N_grid[::-1]))
        idx_dom = int(np.argmax(rcs >= (Ks + Vs)))
        self.N_dom = float(N_grid[idx_dom])
        self.H_dom = float(Hs[idx_dom])

        self.K_rh = float(Ks[-1])
        self.V_rh = float(Vs[-1])
        self.rho_phi_rh = self.K_rh + self.V_rh
        self.rho_chi_rh = float(rcs[-1])
        # Conservative independent-fluid r_dec (adiabatic tracker gives r_dec -> 1):
        self.r_dec = self.rho_chi_rh / (self.rho_chi_rh + self.rho_phi_rh)
        self.f_NL_curv = 5.0 / (4.0 * self.r_dec) - 5.0 / 3.0 - 5.0 * self.r_dec / 6.0
        # Inflationary gravitational waves enhanced during brief kination (N=0..N_dom) and diluted in MD:
        self.Omega_GW_rh = (self.H_end**2 / (6.0 * math.pi**2 * M_PL**2)) * math.exp(2.0 * self.N_dom - (self.N_RH - self.N_dom))
        self.Delta_Neff_GW = (G_STAR_RH / 1.75) * self.Omega_GW_rh

        self.a_rh_over_a0 = (G_STAR_S0 / G_STAR_RH)**(1.0 / 3.0) * (T0 / self.T_RH)
        self.a_end_over_a0 = self.a_rh_over_a0 * math.exp(-self.N_RH)
        self.a_final_over_a0 = self.a_rh_over_a0 * math.exp(self.N_FINAL - self.N_RH)

    def _U_raw_and_derivs_of_x(self, x):
        """Explicit closed-form C^infty function U(phi/M_Pl) and its 1st & 2nd x-derivatives."""
        q, dq, d2q = self._q_sr_derivs(x)
        d = self.delta_N
        s_ir = S_smooth(q - self.q_IR, d)
        s_1  = S_smooth(q - self.q_1, d)
        s_e  = S_smooth(q - self.q_end, d)
        ds_ir, d2s_ir = dS_smooth(q - self.q_IR, d)
        ds_1,  d2s_1  = dS_smooth(q - self.q_1, d)
        ds_e,  d2s_e  = dS_smooth(q - self.q_end, d)

        U_inf = -(self.p1 * (s_ir - s_1) + self.p2 * (s_1 - s_e))
        dU_dq = -(self.p1 * (ds_ir - ds_1) + self.p2 * (ds_1 - ds_e))
        d2U_dq2 = -(self.p1 * (d2s_ir - d2s_1) + self.p2 * (d2s_1 - d2s_e))
        dU_inf_dx = dU_dq * dq
        d2U_inf_dx2 = d2U_dq2 * dq * dq + dU_dq * d2q

        c_kin = self.p_kin / math.sqrt(6.0)
        c_tr  = (self.alpha * self.p3) / 3.0
        sp_e = S_smooth(x - self.x_end, self.w_kin)
        sp_d = S_smooth(x - self.x_sw, self.w_tr)
        dsp_e, d2sp_e = dS_smooth(x - self.x_end, self.w_kin)
        dsp_d, d2sp_d = dS_smooth(x - self.x_sw, self.w_tr)
        U_post = -(c_kin * (sp_e - sp_d) + c_tr * sp_d)
        dU_post_dx = -(c_kin * (dsp_e - dsp_d) + c_tr * dsp_d)
        d2U_post_dx2 = -(c_kin * (d2sp_e - d2sp_d) + c_tr * d2sp_d)

        return U_inf + U_post, dU_inf_dx + dU_post_dx, d2U_inf_dx2 + d2U_post_dx2

    def _update_U_anchor(self):
        U_rh_raw, _, _ = self._U_raw_and_derivs_of_x(self.x_RH)
        self._U_const = self.u_rh - U_rh_raw
        self._U_em_const = self._U_const + math.log(COS_TW)

    def I_Y_of_x(self, x):
        Ur, _, _ = self._U_raw_and_derivs_of_x(x)
        u = self._U_const + Ur
        if u > 30.0: return u
        if u < -30.0: return 0.5 * math.exp(2.0 * u)
        return 0.5 * math.log1p(math.exp(2.0 * u))

    def I_EM_and_derivs_at_N(self, N):
        """Chain-rule derivatives of ln I_EM(phi(N)) along the continuous ODE trajectory."""
        if N <= self.N_RH:
            x = self.x_sp(N)
            dx = self.u_sp(N)
            d2x = self.d2x_sp(N)
        else:
            s = math.log(max(N - self.N_RH, 1e-15))
            x = self.x_post_sp(s)
            dx = self.u_post_sp(s)
            d2x = 0.0
        Ur, dUx, d2Ux = self._U_raw_and_derivs_of_x(x)
        u_em = self._U_em_const + Ur
        du = dUx * dx
        d2u = d2Ux * dx * dx + dUx * d2x
        if u_em > 30.0:
            return u_em, du, d2u
        elif u_em < -30.0:
            e2u = math.exp(2.0 * u_em)
            return 0.5 * e2u, e2u * du, e2u * d2u + 2.0 * e2u * (1.0 - e2u) * du * du
        else:
            e2u = math.exp(2.0 * u_em)
            lnI = 0.5 * math.log1p(e2u)
            f = e2u / (1.0 + e2u)
            return lnI, f * du, f * d2u + 2.0 * f * (1.0 - f) * du * du

    def m_S_of_x(self, x):
        z = (x - self.x_RH) / self.w_S
        th = math.tanh(z) if abs(z) < 25.0 else (1.0 if z > 0 else -1.0)
        return math.sqrt(self.m_S0**2 + 0.5 * self.dmS2 * (1.0 - th))

    def _solve_post_rh_boltzmann(self):
        """
        Coupled 5-variable post-RH Boltzmann + tracker system (x, lnK, rc, rS, rsm)
        on [N_RH, N_FINAL] with:
          - kinematic phase space beta_S(N) = sqrt(max(0, 1 - 4 m_S(phi)^2 / m_chi^2))
          - canonical photon factor I_EM(phi)^(-4) and (m_S/m_S0)^3 in Gamma(S -> gamma gamma)
          - inverse decay term + Gamma_S * rho_S^eq(T_sm)
          - NO artificial +1e-9 conductivity floor!
        """
        rho_scale = self.rho_rh_nom
        G_chi_0 = self.Gamma_chi_over_H * self.H_rh_nom
        G_S_0 = self.Gamma_S_over_H * self.H_rh_nom

        def rhs_post(N, y):
            x, lnK, rc_n, rS_n, rsm_n = y
            K = math.exp(lnK)
            V, dV = self._V_and_dV(x)
            rc = max(rc_n, 0.0) * rho_scale
            rS = max(rS_n, 0.0) * rho_scale
            rsm = max(rsm_n, 0.0) * rho_scale
            rtot = max(K + V + rc + rS + rsm, 1e-300)
            H = math.sqrt(rtot / (3.0 * M_PL**2))
            u = math.sqrt(6.0 * K / rtot)

            mS = self.m_S_of_x(x)
            arg_b = 1.0 - (4.0 * mS * mS) / (self.m_chi * self.m_chi)
            beta_S = math.sqrt(arg_b) if arg_b > 0.0 else 0.0
            G_chi = G_chi_0 * (beta_S / self.beta_S_inf)

            Ur, _, _ = self._U_raw_and_derivs_of_x(x)
            u_em = self._U_em_const + Ur
            I_em2 = 1.0 + math.exp(2.0 * min(u_em, 30.0))
            G_S = G_S_0 * ((mS / self.m_S0)**3) / (I_em2 * I_em2)

            rS_eq_n = 0.0
            if rsm > 0.0:
                T_sm = (30.0 * rsm / (math.pi**2 * G_STAR_RH))**0.25
                xm = mS / T_sm
                if xm < 100.0:
                    rS_eq = mS * ((mS * T_sm / (2.0 * math.pi))**1.5) * math.exp(-xm)
                    rS_eq_n = rS_eq / rho_scale

            gcH = G_chi / H
            gSH = G_S / H
            w_S = (1.0 / 3.0) * max(arg_b, 0.0)
            dlnK = -6.0 - (u / K) * dV
            drc = -3.0 * rc_n - gcH * rc_n
            drS = -3.0 * (1.0 + w_S) * rS_n + gcH * rc_n - gSH * (rS_n - rS_eq_n)
            drsm = -4.0 * rsm_n + gSH * (rS_n - rS_eq_n)
            return [u, dlnK, drc, drS, drsm]

        y0 = [self.x_RH, math.log(self.K_rh), self.rho_chi_rh / rho_scale, 0.0, 0.0]
        self.bg_post = solve_ivp(rhs_post, [self.N_RH, self.N_FINAL], y0,
                                 method='Radau', rtol=1e-10, atol=1e-13, max_step=0.05, dense_output=True)
        assert self.bg_post.success, self.bg_post.message

        xf, lnKf, rcf, rSf, rsmf = self.bg_post.sol(self.N_FINAL)
        Kf = math.exp(lnKf)
        Vf, _ = self._V_and_dV(float(xf))
        r_sm_f = max(float(rsmf), 0.0) * rho_scale
        r_S_f = max(float(rSf), 0.0) * rho_scale
        r_chi_f = max(float(rcf), 0.0) * rho_scale
        self.T_final = float((30.0 * r_sm_f / (math.pi**2 * G_STAR_RH))**0.25)
        self.a_final_over_a0 = (G_STAR_S0 / G_STAR_RH)**(1.0 / 3.0) * (T0 / self.T_final)
        self.a_end_over_a0 = self.a_final_over_a0 * math.exp(-self.N_FINAL)
        self.a_rh_over_a0 = self.a_end_over_a0 * math.exp(self.N_RH)

        self.Omega_phi_final = (Kf + Vf) / (Kf + Vf + r_sm_f)
        self.Delta_Neff_phi = (G_STAR_RH / 1.75) * ((Kf + Vf) / r_sm_f)
        self.Delta_Neff_S_relic = (G_STAR_RH / 1.75) * (r_S_f / r_sm_f)
        self.rho_chi_final_frac = r_chi_f / r_sm_f

        # Build log-spaced post-RH splines with physically accurate QED conductivity (ZERO +1e-9 floor!):
        self.s_tab = np.linspace(math.log(1e-15), math.log(self.N_FINAL - self.N_RH), 2001)
        Ns = self.N_RH + np.exp(self.s_tab)
        vals = self.bg_post.sol(Ns)
        xs = vals[0]
        Ks = np.exp(vals[1])
        rcs = np.maximum(vals[2], 0.0) * rho_scale
        rSs = np.maximum(vals[3], 0.0) * rho_scale
        rsms = np.maximum(vals[4], 0.0) * rho_scale
        Vs = np.array([self._V_and_dV(float(xv))[0] for xv in xs])
        rtots = Ks + Vs + rcs + rSs + rsms
        Hs = np.sqrt(rtots / (3.0 * M_PL**2))
        us = np.sqrt(6.0 * Ks / rtots)
        epss = np.zeros_like(Hs)
        T_sm = np.where(rsms > 0.0, (30.0 * rsms / (math.pi**2 * G_STAR_RH))**0.25, 0.0)
        self.T_max_sm = float(np.max(T_sm))
        imax_T = int(np.argmax(T_sm))
        self.rho_chi_frac_4MeV = 0.0
        for jj in range(imax_T, len(T_sm)):
            if T_sm[jj] <= 4.0e-3:
                self.rho_chi_frac_4MeV = float(rcs[jj] / max(rsms[jj], 1e-300))
                break
        self.Omega_phi_MD = 3.0 / (self.alpha**2)
        self.Delta_Neff_phi_CMB = 7.444 * (4.0 / self.alpha**2) / (1.0 - 4.0 / self.alpha**2)
        self.Delta_Neff_S_th = (4.0 / 7.0) * (self.m_S0 / self.T_max_sm)**1.5 * math.exp(-self.m_S0 / self.T_max_sm)
        self.Delta_Neff_tot = self.Delta_Neff_phi + self.Delta_Neff_S_th + self.Delta_Neff_S_relic + self.Delta_Neff_GW

        # Track post-RH Friedmann residual as well:
        self.max_friedmann_post_res = float(np.max(np.abs(3.0 * M_PL**2 * Hs**2 - rtots) / rtots))

        log_sigH_arr = np.zeros_like(T_sm)
        dlnI_arr = np.zeros_like(T_sm)
        self.dN_sig_eq_H = None
        self.T_sig_eq_H = None
        for i in range(len(Ns)):
            mS = self.m_S_of_x(float(xs[i]))
            w_S = (1.0 / 3.0) * max(1.0 - 4.0 * mS**2 / self.m_chi**2, 0.0)
            epss[i] = 3.0 * (Ks[i] + 0.5 * rcs[i] + 0.5 * (1.0 + w_S) * rSs[i] + (2.0 / 3.0) * rsms[i]) / rtots[i]
            Ur, dUx, _ = self._U_raw_and_derivs_of_x(float(xs[i]))
            u_em = self._U_em_const + Ur
            if u_em > 30.0:
                lnI, f = u_em, 1.0
            elif u_em < -30.0:
                e2u = math.exp(2.0 * u_em)
                lnI, f = 0.5 * e2u, e2u
            else:
                e2u = math.exp(2.0 * u_em)
                lnI, f = 0.5 * math.log1p(e2u), e2u / (1.0 + e2u)
            dlnI_arr[i] = f * dUx * us[i]
            Ti = float(T_sm[i])
            if Ti > 0.0:
                x_m = M_E / Ti
                if x_m < 140.0:
                    e_eff = E_EM * math.exp(-lnI)
                    inv_e2ln = 1.0 / (e_eff * e_eff * math.log(1.0 / e_eff))
                    sig_phys = Ti * inv_e2ln * math.exp(-x_m)
                    sigH = sig_phys / float(Hs[i])
                    log_sigH_arr[i] = math.log1p(sigH)
                    if self.dN_sig_eq_H is None and sigH >= 1.0:
                        self.dN_sig_eq_H = float(Ns[i] - self.N_RH)
                        self.T_sig_eq_H = Ti

        self.x_post_sp = FastUniformSpline(self.s_tab, xs)
        self.u_post_sp = FastUniformSpline(self.s_tab, us)
        self.H_post_sp = FastUniformSpline(self.s_tab, Hs)
        self.eps_post_sp = FastUniformSpline(self.s_tab, epss)
        self.log_sigH_post_sp = FastUniformSpline(self.s_tab, log_sigH_arr)
        self.dlnI_post_sp = FastUniformSpline(self.s_tab, dlnI_arr)

        # Precompute 1200-step log-spaced grid for unconditionally L-stable 2x2 Magnus exponential:
        s_grid = np.linspace(math.log(1e-14), math.log(self.N_FINAL - self.N_RH), 1201)
        s_mid = 0.5 * (s_grid[:-1] + s_grid[1:])
        self._mag_h = np.exp(s_grid[1:]) - np.exp(s_grid[:-1])
        self._mag_Nmid = self.N_RH + np.exp(s_mid)
        self._mag_H = np.array([self.H_post_sp(sm) for sm in s_mid])
        self._mag_eps = np.array([self.eps_post_sp(sm) for sm in s_mid])
        self._mag_sigH = np.array([math.expm1(max(self.log_sigH_post_sp(sm), 0.0)) for sm in s_mid])
        self._mag_dlnI = np.array([self.dlnI_post_sp(sm) for sm in s_mid])
        self._mag_aH_inv = 1.0 / (np.exp(self._mag_Nmid) * self._mag_H)
        self._mag_aH_inv2 = self._mag_aH_inv**2

    def _compute_particle_physics_bounds(self):
        """Audit LEP, LHC, thermalization, fifth-force, and dot_alpha/alpha bounds."""
        # Today's field excursion along RD (T_RH -> T_eq=0.8 eV) and MD (z_eq=3400 -> z=0):
        T_eq = 8.0e-10
        dN_RD = math.log(self.T_RH / T_eq)
        dN_MD = math.log(3400.0)
        dx_today = (4.0 * dN_RD + 3.0 * dN_MD) / self.alpha
        dU_today = -(self.alpha * self.p3 / 3.0) * dx_today
        self.I_Y2_minus_1_today = math.exp(2.0 * (self.u_rh + dU_today))
        # Linear coupling -(1/4) (d I_EM^2 / dphi) delta_phi F^2 = -(1/(4 Lambda_{g,phi})) delta_phi F^2:
        self.Lambda_gphi_rh = self.M_cut / (2.0 * COS2_TW * math.exp(2.0 * self.u_rh))
        self.Lambda_gphi_today = self.M_cut / (2.0 * COS2_TW * self.I_Y2_minus_1_today)
        # Thermalization rates at T_max:
        H_Tmax = math.sqrt((math.pi**2 / 30.0) * G_STAR_RH * self.T_max_sm**4 / (3.0 * M_PL**2))
        self.Gamma_gg_phiphi_over_H = (3.0 * self.T_max_sm**5) / (8.0 * math.pi**3 * ZETA3 * self.Lambda_gphi_rh**4 * H_Tmax)
        # Compton-like gamma + e -> phi + e: Gamma/H ~ (alpha T^3) / (4 pi Lambda_gphi_rh^2 H):
        self.Gamma_ge_phie_over_H = (ALPHA_EM * self.T_max_sm**3) / (4.0 * math.pi * self.Lambda_gphi_rh**2 * H_Tmax)
        # LEP Z -> gamma + phi (today's vacuum!) and Z -> gamma + S:
        # L = +(sin(thW) cos(thW) / (2 Lambda)) * scalar * F_{mu nu} Z^{mu nu}
        # Gamma(Z -> gamma + scalar) = (sin^2(thW) cos^2(thW) m_Z^3) / (96 pi Lambda^2)
        c_Zphi = math.sqrt(SIN2_TW * COS2_TW) / (self.M_cut / (2.0 * self.I_Y2_minus_1_today))
        self.BR_Z_gamma_phi = (c_Zphi**2 * M_Z**3) / (96.0 * math.pi * GAMMA_Z)
        self.BR_Z_gamma_S = (SIN2_TW * COS2_TW * M_Z**3) / (96.0 * math.pi * self.Lambda_gamma**2 * GAMMA_Z)
        # Fifth-force dilaton coupling d_e = M_Pl * |d ln alpha / d phi| = 2 M_Pl * |d ln I_EM / d phi|:
        self.d_e_today = 2.0 * (M_PL / self.M_cut) * COS2_TW * self.I_Y2_minus_1_today
        # Present-day variation of fine-structure constant |dot_alpha / alpha|_0 [yr^-1]:
        self.dot_alpha_over_alpha_yr = 2.0 * self.p3 * H0_YR_INV * COS2_TW * self.I_Y2_minus_1_today

    def _find_N_exit(self, k_Mpc):
        k_ode = (k_Mpc * MPC_INV) / self.a_end_over_a0
        def f(N):
            return N + self.lnH_sp(N) - math.log(k_ode)
        return brentq(f, -64.5, -0.02)

    def solve_mode(self, k_Mpc, gamma_pv=0.0, lam=+1, sample_Ns=None, rtol_pre=1e-10,
                   sigma_scale=1.0, run_post_rh=True, post_method='magnus', post_sample_idx=None):
        k_ode = (k_Mpc * MPC_INV) / self.a_end_over_a0
        N_exit = self._find_N_exit(k_Mpc)
        N_start = N_exit - math.log(40.0)
        H_start = self.H_sp(N_start)
        x_start = k_ode / (math.exp(N_start) * H_start)
        y0 = np.array([1.0, 0.0, 0.0, -x_start])

        def rhs_pre(N, st):
            yr, yi, dyr, dyi = st
            H = math.exp(self.lnH_sp(N))
            eps_H = self.eps_sp(N)
            lnI, dlnI, d2lnI = self.I_EM_and_derivs_at_N(N)
            x = k_ode / (math.exp(N) * H)
            damp = 1.0 - eps_H
            m2 = x * x - (d2lnI + dlnI * dlnI + damp * dlnI) - 2.0 * lam * gamma_pv * x * dlnI
            return [dyr, dyi, -damp * dyr - m2 * yr, -damp * dyi - m2 * yi]

        # Check Wronskian shortly before horizon exit (avoids float64 cancellation after 10^4x helical growth):
        N_wcheck = min(N_exit - 0.5, -0.02)
        rtol_w = 1e-13 if rtol_pre <= 1e-9 else rtol_pre
        atol_w = 1e-15 if rtol_pre <= 1e-9 else 1e-11
        mstep_w = 0.06 if rtol_pre <= 1e-9 else 0.20
        sol_w = solve_ivp(rhs_pre, [N_start, N_wcheck], y0, method='DOP853',
                          rtol=rtol_w, atol=atol_w, max_step=mstep_w)
        assert sol_w.success
        yw = sol_w.y[:, -1]
        xw = k_ode / (math.exp(N_wcheck) * self.H_sp(N_wcheck))
        # W = Im(y * dy*/dN) / x = (y_i * dy_r - y_r * dy_i) / x = +1
        W_exit = (yw[1] * yw[2] - yw[0] * yw[3]) / xw

        cps = [N_wcheck, self.N_RH]
        for nc in [self.N_IR - 1.0, self.N_IR + 1.0, self.N_1 - 1.0, self.N_1 + 1.0,
                   -1.0, 0.0, self.N_EW, self.N_dom - 1.0, self.N_dom + 2.0]:
            if N_wcheck < nc < self.N_RH:
                cps.append(nc)
        cps = sorted(set(cps))

        y_cur = yw.copy()
        samples = {}
        sNs_arr = sorted([n for n in (sample_Ns or []) if N_wcheck <= n <= self.N_RH])
        for i in range(len(cps) - 1):
            Na, Nb = cps[i], cps[i + 1]
            mstep = (0.08 if (Nb - Na) <= 3.0 else 0.4) if rtol_pre <= 1e-9 else (0.15 if (Nb - Na) <= 3.0 else 0.8)
            seg_Ns = [n for n in sNs_arr if Na <= n <= Nb]
            sol_seg = solve_ivp(rhs_pre, [Na, Nb], y_cur, method='DOP853',
                                rtol=rtol_pre, atol=1e-12 if rtol_pre <= 1e-9 else 1e-10, max_step=mstep,
                                dense_output=(len(seg_Ns) > 0))
            assert sol_seg.success, f"Pre-RH failed on [{Na},{Nb}]: {sol_seg.message}"
            for ns in seg_Ns:
                if ns not in samples:
                    yv = sol_seg.sol(ns)
                    samples[ns] = self._fields_from_y(k_ode, ns, yv)
            y_cur = sol_seg.y[:, -1]

        y_rh = y_cur
        H_rh = self.H_sp(self.N_RH)
        lnI_rh, dlnI_rh, _ = self.I_EM_and_derivs_at_N(self.N_RH)
        I_rh = math.exp(lnI_rh)
        e_re = y_rh[2] - dlnI_rh * y_rh[0]
        e_im = y_rh[3] - dlnI_rh * y_rh[1]

        a_rh = math.exp(self.N_RH)
        PB_rh_1pol = (k_ode**4 / (4.0 * math.pi**2 * a_rh**4)) * (y_rh[0]**2 + y_rh[1]**2)
        PE_rh_1pol = (k_ode**2 * H_rh**2 / (4.0 * math.pi**2 * a_rh**2)) * (e_re**2 + e_im**2)
        PB_sud_final_1pol = (PB_rh_1pol / I_rh**2) * math.exp(-4.0 * (self.N_FINAL - self.N_RH))
        if not run_post_rh:
            return dict(
                W_exit=W_exit, PB_rh_1pol=PB_rh_1pol, PE_rh_1pol=PE_rh_1pol,
                PB_final_1pol=PB_sud_final_1pol, PE_final_1pol=0.0,
                PB_sud_final_1pol=PB_sud_final_1pol, samples=samples, post_PE={}, I_f=1.0
            )

        A_scale = math.hypot(y_rh[0], y_rh[1]) / I_rh
        A0 = np.array([y_rh[0] / (I_rh * A_scale), y_rh[1] / (I_rh * A_scale),
                       e_re / (I_rh * A_scale), e_im / (I_rh * A_scale)])
        A_s0 = A0.copy()
        A_s0[0] += 1e-14 * A0[2]
        A_s0[1] += 1e-14 * A0[3]

        s_end = math.log(self.N_FINAL - self.N_RH)
        post_PE = {}
        post_idx_set = set(post_sample_idx) if post_sample_idx is not None else set()

        if post_method == 'magnus':
            A_c = complex(A_s0[0], A_s0[1])
            V_c = complex(A_s0[2], A_s0[3])
            k2 = k_ode * k_ode
            hs = self._mag_h
            gams = (1.0 - self._mag_eps) + 2.0 * self._mag_dlnI + sigma_scale * self._mag_sigH
            # Retain full helical term -2 * lam * gamma_pv * x * dlnI_EM/dN post-RH:
            w2s = k2 * self._mag_aH_inv2 - 2.0 * lam * gamma_pv * (k_ode * self._mag_aH_inv) * self._mag_dlnI
            for j in range(len(hs)):
                h = hs[j]; gam = gams[j]; w2 = w2s[j]
                disc = gam * gam - 4.0 * w2
                if disc >= 0.0:
                    sq = math.sqrt(disc)
                    if gam >= 0.0:
                        g_sq = gam + sq
                        lm = -0.5 * g_sq
                        lp = -2.0 * w2 / g_sq if g_sq > 0.0 else 0.0
                    else:
                        mg_sq = -gam + sq
                        lp = 0.5 * mg_sq
                        lm = -2.0 * w2 / mg_sq if mg_sq > 0.0 else 0.0
                    ep = math.exp(max(min(h * lp, 700.0), -700.0))
                    em = math.exp(max(min(h * lm, 700.0), -700.0))
                    dl = lp - lm
                    c0 = (lp * em - lm * ep) / dl
                    c1 = (ep - em) / dl
                else:
                    om = 0.5 * math.sqrt(-disc)
                    re = -0.5 * gam
                    er = math.exp(max(re * h, -700.0))
                    s_om = math.sin(h * om) / om
                    c1 = er * s_om
                    c0 = er * (math.cos(h * om) - re * s_om)
                A_new = c0 * A_c + c1 * V_c
                V_new = (-c1 * w2) * A_c + (c0 - c1 * gam) * V_c
                A_c, V_c = A_new, V_new
                if j in post_idx_set:
                    Nj = float(self._mag_Nmid[j])
                    Hj = float(self._mag_H[j])
                    lnIj, _, _ = self.I_EM_and_derivs_at_N(Nj)
                    Ij = math.exp(lnIj)
                    aj = math.exp(Nj)
                    post_PE[j] = (k_ode**2 * Hj**2 / (4.0 * math.pi**2 * aj**2)) * ((Ij * A_scale)**2) * (V_c.real**2 + V_c.imag**2)
            A_f = np.array([A_c.real, A_c.imag, V_c.real, V_c.imag])
        else:
            # Independent reference Radau stiff integrator (includes helical term too!)
            H_sp = self.H_post_sp; eps_sp = self.eps_post_sp
            lsig_sp = self.log_sigH_post_sp; dlnI_sp = self.dlnI_post_sp
            N_rh = self.N_RH
            J_buf = np.zeros((4, 4))

            def rhs_log(s, st):
                ar, ai, vr, vi = st
                dN = math.exp(s)
                H = H_sp(s); eps_H = eps_sp(s)
                ls = lsig_sp(s); sigH = math.expm1(ls) if ls > 0.0 else 0.0
                dlnI = dlnI_sp(s)
                x = k_ode / (math.exp(N_rh + dN) * H)
                w2 = x * x - 2.0 * lam * gamma_pv * x * dlnI
                damp = 1.0 - eps_H + 2.0 * dlnI + sigma_scale * sigH
                return [dN * vr, dN * vi, dN * (-damp * vr - w2 * ar), dN * (-damp * vi - w2 * ai)]

            def jac_log(s, st):
                dN = math.exp(s)
                H = H_sp(s); eps_H = eps_sp(s)
                ls = lsig_sp(s); sigH = math.expm1(ls) if ls > 0.0 else 0.0
                dlnI = dlnI_sp(s)
                x = k_ode / (math.exp(N_rh + dN) * H)
                w2 = x * x - 2.0 * lam * gamma_pv * x * dlnI
                damp = 1.0 - eps_H + 2.0 * dlnI + sigma_scale * sigH
                J_buf[0, 2] = dN; J_buf[1, 3] = dN
                J_buf[2, 0] = -dN * w2; J_buf[2, 2] = -dN * damp
                J_buf[3, 1] = -dN * w2; J_buf[3, 3] = -dN * damp
                return J_buf

            sol_c = solve_ivp(rhs_log, [math.log(1e-14), s_end], A_s0,
                              method='Radau', jac=jac_log, rtol=1e-9,
                              atol=[1e-11, 1e-11, 1e-19, 1e-19])
            assert sol_c.success, f"Post-RH Radau failed: {sol_c.message}"
            A_f = sol_c.y[:, -1]

        lnI_f, _, _ = self.I_EM_and_derivs_at_N(self.N_FINAL)
        I_f = math.exp(lnI_f)
        a_f = math.exp(self.N_FINAL)
        H_f = self.H_post_sp(s_end)

        # Project cleanly to I_today = 1.000000 (consistent with PB_sud_final_1pol, zero truncation artifact!):
        PB_final_1pol = (k_ode**4 / (4.0 * math.pi**2 * a_f**4)) * (A_scale**2) * (A_f[0]**2 + A_f[1]**2)
        PE_final_1pol = (k_ode**2 * H_f**2 / (4.0 * math.pi**2 * a_f**2)) * ((I_f * A_scale)**2) * (A_f[2]**2 + A_f[3]**2)
        return dict(
            W_exit=W_exit, PB_rh_1pol=PB_rh_1pol, PE_rh_1pol=PE_rh_1pol,
            PB_final_1pol=PB_final_1pol, PE_final_1pol=PE_final_1pol,
            PB_sud_final_1pol=PB_sud_final_1pol, samples=samples, post_PE=post_PE, I_f=I_f
        )

    def _fields_from_y(self, k_ode, N, y):
        H = self.H_sp(N)
        _, dlnI, _ = self.I_EM_and_derivs_at_N(N)
        a = math.exp(N)
        PB = (k_ode**4 / (4.0 * math.pi**2 * a**4)) * (y[0]**2 + y[1]**2)
        er = y[2] - dlnI * y[0]; ei = y[3] - dlnI * y[1]
        PE = (k_ode**2 * H**2 / (4.0 * math.pi**2 * a**2)) * (er**2 + ei**2)
        EB = -(k_ode**3 * H / (4.0 * math.pi**2 * a**3)) * (y[0] * er + y[1] * ei)
        return PB, PE, EB


# ==============================================================================
# 3. 1-Loop Wick Convolution (Non-Helical & Maximally Helical) & Spectrum Runner
# ==============================================================================
def compute_1loop_drho(k_eval, ks, P_arr, helical=False):
    """
    3D 1-loop Wick-theorem convolution for P_{delta rho_E}(k):
      non-helical (gamma=0):       kernel = 1 + cos^2(theta)
      maximally helical (gamma=1): kernel = (1 - cos(theta))^2
    where cos(theta) = q_hat . (k - q)_hat = (k*mu - q) / |k - q|.
    """
    logk = np.log(ks)
    logP = np.log(np.maximum(P_arr, 1e-300))
    def P_int(q):
        lq = np.log(q)
        return np.where((lq >= logk[0]) & (lq <= logk[-1]),
                        np.exp(np.interp(lq, logk, logP)), 0.0)
    qs = np.geomspace(ks[0], ks[-1], 360)
    mus = np.linspace(-0.9999, 0.9999, 100)
    Q, MU = np.meshgrid(qs, mus, indexing='ij')
    QP = np.sqrt(np.maximum(k_eval**2 + Q**2 - 2.0 * k_eval * Q * MU, 1e-30))
    cos_th = np.clip((k_eval * MU - Q) / QP, -1.0, 1.0)
    kernel = (1.0 - cos_th)**2 if helical else (1.0 + cos_th**2)
    integrand = (kernel / QP**3) * P_int(Q) * P_int(QP)
    int_mu = np.trapezoid(integrand, mus, axis=1)
    return (k_eval**3 / 16.0) * np.trapezoid(int_mu / qs, qs)


def run_spectrum(mod, ks, gamma_pv=0.0, sample_Ns=None, rtol_pre=1e-10,
                 sigma_scale=1.0, run_post_rh=True, post_sample_idx=None):
    PB0, PB0_sud, PE_rh, W_errs, E_damps = [], [], [], [], []
    PB0_p, PB0_m = [], []
    samp_PB = {n: [] for n in (sample_Ns or [])}
    samp_PE = {n: [] for n in (sample_Ns or [])}
    samp_EB = {n: [] for n in (sample_Ns or [])}
    post_PE = {j: [] for j in (post_sample_idx or [])}
    for kM in ks:
        if gamma_pv == 0.0:
            r = mod.solve_mode(kM, 0.0, +1, sample_Ns, rtol_pre, sigma_scale,
                               run_post_rh=run_post_rh, post_sample_idx=post_sample_idx)
            pb0 = 2.0 * r['PB_final_1pol'] * mod.a_final_over_a0**4
            PB0.append(pb0); PB0_p.append(0.5 * pb0); PB0_m.append(0.5 * pb0)
            PB0_sud.append(2.0 * r['PB_sud_final_1pol'] * mod.a_final_over_a0**4)
            PE_rh.append(2.0 * r['PE_rh_1pol'])
            W_errs.append(abs(r['W_exit'] - 1.0))
            E_damps.append(math.sqrt(r['PE_final_1pol'] / r['PB_final_1pol']) if run_post_rh else 0.0)
            for n in (sample_Ns or []):
                pb, pe, _ = r['samples'].get(n, (0.0, 0.0, 0.0))
                samp_PB[n].append(2.0 * pb); samp_PE[n].append(2.0 * pe); samp_EB[n].append(0.0)
            for j in (post_sample_idx or []):
                post_PE[j].append(2.0 * r['post_PE'].get(j, 0.0))
        else:
            rp = mod.solve_mode(kM, gamma_pv, +1, sample_Ns, rtol_pre, sigma_scale,
                                run_post_rh=run_post_rh, post_sample_idx=post_sample_idx)
            rm = mod.solve_mode(kM, gamma_pv, -1, sample_Ns, rtol_pre, sigma_scale,
                                run_post_rh=run_post_rh, post_sample_idx=post_sample_idx)
            pbp = rp['PB_final_1pol'] * mod.a_final_over_a0**4
            pbm = rm['PB_final_1pol'] * mod.a_final_over_a0**4
            PB0.append(pbp + pbm); PB0_p.append(pbp); PB0_m.append(pbm)
            PB0_sud.append((rp['PB_sud_final_1pol'] + rm['PB_sud_final_1pol']) * mod.a_final_over_a0**4)
            PE_rh.append(rp['PE_rh_1pol'] + rm['PE_rh_1pol'])
            W_errs.append(max(abs(rp['W_exit'] - 1.0), abs(rm['W_exit'] - 1.0)))
            E_damps.append(math.sqrt((rp['PE_final_1pol'] + rm['PE_final_1pol']) / (rp['PB_final_1pol'] + rm['PB_final_1pol'])) if run_post_rh else 0.0)
            for n in (sample_Ns or []):
                pb1, pe1, eb1 = rp['samples'].get(n, (0.0, 0.0, 0.0))
                pb2, pe2, eb2 = rm['samples'].get(n, (0.0, 0.0, 0.0))
                samp_PB[n].append(pb1 + pb2); samp_PE[n].append(pe1 + pe2)
                samp_EB[n].append(eb1 - eb2)
            for j in (post_sample_idx or []):
                post_PE[j].append(rp['post_PE'].get(j, 0.0) + rm['post_PE'].get(j, 0.0))
    return dict(
        PB0=np.array(PB0), PB0_p=np.array(PB0_p), PB0_m=np.array(PB0_m),
        PB0_sud=np.array(PB0_sud), PE_rh=np.array(PE_rh),
        W_errs=np.array(W_errs), E_damps=np.array(E_damps),
        W_max=max(W_errs), E_damp_max=max(E_damps),
        samp_PB={n: np.array(v) for n, v in samp_PB.items()},
        samp_PE={n: np.array(v) for n, v in samp_PE.items()},
        samp_EB={n: np.array(v) for n, v in samp_EB.items()},
        post_PE={j: np.array(v) for j, v in post_PE.items()},
    )


def dense_schwinger_audit(mod, ks, res, Ns_pre, Ns_post_ew, post_idx):
    """
    Dense >= 400-point Schwinger audit across ALL three cosmic epochs:
      1. Pre-EWSB [N_IR, N_EW]: massless hypercharge fermions (sum Y_f^2 = 5) & minimal Higgs
      2. Post-EWSB Stage 3 (N_EW, N_RH]: flat-space electron Schwinger S(N), sig_S(N)/H(N)
      3. Post-RH (N_RH, N_FINAL]: flat-space electron Schwinger during conductivity turn-on
    """
    max_sigH_pre = 0.0; N_pre_w = 0.0; max_sigH_higgs = 0.0
    for Nv in Ns_pre:
        I_Y = math.exp(mod.I_Y_of_x(mod.x_sp(Nv)))
        Hv = mod.H_sp(Nv)
        E_rms = math.sqrt(max(np.trapezoid(res['samp_PE'][Nv] / ks, ks), 0.0))
        g_eff = G_Y / I_Y
        L_v = g_eff * E_rms / (Hv * Hv)
        sigH = (5.0 * g_eff * g_eff / (6.0 * math.pi**2)) * max(1.0, L_v / math.pi)
        sigH_h = (0.5 * g_eff * g_eff / (12.0 * math.pi**2)) * (1.0 / 0.2**2)
        if sigH > max_sigH_pre: max_sigH_pre = sigH; N_pre_w = Nv
        if sigH_h > max_sigH_higgs: max_sigH_higgs = sigH_h

    min_S_s3 = 1e99; N_s3_wS = 0.0; max_sigH_s3 = 0.0; N_s3_wsig = 0.0
    for Nv in Ns_post_ew:
        lnI, _, _ = mod.I_EM_and_derivs_at_N(Nv)
        I_em = math.exp(lnI)
        Hv = mod.H_sp(Nv)
        E_rms = math.sqrt(max(np.trapezoid(res['samp_PE'][Nv] / ks, ks), 1e-300))
        e_eff = E_EM / I_em
        Sv = math.pi * M_E**2 / (e_eff * E_rms)
        sigH = (e_eff**3 * E_rms / (6.0 * math.pi**3 * Hv * Hv)) * math.exp(-min(Sv, 700.0))
        if Sv < min_S_s3: min_S_s3 = Sv; N_s3_wS = Nv
        if sigH > max_sigH_s3: max_sigH_s3 = sigH; N_s3_wsig = Nv

    min_S_post = 1e99; dN_post_wS = 0.0; max_sigH_post = 0.0
    for j in post_idx:
        Nj = float(mod._mag_Nmid[j])
        Hj = float(mod._mag_H[j])
        lnI, _, _ = mod.I_EM_and_derivs_at_N(Nj)
        I_em = math.exp(lnI)
        E_rms = math.sqrt(max(np.trapezoid(res['post_PE'][j] / ks, ks), 1e-300))
        e_eff = E_EM / I_em
        Sv = math.pi * M_E**2 / (e_eff * E_rms)
        sigH = (e_eff**3 * E_rms / (6.0 * math.pi**3 * Hj * Hj)) * math.exp(-min(Sv, 700.0))
        if Sv < min_S_post: min_S_post = Sv; dN_post_wS = Nj - mod.N_RH
        if sigH > max_sigH_post: max_sigH_post = sigH

    return dict(
        n_total=len(Ns_pre) + len(Ns_post_ew) + len(post_idx),
        max_sigH_pre=max_sigH_pre, N_pre_w=N_pre_w, max_sigH_higgs=max_sigH_higgs,
        min_S_s3=min_S_s3, N_s3_wS=N_s3_wS, max_sigH_s3=max_sigH_s3, N_s3_wsig=N_s3_wsig,
        min_S_post=min_S_post, dN_post_wS=dN_post_wS, max_sigH_post=max_sigH_post,
        min_S_all=min(min_S_s3, min_S_post),
        max_sigH_all=max(max_sigH_pre, max_sigH_higgs, max_sigH_s3, max_sigH_post),
    )


def calibrate_p2_dense(mod, gamma_val, ks_cal, Ns_cal_ew, rtol_cal=1e-8):
    # Fast 2-mode pre-bracket (IR peak + UV peak) fixes p2 within ~0.02 in ~0.4s:
    ks_quick = np.array([max(mod.k_IR_Mpc * 3.0, 0.1), 5.0e4])
    Ns_quick = [mod.N_RH - 4.0, mod.N_RH - 1.5, mod.N_RH]
    lam_use = +1 if gamma_val == 0.0 else -1
    pol_fac = 2.0 if gamma_val == 0.0 else 1.0
    for _ in range(2):
        pe_max = 0.0
        for kM in ks_quick:
            r = mod.solve_mode(kM, gamma_val, lam_use, sample_Ns=Ns_quick, rtol_pre=1e-7, run_post_rh=False)
            for n in Ns_quick:
                I_em = math.exp(mod.I_EM_and_derivs_at_N(n)[0])
                pe_v = pol_fac * r['samples'].get(n, (0.0, 0.0, 0.0))[1]
                e_eff_E = (E_EM / I_em) * math.sqrt(max(pe_v, 1e-300))
                if e_eff_E > pe_max:
                    pe_max = e_eff_E
        S_q = math.pi * M_E**2 / max(pe_max, 1e-300)
        mod.p2 += math.log(S_q / mod.S_schw_min_target) / mod.N_2
        mod._update_U_anchor()

    # Full k-grid calibration against dense Stage-3 min S(N):
    last_PB0 = None
    last_min_S = 0.0
    for _ in range(2):
        PE_map = {n: [] for n in Ns_cal_ew}
        PB0_list = []
        for kM in ks_cal:
            r = mod.solve_mode(kM, gamma_val, lam_use, sample_Ns=Ns_cal_ew, rtol_pre=rtol_cal, run_post_rh=False)
            PB0_list.append(pol_fac * r['PB_sud_final_1pol'] * mod.a_final_over_a0**4)
            for n in Ns_cal_ew:
                PE_map[n].append(pol_fac * r['samples'].get(n, (0.0, 0.0, 0.0))[1])
        min_S = 1e99
        for Nv in Ns_cal_ew:
            I_em = math.exp(mod.I_EM_and_derivs_at_N(Nv)[0])
            E_rms = math.sqrt(max(np.trapezoid(np.array(PE_map[Nv]) / ks_cal, ks_cal), 1e-300))
            Sv = math.pi * M_E**2 / ((E_EM / I_em) * E_rms)
            if Sv < min_S:
                min_S = Sv
        last_PB0 = np.array(PB0_list)
        last_min_S = min_S
        if abs(min_S / mod.S_schw_min_target - 1.0) < 0.015:
            break
        mod.p2 += math.log(min_S / mod.S_schw_min_target) / mod.N_2
        mod._update_U_anchor()
    mod._solve_post_rh_boltzmann()
    return last_PB0, last_min_S


# ==============================================================================
# TEST 1: Analytical de Sitter Hankel (gamma=0) & Whittaker (gamma!=0) Benchmarks
# ==============================================================================
def run_test_1():
    print("=" * 78)
    print("TEST 1: ANALYTICAL DE SITTER HANKEL (gamma=0) & WHITTAKER (gamma!=0) BENCHMARKS")
    print("=" * 78)
    N0_a = -math.log(50.0); N1 = math.log(100.0); x0_a = math.exp(-N0_a)
    def y_hankel_exact(x):
        y = np.sqrt(0.5 * np.pi * x) * hankel1(2.5, x)
        dydx = np.sqrt(0.5 * np.pi * x) * (hankel1(1.5, x) - (2.0 / x) * hankel1(2.5, x))
        return y, -x * dydx
    def rhs_ds(N, st):
        yr, yi, dyr, dyi = st
        x = math.exp(-N)
        m2 = x * x - 6.0
        return [dyr, dyi, -dyr - m2 * yr, -dyi - m2 * yi]
    y0_ex, dy0_ex = y_hankel_exact(x0_a)
    sol_ex = solve_ivp(rhs_ds, [N0_a, N1], [y0_ex.real, y0_ex.imag, dy0_ex.real, dy0_ex.imag],
                       method='DOP853', rtol=1e-13, atol=1e-15)
    y_num = sol_ex.y[0, -1] + 1j * sol_ex.y[1, -1]
    dy_num = sol_ex.y[2, -1] + 1j * sol_ex.y[3, -1]
    x1 = math.exp(-N1)
    y_ex, _ = y_hankel_exact(x1)
    PB_num_H4 = (x1**4 / (2.0 * math.pi**2)) * abs(y_num)**2
    PB_ex_H4 = (x1**4 / (2.0 * math.pi**2)) * abs(y_ex)**2
    PE_num_H4 = (x1**2 / (2.0 * math.pi**2)) * abs(dy_num + 3.0 * y_num)**2
    PE_ex_asymp = (225.0 / (2.0 * math.pi**2)) / x1**2
    sol_w = solve_ivp(rhs_ds, [N0_a, 1.0], [y0_ex.real, y0_ex.imag, dy0_ex.real, dy0_ex.imag],
                      method='DOP853', rtol=1e-13, atol=1e-15)
    W_ds = (sol_w.y[1, -1] * sol_w.y[2, -1] - sol_w.y[0, -1] * sol_w.y[3, -1]) / math.exp(-1.0)
    sol_bd = solve_ivp(rhs_ds, [-math.log(200.0), N1], [1.0, 0.0, 0.0, -200.0],
                       method='DOP853', rtol=1e-12, atol=1e-14)
    PB_bd_H4 = (x1**4 / (2.0 * math.pi**2)) * (sol_bd.y[0, -1]**2 + sol_bd.y[1, -1]**2)

    err_B = abs(PB_num_H4 / PB_ex_H4 - 1.0)
    err_BD = abs(PB_bd_H4 / PB_ex_H4 - 1.0)
    err_E = abs(PE_num_H4 / PE_ex_asymp - 1.0)
    err_W = abs(W_ds - 1.0)
    print(f"  [Hankel p=3, exact IC, x=0.01] P_B/H^4 num={PB_num_H4:.10f}, exact={PB_ex_H4:.10f}, rel_err={err_B:.2e}")
    print(f"  [Hankel p=3, bare BD x0=200]   P_B/H^4 num={PB_bd_H4:.8f}, exact={PB_ex_H4:.8f}, rel_err={err_BD:.2e}")
    print(f"  [Hankel p=3, x=0.01]           P_E/H^4 num={PE_num_H4:.2f}, asymp={PE_ex_asymp:.2f}, rel_err={err_E:.2e}")
    print(f"  [Hankel p=3, x=e^-1]           Wronskian |W - 1| = {err_W:.2e}")
    assert err_B < 1e-12 and err_BD < 1e-4 and err_E < 1e-4 and err_W < 1e-12

    xi_test = 2.0
    N0_h, N1_h = -math.log(500.0), math.log(1e4)
    x0_h = math.exp(-N0_h)
    w0 = math.sqrt(1.0 - 2.0 * xi_test / x0_h - 6.0 / x0_h**2)
    def rhs_hel(N, st):
        yr, yi, dyr, dyi = st
        x = math.exp(-N)
        m2 = x * x - 2.0 * xi_test * x - 6.0
        return [dyr, dyi, -dyr - m2 * yr, -dyi - m2 * yi]
    sol_h = solve_ivp(rhs_hel, [N0_h, N1_h], [1.0 / math.sqrt(w0), 0.0, 0.0, -x0_h * math.sqrt(w0)],
                      method='DOP853', rtol=1e-12, atol=1e-14)
    y_h = sol_h.y[0, -1] + 1j * sol_h.y[1, -1]
    y_ex_h, _ = y_hankel_exact(math.exp(-N1_h))
    enh_num = abs(y_h)**2 / abs(y_ex_h)**2
    enh_exact = math.exp(math.pi * xi_test) * (4.0 * math.sinh(math.pi * xi_test) / (
        math.pi * xi_test * (1.0 + xi_test**2) * (4.0 + xi_test**2)))
    err_hel = abs(enh_num / enh_exact - 1.0)
    print(f"  [Whittaker p=3, xi=2.0, x=1e-4] Enhancement num={enh_num:.6f}, exact={enh_exact:.6f}, rel_err={err_hel:.2e}")
    assert err_hel < 1e-3


# ==============================================================================
# MAIN VERIFICATION SUITE
# ==============================================================================
if __name__ == "__main__":
    run_test_1()

    print("\n" + "=" * 78)
    print("TEST 2: CONTINUOUS FLRW + TRACKER ODE, C^infty SMOOTHNESS & PARTICLE PHYSICS")
    print("=" * 78)
    m = QuintessentialTrackerMagnetogenesis(
        H_piv=2.5e10, T_RH=6.6e-3, m_chi=0.24, m_S0=0.10,
        beta=0.086, n_exp=600, alpha=30.0,
        k_IR_Mpc=0.03, k_1_Mpc=40.0, p_kin=1.10, p3=1.25, u_rh=0.50, w_S=0.02,
        Gamma_chi_over_H=10.0, Gamma_S_over_H=100.0, S_schw_min_target=135.0
    )

    # Calibrate p2 on FULL 9-decade k-range against Stage-3 min S(N) = 125.0 (then audited on 450 pts!):
    ks_cal = np.geomspace(1e-3, 1e6, 17)
    Ns_cal_ew = list(np.linspace(m.N_EW + 0.05, m.N_RH, 70))
    calibrate_p2_dense(m, 0.0, ks_cal, Ns_cal_ew)

    # Smoothness audit of closed-form I_Y(phi) across N = 0 (left vs right limits at +/-1e-11):
    _, dlnI_m, d2lnI_m = m.I_EM_and_derivs_at_N(-1e-11)
    _, dlnI_p, d2lnI_p = m.I_EM_and_derivs_at_N(+1e-11)
    kink_d1 = abs(dlnI_p - dlnI_m) / max(abs(dlnI_p), 1e-12)
    kink_d2 = abs(d2lnI_p - d2lnI_m) / max(abs(d2lnI_p), 1e-12)
    I_Y_start = math.exp(m.I_Y_of_x(m.x_sp(m.N_IR - 2.0)))
    I_Y_1 = math.exp(m.I_Y_of_x(m.x_sp(m.N_1)))
    I_Y_end = math.exp(m.I_Y_of_x(m.x_sp(0.0)))
    I_Y_ew = math.exp(m.I_Y_of_x(m.x_sp(m.N_EW)))
    I_EM_ew = math.exp(m.I_EM_and_derivs_at_N(m.N_EW)[0])
    I_EM_fin = math.exp(m.I_EM_and_derivs_at_N(m.N_FINAL)[0])
    ewsb_discont = 0.5 * TAN2_TW / (I_Y_ew**2)

    print(f"  Continuous Coupled FLRW + Tracker + Curvaton ODE (N in [-65, {m.N_FINAL:.2f}]):")
    print(f"    Max Friedmann residual (pre-RH / post-RH): {m.max_friedmann_res:.2e} / {m.max_friedmann_post_res:.2e}")
    print(f"    Max Raychaudhuri |dlnH/dN + eps_H|:        {m.max_raychaudhuri_res:.2e}")
    print(f"    Min d(phi/M_Pl)/dN across ALL N:           {m.min_dphi_dN:.5f} (> 0, strictly monotone!)")
    print(f"    C^infty smoothness at N=0 (+/-1e-11):      rel jump dlnI/dN = {kink_d1:.2e}, d2lnI/dN2 = {kink_d2:.2e}")
    print(f"    Key epochs: N_IR={m.N_IR:.2f}, N_piv={m.N_pivot:.2f}, N_1={m.N_1:.2f}, N_EW={m.N_EW:.2f}, N_osc={m.N_osc:.2f}, N_dom={m.N_dom:.2f}, N_RH={m.N_RH:.2f}, N_FIN={m.N_FINAL:.2f}")
    print(f"    Inflation & Curvaton: H_piv={m.H_piv:.2e} GeV, H_end={m.H_end:.3e} GeV, V0^(1/4)={m.V0**0.25:.4e} GeV, rho_tr^(1/4)={m.rho_tr**0.25:.4e} GeV, chi_*={m.chi_star:.4e} GeV")
    print(f"    Field anchors (phi/M_Pl): x_IR={m.x_IR:.4f}, x_1={m.x_1:.4f}, x_end={m.x_end:.4f}, x_dom={m.x_dom:.4f}, x_tr={m.x_tr:.4f}, x_sw={m.x_sw:.4f}, x_RH={m.x_RH:.4f}")
    print(f"    Observables: n_s={m.n_s:.5f} (eps_piv={m.eps_pivot:.5f}), alpha_s={m.alpha_s:+.5f}, r={m.r_tensor:.2e}, f_NL^curv={m.f_NL_curv:.3f}, r_dec={m.r_dec:.5f}")
    print(f"    Reheating: T_RH={m.T_RH*1e3:.2f} MeV, T_max={m.T_max_sm*1e3:.2f} MeV (> 4.0 MeV BBN!), rho_chi/rho_SM(4 MeV)={m.rho_chi_frac_4MeV:.2e}, T_fin={m.T_final*1e3:.3f} MeV")
    print(f"    Conductivity turn-on (NO +1e-9 floor): sigma/H = 1 at dN={m.dN_sig_eq_H:.3e} (T={m.T_sig_eq_H*1e6:.2f} keV)")
    print(f"  Particle Physics, Dark Radiation, Collider & Fifth-Force Bounds:")
    print(f"    Delta_Neff(BBN): phi_tracker={m.Delta_Neff_phi:.4f} (CMB={m.Delta_Neff_phi_CMB:.4f}, Om_phi_MD={m.Omega_phi_MD:.5f}), S_th={m.Delta_Neff_S_th:.2e}, S_rel={m.Delta_Neff_S_relic:.2e}, GW={m.Delta_Neff_GW:.2e} => TOTAL={m.Delta_Neff_tot:.4f} (<< 0.28)")
    print(f"    Heavy portal/curvaton: m_chi={m.m_chi*1e3:.1f} MeV, m_S0={m.m_S0*1e3:.1f} MeV (m_S0/T_max={m.m_S0/m.T_max_sm:.1f}), mu_chiS={m.mu_chiS:.3e} GeV, Lambda_gamma={m.Lambda_gamma:.3e} GeV")
    print(f"    EFT & Collider: M_cut={m.M_cut:.3e} GeV, Lambda_{{g,phi}}(RH)={m.Lambda_gphi_rh:.3e} GeV, Lambda_{{g,phi}}(today)={m.Lambda_gphi_today:.3e} GeV")
    print(f"    phi thermalization @ T_max: Gamma(gg->phiphi)/H={m.Gamma_gg_phiphi_over_H:.2e}, Gamma(ge->phie)/H={m.Gamma_ge_phie_over_H:.2e}")
    print(f"    LEP Z-decay: BR(Z->gamma phi)={m.BR_Z_gamma_phi:.2e}, BR(Z->gamma S)={m.BR_Z_gamma_S:.2e} (<< 1e-6)")
    print(f"    Today: I_Y^2-1={m.I_Y2_minus_1_today:.2e}, fifth-force d_e={m.d_e_today:.2e} (<< 1e-5), |dot_alpha/alpha|={m.dot_alpha_over_alpha_yr:.2e} yr^-1 (<< 1e-17)")
    print(f"    Kinetic coupling: p1={m.p1:.5f}, p2={m.p2:.5f}, p_kin={m.p_kin:.2f}, p3={m.p3:.2f}")
    print(f"    I_Y: N_IR-2={I_Y_start:.2e}, N_1={I_Y_1:.2e}, N=0={I_Y_end:.2e}, N_EW={I_Y_ew:.2e}, N_RH={m.I_Y_rh:.4f}; I_EM(N_RH)={m.I_EM_rh:.4f}, I_EM(N_FIN)={I_EM_fin:.7f}")
    print(f"    EWSB matching: 1 - cos(theta_W^eff(N_EW)) = {ewsb_discont:.2e}")

    assert m.max_friedmann_res < 1e-13 and m.max_friedmann_post_res < 1e-13
    assert m.max_raychaudhuri_res < 1e-7
    assert m.min_dphi_dN > 1e-3
    assert kink_d1 < 1e-9 and kink_d2 < 1e-8
    assert m.T_max_sm > 5.0e-3 and m.Delta_Neff_tot < 0.10
    assert m.M_cut > 1e16 and m.BR_Z_gamma_phi < 1e-50 and m.BR_Z_gamma_S < 1e-10
    assert m.Gamma_gg_phiphi_over_H < 1e-40 and m.Gamma_ge_phie_over_H < 1e-15
    assert m.d_e_today < 1e-20 and m.dot_alpha_over_alpha_yr < 1e-30
    assert I_EM_fin - 1.0 < 1e-5 and ewsb_discont < 1e-24
    assert 0.960 < m.n_s < 0.970 and m.r_tensor < 0.036 and abs(m.f_NL_curv) < 5.0

    # ==========================================================================
    # TEST 3: Primary Non-Helical Benchmark (gamma=0, 37 modes, 450-pt Schwinger)
    # ==========================================================================
    print("\n" + "=" * 78)
    print("TEST 3: PRIMARY NON-HELICAL BENCHMARK (gamma=0, 37 MODES, 450-PT SCHWINGER)")
    print("=" * 78)
    k_grid = np.geomspace(1e-3, 1e6, 37)
    Ns_pre = list(np.linspace(m.N_IR, m.N_EW, 100))
    Ns_post_ew = list(np.linspace(m.N_EW + 0.05, m.N_RH, 300))
    Ns_audit = sorted(set(Ns_pre + Ns_post_ew + [m.N_1, 0.0, m.N_EW, m.N_dom, m.N_RH]))
    post_idx = list(np.linspace(0, len(m._mag_h) - 1, 50, dtype=int))

    t1 = time.time()
    res = run_spectrum(m, k_grid, gamma_pv=0.0, sample_Ns=Ns_audit, post_sample_idx=post_idx)
    print(f"  [37-mode ODE across 9 decades of k + 450-pt dense audit solved in {time.time()-t1:.2f}s]")

    print(f"\n  {'k [Mpc^-1]':>11s} {'|W-1|':>10s} {'sqrt(PB0) [G]':>14s} {'sqrt(PE_rh)[GeV^2]':>19s} {'E_fin/B_fin':>12s}")
    for idx in range(0, len(k_grid), 3):
        print(f"  {k_grid[idx]:11.3e} {res['W_errs'][idx]:10.2e} {math.sqrt(res['PB0'][idx])/GAUSS_TO_GEV2:14.4e} "
              f"{math.sqrt(res['PE_rh'][idx]):19.4e} {res['E_damps'][idx]:12.2e}")

    sw0 = dense_schwinger_audit(m, k_grid, res, Ns_pre, Ns_post_ew, post_idx)
    B_rms_1Mpc = math.sqrt(np.trapezoid(res['PB0'] * np.exp(-k_grid**2) / k_grid, k_grid)) / GAUSS_TO_GEV2
    B_rms_1Mpc_sud = math.sqrt(np.trapezoid(res['PB0_sud'] * np.exp(-k_grid**2) / k_grid, k_grid)) / GAUSS_TO_GEV2
    B_1Mpc_pt = math.sqrt(float(np.interp(1.0, k_grid, res['PB0']))) / GAUSS_TO_GEV2
    E_damp_1Mpc = float(np.interp(1.0, k_grid, res['E_damps']))
    B_rms_1Mpc_univ = B_rms_1Mpc * COS_TW

    mask_plat = (k_grid >= 0.2) & (k_grid <= 20.0)
    poly_plat = np.polyfit(np.log(k_grid[mask_plat]), np.log(res['PB0'][mask_plat]), 2)
    alpha_B, n_B = 2.0 * poly_plat[0], poly_plat[1]

    f_BRs = {}
    for nm, Nv in [("N_1", m.N_1), ("N=0", 0.0), ("N_EW", m.N_EW), ("N_dom", m.N_dom), ("N_RH", m.N_RH)]:
        Hv = m.H_sp(Nv)
        rem = 0.5 * np.trapezoid((res['samp_PE'][Nv] + res['samp_PB'][Nv]) / k_grid, k_grid)
        f_BRs[nm] = rem / (3.0 * M_PL**2 * Hv**2)

    H_1 = m.H_sp(m.N_1); eps_1 = m.eps_sp(m.N_1)
    P_drho_cmb_inf = compute_1loop_drho(0.05, k_grid, res['samp_PE'][m.N_1], helical=False)
    P_drho_1mpc_inf = compute_1loop_drho(1.0, k_grid, res['samp_PE'][m.N_1], helical=False)
    N_eff_int = 0.5 + 1.0 / (2.0 * (2.0 - m.p2))
    denom_zeta = 1.5 * eps_1 * M_PL**2 * H_1**2
    Pz_cmb_undil = (N_eff_int**2) * P_drho_cmb_inf / denom_zeta**2
    Pz_1mpc_undil = (N_eff_int**2) * P_drho_1mpc_inf / denom_zeta**2
    Pz_cmb_dil = ((1.0 - m.r_dec)**2) * Pz_cmb_undil
    fNL_inf_undil = (P_ZETA_OBS**(-0.5)) * (Pz_cmb_undil / P_ZETA_OBS)**1.5
    fNL_inf_dil = (P_ZETA_OBS**(-0.5)) * (Pz_cmb_dil / P_ZETA_OBS)**1.5

    P_drho_cmb_rh = compute_1loop_drho(0.05, k_grid, res['PE_rh'], helical=False)
    P_drho_1mpc_rh = compute_1loop_drho(1.0, k_grid, res['PE_rh'], helical=False)
    # Late-time curvaton-MD transfer (rho_E / rho_chi ~ a^(2*p3 - 1) during Stage 3):
    tf_late = (1.0 / 3.0) * (1.0 + 1.0 / (2.0 * m.p3 + 2.0))
    Pz_cmb_late = (tf_late**2) * P_drho_cmb_rh / (m.rho_rh_nom**2)
    Pz_1mpc_late = (tf_late**2) * P_drho_1mpc_rh / (m.rho_rh_nom**2)
    fNL_late = (P_ZETA_OBS**(-0.5)) * (Pz_cmb_late / P_ZETA_OBS)**1.5

    rho_B0_tot = 0.5 * np.trapezoid(res['PB0'] / k_grid, k_grid)
    B_tot_preMHD_G = math.sqrt(2.0 * rho_B0_tot) / GAUSS_TO_GEV2
    Omega_B_gamma_UV = (B_tot_preMHD_G / B_CMB_G)**2
    # Fixed MINOR-2: exact v_A = sqrt(3/2) * B / B_CMB (since rho_gamma = B_CMB^2 / 2 => B^2 / ((4/3) rho_gamma) = (3/2) (B/B_CMB)^2):
    v_A_1Mpc = math.sqrt(1.5) * B_rms_1Mpc / B_CMB_G
    lambda_eddy_Mpc = v_A_1Mpc * 280.0
    lambda_Alfven_Mpc = v_A_1Mpc * 10.0
    lam_phys_rh = m.a_rh_over_a0 / MPC_INV
    sig_rh_GeV = m.T_RH / (E_EM**2 * math.log(1.0 / E_EM))
    Rm_rh = v_A_1Mpc * lam_phys_rh * sig_rh_GeV
    lambda_ohm_Mpc = math.sqrt(1.0 / (m.H_rh_nom * sig_rh_GeV)) * (MPC_INV / m.a_rh_over_a0)
    B_naive_aend_G = math.sqrt(float(np.interp(1.0, k_grid, res['samp_PB'][0.0]))) * (m.a_end_over_a0**2) / GAUSS_TO_GEV2
    k_rh_Mpc = (m.a_rh_over_a0 * m.H_rh_nom) / MPC_INV

    print(f"\n  Spectrum & Reheating (gamma=0):")
    print(f"    Max Wronskian error |W - 1| = {res['W_max']:.2e}, k_RH = {k_rh_Mpc:.3e} Mpc^-1")
    print(f"    Post-RH ohmic freezing: E_fin/B_fin(1 Mpc^-1) = {E_damp_1Mpc:.2e}, max = {res['E_damp_max']:.2e}")
    print(f"    Scale-invariant band [0.2, 20] Mpc^-1: n_B = {n_B:+.5f}, alpha_B = {alpha_B:+.5f}")
    print(f"    sqrt(P_B(1 Mpc^-1)) TODAY = {B_1Mpc_pt:.4e} G")
    print(f"    Smoothed B_0(1 Mpc) TODAY (continuous finite-sigma RH) = {B_rms_1Mpc:.4e} G  [TARGET >= 1e-16 G]")
    print(f"    Smoothed B_0(1 Mpc) TODAY (sudden freezing at a_RH)    = {B_rms_1Mpc_sud:.4e} G (true ratio={B_rms_1Mpc/B_rms_1Mpc_sud:.6f})")
    print(f"    Equal-SU(2)xU(1) I^2(Y^2+W^2) projection (cos th_W)    = {B_rms_1Mpc_univ:.4e} G")
    print(f"    Naive sudden reheating at a_end (no Stage-3 Faraday)   = {B_naive_aend_G:.3e} G (Faraday boost={B_1Mpc_pt/B_naive_aend_G:.2e}x)")
    print(f"  Dense {sw0['n_total']}-Point Schwinger Audit Across ALL Epochs [N_IR, N_FINAL]:")
    print(f"    Pre-EWSB (100 pts):  max sig_f/H = {sw0['max_sigH_pre']:.2e} (@ N={sw0['N_pre_w']:.2f}), min-Higgs = {sw0['max_sigH_higgs']:.2e}")
    print(f"    Stage 3  (300 pts):  min S(N) = {sw0['min_S_s3']:.2f} (@ N={sw0['N_s3_wS']:.2f}), max sig_S/H = {sw0['max_sigH_s3']:.2e} (@ N={sw0['N_s3_wsig']:.2f})")
    print(f"    Post-RH  ( 50 pts):  min S(N) = {sw0['min_S_post']:.2f} (@ dN={sw0['dN_post_wS']:.2e}), max sig_S/H = {sw0['max_sigH_post']:.2e}")
    # Ultra-UV high-k Schwinger audit (k = 1e7, 1e8, 1e10, 1e12 Mpc^-1 up to horizon re-entry + 1.5 e-folds):
    uv_max_sigH = 0.0
    uv_summary = []
    for k_uv in [1e7, 1e8, 1e10, 1e12]:
        k_ode_u = (k_uv * MPC_INV) / m.a_end_over_a0
        N_ex_u = m._find_N_exit(k_uv)
        N_st_u = N_ex_u - math.log(30.0)
        x_st_u = k_ode_u / (math.exp(N_st_u) * m.H_sp(N_st_u))
        N_re_u = m.N_RH
        for Nt in np.linspace(0.1, m.N_RH, 400):
            if k_ode_u / (math.exp(Nt) * m.H_sp(Nt)) >= 1.0:
                N_re_u = min(float(Nt) + 1.5, m.N_RH)
                break
        def rhs_uv(N, st, ko=k_ode_u):
            yr, yi, dyr, dyi = st
            H = m.H_sp(N); eps_H = m.eps_sp(N)
            _, dlnI, d2lnI = m.I_EM_and_derivs_at_N(N)
            xv = ko / (math.exp(N) * H)
            damp = 1.0 - eps_H
            m2 = xv * xv - (d2lnI + dlnI * dlnI + damp * dlnI)
            return [dyr, dyi, -damp * dyr - m2 * yr, -damp * dyi - m2 * yi]
        sol_u = solve_ivp(rhs_uv, [N_st_u, N_re_u], [1.0, 0.0, 0.0, -x_st_u], method='DOP853',
                          rtol=1e-8, atol=1e-11, max_step=0.2, dense_output=True)
        assert sol_u.success
        Ns_u = np.linspace(max(m.N_EW + 0.05, N_st_u), N_re_u, 120)
        msig_u = 0.0; minS_u = 1e99
        for Nv in Ns_u:
            _, pe_u, _ = m._fields_from_y(k_ode_u, Nv, sol_u.sol(Nv))
            I_em = math.exp(m.I_EM_and_derivs_at_N(Nv)[0])
            Hv = m.H_sp(Nv)
            Ek = math.sqrt(max(2.0 * pe_u, 1e-300))
            e_eff = E_EM / I_em
            Su = math.pi * M_E**2 / (e_eff * Ek)
            sigH_u = (e_eff**3 * Ek / (6.0 * math.pi**3 * Hv * Hv)) * math.exp(-min(Su, 700.0))
            if Su < minS_u: minS_u = Su
            if sigH_u > msig_u: msig_u = sigH_u
        uv_max_sigH = max(uv_max_sigH, msig_u)
        uv_summary.append(f"k={k_uv:.0e}: sig/H<={msig_u:.1e}")
    print(f"    Ultra-UV re-entry audit (MD exp 6-p2-4p3={6-m.p2-4*m.p3:+.3f}): " + ", ".join(uv_summary))
    assert uv_max_sigH < 1e-12
    print(f"  Backreaction, 1-Loop Perturbations & Plasma/MHD:")
    print(f"    f_BR: " + ", ".join(f"{k}={v:.2e}" for k, v in f_BRs.items()))
    print(f"    1-loop P_zeta^EM/P_zeta [N_1 undil]:  k=0.05 -> {Pz_cmb_undil/P_ZETA_OBS:.3e} (f_NL={fNL_inf_undil:.3e}); k=1.0 -> {Pz_1mpc_undil/P_ZETA_OBS:.3e}")
    print(f"    1-loop P_zeta^EM/P_zeta [N_1 dil]:    k=0.05 -> {Pz_cmb_dil/P_ZETA_OBS:.3e} (f_NL={fNL_inf_dil:.3e})")
    print(f"    1-loop P_zeta^EM/P_zeta [N_RH late]:  k=0.05 -> {Pz_cmb_late/P_ZETA_OBS:.3e} (f_NL={fNL_late:.3e}); k=1.0 -> {Pz_1mpc_late/P_ZETA_OBS:.3e}")
    print(f"    MHD @ 1 Mpc: v_A={v_A_1Mpc:.2e}, lam_eddy={lambda_eddy_Mpc:.2e} Mpc, lam_Alfven={lambda_Alfven_Mpc:.2e} Mpc, Rm(RH)={Rm_rh:.2e}, lam_ohm={lambda_ohm_Mpc:.2e} Mpc")
    print(f"    UV-tail pre-MHD B_tot={B_tot_preMHD_G:.3e} G => rho_B/rho_gamma={Omega_B_gamma_UV:.3e} (<< 9e-5)")

    assert res['W_max'] < 1e-10
    assert E_damp_1Mpc < 1e-15 and res['E_damp_max'] < 1e-14
    assert B_rms_1Mpc >= 3.0e-16 and B_rms_1Mpc_univ >= 2.5e-16
    assert abs(n_B) < 0.02
    assert max(f_BRs.values()) < 1e-6
    assert sw0['min_S_all'] >= 115.0 and sw0['max_sigH_all'] < 1e-15
    assert Pz_cmb_undil / P_ZETA_OBS < 1e-6 and abs(fNL_inf_undil) < 1e-6
    assert Pz_cmb_late / P_ZETA_OBS < 1e-6 and abs(fNL_late) < 1e-6
    assert lambda_eddy_Mpc < 1e-5 and lambda_Alfven_Mpc < 1e-5 and Rm_rh > 1e10 and Omega_B_gamma_UV < 1e-7

    # ==========================================================================
    # TEST 4: Uncompensated Integer p1 = 3.000 Slow-Roll Tilt Comparison
    # ==========================================================================
    print("\n" + "=" * 78)
    print("TEST 4: UNCOMPENSATED INTEGER p1 = 3.000 BENCHMARK (NATURAL SLOW-ROLL TILT)")
    print("=" * 78)
    m_int = QuintessentialTrackerMagnetogenesis(
        H_piv=2.5e10, T_RH=6.6e-3, m_chi=0.24, m_S0=0.10,
        beta=0.086, n_exp=600, alpha=30.0,
        k_IR_Mpc=0.03, k_1_Mpc=40.0, p1=3.0, p_kin=1.10, p3=1.25, u_rh=0.50, w_S=0.02,
        Gamma_chi_over_H=10.0, Gamma_S_over_H=100.0, S_schw_min_target=135.0
    )
    calibrate_p2_dense(m_int, 0.0, ks_cal, Ns_cal_ew)
    ks_med = np.geomspace(1e-3, 1e6, 19)
    res_int = run_spectrum(m_int, ks_med, 0.0, run_post_rh=True)
    B_int_1Mpc = math.sqrt(np.trapezoid(res_int['PB0'] * np.exp(-ks_med**2) / ks_med, ks_med)) / GAUSS_TO_GEV2
    mp_i = (ks_med >= 0.2) & (ks_med <= 20.0)
    n_B_int = np.polyfit(np.log(ks_med[mp_i]), np.log(res_int['PB0'][mp_i]), 1)[0]
    print(f"  p1 = 3.000 (p2={m_int.p2:.5f}): n_B = {n_B_int:+.5f}, B_0(1 Mpc) = {B_int_1Mpc:.4e} G")
    assert B_int_1Mpc > 2.5e-16 and abs(n_B_int) < 0.20

    # ==========================================================================
    # TEST 5: Finite-Conductivity Reheating Sensitivity & Radau Cross-Check
    # ==========================================================================
    print("\n" + "=" * 78)
    print("TEST 5: FINITE-CONDUCTIVITY REHEATING SENSITIVITY & RADAU CROSS-CHECK")
    print("=" * 78)
    print(f"  {'Gamma_chi/H':>11s} {'Gamma_S/H':>10s} {'sigma_scale':>11s} {'B0_cont/B0_sud':>15s} {'E_fin/B_fin':>13s} {'I_EM(N_FIN)':>12s}")
    for gc, gs, sc in [(10.0, 100.0, 1.0), (2.0, 10.0, 1.0), (0.5, 2.0, 1.0), (0.5, 2.0, 1e-16)]:
        mt = QuintessentialTrackerMagnetogenesis(
            H_piv=2.5e10, T_RH=6.6e-3, m_chi=0.24, m_S0=0.10,
            beta=0.086, n_exp=600, alpha=30.0,
            k_IR_Mpc=0.03, k_1_Mpc=40.0, p1=m.p1, p_kin=1.10, p3=1.25, u_rh=0.50, w_S=0.02,
            Gamma_chi_over_H=gc, Gamma_S_over_H=gs, p2_override=m.p2
        )
        rt = mt.solve_mode(1.0, 0.0, +1, sigma_scale=sc)
        rat = math.sqrt(rt['PB_final_1pol'] / rt['PB_sud_final_1pol'])
        ef = math.sqrt(rt['PE_final_1pol'] / rt['PB_final_1pol'])
        print(f"  {gc:11.2f} {gs:10.2f} {sc:11.1e} {rat:15.6f} {ef:13.2e} {rt['I_f']:12.7f}")
        assert rat >= 1.0 and rt['I_f'] - 1.0 < 1e-5

    r_mag0 = m.solve_mode(1.0, 0.0, +1, sigma_scale=1.0, post_method='magnus')
    r_rad0 = m.solve_mode(1.0, 0.0, +1, sigma_scale=1.0, post_method='radau')
    diff_0 = abs(math.sqrt(r_mag0['PB_final_1pol'] / r_rad0['PB_final_1pol']) - 1.0)
    r_mag1 = m.solve_mode(1.0, 1.0, -1, sigma_scale=1.0, post_method='magnus')
    r_rad1 = m.solve_mode(1.0, 1.0, -1, sigma_scale=1.0, post_method='radau')
    diff_1 = abs(math.sqrt(r_mag1['PB_final_1pol'] / r_rad1['PB_final_1pol']) - 1.0)
    print(f"  [Magnus 2x2 vs scipy Radau at k=1 Mpc^-1]: gamma=0 rel_diff={diff_0:.2e}, gamma=1 (helical) rel_diff={diff_1:.2e}")
    assert diff_0 < 1e-7 and diff_1 < 1e-7

    # ==========================================================================
    # TEST 6: Full Maximally Helical Branch (gamma=1.0) Audit & Baryon Isocurvature
    # ==========================================================================
    print("\n" + "=" * 78)
    print("TEST 6: FULL HELICAL BRANCH AUDIT (gamma=1.0, ALL 7 CONSTRAINTS + BARYON ISO)")
    print("=" * 78)
    m_hel = QuintessentialTrackerMagnetogenesis(
        H_piv=2.5e10, T_RH=6.6e-3, m_chi=0.24, m_S0=0.10,
        beta=0.086, n_exp=600, alpha=30.0,
        k_IR_Mpc=0.03, k_1_Mpc=40.0, p1=m.p1, p_kin=1.10, p3=1.25, u_rh=0.50, w_S=0.02,
        Gamma_chi_over_H=10.0, Gamma_S_over_H=100.0, S_schw_min_target=135.0
    )
    calibrate_p2_dense(m_hel, 1.0, ks_cal, Ns_cal_ew)
    k_hel = np.geomspace(1e-3, 1e6, 25)
    t_h = time.time()
    res_hel = run_spectrum(m_hel, k_hel, gamma_pv=1.0, sample_Ns=Ns_audit, post_sample_idx=post_idx)
    print(f"  [25-mode helical ODE (both polarizations) + 450-pt audit solved in {time.time()-t_h:.2f}s]")

    sw1 = dense_schwinger_audit(m_hel, k_hel, res_hel, Ns_pre, Ns_post_ew, post_idx)
    B_hel_1Mpc = math.sqrt(np.trapezoid(res_hel['PB0'] * np.exp(-k_hel**2) / k_hel, k_hel)) / GAUSS_TO_GEV2
    B_hel_1Mpc_sud = math.sqrt(np.trapezoid(res_hel['PB0_sud'] * np.exp(-k_hel**2) / k_hel, k_hel)) / GAUSS_TO_GEV2
    pb_p_1 = float(np.interp(1.0, k_hel, res_hel['PB0_p']))
    pb_m_1 = float(np.interp(1.0, k_hel, res_hel['PB0_m']))
    f_hel = abs(pb_p_1 - pb_m_1) / (pb_p_1 + pb_m_1)
    mp_h = (k_hel >= 0.2) & (k_hel <= 20.0)
    n_B_hel = np.polyfit(np.log(k_hel[mp_h]), np.log(res_hel['PB0'][mp_h]), 1)[0]

    f_BR_h = {}
    for nm, Nv in [("N_1", m_hel.N_1), ("N=0", 0.0), ("N_EW", m_hel.N_EW), ("N_dom", m_hel.N_dom), ("N_RH", m_hel.N_RH)]:
        Hv = m_hel.H_sp(Nv)
        rem = 0.5 * np.trapezoid((res_hel['samp_PE'][Nv] + res_hel['samp_PB'][Nv]) / k_hel, k_hel)
        f_BR_h[nm] = rem / (3.0 * M_PL**2 * Hv**2)

    # Helical 1-loop curvature perturbations using exact single-helicity (1 - cos theta)^2 kernel!
    P_drho_1_h = compute_1loop_drho(0.05, k_hel, res_hel['samp_PE'][m_hel.N_1], helical=True)
    N_eff_h = 0.5 + 1.0 / (2.0 * (2.0 - m_hel.p2))
    Pz_undil_h = (N_eff_h**2) * P_drho_1_h / denom_zeta**2
    Pz_dil_h = ((1.0 - m_hel.r_dec)**2) * Pz_undil_h
    fNL_undil_h = (P_ZETA_OBS**(-0.5)) * (Pz_undil_h / P_ZETA_OBS)**1.5
    fNL_dil_h = (P_ZETA_OBS**(-0.5)) * (Pz_dil_h / P_ZETA_OBS)**1.5

    P_drho_rh_h = compute_1loop_drho(0.05, k_hel, res_hel['PE_rh'], helical=True)
    Pz_late_h = (tf_late**2) * P_drho_rh_h / (m_hel.rho_rh_nom**2)
    fNL_late_h = (P_ZETA_OBS**(-0.5)) * (Pz_late_h / P_ZETA_OBS)**1.5

    Om_B_UV_h = (math.sqrt(np.trapezoid(res_hel['PB0'] / k_hel, k_hel)) / GAUSS_TO_GEV2 / B_CMB_G)**2

    # Baryon isocurvature with exact SM chiral anomaly prefactor 3 g'^2 / (8 pi^2) E_Y . B_Y (fixed MINOR-3!):
    I_Y_ew_h = math.exp(m_hel.I_Y_of_x(m_hel.x_sp(m_hel.N_EW)))
    H_ew_h = m_hel.H_sp(m_hel.N_EW)
    EB_ew = abs(np.trapezoid(res_hel['samp_EB'][m_hel.N_EW] / k_hel, k_hel))
    nB_ew = (3.0 * (G_Y / I_Y_ew_h)**2 / (8.0 * math.pi**2)) * EB_ew / H_ew_h
    s_RH = (2.0 * math.pi**2 / 45.0) * G_STAR_RH * m_hel.T_RH**3
    eta_B_preEW = nB_ew * math.exp(-3.0 * (m_hel.N_RH - m_hel.N_EW)) / s_RH
    beta_iso_lowTRH = ((0.049 / 0.315)**2) * (eta_B_preEW / ETA_B_OBS)**2 / P_ZETA_OBS

    # Counterfactual pre-EWSB thermal plasma (T_RH > T_EW = 160 GeV) at the same B_0:
    s0 = (2.0 * math.pi**2 / 45.0) * G_STAR_S0 * T0**3
    f_conv_EW = 0.01
    PB0_hel_val = (B_hel_1Mpc * GAUSS_TO_GEV2)**2 / math.log(1.0 / 0.03)
    h_Y0 = (2.0 * f_hel * PB0_hel_val) / (0.03 * MPC_INV)
    eta_B_highTRH = f_conv_EW * (3.0 * G_Y**2 / (16.0 * math.pi**2)) * (h_Y0 / s0)
    beta_iso_highTRH = ((0.049 / 0.315)**2) * (eta_B_highTRH / ETA_B_OBS)**2 / P_ZETA_OBS
    f_hel_max_highTRH = f_hel * math.sqrt(BETA_ISO_MAX / max(beta_iso_highTRH, 1e-300))

    print(f"  [Maximally Helical gamma=1.0, calibrated p2={m_hel.p2:.5f}]:")
    print(f"    B_0(1 Mpc) = {B_hel_1Mpc:.4e} G (sudden={B_hel_1Mpc_sud:.4e} G, ratio={B_hel_1Mpc/B_hel_1Mpc_sud:.6f}), n_B={n_B_hel:+.5f}, f_H={f_hel:.6f}")
    print(f"    Max |W - 1| = {res_hel['W_max']:.2e}, max E_fin/B_fin = {res_hel['E_damp_max']:.2e}, UV Omega_B/Omega_gamma = {Om_B_UV_h:.3e}")
    print(f"    Dense {sw1['n_total']}-pt Schwinger: min S(N)={sw1['min_S_all']:.2f} (@ N={sw1['N_s3_wS']:.2f}), max sig/H={sw1['max_sigH_all']:.2e} (pre-EW {sw1['max_sigH_pre']:.2e})")
    print(f"    f_BR: " + ", ".join(f"{k}={v:.2e}" for k, v in f_BR_h.items()))
    print(f"    Helical 1-loop ((1-cos th)^2) P_zeta^EM/P_zeta [N_1 undil]: {Pz_undil_h/P_ZETA_OBS:.3e} (f_NL={fNL_undil_h:.3e})")
    print(f"    Helical 1-loop ((1-cos th)^2) P_zeta^EM/P_zeta [N_1 dil]:   {Pz_dil_h/P_ZETA_OBS:.3e} (f_NL={fNL_dil_h:.3e})")
    print(f"    Helical 1-loop ((1-cos th)^2) P_zeta^EM/P_zeta [N_RH late]: {Pz_late_h/P_ZETA_OBS:.3e} (f_NL={fNL_late_h:.3e})")
    print(f"    Pre-EWSB baryon anomaly (3 g'^2/(8 pi^2)): I_Y(N_EW)={I_Y_ew_h:.2e} => eta_B={eta_B_preEW:.2e} => beta_iso={beta_iso_lowTRH:.2e} (<< 0.038)")
    print(f"    Counterfactual T_RH > T_EW at same B_0: h_Y0/s0={h_Y0/s0:.3e} => eta_B={eta_B_highTRH:.3e} => beta_iso={beta_iso_highTRH:.3e} (f_H < {f_hel_max_highTRH:.2e})")

    assert res_hel['W_max'] < 1e-10 and res_hel['E_damp_max'] < 1e-14
    assert B_hel_1Mpc >= 5.0e-16 and f_hel > 0.999
    assert sw1['min_S_all'] >= 115.0 and sw1['max_sigH_all'] < 1e-15
    assert max(f_BR_h.values()) < 1e-5 and Om_B_UV_h < 1e-7
    assert Pz_undil_h / P_ZETA_OBS < 1e-2 and abs(fNL_undil_h) < 5.0
    assert Pz_dil_h / P_ZETA_OBS < 1e-6 and Pz_late_h / P_ZETA_OBS < 1e-6
    assert beta_iso_lowTRH < 1e-20 and beta_iso_highTRH > 1.0

    # ==========================================================================
    # TEST 7: Numerical Convergence Check (ODE Tolerance & k-Grid Refinement)
    # ==========================================================================
    print("\n" + "=" * 78)
    print("TEST 7: NUMERICAL CONVERGENCE CHECK (ODE TOLERANCE & k-GRID REFINEMENT)")
    print("=" * 78)
    r_coarse = m.solve_mode(1.0, 0.0, +1, rtol_pre=1e-9)
    r_fine   = m.solve_mode(1.0, 0.0, +1, rtol_pre=1e-11)
    rel_tol_diff = abs(math.sqrt(r_coarse['PB_final_1pol'] / r_fine['PB_final_1pol']) - 1.0)
    ks_g1 = np.geomspace(1e-2, 10.0, 13)
    ks_g2 = np.geomspace(1e-2, 10.0, 25)
    B_g1 = math.sqrt(np.trapezoid(run_spectrum(m, ks_g1, 0.0, run_post_rh=False)['PB0'] * np.exp(-ks_g1**2) / ks_g1, ks_g1)) / GAUSS_TO_GEV2
    B_g2 = math.sqrt(np.trapezoid(run_spectrum(m, ks_g2, 0.0, run_post_rh=False)['PB0'] * np.exp(-ks_g2**2) / ks_g2, ks_g2)) / GAUSS_TO_GEV2
    rel_grid_diff = abs(B_g1 / B_g2 - 1.0)
    print(f"  ODE rtol 1e-9 vs 1e-11 at k=1 Mpc^-1: rel_diff = {rel_tol_diff:.2e}")
    print(f"  k-grid 13 vs 25 pts on B_0(1 Mpc): B_13={B_g1:.4e} G, B_25={B_g2:.4e} G, rel_diff = {rel_grid_diff:.2e}")
    assert rel_tol_diff < 1e-5 and rel_grid_diff < 2e-2

    # ==========================================================================
    # TEST 8: Model-Class Bounds, Prop 4 Z-Loop CW & Slow-Roll Audit, ODE Window
    # ==========================================================================
    print("\n" + "=" * 78)
    print("TEST 8: MODEL-CLASS BOUNDS, PROP 4 Z-LOOP CW & SLOW-ROLL AUDIT, VIABILITY SCAN")
    print("=" * 78)

    # Proposition 1 (corrected 2*sqrt(3) factor, RD/MD & smoothing, plus massless-fermion Schwinger):
    arh_ew_a0 = (G_STAR_S0 / 106.75)**(1.0 / 3.0) * (T0 / T_EW)
    k_ir_ref = 0.03 * MPC_INV
    ks_sm = np.geomspace(0.03, 40.0, 2000)
    sm_fac_ref = math.sqrt(np.trapezoid(np.exp(-ks_sm**2) / ks_sm, ks_sm))
    B_prop1_RD_pt = (2.0 * math.sqrt(3.0) * M_PL * k_ir_ref * arh_ew_a0) / GAUSS_TO_GEV2
    B_prop1_RD_sm = B_prop1_RD_pt * sm_fac_ref
    B_prop1_MD_sm_f1 = 2.0 * B_prop1_RD_sm
    B_prop1_MD_sm_f1e2 = B_prop1_MD_sm_f1 * 0.1
    # Pre-EWSB massless-fermion Schwinger ceiling at T_EW = 160 GeV:
    rho_ew = (math.pi**2 / 30.0) * 106.75 * T_EW**4
    H_ew_T = math.sqrt(rho_ew / (3.0 * M_PL**2))
    E_massless_max = (6.0 * math.pi**3 * H_ew_T**2) / (5.0 * G_Y**3)
    B_massless_TEW = (2.0 * math.sqrt(2.0) * E_massless_max * (k_ir_ref / H_ew_T) * arh_ew_a0 * sm_fac_ref) / GAUSS_TO_GEV2

    print(f"  [Prop 1: Kinematic Ceiling at T_EW = 160 GeV (k_IR = 0.03 Mpc^-1, 2*sqrt(3) prefactor)]:")
    print(f"    RD sqrt(P_B) (f_BR=1):            {B_prop1_RD_pt:.3e} G")
    print(f"    RD smoothed 1 Mpc (f_BR=1):       {B_prop1_RD_sm:.3e} G")
    print(f"    MD p3=0 smoothed (f_BR=1 / 1e-2): {B_prop1_MD_sm_f1:.3e} G / {B_prop1_MD_sm_f1e2:.3e} G")
    print(f"    Pre-EWSB massless-fermion Schwinger ceiling at T_EW: {B_massless_TEW:.3e} G (<<< 1e-16 G!)")
    assert B_prop1_MD_sm_f1e2 < 2e-17 and B_massless_TEW < 1e-35

    # Proposition 2 (single-field slow-roll sudden-reheating perturbation bound):
    H_max_r = math.sqrt(0.036 * math.pi**2 * M_PL**2 * P_ZETA_OBS / 2.0)
    B0_targ = 1.0e-16 * GAUSS_TO_GEV2
    ratio_sfsr_min = (25.0 / 4.0) * (8.0 * math.pi**2 * P_ZETA_OBS) * (B0_targ**2 * M_PL) / (H_max_r * k_ir_ref**2 * T0**2)
    print(f"  [Prop 2: Single-Field Slow-Roll (r<0.036, H_max={H_max_r:.2e} GeV)]:")
    print(f"    Min rho_E/(eps_* M_Pl^2 H^2) for B_0=1e-16 G (sudden RH) = {ratio_sfsr_min:.2e} (>>> 1)")
    assert ratio_sfsr_min > 1e30

    # Proposition 4 (SM Z-Boson 1-Loop Coleman-Weinberg Naturalness Analysis — scoped to couplings
    # that modify m_Z(phi) and reach I_Y ~ O(1) after EWSB at rho_tot < |Delta V_CW^(Z)|):
    def V_cw_Z(x_invI2, mu, s2w=SIN2_TW):
        c2w = 1.0 - s2w
        m2 = M_Z**2 * (c2w + s2w * x_invI2)
        return (3.0 / (64.0 * math.pi**2)) * m2**2 * (math.log(m2 / mu**2) - 5.0 / 6.0)

    def dV_cw_Z_dx(x_invI2, mu, s2w=SIN2_TW):
        c2w = 1.0 - s2w
        m2 = M_Z**2 * (c2w + s2w * x_invI2)
        return (3.0 / (64.0 * math.pi**2)) * m2 * (2.0 * math.log(m2 / mu**2) - 2.0 / 3.0) * (M_Z**2 * s2w)

    s2w_os = 1.0 - (M_W / M_Z)**2  # on-shell sin^2(theta_W) = 0.22305 (gives m_Z c_W = m_W exactly)
    dV_cw_Z_mZ = V_cw_Z(0.0, M_Z, SIN2_TW) - V_cw_Z(1.0, M_Z, SIN2_TW)
    dV_cw_Z_mW = V_cw_Z(0.0, M_W, SIN2_TW) - V_cw_Z(1.0, M_W, SIN2_TW)
    dV_cw_Z_mZ_os = V_cw_Z(0.0, M_Z, s2w_os) - V_cw_Z(1.0, M_Z, s2w_os)
    dV_cw_Z_mW_os = V_cw_Z(0.0, M_W, s2w_os) - V_cw_Z(1.0, M_W, s2w_os)
    d3V_cw_Z = (3.0 * SIN2_TW**3 * M_Z**4) / (32.0 * math.pi**2)       # exact mu-independent 3rd deriv (MS-bar s_W^2)
    d3V_cw_Z_os = (3.0 * s2w_os**3 * M_Z**4) / (32.0 * math.pi**2)     # exact mu-independent 3rd deriv (on-shell s_W^2)
    ratio_cw_Z = abs(dV_cw_Z_mZ) / m.rho_rh_nom
    ratio_cw_Z_mW = abs(dV_cw_Z_mW) / m.rho_rh_nom
    ratio_cw_Z_os_mZ = abs(dV_cw_Z_mZ_os) / m.rho_rh_nom
    ratio_cw_Z_os_mW = abs(dV_cw_Z_mW_os) / m.rho_rh_nom
    # Equal-SU(2)xU(1) coupling I_Y = I_W = I (6 W + 3 Z physical polarizations):
    dV_cw_WZ_mZ = -((6.0 / (64.0 * math.pi**2)) * M_W**4 * (math.log(M_W**2 / M_Z**2) - 5.0 / 6.0)
                    + (3.0 / (64.0 * math.pi**2)) * M_Z**4 * (-5.0 / 6.0))
    dV_cw_WZ_mW = -((6.0 / (64.0 * math.pi**2)) * M_W**4 * (-5.0 / 6.0)
                    + (3.0 / (64.0 * math.pi**2)) * M_Z**4 * (math.log(M_Z**2 / M_W**2) - 5.0 / 6.0))
    # Portal S-loop CW step for comparison:
    mS_high = math.sqrt(m.m_S0**2 + m.dmS2)
    dV_cw_S = (1.0 / (64.0 * math.pi**2)) * (mS_high**4 * (math.log(mS_high**2 / m.m_S0**2) - 1.5) - m.m_S0**4 * (-1.5))

    # Dynamical diagnostic at H_trans = sqrt(|Delta V_CW^(Z)| / (3 M_Pl^2)):
    # Verify on our actual background that I_Y(N_trans) ~ 4e5, |dV_CW / dV_bare| << 1, and that
    # an uncancelled V_CW^(Z) drives tens of thousands of e-folds of vacuum-dominated slow-roll
    # expansion before I_Y nears 1 (so a prompt-transition w in [0,1] cap does NOT follow!).
    def diagnose_uncancelled_cw(mu_val, s2w_val):
        dV_val = V_cw_Z(0.0, mu_val, s2w_val) - V_cw_Z(1.0, mu_val, s2w_val)
        H_tr = math.sqrt(abs(dV_val) / (3.0 * M_PL**2))
        N_tr = brentq(lambda N: m.lnH_sp(N) - math.log(H_tr), m.N_EW, m.N_RH)
        x_tr = m.x_sp(N_tr)
        I_Y_tr = math.exp(m.I_Y_of_x(x_tr))
        invI2_tr = I_Y_tr**(-2)
        _, dVb_tr = m._V_and_dV(x_tr)
        _, dU_tr, _ = m._U_raw_and_derivs_of_x(x_tr)
        dVcw_tr = dV_cw_Z_dx(invI2_tr, mu_val, s2w_val) * (-2.0 * invI2_tr * (1.0 - invI2_tr) * dU_tr)
        slope_ratio = abs(dVcw_tr / dVb_tr)

        # Analytic bottleneck formula for int dx V_eff / (A e^{-a x} + B e^{+b x}):
        a_exp = m.alpha
        b_exp = 2.0 * m.alpha * m.p3 / 3.0
        N_sr_ana = abs(dV_val) * (math.pi / ((a_exp + b_exp) * math.sin(math.pi * a_exp / (a_exp + b_exp)))) * (
            abs(dVb_tr)**(-b_exp / (a_exp + b_exp))) * (abs(dVcw_tr)**(-a_exp / (a_exp + b_exp)))

        V_cw_1 = V_cw_Z(1.0, mu_val, s2w_val)
        def V_eff_unc(xp):
            Vb, dVb = m._V_and_dV(xp)
            Urv, dUv, _ = m._U_raw_and_derivs_of_x(xp)
            u = m._U_const + Urv
            if u > 30.0:
                invI2 = math.exp(-2.0 * u)
                dinvI2 = -2.0 * invI2 * dUv
            elif u < -30.0:
                e2u = math.exp(2.0 * u)
                invI2 = 1.0 - e2u
                dinvI2 = -2.0 * e2u * dUv
            else:
                e2u = math.exp(2.0 * u)
                invI2 = 1.0 / (1.0 + e2u)
                dinvI2 = -2.0 * e2u / ((1.0 + e2u)**2) * dUv
            return Vb + (V_cw_Z(invI2, mu_val, s2w_val) - V_cw_1), dVb + dV_cw_Z_dx(invI2, mu_val, s2w_val) * dinvI2

        # Numerical slow-roll integral from x_tr to x_RH (I_Y = 1.93):
        xs_sr = np.linspace(x_tr, m.x_RH, 20000)
        int_sr = np.array([Ve / max(-dVe, 1e-300) for Ve, dVe in (V_eff_unc(float(xp)) for xp in xs_sr)])
        N_sr_num = float(np.trapezoid(int_sr, xs_sr))

        # Full coupled Klein-Gordon + Friedmann ODE from N_dom to x_RH with uncancelled V_CW^(Z):
        x0 = m.x_sp(m.N_dom); H0 = m.H_sp(m.N_dom); u0 = m.u_sp(m.N_dom)
        rtot0 = 3.0 * M_PL**2 * H0**2
        K0 = (u0**2 / 6.0) * rtot0
        Vb0, _ = m._V_and_dV(x0)
        rc0 = max(rtot0 - K0 - Vb0, 1e-300)
        def rhs_unc(N, y):
            xp, lnK, lnrc = y
            K = math.exp(lnK); rc = math.exp(lnrc)
            Ve, dVe = V_eff_unc(xp)
            rtot = K + Ve + rc
            u = math.sqrt(6.0 * K / rtot)
            return [u, -6.0 - (u / K) * dVe, -3.0]
        def ev_xRH(N, y): return y[0] - m.x_RH
        ev_xRH.terminal = True; ev_xRH.direction = 1
        sol_unc = solve_ivp(rhs_unc, [m.N_dom, m.N_dom + 2.0e5], [x0, math.log(K0), math.log(rc0)],
                            method='Radau', events=ev_xRH, rtol=1e-9, atol=1e-12)
        assert sol_unc.success and len(sol_unc.t_events[0]) == 1
        dN_ode = float(sol_unc.t_events[0][0]) - N_tr
        return dict(H_tr=H_tr, N_tr=N_tr, x_tr=x_tr, I_Y_tr=I_Y_tr,
                    dVb_tr=dVb_tr, dVcw_tr=dVcw_tr, slope_ratio=slope_ratio,
                    N_sr_num=N_sr_num, N_sr_ana=N_sr_ana, dN_ode=dN_ode)

    diag_mZ = diagnose_uncancelled_cw(M_Z, SIN2_TW)
    diag_mW = diagnose_uncancelled_cw(M_W, SIN2_TW)

    print(f"  [Prop 4: SM Z-Boson 1-Loop CW Naturalness Analysis (m_Z^2(phi)=m_Z^2(c_W^2+s_W^2/I_Y^2))]:")
    print(f"    MS-bar (s_W^2={SIN2_TW:.5f}): Delta V_CW^(Z) [mu=m_Z / mu=m_W] = {dV_cw_Z_mZ:+.4e} (({dV_cw_Z_mZ**0.25:.2f} GeV)^4) / {dV_cw_Z_mW:+.4e} (({dV_cw_Z_mW**0.25:.2f} GeV)^4) GeV^4")
    print(f"    On-shell (s_W^2={s2w_os:.5f}): Delta V_CW^(Z) [mu=m_Z / mu=m_W] = {dV_cw_Z_mZ_os:+.4e} (({dV_cw_Z_mZ_os**0.25:.2f} GeV)^4) / {dV_cw_Z_mW_os:+.4e} (({dV_cw_Z_mW_os**0.25:.2f} GeV)^4) GeV^4")
    print(f"    mu-independent d^3 V_CW^(Z) / d(I_Y^-2)^3 |_(I_Y=1) [MS-bar / OS] = {d3V_cw_Z:+.4e} / {d3V_cw_Z_os:+.4e} GeV^4")
    print(f"    Equal-SU(2)xU(1) I_Y=I_W=I (W+Z): Delta V_CW^(W,Z) [mu=m_Z / mu=m_W] = {dV_cw_WZ_mZ:+.4e} / {dV_cw_WZ_mW:+.4e} GeV^4 ({dV_cw_WZ_mZ/dV_cw_Z_mZ:.2f}x Z-only)")
    print(f"    Tuning ratio |Delta V_CW^(Z)| / rho_tot(N_RH): MS-bar [m_Z/m_W] = {ratio_cw_Z:.2e} / {ratio_cw_Z_mW:.2e}; OS [m_Z/m_W] = {ratio_cw_Z_os_mZ:.2e} / {ratio_cw_Z_os_mW:.2e} (S-loop: {abs(dV_cw_S):.2e} GeV^4)")
    print(f"    Dynamical check at H_trans [mu=m_Z]: H_trans={diag_mZ['H_tr']:.3e} GeV (N_trans={diag_mZ['N_tr']:.2f}), I_Y={diag_mZ['I_Y_tr']:.3e}, dV_bare={diag_mZ['dVb_tr']:+.3e}, dV_CW={diag_mZ['dVcw_tr']:+.3e} GeV^4, |dV_CW/dV_bare|={diag_mZ['slope_ratio']:.2e}")
    print(f"      => NOT prompt! Vacuum-driven e-folds before I_Y~1: N_SR={diag_mZ['N_sr_num']:.1f} (analytic={diag_mZ['N_sr_ana']:.1f}, full ODE={diag_mZ['dN_ode']:.1f})")
    print(f"    Dynamical check at H_trans [mu=m_W]: H_trans={diag_mW['H_tr']:.3e} GeV (N_trans={diag_mW['N_tr']:.2f}), I_Y={diag_mW['I_Y_tr']:.3e}, dV_bare={diag_mW['dVb_tr']:+.3e}, dV_CW={diag_mW['dVcw_tr']:+.3e} GeV^4, |dV_CW/dV_bare|={diag_mW['slope_ratio']:.2e}")
    print(f"      => NOT prompt! Vacuum-driven e-folds before I_Y~1: N_SR={diag_mW['N_sr_num']:.1f} (analytic={diag_mW['N_sr_ana']:.1f}, full ODE={diag_mW['dN_ode']:.1f})")
    assert dV_cw_Z_mZ > 5e4 and dV_cw_Z_mW > 2e4 and d3V_cw_Z > 8e3
    assert dV_cw_Z_mZ_os > 5e4 and dV_cw_Z_mW_os > 2e4 and d3V_cw_Z_os > 7e3
    assert ratio_cw_Z_os_mW > 3e12 and ratio_cw_Z < 1e13
    assert diag_mZ['I_Y_tr'] > 1e5 and diag_mZ['slope_ratio'] < 1e-7
    assert diag_mZ['N_sr_num'] > 1e4 and abs(diag_mZ['dN_ode'] / diag_mZ['N_sr_num'] - 1.0) < 1e-2
    assert diag_mW['I_Y_tr'] > 1e5 and diag_mW['slope_ratio'] < 1e-7
    assert diag_mW['N_sr_num'] > 1e4 and abs(diag_mW['dN_ode'] / diag_mW['N_sr_num'] - 1.0) < 1e-2

    # Viability window scan: analytic dense-Schwinger ceiling + DIRECT full ODE runs (NO bogus smooth_boost!):
    print(f"\n  [Viability Window: Analytic Sharp Ceiling (p3=1.25, S_min=100) + Direct Full ODE Runs]:")
    print(f"  {'T_RH[MeV]':>10s} {'k_IR[Mpc^-1]':>13s} {'B0_sharp(1Mpc)[G]':>18s} {'B0_ODE(1Mpc)[G]':>17s} {'min S(N)':>9s} {'T_max[MeV]':>11s} {'Viable?':>8s}")
    ode_scan_pts = [(5.0, 0.03), (5.5, 0.03), (6.6, 0.03), (8.5, 0.03), (11.0, 0.03), (14.0, 0.03), (6.6, 0.10), (8.5, 0.10), (14.0, 0.10), (18.0, 0.10)]
    ks_scan = np.geomspace(1e-3, 1e6, 13)
    viable_ode = 0
    for T_m, k_ir_m in ode_scan_pts:
        T_g = T_m * 1e-3
        rho_r = (math.pi**2 / 30.0) * G_STAR_RH * T_g**4
        H_r = math.sqrt(rho_r / (3.0 * M_PL**2))
        arh = (G_STAR_S0 / G_STAR_RH)**(1.0 / 3.0) * (T0 / T_g)
        E_sw = math.pi * M_E**2 / (E_EM * 100.0)
        ks_i = np.geomspace(k_ir_m, 40.0, 2000)
        sm_f = math.sqrt(np.trapezoid(np.exp(-ks_i**2) / ks_i, ks_i))
        B_sharp = ((2.0 / (4.0 * 1.25 + 1.0)) * math.sqrt(2.0) * E_sw * (k_ir_m * MPC_INV / H_r) * arh * sm_f) / GAUSS_TO_GEV2

        ms = QuintessentialTrackerMagnetogenesis(
            H_piv=2.5e10, T_RH=T_g, m_chi=0.24, m_S0=0.10,
            beta=0.086, n_exp=600, alpha=30.0,
            k_IR_Mpc=k_ir_m, k_1_Mpc=40.0, p_kin=1.10, p3=1.25, u_rh=0.50, w_S=0.02,
            Gamma_chi_over_H=10.0, Gamma_S_over_H=100.0, S_schw_min_target=110.0
        )
        Ns_ew_s = list(np.linspace(ms.N_EW + 0.05, ms.N_RH, 50))
        PB0_s, minS_s = calibrate_p2_dense(ms, 0.0, ks_scan, Ns_ew_s, rtol_cal=1e-7)
        if abs(minS_s / ms.S_schw_min_target - 1.0) >= 0.02:
            rs = run_spectrum(ms, ks_scan, 0.0, sample_Ns=Ns_ew_s, rtol_pre=1e-7, run_post_rh=False)
            PB0_s = rs['PB0']
            minS_s = min(
                math.pi * M_E**2 / ((E_EM / math.exp(ms.I_EM_and_derivs_at_N(Nv)[0])) * math.sqrt(max(np.trapezoid(rs['samp_PE'][Nv] / ks_scan, ks_scan), 1e-300)))
                for Nv in Ns_ew_s
            )
        B_ode = math.sqrt(np.trapezoid(PB0_s * np.exp(-ks_scan**2) / ks_scan, ks_scan)) / GAUSS_TO_GEV2
        ok = (B_ode >= 1.0e-16) and (minS_s >= 100.0) and (ms.T_max_sm >= 4.0e-3) and (ms.Delta_Neff_tot < 0.28)
        if ok:
            viable_ode += 1
        print(f"  {T_m:10.1f} {k_ir_m:13.3f} {B_sharp:18.3e} {B_ode:17.3e} {minS_s:9.1f} {ms.T_max_sm*1e3:11.2f} {'YES' if ok else 'NO':>8s}")

    assert viable_ode >= 5
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION TESTS PASSED! Total runtime: {time.time() - T_START_WALL:.2f}s")
    print("=" * 78)
