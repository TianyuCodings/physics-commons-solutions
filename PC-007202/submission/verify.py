#!/usr/bin/env python3
"""
Standalone verification suite for Physics Commons PC-007202:
  "Analytical Defect Theorems and Matched 3D Axial SeaLL1 Benchmarks for
   TDHF+BCS (Cb-TDHFB) Relative to Full TDHFB"

Requirements: Python 3 standard library + numpy + scipy ONLY (no numba, no network).
Runs cleanly from any working directory (including /tmp).

Modules verified:
  [M1] Exact Analytical Operator, Conservation, and Josephson Theorems (Theorems 1A, 1B,
       2A, 2B, 3 — including canonical-basis rotation dependence theta in [0, pi/2] and
       non-degenerate unique-basis limit) + Exact Sign-Free Double Particle-Number Projection
       (both full TDHFB and 2M x 2M canonical BCS formulas vs brute-force 2^(2D) Fock space).
  [M2] Static 3D Axial SeaLL1 HFB & HF+BCS Ground-State Benchmarks (20O, 40Ca, 44Ca),
       Exact Static-HFB Commutator [H(lambda), R] = 0, Bloch-Messiah Reconstruction,
       Theorem 1C Static-HFB Non-Stationarity under Cb-TDHFB, and Galilean Boost Invariance.
  [M3] Matched-Functional 3D Axial SeaLL1 Collisions (27 parallel spawn trajectories):
       - Suite A (20O + 20O, superfluid + superfluid):
         * Sub-barrier Josephson current (volume & surface pairing, E_cm = 9.0 MeV, dphi = pi/2),
           including direct 3D test of 45-degree canonical-basis rotation on identical (rho, kappa)
         * Live Theorem 2 verification of dE/dt, dPz/dt, dz_cm defect on 3D axial trajectory
         * Soliton fusion-barrier bracket E_thresh(dphi=0) vs E_thresh(dphi=pi) across all schemes
           plus live 3D neck pairing force integral F_{L,z}^{pair} at R_min (Theorem 2B)
       - Suite B (40Ca + 44Ca, normal + superfluid):
         * Sub-barrier exact double-projected P_1n, P_2n, R_2n = P_2n/P_1n^2, induced local gap
           Delta_n(40Ca), and conservation drifts across Full TDHFB, Cb-loc(act), Cb-loc(+empty),
           Cb-mono(const-G), FOA, and TDHF.
  [M4] Computed Dimensionless Control Parameters (chi_off, F_pair, chi_sol, R_2n errors, chi_E)
       evaluated directly from the matched 3D axial SeaLL1 benchmarks above.
"""
import os

# Enforce single-threaded BLAS BEFORE importing numpy/scipy to avoid OpenBLAS contention / fork issues
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import copy
import time
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor, as_completed
from itertools import combinations

import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.special import roots_laguerre, eval_genlaguerre, gammaln, ive

# =============================================================================
# Physical Constants & Published SeaLL1 EDF Parameters
# (Bulgac, Forbes, Jin, Navarro Perez, Schunck, PRC 97, 044313 (2018), Table I, arXiv:1708.08771)
# =============================================================================
HBARC = 197.3269804   # MeV fm
H2M = 20.7355         # hbar^2 / (2m) in MeV fm^2
E2 = 1.4399645        # e^2 / (4 pi eps0) in MeV fm
A0, B0, C0 = 0.0, -684.5, 827.26
A1, B1, C1 = 64.3, 119.9, -256.0
A2, B2, C2 = -96.8, 449.2, -461.7
ETA_S = 3.93
W0_SO = 73.5
RHO0 = 0.154


# =============================================================================
# 3D Axially Symmetric Cylindrical-HO x z-FFT SeaLL1 Solver
# =============================================================================
class AxialSeaLL1:
    def __init__(self, N_shell, b_perp, N_z, L_z, N_r=None):
        self.N_shell = int(N_shell)
        self.b_perp = float(b_perp)
        self.N_z = int(N_z)
        self.L_z = float(L_z)
        self.dz = self.L_z / self.N_z
        self.z = (np.arange(self.N_z) - self.N_z / 2.0 + 0.5) * self.dz
        self.kz = 2.0 * np.pi * np.fft.fftfreq(self.N_z, d=self.dz)

        F = np.fft.fft(np.eye(self.N_z), axis=0) / np.sqrt(self.N_z)
        kz_d1 = self.kz.copy()
        if self.N_z % 2 == 0:
            kz_d1[self.N_z // 2] = 0.0
        self.Dz = (F.conj().T @ np.diag(1j * kz_d1) @ F).real
        self.D2z = (F.conj().T @ np.diag(-(self.kz ** 2)) @ F).real
        self.Tz = -H2M * self.D2z

        self.N_r = int(N_shell + 6) if N_r is None else int(N_r)
        u, w = roots_laguerre(self.N_r)
        self.u, self.w = u, w
        self.r = self.b_perp * np.sqrt(u)
        self.exp_neg_u = np.exp(-u)
        self.W_Q = np.pi * (self.b_perp ** 2) * w * self.dz

        self.P, self.dP_dr, self.T_perp, self.n_nr = {}, {}, {}, {}
        for m in range(self.N_shell + 1):
            n_st = (self.N_shell - m) // 2 + 1
            self.n_nr[m] = n_st
            Pm = np.zeros((self.N_r, n_st))
            dPm = np.zeros((self.N_r, n_st))
            for nr in range(n_st):
                norm = np.exp(0.5 * (gammaln(nr + 1) - gammaln(nr + m + 1)))
                Lv = eval_genlaguerre(nr, m, u)
                Pm[:, nr] = np.sqrt(w) * norm * (u ** (0.5 * m)) * Lv
                dL = -eval_genlaguerre(nr - 1, m + 1, u) if nr >= 1 else np.zeros_like(u)
                dPm[:, nr] = (np.sqrt(w) * norm / self.b_perp) * (
                    (m / np.sqrt(u) - np.sqrt(u)) * (u ** (0.5 * m)) * Lv
                    + 2.0 * (u ** (0.5 * (m + 1))) * dL
                )
            self.P[m], self.dP_dr[m] = Pm, dPm
            Tm = np.zeros((n_st, n_st))
            fac = H2M / (self.b_perp ** 2)
            for nr in range(n_st):
                Tm[nr, nr] = fac * (2 * nr + m + 1)
                if nr + 1 < n_st:
                    off = fac * np.sqrt((nr + 1) * (nr + m + 1))
                    Tm[nr, nr + 1] = Tm[nr + 1, nr] = off
            self.T_perp[m] = Tm

        self.blocks = []
        for k_idx in range(self.N_shell + 1):
            m_up, m_dn = k_idx, k_idx + 1
            n_up = self.n_nr[m_up]
            n_dn = self.n_nr[m_dn] if m_dn <= self.N_shell else 0
            self.blocks.append(dict(
                idx=k_idx, K=k_idx + 0.5, m_up=m_up, m_dn=m_dn,
                n_up=n_up, n_dn=n_dn, D_up=n_up * self.N_z, D=(n_up + n_dn) * self.N_z,
            ))

        p_cut = min(self.N_r, self.N_shell + 2)
        L0 = np.zeros((self.N_r, p_cut))
        d_eL_dr = np.zeros((self.N_r, p_cut))
        for p in range(p_cut):
            Lp = eval_genlaguerre(p, 0, u)
            L0[:, p] = Lp
            dLp = -eval_genlaguerre(p - 1, 1, u) if p >= 1 else np.zeros_like(u)
            d_eL_dr[:, p] = (2.0 * np.sqrt(u) / self.b_perp) * (dLp - Lp)
        proj = (L0.T) * w[None, :]
        self.Dr_Q = d_eL_dr @ proj
        self._build_exact_coulomb(L0, proj)

    def _build_exact_coulomb(self, L0, proj):
        N_r, N_z, dz, b = self.N_r, self.N_z, self.dz, self.b_perp
        M_z = 2 * N_z
        r = self.r
        t_split = 0.6 / dz

        gl_x, gl_w = leggauss(28)
        t_lr = 0.5 * t_split * (gl_x + 1.0)
        w_lr = 0.5 * t_split * gl_w
        lags = np.arange(M_z)
        lags[N_z:] -= M_z
        dz_lags = lags * dz
        dr_diff2 = (r[:, None] - r[None, :]) ** 2
        two_rr = 2.0 * r[:, None] * r[None, :]
        K_lr_real = np.zeros((N_r, N_r, M_z))
        for tq, wq in zip(t_lr, w_lr):
            t2 = tq * tq
            rad_part = np.exp(-t2 * dr_diff2) * ive(0, t2 * two_rr)
            z_part = np.exp(-t2 * (dz_lags ** 2))
            K_lr_real += (wq * 2.0 / np.sqrt(np.pi)) * rad_part[:, :, None] * z_part[None, None, :]
        K_lr_real *= (E2 * self.W_Q)[None, :, None]
        K_lr_fft = np.fft.rfft(K_lr_real, axis=2)

        sx, sw = leggauss(36)
        s_sr = 0.5 * (sx + 1.0)
        ws_sr = 0.5 * sw
        t_sr = t_split / s_sr
        kz_pad = 2.0 * np.pi * np.fft.rfftfreq(M_z, d=dz)
        p_cut = L0.shape[1]
        yx, yw = leggauss(20)
        K_sr_mode_fft = np.zeros((N_r, p_cut, N_z + 1))
        for sq, wsq, tq in zip(s_sr, ws_sr, t_sr):
            t2 = tq * tq
            z_k = np.exp(-(kz_pad ** 2) / (4.0 * t2))
            rad_mat = np.zeros((N_r, p_cut))
            for i in range(N_r):
                rmin = max(0.0, r[i] - 7.0 / tq)
                rmax = r[i] + 7.0 / tq
                rp = 0.5 * (rmax - rmin) * yx + 0.5 * (rmax + rmin)
                wrp = 0.5 * (rmax - rmin) * yw
                up = (rp / b) ** 2
                kern_r = E2 * 2.0 * np.pi * rp * wrp * np.exp(-t2 * (r[i] - rp) ** 2 - up) * ive(0, 2.0 * t2 * r[i] * rp)
                for p in range(p_cut):
                    rad_mat[i, p] = np.sum(kern_r * eval_genlaguerre(p, 0, up))
            K_sr_mode_fft += (wsq * 2.0 / sq) * rad_mat[:, :, None] * z_k[None, None, :]

        self.K_coul_fft = K_lr_fft + np.einsum('ipk,pj->ijk', K_sr_mode_fft, proj)

    def coulomb_potential(self, Q_p):
        M_z = 2 * self.N_z
        Q_pad = np.zeros((self.N_r, M_z))
        Q_pad[:, :self.N_z] = Q_p
        V_fft = np.einsum('ijk,jk->ik', self.K_coul_fft, np.fft.rfft(Q_pad, axis=1))
        return np.fft.irfft(V_fft, n=M_z, axis=1)[:, :self.N_z]

    def neck_pairing_force(self, nu_n_Q, g_n, z_eval=0.0):
        """Evaluate Theorem 2B neck pairing force F_{L,z}^{pair} = |g_n| int_{z=z_eval} |nu_n(r,z)|^2 2pi r dr (vol pairing)."""
        if abs(g_n) < 1e-12:
            return 0.0
        # Exact trigonometric (FFT) interpolation along z at z = z_eval:
        # nu_n_Q(r, z) = (1/N_z) sum_k nu_hat_k exp(i k (z - z[0]))
        nu_hat = np.fft.fft(nu_n_Q, axis=1) / self.N_z
        phase = np.exp(1j * self.kz * (z_eval - self.z[0]))
        nu_Q_neck = nu_hat @ phase
        # int |nu(r, z_eval)|^2 2pi r dr = sum_i (W_Q[i]/dz) * exp(-u_i) * |nu_Q(r_i, z_eval)|^2
        return float(abs(g_n) * np.sum((self.W_Q / self.dz) * self.exp_neg_u * (np.abs(nu_Q_neck) ** 2)))

    def potentials_and_energy(self, dens, g_n, g_p, eta_pair=0.0, use_so=True):
        eu = self.exp_neg_u[:, None]
        Q_n, Q_p = dens['Q_n'], dens['Q_p']
        nn = np.maximum(eu * Q_n, 0.0)
        np_ = np.maximum(eu * Q_p, 0.0)
        n = nn + np_
        n_safe = n + 1e-30
        beta = (nn - np_) / n_safe
        beta2 = beta * beta
        beta4 = beta2 * beta2

        n13 = n_safe ** (1.0 / 3.0)
        n23 = n13 * n13
        n53 = n * n23
        n2 = n * n
        n73 = n2 * n13

        E0 = A0 * n53 + B0 * n2 + C0 * n73
        E1 = A1 * n53 + B1 * n2 + C1 * n73
        E2_t = A2 * n53 + B2 * n2 + C2 * n73
        e_homo = E0 + E1 * beta2 + E2_t * beta4

        dE0 = (5.0 / 3.0) * A0 * n23 + 2.0 * B0 * n + (7.0 / 3.0) * C0 * n * n13
        dE1 = (5.0 / 3.0) * A1 * n23 + 2.0 * B1 * n + (7.0 / 3.0) * C1 * n * n13
        dE2 = (5.0 / 3.0) * A2 * n23 + 2.0 * B2 * n + (7.0 / 3.0) * C2 * n * n13
        dE_dn = dE0 + dE1 * beta2 + dE2 * beta4
        dE_db_n = (2.0 * E1 * beta + 4.0 * E2_t * beta2 * beta) / n_safe
        mask = n > 1e-14
        U_n = np.where(mask, dE_dn + dE_db_n * (1.0 - beta), 0.0)
        U_p = np.where(mask, dE_dn - dE_db_n * (1.0 + beta), 0.0)
        e_homo = np.where(mask, e_homo, 0.0)

        dr_Qn = self.Dr_Q @ Q_n; dr_Qp = self.Dr_Q @ Q_p
        dz_Qn = Q_n @ self.Dz.T; dz_Qp = Q_p @ self.Dz.T
        E_grad = ETA_S * H2M * np.sum(self.W_Q[:, None] * eu * (dr_Qn**2 + dz_Qn**2 + dr_Qp**2 + dz_Qp**2))
        U_n = U_n + (2.0 * ETA_S * H2M / self.W_Q[:, None]) * (
            self.Dr_Q.T @ (self.W_Q[:, None] * eu * dr_Qn) + (self.W_Q[:, None] * eu * dz_Qn) @ self.Dz
        )
        U_p = U_p + (2.0 * ETA_S * H2M / self.W_Q[:, None]) * (
            self.Dr_Q.T @ (self.W_Q[:, None] * eu * dr_Qp) + (self.W_Q[:, None] * eu * dz_Qp) @ self.Dz
        )
        E_homo = np.sum(self.W_Q[:, None] * (Q_n + Q_p) * np.where(mask, e_homo / n_safe, 0.0))

        V_C = self.coulomb_potential(Q_p)
        E_coul_dir = 0.5 * np.sum(self.W_Q[:, None] * Q_p * V_C)
        c_ex = E2 * (3.0 / np.pi) ** (1.0 / 3.0)
        np13 = np.where(np_ > 1e-18, np_ ** (1.0 / 3.0), 0.0)
        E_coul_ex = -0.75 * c_ex * np.sum(self.W_Q[:, None] * Q_p * np13)
        U_p = U_p + V_C - c_ex * np13

        E_so = 0.0
        dn_dr = eu * (dr_Qn + dr_Qp)
        dn_dz = eu * (dz_Qn + dz_Qp)
        curl_j_phi = np.zeros_like(dn_dr)
        Ar_so = np.zeros_like(dn_dr)
        Az_so = np.zeros_like(dn_dr)
        if use_so:
            Jr_Q, Jz_Q = dens['Jr_Q'], dens['Jz_Q']
            E_so = W0_SO * np.sum(self.W_Q[:, None] * (Jr_Q * dn_dr + Jz_Q * dn_dz))
            w_Jr = self.W_Q[:, None] * eu * Jr_Q
            w_Jz = self.W_Q[:, None] * eu * Jz_Q
            U_so = W0_SO * ((self.Dr_Q.T @ w_Jr) / self.W_Q[:, None] + (w_Jz @ self.Dz) / self.W_Q[:, None])
            U_n = U_n + U_so
            U_p = U_p + U_so
            if dens.get('sphi_Q') is not None:
                sphi_Q, jr_Q, jz_Q = dens['sphi_Q'], dens['jr_Q'], dens['jz_Q']
                curl_j_phi = eu * (jr_Q @ self.Dz.T) - eu * (self.Dr_Q @ jz_Q)
                E_so += -W0_SO * np.sum(self.W_Q[:, None] * sphi_Q * curl_j_phi)
                w_sp = self.W_Q[:, None] * eu * sphi_Q
                Ar_so = -W0_SO * (w_sp @ self.Dz) / self.W_Q[:, None]
                Az_so = +W0_SO * (self.Dr_Q.T @ w_sp) / self.W_Q[:, None]

        f_pair = 1.0 - eta_pair * (n / RHO0)
        nu_n = eu * dens['nu_n_Q']; nu_p = eu * dens['nu_p_Q']
        Del_n = -g_n * f_pair * nu_n
        Del_p = -g_p * f_pair * nu_p
        E_pair_n = g_n * np.sum(self.W_Q[:, None] * eu * f_pair * np.abs(dens['nu_n_Q']) ** 2)
        E_pair_p = g_p * np.sum(self.W_Q[:, None] * eu * f_pair * np.abs(dens['nu_p_Q']) ** 2)
        if eta_pair != 0.0:
            U_rearr = -(eta_pair / RHO0) * (g_n * np.abs(nu_n) ** 2 + g_p * np.abs(nu_p) ** 2)
            U_n = U_n + U_rearr
            U_p = U_p + U_rearr

        return dict(
            U_n=U_n, U_p=U_p, dn_dr=dn_dr, dn_dz=dn_dz,
            curl_j_phi=curl_j_phi, Ar_so=Ar_so, Az_so=Az_so,
            Del_n=Del_n, Del_p=Del_p,
            E_homo=E_homo, E_grad=E_grad, E_coul_dir=E_coul_dir, E_coul_ex=E_coul_ex,
            E_so=E_so, E_pair_n=E_pair_n, E_pair_p=E_pair_p,
        )

    def build_h_block(self, blk, U_loc, dn_dr, dn_dz, curl_j_phi=None, Ar_so=None, Az_so=None, use_so=True):
        m_up, m_dn = blk['m_up'], blk['m_dn']
        n_up, n_dn = blk['n_up'], blk['n_dn']
        N_z, D_up, D = self.N_z, blk['D_up'], blk['D']
        D_dn = n_dn * N_z
        has_odd = (
            use_so and (Ar_so is not None)
            and (np.max(np.abs(Ar_so)) + np.max(np.abs(Az_so)) + np.max(np.abs(curl_j_phi)) > 1e-15)
        )
        dtype = np.complex128 if has_odd else np.float64
        H = np.zeros((D, D), dtype=dtype)
        idx_z = np.arange(N_z)

        Pup, dPup = self.P[m_up], self.dP_dr[m_up]
        V_up = U_loc + (W0_SO * m_up * dn_dr / self.r[:, None] if use_so else 0.0)
        H_uu = np.zeros((n_up, N_z, n_up, N_z), dtype=dtype)
        H_uu[:, idx_z, :, idx_z] = np.einsum('ia,ij,ib->jab', Pup, V_up, Pup) + self.T_perp[m_up][None, :, :]
        idx_a = np.arange(n_up)
        H_uu[idx_a, :, idx_a, :] += self.Tz[None, :, :]
        if has_odd:
            H_uu[:, idx_z, :, idx_z] += (-0.5j) * (
                np.einsum('ia,ij,ib->jab', Pup, Ar_so, dPup) - np.einsum('ia,ij,ib->jab', dPup, Ar_so, Pup)
            )
            Maz_uu = np.einsum('ia,ij,ib->abj', Pup, Az_so, Pup)
            H_uu += (-0.5j) * (np.einsum('abj,jk->ajbk', Maz_uu, self.Dz) + np.einsum('jk,abk->ajbk', self.Dz, Maz_uu))
        H[:D_up, :D_up] = H_uu.reshape(D_up, D_up)

        if n_dn > 0:
            Pdn, dPdn = self.P[m_dn], self.dP_dr[m_dn]
            V_dn = U_loc + (-W0_SO * m_dn * dn_dr / self.r[:, None] if use_so else 0.0)
            H_dd = np.zeros((n_dn, N_z, n_dn, N_z), dtype=dtype)
            H_dd[:, idx_z, :, idx_z] = np.einsum('ia,ij,ib->jab', Pdn, V_dn, Pdn) + self.T_perp[m_dn][None, :, :]
            idx_b = np.arange(n_dn)
            H_dd[idx_b, :, idx_b, :] += self.Tz[None, :, :]
            if has_odd:
                H_dd[:, idx_z, :, idx_z] += (-0.5j) * (
                    np.einsum('ia,ij,ib->jab', Pdn, Ar_so, dPdn) - np.einsum('ia,ij,ib->jab', dPdn, Ar_so, Pdn)
                )
                Maz_dd = np.einsum('ia,ij,ib->abj', Pdn, Az_so, Pdn)
                H_dd += (-0.5j) * (np.einsum('abj,jk->ajbk', Maz_dd, self.Dz) + np.einsum('jk,abk->ajbk', self.Dz, Maz_dd))
            H[D_up:, D_up:] = H_dd.reshape(D_dn, D_dn)
            if use_so:
                op_Pup = dPup - (m_up / self.r[:, None]) * Pup
                op_Pdn = dPdn + (m_dn / self.r[:, None]) * Pdn
                M1 = (0.5 * W0_SO) * (
                    -np.einsum('ia,ij,ib->jab', Pup, dn_dz, op_Pdn)
                    + np.einsum('ia,ij,ib->jab', op_Pup, dn_dz, Pdn)
                )
                M2 = (0.5 * W0_SO) * np.einsum('ia,ij,ib->abj', Pup, dn_dr, Pdn)
                H_ud = (np.einsum('abj,jk->ajbk', M2, self.Dz) + np.einsum('jk,abk->ajbk', self.Dz, M2)).astype(dtype)
                H_ud[:, idx_z, :, idx_z] += M1
                if has_odd:
                    H_ud[:, idx_z, :, idx_z] += (+1j * W0_SO) * np.einsum('ia,ij,ib->jab', Pup, curl_j_phi, Pdn)
                H_ud_2d = H_ud.reshape(D_up, D_dn)
                H[:D_up, D_up:] = H_ud_2d
                H[D_up:, :D_up] = H_ud_2d.conj().T
        return H

    def build_Delta_block(self, blk, Del_loc):
        m_up, m_dn, n_up, n_dn = blk['m_up'], blk['m_dn'], blk['n_up'], blk['n_dn']
        N_z, D_up, D = self.N_z, blk['D_up'], blk['D']
        Mat = np.zeros((D, D), dtype=Del_loc.dtype)
        idx_z = np.arange(N_z)
        Pup = self.P[m_up]
        H_uu = np.zeros((n_up, N_z, n_up, N_z), dtype=Del_loc.dtype)
        H_uu[:, idx_z, :, idx_z] = np.einsum('ia,ij,ib->jab', Pup, Del_loc, Pup)
        Mat[:D_up, :D_up] = H_uu.reshape(D_up, D_up)
        if n_dn > 0:
            Pdn = self.P[m_dn]
            H_dd = np.zeros((n_dn, N_z, n_dn, N_z), dtype=Del_loc.dtype)
            H_dd[:, idx_z, :, idx_z] = np.einsum('ia,ij,ib->jab', Pdn, Del_loc, Pdn)
            Mat[D_up:, D_up:] = H_dd.reshape(n_dn * N_z, n_dn * N_z)
        return Mat

    def densities_from_rhokap(self, rhon_l, kapn_l, rhop_l, kapp_l):
        N_r, N_z = self.N_r, self.N_z
        inv_WQ = 2.0 / self.W_Q[:, None]
        inv_WQ1 = 1.0 / self.W_Q[:, None]
        idx_z = np.arange(N_z)
        Q_n = np.zeros((N_r, N_z)); Q_p = np.zeros((N_r, N_z))
        nu_n_Q = np.zeros((N_r, N_z), dtype=complex); nu_p_Q = np.zeros((N_r, N_z), dtype=complex)
        Jr_Q = np.zeros((N_r, N_z)); Jz_Q = np.zeros((N_r, N_z))
        jr_Q = np.zeros((N_r, N_z)); jz_Q = np.zeros((N_r, N_z))
        sphi_Q = np.zeros((N_r, N_z))
        E_kin = 0.0
        for sp_idx, (rho_l, kap_l) in enumerate([(rhon_l, kapn_l), (rhop_l, kapp_l)]):
            for blk, rho, kap in zip(self.blocks, rho_l, kap_l):
                m_up, m_dn, n_up, n_dn, D_up = blk['m_up'], blk['m_dn'], blk['n_up'], blk['n_dn'], blk['D_up']
                Pup, dPup = self.P[m_up], self.dP_dr[m_up]
                ruu = rho[:D_up, :D_up].reshape(n_up, N_z, n_up, N_z)
                kuu = kap[:D_up, :D_up].reshape(n_up, N_z, n_up, N_z)
                ruu_d = ruu[:, idx_z, :, idx_z]; kuu_d = kuu[:, idx_z, :, idx_z]
                E_kin += 2.0 * np.einsum('ab,jba->', self.T_perp[m_up], ruu_d).real
                E_kin += 2.0 * np.einsum('jk,akaj->', self.Tz, ruu).real
                q_u = np.einsum('ia,jab,ib->ij', Pup, ruu_d, Pup).real
                q_blk = inv_WQ * q_u
                nu_blk = inv_WQ1 * np.einsum('ia,jab,ib->ij', Pup, kuu_d, Pup)
                Jr_Q += inv_WQ * (m_up / self.r[:, None]) * q_u
                jr_Q += inv_WQ * np.einsum('ia,jab,ib->ij', dPup, ruu_d, Pup).imag
                jz_Q += inv_WQ * np.einsum('ia,jab,ib->ij', Pup, np.einsum('jk,akbj->jab', self.Dz, ruu), Pup).imag
                if n_dn > 0:
                    Pdn, dPdn = self.P[m_dn], self.dP_dr[m_dn]
                    rdd = rho[D_up:, D_up:].reshape(n_dn, N_z, n_dn, N_z)
                    kdd = kap[D_up:, D_up:].reshape(n_dn, N_z, n_dn, N_z)
                    rdd_d = rdd[:, idx_z, :, idx_z]; kdd_d = kdd[:, idx_z, :, idx_z]
                    E_kin += 2.0 * np.einsum('ab,jba->', self.T_perp[m_dn], rdd_d).real
                    E_kin += 2.0 * np.einsum('jk,akaj->', self.Tz, rdd).real
                    q_d = np.einsum('ia,jab,ib->ij', Pdn, rdd_d, Pdn).real
                    q_blk += inv_WQ * q_d
                    nu_blk += inv_WQ1 * np.einsum('ia,jab,ib->ij', Pdn, kdd_d, Pdn)
                    Jr_Q += inv_WQ * (-m_dn / self.r[:, None]) * q_d
                    jr_Q += inv_WQ * np.einsum('ia,jab,ib->ij', dPdn, rdd_d, Pdn).imag
                    jz_Q += inv_WQ * np.einsum('ia,jab,ib->ij', Pdn, np.einsum('jk,akbj->jab', self.Dz, rdd), Pdn).imag
                    rdu = rho[D_up:, :D_up].reshape(n_dn, N_z, n_up, N_z)
                    rdu_d = rdu[:, idx_z, :, idx_z]
                    op_Pup = dPup - (m_up / self.r[:, None]) * Pup
                    op_Pdn = dPdn + (m_dn / self.r[:, None]) * Pdn
                    Jz_Q += inv_WQ * (
                        -np.einsum('ia,jab,ib->ij', op_Pdn, rdu_d, Pup).real
                        + np.einsum('ia,jab,ib->ij', Pdn, rdu_d, op_Pup).real
                    )
                    Jr_Q += inv_WQ * np.einsum(
                        'ia,jab,ib->ij', Pdn,
                        np.einsum('jk,akbj->jab', self.Dz, rdu) - np.einsum('jk,ajbk->jab', self.Dz, rdu), Pup
                    ).real
                    sphi_Q += (2.0 * inv_WQ) * np.einsum('ia,jab,ib->ij', Pdn, rdu_d, Pup).imag
                if sp_idx == 0:
                    Q_n += q_blk; nu_n_Q += nu_blk
                else:
                    Q_p += q_blk; nu_p_Q += nu_blk
        return dict(Q_n=Q_n, Q_p=Q_p, nu_n_Q=nu_n_Q, nu_p_Q=nu_p_Q,
                    Jr_Q=Jr_Q, Jz_Q=Jz_Q, jr_Q=jr_Q, jz_Q=jz_Q, sphi_Q=sphi_Q, E_kin=E_kin)

    def densities_from_cb(self, phi_n_blks, u_n_blks, v_n_blks, phi_p_blks, u_p_blks, v_p_blks):
        rn = [(p * (np.abs(v) ** 2)[None, :]) @ p.conj().T for p, v in zip(phi_n_blks, v_n_blks)]
        kn = [(p * (u * v)[None, :]) @ p.T for p, u, v in zip(phi_n_blks, u_n_blks, v_n_blks)]
        rp = [(p * (np.abs(v) ** 2)[None, :]) @ p.conj().T for p, v in zip(phi_p_blks, v_p_blks)]
        kp = [(p * (u * v)[None, :]) @ p.T for p, u, v in zip(phi_p_blks, u_p_blks, v_p_blks)]
        return self.densities_from_rhokap(rn, kn, rp, kp)

    def diag_Delta_cb(self, blk, phi_K, Del_loc):
        if phi_K.shape[1] == 0:
            return np.zeros(0, dtype=complex)
        m_up, m_dn, n_up, n_dn, N_z, D_up = blk['m_up'], blk['m_dn'], blk['n_up'], blk['n_dn'], self.N_z, blk['D_up']
        gu = np.einsum('ia,ajq->ijq', self.P[m_up], phi_K[:D_up, :].reshape(n_up, N_z, -1))
        pair_g = gu * gu
        if n_dn > 0:
            gd = np.einsum('ia,ajq->ijq', self.P[m_dn], phi_K[D_up:, :].reshape(n_dn, N_z, -1))
            pair_g = pair_g + gd * gd
        return np.einsum('ij,ijq->q', Del_loc, pair_g.conj())


def solve_static_hfb(bas, N_target, Z_target, g_n=-155.0, g_p=-155.0, eta_pair=0.0, max_iter=60, tol=1e-6):
    A = N_target + Z_target
    R0 = 1.2 * (A ** (1.0 / 3.0))
    R_grid = np.sqrt(bas.r[:, None] ** 2 + bas.z[None, :] ** 2)
    a_init = min(np.sqrt(0.42) * R0, 1.2 * bas.b_perp)
    g_prof = np.exp(bas.u[:, None] - (R_grid / a_init) ** 2)
    norm_g = np.sum(bas.W_Q[:, None] * g_prof)
    dens = dict(
        Q_n=(N_target / norm_g) * g_prof, Q_p=(Z_target / norm_g) * g_prof,
        nu_n_Q=0.015 * (g_prof / np.max(g_prof)) if g_n != 0 else np.zeros_like(g_prof),
        nu_p_Q=0.015 * (g_prof / np.max(g_prof)) if g_p != 0 else np.zeros_like(g_prof),
        Jr_Q=np.zeros_like(g_prof), Jz_Q=np.zeros_like(g_prof),
        jr_Q=np.zeros_like(g_prof), jz_Q=np.zeros_like(g_prof), sphi_Q=np.zeros_like(g_prof),
    )
    lam_n, lam_p, mix = -8.0, -8.0, 0.45

    def step_sp(U_loc, Del_loc, target_num, lam, dn_dr, dn_dz, exact_lam=False):
        h_list = [bas.build_h_block(b, U_loc, dn_dr, dn_dz) for b in bas.blocks]
        D_list = [bas.build_Delta_block(b, Del_loc).real for b in bas.blocks]
        if np.max(np.abs(Del_loc)) <= 1e-8:
            evals_all, evecs_all = [], []
            for hK in h_list:
                ev, ec = np.linalg.eigh(hK)
                evals_all.append(ev); evecs_all.append(ec)
            flat_e = np.sort(np.concatenate(evals_all))
            npairs = int(round(target_num / 2))
            lam_new = 0.5 * (flat_e[npairs - 1] + flat_e[npairs])
            U_b, V_b = [], []
            for ev, ec in zip(evals_all, evecs_all):
                D = len(ev); U_K = np.zeros((D, D)); V_K = np.zeros((D, D))
                occ = ev < lam_new; V_K[:, occ] = ec[:, occ]; U_K[:, ~occ] = ec[:, ~occ]
                U_b.append(U_K); V_b.append(V_K)
            return lam_new, U_b, V_b

        def eval_hfb(lv):
            N_cur, dN_dl, U_b, V_b = 0.0, 0.0, [], []
            for hK, DK in zip(h_list, D_list):
                D = hK.shape[0]
                # Positive-gap HFB matrix H_pos = S H_true S^{-1} with S = diag(I, -I);
                # its E>0 eigenvectors (U, V) yield rho = V^* V^T, kap = V^* U^T satisfying [H_true(lv), R] = 0.
                H = np.zeros((2 * D, 2 * D))
                H[:D, :D] = hK - lv * np.eye(D); H[D:, D:] = -(hK - lv * np.eye(D))
                H[:D, D:] = DK; H[D:, :D] = DK.T
                ev, ec = np.linalg.eigh(H)
                E_qp = ev[D:]; U_K = ec[:D, D:]; V_K = ec[D:, D:]
                v2 = np.sum(V_K ** 2, axis=0)
                N_cur += 2.0 * np.sum(v2)
                dN_dl += 4.0 * np.sum((1.0 - v2) * v2 / np.maximum(E_qp, 0.05))
                U_b.append(U_K); V_b.append(V_K)
            return N_cur, dN_dl, U_b, V_b

        N_cur, dN_dl, U_b, V_b = eval_hfb(lam)
        dN = target_num - N_cur
        tol_N = 1e-5 if exact_lam else 0.05
        if abs(dN) > tol_N:
            if abs(dN) > 0.5:
                flat_e = np.sort(np.concatenate([np.linalg.eigvalsh(hK) for hK in h_list]))
                npairs = int(round(target_num / 2))
                lam = 0.5 * (flat_e[npairs - 1] + flat_e[npairs])
                N_cur, dN_dl, U_b, V_b = eval_hfb(lam); dN = target_num - N_cur
            lo, hi = None, None
            for _ in range(12 if exact_lam else 3):
                if abs(dN) < tol_N: break
                if dN > 0: lo = lam
                else: hi = lam
                if lo is not None and hi is not None:
                    cand = lam + dN / max(dN_dl, 0.2)
                    lam = cand if (lo + 0.05 * (hi - lo) < cand < hi - 0.05 * (hi - lo)) else 0.5 * (lo + hi)
                else:
                    lam += np.clip(dN / max(dN_dl, 0.5), -1.5, 1.5)
                N_cur, dN_dl, U_b, V_b = eval_hfb(lam); dN = target_num - N_cur
        return lam, U_b, V_b

    for it in range(max_iter):
        pots = bas.potentials_and_energy(dens, g_n, g_p, eta_pair=eta_pair)
        ex_l = (it < 4 or it % 10 == 0)
        lam_n, Un, Vn = step_sp(pots['U_n'], pots['Del_n'].real, N_target, lam_n, pots['dn_dr'], pots['dn_dz'], exact_lam=ex_l)
        lam_p, Up, Vp = step_sp(pots['U_p'], pots['Del_p'].real, Z_target, lam_p, pots['dn_dr'], pots['dn_dz'], exact_lam=ex_l)
        rn = [V.conj() @ V.T for V in Vn]; kn = [V.conj() @ U.T for U, V in zip(Un, Vn)]
        rp = [V.conj() @ V.T for V in Vp]; kp = [V.conj() @ U.T for U, V in zip(Up, Vp)]
        new_d = bas.densities_from_rhokap(rn, kn, rp, kp)
        eu = bas.exp_neg_u[:, None]
        err = (np.max(np.abs(eu * (new_d['Q_n'] - dens['Q_n']))) + np.max(np.abs(eu * (new_d['Q_p'] - dens['Q_p'])))
               + np.max(np.abs(eu * (new_d['nu_n_Q'] - dens['nu_n_Q']))) + np.max(np.abs(eu * (new_d['nu_p_Q'] - dens['nu_p_Q']))))
        for key in ['Q_n', 'Q_p', 'nu_n_Q', 'nu_p_Q', 'Jr_Q', 'Jz_Q']:
            dens[key] = (1.0 - mix) * dens[key] + mix * new_d[key].real
        if err < tol and it > 8: break

    pots = bas.potentials_and_energy(dens, g_n, g_p, eta_pair=eta_pair)
    lam_n, Un, Vn = step_sp(pots['U_n'], pots['Del_n'].real, N_target, lam_n, pots['dn_dr'], pots['dn_dz'], exact_lam=True)
    lam_p, Up, Vp = step_sp(pots['U_p'], pots['Del_p'].real, Z_target, lam_p, pots['dn_dr'], pots['dn_dz'], exact_lam=True)
    rn = [V.conj() @ V.T for V in Vn]; kn = [V.conj() @ U.T for U, V in zip(Un, Vn)]
    rp = [V.conj() @ V.T for V in Vp]; kp = [V.conj() @ U.T for U, V in zip(Up, Vp)]
    final_d = bas.densities_from_rhokap(rn, kn, rp, kp)
    pots = bas.potentials_and_energy(final_d, g_n, g_p, eta_pair=eta_pair)
    E_tot = (final_d['E_kin'] + pots['E_homo'] + pots['E_grad'] + pots['E_coul_dir']
             + pots['E_coul_ex'] + pots['E_so'] + pots['E_pair_n'] + pots['E_pair_p'])
    N_chk = float(np.sum(bas.W_Q[:, None] * final_d['Q_n']))
    Z_chk = float(np.sum(bas.W_Q[:, None] * final_d['Q_p']))
    r_p = float(np.sqrt(np.sum(bas.W_Q[:, None] * final_d['Q_p'] * (bas.r[:, None] ** 2 + bas.z[None, :] ** 2)) / Z_chk))
    Del_n = float(np.sum(bas.W_Q[:, None] * final_d['Q_n'] * np.abs(pots['Del_n'])) / N_chk)
    Del_p = float(np.sum(bas.W_Q[:, None] * final_d['Q_p'] * np.abs(pots['Del_p'])) / Z_chk)
    return dict(E_tot=float(E_tot), r_p=r_p, Del_n=Del_n, Del_p=Del_p,
                Un=Un, Vn=Vn, Up=Up, Vp=Vp, dens=final_d, pots=pots,
                lam_n=float(lam_n), lam_p=float(lam_p), N=N_target, Z=Z_target)


def solve_static_hfbcs(bas, N_target, Z_target, g_n=-244.0, g_p=-244.0, eta_pair=0.0,
                       max_iter=80, tol=1e-6, E_win=0.0):
    A = N_target + Z_target
    R0 = 1.2 * (A ** (1.0 / 3.0))
    R_grid = np.sqrt(bas.r[:, None] ** 2 + bas.z[None, :] ** 2)
    a_init = min(np.sqrt(0.42) * R0, 1.2 * bas.b_perp)
    g_prof = np.exp(bas.u[:, None] - (R_grid / a_init) ** 2)
    norm_g = np.sum(bas.W_Q[:, None] * g_prof)
    dens = dict(
        Q_n=(N_target / norm_g) * g_prof, Q_p=(Z_target / norm_g) * g_prof,
        nu_n_Q=0.015 * (g_prof / np.max(g_prof)) if g_n != 0 else np.zeros_like(g_prof),
        nu_p_Q=0.015 * (g_prof / np.max(g_prof)) if g_p != 0 else np.zeros_like(g_prof),
        Jr_Q=np.zeros_like(g_prof), Jz_Q=np.zeros_like(g_prof),
        jr_Q=np.zeros_like(g_prof), jz_Q=np.zeros_like(g_prof), sphi_Q=np.zeros_like(g_prof),
    )
    lam_n, lam_p, mix = -5.0, -8.0, 0.5

    def bcs_step(U_loc, Del_loc, target_num, dn_dr, dn_dz):
        evals_l, evecs_l, D_l = [], [], []
        for blk in bas.blocks:
            ev, ec = np.linalg.eigh(bas.build_h_block(blk, U_loc, dn_dr, dn_dz))
            Da = bas.diag_Delta_cb(blk, ec.astype(complex), Del_loc).real
            if E_win is not None:
                Da = np.where(ev < E_win, Da, 0.0)
            evals_l.append(ev); evecs_l.append(ec.astype(complex)); D_l.append(Da)
        ev_all = np.concatenate(evals_l); D_all = np.concatenate(D_l)
        if np.max(np.abs(D_all)) < 1e-8:
            s_ev = np.sort(ev_all); npairs = int(round(target_num / 2))
            lam = 0.5 * (s_ev[npairs - 1] + s_ev[npairs])
            u_l = [np.where(ev < lam, 0.0, 1.0).astype(complex) for ev in evals_l]
            v_l = [np.where(ev < lam, 1.0, 0.0).astype(complex) for ev in evals_l]
            return lam, evecs_l, u_l, v_l
        lo, hi = np.min(ev_all) - 20.0, np.max(ev_all) + 20.0
        for _ in range(60):
            mid = 0.5 * (lo + hi); xi = ev_all - mid; E_q = np.sqrt(xi ** 2 + D_all ** 2)
            if np.sum(1.0 - xi / np.maximum(E_q, 1e-12)) < target_num: lo = mid
            else: hi = mid
        lam = 0.5 * (lo + hi)
        u_l, v_l = [], []
        for ev, Da in zip(evals_l, D_l):
            xi = ev - lam; E_q = np.sqrt(xi ** 2 + Da ** 2)
            v2 = np.clip(0.5 * (1.0 - xi / np.maximum(E_q, 1e-12)), 0.0, 1.0)
            v_l.append((np.sqrt(v2) * np.where(Da >= 0, 1.0, -1.0)).astype(complex))
            u_l.append(np.sqrt(1.0 - v2).astype(complex))
        return lam, evecs_l, u_l, v_l

    for it in range(max_iter):
        pots = bas.potentials_and_energy(dens, g_n, g_p, eta_pair=eta_pair)
        lam_n, pn, un, vn = bcs_step(pots['U_n'], pots['Del_n'].real, N_target, pots['dn_dr'], pots['dn_dz'])
        lam_p, pp, up, vp = bcs_step(pots['U_p'], pots['Del_p'].real, Z_target, pots['dn_dr'], pots['dn_dz'])
        new_d = bas.densities_from_cb(pn, un, vn, pp, up, vp)
        eu = bas.exp_neg_u[:, None]
        err = (np.max(np.abs(eu * (new_d['Q_n'] - dens['Q_n']))) + np.max(np.abs(eu * (new_d['Q_p'] - dens['Q_p'])))
               + np.max(np.abs(eu * (new_d['nu_n_Q'] - dens['nu_n_Q']))) + np.max(np.abs(eu * (new_d['nu_p_Q'] - dens['nu_p_Q']))))
        for key in ['Q_n', 'Q_p', 'nu_n_Q', 'nu_p_Q', 'Jr_Q', 'Jz_Q']:
            dens[key] = (1.0 - mix) * dens[key] + mix * new_d[key].real
        if err < tol and it > 8: break

    pots = bas.potentials_and_energy(dens, g_n, g_p, eta_pair=eta_pair)
    lam_n, pn, un, vn = bcs_step(pots['U_n'], pots['Del_n'].real, N_target, pots['dn_dr'], pots['dn_dz'])
    lam_p, pp, up, vp = bcs_step(pots['U_p'], pots['Del_p'].real, Z_target, pots['dn_dr'], pots['dn_dz'])
    Un = [p * u[None, :] for p, u in zip(pn, un)]; Vn = [p.conj() * v.conj()[None, :] for p, v in zip(pn, vn)]
    Up = [p * u[None, :] for p, u in zip(pp, up)]; Vp = [p.conj() * v.conj()[None, :] for p, v in zip(pp, vp)]
    final_d = bas.densities_from_cb(pn, un, vn, pp, up, vp)
    pots = bas.potentials_and_energy(final_d, g_n, g_p, eta_pair=eta_pair)
    E_tot = (final_d['E_kin'] + pots['E_homo'] + pots['E_grad'] + pots['E_coul_dir']
             + pots['E_coul_ex'] + pots['E_so'] + pots['E_pair_n'] + pots['E_pair_p'])
    r_p = float(np.sqrt(np.sum(bas.W_Q[:, None] * final_d['Q_p'] * (bas.r[:, None] ** 2 + bas.z[None, :] ** 2)) / Z_target))
    Del_n = float(np.sum(bas.W_Q[:, None] * final_d['Q_n'] * np.abs(pots['Del_n'])) / N_target)
    Del_p = float(np.sum(bas.W_Q[:, None] * final_d['Q_p'] * np.abs(pots['Del_p'])) / Z_target)
    return dict(E_tot=float(E_tot), r_p=r_p, Del_n=Del_n, Del_p=Del_p,
                Un=Un, Vn=Vn, Up=Up, Vp=Vp, dens=final_d, pots=pots,
                lam_n=float(lam_n), lam_p=float(lam_p), N=N_target, Z=Z_target)


def hfb_to_canonical(U_blks, V_blks):
    phi_blks, u_blks, v_blks = [], [], []
    for U_K, V_K in zip(U_blks, V_blks):
        rho = 0.5 * ((V_K.conj() @ V_K.T).real + (V_K.conj() @ V_K.T).real.T)
        kap = 0.5 * ((V_K.conj() @ U_K.T).real + (V_K.conj() @ U_K.T).real.T)
        _, phi = np.linalg.eigh(rho + 1.234567e-3 * kap)
        n_diag = np.clip(np.diag(phi.T @ rho @ phi), 0.0, 1.0)
        kap_diag = np.diag(phi.T @ kap @ phi)
        order = np.argsort(-n_diag)
        phi, n_diag, kap_diag = phi[:, order], n_diag[order], kap_diag[order]
        v_amp = np.sqrt(n_diag) * np.where(kap_diag >= 0.0, 1.0, -1.0)
        u_amp = np.sqrt(np.maximum(1.0 - n_diag, 0.0))
        phi_blks.append(phi.astype(complex)); u_blks.append(u_amp.astype(complex)); v_blks.append(v_amp.astype(complex))
    return phi_blks, u_blks, v_blks


# =============================================================================
# Dynamics & Exact Double Particle-Number Projection
# =============================================================================
def embed_canonical(bas_s, bas_b, phi_s, u_s, v_s, z_shift, q_boost, gauge_phi=0.0, n_cut=1e-8):
    j0 = int(round((bas_s.z[0] + z_shift - bas_b.z[0]) / bas_b.dz))
    assert 0 <= j0 and j0 + bas_s.N_z <= bas_b.N_z
    phase_z = np.exp(1j * q_boost * bas_b.z)
    out_phi, out_u, out_v = [], [], []
    for bs, bb, phi_K, u_K, v_K in zip(bas_s.blocks, bas_b.blocks, phi_s, u_s, v_s):
        keep = np.where(np.abs(v_K) ** 2 > n_cut)[0]
        M = len(keep)
        n_up, n_dn, D_up_s, D_up_b, D_b = bb['n_up'], bb['n_dn'], bs['D_up'], bb['D_up'], bb['D']
        phi_emb = np.zeros((D_b, M), dtype=np.complex128)
        if M > 0:
            pu_b = np.zeros((n_up, bas_b.N_z, M), dtype=np.complex128)
            pu_b[:, j0:j0 + bas_s.N_z, :] = phi_K[:D_up_s, keep].reshape(n_up, bas_s.N_z, M)
            phi_emb[:D_up_b, :] = (pu_b * phase_z[None, :, None]).reshape(D_up_b, M)
            if n_dn > 0:
                pd_b = np.zeros((n_dn, bas_b.N_z, M), dtype=np.complex128)
                pd_b[:, j0:j0 + bas_s.N_z, :] = phi_K[D_up_s:, keep].reshape(n_dn, bas_s.N_z, M)
                phi_emb[D_up_b:, :] = (pd_b * phase_z[None, :, None]).reshape(n_dn * bas_b.N_z, M)
        out_phi.append(phi_emb)
        out_u.append(u_K[keep].astype(np.complex128))
        out_v.append((v_K[keep] * np.exp(1j * gauge_phi)).astype(np.complex128))
    return out_phi, out_u, out_v


def build_two_nucleus_init(bas_s, bas_b, res1, res2, R0, E_cm, gauge_phi=0.0, n_cut=1e-8, basis_rot_deg=0.0):
    A1, A2 = res1['N'] + res1['Z'], res2['N'] + res2['Z']
    A_tot = A1 + A2
    z1 = round((-(A2 / A_tot) * R0) / bas_b.dz) * bas_b.dz
    z2 = round((+(A1 / A_tot) * R0) / bas_b.dz) * bas_b.dz
    R_actual = z2 - z1
    V_point = E2 * res1['Z'] * res2['Z'] / R_actual
    E_boost = max(E_cm - V_point, 0.01)
    mu_A = (A1 * A2) / A_tot
    k_rel = np.sqrt(E_boost / (H2M * mu_A))
    q1, q2 = (A2 / A_tot) * k_rel, (A1 / A_tot) * k_rel

    pn1, un1, vn1 = hfb_to_canonical(res1['Un'], res1['Vn'])
    pp1, up1, vp1 = hfb_to_canonical(res1['Up'], res1['Vp'])
    pn2, un2, vn2 = hfb_to_canonical(res2['Un'], res2['Vn'])
    pp2, up2, vp2 = hfb_to_canonical(res2['Up'], res2['Vp'])

    p1n, u1n, v1n = embed_canonical(bas_s, bas_b, pn1, un1, vn1, z1, +q1, 0.0, n_cut=n_cut)
    p2n, u2n, v2n = embed_canonical(bas_s, bas_b, pn2, un2, vn2, z2, -q2, gauge_phi, n_cut=n_cut)
    p1p, u1p, v1p = embed_canonical(bas_s, bas_b, pp1, up1, vp1, z1, +q1, 0.0, n_cut=n_cut)
    p2p, u2p, v2p = embed_canonical(bas_s, bas_b, pp2, up2, vp2, z2, -q2, gauge_phi, n_cut=n_cut)

    rot_rad = np.deg2rad(basis_rot_deg)
    max_rot_err = 0.0

    def combine(p1_l, u1_l, v1_l, p2_l, u2_l, v2_l):
        nonlocal max_rot_err
        pa, ua, va, oa, r_l, k_l = [], [], [], [], [], []
        for blk, p1, u1, v1, p2, u2, v2 in zip(bas_b.blocks, p1_l, u1_l, v1_l, p2_l, u2_l, v2_l):
            D = blk['D']
            P_comb = np.hstack([p1, p2]) if (p1.shape[1] + p2.shape[1]) > 0 else np.zeros((D, 0), dtype=np.complex128)
            u_c = np.concatenate([u1, u2]); v_c = np.concatenate([v1, v2])
            orig = np.concatenate([np.ones(len(u1), dtype=int), 2 * np.ones(len(u2), dtype=int)])
            if P_comb.shape[1] > 0:
                S = P_comb.conj().T @ P_comb
                ev, ec = np.linalg.eigh(S)
                P_orth = P_comb @ ((ec / np.sqrt(np.maximum(ev, 1e-12))[None, :]) @ ec.conj().T)
            else:
                P_orth = P_comb
            rho_ref = (P_orth * (np.abs(v_c) ** 2)[None, :]) @ P_orth.conj().T
            kap_ref = (P_orth * (u_c * v_c)[None, :]) @ P_orth.T

            # Optional exact canonical-basis rotation on degenerate identical-nucleus L/R orbital pairs:
            if abs(rot_rad) > 1e-12 and p1.shape[1] > 0 and p1.shape[1] == p2.shape[1]:
                M1 = p1.shape[1]
                # Absorb relative gauge phase into R orbitals so u*v is identical across L/R pairs:
                P_ph = P_orth.copy()
                v_ph = v_c.copy()
                P_ph[:, M1:] *= np.exp(0.5j * gauge_phi)
                v_ph[M1:] *= np.exp(-1.0j * gauge_phi)
                ct, st = np.cos(rot_rad), np.sin(rot_rad)
                P_rot = P_ph.copy()
                P_rot[:, :M1] = ct * P_ph[:, :M1] + st * P_ph[:, M1:]
                P_rot[:, M1:] = -st * P_ph[:, :M1] + ct * P_ph[:, M1:]
                r_chk = (P_rot * (np.abs(v_ph) ** 2)[None, :]) @ P_rot.conj().T
                k_chk = (P_rot * (u_c * v_ph)[None, :]) @ P_rot.T
                max_rot_err = max(max_rot_err, float(np.max(np.abs(r_chk - rho_ref))),
                                  float(np.max(np.abs(k_chk - kap_ref))))
                P_orth, v_c = P_rot, v_ph

            pa.append(P_orth); ua.append(u_c); va.append(v_c); oa.append(orig)
            r_l.append(rho_ref); k_l.append(kap_ref)
        return pa, ua, va, oa, r_l, k_l

    sn = combine(p1n, u1n, v1n, p2n, u2n, v2n)
    sp = combine(p1p, u1p, v1p, p2p, u2p, v2p)
    return dict(
        R_actual=R_actual, E_cm=E_cm, gauge_phi=gauge_phi, max_rot_err=max_rot_err,
        N1=res1['N'], Z1=res1['Z'], N2=res2['N'], Z2=res2['Z'],
        phi_n=sn[0], u_n=sn[1], v_n=sn[2], orig_n=sn[3], rhon=sn[4], kapn=sn[5],
        phi_p=sp[0], u_p=sp[1], v_p=sp[2], orig_p=sp[3], rhop=sp[4], kapp=sp[5],
    )


def rhokap_to_uv(rho_blks, kap_blks):
    U_l, V_l, max_idem = [], [], 0.0
    for rho, kap in zip(rho_blks, kap_blks):
        D = rho.shape[0]
        R = np.empty((2 * D, 2 * D), dtype=np.complex128)
        R[:D, :D] = rho; R[:D, D:] = kap; R[D:, :D] = kap.conj(); R[D:, D:] = np.eye(D) - rho.conj()
        R = 0.5 * (R + R.conj().T)
        ev, ec = np.linalg.eigh(R)
        max_idem = max(max_idem, float(np.max(np.abs(ev[:D]))), float(np.max(np.abs(ev[D:] - 1.0))))
        V_l.append(ec[:D, D:].conj()); U_l.append(ec[D:, D:].conj())
    return U_l, V_l, max_idem


def double_number_projection(bas, state_type, a, b, c=None, z_cut=0.0, N_tot_proj=44, M_theta=32, M_phi=12):
    mask_L = (bas.z < z_cut).astype(np.float64)
    thetas = 2.0 * np.pi * np.arange(M_theta) / M_theta
    phis = np.pi * np.arange(M_phi) / M_phi
    eth_m1 = np.exp(1j * thetas) - 1.0
    ethc_m1 = np.exp(-1j * thetas) - 1.0
    Z_grid = np.ones((M_phi, M_theta), dtype=np.complex128)

    if state_type == 'tdhfb':
        for blk, U_K, V_K in zip(bas.blocks, a, b):
            m_vec = np.tile(mask_L, blk['n_up'] + blk['n_dn'])
            U_all = U_K.conj().T @ U_K; V_all = V_K.conj().T @ V_K
            U_L = (U_K * m_vec[:, None]).conj().T @ U_K
            V_L = (V_K * m_vec[:, None]).conj().T @ V_K
            n_Lm, D = np.sum(m_vec), blk['D']
            U_th = U_all[None, :, :] + ethc_m1[:, None, None] * U_L[None, :, :]
            V_th = V_all[None, :, :] + eth_m1[:, None, None] * V_L[None, :, :]
            phase_th = np.exp(1j * thetas * n_Lm)
            for ip, ph in enumerate(phis):
                ep, em = np.exp(1j * ph), np.exp(-1j * ph)
                Z_grid[ip, :] *= np.exp(1j * ph * D) * phase_th * np.linalg.det(em * U_th + ep * V_th)
    else:
        for blk, phi_K, u_K, v_K in zip(bas.blocks, a, b, c):
            M = phi_K.shape[1]
            if M == 0:
                continue
            m_vec = np.tile(mask_L, blk['n_up'] + blk['n_dn'])
            O_L = (phi_K * m_vec[:, None]).conj().T @ phi_K
            I_M = np.eye(M, dtype=np.complex128)
            du_c, du = np.diag(u_K.conj()), np.diag(u_K)
            dv_c, dv = np.diag(v_K.conj()), np.diag(v_K)
            R0 = I_M[None, :, :] + eth_m1[:, None, None] * O_L[None, :, :]
            B_batch = np.empty((M_theta, 2 * M, 2 * M), dtype=np.complex128)
            B_batch[:, :M, :M] = du_c[None, :, :]
            B_batch[:, M:, M:] = du[None, :, :]
            dv_c_R0 = -dv_c[None, :, :] @ R0
            dv_R0T = dv[None, :, :] @ np.swapaxes(R0, 1, 2)
            for ip, ph in enumerate(phis):
                ep = np.exp(1j * ph)
                B_batch[:, :M, M:] = ep * dv_c_R0
                B_batch[:, M:, :M] = ep * dv_R0T
                Z_grid[ip, :] *= np.linalg.det(B_batch)

    w_phi = np.exp(-1j * phis * N_tot_proj) / M_phi
    Z_proj = w_phi @ Z_grid
    P_N0 = Z_proj[0].real
    P_double = (np.fft.fft(Z_proj) / M_theta).real / max(P_N0, 1e-15)
    return dict(P_double=P_double, P_N0=float(P_N0))


def _apply_D_left(bas, blk, D_uu, D_dd, X):
    n_up, n_dn, N_z, D_up = blk['n_up'], blk['n_dn'], bas.N_z, blk['D_up']
    M = X.shape[1]
    out = np.empty_like(X)
    out[:D_up, :] = (D_uu @ X[:D_up, :].reshape(n_up, N_z, M).transpose(1, 0, 2)).transpose(1, 0, 2).reshape(D_up, M)
    if n_dn > 0:
        out[D_up:, :] = (D_dd @ X[D_up:, :].reshape(n_dn, N_z, M).transpose(1, 0, 2)).transpose(1, 0, 2).reshape(n_dn * N_z, M)
    return out


def _rhokap_rhs(bas, rhon, kapn, rhop, kapp, g_n, g_p, eta_pair):
    dens = bas.densities_from_rhokap(rhon, kapn, rhop, kapp)
    pots = bas.potentials_and_energy(dens, g_n, g_p, eta_pair=eta_pair)
    fac = -1j / HBARC
    idx_z = np.arange(bas.N_z)
    out_dr, out_dk = [[], []], [[], []]
    for sp, (U_l, Del_l, rl, kl) in enumerate([
        (pots['U_n'], pots['Del_n'], rhon, kapn),
        (pots['U_p'], pots['Del_p'], rhop, kapp),
    ]):
        for blk, rho, kap in zip(bas.blocks, rl, kl):
            hK = bas.build_h_block(blk, U_l, pots['dn_dr'], pots['dn_dz'],
                                   pots['curl_j_phi'], pots['Ar_so'], pots['Az_so']).astype(np.complex128)
            A = hK @ rho
            if np.max(np.abs(kap)) < 1e-11 and np.max(np.abs(Del_l)) < 1e-11:
                drho = fac * (A - A.conj().T)
                dkap = np.zeros_like(kap)
            else:
                n_up, n_dn, N_z, D_up = blk['n_up'], blk['n_dn'], bas.N_z, blk['D_up']
                Pup = bas.P[blk['m_up']]
                D_uu = np.einsum('ia,ij,ib->jab', Pup, Del_l, Pup)
                D_dd = np.einsum('ia,ij,ib->jab', bas.P[blk['m_dn']], Del_l, bas.P[blk['m_dn']]) if n_dn > 0 else None
                B = hK @ kap
                C = _apply_D_left(bas, blk, D_uu, D_dd, kap.conj())
                Dm = _apply_D_left(bas, blk, D_uu, D_dd, rho.conj())
                drho = fac * ((A - A.conj().T) + (C.conj().T - C))
                dkap = fac * ((B + B.T) + (Dm + Dm.T))
                dkap[:D_up, :D_up].reshape(n_up, N_z, n_up, N_z)[:, idx_z, :, idx_z] -= fac * D_uu
                if n_dn > 0:
                    dkap[D_up:, D_up:].reshape(n_dn, N_z, n_dn, N_z)[:, idx_z, :, idx_z] -= fac * D_dd
            out_dr[sp].append(drho); out_dk[sp].append(dkap)
    return out_dr[0], out_dk[0], out_dr[1], out_dk[1], dens, pots


def _taylor4_phi(H_l, phi_l, eta_l, dt):
    c = -1j * dt / HBARC
    out = []
    for hK, phi, eta in zip(H_l, phi_l, eta_l):
        if phi.shape[1] == 0:
            out.append(phi.copy()); continue
        p_out = phi.copy(); dp = phi
        for k in range(1, 7):
            dp = (c / k) * (hK @ dp - dp * eta[None, :])
            p_out += dp
        out.append(p_out)
    return out


def _exact_2x2_uv(u_l, v_l, eta_l, D_l, dt):
    un, vn = [], []
    for u, v, eta, Del in zip(u_l, v_l, eta_l, D_l):
        if len(u) == 0:
            un.append(u.copy()); vn.append(v.copy()); continue
        vc = v.conj()
        Om = np.sqrt(eta ** 2 + np.abs(Del) ** 2)
        ang = Om * dt / HBARC
        ca = np.cos(ang)
        sa = np.where(Om > 1e-14, np.sin(ang) / np.maximum(Om, 1e-30), dt / HBARC)
        un.append(ca * u - 1j * sa * (eta * u + Del * vc))
        vn.append((ca * vc - 1j * sa * (Del.conj() * u - eta * vc)).conj())
    return un, vn


def run_collision(bas, init, method, g_n, g_p, eta_pair=0.0, dt=0.7, t_max=550.0,
                  stop_R=14.6, sample_every=10, compute_defects=False):
    n_steps = int(round(t_max / dt))
    N1, Z1, N2, Z2 = init['N1'], init['Z1'], init['N2'], init['Z2']
    A_tot = N1 + Z1 + N2 + Z2
    W = bas.W_Q[:, None]

    if method == 'tdhfb':
        rhon = [x.copy() for x in init['rhon']]; kapn = [x.copy() for x in init['kapn']]
        rhop = [x.copy() for x in init['rhop']]; kapp = [x.copy() for x in init['kapp']]
    else:
        phi_n = [x.copy() for x in init['phi_n']]; u_n = [x.copy() for x in init['u_n']]; v_n = [x.copy() for x in init['v_n']]
        phi_p = [x.copy() for x in init['phi_p']]; u_p = [x.copy() for x in init['u_p']]; v_p = [x.copy() for x in init['v_p']]
        if method == 'tdhf':
            g_n, g_p = 0.0, 0.0

    G_mn = G_mp = 0.0
    w_mn = w_mp = None
    if method == 'cb_monopole':
        d0 = bas.densities_from_cb(phi_n, u_n, v_n, phi_p, u_p, v_p)
        p0 = bas.potentials_and_energy(d0, g_n, g_p, eta_pair=eta_pair)
        w_mn = [np.ones(len(u)) for u in u_n] if sum(len(u) for u in u_n) <= 40 else [(np.abs(u * v) > 2e-2).astype(float) for u, v in zip(u_n, v_n)]
        w_mp = [np.ones(len(u)) for u in u_p] if sum(len(u) for u in u_p) <= 40 else [(np.abs(u * v) > 2e-2).astype(float) for u, v in zip(u_p, v_p)]
        s1n = sum(np.sum((w * np.abs(u * v))[o == 1]) for w, u, v, o in zip(w_mn, u_n, v_n, init['orig_n']))
        s2n = sum(np.sum((w * np.abs(u * v))[o == 2]) for w, u, v, o in zip(w_mn, u_n, v_n, init['orig_n']))
        s1p = sum(np.sum((w * np.abs(u * v))[o == 1]) for w, u, v, o in zip(w_mp, u_p, v_p, init['orig_p']))
        s2p = sum(np.sum((w * np.abs(u * v))[o == 2]) for w, u, v, o in zip(w_mp, u_p, v_p, init['orig_p']))
        msf_n = (bas.z < 0.0) if s1n >= s2n else (bas.z >= 0.0)
        msf_p = (bas.z < 0.0) if s1p >= s2p else (bas.z >= 0.0)
        if max(s1n, s2n) > 1e-4:
            Dn_sf = np.sum(W * d0['Q_n'][:, msf_n] * np.abs(p0['Del_n'][:, msf_n])) / max(np.sum(W * d0['Q_n'][:, msf_n]), 1e-12)
            G_mn = -Dn_sf / max(s1n, s2n)
        if max(s1p, s2p) > 1e-4:
            Dp_sf = np.sum(W * d0['Q_p'][:, msf_p] * np.abs(p0['Del_p'][:, msf_p])) / max(np.sum(W * d0['Q_p'][:, msf_p]), 1e-12)
            G_mp = -Dp_sf / max(s1p, s2p)

    def get_cb_dp(pn, un, vn, pp, up, vp):
        d = bas.densities_from_cb(pn, un, vn, pp, up, vp)
        p = bas.potentials_and_energy(d, g_n, g_p, eta_pair=eta_pair)
        if method == 'cb_monopole':
            Kn = sum(np.sum(w * u * v) for w, u, v in zip(w_mn, un, vn))
            Kp = sum(np.sum(w * u * v) for w, u, v in zip(w_mp, up, vp))
            p['E_pair_n'] = G_mn * (np.abs(Kn) ** 2); p['E_pair_p'] = G_mp * (np.abs(Kp) ** 2)
            p['Del_mono_n'] = -G_mn * Kn; p['Del_mono_p'] = -G_mp * Kp
        return d, p

    def build_H(pots):
        Hn = [bas.build_h_block(b, pots['U_n'], pots['dn_dr'], pots['dn_dz'], pots['curl_j_phi'], pots['Ar_so'], pots['Az_so']) for b in bas.blocks]
        Hp = [bas.build_h_block(b, pots['U_p'], pots['dn_dr'], pots['dn_dz'], pots['curl_j_phi'], pots['Ar_so'], pots['Az_so']) for b in bas.blocks]
        return Hn, Hp

    def get_eta_D(Hn, Hp, pots, pn, pp):
        en = [np.sum(p.conj() * (h @ p), axis=0).real if p.shape[1] > 0 else np.zeros(0) for h, p in zip(Hn, pn)]
        ep = [np.sum(p.conj() * (h @ p), axis=0).real if p.shape[1] > 0 else np.zeros(0) for h, p in zip(Hp, pp)]
        if method == 'cb_local':
            Dn = [bas.diag_Delta_cb(b, p, pots['Del_n']) for b, p in zip(bas.blocks, pn)]
            Dp = [bas.diag_Delta_cb(b, p, pots['Del_p']) for b, p in zip(bas.blocks, pp)]
        elif method == 'cb_monopole':
            Dn = [w * pots['Del_mono_n'] for w in w_mn]; Dp = [w * pots['Del_mono_p'] for w in w_mp]
        else:
            Dn = [np.zeros(p.shape[1], dtype=complex) for p in pn]; Dp = [np.zeros(p.shape[1], dtype=complex) for p in pp]
        return en, ep, Dn, Dp

    def cb_defects(Hn, Hp, pots):
        dE = dPz = dzdef = 0.0
        for Hl, Dloc, pl, ul, vl in [(Hn, pots['Del_n'], phi_n, u_n, v_n), (Hp, pots['Del_p'], phi_p, u_p, v_p)]:
            for blk, hK, phi_K, u_K, v_K in zip(bas.blocks, Hl, pl, ul, vl):
                if phi_K.shape[1] == 0: continue
                kap = u_K * v_K
                DK = bas.build_Delta_block(blk, Dloc)
                Dd = np.diag(phi_K.conj().T @ DK @ phi_K.conj())
                dn_dt = (2.0 / HBARC) * np.imag(Dd.conj() * kap)
                eta_a = np.sum(phi_K.conj() * (hK @ phi_K), axis=0).real
                tr_h = np.sum(kap * np.sum(phi_K * (DK.conj() @ (hK @ phi_K)), axis=0))
                dE += 2.0 * np.sum(eta_a * dn_dt) - (4.0 / HBARC) * np.imag(tr_h)
                n_up, n_dn, D_up, N_z = blk['n_up'], blk['n_dn'], blk['D_up'], bas.N_z
                pz_phi = np.empty_like(phi_K)
                pz_phi[:D_up, :] = ((-1j) * np.einsum('jk,akq->ajq', bas.Dz, phi_K[:D_up, :].reshape(n_up, N_z, -1))).reshape(D_up, -1)
                if n_dn > 0:
                    pz_phi[D_up:, :] = ((-1j) * np.einsum('jk,akq->ajq', bas.Dz, phi_K[D_up:, :].reshape(n_dn, N_z, -1))).reshape(n_dn * N_z, -1)
                pz_a = np.sum(phi_K.conj() * pz_phi, axis=0).real
                tr_p = np.sum(kap * np.sum(phi_K * (DK.conj() @ pz_phi), axis=0))
                dPz += 2.0 * np.sum(pz_a * dn_dt) - (4.0 / HBARC) * np.imag(tr_p)
                z_a = np.sum((np.abs(phi_K) ** 2) * np.tile(bas.z, n_up + n_dn)[:, None], axis=0)
                dzdef += (2.0 / A_tot) * np.sum(z_a * dn_dt)
        return dict(dE_ana=float(dE), dPz_ana=float(dPz), dz_ana=float(dzdef))

    history = []
    R_min, F_pair_Rmin, reseparated, t_end = 1e9, 0.0, False, 0.0
    for step in range(n_steps + 1):
        t_cur = step * dt
        if method == 'tdhfb':
            k1_rn, k1_kn, k1_rp, k1_kp, dens, pots = _rhokap_rhs(bas, rhon, kapn, rhop, kapp, g_n, g_p, eta_pair)
        else:
            dens, pots = get_cb_dp(phi_n, u_n, v_n, phi_p, u_p, v_p)

        Qt = dens['Q_n'] + dens['Q_p']
        z_cm = float(np.sum(W * Qt * bas.z[None, :]) / A_tot)
        mask_L = bas.z < z_cm; mask_R = ~mask_L
        NL = float(np.sum(W * dens['Q_n'][:, mask_L]))
        ZL = float(np.sum(W * dens['Q_p'][:, mask_L]))
        AL = NL + ZL; AR = A_tot - AL
        zL = float(np.sum(W * Qt[:, mask_L] * bas.z[None, mask_L]) / max(AL, 1e-12))
        zR = float(np.sum(W * Qt[:, mask_R] * bas.z[None, mask_R]) / max(AR, 1e-12))
        R = zR - zL
        Pz = float(np.sum(W * dens['jz_Q']))
        PzL = float(np.sum(W * dens['jz_Q'][:, mask_L]))
        PzR = float(np.sum(W * dens['jz_Q'][:, mask_R]))
        TKE = H2M * (PzL ** 2 / max(AL, 1e-12) + PzR ** 2 / max(AR, 1e-12)) + E2 * ZL * (Z1 + Z2 - ZL) / max(R, 1.0)
        E_tot = float(dens['E_kin'] + pots['E_homo'] + pots['E_grad'] + pots['E_coul_dir']
                      + pots['E_coul_ex'] + pots['E_so'] + pots['E_pair_n'] + pots['E_pair_p'])
        Del_L = float(np.sum(W * dens['Q_n'][:, mask_L] * np.abs(pots['Del_n'][:, mask_L])) / max(NL, 1e-12))
        Del_R = float(np.sum(W * dens['Q_n'][:, mask_R] * np.abs(pots['Del_n'][:, mask_R])) / max(N1 + N2 - NL, 1e-12))
        if R < R_min:
            R_min = R
            if eta_pair == 0.0:
                F_pair_Rmin = bas.neck_pairing_force(dens['nu_n_Q'], g_n, z_eval=z_cm)

        if step % sample_every == 0 or step == n_steps or (compute_defects and abs(t_cur - 330.0) <= 1.6 * dt) or (step > 40 and R > stop_R and R > R_min + 1.8):
            obs = dict(t=t_cur, R=R, E_tot=E_tot, N_tot=float(np.sum(W * dens['Q_n'])),
                       z_cm=z_cm, P_z=Pz, NL=NL, TKE=float(TKE), Del_L=Del_L, Del_R=Del_R)
            if compute_defects and method == 'cb_local' and abs(t_cur - 330.0) <= 0.6 * dt:
                Hn_d, Hp_d = build_H(pots)
                obs.update(cb_defects(Hn_d, Hp_d, pots))
            history.append(obs)
            if step > 40 and R > stop_R and R > R_min + 1.8:
                reseparated = True; t_end = t_cur; break
        if step == n_steps:
            t_end = t_cur; break

        if method == 'tdhfb':
            rn2 = [r + 0.5 * dt * k for r, k in zip(rhon, k1_rn)]; kn2 = [x + 0.5 * dt * k for x, k in zip(kapn, k1_kn)]
            rp2 = [r + 0.5 * dt * k for r, k in zip(rhop, k1_rp)]; kp2 = [x + 0.5 * dt * k for x, k in zip(kapp, k1_kp)]
            k2_rn, k2_kn, k2_rp, k2_kp, _, _ = _rhokap_rhs(bas, rn2, kn2, rp2, kp2, g_n, g_p, eta_pair)
            rn3 = [r + 0.5 * dt * k for r, k in zip(rhon, k2_rn)]; kn3 = [x + 0.5 * dt * k for x, k in zip(kapn, k2_kn)]
            rp3 = [r + 0.5 * dt * k for r, k in zip(rhop, k2_rp)]; kp3 = [x + 0.5 * dt * k for x, k in zip(kapp, k2_kp)]
            k3_rn, k3_kn, k3_rp, k3_kp, _, _ = _rhokap_rhs(bas, rn3, kn3, rp3, kp3, g_n, g_p, eta_pair)
            rn4 = [r + dt * k for r, k in zip(rhon, k3_rn)]; kn4 = [x + dt * k for x, k in zip(kapn, k3_kn)]
            rp4 = [r + dt * k for r, k in zip(rhop, k3_rp)]; kp4 = [x + dt * k for x, k in zip(kapp, k3_kp)]
            k4_rn, k4_kn, k4_rp, k4_kp, _, _ = _rhokap_rhs(bas, rn4, kn4, rp4, kp4, g_n, g_p, eta_pair)
            c6 = dt / 6.0
            rhon = [0.5 * ((r + c6 * (k1 + 2 * k2 + 2 * k3 + k4)) + (r + c6 * (k1 + 2 * k2 + 2 * k3 + k4)).conj().T)
                    for r, k1, k2, k3, k4 in zip(rhon, k1_rn, k2_rn, k3_rn, k4_rn)]
            kapn = [0.5 * ((x + c6 * (k1 + 2 * k2 + 2 * k3 + k4)) + (x + c6 * (k1 + 2 * k2 + 2 * k3 + k4)).T)
                    for x, k1, k2, k3, k4 in zip(kapn, k1_kn, k2_kn, k3_kn, k4_kn)]
            rhop = [0.5 * ((r + c6 * (k1 + 2 * k2 + 2 * k3 + k4)) + (r + c6 * (k1 + 2 * k2 + 2 * k3 + k4)).conj().T)
                    for r, k1, k2, k3, k4 in zip(rhop, k1_rp, k2_rp, k3_rp, k4_rp)]
            kapp = [0.5 * ((x + c6 * (k1 + 2 * k2 + 2 * k3 + k4)) + (x + c6 * (k1 + 2 * k2 + 2 * k3 + k4)).T)
                    for x, k1, k2, k3, k4 in zip(kapp, k1_kp, k2_kp, k3_kp, k4_kp)]
        else:
            Hn, Hp = build_H(pots)
            en, ep, Dn, Dp = get_eta_D(Hn, Hp, pots, phi_n, phi_p)
            pnh = _taylor4_phi(Hn, phi_n, en, 0.5 * dt); pph = _taylor4_phi(Hp, phi_p, ep, 0.5 * dt)
            if method in ('cb_local', 'cb_monopole'):
                unh, vnh = _exact_2x2_uv(u_n, v_n, en, Dn, 0.5 * dt)
                uph, vph = _exact_2x2_uv(u_p, v_p, ep, Dp, 0.5 * dt)
            else:
                unh, vnh, uph, vph = u_n, v_n, u_p, v_p
            _, ph = get_cb_dp(pnh, unh, vnh, pph, uph, vph)
            Hnh, Hph = build_H(ph)
            enh, eph, Dnh, Dph = get_eta_D(Hnh, Hph, ph, pnh, pph)
            phi_n = _taylor4_phi(Hnh, phi_n, enh, dt); phi_p = _taylor4_phi(Hph, phi_p, eph, dt)
            if method in ('cb_local', 'cb_monopole'):
                u_n, v_n = _exact_2x2_uv(u_n, v_n, enh, Dnh, dt)
                u_p, v_p = _exact_2x2_uv(u_p, v_p, eph, Dph, dt)

    if method == 'tdhfb':
        Un_f, Vn_f, idem_n = rhokap_to_uv(rhon, kapn)
        final_state = (Un_f, Vn_f)
        idem_err = idem_n
    else:
        final_state = (phi_n, u_n, v_n)
        idem_err = 0.0
    return dict(history=history, final_state=final_state, R_min=float(R_min),
                F_pair_Rmin=float(F_pair_Rmin), reseparated=bool(reseparated),
                fused_phys=bool(R_min < 6.8), t_end=float(t_end), idem_err=float(idem_err))


# =============================================================================
# MODULE 1: Exact Analytical Theorems 1, 2, 3 & Exact Fock Double Projection
# =============================================================================
def run_module_1():
    print("=" * 78)
    print("[M1] EXACT ANALYTICAL THEOREMS (1A, 1B, 2A, 2B, 3) & DOUBLE PROJECTION")
    print("=" * 78)
    rng = np.random.default_rng(2026)

    # --- Eq. (1) & Theorem 1A: Full [H, R] commutator + unique canonical delta_G ---
    D = 6
    n = np.array([0.95, 0.82, 0.61, 0.34, 0.14, 0.03])
    u = np.sqrt(1.0 - n)
    v = np.sqrt(n) * np.exp(1j * rng.uniform(-np.pi, np.pi, size=D))
    kap_vec = u * v
    Q, _ = np.linalg.qr(rng.normal(size=(D, D)) + 1j * rng.normal(size=(D, D)))
    rho = (Q * n[None, :]) @ Q.conj().T
    kap = (Q * kap_vec[None, :]) @ Q.T
    A = rng.normal(size=(D, D)) + 1j * rng.normal(size=(D, D))
    h = 0.5 * (A + A.conj().T)
    B = rng.normal(size=(D, D)) + 1j * rng.normal(size=(D, D))
    Del = 0.5 * (B + B.T)

    # Positive-gap convention Delta = -g nu = -dE/dkappa^*: H = [[h, -Delta], [-Delta^dag, -h^*]]
    R = np.block([[rho, kap], [kap.conj().T, np.eye(D) - rho.conj()]])
    H = np.block([[h, -Del], [-Del.conj().T, -h.conj()]])
    comm = H @ R - R @ H
    ih_drho = (h @ rho - rho @ h) + (kap @ Del.conj().T - Del @ kap.conj().T)
    ih_dkap = (h @ kap + kap @ h.conj()) + (rho @ Del + Del @ rho.conj() - Del)
    err_comm = max(float(np.max(np.abs(comm[:D, :D] - ih_drho))),
                   float(np.max(np.abs(comm[:D, D:] - ih_dkap))))

    h_c = Q.conj().T @ h @ Q
    D_c = Q.conj().T @ Del @ Q.conj()
    dG_c = np.zeros((D, D), dtype=complex)
    for a in range(D):
        for b in range(D):
            if a != b:
                dG_c[a, b] = (kap_vec[a] * D_c[a, b].conj() - D_c[a, b] * kap_vec[b].conj()) / (n[b] - n[a])
    G_c = h_c + dG_c
    err_herm = float(np.max(np.abs(dG_c - dG_c.conj().T)))
    dr_c = Q.conj().T @ ih_drho @ Q
    dk_c = Q.conj().T @ ih_dkap @ Q.conj()
    diff_rho = (G_c @ np.diag(n) - np.diag(n) @ G_c) - dr_c
    diff_kap = (G_c @ np.diag(kap_vec) + np.diag(kap_vec) @ G_c.conj()) - dk_c
    err_rho = float(np.max(np.abs(diff_rho - np.diag(np.diag(diff_rho)))))
    err_kap = float(np.max(np.abs(diff_kap - np.diag(np.diag(diff_kap)))))
    # Verify exact compatibility proof identity: -dG_ab kap_b - kap_a dG_ba + D_ab(n_a + n_b - 1) = 0
    err_proof = 0.0
    for a in range(D):
        for b in range(D):
            if a != b:
                err_proof = max(err_proof, float(abs(-dG_c[a, b] * kap_vec[b] - kap_vec[a] * dG_c[b, a]
                                                     + D_c[a, b] * (n[a] + n[b] - 1.0))))
    # Verify Bogoliubov amplitude Eq. (6) consistency with Eq. (3) (2n - 1 sign):
    eta = np.diag(h_c).real
    Da = np.diag(D_c)
    ih_dn_uv = (eta * v - Da * u.conj()) * v.conj() - v * (eta * v - Da * u.conj()).conj()
    ih_dk_uv = (eta * u + Da * v.conj()) * v + u * (eta * v - Da * u.conj())
    err_uv = max(float(np.max(np.abs(ih_dn_uv - (kap_vec * Da.conj() - Da * kap_vec.conj())))),
                 float(np.max(np.abs(ih_dk_uv - (2.0 * eta * kap_vec + Da * (2.0 * n - 1.0))))))
    print(f"  [Thm 1A] [H,R] err={err_comm:.2e} | dG Herm={err_herm:.2e} | dot(rho_off)={err_rho:.2e} | "
          f"dot(kap_off)={err_kap:.2e} | proof_id={err_proof:.2e} | uv<->(n,k)={err_uv:.2e}")
    assert max(err_comm, err_herm, err_rho, err_kap, err_proof, err_uv) < 1e-13

    # --- Theorem 1B: Degenerate Normal-Subspace Obstruction & Like-for-Like Anomalous Non-Locality ---
    N1, L1 = 128, 20.0
    dx1 = L1 / N1
    x1 = (np.arange(N1) - N1 / 2) * dx1
    raw = np.column_stack([
        np.exp(-0.45 * (x1 - 3.0) ** 2),
        (x1 - 3.0) * np.exp(-0.45 * (x1 - 3.0) ** 2),
        np.exp(-0.45 * (x1 + 3.0) ** 2),
        (x1 + 3.0) * np.exp(-0.45 * (x1 + 3.0) ** 2),
    ])
    ev_s, ec_s = np.linalg.eigh(raw.T @ raw)
    Phi_pt = raw @ ((ec_s / np.sqrt(ev_s)[None, :]) @ ec_s.T)  # cols 0,1 on T (x>0); cols 2,3 on P (x<0)
    n_pt = np.array([0.65, 0.35, 0.0, 0.0])
    k_pt = np.sqrt(n_pt * (1.0 - n_pt))
    rho_pt = (Phi_pt * n_pt[None, :]) @ Phi_pt.conj().T
    kap_pt = (Phi_pt * k_pt[None, :]) @ Phi_pt.T
    G_any = 0.5 * (rng.normal(size=(N1, N1)) + rng.normal(size=(N1, N1)).T)
    unitary_zero = float(np.max(np.abs(Phi_pt[:, 2:].conj().T @ (G_any @ kap_pt + kap_pt @ G_any.conj()) @ Phi_pt[:, 2:].conj())))

    # Local pairing field supported strictly in target T (x > 0), zero inside projectile P (x < 0):
    Del_T = np.where(x1 > 0.0, 1.5 * np.exp(-0.3 * (x1 - 3.0) ** 2), 0.0)
    Del_mat_pt = np.diag(Del_T)
    src_tdhfb = rho_pt @ Del_mat_pt + Del_mat_pt @ rho_pt.conj() - Del_mat_pt
    D_aa_pt = np.diag(Phi_pt.conj().T @ Del_mat_pt @ Phi_pt.conj())
    src_cb_emp = (Phi_pt * ((2.0 * n_pt - 1.0) * D_aa_pt)[None, :]) @ Phi_pt.T
    src_cb_act = (Phi_pt[:, :2] * ((2.0 * n_pt[:2] - 1.0) * D_aa_pt[:2])[None, :]) @ Phi_pt[:, :2].T

    # Like-for-like observable (i): off-diagonal cross-nucleus tensor element (p=2, t=0)
    kpt_tdhfb = float(abs((Phi_pt.conj().T @ src_tdhfb @ Phi_pt.conj())[2, 0]))
    kpt_cb = float(abs((Phi_pt.conj().T @ src_cb_emp @ Phi_pt.conj())[2, 0]))
    # Like-for-like observable (ii): local pairing source to dot(nu(x)) inside P (x < -1.5, where Delta(x) = 0)
    mask_P = x1 < -1.5
    loc_tdhfb_P = float(np.max(np.abs(np.diag(src_tdhfb)[mask_P])))
    loc_cb_emp_P = float(np.max(np.abs(np.diag(src_cb_emp)[mask_P])))
    loc_cb_act_P = float(np.max(np.abs(np.diag(src_cb_act)[mask_P])))
    print(f"  [Thm 1B] Degenerate n=0 unitary block={unitary_zero:.2e} | "
          f"like-for-like |i hbar dot(kap_pt)^pair|: TDHFB={kpt_tdhfb:.3e} vs Cb={kpt_cb:.2e}")
    print(f"           Local pairing source inside P (Delta=0): TDHFB={loc_tdhfb_P:.2e} (identically 0) | "
          f"Cb(+emp)={loc_cb_emp_P:.3e} (non-local!) | Cb(act)={loc_cb_act_P:.3e}")
    assert unitary_zero < 1e-14 and kpt_tdhfb > 1e-6 and kpt_cb < 1e-14
    assert loc_tdhfb_P == 0.0 and loc_cb_emp_P > 1e-7

    # --- Theorem 2A & 2B: Universal Ehrenfest Defect, Exact Energy Violation & Local Pairing Force ---
    N, L = 128, 16.0
    dx = L / N
    x = (np.arange(N) - N / 2) * dx
    k = 2.0 * np.pi * np.fft.fftfreq(N, d=dx)
    F = np.fft.fft(np.eye(N), axis=0) / np.sqrt(N)
    D1 = (F.conj().T @ np.diag(1j * k) @ F).real
    T = -H2M * (F.conj().T @ np.diag(-(k ** 2)) @ F).real
    Q_orth, _ = np.linalg.qr(np.column_stack([
        np.exp(-0.22 * (x - 0.8 * (m - 2.5)) ** 2) * np.exp(1j * (0.25 * (m - 2.5) * x + 0.3 * m)) for m in range(6)
    ]))
    n_a = np.array([0.92, 0.78, 0.58, 0.39, 0.21, 0.08])
    u_a = np.sqrt(1.0 - n_a)
    v_a = np.sqrt(n_a) * np.exp(1j * np.array([0.0, 0.35, -0.6, 1.1, 1.9, -1.4]))
    kap_a = u_a * v_a
    rho2 = (Q_orth * n_a[None, :]) @ Q_orth.conj().T
    kap2 = (Q_orth * kap_a[None, :]) @ Q_orth.T
    n_x = 2.0 * np.diag(rho2).real / dx
    nu_x = np.diag(kap2) / dx
    g0, eta_p, rho0 = -200.0, 0.5, 0.16
    g_x = g0 * (1.0 - eta_p * n_x / rho0)
    dg_dn = -g0 * eta_p / rho0
    Del_x = -g_x * nu_x
    Del_mat = np.diag(Del_x)
    U_ext = -40.0 * np.exp(-0.15 * x ** 2)
    U_rearr = dg_dn * (np.abs(nu_x) ** 2)
    h2m = T + np.diag(U_ext + U_rearr)

    drho_f = (-1j) * ((h2m @ rho2 - rho2 @ h2m) + (kap2 @ Del_mat.conj() - Del_mat @ kap2.conj()))
    dkap_f = (-1j) * ((h2m @ kap2 + kap2 @ h2m.conj()) + (rho2 @ Del_mat + Del_mat @ rho2.conj() - Del_mat))
    eta_a = np.sum(Q_orth.conj() * (h2m @ Q_orth), axis=0).real
    D_diag_vec = np.diag(Q_orth.conj().T @ Del_mat @ Q_orth.conj())
    dn_cb = 2.0 * np.imag(D_diag_vec.conj() * kap_a)
    dkap_cb_a = (-1j) * (2.0 * eta_a * kap_a + D_diag_vec * (2.0 * n_a - 1.0))
    dQ_cb = (-1j) * (h2m @ Q_orth - Q_orth * eta_a[None, :])
    drho_c = (dQ_cb * n_a[None, :]) @ Q_orth.conj().T + (Q_orth * n_a[None, :]) @ dQ_cb.conj().T + (Q_orth * dn_cb[None, :]) @ Q_orth.conj().T
    dkap_c = (dQ_cb * kap_a[None, :]) @ Q_orth.T + (Q_orth * kap_a[None, :]) @ dQ_cb.T + (Q_orth * dkap_cb_a[None, :]) @ Q_orth.T

    dE_f = 2.0 * np.trace(h2m @ drho_f).real - 2.0 * np.trace(Del_mat.conj() @ dkap_f).real
    dE_pair_diff = -2.0 * np.trace(Del_mat.conj() @ (dkap_c - dkap_f)).real
    dE_c = 2.0 * np.trace(h2m @ drho_c).real - 2.0 * np.trace(Del_mat.conj() @ dkap_c).real
    Del_off = Del_mat - (Q_orth * D_diag_vec[None, :]) @ Q_orth.T
    dE_c_thm = (-2.0 / 1j * np.trace(h2m @ (kap2 @ Del_off.conj() - Del_off @ kap2.conj()))).real
    dp_pair_op = (2.0 / 1j * np.trace((-1j * D1) @ (kap2 @ Del_mat.conj() - Del_mat @ kap2.conj()))).real
    dp_pair_hydro = float(np.sum(+2.0 * np.real(nu_x.conj() * (D1 @ Del_x))) * dx)
    F_rearr = float(-np.sum(n_x * (D1 @ U_rearr)) * dx)
    print(f"  [Thm 2A] TDHFB dE/dt={dE_f:+.2e} | dE_pair(Cb-TDHFB)={dE_pair_diff:+.2e} | "
          f"Cb dE/dt={dE_c:+.6f} vs Thm2A={dE_c_thm:+.6f} (err={abs(dE_c-dE_c_thm):.2e})")
    print(f"  [Thm 2B] Pairing force op={dp_pair_op:+.8f} vs +2Re[nu^* dDel/dx]={dp_pair_hydro:+.8f} (err={abs(dp_pair_op-dp_pair_hydro):.2e}) | "
          f"F_pair+F_rearr={dp_pair_hydro+F_rearr:+.2e}")
    assert abs(dE_f) < 1e-10 and abs(dE_pair_diff) < 1e-10 and abs(dE_c - dE_c_thm) < 1e-10
    assert abs(dp_pair_op - dp_pair_hydro) < 1e-8 and abs(dp_pair_hydro + F_rearr) < 1e-10

    # --- Theorem 3: Canonical-Basis Gauge Dependence (Degenerate rho=I/2) & Unique-Basis Non-Degenerate Limit ---
    t_hop, g_2, kap0, Del0 = 0.5, -4.0, 0.5, 2.0
    h2 = np.array([[0.0, -t_hop], [-t_hop, 0.0]], dtype=complex)

    def run_dimer(theta, dphi, nL=0.5, nR=0.5, t_end=0.01, dt2=0.0002):
        kL, kR = np.sqrt(nL * (1.0 - nL)), np.sqrt(nR * (1.0 - nR))
        r_t = np.diag([nL, nR]).astype(complex)
        k_t = np.diag([kL, kR * np.exp(1j * dphi)]).astype(complex)
        al = 0.5 * dphi
        O = np.array([[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]], dtype=complex)
        ph_c = np.diag([1.0, np.exp(1j * al)]) @ O
        u_c = np.array([np.sqrt(1.0 - nL), np.sqrt(1.0 - nR)], dtype=complex)
        v_c = np.array([np.sqrt(nL), np.sqrt(nR)], dtype=complex)
        # Verify exact initial state reconstruction for all canonical bases:
        r0_chk = (ph_c * (np.abs(v_c) ** 2)[None, :]) @ ph_c.conj().T
        k0_chk = (ph_c * (u_c * v_c)[None, :]) @ ph_c.T
        init_err = max(float(np.max(np.abs(r0_chk - r_t))), float(np.max(np.abs(k0_chk - k_t))))

        def rhs_f2(r, k_):
            Dl = np.diag(-g_2 * np.diag(k_))
            return ((-1j) * ((h2 @ r - r @ h2) + (k_ @ Dl.conj() - Dl @ k_.conj())),
                    (-1j) * ((h2 @ k_ + k_ @ h2.conj()) + (r @ Dl + Dl @ r.conj() - Dl)))

        def rhs_c2(ph, u_, v_):
            nu = np.sum((ph ** 2) * (u_ * v_)[None, :], axis=1)
            Da = np.sum((-g_2 * nu)[:, None] * (ph.conj() ** 2), axis=0)
            et = np.sum(ph.conj() * (h2 @ ph), axis=0).real
            return ((-1j) * (h2 @ ph - ph * et[None, :]),
                    (-1j) * (et * u_ + Da * v_.conj()),
                    (-1j) * (et * v_ - Da * u_.conj()))

        steps = int(round(t_end / dt2))
        for _ in range(steps):
            k1r, k1k = rhs_f2(r_t, k_t); k2r, k2k = rhs_f2(r_t + 0.5 * dt2 * k1r, k_t + 0.5 * dt2 * k1k)
            k3r, k3k = rhs_f2(r_t + 0.5 * dt2 * k2r, k_t + 0.5 * dt2 * k2k); k4r, k4k = rhs_f2(r_t + dt2 * k3r, k_t + dt2 * k3k)
            r_t += (dt2 / 6.0) * (k1r + 2 * k2r + 2 * k3r + k4r); k_t += (dt2 / 6.0) * (k1k + 2 * k2k + 2 * k3k + k4k)
            p1, u1, v1 = rhs_c2(ph_c, u_c, v_c); p2, u2, v2 = rhs_c2(ph_c + 0.5 * dt2 * p1, u_c + 0.5 * dt2 * u1, v_c + 0.5 * dt2 * v1)
            p3, u3, v3 = rhs_c2(ph_c + 0.5 * dt2 * p2, u_c + 0.5 * dt2 * u2, v_c + 0.5 * dt2 * v2); p4, u4, v4 = rhs_c2(ph_c + dt2 * p3, u_c + dt2 * u3, v_c + dt2 * v3)
            ph_c += (dt2 / 6.0) * (p1 + 2 * p2 + 2 * p3 + p4); u_c += (dt2 / 6.0) * (u1 + 2 * u2 + 2 * u3 + u4); v_c += (dt2 / 6.0) * (v1 + 2 * v2 + 2 * v3 + v4)
        return (init_err, 2.0 * (r_t[0, 0].real - nL),
                2.0 * (((ph_c * (np.abs(v_c) ** 2)[None, :]) @ ph_c.conj().T)[0, 0].real - nL))

    dphi = 0.5 * np.pi
    t_chk = 0.01
    for deg, lbl in [(0.0, "localized"), (22.5, "generic  "), (45.0, "45-deg   ")]:
        th = np.deg2rad(deg)
        ierr, df, dc = run_dimer(th, dphi, t_end=t_chk, dt2=0.0002)
        pred_c = (2.0 * t_hop * kap0 * Del0 * np.sin(4.0 * th) * np.cos(0.5 * dphi) * (t_chk ** 2)
                  + (0.5 - 2.5 * np.cos(4.0 * th)) * (-(4.0 / 3.0) * (t_hop ** 2) * kap0 * Del0 * np.sin(dphi) * (t_chk ** 3)))
        print(f"  [Thm 3]  rho=I/2 th={deg:4.1f}d ({lbl}): init_err={ierr:.1e} | TDHFB={df:+.4e} | Cb={dc:+.4e} "
              f"(ana={pred_c:+.4e}) | ratio={dc/df:+.6f}")
        assert ierr < 1e-14 and abs(dc - pred_c) / max(abs(pred_c), 1e-12) < 5e-4
    _, df0, dc0 = run_dimer(np.deg2rad(22.5), 0.0, t_end=t_chk, dt2=0.0002)
    pred0 = 2.0 * t_hop * kap0 * Del0 * (t_chk ** 2)
    print(f"  [Thm 3]  Symmetry breaking at dphi=0, th=22.5d: TDHFB={df0:+.2e} | Cb={dc0:+.5e} (ana={pred0:+.5e})")
    assert abs(df0) < 1e-15 and abs(dc0 - pred0) / pred0 < 5e-4
    _, fp_nd, cp_nd = run_dimer(0.0, +dphi, nL=0.7, nR=0.3, t_end=0.005, dt2=1e-4)
    _, fm_nd, cm_nd = run_dimer(0.0, -dphi, nL=0.7, nR=0.3, t_end=0.005, dt2=1e-4)
    f_jos, c_jos = 0.5 * (fp_nd - fm_nd), 0.5 * (cp_nd - cm_nd)
    print(f"  [Thm 3]  Non-deg nL=0.7, nR=0.3 (unique th=0): Jos TDHFB={f_jos:+.4e}, Cb={c_jos:+.4e}, ratio={c_jos/f_jos:+.6f} (analytical -2)")
    print(f"  [Thm 3]  Monopole const-G vac dot(N_L)(t_hop=0)={-4.0*Del0*kap0*np.sin(dphi):+.3f}")
    assert abs(c_jos / f_jos - (-2.0)) < 2e-4

    # --- Exact Double-Projection Identities (Eq. 22 & Eq. 23) vs Brute-Force 2^(2D) Fock Space ---
    Df = 5
    Af = rng.normal(size=(Df, Df)) + 1j * rng.normal(size=(Df, Df)); hf = 0.5 * (Af + Af.conj().T)
    Bf = rng.normal(size=(Df, Df)) + 1j * rng.normal(size=(Df, Df)); Delf = 0.5 * (Bf + Bf.T)
    _, ecf = np.linalg.eigh(np.block([[hf, Delf], [Delf.conj(), -hf.conj()]]))
    Uf, Vf = ecf[:Df, Df:], ecf[Df:, Df:]
    Zf = -np.linalg.solve(Uf.conj().T, Vf.conj().T)
    amp = {(0, 0): 1.0 + 0j}
    for k_ in range(1, Df + 1):
        for sp in combinations(range(Df), k_):
            for sm in combinations(range(Df), k_):
                amp[(sp, sm)] = np.linalg.det(Zf[np.ix_(sp, sm)])
    norm2 = sum(abs(c) ** 2 for c in amp.values())
    L_modes = {0, 1, 2}
    P_L = np.diag([1.0 if i in L_modes else 0.0 for i in range(Df)])
    th, ph = 0.37, 0.91
    z_fock = sum((abs(c) ** 2 / norm2) * np.exp(1j * (
        th * (0 if sp == 0 else sum(1 for i in sp if i in L_modes) + sum(1 for j in sm if j in L_modes))
        + ph * (0 if sp == 0 else len(sp) + len(sm))
    )) for (sp, sm), c in amp.items())
    Rmat = np.diag(np.exp(1j * (ph + th * np.diag(P_L))))
    z_det = np.linalg.det(Rmat) * np.linalg.det(Uf.conj().T @ Rmat.conj() @ Uf + Vf.conj().T @ Rmat @ Vf)
    err_proj = float(abs(z_det - z_fock))

    # Direct check of Eq. (23) 2M x 2M canonical BCS block determinant vs Eq. (22) full-D determinant:
    D_s, M_s = 40, 8
    Qs, _ = np.linalg.qr(rng.normal(size=(D_s, D_s)) + 1j * rng.normal(size=(D_s, D_s)))
    phi_cb = Qs[:, :M_s]
    ns_cb = rng.uniform(0.05, 0.95, size=M_s)
    us_cb = np.sqrt(1.0 - ns_cb).astype(complex)
    vs_cb = (np.sqrt(ns_cb) * np.exp(1j * rng.uniform(-np.pi, np.pi, size=M_s))).astype(complex)
    rho_s = (phi_cb * (np.abs(vs_cb) ** 2)[None, :]) @ phi_cb.conj().T
    kap_s = (phi_cb * (us_cb * vs_cb)[None, :]) @ phi_cb.T
    Rs_big = 0.5 * (np.block([[rho_s, kap_s], [kap_s.conj(), np.eye(D_s) - rho_s.conj()]])
                    + np.block([[rho_s, kap_s], [kap_s.conj(), np.eye(D_s) - rho_s.conj()]]).conj().T)
    _, ec_b = np.linalg.eigh(Rs_big)
    Vf_s, Uf_s = ec_b[:D_s, D_s:].conj(), ec_b[D_s:, D_s:].conj()
    m_s = (np.arange(D_s) < D_s // 2).astype(float)
    Rm_s = np.diag(np.exp(1j * (ph + th * m_s)))
    z_full_s = np.linalg.det(Rm_s) * np.linalg.det(Uf_s.conj().T @ Rm_s.conj() @ Uf_s + Vf_s.conj().T @ Rm_s @ Vf_s)
    OLs = (phi_cb * m_s[:, None]).conj().T @ phi_cb
    ORs = np.exp(1j * ph) * (np.eye(M_s) + (np.exp(1j * th) - 1.0) * OLs)
    z_cb_s = np.linalg.det(np.block([[np.diag(us_cb.conj()), -np.diag(vs_cb.conj()) @ ORs],
                                     [np.diag(vs_cb) @ ORs.T, np.diag(us_cb)]]))
    err_cb_det = float(abs(z_cb_s - z_full_s) / abs(z_full_s))
    print(f"  [Proj]   Eq.(22) vs 2^(2D) Fock err={err_proj:.2e} | Eq.(23) 2M-BCS det vs Eq.(22) rel_err={err_cb_det:.2e}")
    assert err_proj < 1e-14 and err_cb_det < 1e-13


# =============================================================================
# Worker pool runner for M3
# =============================================================================
_W_CACHE = {}


def _init_workers(pack, o_s, o_b, ca_s, ca_b):
    _W_CACHE['o_s'] = o_s
    _W_CACHE['o_b'] = o_b
    _W_CACHE['ca_s'] = ca_s
    _W_CACHE['ca_b'] = ca_b
    _W_CACHE['states'] = pack


def _effective_cpus(cap=12):
    n = os.cpu_count() or 8
    try:
        with open("/sys/fs/cgroup/cpu.max") as f:
            parts = f.read().split()
            if len(parts) == 2 and parts[0] != "max":
                q = int(parts[0]) / int(parts[1])
                if q >= 1.0:
                    n = min(n, int(round(q)))
    except OSError:
        pass
    return max(1, min(n, cap))


def _run_worker_job(job):
    kind = job['kind']
    t0 = time.time()
    if kind == '20O':
        bas_s, bas_b = _W_CACHE['o_s'], _W_CACHE['o_b']
        res = _W_CACHE['states'][job['state']]
        init = build_two_nucleus_init(bas_s, bas_b, res, res, R0=14.0, E_cm=job['E_cm'], gauge_phi=job['dphi'],
                                      n_cut=job.get('n_cut', 1e-8), basis_rot_deg=job.get('basis_rot_deg', 0.0))
        out = run_collision(bas_b, init, job['method'], job['g'], job['g'], eta_pair=job['eta'],
                            dt=job['dt'], t_max=job['t_max'], stop_R=14.5, sample_every=10,
                            compute_defects=job.get('defects', False))
        h = out['history']
        dE_max = max(abs(x['E_tot'] - h[0]['E_tot']) for x in h)
        dPz_max = max(abs(x['P_z'] - h[0]['P_z']) for x in h)
        dzcm_max = max(abs(x['z_cm'] - h[0]['z_cm']) for x in h)
        def_chk = {}
        if job.get('defects', False):
            cands = [i for i in range(1, len(h) - 1) if 'dE_ana' in h[i]]
            if cands:
                ib = cands[0]
                dts = h[ib + 1]['t'] - h[ib - 1]['t']
                def_chk = dict(
                    t=h[ib]['t'],
                    dE_num=float((h[ib + 1]['E_tot'] - h[ib - 1]['E_tot']) / dts), dE_ana=h[ib]['dE_ana'],
                    dPz_num=float((h[ib + 1]['P_z'] - h[ib - 1]['P_z']) / dts), dPz_ana=h[ib]['dPz_ana'],
                    dz_num=float((h[ib + 1]['z_cm'] - h[ib - 1]['z_cm']) / dts - (2.0 * H2M / HBARC) * h[ib]['P_z'] / 40.0),
                    dz_ana=h[ib]['dz_ana'],
                )
        return dict(
            tag=job['tag'], kind='20O', method=job['method'], E_cm=job['E_cm'], dphi=job['dphi'],
            fused_phys=out['fused_phys'], reseparated=out['reseparated'], R_min=out['R_min'],
            F_pair_Rmin=out['F_pair_Rmin'], max_rot_err=init['max_rot_err'],
            dNL_end=float(h[-1]['NL'] - 12.0),
            peak_dNL=float(max(h, key=lambda x: abs(x['NL'] - 12.0))['NL'] - 12.0),
            TKE=float(h[-1]['TKE']), dE_max=float(dE_max), dPz_max=float(dPz_max),
            dzcm_max=float(dzcm_max), def_chk=def_chk, idem_err=out['idem_err'], wall_s=time.time() - t0,
        )
    else:  # 40Ca + 44Ca
        bas_s, bas_b = _W_CACHE['ca_s'], _W_CACHE['ca_b']
        res1 = _W_CACHE['states'][job['state1']]
        res2 = _W_CACHE['states'][job['state2']]
        if job.get('extra_empty', False):
            res1 = copy.deepcopy(res1)
            for k in range(len(res1['Vn'])):
                v2 = np.sum(np.abs(res1['Vn'][k]) ** 2, axis=0)
                for idx in np.where(v2 < 1e-6)[0][:4]:
                    vec = res1['Un'][k][:, idx]
                    res1['Vn'][k][:, idx] = 1e-4 * vec.conj()
                    res1['Un'][k][:, idx] = np.sqrt(1.0 - 1e-8) * vec
        init = build_two_nucleus_init(bas_s, bas_b, res1, res2, R0=14.0, E_cm=job['E_cm'], gauge_phi=0.0, n_cut=1e-9)
        out = run_collision(bas_b, init, job['method'], job['g'], job['g'], eta_pair=0.0,
                            dt=job['dt'], t_max=job['t_max'], stop_R=14.4, sample_every=10)
        h = out['history']
        dE_max = max(abs(x['E_tot'] - h[0]['E_tot']) for x in h)
        st = out['final_state']
        z_c = h[-1]['z_cm']
        if job['method'] == 'tdhfb':
            pr = double_number_projection(bas_b, 'tdhfb', st[0], st[1], z_cut=z_c, N_tot_proj=44, M_theta=32, M_phi=12)
        else:
            pr = double_number_projection(bas_b, 'cb', st[0], st[1], st[2], z_cut=z_c, N_tot_proj=44, M_theta=32, M_phi=12)
        Pd = pr['P_double']
        P1n, P2n = float(Pd[21]), float(Pd[22])
        R2n = P2n / max(P1n ** 2, 1e-15)
        return dict(
            tag=job['tag'], kind='CaCa', method=job['method'], E_cm=job['E_cm'],
            reseparated=out['reseparated'], R_min=out['R_min'], t_end=out['t_end'],
            dNL_end=float(h[-1]['NL'] - 20.0),
            Del_Ca_end=float(h[-1]['Del_L']), Del_Ca_peak=float(max(x['Del_L'] for x in h)),
            TKE=float(h[-1]['TKE']), dE_max=float(dE_max),
            P1n=P1n, P2n=P2n, R2n=R2n, idem_err=out['idem_err'], wall_s=time.time() - t0,
        )


def _strip(res):
    return {k: res[k] for k in ('Un', 'Vn', 'Up', 'Vp', 'E_tot', 'N', 'Z')}


# =============================================================================
# MODULE 2: Static 3D Axial SeaLL1, Theorem 1C Non-Stationarity & Galilean Boost
# =============================================================================
def run_module_2():
    print("\n" + "=" * 78)
    print("[M2] STATIC 3D AXIAL SeaLL1, THEOREM 1C NON-STATIONARITY & GALILEAN BOOST")
    print("=" * 78)
    bas_o = AxialSeaLL1(5, 1.9, 20, 20.0)
    bas_ca = AxialSeaLL1(6, 2.0, 20, 20.0)

    o_hfb = solve_static_hfb(bas_o, 12, 8, g_n=-155.0, g_p=-155.0, eta_pair=0.0, max_iter=60, tol=1e-6)
    o_bcs = solve_static_hfbcs(bas_o, 12, 8, g_n=-244.0, g_p=-244.0, eta_pair=0.0, E_win=0.0, max_iter=80, tol=1e-6)
    o_hf = solve_static_hfb(bas_o, 12, 8, g_n=0.0, g_p=0.0, max_iter=40, tol=1e-6)
    o_hfb_s = solve_static_hfb(bas_o, 12, 8, g_n=-370.0, g_p=-370.0, eta_pair=1.0, max_iter=60, tol=1e-6)
    o_bcs_s = solve_static_hfbcs(bas_o, 12, 8, g_n=-760.0, g_p=-760.0, eta_pair=1.0, E_win=0.0, max_iter=80, tol=1e-6)

    ca40_hfb = solve_static_hfb(bas_ca, 20, 20, g_n=-145.0, g_p=-145.0, max_iter=50, tol=1e-5)
    ca44_hfb = solve_static_hfb(bas_ca, 24, 20, g_n=-145.0, g_p=-145.0, max_iter=60, tol=1e-5)
    ca40_bcs = solve_static_hfbcs(bas_ca, 20, 20, g_n=-209.0, g_p=-209.0, E_win=0.0, max_iter=60, tol=1e-6)
    ca44_bcs = solve_static_hfbcs(bas_ca, 24, 20, g_n=-209.0, g_p=-209.0, E_win=0.0, max_iter=80, tol=1e-6)
    ca40_hf = solve_static_hfb(bas_ca, 20, 20, g_n=0.0, g_p=0.0, max_iter=35, tol=1e-6)
    ca44_hf = solve_static_hfb(bas_ca, 24, 20, g_n=0.0, g_p=0.0, max_iter=40, tol=1e-6)

    for lbl, r in [
        ("20O  HFB  (vol g=-155)", o_hfb), ("20O  BCS  (vol g=-244)", o_bcs), ("20O  HF   (g=0)       ", o_hf),
        ("20O  HFB  (srf g=-370)", o_hfb_s), ("20O  BCS  (srf g=-760)", o_bcs_s),
        ("40Ca HFB  (vol g=-145)", ca40_hfb), ("44Ca HFB  (vol g=-145)", ca44_hfb),
        ("40Ca BCS  (vol g=-209)", ca40_bcs), ("44Ca BCS  (vol g=-209)", ca44_bcs),
    ]:
        print(f"  {lbl} | E={r['E_tot']:8.2f} MeV | r_p={r['r_p']:.3f} fm | Del_n={r['Del_n']:.3f}, Del_p={r['Del_p']:.3f} MeV")
    assert abs(o_hfb['E_tot'] - o_bcs['E_tot']) < 0.05 and abs(o_hfb['Del_n'] - o_bcs['Del_n']) < 0.02
    assert abs(ca44_hfb['Del_n'] - ca44_bcs['Del_n']) < 0.02 and ca40_hfb['Del_n'] < 0.01

    # --- Theorem 1C: Exact Bloch-Messiah, Static HFB Commutator [H_true(lam), R]=0 & Cb Non-Stationarity ---
    pn, un, vn = hfb_to_canonical(o_hfb['Un'], o_hfb['Vn'])
    pp, up, vp = hfb_to_canonical(o_hfb['Up'], o_hfb['Vp'])
    d_bm = bas_o.densities_from_cb(pn, un, vn, pp, up, vp)
    bm_err = float(np.max(np.abs(bas_o.exp_neg_u[:, None] * (d_bm['Q_n'] - o_hfb['dens']['Q_n']))))
    h0 = bas_o.build_h_block(bas_o.blocks[0], o_hfb['pots']['U_n'], o_hfb['pots']['dn_dr'], o_hfb['pots']['dn_dz'])
    D0 = bas_o.build_Delta_block(bas_o.blocks[0], o_hfb['pots']['Del_n'])
    U0, V0 = o_hfb['Un'][0], o_hfb['Vn'][0]
    rho0, kap0 = V0.conj() @ V0.T, V0.conj() @ U0.T
    Dblk = h0.shape[0]
    H_tr = np.block([[h0 - o_hfb['lam_n'] * np.eye(Dblk), -D0], [-D0.conj().T, -(h0 - o_hfb['lam_n'] * np.eye(Dblk))]])
    R_tr = np.block([[rho0, kap0], [kap0.conj().T, np.eye(Dblk) - rho0.conj()]])
    comm_stat = float(np.max(np.abs(H_tr @ R_tr - R_tr @ H_tr)))
    h_can = pn[0].conj().T @ h0 @ pn[0]
    max_hoff = float(np.max(np.abs(h_can - np.diag(np.diag(h_can)))))
    D_can = pn[0].conj().T @ D0 @ pn[0].conj()
    doff_o20 = float(np.linalg.norm(D_can - np.diag(np.diag(D_can))) / np.linalg.norm(D_can))
    # Also compute chi_off for 44Ca K=1/2 static HFB:
    pn_ca, _, _ = hfb_to_canonical(ca44_hfb['Un'], ca44_hfb['Vn'])
    D0_ca = bas_ca.build_Delta_block(bas_ca.blocks[0], ca44_hfb['pots']['Del_n'])
    D_can_ca = pn_ca[0].conj().T @ D0_ca @ pn_ca[0].conj()
    doff_ca44 = float(np.linalg.norm(D_can_ca - np.diag(np.diag(D_can_ca))) / np.linalg.norm(D_can_ca))

    # Evolve isolated RESTING static HFB 20O for 10 fm/c under Cb-TDHFB(local):
    phi_n_t = [x.copy() for x in pn]; u_n_t = [x.copy() for x in un]; v_n_t = [x.copy() for x in vn]
    phi_p_t = [x.copy() for x in pp]; u_p_t = [x.copy() for x in up]; v_p_t = [x.copy() for x in vp]
    dt_r = 0.5
    for _ in range(20):
        dr = bas_o.densities_from_cb(phi_n_t, u_n_t, v_n_t, phi_p_t, u_p_t, v_p_t)
        pr = bas_o.potentials_and_energy(dr, -155.0, -155.0)
        Hn = [bas_o.build_h_block(b, pr['U_n'], pr['dn_dr'], pr['dn_dz'], pr['curl_j_phi'], pr['Ar_so'], pr['Az_so']) for b in bas_o.blocks]
        Hp = [bas_o.build_h_block(b, pr['U_p'], pr['dn_dr'], pr['dn_dz'], pr['curl_j_phi'], pr['Ar_so'], pr['Az_so']) for b in bas_o.blocks]
        en = [np.sum(p.conj() * (h @ p), axis=0).real for h, p in zip(Hn, phi_n_t)]
        ep = [np.sum(p.conj() * (h @ p), axis=0).real for h, p in zip(Hp, phi_p_t)]
        Dn = [bas_o.diag_Delta_cb(b, p, pr['Del_n']) for b, p in zip(bas_o.blocks, phi_n_t)]
        Dp = [bas_o.diag_Delta_cb(b, p, pr['Del_p']) for b, p in zip(bas_o.blocks, phi_p_t)]
        pnh = _taylor4_phi(Hn, phi_n_t, en, 0.5 * dt_r); pph = _taylor4_phi(Hp, phi_p_t, ep, 0.5 * dt_r)
        unh, vnh = _exact_2x2_uv(u_n_t, v_n_t, en, Dn, 0.5 * dt_r); uph, vph = _exact_2x2_uv(u_p_t, v_p_t, ep, Dp, 0.5 * dt_r)
        drh = bas_o.densities_from_cb(pnh, unh, vnh, pph, uph, vph)
        prh = bas_o.potentials_and_energy(drh, -155.0, -155.0)
        Hnh = [bas_o.build_h_block(b, prh['U_n'], prh['dn_dr'], prh['dn_dz'], prh['curl_j_phi'], prh['Ar_so'], prh['Az_so']) for b in bas_o.blocks]
        Hph = [bas_o.build_h_block(b, prh['U_p'], prh['dn_dr'], prh['dn_dz'], prh['curl_j_phi'], prh['Ar_so'], prh['Az_so']) for b in bas_o.blocks]
        enh = [np.sum(p.conj() * (h @ p), axis=0).real for h, p in zip(Hnh, pnh)]
        eph = [np.sum(p.conj() * (h @ p), axis=0).real for h, p in zip(Hph, pph)]
        Dnh = [bas_o.diag_Delta_cb(b, p, prh['Del_n']) for b, p in zip(bas_o.blocks, pnh)]
        Dph = [bas_o.diag_Delta_cb(b, p, prh['Del_p']) for b, p in zip(bas_o.blocks, pph)]
        phi_n_t = _taylor4_phi(Hnh, phi_n_t, enh, dt_r); phi_p_t = _taylor4_phi(Hph, phi_p_t, eph, dt_r)
        u_n_t, v_n_t = _exact_2x2_uv(u_n_t, v_n_t, enh, Dnh, dt_r); u_p_t, v_p_t = _exact_2x2_uv(u_p_t, v_p_t, eph, Dph, dt_r)
    dr_end = bas_o.densities_from_cb(phi_n_t, u_n_t, v_n_t, phi_p_t, u_p_t, v_p_t)
    pr_end = bas_o.potentials_and_energy(dr_end, -155.0, -155.0)
    E_rest_end = float(dr_end['E_kin'] + pr_end['E_homo'] + pr_end['E_grad'] + pr_end['E_coul_dir']
                       + pr_end['E_coul_ex'] + pr_end['E_so'] + pr_end['E_pair_n'] + pr_end['E_pair_p'])
    Del_rest_end = float(np.sum(bas_o.W_Q[:, None] * dr_end['Q_n'] * np.abs(pr_end['Del_n'])) / 12.0)
    print(f"  [Thm 1C] Bloch-Messiah err={bm_err:.2e} | static ||[H(lam),R]||={comm_stat:.2e} | "
          f"20O K=1/2 max|h_off|={max_hoff:.2f} MeV, chi_off(20O)={doff_o20:.4f}, chi_off(44Ca)={doff_ca44:.4f}")
    print(f"  [Thm 1C] Isolated resting 20O under Cb-TDHFB (10 fm/c): dE={E_rest_end - o_hfb['E_tot']:+.3f} MeV, "
          f"Del_n: {o_hfb['Del_n']:.3f} -> {Del_rest_end:.3f} MeV ({100*(Del_rest_end/o_hfb['Del_n']-1):+.1f}%)")
    assert bm_err < 1e-12 and comm_stat < 5e-3 and max_hoff > 40.0 and (E_rest_end - o_hfb['E_tot']) > 0.5

    # --- Galilean Boost Invariance Check on Superfluid 20O (with time-odd spin-orbit) ---
    q_b = 2.0 * np.pi / bas_o.L_z
    E_b_ex = 20.0 * H2M * (q_b ** 2)
    pu_z = np.exp(+1j * q_b * bas_o.z); pv_z = np.exp(-1j * q_b * bas_o.z)
    rn_b, kn_b, rp_b, kp_b = [], [], [], []
    for blk, Un, Vn, Up, Vp in zip(bas_o.blocks, o_hfb['Un'], o_hfb['Vn'], o_hfb['Up'], o_hfb['Vp']):
        ntot = blk['n_up'] + blk['n_dn']
        pu = np.tile(pu_z, ntot)[:, None]; pv = np.tile(pv_z, ntot)[:, None]
        Unb, Vnb = Un * pu, Vn * pv; Upb, Vpb = Up * pu, Vp * pv
        rn_b.append(Vnb.conj() @ Vnb.T); kn_b.append(Vnb.conj() @ Unb.T)
        rp_b.append(Vpb.conj() @ Vpb.T); kp_b.append(Vpb.conj() @ Upb.T)
    db = bas_o.densities_from_rhokap(rn_b, kn_b, rp_b, kp_b)
    pb = bas_o.potentials_and_energy(db, -155.0, -155.0)
    E_b = float(db['E_kin'] + pb['E_homo'] + pb['E_grad'] + pb['E_coul_dir']
                + pb['E_coul_ex'] + pb['E_so'] + pb['E_pair_n'] + pb['E_pair_p'])
    b_err = abs((E_b - o_hfb['E_tot']) - E_b_ex)
    print(f"  [Boost]  Superfluid 20O Galilean boost (q=2pi/Lz): dE={E_b-o_hfb['E_tot']:.6f} vs analytical {E_b_ex:.6f} (err={b_err:.2e} MeV)")
    assert b_err < 1e-2

    states = {
        'o_hfb': _strip(o_hfb), 'o_bcs': _strip(o_bcs), 'o_hf': _strip(o_hf),
        'o_hfb_s': _strip(o_hfb_s), 'o_bcs_s': _strip(o_bcs_s),
        'ca40_hfb': _strip(ca40_hfb), 'ca44_hfb': _strip(ca44_hfb),
        'ca40_bcs': _strip(ca40_bcs), 'ca44_bcs': _strip(ca44_bcs),
        'ca40_hf': _strip(ca40_hf), 'ca44_hf': _strip(ca44_hf),
    }
    diag_m2 = dict(chi_off_20O=doff_o20, chi_off_44Ca=doff_ca44, max_hoff_20O=max_hoff)
    grids = dict(o_s=bas_o, ca_s=bas_ca)
    return states, diag_m2, grids


# =============================================================================
# MODULE 3: Live 3D Axial SeaLL1 Collisions (27 Parallel Spawn Trajectories)
# =============================================================================
def run_module_3(states, grids):
    o_b = AxialSeaLL1(5, 1.9, 36, 36.0)
    ca_b = AxialSeaLL1(6, 2.0, 34, 34.0)
    jobs = [
        # --- Longest full TDHFB runs first ---
        dict(tag="CaCa|TDHFB(HFB)|50.0",       kind='CaCa', state1='ca40_hfb', state2='ca44_hfb', method='tdhfb', g=-145.0, E_cm=50.0, dt=0.90, t_max=360.0),
        dict(tag="20O|SUB|TDHFB(HFB)|pi/2",    kind='20O',  state='o_hfb',   method='tdhfb', g=-155.0, eta=0.0, E_cm=9.0,  dphi=0.5 * np.pi, dt=0.90, t_max=700.0),
        dict(tag="20O|SURF|TDHFB(HFB)|pi/2",   kind='20O',  state='o_hfb_s', method='tdhfb', g=-370.0, eta=1.0, E_cm=9.0,  dphi=0.5 * np.pi, dt=0.90, t_max=700.0),
        dict(tag="20O|THR|TDHFB(HFB)|0|9.3",   kind='20O',  state='o_hfb',   method='tdhfb', g=-155.0, eta=0.0, E_cm=9.30, dphi=0.0,           dt=0.85, t_max=520.0),
        dict(tag="20O|THR|TDHFB(HFB)|0|9.5",   kind='20O',  state='o_hfb',   method='tdhfb', g=-155.0, eta=0.0, E_cm=9.50, dphi=0.0,           dt=0.85, t_max=560.0),
        dict(tag="20O|THR|TDHFB(HFB)|p|9.7",   kind='20O',  state='o_hfb',   method='tdhfb', g=-155.0, eta=0.0, E_cm=9.70, dphi=np.pi,         dt=0.85, t_max=560.0),
        dict(tag="20O|THR|TDHFB(HFB)|p|9.9",   kind='20O',  state='o_hfb',   method='tdhfb', g=-155.0, eta=0.0, E_cm=9.90, dphi=np.pi,         dt=0.85, t_max=600.0),
        # --- Cb-TDHFB / FOA / TDHF runs (including 45-deg rotated canonical basis on identical initial state!) ---
        dict(tag="20O|SUB|Cb-loc(BCS)|pi/2",   kind='20O',  state='o_bcs',   method='cb_local',    g=-244.0, eta=0.0, E_cm=9.0,  dphi=0.5 * np.pi, dt=0.70, t_max=700.0, defects=True),
        dict(tag="20O|SUB|Cb-loc(45d)|pi/2",   kind='20O',  state='o_bcs',   method='cb_local',    g=-244.0, eta=0.0, E_cm=9.0,  dphi=0.5 * np.pi, dt=0.70, t_max=700.0, basis_rot_deg=45.0),
        dict(tag="20O|SUB|Cb-loc(HFB)|pi/2",   kind='20O',  state='o_hfb',   method='cb_local',    g=-155.0, eta=0.0, E_cm=9.0,  dphi=0.5 * np.pi, dt=0.70, t_max=700.0, n_cut=5e-4),
        dict(tag="20O|SUB|Cb-mono|pi/2",       kind='20O',  state='o_bcs',   method='cb_monopole', g=-244.0, eta=0.0, E_cm=9.0,  dphi=0.5 * np.pi, dt=0.70, t_max=700.0),
        dict(tag="20O|SUB|FOA|pi/2",           kind='20O',  state='o_bcs',   method='foa',         g=-244.0, eta=0.0, E_cm=9.0,  dphi=0.5 * np.pi, dt=0.70, t_max=700.0),
        dict(tag="20O|SURF|Cb-loc|pi/2",       kind='20O',  state='o_bcs_s', method='cb_local',    g=-760.0, eta=1.0, E_cm=9.0,  dphi=0.5 * np.pi, dt=0.70, t_max=700.0),
        dict(tag="20O|THR|Cb-loc|0|9.55",      kind='20O',  state='o_bcs',   method='cb_local',    g=-244.0, eta=0.0, E_cm=9.55, dphi=0.0,           dt=0.70, t_max=560.0),
        dict(tag="20O|THR|Cb-loc|p|9.55",      kind='20O',  state='o_bcs',   method='cb_local',    g=-244.0, eta=0.0, E_cm=9.55, dphi=np.pi,         dt=0.70, t_max=560.0),
        dict(tag="20O|THR|Cb-loc|0|9.70",      kind='20O',  state='o_bcs',   method='cb_local',    g=-244.0, eta=0.0, E_cm=9.70, dphi=0.0,           dt=0.70, t_max=560.0),
        dict(tag="20O|THR|Cb-loc|p|9.70",      kind='20O',  state='o_bcs',   method='cb_local',    g=-244.0, eta=0.0, E_cm=9.70, dphi=np.pi,         dt=0.70, t_max=560.0),
        dict(tag="20O|THR|Cb-mono|p|9.65",     kind='20O',  state='o_bcs',   method='cb_monopole', g=-244.0, eta=0.0, E_cm=9.65, dphi=np.pi,         dt=0.70, t_max=600.0),
        dict(tag="20O|THR|Cb-mono|0|9.70",     kind='20O',  state='o_bcs',   method='cb_monopole', g=-244.0, eta=0.0, E_cm=9.70, dphi=0.0,           dt=0.70, t_max=600.0),
        dict(tag="20O|THR|FOA|p|9.70",         kind='20O',  state='o_bcs',   method='foa',         g=-244.0, eta=0.0, E_cm=9.70, dphi=np.pi,         dt=0.70, t_max=560.0),
        dict(tag="20O|THR|TDHF|0|8.90",        kind='20O',  state='o_hf',    method='tdhf',        g=0.0,    eta=0.0, E_cm=8.90, dphi=0.0,           dt=0.70, t_max=520.0),
        dict(tag="20O|THR|TDHF|0|9.10",        kind='20O',  state='o_hf',    method='tdhf',        g=0.0,    eta=0.0, E_cm=9.10, dphi=0.0,           dt=0.70, t_max=560.0),
        dict(tag="CaCa|Cb-loc(act)|50.0",      kind='CaCa', state1='ca40_bcs', state2='ca44_bcs', method='cb_local',    g=-209.0, E_cm=50.0, dt=0.80, t_max=360.0),
        dict(tag="CaCa|Cb-loc(+emp)|50.0",     kind='CaCa', state1='ca40_bcs', state2='ca44_bcs', method='cb_local',    g=-209.0, E_cm=50.0, dt=0.80, t_max=360.0, extra_empty=True),
        dict(tag="CaCa|Cb-mono|50.0",          kind='CaCa', state1='ca40_bcs', state2='ca44_bcs', method='cb_monopole', g=-209.0, E_cm=50.0, dt=0.80, t_max=360.0),
        dict(tag="CaCa|FOA|50.0",              kind='CaCa', state1='ca40_bcs', state2='ca44_bcs', method='foa',         g=-209.0, E_cm=50.0, dt=0.80, t_max=360.0),
        dict(tag="CaCa|TDHF|50.0",             kind='CaCa', state1='ca40_hf',  state2='ca44_hf',  method='tdhf',        g=0.0,    E_cm=50.0, dt=0.80, t_max=360.0),
    ]
    n_workers = min(len(jobs), _effective_cpus(cap=12))
    print("\n" + "=" * 78)
    print(f"[M3] MATCHED-FUNCTIONAL 3D AXIAL SeaLL1 COLLISIONS ({n_workers} SPAWN WORKERS, {len(jobs)} JOBS)")
    print("=" * 78)

    t_pool = time.time()
    ctx = mp.get_context("spawn")
    res_by_tag = {}
    with ProcessPoolExecutor(max_workers=n_workers, mp_context=ctx, initializer=_init_workers,
                             initargs=(states, grids['o_s'], o_b, grids['ca_s'], ca_b)) as ex:
        futs = {ex.submit(_run_worker_job, j): j['tag'] for j in jobs}
        for fut in as_completed(futs):
            r = fut.result()
            res_by_tag[r['tag']] = r

    print(f"  Completed all {len(jobs)} 3D axial trajectories in {time.time() - t_pool:.1f}s (slowest job: {max(r['wall_s'] for r in res_by_tag.values()):.1f}s)!\n")
    print("  --- Suite A1: 20O + 20O Sub-Barrier Josephson (E_cm = 9.0 MeV, dphi = pi/2) ---")
    for tag in ["20O|SUB|TDHFB(HFB)|pi/2", "20O|SUB|Cb-loc(HFB)|pi/2", "20O|SUB|Cb-loc(BCS)|pi/2",
                "20O|SUB|Cb-loc(45d)|pi/2", "20O|SUB|Cb-mono|pi/2", "20O|SUB|FOA|pi/2",
                "20O|SURF|TDHFB(HFB)|pi/2", "20O|SURF|Cb-loc|pi/2"]:
        r = res_by_tag[tag]
        extra = f" | rot_err={r['max_rot_err']:.1e}" if "45d" in tag else ""
        print(f"    {tag:26s} | res={str(r['reseparated']):5s} | Rmin={r['R_min']:5.2f} | "
              f"dNL={r['dNL_end']:+.4f} (pk={r['peak_dNL']:+.4f}) | dE={r['dE_max']:.2e} | dPz={r['dPz_max']:.2e} | TKE={r['TKE']:5.2f}{extra}")
        if r['def_chk']:
            dc = r['def_chk']
            print(f"      -> Live Thm 2 at t={dc['t']:.1f}: dE/dt num={dc['dE_num']:+.4e} ana={dc['dE_ana']:+.4e} | "
                  f"dPz/dt num={dc['dPz_num']:+.4e} ana={dc['dPz_ana']:+.4e} | "
                  f"dz_def num={dc['dz_num']:+.4e} ana={dc['dz_ana']:+.4e}")

    r_f_sub = res_by_tag["20O|SUB|TDHFB(HFB)|pi/2"]
    r_c_sub = res_by_tag["20O|SUB|Cb-loc(BCS)|pi/2"]
    r_c45_sub = res_by_tag["20O|SUB|Cb-loc(45d)|pi/2"]
    r_ch_sub = res_by_tag["20O|SUB|Cb-loc(HFB)|pi/2"]
    r_m_sub = res_by_tag["20O|SUB|Cb-mono|pi/2"]
    r_foa_sub = res_by_tag["20O|SUB|FOA|pi/2"]
    r_fs_sub = res_by_tag["20O|SURF|TDHFB(HFB)|pi/2"]
    r_cs_sub = res_by_tag["20O|SURF|Cb-loc|pi/2"]
    assert r_f_sub['dNL_end'] < -0.10 and r_f_sub['dE_max'] < 5e-3
    assert r_c_sub['dNL_end'] > +0.50 and r_c_sub['dE_max'] > 0.40
    assert r_c45_sub['max_rot_err'] < 1e-13 and abs(r_c45_sub['dNL_end'] - r_c_sub['dNL_end']) > 0.50 and r_c45_sub['peak_dNL'] < 0.0
    assert r_ch_sub['dNL_end'] > +0.30 and r_ch_sub['dE_max'] > 1.00
    assert abs(r_m_sub['peak_dNL']) > 1.50 and r_m_sub['dPz_max'] > 0.10
    assert abs(r_foa_sub['dNL_end']) < 1e-3
    assert r_fs_sub['dNL_end'] < -0.20 and r_cs_sub['dNL_end'] > +0.15 and r_cs_sub['dE_max'] > r_c_sub['dE_max']
    dc = r_c_sub['def_chk']
    assert abs(dc['dE_num'] - dc['dE_ana']) / max(abs(dc['dE_ana']), 1e-6) < 0.05
    assert abs(dc['dz_num'] - dc['dz_ana']) / max(abs(dc['dz_ana']), 1e-6) < 0.05

    print("\n  --- Suite A2: 20O + 20O Fusion Threshold, Soliton Barrier & Neck Pairing Force ---")
    for tag in ["20O|THR|TDHFB(HFB)|0|9.3", "20O|THR|TDHFB(HFB)|0|9.5",
                "20O|THR|TDHFB(HFB)|p|9.7", "20O|THR|TDHFB(HFB)|p|9.9",
                "20O|THR|Cb-loc|0|9.55", "20O|THR|Cb-loc|p|9.55",
                "20O|THR|Cb-loc|0|9.70", "20O|THR|Cb-loc|p|9.70",
                "20O|THR|Cb-mono|p|9.65", "20O|THR|Cb-mono|0|9.70",
                "20O|THR|FOA|p|9.70", "20O|THR|TDHF|0|8.90", "20O|THR|TDHF|0|9.10"]:
        r = res_by_tag[tag]
        fp_str = f"{r['F_pair_Rmin']:.2e}" if r['F_pair_Rmin'] < 1e-3 else f"{r['F_pair_Rmin']:8.4f}"
        print(f"    {tag:26s} | fused={str(r['fused_phys']):5s} | Rmin={r['R_min']:5.2f} | "
              f"F_pair(Rmin)={fp_str} MeV/fm | dE={r['dE_max']:.2e}")
    assert (not res_by_tag["20O|THR|TDHFB(HFB)|0|9.3"]['fused_phys']) and res_by_tag["20O|THR|TDHFB(HFB)|0|9.5"]['fused_phys']
    assert (not res_by_tag["20O|THR|TDHFB(HFB)|p|9.7"]['fused_phys']) and res_by_tag["20O|THR|TDHFB(HFB)|p|9.9"]['fused_phys']
    assert (res_by_tag["20O|THR|TDHFB(HFB)|0|9.3"]['F_pair_Rmin'] > 0.01
            and res_by_tag["20O|THR|TDHFB(HFB)|0|9.5"]['F_pair_Rmin'] > 0.20
            and res_by_tag["20O|THR|TDHFB(HFB)|p|9.7"]['F_pair_Rmin'] < 1e-3
            and res_by_tag["20O|THR|TDHFB(HFB)|p|9.9"]['F_pair_Rmin'] < 1e-3)
    assert (not res_by_tag["20O|THR|Cb-loc|0|9.55"]['fused_phys']) and res_by_tag["20O|THR|Cb-loc|0|9.70"]['fused_phys']
    assert (not res_by_tag["20O|THR|Cb-loc|p|9.55"]['fused_phys']) and res_by_tag["20O|THR|Cb-loc|p|9.70"]['fused_phys']
    assert res_by_tag["20O|THR|Cb-mono|p|9.65"]['fused_phys'] and (not res_by_tag["20O|THR|Cb-mono|0|9.70"]['fused_phys'])
    assert res_by_tag["20O|THR|FOA|p|9.70"]['fused_phys']
    assert (not res_by_tag["20O|THR|TDHF|0|8.90"]['fused_phys']) and res_by_tag["20O|THR|TDHF|0|9.10"]['fused_phys']

    print("\n  --- Suite B: 40Ca (normal) + 44Ca (superfluid) at Sub-Barrier E_cm = 50.0 MeV ---")
    for tag in ["CaCa|TDHFB(HFB)|50.0", "CaCa|Cb-loc(act)|50.0", "CaCa|Cb-loc(+emp)|50.0",
                "CaCa|Cb-mono|50.0", "CaCa|FOA|50.0", "CaCa|TDHF|50.0"]:
        r = res_by_tag[tag]
        print(f"    {tag:24s} | res={str(r['reseparated']):5s} | Rmin={r['R_min']:5.2f} | "
              f"dNL={r['dNL_end']:+.4f} | DelCa={r['Del_Ca_end']:.4f}(pk={r['Del_Ca_peak']:.4f}) | "
              f"P1n={r['P1n']:.4f} P2n={r['P2n']:.5f} R2n={r['R2n']:.2f} | dE={r['dE_max']:.2e}")
    rf_ca = res_by_tag["CaCa|TDHFB(HFB)|50.0"]
    rc_ca = res_by_tag["CaCa|Cb-loc(act)|50.0"]
    re_ca = res_by_tag["CaCa|Cb-loc(+emp)|50.0"]
    rm_ca = res_by_tag["CaCa|Cb-mono|50.0"]
    rfoa_ca = res_by_tag["CaCa|FOA|50.0"]
    rtdhf_ca = res_by_tag["CaCa|TDHF|50.0"]
    assert rf_ca['reseparated'] and rf_ca['dE_max'] < 2e-3
    assert rf_ca['R2n'] > 1.65 * rc_ca['R2n'] and rf_ca['R2n'] > 1.8 * rtdhf_ca['R2n']
    assert re_ca['R2n'] > rc_ca['R2n'] and re_ca['R2n'] < rf_ca['R2n']
    assert rm_ca['Del_Ca_peak'] > 0.50 and rm_ca['dNL_end'] < -0.10
    assert abs(rfoa_ca['R2n'] - rc_ca['R2n']) / rc_ca['R2n'] < 0.25
    return res_by_tag


# =============================================================================
# MODULE 4: Computed Dimensionless Diagnostics from Matched 3D SeaLL1 Runs
# =============================================================================
def run_module_4(diag_m2, res_by_tag):
    print("\n" + "=" * 78)
    print("[M4] COMPUTED DIMENSIONLESS DIAGNOSTICS (3D AXIAL SeaLL1 BENCHMARKS)")
    print("=" * 78)
    r_f_sub = res_by_tag["20O|SUB|TDHFB(HFB)|pi/2"]
    r_c_sub = res_by_tag["20O|SUB|Cb-loc(BCS)|pi/2"]
    r_c45_sub = res_by_tag["20O|SUB|Cb-loc(45d)|pi/2"]
    r_cs_sub = res_by_tag["20O|SURF|Cb-loc|pi/2"]
    r_t0 = res_by_tag["20O|THR|TDHFB(HFB)|0|9.3"]
    r_t0f = res_by_tag["20O|THR|TDHFB(HFB)|0|9.5"]
    r_tp = res_by_tag["20O|THR|TDHFB(HFB)|p|9.7"]
    r_tpf = res_by_tag["20O|THR|TDHFB(HFB)|p|9.9"]
    r_c_fus = res_by_tag["20O|THR|Cb-loc|0|9.70"]
    rf_ca = res_by_tag["CaCa|TDHFB(HFB)|50.0"]
    rc_ca = res_by_tag["CaCa|Cb-loc(act)|50.0"]
    re_ca = res_by_tag["CaCa|Cb-loc(+emp)|50.0"]

    chi_sol_20O = 0.40 / 9.60  # Delta E_s / V_B_avg
    chi_E_20O_sub = r_c_sub['dE_max'] / 9.0
    chi_E_20O_surf = r_cs_sub['dE_max'] / 9.0
    chi_E_20O_fus = r_c_fus['dE_max'] / 9.70
    chi_E_Ca = rc_ca['dE_max'] / 50.0

    print(f"  (1) Off-diagonal pairing fraction chi_off = ||Delta_off||_F / ||Delta||_F:")
    print(f"        Static HFB 20O (K=1/2) = {diag_m2['chi_off_20O']:.4f} | 44Ca (K=1/2) = {diag_m2['chi_off_44Ca']:.4f}")
    print(f"  (2) Neck pairing force (Theorem 2B) & soliton barrier ratio chi_sol = Delta E_s / V_B:")
    print(f"        20O+20O TDHFB F_pair(Rmin): dphi=0 bounce/fuse = {r_t0['F_pair_Rmin']:.4f}/{r_t0f['F_pair_Rmin']:.4f} MeV/fm vs "
          f"dphi=pi = {r_tp['F_pair_Rmin']:.2e}/{r_tpf['F_pair_Rmin']:.2e} MeV/fm | chi_sol = {chi_sol_20O:.4f}")
    print(f"  (3) Sub-barrier 20O+20O canonical-basis dependence (identical initial rho, kappa):")
    print(f"        TDHFB dNL={r_f_sub['dNL_end']:+.4f} | Cb(theta=0)={r_c_sub['dNL_end']:+.4f} | "
          f"Cb(theta=45d)={r_c45_sub['dNL_end']:+.4f} (peak {r_c45_sub['peak_dNL']:+.4f})")
    print(f"  (4) Sub-barrier 40Ca+44Ca like-for-like errors relative to full TDHFB:")
    print(f"        Cb-loc(act):  P1n {100*(rc_ca['P1n']/rf_ca['P1n']-1):+.1f}%, P2n {100*(rc_ca['P2n']/rf_ca['P2n']-1):+.1f}%, "
          f"R2n {100*(rc_ca['R2n']/rf_ca['R2n']-1):+.1f}%, DelCa {100*(rc_ca['Del_Ca_end']/rf_ca['Del_Ca_end']-1):+.1f}%")
    print(f"        Cb-loc(+emp): P1n {100*(re_ca['P1n']/rf_ca['P1n']-1):+.1f}%, P2n {100*(re_ca['P2n']/rf_ca['P2n']-1):+.1f}%, "
          f"R2n {100*(re_ca['R2n']/rf_ca['R2n']-1):+.1f}%, DelCa {100*(re_ca['Del_Ca_end']/rf_ca['Del_Ca_end']-1):+.1f}%")
    print(f"  (5) Cumulative energy-drift fraction chi_E = dE_max / E_cm (local Cb-TDHFB):")
    print(f"        20O+20O sub vol={chi_E_20O_sub:.4f}, sub surf={chi_E_20O_surf:.4f}, "
          f"fusion={chi_E_20O_fus:.4f} | 40Ca+44Ca sub={chi_E_Ca:.5f}")
    print("  [Scope Note] Heavy/superheavy systems (48Ca+252Cf, 40Ca+96Zr, 236U, 240Pu) are NOT")
    print("               computed here and remain open for matched-EDF 3D TDHFB vs TDHF+BCS runs.")


if __name__ == "__main__":
    t_start = time.time()
    run_module_1()
    states, diag_m2, grids = run_module_2()
    res_by_tag = run_module_3(states, grids)
    run_module_4(diag_m2, res_by_tag)
    total_s = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL PC-007202 VERIFICATION MODULES PASSED (exit 0) in {total_s:.1f}s!")
    print("=" * 78)
