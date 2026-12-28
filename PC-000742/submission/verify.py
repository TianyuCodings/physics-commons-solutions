#!/usr/bin/env python3
"""
Standalone Offline Verification Script for Physics Commons PC-000742 (PC-742):
Physical origin of the atmospheric mesoscale k^{-5/3} kinetic-energy spectrum.

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access.
Expected runtime: ~60-90 s (< 300 s limit). Exits 0 if all assertions pass.

Suites:
  1. Theorem 1 (Exact Fixed-Altitude 3D Horizontal KHM Identity for KE & APE,
     exact Augier-Lindborg equivalence, exact Hankel spectral-flux inversion)
     and Proposition 1 (Exact Catalytic Doppler S_3 Law with zero divergence bias).
  2. Theorem 2 (Exact Non-Hydrostatic BCF14 Wave-Vortex Identity, Craya-Herring /
     Bartello normal-mode orthonormality, inviscid 3D Boussinesq energy conservation,
     5th-order IFRK4 time convergence, and exact 4-way triad conservation).
  3. Theorem 3 (Exact Bessel-I2 Green's Function, Kummer 1F1 Broadband k^{-5/3}
     Stratospheric Response, Exact Vertical-Flux Deposition Law, O(ds^2) Crank-Nicolson
     PDE convergence, and zero-parameter UTLS physical scale table).
  4. Direct 3D Pseudospectral Rotating Stratified Boussinesq PDE Simulations
     (48x48x32, N/f=32) across 3 UTLS regimes:
       - 4A: Low-to-UTLS Ro catalytic QG-IGW regime (Ro ~ 0.22)
       - 4B: Finite-Ro UTLS Doppler-transition regime (Ro ~ 0.55)
       - 4C: Pure large-scale geostrophic forcing, zero wave forcing (Ro ~ 0.90)
  5. Direct 3D Variable-N(z) Tropopause Boussinesq PDE Simulation (48x48x36,
     N_UT=16 f0 -> N_LS=32 f0, zero free drag) verifying the UT-to-LS flip of
     R = E_D/E_R, horizontal flux Pi_K, and vertical IGW flux convergence -dF_p/dz.
"""
import os
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.fft import rfftn, irfftn, fft2, ifft2
from scipy.special import jv, ive, gamma, hyp1f1
from scipy.integrate import quad
from scipy.linalg import solve_banded


# =============================================================================
# Core 3D Pseudospectral Rotating Stratified Boussinesq Solver
# =============================================================================
class Boussinesq3D:
    def __init__(self, Nx=48, Ny=48, Nz=32, f0=1.0, N0=32.0,
                 Lx=2*np.pi, Ly=2*np.pi, Lz=None,
                 nu_h=0.0, nu_z=0.0, p_visc=4,
                 alpha_hypo=0.0, k_hypo=2.0, workers=2):
        self.Nx, self.Ny, self.Nz = Nx, Ny, Nz
        self.f0 = float(f0)
        self.N0 = float(N0)
        self.Lx = float(Lx)
        self.Ly = float(Ly)
        self.Lz = float(Lx * (f0 / N0)) if Lz is None else float(Lz)
        self.workers = workers

        self.kx = np.fft.fftfreq(Nx, d=self.Lx/(2*np.pi*Nx))
        self.ky = np.fft.fftfreq(Ny, d=self.Ly/(2*np.pi*Ny))
        self.kz = np.fft.rfftfreq(Nz, d=self.Lz/(2*np.pi*Nz))
        KX, KY, KZ = np.meshgrid(self.kx, self.ky, self.kz, indexing='ij')
        self.KX, self.KY, self.KZ = KX, KY, KZ
        self.KH2 = KX**2 + KY**2
        self.KH = np.sqrt(self.KH2)
        self.K2 = self.KH2 + KZ**2
        self.K = np.sqrt(self.K2)
        self.KZs = (self.f0 / self.N0) * KZ
        self.K_qg = np.sqrt(self.KH2 + self.KZs**2)

        # Strict < N/3 dealiasing guarantees zero aliasing even for cubic products (3*kmax < N)!
        kx_cut = ((Nx - 1) // 3) * (2*np.pi / self.Lx)
        ky_cut = ((Ny - 1) // 3) * (2*np.pi / self.Ly)
        kz_cut = ((Nz - 1) // 3) * (2*np.pi / self.Lz)
        self.kmax_int = (Nx - 1) // 3
        self.kzmax_int = (Nz - 1) // 3
        self.dealias = ((np.abs(KX) <= kx_cut + 1e-12) &
                        (np.abs(KY) <= ky_cut + 1e-12) &
                        (np.abs(KZ) <= kz_cut + 1e-12))
        self.dealias[0, 0, 0] = False

        w_rfft = np.full(Nz//2 + 1, 2.0)
        w_rfft[0] = 1.0
        if Nz % 2 == 0:
            w_rfft[-1] = 1.0
        self.w_rfft = w_rfft[None, None, :] / float(Nx * Ny * Nz)**2

        self._build_basis()

        self.D_rate = nu_h * (self.KH2**p_visc) + nu_z * ((self.KZs**2)**p_visc)
        if alpha_hypo > 0.0:
            low_mask = (self.K_qg > 0) & (self.K_qg <= k_hypo)
            self.D_rate = self.D_rate + alpha_hypo * low_mask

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
        uk, vk, wk, bk = self.ch_to_uvwb_k(phi1, phi2, phi3)
        u = self.ifft(uk); v = self.ifft(vk); w = self.ifft(wk); b = self.ifft(bk)
        uu_k = self.fft(u*u); uv_k = self.fft(u*v); uw_k = self.fft(u*w)
        vv_k = self.fft(v*v); vw_k = self.fft(v*w); ww_k = self.fft(w*w)
        ub_k = self.fft(u*b); vb_k = self.fft(v*b); wb_k = self.fft(w*b)

        nu_x = -1j * (self.KX * uu_k + self.KY * uv_k + self.KZ * uw_k)
        nu_y = -1j * (self.KX * uv_k + self.KY * vv_k + self.KZ * vw_k)
        nu_z = -1j * (self.KX * uw_k + self.KY * vw_k + self.KZ * ww_k)
        nb   = -1j * (self.KX * ub_k + self.KY * vb_k + self.KZ * wb_k)

        if extra_N2_phys is not None:
            nb = nb - self.fft(extra_N2_phys * w)
        if extra_force_phys is not None:
            fx, fy, fz, fb = extra_force_phys(u, v, w, b)
            if fx is not None: nu_x = nu_x + self.fft(fx)
            if fy is not None: nu_y = nu_y + self.fft(fy)
            if fz is not None: nu_z = nu_z + self.fft(fz)
            if fb is not None: nb   = nb   + self.fft(fb)

        n1, n2, n3 = self.uvwb_k_to_ch(nu_x, nu_y, nu_z, nb)
        return n1 * self.dealias, n2 * self.dealias, n3 * self.dealias

    def step_ifrk2(self, G, Wp, Wm, dt, force_modes=None, extra_N2_phys=None, extra_force_phys=None):
        ef_G = np.exp(-dt * self.D_rate)
        ef_p = ef_G * np.exp(-1j * dt * self.omega)
        ef_m = ef_G * np.exp(+1j * dt * self.omega)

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
        eh_G = np.exp(-0.5 * dt * self.D_rate)
        eh_p = eh_G * np.exp(-0.5j * dt * self.omega)
        eh_m = eh_G * np.exp(+0.5j * dt * self.omega)
        ef_G = eh_G * eh_G; ef_p = eh_p * eh_p; ef_m = eh_m * eh_m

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
        uGk, vGk, wGk, _ = self.modes_to_uvwb_k(G, zero, zero)
        uWk, vWk, wWk, _ = self.modes_to_uvwb_k(zero, Wp, Wm)
        uk = uGk + uWk; vk = vGk + vWk; wk = wGk + wWk
        u = self.ifft(uk); v = self.ifft(vk); w = self.ifft(wk)
        uG = self.ifft(uGk); vG = self.ifft(vGk)
        uW = self.ifft(uWk); vW = self.ifft(vWk)
        d = self.ifft(1j*(self.KX*uk + self.KY*vk))
        uz = self.ifft(1j*self.KZ*uk); vz = self.ifft(1j*self.KZ*vk)
        ux = self.ifft(1j*self.KX*uk); uy = self.ifft(1j*self.KY*uk)
        vx = self.ifft(1j*self.KX*vk); vy = self.ifft(1j*self.KY*vk)

        Nx, Ny = self.Nx, self.Ny
        KX2, KY2 = np.meshgrid(self.kx, self.ky, indexing='ij')
        KH2_2d = np.sqrt(KX2**2 + KY2**2)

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
        TK_spec_k = np.zeros((Nx, Ny)); TS3_spec_k = np.zeros((Nx, Ny))
        Tdiv_spec_k = np.zeros((Nx, Ny)); Tvert_spec_k = np.zeros((Nx, Ny))
        max_thm1_err = 0.0

        iz_list = list(iz_list)
        n_z = len(iz_list)
        for iz in iz_list:
            u2, v2, w2, d2 = u[:,:,iz], v[:,:,iz], w[:,:,iz], d[:,:,iz]
            uz2, vz2 = uz[:,:,iz], vz[:,:,iz]
            ux2, uy2, vx2, vy2 = ux[:,:,iz], uy[:,:,iz], vx[:,:,iz], vy[:,:,iz]

            vx_t, vy_t = V_vec(u2, v2, u2, v2)
            vx_ggg, vy_ggg = V_vec(uG[:,:,iz], vG[:,:,iz], uG[:,:,iz], vG[:,:,iz])
            vx_gww1, vy_gww1 = V_vec(uG[:,:,iz], vG[:,:,iz], uW[:,:,iz], vW[:,:,iz])
            vx_gww2, vy_gww2 = V_cross(uW[:,:,iz], vW[:,:,iz], uG[:,:,iz], vG[:,:,iz], uW[:,:,iz], vW[:,:,iz])
            vx_www, vy_www = V_vec(uW[:,:,iz], vW[:,:,iz], uW[:,:,iz], vW[:,:,iz])

            Vx_tot += vx_t / n_z; Vy_tot += vy_t / n_z
            Vx_GGG += vx_ggg / n_z; Vy_GGG += vy_ggg / n_z
            Vx_GWW_dop += vx_gww1 / n_z; Vy_GWW_dop += vy_gww1 / n_z
            Vx_GWW += (vx_gww1 + vx_gww2) / n_z; Vy_GWW += (vy_gww1 + vy_gww2) / n_z
            Vx_WWW += vx_www / n_z; Vy_WWW += vy_www / n_z

            u2k, v2k = f2(u2), f2(v2); uz2k, vz2k = f2(uz2), f2(vz2)
            TK_hor_k = -np.real(np.conj(u2k)*f2(u2*ux2 + v2*uy2 + 0.5*d2*u2)
                                + np.conj(v2k)*f2(u2*vx2 + v2*vy2 + 0.5*d2*v2))
            TK_vert_k = 0.5*np.real(np.conj(uz2k)*f2(w2*u2) + np.conj(vz2k)*f2(w2*v2)
                                    - np.conj(u2k)*f2(w2*uz2) - np.conj(v2k)*f2(w2*vz2))
            TK_k = TK_hor_k + TK_vert_k

            u2_sq = u2**2 + v2**2
            T_div_r = 0.25 * (corr2(u2_sq, d2) + corr2(d2, u2_sq)
                              - corr2(d2*u2, u2) - corr2(d2*v2, v2)
                              - corr2(u2, d2*u2) - corr2(v2, d2*v2))
            T_vert_r = 0.25 * (corr2(u2, w2*uz2) + corr2(v2, w2*vz2) - corr2(uz2, w2*u2) - corr2(vz2, w2*v2)
                               - corr2(w2*u2, uz2) - corr2(w2*v2, vz2) + corr2(w2*uz2, u2) + corr2(w2*vz2, v2))
            TS3_k = 0.25 * np.real(1j*KX2*f2(vx_t) + 1j*KY2*f2(vy_t))
            Tdiv_k = np.real(f2(T_div_r)); Tvert_k = np.real(f2(T_vert_r))
            max_thm1_err = max(max_thm1_err, float(np.max(np.abs(TK_k - (TS3_k - Tdiv_k - Tvert_k)))))

            TK_spec_k += TK_k / n_z; TS3_spec_k += TS3_k / n_z
            Tdiv_spec_k += Tdiv_k / n_z; Tvert_spec_k += Tvert_k / n_z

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

        kmax = self.kmax_int
        kbins = np.rint(KH2_2d * (self.Lx / (2*np.pi))).astype(int)
        ks = np.arange(1, kmax + 1)
        def to_flux(Tk):
            sh = np.array([np.sum(Tk[kbins == k]) for k in range(0, kmax + 2)])
            return np.array([np.sum(sh[k:]) for k in ks])

        return {
            'rs': rs, 'S3_tot': S3_tot, 'S3_GGG': S3_GGG, 'S3_GGW': S3_GGW,
            'S3_GWW': S3_GWW, 'S3_GWW_dop': S3_GWW_dop, 'S3_WWW': S3_WWW,
            'ks': ks, 'Pi_K': to_flux(TK_spec_k), 'Pi_S3': to_flux(TS3_spec_k),
            'dPi_div': to_flux(-Tdiv_spec_k), 'dPi_vert': to_flux(-Tvert_spec_k),
            'max_thm1_err': max_thm1_err,
        }


# =============================================================================
# SUITE 1: Theorem 1 (Fixed-z 3D KHM) & Proposition 1 (Catalytic Doppler S_3)
# =============================================================================
def run_suite_1():
    print("=== SUITE 1: Theorem 1 (Fixed-z 3D KHM) & Proposition 1 (Catalytic Doppler S_3) ===")
    rng = np.random.default_rng(42)
    Nx, Ny, Nz = 32, 32, 24
    Lx, Ly, Lz = 2*np.pi, 2*np.pi, 2*np.pi
    kx = np.fft.fftfreq(Nx, d=Lx/(2*np.pi*Nx))
    ky = np.fft.fftfreq(Ny, d=Ly/(2*np.pi*Ny))
    kz = np.fft.fftfreq(Nz, d=Lz/(2*np.pi*Nz))
    KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing='ij')
    K2 = KX**2 + KY**2 + KZ**2

    def rand_band(kxy_c=5, kz_c=3):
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

    u2k, v2k = f2(u2), f2(v2); uz2k, vz2k = f2(uz2), f2(vz2)
    TK_hor_k = -np.real(np.conj(u2k)*f2(u2*ux2 + v2*uy2 + 0.5*d2*u2)
                        + np.conj(v2k)*f2(u2*vx2 + v2*vy2 + 0.5*d2*v2))
    TK_vert_k = 0.5*np.real(np.conj(uz2k)*f2(w2*u2) + np.conj(vz2k)*f2(w2*v2)
                            - np.conj(u2k)*f2(w2*uz2) - np.conj(v2k)*f2(w2*vz2))
    TK_k = TK_hor_k + TK_vert_k

    # Verify exact equivalence with Augier-Lindborg (2013) Eq. (23) (dealiased kz <= 3 => 2*3 = 6 < Nz/2 = 8)
    uk_z = np.fft.fft2(u, axes=(0,1)) / (Nx*Ny); vk_z = np.fft.fft2(v, axes=(0,1)) / (Nx*Ny)
    wuk_z = np.fft.fft2(w*u, axes=(0,1)) / (Nx*Ny); wvk_z = np.fft.fft2(w*v, axes=(0,1)) / (Nx*Ny)
    Fz_k = np.real(np.conj(uk_z)*wuk_z + np.conj(vk_z)*wvk_z)
    dFz_dz = np.fft.ifft(1j*kz[None,None,:]*np.fft.fft(Fz_k, axis=2), axis=2).real[:,:,iz]
    TK_AL_k = -np.real(np.conj(u2k)*f2(u2*ux2 + v2*uy2 + w2*uz2)
                       + np.conj(v2k)*f2(u2*vx2 + v2*vy2 + w2*vz2)) + 0.5*dFz_dz
    err_AL = np.max(np.abs(TK_k - TK_AL_k))

    # Physical-space Theorem 1 check
    u2_sq = u2**2 + v2**2; ones = np.ones_like(u2)
    Vx = (corr(ones, u2*u2_sq) - 2*corr(u2, u2*u2) - 2*corr(v2, u2*v2) + corr(u2_sq, u2)
          - corr(u2, u2_sq) + 2*corr(u2*u2, u2) + 2*corr(u2*v2, v2) - corr(u2*u2_sq, ones))
    Vy = (corr(ones, v2*u2_sq) - 2*corr(u2, v2*u2) - 2*corr(v2, v2*v2) + corr(u2_sq, v2)
          - corr(v2, u2_sq) + 2*corr(v2*u2, u2) + 2*corr(v2*v2, v2) - corr(v2*u2_sq, ones))
    KX2, KY2 = np.meshgrid(kx, ky, indexing='ij')
    divV_q = 0.25 * np.fft.ifft2(1j*KX2*np.fft.fft2(Vx) + 1j*KY2*np.fft.fft2(Vy)).real
    T_div_r = 0.25 * (corr(u2_sq, d2) + corr(d2, u2_sq) - corr(d2*u2, u2) - corr(d2*v2, v2)
                      - corr(u2, d2*u2) - corr(v2, d2*v2))
    term1 = (corr(d2*u2_sq, ones) + corr(d2, u2_sq) - 2*corr(d2*u2, u2) - 2*corr(d2*v2, v2)
             + corr(u2_sq, d2) + corr(ones, d2*u2_sq) - 2*corr(u2, d2*u2) - 2*corr(v2, d2*v2))
    term2 = corr(ones, d2*u2_sq) - corr(u2_sq, d2) - corr(d2, u2_sq) + corr(d2*u2_sq, ones)
    err_div_alg = np.max(np.abs(T_div_r - 0.125*(term1 - term2)))
    T_vert_r = 0.25 * (corr(u2, w2*uz2) + corr(v2, w2*vz2) - corr(uz2, w2*u2) - corr(vz2, w2*v2)
                       - corr(w2*u2, uz2) - corr(w2*v2, vz2) + corr(w2*uz2, u2) + corr(w2*vz2, v2))

    err_hor = np.max(np.abs(if2(TK_hor_k) - (divV_q - T_div_r)))
    err_vert = np.max(np.abs(if2(TK_vert_k) - (-T_vert_r)))
    err_tot = np.max(np.abs(if2(TK_k) - (divV_q - T_div_r - T_vert_r)))
    naive_rel = np.max(np.abs(if2(TK_k) - divV_q)) / np.sqrt(np.mean(if2(TK_k)**2))

    # APE Theorem 1 check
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

    # Proposition 1: Exact Catalytic Doppler S_3 Law (horizontally non-divergent u_R advecting divergent u_W, b_W)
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

    # Continuous Hankel inversion verification on axisymmetric Gaussian test functions:
    # Let S_3(r) = -2 r exp(-r^2/2) => (1/(4r)) d/dr(r S_3) = (r^2/2 - 1) exp(-r^2/2)
    # 2D FT of (r^2/2 - 1) exp(-r^2/2) is -(K^2/4) exp(-K^2/2) / (2 pi) => Pi_{S3}(K) = -int_{|k|<=K} = +(K^4/8) exp(-K^2/2) ?
    # Let's check exact integral: - (K^2/4) int_0^inf (-2 r e^{-r^2/2}) J_2(K r) dr = (K^2/2) * K^2/2 * ...
    # Use exact identity int_0^inf r^{n+1} e^{-a r^2} J_n(K r) dr = K^n / (2 a)^{n+1} exp(-K^2/(4a))!
    # Wait: S_3(r) = -2 r^3 e^{-r^2/2} => (1/4r) d/dr(r S_3) = (-2 r^2 + r^4/2) e^{-r^2/2}.
    # Check directly: -int_0^K k dk int_0^inf r dr J_0(k r) [ (1/4r) d/dr(r S_3) ] == -(K^2/4) int_0^inf S_3(r) J_2(K r) dr!
    K_t = 1.7
    S3_fn = lambda r: -2.0 * (r**3) * np.exp(-0.5 * r**2)
    divS3_q = lambda r: 0.25 * (-8.0 * r**2 + 2.0 * r**4) * np.exp(-0.5 * r**2) # exact (1/4r) d/dr(r S3)
    Tdiv_fn = lambda r: (r**2) * np.exp(-0.5 * r**2) # vanishes at r=0!
    lhs_S3, _ = quad(lambda r: -K_t * divS3_q(r) * jv(1, K_t * r), 0, np.inf)
    rhs_S3, _ = quad(lambda r: -0.25 * (K_t**2) * S3_fn(r) * jv(2, K_t * r), 0, np.inf)
    # Exact check of T_div term: int_{|k|<=K} T_div_hat dk = K int_0^inf T_div(r) J_1(K r) dr
    # With T_div(r) = r^2 e^{-r^2/2}: 2D FT is T_hat(k) = (1/(2pi)) int_0^inf r^3 e^{-r^2/2} J_0(k r) dr = (1/(2pi))(2 - k^2) e^{-k^2/2}
    # Integral int_0^K 2 pi k T_hat(k) dk = int_0^K k(2 - k^2) e^{-k^2/2} dk = K^2 e^{-K^2/2}!
    lhs_div = (K_t**2) * np.exp(-0.5 * K_t**2)
    rhs_div, _ = quad(lambda r: K_t * Tdiv_fn(r) * jv(1, K_t * r), 0, np.inf)
    err_hankel_S3 = abs(lhs_S3 - rhs_S3)
    err_hankel_div = abs(lhs_div - rhs_div)

    print(f"  sum(TK_hor)={np.sum(TK_hor_k):.2e}, sum(TK_vert)={np.sum(TK_vert_k):.2e}, err_AugierLindborg={err_AL:.2e}")
    print(f"  Theorem 1 KE: err_hor={err_hor:.2e}, err_vert={err_vert:.2e}, err_tot={err_tot:.2e}, err_div_alg={err_div_alg:.2e} (naive 2D rel err={naive_rel:.2f})")
    print(f"  Theorem 1 APE: err_A={err_A:.2e}")
    print(f"  Proposition 1 (Catalytic Doppler S_3): err_K={err_dop_K:.2e}, err_P={err_dop_P:.2e}")
    print(f"  Continuous Hankel Inversion: err_S3={err_hankel_S3:.2e}, err_div={err_hankel_div:.2e}")

    assert abs(np.sum(TK_hor_k)) < 1e-16 and abs(np.sum(TK_vert_k)) < 1e-16
    assert err_AL < 1e-15 and err_div_alg < 1e-15
    assert err_hor < 1e-15 and err_vert < 1e-15 and err_tot < 1e-15 and err_A < 1e-15
    assert naive_rel > 1.0
    assert err_dop_K < 1e-14 and err_dop_P < 1e-14
    assert err_hankel_S3 < 1e-12 and err_hankel_div < 1e-12
    print("  [PASS] Suite 1 passed!\n", flush=True)


# =============================================================================
# SUITE 2: Theorem 2 (Non-Hydrostatic BCF14) & 3D Boussinesq Conservation
# =============================================================================
def run_suite_2():
    print("=== SUITE 2: Theorem 2 (Non-Hydrostatic BCF14) & 3D Boussinesq Conservation ===")
    sim = Boussinesq3D(Nx=32, Ny=32, Nz=16, f0=1.0, N0=100.0, nu_h=0.0, nu_z=0.0, workers=2)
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

    # 1. Exact normal-mode orthonormality (round-trip & Parseval)
    q1, q2, q3 = sim.modes_to_ch(G0, Wp0, Wm0)
    G_rt, Wp_rt, Wm_rt = sim.ch_to_modes(q1, q2, q3)
    norm_modes = max(np.max(np.abs(G0)), np.max(np.abs(Wp0)), np.max(np.abs(Wm0)))
    rt_err = max(np.max(np.abs(G_rt - G0)), np.max(np.abs(Wp_rt - Wp0)), np.max(np.abs(Wm_rt - Wm0))) / norm_modes
    E_ch = float(0.5 * np.sum(sim.w_rfft * (np.abs(q1)**2 + np.abs(q2)**2 + np.abs(q3)**2)))
    parseval_err = abs(E_ch - E0)

    # 2. Exact non-hydrostatic BCF14 identity E_D,W - E_R,W == E_P,W - E_w,W on pure W+ wave branch
    zero = np.zeros_like(G0)
    uWk, vWk, wWk, bWk = sim.modes_to_uvwb_k(zero, Wp0, zero)
    mask_kh = sim.KH > 0
    zeta_W = 1j * (sim.KX * vWk - sim.KY * uWk)
    q_W = 1j * sim.KZ * sim.f0 * bWk + (sim.N0**2) * zeta_W
    pv_err = float(np.max(np.abs(q_W * mask_kh))) / float(np.max(np.abs((sim.N0**2)*zeta_W)))
    # Mode-by-mode check for kh > 0:
    p1W, p2W, p3W = sim.modes_to_ch(zero, Wp0, zero)
    eRW = 0.5 * np.abs(p1W)**2 * mask_kh
    eDW = 0.5 * (np.abs(p2W*sim.e2x)**2 + np.abs(p2W*sim.e2y)**2) * mask_kh
    ewW = 0.5 * np.abs(wWk)**2 * mask_kh
    ePW = 0.5 * np.abs(p3W)**2 * mask_kh
    bcf_err = float(np.max(np.abs((eDW - eRW) - (ePW - ewW)))) / float(np.max(ePW))

    # 3. Instantaneous nonlinear dE/dt == 0 and 4-way triad conservation
    n1, n2, n3 = sim.nonlinear_ch(q1, q2, q3)
    dEdt_nl = float(np.sum(sim.w_rfft * np.real(np.conj(q1)*n1 + np.conj(q2)*n2 + np.conj(q3)*n3)))
    _, _, triad_sums = sim.triad_fluxes(G0, Wp0, Wm0)

    # 4. 5th-order IFRK4 inviscid energy convergence at N/f = 100
    dEs = []
    for dt in (0.008, 0.004, 0.002, 0.001):
        G, Wp, Wm = G0.copy(), Wp0.copy(), Wm0.copy()
        for _ in range(int(round(0.04 / dt))):
            G, Wp, Wm = sim.step_ifrk4(G, Wp, Wm, dt)
        _, _, E1 = sim.total_energies(G, Wp, Wm)
        dEs.append(abs(E1 - E0) / E0)
    ratios = [dEs[i] / dEs[i+1] for i in range(len(dEs)-1)]

    print(f"  Normal-mode round-trip err={rt_err:.2e}, Parseval err={parseval_err:.2e}")
    print(f"  Theorem 2 non-hydrostatic IGW: rel PV err={pv_err:.2e}, rel |(ED-ER)-(EP-Ew)|={bcf_err:.2e}")
    print(f"  Instantaneous nonlinear dE/dt={dEdt_nl:.2e}")
    print(f"  4-way triad conservation sums: GGG={triad_sums['GGG']:.2e}, GGW={triad_sums['GGW']:.2e}, GWW={triad_sums['GWW']:.2e}, WWW={triad_sums['WWW']:.2e}, GWW_adv={triad_sums['GWW_adv']:.2e}, shear+back={triad_sums['GWW_shear']+triad_sums['GWW_back']:.2e}")
    print(f"  IFRK4 inviscid dE/E (dt=8,4,2,1e-3, N/f=100): {[f'{x:.2e}' for x in dEs]}, ratios={[f'{r:.1f}x' for r in ratios]}")

    assert rt_err < 1e-14 and parseval_err < 1e-15
    assert pv_err < 1e-13 and bcf_err < 1e-13
    assert abs(dEdt_nl) < 1e-15
    for k in ('GGG', 'GGW', 'GWW', 'WWW', 'GWW_adv'):
        assert abs(triad_sums[k]) < 1e-15
    assert abs(triad_sums['GWW_shear'] + triad_sums['GWW_back']) < 1e-15
    assert dEs[-1] < 5e-6 and all(r > 12.0 for r in ratios)
    print("  [PASS] Suite 2 passed!\n", flush=True)


# =============================================================================
# SUITE 3: Theorem 3 (Stratospheric Bessel-I2 / Kummer-1F1 Transport & UTLS Table)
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
    print("=== SUITE 3: Theorem 3 (Stratospheric Bessel-I2 / Kummer-1F1 Transport & UTLS Table) ===")
    # 1. Exact analytical PDE residual via Bessel recurrence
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

    # 2. Exact flux-deposition law vs quadrature
    max_dep_err = 0.0
    for tau in (0.01, 0.05, 0.2, 1.0, 5.0):
        val, _ = quad(lambda ss: G_bessel_exact(1.0/ss, k0, tau)/(ss**2), 0.0, np.inf, limit=200)
        xx = 1.0 / (4.0 * tau * k0**2)
        exact_surv = 1.0 - (1.0 + xx)*np.exp(-xx)
        max_dep_err = max(max_dep_err, abs(val - exact_surv))

    # 3. Exact Kummer 1F1 broadband convolution vs quadrature
    max_kum_err = 0.0
    for p in (1.0, 5.0/3.0, 2.0, 3.0):
        for xi in (0.2, 0.5, 1.0, 2.0, 5.0):
            tau = 0.1; k = 1.0 / (2.0 * np.sqrt(tau) * xi)
            val, _ = quad(lambda ss0: G_bessel_exact(k, 1.0/ss0, tau)*(ss0**(p - 1.0)), 0.0, np.inf, limit=300)
            max_kum_err = max(max_kum_err, abs(val / (k**(-(p+1))) - R_powerlaw_exact(xi, p)))
    err_p2_eigen = float(np.max(np.abs(R_powerlaw_exact(np.linspace(0.1, 10.0, 40), p=2.0) - 1.0)))

    # 4. Direct Crank-Nicolson PDE O(ds^2) convergence + Green packet match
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

    # 5. Zero-parameter UTLS table
    f = 1e-4; N_LS = 0.02; H_jet = 4000.0; H_rho = 7000.0
    _, Qh2_10, Cgh2_10 = exact_ksv_diffusivity(2.0, 10.0, f=f, N=N_LS)
    _, Qh2_15, Cgh2_15 = exact_ksv_diffusivity(2.0, 15.0, f=f, N=N_LS)
    lam_sc_2_10 = (2*np.pi * 2.0 * np.sqrt((Qh2_10/Cgh2_10)*(H_jet/2.0))) / 1e3
    lam_sc_2_15 = (2*np.pi * 2.0 * np.sqrt((Qh2_15/Cgh2_15)*(H_jet/2.0))) / 1e3
    lam_dop_2_10 = (2*np.pi * 10.0 / (2.0 * f)) / 1e3
    lam_dop_2_15 = (2*np.pi * 15.0 / (2.0 * f)) / 1e3
    H_G_300 = (f / (N_LS * (2*np.pi / 300e3))) / 1e3
    amp_LS_3km = (16.0/9.0) * np.exp(3000.0 / H_rho)

    print(f"  Bessel-I2 PDE analytic residual = {pde_err:.2e}")
    print(f"  Exact flux-deposition quadrature err = {max_dep_err:.2e}")
    print(f"  Exact Kummer 1F1 quadrature err = {max_kum_err:.2e}, p=2 eigenstate err = {err_p2_eigen:.2e}")
    print(f"  CN PDE O(ds^2) convergence (Ns=601,1201,2401): {[f'{e:.3e}' for e in cn_errs]}, ratios={[f'{r:.2f}x' for r in cn_ratios]}")
    print(f"  CN PDE vs Bessel-I2 Green packet: rel_err = {err_green_cn:.2e}")
    print(f"  Zero-param UTLS (w=2f): lam_Dop={lam_dop_2_10:.1f}-{lam_dop_2_15:.1f} km, lam_scatt={lam_sc_2_10:.1f}-{lam_sc_2_15:.1f} km, H_G(300km)={H_G_300:.2f} km, LS +3km amp={amp_LS_3km:.2f}x")

    assert pde_err < 1e-13 and max_dep_err < 1e-11 and max_kum_err < 1e-10 and err_p2_eigen < 1e-14
    assert all(3.8 < r < 4.2 for r in cn_ratios) and err_green_cn < 1e-4
    assert 270.0 < lam_sc_2_10 < 285.0 and 405.0 < lam_sc_2_15 < 425.0
    assert 310.0 < lam_dop_2_10 < 320.0 and 465.0 < lam_dop_2_15 < 475.0
    print("  [PASS] Suite 3 passed!\n", flush=True)


# =============================================================================
# SUITE 4: Direct 3D Pseudospectral Rotating Stratified Boussinesq PDE Runs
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
    p1, p2, p3 = sim.uvwb_k_to_ch(sim.fft(u), sim.fft(v), sim.fft(w), sim.fft(b))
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

def _fit_slope(ks, E, k1, k2):
    m = (ks >= k1) & (ks <= k2) & (E > 0)
    return float(np.polyfit(np.log(ks[m]), np.log(E[m]), 1)[0])

def _run_3d_regime(name, eps_G, eps_W, alpha_hypo, k_hypo, nu0, dt, n_spin, n_avg,
                   kh_G, kz_G, kh_W, w_W, U_init, seed=42):
    Nx, Nz = 48, 32
    f0, N0 = 1.0, 32.0
    kmax = (Nx - 1) // 3   # 15 -> 3*15 = 45 < 48 (zero cubic aliasing!)
    kzmax = (Nz - 1) // 3  # 10 -> 3*10 = 30 < 32
    sim = Boussinesq3D(Nx=Nx, Ny=Nx, Nz=Nz, f0=f0, N0=N0,
                       nu_h=nu0/(kmax**8), nu_z=nu0/(kzmax**8), p_visc=4,
                       alpha_hypo=alpha_hypo, k_hypo=k_hypo, workers=1)
    rng = np.random.default_rng(seed)
    mask_G = _band_mask(sim, kh_G[0], kh_G[1], kz_min=kz_G[0], kz_max=kz_G[1])
    mask_W = _band_mask(sim, kh_W[0], kh_W[1], w_min=w_W[0], w_max=w_W[1])

    u0 = rng.standard_normal((Nx, Nx, Nz)); v0 = rng.standard_normal((Nx, Nx, Nz))
    w0 = rng.standard_normal((Nx, Nx, Nz)); b0 = rng.standard_normal((Nx, Nx, Nz))
    p1, p2, p3 = sim.uvwb_k_to_ch(sim.fft(u0), sim.fft(v0), sim.fft(w0), sim.fft(b0))
    G, Wp, Wm = sim.ch_to_modes(p1, p2, p3)
    k0_s = 0.5 * (kh_G[0] + kh_G[1])
    G *= np.where(sim.K_qg > 0, (sim.K_qg/k0_s)**2 / (1.0 + (sim.K_qg/k0_s)**2)**2.25, 0.0) * sim.dealias
    uk, vk, _, _ = sim.modes_to_uvwb_k(G, np.zeros_like(G), np.zeros_like(G))
    G *= U_init / max(np.sqrt(np.sum(sim.w_rfft * (np.abs(uk)**2 + np.abs(vk)**2))), 1e-12)
    Wp *= 0.0; Wm *= 0.0

    spec_acc = None; Pi_acc = None; khm_acc = None; n_samp = 0
    Ro_list = []; EG_list = []; EW_list = []
    sample_every = 25
    t0 = time.time()
    for step in range(1, n_spin + n_avg + 1):
        f1 = _rand_forcing(sim, rng, mask_G, eps_G, dt, 'G')
        f2 = _rand_forcing(sim, rng, mask_W, eps_W, dt, 'W')
        G, Wp, Wm = sim.step_ifrk2(G, Wp, Wm, dt, force_modes=(f1[0]+f2[0], f1[1]+f2[1], f1[2]+f2[2]))
        if step > n_spin and (step - n_spin) % sample_every == 0:
            EG, EW, _ = sim.total_energies(G, Wp, Wm)
            u, v, _, _ = sim.modes_to_phys(G, Wp, Wm)
            Ro_list.append(k0_s * np.sqrt(np.mean(u**2 + v**2)) / f0)
            EG_list.append(EG); EW_list.append(EW)
            ks, sp = sim.horizontal_spectra(G, Wp, Wm)
            _, Pi_tot, sums = sim.triad_fluxes(G, Wp, Wm)
            for k_c in ('GGG', 'GGW', 'GWW', 'WWW', 'GWW_adv'):
                assert abs(sums[k_c]) < 1e-14
            khm = sim.fixed_z_khm_and_s3(G, Wp, Wm, iz_list=range(0, Nz, 4))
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
            n_samp += 1

    for k in spec_acc: spec_acc[k] /= n_samp
    for k in Pi_acc: Pi_acc[k] /= n_samp
    for k in khm_acc:
        if isinstance(khm_acc[k], np.ndarray) and k not in ('rs', 'ks'):
            khm_acc[k] /= n_samp

    im = (ks >= 5) & (ks <= 9)
    sG = _fit_slope(ks, spec_acc['EG'], 5, 10)
    sW = _fit_slope(ks, spec_acc['EW'], 5, 10)
    sD = _fit_slope(ks, spec_acc['ED'], 5, 10)
    sR = _fit_slope(ks, spec_acc['ER'], 5, 10)
    R_meso = float(np.mean(spec_acc['ED'][im] / spec_acc['ER'][im]))
    EV_bcf = spec_acc['ER'] - spec_acc['ED'] + spec_acc['EP'] - spec_acc['Ew']
    bcf_rat = float(np.mean(EV_bcf[im] / spec_acc['EG'][im]))
    Pi_m = {k: float(np.mean(v[im])) for k, v in Pi_acc.items()}
    Pi_K_m = float(np.mean(khm_acc['Pi_K'][im]))
    Pi_S3_m = float(np.mean(khm_acc['Pi_S3'][im]))
    dPi_div_m = float(np.mean(khm_acc['dPi_div'][im]))
    dPi_vert_m = float(np.mean(khm_acc['dPi_vert'][im]))
    r1 = khm_acc['rs'][1]
    s3_tot = float(khm_acc['S3_tot'][1] / r1)
    s3_ggg = float(khm_acc['S3_GGG'][1] / r1)
    s3_gww = float(khm_acc['S3_GWW'][1] / r1)
    s3_gww_dop = float(khm_acc['S3_GWW_dop'][1] / r1)
    s3_www = float(khm_acc['S3_WWW'][1] / r1)

    elapsed_r = time.time() - t0
    msg = (
        f"  [{name}] ({elapsed_r:.1f}s) Ro={np.mean(Ro_list):.3f}, EW/EG={np.mean(EW_list)/np.mean(EG_list):.3f} | slopes[5,10]: EG={sG:.2f}, EW={sW:.2f}, ED={sD:.2f} | R={R_meso:.3f}, BCF/EG={bcf_rat:.3f}\n"
        f"       Triads: GGG={Pi_m['GGG']:+.2e}, GGW={Pi_m['GGW']:+.2e}, GWW={Pi_m['GWW']:+.2e} (adv={Pi_m['GWW_adv']:+.2e}), WWW={Pi_m['WWW']:+.2e}\n"
        f"       Thm1 (err={khm_acc['max_thm1_err']:.2e}): Pi_K={Pi_K_m:+.2e} = Pi_S3({Pi_S3_m:+.2e}) + dPi_div({dPi_div_m:+.2e}) + dPi_vert({dPi_vert_m:+.2e}) | Pi_S3/Pi_K={Pi_S3_m/Pi_K_m:.2f}\n"
        f"       S3/r: tot={s3_tot:+.2e}, GGG={s3_ggg:+.2e}, GWW={s3_gww:+.2e} (dop={s3_gww_dop:+.2e}), WWW={s3_www:+.2e}"
    )
    return {
        'msg': msg,
        'Ro': float(np.mean(Ro_list)), 'EW_EG': float(np.mean(EW_list)/np.mean(EG_list)),
        'sG': sG, 'sW': sW, 'sD': sD, 'sR': sR, 'R_meso': R_meso, 'bcf_rat': bcf_rat,
        'Pi_m': Pi_m, 'Pi_K': Pi_K_m, 'Pi_S3': Pi_S3_m, 'dPi_div': dPi_div_m, 'dPi_vert': dPi_vert_m,
        'thm1_err': khm_acc['max_thm1_err'],
        's3_tot': s3_tot, 's3_ggg': s3_ggg, 's3_gww': s3_gww, 's3_gww_dop': s3_gww_dop, 's3_www': s3_www,
    }

def _run_3d_regime_star(kwargs):
    return _run_3d_regime(**kwargs)

def run_suite_4():
    print("=== SUITE 4: Direct 3D Rotating Stratified Boussinesq PDE Simulations (48x48x32, N/f=32) ===", flush=True)
    cfgs = [
        # 4A: UTLS low-to-moderate Ro catalytic regime
        dict(name='4A-Catalytic', eps_G=1.2e-4, eps_W=3.5e-5, alpha_hypo=0.10, k_hypo=2.0,
             nu0=0.45, dt=0.04, n_spin=600, n_avg=200,
             kh_G=(2.0, 3.5), kz_G=(1.2, 3.5), kh_W=(3.0, 4.8), w_W=(1.6, 2.5), U_init=0.065, seed=42),
        # 4B: Finite-Ro UTLS Doppler-transition regime
        dict(name='4B-FiniteRo', eps_G=1.5e-3, eps_W=4.0e-4, alpha_hypo=0.25, k_hypo=1.8,
             nu0=0.90, dt=0.02, n_spin=500, n_avg=200,
             kh_G=(1.8, 3.2), kz_G=(1.0, 3.0), kh_W=(2.8, 4.5), w_W=(1.4, 2.4), U_init=0.10, seed=43),
        # 4C: Pure large-scale G-only forcing (ZERO wave forcing!) -> spontaneous imbalance + stratified turbulence
        dict(name='4C-PureG', eps_G=8.0e-3, eps_W=0.0, alpha_hypo=0.35, k_hypo=1.8,
             nu0=1.80, dt=0.012, n_spin=550, n_avg=200,
             kh_G=(1.8, 3.2), kz_G=(1.0, 3.0), kh_W=(2.8, 4.5), w_W=(1.4, 2.4), U_init=0.18, seed=44),
    ]
    n_workers = min(len(cfgs), os.cpu_count() or 1)
    if n_workers > 1:
        with ProcessPoolExecutor(max_workers=n_workers) as ex:
            rA, rB, rC = list(ex.map(_run_3d_regime_star, cfgs))
    else:
        rA, rB, rC = [_run_3d_regime_star(c) for c in cfgs]

    for r in (rA, rB, rC):
        print(r['msg'], flush=True)

    assert rA['thm1_err'] < 1e-15
    assert rA['sG'] < -3.0 and rA['sW'] > rA['sG'] + 1.0 and -2.6 < rA['sD'] < -1.7
    assert rA['Pi_m']['GWW'] > 0 and rA['Pi_m']['GWW'] > 4.0 * abs(rA['Pi_m']['WWW'])
    assert rA['Pi_m']['GWW_adv'] / rA['Pi_m']['GWW'] > 0.75
    assert rA['s3_tot'] < 0 and rA['s3_gww'] < 0 and rA['s3_gww_dop'] < 0 and rA['s3_ggg'] > 0
    assert rA['dPi_div'] < 0 and rA['dPi_vert'] < 0 and rA['Pi_S3'] > 2.0 * rA['Pi_K']
    assert 0.90 < rA['bcf_rat'] < 1.10

    assert rB['thm1_err'] < 1e-15
    assert rB['sG'] < -2.8 and -2.5 < rB['sW'] < -1.5 and rB['sW'] > rB['sG'] + 0.9
    Pi_tot_B = rB['Pi_m']['GGG'] + rB['Pi_m']['GGW'] + rB['Pi_m']['GWW'] + rB['Pi_m']['WWW']
    assert rB['Pi_m']['GWW'] / Pi_tot_B > 0.50 and rB['Pi_m']['GWW'] > 1.5 * rB['Pi_m']['WWW']
    assert rB['dPi_div'] < 0 and rB['dPi_vert'] < 0 and 1.4 < rB['Pi_S3'] / rB['Pi_K'] < 2.8
    assert rB['s3_tot'] < 0 and rB['s3_gww'] < 0 and rB['s3_gww_dop'] < 0 and rB['s3_ggg'] > 0

    assert rC['thm1_err'] < 1e-15
    assert rC['EW_EG'] > 0.20  # strong spontaneous wave generation with ZERO wave forcing!
    assert rC['sW'] > rC['sG'] + 0.6 and -2.2 < rC['sD'] < -1.2 and 0.4 < rC['R_meso'] < 1.1
    Pi_tot_C = rC['Pi_m']['GGG'] + rC['Pi_m']['GGW'] + rC['Pi_m']['GWW'] + rC['Pi_m']['WWW']
    assert rC['Pi_m']['GGG'] < 0 and rC['Pi_m']['GWW'] / Pi_tot_C > 0.45
    assert rC['dPi_div'] < 0 and rC['dPi_vert'] > 0  # sign flip of vertical-shear transfer!
    assert rC['Pi_S3'] / rC['Pi_K'] < rB['Pi_S3'] / rB['Pi_K'] < rA['Pi_S3'] / rA['Pi_K']
    assert rC['s3_tot'] < 0 and rC['s3_gww'] < 0 and rC['s3_gww_dop'] < 0 and rC['s3_ggg'] > 0
    print("  [PASS] Suite 4 passed!\n", flush=True)


# =============================================================================
# SUITE 5: Direct 3D Variable-N(z) Tropopause Boussinesq PDE (48x48x36)
# =============================================================================
def run_suite_5():
    print("=== SUITE 5: Direct 3D Variable-N(z) Tropopause Boussinesq PDE (48x48x36, N_LS/N_UT=2) ===")
    t0 = time.time()
    Nx, Nz = 48, 36
    f0 = 1.0; N_UT = 16.0; N_LS = 32.0
    N0 = np.sqrt(0.5*(N_UT**2 + N_LS**2))
    Lx = 2*np.pi; Lz = 2.0 * Lx * (f0 / N_UT)
    kmax = (Nx - 1) // 3
    kz_cut_s = ((Nz - 1) // 3) * (2*np.pi / Lz) * (f0 / N0)

    sim = Boussinesq3D(Nx=Nx, Ny=Nx, Nz=Nz, f0=f0, N0=N0, Lx=Lx, Ly=Lx, Lz=Lz,
                       nu_h=0.8/(kmax**8), nu_z=0.8/(kz_cut_s**8), p_visc=4,
                       alpha_hypo=0.15, k_hypo=1.8, workers=1)
    rng = np.random.default_rng(77)
    z_frac = np.arange(Nz) / float(Nz); dz = Lz / Nz
    S_strat = np.clip(0.5 * (np.tanh((z_frac - 0.50)/0.038) - np.tanh((z_frac - 0.93)/0.03)), 0.0, 1.0)
    N_z = N_UT + (N_LS - N_UT) * S_strat; N2_z = N_z**2
    extra_N2 = (N2_z - N0**2)[None, None, :]

    sponge_bot = 0.5 * (1.0 - np.tanh((z_frac - 0.09)/0.03))
    sponge_top = 0.5 * (1.0 + np.tanh((z_frac - 0.87)/0.03))
    gamma_z = (2.0 * np.clip(sponge_bot + sponge_top, 0.0, 1.0))[None, None, :]
    W_trop = np.where(z_frac >= 0.48, 0.0, np.clip(0.5*(np.tanh((z_frac - 0.18)/0.03) - np.tanh((z_frac - 0.42)/0.03)), 0.0, 1.0))

    KX2, KY2 = np.meshgrid(sim.kx, sim.ky, indexing='ij')
    KH2 = np.sqrt(KX2**2 + KY2**2)
    inv_kh2 = np.where(KH2 > 0, 1.0/np.where(KH2 > 0, KH2, 1.0), 0.0)
    mask_syn = (KH2 >= 1.8) & (KH2 <= 3.3); mask_wav = (KH2 >= 2.8) & (KH2 <= 5.5)

    dt = 0.018; n_spin = 400; n_avg = 150; sample_every = 25
    amp_rot = 0.22; amp_div = 0.055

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

    G = np.zeros(sim.KX.shape, dtype=complex); Wp = np.zeros_like(G); Wm = np.zeros_like(G)
    kmax_h = sim.kmax_int; ks = np.arange(1, kmax_h + 1)
    kbins = np.rint(KH2 * (Lx / (2*np.pi))).astype(int)
    ER_kz = np.zeros((kmax_h, Nz)); ED_kz = np.zeros((kmax_h, Nz)); EP_kz = np.zeros((kmax_h, Nz))
    PiK_kz = np.zeros((kmax_h, Nz)); Fp_kz = np.zeros((kmax_h, Nz)); dFp_conv_kz = np.zeros((kmax_h, Nz))
    iz_UT = [int(0.25*Nz), int(0.30*Nz), int(0.36*Nz)]
    iz_LS = [int(0.61*Nz), int(0.69*Nz), int(0.75*Nz)]
    thm1_err_UT = 0.0; thm1_err_LS = 0.0
    PiK_UT_khm = 0.0; PiS3_UT_khm = 0.0; n_samp = 0

    for step in range(1, n_spin + n_avg + 1):
        fx_s, fy_s = make_forcing()
        def extra_f(u, v, w, b):
            return (fx_s - gamma_z*u, fy_s - gamma_z*v, -gamma_z*w, -gamma_z*b)
        G, Wp, Wm = sim.step_ifrk4(G, Wp, Wm, dt, extra_N2_phys=extra_N2, extra_force_phys=extra_f)

        if step > n_spin and (step - n_spin) % sample_every == 0:
            uk3, vk3, wk3, bk3 = sim.modes_to_uvwb_k(G, Wp, Wm)
            u = sim.ifft(uk3); v = sim.ifft(vk3); w = sim.ifft(wk3); b = sim.ifft(bk3)
            p = sim.ifft(diagnose_pressure_k(u, v, w, b))
            uz = sim.ifft(1j*sim.KZ*uk3); vz = sim.ifft(1j*sim.KZ*vk3)
            ux = sim.ifft(1j*sim.KX*uk3); uy = sim.ifft(1j*sim.KY*uk3)
            vx = sim.ifft(1j*sim.KX*vk3); vy = sim.ifft(1j*sim.KY*vk3)
            d3 = ux + vy

            def f2_all(arr): return fft2(arr, axes=(0,1)) / (Nx * Nx)
            uk_z = f2_all(u); vk_z = f2_all(v); wk_z = f2_all(w); bk_z = f2_all(b); pk_z = f2_all(p)
            uzk_z = f2_all(uz); vzk_z = f2_all(vz)

            zeta_k = 1j*(KX2[:,:,None]*vk_z - KY2[:,:,None]*uk_z)
            div_k  = 1j*(KX2[:,:,None]*uk_z + KY2[:,:,None]*vk_z)
            inv2 = inv_kh2[:,:,None]**2
            eR_all = 0.5 * (np.abs(zeta_k)**2) * inv2
            eD_all = 0.5 * (np.abs(div_k)**2) * inv2
            eP_all = 0.5 * (np.abs(bk_z)**2) / N2_z[None, None, :]

            TK_all = (-np.real(np.conj(uk_z)*f2_all(u*ux + v*uy + 0.5*d3*u)
                               + np.conj(vk_z)*f2_all(u*vx + v*vy + 0.5*d3*v))
                      + 0.5*np.real(np.conj(uzk_z)*f2_all(w*u) + np.conj(vzk_z)*f2_all(w*v)
                                    - np.conj(uk_z)*f2_all(w*uz) - np.conj(vk_z)*f2_all(w*vz)))
            Fp_all = np.real(np.conj(wk_z) * pk_z)

            TK_sh = np.zeros((kmax_h + 2, Nz)); Fp_sh = np.zeros((kmax_h, Nz))
            for k in range(0, kmax_h + 2):
                m = (kbins == k)
                TK_sh[k] = np.sum(TK_all[m], axis=0)
                if 1 <= k <= kmax_h:
                    idx = k - 1
                    ER_kz[idx] += np.sum(eR_all[m], axis=0)
                    ED_kz[idx] += np.sum(eD_all[m], axis=0)
                    EP_kz[idx] += np.sum(eP_all[m], axis=0)
                    Fp_sh[idx]  = np.sum(Fp_all[m], axis=0)
                    Fp_kz[idx] += Fp_sh[idx]
            for idx in range(kmax_h):
                PiK_kz[idx] += np.sum(TK_sh[idx+1:], axis=0)
            dFp_conv_kz += -(np.roll(Fp_sh, -1, axis=1) - np.roll(Fp_sh, 1, axis=1)) / (2.0 * dz)

            khm_U = sim.fixed_z_khm_and_s3(G, Wp, Wm, iz_list=iz_UT)
            khm_L = sim.fixed_z_khm_and_s3(G, Wp, Wm, iz_list=iz_LS)
            thm1_err_UT = max(thm1_err_UT, khm_U['max_thm1_err'])
            thm1_err_LS = max(thm1_err_LS, khm_L['max_thm1_err'])
            im_k = (khm_U['ks'] >= 5) & (khm_U['ks'] <= 10)
            PiK_UT_khm += float(np.mean(khm_U['Pi_K'][im_k]))
            PiS3_UT_khm += float(np.mean(khm_U['Pi_S3'][im_k]))
            n_samp += 1

    for arr in (ER_kz, ED_kz, EP_kz, PiK_kz, Fp_kz, dFp_conv_kz):
        arr /= n_samp
    PiK_UT_khm /= n_samp; PiS3_UT_khm /= n_samp

    slabs = {
        'UT': np.where((z_frac >= 0.24) & (z_frac <= 0.40))[0],
        'TP': np.where((z_frac >= 0.47) & (z_frac <= 0.56))[0],
        'LS': np.where((z_frac >= 0.60) & (z_frac <= 0.78))[0],
    }
    im = (ks >= 5) & (ks <= 10)
    res = {}
    for name, idx_z in slabs.items():
        ER_s = np.mean(ER_kz[:, idx_z], axis=1)
        ED_s = np.mean(ED_kz[:, idx_z], axis=1)
        EP_s = np.mean(EP_kz[:, idx_z], axis=1)
        PiK_s = np.mean(PiK_kz[:, idx_z], axis=1)
        Fp_s  = np.mean(Fp_kz[:, idx_z], axis=1)
        dFp_s = np.mean(dFp_conv_kz[:, idx_z], axis=1)
        R_m = float(np.mean(ED_s[im] / np.maximum(ER_s[im], 1e-30)))
        G_m = float(np.mean(EP_s[im] / np.maximum(ER_s[im] + ED_s[im], 1e-30)))
        Pi_in = float(PiK_s[4]); VFC = float(np.sum(dFp_s[ks >= 5])); Fp_t = float(np.sum(Fp_s[ks >= 5]))
        res[name] = (R_m, G_m, Pi_in, Fp_t, VFC)
        print(f"  [{name}] R_meso=ED/ER={R_m:.3f}, EP/EK={G_m:.3f} | Pi_K(k=5)={Pi_in:+.2e}, F_p_up={Fp_t:+.2e}, VFC=-dFp/dz={VFC:+.2e}", flush=True)

    print(f"  Runtime={time.time()-t0:.1f}s | Thm1 err: UT={thm1_err_UT:.2e}, LS={thm1_err_LS:.2e} | UT Pi_S3/Pi_K={PiS3_UT_khm/PiK_UT_khm:.2f}")
    assert thm1_err_UT < 1e-15 and thm1_err_LS < 1e-15
    # Verify exact UT-to-LS regime flips (Morfa & Stephan 2025; Callies et al. 2016)
    R_UT, G_UT, Pi_UT, Fp_UT, VFC_UT = res['UT']
    R_TP, G_TP, Pi_TP, Fp_TP, VFC_TP = res['TP']
    R_LS, G_LS, Pi_LS, Fp_LS, VFC_LS = res['LS']
    assert R_UT < 1.0 and R_LS > 3.0 and (R_LS / R_UT) > 5.0
    assert abs(G_LS - (R_LS - 1.0)/(R_LS + 1.0)) < 0.12  # linear IGW polarization check in LS!
    assert Pi_UT > 0 and VFC_UT < 0                      # UT: downscale horizontal cascade + vertical export!
    assert Fp_TP > 0 and Fp_LS > 0 and VFC_LS > 0        # LS: positive upward IGW flux & positive convergence!
    assert VFC_LS > 10.0 * abs(Pi_LS)                    # LS energized predominantly by VFC, not horizontal cascade!
    assert PiS3_UT_khm / PiK_UT_khm > 1.2
    print("  [PASS] Suite 5 passed!\n", flush=True)


if __name__ == '__main__':
    t_start = time.time()
    run_suite_1()
    run_suite_2()
    run_suite_3()
    run_suite_4()
    run_suite_5()
    total_s = time.time() - t_start
    print(f"ALL 5 VERIFICATION SUITES PASSED SUCCESSFULLY IN {total_s:.2f} s (< 300 s limit)!")
    assert total_s < 300.0
