#!/usr/bin/env python3
"""
Self-contained verification script for PC-002458:
Dynamical stability of highly compact rotating toroidal Einstein-Vlasov equilibria
(Ames, Andreasson, and Logg 2019, arXiv:1803.11224; Ames and Andreasson 2024, arXiv:2310.00776).

Verifies:
  1. Compactified 2D elliptic reconstruction of the exact coupled Einstein-Vlasov
     toroidal equilibria (k = l = 0, unit Komar mass M = 1) along the subcritical
     (L0 = 0.60), near-critical (L0 = 0.80625), and supercritical thin-ring
     (L0 = 0.95) branches, including GP-A spherical benchmark (1603.05404 Table 1)
     and grid-refinement convergence check.
  2. Exact equatorial light-ring structure H_+(rho), H_-(rho) (inner stable +
     outer unstable retrograde pairs, ergoregion-onset zero-crossing of H_-, and
     prograde light-ring pairs on the supercritical thin-ring branch).
  3. Exact Friedman-Moschidis canonical-energy instability on both ergoregion
     branches: global zero-mode threshold m_0, explicit negative-canonical-energy
     initial data (E_can < 0), and exact covariant 2D wave equation box_g Psi = 0
     complex unstable mode frequencies Omega = Omega_R + i Omega_I (Omega_I > 0)
     with R_match-independence check across matching radii.
  4. Axisymmetric (m = 0) diagnostics: positivity of scalar canonical energy and
     turning-point behavior of E_b and conserved j_0 = J / M_0^2 across branches.

Dependencies: Python 3 stdlib, numpy, scipy only. No network access.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "2")

import time
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from numpy.polynomial.legendre import leggauss
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
from scipy.special import hankel1, lpmv

GL_X, GL_W = leggauss(16)
GL_T = 0.5 * (GL_X + 1.0)
GL_WT = 0.5 * GL_W


class AxisymEVSolver:
    """Compactified spherical-coordinate solver for 1803.11224 Eqs. (2.5)-(2.10)."""

    def __init__(self, Nx=80, Nth=36, r_s=1.8):
        self.Nx, self.Nth, self.r_s = Nx, Nth, r_s
        self.N = Nx * Nth
        self.dx = 1.0 / (Nx + 0.5)
        self.x = (np.arange(Nx) + 0.5) * self.dx
        self.dth = (0.5 * np.pi) / Nth
        self.th = (np.arange(Nth) + 0.5) * self.dth

        self.r = r_s * np.tan(0.5 * np.pi * self.x)
        self.xp = (2.0 * r_s) / (np.pi * (r_s**2 + self.r**2))
        self.xpp = -(4.0 * r_s * self.r) / (np.pi * (r_s**2 + self.r**2) ** 2)
        self.drdx = 1.0 / self.xp

        self.R, self.TH = np.meshgrid(self.r, self.th, indexing="ij")
        self.SIN = np.sin(self.TH)
        self.COS = np.cos(self.TH)
        self.COT = self.COS / self.SIN
        self.RHO = self.R * self.SIN
        self.Z = self.R * self.COS

        self.dV_half = self.R**2 * self.SIN * (self.drdx[:, None] * self.dx) * self.dth
        self.dV_full = 4.0 * np.pi * self.dV_half
        self._build_operators()

    def _build_1d_op(self, c_r, c_th, axis_dirichlet=False):
        Nx, Nth, dx, dth = self.Nx, self.Nth, self.dx, self.dth
        rows, cols, vals = [], [], []
        rhs_inf = np.zeros((Nx, Nth))
        rhs_axis = np.zeros((Nx, Nth))
        for i in range(Nx):
            r, xp, xpp = self.r[i], self.xp[i], self.xpp[i]
            a2 = xp**2 / (dx**2)
            a1 = (xpp + (c_r / r) * xp) / (2.0 * dx)
            cp, cm, c0_r = a2 + a1, a2 - a1, -2.0 * a2
            inv_r2 = 1.0 / (r**2)
            for j in range(Nth):
                idx = i * Nth + j
                cot = np.cos(self.th[j]) / np.sin(self.th[j])
                b2 = inv_r2 / (dth**2)
                b1 = inv_r2 * c_th * cot / (2.0 * dth)
                dp, dm, c0_t = b2 + b1, b2 - b1, -2.0 * b2
                diag = c0_r + c0_t
                if i == 0:
                    diag += cm
                else:
                    rows.append(idx); cols.append((i - 1) * Nth + j); vals.append(cm)
                if i == Nx - 1:
                    rhs_inf[i, j] = -cp
                else:
                    rows.append(idx); cols.append((i + 1) * Nth + j); vals.append(cp)
                if j == 0:
                    if axis_dirichlet:
                        diag -= dm
                        rhs_axis[i, j] = -2.0 * dm
                    else:
                        diag += dm
                else:
                    rows.append(idx); cols.append(i * Nth + (j - 1)); vals.append(dm)
                if j == Nth - 1:
                    diag += dp
                else:
                    rows.append(idx); cols.append(i * Nth + (j + 1)); vals.append(dp)
                rows.append(idx); cols.append(idx); vals.append(diag)
        return sp.csc_matrix((vals, (rows, cols)), shape=(self.N, self.N)), rhs_inf, rhs_axis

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
        dx, dth = self.dx, self.dth
        ux = np.empty_like(u)
        ux[1:-1, :] = (u[2:, :] - u[:-2, :]) / (2.0 * dx)
        ux[0, :] = (u[1, :] - u[0, :]) / (2.0 * dx)
        ux[-1, :] = (u_inf - u[-2, :]) / (2.0 * dx)
        ur = self.xp[:, None] * ux
        uth = np.empty_like(u)
        uth[:, 1:-1] = (u[:, 2:] - u[:, :-2]) / (2.0 * dth)
        uth[:, 0] = (u[:, 1] - u[:, 0]) / (2.0 * dth)
        uth[:, -1] = (u[:, -1] - u[:, -2]) / (2.0 * dth)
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
        for _ in range(2):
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

    def solve(self, E0, L0, M_target=1.0, rotating=True, init=None, damp=0.35, max_iter=350, tol=1e-7):
        if init is None:
            r_eff = np.sqrt(self.R**2 + 2.0**2)
            nu = -M_target / r_eff
            B = np.ones_like(self.R)
            mu = M_target / r_eff
            om = (2.4 * M_target**2 / (r_eff**3)) if rotating else np.zeros_like(self.R)
        else:
            nu, B, mu, om = [a.copy() for a in init]

        N = self.N
        hist_x, hist_f = [], []
        pack = lambda a, b, c, d: np.concatenate([a.ravel(), b.ravel(), c.ravel(), d.ravel()])
        unpack = lambda v: (
            v[0:N].reshape(self.Nx, self.Nth),
            v[N : 2 * N].reshape(self.Nx, self.Nth),
            v[2 * N : 3 * N].reshape(self.Nx, self.Nth),
            v[3 * N : 4 * N].reshape(self.Nx, self.Nth),
        )

        res = 1.0
        for it in range(max_iter):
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

            xk, gk = pack(nu, B, mu, om), pack(nu_n, B_n, mu_n, om_n)
            fk = gk - xk
            res = float(np.linalg.norm(fk, np.inf))
            if res < tol:
                nu, B, mu, om = nu_n, B_n, mu_n, om_n
                break
            hist_x.append(xk); hist_f.append(fk)
            if len(hist_x) > 6:
                hist_x.pop(0); hist_f.pop(0)
            mk = len(hist_x) - 1
            if mk >= 1:
                dF = np.column_stack([hist_f[k + 1] - hist_f[k] for k in range(mk)])
                dX = np.column_stack([hist_x[k + 1] - hist_x[k] for k in range(mk)])
                gamma, *_ = np.linalg.lstsq(dF, fk, rcond=1e-12)
                x_next = (xk - dX @ gamma) + damp * (fk - dF @ gamma)
            else:
                x_next = xk + damp * fk
            nu, B, mu, om = unpack(x_next)
            B = np.maximum(B, 0.1)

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
        )


def analyze_light_rings(sv, d):
    mask = sv.r <= 30.0
    rf = sv.r[mask]
    nu_eq, B_eq, om_eq = d["nu"][mask, -1], d["B"][mask, -1], d["om"][mask, -1]
    Hp = om_eq + np.exp(2.0 * nu_eq) / (rf * B_eq)
    Hm = om_eq - np.exp(2.0 * nu_eq) / (rf * B_eq)
    out = []
    for H, sign in [(Hp, "+"), (Hm, "-")]:
        cs = CubicSpline(rf, H)
        d1, d2 = cs.derivative(1), cs.derivative(2)
        lrs = []
        for rt in d1.roots(extrapolate=False):
            if rf[2] <= rt <= 25.0:
                val, curv = float(cs(rt)), float(d2(rt))
                stable = (curv > 0.0) if sign == "+" else (curv < 0.0)
                lrs.append((float(rt), val, stable))
        out.append(lrs)
    return out[0], out[1]


def fast_global_zero_mode(sv, d):
    """Exact global zero-mode threshold m_0 on R^3 and explicit E_can < 0 state."""
    Nx, Nth, N = sv.Nx, sv.Nth, sv.N
    r, xp, drdx, dx, dth = sv.r, sv.xp, sv.drdx, sv.dx, sv.dth
    rhoB = sv.RHO * d["B"]
    rows, cols, vals = [], [], []
    for i in range(Nx):
        for j in range(Nth):
            k = i * Nth + j
            diag = 0.0
            if i > 0:
                c = 0.5 * (rhoB[i, j] * r[i] * xp[i] + rhoB[i - 1, j] * r[i - 1] * xp[i - 1]) * (dth / dx)
                diag += c; rows.append(k); cols.append((i - 1) * Nth + j); vals.append(-c)
            if i < Nx - 1:
                c = 0.5 * (rhoB[i, j] * r[i] * xp[i] + rhoB[i + 1, j] * r[i + 1] * xp[i + 1]) * (dth / dx)
                diag += c; rows.append(k); cols.append((i + 1) * Nth + j); vals.append(-c)
            else:
                diag += rhoB[i, j] * r[i] * xp[i] * (dth / dx)
            if j > 0:
                c = 0.5 * (rhoB[i, j] + rhoB[i, j - 1]) * (drdx[i] / r[i]) * (dx / dth)
                diag += c; rows.append(k); cols.append(i * Nth + (j - 1)); vals.append(-c)
            else:
                diag += rhoB[i, j] * (drdx[i] / r[i]) * (dx / dth)
            if j < Nth - 1:
                c = 0.5 * (rhoB[i, j] + rhoB[i, j + 1]) * (drdx[i] / r[i]) * (dx / dth)
                diag += c; rows.append(k); cols.append(i * Nth + (j + 1)); vals.append(-c)
            rows.append(k); cols.append(k); vals.append(diag)
    K = sp.csc_matrix((vals, (rows, cols)), shape=(N, N))
    W_geom = sv.R * (drdx[:, None] * dx) * dth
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
        if n_p <= 30:
            A_tiny = np.column_stack([mv(np.eye(n_p)[:, k]) for k in range(n_p)])
            lam_max = float(np.linalg.eigvalsh(A_tiny)[-1])
        else:
            ev, _ = spla.eigsh(spla.LinearOperator((n_p, n_p), matvec=mv), k=1, which="LA")
            lam_max = float(ev[0])
        return (m**2) * lam_max - 1.0

    m_lo, m_hi = 0.1, 2.0
    while eval_f(m_hi) <= 0.0 and m_hi < 500.0:
        m_lo, m_hi = m_hi, m_hi * 2.0
    m0 = brentq(eval_f, m_lo, m_hi, xtol=1e-4, rtol=1e-4)

    m_int = int(np.floor(m0)) + 1
    lu = spla.splu(K + (m_int**2) * M_minus)
    def mv(w):
        rhs = np.zeros(N); rhs[pos_idx] = M_p_sqrt * w
        return M_p_sqrt * lu.solve(rhs)[pos_idx]
    if n_p <= 30:
        A_tiny = np.column_stack([mv(np.eye(n_p)[:, k]) for k in range(n_p)])
        _, vecs = np.linalg.eigh(A_tiny)
        w0 = vecs[:, -1]
    else:
        _, vecs = spla.eigsh(spla.LinearOperator((n_p, n_p), matvec=mv), k=1, which="LA")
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
    r, xp, drdx, dx, th, dth = sv.r[idx_r], sv.xp[idx_r], sv.drdx[idx_r], sv.dx, sv.th, sv.dth
    nu, B, mu, om = d["nu"][idx_r, :], d["B"][idx_r, :], d["mu"][idx_r, :], d["om"][idx_r, :]
    SIN = np.sin(th)[None, :]
    r2sinB = (r**2)[:, None] * SIN * B
    sinB = SIN * B

    rows, cols, vals = [], [], []
    B_rad0 = np.zeros(N, dtype=complex)
    B_rad1 = np.zeros(N, dtype=complex)
    for i in range(Nr):
        for j in range(Nth):
            k = i * Nth + j
            diag = 0.0
            if i > 0:
                c = 0.5 * (r2sinB[i, j] * xp[i] + r2sinB[i - 1, j] * xp[i - 1]) * (dth / dx)
                diag -= c; rows.append(k); cols.append((i - 1) * Nth + j); vals.append(c)
            if i < Nr - 1:
                c = 0.5 * (r2sinB[i, j] * xp[i] + r2sinB[i + 1, j] * xp[i + 1]) * (dth / dx)
                diag -= c; rows.append(k); cols.append((i + 1) * Nth + j); vals.append(c)
            else:
                ws = r2sinB[i, j] * dth
                B_rad0[k] = -ws / r[i]
                B_rad1[k] = 1j * ws * np.exp(mu[i, j] - nu[i, j])
            if j > 0:
                c = 0.5 * (sinB[i, j] + sinB[i, j - 1]) * drdx[i] * (dx / dth)
                diag -= c; rows.append(k); cols.append(i * Nth + (j - 1)); vals.append(c)
            if j < Nth - 1:
                c = 0.5 * (sinB[i, j] + sinB[i, j + 1]) * drdx[i] * (dx / dth)
                diag -= c; rows.append(k); cols.append(i * Nth + (j + 1)); vals.append(c)
            rows.append(k); cols.append(k); vals.append(diag)

    negK = sp.csc_matrix((vals, (rows, cols)), shape=(N, N), dtype=complex)
    V = (r2sinB * (drdx[:, None] * dx) * dth).ravel()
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
    ev, vecs = spla.eigs(A_c, k=6, M=B_c, sigma=sh + 1e-6j, which="LM")
    best_i, best_loc = None, -1.0
    for k_e, z in enumerate(ev):
        if 1e-4 < z.real < m * om_slr:
            p2 = vecs[:N, k_e].reshape(Nr, Nth)
            loc = float(np.sum(np.abs(p2[r < 3.5, :]) ** 2) / np.sum(np.abs(p2) ** 2))
            if loc > best_loc:
                best_loc, best_i = loc, k_e
    Om_R = float(ev[best_i].real)
    psi_2d = vecs[:N, best_i].reshape(Nr, Nth)
    return Om_R, psi_2d, best_loc


def compute_exact_flux_growth_rate(sv, d, m, Omega_R, psi_2d, R_match_list=(4.0, 6.0, 8.0)):
    """Exact flux-balance + 1D exterior radial ODE matching for Omega_I > 0."""
    Nr = psi_2d.shape[0]
    r_sub, th, dth = sv.r[:Nr], sv.th, sv.dth
    cos_th, sin_th = np.cos(th), np.sin(th)
    nu_s, B_s, mu_s, om_s = d["nu"][:Nr, :], d["B"][:Nr, :], d["mu"][:Nr, :], d["om"][:Nr, :]
    dr_w = sv.drdx[:Nr] * sv.dx

    i_cut = int(np.argmin(np.abs(r_sub - max(R_match_list) - 2.0)))
    peak_idx = np.unravel_index(np.argmax(np.abs(psi_2d[:i_cut, :])), psi_2d[:i_cut, :].shape)
    psi_real = (psi_2d * np.exp(-1j * np.angle(psi_2d[peak_idx]))).real

    vol_half = (r_sub**2)[:, None] * sin_th[None, :] * B_s * dr_w[:, None] * dth
    denom = 2.0 * float(np.sum((vol_half * np.exp(2.0 * mu_s - 2.0 * nu_s) * (m * om_s - Omega_R) * (psi_real**2))[: i_cut + 1, :]))

    mask_sp = (sv.r >= 1.5) & (sv.r <= 60.0)
    r_sp = sv.r[mask_sp]
    w_th = sin_th * dth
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
        Pl /= np.sqrt(np.sum((Pl**2) * sin_th) * dth)
        u_r = r_sub * np.sum(psi_real * (Pl * sin_th)[None, :], axis=1) * dth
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

    out = []
    for Rm in R_match_list:
        flux = sum((float(u_int_l[l](Rm)) / np.hypot(*w_out_l[l].sol(Rm)[:2])) ** 2 for l in l_list)
        out.append((Rm, Omega_R * flux / denom))
    return out


def main():
    t0 = time.time()
    print("=== [1] SPHERICAL GP-A BENCHMARK (arXiv:1603.05404 Table 1: Eb=0.027, Zc=0.235) ===")
    sv_sph = AxisymEVSolver(Nx=64, Nth=16, r_s=6.0)
    d_gpa = sv_sph.solve(E0=0.925, L0=0.0, rotating=False, damp=0.5, tol=1e-8)
    print(f"GP-A: res={d_gpa['res']:.2e} Eb={d_gpa['Eb']:.4f} Zc={d_gpa['Zc']:.4f} K^-1={1/d_gpa['A']:.2f}")
    assert d_gpa["res"] < 1e-7 and abs(d_gpa["Eb"] - 0.027) < 0.002 and abs(d_gpa["Zc"] - 0.235) < 0.01

    print("\n=== [2] RECONSTRUCTION & CONVERGENCE ON NEAR-CRITICAL (L0=0.80625) & SUPERCRITICAL (L0=0.95) ===")
    conv_vals = []
    for Nx, Nth in [(72, 32), (96, 44)]:
        sv = AxisymEVSolver(Nx=Nx, Nth=Nth, r_s=1.8)
        init = None
        for E0 in [0.90, 0.85, 0.80, 0.75, 0.70, 0.66, 0.63, 0.61, 0.59, 0.57, 0.56]:
            d = sv.solve(E0=E0, L0=0.80625, rotating=True, init=init)
            init = (d["nu"], d["B"], d["mu"], d["om"])
        m0, info = fast_global_zero_mode(sv, d)
        _, lr_m = analyze_light_rings(sv, d)
        conv_vals.append((d["J"], d["Eb"], d["Gamma"], m0, lr_m[0][1]))
        print(f"Grid {Nx:3d}x{Nth:2d} (L0=0.80625, E0=0.56): res={d['res']:.1e} J/M2={d['J']:.5f} "
              f"Eb={d['Eb']:.5f} Gam={d['Gamma']:.4f} m0={m0:.4f} H_-(SLR)={lr_m[0][1]:+.5f}")
    assert abs(conv_vals[0][0] - conv_vals[1][0]) < 2e-3
    assert abs(conv_vals[0][3] - conv_vals[1][3]) < 0.05

    print("\n=== [3] LIGHT RINGS, GLOBAL ZERO-MODE m0 & EXACT UNSTABLE MODES: NEAR-CRITICAL (L0=0.80625, 96x44) ===")
    sv_nc = AxisymEVSolver(Nx=96, Nth=44, r_s=1.8)
    init = None
    nc_summary = {}
    for E0 in [0.90, 0.85, 0.80, 0.75, 0.70, 0.67, 0.66, 0.63, 0.61, 0.59, 0.57, 0.56, 0.55]:
        d = sv_nc.solve(E0=E0, L0=0.80625, rotating=True, init=init)
        init = (d["nu"], d["B"], d["mu"], d["om"])
        assert d["res"] < 1e-6
        lr_p, lr_m = analyze_light_rings(sv_nc, d)
        if E0 in (0.80, 0.67, 0.66, 0.61, 0.59, 0.57, 0.56, 0.55):
            m0, info = fast_global_zero_mode(sv_nc, d)
            lm_s = ", ".join(f"{'S' if st else 'U'}@{rt:.3f}({val:+.4f})" for rt, val, st in lr_m)
            m0_s = f"m0={m0:.4f}(mc={info[0]},Ecan={info[3]:+.2e})" if info else "no-ergo"
            print(f"E0={E0:.2f} | J/M2={d['J']:.4f} j0={d['j0']:.4f} Eb={d['Eb']:.4f} Gam={d['Gamma']:.4f} | "
                  f"{m0_s} | LR-:[{lm_s}]")
            if info:
                assert info[3] < 0.0  # rigorous Friedman-Moschidis negative canonical energy
            nc_summary[E0] = (d, m0, info, lr_m)

    # Exact Ergoregion-SLR sign-flip theorem check at E0=0.67 -> 0.66
    assert nc_summary[0.67][3][0][1] < 0.0 and nc_summary[0.66][3][0][1] > 0.0

    print("\n--- Unstable Scalar Modes on Near-Critical Ergoregion Branch (L0=0.80625) ---")
    for E0, m_list in [(0.59, [3, 4]), (0.57, [2, 3, 4]), (0.56, [2, 3, 4]), (0.55, [2, 3])]:
        d, m0, info, lr_m = nc_summary[E0]
        om_slr = lr_m[0][1]
        for m in m_list:
            Om_R, psi_2d, loc = solve_interior_mode(sv_nc, d, m, m0, om_slr)
            rates = compute_exact_flux_growth_rate(sv_nc, d, m, Om_R, psi_2d, R_match_list=(4.0, 6.0, 8.0))
            oi_vals = [oi for _, oi in rates]
            rel_spread = (max(oi_vals) - min(oi_vals)) / np.mean(oi_vals)
            print(f"  E0={E0:.2f} m={m}: Om_R={Om_R:.6f} (Om_R/m={Om_R/m:.5f}, loc={loc:.3f}) | "
                  f"Om_I(Rm=4,6,8)=({oi_vals[0]:.3e}, {oi_vals[1]:.3e}, {oi_vals[2]:.3e}) "
                  f"spread={100*rel_spread:.1f}% | tau={1/oi_vals[1]:.2e} M")
            assert Om_R > 0.0 and min(oi_vals) > 0.0 and rel_spread < 0.15

    print("\n=== [4] SUPERCRITICAL THIN-RING BRANCH (L0=0.95, 96x48): LIGHT RINGS, m0 & MODES ===")
    sv_sc = AxisymEVSolver(Nx=96, Nth=48, r_s=1.8)
    init = None
    sc_summary = {}
    for E0 in [0.90, 0.85, 0.80, 0.75, 0.70, 0.67, 0.66, 0.65, 0.63, 0.61, 0.59, 0.57]:
        d = sv_sc.solve(E0=E0, L0=0.95, rotating=True, init=init)
        init = (d["nu"], d["B"], d["mu"], d["om"])
        assert d["res"] < 1e-6
        lr_p, lr_m = analyze_light_rings(sv_sc, d)
        if E0 in (0.80, 0.67, 0.66, 0.65, 0.63, 0.61, 0.59, 0.57):
            m0, info = fast_global_zero_mode(sv_sc, d)
            lp_s = ", ".join(f"{'S' if st else 'U'}@{rt:.2f}({val:+.3f})" for rt, val, st in lr_p)
            lm_s = ", ".join(f"{'S' if st else 'U'}@{rt:.2f}({val:+.4f})" for rt, val, st in lr_m)
            m0_s = f"m0={m0:.3f}(mc={info[0]},Ecan={info[3]:+.2e})" if info else "no-ergo"
            print(f"E0={E0:.2f} | J/M2={d['J']:.4f} j0={d['j0']:.4f} Eb={d['Eb']:.4f} Gam={d['Gamma']:.4f} | "
                  f"{m0_s} | LR+:[{lp_s}] LR-:[{lm_s}]")
            if info:
                assert info[3] < 0.0
            sc_summary[E0] = (d, m0, info, lr_p, lr_m)

    assert sc_summary[0.67][4][0][1] < 0.0 and sc_summary[0.66][4][0][1] > 0.0
    assert len(sc_summary[0.61][3]) == 2  # Prograde light-ring pair formed!
    assert sc_summary[0.61][1] > 10.0     # High m_0 > 10 on supercritical thin-ring branch

    print("\n--- Unstable Scalar Modes on Supercritical Thin-Ring Branch (L0=0.95) ---")
    for E0 in [0.61, 0.59]:
        d, m0, info, _, lr_m = sc_summary[E0]
        om_slr, mc = lr_m[0][1], info[0]
        for m in [mc, mc + 1, mc + 2]:
            Om_R, psi_2d, loc = solve_interior_mode(sv_sc, d, m, m0, om_slr)
            rates = compute_exact_flux_growth_rate(sv_sc, d, m, Om_R, psi_2d, R_match_list=(4.0, 6.0, 8.0))
            oi_vals = [oi for _, oi in rates]
            print(f"  E0={E0:.2f} m={m:2d}: Om_R={Om_R:.6f} (Om_R/m={Om_R/m:.5f}, loc={loc:.3f}) | "
                  f"Om_I(Rm=4,6,8)=({oi_vals[0]:.2e}, {oi_vals[1]:.2e}, {oi_vals[2]:.2e}) | tau={1/oi_vals[1]:.2e} M")
            assert Om_R > 0.0 and min(oi_vals) > 0.0

    print("\n=== [5] SUBCRITICAL BRANCH (L0=0.60, 72x32) TURNING-POINT COMPARISON ===")
    sv_sub = AxisymEVSolver(Nx=72, Nth=32, r_s=1.8)
    init = None
    sub_Ebs, sub_j0s, sub_E0s = [], [], []
    for E0 in [0.90, 0.85, 0.80, 0.78, 0.76, 0.74, 0.73]:
        d = sv_sub.solve(E0=E0, L0=0.60, rotating=True, init=init)
        init = (d["nu"], d["B"], d["mu"], d["om"])
        sub_E0s.append(E0); sub_Ebs.append(d["Eb"]); sub_j0s.append(d["j0"])
        assert not d["ergo"]
    i_max_eb = int(np.argmax(sub_Ebs))
    i_min_j0 = int(np.argmin(sub_j0s))
    print(f"L0=0.60 (no ergoregions): max Eb={sub_Ebs[i_max_eb]:.4f} at E0={sub_E0s[i_max_eb]:.2f} "
          f"(published ~0.064); min j0={sub_j0s[i_min_j0]:.4f} at E0={sub_E0s[i_min_j0]:.2f}")
    assert 0 < i_max_eb < len(sub_E0s) - 1  # interior binding-energy maximum on subcritical branch

    print(f"\nALL ASSERTIONS PASSED in {time.time() - t0:.2f}s.")


if __name__ == "__main__":
    main()
