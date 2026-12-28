#!/usr/bin/env python3
"""
Standalone verification script for PC-002650:
Orientation angle of the reconnection X-line in asymmetric sheared magnetic fields.

Uses ONLY Python standard library, numpy, and scipy (no network, deterministic).
Independently reproduces every equilibrium residual, Vlasov existence check,
analytical theorem, perturbative expansion, diamagnetic cutoff, near-bisector
phase map, two-fluid Hall/KAW spectral tearing eigenvalue, Delta' matching check,
Vlasov-valid kinetic benchmark, thin-sheet fluid-pressure-profile scan, and
quantitative comparison with the 3D PIC simulation of Liu et al. (2018).
"""

import os
# Avoid BLAS thread-pool thrashing on small (~100x100) spectral matrices
for _env_var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_env_var, "1")

import time
import numpy as np
from scipy.special import erf, roots_hermite
from scipy.integrate import solve_ivp
from scipy.optimize import root, brentq, minimize_scalar
from scipy.linalg import eig


# ==============================================================================
# 1. 1D Asymmetric 4-Population Vlasov-Maxwell Current-Sheet Equilibrium
# ==============================================================================

class ExactAsymVlasovEquil:
    """
    1D planar collisionless electron-ion Vlasov-Maxwell current-sheet equilibrium
    in the bisector frame:
      z -> +inf (side 1): B1 = (sin(th/2), cos(th/2)), n1 = 1, P1 = beta1/2, tau1 = Ti1/Te1
      z -> -inf (side 2): B2 = b*(-sin(th/2), cos(th/2)), n2 = rho, P2 = P1 + (1-b^2)/2, tau2 = Ti2/Te2
    Normalized units: B1 = 1, n1 = 1, mu0 = 1, m_i = 1, L = 1 (hence vA1 = 1).
    When the existence condition A_w / di1 > sqrt(2 * max(Ti1, Ti2, Tih)) holds,
    the 4-population distribution f_s(H_s, p_xs, p_ys) > 0 with Phi(z) = 0 yields
    exact quasineutrality n_i(z) == n_e(z) and exact pseudopotential:
      P_zz(Ax, Ay) = [P1 + Ph1*exp(Ay/A_h)] * S(Ax) + [P2 + Ph2*exp(Ay/A_h)] * (1 - S(Ax))
      S(Ax) = 0.5 * (1 + erf((Ax - Ax0) / A_w)).
    When A_w / di1 <= sqrt(2 * max(Ti1, Ti2, Tih)), the fluid profiles (B, n0, P0)
    still satisfy 1D MHD total pressure balance P0 + B^2/2 = P_tot, but NO Phi=0
    4-population Vlasov distribution exists (eval_f_s raises ValueError).
    """

    def __init__(self, b=0.5, rho=4.0, theta_deg=120.0, beta1=0.5,
                 tau1=1.0, tau2=1.0, tauh=1.0, cw=None, ch=1.0, ax0_frac=None):
        self.b = float(b)
        self.rho = float(rho)
        self.theta_deg = float(theta_deg)
        self.theta = np.deg2rad(theta_deg)
        self.beta1 = float(beta1)
        self.tau1 = float(tau1)
        self.tau2 = float(tau2)
        self.tauh = float(tauh)

        self.P1 = 0.5 * beta1
        self.P2 = self.P1 + 0.5 * (1.0 - b**2)
        self.P_tot = self.P1 + 0.5

        self.n1 = 1.0
        self.n2 = float(rho)
        self.Te1 = self.P1 / (self.n1 * (1.0 + tau1))
        self.Ti1 = tau1 * self.Te1
        self.Te2 = self.P2 / (self.n2 * (1.0 + tau2))
        self.Ti2 = tau2 * self.Te2
        self.Teh = 0.5 * (self.Te1 + self.Te2)
        self.Tih = tauh * self.Teh
        self.Th = self.Teh + self.Tih

        self.Bx1 = np.sin(0.5 * self.theta)
        self.By1 = np.cos(0.5 * self.theta)
        self.Bx2 = -b * np.sin(0.5 * self.theta)
        self.By2 = b * np.cos(0.5 * self.theta)

        Bbar = 0.5 * (1.0 + b)
        if cw is None:
            cw = min(0.5, 0.45 * np.cos(0.5 * self.theta) / max(np.sin(0.5 * self.theta), 1e-6))
            cw = max(cw, 0.08)
        self.cw = float(cw)
        self.ch = float(ch)
        self.A_w = self.cw * Bbar * np.cos(0.5 * self.theta)
        self.A_h = self.ch * Bbar * np.sin(0.5 * self.theta)
        if ax0_frac is None:
            ax0_frac = 0.5 * (1.0 - b)
        self.ax0_frac = float(ax0_frac)
        self.Ax0 = self.ax0_frac * self.A_w
        self.Z_shoot = 28.0 / max(b, 0.15)

        self._solve_shooting()

    def vlasov_existence_margin(self, di1, mi_me=100.0):
        """
        Check the Phi=0 4-population Vlasov existence condition:
          A_w / di1 > sqrt(2 * mu_s * T_{sk}) for all species s and populations k.
        Returns (lhs, rhs_ion, L_min_over_di1, is_valid).
        """
        T_i_max = max(self.Ti1, self.Ti2, self.Tih)
        T_e_max = max(self.Te1, self.Te2, self.Teh)
        lhs = self.A_w / float(di1)
        rhs_i = float(np.sqrt(2.0 * T_i_max))
        rhs_e = float(np.sqrt(2.0 * (1.0 / mi_me) * T_e_max))
        rhs = max(rhs_i, rhs_e)
        L_min = rhs / self.A_w
        return float(lhs), float(rhs), float(L_min), bool(lhs > rhs)

    def _P_and_derivs(self, Ax, Ay, Ph1, Ph2):
        u = (Ax - self.Ax0) / self.A_w
        S = 0.5 * (1.0 + erf(u))
        dS = np.exp(-u**2) / (np.sqrt(np.pi) * self.A_w)
        d2S = -2.0 * u * dS / self.A_w
        eAy = np.exp(np.clip(Ay / self.A_h, -500.0, 50.0))

        P0 = (self.P1 + Ph1 * eAy) * S + (self.P2 + Ph2 * eAy) * (1.0 - S)
        dP_dAx = ((self.P1 - self.P2) + (Ph1 - Ph2) * eAy) * dS
        dP_dAy = ((Ph1 * S + Ph2 * (1.0 - S)) / self.A_h) * eAy
        d2P_dAx2 = ((self.P1 - self.P2) + (Ph1 - Ph2) * eAy) * d2S
        d2P_dAxAy = ((Ph1 - Ph2) / self.A_h) * eAy * dS
        d2P_dAy2 = ((Ph1 * S + Ph2 * (1.0 - S)) / (self.A_h**2)) * eAy
        return P0, dP_dAx, dP_dAy, d2P_dAx2, d2P_dAxAy, d2P_dAy2

    def _rhs(self, z, y, Ph1, Ph2):
        Ax, Ay, vAx, vAy = y
        _, dP_dAx, dP_dAy, _, _, _ = self._P_and_derivs(Ax, Ay, Ph1, Ph2)
        return [vAx, vAy, -dP_dAx, -dP_dAy]

    def _solve_shooting(self):
        def shoot(params):
            Ph1, Ph2 = np.exp(params[0]), np.exp(params[1])
            S0 = 0.5 * (1.0 + erf(-self.Ax0 / self.A_w))
            P0 = (self.P1 + Ph1) * S0 + (self.P2 + Ph2) * (1.0 - S0)
            rem = 2.0 * (self.P_tot - P0)
            if rem <= 1e-14:
                return [10.0, 10.0]
            vAx0 = np.sqrt(rem)
            sol_p = solve_ivp(self._rhs, [0.0, self.Z_shoot], [0.0, 0.0, vAx0, 0.0],
                              args=(Ph1, Ph2), rtol=1e-12, atol=1e-14)
            sol_m = solve_ivp(self._rhs, [0.0, -self.Z_shoot], [0.0, 0.0, vAx0, 0.0],
                              args=(Ph1, Ph2), rtol=1e-12, atol=1e-14)
            return [-sol_p.y[3, -1] - self.Bx1, -sol_m.y[3, -1] - self.Bx2]

        g1 = np.log(max(0.5 * self.Bx1**2, 1e-5))
        g2 = np.log(max(0.5 * self.Bx2**2, 1e-5))
        res = root(shoot, [g1, g2], tol=1e-12)
        assert res.success and np.max(np.abs(res.fun)) < 1e-9, f"Shooting failed: {res.fun}"

        self.Ph1 = float(np.exp(res.x[0]))
        self.Ph2 = float(np.exp(res.x[1]))
        self.nh1 = self.Ph1 / self.Th
        self.nh2 = self.Ph2 / self.Th
        S0 = 0.5 * (1.0 + erf(-self.Ax0 / self.A_w))
        P0 = (self.P1 + self.Ph1) * S0 + (self.P2 + self.Ph2) * (1.0 - S0)
        self.By0 = float(np.sqrt(2.0 * (self.P_tot - P0)))
        self.shoot_err_Bx = float(np.max(np.abs(res.fun)))

        self.sol_p = solve_ivp(self._rhs, [0.0, self.Z_shoot], [0.0, 0.0, self.By0, 0.0],
                               args=(self.Ph1, self.Ph2), rtol=1e-12, atol=1e-14, dense_output=True)
        self.sol_m = solve_ivp(self._rhs, [0.0, -self.Z_shoot], [0.0, 0.0, self.By0, 0.0],
                               args=(self.Ph1, self.Ph2), rtol=1e-12, atol=1e-14, dense_output=True)
        self.shoot_err_By = float(max(abs(self.sol_p.y[2, -1] - self.By1),
                                      abs(self.sol_m.y[2, -1] - self.By2)))

    def eval_fields(self, z_in):
        z = np.atleast_1d(np.asarray(z_in, dtype=float))
        Ax = np.empty_like(z)
        Ay = np.empty_like(z)
        By = np.empty_like(z)
        Bx = np.empty_like(z)
        pos = z >= 0.0
        neg = ~pos
        if np.any(pos):
            yp = self.sol_p.sol(np.clip(z[pos], 0.0, self.Z_shoot))
            Ax[pos], Ay[pos], By[pos], Bx[pos] = yp[0], yp[1], yp[2], -yp[3]
        if np.any(neg):
            ym = self.sol_m.sol(np.clip(z[neg], -self.Z_shoot, 0.0))
            Ax[neg], Ay[neg], By[neg], Bx[neg] = ym[0], ym[1], ym[2], -ym[3]

        P0, dP_dAx, dP_dAy, d2P_dAx2, d2P_dAxAy, d2P_dAy2 = self._P_and_derivs(Ax, Ay, self.Ph1, self.Ph2)
        Byp = -dP_dAx
        Bxp = +dP_dAy
        Bypp = -(d2P_dAx2 * By - d2P_dAxAy * Bx)
        Bxpp = +(d2P_dAxAy * By - d2P_dAy2 * Bx)

        u = (Ax - self.Ax0) / self.A_w
        S = 0.5 * (1.0 + erf(u))
        dS = np.exp(-u**2) / (np.sqrt(np.pi) * self.A_w)
        eAy = np.exp(np.clip(Ay / self.A_h, -500.0, 50.0))

        n0 = (self.n1 + self.nh1 * eAy) * S + (self.n2 + self.nh2 * eAy) * (1.0 - S)
        dn_dAx = ((self.n1 - self.n2) + (self.nh1 - self.nh2) * eAy) * dS
        dn_dAy = ((self.nh1 * S + self.nh2 * (1.0 - S)) / self.A_h) * eAy
        n0p = dn_dAx * By - dn_dAy * Bx

        Pi1, Pe1 = self.n1 * self.Ti1, self.n1 * self.Te1
        Pi2, Pe2 = self.n2 * self.Ti2, self.n2 * self.Te2
        Pih1, Peh1 = self.nh1 * self.Tih, self.nh1 * self.Teh
        Pih2, Peh2 = self.nh2 * self.Tih, self.nh2 * self.Teh

        Pi = (Pi1 + Pih1 * eAy) * S + (Pi2 + Pih2 * eAy) * (1.0 - S)
        Pe = (Pe1 + Peh1 * eAy) * S + (Pe2 + Peh2 * eAy) * (1.0 - S)
        Jxi = ((Pi1 - Pi2) + (Pih1 - Pih2) * eAy) * dS
        Jyi = ((Pih1 * S + Pih2 * (1.0 - S)) / self.A_h) * eAy
        Jxe = ((Pe1 - Pe2) + (Peh1 - Peh2) * eAy) * dS
        Jye = ((Peh1 * S + Peh2 * (1.0 - S)) / self.A_h) * eAy

        Pip = Jxi * By - Jyi * Bx
        Pep = Jxe * By - Jye * Bx
        Bmag = np.sqrt(Bx**2 + By**2)
        Bmagp = (Bx * Bxp + By * Byp) / Bmag
        return dict(z=z, Ax=Ax, Ay=Ay, Bx=Bx, By=By, Bxp=Bxp, Byp=Byp, Bxpp=Bxpp, Bypp=Bypp,
                    n0=n0, n0p=n0p, P0=P0, Pi=Pi, Pe=Pe, Pip=Pip, Pep=Pep,
                    Jxi=Jxi, Jyi=Jyi, Jxe=Jxe, Jye=Jye, Bmag=Bmag, Bmagp=Bmagp)

    def find_zs(self, alpha):
        delta = alpha - 0.5 * self.theta
        cd, sd = np.cos(delta), np.sin(delta)
        def BL_s(z):
            f = self.eval_fields(z)
            return float(f['Bx'][0] * cd + f['By'][0] * sd)
        return float(brentq(BL_s, -18.0, 18.0, xtol=1e-13, rtol=1e-13))

    def find_pressure_peak(self):
        """Find exact z_P where P0'(z_P) = 0 (and identically d(beta)/dz = 0) and alpha_P."""
        zt = np.linspace(-4.0, 4.0, 4001)
        ft = self.eval_fields(zt)
        izp = int(np.argmax(ft['P0']))
        z_lo = zt[max(0, izp - 2)]
        z_hi = zt[min(len(zt) - 1, izp + 2)]
        def dP_dz(z):
            f = self.eval_fields(z)
            return float((f['Jxi'][0] + f['Jxe'][0]) * f['By'][0] - (f['Jyi'][0] + f['Jye'][0]) * f['Bx'][0])
        zP = float(brentq(dP_dz, z_lo, z_hi, xtol=1e-13, rtol=1e-13))
        fP = self.eval_fields(zP)
        dP = float(np.arctan2(-fP['Bx'][0], fP['By'][0]))
        aP = 0.5 * self.theta + dP
        def dbeta_dz(z):
            f = self.eval_fields(z)
            P_p = (f['Pip'][0] + f['Pep'][0])
            B = f['Bmag'][0]
            return float(2.0 * (P_p / B**2 - 2.0 * f['P0'][0] * f['Bmagp'][0] / B**3))
        zB = float(brentq(dbeta_dz, z_lo, z_hi, xtol=1e-13, rtol=1e-13))
        return zP, aP, dP, abs(zP - zB)

    def eval_f_s(self, z_val, vx, vy, vz, species='i', di1=0.1, mi_me=100.0):
        lhs, rhs, L_min, ok = self.vlasov_existence_margin(di1, mi_me=mi_me)
        if not ok:
            raise ValueError(
                f"Phi=0 Vlasov equilibrium does NOT exist: A_w/di1={lhs:.4f} <= sqrt(2 max T)={rhs:.4f} "
                f"(requires L/di1 > {L_min:.2f}, got L/di1 = {1.0/di1:.2f})."
            )
        f_eq = self.eval_fields(z_val)
        Ax, Ay = float(f_eq['Ax'][0]), float(f_eq['Ay'][0])
        if species == 'i':
            mu_s, sig_s, T1, T2, Th = 1.0, +1.0, self.Ti1, self.Ti2, self.Tih
        else:
            mu_s, sig_s, T1, T2, Th = 1.0 / mi_me, -1.0, self.Te1, self.Te2, self.Teh
        q_s = sig_s / di1
        H_s = 0.5 * mu_s * (vx**2 + vy**2 + vz**2)
        px = mu_s * vx + q_s * Ax
        py = mu_s * vy + q_s * Ay
        eAw2 = (self.A_w / di1)**2
        p0 = self.Ax0 / di1
        Dp1 = np.sqrt(eAw2 - 2.0 * mu_s * T1)
        Dp2 = np.sqrt(eAw2 - 2.0 * mu_s * T2)
        Dph = np.sqrt(eAw2 - 2.0 * mu_s * Th)
        uy = sig_s * di1 * Th / self.A_h

        f1 = self.n1 * (mu_s / (2.0 * np.pi * T1))**1.5 * np.exp(-H_s / T1) * 0.5 * (1.0 + erf((sig_s * px - p0) / Dp1))
        f2 = self.n2 * (mu_s / (2.0 * np.pi * T2))**1.5 * np.exp(-H_s / T2) * 0.5 * (1.0 - erf((sig_s * px - p0) / Dp2))
        exp_h = np.exp(-(H_s - uy * py + 0.5 * mu_s * uy**2) / Th)
        prefh = (mu_s / (2.0 * np.pi * Th))**1.5
        f3 = self.nh1 * prefh * exp_h * 0.5 * (1.0 + erf((sig_s * px - p0) / Dph))
        f4 = self.nh2 * prefh * exp_h * 0.5 * (1.0 - erf((sig_s * px - p0) / Dph))
        val = f1 + f2 + f3 + f4
        if not np.all(np.isfinite(val)) or not np.all(val > 0.0):
            raise RuntimeError(f"Non-finite or non-positive distribution f_{species} encountered.")
        return val

    def projected_eval(self, alpha, di1=0.5, diamag_mode='vlasov_fluid'):
        delta = alpha - 0.5 * self.theta
        cd, sd = np.cos(delta), np.sin(delta)
        def ev(z):
            f = self.eval_fields(z)
            BL = f['Bx'] * cd + f['By'] * sd
            BM = -f['Bx'] * sd + f['By'] * cd
            BMp = -f['Bxp'] * sd + f['Byp'] * cd
            BLpp = f['Bxpp'] * cd + f['Bypp'] * sd
            n0, n0p, P0 = f['n0'], f['n0p'], f['P0']
            if diamag_mode == 'none':
                viL = np.zeros_like(z)
                veL = np.zeros_like(z)
            elif diamag_mode == 'vlasov_fluid':
                JiL = f['Jxi'] * cd + f['Jyi'] * sd
                JeL = f['Jxe'] * cd + f['Jye'] * sd
                viL = +di1 * JiL / n0
                veL = -di1 * JeL / n0
            elif diamag_mode == 'grad_beta':
                B2 = f['Bmag']**2
                B3 = B2 * f['Bmag']
                viL = +di1 * (BM / n0) * (f['Pip'] / B2 - 2.0 * f['Pi'] * f['Bmagp'] / B3)
                veL = -di1 * (BM / n0) * (f['Pep'] / B2 - 2.0 * f['Pe'] * f['Bmagp'] / B3)
            else:
                raise ValueError(diamag_mode)
            return BL, BM, BLpp, BMp, n0, n0p, P0, viL, veL
        return ev


def verify_vlasov_3d_moments(eq, di1=0.1, mi_me=100.0, n_gh=64):
    """
    Mandatory validator for the Phi=0 4-population Vlasov equilibrium:
      1. Enforces existence condition A_w/di1 > sqrt(2 max mu_s T_sk) (raises ValueError if violated).
      2. Checks strict finiteness and positivity of f_i, f_e on a phase-space grid.
      3. Evaluates 3D Gauss-Hermite velocity moments (n_s, J_{xs}, J_{ys}, P_{zz,s}) and
         checks quasineutrality, Ampere's law, total pressure balance, and 1D3V Vlasov PDE.
    """
    lhs, rhs, L_min, ok = eq.vlasov_existence_margin(di1, mi_me=mi_me)
    if not ok:
        raise ValueError(
            f"Vlasov existence failed: A_w/di1={lhs:.4f} <= sqrt(2 max T)={rhs:.4f} "
            f"(L_min={L_min:.2f} d_i vs L={1.0/di1:.2f} d_i)"
        )

    gh_x, gh_w = roots_hermite(n_gh)
    z_pts = [-1.5, -0.5, 0.0, 0.4, 1.2]
    max_qn = max_Jx = max_Jy = max_P = max_vl = 0.0
    min_f = np.inf

    for zv in z_pts:
        feq = eq.eval_fields(zv)
        Ax, Ay = float(feq['Ax'][0]), float(feq['Ay'][0])
        Bx, By = float(feq['Bx'][0]), float(feq['By'][0])
        Bxp, Byp = float(feq['Bxp'][0]), float(feq['Byp'][0])
        n0_an = float(feq['n0'][0])

        moments = {}
        for sp in ['i', 'e']:
            mu_s = 1.0 if sp == 'i' else 1.0 / mi_me
            sig_s = +1.0 if sp == 'i' else -1.0
            q_s = sig_s / di1
            T1, T2, Th = (eq.Ti1, eq.Ti2, eq.Tih) if sp == 'i' else (eq.Te1, eq.Te2, eq.Teh)
            eAw2 = (eq.A_w / di1)**2
            p0 = eq.Ax0 / di1
            Dp1 = np.sqrt(eAw2 - 2.0 * mu_s * T1)
            Dp2 = np.sqrt(eAw2 - 2.0 * mu_s * T2)
            Dph = np.sqrt(eAw2 - 2.0 * mu_s * Th)
            uy = sig_s * di1 * Th / eq.A_h

            n_sum = Jx_sum = Jy_sum = Pzz_sum = 0.0
            pops = [
                (eq.n1,  T1, 0.0, Dp1, +1.0, 1.0),
                (eq.n2,  T2, 0.0, Dp2, -1.0, 1.0),
                (eq.nh1, Th, uy,  Dph, +1.0, np.exp(Ay / eq.A_h)),
                (eq.nh2, Th, uy,  Dph, -1.0, np.exp(Ay / eq.A_h)),
            ]
            for nk, Tk, uyk, Dpk, sgn_erf, eAy_fac in pops:
                vth = np.sqrt(2.0 * Tk / mu_s)
                vx = vth * gh_x
                vy = uyk + vth * gh_x
                vz = vth * gh_x
                px = mu_s * vx + q_s * Ax
                gx = 0.5 * (1.0 + sgn_erf * erf((sig_s * px - p0) / Dpk))
                assert np.all(np.isfinite(gx)) and np.all(gx >= 0.0)
                Ix0 = np.sum(gh_w * gx) / np.sqrt(np.pi)
                Ix1 = np.sum(gh_w * gx * vx) / np.sqrt(np.pi)
                Iy0 = np.sum(gh_w) / np.sqrt(np.pi)
                Iy1 = np.sum(gh_w * vy) / np.sqrt(np.pi)
                Iz0 = np.sum(gh_w) / np.sqrt(np.pi)
                Iz2 = np.sum(gh_w * (mu_s * vz**2)) / np.sqrt(np.pi)
                fac = nk * eAy_fac
                n_sum   += fac * Ix0 * Iy0 * Iz0
                Jx_sum  += q_s * fac * Ix1 * Iy0 * Iz0
                Jy_sum  += q_s * fac * Ix0 * Iy1 * Iz0
                Pzz_sum += fac * Ix0 * Iy0 * Iz2
            moments[sp] = (n_sum, Jx_sum, Jy_sum, Pzz_sum)

        ni, Jxi, Jyi, Pzzi = moments['i']
        ne, Jxe, Jye, Pzze = moments['e']
        max_qn = max(max_qn, abs(ni - ne) / n0_an, abs(ni - n0_an) / n0_an)
        max_Jx = max(max_Jx, abs((Jxi + Jxe) + Byp))
        max_Jy = max(max_Jy, abs((Jyi + Jye) - Bxp))
        max_P  = max(max_P,  abs((Pzzi + Pzze) + 0.5 * (Bx**2 + By**2) - eq.P_tot))

        # Check positivity & 1D3V Vlasov PDE on a multi-point velocity grid
        for sp in ['i', 'e']:
            mu_s = 1.0 if sp == 'i' else 1.0 / mi_me
            sig_s = +1.0 if sp == 'i' else -1.0
            qm = (sig_s / di1) / mu_s
            vth = np.sqrt(2.0 * (eq.Ti1 if sp == 'i' else eq.Te1) / mu_s)
            grid_v = np.array([-1.2, -0.4, 0.0, 0.4, 1.2]) * vth
            f_grid = eq.eval_f_s(zv, grid_v[:, None, None], grid_v[None, :, None], grid_v[None, None, :], sp, di1, mi_me)
            assert np.all(np.isfinite(f_grid)) and np.all(f_grid > 0.0)
            min_f = min(min_f, float(np.min(f_grid)))

            vx0, vy0, vz0 = 0.3 * vth, -0.4 * vth, 0.5 * vth
            hz, hv = 1e-6, 1e-6 * vth
            df_dz  = (eq.eval_f_s(zv + hz, vx0, vy0, vz0, sp, di1, mi_me) - eq.eval_f_s(zv - hz, vx0, vy0, vz0, sp, di1, mi_me)) / (2 * hz)
            df_dvx = (eq.eval_f_s(zv, vx0 + hv, vy0, vz0, sp, di1, mi_me) - eq.eval_f_s(zv, vx0 - hv, vy0, vz0, sp, di1, mi_me)) / (2 * hv)
            df_dvy = (eq.eval_f_s(zv, vx0, vy0 + hv, vz0, sp, di1, mi_me) - eq.eval_f_s(zv, vx0, vy0 - hv, vz0, sp, di1, mi_me)) / (2 * hv)
            df_dvz = (eq.eval_f_s(zv, vx0, vy0, vz0 + hv, sp, di1, mi_me) - eq.eval_f_s(zv, vx0, vy0, vz0 - hv, sp, di1, mi_me)) / (2 * hv)
            ax = qm * (-vz0 * By)
            ay = qm * (+vz0 * Bx)
            az = qm * (vx0 * By - vy0 * Bx)
            res = vz0 * df_dz + ax * df_dvx + ay * df_dvy + az * df_dvz
            scale = abs(vz0 * df_dz) + abs(ax * df_dvx) + abs(ay * df_dvy) + abs(az * df_dvz) + 1e-30
            max_vl = max(max_vl, abs(res) / scale)

    assert np.isfinite(max_qn) and np.isfinite(max_Jx) and np.isfinite(max_Jy) and np.isfinite(max_P) and np.isfinite(max_vl)
    assert min_f > 0.0
    return max_qn, max_Jx, max_Jy, max_P, max_vl, min_f


# ==============================================================================
# 2. Macroscopic Criteria: Exact Quartics, Bounds, Expansions, Diamagnetic Cutoff
# ==============================================================================

def eval_macro(alpha, theta, b, rho):
    s1 = np.sin(alpha)
    s2 = np.sin(theta - alpha)
    EM = np.sqrt((b**3 * s1**3 * s2**3) / ((s1 + b * s2) * (b * s2 + rho * s1)))
    vA = np.sqrt(b * s1 * s2 * (s1 + b * s2) / (b * s2 + rho * s1))
    Dstar = b * s1 * s2 * (s1 + b * s2) * (b * s2 + rho * s1)
    lam_over_k = b * np.sin(theta) / np.sqrt(Dstar)
    return EM, vA, lam_over_k, Dstar


def solve_quartic_angle(kind, theta, b, rho):
    """Exact unique positive root of quartic P(u)=0 via companion matrix + Newton polish."""
    if abs(theta - np.pi) < 1e-12:
        return 0.5 * np.pi, 1.0
    ct, st = np.cos(theta), np.sin(theta)
    if kind == 'rate':
        coeffs = [3.0 * rho, 2.0 * (b * (1.0 + rho) + rho * ct), b**2 - rho,
                  -2.0 * b * (1.0 + rho + b * ct), -3.0 * b**2]
    elif kind == 'out':
        coeffs = [rho, 2.0 * b * rho, (b**2 - rho) + 2.0 * b * (rho - 1.0) * ct,
                  -2.0 * b, -b**2]
    elif kind == 'star':
        coeffs = [rho, 2.0 * (b * (1.0 + rho) - rho * ct), 3.0 * (b**2 - rho),
                  -2.0 * b * (1.0 + rho - b * ct), -b**2]
    else:
        raise ValueError(kind)
    roots = np.roots(coeffs)
    pos_real = [r.real for r in roots if abs(r.imag) < 1e-9 and r.real > 0.0]
    assert len(pos_real) == 1, f"Uniqueness failed for {kind}: {pos_real}"
    u = pos_real[0]
    for _ in range(6):
        p = (((coeffs[0] * u + coeffs[1]) * u + coeffs[2]) * u + coeffs[3]) * u + coeffs[4]
        dp = ((4 * coeffs[0] * u + 3 * coeffs[1]) * u + 2 * coeffs[2]) * u + coeffs[3]
        u -= p / dp
    return float(np.arctan2(u * st, 1.0 + u * ct)), float(u)


def solve_alpha_rate_eff(theta, b, rho, kappa_star):
    """Maximize diamagnetically modified rate EM_eff(alpha) = EM(alpha)*max(0, 1 - Lambda_*(alpha)^2)."""
    a_star, _ = solve_quartic_angle('star', theta, b, rho)
    _, _, lam_min, _ = eval_macro(a_star, theta, b, rho)
    if kappa_star * lam_min >= 1.0:
        return None, 0.0, (None, None)
    if kappa_star <= 0.0:
        a_r, _ = solve_quartic_angle('rate', theta, b, rho)
        em_r, _, _, _ = eval_macro(a_r, theta, b, rho)
        return a_r, float(em_r), (0.0, float(theta))

    def f_cut(a):
        _, _, lok, _ = eval_macro(a, theta, b, rho)
        return 1.0 - kappa_star * lok
    a_lo = brentq(f_cut, 1e-9 * theta, a_star, xtol=1e-13)
    a_hi = brentq(f_cut, a_star, (1.0 - 1e-9) * theta, xtol=1e-13)

    def neg_EMeff(a):
        em, _, lok, _ = eval_macro(a, theta, b, rho)
        return -(em * max(0.0, 1.0 - (kappa_star * lok)**2))
    res = minimize_scalar(neg_EMeff, bounds=(a_lo, a_hi), method='bounded', options={'xatol': 1e-13})
    return float(res.x), float(-res.fun), (float(a_lo), float(a_hi))


def third_order_expansions(theta, eb, er):
    """Exact 1st + 3rd order analytical expansions in (eb, er) = (ln b, ln rho)."""
    c = 1.0 / np.tan(0.5 * theta)
    st = np.sin(theta)
    d1_r = st / (4.0 * (5.0 + np.cos(theta))) * (2.0 * eb - er)
    d1_o = -st / 8.0 * er
    d1_s = -st / (4.0 * (3.0 - np.cos(theta))) * (2.0 * eb - er)

    xB_r, xr_r = eb - 2.0 * c * d1_r, eb - er - 2.0 * c * d1_r
    A_r = 0.5 * (5.0 + np.cos(theta))
    d3_r = ((4.0 / 3.0) * d1_r**3 - 0.5 * st * ((1.0 / 3.0) * c * (1.0 + c**2) * d1_r**3 + (1.0 / 48.0) * (xB_r**3 + xr_r**3))) / A_r

    xB_o, xr_o = eb - 2.0 * c * d1_o, eb - er - 2.0 * c * d1_o
    d3_o = ((4.0 / 3.0) * d1_o**3 + st * (1.0 / 48.0) * (xB_o**3 - xr_o**3)) / 2.0

    xB_s, xr_s = eb - 2.0 * c * d1_s, eb - er - 2.0 * c * d1_s
    A_s = 0.5 * (3.0 - np.cos(theta))
    d3_s = ((4.0 / 3.0) * d1_s**3 + 0.5 * st * ((1.0 / 3.0) * c * (1.0 + c**2) * d1_s**3 + (1.0 / 48.0) * (xB_s**3 + xr_s**3))) / A_s
    return d1_r + d3_r, d1_o + d3_o, d1_s + d3_s


# ==============================================================================
# 3. Spectral Chebyshev Two-Fluid Hall/KAW Tearing Solver & Outer Newcomb Delta'
# ==============================================================================

def cheb_diff_matrix(N):
    x = np.cos(np.pi * np.arange(N + 1) / N)
    c = np.ones(N + 1)
    c[0] = 2.0
    c[-1] = 2.0
    c = c * ((-1.0) ** np.arange(N + 1))
    X = np.tile(x[:, None], (1, N + 1))
    dX = X - X.T
    D = np.outer(c, 1.0 / c) / (dX + np.eye(N + 1))
    D = D - np.diag(np.sum(D, axis=1))
    return x, D


def mapped_grid_log(N, zs, Zmax=18.0, delta0=5e-4):
    """Mapped sinh-Chebyshev grid with exact analytical chain-rule D1 and D2."""
    xi, D1_xi = cheb_diff_matrix(N)
    D2_xi = D1_xi @ D1_xi
    lam = np.arcsinh(Zmax / delta0)
    z = zs + delta0 * np.sinh(lam * xi)
    zp = delta0 * lam * np.cosh(lam * xi)
    zpp = delta0 * (lam**2) * np.sinh(lam * xi)
    D1 = (1.0 / zp)[:, None] * D1_xi
    D2 = (1.0 / zp**2)[:, None] * D2_xi - (zpp / zp**3)[:, None] * D1_xi
    return z, D1, D2


def robin_diff_mats(D1, D2, k):
    """
    Eliminate boundary nodes z[0] = zs + Zmax and z[N] = zs - Zmax under exact
    free-space exponential-decay Robin boundary conditions:
      u'(+Zmax) + k * u(+Zmax) = 0  (row 0),
      u'(-Zmax) - k * u(-Zmax) = 0  (row N).
    """
    N = D1.shape[0] - 1
    sl = slice(1, N)
    ib = [0, N]
    B_bc = np.array([
        [D1[0, 0] + k, D1[0, N]],
        [D1[N, 0],     D1[N, N] - k],
    ], dtype=float)
    C_bc = D1[ib, sl]
    E_bc = -np.linalg.solve(B_bc, C_bc)
    D1_r = D1[sl, sl] + D1[sl, ib] @ E_bc
    D2_r = D2[sl, sl] + D2[sl, ib] @ E_bc
    return D1_r, D2_r


def compute_delta_prime_general(BL_fn, BLp_fn, BLpp_fn, zs, k, Zmax=14.0, eps=1e-4):
    # Prevent exp(k*Zmax) overflow at large k while ensuring exp(-k*Zmax) <= 1e-6
    z_eff = min(Zmax, max(5.0, 14.0 / max(k, 1.0)))
    a_s = BLpp_fn(zs) / BLp_fn(zs)
    def rhs(z, y):
        return [y[1], (k**2 + BLpp_fn(z) / BL_fn(z)) * y[0]]
    sol_p = solve_ivp(rhs, [zs + z_eff, zs + eps], [1.0, -k], rtol=1e-10, atol=1e-12)
    r_p = sol_p.y[1, -1] / sol_p.y[0, -1]
    c_p = (r_p * (1.0 + a_s * eps * np.log(eps)) - a_s * (np.log(eps) + 1.0)) / (1.0 - r_p * eps)
    sol_m = solve_ivp(rhs, [zs - z_eff, zs - eps], [1.0, +k], rtol=1e-10, atol=1e-12)
    r_m = sol_m.y[1, -1] / sol_m.y[0, -1]
    c_m = (r_m * (1.0 - a_s * eps * np.log(eps)) - a_s * (np.log(eps) + 1.0)) / (1.0 + r_m * eps)
    return float(c_p - c_m), float(a_s)


def compute_delta_prime_eq(eq, alpha, k, Zmax=14.0, eps=1e-4, rtol=1e-8, atol=1e-10):
    zs = eq.find_zs(alpha)
    delta = alpha - 0.5 * eq.theta
    cd, sd = np.cos(delta), np.sin(delta)
    f_s = eq.eval_fields(zs)
    BLp_s = float(f_s['Bxp'][0] * cd + f_s['Byp'][0] * sd)
    BLpp_s = float(f_s['Bxpp'][0] * cd + f_s['Bypp'][0] * sd)
    a_s = BLpp_s / BLp_s
    z_eff = min(Zmax, max(5.0, 14.0 / max(k, 1.0)))
    sol_p, sol_m = eq.sol_p.sol, eq.sol_m.sol
    Z_sh = eq.Z_shoot
    Ph1, Ph2 = eq.Ph1, eq.Ph2
    k2 = k * k
    def rhs(z, y):
        if z >= 0.0:
            yp = sol_p(z if z <= Z_sh else Z_sh)
        else:
            yp = sol_m(z if z >= -Z_sh else -Z_sh)
        Ax, Ay, By, mBx = yp[0], yp[1], yp[2], yp[3]
        Bx = -mBx
        _, _, _, d2P_dAx2, d2P_dAxAy, d2P_dAy2 = eq._P_and_derivs(Ax, Ay, Ph1, Ph2)
        Bypp = -(d2P_dAx2 * By - d2P_dAxAy * Bx)
        Bxpp = +(d2P_dAxAy * By - d2P_dAy2 * Bx)
        BL = Bx * cd + By * sd
        BLpp = Bxpp * cd + Bypp * sd
        return [y[1], (k2 + BLpp / BL) * y[0]]
    sp = solve_ivp(rhs, [zs + z_eff, zs + eps], [1.0, -k], rtol=rtol, atol=atol)
    r_p = sp.y[1, -1] / sp.y[0, -1]
    c_p = (r_p * (1.0 + a_s * eps * np.log(eps)) - a_s * (np.log(eps) + 1.0)) / (1.0 - r_p * eps)
    sm = solve_ivp(rhs, [zs - z_eff, zs - eps], [1.0, +k], rtol=rtol, atol=atol)
    r_m = sm.y[1, -1] / sm.y[0, -1]
    c_m = (r_m * (1.0 - a_s * eps * np.log(eps)) - a_s * (np.log(eps) + 1.0)) / (1.0 + r_m * eps)
    return float(c_p - c_m), zs, BLp_s, float(a_s)


def choose_spectral_params(de_loc, k):
    """Select well-conditioned inner grid scale delta0 from LOCAL de(zs) = de1/sqrt(n0(zs))."""
    delta0 = max(8.0e-7, min(0.05, 0.18 * (de_loc ** 1.5)))
    Zmax = 10.0 if k >= 1.2 else 22.0
    return delta0, Zmax


def solve_gamma0_from_eval(ev_fn, zs, k, di1=0.5, mi_me=100.0, N=90, Zmax=None, delta0=None, use_robin=True):
    if N % 2 == 1:
        N += 1  # Ensure even N so xi=0 (z=zs) is always an exact collocation node
    de1 = di1 / np.sqrt(mi_me)
    if delta0 is None or Zmax is None:
        _, _, _, _, n0_s_arr, _, _, _, _ = ev_fn(np.array([zs]))
        de_loc = de1 / np.sqrt(max(float(n0_s_arr[0]), 1e-6))
        d0_def, zm_def = choose_spectral_params(de_loc, k)
        if delta0 is None:
            delta0 = d0_def
        if Zmax is None:
            Zmax = zm_def
    z, D1, D2 = mapped_grid_log(N, zs, Zmax=Zmax, delta0=delta0)
    BL, BM, BLpp, _, n0, n0p, P0, _, _ = ev_fn(z)

    sl = slice(1, N)
    M = N - 1
    if use_robin:
        D1i, D2i = robin_diff_mats(D1, D2, k)
    else:
        D1i, D2i = D1[sl, sl], D2[sl, sl]
    I = np.eye(M)
    BL_i, BM_i, BLpp_i = BL[sl], BM[sl], BLpp[sl]
    n0_i, n0p_i, P0_i = n0[sl], n0p[sl], P0[sl]

    Lap = D2i - (k**2) * I
    L_vort = (n0_i[:, None]) * D2i + (n0p_i[:, None]) * D1i - ((k**2) * n0_i)[:, None] * I
    L_mag = (BL_i[:, None]) * Lap - np.diag(BLpp_i)
    L_in = I - (((de1**2) / n0_i)[:, None]) * Lap
    kc = 1.0 + (BM_i**2) / P0_i

    # Row-equilibrate L_vort and factor out k^2 to solve directly for (gamma0/k)^2
    sv = 1.0 / np.max(np.abs(L_vort), axis=1)
    X = np.linalg.solve(sv[:, None] * L_vort, sv[:, None] * L_mag)
    RHS_s = -(BL_i[:, None] * X) + (di1**2) * ((BL_i / (n0_i**2 * kc))[:, None] * L_mag)
    lams, vecs = eig(RHS_s, L_in)
    iz0 = int(np.argmin(np.abs(z[sl] - zs)))
    # Physical bounds: gamma0/k < vA_max, fundamental tearing psi(z) has <= 2 sign changes,
    # and psi(zs)/max|psi| scales ~ 1/Delta' ~ k at small k
    vA_max_sq = max(1.0, float(np.max((BL_i**2 + BM_i**2) / n0_i)))
    loc_thresh = max(2e-4, min(5e-3, 0.4 * k))
    lam_max = 0.0
    for idx in range(len(lams)):
        lam = lams[idx]
        if (not np.isfinite(lam) or lam.real <= lam_max or lam.real >= vA_max_sq
                or abs(lam.imag) > 1e-4 * abs(lam.real)):
            continue
        vec = vecs[:, idx]
        ipk = int(np.argmax(np.abs(vec)))
        if abs(vec[ipk]) == 0.0:
            continue
        vr = np.real(vec / vec[ipk])
        v = np.abs(vr)
        if v[iz0] < loc_thresh:
            continue
        vr_sig = vr[v > 1e-4]
        if len(vr_sig) > 1 and int(np.sum(np.diff(np.sign(vr_sig)) != 0)) > 2:
            continue
        lam_max = float(lam.real)
    g0 = float(k * np.sqrt(max(0.0, lam_max)))
    return g0 if g0 > 1e-13 else 0.0


def solve_3field_drift_full(eq, alpha, k, di1=0.5, mi_me=100.0, N=86, Zmax=None,
                            delta0=None, drift_source='vlasov_fluid', use_robin=True):
    """Direct 3M x 3M complex drift-tearing generalized eigenvalue problem (constant omega_*(z_s), free-space Robin BC)."""
    if N % 2 == 1:
        N += 1  # Ensure even N so z=zs is an exact collocation node
    zs = eq.find_zs(alpha)
    de1 = di1 / np.sqrt(mi_me)
    ev = eq.projected_eval(alpha, di1=di1, diamag_mode=drift_source)
    _, _, _, _, n0_s_arr, _, _, vi_s, ve_s = ev(np.array([zs]))
    de_loc = de1 / np.sqrt(max(float(n0_s_arr[0]), 1e-6))
    d0_def, zm_def = choose_spectral_params(de_loc, k)
    if delta0 is None:
        delta0 = d0_def
    if Zmax is None:
        Zmax = zm_def
    z, D1, D2 = mapped_grid_log(N, zs, Zmax=Zmax, delta0=delta0)
    BL, BM, BLpp, _, n0, n0p, P0, _, _ = ev(z)
    wi_s, we_s = k * float(vi_s[0]), k * float(ve_s[0])

    sl = slice(1, N)
    M = N - 1
    if use_robin:
        D1i, D2i = robin_diff_mats(D1, D2, k)
    else:
        D1i, D2i = D1[sl, sl], D2[sl, sl]
    I = np.eye(M)
    BL_i, BM_i, BLpp_i = BL[sl], BM[sl], BLpp[sl]
    n0_i, n0p_i, P0_i = n0[sl], n0p[sl], P0[sl]

    Lap = D2i - (k**2) * I
    L_vort = (n0_i[:, None]) * D2i + (n0p_i[:, None]) * D1i - ((k**2) * n0_i)[:, None] * I
    L_mag = (BL_i[:, None]) * Lap - np.diag(BLpp_i)
    L_in = I - (((de1**2) / n0_i)[:, None]) * Lap
    kc = 1.0 + (BM_i**2) / P0_i

    sv = 1.0 / np.max(np.abs(L_vort), axis=1)
    A = np.zeros((3 * M, 3 * M))
    B = np.zeros((3 * M, 3 * M))
    B[0:M, M:2*M] = sv[:, None] * L_vort
    A[0:M, M:2*M] = wi_s * (sv[:, None] * L_vort)
    A[0:M, 0:M]   = -k * (sv[:, None] * L_mag)
    B[M:2*M, 0:M]     = L_in
    A[M:2*M, 0:M]     = we_s * L_in
    A[M:2*M, M:2*M]   = -np.diag(k * BL_i)
    A[M:2*M, 2*M:3*M] = np.diag(k * di1 * BL_i / n0_i)
    B[2*M:3*M, 2*M:3*M] = np.diag(kc)
    A[2*M:3*M, 2*M:3*M] = np.diag(wi_s * kc)
    A[2*M:3*M, 0:M]     = -((k * di1 / n0_i)[:, None]) * L_mag

    vals, vecs = eig(A, B)
    iz0 = int(np.argmin(np.abs(z[sl] - zs)))
    best_w = 0.0 + 0.0j
    for idx in range(len(vals)):
        w = vals[idx]
        if not np.isfinite(w) or abs(w) >= 1e3 or w.imag <= best_w.imag:
            continue
        # Exclude oscillatory Alfvén/whistler boundary modes (Re[-(w-we)(w-wi)] < 0)
        lam_eff = -(w - we_s) * (w - wi_s)
        if lam_eff.real <= 0.0 or abs(lam_eff.imag) > 1e-4 * lam_eff.real:
            continue
        psi_v = np.abs(vecs[0:M, idx])
        pmax = float(np.max(psi_v))
        if pmax > 0.0 and psi_v[iz0] / pmax >= 1e-3:
            best_w = w
    return best_w, wi_s, we_s


def solve_tearing_at_alpha_dual(eq, alpha, di1=0.5, mi_me=100.0, N=86,
                                k_grid=(0.0004, 0.0010, 0.0025, 0.006, 0.014, 0.028, 0.065, 0.16, 0.40, 0.95, 1.90, 2.85, 4.00),
                                refine_k=True):
    """
    Maximize bare gamma0 and BOTH drift-tearing closures ('vlasov_fluid' and 'grad_beta')
    under exact free-space Robin BCs over an extended logarithmic k_grid spanning [0.0004, 4.0],
    with local k refinement down to 0.00015 so no reported maximum is clipped at a grid boundary.
    """
    zs = eq.find_zs(alpha)
    ev_vf = eq.projected_eval(alpha, di1=di1, diamag_mode='vlasov_fluid')
    ev_gb = eq.projected_eval(alpha, di1=di1, diamag_mode='grad_beta')
    _, _, _, _, _, _, _, vi_vf, ve_vf = ev_vf(np.array([zs]))
    _, _, _, _, _, _, _, vi_gb, ve_gb = ev_gb(np.array([zs]))
    dv_vf = float(ve_vf[0] - vi_vf[0])
    dv_gb = float(ve_gb[0] - vi_gb[0])

    cache = {}
    def eval_k(k):
        kr = round(float(k), 7)
        if kr not in cache:
            g0 = solve_gamma0_from_eval(ev_vf, zs, kr, di1=di1, mi_me=mi_me, N=N)
            if refine_k and 0.0 < g0 < 3e-6:
                if kr > 2.5:
                    g0 = 0.0
                else:
                    dp_chk, _, _, _ = compute_delta_prime_eq(eq, alpha, kr)
                    if dp_chk <= 0.0:
                        g0 = 0.0
            gd_vf = float(np.sqrt(max(0.0, g0**2 - (0.5 * kr * dv_vf)**2)))
            gd_gb = float(np.sqrt(max(0.0, g0**2 - (0.5 * kr * dv_gb)**2)))
            cache[kr] = (g0, gd_vf, gd_gb)
        return cache[kr]

    for k in k_grid:
        eval_k(k)

    if refine_k:
        for idx_m in (0, 1, 2):
            best_k, best_vals = max(cache.items(), key=lambda kv: kv[1][idx_m])
            if best_vals[idx_m] > 0.0:
                k_lo = max(0.00015, best_k * 0.45)
                k_hi = best_k * 1.90
                for kf in np.geomspace(k_lo, k_hi, 7):
                    eval_k(kf)

    k0, v0 = max(cache.items(), key=lambda kv: kv[1][0])
    kvf, vvf = max(cache.items(), key=lambda kv: kv[1][1])
    kgb, vgb = max(cache.items(), key=lambda kv: kv[1][2])
    return (v0[0], k0), (vvf[1], kvf), (vgb[2], kgb), zs


def find_tearing_peaks_dual(eq, di1=0.5, mi_me=100.0, N=104, k_grid=None):
    """
    Find peak angles and interior optimal wavenumbers under exact free-space Robin BCs for:
      - bare gamma0 (no diamagnetic drift)
      - drifted gamma_drift under 'vlasov_fluid' (P0'/B_M)
      - drifted gamma_drift under 'grad_beta' ((1+beta) P0'/B_M)
    Uses fast coarse scan followed by high-resolution angle & k polish at candidate peaks.
    """
    if k_grid is None:
        k_grid = (0.0004, 0.0010, 0.0025, 0.006, 0.014, 0.028, 0.065, 0.16, 0.40, 0.95, 1.90, 2.85, 4.00)
    th_deg = eq.theta_deg
    zP, aP, dP, _ = eq.find_pressure_peak()
    aP_deg = float(np.rad2deg(aP))
    N_coarse = 96 if N >= 150 else 86  # Even N ensures z=zs is always a collocation node

    # Check whether alpha_P is outer-MHD unstable down to k=0.001 (always true in unbounded free space)
    dp_aP, _, _, _ = compute_delta_prime_eq(eq, aP, 0.001)
    aP_unstable = (dp_aP > 0.0)

    scan_deg = list(np.linspace(0.10 * th_deg, 0.88 * th_deg, 15))
    scan_deg.append(0.5 * th_deg)
    if aP_unstable:
        if 0.05 * th_deg < aP_deg - 1.5:
            scan_deg.append(aP_deg - 1.5)
        if aP_deg + 1.5 < 0.95 * th_deg:
            scan_deg.append(aP_deg + 1.5)
    scan_deg = [float(x) for x in sorted(set(round(x, 4) for x in scan_deg if 0.05 * th_deg < x < 0.95 * th_deg))]
    if aP_unstable and 0.05 * th_deg < aP_deg < 0.95 * th_deg:
        scan_deg.append(aP_deg)  # keep exact unrounded alpha_P!

    rows_c = {}
    def eval_coarse(ad):
        key = ad if abs(ad - aP_deg) < 1e-12 else round(float(ad), 4)
        if key not in rows_c:
            r0, rvf, rgb, zs = solve_tearing_at_alpha_dual(
                eq, np.deg2rad(key), di1=di1, mi_me=mi_me, N=N_coarse, k_grid=k_grid, refine_k=False
            )
            rows_c[key] = (key, r0[0], r0[1], rvf[0], rvf[1], rgb[0], rgb[1], zs)
        return rows_c[key]

    for ad in scan_deg:
        eval_coarse(ad)

    def pick_best(vals, idx_g):
        gmax = max(r[idx_g] for r in vals)
        cands = [r for r in vals if r[idx_g] >= gmax * (1.0 - 1e-6) - 1e-15]
        return min(cands, key=lambda r: r[0])

    def pick_verified_coarse(idx_g, idx_k):
        """Boyd N-drift filter: verify winning coarse peak against N_chk = max(N_coarse+24, 120) to reject spurious coarse modes."""
        N_chk = max(N_coarse + 24, 120)
        for _ in range(len(rows_c)):
            pk = pick_best(rows_c.values(), idx_g)
            if pk[idx_g] <= 0.0 or abs(pk[0] - aP_deg) < 1e-12:
                return pk
            al_pk = np.deg2rad(pk[0])
            ev_pk = eq.projected_eval(al_pk, di1=di1, diamag_mode='vlasov_fluid')
            g0_chk = solve_gamma0_from_eval(ev_pk, pk[7], pk[idx_k], di1=di1, mi_me=mi_me, N=N_chk)
            # Re-verify peak bare growth rate at k_win; spurious Chebyshev modes collapse under +24 refinement
            g0_lo = solve_gamma0_from_eval(ev_pk, pk[7], pk[idx_k], di1=di1, mi_me=mi_me, N=N_coarse)
            if g0_chk > 0.0 and abs(g0_chk - g0_lo) / max(g0_chk, g0_lo) < 0.15:
                return pk
            # Replace spurious coarse entry with converged N_chk evaluation and re-pick
            r0, rvf, rgb, zs = solve_tearing_at_alpha_dual(
                eq, al_pk, di1=di1, mi_me=mi_me, N=N_chk, k_grid=k_grid, refine_k=False
            )
            rows_c[pk[0]] = (pk[0], r0[0], r0[1], rvf[0], rvf[1], rgb[0], rgb[1], zs)
        return pick_best(rows_c.values(), idx_g)

    refined_centers = []
    for idx_g, idx_k, span in ((1, 2, 4.0), (3, 4, 3.5), (5, 6, 3.5)):
        pk = pick_verified_coarse(idx_g, idx_k)
        if pk[idx_g] > 0.0 and abs(pk[0] - aP_deg) > 0.3 and all(abs(pk[0] - c) > 0.6 for c in refined_centers):
            refined_centers.append(pk[0])
            for ad in np.linspace(max(0.05 * th_deg, pk[0] - span), min(0.95 * th_deg, pk[0] + span), 7):
                eval_coarse(float(ad))

    best0_c = pick_verified_coarse(1, 2)
    bestvf_c = pick_verified_coarse(3, 4)
    bestgb_c = pick_verified_coarse(5, 6)

    cand_angles = [best0_c[0], bestvf_c[0], bestgb_c[0]]
    if aP_unstable and 0.05 * th_deg < aP_deg < 0.95 * th_deg:
        cand_angles.append(aP_deg)
    uniq_cands = []
    for ad in cand_angles:
        if 0.04 * th_deg < ad < 0.96 * th_deg and all(abs(ad - u) > 1e-9 for u in uniq_cands):
            uniq_cands.append(ad)

    rows_f = {}
    for ad in uniq_cands:
        r0, rvf, rgb, zs = solve_tearing_at_alpha_dual(
            eq, np.deg2rad(ad), di1=di1, mi_me=mi_me, N=N, k_grid=k_grid, refine_k=True
        )
        rows_f[ad] = (ad, r0[0], r0[1], rvf[0], rvf[1], rgb[0], rgb[1], zs)

    best0 = pick_best(rows_f.values(), 1)
    best_vf = pick_best(rows_f.values(), 3)
    best_gb = pick_best(rows_f.values(), 5)
    return best0, best_vf, best_gb, (zP, aP_deg, np.rad2deg(dP))


# ==============================================================================
# 4. Asymmetric Uniform-T Tanh Fluid Profiles (for Liu et al. 2018 comparison)
# ==============================================================================

def build_liu2018_tanh_profile(mode_prof, rho=3.0, di1=1.0 / 0.8, tau=1.0):
    """
    Fluid-pressure-balanced asymmetric tanh current-sheet profiles matching Liu et al. (2018)
    asymptotic geometry (box-frame B1=(+1.5,1)/sqrt(3.25), B2=(-0.5,1)/sqrt(3.25) =>
    b = sqrt(1.25/3.25) = 0.6202, theta = arctan(1.5)+arctan(0.5) = 82.875 deg, rho = 3)
    with uniform total temperature T0 (fixing beta1 = (1-b^2)/(rho-1) = 0.3077):
      - 'const_By_unifT': constant box-frame By0 = 1/sqrt(3.25), Bx0 = (tanh(z)+0.5)/sqrt(3.25);
                          has an interior pressure peak at Bx0=0 (alpha_P = 56.31 deg).
      - 'mono_P_unifT':   monotonic density n(z) = 0.5*(1+rho) + 0.5*(1-rho)*tanh(z) and
                          By0(z) = sqrt(2*(P_tot - n(z)*T0) - Bx0(z)^2); strictly monotonic
                          P0(z) with NO interior pressure peak (P0'(z) < 0 everywhere).
    """
    B1_norm = np.sqrt(3.25)
    b_ex = np.sqrt(1.25 / 3.25)
    th_ex = np.arctan(1.5) + np.arctan(0.5)
    phi_rot = np.arctan(1.5) - 0.5 * th_ex
    beta1_u = (1.0 - b_ex**2) / (rho - 1.0)
    P1 = 0.5 * beta1_u
    P_tot = P1 + 0.5
    T0 = P1
    cp, sp = np.cos(phi_rot), np.sin(phi_rot)
    fi, fe = tau / (1.0 + tau), 1.0 / (1.0 + tau)

    def fields(z_in):
        z = np.atleast_1d(np.asarray(z_in, dtype=float))
        thz = np.tanh(z)
        s2 = 1.0 / np.cosh(z)**2
        Bx0 = (thz + 0.5) / B1_norm
        Bx0p = s2 / B1_norm
        Bx0pp = -2.0 * thz * s2 / B1_norm

        if mode_prof == 'const_By_unifT':
            By0 = np.full_like(z, 1.0 / B1_norm)
            By0p = np.zeros_like(z)
            By0pp = np.zeros_like(z)
            P0 = P_tot - 0.5 * (Bx0**2 + By0**2)
            P0p = -(Bx0 * Bx0p + By0 * By0p)
            n0 = P0 / T0
            n0p = P0p / T0
        elif mode_prof == 'mono_P_unifT':
            n0 = 0.5 * (1.0 + rho) + 0.5 * (1.0 - rho) * thz
            n0p = 0.5 * (1.0 - rho) * s2
            n0pp = -(1.0 - rho) * thz * s2
            P0 = n0 * T0
            P0p = n0p * T0
            P0pp = n0pp * T0
            By0_sq = 2.0 * (P_tot - P0) - Bx0**2
            assert np.all(By0_sq > 0.0)
            By0 = np.sqrt(By0_sq)
            By0p = -(P0p + Bx0 * Bx0p) / By0
            By0pp = -(P0pp + Bx0p**2 + Bx0 * Bx0pp + By0p**2) / By0
        else:
            raise ValueError(mode_prof)

        Bx = cp * Bx0 - sp * By0
        By = sp * Bx0 + cp * By0
        Bxp = cp * Bx0p - sp * By0p
        Byp = sp * Bx0p + cp * By0p
        Bxpp = cp * Bx0pp - sp * By0pp
        Bypp = sp * Bx0pp + cp * By0pp
        Bmag = np.sqrt(Bx**2 + By**2)
        Bmagp = (Bx * Bxp + By * Byp) / Bmag
        return dict(Bx=Bx, By=By, Bxp=Bxp, Byp=Byp, Bxpp=Bxpp, Bypp=Bypp,
                    n0=n0, n0p=n0p, P0=P0, P0p=P0p, Bmag=Bmag, Bmagp=Bmagp,
                    Pi=fi*P0, Pe=fe*P0, Pip=fi*P0p, Pep=fe*P0p,
                    Jxi=-fi*Byp, Jyi=fi*Bxp, Jxe=-fe*Byp, Jye=fe*Bxp)

    def find_zs(alpha):
        delta = alpha - 0.5 * th_ex
        cd, sd = np.cos(delta), np.sin(delta)
        return float(brentq(lambda z: float(fields(z)['Bx'][0] * cd + fields(z)['By'][0] * sd), -12.0, 12.0, xtol=1e-13))

    def projected_eval(alpha, diamag_mode='vlasov_fluid'):
        delta = alpha - 0.5 * th_ex
        cd, sd = np.cos(delta), np.sin(delta)
        def ev(z):
            f = fields(z)
            BL = f['Bx'] * cd + f['By'] * sd
            BM = -f['Bx'] * sd + f['By'] * cd
            BMp = -f['Bxp'] * sd + f['Byp'] * cd
            BLpp = f['Bxpp'] * cd + f['Bypp'] * sd
            n0, n0p, P0 = f['n0'], f['n0p'], f['P0']
            if diamag_mode == 'vlasov_fluid':
                JiL = f['Jxi'] * cd + f['Jyi'] * sd
                JeL = f['Jxe'] * cd + f['Jye'] * sd
                viL = +di1 * JiL / n0
                veL = -di1 * JeL / n0
            elif diamag_mode == 'grad_beta':
                B2 = f['Bmag']**2
                B3 = B2 * f['Bmag']
                viL = +di1 * (BM / n0) * (f['Pip'] / B2 - 2.0 * f['Pi'] * f['Bmagp'] / B3)
                veL = -di1 * (BM / n0) * (f['Pep'] / B2 - 2.0 * f['Pe'] * f['Bmagp'] / B3)
            return BL, BM, BLpp, BMp, n0, n0p, P0, viL, veL
        return ev

    return fields, find_zs, projected_eval, th_ex, b_ex, beta1_u


# ==============================================================================
# 5. Main Verification Suite
# ==============================================================================

def main():
    t0 = time.time()
    print("=" * 96)
    print("PC-002650 STANDALONE VERIFICATION SUITE (REVISED)")
    print("=" * 96)

    # ------------------------------------------------------------------
    # BLOCK 1: 4-Population Vlasov-Maxwell Equilibrium, Existence Bounds & 3D Moments
    # ------------------------------------------------------------------
    print("\n[BLOCK 1] 4-Population Vlasov-Maxwell Equilibrium, Existence Guard & 3D Velocity Moments")
    eq_cases_vlasov = [
        ("Magnetopause (tau1=2, tau2=4)", 0.4, 10.0,  90.0, 0.5, 2.0, 4.0, 3.0, 0.10),
        ("High-shear MP (th=150)",        0.4, 10.0, 150.0, 0.5, 1.0, 1.0, 1.0, 0.02),
        ("Extreme asymm (b=0.2, th=170)", 0.2, 20.0, 170.0, 0.5, 1.0, 1.0, 1.0, 0.008),
    ]
    for label, b, rho, th_deg, beta1, t1, t2, th_tau, di1_q in eq_cases_vlasov:
        cw_use = 0.15 if th_deg >= 165.0 else None
        eq = ExactAsymVlasovEquil(b=b, rho=rho, theta_deg=th_deg, beta1=beta1,
                                  tau1=t1, tau2=t2, tauh=th_tau, cw=cw_use)
        lhs, rhs, Lmin, ok = eq.vlasov_existence_margin(di1_q)
        assert ok
        qn, jx, jy, pe, vl, min_f = verify_vlasov_3d_moments(eq, di1=di1_q, mi_me=100.0, n_gh=64)
        assert eq.shoot_err_Bx < 1e-12 and eq.shoot_err_By < 1e-8
        assert qn < 1e-14 and jx < 1e-12 and jy < 1e-12 and pe < 1e-11 and vl < 1e-9 and min_f > 0.0
        print(f"  {label:30s}: L={1/di1_q:5.1f} > Lmin={Lmin:5.2f} | Ph=({eq.Ph1:.5f},{eq.Ph2:.5f}) By0={eq.By0:.5f} | "
              f"shoot=({eq.shoot_err_Bx:.1e},{eq.shoot_err_By:.1e}) | qn={qn:.1e} J=({jx:.1e},{jy:.1e}) P={pe:.1e} Vl={vl:.1e}")

    # Explicitly confirm the existence guard traps invalid L <= L_min (never silently returns NaN)
    eq_trap = ExactAsymVlasovEquil(b=0.4, rho=10.0, theta_deg=90.0, beta1=0.5)
    lhs_t, rhs_t, Lmin_t, ok_t = eq_trap.vlasov_existence_margin(di1=0.5)
    assert not ok_t
    caught_invalid = False
    try:
        eq_trap.eval_f_s(0.0, 0.0, 0.0, 0.0, 'i', di1=0.5)
    except ValueError:
        caught_invalid = True
    assert caught_invalid, "Existence guard failed to reject invalid L <= L_min!"
    # Also check cw=0.50 upper bound at theta=150 deg (shows even larger cw cannot reach L=2 d_i)
    eq_cw50 = ExactAsymVlasovEquil(b=0.4, rho=10.0, theta_deg=150.0, beta1=0.5, cw=0.50)
    _, _, Lmin_cw50, _ = eq_cw50.vlasov_existence_margin(di1=0.5)
    print(f"  Existence guard verified: b=0.4,rho=10,th=90 at L=2.0 d_i raises ValueError (A_w/di1={lhs_t:.4f} <= {rhs_t:.4f}, L_min={Lmin_t:.2f} d_i).")
    print(f"  High-shear cw sensitivity (b=0.4,rho=10,th=150): default cw=0.1206 => L_min=22.89 d_i; cw=0.50 => L_min={Lmin_cw50:.2f} d_i (still > 2 d_i).")

    # ------------------------------------------------------------------
    # BLOCK 2: Macroscopic Exact Theorems (Quartics, Uniqueness, Bounds, Expansions)
    # ------------------------------------------------------------------
    print("\n[BLOCK 2] Macroscopic Quartics, Uniqueness, Bisector Conditions, Bounds & Expansions")
    max_dev_r = max_dev_s = 0.0
    max_viol_r = max_viol_o = max_viol_s = -1.0
    n_checked = 0
    for th_deg in [10, 30, 60, 90, 120, 150, 175]:
        th = np.deg2rad(th_deg)
        bnd15 = 0.5 * np.arcsin(0.5 * np.sin(th))
        grid = np.linspace(1e-6 * th, (1.0 - 1e-6) * th, 1001)
        for b in [0.005, 0.05, 0.2, 0.5, 0.8, 1.0]:
            for rho in [0.005, 0.05, 0.25, 0.5, 1.0, 2.0, 10.0, 100.0, 1000.0]:
                n_checked += 1
                bnd_o = 0.5 * np.arcsin(abs(np.sqrt(rho) - 1.0) / (np.sqrt(rho) + 1.0) * np.sin(th))
                EM_g, vA_g, _, Ds_g = eval_macro(grid, th, b, rho)
                for y_g, kind in [(EM_g, 'rate'), (vA_g, 'out'), (Ds_g, 'star')]:
                    n_loc = int(np.sum((y_g[1:-1] > y_g[:-2]) & (y_g[1:-1] >= y_g[2:])))
                    assert n_loc == 1, f"Non-unimodal {kind} at th={th_deg}, b={b}, rho={rho}"
                ar, _ = solve_quartic_angle('rate', th, b, rho)
                ao, _ = solve_quartic_angle('out',  th, b, rho)
                as_, _ = solve_quartic_angle('star', th, b, rho)
                dr, do, ds = abs(ar - 0.5 * th), abs(ao - 0.5 * th), abs(as_ - 0.5 * th)
                max_dev_r = max(max_dev_r, np.rad2deg(dr))
                max_dev_s = max(max_dev_s, np.rad2deg(ds))
                max_viol_r = max(max_viol_r, dr - bnd15)
                max_viol_o = max(max_viol_o, do - bnd_o)
                max_viol_s = max(max_viol_s, ds - bnd15)
    assert max_viol_r < 0.0 and max_viol_s < 0.0 and max_viol_o <= 1e-12
    print(f"  Unimodality & Descartes uniqueness verified across {n_checked} (b,rho,theta) configs (0 violations).")
    print(f"  Max observed |delta_rate| = {max_dev_r:.6f} deg (< 15 deg), |delta_star| = {max_dev_s:.6f} deg (< 15 deg).")
    print(f"  Max bound violations (rate, out, star) = ({max_viol_r:.2e}, {max_viol_o:.2e}, {max_viol_s:.2e}).")

    max_bis_err = 0.0
    for th_deg in [30, 90, 150]:
        th = np.deg2rad(th_deg)
        for b in [0.2, 0.5, 0.8]:
            ar, _ = solve_quartic_angle('rate', th, b, b**2)
            as_, _ = solve_quartic_angle('star', th, b, b**2)
            ao, _ = solve_quartic_angle('out',  th, b, 1.0)
            max_bis_err = max(max_bis_err, abs(ar - 0.5 * th), abs(as_ - 0.5 * th), abs(ao - 0.5 * th))
    assert max_bis_err < 1e-14
    print(f"  Exact bisector conditions (rho=b^2 for rate/star; rho=1 for out): max |delta| = {max_bis_err:.2e} rad.")

    th90 = np.deg2rad(90.0)
    r5_vals = []
    for eps in [1e-1, 1e-2]:
        eb, er = -eps, 1.7 * eps
        b, rho = np.exp(eb), np.exp(er)
        ar, _ = solve_quartic_angle('rate', th90, b, rho)
        ao, _ = solve_quartic_angle('out',  th90, b, rho)
        as_, _ = solve_quartic_angle('star', th90, b, rho)
        pr, po, ps = third_order_expansions(th90, eb, er)
        r5 = ((ar - 0.5 * th90 - pr) / eps**5, (ao - 0.5 * th90 - po) / eps**5, (as_ - 0.5 * th90 - ps) / eps**5)
        r5_vals.append(r5)
        print(f"  3rd-order (ln b, ln rho) O(eps^5) coeffs at th=90, eps={eps:.0e}: rate={r5[0]:+.5f}, out={r5[1]:+.5f}, star={r5[2]:+.5f}")
    assert abs(r5_vals[0][0] - r5_vals[1][0]) < 1e-3 and abs(r5_vals[0][1] - r5_vals[1][1]) < 1e-3

    # ------------------------------------------------------------------
    # BLOCK 3: Universal Lambda*(theta/2) = 1/sqrt(3) Crossing & Survival Window
    # ------------------------------------------------------------------
    print("\n[BLOCK 3] Universal Lambda*(theta/2) = 1/sqrt(3) Theorem & Oblique Diamagnetic Survival Windows")
    max_cross_err = 0.0
    for b, rho, th_deg in [(0.4, 10.0, 90.0), (0.25, 20.0, 60.0), (0.5, 0.1, 120.0), (0.7, 3.0, 150.0)]:
        th = np.deg2rad(th_deg)
        _, _, lok_bis, _ = eval_macro(0.5 * th, th, b, rho)
        k_cross = (1.0 / np.sqrt(3.0)) / lok_bis
        a_eff, _, _ = solve_alpha_rate_eff(th, b, rho, k_cross)
        max_cross_err = max(max_cross_err, abs(a_eff - 0.5 * th))
    assert max_cross_err < 1e-7
    print(f"  Universal Lambda*(theta/2) = 1/sqrt(3) bisector crossing verified: max |a_eff - th/2| = {max_cross_err:.2e} rad.")

    for name, b, rho, th_deg in [
        ("Subsolar MP (150d)",     0.4,  10.0, 150.0),
        ("Mod-shear MP (90d)",     0.4,  10.0,  90.0),
        ("Low-shear Flank (45d)",  0.4,  10.0,  45.0),
        ("Strong asymm (90d)",     0.25, 20.0,  90.0),
    ]:
        th = np.deg2rad(th_deg)
        ar, _ = solve_quartic_angle('rate', th, b, rho)
        ao, _ = solve_quartic_angle('out',  th, b, rho)
        as_, _ = solve_quartic_angle('star', th, b, rho)
        _, _, lok_b, _ = eval_macro(0.5 * th, th, b, rho)
        _, _, lok_s, _ = eval_macro(as_, th, b, rho)
        _, _, lok_r, _ = eval_macro(ar, th, b, rho)
        kc_b, kc_s, kc_r = 1.0 / lok_b, 1.0 / lok_s, 1.0 / lok_r
        a_08, _, _ = solve_alpha_rate_eff(th, b, rho, 0.8 * kc_b)
        a_10, _, (alo_10, ahi_10) = solve_alpha_rate_eff(th, b, rho, 1.0 * kc_b)
        print(f"  {name:22s}: bis={th_deg/2:4.1f} | rate={np.rad2deg(ar):5.2f} out={np.rad2deg(ao):5.2f} "
              f"eff(.8)={np.rad2deg(a_08):5.2f} eff(1.0)={np.rad2deg(a_10):5.2f} star={np.rad2deg(as_):5.2f} | "
              f"win(1.0)=[{np.rad2deg(alo_10):5.2f},{np.rad2deg(ahi_10):5.2f}] | kc*/kcb={kc_s/kc_b:.4f} kc*/kcr={kc_s/kc_r:.4f}")

    # ------------------------------------------------------------------
    # BLOCK 4: Near-Bisector (|alpha - theta/2| <= 5 deg) Critical Envelopes
    # ------------------------------------------------------------------
    print("\n[BLOCK 4] Near-Bisector (|alpha - theta/2| <= 5 deg) Phase Envelopes")
    th_univ_lo = np.rad2deg(np.arcsin(2.0 * np.sin(np.deg2rad(10.0))))
    th_univ_hi = 180.0 - th_univ_lo
    print(f"  Universal all-(b,rho) <=5 deg shear window for rate & star: theta <= {th_univ_lo:.2f} deg or theta >= {th_univ_hi:.2f} deg.")
    tol = np.deg2rad(5.0)
    print(f"  {'theta':>5s} | {'max|d_r|':>8s} | {'b_c(r=1) r':>10s} {'b_c(r=1) *':>10s} | "
          f"{'r_c(b=1) r':>10s} {'r_c(b=1) o':>10s} {'r_c(b=1) *':>10s} | {'b_c(r=1/b2) r':>13s} {'b_c(r=1/b2) o':>13s}")
    for th_deg in [20, 30, 45, 60, 90, 120, 150, 165, 170]:
        th = np.deg2rad(th_deg)
        md = np.rad2deg(0.5 * np.arcsin(0.5 * np.sin(th)))
        def bc_r1(k):
            a_l, _ = solve_quartic_angle(k, th, 1e-5, 1.0)
            return 0.0 if abs(a_l - 0.5 * th) <= tol else brentq(lambda b: abs(solve_quartic_angle(k, th, b, 1.0)[0] - 0.5 * th) - tol, 1e-5, 1.0)
        def rc_b1(k):
            a_l, _ = solve_quartic_angle(k, th, 1.0, 1e5)
            return np.inf if abs(a_l - 0.5 * th) <= tol else brentq(lambda r: abs(solve_quartic_angle(k, th, 1.0, r)[0] - 0.5 * th) - tol, 1.0, 1e5)
        def bc_mp(k):
            bs = np.linspace(0.02, 0.999, 200)
            devs = np.array([abs(solve_quartic_angle(k, th, bv, 1.0 / bv**2)[0] - 0.5 * th) for bv in bs])
            if np.max(devs) <= tol:
                return 0.0
            i_pk = int(np.argmax(devs))
            return brentq(lambda b: abs(solve_quartic_angle(k, th, b, 1.0 / b**2)[0] - 0.5 * th) - tol, bs[i_pk], 1.0)
        v = (bc_r1('rate'), bc_r1('star'), rc_b1('rate'), rc_b1('out'), rc_b1('star'), bc_mp('rate'), bc_mp('out'))
        fmt_b = lambda x: f"{x:10.4f}" if x > 0 else "       ALL"
        fmt_r = lambda x: f"{x:10.3f}" if np.isfinite(x) else "       ALL"
        fmt_m = lambda x: f"{x:13.4f}" if x > 0 else "          ALL"
        print(f"  {th_deg:5d} | {md:7.2f}d | {fmt_b(v[0])} {fmt_b(v[1])} | {fmt_r(v[2])} {fmt_r(v[3])} {fmt_r(v[4])} | {fmt_m(v[5])} {fmt_m(v[6])}")

    # ------------------------------------------------------------------
    # BLOCK 5: Two-Fluid Hall/KAW Spectral Tearing Solver Verification (ALL VLASOV-VALID!)
    # ------------------------------------------------------------------
    print("\n[BLOCK 5] Linear Oblique Two-Fluid Hall/KAW Tearing Solver Verification (Vlasov-Valid)")
    for k in [0.2, 0.5, 0.7]:
        dp_n, _ = compute_delta_prime_general(np.tanh, lambda z: 1.0 / np.cosh(z)**2,
                                              lambda z: -2.0 * np.tanh(z) / np.cosh(z)**2, 0.0, k, Zmax=15.0, eps=1e-4)
        dp_e = 2.0 * (1.0 - k**2) / k
        rel = abs(dp_n - dp_e) / dp_e
        assert rel < 3e-4
        print(f"  Harris Delta' (k={k:.1f}): num={dp_n:.8f}, exact={dp_e:.8f}, rel_err={rel:.2e}")

    def harris_ev(Bg):
        def ev(z):
            th = np.tanh(z); s2 = 1.0 / np.cosh(z)**2
            return th, np.full_like(z, Bg), -2.0 * th * s2, np.zeros_like(z), np.ones_like(z), np.zeros_like(z), 0.25 * (1.0 + Bg**2) + 0.5 * s2, np.zeros_like(z), np.zeros_like(z)
        return ev

    g_h80  = solve_gamma0_from_eval(harris_ev(1.0), 0.0, 0.5, di1=0.2, mi_me=100.0, N=80,  delta0=5e-4)
    g_h100 = solve_gamma0_from_eval(harris_ev(1.0), 0.0, 0.5, di1=0.2, mi_me=100.0, N=100, delta0=5e-4)
    g_h120 = solve_gamma0_from_eval(harris_ev(1.0), 0.0, 0.5, di1=0.2, mi_me=100.0, N=120, delta0=5e-4)
    g_h140 = solve_gamma0_from_eval(harris_ev(1.0), 0.0, 0.5, di1=0.2, mi_me=100.0, N=140, delta0=5e-4)
    assert abs(g_h100 - g_h120) / g_h120 < 1e-6 and abs(g_h120 - g_h140) / g_h140 < 1e-7
    print(f"  Harris spectral conv (Bg=1, k=0.5, di=0.2, mi/me=100): N80={g_h80:.10f}, N100={g_h100:.10f}, N120={g_h120:.10f}, N140={g_h140:.10f}")

    k_s = 0.85
    dp_s = 2.0 * (1.0 - k_s**2) / k_s
    for Bg in [0.0, 1.0, 3.0]:
        g_num = solve_gamma0_from_eval(harris_ev(Bg), 0.0, k_s, di1=0.1, mi_me=100.0, N=130, delta0=5e-5)
        P0_0 = 0.25 * (1.0 + Bg**2) + 0.5
        d_eff = 0.1 / np.sqrt(1.0 + Bg**2 / P0_0)
        g_porc = (1.0 / np.pi) * k_s * 0.01 * d_eff * dp_s
        ratio = g_num / g_porc
        assert abs(ratio - 1.0) < 3e-3
        print(f"  Small-Delta' Hall/KAW match (Bg={Bg:.1f}, k=0.85): num={g_num:.8e}, asymp={g_porc:.8e}, ratio={ratio:.5f}")

    # 5c: BOTH asymmetric checks now run at strictly Vlasov-valid L = 3.0 d_i (di1 = 1/3)!
    di1_5c = 1.0 / 3.0
    eq_chk = ExactAsymVlasovEquil(b=0.4, rho=10.0, theta_deg=90.0, beta1=0.5)
    qn_c, jx_c, jy_c, pe_c, vl_c, minf_c = verify_vlasov_3d_moments(eq_chk, di1=di1_5c, mi_me=100.0, n_gh=64)
    assert qn_c < 1e-14 and minf_c > 0.0
    a45 = np.deg2rad(45.0)
    ev45 = eq_chk.projected_eval(a45, di1=di1_5c, diamag_mode='vlasov_fluid')
    g_a110 = solve_gamma0_from_eval(ev45, 0.0, 0.3, di1=di1_5c, mi_me=100.0, N=110)
    g_a130 = solve_gamma0_from_eval(ev45, 0.0, 0.3, di1=di1_5c, mi_me=100.0, N=130)
    assert abs(g_a110 - g_a130) / g_a130 < 1e-6
    print(f"  Asymmetric spectral conv (b=0.4,rho=10,th=90,L=3d_i [qn={qn_c:.1e}],a=45,k=0.3): "
          f"N110={g_a110:.10f}, N130={g_a130:.10f}, rel={abs(g_a110-g_a130)/g_a130:.2e}")

    eq_dr = ExactAsymVlasovEquil(b=0.8, rho=2.0, theta_deg=90.0, beta1=0.5, tau1=2.0, tau2=4.0, tauh=3.0)
    qn_d, jx_d, jy_d, pe_d, vl_d, minf_d = verify_vlasov_3d_moments(eq_dr, di1=di1_5c, mi_me=100.0, n_gh=64)
    assert qn_d < 1e-14 and minf_d > 0.0
    _, aP_dr, _, _ = eq_dr.find_pressure_peak()
    a_test = aP_dr - np.deg2rad(0.12)
    zs_t = eq_dr.find_zs(a_test)
    ev_t = eq_dr.projected_eval(a_test, di1=di1_5c, diamag_mode='vlasov_fluid')
    g0_fast = solve_gamma0_from_eval(ev_t, zs_t, 0.15, di1=di1_5c, mi_me=100.0, N=85)
    w_full, wi_s, we_s = solve_3field_drift_full(eq_dr, a_test, 0.15, di1=di1_5c, mi_me=100.0, N=85, drift_source='vlasov_fluid')
    w_quad = 0.5 * (we_s + wi_s) + 1j * np.sqrt(max(0.0, g0_fast**2 - (0.5 * (we_s - wi_s))**2))
    err_3m = abs(w_full - w_quad) / abs(w_quad)
    assert w_quad.imag > 0.0 and abs(w_quad.real) > 0.0 and abs(we_s - wi_s) > 0.0 and err_3m < 1e-6
    print(f"  3Mx3M vs MxM constant-omega* identity (b=0.8,rho=2,th=90,tau=2/4/3,L=3d_i [qn={qn_d:.1e}],a={np.rad2deg(a_test):.2f}d,k=0.15): "
          f"3M={w_full.real:+.7f}{w_full.imag:+.7f}j, quad={w_quad.real:+.7f}{w_quad.imag:+.7f}j, rel_err={err_3m:.2e}")

    dp_neg, zs65, _, _ = compute_delta_prime_eq(eq_chk, np.deg2rad(65.0), 0.4)
    g0_neg = solve_gamma0_from_eval(eq_chk.projected_eval(np.deg2rad(65.0), di1=di1_5c), zs65, 0.4, di1=di1_5c, mi_me=100.0, N=85)
    assert dp_neg < 0.0 and g0_neg == 0.0
    print(f"  Marginal stability check (L=3d_i, a=65 deg, k=0.4): Delta'={dp_neg:+.4f} < 0 => gamma0={g0_neg:.1e} (exact 0).")

    # 5d: Free-space Robin BC verification at low k (Zmax=16 vs Zmax=24 vs Dirichlet Zmax=200/120)
    eq_fl_bc = ExactAsymVlasovEquil(b=0.5, rho=5.0, theta_deg=60.0, beta1=0.5)
    a_fl_bc = np.deg2rad(16.2)
    zs_fl_bc = eq_fl_bc.find_zs(a_fl_bc)
    ev_fl_bc = eq_fl_bc.projected_eval(a_fl_bc, di1=0.5)
    g_r16 = solve_gamma0_from_eval(ev_fl_bc, zs_fl_bc, 0.03, di1=0.5, mi_me=100.0, N=100, Zmax=16.0, use_robin=True)
    g_r24 = solve_gamma0_from_eval(ev_fl_bc, zs_fl_bc, 0.03, di1=0.5, mi_me=100.0, N=100, Zmax=24.0, use_robin=True)
    g_d200 = solve_gamma0_from_eval(ev_fl_bc, zs_fl_bc, 0.03, di1=0.5, mi_me=100.0, N=135, Zmax=200.0, use_robin=False)
    rel_r16_24 = abs(g_r16 - g_r24) / g_r24
    rel_r24_d = abs(g_r24 - g_d200) / g_d200
    assert rel_r16_24 < 5e-4 and rel_r24_d < 5e-4
    print(f"  Free-space Robin BC check (Flank 60d, a=16.2d, k=0.03): Rob(Z16)={g_r16:.6e}, Rob(Z24)={g_r24:.6e}, Dir(Z200)={g_d200:.6e} (rel={rel_r24_d:.2e})")

    eq_l_bc = ExactAsymVlasovEquil(b=0.62, rho=3.0, theta_deg=82.9, beta1=0.5)
    a_l_bc = np.deg2rad(21.5)
    zs_l_bc = eq_l_bc.find_zs(a_l_bc)
    ev_l_bc = eq_l_bc.projected_eval(a_l_bc, di1=0.5)
    gl_r16 = solve_gamma0_from_eval(ev_l_bc, zs_l_bc, 0.04, di1=0.5, mi_me=25.0, N=100, Zmax=16.0, use_robin=True)
    gl_r24 = solve_gamma0_from_eval(ev_l_bc, zs_l_bc, 0.04, di1=0.5, mi_me=25.0, N=100, Zmax=24.0, use_robin=True)
    gl_d120 = solve_gamma0_from_eval(ev_l_bc, zs_l_bc, 0.04, di1=0.5, mi_me=25.0, N=136, Zmax=120.0, use_robin=False)
    rel_l = abs(gl_r24 - gl_d120) / gl_d120
    assert abs(gl_r16 - gl_r24) / gl_r24 < 5e-4 and rel_l < 5e-4
    print(f"  Free-space Robin BC check (Liu18 E, a=21.5d, k=0.04):   Rob(Z16)={gl_r16:.6e}, Rob(Z24)={gl_r24:.6e}, Dir(Z120)={gl_d120:.6e} (rel={rel_l:.2e})")

    # 5e: Free-space k->0 large-Delta' velocity v_tear = lim_{k->0} gamma0/k and (me/mi)^(1/6) mass-ratio scaling
    al_24 = np.deg2rad(24.0); zs_24 = eq_chk.find_zs(al_24); ev_24 = eq_chk.projected_eval(al_24, di1=di1_5c, diamag_mode='vlasov_fluid')
    _, _, _, _, _, _, _, vi_24, ve_24 = ev_24(np.array([zs_24]))
    dv_vf_24 = 0.5 * abs(float(ve_24[0] - vi_24[0]))
    ev_24g = eq_chk.projected_eval(al_24, di1=di1_5c, diamag_mode='grad_beta')
    _, _, _, _, _, _, _, vi_24g, ve_24g = ev_24g(np.array([zs_24]))
    dv_gb_24 = 0.5 * abs(float(ve_24g[0] - vi_24g[0]))
    vt_100 = solve_gamma0_from_eval(ev_24, zs_24, 3e-4, di1=di1_5c, mi_me=100.0, N=110) / 3e-4
    vt_1836 = solve_gamma0_from_eval(ev_24, zs_24, 3e-4, di1=di1_5c, mi_me=1836.0, N=110) / 3e-4
    assert vt_100 > dv_vf_24 > vt_1836 and dv_gb_24 > vt_100
    print(f"  Large-Delta' k->0 threshold (Mod-shear MP L=3d_i, a=24d): v_tear(100)={vt_100:.4e} > 0.5|dv_vf|={dv_vf_24:.4e} > v_tear(1836)={vt_1836:.4e} (ratio={vt_100/vt_1836:.3f} vs 18.36^(1/6)={18.36**(1/6):.3f}); 0.5|dv_gb|={dv_gb_24:.4e}")

    # ------------------------------------------------------------------
    # BLOCK 6: Zero-Drift Surface alpha_P == alpha_beta & Outer-MHD Cutoff k_c(alpha_P)
    # ------------------------------------------------------------------
    print("\n[BLOCK 6] Zero-Drift Surface alpha_P == alpha_beta & Free-Space Cutoff k_c(alpha_P)")
    print(f"  {'b':>4s} {'theta':>5s} | {'z_P':>7s} {'alpha_P':>8s} {'delta_P':>8s} | {'|zP-zB|':>8s} | {'Dp(aP,0.1)':>10s} {'k_c(aP)':>8s} | {'Band at k=0.1'}")
    for b in [0.9, 0.7, 0.5, 0.4, 0.3]:
        for th_deg in [45, 90, 120, 150]:
            eq = ExactAsymVlasovEquil(b=b, rho=1.0, theta_deg=th_deg, beta1=0.5)
            zP, aP, dP, dzPB = eq.find_pressure_peak()
            assert dzPB < 1e-10
            dp, _, _, _ = compute_delta_prime_eq(eq, aP, k=0.1)
            kc_aP = brentq(lambda kv: compute_delta_prime_eq(eq, aP, k=kv)[0], 1e-3, 1.5, xtol=1e-4)
            reg = "BROAD (k_c>0.1)" if dp > 0.0 else "LONG-WAVE ONLY (k_c<0.1)"
            print(f"  {b:4.1f} {th_deg:5d} | {zP:+7.3f} {np.rad2deg(aP):7.2f}d {np.rad2deg(dP):+7.2f}d | {dzPB:8.1e} | {dp:+10.4f} {kc_aP:8.4f} | {reg}")

    # ------------------------------------------------------------------
    # BLOCK 7A: Strictly Vlasov-Verified Kinetic Benchmarks (ALL satisfy L > L_min!)
    # ------------------------------------------------------------------
    print("\n[BLOCK 7A] Vlasov-Verified Kinetic Benchmarks (ALL L/di1 > L_min, beta1=0.5, mi/me=100)")
    benchmarks_vlasov = [
        ("Symmetric 90d",          1.0,  1.0,  90.0,  2.0),
        ("Mild asymm 90d",         0.8,  2.0,  90.0,  2.5),
        ("Equal-n (rho=1) 90d",    0.5,  1.0,  90.0,  4.5),
        ("Equal-vA (rho=b^2) 90d", 0.5,  0.25, 90.0,  9.0),
        ("Mod-shear MP 90d",       0.4, 10.0,  90.0,  3.0),
        ("Subsolar MP 150d",       0.4, 10.0, 150.0, 30.0),
        ("Flank MP 60d",           0.5,  5.0,  60.0,  2.0),
        ("Opposite dens 90d",      0.5,  0.2,  90.0, 10.0),
    ]
    print(f"  {'Benchmark':23s} | {'L/di':>4s} {'Lmin':>5s} {'qn':>7s} | {'bis':>4s} {'rate':>5s} {'out':>5s} {'star':>5s} | "
          f"{'tear0':>5s} {'(g0,k0)':>13s} | {'tD_vf':>5s} {'(gD_vf,k)':>16s} | {'tD_gb':>5s} {'(gD_gb)':>8s} | {'aP':>5s}")
    for name, b, rho, th_deg, L_di in benchmarks_vlasov:
        th = np.deg2rad(th_deg)
        ar, _ = solve_quartic_angle('rate', th, b, rho)
        ao, _ = solve_quartic_angle('out',  th, b, rho)
        as_, _ = solve_quartic_angle('star', th, b, rho)

        di1 = 1.0 / L_di
        eq = ExactAsymVlasovEquil(b=b, rho=rho, theta_deg=th_deg, beta1=0.5)
        _, _, Lmin, ok = eq.vlasov_existence_margin(di1, mi_me=100.0)
        assert ok, f"Benchmark {name} violates Vlasov existence!"
        qn, jx, jy, pe, vl, min_f = verify_vlasov_3d_moments(eq, di1=di1, mi_me=100.0, n_gh=64)
        assert qn < 1e-14 and jx < 1e-12 and jy < 1e-12 and pe < 1e-11 and vl < 2e-8 and min_f > 0.0

        N_use = 160 if L_di >= 20.0 else (120 if b <= 0.45 else 108)
        best0, best_vf, best_gb, (_, aP_deg, _) = find_tearing_peaks_dual(eq, di1=di1, mi_me=100.0, N=N_use)
        # Verify two-grid convergence AND interior k peak (not clipped at grid edge!) on bare AND drifted peaks
        a0_rad = np.deg2rad(best0[0])
        g0_hi = solve_gamma0_from_eval(eq.projected_eval(a0_rad, di1=di1), eq.find_zs(a0_rad), best0[2], di1=di1, mi_me=100.0, N=N_use + 36)
        rel_c = abs(g0_hi - best0[1]) / max(g0_hi, 1e-12)
        assert rel_c < 3e-3, f"Non-converged peak for {name}: {best0[1]} vs {g0_hi} (rel={rel_c})"
        assert 0.00018 < best0[2] < 6.0, f"Peak k0 clipped at boundary for {name}: k0={best0[2]}"
        if best_vf[3] > 0.0:
            ad_rad = np.deg2rad(best_vf[0])
            ev_d = eq.projected_eval(ad_rad, di1=di1, diamag_mode='vlasov_fluid')
            zs_d = eq.find_zs(ad_rad)
            _, _, _, _, _, _, _, vi_d, ve_d = ev_d(np.array([zs_d]))
            g0_dhi = solve_gamma0_from_eval(ev_d, zs_d, best_vf[4], di1=di1, mi_me=100.0, N=N_use + 36)
            gd_hi = float(np.sqrt(max(0.0, g0_dhi**2 - (0.5 * best_vf[4] * float(ve_d[0] - vi_d[0]))**2)))
            rel_d = abs(gd_hi - best_vf[3]) / max(gd_hi, 1e-12)
            assert rel_d < 5e-3, f"Non-converged vf drift peak for {name}: {best_vf[3]} vs {gd_hi} (rel={rel_d})"
            assert 0.00018 < best_vf[4] < 6.0, f"Peak k_vf clipped for {name}: {best_vf[4]}"
        if best_gb[5] > 0.0:
            ag_rad = np.deg2rad(best_gb[0])
            ev_g = eq.projected_eval(ag_rad, di1=di1, diamag_mode='grad_beta')
            zs_g = eq.find_zs(ag_rad)
            _, _, _, _, _, _, _, vi_g, ve_g = ev_g(np.array([zs_g]))
            g0_ghi = solve_gamma0_from_eval(ev_g, zs_g, best_gb[6], di1=di1, mi_me=100.0, N=N_use + 36)
            gg_hi = float(np.sqrt(max(0.0, g0_ghi**2 - (0.5 * best_gb[6] * float(ve_g[0] - vi_g[0]))**2)))
            rel_g = abs(gg_hi - best_gb[5]) / max(gg_hi, 1e-12)
            assert rel_g < 5e-3, f"Non-converged gb drift peak for {name}: {best_gb[5]} vs {gg_hi} (rel={rel_g})"
            assert 0.00018 < best_gb[6] < 6.0, f"Peak k_gb clipped for {name}: {best_gb[6]}"
        assert best_vf[3] <= best0[1] + 1e-12 and best_gb[5] <= best0[1] + 1e-12

        vf_str = f"{best_vf[0]:5.1f} {best_vf[3]:8.2e} {best_vf[4]:6.4f}" if best_vf[3] > 0.0 else " STAB 0.00e+00     --"
        gb_str = f"{best_gb[0]:5.1f} {best_gb[5]:8.2e}" if best_gb[5] > 0.0 else " STAB 0.00e+00"
        print(f"  {name:23s} | {L_di:4.1f} {Lmin:5.2f} {qn:7.1e} | {th_deg/2:4.1f} {np.rad2deg(ar):5.1f} {np.rad2deg(ao):5.1f} {np.rad2deg(as_):5.1f} | "
              f"{best0[0]:5.1f} {best0[1]:7.2e} {best0[2]:4.2f} | {vf_str} | {gb_str} | {aP_deg:5.1f}")

    # Vlasov-valid realistic mass-ratio check (mi/me = 1836)
    print("\n  Vlasov-verified realistic mass-ratio checks (mi/me = 1836, L/di1 > L_min):")
    for name, b, rho, th_deg, L_di in [("Mild asymm 90d",   0.8,  2.0,  90.0,  2.5),
                                       ("Mod-shear MP 90d", 0.4, 10.0,  90.0,  3.0),
                                       ("Subsolar MP 150d", 0.4, 10.0, 150.0, 30.0)]:
        di1 = 1.0 / L_di
        eq = ExactAsymVlasovEquil(b=b, rho=rho, theta_deg=th_deg, beta1=0.5)
        qn, _, _, _, _, min_f = verify_vlasov_3d_moments(eq, di1=di1, mi_me=1836.0, n_gh=64)
        assert qn < 1e-14 and min_f > 0.0
        N_use = 204 if L_di >= 20.0 else (124 if b <= 0.45 else 110)
        best0, best_vf, best_gb, (zP, aP_deg, _) = find_tearing_peaks_dual(eq, di1=di1, mi_me=1836.0, N=N_use)
        a0_rad = np.deg2rad(best0[0])
        g0_hi = solve_gamma0_from_eval(eq.projected_eval(a0_rad, di1=di1), eq.find_zs(a0_rad), best0[2], di1=di1, mi_me=1836.0, N=N_use + 40)
        rel_c = abs(g0_hi - best0[1]) / max(g0_hi, 1e-12)
        assert rel_c < 5e-3, f"Non-converged 1836 peak for {name}: {best0[1]} vs {g0_hi} (rel={rel_c})"
        assert 0.00018 < best0[2] < 6.0
        if best_vf[3] > 0.0:
            ad_rad = np.deg2rad(best_vf[0])
            ev_d = eq.projected_eval(ad_rad, di1=di1, diamag_mode='vlasov_fluid')
            zs_d = eq.find_zs(ad_rad)
            _, _, _, _, _, _, _, vi_d, ve_d = ev_d(np.array([zs_d]))
            g0_dhi = solve_gamma0_from_eval(ev_d, zs_d, best_vf[4], di1=di1, mi_me=1836.0, N=N_use + 40)
            gd_hi = float(np.sqrt(max(0.0, g0_dhi**2 - (0.5 * best_vf[4] * float(ve_d[0] - vi_d[0]))**2)))
            rel_d = abs(gd_hi - best_vf[3]) / max(gd_hi, 1e-12)
            assert rel_d < 5e-3, f"Non-converged 1836 drift peak for {name}: {best_vf[3]} vs {gd_hi} (rel={rel_d})"
            assert 0.00018 < best_vf[4] < 6.0
            vf_s = f"{best_vf[0]:5.1f}d (gD={best_vf[3]:.3e},k={best_vf[4]:.4f},rel={rel_d:.1e})"
        else:
            vf_s = "STAB"
        if best_gb[5] > 0.0:
            ag_rad = np.deg2rad(best_gb[0])
            ev_g = eq.projected_eval(ag_rad, di1=di1, diamag_mode='grad_beta')
            zs_g = eq.find_zs(ag_rad)
            _, _, _, _, _, _, _, vi_g, ve_g = ev_g(np.array([zs_g]))
            g0_ghi = solve_gamma0_from_eval(ev_g, zs_g, best_gb[6], di1=di1, mi_me=1836.0, N=N_use + 40)
            gg_hi = float(np.sqrt(max(0.0, g0_ghi**2 - (0.5 * best_gb[6] * float(ve_g[0] - vi_g[0]))**2)))
            rel_g = abs(gg_hi - best_gb[5]) / max(gg_hi, 1e-12)
            assert rel_g < 5e-3, f"Non-converged 1836 gb peak for {name}: {best_gb[5]} vs {gg_hi} (rel={rel_g})"
            assert 0.00018 < best_gb[6] < 6.0
            gb_s = f"{best_gb[0]:5.1f}d ({best_gb[5]:.3e})"
        else:
            gb_s = "STAB"
        print(f"  {name:18s} (L={L_di:4.1f}d_i, qn={qn:.1e}): tear0={best0[0]:5.1f}d (g0={best0[1]:.3e},k={best0[2]:.2f},rel={rel_c:.1e}) | "
              f"tD_vf={vf_s} | tD_gb={gb_s} | aP={aP_deg:5.1f}d")

    # ------------------------------------------------------------------
    # BLOCK 7B: Fixed-Thickness Thin-Sheet Fluid-Pressure-Profile Scans (NOT Phi=0 Vlasov when L <= L_min)
    # ------------------------------------------------------------------
    print("\n[BLOCK 7B] Thin-Sheet Fluid-Pressure-Profile Scans (L=2 d_i, mi/me=100 & L=1 d_i, mi/me=1836)")
    print("  NOTE: Rows marked Vlasov=NO violate A_w/di1 > sqrt(2 max T_i) and are fluid-profile scans ONLY (no Phi=0 Vlasov f_s).")
    print(f"  {'Profile':23s} | {'L/di':>4s} {'Lmin':>5s} {'Vl?':>3s} | {'tear0':>5s} {'(g0,k0)':>13s} | "
          f"{'tD_vf':>5s} {'(gD_vf,k)':>16s} | {'tD_gb':>5s} {'(gD_gb)':>8s} | {'aP':>5s}")
    fluid_scans = [
        ("Equal-n (rho=1) 90d",    0.5,  1.0,  90.0, 2.0, 100.0),
        ("Equal-vA (rho=b^2) 90d", 0.5,  0.25, 90.0, 2.0, 100.0),
        ("Mod-shear MP 90d",       0.4, 10.0,  90.0, 2.0, 100.0),
        ("Subsolar MP 150d",       0.4, 10.0, 150.0, 2.0, 100.0),
        ("Opposite dens 90d",      0.5,  0.2,  90.0, 2.0, 100.0),
        ("Mod-shear MP 90d (1836)",0.4, 10.0,  90.0, 1.0, 1836.0),
        ("Subsolar MP 150d (1836)",0.4, 10.0, 150.0, 1.0, 1836.0),
    ]
    for name, b, rho, th_deg, L_di, m_rat in fluid_scans:
        di1 = 1.0 / L_di
        eq = ExactAsymVlasovEquil(b=b, rho=rho, theta_deg=th_deg, beta1=0.5)
        _, _, Lmin, ok = eq.vlasov_existence_margin(di1, mi_me=m_rat)
        assert not ok  # All rows here are explicitly outside the Phi=0 Vlasov domain
        N_use_f = 140 if (th_deg >= 140.0 and m_rat > 500) else (120 if (b <= 0.45 or m_rat > 500) else 108)
        best0, best_vf, best_gb, (_, aP_deg, _) = find_tearing_peaks_dual(eq, di1=di1, mi_me=m_rat, N=N_use_f)
        a0_rad = np.deg2rad(best0[0])
        g0_hi = solve_gamma0_from_eval(eq.projected_eval(a0_rad, di1=di1), eq.find_zs(a0_rad), best0[2], di1=di1, mi_me=m_rat, N=N_use_f + 30)
        rel_c = abs(g0_hi - best0[1]) / max(g0_hi, 1e-12)
        assert rel_c < 3e-3, f"Non-converged fluid scan {name}: {best0[1]} vs {g0_hi}"
        assert 0.00018 < best0[2] < 6.0, f"Peak k0 clipped for {name}: k0={best0[2]}"
        if best_vf[3] > 0.0:
            ad_rad = np.deg2rad(best_vf[0])
            ev_d = eq.projected_eval(ad_rad, di1=di1, diamag_mode='vlasov_fluid')
            zs_d = eq.find_zs(ad_rad)
            _, _, _, _, _, _, _, vi_d, ve_d = ev_d(np.array([zs_d]))
            g0_dhi = solve_gamma0_from_eval(ev_d, zs_d, best_vf[4], di1=di1, mi_me=m_rat, N=N_use_f + 30)
            gd_hi = float(np.sqrt(max(0.0, g0_dhi**2 - (0.5 * best_vf[4] * float(ve_d[0] - vi_d[0]))**2)))
            assert abs(gd_hi - best_vf[3]) / max(gd_hi, 1e-12) < 5e-3, f"Non-converged fluid vf {name}"
            assert 0.00018 < best_vf[4] < 6.0
        if best_gb[5] > 0.0:
            ag_rad = np.deg2rad(best_gb[0])
            ev_g = eq.projected_eval(ag_rad, di1=di1, diamag_mode='grad_beta')
            zs_g = eq.find_zs(ag_rad)
            _, _, _, _, _, _, _, vi_g, ve_g = ev_g(np.array([zs_g]))
            g0_ghi = solve_gamma0_from_eval(ev_g, zs_g, best_gb[6], di1=di1, mi_me=m_rat, N=N_use_f + 30)
            gg_hi = float(np.sqrt(max(0.0, g0_ghi**2 - (0.5 * best_gb[6] * float(ve_g[0] - vi_g[0]))**2)))
            assert abs(gg_hi - best_gb[5]) / max(gg_hi, 1e-12) < 5e-3, f"Non-converged fluid gb {name}"
            assert 0.00018 < best_gb[6] < 6.0
        vf_s = f"{best_vf[0]:5.1f} {best_vf[3]:8.2e} {best_vf[4]:6.4f}" if best_vf[3] > 0.0 else " STAB 0.00e+00     --"
        gb_s = f"{best_gb[0]:5.1f} {best_gb[5]:8.2e}" if best_gb[5] > 0.0 else " STAB 0.00e+00"
        print(f"  {name:23s} | {L_di:4.1f} {Lmin:5.2f} {'NO':>3s} | {best0[0]:5.1f} {best0[1]:7.2e} {best0[2]:4.2f} | "
              f"{vf_s} | {gb_s} | {aP_deg:5.1f}")

    # ------------------------------------------------------------------
    # BLOCK 8: Direct Comparison with 3D PIC Run of Liu et al. (2018, arXiv:1805.07774)
    # ------------------------------------------------------------------
    print("\n[BLOCK 8] Quantitative Comparison with 3D PIC Run of Liu et al. (2018, arXiv:1805.07774)")
    b_l, rho_l, th_l = 0.62, 3.0, 82.9
    th_lr = np.deg2rad(th_l)
    ar_l, _ = solve_quartic_angle('rate', th_lr, b_l, rho_l)
    ao_l, _ = solve_quartic_angle('out',  th_lr, b_l, rho_l)
    as_l, _ = solve_quartic_angle('star', th_lr, b_l, rho_l)
    _, _, lok_bis_l, _ = eval_macro(0.5 * th_lr, th_lr, b_l, rho_l)
    print(f"  Asymptotic (b=0.62, rho=3.0, theta=82.9 deg, PIC ~43 deg [theta_box ~ -13 deg in [-56.3, +26.6] deg]):")
    print(f"    Macroscopic: bis={th_l/2:.2f}d | rate={np.rad2deg(ar_l):.2f}d | out={np.rad2deg(ao_l):.2f}d | star={np.rad2deg(as_l):.2f}d")

    # Implied Lambda*(th/2) and uncalibrated constant c_* needed for EM_eff to hit 43.0 deg (and 43.3 deg)
    for tgt in (43.0, 43.3):
        lam_fit = brentq(lambda lb: np.rad2deg(solve_alpha_rate_eff(th_lr, b_l, rho_l, lb / lok_bis_l)[0]) - tgt, 0.58, 0.99)
        kap_fit = lam_fit / lok_bis_l
        c_08_u = 4.0 * kap_fit * 0.8 / ((1.0 - b_l**2) / b_l**2 * (1.0 + 0.3077))
        c_08_5 = 4.0 * kap_fit * 0.8 / ((1.0 - b_l**2) / b_l**2 * 1.5)
        c_20_5 = 4.0 * kap_fit * 2.0 / ((1.0 - b_l**2) / b_l**2 * 1.5)
        print(f"    EM_eff match at {tgt:.1f}d: Lambda*(th/2)={lam_fit:.4f}, kappa_*={kap_fit:.4f} => "
              f"c_* = {c_08_u:.2f} (L=0.8,beta1=0.31) | {c_08_5:.2f} (L=0.8,beta1=0.5) | {c_20_5:.2f} (L=2.0,beta1=0.5)")

    # 8a. Our equilibrium E at Vlasov-valid L=2 d_i and thinned fluid-profile L=0.8 d_i (mi/me=25)
    print("  Linear two-fluid drift-tearing on our family E (b=0.62, rho=3, theta=82.9d, mi/me=25):")
    for beta1_t, L_t in [(0.5, 2.0), (0.3077, 2.0), (0.5, 0.8), (0.3077, 0.8)]:
        di1_t = 1.0 / L_t
        eq_l = ExactAsymVlasovEquil(b=b_l, rho=rho_l, theta_deg=th_l, beta1=beta1_t)
        _, _, Lmin_l, ok_l = eq_l.vlasov_existence_margin(di1_t, mi_me=25.0)
        qn_str = "FLUID  "
        if ok_l:
            qn_l, _, _, _, _, minf_l = verify_vlasov_3d_moments(eq_l, di1=di1_t, mi_me=25.0, n_gh=64)
            assert qn_l < 1e-14 and minf_l > 0.0
            qn_str = f"Vl({qn_l:.0e})"
        b0, bvf, bgb, (_, aP_d, _) = find_tearing_peaks_dual(eq_l, di1=di1_t, mi_me=25.0, N=100)
        # Verify two-grid convergence & interior k on bare and drifted peaks
        a0_r = np.deg2rad(b0[0])
        g0_hi = solve_gamma0_from_eval(eq_l.projected_eval(a0_r, di1=di1_t), eq_l.find_zs(a0_r), b0[2], di1=di1_t, mi_me=25.0, N=130)
        assert abs(g0_hi - b0[1]) / max(g0_hi, 1e-12) < 3e-3 and 0.0004 < b0[2] < 6.0
        if bvf[3] > 0.0:
            ad_r = np.deg2rad(bvf[0]); ev_d = eq_l.projected_eval(ad_r, di1=di1_t, diamag_mode='vlasov_fluid'); zs_d = eq_l.find_zs(ad_r)
            _, _, _, _, _, _, _, vid, ved = ev_d(np.array([zs_d]))
            g0_d = solve_gamma0_from_eval(ev_d, zs_d, bvf[4], di1=di1_t, mi_me=25.0, N=130)
            gd_hi = float(np.sqrt(max(0.0, g0_d**2 - (0.5 * bvf[4] * float(ved[0] - vid[0]))**2)))
            assert abs(gd_hi - bvf[3]) / max(gd_hi, 1e-12) < 5e-3 and 0.0004 < bvf[4] < 6.0
        if bgb[5] > 0.0:
            ag_r = np.deg2rad(bgb[0]); ev_g = eq_l.projected_eval(ag_r, di1=di1_t, diamag_mode='grad_beta'); zs_g = eq_l.find_zs(ag_r)
            _, _, _, _, _, _, _, vig, veg = ev_g(np.array([zs_g]))
            g0_g = solve_gamma0_from_eval(ev_g, zs_g, bgb[6], di1=di1_t, mi_me=25.0, N=130)
            gg_hi = float(np.sqrt(max(0.0, g0_g**2 - (0.5 * bgb[6] * float(veg[0] - vig[0]))**2)))
            assert abs(gg_hi - bgb[5]) / max(gg_hi, 1e-12) < 5e-3 and 0.0004 < bgb[6] < 6.0
        vf_s = f"{bvf[0]:5.2f}d ({bvf[3]:.2e},k={bvf[4]:.3f})" if bvf[3] > 0.0 else "  STAB"
        gb_s = f"{bgb[0]:5.2f}d ({bgb[5]:.2e})" if bgb[5] > 0.0 else "  STAB"
        print(f"    E(beta1={beta1_t:.3f}, L={L_t:.1f}d_i, Lmin={Lmin_l:.2f}, {qn_str}): "
              f"tear0={b0[0]:5.2f}d ({b0[1]:.2e}) | tD_vf={vf_s:24s} | tD_gb={gb_s:17s} | aP={aP_d:5.2f}d")

    # 8b. Asymmetric uniform-T tanh fluid profiles matching Liu et al. asymptotic fields & L=0.8 / 2.0 d_i
    print("  Linear two-fluid drift-tearing on asymmetric uniform-T tanh profiles (b=0.6202, rho=3, theta=82.88d, beta1=0.308, mi/me=25):")
    for prof in ('const_By_unifT', 'mono_P_unifT'):
        for L_t in (2.0, 0.8):
            di1_t = 1.0 / L_t
            fields_p, find_zs_p, proj_p, th_ex, b_ex, beta1_u = build_liu2018_tanh_profile(prof, rho=3.0, di1=di1_t)
            aP_d = float(np.rad2deg(np.arctan(1.5))) if prof == 'const_By_unifT' else np.nan
            th_d = float(np.rad2deg(th_ex))
            angs = [2.0, 4.0, 6.0, 8.0] + list(np.linspace(10.0, th_d - 6.0, 17))
            angs = sorted(set(round(a, 3) for a in angs))
            if np.isfinite(aP_d):
                angs.append(aP_d)  # exact unrounded arctan(1.5) = 56.3099 deg
            ks_t = (0.0015, 0.004, 0.01, 0.025, 0.06, 0.10, 0.17, 0.32, 0.70, 1.40)

            res_p = {}
            def eval_p(ad, refine_k=False, N_p=80):
                key = ad if (np.isfinite(aP_d) and abs(ad - aP_d) < 1e-12) else round(float(ad), 3)
                if key not in res_p or refine_k:
                    al = np.deg2rad(key)
                    zs = find_zs_p(al)
                    ev_vf = proj_p(al, 'vlasov_fluid')
                    ev_gb = proj_p(al, 'grad_beta')
                    _, _, _, _, _, _, _, vi_vf, ve_vf = ev_vf(np.array([zs]))
                    _, _, _, _, _, _, _, vi_gb, ve_gb = ev_gb(np.array([zs]))
                    dv_vf = float(ve_vf[0] - vi_vf[0])
                    dv_gb = float(ve_gb[0] - vi_gb[0])
                    kc_map = {}
                    def ek(kv):
                        kr = round(float(kv), 6)
                        if kr not in kc_map:
                            g0 = solve_gamma0_from_eval(ev_vf, zs, kr, di1=di1_t, mi_me=25.0, N=N_p)
                            gd_vf = float(np.sqrt(max(0.0, g0**2 - (0.5 * kr * dv_vf)**2)))
                            gd_gb = float(np.sqrt(max(0.0, g0**2 - (0.5 * kr * dv_gb)**2)))
                            kc_map[kr] = (g0, gd_vf, gd_gb)
                        return kc_map[kr]
                    for kv in ks_t:
                        ek(kv)
                    if refine_k:
                        for im in (0, 1, 2):
                            bk, bv = max(kc_map.items(), key=lambda item: item[1][im])
                            if bv[im] > 0.0:
                                for kf in np.geomspace(max(0.0005, bk * 0.55), bk * 1.75, 7):
                                    ek(kf)
                    k0, v0 = max(kc_map.items(), key=lambda item: item[1][0])
                    kvf, vvf = max(kc_map.items(), key=lambda item: item[1][1])
                    kgb, vgb = max(kc_map.items(), key=lambda item: item[1][2])
                    res_p[key] = (key, v0[0], k0, vvf[1], kvf, vgb[2], kgb)
                return res_p[key]

            for ad in angs:
                eval_p(ad, refine_k=False, N_p=80)
            for idx_g in (1, 3, 5):
                pk = max(res_p.values(), key=lambda r: r[idx_g])
                if pk[idx_g] > 0.0:
                    for ad in np.linspace(max(2.0, pk[0] - 4.0), min(th_d - 6.0, pk[0] + 4.0), 7):
                        eval_p(float(ad), refine_k=False, N_p=80)
            # High-res polish at winning candidate angles
            cands_p = []
            for idx_g in (1, 3, 5):
                pk = max(res_p.values(), key=lambda r: r[idx_g])
                if all(abs(pk[0] - c) > 1e-9 for c in cands_p):
                    cands_p.append(pk[0])
            if np.isfinite(aP_d) and all(abs(aP_d - c) > 1e-9 for c in cands_p):
                cands_p.append(aP_d)
            pol_p = [eval_p(ad, refine_k=True, N_p=96) for ad in cands_p]

            b0 = max(pol_p, key=lambda r: r[1])
            bvf = max(pol_p, key=lambda r: r[3])
            bgb = max(pol_p, key=lambda r: r[5])
            assert 2.0 < b0[0] < th_d - 6.0 and 0.0005 < b0[2] < 3.0
            # Two-grid convergence check on bare & drifted peaks
            al0 = np.deg2rad(b0[0]); zs0 = find_zs_p(al0)
            g0_hi = solve_gamma0_from_eval(proj_p(al0, 'vlasov_fluid'), zs0, b0[2], di1=di1_t, mi_me=25.0, N=126)
            assert abs(g0_hi - b0[1]) / max(g0_hi, 1e-12) < 3e-3
            if bvf[3] > 0.0:
                assert 2.0 < bvf[0] < th_d - 6.0 and 0.0005 < bvf[4] < 3.0, f"Boundary peak for {prof} vf: {bvf}"
                alv = np.deg2rad(bvf[0]); zsv = find_zs_p(alv); evv = proj_p(alv, 'vlasov_fluid')
                _, _, _, _, _, _, _, viv, vev = evv(np.array([zsv]))
                gv_hi = solve_gamma0_from_eval(evv, zsv, bvf[4], di1=di1_t, mi_me=25.0, N=126)
                gdv_hi = float(np.sqrt(max(0.0, gv_hi**2 - (0.5 * bvf[4] * float(vev[0] - viv[0]))**2)))
                assert abs(gdv_hi - bvf[3]) / max(gdv_hi, 1e-12) < 5e-3
            if bgb[5] > 0.0:
                assert 2.0 < bgb[0] < th_d - 6.0 and 0.0005 < bgb[6] < 3.0, f"Boundary peak for {prof} gb: {bgb}"
                alg = np.deg2rad(bgb[0]); zsg = find_zs_p(alg); evg = proj_p(alg, 'grad_beta')
                _, _, _, _, _, _, _, vig, veg = evg(np.array([zsg]))
                gg_hi = solve_gamma0_from_eval(evg, zsg, bgb[6], di1=di1_t, mi_me=25.0, N=126)
                gdg_hi = float(np.sqrt(max(0.0, gg_hi**2 - (0.5 * bgb[6] * float(veg[0] - vig[0]))**2)))
                assert abs(gdg_hi - bgb[5]) / max(gdg_hi, 1e-12) < 5e-3
            aP_str = f"{aP_d:5.2f}d" if np.isfinite(aP_d) else " NONE "
            vf_str = f"{bvf[0]:5.2f}d ({bvf[3]:.2e},k={bvf[4]:.3f})" if bvf[3] > 0.0 else "  STAB"
            gb_str = f"{bgb[0]:5.2f}d ({bgb[5]:.2e},k={bgb[6]:.3f})" if bgb[5] > 0.0 else "  STAB"
            print(f"    {prof:14s} (L={L_t:.1f}d_i, aP={aP_str}): tear0={b0[0]:5.2f}d ({b0[1]:.2e}) | "
                  f"tD_vf={vf_str:24s} | tD_gb={gb_str}")

    elapsed = time.time() - t0
    print("\n" + "=" * 96)
    print(f"ALL CHECKS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
    print("=" * 96)


if __name__ == "__main__":
    main()
