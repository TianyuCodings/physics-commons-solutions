#!/usr/bin/env python3
"""
Reproducible production simulation suite for Physics Commons PC-001650 (PC-1650):
"Theoretical prediction of activity-dependent multi-regime energy spectra in wet active polar emulsions"

Solves the 2D incompressible Carenza-Biferale-Gonnella (2020) wet active polar emulsion PDEs
(arXiv:1906.05968) with an exact-Onsager pseudo-spectral ETD-AB2 scheme accelerated with Numba
fused kernels and scipy.fft (pocketfft).

Suites (run individually or all together via --suite):
  dx_conv    : Fixed-box (L=192) spatial (dx=2.0, 1.5, 1.2, 1.0) & timestep (dt) convergence,
               plus flow-alignment (xi=0, 0.5) and biharmonic convention (c_bih=0.015) diagnostics.
  L384_dx1p5 : Fixed-box (L=384, N=256, dx=1.5, dt=2.0, tau_nu=4482) full activity sweep
               zeta in {0.013, 0.015, 0.020, 0.030, 0.040, 0.050} + unsteady/Stokes controls,
               T_eq=30000, T_avg=60000 (13.4 * tau_nu(q_min)), with block spectra & stress time series.
  L512_dx2p0 : Fixed-box (L=512, N=256, dx=2.0, dt=2.5, tau_nu=7969) long-time multi-seed ensemble
               across all 6 activities + unsteady/Stokes controls,
               T_eq=25000, T_avg=120000 (15.1 * tau_nu(q_min) per seed).
  L768_dx2p0 : Fixed-box (L=768, N=384, dx=2.0, dt=2.5, tau_nu=17930) large-box Range-I & peak-shift
               sweep across all 6 activities (2 seeds at z=0.013 & z=0.050) + unsteady/Stokes controls,
               T_eq=25000, T_avg=100000 (5.58 * tau_nu(q_min) per seed; 11.2 * tau_nu combined),
               resolving k_1024 = 1.33, 2.67, 4.00, 5.33, 6.67, 8.00, 9.33, 10.67, 12.00, ...

Usage:
  python3 run_simulations.py --suite dx_conv --workers 10
  python3 run_simulations.py --suite L384_dx1p5 --workers 10
  python3 run_simulations.py --suite L512_dx2p0 --workers 10
  python3 run_simulations.py --suite L768_dx2p0 --workers 10
  python3 run_simulations.py --suite all --workers 10

Outputs compact compressed .npz files under ./data/<suite>/<run_name>.npz.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import argparse
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.fft import rfft2, irfft2
from numba import njit


CBG_PARAMS = dict(
    a=4.0e-3,
    phi0=2.0,
    phi_cr=1.0,
    phi_bar=0.5,
    k_phi=-6.0e-3,
    c_bih=3.0e-2,   # +(c_bih/2)*(nabla^2 phi)^2 in F => +c_bih*nabla^4 phi in mu
    alpha=1.0e-3,
    k_P=1.0e-2,
    beta=1.0e-2,
    M=0.1,
    Gamma=1.0,
    xi=1.1,
    eta=5.0 / 6.0,
    rho=1.0,        # Inferred from arXiv:1906.05968 App. 2 (eta=tau/3 vs cond-mat/0010320 eta=rho*tau/3)
)


@njit(cache=True, fastmath=False)
def _k_prep_b1(phi_h, Px_h, Py_h, qx, qy, b1):
    N, nh = phi_h.shape
    for i in range(N):
        qxi = qx[i]
        for j in range(nh):
            qyj = qy[j]
            b1[0, i, j] = phi_h[i, j]
            px = Px_h[i, j]
            py = Py_h[i, j]
            b1[1, i, j] = px
            b1[2, i, j] = py
            b1[3, i, j] = complex(-qxi * px.imag, qxi * px.real)
            b1[4, i, j] = complex(-qyj * px.imag, qyj * px.real)
            b1[5, i, j] = complex(-qxi * py.imag, qxi * py.real)
            b1[6, i, j] = complex(-qyj * py.imag, qyj * py.real)


@njit(cache=True, fastmath=False)
def _k_f1(r1, c_a_phicr2, c_phi0, c_phicr, c_alpha, c_alpha_2phicr, f1):
    N = r1.shape[1]
    for i in range(N):
        for j in range(N):
            phi = r1[0, i, j]
            px = r1[1, i, j]
            py = r1[2, i, j]
            P2 = px * px + py * py
            f1[0, i, j] = c_a_phicr2 * phi * (phi - c_phi0) * (phi - c_phicr) - c_alpha_2phicr * P2
            cp = c_alpha * ((phi - c_phicr) / c_phicr - P2)
            f1[1, i, j] = cp * px
            f1[2, i, j] = cp * py


@njit(cache=True, fastmath=False)
def _k_prep_b2_first(phi_h, Px_h, Py_h, f1_h, dealias, qx, qy, q2, q4,
                     c_kphi, c_cbih, c_kP, c_beta,
                     mu_nl_h, hx_nl_h, hy_nl_h, divP_h, b2_4):
    N, nh = phi_h.shape
    for i in range(N):
        qxi = qx[i]
        for j in range(nh):
            qyj = qy[j]
            dm = dealias[i, j]
            mnl = f1_h[0, i, j] * dm
            hxnl = f1_h[1, i, j] * dm
            hynl = f1_h[2, i, j] * dm
            mu_nl_h[i, j] = mnl
            hx_nl_h[i, j] = hxnl
            hy_nl_h[i, j] = hynl
            px = Px_h[i, j]
            py = Py_h[i, j]
            ph = phi_h[i, j]
            divP = complex(-qxi * px.imag - qyj * py.imag, qxi * px.real + qyj * py.real)
            divP_h[i, j] = divP
            q2ij = q2[i, j]
            q4ij = q4[i, j]
            mu = mnl + (c_kphi * q2ij + c_cbih * q4ij) * ph - c_beta * divP
            hx = hxnl - c_kP * q2ij * px - c_beta * complex(-qxi * ph.imag, qxi * ph.real)
            hy = hynl - c_kP * q2ij * py - c_beta * complex(-qyj * ph.imag, qyj * ph.real)
            b2_4[0, i, j] = complex(-qxi * mu.imag, qxi * mu.real)
            b2_4[1, i, j] = complex(-qyj * mu.imag, qyj * mu.real)
            b2_4[2, i, j] = hx
            b2_4[3, i, j] = hy


@njit(cache=True, fastmath=False)
def _k_f2(r1, r2_4, c_half, c_half_xi, c_xi, c_zeta, f2):
    N = r1.shape[1]
    for i in range(N):
        for j in range(N):
            phi = r1[0, i, j]
            px = r1[1, i, j]
            py = r1[2, i, j]
            dPx_x = r1[3, i, j]
            dPx_y = r1[4, i, j]
            dPy_x = r1[5, i, j]
            dPy_y = r1[6, i, j]
            dmu_x = r2_4[0, i, j]
            dmu_y = r2_4[1, i, j]
            hx = r2_4[2, i, j]
            hy = r2_4[3, i, j]
            f2[0, i, j] = -(phi * dmu_x + hx * dPx_x + hy * dPy_x)
            f2[1, i, j] = -(phi * dmu_y + hx * dPx_y + hy * dPy_y)
            f2[2, i, j] = c_half * (px * hy - py * hx)
            f2[3, i, j] = -c_half_xi * (px * hy + py * hx) - c_zeta * phi * px * py
            f2[4, i, j] = -c_xi * (px * hx - py * hy) - c_zeta * phi * (px * px - py * py)


@njit(cache=True, fastmath=False)
def _k_curl_and_b2_vel(f2_h, dealias, qx, qy, q2, inv_q2, c_inv_eta, is_stokes,
                       w_h, curl_tot_h, b2_5):
    N, nh = w_h.shape
    for i in range(N):
        qxi = qx[i]
        qx2 = qxi * qxi
        for j in range(nh):
            qyj = qy[j]
            qy2 = qyj * qyj
            dm = dealias[i, j]
            f0 = f2_h[0, i, j] * dm
            f1 = f2_h[1, i, j] * dm
            f2 = f2_h[2, i, j] * dm
            f3 = f2_h[3, i, j] * dm
            f4 = f2_h[4, i, j] * dm
            q2ij = q2[i, j]
            ct = (complex(-qxi * f1.imag + qyj * f0.imag, qxi * f1.real - qyj * f0.real)
                  + q2ij * f2
                  - (qx2 - qy2) * f3
                  + (qxi * qyj) * f4)
            curl_tot_h[i, j] = ct
            iq2 = inv_q2[i, j]
            if is_stokes:
                w = (iq2 * c_inv_eta) * ct if (i != 0 or j != 0) else complex(0.0, 0.0)
                w_h[i, j] = w
            else:
                w = w_h[i, j]
            qy_iq2 = qyj * iq2
            qx_iq2 = qxi * iq2
            b2_5[0, i, j] = complex(-qy_iq2 * w.imag, qy_iq2 * w.real)
            b2_5[1, i, j] = complex(qx_iq2 * w.imag, -qx_iq2 * w.real)
            b2_5[2, i, j] = w
            b2_5[3, i, j] = (-(qxi * qyj) * iq2) * w
            b2_5[4, i, j] = (0.5 * (qx2 - qy2) * iq2) * w


@njit(cache=True, fastmath=False)
def _k_f3(r1, r2_5, c_half, c_xi, is_ns, f3):
    N = r1.shape[1]
    for i in range(N):
        for j in range(N):
            phi = r1[0, i, j]
            px = r1[1, i, j]
            py = r1[2, i, j]
            dPx_x = r1[3, i, j]
            dPx_y = r1[4, i, j]
            dPy_x = r1[5, i, j]
            dPy_y = r1[6, i, j]
            vx = r2_5[0, i, j]
            vy = r2_5[1, i, j]
            wr = r2_5[2, i, j]
            Dxx = r2_5[3, i, j]
            Dxy = r2_5[4, i, j]
            f3[0, i, j] = phi * vx
            f3[1, i, j] = phi * vy
            f3[2, i, j] = -(vx * dPx_x + vy * dPx_y) - c_half * wr * py + c_xi * (Dxx * px + Dxy * py)
            f3[3, i, j] = -(vx * dPy_x + vy * dPy_y) + c_half * wr * px + c_xi * (Dxy * px - Dxx * py)
            if is_ns:
                f3[4, i, j] = vx * wr
                f3[5, i, j] = vy * wr


@njit(cache=True, fastmath=False)
def _k_assemble_and_step(phi_h, Px_h, Py_h, w_h,
                         f3_h, mu_nl_h, hx_nl_h, hy_nl_h, divP_h, curl_tot_h,
                         dealias, qx, qy, q2,
                         c_M, c_beta, c_invG, c_inv_rho,
                         E_phi, a1_phi, a2_phi, b1_phi,
                         E_P, a1_P, a2_P, b1_P,
                         E_w, a1_w, a2_w, b1_w,
                         p_phi, p_Px, p_Py, p_w,
                         phi_mean_h00, is_ns, is_stokes, first_step):
    N, nh = phi_h.shape
    for i in range(N):
        qxi = qx[i]
        for j in range(nh):
            qyj = qy[j]
            dm = dealias[i, j]
            f0 = f3_h[0, i, j] * dm
            f1 = f3_h[1, i, j] * dm
            f2 = f3_h[2, i, j] * dm
            f3 = f3_h[3, i, j] * dm
            q2ij = q2[i, j]
            ph = phi_h[i, j]
            nphi = (complex(qxi * f0.imag + qyj * f1.imag, -qxi * f0.real - qyj * f1.real)
                    - (c_M * q2ij) * (mu_nl_h[i, j] - c_beta * divP_h[i, j]))
            if i == 0 and j == 0:
                nphi = complex(0.0, 0.0)
            npx = f2 + (hx_nl_h[i, j] - c_beta * complex(-qxi * ph.imag, qxi * ph.real)) * c_invG
            npy = f3 + (hy_nl_h[i, j] - c_beta * complex(-qyj * ph.imag, qyj * ph.real)) * c_invG
            if is_stokes:
                nw = complex(0.0, 0.0)
            else:
                if is_ns:
                    f4 = f3_h[4, i, j] * dm
                    f5 = f3_h[5, i, j] * dm
                    adv_w = complex(qxi * f4.imag + qyj * f5.imag, -qxi * f4.real - qyj * f5.real)
                else:
                    adv_w = complex(0.0, 0.0)
                nw = adv_w + curl_tot_h[i, j] * c_inv_rho
                if i == 0 and j == 0:
                    nw = complex(0.0, 0.0)

            if first_step:
                phi_h[i, j] = E_phi[i, j] * ph + b1_phi[i, j] * nphi
                Px_h[i, j] = E_P[i, j] * Px_h[i, j] + b1_P[i, j] * npx
                Py_h[i, j] = E_P[i, j] * Py_h[i, j] + b1_P[i, j] * npy
                if not is_stokes:
                    w_h[i, j] = E_w[i, j] * w_h[i, j] + b1_w[i, j] * nw
            else:
                phi_h[i, j] = E_phi[i, j] * ph + a1_phi[i, j] * nphi + a2_phi[i, j] * p_phi[i, j]
                Px_h[i, j] = E_P[i, j] * Px_h[i, j] + a1_P[i, j] * npx + a2_P[i, j] * p_Px[i, j]
                Py_h[i, j] = E_P[i, j] * Py_h[i, j] + a1_P[i, j] * npy + a2_P[i, j] * p_Py[i, j]
                if not is_stokes:
                    w_h[i, j] = E_w[i, j] * w_h[i, j] + a1_w[i, j] * nw + a2_w[i, j] * p_w[i, j]
            p_phi[i, j] = nphi
            p_Px[i, j] = npx
            p_Py[i, j] = npy
            p_w[i, j] = nw
    phi_h[0, 0] = phi_mean_h00
    # Enforce exact Hermitian conjugate symmetry on the self-conjugate rfft2 columns
    # ky=0 (j=0) and ky=N/2 (j=nh-1 when N even), eliminating the irfft2 anti-Hermitian
    # nullspace on which the linear Brazovskii+anchoring operator would otherwise grow
    # floating-point rounding noise exponentially during ultra-long (T > 1e5) runs.
    half = N // 2
    for col in (0, nh - 1):
        if col == nh - 1 and (N % 2 != 0):
            continue
        phi_h[0, col] = complex(phi_h[0, col].real, 0.0)
        Px_h[0, col] = complex(Px_h[0, col].real, 0.0)
        Py_h[0, col] = complex(Py_h[0, col].real, 0.0)
        w_h[0, col] = complex(w_h[0, col].real, 0.0)
        p_phi[0, col] = complex(p_phi[0, col].real, 0.0)
        p_Px[0, col] = complex(p_Px[0, col].real, 0.0)
        p_Py[0, col] = complex(p_Py[0, col].real, 0.0)
        p_w[0, col] = complex(p_w[0, col].real, 0.0)
        if N % 2 == 0:
            phi_h[half, col] = complex(phi_h[half, col].real, 0.0)
            Px_h[half, col] = complex(Px_h[half, col].real, 0.0)
            Py_h[half, col] = complex(Py_h[half, col].real, 0.0)
            w_h[half, col] = complex(w_h[half, col].real, 0.0)
            p_phi[half, col] = complex(p_phi[half, col].real, 0.0)
            p_Px[half, col] = complex(p_Px[half, col].real, 0.0)
            p_Py[half, col] = complex(p_Py[half, col].real, 0.0)
            p_w[half, col] = complex(p_w[half, col].real, 0.0)
        for i in range(1, half):
            ni = N - i
            a = 0.5 * (phi_h[i, col] + phi_h[ni, col].conjugate())
            phi_h[i, col] = a
            phi_h[ni, col] = a.conjugate()
            a = 0.5 * (Px_h[i, col] + Px_h[ni, col].conjugate())
            Px_h[i, col] = a
            Px_h[ni, col] = a.conjugate()
            a = 0.5 * (Py_h[i, col] + Py_h[ni, col].conjugate())
            Py_h[i, col] = a
            Py_h[ni, col] = a.conjugate()
            a = 0.5 * (w_h[i, col] + w_h[ni, col].conjugate())
            w_h[i, col] = a
            w_h[ni, col] = a.conjugate()
            a = 0.5 * (p_phi[i, col] + p_phi[ni, col].conjugate())
            p_phi[i, col] = a
            p_phi[ni, col] = a.conjugate()
            a = 0.5 * (p_Px[i, col] + p_Px[ni, col].conjugate())
            p_Px[i, col] = a
            p_Px[ni, col] = a.conjugate()
            a = 0.5 * (p_Py[i, col] + p_Py[ni, col].conjugate())
            p_Py[i, col] = a
            p_Py[ni, col] = a.conjugate()
            a = 0.5 * (p_w[i, col] + p_w[ni, col].conjugate())
            p_w[i, col] = a
            p_w[ni, col] = a.conjugate()


class FastCBGSolver:
    """Numba + scipy.fft 2D pseudo-spectral ETD-AB2 solver for CBG PDEs."""

    def __init__(self, N=256, L=512.0, zeta=0.013, mode="ns", params=None,
                 dealias_frac=2.0 / 3.0, dtype=np.float32):
        self.N = int(N)
        self.L = float(L)
        self.dx = self.L / self.N
        self.zeta = float(zeta)
        self.mode = mode
        self.rdtype = np.dtype(dtype)
        self.cdtype = np.dtype(np.complex64 if self.rdtype == np.float32 else np.complex128)
        self.p = dict(CBG_PARAMS)
        if params is not None:
            self.p.update(params)

        kx_int = np.fft.fftfreq(self.N, d=1.0 / self.N)
        ky_int = np.fft.rfftfreq(self.N, d=1.0 / self.N)
        KX, KY = np.meshgrid(kx_int, ky_int, indexing="ij")
        K_int = np.sqrt(KX**2 + KY**2)

        fac = 2.0 * np.pi / self.L
        qx1d = fac * kx_int
        qy1d = fac * ky_int
        qx = fac * KX
        qy = fac * KY
        q2 = qx**2 + qy**2
        q4 = q2**2
        q6 = q2 * q4
        q2_safe = np.where(q2 > 0.0, q2, 1.0)
        inv_q2 = np.where(q2 > 0.0, 1.0 / q2_safe, 0.0)

        self.qx1d = qx1d.astype(self.rdtype)
        self.qy1d = qy1d.astype(self.rdtype)
        self.q2 = q2.astype(self.rdtype)
        self.q4 = q4.astype(self.rdtype)
        self.inv_q2 = inv_q2.astype(self.rdtype)

        self.q2_64 = q2
        self.q4_64 = q4
        self.iqx_64 = 1j * qx
        self.iqy_64 = 1j * qy
        self.inv_q2_64 = inv_q2
        self.qx2_m_qy2_64 = qx**2 - qy**2
        self.qx_qy_64 = qx * qy

        k_cut = dealias_frac * (self.N / 2.0)
        self.dealias = (K_int <= k_cut)
        self.dealias[0, 0] = True
        self.dealias_f = self.dealias.astype(self.rdtype)
        self.dealias_f64 = self.dealias.astype(np.float64)

        mult = np.full(q2.shape, 2.0)
        mult[:, 0] = 1.0
        if self.N % 2 == 0:
            mult[:, -1] = 1.0
        self.mult = mult
        self.shell_idx = np.rint(K_int).astype(np.int32)
        self.n_shells = self.N // 2 + 1
        self.N_modes = np.bincount(self.shell_idx.ravel(), weights=mult.ravel(),
                                   minlength=self.n_shells)[:self.n_shells]
        self.k_mean = np.bincount(self.shell_idx.ravel(), weights=(mult * K_int).ravel(),
                                  minlength=self.n_shells)[:self.n_shells] / np.maximum(self.N_modes, 1.0)
        self.iso_fac = np.where(self.N_modes > 0,
                                2.0 * np.pi * self.k_mean / np.maximum(self.N_modes, 1.0), 0.0)

        p = self.p
        self.L_phi_64 = -p["M"] * (p["k_phi"] * q4 + p["c_bih"] * q6)
        self.L_P_64 = -(p["k_P"] / p["Gamma"]) * q2
        self.L_w_64 = -(p["eta"] / p["rho"]) * q2 if p["rho"] > 0 else np.zeros_like(q2)
        self.phi_mean_h00 = self.cdtype.type(p["phi_bar"] * (self.N * self.N))

        nh = self.N // 2 + 1
        self._b1 = np.empty((7, self.N, nh), dtype=self.cdtype)
        self._b2_4 = np.empty((4, self.N, nh), dtype=self.cdtype)
        self._b2_5 = np.empty((5, self.N, nh), dtype=self.cdtype)
        self._f1 = np.empty((3, self.N, self.N), dtype=self.rdtype)
        self._f2 = np.empty((5, self.N, self.N), dtype=self.rdtype)
        self._f3 = np.empty((6, self.N, self.N), dtype=self.rdtype)
        self._mu_nl_h = np.empty((self.N, nh), dtype=self.cdtype)
        self._hx_nl_h = np.empty((self.N, nh), dtype=self.cdtype)
        self._hy_nl_h = np.empty((self.N, nh), dtype=self.cdtype)
        self._divP_h = np.empty((self.N, nh), dtype=self.cdtype)
        self._curl_tot_h = np.empty((self.N, nh), dtype=self.cdtype)
        self._p_phi = np.empty((self.N, nh), dtype=self.cdtype)
        self._p_Px = np.empty((self.N, nh), dtype=self.cdtype)
        self._p_Py = np.empty((self.N, nh), dtype=self.cdtype)
        self._p_w = np.empty((self.N, nh), dtype=self.cdtype)

    def init_random(self, seed=42, smooth_finite=True):
        rng = np.random.default_rng(seed)
        p = self.p
        N = self.N
        if smooth_finite:
            q_mag = np.sqrt(self.q2_64)
            filt = np.exp(-0.5 * ((q_mag - 0.45) / 0.25)**2)
            filt[0, 0] = 0.0
            dphi = irfft2(rfft2(rng.standard_normal((N, N)), workers=1) * filt, s=(N, N), workers=1)
            dphi *= 0.14 / max(float(np.std(dphi)), 1e-12)
            phi = np.clip(p["phi_bar"] + dphi, 0.0, p["phi0"])
            phi += p["phi_bar"] - np.mean(phi)
            ang = irfft2(rfft2(rng.standard_normal((N, N)), workers=1) * np.exp(-3.0 * self.q2_64), s=(N, N), workers=1)
            ang *= np.pi / max(float(np.std(ang)), 1e-12)
            amp = 0.30
            Px = amp * np.cos(ang)
            Py = amp * np.sin(ang)
        else:
            phi = p["phi_bar"] + rng.uniform(-p["phi_cr"] / 10.0, p["phi_cr"] / 10.0, (N, N))
            phi += p["phi_bar"] - np.mean(phi)
            angle = rng.uniform(0.0, 2.0 * np.pi, (N, N))
            amp = rng.uniform(0.0, 1.0, (N, N))
            Px = amp * np.cos(angle)
            Py = amp * np.sin(angle)
        stack = rfft2(np.stack([phi, Px, Py]).astype(self.rdtype), axes=(-2, -1), workers=1) * self.dealias_f
        stack[0, 0, 0] = self.phi_mean_h00
        w_h = np.zeros_like(stack[0])
        return stack[0].copy(), stack[1].copy(), stack[2].copy(), w_h

    def _etd_ab2_coeffs(self, L_op_64, dt):
        z = L_op_64 * dt
        E = np.exp(z)
        small = np.abs(z) < 1e-4
        zs = np.where(small, 1.0, z)
        phi1 = np.where(small, 1.0 + z / 2.0 + z**2 / 6.0 + z**3 / 24.0, np.expm1(zs) / zs)
        phi2 = np.where(small, 0.5 + z / 6.0 + z**2 / 24.0 + z**3 / 120.0, (np.expm1(zs) - zs) / (zs**2))
        return (E.astype(self.rdtype), (dt * (phi1 + phi2)).astype(self.rdtype),
                (-dt * phi2).astype(self.rdtype), (dt * phi1).astype(self.rdtype))

    def integrate(self, phi_h, Px_h, Py_h, w_h, n_steps, dt, sample_every=0, callback=None):
        p = self.p
        N = self.N
        rt = self.rdtype.type
        E_phi, a1_phi, a2_phi, b1_phi = self._etd_ab2_coeffs(self.L_phi_64, dt)
        E_P, a1_P, a2_P, b1_P = self._etd_ab2_coeffs(self.L_P_64, dt)
        E_w, a1_w, a2_w, b1_w = self._etd_ab2_coeffs(self.L_w_64, dt)

        c_a_phicr2 = rt(p["a"] / p["phi_cr"]**2)
        c_phi0 = rt(p["phi0"])
        c_phicr = rt(p["phi_cr"])
        c_alpha = rt(p["alpha"])
        c_alpha_2phicr = rt(p["alpha"] / (2.0 * p["phi_cr"]))
        c_kphi = rt(p["k_phi"])
        c_cbih = rt(p["c_bih"])
        c_kP = rt(p["k_P"])
        c_beta = rt(p["beta"])
        c_M = rt(p["M"])
        c_invG = rt(1.0 / p["Gamma"])
        c_xi = rt(p["xi"])
        c_half_xi = rt(0.5 * p["xi"])
        c_zeta = rt(self.zeta)
        c_inv_eta = rt(1.0 / p["eta"])
        c_inv_rho = rt(1.0 / p["rho"]) if p["rho"] > 0 else rt(0.0)
        c_half = rt(0.5)
        is_ns = (self.mode == "ns")
        is_stokes = (self.mode == "stokes")
        n_f3 = 6 if is_ns else 4

        phi_h = phi_h.copy()
        Px_h = Px_h.copy()
        Py_h = Py_h.copy()
        w_h = w_h.copy()

        for step in range(n_steps):
            _k_prep_b1(phi_h, Px_h, Py_h, self.qx1d, self.qy1d, self._b1)
            r1 = irfft2(self._b1, s=(N, N), axes=(-2, -1), workers=1, overwrite_x=True)
            _k_f1(r1, c_a_phicr2, c_phi0, c_phicr, c_alpha, c_alpha_2phicr, self._f1)
            f1_h = rfft2(self._f1, axes=(-2, -1), workers=1, overwrite_x=True)
            _k_prep_b2_first(phi_h, Px_h, Py_h, f1_h, self.dealias_f,
                             self.qx1d, self.qy1d, self.q2, self.q4,
                             c_kphi, c_cbih, c_kP, c_beta,
                             self._mu_nl_h, self._hx_nl_h, self._hy_nl_h, self._divP_h, self._b2_4)
            r2_4 = irfft2(self._b2_4, s=(N, N), axes=(-2, -1), workers=1, overwrite_x=True)
            _k_f2(r1, r2_4, c_half, c_half_xi, c_xi, c_zeta, self._f2)
            f2_h = rfft2(self._f2, axes=(-2, -1), workers=1, overwrite_x=True)
            _k_curl_and_b2_vel(f2_h, self.dealias_f, self.qx1d, self.qy1d, self.q2, self.inv_q2,
                               c_inv_eta, is_stokes, w_h, self._curl_tot_h, self._b2_5)
            r2_5 = irfft2(self._b2_5, s=(N, N), axes=(-2, -1), workers=1, overwrite_x=True)
            _k_f3(r1, r2_5, c_half, c_xi, is_ns, self._f3)
            f3_h = rfft2(self._f3[:n_f3], axes=(-2, -1), workers=1, overwrite_x=True)
            _k_assemble_and_step(phi_h, Px_h, Py_h, w_h,
                                 f3_h, self._mu_nl_h, self._hx_nl_h, self._hy_nl_h, self._divP_h, self._curl_tot_h,
                                 self.dealias_f, self.qx1d, self.qy1d, self.q2,
                                 c_M, c_beta, c_invG, c_inv_rho,
                                 E_phi, a1_phi, a2_phi, b1_phi,
                                 E_P, a1_P, a2_P, b1_P,
                                 E_w, a1_w, a2_w, b1_w,
                                 self._p_phi, self._p_Px, self._p_Py, self._p_w,
                                 self.phi_mean_h00, is_ns, is_stokes, step == 0)

            if callback is not None and sample_every > 0 and ((step + 1) % sample_every == 0):
                callback(step + 1, (step + 1) * dt, phi_h, Px_h, Py_h, w_h, self._curl_tot_h)

        if is_stokes:
            _k_prep_b1(phi_h, Px_h, Py_h, self.qx1d, self.qy1d, self._b1)
            r1 = irfft2(self._b1, s=(N, N), axes=(-2, -1), workers=1, overwrite_x=True)
            _k_f1(r1, c_a_phicr2, c_phi0, c_phicr, c_alpha, c_alpha_2phicr, self._f1)
            f1_h = rfft2(self._f1, axes=(-2, -1), workers=1, overwrite_x=True)
            _k_prep_b2_first(phi_h, Px_h, Py_h, f1_h, self.dealias_f,
                             self.qx1d, self.qy1d, self.q2, self.q4,
                             c_kphi, c_cbih, c_kP, c_beta,
                             self._mu_nl_h, self._hx_nl_h, self._hy_nl_h, self._divP_h, self._b2_4)
            r2_4 = irfft2(self._b2_4, s=(N, N), axes=(-2, -1), workers=1, overwrite_x=True)
            _k_f2(r1, r2_4, c_half, c_half_xi, c_xi, c_zeta, self._f2)
            f2_h = rfft2(self._f2, axes=(-2, -1), workers=1, overwrite_x=True)
            _k_curl_and_b2_vel(f2_h, self.dealias_f, self.qx1d, self.qy1d, self.q2, self.inv_q2,
                               c_inv_eta, True, w_h, self._curl_tot_h, self._b2_5)

        return phi_h, Px_h, Py_h, w_h

    def compute_diagnostics(self, phi_h, Px_h, Py_h, w_h):
        """Double-precision spectral & real-space diagnostics."""
        p = self.p
        N = self.N
        phi_h = phi_h.astype(np.complex128)
        Px_h = Px_h.astype(np.complex128)
        Py_h = Py_h.astype(np.complex128)
        w_h = w_h.astype(np.complex128)

        phi = irfft2(phi_h, s=(N, N), workers=1)
        Px = irfft2(Px_h, s=(N, N), workers=1)
        Py = irfft2(Py_h, s=(N, N), workers=1)
        P2 = Px * Px + Py * Py

        mu_nl = (p["a"] / p["phi_cr"]**2) * phi * (phi - p["phi0"]) * (phi - p["phi_cr"]) \
                - (p["alpha"] / (2.0 * p["phi_cr"])) * P2
        cp = p["alpha"] * ((phi - p["phi_cr"]) / p["phi_cr"] - P2)
        mu_nl_h, hx_nl_h, hy_nl_h = rfft2(np.stack([mu_nl, cp * Px, cp * Py]), axes=(-2, -1), workers=1) * self.dealias_f64
        divP_h = self.iqx_64 * Px_h + self.iqy_64 * Py_h
        mu_h = mu_nl_h + (p["k_phi"] * self.q2_64 + p["c_bih"] * self.q4_64) * phi_h - p["beta"] * divP_h
        hx_h = hx_nl_h - p["k_P"] * self.q2_64 * Px_h - p["beta"] * self.iqx_64 * phi_h
        hy_h = hy_nl_h - p["k_P"] * self.q2_64 * Py_h - p["beta"] * self.iqy_64 * phi_h

        dmu_x = irfft2(self.iqx_64 * mu_h, s=(N, N), workers=1)
        dmu_y = irfft2(self.iqy_64 * mu_h, s=(N, N), workers=1)
        hx = irfft2(hx_h, s=(N, N), workers=1)
        hy = irfft2(hy_h, s=(N, N), workers=1)
        dPx_x = irfft2(self.iqx_64 * Px_h, s=(N, N), workers=1)
        dPx_y = irfft2(self.iqy_64 * Px_h, s=(N, N), workers=1)
        dPy_x = irfft2(self.iqx_64 * Py_h, s=(N, N), workers=1)
        dPy_y = irfft2(self.iqy_64 * Py_h, s=(N, N), workers=1)

        curl_bin_h = (self.iqx_64 * rfft2(-phi * dmu_y, workers=1) - self.iqy_64 * rfft2(-phi * dmu_x, workers=1)) * self.dealias_f64
        curl_pE_h = (self.iqx_64 * rfft2(-(hx * dPx_y + hy * dPy_y), workers=1)
                     - self.iqy_64 * rfft2(-(hx * dPx_x + hy * dPy_x), workers=1)) * self.dealias_f64
        curl_pa_h = self.q2_64 * (rfft2(0.5 * (Px * hy - Py * hx), workers=1) * self.dealias_f64)
        curl_pxi_h = (-self.qx2_m_qy2_64 * rfft2(-0.5 * p["xi"] * (Px * hy + Py * hx), workers=1)
                      + self.qx_qy_64 * rfft2(-p["xi"] * (Px * hx - Py * hy), workers=1)) * self.dealias_f64
        curl_pol_h = curl_pE_h + curl_pa_h + curl_pxi_h
        curl_act_h = (-self.qx2_m_qy2_64 * rfft2(-self.zeta * phi * Px * Py, workers=1)
                      + 2.0 * self.qx_qy_64 * rfft2(-0.5 * self.zeta * phi * (Px * Px - Py * Py), workers=1)) * self.dealias_f64
        curl_tot_h = curl_bin_h + curl_pol_h + curl_act_h

        if self.mode == "stokes":
            w_h = (self.inv_q2_64 / p["eta"]) * curl_tot_h
            w_h[0, 0] = 0.0

        vx = irfft2((self.iqy_64 * self.inv_q2_64) * w_h, s=(N, N), workers=1)
        vy = irfft2((-self.iqx_64 * self.inv_q2_64) * w_h, s=(N, N), workers=1)
        w_r = irfft2(w_h, s=(N, N), workers=1)
        adv_w_h = -(self.iqx_64 * rfft2(vx * w_r, workers=1) + self.iqy_64 * rfft2(vy * w_r, workers=1)) * self.dealias_f64

        norm = 1.0 / (N**4)
        psi_h = self.inv_q2_64 * w_h
        inv_q4 = self.inv_q2_64**2

        def ssum(f2d):
            return np.bincount(self.shell_idx.ravel(), weights=(self.mult * f2d).ravel(),
                               minlength=self.n_shells)[:self.n_shells]

        E_k = ssum(0.5 * self.inv_q2_64 * (np.abs(w_h)**2) * norm)
        E_stokes = ssum(0.5 * self.inv_q2_64 * (np.abs((self.inv_q2_64 / p["eta"]) * curl_tot_h)**2) * norm)
        s_visc = ssum(-p["eta"] * (np.abs(w_h)**2) * norm)
        s_bin = ssum(np.real(np.conj(psi_h) * curl_bin_h) * norm)
        s_pol = ssum(np.real(np.conj(psi_h) * curl_pol_h) * norm)
        s_act = ssum(np.real(np.conj(psi_h) * curl_act_h) * norm)
        s_adv = ssum(p["rho"] * np.real(np.conj(psi_h) * adv_w_h) * norm)
        S_sig_tot = ssum(inv_q4 * (np.abs(curl_tot_h)**2) * norm)
        S_P = ssum((np.abs(Px_h)**2 + np.abs(Py_h)**2) * norm)
        S_phi = ssum((np.abs(phi_h)**2) * norm)

        return dict(
            E=E_k, E_stokes=E_stokes, s_visc=s_visc, s_bin=s_bin, s_pol=s_pol,
            s_act=s_act, s_adv=s_adv, S_sig_tot=S_sig_tot, S_P=S_P, S_phi=S_phi,
            phi_var=float(np.var(phi)),
            phi_min=float(np.min(phi)),
            phi_max=float(np.max(phi)),
            frac_active=float(np.mean(phi > p["phi_cr"])),
            P_rms=float(np.sqrt(np.mean(P2))),
            P2_mean=float(np.mean(P2)),
            P_max=float(np.sqrt(np.max(P2))),
        )


def _compute_wk_and_autocorr(sig_ts, w_ts, rec_shells, rec_mult, dt_rec, L, eta, rho,
                             kk_list=(1, 2, 3, 4, 6, 8, 12), n_blocks=5):
    """Compute Wiener-Khinchin transfer factor T_US(k), measured E/E_Stokes,
    shell temporal autocorrelation c_sigma(k, tau), and integral correlation times tau_c(k)
    both overall and across non-overlapping blocks for error bars."""
    M_t = sig_ts.shape[0]
    kk_arr = np.array(kk_list, dtype=np.int32)
    n_k = len(kk_arr)
    E_rat = np.full(n_k, np.nan)
    T_wk = np.full(n_k, np.nan)
    E_rat_blk = np.full((n_blocks, n_k), np.nan)
    T_wk_blk = np.full((n_blocks, n_k), np.nan)
    tau_c_int = np.full(n_k, np.nan)
    tau_c_wk = np.full(n_k, np.nan)
    tau_c_blk = np.full((n_blocks, n_k), np.nan)

    max_lag_steps = min(M_t // 4, int(round(6000.0 / dt_rec)))
    lags = np.arange(max_lag_steps, dtype=np.float64) * dt_rec
    c_sig_arr = np.full((n_k, max_lag_steps), np.nan)

    om_u = 2.0 * np.pi * np.fft.fftfreq(M_t, d=dt_rec)
    blk_len = M_t // n_blocks
    om_b = 2.0 * np.pi * np.fft.fftfreq(blk_len, d=dt_rec) if blk_len >= 32 else None

    for idx, kk in enumerate(kk_arr):
        m_k = (rec_shells == kk)
        if not np.any(m_k):
            continue
        w_m = rec_mult[m_k]
        q_k = 2.0 * np.pi * kk / L
        gam_k = eta * q_k**2 / rho

        # Full-record WK transfer
        S_sub = sig_ts[:, m_k]
        W_sub = w_ts[:, m_k]
        Sf = np.fft.fft(S_sub, axis=0)
        wf = np.fft.fft(W_sub, axis=0)
        filt = (eta * q_k**2)**2 / ((rho * om_u)**2 + (eta * q_k**2)**2)
        denom_S = max(float(np.sum(np.abs(Sf)**2 @ w_m)), 1e-30)
        T_val = float(np.sum((filt[:, None] * np.abs(Sf)**2) @ w_m) / denom_S)
        E_val = float(np.sum(np.abs(wf)**2 @ w_m) / max(float(np.sum(np.abs(Sf / eta)**2 @ w_m)), 1e-30))
        T_wk[idx] = T_val
        E_rat[idx] = E_val
        if 0.0 < T_val < 0.9999:
            tau_c_wk[idx] = (1.0 / gam_k) * (T_val / (1.0 - T_val))

        # Autocorrelation c_sigma(k, tau) via zero-padded FFT
        n_pad = 1 << int(np.ceil(np.log2(2 * M_t)))
        Sp = np.fft.fft(S_sub, n=n_pad, axis=0)
        ac_raw = np.real(np.fft.ifft(np.abs(Sp)**2, axis=0)[:max_lag_steps])
        # Unbiased normalization by (M_t - lag)
        counts = (M_t - np.arange(max_lag_steps, dtype=np.float64))[:, None]
        ac_mode = ac_raw / counts
        ac_shell = ac_mode @ w_m
        if ac_shell[0] > 1e-30:
            c_norm = ac_shell / ac_shell[0]
            c_sig_arr[idx] = c_norm
            # Integrate up to first zero crossing (or max lag)
            neg = np.where(c_norm <= 0.0)[0]
            i_cut = int(neg[0]) if len(neg) > 0 else max_lag_steps
            tau_c_int[idx] = float(np.trapezoid(c_norm[:max(2, i_cut)], dx=dt_rec))

        # Per-block WK & tau_c for error bars
        if om_b is not None:
            filt_b = (eta * q_k**2)**2 / ((rho * om_b)**2 + (eta * q_k**2)**2)
            for b in range(n_blocks):
                Sb = S_sub[b * blk_len:(b + 1) * blk_len]
                Wb = W_sub[b * blk_len:(b + 1) * blk_len]
                Sbf = np.fft.fft(Sb, axis=0)
                Wbf = np.fft.fft(Wb, axis=0)
                dS = max(float(np.sum(np.abs(Sbf)**2 @ w_m)), 1e-30)
                tb = float(np.sum((filt_b[:, None] * np.abs(Sbf)**2) @ w_m) / dS)
                eb = float(np.sum(np.abs(Wbf)**2 @ w_m) / max(float(np.sum(np.abs(Sbf / eta)**2 @ w_m)), 1e-30))
                T_wk_blk[b, idx] = tb
                E_rat_blk[b, idx] = eb
                if 0.0 < tb < 0.9999:
                    tau_c_blk[b, idx] = (1.0 / gam_k) * (tb / (1.0 - tb))

    return dict(
        wk_kk=kk_arr,
        wk_E_rat=E_rat,
        wk_T_us=T_wk,
        wk_E_rat_blk=E_rat_blk,
        wk_T_us_blk=T_wk_blk,
        wk_tau_c_int=tau_c_int,
        wk_tau_c_wk=tau_c_wk,
        wk_tau_c_blk=tau_c_blk,
        wk_lags=lags,
        wk_c_sig=c_sig_arr,
    )


def run_single_production(cfg):
    t0 = time.time()
    out_path = Path(cfg["out_path"])
    out_path.parent.mkdir(parents=True, exist_ok=True)

    name = cfg["name"]
    N, L, zeta, mode = cfg["N"], cfg["L"], cfg["zeta"], cfg["mode"]
    dt, T_eq, T_avg = cfg["dt"], cfg["T_eq"], cfg["T_avg"]
    seed = cfg.get("seed", 42)
    n_blocks = cfg.get("n_blocks", 10)
    rec_ts = cfg.get("rec_ts", True)
    dtype = np.float64 if cfg.get("f64", False) else np.float32
    params = cfg.get("params", None)

    sol = FastCBGSolver(N=N, L=L, zeta=zeta, mode=mode, params=params, dtype=dtype)
    ph, Pxh, Pyh, wh = sol.init_random(seed=seed, smooth_finite=cfg.get("smooth", True))

    n_eq = int(round(T_eq / dt))
    n_avg = int(round(T_avg / dt))
    diag_dt = cfg.get("diag_dt", 250.0)
    diag_every = max(1, int(round(diag_dt / dt)))
    eq_log_every = max(1, int(round(2500.0 / dt)))
    rec_dt = cfg.get("rec_dt", 25.0)
    rec_every = max(1, int(round(rec_dt / dt))) if rec_ts else diag_every

    eq_hist = []

    def cb_eq(step, t_rel, phi_h, Px_h, Py_h, w_h, curl_tot_h):
        d = sol.compute_diagnostics(phi_h, Px_h, Py_h, w_h)
        Sa = float(np.sum(d["s_act"][1:]) * 1024**2)
        Et = float(np.sum(d["E"][1:]))
        eq_hist.append((t_rel, Sa, Et, d["P_rms"], d["P_max"], d["frac_active"]))

    if n_eq > 0:
        ph, Pxh, Pyh, wh = sol.integrate(ph, Pxh, Pyh, wh, n_eq, dt, sample_every=eq_log_every, callback=cb_eq)

    k_rec_max = 12
    rec_mask = (sol.shell_idx >= 1) & (sol.shell_idx <= k_rec_max)
    rec_shells = sol.shell_idx[rec_mask]
    rec_mult = sol.mult[rec_mask]
    rec_inv_q2 = sol.inv_q2_64[rec_mask]

    spec_keys = ["E", "E_stokes", "s_visc", "s_bin", "s_pol", "s_act", "s_adv", "S_sig_tot", "S_P", "S_phi"]
    scal_keys = ["phi_var", "phi_min", "phi_max", "frac_active", "P_rms", "P2_mean", "P_max"]

    blk_spec = {k: np.zeros((n_blocks, sol.n_shells), dtype=np.float64) for k in spec_keys}
    blk_scal = {k: np.zeros(n_blocks, dtype=np.float64) for k in scal_keys}
    blk_cnt = np.zeros(n_blocks, dtype=np.int64)

    sig_list = []
    w_list = []

    def cb_avg(step, t_rel, phi_h, Px_h, Py_h, w_h, curl_tot_h):
        if rec_ts and (step % rec_every == 0):
            sig_list.append((curl_tot_h[rec_mask].astype(np.complex128) * rec_inv_q2).astype(np.complex64))
            w_list.append(w_h[rec_mask].astype(np.complex64))
        if step % diag_every == 0:
            d = sol.compute_diagnostics(phi_h, Px_h, Py_h, w_h)
            b = min(n_blocks - 1, int(((step - 1) * n_blocks) // n_avg))
            for k in spec_keys:
                blk_spec[k][b] += d[k]
            for k in scal_keys:
                blk_scal[k][b] += d[k]
            blk_cnt[b] += 1
            if step % eq_log_every == 0:
                Sa = float(np.sum(d["s_act"][1:]) * 1024**2)
                Et = float(np.sum(d["E"][1:]))
                eq_hist.append((T_eq + t_rel, Sa, Et, d["P_rms"], d["P_max"], d["frac_active"]))

    gcd_step = int(np.gcd(rec_every, diag_every))
    ph, Pxh, Pyh, wh = sol.integrate(ph, Pxh, Pyh, wh, n_avg, dt, sample_every=gcd_step, callback=cb_avg)

    for b in range(n_blocks):
        c = max(1, int(blk_cnt[b]))
        for k in spec_keys:
            blk_spec[k][b] /= c
        for k in scal_keys:
            blk_scal[k][b] /= c

    save_dict = dict(
        name=name,
        suite=cfg["suite"],
        mode=mode,
        N=np.int32(N),
        L=np.float64(L),
        dx=np.float64(L / N),
        zeta=np.float64(zeta),
        dt=np.float64(dt),
        T_eq=np.float64(T_eq),
        T_avg=np.float64(T_avg),
        seed=np.int32(seed),
        n_blocks=np.int32(n_blocks),
        blk_cnt=blk_cnt,
        elapsed_s=np.float64(time.time() - t0),
        params_json=json.dumps(sol.p),
        k=np.arange(sol.n_shells, dtype=np.float64),
        k_mean=sol.k_mean,
        N_modes=sol.N_modes,
        iso_fac=sol.iso_fac,
        q=2.0 * np.pi * np.arange(sol.n_shells, dtype=np.float64) / L,
        q_mean=2.0 * np.pi * sol.k_mean / L,
        k1024=np.arange(sol.n_shells, dtype=np.float64) * (1024.0 / L),
        k1024_mean=sol.k_mean * (1024.0 / L),
        eq_hist=np.array(eq_hist, dtype=np.float64) if eq_hist else np.zeros((0, 6)),
    )
    for k in spec_keys:
        save_dict[f"blk_{k}"] = blk_spec[k]
        save_dict[k] = np.mean(blk_spec[k], axis=0)
    for k in scal_keys:
        save_dict[f"blk_{k}"] = blk_scal[k]
        save_dict[k] = np.float64(np.mean(blk_scal[k]))

    if rec_ts and len(sig_list) >= 64 and mode != "stokes":
        sig_ts = np.array(sig_list, dtype=np.complex128)
        w_ts = np.array(w_list, dtype=np.complex128)
        wk = _compute_wk_and_autocorr(
            sig_ts, w_ts, rec_shells, rec_mult,
            rec_every * dt, L, sol.p["eta"], sol.p["rho"],
            n_blocks=min(n_blocks, 5),
        )
        save_dict.update(wk)

    np.savez_compressed(out_path, **save_dict)

    # Concise summary line
    E = save_dict["E"]
    E_iso = E * sol.iso_fac
    sa = save_dict["s_act"]
    k_arr = save_dict["k"]
    Etot = float(np.sum(E[1:]))
    lv = float(L / (np.sum(k_arr[1:] * E[1:]) / max(Etot, 1e-30)))
    sa_pos = np.maximum(sa[1:], 0.0)
    la = float(L / (np.sum(k_arr[1:] * sa_pos) / max(np.sum(sa_pos), 1e-30)))
    Sa = float(np.sum(sa[1:]) * 1024**2)
    pk_i = int(np.argmax(E_iso[1:sol.n_shells // 2]) + 1)
    k_pk = float(sol.k_mean[pk_i] * 1024.0 / L)
    return dict(name=name, elapsed=float(save_dict["elapsed_s"]), lv=lv, la=la, Sa=Sa,
                k_pk=k_pk, P_rms=float(save_dict["P_rms"]), P_max=float(save_dict["P_max"]),
                frac=float(save_dict["frac_active"]), out_path=str(out_path))


def build_suite(suite_name, data_root):
    jobs = []
    d = data_root / suite_name

    if suite_name == "dx_conv":
        # Fixed box L=192: controlled resolution, dt, flow-alignment (xi), and c_bih convergence audit
        specs = [
            ("z013_dx2.0_dt2.5",      96,  192.0, 0.013, "ns", 2.5,  25000, 30000, 42, {}),
            ("z013_dx2.0_dt1.0",      96,  192.0, 0.013, "ns", 1.0,  25000, 30000, 42, {}),
            ("z013_dx1.5_dt2.0",      128, 192.0, 0.013, "ns", 2.0,  25000, 30000, 42, {}),
            ("z013_dx1.5_dt1.0",      128, 192.0, 0.013, "ns", 1.0,  25000, 30000, 42, {}),
            ("z013_dx1.0_dt0.5",      192, 192.0, 0.013, "ns", 0.5,  25000, 25000, 42, {}),
            ("z013_dx1.0_xi0.0",      192, 192.0, 0.013, "ns", 1.0,  25000, 25000, 42, {"xi": 0.0}),
            ("z050_dx2.0_dt2.5",      96,  192.0, 0.050, "ns", 2.5,  20000, 30000, 42, {}),
            ("z050_dx1.5_dt2.0",      128, 192.0, 0.050, "ns", 2.0,  20000, 30000, 42, {}),
            ("z050_dx1.0_dt1.0",      192, 192.0, 0.050, "ns", 1.0,  20000, 30000, 42, {}),
            ("z050_dx1.0_c015",       192, 192.0, 0.050, "ns", 1.0,  20000, 30000, 42, {"c_bih": 0.015}),
        ]
        for nm, N, L, z, m, dt, Teq, Tavg, sd, ex in specs:
            jobs.append(dict(suite=suite_name, name=nm, N=N, L=L, zeta=z, mode=m, dt=dt,
                             T_eq=Teq, T_avg=Tavg, seed=sd, n_blocks=10, rec_ts=False,
                             params=ex if ex else None, out_path=str(d / f"{nm}.npz")))

    elif suite_name == "L384_dx1p5":
        # Fixed box L=384, N=256, dx=1.5, tau_nu(q_min) = 4482.5; T_avg=60000 = 13.4 * tau_nu
        specs = [
            ("ns_z0.013_s101",     0.013, "ns",       2.0, 30000, 60000, 101, True),
            ("ns_z0.013_s102",     0.013, "ns",       2.0, 30000, 60000, 102, True),
            ("ns_z0.015_s101",     0.015, "ns",       2.0, 30000, 60000, 101, True),
            ("ns_z0.020_s101",     0.020, "ns",       2.0, 30000, 60000, 101, True),
            ("ns_z0.030_s101",     0.030, "ns",       2.0, 30000, 60000, 101, True),
            ("ns_z0.040_s101",     0.040, "ns",       2.0, 30000, 60000, 101, True),
            ("ns_z0.050_s101",     0.050, "ns",       2.0, 30000, 60000, 101, True),
            ("ns_z0.050_s102",     0.050, "ns",       2.0, 30000, 60000, 102, True),
            ("unstdy_z0.050_s101", 0.050, "unsteady", 2.0, 30000, 60000, 101, True),
            ("stokes_z0.050_s101", 0.050, "stokes",   1.25, 15000, 35000, 101, False),
        ]
        for nm, z, m, dt, Teq, Tavg, sd, rts in specs:
            jobs.append(dict(suite=suite_name, name=nm, N=256, L=384.0, zeta=z, mode=m, dt=dt,
                             T_eq=Teq, T_avg=Tavg, seed=sd, n_blocks=10, rec_ts=rts, rec_dt=20.0,
                             out_path=str(d / f"{nm}.npz")))

    elif suite_name == "L512_dx2p0":
        # Fixed box L=512, N=256, dx=2.0, tau_nu(q_min) = 7968.9; T_avg=120000 = 15.1 * tau_nu!
        # Includes full 6-activity NS sweep + unsteady & Stokes controls at BOTH z=0.013 and z=0.050.
        specs = [
            ("ns_z0.013_s101",     0.013, "ns",       2.5, 25000, 120000, 101, True),
            ("ns_z0.015_s101",     0.015, "ns",       2.5, 25000, 120000, 101, True),
            ("ns_z0.020_s101",     0.020, "ns",       2.5, 25000, 120000, 101, True),
            ("ns_z0.030_s101",     0.030, "ns",       2.5, 25000, 120000, 101, True),
            ("ns_z0.040_s101",     0.040, "ns",       2.5, 25000, 120000, 101, True),
            ("ns_z0.050_s101",     0.050, "ns",       2.5, 25000, 120000, 101, True),
            ("unstdy_z0.013_s101", 0.013, "unsteady", 2.5, 25000, 120000, 101, True),
            ("stokes_z0.013_s101", 0.013, "stokes",   1.25, 15000, 50000, 101, False),
            ("unstdy_z0.050_s101", 0.050, "unsteady", 2.5, 25000, 120000, 101, True),
            ("stokes_z0.050_s101", 0.050, "stokes",   1.25, 15000, 50000, 101, False),
        ]
        for nm, z, m, dt, Teq, Tavg, sd, rts in specs:
            jobs.append(dict(suite=suite_name, name=nm, N=256, L=512.0, zeta=z, mode=m, dt=dt,
                             T_eq=Teq, T_avg=Tavg, seed=sd, n_blocks=10, rec_ts=rts, rec_dt=25.0,
                             out_path=str(d / f"{nm}.npz")))

    elif suite_name == "L768_dx2p0":
        # Fixed box L=768, N=384, dx=2.0, tau_nu(q_min) = 17930.0; T_avg=100000 = 5.58 * tau_nu per seed!
        # Resolves k_1024 = 1.33, 2.67, 4.00, 5.33, 6.67, 8.00, 9.33, 10.67, 12.00, ...
        specs = [
            ("ns_z0.013_s101",     0.013, "ns",       2.5, 25000, 100000, 101, True),
            ("ns_z0.013_s102",     0.013, "ns",       2.5, 25000, 100000, 102, True),
            ("ns_z0.015_s101",     0.015, "ns",       2.5, 25000, 100000, 101, True),
            ("ns_z0.020_s101",     0.020, "ns",       2.5, 25000, 100000, 101, True),
            ("ns_z0.030_s101",     0.030, "ns",       2.5, 25000, 100000, 101, True),
            ("ns_z0.040_s101",     0.040, "ns",       2.5, 25000, 100000, 101, True),
            ("ns_z0.050_s101",     0.050, "ns",       2.5, 25000, 100000, 101, True),
            ("ns_z0.050_s102",     0.050, "ns",       2.5, 25000, 100000, 102, True),
            ("unstdy_z0.050_s101", 0.050, "unsteady", 2.5, 25000, 100000, 101, True),
            ("stokes_z0.050_s101", 0.050, "stokes",   1.25, 12500, 50000, 101, False),
        ]
        for nm, z, m, dt, Teq, Tavg, sd, rts in specs:
            jobs.append(dict(suite=suite_name, name=nm, N=384, L=768.0, zeta=z, mode=m, dt=dt,
                             T_eq=Teq, T_avg=Tavg, seed=sd, n_blocks=10, rec_ts=rts, rec_dt=25.0,
                             out_path=str(d / f"{nm}.npz")))
    else:
        raise ValueError(f"Unknown suite: {suite_name}")
    return jobs


def main():
    parser = argparse.ArgumentParser(description="PC-001650 reproducible production simulation runner")
    parser.add_argument("--suite", required=True,
                        choices=["dx_conv", "L384_dx1p5", "L512_dx2p0", "L768_dx2p0", "all"])
    parser.add_argument("--workers", type=int, default=10)
    parser.add_argument("--data-dir", type=str, default=str(Path(__file__).resolve().parent / "data"))
    args = parser.parse_args()

    # Warm up Numba cache before spawning worker pool
    sf = FastCBGSolver(N=32, L=64.0, zeta=0.02, mode="ns", dtype=np.float32)
    ph, xh, yh, wh = sf.init_random(seed=1, smooth_finite=True)
    sf.integrate(ph, xh, yh, wh, 2, 1.0)

    suites = ["dx_conv", "L384_dx1p5", "L512_dx2p0", "L768_dx2p0"] if args.suite == "all" else [args.suite]
    data_root = Path(args.data_dir)
    for sname in suites:
        jobs = build_suite(sname, data_root)
        print(f"\n=== Running suite '{sname}' ({len(jobs)} jobs, workers={args.workers}) ===", flush=True)
        t0 = time.time()
        with ProcessPoolExecutor(max_workers=min(args.workers, len(jobs))) as ex:
            results = list(ex.map(run_single_production, jobs))
        print(f"Suite '{sname}' completed in {time.time() - t0:.1f}s:")
        for r in results:
            print(f"  {r['name']:22s} ({r['elapsed']:6.1f}s): lv={r['lv']:5.1f} la={r['la']:5.1f} "
                  f"k_pk={r['k_pk']:5.1f} Sa={r['Sa']:6.1f} Prms={r['P_rms']:.3f} Pmax={r['P_max']:.2f} f>1={r['frac']:.4f}")


if __name__ == "__main__":
    main()
