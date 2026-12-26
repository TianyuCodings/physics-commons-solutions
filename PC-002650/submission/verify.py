#!/usr/bin/env python3
"""
Standalone verification script for PC-002650:
Orientation angle of the reconnection X-line in asymmetric sheared magnetic fields.

Uses ONLY Python standard library, numpy, and scipy (no network, deterministic).
Independently reproduces every equilibrium residual, analytical theorem, perturbative
expansion, diamagnetic cutoff, near-bisector phase map, spectral tearing eigenvalue,
Delta' matching check, and diagnostic benchmark reported in SOLUTION.md.
"""

import time
import numpy as np
from scipy.special import erf, roots_hermite
from scipy.integrate import solve_ivp
from scipy.optimize import root, brentq, minimize_scalar
from scipy.linalg import eig


# ==============================================================================
# 1. Exact 1D Asymmetric 4-Population Vlasov-Maxwell Current-Sheet Equilibrium
# ==============================================================================

class ExactAsymVlasovEquil:
    """
    Exact 1D planar collisionless electron-ion Vlasov-Maxwell current-sheet equilibrium
    in the bisector frame:
      z -> +inf (side 1): B1 = (sin(th/2), cos(th/2)), n1 = 1, P1 = beta1/2, tau1 = Ti1/Te1
      z -> -inf (side 2): B2 = b*(-sin(th/2), cos(th/2)), n2 = rho, P2 = P1 + (1-b^2)/2, tau2 = Ti2/Te2
    Normalized units: B1 = 1, n1 = 1, mu0 = 1, m_i = 1, L = 1 (hence vA1 = 1).
    Exact 4-population distribution f_s(H_s, p_xs, p_ys) > 0 with Phi(z) = 0 yields
    exact pseudopotential:
      P_zz(Ax, Ay) = [P1 + Ph1*exp(Ay/A_h)] * S(Ax) + [P2 + Ph2*exp(Ay/A_h)] * (1 - S(Ax))
      S(Ax) = 0.5 * (1 + erf((Ax - Ax0) / A_w)).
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
        # Independently check d(beta)/dz at zP
        def dbeta_dz(z):
            f = self.eval_fields(z)
            P_p = (f['Pip'][0] + f['Pep'][0])
            B = f['Bmag'][0]
            return float(2.0 * (P_p / B**2 - 2.0 * f['P0'][0] * f['Bmagp'][0] / B**3))
        zB = float(brentq(dbeta_dz, z_lo, z_hi, xtol=1e-13, rtol=1e-13))
        return zP, aP, dP, abs(zP - zB)

    def eval_f_s(self, z_val, vx, vy, vz, species='i', di1=0.1, mi_me=100.0):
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
        return f1 + f2 + f3 + f4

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


def verify_vlasov_3d_moments(eq, di1=0.1, mi_me=100.0, n_gh=48):
    """Direct 3D Gauss-Hermite velocity quadrature and finite-difference Vlasov PDE check."""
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

        for sp in ['i', 'e']:
            mu_s = 1.0 if sp == 'i' else 1.0 / mi_me
            sig_s = +1.0 if sp == 'i' else -1.0
            qm = (sig_s / di1) / mu_s
            vth = np.sqrt(2.0 * (eq.Ti1 if sp == 'i' else eq.Te1) / mu_s)
            vx0, vy0, vz0 = 0.3 * vth, -0.4 * vth, 0.5 * vth
            hz, hv = 1e-6, 1e-6 * vth
            f0 = eq.eval_f_s(zv, vx0, vy0, vz0, sp, di1, mi_me)
            min_f = min(min_f, f0)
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
# 3. Spectral Chebyshev Linear Oblique Collisionless Tearing & Newcomb Delta'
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


def mapped_grid_log(N, zs, Zmax=12.0, delta0=5e-4):
    xi, D1_xi = cheb_diff_matrix(N)
    lam = np.arcsinh(Zmax / delta0)
    z = zs + delta0 * np.sinh(lam * xi)
    zp = delta0 * lam * np.cosh(lam * xi)
    D1 = (1.0 / zp)[:, None] * D1_xi
    D2 = D1 @ D1
    return z, D1, D2


def compute_delta_prime_general(BL_fn, BLp_fn, BLpp_fn, zs, k, Zmax=14.0, eps=1e-4):
    a_s = BLpp_fn(zs) / BLp_fn(zs)
    def rhs(z, y):
        return [y[1], (k**2 + BLpp_fn(z) / BL_fn(z)) * y[0]]
    sol_p = solve_ivp(rhs, [zs + Zmax, zs + eps], [1.0, -k], rtol=1e-10, atol=1e-12)
    r_p = sol_p.y[1, -1] / sol_p.y[0, -1]
    c_p = (r_p * (1.0 + a_s * eps * np.log(eps)) - a_s * (np.log(eps) + 1.0)) / (1.0 - r_p * eps)
    sol_m = solve_ivp(rhs, [zs - Zmax, zs - eps], [1.0, +k], rtol=1e-10, atol=1e-12)
    r_m = sol_m.y[1, -1] / sol_m.y[0, -1]
    c_m = (r_m * (1.0 - a_s * eps * np.log(eps)) - a_s * (np.log(eps) + 1.0)) / (1.0 + r_m * eps)
    return float(c_p - c_m), float(a_s)


def compute_delta_prime_eq(eq, alpha, k, Zmax=14.0, eps=1e-4):
    zs = eq.find_zs(alpha)
    delta = alpha - 0.5 * eq.theta
    cd, sd = np.cos(delta), np.sin(delta)
    def BL_fn(z):
        f = eq.eval_fields(z)
        return float(f['Bx'][0] * cd + f['By'][0] * sd)
    def BLp_fn(z):
        f = eq.eval_fields(z)
        return float(f['Bxp'][0] * cd + f['Byp'][0] * sd)
    def BLpp_fn(z):
        f = eq.eval_fields(z)
        return float(f['Bxpp'][0] * cd + f['Bypp'][0] * sd)
    dp, a_s = compute_delta_prime_general(BL_fn, BLp_fn, BLpp_fn, zs, k, Zmax=Zmax, eps=eps)
    return dp, zs, BLp_fn(zs), a_s


def solve_gamma0_from_eval(ev_fn, zs, k, di1=0.5, mi_me=100.0, N=90, Zmax=12.0, delta0=None):
    de1 = di1 / np.sqrt(mi_me)
    if delta0 is None:
        delta0 = max(1e-4, min(0.05, 0.25 * de1**2))
    z, D1, D2 = mapped_grid_log(N, zs, Zmax=Zmax, delta0=delta0)
    BL, BM, BLpp, _, n0, n0p, P0, _, _ = ev_fn(z)

    sl = slice(1, N)
    M = N - 1
    D1i, D2i = D1[sl, sl], D2[sl, sl]
    I = np.eye(M)
    BL_i, BM_i, BLpp_i = BL[sl], BM[sl], BLpp[sl]
    n0_i, n0p_i, P0_i = n0[sl], n0p[sl], P0[sl]

    Lap = D2i - (k**2) * I
    L_vort = (n0_i[:, None]) * D2i + (n0p_i[:, None]) * D1i - ((k**2) * n0_i)[:, None] * I
    L_mag = (BL_i[:, None]) * Lap - np.diag(BLpp_i)
    L_in = I - (((de1**2) / n0_i)[:, None]) * Lap
    kc = 1.0 + (BM_i**2) / P0_i

    X = np.linalg.solve(L_vort, L_mag)
    RHS = -(k**2) * (BL_i[:, None] * X) + (k**2 * di1**2) * ((BL_i / (n0_i**2 * kc))[:, None] * L_mag)
    lams, vecs = eig(RHS, L_in)
    iz0 = int(np.argmin(np.abs(z[sl] - zs)))
    lam_max = 0.0
    for idx in range(len(lams)):
        lam = lams[idx]
        if not np.isfinite(lam) or abs(lam.imag) >= 1e-6 * (1.0 + abs(lam.real)) or lam.real <= lam_max:
            continue
        v = np.abs(vecs[:, idx])
        vmax = float(np.max(v))
        if vmax > 0.0 and v[iz0] / vmax >= 0.02:
            lam_max = float(lam.real)
    return float(np.sqrt(max(0.0, lam_max)))


def solve_3field_drift_full(eq, alpha, k, di1=0.5, mi_me=100.0, N=85, Zmax=12.0,
                            delta0=None, drift_source='vlasov_fluid'):
    """Direct 3M x 3M complex drift-tearing generalized eigenvalue problem (for independent cross-check)."""
    zs = eq.find_zs(alpha)
    de1 = di1 / np.sqrt(mi_me)
    if delta0 is None:
        delta0 = max(1e-4, min(0.05, 0.25 * de1**2))
    z, D1, D2 = mapped_grid_log(N, zs, Zmax=Zmax, delta0=delta0)
    ev = eq.projected_eval(alpha, di1=di1, diamag_mode=drift_source)
    BL, BM, BLpp, _, n0, n0p, P0, _, _ = ev(z)
    _, _, _, _, _, _, _, vi_s, ve_s = ev(np.array([zs]))
    wi_s, we_s = k * float(vi_s[0]), k * float(ve_s[0])

    sl = slice(1, N)
    M = N - 1
    D1i, D2i = D1[sl, sl], D2[sl, sl]
    I = np.eye(M)
    BL_i, BM_i, BLpp_i = BL[sl], BM[sl], BLpp[sl]
    n0_i, n0p_i, P0_i = n0[sl], n0p[sl], P0[sl]

    Lap = D2i - (k**2) * I
    L_vort = (n0_i[:, None]) * D2i + (n0p_i[:, None]) * D1i - ((k**2) * n0_i)[:, None] * I
    L_mag = (BL_i[:, None]) * Lap - np.diag(BLpp_i)
    L_in = I - (((de1**2) / n0_i)[:, None]) * Lap
    kc = 1.0 + (BM_i**2) / P0_i

    A = np.zeros((3 * M, 3 * M))
    B = np.zeros((3 * M, 3 * M))
    B[0:M, M:2*M] = L_vort
    A[0:M, M:2*M] = wi_s * L_vort
    A[0:M, 0:M]   = -k * L_mag
    B[M:2*M, 0:M]     = L_in
    A[M:2*M, 0:M]     = we_s * L_in
    A[M:2*M, M:2*M]   = -np.diag(k * BL_i)
    A[M:2*M, 2*M:3*M] = np.diag(k * di1 * BL_i / n0_i)
    B[2*M:3*M, 2*M:3*M] = np.diag(kc)
    A[2*M:3*M, 2*M:3*M] = np.diag(wi_s * kc)
    A[2*M:3*M, 0:M]     = -((k * di1 / n0_i)[:, None]) * L_mag

    vals = eig(A, B, right=False)
    vals = vals[np.isfinite(vals) & (np.abs(vals) < 1e3)]
    return vals[np.argmax(vals.imag)], wi_s, we_s


def solve_tearing_at_alpha(eq, alpha, di1=0.5, mi_me=100.0, N=75,
                           k_grid=(0.06, 0.12, 0.22, 0.35, 0.50, 0.70, 0.95)):
    """Maximize bare gamma0 and Vlasov drift-tearing gamma_drift over k at fixed alpha."""
    zs = eq.find_zs(alpha)
    ev_vl = eq.projected_eval(alpha, di1=di1, diamag_mode='vlasov_fluid')
    _, _, _, _, _, _, _, vi_s, ve_s = ev_vl(np.array([zs]))
    dv_vl = float(ve_s[0] - vi_s[0])

    best_g0, best_k0 = 0.0, k_grid[0]
    best_gd, best_kd = 0.0, k_grid[0]
    for k in k_grid:
        g0 = solve_gamma0_from_eval(ev_vl, zs, k, di1=di1, mi_me=mi_me, N=N)
        gd = float(np.sqrt(max(0.0, g0**2 - (0.5 * k * dv_vl)**2)))
        if g0 > best_g0:
            best_g0, best_k0 = g0, k
        if gd > best_gd:
            best_gd, best_kd = gd, k
    return best_g0, best_k0, best_gd, best_kd, zs


def find_tearing_peaks(eq, di1=0.5, mi_me=100.0, N=75):
    """Find both alpha_tear^(0) (no diamag) and alpha_tear^drift (checking both full scan and alpha_P)."""
    th_deg = eq.theta_deg
    zP, aP, dP, _ = eq.find_pressure_peak()
    aP_deg = np.rad2deg(aP)

    # Coarse scan across shear sector + explicit inclusion of alpha_P and bisector
    scan_deg = list(np.linspace(0.20 * th_deg, 0.80 * th_deg, 13))
    scan_deg.extend([0.5 * th_deg, aP_deg])
    if 0.05 * th_deg < aP_deg - 1.5:
        scan_deg.append(aP_deg - 1.5)
    if aP_deg + 1.5 < 0.95 * th_deg:
        scan_deg.append(aP_deg + 1.5)
    scan_deg = sorted(set(round(x, 4) for x in scan_deg if 0.08 * th_deg < x < 0.92 * th_deg))

    res_list = []
    for ad in scan_deg:
        g0, k0, gd, kd, zs = solve_tearing_at_alpha(eq, np.deg2rad(ad), di1=di1, mi_me=mi_me, N=N)
        res_list.append((ad, g0, k0, gd, kd, zs))

    # Refine peak for g0 around best coarse point
    best0 = max(res_list, key=lambda r: r[1])
    ad0_c = best0[0]
    fine0 = np.linspace(max(0.10 * th_deg, ad0_c - 5.0), min(0.90 * th_deg, ad0_c + 5.0), 7)
    for ad in fine0:
        g0, k0, gd, kd, zs = solve_tearing_at_alpha(eq, np.deg2rad(ad), di1=di1, mi_me=mi_me, N=N)
        res_list.append((float(ad), g0, k0, gd, kd, zs))
    best0 = max(res_list, key=lambda r: r[1])

    # Refine peak for drift-tearing around best drift point
    bestd = max(res_list, key=lambda r: r[3])
    if bestd[3] > 0.0:
        add_c = bestd[0]
        fined = np.linspace(max(0.10 * th_deg, add_c - 3.0), min(0.90 * th_deg, add_c + 3.0), 7)
        for ad in fined:
            g0, k0, gd, kd, zs = solve_tearing_at_alpha(eq, np.deg2rad(ad), di1=di1, mi_me=mi_me, N=N)
            res_list.append((float(ad), g0, k0, gd, kd, zs))
        bestd = max(res_list, key=lambda r: r[3])

    return best0, bestd, (zP, aP_deg, np.rad2deg(dP))


# ==============================================================================
# 4. Main Verification Suite
# ==============================================================================

def main():
    t0 = time.time()
    print("=" * 84)
    print("PC-002650 STANDALONE VERIFICATION SUITE")
    print("=" * 84)

    # ------------------------------------------------------------------
    # BLOCK 1: Exact Asymmetric 4-Population Vlasov-Maxwell Equilibrium
    # ------------------------------------------------------------------
    print("\n[BLOCK 1] Exact 4-Population Vlasov-Maxwell Equilibrium & 3D Velocity Moments")
    eq_cases_vlasov = [
        ("Magnetopause (tau1=2, tau2=4)", 0.4, 10.0,  90.0, 0.5, 2.0, 4.0, 3.0, 0.10),
        ("High-shear MP (th=150)",        0.4, 10.0, 150.0, 0.5, 1.0, 1.0, 1.0, 0.02),
        ("Extreme asymm (b=0.2, th=170)", 0.2, 20.0, 170.0, 0.5, 1.0, 1.0, 1.0, 0.008),
    ]
    for label, b, rho, th_deg, beta1, t1, t2, th_tau, di1_q in eq_cases_vlasov:
        cw_use = 0.15 if th_deg >= 165.0 else None
        eq = ExactAsymVlasovEquil(b=b, rho=rho, theta_deg=th_deg, beta1=beta1,
                                  tau1=t1, tau2=t2, tauh=th_tau, cw=cw_use)
        qn, jx, jy, pe, vl, min_f = verify_vlasov_3d_moments(eq, di1=di1_q, mi_me=100.0, n_gh=48)
        assert eq.shoot_err_Bx < 1e-12 and eq.shoot_err_By < 1e-8
        assert qn < 1e-14 and jx < 1e-12 and jy < 1e-12 and pe < 1e-11 and vl < 1e-9 and min_f > 0.0
        print(f"  {label:30s}: Ph1={eq.Ph1:.6f} Ph2={eq.Ph2:.6f} By0={eq.By0:.5f} | "
              f"shoot=({eq.shoot_err_Bx:.1e},{eq.shoot_err_By:.1e}) | qn={qn:.1e} J=({jx:.1e},{jy:.1e}) P={pe:.1e} Vlasov={vl:.1e}")

    # ------------------------------------------------------------------
    # BLOCK 2: Macroscopic Exact Theorems (Quartics, Uniqueness, Bounds, Expansions)
    # ------------------------------------------------------------------
    print("\n[BLOCK 2] Macroscopic Exact Quartics, Uniqueness, Bisector Conditions, Bounds & Expansions")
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

    # Bisector necessary & sufficient conditions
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

    # Perturbative expansions (1st+3rd order in ln b, ln rho => O(eps^5) residual; 2nd order in db, dr => O(eps^3))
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
        err = abs(a_eff - 0.5 * th)
        max_cross_err = max(max_cross_err, err)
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
        # Also evaluate alpha_rate_eff at Lambda*(th/2) = 0.8 and at Lambda*(th/2) = 1.0 (exact bisector cutoff!)
        a_08, _, _ = solve_alpha_rate_eff(th, b, rho, 0.8 * kc_b)
        a_10, _, (alo_10, ahi_10) = solve_alpha_rate_eff(th, b, rho, 1.0 * kc_b)
        print(f"  {name:22s}: bis={th_deg/2:4.1f} | rate={np.rad2deg(ar):5.2f} out={np.rad2deg(ao):5.2f} "
              f"eff(.8)={np.rad2deg(a_08):5.2f} eff(1.0)={np.rad2deg(a_10):5.2f} star={np.rad2deg(as_):5.2f} | "
              f"win(1.0)=[{np.rad2deg(alo_10):5.2f},{np.rad2deg(ahi_10):5.2f}] | kc*/kcb={kc_s/kc_b:.4f} kc*/kcr={kc_s/kc_r:.4f}")

    # ------------------------------------------------------------------
    # BLOCK 4: Near-Bisector (|alpha - theta/2| <= 5 deg) Critical Envelopes
    # ------------------------------------------------------------------
    print("\n[BLOCK 4] Exact Near-Bisector (|alpha - theta/2| <= 5 deg) Phase Envelopes")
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
            # Along coupled magnetopause curve rho = 1/b^2, find largest b in (0, 1) where |delta| = 5 deg
            # (Note: for 'out', |delta(b, 1/b^2)| is non-monotonic and returns to 0 as b -> 0!)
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
    # BLOCK 5: Linear Tearing Solver Verification (Harris Delta', Spectral Conv, Porcelli, 3M vs M)
    # ------------------------------------------------------------------
    print("\n[BLOCK 5] Linear Oblique Collisionless Tearing Solver Verification")
    # 5a. Harris exact Delta' = 2(1-k^2)/k
    for k in [0.2, 0.5, 0.7]:
        dp_n, _ = compute_delta_prime_general(np.tanh, lambda z: 1.0 / np.cosh(z)**2,
                                              lambda z: -2.0 * np.tanh(z) / np.cosh(z)**2, 0.0, k, Zmax=15.0, eps=1e-4)
        dp_e = 2.0 * (1.0 - k**2) / k
        rel = abs(dp_n - dp_e) / dp_e
        assert rel < 3e-4
        print(f"  Harris Delta' (k={k:.1f}): num={dp_n:.8f}, exact={dp_e:.8f}, rel_err={rel:.2e}")

    # 5b. Spectral convergence & Porcelli small-Delta' asymptotic matching on Harris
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

    # 5c. Asymmetric spectral convergence + M x M quadratic drift theorem vs full 3M x 3M complex eigensolver
    eq_chk = ExactAsymVlasovEquil(b=0.4, rho=10.0, theta_deg=90.0, beta1=0.5)
    a45 = np.deg2rad(45.0)
    ev45 = eq_chk.projected_eval(a45, di1=0.5, diamag_mode='vlasov_fluid')
    g_a80  = solve_gamma0_from_eval(ev45, 0.0, 0.3, di1=0.5, mi_me=100.0, N=80)
    g_a110 = solve_gamma0_from_eval(ev45, 0.0, 0.3, di1=0.5, mi_me=100.0, N=110)
    assert abs(g_a80 - g_a110) / g_a110 < 1e-6
    print(f"  Asymmetric spectral conv (b=0.4,rho=10,th=90,a=45,k=0.3): N80={g_a80:.10f}, N110={g_a110:.10f}, rel={abs(g_a80-g_a110)/g_a110:.2e}")

    # Cross-check M x M + exact quadratic drift identity against full 3M x 3M complex matrix
    # on an unequal-temperature asymmetric mode where BOTH Re(omega) != 0 and Im(omega) > 0
    eq_dr = ExactAsymVlasovEquil(b=0.8, rho=2.0, theta_deg=90.0, beta1=0.5, tau1=2.0, tau2=4.0, tauh=3.0)
    _, aP_dr, _, _ = eq_dr.find_pressure_peak()
    a_test = aP_dr - np.deg2rad(0.3)
    zs_t = eq_dr.find_zs(a_test)
    ev_t = eq_dr.projected_eval(a_test, di1=0.5, diamag_mode='vlasov_fluid')
    g0_fast = solve_gamma0_from_eval(ev_t, zs_t, 0.15, di1=0.5, mi_me=100.0, N=85)
    w_full, wi_s, we_s = solve_3field_drift_full(eq_dr, a_test, 0.15, di1=0.5, mi_me=100.0, N=85, drift_source='vlasov_fluid')
    w_quad = 0.5 * (we_s + wi_s) + 1j * np.sqrt(max(0.0, g0_fast**2 - (0.5 * (we_s - wi_s))**2))
    err_3m = abs(w_full - w_quad) / abs(w_quad)
    assert w_quad.imag > 0.0 and abs(w_quad.real) > 0.0 and err_3m < 1e-8
    print(f"  3Mx3M vs MxM drift-tearing identity (b=0.8,rho=2,th=90,tau1=2,tau2=4,a={np.rad2deg(a_test):.2f}d,k=0.15): "
          f"3M={w_full.real:+.7f}{w_full.imag:+.7f}j, quad={w_quad.real:+.7f}{w_quad.imag:+.7f}j, rel_err={err_3m:.2e}")

    # Marginal stability check when Delta' < 0
    dp_neg, zs65, _, _ = compute_delta_prime_eq(eq_chk, np.deg2rad(65.0), 0.4)
    g0_neg = solve_gamma0_from_eval(eq_chk.projected_eval(np.deg2rad(65.0), di1=0.5), zs65, 0.4, di1=0.5, mi_me=100.0, N=85)
    assert dp_neg < 0.0 and g0_neg == 0.0
    print(f"  Marginal stability check (a=65 deg, k=0.4): Delta'={dp_neg:+.4f} < 0 => gamma0={g0_neg:.1e} (exact 0).")

    # ------------------------------------------------------------------
    # BLOCK 6: Exact Linear Drift-Tearing Phase Boundary Delta'(alpha_P) = 0
    # ------------------------------------------------------------------
    print("\n[BLOCK 6] Exact Zero-Drift Surface alpha_P == alpha_beta & Delta'(alpha_P, k=0.1) Phase Boundary")
    print(f"  {'b':>4s} {'theta':>5s} | {'z_P':>7s} {'alpha_P':>8s} {'delta_P':>8s} | {'|zP-zB|':>8s} | {'Dp(aP,k=0.1)':>12s} | {'Regime'}")
    for b in [0.9, 0.7, 0.5, 0.4, 0.3]:
        for th_deg in [45, 90, 120, 150]:
            eq = ExactAsymVlasovEquil(b=b, rho=1.0, theta_deg=th_deg, beta1=0.5)
            zP, aP, dP, dzPB = eq.find_pressure_peak()
            assert dzPB < 1e-10
            dp, _, _, _ = compute_delta_prime_eq(eq, aP, k=0.1)
            reg = "alpha_P ACTIVE" if dp > 0.0 else "alpha_P STABLE"
            print(f"  {b:4.1f} {th_deg:5d} | {zP:+7.3f} {np.rad2deg(aP):7.2f}d {np.rad2deg(dP):+7.2f}d | {dzPB:8.1e} | {dp:+12.4f} | {reg}")

    # ------------------------------------------------------------------
    # BLOCK 7: Unified 8-Benchmark Diagnostic Table (Macroscopic vs Linear Kinetic Tearing)
    # ------------------------------------------------------------------
    print("\n[BLOCK 7] Unified 8-Benchmark Comparison Table (di1/L = 0.5 [L=2 d_i], beta1 = 0.5, mi/me = 100)")
    benchmarks = [
        ("Symmetric 90d",          1.0,  1.0,  90.0),
        ("Mild asymm 90d",         0.8,  2.0,  90.0),
        ("Equal-n (rho=1) 90d",    0.5,  1.0,  90.0),
        ("Equal-vA (rho=b^2) 90d", 0.5,  0.25, 90.0),
        ("Mod-shear MP 90d",       0.4, 10.0,  90.0),
        ("Subsolar MP 150d",       0.4, 10.0, 150.0),
        ("Flank MP 60d",           0.5,  5.0,  60.0),
        ("Opposite dens 90d",      0.5,  0.2,  90.0),
    ]
    print(f"  {'Benchmark':23s} | {'bis':>5s} | {'rate':>5s} {'out':>5s} {'eff.8':>5s} {'star':>5s} | "
          f"{'tear0':>5s} {'(g0)':>8s} | {'tearD':>5s} {'(gD)':>8s} | {'aP':>5s} | {'spread':>6s}")
    for name, b, rho, th_deg in benchmarks:
        th = np.deg2rad(th_deg)
        ar, _ = solve_quartic_angle('rate', th, b, rho)
        ao, _ = solve_quartic_angle('out',  th, b, rho)
        as_, _ = solve_quartic_angle('star', th, b, rho)
        _, _, lok_b, _ = eval_macro(0.5 * th, th, b, rho)
        ae08, _, _ = solve_alpha_rate_eff(th, b, rho, 0.8 / lok_b)

        eq = ExactAsymVlasovEquil(b=b, rho=rho, theta_deg=th_deg, beta1=0.5)
        best0, bestd, (zP, aP_deg, dP_deg) = find_tearing_peaks(eq, di1=0.5, mi_me=100.0, N=85)
        # Independently verify N=110 convergence of the reported peak gamma0!
        a0_rad = np.deg2rad(best0[0])
        g0_110 = solve_gamma0_from_eval(eq.projected_eval(a0_rad, di1=0.5), eq.find_zs(a0_rad), best0[2], di1=0.5, mi_me=100.0, N=110)
        assert abs(g0_110 - best0[1]) / max(g0_110, 1e-12) < 1e-3, f"Peak non-converged for {name}: {best0[1]} vs {g0_110}"
        assert bestd[3] <= best0[1] + 1e-12, f"Unphysical gD > g0 for {name}"

        vals_deg = [np.rad2deg(ar), np.rad2deg(ao), np.rad2deg(as_), best0[0]]
        if bestd[3] > 0.0:
            vals_deg.append(bestd[0])
            sd_str = f"{bestd[0]:5.1f} {bestd[3]:8.2e}"
        else:
            sd_str = " STAB 0.00e+00"
        spread = max(vals_deg) - min(vals_deg)
        print(f"  {name:23s} | {th_deg/2:5.1f} | {np.rad2deg(ar):5.1f} {np.rad2deg(ao):5.1f} "
              f"{np.rad2deg(ae08):5.1f} {np.rad2deg(as_):5.1f} | {best0[0]:5.1f} {best0[1]:8.2e} | "
              f"{sd_str} | {aP_deg:5.1f} | {spread:5.1f}d")

    # Mass-ratio check at realistic proton-electron ratio mi/me = 1836 on Mod-shear MP & Subsolar MP
    print("\n  Realistic proton-electron mass-ratio check (mi/me = 1836, L/di1 = 1.0):")
    for name, b, rho, th_deg in [("Mod-shear MP 90d", 0.4, 10.0, 90.0), ("Subsolar MP 150d", 0.4, 10.0, 150.0)]:
        eq = ExactAsymVlasovEquil(b=b, rho=rho, theta_deg=th_deg, beta1=0.5)
        best0, bestd, (_, aP_deg, _) = find_tearing_peaks(eq, di1=1.0, mi_me=1836.0, N=85)
        a0_rad = np.deg2rad(best0[0])
        g0_110 = solve_gamma0_from_eval(eq.projected_eval(a0_rad, di1=1.0), eq.find_zs(a0_rad), best0[2], di1=1.0, mi_me=1836.0, N=110)
        assert abs(g0_110 - best0[1]) / max(g0_110, 1e-12) < 2e-3
        sd_str = f"{bestd[0]:5.1f}d (gD={bestd[3]:.3e}, k={bestd[4]:.2f})" if bestd[3] > 0.0 else "STAB  (gD=0.000e+00, subcritical)"
        print(f"  {name:18s}: tear0={best0[0]:5.1f}d (g0={best0[1]:.3e}, k={best0[2]:.2f}) | "
              f"tearD={sd_str} | aP={aP_deg:5.1f}d")

    elapsed = time.time() - t0
    print("\n" + "=" * 84)
    print(f"ALL CHECKS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
    print("=" * 84)


if __name__ == "__main__":
    main()
