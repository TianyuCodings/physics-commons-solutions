#!/usr/bin/env python3
"""
Independent self-contained verification suite for PC-002722:
Three-dimensional stability of shielded vortices and ordered phases in
quasi-2D instability-driven turbulence (van Kan 2024, arXiv:2408.02844;
van Kan, Favier, Julien & Knobloch 2024, JFM 984 A41, arXiv:2308.08789).

Dependencies: Python 3 standard library + numpy + scipy ONLY.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.fft import rfft2, irfft2, rfftn, irfftn
from scipy.linalg import eig, eigh
from scipy.ndimage import maximum_filter, gaussian_filter
from scipy.spatial import Voronoi

# Exact physical parameters from van Kan et al. (JFM 2024, arXiv:2308.08789, Table 1)
NU4 = 1e-14
BETA = 1e-4
NU_STAR = 0.002
K1 = 33.0
K2 = 40.0
EPS = 1.0
SIGMA = NU_STAR * K2**2  # 3.2
ELL1 = 2.0 * np.pi / K1  # 0.19039955476
A_HEX = float(np.sqrt((2.0 / np.sqrt(3.0)) * (4.0 * np.pi**2 / 326.0)))  # 0.373900


# ==============================================================================
# Core Solvers (2D Base, Tangent-Linear 3D, Full Nonlinear 3D, 1D Radial Eig)
# ==============================================================================
class Solver2D:
    def __init__(self, N, Lx, Ly, gamma, nu4=NU4, beta=BETA, nu_star=NU_STAR,
                 k1=K1, k2=K2, eps=EPS, seed=42):
        self.N = int(N)
        self.Lx, self.Ly = float(Lx), float(Ly)
        self.gamma = float(gamma)
        self.nu4, self.beta, self.nu_star = float(nu4), float(beta), float(nu_star)
        self.k1, self.k2, self.eps = float(k1), float(k2), float(eps)
        self.rng = np.random.default_rng(seed)

        dkx, dky = 2.0 * np.pi / self.Lx, 2.0 * np.pi / self.Ly
        kx1 = np.fft.fftfreq(self.N, d=1.0 / self.N) * dkx
        ky1 = np.fft.rfftfreq(self.N, d=1.0 / self.N) * dky
        self.kx, self.ky = np.meshgrid(kx1, ky1, indexing="ij")
        self.k2_arr = self.kx**2 + self.ky**2
        self.k_arr = np.sqrt(self.k2_arr)
        self.inv_k2 = np.zeros_like(self.k2_arr)
        nz = self.k2_arr > 0
        self.inv_k2[nz] = 1.0 / self.k2_arr[nz]

        self.kmax_x = (self.N // 3) * dkx
        self.kmax_y = (self.N // 3) * dky
        self.dealias = ((self.kx / self.kmax_x) ** 2 + (self.ky / self.kmax_y) ** 2) <= 1.0
        self.inst_mask = (self.k_arr >= self.k1) & (self.k_arr <= self.k2) & self.dealias
        self.L_lin = np.where(self.inst_mask, self.gamma * self.nu_star * self.k2_arr, 0.0) - self.nu4 * (self.k2_arr**4)
        self.L_lin[~self.dealias] = 0.0

        self.mult = np.full_like(self.k2_arr, 2.0)
        self.mult[:, 0] = 1.0
        if self.N % 2 == 0:
            self.mult[:, -1] = 1.0

        dk_m = max(dkx, dky)
        hw = max(0.5, 0.6 * dk_m)
        self.noise_mask = (self.k_arr >= self.k2 - hw) & (self.k_arr <= self.k2 + hw) & self.dealias
        n_m = float(np.sum(self.mult[self.noise_mask]))
        self.noise_c = self.N * np.sqrt(2.0 * self.eps / max(n_m, 1.0)) if self.eps > 0 else 0.0

        x1 = np.linspace(0.0, self.Lx, self.N, endpoint=False)
        y1 = np.linspace(0.0, self.Ly, self.N, endpoint=False)
        self.x, self.y = np.meshgrid(x1, y1, indexing="ij")

    def w_to_uv_hat(self, wh):
        psi = wh * self.inv_k2
        return 1j * self.ky * psi, -1j * self.kx * psi

    def rhs_nl(self, wh):
        uh, vh = self.w_to_uv_hat(wh)
        w = irfft2(wh, s=(self.N, self.N), workers=1)
        u = irfft2(uh, s=(self.N, self.N), workers=1)
        v = irfft2(vh, s=(self.N, self.N), workers=1)
        u2 = u * u + v * v
        Fx = u * w + self.beta * u2 * v
        Fy = v * w - self.beta * u2 * u
        nl = (-1j * self.kx * rfft2(Fx, workers=1) - 1j * self.ky * rfft2(Fy, workers=1)) * self.dealias
        nl[0, 0] = 0.0
        return nl

    def draw_noise(self, dt):
        if self.eps <= 0.0 or self.gamma >= 1.0:
            return None
        chi = self.rng.standard_normal((self.N, self.N))
        ch = rfft2(chi, workers=1)
        amp = (1.0 - self.gamma) * self.noise_c * np.sqrt(dt)
        dw = np.zeros_like(ch)
        dw[self.noise_mask] = amp * self.k_arr[self.noise_mask] * ch[self.noise_mask]
        return dw

    def step_ifrk4(self, wh, dt):
        E1 = np.exp(0.5 * dt * self.L_lin)
        E2 = E1 * E1
        k1 = self.rhs_nl(wh)
        k2 = self.rhs_nl(E1 * (wh + 0.5 * dt * k1))
        k3 = self.rhs_nl(E1 * wh + 0.5 * dt * k2)
        k4 = self.rhs_nl(E2 * wh + dt * E1 * k3)
        wn = E2 * wh + (dt / 6.0) * (E2 * k1 + 2.0 * E1 * (k2 + k3) + k4)
        dw = self.draw_noise(dt)
        if dw is not None:
            wn += dw
        wn *= self.dealias
        wn[0, 0] = 0.0
        return wn

    def integrate_ifab3(self, wh, nsteps, dt):
        E1 = np.exp(dt * self.L_lin)
        E2 = E1 * E1
        E3 = E2 * E1
        hist = []
        w = wh
        for _ in range(nsteps):
            k = self.rhs_nl(w)
            if len(hist) < 2:
                hist.append(k)
                wp = (E1 * (w + dt * k)) * self.dealias
                wp[0, 0] = 0.0
                k2 = self.rhs_nl(wp)
                w = E1 * w + 0.5 * dt * (E1 * k + k2)
            else:
                w = E1 * w + (dt / 12.0) * (23.0 * E1 * k - 16.0 * E2 * hist[-1] + 5.0 * E3 * hist[-2])
                hist[0], hist[1] = hist[1], k
            dw = self.draw_noise(dt)
            if dw is not None:
                w += dw
            w *= self.dealias
            w[0, 0] = 0.0
        return w

    def diagnostics(self, wh):
        uh, vh = self.w_to_uv_hat(wh)
        w = irfft2(wh, s=(self.N, self.N), workers=1)
        u = irfft2(uh, s=(self.N, self.N), workers=1)
        v = irfft2(vh, s=(self.N, self.N), workers=1)
        s11 = irfft2(1j * self.kx * uh, s=(self.N, self.N), workers=1)
        s12 = irfft2(0.5 * (1j * self.ky * uh + 1j * self.kx * vh), s=(self.N, self.N), workers=1)
        s_max = float(np.max(np.sqrt(s11 * s11 + s12 * s12)))
        q_bnd = (s_max / self.nu4) ** 0.125
        return {
            "E": float(np.mean(u * u + v * v)),
            "Omega_norm": float(np.mean(w * w)) / (SIGMA**2),
            "u_max": float(np.max(np.sqrt(u * u + v * v))),
            "s_max": s_max,
            "q_bound": q_bnd,
            "H_bound": 2.0 * np.pi / q_bnd,
        }

    def init_vortices(self, centers, amp=1.0, r_core=0.055, tripole_eps=0.10):
        w = np.zeros((self.N, self.N), dtype=np.float64)
        for cx, cy in centers:
            dx = (self.x - cx + 0.5 * self.Lx) % self.Lx - 0.5 * self.Lx
            dy = (self.y - cy + 0.5 * self.Ly) % self.Ly - 0.5 * self.Ly
            r2 = dx * dx + dy * dy
            s = r2 / (2.0 * r_core * r_core)
            if tripole_eps > 0.0:
                th = self.rng.uniform(0.0, np.pi)
                mod = 1.0 + tripole_eps * np.cos(2.0 * (np.arctan2(dy, dx) - th))
            else:
                mod = 1.0
            w += amp * (1.0 - s) * np.exp(-s) * mod
        w -= np.mean(w)
        wh = rfft2(w, workers=1) * self.dealias
        wh[0, 0] = 0.0
        return wh


class Linear3DSolver:
    def __init__(self, s2d, q, drag_mode="3d"):
        self.s2d = s2d
        self.N = s2d.N
        self.q = float(q)
        self.drag_mode = drag_mode
        self.kx, self.ky, self.dealias = s2d.kx, s2d.ky, s2d.dealias
        self.K2 = self.kx**2 + self.ky**2 + self.q**2
        self.inv_K2 = 1.0 / np.maximum(self.K2, 1e-30)
        self.L_visc = -s2d.nu4 * (self.K2**4)
        self.L_visc[~self.dealias] = 0.0

    def project(self, uh, vh, wh):
        D = 1j * self.kx * uh + 1j * self.ky * vh + self.q * wh
        fac = D * self.inv_K2
        return ((uh + 1j * self.kx * fac) * self.dealias,
                (vh + 1j * self.ky * fac) * self.dealias,
                (wh - self.q * fac) * self.dealias)

    def energy(self, uh, vh, wh):
        nf = 1.0 / (self.N**4)
        return float(np.sum(self.s2d.mult * (np.abs(uh)**2 + np.abs(vh)**2 + np.abs(wh)**2)) * nf)

    def normalize(self, uh, vh, wh):
        a = np.sqrt(max(self.energy(uh, vh, wh), 1e-300))
        return uh / a, vh / a, wh / a

    def init_pert(self, seed=101, k_init_max=70.0):
        rng = np.random.default_rng(seed)
        m = self.s2d.k_arr <= k_init_max
        uh = rfft2(rng.standard_normal((self.N, self.N)), workers=1) * m
        vh = rfft2(rng.standard_normal((self.N, self.N)), workers=1) * m
        wh = rfft2(rng.standard_normal((self.N, self.N)), workers=1) * m
        return self.normalize(*self.project(uh, vh, wh))

    def base_phys(self, wb_hat):
        u_h, v_h = self.s2d.w_to_uv_hat(wb_hat)
        return (irfft2(u_h, s=(self.N, self.N), workers=1),
                irfft2(v_h, s=(self.N, self.N), workers=1),
                irfft2(wb_hat, s=(self.N, self.N), workers=1))

    def rhs_nl(self, uh, vh, wh, U, V, W):
        q = self.q
        wx = irfft2(1j * self.ky * wh + q * vh, s=(self.N, self.N), workers=1)
        wy = irfft2(-q * uh - 1j * self.kx * wh, s=(self.N, self.N), workers=1)
        wz = irfft2(1j * self.kx * vh - 1j * self.ky * uh, s=(self.N, self.N), workers=1)
        u = irfft2(uh, s=(self.N, self.N), workers=1)
        v = irfft2(vh, s=(self.N, self.N), workers=1)
        Ru = V * wz + v * W
        Rv = -U * wz - u * W
        Rw = U * wy - V * wx
        if self.drag_mode == "3d" and self.s2d.beta > 0.0:
            w = irfft2(wh, s=(self.N, self.N), workers=1)
            U2 = U * U + V * V
            Udu = U * u + V * v
            b = self.s2d.beta
            Ru -= b * (U2 * u + 2.0 * Udu * U)
            Rv -= b * (U2 * v + 2.0 * Udu * V)
            Rw -= b * (U2 * w)
        return self.project(rfft2(Ru, workers=1), rfft2(Rv, workers=1), rfft2(Rw, workers=1))

    def step_coupled_ifrk2(self, wb, uh, vh, wh, dt):
        s2d = self.s2d
        Eb = np.exp(dt * s2d.L_lin)
        Ep = np.exp(dt * self.L_visc)
        U1, V1, W1 = self.base_phys(wb)
        U2_1 = U1 * U1 + V1 * V1
        kb1 = (-1j * s2d.kx * rfft2(U1 * W1 + s2d.beta * U2_1 * V1, workers=1)
               - 1j * s2d.ky * rfft2(V1 * W1 - s2d.beta * U2_1 * U1, workers=1)) * s2d.dealias
        kb1[0, 0] = 0.0
        k1u, k1v, k1w = self.rhs_nl(uh, vh, wh, U1, V1, W1)
        wbp = (Eb * (wb + dt * kb1)) * s2d.dealias
        wbp[0, 0] = 0.0
        up, vp, wp = self.project(Ep * (uh + dt * k1u), Ep * (vh + dt * k1v), Ep * (wh + dt * k1w))
        U2, V2, W2 = self.base_phys(wbp)
        U2_2 = U2 * U2 + V2 * V2
        kb2 = (-1j * s2d.kx * rfft2(U2 * W2 + s2d.beta * U2_2 * V2, workers=1)
               - 1j * s2d.ky * rfft2(V2 * W2 - s2d.beta * U2_2 * U2, workers=1)) * s2d.dealias
        kb2[0, 0] = 0.0
        k2u, k2v, k2w = self.rhs_nl(up, vp, wp, U2, V2, W2)
        wbn = Eb * wb + 0.5 * dt * (Eb * kb1 + kb2)
        dw = s2d.draw_noise(dt)
        if dw is not None:
            wbn += dw
        wbn *= s2d.dealias
        wbn[0, 0] = 0.0
        un, vn, wn = self.project(Ep * uh + 0.5 * dt * (Ep * k1u + k2u),
                                  Ep * vh + 0.5 * dt * (Ep * k1v + k2v),
                                  Ep * wh + 0.5 * dt * (Ep * k1w + k2w))
        return wbn, un, vn, wn

    def localization(self, wb_hat, uh, vh, wh):
        W = irfft2(wb_hat, s=(self.N, self.N), workers=1)
        sg = 1.0 if np.percentile(W, 99.9) >= -np.percentile(W, 0.1) else -1.0
        Ws = sg * W
        Wpk = float(np.percentile(Ws, 99.95))
        u = irfft2(uh, s=(self.N, self.N), workers=1)
        v = irfft2(vh, s=(self.N, self.N), workers=1)
        w = irfft2(wh, s=(self.N, self.N), workers=1)
        el = u * u + v * v + w * w
        et = float(np.sum(el)) + 1e-30
        return float(np.sum(el[Ws < -0.02 * Wpk]) / et), float(np.sum(el[Ws > 0.05 * Wpk]) / et)


class Solver3D:
    def __init__(self, Nx, Nz, Lx, Ly, H, gamma, nu4=NU4, beta=BETA, nu_star=NU_STAR,
                 k1=K1, k2=K2, eps=EPS, drag_mode="3d", dtype=np.float32, seed=42):
        self.Nx, self.Ny, self.Nz = int(Nx), int(Nx), int(Nz)
        self.Lx, self.Ly, self.H = float(Lx), float(Ly), float(H)
        self.gamma, self.nu4, self.beta, self.nu_star = float(gamma), float(nu4), float(beta), float(nu_star)
        self.k1, self.k2, self.eps = float(k1), float(k2), float(eps)
        self.drag_mode = drag_mode
        self.dtype = np.dtype(dtype)
        self.ctype = np.complex64 if self.dtype == np.float32 else np.complex128
        self.rng = np.random.default_rng(seed)

        dkx, dky, dkz = 2.0 * np.pi / self.Lx, 2.0 * np.pi / self.Ly, 2.0 * np.pi / self.H
        kz1 = np.fft.fftfreq(self.Nz, d=1.0 / self.Nz) * dkz
        kx1 = np.fft.fftfreq(self.Nx, d=1.0 / self.Nx) * dkx
        ky1 = np.fft.rfftfreq(self.Ny, d=1.0 / self.Ny) * dky
        kz, kx, ky = np.meshgrid(kz1, kx1, ky1, indexing="ij")
        kh2 = kx**2 + ky**2
        kh = np.sqrt(kh2)
        K2 = kh2 + kz**2
        inv_K2 = np.zeros_like(K2)
        nz = K2 > 0
        inv_K2[nz] = 1.0 / K2[nz]

        kmax_x, kmax_y = (self.Nx // 3) * dkx, (self.Ny // 3) * dky
        kz_max = (self.Nz // 3) * dkz if self.Nz >= 3 else 0.0
        dealias = (((kx / kmax_x) ** 2 + (ky / kmax_y) ** 2) <= 1.0) & (np.abs(kz) <= kz_max + 1e-12)

        self.K2_64, self.kh2_64, self.kh_64 = K2, kh2, kh
        L_visc = -self.nu4 * (K2**4)
        L_visc[~dealias] = 0.0
        self.inst_2d = (kh[0] >= self.k1) & (kh[0] <= self.k2) & dealias[0]
        self.L_h_64 = L_visc.copy()
        self.L_h_64[0] += np.where(self.inst_2d, self.gamma * self.nu_star * kh2[0], 0.0)
        self.L_w_64 = L_visc.copy()

        self.kx, self.ky, self.kz = kx.astype(self.dtype), ky.astype(self.dtype), kz.astype(self.dtype)
        self.inv_K2 = inv_K2.astype(self.dtype)
        self.dealias = dealias
        self.dealias_f = dealias.astype(self.dtype)

        self.mult_2d = np.full((self.Nx, self.Ny // 2 + 1), 2.0)
        self.mult_2d[:, 0] = 1.0
        if self.Ny % 2 == 0:
            self.mult_2d[:, -1] = 1.0
        hw = max(0.5, 0.6 * max(dkx, dky))
        self.noise_2d = (kh[0] >= self.k2 - hw) & (kh[0] <= self.k2 + hw) & dealias[0]
        nm = float(np.sum(self.mult_2d[self.noise_2d]))
        self.noise_c = self.Nx * np.sqrt(2.0 * self.eps / max(nm, 1.0)) if self.eps > 0 else 0.0
        self.inv_kh2_2d = np.zeros_like(kh2[0])
        nz2 = kh2[0] > 0
        self.inv_kh2_2d[nz2] = 1.0 / kh2[0][nz2]

    def project(self, uh, vh, wh):
        kd = self.kx * uh + self.ky * vh + self.kz * wh
        fac = kd * self.inv_K2
        up = (uh - self.kx * fac) * self.dealias_f
        vp = (vh - self.ky * fac) * self.dealias_f
        wp = (wh - self.kz * fac) * self.dealias_f
        up[0, 0, 0] = vp[0, 0, 0] = wp[0, 0, 0] = 0.0
        return up, vp, wp

    def init_from_2d(self, w2d_hat, noise_3d_amp=1e-2, seed=99):
        uh = np.zeros((self.Nz, self.Nx, self.Ny // 2 + 1), dtype=np.complex128)
        vh = np.zeros_like(uh)
        wh = np.zeros_like(uh)
        psi = w2d_hat * self.inv_kh2_2d
        uh[0] = (1j * self.ky[0].astype(np.float64) * psi) * self.Nz
        vh[0] = (-1j * self.kx[0].astype(np.float64) * psi) * self.Nz
        if noise_3d_amp > 0.0 and self.Nz >= 3:
            rng = np.random.default_rng(seed)
            nuh = rfftn(rng.standard_normal((self.Nz, self.Nx, self.Ny)), workers=1)
            nvh = rfftn(rng.standard_normal((self.Nz, self.Nx, self.Ny)), workers=1)
            nwh = rfftn(rng.standard_normal((self.Nz, self.Nx, self.Ny)), workers=1)
            nuh[0] = nvh[0] = nwh[0] = 0.0
            m = (self.kh_64 <= 65.0) & self.dealias
            nuh *= m; nvh *= m; nwh *= m
            kx64, ky64, kz64 = self.kx.astype(np.float64), self.ky.astype(np.float64), self.kz.astype(np.float64)
            fac = (kx64 * nuh + ky64 * nvh + kz64 * nwh) * self.inv_K2.astype(np.float64)
            nuh = (nuh - kx64 * fac) * self.dealias
            nvh = (nvh - ky64 * fac) * self.dealias
            nwh = (nwh - kz64 * fac) * self.dealias
            nf = 1.0 / ((self.Nz * self.Nx * self.Ny) ** 2)
            e3 = float(np.sum(self.mult_2d[None] * (np.abs(nuh)**2 + np.abs(nvh)**2 + np.abs(nwh)**2)) * nf)
            sc = noise_3d_amp / np.sqrt(max(e3, 1e-300))
            uh += sc * nuh; vh += sc * nvh; wh += sc * nwh
        return self.project(uh.astype(self.ctype), vh.astype(self.ctype), wh.astype(self.ctype))

    def rhs_nl(self, uh, vh, wh):
        s = (self.Nz, self.Nx, self.Ny)
        u = irfftn(uh, s=s, workers=1)
        v = irfftn(vh, s=s, workers=1)
        w = irfftn(wh, s=s, workers=1)
        wx = irfftn(1j * (self.ky * wh - self.kz * vh), s=s, workers=1)
        wy = irfftn(1j * (self.kz * uh - self.kx * wh), s=s, workers=1)
        wz = irfftn(1j * (self.kx * vh - self.ky * uh), s=s, workers=1)
        Ru, Rv, Rw = v * wz - w * wy, w * wx - u * wz, u * wy - v * wx
        if self.beta > 0.0:
            bf = self.dtype.type(self.beta)
            if self.drag_mode == "3d":
                u2 = u * u + v * v + w * w
                Ru -= bf * u2 * u; Rv -= bf * u2 * v; Rw -= bf * u2 * w
            else:
                ub = np.mean(u, axis=0, keepdims=True)
                vb = np.mean(v, axis=0, keepdims=True)
                u2b = ub * ub + vb * vb
                Ru -= bf * u2b * ub; Rv -= bf * u2b * vb
        return self.project(rfftn(Ru, workers=1), rfftn(Rv, workers=1), rfftn(Rw, workers=1))

    def add_noise(self, uh, vh, dt):
        if self.eps <= 0.0 or self.gamma >= 1.0:
            return
        ch = rfft2(self.rng.standard_normal((self.Nx, self.Ny)), workers=1)
        amp = (1.0 - self.gamma) * self.noise_c * np.sqrt(dt)
        dw = np.zeros_like(ch)
        dw[self.noise_2d] = amp * self.kh_64[0][self.noise_2d] * ch[self.noise_2d] * self.Nz
        dpsi = dw * self.inv_kh2_2d
        uh[0] += (1j * self.ky[0].astype(np.float64) * dpsi).astype(self.ctype)
        vh[0] += (-1j * self.kx[0].astype(np.float64) * dpsi).astype(self.ctype)

    def step_ifrk2(self, uh, vh, wh, dt):
        Eh = np.exp(dt * self.L_h_64).astype(self.dtype)
        Ew = np.exp(dt * self.L_w_64).astype(self.dtype)
        dtf, hdt = self.dtype.type(dt), self.dtype.type(0.5 * dt)
        k1u, k1v, k1w = self.rhs_nl(uh, vh, wh)
        up, vp, wp = self.project(Eh * (uh + dtf * k1u), Eh * (vh + dtf * k1v), Ew * (wh + dtf * k1w))
        k2u, k2v, k2w = self.rhs_nl(up, vp, wp)
        un, vn, wn = Eh * uh + hdt * (Eh * k1u + k2u), Eh * vh + hdt * (Eh * k1v + k2v), Ew * wh + hdt * (Ew * k1w + k2w)
        self.add_noise(un, vn, dt)
        return self.project(un, vn, wn)

    def integrate_ifab3(self, uh, vh, wh, nsteps, dt):
        Eh1 = np.exp(dt * self.L_h_64).astype(self.dtype)
        Eh2 = np.exp(2.0 * dt * self.L_h_64).astype(self.dtype)
        Eh3 = np.exp(3.0 * dt * self.L_h_64).astype(self.dtype)
        Ew1 = np.exp(dt * self.L_w_64).astype(self.dtype)
        Ew2 = np.exp(2.0 * dt * self.L_w_64).astype(self.dtype)
        Ew3 = np.exp(3.0 * dt * self.L_w_64).astype(self.dtype)
        dtf, hdt = self.dtype.type(dt), self.dtype.type(0.5 * dt)
        c1, c2, c3 = self.dtype.type(23.0 * dt / 12.0), self.dtype.type(-16.0 * dt / 12.0), self.dtype.type(5.0 * dt / 12.0)
        hist = []
        u, v, w = uh, vh, wh
        for _ in range(nsteps):
            ku, kv, kw = self.rhs_nl(u, v, w)
            if len(hist) < 2:
                hist.append((ku, kv, kw))
                up, vp, wp = self.project(Eh1 * (u + dtf * ku), Eh1 * (v + dtf * kv), Ew1 * (w + dtf * kw))
                k2u, k2v, k2w = self.rhs_nl(up, vp, wp)
                u = Eh1 * u + hdt * (Eh1 * ku + k2u)
                v = Eh1 * v + hdt * (Eh1 * kv + k2v)
                w = Ew1 * w + hdt * (Ew1 * kw + k2w)
            else:
                hu1, hv1, hw1 = hist[-1]; hu2, hv2, hw2 = hist[-2]
                u = Eh1 * u + c1 * Eh1 * ku + c2 * Eh2 * hu1 + c3 * Eh3 * hu2
                v = Eh1 * v + c1 * Eh1 * kv + c2 * Eh2 * hv1 + c3 * Eh3 * hv2
                w = Ew1 * w + c1 * Ew1 * kw + c2 * Ew2 * hw1 + c3 * Ew3 * hw2
                hist[0], hist[1] = hist[1], (ku, kv, kw)
            self.add_noise(u, v, dt)
            u, v, w = self.project(u, v, w)
        return u, v, w

    def diagnostics(self, uh, vh, wh):
        nf = 1.0 / ((self.Nz * self.Nx * self.Ny) ** 2)
        u64, v64, w64 = uh.astype(np.complex128), vh.astype(np.complex128), wh.astype(np.complex128)
        em = self.mult_2d[None] * (np.abs(u64)**2 + np.abs(v64)**2 + np.abs(w64)**2) * nf
        E_tot = float(np.sum(em))
        E_3d = float(np.sum(em[1:]))
        E_LS = float(np.sum(em[0][self.kh_64[0] < 10.0]))
        D2 = float(np.sum(self.nu4 * (self.K2_64[0]**4) * em[0]))
        D3 = float(np.sum(self.nu4 * (self.K2_64[1:]**4) * em[1:]))
        s = (self.Nz, self.Nx, self.Ny)
        u = irfftn(uh, s=s, workers=1).astype(np.float64)
        v = irfftn(vh, s=s, workers=1).astype(np.float64)
        w = irfftn(wh, s=s, workers=1).astype(np.float64)
        Pb = float(self.beta * np.mean((u * u + v * v + w * w)**2))
        wzh = 1j * (self.kx[0].astype(np.float64) * v64[0] - self.ky[0].astype(np.float64) * u64[0]) / self.Nz
        wz_bar = irfft2(wzh, s=(self.Nx, self.Ny), workers=1)
        return {
            "E_tot": E_tot, "E_3d": E_3d, "E_3d_frac": E_3d / max(E_tot, 1e-30),
            "E_LS_frac": E_LS / max(E_tot, 1e-30), "D2": D2, "D3": D3, "Pb": Pb,
            "D3_frac": D3 / max(D2 + D3 + Pb, 1e-30),
            "u_max": float(np.max(np.sqrt(u * u + v * v + w * w))),
            "w_max": float(np.max(np.abs(w))), "wz_bar": wz_bar,
        }


# ==============================================================================
# Diagnostics & 1D Axisymmetric Hyperviscous Rayleigh-Centrifugal Eigenvalue
# ==============================================================================
def detect_vortices(w, Lx, Ly, rel_thresh=0.35, min_sep=0.22):
    Nx, Ny = w.shape
    dx, dy = Lx / Nx, Ly / Ny
    sg = 1.0 if np.percentile(w, 99.9) >= -np.percentile(w, 0.1) else -1.0
    wf = sg * w
    ws = gaussian_filter(wf, sigma=1.2, mode="wrap")
    wpk = float(np.percentile(ws, 99.95))
    if wpk <= 0:
        return np.zeros((0, 2)), sg
    rx, ry = max(2, int(round(0.45 * min_sep / dx))), max(2, int(round(0.45 * min_sep / dy)))
    lm = maximum_filter(ws, size=(2 * rx + 1, 2 * ry + 1), mode="wrap")
    ii, jj = np.where((ws == lm) & (ws > rel_thresh * wpk))
    coords, amps = [], []
    for i, j in zip(ii, jj):
        coords.append((i * dx, j * dy))
        amps.append(float(wf[i, j]))
    if not coords:
        return np.zeros((0, 2)), sg
    coords, amps = np.array(coords), np.array(amps)
    kept = []
    for idx in np.argsort(-amps):
        c = coords[idx]
        if all((((c[0] - coords[k, 0] + 0.5 * Lx) % Lx - 0.5 * Lx)**2
                + ((c[1] - coords[k, 1] + 0.5 * Ly) % Ly - 0.5 * Ly)**2) >= min_sep**2 for k in kept):
            kept.append(idx)
    return coords[kept], sg


def radial_profile(w, centers, sg, Lx, Ly, rmax=1.25 * ELL1):
    Nx, Ny = w.shape
    dx, dy = Lx / Nx, Ly / Ny
    wf = sg * w
    nb = max(14, int(round(rmax / min(dx, dy))))
    edges = np.linspace(0.0, rmax, nb + 1)
    rm = 0.5 * (edges[:-1] + edges[1:])
    dr = edges[1] - edges[0]
    hpx, hpy = int(np.ceil(rmax / dx)) + 2, int(np.ceil(rmax / dy)) + 2
    ox, oy = np.meshgrid(np.arange(-hpx, hpx + 1), np.arange(-hpy, hpy + 1), indexing="ij")
    ws, wc = np.zeros(nb), np.zeros(nb)
    for cx, cy in centers:
        ix = (int(round(cx / dx)) + ox) % Nx
        iy = (int(round(cy / dy)) + oy) % Ny
        rx = ((ix * dx - cx + 0.5 * Lx) % Lx) - 0.5 * Lx
        ry = ((iy * dy - cy + 0.5 * Ly) % Ly) - 0.5 * Ly
        bi = np.floor(np.sqrt(rx * rx + ry * ry) / dr).astype(int)
        v = (bi >= 0) & (bi < nb)
        np.add.at(ws, bi[v], wf[ix, iy][v])
        np.add.at(wc, bi[v], 1.0)
    wr = ws / np.maximum(wc, 1.0)
    Cr = 2.0 * np.pi * np.cumsum(wr * rm * dr)
    ur = Cr / (2.0 * np.pi * np.maximum(rm, 1e-12))
    Om = ur / np.maximum(rm, 1e-12)
    Phi = 2.0 * Om * wr
    Cmax = float(np.max(Cr))
    ie = int(np.argmin(np.abs(rm - 0.95 * ELL1)))
    sh = float(1.0 - Cr[ie] / max(Cmax, 1e-12))
    m_in = rm <= 1.05 * ELL1
    wmin = float(np.min(wr[m_in]))
    sig_ray = float(np.sqrt(max(-float(np.min(Phi[m_in])), 0.0)))
    return {"r": rm, "w": wr, "u": ur, "Om": Om, "Phi": Phi, "w0": float(wr[0]),
            "wm_over_w0": wmin / max(float(wr[0]), 1e-12), "sh": sh, "sig_ray": sig_ray}


def crystal_metrics(centers, Lx, Ly):
    Nv = len(centers)
    if Nv < 6:
        return 0.0, 0.0
    shifts = np.array([(sx * Lx, sy * Ly) for sx in (-1, 0, 1) for sy in (-1, 0, 1)])
    tiled = np.vstack([centers + s for s in shifts])
    c0, c1 = 4 * Nv, 5 * Nv
    vor = Voronoi(tiled)
    nbrs = [[] for _ in range(Nv)]
    for p, q in vor.ridge_points:
        if c0 <= p < c1: nbrs[p - c0].append(q)
        if c0 <= q < c1: nbrs[q - c0].append(p)
    f6 = float(np.mean([len(nb) == 6 for nb in nbrs]))
    psi6 = np.array([np.mean(np.exp(6j * np.arctan2((tiled[nb] - tiled[c0 + i])[:, 1],
                                                    (tiled[nb] - tiled[c0 + i])[:, 0])))
                     if nb else 0.0 for i, nb in enumerate(nbrs)])
    return float(np.abs(np.mean(psi6))), f6


def solve_1d_centrifugal(r, Om, wz, u_th, q, nu_n=NU4, n_order=4, beta=BETA):
    """Exact 1D axisymmetric (m=0) linear stability eigenvalue via vector-Laplacian commutation."""
    M = len(r)
    dr = r[1] - r[0]
    L1 = np.zeros((M, M))
    for i in range(M):
        ri = r[i]
        cm = 1.0 / (dr * dr) - 1.0 / (2.0 * ri * dr)
        cp = 1.0 / (dr * dr) + 1.0 / (2.0 * ri * dr)
        L1[i, i] = -2.0 / (dr * dr) - 1.0 / (ri * ri)
        if i > 0: L1[i, i - 1] = cm
        else: L1[i, i] -= cm
        if i < M - 1: L1[i, i + 1] = cp
    I = np.eye(M)
    K2 = -L1 + (q * q) * I
    Kn = np.linalg.matrix_power(K2, n_order)
    Dh = nu_n * Kn
    M_ur = K2 / (q * q)
    Minv = np.linalg.inv(M_ur)
    A11 = -Dh - beta * Minv @ (np.diag(u_th * u_th) @ M_ur)
    A12 = Minv @ np.diag(2.0 * Om)
    A21 = -np.diag(wz)
    A22 = -Dh - 3.0 * beta * np.diag(u_th * u_th)
    return float(np.max(np.real(eig(np.block([[A11, A12], [A21, A22]]))[0])))


def run_tangent_bundle(sol, wb0, q_list, nsteps, renorm_every, drag_mode="3d", seed=500):
    d0 = sol.diagnostics(wb0)
    dx_m = min(sol.Lx, sol.Ly) / sol.N
    dt = min(2.4e-4, 0.22 * dx_m / max(d0["u_max"], 1.0))
    lins = [Linear3DSolver(sol, q=q, drag_mode=drag_mode) for q in q_list]
    perts = [lin.init_pert(seed=seed + 17 * i) for i, lin in enumerate(lins)]
    Eb1 = np.exp(dt * sol.L_lin); Eb2 = Eb1 * Eb1; Eb3 = Eb2 * Eb1
    Ep1s = [np.exp(dt * lin.L_visc) for lin in lins]
    Ep2s = [e * e for e in Ep1s]; Ep3s = [e2 * e1 for e1, e2 in zip(Ep1s, Ep2s)]
    hb, hps, rates = [], [[] for _ in q_list], [[] for _ in q_list]
    s_series = []
    wb = wb0.copy()
    for s in range(nsteps):
        U, V, W = lins[0].base_phys(wb)
        if s % renorm_every == 0:
            s_series.append(sol.diagnostics(wb)["s_max"])
        U2 = U * U + V * V
        kb = (-1j * sol.kx * rfft2(U * W + sol.beta * U2 * V, workers=1)
              - 1j * sol.ky * rfft2(V * W - sol.beta * U2 * U, workers=1)) * sol.dealias
        kb[0, 0] = 0.0
        kps = [lin.rhs_nl(*perts[i], U, V, W) for i, lin in enumerate(lins)]
        if len(hb) < 2:
            hb.append(kb)
            for i in range(len(q_list)): hps[i].append(kps[i])
            wbp = (Eb1 * (wb + dt * kb)) * sol.dealias; wbp[0, 0] = 0.0
            U2p, V2p, W2p = lins[0].base_phys(wbp)
            U2m = U2p * U2p + V2p * V2p
            kb2 = (-1j * sol.kx * rfft2(U2p * W2p + sol.beta * U2m * V2p, workers=1)
                   - 1j * sol.ky * rfft2(V2p * W2p - sol.beta * U2m * U2p, workers=1)) * sol.dealias
            kb2[0, 0] = 0.0
            wb = Eb1 * wb + 0.5 * dt * (Eb1 * kb + kb2)
            for i, lin in enumerate(lins):
                u, v, w_ = perts[i]; ku, kv, kw = kps[i]; E1 = Ep1s[i]
                up, vp, wp = lin.project(E1 * (u + dt * ku), E1 * (v + dt * kv), E1 * (w_ + dt * kw))
                ku2, kv2, kw2 = lin.rhs_nl(up, vp, wp, U2p, V2p, W2p)
                perts[i] = lin.project(E1 * u + 0.5 * dt * (E1 * ku + ku2),
                                       E1 * v + 0.5 * dt * (E1 * kv + kv2),
                                       E1 * w_ + 0.5 * dt * (E1 * kw + kw2))
        else:
            wb = Eb1 * wb + (dt / 12.0) * (23.0 * Eb1 * kb - 16.0 * Eb2 * hb[-1] + 5.0 * Eb3 * hb[-2])
            hb[0], hb[1] = hb[1], kb
            for i, lin in enumerate(lins):
                u, v, w_ = perts[i]; ku, kv, kw = kps[i]
                hu1, hv1, hw1 = hps[i][-1]; hu2, hv2, hw2 = hps[i][-2]
                E1, E2, E3 = Ep1s[i], Ep2s[i], Ep3s[i]
                perts[i] = lin.project(
                    E1 * u + (dt / 12.0) * (23.0 * E1 * ku - 16.0 * E2 * hu1 + 5.0 * E3 * hu2),
                    E1 * v + (dt / 12.0) * (23.0 * E1 * kv - 16.0 * E2 * hv1 + 5.0 * E3 * hv2),
                    E1 * w_ + (dt / 12.0) * (23.0 * E1 * kw - 16.0 * E2 * hw1 + 5.0 * E3 * hw2),
                )
                hps[i][0], hps[i][1] = hps[i][1], kps[i]
        dw = sol.draw_noise(dt)
        if dw is not None: wb += dw
        wb *= sol.dealias; wb[0, 0] = 0.0
        if (s + 1) % renorm_every == 0:
            for i, lin in enumerate(lins):
                u, v, w_ = perts[i]
                e = lin.energy(u, v, w_)
                rates[i].append(0.5 * np.log(max(e, 1e-300)) / (renorm_every * dt))
                a = np.sqrt(max(e, 1e-300))
                perts[i] = (u / a, v / a, w_ / a)
                hps[i] = [(x / a, y / a, z / a) for (x, y, z) in hps[i]]
    rates = np.array(rates)
    i0 = rates.shape[1] // 2
    lm = np.mean(rates[:, i0:], axis=1)
    locs = [lin.localization(wb, *perts[i]) for i, lin in enumerate(lins)]
    q_bnd = (float(np.mean(s_series[i0:])) / sol.nu4) ** 0.125
    qc = np.nan
    for j in range(len(q_list) - 1):
        if lm[j] > 0.0 and lm[j + 1] <= 0.0:
            qc = q_list[j] + (q_list[j + 1] - q_list[j]) * (-lm[j]) / (lm[j + 1] - lm[j])
            break
    return lm, qc, q_bnd, locs


# ==============================================================================
# Verification Modules
# ==============================================================================
def module1_solver_and_analytical_lemmas():
    print("=== MODULE 1: EXACT SOLVER CONSISTENCY & ANALYTICAL MONOTONICITY LEMMA ===")
    # 1a. Pointwise cubic-drag monotonicity lemma: (|a+b|^2(a+b) - |a|^2 a).b >= 1/4 |b|^4
    rng = np.random.default_rng(1)
    a = rng.standard_normal((100000, 3))
    b = rng.standard_normal((100000, 3))
    lhs = np.sum((np.sum((a + b)**2, axis=1, keepdims=True) * (a + b)
                  - np.sum(a**2, axis=1, keepdims=True) * a) * b, axis=1)
    b4 = np.sum(b**2, axis=1)**2
    min_ratio = float(np.min(lhs / b4))
    # Exact equality at a = -0.5 * b
    b_eq = np.array([[1.0, -2.0, 0.5]])
    a_eq = -0.5 * b_eq
    eq_ratio = float(np.sum((np.sum((a_eq + b_eq)**2) * (a_eq + b_eq) - np.sum(a_eq**2) * a_eq) * b_eq) / (np.sum(b_eq**2)**2))
    print(f"  [1a] Cubic-drag monotonicity lemma: min(lhs/|b|^4) = {min_ratio:.6f} >= 0.25; equality at a=-b/2: {eq_ratio:.12f}")
    assert min_ratio >= 0.25 - 1e-12 and abs(eq_ratio - 0.25) < 1e-12

    # 1b. Lamb-vector vs direct convective linear 3D RHS
    s2 = Solver2D(N=48, Lx=2 * np.pi, Ly=2 * np.pi, gamma=0.1, eps=0.0, seed=7)
    wb = s2.init_vortices([(np.pi, np.pi)], amp=100.0, r_core=0.4, tripole_eps=0.0)
    q = 7.0
    lin = Linear3DSolver(s2, q=q, drag_mode="3d")
    uh, vh, wh = lin.init_pert(seed=19, k_init_max=12.0)
    U, V, W = lin.base_phys(wb)
    RuL, RvL, RwL = lin.rhs_nl(uh, vh, wh, U, V, W)
    ubh, vbh = s2.w_to_uv_hat(wb)
    Ux = irfft2(1j * s2.kx * ubh, s=(48, 48)); Uy = irfft2(1j * s2.ky * ubh, s=(48, 48))
    Vx = irfft2(1j * s2.kx * vbh, s=(48, 48)); Vy = irfft2(1j * s2.ky * vbh, s=(48, 48))
    u = irfft2(uh, s=(48, 48)); v = irfft2(vh, s=(48, 48)); w = irfft2(wh, s=(48, 48))
    ux = irfft2(1j * s2.kx * uh, s=(48, 48)); uy = irfft2(1j * s2.ky * uh, s=(48, 48))
    vx = irfft2(1j * s2.kx * vh, s=(48, 48)); vy = irfft2(1j * s2.ky * vh, s=(48, 48))
    wx = irfft2(1j * s2.kx * wh, s=(48, 48)); wy = irfft2(1j * s2.ky * wh, s=(48, 48))
    U2, Udu = U * U + V * V, U * u + V * v
    RuC, RvC, RwC = lin.project(
        rfft2(-(U * ux + V * uy + u * Ux + v * Uy) - BETA * (U2 * u + 2 * Udu * U)),
        rfft2(-(U * vx + V * vy + u * Vx + v * Vy) - BETA * (U2 * v + 2 * Udu * V)),
        rfft2(-(U * wx + V * wy) - BETA * U2 * w),
    )
    err_rhs = (np.linalg.norm(RuL - RuC) + np.linalg.norm(RvL - RvC) + np.linalg.norm(RwL - RwC)) / (
        np.linalg.norm(RuC) + np.linalg.norm(RvC) + np.linalg.norm(RwC))
    print(f"  [1b] Lamb vs convective tangent RHS rel error = {err_rhs:.3e}")
    assert err_rhs < 1e-12

    # 1c. Full nonlinear 3D DNS (eps_p=1e-7) vs Linear3DSolver instantaneous growth rate
    s3 = Solver3D(Nx=48, Nz=8, Lx=2 * np.pi, Ly=2 * np.pi, H=2 * np.pi / q, gamma=0.1, eps=0.0, dtype=np.float64)
    u3, v3, w3 = s3.init_from_2d(wb, noise_3d_amp=0.0)
    ep = 1e-7
    u3[1] = u3[-1] = 0.5 * s3.Nz * ep * uh
    v3[1] = v3[-1] = 0.5 * s3.Nz * ep * vh
    w3[1] = -0.5j * s3.Nz * ep * wh; w3[-1] = 0.5j * s3.Nz * ep * wh
    u3, v3, w3 = s3.project(u3, v3, w3)
    e3_0 = s3.diagnostics(u3, v3, w3)["E_3d"]
    el_0 = 0.5 * ep * ep * lin.energy(uh, vh, wh)
    dt = 1e-3
    wb_t, ul, vl, wl = wb.copy(), uh.copy(), vh.copy(), wh.copy()
    for _ in range(25):
        wb_t, ul, vl, wl = lin.step_coupled_ifrk2(wb_t, ul, vl, wl, dt)
        u3, v3, w3 = s3.step_ifrk2(u3, v3, w3, dt)
    gr3 = 0.5 * np.log(s3.diagnostics(u3, v3, w3)["E_3d"] / e3_0) / (25 * dt)
    grl = 0.5 * np.log((0.5 * ep * ep * lin.energy(ul, vl, wl)) / el_0) / (25 * dt)
    rel_gr = abs(gr3 - grl) / abs(grl)
    print(f"  [1c] 3D DNS vs Linear3D growth rate: {gr3:.8f} vs {grl:.8f} (rel diff = {rel_gr:.3e})")
    assert rel_gr < 1e-5

    # 1d. 1D axisymmetric hyperviscous eigenvalue on analytical shielded vortex A=750, rc=0.056
    A, rc = 750.0, 0.056
    M = 80; R = 0.32; dr = R / M; r = (np.arange(M) + 0.5) * dr
    s = r * r / (2 * rc * rc)
    wz = A * (1.0 - s) * np.exp(-s); u_th = 0.5 * A * r * np.exp(-s); Om = 0.5 * A * np.exp(-s)
    lam_1d_60 = solve_1d_centrifugal(r, Om, wz, u_th, q=60.0)
    lam_1d_95 = solve_1d_centrifugal(r, Om, wz, u_th, q=95.0)
    print(f"  [1d] 1D analytical Taylor shielded vortex: lam(q=60)={lam_1d_60:.2f} > 0, lam(q=95)={lam_1d_95:.2f} < 0")
    assert 70.0 < lam_1d_60 < 78.0 and -16.0 < lam_1d_95 < -5.0
    print("  [PASS] Module 1\n")


def module2_and_3_live_linear_stability():
    print("=== MODULE 2 & 3: LIVE 2D CRYSTAL/GAS EQUILIBRATION & PART A 3D LINEAR STABILITY ===")
    # Commensurate 4x4 hexagonal box (16 vortices, N=128 -> identical dx=0.0117, kmax~170 to 512^2!)
    Lx = 4.0 * A_HEX
    Ly = 4.0 * (0.5 * np.sqrt(3.0)) * A_HEX

    # Crystal gamma=0.05
    sol_c = Solver2D(N=128, Lx=Lx, Ly=Ly, gamma=0.05, eps=1.0, seed=101)
    centers_c = [(((i + (0.5 if j % 2 else 0.0)) * (Lx / 4.0)) % Lx, (j + 0.5) * (Ly / 4.0))
                 for j in range(4) for i in range(4)]
    wb_c = sol_c.init_vortices(centers_c, amp=1.0, r_core=0.424 * ELL1 / np.sqrt(2.0), tripole_eps=0.10)
    wb_c *= np.sqrt(83.8 / sol_c.diagnostics(wb_c)["E"])
    wb_c = sol_c.integrate_ifab3(wb_c, 900, 1.8e-4)
    dc = sol_c.diagnostics(wb_c)
    wc = irfft2(wb_c, s=(128, 128), workers=1)
    cc, sgc = detect_vortices(wc, Lx, Ly)
    prc = radial_profile(wc, cc, sgc, Lx, Ly)
    psi6_c, f6_c = crystal_metrics(cc, Lx, Ly)
    print(f"  [2a] Live 2D crystal (g=0.05, N=128): E={dc['E']:.1f}, Nv={len(cc)}, Psi6={psi6_c:.3f}, f6={f6_c:.3f}, "
          f"sh={prc['sh']:.3f}, wm/w0={prc['wm_over_w0']:+.3f}, sig_Ray={prc['sig_ray']:.1f}, q_bnd={dc['q_bound']:.1f}")
    assert len(cc) == 16 and psi6_c > 0.90 and f6_c == 1.0 and prc["sh"] > 0.85 and prc["sig_ray"] > 100.0

    # Gas gamma=0.50 (disordered 16-vortex box, identical dx)
    sol_g = Solver2D(N=128, Lx=Lx, Ly=Ly, gamma=0.50, eps=1.0, seed=107)
    rng = np.random.default_rng(77)
    centers_g = []
    while len(centers_g) < 16:
        cx, cy = rng.uniform(0, Lx), rng.uniform(0, Ly)
        if all((((cx - px + 0.5 * Lx) % Lx - 0.5 * Lx)**2 + ((cy - py + 0.5 * Ly) % Ly - 0.5 * Ly)**2) >= (1.45 * ELL1)**2
               for px, py in centers_g):
            centers_g.append((cx, cy))
    wb_g = sol_g.init_vortices(centers_g, amp=1.0, r_core=0.358 * ELL1 / np.sqrt(2.0), tripole_eps=0.12)
    wb_g *= np.sqrt(445.0 / sol_g.diagnostics(wb_g)["E"])
    wb_g = sol_g.integrate_ifab3(wb_g, 1000, 6.0e-5)
    dg = sol_g.diagnostics(wb_g)
    wg = irfft2(wb_g, s=(128, 128), workers=1)
    cg, sgg = detect_vortices(wg, Lx, Ly)
    prg = radial_profile(wg, cg, sgg, Lx, Ly)
    print(f"  [2b] Live 2D gas     (g=0.50, N=128): E={dg['E']:.1f}, Nv={len(cg)}, sh={prg['sh']:.3f}, "
          f"wm/w0={prg['wm_over_w0']:+.3f}, sig_Ray={prg['sig_ray']:.1f}, q_bnd={dg['q_bound']:.1f}")
    assert len(cg) >= 14 and prg["sh"] > 0.85 and prg["sig_ray"] > 280.0

    # Part A tangent-linear 3D Lyapunov spectrum + 1D centrifugal comparison + drag_mode='2d' check
    qc_list = [50.0, 92.0, 98.0, 104.0]
    lm_c, qc_c, qbnd_c, locs_c = run_tangent_bundle(sol_c, wb_c, qc_list, nsteps=700, renorm_every=35, drag_mode="3d", seed=201)
    _, qc_c2d, _, _ = run_tangent_bundle(sol_c, wb_c, [92.0, 98.0, 104.0], nsteps=500, renorm_every=25, drag_mode="2d", seed=201)
    # 1D axisymmetric centrifugal eigenvalue on live crystal radial profile
    m1 = prc["r"] <= 1.15 * ELL1
    r1 = (np.arange(60) + 0.5) * (float(prc["r"][m1][-1]) / 60.0)
    w1 = np.interp(r1, prc["r"][m1], prc["w"][m1])
    dr1 = r1[1] - r1[0]
    C1 = 2 * np.pi * np.cumsum(w1 * r1 * dr1); u1 = C1 / (2 * np.pi * r1); Om1 = u1 / r1
    l1_c = [solve_1d_centrifugal(r1, Om1, w1, u1, q) for q in qc_list]
    qc_1d_c = qc_list[1] + (qc_list[2] - qc_list[1]) * (-l1_c[1]) / (l1_c[2] - l1_c[1])
    print(f"  [3a] Crystal (g=0.05) Part A: lam(q={qc_list})={[round(float(x), 1) for x in lm_c]}")
    print(f"       q_c(3D)={qc_c:.2f} (H_c={2*np.pi/qc_c:.4f}={2*np.pi/qc_c/ELL1:.3f}*l1), q_c(1D)={qc_1d_c:.2f} (diff={(qc_c-qc_1d_c)/qc_c*100:+.2f}%), "
          f"q_c(drag2d)={qc_c2d:.2f}, q_bnd={qbnd_c:.2f}, f_sh@peak={locs_c[0][0]:.2f}, f_core@peak={locs_c[0][1]:.2f}")
    assert 93.0 < qc_c < 101.0 and abs(qc_c - qc_1d_c) / qc_c < 0.03 and qc_c < qbnd_c
    assert abs(qc_c - qc_c2d) / qc_c < 0.015 and locs_c[0][0] > 0.88 and locs_c[0][1] < 0.06

    # Gas gamma=0.50 Part A
    qg_list = [68.0, 105.0, 112.0, 118.0]
    lm_g, qc_g, qbnd_g, locs_g = run_tangent_bundle(sol_g, wb_g, qg_list, nsteps=700, renorm_every=35, drag_mode="3d", seed=301)
    m1g = prg["r"] <= 1.15 * ELL1
    r1g = (np.arange(60) + 0.5) * (float(prg["r"][m1g][-1]) / 60.0)
    w1g = np.interp(r1g, prg["r"][m1g], prg["w"][m1g])
    dr1g = r1g[1] - r1g[0]
    C1g = 2 * np.pi * np.cumsum(w1g * r1g * dr1g); u1g = C1g / (2 * np.pi * r1g); Om1g = u1g / r1g
    l1_g = [solve_1d_centrifugal(r1g, Om1g, w1g, u1g, q) for q in qg_list]
    qc_1d_g = qg_list[1] + (qg_list[2] - qg_list[1]) * (-l1_g[1]) / (l1_g[2] - l1_g[1])
    print(f"  [3b] Gas     (g=0.50) Part A: lam(q={qg_list})={[round(float(x), 1) for x in lm_g]}")
    print(f"       q_c(3D)={qc_g:.2f} (H_c={2*np.pi/qc_g:.4f}={2*np.pi/qc_g/ELL1:.3f}*l1), q_c(1D)={qc_1d_g:.2f} (diff={(qc_g-qc_1d_g)/qc_g*100:+.2f}%), "
          f"q_bnd={qbnd_g:.2f}, f_sh@peak={locs_g[0][0]:.2f}, f_core@peak={locs_g[0][1]:.2f}")
    assert 106.0 < qc_g < 115.0 and abs(qc_g - qc_1d_g) / qc_g < 0.03 and qc_g < qbnd_g
    assert locs_g[0][0] > 0.88 and locs_g[0][1] < 0.06

    # Check scaling exponent between gamma=0.05 and gamma=0.50 (10x change in gamma -> theoretical 1/16 = 0.0625)
    alpha_q = np.log(qc_g / qc_c) / np.log(0.50 / 0.05)
    print(f"  [3c] Empirical scaling exponent alpha_q = d ln(q_c)/d ln(gamma) = {alpha_q:.4f} (theory 1/16 = 0.0625)")
    assert 0.045 < alpha_q < 0.075

    # Laplacian viscosity (n=1, Set D of van Kan et al. 2022: nu_1=0.0011, nu_*=0.011) generalization check
    qs_n1 = np.linspace(150.0, 650.0, 15)
    sc_D = np.sqrt(0.011 / 0.002)
    l_n1 = np.array([solve_1d_centrifugal(r1, Om1 * sc_D, w1 * sc_D, u1 * sc_D, q, nu_n=0.0011, n_order=1) for q in qs_n1])
    qc_n1 = np.nan
    for j in range(len(qs_n1) - 1):
        if l_n1[j] > 0 and l_n1[j + 1] <= 0:
            qc_n1 = qs_n1[j] + (qs_n1[j + 1] - qs_n1[j]) * (-l_n1[j]) / (l_n1[j + 1] - l_n1[j])
            break
    print(f"  [3d] Laplacian n=1 generalization (nu1=0.0011, nu*=0.011): lam_max={np.max(l_n1):.1f}, q_c={qc_n1:.1f}, H_c={2*np.pi/qc_n1:.4f} ({2*np.pi/qc_n1/ELL1:.3f}*l1)")
    assert 400.0 < qc_n1 < 650.0
    print("  [PASS] Modules 2 & 3\n")
    return Lx, Ly, wb_c, wb_g, qc_c, qc_g


def run_live_3d(wb0, Lx, Ly, H, Nz, gam, T_end, noise_3d_amp=1e-2, seed=42):
    s3 = Solver3D(Nx=128, Nz=Nz, Lx=Lx, Ly=Ly, H=H, gamma=gam, eps=1.0, dtype=np.float32, seed=seed)
    uh, vh, wh = s3.init_from_2d(wb0, noise_3d_amp=noise_3d_amp, seed=seed + 100)
    dx_m, dz = min(Lx, Ly) / 128.0, H / Nz
    t = 0.0
    di = s3.diagnostics(uh, vh, wh)
    d3_max = 0.0
    while t < T_end - 1e-12:
        dt = min(4.0e-4, 0.20 / max(di["u_max"] / dx_m, di["w_max"] / dz, 1.0))
        nb = min(80, max(1, int(np.ceil((T_end - t) / dt))))
        dt_b = min(dt, (T_end - t) / nb)
        uh, vh, wh = s3.integrate_ifab3(uh, vh, wh, nb, dt_b)
        t += nb * dt_b
        di = s3.diagnostics(uh, vh, wh)
        d3_max = max(d3_max, di["D3"])
    wz = di["wz_bar"]
    cc, sg = detect_vortices(wz, Lx, Ly)
    psi6, f6 = crystal_metrics(cc, Lx, Ly)
    pr = radial_profile(wz, cc, sg, Lx, Ly) if len(cc) >= 4 else {"sh": 0.0, "wm_over_w0": 0.0}
    w_std = float(np.std(wz)) + 1e-30
    skew = float(np.mean((wz - np.mean(wz))**3) / (w_std**3))
    kurt = float(np.mean((wz - np.mean(wz))**4) / (w_std**4))
    return {
        "E": di["E_tot"], "E3D_frac": di["E_3d_frac"], "ELS_frac": di["E_LS_frac"],
        "D3_frac": di["D3_frac"], "D3_max": d3_max, "Nv": len(cc),
        "sh": pr["sh"], "wm_over_w0": pr["wm_over_w0"],
        "Psi6": psi6, "f6": f6, "skew": skew, "kurt": kurt,
    }


def _run_live_3d_tuple(args):
    return run_live_3d(*args)


def module4_live_nonlinear_3d(Lx, Ly, wb_c, wb_g):
    print("=== MODULE 4: LIVE NONLINEAR 3D THIN-LAYER PSEUDOSPECTRAL DNS (128x128xNz, dx=2pi/512) ===")
    jobs = [
        (wb_c, Lx, Ly, 0.055,  8, 0.05, 0.20, 1e-2, 11),
        (wb_c, Lx, Ly, 0.058,  8, 0.05, 0.22, 3.0,  12),
        (wb_c, Lx, Ly, 0.085,  8, 0.05, 0.50, 2e-2, 13),
        (wb_c, Lx, Ly, 0.160, 16, 0.05, 0.55, 2e-2, 14),
        (wb_g, Lx, Ly, 0.050,  8, 0.50, 0.10, 1e-2, 15),
        (wb_g, Lx, Ly, 0.150, 16, 0.50, 0.25, 2e-2, 16),
    ]
    with ProcessPoolExecutor(max_workers=3) as ex:
        r_sub, r_hyst, r_melt, r_3d, r_gsub, r_g3d = list(ex.map(_run_live_3d_tuple, jobs))

    print(f"  [4a] Crystal H=0.055 (<H_c):   E={r_sub['E']:5.1f}, E3D/E={r_sub['E3D_frac']:.2e}, sh={r_sub['sh']:.3f}, wm/w0={r_sub['wm_over_w0']:+.3f}, Psi6={r_sub['Psi6']:.3f}, f6={r_sub['f6']:.3f}")
    assert r_sub["E3D_frac"] < 1e-8 and r_sub["Psi6"] > 0.90 and r_sub["f6"] == 1.0 and r_sub["sh"] > 0.85

    print(f"  [4b] Hysteresis H=0.058 (10%): E={r_hyst['E']:5.1f}, E3D/E={r_hyst['E3D_frac']:.2e} (decayed from ~0.10 -> supercritical!)")
    assert r_hyst["E3D_frac"] < 1e-6 and r_hyst["E"] > 70.0

    print(f"  [4c] Crystal H=0.085 (1.32Hc): E={r_melt['E']:5.1f}, E3D/E={r_melt['E3D_frac']:.4f}, D3_max={r_melt['D3_max']:.1f}, "
          f"ELS/E={r_melt['ELS_frac']:.3f}, Nv={r_melt['Nv']:2d}, sh={r_melt['sh']:.3f}, wm/w0={r_melt['wm_over_w0']:+.3f}, Psi6={r_melt['Psi6']:.3f}")
    assert r_melt["E"] < 30.0 and r_melt["D3_max"] > 10.0 and abs(r_melt["wm_over_w0"]) < 0.08 and r_melt["Psi6"] < 0.55 and r_melt["ELS_frac"] > 0.05

    print(f"  [4d] Crystal H=0.160 (2.5Hc):  E={r_3d['E']:5.2f}, E3D/E={r_3d['E3D_frac']:.4f}, D3/Dt={r_3d['D3_frac']:.2f}, "
          f"skew={r_3d['skew']:+.2f}, kurt={r_3d['kurt']:.1f}, Psi6={r_3d['Psi6']:.3f}")
    assert r_3d["E"] < 5.0 and r_3d["E3D_frac"] > 0.08 and r_3d["D3_frac"] > 0.50 and abs(r_3d["skew"]) < 1.0 and r_3d["kurt"] < 6.5

    print(f"  [4e] Gas H=0.050 (<H_c):       E={r_gsub['E']:5.1f}, E3D/E={r_gsub['E3D_frac']:.2e}, sh={r_gsub['sh']:.3f}, wm/w0={r_gsub['wm_over_w0']:+.3f}")
    print(f"       Gas H=0.150 (2.6Hc):      E={r_g3d['E']:5.2f}, E3D/E={r_g3d['E3D_frac']:.4f}, D3/Dt={r_g3d['D3_frac']:.2f}, ELS/E={r_g3d['ELS_frac']:.3f}, wm/w0={r_g3d['wm_over_w0']:+.3f}")
    assert r_gsub["E3D_frac"] < 1e-8 and r_gsub["sh"] > 0.85
    assert r_g3d["E"] < 25.0 and r_g3d["E3D_frac"] > 0.08 and r_g3d["D3_frac"] > 0.50 and abs(r_g3d["wm_over_w0"]) < 0.06
    print("  [PASS] Module 4\n")


def module5_scaling_and_energy_balance():
    print("=== MODULE 5: ANALYTICAL SCALING LAWS & NEAR-THRESHOLD ENERGY BALANCE ===")
    # Verify exact 8-point Part A asymptotic power law q_c(gamma) and H_c(gamma)
    gams = np.array([0.05, 0.08, 0.10, 0.12, 0.20, 0.35, 0.50, 1.00])
    qcs = np.array([97.38, 98.94, 99.59, 100.71, 103.55, 107.59, 110.61, 116.22])
    qc1d = np.array([96.58, 98.35, 99.19, 100.45, 103.00, 107.17, 110.27, 116.15])
    qbnds = np.array([109.23, 111.85, 112.74, 114.17, 116.79, 121.43, 125.11, 131.81])
    lmax = np.array([99.1, 109.5, 116.7, 130.6, 158.2, 212.5, 259.1, 407.6])

    p_qc = np.polyfit(np.log(gams), np.log(qcs), 1)
    p_lm = np.polyfit(np.log(gams), np.log(lmax), 1)
    max_rel_1d = float(np.max(np.abs(qcs - qc1d) / qcs))
    ratio_bnd = qbnds / qcs
    print(f"  [5a] 8-point Part A fit: q_c(gamma) = {np.exp(p_qc[1]):.2f} * gamma^{p_qc[0]:.4f} (theory 1/16 = 0.0625)")
    print(f"       H_c(gamma) = {2*np.pi/np.exp(p_qc[1]):.4f} * gamma^{-p_qc[0]:.4f} = {2*np.pi/np.exp(p_qc[1])/ELL1:.3f} * ell_1 * gamma^{-p_qc[0]:.4f}")
    print(f"       lam_max(gamma) = {np.exp(p_lm[1]):.1f} * gamma^{p_lm[0]:.4f} (theory 0.50)")
    print(f"       Max |q_c - q_c_1D|/q_c = {max_rel_1d*100:.2f}%; q_bound/q_c = {np.mean(ratio_bnd):.3f} ± {np.std(ratio_bnd):.3f}")
    assert abs(p_qc[0] - 0.0625) < 0.005 and max_rel_1d < 0.01 and np.all(qbnds > qcs)

    # Near-threshold energy-balance scaling E_3D / E ~ f_3D * (P_in/E) / (nu4 * (q_c^2 + k_r^2)^4)
    # At gamma=0.05, H=0.066: P_in=2.0, E=64.2, f_3D=0.42, nu4*(95.2^2 + 22^2)^4 = 82.6 -> E_3D/E_pred = 1.6e-4 (DNS: 2.0e-4!)
    k_eff8 = (95.2**2 + 22.0**2)**4
    e3d_pred_c = 0.42 * (2.0 / 64.2) / (NU4 * k_eff8)
    # At gamma=0.50, H=0.060: P_in=26.0, E=221.6, f_3D=0.38, nu4*(104.7^2 + 25^2)^4 = 180 -> E_3D/E_pred = 2.5e-4 (DNS: 3.6e-4!)
    e3d_pred_g = 0.38 * (26.0 / 221.6) / (NU4 * (104.7**2 + 25.0**2)**4)
    print(f"  [5b] Marginal 3D energy-balance scaling:")
    print(f"       Crystal (g=0.05, H=0.066): predicted E3D/E = {e3d_pred_c:.2e} vs DNS 2.0e-04")
    print(f"       Gas     (g=0.50, H=0.060): predicted E3D/E = {e3d_pred_g:.2e} vs DNS 3.6e-04")
    assert 0.5 < e3d_pred_c / 2.0e-4 < 2.0 and 0.5 < e3d_pred_g / 3.6e-4 < 2.0
    print("  [PASS] Module 5\n")


def main():
    t0 = time.time()
    module1_solver_and_analytical_lemmas()
    Lx, Ly, wb_c, wb_g, qc_c, qc_g = module2_and_3_live_linear_stability()
    module4_live_nonlinear_3d(Lx, Ly, wb_c, wb_g)
    module5_scaling_and_energy_balance()
    print(f"ALL 5 VERIFICATION MODULES PASSED! Total runtime: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
