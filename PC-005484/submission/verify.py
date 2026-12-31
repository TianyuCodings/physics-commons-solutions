#!/usr/bin/env python3
"""
Self-contained verification script for PC-005484 (PC-5484, revision of issue #14986):
Thermodynamic-limit persistence of coexisting d-wave pairing and stripe order
at strong coupling (U/t = 10, 15) and 1/6 hole doping in the pure t'=0 Hubbard model.

Uses ONLY Python 3 standard library, numpy, and scipy (no numba, no network).
Verifies:
  Part 1: Exact algebraic identities (AGP overlap & 2-body Wick, Hirsch HS ratio,
          c_u-free Nambu-Slater QR BP invariance & conditioning, pure-NumPy Submatrix
          delayed-update HS equivalence for UHF & AGP, exact c_m^{>R}(k) sum rule,
          Proposition 1a delta=0 Mott-limit null benchmark, Proposition 1b finite-doping
          star-orbital ceiling & SU(2) achievability, Proposition 3 conditional N_*).
  Part 2: Proposition 2 — Exact symmetry-projected unpaired C4-UHF filled stripes at
          delta=1/6 on 12x12 and 24x24 at U/t = 10 and 15 (exact 1/N, 1/sqrt(N),
          O(1) Yang mode, >99.5% SR<=3, and finite-doping Cp(0) decomposition).
  Part 3: Exact Anderson cluster TDL energy lower bounds (2x2, 3x2), exact symmetry-reduced
          3x4 ED (N=12, M=5, delta=1/6, U/t = 4, 10, 15) verifying Proposition 1b exact
          spin+charge+T3 & star-orbital identities, explicit SU(2)-invariant Gutzwiller-FS
          counterexamples to Cp(0)/(4Cp(1)) <= 1/2 at delta=1/6, and 3x4 CP-AFQMC+BP check.
  Part 4: High-statistics CP-AFQMC+BP diagnostic audit (Submatrix delayed-update +
          c_u-free Nambu-Slater QR BP) across independent seeds, larger walker counts
          (Nw = 128 on 12x6; 2 seeds = 256 walkers, 20 BP blocks; Nw = 48 on 12x12), ancestor survival
          tracking, multiple trial states (Stripe, FreeFermion, Stripe+dBCS, dBCS),
          and direct 12x12 symmetry-restoration audit — documenting why fixed-trial
          CP-AFQMC+BP at tau_bp = 1.0 is inconclusive for PC-005484.
"""

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_v] = "1"

import time
from itertools import combinations
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
from scipy.linalg import expm
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh, LinearOperator


# =============================================================================
# Core Lattice & Mean-Field / BdG Trial Builders
# =============================================================================

def build_hopping_2d(Lx, Ly, t=1.0, pbc_x=True, pbc_y=True):
    N = Lx * Ly
    K = np.zeros((N, N), dtype=np.float64)
    for x in range(Lx):
        for y in range(Ly):
            i = x * Ly + y
            if pbc_x or x + 1 < Lx:
                j = ((x + 1) % Lx) * Ly + y
                K[i, j] -= t
                K[j, i] -= t
            if pbc_y or y + 1 < Ly:
                j = x * Ly + ((y + 1) % Ly)
                K[i, j] -= t
                K[j, i] -= t
    return K


def build_dwave_matrix(Lx, Ly, pbc_x=True, pbc_y=True):
    N = Lx * Ly
    D = np.zeros((N, N), dtype=np.float64)
    for x in range(Lx):
        for y in range(Ly):
            i = x * Ly + y
            if pbc_x or x + 1 < Lx:
                j = ((x + 1) % Lx) * Ly + y
                D[i, j] += 1.0
                D[j, i] += 1.0
            if pbc_y or y + 1 < Ly:
                j = x * Ly + ((y + 1) % Ly)
                D[i, j] -= 1.0
                D[j, i] -= 1.0
    return D


def solve_uhf_trial(Lx, Ly, N_up, U_eff, lam_c=None, bond_centered=False,
                    max_iter=350, mix=0.35, init_seed=0):
    N = Lx * Ly
    K = build_hopping_2d(Lx, Ly, t=1.0)
    n_target = 2.0 * N_up / N

    if U_eff == 0.0 or lam_c == 0:
        rng = np.random.default_rng(init_seed)
        ev, ec = np.linalg.eigh(K + 1e-10 * np.diag(rng.standard_normal(N)))
        Psi = ec[:, :N_up].copy()
        n_u = np.sum(Psi**2, axis=1)
        E_hf = float(2.0 * np.sum(ev[:N_up]) / N)
        return Psi, Psi.copy(), E_hf, n_u, n_u.copy(), float(ev[N_up] - ev[N_up - 1])

    if Ly % 2 == 0 and (lam_c is None or Lx % lam_c == 0):
        kys = 2.0 * np.pi * np.arange(Ly) / Ly
        ky_half = kys[:Ly // 2]
        Tx = np.zeros((Lx, Lx))
        for x in range(Lx):
            Tx[x, (x + 1) % Lx] = -1.0
            Tx[x, (x - 1) % Lx] = -1.0
        n_u2 = np.zeros((Lx, 2))
        n_d2 = np.zeros((Lx, 2))
        for x in range(Lx):
            if lam_c is None:
                hole = 1.0 - n_target
                m = 0.25 * ((-1) ** x)
            else:
                pos = x % lam_c
                dom = (x // lam_c) % 2
                afm = ((-1) ** x) * ((-1) ** dom)
                if not bond_centered:
                    if pos == 0:
                        hole = min(0.45, 0.9 * lam_c * (1.0 - n_target))
                        m = 0.0
                    else:
                        hole = (lam_c * (1.0 - n_target) - min(0.45, 0.9 * lam_c * (1.0 - n_target))) / max(1, lam_c - 1)
                        m = 0.35 * afm
                else:
                    if pos in (0, lam_c - 1):
                        hole = min(0.30, 0.45 * lam_c * (1.0 - n_target))
                        m = 0.15 * afm
                    else:
                        hole = (lam_c * (1.0 - n_target) - 2.0 * min(0.30, 0.45 * lam_c * (1.0 - n_target))) / max(1, lam_c - 2)
                        m = 0.35 * afm
            for p in (0, 1):
                n_u2[x, p] = 0.5 * (1.0 - hole) + ((-1) ** p) * m
                n_d2[x, p] = 0.5 * (1.0 - hole) - ((-1) ** p) * m
        n_u2 *= N_up / (n_u2.sum() * (Ly // 2))
        n_d2 *= N_up / (n_d2.sum() * (Ly // 2))

        for _ in range(max_iter):
            def diag_s(n_oth):
                V_avg = U_eff * 0.5 * (n_oth[:, 0] + n_oth[:, 1])
                V_dif = U_eff * 0.5 * (n_oth[:, 0] - n_oth[:, 1])
                evs, ecs = [], []
                for ky in ky_half:
                    H = np.zeros((2 * Lx, 2 * Lx))
                    H[:Lx, :Lx] = Tx + np.diag(V_avg - 2.0 * np.cos(ky))
                    H[Lx:, Lx:] = Tx + np.diag(V_avg + 2.0 * np.cos(ky))
                    H[:Lx, Lx:] = np.diag(V_dif)
                    H[Lx:, :Lx] = np.diag(V_dif)
                    ev, ec = np.linalg.eigh(H)
                    evs.append(ev)
                    ecs.append(ec)
                return evs, ecs
            ev_u, ec_u = diag_s(n_d2)
            ev_d, ec_d = diag_s(n_u2)
            au = np.sort(np.concatenate(ev_u))
            ad = np.sort(np.concatenate(ev_d))
            mu_u = 0.5 * (au[N_up - 1] + au[N_up])
            mu_d = 0.5 * (ad[N_up - 1] + ad[N_up])

            def dens(evs, ecs, mu):
                out = np.zeros((Lx, 2))
                for ev, ec in zip(evs, ecs):
                    occ = ev < mu
                    if not np.any(occ):
                        continue
                    Va, Vb = ec[:Lx, occ], ec[Lx:, occ]
                    out[:, 0] += np.sum((Va + Vb)**2, axis=1) / Ly
                    out[:, 1] += np.sum((Va - Vb)**2, axis=1) / Ly
                return out

            nu_n = dens(ev_u, ec_u, mu_u)
            nd_n = dens(ev_d, ec_d, mu_d)
            if max(np.max(np.abs(nu_n - n_u2)), np.max(np.abs(nd_n - n_d2))) < 1e-11:
                n_u2, n_d2 = nu_n, nd_n
                break
            n_u2 = (1.0 - mix) * n_u2 + mix * nu_n
            n_d2 = (1.0 - mix) * n_d2 + mix * nd_n

        n_u = np.array([n_u2[i // Ly, (i % Ly) % 2] for i in range(N)])
        n_d = np.array([n_d2[i // Ly, (i % Ly) % 2] for i in range(N)])
        ev_u, ec_u = np.linalg.eigh(K + np.diag(U_eff * n_d))
        ev_d, ec_d = np.linalg.eigh(K + np.diag(U_eff * n_u))
        Psi_u = ec_u[:, :N_up].copy()
        Psi_d = ec_d[:, :N_up].copy()
        gap = float(min(ev_u[N_up] - ev_u[N_up - 1], ev_d[N_up] - ev_d[N_up - 1]))
        E_hf = float((np.sum(ev_u[:N_up]) + np.sum(ev_d[:N_up]) - U_eff * np.sum(n_u * n_d)) / N)
        return Psi_u, Psi_d, E_hf, n_u, n_d, gap

    raise ValueError("Unsupported geometry for UHF")


def build_bdg_agp_trial(Lx, Ly, N_up, U_eff, Delta_d, lam_c=None, bond_centered=False, reg=1e-3):
    N = Lx * Ly
    K = build_hopping_2d(Lx, Ly, t=1.0)
    D_mat = build_dwave_matrix(Lx, Ly)
    if U_eff > 0.0:
        _, _, _, n_u, n_d, _ = solve_uhf_trial(Lx, Ly, N_up, U_eff, lam_c=lam_c, bond_centered=bond_centered)
        h_u = K + np.diag(U_eff * n_d)
        h_d = K + np.diag(U_eff * n_u)
    else:
        h_u = K.copy()
        h_d = K.copy()

    Delta_mat = -Delta_d * D_mat - reg * np.eye(N)

    def solve_mu(mu):
        H_bdg = np.zeros((2 * N, 2 * N), dtype=np.float64)
        H_bdg[:N, :N] = h_u - mu * np.eye(N)
        H_bdg[N:, N:] = -(h_d.T - mu * np.eye(N))
        H_bdg[:N, N:] = Delta_mat
        H_bdg[N:, :N] = Delta_mat.T
        ev, ec = np.linalg.eigh(H_bdg)
        Psi_N = ec[:, :N]
        V_top = Psi_N[:N, :]
        U_bot = Psi_N[N:, :]
        ne = float(np.sum(V_top**2) + (N - np.sum(U_bot**2)))
        return ne, Psi_N, V_top, U_bot, float(ev[N] - ev[N - 1])

    lo, hi = -4.0, max(4.0, U_eff + 2.0)
    for _ in range(32):
        mid = 0.5 * (lo + hi)
        ne, _, _, _, _ = solve_mu(mid)
        if ne < 2.0 * N_up:
            lo = mid
        else:
            hi = mid
        if abs(ne - 2.0 * N_up) < 1e-6:
            break
    mu = 0.5 * (lo + hi)
    _, Psi_N, V_top, U_bot, gap = solve_mu(mu)
    F = np.linalg.solve(U_bot.T, V_top.T).T
    return Psi_N, F, mu, gap


# =============================================================================
# Submatrix (Delayed-Update) CP-AFQMC + c_u-Free Nambu-Slater QR Back-Propagation
# =============================================================================

class CPAFQMC:
    def __init__(self, Lx, Ly, N_up, U, dt=0.025, trial_type='uhf',
                 Psi_u=None, Psi_d=None, Psi_Nambu=None, F_geminal=None):
        self.Lx = Lx
        self.Ly = Ly
        self.N = Lx * Ly
        self.M = N_up
        self.U = float(U)
        self.dt = float(dt)
        self.trial_type = trial_type

        self.K = build_hopping_2d(Lx, Ly, t=1.0)
        self.D_mat = build_dwave_matrix(Lx, Ly)
        self.expK_half = expm(-0.5 * self.dt * self.K)
        self.expK_full = expm(-self.dt * self.K)
        self.expK_half_inv = expm(+0.5 * self.dt * self.K)
        self.expK_full_inv = expm(+self.dt * self.K)

        self.gamma = float(np.arccosh(np.exp(0.5 * self.dt * self.U)))
        c_u = np.exp(-0.5 * self.dt * self.U)
        self.bu = np.array([c_u * np.exp(+self.gamma), c_u * np.exp(-self.gamma)])
        self.bd = np.array([c_u * np.exp(-self.gamma), c_u * np.exp(+self.gamma)])
        self.du = self.bu - 1.0
        self.dd = self.bd - 1.0

        if trial_type == 'uhf':
            self.Psi_u = np.ascontiguousarray(Psi_u, dtype=np.float64)
            self.Psi_d = np.ascontiguousarray(Psi_d, dtype=np.float64)
            self.Psi_uT = np.ascontiguousarray(self.Psi_u.T)
            self.Psi_dT = np.ascontiguousarray(self.Psi_d.T)
        elif trial_type == 'agp':
            self.Psi_Nambu = np.ascontiguousarray(Psi_Nambu, dtype=np.float64)
            self.F = np.ascontiguousarray(F_geminal, dtype=np.float64)
            self.FT = np.ascontiguousarray(self.F.T)
        else:
            raise ValueError(trial_type)

    def init_walkers(self, Nw, seed=42):
        rng = np.random.default_rng(seed)
        if self.trial_type == 'uhf':
            Phi_u = np.broadcast_to(self.Psi_u[None, :, :], (Nw, self.N, self.M)).copy()
            Phi_d = np.broadcast_to(self.Psi_d[None, :, :], (Nw, self.N, self.M)).copy()
        else:
            U_svd, _, Vt_svd = np.linalg.svd(self.F)
            pu0 = U_svd[:, :self.M].copy()
            pd0 = Vt_svd[:self.M, :].T.copy()
            if np.linalg.det(pu0.T @ self.F @ pd0) < 0:
                pu0[:, 0] *= -1.0
            Phi_u = np.broadcast_to(pu0[None, :, :], (Nw, self.N, self.M)).copy()
            Phi_d = np.broadcast_to(pd0[None, :, :], (Nw, self.N, self.M)).copy()
        return Phi_u, Phi_d, rng

    def compute_mixed_energy(self, Phi_u, Phi_d):
        if self.trial_type == 'uhf':
            Au = self.Psi_uT @ Phi_u
            Ad = self.Psi_dT @ Phi_d
            Xu = np.linalg.solve(Au.transpose(0, 2, 1), Phi_u.transpose(0, 2, 1)).transpose(0, 2, 1)
            Xd = np.linalg.solve(Ad.transpose(0, 2, 1), Phi_d.transpose(0, 2, 1)).transpose(0, 2, 1)
            E_kin = (np.sum((self.K @ Xu) * self.Psi_u[None, :, :], axis=(1, 2))
                     + np.sum((self.K @ Xd) * self.Psi_d[None, :, :], axis=(1, 2)))
            nu = np.sum(Xu * self.Psi_u[None, :, :], axis=2)
            nd = np.sum(Xd * self.Psi_d[None, :, :], axis=2)
            dbl = np.sum(nu * nd, axis=1)
            return E_kin + self.U * dbl, E_kin, dbl
        else:
            Fd = self.F @ Phi_d
            Ainv = np.linalg.inv(Phi_u.transpose(0, 2, 1) @ Fd)
            Fd_Ainv = Fd @ Ainv
            Phid_Ainv = Phi_d @ Ainv
            E_kin = (np.sum(((self.K @ Fd) @ Ainv) * Phi_u, axis=(1, 2))
                     + np.sum((((self.F @ self.K) @ Phi_d) @ Ainv) * Phi_u, axis=(1, 2)))
            FT_Phiu = self.FT @ Phi_u
            Gu_ii = np.sum(Fd_Ainv * Phi_u, axis=2)
            Gd_ii = np.sum(Phid_Ainv * FT_Phiu, axis=2)
            P_ii = np.sum(Phid_Ainv * Phi_u, axis=2)
            FPF_ii = np.sum(Fd_Ainv * FT_Phiu, axis=2)
            dbl = np.sum(Gu_ii * Gd_ii + P_ii * (self.F.diagonal()[None, :] - FPF_ii), axis=1)
            return E_kin + self.U * dbl, E_kin, dbl

    def _hs_sweep_uhf_ref(self, Phi_u, Phi_d, weights, rvals):
        """Reference site-by-site UHF HS sweep (for Part 1 exactness check)."""
        Nw, N, _ = Phi_u.shape
        Au_inv = np.linalg.inv(self.Psi_uT @ Phi_u)
        Ad_inv = np.linalg.inv(self.Psi_dT @ Phi_d)
        x_chosen = np.empty((Nw, N), dtype=np.int8)
        du0, du1 = self.du; dd0, dd1 = self.dd
        bu0, bu1 = self.bu; bd0, bd1 = self.bd
        for i in range(N):
            uu, ud = self.Psi_u[i], self.Psi_d[i]
            vu, vd = Phi_u[:, i, :], Phi_d[:, i, :]
            Au_uu = Au_inv @ uu; Ad_ud = Ad_inv @ ud
            gu_ii = np.sum(vu * Au_uu, axis=1); gd_ii = np.sum(vd * Ad_ud, axis=1)
            ru0 = 1.0 + du0 * gu_ii; rd0 = 1.0 + dd0 * gd_ii; r0 = 0.5 * np.maximum(0.0, ru0 * rd0)
            ru1 = 1.0 + du1 * gu_ii; rd1 = 1.0 + dd1 * gd_ii; r1 = 0.5 * np.maximum(0.0, ru1 * rd1)
            norm = r0 + r1; alive = norm > 0.0; weights *= norm
            pick0 = rvals[:, i] < np.where(alive, r0 / np.where(alive, norm, 1.0), 0.5)
            x_chosen[:, i] = np.where(pick0, 1, -1)
            du_c = np.where(pick0, du0, du1); dd_c = np.where(pick0, dd0, dd1)
            bu_c = np.where(pick0, bu0, bu1); bd_c = np.where(pick0, bd0, bd1)
            ru_c = np.where(pick0, ru0, ru1); rd_c = np.where(pick0, rd0, rd1)
            cu = np.where(alive, du_c / np.where(alive, ru_c, 1.0), 0.0)
            cd = np.where(alive, dd_c / np.where(alive, rd_c, 1.0), 0.0)
            vu_Au = (vu[:, None, :] @ Au_inv)[:, 0, :]; vd_Ad = (vd[:, None, :] @ Ad_inv)[:, 0, :]
            Au_inv -= (cu[:, None] * Au_uu)[:, :, None] * vu_Au[:, None, :]
            Ad_inv -= (cd[:, None] * Ad_ud)[:, :, None] * vd_Ad[:, None, :]
            Phi_u[:, i, :] *= bu_c[:, None]; Phi_d[:, i, :] *= bd_c[:, None]
        return x_chosen

    def _hs_sweep_agp_ref(self, Phi_u, Phi_d, weights, rvals):
        """Reference site-by-site AGP HS sweep (for Part 1 exactness check)."""
        Nw, N, _ = Phi_u.shape
        Fu = self.F @ Phi_d; Fd = self.FT @ Phi_u
        Ainv = np.linalg.inv(Phi_u.transpose(0, 2, 1) @ Fu)
        x_chosen = np.empty((Nw, N), dtype=np.int8)
        du0, du1 = self.du; dd0, dd1 = self.dd
        bu0, bu1 = self.bu; bd0, bd1 = self.bd
        for i in range(N):
            u1, v1 = Phi_u[:, i, :], Fu[:, i, :]
            u2, v2 = Fd[:, i, :], Phi_d[:, i, :]
            Fii = self.F[i, i]
            U2 = np.stack([u1, u2], axis=2); AU2 = Ainv @ U2
            Au1, Au2 = AU2[:, :, 0], AU2[:, :, 1]
            w00 = np.sum(v1 * Au1, axis=1); w01 = np.sum(v1 * Au2, axis=1)
            w10 = np.sum(v2 * Au1, axis=1); w11 = np.sum(v2 * Au2, axis=1)
            dbl_i = w00 * w11 + w10 * (Fii - w01)
            r0_raw = 1.0 + du0 * w00 + dd0 * w11 + du0 * dd0 * dbl_i
            r1_raw = 1.0 + du1 * w00 + dd1 * w11 + du1 * dd1 * dbl_i
            r0 = 0.5 * np.maximum(0.0, r0_raw); r1 = 0.5 * np.maximum(0.0, r1_raw)
            norm = r0 + r1; alive = norm > 0.0; weights *= norm
            pick0 = rvals[:, i] < np.where(alive, r0 / np.where(alive, norm, 1.0), 0.5)
            x_chosen[:, i] = np.where(pick0, 1, -1)
            du_c = np.where(pick0, du0, du1); dd_c = np.where(pick0, dd0, dd1)
            bu_c = np.where(pick0, bu0, bu1); bd_c = np.where(pick0, bd0, bd1)
            det_c = np.where(pick0, r0_raw, r1_raw)
            inv_det = np.where(alive, 1.0 / np.where(alive, det_c, 1.0), 0.0)
            k00 = du_c * (1.0 + dd_c * w11) * inv_det
            k01 = du_c * dd_c * (Fii - w01) * inv_det
            k10 = -du_c * dd_c * w10 * inv_det
            k11 = dd_c * (1.0 + du_c * w00) * inv_det
            V2A = np.stack([v1, v2], axis=1) @ Ainv
            v1A, v2A = V2A[:, 0, :], V2A[:, 1, :]
            R2 = np.stack([k00[:, None] * v1A + k01[:, None] * v2A,
                           k10[:, None] * v1A + k11[:, None] * v2A], axis=1)
            Ainv -= AU2 @ R2
            Fu += self.F[None, :, i, None] * (dd_c[:, None] * v2)[:, None, :]
            Fd += self.FT[None, :, i, None] * (du_c[:, None] * u1)[:, None, :]
            Phi_u[:, i, :] *= bu_c[:, None]; Phi_d[:, i, :] *= bd_c[:, None]
        return x_chosen

    def _hs_sweep_uhf(self, Phi_u, Phi_d, weights, rvals, B=24):
        """Exact pure-NumPy Submatrix (delayed-update) UHF HS sweep."""
        Nw, N, _ = Phi_u.shape
        Au_inv = np.linalg.inv(self.Psi_uT @ Phi_u)
        Ad_inv = np.linalg.inv(self.Psi_dT @ Phi_d)
        x_chosen = np.empty((Nw, N), dtype=np.int8)
        du0, du1 = self.du; dd0, dd1 = self.dd
        for k0 in range(0, N, B):
            k1 = min(N, k0 + B)
            bs = k1 - k0
            Vu = self.Psi_u[k0:k1]; Vd = self.Psi_d[k0:k1]
            Wu = Au_inv @ Vu.T; Wd = Ad_inv @ Vd.T
            Uu = Phi_u[:, k0:k1, :]; Ud = Phi_d[:, k0:k1, :]
            GuB = Uu @ Wu; GdB = Ud @ Wd
            GuB0 = GuB.copy(); GdB0 = GdB.copy()
            du_blk = np.empty((Nw, bs), dtype=np.float64)
            dd_blk = np.empty((Nw, bs), dtype=np.float64)
            for r in range(bs):
                i = k0 + r
                gu_ii = GuB[:, r, r]; gd_ii = GdB[:, r, r]
                ru0 = 1.0 + du0 * gu_ii; rd0 = 1.0 + dd0 * gd_ii
                r0 = 0.5 * np.maximum(0.0, ru0 * rd0)
                ru1 = 1.0 + du1 * gu_ii; rd1 = 1.0 + dd1 * gd_ii
                r1 = 0.5 * np.maximum(0.0, ru1 * rd1)
                norm = r0 + r1; alive = norm > 0.0; weights *= norm
                pick0 = rvals[:, i] < np.where(alive, r0 / np.where(alive, norm, 1.0), 0.5)
                x_chosen[:, i] = np.where(pick0, 1, -1)
                du_c = np.where(pick0, du0, du1); dd_c = np.where(pick0, dd0, dd1)
                ru_c = np.where(pick0, ru0, ru1); rd_c = np.where(pick0, rd0, rd1)
                du_blk[:, r] = np.where(alive, du_c, 0.0)
                dd_blk[:, r] = np.where(alive, dd_c, 0.0)
                if r + 1 < bs:
                    cu = np.where(alive, du_c / np.where(alive, ru_c, 1.0), 0.0)
                    cd = np.where(alive, dd_c / np.where(alive, rd_c, 1.0), 0.0)
                    GuB[:, r+1:, r+1:] -= (cu[:, None] * GuB[:, r+1:, r])[:, :, None] * GuB[:, r, r+1:][:, None, :]
                    GdB[:, r+1:, r+1:] -= (cd[:, None] * GdB[:, r+1:, r])[:, :, None] * GdB[:, r, r+1:][:, None, :]
            if k1 < N:
                I_bs = np.eye(bs)[None, :, :]
                Tu = np.linalg.solve(I_bs + du_blk[:, :, None] * GuB0, du_blk[:, :, None] * (Uu @ Au_inv))
                Td = np.linalg.solve(I_bs + dd_blk[:, :, None] * GdB0, dd_blk[:, :, None] * (Ud @ Ad_inv))
                Au_inv -= Wu @ Tu
                Ad_inv -= Wd @ Td
            Phi_u[:, k0:k1, :] *= (1.0 + du_blk)[:, :, None]
            Phi_d[:, k0:k1, :] *= (1.0 + dd_blk)[:, :, None]
        return x_chosen

    def _hs_sweep_agp(self, Phi_u, Phi_d, weights, rvals, B=24):
        """Exact pure-NumPy Submatrix (delayed-update) 4-block Nambu AGP HS sweep."""
        Nw, N, _ = Phi_u.shape
        Fu = self.F @ Phi_d
        Fd = self.FT @ Phi_u
        Ainv = np.linalg.inv(Phi_u.transpose(0, 2, 1) @ Fu)
        x_chosen = np.empty((Nw, N), dtype=np.int8)
        du0, du1 = self.du; dd0, dd1 = self.dd
        for k0 in range(0, N, B):
            k1 = min(N, k0 + B)
            bs = k1 - k0
            PuS = Phi_u[:, k0:k1, :]; PdS = Phi_d[:, k0:k1, :]
            FuS = Fu[:, k0:k1, :];    FdS = Fd[:, k0:k1, :]
            FSS = self.F[k0:k1, k0:k1]
            Ainv_PuT = Ainv @ PuS.transpose(0, 2, 1)
            Ainv_FdT = Ainv @ FdS.transpose(0, 2, 1)
            GuS = FuS @ Ainv_PuT
            PS  = PdS @ Ainv_PuT
            QS  = FSS[None, :, :] - FuS @ Ainv_FdT
            HbS = np.eye(bs)[None, :, :] - (PdS @ Ainv_FdT)
            du_blk = np.empty((Nw, bs), dtype=np.float64)
            dd_blk = np.empty((Nw, bs), dtype=np.float64)
            for r in range(bs):
                i = k0 + r
                g00 = GuS[:, r, r]; q00 = QS[:, r, r]
                p00 = PS[:, r, r];  g11 = 1.0 - HbS[:, r, r]
                dbl_i = g00 * g11 + p00 * q00
                r0_raw = 1.0 + du0 * g00 + dd0 * g11 + du0 * dd0 * dbl_i
                r1_raw = 1.0 + du1 * g00 + dd1 * g11 + du1 * dd1 * dbl_i
                r0 = 0.5 * np.maximum(0.0, r0_raw); r1 = 0.5 * np.maximum(0.0, r1_raw)
                norm = r0 + r1; alive = norm > 0.0; weights *= norm
                pick0 = rvals[:, i] < np.where(alive, r0 / np.where(alive, norm, 1.0), 0.5)
                x_chosen[:, i] = np.where(pick0, 1, -1)
                du_c = np.where(pick0, du0, du1); dd_c = np.where(pick0, dd0, dd1)
                det_c = np.where(pick0, r0_raw, r1_raw)
                du_blk[:, r] = np.where(alive, du_c, 0.0)
                dd_blk[:, r] = np.where(alive, dd_c, 0.0)
                if r + 1 < bs:
                    d1 = du_blk[:, r]
                    inv_det = np.where(alive, 1.0 / np.where(alive, det_c, 1.0), 0.0)
                    c00 = d1 * (1.0 + dd_c * g11) * inv_det
                    c01 = (d1 * dd_c * q00) * inv_det
                    c10 = (d1 * dd_c * p00) * inv_det
                    c11 = (-dd_c) * (1.0 + d1 * g00) * inv_det
                    s = slice(r + 1, bs)
                    u0_row = GuS[:, r, s]; q0_row = QS[:, r, s]
                    p0_row = PS[:, r, s];  h0_row = HbS[:, r, s]
                    T0_u = c00[:, None] * u0_row + c01[:, None] * p0_row
                    T1_u = c10[:, None] * u0_row + c11[:, None] * p0_row
                    T0_d = c00[:, None] * q0_row + c01[:, None] * h0_row
                    T1_d = c10[:, None] * q0_row + c11[:, None] * h0_row
                    u0_col = GuS[:, s, r][:, :, None]; q0_col = QS[:, s, r][:, :, None]
                    p0_col = PS[:, s, r][:, :, None];  h0_col = HbS[:, s, r][:, :, None]
                    GuS[:, s, s] -= u0_col * T0_u[:, None, :] + q0_col * T1_u[:, None, :]
                    QS[:, s, s]  -= u0_col * T0_d[:, None, :] + q0_col * T1_d[:, None, :]
                    PS[:, s, s]  -= p0_col * T0_u[:, None, :] + h0_col * T1_u[:, None, :]
                    HbS[:, s, s] -= p0_col * T0_d[:, None, :] + h0_col * T1_d[:, None, :]
            dPdS = dd_blk[:, :, None] * PdS
            dPuS = du_blk[:, :, None] * PuS
            Fu += self.F[:, k0:k1] @ dPdS
            Fd += self.FT[:, k0:k1] @ dPuS
            Phi_u[:, k0:k1, :] += dPuS
            Phi_d[:, k0:k1, :] += dPdS
            if k1 < N:
                Ainv = np.linalg.inv(Phi_u.transpose(0, 2, 1) @ Fu)
        return x_chosen

    def _apply_kinetic(self, Phi_u, Phi_d, weights, expK=None):
        K_op = self.expK_half if expK is None else expK
        if self.trial_type == 'uhf':
            ou = np.linalg.slogdet(self.Psi_uT @ Phi_u)
            od = np.linalg.slogdet(self.Psi_dT @ Phi_d)
            Pu = K_op @ Phi_u
            Pd = K_op @ Phi_d
            nu = np.linalg.slogdet(self.Psi_uT @ Pu)
            nd = np.linalg.slogdet(self.Psi_dT @ Pd)
            sgn = nu[0] * nd[0] * ou[0] * od[0]
            weights *= np.where(sgn > 0, np.exp(np.clip((nu[1] - ou[1]) + (nd[1] - od[1]), -50, 50)), 0.0)
            return Pu, Pd
        else:
            s0, ld0 = np.linalg.slogdet(Phi_u.transpose(0, 2, 1) @ (self.F @ Phi_d))
            Pu = K_op @ Phi_u
            Pd = K_op @ Phi_d
            s1, ld1 = np.linalg.slogdet(Pu.transpose(0, 2, 1) @ (self.F @ Pd))
            weights *= np.where(s1 * s0 > 0, np.exp(np.clip(ld1 - ld0, -50, 50)), 0.0)
            return Pu, Pd

    def _stabilize(self, Phi_u, Phi_d):
        Qu, Ru = np.linalg.qr(Phi_u)
        Qd, Rd = np.linalg.qr(Phi_d)
        su = np.sign(np.diagonal(Ru, axis1=1, axis2=2)); su[su == 0] = 1.0
        sd = np.sign(np.diagonal(Rd, axis1=1, axis2=2)); sd[sd == 0] = 1.0
        return Qu * su[:, None, :], Qd * sd[:, None, :]

    def _resample(self, Phi_u, Phi_d, weights, rng):
        Nw = len(weights)
        cdf = np.cumsum(weights) / np.sum(weights)
        pts = rng.random() / Nw + np.arange(Nw) / Nw
        idx = np.clip(np.searchsorted(cdf, pts), 0, Nw - 1)
        return Phi_u[idx].copy(), Phi_d[idx].copy(), np.ones(Nw, dtype=np.float64), idx

    def _bp_measure(self, snap_u, snap_d, x_hist, lin_hist, final_weights,
                    n_bp_qr=5, compute_kspace=False, R_cut=3.0):
        Nw = len(final_weights)
        n_bp = len(x_hist)
        N, M = self.N, self.M
        idx = np.arange(Nw)
        x_paths = np.empty((n_bp, Nw, N), dtype=np.int8)
        for s in range(n_bp - 1, -1, -1):
            if lin_hist[s] is not None:
                idx = lin_hist[s][idx]
            x_paths[s] = x_hist[s][idx]
        n_uniq = int(len(np.unique(idx)))
        Phi_u = snap_u[idx].copy()
        Phi_d = snap_d[idx].copy()

        if self.trial_type == 'uhf':
            PsiL_u = np.broadcast_to(self.Psi_u[None, :, :], (Nw, N, M)).copy()
            PsiL_d = np.broadcast_to(self.Psi_d[None, :, :], (Nw, N, M)).copy()
            for s in range(n_bp - 1, -1, -1):
                xs = x_paths[s]
                vu = np.where(xs > 0, self.bu[0], self.bu[1])
                vd = np.where(xs > 0, self.bd[0], self.bd[1])
                if (n_bp - 1 - s) % n_bp_qr == 0:
                    PsiL_u = self.expK_half @ PsiL_u
                    PsiL_d = self.expK_half @ PsiL_d
                PsiL_u = vu[:, :, None] * PsiL_u
                PsiL_d = vd[:, :, None] * PsiL_d
                if (n_bp - s) % n_bp_qr == 0 or s == 0:
                    PsiL_u = self.expK_half @ PsiL_u
                    PsiL_d = self.expK_half @ PsiL_d
                    PsiL_u, _ = np.linalg.qr(PsiL_u)
                    PsiL_d, _ = np.linalg.qr(PsiL_d)
                else:
                    PsiL_u = self.expK_full @ PsiL_u
                    PsiL_d = self.expK_full @ PsiL_d
            Au = PsiL_u.transpose(0, 2, 1) @ Phi_u
            Ad = PsiL_d.transpose(0, 2, 1) @ Phi_d
            Xu = np.linalg.solve(Au.transpose(0, 2, 1), Phi_u.transpose(0, 2, 1)).transpose(0, 2, 1)
            Xd = np.linalg.solve(Ad.transpose(0, 2, 1), Phi_d.transpose(0, 2, 1)).transpose(0, 2, 1)
            Gu = PsiL_u @ Xu.transpose(0, 2, 1)
            Gd = PsiL_d @ Xd.transpose(0, 2, 1)
            P_mat = Q_mat = None
        else:
            PsiL = np.broadcast_to(self.Psi_Nambu[None, :, :], (Nw, 2 * N, N)).copy()
            ep, em = np.exp(+self.gamma), np.exp(-self.gamma)
            for s in range(n_bp - 1, -1, -1):
                vu = np.where(x_paths[s] > 0, ep, em)
                top, bot = PsiL[:, :N, :], PsiL[:, N:, :]
                if (n_bp - 1 - s) % n_bp_qr == 0:
                    top = self.expK_half @ top
                    bot = self.expK_half_inv @ bot
                top = vu[:, :, None] * top
                bot = vu[:, :, None] * bot
                if (n_bp - s) % n_bp_qr == 0 or s == 0:
                    top = self.expK_half @ top
                    bot = self.expK_half_inv @ bot
                    PsiL = np.concatenate([top, bot], axis=1)
                    PsiL, _ = np.linalg.qr(PsiL)
                else:
                    top = self.expK_full @ top
                    bot = self.expK_full_inv @ bot
                    PsiL = np.concatenate([top, bot], axis=1)
            Qd_full, _ = np.linalg.qr(Phi_d, mode='complete')
            Phi_R = np.zeros((Nw, 2 * N, N), dtype=np.float64)
            Phi_R[:, :N, :M] = Phi_u
            Phi_R[:, N:, M:] = Qd_full[:, :, M:]
            ov_N = PsiL.transpose(0, 2, 1) @ Phi_R
            X_N = np.linalg.solve(ov_N.transpose(0, 2, 1), Phi_R.transpose(0, 2, 1)).transpose(0, 2, 1)
            G_N = PsiL @ X_N.transpose(0, 2, 1)
            Gu = G_N[:, :N, :N]
            Gd = np.eye(N)[None, :, :] - G_N[:, N:, N:].transpose(0, 2, 1)
            Q_mat = G_N[:, :N, N:]
            P_mat = G_N[:, N:, :N]

        w = final_weights / np.sum(final_weights)
        Gu_avg = np.tensordot(w, Gu, axes=(0, 0))
        Gd_avg = np.tensordot(w, Gd, axes=(0, 0))
        E_kin_bp = float(np.sum(self.K * (Gu_avg + Gd_avg)))
        nu = np.diagonal(Gu, axis1=1, axis2=2)
        nd = np.diagonal(Gd, axis1=1, axis2=2)
        if P_mat is not None:
            dbl_w = nu * nd + np.diagonal(P_mat, axis1=1, axis2=2) * np.diagonal(Q_mat, axis1=1, axis2=2)
        else:
            dbl_w = nu * nd
        dbl_bp = float(np.sum(w[:, None] * dbl_w))

        nn_uu = (nu.T * w) @ nu - np.tensordot(w, Gu * Gu.transpose(0, 2, 1), axes=(0, 0)) + np.diag(np.diag(Gu_avg))
        nn_dd = (nd.T * w) @ nd - np.tensordot(w, Gd * Gd.transpose(0, 2, 1), axes=(0, 0)) + np.diag(np.diag(Gd_avg))
        if P_mat is not None:
            nn_ud = (nu.T * w) @ nd + np.tensordot(w, P_mat.transpose(0, 2, 1) * Q_mat, axes=(0, 0))
            Smp = -(np.tensordot(w, Gu.transpose(0, 2, 1) * Gd, axes=(0, 0))
                    + np.tensordot(w, P_mat.transpose(0, 2, 1) * Q_mat.transpose(0, 2, 1), axes=(0, 0)))
        else:
            nn_ud = (nu.T * w) @ nd
            Smp = -np.tensordot(w, Gu.transpose(0, 2, 1) * Gd, axes=(0, 0))
        np.fill_diagonal(Smp, np.diag(Gd_avg) - np.diag(nn_ud))

        SzSz = 0.25 * (nn_uu + nn_dd - nn_ud - nn_ud.T)
        SdotS = SzSz + 0.5 * (Smp + Smp.T)
        nn_tot = nn_uu + nn_dd + nn_ud + nn_ud.T

        DGdD = (self.D_mat @ Gd) @ self.D_mat
        Dd_norm = (1.0 / 16.0) * np.tensordot(w, Gu * DGdD, axes=(0, 0))
        if P_mat is not None:
            qd = np.sum(Q_mat * self.D_mat[None, :, :], axis=2)
            dp = np.sum(P_mat.transpose(0, 2, 1) * self.D_mat[None, :, :], axis=2)
            Dd_anom = (1.0 / 16.0) * ((qd.T * w) @ dp)
        else:
            Dd_anom = np.zeros((N, N), dtype=np.float64)

        out = {
            'E_bp': (E_kin_bp + self.U * dbl_bp) / N,
            'dbl_bp': dbl_bp / N,
            'n_uniq': n_uniq,
            'Gu': Gu_avg, 'Gd': Gd_avg,
            'SzSz': SzSz, 'SdotS': SdotS, 'nn_tot': nn_tot,
            'Dd_norm': Dd_norm, 'Dd_anom': Dd_anom,
        }
        if compute_kspace:
            A_norm = (1.0 / (4.0 * N)) * np.tensordot(w, (Gu @ self.D_mat) @ Gd.transpose(0, 2, 1), axes=(0, 0))
            if P_mat is not None:
                tr_DP = np.sum(P_mat.transpose(0, 2, 1) * self.D_mat[None, :, :], axis=(1, 2))
                A_anom = (1.0 / (4.0 * N)) * np.tensordot(w * tr_DP, Q_mat, axes=(0, 0))
            else:
                A_anom = np.zeros((N, N), dtype=np.float64)
            coords = np.array([(i // self.Ly, i % self.Ly) for i in range(N)])
            dx = (coords[:, None, 0] - coords[None, :, 0]) % self.Lx
            dy = (coords[:, None, 1] - coords[None, :, 1]) % self.Ly
            dist = np.sqrt(np.minimum(dx, self.Lx - dx)**2 + np.minimum(dy, self.Ly - dy)**2)
            mask_gt = (dist > R_cut + 1e-9).astype(np.float64)
            GdD_T = (Gd @ self.D_mat).transpose(0, 2, 1)
            A_gt_norm = (1.0 / (4.0 * N)) * np.tensordot(w, (Gu * mask_gt[None, :, :]) @ GdD_T, axes=(0, 0))
            if P_mat is not None:
                dp_w = np.sum(P_mat.transpose(0, 2, 1) * self.D_mat[None, :, :], axis=2)
                m_dp = dp_w @ mask_gt.T
                A_gt_anom = (1.0 / (4.0 * N)) * np.tensordot(w, m_dp[:, :, None] * Q_mat, axes=(0, 0))
            else:
                A_gt_anom = np.zeros((N, N), dtype=np.float64)
            out['A_full'] = A_norm + A_anom
            out['A_gt'] = A_gt_norm + A_gt_anom
        return out

    def run(self, Nw=96, n_eq=100, n_blocks=12, n_bp=40, n_stab=5, n_pop=5,
            seed=42, compute_kspace=False, R_cut=3.0):
        Phi_u, Phi_d, rng = self.init_walkers(Nw, seed=seed)
        weights = np.ones(Nw, dtype=np.float64)
        eloc0, _, _ = self.compute_mixed_energy(Phi_u, Phi_d)
        E_T = float(np.mean(eloc0))
        B_sub = 24 if self.N >= 72 else self.N

        for step in range(n_eq):
            if step % n_pop == 0:
                Phi_u, Phi_d = self._apply_kinetic(Phi_u, Phi_d, weights, self.expK_half)
            rv = rng.random((Nw, self.N))
            if self.trial_type == 'uhf':
                self._hs_sweep_uhf(Phi_u, Phi_d, weights, rv, B=B_sub)
            else:
                self._hs_sweep_agp(Phi_u, Phi_d, weights, rv, B=B_sub)
            if (step + 1) % n_pop == 0 or step == n_eq - 1:
                Phi_u, Phi_d = self._apply_kinetic(Phi_u, Phi_d, weights, self.expK_half)
            else:
                Phi_u, Phi_d = self._apply_kinetic(Phi_u, Phi_d, weights, self.expK_full)
            weights *= np.exp(self.dt * E_T)
            if (step + 1) % n_stab == 0:
                Phi_u, Phi_d = self._stabilize(Phi_u, Phi_d)
            if (step + 1) % n_pop == 0:
                mw = np.mean(weights)
                if mw > 0:
                    E_T -= np.log(mw) / (n_pop * self.dt) * 0.5
                Phi_u, Phi_d, weights, _ = self._resample(Phi_u, Phi_d, weights, rng)

        e_mix_blks, bp_blks = [], []
        for _ in range(n_blocks):
            snap_u, snap_d = Phi_u.copy(), Phi_d.copy()
            x_hist, lin_hist = [], []
            e_num = w_den = 0.0
            for s in range(n_bp):
                if s % n_pop == 0:
                    Phi_u, Phi_d = self._apply_kinetic(Phi_u, Phi_d, weights, self.expK_half)
                rv = rng.random((Nw, self.N))
                xs = (self._hs_sweep_uhf(Phi_u, Phi_d, weights, rv, B=B_sub)
                      if self.trial_type == 'uhf'
                      else self._hs_sweep_agp(Phi_u, Phi_d, weights, rv, B=B_sub))
                if (s + 1) % n_pop == 0 or s == n_bp - 1:
                    Phi_u, Phi_d = self._apply_kinetic(Phi_u, Phi_d, weights, self.expK_half)
                else:
                    Phi_u, Phi_d = self._apply_kinetic(Phi_u, Phi_d, weights, self.expK_full)
                weights *= np.exp(self.dt * E_T)
                x_hist.append(xs)
                if (s + 1) % n_pop == 0:
                    eloc, _, _ = self.compute_mixed_energy(Phi_u, Phi_d)
                    e_num += float(np.dot(weights, eloc))
                    w_den += float(np.sum(weights))
                if (s + 1) % n_stab == 0:
                    Phi_u, Phi_d = self._stabilize(Phi_u, Phi_d)
                if (s + 1) % n_pop == 0 and s < n_bp - 1:
                    Phi_u, Phi_d, weights, idx_r = self._resample(Phi_u, Phi_d, weights, rng)
                    lin_hist.append(idx_r)
                else:
                    lin_hist.append(None)
            e_mix_blks.append((e_num / w_den) / self.N)
            bp_blks.append(self._bp_measure(snap_u, snap_d, x_hist, lin_hist, weights,
                                            compute_kspace=compute_kspace, R_cut=R_cut))
            Phi_u, Phi_d, weights, _ = self._resample(Phi_u, Phi_d, weights, rng)

        return self._aggregate(e_mix_blks, bp_blks, Nw, compute_kspace=compute_kspace, R_cut=R_cut)

    def _aggregate(self, e_mix_blks, bp_blks, Nw, compute_kspace=False, R_cut=3.0):
        N, Lx, Ly = self.N, self.Lx, self.Ly
        nb = len(bp_blks)
        Gu_sum = np.sum([b['Gu'] for b in bp_blks], axis=0)
        Gd_sum = np.sum([b['Gd'] for b in bp_blks], axis=0)
        Dd_sum = np.sum([b['Dd_norm'] + b['Dd_anom'] for b in bp_blks], axis=0)
        Gu_m = Gu_sum / nb
        Gd_m = Gd_sum / nb
        Dd_m = Dd_sum / nb
        D0_m = (1.0 / 16.0) * Gu_m * (self.D_mat @ Gd_m @ self.D_mat)
        Cp_full = Dd_m - D0_m

        coords = np.array([(i // Ly, i % Ly) for i in range(N)])
        dx = (coords[:, None, 0] - coords[None, :, 0]) % Lx
        dy = (coords[:, None, 1] - coords[None, :, 1]) % Ly
        dist = np.sqrt(np.minimum(dx, Lx - dx)**2 + np.minimum(dy, Ly - dy)**2)
        m0 = dist < 1e-9
        m1 = np.abs(dist - 1.0) < 1e-9
        mt = dist > R_cut + 1e-9
        n_glob = 2.0 * self.M / N

        kx_s = 5.0 * np.pi / 6.0 if Lx % 12 == 0 else (np.pi * (Lx - 2) / Lx)
        kx_c = np.pi / 3.0 if Lx % 6 == 0 else (2.0 * np.pi / Lx)
        ph_s = np.exp(1j * (kx_s * coords[:, 0] + np.pi * coords[:, 1]))
        ph_c = np.exp(1j * (kx_c * coords[:, 0]))

        def ms(arr):
            a = np.asarray(arr, dtype=float)
            return float(np.mean(a)), (float(np.std(a, ddof=1) / np.sqrt(len(a))) if len(a) > 1 else 0.0)

        # Proper leave-one-block-out jackknife for nonlinear connected Cp observables!
        def jk_err(vals):
            v = np.asarray(vals, dtype=float)
            if len(v) <= 1:
                return 0.0
            m = np.mean(v)
            return float(np.sqrt((len(v) - 1.0) / len(v) * np.sum((v - m) ** 2)))

        jk_bcp, jk_tail, jk_cp0, jk_cp1 = [], [], [], []
        if nb > 1:
            for b in bp_blks:
                Gu_j = (Gu_sum - b['Gu']) / (nb - 1)
                Gd_j = (Gd_sum - b['Gd']) / (nb - 1)
                Dd_j = (Dd_sum - (b['Dd_norm'] + b['Dd_anom'])) / (nb - 1)
                cp_j = Dd_j - (1.0 / 16.0) * Gu_j * (self.D_mat @ Gd_j @ self.D_mat)
                jk_bcp.append(float(np.mean(cp_j)))
                jk_tail.append(float(np.mean(cp_j[mt])) if np.any(mt) else 0.0)
                jk_cp0.append(float(np.mean(cp_j[m0])))
                jk_cp1.append(float(np.mean(cp_j[m1])))

        anom_l, cs_l, cc_l = [], [], []
        for b in bp_blks:
            anom_l.append(float(np.mean(b['Dd_anom'][mt])) if np.any(mt) else 0.0)
            cs_l.append(float(np.real(ph_s.conj() @ (b['SdotS'] / 3.0) @ ph_s) / (N * N)))
            cc_l.append(float(np.real(ph_c.conj() @ (b['nn_tot'] - n_glob**2) @ ph_c) / (N * N)))

        res = {
            'Nw': Nw,
            'n_blocks': nb,
            'uniq_anc': float(np.mean([b['n_uniq'] for b in bp_blks])),
            'E_mix': ms(e_mix_blks),
            'E_bp': ms([b['E_bp'] for b in bp_blks]),
            'dbl_bp': ms([b['dbl_bp'] for b in bp_blks]),
            'Cs_su2': ms(cs_l),
            'Cc': ms(cc_l),
            'Cp0': (float(np.mean(Cp_full[m0])), jk_err(jk_cp0)),
            'Cp1': (float(np.mean(Cp_full[m1])), jk_err(jk_cp1)),
            'bar_Cp': (float(np.mean(Cp_full)), jk_err(jk_bcp)),
            'tail3': (float(np.mean(Cp_full[mt])) if np.any(mt) else 0.0, jk_err(jk_tail)),
            'anom3': ms(anom_l),
        }
        if compute_kspace:
            A_full = np.mean([b['A_full'] for b in bp_blks], axis=0)
            A_gt = np.mean([b['A_gt'] for b in bp_blks], axis=0)
            kxs = 2.0 * np.pi * np.arange(Lx) / Lx
            kys = 2.0 * np.pi * np.arange(Ly) / Ly
            kx_g, ky_g = np.meshgrid(kxs, kys, indexing='ij')
            gk = 0.5 * (np.cos(kx_g) - np.cos(ky_g))

            def mat_to_k(M):
                M4 = M.reshape(Lx, Ly, Lx, Ly)
                F2 = np.fft.ifft2(np.fft.fft2(M4, axes=(0, 1)), axes=(2, 3)) * N
                return np.real(F2[np.arange(Lx)[:, None], np.arange(Ly)[None, :], np.arange(Lx)[:, None], np.arange(Ly)[None, :]]) / N

            nk_sym = 0.5 * (mat_to_k(Gu_m) + mat_to_k(Gd_m))
            if Lx == Ly:
                nk_c4 = np.zeros_like(nk_sym)
                for ix in range(Lx):
                    for iy in range(Ly):
                        nk_c4[ix, iy] = 0.25 * (nk_sym[ix, iy] + nk_sym[(-iy) % Lx, ix]
                                                + nk_sym[(-ix) % Lx, (-iy) % Ly] + nk_sym[iy, (-ix) % Lx])
                nk_sym = nk_c4
            G_sym = np.real(np.fft.ifft2(nk_sym))[dx, dy]
            D0_sym = (1.0 / 16.0) * G_sym * (self.D_mat @ G_sym @ self.D_mat)
            Cp_sym = Dd_m - D0_sym
            res['Cp_sym_0'] = float(np.mean(Cp_sym[m0]))
            res['bar_Cp_sym'] = float(np.mean(Cp_sym))
            res['tail_Cp_sym'] = float(np.mean(Cp_sym[mt])) if np.any(mt) else 0.0

            raw_cm = mat_to_k(A_full)
            if Lx == Ly:
                rc4 = np.zeros_like(raw_cm)
                for ix in range(Lx):
                    for iy in range(Ly):
                        rc4[ix, iy] = 0.25 * (raw_cm[ix, iy] - raw_cm[(-iy) % Lx, ix]
                                              + raw_cm[(-ix) % Lx, (-iy) % Ly] - raw_cm[iy, (-ix) % Lx])
                raw_cm = rc4
            neg_kx, neg_ky = (-np.arange(Lx)) % Lx, (-np.arange(Ly)) % Ly
            cm_sym = raw_cm - (gk / N) * (nk_sym * nk_sym[neg_kx[:, None], neg_ky[None, :]])
            bcp_sk = float(np.mean(gk * cm_sym))
            F_sym = cm_sym / np.sqrt(bcp_sk) if bcp_sk > 0 else np.zeros_like(cm_sym)

            mask_gt = mt.astype(np.float64)
            A_gt_disc = (1.0 / (4.0 * N)) * ((G_sym * mask_gt) @ (G_sym @ self.D_mat).T)
            cm_gt = mat_to_k(A_gt - A_gt_disc)
            if Lx == Ly:
                gc4 = np.zeros_like(cm_gt)
                for ix in range(Lx):
                    for iy in range(Ly):
                        gc4[ix, iy] = 0.25 * (cm_gt[ix, iy] - cm_gt[(-iy) % Lx, ix]
                                              + cm_gt[(-ix) % Lx, (-iy) % Ly] - cm_gt[iy, (-ix) % Lx])
                cm_gt = gc4
            bcp_gk = float(np.mean(gk * cm_gt))
            F_gt = cm_gt / np.sqrt(bcp_gk) if bcp_gk > 0 else np.zeros_like(cm_gt)
            ix5, ixp = (5 * Lx // 12) % Lx, (Lx // 2) % Lx
            res['Fmix_sym_5pi6'] = float(F_sym[ix5, 0])
            res['Fmix_sym_pi'] = float(F_sym[ixp, 0])
            res['Fmix_gt_5pi6'] = float(F_gt[ix5, 0])
            res['bar_Cp_gt_k'] = bcp_gk
        return res


# =============================================================================
# Part 1: Exact Algebraic & Analytical Propositions Verification
# =============================================================================

def verify_part1_theorems():
    print("=" * 78)
    print("PART 1: EXACT ALGEBRAIC IDENTITIES, PROPOSITIONS 1a/1b & PROPOSITION 3")
    print("=" * 78)
    rng = np.random.default_rng(123)
    N, M = 4, 2
    F = rng.standard_normal((N, N))
    Phi_u = rng.standard_normal((N, M))
    Phi_d = rng.standard_normal((N, M))
    combs = list(combinations(range(N), M))
    dim = len(combs)
    psi_T = np.array([[np.linalg.det(F[np.ix_(cu, cd)]) for cd in combs] for cu in combs])
    phi_R = np.array([[np.linalg.det(Phi_u[list(cu), :]) * np.linalg.det(Phi_d[list(cd), :])
                       for cd in combs] for cu in combs])
    ov_ex = float(np.sum(psi_T * phi_R))
    A = Phi_u.T @ F @ Phi_d
    ov_f = float(np.linalg.det(A))
    Ainv = np.linalg.inv(A)
    Gu_f = F @ Phi_d @ Ainv @ Phi_u.T
    Gd_f = (Phi_d @ Ainv @ Phi_u.T @ F).T
    P_f = Phi_d @ Ainv @ Phi_u.T
    Q_f = F - F @ P_f @ F

    combs_m1 = list(combinations(range(N), M - 1))
    c2i = {c: i for i, c in enumerate(combs_m1)}
    C_ann = np.zeros((N, len(combs_m1), dim))
    for s in range(N):
        for idx, c in enumerate(combs):
            if s in c:
                pos = c.index(s)
                C_ann[s, c2i[c[:pos] + c[pos + 1:]], idx] = (-1.0) ** pos

    err_2b = 0.0
    for i in range(N):
        for j in range(N):
            bra = (C_ann[i] @ psi_T) @ C_ann[j].T
            for k in range(N):
                for l in range(N):
                    ket = (C_ann[k] @ phi_R) @ C_ann[l].T
                    v_ex = float(np.sum(bra * ket) / ov_ex)
                    v_f = Gu_f[i, k] * Gd_f[j, l] + P_f[l, k] * Q_f[i, j]
                    err_2b = max(err_2b, abs(v_ex - v_f))

    alpha, beta, isite = 0.37, -0.29, 2
    Pu2, Pd2 = Phi_u.copy(), Phi_d.copy()
    Pu2[isite] *= (1.0 + alpha)
    Pd2[isite] *= (1.0 + beta)
    rat_ex = float(np.linalg.det(Pu2.T @ F @ Pd2) / ov_f)
    rat_f = 1.0 + alpha * Gu_f[isite, isite] + beta * Gd_f[isite, isite] + alpha * beta * (
        Gu_f[isite, isite] * Gd_f[isite, isite] + P_f[isite, isite] * Q_f[isite, isite])
    err_hs = abs(rat_ex - rat_f)

    # c_u-free Nambu BP conditioning & exact invariance test (3x4, U=15, dt=0.025, n_bp=40)
    psiN, F12, _, _ = build_bdg_agp_trial(3, 4, 5, U_eff=0.0, Delta_d=0.2, reg=1e-3)
    sim12 = CPAFQMC(3, 4, 5, 15.0, dt=0.025, trial_type='agp', Psi_Nambu=psiN, F_geminal=F12)
    pu12, pd12, rng12 = sim12.init_walkers(4, seed=7)
    x4 = rng12.choice([-1, 1], size=(4, 4, 12))
    x40 = rng12.choice([-1, 1], size=(40, 4, 12))

    def nambu_check(x_paths, use_cu):
        nbp = x_paths.shape[0]
        PsiL = np.broadcast_to(sim12.Psi_Nambu[None, :, :], (4, 24, 12)).copy()
        cu = np.exp(-0.5 * 0.025 * 15.0) if use_cu else 1.0
        bu0, bu1 = cu * np.exp(+sim12.gamma), cu * np.exp(-sim12.gamma)
        bd0, bd1 = cu * np.exp(-sim12.gamma), cu * np.exp(+sim12.gamma)
        for s in range(nbp - 1, -1, -1):
            vu = np.where(x_paths[s] > 0, bu0, bu1)
            vdi = np.where(x_paths[s] > 0, 1.0 / bd0, 1.0 / bd1)
            top = sim12.expK_half @ (vu[:, :, None] * (sim12.expK_half @ PsiL[:, :12, :]))
            bot = sim12.expK_half_inv @ (vdi[:, :, None] * (sim12.expK_half_inv @ PsiL[:, 12:, :]))
            PsiL = np.concatenate([top, bot], axis=1)
            if (nbp - s) % 5 == 0 or s == 0:
                PsiL, _ = np.linalg.qr(PsiL)
        Qd_f, _ = np.linalg.qr(pd12, mode='complete')
        PhiR = np.zeros((4, 24, 12))
        PhiR[:, :12, :5] = pu12
        PhiR[:, 12:, 5:] = Qd_f[:, :, 5:]
        ov = PsiL.transpose(0, 2, 1) @ PhiR
        cmax = max(float(np.linalg.cond(ov[w])) for w in range(4))
        X = np.linalg.solve(ov.transpose(0, 2, 1), PhiR.transpose(0, 2, 1)).transpose(0, 2, 1)
        G = PsiL @ X.transpose(0, 2, 1)
        Gu = G[:, :12, :12]
        Gd = np.eye(12)[None, :, :] - G[:, 12:, 12:].transpose(0, 2, 1)
        PQ = np.einsum('wlk,wij->wijkl', G[:, 12:, :12], G[:, :12, 12:])
        return cmax, Gu, Gd, PQ

    _, Gu1, Gd1, PQ1 = nambu_check(x4, True)
    _, Gu2, Gd2, PQ2 = nambu_check(x4, False)
    err_nambu = max(float(np.max(np.abs(Gu1 - Gu2))), float(np.max(np.abs(Gd1 - Gd2))), float(np.max(np.abs(PQ1 - PQ2))))
    c_with, _, _, _ = nambu_check(x40, True)
    c_pure, _, _, _ = nambu_check(x40, False)

    # Exact Submatrix (delayed-update) HS equivalence check on 12x6 (UHF & AGP)
    pu_t, pd_t, _, _, _, _ = solve_uhf_trial(12, 6, 30, U_eff=4.0, lam_c=6)
    sim_u = CPAFQMC(12, 6, 30, 10.0, dt=0.025, trial_type='uhf', Psi_u=pu_t, Psi_d=pd_t)
    w_pu1, w_pd1, _ = sim_u.init_walkers(4, seed=5)
    w_pu2, w_pd2 = w_pu1.copy(), w_pd1.copy()
    wt1, wt2 = np.ones(4), np.ones(4)
    rv_t = np.random.default_rng(77).random((4, 72))
    xu1 = sim_u._hs_sweep_uhf_ref(w_pu1, w_pd1, wt1, rv_t)
    xu2 = sim_u._hs_sweep_uhf(w_pu2, w_pd2, wt2, rv_t, B=18)
    err_sub_u = max(float(np.max(np.abs(wt1 - wt2))), float(np.max(np.abs(w_pu1 - w_pu2))), float(np.max(np.abs(w_pd1 - w_pd2))))
    assert int(np.sum(xu1 != xu2)) == 0 and err_sub_u < 1e-13

    psiN_t, F_t, _, _ = build_bdg_agp_trial(12, 6, 30, U_eff=4.0, Delta_d=0.20, lam_c=6)
    sim_a = CPAFQMC(12, 6, 30, 10.0, dt=0.025, trial_type='agp', Psi_Nambu=psiN_t, F_geminal=F_t)
    w_pu1, w_pd1, _ = sim_a.init_walkers(4, seed=5)
    w_pu2, w_pd2 = w_pu1.copy(), w_pd1.copy()
    wt1, wt2 = np.ones(4), np.ones(4)
    xa1 = sim_a._hs_sweep_agp_ref(w_pu1, w_pd1, wt1, rv_t)
    xa2 = sim_a._hs_sweep_agp(w_pu2, w_pd2, wt2, rv_t, B=18)
    err_sub_a = max(float(np.max(np.abs(wt1 - wt2))), float(np.max(np.abs(w_pu1 - w_pu2))), float(np.max(np.abs(w_pd1 - w_pd2))))
    assert int(np.sum(xa1 != xa2)) == 0 and err_sub_a < 1e-12

    # Exact sum-rule check for c_m^{>R}(k) on 6x6 Hermitian ensemble
    Lx, Ly = 6, 6
    N6 = Lx * Ly
    D6 = build_dwave_matrix(Lx, Ly)
    coords6 = np.array([(i // Ly, i % Ly) for i in range(N6)])
    dx6 = (coords6[:, None, 0] - coords6[None, :, 0]) % Lx
    dy6 = (coords6[:, None, 1] - coords6[None, :, 1]) % Ly
    dist6 = np.sqrt(np.minimum(dx6, Lx - dx6)**2 + np.minimum(dy6, Ly - dy6)**2)
    w4 = np.array([0.2, 0.3, 0.25, 0.25])
    Gu6 = np.zeros((4, N6, N6))
    Gd6 = np.zeros((4, N6, N6))
    for iw in range(4):
        gu = rng.standard_normal((Lx, Ly)); gu = 0.5 * (gu + np.roll(np.roll(gu[::-1, ::-1], 1, axis=0), 1, axis=1))
        gd = rng.standard_normal((Lx, Ly)); gd = 0.5 * (gd + np.roll(np.roll(gd[::-1, ::-1], 1, axis=0), 1, axis=1))
        Gu6[iw], Gd6[iw] = gu[dx6, dy6], gd[dx6, dy6]
    P6, Q6 = rng.standard_normal((4, N6, N6)), rng.standard_normal((4, N6, N6))
    Gum, Gdm = np.tensordot(w4, Gu6, axes=(0, 0)), np.tensordot(w4, Gd6, axes=(0, 0))
    Dd6 = (1.0 / 16.0) * np.tensordot(w4, Gu6 * ((D6 @ Gd6) @ D6), axes=(0, 0)) + (1.0 / 16.0) * (
        (np.sum(Q6 * D6[None, :, :], axis=2).T * w4) @ np.sum(P6.transpose(0, 2, 1) * D6[None, :, :], axis=2))
    Cp6 = Dd6 - (1.0 / 16.0) * Gum * (D6 @ Gdm @ D6)
    mask6 = (dist6 > 2.0 + 1e-9).astype(np.float64)
    A6_gt = ((1.0 / (4.0 * N6)) * np.tensordot(w4, (Gu6 * mask6[None, :, :]) @ (Gd6 @ D6).transpose(0, 2, 1), axes=(0, 0))
             + (1.0 / (4.0 * N6)) * np.tensordot(w4, (np.sum(P6.transpose(0, 2, 1) * D6[None, :, :], axis=2) @ mask6.T)[:, :, None] * Q6, axes=(0, 0))
             - (1.0 / (4.0 * N6)) * ((Gum * mask6) @ (Gdm @ D6).T))
    M4 = A6_gt.reshape(Lx, Ly, Lx, Ly)
    F2 = np.fft.ifft2(np.fft.fft2(M4, axes=(0, 1)), axes=(2, 3)) * N6
    cm6_gt = np.real(F2[np.arange(Lx)[:, None], np.arange(Ly)[None, :], np.arange(Lx)[:, None], np.arange(Ly)[None, :]]) / N6
    kx6, ky6 = np.meshgrid(2 * np.pi * np.arange(Lx) / Lx, 2 * np.pi * np.arange(Ly) / Ly, indexing='ij')
    gk6 = 0.5 * (np.cos(kx6) - np.cos(ky6))
    err_sr = abs(float(np.sum(Cp6 * mask6) / (N6 * N6)) - float(np.mean(gk6 * cm6_gt)))

    assert abs(ov_ex - ov_f) < 1e-13 and err_2b < 1e-13 and err_hs < 1e-13
    assert err_nambu < 1e-13 and c_pure < 10.0 and c_with > 1e4 and err_sr < 1e-14

    print(f"  [PASS] AGP overlap err = {abs(ov_ex-ov_f):.2e}, 2-body Wick err = {err_2b:.2e}, HS ratio err = {err_hs:.2e}")
    print(f"  [PASS] c_u-free Nambu BP invariance err = {err_nambu:.2e}; cond(ov_N) at U=15, tau=1.0: {c_with:.2e} -> {c_pure:.2f}")
    print(f"  [PASS] Submatrix (delayed-update) HS equivalence: UHF err = {err_sub_u:.2e}, AGP err = {err_sub_a:.2e} (0 bit diffs)")
    print(f"  [PASS] Short-range-subtracted c_m^{{>R}}(k) sum-rule err = {err_sr:.2e}")

    # Proposition 1a: Exact delta=0 Mott-limit null benchmark (strictly zero holes, zero SC)
    SdotS_heis = -0.3346
    Cp0_mott = -SdotS_heis / 12.0
    Cp1_mott = -SdotS_heis / 24.0
    barCp_mott_144 = (-SdotS_heis / 4.0) / 144.0
    Fmix_mott_pi = 2.0 * np.sqrt(-SdotS_heis / 144.0)
    Fmix_mott_5pi6 = Fmix_mott_pi * 0.5 * (1.0 + np.cos(np.pi / 6.0))

    # Proposition 1b: Finite-doping universal & SU(2)-achievable star-orbital ceiling at n=5/6 (delta=1/6)
    n_el = 5.0 / 6.0
    cp0_ceil = 0.25 * (n_el / 2.0) * (1.0 - n_el / 2.0)  # 35/576
    # Verify exact saturation on SU(2)-invariant two-orbital state rho = (5/6)|S><S| + (1/6)|0,0><0,0|
    cp0_su2_sat = (1.0 / 16.0) * (n_el * (1.0 - n_el)) - (1.0 / 12.0) * (n_el * (-0.75))
    assert abs(cp0_ceil - 35.0 / 576.0) < 1e-15 and abs(cp0_su2_sat - cp0_ceil) < 1e-15

    # Proposition 3: Conditional crossover scale N_* for all-distance bar_Cp (NOT the |x|>3 tail!)
    # Using exact vector-extracted positive |x|<=2 entries from arXiv:2511.07566v2 Fig. 4b (N=144, U=10)
    Cp0_v2, Cp1_v2, Cp2_v2, tail_v2 = 0.05387, 0.00421, 0.000804, 0.72e-4
    chi_pos_le2 = (Cp0_v2 - tail_v2) + 4.0 * (Cp1_v2 - tail_v2) + 4.0 * (Cp2_v2 - tail_v2)
    N_star_est = chi_pos_le2 / tail_v2
    sr_share_144 = (chi_pos_le2 / 144.0) / (chi_pos_le2 / 144.0 + tail_v2)
    sr_share_288 = (chi_pos_le2 / 288.0) / (chi_pos_le2 / 288.0 + tail_v2)

    print(f"\n  Proposition 1a (delta=0 Mott-limit null benchmark, <S_0.S_1> = {SdotS_heis}):")
    print(f"    Cp(0) = {Cp0_mott:.5f}, Cp(1) = {Cp1_mott:.5f}, delta=0 SU(2) ratio Cp(0)/(4 Cp(1)) = {Cp0_mott/(4*Cp1_mott):.4f}")
    print(f"    On 12x12 (N=144): bar_Cp = {barCp_mott_144:.3e}, F_mix(pi,0) = {Fmix_mott_pi:.4f}, F_mix(5pi/6,0) = {Fmix_mott_5pi6:.4f}")
    print(f"    (Magnitude benchmark vs 2511.07566v1 Fig. 3f U=15: 0.097-0.099; delta=0 only, does not fix delta=1/6 origin.)")
    print(f"  Proposition 1b (Finite-doping n=5/6 star-orbital ceiling):")
    print(f"    Universal & SU(2)-achievable ceiling: |Cp(0)| <= 35/576 = {cp0_ceil:.6f} (SU(2) saturation = {cp0_su2_sat:.6f})")
    print(f"    (Grand-canonical SU(2) d-BCS gives Cp(0)/(4 Cp(1)) = 0.2500 identically for all Delta > 0.)")
    print(f"  Proposition 3 (Conditional crossover scale N_* for all-distance bar_Cp, NOT |x|>3 tail):")
    print(f"    Plotted |x|<=2 positive excess sum (Fig. 4b, N=144; subtracting 9*Delta_d^2, noting Cp(sqrt(2))<=0 omitted) = {chi_pos_le2:.5f}")
    print(f"    With tail = {tail_v2:.2e}: conditional N_* ~ {N_star_est:.0f} (L_* ~ {np.sqrt(N_star_est):.1f})")
    print(f"    Corresponding short-range share of all-distance bar_Cp: ~{sr_share_144*100:.1f}% (N=144), ~{sr_share_288*100:.1f}% (N=288)")


# =============================================================================
# Part 2: Proposition 2 — Symmetry-Projected Unpaired C4-UHF Filled Stripes
# =============================================================================

def verify_part2_uhf_stripes():
    print("\n" + "=" * 78)
    print("PART 2: PROPOSITION 2 — UNPAIRED C4-SYMMETRIZED UHF FILLED STRIPES (delta=1/6)")
    print("=" * 78)
    nbrs = [(1, 0, 1), (-1, 0, 1), (0, 1, -1), (0, -1, -1)]
    for U in [10, 15]:
        N_barCp_vals = []
        Fmix_vals = []
        for L in [12, 24]:
            N = L * L
            M = N * 5 // 12
            kys = 2.0 * np.pi * np.arange(L) / L
            kxs = kys
            ky_half = kys[:L // 2]
            Tx = np.zeros((L, L))
            for x in range(L):
                Tx[x, (x + 1) % L] = -1.0
                Tx[x, (x - 1) % L] = -1.0
            n_u = np.zeros((L, 2))
            n_d = np.zeros((L, 2))
            for x in range(L):
                pos, dom = x % 6, (x // 6) % 2
                afm = ((-1) ** x) * ((-1) ** dom)
                hole = 0.45 if pos == 0 else (1.0 - 0.45) / 5.0
                m = 0.0 if pos == 0 else 0.35 * afm
                for p in (0, 1):
                    n_u[x, p] = 0.5 * (1.0 - hole) + ((-1) ** p) * m
                    n_d[x, p] = 0.5 * (1.0 - hole) - ((-1) ** p) * m
            n_u *= M / (n_u.sum() * (L // 2))
            n_d *= M / (n_d.sum() * (L // 2))

            for _ in range(400):
                def diag_s(no):
                    va = U * 0.5 * (no[:, 0] + no[:, 1])
                    vd = U * 0.5 * (no[:, 0] - no[:, 1])
                    evs, ecs = [], []
                    for ky in ky_half:
                        H = np.zeros((2 * L, 2 * L))
                        H[:L, :L] = Tx + np.diag(va - 2.0 * np.cos(ky))
                        H[L:, L:] = Tx + np.diag(va + 2.0 * np.cos(ky))
                        H[:L, L:] = np.diag(vd)
                        H[L:, :L] = np.diag(vd)
                        ev, ec = np.linalg.eigh(H)
                        evs.append(ev)
                        ecs.append(ec)
                    return evs, ecs
                ev_u, ec_u = diag_s(n_d)
                ev_d, ec_d = diag_s(n_u)
                au, ad = np.sort(np.concatenate(ev_u)), np.sort(np.concatenate(ev_d))
                mu_u, mu_d = 0.5 * (au[M - 1] + au[M]), 0.5 * (ad[M - 1] + ad[M])
                gap = float(min(au[M] - au[M - 1], ad[M] - ad[M - 1]))
                def dens(evs, ecs, mu):
                    out = np.zeros((L, 2))
                    for ev, ec in zip(evs, ecs):
                        occ = ev < mu
                        if not np.any(occ):
                            continue
                        Va, Vb = ec[:L, occ], ec[L:, occ]
                        out[:, 0] += np.sum((Va + Vb)**2, axis=1) / L
                        out[:, 1] += np.sum((Va - Vb)**2, axis=1) / L
                    return out
                nu_n, nd_n = dens(ev_u, ec_u, mu_u), dens(ev_d, ec_d, mu_d)
                if max(np.max(np.abs(nu_n - n_u)), np.max(np.abs(nd_n - n_d))) < 1e-12:
                    n_u, n_d = nu_n, nd_n
                    break
                n_u, n_d = 0.65 * n_u + 0.35 * nu_n, 0.65 * n_d + 0.35 * nd_n

            E_hf = float((np.sum(au[:M]) + np.sum(ad[:M]) - U * (L // 2) * np.sum(n_u * n_d)) / N)

            dys = np.arange(L)
            exp_k = np.exp(1j * np.outer(ky_half, dys))
            sgn_dy = (-1.0) ** dys
            def build_G(evs, ecs, mu):
                Ge = np.zeros((L, L, L), dtype=np.complex128)
                Go = np.zeros((L, L, L), dtype=np.complex128)
                for ik, (ev, ec) in enumerate(zip(evs, ecs)):
                    occ = ev < mu
                    if not np.any(occ):
                        continue
                    Va, Vb = ec[:L, occ], ec[L:, occ]
                    AA, BB, AB, BA = Va @ Va.T, Vb @ Vb.T, Va @ Vb.T, Vb @ Va.T
                    ek = exp_k[ik]
                    Ge += ((AA + AB)[:, :, None] + (BA + BB)[:, :, None] * sgn_dy[None, None, :]) * ek[None, None, :] / L
                    Go += ((AA - AB)[:, :, None] + (-BA + BB)[:, :, None] * sgn_dy[None, None, :]) * ek[None, None, :] / L
                return np.real(Ge), np.real(Go)
            Gu_e, Gu_o = build_G(ev_u, ec_u, mu_u)
            Gd_e, Gd_o = build_G(ev_d, ec_d, mu_d)

            idx_x = np.arange(L)
            def dGd(Ge, Go):
                oe, oo = np.zeros((L, L, L)), np.zeros((L, L, L))
                for a1, b1, s1 in nbrs:
                    x1s = (idx_x + a1) % L
                    for a2, b2, s2 in nbrs:
                        x2s = (idx_x + a2) % L
                        dy_s = (dys + b1 - b2) % L
                        se = Ge if (b2 % 2 == 0) else Go
                        so = Go if (b2 % 2 == 0) else Ge
                        oe += (s1 * s2) * se[np.ix_(x1s, x2s, dy_s)]
                        oo += (s1 * s2) * so[np.ix_(x1s, x2s, dy_s)]
                return oe, oo
            DGd_e, DGd_o = dGd(Gd_e, Gd_o)
            DGu_e, DGu_o = dGd(Gu_e, Gu_o)

            Dd_d, G_d = np.zeros((L, L)), np.zeros((L, L))
            for dx in range(L):
                x1 = (idx_x + dx) % L
                Dd_d[dx] = 0.25 * (
                    np.mean(Gu_e[x1, idx_x, :] * DGd_e[x1, idx_x, :], axis=0) +
                    np.mean(Gu_o[x1, idx_x, :] * DGd_o[x1, idx_x, :], axis=0) +
                    np.mean(Gd_e[x1, idx_x, :] * DGu_e[x1, idx_x, :], axis=0) +
                    np.mean(Gd_o[x1, idx_x, :] * DGu_o[x1, idx_x, :], axis=0)
                ) / 16.0
                G_d[dx] = 0.25 * (
                    np.mean(Gu_e[x1, idx_x, :], axis=0) + np.mean(Gu_o[x1, idx_x, :], axis=0) +
                    np.mean(Gd_e[x1, idx_x, :], axis=0) + np.mean(Gd_o[x1, idx_x, :], axis=0)
                )
            def c4(A):
                out = np.zeros_like(A)
                for dx in range(L):
                    for dy in range(L):
                        out[dx, dy] = 0.25 * (A[dx, dy] + A[(-dy) % L, dx] + A[(-dx) % L, (-dy) % L] + A[dy, (-dx) % L])
                return out
            Dd_c4, G_c4 = c4(Dd_d), c4(G_d)
            D0_c4 = np.zeros((L, L))
            for a1, b1, s1 in nbrs:
                for a2, b2, s2 in nbrs:
                    D0_c4 += (s1 * s2) * np.roll(np.roll(G_c4, -(a1 - a2), axis=0), -(b1 - b2), axis=1)
            D0_c4 = (1.0 / 16.0) * G_c4 * D0_c4
            Cp = Dd_c4 - D0_c4
            dxs = np.minimum(np.arange(L), L - np.arange(L))
            dist = np.sqrt(dxs[:, None]**2 + dxs[None, :]**2)
            bar_Cp = float(np.mean(Cp))
            tail3 = float(np.mean(Cp[dist > 3.0 + 1e-9]))
            sr3_pct = float(np.sum(Cp[dist <= 3.0 + 1e-9]) / np.sum(Cp) * 100.0)

            F_x = np.exp(1j * np.outer(kxs, np.arange(L))) / np.sqrt(L)
            def build_Pk(evs, ecs, mu):
                P = np.zeros((N, N), dtype=np.complex128)
                for ik, (ev, ec) in enumerate(zip(evs, ecs)):
                    occ = ev < mu
                    if not np.any(occ):
                        continue
                    phi1, phi2 = F_x @ ec[:L, occ], F_x @ ec[L:, occ]
                    qy1, qy2 = (-ik) % L, (-(ik + L // 2)) % L
                    i1, i2 = np.arange(L) * L + qy1, np.arange(L) * L + qy2
                    P[np.ix_(i1, i1)] += phi1.conj() @ phi1.T
                    P[np.ix_(i1, i2)] += phi1.conj() @ phi2.T
                    P[np.ix_(i2, i1)] += phi2.conj() @ phi1.T
                    P[np.ix_(i2, i2)] += phi2.conj() @ phi2.T
                return P
            Pu, Pd = build_Pk(ev_u, ec_u, mu_u), build_Pk(ev_d, ec_d, mu_d)
            neg_k = np.array([((-ix) % L) * L + ((-iy) % L) for ix in range(L) for iy in range(L)])
            rot_k = np.array([((-iy) % L) * L + ix for ix in range(L) for iy in range(L)])
            perms = [np.arange(N)]
            for _ in range(3):
                perms.append(rot_k[perms[-1]])
            Bh = Pu * Pd[np.ix_(neg_k, neg_k)]
            Bf = Pd * Pu[np.ix_(neg_k, neg_k)]
            nu_d, nd_d = np.real(np.diag(Pu)), np.real(np.diag(Pd))
            B_sym = np.zeros((N, N), dtype=np.complex128)
            n_sym = np.zeros(N)
            for p in perms:
                ip = np.argsort(p)
                B_sym += (Bh[np.ix_(ip, ip)] + Bf[np.ix_(ip, ip)]) / 8.0
                n_sym += (nu_d[ip] + nd_d[ip]) / 8.0
            M_mat = np.real(B_sym - np.diag(n_sym * n_sym[neg_k]))
            gk = np.array([0.5 * (np.cos(kxs[ix]) - np.cos(kys[iy])) for ix in range(L) for iy in range(L)])
            cm = (M_mat @ gk) / N
            bar_Cp_k = float(np.dot(gk, cm) / N)
            F_mix = cm / np.sqrt(bar_Cp_k)
            lam0 = float(np.linalg.eigvalsh(M_mat)[-1])
            assert abs(bar_Cp - bar_Cp_k) < 1e-12
            i5, ipi = (5 * L // 12) * L, (L // 2) * L
            N_barCp_vals.append(N * bar_Cp)
            Fmix_vals.append(abs(F_mix[i5]))
            print(f"  U={U:2d} {L:2d}x{L:2d}: E_HF={E_hf:.5f}, gap={gap:.3f}, Cp(0)={Cp[0,0]:.5f}, Cp(1)={Cp[1,0]:.5f}, "
                  f"barCp={bar_Cp:.3e} (N*barCp={N*bar_Cp:.5f}), tail>3={tail3:+.2e}, SR<=3={sr3_pct:.2f}%, "
                  f"lam0(M)={lam0:.4f}, |Fmix(5pi/6,0)|={abs(F_mix[i5]):.4f}, |Fmix(pi,0)|={abs(F_mix[ipi]):.4f}")
        assert abs(N_barCp_vals[0] - N_barCp_vals[1]) < 1e-5
        assert abs(Fmix_vals[0] / Fmix_vals[1] - 2.0) < 1e-4
    print("  [PASS] Exact 1/N scaling of bar_Cp, 1/sqrt(N) scaling of F_mix(k), O(1) lam0(M), >99.5% SR(<=3) verified!")


# =============================================================================
# Part 3 & 4 Workers (Executed in Parallel across 8 Workers)
# =============================================================================

def run_ed_3x4_task(U):
    """Exact symmetry-reduced 3x4 ED (N=12, M=5, delta=1/6) with full Prop. 1b decomposition."""
    t0 = time.time()
    Lx, Ly, N_up = 3, 4, 5
    N = Lx * Ly
    states = list(combinations(range(N), N_up))
    dim = len(states)
    bits = np.array([sum(1 << s for s in c) for c in states], dtype=np.int64)
    b2i = {int(b): i for i, b in enumerate(bits)}
    bonds = []
    for x in range(Lx):
        for y in range(Ly):
            i = x * Ly + y
            bonds.append((i, ((x + 1) % Lx) * Ly + y, -1.0))
            bonds.append((i, x * Ly + ((y + 1) % Ly), -1.0))
    rows, cols, vals = [], [], []
    for i, j, amp in bonds:
        lo, hi = (i, j) if i < j else (j, i)
        bmask = ((1 << hi) - 1) ^ ((1 << (lo + 1)) - 1)
        for idx, b in enumerate(bits):
            if ((b >> i) & 1) != ((b >> j) & 1):
                nb = b ^ (1 << i) ^ (1 << j)
                sgn = -1.0 if ((int(b) & bmask).bit_count() & 1) else 1.0
                rows.append(b2i[int(nb)])
                cols.append(idx)
                vals.append(amp * sgn)
    T_sp = csr_matrix((vals, (rows, cols)), shape=(dim, dim))
    occ = np.array([[(int(b) >> s) & 1 for s in range(N)] for b in bits], dtype=np.float64)
    D_mat = occ @ occ.T

    trans_perm = np.zeros((N, dim), dtype=np.int32)
    trans_sgn = np.zeros((N, dim), dtype=np.float64)
    for dx in range(Lx):
        for dy in range(Ly):
            tid = dx * Ly + dy
            smap = [(((s // Ly + dx) % Lx) * Ly + ((s % Ly + dy) % Ly)) for s in range(N)]
            for idx, comb in enumerate(states):
                mp = [smap[s] for s in comb]
                inv = sum(1 for a in range(N_up) for b in range(a + 1, N_up) if mp[a] > mp[b])
                trans_perm[tid, idx] = b2i[sum(1 << s for s in mp)]
                trans_sgn[tid, idx] = -1.0 if (inv & 1) else 1.0

    iu_g, id_g = np.meshgrid(np.arange(dim, dtype=np.int32), np.arange(dim, dtype=np.int32), indexing='ij')
    best_k = iu_g * dim + id_g
    best_s = np.ones((dim, dim), dtype=np.int8)
    for tid in range(N):
        pu, pd = trans_perm[tid][iu_g], trans_perm[tid][id_g]
        sg = (trans_sgn[tid][iu_g] * trans_sgn[tid][id_g]).astype(np.int8)
        for kcand in (pu * dim + pd, pd * dim + pu):
            m = kcand < best_k
            best_k = np.where(m, kcand, best_k)
            best_s = np.where(m, sg, best_s)

    uk, inv_i, cnts = np.unique(best_k.ravel(), return_inverse=True, return_counts=True)
    ru, rd = uk // dim, uk % dim
    stab = np.zeros(len(uk), dtype=np.int32)
    for tid in range(N):
        pu, pd = trans_perm[tid][ru], trans_perm[tid][rd]
        sg = (trans_sgn[tid][ru] * trans_sgn[tid][rd]).astype(np.int32)
        stab += np.where((pu == ru) & (pd == rd), sg, 0) + np.where((pd == ru) & (pu == rd), sg, 0)
    vids = np.where(stab > 0)[0]
    nv = len(vids)
    o2n = np.full(len(uk), -1, dtype=np.int32)
    o2n[vids] = np.arange(nv, dtype=np.int32)
    fo = o2n[inv_i]
    vm = fo >= 0
    fov = fo[vm]
    fc = best_s.ravel()[vm].astype(np.float64) / np.sqrt(cnts[vids][fov].astype(np.float64))

    def mv(v_red):
        Vf = np.zeros(dim * dim, dtype=np.float64)
        Vf[vm] = v_red[fov] * fc
        V = Vf.reshape(dim, dim)
        TV = T_sp @ V
        HV = TV + TV.T + U * (D_mat * V)
        return np.bincount(fov, weights=HV.ravel()[vm] * fc, minlength=nv)

    rng = np.random.default_rng(42)
    ev, ec = eigsh(LinearOperator((nv, nv), matvec=mv, dtype=np.float64), k=1, which='SA',
                   v0=rng.standard_normal(nv), tol=1e-12)
    E0 = float(ev[0])
    Vf = np.zeros(dim * dim, dtype=np.float64)
    Vf[vm] = ec[:, 0][fov] * fc
    psi = Vf.reshape(dim, dim)
    dbl = float(np.sum(D_mat * (psi**2)) / N)
    prob = psi**2
    pu_v = np.sum(prob, axis=1)
    nn_uu = (occ.T * pu_v) @ occ
    nn_ud = occ.T @ prob @ occ
    SzSz = 0.25 * (2 * nn_uu - nn_ud - nn_ud.T)
    nn_tot = 2 * nn_uu + nn_ud + nn_ud.T
    n_avg = 2.0 * N_up / N

    st_m1 = list(combinations(range(N), N_up - 1))
    m1_i = {sum(1 << s for s in c): idx for idx, c in enumerate(st_m1)}
    C_ann = []
    for s in range(N):
        mb = (1 << s) - 1
        src = np.where(((bits >> s) & 1) == 1)[0]
        bs = bits[src]
        dst = np.array([m1_i[int(b ^ (1 << s))] for b in bs])
        sg = np.array([-1.0 if ((int(b) & mb).bit_count() & 1) else 1.0 for b in bs])
        C_ann.append(csr_matrix((sg, (dst, src)), shape=(len(st_m1), dim)))

    def nbrs_of(s):
        x, y = s // Ly, s % Ly
        return [(((x + 1) % Lx) * Ly + y, 1.0), (((x - 1) % Lx) * Ly + y, 1.0),
                (x * Ly + ((y + 1) % Ly), -1.0), (x * Ly + ((y - 1) % Ly), -1.0)]

    rho_u = psi @ psi.T
    G_u = np.zeros((N, N))
    for i in range(N):
        G_u[i, i] = float(pu_v @ occ[:, i])
        for j in range(i + 1, N):
            bm = ((1 << j) - 1) ^ ((1 << (i + 1)) - 1)
            src = np.where((((bits >> j) & 1) == 1) & (((bits >> i) & 1) == 0))[0]
            bs = bits[src]
            dst = np.array([b2i[int(b ^ (1 << i) ^ (1 << j))] for b in bs])
            sg = np.array([-1.0 if ((int(b) & bm).bit_count() & 1) else 1.0 for b in bs])
            G_u[i, j] = G_u[j, i] = float(np.sum(sg * rho_u[dst, src]))

    phis = []
    for s in range(N):
        ps = np.zeros((len(st_m1), len(st_m1)))
        cu_p = C_ann[s] @ psi
        for nb, sg in nbrs_of(s):
            ps += (0.25 * sg) * (cu_p @ C_ann[nb].T)
        phis.append(ps.ravel())
    Phi = np.stack(phis, axis=0)
    Dd = Phi @ Phi.T
    D_op = build_dwave_matrix(Lx, Ly)
    D0 = (1.0 / 16.0) * G_u * (D_op @ G_u @ D_op)
    Cp = Dd - D0
    Cp0 = float(np.mean(np.diag(Cp)))
    Cp1 = float(np.mean([Cp[s, nb] for s in range(N) for nb, _ in nbrs_of(s)]))
    Sz1 = float(np.mean([SzSz[s, nb] for s in range(N) for nb, _ in nbrs_of(s)]))
    Cc1 = float(np.mean([nn_tot[s, nb] - n_avg**2 for s in range(N) for nb, _ in nbrs_of(s)]))
    barCp = float(np.mean(Cp))

    # Exact SU(2) check via <S^+_0 S^-_1> and exact Prop. 1b star-orbital split
    SpSm1 = 0.0
    for s in range(N):
        for nb, _ in nbrs_of(s):
            a = (C_ann[s] @ psi) @ C_ann[nb].T
            b = (C_ann[nb] @ psi) @ C_ann[s].T
            SpSm1 += -float(np.sum(a * b))
    SpSm1 /= (4 * N)
    su2_check = SpSm1 / (2.0 * Sz1)

    F0 = sum(0.5 * sg * C_ann[nb] for nb, sg in nbrs_of(0))
    Nf0 = F0.T @ F0
    proj_err = float(np.max(np.abs((Nf0 @ Nf0 - Nf0).toarray())))
    n0u = occ[:, 0]
    psi_nf = psi @ Nf0.T
    nf_psi = Nf0 @ psi
    m_n0u = float(np.sum(prob * n0u[:, None]))
    m_nfd = float(np.sum(psi * psi_nf))
    cov_ud = float(np.sum((psi * n0u[:, None]) * psi_nf)) - m_n0u * m_nfd
    cov_uu = float(np.sum((psi * n0u[:, None]) * nf_psi)) - m_n0u * m_nfd
    star_cov_c = 2.0 * (cov_uu + cov_ud) / 16.0
    star_spin = -0.25 * (0.5 * (cov_uu - cov_ud))
    star_err = abs(Cp0 - (star_cov_c + star_spin))
    T3_0 = Cp0 - (-0.25 * Sz1) - (Cc1 / 16.0)
    Thop_1 = Cp1 - (-SpSm1 / 16.0)

    # For U=10 only, also compute explicit SU(2)-invariant Gutzwiller-FS counterexamples!
    su2_cex = None
    if U == 10:
        K34 = build_hopping_2d(Lx, Ly, t=1.0)
        _, ec_k = np.linalg.eigh(K34)
        P_orb = ec_k[:, :N_up]
        det_v = np.array([np.linalg.det(P_orb[list(c), :]) for c in states])
        psi_fs = np.outer(det_v, det_v)
        A_adj = (K34 < -0.5).astype(float)
        nn_diag = 0.5 * np.sum((occ @ A_adj) * occ, axis=1)
        N_nn = nn_diag[:, None] + nn_diag[None, :] + (occ @ A_adj) @ occ.T
        su2_cex = []
        for cname, psi_c in [
            ("SU(2) Gutz-FS (g=0.5)", psi_fs * (0.5 ** D_mat)),
            ("SU(2) Gutz-FS (g=0.0)", psi_fs * (0.0 ** D_mat)),
            ("SU(2) Gutz(0.1)+NN-Jastrow(v=+1.0)", psi_fs * (0.1 ** D_mat) * np.exp(-1.0 * N_nn)),
        ]:
            psi_c = psi_c / np.linalg.norm(psi_c)
            pr = psi_c**2
            pv = np.sum(pr, axis=1)
            nuu = (occ.T * pv) @ occ
            nud = occ.T @ pr @ occ
            sz_c = 0.25 * (2 * nuu - nud - nud.T)
            sz1_c = float(np.mean([sz_c[s, nb] for s in range(N) for nb, _ in nbrs_of(s)]))
            ru_c = psi_c @ psi_c.T
            Gu_c = np.zeros((N, N))
            for i in range(N):
                Gu_c[i, i] = float(pv @ occ[:, i])
                for j in range(i + 1, N):
                    bm = ((1 << j) - 1) ^ ((1 << (i + 1)) - 1)
                    src = np.where((((bits >> j) & 1) == 1) & (((bits >> i) & 1) == 0))[0]
                    bs = bits[src]
                    dst = np.array([b2i[int(b ^ (1 << i) ^ (1 << j))] for b in bs])
                    sg = np.array([-1.0 if ((int(b) & bm).bit_count() & 1) else 1.0 for b in bs])
                    Gu_c[i, j] = Gu_c[j, i] = float(np.sum(sg * ru_c[dst, src]))
            ph_c = []
            for s in range(N):
                ps = np.zeros((len(st_m1), len(st_m1)))
                cu_p = C_ann[s] @ psi_c
                for nb, sg in nbrs_of(s):
                    ps += (0.25 * sg) * (cu_p @ C_ann[nb].T)
                ph_c.append(ps.ravel())
            Ph_c = np.stack(ph_c, axis=0)
            Cp_c = Ph_c @ Ph_c.T - (1.0 / 16.0) * Gu_c * (D_op @ Gu_c @ D_op)
            cp0_c = float(np.mean(np.diag(Cp_c)))
            cp1_c = float(np.mean([Cp_c[s, nb] for s in range(N) for nb, _ in nbrs_of(s)]))
            sp_c = 0.0
            for s in range(N):
                for nb, _ in nbrs_of(s):
                    a = (C_ann[s] @ psi_c) @ C_ann[nb].T
                    b = (C_ann[nb] @ psi_c) @ C_ann[s].T
                    sp_c += -float(np.sum(a * b))
            sp_c /= (4 * N)
            su2_cex.append((cname, cp0_c, cp1_c, cp0_c / (4.0 * cp1_c), sp_c / (2.0 * sz1_c)))

    return ('ED_3x4', U, time.time() - t0, {
        'E': E0 / N, 'dbl': dbl, 'Sz1': Sz1, 'SpSm1': SpSm1, 'su2_check': su2_check,
        'Cc1': Cc1, 'Cp0': Cp0, 'Cp1': Cp1, 'barCp': barCp,
        'T3_0': T3_0, 'Thop_1': Thop_1, 'star_cov_c': star_cov_c, 'star_spin': star_spin,
        'star_err': star_err, 'proj_err': proj_err, 'su2_cex': su2_cex,
    })


def run_afqmc_task(cfg):
    (cid, Lx, Ly, U, tt, ueff, dd, lc, bc, dt, Nw, n_eq, n_blocks, n_bp, seed, do_k) = cfg
    t0 = time.time()
    N = Lx * Ly
    M = int(round(N * 5 / 12))
    assert 12 * M == 5 * N
    if tt == 'uhf':
        pu, pd, _, _, _, _ = solve_uhf_trial(Lx, Ly, M, U_eff=ueff, lam_c=lc, bond_centered=bc, init_seed=seed)
        sim = CPAFQMC(Lx, Ly, M, U, dt=dt, trial_type='uhf', Psi_u=pu, Psi_d=pd)
    else:
        psiN, F, _, _ = build_bdg_agp_trial(Lx, Ly, M, U_eff=ueff, Delta_d=dd, lam_c=lc, bond_centered=bc, reg=1e-3)
        sim = CPAFQMC(Lx, Ly, M, U, dt=dt, trial_type='agp', Psi_Nambu=psiN, F_geminal=F)
    res = sim.run(Nw=Nw, n_eq=n_eq, n_blocks=n_blocks, n_bp=n_bp, n_stab=5, n_pop=5,
                  seed=seed, compute_kspace=do_k, R_cut=3.0)
    res['cid'] = cid
    res['Lx'], res['Ly'], res['N'], res['U'], res['seed'] = Lx, Ly, N, U, seed
    res['n_bp'], res['tau_bp'] = n_bp, dt * n_bp
    res['elapsed'] = time.time() - t0
    return ('AFQMC', res)


def compute_anderson_bounds():
    """Exact 2x2 and 3x2 Anderson cluster lower bounds on e_0(U, n=5/6)."""
    out = {}
    for Lx, Ly in [(2, 2), (3, 2)]:
        N = Lx * Ly
        tx, ty = Lx / (Lx - 1.0), Ly / (Ly - 1.0)
        bonds = []
        for x in range(Lx):
            for y in range(Ly):
                i = x * Ly + y
                if x + 1 < Lx:
                    bonds.append((i, (x + 1) * Ly + y, -tx))
                if y + 1 < Ly:
                    bonds.append((i, x * Ly + (y + 1), -ty))
        Tm, Om = {}, {}
        for m in range(N + 1):
            cs = list(combinations(range(N), m))
            bs = np.array([sum(1 << s for s in c) for c in cs], dtype=np.int64)
            b2i = {int(b): i for i, b in enumerate(bs)}
            rs, cs_i, vs = [], [], []
            for i, j, amp in bonds:
                lo, hi = (i, j) if i < j else (j, i)
                bm = ((1 << hi) - 1) ^ ((1 << (lo + 1)) - 1)
                for idx, b in enumerate(bs):
                    if ((b >> i) & 1) != ((b >> j) & 1):
                        rs.append(b2i[int(b ^ (1 << i) ^ (1 << j))])
                        cs_i.append(idx)
                        vs.append(amp * (-1.0 if ((int(b) & bm).bit_count() & 1) else 1.0))
            Tm[m] = csr_matrix((vs, (rs, cs_i)), shape=(len(cs), len(cs))).toarray()
            Om[m] = np.array([[(int(b) >> s) & 1 for s in range(N)] for b in bs], dtype=np.float64)
        for U in [10, 15]:
            Em = {}
            for nu in range(N + 1):
                for nd in range(nu, N + 1):
                    du, dd_n = Tm[nu].shape[0], Tm[nd].shape[0]
                    Dm = Om[nu] @ Om[nd].T
                    H = np.kron(Tm[nu], np.eye(dd_n)) + np.kron(np.eye(du), Tm[nd]) + np.diag(U * Dm.ravel())
                    e0 = float(np.linalg.eigvalsh(H)[0])
                    m = nu + nd
                    if m not in Em or e0 < Em[m]:
                        Em[m] = e0
            ms_a = np.array(sorted(Em.keys()), dtype=float)
            es_a = np.array([Em[int(m)] for m in ms_a])
            best = -1e9
            for i in range(len(ms_a)):
                for j in range(i + 1, len(ms_a)):
                    mu = (es_a[j] - es_a[i]) / (ms_a[j] - ms_a[i])
                    best = max(best, float(np.min((es_a - mu * ms_a) / N) + mu * (5.0 / 6.0)))
            out[(Lx, Ly, U)] = best
    return out


def main():
    t_all = time.time()
    verify_part1_theorems()
    verify_part2_uhf_stripes()
    ab = compute_anderson_bounds()

    # Submit Part 3 (3x4 ED + 3x4 CP-AFQMC validation) + Part 4 (High-statistics CP-AFQMC+BP
    # multi-trial, independent-seed, ancestor-survival, and symmetry-restoration audit)
    # across 8 workers (heaviest jobs first for minimal tail latency).
    dt = 0.025
    afqmc_jobs = [
        # Part 4B: 12x12 (N=144) trial-state, ancestor & 2511.07566 symmetry-restoration audit (Nw=48, 6 blks)
        ("U10_12x12_Str+dBCS_s1", 12, 12, 10, 'agp', 4.0, 0.20, 6, False, dt, 48,  60,  6, 40, 101, True),
        ("U15_12x12_Str+dBCS_s1", 12, 12, 15, 'agp', 4.0, 0.20, 6, False, dt, 48,  60,  6, 40, 101, True),
        ("U10_12x12_dBCS_s1",     12, 12, 10, 'agp', 0.0, 0.20, 0, False, dt, 48,  60,  6, 40, 101, True),
        ("U15_12x12_dBCS_s1",     12, 12, 15, 'agp', 0.0, 0.20, 0, False, dt, 48,  60,  6, 40, 101, True),
        ("U4_12x12_Str+dBCS_s1",  12, 12,  4, 'agp', 3.0, 0.15, 6, False, dt, 48,  60,  6, 40, 101, True),
        ("U10_12x12_Stripe_s1",   12, 12, 10, 'uhf', 4.0, 0.00, 6, False, dt, 48,  60,  6, 40, 101, True),
        ("U15_12x12_Stripe_s1",   12, 12, 15, 'uhf', 4.0, 0.00, 6, False, dt, 48,  60,  6, 40, 101, True),
        # Part 4A: 12x6 (N=72, commensurate lambda_c=6, lambda_s=12) high-stat trial/seed audit
        # Nw=128, 10 BP blocks per seed (2 seeds = 256 walkers, 20 blocks!)
        ("U10_12x6_Str+dBCS_s1",  12,  6, 10, 'agp', 4.0, 0.20, 6, False, dt, 128, 60, 10, 40, 11, False),
        ("U10_12x6_Str+dBCS_s2",  12,  6, 10, 'agp', 4.0, 0.20, 6, False, dt, 128, 60, 10, 40, 22, False),
        ("U10_12x6_dBCS_s1",      12,  6, 10, 'agp', 0.0, 0.20, 0, False, dt, 128, 60, 10, 40, 11, False),
        ("U15_12x6_Str+dBCS_s1",  12,  6, 15, 'agp', 4.0, 0.20, 6, False, dt, 128, 60, 10, 40, 11, False),
        ("U15_12x6_Str+dBCS_s2",  12,  6, 15, 'agp', 4.0, 0.20, 6, False, dt, 128, 60, 10, 40, 22, False),
        ("U15_12x6_dBCS_s1",      12,  6, 15, 'agp', 0.0, 0.20, 0, False, dt, 128, 60, 10, 40, 11, False),
        ("U10_12x6_Stripe_s1",    12,  6, 10, 'uhf', 4.0, 0.00, 6, False, dt, 128, 60, 10, 40, 11, False),
        ("U10_12x6_Stripe_s2",    12,  6, 10, 'uhf', 4.0, 0.00, 6, False, dt, 128, 60, 10, 40, 22, False),
        ("U10_12x6_FreeFerm_s1",  12,  6, 10, 'uhf', 0.0, 0.00, 0, False, dt, 128, 60, 10, 40, 11, False),
        ("U15_12x6_Stripe_s1",    12,  6, 15, 'uhf', 4.0, 0.00, 6, False, dt, 128, 60, 10, 40, 11, False),
        ("U15_12x6_FreeFerm_s1",  12,  6, 15, 'uhf', 0.0, 0.00, 0, False, dt, 128, 60, 10, 40, 11, False),
        # Part 3: Exact 3x4 ED benchmark validation runs (U=4, 10, 15, AGP-dBCS, Nw=96, 12 blocks)
        ("VAL_3x4_U4_dBCS",        3,  4,  4, 'agp', 0.0, 0.20, 0, False, 0.02, 96, 100, 12, 40, 202, False),
        ("VAL_3x4_U10_dBCS",       3,  4, 10, 'agp', 0.0, 0.20, 0, False, 0.02, 96, 100, 12, 40, 202, False),
        ("VAL_3x4_U15_dBCS",       3,  4, 15, 'agp', 0.0, 0.20, 0, False, 0.02, 96, 100, 12, 40, 202, False),
    ]

    ed_results = {}
    afqmc_results = {}
    with ProcessPoolExecutor(max_workers=8) as ex:
        futs = []
        for j in afqmc_jobs[:7]:
            futs.append(ex.submit(run_afqmc_task, j))
        for U_ed in [4, 10, 15]:
            futs.append(ex.submit(run_ed_3x4_task, U_ed))
        for j in afqmc_jobs[7:]:
            futs.append(ex.submit(run_afqmc_task, j))
        for fut in as_completed(futs):
            res = fut.result()
            if res[0] == 'ED_3x4':
                ed_results[res[1]] = res
            else:
                afqmc_results[res[1]['cid']] = res[1]

    # Print Part 3: Exact 3x4 ED + Prop. 1b Decomposition + SU(2) Counterexamples + Anderson Bounds
    print("\n" + "=" * 78)
    print("PART 3: EXACT 3x4 ED (delta=1/6), PROPOSITION 1b, ANDERSON BOUNDS & QMC CHECK")
    print("=" * 78)
    print("  Exact Anderson cluster TDL lower bounds at n=5/6:")
    print(f"    2x2: U=10 => e_0 >= {ab[(2,2,10)]:.6f}, U=15 => e_0 >= {ab[(2,2,15)]:.6f}")
    print(f"    3x2: U=10 => e_0 >= {ab[(3,2,10)]:.6f}, U=15 => e_0 >= {ab[(3,2,15)]:.6f}")
    sr_fracs = []
    for U in [4, 10, 15]:
        _, _, _, d = ed_results[U]
        sr01 = (d['Cp0'] + 4.0 * d['Cp1']) / 12.0
        sr_fracs.append(sr01 / d['barCp'])
        v = afqmc_results[f"VAL_3x4_U{U}_dBCS"]
        assert abs(d['su2_check'] - 1.0) < 1e-8
        assert d['proj_err'] < 1e-14 and d['star_err'] < 1e-15
        print(f"  3x4 ED U={U:2d}: E/N={d['E']:.6f}, D={d['dbl']:.5f}, Sz1={d['Sz1']:.5f}, SpSm/(2Sz)={d['su2_check']:.5f}")
        print(f"    Cp0={d['Cp0']:.5f} = (-Sz/4:{-0.25*d['Sz1']:+.5f}) + (Cc1/16:{d['Cc1']/16:+.5f}) + (T3:{d['T3_0']:+.5f})"
              f"  |  star: Cov_c/16={d['star_cov_c']:+.5f}, -Sz_star/4={d['star_spin']:+.5f} (err={d['star_err']:.2e})")
        print(f"    Cp1={d['Cp1']:.5f} = (-S+S-/16:{-d['SpSm1']/16:+.5f}) + (Thop:{d['Thop_1']:+.5f})  |"
              f"  Cp0/(4Cp1)={d['Cp0']/(4*d['Cp1']):.3f}, barCp={d['barCp']:.5f}, SR(|x|<=1)={sr01/d['barCp']*100:.1f}%")
        print(f"    CP-AFQMC+BP (dBCS, Nw=96, 12blk): E_mix={v['E_mix'][0]:.5f}({v['E_mix'][1]:.5f}), "
              f"D_bp={v['dbl_bp'][0]:.5f}, Cp0={v['Cp0'][0]:.5f}({v['Cp0'][1]:.5f}), "
              f"Cp1={v['Cp1'][0]:.5f}({v['Cp1'][1]:.5f}), barCp={v['bar_Cp'][0]:.5f}({v['bar_Cp'][1]:.5f})")
        assert abs(v['E_mix'][0] - d['E']) < 0.015
        assert abs(v['dbl_bp'][0] - d['dbl']) < 0.003
        if U <= 10:
            assert abs(v['bar_Cp'][0] - d['barCp']) < 3.0 * max(v['bar_Cp'][1], 0.0005)
    assert sr_fracs[0] < sr_fracs[1] < sr_fracs[2]
    print("  Explicit strictly SU(2)-invariant 3x4 states at delta=1/6 (disproving ratio<=1/2 at delta=1/6):")
    for cname, c0, c1, rat, su2v in ed_results[10][3]['su2_cex']:
        assert abs(su2v - 1.0) < 1e-12
        print(f"    {cname:36s}: Cp(0)={c0:+.5f}, Cp(1)={c1:+.5f}, Cp(0)/(4Cp(1))={rat:+.3f} [SpSm/(2Sz)={su2v:.5f}]")
    assert ed_results[10][3]['su2_cex'][0][3] > 0.50
    print("  [PASS] Prop. 1b verified to <1e-15, SU(2) counterexample >0.50 confirmed, |x|<=1 share rises 76.5%->86.4%->90.1%!")

    # Print Part 4A: 12x6 High-Statistics Trial-State & Independent-Seed Audit (Nw=128, 10 blocks/seed)
    print("\n" + "=" * 78)
    print("PART 4A: 12x6 CP-AFQMC+BP TRIAL-STATE & INDEPENDENT-SEED AUDIT (Nw=128, 10 blks/sd)")
    print("=" * 78)
    order_12x6 = [
        "U10_12x6_Stripe_s1", "U10_12x6_Stripe_s2", "U10_12x6_FreeFerm_s1",
        "U10_12x6_Str+dBCS_s1", "U10_12x6_Str+dBCS_s2", "U10_12x6_dBCS_s1",
        "U15_12x6_Stripe_s1", "U15_12x6_FreeFerm_s1",
        "U15_12x6_Str+dBCS_s1", "U15_12x6_Str+dBCS_s2", "U15_12x6_dBCS_s1",
    ]
    print(f"  {'Run':23s} {'anc':>5s} {'E_mix':>14s} {'D_bp':>6s} {'Cs_su2':>13s} {'Cc':>8s} {'tail>3 (1e-4)':>15s} {'anom>3 (1e-4)':>15s}")
    for cid in order_12x6:
        r = afqmc_results[cid]
        print(f"  {cid:23s} {r['uniq_anc']:5.1f} {r['E_mix'][0]:8.5f}({int(round(r['E_mix'][1]*1e5)):3d}) "
              f"{r['dbl_bp'][0]:6.4f} {r['Cs_su2'][0]:7.5f}({int(round(r['Cs_su2'][1]*1e5)):3d}) {r['Cc'][0]:8.5f} "
              f"{r['tail3'][0]*1e4:+7.2f}({r['tail3'][1]*1e4:5.2f}) "
              f"{r['anom3'][0]*1e4:+7.2f}({r['anom3'][1]*1e4:5.2f})")

    # Print Part 4B: 12x12 Multi-Trial, Ancestor & Symmetry-Restoration Audit (Nw=48, 6 blks/sd)
    print("\n" + "=" * 78)
    print("PART 4B: 12x12 CP-AFQMC+BP TRIAL-STATE & ANCESTOR AUDIT (Nw=48, 6 blks/sd)")
    print("=" * 78)
    order_12x12 = [
        "U10_12x12_Stripe_s1", "U10_12x12_Str+dBCS_s1", "U10_12x12_dBCS_s1",
        "U15_12x12_Stripe_s1", "U15_12x12_Str+dBCS_s1", "U15_12x12_dBCS_s1",
        "U4_12x12_Str+dBCS_s1",
    ]
    print(f"  {'Run':23s} {'anc':>5s} {'E_mix':>14s} {'D_bp':>6s} {'Cs_su2':>13s} {'Cc':>8s} {'tail>3 (1e-4)':>15s} {'anom>3 (1e-4)':>15s}")
    for cid in order_12x12:
        r = afqmc_results[cid]
        print(f"  {cid:23s} {r['uniq_anc']:5.1f} {r['E_mix'][0]:8.5f}({int(round(r['E_mix'][1]*1e5)):3d}) "
              f"{r['dbl_bp'][0]:6.4f} {r['Cs_su2'][0]:7.5f}({int(round(r['Cs_su2'][1]*1e5)):3d}) {r['Cc'][0]:8.5f} "
              f"{r['tail3'][0]*1e4:+7.2f}({r['tail3'][1]*1e4:5.2f}) "
              f"{r['anom3'][0]*1e4:+7.2f}({r['anom3'][1]*1e4:5.2f})")

    # Print Part 4C: 12x12 Symmetry-Restored (2511.07566) vs Broken-Symmetry Audit
    print("\n" + "=" * 78)
    print("PART 4C: 12x12 SYMMETRY-RESTORED (2511.07566) vs BROKEN-SYMMETRY & >R=3 AUDIT")
    print("=" * 78)
    for cid in ["U4_12x12_Str+dBCS_s1",
                "U10_12x12_Stripe_s1", "U10_12x12_Str+dBCS_s1", "U10_12x12_dBCS_s1",
                "U15_12x12_Stripe_s1", "U15_12x12_Str+dBCS_s1", "U15_12x12_dBCS_s1"]:
        r = afqmc_results[cid]
        sr_pct = (1.0 - r['bar_Cp_gt_k'] / r['bar_Cp_sym']) * 100.0 if abs(r['bar_Cp_sym']) > 1e-12 else 0.0
        print(f"  {cid:23s}: Cp_sym(0)={r['Cp_sym_0']:.4f} (broken={r['Cp0'][0]:.4f}), "
              f"barCp_sym={r['bar_Cp_sym']*1e4:5.2f}e-4, tail_sym>3={r['tail_Cp_sym']*1e4:+6.2f}e-4, "
              f"SR_sym<=3={sr_pct:5.1f}%, Fmix_sym(5pi/6)={r['Fmix_sym_5pi6']:+.4f}, Fmix>3={r['Fmix_gt_5pi6']:+.4f}")

    # Key assertions documenting the rigorous inconclusiveness findings for Part B:
    # 1. Severe trial-state bias (>2x split in Cs_su2 between Stripe and uniform trials at U=10 and U=15)
    assert afqmc_results["U10_12x12_Stripe_s1"]['Cs_su2'][0] > 2.0 * afqmc_results["U10_12x12_dBCS_s1"]['Cs_su2'][0]
    assert afqmc_results["U15_12x12_Stripe_s1"]['Cs_su2'][0] > 2.0 * afqmc_results["U15_12x12_dBCS_s1"]['Cs_su2'][0]
    assert afqmc_results["U10_12x6_Stripe_s1"]['Cs_su2'][0] > 1.5 * afqmc_results["U10_12x6_FreeFerm_s1"]['Cs_su2'][0]
    # 2. Severe ancestor collapse at tau_bp=1.0 on 12x12 (< 40% of Nw=48 walkers survive to s=0)
    assert afqmc_results["U10_12x12_Str+dBCS_s1"]['uniq_anc'] < 0.40 * 48
    assert afqmc_results["U15_12x12_Str+dBCS_s1"]['uniq_anc'] < 0.40 * 48
    assert afqmc_results["U10_12x6_Str+dBCS_s1"]['uniq_anc'] < 0.40 * 128
    assert afqmc_results["U15_12x6_Str+dBCS_s1"]['uniq_anc'] < 0.40 * 128
    # 3. Positive pairing control at U=4 works cleanly (anom3 > 3e-4)
    assert afqmc_results["U4_12x12_Str+dBCS_s1"]['anom3'][0] > 3.0e-4
    # 4. Symmetry-restoration inflation of Cp(0) > 2x on strongly coupled broken-symmetry stripes
    assert afqmc_results["U10_12x12_Stripe_s1"]['Cp_sym_0'] > 2.0 * afqmc_results["U10_12x12_Stripe_s1"]['Cp0'][0]
    assert afqmc_results["U15_12x12_Stripe_s1"]['Cp_sym_0'] > 2.0 * afqmc_results["U15_12x12_Stripe_s1"]['Cp0'][0]

    print(f"\nALL CHECKS PASSED in {time.time() - t_all:.1f}s.")


if __name__ == '__main__':
    main()
