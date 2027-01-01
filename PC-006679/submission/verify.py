#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons Problem PC-006679 (PC-6679):
  "Existence of a second superconducting dome with higher maximum Tc under electron doping
   in bilayer nickelates"

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no network, no external files).
Target runtime: < 5 minutes single-threaded.

Verifies all five pillars of SOLUTION.md (and every revision point in CHANGES.md):
  1. Reproduction of Wang, Yuan & Yang (arXiv:2606.04821v2) Fig. 1(a) DSB+BSE (Eqs. S8-S15)
     and exact machine-precision verification of the Particle-Hole Duality Theorem (Theorem 1).
  2. Closed-form O(V^2) analytical formula for the VBS occupancy shift delta_d^{VBS} > 0
     vs. full self-consistent DSB, AND verification of the Continuum Logarithmic BCS Tail
     Theorem inside the VBS (Theorem 2).
  3. DSB sensitivity to realistic 15 GPa DFT d_{x^2-y^2} dispersion (Liu et al. arXiv:2605.17520
     Table S1), doping-renormalized J_eff = J(1 - |delta_d|)^2, and continuum-k J_c(U=7).
  4. Unit tests of BOTH parity-blocked single-rung Nambu ED-CDMFT solvers:
     - 2-orbital single-rung dimer solver (non-interacting Nambu limit, exact atomic dimer
       singlet-triplet gaps, Lanczos T=0 vs. full Lehmann beta=200, exact time-reversal
       and sector-convergence check at T=0.068 against all 4,096 states, and exact many-body
       PH duality at mu_c = 0).
     - 1x4-orbital bilayer Kanamori-Hubbard solver (exact atomic Kanamori 2-electron multiplets
       ^3A_2, ^1E, ^1A_1, strict N_tilde & P_z conservation, non-interacting 4-orbital Nambu G_imp).
  5. Non-perturbative ED-CDMFT across the four-model microscopic hierarchy:
     - 5A-1: Model A dense doping scans on BOTH hole and electron domes (n_b=3, T=0.015),
       resolving true |Phi_c| and |Phi_d| maxima and ratios (1.759 and 1.283), VBS gap,
       and dome merger at J=0.25.
     - 5A-2: Model A converged finite-T transition temperature curve Tc(delta_d) across BOTH
       domes via full Lehmann ED (n_b=2, exact time-reversal symmetry + nt_window=3
       verified to <2e-8 against all 4,096 states), establishing Tc^(e,max)=0.0717 > Tc^(h,max)=0.0660
       > 0.065 (ratio 1.087), including delta_d=+0.216 where Tc=0.0653 > 0.065, independently
       confirmed by fully converged |Phi_d(T)| at T=0.065 and T=0.068.
     - 5B: Model B (actual Eq. (1) of 2606.04821 with coherent t_perp restored, J=0, t_z=0):
       t_perp=0.9354 suppresses pairing while t_perp=0.60 restores it.
     - 5C: Model C (strictly J_H=0, U_x=U_xz=0, U_z=7 dispersive model of 2508.04554 SM Sec. E,
       n_b=3 T=0 Lanczos on Matsubara grid T=0.015): dense hole & electron dome peaks, reversed
       low-T order-parameter hierarchy (no Tc ordering inferred from T=0.015 order parameters),
       gamma/delta spectroscopic diagnostic, and 15 GPa DFT (t_perp=1.311, n_c0=0.60, J_H=0) check.
     - 5D: Model D (full 1x4-orbital rotationally invariant Kanamori-Hubbard with J_H >= 0,
       2508.04554 SM Eq. S1, V=0, t_z=0 SC I limit with artifact-free n_bx=2, n_bz=0):
       verifies strict zero pairing at J_H=0 (both U'=0 and U'=7), monotonic Hund-driven SC I
       turn-on at delta_z=0 for J_H=0.10U..0.30U (seed-independent), and opposite t_perp
       dependence (t_perp=0.60->0.80->1.311 enhances SC I, contrasting J_H=0 SC II).
"""
import os
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
             "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_var] = "1"
import time
from itertools import combinations
import numpy as np
from scipy.linalg import eigh
from scipy.optimize import brentq, least_squares
from scipy.sparse import csr_matrix, coo_matrix
from scipy.sparse.linalg import eigsh

T_GLOBAL_START = time.time()


# =============================================================================
# PART A: DYNAMIC SCHWINGER BOSON (DSB) + BETHE-SALPETER EQUATION (BSE) SOLVER
#         (Implementation of Eqs. S8-S15 of arXiv:2606.04821v2)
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
# PART B: PARITY-BLOCKED SINGLE-RUNG NAMBU ED-CDMFT SOLVER (2-ORBITAL DIMER)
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
    """
    Parity-blocked Shiba-basis single-rung dimer impurity solver (Models A, B, C).
    Supports:
      - T=0 Lanczos continued fractions (mode='lanczos', up to n_b=3, max block dim 6,470).
      - Finite-T full Lehmann diagonalization (mode='full', n_b=2, max block dim 472) accelerated by
        exact time-reversal symmetry T: (nt, p) <-> (M_so - nt, p), exact normal-state N_up
        block-diagonalization when D_bath=0, and split particle/hole real BLAS summation.
    """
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
                self.nt_list = list(range(max(0, self.N_orb - nt_window),
                                          min(self.M_so, self.N_orb + nt_window) + 1))
        else:
            self.nt_list = [self.N_orb - 1, self.N_orb, self.N_orb + 1]

        self.basis = build_parity_sectors(self.M_so, self.n_b, self.nt_list)
        self.blocks = [(nt, p) for nt in self.nt_list for p in (0, 1) if len(self.basis[(nt, p)]) > 0]
        self._prebuild_dimer_ops()
        self._prebuild_bath_templates()
        self._prebuild_create_ops()
        if self.mode == 'full':
            self._prebuild_full_dense_and_tr()
        self._last_gs = {}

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

            hop_up_01 = apply_cdag_c_cross(st1, st0, 0, 2) + apply_cdag_c_cross(st1, st0, 2, 0)
            hop_up_10 = hop_up_01.T
            hop_dn_01 = apply_cdag_c_cross(st1, st0, 1, 3) + apply_cdag_c_cross(st1, st0, 3, 1)
            hop_dn_10 = hop_dn_01.T
            a_up_01 = -apply_cdag_c_cross(st1, st0, 0, 2) + apply_cdag_c_cross(st1, st0, 2, 0)
            a_up_10 = -a_up_01.T
            a_dn_01 = apply_cdag_c_cross(st1, st0, 1, 3) - apply_cdag_c_cross(st1, st0, 3, 1)
            a_dn_10 = -a_dn_01.T

            for p, (st, dim) in [(0, (st0, d0)), (1, (st1, d1))]:
                if dim == 0:
                    continue
                I_m = csr_matrix((np.ones(dim), (np.arange(dim), np.arange(dim))), shape=(dim, dim))
                n_pup = diag_op(st, dim, 0, 0); n_mup = diag_op(st, dim, 2, 2)
                n_pdn_sh = diag_op(st, dim, 1, 1); n_mdn_sh = diag_op(st, dim, 3, 3)

                N_up_e = 0.5 * (n_pup + n_mup)
                N_dn_e = I_m - 0.5 * (n_pdn_sh + n_mdn_sh)
                odd_prod = (hop_up_01 @ hop_dn_10) if p == 0 else (hop_up_10 @ hop_dn_01)
                H_U = self.U * (2.0 * (N_up_e @ N_dn_e) - 0.5 * odd_prod)

                Sz_e = 0.5 * (N_up_e - N_dn_e)
                Szo_01 = 0.25 * (hop_up_01 + hop_dn_01)
                Szo_10 = 0.25 * (hop_up_10 + hop_dn_10)
                Szo2 = (Szo_01 @ Szo_10) if p == 0 else (Szo_10 @ Szo_01)
                S1zS2z = Sz_e @ Sz_e - Szo2

                E_u = 0.5 * (n_pup - n_mup)
                E_d = 0.5 * (-n_pdn_sh + n_mdn_sh)
                O_ud = 0.25 * ((a_up_01 @ a_dn_10) if p == 0 else (a_up_10 @ a_dn_01))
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
        self.cdag = {}
        for nt, p in self.blocks:
            if (nt + 1) not in self.nt_list:
                continue
            ops = []
            for i in range(4):
                p_new = p if i < 2 else (1 - p)
                ops.append(build_create_op(self.basis[(nt, p)], self.basis[(nt + 1, p_new)], i))
            self.cdag[(nt, p)] = ops

    def _prebuild_full_dense_and_tr(self):
        """Pre-store dense base blocks, sparse bath indices, N_up sub-blocks (for D=0), and TR maps."""
        self.H_base_d = {}
        self.Nd_diag = {}
        self.beps_diag = {}
        self.bV_coo = {}
        self.bD_coo = {}
        self.nup_groups = {}
        self.tr_maps = {}
        up_mask = sum(1 << (2 * m) for m in range(self.N_orb))
        for blk in self.blocks:
            nt, p = blk
            nt_c = self.M_so - nt
            if nt <= self.N_orb:
                self.H_base_d[blk] = (self.H_int[blk] + self.H_tperp[blk]).toarray()
                self.Nd_diag[blk] = self.N_d_op[blk].diagonal().copy()
                self.beps_diag[blk] = [op.diagonal().copy() for op in self.bath_eps_ops[blk]]
                self.bV_coo[blk] = [(c.row, c.col, c.data) for c in (op.tocoo() for op in self.bath_V_ops[blk])]
                self.bD_coo[blk] = [(c.row, c.col, c.data) for c in (op.tocoo() for op in self.bath_D_ops[blk])]
                st = self.basis[blk]
                nu = np.zeros(len(st), dtype=np.int32)
                tmp = st & up_mask
                while np.any(tmp):
                    nu += (tmp & 1)
                    tmp >>= 1
                self.nup_groups[blk] = [np.nonzero(nu == k)[0] for k in np.unique(nu)]
                if nt < nt_c and (nt_c, p) in self.basis and len(self.basis[(nt_c, p)]) > 0:
                    st_c = self.basis[(nt_c, p)]
                    dst = np.zeros_like(st)
                    sgn = np.ones(len(st), dtype=np.float64)
                    for m in range(self.N_orb):
                        b0 = (st >> (2 * m)) & 1
                        b1 = (st >> (2 * m + 1)) & 1
                        dst |= ((1 - b1) << (2 * m)) | ((1 - b0) << (2 * m + 1))
                        sgn = np.where((b0 == 0) & (b1 == 0), -sgn, sgn)
                    perm = np.searchsorted(st_c, dst)
                    self.tr_maps[blk] = (perm, sgn)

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

    def solve_full_lehmann(self, mu_d, eps_bath, V_bath, D_bath, wn, beta, cut=1e-10):
        is_normal = (len(D_bath) == 0) or (float(np.max(np.abs(D_bath))) < 1e-14)
        evals, evecs = {}, {}
        E_min = np.inf
        for blk in self.blocks:
            nt, p = blk
            if nt > self.N_orb and (self.M_so - nt, p) in self.tr_maps:
                continue
            H = self.H_base_d[blk].copy()
            diag = H.diagonal().copy()
            if abs(mu_d) > 1e-14:
                diag -= mu_d * self.Nd_diag[blk]
            be_d, bV_c, bD_c = self.beps_diag[blk], self.bV_coo[blk], self.bD_coo[blk]
            for idx in range(2 * self.n_b):
                if abs(eps_bath[idx]) > 1e-14:
                    diag += eps_bath[idx] * be_d[idx]
                if abs(V_bath[idx]) > 1e-14:
                    r_i, c_i, v_i = bV_c[idx]
                    H[r_i, c_i] += V_bath[idx] * v_i
                if (not is_normal) and abs(D_bath[idx]) > 1e-14:
                    r_i, c_i, v_i = bD_c[idx]
                    H[r_i, c_i] += D_bath[idx] * v_i
            np.fill_diagonal(H, diag)
            if is_normal and len(self.nup_groups[blk]) > 1:
                dim = H.shape[0]
                w = np.empty(dim, dtype=np.float64)
                v = np.zeros((dim, dim), dtype=np.float64)
                col = 0
                for g in self.nup_groups[blk]:
                    ng = len(g)
                    wg, vg = np.linalg.eigh(H[np.ix_(g, g)])
                    w[col:col + ng] = wg
                    v[g, col:col + ng] = vg
                    col += ng
                order = np.argsort(w)
                w = w[order]
                v = v[:, order]
            else:
                w, v = np.linalg.eigh(H)
            evals[blk] = w
            evecs[blk] = v
            if w[0] < E_min:
                E_min = float(w[0])
            if blk in self.tr_maps:
                perm, sgn = self.tr_maps[blk]
                blk_c = (self.M_so - nt, p)
                v_c = np.empty_like(v)
                v_c[perm, :] = v * sgn[:, None]
                evals[blk_c] = w
                evecs[blk_c] = v_c

        boltz = {}
        Z = 0.0
        for blk in self.blocks:
            b = np.exp(-beta * (evals[blk] - E_min))
            boltz[blk] = b
            Z += float(np.sum(b))

        n_d = pair_p = pair_m = s1s2 = 0.0
        for blk in self.blocks:
            b = boltz[blk] / Z
            act = b > 1e-14
            if not np.any(act):
                continue
            Va = evecs[blk][:, act]
            ba = b[act]
            n_d += float(np.sum(ba * np.sum(Va * (self.N_d_op[blk] @ Va), axis=0)))
            if not is_normal:
                pair_p += float(np.sum(ba * np.sum(Va * (self.Pair_d_plus[blk] @ Va), axis=0)))
                pair_m += float(np.sum(ba * np.sum(Va * (self.Pair_d_minus[blk] @ Va), axis=0)))
            s1s2 += float(np.sum(ba * np.sum(Va * (self.S1S2_op[blk] @ Va), axis=0)))

        G_imp = np.zeros((2, 2, 2, len(wn)), dtype=np.complex128)
        wn2 = wn * wn
        sym_tp0 = (abs(self.t_perp) < 1e-12
                   and np.allclose(eps_bath[:self.n_b], eps_bath[self.n_b:])
                   and np.allclose(V_bath[:self.n_b], V_bath[self.n_b:])
                   and np.allclose(D_bath[:self.n_b], -D_bath[self.n_b:]))
        alphas = [0] if sym_tp0 else [0, 1]

        for nt, p in self.blocks:
            if nt >= self.M_so:
                continue
            bm = boltz[(nt, p)] / Z
            Em = evals[(nt, p)]
            Vm = evecs[(nt, p)]
            act_m = np.nonzero(bm > cut)[0]
            for alpha in alphas:
                p_new = p if alpha == 0 else (1 - p)
                blk_k = (nt + 1, p_new)
                if blk_k not in evals:
                    continue
                bk = boltz[blk_k] / Z
                Ek = evals[blk_k]
                Vk = evecs[blk_k]
                act_k = np.nonzero(bk > cut)[0]
                if len(act_m) == 0 and len(act_k) == 0:
                    continue
                i0, i1 = 2 * alpha, 2 * alpha + 1
                op0, op1 = self.cdag[(nt, p)][i0], self.cdag[(nt, p)][i1]

                if is_normal:
                    def add_c_norm(dE, W, M0):
                        w00 = (W * (M0 * M0)).ravel()
                        dEf = dE.ravel()
                        nz = np.abs(w00) > cut
                        if not np.any(nz):
                            return
                        dEf = dEf[nz]
                        w00 = w00[nz]
                        inv_r2 = 1.0 / (dEf[:, None] ** 2 + wn2[None, :])
                        re_p = -(w00 * dEf) @ inv_r2
                        im_p = -(w00 @ inv_r2) * wn
                        G_imp[alpha, 0, 0] += re_p + 1j * im_p

                    if len(act_m) > 0:
                        Vm_a = Vm[:, act_m]
                        M0 = Vk.T @ (op0 @ Vm_a)
                        dE = Ek[:, None] - Em[None, act_m]
                        W = np.broadcast_to(bm[None, act_m], dE.shape)
                        add_c_norm(dE, W, M0)
                    if len(act_k) > 0:
                        Vk_a = Vk[:, act_k]
                        M0 = (Vk_a.T @ op0) @ Vm
                        dE = Ek[act_k, None] - Em[None, :]
                        W = np.broadcast_to(bk[act_k, None], dE.shape)
                        add_c_norm(dE, W, M0)
                else:
                    def add_c(dE, W, M0, M1):
                        w00 = (W * (M0 * M0)).ravel()
                        w01 = (W * (M0 * M1)).ravel()
                        w11 = (W * (M1 * M1)).ravel()
                        dEf = dE.ravel()
                        nz = (np.abs(w00) + np.abs(w01) + np.abs(w11)) > cut
                        if not np.any(nz):
                            return
                        dEf = dEf[nz]
                        W3 = np.vstack([w00[nz], w01[nz], w11[nz]])
                        inv_r2 = 1.0 / (dEf[:, None] ** 2 + wn2[None, :])
                        re_p = -(W3 * dEf[None, :]) @ inv_r2
                        im_p = -(W3 @ inv_r2) * wn[None, :]
                        c = re_p + 1j * im_p
                        G_imp[alpha, 0, 0] += c[0]
                        G_imp[alpha, 0, 1] += c[1]
                        G_imp[alpha, 1, 0] += c[1]
                        G_imp[alpha, 1, 1] += c[2]

                    if len(act_m) > 0:
                        Vm_a = Vm[:, act_m]
                        M0 = Vk.T @ (op0 @ Vm_a)
                        M1 = Vk.T @ (op1 @ Vm_a)
                        dE = Ek[:, None] - Em[None, act_m]
                        W = np.broadcast_to(bm[None, act_m], dE.shape)
                        add_c(dE, W, M0, M1)
                    if len(act_k) > 0:
                        Vk_a = Vk[:, act_k]
                        M0 = (Vk_a.T @ op0) @ Vm
                        M1 = (Vk_a.T @ op1) @ Vm
                        dE = Ek[act_k, None] - Em[None, :]
                        W = np.broadcast_to(bk[act_k, None], dE.shape)
                        add_c(dE, W, M0, M1)

        if is_normal:
            for alpha in alphas:
                G_imp[alpha, 1, 1] = -np.conj(G_imp[alpha, 0, 0])

        if sym_tp0:
            G_imp[1, 0, 0] = G_imp[0, 0, 0]
            G_imp[1, 1, 1] = G_imp[0, 1, 1]
            G_imp[1, 0, 1] = -G_imp[0, 0, 1]
            G_imp[1, 1, 0] = -G_imp[0, 1, 0]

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
        sym_tp0 = (abs(self.t_perp) < 1e-12
                   and np.allclose(eps_bath[:self.n_b], eps_bath[self.n_b:])
                   and np.allclose(V_bath[:self.n_b], V_bath[self.n_b:])
                   and np.allclose(D_bath[:self.n_b], -D_bath[self.n_b:]))
        alphas = [0] if sym_tp0 else [0, 1]
        for alpha in alphas:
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
        if sym_tp0:
            G_imp[1, 0, 0] = G_imp[0, 0, 0]; G_imp[1, 1, 1] = G_imp[0, 1, 1]
            G_imp[1, 0, 1] = -G_imp[0, 0, 1]; G_imp[1, 1, 0] = -G_imp[0, 1, 0]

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
                 max_iter=60, tol=1e-4, mix=0.5, solver=None, init_bath=None):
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
        elif not allow_sc:
            dp0 = np.zeros(n_b); dm0 = np.zeros(n_b)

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

        if diff < tol and it >= 3:
            break

    phi_c_sum = 0.0
    for alpha, sgn in [(0, +1.0), (1, -1.0)]:
        Sig = Sig_save[alpha]
        M11 = (1j * wn + mu_d - e0_alpha[alpha] - Sig[0, 0])[:, None] - eps_d[None, :] - hc_11
        M22 = (1j * wn - mu_d + e0_alpha[alpha] - Sig[1, 1])[:, None] + eps_d[None, :] - hc_22
        M12 = (-Sig[0, 1])[:, None]
        Gd01 = -M12 / (M11 * M22 - M12 * M12)
        Fc = (g2_xi2[None, :] / (wn[:, None] ** 2 + eps_c[None, :] ** 2)) * Gd01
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


def seed_growth_rate_modelA(mu_d, T, solver, init_norm_bath=None, seed_D=1e-3, n_check=10, nw=64, nk=32):
    """
    Converge normal state at (mu_d, T), inject tiny s^pm anomalous bath seed_D,
    and measure the asymptotic per-iteration growth ratio r = |phi_{k}| / |phi_{k-1}|.
    r > 1 => superconducting (T < Tc); r < 1 => normal (T > Tc).
    """
    rn = run_ed_cdmft(
        mu_d, V=0.5, U=7.0, t_perp=0.0, J_ex=0.5, mu_c=-1.44,
        T=T, n_b=2, mode='full', nw=nw, nk=nk,
        allow_sc=False, seed_D=0.0, max_iter=25, tol=1e-4, mix=0.55,
        solver=solver, init_bath=init_norm_bath
    )
    ep, vp, _, em, vm, _ = rn['bath']
    dp = np.full(2, +seed_D)
    dm = np.full(2, -seed_D)

    beta = 1.0 / T
    wn = (2 * np.arange(nw) + 1) * np.pi * T
    eps_c, _, xi2, wk = make_bz_grid_2orb(nk=nk, t=1.0, mu=-1.44)
    iw = 1j * wn[:, None]
    hc_11 = xi2[None, :] / (iw - eps_c[None, :])
    hc_22 = xi2[None, :] / (iw + eps_c[None, :])

    Delta_old = None
    phis = []
    for it in range(n_check):
        G_imp, obs = solver.solve_full_lehmann(
            mu_d, np.concatenate([ep, em]), np.concatenate([vp, vm]),
            np.concatenate([dp, dm]), wn, beta
        )
        phis.append(abs(obs['phi_spm']))
        Db = bath_hybridization(wn, ep, vp, dp)
        G0_inv00 = 1j * wn + mu_d - Db[0, 0]
        G0_inv11 = 1j * wn - mu_d - Db[1, 1]
        G0_inv01 = -Db[0, 1]
        g00 = G_imp[0, 0, 0]; g01 = G_imp[0, 0, 1]; g11 = G_imp[0, 1, 1]
        detG = g00 * g11 - g01 * g01
        Sig00 = G0_inv00 - g11 / detG
        Sig11 = G0_inv11 - g00 / detG
        Sig01 = G0_inv01 + g01 / detG

        M11 = (1j * wn + mu_d - Sig00)[:, None] - hc_11
        M22 = (1j * wn - mu_d - Sig11)[:, None] - hc_22
        M12 = (-Sig01)[:, None]
        detM = M11 * M22 - M12 * M12
        Gl00 = np.sum(wk[None, :] * (M22 / detM), axis=1)
        Gl11 = np.sum(wk[None, :] * (M11 / detM), axis=1)
        Gl01 = np.sum(wk[None, :] * (-M12 / detM), axis=1)
        detL = Gl00 * Gl11 - Gl01 * Gl01
        Dn = np.zeros((2, 2, nw), dtype=np.complex128)
        Dn[0, 0] = 1j * wn + mu_d - (Gl11 / detL + Sig00)
        Dn[1, 1] = 1j * wn - mu_d - (Gl00 / detL + Sig11)
        Dn[0, 1] = -(-Gl01 / detL + Sig01); Dn[1, 0] = Dn[0, 1]

        Delta_tgt = Dn if Delta_old is None else (0.3 * Delta_old + 0.7 * Dn)
        Delta_old = Delta_tgt.copy()
        ep, vp, dp, _ = fit_bath(wn, Delta_tgt, ep, vp, dp, allow_sc=True)
        em, vm, dm = ep.copy(), vp.copy(), -dp.copy()

    ratios = [phis[k] / max(phis[k - 1], 1e-16) for k in range(max(4, len(phis) - 4), len(phis))]
    return float(np.median(ratios)), phis, float(rn['delta_d']), rn['bath']


def find_Tc_modelA_secant(mu_d, solver, T_lo_init, T_hi_init, init_norm_bath=None):
    """Bracket and solve ln(r(T)) = 0 for Tc(mu_d) using exact full Lehmann stability rate."""
    bath = init_norm_bath
    r_lo, _, dd_lo, bath = seed_growth_rate_modelA(mu_d, T_lo_init, solver, init_norm_bath=bath, n_check=10)
    r_hi, _, dd_hi, bath = seed_growth_rate_modelA(mu_d, T_hi_init, solver, init_norm_bath=bath, n_check=10)
    assert r_lo > 1.0 and r_hi < 1.0, f"Bracket failed at mu_d={mu_d}: r({T_lo_init})={r_lo:.4f}, r({T_hi_init})={r_hi:.4f}"
    t_lo, t_hi = T_lo_init, T_hi_init
    f_lo, f_hi = np.log(r_lo), np.log(r_hi)
    dd_cur = dd_lo
    for _ in range(2):
        if t_hi - t_lo < 0.0012:
            break
        t_sec = t_lo - f_lo * (t_hi - t_lo) / (f_hi - f_lo)
        t_mid = float(np.clip(t_sec, t_lo + 0.15 * (t_hi - t_lo), t_hi - 0.15 * (t_hi - t_lo)))
        r_mid, _, dd_mid, bath = seed_growth_rate_modelA(mu_d, t_mid, solver, init_norm_bath=bath, n_check=11)
        f_mid = np.log(r_mid)
        if f_mid > 0.0:
            t_lo, f_lo, dd_cur = t_mid, f_mid, dd_mid
        else:
            t_hi, f_hi = t_mid, f_mid
    tc_est = t_lo - f_lo * (t_hi - t_lo) / (f_hi - f_lo)
    return float(tc_est), float(t_lo), float(t_hi), float(dd_cur), bath


# =============================================================================
# PART C: 1x4-ORBITAL BILAYER KANAMORI-HUBBARD ED-CDMFT SOLVER (J_H >= 0)
#         (Exact 1x4 cluster & Kanamori H_U of arXiv:2508.04554 SM Sec. A Eq. S1)
# =============================================================================

def _fop_256(bit, create=True):
    states = np.arange(256, dtype=np.int32)
    mask = 1 << bit
    if create:
        cols = np.nonzero((states & mask) == 0)[0]
        dst = states[cols] | mask
    else:
        cols = np.nonzero((states & mask) != 0)[0]
        dst = states[cols] ^ mask
    below = states[cols] & (mask - 1)
    par = _popcount_parity_arr(below)
    vals = np.where(par == 0, 1.0, -1.0)
    M = np.zeros((256, 256), dtype=np.float64)
    M[dst, cols] = vals
    return M


def build_kanamori_256(U_x=7.0, U_z=7.0, U_p=None, J_H=1.4, full_kanamori=True):
    """Exact 256x256 local Kanamori-Hubbard interaction in parity+Shiba basis (x+, z+, x-, z-)."""
    if U_p is None:
        U_p = U_z - 2.0 * J_H if (U_x > 0 or J_H > 0) else 0.0
    fd = [_fop_256(i, True) for i in range(8)]
    fa = [_fop_256(i, False) for i in range(8)]

    cxp_u, cxp_d = fa[0], fd[1]
    czp_u, czp_d = fa[2], fd[3]
    cxm_u, cxm_d = fa[4], fd[5]
    czm_u, czm_d = fa[6], fd[7]
    s2 = 1.0 / np.sqrt(2.0)
    c = {
        (1, 'x', 'u'): s2 * (cxp_u + cxm_u), (1, 'x', 'd'): s2 * (cxp_d + cxm_d),
        (1, 'z', 'u'): s2 * (czp_u + czm_u), (1, 'z', 'd'): s2 * (czp_d + czm_d),
        (2, 'x', 'u'): s2 * (cxp_u - cxm_u), (2, 'x', 'd'): s2 * (cxp_d - cxm_d),
        (2, 'z', 'u'): s2 * (czp_u - czm_u), (2, 'z', 'd'): s2 * (czp_d - czm_d),
    }
    cd = {k: v.T for k, v in c.items()}
    n = {k: cd[k] @ c[k] for k in c}

    H = np.zeros((256, 256), dtype=np.float64)
    for l in (1, 2):
        if abs(U_x) > 1e-14:
            H += U_x * (n[(l, 'x', 'u')] @ n[(l, 'x', 'd')])
        if abs(U_z) > 1e-14:
            H += U_z * (n[(l, 'z', 'u')] @ n[(l, 'z', 'd')])
        if abs(U_p) > 1e-14:
            H += U_p * (n[(l, 'x', 'u')] @ n[(l, 'z', 'd')] + n[(l, 'x', 'd')] @ n[(l, 'z', 'u')])
        if abs(U_p - J_H) > 1e-14:
            H += (U_p - J_H) * (n[(l, 'x', 'u')] @ n[(l, 'z', 'u')] + n[(l, 'x', 'd')] @ n[(l, 'z', 'd')])
        if full_kanamori and abs(J_H) > 1e-14:
            sf = (cd[(l, 'x', 'u')] @ c[(l, 'x', 'd')] @ cd[(l, 'z', 'd')] @ c[(l, 'z', 'u')]
                  + cd[(l, 'z', 'u')] @ c[(l, 'z', 'd')] @ cd[(l, 'x', 'd')] @ c[(l, 'x', 'u')])
            ph = (cd[(l, 'x', 'u')] @ cd[(l, 'x', 'd')] @ c[(l, 'z', 'd')] @ c[(l, 'z', 'u')]
                  + cd[(l, 'z', 'u')] @ cd[(l, 'z', 'd')] @ c[(l, 'x', 'd')] @ c[(l, 'x', 'u')])
            H += -J_H * sf + J_H * ph

    def build_S1S2(orb):
        s1z = 0.5 * (n[(1, orb, 'u')] - n[(1, orb, 'd')])
        s2z = 0.5 * (n[(2, orb, 'u')] - n[(2, orb, 'd')])
        s1p = cd[(1, orb, 'u')] @ c[(1, orb, 'd')]
        s2m = cd[(2, orb, 'd')] @ c[(2, orb, 'u')]
        return s1z @ s2z + 0.5 * (s1p @ s2m + s2m.T @ s1p.T)

    return H, build_S1S2('x'), build_S1S2('z')


class FourOrbKanamoriSolver:
    """Parity-blocked Shiba-basis T=0 Lanczos ED solver for 1x4-orbital bilayer Kanamori-Hubbard cluster."""
    def __init__(self, n_bx=1, n_bz=1, U_x=7.0, U_z=7.0, U_p=None, J_H=1.4, t_perp=0.80):
        self.n_bx = int(n_bx); self.n_bz = int(n_bz)
        self.n_b_ch = [self.n_bx, self.n_bz, self.n_bx, self.n_bz]
        self.N_orb = 4 + sum(self.n_b_ch)
        self.M_so = 2 * self.N_orb
        self.U_x = float(U_x); self.U_z = float(U_z); self.J_H = float(J_H)
        self.U_p = float(U_p) if U_p is not None else (self.U_z - 2.0 * self.J_H if (self.U_x > 0 or self.J_H > 0) else 0.0)
        self.t_perp = float(t_perp)

        self.bath_bits = []
        bit = 8
        pmask = (1 << 4) | (1 << 5) | (1 << 6) | (1 << 7)
        for ch in range(4):
            for k in range(self.n_b_ch[ch]):
                b_up, b_dn = bit, bit + 1
                self.bath_bits.append((ch, k, b_up, b_dn))
                if ch >= 2:
                    pmask |= (1 << b_up) | (1 << b_dn)
                bit += 2
        self.pmask = pmask
        self.nt_list = [self.N_orb - 1, self.N_orb, self.N_orb + 1]
        self.basis = self._build_sectors()
        self.blocks = [(nt, p) for nt in self.nt_list for p in (0, 1) if len(self.basis[(nt, p)]) > 0]
        self._prebuild_ops()
        self._last_gs = {}

    def _build_sectors(self):
        basis = {}
        for nt in self.nt_list:
            states = []
            for bits in combinations(range(self.M_so), nt):
                st = 0
                for b in bits:
                    st |= (1 << b)
                states.append(st)
            arr = np.array(states, dtype=np.int32)
            arr.sort()
            par = _popcount_parity_arr(arr & self.pmask)
            basis[(nt, 0)] = arr[par == 0]
            basis[(nt, 1)] = arr[par == 1]
        return basis

    def _lift_local_256(self, mat256, blk):
        st = self.basis[blk]
        dim = len(st)
        imp = st & 0xFF
        bath = st & (~0xFF)
        rows_list, cols_list, vals_list = [], [], []
        nz_dst, nz_src = np.nonzero(np.abs(mat256) > 1e-13)
        by_src = {}
        for d, s in zip(nz_dst, nz_src):
            by_src.setdefault(int(s), []).append((int(d), float(mat256[d, s])))
        for s_loc, pairs in by_src.items():
            cols = np.nonzero(imp == s_loc)[0].astype(np.int32)
            if len(cols) == 0:
                continue
            b_cols = bath[cols]
            for d_loc, val in pairs:
                rows = np.searchsorted(st, b_cols | d_loc).astype(np.int32)
                rows_list.append(rows); cols_list.append(cols)
                vals_list.append(np.full(len(cols), val, dtype=np.float64))
        if not rows_list:
            return csr_matrix((dim, dim), dtype=np.float64)
        return coo_matrix(
            (np.concatenate(vals_list), (np.concatenate(rows_list), np.concatenate(cols_list))),
            shape=(dim, dim)
        ).tocsr()

    def _prebuild_ops(self):
        H256, S1S2_x256, S1S2_z256 = build_kanamori_256(
            U_x=self.U_x, U_z=self.U_z, U_p=self.U_p, J_H=self.J_H, full_kanamori=True
        )
        self.H_int = {}; self.H_tperp = {}; self.N_x_op = {}; self.N_z_op = {}
        self.Pair_op = {}; self.S1S2_x = {}; self.S1S2_z = {}
        self.bath_eps_ops = {}; self.bath_V_ops = {}; self.bath_D_ops = {}
        for blk in self.blocks:
            st = self.basis[blk]; dim = len(st)
            I_m = csr_matrix((np.ones(dim), (np.arange(dim), np.arange(dim))), shape=(dim, dim))
            def op(i, j):
                r, c, v = apply_cdag_c(st, i, j)
                return csr_matrix((v, (r, c)), shape=(dim, dim))
            self.H_int[blk] = self._lift_local_256(H256, blk)
            self.S1S2_x[blk] = self._lift_local_256(S1S2_x256, blk)
            self.S1S2_z[blk] = self._lift_local_256(S1S2_z256, blk)
            n_ch = [I_m + op(2*ch, 2*ch) - op(2*ch+1, 2*ch+1) for ch in range(4)]
            self.N_x_op[blk] = n_ch[0] + n_ch[2]
            self.N_z_op[blk] = n_ch[1] + n_ch[3]
            self.H_tperp[blk] = -self.t_perp * (n_ch[1] - n_ch[3])
            self.Pair_op[blk] = [op(2*ch, 2*ch+1) + op(2*ch+1, 2*ch) for ch in range(4)]
            e_list, v_list, d_list = [], [], []
            for ch, k, a_up, a_dn in self.bath_bits:
                i_up, i_dn = 2 * ch, 2 * ch + 1
                e_list.append(op(a_up, a_up) - op(a_dn, a_dn) + I_m)
                v_list.append(op(i_up, a_up) + op(a_up, i_up) - op(i_dn, a_dn) - op(a_dn, i_dn))
                d_list.append(op(a_up, a_dn) + op(a_dn, a_up))
            self.bath_eps_ops[blk] = e_list; self.bath_V_ops[blk] = v_list; self.bath_D_ops[blk] = d_list

        self.cdag = {}
        for nt, p in self.blocks:
            if (nt + 1) not in self.nt_list:
                continue
            self.cdag[(nt, p)] = [
                build_create_op(self.basis[(nt, p)], self.basis[(nt + 1, p if i < 4 else 1 - p)], i)
                for i in range(8)
            ]

    def build_H_block(self, blk, mu_x, mu_z, eps_bath, V_bath, D_bath):
        H = self.H_int[blk] + self.H_tperp[blk] - mu_x * self.N_x_op[blk] - mu_z * self.N_z_op[blk]
        for idx in range(len(self.bath_bits)):
            if abs(eps_bath[idx]) > 1e-14:
                H = H + eps_bath[idx] * self.bath_eps_ops[blk][idx]
            if abs(V_bath[idx]) > 1e-14:
                H = H + V_bath[idx] * self.bath_V_ops[blk][idx]
            if abs(D_bath[idx]) > 1e-14:
                H = H + D_bath[idx] * self.bath_D_ops[blk][idx]
        return H

    def _lanczos_cf(self, H, v0, E0, wn, sign=+1.0, n_steps=55):
        norm0 = float(np.linalg.norm(v0))
        if norm0 < 1e-14:
            return np.zeros(len(wn), dtype=np.complex128)
        q_prev = np.zeros_like(v0); q = v0 / norm0
        alphas, betas = [], []
        m_max = min(n_steps, len(v0))
        for m in range(m_max):
            w = H @ q
            if m > 0:
                w = w - betas[-1] * q_prev
            a = float(np.dot(q, w)); alphas.append(a); w = w - a * q
            b = float(np.linalg.norm(w))
            if b < 1e-12 or m == m_max - 1:
                break
            betas.append(b); q_prev = q; q = w / b
        m = len(alphas)
        Tmat = np.diag(alphas)
        if m > 1:
            off = np.array(betas[:m - 1]); Tmat += np.diag(off, 1) + np.diag(off, -1)
        evals, evecs = eigh(Tmat)
        weights = (norm0 ** 2) * (evecs[0, :] ** 2)
        return weights @ (1.0 / (1j * wn[None, :] - sign * (evals[:, None] - E0)))

    def solve_lanczos_T0(self, mu_x, mu_z, eps_bath, V_bath, D_bath, wn, n_steps=55, eig_tol=1e-10, channels=None):
        nt = self.N_orb
        E_best = np.inf; p_gs = 0; gs = None
        for p in (0, 1):
            blk = (nt, p)
            H0 = self.build_H_block(blk, mu_x, mu_z, eps_bath, V_bath, D_bath)
            v0 = self._last_gs.get(blk, None)
            w, v = eigsh(H0, k=1, which='SA', v0=v0, tol=eig_tol)
            e0, vec0 = float(w[0]), v[:, 0]
            self._last_gs[blk] = vec0
            if e0 < E_best:
                E_best = e0; p_gs = p; gs = vec0
        blk0 = (nt, p_gs)
        n_x = float(gs @ (self.N_x_op[blk0] @ gs)) / 2.0
        n_z = float(gs @ (self.N_z_op[blk0] @ gs)) / 2.0
        pairs = [float(gs @ (self.Pair_op[blk0][ch] @ gs)) for ch in range(4)]
        s1s2_x = float(gs @ (self.S1S2_x[blk0] @ gs))
        s1s2_z = float(gs @ (self.S1S2_z[blk0] @ gs))

        G_imp = np.zeros((4, 2, 2, len(wn)), dtype=np.complex128)
        Hp_c, Hm_c = {}, {}
        ch_list = range(4) if channels is None else channels
        for ch in ch_list:
            p_ex = p_gs if ch < 2 else (1 - p_gs)
            if p_ex not in Hp_c:
                Hp_c[p_ex] = self.build_H_block((nt + 1, p_ex), mu_x, mu_z, eps_bath, V_bath, D_bath)
                Hm_c[p_ex] = self.build_H_block((nt - 1, p_ex), mu_x, mu_z, eps_bath, V_bath, D_bath)
            Hp, Hm = Hp_c[p_ex], Hm_c[p_ex]
            i0, i1 = 2 * ch, 2 * ch + 1
            p0 = self.cdag[blk0][i0] @ gs; p1 = self.cdag[blk0][i1] @ gs
            h0 = self.cdag[(nt - 1, p_ex)][i0].T @ gs; h1 = self.cdag[(nt - 1, p_ex)][i1].T @ gs
            g00 = self._lanczos_cf(Hp, p0, E_best, wn, +1.0, n_steps) + self._lanczos_cf(Hm, h0, E_best, wn, -1.0, n_steps)
            g11 = self._lanczos_cf(Hp, p1, E_best, wn, +1.0, n_steps) + self._lanczos_cf(Hm, h1, E_best, wn, -1.0, n_steps)
            g01 = 0.5 * (self._lanczos_cf(Hp, p0 + p1, E_best, wn, +1.0, n_steps)
                         + self._lanczos_cf(Hm, h0 + h1, E_best, wn, -1.0, n_steps) - g00 - g11)
            G_imp[ch, 0, 0] = g00; G_imp[ch, 1, 1] = g11; G_imp[ch, 0, 1] = g01; G_imp[ch, 1, 0] = g01
        return G_imp, {
            'n_x': n_x, 'n_z': n_z, 'delta_z': 1.0 - n_z,
            'phi_x_spm': 0.25 * (pairs[0] - pairs[2]),
            'phi_z_spm': 0.25 * (pairs[1] - pairs[3]),
            'phi_x_on': 0.25 * (pairs[0] + pairs[2]),
            'phi_z_on': 0.25 * (pairs[1] + pairs[3]),
            'S1S2_x': s1s2_x, 'S1S2_z': s1s2_z,
        }


def run_kanamori_V0_nbx2(J_H_frac, U=7.0, U_p_override=None, t_perp=0.80, tp=-0.15,
                         T=0.015, nw=64, nk=32, target_nx=0.60, target_nz=1.00,
                         seed_D=0.08, max_iter=55, tol=1e-4, mix=0.5, solver=None):
    """
    Artifact-free 1x4-orbital full Kanamori-Hubbard ED-CDMFT in the V=0, t_z=0
    SC I limit (Delta_z == 0 identically, n_bx=2 bath sites per parity channel on d_{x^2-y^2},
    n_bz=0, max block dim=6,470). Exploits exact layer-parity symmetry G_{x,-} = tau_z G_{x,+} tau_z.
    """
    J_H = float(J_H_frac) * float(U)
    U_p = float(U_p_override) if U_p_override is not None else (float(U) - 2.0 * J_H)
    wn = (2 * np.arange(nw) + 1) * np.pi * T
    eps_x, _, _, wk = make_bz_grid_2orb(nk=nk, t=1.0, tp=tp, tpp=0.0, mu=0.0)
    if solver is None:
        solver = FourOrbKanamoriSolver(n_bx=2, n_bz=0, U_x=U, U_z=U, U_p=U_p, J_H=J_H, t_perp=t_perp)

    ep = np.array([-0.8, 1.4]); vp = np.array([0.8, 1.0]); dp = np.array([+seed_D, +seed_D])
    em, vm, dm = ep.copy(), vp.copy(), -dp.copy()
    mx = -1.2 + 0.5 * U * target_nx + (2.0 * U_p - J_H) * (0.5 * target_nz)
    mz = 0.5 * U * target_nz + (2.0 * U_p - J_H) * (0.5 * target_nx)

    Delta_old = None
    diff = 1.0
    cost = 0.0
    for it in range(max_iter):
        G_imp, obs = solver.solve_lanczos_T0(
            mx, mz, np.concatenate([ep, em]), np.concatenate([vp, vm]), np.concatenate([dp, dm]),
            wn, channels=(0,)
        )
        Db = bath_hybridization(wn, ep, vp, dp)
        G0i00 = 1j * wn + mx - Db[0, 0]
        G0i11 = 1j * wn - mx - Db[1, 1]
        G0i01 = -Db[0, 1]
        g00, g01, g11 = G_imp[0, 0, 0], G_imp[0, 0, 1], G_imp[0, 1, 1]
        detG = g00 * g11 - g01 * g01
        S00 = G0i00 - g11 / detG
        S11 = G0i11 - g00 / detG
        S01 = G0i01 + g01 / detG

        if 1 <= it < 20:
            mx += float(np.clip(1.5 * (target_nx - obs['n_x']), -0.4, 0.4))
            mz += float(np.clip(1.5 * (target_nz - obs['n_z']), -0.4, 0.4))

        M11 = (1j * wn + mx - S00)[:, None] - eps_x[None, :]
        M22 = (1j * wn - mx - S11)[:, None] + eps_x[None, :]
        M12 = (-S01)[:, None]
        detM = M11 * M22 - M12 * M12
        Gl00 = np.sum(wk[None, :] * (M22 / detM), axis=1)
        Gl11 = np.sum(wk[None, :] * (M11 / detM), axis=1)
        Gl01 = np.sum(wk[None, :] * (-M12 / detM), axis=1)
        detL = Gl00 * Gl11 - Gl01 * Gl01
        Dn = np.zeros((2, 2, nw), dtype=np.complex128)
        Dn[0, 0] = 1j * wn + mx - (Gl11 / detL + S00)
        Dn[1, 1] = 1j * wn - mx - (Gl00 / detL + S11)
        Dn[0, 1] = -(-Gl01 / detL + S01)
        Dn[1, 0] = Dn[0, 1]

        if Delta_old is not None:
            diff = float(np.max(np.abs(Dn - Delta_old)))
            Dtgt = (1.0 - mix) * Delta_old + mix * Dn
        else:
            Dtgt = Dn
        Delta_old = Dtgt.copy()
        ep, vp, dp, cost = fit_bath(wn, Dtgt, ep, vp, dp, allow_sc=True)
        em, vm, dm = ep.copy(), vp.copy(), -dp.copy()
        if diff < tol and it >= 22:
            break

    obs['mu_x'] = mx; obs['mu_z'] = mz
    obs['diff'] = diff; obs['iters'] = it + 1; obs['cost'] = cost
    return obs


# =============================================================================
# VERIFICATION SUITE (ALL 5 PILLARS)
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
    # Vector data extracted from Figure1.eps: e-peak 0.01406 at d=-0.03, d=0: 0.01348,
    # VBS zero [+0.02, +0.05], h-peak 0.01234 at d=+0.14, ratio=1.1394.
    pts = {}
    for d in [-0.07, -0.05, -0.03, 0.00, +0.04, +0.14, +0.18, +0.20]:
        tc, lam, r = find_Tc_dsb(d, V=0.5, U=7.0, J=0.5, mu=-1.44, M=1024, nk=36, T_min=0.004)
        pts[d] = (0.3 * tc, lam, r['Delta'])
        print(f"  2606.04821 Fig.1(a) (J=0.5, U=7) d={d:+.2f}: Tc=0.3*T_BSE={0.3*tc:.5f} (lam={lam:.4f}, Delta={r['Delta']:.4f})", flush=True)
    tc_e, tc_h = pts[-0.05][0], pts[+0.18][0]
    ratio = tc_e / tc_h
    print(f"  Reproduced DSB peaks: Tc^(e,max)={tc_e:.5f} (at d=-0.05; pub 0.01406), "
          f"Tc^(h,max)={tc_h:.5f} (at d=+0.18; pub 0.01234), "
          f"ratio={ratio:.4f} (pub 1.1394; rel diff {abs(ratio-1.1394)/1.1394*100:.2f}%)", flush=True)
    assert abs(ratio - 1.1394) / 1.1394 < 0.02
    assert pts[0.00][0] > 0.010, "d=0 must lie inside electron-doped dome!"
    assert pts[+0.04][0] == 0.0 and pts[+0.04][1] < 0.65, "VBS minimum at delta_d=+0.04!"
    print(f"  [PASS] Pillar 1 verified [{time.time()-T_GLOBAL_START:.1f}s]\n", flush=True)


def verify_pillar2():
    print("=" * 78)
    print("PILLAR 2: ANALYTICAL O(V^2) VBS SHIFT & CONTINUUM LOGARITHMIC BCS TAIL THEOREM")
    print("=" * 78, flush=True)

    for label, Vv, U, J, mu, tp, tpp in [
        ("Asymptotic perturbative (V=0.1, U=20, J=0.5)", 0.1, 20.0, 0.5, -1.44, 0.0, 0.0),
        ("2606.04821 Fig1b (V=0.5, U=20, J=0.3)", 0.5, 20.0, 0.3, -1.44, 0.0, 0.0),
        ("2606.04821 baseline (V=0.5, U=7, J=0.5)", 0.5, 7.0, 0.5, -1.44, 0.0, 0.0),
        ("PH-symmetric NN (V=0.5, U=7, J=0.5, mu=0)", 0.5, 7.0, 0.5, 0.00, 0.0, 0.0),
        ("15 GPa DFT n_c0=0.60 (V=0.5, U=7, J=0.5)", 0.5, 7.0, 0.5, -1.1831, -0.1572, 0.1116),
    ]:
        eps, xi2, w = make_bz_grid(nk=36, t=1.0, tp=tp, tpp=tpp, mu=mu)
        E_bar = 0.5 * U + 1.5 * J
        g2 = (2.0 * Vv) ** 2
        pos = eps > 1e-12; neg = eps < -1e-12; zer = ~(pos | neg)
        nchi2 = float(g2 * (np.sum(w[pos] * xi2[pos] / (E_bar + eps[pos]) ** 2)
                            + 0.5 * np.sum(w[zer] * xi2[zer] / E_bar ** 2)))
        nzeta2 = float(g2 * (np.sum(w[neg] * xi2[neg] / (E_bar + np.abs(eps[neg])) ** 2)
                             + 0.5 * np.sum(w[zer] * xi2[zer] / E_bar ** 2)))
        d_ana = nchi2 - nzeta2
        s = DSBSolver(T=0.015, V=Vv, U=U, J=J, mu=mu, M=1024 if U < 15 else 2048, nk=36, tp=tp, tpp=tpp)
        r = s.solve(delta_d=d_ana, max_iter=150, tol=1e-8, mix=0.4)
        print(f"  VBS shift {label:44s}: ana d={d_ana:+.6f} (nchi2={nchi2:.6f}, nzeta2={nzeta2:.6f}) | "
              f"DSB: nchi={r['n_chi']:.6f}, nzeta={r['n_zeta']:.6f}, mup={r['mup']:.4f}", flush=True)
        if Vv == 0.1 and U == 20.0:
            assert abs(r['n_chi'] - nchi2) / nchi2 < 1e-3
            assert abs(r['mup'] - 0.5 * U) / (0.5 * U) < 5e-3
        elif abs(mu) < 1e-9:
            assert abs(d_ana) < 1e-12 and abs(r['mup'] - 0.5 * U) < 1e-8
        else:
            assert d_ana > 0 and r['n_chi'] > r['n_zeta']

    fine_nn = make_bz_grid(nk=256, t=1.0, mu=-1.44)
    ef, xf, wf = fine_nn
    lam_list = []
    K00_val = alpha_val = ReS0_val = 0.0
    for T, M in [(0.016, 1024), (0.008, 1024), (0.004, 2048), (0.002, 4096)]:
        s = DSBSolver(T=T, V=0.5, U=7.0, J=0.5, mu=-1.44, M=M, nk=36)
        r = s.solve(delta_d=0.04, max_iter=150, tol=1e-6, mix=0.4)
        lc = s.bse_eigenvalue(r, fine_grid=fine_nn, Omega_cut=1.5)
        K00 = float(2.0 * (s.g ** 4) * T * np.sum((r['Fb'].real ** 2) * (np.abs(r['Gchi']) ** 2 + np.abs(r['Gzeta']) ** 2)))
        alpha = float(-r['Sig_c'][0].imag / (np.pi * T))
        ReS0 = float(r['Sig_c'][0].real)
        K00_val, alpha_val, ReS0_val = K00, alpha, ReS0
        lam_list.append((T, lc))
        print(f"  VBS continuum-k T={T:.4f} (M={M:4d}): lam_BSE={lc:.5f}, K(0,0)={K00:.5f}, -ImSc(w0)/w0={alpha:.5f}", flush=True)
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
    print("PILLAR 3: DSB SENSITIVITY TO 15 GPa DFT DISPERSION, J_eff(delta_d), & J_c(U=7)")
    print("=" * 78, flush=True)

    tp_dft = -0.0755 / 0.4804   # -0.15716
    tpp_dft = +0.0536 / 0.4804  # +0.11157
    def bare_nc(mu_v):
        ec, _, w = make_bz_grid(nk=64, t=1.0, tp=tp_dft, tpp=tpp_dft, mu=mu_v)
        return float(2.0 * np.sum(w * (ec < 0.0)))

    mu_map = {}
    for nc0 in [0.50, 0.60, 0.75]:
        mu_v = brentq(lambda m: bare_nc(m) - nc0, -2.5, 0.5, xtol=1e-4)
        mu_map[nc0] = mu_v
        E_vhs = 4.0 * tp_dft - 4.0 * tpp_dft - mu_v
        tc_e_pts = {d: find_Tc_dsb(d, V=0.5, U=7.0, J=0.5, mu=mu_v, tp=tp_dft, tpp=tpp_dft)[0] * 0.3
                    for d in [-0.07, -0.05]}
        tc_v = find_Tc_dsb(+0.04, V=0.5, U=7.0, J=0.5, mu=mu_v, tp=tp_dft, tpp=tpp_dft)[0] * 0.3
        tc_h_pts = {d: find_Tc_dsb(d, V=0.5, U=7.0, J=0.5, mu=mu_v, tp=tp_dft, tpp=tpp_dft)[0] * 0.3
                    for d in [+0.10, +0.12, +0.14]}
        de_max, tc_e = max(tc_e_pts.items(), key=lambda kv: kv[1])
        dh_max, tc_h = max(tc_h_pts.items(), key=lambda kv: kv[1])
        print(f"  15 GPa DFT n_c0={nc0:.2f} (mu={mu_v:+.4f}, E_VHS={E_vhs:+.4f}t): "
              f"Tc_e_max={tc_e:.5f} (d={de_max:+.2f}), Tc(+0.04)={tc_v:.5f} (GAP CLOSED!), "
              f"Tc_h_max={tc_h:.5f} (d={dh_max:+.2f}), ratio={tc_e/tc_h:.4f}", flush=True)
        assert tc_v > 0.009, "15 GPa DFT dispersion must close the VBS gap at J=0.5, U=7!"

    # 3B. Doping-renormalized J_eff = 0.5 * (1 - |delta_d|)^2 (true peaks on both domes)
    tc_e_ren = find_Tc_dsb(-0.03, V=0.5, U=7.0, J=0.5 * (1 - 0.03) ** 2, mu=-1.44)[0] * 0.3
    tc_h_ren_pts = {d: find_Tc_dsb(d, V=0.5, U=7.0, J=0.5 * (1 - abs(d)) ** 2, mu=-1.44)[0] * 0.3
                    for d in [+0.14, +0.16]}
    dh_ren, tc_h_ren = max(tc_h_ren_pts.items(), key=lambda kv: kv[1])
    print(f"  Baseline NN + J_eff=0.5(1-|d|)^2: Tc(-0.03)={tc_e_ren:.5f}, Tc({dh_ren:+.2f})={tc_h_ren:.5f}, "
          f"ratio={tc_e_ren/tc_h_ren:.4f} (boosted from 1.139!)", flush=True)
    assert tc_e_ren / tc_h_ren > 1.30

    # 3C. Continuum-k J_c(U=7, T=0.003) jump: NN vs 15 GPa DFT (n_c0=0.60)
    mu_060 = mu_map[0.60]
    fine_nn = make_bz_grid(nk=256, t=1.0, mu=-1.44)
    fine_dft = make_bz_grid(nk=256, t=1.0, tp=tp_dft, tpp=tpp_dft, mu=mu_060)
    s_nn_lo = DSBSolver(T=0.003, V=0.5, U=7.0, J=0.22, mu=-1.44, M=2048, nk=36)
    l_nn_lo = s_nn_lo.bse_eigenvalue(s_nn_lo.solve(delta_d=0.045, max_iter=150, tol=1e-6), fine_grid=fine_nn, Omega_cut=1.5)
    s_nn_m1 = DSBSolver(T=0.003, V=0.5, U=7.0, J=0.264, mu=-1.44, M=2048, nk=36)
    l_nn_m1 = s_nn_m1.bse_eigenvalue(s_nn_m1.solve(delta_d=0.045, max_iter=150, tol=1e-6), fine_grid=fine_nn, Omega_cut=1.5)
    s_nn_m2 = DSBSolver(T=0.003, V=0.5, U=7.0, J=0.266, mu=-1.44, M=2048, nk=36)
    l_nn_m2 = s_nn_m2.bse_eigenvalue(s_nn_m2.solve(delta_d=0.045, max_iter=150, tol=1e-6), fine_grid=fine_nn, Omega_cut=1.5)
    jc_nn = 0.264 + (1.0 - l_nn_m1) / (l_nn_m2 - l_nn_m1) * (0.266 - 0.264)
    s_nn_hi = DSBSolver(T=0.003, V=0.5, U=7.0, J=0.30, mu=-1.44, M=2048, nk=36)
    l_nn_hi = s_nn_hi.bse_eigenvalue(s_nn_hi.solve(delta_d=0.045, max_iter=150, tol=1e-6), fine_grid=fine_nn, Omega_cut=1.5)
    s_dft_hi = DSBSolver(T=0.003, V=0.5, U=7.0, J=1.40, mu=mu_060, M=2048, nk=36, tp=tp_dft, tpp=tpp_dft)
    l_dft_hi = s_dft_hi.bse_eigenvalue(s_dft_hi.solve(delta_d=0.045, max_iter=150, tol=1e-6), fine_grid=fine_dft, Omega_cut=1.5)
    jc_ratio_lb = 1.40 / jc_nn
    print(f"  Continuum-k J_c(U=7, T=0.003): NN lam(J=0.22)={l_nn_lo:.4f} > lam(0.264)={l_nn_m1:.4f} > 1 > "
          f"lam(0.266)={l_nn_m2:.4f} > lam(0.30)={l_nn_hi:.4f} (Jc={jc_nn:.4f}); "
          f"15GPa DFT lam(J=1.40)={l_dft_hi:.4f} > 1 (Jc > 1.40, >{jc_ratio_lb:.2f}x larger!)", flush=True)
    assert l_nn_lo > l_nn_m1 > 1.0 > l_nn_m2 > l_nn_hi and l_dft_hi > 1.0 and jc_ratio_lb > 5.28
    print(f"  [PASS] Pillar 3 verified [{time.time()-T_GLOBAL_START:.1f}s]\n", flush=True)


def verify_pillar4():
    print("=" * 78)
    print("PILLAR 4: ED-CDMFT UNIT TESTS (2-ORB DIMER & 4-ORB KANAMORI) & PH DUALITY")
    print("=" * 78, flush=True)

    wn = (2 * np.arange(32) + 1) * np.pi * 0.02
    eb = np.array([-0.5, 1.2, -0.3, 1.4])
    vb = np.array([0.4, 0.6, 0.35, 0.55])
    db = np.array([0.15, -0.08, -0.12, 0.09])

    # 4A. Non-interacting 2-orbital Nambu G_imp vs exact 2x2 inverse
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
    print(f"  4A. Non-interacting 2-orb Nambu G_imp max err: {max_err_0:.2e}", flush=True)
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
        gap_ed = float(e_t1[0] - min(e_p0[0], e_p1[0]))
        print(f"  4B. Atomic dimer {lbl:25s}: gap_ED={gap_ed:.8f}, exact={gap_ex:.8f}, err={abs(gap_ed-gap_ex):.2e}", flush=True)
        assert abs(gap_ed - gap_ex) < 1e-12

    # 4C. Interacting Lanczos T=0 vs full Lehmann beta=200 + nt_window=3 vs ALL-4096-state check at T=0.068
    sf_all_A = DimerImpuritySolver(n_b=2, U=7.0, t_perp=0.0, J_ex=0.5, mode='full', nt_window=None)
    sf_all_B = DimerImpuritySolver(n_b=2, U=7.0, t_perp=tp_05, J_ex=0.0, mode='full', nt_window=None)
    for lbl, tp_v, J_v, sf in [("Model A (J=0.5)", 0.0, 0.5, sf_all_A), ("Model B (tp=0.9354)", tp_05, 0.0, sf_all_B)]:
        sl = DimerImpuritySolver(n_b=2, U=7.0, t_perp=tp_v, J_ex=J_v, mode='lanczos')
        Gf, _ = sf.solve_full_lehmann(2.5, eb, vb, db, wn, beta=200.0, cut=1e-13)
        Gl, _ = sl.solve_lanczos_T0(2.5, eb, vb, db, wn)
        err = float(np.max(np.abs(Gf - Gl)))
        Gf0, _ = sf.solve_full_lehmann(2.5, eb, vb, np.zeros_like(db), wn, beta=200.0, cut=1e-13)
        Gl0, _ = sl.solve_lanczos_T0(2.5, eb, vb, np.zeros_like(db), wn)
        err0 = float(np.max(np.abs(Gf0 - Gl0)))
        print(f"  4C. Interacting Lanczos vs full Lehmann ({lbl}): max err={err:.2e} (normal D=0 err={err0:.2e})", flush=True)
        assert err < 1e-11 and err0 < 1e-11
    sf_w3 = DimerImpuritySolver(n_b=2, U=7.0, t_perp=0.0, J_ex=0.5, mode='full', nt_window=3)
    wn68 = (2 * np.arange(64) + 1) * np.pi * 0.068
    eb_s = np.array([-0.6, 1.5, -0.6, 1.5]); vb_s = np.array([0.45, 0.70, 0.45, 0.70]); db_s = np.array([0.02, 0.01, -0.02, -0.01])
    G_all, _ = sf_all_A.solve_full_lehmann(5.75, eb_s, vb_s, db_s, wn68, 1.0 / 0.068, cut=1e-12)
    G_w3, _ = sf_w3.solve_full_lehmann(5.75, eb_s, vb_s, db_s, wn68, 1.0 / 0.068, cut=1e-10)
    err_w3 = float(np.max(np.abs(G_all - G_w3)))
    print(f"  4C. Full Lehmann T=0.068 (nt_window=3, cut=1e-10 vs ALL 4096 states, cut=1e-12): max err={err_w3:.2e}", flush=True)
    assert err_w3 < 2e-8

    # 4D. Exact Many-Body PH Duality in non-perturbative ED-CDMFT at mu_c = 0 (Model A, n_b=3)
    solA3 = DimerImpuritySolver(n_b=3, U=7.0, t_perp=0.0, J_ex=0.5, mode='lanczos')
    r_h = run_ed_cdmft(1.5, V=0.5, U=7.0, t_perp=0.0, J_ex=0.5, mu_c=0.0, T=0.015, n_b=3, mode='lanczos', max_iter=35, tol=2e-4, solver=solA3)
    r_e = run_ed_cdmft(5.5, V=0.5, U=7.0, t_perp=0.0, J_ex=0.5, mu_c=0.0, T=0.015, n_b=3, mode='lanczos', max_iter=35, tol=2e-4, solver=solA3)
    r_0 = run_ed_cdmft(3.5, V=0.5, U=7.0, t_perp=0.0, J_ex=0.5, mu_c=0.0, T=0.015, n_b=3, mode='lanczos', max_iter=35, tol=2e-4, solver=solA3)
    print(f"  4D. Many-body ED-CDMFT PH duality (mu_c=0): "
          f"mu_d=1.5 (d={r_h['delta_d']:+.4f}, |phi_d|={abs(r_h['phi_spm']):.5f}) <-> "
          f"mu_d=5.5 (d={r_e['delta_d']:+.4f}, |phi_d|={abs(r_e['phi_spm']):.5f}); "
          f"mu_d=3.5 (d={r_0['delta_d']:+.4f}, |phi_d|={abs(r_0['phi_spm']):.5f}, VBS closed!)", flush=True)
    assert abs(r_h['delta_d'] + r_e['delta_d']) < 3e-4 and abs(abs(r_h['phi_spm']) - abs(r_e['phi_spm'])) < 3e-4
    assert abs(r_0['phi_spm']) > 0.025

    # 4E. 1x4-orbital Kanamori-Hubbard atomic multiplets, SU(2)_spin x SO(2)_orb invariance, & non-int Nambu G_imp
    U_k, JH_k = 7.0, 1.4
    H256, _, _ = build_kanamori_256(U_x=U_k, U_z=U_k, U_p=U_k - 2 * JH_k, J_H=JH_k, full_kanamori=True)
    fd = [_fop_256(i, True) for i in range(8)]; fa = [_fop_256(i, False) for i in range(8)]
    I256 = np.eye(256)
    N_phys = sum(fd[2 * m] @ fa[2 * m] + I256 - fd[2 * m + 1] @ fa[2 * m + 1] for m in range(4))
    idx2 = np.nonzero(np.round(np.diag(N_phys)).astype(int) == 2)[0]
    w2 = np.sort(eigh(H256[np.ix_(idx2, idx2)], eigvals_only=True))
    exp2 = np.sort([0.0] * 16 + [U_k - 3 * JH_k] * 6 + [U_k - JH_k] * 4 + [U_k + JH_k] * 2)
    err_kan = float(np.max(np.abs(w2 - exp2)))
    # Verify exact SU(2)_spin x SO(2)_orb commutators on layer 1
    s2 = 1.0 / np.sqrt(2.0)
    c1xu, c1xd = s2 * (fa[0] + fa[4]), s2 * (fd[1] + fd[5])
    c1zu, c1zd = s2 * (fa[2] + fa[6]), s2 * (fd[3] + fd[7])
    Sp1 = c1xu.T @ c1xd + c1zu.T @ c1zd
    Sz1 = 0.5 * (c1xu.T @ c1xu - c1xd.T @ c1xd + c1zu.T @ c1zu - c1zd.T @ c1zd)
    iLy1 = (c1xu.T @ c1zu - c1zu.T @ c1xu) + (c1xd.T @ c1zd - c1zd.T @ c1xd)
    err_rot = max(float(np.max(np.abs(H256 @ op - op @ H256))) for op in (Sp1, Sz1, iLy1))
    sol4_0 = FourOrbKanamoriSolver(n_bx=1, n_bz=1, U_x=0.0, U_z=0.0, U_p=0.0, J_H=0.0, t_perp=0.8)
    eb4 = np.array([0.4, -0.3, 0.5, 0.7]); vb4 = np.array([0.8, 0.5, 0.7, 0.6]); db4 = np.array([0.12, 0.09, -0.11, -0.07])
    G4_ed, _ = sol4_0.solve_lanczos_T0(0.2, 0.5, eb4, vb4, db4, wn, eig_tol=1e-12)
    err4 = 0.0
    for ch, (mu_v, e0_v) in enumerate([(0.2, 0.0), (0.5, -0.8), (0.2, 0.0), (0.5, +0.8)]):
        D = bath_hybridization(wn, eb4[ch:ch + 1], vb4[ch:ch + 1], db4[ch:ch + 1])
        G0i = np.zeros((2, 2, len(wn)), dtype=np.complex128)
        G0i[0, 0] = 1j * wn + mu_v - e0_v - D[0, 0]; G0i[1, 1] = 1j * wn - mu_v + e0_v - D[1, 1]
        G0i[0, 1] = -D[0, 1]; G0i[1, 0] = -D[1, 0]
        det = G0i[0, 0] * G0i[1, 1] - G0i[0, 1] ** 2
        G_ex = np.array([[G0i[1, 1], -G0i[0, 1]], [-G0i[1, 0], G0i[0, 0]]]) / det
        err4 = max(err4, float(np.max(np.abs(G4_ed[ch] - G_ex))))
    print(f"  4E. 4-orb Kanamori multiplets (^3A2={U_k-3*JH_k:.1f}, ^1E={U_k-JH_k:.1f}, ^1A1={U_k+JH_k:.1f}) err={err_kan:.2e}; "
          f"SU(2)xSO(2) comm err={err_rot:.2e}; non-int 4-orb Nambu G_imp err={err4:.2e}", flush=True)
    assert err_kan < 1e-13 and err_rot < 1e-13 and err4 < 1e-10
    # 4F. Decoupled-layer repulsive Hubbard bath-size sanity check (n_b=1 spurious artifact vs n_b=2 exact zero)
    sol_dec1 = DimerImpuritySolver(n_b=1, U=7.0, t_perp=0.0, J_ex=0.0, mode='lanczos')
    r_dec1 = run_ed_cdmft(-0.14, V=0.0, U=7.0, t_perp=0.0, J_ex=0.0, mu_c=-1.2, tz=1.0, tzp=-0.15,
                          T=0.015, n_b=1, mode='lanczos', max_iter=35, tol=1e-5, seed_D=0.01, solver=sol_dec1)
    sol_dec2 = DimerImpuritySolver(n_b=2, U=7.0, t_perp=0.0, J_ex=0.0, mode='lanczos')
    r_dec2 = run_ed_cdmft(-0.14, V=0.0, U=7.0, t_perp=0.0, J_ex=0.0, mu_c=-1.2, tz=1.0, tzp=-0.15,
                          T=0.015, n_b=2, mode='lanczos', max_iter=35, tol=1e-5, seed_D=0.01, solver=sol_dec2)
    print(f"  4F. Decoupled-layer Hubbard control (U=7, t_perp=0, J=0, V=0): "
          f"n_b=1 spurious |Phi_spm|={abs(r_dec1['phi_spm']):.5f} (cost={r_dec1['fit_cost'][0]:.2f}) vs "
          f"n_b=2 artifact-free |Phi_spm|={abs(r_dec2['phi_spm']):.6f} (cost={r_dec2['fit_cost'][0]:.2f})", flush=True)
    assert abs(r_dec1['phi_spm']) > 0.05 and abs(r_dec2['phi_spm']) < 1e-6
    print(f"  [PASS] Pillar 4 verified [{time.time()-T_GLOBAL_START:.1f}s]\n", flush=True)
    return solA3, sf_w3


def verify_pillar5(solA3, solA2):
    print("=" * 78)
    print("PILLAR 5: NON-PERTURBATIVE ED-CDMFT ACROSS MODELS A, B, C (J_H=0) & D (J_H>0)")
    print("=" * 78, flush=True)

    # -------------------------------------------------------------------------
    # 5A-1. Model A dense doping scans on BOTH hole & electron domes (n_b=3, T=0.015)
    # -------------------------------------------------------------------------
    print("  --- 5A-1. Model A Dense Doping Scans (t-V-J-U, U=7, J=0.5, mu_c=-1.44, n_b=3, T=0.015) ---", flush=True)
    resA = {}
    # Hole dome scan (from mu_d=0.50 down through both hole peaks to 0.00)
    bath = None
    for md in [0.50, 0.25, 0.18, 0.14, 0.10, 0.04, 0.00]:
        r = run_ed_cdmft(md, V=0.5, U=7.0, t_perp=0.0, J_ex=0.5, mu_c=-1.44, T=0.015, n_b=3, mode='lanczos',
                         max_iter=70, tol=3e-5, solver=solA3, init_bath=bath)
        bath = r['bath']; resA[md] = r
        print(f"    [Hole] mu_d={md:5.2f} | d_d={r['delta_d']:+.5f} | |Phi_d|={abs(r['phi_spm']):.5f} "
              f"|Phi_c|={abs(r['phi_c_spm']):.5f} |Phi_on|={abs(r['phi_onsite']):.1e} S1S2={r['S1S2']:+.4f} it={r['iters']:2d}", flush=True)
    # VBS gap points
    bath = None
    for md in [1.40, 2.50, 3.40]:
        r = run_ed_cdmft(md, V=0.5, U=7.0, t_perp=0.0, J_ex=0.5, mu_c=-1.44, T=0.015, n_b=3, mode='lanczos',
                         max_iter=70, tol=1e-4, mix=0.65, seed_D=0.04, solver=solA3, init_bath=bath)
        bath = r['bath']; resA[md] = r
        print(f"    [VBS ] mu_d={md:5.2f} | d_d={r['delta_d']:+.5f} | |Phi_d|={abs(r['phi_spm']):.5f} "
              f"|Phi_c|={abs(r['phi_c_spm']):.5f} S1S2={r['S1S2']:+.4f} it={r['iters']:2d}", flush=True)
    # Electron dome scan (across d_d~0, |Phi_c| peak at 5.20, and |Phi_d| peak at 6.69)
    bath = None
    for md in [4.50, 5.00, 5.20, 5.50, 6.00, 6.60, 6.69, 6.80]:
        r = run_ed_cdmft(md, V=0.5, U=7.0, t_perp=0.0, J_ex=0.5, mu_c=-1.44, T=0.015, n_b=3, mode='lanczos',
                         max_iter=70, tol=3e-5, solver=solA3, init_bath=bath)
        bath = r['bath']; resA[md] = r
        print(f"    [Elec] mu_d={md:5.2f} | d_d={r['delta_d']:+.5f} | |Phi_d|={abs(r['phi_spm']):.5f} "
              f"|Phi_c|={abs(r['phi_c_spm']):.5f} |Phi_on|={abs(r['phi_onsite']):.1e} S1S2={r['S1S2']:+.4f} it={r['iters']:2d}", flush=True)

    hc_max = abs(resA[0.14]['phi_c_spm'])
    ec_max = abs(resA[5.20]['phi_c_spm'])
    hd_max = abs(resA[0.10]['phi_spm'])
    ed_max = abs(resA[6.69]['phi_spm'])
    print(f"    Model A (n_b=3, T=0.015) DENSE PEAK RATIOS: "
          f"|Phi_c|^(e,max)/|Phi_c|^(h,max) = {ec_max:.5f}/{hc_max:.5f} = {ec_max/hc_max:.4f}; "
          f"|Phi_d|^(e,max)/|Phi_d|^(h,max) = {ed_max:.5f}/{hd_max:.5f} = {ed_max/hd_max:.4f}", flush=True)
    assert 1.70 < ec_max / hc_max < 1.82 and 1.24 < ed_max / hd_max < 1.33
    assert all(abs(resA[md]['phi_spm']) < 1e-4 for md in [1.40, 2.50, 3.40])
    assert abs(resA[4.50]['phi_spm']) > 0.015 and abs(resA[4.50]['delta_d']) < 0.01
    assert all(abs(r['phi_onsite']) < 1e-6 for r in resA.values())

    # Bath-size comparison n_b=2 vs n_b=3 at both |Phi_c| peaks (T=0.015)
    rA2_h = run_ed_cdmft(0.14, V=0.5, U=7.0, t_perp=0.0, J_ex=0.5, mu_c=-1.44, T=0.015, n_b=2, mode='full',
                         max_iter=55, tol=5e-5, solver=solA2)
    rA2_e = run_ed_cdmft(5.20, V=0.5, U=7.0, t_perp=0.0, J_ex=0.5, mu_c=-1.44, T=0.015, n_b=2, mode='full',
                         max_iter=55, tol=5e-5, solver=solA2)
    print(f"    Model A n_b=2 vs n_b=3 check (T=0.015): "
          f"mu_d=0.14 |Phi_c|={abs(rA2_h['phi_c_spm']):.5f} (n_b=3: {hc_max:.5f}), "
          f"mu_d=5.20 |Phi_c|={abs(rA2_e['phi_c_spm']):.5f} (n_b=3: {ec_max:.5f}), "
          f"n_b=2 ratio={abs(rA2_e['phi_c_spm'])/abs(rA2_h['phi_c_spm']):.4f}", flush=True)

    # Dome merger at J=0.25
    solA_w = DimerImpuritySolver(n_b=3, U=7.0, t_perp=0.0, J_ex=0.25, mode='lanczos')
    r_merge = run_ed_cdmft(2.4, V=0.5, U=7.0, t_perp=0.0, J_ex=0.25, mu_c=-1.44, T=0.015, n_b=3, mode='lanczos',
                           max_iter=55, tol=1e-4, solver=solA_w)
    print(f"    Model A J=0.25 at VBS center (mu_d=2.4, d_d={r_merge['delta_d']:+.4f}): |Phi_d|={abs(r_merge['phi_spm']):.5f} > 0 (MERGED!)", flush=True)
    assert abs(r_merge['phi_spm']) > 3e-3

    # -------------------------------------------------------------------------
    # 5A-2. Model A Converged Finite-T Tc(delta_d) Across BOTH Domes (n_b=2 Full Lehmann)
    # -------------------------------------------------------------------------
    print(f"\n  --- 5A-2. Model A Converged Finite-T Tc(delta_d) Across BOTH Domes (n_b=2 Full Lehmann, nt_window=3) --- [{time.time()-T_GLOBAL_START:.1f}s]", flush=True)
    tc_specs = [
        ("Hole", 0.00, 0.042, 0.049),
        ("Hole", 0.10, 0.060, 0.066),
        ("Hole", 0.16, 0.064, 0.068),
        ("Hole", 0.19, 0.063, 0.068),
        ("Hole", 0.50, 0.038, 0.044),
        ("Elec", 4.60, 0.046, 0.053),
        ("Elec", 5.30, 0.066, 0.072),
        ("Elec", 5.75, 0.069, 0.074),
        ("Elec", 6.30, 0.064, 0.069),
    ]
    tc_res = {}
    bath_norm = {}
    prev_bath = None
    prev_side = None
    for side, md, tlo_i, thi_i in tc_specs:
        if side != prev_side:
            prev_bath = None
        tc, tlo, thi, dd, prev_bath = find_Tc_modelA_secant(md, solA2, tlo_i, thi_i, init_norm_bath=prev_bath)
        prev_side = side
        tc_res[md] = (tc, tlo, thi, dd)
        bath_norm[md] = prev_bath
        print(f"    [{side}] mu_d={md:4.2f} (d_d={dd:+.4f}): Tc = {tc:.5f} (bracket [{tlo:.5f}, {thi:.5f}])", flush=True)
    Tc_h_max = tc_res[0.16][0]
    Tc_e_max = tc_res[5.75][0]
    print(f"    Model A Finite-T Peaks (n_b=2 full Lehmann): Tc^(h,max)={Tc_h_max:.5f} (d_d={tc_res[0.16][3]:+.4f}), "
          f"Tc^(e,max)={Tc_e_max:.5f} (d_d={tc_res[5.75][3]:+.4f}), ratio = {Tc_e_max/Tc_h_max:.4f}", flush=True)
    assert tc_res[0.19][0] > 0.0650, "Reviewer point delta_d~+0.217 must satisfy Tc > 0.065!"
    assert 0.0652 < Tc_h_max < 0.0666, "Hole Tc^max must be ~0.0660 (> 0.065)!"
    assert 0.0710 < Tc_e_max < 0.0724, "Electron Tc^max must be ~0.0717!"
    assert 1.07 < Tc_e_max / Tc_h_max < 1.11

    # Direct verification at T=0.065 (BOTH sides SC!) and T=0.068 (hole peak normal, electron peak SC!)
    r_h65, _, dd_h65, bh65 = seed_growth_rate_modelA(0.16, 0.065, solA2, init_norm_bath=bath_norm[0.16], seed_D=1e-3, n_check=12)
    r_h68, _, dd_h68, _ = seed_growth_rate_modelA(0.16, 0.068, solA2, init_norm_bath=bh65, seed_D=1e-3, n_check=12)
    r_e68, _, dd_e68, be68 = seed_growth_rate_modelA(5.75, 0.068, solA2, init_norm_bath=bath_norm[5.75], seed_D=1e-3, n_check=12)
    op_h65 = run_ed_cdmft(0.16, V=0.5, U=7.0, t_perp=0.0, J_ex=0.5, mu_c=-1.44, T=0.065, n_b=2, mode='full',
                          max_iter=100, tol=1e-4, mix=0.85, seed_D=0.04, solver=solA2, init_bath=bh65)
    op_e68 = run_ed_cdmft(5.75, V=0.5, U=7.0, t_perp=0.0, J_ex=0.5, mu_c=-1.44, T=0.068, n_b=2, mode='full',
                          max_iter=100, tol=1e-4, mix=0.85, seed_D=0.04, solver=solA2, init_bath=be68)
    print(f"    Direct stability check: T=0.065 hole peak (mu_d=0.16, d_d={dd_h65:+.4f}): seed grows (r={r_h65:.4f}>1), converged |Phi_d|={abs(op_h65['phi_spm']):.5f} (it={op_h65['iters']}, diff={op_h65['diff']:.1e})", flush=True)
    print(f"    Direct stability check: T=0.068 hole peak (mu_d=0.16, d_d={dd_h68:+.4f}): seed decays (r={r_h68:.4f}<1); "
          f"elec peak (mu_d=5.75, d_d={dd_e68:+.4f}): seed grows (r={r_e68:.4f}>1), converged |Phi_d|={abs(op_e68['phi_spm']):.5f} (it={op_e68['iters']}, diff={op_e68['diff']:.1e})", flush=True)
    assert r_h65 > 1.0 and abs(op_h65['phi_spm']) > 0.020 and op_h65['diff'] < 1e-4
    assert r_h68 < 1.0 and r_e68 > 1.0 and abs(op_e68['phi_spm']) > 0.030 and op_e68['diff'] < 1e-4

    # -------------------------------------------------------------------------
    # 5B. Model B (actual Eq. (1) of 2606.04821: coherent t_perp restored, J=0, t_z=0)
    # -------------------------------------------------------------------------
    print(f"\n  --- 5B. Model B (coherent t_perp=0.9354 vs 0.60, J=0, t_z=0, n_b=3, T=0.015) --- [{time.time()-T_GLOBAL_START:.1f}s]", flush=True)
    tp_05 = np.sqrt(0.5 * 7.0 / 4.0)
    solB3 = DimerImpuritySolver(n_b=3, U=7.0, t_perp=tp_05, J_ex=0.0, mode='lanczos')
    for md in [1.0, 2.5, 4.5, 5.0]:
        r = run_ed_cdmft(md, V=0.5, U=7.0, t_perp=tp_05, J_ex=0.0, mu_c=-1.44, T=0.015, n_b=3, mode='lanczos',
                         max_iter=45, tol=2e-4, solver=solB3)
        print(f"    t_perp=0.9354 mu_d={md:4.1f} | d_d={r['delta_d']:+.4f} | |Phi_d|={abs(r['phi_spm']):.5f} |Phi_c|={abs(r['phi_c_spm']):.5f} S1S2={r['S1S2']:+.4f}", flush=True)
        assert abs(r['phi_spm']) < 2e-3
    solB6 = DimerImpuritySolver(n_b=3, U=7.0, t_perp=0.60, J_ex=0.0, mode='lanczos')
    for md in [1.0, 4.5]:
        r = run_ed_cdmft(md, V=0.5, U=7.0, t_perp=0.60, J_ex=0.0, mu_c=-1.44, T=0.015, n_b=3, mode='lanczos',
                         max_iter=55, tol=1e-4, solver=solB6)
        print(f"    t_perp=0.6000 mu_d={md:4.1f} | d_d={r['delta_d']:+.4f} | |Phi_d|={abs(r['phi_spm']):.5f} |Phi_c|={abs(r['phi_c_spm']):.5f} (SC restored!)", flush=True)
        assert abs(r['phi_spm']) > 0.007

    # -------------------------------------------------------------------------
    # 5C. Model C (J_H=0, U_x=U_xz=0, U_z=7 dispersive model of 2508.04554 SM Sec. E)
    # -------------------------------------------------------------------------
    print(f"\n  --- 5C. Model C (J_H=0 SC II-only dispersive model, n_b=3, T=0 Lanczos, T_grid=0.015) --- [{time.time()-T_GLOBAL_START:.1f}s]", flush=True)
    kwC = dict(U=7.0, t_perp=0.80, J_ex=0.0, V=0.5, mu_c=-1.20, tp=-0.15, tz=0.25, tzp=0.05)
    solC3 = DimerImpuritySolver(n_b=3, U=7.0, t_perp=0.80, J_ex=0.0, mode='lanczos')
    resC = {}
    bath = None
    w0 = np.pi * 0.015
    for md in [1.75, 1.80, 2.00, 3.60, 4.00, 4.65, 4.95, 5.00, 5.30]:
        r = run_ed_cdmft(md, T=0.015, n_b=3, mode='lanczos', max_iter=65, tol=5e-5, solver=solC3,
                         init_bath=bath if md not in (4.65, 4.95) else None, **kwC)
        bath = r['bath']; resC[md] = r
        S_p0, S_m0 = r['Sigma_0'][0], r['Sigma_0'][1]
        def Ak(eb, Sm):
            M = np.array([[1j * w0 - eb - Sm[0, 0], -Sm[0, 1]], [-Sm[1, 0], 1j * w0 + eb - Sm[1, 1]]])
            return float(-np.linalg.inv(M)[0, 0].imag / np.pi)
        r['A_gam'] = Ak(-0.80 + 0.80 - md, S_p0)
        r['A_del'] = Ak(+0.80 - 1.20 - md, S_m0)
        print(f"    mu_d={md:4.2f} | d_d={r['delta_d']:+.4f} (n_d={r['n_d']:.4f}) | |Phi_d|={abs(r['phi_spm']):.5f} "
              f"|Phi_c|={abs(r['phi_c_spm']):.5f} S1S2={r['S1S2']:+.4f} | A_gam(M)={r['A_gam']:.3f} A_del(G)={r['A_del']:.3f}", flush=True)

    ratio_dC = abs(resC[5.00]['phi_spm']) / abs(resC[1.75]['phi_spm'])
    ratio_cC = abs(resC[4.95]['phi_c_spm']) / abs(resC[2.00]['phi_c_spm'])
    print(f"    Model C (J_H=0) low-T order-parameter ratios: |Phi_d| e/h = {ratio_dC:.4f} < 1, |Phi_c| e/h = {ratio_cC:.4f} < 1", flush=True)
    assert abs(resC[1.75]['phi_spm']) > 0.022 and abs(resC[4.65]['phi_spm']) < 1e-4
    assert abs(resC[5.00]['phi_spm']) > 0.012 and abs(resC[5.30]['phi_spm']) < 1e-4
    assert 0.55 < ratio_dC < 0.63 and 0.19 < ratio_cC < 0.26
    assert resC[1.80]['A_gam'] > 10.0 * resC[1.80]['A_del']
    assert resC[4.00]['A_gam'] < 0.12 and resC[4.00]['A_del'] < 0.12
    assert resC[5.00]['A_del'] > 10.0 * resC[5.00]['A_gam']

    # Model C-DFT15GPa (t_perp=1.3106, consistent n_c0=0.60 mu_c=-1.1831, J_H=0)
    solD15 = DimerImpuritySolver(n_b=3, U=7.0, t_perp=1.3106, J_ex=0.0, mode='lanczos')
    kwD15 = dict(U=7.0, t_perp=1.3106, J_ex=0.0, V=0.4927, mu_c=-1.1831, tp=-0.1572, tpp=0.1116, tz=0.2427, tzp=0.0352)
    rD_h = run_ed_cdmft(1.40, T=0.015, n_b=3, mode='lanczos', max_iter=75, tol=5e-5, mix=0.35, seed_D=0.08, solver=solD15, **kwD15)
    rD_e_list = [run_ed_cdmft(md, T=0.015, n_b=3, mode='lanczos', max_iter=75, tol=5e-5, mix=0.35, seed_D=0.08, solver=solD15, **kwD15)
                 for md in [5.00, 5.20, 5.40]]
    e_str = ", ".join(f"d={r['delta_d']:+.4f}: {abs(r['phi_spm']):.5f}" for r in rD_e_list)
    print(f"    Model C-DFT15GPa (t_perp=1.311, n_c0=0.60, J_H=0): hole (d={rD_h['delta_d']:+.4f}) "
          f"|Phi_d|={abs(rD_h['phi_spm']):.5f} |Phi_c|={abs(rD_h['phi_c_spm']):.5f} (it={rD_h['iters']}, diff={rD_h['diff']:.1e}); "
          f"elec [{e_str}] (e-dome quenched!)", flush=True)
    assert abs(rD_h['phi_spm']) > 0.008 and rD_h['diff'] < 5e-5
    assert all(abs(r['phi_spm']) < 1e-4 and r['diff'] < 5e-5 for r in rD_e_list)

    # -------------------------------------------------------------------------
    # 5D. Model D (1x4-orb FULL Kanamori-Hubbard with J_H >= 0, 2508.04554 Eq. S1,
    #              artifact-free n_bx=2, n_bz=0 V=0, t_z=0 SC I limit)
    # -------------------------------------------------------------------------
    print(f"\n  --- 5D. Model D (1x4-orb Kanamori-Hubbard, V=0, t_z=0 SC I limit, n_bx=2, n_bz=0) --- [{time.time()-T_GLOBAL_START:.1f}s]", flush=True)
    # 5D-1: Null controls at J_H=0 (both U'=0 and U'=7) + monotonic Hund-driven SC I turn-on for J_H=0.10U..0.30U
    res_D = {}
    for label, jf, up_ov, tp_v, sd in [
        ("Null J_H=0, U'=0",   0.00, 0.0, 0.8000, 0.08),
        ("Null J_H=0, U'=7",   0.00, 7.0, 0.8000, 0.08),
        ("SC I J_H=0.10U",     0.10, None, 0.8000, 0.08),
        ("SC I J_H=0.15U",     0.15, None, 0.8000, 0.08),
        ("SC I J_H=0.20U",     0.20, None, 0.8000, 0.08),
        ("SC I J_H=0.20U s01", 0.20, None, 0.8000, 0.01),
        ("SC I J_H=0.30U",     0.30, None, 0.8000, 0.08),
        ("SC I tp=0.60",       0.20, None, 0.6000, 0.08),
        ("SC I tp=1.311 DFT",  0.20, None, 1.3106, 0.08),
    ]:
        r = run_kanamori_V0_nbx2(jf, U=7.0, U_p_override=up_ov, t_perp=tp_v, seed_D=sd)
        res_D[label] = r
        dST = 0.5 * (np.sqrt(49.0 + 16.0 * tp_v ** 2) - 7.0)
        print(f"    [{label:19s}] tp={tp_v:.4f} (dST={dST:.4f}, d_z={r['delta_z']:+.4f}, n_x={r['n_x']:.4f}): "
              f"|Phi_x|={abs(r['phi_x_spm']):.5f} |Phi_x_on|={abs(r['phi_x_on']):.1e} |Phi_z|={abs(r['phi_z_spm']):.5f} "
              f"S1S2_x={r['S1S2_x']:+.4f} S1S2_z={r['S1S2_z']:+.4f} it={r['iters']:2d} diff={r['diff']:.1e} cost={r['cost']:.2f}", flush=True)
    assert all(r['diff'] < 1e-4 and abs(r['delta_z']) < 1e-3 and abs(r['n_x'] - 0.60) < 2e-3 for r in res_D.values())
    # Strict null controls at J_H=0
    assert abs(res_D["Null J_H=0, U'=0"]['phi_x_spm']) < 1e-5 and abs(res_D["Null J_H=0, U'=0"]['S1S2_x']) < 1e-4
    assert abs(res_D["Null J_H=0, U'=7"]['phi_x_spm']) < 1e-5 and abs(res_D["Null J_H=0, U'=7"]['S1S2_x']) < 1e-4
    # Monotonic Hund-driven SC I turn-on + seed independence + pure s^pm
    p10 = abs(res_D["SC I J_H=0.10U"]['phi_x_spm'])
    p15 = abs(res_D["SC I J_H=0.15U"]['phi_x_spm'])
    p20 = abs(res_D["SC I J_H=0.20U"]['phi_x_spm'])
    p20_s01 = abs(res_D["SC I J_H=0.20U s01"]['phi_x_spm'])
    p30 = abs(res_D["SC I J_H=0.30U"]['phi_x_spm'])
    assert 0.010 < p10 < p15 < p20 < p30
    assert abs(p20 - p20_s01) < 2e-4
    assert all(abs(r['phi_z_spm']) < 1e-5 and abs(r['phi_x_on']) < 1e-6 for r in res_D.values())
    # Opposite t_perp trend vs J_H=0 SC II: larger t_perp enhances Hund-driven SC I
    p_tp06 = abs(res_D["SC I tp=0.60"]['phi_x_spm'])
    p_tp13 = abs(res_D["SC I tp=1.311 DFT"]['phi_x_spm'])
    assert p_tp06 < p20 < p_tp13
    print(f"    Model D SC I summary: J_H=0 -> 0.00000; J_H=0.10U..0.30U -> {p10:.5f}..{p30:.5f}; "
          f"t_perp=0.60..1.311 -> {p_tp06:.5f}..{p_tp13:.5f} (ENHANCED, opposite to J_H=0 SC II!)", flush=True)
    print(f"  [PASS] Pillar 5 verified [{time.time()-T_GLOBAL_START:.1f}s]\n", flush=True)


def main():
    verify_pillar1()
    verify_pillar2()
    verify_pillar3()
    solA3, solA2 = verify_pillar4()
    verify_pillar5(solA3, solA2)
    print("=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {time.time() - T_GLOBAL_START:.1f} s!")
    print("=" * 78)


if __name__ == '__main__':
    main()
