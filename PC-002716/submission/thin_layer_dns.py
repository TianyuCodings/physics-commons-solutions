#!/usr/bin/env python3
"""
Triply periodic 3D incompressible Navier-Stokes pseudospectral DNS solver
for thin-layer turbulence (PC-002716).

Equations solved on Omega = [0, L)^2 x [0, H) with L = 2*pi, H = 2*pi / k_H:
    du/dt + (u . grad) u = -grad P - nu * (-Delta)^p u - D_alpha u_bar + f,
    div u = 0,
where:
  - p = 1: exact Laplacian viscosity (-nu k^2)
  - p = 2: biharmonic hyperviscosity (-nu k^4)
  - D_alpha: large-scale drag acting on vertically averaged (kz = 0) modes:
      * drag_type="hypo2":  alpha / k_h^4
      * drag_type="linear": alpha (uniform Ekman drag)
  - f: delta-correlated Gaussian 2D2C solenoidal forcing on kz = 0,
       k_h in [k_f - dkf, k_f + dkf], mean kinetic power eps0.

Numerical method:
  - Rotational (Lamb-vector) form u x omega with exact 2/3 rectangular dealiasing
    in all three directions (|nx| <= (Nx-1)//3, |ny| <= (Ny-1)//3, |nz| <= (Nz-1)//3).
  - Exact Leray projection enforcing div u = 0 to machine precision.
  - Integrating-Factor Adams-Bashforth 3 (IF-AB3) with IF-RK2 startup and adaptive CFL.
  - All diagnostics computed in fp64 (complex128).

Dependencies: Python 3 standard library + numpy + scipy ONLY.
"""

import math
import time
import numpy as np
from scipy.fft import rfftn, irfftn, rfft2, irfft2


class ThinLayerDNS:
    """Triply periodic L x L x H (L = 2*pi, H = 2*pi/k_H) 3D incompressible NSE solver."""

    def __init__(
        self,
        Nx,
        Ny,
        Nz,
        k_H,
        nu,
        p=1,
        eps0=1.0,
        kf=4.0,
        dkf=0.5,
        drag_type="hypo2",
        alpha=18.0,
        seed=42,
        workers=1,
        precision="fp32",
    ):
        self.Nx, self.Ny, self.Nz = int(Nx), int(Ny), int(Nz)
        self.k_H = float(k_H)
        self.H = 2.0 * math.pi / self.k_H
        self.L = 2.0 * math.pi
        self.nu = float(nu)
        self.p = int(p)
        if self.p not in (1, 2):
            raise ValueError(f"Unsupported viscosity order p={self.p}; expected 1 or 2")
        self.eps0 = float(eps0)
        self.kf, self.dkf = float(kf), float(dkf)
        self.drag_type = str(drag_type)
        self.alpha = float(alpha)
        self.seed = int(seed)
        self.workers = int(workers)
        self.precision = str(precision)
        self.fdtype = np.float32 if self.precision == "fp32" else np.float64
        self.cdtype = np.complex64 if self.precision == "fp32" else np.complex128
        self.rng = np.random.default_rng(self.seed)

        self.nz_int = np.fft.fftfreq(self.Nz, d=1.0 / self.Nz).astype(np.int64)
        self.ny_int = np.fft.fftfreq(self.Ny, d=1.0 / self.Ny).astype(np.int64)
        self.nx_int = np.fft.rfftfreq(self.Nx, d=1.0 / self.Nx).astype(np.int64)

        self.kz64 = (self.nz_int * self.k_H)[:, None, None]
        self.ky64 = (self.ny_int.astype(np.float64))[None, :, None]
        self.kx64 = (self.nx_int.astype(np.float64))[None, None, :]
        self.kh2_64 = self.kx64**2 + self.ky64**2
        self.kh64 = np.sqrt(self.kh2_64)
        self.k2_64 = self.kh2_64 + self.kz64**2
        self.kmag64 = np.sqrt(self.k2_64)

        self.inv_k2_64 = np.zeros_like(self.k2_64)
        self.inv_k2_64[self.k2_64 > 0] = 1.0 / self.k2_64[self.k2_64 > 0]
        self.inv_kh2_64 = np.zeros_like(self.kh2_64)
        self.inv_kh2_64[self.kh2_64 > 0] = 1.0 / self.kh2_64[self.kh2_64 > 0]

        self.kx = self.kx64.astype(self.fdtype)
        self.ky = self.ky64.astype(self.fdtype)
        self.kz = self.kz64.astype(self.fdtype)
        self.ikx = (self.cdtype(1j) * self.kx).astype(self.cdtype)
        self.iky = (self.cdtype(1j) * self.ky).astype(self.cdtype)
        self.ikz = (self.cdtype(1j) * self.kz).astype(self.cdtype)
        self.inv_k2 = self.inv_k2_64.astype(self.fdtype)

        # Exact 2/3 dealiasing in all three directions
        self.nx_max = (self.Nx - 1) // 3
        self.ny_max = (self.Ny - 1) // 3
        self.nz_max = (self.Nz - 1) // 3
        self.dealias = (
            (np.abs(self.nz_int) <= self.nz_max)[:, None, None]
            & (np.abs(self.ny_int) <= self.ny_max)[None, :, None]
            & (np.abs(self.nx_int) <= self.nx_max)[None, None, :]
        )
        self.dealias[0, 0, 0] = False
        self.dealias_2d = self.dealias[0]
        self.dealias_f = self.dealias.astype(self.fdtype)
        self.k_max_h = float(min(self.nx_max, self.ny_max))
        self.k_max_z = float(self.nz_max * self.k_H)

        # rfft Parseval weights (nx > 0 and nx < Nx/2 count twice)
        w_x = np.full(self.Nx // 2 + 1, 2.0, dtype=np.float64)
        w_x[0] = 1.0
        if self.Nx % 2 == 0:
            w_x[-1] = 1.0
        self.w = w_x[None, None, :]
        self.w_2d = w_x[None, :]

        # Large-scale drag on kz = 0 (barotropic modes)
        self.alpha_k64 = np.zeros_like(self.k2_64)
        if self.alpha > 0.0:
            m2d = self.dealias_2d & (self.kh2_64[0] > 0.0)
            if self.drag_type == "linear":
                self.alpha_k64[0, m2d] = self.alpha
            elif self.drag_type == "hypo2":
                self.alpha_k64[0, m2d] = self.alpha / (self.kh2_64[0, m2d] ** 2)
            else:
                raise ValueError(f"Unsupported drag_type={self.drag_type}")

        # Viscous / hyperviscous damping rate: nu * (k^2)^p
        self.visc_k64 = self.nu * (self.k2_64 ** self.p)
        self.lam_k64 = self.visc_k64 + self.alpha_k64
        self.lam_k = self.lam_k64.astype(self.fdtype)

        # 2D2C forcing ring on kz = 0
        fmask = (
            self.dealias_2d
            & (self.kh64[0] >= self.kf - self.dkf)
            & (self.kh64[0] <= self.kf + self.dkf)
        )
        indep = fmask & (
            (self.nx_int[None, :] > 0)
            | ((self.nx_int[None, :] == 0) & (self.ny_int[:, None] > 0))
        )
        self.f_iy, self.f_ix = np.nonzero(indep)
        self.f_n_indep = len(self.f_iy)
        kxf = self.nx_int[self.f_ix].astype(np.float64)
        kyf = self.ny_int[self.f_iy].astype(np.float64)
        khf = np.sqrt(kxf**2 + kyf**2)
        self.f_ex, self.f_ey = -kyf / khf, kxf / khf
        self.f_kh2 = kxf**2 + kyf**2
        self.f_is_kx0 = self.f_ix == 0
        self.f_iy_conj = (-self.f_iy) % self.Ny

        # Shell indices for spectral diagnostics
        self.k_shell_2d = np.rint(self.kh64[0]).astype(np.int64)
        self.n_shells_2d = int(self.k_shell_2d[self.dealias_2d].max()) + 1
        self.k_shell_3d = np.rint(self.kmag64).astype(np.int64)
        self.n_shells_3d = int(self.k_shell_3d[self.dealias].max()) + 1

        # Main spectral velocity field and reusable work buffers
        spec_shape = (3, self.Nz, self.Ny, self.Nx // 2 + 1)
        phys_shape = (3, self.Nz, self.Ny, self.Nx)
        self.u_hat = np.zeros(spec_shape, dtype=self.cdtype)
        self._w_hat = np.empty(spec_shape, dtype=self.cdtype)
        self._u_phys = np.empty(phys_shape, dtype=self.fdtype)
        self._w_phys = np.empty(phys_shape, dtype=self.fdtype)
        self._L_phys = np.empty(phys_shape, dtype=self.fdtype)
        self._N_ring = [np.empty(spec_shape, dtype=self.cdtype) for _ in range(3)]
        self.t = 0.0

    def enforce_hermitian_and_project(self, u_hat):
        u_hat *= self.dealias
        p = (self.kx * u_hat[0] + self.ky * u_hat[1] + self.kz * u_hat[2]) * self.inv_k2
        u_hat[0] -= self.kx * p
        u_hat[1] -= self.ky * p
        u_hat[2] -= self.kz * p
        u_hat[:, 0, 0, 0] = 0.0
        u0 = u_hat[:, :, :, 0]
        izc = (-np.arange(self.Nz)) % self.Nz
        iyc = (-np.arange(self.Ny)) % self.Ny
        u_hat[:, :, :, 0] = 0.5 * (u0 + np.conj(u0[:, izc[:, None], iyc[None, :]]))
        return u_hat

    def init_random(self, E2d=0.6, E3d=0.06):
        r2 = self.rng.standard_normal((2, self.Ny, self.Nx))
        u2 = rfft2(r2, axes=(1, 2), norm="forward", workers=self.workers)
        u2 *= self.dealias_2d & (self.kh64[0] > 0.5) & (self.kh64[0] <= self.kf * 1.5)
        p2 = (self.kx64[0] * u2[0] + self.ky64[0] * u2[1]) * self.inv_kh2_64[0]
        u2[0] -= self.kx64[0] * p2
        u2[1] -= self.ky64[0] * p2
        e2 = 0.5 * np.sum(self.w_2d * (np.abs(u2[0]) ** 2 + np.abs(u2[1]) ** 2))
        if e2 > 0:
            u2 *= math.sqrt(E2d / e2)

        r3 = self.rng.standard_normal((3, self.Nz, self.Ny, self.Nx))
        u3 = rfftn(r3, axes=(1, 2, 3), norm="forward", workers=self.workers)
        u3[:, 0] = 0.0
        u3 *= self.dealias & (self.kmag64 <= max(self.kf * 2.0, self.k_H * 2.5))
        p3 = (self.kx64 * u3[0] + self.ky64 * u3[1] + self.kz64 * u3[2]) * self.inv_k2_64
        u3[0] -= self.kx64 * p3
        u3[1] -= self.ky64 * p3
        u3[2] -= self.kz64 * p3
        e3 = 0.5 * np.sum(
            self.w * (np.abs(u3[0]) ** 2 + np.abs(u3[1]) ** 2 + np.abs(u3[2]) ** 2)
        )
        if e3 > 0:
            u3 *= math.sqrt(E3d / e3)

        u3[0, 0], u3[1, 0], u3[2, 0] = u2[0], u2[1], 0.0
        self.u_hat[:] = u3.astype(self.cdtype)
        self.enforce_hermitian_and_project(self.u_hat)
        self.t = 0.0

    def nonlinear_rhs_into(self, u_hat, N_out):
        """Compute projected dealiased Lamb-vector RHS into N_out and return physical u."""
        w_hat = self._w_hat
        w_hat[0] = self.iky * u_hat[2] - self.ikz * u_hat[1]
        w_hat[1] = self.ikz * u_hat[0] - self.ikx * u_hat[2]
        w_hat[2] = self.ikx * u_hat[1] - self.iky * u_hat[0]

        u = self._u_phys
        w = self._w_phys
        shape_r = (self.Nz, self.Ny, self.Nx)
        for c in range(3):
            u[c] = irfftn(u_hat[c], s=shape_r, norm="forward", workers=self.workers)
            w[c] = irfftn(
                w_hat[c], s=shape_r, norm="forward", workers=self.workers, overwrite_x=True
            )

        L = self._L_phys
        np.subtract(u[1] * w[2], u[2] * w[1], out=L[0])
        np.subtract(u[2] * w[0], u[0] * w[2], out=L[1])
        np.subtract(u[0] * w[1], u[1] * w[0], out=L[2])

        for c in range(3):
            N_out[c] = rfftn(L[c], norm="forward", workers=self.workers, overwrite_x=True)

        N_out *= self.dealias
        p = (self.kx * N_out[0] + self.ky * N_out[1] + self.kz * N_out[2]) * self.inv_k2
        N_out[0] -= self.kx * p
        N_out[1] -= self.ky * p
        N_out[2] -= self.kz * p
        N_out[:, 0, 0, 0] = 0.0
        return N_out, u

    def nonlinear_rhs(self, u_hat):
        """Convenience wrapper returning freshly allocated (N, u)."""
        N = np.empty_like(u_hat)
        _, u = self.nonlinear_rhs_into(u_hat, N)
        return N, u.copy()

    def nonlinear_rhs_2d2c_64(self, u2d64):
        wz_h = 1j * (self.kx64[0] * u2d64[1] - self.ky64[0] * u2d64[0])
        u2 = irfft2(u2d64, s=(self.Ny, self.Nx), axes=(1, 2), norm="forward", workers=self.workers)
        wz = irfft2(wz_h, s=(self.Ny, self.Nx), axes=(0, 1), norm="forward", workers=self.workers)
        L2 = np.empty_like(u2)
        L2[0], L2[1] = u2[1] * wz, -u2[0] * wz
        N2 = rfft2(L2, axes=(1, 2), norm="forward", workers=self.workers)
        N2 *= self.dealias_2d
        p = (self.kx64[0] * N2[0] + self.ky64[0] * N2[1]) * self.inv_kh2_64[0]
        N2[0] -= self.kx64[0] * p
        N2[1] -= self.ky64[0] * p
        N2[:, 0, 0] = 0.0
        return N2

    def apply_forcing(self, dt):
        if self.eps0 <= 0.0:
            return 0.0, 0.0
        sig = math.sqrt(self.eps0 * dt / self.f_n_indep)
        c = (
            sig
            * (self.rng.standard_normal(self.f_n_indep) + 1j * self.rng.standard_normal(self.f_n_indep))
            / math.sqrt(2.0)
        )
        dux, duy = c * self.f_ex, c * self.f_ey
        uxo = self.u_hat[0, 0, self.f_iy, self.f_ix].astype(np.complex128)
        uyo = self.u_hat[1, 0, self.f_iy, self.f_ix].astype(np.complex128)
        dm = 2.0 * np.real(np.conj(uxo) * dux + np.conj(uyo) * duy) + np.abs(dux) ** 2 + np.abs(duy) ** 2
        self.u_hat[0, 0, self.f_iy, self.f_ix] += dux.astype(self.cdtype)
        self.u_hat[1, 0, self.f_iy, self.f_ix] += duy.astype(self.cdtype)
        if np.any(self.f_is_kx0):
            iyc = self.f_iy_conj[self.f_is_kx0]
            self.u_hat[0, 0, iyc, 0] += np.conj(dux[self.f_is_kx0]).astype(self.cdtype)
            self.u_hat[1, 0, iyc, 0] += np.conj(duy[self.f_is_kx0]).astype(self.cdtype)
        return float(np.sum(dm)) / dt, float(np.sum(self.f_kh2 * dm)) / dt

    def compute_cfl_dt(self, u_real, cfl=0.32, dt_max=0.015):
        umax = float(
            np.max(
                np.abs(u_real[0]) * (self.Nx / self.L)
                + np.abs(u_real[1]) * (self.Ny / self.L)
                + np.abs(u_real[2]) * (self.Nz / self.H)
            )
        )
        return dt_max if umax <= 1e-12 else min(dt_max, cfl / umax)

    def diagnostics_64(self, include_spectra=False):
        uh = self.u_hat.astype(np.complex128)
        wh = np.empty_like(uh)
        wh[0] = 1j * (self.ky64 * uh[2] - self.kz64 * uh[1])
        wh[1] = 1j * (self.kz64 * uh[0] - self.kx64 * uh[2])
        wh[2] = 1j * (self.kx64 * uh[1] - self.ky64 * uh[0])
        u = irfftn(uh, s=(self.Nz, self.Ny, self.Nx), axes=(1, 2, 3), norm="forward", workers=self.workers)
        w = irfftn(wh, s=(self.Nz, self.Ny, self.Nx), axes=(1, 2, 3), norm="forward", workers=self.workers)
        L = np.empty_like(u)
        L[0] = u[1] * w[2] - u[2] * w[1]
        L[1] = u[2] * w[0] - u[0] * w[2]
        L[2] = u[0] * w[1] - u[1] * w[0]
        N = rfftn(L, axes=(1, 2, 3), norm="forward", workers=self.workers)
        N *= self.dealias
        p = (self.kx64 * N[0] + self.ky64 * N[1] + self.kz64 * N[2]) * self.inv_k2_64
        N[0] -= self.kx64 * p
        N[1] -= self.ky64 * p
        N[2] -= self.kz64 * p
        N[:, 0, 0, 0] = 0.0
        N2d = self.nonlinear_rhs_2d2c_64(uh[0:2, 0])

        m2h = np.abs(uh[0]) ** 2 + np.abs(uh[1]) ** 2
        m2z = np.abs(uh[2]) ** 2
        m2t = m2h + m2z
        E_2d2c = 0.5 * float(np.sum(self.w_2d * m2h[0]))
        E_2d1c = 0.5 * float(np.sum(self.w_2d * m2z[0]))
        E_3d = 0.5 * float(np.sum(self.w * m2t[1:]))
        E_tot = E_2d2c + E_2d1c + E_3d
        E_k1 = 0.5 * float(np.sum(self.w_2d * m2h[0] * (self.k_shell_2d == 1)))

        # Large-scale arrest diagnostics (integral scale L_alpha and energy centroid k_E)
        m_pos = self.dealias_2d & (self.kh64[0] > 0.0)
        e2d_mode = 0.5 * self.w_2d * m2h[0]
        if E_2d2c > 1e-16:
            inv_k_mean = float(np.sum(e2d_mode[m_pos] / self.kh64[0, m_pos])) / E_2d2c
            k_mean = float(np.sum(e2d_mode[m_pos] * self.kh64[0, m_pos])) / E_2d2c
            L_alpha = 2.0 * math.pi * inv_k_mean
        else:
            L_alpha, k_mean = 0.0, 0.0

        # Viscous and drag dissipation budgets
        Dnu_2d2c = float(np.sum(self.w_2d * self.visc_k64[0] * m2h[0]))
        Dnu_2d1c = float(np.sum(self.w_2d * self.visc_k64[0] * m2z[0]))
        Dnu_3d = float(np.sum(self.w * self.visc_k64[1:] * m2t[1:]))
        Dnu_tot = Dnu_2d2c + Dnu_2d1c + Dnu_3d
        Dalpha_tot = float(np.sum(self.w_2d * self.alpha_k64[0] * m2t[0]))

        m_ge_kH = self.kmag64 >= (self.k_H - 1e-9)
        m2d_lt = self.kh64[0] < (self.k_H - 1e-9)
        E_ge_kH = 0.5 * float(np.sum(self.w * m2t * m_ge_kH))
        Dnu_ge_kH = float(np.sum(self.w * self.visc_k64 * m2t * m_ge_kH))
        Dalpha_ge_kH = float(np.sum(self.w * self.alpha_k64 * m2t * m_ge_kH))
        Dnu_2d2c_lt = float(np.sum(self.w_2d * self.visc_k64[0] * m2h[0] * m2d_lt))
        Dnu_2d1c_lt = float(np.sum(self.w_2d * self.visc_k64[0] * m2z[0] * m2d_lt))
        Dalpha_Z2d_lt = float(np.sum(self.w_2d * self.alpha_k64[0] * self.kh2_64[0] * m2h[0] * m2d_lt))
        Dnu_Z2d_lt = float(np.sum(self.w_2d * self.visc_k64[0] * self.kh2_64[0] * m2h[0] * m2d_lt))

        # Exact 2D2C -> 3D transfer T_{2D->3D}(k_h)
        F3m = N[0:2, 0] - N2d
        t23 = -self.w_2d * np.real(np.conj(uh[0, 0]) * F3m[0] + np.conj(uh[1, 0]) * F3m[1])
        T_lt = float(np.sum(t23 * m2d_lt))
        T_ge = float(np.sum(t23 * (~m2d_lt)))
        T_low = float(np.sum(t23 * (self.kh64[0] <= 2.0 * self.kf + 0.5)))
        TZ_lt = float(np.sum(self.kh2_64[0] * t23 * m2d_lt))

        # Spherical energy flux across |k| = k_H
        tE = self.w * np.real(
            np.conj(uh[0]) * N[0] + np.conj(uh[1]) * N[1] + np.conj(uh[2]) * N[2]
        )
        Pi_E_kH = float(-np.sum(tE[~m_ge_kH]))

        # Pure 2D2C enstrophy flux across k_h = k_H
        tE2 = self.w_2d * np.real(np.conj(uh[0, 0]) * N2d[0] + np.conj(uh[1, 0]) * N2d[1])
        Pi_Z2d_kH = float(-np.sum(self.kh2_64[0] * tE2 * m2d_lt))

        # Vertical harmonic energy spectrum Ez[iz] for iz = 0..nz_max
        Ez = []
        for iz in range(self.nz_max + 1):
            if iz == 0:
                Ez.append(0.5 * float(np.sum(self.w_2d * m2t[0])))
            else:
                Ez.append(0.5 * float(np.sum(self.w_2d * (m2t[iz] + m2t[self.Nz - iz]))))

        out = dict(
            t=float(self.t),
            E_tot=E_tot,
            E_2d2c=E_2d2c,
            E_2d1c=E_2d1c,
            E_3d=E_3d,
            E_ge_kH=E_ge_kH,
            E_k1=E_k1,
            L_alpha=L_alpha,
            k_E=k_mean,
            Dnu_tot=Dnu_tot,
            Dnu_3d=Dnu_3d,
            Dnu_2d2c=Dnu_2d2c,
            Dnu_2d1c=Dnu_2d1c,
            Dnu_2d2c_lt=Dnu_2d2c_lt,
            Dnu_2d1c_lt=Dnu_2d1c_lt,
            Dnu_ge_kH=Dnu_ge_kH,
            Dalpha_tot=Dalpha_tot,
            Dalpha_ge_kH=Dalpha_ge_kH,
            Dalpha_Z2d_lt=Dalpha_Z2d_lt,
            Dnu_Z2d_lt=Dnu_Z2d_lt,
            T_lt=T_lt,
            T_ge=T_ge,
            T_low=T_low,
            TZ_lt=TZ_lt,
            Pi_E_kH=Pi_E_kH,
            Pi_Z2d_kH=Pi_Z2d_kH,
            Ez=Ez,
        )

        if include_spectra:
            ks2 = self.k_shell_2d[self.dealias_2d]
            out["T23_shell"] = np.bincount(
                ks2, weights=t23[self.dealias_2d], minlength=self.n_shells_2d
            )
            out["E2d_shell"] = np.bincount(
                ks2, weights=(0.5 * self.w_2d * m2h[0])[self.dealias_2d], minlength=self.n_shells_2d
            )
            # 3D energy vs horizontal shell k_h
            e3d_kh = 0.5 * np.sum(self.w * m2t[1:], axis=0)
            out["E3d_kh_shell"] = np.bincount(
                ks2, weights=e3d_kh[self.dealias_2d], minlength=self.n_shells_2d
            )
            # Spherical energy flux Pi_E(k) for integer shells k = 0..n_shells_3d-1
            ks3 = self.k_shell_3d[self.dealias]
            tE_shell = np.bincount(ks3, weights=tE[self.dealias], minlength=self.n_shells_3d)
            out["Pi_E_shell"] = -np.cumsum(tE_shell)

        return out

    def run(
        self,
        t_eq=4.0,
        t_avg=10.0,
        diag_dt=0.25,
        cfl=0.32,
        record_pre_eq=False,
        include_spectra=True,
    ):
        t0 = time.perf_counter()
        t_tot = float(t_eq + t_avg)
        _, u0 = self.nonlinear_rhs_into(self.u_hat, self._N_ring[0])
        dt = self.compute_cfl_dt(u0, cfl=cfl)

        st_dt = None
        E1 = E1_c0 = E2_c1 = E3_c2 = None
        ring_idx = 0
        have_prev = 0  # 0 -> need RK2, 1 -> have N1 need RK2, 2 -> ready for AB3
        N_prev1 = None
        N_prev2 = None

        eps_s, eta_s, dt_s = 0.0, 0.0, 0.0
        eps_win, eta_win, dt_win = 0.0, 0.0, 0.0
        snaps = []
        pre_snaps = []
        spec_acc = {}
        n_spec = 0

        next_d = diag_dt if record_pre_eq else float(t_eq)
        n_steps = 0
        E_start = None
        us_tmp = np.empty_like(self.u_hat)
        Ns_tmp = np.empty_like(self.u_hat)

        while self.t < t_tot - 1e-12:
            if st_dt != dt:
                st_dt = dt
                dt_f = self.fdtype(dt)
                E1 = np.exp(-self.lam_k * dt_f) * self.dealias_f
                E2 = E1 * E1
                E3 = E2 * E1
                E1_c0 = (self.fdtype(23.0 / 12.0) * dt_f) * E1
                E2_c1 = (self.fdtype(-16.0 / 12.0) * dt_f) * E2
                E3_c2 = (self.fdtype(5.0 / 12.0) * dt_f) * E3
                half_dt = self.fdtype(0.5 * dt)
                have_prev = 0
                N_prev1 = N_prev2 = None

            Nc = self._N_ring[ring_idx]
            ring_idx = (ring_idx + 1) % 3
            _, ur = self.nonlinear_rhs_into(self.u_hat, Nc)

            if have_prev < 2:
                # IF-RK2 (Heun) startup
                np.multiply(Nc, dt_f, out=us_tmp)
                us_tmp += self.u_hat
                us_tmp *= E1
                self.nonlinear_rhs_into(us_tmp, Ns_tmp)
                np.multiply(Nc, half_dt, out=us_tmp)
                us_tmp += self.u_hat
                us_tmp *= E1
                Ns_tmp *= half_dt
                np.add(us_tmp, Ns_tmp, out=self.u_hat)
                self.u_hat *= self.dealias_f
                N_prev2 = N_prev1
                N_prev1 = Nc
                have_prev += 1
            else:
                # IF-AB3 step with pre-scaled exponential factors
                self.u_hat *= E1
                self.u_hat += E1_c0 * Nc
                self.u_hat += E2_c1 * N_prev1
                self.u_hat += E3_c2 * N_prev2
                N_prev2 = N_prev1
                N_prev1 = Nc

            es, zs = self.apply_forcing(dt)
            self.t += dt
            n_steps += 1
            eps_win += es * dt
            eta_win += zs * dt
            dt_win += dt

            if n_steps % 25 == 0:
                dt_c = self.compute_cfl_dt(ur, cfl=cfl)
                if dt_c < 0.72 * dt or dt_c > 1.45 * dt:
                    dt = dt_c

            if self.t > t_eq:
                if E_start is None:
                    uh0 = self.u_hat.astype(np.complex128)
                    E_start = (
                        0.5
                        * float(
                            np.sum(
                                self.w
                                * (np.abs(uh0[0]) ** 2 + np.abs(uh0[1]) ** 2 + np.abs(uh0[2]) ** 2)
                            )
                        )
                        - es * dt
                    )
                eps_s += es * dt
                eta_s += zs * dt
                dt_s += dt

            if self.t >= next_d - 1e-12:
                is_stat = self.t >= t_eq - 1e-9
                d = self.diagnostics_64(include_spectra=(include_spectra and is_stat))
                d["eps_win"] = eps_win / dt_win if dt_win > 0 else 0.0
                d["eta_win"] = eta_win / dt_win if dt_win > 0 else 0.0
                eps_win = eta_win = dt_win = 0.0
                if is_stat:
                    if include_spectra:
                        for sk in ("T23_shell", "E2d_shell", "E3d_kh_shell", "Pi_E_shell"):
                            arr = d.pop(sk)
                            if sk not in spec_acc:
                                spec_acc[sk] = arr.astype(np.float64)
                            else:
                                spec_acc[sk] += arr
                        n_spec += 1
                    snaps.append(d)
                else:
                    pre_snaps.append(d)
                next_d += diag_dt

        wall_s = time.perf_counter() - t0
        uh_end = self.u_hat.astype(np.complex128)
        E_end = 0.5 * float(
            np.sum(
                self.w * (np.abs(uh_end[0]) ** 2 + np.abs(uh_end[1]) ** 2 + np.abs(uh_end[2]) ** 2)
            )
        )
        dEdt = (E_end - E_start) / dt_s if (E_start is not None and dt_s > 0) else 0.0
        dE_ge_dt = (
            (snaps[-1]["E_ge_kH"] - snaps[0]["E_ge_kH"]) / max(snaps[-1]["t"] - snaps[0]["t"], 1e-12)
            if len(snaps) >= 2
            else 0.0
        )
        eps_m = eps_s / dt_s if dt_s > 0 else 0.0
        eta_m = eta_s / dt_s if dt_s > 0 else 0.0
        eta_H2 = eta_m * self.H**2

        scalar_keys = [k for k in snaps[0] if k != "Ez"]
        summary = {k: float(np.mean([s[k] for s in snaps])) for k in scalar_keys}
        summary["Ez"] = [float(x) for x in np.mean([s["Ez"] for s in snaps], axis=0)]
        summary["eps"] = float(eps_m)
        summary["eta"] = float(eta_m)
        summary["eta_H2"] = float(eta_H2)
        summary["dEdt"] = float(dEdt)
        summary["dE_ge_kH_dt"] = float(dE_ge_dt)
        summary["n_steps"] = int(n_steps)
        summary["dt_avg"] = float(self.t / max(n_steps, 1))
        summary["wall_s"] = float(wall_s)
        summary["n_snaps"] = int(len(snaps))

        # Dimensionless numbers and resolution diagnostics
        summary["H_over_lf"] = float(self.kf / self.k_H)
        summary["Re_H"] = float((eta_m ** (1.0 / 3.0)) / (self.nu * (self.k_H ** (2 * self.p))))
        k_nu_2d = (eta_m ** (1.0 / 3.0) / self.nu) ** (1.0 / (2.0 * self.p))
        k_nu_3d = (max(summary["Dnu_3d"], 1e-30) / (self.nu**3)) ** (1.0 / (6.0 * self.p - 2.0))
        summary["k_max_h"] = float(self.k_max_h)
        summary["k_max_z"] = float(self.k_max_z)
        summary["k_nu_2d"] = float(k_nu_2d)
        summary["k_nu_3d"] = float(k_nu_3d)
        summary["kmax_h_over_knu2d"] = float(self.k_max_h / k_nu_2d)
        summary["kmax_z_over_knu2d"] = float(self.k_max_z / k_nu_2d)
        summary["kmax_h_eta3d"] = float(self.k_max_h / k_nu_3d)
        summary["kmax_z_eta3d"] = float(self.k_max_z / k_nu_3d)

        # Normalized observables
        summary["Pi_over_eps"] = float(summary["Pi_E_kH"] / eps_m) if eps_m > 0 else 0.0
        summary["Pi_norm"] = float(summary["Pi_E_kH"] / eta_H2) if eta_H2 > 0 else 0.0
        summary["Dnu_norm"] = float(summary["Dnu_tot"] / eta_H2) if eta_H2 > 0 else 0.0
        summary["D3d_norm"] = float(summary["Dnu_3d"] / eta_H2) if eta_H2 > 0 else 0.0
        summary["D2dlt_norm"] = float(summary["Dnu_2d2c_lt"] / eta_H2) if eta_H2 > 0 else 0.0
        summary["Tlt_norm"] = float(summary["T_lt"] / eta_H2) if eta_H2 > 0 else 0.0
        summary["Tge_over_Tlt"] = float(summary["T_ge"] / max(abs(summary["T_lt"]), 1e-12))
        summary["Tlow_over_Tlt"] = float(summary["T_low"] / max(abs(summary["T_lt"]), 1e-12))
        summary["f_Z_lt_3d"] = float(summary["TZ_lt"] / eta_m) if eta_m > 0 else 0.0
        summary["f_Z_alpha"] = float(summary["Dalpha_Z2d_lt"] / eta_m) if eta_m > 0 else 0.0
        summary["keff_lt"] = (
            float(math.sqrt(summary["TZ_lt"] / summary["T_lt"]))
            if (summary["TZ_lt"] > 0 and summary["T_lt"] > 0)
            else float("nan")
        )
        summary["E_k1_frac"] = float(summary["E_k1"] / max(summary["E_tot"], 1e-16))
        summary["L_alpha_over_L"] = float(summary["L_alpha"] / self.L)
        summary["L_alpha_over_lf"] = float(summary["L_alpha"] / (2.0 * math.pi / self.kf))

        # Stationarity & budget residuals
        summary["errE"] = abs(eps_m - (summary["Dnu_tot"] + summary["Dalpha_tot"] + dEdt)) / max(
            eps_m, 1e-12
        )
        summary["errZlt"] = abs(
            eta_m - (summary["Dalpha_Z2d_lt"] + summary["Dnu_Z2d_lt"] + summary["Pi_Z2d_kH"] + summary["TZ_lt"])
        ) / max(eta_m, 1e-12)
        summary["errPi"] = abs(
            summary["Pi_E_kH"] - (summary["Dnu_ge_kH"] + summary["Dalpha_ge_kH"])
        ) / max(abs(summary["Pi_E_kH"]), 1e-12)
        summary["errPi_dyn"] = abs(
            summary["Pi_E_kH"] - (summary["Dnu_ge_kH"] + summary["Dalpha_ge_kH"] + dE_ge_dt)
        ) / max(abs(summary["Pi_E_kH"]), 1e-12)
        summary["errPi_eps"] = abs(
            summary["Pi_E_kH"] - (summary["Dnu_ge_kH"] + summary["Dalpha_ge_kH"])
        ) / max(eps_m, 1e-12)

        # Autocorrelation-corrected SE & first-half vs second-half drift on Pi_norm and Dnu_norm
        for name, key in (("Pi_norm", "Pi_E_kH"), ("Dnu_norm", "Dnu_tot"), ("D3d_norm", "Dnu_3d")):
            arr = np.array([s[key] / eta_H2 for s in snaps], dtype=np.float64)
            std_raw = float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0
            a0 = arr - np.mean(arr)
            if len(arr) > 4 and np.var(a0) > 1e-30:
                acf = np.correlate(a0, a0, mode="full")[len(a0) - 1 :] / (np.var(a0) * len(a0))
                zidx = np.where(acf < 0.0)[0]
                m = int(zidx[0]) if len(zidx) > 0 else max(1, len(acf) // 4)
                tau_int = diag_dt * (1.0 + 2.0 * float(np.sum(acf[1:m])))
            else:
                tau_int = diag_dt
            n_eff = max(1.0, t_avg / max(2.0 * tau_int, diag_dt))
            summary[f"{name}_std"] = std_raw
            summary[f"{name}_tau_int"] = float(tau_int)
            summary[f"{name}_neff"] = float(n_eff)
            summary[f"{name}_se_acf"] = float(std_raw / math.sqrt(n_eff))
            half = len(arr) // 2
            if half >= 2:
                summary[f"{name}_half1"] = float(np.mean(arr[:half]))
                summary[f"{name}_half2"] = float(np.mean(arr[half:]))

        spectra = {}
        if include_spectra and n_spec > 0:
            for sk, acc in spec_acc.items():
                spectra[sk] = [float(x) for x in (acc / n_spec)]

        params = dict(
            Nx=self.Nx,
            Ny=self.Ny,
            Nz=self.Nz,
            k_H=self.k_H,
            nu=self.nu,
            p=self.p,
            eps0=self.eps0,
            kf=self.kf,
            dkf=self.dkf,
            drag_type=self.drag_type,
            alpha=self.alpha,
            seed=self.seed,
            precision=self.precision,
            t_eq=float(t_eq),
            t_avg=float(t_avg),
            diag_dt=float(diag_dt),
            cfl=float(cfl),
        )
        return dict(
            params=params,
            summary=summary,
            spectra=spectra,
            timeseries=snaps,
            pre_eq_timeseries=pre_snaps,
        )
