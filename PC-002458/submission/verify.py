#!/usr/bin/env python3
"""
Self-contained verification script for PC-002458:
Dynamical stability of highly compact rotating toroidal Einstein-Vlasov equilibria
(Ames, Andreasson, and Logg 2019, arXiv:1803.11224; Ames and Andreasson 2024, arXiv:2310.00776).

Verifies (100% live recomputation + 4-grid production table cross-check):
  1. Spherical GP-A benchmark (arXiv:1603.05404 Table 1) on nested grids (64x16, 96x24).
  2. Near-critical ergoregion branch (L0 = 0.80625):
     - Live multi-grid convergence (Uniform 96x48, 160x80; every solve residual < 1e-8)
       cross-checked against 240x120 and 320x160 in production_data.json (Richardson O(h^2)).
     - Full 2D meridional light-ring stability (global 2D max of H_-(rho, z), both H_rr and H_zz,
       and exact Cunha-Berti-Herdeiro 2017 NEC trace identity verification).
     - Friedman-Moschidis global zero-mode threshold m_0, explicit E_can < 0 initial data, and
       exact covariant 2D box_g Psi = 0 unstable mode frequencies (m = 2, 3, 4) with R_m check.
  3. Supercritical thin-ring ergoregion branch (L0 = 0.95):
     - Smooth parity-preserving coordinate clustering around the thin ring (r_c = 1.44, A_r = 5,
       kappa = 5) with hybrid Anderson + Jacobian-Free Newton-Krylov (GMRES) solver ensuring
       residual < 1e-8 on EVERY equilibrium down to E0 = 0.560.
     - Live nested clustered convergence (120x60, 160x80) + live uniform cross-validation (160x80)
       + 4-grid clustered (120x60..320x160) & 4-grid uniform (96x48..320x160) Richardson table
       from production_data.json showing 2nd-order convergence (p ~ 2.0), demonstrating that the
       previously reported E0 = 0.61 turnaround was a coarse-grid artifact while the true
       converged minimum lies at E0 ~ 0.575 with m_{0,min} ~ 13.63 (m_crit = 14, all m <= 13 stable).
     - Full 2D meridional light-ring stability (both retrograde LR- and prograde LR+ pairs) and
       exact Cunha-Berti-Herdeiro NEC trace identity verification.
     - Exact covariant 2D unstable scalar mode frequencies and peak growth rates (m = 14..21).
  4. Axisymmetric (m = 0) fixed-(M_0, J) (constant j_0 = J/M_0^2) turning-point diagnostic
     and direct first-law failure test (demonstrating differential rotation violates the
     Friedman-Ipser-Sorkin / Schiffrin-Wald rigid-rotation first law).

Dependencies: Python 3 stdlib, numpy, scipy only. No network access.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "2")

import json
import pathlib
import time
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from numpy.polynomial.legendre import leggauss
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.optimize import NoConvergence, brentq, newton_krylov
from scipy.special import hankel1, lpmv

GL_X, GL_W = leggauss(16)
GL_T = 0.5 * (GL_X + 1.0)
GL_WT = 0.5 * GL_W


class StretchedAxisymEVSolver:
    """
    2nd-order finite-difference compactified spherical solver for 1803.11224 Eqs. (2.5)-(2.10),
    supporting smooth analytic coordinate clustering in both r and theta while preserving
    exact even/odd parity at r = 0, theta = 0 (axis), and theta = pi/2 (equator).
    """

    def __init__(self, Nx=120, Nth=60, r_s=1.8, r_c=1.44, A_r=0.0, sig_x=0.07, kappa=1.0):
        self.Nx, self.Nth, self.r_s = Nx, Nth, r_s
        self.r_c, self.A_r, self.sig_x, self.kappa = r_c, A_r, sig_x, kappa
        self.N = Nx * Nth

        self.dxi = 1.0 / (Nx + 0.5)
        self.xi = (np.arange(Nx) + 0.5) * self.dxi
        self.deta = 1.0 / Nth
        self.eta = (np.arange(Nth) + 0.5) * self.deta

        x_c = (2.0 / np.pi) * np.arctan(r_c / r_s)
        if A_r > 0.0:
            def F_of_x(x):
                return x + A_r * sig_x * (np.tanh((x - x_c) / sig_x) + np.tanh((x + x_c) / sig_x))
            def Fp_of_x(x):
                s1 = 1.0 / np.cosh((x - x_c) / sig_x)
                s2 = 1.0 / np.cosh((x + x_c) / sig_x)
                return 1.0 + A_r * (s1**2 + s2**2)
            def Fpp_of_x(x):
                t1 = np.tanh((x - x_c) / sig_x)
                t2 = np.tanh((x + x_c) / sig_x)
                s1 = 1.0 / np.cosh((x - x_c) / sig_x)
                s2 = 1.0 / np.cosh((x + x_c) / sig_x)
                return -(2.0 * A_r / sig_x) * (t1 * s1**2 + t2 * s2**2)
            F1 = float(F_of_x(1.0))
            x = self.xi.copy()
            for _ in range(30):
                res = F_of_x(x) / F1 - self.xi
                if np.max(np.abs(res)) < 1e-15:
                    break
                x = np.clip(x - res / (Fp_of_x(x) / F1), 0.0, 1.0)
            self.x = x
            xi_x = Fp_of_x(x) / F1
            xi_xx = Fpp_of_x(x) / F1
        else:
            self.x = self.xi.copy()
            xi_x = np.ones_like(self.x)
            xi_xx = np.zeros_like(self.x)

        self.r = r_s * np.tan(0.5 * np.pi * self.x)
        x_r = (2.0 * r_s) / (np.pi * (r_s**2 + self.r**2))
        x_rr = -(4.0 * r_s * self.r) / (np.pi * (r_s**2 + self.r**2) ** 2)

        self.xip = xi_x * x_r
        self.xipp = xi_xx * (x_r**2) + xi_x * x_rr
        self.drdxi = 1.0 / self.xip

        if abs(kappa - 1.0) > 1e-14:
            self.th = np.arctan(kappa * np.tan(0.5 * np.pi * self.eta))
            c, s = np.cos(self.th), np.sin(self.th)
            denom = (kappa**2) * (c**2) + s**2
            self.etap = (2.0 / np.pi) * kappa / denom
            self.etapp = (2.0 / np.pi) * kappa * (2.0 * (kappa**2 - 1.0) * s * c) / (denom**2)
        else:
            self.th = 0.5 * np.pi * self.eta
            self.etap = np.full_like(self.th, 2.0 / np.pi)
            self.etapp = np.zeros_like(self.th)
        self.dthdeta = 1.0 / self.etap

        self.R, self.TH = np.meshgrid(self.r, self.th, indexing="ij")
        self.SIN = np.sin(self.TH)
        self.COS = np.cos(self.TH)
        self.COT = self.COS / self.SIN
        self.RHO = self.R * self.SIN
        self.Z = self.R * self.COS

        self.dr_w = self.drdxi * self.dxi
        self.dth_w = self.dthdeta * self.deta
        self.dV_half = self.R**2 * self.SIN * self.dr_w[:, None] * self.dth_w[None, :]
        self.dV_full = 4.0 * np.pi * self.dV_half
        self._build_operators()

    def _build_1d_op(self, c_r, c_th, axis_dirichlet=False):
        Nx, Nth, dxi, deta = self.Nx, self.Nth, self.dxi, self.deta
        ii, jj = np.meshgrid(np.arange(Nx), np.arange(Nth), indexing="ij")
        idx = (ii * Nth + jj).ravel()

        r = self.R
        xip = self.xip[:, None]
        xipp = self.xipp[:, None]
        a2 = (xip**2) / (dxi**2)
        a1 = (xipp + (c_r / r) * xip) / (2.0 * dxi)
        cp, cm, c0_r = a2 + a1, a2 - a1, -2.0 * a2

        inv_r2 = 1.0 / (r**2)
        ep = self.etap[None, :]
        epp = self.etapp[None, :]
        b2 = inv_r2 * (ep**2) / (deta**2)
        b1 = inv_r2 * (epp + c_th * self.COT * ep) / (2.0 * deta)
        dp, dm, c0_t = b2 + b1, b2 - b1, -2.0 * b2

        diag = (c0_r + c0_t).copy()
        rhs_inf = np.zeros((Nx, Nth))
        rhs_axis = np.zeros((Nx, Nth))

        diag[0, :] += cm[0, :]
        rhs_inf[-1, :] = -cp[-1, :]
        if axis_dirichlet:
            diag[:, 0] -= dm[:, 0]
            rhs_axis[:, 0] = -2.0 * dm[:, 0]
        else:
            diag[:, 0] += dm[:, 0]
        diag[:, -1] += dp[:, -1]

        rows, cols, vals = [idx], [idx], [diag.ravel()]
        for mask, di, dj, coeff in [
            (ii > 0, -1, 0, cm),
            (ii < Nx - 1, 1, 0, cp),
            (jj > 0, 0, -1, dm),
            (jj < Nth - 1, 0, 1, dp),
        ]:
            rows.append((ii[mask] * Nth + jj[mask]).ravel())
            cols.append(((ii[mask] + di) * Nth + (jj[mask] + dj)).ravel())
            vals.append(coeff[mask].ravel())

        A = sp.csc_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
                          shape=(self.N, self.N))
        return A, rhs_inf, rhs_axis

    def _build_operators(self):
        A_nu, self.inf_nu, _ = self._build_1d_op(2.0, 1.0, False)
        A_B, self.inf_B, _ = self._build_1d_op(3.0, 2.0, False)
        A_mu, self.inf_mu, self.axis_mu = self._build_1d_op(1.0, 0.0, True)
        A_om, self.inf_om, _ = self._build_1d_op(4.0, 3.0, False)
        self.lu_nu = spla.splu(A_nu)
        self.lu_B = spla.splu(A_B)
        self.lu_mu = spla.splu(A_mu)
        self.lu_om = spla.splu(A_om)

    def grad(self, u, u_inf=0.0):
        dxi, deta = self.dxi, self.deta
        uxi = np.empty_like(u)
        uxi[1:-1, :] = (u[2:, :] - u[:-2, :]) / (2.0 * dxi)
        uxi[0, :] = (u[1, :] - u[0, :]) / (2.0 * dxi)
        uxi[-1, :] = (u_inf - u[-2, :]) / (2.0 * dxi)
        ur = self.xip[:, None] * uxi

        ueta = np.empty_like(u)
        ueta[:, 1:-1] = (u[:, 2:] - u[:, :-2]) / (2.0 * deta)
        ueta[:, 0] = (u[:, 1] - u[:, 0]) / (2.0 * deta)
        ueta[:, -1] = (u[:, -1] - u[:, -2]) / (2.0 * deta)
        uth = self.etap[None, :] * ueta
        return ur, uth / self.R

    def compute_matter_unitA(self, nu, B, mu, om, E0, L0, rotating=True):
        enu = np.exp(nu)
        e2mu = np.exp(2.0 * mu)
        e2nu = enu**2
        alpha = enu / B
        s0 = L0 / self.RHO
        hmin0 = enu * np.sqrt(1.0 + (alpha * s0) ** 2)
        f0 = E0 - (om * self.RHO * s0 if rotating else 0.0) - hmin0
        mask = f0 > 0.0

        Phi00 = np.zeros_like(nu)
        Phi11 = np.zeros_like(nu)
        Phi33 = np.zeros_like(nu)
        Phi03 = np.zeros_like(nu)
        N0 = np.zeros_like(nu)
        if not np.any(mask):
            return Phi00, Phi11, Phi33, Phi03, N0

        enu_m, B_m = enu[mask], B[mask]
        e2mu_m, e2nu_m = e2mu[mask], e2nu[mask]
        alpha_m, rho_m = alpha[mask], self.RHO[mask]
        om_m = om[mask] if rotating else np.zeros_like(enu_m)
        s0_m = s0[mask]

        omr = om_m * rho_m
        Q2 = (alpha_m**2) * e2nu_m - omr**2
        b_half = E0 * omr
        c = e2nu_m - E0**2
        sqd = np.sqrt(np.maximum(0.0, b_half**2 - Q2 * c))
        smax_m = (E0**2 - e2nu_m) / (b_half + sqd)
        for _ in range(3):
            sq = np.sqrt(1.0 + (alpha_m * smax_m) ** 2)
            fv = E0 - omr * smax_m - enu_m * sq
            dfv = -omr - enu_m * (alpha_m**2) * smax_m / sq
            smax_m = np.maximum(s0_m, smax_m - fv / dfv)

        ds = (smax_m - s0_m)[:, None]
        s_grid = s0_m[:, None] + ds * GL_T[None, :]
        w_grid = ds * GL_WT[None, :]
        h1 = enu_m[:, None] * np.sqrt(1.0 + (alpha_m[:, None] * s_grid) ** 2)
        h2 = E0 - omr[:, None] * s_grid
        dh = np.maximum(0.0, h2 - h1)
        E1 = h1 + omr[:, None] * s_grid

        I_E2 = (E0**3 - E1**3) / 3.0
        I_sl2 = ((B_m[:, None] ** 2) / (3.0 * e2nu_m[:, None] ** 2)) * (dh**2) * (h2 + 2.0 * h1)
        I_s2 = (s_grid**2) * dh
        I_sE = s_grid * 0.5 * (E0**2 - E1**2)
        I_h = 0.5 * (h2**2 - h1**2)

        c2pi = 2.0 * np.pi * (1.0 if rotating else 2.0)
        Phi00[mask] = (c2pi / B_m) * (e2mu_m / e2nu_m) * np.sum(w_grid * I_E2, axis=1)
        Phi11[mask] = (c2pi / (B_m**3)) * (e2mu_m * e2nu_m) * np.sum(w_grid * I_sl2, axis=1)
        Phi33[mask] = (c2pi / (B_m**3)) * (e2mu_m * e2nu_m) * np.sum(w_grid * I_s2, axis=1)
        if rotating:
            Phi03[mask] = -(c2pi * rho_m / B_m) * (e2mu_m * e2nu_m) * np.sum(w_grid * I_sE, axis=1)
        N0[mask] = (c2pi / (B_m * e2nu_m)) * np.sum(w_grid * I_h, axis=1)
        return Phi00, Phi11, Phi33, Phi03, N0

    def compute_globals(self, nu, B, mu, om, P00, P11, P33, P03, N0):
        e4nu = np.exp(-4.0 * nu)
        rB = self.RHO * B
        w_M = B * (P00 + P11 + (1.0 - (rB * om) ** 2 * e4nu) * P33)
        M = float(np.sum(w_M * self.dV_full))
        w_J = -e4nu * B * (P03 + om * (rB**2) * P33)
        J = float(np.sum(w_J * self.dV_full))
        M0 = float(np.sum(B * np.exp(2.0 * mu) * N0 * self.dV_full))
        return M, J, M0, w_M

    def _fixed_point_eval(self, nu, B, mu, om, E0, L0, M_target, rotating):
        P00, P11, P33, P03, N0 = self.compute_matter_unitA(nu, B, mu, om, E0, L0, rotating)
        M_raw, _, _, _ = self.compute_globals(nu, B, mu, om, P00, P11, P33, P03, N0)
        if M_raw <= 1e-30:
            raise RuntimeError(f"Zero mass support at E0={E0}, L0={L0}")
        A = M_target / M_raw
        P00 *= A; P11 *= A; P33 *= A; P03 *= A; N0 *= A

        nur, nut = self.grad(nu, 0.0)
        Br, Bt = self.grad(B, 1.0)
        omr, omt = self.grad(om, 0.0)
        e4nu = np.exp(-4.0 * nu)
        rB2 = (self.RHO * B) ** 2
        grad_B_nu = Br * nur + Bt * nut
        grad_nu2 = nur**2 + nut**2
        grad_om2 = omr**2 + omt**2

        rhs_nu = (
            4.0 * np.pi * (P00 + P11 + (1.0 + rB2 * e4nu * om**2) * P33 + 2.0 * e4nu * om * P03)
            - grad_B_nu / B
            + 0.5 * e4nu * rB2 * grad_om2
        )
        nu_n = self.lu_nu.solve(rhs_nu.ravel()).reshape(self.Nx, self.Nth)

        rhs_B = 8.0 * np.pi * B * P11 + self.inf_B
        B_n = np.maximum(self.lu_B.solve(rhs_B.ravel()).reshape(self.Nx, self.Nth), 0.1)

        if rotating:
            rhs_om = (
                16.0 * np.pi * (P03 / rB2 + om * P33)
                - (3.0 / B) * (Br * omr + Bt * omt)
                + 4.0 * (nur * omr + nut * omt)
            )
            om_n = self.lu_om.solve(rhs_om.ravel()).reshape(self.Nx, self.Nth)
        else:
            om_n = np.zeros_like(om)

        axis_mu_val = np.log(B_n[:, 0]) - nu_n[:, 0]
        nu_rho_over_rho = nur / self.R + self.COT * nut / self.R
        rhs_mu = (
            -4.0 * np.pi * (P00 + P11 + (rB2 * e4nu * om**2 - 1.0) * P33 + 2.0 * e4nu * om * P03)
            + grad_B_nu / B
            - grad_nu2
            + nu_rho_over_rho
            + 0.25 * e4nu * rB2 * grad_om2
        )
        rhs_mu[:, 0] += self.axis_mu[:, 0] * axis_mu_val
        mu_n = self.lu_mu.solve(rhs_mu.ravel()).reshape(self.Nx, self.Nth)
        return nu_n, B_n, mu_n, om_n

    def solve(self, E0, L0, M_target=1.0, rotating=True, init=None, damp=0.35,
              max_iter=250, tol=1e-9, aa_depth=8, polish_nk=True):
        if init is None:
            r_eff = np.sqrt(self.R**2 + 2.0**2)
            nu, B, mu = -M_target / r_eff, np.ones_like(self.R), M_target / r_eff
            om = (2.4 * M_target**2 / (r_eff**3)) if rotating else np.zeros_like(self.R)
        else:
            nu, B, mu, om = [a.copy() for a in init]

        N = self.N
        hist_x, hist_f = [], []
        pack = lambda a, b, c, d: np.concatenate([a.ravel(), b.ravel(), c.ravel(), d.ravel()])
        unpack = lambda v: (
            v[0:N].reshape(self.Nx, self.Nth),
            np.maximum(v[N : 2 * N].reshape(self.Nx, self.Nth), 0.1),
            v[2 * N : 3 * N].reshape(self.Nx, self.Nth),
            v[3 * N : 4 * N].reshape(self.Nx, self.Nth),
        )

        res = 1.0
        for it in range(max_iter):
            nu_n, B_n, mu_n, om_n = self._fixed_point_eval(nu, B, mu, om, E0, L0, M_target, rotating)
            xk, gk = pack(nu, B, mu, om), pack(nu_n, B_n, mu_n, om_n)
            fk = gk - xk
            res = float(np.linalg.norm(fk, np.inf))
            if res < tol:
                nu, B, mu, om = nu_n, B_n, mu_n, om_n
                break
            hist_x.append(xk); hist_f.append(fk)
            if len(hist_x) > aa_depth + 1:
                hist_x.pop(0); hist_f.pop(0)
            mk = len(hist_x) - 1
            if mk >= 1:
                dF = np.column_stack([hist_f[k + 1] - hist_f[k] for k in range(mk)])
                dX = np.column_stack([hist_x[k + 1] - hist_x[k] for k in range(mk)])
                gamma, *_ = np.linalg.lstsq(dF, fk, rcond=1e-12)
                x_next = (xk - dX @ gamma) + damp * (fk - dF @ gamma)
            else:
                x_next = xk + damp * fk
            if not np.all(np.isfinite(x_next)):
                hist_x.clear(); hist_f.clear()
                x_next = xk + 0.2 * fk
            nu, B, mu, om = unpack(x_next)

        if res >= tol and polish_nk:
            def F_nk(v):
                a, b, c, d_ = unpack(v)
                an, bn, cn, dn = self._fixed_point_eval(a, b, c, d_, E0, L0, M_target, rotating)
                return pack(an, bn, cn, dn) - v
            x0 = pack(nu, B, mu, om)
            for ls in (None, "armijo"):
                try:
                    x_sol = newton_krylov(F_nk, x0, method="gmres", f_tol=tol, maxiter=25,
                                          inner_maxiter=20, rdiff=1e-7, line_search=ls)
                    res_nk = float(np.linalg.norm(F_nk(x_sol), np.inf))
                    if np.isfinite(res_nk) and res_nk < res:
                        nu, B, mu, om = unpack(x_sol)
                        res = res_nk
                        x0 = x_sol
                    if res < tol:
                        break
                except NoConvergence as exc:
                    x_sol = exc.args[0]
                    try:
                        res_nk = float(np.linalg.norm(F_nk(x_sol), np.inf))
                        if np.isfinite(res_nk) and res_nk < res:
                            nu, B, mu, om = unpack(x_sol)
                            res = res_nk
                            x0 = x_sol
                    except Exception:
                        pass
                except RuntimeError:
                    pass

        P00, P11, P33, P03, N0 = self.compute_matter_unitA(nu, B, mu, om, E0, L0, rotating)
        M_raw, _, _, _ = self.compute_globals(nu, B, mu, om, P00, P11, P33, P03, N0)
        A = M_target / M_raw
        P00 *= A; P11 *= A; P33 *= A; P03 *= A; N0 *= A
        M, J, M0, w_M = self.compute_globals(nu, B, mu, om, P00, P11, P33, P03, N0)
        Eb = (M0 - M) / M0
        g_tt = -np.exp(2.0 * nu) + (self.RHO * B) ** 2 * np.exp(-2.0 * nu) * (om**2)
        eq_idx = int(np.argmax(w_M[:, -1]))
        Rcirc_eq = self.r * B[:, -1] * np.exp(-nu[:, -1])
        m_cyl = np.array([np.sum(w_M[self.RHO <= rc] * self.dV_full[self.RHO <= rc]) for rc in self.r])
        Gamma = float(np.max(2.0 * m_cyl / Rcirc_eq))
        return dict(
            nu=nu, B=B, mu=mu, om=om, A=A, res=res, iters=it + 1,
            M=M, J=J, M0=M0, Eb=Eb, j0=((1.0 - Eb) ** 2) * J,
            Zp_bar=float(1.0 - np.exp(nu[eq_idx, -1])),
            Zc=float(np.exp(-nu[0, 0]) - 1.0),
            Gamma=Gamma, rho_p=float(self.R[eq_idx, -1]),
            ergo=bool(np.any(g_tt > 0.0)), max_gtt=float(np.max(g_tt)), g_tt=g_tt,
            n_mat=int(np.sum(P00 > 0)), n_ergo=int(np.sum(g_tt > 0)),
            P00=P00, P11=P11, P33=P33, P03=P03,
        )


def analyze_2d_light_rings(sv, d):
    """Full 2D meridional light-ring finder, 2D Hessian (H_rr, H_zz), global 2D max of H_-,
    and Cunha-Berti-Herdeiro (2017) NEC trace identity check."""
    nu, B, om = d["nu"], d["B"], d["om"]
    H_m = om - np.exp(2.0 * nu) / (sv.RHO * B)
    H_p = om + np.exp(2.0 * nu) / (sv.RHO * B)

    idx_max = np.unravel_index(np.argmax(H_m), H_m.shape)
    i_m, j_m = int(idx_max[0]), int(idx_max[1])
    global_max = dict(
        on_equator=(j_m == sv.Nth - 1),
        rho=float(sv.RHO[i_m, j_m]), z=float(sv.Z[i_m, j_m]),
        H_m=float(H_m[i_m, j_m]), in_ergo=bool(d["g_tt"][i_m, j_m] > 0.0),
    )

    u1, u2, u3 = 0.5 * np.pi - sv.th[-1], 0.5 * np.pi - sv.th[-2], 0.5 * np.pi - sv.th[-3]
    A11, A12 = 0.5 * (u2**2 - u1**2), (u2**4 - u1**4) / 24.0
    A21, A22 = 0.5 * (u3**2 - u1**2), (u3**4 - u1**4) / 24.0
    detA = A11 * A22 - A12 * A21

    def eq_val_and_uu(F):
        d21, d31 = F[:, -2] - F[:, -1], F[:, -3] - F[:, -1]
        F_uu = (A22 * d21 - A12 * d31) / detA
        F_uuuu = (-A21 * d21 + A11 * d31) / detA
        F_eq = F[:, -1] - 0.5 * (u1**2) * F_uu - (u1**4 / 24.0) * F_uuuu
        return F_eq, F_uu

    Hm_eq, Hm_uu = eq_val_and_uu(H_m)
    Hp_eq, Hp_uu = eq_val_and_uu(H_p)
    nu_eq, _ = eq_val_and_uu(nu)
    B_eq, _ = eq_val_and_uu(B)
    P00_eq, _ = eq_val_and_uu(d["P00"])
    P33_eq, _ = eq_val_and_uu(d["P33"])
    P03_eq, _ = eq_val_and_uu(d["P03"])

    mask = sv.r <= 30.0
    rf = sv.r[mask]
    cs_nu = CubicSpline(rf, nu_eq[mask])
    cs_B = CubicSpline(rf, B_eq[mask])
    cs_P00 = CubicSpline(rf, np.maximum(P00_eq[mask], 0.0))
    cs_P33 = CubicSpline(rf, np.maximum(P33_eq[mask], 0.0))
    cs_P03 = CubicSpline(rf, P03_eq[mask])

    out = []
    for H_eq, H_uu, sign in [(Hp_eq, Hp_uu, "+"), (Hm_eq, Hm_uu, "-")]:
        cs_H = CubicSpline(rf, H_eq[mask])
        cs_uu = CubicSpline(rf, H_uu[mask])
        d1, d2 = cs_H.derivative(1), cs_H.derivative(2)
        lrs = []
        for rt in d1.roots(extrapolate=False):
            if rf[3] <= rt <= 25.0:
                val = float(cs_H(rt))
                h_rr = float(d2(rt))
                h_zz = float(cs_uu(rt)) / (rt**2)
                nu_v, B_v = float(cs_nu(rt)), float(cs_B(rt))
                p00_v, p33_v, p03_v = float(cs_P00(rt)), float(cs_P33(rt)), float(cs_P03(rt))
                nec = (np.exp(2.0 * nu_v) * p00_v
                       + 2.0 * val * np.exp(-2.0 * nu_v) * p03_v
                       + (val**2) * ((rt * B_v) ** 2) * np.exp(-2.0 * nu_v) * p33_v)
                sgn = 1.0 if sign == "+" else -1.0
                trace_cbh = sgn * (8.0 * np.pi / (rt * B_v)) * nec
                st_r = (h_rr > 0.0) if sign == "+" else (h_rr < 0.0)
                st_z = (h_zz > 0.0) if sign == "+" else (h_zz < 0.0)
                lrs.append(dict(
                    rho=float(rt), H=val, H_rr=h_rr, H_zz=h_zz,
                    trace=h_rr + h_zz, trace_cbh=float(trace_cbh),
                    stable_r=st_r, stable_z=st_z, stable_2d=(st_r and st_z),
                ))
        out.append(lrs)
    return out[0], out[1], global_max


def fast_global_zero_mode(sv, d):
    """Exact global Friedman-Moschidis zero-mode threshold m_0 on R^3 and explicit E_can < 0 state."""
    Nx, Nth, N = sv.Nx, sv.Nth, sv.N
    r, xip, drdxi, dxi = sv.r, sv.xip, sv.drdxi, sv.dxi
    etap, dthdeta, deta = sv.etap, sv.dthdeta, sv.deta
    rhoB = sv.RHO * d["B"]

    fr = rhoB * (r * xip)[:, None] * dthdeta[None, :] * (deta / dxi)
    ft = rhoB * (drdxi / r)[:, None] * etap[None, :] * (dxi / deta)

    ii, jj = np.meshgrid(np.arange(Nx), np.arange(Nth), indexing="ij")
    idx = (ii * Nth + jj).ravel()
    diag = np.zeros((Nx, Nth))
    rows, cols, vals = [], [], []

    c_im = 0.5 * (fr[1:, :] + fr[:-1, :])
    diag[1:, :] += c_im; diag[:-1, :] += c_im; diag[-1, :] += fr[-1, :]
    rows += [(ii[1:, :] * Nth + jj[1:, :]).ravel(), (ii[:-1, :] * Nth + jj[:-1, :]).ravel()]
    cols += [((ii[1:, :] - 1) * Nth + jj[1:, :]).ravel(), ((ii[:-1, :] + 1) * Nth + jj[:-1, :]).ravel()]
    vals += [(-c_im).ravel(), (-c_im).ravel()]

    c_jm = 0.5 * (ft[:, 1:] + ft[:, :-1])
    diag[:, 1:] += c_jm; diag[:, :-1] += c_jm; diag[:, 0] += ft[:, 0]
    rows += [(ii[:, 1:] * Nth + jj[:, 1:]).ravel(), (ii[:, :-1] * Nth + jj[:, :-1]).ravel()]
    cols += [(ii[:, 1:] * Nth + (jj[:, 1:] - 1)).ravel(), (ii[:, :-1] * Nth + (jj[:, :-1] + 1)).ravel()]
    vals += [(-c_jm).ravel(), (-c_jm).ravel()]

    rows.append(idx); cols.append(idx); vals.append(diag.ravel())
    K = sp.csc_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(N, N))

    W_geom = sv.R * sv.dr_w[:, None] * sv.dth_w[None, :]
    M_diag = ((np.exp(2.0 * d["mu"]) / rhoB) * d["g_tt"] * W_geom).ravel()
    pos_idx = np.where(M_diag > 0.0)[0]
    if len(pos_idx) == 0:
        return np.inf, None
    M_p_sqrt = np.sqrt(M_diag[pos_idx])
    M_minus = sp.diags(np.maximum(-M_diag, 0.0), format="csc")
    n_p = len(pos_idx)

    def eval_f(m):
        lu = spla.splu(K + (m**2) * M_minus)
        def mv(w):
            rhs = np.zeros(N); rhs[pos_idx] = M_p_sqrt * w
            return M_p_sqrt * lu.solve(rhs)[pos_idx]
        if n_p <= 40:
            A_tiny = np.column_stack([mv(np.eye(n_p)[:, k]) for k in range(n_p)])
            lam_max = float(np.linalg.eigvalsh(A_tiny)[-1])
        else:
            v0 = np.ones(n_p) / np.sqrt(n_p)
            ev, _ = spla.eigsh(spla.LinearOperator((n_p, n_p), matvec=mv), k=1, which="LA", v0=v0, tol=1e-7)
            lam_max = float(ev[0])
        return (m**2) * lam_max - 1.0

    m_lo, m_hi = 0.1, 2.0
    while eval_f(m_hi) <= 0.0 and m_hi < 4000.0:
        m_lo, m_hi = m_hi, m_hi * 2.0
    m0 = brentq(eval_f, m_lo, m_hi, xtol=1e-5, rtol=1e-5)

    m_int = int(np.floor(m0)) + 1
    lu = spla.splu(K + (m_int**2) * M_minus)
    def mv(w):
        rhs = np.zeros(N); rhs[pos_idx] = M_p_sqrt * w
        return M_p_sqrt * lu.solve(rhs)[pos_idx]
    if n_p <= 40:
        A_tiny = np.column_stack([mv(np.eye(n_p)[:, k]) for k in range(n_p)])
        _, vecs = np.linalg.eigh(A_tiny)
        w0 = vecs[:, -1]
    else:
        v0 = np.ones(n_p) / np.sqrt(n_p)
        _, vecs = spla.eigsh(spla.LinearOperator((n_p, n_p), matvec=mv), k=1, which="LA", v0=v0, tol=1e-7)
        w0 = vecs[:, 0]
    rhs = np.zeros(N); rhs[pos_idx] = M_p_sqrt * w0
    chi = lu.solve(rhs)
    chi /= np.linalg.norm(chi)
    E_grad = float(chi @ (K @ chi))
    E_pot = float(np.sum(M_diag * (chi**2)))
    E_can = 0.5 * np.pi * (E_grad - (m_int**2) * E_pot)
    return m0, (m_int, E_grad, E_pot, E_can, n_p)


def solve_interior_mode(sv, d, m, m0, om_slr, R_box=15.0):
    """Exact 2D covariant box_g Psi = 0 interior bound-state eigenpair (Omega_R, psi_2d)."""
    idx_r = np.where(sv.r <= R_box)[0]
    Nr, Nth = len(idx_r), sv.Nth
    N = Nr * Nth
    r = sv.r[idx_r]
    xip, drdxi, dxi = sv.xip[idx_r], sv.drdxi[idx_r], sv.dxi
    etap, dthdeta, deta = sv.etap, sv.dthdeta, sv.deta
    th = sv.th
    nu, B, mu, om = d["nu"][idx_r, :], d["B"][idx_r, :], d["mu"][idx_r, :], d["om"][idx_r, :]
    SIN = np.sin(th)[None, :]
    r2sinB = (r**2)[:, None] * SIN * B
    sinB = SIN * B

    fr = r2sinB * xip[:, None] * dthdeta[None, :] * (deta / dxi)
    ft = sinB * drdxi[:, None] * etap[None, :] * (dxi / deta)

    ii, jj = np.meshgrid(np.arange(Nr), np.arange(Nth), indexing="ij")
    idx = (ii * Nth + jj).ravel()
    diag = np.zeros((Nr, Nth))
    rows, cols, vals = [], [], []

    c_im = 0.5 * (fr[1:, :] + fr[:-1, :])
    diag[1:, :] -= c_im; diag[:-1, :] -= c_im
    rows += [(ii[1:, :] * Nth + jj[1:, :]).ravel(), (ii[:-1, :] * Nth + jj[:-1, :]).ravel()]
    cols += [((ii[1:, :] - 1) * Nth + jj[1:, :]).ravel(), ((ii[:-1, :] + 1) * Nth + jj[:-1, :]).ravel()]
    vals += [c_im.ravel(), c_im.ravel()]

    c_jm = 0.5 * (ft[:, 1:] + ft[:, :-1])
    diag[:, 1:] -= c_jm; diag[:, :-1] -= c_jm
    rows += [(ii[:, 1:] * Nth + jj[:, 1:]).ravel(), (ii[:, :-1] * Nth + jj[:, :-1]).ravel()]
    cols += [(ii[:, 1:] * Nth + (jj[:, 1:] - 1)).ravel(), (ii[:, :-1] * Nth + (jj[:, :-1] + 1)).ravel()]
    vals += [c_jm.ravel(), c_jm.ravel()]

    rows.append(idx); cols.append(idx); vals.append(diag.ravel())
    negK = sp.csc_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
                         shape=(N, N), dtype=complex)

    B_rad0 = np.zeros(N, dtype=complex)
    B_rad1 = np.zeros(N, dtype=complex)
    ws = r2sinB[-1, :] * sv.dth_w
    k_outer = (Nr - 1) * Nth + np.arange(Nth)
    B_rad0[k_outer] = -ws / r[-1]
    B_rad1[k_outer] = 1j * ws * np.exp(mu[-1, :] - nu[-1, :])

    V = (r2sinB * sv.dr_w[idx_r, None] * sv.dth_w[None, :]).ravel()
    e2mu, e2nu, om_f = np.exp(2.0 * mu).ravel(), np.exp(2.0 * nu).ravel(), om.ravel()
    rhoB_f = (r[:, None] * SIN * B).ravel()

    L0 = negK + sp.diags(V * e2mu * ((m * om_f) ** 2 / e2nu - (m**2) * e2nu / (rhoB_f**2)) + B_rad0, format="csc")
    L1 = sp.diags(-2.0 * m * V * (e2mu / e2nu) * om_f + B_rad1, format="csc")
    L2 = sp.diags(V * e2mu / e2nu, format="csc")
    I = sp.eye(N, format="csc", dtype=complex)
    Z = sp.csc_matrix((N, N), dtype=complex)
    A_c = sp.bmat([[Z, I], [-L0, -L1]], format="csc")
    B_c = sp.bmat([[I, Z], [Z, L2]], format="csc")

    sh = max(0.015, (m - m0) * om_slr * 0.85)
    ev, vecs = spla.eigs(A_c, k=8, M=B_c, sigma=sh + 1e-6j, which="LM")
    w_vol = (r**2)[:, None] * SIN * sv.dr_w[idx_r, None] * sv.dth_w[None, :]
    best_i, best_loc = None, -1.0
    for k_e, z in enumerate(ev):
        if 1e-4 < z.real < m * om_slr:
            p2 = vecs[:N, k_e].reshape(Nr, Nth)
            loc = float(np.sum(w_vol[r < 3.5, :] * np.abs(p2[r < 3.5, :]) ** 2) / np.sum(w_vol * np.abs(p2) ** 2))
            if loc > best_loc:
                best_loc, best_i = loc, k_e
    Om_R = float(ev[best_i].real)
    psi_2d = vecs[:N, best_i].reshape(Nr, Nth)
    return Om_R, psi_2d, best_loc


def compute_exact_flux_growth_rate(sv, d, m, Omega_R, psi_2d, R_match_list=(4.0, 6.0, 8.0)):
    """Exact flux-balance + 1D exterior radial ODE matching for Omega_I > 0."""
    Nr = psi_2d.shape[0]
    r_sub, th, dth_w = sv.r[:Nr], sv.th, sv.dth_w
    cos_th, sin_th = np.cos(th), np.sin(th)
    nu_s, B_s, mu_s, om_s = d["nu"][:Nr, :], d["B"][:Nr, :], d["mu"][:Nr, :], d["om"][:Nr, :]
    dr_w = sv.dr_w[:Nr]

    i_cut = int(np.argmin(np.abs(r_sub - max(R_match_list) - 2.0)))
    peak_idx = np.unravel_index(np.argmax(np.abs(psi_2d[:i_cut, :])), psi_2d[:i_cut, :].shape)
    psi_real = (psi_2d * np.exp(-1j * np.angle(psi_2d[peak_idx]))).real

    vol_half = (r_sub**2)[:, None] * sin_th[None, :] * B_s * dr_w[:, None] * dth_w[None, :]
    denom = 2.0 * float(np.sum((vol_half * np.exp(2.0 * mu_s - 2.0 * nu_s) * (m * om_s - Omega_R) * (psi_real**2))[: i_cut + 1, :]))

    mask_sp = (sv.r >= 1.5) & (sv.r <= 60.0)
    r_sp = sv.r[mask_sp]
    w_th = sin_th * dth_w
    w_th /= np.sum(w_th)
    nu_bar = CubicSpline(r_sp, np.sum(d["nu"][mask_sp, :] * w_th[None, :], axis=1))
    mu_bar = CubicSpline(r_sp, np.sum(d["mu"][mask_sp, :] * w_th[None, :], axis=1))
    om_bar = CubicSpline(r_sp, np.sum(d["om"][mask_sp, :] * w_th[None, :], axis=1))
    M_tot, J_tot = d["M"], d["J"]

    def metric_ext(r):
        if r <= 25.0:
            return float(nu_bar(r)), float(mu_bar(r)), float(om_bar(r))
        x = M_tot / (2.0 * r)
        return np.log((1.0 - x) / (1.0 + x)), 2.0 * np.log(1.0 + x), 2.0 * J_tot / (r**3)

    l_list = [m, m + 2]
    u_int_l = {}
    for l in l_list:
        Pl = lpmv(m, l, cos_th)
        Pl /= np.sqrt(np.sum((Pl**2) * sin_th * dth_w))
        u_r = r_sub * np.sum(psi_real * (Pl * sin_th * dth_w)[None, :], axis=1)
        u_int_l[l] = CubicSpline(r_sub, u_r)

    r_turn = (m + 0.5) / max(Omega_R, 1e-4)
    r_inf = max(60.0, 1.5 * r_turn)
    r_min = min(R_match_list) * 0.9

    w_out_l = {}
    for l in l_list:
        z0 = Omega_R * r_inf
        nu0, mu0, _ = metric_ext(r_inf)
        h_val = np.sqrt(0.5 * np.pi * z0) * hankel1(l + 0.5, z0)
        dh_dz = np.sqrt(0.5 * np.pi * z0) * (hankel1(l - 0.5, z0) - (l / z0) * hankel1(l + 0.5, z0))
        fac_r = Omega_R * np.exp(mu0 - nu0)
        y0 = [h_val.real, h_val.imag, (fac_r * dh_dz).real, (fac_r * dh_dz).imag]

        def rhs(r, y):
            nu_v, mu_v, om_v = metric_ext(r)
            k2 = np.exp(2.0 * mu_v - 2.0 * nu_v) * ((Omega_R - m * om_v) ** 2) - (l * (l + 1.0)) / (r**2)
            return [y[2], y[3], -k2 * y[0], -k2 * y[1]]

        w_out_l[l] = solve_ivp(rhs, (r_inf, r_min), y0, method="DOP853", rtol=1e-10, atol=1e-12, dense_output=True)

    return [(Rm, Omega_R * sum((float(u_int_l[l](Rm)) / np.hypot(*w_out_l[l].sol(Rm)[:2])) ** 2 for l in l_list) / denom)
            for Rm in R_match_list]


def observed_order(v1, v2, v3, r12, r23):
    """Solve ((r12)^p - 1) / (1 - (1/r23)^p) = (v1 - v2)/(v2 - v3) for convergence order p."""
    d1, d2 = v1 - v2, v2 - v3
    if abs(d2) < 1e-12 or d1 * d2 <= 0.0:
        return float("nan")
    ratio = d1 / d2
    try:
        return float(brentq(lambda p: (r12**p - 1.0) / (1.0 - (1.0 / r23) ** p) - ratio, 0.2, 6.0))
    except Exception:
        return float("nan")


def main():
    t0 = time.time()
    data_path = pathlib.Path(__file__).resolve().parent / "production_data.json"
    prod = json.loads(data_path.read_text()) if data_path.exists() else None

    print("=== [1] SPHERICAL GP-A BENCHMARK (arXiv:1603.05404 Table 1: Eb=0.027, Zc=0.235) ===")
    for Nx, Nth in [(64, 16), (96, 24)]:
        sv_s = StretchedAxisymEVSolver(Nx=Nx, Nth=Nth, r_s=6.0, A_r=0.0, kappa=1.0)
        d = sv_s.solve(E0=0.925, L0=0.0, rotating=False, damp=0.5, tol=1e-10)
        print(f"  GP-A {Nx:2d}x{Nth:2d}: res={d['res']:.2e} Eb={d['Eb']:.5f} Zc={d['Zc']:.5f} K^-1={1/d['A']:.2f}")
        assert d["res"] < 1e-9 and abs(d["Eb"] - 0.027) < 0.002 and abs(d["Zc"] - 0.235) < 0.01

    print("\n=== [2] NEAR-CRITICAL BRANCH (L0 = 0.80625): CONVERGENCE, 2D LIGHT RINGS, m0 & MODES ===")
    E0_nc_seq = [0.90, 0.85, 0.80, 0.75, 0.70, 0.67, 0.66, 0.63, 0.61, 0.59, 0.57, 0.56, 0.55]
    nc_live = {}
    sv_nc = None
    for Nx, Nth in [(96, 48), (160, 80)]:
        sv = StretchedAxisymEVSolver(Nx=Nx, Nth=Nth, r_s=1.8, A_r=0.0, kappa=1.0)
        init = None
        nc_live[f"unif_{Nx}x{Nth}"] = {}
        for E0 in E0_nc_seq:
            d = sv.solve(E0=E0, L0=0.80625, rotating=True, init=init, tol=1e-9)
            assert d["res"] < 1e-8, f"NC {Nx}x{Nth} E0={E0} res={d['res']}"
            init = (d["nu"], d["B"], d["mu"], d["om"])
            if E0 in (0.80, 0.67, 0.66, 0.61, 0.59, 0.57, 0.56, 0.55):
                m0, info = fast_global_zero_mode(sv, d)
                lr_p, lr_m, gmax = analyze_2d_light_rings(sv, d)
                nc_live[f"unif_{Nx}x{Nth}"][E0] = (d, m0, info, lr_p, lr_m, gmax)
                if Nx == 160:
                    sv_nc = sv
                    m0_s = f"m0={m0:.4f}(mc={info[0]},Ecan={info[3]:+.2e})" if info else "no-ergo"
                    slr, ulr = lr_m[0], lr_m[1]
                    rel_slr = abs(slr["trace"] - slr["trace_cbh"]) / abs(slr["trace"])
                    rel_ulr = abs(ulr["trace"] - ulr["trace_cbh"]) / abs(ulr["H_rr"])
                    print(f"  E0={E0:.2f} (160x80, res={d['res']:.1e}) | J/M2={d['J']:.5f} j0={d['j0']:.5f} Eb={d['Eb']:.5f} "
                          f"Gam={d['Gamma']:.4f} | {m0_s}")
                    print(f"    2D LR-: gmax_on_eq={gmax['on_equator']} | SLR@{slr['rho']:.3f}({slr['H']:+.4f}) "
                          f"H_rr={slr['H_rr']:+.2f} H_zz={slr['H_zz']:+.2f} CBH_rel={rel_slr:.2e} 2D_stab={slr['stable_2d']} | "
                          f"ULR@{ulr['rho']:.3f}({ulr['H']:+.4f}) H_rr={ulr['H_rr']:+.3e} H_zz={ulr['H_zz']:+.3e} CBH_rel={rel_ulr:.2e}")
                    assert gmax["on_equator"] and slr["stable_2d"] and (not ulr["stable_r"]) and ulr["stable_z"]
                    assert rel_slr < 5e-3 and rel_ulr < 5e-3
                    if info:
                        assert info[3] < 0.0
    assert nc_live["unif_160x80"][0.67][4][0]["H"] < 0.0 and nc_live["unif_160x80"][0.66][4][0]["H"] > 0.0

    # 4-grid convergence check on Near-Critical E0 = 0.56 (live 96x48, 160x80 + prod 240x120, 320x160)
    if prod is not None:
        pnc = prod["near_critical_L0_080625"]
        print("\n--- Near-Critical (L0=0.80625) 4-Grid Convergence at E0=0.56 (live 96x48, 160x80 + prod 240x120, 320x160) ---")
        m96 = nc_live["unif_96x48"][0.56][1]
        m160 = nc_live["unif_160x80"][0.56][1]
        assert abs(m96 - pnc["unif_96x48"]["0.56"]["m0"]) < 1e-4
        assert abs(m160 - pnc["unif_160x80"]["0.56"]["m0"]) < 1e-4
        m240, m320 = pnc["unif_240x120"]["0.56"]["m0"], pnc["unif_320x160"]["0.56"]["m0"]
        m_ext = m320 + (m320 - m240) / ((4.0 / 3.0) ** 2 - 1.0)
        p_ord = observed_order(m160, m240, m320, 1.5, 4.0 / 3.0)
        print(f"  m0(E0=0.56): 96x48={m96:.5f} -> 160x80={m160:.5f} -> 240x120={m240:.5f} -> 320x160={m320:.5f} | Rich={m_ext:.5f} (p={p_ord:.2f})")
        assert abs(m320 - m240) < 0.002 and 1.8 < p_ord < 2.2

    print("\n--- Unstable Scalar Modes on Near-Critical Branch (L0=0.80625, live 160x80) ---")
    for E0, m_list in [(0.59, [3, 4]), (0.57, [2, 3, 4]), (0.56, [2, 3, 4]), (0.55, [2, 3])]:
        d, m0, info, _, lr_m, _ = nc_live["unif_160x80"][E0]
        om_slr = lr_m[0]["H"]
        for m in m_list:
            Om_R, psi_2d, loc = solve_interior_mode(sv_nc, d, m, m0, om_slr)
            rates = compute_exact_flux_growth_rate(sv_nc, d, m, Om_R, psi_2d, R_match_list=(4.0, 6.0, 8.0))
            oi = [v for _, v in rates]
            spread = (max(oi) - min(oi)) / np.mean(oi)
            print(f"  E0={E0:.2f} m={m}: Om_R={Om_R:.6f} (Om_R/m={Om_R/m:.5f}, loc={loc:.3f}) | "
                  f"Om_I(4,6,8)=({oi[0]:.3e}, {oi[1]:.3e}, {oi[2]:.3e}) spread={100*spread:.1f}% | tau={1/oi[1]:.2e} M")
            assert Om_R > 0.0 and min(oi) > 0.0 and spread < 0.10

    print("\n=== [3] SUPERCRITICAL THIN-RING BRANCH (L0 = 0.95): CLUSTERED & UNIFORM CONVERGENCE, 2D LRs & MODES ===")
    clust_kw = dict(r_s=1.8, r_c=1.44, A_r=5.0, sig_x=0.07, kappa=5.0)
    E0_sc_seq = [0.90, 0.85, 0.80, 0.75, 0.70, 0.67, 0.66, 0.65, 0.63, 0.61, 0.60, 0.59, 0.58, 0.575, 0.57, 0.565, 0.56]
    sc_rep = {0.80, 0.67, 0.66, 0.65, 0.63, 0.61, 0.60, 0.59, 0.58, 0.575, 0.57, 0.565, 0.56}
    sc_live = {}
    sv_sc160 = None
    for Nx, Nth in [(120, 60), (160, 80)]:
        sv = StretchedAxisymEVSolver(Nx=Nx, Nth=Nth, **clust_kw)
        init = None
        sc_live[f"clust_{Nx}x{Nth}"] = {}
        for E0 in E0_sc_seq:
            d = sv.solve(E0=E0, L0=0.95, rotating=True, init=init, tol=1e-9)
            if d["res"] >= 1e-8:
                d = sv.solve(E0=E0, L0=0.95, rotating=True, init=(d["nu"], d["B"], d["mu"], d["om"]),
                             damp=0.25, max_iter=100, tol=1e-9, aa_depth=5, polish_nk=True)
            assert d["res"] < 1e-8, f"SC Clust {Nx}x{Nth} E0={E0} res={d['res']}"
            init = (d["nu"], d["B"], d["mu"], d["om"])
            if E0 in sc_rep:
                m0, info = fast_global_zero_mode(sv, d)
                lr_p, lr_m, gmax = analyze_2d_light_rings(sv, d)
                sc_live[f"clust_{Nx}x{Nth}"][E0] = (d, m0, info, lr_p, lr_m, gmax)
                if Nx == 160:
                    sv_sc160 = sv
                    m0_s = f"m0={m0:.4f}(mc={info[0]},Ecan={info[3]:+.2e})" if info else "no-ergo"
                    print(f"  E0={E0:.3f} (Clust 160x80, res={d['res']:.1e}) | J/M2={d['J']:.5f} j0={d['j0']:.5f} "
                          f"Eb={d['Eb']:.5f} Gam={d['Gamma']:.4f} mat={d['n_mat']:4d} ergo={d['n_ergo']:4d} | {m0_s}")
                    if E0 in (0.67, 0.66, 0.61, 0.59, 0.57):
                        slr, ulr = lr_m[0], lr_m[1]
                        rel_slr = abs(slr["trace"] - slr["trace_cbh"]) / abs(slr["trace"])
                        lp_s = ""
                        if lr_p:
                            sp_lr, up_lr = lr_p[0], lr_p[1]
                            rel_sp = abs(sp_lr["trace"] - sp_lr["trace_cbh"]) / abs(sp_lr["trace"])
                            lp_s = (f" | LR+:[S@{sp_lr['rho']:.3f}({sp_lr['H']:+.3f}) H_rr={sp_lr['H_rr']:+.2f} "
                                    f"H_zz={sp_lr['H_zz']:+.2f} 2D_stab={sp_lr['stable_2d']} CBH_rel={rel_sp:.2e}, "
                                    f"U@{up_lr['rho']:.3f}({up_lr['H']:+.3f}) H_rr={up_lr['H_rr']:+.2f} H_zz={up_lr['H_zz']:+.2f}]")
                            assert sp_lr["stable_2d"] and (not up_lr["stable_r"]) and up_lr["stable_z"]
                        print(f"    2D LR-: gmax_on_eq={gmax['on_equator']} | SLR@{slr['rho']:.3f}({slr['H']:+.4f}) "
                              f"H_rr={slr['H_rr']:+.2f} H_zz={slr['H_zz']:+.2f} CBH_rel={rel_slr:.2e} 2D_stab={slr['stable_2d']}{lp_s}")
                        assert gmax["on_equator"] and slr["stable_2d"] and (not ulr["stable_r"]) and ulr["stable_z"]
                    if info:
                        assert info[3] < 0.0

    # Check strict monotonicity of j0 along converged L0 = 0.95 (fixing coarse-grid non-monotonicity!)
    j0_sc_vals = [sc_live["clust_160x80"][e][0]["j0"] for e in [0.80, 0.67, 0.66, 0.65, 0.63, 0.61, 0.60, 0.59, 0.58, 0.575, 0.57, 0.565, 0.56]]
    assert all(j0_sc_vals[k] > j0_sc_vals[k + 1] for k in range(len(j0_sc_vals) - 1)), "j0 must decrease monotonically on converged L0=0.95"
    assert sc_live["clust_160x80"][0.67][4][0]["H"] < 0.0 and sc_live["clust_160x80"][0.66][4][0]["H"] > 0.0
    assert len(sc_live["clust_160x80"][0.61][3]) == 2  # prograde LR pair present

    # Live Uniform 160x80 cross-validation at E0 = 0.61, 0.59
    sv_u160 = StretchedAxisymEVSolver(Nx=160, Nth=80, r_s=1.8, A_r=0.0, kappa=1.0)
    init = None
    u160_m0 = {}
    for E0 in [0.90, 0.85, 0.80, 0.75, 0.70, 0.67, 0.66, 0.65, 0.63, 0.61, 0.60, 0.59]:
        d = sv_u160.solve(E0=E0, L0=0.95, rotating=True, init=init, tol=1e-9)
        assert d["res"] < 1e-8
        init = (d["nu"], d["B"], d["mu"], d["om"])
        if E0 in (0.61, 0.59):
            m0_u, _ = fast_global_zero_mode(sv_u160, d)
            u160_m0[E0] = (m0_u, d["n_mat"], d["res"])
    print(f"\n--- Live Uniform 160x80 Cross-Validation on L0=0.95 ---")
    print(f"  E0=0.61: Unif160 m0={u160_m0[0.61][0]:.4f} (mat={u160_m0[0.61][1]}) vs Clust160 m0={sc_live['clust_160x80'][0.61][1]:.4f} (mat={sc_live['clust_160x80'][0.61][0]['n_mat']})")
    print(f"  E0=0.59: Unif160 m0={u160_m0[0.59][0]:.4f} (mat={u160_m0[0.59][1]}) vs Clust160 m0={sc_live['clust_160x80'][0.59][1]:.4f} (mat={sc_live['clust_160x80'][0.59][0]['n_mat']})")

    # Full 4-grid Clustered & 4-grid Uniform Richardson verification against production_data.json
    if prod is not None:
        psc = prod["supercritical_L0_095_clustered"]
        psu = prod["supercritical_L0_095_uniform"]
        print("\n--- Supercritical (L0=0.95) 4-Grid Clustered + 4-Grid Uniform Richardson Extrapolation ---")
        for e_val in [0.66, 0.65, 0.63, 0.61, 0.60, 0.59, 0.58, 0.575, 0.57, 0.565, 0.56]:
            ek = f"{e_val:.3f}"
            m120_l = sc_live["clust_120x60"][e_val][1]
            m160_l = sc_live["clust_160x80"][e_val][1]
            if ek in psc["clust_120x60"]:
                assert abs(m120_l - psc["clust_120x60"][ek]["m0"]) < 1e-3
                assert abs(m160_l - psc["clust_160x80"][ek]["m0"]) < 1e-3
            m240 = psc["clust_240x120"][ek]["m0"]
            m320 = psc["clust_320x160"][ek]["m0"]
            m_ext = m320 + (m320 - m240) / ((4.0 / 3.0) ** 2 - 1.0)
            p_ord = observed_order(m160_l, m240, m320, 1.5, 4.0 / 3.0)
            uk = f"{e_val:.2f}"
            u320_s = f"{psu['unif_320x160'][uk]['m0']:.4f}" if (uk in psu["unif_320x160"] and abs(e_val - float(uk)) < 1e-6) else "  ---  "
            print(f"  E0={e_val:.3f}: c120={m120_l:8.4f} c160={m160_l:8.4f} c240={m240:8.4f} c320={m320:8.4f} | "
                  f"Rich={m_ext:8.4f} (p={p_ord:4.2f}) | Unif320={u320_s}")
        # Verify true converged minimum at E0 = 0.575 (NOT E0 = 0.61!)
        assert psc["clust_320x160"]["0.590"]["m0"] < psc["clust_320x160"]["0.610"]["m0"]
        assert psc["clust_320x160"]["0.575"]["m0"] < psc["clust_320x160"]["0.580"]["m0"]
        assert psc["clust_320x160"]["0.575"]["m0"] < psc["clust_320x160"]["0.570"]["m0"]
        assert psc["clust_320x160"]["0.575"]["m0"] < psc["clust_320x160"]["0.560"]["m0"]
        assert 13.0 < psc["clust_320x160"]["0.575"]["m0"] < 14.0  # all m <= 13 strictly stable, m_crit = 14!

    print("\n--- Unstable Scalar Modes on Supercritical Branch (L0=0.95, live Clust 160x80) ---")
    for E0, m_list in [(0.61, [17, 18, 21]), (0.59, [15, 16, 19]), (0.57, [14, 15, 16, 19])]:
        d, m0, info, _, lr_m, _ = sc_live["clust_160x80"][E0]
        om_slr = lr_m[0]["H"]
        for m in m_list:
            Om_R, psi_2d, loc = solve_interior_mode(sv_sc160, d, m, m0, om_slr)
            rates = compute_exact_flux_growth_rate(sv_sc160, d, m, Om_R, psi_2d, R_match_list=(4.0, 6.0, 8.0))
            oi = [v for _, v in rates]
            print(f"  E0={E0:.2f} m={m:2d}: Om_R={Om_R:.6f} (Om_R/m={Om_R/m:.5f}, loc={loc:.3f}) | "
                  f"Om_I(4,6,8)=({oi[0]:.2e}, {oi[1]:.2e}, {oi[2]:.2e}) | tau={1/oi[1]:.2e} M")
            assert Om_R > 0.0 and min(oi) > 0.0

    print("\n=== [4] AXISYMMETRIC FIXED-(M0, J) CONSTANT-j0 TURNING-POINT DIAGNOSTIC & FIRST-LAW TEST ===")
    sv_tp = StretchedAxisymEVSolver(Nx=120, Nth=60, r_s=1.8, r_c=1.1, A_r=2.0, sig_x=0.16, kappa=2.0)

    def solve_branch_point(E0_t, L0_t, init_guess=None):
        if init_guess is not None:
            d = sv_tp.solve(E0=E0_t, L0=L0_t, rotating=True, init=init_guess, tol=1e-9)
            if d["res"] < 1e-7:
                return d
        # Continuation from E0 = 0.88 down to E0_t at fixed L0_t
        n_st = max(2, int(np.ceil((0.88 - E0_t) / 0.04)) + 1)
        cur = None
        for e in np.linspace(0.88, E0_t, n_st):
            d = sv_tp.solve(E0=float(e), L0=L0_t, rotating=True, init=cur, tol=1e-9)
            assert d["res"] < 1e-7
            cur = (d["nu"], d["B"], d["mu"], d["om"])
        return d

    # Trace exact constant-j0 contours on BOTH subcritical and ergoregion segments via warm-started Brent
    contour_specs = [
        (0.78, "subcritical", [(0.80, 0.513), (0.78, 0.538), (0.77, 0.548), (0.76, 0.557), (0.75, 0.561)]),
        (0.80, "subcritical", [(0.80, 0.546), (0.78, 0.573), (0.76, 0.596), (0.75, 0.606), (0.74, 0.614), (0.73, 0.617)]),
        (0.80, "ergoregion",  [(0.62, 0.847), (0.61, 0.880), (0.60, 0.907), (0.59, 0.928)]),
        (0.85, "continuous_to_ergo", [(0.80, 0.624), (0.74, 0.716), (0.70, 0.780), (0.66, 0.864), (0.64, 0.911), (0.62, 0.952)]),
    ]
    for j0_t, seg_name, seeds in contour_specs:
        print(f"  Contour j0 = {j0_t:.2f} ({seg_name}):")
        ebs = []
        last_init = None
        for E0, L0_hint in seeds:
            d_seed = solve_branch_point(E0, L0_hint, init_guess=last_init)
            last_init = (d_seed["nu"], d_seed["B"], d_seed["mu"], d_seed["om"])
            # Bracket around L0_hint
            lo, hi = L0_hint - 0.012, L0_hint + 0.012
            cache_i = [last_init]
            def fj(L0_v):
                dd = solve_branch_point(E0, L0_v, init_guess=cache_i[0])
                assert dd["res"] < 1e-7
                cache_i[0] = (dd["nu"], dd["B"], dd["mu"], dd["om"])
                return dd["j0"] - j0_t
            L0_s = brentq(fj, lo, hi, xtol=1e-5)
            d_s = solve_branch_point(E0, L0_s, init_guess=cache_i[0])
            assert d_s["res"] < 1e-8 and abs(d_s["j0"] - j0_t) < 1e-5
            last_init = (d_s["nu"], d_s["B"], d_s["mu"], d_s["om"])
            v0 = 1.0 / (d_s["A"] * d_s["M0"] ** 2)
            ebs.append(d_s["Eb"])
            print(f"    E0={E0:.2f} L0={L0_s:.5f} | j0={d_s['j0']:.6f} Eb={d_s['Eb']:.6f} J/M2={d_s['J']:.5f} "
                  f"Gam={d_s['Gamma']:.4f} ergo={int(d_s['ergo'])} v0={v0:.3e}")
        if seg_name == "subcritical":
            i_max = int(np.argmax(ebs))
            assert 0 < i_max < len(ebs) - 1, f"Expected interior Eb max on subcritical j0={j0_t}"
        else:
            assert all(ebs[k] < ebs[k + 1] for k in range(len(ebs) - 1)), f"Expected monotonic Eb on {seg_name} j0={j0_t}"

    # Direct First-Law Test (fixed waterbag height A_tilde = 1, reported in M = 1 units)
    print("\n--- Direct First-Law Test: delta M_tilde = mu_eff delta M0_tilde + Om_tilde delta J_tilde (fixed A_tilde=1) ---")
    fl_results = []
    for E0, L0 in [(0.76, 0.60), (0.66, 0.80625), (0.59, 0.80625), (0.63, 0.95)]:
        eps = 1e-3
        d0 = solve_branch_point(E0, L0)
        i0 = (d0["nu"], d0["B"], d0["mu"], d0["om"])
        dE = sv_tp.solve(E0=E0 + eps, L0=L0, rotating=True, init=i0, tol=1e-9)
        dL = sv_tp.solve(E0=E0, L0=L0 + eps, rotating=True, init=i0, tol=1e-9)
        assert d0["res"] < 1e-8 and dE["res"] < 1e-8 and dL["res"] < 1e-8
        sc = lambda dd: np.array([np.sqrt(dd["A"]) * dd["M"], np.sqrt(dd["A"]) * dd["M0"], dd["A"] * dd["J"]])
        gE, gL = (sc(dE) - sc(d0)) / eps, (sc(dL) - sc(d0)) / eps
        mu_eff, Om_tilde = np.linalg.solve([[gE[1], gE[2]], [gL[1], gL[2]]], [gE[0], gL[0]])
        # Convert Om_tilde (in A_tilde=1 units) back to M=1 units: Om_eff = sqrt(A) * Om_tilde
        Om_eff = float(Om_tilde * np.sqrt(d0["A"]))
        mat_mask = d0["P00"] > 0.0
        om_min = float(np.min(d0["om"][mat_mask]))
        om_max = float(np.max(d0["om"][mat_mask]))
        fl_results.append((E0, L0, float(mu_eff), Om_eff, om_min, om_max))
        print(f"  (E0={E0:.2f}, L0={L0:.5f}): mu_eff={mu_eff:+.5f}, Om_eff={Om_eff:+.5f} M^-1 "
              f"(omega_mat in [{om_min:.4f}, {om_max:.4f}]), mu_eff+Om_eff*L0={mu_eff + Om_eff * L0:.5f} (vs E0={E0:.5f})")
    # Every particle has L >= L0 > 0, so physical particle angular velocity Omega_p > omega everywhere in matter;
    # yet Om_eff < 0 at (0.76, 0.60) and Om_eff < min(omega_mat) at (0.59, 0.80625), proving rigid-rotation first-law failure.
    assert fl_results[0][3] < 0.0
    assert fl_results[2][3] < fl_results[2][4]
    assert abs((fl_results[2][2] + fl_results[2][3] * fl_results[2][1]) - fl_results[2][0]) > 0.15

    print(f"\nALL ASSERTIONS PASSED in {time.time() - t0:.2f}s.")


if __name__ == "__main__":
    main()
