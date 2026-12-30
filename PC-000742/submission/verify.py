#!/usr/bin/env python3
"""
Standalone Offline Verification Script for Physics Commons PC-000742 (PC-742):
Physical origin of the atmospheric mesoscale k^{-5/3} kinetic-energy spectrum.

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access.
Deterministic; runs in < 5 min on a single CPU core. Exits 0 if all checks pass.

Suites:
  1. Theorem 1 (Fixed-z 3D Horizontal KHM Identity for KE & APE, corrected T_div
     forms, exact Augier-Lindborg 2013 Eq. 23/35 equivalence, exact vertical-
     homogeneity equivalence to Deusebio, Augier & Lindborg 2014 Eqs. 1.7-1.8,
     and Hankel flux <-> S_3 inversion) and Proposition 1 (Mixed Catalytic Doppler S_3).
  2. Theorem 2 (Non-Hydrostatic Wave-Vortex Polarization Identity, corrected
     modal energy partitions & thermal-wind relation, normal-mode orthonormality,
     inviscid 3D Boussinesq conservation, 4-way triad conservation, IFRK4 convergence).
  3. Theorem 3 (Exact Bessel-I2 / Kummer-1F1 Solution of Steady Vertical-Propagation
     Weak-Doppler Diffusion PDE, O(ds^2) Crank-Nicolson convergence, valid weak-eddy
     asymptotic benchmark, and quantitative KSV-breakdown audit at Earth UTLS 200-500 km
     plus elementary linear tropopause scales).
  4. Direct 3D Pseudospectral Rotating Stratified Boussinesq PDE Simulations
     (48x48x32, N/f=32, strict cubic dealiasing) across Regimes A, B, C with both
     KE and APE Theorem 1 budgets, 4-way triad fluxes, and structure-function budgets.
  5. Live Long-Time 3D Variable-N(z) Tropopause Boussinesq PDE Simulation (48x48x36,
     N_UT=16 f0 -> N_LS=32 f0, T_end=60.0 = 9.5 inertial periods, zero interior drag):
     reproduces the round-1 start-up transient t in (7.2, 9.9], the reviewer's t=25.2
     spin-up check t in (25.2, 27.9], and consecutive late-time windows (36.0, 48.0]
     and (48.0, 60.0] demonstrating levelling off and reporting all k=5-10 slopes.
  6. Independent Audit of Archived Production Runs:
     - 10 homogeneous exp1_* runs (48x48x32, 64x64x48, 96x96x48, 96x96x64): strict
       dealiasing, conservation, live Suite 4 match, common-window [5,10] + lattice-
       normalized + extended slopes, triad shares, KE/APE Theorem 1 & S_3 budgets.
     - 3 long-time tropopause runs: exp2b_48x48x36.json (T_end=120, 19.1 inertial
       periods, live Suite 5 bit-for-bit match up to t=60 and stationarity across
       (60,90] vs (90,120]), exp2b_48x48x36_seed177.json (independent seed check),
       and exp2b_64x64x48.json (T_end=72, 11.5 inertial periods, stationarity across
       (40,56] vs (56,72] with [5,10] and [6,14] slopes).
"""
import json
import os
import time
import numpy as np
from scipy.fft import rfftn, irfftn, fft2, ifft2
from scipy.special import jv, ive, gamma, hyp1f1
from scipy.integrate import quad
from scipy.linalg import solve_banded


# =============================================================================
# Shared Homogeneous Regime Configurations (Common across 48, 64, 96 grids)
# =============================================================================
REGIME_BASE_CFGS = {
    'A': dict(
        label='Catalytic-LowRo',
        eps_G=1.2e-4, eps_W=3.5e-5, alpha_hypo=0.25, k_hypo=2.0,
        nu0=0.45, T_spin=20.0, T_avg=10.0,
        kh_G=(2.0, 3.5), kz_G=(1.2, 3.5), kh_W=(3.0, 4.8), w_W=(1.6, 2.5),
        U_init=0.08, seed=42,
    ),
    'B': dict(
        label='FiniteRo-Transition',
        eps_G=1.5e-3, eps_W=4.0e-4, alpha_hypo=0.50, k_hypo=2.0,
        nu0=0.90, T_spin=10.0, T_avg=5.0,
        kh_G=(1.8, 3.2), kz_G=(1.0, 3.0), kh_W=(2.8, 4.5), w_W=(1.4, 2.4),
        U_init=0.18, seed=43,
    ),
    'C': dict(
        label='PureG-HighRo',
        eps_G=8.0e-3, eps_W=0.0, alpha_hypo=0.80, k_hypo=2.0,
        nu0=1.80, T_spin=7.2, T_avg=3.6,
        kh_G=(1.8, 3.2), kz_G=(1.0, 3.0), kh_W=(2.8, 4.5), w_W=(1.4, 2.4),
        U_init=0.32, seed=44,
    ),
}


# =============================================================================
# Core 3D Pseudospectral Rotating Stratified Boussinesq Solver
# =============================================================================
class Boussinesq3D:
    def __init__(self, Nx=48, Ny=48, Nz=32, f0=1.0, N0=32.0,
                 Lx=2*np.pi, Ly=2*np.pi, Lz=None,
                 nu_h=0.0, nu_z=0.0, p_visc=4,
                 alpha_hypo=0.0, k_hypo=2.0, workers=1):
        self.Nx, self.Ny, self.Nz = int(Nx), int(Ny), int(Nz)
        self.f0 = float(f0)
        self.N0 = float(N0)
        self.Lx = float(Lx)
        self.Ly = float(Ly)
        self.Lz = float(Lx * (f0 / N0)) if Lz is None else float(Lz)
        self.workers = int(workers)

        self.kx = np.fft.fftfreq(self.Nx, d=self.Lx/(2*np.pi*self.Nx))
        self.ky = np.fft.fftfreq(self.Ny, d=self.Ly/(2*np.pi*self.Ny))
        self.kz = np.fft.rfftfreq(self.Nz, d=self.Lz/(2*np.pi*self.Nz))
        KX, KY, KZ = np.meshgrid(self.kx, self.ky, self.kz, indexing='ij')
        self.KX, self.KY, self.KZ = KX, KY, KZ
        self.iKX = (-1j * KX).astype(np.complex128)
        self.iKY = (-1j * KY).astype(np.complex128)
        self.iKZ = (-1j * KZ).astype(np.complex128)
        self.KH2 = KX**2 + KY**2
        self.KH = np.sqrt(self.KH2)
        self.K2 = self.KH2 + KZ**2
        self.K = np.sqrt(self.K2)
        self.KZs = (self.f0 / self.N0) * KZ
        self.K_qg = np.sqrt(self.KH2 + self.KZs**2)

        # Strict < N/3 dealiasing guarantees zero aliasing even for cubic products (3*kmax < N)!
        self.kmax_int = (self.Nx - 1) // 3
        self.kzmax_int = (self.Nz - 1) // 3
        kx_cut = self.kmax_int * (2*np.pi / self.Lx)
        ky_cut = ((self.Ny - 1) // 3) * (2*np.pi / self.Ly)
        kz_cut = self.kzmax_int * (2*np.pi / self.Lz)
        self.dealias = ((np.abs(KX) <= kx_cut + 1e-12) &
                        (np.abs(KY) <= ky_cut + 1e-12) &
                        (np.abs(KZ) <= kz_cut + 1e-12))
        self.dealias[0, 0, 0] = False

        w_rfft = np.full(self.Nz // 2 + 1, 2.0)
        w_rfft[0] = 1.0
        if self.Nz % 2 == 0:
            w_rfft[-1] = 1.0
        self.w_rfft = w_rfft[None, None, :] / float(self.Nx * self.Ny * self.Nz)**2

        self._build_basis()

        self.D_rate = nu_h * (self.KH2**p_visc) + nu_z * ((self.KZs**2)**p_visc)
        if alpha_hypo > 0.0:
            low_mask = (self.K_qg > 0) & (self.K_qg <= k_hypo)
            self.D_rate = self.D_rate + alpha_hypo * low_mask

        # Preallocated FFT work buffers and integrating-factor caches (algebraically identical)
        self._buf_k4 = np.empty((4,) + KX.shape, dtype=np.complex128)
        self._buf_p9 = np.empty((9, self.Nx, self.Ny, self.Nz), dtype=np.float64)
        self._buf_p13 = np.empty((13, self.Nx, self.Ny, self.Nz), dtype=np.float64)
        self._exp_cache_rk2 = None
        self._exp_cache_rk4 = None

    def _build_basis(self):
        KX, KY, KZ = self.KX, self.KY, self.KZ
        KH, K = self.KH, self.K
        f0, N0 = self.f0, self.N0

        mask_kh = KH > 0
        mask_v = (~mask_kh) & (KZ > 0)
        inv_kh = np.where(mask_kh, 1.0 / np.where(mask_kh, KH, 1.0), 0.0)
        inv_k = np.where(K > 0, 1.0 / np.where(K > 0, K, 1.0), 0.0)

        self.e1x = np.where(mask_kh, -KY * inv_kh, np.where(mask_v, 1.0, 0.0))
        self.e1y = np.where(mask_kh,  KX * inv_kh, 0.0)
        self.e2x = np.where(mask_kh,  KX * KZ * inv_kh * inv_k, 0.0)
        self.e2y = np.where(mask_kh,  KY * KZ * inv_kh * inv_k, np.where(mask_v, 1.0, 0.0))
        self.e2z = np.where(mask_kh, -KH * inv_k, 0.0)

        alpha = np.where(mask_kh, f0 * KZ * inv_k, np.where(mask_v, -f0, 0.0))
        beta = np.where(mask_kh, N0 * KH * inv_k, 0.0)
        omega = np.sqrt(alpha**2 + beta**2)
        inv_w = np.where(omega > 0, 1.0 / np.where(omega > 0, omega, 1.0), 0.0)
        self.omega = omega
        self.c_a = alpha * inv_w
        self.c_b = beta * inv_w

    def fft(self, a):
        return rfftn(a, workers=self.workers)

    def ifft(self, ak):
        return irfftn(ak, s=(self.Nx, self.Ny, self.Nz), workers=self.workers)

    def modes_to_ch(self, G, Wp, Wm):
        s2 = np.sqrt(0.5)
        Wsum = s2 * (Wp + Wm)
        Wdif = s2 * (Wp - Wm)
        return (self.c_b * G - self.c_a * Wsum,
                -1j * Wdif,
                self.c_a * G + self.c_b * Wsum)

    def ch_to_modes(self, phi1, phi2, phi3):
        s2 = np.sqrt(0.5)
        G = self.c_b * phi1 + self.c_a * phi3
        Wsum = -self.c_a * phi1 + self.c_b * phi3
        Wdif = 1j * phi2
        return G, s2 * (Wsum + Wdif), s2 * (Wsum - Wdif)

    def ch_to_uvwb_k(self, phi1, phi2, phi3):
        return (phi1 * self.e1x + phi2 * self.e2x,
                phi1 * self.e1y + phi2 * self.e2y,
                phi2 * self.e2z,
                self.N0 * phi3)

    def uvwb_k_to_ch(self, uk, vk, wk, bk):
        return (uk * self.e1x + vk * self.e1y,
                uk * self.e2x + vk * self.e2y + wk * self.e2z,
                bk / self.N0)

    def modes_to_uvwb_k(self, G, Wp, Wm):
        return self.ch_to_uvwb_k(*self.modes_to_ch(G, Wp, Wm))

    def modes_to_phys(self, G, Wp, Wm):
        uk, vk, wk, bk = self.modes_to_uvwb_k(G, Wp, Wm)
        return self.ifft(uk), self.ifft(vk), self.ifft(wk), self.ifft(bk)

    def nonlinear_ch(self, phi1, phi2, phi3, extra_N2_phys=None, extra_force_phys=None):
        self._buf_k4[0] = phi1 * self.e1x + phi2 * self.e2x
        self._buf_k4[1] = phi1 * self.e1y + phi2 * self.e2y
        self._buf_k4[2] = phi2 * self.e2z
        self._buf_k4[3] = self.N0 * phi3
        uvwb = irfftn(self._buf_k4, s=(self.Nx, self.Ny, self.Nz), axes=(1, 2, 3), workers=self.workers)
        u, v, w, b = uvwb[0], uvwb[1], uvwb[2], uvwb[3]

        if extra_N2_phys is None and extra_force_phys is None:
            bp = self._buf_p9
            np.multiply(u, u, out=bp[0]); np.multiply(u, v, out=bp[1]); np.multiply(u, w, out=bp[2])
            np.multiply(v, v, out=bp[3]); np.multiply(v, w, out=bp[4]); np.multiply(w, w, out=bp[5])
            np.multiply(u, b, out=bp[6]); np.multiply(v, b, out=bp[7]); np.multiply(w, b, out=bp[8])
            pk = rfftn(bp, axes=(1, 2, 3), workers=self.workers)
            nu_x = self.iKX * pk[0] + self.iKY * pk[1] + self.iKZ * pk[2]
            nu_y = self.iKX * pk[1] + self.iKY * pk[3] + self.iKZ * pk[4]
            nu_z = self.iKX * pk[2] + self.iKY * pk[4] + self.iKZ * pk[5]
            nb   = self.iKX * pk[6] + self.iKY * pk[7] + self.iKZ * pk[8]
        else:
            fx = fy = fz = fb = None
            if extra_force_phys is not None:
                fx, fy, fz, fb = extra_force_phys(u, v, w, b)
            bp = self._buf_p13
            np.multiply(u, u, out=bp[0]); np.multiply(u, v, out=bp[1]); np.multiply(u, w, out=bp[2])
            np.multiply(v, v, out=bp[3]); np.multiply(v, w, out=bp[4]); np.multiply(w, w, out=bp[5])
            np.multiply(u, b, out=bp[6]); np.multiply(v, b, out=bp[7]); np.multiply(w, b, out=bp[8])
            idx = 9
            ix_fx = ix_fy = ix_fz = ix_fb = -1
            if fx is not None:
                bp[idx] = fx; ix_fx = idx; idx += 1
            if fy is not None:
                bp[idx] = fy; ix_fy = idx; idx += 1
            if fz is not None:
                bp[idx] = fz; ix_fz = idx; idx += 1
            if extra_N2_phys is not None and fb is not None:
                bp[idx] = fb - extra_N2_phys * w; ix_fb = idx; idx += 1
            elif extra_N2_phys is not None:
                bp[idx] = -extra_N2_phys * w; ix_fb = idx; idx += 1
            elif fb is not None:
                bp[idx] = fb; ix_fb = idx; idx += 1
            pk = rfftn(bp[:idx], axes=(1, 2, 3), workers=self.workers)
            nu_x = self.iKX * pk[0] + self.iKY * pk[1] + self.iKZ * pk[2]
            nu_y = self.iKX * pk[1] + self.iKY * pk[3] + self.iKZ * pk[4]
            nu_z = self.iKX * pk[2] + self.iKY * pk[4] + self.iKZ * pk[5]
            nb   = self.iKX * pk[6] + self.iKY * pk[7] + self.iKZ * pk[8]
            if ix_fx >= 0: nu_x = nu_x + pk[ix_fx]
            if ix_fy >= 0: nu_y = nu_y + pk[ix_fy]
            if ix_fz >= 0: nu_z = nu_z + pk[ix_fz]
            if ix_fb >= 0: nb   = nb   + pk[ix_fb]

        n1, n2, n3 = self.uvwb_k_to_ch(nu_x, nu_y, nu_z, nb)
        return n1 * self.dealias, n2 * self.dealias, n3 * self.dealias

    def step_ifrk2(self, G, Wp, Wm, dt, force_modes=None, extra_N2_phys=None, extra_force_phys=None):
        if self._exp_cache_rk2 is None or self._exp_cache_rk2[0] != dt:
            ef_G = np.exp(-dt * self.D_rate)
            ef_p = ef_G * np.exp(-1j * dt * self.omega)
            ef_m = ef_G * np.exp(+1j * dt * self.omega)
            self._exp_cache_rk2 = (dt, ef_G, ef_p, ef_m)
        else:
            _, ef_G, ef_p, ef_m = self._exp_cache_rk2

        def nl_modes(g, wp, wm):
            p1, p2, p3 = self.modes_to_ch(g, wp, wm)
            n1, n2, n3 = self.nonlinear_ch(p1, p2, p3, extra_N2_phys, extra_force_phys)
            ng, nwp, nwm = self.ch_to_modes(n1, n2, n3)
            if force_modes is not None:
                fg, fwp, fwm = force_modes
                ng = ng + fg; nwp = nwp + fwp; nwm = nwm + fwm
            return ng, nwp, nwm

        k1G, k1p, k1m = nl_modes(G, Wp, Wm)
        Gp = ef_G * (G + dt * k1G); pp = ef_p * (Wp + dt * k1p); mp = ef_m * (Wm + dt * k1m)
        k2G, k2p, k2m = nl_modes(Gp, pp, mp)
        return ((ef_G * G + 0.5*dt*(ef_G*k1G + k2G)) * self.dealias,
                (ef_p * Wp + 0.5*dt*(ef_p*k1p + k2p)) * self.dealias,
                (ef_m * Wm + 0.5*dt*(ef_m*k1m + k2m)) * self.dealias)

    def step_ifrk4(self, G, Wp, Wm, dt, force_modes=None, extra_N2_phys=None, extra_force_phys=None):
        if self._exp_cache_rk4 is None or self._exp_cache_rk4[0] != dt:
            eh_G = np.exp(-0.5 * dt * self.D_rate)
            eh_p = eh_G * np.exp(-0.5j * dt * self.omega)
            eh_m = eh_G * np.exp(+0.5j * dt * self.omega)
            ef_G = eh_G * eh_G; ef_p = eh_p * eh_p; ef_m = eh_m * eh_m
            self._exp_cache_rk4 = (dt, eh_G, eh_p, eh_m, ef_G, ef_p, ef_m)
        else:
            _, eh_G, eh_p, eh_m, ef_G, ef_p, ef_m = self._exp_cache_rk4

        def nl_modes(g, wp, wm):
            p1, p2, p3 = self.modes_to_ch(g, wp, wm)
            n1, n2, n3 = self.nonlinear_ch(p1, p2, p3, extra_N2_phys, extra_force_phys)
            ng, nwp, nwm = self.ch_to_modes(n1, n2, n3)
            if force_modes is not None:
                fg, fwp, fwm = force_modes
                ng = ng + fg; nwp = nwp + fwp; nwm = nwm + fwm
            return ng, nwp, nwm

        k1G, k1p, k1m = nl_modes(G, Wp, Wm)
        k2G, k2p, k2m = nl_modes(eh_G*(G + 0.5*dt*k1G), eh_p*(Wp + 0.5*dt*k1p), eh_m*(Wm + 0.5*dt*k1m))
        k3G, k3p, k3m = nl_modes(eh_G*G + 0.5*dt*k2G, eh_p*Wp + 0.5*dt*k2p, eh_m*Wm + 0.5*dt*k2m)
        k4G, k4p, k4m = nl_modes(ef_G*G + dt*eh_G*k3G, ef_p*Wp + dt*eh_p*k3p, ef_m*Wm + dt*eh_m*k3m)

        return ((ef_G*G + (dt/6.0)*(ef_G*k1G + 2.0*eh_G*(k2G + k3G) + k4G)) * self.dealias,
                (ef_p*Wp + (dt/6.0)*(ef_p*k1p + 2.0*eh_p*(k2p + k3p) + k4p)) * self.dealias,
                (ef_m*Wm + (dt/6.0)*(ef_m*k1m + 2.0*eh_m*(k2m + k3m) + k4m)) * self.dealias)

    def total_energies(self, G, Wp, Wm):
        EG = float(0.5 * np.sum(self.w_rfft * np.abs(G)**2))
        EW = float(0.5 * np.sum(self.w_rfft * (np.abs(Wp)**2 + np.abs(Wm)**2)))
        return EG, EW, EG + EW

    def horizontal_spectra(self, G, Wp, Wm):
        kmax = self.kmax_int
        bins = np.rint(self.KH * (self.Lx / (2*np.pi))).astype(int)
        eG = 0.5 * self.w_rfft * np.abs(G)**2
        eW = 0.5 * self.w_rfft * (np.abs(Wp)**2 + np.abs(Wm)**2)
        phi1, phi2, phi3 = self.modes_to_ch(G, Wp, Wm)
        uk, vk, wk, _ = self.ch_to_uvwb_k(phi1, phi2, phi3)
        mask_kh = self.KH > 0
        eR = 0.5 * self.w_rfft * np.where(mask_kh, np.abs(phi1)**2, np.abs(uk)**2 + np.abs(vk)**2)
        eD = 0.5 * self.w_rfft * np.where(mask_kh, np.abs(phi2 * self.e2x)**2 + np.abs(phi2 * self.e2y)**2, 0.0)
        ew = 0.5 * self.w_rfft * np.abs(wk)**2
        eP = 0.5 * self.w_rfft * np.abs(phi3)**2
        ks = np.arange(1, kmax + 1)
        out = {name: np.zeros(len(ks)) for name in ('EG', 'EW', 'ER', 'ED', 'EP', 'Ew', 'EK')}
        for i, k in enumerate(ks):
            m = (bins == k)
            out['EG'][i] = np.sum(eG[m]); out['EW'][i] = np.sum(eW[m])
            out['ER'][i] = np.sum(eR[m]); out['ED'][i] = np.sum(eD[m])
            out['EP'][i] = np.sum(eP[m]); out['Ew'][i] = np.sum(ew[m])
            out['EK'][i] = out['ER'][i] + out['ED'][i]
        return ks, out

    def triad_fluxes(self, G, Wp, Wm):
        kmax = self.kmax_int
        zero = np.zeros_like(G)
        uGk, vGk, wGk, bGk = self.modes_to_uvwb_k(G, zero, zero)
        uWk, vWk, wWk, bWk = self.modes_to_uvwb_k(zero, Wp, Wm)
        uG, vG, wG, bG = self.ifft(uGk), self.ifft(vGk), self.ifft(wGk), self.ifft(bGk)
        uW, vW, wW, bW = self.ifft(uWk), self.ifft(vWk), self.ifft(wWk), self.ifft(bWk)

        def adv_pair(ua, va, wa, ub, vb, wb, bb):
            ax = -1j * (self.KX * self.fft(ua*ub) + self.KY * self.fft(va*ub) + self.KZ * self.fft(wa*ub))
            ay = -1j * (self.KX * self.fft(ua*vb) + self.KY * self.fft(va*vb) + self.KZ * self.fft(wa*vb))
            az = -1j * (self.KX * self.fft(ua*wb) + self.KY * self.fft(va*wb) + self.KZ * self.fft(wa*wb))
            ab = -1j * (self.KX * self.fft(ua*bb) + self.KY * self.fft(va*bb) + self.KZ * self.fft(wa*bb))
            return ax*self.dealias, ay*self.dealias, az*self.dealias, ab*self.dealias

        aGG = adv_pair(uG, vG, wG, uG, vG, wG, bG)
        aGW1 = adv_pair(uG, vG, wG, uW, vW, wW, bW)
        aGW2 = adv_pair(uW, vW, wW, uG, vG, wG, bG)
        aGW = tuple(x + y for x, y in zip(aGW1, aGW2))
        aWW = adv_pair(uW, vW, wW, uW, vW, wW, bW)

        def dot_tot(Xk, Ak):
            return self.w_rfft * np.real(
                np.conj(Xk[0])*Ak[0] + np.conj(Xk[1])*Ak[1] + np.conj(Xk[2])*Ak[2]
                + np.conj(Xk[3])*Ak[3] / (self.N0**2)
            )

        XG = (uGk, vGk, wGk, bGk); XW = (uWk, vWk, wWk, bWk)
        T_tot = {
            'GGG': dot_tot(XG, aGG),
            'GGW': dot_tot(XG, aGW) + dot_tot(XW, aGG),
            'GWW': dot_tot(XG, aWW) + dot_tot(XW, aGW),
            'WWW': dot_tot(XW, aWW),
            'GWW_adv': dot_tot(XW, aGW1),
            'GWW_shear': dot_tot(XW, aGW2),
            'GWW_back': dot_tot(XG, aWW),
        }
        bins = np.rint(self.KH * (self.Lx / (2*np.pi))).astype(int)
        ks = np.arange(1, kmax + 1)
        Pi_tot = {}
        for key, arr in T_tot.items():
            t_shell = np.array([np.sum(arr[bins == k]) for k in range(0, kmax + 2)])
            Pi_tot[key] = np.array([np.sum(t_shell[k:]) for k in ks])
        return ks, Pi_tot, {k: float(np.sum(v)) for k, v in T_tot.items()}

    def fixed_z_khm_and_s3(self, G, Wp, Wm, iz_list):
        zero = np.zeros_like(G)
        uGk, vGk, wGk, bGk = self.modes_to_uvwb_k(G, zero, zero)
        uWk, vWk, wWk, bWk = self.modes_to_uvwb_k(zero, Wp, Wm)
        uk = uGk + uWk; vk = vGk + vWk; wk = wGk + wWk; bk = bGk + bWk
        u = self.ifft(uk); v = self.ifft(vk); w = self.ifft(wk); b = self.ifft(bk)
        uG = self.ifft(uGk); vG = self.ifft(vGk)
        uW = self.ifft(uWk); vW = self.ifft(vWk); bW = self.ifft(bWk)
        d = self.ifft(1j*(self.KX*uk + self.KY*vk))
        uz = self.ifft(1j*self.KZ*uk); vz = self.ifft(1j*self.KZ*vk)
        ux = self.ifft(1j*self.KX*uk); uy = self.ifft(1j*self.KY*uk)
        vx = self.ifft(1j*self.KX*vk); vy = self.ifft(1j*self.KY*vk)
        bx = self.ifft(1j*self.KX*bk); by = self.ifft(1j*self.KY*bk); bz = self.ifft(1j*self.KZ*bk)

        Nx, Ny = self.Nx, self.Ny
        KX2, KY2 = np.meshgrid(self.kx, self.ky, indexing='ij')
        KH2_sq = KX2**2 + KY2**2
        KH2_2d = np.sqrt(KH2_sq)
        inv_kh2_sq = np.where(KH2_sq > 0, 1.0 / np.where(KH2_sq > 0, KH2_sq, 1.0), 0.0)

        def corr2(A, B): return ifft2(np.conj(fft2(A)) * fft2(B)).real / (Nx * Ny)
        def f2(a): return fft2(a) / (Nx * Ny)

        rx = np.fft.fftfreq(Nx, d=1.0/self.Lx); ry = np.fft.fftfreq(Ny, d=1.0/self.Ly)
        RX, RY = np.meshgrid(rx, ry, indexing='ij')
        R = np.sqrt(RX**2 + RY**2)
        R_safe = np.where(R > 0, R, 1.0)
        cos_r = np.where(R > 0, RX / R_safe, 0.0); sin_r = np.where(R > 0, RY / R_safe, 0.0)

        def V_vec(ua, va, ub, vb):
            bsq = ub**2 + vb**2; ones = np.ones_like(ua)
            vx_ = (corr2(ones, ua*bsq) + corr2(bsq, ua) - 2*corr2(ub, ua*ub) - 2*corr2(vb, ua*vb)
                   - corr2(ua, bsq) - corr2(ua*bsq, ones) + 2*corr2(ua*ub, ub) + 2*corr2(ua*vb, vb))
            vy_ = (corr2(ones, va*bsq) + corr2(bsq, va) - 2*corr2(ub, va*ub) - 2*corr2(vb, va*vb)
                   - corr2(va, bsq) - corr2(va*bsq, ones) + 2*corr2(va*ub, ub) + 2*corr2(va*vb, vb))
            return vx_, vy_

        def V_scalar(ua, va, sb):
            bsq = sb**2; ones = np.ones_like(ua)
            vx_ = (corr2(ones, ua*bsq) + corr2(bsq, ua) - 2*corr2(sb, ua*sb)
                   - corr2(ua, bsq) - corr2(ua*bsq, ones) + 2*corr2(ua*sb, sb))
            vy_ = (corr2(ones, va*bsq) + corr2(bsq, va) - 2*corr2(sb, va*sb)
                   - corr2(va, bsq) - corr2(va*bsq, ones) + 2*corr2(va*sb, sb))
            return vx_, vy_

        def V_cross(ua, va, ub, vb, uc, vc):
            bc = ub*uc + vb*vc; ones = np.ones_like(ua)
            vx_ = 2.0*(corr2(ones, ua*bc) + corr2(bc, ua) - corr2(ub, ua*uc) - corr2(uc, ua*ub)
                       - corr2(vb, ua*vc) - corr2(vc, ua*vb)
                       - corr2(ua, bc) - corr2(ua*bc, ones) + corr2(ua*ub, uc) + corr2(ua*uc, ub)
                       + corr2(ua*vb, vc) + corr2(ua*vc, vb))
            vy_ = 2.0*(corr2(ones, va*bc) + corr2(bc, va) - corr2(ub, va*uc) - corr2(uc, va*ub)
                       - corr2(vb, va*vc) - corr2(vc, va*vb)
                       - corr2(va, bc) - corr2(va*bc, ones) + corr2(va*ub, uc) + corr2(va*uc, ub)
                       + corr2(va*vb, vc) + corr2(va*vc, vb))
            return vx_, vy_

        Vx_tot = np.zeros((Nx, Ny)); Vy_tot = np.zeros((Nx, Ny))
        Vx_GGG = np.zeros((Nx, Ny)); Vy_GGG = np.zeros((Nx, Ny))
        Vx_GWW = np.zeros((Nx, Ny)); Vy_GWW = np.zeros((Nx, Ny))
        Vx_GWW_dop = np.zeros((Nx, Ny)); Vy_GWW_dop = np.zeros((Nx, Ny))
        Vx_WWW = np.zeros((Nx, Ny)); Vy_WWW = np.zeros((Nx, Ny))
        Vx_R = np.zeros((Nx, Ny)); Vy_R = np.zeros((Nx, Ny))
        VAx_tot = np.zeros((Nx, Ny)); VAy_tot = np.zeros((Nx, Ny))
        VAx_GWW_dop = np.zeros((Nx, Ny)); VAy_GWW_dop = np.zeros((Nx, Ny))

        TK_spec_k = np.zeros((Nx, Ny)); TS3_spec_k = np.zeros((Nx, Ny))
        Tdiv_spec_k = np.zeros((Nx, Ny)); Tvert_spec_k = np.zeros((Nx, Ny))
        TS3R_spec_k = np.zeros((Nx, Ny)); TR_spec_k = np.zeros((Nx, Ny))
        TA_spec_k = np.zeros((Nx, Ny)); TSA_spec_k = np.zeros((Nx, Ny))
        TAdiv_spec_k = np.zeros((Nx, Ny)); TAvert_spec_k = np.zeros((Nx, Ny))
        max_thm1_err = 0.0
        max_thm1_A_err = 0.0
        invN2 = 1.0 / (self.N0**2)

        iz_list = list(iz_list)
        n_z = len(iz_list)
        for iz in iz_list:
            u2, v2, w2, d2 = u[:,:,iz], v[:,:,iz], w[:,:,iz], d[:,:,iz]
            uz2, vz2 = uz[:,:,iz], vz[:,:,iz]
            ux2, uy2, vx2, vy2 = ux[:,:,iz], uy[:,:,iz], vx[:,:,iz], vy[:,:,iz]
            b2, bx2, by2, bz2 = b[:,:,iz], bx[:,:,iz], by[:,:,iz], bz[:,:,iz]

            # 2D rotational component on this z-slice (div u_R = 0 identically)
            u2k_raw, v2k_raw = fft2(u2), fft2(v2)
            zeta_2k = 1j*(KX2*v2k_raw - KY2*u2k_raw)
            psi_2k = -zeta_2k * inv_kh2_sq
            uR = ifft2(-1j*KY2*psi_2k).real
            vR = ifft2(1j*KX2*psi_2k).real
            uRx = ifft2(1j*KX2*(-1j*KY2*psi_2k)).real
            uRy = ifft2(1j*KY2*(-1j*KY2*psi_2k)).real
            vRx = ifft2(1j*KX2*(1j*KX2*psi_2k)).real
            vRy = ifft2(1j*KY2*(1j*KX2*psi_2k)).real

            vx_t, vy_t = V_vec(u2, v2, u2, v2)
            vx_ggg, vy_ggg = V_vec(uG[:,:,iz], vG[:,:,iz], uG[:,:,iz], vG[:,:,iz])
            vx_gww1, vy_gww1 = V_vec(uG[:,:,iz], vG[:,:,iz], uW[:,:,iz], vW[:,:,iz])
            vx_gww2, vy_gww2 = V_cross(uW[:,:,iz], vW[:,:,iz], uG[:,:,iz], vG[:,:,iz], uW[:,:,iz], vW[:,:,iz])
            vx_www, vy_www = V_vec(uW[:,:,iz], vW[:,:,iz], uW[:,:,iz], vW[:,:,iz])
            vx_r, vy_r = V_vec(uR, vR, u2, v2)
            vax_t, vay_t = V_scalar(u2, v2, b2)
            vax_dop, vay_dop = V_scalar(uG[:,:,iz], vG[:,:,iz], bW[:,:,iz])

            Vx_tot += vx_t / n_z; Vy_tot += vy_t / n_z
            Vx_GGG += vx_ggg / n_z; Vy_GGG += vy_ggg / n_z
            Vx_GWW_dop += vx_gww1 / n_z; Vy_GWW_dop += vy_gww1 / n_z
            Vx_GWW += (vx_gww1 + vx_gww2) / n_z; Vy_GWW += (vy_gww1 + vy_gww2) / n_z
            Vx_WWW += vx_www / n_z; Vy_WWW += vy_www / n_z
            Vx_R += vx_r / n_z; Vy_R += vy_r / n_z
            VAx_tot += (invN2 * vax_t) / n_z; VAy_tot += (invN2 * vay_t) / n_z
            VAx_GWW_dop += (invN2 * vax_dop) / n_z; VAy_GWW_dop += (invN2 * vay_dop) / n_z

            u2k, v2k = f2(u2), f2(v2); uz2k, vz2k = f2(uz2), f2(vz2)
            uRk, vRk = f2(uR), f2(vR)
            TK_hor_k = -np.real(np.conj(u2k)*f2(u2*ux2 + v2*uy2 + 0.5*d2*u2)
                                + np.conj(v2k)*f2(u2*vx2 + v2*vy2 + 0.5*d2*v2))
            TK_vert_k = 0.5*np.real(np.conj(uz2k)*f2(w2*u2) + np.conj(vz2k)*f2(w2*v2)
                                    - np.conj(u2k)*f2(w2*uz2) - np.conj(v2k)*f2(w2*vz2))
            TK_k = TK_hor_k + TK_vert_k
            TR_k = -np.real(np.conj(uRk)*f2(uR*uRx + vR*uRy) + np.conj(vRk)*f2(uR*vRx + vR*vRy))

            u2_sq = u2**2 + v2**2
            T_div_r = 0.25 * (corr2(u2_sq, d2) + corr2(d2, u2_sq)
                              - corr2(d2*u2, u2) - corr2(d2*v2, v2)
                              - corr2(u2, d2*u2) - corr2(v2, d2*v2))
            T_vert_r = 0.25 * (corr2(u2, w2*uz2) + corr2(v2, w2*vz2) - corr2(uz2, w2*u2) - corr2(vz2, w2*v2)
                               - corr2(w2*u2, uz2) - corr2(w2*v2, vz2) + corr2(w2*uz2, u2) + corr2(w2*vz2, v2))
            TS3_k = 0.25 * np.real(1j*KX2*f2(vx_t) + 1j*KY2*f2(vy_t))
            TS3R_k = 0.25 * np.real(1j*KX2*f2(vx_r) + 1j*KY2*f2(vy_r))
            Tdiv_k = np.real(f2(T_div_r)); Tvert_k = np.real(f2(T_vert_r))
            max_thm1_err = max(max_thm1_err, float(np.max(np.abs(TK_k - (TS3_k - Tdiv_k - Tvert_k)))))

            # APE fixed-z KHM
            b2k, bz2k = f2(b2), f2(bz2)
            TA_hor_k = -invN2 * np.real(np.conj(b2k)*f2(u2*bx2 + v2*by2 + 0.5*d2*b2))
            TA_vert_k = 0.5*invN2 * np.real(np.conj(bz2k)*f2(w2*b2) - np.conj(b2k)*f2(w2*bz2))
            TA_k = TA_hor_k + TA_vert_k
            b2_sq = b2**2
            TA_div_r = (0.25*invN2) * (corr2(b2_sq, d2) + corr2(d2, b2_sq) - corr2(d2*b2, b2) - corr2(b2, d2*b2))
            TA_vert_r = (0.25*invN2) * (corr2(b2, w2*bz2) - corr2(bz2, w2*b2) - corr2(w2*b2, bz2) + corr2(w2*bz2, b2))
            TSA_k = (0.25*invN2) * np.real(1j*KX2*f2(vax_t) + 1j*KY2*f2(vay_t))
            TAdiv_k = np.real(f2(TA_div_r)); TAvert_k = np.real(f2(TA_vert_r))
            max_thm1_A_err = max(max_thm1_A_err, float(np.max(np.abs(TA_k - (TSA_k - TAdiv_k - TAvert_k)))))

            TK_spec_k += TK_k / n_z; TS3_spec_k += TS3_k / n_z
            Tdiv_spec_k += Tdiv_k / n_z; Tvert_spec_k += Tvert_k / n_z
            TS3R_spec_k += TS3R_k / n_z; TR_spec_k += TR_k / n_z
            TA_spec_k += TA_k / n_z; TSA_spec_k += TSA_k / n_z
            TAdiv_spec_k += TAdiv_k / n_z; TAvert_spec_k += TAvert_k / n_z

        dx = self.Lx / Nx
        r_bins = np.rint(R / dx).astype(int)
        rmax = Nx // 2 - 1
        rs = np.arange(1, rmax + 1) * dx
        def radial_avg(Vx, Vy):
            proj = cos_r * Vx + sin_r * Vy
            return np.array([np.mean(proj[r_bins == ib]) for ib in range(1, rmax + 1)])

        S3_tot = radial_avg(Vx_tot, Vy_tot)
        S3_GGG = radial_avg(Vx_GGG, Vy_GGG)
        S3_GWW = radial_avg(Vx_GWW, Vy_GWW)
        S3_GWW_dop = radial_avg(Vx_GWW_dop, Vy_GWW_dop)
        S3_WWW = radial_avg(Vx_WWW, Vy_WWW)
        S3_GGW = S3_tot - S3_GGG - S3_GWW - S3_WWW
        S3_R = radial_avg(Vx_R, Vy_R)
        S3_A_tot = radial_avg(VAx_tot, VAy_tot)
        S3_A_GWW_dop = radial_avg(VAx_GWW_dop, VAy_GWW_dop)

        kmax = self.kmax_int
        kbins = np.rint(KH2_2d * (self.Lx / (2*np.pi))).astype(int)
        ks = np.arange(1, kmax + 1)
        def to_flux(Tk):
            sh = np.array([np.sum(Tk[kbins == k]) for k in range(0, kmax + 2)])
            return np.array([np.sum(sh[k:]) for k in ks])

        return {
            'rs': rs, 'S3_tot': S3_tot, 'S3_GGG': S3_GGG, 'S3_GGW': S3_GGW,
            'S3_GWW': S3_GWW, 'S3_GWW_dop': S3_GWW_dop, 'S3_WWW': S3_WWW,
            'S3_R': S3_R, 'S3_A_tot': S3_A_tot, 'S3_A_GWW_dop': S3_A_GWW_dop,
            'ks': ks, 'Pi_K': to_flux(TK_spec_k), 'Pi_S3': to_flux(TS3_spec_k),
            'dPi_div': to_flux(-Tdiv_spec_k), 'dPi_vert': to_flux(-Tvert_spec_k),
            'Pi_S3_R': to_flux(TS3R_spec_k), 'Pi_R': to_flux(TR_spec_k),
            'Pi_A': to_flux(TA_spec_k), 'Pi_S3_A': to_flux(TSA_spec_k),
            'dPi_A_div': to_flux(-TAdiv_spec_k), 'dPi_A_vert': to_flux(-TAvert_spec_k),
            'max_thm1_err': max_thm1_err, 'max_thm1_A_err': max_thm1_A_err,
        }


# =============================================================================
# SUITE 1: Theorem 1 (Fixed-z 3D KHM) & Proposition 1 (Catalytic Doppler S_3)
# =============================================================================
def run_suite_1():
    print("=== SUITE 1: Theorem 1 (Fixed-z 3D KHM, Deusebio Eq. 1.7 Link) & Proposition 1 ===")
    rng = np.random.default_rng(42)
    Nx, Ny, Nz = 32, 32, 24
    Lx, Ly, Lz = 2*np.pi, 2*np.pi, 2*np.pi
    kx = np.fft.fftfreq(Nx, d=Lx/(2*np.pi*Nx))
    ky = np.fft.fftfreq(Ny, d=Ly/(2*np.pi*Ny))
    kz = np.fft.fftfreq(Nz, d=Lz/(2*np.pi*Nz))
    KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing='ij')
    K2 = KX**2 + KY**2 + KZ**2

    # Strict cubic dealiasing: 3*5 = 15 < 32, 3*5 = 15 < 24
    def rand_band(kxy_c=5, kz_c=5):
        fk = np.fft.fftn(rng.standard_normal((Nx, Ny, Nz)))
        m = (np.abs(KX) <= kxy_c) & (np.abs(KY) <= kxy_c) & (np.abs(KZ) <= kz_c)
        return np.fft.ifftn(fk * m * np.exp(-0.15 * K2)).real

    Ax, Ay, Az = rand_band(), rand_band(), rand_band()
    Axk, Ayk, Azk = np.fft.fftn(Ax), np.fft.fftn(Ay), np.fft.fftn(Az)
    uk = 1j*(KY*Azk - KZ*Ayk); vk = 1j*(KZ*Axk - KX*Azk); wk = 1j*(KX*Ayk - KY*Axk)
    u = np.fft.ifftn(uk).real; v = np.fft.ifftn(vk).real; w = np.fft.ifftn(wk).real
    b = rand_band(); N_buoy = 2.5

    div3d = np.fft.ifftn(1j*(KX*uk + KY*vk + KZ*wk)).real
    d = np.fft.ifftn(1j*(KX*uk + KY*vk)).real
    dw_dz = np.fft.ifftn(1j*KZ*wk).real
    assert np.max(np.abs(div3d)) < 1e-15 and np.max(np.abs(d + dw_dz)) < 1e-15

    ux = np.fft.ifftn(1j*KX*uk).real; uy = np.fft.ifftn(1j*KY*uk).real; uz = np.fft.ifftn(1j*KZ*uk).real
    vx = np.fft.ifftn(1j*KX*vk).real; vy = np.fft.ifftn(1j*KY*vk).real; vz = np.fft.ifftn(1j*KZ*vk).real
    bk = np.fft.fftn(b)
    bx = np.fft.ifftn(1j*KX*bk).real; by = np.fft.ifftn(1j*KY*bk).real; bz = np.fft.ifftn(1j*KZ*bk).real

    iz = 5
    u2, v2, w2, d2 = u[:,:,iz], v[:,:,iz], w[:,:,iz], d[:,:,iz]
    uz2, vz2 = uz[:,:,iz], vz[:,:,iz]
    ux2, uy2, vx2, vy2 = ux[:,:,iz], uy[:,:,iz], vx[:,:,iz], vy[:,:,iz]
    b2, bx2, by2, bz2 = b[:,:,iz], bx[:,:,iz], by[:,:,iz], bz[:,:,iz]

    def f2(a): return np.fft.fft2(a) / (Nx * Ny)
    def if2(ak): return np.fft.ifft2(ak * (Nx * Ny)).real
    def corr(A, B): return np.fft.ifft2(np.conj(np.fft.fft2(A)) * np.fft.fft2(B)).real / (Nx * Ny)
    def corr3(A, B): return np.fft.ifftn(np.conj(np.fft.fftn(A)) * np.fft.fftn(B)).real / (Nx * Ny * Nz)

    u2k, v2k = f2(u2), f2(v2); uz2k, vz2k = f2(uz2), f2(vz2)
    TK_hor_k = -np.real(np.conj(u2k)*f2(u2*ux2 + v2*uy2 + 0.5*d2*u2)
                        + np.conj(v2k)*f2(u2*vx2 + v2*vy2 + 0.5*d2*v2))
    TK_vert_k = 0.5*np.real(np.conj(uz2k)*f2(w2*u2) + np.conj(vz2k)*f2(w2*v2)
                            - np.conj(u2k)*f2(w2*uz2) - np.conj(v2k)*f2(w2*vz2))
    TK_k = TK_hor_k + TK_vert_k

    # Verify exact equivalence with Augier-Lindborg (2013) Eq. (23)/(35)
    Ax3, Ay3, Az3 = rand_band(5, 3), rand_band(5, 3), rand_band(5, 3)
    Axk3, Ayk3, Azk3 = np.fft.fftn(Ax3), np.fft.fftn(Ay3), np.fft.fftn(Az3)
    uk3 = 1j*(KY*Azk3 - KZ*Ayk3); vk3 = 1j*(KZ*Axk3 - KX*Azk3); wk3 = 1j*(KX*Ayk3 - KY*Axk3)
    u3 = np.fft.ifftn(uk3).real; v3 = np.fft.ifftn(vk3).real; w3 = np.fft.ifftn(wk3).real
    d3 = np.fft.ifftn(1j*(KX*uk3 + KY*vk3)).real
    ux3 = np.fft.ifftn(1j*KX*uk3).real; uy3 = np.fft.ifftn(1j*KY*uk3).real; uz3 = np.fft.ifftn(1j*KZ*uk3).real
    vx3 = np.fft.ifftn(1j*KX*vk3).real; vy3 = np.fft.ifftn(1j*KY*vk3).real; vz3 = np.fft.ifftn(1j*KZ*vk3).real
    uk_z = np.fft.fft2(u3, axes=(0,1)) / (Nx*Ny); vk_z = np.fft.fft2(v3, axes=(0,1)) / (Nx*Ny)
    wuk_z = np.fft.fft2(w3*u3, axes=(0,1)) / (Nx*Ny); wvk_z = np.fft.fft2(w3*v3, axes=(0,1)) / (Nx*Ny)
    Fz_k = np.real(np.conj(uk_z)*wuk_z + np.conj(vk_z)*wvk_z)
    dFz_dz = np.fft.ifft(1j*kz[None,None,:]*np.fft.fft(Fz_k, axis=2), axis=2).real[:,:,iz]
    u3k, v3k = f2(u3[:,:,iz]), f2(v3[:,:,iz]); uz3k, vz3k = f2(uz3[:,:,iz]), f2(vz3[:,:,iz])
    TK_AL_split = (-np.real(np.conj(u3k)*f2(u3[:,:,iz]*ux3[:,:,iz] + v3[:,:,iz]*uy3[:,:,iz] + 0.5*d3[:,:,iz]*u3[:,:,iz])
                            + np.conj(v3k)*f2(u3[:,:,iz]*vx3[:,:,iz] + v3[:,:,iz]*vy3[:,:,iz] + 0.5*d3[:,:,iz]*v3[:,:,iz]))
                   + 0.5*np.real(np.conj(uz3k)*f2(w3[:,:,iz]*u3[:,:,iz]) + np.conj(vz3k)*f2(w3[:,:,iz]*v3[:,:,iz])
                                 - np.conj(u3k)*f2(w3[:,:,iz]*uz3[:,:,iz]) - np.conj(v3k)*f2(w3[:,:,iz]*vz3[:,:,iz])))
    TK_AL_k = -np.real(np.conj(u3k)*f2(u3[:,:,iz]*ux3[:,:,iz] + v3[:,:,iz]*uy3[:,:,iz] + w3[:,:,iz]*uz3[:,:,iz])
                       + np.conj(v3k)*f2(u3[:,:,iz]*vx3[:,:,iz] + v3[:,:,iz]*vy3[:,:,iz] + w3[:,:,iz]*vz3[:,:,iz])) + 0.5*dFz_dz
    err_AL = np.max(np.abs(TK_AL_split - TK_AL_k))

    # Physical-space Theorem 1 check at fixed altitude z = iz (no vertical homogeneity assumed)
    u2_sq = u2**2 + v2**2; ones = np.ones_like(u2)
    Vx = (corr(ones, u2*u2_sq) - 2*corr(u2, u2*u2) - 2*corr(v2, u2*v2) + corr(u2_sq, u2)
          - corr(u2, u2_sq) + 2*corr(u2*u2, u2) + 2*corr(u2*v2, v2) - corr(u2*u2_sq, ones))
    Vy = (corr(ones, v2*u2_sq) - 2*corr(u2, v2*u2) - 2*corr(v2, v2*v2) + corr(u2_sq, v2)
          - corr(v2, u2_sq) + 2*corr(v2*u2, u2) + 2*corr(v2*v2, v2) - corr(v2*u2_sq, ones))
    KX2, KY2 = np.meshgrid(kx, ky, indexing='ij')
    divV_q = 0.25 * np.fft.ifft2(1j*KX2*np.fft.fft2(Vx) + 1j*KY2*np.fft.fft2(Vy)).real

    # Three algebraically identical forms of T_div
    T_div_r = 0.25 * (corr(u2_sq, d2) + corr(d2, u2_sq) - corr(d2*u2, u2) - corr(d2*v2, v2)
                      - corr(u2, d2*u2) - corr(v2, d2*v2))
    T_div_form1 = 0.25 * ((corr(d2, u2_sq) - corr(d2*u2, u2) - corr(d2*v2, v2))
                          - (corr(u2, d2*u2) + corr(v2, d2*v2) - corr(u2_sq, d2)))
    term1 = (corr(d2*u2_sq, ones) + corr(d2, u2_sq) - 2*corr(d2*u2, u2) - 2*corr(d2*v2, v2)
             + corr(u2_sq, d2) + corr(ones, d2*u2_sq) - 2*corr(u2, d2*u2) - 2*corr(v2, d2*v2))
    term2 = corr(ones, d2*u2_sq) - corr(u2_sq, d2) - corr(d2, u2_sq) + corr(d2*u2_sq, ones)
    T_div_form2 = 0.125 * (term1 - term2)
    err_div_f1 = np.max(np.abs(T_div_r - T_div_form1))
    err_div_f2 = np.max(np.abs(T_div_r - T_div_form2))

    T_vert_r = 0.25 * (corr(u2, w2*uz2) + corr(v2, w2*vz2) - corr(uz2, w2*u2) - corr(vz2, w2*v2)
                       - corr(w2*u2, uz2) - corr(w2*v2, vz2) + corr(w2*uz2, u2) + corr(w2*vz2, v2))

    err_hor = np.max(np.abs(if2(TK_hor_k) - (divV_q - T_div_r)))
    err_vert = np.max(np.abs(if2(TK_vert_k) - (-T_vert_r)))
    err_tot = np.max(np.abs(if2(TK_k) - (divV_q - T_div_r - T_vert_r)))
    naive_rel = np.max(np.abs(if2(TK_k) - divV_q)) / np.sqrt(np.mean(if2(TK_k)**2))

    # APE Theorem 1 check at fixed altitude z = iz
    b2k, bz2k = f2(b2), f2(bz2)
    TA_k = (-(1.0/N_buoy**2)*np.real(np.conj(b2k)*f2(u2*bx2 + v2*by2 + 0.5*d2*b2))
            + (0.5/N_buoy**2)*np.real(np.conj(bz2k)*f2(w2*b2) - np.conj(b2k)*f2(w2*bz2)))
    b2_sq = b2**2
    VAx = (corr(ones, u2*b2_sq) - 2*corr(b2, u2*b2) + corr(b2_sq, u2)
           - corr(u2, b2_sq) + 2*corr(u2*b2, b2) - corr(u2*b2_sq, ones))
    VAy = (corr(ones, v2*b2_sq) - 2*corr(b2, v2*b2) + corr(b2_sq, v2)
           - corr(v2, b2_sq) + 2*corr(v2*b2, b2) - corr(v2*b2_sq, ones))
    divVA_q = (0.25/N_buoy**2)*np.fft.ifft2(1j*KX2*np.fft.fft2(VAx) + 1j*KY2*np.fft.fft2(VAy)).real
    TA_div_r = (0.25/N_buoy**2)*(corr(b2_sq, d2) + corr(d2, b2_sq) - corr(d2*b2, b2) - corr(b2, d2*b2))
    TA_vert_r = (0.25/N_buoy**2)*(corr(b2, w2*bz2) - corr(bz2, w2*b2) - corr(w2*b2, bz2) + corr(w2*bz2, b2))
    err_A = np.max(np.abs(if2(TA_k) - (divVA_q - TA_div_r - TA_vert_r)))

    # Exact vertical-homogeneity equivalence to Deusebio, Augier & Lindborg (2014) Eq. (1.7)-(1.8)
    u_sq = u**2 + v**2; ones3 = np.ones_like(u)
    T_div_3d = 0.25 * (corr3(u_sq, d) + corr3(d, u_sq) - corr3(d*u, u) - corr3(d*v, v)
                       - corr3(u, d*u) - corr3(v, d*v))
    T_vert_3d = 0.25 * (corr3(u, w*uz) + corr3(v, w*vz) - corr3(uz, w*u) - corr3(vz, w*v)
                        - corr3(w*u, uz) - corr3(w*v, vz) + corr3(w*uz, u) + corr3(w*vz, v))
    Vz_3d = (corr3(ones3, w*u_sq) + corr3(u_sq, w) - 2*corr3(u, w*u) - 2*corr3(v, w*v)
             - corr3(w, u_sq) - corr3(w*u_sq, ones3) + 2*corr3(w*u, u) + 2*corr3(w*v, v))
    dVz_drz = np.fft.ifftn(1j * KZ * np.fft.fftn(Vz_3d)).real
    err_DAL14_K = float(np.max(np.abs((T_div_3d[:,:,0] + T_vert_3d[:,:,0]) - (-0.25 * dVz_drz[:,:,0]))))

    b_sq = b**2
    TA_div_3d = (0.25/N_buoy**2) * (corr3(b_sq, d) + corr3(d, b_sq) - corr3(d*b, b) - corr3(b, d*b))
    TA_vert_3d = (0.25/N_buoy**2) * (corr3(b, w*bz) - corr3(bz, w*b) - corr3(w*b, bz) + corr3(w*bz, b))
    VAz_3d = (corr3(ones3, w*b_sq) + corr3(b_sq, w) - 2*corr3(b, w*b)
              - corr3(w, b_sq) - corr3(w*b_sq, ones3) + 2*corr3(w*b, b)) / (N_buoy**2)
    dVAz_drz = np.fft.ifftn(1j * KZ * np.fft.fftn(VAz_3d)).real
    err_DAL14_A = float(np.max(np.abs((TA_div_3d[:,:,0] + TA_vert_3d[:,:,0]) - (-0.25 * dVAz_drz[:,:,0]))))

    # Proposition 1: Exact Mixed Catalytic Doppler S_3 identity (horizontally non-divergent u_R advecting divergent u_W, b_W)
    psi_k = np.fft.fft2(rng.standard_normal((Nx, Ny))) * (np.abs(KX2) <= 5) * (np.abs(KY2) <= 5)
    uR = np.fft.ifft2(-1j*KY2*psi_k).real; vR = np.fft.ifft2(1j*KX2*psi_k).real
    TK_dop_k = -np.real(np.conj(u2k)*f2(uR*ux2 + vR*uy2) + np.conj(v2k)*f2(uR*vx2 + vR*vy2))
    TP_dop_k = -(1.0/N_buoy**2)*np.real(np.conj(b2k)*f2(uR*bx2 + vR*by2))
    Vx_dop = (corr(ones, uR*u2_sq) + corr(u2_sq, uR) - 2*corr(u2, uR*u2) - 2*corr(v2, uR*v2)
              - corr(uR, u2_sq) - corr(uR*u2_sq, ones) + 2*corr(uR*u2, u2) + 2*corr(uR*v2, v2))
    Vy_dop = (corr(ones, vR*u2_sq) + corr(u2_sq, vR) - 2*corr(u2, vR*u2) - 2*corr(v2, vR*v2)
              - corr(vR, u2_sq) - corr(vR*u2_sq, ones) + 2*corr(vR*u2, u2) + 2*corr(vR*v2, v2))
    TK_dop_s3 = 0.25*np.real(1j*KX2*f2(Vx_dop) + 1j*KY2*f2(Vy_dop))
    VAx_dop = (corr(ones, uR*b2_sq) + corr(b2_sq, uR) - 2*corr(b2, uR*b2)
               - corr(uR, b2_sq) - corr(uR*b2_sq, ones) + 2*corr(uR*b2, b2))
    VAy_dop = (corr(ones, vR*b2_sq) + corr(b2_sq, vR) - 2*corr(b2, vR*b2)
               - corr(vR, b2_sq) - corr(vR*b2_sq, ones) + 2*corr(vR*b2, b2))
    TP_dop_s3 = (0.25/N_buoy**2)*np.real(1j*KX2*f2(VAx_dop) + 1j*KY2*f2(VAy_dop))
    err_dop_K = np.max(np.abs(TK_dop_k - TK_dop_s3))
    err_dop_P = np.max(np.abs(TP_dop_k - TP_dop_s3))

    # Continuous Hankel inversion verification
    K_t = 1.7
    S3_fn = lambda r: -2.0 * (r**3) * np.exp(-0.5 * r**2)
    divS3_q = lambda r: 0.25 * (-8.0 * r**2 + 2.0 * r**4) * np.exp(-0.5 * r**2)
    Tdiv_fn = lambda r: (r**2) * np.exp(-0.5 * r**2)
    lhs_S3, _ = quad(lambda r: -K_t * divS3_q(r) * jv(1, K_t * r), 0, np.inf)
    rhs_S3, _ = quad(lambda r: -0.25 * (K_t**2) * S3_fn(r) * jv(2, K_t * r), 0, np.inf)
    lhs_div = (K_t**2) * np.exp(-0.5 * K_t**2)
    rhs_div, _ = quad(lambda r: K_t * Tdiv_fn(r) * jv(1, K_t * r), 0, np.inf)
    err_hankel_S3 = abs(lhs_S3 - rhs_S3)
    err_hankel_div = abs(lhs_div - rhs_div)

    print(f"  sum(TK_hor)={np.sum(TK_hor_k):.2e}, sum(TK_vert)={np.sum(TK_vert_k):.2e}, err_AugierLindborg={err_AL:.2e}")
    print(f"  Theorem 1 KE: err_hor={err_hor:.2e}, err_vert={err_vert:.2e}, err_tot={err_tot:.2e} (naive 2D rel err={naive_rel:.2f})")
    print(f"  T_div three-form consistency (corrected Form 1 & Form 2): err_f1={err_div_f1:.2e}, err_f2={err_div_f2:.2e}")
    print(f"  Theorem 1 APE: err_A={err_A:.2e}")
    print(f"  Deusebio-Augier-Lindborg (2014) Eq. (1.7)-(1.8) vertical-homogeneity identity: err_KE={err_DAL14_K:.2e}, err_APE={err_DAL14_A:.2e}")
    print(f"  Proposition 1 (Mixed Catalytic Doppler S_3): err_K={err_dop_K:.2e}, err_P={err_dop_P:.2e}")
    print(f"  Continuous Hankel Inversion: err_S3={err_hankel_S3:.2e}, err_div={err_hankel_div:.2e}")

    assert abs(np.sum(TK_hor_k)) < 1e-16 and abs(np.sum(TK_vert_k)) < 1e-16
    assert err_AL < 1e-15 and err_div_f1 < 1e-15 and err_div_f2 < 1e-15
    assert err_hor < 1e-15 and err_vert < 1e-15 and err_tot < 1e-15 and err_A < 1e-15
    assert err_DAL14_K < 1e-15 and err_DAL14_A < 1e-15
    assert naive_rel > 1.0
    assert err_dop_K < 1e-14 and err_dop_P < 1e-14
    assert err_hankel_S3 < 1e-12 and err_hankel_div < 1e-12
    print("  [PASS] Suite 1 passed!\n", flush=True)


# =============================================================================
# SUITE 2: Theorem 2 (Non-Hydrostatic BCF14) & 3D Boussinesq Conservation
# =============================================================================
def run_suite_2():
    print("=== SUITE 2: Theorem 2 (Non-Hydrostatic BCF14) & 3D Boussinesq Conservation ===")
    sim = Boussinesq3D(Nx=32, Ny=32, Nz=16, f0=1.0, N0=100.0, nu_h=0.0, nu_z=0.0, workers=1)
    rng = np.random.default_rng(123)
    u0 = rng.standard_normal((32, 32, 16)); v0 = rng.standard_normal((32, 32, 16))
    w0 = rng.standard_normal((32, 32, 16)); b0 = rng.standard_normal((32, 32, 16))
    p1, p2, p3 = sim.uvwb_k_to_ch(sim.fft(u0), sim.fft(v0), sim.fft(w0), sim.fft(b0))
    filt = np.exp(-0.5 * (sim.K_qg / 2.5)**2) * sim.dealias
    G0, Wp0, Wm0 = sim.ch_to_modes(p1*filt, p2*filt, p3*filt)
    _, _, E0 = sim.total_energies(G0, Wp0, Wm0)
    sc = np.sqrt(0.5 / E0)
    G0 *= sc; Wp0 *= sc; Wm0 *= sc
    _, _, E0 = sim.total_energies(G0, Wp0, Wm0)

    q1, q2, q3 = sim.modes_to_ch(G0, Wp0, Wm0)
    G_rt, Wp_rt, Wm_rt = sim.ch_to_modes(q1, q2, q3)
    norm_modes = max(np.max(np.abs(G0)), np.max(np.abs(Wp0)), np.max(np.abs(Wm0)))
    rt_err = max(np.max(np.abs(G_rt - G0)), np.max(np.abs(Wp_rt - Wp0)), np.max(np.abs(Wm_rt - Wm0))) / norm_modes
    E_ch = float(0.5 * np.sum(sim.w_rfft * (np.abs(q1)**2 + np.abs(q2)**2 + np.abs(q3)**2)))
    parseval_err = abs(E_ch - E0)

    zero = np.zeros_like(G0)
    p1G, _, p3G = sim.modes_to_ch(G0, zero, zero)
    _, _, _, bGk = sim.ch_to_uvwb_k(p1G, zero, p3G)
    mask_kh = sim.KH > 0
    bG_tw = np.where(mask_kh, (sim.f0 * sim.KZ / np.where(mask_kh, sim.KH, 1.0)) * p1G, 0.0)
    tw_err = float(np.max(np.abs((bGk - bG_tw) * mask_kh))) / float(np.max(np.abs(bGk * mask_kh)))

    uWk, vWk, wWk, bWk = sim.modes_to_uvwb_k(zero, Wp0, zero)
    zeta_W = 1j * (sim.KX * vWk - sim.KY * uWk)
    q_W = 1j * sim.KZ * sim.f0 * bWk + (sim.N0**2) * zeta_W
    pv_err = float(np.max(np.abs(q_W * mask_kh))) / float(np.max(np.abs((sim.N0**2)*zeta_W)))
    p1W, p2W, p3W = sim.modes_to_ch(zero, Wp0, zero)
    eRW = 0.5 * np.abs(p1W)**2 * mask_kh
    eDW = 0.5 * (np.abs(p2W*sim.e2x)**2 + np.abs(p2W*sim.e2y)**2) * mask_kh
    ewW = 0.5 * np.abs(wWk)**2 * mask_kh
    ePW = 0.5 * np.abs(p3W)**2 * mask_kh
    Wsq = np.abs(Wp0)**2
    K2_s = np.where(mask_kh, sim.K2, 1.0)
    w2_s = np.where(mask_kh, sim.omega**2, 1.0)
    eRW_th = (sim.f0**2 * sim.KZ**2 / (4.0 * w2_s * K2_s)) * Wsq * mask_kh
    eDW_th = (sim.KZ**2 / (4.0 * K2_s)) * Wsq * mask_kh
    ewW_th = (sim.KH2 / (4.0 * K2_s)) * Wsq * mask_kh
    ePW_th = (sim.N0**2 * sim.KH2 / (4.0 * w2_s * K2_s)) * Wsq * mask_kh
    part_err = max(np.max(np.abs(eRW - eRW_th)), np.max(np.abs(eDW - eDW_th)),
                   np.max(np.abs(ewW - ewW_th)), np.max(np.abs(ePW - ePW_th))) / float(np.max(ePW))
    sum_err = float(np.max(np.abs((eRW + eDW + ewW + ePW) - 0.5*Wsq*mask_kh))) / float(np.max(0.5*Wsq))
    bcf_err = float(np.max(np.abs((eDW - eRW) - (ePW - ewW)))) / float(np.max(ePW))

    n1, n2, n3 = sim.nonlinear_ch(q1, q2, q3)
    dEdt_nl = float(np.sum(sim.w_rfft * np.real(np.conj(q1)*n1 + np.conj(q2)*n2 + np.conj(q3)*n3)))
    _, _, triad_sums = sim.triad_fluxes(G0, Wp0, Wm0)

    dEs = []
    for dt in (0.008, 0.004, 0.002, 0.001):
        G, Wp, Wm = G0.copy(), Wp0.copy(), Wm0.copy()
        for _ in range(int(round(0.04 / dt))):
            G, Wp, Wm = sim.step_ifrk4(G, Wp, Wm, dt)
        _, _, E1 = sim.total_energies(G, Wp, Wm)
        dEs.append(abs(E1 - E0) / E0)
    ratios = [dEs[i] / dEs[i+1] for i in range(len(dEs)-1)]

    print(f"  Normal-mode round-trip err={rt_err:.2e}, Parseval err={parseval_err:.2e}, thermal-wind err={tw_err:.2e}")
    print(f"  Theorem 2 non-hydrostatic IGW: rel PV err={pv_err:.2e}, 1/4-partition err={part_err:.2e}, sum err={sum_err:.2e}, rel |(ED-ER)-(EP-Ew)|={bcf_err:.2e}")
    print(f"  Instantaneous nonlinear dE/dt={dEdt_nl:.2e}")
    print(f"  4-way triad conservation sums: GGG={triad_sums['GGG']:.2e}, GGW={triad_sums['GGW']:.2e}, GWW={triad_sums['GWW']:.2e}, WWW={triad_sums['WWW']:.2e}, GWW_adv={triad_sums['GWW_adv']:.2e}, shear+back={triad_sums['GWW_shear']+triad_sums['GWW_back']:.2e}")
    print(f"  IFRK4 inviscid dE/E (dt=8,4,2,1e-3, N/f=100): {[f'{x:.2e}' for x in dEs]}, ratios={[f'{r:.1f}x' for r in ratios]}")

    assert rt_err < 1e-14 and parseval_err < 1e-15 and tw_err < 1e-14
    assert pv_err < 1e-13 and part_err < 1e-14 and sum_err < 1e-14 and bcf_err < 1e-13
    assert abs(dEdt_nl) < 1e-15
    for k in ('GGG', 'GGW', 'GWW', 'WWW', 'GWW_adv'):
        assert abs(triad_sums[k]) < 1e-15
    assert abs(triad_sums['GWW_shear'] + triad_sums['GWW_back']) < 1e-15
    assert dEs[-1] < 5e-6 and all(r > 12.0 for r in ratios)
    print("  [PASS] Suite 2 passed!\n", flush=True)


# =============================================================================
# SUITE 3: Theorem 3 (Bessel-I2 / Kummer-1F1 PDE) & UTLS Validity-Breakdown Audit
# =============================================================================
def G_bessel_exact(k, k0, tau):
    s = 1.0 / k; s0 = 1.0 / k0
    return (s / (2.0 * tau * k0**2)) * np.exp(-(s - s0)**2 / (4.0 * tau)) * ive(2, s * s0 / (2.0 * tau))

def R_powerlaw_exact(xi, p=5.0/3.0):
    return 0.5 * gamma((p + 4.0) / 2.0) * (xi**(2.0 - p)) * hyp1f1((2.0 - p) / 2.0, 3.0, -xi**2)

def solve_transport_cn(s_grid, u0, tau_max, n_steps=400):
    ds = s_grid[1] - s_grid[0]
    dtau = tau_max / n_steps
    M = len(s_grid) - 2
    s_in = s_grid[1:-1]
    a_sub = 1.0/ds**2 + 1.5/(s_in * ds)
    a_diag = -2.0/ds**2 * np.ones(M)
    a_sup = 1.0/ds**2 - 1.5/(s_in * ds)
    ab_lhs = np.zeros((3, M))
    ab_lhs[0, 1:] = -0.5 * dtau * a_sup[:-1]
    ab_lhs[1, :]  = 1.0 - 0.5 * dtau * a_diag
    ab_lhs[2, :-1] = -0.5 * dtau * a_sub[1:]
    u = u0.copy()
    u_bc_right = u0[-1]
    for _ in range(n_steps):
        u_in = u[1:-1]
        rhs = u_in + 0.5 * dtau * (a_sub * u[:-2] + a_diag * u_in + a_sup * u[2:])
        rhs[-1] += 0.5 * dtau * a_sup[-1] * u_bc_right
        u[1:-1] = solve_banded((1, 1), ab_lhs, rhs)
        u[0] = 0.0; u[-1] = u_bc_right
    return u

def exact_ksv_diffusivity(omega_over_f, U_rms, f=1e-4, N=2e-2, L_syn=3000e3):
    """Exact Kafiabad, Savva & Vanneste (2019) Eq. (2.7a)/(2.8) radial diffusivity for isotropic QG K^-3 spectrum."""
    omega = omega_over_f * f
    K_star = 2.0 * np.pi / L_syn
    sin_th = np.sqrt((omega**2 - f**2) / (N**2 - f**2))
    cos_th = np.sqrt((N**2 - omega**2) / (N**2 - f**2))
    T_c = (N / f) * (sin_th / cos_th)
    alpha_c = np.arctan(T_c)
    I_r_num, _ = quad(lambda u: u * (u**4 / (1.0 + u**2)**3.5), 0.0, np.inf)
    I_r_den, _ = quad(lambda u: (u**4 / (1.0 + u**2)**3.5), 0.0, np.inf)
    mean_r = K_star * (I_r_num / I_r_den)
    I_ang_num, _ = quad(
        lambda a: np.cos(a)**2 * np.sqrt(max(0.0, 1.0/(T_c**2) - (np.cos(a)/np.sin(a))**2)),
        alpha_c, np.pi - alpha_c
    )
    I_geom = mean_r * (N / f)**3 * (I_ang_num / 2.0)
    Q = (omega * sin_th**2 / ((N**2 - f**2) * cos_th**5)) * (U_rms**2) * I_geom
    return Q, Q / sin_th, (N**2 - f**2) * cos_th * (sin_th**3) / omega

def run_suite_3():
    print("=== SUITE 3: Theorem 3 (Weak-Doppler Vertical Diffusion PDE) & Earth UTLS Breakdown Audit ===")
    k0, tau0 = 2.0, 0.08
    k_arr = np.linspace(0.5, 10.0, 50)
    s = 1.0/k_arr; s0 = 1.0/k0
    x = s * s0 / (2.0 * tau0)
    R = ive(1, x) / ive(2, x)
    dl_dtau = -1.0/tau0 + (s**2 + s0**2)/(4.0*tau0**2) - (x/tau0)*(R - 2.0/x)
    dl_ds = -s/(2.0*tau0) + (s0/(2.0*tau0))*R
    dR_dx = 1.0 + (3.0/x)*R - R**2
    d2l_ds2 = -1.0/(2.0*tau0) + ((s0/(2.0*tau0))**2)*dR_dx
    pde_err = float(np.max(np.abs(dl_dtau - (d2l_ds2 + dl_ds**2 - (3.0/s)*dl_ds)) / np.abs(dl_dtau)))

    max_dep_err = 0.0
    for tau in (0.01, 0.05, 0.2, 1.0, 5.0):
        val, _ = quad(lambda ss: G_bessel_exact(1.0/ss, k0, tau)/(ss**2), 0.0, np.inf, limit=200)
        xx = 1.0 / (4.0 * tau * k0**2)
        exact_surv = 1.0 - (1.0 + xx)*np.exp(-xx)
        max_dep_err = max(max_dep_err, abs(val - exact_surv))

    max_kum_err = 0.0
    for p in (1.0, 5.0/3.0, 2.0, 3.0):
        for xi in (0.2, 0.5, 1.0, 2.0, 5.0):
            tau = 0.1; k = 1.0 / (2.0 * np.sqrt(tau) * xi)
            val, _ = quad(lambda ss0: G_bessel_exact(k, 1.0/ss0, tau)*(ss0**(p - 1.0)), 0.0, np.inf, limit=300)
            max_kum_err = max(max_kum_err, abs(val / (k**(-(p+1))) - R_powerlaw_exact(xi, p)))
    err_p2_eigen = float(np.max(np.abs(R_powerlaw_exact(np.linspace(0.1, 10.0, 40), p=2.0) - 1.0)))

    p = 5.0 / 3.0; tau_t = 0.25
    cn_errs = []
    for Ns in (601, 1201, 2401):
        sg = np.linspace(0.0, 12.0, Ns)
        u0 = sg**(p + 2.0)
        u_num = solve_transport_cn(sg, u0, tau_t, n_steps=400)
        m = (sg >= 0.2) & (sg <= 6.0)
        R_ana = R_powerlaw_exact(sg[m] / (2.0 * np.sqrt(tau_t)), p=p)
        cn_errs.append(float(np.max(np.abs(u_num[m]/u0[m] - R_ana) / R_ana)))
    cn_ratios = [cn_errs[0]/cn_errs[1], cn_errs[1]/cn_errs[2]]

    sg = np.linspace(0.0, 12.0, 1201)
    s_safe = np.where(sg > 0, sg, 1.0)
    u_init = np.where(sg > 0, sg * G_bessel_exact(1.0/s_safe, 0.5, 0.01), 0.0)
    u_fin_num = solve_transport_cn(sg, u_init, 0.20, n_steps=400)
    u_fin_ana = np.where(sg > 0, sg * G_bessel_exact(1.0/s_safe, 0.5, 0.21), 0.0)
    err_green_cn = float(np.max(np.abs(u_fin_num - u_fin_ana)) / np.max(np.abs(u_fin_ana)))

    f_oc, N_oc, L_oc, U_oc, H_oc = 1e-4, 3e-3, 200e3, 0.05, 2000.0
    _, Qh_oc, Cgh_oc = exact_ksv_diffusivity(1.2, U_oc, f=f_oc, N=N_oc, L_syn=L_oc)
    tau_oc = (Qh_oc / Cgh_oc) * H_oc
    k_sc_oc = 1.0 / (2.0 * np.sqrt(tau_oc))
    Uk_sc_oc = U_oc * k_sc_oc / (1.2 * f_oc)
    k_over_K_oc = k_sc_oc / (2*np.pi / L_oc)
    Qk_oc = Qh_oc * k_sc_oc / (1.2 * f_oc)

    f = 1e-4; N_LS = 0.02; L_syn = 3000e3; H_eff = 2000.0; H_rho = 7000.0
    _, Qh2_10, Cgh2_10 = exact_ksv_diffusivity(2.0, 10.0, f=f, N=N_LS, L_syn=L_syn)
    _, Qh2_15, Cgh2_15 = exact_ksv_diffusivity(2.0, 15.0, f=f, N=N_LS, L_syn=L_syn)
    tau2_10 = (Qh2_10 / Cgh2_10) * H_eff
    tau2_15 = (Qh2_15 / Cgh2_15) * H_eff
    lam_sc_2_10 = (2*np.pi * 2.0 * np.sqrt(tau2_10)) / 1e3
    lam_sc_2_15 = (2*np.pi * 2.0 * np.sqrt(tau2_15)) / 1e3
    Uk_200_10 = 10.0 * (2*np.pi / 200e3) / (2.0 * f)
    Uk_200_15 = 15.0 * (2*np.pi / 200e3) / (2.0 * f)
    Uk_500_10 = 10.0 * (2*np.pi / 500e3) / (2.0 * f)
    Uk_500_15 = 15.0 * (2*np.pi / 500e3) / (2.0 * f)
    Uk_sc_2_10 = 10.0 * (2*np.pi / (lam_sc_2_10 * 1e3)) / (2.0 * f)
    Uk_sc_2_15 = 15.0 * (2*np.pi / (lam_sc_2_15 * 1e3)) / (2.0 * f)
    H_G_300 = (f / (N_LS * (2*np.pi / 300e3))) / 1e3
    T_trop = 4.0 * 2.0 / (1.0 + 2.0)**2
    amp_LS_3km = (T_trop * 2.0) * np.exp(3000.0 / H_rho)

    print(f"  Bessel-I2 PDE analytic residual = {pde_err:.2e}")
    print(f"  Exact flux-deposition quadrature err = {max_dep_err:.2e}")
    print(f"  Exact Kummer 1F1 quadrature err = {max_kum_err:.2e}, p=2 eigenstate err = {err_p2_eigen:.2e}")
    print(f"  CN PDE O(ds^2) convergence (Ns=601,1201,2401): {[f'{e:.3e}' for e in cn_errs]}, ratios={[f'{r:.2f}x' for r in cn_ratios]}")
    print(f"  CN PDE vs Bessel-I2 Green packet: rel_err = {err_green_cn:.2e}")
    print(f"  Valid weak-eddy benchmark (Ro=0.016, w=1.2f): Uk_sc/w={Uk_sc_oc:.3f} << 1, k_sc/K*={k_over_K_oc:.1f} >> 1, Qk_sc/w={Qk_oc:.4f} << 1")
    print(f"  Earth UTLS breakdown audit (w=2f, U=10-15 m/s): Uk(200km)/w={Uk_200_10:.2f}-{Uk_200_15:.2f}, Uk(500km)/w={Uk_500_10:.2f}-{Uk_500_15:.2f}, U-indep Uk_scatt/w={Uk_sc_2_10:.3f} (>1 => weak-Doppler KSV invalid at 200-500 km!)")
    print(f"  Elementary linear tropopause scales (no KSV): H_G(300km)={H_G_300:.2f} km, T_trop={T_trop:.4f} (8/9), ballistic +3km amp={amp_LS_3km:.2f}x")

    assert pde_err < 1e-13 and max_dep_err < 1e-11 and max_kum_err < 1e-10 and err_p2_eigen < 1e-14
    assert all(3.8 < r < 4.2 for r in cn_ratios) and err_green_cn < 1e-4
    assert Uk_sc_oc < 0.25 and k_over_K_oc > 10.0 and Qk_oc < 0.01
    assert Uk_200_10 > 1.5 and Uk_200_15 > 2.3 and Uk_500_10 > 0.6 and Uk_500_15 > 0.9
    assert abs(Uk_sc_2_10 - Uk_sc_2_15) < 1e-12 and Uk_sc_2_10 > 1.1
    print("  [PASS] Suite 3 passed!\n", flush=True)


# =============================================================================
# Homogeneous 3D Simulation Runner (Shared by Suite 4 and run_highres.py)
# =============================================================================
def _band_mask(sim, kh_min, kh_max, w_min=None, w_max=None, kz_min=None, kz_max=None):
    m = sim.dealias & (sim.KH >= kh_min) & (sim.KH <= kh_max)
    if w_min is not None:
        m = m & (sim.omega >= w_min) & (sim.omega <= w_max)
    if kz_min is not None:
        m = m & (np.abs(sim.KZs) >= kz_min) & (np.abs(sim.KZs) <= kz_max)
    return m

def _rand_forcing(sim, rng, mask, target_power, dt, mode='G'):
    if target_power <= 0.0:
        z = np.zeros(sim.KX.shape, dtype=complex)
        return z, z, z
    u = rng.standard_normal((sim.Nx, sim.Ny, sim.Nz)); v = rng.standard_normal((sim.Nx, sim.Ny, sim.Nz))
    w = rng.standard_normal((sim.Nx, sim.Ny, sim.Nz)); b = rng.standard_normal((sim.Nx, sim.Ny, sim.Nz))
    fk = rfftn(np.stack((u, v, w, b), axis=0), axes=(1, 2, 3), workers=sim.workers)
    p1, p2, p3 = sim.uvwb_k_to_ch(fk[0], fk[1], fk[2], fk[3])
    fG, fWp, fWm = sim.ch_to_modes(p1, p2, p3)
    zero = np.zeros_like(fG)
    if mode == 'G':
        fG = fG * mask; fWp, fWm = zero, zero
        norm2 = 0.5 * np.sum(sim.w_rfft * np.abs(fG)**2)
        if norm2 > 0: fG *= np.sqrt((target_power / dt) / norm2)
    else:
        fG = zero; fWp = fWp * mask; fWm = fWm * mask
        norm2 = 0.5 * np.sum(sim.w_rfft * (np.abs(fWp)**2 + np.abs(fWm)**2))
        if norm2 > 0:
            sc = np.sqrt((target_power / dt) / norm2)
            fWp *= sc; fWm *= sc
    return fG, fWp, fWm

def fit_slope(ks, E, k1, k2):
    ks = np.asarray(ks); E = np.asarray(E)
    m = (ks >= k1) & (ks <= k2) & (E > 0)
    return float(np.polyfit(np.log(ks[m]), np.log(E[m]), 1)[0])

def lattice_shell_counts(Nx, ks):
    kx = np.fft.fftfreq(Nx, d=1.0/Nx)
    KX, KY = np.meshgrid(kx, kx, indexing='ij')
    bins = np.rint(np.sqrt(KX**2 + KY**2)).astype(int)
    return np.array([np.sum(bins == int(k)) for k in ks], dtype=float)

def run_homogeneous_simulation(regime_key, Nx=48, Nz=32, dt=None, n_samples=10, workers=1):
    base = REGIME_BASE_CFGS[regime_key]
    f0, N0 = 1.0, 32.0
    kmax = (Nx - 1) // 3
    kzmax = (Nz - 1) // 3
    nu0_h = base['nu0'] * (kmax / 15.0)**(2.0 / 3.0)
    nu0_z = base['nu0'] * (kzmax / 10.0)**(2.0 / 3.0)
    nu_h = nu0_h / (kmax**8)
    nu_z = nu0_z / (kzmax**8)

    if dt is None:
        dt_48 = {'A': 0.04, 'B': 0.02, 'C': 0.012}[regime_key]
        dt = dt_48 * (48.0 / Nx)
    n_spin = int(round(base['T_spin'] / dt))
    n_avg = int(round(base['T_avg'] / dt))
    sample_every = max(1, n_avg // n_samples)

    sim = Boussinesq3D(Nx=Nx, Ny=Nx, Nz=Nz, f0=f0, N0=N0,
                       nu_h=nu_h, nu_z=nu_z, p_visc=4,
                       alpha_hypo=base['alpha_hypo'], k_hypo=base['k_hypo'], workers=workers)
    rng = np.random.default_rng(base['seed'])
    mask_G = _band_mask(sim, base['kh_G'][0], base['kh_G'][1], kz_min=base['kz_G'][0], kz_max=base['kz_G'][1])
    mask_W = _band_mask(sim, base['kh_W'][0], base['kh_W'][1], w_min=base['w_W'][0], w_max=base['w_W'][1])

    u0 = rng.standard_normal((Nx, Nx, Nz)); v0 = rng.standard_normal((Nx, Nx, Nz))
    w0 = rng.standard_normal((Nx, Nx, Nz)); b0 = rng.standard_normal((Nx, Nx, Nz))
    p1, p2, p3 = sim.uvwb_k_to_ch(sim.fft(u0), sim.fft(v0), sim.fft(w0), sim.fft(b0))
    G, Wp, Wm = sim.ch_to_modes(p1, p2, p3)
    k0_s = 0.5 * (base['kh_G'][0] + base['kh_G'][1])
    G *= np.where(sim.K_qg > 0, (sim.K_qg/k0_s)**2 / (1.0 + (sim.K_qg/k0_s)**2)**2.25, 0.0) * sim.dealias
    uk, vk, _, _ = sim.modes_to_uvwb_k(G, np.zeros_like(G), np.zeros_like(G))
    G *= base['U_init'] / max(np.sqrt(np.sum(sim.w_rfft * (np.abs(uk)**2 + np.abs(vk)**2))), 1e-12)
    Wp *= 0.0; Wm *= 0.0

    spec_acc = None; Pi_acc = None; khm_acc = None; n_samp = 0
    t_list = []; Ro_list = []; EG_list = []; EW_list = []
    max_triad_sum = 0.0; max_cfl = 0.0
    iz_step = max(1, Nz // 8)
    iz_list = list(range(0, Nz, iz_step))
    dx = sim.Lx / Nx
    t0 = time.time()

    for step in range(1, n_spin + n_avg + 1):
        f1 = _rand_forcing(sim, rng, mask_G, base['eps_G'], dt, 'G')
        f2 = _rand_forcing(sim, rng, mask_W, base['eps_W'], dt, 'W')
        G, Wp, Wm = sim.step_ifrk2(G, Wp, Wm, dt, force_modes=(f1[0]+f2[0], f1[1]+f2[1], f1[2]+f2[2]))
        if step > n_spin and (step - n_spin) % sample_every == 0:
            EG, EW, _ = sim.total_energies(G, Wp, Wm)
            u, v, _, _ = sim.modes_to_phys(G, Wp, Wm)
            cfl = float(np.max(np.abs(u) + np.abs(v)) * dt / dx)
            max_cfl = max(max_cfl, cfl)
            t_list.append(float(step * dt))
            Ro_list.append(float(k0_s * np.sqrt(np.mean(u**2 + v**2)) / f0))
            EG_list.append(EG); EW_list.append(EW)
            ks, sp = sim.horizontal_spectra(G, Wp, Wm)
            _, Pi_tot, sums = sim.triad_fluxes(G, Wp, Wm)
            for k_c in ('GGG', 'GGW', 'GWW', 'WWW', 'GWW_adv'):
                max_triad_sum = max(max_triad_sum, abs(sums[k_c]))
            max_triad_sum = max(max_triad_sum, abs(sums['GWW_shear'] + sums['GWW_back']))
            khm = sim.fixed_z_khm_and_s3(G, Wp, Wm, iz_list=iz_list)
            if spec_acc is None:
                spec_acc = {k: v.copy() for k, v in sp.items()}
                Pi_acc = {k: v.copy() for k, v in Pi_tot.items()}
                khm_acc = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in khm.items()}
            else:
                for k in sp: spec_acc[k] += sp[k]
                for k in Pi_tot: Pi_acc[k] += Pi_tot[k]
                for k in khm:
                    if isinstance(khm[k], np.ndarray) and k not in ('rs', 'ks'):
                        khm_acc[k] += khm[k]
                khm_acc['max_thm1_err'] = max(khm_acc['max_thm1_err'], khm['max_thm1_err'])
                khm_acc['max_thm1_A_err'] = max(khm_acc['max_thm1_A_err'], khm['max_thm1_A_err'])
            n_samp += 1

    for k in spec_acc: spec_acc[k] /= n_samp
    for k in Pi_acc: Pi_acc[k] /= n_samp
    for k in khm_acc:
        if isinstance(khm_acc[k], np.ndarray) and k not in ('rs', 'ks'):
            khm_acc[k] /= n_samp

    im = (ks >= 5) & (ks <= 9)
    slopes_5_10 = {name: fit_slope(ks, spec_acc[name], 5, 10) for name in ('EG', 'EW', 'ER', 'ED', 'EP', 'EK')}
    slopes_ext = {}
    if kmax >= 21:
        slopes_ext['6_14'] = {name: fit_slope(ks, spec_acc[name], 6, 14) for name in ('EG', 'EW', 'ER', 'ED', 'EP', 'EK')}
    if kmax >= 31:
        slopes_ext['8_18'] = {name: fit_slope(ks, spec_acc[name], 8, 18) for name in ('EG', 'EW', 'ER', 'ED', 'EP', 'EK')}
        slopes_ext['10_22'] = {name: fit_slope(ks, spec_acc[name], 10, 22) for name in ('EG', 'EW', 'ER', 'ED', 'EP', 'EK')}

    R_meso = float(np.mean(spec_acc['ED'][im] / spec_acc['ER'][im]))
    EV_bcf = spec_acc['ER'] - spec_acc['ED'] + spec_acc['EP'] - spec_acc['Ew']
    bcf_rat = float(np.mean(EV_bcf[im] / spec_acc['EG'][im]))
    Pi_m = {k: float(np.mean(v[im])) for k, v in Pi_acc.items()}
    Pi_K_m = float(np.mean(khm_acc['Pi_K'][im]))
    Pi_S3_m = float(np.mean(khm_acc['Pi_S3'][im]))
    dPi_div_m = float(np.mean(khm_acc['dPi_div'][im]))
    dPi_vert_m = float(np.mean(khm_acc['dPi_vert'][im]))
    Pi_S3_R_m = float(np.mean(khm_acc['Pi_S3_R'][im]))
    Pi_R_m = float(np.mean(khm_acc['Pi_R'][im]))
    Pi_A_m = float(np.mean(khm_acc['Pi_A'][im]))
    Pi_S3_A_m = float(np.mean(khm_acc['Pi_S3_A'][im]))
    dPi_A_div_m = float(np.mean(khm_acc['dPi_A_div'][im]))
    dPi_A_vert_m = float(np.mean(khm_acc['dPi_A_vert'][im]))

    r_target = 2.0 * (2*np.pi / 48.0)
    ir = int(np.argmin(np.abs(khm_acc['rs'] - r_target)))
    r_eval = float(khm_acc['rs'][ir])
    s3_at_r = {k: float(khm_acc[k][ir] / r_eval)
               for k in ('S3_tot', 'S3_GGG', 'S3_GGW', 'S3_GWW', 'S3_GWW_dop', 'S3_WWW', 'S3_R', 'S3_A_tot', 'S3_A_GWW_dop')}

    elapsed = time.time() - t0
    return {
        'regime': regime_key,
        'label': base['label'],
        'params': {
            'Nx': Nx, 'Ny': Nx, 'Nz': Nz, 'kmax': kmax, 'kzmax': kzmax,
            'f0': f0, 'N0': N0, 'Lx': sim.Lx, 'Ly': sim.Ly, 'Lz': sim.Lz,
            'eps_G': base['eps_G'], 'eps_W': base['eps_W'],
            'alpha_hypo': base['alpha_hypo'], 'k_hypo': base['k_hypo'],
            'nu0': base['nu0'], 'nu0_h': nu0_h, 'nu0_z': nu0_z,
            'nu_h': nu_h, 'nu_z': nu_z, 'p_visc': 4,
            'dt': dt, 'n_spin': n_spin, 'n_avg': n_avg, 'sample_every': sample_every,
            'T_spin': n_spin * dt, 'T_avg': n_avg * dt, 'n_samp': n_samp,
            'kh_G': list(base['kh_G']), 'kz_G': list(base['kz_G']),
            'kh_W': list(base['kh_W']), 'w_W': list(base['w_W']),
            'U_init': base['U_init'], 'seed': base['seed'],
        },
        'runtime_s': elapsed,
        'max_cfl': max_cfl,
        'max_triad_sum': max_triad_sum,
        'max_thm1_err': khm_acc['max_thm1_err'],
        'max_thm1_A_err': khm_acc['max_thm1_A_err'],
        'time_series': {'t': t_list, 'Ro': Ro_list, 'EG': EG_list, 'EW': EW_list},
        'summary': {
            'Ro': float(np.mean(Ro_list)),
            'EW_EG': float(np.mean(EW_list) / np.mean(EG_list)),
            'R_meso_5_9': R_meso,
            'BCF_EG_5_9': bcf_rat,
            'slopes_5_10': slopes_5_10,
            'slopes_ext': slopes_ext,
            'Pi_triad_5_9': Pi_m,
            'Pi_K_5_9': Pi_K_m, 'Pi_S3_5_9': Pi_S3_m,
            'dPi_div_5_9': dPi_div_m, 'dPi_vert_5_9': dPi_vert_m,
            'Pi_S3_R_5_9': Pi_S3_R_m, 'Pi_R_5_9': Pi_R_m,
            'Pi_S3_over_Pi_K': Pi_S3_m / Pi_K_m,
            'Pi_A_5_9': Pi_A_m, 'Pi_S3_A_5_9': Pi_S3_A_m,
            'dPi_A_div_5_9': dPi_A_div_m, 'dPi_A_vert_5_9': dPi_A_vert_m,
            'Pi_S3_A_over_Pi_A': Pi_S3_A_m / Pi_A_m if abs(Pi_A_m) > 1e-30 else float('nan'),
            'r_eval': r_eval, 'S3_over_r': s3_at_r,
        },
        'ks': ks.tolist(),
        'spectra': {k: v.tolist() for k, v in spec_acc.items()},
        'Pi_triad': {k: v.tolist() for k, v in Pi_acc.items()},
        'khm_fluxes': {k: khm_acc[k].tolist() for k in ('Pi_K', 'Pi_S3', 'dPi_div', 'dPi_vert', 'Pi_S3_R', 'Pi_R', 'Pi_A', 'Pi_S3_A', 'dPi_A_div', 'dPi_A_vert')},
        'rs': khm_acc['rs'].tolist(),
        'S3': {k: khm_acc[k].tolist() for k in ('S3_tot', 'S3_GGG', 'S3_GGW', 'S3_GWW', 'S3_GWW_dop', 'S3_WWW', 'S3_R', 'S3_A_tot', 'S3_A_GWW_dop')},
    }


# =============================================================================
# Variable-N(z) Tropopause 3D Simulation Runner (Windowed Stationarity Diagnostics)
# =============================================================================
def run_tropopause_simulation(Nx=48, Nz=36, dt=0.018, T_end=60.0, sample_dt=0.45,
                              windows=None, workers=1, seed=77, ts_stride_steps=50):
    """
    Direct 3D non-hydrostatic rotating stratified Boussinesq tropopause simulation
    with smooth N_UT=16 f0 -> N_LS=32 f0 stratification jump at z/L_z = 0.50,
    tropospheric-only forcing in z/L_z in [0.18, 0.42], sponges only near boundaries,
    and zero free interior drag. Evaluates full slab spectra, vertical pressure-flux
    convergence, rotational/total fluxes, and fixed-z Theorem 1 KHM budgets across
    multiple time windows to verify equilibration vs. start-up transient behavior.
    """
    t0 = time.time()
    f0 = 1.0; N_UT = 16.0; N_LS = 32.0
    N0 = float(np.sqrt(0.5 * (N_UT**2 + N_LS**2)))
    Lx = 2*np.pi; Lz = 2.0 * Lx * (f0 / N_UT)
    kmax = (Nx - 1) // 3
    kzmax = (Nz - 1) // 3
    kz_cut_s = kzmax * (2*np.pi / Lz) * (f0 / N0)
    nu0_h = 0.8 * (kmax / 15.0)**(2.0 / 3.0)
    nu0_z = 0.8 * (kzmax / 11.0)**(2.0 / 3.0)

    sim = Boussinesq3D(Nx=Nx, Ny=Nx, Nz=Nz, f0=f0, N0=N0, Lx=Lx, Ly=Lx, Lz=Lz,
                       nu_h=nu0_h/(kmax**8), nu_z=nu0_z/(kz_cut_s**8), p_visc=4,
                       alpha_hypo=0.15, k_hypo=1.8, workers=workers)
    rng = np.random.default_rng(seed)
    z_frac = np.arange(Nz) / float(Nz); dz = Lz / Nz
    S_strat = np.clip(0.5 * (np.tanh((z_frac - 0.50)/0.038) - np.tanh((z_frac - 0.93)/0.03)), 0.0, 1.0)
    N_z = N_UT + (N_LS - N_UT) * S_strat; N2_z = N_z**2
    extra_N2 = (N2_z - N0**2)[None, None, :]

    sponge_bot = 0.5 * (1.0 - np.tanh((z_frac - 0.09)/0.03))
    sponge_top = 0.5 * (1.0 + np.tanh((z_frac - 0.87)/0.03))
    gamma_z = (2.0 * np.clip(sponge_bot + sponge_top, 0.0, 1.0))[None, None, :]
    W_trop = np.where(z_frac >= 0.48, 0.0, np.clip(0.5*(np.tanh((z_frac - 0.18)/0.03) - np.tanh((z_frac - 0.42)/0.03)), 0.0, 1.0))

    KX2, KY2 = np.meshgrid(sim.kx, sim.ky, indexing='ij')
    KH2_sq = KX2**2 + KY2**2
    KH2 = np.sqrt(KH2_sq)
    inv_kh2 = np.where(KH2 > 0, 1.0/np.where(KH2 > 0, KH2, 1.0), 0.0)
    inv_kh2_sq = inv_kh2**2
    mask_syn = (KH2 >= 1.8) & (KH2 <= 3.3); mask_wav = (KH2 >= 2.8) & (KH2 <= 5.5)
    amp_rot = 0.22; amp_div = 0.055
    k_f_UT = 0.5 * (1.8 + 3.3)

    def make_forcing():
        z_r = W_trop * (0.75 + 0.25*np.sin(2*np.pi*(z_frac - 0.16)/0.28))
        r1 = fft2(rng.standard_normal((Nx, Nx))) * mask_syn
        uf_r = ifft2(-1j*KY2*r1).real; vf_r = ifft2(1j*KX2*r1).real
        sc_r = (amp_rot/np.sqrt(dt)) / max(np.sqrt(np.mean(uf_r**2 + vf_r**2)), 1e-12)
        uf_r *= sc_r; vf_r *= sc_r
        r2 = fft2(rng.standard_normal((Nx, Nx))) * mask_wav
        uf_d = ifft2(1j*KX2*inv_kh2*r2).real; vf_d = ifft2(1j*KY2*inv_kh2*r2).real
        sc_d = (amp_div/np.sqrt(dt)) / max(np.sqrt(np.mean(uf_d**2 + vf_d**2)), 1e-12)
        uf_d *= sc_d; vf_d *= sc_d
        z_w = W_trop * np.cos(2*np.pi*(z_frac - 0.30)/0.24 + rng.uniform(0, 2*np.pi))
        return (uf_r[:,:,None]*z_r[None,None,:] + uf_d[:,:,None]*z_w[None,None,:],
                vf_r[:,:,None]*z_r[None,None,:] + vf_d[:,:,None]*z_w[None,None,:])

    def diagnose_pressure_k(u, v, w, b):
        uu_k = sim.fft(u*u); uv_k = sim.fft(u*v); uw_k = sim.fft(u*w)
        vv_k = sim.fft(v*v); vw_k = sim.fft(v*w); ww_k = sim.fft(w*w)
        rx = -1j*(sim.KX*uu_k + sim.KY*uv_k + sim.KZ*uw_k) + f0*sim.fft(v) - sim.fft(gamma_z*u)
        ry = -1j*(sim.KX*uv_k + sim.KY*vv_k + sim.KZ*vw_k) - f0*sim.fft(u) - sim.fft(gamma_z*v)
        rz = -1j*(sim.KX*uw_k + sim.KY*vw_k + sim.KZ*ww_k) + sim.fft(b - gamma_z*w)
        div_r = 1j*(sim.KX*rx + sim.KY*ry + sim.KZ*rz)
        K2_s = np.where(sim.K2 > 0, sim.K2, 1.0)
        return np.where(sim.K2 > 0, -div_r / K2_s, 0.0) * sim.dealias

    if windows is None:
        windows = [(7.2, 9.9), (25.2, 27.9), (36.0, 48.0), (48.0, 60.0), (36.0, 60.0)]

    G = np.zeros(sim.KX.shape, dtype=complex); Wp = np.zeros_like(G); Wm = np.zeros_like(G)
    kmax_h = sim.kmax_int; ks = np.arange(1, kmax_h + 1)
    kbins = np.rint(KH2 * (Lx / (2*np.pi))).astype(int)
    slabs_idx = {
        'UT': np.where((z_frac >= 0.24) & (z_frac <= 0.40))[0],
        'TP': np.where((z_frac >= 0.47) & (z_frac <= 0.56))[0],
        'LS': np.where((z_frac >= 0.60) & (z_frac <= 0.78))[0],
    }
    iz_UT = [int(0.25*Nz), int(0.30*Nz), int(0.36*Nz)]
    iz_LS = [int(0.61*Nz), int(0.69*Nz), int(0.75*Nz)]
    im = (ks >= 5) & (ks <= 10)
    dx = Lx / Nx

    n_total = int(round(T_end / dt))
    sample_every = int(round(sample_dt / dt))

    # Per-window accumulators
    win_acc = []
    for (t1, t2) in windows:
        win_acc.append({
            't1': float(t1), 't2': float(t2), 'label': f"{t1:.1f}_{t2:.1f}",
            'n_samp': 0,
            'ER_kz': np.zeros((kmax_h, Nz)), 'ED_kz': np.zeros((kmax_h, Nz)), 'EP_kz': np.zeros((kmax_h, Nz)),
            'PiK_kz': np.zeros((kmax_h, Nz)), 'PiR_kz': np.zeros((kmax_h, Nz)),
            'Fp_kz': np.zeros((kmax_h, Nz)), 'dFp_conv_kz': np.zeros((kmax_h, Nz)),
            'PiK_UT_khm': 0.0, 'PiS3_UT_khm': 0.0, 'dPi_div_UT_khm': 0.0, 'dPi_vert_UT_khm': 0.0,
            'thm1_err_UT': 0.0, 'thm1_err_LS': 0.0,
        })

    ts = {'t': [], 'cfl': [], 'UT_KE_tot': [], 'UT_KE_5_10': [], 'TP_KE_tot': [], 'LS_KE_tot': [], 'LS_KE_5_10': []}
    max_cfl = 0.0
    global_thm1_UT = 0.0
    global_thm1_LS = 0.0

    for step in range(1, n_total + 1):
        fx_s, fy_s = make_forcing()
        def extra_f(u, v, w, b):
            return (fx_s - gamma_z*u, fy_s - gamma_z*v, -gamma_z*w, -gamma_z*b)
        G, Wp, Wm = sim.step_ifrk4(G, Wp, Wm, dt, extra_N2_phys=extra_N2, extra_force_phys=extra_f)

        t_now = step * dt
        active_wins = []
        if step % sample_every == 0:
            for wa in win_acc:
                if (t_now > wa['t1'] + 1e-9) and (t_now <= wa['t2'] + 1e-9):
                    active_wins.append(wa)
        record_ts = (step % ts_stride_steps == 0)

        if not active_wins and not record_ts:
            continue

        uk3, vk3, wk3, bk3 = sim.modes_to_uvwb_k(G, Wp, Wm)
        u = sim.ifft(uk3); v = sim.ifft(vk3); w = sim.ifft(wk3); b = sim.ifft(bk3)
        cfl = float(np.max(np.abs(u) + np.abs(v)) * dt / dx)
        max_cfl = max(max_cfl, cfl)

        def f2_all(arr): return fft2(arr, axes=(0, 1)) / (Nx * Nx)
        uk_z = f2_all(u); vk_z = f2_all(v)
        zeta_k = 1j*(KX2[:,:,None]*vk_z - KY2[:,:,None]*uk_z)
        div_k  = 1j*(KX2[:,:,None]*uk_z + KY2[:,:,None]*vk_z)
        inv2 = inv_kh2_sq[:,:,None]
        eR_all = 0.5 * (np.abs(zeta_k)**2) * inv2
        eD_all = 0.5 * (np.abs(div_k)**2) * inv2

        ER_sh = np.zeros((kmax_h, Nz)); ED_sh = np.zeros((kmax_h, Nz))
        for k in range(1, kmax_h + 1):
            m = (kbins == k)
            ER_sh[k - 1] = np.sum(eR_all[m], axis=0)
            ED_sh[k - 1] = np.sum(eD_all[m], axis=0)

        if record_ts:
            ek_ut = np.mean(ER_sh[:, slabs_idx['UT']] + ED_sh[:, slabs_idx['UT']], axis=1)
            ek_tp = np.mean(ER_sh[:, slabs_idx['TP']] + ED_sh[:, slabs_idx['TP']], axis=1)
            ek_ls = np.mean(ER_sh[:, slabs_idx['LS']] + ED_sh[:, slabs_idx['LS']], axis=1)
            ts['t'].append(float(t_now)); ts['cfl'].append(cfl)
            ts['UT_KE_tot'].append(float(np.sum(ek_ut))); ts['UT_KE_5_10'].append(float(np.sum(ek_ut[im])))
            ts['TP_KE_tot'].append(float(np.sum(ek_tp)))
            ts['LS_KE_tot'].append(float(np.sum(ek_ls))); ts['LS_KE_5_10'].append(float(np.sum(ek_ls[im])))

        if active_wins:
            p = sim.ifft(diagnose_pressure_k(u, v, w, b))
            uz = sim.ifft(1j*sim.KZ*uk3); vz = sim.ifft(1j*sim.KZ*vk3)
            ux = sim.ifft(1j*sim.KX*uk3); uy = sim.ifft(1j*sim.KY*uk3)
            vx = sim.ifft(1j*sim.KX*vk3); vy = sim.ifft(1j*sim.KY*vk3)
            d3 = ux + vy
            wk_z = f2_all(w); bk_z = f2_all(b); pk_z = f2_all(p)
            uzk_z = f2_all(uz); vzk_z = f2_all(vz)
            eP_all = 0.5 * (np.abs(bk_z)**2) / N2_z[None, None, :]

            psi_k = -zeta_k * inv2
            uRk_z = -1j * KY2[:,:,None] * psi_k
            vRk_z =  1j * KX2[:,:,None] * psi_k
            uR = ifft2(uRk_z * (Nx*Nx), axes=(0,1)).real
            vR = ifft2(vRk_z * (Nx*Nx), axes=(0,1)).real
            uRx = ifft2(1j*KX2[:,:,None]*uRk_z*(Nx*Nx), axes=(0,1)).real
            uRy = ifft2(1j*KY2[:,:,None]*uRk_z*(Nx*Nx), axes=(0,1)).real
            vRx = ifft2(1j*KX2[:,:,None]*vRk_z*(Nx*Nx), axes=(0,1)).real
            vRy = ifft2(1j*KY2[:,:,None]*vRk_z*(Nx*Nx), axes=(0,1)).real
            TR_all = -np.real(np.conj(uRk_z)*f2_all(uR*uRx + vR*uRy) + np.conj(vRk_z)*f2_all(uR*vRx + vR*vRy))

            TK_all = (-np.real(np.conj(uk_z)*f2_all(u*ux + v*uy + 0.5*d3*u)
                               + np.conj(vk_z)*f2_all(u*vx + v*vy + 0.5*d3*v))
                      + 0.5*np.real(np.conj(uzk_z)*f2_all(w*u) + np.conj(vzk_z)*f2_all(w*v)
                                    - np.conj(uk_z)*f2_all(w*uz) - np.conj(vk_z)*f2_all(w*vz)))
            Fp_all = np.real(np.conj(wk_z) * pk_z)

            TK_sh = np.zeros((kmax_h + 2, Nz)); TR_sh = np.zeros((kmax_h + 2, Nz))
            EP_sh = np.zeros((kmax_h, Nz)); Fp_sh = np.zeros((kmax_h, Nz))
            for k in range(0, kmax_h + 2):
                m = (kbins == k)
                TK_sh[k] = np.sum(TK_all[m], axis=0)
                TR_sh[k] = np.sum(TR_all[m], axis=0)
                if 1 <= k <= kmax_h:
                    idx = k - 1
                    EP_sh[idx] = np.sum(eP_all[m], axis=0)
                    Fp_sh[idx] = np.sum(Fp_all[m], axis=0)
            PiK_step = np.array([np.sum(TK_sh[idx+1:], axis=0) for idx in range(kmax_h)])
            PiR_step = np.array([np.sum(TR_sh[idx+1:], axis=0) for idx in range(kmax_h)])
            dFp_step = -(np.roll(Fp_sh, -1, axis=1) - np.roll(Fp_sh, 1, axis=1)) / (2.0 * dz)

            khm_U = sim.fixed_z_khm_and_s3(G, Wp, Wm, iz_list=iz_UT)
            khm_L = sim.fixed_z_khm_and_s3(G, Wp, Wm, iz_list=iz_LS)
            im_k = (khm_U['ks'] >= 5) & (khm_U['ks'] <= 10)
            pk_u = float(np.mean(khm_U['Pi_K'][im_k]))
            ps3_u = float(np.mean(khm_U['Pi_S3'][im_k]))
            pdiv_u = float(np.mean(khm_U['dPi_div'][im_k]))
            pvert_u = float(np.mean(khm_U['dPi_vert'][im_k]))
            err_u = khm_U['max_thm1_err']
            err_l = khm_L['max_thm1_err']
            global_thm1_UT = max(global_thm1_UT, err_u)
            global_thm1_LS = max(global_thm1_LS, err_l)

            for wa in active_wins:
                wa['ER_kz'] += ER_sh; wa['ED_kz'] += ED_sh; wa['EP_kz'] += EP_sh
                wa['PiK_kz'] += PiK_step; wa['PiR_kz'] += PiR_step
                wa['Fp_kz'] += Fp_sh; wa['dFp_conv_kz'] += dFp_step
                wa['PiK_UT_khm'] += pk_u; wa['PiS3_UT_khm'] += ps3_u
                wa['dPi_div_UT_khm'] += pdiv_u; wa['dPi_vert_UT_khm'] += pvert_u
                wa['thm1_err_UT'] = max(wa['thm1_err_UT'], err_u)
                wa['thm1_err_LS'] = max(wa['thm1_err_LS'], err_l)
                wa['n_samp'] += 1

    # Finalize per-window summaries
    windows_out = {}
    for wa in win_acc:
        ns = wa['n_samp']
        assert ns > 0, f"Zero samples in tropopause window {wa['label']}"
        ER_kz = wa['ER_kz'] / ns; ED_kz = wa['ED_kz'] / ns; EP_kz = wa['EP_kz'] / ns
        PiK_kz = wa['PiK_kz'] / ns; PiR_kz = wa['PiR_kz'] / ns
        Fp_kz = wa['Fp_kz'] / ns; dFp_conv_kz = wa['dFp_conv_kz'] / ns
        pk_u = wa['PiK_UT_khm'] / ns; ps3_u = wa['PiS3_UT_khm'] / ns
        pdiv_u = wa['dPi_div_UT_khm'] / ns; pvert_u = wa['dPi_vert_UT_khm'] / ns

        slabs_out = {}
        for name, idx_z in slabs_idx.items():
            ER_s = np.mean(ER_kz[:, idx_z], axis=1)
            ED_s = np.mean(ED_kz[:, idx_z], axis=1)
            EP_s = np.mean(EP_kz[:, idx_z], axis=1)
            EK_s = ER_s + ED_s
            PiK_s = np.mean(PiK_kz[:, idx_z], axis=1)
            PiR_s = np.mean(PiR_kz[:, idx_z], axis=1)
            Fp_s  = np.mean(Fp_kz[:, idx_z], axis=1)
            dFp_s = np.mean(dFp_conv_kz[:, idx_z], axis=1)
            R_m = float(np.mean(ED_s[im] / np.maximum(ER_s[im], 1e-30)))
            G_m = float(np.mean(EP_s[im] / np.maximum(EK_s[im], 1e-30)))
            vfc_m = float(np.sum(dFp_s[ks >= 5]))
            slab_dict = {
                'KE_tot': float(np.sum(EK_s)), 'ER_tot': float(np.sum(ER_s)), 'ED_tot': float(np.sum(ED_s)),
                'ER_k1': float(ER_s[0]), 'ER_1_4': float(np.sum(ER_s[:4])),
                'KE_5_10': float(np.sum(EK_s[im])), 'ER_5_10': float(np.sum(ER_s[im])), 'ED_5_10': float(np.sum(ED_s[im])),
                'R_meso': R_m, 'EP_over_EK': G_m, 'lin_IGW_EP_EK': (R_m - 1.0) / (R_m + 1.0),
                'Pi_K_k5': float(PiK_s[4]), 'Pi_R_k5': float(PiR_s[4]),
                'Pi_R_k2': float(PiR_s[1]), 'Pi_R_k3': float(PiR_s[2]),
                'F_p_up_meso': float(np.sum(Fp_s[ks >= 5])),
                'VFC_meso': vfc_m,
                'VFC_over_abs_PiK5': float(abs(vfc_m) / max(abs(float(PiK_s[4])), 1e-30)),
                'slopes_5_10': {
                    'ER': fit_slope(ks, ER_s, 5, 10),
                    'ED': fit_slope(ks, ED_s, 5, 10),
                    'EP': fit_slope(ks, EP_s, 5, 10),
                    'EK': fit_slope(ks, EK_s, 5, 10),
                },
                'ER': ER_s.tolist(), 'ED': ED_s.tolist(), 'EP': EP_s.tolist(), 'EK': EK_s.tolist(),
                'Pi_K': PiK_s.tolist(), 'Pi_R': PiR_s.tolist(), 'Fp': Fp_s.tolist(), 'dFp_conv': dFp_s.tolist(),
            }
            if kmax_h >= 21:
                slab_dict['slopes_6_14'] = {
                    'ER': fit_slope(ks, ER_s, 6, 14),
                    'ED': fit_slope(ks, ED_s, 6, 14),
                    'EP': fit_slope(ks, EP_s, 6, 14),
                    'EK': fit_slope(ks, EK_s, 6, 14),
                }
            slabs_out[name] = slab_dict

        ut_ro = float(k_f_UT * np.sqrt(2.0 * slabs_out['UT']['KE_tot']) / f0)
        windows_out[wa['label']] = {
            't1': wa['t1'], 't2': wa['t2'], 'n_samp': ns,
            'UT_Ro': ut_ro,
            'UT_Pi_S3_over_Pi_K': float(ps3_u / pk_u),
            'UT_dPi_div_over_Pi_K': float(pdiv_u / pk_u),
            'UT_dPi_vert_over_Pi_K': float(pvert_u / pk_u),
            'thm1_err_UT': wa['thm1_err_UT'], 'thm1_err_LS': wa['thm1_err_LS'],
            'slabs': slabs_out,
        }

    return {
        'params': {
            'Nx': Nx, 'Ny': Nx, 'Nz': Nz, 'kmax': kmax, 'kzmax': kzmax,
            'f0': f0, 'N_UT': N_UT, 'N_LS': N_LS, 'N0': N0, 'Lx': Lx, 'Lz': Lz,
            'dt': dt, 'T_end': T_end, 'n_total': n_total,
            'sample_dt': sample_dt, 'sample_every': sample_every,
            'windows': [[float(a), float(b)] for a, b in windows],
            'amp_rot': amp_rot, 'amp_div': amp_div, 'seed': seed,
        },
        'runtime_s': time.time() - t0,
        'max_cfl': max_cfl,
        'ks': ks.tolist(),
        'thm1_err_UT': global_thm1_UT, 'thm1_err_LS': global_thm1_LS,
        'time_series': ts,
        'windows': windows_out,
    }


# =============================================================================
# SUITE 4: Live 48x48x32 3D Boussinesq Simulations (Regimes A, B, C)
# =============================================================================
def run_suite_4():
    print("=== SUITE 4: Live Direct 3D Boussinesq PDE Simulations (48x48x32, N/f=32) ===", flush=True)
    results = {}
    for key in ('A', 'B', 'C'):
        r = run_homogeneous_simulation(key, Nx=48, Nz=32, workers=1)
        results[key] = r
        s = r['summary']
        sl = s['slopes_5_10']
        Pm = s['Pi_triad_5_9']
        s3 = s['S3_over_r']
        print(f"  [4{key}-{r['label']}] ({r['runtime_s']:.1f}s, CFL={r['max_cfl']:.3f}) Ro={s['Ro']:.3f}, EW/EG={s['EW_EG']:.3f} | slopes[5,10]: EG={sl['EG']:.2f}, EW={sl['EW']:.2f}, ED={sl['ED']:.2f}, EP={sl['EP']:.2f}, EK={sl['EK']:.2f} | R={s['R_meso_5_9']:.3f}, BCF/EG={s['BCF_EG_5_9']:.3f}")
        print(f"       Triads[5,9]: GGG={Pm['GGG']:+.2e}, GGW={Pm['GGW']:+.2e}, GWW={Pm['GWW']:+.2e} (adv={Pm['GWW_adv']:+.2e}), WWW={Pm['WWW']:+.2e}")
        print(f"       Thm1 KE (err={r['max_thm1_err']:.2e}): Pi_K={s['Pi_K_5_9']:+.2e} = Pi_S3({s['Pi_S3_5_9']:+.2e}) + dPi_div({s['dPi_div_5_9']:+.2e}) + dPi_vert({s['dPi_vert_5_9']:+.2e}) | Pi_S3/Pi_K={s['Pi_S3_over_Pi_K']:.2f}, Pi_S3_R/Pi_K={s['Pi_S3_R_5_9']/s['Pi_K_5_9']:.2f}")
        print(f"       Thm1 APE(err={r['max_thm1_A_err']:.2e}): Pi_A={s['Pi_A_5_9']:+.2e} = Pi_S3_A({s['Pi_S3_A_5_9']:+.2e}) + dPi_A_div({s['dPi_A_div_5_9']:+.2e}) + dPi_A_vert({s['dPi_A_vert_5_9']:+.2e}) | Pi_S3_A/Pi_A={s['Pi_S3_A_over_Pi_A']:.2f}")
        print(f"       S3/r(r={s['r_eval']:.3f}): tot={s3['S3_tot']:+.2e}, GGG={s3['S3_GGG']:+.2e}, GWW={s3['S3_GWW']:+.2e} (dop={s3['S3_GWW_dop']:+.2e}), WWW={s3['S3_WWW']:+.2e}", flush=True)

    rA, rB, rC = results['A'], results['B'], results['C']
    sA, sB, sC = rA['summary'], rB['summary'], rC['summary']
    for r in (rA, rB, rC):
        assert r['max_thm1_err'] < 1e-15 and r['max_thm1_A_err'] < 1e-15 and r['max_triad_sum'] < 1e-14
    assert sA['Pi_triad_5_9']['GWW'] > 0 and sA['Pi_triad_5_9']['GWW'] > 3.0 * abs(sA['Pi_triad_5_9']['WWW'])
    assert sA['Pi_triad_5_9']['GWW_adv'] / sA['Pi_triad_5_9']['GWW'] > 0.70
    assert sA['S3_over_r']['S3_tot'] < 0 and sA['S3_over_r']['S3_GWW'] < 0 and sA['S3_over_r']['S3_GWW_dop'] < 0 and sA['S3_over_r']['S3_GGG'] > 0
    assert sA['dPi_div_5_9'] < 0 and sA['dPi_vert_5_9'] < 0 and sA['Pi_S3_over_Pi_K'] > 2.0
    assert 0.90 < sA['BCF_EG_5_9'] < 1.10
    Pi_tot_B = sum(sB['Pi_triad_5_9'][k] for k in ('GGG', 'GGW', 'GWW', 'WWW'))
    assert sB['Pi_triad_5_9']['GWW'] / Pi_tot_B > 0.50 and sB['Pi_triad_5_9']['GWW'] > 1.5 * sB['Pi_triad_5_9']['WWW']
    assert sB['dPi_div_5_9'] < 0 and 1.3 < sB['Pi_S3_over_Pi_K'] < 2.8
    assert sB['S3_over_r']['S3_tot'] < 0 and sB['S3_over_r']['S3_GWW'] < 0 and sB['S3_over_r']['S3_GWW_dop'] < 0 and sB['S3_over_r']['S3_GGG'] > 0
    assert sC['EW_EG'] > 0.20
    Pi_tot_C = sum(sC['Pi_triad_5_9'][k] for k in ('GGG', 'GGW', 'GWW', 'WWW'))
    assert sC['Pi_triad_5_9']['GGG'] < 0 and sC['Pi_triad_5_9']['GWW'] / Pi_tot_C > 0.45
    assert sC['dPi_div_5_9'] < 0 and sC['dPi_vert_5_9'] > 0
    assert sC['Pi_S3_over_Pi_K'] < sB['Pi_S3_over_Pi_K'] < sA['Pi_S3_over_Pi_K']
    assert sC['S3_over_r']['S3_tot'] < 0 and sC['S3_over_r']['S3_GWW'] < 0 and sC['S3_over_r']['S3_GWW_dop'] < 0 and sC['S3_over_r']['S3_GGG'] > 0
    print("  [PASS] Suite 4 passed!\n", flush=True)
    return results


# =============================================================================
# SUITE 5: Live Long-Time Variable-N(z) Tropopause PDE (48x48x36, T_end=60.0)
# =============================================================================
def _print_trop_window(tag, w):
    print(f"  [{tag}] t=({w['t1']:.1f},{w['t2']:.1f}] (n={w['n_samp']}, UT Ro={w['UT_Ro']:.2f}, UT PiS3/PiK={w['UT_Pi_S3_over_Pi_K']:.2f}, dPdiv/K={w['UT_dPi_div_over_Pi_K']:+.2f}, dPv/K={w['UT_dPi_vert_over_Pi_K']:+.2f}):")
    for name in ('UT', 'TP', 'LS'):
        sl = w['slabs'][name]
        s5 = sl['slopes_5_10']
        ext = ""
        if 'slopes_6_14' in sl:
            s6 = sl['slopes_6_14']
            ext = f" s[6-14]=(R:{s6['ER']:.2f},D:{s6['ED']:.2f},P:{s6['EP']:.2f},K:{s6['EK']:.2f})"
        print(f"    [{name}] KE_tot={sl['KE_tot']:.5f} KE[5-10]={sl['KE_5_10']:.5f} | R={sl['R_meso']:6.3f} EP/EK={sl['EP_over_EK']:.3f} (lin={sl['lin_IGW_EP_EK']:+.3f}) | "
              f"s[5-10]=(R:{s5['ER']:.2f},D:{s5['ED']:.2f},P:{s5['EP']:.2f},K:{s5['EK']:.2f}){ext} | "
              f"PiK(5)={sl['Pi_K_k5']:+.2e} PiR(5)={sl['Pi_R_k5']:+.2e} Fp={sl['F_p_up_meso']:+.2e} VFC={sl['VFC_meso']:+.2e}")

def run_suite_5():
    print("=== SUITE 5: Live Long-Time Variable-N(z) Tropopause PDE (48x48x36, T_end=60.0 = 9.5 inertial periods) ===", flush=True)
    wins = [(7.2, 9.9), (25.2, 27.9), (36.0, 48.0), (48.0, 60.0), (36.0, 60.0)]
    res = run_tropopause_simulation(Nx=48, Nz=36, dt=0.018, T_end=60.0, sample_dt=0.45, windows=wins, workers=1, seed=77)
    for lbl in ('7.2_9.9', '25.2_27.9', '36.0_48.0', '48.0_60.0', '36.0_60.0'):
        _print_trop_window(f"48-live {lbl}", res['windows'][lbl])
    print(f"  Runtime={res['runtime_s']:.1f}s, max_CFL={res['max_cfl']:.3f} | Thm1 err: UT={res['thm1_err_UT']:.2e}, LS={res['thm1_err_LS']:.2e}", flush=True)

    assert res['thm1_err_UT'] < 1e-15 and res['thm1_err_LS'] < 1e-15
    # Verify exact reproduction of reviewer's t=25.2 spin-up check vs round-1 transient (7.2, 9.9]:
    w0 = res['windows']['7.2_9.9']
    w25 = res['windows']['25.2_27.9']
    w36_48 = res['windows']['36.0_48.0']
    w48_60 = res['windows']['48.0_60.0']
    w_eq = res['windows']['36.0_60.0']
    ut_ke_ratio = w25['slabs']['UT']['KE_5_10'] / w0['slabs']['UT']['KE_5_10']
    assert 2.2 < ut_ke_ratio < 2.7, f"Unexpected UT KE[5-10] jump at t=25.2: {ut_ke_ratio}"
    assert w0['slabs']['TP']['R_meso'] > 7.5 and 2.5 < w25['slabs']['TP']['R_meso'] < 3.5
    # Verify levelling off between consecutive late-time windows (36, 48] and (48, 60]:
    assert abs(w48_60['slabs']['UT']['KE_tot'] - w36_48['slabs']['UT']['KE_tot']) / w36_48['slabs']['UT']['KE_tot'] < 0.15
    assert abs(w48_60['slabs']['TP']['KE_tot'] - w36_48['slabs']['TP']['KE_tot']) / w36_48['slabs']['TP']['KE_tot'] < 0.15
    assert abs(w48_60['slabs']['LS']['KE_5_10'] - w36_48['slabs']['LS']['KE_5_10']) / w36_48['slabs']['LS']['KE_5_10'] < 0.15
    # Verify persistent UT-to-LS dynamical regime transition in equilibrated window (36, 60]:
    UT, TP, LS = w_eq['slabs']['UT'], w_eq['slabs']['TP'], w_eq['slabs']['LS']
    assert UT['R_meso'] < 0.6 and 1.5 < TP['R_meso'] < 3.0 and LS['R_meso'] > 6.0 and (LS['R_meso'] / UT['R_meso']) > 12.0
    assert abs(LS['EP_over_EK'] - LS['lin_IGW_EP_EK']) < 0.10
    assert UT['Pi_K_k5'] > 0 and UT['Pi_R_k5'] < 0 and UT['VFC_meso'] < 0
    assert TP['F_p_up_meso'] > 0 and LS['F_p_up_meso'] > 0 and LS['VFC_meso'] > 0
    assert LS['VFC_meso'] > 50.0 * abs(LS['Pi_K_k5'])
    assert w_eq['UT_Pi_S3_over_Pi_K'] > 1.1
    print("  [PASS] Suite 5 passed!\n", flush=True)
    return res


# =============================================================================
# SUITE 6: Audit Archived High-Resolution Homogeneous & Long-Time Tropopause Runs
# =============================================================================
def run_suite_6(live_suite4=None, live_suite5=None):
    print("=== SUITE 6: Independent Audit of Archived exp1_* & Long-Time exp2b_* Production Runs ===")
    here = os.path.dirname(os.path.abspath(__file__))
    expected_exp1 = [
        ('A', 'exp1_A_48x48x32.json', 48, 32),
        ('A', 'exp1_A_64x64x48.json', 64, 48),
        ('A', 'exp1_A_96x96x48.json', 96, 48),
        ('B', 'exp1_B_48x48x32.json', 48, 32),
        ('B', 'exp1_B_64x64x48.json', 64, 48),
        ('B', 'exp1_B_96x96x48.json', 96, 48),
        ('C', 'exp1_C_48x48x32.json', 48, 32),
        ('C', 'exp1_C_64x64x48.json', 64, 48),
        ('C', 'exp1_C_96x96x48.json', 96, 48),
        ('C', 'exp1_C_96x96x64.json', 96, 64),
    ]
    print("  -- Part 6A: Matched-Resolution Homogeneous Suite (exp1_*, common window k in [5,10] + lattice-norm + extended) --")
    for reg, fname, Nx, Nz in expected_exp1:
        fpath = os.path.join(here, fname)
        assert os.path.exists(fpath), f"Missing archived spectrum file: {fpath}"
        with open(fpath, 'r') as fp:
            d = json.load(fp)
        p = d['params']
        assert p['Nx'] == Nx and p['Nz'] == Nz
        assert 3 * p['kmax'] < Nx and 3 * p['kzmax'] < Nz, "Strict cubic dealiasing violated!"
        base = REGIME_BASE_CFGS[reg]
        for k_chk in ('eps_G', 'eps_W', 'alpha_hypo', 'k_hypo', 'seed'):
            assert abs(p[k_chk] - base[k_chk]) < 1e-15, f"Parameter mismatch for {fname}: {k_chk}"
        assert d['max_thm1_err'] < 1e-15 and d['max_thm1_A_err'] < 1e-15 and d['max_triad_sum'] < 1e-14

        ks = np.array(d['ks']); sp = d['spectra']
        sG = fit_slope(ks, sp['EG'], 5, 10)
        sW = fit_slope(ks, sp['EW'], 5, 10)
        sD = fit_slope(ks, sp['ED'], 5, 10)
        sP = fit_slope(ks, sp['EP'], 5, 10)
        sK = fit_slope(ks, sp['EK'], 5, 10)
        assert abs(sW - d['summary']['slopes_5_10']['EW']) < 1e-12
        assert abs(sD - d['summary']['slopes_5_10']['ED']) < 1e-12
        assert abs(sP - d['summary']['slopes_5_10']['EP']) < 1e-12
        assert abs(sK - d['summary']['slopes_5_10']['EK']) < 1e-12

        # Lattice-normalized slopes on [5, 10]
        cnts = lattice_shell_counts(Nx, ks)
        lat_fac = 2.0 * np.pi * ks / cnts
        sW_l = fit_slope(ks, np.array(sp['EW']) * lat_fac, 5, 10)
        sD_l = fit_slope(ks, np.array(sp['ED']) * lat_fac, 5, 10)
        sP_l = fit_slope(ks, np.array(sp['EP']) * lat_fac, 5, 10)
        sK_l = fit_slope(ks, np.array(sp['EK']) * lat_fac, 5, 10)

        if live_suite4 is not None and Nx == 48 and Nz == 32:
            live_sp = np.array(live_suite4[reg]['spectra']['EW'])
            arch_sp = np.array(sp['EW'])
            rel_diff = float(np.max(np.abs(live_sp - arch_sp)) / np.max(arch_sp))
            assert rel_diff < 1e-12, f"Live vs archived 48x48x32 mismatch: {rel_diff}"

        ext_str = ""
        if p['kmax'] >= 21:
            s6 = tuple(fit_slope(ks, sp[k], 6, 14) for k in ('EW', 'ED', 'EP', 'EK'))
            ext_str += f" [6,14]({s6[0]:.2f},{s6[1]:.2f},{s6[2]:.2f},{s6[3]:.2f})"
        if p['kmax'] >= 31:
            s8 = tuple(fit_slope(ks, sp[k], 8, 18) for k in ('EW', 'ED', 'EP', 'EK'))
            s10 = tuple(fit_slope(ks, sp[k], 10, 22) for k in ('EW', 'ED', 'EP', 'EK'))
            ext_str += f" [8,18]({s8[0]:.2f},{s8[1]:.2f},{s8[2]:.2f},{s8[3]:.2f}) [10,22]({s10[0]:.2f},{s10[1]:.2f},{s10[2]:.2f},{s10[3]:.2f})"

        s = d['summary']
        Pm = s['Pi_triad_5_9']
        Pi_tot = sum(Pm[k] for k in ('GGG', 'GGW', 'GWW', 'WWW'))
        tri_pct = {k: 100.0 * Pm[k] / Pi_tot for k in ('GGG', 'GGW', 'GWW', 'WWW')}
        adv_pct = 100.0 * Pm['GWW_adv'] / Pm['GWW']
        s3 = s['S3_over_r']
        s3_gww_pct = 100.0 * s3['S3_GWW'] / s3['S3_tot']
        print(f"  {fname[:-5]:<15} Ro={s['Ro']:.3f} EW/EG={s['EW_EG']:.3f} R={s['R_meso_5_9']:.3f} BCF/EG={s['BCF_EG_5_9']:.3f} | "
              f"[5,10]({sG:.2f},{sW:.2f},{sD:.2f},{sP:.2f},{sK:.2f}) lat({sW_l:.2f},{sD_l:.2f},{sP_l:.2f},{sK_l:.2f}){ext_str}")
        print(f"       [5,9] Triads=({tri_pct['GGG']:+.1f}%,{tri_pct['GGW']:+.1f}%,{tri_pct['GWW']:+.1f}%[adv {adv_pct:.0f}%],{tri_pct['WWW']:+.1f}%) | "
              f"KE PiS3/K={s['Pi_S3_over_Pi_K']:.2f}({s['dPi_div_5_9']/s['Pi_K_5_9']:+.2f},{s['dPi_vert_5_9']/s['Pi_K_5_9']:+.2f}) | "
              f"APE PiS3A/A={s['Pi_S3_A_over_Pi_A']:.2f}({s['dPi_A_div_5_9']/s['Pi_A_5_9']:+.2f},{s['dPi_A_vert_5_9']/s['Pi_A_5_9']:+.2f}) | "
              f"S3GWW/tot={s3_gww_pct:.1f}% (GGG>0:{s3['S3_GGG']>0}, dop<0:{s3['S3_GWW_dop']<0}) | err=({d['max_thm1_err']:.1e},{d['max_thm1_A_err']:.1e})")
        if p['kmax'] >= 31:
            im8 = (ks >= 8) & (ks <= 16)
            Pt = d['Pi_triad']; Kf = d['khm_fluxes']
            Pm8 = {k: float(np.mean(np.array(Pt[k])[im8])) for k in ('GGG', 'GGW', 'GWW', 'WWW', 'GWW_adv')}
            Ptot8 = sum(Pm8[k] for k in ('GGG', 'GGW', 'GWW', 'WWW'))
            pK8 = float(np.mean(np.array(Kf['Pi_K'])[im8])); pS8 = float(np.mean(np.array(Kf['Pi_S3'])[im8]))
            pd8 = float(np.mean(np.array(Kf['dPi_div'])[im8])); pv8 = float(np.mean(np.array(Kf['dPi_vert'])[im8]))
            pA8 = float(np.mean(np.array(Kf['Pi_A'])[im8])); pSA8 = float(np.mean(np.array(Kf['Pi_S3_A'])[im8]))
            print(f"       [8,16] Triads=({100*Pm8['GGG']/Ptot8:+.1f}%,{100*Pm8['GGW']/Ptot8:+.1f}%,{100*Pm8['GWW']/Ptot8:+.1f}%[adv {100*Pm8['GWW_adv']/Pm8['GWW']:.0f}%],{100*Pm8['WWW']/Ptot8:+.1f}%) | "
                  f"KE PiS3/K={pS8/pK8:.2f}({pd8/pK8:+.2f},{pv8/pK8:+.2f}) | APE PiS3A/A={pSA8/pA8:.2f}")

    print("\n  -- Part 6B: Long-Time Variable-N(z) Tropopause Equilibration Runs (exp2b_*) --")
    trop_files = [
        ('exp2b_48x48x36.json', 48, 36, 120.0, ('7.2_9.9', '25.2_27.9', '36.0_48.0', '48.0_60.0', '60.0_90.0', '90.0_120.0', '60.0_120.0')),
        ('exp2b_48x48x36_seed177.json', 48, 36, 120.0, ('7.2_9.9', '25.2_27.9', '60.0_90.0', '90.0_120.0', '60.0_120.0')),
        ('exp2b_64x64x48.json', 64, 48, 72.0, ('7.2_9.9', '25.2_27.9', '25.0_40.0', '40.0_56.0', '56.0_72.0', '40.0_72.0')),
    ]
    for fname, Nx, Nz, T_end_exp, win_keys in trop_files:
        fpath = os.path.join(here, fname)
        assert os.path.exists(fpath), f"Missing archived tropopause file: {fpath}"
        with open(fpath, 'r') as fp:
            tp = json.load(fp)
        p = tp['params']
        assert p['Nx'] == Nx and p['Nz'] == Nz and abs(p['T_end'] - T_end_exp) < 1e-9
        assert 3 * p['kmax'] < Nx and 3 * p['kzmax'] < Nz, "Strict cubic dealiasing violated!"
        assert tp['thm1_err_UT'] < 1e-15 and tp['thm1_err_LS'] < 1e-15
        ks = np.array(tp['ks']); im = (ks >= 5) & (ks <= 10)

        print(f"  * {fname} ({Nx}x{Nx}x{Nz}, seed={p['seed']}, T_end={p['T_end']:.1f} [{p['T_end']/(2*np.pi):.1f} inertial periods], max_CFL={tp['max_cfl']:.3f}, Thm1 UT={tp['thm1_err_UT']:.1e}, LS={tp['thm1_err_LS']:.1e}):")
        for wk in win_keys:
            w = tp['windows'][wk]
            # Independently recompute slopes & R_meso from raw saved spectra arrays
            for sl_name in ('UT', 'TP', 'LS'):
                sl = w['slabs'][sl_name]
                er = np.array(sl['ER']); ed = np.array(sl['ED']); ep = np.array(sl['EP']); ek = er + ed
                assert abs(fit_slope(ks, er, 5, 10) - sl['slopes_5_10']['ER']) < 1e-12
                assert abs(fit_slope(ks, ed, 5, 10) - sl['slopes_5_10']['ED']) < 1e-12
                assert abs(fit_slope(ks, ep, 5, 10) - sl['slopes_5_10']['EP']) < 1e-12
                assert abs(fit_slope(ks, ek, 5, 10) - sl['slopes_5_10']['EK']) < 1e-12
                assert abs(float(np.mean(ed[im] / np.maximum(er[im], 1e-30))) - sl['R_meso']) < 1e-12
            _print_trop_window(f"{fname[:-5]} {wk}", w)

        # Bit-for-bit match of live Suite 5 (t <= 60) vs archived exp2b_48x48x36.json (t <= 120)
        if live_suite5 is not None and fname == 'exp2b_48x48x36.json':
            for wk in ('7.2_9.9', '25.2_27.9', '36.0_48.0', '48.0_60.0'):
                for sl_name in ('UT', 'TP', 'LS'):
                    a_live = np.array(live_suite5['windows'][wk]['slabs'][sl_name]['ED'])
                    a_arch = np.array(tp['windows'][wk]['slabs'][sl_name]['ED'])
                    rel = float(np.max(np.abs(a_live - a_arch)) / np.max(a_arch))
                    assert rel < 1e-12, f"Live Suite 5 vs archived {fname} mismatch in {wk}/{sl_name}: {rel}"
            print("    -> Bit-for-bit match confirmed between live Suite 5 (t <= 60) and archived exp2b_48x48x36.json (rel_diff < 1e-12)!")

        # Check consecutive late-time window stationarity and UT-to-LS transition
        if T_end_exp >= 120.0:
            wA, wB, wEq = tp['windows']['60.0_90.0'], tp['windows']['90.0_120.0'], tp['windows']['60.0_120.0']
        else:
            wA, wB, wEq = tp['windows']['40.0_56.0'], tp['windows']['56.0_72.0'], tp['windows']['40.0_72.0']
        assert abs(wB['slabs']['UT']['KE_tot'] - wA['slabs']['UT']['KE_tot']) / wA['slabs']['UT']['KE_tot'] < 0.15
        assert abs(wB['slabs']['UT']['KE_5_10'] - wA['slabs']['UT']['KE_5_10']) / wA['slabs']['UT']['KE_5_10'] < 0.20
        assert abs(wB['slabs']['TP']['KE_tot'] - wA['slabs']['TP']['KE_tot']) / wA['slabs']['TP']['KE_tot'] < 0.25
        assert abs(wB['slabs']['TP']['KE_5_10'] - wA['slabs']['TP']['KE_5_10']) / wA['slabs']['TP']['KE_5_10'] < 0.15
        assert abs(wB['slabs']['LS']['KE_5_10'] - wA['slabs']['LS']['KE_5_10']) / wA['slabs']['LS']['KE_5_10'] < 0.15
        assert abs(wB['slabs']['LS']['R_meso'] - wA['slabs']['LS']['R_meso']) / wA['slabs']['LS']['R_meso'] < 0.15
        UT, TP, LS = wEq['slabs']['UT'], wEq['slabs']['TP'], wEq['slabs']['LS']
        assert UT['R_meso'] < 0.6 and 1.5 < TP['R_meso'] < 3.0 and LS['R_meso'] > 6.0 and (LS['R_meso'] / UT['R_meso']) > 12.0
        assert UT['Pi_K_k5'] > 0 and UT['Pi_R_k5'] < 0 and UT['VFC_meso'] < 0
        assert LS['VFC_meso'] > 50.0 * abs(LS['Pi_K_k5']) and LS['F_p_up_meso'] > 0
        assert abs(LS['EP_over_EK'] - LS['lin_IGW_EP_EK']) < 0.10

    print("  [PASS] Suite 6 passed!\n", flush=True)


if __name__ == '__main__':
    t_start = time.time()
    run_suite_1()
    run_suite_2()
    run_suite_3()
    live_s4 = run_suite_4()
    live_s5 = run_suite_5()
    run_suite_6(live_suite4=live_s4, live_suite5=live_s5)
    total_s = time.time() - t_start
    print(f"ALL 6 VERIFICATION SUITES PASSED SUCCESSFULLY IN {total_s:.2f} s (< 300 s limit)!")
    assert total_s < 300.0
