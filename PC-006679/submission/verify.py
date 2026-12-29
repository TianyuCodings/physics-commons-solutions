#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons Problem PC-006679 (PC-6679):
  "Existence of a second superconducting dome with higher maximum Tc under electron doping
   in bilayer nickelates"

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no network, no external files).
Target runtime: ~60-120 s (well under 5 minutes).

Verifies all five pillars of SOLUTION.md:
  1. Exact reproduction of Wang, Yuan & Yang (arXiv:2606.04821v2) Fig. 1(a) DSB+BSE
     (Eqs. S8-S15) and exact machine-precision verification of the Particle-Hole Duality
     Theorem (Theorem 1).
  2. Closed-form O(V^2) analytical formula for the VBS occupancy shift delta_d^{VBS} > 0
     vs full self-consistent DSB, AND proof/verification of the Continuum Logarithmic BCS
     Tail Theorem inside the VBS (Theorem 2: d lambda_BSE / d ln(1/T) -> K(0,0) * tilde_rho_4(0)).
  3. DSB sensitivity to realistic 15 GPa DFT d_{x^2-y^2} dispersion (Liu et al. arXiv:2605.17520
     Table S1), chemical potential mu, and doping-renormalized J_eff = J(1 - |delta_d|)^2,
     plus continuum-k phase boundary J_c(U) (NN vs 15 GPa DFT).
  4. Unit tests of the parity-blocked (P_z = +/-1) single-rung Nambu ED-CDMFT solver
     (non-interacting Nambu limit, exact atomic dimer singlet-triplet gaps, Lanczos T=0
     vs full Lehmann beta=200, and exact many-body PH symmetry at mu_c = 0).
  5. Non-perturbative single-rung Nambu ED-CDMFT across the microscopic hierarchy:
     - Model A (exact t-V-J-U of 2606.04821 Eqs. S1-S7, t_perp=0): confirms two separated
       s^pm domes, positive VBS shift, higher electron-doped pairing, dome merger at J=0.25,
       n_b=2 vs n_b=3 bath convergence, and direct finite-T Lehmann Tc^(e) > Tc^(h).
     - Model B (actual Eq. (1) of 2606.04821 with coherent t_perp restored, J=0, t_z=0):
       shows coherent 2*t_perp splitting strongly suppresses pairing as t_perp rises 0.6->0.8->0.935.
     - Model C (Mo, Zheng & Wu arXiv:2508.04554 dispersive bilayer Hubbard, t_perp=0.80,
       t_z=0.25, t_x'=-0.15, t_z'=0.05, mu_c=-1.20) + step-by-step ablation + U=9 + 15 GPa DFT:
       reproduces hole-doped peak, discovers the second antibonding-delta-band electron-doped
       peak at delta_d ~ -0.09 (missed by 2508.04554 which stopped at delta_z = -0.04), proves
       REVERSED peak hierarchy (|Phi_d|^(e,max)/|Phi_d|^(h,max) = 0.59 < 1, |Phi_c| ratio = 0.23 < 1),
       and verifies the independent spectroscopic/occupancy diagnostic (gamma-pocket A_gam(pi,pi)
       vs delta-pocket A_del(0,0)).
"""
import sys
import time
from itertools import combinations
import numpy as np
from scipy.linalg import eigh
from scipy.optimize import brentq, least_squares
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh

T_GLOBAL_START = time.time()


# =============================================================================
# PART A: DYNAMIC SCHWINGER BOSON (DSB) + BETHE-SALPETER EQUATION (BSE) SOLVER
#         (Exact implementation of Eqs. S8-S15 of arXiv:2606.04821v2)
# =============================================================================

def make_bz_grid(nk=36, t=1.0, tp=0.0, tpp=0.0, mu=-1.44):
    """Irreducible Brillouin-zone wedge (0 <= ky <= kx <= pi) with weights summing to 1."""
    ks = (np.arange(nk) + 0.5) * np.pi / nk
    kx, ky = np.meshgrid(ks, ks, indexing='ij')
    mask = ky <= kx
    kx_w, ky_w = kx[mask], ky[mask]
    w = np.where(np.isclose(kx_w, ky_w), 1.0, 2.0)
    w /= np.sum(w)
    cx, cy = np.cos(kx_w), np.cos(ky_w)
    eps = (-2.0 * t * (cx + cy)
           - 4.0 * tp * (cx * cy)
           - 2.0 * tpp * (np.cos(2.0 * kx_w) + np.cos(2.0 * ky_w))
           - mu)
    xi2 = (cx - cy) ** 2
    return eps, xi2, w


class DSBSolver:
    """High-precision FFT + piecewise-linear Fourier + Newton/Brent DSB+BSE solver."""

    def __init__(self, T, V=0.5, U=7.0, J=0.5, mu=-1.44, M=1024, nk=36,
                 t=1.0, tp=0.0, tpp=0.0, g_override=None):
        self.T = float(T)
        self.beta = 1.0 / self.T
        self.V = float(V)
        self.g = float(g_override) if g_override is not None else 2.0 * self.V
        self.U = float(U)
        self.J = float(J)
        self.mu = float(mu)
        self.M = int(M)
        self.dtau = self.beta / self.M
        self.tau = np.arange(self.M) * self.dtau
        self.n_idx = np.fft.fftfreq(self.M, d=1.0 / self.M).astype(int)
        self.wn = (2 * self.n_idx + 1) * np.pi * self.T
        self.vn = (2 * self.n_idx) * np.pi * self.T
        self.phase_f = np.exp(-1j * np.pi * np.arange(self.M) / self.M)
        self.phase_f_inv = np.exp(+1j * np.pi * np.arange(self.M) / self.M)
        self.eps_k, self.xi2_k, self.w_k = make_bz_grid(nk=nk, t=t, tp=tp, tpp=tpp, mu=mu)
        self.mean_xi2 = float(np.sum(self.w_k * self.xi2_k))
        self.w_int_f, self.c0_f = self._pwl_weights(self.wn)
        self.w_int_b, self.c0_b = self._pwl_weights(self.vn)

    def _pwl_weights(self, w):
        wh = w * self.dtau
        c0 = np.empty_like(wh, dtype=np.complex128)
        w_int = np.empty_like(wh, dtype=np.float64)
        small = np.abs(wh) < 1e-4
        xs = wh[small]
        c0[small] = 0.5 + 1j * xs / 6.0 - xs**2 / 24.0 - 1j * xs**3 / 120.0 + xs**4 / 720.0
        w_int[small] = 1.0 - xs**2 / 12.0 + xs**4 / 360.0
        xl = wh[~small]
        c0[~small] = (np.exp(1j * xl) - 1.0 - 1j * xl) / (-xl**2)
        w_int[~small] = (2.0 - 2.0 * np.cos(xl)) / (xl**2)
        return w_int, c0

    def _fermi_ref(self, e0):
        e0 = float(np.clip(e0, -100.0, 100.0))
        x = self.beta * e0
        if x >= 0:
            ex = np.exp(-min(x, 500.0))
            gtau = -np.exp(np.clip(-e0 * self.tau, -500.0, 0.0)) / (1.0 + ex)
            nF = ex / (1.0 + ex)
        else:
            ex = np.exp(max(x, -500.0))
            gtau = -np.exp(np.clip(e0 * (self.beta - self.tau), -500.0, 0.0)) / (ex + 1.0)
            nF = 1.0 / (ex + 1.0)
        return 1.0 / (1j * self.wn - e0), gtau, nF

    def _bose_ref(self, e0):
        e0 = max(float(e0), 1e-6)
        x = self.beta * e0
        ex = 0.0 if x > 500.0 else np.exp(-x)
        nB = 0.0 if x > 500.0 else ex / (1.0 - ex)
        gtau = -np.exp(np.clip(-e0 * self.tau, -500.0, 0.0)) / (1.0 - ex)
        return 1.0 / (1j * self.vn - e0), gtau, nB

    def fermi_occ(self, Gw, e0):
        e0 = float(np.clip(e0, -100.0, 100.0))
        x = self.beta * e0
        nF = (np.exp(-min(x, 500.0)) / (1.0 + np.exp(-min(x, 500.0))) if x >= 0
              else 1.0 / (np.exp(max(x, -500.0)) + 1.0))
        return float(self.T * np.sum(Gw - 1.0 / (1j * self.wn - e0)).real + nF)

    def bose_nb(self, Gb, e0):
        e0 = max(float(e0), 1e-6)
        x = self.beta * e0
        nB = 0.0 if x > 500.0 else np.exp(-x) / (1.0 - np.exp(-x))
        return -2.0 * float(self.T * np.sum(Gb - 1.0 / (1j * self.vn - e0)).real - nB)

    def fermi_w_to_tau(self, Gw, c1=1.0, e0=0.0):
        gw_ref, gt_ref, nF_ref = self._fermi_ref(e0)
        dGt = (self.T * np.fft.fft(Gw - c1 * gw_ref) * self.phase_f).real
        return dGt + c1 * gt_ref, float(dGt[0] + c1 * nF_ref)

    def bose_v_to_tau(self, Gv, c1=1.0, e0=1.0):
        gv_ref, gt_ref, nB_ref = self._bose_ref(e0)
        dGt = (self.T * np.fft.fft(Gv - c1 * gv_ref)).real
        return dGt + c1 * gt_ref, float(dGt[0] - c1 * nB_ref)

    def ft_tau_to_w(self, Ft_plus, F_beta, fermionic=True):
        arr = Ft_plus.copy()
        arr[0] = 0.0
        if fermionic:
            S_int = self.M * np.fft.ifft(arr * self.phase_f_inv)
            return self.dtau * (self.w_int_f * S_int + self.c0_f * Ft_plus[0] - np.conj(self.c0_f) * F_beta)
        S_int = self.M * np.fft.ifft(arr)
        return self.dtau * (self.w_int_b * S_int + self.c0_b * Ft_plus[0] + np.conj(self.c0_b) * F_beta)

    def eval_Gc_bar(self, Sig_c):
        pos = self.wn > 0
        z = 1j * self.wn[pos, None] - self.eps_k[None, :] - Sig_c[pos, None] * self.xi2_k[None, :]
        Gc_pos = np.sum((self.w_k * self.xi2_k)[None, :] / z, axis=1)
        Gc_bar = np.empty(self.M, dtype=np.complex128)
        Gc_bar[pos] = Gc_pos
        Gc_bar[~pos] = np.conj(Gc_pos[::-1])
        return Gc_bar

    def _saddle_newton(self, Sig_chi, Sig_zeta, Sig_b, delta_d, lam0, mup0, Delta0):
        if Delta0 <= 1e-7 or self.J <= 0:
            return None
        ReSb0 = float(Sig_b[0].real)
        lam, mup, Delta = float(lam0), float(mup0), float(Delta0)
        invJ = 1.0 / self.J
        for _ in range(12):
            e_chi, e_zeta = lam + mup, lam - mup + self.U
            Gchi = 1.0 / (1j * self.wn - e_chi - Sig_chi)
            Gzeta = 1.0 / (1j * self.wn - e_zeta - Sig_zeta)
            n_chi, n_zeta = self.fermi_occ(Gchi, e_chi), self.fermi_occ(Gzeta, e_zeta)
            gb = 1j * self.vn - lam - Sig_b
            denom = np.abs(gb) ** 2 - Delta * Delta
            if float(np.min(denom)) <= 1e-12:
                return None
            Gb = np.conj(gb) / denom
            n_b = self.bose_nb(Gb, max(lam + ReSb0, 0.05))
            E0 = np.sqrt(max(float(denom[0]), 1e-14))
            x0 = 0.5 * self.beta * E0
            coth = 1.0 / np.tanh(x0) if x0 < 50.0 else 1.0
            sum_F = float(self.T * np.sum(1.0 / denom - 1.0 / (self.vn ** 2 + E0 ** 2)).real + coth / (2.0 * E0))
            r = np.array([n_chi + n_zeta + n_b - 1.0, n_chi - n_zeta - delta_d, sum_F - invJ])
            if np.max(np.abs(r)) < 1e-10:
                return lam, mup, Delta
            dnchi_de = float(self.T * np.sum(Gchi * Gchi).real)
            dnzeta_de = float(self.T * np.sum(Gzeta * Gzeta).real)
            re_gb = gb.real
            dnb_dlam = -2.0 * float(self.T * np.sum((-denom + 2.0 * re_gb * re_gb) / (denom * denom)))
            dnb_dD = -2.0 * float(self.T * np.sum(re_gb * (2.0 * Delta) / (denom * denom)))
            dsF_dlam = float(self.T * np.sum(2.0 * re_gb / (denom * denom)))
            dsF_dD = float(self.T * np.sum(2.0 * Delta / (denom * denom)))
            Jmat = np.array([
                [dnchi_de + dnzeta_de + dnb_dlam, dnchi_de - dnzeta_de, dnb_dD],
                [dnchi_de - dnzeta_de,            dnchi_de + dnzeta_de, 0.0],
                [dsF_dlam,                        0.0,                  dsF_dD],
            ])
            try:
                step = np.linalg.solve(Jmat, -r)
            except np.linalg.LinAlgError:
                return None
            alpha = 1.0
            while alpha > 1e-3:
                lam_n, mup_n, D_n = lam + alpha * step[0], mup + alpha * step[1], Delta + alpha * step[2]
                if D_n > 1e-8 and (lam_n + ReSb0) > D_n + 1e-8:
                    gb_n = 1j * self.vn - lam_n - Sig_b
                    if float(np.min(np.abs(gb_n) ** 2 - D_n * D_n)) > 1e-12:
                        lam, mup, Delta = lam_n, mup_n, D_n
                        break
                alpha *= 0.5
            else:
                return None
        return None

    def solve_saddle(self, Sig_chi, Sig_zeta, Sig_b, delta_d, allow_pair=True, guess=None):
        if allow_pair and guess is not None:
            res_n = self._saddle_newton(Sig_chi, Sig_zeta, Sig_b, delta_d, *guess)
            if res_n is not None:
                return res_n
        ReSb0 = float(Sig_b[0].real)
        lam_min = -ReSb0 + 1e-7

        def sumF(lam_val, Delta):
            gb = 1j * self.vn - lam_val - Sig_b
            denom = np.abs(gb) ** 2 - Delta ** 2
            E0 = np.sqrt(max(float(denom[0]), 1e-14))
            x0 = 0.5 * self.beta * E0
            coth = 1.0 / np.tanh(x0) if x0 < 50.0 else 1.0
            return float(self.T * np.sum(1.0 / denom - 1.0 / (self.vn ** 2 + E0 ** 2)).real + coth / (2.0 * E0))

        def solve_mup(lam_val):
            def diff_n(mup):
                e_c, e_z = lam_val + mup, lam_val - mup + self.U
                return (self.fermi_occ(1.0 / (1j * self.wn - e_c - Sig_chi), e_c)
                        - self.fermi_occ(1.0 / (1j * self.wn - e_z - Sig_zeta), e_z) - delta_d)
            lo, hi = -15.0, self.U + 15.0
            while diff_n(lo) < 0:
                lo -= 20.0
            while diff_n(hi) > 0:
                hi += 20.0
            mup = brentq(diff_n, lo, hi, xtol=1e-11, rtol=1e-11)
            e_c, e_z = lam_val + mup, lam_val - mup + self.U
            return mup, self.fermi_occ(1.0 / (1j * self.wn - e_c - Sig_chi), e_c), self.fermi_occ(1.0 / (1j * self.wn - e_z - Sig_zeta), e_z)

        def solve_Delta(lam_val):
            gb = 1j * self.vn - lam_val - Sig_b
            Dmax = np.sqrt(float(np.min(np.abs(gb) ** 2)))
            if sumF(lam_val, 0.0) >= 1.0 / self.J:
                return 0.0
            def f_gap(lg):
                return sumF(lam_val, np.sqrt(max(Dmax * Dmax - np.exp(lg), 0.0))) - 1.0 / self.J
            hi_lg = np.log(Dmax * Dmax)
            lo_lg = hi_lg - 1.0
            while f_gap(lo_lg) < 0 and lo_lg > -40.0:
                lo_lg -= 3.0
            if f_gap(lo_lg) < 0:
                return Dmax * (1.0 - 1e-10)
            lg = brentq(f_gap, lo_lg, hi_lg, xtol=1e-11, rtol=1e-11)
            return float(np.sqrt(max(Dmax * Dmax - np.exp(lg), 0.0)))

        def eval_paired(lam_val):
            mup, nc, nz = solve_mup(lam_val)
            D = solve_Delta(lam_val)
            gb = 1j * self.vn - lam_val - Sig_b
            Gb = np.conj(gb) / (np.abs(gb) ** 2 - D ** 2)
            return nc + nz + self.bose_nb(Gb, max(lam_val + ReSb0, 0.05)) - 1.0, mup, D

        def eval_unpaired(lam_val):
            mup, nc, nz = solve_mup(lam_val)
            gb = 1j * self.vn - lam_val - Sig_b
            Gb = np.conj(gb) / (np.abs(gb) ** 2)
            return nc + nz + self.bose_nb(Gb, max(lam_val + ReSb0, 0.05)) - 1.0, mup, 0.0

        if allow_pair and self.J > 0:
            hi0 = lam_min + max(self.J, 0.5)
            while sumF(hi0, 0.0) > 1.0 / self.J:
                hi0 = lam_min + 2.0 * (hi0 - lam_min)
            lo0 = lam_min
            while sumF(lo0, 0.0) < 1.0 / self.J:
                lo0 = -ReSb0 + 0.5 * (lo0 + ReSb0)
            lam0 = brentq(lambda x: sumF(x, 0.0) - 1.0 / self.J, lo0, hi0, xtol=1e-11)
            if eval_paired(lam0 + 1e-6)[0] <= 0.0:
                hi = lam0 + max(self.J, 0.5)
                while eval_paired(hi)[0] < 0.0:
                    hi = lam0 + 2.0 * (hi - lam0)
                lam = brentq(lambda x: eval_paired(x)[0], lam0 + 1e-6, hi, xtol=1e-10, rtol=1e-10)
                _, mup, D = eval_paired(lam)
                return float(lam), float(mup), float(D)

        lo = lam_min
        while eval_unpaired(lo)[0] < 0.0:
            lo = -ReSb0 + 0.2 * (lo + ReSb0)
        hi = lam_min + 1.0
        while eval_unpaired(hi)[0] > 0.0:
            hi = lam_min + 2.0 * (hi - lam_min)
        lam = brentq(lambda x: eval_unpaired(x)[0], lo, hi, xtol=1e-10, rtol=1e-10)
        _, mup, _ = eval_unpaired(lam)
        return float(lam), float(mup), 0.0

    def solve(self, delta_d=0.1, max_iter=200, tol=1e-7, mix=0.4, init=None):
        if init is None:
            Sig_c = np.zeros(self.M, dtype=np.complex128)
            Sig_chi = np.zeros(self.M, dtype=np.complex128)
            Sig_zeta = np.zeros(self.M, dtype=np.complex128)
            Sig_b = np.zeros(self.M, dtype=np.complex128)
            guess = None
        else:
            Sig_c, Sig_chi, Sig_zeta, Sig_b, guess = [x.copy() if isinstance(x, np.ndarray) else x for x in init]
        g2 = self.g ** 2
        diff = 1.0
        for it in range(max_iter):
            lam, mup, Delta = self.solve_saddle(Sig_chi, Sig_zeta, Sig_b, delta_d, guess=guess)
            guess = (lam, mup, Delta) if Delta > 1e-7 else None
            Gc_bar = self.eval_Gc_bar(Sig_c)
            Gchi = 1.0 / (1j * self.wn - lam - mup - Sig_chi)
            Gzeta = 1.0 / (1j * self.wn - lam + mup - self.U - Sig_zeta)
            gb = 1j * self.vn - lam - Sig_b
            Gb = np.conj(gb) / (np.abs(gb) ** 2 - Delta ** 2)
            Gc_t, nc_bar = self.fermi_w_to_tau(Gc_bar, c1=self.mean_xi2, e0=0.0)
            Gchi_t, n_chi = self.fermi_w_to_tau(Gchi, c1=1.0, e0=lam + mup)
            Gzeta_t, n_zeta = self.fermi_w_to_tau(Gzeta, c1=1.0, e0=lam - mup + self.U)
            Gb_t, gb0_m = self.bose_v_to_tau(Gb, c1=1.0, e0=max(lam + float(Sig_b[0].real), 0.1))

            def rev_tau(Gt, Gbeta):
                out = np.empty_like(Gt)
                out[0] = Gbeta
                out[1:] = Gt[1:][::-1]
                return out, Gt[0]

            Gc_rev, Gc_rev_b = rev_tau(Gc_t, -nc_bar)
            Gchi_rev, Gchi_rev_b = rev_tau(Gchi_t, -n_chi)
            Gb_rev, Gb_rev_b = rev_tau(Gb_t, gb0_m)

            Sc_n = self.ft_tau_to_w(-g2 * (Gchi_rev * Gb_t + Gzeta_t * Gb_rev),
                                    -g2 * (Gchi_rev_b * gb0_m + (-n_zeta) * Gb_rev_b), True)
            Schi_n = self.ft_tau_to_w(-2.0 * g2 * (Gc_rev * Gb_t), -2.0 * g2 * (Gc_rev_b * gb0_m), True)
            Szeta_n = self.ft_tau_to_w(-2.0 * g2 * (Gc_t * Gb_t), -2.0 * g2 * ((-nc_bar) * gb0_m), True)
            Sb_n = self.ft_tau_to_w(-g2 * (Gc_t * Gchi_t + Gc_rev * Gzeta_t),
                                    -g2 * ((-nc_bar) * (-n_chi) + Gc_rev_b * (-n_zeta)), False)

            diff = max(float(np.max(np.abs(Sc_n - Sig_c))), float(np.max(np.abs(Schi_n - Sig_chi))),
                       float(np.max(np.abs(Szeta_n - Sig_zeta))), float(np.max(np.abs(Sb_n - Sig_b))))
            Sig_c = (1 - mix) * Sig_c + mix * Sc_n
            Sig_chi = (1 - mix) * Sig_chi + mix * Schi_n
            Sig_zeta = (1 - mix) * Sig_zeta + mix * Szeta_n
            Sig_b = (1 - mix) * Sig_b + mix * Sb_n
            if diff < tol:
                break

        lam, mup, Delta = self.solve_saddle(Sig_chi, Sig_zeta, Sig_b, delta_d, guess=guess)
        Gchi = 1.0 / (1j * self.wn - lam - mup - Sig_chi)
        Gzeta = 1.0 / (1j * self.wn - lam + mup - self.U - Sig_zeta)
        gb = 1j * self.vn - lam - Sig_b
        denom = np.abs(gb) ** 2 - Delta ** 2
        Fb = Delta / denom
        Gb = np.conj(gb) / denom
        return {
            'Sig_c': Sig_c, 'Sig_chi': Sig_chi, 'Sig_zeta': Sig_zeta, 'Sig_b': Sig_b,
            'lam': lam, 'mup': mup, 'Delta': Delta,
            'n_chi': self.fermi_occ(Gchi, lam + mup),
            'n_zeta': self.fermi_occ(Gzeta, lam - mup + self.U),
            'n_b': self.bose_nb(Gb, max(lam + float(Sig_b[0].real), 0.1)),
            'Gchi': Gchi, 'Gzeta': Gzeta, 'Fb': Fb, 'diff': diff, 'iters': it + 1,
            'state': (Sig_c, Sig_chi, Sig_zeta, Sig_b, (lam, mup, Delta) if Delta > 1e-7 else None),
        }

    def bse_eigenvalue(self, res, n_cut=48, m_cut=192, fine_grid=None, Omega_cut=None):
        if res['Delta'] < 1e-10:
            return 0.0
        if Omega_cut is not None:
            n_cut = min(int(Omega_cut / (2.0 * np.pi * self.T)) + 1, self.M // 4)
            m_cut = min(int(4.0 * Omega_cut / (2.0 * np.pi * self.T)) + 1, self.M // 2 - n_cut - 1)
        else:
            n_cut = min(n_cut, self.M // 4)
            m_cut = min(m_cut, self.M // 2 - n_cut - 1)
        n_arr = np.arange(-n_cut, n_cut)
        m_arr = np.arange(-m_cut, m_cut)
        idx_n, idx_m = n_arr % self.M, m_arr % self.M
        W_m = np.abs(res['Gchi'][idx_m]) ** 2 + np.abs(res['Gzeta'][idx_m]) ** 2
        Fb_mat = res['Fb'][(m_arr[None, :] - n_arr[:, None]) % self.M].real
        w_sub, s_sub = self.wn[idx_n], res['Sig_c'][idx_n]
        if fine_grid is not None:
            ef, xf, wf = fine_grid
            wxi4 = wf * (xf ** 2)
            Pi_c = np.array([float(np.sum(wxi4 / (np.abs(1j * w_sub[i] - ef - s_sub[i] * xf) ** 2)))
                             for i in range(len(n_arr))])
        else:
            z = 1j * w_sub[:, None] - self.eps_k[None, :] - s_sub[:, None] * self.xi2_k[None, :]
            Pi_c = np.sum((self.w_k * (self.xi2_k ** 2))[None, :] / (np.abs(z) ** 2), axis=1)
        A = (np.sqrt(2.0 * self.T) * (self.g ** 2) * np.sqrt(self.T)) * (
            np.sqrt(Pi_c)[:, None] * Fb_mat * np.sqrt(W_m)[None, :]
        )
        return float(np.linalg.svd(A, compute_uv=False)[0]) ** 2


def find_Tc_dsb(delta_d, V=0.5, U=7.0, J=0.5, mu=-1.44, M=1024, nk=36,
                tp=0.0, tpp=0.0, T_min=0.004, T_max=0.065):
    cache = {}
    last_state = [None]
    def eval_lam(T):
        if T not in cache:
            M_use = M if T >= 0.008 else max(M, 2048)
            s = DSBSolver(T=T, V=V, U=U, J=J, mu=mu, M=M_use, nk=nk, tp=tp, tpp=tpp)
            init = last_state[0] if (last_state[0] is not None and len(last_state[0][0]) == M_use) else None
            r = s.solve(delta_d=delta_d, max_iter=150, tol=1e-6, mix=0.4, init=init)
            last_state[0] = r['state']
            cache[T] = (s.bse_eigenvalue(r), r)
        return cache[T][0]

    prev_T = None
    for T in [T_max, 0.040, 0.018, T_min]:
        lam = eval_lam(T)
        if lam >= 1.0:
            if prev_T is None:
                return T, lam, cache[T][1]
            Tc = brentq(lambda x: eval_lam(x) - 1.0, T, prev_T, xtol=4e-4, rtol=4e-3, maxiter=10)
            return float(Tc), float(eval_lam(Tc)), cache[min(cache, key=lambda k: abs(k - Tc))][1]
        prev_T = T
    return 0.0, float(cache[T_min][0]), cache[T_min][1]


# =============================================================================
# PART B: PARITY-BLOCKED SINGLE-RUNG NAMBU ED-CDMFT SOLVER
# =============================================================================

def make_bz_grid_2orb(nk=36, t=1.0, tp=0.0, tpp=0.0, mu=-1.44, tz=0.0, tzp=0.0, tzpp=0.0):
    ks = (np.arange(nk) + 0.5) * np.pi / nk
    kx, ky = np.meshgrid(ks, ks, indexing='ij')
    mask = ky <= kx
    kx_w, ky_w = kx[mask], ky[mask]
    w = np.where(np.isclose(kx_w, ky_w), 1.0, 2.0)
    w /= np.sum(w)
    cx, cy = np.cos(kx_w), np.cos(ky_w)
    c2x, c2y = np.cos(2.0 * kx_w), np.cos(2.0 * ky_w)
    eps_c = -2.0 * t * (cx + cy) - 4.0 * tp * (cx * cy) - 2.0 * tpp * (c2x + c2y) - mu
    eps_d = -2.0 * tz * (cx + cy) - 4.0 * tzp * (cx * cy) - 2.0 * tzpp * (c2x + c2y)
    xi2 = (cx - cy) ** 2
    return eps_c, eps_d, xi2, w


def _parity_mask_minus(n_b):
    """Bitmask of all antibonding (-) spin-orbitals: bits 2,3 and 4+2*n_b .. 4+4*n_b-1."""
    mask = (1 << 2) | (1 << 3)
    for k in range(n_b):
        b = 4 + 2 * (n_b + k)
        mask |= (1 << b) | (1 << (b + 1))
    return mask


def _popcount_parity_arr(arr):
    p = np.zeros(len(arr), dtype=np.int32)
    tmp = arr.copy()
    while np.any(tmp):
        p ^= (tmp & 1)
        tmp >>= 1
    return p


def build_parity_sectors(M_so, n_b, sectors_nt):
    """Build sorted bitmask arrays keyed by (nt, p) where p in {0 (+1), 1 (-1)}."""
    pmask = _parity_mask_minus(n_b)
    basis = {}
    for nt in sectors_nt:
        if nt < 0 or nt > M_so:
            basis[(nt, 0)] = np.array([], dtype=np.int32)
            basis[(nt, 1)] = np.array([], dtype=np.int32)
            continue
        states = []
        for bits in combinations(range(M_so), nt):
            st = 0
            for b in bits:
                st |= (1 << b)
            states.append(st)
        arr = np.array(states, dtype=np.int32)
        arr.sort()
        par = _popcount_parity_arr(arr & pmask)
        basis[(nt, 0)] = arr[par == 0]
        basis[(nt, 1)] = arr[par == 1]
    return basis


def apply_cdag_c(states, i, j):
    if len(states) == 0:
        return np.array([], dtype=np.int32), np.array([], dtype=np.int32), np.array([], dtype=np.float64)
    bit_i, bit_j = 1 << i, 1 << j
    if i == j:
        idx = np.nonzero((states & bit_i) != 0)[0].astype(np.int32)
        return idx, idx, np.ones(len(idx), dtype=np.float64)
    cols = np.nonzero(((states & bit_j) != 0) & ((states & bit_i) == 0))[0].astype(np.int32)
    if len(cols) == 0:
        return np.array([], dtype=np.int32), np.array([], dtype=np.int32), np.array([], dtype=np.float64)
    src = states[cols]
    lo, hi = (i, j) if i < j else (j, i)
    between_mask = ((1 << hi) - 1) ^ ((1 << (lo + 1)) - 1)
    parity = _popcount_parity_arr(src & between_mask)
    vals = np.where(parity == 0, 1.0, -1.0)
    dst = (src ^ bit_j) | bit_i
    rows = np.searchsorted(states, dst).astype(np.int32)
    return rows, cols, vals


def apply_cdag_c_cross(states_from, states_to, i, j):
    """Build f_i^dag f_j mapping states_from -> states_to (used when i, j have opposite P_z)."""
    dim_to, dim_from = len(states_to), len(states_from)
    if dim_from == 0 or dim_to == 0:
        return csr_matrix((dim_to, dim_from), dtype=np.float64)
    bit_i, bit_j = 1 << i, 1 << j
    cols = np.nonzero(((states_from & bit_j) != 0) & ((states_from & bit_i) == 0))[0].astype(np.int32)
    if len(cols) == 0:
        return csr_matrix((dim_to, dim_from), dtype=np.float64)
    src = states_from[cols]
    lo, hi = (i, j) if i < j else (j, i)
    between_mask = ((1 << hi) - 1) ^ ((1 << (lo + 1)) - 1)
    parity = _popcount_parity_arr(src & between_mask)
    vals = np.where(parity == 0, 1.0, -1.0)
    dst = (src ^ bit_j) | bit_i
    rows = np.searchsorted(states_to, dst).astype(np.int32)
    return csr_matrix((vals, (rows, cols)), shape=(dim_to, dim_from))


def build_create_op(states_from, states_to, i):
    dim_to, dim_from = len(states_to), len(states_from)
    if dim_from == 0 or dim_to == 0:
        return csr_matrix((dim_to, dim_from), dtype=np.float64)
    bit_i = 1 << i
    cols = np.nonzero((states_from & bit_i) == 0)[0].astype(np.int32)
    if len(cols) == 0:
        return csr_matrix((dim_to, dim_from), dtype=np.float64)
    src = states_from[cols]
    parity = _popcount_parity_arr(src & (bit_i - 1))
    vals = np.where(parity == 0, 1.0, -1.0)
    dst = src | bit_i
    rows = np.searchsorted(states_to, dst).astype(np.int32)
    return csr_matrix((vals, (rows, cols)), shape=(dim_to, dim_from))


class DimerImpuritySolver:
    def __init__(self, n_b=2, U=7.0, t_perp=0.0, J_ex=0.0, mode='full', nt_window=None):
        self.n_b = int(n_b)
        self.N_orb = 2 + 2 * self.n_b
        self.M_so = 2 * self.N_orb
        self.U = float(U)
        self.t_perp = float(t_perp)
        self.J_ex = float(J_ex)
        self.mode = mode

        if self.mode == 'full':
            if nt_window is None:
                self.nt_list = list(range(self.M_so + 1))
            else:
                self.nt_list = list(range(max(0, self.N_orb - nt_window), min(self.M_so, self.N_orb + nt_window) + 1))
        else:
            self.nt_list = [self.N_orb - 1, self.N_orb, self.N_orb + 1]

        self.basis = build_parity_sectors(self.M_so, self.n_b, self.nt_list)
        self.blocks = [(nt, p) for nt in self.nt_list for p in (0, 1) if len(self.basis[(nt, p)]) > 0]
        self._prebuild_dimer_ops()
        self._prebuild_bath_templates()
        self._prebuild_create_ops()
        self._last_gs = {}  # warm start cache

    def _prebuild_dimer_ops(self):
        self.H_int = {}
        self.H_tperp = {}
        self.N_d_op = {}
        self.Pair_d_plus = {}
        self.Pair_d_minus = {}
        self.S1S2_op = {}

        for nt in self.nt_list:
            st0 = self.basis[(nt, 0)]
            st1 = self.basis[(nt, 1)]
            d0, d1 = len(st0), len(st1)

            def diag_op(st, dim, i, j):
                r, c, v = apply_cdag_c(st, i, j)
                return csr_matrix((v, (r, c)), shape=(dim, dim))

            # Cross-parity hoppings between p=0 and p=1 (since 0,1 are + and 2,3 are -):
            # H_up_01 maps p=1 -> p=0, H_up_10 maps p=0 -> p=1
            hop_up_01 = apply_cdag_c_cross(st1, st0, 0, 2) + apply_cdag_c_cross(st1, st0, 2, 0)
            hop_up_10 = hop_up_01.T
            hop_dn_01 = apply_cdag_c_cross(st1, st0, 1, 3) + apply_cdag_c_cross(st1, st0, 3, 1)
            hop_dn_10 = hop_dn_01.T
            # Antisymmetric cross hoppings for S1^+ S2^-:
            # (-f0^dag f2 + f2^dag f0) and (+f1^dag f3 - f3^dag f1)
            a_up_01 = -apply_cdag_c_cross(st1, st0, 0, 2) + apply_cdag_c_cross(st1, st0, 2, 0)
            a_up_10 = -a_up_01.T  # note: (-f0^dag f2 + f2^dag f0)^dag = -f2^dag f0 + f0^dag f2 = -a_up!
            a_dn_01 = apply_cdag_c_cross(st1, st0, 1, 3) - apply_cdag_c_cross(st1, st0, 3, 1)
            a_dn_10 = -a_dn_01.T

            for p, (st, dim) in [(0, (st0, d0)), (1, (st1, d1))]:
                if dim == 0:
                    continue
                I_m = csr_matrix((np.ones(dim), (np.arange(dim), np.arange(dim))), shape=(dim, dim))
                n_pup = diag_op(st, dim, 0, 0); n_mup = diag_op(st, dim, 2, 2)
                n_pdn_sh = diag_op(st, dim, 1, 1); n_mdn_sh = diag_op(st, dim, 3, 3)

                # Even part of n1_up, n2_up: N_up_avg = 0.5*(n_pup + n_mup)
                # Odd part: +/- 0.5*hop_up
                # Product n1_up n1_dn + n2_up n2_dn = 2*(N_up_even * N_dn_even + N_up_odd * N_dn_odd)
                # where N_dn_even = I - 0.5*(n_pdn_sh + n_mdn_sh), N_dn_odd = -0.5*hop_dn_sh!
                N_up_e = 0.5 * (n_pup + n_mup)
                N_dn_e = I_m - 0.5 * (n_pdn_sh + n_mdn_sh)
                if p == 0:
                    odd_prod = hop_up_01 @ hop_dn_10
                else:
                    odd_prod = hop_up_10 @ hop_dn_01
                H_U = self.U * (2.0 * (N_up_e @ N_dn_e) - 0.5 * odd_prod)

                # S1 . S2 = S1^z S2^z - 0.5*(c1u_c2u @ c2d_c1d + c2u_c1u @ c1d_c2d)
                # S1^z = 0.5*(n1_up - n1_dn) = Sz_e + Sz_o, S2^z = Sz_e - Sz_o
                # => S1^z S2^z = Sz_e^2 - Sz_o^2, where:
                #    Sz_e = 0.5*(N_up_e - N_dn_e)
                #    Sz_o = 0.25*(hop_up + hop_dn_sh)   [since n1_up has +0.5*hop_up, -n1_dn has +0.5*hop_dn_sh]
                Sz_e = 0.5 * (N_up_e - N_dn_e)
                if p == 0:
                    Szo_01 = 0.25 * (hop_up_01 + hop_dn_01)
                    Szo_10 = 0.25 * (hop_up_10 + hop_dn_10)
                    Szo2 = Szo_01 @ Szo_10
                else:
                    Szo_10 = 0.25 * (hop_up_10 + hop_dn_10)
                    Szo_01 = 0.25 * (hop_up_01 + hop_dn_01)
                    Szo2 = Szo_10 @ Szo_01
                S1zS2z = Sz_e @ Sz_e - Szo2

                # c1u_c2u = E_u + O_u, c2u_c1u = E_u - O_u, where E_u = 0.5*(n_pup - n_mup), O_u = 0.5*a_up
                # c2d_c1d = E_d + O_d, c1d_c2d = E_d - O_d, where E_d = 0.5*(-n_pdn_sh + n_mdn_sh), O_d = 0.5*a_dn
                # So c1u_c2u @ c2d_c1d + c2u_c1u @ c1d_c2d = 2*(E_u @ E_d + O_u @ O_d)!
                E_u = 0.5 * (n_pup - n_mup)
                E_d = 0.5 * (-n_pdn_sh + n_mdn_sh)
                if p == 0:
                    O_ud = 0.25 * (a_up_01 @ a_dn_10)
                else:
                    O_ud = 0.25 * (a_up_10 @ a_dn_01)
                S1S2 = S1zS2z - (E_u @ E_d + O_ud)

                self.S1S2_op[(nt, p)] = S1S2
                self.H_int[(nt, p)] = H_U + self.J_ex * S1S2
                self.H_tperp[(nt, p)] = -self.t_perp * (n_pup - n_pdn_sh - n_mup + n_mdn_sh)
                self.N_d_op[(nt, p)] = 2.0 * I_m + n_pup - n_pdn_sh + n_mup - n_mdn_sh
                self.Pair_d_plus[(nt, p)] = diag_op(st, dim, 0, 1) + diag_op(st, dim, 1, 0)
                self.Pair_d_minus[(nt, p)] = diag_op(st, dim, 2, 3) + diag_op(st, dim, 3, 2)

    def _prebuild_bath_templates(self):
        self.bath_eps_ops = {}
        self.bath_V_ops = {}
        self.bath_D_ops = {}
        for blk in self.blocks:
            st = self.basis[blk]
            dim = len(st)
            I_m = csr_matrix((np.ones(dim), (np.arange(dim), np.arange(dim))), shape=(dim, dim))
            def op(i, j):
                r, c, v = apply_cdag_c(st, i, j)
                return csr_matrix((v, (r, c)), shape=(dim, dim))

            e_list, v_list, d_list = [], [], []
            for alpha in range(2):
                d_up, d_dn = 2 * alpha, 2 * alpha + 1
                for k in range(self.n_b):
                    a_up = 4 + 2 * (alpha * self.n_b + k)
                    a_dn = a_up + 1
                    e_list.append(op(a_up, a_up) - op(a_dn, a_dn) + I_m)
                    v_list.append(op(d_up, a_up) + op(a_up, d_up) - op(d_dn, a_dn) - op(a_dn, d_dn))
                    d_list.append(op(a_up, a_dn) + op(a_dn, a_up))
            self.bath_eps_ops[blk] = e_list
            self.bath_V_ops[blk] = v_list
            self.bath_D_ops[blk] = d_list

    def _prebuild_create_ops(self):
        """
        Prebuild f_i^dag mapping (nt, p) -> (nt+1, p_new):
          i in {0, 1} (+ orbital): p_new = p
          i in {2, 3} (- orbital): p_new = 1 - p
        """
        self.cdag = {}
        for nt, p in self.blocks:
            if (nt + 1) not in self.nt_list:
                continue
            ops = []
            for i in range(4):
                p_new = p if i < 2 else (1 - p)
                ops.append(build_create_op(self.basis[(nt, p)], self.basis[(nt + 1, p_new)], i))
            self.cdag[(nt, p)] = ops

    def build_H_block(self, blk, mu_d, eps_bath, V_bath, D_bath):
        H = self.H_int[blk] + self.H_tperp[blk] - mu_d * self.N_d_op[blk]
        for idx in range(2 * self.n_b):
            if abs(eps_bath[idx]) > 1e-14:
                H = H + eps_bath[idx] * self.bath_eps_ops[blk][idx]
            if abs(V_bath[idx]) > 1e-14:
                H = H + V_bath[idx] * self.bath_V_ops[blk][idx]
            if abs(D_bath[idx]) > 1e-14:
                H = H + D_bath[idx] * self.bath_D_ops[blk][idx]
        return H

    def solve_full_lehmann(self, mu_d, eps_bath, V_bath, D_bath, wn, beta):
        evals, evecs = {}, {}
        E_min = np.inf
        for blk in self.blocks:
            H = self.build_H_block(blk, mu_d, eps_bath, V_bath, D_bath).toarray()
            w, v = eigh(H)
            evals[blk] = w
            evecs[blk] = v
            if w[0] < E_min:
                E_min = float(w[0])

        boltz = {}
        Z = 0.0
        for blk in self.blocks:
            b = np.exp(-beta * (evals[blk] - E_min))
            boltz[blk] = b
            Z += float(np.sum(b))

        n_d = pair_p = pair_m = s1s2 = 0.0
        for blk in self.blocks:
            b = boltz[blk] / Z
            act = b > 1e-15
            if not np.any(act):
                continue
            Va = evecs[blk][:, act]
            ba = b[act]
            n_d += float(np.sum(ba * np.sum(Va * (self.N_d_op[blk] @ Va), axis=0)))
            pair_p += float(np.sum(ba * np.sum(Va * (self.Pair_d_plus[blk] @ Va), axis=0)))
            pair_m += float(np.sum(ba * np.sum(Va * (self.Pair_d_minus[blk] @ Va), axis=0)))
            s1s2 += float(np.sum(ba * np.sum(Va * (self.S1S2_op[blk] @ Va), axis=0)))

        G_imp = np.zeros((2, 2, 2, len(wn)), dtype=np.complex128)
        iw = 1j * wn

        for nt, p in self.blocks:
            if nt >= self.M_so:
                continue
            bm = boltz[(nt, p)] / Z
            Em = evals[(nt, p)]
            Vm = evecs[(nt, p)]
            for alpha in range(2):
                p_new = p if alpha == 0 else (1 - p)
                blk_k = (nt + 1, p_new)
                if blk_k not in evals:
                    continue
                bk = boltz[blk_k] / Z
                Ek = evals[blk_k]
                Vk = evecs[blk_k]
                cut = 1e-13 if beta >= 80.0 else 1e-6
                W_mat = bk[:, None] + bm[None, :]
                keep_k, keep_m = np.nonzero(W_mat > cut)
                if len(keep_k) == 0:
                    continue
                uk = np.unique(keep_k)
                um = np.unique(keep_m)
                Vk_u = Vk[:, uk]; Vm_u = Vm[:, um]
                i0, i1 = 2 * alpha, 2 * alpha + 1
                M0 = Vk_u.T @ (self.cdag[(nt, p)][i0] @ Vm_u)
                M1 = Vk_u.T @ (self.cdag[(nt, p)][i1] @ Vm_u)
                dE = (Ek[uk, None] - Em[None, um]).ravel()
                Wu = (bk[uk, None] + bm[None, um]).ravel()
                w00 = Wu * (M0 * M0).ravel()
                w01 = Wu * (M0 * M1).ravel()
                w11 = Wu * (M1 * M1).ravel()
                nz = (np.abs(w00) + np.abs(w01) + np.abs(w11)) > cut
                if not np.any(nz):
                    continue
                inv_den = 1.0 / (iw[None, :] - dE[nz, None])
                G_imp[alpha, 0, 0] += w00[nz] @ inv_den
                G_imp[alpha, 0, 1] += w01[nz] @ inv_den
                G_imp[alpha, 1, 0] += w01[nz] @ inv_den
                G_imp[alpha, 1, 1] += w11[nz] @ inv_den

        return G_imp, {
            'n_d': n_d / 2.0,
            'delta_d': 1.0 - n_d / 2.0,
            'pair_p': pair_p,
            'pair_m': pair_m,
            'phi_spm': 0.25 * (pair_p - pair_m),
            'phi_onsite': 0.25 * (pair_p + pair_m),
            'S1S2': s1s2,
            'E_min': E_min,
        }

    def _lanczos_cf(self, H, v0, E0, wn, sign=+1.0, n_steps=55):
        norm0 = float(np.linalg.norm(v0))
        if norm0 < 1e-14:
            return np.zeros(len(wn), dtype=np.complex128)
        q_prev = np.zeros_like(v0)
        q = v0 / norm0
        alphas, betas = [], []
        m_max = min(n_steps, len(v0))
        for m in range(m_max):
            w = H @ q
            if m > 0:
                w = w - betas[-1] * q_prev
            a = float(np.dot(q, w))
            alphas.append(a)
            w = w - a * q
            b = float(np.linalg.norm(w))
            if b < 1e-12 or m == m_max - 1:
                break
            betas.append(b)
            q_prev = q
            q = w / b
        m = len(alphas)
        Tmat = np.diag(alphas)
        if m > 1:
            off = np.array(betas[:m - 1])
            Tmat += np.diag(off, 1) + np.diag(off, -1)
        evals, evecs = eigh(Tmat)
        weights = (norm0 ** 2) * (evecs[0, :] ** 2)
        poles = sign * (evals - E0)
        return weights @ (1.0 / (1j * wn[None, :] - poles[:, None]))

    def solve_lanczos_T0(self, mu_d, eps_bath, V_bath, D_bath, wn, n_steps=55):
        nt = self.N_orb
        # Check BOTH parity sectors p=0 and p=1 for ground state (usually p=0, but checking both is safe & fast!)
        E_best = np.inf
        p_gs = 0
        gs = None
        for p in (0, 1):
            blk = (nt, p)
            H0 = self.build_H_block(blk, mu_d, eps_bath, V_bath, D_bath)
            v0 = self._last_gs.get(blk, None)
            if H0.shape[0] <= 200:
                w, v = eigh(H0.toarray())
                e0, vec0 = float(w[0]), v[:, 0]
            else:
                w, v = eigsh(H0, k=1, which='SA', v0=v0, tol=1e-10)
                e0, vec0 = float(w[0]), v[:, 0]
            self._last_gs[blk] = vec0
            if e0 < E_best:
                E_best = e0; p_gs = p; gs = vec0

        blk0 = (nt, p_gs)
        n_d = float(gs @ (self.N_d_op[blk0] @ gs))
        pair_p = float(gs @ (self.Pair_d_plus[blk0] @ gs))
        pair_m = float(gs @ (self.Pair_d_minus[blk0] @ gs))
        s1s2 = float(gs @ (self.S1S2_op[blk0] @ gs))

        G_imp = np.zeros((2, 2, 2, len(wn)), dtype=np.complex128)
        for alpha in range(2):
            p_ex = p_gs if alpha == 0 else (1 - p_gs)
            Hp = self.build_H_block((nt + 1, p_ex), mu_d, eps_bath, V_bath, D_bath)
            Hm = self.build_H_block((nt - 1, p_ex), mu_d, eps_bath, V_bath, D_bath)
            i0, i1 = 2 * alpha, 2 * alpha + 1
            p0 = self.cdag[blk0][i0] @ gs
            p1 = self.cdag[blk0][i1] @ gs
            h0 = self.cdag[(nt - 1, p_ex)][i0].T @ gs
            h1 = self.cdag[(nt - 1, p_ex)][i1].T @ gs

            g00 = self._lanczos_cf(Hp, p0, E_best, wn, +1.0, n_steps) + self._lanczos_cf(Hm, h0, E_best, wn, -1.0, n_steps)
            g11 = self._lanczos_cf(Hp, p1, E_best, wn, +1.0, n_steps) + self._lanczos_cf(Hm, h1, E_best, wn, -1.0, n_steps)
            g01 = 0.5 * (self._lanczos_cf(Hp, p0 + p1, E_best, wn, +1.0, n_steps)
                         + self._lanczos_cf(Hm, h0 + h1, E_best, wn, -1.0, n_steps) - g00 - g11)
            G_imp[alpha, 0, 0] = g00; G_imp[alpha, 1, 1] = g11
            G_imp[alpha, 0, 1] = g01; G_imp[alpha, 1, 0] = g01

        return G_imp, {
            'n_d': n_d / 2.0,
            'delta_d': 1.0 - n_d / 2.0,
            'pair_p': pair_p,
            'pair_m': pair_m,
            'phi_spm': 0.25 * (pair_p - pair_m),
            'phi_onsite': 0.25 * (pair_p + pair_m),
            'S1S2': s1s2,
            'E_min': E_best,
            'p_gs': p_gs,
        }


def bath_hybridization(wn, eps_k, V_k, D_k):
    den = wn[:, None] ** 2 + (eps_k ** 2 + D_k ** 2)[None, :]
    v2 = V_k ** 2
    d11 = np.sum((v2[None, :] * (-eps_k[None, :] - 1j * wn[:, None])) / den, axis=1)
    d12 = np.sum((v2[None, :] * D_k[None, :]) / den, axis=1)
    d22 = np.sum((v2[None, :] * (+eps_k[None, :] - 1j * wn[:, None])) / den, axis=1)
    out = np.zeros((2, 2, len(wn)), dtype=np.complex128)
    out[0, 0] = d11; out[0, 1] = d12; out[1, 0] = d12; out[1, 1] = d22
    return out


def fit_bath(wn, Delta_target, eps0, V0, D0, allow_sc=True):
    n_b = len(eps0)
    weights = 1.0 / (wn + 0.4)
    sw = np.sqrt(weights)
    t11_r = Delta_target[0, 0].real * sw
    t11_i = Delta_target[0, 0].imag * sw
    t12_r = Delta_target[0, 1].real * sw

    if allow_sc:
        x0 = np.concatenate([eps0, V0, D0])
        def res(x):
            ek = x[:n_b]; vk = x[n_b:2 * n_b]; dk = x[2 * n_b:]
            db = bath_hybridization(wn, ek, vk, dk)
            return np.concatenate([
                db[0, 0].real * sw - t11_r,
                db[0, 0].imag * sw - t11_i,
                (db[0, 1].real * sw - t12_r) * 2.0,
            ])
        sol = least_squares(res, x0, method='lm', max_nfev=300)
        x = sol.x
        return x[:n_b], np.abs(x[n_b:2 * n_b]), x[2 * n_b:], float(sol.cost)
    else:
        x0 = np.concatenate([eps0, V0])
        dk0 = np.zeros(n_b)
        def res(x):
            ek = x[:n_b]; vk = x[n_b:2 * n_b]
            db = bath_hybridization(wn, ek, vk, dk0)
            return np.concatenate([db[0, 0].real * sw - t11_r, db[0, 0].imag * sw - t11_i])
        sol = least_squares(res, x0, method='lm', max_nfev=300)
        x = sol.x
        return x[:n_b], np.abs(x[n_b:2 * n_b]), dk0, float(sol.cost)


def run_ed_cdmft(mu_d, V=0.5, U=7.0, t_perp=0.0, J_ex=0.0, mu_c=-1.44,
                 T=0.015, n_b=2, mode='full', nw=64, nk=32,
                 t=1.0, tp=0.0, tpp=0.0, tz=0.0, tzp=0.0, tzpp=0.0,
                 g_override=None, allow_sc=True, seed_D=0.08,
                 max_iter=60, tol=1e-4, mix=0.5, solver=None, init_bath=None, verbose=False):
    g = float(g_override) if g_override is not None else 2.0 * float(V)
    beta = 1.0 / T
    wn = (2 * np.arange(nw) + 1) * np.pi * T
    eps_c, eps_d, xi2, wk = make_bz_grid_2orb(nk=nk, t=t, tp=tp, tpp=tpp, mu=mu_c, tz=tz, tzp=tzp, tzpp=tzpp)

    if solver is None:
        solver = DimerImpuritySolver(n_b=n_b, U=U, t_perp=t_perp, J_ex=J_ex, mode=mode)

    if init_bath is None:
        if n_b == 2:
            ep0 = np.array([-0.6, 1.5]); vp0 = np.array([0.45, 0.70])
        elif n_b == 3:
            ep0 = np.array([-1.0, 0.15, 1.7]); vp0 = np.array([0.35, 0.45, 0.65])
        else:
            ep0 = np.linspace(-1.0, 2.0, n_b); vp0 = np.full(n_b, 0.8 / np.sqrt(n_b))
        dp0 = np.full(n_b, +seed_D if allow_sc else 0.0)
        em0 = ep0.copy(); vm0 = vp0.copy()
        dm0 = np.full(n_b, -seed_D if allow_sc else 0.0)
    else:
        ep0, vp0, dp0, em0, vm0, dm0 = [x.copy() for x in init_bath]
        if allow_sc and np.max(np.abs(dp0)) < 1e-3 and seed_D > 0:
            dp0 = np.full(n_b, +seed_D); dm0 = np.full(n_b, -seed_D)

    eps_p, V_p, D_p = ep0, vp0, dp0
    eps_m, V_m, D_m = em0, vm0, dm0

    g2_xi2 = (g ** 2) * xi2
    iw = 1j * wn[:, None]
    hc_11 = g2_xi2[None, :] / (iw - eps_c[None, :])
    hc_22 = g2_xi2[None, :] / (iw + eps_c[None, :])
    e0_alpha = np.array([-t_perp, +t_perp])

    Delta_old = None
    diff = 1.0
    Sig_save = np.zeros((2, 2, 2, nw), dtype=np.complex128)
    for it in range(max_iter):
        eps_all = np.concatenate([eps_p, eps_m])
        V_all = np.concatenate([V_p, V_m])
        D_all = np.concatenate([D_p, D_m])

        if mode == 'full':
            G_imp, obs = solver.solve_full_lehmann(mu_d, eps_all, V_all, D_all, wn, beta)
        else:
            G_imp, obs = solver.solve_lanczos_T0(mu_d, eps_all, V_all, D_all, wn)

        Delta_bath_all = np.stack([
            bath_hybridization(wn, eps_p, V_p, D_p),
            bath_hybridization(wn, eps_m, V_m, D_m),
        ], axis=0)

        Delta_new = np.zeros_like(Delta_bath_all)
        for alpha in range(2):
            G0_inv = np.zeros((2, 2, nw), dtype=np.complex128)
            G0_inv[0, 0] = 1j * wn + mu_d - e0_alpha[alpha] - Delta_bath_all[alpha, 0, 0]
            G0_inv[1, 1] = 1j * wn - mu_d + e0_alpha[alpha] - Delta_bath_all[alpha, 1, 1]
            G0_inv[0, 1] = -Delta_bath_all[alpha, 0, 1]
            G0_inv[1, 0] = -Delta_bath_all[alpha, 1, 0]

            g00 = G_imp[alpha, 0, 0]; g01 = G_imp[alpha, 0, 1]; g11 = G_imp[alpha, 1, 1]
            detG = g00 * g11 - g01 * g01
            G_imp_inv = np.zeros((2, 2, nw), dtype=np.complex128)
            G_imp_inv[0, 0] = g11 / detG; G_imp_inv[1, 1] = g00 / detG
            G_imp_inv[0, 1] = -g01 / detG; G_imp_inv[1, 0] = -g01 / detG

            Sig = G0_inv - G_imp_inv
            Sig_save[alpha] = Sig

            M11 = (1j * wn + mu_d - e0_alpha[alpha] - Sig[0, 0])[:, None] - eps_d[None, :] - hc_11
            M22 = (1j * wn - mu_d + e0_alpha[alpha] - Sig[1, 1])[:, None] + eps_d[None, :] - hc_22
            M12 = (-Sig[0, 1])[:, None]
            detM = M11 * M22 - M12 * M12
            Gloc00 = np.sum(wk[None, :] * (M22 / detM), axis=1)
            Gloc11 = np.sum(wk[None, :] * (M11 / detM), axis=1)
            Gloc01 = np.sum(wk[None, :] * (-M12 / detM), axis=1)

            detL = Gloc00 * Gloc11 - Gloc01 * Gloc01
            Gloc_inv = np.zeros((2, 2, nw), dtype=np.complex128)
            Gloc_inv[0, 0] = Gloc11 / detL; Gloc_inv[1, 1] = Gloc00 / detL
            Gloc_inv[0, 1] = -Gloc01 / detL; Gloc_inv[1, 0] = -Gloc01 / detL

            G0_inv_new = Gloc_inv + Sig
            Delta_new[alpha, 0, 0] = 1j * wn + mu_d - e0_alpha[alpha] - G0_inv_new[0, 0]
            Delta_new[alpha, 1, 1] = 1j * wn - mu_d + e0_alpha[alpha] - G0_inv_new[1, 1]
            Delta_new[alpha, 0, 1] = -G0_inv_new[0, 1]
            Delta_new[alpha, 1, 0] = -G0_inv_new[1, 0]

        if Delta_old is not None:
            diff = float(np.max(np.abs(Delta_new - Delta_old)))
            Delta_tgt = (1.0 - mix) * Delta_old + mix * Delta_new
        else:
            Delta_tgt = Delta_new
        Delta_old = Delta_tgt.copy()

        eps_p, V_p, D_p, cost_p = fit_bath(wn, Delta_tgt[0], eps_p, V_p, D_p, allow_sc=allow_sc)
        if abs(t_perp) < 1e-12:
            eps_m, V_m, D_m, cost_m = eps_p.copy(), V_p.copy(), -D_p.copy(), cost_p
        else:
            eps_m, V_m, D_m, cost_m = fit_bath(wn, Delta_tgt[1], eps_m, V_m, D_m, allow_sc=allow_sc)

        if verbose and (it % 10 == 0 or diff < tol):
            print(f"  it={it:2d} diff={diff:.2e} n_d={obs['n_d']:.4f} phi_spm={obs['phi_spm']:+.5f} S1S2={obs['S1S2']:+.4f}", flush=True)
        if diff < tol and it >= 3:
            break

    # Compute exact induced c-electron anomalous pairing amplitude (xi_k-weighted interlayer singlet)
    # F_{c,alpha}(k, iw) = (g^2 xi_k^2 / (wn^2 + eps_c^2)) * G_{d,alpha,01}(k, iw)
    # Phi_c = (1/2) * (1/Ns) sum_k xi_k^2 * (1/beta) sum_{wn} [F_{c,+}(k,iw) - F_{c,-}(k,iw)]
    phi_c_sum = 0.0
    for alpha, sgn in [(0, +1.0), (1, -1.0)]:
        Sig = Sig_save[alpha]
        M11 = (1j * wn + mu_d - e0_alpha[alpha] - Sig[0, 0])[:, None] - eps_d[None, :] - hc_11
        M22 = (1j * wn - mu_d + e0_alpha[alpha] - Sig[1, 1])[:, None] + eps_d[None, :] - hc_22
        M12 = (-Sig[0, 1])[:, None]
        Gd01 = -M12 / (M11 * M22 - M12 * M12)
        Fc = (g2_xi2[None, :] / (wn[:, None] ** 2 + eps_c[None, :] ** 2)) * Gd01
        # Factor 2 for +-wn symmetry, * T = 2*T
        phi_c_sum += sgn * float(2.0 * T * np.sum(Fc.real * (wk * xi2)[None, :]))
    obs['phi_c_spm'] = 0.5 * phi_c_sum
    obs['ReS_ano_0'] = float(0.5 * (Sig_save[0, 0, 1, 0].real - Sig_save[1, 0, 1, 0].real))
    obs['Sigma_0'] = Sig_save[:, :, :, 0].copy()
    obs['G_imp_0'] = G_imp[:, :, :, 0].copy()
    obs['diff'] = diff
    obs['iters'] = it + 1
    obs['bath'] = (eps_p, V_p, D_p, eps_m, V_m, D_m)
    obs['fit_cost'] = (cost_p, cost_m)
    obs['mu_d'] = mu_d
    return obs



# =============================================================================
# VERIFICATION SUITE
# =============================================================================

def verify_pillar1():
    print("=" * 78)
    print("PILLAR 1: DSB+BSE REPRODUCTION OF arXiv:2606.04821 & EXACT PH DUALITY THEOREM")
    print("=" * 78, flush=True)

    # 1A. Exact Particle-Hole Duality Theorem (Theorem 1) in DSB+BSE
    for T, mu, d in [(0.04, -1.44, +0.14), (0.04, 0.0, +0.10)]:
        s1 = DSBSolver(T=T, V=0.5, U=7.0, J=0.5, mu=mu, M=1024, nk=36)
        r1 = s1.solve(delta_d=d, max_iter=200, tol=1e-9, mix=0.4)
        l1 = s1.bse_eigenvalue(r1)
        s2 = DSBSolver(T=T, V=0.5, U=7.0, J=0.5, mu=-mu, M=1024, nk=36)
        r2 = s2.solve(delta_d=-d, max_iter=200, tol=1e-9, mix=0.4)
        l2 = s2.bse_eigenvalue(r2)
        err_D = abs(r1['Delta'] - r2['Delta'])
        err_n = abs(r1['n_chi'] - r2['n_zeta'])
        err_mu = abs(r1['mup'] + r2['mup'] - 7.0)
        err_l = abs(l1 - l2)
        print(f"  PH duality (mu={mu:+.2f}, d={d:+.2f} <-> {-mu:+.2f}, {-d:+.2f}): "
              f"|dDelta|={err_D:.1e}, |dn|={err_n:.1e}, |dmup|={err_mu:.1e}, |dlam|={err_l:.1e}", flush=True)
        assert err_D < 1e-13 and err_n < 1e-13 and err_mu < 1e-12 and err_l < 1e-13

    # 1B. Quantitative reproduction of 2606.04821 Fig. 1(a) (J=0.5, U=7, V=0.5, mu=-1.44)
    # Reference published values extracted from Figure1.eps:
    #   e-peak: 0.01406 at d=-0.03; d=0: 0.01348; VBS zero: [+0.02, +0.05]; h-peak: 0.01234 at d=+0.14; ratio=1.139
    pts = {}
    for d in [-0.05, 0.00, +0.04, +0.20]:
        tc, lam, r = find_Tc_dsb(d, V=0.5, U=7.0, J=0.5, mu=-1.44, M=1024, nk=36, T_min=0.004)
        pts[d] = (0.3 * tc, lam, r['Delta'])
        print(f"  2606.04821 Fig.1(a) (J=0.5, U=7) d={d:+.2f}: Tc=0.3*T_BSE={0.3*tc:.5f} (lam={lam:.4f}, Delta={r['Delta']:.4f})", flush=True)
    tc_e, tc_h = pts[-0.05][0], pts[+0.20][0]
    ratio = tc_e / tc_h
    print(f"  Reproduced peaks: Tc^(e,max)={tc_e:.5f} (pub 0.01406), Tc^(h,max)={tc_h:.5f} (pub 0.01234), "
          f"ratio={ratio:.4f} (pub 1.139; rel diff {abs(ratio-1.139)/1.139*100:.2f}%)", flush=True)
    assert abs(ratio - 1.139) / 1.139 < 0.02
    assert pts[0.00][0] > 0.010, "d=0 must already lie inside the electron-doped dome!"
    assert pts[+0.04][0] == 0.0 and pts[+0.04][1] < 0.65, "VBS minimum must lie at positive delta_d ~ +0.04!"
    print(f"  [PASS] Pillar 1 verified [{time.time()-T_GLOBAL_START:.1f}s]\n", flush=True)


def verify_pillar2():
    print("=" * 78)
    print("PILLAR 2: ANALYTICAL O(V^2) VBS SHIFT & CONTINUUM LOGARITHMIC BCS TAIL THEOREM")
    print("=" * 78, flush=True)

    # 2A. Analytical O(V^2) VBS shift formula vs full DSB at delta_d = d_ana (T=0.015 << E_b)
    for label, Vv, U, J, mu, tp, tpp in [
        ("Asymptotic perturbative (V=0.1, U=20, J=0.5)", 0.1, 20.0, 0.5, -1.44, 0.0, 0.0),
        ("2606.04821 Fig1b (V=0.5, U=20, J=0.3)", 0.5, 20.0, 0.3, -1.44, 0.0, 0.0),
        ("2606.04821 baseline (V=0.5, U=7, J=0.5)", 0.5, 7.0, 0.5, -1.44, 0.0, 0.0),
        ("PH-symmetric NN (V=0.5, U=7, J=0.5, mu=0)", 0.5, 7.0, 0.5, 0.00, 0.0, 0.0),
        ("15 GPa DFT n_c0=0.60 (V=0.5, U=7, J=0.5)", 0.5, 7.0, 0.5, -1.1830, -0.1572, 0.1116),
    ]:
        eps, xi2, w = make_bz_grid(nk=36, t=1.0, tp=tp, tpp=tpp, mu=mu)
        E_bar = 0.5 * U + 1.5 * J
        g2 = (2.0 * Vv) ** 2
        pos = eps > 1e-12
        neg = eps < -1e-12
        zer = ~(pos | neg)
        nchi2 = float(g2 * (np.sum(w[pos] * xi2[pos] / (E_bar + eps[pos]) ** 2)
                            + 0.5 * np.sum(w[zer] * xi2[zer] / E_bar ** 2)))
        nzeta2 = float(g2 * (np.sum(w[neg] * xi2[neg] / (E_bar + np.abs(eps[neg])) ** 2)
                             + 0.5 * np.sum(w[zer] * xi2[zer] / E_bar ** 2)))
        d_ana = nchi2 - nzeta2
        s = DSBSolver(T=0.015, V=Vv, U=U, J=J, mu=mu, M=1024 if U < 15 else 2048, nk=36, tp=tp, tpp=tpp)
        r = s.solve(delta_d=d_ana, max_iter=150, tol=1e-8, mix=0.4)
        print(f"  VBS shift {label:44s}: ana d={d_ana:+.6f} (nchi2={nchi2:.6f}, nzeta2={nzeta2:.6f}) | "
              f"DSB(d=d_ana): nchi={r['n_chi']:.6f}, nzeta={r['n_zeta']:.6f}, mup={r['mup']:.4f} (U/2={0.5*U:.1f})", flush=True)
        if Vv == 0.1 and U == 20.0:
            assert abs(r['n_chi'] - nchi2) / nchi2 < 1e-3, "O(V^2) n_chi must match DSB to <0.1% at V=0.1, U=20!"
            assert abs(r['mup'] - 0.5 * U) / (0.5 * U) < 5e-3
        elif abs(mu) < 1e-9:
            assert abs(d_ana) < 1e-12 and abs(r['mup'] - 0.5 * U) < 1e-8
        else:
            assert d_ana > 0 and r['n_chi'] > r['n_zeta']

    # 2B. Theorem 2: Continuum-k Logarithmic BCS Tail inside the VBS (delta_d=+0.04, J=0.5, U=7, mu=-1.44)
    fine_nn = make_bz_grid(nk=256, t=1.0, mu=-1.44)
    ef, xf, wf = fine_nn
    lam_list = []
    K00_val = alpha_val = ReS0_val = 0.0
    for T, M in [(0.016, 1024), (0.008, 1024), (0.004, 2048), (0.002, 2048)]:
        s = DSBSolver(T=T, V=0.5, U=7.0, J=0.5, mu=-1.44, M=M, nk=36)
        r = s.solve(delta_d=0.04, max_iter=150, tol=1e-6, mix=0.4)
        lc = s.bse_eigenvalue(r, fine_grid=fine_nn, Omega_cut=1.5)
        K00 = float(2.0 * (s.g ** 4) * T * np.sum((r['Fb'].real ** 2) * (np.abs(r['Gchi']) ** 2 + np.abs(r['Gzeta']) ** 2)))
        alpha = float(-r['Sig_c'][0].imag / (np.pi * T))
        ReS0 = float(r['Sig_c'][0].real)
        K00_val, alpha_val, ReS0_val = K00, alpha, ReS0
        lam_list.append((T, lc))
        print(f"  VBS continuum-k T={T:.4f}: lam_BSE={lc:.5f}, K(0,0)={K00:.5f}, -ImSc(w0)/w0={alpha:.5f}", flush=True)
    eps_ren = ef + ReS0_val * xf
    Z_k = 1.0 / (1.0 + alpha_val * xf)
    trho4 = float(np.sum(wf * Z_k * (xf ** 2) * (0.01 / np.pi) / (eps_ren ** 2 + 0.01 ** 2)))
    lam_vbs_ana = K00_val * trho4
    slope_num = (lam_list[-1][1] - lam_list[-2][1]) / np.log(lam_list[-2][0] / lam_list[-1][0])
    T_bcs = lam_list[-1][0] * np.exp(-(1.0 - lam_list[-1][1]) / slope_num)
    print(f"  Theorem 2 check: d(lam)/dln(1/T) = {slope_num:.5f} vs analytical K(0,0)*tilde_rho_4(0) = {lam_vbs_ana:.5f}", flush=True)
    print(f"  Extrapolated bare (U_c=0) BCS tail inside VBS: T_BSE ~ {T_bcs:.2e}t (0.3*T_BSE ~ {0.3*T_bcs:.2e}t)", flush=True)
    assert abs(slope_num - lam_vbs_ana) / lam_vbs_ana < 0.06
    assert 1e-6 < T_bcs < 5e-4
    print(f"  [PASS] Pillar 2 verified [{time.time()-T_GLOBAL_START:.1f}s]\n", flush=True)


def verify_pillar3():
    print("=" * 78)
    print("PILLAR 3: DSB SENSITIVITY TO 15 GPa DFT DISPERSION, J_eff(delta_d), & J_c(U)")
    print("=" * 78, flush=True)

    # Exact 15 GPa DFT hoppings from Liu et al. (arXiv:2605.17520 Table S1), normalized to |t1^xx|=0.4804 eV
    tp_dft = -0.0755 / 0.4804   # -0.15716
    tpp_dft = +0.0536 / 0.4804  # +0.11157
    def bare_nc(mu_v):
        ec, _, w = make_bz_grid(nk=64, t=1.0, tp=tp_dft, tpp=tpp_dft, mu=mu_v)
        return float(2.0 * np.sum(w * (ec < 0.0)))
    mu_060 = brentq(lambda m: bare_nc(m) - 0.60, -2.5, 0.5, xtol=1e-4)
    E_vhs_060 = 4.0 * tp_dft - 4.0 * tpp_dft - mu_060
    print(f"  15 GPa DFT c-band (tp={tp_dft:.4f}, tpp={tpp_dft:.4f}, n_c0=0.60): mu={mu_060:.4f}, E_VHS(pi,0)={E_vhs_060:+.4f}t (vs NN +1.4400t)", flush=True)

    # 3A. Compare 15 GPa DFT (n_c0=0.60) vs Baseline NN at J=0.5, U=7, V=0.5
    tc_e_dft = find_Tc_dsb(-0.05, V=0.5, U=7.0, J=0.5, mu=mu_060, tp=tp_dft, tpp=tpp_dft)[0] * 0.3
    tc_v_dft = find_Tc_dsb(+0.04, V=0.5, U=7.0, J=0.5, mu=mu_060, tp=tp_dft, tpp=tpp_dft)[0] * 0.3
    tc_h_dft = find_Tc_dsb(+0.10, V=0.5, U=7.0, J=0.5, mu=mu_060, tp=tp_dft, tpp=tpp_dft)[0] * 0.3
    print(f"  15 GPa DFT (J=0.5, U=7): Tc(-0.05)={tc_e_dft:.5f}, Tc(+0.04, VBS)={tc_v_dft:.5f} (GAP CLOSED!), "
          f"Tc(+0.10)={tc_h_dft:.5f}, ratio={tc_e_dft/tc_h_dft:.4f}", flush=True)
    assert tc_v_dft > 0.010, "15 GPa DFT dispersion must close the VBS gap at J=0.5, U=7!"
    assert tc_e_dft / tc_h_dft < 1.07, "15 GPa DFT must reduce the peak ratio well below NN 1.145!"

    # 3B. Doping-renormalized J_eff = 0.5 * (1 - |delta_d|)^2
    tc_e_ren = find_Tc_dsb(-0.03, V=0.5, U=7.0, J=0.5 * (1 - 0.03) ** 2, mu=-1.44)[0] * 0.3
    tc_h_ren = find_Tc_dsb(+0.14, V=0.5, U=7.0, J=0.5 * (1 - 0.14) ** 2, mu=-1.44)[0] * 0.3
    print(f"  Baseline + J_eff=0.5(1-|d|)^2: Tc(-0.03)={tc_e_ren:.5f}, Tc(+0.14)={tc_h_ren:.5f}, "
          f"ratio={tc_e_ren/tc_h_ren:.4f} (boosted from 1.145!)", flush=True)
    assert tc_e_ren / tc_h_ren > 1.30

    # 3C. Direct continuum-k check of the >5x jump in J_c(U=7) between NN and 15 GPa DFT at T_BSE=0.003
    fine_nn = make_bz_grid(nk=256, t=1.0, mu=-1.44)
    fine_dft = make_bz_grid(nk=256, t=1.0, tp=tp_dft, tpp=tpp_dft, mu=mu_060)
    s_nn_lo = DSBSolver(T=0.003, V=0.5, U=7.0, J=0.22, mu=-1.44, M=2048, nk=36)
    l_nn_lo = s_nn_lo.bse_eigenvalue(s_nn_lo.solve(delta_d=0.045, max_iter=150, tol=1e-6), fine_grid=fine_nn, Omega_cut=1.5)
    s_nn_hi = DSBSolver(T=0.003, V=0.5, U=7.0, J=0.30, mu=-1.44, M=2048, nk=36)
    l_nn_hi = s_nn_hi.bse_eigenvalue(s_nn_hi.solve(delta_d=0.045, max_iter=150, tol=1e-6), fine_grid=fine_nn, Omega_cut=1.5)
    s_dft_hi = DSBSolver(T=0.003, V=0.5, U=7.0, J=1.40, mu=mu_060, M=2048, nk=36, tp=tp_dft, tpp=tpp_dft)
    l_dft_hi = s_dft_hi.bse_eigenvalue(s_dft_hi.solve(delta_d=0.045, max_iter=150, tol=1e-6), fine_grid=fine_dft, Omega_cut=1.5)
    print(f"  Continuum-k J_c(U=7, T=0.003): NN lam(J=0.22)={l_nn_lo:.4f} > 1 > lam(J=0.30)={l_nn_hi:.4f} (Jc=0.264); "
          f"15GPa DFT lam(J=1.40)={l_dft_hi:.4f} > 1 (Jc > 1.40, >5.3x larger!)", flush=True)
    assert l_nn_lo > 1.0 > l_nn_hi and l_dft_hi > 1.0
    print(f"  [PASS] Pillar 3 verified [{time.time()-T_GLOBAL_START:.1f}s]\n", flush=True)


def verify_pillar4():
    print("=" * 78)
    print("PILLAR 4: ED-CDMFT UNIT TESTS & EXACT MANY-BODY PH DUALITY")
    print("=" * 78, flush=True)

    wn = (2 * np.arange(32) + 1) * np.pi * 0.02
    eb = np.array([-0.5, 1.2, -0.3, 1.4])
    vb = np.array([0.4, 0.6, 0.35, 0.55])
    db = np.array([0.15, -0.08, -0.12, 0.09])

    # 4A. Non-interacting (U=0, J=0) Nambu Green's function vs exact 2x2 matrix inverse
    sol0 = DimerImpuritySolver(n_b=2, U=0.0, t_perp=0.65, J_ex=0.0, mode='lanczos')
    G_ed, _ = sol0.solve_lanczos_T0(0.3, eb, vb, db, wn)
    max_err_0 = 0.0
    for alpha, e0 in [(0, -0.65), (1, +0.65)]:
        D = bath_hybridization(wn, eb[2 * alpha:2 * alpha + 2], vb[2 * alpha:2 * alpha + 2], db[2 * alpha:2 * alpha + 2])
        G0i = np.zeros((2, 2, len(wn)), dtype=np.complex128)
        G0i[0, 0] = 1j * wn + 0.3 - e0 - D[0, 0]
        G0i[1, 1] = 1j * wn - 0.3 + e0 - D[1, 1]
        G0i[0, 1] = -D[0, 1]; G0i[1, 0] = -D[1, 0]
        det = G0i[0, 0] * G0i[1, 1] - G0i[0, 1] ** 2
        G_ex = np.array([[G0i[1, 1], -G0i[0, 1]], [-G0i[1, 0], G0i[0, 0]]]) / det
        max_err_0 = max(max_err_0, float(np.max(np.abs(G_ed[alpha] - G_ex))))
    print(f"  Non-interacting Nambu G_imp max err: {max_err_0:.2e}", flush=True)
    assert max_err_0 < 1e-11

    # 4B. Exact atomic dimer singlet-triplet gaps (Models A & B)
    tp_05 = np.sqrt(0.5 * 7.0 / 4.0)
    for lbl, tp_v, J_v, gap_ex in [
        ("Model A (J=0.5, tp=0)", 0.0, 0.5, 0.5),
        ("Model B (tp=0.9354, U=7)", tp_05, 0.0, 0.5 * (np.sqrt(49.0 + 16.0 * tp_05 ** 2) - 7.0)),
    ]:
        s_at = DimerImpuritySolver(n_b=0, U=7.0, t_perp=tp_v, J_ex=J_v, mode='full')
        e_p0 = eigh(s_at.build_H_block((2, 0), 3.5, [], [], []).toarray(), eigvals_only=True)
        e_p1 = eigh(s_at.build_H_block((2, 1), 3.5, [], [], []).toarray(), eigvals_only=True)
        e_t1 = eigh(s_at.build_H_block((4, 0), 3.5, [], [], []).toarray(), eigvals_only=True)
        E_S = min(e_p0[0], e_p1[0])
        gap_ed = float(e_t1[0] - E_S)
        print(f"  Atomic dimer {lbl:25s}: gap_ED={gap_ed:.8f}, exact={gap_ex:.8f}, err={abs(gap_ed-gap_ex):.2e}", flush=True)
        assert abs(gap_ed - gap_ex) < 1e-12

    # 4C. Interacting Lanczos T=0 vs exact full Lehmann beta=200 (Models A & B)
    for lbl, tp_v, J_v in [("Model A (J=0.5)", 0.0, 0.5), ("Model B (tp=0.9354)", tp_05, 0.0)]:
        sf = DimerImpuritySolver(n_b=2, U=7.0, t_perp=tp_v, J_ex=J_v, mode='full')
        sl = DimerImpuritySolver(n_b=2, U=7.0, t_perp=tp_v, J_ex=J_v, mode='lanczos')
        Gf, _ = sf.solve_full_lehmann(2.5, eb, vb, db, wn, beta=200.0)
        Gl, _ = sl.solve_lanczos_T0(2.5, eb, vb, db, wn)
        err = float(np.max(np.abs(Gf - Gl)))
        print(f"  Interacting Lanczos vs full Lehmann ({lbl}): max err={err:.2e}", flush=True)
        assert err < 1e-11

    # 4D. Exact Many-Body PH Duality in non-perturbative ED-CDMFT at mu_c = 0 (Model A, n_b=3)
    solA3 = DimerImpuritySolver(n_b=3, U=7.0, t_perp=0.0, J_ex=0.5, mode='lanczos')
    r_h = run_ed_cdmft(1.5, V=0.5, U=7.0, t_perp=0.0, J_ex=0.5, mu_c=0.0, T=0.015, n_b=3, mode='lanczos', max_iter=40, tol=1e-4, solver=solA3)
    r_e = run_ed_cdmft(5.5, V=0.5, U=7.0, t_perp=0.0, J_ex=0.5, mu_c=0.0, T=0.015, n_b=3, mode='lanczos', max_iter=40, tol=1e-4, solver=solA3)
    r_0 = run_ed_cdmft(3.5, V=0.5, U=7.0, t_perp=0.0, J_ex=0.5, mu_c=0.0, T=0.015, n_b=3, mode='lanczos', max_iter=40, tol=1e-4, solver=solA3)
    print(f"  Many-body ED-CDMFT PH duality (mu_c=0): "
          f"mu_d=1.5 (d={r_h['delta_d']:+.4f}, |phi_d|={abs(r_h['phi_spm']):.5f}) <-> "
          f"mu_d=5.5 (d={r_e['delta_d']:+.4f}, |phi_d|={abs(r_e['phi_spm']):.5f}); "
          f"mu_d=3.5 (d={r_0['delta_d']:+.4f}, |phi_d|={abs(r_0['phi_spm']):.5f}, VBS closed!)", flush=True)
    assert abs(r_h['delta_d'] + r_e['delta_d']) < 2e-4
    assert abs(abs(r_h['phi_spm']) - abs(r_e['phi_spm'])) < 2e-4
    assert abs(r_0['phi_spm']) > 0.025
    print(f"  [PASS] Pillar 4 verified [{time.time()-T_GLOBAL_START:.1f}s]\n", flush=True)


def verify_pillar5():
    print("=" * 78)
    print("PILLAR 5: NON-PERTURBATIVE ED-CDMFT ACROSS MODELS A, B, AND C (+ DIAGNOSTICS)")
    print("=" * 78, flush=True)

    # 5A. Model A (exact t-V-J-U of 2606.04821, n_b=3 Lanczos + n_b=2 convergence & finite-T check)
    print("  --- 5A. Model A (t-V-J-U, U=7, J=0.5 vs J=0.25, V=0.5, mu_c=-1.44, n_b=3) ---", flush=True)
    solA3 = DimerImpuritySolver(n_b=3, U=7.0, t_perp=0.0, J_ex=0.5, mode='lanczos')
    resA = {}
    bath = None
    for md in [0.5, 2.5, 4.5, 5.0, 5.5]:
        r = run_ed_cdmft(md, V=0.5, U=7.0, t_perp=0.0, J_ex=0.5, mu_c=-1.44, T=0.015, n_b=3, mode='lanczos',
                         max_iter=45, tol=2e-4, solver=solA3, init_bath=bath)
        bath = r['bath']
        resA[md] = r
        print(f"    mu_d={md:4.1f} | d_d={r['delta_d']:+.4f} | |phi_d|={abs(r['phi_spm']):.5f} |phi_on|={abs(r['phi_onsite']):.5f} "
              f"|phi_c|={abs(r['phi_c_spm']):.5f} S1S2={r['S1S2']:+.4f}", flush=True)
    assert abs(resA[0.5]['phi_spm']) > 0.020 and abs(resA[2.5]['phi_spm']) < 1e-3, "Model A J=0.5 must show VBS gap!"
    assert abs(resA[4.5]['phi_spm']) > 0.015 and abs(resA[4.5]['delta_d']) < 0.01, "d_d~0 must lie inside e-dome!"
    assert abs(resA[5.0]['phi_c_spm']) > 2.5 * abs(resA[0.5]['phi_c_spm']), "Model A e-dome |phi_c| must exceed h-dome!"
    assert all(abs(r['phi_onsite']) < 1e-6 for r in resA.values()), "Model A must be pure interlayer s^pm!"

    # Dome merger at J=0.25
    solA_w = DimerImpuritySolver(n_b=3, U=7.0, t_perp=0.0, J_ex=0.25, mode='lanczos')
    r_merge = run_ed_cdmft(2.4, V=0.5, U=7.0, t_perp=0.0, J_ex=0.25, mu_c=-1.44, T=0.015, n_b=3, mode='lanczos', max_iter=45, tol=2e-4, solver=solA_w)
    print(f"    Model A J=0.25 at VBS center (mu_d=2.4, d_d={r_merge['delta_d']:+.4f}): |phi_d|={abs(r_merge['phi_spm']):.5f} > 0 (DOMES MERGED!)", flush=True)
    assert abs(r_merge['phi_spm']) > 3e-3

    # Bath convergence (n_b=2 full Lehmann at T=0.015 vs n_b=3) & direct finite-T check Tc^(e) > Tc^(h)
    solA2 = DimerImpuritySolver(n_b=2, U=7.0, t_perp=0.0, J_ex=0.5, mode='full', nt_window=2)
    rA2_h15 = run_ed_cdmft(0.5, V=0.5, U=7.0, t_perp=0.0, J_ex=0.5, mu_c=-1.44, T=0.015, n_b=2, mode='full', max_iter=18, tol=6e-4, mix=0.6, solver=solA2)
    rA2_h65 = run_ed_cdmft(0.5, V=0.5, U=7.0, t_perp=0.0, J_ex=0.5, mu_c=-1.44, T=0.065, n_b=2, mode='full', max_iter=15, tol=8e-4, mix=0.6, solver=solA2)
    rA2_e65 = run_ed_cdmft(5.5, V=0.5, U=7.0, t_perp=0.0, J_ex=0.5, mu_c=-1.44, T=0.065, n_b=2, mode='full', max_iter=15, tol=8e-4, mix=0.6, solver=solA2)
    print(f"    Model A finite-T Lehmann (n_b=2): at T=0.015 mu_d=0.5 |phi_d|={abs(rA2_h15['phi_spm']):.5f} (nb=3: {abs(resA[0.5]['phi_spm']):.5f}); "
          f"at T=0.065: h-peak |phi_d|={abs(rA2_h65['phi_spm']):.5f} (normal!) vs e-dome |phi_d|={abs(rA2_e65['phi_spm']):.5f} (still SC -> Tc^e > 0.065 > Tc^h!)", flush=True)
    assert abs(rA2_h65['phi_spm']) < 2e-3 and abs(rA2_e65['phi_spm']) > 0.025

    # 5B. Model B (actual Eq. (1) of 2606.04821: coherent t_perp=0.9354 restored, J=0, t_z=0)
    print(f"\n  --- 5B. Model B (actual Eq. (1), coherent t_perp=0.9354, 4tp^2/U=0.5, J=0, n_b=3) --- [{time.time()-T_GLOBAL_START:.1f}s]", flush=True)
    tp_05 = np.sqrt(0.5 * 7.0 / 4.0)
    solB3 = DimerImpuritySolver(n_b=3, U=7.0, t_perp=tp_05, J_ex=0.0, mode='lanczos')
    for md in [1.0, 2.5, 4.5, 5.0]:
        r = run_ed_cdmft(md, V=0.5, U=7.0, t_perp=tp_05, J_ex=0.0, mu_c=-1.44, T=0.015, n_b=3, mode='lanczos', max_iter=45, tol=2e-4, solver=solB3)
        print(f"    mu_d={md:4.1f} | d_d={r['delta_d']:+.4f} | |phi_d|={abs(r['phi_spm']):.5f} |phi_c|={abs(r['phi_c_spm']):.5f} S1S2={r['S1S2']:+.4f}", flush=True)
        assert abs(r['phi_spm']) < 2e-3, "Coherent t_perp=0.9354 with t_z=0 suppresses SC across physical doping!"

    # 5C. Model C (2508.04554 dispersive bilayer Hubbard: U=7, tp=0.80, tz=0.25, tx'=-0.15, tz'=0.05, mu_c=-1.20)
    print(f"\n  --- 5C. Model C (2508.04554, n_b=3): Full scan, reversed peak hierarchy & diagnostics --- [{time.time()-T_GLOBAL_START:.1f}s]", flush=True)
    kwC = dict(U=7.0, t_perp=0.80, J_ex=0.0, V=0.5, mu_c=-1.20, tp=-0.15, tz=0.25, tzp=0.05)
    solC3 = DimerImpuritySolver(n_b=3, U=7.0, t_perp=0.80, J_ex=0.0, mode='lanczos')
    resC = {}
    bath = None
    w0 = np.pi * 0.015
    for md in [1.8, 2.2, 3.5, 4.0, 5.0, 5.5]:
        r = run_ed_cdmft(md, T=0.015, n_b=3, mode='lanczos', max_iter=45, tol=2e-4, solver=solC3, init_bath=bath, **kwC)
        bath = r['bath']
        resC[md] = r
        S_p0, S_m0 = r['Sigma_0'][0], r['Sigma_0'][1]
        def Ak(eb, Sm):
            M = np.array([[1j * w0 - eb - Sm[0, 0], -Sm[0, 1]], [-Sm[1, 0], 1j * w0 + eb - Sm[1, 1]]])
            return float(-np.linalg.inv(M)[0, 0].imag / np.pi)
        A_gam = Ak(-0.80 + 0.80 - md, S_p0)
        A_del = Ak(+0.80 - 1.20 - md, S_m0)
        r['A_gam'], r['A_del'] = A_gam, A_del
        print(f"    mu_d={md:4.1f} | d_d={r['delta_d']:+.4f} (n_d={r['n_d']:.4f}) | |phi_d|={abs(r['phi_spm']):.5f} "
              f"|phi_c|={abs(r['phi_c_spm']):.5f} S1S2={r['S1S2']:+.4f} | A_gam(M)={A_gam:.4f} A_del(G)={A_del:.4f}", flush=True)

    ratio_d = abs(resC[5.0]['phi_spm']) / abs(resC[1.8]['phi_spm'])
    ratio_c = abs(resC[5.0]['phi_c_spm']) / abs(resC[2.2]['phi_c_spm'])
    print(f"    Model C peak ratios (e-dome / h-dome): |phi_d| ratio = {ratio_d:.4f} < 1, |phi_c| ratio = {ratio_c:.4f} < 1 (REVERSED vs 2606.04821!)", flush=True)
    # Assertions on Model C physics & diagnostics:
    assert abs(resC[1.8]['phi_spm']) > 0.020, "Hole-doped peak must be present!"
    assert abs(resC[4.0]['phi_spm']) < 0.35 * abs(resC[1.8]['phi_spm']), "Central VBS dip must be present!"
    assert abs(resC[5.0]['phi_spm']) > 2.0 * abs(resC[4.0]['phi_spm']), "Second antibonding electron-doped peak must emerge at d_d ~ -0.09!"
    assert 0.45 < ratio_d < 0.75 and ratio_c < 0.35, "Hole peak must dominate over electron peak in Model C!"
    assert resC[1.8]['A_gam'] > 10.0 * resC[1.8]['A_del'], "Hole peak must be gamma-pocket dominated!"
    assert resC[4.0]['A_gam'] < 0.12 and resC[4.0]['A_del'] < 0.12, "VBS dip must suppress both gamma and delta!"
    assert resC[5.0]['A_del'] > 10.0 * resC[5.0]['A_gam'], "Electron peak must be delta-pocket dominated!"
    assert abs(resC[5.5]['phi_spm']) < 1e-3, "Overdoped electron cutoff must occur by d_d ~ -0.18!"

    # 5D. Model C-DFT15GPa (2605.17520 Table S1, U=7, J_H=0, t_perp=1.311t): strong coherent t_perp kills e-dome
    solD = DimerImpuritySolver(n_b=3, U=7.0, t_perp=1.3106, J_ex=0.0, mode='lanczos')
    kwD = dict(U=7.0, t_perp=1.3106, J_ex=0.0, V=0.4927, mu_c=-0.85, tp=-0.1572, tpp=0.1116, tz=0.2427, tzp=0.0352)
    rD_h = run_ed_cdmft(1.5, T=0.015, n_b=3, mode='lanczos', max_iter=45, tol=2e-4, solver=solD, **kwD)
    rD_e = run_ed_cdmft(5.0, T=0.015, n_b=3, mode='lanczos', max_iter=45, tol=2e-4, solver=solD, **kwD)
    print(f"    Model C-DFT15GPa (tp=1.311, J_H=0): hole (d={rD_h['delta_d']:+.4f}) |phi_d|={abs(rD_h['phi_spm']):.5f}, "
          f"elec (d={rD_e['delta_d']:+.4f}) |phi_d|={abs(rD_e['phi_spm']):.5f} (e-dome quenched!)", flush=True)
    assert abs(rD_e['phi_spm']) < 1e-3
    print(f"  [PASS] Pillar 5 verified [{time.time()-T_GLOBAL_START:.1f}s]\n", flush=True)


def main():
    verify_pillar1()
    verify_pillar2()
    verify_pillar3()
    verify_pillar4()
    verify_pillar5()
    print("=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {time.time() - T_GLOBAL_START:.1f} s!")
    print("=" * 78)


if __name__ == '__main__':
    main()
