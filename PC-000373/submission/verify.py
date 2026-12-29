#!/usr/bin/env python3
"""
Self-contained verification script for PC-000373:
"Detect spontaneous vacuum decay in a supercritical heavy-ion collision"

Dependencies: Python 3 standard library + numpy + scipy ONLY. No network access.
Runs all published benchmark validations and all four revised theoretical/computational
modules directly from the relativistic time-dependent Dirac equation (TDDE) in
Dual-Kinetic-Balance (DKB) B-spline bases, including:
  - Heuristic Massey-parameter turnover check across four localized kernels
  - Smooth Z-scan (Pb-Pb..Cm-Cm) and two-center |kappa|_max=3 verification
  - Unitary rank-2 Woodbury Wang-Shakin Feshbach dynamical-only (spontaneous-off) TDDE
    baseline reproducing de Reus (arXiv:2201.07324) and quantifying same-system Full vs.
    dynamical-only separation across alpha_WS in [0.80, 0.95]
  - Multi-nuisance Woodbury profiling (sigma_R, sigma_norm, sigma_tilt, sigma_E,
    additive IPC background, and idealized eps=1 vs realistic eps=0.10 efficiency)
  - Intermediate charge-state ladder (Bare -> 1s^1 -> 1s^2 -> F=1 -> F=3)
  - Dynamical extended-nucleus Uehling-only vacuum-polarization estimate (omitting
    Wichmann-Kroll and self-energy) and nuclear finite-size/deformation budget.
"""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import time
import math
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.interpolate import BSpline, CubicSpline
from scipy.linalg import eigh, eig, solve_banded
from scipy.special import erf, eval_legendre, lpmv
from scipy.sparse import csr_matrix

# ============================================================================
# CODATA 2018/2022 Physical Constants & Isotope Data (Relativistic Units: hbar=c=m_e=1)
# ============================================================================
ALPHA = 1.0 / 137.035999084
ME_KEV = 510.99895000
ME_MEV = 0.51099895000
LAMBDA_C_FM = 386.15926796       # hbar / (m_e c) [fm]
TIME_RU_S = 1.288088668e-21      # hbar / (m_e c^2) [s]
AMU_MEV = 931.49410242

# (name, A, R_rms_fm [Angeli & Marinova ADNDT 2013])
ISOTOPES = {
    82: ("Pb", 208, 5.5012),
    83: ("Bi", 209, 5.5211),
    84: ("Po", 209, 5.5270),
    85: ("At", 210, 5.5390),
    86: ("Rn", 222, 5.6915),
    87: ("Fr", 223, 5.6951),
    88: ("Ra", 226, 5.7211),
    90: ("Th", 232, 5.7848),
    92: ("U",  238, 5.8571),
    96: ("Cm", 248, 5.8562),
    98: ("Cf", 251, 5.9000),
    100: ("Fm", 257, 5.9500),
}


def rn_uniform_fm(A, factor=1.2):
    return factor * (A ** (1.0 / 3.0))


# ============================================================================
# Exact Nuclear Potentials: Monopole Sphere, Two-Center Multipoles, Gaussian, Uehling VP
# ============================================================================
def V_monopole_sphere(r, Z1, a1, S1, Z2, a2, S2):
    """Exact analytic L=0 spherical average of two uniformly charged spheres."""
    def single(r_arr, Z, a, S):
        if Z == 0:
            return np.zeros_like(r_arr)
        if S == 0.0:
            out = np.empty_like(r_arr)
            m = r_arr <= a
            out[m] = -ALPHA * Z / (2.0 * a) * (3.0 - (r_arr[m] / a) ** 2)
            out[~m] = -ALPHA * Z / r_arr[~m]
            return out
        def F(u):
            out = np.empty_like(u)
            m = u <= a
            um = u[m]
            out[m] = -ALPHA * Z * (0.75 * um * um / a - 0.125 * (um ** 4) / (a ** 3))
            up = u[~m]
            out[~m] = -ALPHA * Z * (up - 0.375 * a)
            return out
        res = np.empty_like(r_arr)
        small = r_arr < 1e-10 * max(S, a)
        if np.any(small):
            res[small] = -ALPHA * Z / (2.0 * a) * (3.0 - (S / a) ** 2) if S <= a else -ALPHA * Z / S
        ns = ~small
        rn = r_arr[ns]
        res[ns] = (F(rn + S) - F(np.abs(rn - S))) / (2.0 * rn * S)
        return res
    return single(r, Z1, a1, S1) + single(r, Z2, a2, S2)


def V_monopole_gaussian(r, Z1, Rrms1, S1, Z2, Rrms2, S2, s_param=math.sqrt(1.5)):
    """Holomorphic Gaussian-nucleus monopole potential for uniform complex scaling."""
    def single(r_arr, Z, Rrms, S):
        c = s_param / Rrms
        if S == 0.0:
            return -ALPHA * Z * erf(c * r_arr) / r_arr
        def F(u):
            return -ALPHA * Z * (u * erf(c * u) + np.exp(-(c * u) ** 2) / (c * math.sqrt(math.pi)))
        return (F(r_arr + S) - F(r_arr - S)) / (2.0 * r_arr * S)
    return single(r, Z1, Rrms1, S1) + single(r, Z2, Rrms2, S2)


# Precomputed machine-precision lookup table for Uehling kernel chi_1(x) on [0, 36]
def _make_chi1_lut():
    xg, wg = np.polynomial.legendre.leggauss(32)
    phi = 0.25 * np.pi * (xg + 1.0)
    w_phi = 0.25 * np.pi * wg
    sphi = np.sin(phi); cphi = np.cos(phi)
    kw = w_phi * (1.0 + 0.5 * sphi * sphi) * cphi * cphi
    inv_s = 1.0 / sphi
    # Stretched grid u = sqrt(x) captures rapid small-x derivative cleanly to <1e-10
    u_grid = np.linspace(0.0, 6.0, 2401)
    x_grid = u_grid * u_grid
    vals = np.sum(kw * np.exp(-np.minimum(x_grid[:, None] * inv_s[None, :], 700.0)), axis=-1)
    return u_grid, vals

_CHI1_U, _CHI1_VALS = _make_chi1_lut()
_CHI1_DU_INV = (len(_CHI1_U) - 1) / _CHI1_U[-1]


def _chi1_fast(x):
    u = np.sqrt(np.maximum(x, 0.0))
    idx_f = u * _CHI1_DU_INV
    out = np.zeros_like(x)
    m = idx_f < (len(_CHI1_U) - 1)
    if np.any(m):
        im = idx_f[m]
        i0 = im.astype(np.int32)
        frac = im - i0
        out[m] = _CHI1_VALS[i0] * (1.0 - frac) + _CHI1_VALS[i0 + 1] * frac
    return out


def V_uehling_from_monopole_density(r_arr, Z1, a1, S1, Z2, a2, S2, nt=32):
    """Extended-nucleus one-loop Uehling vacuum polarization potential (Wichmann-Kroll & SE omitted)."""
    def single_ue(r, Z, a, S):
        if Z == 0:
            return np.zeros_like(r)
        segs = [(0.0, a - S), (a - S, S + a)] if S < a else [(S - a, S + a)]
        xq, wq = np.polynomial.legendre.leggauss(24)
        rp = np.concatenate([0.5 * (hi + lo) + 0.5 * (hi - lo) * xq for lo, hi in segs if hi > lo])
        wp = np.concatenate([0.5 * (hi - lo) * wq for lo, hi in segs if hi > lo])
        rho0 = Z / ((4.0 / 3.0) * np.pi * (a ** 3))
        Omega = np.zeros_like(rp)
        if S == 0.0:
            Omega[:] = 4.0 * np.pi
        else:
            inside = rp <= (a - S)
            Omega[inside] = 4.0 * np.pi
            cap = ~inside
            cos_th = np.clip((rp[cap] ** 2 + S ** 2 - a ** 2) / (2.0 * rp[cap] * S), -1.0, 1.0)
            Omega[cap] = 2.0 * np.pi * (1.0 - cos_th)
        Qp = (rp ** 2) * Omega * rho0
        w_eff = wp * Qp / rp
        # Uehling potential vanishes exponentially beyond ~18 lambda_C from nuclear charge shell
        r_cut = S + a + 18.0
        out = np.zeros_like(r)
        act = r <= r_cut
        if np.any(act):
            ra = r[act]
            diff = 2.0 * np.abs(ra[:, None] - rp[None, :])
            summ = 2.0 * (ra[:, None] + rp[None, :])
            val = (_chi1_fast(diff) - _chi1_fast(summ)) @ w_eff
            out[act] = -(ALPHA ** 2) / (6.0 * np.pi) * val / ra
        return out

    return single_ue(r_arr, Z1, a1, S1) + single_ue(r_arr, Z2, a2, S2)


def spherical_spinor_mu_half(kappa, x):
    if kappa < 0:
        l = -kappa - 1
        c_up = math.sqrt((l + 1.0) / (2.0 * l + 1.0))
        c_dn = math.sqrt(l / (2.0 * l + 1.0))
    else:
        l = kappa
        c_up = -math.sqrt(l / (2.0 * l + 1.0))
        c_dn = math.sqrt((l + 1.0) / (2.0 * l + 1.0))
    Y0 = math.sqrt((2.0 * l + 1.0) / (4.0 * math.pi)) * lpmv(0, l, x)
    Y1 = math.sqrt((2.0 * l + 1.0) / (4.0 * math.pi * l * (l + 1.0))) * lpmv(1, l, x) if l >= 1 else np.zeros_like(x)
    return c_up * Y0, c_dn * Y1


def angular_coupling_matrix(kappas, L_list):
    xg, wg = np.polynomial.legendre.leggauss(32)
    spinors = [spherical_spinor_mu_half(k, xg) for k in kappas]
    nc = len(kappas)
    A = np.zeros((len(L_list), nc, nc))
    for iL, L in enumerate(L_list):
        PL = eval_legendre(L, xg)
        for a in range(nc):
            ua, da = spinors[a]
            for b in range(nc):
                ub, db = spinors[b]
                A[iL, a, b] = 2.0 * np.pi * np.sum(wg * PL * (ua * ub + da * db))
    return A


def V_multipole_two_spheres(r_arr, Z, a_nuc, S, L_list):
    """Exact even-L multipoles V_L(r) of two identical uniform nuclear spheres at z = +-S."""
    nL = len(L_list)
    V_L = np.zeros((nL, len(r_arr)))
    shell = np.abs(r_arr - S) < a_nuc
    ext = ~shell
    if np.any(ext):
        re = r_arr[ext]
        r_lt = np.minimum(re, S)
        r_gt = np.maximum(re, S)
        for iL, L in enumerate(L_list):
            V_L[iL, ext] = -2.0 * ALPHA * Z / r_gt if L == 0 else -2.0 * ALPHA * Z * ((r_lt / r_gt) ** L) / r_gt
    if np.any(shell):
        rs = r_arr[shell]
        shell_idx = np.where(shell)[0]
        xq, wq = np.polynomial.legendre.leggauss(24)
        for idx_r, r in enumerate(rs):
            ti = shell_idx[idx_r]
            if r < 1e-12:
                V_L[0, ti] = -2.0 * ALPHA * Z / (2.0 * a_nuc) * (3.0 - (S / a_nuc) ** 2) if S <= a_nuc else -2.0 * ALPHA * Z / S
                continue
            x0 = np.clip((r * r + S * S - a_nuc * a_nuc) / (2.0 * r * S), -1.0, 1.0)
            segs = []
            if x0 > -1.0:
                segs.append((-1.0, x0))
            if x0 < 1.0:
                segs.append((x0, 1.0))
            xs = np.concatenate([0.5 * (hi + lo) + 0.5 * (hi - lo) * xq for lo, hi in segs])
            ws = np.concatenate([0.5 * (hi - lo) * wq for lo, hi in segs])
            u = np.sqrt(np.maximum(0.0, r * r + S * S - 2.0 * r * S * xs))
            Vsph = np.where(u <= a_nuc, -ALPHA * Z / (2.0 * a_nuc) * (3.0 - (u / a_nuc) ** 2), -ALPHA * Z / u)
            for iL, L in enumerate(L_list):
                V_L[iL, ti] = (2 * L + 1) * np.sum(ws * Vsph * eval_legendre(L, xs))
    return V_L


def hartree_potential(r_q, w_q, rho_tilde):
    dw = rho_tilde * w_q
    c_in = np.cumsum(dw) - 0.5 * dw
    dw_invr = (rho_tilde / r_q) * w_q
    c_out = (np.sum(dw_invr) - np.cumsum(dw_invr)) + 0.5 * dw_invr
    return ALPHA * (c_in / r_q + c_out)


def banded_matvec(ab, bw, x):
    """Exact symmetric banded matrix-vector product for scipy solve_banded storage."""
    y = ab[bw] * x
    for d in range(1, bw + 1):
        diag = ab[bw - d, d:]
        y[:-d] += diag * x[d:]
        y[d:] += diag * x[:-d]
    return y


# ============================================================================
# Knot Grids & Banded DKB B-Spline Radial Dirac Solvers (Monopole & Two-Center)
# ============================================================================
def make_cinf_knots(n_int, r_max_fm=40000.0, dr0_fm=0.25, u_c=0.28):
    """C^inf logistic-log grid: exponential near nucleus transitioning smoothly to uniform outer grid."""
    u = np.linspace(0.0, 1.0, n_int + 1)
    h_approx = r_max_fm / (1.0 - u_c)
    eps = (dr0_fm * n_int) / h_approx
    beta = math.log(1.0 / eps) / u_c
    raw = np.logaddexp(0.0, math.log(eps) + beta * u) - math.log1p(eps)
    t_fm = r_max_fm * (raw / raw[-1])
    t_fm[0] = 0.0
    t_fm[-1] = r_max_fm
    return t_fm / LAMBDA_C_FM


class DKBMonopoleSolver:
    """Banded Dual-Kinetic-Balance (DKB) B-spline radial Dirac TDDE solver (Shabaev et al. 2004)."""
    def __init__(self, kappa=-1, grid_mode="cinf", n_int=140, n_splines=120,
                 r_max_fm=40000.0, r0_fm=0.25, u_c=0.28, k_order=9):
        self.kappa = kappa
        self.k_order = k_order
        self.r_max = r_max_fm / LAMBDA_C_FM
        if grid_mode == "cinf":
            t_int = make_cinf_knots(n_int, r_max_fm, r0_fm, u_c)
            n_tot = len(t_int) + k_order - 2
        else:
            n_tot = n_splines + 2
            ni = n_tot - k_order + 1
            u = np.linspace(0.0, 1.0, ni + 1)
            if grid_mode == "exp":
                r0 = r0_fm / LAMBDA_C_FM
                gamma = math.log(self.r_max / r0 + 1.0)
                t_int = r0 * (np.exp(gamma * u) - 1.0)
                t_int[0] = 0.0
                t_int[-1] = self.r_max
            elif grid_mode == "poly4":
                t_int = self.r_max * (u ** 4)
            else:
                raise ValueError(grid_mode)

        self.t_int = t_int
        self.knots = np.concatenate([np.zeros(k_order - 1), t_int, np.full(k_order - 1, self.r_max)])
        idx = np.arange(1, n_tot - 1)
        self.n = len(idx)
        self.N = 2 * self.n

        ng = k_order + 2
        xg, wg = np.polynomial.legendre.leggauss(ng)
        mid = 0.5 * (t_int[:-1] + t_int[1:])
        half = 0.5 * (t_int[1:] - t_int[:-1])
        self.r_q = (mid[:, None] + half[:, None] * xg[None, :]).ravel()
        self.w_q = (half[:, None] * wg[None, :]).ravel()
        nq = len(self.r_q)

        B = np.zeros((self.n, nq))
        dB = np.zeros((self.n, nq))
        d2B = np.zeros((self.n, nq))
        for loc, j in enumerate(idx):
            c = np.zeros(n_tot)
            c[j] = 1.0
            spl = BSpline(self.knots, c, k_order - 1)
            B[loc] = spl(self.r_q)
            dB[loc] = spl.derivative(1)(self.r_q)
            d2B[loc] = spl.derivative(2)(self.r_q)

        inv_r = 1.0 / self.r_q[None, :]
        DpB = dB + kappa * inv_r * B
        DmB = dB - kappa * inv_r * B

        G = np.empty((self.N, nq))
        F = np.empty((self.N, nq))
        G[0::2] = B
        G[1::2] = 0.5 * DmB
        F[0::2] = 0.5 * DpB
        F[1::2] = B
        self.G = G
        self.F = F
        self.Gw = G * self.w_q[None, :]
        self.Fw = F * self.w_q[None, :]

        S = self.Gw @ G.T + self.Fw @ F.T
        self.S = 0.5 * (S + S.T)
        self.S_c = np.ascontiguousarray(self.S, dtype=np.complex128)
        M_beta = self.Gw @ G.T - self.Fw @ F.T
        inv_r2 = inv_r * inv_r
        DpG = np.empty((self.N, nq))
        negDmF = np.empty((self.N, nq))
        DpG[0::2] = DpB
        DpG[1::2] = 0.5 * (d2B + (kappa * (1.0 - kappa)) * inv_r2 * B)
        negDmF[0::2] = 0.5 * (-d2B + (kappa * (1.0 + kappa)) * inv_r2 * B)
        negDmF[1::2] = -DmB
        K = self.Gw @ negDmF.T + self.Fw @ DpG.T
        K = 0.5 * (K + K.T)
        self.H0 = 0.5 * (M_beta + K + (M_beta + K).T)

        self.bw = 2 * (k_order - 1) + 1
        self.S_band = self._to_banded(self.S)
        self.H0_band = self._to_banded(self.H0)

        rows, cols, vals, bd, bi = [], [], [], [], []
        ei = 0
        for d in range(self.bw + 1):
            for i in range(self.N - d):
                prod = (G[i] * G[i + d] + F[i] * F[i + d]) * self.w_q
                nz = np.nonzero(prod)[0]
                if len(nz) > 0:
                    rows.append(np.full(len(nz), ei, dtype=np.int32))
                    cols.append(nz.astype(np.int32))
                    vals.append(prod[nz])
                bd.append(d)
                bi.append(i)
                ei += 1
        self._band_d = np.array(bd, dtype=np.int32)
        self._band_i = np.array(bi, dtype=np.int32)
        self._Mv = csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(ei, nq))
        self._up_row = self.bw - self._band_d
        self._up_col = self._band_i + self._band_d
        m = self._band_d > 0
        self._off_mask = m
        self._lo_row = self.bw + self._band_d[m]
        self._lo_col = self._band_i[m]

    def _to_banded(self, M):
        bw, N = self.bw, self.N
        ab = np.zeros((2 * bw + 1, N), dtype=M.dtype)
        for d in range(-bw, bw + 1):
            if d >= 0:
                ab[bw - d, d:] = np.diag(M, d)
            else:
                ab[bw - d, :N + d] = np.diag(M, d)
        return ab

    def V_banded(self, V_q):
        ve = self._Mv @ V_q
        ab = np.zeros((2 * self.bw + 1, self.N), dtype=V_q.dtype)
        ab[self._up_row, self._up_col] = ve
        ab[self._lo_row, self._lo_col] = ve[self._off_mask]
        return ab

    def V_dense(self, V_q):
        Vw = V_q * self.w_q
        M = (self.G * Vw[None, :]) @ self.G.T + (self.F * Vw[None, :]) @ self.F.T
        return 0.5 * (M + M.T)

    def solve_static(self, V_q):
        return eigh(self.H0 + self.V_dense(V_q), self.S)

    def propagate_rutherford(self, Z1, A1, Z2, A2, E_cm_MeV, b_fm,
                             R0_fm=3500.0, n_steps=800, eps_cut=7.0,
                             rn_factor=1.2, alpha_vel=1.0, include_uehling=False,
                             ws_table=None, neg_only_r_table=None):
        """
        Exact Crank-Nicolson TDDE propagation along equal-R_min Rutherford trajectory.
        If ws_table = (R_nodes, V_mat) is provided, switches off Feshbach spontaneous
        coupling H_spont = P H Q + Q H P via exact rank-2 Woodbury update on top of
        the banded solver (unitary, real symmetric, exact time-reversal factorization).
        """
        M1 = A1 * AMU_MEV / ME_MEV
        M2 = A2 * AMU_MEV / ME_MEV
        Mr = (M1 * M2) / (M1 + M2)
        f1 = M2 / (M1 + M2)
        f2 = M1 / (M1 + M2)
        a1 = rn_factor * (A1 ** (1.0 / 3.0)) / LAMBDA_C_FM
        a2 = rn_factor * (A2 ** (1.0 / 3.0)) / LAMBDA_C_FM

        E_ru = E_cm_MeV / ME_MEV
        b_ru = b_fm / LAMBDA_C_FM
        a_ruth = ALPHA * Z1 * Z2 / (2.0 * E_ru)
        ecc = math.sqrt(1.0 + (b_ru / a_ruth) ** 2)
        tau_scale = math.sqrt(Mr * (a_ruth ** 3) / (ALPHA * Z1 * Z2)) / alpha_vel
        R0_ru = R0_fm / LAMBDA_C_FM
        xi_max = math.acosh((R0_ru / a_ruth - 1.0) / ecc)
        if n_steps % 2 != 0:
            n_steps += 1
        xi_grid = np.linspace(-xi_max, xi_max, n_steps + 1)
        t_grid = tau_scale * (ecc * np.sinh(xi_grid) + xi_grid)
        dt_arr = np.diff(t_grid)
        xi_mid = 0.5 * (xi_grid[:-1] + xi_grid[1:])
        R_mid = a_ruth * (ecc * np.cosh(xi_mid) + 1.0)

        def get_Vq(R_ru):
            Vq = V_monopole_sphere(self.r_q, Z1, a1, f1 * R_ru, Z2, a2, f2 * R_ru)
            if include_uehling:
                Vq = Vq + V_uehling_from_monopole_density(self.r_q, Z1, a1, f1 * R_ru, Z2, a2, f2 * R_ru)
            return Vq

        evals, C_eig = self.solve_static(get_Vq(R0_ru))
        pos_idx = np.where((evals > -1.0) & (evals <= eps_cut))[0]
        neg_idx = np.where((evals < -1.0) & (evals >= -eps_cut))[0]
        bound_idx = np.where((evals > -1.0) & (evals < 1.0))[0]

        cs_v = CubicSpline(ws_table[0], ws_table[1], axis=0) if ws_table is not None else None
        cs_r = CubicSpline(ws_table[0], neg_only_r_table, axis=0) if (ws_table is not None and neg_only_r_table is not None) else None
        R_hi_fm = float(ws_table[0][-1]) if ws_table is not None else -1.0

        prop_idx = np.concatenate([neg_idx, pos_idx])
        n_neg_p = len(neg_idx)
        C = C_eig[:, prop_idx].astype(np.complex128).copy()
        for m in range(n_steps // 2):
            Rm = R_mid[m]
            Rm_fm = Rm * LAMBDA_C_FM
            Vq = get_Vq(Rm)
            H_b = self.H0_band + self.V_banded(Vq)
            A_b = self.S_band + (0.5j * dt_arr[m]) * H_b
            RHS = self.S_c @ C
            if cs_v is not None and Rm_fm <= R_hi_fm:
                v_res = cs_v(Rm_fm)
                s_vec = self.S @ v_res
                nrm = math.sqrt(float(v_res @ s_vec))
                v_res /= nrm
                s_vec /= nrm
                if cs_r is not None:
                    r_vec = cs_r(Rm_fm)
                    r_vec = r_vec - float(r_vec @ v_res) * s_vec
                else:
                    Hv = banded_matvec(H_b, self.bw, v_res)
                    E_R = float(v_res @ Hv)
                    r_vec = Hv - E_R * s_vec
                fac = -0.5j * dt_arr[m]
                U = np.column_stack([fac * r_vec, fac * s_vec]).astype(np.complex128)
                V = np.column_stack([s_vec, r_vec]).astype(np.complex128)
                sol = solve_banded((self.bw, self.bw), A_b, np.hstack([RHS, U]),
                                   overwrite_ab=True, overwrite_b=True, check_finite=False)
                X0, Y = sol[:, :-2], sol[:, -2:]
                M2 = np.eye(2, dtype=np.complex128) + V.T @ Y
                X = X0 - Y @ np.linalg.solve(M2, V.T @ X0)
            else:
                X = solve_banded((self.bw, self.bw), A_b, RHS, overwrite_ab=True, overwrite_b=True, check_finite=False)
            C = 2.0 * X - C
        C_neg, C_pos = C[:, :n_neg_p], C[:, n_neg_p:]
        SC_pos = self.S_c @ C_pos
        amp_neg = C_neg.T @ SC_pos
        norms = np.real(np.sum(np.conj(C_pos) * SC_pos, axis=0))
        prob_neg = np.abs(amp_neg) ** 2
        nbar_p = 2.0 * np.sum(prob_neg, axis=1)
        E_pos = (-evals[neg_idx] - 1.0) * ME_KEV
        order = np.argsort(E_pos)
        return {
            "P_tot": float(np.sum(nbar_p)),
            "P_bound": float(2.0 * np.sum(prob_neg[:, :len(bound_idx)])),
            "P_ground": float(2.0 * np.sum(prob_neg[:, 0])),
            "max_norm_err": float(np.max(np.abs(norms - 1.0))),
            "E_pos_keV": E_pos[order],
            "nbar_p": nbar_p[order],
        }


def build_wang_shakin_table(solver, Z1, A1, Z2, A2, R_min_lo, Rcr_fm, alpha_ws=0.90,
                            n_nodes=18, rn_factor=1.2, want_neg_only=False):
    """Precompute smooth Wang-Shakin normalizable resonance state |phi_R(R)> (de Reus Eqs. 10-11)."""
    f1 = A2 / (A1 + A2); f2 = A1 / (A1 + A2)
    a1 = rn_factor * (A1 ** (1.0 / 3.0)) / LAMBDA_C_FM
    a2 = rn_factor * (A2 ** (1.0 / 3.0)) / LAMBDA_C_FM
    r_q = solver.r_q

    R_hi = Rcr_fm - 0.15
    if R_hi <= R_min_lo:
        return None
    R_nodes = np.linspace(R_min_lo, R_hi, n_nodes)
    V_mat = np.zeros((n_nodes, solver.N))
    R_neg_mat = np.zeros_like(V_mat) if want_neg_only else None
    rc_prev = None
    v_prev = None

    for idx_R, Rfm in enumerate(R_nodes):
        R_ru = Rfm / LAMBDA_C_FM
        V_q = V_monopole_sphere(r_q, Z1, a1, f1 * R_ru, Z2, a2, f2 * R_ru)
        H = solver.H0 + solver.V_dense(V_q)
        idx_min = int(np.argmin(V_q))
        r_ext = r_q[idx_min:]; V_ext = V_q[idx_min:]

        def r_from_V(tv):
            if tv <= V_ext[0]: return float(r_ext[0])
            if tv >= V_ext[-1]: return float(r_ext[-1])
            return float(np.interp(tv, V_ext, r_ext))

        def solve_rc(rc_ru):
            V_rc = float(np.interp(rc_ru, r_q, V_q))
            Vt = np.where(r_q <= rc_ru, V_q, V_rc)
            evt, Ct = eigh(solver.H0 + solver.V_dense(Vt), solver.S)
            return float(evt[solver.N // 2]), Ct[:, solver.N // 2], V_rc

        if rc_prev is None:
            V_rc_cur = -0.6
            for _ in range(6):
                Et, vt, vrc = solve_rc(r_from_V(V_rc_cur))
                G = vt @ solver.G; F = vt @ solver.F
                rm_fm = float(np.sum(solver.w_q * r_q * (G * G + F * F))) * LAMBDA_C_FM
                if rm_fm < 200.0 and Et > -1.0 + vrc + 0.02 and Et < 1.0 + vrc - 0.05:
                    break
                V_rc_cur -= 0.5
            rc_ru = r_from_V(V_rc_cur)
        else:
            rc_ru = rc_prev

        for _ in range(10):
            Et, vt, _ = solve_rc(rc_ru)
            E_true = float(vt @ (H @ vt))
            rc_new = r_from_V(E_true + alpha_ws)
            if abs(rc_new - rc_ru) < 3e-4 * rc_ru:
                rc_ru = rc_new
                break
            rc_ru = 0.3 * rc_ru + 0.7 * rc_new

        _, v_res, _ = solve_rc(rc_ru)
        v_res /= math.sqrt(float(v_res @ (solver.S @ v_res)))
        if v_prev is not None and float(v_res @ (solver.S @ v_prev)) < 0.0:
            v_res = -v_res
        v_prev = v_res
        rc_prev = rc_ru
        V_mat[idx_R] = v_res
        if want_neg_only:
            s_vec = solver.S @ v_res
            ER = float(v_res @ (H @ v_res))
            r_vec = H @ v_res - ER * s_vec
            H_tmp = H - np.outer(r_vec, s_vec) - np.outer(s_vec, r_vec)
            evt, Ct = eigh(H_tmp, solver.S)
            ov = np.abs(Ct.T @ s_vec)
            nc = np.where((evt < -1.0) & (ov < 0.5))[0]
            R_neg_mat[idx_R] = solver.S @ (Ct[:, nc] @ (Ct[:, nc].T @ r_vec))

    return (R_nodes, V_mat, R_neg_mat) if want_neg_only else (R_nodes, V_mat)


def wang_shakin_resonance_check(solver, Z, A, R_fm, alpha_ws=0.90):
    """Evaluate static Wang-Shakin Feshbach resonance energy E_R and Fermi-golden-rule width Gamma."""
    a = rn_uniform_fm(A) / LAMBDA_C_FM
    R_ru = R_fm / LAMBDA_C_FM
    V_q = V_monopole_sphere(solver.r_q, Z, a, 0.5 * R_ru, Z, a, 0.5 * R_ru)
    H = solver.H0 + solver.V_dense(V_q)
    r_q = solver.r_q
    idx_min = int(np.argmin(V_q))
    r_ext = r_q[idx_min:]; V_ext = V_q[idx_min:]

    def r_from_V(tv):
        return float(np.interp(np.clip(tv, V_ext[0], V_ext[-1]), V_ext, r_ext))

    def solve_rc(rc_ru):
        V_rc = float(np.interp(rc_ru, r_q, V_q))
        Vt = np.where(r_q <= rc_ru, V_q, V_rc)
        evt, Ct = eigh(solver.H0 + solver.V_dense(Vt), solver.S)
        return float(evt[solver.N // 2]), Ct[:, solver.N // 2], V_rc

    V_rc_cur = -0.6
    for _ in range(6):
        Et, vt, vrc = solve_rc(r_from_V(V_rc_cur))
        G = vt @ solver.G; F = vt @ solver.F
        if float(np.sum(solver.w_q * r_q * (G * G + F * F))) * LAMBDA_C_FM < 200.0 and -1.0 + vrc + 0.02 < Et < 1.0 + vrc - 0.05:
            break
        V_rc_cur -= 0.5
    rc_ru = r_from_V(V_rc_cur)
    for _ in range(12):
        _, vt, _ = solve_rc(rc_ru)
        E_true = float(vt @ (H @ vt))
        rc_new = r_from_V(E_true + alpha_ws)
        if abs(rc_new - rc_ru) < 2e-4 * rc_ru:
            rc_ru = rc_new
            break
        rc_ru = 0.4 * rc_ru + 0.6 * rc_new
    _, v_res, _ = solve_rc(rc_ru)
    v_res /= math.sqrt(float(v_res @ (solver.S @ v_res)))
    E_R = float(v_res @ (H @ v_res))
    s_vec = solver.S @ v_res
    r_vec = H @ v_res - E_R * s_vec
    H_dyn = H - np.outer(r_vec, s_vec) - np.outer(s_vec, r_vec)
    ev_d, C_d = eigh(H_dyn, solver.S)
    ov = np.abs(C_d.T @ s_vec)
    nc = np.where((ev_d < -1.0) & (ov < 0.5))[0]
    ev_nc = ev_d[nc]
    M_k = C_d[:, nc].T @ r_vec
    k_near = int(np.argmin(np.abs(ev_nc - E_R)))
    i0, i1 = max(1, k_near - 1), min(len(ev_nc) - 2, k_near + 1)
    gams = [2.0 * math.pi * (M_k[kk] ** 2) / (0.5 * (ev_nc[kk + 1] - ev_nc[kk - 1])) for kk in range(i0, i1 + 1)]
    Gamma_keV = float(np.interp(E_R, ev_nc[i0:i1 + 1], gams)) * ME_KEV
    return E_R, Gamma_keV, rc_ru * LAMBDA_C_FM


class BeyondMonopoleDKBSolver:
    """Two-center coupled-channel DKB B-spline TDDE solver for fixed parity block (|kappa|_max=3)."""
    def __init__(self, kappas, n_splines=90, k_order=9, r_max_fm=30000.0, r0_fm=0.25, grid_mode="poly4"):
        self.kappas = list(kappas)
        self.nc = len(kappas)
        self.k_order = k_order
        max_j2 = max(2 * abs(k) - 1 for k in kappas)
        self.L_list = list(range(0, max_j2 + 1, 2))
        self.A_ang = angular_coupling_matrix(self.kappas, self.L_list)
        self.ch = [DKBMonopoleSolver(kappa=k, grid_mode=grid_mode, n_splines=n_splines,
                                     r_max_fm=r_max_fm, r0_fm=r0_fm, k_order=k_order) for k in kappas]
        self.n_rad = self.ch[0].n
        self.N1 = self.ch[0].N
        self.N = self.nc * self.N1
        self.r_q = self.ch[0].r_q
        self.w_q = self.ch[0].w_q
        nq = len(self.r_q)

        self.G_all = np.array([c.G for c in self.ch])
        self.F_all = np.array([c.F for c in self.ch])
        self.S = np.zeros((self.N, self.N))
        self.H0 = np.zeros((self.N, self.N))
        self.ch_idx = []
        ir = np.arange(self.n_rad)
        for c in range(self.nc):
            g_idx = np.empty(self.N1, dtype=int)
            g_idx[0::2] = (ir * self.nc + c) * 2
            g_idx[1::2] = (ir * self.nc + c) * 2 + 1
            self.ch_idx.append(g_idx)
            self.S[np.ix_(g_idx, g_idx)] = self.ch[c].S
            self.H0[np.ix_(g_idx, g_idx)] = self.ch[c].H0

        self.S_c = np.ascontiguousarray(self.S, dtype=np.complex128)
        self.bw = k_order * 2 * self.nc - 1
        self.S_band = self._to_banded(self.S)
        self.H0_band = self._to_banded(self.H0)

        self._pair_data = []
        bw1 = self.ch[0].bw
        for a in range(self.nc):
            for b in range(a, self.nc):
                if np.max(np.abs(self.A_ang[:, a, b])) < 1e-14:
                    continue
                Ga, Fa, Gb, Fb = self.G_all[a], self.F_all[a], self.G_all[b], self.F_all[b]
                ga_idx, gb_idx = self.ch_idx[a], self.ch_idx[b]
                rows, cols, vals, gi_l, gj_l = [], [], [], [], []
                ei = 0
                for i in range(self.N1):
                    j_lo = i if a == b else max(0, i - bw1)
                    j_hi = min(self.N1, i + bw1 + 1)
                    for j in range(j_lo, j_hi):
                        prod = (Ga[i] * Gb[j] + Fa[i] * Fb[j]) * self.w_q
                        nz = np.nonzero(prod)[0]
                        if len(nz) > 0:
                            rows.append(np.full(len(nz), ei, dtype=np.int32))
                            cols.append(nz.astype(np.int32))
                            vals.append(prod[nz])
                            gi_l.append(ga_idx[i])
                            gj_l.append(gb_idx[j])
                            ei += 1
                Mv = csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(ei, nq))
                gi = np.array(gi_l, dtype=np.int32)
                gj = np.array(gj_l, dtype=np.int32)
                m_gt = gi > gj
                gi_u = np.where(m_gt, gj, gi)
                gj_u = np.where(m_gt, gi, gj)
                d_u = gj_u - gi_u
                off = d_u > 0
                self._pair_data.append((a, b, Mv, self.bw - d_u, gj_u, off, self.bw + d_u[off], gi_u[off], gi_u, gj_u))

    def _to_banded(self, M):
        bw, N = self.bw, self.N
        ab = np.zeros((2 * bw + 1, N), dtype=M.dtype)
        for d in range(-bw, bw + 1):
            if d >= 0:
                ab[bw - d, d:] = np.diag(M, d)
            else:
                ab[bw - d, :N + d] = np.diag(M, d)
        return ab

    def V_banded_and_dense(self, V_L, want_dense=False):
        ab = np.zeros((2 * self.bw + 1, self.N), dtype=np.float64)
        dense = np.zeros((self.N, self.N), dtype=np.float64) if want_dense else None
        for (a, b, Mv, up_r, up_c, off, lo_r, lo_c, gi_u, gj_u) in self._pair_data:
            ent = Mv @ (self.A_ang[:, a, b] @ V_L)
            ab[up_r, up_c] += ent
            ab[lo_r, lo_c] += ent[off]
            if want_dense:
                dense[gi_u, gj_u] += ent
                dense[gj_u[off], gi_u[off]] += ent[off]
        return ab, dense

    def propagate_rutherford(self, Z, A, E_cm_MeV, b_fm, R0_fm=3500.0, n_steps=800, eps_cut=6.5):
        Mr = 0.5 * A * AMU_MEV / ME_MEV
        a_nuc = rn_uniform_fm(A) / LAMBDA_C_FM
        E_ru = E_cm_MeV / ME_MEV
        b_ru = b_fm / LAMBDA_C_FM
        a_ruth = ALPHA * Z * Z / (2.0 * E_ru)
        ecc = math.sqrt(1.0 + (b_ru / a_ruth) ** 2)
        tau_scale = math.sqrt(Mr * (a_ruth ** 3) / (ALPHA * Z * Z))
        R0_ru = R0_fm / LAMBDA_C_FM
        xi_max = math.acosh((R0_ru / a_ruth - 1.0) / ecc)
        if n_steps % 2 != 0:
            n_steps += 1
        xi_grid = np.linspace(-xi_max, xi_max, n_steps + 1)
        t_grid = tau_scale * (ecc * np.sinh(xi_grid) + xi_grid)
        dt_arr = np.diff(t_grid)
        xi_mid = 0.5 * (xi_grid[:-1] + xi_grid[1:])
        R_mid = a_ruth * (ecc * np.cosh(xi_mid) + 1.0)

        VL_in = V_multipole_two_spheres(self.r_q, Z, a_nuc, 0.5 * R0_ru, self.L_list)
        _, Vd_in = self.V_banded_and_dense(VL_in, want_dense=True)
        evals, C_eig = eigh(self.H0 + Vd_in, self.S)
        pos_idx = np.where((evals > -1.0) & (evals <= eps_cut))[0]
        neg_idx = np.where((evals < -1.0) & (evals >= -eps_cut))[0]
        bound_idx = np.where((evals > -1.0) & (evals < 1.0))[0]
        prop_idx = np.concatenate([neg_idx, pos_idx])
        n_neg = len(neg_idx)
        C = C_eig[:, prop_idx].astype(np.complex128).copy()
        for m in range(n_steps // 2):
            VL = V_multipole_two_spheres(self.r_q, Z, a_nuc, 0.5 * R_mid[m], self.L_list)
            Vb, _ = self.V_banded_and_dense(VL, want_dense=False)
            Ab = self.S_band + (0.5j * dt_arr[m]) * (self.H0_band + Vb)
            X = solve_banded((self.bw, self.bw), Ab, self.S_c @ C, overwrite_ab=True, overwrite_b=True, check_finite=False)
            C = 2.0 * X - C
        amp = C[:, :n_neg].T @ (self.S_c @ C[:, n_neg:])
        prob = np.abs(amp) ** 2
        nbar = 2.0 * np.sum(prob, axis=1)
        Ep = (-evals[neg_idx] - 1.0) * ME_KEV
        o = np.argsort(Ep)
        return {
            "P_tot": float(np.sum(nbar)),
            "P_bound": float(2.0 * np.sum(prob[:, :len(bound_idx)])),
            "P_ground": float(2.0 * np.sum(prob[:, 0])),
            "E_pos_keV": Ep[o],
            "nbar_p": nbar[o],
        }


def complex_scaled_resonance(Z1, A1, Z2, A2, R_fm, kappa=-1, theta=0.25, n_splines=95):
    """Uniform complex scaling r -> r*e^{i theta} for supercritical monopole resonance."""
    s = DKBMonopoleSolver(kappa=kappa, grid_mode="exp", n_splines=n_splines, r_max_fm=40000.0, r0_fm=0.25)
    f1 = A2 / (A1 + A2); f2 = A1 / (A1 + A2)
    R_ru = R_fm / LAMBDA_C_FM
    r_c = s.r_q * np.exp(1j * theta)
    Rrms1 = math.sqrt(0.6) * rn_uniform_fm(A1) / LAMBDA_C_FM
    Rrms2 = math.sqrt(0.6) * rn_uniform_fm(A2) / LAMBDA_C_FM
    V_c = V_monopole_gaussian(r_c, Z1, Rrms1, f1 * R_ru, Z2, Rrms2, f2 * R_ru)
    M_beta = s.Gw @ s.G.T - s.Fw @ s.F.T
    K = s.H0 - M_beta
    Vw = V_c * s.w_q
    Vmat = (s.G * Vw[None, :]) @ s.G.T + (s.F * Vw[None, :]) @ s.F.T
    evals = eig(M_beta + np.exp(-1j * theta) * K + Vmat, s.S, right=False)
    cands = evals[(np.real(evals) < -1.001) & (np.real(evals) > -3.5) & (np.imag(evals) > 1e-10)]
    if len(cands) == 0:
        return None
    angles = np.angle(-(cands + 1.0))
    res_cands = cands[np.abs(angles) < 0.7 * theta]
    if len(res_cands) == 0:
        return None
    best = res_cands[np.argmin(np.abs(np.angle(-(res_cands + 1.0))))]
    return float(np.real(best)), float(2.0 * np.imag(best))


def cdf_eval(E_pos, nbar_p, E_grid):
    edges = np.empty(len(E_pos) + 1)
    edges[0] = 0.0
    edges[1:-1] = 0.5 * (E_pos[:-1] + E_pos[1:])
    edges[-1] = E_pos[-1] + 0.5 * (E_pos[-1] - E_pos[-2])
    cdf = np.concatenate([[0.0], np.cumsum(nbar_p)])
    return np.interp(E_grid, edges, cdf)


def smooth_dpde(E_fine, cdf, half_win=2):
    dE = E_fine[2 * half_win] - E_fine[0]
    return E_fine[half_win:-half_win], (cdf[2 * half_win:] - cdf[:-2 * half_win]) / dE


# ============================================================================
# Mean-Field / Exact TDHF (1s^1, 1s^2) and TDHFS (F=1, F=3) Propagators
# ============================================================================
def _ruth_grid(Z1, A1, Z2, A2, R_min_fm, eta, R0_fm, n_steps):
    M1 = A1 * AMU_MEV / ME_MEV; M2 = A2 * AMU_MEV / ME_MEV
    Mr = (M1 * M2) / (M1 + M2)
    f1 = M2 / (M1 + M2); f2 = M1 / (M1 + M2)
    R_min_ru = R_min_fm / LAMBDA_C_FM
    E0_ru = ALPHA * Z1 * Z2 / R_min_ru
    E_ru = eta * E0_ru
    b_ru = R_min_ru * math.sqrt(max(0.0, 1.0 - 1.0 / eta))
    a_ruth = ALPHA * Z1 * Z2 / (2.0 * E_ru)
    ecc = math.sqrt(1.0 + (b_ru / a_ruth) ** 2)
    tau_scale = math.sqrt(Mr * (a_ruth ** 3) / (ALPHA * Z1 * Z2))
    R0_ru = R0_fm / LAMBDA_C_FM
    xi_max = math.acosh((R0_ru / a_ruth - 1.0) / ecc)
    if n_steps % 2 != 0:
        n_steps += 1
    xi_grid = np.linspace(-xi_max, xi_max, n_steps + 1)
    t_grid = tau_scale * (ecc * np.sinh(xi_grid) + xi_grid)
    dt_arr = np.diff(t_grid)
    xi_mid = 0.5 * (xi_grid[:-1] + xi_grid[1:])
    R_mid = a_ruth * (ecc * np.cosh(xi_mid) + 1.0)
    return f1, f2, R0_ru, dt_arr, R_mid


def propagate_1s1_exact_hf(sm, sp, Z1, A1, Z2, A2, R_min_fm, eta, with_screening=True, R0_fm=3500.0, n_steps=800):
    f1, f2, R0_ru, dt_arr, R_mid = _ruth_grid(Z1, A1, Z2, A2, R_min_fm, eta, R0_fm, n_steps)
    a1 = rn_uniform_fm(A1) / LAMBDA_C_FM; a2 = rn_uniform_fm(A2) / LAMBDA_C_FM
    V_in = V_monopole_sphere(sm.r_q, Z1, a1, f1 * R0_ru, Z2, a2, f2 * R0_ru)
    e_b, C_b = sm.solve_static(V_in)
    b0 = np.where((e_b > -1.0) & (e_b < 1.0))[0][0]
    c_1s = C_b[:, b0:b0 + 1].astype(np.complex128).copy()

    def eval_vH(cv):
        if not with_screening:
            return np.zeros_like(V_in)
        G = cv[:, 0] @ sm.G; F = cv[:, 0] @ sm.F
        return hartree_potential(sm.r_q, sm.w_q, np.abs(G) ** 2 + np.abs(F) ** 2)

    VH0 = eval_vH(c_1s)
    ems, Cms = sm.solve_static(V_in + VH0)
    eps, Cps = sp.solve_static(V_in + VH0)
    vac_dn = np.where((ems > -1.0) & (ems <= 7.0))[0]
    vac_up = np.where((e_b > -1.0) & (e_b <= 7.0))[0]
    vac_up = vac_up[vac_up != b0]
    vac_p1 = np.where((eps > -1.0) & (eps <= 7.0))[0]
    C_dn = Cms[:, vac_dn].astype(np.complex128).copy()
    C_up = C_b[:, vac_up].astype(np.complex128).copy()
    C_p1 = Cps[:, vac_p1].astype(np.complex128).copy()
    VH_cur = VH0.copy()
    for m in range(len(dt_arr)):
        dt_m = dt_arr[m]
        Vn = V_monopole_sphere(sm.r_q, Z1, a1, f1 * R_mid[m], Z2, a2, f2 * R_mid[m])
        if with_screening and (m % 2 == 0):
            VH_cur = eval_vH(c_1s)
        Ab = sm.S_band + (0.5j * dt_m) * (sm.H0_band + sm.V_banded(Vn))
        Cb = np.hstack([c_1s, C_up])
        Cb = 2.0 * solve_banded((sm.bw, sm.bw), Ab, sm.S_c @ Cb, overwrite_ab=True, overwrite_b=True, check_finite=False) - Cb
        c_1s, C_up = Cb[:, :1], Cb[:, 1:]
        Vs = Vn + VH_cur
        Ad = sm.S_band + (0.5j * dt_m) * (sm.H0_band + sm.V_banded(Vs))
        C_dn = 2.0 * solve_banded((sm.bw, sm.bw), Ad, sm.S_c @ C_dn, overwrite_ab=True, overwrite_b=True, check_finite=False) - C_dn
        Ap = sp.S_band + (0.5j * dt_m) * (sp.H0_band + sp.V_banded(Vs))
        C_p1 = 2.0 * solve_banded((sp.bw, sp.bw), Ap, sp.S_c @ C_p1, overwrite_ab=True, overwrite_b=True, check_finite=False) - C_p1

    VH_f = eval_vH(c_1s)
    emf, Cmf = sm.solve_static(V_in + VH_f)
    epf, Cpf = sp.solve_static(V_in + VH_f)
    nb_b = np.where(e_b < -1.0)[0]; nm = np.where(emf < -1.0)[0]; np_i = np.where(epf < -1.0)[0]
    ndn = 1.0 * np.sum(np.abs(Cmf[:, nm].T @ (sm.S @ C_dn)) ** 2, axis=1)
    nup = 1.0 * np.sum(np.abs(C_b[:, nb_b].T @ (sm.S @ C_up)) ** 2, axis=1)
    np1 = 2.0 * np.sum(np.abs(Cpf[:, np_i].T @ (sp.S @ C_p1)) ** 2, axis=1)
    Ef = np.arange(0.0, 2501.0, 10.0)
    def tc(ev, nb):
        Ep = (-ev - 1.0) * ME_KEV; o = np.argsort(Ep)
        return cdf_eval(Ep[o], nb[o], Ef)
    return {
        "P_dn": float(np.sum(ndn)), "P_up": float(np.sum(nup)), "P_p1": float(np.sum(np1)),
        "P_tot": float(np.sum(ndn) + np.sum(nup) + np.sum(np1)),
        "cdf_tot": tc(emf[nm], ndn) + tc(e_b[nb_b], nup) + tc(epf[np_i], np1),
    }


def propagate_1s2_helike(sm, sp, Z1, A1, Z2, A2, R_min_fm, eta, with_screening=True, R0_fm=3500.0, n_steps=800):
    f1, f2, R0_ru, dt_arr, R_mid = _ruth_grid(Z1, A1, Z2, A2, R_min_fm, eta, R0_fm, n_steps)
    a1 = rn_uniform_fm(A1) / LAMBDA_C_FM; a2 = rn_uniform_fm(A2) / LAMBDA_C_FM
    V_in = V_monopole_sphere(sm.r_q, Z1, a1, f1 * R0_ru, Z2, a2, f2 * R0_ru)
    VH1 = np.zeros_like(V_in)
    if with_screening:
        for _ in range(25):
            em, Cm = sm.solve_static(V_in + VH1)
            c0 = Cm[:, np.where(em > -1.0)[0][0]]
            Vn_h = hartree_potential(sm.r_q, sm.w_q, (c0 @ sm.G) ** 2 + (c0 @ sm.F) ** 2)
            if np.max(np.abs(Vn_h - VH1)) < 1e-8 * np.max(np.abs(V_in)):
                VH1 = Vn_h; break
            VH1 = 0.5 * VH1 + 0.5 * Vn_h
    em0, Cm0 = sm.solve_static(V_in + VH1)
    ep0, Cp0 = sp.solve_static(V_in + (2.0 * VH1 if with_screening else 0.0))
    b0 = np.where((em0 > -1.0) & (em0 < 1.0))[0][0]
    vac_m = np.where((em0 > -1.0) & (em0 <= 7.0))[0]
    vac_m = vac_m[vac_m != b0]
    vac_p = np.where((ep0 > -1.0) & (ep0 <= 7.0))[0]
    C_occ = Cm0[:, b0:b0 + 1].astype(np.complex128).copy()
    C_vm = Cm0[:, vac_m].astype(np.complex128).copy()
    C_vp = Cp0[:, vac_p].astype(np.complex128).copy()
    VH_cur = VH1.copy()
    for m in range(len(dt_arr)):
        dt_m = dt_arr[m]
        Vn = V_monopole_sphere(sm.r_q, Z1, a1, f1 * R_mid[m], Z2, a2, f2 * R_mid[m])
        if with_screening and (m % 2 == 0):
            G = C_occ[:, 0] @ sm.G; F = C_occ[:, 0] @ sm.F
            VH_cur = hartree_potential(sm.r_q, sm.w_q, np.abs(G) ** 2 + np.abs(F) ** 2)
        A1 = sm.S_band + (0.5j * dt_m) * (sm.H0_band + sm.V_banded(Vn + VH_cur))
        C1 = np.hstack([C_occ, C_vm])
        C1 = 2.0 * solve_banded((sm.bw, sm.bw), A1, sm.S_c @ C1, overwrite_ab=True, overwrite_b=True, check_finite=False) - C1
        C_occ, C_vm = C1[:, :1], C1[:, 1:]
        A2 = sp.S_band + (0.5j * dt_m) * (sp.H0_band + sp.V_banded(Vn + 2.0 * VH_cur))
        C_vp = 2.0 * solve_banded((sp.bw, sp.bw), A2, sp.S_c @ C_vp, overwrite_ab=True, overwrite_b=True, check_finite=False) - C_vp
    G = C_occ[:, 0] @ sm.G; F = C_occ[:, 0] @ sm.F
    VH_f = hartree_potential(sm.r_q, sm.w_q, np.abs(G) ** 2 + np.abs(F) ** 2) if with_screening else np.zeros_like(V_in)
    emf, Cmf = sm.solve_static(V_in + VH_f)
    epf, Cpf = sp.solve_static(V_in + 2.0 * VH_f)
    nm = np.where(emf < -1.0)[0]; np_i = np.where(epf < -1.0)[0]
    nb_m = 2.0 * np.sum(np.abs(Cmf[:, nm].T @ (sm.S @ C_vm)) ** 2, axis=1)
    nb_p = 2.0 * np.sum(np.abs(Cpf[:, np_i].T @ (sp.S @ C_vp)) ** 2, axis=1)
    Ef = np.arange(0.0, 2501.0, 10.0)
    def tc(ev, nb):
        Ep = (-ev - 1.0) * ME_KEV; o = np.argsort(Ep)
        return cdf_eval(Ep[o], nb[o], Ef)
    return {
        "P_m1": float(np.sum(nb_m)), "P_p1": float(np.sum(nb_p)),
        "P_tot": float(np.sum(nb_m) + np.sum(nb_p)),
        "cdf_tot": tc(emf[nm], nb_m) + tc(epf[np_i], nb_p),
    }


def propagate_tdhfs_monopole(sm, sp, Z1, A1, Z2, A2, R_min_fm, eta, n_occ_m1, n_occ_p1,
                             with_screening=True, R0_fm=5000.0, n_steps=800):
    f1, f2, R0_ru, dt_arr, R_mid = _ruth_grid(Z1, A1, Z2, A2, R_min_fm, eta, R0_fm, n_steps)
    a1 = rn_uniform_fm(A1) / LAMBDA_C_FM; a2 = rn_uniform_fm(A2) / LAMBDA_C_FM
    N_elec = 2.0 * (n_occ_m1 + n_occ_p1)
    V_in = V_monopole_sphere(sm.r_q, Z1, a1, f1 * R0_ru, Z2, a2, f2 * R0_ru)
    V_mf = np.zeros_like(V_in)
    if with_screening and N_elec > 1.0:
        for _ in range(25):
            e1, C1 = sm.solve_static(V_in + V_mf)
            e2, C2 = sp.solve_static(V_in + V_mf)
            b1 = np.where((e1 > -1.0) & (e1 < 1.0))[0][:n_occ_m1]
            b2 = np.where((e2 > -1.0) & (e2 < 1.0))[0][:n_occ_p1]
            rt = np.zeros_like(V_in)
            if len(b1) > 0:
                rt += 2.0 * np.sum((C1[:, b1].T @ sm.G) ** 2 + (C1[:, b1].T @ sm.F) ** 2, axis=0)
            if len(b2) > 0:
                rt += 2.0 * np.sum((C2[:, b2].T @ sp.G) ** 2 + (C2[:, b2].T @ sp.F) ** 2, axis=0)
            VH = hartree_potential(sm.r_q, sm.w_q, rt)
            rho3 = np.maximum(0.0, rt / (4.0 * np.pi * sm.r_q ** 2))
            V_new = ((N_elec - 1.0) / N_elec) * VH - ALPHA * ((3.0 / np.pi * rho3) ** (1.0 / 3.0))
            if np.max(np.abs(V_new - V_mf)) < 1e-8 * np.max(np.abs(V_in)):
                V_mf = V_new; break
            V_mf = 0.5 * V_mf + 0.5 * V_new
    e1, C1 = sm.solve_static(V_in + V_mf)
    e2, C2 = sp.solve_static(V_in + V_mf)
    occ1 = np.where((e1 > -1.0) & (e1 < 1.0))[0][:n_occ_m1]
    occ2 = np.where((e2 > -1.0) & (e2 < 1.0))[0][:n_occ_p1]
    vac1 = np.where((e1 > -1.0) & (e1 <= 7.0))[0]; vac1 = vac1[~np.isin(vac1, occ1)]
    vac2 = np.where((e2 > -1.0) & (e2 <= 7.0))[0]; vac2 = vac2[~np.isin(vac2, occ2)]
    Co1 = C1[:, occ1].astype(np.complex128).copy(); Cv1 = C1[:, vac1].astype(np.complex128).copy()
    Co2 = C2[:, occ2].astype(np.complex128).copy(); Cv2 = C2[:, vac2].astype(np.complex128).copy()

    def eval_vmf(c1, c2):
        if not with_screening or N_elec <= 1.0:
            return np.zeros_like(V_in)
        rt = np.zeros_like(V_in)
        if c1.shape[1] > 0:
            rt += 2.0 * np.sum(np.abs(c1.T @ sm.G) ** 2 + np.abs(c1.T @ sm.F) ** 2, axis=0)
        if c2.shape[1] > 0:
            rt += 2.0 * np.sum(np.abs(c2.T @ sp.G) ** 2 + np.abs(c2.T @ sp.F) ** 2, axis=0)
        VH = hartree_potential(sm.r_q, sm.w_q, rt)
        rho3 = np.maximum(0.0, rt / (4.0 * np.pi * sm.r_q ** 2))
        return ((N_elec - 1.0) / N_elec) * VH - ALPHA * ((3.0 / np.pi * rho3) ** (1.0 / 3.0))

    V_cur = V_mf.copy()
    n1o, n2o = Co1.shape[1], Co2.shape[1]
    for m in range(len(dt_arr)):
        dt_m = dt_arr[m]
        Vn = V_monopole_sphere(sm.r_q, Z1, a1, f1 * R_mid[m], Z2, a2, f2 * R_mid[m])
        if with_screening and N_elec > 1.0 and (m % 2 == 0):
            V_cur = eval_vmf(Co1, Co2)
        Vt = Vn + V_cur
        A1_b = sm.S_band + (0.5j * dt_m) * (sm.H0_band + sm.V_banded(Vt))
        X1 = np.hstack([Co1, Cv1])
        X1 = 2.0 * solve_banded((sm.bw, sm.bw), A1_b, sm.S_c @ X1, overwrite_ab=True, overwrite_b=True, check_finite=False) - X1
        Co1, Cv1 = X1[:, :n1o], X1[:, n1o:]
        A2_b = sp.S_band + (0.5j * dt_m) * (sp.H0_band + sp.V_banded(Vt))
        X2 = np.hstack([Co2, Cv2])
        X2 = 2.0 * solve_banded((sp.bw, sp.bw), A2_b, sp.S_c @ X2, overwrite_ab=True, overwrite_b=True, check_finite=False) - X2
        Co2, Cv2 = X2[:, :n2o], X2[:, n2o:]

    Vf = eval_vmf(Co1, Co2)
    e1f, C1f = sm.solve_static(V_in + Vf)
    e2f, C2f = sp.solve_static(V_in + Vf)
    p1 = float(2.0 * np.sum(np.abs(C1f[:, e1f < -1.0].T @ (sm.S @ Cv1)) ** 2))
    p2 = float(2.0 * np.sum(np.abs(C2f[:, e2f < -1.0].T @ (sp.S @ Cv2)) ** 2))
    return {"P_m1": p1, "P_p1": p2, "P_tot": p1 + p2}


# ============================================================================
# Exact Multi-Nuisance Woodbury Profiling Helpers
# ============================================================================
def woodbury_Z2(N, ds, Vd, G, sigs):
    """Exact numerically stable Woodbury Z^2 = ds^T (Vd/N + G diag(sigs^2) G^T)^{-1} ds.
    Handles sigs = inf exactly via S^{-1} = 0."""
    Vi = N / Vd
    a0 = float(ds @ (Vi * ds))
    if G is None or G.shape[1] == 0:
        return a0
    S_inv = np.diag([0.0 if math.isinf(s) else 1.0 / (s * s) for s in sigs])
    GtViG = G.T @ (Vi[:, None] * G)
    GtVids = G.T @ (Vi * ds)
    return float(a0 - GtVids @ np.linalg.solve(S_inv + GtViG, GtVids))


def solve_N5_woodbury(ds, Vd, G, sigs):
    """Solve Z^2(N) = 25 for N_5sigma via exact Woodbury formula + bisection."""
    if G is None or G.shape[1] == 0:
        return 25.0 / float(ds @ (ds / Vd))
    lo, hi = 1.0, 1e14
    if woodbury_Z2(hi, ds, Vd, G, sigs) < 25.0:
        return float("inf")
    for _ in range(90):
        mid = math.sqrt(lo * hi)
        if woodbury_Z2(mid, ds, Vd, G, sigs) >= 25.0:
            hi = mid
        else:
            lo = mid
    return hi


# ============================================================================
# Unified Parallel Worker Pool
# ============================================================================
_W = {}


def _get_w(tag):
    if tag not in _W:
        if tag == "cinf":
            _W[tag] = (DKBMonopoleSolver(kappa=-1, grid_mode="cinf", n_int=140, r_max_fm=40000.0),
                       DKBMonopoleSolver(kappa=+1, grid_mode="cinf", n_int=140, r_max_fm=40000.0))
        elif tag == "exp120":
            _W[tag] = (DKBMonopoleSolver(kappa=-1, grid_mode="exp", n_splines=120, r_max_fm=60000.0),
                       DKBMonopoleSolver(kappa=+1, grid_mode="exp", n_splines=120, r_max_fm=60000.0))
        elif tag == "bm_e":
            _W[tag] = BeyondMonopoleDKBSolver([-1, +2, -3], n_splines=90, r_max_fm=40000.0, grid_mode="exp")
        elif tag == "bm_o":
            _W[tag] = BeyondMonopoleDKBSolver([+1, -2, +3], n_splines=90, r_max_fm=40000.0, grid_mode="exp")
        elif tag == "bm_sub_e":
            _W[tag] = BeyondMonopoleDKBSolver([-1, +2, -3], n_splines=90, r_max_fm=30000.0, grid_mode="poly4")
        elif tag == "bm_sub_o":
            _W[tag] = BeyondMonopoleDKBSolver([+1, -2, +3], n_splines=90, r_max_fm=30000.0, grid_mode="poly4")
    return _W[tag]


def _ws_table_worker(job):
    name, kappa, Z1, A1, Z2, A2, Rlo, Rcr, aws, want_neg = job
    sm, sp = _get_w("cinf")
    sol = sm if kappa == -1 else sp
    return (name, kappa, aws, want_neg), build_wang_shakin_table(
        sol, Z1, A1, Z2, A2, Rlo, Rcr, alpha_ws=aws, n_nodes=18, want_neg_only=want_neg
    )


def _dispatch_worker(job):
    kind = job[0]
    Ef = np.arange(0.0, 2501.0, 10.0)
    if kind == "bench_maltsev":
        _, b_fm = job
        sm, sp = _get_w("exp120")
        rm = sm.propagate_rutherford(92, 238, 92, 238, 740.0, b_fm, R0_fm=5000.0, n_steps=1000)
        rp = sp.propagate_rutherford(92, 238, 92, 238, 740.0, b_fm, R0_fm=5000.0, n_steps=1000)
        return job, {"P_b": rm["P_bound"] + rp["P_bound"], "P_t": rm["P_tot"] + rp["P_tot"],
                     "norm_err": max(rm["max_norm_err"], rp["max_norm_err"])}
    elif kind == "bench_bm2303":
        _, parity, b_fm = job
        bm = _get_w("bm_e" if parity == "even" else "bm_o")
        r = bm.propagate_rutherford(92, 238, 740.0, b_fm, R0_fm=5000.0, n_steps=800, eps_cut=6.0)
        return job, {"P_g": r["P_ground"], "P_b": r["P_bound"], "P_t": r["P_tot"]}
    elif kind == "bench_dulaev_f3":
        _, Z, A, eta, scr = job
        sm, sp = _get_w("exp120")
        return job, propagate_tdhfs_monopole(sm, sp, Z, A, Z, A, 17.5, eta, 3, 3, with_screening=scr, R0_fm=5000.0, n_steps=800)
    elif kind == "mon_traj":
        _, key, Z1, A1, Z2, A2, Rmin, eta, av, inc_ue, rn_fac = job
        sm, sp = _get_w("cinf")
        E0_MeV = ALPHA * Z1 * Z2 / (Rmin / LAMBDA_C_FM) * ME_MEV
        E_cm = eta * E0_MeV
        b_fm = Rmin * math.sqrt(max(0.0, 1.0 - 1.0 / eta))
        rm = sm.propagate_rutherford(Z1, A1, Z2, A2, E_cm, b_fm, R0_fm=3500.0, n_steps=800,
                                     alpha_vel=av, include_uehling=inc_ue, rn_factor=rn_fac)
        rp = sp.propagate_rutherford(Z1, A1, Z2, A2, E_cm, b_fm, R0_fm=3500.0, n_steps=800,
                                     alpha_vel=av, include_uehling=inc_ue, rn_factor=rn_fac)
        cm = cdf_eval(rm["E_pos_keV"], rm["nbar_p"], Ef)
        cp = cdf_eval(rp["E_pos_keV"], rp["nbar_p"], Ef)
        return ("mon_traj", key), {
            "P_m1": rm["P_tot"], "P_p1": rp["P_tot"], "P_tot": rm["P_tot"] + rp["P_tot"],
            "cdf_m": cm, "cdf_tot": cm + cp, "norm_err": max(rm["max_norm_err"], rp["max_norm_err"]),
        }
    elif kind == "fesh_dyn":
        _, key, Z1, A1, Z2, A2, Rmin, eta, av, tab_m, tab_p, neg_r_m = job
        sm, sp = _get_w("cinf")
        E0_MeV = ALPHA * Z1 * Z2 / (Rmin / LAMBDA_C_FM) * ME_MEV
        E_cm = eta * E0_MeV
        b_fm = Rmin * math.sqrt(max(0.0, 1.0 - 1.0 / eta))
        rm = sm.propagate_rutherford(Z1, A1, Z2, A2, E_cm, b_fm, R0_fm=3500.0, n_steps=800,
                                     alpha_vel=av, ws_table=tab_m, neg_only_r_table=neg_r_m)
        if tab_p is not None:
            rp = sp.propagate_rutherford(Z1, A1, Z2, A2, E_cm, b_fm, R0_fm=3500.0, n_steps=800,
                                         alpha_vel=av, ws_table=tab_p)
        else:
            rp = sp.propagate_rutherford(Z1, A1, Z2, A2, E_cm, b_fm, R0_fm=3500.0, n_steps=800, alpha_vel=av)
        cm = cdf_eval(rm["E_pos_keV"], rm["nbar_p"], Ef)
        cp = cdf_eval(rp["E_pos_keV"], rp["nbar_p"], Ef)
        return ("fesh_dyn", key), {
            "P_m1": rm["P_tot"], "P_p1": rp["P_tot"], "P_tot": rm["P_tot"] + rp["P_tot"],
            "cdf_m": cm, "cdf_tot": cm + cp, "norm_err": max(rm["max_norm_err"], rp["max_norm_err"]),
        }
    elif kind == "bm_sub":
        _, parity, name, Z, A, eta = job
        bm = _get_w("bm_sub_e" if parity == "even" else "bm_sub_o")
        E0_MeV = ALPHA * Z * Z / (17.5 / LAMBDA_C_FM) * ME_MEV
        r = bm.propagate_rutherford(Z, A, eta * E0_MeV, 17.5 * math.sqrt(max(0.0, 1.0 - 1.0 / eta)), R0_fm=3500.0, n_steps=800)
        return job, {"P_tot": r["P_tot"], "cdf": cdf_eval(r["E_pos_keV"], r["nbar_p"], Ef)}
    elif kind == "cs_res":
        _, name, Z, A, R_fm = job
        return job, complex_scaled_resonance(Z, A, Z, A, R_fm, kappa=-1, theta=0.25, n_splines=95)
    elif kind == "charge_1s1":
        _, name, Z1, A1, Z2, A2, eta, scr = job
        sm, sp = _get_w("cinf")
        return job, propagate_1s1_exact_hf(sm, sp, Z1, A1, Z2, A2, 17.5, eta, with_screening=scr)
    elif kind == "charge_1s2":
        _, name, Z1, A1, Z2, A2, eta, scr = job
        sm, sp = _get_w("cinf")
        return job, propagate_1s2_helike(sm, sp, Z1, A1, Z2, A2, 17.5, eta, with_screening=scr)
    elif kind == "charge_f":
        _, name, Z1, A1, Z2, A2, eta, Fn = job
        sm, sp = _get_w("cinf")
        return job, propagate_tdhfs_monopole(sm, sp, Z1, A1, Z2, A2, 17.5, eta, Fn, Fn, with_screening=True, R0_fm=3500.0, n_steps=800)
    raise ValueError(kind)


# ============================================================================
# Static Helpers
# ============================================================================
def find_Rcr_monopole(sm, Z1, A1, Z2, A2, include_uehling=False):
    a1 = rn_uniform_fm(A1) / LAMBDA_C_FM; a2 = rn_uniform_fm(A2) / LAMBDA_C_FM
    f1 = A2 / (A1 + A2); f2 = A1 / (A1 + A2)
    def V_at(R_fm):
        Rru = R_fm / LAMBDA_C_FM
        V = V_monopole_sphere(sm.r_q, Z1, a1, f1 * Rru, Z2, a2, f2 * Rru)
        if include_uehling:
            V = V + V_uehling_from_monopole_density(sm.r_q, Z1, a1, f1 * Rru, Z2, a2, f2 * Rru)
        return V
    ev17 = eigh(sm.H0 + sm.V_dense(V_at(17.5)), sm.S, eigvals_only=True)
    E1s_17 = None if np.sum(ev17 < -1.0) > sm.N // 2 else float(ev17[ev17 > -1.0][0])
    if np.sum(eigh(sm.H0 + sm.V_dense(V_at(0.1)), sm.S, eigvals_only=True) < -1.0) <= sm.N // 2:
        return None, E1s_17
    lo, hi = 0.1, 60.0
    for _ in range(22):
        mid = 0.5 * (lo + hi)
        if np.sum(eigh(sm.H0 + sm.V_dense(V_at(mid)), sm.S, eigvals_only=True) < -1.0) > sm.N // 2:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi), E1s_17


def find_Rcr_1s_hf(sm, Z1, A1, Z2, A2, Rcr_bare):
    a1 = rn_uniform_fm(A1) / LAMBDA_C_FM; a2 = rn_uniform_fm(A2) / LAMBDA_C_FM
    f1 = A2 / (A1 + A2); f2 = A1 / (A1 + A2)
    def run_scf(R_fm, VH_init):
        Rru = R_fm / LAMBDA_C_FM
        Vn = V_monopole_sphere(sm.r_q, Z1, a1, f1 * Rru, Z2, a2, f2 * Rru)
        VH = VH_init.copy()
        for _ in range(25):
            ev, C = sm.solve_static(Vn + VH)
            if np.sum(ev < -1.0) > sm.N // 2:
                return True, VH, None
            c0 = C[:, np.where(ev > -1.0)[0][0]]
            Vn_h = hartree_potential(sm.r_q, sm.w_q, (c0 @ sm.G) ** 2 + (c0 @ sm.F) ** 2)
            if np.max(np.abs(Vn_h - VH)) < 1e-7 * np.max(np.abs(Vn)):
                VH = Vn_h; break
            VH = 0.5 * VH + 0.5 * Vn_h
        ev = eigh(sm.H0 + sm.V_dense(Vn + VH), sm.S, eigvals_only=True)
        return (np.sum(ev < -1.0) > sm.N // 2), VH, float(ev[ev > -1.0][0])
    _, VH_hi, _ = run_scf(Rcr_bare + 5.0, np.zeros_like(sm.r_q))
    lo, hi = Rcr_bare - 5.0, Rcr_bare
    for _ in range(18):
        mid = 0.5 * (lo + hi)
        dived, VHm, _ = run_scf(mid, VH_hi)
        if dived:
            lo = mid
        else:
            hi = mid; VH_hi = VHm
    Rcr_hf = 0.5 * (lo + hi)
    Rru_t = (Rcr_bare + 0.5) / LAMBDA_C_FM
    Vn_t = V_monopole_sphere(sm.r_q, Z1, a1, f1 * Rru_t, Z2, a2, f2 * Rru_t)
    e0 = eigh(sm.H0 + sm.V_dense(Vn_t), sm.S, eigvals_only=True)
    _, _, e1 = run_scf(Rcr_bare + 0.5, VH_hi)
    return Rcr_hf, (e1 - float(e0[e0 > -1.0][0])) * ME_KEV


# ============================================================================
# Main Verification Suite
# ============================================================================
def _effective_cpus():
    return min(48, os.cpu_count() or 4)


def main():
    t_all = time.time()
    n_workers = _effective_cpus()
    print(f"=== PC-000373 COMPLETE VERIFICATION SUITE (workers={n_workers}) ===")

    # Pre-initialize all 6 DKB B-spline solver bases ONCE in parent before fork (copy-on-write, zero rebuild overhead!)
    t_init = time.time()
    for tag in ["cinf", "exp120", "bm_e", "bm_o", "bm_sub_e", "bm_sub_o"]:
        _get_w(tag)
    print(f"Pre-initialized 6 shared DKB B-spline solver bases in {time.time() - t_init:.2f}s.")

    systems = [
        ("Pb-Pb", 82, 208, 82, 208),
        ("Bi-Bi", 83, 209, 83, 209),
        ("Po-Po", 84, 209, 84, 209),
        ("At-At", 85, 210, 85, 210),
        ("Rn-Rn", 86, 222, 86, 222),
        ("Fr-Fr", 87, 223, 87, 223),
        ("Ra-Ra", 88, 226, 88, 226),
        ("Th-Th", 90, 232, 90, 232),
        ("U-U",   92, 238, 92, 238),
        ("U-Cm",  92, 238, 96, 248),
        ("Cm-Cm", 96, 248, 96, 248),
    ]

    # Step 1: Precompute Wang-Shakin Feshbach resonance tables in parallel (17 fast jobs)
    t_ws = time.time()
    ws_jobs = []
    for name, Z1, A1, Z2, A2, Rcr_m, Rcr_p in [
        ("U-U",   92, 238, 92, 238, 32.62, -1.0),
        ("U-Cm",  92, 238, 96, 248, 40.02, -1.0),
        ("Cm-Cm", 96, 248, 96, 248, 47.82, 19.52),
    ]:
        for aws in [0.80, 0.85, 0.90, 0.95]:
            ws_jobs.append((name, -1, Z1, A1, Z2, A2, 16.0, Rcr_m, aws, False))
            if Rcr_p > 16.0:
                ws_jobs.append((name, +1, Z1, A1, Z2, A2, 16.0, Rcr_p, aws, False))
    # Plus one negative-continuum-only projection table for U-U (alpha_WS=0.90) consistency check
    ws_jobs.append(("U-U", -1, 92, 238, 92, 238, 16.0, 32.62, 0.90, True))

    ws_tabs = {}
    with ProcessPoolExecutor(max_workers=min(len(ws_jobs), n_workers)) as ex:
        for k, v in ex.map(_ws_table_worker, ws_jobs):
            ws_tabs[k] = v
    print(f"Precomputed {len(ws_tabs)} Wang-Shakin Feshbach tables in {time.time() - t_ws:.1f}s.")

    # Step 2: Build unified Dirac job queue (heaviest 2-center & TDHF jobs FIRST for load balance)
    jobs = []
    for b in [0.0, 10.0, 20.0]:
        jobs.append(("bench_bm2303", "even", b))
        jobs.append(("bench_bm2303", "odd", b))
    for name, Z, A in [("Bi-Bi", 83, 209), ("Rn-Rn", 86, 222), ("Fr-Fr", 87, 223), ("U-U", 92, 238)]:
        for eta in [1.0, 1.20]:
            jobs.append(("bm_sub", "even", name, Z, A, eta))
            jobs.append(("bm_sub", "odd", name, Z, A, eta))
    for name, Z1, A1, Z2, A2 in [("U-U", 92, 238, 92, 238), ("U-Cm", 92, 238, 96, 248), ("Cm-Cm", 96, 248, 96, 248)]:
        for eta in [1.0, 1.20]:
            jobs.append(("charge_1s1", name, Z1, A1, Z2, A2, eta, False))
            jobs.append(("charge_1s1", name, Z1, A1, Z2, A2, eta, True))
            jobs.append(("charge_1s2", name, Z1, A1, Z2, A2, eta, True))
            if name == "Cm-Cm":
                jobs.append(("charge_1s2", name, Z1, A1, Z2, A2, eta, False))
            jobs.append(("charge_f", name, Z1, A1, Z2, A2, eta, 1))
            jobs.append(("charge_f", name, Z1, A1, Z2, A2, eta, 3))
    for b in [0.0, 10.0, 20.0, 30.0]:
        jobs.append(("bench_maltsev", b))
    for Z, A in [(92, 238), (96, 248)]:
        for eta in [1.00, 1.05]:
            for scr in [False, True]:
                jobs.append(("bench_dulaev_f3", Z, A, eta, scr))

    # Complex-scaled resonances for Popov 2020 Table I + P_s integral
    for R_fm in [16.0, 18.0, 20.0, 22.0, 24.0, 26.0]:
        jobs.append(("cs_res", "U-U", 92, 238, R_fm))
    for R_fm in [16.0, 18.0, 20.0]:
        jobs.append(("cs_res", "Cm-Cm", 96, 248, R_fm))
    ps_grids = {}
    for name, Z, A, Rcr in [("U-U", 92, 238, 32.62), ("Cm-Cm", 96, 248, 47.82)]:
        Mr = 0.5 * A * AMU_MEV / ME_MEV
        Rmin_ru = 17.5 / LAMBDA_C_FM
        a_ruth = 0.5 * Rmin_ru
        tau_scale = math.sqrt(Mr * (a_ruth ** 3) / (ALPHA * Z * Z))
        xi_cr = math.acosh(Rcr / LAMBDA_C_FM / a_ruth - 1.0)
        xi = np.linspace(0.0, xi_cr, 17)
        t_arr = tau_scale * (np.sinh(xi) + xi)
        R_arr = a_ruth * (np.cosh(xi) + 1.0) * LAMBDA_C_FM
        ps_grids[name] = (t_arr, R_arr)
        for Rf in R_arr:
            jobs.append(("cs_res", f"ps_{name}", Z, A, float(Rf)))

    # Monopole trajectories: 11-system survey + R_min derivatives (eta=1.0 for all 11, eta=1.2 for targets)
    for name, Z1, A1, Z2, A2 in systems:
        for eta in [1.0, 1.05, 1.10, 1.20]:
            jobs.append(("mon_traj", ("zscan", name, 17.5, eta), Z1, A1, Z2, A2, 17.5, eta, 1.0, False, 1.2))
        for Rm in [17.3, 17.7]:
            jobs.append(("mon_traj", ("rderiv", name, Rm, 1.0), Z1, A1, Z2, A2, Rm, 1.0, 1.0, False, 1.2))
            if name in ("U-U", "U-Cm", "Cm-Cm"):
                jobs.append(("mon_traj", ("rderiv", name, Rm, 1.20), Z1, A1, Z2, A2, Rm, 1.20, 1.0, False, 1.2))

    # U-U R_min scan (Full + Feshbach dyn-only reproducing de Reus Figs. 24, 32, 33)
    uu_rscan_list = [16.5, 19.0, 21.0, 23.0, 25.0, 28.0, 32.0, 35.0, 40.0]
    for Rm in uu_rscan_list:
        for eta in [1.0, 1.20]:
            jobs.append(("mon_traj", ("rscan_uu", Rm, eta), 92, 238, 92, 238, Rm, eta, 1.0, False, 1.2))
            if Rm < 32.62:
                jobs.append(("fesh_dyn", ("rscan_uu_dyn", Rm, eta), 92, 238, 92, 238, Rm, eta, 1.0,
                             ws_tabs[("U-U", -1, 0.90, False)], None, None))

    # Feshbach dyn-only at R_min=17.5 fm for U-U, U-Cm, Cm-Cm across alpha_WS in [0.80, 0.85, 0.90, 0.95]
    for name, Z1, A1, Z2, A2 in [("U-U", 92, 238, 92, 238), ("U-Cm", 92, 238, 96, 248), ("Cm-Cm", 96, 248, 96, 248)]:
        for aws in [0.80, 0.85, 0.90, 0.95]:
            tm = ws_tabs[(name, -1, aws, False)]
            tp = ws_tabs.get((name, +1, aws, False), None)
            for eta in [1.0, 1.20]:
                jobs.append(("fesh_dyn", ("dyn175", name, eta, aws), Z1, A1, Z2, A2, 17.5, eta, 1.0, tm, tp, None))
    # Plus U-U negative-continuum-only projection cross-check
    tab_u_neg = ws_tabs[("U-U", -1, 0.90, True)]
    for eta in [1.0, 1.20]:
        jobs.append(("fesh_dyn", ("dyn175_negonly", "U-U", eta), 92, 238, 92, 238, 17.5, eta, 1.0,
                     (tab_u_neg[0], tab_u_neg[1]), None, tab_u_neg[2]))

    # Velocity scaling alpha_v diagnostic (Full for Fr-Fr, U-U, Cm-Cm; Feshbach dyn-only for U-U, Cm-Cm)
    for name, Z, A in [("Fr-Fr", 87, 223), ("U-U", 92, 238), ("Cm-Cm", 96, 248)]:
        for av in [0.30, 0.45, 0.65]:
            jobs.append(("mon_traj", ("vscale", name, av), Z, A, Z, A, 17.5, 1.0, av, False, 1.2))
            if name != "Fr-Fr":
                tm = ws_tabs[(name, -1, 0.90, False)]
                tp = ws_tabs.get((name, +1, 0.90, False), None)
                jobs.append(("fesh_dyn", ("vscale_dyn", name, av), Z, A, Z, A, 17.5, 1.0, av, tm, tp, None))

    # Dynamical Uehling VP & Nuclear Finite-Size Sensitivity
    for name, Z, A in [("U-U", 92, 238), ("Cm-Cm", 96, 248)]:
        for eta in [1.0, 1.05, 1.10, 1.20]:
            jobs.append(("mon_traj", ("uehling", name, eta), Z, A, Z, A, 17.5, eta, 1.0, True, 1.2))
    rn_rms_U = math.sqrt(5.0 / 3.0) * ISOTOPES[92][2] / (238 ** (1.0 / 3.0))
    rn_rms_Cm = math.sqrt(5.0 / 3.0) * ISOTOPES[96][2] / (248 ** (1.0 / 3.0))
    rn_p10_U = (rn_uniform_fm(238) + 0.10) / (238 ** (1.0 / 3.0))
    for eta in [1.0, 1.20]:
        jobs.append(("mon_traj", ("nuc_rms_U", eta), 92, 238, 92, 238, 17.5, eta, 1.0, False, rn_rms_U))
        jobs.append(("mon_traj", ("nuc_p10_U", eta), 92, 238, 92, 238, 17.5, eta, 1.0, False, rn_p10_U))
    jobs.append(("mon_traj", ("nuc_rms_Cm", 1.0), 96, 248, 96, 248, 17.5, 1.0, 1.0, False, rn_rms_Cm))

    print(f"Dispatching {len(jobs)} exact relativistic Dirac jobs across {n_workers} cores...")
    t_pool = time.time()
    out = {}
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        for k, v in ex.map(_dispatch_worker, jobs):
            out[k] = v
    print(f"All {len(jobs)} Dirac jobs finished in {time.time() - t_pool:.1f}s.\n")

    sm_loc, sp_loc = _get_w("cinf")
    bm_loc = _get_w("bm_sub_e")
    Ef = np.arange(0.0, 2501.0, 10.0)

    # ========================================================================
    # MODULE 1: PUBLISHED BENCHMARK VALIDATIONS
    # ========================================================================
    print("=" * 78)
    print("MODULE 1: PUBLISHED BENCHMARK VALIDATION SUITE")
    print("=" * 78)

    print("\n[Benchmark 1] Maltsev et al. PRA 91, 032708 (2015) [1412.5337] Table I (U-U 740 MeV, monopole):")
    ref_1412 = {0.0: (1.25e-2, 1.29e-2), 10.0: (7.03e-3, 7.26e-3), 20.0: (2.70e-3, 2.75e-3), 30.0: (1.03e-3, 1.04e-3)}
    for b, (pb_r, pt_r) in ref_1412.items():
        r = out[("bench_maltsev", b)]
        eb = 100.0 * (r["P_b"] - pb_r) / pb_r
        et = 100.0 * (r["P_t"] - pt_r) / pt_r
        print(f"  b={b:4.1f} fm: P_b={r['P_b']:.4e} (ref {pb_r:.2e}, {eb:+.2f}%), P_t={r['P_t']:.4e} (ref {pt_r:.2e}, {et:+.2f}%), norm_err={r['norm_err']:.1e}")
        assert abs(eb) < 1.5 and abs(et) < 1.5 and r["norm_err"] < 1e-8

    print("\n[Benchmark 2] Popov et al. PRD 102, 076005 (2020) [2008.05005] Table I (complex-scaled 1s resonances):")
    ref_2008_U = {16.0: -1.582, 18.0: -1.482, 20.0: -1.392, 22.0: -1.311, 24.0: -1.239, 26.0: -1.174}
    for R_fm, er_ref in ref_2008_U.items():
        er, gam = out[("cs_res", "U-U", 92, 238, R_fm)]
        diff = er - er_ref
        print(f"  U-U  R={R_fm:4.1f} fm: E_res={er:.4f} (ref {er_ref:.3f}, diff={diff:+.4f}), E_kin={(-er-1)*ME_KEV:5.1f} keV, Gamma={gam*ME_KEV:6.3f} keV")
        assert abs(diff) < 0.015
    ref_2008_Cm = {16.0: -2.154, 18.0: -2.011, 20.0: -1.885}
    for R_fm, er_ref in ref_2008_Cm.items():
        er, gam = out[("cs_res", "Cm-Cm", 96, 248, R_fm)]
        print(f"  Cm-Cm R={R_fm:4.1f} fm: E_res={er:.4f} (ref {er_ref:.3f}), E_kin={(-er-1)*ME_KEV:5.1f} keV, Gamma={gam*ME_KEV:6.3f} keV")
        assert abs(er - er_ref) < 0.015

    print("\n[Benchmark 3] Popov et al. PRD 107, 116014 (2023) [2303.16288] Table I (2-center |kappa|_max=3, U-U 740 MeV):")
    a_U = rn_uniform_fm(238) / LAMBDA_C_FM
    lo, hi = 32.0, 38.0
    for _ in range(18):
        mid = 0.5 * (lo + hi)
        VL = V_multipole_two_spheres(bm_loc.r_q, 92, a_U, 0.5 * mid / LAMBDA_C_FM, bm_loc.L_list)
        _, Vd = bm_loc.V_banded_and_dense(VL, want_dense=True)
        if np.sum(eigh(bm_loc.H0 + Vd, bm_loc.S, eigvals_only=True) < -1.0) > bm_loc.N // 2:
            lo = mid
        else:
            hi = mid
    Rcr_2c_U = 0.5 * (lo + hi)
    print(f"  Two-center |kappa|_max=3 U-U R_cr = {Rcr_2c_U:.2f} fm (ref Popov 2023 / Telnov 2024: 34.7-35.0 fm)")
    assert 34.0 < Rcr_2c_U < 35.2
    ref_2303 = {0.0: (1.32e-2, 1.36e-2), 10.0: (7.63e-3, 7.83e-3), 20.0: (3.03e-3, 3.08e-3)}
    for b, (pb_r, pt_r) in ref_2303.items():
        re = out[("bench_bm2303", "even", b)]
        ro = out[("bench_bm2303", "odd", b)]
        pb = re["P_b"] + ro["P_b"]; pt = re["P_t"] + ro["P_t"]
        eb = 100.0 * (pb - pb_r) / pb_r; et = 100.0 * (pt - pt_r) / pt_r
        print(f"  b={b:4.1f} fm: P_b={pb:.4e} (ref {pb_r:.2e}, {eb:+.2f}%), P_t={pt:.4e} (ref {pt_r:.2e}, {et:+.2f}%)")
        assert abs(eb) < 3.0 and abs(et) < 4.0

    print("\n[Benchmark 4] Dulaev et al. (2025) [2503.23216] Table III (R_min=17.5 fm, F=0 & F=3 TDHFS):")
    p_u_rms = out[("mon_traj", ("nuc_rms_U", 1.0))]["P_tot"]
    p_cm_rms = out[("mon_traj", ("nuc_rms_Cm", 1.0))]["P_tot"]
    print(f"  Bare F=0 (R_rms): U-U={p_u_rms:.4e} (ref 1.12e-2, {100*(p_u_rms-1.12e-2)/1.12e-2:+.2f}%), "
          f"Cm-Cm={p_cm_rms:.4e} (ref 3.87e-2, {100*(p_cm_rms-3.87e-2)/3.87e-2:+.2f}%)")
    assert abs(p_u_rms - 1.12e-2) / 1.12e-2 < 0.015 and abs(p_cm_rms - 3.87e-2) / 3.87e-2 < 0.015
    ref_2503 = [(92, 238, 1.00, 3.63e-4, 2.98e-4), (92, 238, 1.05, 4.19e-4, 3.48e-4),
                (96, 248, 1.00, 9.24e-4, 7.62e-4), (96, 248, 1.05, 1.05e-3, 8.72e-4)]
    for Z, A, eta, r_ns, r_sc in ref_2503:
        p_ns = out[("bench_dulaev_f3", Z, A, eta, False)]["P_tot"]
        p_sc = out[("bench_dulaev_f3", Z, A, eta, True)]["P_tot"]
        rat_ours = p_sc / p_ns; rat_ref = r_sc / r_ns
        print(f"  F=3 Z={Z} eta={eta:.2f}: no-scr={p_ns:.3e} (ref {r_ns:.2e}), scr={p_sc:.3e} (ref {r_sc:.2e}), "
              f"scr_ratio={rat_ours:.3f} (ref {rat_ref:.3f}, {100*(rat_ours-rat_ref)/rat_ref:+.1f}%)")
        assert abs(rat_ours - rat_ref) / rat_ref < 0.03 and abs(p_sc - r_sc) / r_sc < 0.07

    print("\n[Benchmark 5] Extended-Nucleus One-Loop Uehling Vacuum Polarization (Reinhardt-Greiner 1977):")
    for lbl, Z, a_fm, ref_eV in [("238U^91+ 1s", 92, math.sqrt(5/3)*5.8571, -93.6),
                                 ("257Fm^99+ 1s", 100, math.sqrt(5/3)*5.95, -155.0),
                                 ("Z=171 (R=10.5 fm) 1s", 171, 10.5, -11830.0)]:
        a_ru = a_fm / LAMBDA_C_FM
        V0 = V_monopole_sphere(sm_loc.r_q, Z, a_ru, 0.0, 0, a_ru, 0.0)
        Vu = V_uehling_from_monopole_density(sm_loc.r_q, Z, a_ru, 0.0, 0, a_ru, 0.0)
        e0 = eigh(sm_loc.H0 + sm_loc.V_dense(V0), sm_loc.S, eigvals_only=True)
        e1 = eigh(sm_loc.H0 + sm_loc.V_dense(V0 + Vu), sm_loc.S, eigvals_only=True)
        dE_eV = (e1[e1 > -1.0][0] - e0[e0 > -1.0][0]) * ME_KEV * 1000.0
        print(f"  {lbl:22s}: dE_Ue = {dE_eV:+.2f} eV (ref {ref_eV:+.1f} eV, {100*(dE_eV-ref_eV)/ref_eV:+.2f}%)")
        assert abs(dE_eV - ref_eV) / abs(ref_eV) < 0.08

    # ========================================================================
    # MODULE 2: HEURISTIC TURNOVER MODEL & FESHBACH DYNAMICAL-ONLY BASELINE
    # ========================================================================
    print("\n" + "=" * 78)
    print("MODULE 2: HEURISTIC MASSEY-PARAMETER MODEL, Z-SCAN & FESHBACH DYNAMICAL-ONLY BASELINE")
    print("=" * 78)

    print("\n[2A] Heuristic Time-Odd Kernel Sensitivity (s_0 = 1; d ln|F(xi)|^2/d eta < 0 for xi < xi_*):")
    s_grid = np.linspace(0.0, 25.0, 12001)
    xi_grid = np.linspace(0.02, 2.5, 400)
    for kname, K_vals, xi_ana in [
        ("Rational s/(1+s^2)^2",    s_grid / (1.0 + s_grid ** 2) ** 2, 1.0),
        ("Gaussian s*exp(-s^2/2)",  s_grid * np.exp(-0.5 * s_grid ** 2), 1.0),
        ("Exponential s*exp(-s)",   s_grid * np.exp(-s_grid), 1.0 / math.sqrt(3.0)),
        ("Squared-sech s*sech^2",   s_grid / np.cosh(s_grid) ** 2, None),
    ]:
        F_vals = np.sin(np.outer(xi_grid, s_grid)) @ K_vals * (s_grid[1] - s_grid[0])
        xi_star = float(xi_grid[int(np.argmax(np.abs(F_vals)))])
        print(f"  {kname:25s}: xi_* = {xi_star:.4f}" + (f" (analytic {xi_ana:.4f})" if xi_ana else " (numerical)"))
        assert 0.5 < xi_star < 1.1

    print("\n[2B] Monopole Criticality & Equal-R_min (17.5 fm) Survey across Z=82..96 (smooth across Z_cr):")
    print(f"{'System':6s} {'2Z':>3s} {'Status':>10s} {'Gap/Rcr':>11s} {'P(1.0)':>10s} {'P12/P10':>8s} "
          f"{'dlnP/deta':>10s} {'minR_low':>8s} {'E_inv':>6s} {'Px(.1)':>8s} {'Px(.25)':>8s} {'Py(400)':>8s} {'L[100-600]':>10s}")
    static_info = {}
    for name, Z1, A1, Z2, A2 in systems:
        Rcr, E1s = find_Rcr_monopole(sm_loc, Z1, A1, Z2, A2)
        static_info[name] = (Rcr, E1s)
        r10 = out[("mon_traj", ("zscan", name, 17.5, 1.0))]
        r05 = out[("mon_traj", ("zscan", name, 17.5, 1.05))]
        r11 = out[("mon_traj", ("zscan", name, 17.5, 1.10))]
        r12 = out[("mon_traj", ("zscan", name, 17.5, 1.20))]
        dlnP = (-3 * math.log(r10["P_tot"]) + 4 * math.log(r05["P_tot"]) - math.log(r11["P_tot"])) / 0.10
        Ec, dp10 = smooth_dpde(Ef, r10["cdf_tot"], 2)
        _, dp12 = smooth_dpde(Ef, r12["cdf_tot"], 2)
        ipk = int(np.argmax(dp10)); dp_max = float(dp10[ipk])
        ms = (Ec >= 120.0) & (Ec <= 1000.0)
        Es = Ec[ms]; rats = dp12[ms] / np.maximum(dp10[ms], 1e-30)
        minR = float(np.min(rats[Es <= 400.0]))
        if rats[0] < 1.0:
            ic = np.where((rats[:-1] < 1.0) & (rats[1:] >= 1.0))[0]
            E_inv = float(Es[ic[0]] + (1.0 - rats[ic[0]]) / (rats[ic[0]+1] - rats[ic[0]]) * (Es[ic[0]+1] - Es[ic[0]])) if len(ic) > 0 else 1000.0
        else:
            E_inv = 0.0
        px = {}
        for x in [0.10, 0.25]:
            tgt = (1.0 - x) * dp_max
            rE, rdp = Ec[ipk:], dp10[ipk:]
            ib = np.where(rdp <= tgt)[0][0]
            Ex = float(rE[ib - 1] + (tgt - rdp[ib - 1]) / (rdp[ib] - rdp[ib - 1]) * (rE[ib] - rE[ib - 1]))
            px[x] = float(np.interp(Ex, Ef, r12["cdf_tot"]) / np.interp(Ex, Ef, r10["cdf_tot"]))
        py400 = float(np.interp(400.0, Ef, r12["cdf_tot"]) / np.interp(400.0, Ef, r10["cdf_tot"]))
        L_rat = float((np.interp(600.0, Ef, r12["cdf_tot"]) - np.interp(100.0, Ef, r12["cdf_tot"])) /
                      (np.interp(600.0, Ef, r10["cdf_tot"]) - np.interp(100.0, Ef, r10["cdf_tot"])))
        st = "SUBCRIT" if E1s is not None else "SUPERCRIT"
        gr = f"+{(E1s+1)*ME_KEV:5.1f} keV" if E1s is not None else f"Rcr={Rcr:5.2f}fm"
        print(f"{name:6s} {Z1+Z2:3d} {st:>10s} {gr:>11s} {r10['P_tot']:10.4e} {r12['P_tot']/r10['P_tot']:8.4f} "
              f"{dlnP:+10.4f} {minR:8.4f} {E_inv:6.1f} {px[0.10]:8.4f} {px[0.25]:8.4f} {py400:8.4f} {L_rat:10.4f}")
        if name == "Fr-Fr":
            assert E1s is not None and (E1s + 1.0) * ME_KEV > 20.0
            assert py400 < 0.99 and minR < 0.92 and E_inv > 320.0
            assert px[0.10] > 1.01 and L_rat > 1.02
        if name == "U-U":
            assert L_rat < 0.91 and E_inv > 700.0

    print("\n[2C] Two-Center |kappa|_max=3 Confirmation of Subcritical Low-Energy Inversion (R_min=17.5 fm):")
    for name, Z, A in [("Bi-Bi", 83, 209), ("Rn-Rn", 86, 222), ("Fr-Fr", 87, 223), ("U-U", 92, 238)]:
        a_n = rn_uniform_fm(A) / LAMBDA_C_FM
        VL = V_multipole_two_spheres(bm_loc.r_q, Z, a_n, 0.5 * 17.5 / LAMBDA_C_FM, bm_loc.L_list)
        _, Vd = bm_loc.V_banded_and_dense(VL, want_dense=True)
        ev = eigh(bm_loc.H0 + Vd, bm_loc.S, eigvals_only=True)
        dived = np.sum(ev < -1.0) > bm_loc.N // 2
        gap_s = "SUPERCRITICAL" if dived else f"SUBCRIT (+{(ev[ev>-1.0][0]+1)*ME_KEV:.2f} keV)"
        p10 = out[("bm_sub", "even", name, Z, A, 1.0)]["P_tot"] + out[("bm_sub", "odd", name, Z, A, 1.0)]["P_tot"]
        p12 = out[("bm_sub", "even", name, Z, A, 1.20)]["P_tot"] + out[("bm_sub", "odd", name, Z, A, 1.20)]["P_tot"]
        c10 = out[("bm_sub", "even", name, Z, A, 1.0)]["cdf"] + out[("bm_sub", "odd", name, Z, A, 1.0)]["cdf"]
        c12 = out[("bm_sub", "even", name, Z, A, 1.20)]["cdf"] + out[("bm_sub", "odd", name, Z, A, 1.20)]["cdf"]
        py300 = float(np.interp(300.0, Ef, c12) / np.interp(300.0, Ef, c10))
        py400 = float(np.interp(400.0, Ef, c12) / np.interp(400.0, Ef, c10))
        print(f"  2C |k|<=3 {name:6s} [{gap_s:21s}]: P(1.0)={p10:.4e}, P12/P10={p12/p10:.4f}, Py300={py300:.4f}, Py400={py400:.4f}")
        if name == "Rn-Rn":
            assert (not dived) and py300 < 0.99
        if name == "Fr-Fr":
            assert (not dived) and py300 < 0.97 and py400 < 0.985

    print("\n[2D] Validation of Wang-Shakin Feshbach Resonance (alpha_WS=0.90) vs Complex Scaling & Projection Check:")
    for name, Z, A, R_fm in [("U-U", 92, 238, 18.0), ("U-U", 92, 238, 22.0), ("Cm-Cm", 96, 248, 18.0)]:
        er_cs, gam_cs = out[("cs_res", name, Z, A, R_fm)]
        er_ws, gam_ws, rc_fm = wang_shakin_resonance_check(sm_loc, Z, A, R_fm, alpha_ws=0.90)
        print(f"  {name:5s} R={R_fm:4.1f} fm: WS E_R={er_ws:.4f} (CS {er_cs:.4f}), "
              f"Gamma_WS={gam_ws:6.3f} keV (CS {gam_cs*ME_KEV:6.3f} keV), r_c={rc_fm:6.1f} fm")
        assert abs(er_ws - er_cs) < 0.015 and abs(gam_ws - gam_cs * ME_KEV) / (gam_cs * ME_KEV) < 0.03
    # Consistency check: full rank-2 Q_R projection vs negative-continuum-only projection
    r_all10 = out[("fesh_dyn", ("dyn175", "U-U", 1.0, 0.90))]
    r_neg10 = out[("fesh_dyn", ("dyn175_negonly", "U-U", 1.0))]
    r_all12 = out[("fesh_dyn", ("dyn175", "U-U", 1.20, 0.90))]
    r_neg12 = out[("fesh_dyn", ("dyn175_negonly", "U-U", 1.20))]
    rel_proj = 100.0 * (r_neg10["P_m1"] - r_all10["P_m1"]) / r_all10["P_m1"]
    print(f"  Projection check U-U (k=-1, eta=1.0): full-Q P_m1={r_all10['P_m1']:.5e} vs neg-only {r_neg10['P_m1']:.5e} ({rel_proj:+.3f}%), norm_err={r_all10['norm_err']:.1e}")
    assert abs(rel_proj) < 0.1 and r_all10["norm_err"] < 1e-10

    print("\n[2E] Same-System Full vs Wang-Shakin Feshbach Dynamical-Only (Spontaneous Coupling OFF, R_min=17.5 fm):")
    bins9 = np.arange(100.0, 1001.0, 100.0)
    E_mid9 = 0.5 * (bins9[:-1] + bins9[1:])
    def gb_cdf(cdf):
        return np.maximum(np.diff(np.interp(bins9, Ef, cdf)), 1e-18)
    dln_fr9 = np.log(gb_cdf(out[("mon_traj", ("zscan", "Fr-Fr", 17.5, 1.20))]["cdf_tot"]) /
                     gb_cdf(out[("mon_traj", ("zscan", "Fr-Fr", 17.5, 1.0))]["cdf_tot"]))
    for name in ["U-U", "U-Cm", "Cm-Cm"]:
        r10f = out[("mon_traj", ("zscan", name, 17.5, 1.0))]
        r12f = out[("mon_traj", ("zscan", name, 17.5, 1.20))]
        p10f, p12f = gb_cdf(r10f["cdf_tot"]), gb_cdf(r12f["cdf_tot"])
        prm12 = gb_cdf(out[("mon_traj", ("rderiv", name, 17.3, 1.20))]["cdf_tot"])
        prp12 = gb_cdf(out[("mon_traj", ("rderiv", name, 17.7, 1.20))]["cdf_tot"])
        gR12 = np.log(prp12 / prm12) / 0.40
        ds_fr = dln_fr9 - np.log(p12f / p10f)
        Vi = 1.0 / (1.0 / p10f + 1.0 / p12f)
        c_p = Vi * (ds_fr - (float(ds_fr @ (Vi * gR12)) / float(gR12 @ (Vi * gR12))) * gR12)
        c_p /= np.sum(np.abs(c_p))
        T_fr_v = float(c_p @ dln_fr9)
        T_f_v = float(c_p @ np.log(p12f / p10f))
        Lf = (np.interp(600, Ef, r12f["cdf_tot"]) - np.interp(100, Ef, r12f["cdf_tot"])) / (np.interp(600, Ef, r10f["cdf_tot"]) - np.interp(100, Ef, r10f["cdf_tot"]))
        pyf = np.interp(400, Ef, r12f["cdf_tot"]) / np.interp(400, Ef, r10f["cdf_tot"])
        print(f"\n  System {name} (R_min=17.5 fm): FULL P(1.0)={r10f['P_tot']:.4e}, P12/P10={r12f['P_tot']/r10f['P_tot']:.4f}, L[100-600]={Lf:.4f}, Py400={pyf:.4f}, T_perpR={T_f_v:+.5f}")
        for aws in [0.80, 0.85, 0.90, 0.95]:
            r10d = out[("fesh_dyn", ("dyn175", name, 1.0, aws))]
            r12d = out[("fesh_dyn", ("dyn175", name, 1.20, aws))]
            p10d, p12d = gb_cdf(r10d["cdf_tot"]), gb_cdf(r12d["cdf_tot"])
            Ld = (np.interp(600, Ef, r12d["cdf_tot"]) - np.interp(100, Ef, r12d["cdf_tot"])) / (np.interp(600, Ef, r10d["cdf_tot"]) - np.interp(100, Ef, r10d["cdf_tot"]))
            pyd = np.interp(400, Ef, r12d["cdf_tot"]) / np.interp(400, Ef, r10d["cdf_tot"])
            Td = float(c_p @ np.log(p12d / p10d))
            dyn_share = 100.0 * (T_fr_v - Td) / (T_fr_v - T_f_v)
            ds_same = np.log(p12d / p10d) - np.log(p12f / p10f)
            a_ss_s = float(ds_same @ (Vi * ds_same))
            a_sg_s = float(ds_same @ (Vi * gR12))
            a_gg_s = float(gR12 @ (Vi * gR12))
            a_perp_s = a_ss_s - (a_sg_s ** 2) / a_gg_s
            print(f"    Dyn-Only (a_WS={aws:.2f}): P(1.0)={r10d['P_tot']:.4e}, P12/P10={r12d['P_tot']/r10d['P_tot']:.4f}, "
                  f"L={Ld:.4f}, Py400={pyd:.4f}, T_perpR={Td:+.5f} (dyn share of Fr-mrg={dyn_share:4.1f}%) | "
                  f"SameSys N5_ideal(sR=0)={25/a_ss_s:.2e}, N5_ideal(perpR)={25/a_perp_s:.2e}")
            if aws == 0.90:
                assert Ld < 0.95 and pyd < 0.94  # confirms de Reus low-E reversal persists with spontaneous coupling OFF!

    print("\n[2F] Velocity-Scaling (alpha_v -> 0): Full vs Feshbach Dyn-Only vs Complex-Scaled Static P_s:")
    for name, Z, A in [("Fr-Fr", 87, 223), ("U-U", 92, 238), ("Cm-Cm", 96, 248)]:
        int_1spin = 0.0
        if name in ps_grids:
            t_arr, R_arr = ps_grids[name]
            Gams = np.array([out[("cs_res", f"ps_{name}", Z, A, float(Rf))][1]
                             if out[("cs_res", f"ps_{name}", Z, A, float(Rf))] else 0.0 for Rf in R_arr])
            int_1spin = float(2.0 * np.trapezoid(Gams, t_arr))
            print(f"  {name:5s}: 2*t_cr={2*t_arr[-1]*TIME_RU_S*1e21:.2f} zs, Gamma(17.5)={Gams[0]*ME_KEV:.3f} keV, P_s(av=1)={2*int_1spin:.4e}")
        else:
            print(f"  {name:5s}: STRICTLY SUBCRITICAL => P_s = 0")
        for av in [1.0, 0.65, 0.45, 0.30]:
            r = out[("mon_traj", ("zscan", name, 17.5, 1.0))] if av == 1.0 else out[("mon_traj", ("vscale", name, av))]
            ps_sat = 2.0 * (1.0 - math.exp(-int_1spin / av)) if int_1spin > 0 else 0.0
            dyn_s = ""
            if name != "Fr-Fr":
                rd = out[("fesh_dyn", ("dyn175", name, 1.0, 0.90))] if av == 1.0 else out[("fesh_dyn", ("vscale_dyn", name, av))]
                dyn_s = f", DynOnly P_m1={rd['P_m1']:.4e} ({rd['P_m1']/r['P_m1']:.3f}x Full)"
            print(f"    alpha_v={av:.2f}: Full P_tot={r['P_tot']:.4e}, P_m1={r['P_m1']:.4e}, P_s_sat={ps_sat:.4e}"
                  + (f" (P_m1/P_s={r['P_m1']/ps_sat:.3f})" if ps_sat > 0 else "") + dyn_s)
        if name == "Fr-Fr":
            assert out[("mon_traj", ("vscale", "Fr-Fr", 0.30))]["P_tot"] < 0.30 * out[("mon_traj", ("zscan", "Fr-Fr", 17.5, 1.0))]["P_tot"]
        if name == "U-U":
            assert out[("fesh_dyn", ("vscale_dyn", "U-U", 0.30))]["P_m1"] < out[("fesh_dyn", ("dyn175", "U-U", 1.0, 0.90))]["P_m1"]
        if name == "Cm-Cm":
            p03 = out[("mon_traj", ("vscale", "Cm-Cm", 0.30))]["P_m1"]
            ps03 = 2.0 * (1.0 - math.exp(-int_1spin / 0.30))
            assert abs(p03 - ps03) / ps03 < 0.08
            assert out[("fesh_dyn", ("vscale_dyn", "Cm-Cm", 0.30))]["P_m1"] < 0.70 * out[("fesh_dyn", ("dyn175", "Cm-Cm", 1.0, 0.90))]["P_m1"]

    print("\n[2G] U-U R_min Scan: Full vs Feshbach Dyn-Only (alpha_WS=0.90) [reproducing de Reus Figs. 24, 32, 33]:")
    print(f"  {'Rmin':>5s} {'Regime':>6s} | {'P12/P10 Full':>12s} {'Dyn':>8s} | {'L[100-600] Full':>15s} {'Dyn':>8s} | {'Py400 Full':>10s} {'Dyn':>8s} | {'Py300 Full':>10s} {'Dyn':>8s}")
    py300_dyn_vals = {}
    for Rm in [16.5, 17.5, 19.0, 21.0, 23.0, 25.0, 28.0, 32.0, 35.0, 40.0]:
        kf10 = ("zscan", "U-U", 17.5, 1.0) if Rm == 17.5 else ("rscan_uu", Rm, 1.0)
        kf12 = ("zscan", "U-U", 17.5, 1.20) if Rm == 17.5 else ("rscan_uu", Rm, 1.20)
        rf10, rf12 = out[("mon_traj", kf10)], out[("mon_traj", kf12)]
        def _met(r10, r12):
            pt = r12["P_tot"] / r10["P_tot"]
            L = (np.interp(600, Ef, r12["cdf_tot"]) - np.interp(100, Ef, r12["cdf_tot"])) / (np.interp(600, Ef, r10["cdf_tot"]) - np.interp(100, Ef, r10["cdf_tot"]))
            p4 = np.interp(400, Ef, r12["cdf_tot"]) / np.interp(400, Ef, r10["cdf_tot"])
            p3 = np.interp(300, Ef, r12["cdf_tot"]) / np.interp(300, Ef, r10["cdf_tot"])
            return pt, L, p4, p3
        fpt, fL, fp4, fp3 = _met(rf10, rf12)
        reg = "SUPER" if Rm < 32.62 else "SUB"
        if Rm < 32.62:
            kd10 = ("dyn175", "U-U", 1.0, 0.90) if Rm == 17.5 else ("rscan_uu_dyn", Rm, 1.0)
            kd12 = ("dyn175", "U-U", 1.20, 0.90) if Rm == 17.5 else ("rscan_uu_dyn", Rm, 1.20)
            dpt, dL, dp4, dp3 = _met(out[("fesh_dyn", kd10)], out[("fesh_dyn", kd12)])
            py300_dyn_vals[Rm] = dp3
            print(f"  {Rm:5.1f} {reg:>6s} | {fpt:12.4f} {dpt:8.4f} | {fL:15.4f} {dL:8.4f} | {fp4:10.4f} {dp4:8.4f} | {fp3:10.4f} {dp3:8.4f}")
        else:
            print(f"  {Rm:5.1f} {reg:>6s} | {fpt:12.4f} {'(sub)':>8s} | {fL:15.4f} {'(sub)':>8s} | {fp4:10.4f} {'(sub)':>8s} | {fp3:10.4f} {'(sub)':>8s}")
    # Assert de Reus's dynamical-only Py300 turnaround near R_min = 21-23 fm!
    assert py300_dyn_vals[23.0] < py300_dyn_vals[16.5] and py300_dyn_vals[23.0] < py300_dyn_vals[28.0]

    # ========================================================================
    # MODULE 3: FISHER GEOMETRY, R_min-ONLY SCORE & MULTI-NUISANCE PROFILING
    # ========================================================================
    print("\n" + "=" * 78)
    print("MODULE 3: FISHER GEOMETRY, R_min-OFFSET SCORE & MULTI-NUISANCE WOODBURY PROFILING")
    print("=" * 78)

    P10_b, P12_b, gR_b, ge_b, dln_b, gR12_b = {}, {}, {}, {}, {}, {}
    print("\n[3A] 9-Bin [100, 1000] keV Poisson Fisher Decomposition & Shape Collinearity Trap:")
    print(f"{'System':6s} {'I_eta_tot':>10s} {'I_eta_full':>10s} {'Gain':>7s} {'rho_shape':>10s} {'I_eta|R':>10s} {'FracRet':>8s}")
    for name, _, _, _, _ in systems:
        def gb(key):
            return gb_cdf(out[("mon_traj", key)]["cdf_tot"])
        p10 = gb(("zscan", name, 17.5, 1.0))
        p05 = gb(("zscan", name, 17.5, 1.05))
        p11 = gb(("zscan", name, 17.5, 1.10))
        p12 = gb(("zscan", name, 17.5, 1.20))
        prm = gb(("rderiv", name, 17.3, 1.0))
        prp = gb(("rderiv", name, 17.7, 1.0))
        ge = ((-3 * p10 + 4 * p05 - p11) / 0.10) / p10
        gR = ((prp - prm) / 0.40) / p10
        P10_b[name], P12_b[name], gR_b[name], ge_b[name] = p10, p12, gR, ge
        dln_b[name] = np.log(p12 / p10)
        if name in ("U-U", "U-Cm", "Cm-Cm"):
            prm12 = gb(("rderiv", name, 17.3, 1.20))
            prp12 = gb(("rderiv", name, 17.7, 1.20))
            gR12_b[name] = np.log(prp12 / prm12) / 0.40
        I_ee = float(np.sum(p10 * ge * ge))
        I_eR = float(np.sum(p10 * ge * gR))
        I_RR = float(np.sum(p10 * gR * gR))
        I_cond = I_ee - (I_eR ** 2) / I_RR
        Pt = float(np.sum(p10))
        gbe = float(np.sum(p10 * ge) / Pt); gbR = float(np.sum(p10 * gR) / Pt)
        I_tot = Pt * (gbe ** 2)
        ges, gRs = ge - gbe, gR - gbR
        rho_sh = float(np.sum(p10 * ges * gRs) / math.sqrt(np.sum(p10 * ges ** 2) * np.sum(p10 * gRs ** 2)))
        print(f"{name:6s} {I_tot:10.3e} {I_ee:10.3e} {I_ee/max(I_tot,1e-18):7.1f}x {rho_sh:+10.4f} {I_cond:10.3e} {I_cond/I_ee:8.3f}")
        assert rho_sh < -0.98
        if name == "Pb-Pb": assert I_cond / I_ee < 0.05
        if name == "U-U":   assert I_cond / I_ee > 0.95
        if name == "Cm-Cm": assert I_cond / I_ee > 0.55

    print("\n[3B] Pure R_min-Offset Profiling vs Fr-Fr Subcritical Envelope (IDEALIZED: eps_e+=1, zero background):")
    sig1_b = ((17.5 / (4.0 * 1.02)) ** 2) * ((2.0 * 1.02 - 1.0) ** 4) * 1e-2 * 0.5
    sig2_b = ((17.5 / (4.0 * 1.20710678)) ** 2) * ((2.0 * 1.20710678 - 1.0) ** 4) * 1e-2 * 0.5
    g_norm = np.ones(9)
    g_tilt = (E_mid9 - 550.0) / 500.0

    for target in ["U-U", "U-Cm", "Cm-Cm"]:
        V1 = 1.0 / P10_b[target]; V2 = 1.0 / P12_b[target]
        Vd = V1 + V2; Vi = 1.0 / Vd
        ds = dln_b["Fr-Fr"] - dln_b[target]
        gn = gR12_b[target]
        a_ss = float(ds @ (Vi * ds))
        a_sg = float(ds @ (Vi * gn))
        a_gg = float(gn @ (Vi * gn))
        a_perp = a_ss - (a_sg ** 2) / a_gg
        c_perp = Vi * (ds - (a_sg / a_gg) * gn)
        c_perp /= np.sum(np.abs(c_perp))

        def N5_SM(sR):
            if sR == 0.0:
                return 25.0 / a_ss
            A = (sR ** 2) * a_gg * a_perp
            B = a_ss - 25.0 * (sR ** 2) * a_gg
            return (-B + math.sqrt(B * B + 100.0 * A)) / (2.0 * A)

        print(f"\n  Target: {target} vs Fr-Fr (dOmega=0.5 sr: sig1={sig1_b:.4f} b, sig2={sig2_b:.4f} b; IDEALIZED eps_e+=1, no BG)")
        for lbl, mask in [("Maltsev P_tot [100-1000]", np.ones(9, dtype=bool)),
                          ("Safe Popov [100-600]", E_mid9 < 600.0),
                          ("de Reus Py [100-400]", E_mid9 < 400.0)]:
            L10, L12 = float(np.sum(P10_b[target][mask])), float(np.sum(P12_b[target][mask]))
            F10, F12 = float(np.sum(P10_b["Fr-Fr"][mask])), float(np.sum(P12_b["Fr-Fr"][mask]))
            val = math.log(L12 / L10); sub = math.log(F12 / F10); mrg = sub - val
            v1 = 1.0 / L10 + 1.0 / L12
            g1 = float(np.sum(P12_b[target][mask] * gn[mask]) / L12)
            sc_sub = abs(mrg) / (5.0 * abs(g1))
            sc_z = abs(val) / (5.0 * abs(g1)) if (sub > 0 and val < 0) else 0.0
            ns = [f"{25*v1/(mrg**2 - 25*sR**2*g1**2):.2e}" if mrg**2 > 25*sR**2*g1**2 else "IMPOSS." for sR in [0.0, 0.2, 0.3, 0.5]]
            print(f"    {lbl:25s}: sigR_crit(vs Fr)={sc_sub:.3f} fm, sigR_crit(<0)={sc_z:.3f} fm | N5_ideal(sR=0,0.2,0.3,0.5)={ns}")
            if target == "U-U" and "Maltsev" in lbl: assert 0.25 < sc_sub < 0.35 and sc_z < 0.13
            if target == "U-U" and "Popov" in lbl:   assert 0.32 < sc_sub < 0.45 and 0.25 < sc_z < 0.35
            if target == "U-U" and "de Reus" in lbl: assert sc_z == 0.0

        ns_sm = [f"{N5_SM(sR):.2e}" for sR in [0.0, 0.2, 0.3, 0.5]]
        v1_p = float(np.sum((c_perp ** 2) * V1)); v2_p = float(np.sum((c_perp ** 2) * V2))
        mrg_p = float(c_perp @ ds)
        L5_perp = 25.0 * (math.sqrt(v1_p / sig1_b) + math.sqrt(v2_p / sig2_b)) ** 2 / (mrg_p ** 2) * 1e24
        v1_u = float(np.sum((Vi * ds) ** 2 * V1)) / (a_ss ** 2)
        v2_u = float(np.sum((Vi * ds) ** 2 * V2)) / (a_ss ** 2)
        L5_uncon = 25.0 * (math.sqrt(v1_u / sig1_b) + math.sqrt(v2_u / sig2_b)) ** 2 * 1e24
        p12_dr = gb_cdf(out[("mon_traj", ("rderiv", target, 17.7, 1.20))]["cdf_tot"])
        nonlin_res = float(c_perp @ np.log(p12_dr / P10_b[target])) - float(c_perp @ dln_b[target])
        print(f"    {'R_min-only SM Opt':25s}: sigR_crit(R_min only)=inf fm                 | N5_ideal(sR=0,0.2,0.3,0.5)={ns_sm}")
        print(f"    {'T_perpR (R_min-orth)':25s}: N5_ideal={25/a_perp:.2e}, L5_ideal(sR=0)={L5_uncon:.2e}, L5_ideal(T_perpR)={L5_perp:.2e} cm^-2 | dR=+0.2fm resid={nonlin_res:+.5f} ({100*abs(nonlin_res)/mrg_p:.2f}%)")
        assert abs(nonlin_res) / mrg_p < 0.05

        if target == "U-U":
            print("    U-U T_perpR weights c_k:", [f"{int(e)}:{w:+.4f}" for e, w in zip(E_mid9, c_perp)])
            t_all11 = [float(c_perp @ dln_b[s]) for s, *_ in systems]
            print("    All-11-system T_perpR(U-U) [SMOOTH, NO STEP AT Z_cr]:", [f"{s}:{v:+.4f}" for (s, *_), v in zip(systems, t_all11)])
            # Verify smooth variation across Z_cr (Fr->Ra step comparable to Rn->Fr step!)
            step_below = abs(t_all11[5] - t_all11[4])  # Rn -> Fr
            step_cross = abs(t_all11[6] - t_all11[5])  # Fr -> Ra (crosses Z_cr)
            print(f"    Smoothness check: |dT(Rn->Fr)|={step_below:.4f}, |dT(Fr->Ra across Z_cr)|={step_cross:.4f} (ratio={step_cross/step_below:.2f})")
            assert 0.7 < step_cross / step_below < 1.3

    print("\n[3C] Non-R_min Nuisance Sensitivities of T_perpR & Multi-Nuisance Woodbury Profiling (Idealized vs Realistic):")
    ipc_sh = np.exp(-0.5 * ((E_mid9 - 400.0) / 180.0) ** 2) * (E_mid9 <= 900.0)
    ipc_sh /= np.sum(ipc_sh)

    for mode in ["vs_FrFr", "same_sys_Feshbach_0.90"]:
        print(f"\n  *** BASELINE MODE: {mode} ***")
        for target in ["U-U", "U-Cm", "Cm-Cm"]:
            r10 = out[("mon_traj", ("zscan", target, 17.5, 1.0))]
            r12 = out[("mon_traj", ("zscan", target, 17.5, 1.20))]
            p10, p12 = P10_b[target], P12_b[target]
            gR = gR12_b[target]
            p12_Ep = np.maximum(np.diff(np.interp(bins9 + 5.0, Ef, r12["cdf_tot"])), 1e-18)
            p12_Em = np.maximum(np.diff(np.interp(bins9 - 5.0, Ef, r12["cdf_tot"])), 1e-18)
            g_E = np.log(p12_Ep / p12_Em) / 10.0  # per keV

            if mode == "vs_FrFr":
                p10_ref, p12_ref = P10_b["Fr-Fr"], P12_b["Fr-Fr"]
            else:
                d10 = out[("fesh_dyn", ("dyn175", target, 1.0, 0.90))]
                d12 = out[("fesh_dyn", ("dyn175", target, 1.20, 0.90))]
                p10_ref, p12_ref = gb_cdf(d10["cdf_tot"]), gb_cdf(d12["cdf_tot"])

            ds = np.log(p12_ref / p10_ref) - np.log(p12 / p10)
            Vd = 1.0 / p10 + 1.0 / p12
            Vi = 1.0 / Vd
            c_p = Vi * (ds - (float(ds @ (Vi * gR)) / float(gR @ (Vi * gR))) * gR)
            c_p /= np.sum(np.abs(c_p))
            mrg = float(c_p @ ds)
            sn = abs(float(c_p @ g_norm))
            st = abs(float(c_p @ g_tilt))
            se = abs(float(c_p @ g_E))
            dnorm_kill = 100.0 * mrg / sn
            dtilt_kill = 100.0 * mrg / st
            dE_kill = mrg / se
            print(f"\n    Target {target} ({mode}): margin={mrg:.5f}, sum(c)={float(c_p@g_norm):+.4f}")
            print(f"      T_perpR 100%-margin-kill: d_norm={dnorm_kill:.2f}%, d_tilt={dtilt_kill:.2f}%/500keV, d_E={dE_kill:.1f} keV")
            print(f"      T_perpR 5-sigma ceilings: sig_norm={dnorm_kill/5:.2f}%, sig_tilt={dtilt_kill/5:.2f}%/500keV, sig_E={dE_kill/5:.1f} keV")
            if mode == "vs_FrFr" and target == "U-U":
                assert 8.8 < dnorm_kill < 9.8  # verifies reviewer's ~9% relative normalization collapse!

            def run_wb(sR, sN, sT, sE, eps_det=1.0, P_ipc=0.0):
                if P_ipc > 0.0:
                    p10e, p12e = p10 + P_ipc * ipc_sh, p12 + P_ipc * ipc_sh
                    Vde = (1.0 / p10e + 1.0 / p12e) / eps_det
                    if mode == "vs_FrFr":
                        dse = np.log(p12_ref / p10_ref) - np.log(p12e / p10e)
                    else:
                        r10e, r12e = p10_ref + P_ipc * ipc_sh, p12_ref + P_ipc * ipc_sh
                        dse = np.log(r12e / r10e) - np.log(p12e / p10e)
                else:
                    Vde = Vd / eps_det
                    dse = ds
                cols, sigs = [], []
                for g, s in [(gR, sR), (g_norm, sN), (g_tilt, sT), (g_E, sE)]:
                    if s > 0.0:
                        cols.append(g); sigs.append(s)
                G = np.column_stack(cols) if cols else None
                n5 = solve_N5_woodbury(dse, Vde, G, sigs)
                L5_eq = n5 * (1.0 / sig1_b + 1.0 / sig2_b) * 1e24
                return n5, L5_eq

            cfgs = [
                ("Ideal (all sig=0, eps=1, no BG)",             (0.0, 0.00, 0.00, 0.0, 1.0, 0.0)),
                ("sR=0.2 fm only (eps=1, no BG)",               (0.2, 0.00, 0.00, 0.0, 1.0, 0.0)),
                ("sR=0.2, sN=1% (eps=1, no BG)",                (0.2, 0.01, 0.00, 0.0, 1.0, 0.0)),
                ("sR=0.2, sN=2% (eps=1, no BG)",                (0.2, 0.02, 0.00, 0.0, 1.0, 0.0)),
                ("sR=0.2, sN=5% (eps=1, no BG)",                (0.2, 0.05, 0.00, 0.0, 1.0, 0.0)),
                ("sR=0.2, sN=inf (shape-only, eps=1)",          (0.2, math.inf, 0.0, 0.0, 1.0, 0.0)),
                ("Tight 4-sys (0.2,1%,2%,5keV; eps=1, no BG)",  (0.2, 0.01, 0.02, 5.0, 1.0, 0.0)),
                ("REALISTIC (eps=10%, IPC=5e-4, tight 4-sys)",  (0.2, 0.01, 0.02, 5.0, 0.10, 5e-4)),
            ]
            for lbl, args in cfgs:
                n5, L5 = run_wb(*args)
                print(f"      {lbl:45s}: N_5sig={n5:.2e}, L_5sig(eq-N)={L5:.2e} cm^-2")

    print("\n[3D] Identical-Ion Rutherford Symmetrization (238U+238U, R_min=17.5 fm):")
    for eta in [1.02, 1.05, 1.10, 1.20, 1.20710678, 1.30]:
        sh = 1.0 / (2.0 * eta - 1.0)
        ch = math.sqrt(max(0.0, 1.0 - sh * sh))
        th = 2.0 * math.degrees(math.asin(sh))
        dsig = ((17.5 / (4.0 * eta)) ** 2) * ((2.0 * eta - 1.0) ** 4) * 1e-2
        sig_mir_rat = (sh / ch) ** 4
        R_mir = (17.5 / (2.0 * eta)) * (1.0 + 1.0 / ch)
        print(f"  eta={eta:.4f} (theta_cm={th:6.2f} deg): dsig/dOm={dsig:.3f} b/sr, mirror R_min'={R_mir:5.1f} fm, sig_mir/sig={sig_mir_rat:7.2f}")

    # ========================================================================
    # MODULE 4: INTERMEDIATE CHARGE-STATE LADDER
    # ========================================================================
    print("\n" + "=" * 78)
    print("MODULE 4: INTERMEDIATE CHARGE-STATE LADDER (Bare -> 1s^1 -> 1s^2 -> F=1 -> F=3)")
    print("=" * 78)

    print("\n[4A] Static Exact-HF Screening Shifts on R_cr(1s) & Bare R_cr(2p1/2):")
    for name, Z1, A1, Z2, A2 in [("U-U", 92, 238, 92, 238), ("U-Cm", 92, 238, 96, 248), ("Cm-Cm", 96, 248, 96, 248)]:
        Rcr_b = static_info[name][0]
        Rcr_hf, dE_hf = find_Rcr_1s_hf(sm_loc, Z1, A1, Z2, A2, Rcr_b)
        print(f"  {name:6s}: bare R_cr(1s)={Rcr_b:.2f} fm -> exact-HF 1s^1/1s^2 R_cr={Rcr_hf:.2f} fm (shift={Rcr_hf-Rcr_b:+.2f} fm, dE_HF={dE_hf:+.2f} keV)")
        assert -1.5 < (Rcr_hf - Rcr_b) < -0.7
    for name, Z, A in [("Cm-Cm", 96, 248), ("Cf-Cf", 98, 251)]:
        Rcr_2p, _ = find_Rcr_monopole(sp_loc, Z, A, Z, A)
        print(f"  {name:6s}: bare R_cr(2p1/2) = {Rcr_2p:.2f} fm")

    print("\n[4B] Dynamical Charge-State Ladder at R_min = 17.5 fm (eta: 1.0 -> 1.2):")
    for name, Z1, A1, Z2, A2 in [("U-U", 92, 238, 92, 238), ("U-Cm", 92, 238, 96, 248), ("Cm-Cm", 96, 248, 96, 248)]:
        r_b10 = out[("mon_traj", ("zscan", name, 17.5, 1.0))]
        r_b12 = out[("mon_traj", ("zscan", name, 17.5, 1.20))]
        Lb = (np.interp(600, Ef, r_b12["cdf_tot"]) - np.interp(100, Ef, r_b12["cdf_tot"])) / (np.interp(600, Ef, r_b10["cdf_tot"]) - np.interp(100, Ef, r_b10["cdf_tot"]))
        print(f"\n  System: {name}")
        print(f"    Bare F=0          : P(1.0)={r_b10['P_tot']:.4e}, P12/P10={r_b12['P_tot']/r_b10['P_tot']:.4f}, L[100-600](12/10)={Lb:.4f}")
        for scr, tag in [(False, "1s^1 (no-scr)"), (True, "1s^1 (exact HF)")]:
            r10 = out[("charge_1s1", name, Z1, A1, Z2, A2, 1.0, scr)]
            r12 = out[("charge_1s1", name, Z1, A1, Z2, A2, 1.20, scr)]
            L_r = (np.interp(600, Ef, r12["cdf_tot"]) - np.interp(100, Ef, r12["cdf_tot"])) / (np.interp(600, Ef, r10["cdf_tot"]) - np.interp(100, Ef, r10["cdf_tot"]))
            py4 = np.interp(400, Ef, r12["cdf_tot"]) / np.interp(400, Ef, r10["cdf_tot"])
            print(f"    {tag:18s}: P(1.0)={r10['P_tot']:.4e} ({100*r10['P_tot']/r_b10['P_tot']:4.1f}% bare), "
                  f"P12/P10={r12['P_tot']/r10['P_tot']:.4f}, L[100-600]={L_r:.4f}, Py400={py4:.4f}")
            if scr:
                assert 0.50 < r10["P_tot"] / r_b10["P_tot"] < 0.58 and L_r < 0.97
        for scr in ([False, True] if name == "Cm-Cm" else [True]):
            r10 = out[("charge_1s2", name, Z1, A1, Z2, A2, 1.0, scr)]
            r12 = out[("charge_1s2", name, Z1, A1, Z2, A2, 1.20, scr)]
            py4 = np.interp(400, Ef, r12["cdf_tot"]) / np.interp(400, Ef, r10["cdf_tot"])
            tag = "1s^2 (He-like scr)" if scr else "1s^2 (He no-scr)"
            print(f"    {tag:18s}: P(1.0)={r10['P_tot']:.4e}, P12/P10={r12['P_tot']/r10['P_tot']:.4f}, P_p1(12/10)={r12['P_p1']/r10['P_p1']:.4f}, Py400={py4:.4f}")
            if scr:
                assert r12["P_tot"] / r10["P_tot"] > 1.30 and py4 > 1.08
        for Fn in [1, 3]:
            r10 = out[("charge_f", name, Z1, A1, Z2, A2, 1.0, Fn)]
            r12 = out[("charge_f", name, Z1, A1, Z2, A2, 1.20, Fn)]
            print(f"    F={Fn} ({4*Fn:2d}e scr)    : P(1.0)={r10['P_tot']:.4e}, P12/P10={r12['P_tot']/r10['P_tot']:.4f}")

    # ========================================================================
    # MODULE 5: DYNAMICAL UEHLING-ONLY VP ESTIMATE & NUCLEAR STRUCTURE
    # ========================================================================
    print("\n" + "=" * 78)
    print("MODULE 5: DYNAMICAL UEHLING-ONLY VP ESTIMATE (NO WK/SE) & NUCLEAR STRUCTURE")
    print("=" * 78)

    print("\n[5A] Static Uehling-Only VP Shift on R_cr (omitting opposing Wichmann-Kroll & Re(SE)):")
    for name, Z1, A1, Z2, A2 in [("U-U", 92, 238, 92, 238), ("U-Cm", 92, 238, 96, 248), ("Cm-Cm", 96, 248, 96, 248)]:
        Rcr_b = static_info[name][0]
        Rcr_u, _ = find_Rcr_monopole(sm_loc, Z1, A1, Z2, A2, include_uehling=True)
        print(f"  {name:6s}: R_cr(bare)={Rcr_b:.2f} fm -> R_cr(+Ue only)={Rcr_u:.2f} fm (shift={Rcr_u-Rcr_b:+.2f} fm)")
        assert 0.45 < (Rcr_u - Rcr_b) < 0.65

    print("\n[5B] Dynamical Equal-R_min TDDE With Time-Dependent Extended-Nucleus Uehling-Only VP (R_min=17.5 fm):")
    for name in ["U-U", "Cm-Cm"]:
        r0 = [out[("mon_traj", ("zscan", name, 17.5, e))] for e in [1.0, 1.05, 1.10, 1.20]]
        ru = [out[("mon_traj", ("uehling", name, e))] for e in [1.0, 1.05, 1.10, 1.20]]
        dln0 = (-3 * math.log(r0[0]["P_tot"]) + 4 * math.log(r0[1]["P_tot"]) - math.log(r0[2]["P_tot"])) / 0.10
        dlnu = (-3 * math.log(ru[0]["P_tot"]) + 4 * math.log(ru[1]["P_tot"]) - math.log(ru[2]["P_tot"])) / 0.10
        dp_pct = 100.0 * (ru[0]["P_tot"] - r0[0]["P_tot"]) / r0[0]["P_tot"]
        print(f"  {name:6s}: P(1.0) {r0[0]['P_tot']:.5e} -> {ru[0]['P_tot']:.5e} ({dp_pct:+.2f}%) | "
              f"P12/P10: {r0[3]['P_tot']/r0[0]['P_tot']:.5f} -> {ru[3]['P_tot']/ru[0]['P_tot']:.5f} | "
              f"dlnP/deta: {dln0:+.4f} -> {dlnu:+.4f} (shift={dlnu-dln0:+.4f})")
        assert 5.5 < dp_pct < 8.5 and (dlnu - dln0) < -0.015
        if name == "U-U":
            assert dln0 > 0.0 and dlnu < 0.0

    print("\n[5C] Nuclear Finite-Size & 238U Quadrupole Deformation (beta_2 = 0.286) Geometry:")
    r_std10 = out[("mon_traj", ("zscan", "U-U", 17.5, 1.0))]
    r_std12 = out[("mon_traj", ("zscan", "U-U", 17.5, 1.20))]
    r_rms10 = out[("mon_traj", ("nuc_rms_U", 1.0))]; r_rms12 = out[("mon_traj", ("nuc_rms_U", 1.20))]
    r_p10_10 = out[("mon_traj", ("nuc_p10_U", 1.0))]; r_p10_12 = out[("mon_traj", ("nuc_p10_U", 1.20))]
    print(f"  Uniform 1.2 A^(1/3) (7.438 fm): P(1.0)={r_std10['P_tot']:.5e}, P12/P10={r_std12['P_tot']/r_std10['P_tot']:.5f}")
    print(f"  R_rms-matched       (7.561 fm): P(1.0)={r_rms10['P_tot']:.5e} ({100*(r_rms10['P_tot']-r_std10['P_tot'])/r_std10['P_tot']:+.2f}%), P12/P10={r_rms12['P_tot']/r_rms10['P_tot']:.5f}")
    print(f"  Rn + 0.10 fm        (7.538 fm): P(1.0)={r_p10_10['P_tot']:.5e} ({100*(r_p10_10['P_tot']-r_std10['P_tot'])/r_std10['P_tot']:+.2f}%), P12/P10={r_p10_12['P_tot']/r_p10_10['P_tot']:.5f}")
    R0_U = rn_uniform_fm(238); c20 = math.sqrt(5.0 / (16.0 * math.pi)); beta2 = 0.286
    R_pole = R0_U * (1.0 + 2.0 * c20 * beta2); R_eq = R0_U * (1.0 - c20 * beta2)
    print(f"  238U (beta_2=0.286): R_pole={R_pole:.3f} fm, R_eq={R_eq:.3f} fm | "
          f"2R contact: tip-tip={2*R_pole:.2f} fm, belly-belly={2*R_eq:.2f} fm | "
          f"2R+2fm nuclear-touch: tip-tip={2*R_pole+2:.2f} fm, belly-belly={2*R_eq+2:.2f} fm")

    print("\n" + "=" * 78)
    print(f"ALL BENCHMARK AND REVISED RESULT ASSERTIONS PASSED! Total runtime: {time.time() - t_all:.1f}s")
    print("=" * 78)


if __name__ == "__main__":
    main()
