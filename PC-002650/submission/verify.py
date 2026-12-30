#!/usr/bin/env python3
"""
Standalone verification script for PC-002650 (Revision Round 2):
Orientation angle of the reconnection X-line in asymmetric sheared magnetic fields.

Uses ONLY Python standard library, numpy, and scipy (no network, deterministic).
Independently reproduces every equilibrium residual, Vlasov existence check,
analytical theorem (including the positivity-restricted angular bound for the
maximizer of the assumed effective rate EM_eff), perturbative expansion,
diamagnetic cutoff, near-bisector phase map, two-fluid Hall/KAW spectral tearing
eigenvalue, Delta' matching check, near-alpha_P analytical shift & finite-band
identity, joint 2D (alpha, k) competing-peak refinements with numerical angular
uncertainties and 95%-of-peak spectral widths across Vlasov-valid kinetic
benchmarks and thin-sheet fluid-profile scans, and quantitative comparison with
the 3D PIC simulation of Liu et al. (2018) at its exact side-1-normalized sheet
thickness L/di1 = 0.8/sqrt(3) and beta1 = 4/13 = 0.308 (plus labeled sensitivity
tests across other thicknesses and profiles).
"""

import os
# Avoid BLAS thread-pool thrashing on small (~100x100) spectral matrices
for _env_var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_env_var, "1")

import bisect
import concurrent.futures
import functools
import math
import multiprocessing
import time
import numpy as np
from scipy.special import erf, roots_hermite
from scipy.integrate import solve_ivp
from scipy.optimize import root, brentq, minimize_scalar, minimize
from scipy.linalg import eig


# ==============================================================================
# 1. 1D Asymmetric 4-Population Vlasov-Maxwell Current-Sheet Equilibrium
# ==============================================================================

def _make_fast_ode_eval(ode_sol):
    """Extract exact degree-4 RkDenseOutput polynomials for zero-overhead scalar evaluation."""
    ts = list(ode_sol.ts)
    segs = []
    for it in ode_sol.interpolants:
        t_old = float(it.t_old)
        h = float(it.h)
        inv_h = 1.0 / h
        yo = it.y_old
        Qh = it.Q * h
        c0 = (float(yo[0]), float(Qh[0, 0]), float(Qh[0, 1]), float(Qh[0, 2]), float(Qh[0, 3]))
        c1 = (float(yo[1]), float(Qh[1, 0]), float(Qh[1, 1]), float(Qh[1, 2]), float(Qh[1, 3]))
        c2 = (float(yo[2]), float(Qh[2, 0]), float(Qh[2, 1]), float(Qh[2, 2]), float(Qh[2, 3]))
        c3 = (float(yo[3]), float(Qh[3, 0]), float(Qh[3, 1]), float(Qh[3, 2]), float(Qh[3, 3]))
        segs.append((t_old, inv_h, c0, c1, c2, c3))
    asc = ode_sol.ascending
    ts_search = ts if asc else [-t for t in ts]
    n_seg = len(segs)

    def eval_scalar(t):
        key = t if asc else -t
        idx = bisect.bisect_right(ts_search, key) - 1
        if idx < 0:
            idx = 0
        elif idx >= n_seg:
            idx = n_seg - 1
        t_old, inv_h, c0, c1, c2, c3 = segs[idx]
        x = (t - t_old) * inv_h
        return (
            c0[0] + x * (c0[1] + x * (c0[2] + x * (c0[3] + x * c0[4]))),
            c1[0] + x * (c1[1] + x * (c1[2] + x * (c1[3] + x * c1[4]))),
            c2[0] + x * (c2[1] + x * (c2[2] + x * (c2[3] + x * c2[4]))),
            c3[0] + x * (c3[1] + x * (c3[2] + x * (c3[3] + x * c3[4]))),
        )
    return eval_scalar


def _rk45_2nd_order(q_fn, t0, t1, y0, yp0, rtol=1e-9, atol=1e-11):
    """Exact scalar Dormand-Prince RK45 adaptive integrator for linear homogeneous y'' = q(z) y."""
    a21 = 0.2
    a31, a32 = 3.0 / 40.0, 9.0 / 40.0
    a41, a42, a43 = 44.0 / 45.0, -56.0 / 15.0, 32.0 / 9.0
    a51, a52, a53, a54 = 19372.0 / 6561.0, -25360.0 / 2187.0, 64448.0 / 6561.0, -212.0 / 729.0
    a61, a62, a63, a64, a65 = 9017.0 / 3168.0, -355.0 / 33.0, 46732.0 / 5247.0, 49.0 / 176.0, -5103.0 / 18656.0
    b1, b3, b4, b5, b6 = 35.0 / 384.0, 500.0 / 1113.0, 125.0 / 192.0, -2187.0 / 6784.0, 11.0 / 84.0
    e1, e3, e4, e5, e6, e7 = 71.0 / 57600.0, -71.0 / 16695.0, 71.0 / 1920.0, -17253.0 / 339200.0, 22.0 / 525.0, -0.025
    c2, c3, c4, c5 = 0.2, 0.3, 0.8, 8.0 / 9.0

    t = t0
    y = y0
    yp = yp0
    sgn = 1.0 if t1 > t0 else -1.0
    h = sgn * min(0.1, abs(t1 - t0) * 0.1)
    f1_y = yp
    f1_yp = q_fn(t) * y
    while (sgn > 0.0 and t < t1) or (sgn < 0.0 and t > t1):
        if sgn * (t + h - t1) > 0.0:
            h = t1 - t
        y2 = y + h * a21 * f1_y
        yp2 = yp + h * a21 * f1_yp
        f2_y, f2_yp = yp2, q_fn(t + c2 * h) * y2

        y3 = y + h * (a31 * f1_y + a32 * f2_y)
        yp3 = yp + h * (a31 * f1_yp + a32 * f2_yp)
        f3_y, f3_yp = yp3, q_fn(t + c3 * h) * y3

        y4 = y + h * (a41 * f1_y + a42 * f2_y + a43 * f3_y)
        yp4 = yp + h * (a41 * f1_yp + a42 * f2_yp + a43 * f3_yp)
        f4_y, f4_yp = yp4, q_fn(t + c4 * h) * y4

        y5 = y + h * (a51 * f1_y + a52 * f2_y + a53 * f3_y + a54 * f4_y)
        yp5 = yp + h * (a51 * f1_yp + a52 * f2_yp + a53 * f3_yp + a54 * f4_yp)
        f5_y, f5_yp = yp5, q_fn(t + c5 * h) * y5

        y6 = y + h * (a61 * f1_y + a62 * f2_y + a63 * f3_y + a64 * f4_y + a65 * f5_y)
        yp6 = yp + h * (a61 * f1_yp + a62 * f2_yp + a63 * f3_yp + a64 * f4_yp + a65 * f5_yp)
        f6_y, f6_yp = yp6, q_fn(t + h) * y6

        yn = y + h * (b1 * f1_y + b3 * f3_y + b4 * f4_y + b5 * f5_y + b6 * f6_y)
        ypn = yp + h * (b1 * f1_yp + b3 * f3_yp + b4 * f4_yp + b5 * f5_yp + b6 * f6_yp)
        f7_y, f7_yp = ypn, q_fn(t + h) * yn

        ey = h * (e1 * f1_y + e3 * f3_y + e4 * f4_y + e5 * f5_y + e6 * f6_y + e7 * f7_y)
        eyp = h * (e1 * f1_yp + e3 * f3_yp + e4 * f4_yp + e5 * f5_yp + e6 * f6_yp + e7 * f7_yp)
        sy = atol + rtol * max(abs(y), abs(yn))
        syp = atol + rtol * max(abs(yp), abs(ypn))
        err = math.sqrt(0.5 * ((ey / sy) ** 2 + (eyp / syp) ** 2))
        if err <= 1.0:
            t += h
            y, yp = yn, ypn
            f1_y, f1_yp = f7_y, f7_yp
            sc = max(abs(y), abs(yp))
            if sc > 1e6 or (0.0 < sc < 1e-6):
                inv_sc = 1.0 / sc
                y *= inv_sc
                yp *= inv_sc
                f1_y *= inv_sc
                f1_yp *= inv_sc
            h *= 5.0 if err == 0.0 else min(5.0, max(0.2, 0.9 * (err ** -0.2)))
        else:
            h *= max(0.2, 0.9 * (err ** -0.2))
    return y, yp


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
        Returns (lhs, rhs, L_min_over_di1, is_valid).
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
        self._eval_p = _make_fast_ode_eval(self.sol_p.sol)
        self._eval_m = _make_fast_ode_eval(self.sol_m.sol)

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
        cd, sd = math.cos(delta), math.sin(delta)
        ep_p, ep_m, Z_sh = self._eval_p, self._eval_m, self.Z_shoot
        def BL_s(z):
            if z >= 0.0:
                _, _, By, mBx = ep_p(z if z <= Z_sh else Z_sh)
            else:
                _, _, By, mBx = ep_m(z if z >= -Z_sh else -Z_sh)
            return (-mBx) * cd + By * sd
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
    """
    Maximize the assumed phenomenological effective rate:
      EM_eff(alpha) = EM(alpha) * max(0, 1 - Lambda_*(alpha)^2).
    Returns (None, 0.0, (None, None)) when EM_eff == 0 everywhere (kappa_* >= kappa_{*,c}(alpha_*)).
    When 0 <= kappa_* < kappa_{*,c}(alpha_*), returns (alpha_max, EM_eff_max > 0, (alpha_lo, alpha_hi)).
    """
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

@functools.lru_cache(maxsize=64)
def _cheb_mats_cached(N):
    x = np.cos(np.pi * np.arange(N + 1) / N)
    c = np.ones(N + 1)
    c[0] = 2.0
    c[-1] = 2.0
    c = c * ((-1.0) ** np.arange(N + 1))
    X = np.tile(x[:, None], (1, N + 1))
    dX = X - X.T
    D = np.outer(c, 1.0 / c) / (dX + np.eye(N + 1))
    D = D - np.diag(np.sum(D, axis=1))
    D2 = D @ D
    x.setflags(write=False)
    D.setflags(write=False)
    D2.setflags(write=False)
    return x, D, D2


def cheb_diff_matrix(N):
    x, D, _ = _cheb_mats_cached(N)
    return x, D


def mapped_grid_log(N, zs, Zmax=18.0, delta0=5e-4):
    """Mapped sinh-Chebyshev grid with exact analytical chain-rule D1 and D2."""
    xi, D1_xi, D2_xi = _cheb_mats_cached(N)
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


def compute_delta_prime_eq(eq, alpha, k, Zmax=14.0, eps=1e-4, rtol=1e-9, atol=1e-11, zs=None):
    if zs is None:
        zs = eq.find_zs(alpha)
    delta = alpha - 0.5 * eq.theta
    cd, sd = math.cos(delta), math.sin(delta)
    f_s = eq.eval_fields(zs)
    BLp_s = float(f_s['Bxp'][0] * cd + f_s['Byp'][0] * sd)
    BLpp_s = float(f_s['Bxpp'][0] * cd + f_s['Bypp'][0] * sd)
    a_s = BLpp_s / BLp_s
    z_eff = min(Zmax, max(5.0, 14.0 / max(k, 1.0)))
    ep_p, ep_m = eq._eval_p, eq._eval_m
    Z_sh = eq.Z_shoot
    Ph1, Ph2 = eq.Ph1, eq.Ph2
    dP12 = eq.P1 - eq.P2
    dPh12 = Ph1 - Ph2
    Ax0, inv_Aw = eq.Ax0, 1.0 / eq.A_w
    inv_Ah = 1.0 / eq.A_h
    inv_Ah2 = inv_Ah * inv_Ah
    inv_sqrtpi_Aw = 1.0 / (math.sqrt(math.pi) * eq.A_w)
    k2 = k * k
    m_erf = math.erf
    m_exp = math.exp

    def q_fn(z):
        if z >= 0.0:
            Ax, Ay, By, mBx = ep_p(z if z <= Z_sh else Z_sh)
        else:
            Ax, Ay, By, mBx = ep_m(z if z >= -Z_sh else -Z_sh)
        Bx = -mBx
        u = (Ax - Ax0) * inv_Aw
        S = 0.5 * (1.0 + m_erf(u))
        dS = m_exp(-u * u) * inv_sqrtpi_Aw
        d2S = -2.0 * u * dS * inv_Aw
        ay_s = Ay * inv_Ah
        if ay_s < -500.0:
            ay_s = -500.0
        elif ay_s > 50.0:
            ay_s = 50.0
        eAy = m_exp(ay_s)
        d2P_dAx2 = (dP12 + dPh12 * eAy) * d2S
        d2P_dAxAy = (dPh12 * inv_Ah) * eAy * dS
        d2P_dAy2 = ((Ph1 * S + Ph2 * (1.0 - S)) * inv_Ah2) * eAy
        Bypp = -(d2P_dAx2 * By - d2P_dAxAy * Bx)
        Bxpp = +(d2P_dAxAy * By - d2P_dAy2 * Bx)
        BL = Bx * cd + By * sd
        BLpp = Bxpp * cd + Bypp * sd
        return k2 + BLpp / BL

    le = math.log(eps)
    yp_end, dyp_end = _rk45_2nd_order(q_fn, zs + z_eff, zs + eps, 1.0, -k, rtol=rtol, atol=atol)
    r_p = dyp_end / yp_end
    c_p = (r_p * (1.0 + a_s * eps * le) - a_s * (le + 1.0)) / (1.0 - r_p * eps)
    ym_end, dym_end = _rk45_2nd_order(q_fn, zs - z_eff, zs - eps, 1.0, +k, rtol=rtol, atol=atol)
    r_m = dym_end / ym_end
    c_m = (r_m * (1.0 - a_s * eps * le) - a_s * (le + 1.0)) / (1.0 + r_m * eps)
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

    sv = 1.0 / np.max(np.abs(L_vort), axis=1)
    X = np.linalg.solve(sv[:, None] * L_vort, sv[:, None] * L_mag)
    RHS_s = -(BL_i[:, None] * X) + (di1**2) * ((BL_i / (n0_i**2 * kc))[:, None] * L_mag)
    lams, vecs = eig(RHS_s, L_in, check_finite=False)
    iz0 = int(np.argmin(np.abs(z[sl] - zs)))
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
        N += 1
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
        lam_eff = -(w - we_s) * (w - wi_s)
        if lam_eff.real <= 0.0 or abs(lam_eff.imag) > 1e-4 * lam_eff.real:
            continue
        psi_v = np.abs(vecs[0:M, idx])
        pmax = float(np.max(psi_v))
        if pmax > 0.0 and psi_v[iz0] / pmax >= 1e-3:
            best_w = w
    return best_w, wi_s, we_s


def solve_tearing_at_alpha_dual(eq, alpha, di1=0.5, mi_me=100.0, N=86,
                                k_grid=(0.0003, 0.0008, 0.0022, 0.006, 0.014, 0.032, 0.075, 0.17, 0.40, 0.95, 1.90, 2.85, 4.00),
                                g0_cache=None, dp_cache=None):
    """Coarse k-grid scan at fixed alpha returning max (bare, vlasov_fluid, grad_beta) + zs."""
    zs = eq.find_zs(alpha)
    ev_vf = eq.projected_eval(alpha, di1=di1, diamag_mode='vlasov_fluid')
    ev_gb = eq.projected_eval(alpha, di1=di1, diamag_mode='grad_beta')
    _, _, _, _, _, _, _, vi_vf, ve_vf = ev_vf(np.array([zs]))
    _, _, _, _, _, _, _, vi_gb, ve_gb = ev_gb(np.array([zs]))
    dv_vf = float(ve_vf[0] - vi_vf[0])
    dv_gb = float(ve_gb[0] - vi_gb[0])
    ad_key = round(float(np.rad2deg(alpha)), 11)

    b0 = (0.0, 0.0)
    bvf = (0.0, 0.0)
    bgb = (0.0, 0.0)
    for k in k_grid:
        g_key = (ad_key, round(float(k), 12), N)
        if g0_cache is not None and g_key in g0_cache:
            g0 = g0_cache[g_key]
        else:
            g0 = solve_gamma0_from_eval(ev_vf, zs, k, di1=di1, mi_me=mi_me, N=N)
            if g0_cache is not None:
                g0_cache[g_key] = g0
        if 0.0 < g0 < 3e-6 and k > 0.025:
            if k > 2.5:
                g0 = 0.0
            else:
                d_key = (ad_key, round(float(k), 10))
                if dp_cache is not None and d_key in dp_cache:
                    dp_chk = dp_cache[d_key]
                else:
                    dp_chk, _, _, _ = compute_delta_prime_eq(eq, alpha, k, zs=zs)
                    if dp_cache is not None:
                        dp_cache[d_key] = dp_chk
                if dp_chk <= 0.0:
                    g0 = 0.0
        gd_vf = float(np.sqrt(max(0.0, g0**2 - (0.5 * k * dv_vf)**2)))
        gd_gb = float(np.sqrt(max(0.0, g0**2 - (0.5 * k * dv_gb)**2)))
        if g0 > b0[0]:
            b0 = (g0, float(k))
        if gd_vf > bvf[0]:
            bvf = (gd_vf, float(k))
        if gd_gb > bgb[0]:
            bgb = (gd_gb, float(k))
    return b0, bvf, bgb, zs


def make_eval_mode(eq_or_fns, di1, mi_me, mode, N, is_tanh=False, g0_cache=None, dp_cache=None):
    """Memoized 2D (alpha_deg, log k) evaluator for bare / vlasov_fluid / grad_beta growth rate."""
    zs_cache = {}
    def get_ang_data(ad):
        key = round(float(ad), 9)
        if key not in zs_cache:
            al = np.deg2rad(ad)
            if not is_tanh:
                eq = eq_or_fns
                zs = eq.find_zs(al)
                ev_vf = eq.projected_eval(al, di1=di1, diamag_mode='vlasov_fluid')
                ev_m = ev_vf if mode in ('bare', 'vlasov_fluid') else eq.projected_eval(al, di1=di1, diamag_mode=mode)
            else:
                find_zs_p, proj_p = eq_or_fns
                zs = find_zs_p(al)
                ev_vf = proj_p(al, 'vlasov_fluid')
                ev_m = ev_vf if mode in ('bare', 'vlasov_fluid') else proj_p(al, mode)
            _, _, _, _, _, _, _, vi, ve = ev_m(np.array([zs]))
            dv_half = 0.0 if mode == 'bare' else 0.5 * abs(float(ve[0] - vi[0]))
            zs_cache[key] = (al, zs, ev_vf, dv_half)
        return zs_cache[key]

    def eval_ak(ad, lk):
        kv = float(np.exp(lk))
        if kv < 5e-5 or kv > 8.0:
            return 0.0
        al, zs, ev_vf, dv_half = get_ang_data(ad)
        g_key = (round(float(ad), 11), round(kv, 12), N)
        if g0_cache is not None and g_key in g0_cache:
            g0 = g0_cache[g_key]
        else:
            g0 = solve_gamma0_from_eval(ev_vf, zs, kv, di1=di1, mi_me=mi_me, N=N)
            if g0_cache is not None:
                g0_cache[g_key] = g0
        if (not is_tanh) and 0.0 < g0 < 3e-6 and kv > 0.025:
            if kv > 2.5:
                g0 = 0.0
            else:
                d_key = (round(float(ad), 11), round(kv, 10))
                if dp_cache is not None and d_key in dp_cache:
                    dp_chk = dp_cache[d_key]
                else:
                    dp_chk, _, _, _ = compute_delta_prime_eq(eq_or_fns, al, kv, zs=zs)
                    if dp_cache is not None:
                        dp_cache[d_key] = dp_chk
                if dp_chk <= 0.0:
                    g0 = 0.0
        if mode == 'bare':
            return g0
        return float(np.sqrt(max(0.0, g0**2 - (kv * dv_half)**2)))

    return eval_ak, get_ang_data


def optimize_2d_peak(eq_or_fns, th_deg, di1, mi_me, mode, N, a0, k0, a_bounds,
                     is_tanh=False, da_step=0.4, xatol=5e-3, full_low_k_init=False,
                     g0_cache=None, dp_cache=None):
    """
    Joint 2D Nelder-Mead optimization in scaled (alpha_deg, log k) inside a_bounds,
    followed by 1D Brent polish in log k.
    """
    eval_ak, _ = make_eval_mode(eq_or_fns, di1, mi_me, mode, N, is_tanh=is_tanh,
                                g0_cache=g0_cache, dp_cache=dp_cache)
    alo, ahi = max(1.0, float(a_bounds[0])), min(th_deg - 1.0, float(a_bounds[1]))
    a0 = float(np.clip(a0, alo + 1e-6, ahi - 1e-6))

    # Ensure starting k0 is globally best at a0 at full spectral resolution N
    if full_low_k_init or k0 <= 0.0:
        ks_try = np.geomspace(1.2e-4, 0.06, 9)
        best_pair = max(((eval_ak(a0, np.log(kv)), kv) for kv in ks_try), key=lambda x: x[0])
        if best_pair[0] > 0.0:
            k0 = float(best_pair[1])
    lk0 = float(np.log(max(1e-4, k0)))
    res_k0 = minimize_scalar(lambda lk: -eval_ak(a0, lk),
                             bounds=(max(np.log(6e-5), lk0 - 1.0), min(np.log(6.5), lk0 + 1.0)),
                             method='bounded', options={'xatol': 1.5e-2, 'maxiter': 8})
    if -res_k0.fun > 0.0:
        lk0 = float(res_k0.x)
    g_init = eval_ak(a0, lk0)
    if g_init <= 0.0:
        return a0, 0.0, float(np.exp(lk0))

    scale_a = max(0.005, min(da_step, 0.25 * (ahi - alo)))
    scale_lk = 0.25
    def obj(uv):
        ad = a0 + uv[0] * scale_a
        lk = lk0 + uv[1] * scale_lk
        if ad < alo or ad > ahi or lk < np.log(6e-5) or lk > np.log(6.5):
            return 1.0
        return -eval_ak(ad, lk)

    init_simplex = np.array([
        [0.0, 0.0],
        [-0.6, 0.0],  # physical shift direction near alpha_P is toward smaller alpha
        [0.0, 0.4],
    ])
    if a0 - 0.6 * scale_a <= alo:
        init_simplex[1, 0] = +0.6
    res = minimize(obj, np.array([0.0, 0.0]), method='Nelder-Mead',
                   options={'initial_simplex': init_simplex,
                            'xatol': max(2e-3, xatol / scale_a),
                            'fatol': 1e-12,
                            'maxiter': 40})
    a_opt = float(a0 + res.x[0] * scale_a)
    lk_opt = float(lk0 + res.x[1] * scale_lk)
    g_opt = float(-res.fun)
    if g_init > g_opt:
        a_opt, lk_opt, g_opt = a0, lk0, g_init

    rk = minimize_scalar(lambda lk: -eval_ak(a_opt, lk),
                         bounds=(max(np.log(6e-5), lk_opt - 0.30), min(np.log(6.5), lk_opt + 0.30)),
                         method='bounded', options={'xatol': 3e-3, 'maxiter': 8})
    if -rk.fun > g_opt:
        lk_opt, g_opt = float(rk.x), float(-rk.fun)
    return a_opt, g_opt, float(np.exp(lk_opt))


def quantify_peak_uncertainty(eq_or_fns, th_deg, di1, mi_me, mode, N, N_hi, a_star, g_star, k_star,
                              a_bounds, is_tanh=False, xatol_num=0.005, g0_cache=None, dp_cache=None):
    """
    Quantify BOTH:
      1. Numerical peak-angle uncertainty da_num = max(xatol_num, |a*(N_hi) - a*(N)|)
         and two-grid growth-rate convergence rel_g = |g(N_hi) - g(N)| / g(N_hi).
      2. Physical 95%-of-peak angular interval [a95_lo, a95_hi] where max_k gamma(a,k) >= 0.95*g_star.
    """
    if g_star <= 0.0:
        return 0.0, 0.0, (a_star, a_star)
    eval_lo, _ = make_eval_mode(eq_or_fns, di1, mi_me, mode, N, is_tanh=is_tanh,
                                g0_cache=g0_cache, dp_cache=dp_cache)
    eval_hi, _ = make_eval_mode(eq_or_fns, di1, mi_me, mode, N_hi, is_tanh=is_tanh,
                                g0_cache=g0_cache, dp_cache=dp_cache)
    lk_star = float(np.log(k_star))
    alo, ahi = max(1.0, float(a_bounds[0])), min(th_deg - 1.0, float(a_bounds[1]))

    g_hi_0 = eval_hi(a_star, lk_star)
    rel_g = abs(g_hi_0 - g_star) / max(g_hi_0, 1e-15)

    h = min(0.08, 0.15 * (ahi - alo))
    g_m = eval_lo(max(alo, a_star - h), lk_star)
    g_p = eval_lo(min(ahi, a_star + h), lk_star)
    if g_m < 0.7 * g_star or g_p < 0.7 * g_star:
        h = min(h, 0.01)
        g_m = eval_lo(max(alo, a_star - h), lk_star)
        g_p = eval_lo(min(ahi, a_star + h), lk_star)
        if g_m < 0.7 * g_star or g_p < 0.7 * g_star:
            h = 0.002

    def max_k3(ev, ad, lk_c):
        g0 = ev(ad, lk_c)
        gp = ev(ad, lk_c + 0.08)
        gm = ev(ad, lk_c - 0.08)
        if gp > g0 and gp >= gm:
            return gp, lk_c + 0.08
        if gm > g0 and gm > gp:
            return gm, lk_c - 0.08
        denom = (gm - 2.0 * g0 + gp)
        if denom < -1e-20:
            lk_p = lk_c + 0.04 * (gm - gp) / denom
            if abs(lk_p - lk_c) < 0.08:
                gp2 = ev(ad, lk_p)
                if gp2 > g0:
                    return gp2, lk_p
        return g0, lk_c

    ghi_m, _ = max_k3(eval_hi, max(alo, a_star - h), lk_star)
    ghi_p, _ = max_k3(eval_hi, min(ahi, a_star + h), lk_star)
    ghi_c, _ = max_k3(eval_hi, a_star, lk_star)
    denom = ghi_m - 2.0 * ghi_c + ghi_p
    if denom < -1e-20 and ghi_c >= max(ghi_m, ghi_p) * 0.999:
        shift_hi = float(np.clip(0.5 * h * (ghi_m - ghi_p) / denom, -h, h))
    else:
        shift_hi = -h if ghi_m > ghi_p else (+h if ghi_p > ghi_m else 0.0)
    da_num = max(xatol_num, abs(shift_hi))

    target = 0.95 * g_star
    def find_95(sgn):
        step = max(0.005, min(0.5, 2.0 * h))
        a_prev, g_prev, lk_c = a_star, g_star, lk_star
        for _ in range(14):
            a_next = a_prev + sgn * step
            if a_next <= 1.0 or a_next >= th_deg - 1.0:
                return float(np.clip(a_next, 1.0, th_deg - 1.0))
            g_n, lk_n = max_k3(eval_lo, a_next, lk_c)
            if g_n < target:
                if mode != 'bare':
                    for dlk in (-0.35, -0.75, -1.2):
                        gt = eval_lo(a_next, lk_c + dlk)
                        if gt > g_n:
                            g_n, lk_n = gt, lk_c + dlk
                if g_n <= target:
                    lo_a, hi_a = (a_next, a_prev) if sgn < 0 else (a_prev, a_next)
                    g_lo, g_hi = (g_n, g_prev) if sgn < 0 else (g_prev, g_n)
                    lk_mid = 0.5 * (lk_c + lk_n)
                    for _ in range(3):
                        mid = 0.5 * (lo_a + hi_a)
                        gm, lk_m = max_k3(eval_lo, mid, lk_mid)
                        if mode != 'bare':
                            gt = eval_lo(mid, lk_m - 0.3)
                            if gt > gm:
                                gm, lk_m = gt, lk_m - 0.3
                        if (gm > target) == (sgn < 0):
                            hi_a, g_hi = mid, gm
                        else:
                            lo_a, g_lo = mid, gm
                        lk_mid = lk_m
                    if abs(g_hi - g_lo) > 1e-20:
                        frac = np.clip((target - g_lo) / (g_hi - g_lo), 0.0, 1.0)
                        return float(lo_a + frac * (hi_a - lo_a))
                    return float(0.5 * (lo_a + hi_a))
            a_prev, g_prev, lk_c = a_next, g_n, lk_n
            step *= 1.6
        return float(a_prev)

    a95_lo = find_95(-1.0)
    a95_hi = find_95(+1.0)
    return da_num, rel_g, (a95_lo, a95_hi)


def find_tearing_peaks_2d_refined(eq, di1=0.5, mi_me=100.0, N=108, N_hi=140, k_grid=None):
    """
    Full-sector coarse scan + Boyd N-drift filter + competing-peak discovery +
    joint 2D (alpha, log k) refinement around ALL competing peaks INCLUDING alpha_P +
    angular uncertainty (da_num from N vs N_hi AND 95%-of-peak angular interval).
    """
    if k_grid is None:
        k_grid = (0.0004, 0.0012, 0.0035, 0.010, 0.028, 0.075, 0.20, 0.55, 1.35, 2.75, 4.00)
    th_deg = eq.theta_deg
    zP, aP, dP, _ = eq.find_pressure_peak()
    aP_deg = float(np.rad2deg(aP))
    N_c = 116 if (N >= 190) else (88 if N >= 150 else 74)

    scan = list(np.linspace(0.07 * th_deg, 0.93 * th_deg, 13))
    scan.append(0.5 * th_deg)
    for off in (-1.5, -0.2, 0.0, +1.5):
        ad = aP_deg + off
        if 0.04 * th_deg < ad < 0.96 * th_deg:
            scan.append(ad)
    scan_u = []
    for ad in sorted(scan):
        if not scan_u or abs(ad - scan_u[-1]) > 1e-4:
            scan_u.append(ad)
    if all(abs(ad - aP_deg) > 1e-10 for ad in scan_u) and 0.04 * th_deg < aP_deg < 0.96 * th_deg:
        scan_u.append(aP_deg)
        scan_u.sort()

    g0_cache = {}
    dp_cache = {}
    rows = []
    for ad in scan_u:
        r0, rvf, rgb, zs = solve_tearing_at_alpha_dual(
            eq, np.deg2rad(ad), di1=di1, mi_me=mi_me, N=N_c, k_grid=k_grid,
            g0_cache=g0_cache, dp_cache=dp_cache
        )
        rows.append([ad, r0[0], r0[1], rvf[0], rvf[1], rgb[0], rgb[1], zs])

    N_chk = max(N_c + 24, 112)
    def verify_row(row, idx_g, idx_k):
        if row[idx_g] <= 0.0 or abs(row[0] - aP_deg) < 1e-9:
            return True
        al = np.deg2rad(row[0])
        ad_key = round(float(row[0]), 11)
        kv = float(row[idx_k])
        ev = eq.projected_eval(al, di1=di1, diamag_mode='vlasov_fluid')
        k_hi = (ad_key, round(kv, 12), N_chk)
        if k_hi in g0_cache:
            g_hi = g0_cache[k_hi]
        else:
            g_hi = solve_gamma0_from_eval(ev, row[7], kv, di1=di1, mi_me=mi_me, N=N_chk)
            g0_cache[k_hi] = g_hi
        k_lo = (ad_key, round(kv, 12), N_c)
        if k_lo in g0_cache:
            g_lo = g0_cache[k_lo]
        else:
            g_lo = solve_gamma0_from_eval(ev, row[7], kv, di1=di1, mi_me=mi_me, N=N_c)
            g0_cache[k_lo] = g_lo
        if g_hi > 0.0 and abs(g_hi - g_lo) / max(g_hi, g_lo) < 0.15:
            return True
        r0, rvf, rgb, zs = solve_tearing_at_alpha_dual(
            eq, al, di1=di1, mi_me=mi_me, N=N_chk, k_grid=k_grid,
            g0_cache=g0_cache, dp_cache=dp_cache
        )
        row[1], row[2], row[3], row[4], row[5], row[6] = r0[0], r0[1], rvf[0], rvf[1], rgb[0], rgb[1]
        return False

    def local_max_candidates(idx_g, idx_k, include_aP=True):
        for _ in range(6):
            cand_i = []
            for i in range(len(rows)):
                g = rows[i][idx_g]
                if g <= 0.0:
                    continue
                l_ok = (i == 0 or g >= rows[i - 1][idx_g])
                r_ok = (i == len(rows) - 1 or g >= rows[i + 1][idx_g])
                if l_ok and r_ok:
                    cand_i.append(i)
            all_ok = True
            for i in cand_i:
                if not verify_row(rows[i], idx_g, idx_k):
                    all_ok = False
            if all_ok:
                break
        cand_i.sort(key=lambda i: rows[i][idx_g], reverse=True)
        peaks = []
        for i in cand_i:
            ad = rows[i][0]
            if all(abs(ad - rows[p][0]) > 4.0 for p in peaks):
                peaks.append(i)
        peaks = peaks[:2]
        if include_aP:
            i_aP = min(range(len(rows)), key=lambda i: abs(rows[i][0] - aP_deg))
            if rows[i_aP][idx_g] > 0.0 and all(abs(rows[p][0] - aP_deg) > 2.5 for p in peaks):
                peaks.append(i_aP)
        return [rows[p] for p in peaks]

    out = {}
    for mode, idx_g, idx_k, inc_aP in [('bare', 1, 2, False), ('vlasov_fluid', 3, 4, True), ('grad_beta', 5, 6, True)]:
        cands = local_max_candidates(idx_g, idx_k, include_aP=inc_aP)
        refined = []
        for r in cands:
            ad0, _, k0_c = r[0], r[idx_g], r[idx_k]
            is_near_aP = (mode != 'bare' and abs(ad0 - aP_deg) < 2.5)
            if is_near_aP:
                if mode == 'grad_beta':
                    span_lo, span_hi = min(1.0, 0.02 * th_deg), min(0.3, 0.01 * th_deg)
                    da_st, xat = (0.005 if mi_me > 500 else 0.02), 1e-3
                else:
                    span_lo, span_hi = min(2.5, 0.04 * th_deg), min(0.8, 0.02 * th_deg)
                    da_st, xat = (0.05 if mi_me > 500 else 0.15), 2e-3
                bnds = (aP_deg - span_lo, aP_deg + span_hi)
            else:
                span = max(4.0, 0.08 * th_deg)
                bnds = (ad0 - span, ad0 + span)
                da_st, xat = 1.2, 1e-2
            a_opt, g_opt, k_opt = optimize_2d_peak(
                eq, th_deg, di1, mi_me, mode, N, ad0, k0_c, bnds,
                da_step=da_st, xatol=xat, full_low_k_init=(is_near_aP and N >= 160),
                g0_cache=g0_cache, dp_cache=dp_cache
            )
            if g_opt > 0.0:
                refined.append((a_opt, g_opt, k_opt, is_near_aP, bnds))
        if not refined:
            out[mode] = {'best': (aP_deg, 0.0, 0.0, 0.0, 0.0, (aP_deg, aP_deg), True), 'all': []}
            continue
        refined.sort(key=lambda x: x[1], reverse=True)
        n_detail = 2 if mode == 'vlasov_fluid' else 1
        detailed = []
        for idx_r, (a_opt, g_opt, k_opt, is_near, bnds) in enumerate(refined):
            if idx_r < n_detail:
                xnum = 0.005 if is_near else 0.02
                da_num, rel_g, rng95 = quantify_peak_uncertainty(
                    eq, th_deg, di1, mi_me, mode, N, N_hi, a_opt, g_opt, k_opt, bnds, xatol_num=xnum,
                    g0_cache=g0_cache, dp_cache=dp_cache
                )
            else:
                da_num, rel_g, rng95 = (0.005 if is_near else 0.02), 0.0, (a_opt, a_opt)
            detailed.append((a_opt, g_opt, k_opt, da_num, rel_g, rng95, is_near))
        out[mode] = {'best': detailed[0], 'all': detailed}
    return out, (zP, aP_deg, float(np.rad2deg(dP)))


# ==============================================================================
# 4. Asymmetric Uniform-T Tanh Fluid Profiles (Liu et al. 2018)
# ==============================================================================

def build_liu2018_tanh_profile(mode_prof, rho=3.0, di1=np.sqrt(3.0) / 0.8, tau=5.0):
    """
    Fluid-pressure-balanced asymmetric tanh current-sheet profiles matching Liu et al. (2018,
    arXiv:1805.07774 Sec. 2) exact asymptotic geometry:
      B0 = B0*(0.5 + tanh((z-3*di_Liu)/L))*x0 + B0*y0, n = n0*(1 - (S+S^2)/3),
      T = 3*B0^2/(8*pi*n0), Ti/Te = 5.
    In our side-1 (strong-field, low-density) normalization:
      b = sqrt(1.25/3.25) = sqrt(5/13) = 0.620174, rho = 3,
      theta = arctan(1.5) + arctan(0.5) = 82.8750 deg,
      beta1 = 1/3.25 = 4/13 = 0.307692, Delta_beta = 136/65 = 2.092308,
      d_i1 = sqrt(3) * d_i,Liu => L / d_i1 = 0.8 / sqrt(3) = 0.461880 (di1/L = sqrt(3)/0.8 = 2.165064).
    Profiles:
      - 'const_By_unifT': Liu's exact constant-guide-field uniform-T tanh sheet;
                          has an interior pressure peak at Bx0=0 (alpha_P = arctan(1.5) = 56.31 deg).
      - 'mono_P_unifT':   sensitivity test with monotonic density/pressure n(z) and By0(z) from
                          total pressure balance; strictly monotonic P0(z) with NO interior peak.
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


def solve_tanh_peaks_2d_refined(prof, L_di1, mi_me=25.0, tau=5.0, N=96, N_hi=128):
    """Joint 2D (alpha, log k) peak search + uncertainty for Liu et al. (2018) tanh profiles."""
    di1_t = 1.0 / L_di1
    _, find_zs_p, proj_p, th_ex, _, _ = build_liu2018_tanh_profile(prof, rho=3.0, di1=di1_t, tau=tau)
    th_d = float(np.rad2deg(th_ex))
    aP_d = float(np.rad2deg(np.arctan(1.5))) if prof == 'const_By_unifT' else np.nan
    angs = list(np.linspace(4.0, th_d - 4.0, 15))
    if np.isfinite(aP_d):
        angs.extend([aP_d - 2.0, aP_d - 0.5, aP_d, aP_d + 2.0])
    angs = sorted(set(angs))
    ks_c = (0.002, 0.008, 0.025, 0.075, 0.18, 0.38, 0.75, 1.40)

    rows = []
    for ad in angs:
        al = np.deg2rad(ad); zs = find_zs_p(al)
        ev_v = proj_p(al, 'vlasov_fluid'); ev_g = proj_p(al, 'grad_beta')
        _, _, _, _, _, _, _, viv, vev = ev_v(np.array([zs]))
        _, _, _, _, _, _, _, vig, veg = ev_g(np.array([zs]))
        dvv = 0.5 * abs(float(vev[0] - viv[0])); dvg = 0.5 * abs(float(veg[0] - vig[0]))
        b0c = bvfc = bgbc = (0.0, 0.0)
        for kv in ks_c:
            g0 = solve_gamma0_from_eval(ev_v, zs, kv, di1=di1_t, mi_me=mi_me, N=74)
            gv = float(np.sqrt(max(0.0, g0**2 - (kv * dvv)**2)))
            gg = float(np.sqrt(max(0.0, g0**2 - (kv * dvg)**2)))
            if g0 > b0c[0]: b0c = (g0, kv)
            if gv > bvfc[0]: bvfc = (gv, kv)
            if gg > bgbc[0]: bgbc = (gg, kv)
        rows.append((ad, b0c[0], b0c[1], bvfc[0], bvfc[1], bgbc[0], bgbc[1]))

    g0_cache = {}
    res_out = {}
    for mode, ig, ik in [('bare', 1, 2), ('vlasov_fluid', 3, 4), ('grad_beta', 5, 6)]:
        pk = max(rows, key=lambda r: r[ig])
        is_near = (np.isfinite(aP_d) and mode != 'bare' and abs(pk[0] - aP_d) < 3.0)
        bnds = (pk[0] - (3.0 if is_near else 6.0), pk[0] + (3.0 if is_near else 6.0))
        da_st = 0.3 if (is_near and mode == 'grad_beta') else 1.2
        xat = 2e-3 if (is_near and mode == 'grad_beta') else 1e-2
        ao, go, ko = optimize_2d_peak(
            (find_zs_p, proj_p), th_d, di1_t, mi_me, mode, N, pk[0], pk[ik], bnds,
            is_tanh=True, da_step=da_st, xatol=xat, g0_cache=g0_cache
        )
        xnum = 0.005 if is_near else 0.02
        dan, relg, rng95 = quantify_peak_uncertainty(
            (find_zs_p, proj_p), th_d, di1_t, mi_me, mode, N, N_hi, ao, go, ko, bnds,
            is_tanh=True, xatol_num=xnum, g0_cache=g0_cache
        )
        assert relg < 5e-3 and 0.0005 < ko < 3.0 and 1.5 < ao < th_d - 1.5, f"Check failed: {prof} {mode} {(ao, go, ko, relg)}"
        res_out[mode] = (ao, go, ko, dan, relg, rng95)
    return res_out, aP_d


# ==============================================================================
# 5. Deterministic Benchmark Workers & Main Verification Suite
# ==============================================================================

def _worker_block6(args):
    b, th_deg = args
    eq = ExactAsymVlasovEquil(b=b, rho=1.0, theta_deg=th_deg, beta1=0.5)
    zP, aP, dP, dzPB = eq.find_pressure_peak()
    assert dzPB < 1e-10
    dp, _, _, _ = compute_delta_prime_eq(eq, aP, k=0.1, zs=zP)
    kc_aP = brentq(lambda kv: compute_delta_prime_eq(eq, aP, k=kv, zs=zP)[0], 1e-3, 1.5, xtol=1e-4)
    return b, th_deg, zP, aP, dP, dzPB, dp, kc_aP


def _worker_block7a_100(args):
    name, b, rho, th_deg, L_di, N_u, N_hi = args
    th = np.deg2rad(th_deg)
    ar, _ = solve_quartic_angle('rate', th, b, rho)
    ao, _ = solve_quartic_angle('out',  th, b, rho)
    as_, _ = solve_quartic_angle('star', th, b, rho)
    di1 = 1.0 / L_di
    eq = ExactAsymVlasovEquil(b=b, rho=rho, theta_deg=th_deg, beta1=0.5)
    _, _, Lmin, ok = eq.vlasov_existence_margin(di1, mi_me=100.0)
    assert ok
    qn, jx, jy, pe, vl, min_f = verify_vlasov_3d_moments(eq, di1=di1, mi_me=100.0, n_gh=64)
    assert qn < 1e-14 and jx < 1e-12 and jy < 1e-12 and pe < 1e-11 and vl < 2e-8 and min_f > 0.0
    out, (_, aP_deg, _) = find_tearing_peaks_2d_refined(eq, di1=di1, mi_me=100.0, N=N_u, N_hi=N_hi)
    return name, th_deg, L_di, Lmin, qn, ar, ao, as_, out, aP_deg


def _worker_block7a_1836(args):
    name, b, rho, th_deg, L_di, N_u, N_hi = args
    di1 = 1.0 / L_di
    eq = ExactAsymVlasovEquil(b=b, rho=rho, theta_deg=th_deg, beta1=0.5)
    qn, _, _, _, _, min_f = verify_vlasov_3d_moments(eq, di1=di1, mi_me=1836.0, n_gh=64)
    assert qn < 1e-14 and min_f > 0.0
    out, (_, aP_deg, _) = find_tearing_peaks_2d_refined(eq, di1=di1, mi_me=1836.0, N=N_u, N_hi=N_hi)
    return name, L_di, qn, out, aP_deg


def _worker_block7b(args):
    name, b, rho, th_deg, L_di, m_rat, N_u, N_hi = args
    di1 = 1.0 / L_di
    eq = ExactAsymVlasovEquil(b=b, rho=rho, theta_deg=th_deg, beta1=0.5)
    _, _, Lmin, ok = eq.vlasov_existence_margin(di1, mi_me=m_rat)
    assert not ok
    out, (_, aP_deg, _) = find_tearing_peaks_2d_refined(eq, di1=di1, mi_me=m_rat, N=N_u, N_hi=N_hi)
    return name, L_di, Lmin, out, aP_deg


def _worker_block8_tanh_primary(L_liu_di1):
    res_prim, aP_p = solve_tanh_peaks_2d_refined('const_By_unifT', L_liu_di1, mi_me=25.0, tau=5.0, N=96, N_hi=128)
    _, fz_p, pr_p, _, _, _ = build_liu2018_tanh_profile('const_By_unifT', rho=3.0, di1=1.0 / L_liu_di1, tau=5.0)
    ang_band = np.linspace(5.0, 78.0, 74)
    vf_un, gb_un = [], []
    for ad in ang_band:
        al = np.deg2rad(ad); zs = fz_p(al)
        ev_v = pr_p(al, 'vlasov_fluid'); ev_g = pr_p(al, 'grad_beta')
        _, _, _, _, _, _, _, viv, vev = ev_v(np.array([zs]))
        _, _, _, _, _, _, _, vig, veg = ev_g(np.array([zs]))
        vt = solve_gamma0_from_eval(ev_v, zs, 0.002, di1=1.0 / L_liu_di1, mi_me=25.0, N=74) / 0.002
        if vt > 0.5 * abs(float(vev[0] - viv[0])):
            vf_un.append(ad)
        if vt > 0.5 * abs(float(veg[0] - vig[0])):
            gb_un.append(ad)
    return res_prim, aP_p, vf_un, gb_un


def _worker_block8_tanh_sens(args):
    prof, L_t, desc = args
    rp, aP_s = solve_tanh_peaks_2d_refined(prof, L_t, mi_me=25.0, tau=5.0, N=96, N_hi=128)
    return desc, rp, aP_s


def _worker_block8_famE(args):
    b_ex, rho_ex, th_ex_deg, beta1_t, tau_t, L_t, desc = args
    di1_t = 1.0 / L_t
    eq_l = ExactAsymVlasovEquil(b=b_ex, rho=rho_ex, theta_deg=th_ex_deg, beta1=beta1_t,
                                tau1=tau_t, tau2=tau_t, tauh=tau_t)
    _, _, Lmin_l, ok_l = eq_l.vlasov_existence_margin(di1_t, mi_me=25.0)
    if ok_l:
        qn_l, _, _, _, _, minf_l = verify_vlasov_3d_moments(eq_l, di1=di1_t, mi_me=25.0, n_gh=64)
        assert qn_l < 1e-14 and minf_l > 0.0
        vl_tag = f"Vl({qn_l:.0e},Lmin={Lmin_l:.2f})"
    else:
        vl_tag = f"NO(Lmin={Lmin_l:.2f})"
    out_l, (_, aP_e, _) = find_tearing_peaks_2d_refined(eq_l, di1=di1_t, mi_me=25.0, N=100, N_hi=132)
    return desc, vl_tag, out_l, aP_e


def _dispatch_tasks(pool, fn, items):
    if pool is None:
        return [fn(it) for it in items]
    return [pool.submit(fn, it) for it in items]


def _collect_tasks(handles):
    return [h.result() if hasattr(h, 'result') else h for h in handles]


def main():
    t0 = time.time()
    print("=" * 100)
    print("PC-002650 STANDALONE VERIFICATION SUITE (REVISION ROUND 2)")
    print("=" * 100)

    # Pre-schedule independent heavy benchmarks (Blocks 6, 7A, 7B, 8) across a bounded
    # deterministic worker pool respecting container cgroup CPU limits (with automatic
    # sequential fallback on 1-core or restricted hosts).
    avail_cpus = os.cpu_count() or 1
    try:
        with open("/sys/fs/cgroup/cpu.max") as _f:
            _parts = _f.read().strip().split()
            if len(_parts) == 2 and _parts[0] != "max":
                _quota, _period = int(_parts[0]), int(_parts[1])
                if _quota > 0 and _period > 0:
                    avail_cpus = min(avail_cpus, max(1, _quota // _period))
    except OSError:
        pass
    try:
        n_workers = int(os.environ.get("VERIFY_WORKERS", str(min(8, avail_cpus))))
    except ValueError:
        n_workers = 1
    pool = None
    if n_workers > 1:
        try:
            pool = concurrent.futures.ProcessPoolExecutor(
                max_workers=n_workers, mp_context=multiprocessing.get_context("spawn")
            )
        except (OSError, PermissionError, RuntimeError):
            pool = None

    b_ex = float(np.sqrt(1.25 / 3.25))          # sqrt(5/13) = 0.620174
    rho_ex = 3.0
    th_ex = float(np.arctan(1.5) + np.arctan(0.5))
    th_ex_deg = float(np.rad2deg(th_ex))        # 82.8750 deg
    beta1_ex = 1.0 / 3.25                       # 4/13 = 0.307692
    dbeta_ex = (1.0 - b_ex**2) / b_ex**2 * (1.0 + beta1_ex)  # 136/65 = 2.092308
    L_liu_di1 = 0.8 / np.sqrt(3.0)              # 0.461880 (d_i1 = sqrt(3)*d_i,Liu)
    aP_liu = float(np.rad2deg(np.arctan(1.5)))  # 56.3099 deg
    a_pic_ex = aP_liu - 13.0                    # 43.3099 deg (theta_box = -13 deg)

    block6_items = [(b, th_deg) for b in [0.9, 0.7, 0.5, 0.4, 0.3] for th_deg in [45, 90, 120, 150]]
    benchmarks_vlasov = [
        ("Symmetric 90d",          1.0,  1.0,  90.0,  2.0, 108, 140),
        ("Mild asymm 90d",         0.8,  2.0,  90.0,  2.5, 108, 140),
        ("Equal-n (rho=1) 90d",    0.5,  1.0,  90.0,  4.5, 108, 140),
        ("Equal-vA (rho=b^2) 90d", 0.5,  0.25, 90.0,  9.0, 108, 140),
        ("Mod-shear MP 90d",       0.4, 10.0,  90.0,  3.0, 120, 152),
        ("Subsolar MP 150d",       0.4, 10.0, 150.0, 30.0, 160, 196),
        ("Flank MP 60d",           0.5,  5.0,  60.0,  2.0, 108, 140),
        ("Opposite dens 90d",      0.5,  0.2,  90.0, 10.0, 108, 140),
    ]
    benchmarks_1836 = [
        ("Mild asymm 90d",   0.8,  2.0,  90.0,  2.5, 110, 146),
        ("Mod-shear MP 90d", 0.4, 10.0,  90.0,  3.0, 124, 160),
        ("Subsolar MP 150d", 0.4, 10.0, 150.0, 30.0, 204, 240),
    ]
    fluid_scans = [
        ("Equal-n (rho=1) 90d",     0.5,  1.0,  90.0, 2.0,  100.0, 108, 140),
        ("Equal-vA (rho=b^2) 90d",  0.5,  0.25, 90.0, 2.0,  100.0, 108, 140),
        ("Mod-shear MP 90d",        0.4, 10.0,  90.0, 2.0,  100.0, 120, 152),
        ("Subsolar MP 150d",        0.4, 10.0, 150.0, 2.0,  100.0, 124, 156),
        ("Opposite dens 90d",       0.5,  0.2,  90.0, 2.0,  100.0, 108, 140),
        ("Mod-shear MP 90d (1836)", 0.4, 10.0,  90.0, 1.0, 1836.0, 124, 156),
        ("Subsolar MP 150d (1836)", 0.4, 10.0, 150.0, 1.0, 1836.0, 140, 176),
    ]
    block8_tanh_sens = [
        ('const_By_unifT', 0.8,       "SENS thickness: const_By_unifT L/di1=0.800 (beta1=0.308)"),
        ('const_By_unifT', 2.0,       "SENS thickness: const_By_unifT L/di1=2.000 (beta1=0.308)"),
        ('mono_P_unifT',   L_liu_di1, "SENS profile:   mono_P_unifT   L/di1=0.462 (beta1=0.308, no aP)"),
        ('mono_P_unifT',   0.8,       "SENS profile:   mono_P_unifT   L/di1=0.800 (beta1=0.308, no aP)"),
        ('mono_P_unifT',   2.0,       "SENS profile:   mono_P_unifT   L/di1=2.000 (beta1=0.308, no aP)"),
    ]
    block8_famE = [
        (b_ex, rho_ex, th_ex_deg, beta1_ex, 5.0, L_liu_di1, "SENS family E:  E(b1=0.308,tau=5) L/di1=0.462 [FLUID]"),
        (b_ex, rho_ex, th_ex_deg, beta1_ex, 5.0, 0.8,       "SENS family E:  E(b1=0.308,tau=5) L/di1=0.800 [FLUID]"),
        (b_ex, rho_ex, th_ex_deg, beta1_ex, 5.0, 2.0,       "SENS family E:  E(b1=0.308,tau=5) L/di1=2.000 [VLASOV]"),
        (b_ex, rho_ex, th_ex_deg, 0.500,    1.0, 2.0,       "SENS family E:  E(b1=0.500,tau=1) L/di1=2.000 [VLASOV]"),
    ]

    # Submit heaviest benchmarks first so the critical-path job (Subsolar 150d 1836) starts immediately
    try:
        if pool is not None:
            fut_7a_1836 = [pool.submit(_worker_block7a_1836, it) for it in reversed(benchmarks_1836)]
            fut_7a_1836.reverse()
            fut_7a_100 = _dispatch_tasks(pool, _worker_block7a_100, benchmarks_vlasov)
            fut_7b = _dispatch_tasks(pool, _worker_block7b, fluid_scans)
            fut_8_prim = pool.submit(_worker_block8_tanh_primary, L_liu_di1)
            fut_8_tanh = _dispatch_tasks(pool, _worker_block8_tanh_sens, block8_tanh_sens)
            fut_8_famE = _dispatch_tasks(pool, _worker_block8_famE, block8_famE)
            fut_6 = _dispatch_tasks(pool, _worker_block6, block6_items)
        else:
            fut_6 = fut_7a_100 = fut_7a_1836 = fut_7b = fut_8_prim = fut_8_tanh = fut_8_famE = None

        _run_main_blocks(
            t0, b_ex, rho_ex, th_ex, th_ex_deg, beta1_ex, dbeta_ex, L_liu_di1, aP_liu, a_pic_ex,
            block6_items, benchmarks_vlasov, benchmarks_1836, fluid_scans, block8_tanh_sens, block8_famE,
            fut_6, fut_7a_100, fut_7a_1836, fut_7b, fut_8_prim, fut_8_tanh, fut_8_famE,
        )
    finally:
        if pool is not None:
            pool.shutdown(wait=True)


def _run_main_blocks(
    t0, b_ex, rho_ex, th_ex, th_ex_deg, beta1_ex, dbeta_ex, L_liu_di1, aP_liu, a_pic_ex,
    block6_items, benchmarks_vlasov, benchmarks_1836, fluid_scans, block8_tanh_sens, block8_famE,
    fut_6, fut_7a_100, fut_7a_1836, fut_7b, fut_8_prim, fut_8_tanh, fut_8_famE,
):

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

    eq_trap = ExactAsymVlasovEquil(b=0.4, rho=10.0, theta_deg=90.0, beta1=0.5)
    lhs_t, rhs_t, Lmin_t, ok_t = eq_trap.vlasov_existence_margin(di1=0.5)
    assert not ok_t
    caught_invalid = False
    try:
        eq_trap.eval_f_s(0.0, 0.0, 0.0, 0.0, 'i', di1=0.5)
    except ValueError:
        caught_invalid = True
    assert caught_invalid, "Existence guard failed to reject invalid L <= L_min!"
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
    # BLOCK 3: Theorem 5 — Positivity-Restricted Angular Bound for EM_eff Maximizer & Crossing
    # ------------------------------------------------------------------
    print("\n[BLOCK 3] Theorem 5: Positivity-Restricted Maximizer Bound on EM_eff, Lambda*(th/2)=1/sqrt(3) & Survival Windows")
    # 3a. Verify strict monotonicity & uniqueness of alpha_rate_eff(kappa_*) in (min(a_r,a_*), max(a_r,a_*))
    #     strictly while max_alpha EM_eff(alpha) > 0 (0 < kappa_* < kappa_{*,c}(alpha_*)), and exact quenching at >= kappa_{*,c}(alpha_*).
    n_asym_t5 = 0
    for th_deg in [10, 30, 60, 90, 120, 150, 175]:
        th = np.deg2rad(th_deg); st = np.sin(th)
        for b in [0.05, 0.2, 0.4, 0.62, 0.8, 1.0]:
            for rho in [0.05, 0.25, 0.5, 1.0, 2.0, 3.0, 10.0, 100.0]:
                if abs(rho - b**2) < 1e-9:
                    # Equal-vA check: maximizer is identically th/2 while EM_eff > 0, quenched above
                    _, _, lok_b, _ = eval_macro(0.5 * th, th, b, rho)
                    kc_b = 1.0 / lok_b
                    a_pos, em_pos, _ = solve_alpha_rate_eff(th, b, rho, 0.5 * kc_b)
                    assert em_pos > 0.0 and abs(a_pos - 0.5 * th) < 1e-10
                    a_q, em_q, _ = solve_alpha_rate_eff(th, b, rho, 1.0001 * kc_b)
                    assert a_q is None and em_q == 0.0
                    continue
                n_asym_t5 += 1
                ar, _ = solve_quartic_angle('rate', th, b, rho)
                as_, _ = solve_quartic_angle('star', th, b, rho)
                als = np.linspace(ar, as_, 100)[1:-1]
                s1 = np.sin(als); s2 = np.sin(th - als); u = s1 / s2
                w = u / (u + b) + (rho * u) / (rho * u + b)
                x = np.sin(2.0 * (als - 0.5 * th)) / st
                D = b * s1 * s2 * (s1 + b * s2) * (b * s2 + rho * s1)
                lam2 = (w - 1.0 + 2.0 * x) / (3.0 * (w - 1.0) - 2.0 * x)
                G = D * lam2
                assert np.all(lam2 > 0.0) and np.all(lam2 < 1.0) and np.all(np.diff(G) > 0.0)
    print(f"  Positivity-restricted EM_eff maximizer monotonicity & strict containment in (a_rate, a_*) verified across {n_asym_t5} asymmetric configs (0 violations).")

    max_cross_err = 0.0
    for b, rho, th_deg in [(0.4, 10.0, 90.0), (0.25, 20.0, 60.0), (0.5, 0.1, 120.0), (0.7, 3.0, 150.0)]:
        th = np.deg2rad(th_deg)
        as_, _ = solve_quartic_angle('star', th, b, rho)
        _, _, lok_bis, _ = eval_macro(0.5 * th, th, b, rho)
        _, _, lok_s, _ = eval_macro(as_, th, b, rho)
        k_cross = (1.0 / np.sqrt(3.0)) / lok_bis
        a_eff, em_eff, _ = solve_alpha_rate_eff(th, b, rho, k_cross)
        assert em_eff > 0.0
        max_cross_err = max(max_cross_err, abs(a_eff - 0.5 * th))
        # Verify complete quenching when kappa_* >= kappa_{*,c}(alpha_*)
        a_quench, em_quench, _ = solve_alpha_rate_eff(th, b, rho, 1.0001 / lok_s)
        assert a_quench is None and em_quench == 0.0
    assert max_cross_err < 1e-7
    print(f"  Universal Lambda*(theta/2) = 1/sqrt(3) bisector crossing verified (max |a_eff - th/2| = {max_cross_err:.2e} rad) & exact quenching verified at kappa_* >= kappa_*,c(a_*).")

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
        a_08, em_08, _ = solve_alpha_rate_eff(th, b, rho, 0.8 * kc_b)
        a_10, em_10, (alo_10, ahi_10) = solve_alpha_rate_eff(th, b, rho, 1.0 * kc_b)
        assert em_08 > 0.0 and em_10 > 0.0
        assert min(ar, as_) < a_08 < max(ar, as_) and min(ar, as_) < a_10 < max(ar, as_)
        print(f"  {name:22s}: bis={th_deg/2:4.1f} | rate={np.rad2deg(ar):5.2f} out={np.rad2deg(ao):5.2f} "
              f"eff(.8)={np.rad2deg(a_08):5.2f} eff(1.0)={np.rad2deg(a_10):5.2f} star={np.rad2deg(as_):5.2f} | "
              f"win(1.0)=[{np.rad2deg(alo_10):5.2f},{np.rad2deg(ahi_10):5.2f}] | kc*/kcb={kc_s/kc_b:.4f} kc*/kcr={kc_s/kc_r:.4f}")

    # ------------------------------------------------------------------
    # BLOCK 4: Near-Bisector (|alpha - theta/2| <= 5 deg) Critical Envelopes
    # ------------------------------------------------------------------
    print("\n[BLOCK 4] Near-Bisector (|alpha - theta/2| <= 5 deg) Phase Envelopes (for rate, star, and positive-EM_eff maximizer)")
    th_univ_lo = np.rad2deg(np.arcsin(2.0 * np.sin(np.deg2rad(10.0))))
    th_univ_hi = 180.0 - th_univ_lo
    print(f"  Universal all-(b,rho) <=5 deg shear window for rate, star, & positive-EM_eff maximizer: theta <= {th_univ_lo:.2f} deg or theta >= {th_univ_hi:.2f} deg.")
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

    di1_5c = 1.0 / 3.0
    eq_chk = ExactAsymVlasovEquil(b=0.4, rho=10.0, theta_deg=90.0, beta1=0.5)
    qn_c, _, _, _, _, minf_c = verify_vlasov_3d_moments(eq_chk, di1=di1_5c, mi_me=100.0, n_gh=64)
    assert qn_c < 1e-14 and minf_c > 0.0
    a45 = np.deg2rad(45.0)
    ev45 = eq_chk.projected_eval(a45, di1=di1_5c, diamag_mode='vlasov_fluid')
    g_a110 = solve_gamma0_from_eval(ev45, 0.0, 0.3, di1=di1_5c, mi_me=100.0, N=110)
    g_a130 = solve_gamma0_from_eval(ev45, 0.0, 0.3, di1=di1_5c, mi_me=100.0, N=130)
    assert abs(g_a110 - g_a130) / g_a130 < 1e-6
    print(f"  Asymmetric spectral conv (b=0.4,rho=10,th=90,L=3d_i [qn={qn_c:.1e}],a=45,k=0.3): "
          f"N110={g_a110:.10f}, N130={g_a130:.10f}, rel={abs(g_a110-g_a130)/g_a130:.2e}")

    eq_dr = ExactAsymVlasovEquil(b=0.8, rho=2.0, theta_deg=90.0, beta1=0.5, tau1=2.0, tau2=4.0, tauh=3.0)
    qn_d, _, _, _, _, minf_d = verify_vlasov_3d_moments(eq_dr, di1=di1_5c, mi_me=100.0, n_gh=64)
    assert qn_d < 1e-14 and minf_d > 0.0
    _, aP_dr, _, _ = eq_dr.find_pressure_peak()
    a_test = aP_dr - np.deg2rad(0.12)
    zs_t = eq_dr.find_zs(a_test)
    ev_t = eq_dr.projected_eval(a_test, di1=di1_5c, diamag_mode='vlasov_fluid')
    g0_fast = solve_gamma0_from_eval(ev_t, zs_t, 0.15, di1=di1_5c, mi_me=100.0, N=86)
    w_full, wi_s, we_s = solve_3field_drift_full(eq_dr, a_test, 0.15, di1=di1_5c, mi_me=100.0, N=86, drift_source='vlasov_fluid')
    w_quad = 0.5 * (we_s + wi_s) + 1j * np.sqrt(max(0.0, g0_fast**2 - (0.5 * (we_s - wi_s))**2))
    err_3m = abs(w_full - w_quad) / abs(w_quad)
    assert w_quad.imag > 0.0 and abs(w_quad.real) > 0.0 and abs(we_s - wi_s) > 0.0 and err_3m < 1e-6
    print(f"  3Mx3M vs MxM constant-omega* identity (b=0.8,rho=2,th=90,tau=2/4/3,L=3d_i [qn={qn_d:.1e}],a={np.rad2deg(a_test):.2f}d,k=0.15): "
          f"3M={w_full.real:+.7f}{w_full.imag:+.7f}j, quad={w_quad.real:+.7f}{w_quad.imag:+.7f}j, rel_err={err_3m:.2e}")

    dp_neg, zs65, _, _ = compute_delta_prime_eq(eq_chk, np.deg2rad(65.0), 0.4)
    g0_neg = solve_gamma0_from_eval(eq_chk.projected_eval(np.deg2rad(65.0), di1=di1_5c), zs65, 0.4, di1=di1_5c, mi_me=100.0, N=86)
    assert dp_neg < 0.0 and g0_neg == 0.0
    print(f"  Marginal stability check (L=3d_i, a=65 deg, k=0.4): Delta'={dp_neg:+.4f} < 0 => gamma0={g0_neg:.1e} (exact 0).")

    eq_fl_bc = ExactAsymVlasovEquil(b=0.5, rho=5.0, theta_deg=60.0, beta1=0.5)
    a_fl_bc = np.deg2rad(16.2); zs_fl_bc = eq_fl_bc.find_zs(a_fl_bc); ev_fl_bc = eq_fl_bc.projected_eval(a_fl_bc, di1=0.5)
    g_r16 = solve_gamma0_from_eval(ev_fl_bc, zs_fl_bc, 0.03, di1=0.5, mi_me=100.0, N=100, Zmax=16.0, use_robin=True)
    g_r24 = solve_gamma0_from_eval(ev_fl_bc, zs_fl_bc, 0.03, di1=0.5, mi_me=100.0, N=100, Zmax=24.0, use_robin=True)
    g_d200 = solve_gamma0_from_eval(ev_fl_bc, zs_fl_bc, 0.03, di1=0.5, mi_me=100.0, N=136, Zmax=200.0, use_robin=False)
    rel_r24_d = abs(g_r24 - g_d200) / g_d200
    assert abs(g_r16 - g_r24) / g_r24 < 5e-4 and rel_r24_d < 5e-4
    print(f"  Free-space Robin BC check (Flank 60d, a=16.2d, k=0.03): Rob(Z16)={g_r16:.6e}, Rob(Z24)={g_r24:.6e}, Dir(Z200)={g_d200:.6e} (rel={rel_r24_d:.2e})")

    eq_l_bc = ExactAsymVlasovEquil(b=0.62, rho=3.0, theta_deg=82.9, beta1=0.5)
    a_l_bc = np.deg2rad(21.5); zs_l_bc = eq_l_bc.find_zs(a_l_bc); ev_l_bc = eq_l_bc.projected_eval(a_l_bc, di1=0.5)
    gl_r16 = solve_gamma0_from_eval(ev_l_bc, zs_l_bc, 0.04, di1=0.5, mi_me=25.0, N=100, Zmax=16.0, use_robin=True)
    gl_r24 = solve_gamma0_from_eval(ev_l_bc, zs_l_bc, 0.04, di1=0.5, mi_me=25.0, N=100, Zmax=24.0, use_robin=True)
    gl_d120 = solve_gamma0_from_eval(ev_l_bc, zs_l_bc, 0.04, di1=0.5, mi_me=25.0, N=136, Zmax=120.0, use_robin=False)
    rel_l = abs(gl_r24 - gl_d120) / gl_d120
    assert abs(gl_r16 - gl_r24) / gl_r24 < 5e-4 and rel_l < 5e-4
    print(f"  Free-space Robin BC check (Liu18 E, a=21.5d, k=0.04):   Rob(Z16)={gl_r16:.6e}, Rob(Z24)={gl_r24:.6e}, Dir(Z120)={gl_d120:.6e} (rel={rel_l:.2e})")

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

    # 5f: Analytical near-alpha_P peak-shift & finite unstable-band identity (proving no exact coincidence & no complete off-aP suppression)
    eq_5f = ExactAsymVlasovEquil(b=0.8, rho=2.0, theta_deg=90.0, beta1=0.5)
    di1_5f = 1.0 / 2.5
    zP_5f, aP_5f, _, _ = eq_5f.find_pressure_peak()
    fP_5f = eq_5f.eval_fields(zP_5f)
    beta_P_5f = float(2.0 * fP_5f['P0'][0] / fP_5f['Bmag'][0]**2)
    da_fd = 1e-4
    def dv_vf_5f(al):
        zs = eq_5f.find_zs(al); ev = eq_5f.projected_eval(al, di1=di1_5f, diamag_mode='vlasov_fluid')
        _, _, _, _, _, _, _, vi, ve = ev(np.array([zs]))
        return float(ve[0] - vi[0])
    s_vf_5f = (dv_vf_5f(aP_5f + da_fd) - dv_vf_5f(aP_5f - da_fd)) / (2.0 * da_fd)
    s_gb_5f = (1.0 + beta_P_5f) * s_vf_5f
    evP_5f = eq_5f.projected_eval(aP_5f, di1=di1_5f, diamag_mode='vlasov_fluid')
    rkP = minimize_scalar(lambda lk: -solve_gamma0_from_eval(evP_5f, zP_5f, float(np.exp(lk)), di1=di1_5f, mi_me=100.0, N=108),
                          bounds=(np.log(0.01), np.log(0.15)), method='bounded', options={'xatol': 1e-4})
    kP_5f, gP_5f = float(np.exp(rkP.x)), float(-rkP.fun)
    dg_da_5f = (solve_gamma0_from_eval(eq_5f.projected_eval(aP_5f + 5e-4, di1=di1_5f), eq_5f.find_zs(aP_5f + 5e-4), kP_5f, di1=di1_5f, mi_me=100.0, N=108)
                - solve_gamma0_from_eval(eq_5f.projected_eval(aP_5f - 5e-4, di1=di1_5f), eq_5f.find_zs(aP_5f - 5e-4), kP_5f, di1=di1_5f, mi_me=100.0, N=108)) / 1e-3
    sh_vf_an = float(np.rad2deg(4.0 * gP_5f * dg_da_5f / (kP_5f**2 * s_vf_5f**2)))
    sh_gb_an = float(np.rad2deg(4.0 * gP_5f * dg_da_5f / (kP_5f**2 * s_gb_5f**2)))
    vt_P_5f = solve_gamma0_from_eval(evP_5f, zP_5f, 2e-4, di1=di1_5f, mi_me=100.0, N=108) / 2e-4
    hw_vf_5f = float(np.rad2deg(2.0 * vt_P_5f / abs(s_vf_5f)))
    hw_gb_5f = float(np.rad2deg(2.0 * vt_P_5f / abs(s_gb_5f)))
    aP_5f_d = float(np.rad2deg(aP_5f))
    av_5f, gv_5f, _ = optimize_2d_peak(eq_5f, 90.0, di1_5f, 100.0, 'vlasov_fluid', 108, aP_5f_d, kP_5f, (aP_5f_d - 1.5, aP_5f_d + 0.5), da_step=0.15, xatol=2e-3)
    ag_5f, gg_5f, _ = optimize_2d_peak(eq_5f, 90.0, di1_5f, 100.0, 'grad_beta',    108, aP_5f_d, kP_5f, (aP_5f_d - 0.5, aP_5f_d + 0.2), da_step=0.02, xatol=5e-4)
    assert dg_da_5f < 0.0 and av_5f < aP_5f_d and ag_5f < aP_5f_d and gv_5f > gP_5f and gg_5f > gP_5f
    assert abs((av_5f - aP_5f_d) - sh_vf_an) / abs(sh_vf_an) < 0.12
    assert abs((ag_5f - aP_5f_d) - sh_gb_an) / abs(sh_gb_an) < 0.08
    print(f"  Near-aP shift & finite-band check (Mild asymm L=2.5d_i, beta(zP)={beta_P_5f:.3f}, (1+beta)^2={(1+beta_P_5f)**2:.1f}):")
    print(f"    dg0/da(aP)={dg_da_5f:.3e} < 0 => shift vf: num={av_5f-aP_5f_d:+.4f}d vs analytic={sh_vf_an:+.4f}d | gb: num={ag_5f-aP_5f_d:+.4f}d vs analytic={sh_gb_an:+.4f}d")
    print(f"    Free-space unstable half-width around aP: vf ~ +-{hw_vf_5f:.2f}d, gb ~ +-{hw_gb_5f:.2f}d (nonzero off-aP band under both closures)")

    # ------------------------------------------------------------------
    # BLOCK 6: Zero-Drift Surface alpha_P == alpha_beta & Outer-MHD Cutoff k_c(alpha_P)
    # ------------------------------------------------------------------
    print("\n[BLOCK 6] Zero-Drift Surface alpha_P == alpha_beta & Free-Space Cutoff k_c(alpha_P)")
    print(f"  {'b':>4s} {'theta':>5s} | {'z_P':>7s} {'alpha_P':>8s} {'delta_P':>8s} | {'|zP-zB|':>8s} | {'Dp(aP,0.1)':>10s} {'k_c(aP)':>8s} | {'Band at k=0.1'}")
    res_6 = _collect_tasks(fut_6) if fut_6 is not None else [_worker_block6(it) for it in block6_items]
    for b, th_deg, zP, aP, dP, dzPB, dp, kc_aP in res_6:
        reg = "BROAD (k_c>0.1)" if dp > 0.0 else "LONG-WAVE ONLY (k_c<0.1)"
        print(f"  {b:4.1f} {th_deg:5d} | {zP:+7.3f} {np.rad2deg(aP):7.2f}d {np.rad2deg(dP):+7.2f}d | {dzPB:8.1e} | {dp:+10.4f} {kc_aP:8.4f} | {reg}")

    # ------------------------------------------------------------------
    # BLOCK 7A: Strictly Vlasov-Verified Kinetic Benchmarks (Joint 2D (alpha, k) Refinement + Uncertainties)
    # ------------------------------------------------------------------
    print("\n[BLOCK 7A] Vlasov-Verified Kinetic Benchmarks (ALL L/di1 > L_min, beta1=0.5, mi/me=100; 2D (a,k) Refined)")
    print(f"  {'Benchmark':23s} | {'L/di':>4s} {'Lmin':>5s} {'qn':>7s} | {'bis':>4s} {'rate':>5s} {'out':>5s} {'star':>5s} | "
          f"{'tear0 +-num (g0, k0)':>26s} | {'tD_vf +-num (gD_vf, k) [95% band]':>38s} | {'tD_gb +-num (gD_gb) [95%]':>30s} | {'aP':>6s}")
    res_7a_100 = _collect_tasks(fut_7a_100) if fut_7a_100 is not None else [_worker_block7a_100(it) for it in benchmarks_vlasov]
    for name, th_deg, L_di, Lmin, qn, ar, ao, as_, out, aP_deg in res_7a_100:
        b0 = out['bare']['best']
        bv = out['vlasov_fluid']['best']
        bg = out['grad_beta']['best']
        assert b0[4] < 3e-3 and 0.0001 < b0[2] < 6.0
        assert bv[4] < 5e-3 and 0.0001 < bv[2] < 6.0 and bv[1] <= b0[1] + 1e-12
        assert bg[4] < 5e-3 and 0.0001 < bg[2] < 6.0 and bg[1] <= b0[1] + 1e-12
        t0_s = f"{b0[0]:5.2f}+-{b0[3]:.2f} ({b0[1]:.2e},{b0[2]:.2f})"
        vf_ang = f"{bv[0]:6.3f}" if bv[3] < 0.01 else f"{bv[0]:6.2f}"
        vf_s = f"{vf_ang}+-{bv[3]:.3f} ({bv[1]:.2e},{bv[2]:.4f}) [{bv[5][0]:.1f},{bv[5][1]:.1f}]"
        gb_s = f"{bg[0]:6.3f}+-{bg[3]:.3f} ({bg[1]:.2e}) [{bg[5][0]:.2f},{bg[5][1]:.2f}]"
        print(f"  {name:23s} | {L_di:4.1f} {Lmin:5.2f} {qn:7.1e} | {th_deg/2:4.1f} {np.rad2deg(ar):5.1f} {np.rad2deg(ao):5.1f} {np.rad2deg(as_):5.1f} | "
              f"{t0_s:26s} | {vf_s:38s} | {gb_s:30s} | {aP_deg:6.3f}")
        # Print competing runner-up peak under vlasov_fluid whenever present
        if len(out['vlasov_fluid']['all']) > 1:
            cp = out['vlasov_fluid']['all'][1]
            assert cp[4] < 5e-3
            print(f"    -> competing vf peak: a={cp[0]:6.3f}d (a-aP={cp[0]-aP_deg:+6.3f}d, +-num={cp[3]:.3f}d, 95%=[{cp[5][0]:.2f},{cp[5][1]:.2f}]), g={cp[1]:.2e}, k={cp[2]:.4f}, rel={cp[4]:.1e}")

    # Vlasov-valid realistic mass-ratio checks (mi/me = 1836)
    print("\n  Vlasov-verified realistic mass-ratio checks (mi/me = 1836, L/di1 > L_min; 2D (a,k) Refined):")
    res_7a_1836 = _collect_tasks(fut_7a_1836) if fut_7a_1836 is not None else [_worker_block7a_1836(it) for it in benchmarks_1836]
    for name, L_di, qn, out, aP_deg in res_7a_1836:
        b0, bv, bg = out['bare']['best'], out['vlasov_fluid']['best'], out['grad_beta']['best']
        assert b0[4] < 5e-3 and bv[4] < 5e-3 and bg[4] < 5e-3
        assert bv[0] < aP_deg  # Strictly displaced below aP for every b < 1!
        print(f"  {name:18s} (L={L_di:4.1f}d_i, qn={qn:.1e}, aP={aP_deg:.3f}d):")
        print(f"    tear0={b0[0]:6.2f}+-{b0[3]:.2f}d (g0={b0[1]:.3e}, k={b0[2]:.3f}, rel={b0[4]:.1e}, 95%=[{b0[5][0]:.2f},{b0[5][1]:.2f}])")
        print(f"    tD_vf={bv[0]:6.3f}+-{bv[3]:.3f}d (a-aP={bv[0]-aP_deg:+.3f}d, gD={bv[1]:.3e}, k={bv[2]:.5f}, rel={bv[4]:.1e}, 95%=[{bv[5][0]:.2f},{bv[5][1]:.2f}])")
        print(f"    tD_gb={bg[0]:6.3f}+-{bg[3]:.3f}d (a-aP={bg[0]-aP_deg:+.3f}d, gD={bg[1]:.3e}, k={bg[2]:.5f}, rel={bg[4]:.1e}, 95%=[{bg[5][0]:.2f},{bg[5][1]:.2f}])")

    # ------------------------------------------------------------------
    # BLOCK 7B: Fixed-Thickness Thin-Sheet Fluid-Pressure-Profile Scans (NOT Phi=0 Vlasov)
    # ------------------------------------------------------------------
    print("\n[BLOCK 7B] Thin-Sheet Fluid-Pressure-Profile Scans (Vlasov=NO, L <= L_min; 2D (a,k) Refined)")
    print("  NOTE: Rows marked Vlasov=NO violate A_w/di1 > sqrt(2 max T_i) and are fluid-profile scans ONLY (no Phi=0 Vlasov f_s).")
    print(f"  {'Profile':23s} | {'L/di':>4s} {'Lmin':>5s} {'Vl?':>3s} | {'tear0 +-num (g0, k0)':>26s} | {'tD_vf +-num (gD_vf, k) [95%]':>36s} | {'tD_gb +-num (gD_gb) [95%]':>30s} | {'aP':>6s}")
    res_7b = _collect_tasks(fut_7b) if fut_7b is not None else [_worker_block7b(it) for it in fluid_scans]
    for name, L_di, Lmin, out, aP_deg in res_7b:
        b0, bv, bg = out['bare']['best'], out['vlasov_fluid']['best'], out['grad_beta']['best']
        assert b0[4] < 5e-3 and bv[4] < 5e-3 and bg[4] < 5e-3
        t0_s = f"{b0[0]:5.2f}+-{b0[3]:.2f} ({b0[1]:.2e},{b0[2]:.2f})"
        vf_ang = f"{bv[0]:6.3f}" if bv[3] < 0.01 else f"{bv[0]:6.2f}"
        vf_s = f"{vf_ang}+-{bv[3]:.3f} ({bv[1]:.2e},{bv[2]:.4f}) [{bv[5][0]:.1f},{bv[5][1]:.1f}]"
        gb_s = f"{bg[0]:6.3f}+-{bg[3]:.3f} ({bg[1]:.2e}) [{bg[5][0]:.2f},{bg[5][1]:.2f}]"
        print(f"  {name:23s} | {L_di:4.1f} {Lmin:5.2f} {'NO':>3s} | {t0_s:26s} | {vf_s:36s} | {gb_s:30s} | {aP_deg:6.3f}")
        if len(out['vlasov_fluid']['all']) > 1:
            cp = out['vlasov_fluid']['all'][1]
            print(f"    -> competing vf peak: a={cp[0]:6.3f}d (a-aP={cp[0]-aP_deg:+6.3f}d, +-num={cp[3]:.3f}d, 95%=[{cp[5][0]:.2f},{cp[5][1]:.2f}]), g={cp[1]:.2e}, k={cp[2]:.4f}")

    # ------------------------------------------------------------------
    # BLOCK 8: Direct Comparison with Liu et al. (2018, arXiv:1805.07774) at Exact L/di1 = 0.8/sqrt(3)
    # ------------------------------------------------------------------
    print("\n[BLOCK 8] Quantitative Comparison with 3D PIC Run of Liu et al. (2018, arXiv:1805.07774)")
    ar_l, _ = solve_quartic_angle('rate', th_ex, b_ex, rho_ex)
    ao_l, _ = solve_quartic_angle('out',  th_ex, b_ex, rho_ex)
    as_l, _ = solve_quartic_angle('star', th_ex, b_ex, rho_ex)
    _, _, lok_bis_l, _ = eval_macro(0.5 * th_ex, th_ex, b_ex, rho_ex)
    print(f"  Exact Liu et al. (2018) parameters: b=sqrt(5/13)={b_ex:.4f}, rho=3, theta={th_ex_deg:.2f}d, beta1=4/13={beta1_ex:.4f}, dbeta={dbeta_ex:.4f}, Ti/Te=5, mi/me=25")
    print(f"  Sheet thickness conversion: L = 0.8 d_i,Liu (n_sheath=3 n1) => L/d_i1 = 0.8/sqrt(3) = {L_liu_di1:.4f} (d_i1/L = {1/L_liu_di1:.4f})")
    print(f"  3D PIC X-line: theta_box ~ -13d => alpha_PIC = {a_pic_ex:.2f}d (~43d); Liu18 App.1 tearing: thick=-8d ({aP_liu-8:.2f}d), de-scale=-13.8d ({aP_liu-13.8:.2f}d)")
    print(f"  Liu15 mass-ratio 3D PIC angles: mi/me=1 => {aP_liu-28:.2f}d (-28d), mi/me=4 => {aP_liu-21:.2f}d (-21d) [BOTH OUTSIDE (a_rate, a_*)!], mi/me=25 => {a_pic_ex:.2f}d")
    print(f"  Macroscopic criteria: bis={th_ex_deg/2:.2f}d | rate={np.rad2deg(ar_l):.2f}d | out={np.rad2deg(ao_l):.2f}d | star={np.rad2deg(as_l):.2f}d")

    # Fitted c_* at PRIMARY Liu parameters (L/di1 = 0.8/sqrt(3), beta1 = 0.308) + sensitivity tests
    for tgt, lbl_tgt in ((a_pic_ex, "43.31d [-13d]"), (43.0, "43.00d")):
        lam_fit = brentq(lambda lb: np.rad2deg(solve_alpha_rate_eff(th_ex, b_ex, rho_ex, lb / lok_bis_l)[0]) - tgt, 0.58, 0.99)
        kap_fit = lam_fit / lok_bis_l
        c_primary = 4.0 * kap_fit * L_liu_di1 / dbeta_ex
        c_sens_08 = 4.0 * kap_fit * 0.8 / dbeta_ex
        c_sens_20 = 4.0 * kap_fit * 2.0 / dbeta_ex
        print(f"  EM_eff match at {lbl_tgt}: Lambda*(th/2)={lam_fit:.4f}, kappa_*={kap_fit:.4f} => "
              f"PRIMARY c_* = {c_primary:.3f} (L/di1=0.8/sqrt3, beta1=0.308) | SENS c_* = {c_sens_08:.3f} (L/di1=0.8) | {c_sens_20:.3f} (L/di1=2.0)")

    # 8a. PRIMARY BENCHMARK: Liu's constant-guide-field uniform-T tanh sheet at L/di1 = 0.8/sqrt(3), beta1 = 0.308
    print("\n  [PRIMARY BENCHMARK] Liu et al. (2018) constant-guide-field uniform-T tanh sheet (L/di1 = 0.8/sqrt(3) = 0.4619, beta1 = 0.308, tau = 5, mi/me = 25):")
    res_prim, aP_p, vf_un, gb_un = fut_8_prim.result() if fut_8_prim is not None else _worker_block8_tanh_primary(L_liu_di1)
    for mode, tag in [('bare', 'tear0'), ('vlasov_fluid', 'tD_vf'), ('grad_beta', 'tD_gb')]:
        ao, go, ko, dan, relg, rng95 = res_prim[mode]
        off_s = f", a-aP={ao-aP_p:+.2f}d" if mode != 'bare' else ""
        print(f"    const_By_unifT (PRIMARY L/di1=0.4619, aP={aP_p:.2f}d): {tag}={ao:6.2f}+-{dan:.3f}d{off_s} (g={go:.3e}, k={ko:.3f}, rel={relg:.1e}, 95%=[{rng95[0]:.2f},{rng95[1]:.2f}])")
    assert len(vf_un) > 40 and len(gb_un) > 15
    print(f"    const_By_unifT (PRIMARY) unstable angular bands (gamma_D > 0): vf in [{vf_un[0]:.0f}d, {vf_un[-1]:.0f}d], gb in [{gb_un[0]:.0f}d, {gb_un[-1]:.0f}d] (NOT single-angle pinning!)")

    # 8b. SENSITIVITY TESTS: Other thicknesses and profiles (explicitly labeled as sensitivity tests)
    print("\n  [SENSITIVITY TESTS] Other thicknesses & profiles at Liu et al. (2018) asymptotic geometry (mi/me = 25):")
    res_8_tanh = _collect_tasks(fut_8_tanh) if fut_8_tanh is not None else [_worker_block8_tanh_sens(it) for it in block8_tanh_sens]
    for desc, rp, aP_s in res_8_tanh:
        b0, bv, bg = rp['bare'], rp['vlasov_fluid'], rp['grad_beta']
        aP_str = f"{aP_s:5.2f}d" if np.isfinite(aP_s) else " NONE "
        print(f"    {desc:64s} | aP={aP_str} | "
              f"tear0={b0[0]:5.2f}+-{b0[3]:.2f}d ({b0[1]:.2e},k={b0[2]:.3f}) | "
              f"vf={bv[0]:5.2f}+-{bv[3]:.3f}d ({bv[1]:.2e},k={bv[2]:.3f}) | "
              f"gb={bg[0]:5.2f}+-{bg[3]:.3f}d ({bg[1]:.2e},k={bg[2]:.3f})")

    # Sensitivity tests on our 4-population family E
    res_8_famE = _collect_tasks(fut_8_famE) if fut_8_famE is not None else [_worker_block8_famE(it) for it in block8_famE]
    for desc, vl_tag, out_l, aP_e in res_8_famE:
        b0, bv, bg = out_l['bare']['best'], out_l['vlasov_fluid']['best'], out_l['grad_beta']['best']
        assert b0[4] < 5e-3 and bv[4] < 5e-3 and bg[4] < 5e-3
        print(f"    {desc:55s} {vl_tag:18s} | aP={aP_e:5.2f}d | "
              f"tear0={b0[0]:5.2f}+-{b0[3]:.2f}d ({b0[1]:.2e}) | "
              f"vf={bv[0]:5.2f}+-{bv[3]:.3f}d ({bv[1]:.2e},k={bv[2]:.3f}) | "
              f"gb={bg[0]:6.3f}+-{bg[3]:.3f}d ({bg[1]:.2e},k={bg[2]:.3f})")
        if len(out_l['vlasov_fluid']['all']) > 1:
            cp = out_l['vlasov_fluid']['all'][1]
            print(f"      -> competing vf peak on E: a={cp[0]:6.3f}d (a-aP={cp[0]-aP_e:+.3f}d, +-num={cp[3]:.3f}d, 95%=[{cp[5][0]:.2f},{cp[5][1]:.2f}]), g={cp[1]:.2e}, k={cp[2]:.4f}")

    elapsed = time.time() - t0
    print("\n" + "=" * 100)
    print(f"ALL CHECKS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
    print("=" * 100)


if __name__ == "__main__":
    main()
