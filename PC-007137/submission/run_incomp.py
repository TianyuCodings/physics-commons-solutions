#!/usr/bin/env python3
"""
Production 3D pseudospectral strictly incompressible hyper-visco-resistive guide-field
MHD solver (run_incomp.py) for PC-007137 (Skalidis et al. 2026, arXiv:2512.11973v2).

Governing equations on [0, 2*pi)^3 with rho = 1, div(u) = 0, div(b) = 0, B = B_0 e_z + b:
  du/dt - (B_0 . grad) b = P_sol [ -div(u u - b b) ] - nu_3 * k_tilde^6 u + f_K
  db/dt - (B_0 . grad) u = curl(u x b) - eta_3 * k_tilde^6 b + f_M

Numerical method:
  - 2/3-dealiased 3D Fourier pseudospectral discretization (float64 or float32).
  - Exact integrating factor for linear Alfven waves exp(+- i k_z B_0 dt) combined with
    exact spectral (-nu_3 k^6) or PENCIL 6th-order FD (-nu_3 k_tilde_6^6) hyperviscosity
    and hyperdiffusion (Pr_M = eta_3 / nu_3 = 1).
  - 3rd-order integrating-factor Adams-Bashforth (IF-AB3) for nonlinear stress & EMF terms,
    fused into a single cache-local Fourier pass when numba is available.
  - Delta-in-time isotropic solenoidal forcing on 1 <= |k| <= 2 (mean k_f = 1.53)
    with fixed analytical energy injection rate eps_inj.

Dependencies: Python 3 stdlib + numpy + scipy (optional numba acceleration if installed).
"""

import argparse
import json
import os
import shlex
import sys
import time
import numpy as np
from scipy.fft import rfftn, irfftn

os.environ.setdefault("NUMBA_NUM_THREADS", "16")
try:
    from numba import njit, prange
    HAS_NUMBA = True
except ImportError:
    HAS_NUMBA = False


if HAS_NUMBA:
    @njit(parallel=True, fastmath=False, cache=True)
    def _realspace_stress_emf_inplace(rf, S):
        _, Nx, Ny, Nz = S.shape
        for ix in prange(Nx):
            for iy in range(Ny):
                for iz in range(Nz):
                    ux = rf[0, ix, iy, iz]; uy = rf[1, ix, iy, iz]; uz = rf[2, ix, iy, iz]
                    bx = rf[3, ix, iy, iz]; by = rf[4, ix, iy, iz]; bz = rf[5, ix, iy, iz]
                    S[0, ix, iy, iz] = ux * ux - bx * bx
                    S[1, ix, iy, iz] = uy * uy - by * by
                    S[2, ix, iy, iz] = uz * uz - bz * bz
                    S[3, ix, iy, iz] = ux * uy - bx * by
                    S[4, ix, iy, iz] = ux * uz - bx * bz
                    S[5, ix, iy, iz] = uy * uz - by * bz
                    S[6, ix, iy, iz] = uy * bz - uz * by
                    S[7, ix, iy, iz] = uz * bx - ux * bz
                    S[8, ix, iy, iz] = ux * by - uy * bx

    @njit(parallel=True, fastmath=False, cache=True)
    def _fused_ab3_prop_incomp_f32(ubh_r, r1_r, r2_r, Sh_r, kx, ky, kz, inv_k2, dealias,
                                   pp_r, pp_i, pm_r, pm_i, stage, dt):
        _, Nx, Ny, Nzh, _ = ubh_r.shape
        if stage == 0:
            c0 = np.float32(dt); c1 = np.float32(0.0); c2 = np.float32(0.0)
        elif stage == 1:
            c0 = np.float32(1.5 * dt); c1 = np.float32(-0.5 * dt); c2 = np.float32(0.0)
        else:
            c0 = np.float32((23.0 / 12.0) * dt)
            c1 = np.float32(-(16.0 / 12.0) * dt)
            c2 = np.float32((5.0 / 12.0) * dt)
        half = np.float32(0.5)
        zero = np.float32(0.0)
        for ix in prange(Nx):
            kxv = kx[ix]
            for iy in range(Ny):
                kyv = ky[iy]
                for iz in range(Nzh):
                    if not dealias[ix, iy, iz]:
                        for c in range(6):
                            ubh_r[c, ix, iy, iz, 0] = zero; ubh_r[c, ix, iy, iz, 1] = zero
                            r1_r[c, ix, iy, iz, 0] = zero; r1_r[c, ix, iy, iz, 1] = zero
                            r2_r[c, ix, iy, iz, 0] = zero; r2_r[c, ix, iy, iz, 1] = zero
                        continue
                    kzv = kz[iz]
                    ik2 = inv_k2[ix, iy, iz]
                    ppr = pp_r[ix, iy, iz]; ppi = pp_i[ix, iy, iz]
                    pmr = pm_r[ix, iy, iz]; pmi = pm_i[ix, iy, iz]
                    fxr =  (kxv * Sh_r[0, ix, iy, iz, 1] + kyv * Sh_r[3, ix, iy, iz, 1] + kzv * Sh_r[4, ix, iy, iz, 1])
                    fxi = -(kxv * Sh_r[0, ix, iy, iz, 0] + kyv * Sh_r[3, ix, iy, iz, 0] + kzv * Sh_r[4, ix, iy, iz, 0])
                    fyr =  (kxv * Sh_r[3, ix, iy, iz, 1] + kyv * Sh_r[1, ix, iy, iz, 1] + kzv * Sh_r[5, ix, iy, iz, 1])
                    fyi = -(kxv * Sh_r[3, ix, iy, iz, 0] + kyv * Sh_r[1, ix, iy, iz, 0] + kzv * Sh_r[5, ix, iy, iz, 0])
                    fzr =  (kxv * Sh_r[4, ix, iy, iz, 1] + kyv * Sh_r[5, ix, iy, iz, 1] + kzv * Sh_r[2, ix, iy, iz, 1])
                    fzi = -(kxv * Sh_r[4, ix, iy, iz, 0] + kyv * Sh_r[5, ix, iy, iz, 0] + kzv * Sh_r[2, ix, iy, iz, 0])
                    kdfr = (kxv * fxr + kyv * fyr + kzv * fzr) * ik2
                    kdfi = (kxv * fxi + kyv * fyi + kzv * fzi) * ik2
                    fu0r = fxr - kxv * kdfr; fu0i = fxi - kxv * kdfi
                    fu1r = fyr - kyv * kdfr; fu1i = fyi - kyv * kdfi
                    fu2r = fzr - kzv * kdfr; fu2i = fzi - kzv * kdfi
                    fb0r = -(kyv * Sh_r[8, ix, iy, iz, 1] - kzv * Sh_r[7, ix, iy, iz, 1])
                    fb0i =  (kyv * Sh_r[8, ix, iy, iz, 0] - kzv * Sh_r[7, ix, iy, iz, 0])
                    fb1r = -(kzv * Sh_r[6, ix, iy, iz, 1] - kxv * Sh_r[8, ix, iy, iz, 1])
                    fb1i =  (kzv * Sh_r[6, ix, iy, iz, 0] - kxv * Sh_r[8, ix, iy, iz, 0])
                    fb2r = -(kxv * Sh_r[7, ix, iy, iz, 1] - kyv * Sh_r[6, ix, iy, iz, 1])
                    fb2i =  (kxv * Sh_r[7, ix, iy, iz, 0] - kyv * Sh_r[6, ix, iy, iz, 0])
                    for c in range(3):
                        if c == 0:
                            fur, fui, fbr, fbi = fu0r, fu0i, fb0r, fb0i
                        elif c == 1:
                            fur, fui, fbr, fbi = fu1r, fu1i, fb1r, fb1i
                        else:
                            fur, fui, fbr, fbi = fu2r, fu2i, fb2r, fb2i
                        r1ur = r1_r[c, ix, iy, iz, 0]; r1ui = r1_r[c, ix, iy, iz, 1]
                        r1br = r1_r[c + 3, ix, iy, iz, 0]; r1bi = r1_r[c + 3, ix, iy, iz, 1]
                        unr = ubh_r[c, ix, iy, iz, 0] + c0 * fur + c1 * r1ur + c2 * r2_r[c, ix, iy, iz, 0]
                        uni = ubh_r[c, ix, iy, iz, 1] + c0 * fui + c1 * r1ui + c2 * r2_r[c, ix, iy, iz, 1]
                        bnr = ubh_r[c + 3, ix, iy, iz, 0] + c0 * fbr + c1 * r1br + c2 * r2_r[c + 3, ix, iy, iz, 0]
                        bni = ubh_r[c + 3, ix, iy, iz, 1] + c0 * fbi + c1 * r1bi + c2 * r2_r[c + 3, ix, iy, iz, 1]
                        zpr = unr + bnr; zpi = uni + bni; zmr = unr - bnr; zmi = uni - bni
                        apr = zpr * ppr - zpi * ppi; api = zpr * ppi + zpi * ppr
                        amr = zmr * pmr - zmi * pmi; ami = zmr * pmi + zmi * pmr
                        ubh_r[c, ix, iy, iz, 0] = half * (apr + amr); ubh_r[c, ix, iy, iz, 1] = half * (api + ami)
                        ubh_r[c + 3, ix, iy, iz, 0] = half * (apr - amr); ubh_r[c + 3, ix, iy, iz, 1] = half * (api - ami)
                        zpr = r1ur + r1br; zpi = r1ui + r1bi; zmr = r1ur - r1br; zmi = r1ui - r1bi
                        apr = zpr * ppr - zpi * ppi; api = zpr * ppi + zpi * ppr
                        amr = zmr * pmr - zmi * pmi; ami = zmr * pmi + zmi * pmr
                        r2_r[c, ix, iy, iz, 0] = half * (apr + amr); r2_r[c, ix, iy, iz, 1] = half * (api + ami)
                        r2_r[c + 3, ix, iy, iz, 0] = half * (apr - amr); r2_r[c + 3, ix, iy, iz, 1] = half * (api - ami)
                        zpr = fur + fbr; zpi = fui + fbi; zmr = fur - fbr; zmi = fui - fbi
                        apr = zpr * ppr - zpi * ppi; api = zpr * ppi + zpi * ppr
                        amr = zmr * pmr - zmi * pmi; ami = zmr * pmi + zmi * pmr
                        r1_r[c, ix, iy, iz, 0] = half * (apr + amr); r1_r[c, ix, iy, iz, 1] = half * (api + ami)
                        r1_r[c + 3, ix, iy, iz, 0] = half * (apr - amr); r1_r[c + 3, ix, iy, iz, 1] = half * (api - ami)

    @njit(parallel=True, fastmath=False, cache=True)
    def _fused_ab3_prop_incomp(ubh, r1, r2, Sh, kx, ky, kz, inv_k2, dealias, prop_p, prop_m, stage, dt):
        _, Nx, Ny, Nzh = ubh.shape
        if stage == 0:
            c0 = dt; c1 = 0.0; c2 = 0.0
        elif stage == 1:
            c0 = 1.5 * dt; c1 = -0.5 * dt; c2 = 0.0
        else:
            c0 = (23.0 / 12.0) * dt; c1 = -(16.0 / 12.0) * dt; c2 = (5.0 / 12.0) * dt

        for ix in prange(Nx):
            kxv = kx[ix]
            for iy in range(Ny):
                kyv = ky[iy]
                for iz in range(Nzh):
                    if not dealias[ix, iy, iz]:
                        for c in range(6):
                            ubh[c, ix, iy, iz] = 0.0j
                            r1[c, ix, iy, iz] = 0.0j
                            r2[c, ix, iy, iz] = 0.0j
                        continue
                    kzv = kz[iz]
                    ik2 = inv_k2[ix, iy, iz]
                    pp = prop_p[ix, iy, iz]
                    pm = prop_m[ix, iy, iz]

                    s0 = Sh[0, ix, iy, iz]; s1 = Sh[1, ix, iy, iz]; s2 = Sh[2, ix, iy, iz]
                    s3 = Sh[3, ix, iy, iz]; s4 = Sh[4, ix, iy, iz]; s5 = Sh[5, ix, iy, iz]
                    s6 = Sh[6, ix, iy, iz]; s7 = Sh[7, ix, iy, iz]; s8 = Sh[8, ix, iy, iz]
                    fx = -1j * (kxv * s0 + kyv * s3 + kzv * s4)
                    fy = -1j * (kxv * s3 + kyv * s1 + kzv * s5)
                    fz = -1j * (kxv * s4 + kyv * s5 + kzv * s2)
                    kdf = (kxv * fx + kyv * fy + kzv * fz) * ik2
                    fu0 = fx - kxv * kdf
                    fu1 = fy - kyv * kdf
                    fu2 = fz - kzv * kdf
                    fb0 = 1j * (kyv * s8 - kzv * s7)
                    fb1 = 1j * (kzv * s6 - kxv * s8)
                    fb2 = 1j * (kxv * s7 - kyv * s6)

                    # Component 0 (x)
                    u_new = ubh[0, ix, iy, iz] + c0 * fu0 + c1 * r1[0, ix, iy, iz] + c2 * r2[0, ix, iy, iz]
                    b_new = ubh[3, ix, iy, iz] + c0 * fb0 + c1 * r1[3, ix, iy, iz] + c2 * r2[3, ix, iy, iz]
                    zp = (u_new + b_new) * pp; zm = (u_new - b_new) * pm
                    ubh[0, ix, iy, iz] = 0.5 * (zp + zm); ubh[3, ix, iy, iz] = 0.5 * (zp - zm)
                    # Shift history with propagator
                    r1u = r1[0, ix, iy, iz]; r1b = r1[3, ix, iy, iz]
                    zp2 = (r1u + r1b) * pp; zm2 = (r1u - r1b) * pm
                    r2[0, ix, iy, iz] = 0.5 * (zp2 + zm2); r2[3, ix, iy, iz] = 0.5 * (zp2 - zm2)
                    zp1 = (fu0 + fb0) * pp; zm1 = (fu0 - fb0) * pm
                    r1[0, ix, iy, iz] = 0.5 * (zp1 + zm1); r1[3, ix, iy, iz] = 0.5 * (zp1 - zm1)

                    # Component 1 (y)
                    u_new = ubh[1, ix, iy, iz] + c0 * fu1 + c1 * r1[1, ix, iy, iz] + c2 * r2[1, ix, iy, iz]
                    b_new = ubh[4, ix, iy, iz] + c0 * fb1 + c1 * r1[4, ix, iy, iz] + c2 * r2[4, ix, iy, iz]
                    zp = (u_new + b_new) * pp; zm = (u_new - b_new) * pm
                    ubh[1, ix, iy, iz] = 0.5 * (zp + zm); ubh[4, ix, iy, iz] = 0.5 * (zp - zm)
                    r1u = r1[1, ix, iy, iz]; r1b = r1[4, ix, iy, iz]
                    zp2 = (r1u + r1b) * pp; zm2 = (r1u - r1b) * pm
                    r2[1, ix, iy, iz] = 0.5 * (zp2 + zm2); r2[4, ix, iy, iz] = 0.5 * (zp2 - zm2)
                    zp1 = (fu1 + fb1) * pp; zm1 = (fu1 - fb1) * pm
                    r1[1, ix, iy, iz] = 0.5 * (zp1 + zm1); r1[4, ix, iy, iz] = 0.5 * (zp1 - zm1)

                    # Component 2 (z)
                    u_new = ubh[2, ix, iy, iz] + c0 * fu2 + c1 * r1[2, ix, iy, iz] + c2 * r2[2, ix, iy, iz]
                    b_new = ubh[5, ix, iy, iz] + c0 * fb2 + c1 * r1[5, ix, iy, iz] + c2 * r2[5, ix, iy, iz]
                    zp = (u_new + b_new) * pp; zm = (u_new - b_new) * pm
                    ubh[2, ix, iy, iz] = 0.5 * (zp + zm); ubh[5, ix, iy, iz] = 0.5 * (zp - zm)
                    r1u = r1[2, ix, iy, iz]; r1b = r1[5, ix, iy, iz]
                    zp2 = (r1u + r1b) * pp; zm2 = (r1u - r1b) * pm
                    r2[2, ix, iy, iz] = 0.5 * (zp2 + zm2); r2[5, ix, iy, iz] = 0.5 * (zp2 - zm2)
                    zp1 = (fu2 + fb2) * pp; zm1 = (fu2 - fb2) * pm
                    r1[2, ix, iy, iz] = 0.5 * (zp1 + zm1); r1[5, ix, iy, iz] = 0.5 * (zp1 - zm1)


class IncompressibleMHDSolver:
    """3D pseudospectral strictly incompressible hyper-visco-resistive guide-field MHD solver."""

    def __init__(self, Nx, Ny, Nz, B0=2.0, nu3=2.5e-12, fd=0,
                 dt=0.02, workers=16, seed=42, forcing="K", eps_inj=4.5e-5,
                 dtype="float64", use_numba=True):
        self.Nx, self.Ny, self.Nz = int(Nx), int(Ny), int(Nz)
        self.Nzh = self.Nz // 2 + 1
        self.B0 = float(B0)
        self.nu3 = float(nu3)
        self.fd = int(fd)
        self.dt = float(dt)
        self.workers = int(workers)
        self.seed = int(seed)
        self.forcing = str(forcing).upper()
        self.eps_inj = float(eps_inj)
        self.dtype_name = str(dtype)
        self.rdtype = np.float32 if self.dtype_name == "float32" else np.float64
        self.cdtype = np.complex64 if self.dtype_name == "float32" else np.complex128
        self.use_numba = bool(use_numba and HAS_NUMBA)
        self.rng = np.random.default_rng(self.seed)

        self.kx = np.fft.fftfreq(self.Nx, d=1.0 / self.Nx).astype(np.float64)
        self.ky = np.fft.fftfreq(self.Ny, d=1.0 / self.Ny).astype(np.float64)
        self.kz = np.fft.rfftfreq(self.Nz, d=1.0 / self.Nz).astype(np.float64)
        self.kx3 = self.kx[:, None, None]
        self.ky3 = self.ky[None, :, None]
        self.kz3 = self.kz[None, None, :]
        self.k2 = self.kx3 ** 2 + self.ky3 ** 2 + self.kz3 ** 2
        self.inv_k2 = np.where(self.k2 > 0.0, 1.0 / np.where(self.k2 > 0.0, self.k2, 1.0), 0.0)

        self.dealias = (
            (np.abs(self.kx3) < self.Nx / 3.0) &
            (np.abs(self.ky3) < self.Ny / 3.0) &
            (np.abs(self.kz3) < self.Nz / 3.0)
        )
        self.dealias[0, 0, 0] = False

        if self.fd == 0:
            self.k6 = self.k2 ** 3
        else:
            dx = 2.0 * np.pi / self.Nx
            dy = 2.0 * np.pi / self.Ny
            dz = 2.0 * np.pi / self.Nz
            sx = (2.0 / dx) * np.sin(0.5 * self.kx3 * dx)
            sy = (2.0 / dy) * np.sin(0.5 * self.ky3 * dy)
            sz = (2.0 / dz) * np.sin(0.5 * self.kz3 * dz)
            self.k6 = (sx ** 2 + sy ** 2 + sz ** 2) ** 3

        damp = np.exp(-self.nu3 * self.k6 * self.dt) * self.dealias
        ang = self.kz3 * self.B0 * self.dt
        self.prop_p = (damp * np.exp(1j * ang)).astype(self.cdtype)
        self.prop_m = (damp * np.exp(-1j * ang)).astype(self.cdtype)
        self.pp_r = np.ascontiguousarray(self.prop_p.real)
        self.pp_i = np.ascontiguousarray(self.prop_p.imag)
        self.pm_r = np.ascontiguousarray(self.prop_m.real)
        self.pm_i = np.ascontiguousarray(self.prop_m.imag)
        self.kx_r = self.kx.astype(self.rdtype)
        self.ky_r = self.ky.astype(self.rdtype)
        self.kz_r = self.kz.astype(self.rdtype)
        self.inv_k2_r = self.inv_k2.astype(self.rdtype)

        # Contiguous state [0:3]=uh, [3:6]=bh to eliminate pack copy
        shape_ub = (6, self.Nx, self.Ny, self.Nzh)
        self.ubh = np.zeros(shape_ub, dtype=self.cdtype)
        self.uh = self.ubh[0:3]
        self.bh = self.ubh[3:6]
        self.r1 = np.zeros(shape_ub, dtype=self.cdtype)
        self.r2 = np.zeros(shape_ub, dtype=self.cdtype)
        self._S_buf = np.empty((9, self.Nx, self.Ny, self.Nz), dtype=self.rdtype)
        self._stage = 0
        self.t = 0.0
        self.last_W_f = 0.0

        self.kmag = np.sqrt(self.k2)
        self.kb = np.rint(self.kmag).astype(np.int32)
        self.kperp = np.sqrt(self.kx3 ** 2 + self.ky3 ** 2)
        self.kpb = np.rint(self.kperp).astype(np.int32)
        self.kmax = self.Nx // 2 + 1
        wz = np.full(self.Nzh, 2.0, dtype=np.float64)
        wz[0] = 1.0
        if self.Nz % 2 == 0:
            wz[-1] = 1.0
        self.Ntot = float(self.Nx * self.Ny * self.Nz)
        self.wfac = (1.0 / (self.Ntot * self.Ntot)) * wz[None, None, :]

        # Solenoidal forcing shell 1.0 <= |k| <= 2.01 (mean |k| = 1.53)
        self.f_modes, self.f_basis = [], []
        for ix, kxv in enumerate(self.kx):
            for iy, kyv in enumerate(self.ky):
                for iz, kzv in enumerate(self.kz):
                    km = np.sqrt(kxv * kxv + kyv * kyv + kzv * kzv)
                    if 1.0 <= km <= 2.01:
                        if kzv == 0.0 and ((kxv < 0.0) or (kxv == 0.0 and kyv <= 0.0)):
                            continue
                        kv = np.array([kxv, kyv, kzv], dtype=np.float64) / km
                        ref = np.array([0.0, 0.0, 1.0]) if abs(kv[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
                        e1 = np.cross(kv, ref)
                        e1 /= np.linalg.norm(e1)
                        e2 = np.cross(kv, e1)
                        self.f_modes.append((ix, iy, iz))
                        self.f_basis.append((e1, e2))

    def _eval_nl_numpy(self, uh, bh):
        s_xyz = (self.Nx, self.Ny, self.Nz)
        ax = (-3, -2, -1)
        w = self.workers
        rf = irfftn(self.ubh, s=s_xyz, axes=ax, workers=w)
        u_r, b_r = rf[0:3], rf[3:6]
        S = self._S_buf
        S[0] = u_r[0] * u_r[0] - b_r[0] * b_r[0]
        S[1] = u_r[1] * u_r[1] - b_r[1] * b_r[1]
        S[2] = u_r[2] * u_r[2] - b_r[2] * b_r[2]
        S[3] = u_r[0] * u_r[1] - b_r[0] * b_r[1]
        S[4] = u_r[0] * u_r[2] - b_r[0] * b_r[2]
        S[5] = u_r[1] * u_r[2] - b_r[1] * b_r[2]
        S[6] = u_r[1] * b_r[2] - u_r[2] * b_r[1]
        S[7] = u_r[2] * b_r[0] - u_r[0] * b_r[2]
        S[8] = u_r[0] * b_r[1] - u_r[1] * b_r[0]
        Sh = rfftn(S, axes=ax, workers=w)
        kx = self.kx_r[:, None, None]; ky = self.ky_r[None, :, None]; kz = self.kz_r[None, None, :]
        fu = np.empty_like(uh); fb = np.empty_like(bh)
        fu[0] = -1j * (kx * Sh[0] + ky * Sh[3] + kz * Sh[4])
        fu[1] = -1j * (kx * Sh[3] + ky * Sh[1] + kz * Sh[5])
        fu[2] = -1j * (kx * Sh[4] + ky * Sh[5] + kz * Sh[2])
        kdf = (kx * fu[0] + ky * fu[1] + kz * fu[2]) * self.inv_k2_r
        fu[0] -= kx * kdf; fu[1] -= ky * kdf; fu[2] -= kz * kdf
        fb[0] = 1j * (ky * Sh[8] - kz * Sh[7])
        fb[1] = 1j * (kz * Sh[6] - kx * Sh[8])
        fb[2] = 1j * (kx * Sh[7] - ky * Sh[6])
        fu *= self.dealias; fb *= self.dealias
        return fu, fb

    def _apply_forcing(self):
        if self.eps_inj <= 0.0:
            self.last_W_f = 0.0
            return
        nm = len(self.f_modes)
        sig = self.Ntot * np.sqrt(self.eps_inj * self.dt / (4.0 * nm))
        re = self.rng.standard_normal((nm, 2))
        im = self.rng.standard_normal((nm, 2))
        target = self.uh if self.forcing == "K" else self.bh
        dE = 0.0
        for m, (ix, iy, iz) in enumerate(self.f_modes):
            e1, e2 = self.f_basis[m]
            vec = (sig * (re[m, 0] + 1j * im[m, 0]) * e1 +
                   sig * (re[m, 1] + 1j * im[m, 1]) * e2).astype(self.cdtype)
            old = target[:, ix, iy, iz].astype(np.complex128)
            target[:, ix, iy, iz] += vec
            new = target[:, ix, iy, iz].astype(np.complex128)
            wfac_m = self.wfac[0, 0, iz]
            if iz == 0:
                ix2 = (-ix) % self.Nx
                iy2 = (-iy) % self.Ny
                old2 = target[:, ix2, iy2, 0].astype(np.complex128)
                target[:, ix2, iy2, 0] += np.conj(vec)
                new2 = target[:, ix2, iy2, 0].astype(np.complex128)
                dE += 0.5 * wfac_m * (
                    float(np.sum(np.abs(new) ** 2) - np.sum(np.abs(old) ** 2)) +
                    float(np.sum(np.abs(new2) ** 2) - np.sum(np.abs(old2) ** 2))
                )
            else:
                dE += 0.5 * wfac_m * float(np.sum(np.abs(new) ** 2) - np.sum(np.abs(old) ** 2))
        self.uh[:, 0, 0, 0] = 0.0j
        self.bh[:, 0, 0, 0] = 0.0j
        self.last_W_f = dE / self.dt

    def step(self):
        if self.use_numba:
            s_xyz = (self.Nx, self.Ny, self.Nz)
            ax = (-3, -2, -1)
            rf = irfftn(self.ubh, s=s_xyz, axes=ax, workers=self.workers)
            _realspace_stress_emf_inplace(rf, self._S_buf)
            Sh = rfftn(self._S_buf, axes=ax, workers=self.workers)
            if self.dtype_name == "float32":
                ubh_r = self.ubh.view(np.float32).reshape(6, self.Nx, self.Ny, self.Nzh, 2)
                r1_r = self.r1.view(np.float32).reshape(6, self.Nx, self.Ny, self.Nzh, 2)
                r2_r = self.r2.view(np.float32).reshape(6, self.Nx, self.Ny, self.Nzh, 2)
                Sh_r = Sh.view(np.float32).reshape(9, self.Nx, self.Ny, self.Nzh, 2)
                _fused_ab3_prop_incomp_f32(
                    ubh_r, r1_r, r2_r, Sh_r,
                    self.kx_r, self.ky_r, self.kz_r, self.inv_k2_r,
                    self.dealias, self.pp_r, self.pp_i, self.pm_r, self.pm_i,
                    self._stage, self.dt,
                )
            else:
                _fused_ab3_prop_incomp(
                    self.ubh, self.r1, self.r2, Sh,
                    self.kx_r, self.ky_r, self.kz_r, self.inv_k2_r,
                    self.dealias, self.prop_p, self.prop_m,
                    self._stage, self.rdtype(self.dt),
                )
            if self._stage < 2:
                self._stage += 1
        else:
            fu0, fb0 = self._eval_nl_numpy(self.uh, self.bh)
            def _prop_np(u, b):
                zp = (u + b) * self.prop_p; zm = (u - b) * self.prop_m
                return self.rdtype(0.5) * (zp + zm), self.rdtype(0.5) * (zp - zm)
            if self._stage == 0:
                self.uh[:] += self.rdtype(self.dt) * fu0
                self.bh[:] += self.rdtype(self.dt) * fb0
                self.uh[:], self.bh[:] = _prop_np(self.uh, self.bh)
                self.r1[0:3], self.r1[3:6] = _prop_np(fu0, fb0)
                self._stage = 1
            elif self._stage == 1:
                c0, c1 = self.rdtype(1.5 * self.dt), self.rdtype(-0.5 * self.dt)
                self.uh[:] += c0 * fu0 + c1 * self.r1[0:3]
                self.bh[:] += c0 * fb0 + c1 * self.r1[3:6]
                self.uh[:], self.bh[:] = _prop_np(self.uh, self.bh)
                self.r2[0:3], self.r2[3:6] = _prop_np(self.r1[0:3], self.r1[3:6])
                self.r1[0:3], self.r1[3:6] = _prop_np(fu0, fb0)
                self._stage = 2
            else:
                c0 = self.rdtype((23.0 / 12.0) * self.dt)
                c1 = self.rdtype(-(16.0 / 12.0) * self.dt)
                c2 = self.rdtype((5.0 / 12.0) * self.dt)
                self.uh[:] += c0 * fu0 + c1 * self.r1[0:3] + c2 * self.r2[0:3]
                self.bh[:] += c0 * fb0 + c1 * self.r1[3:6] + c2 * self.r2[3:6]
                self.uh[:], self.bh[:] = _prop_np(self.uh, self.bh)
                self.r2[0:3], self.r2[3:6] = _prop_np(self.r1[0:3], self.r1[3:6])
                self.r1[0:3], self.r1[3:6] = _prop_np(fu0, fb0)

        self._apply_forcing()
        self.t += self.dt

    def save_checkpoint(self, path):
        np.savez(
            path,
            uh=self.uh.astype(np.complex128), bh=self.bh.astype(np.complex128),
            Nx=self.Nx, Ny=self.Ny, Nz=self.Nz, t=self.t,
            B0=self.B0, nu3=self.nu3, fd=self.fd,
        )

    def load_or_prolongate(self, path):
        ck = np.load(path)
        uh_s, bh_s = ck["uh"], ck["bh"]
        sNx, sNy, sNz = int(ck["Nx"]), int(ck["Ny"]), int(ck["Nz"])
        sNzh = sNz // 2 + 1
        scale = float(self.Nx * self.Ny * self.Nz) / float(sNx * sNy * sNz)
        self.ubh.fill(0.0j)
        hx = min(sNx, self.Nx) // 2
        hy = min(sNy, self.Ny) // 2
        hz = min(sNzh, self.Nzh)
        for xs, xd in [(slice(0, hx), slice(0, hx)), (slice(sNx - hx + 1, sNx), slice(self.Nx - hx + 1, self.Nx))]:
            for ys, yd in [(slice(0, hy), slice(0, hy)), (slice(sNy - hy + 1, sNy), slice(self.Ny - hy + 1, self.Ny))]:
                self.uh[:, xd, yd, :hz] = (uh_s[:, xs, ys, :hz] * scale).astype(self.cdtype)
                self.bh[:, xd, yd, :hz] = (bh_s[:, xs, ys, :hz] * scale).astype(self.cdtype)
        # Enforce strict solenoidal projection
        uh64 = self.uh.astype(np.complex128)
        bh64 = self.bh.astype(np.complex128)
        kdu = (self.kx3 * uh64[0] + self.ky3 * uh64[1] + self.kz3 * uh64[2]) * self.inv_k2
        uh64[0] -= self.kx3 * kdu; uh64[1] -= self.ky3 * kdu; uh64[2] -= self.kz3 * kdu
        kdb = (self.kx3 * bh64[0] + self.ky3 * bh64[1] + self.kz3 * bh64[2]) * self.inv_k2
        bh64[0] -= self.kx3 * kdb; bh64[1] -= self.ky3 * kdb; bh64[2] -= self.kz3 * kdb
        self.uh[:] = (uh64 * self.dealias).astype(self.cdtype)
        self.bh[:] = (bh64 * self.dealias).astype(self.cdtype)
        self.r1.fill(0.0j); self.r2.fill(0.0j)
        self.t = float(ck["t"])
        self._stage = 0

    def diagnostics(self, compute_flux=False):
        uh64 = self.uh.astype(np.complex128)
        bh64 = self.bh.astype(np.complex128)
        pu = (np.abs(uh64[0]) ** 2 + np.abs(uh64[1]) ** 2 + np.abs(uh64[2]) ** 2) * self.wfac
        pb = (np.abs(bh64[0]) ** 2 + np.abs(bh64[1]) ** 2 + np.abs(bh64[2]) ** 2) * self.wfac

        kb = self.kb.ravel()
        kmax = self.kmax
        Eu = 0.5 * np.bincount(kb, weights=pu.ravel(), minlength=kmax)[:kmax]
        Eb = 0.5 * np.bincount(kb, weights=pb.ravel(), minlength=kmax)[:kmax]
        zeros = np.zeros(kmax, dtype=np.float64)
        Du = self.nu3 * np.bincount(kb, weights=(self.k6 * pu).ravel(), minlength=kmax)[:kmax]
        Db = self.nu3 * np.bincount(kb, weights=(self.k6 * pb).ravel(), minlength=kmax)[:kmax]

        kb2d = self.kb[:, :, 0].ravel()
        Eu_2d = 0.5 * np.bincount(kb2d, weights=pu[:, :, 0].ravel(), minlength=kmax)[:kmax]
        Eb_2d = 0.5 * np.bincount(kb2d, weights=pb[:, :, 0].ravel(), minlength=kmax)[:kmax]
        Eu_3d = np.maximum(0.0, Eu - Eu_2d)
        Eb_3d = np.maximum(0.0, Eb - Eb_2d)

        kpb2d = self.kpb[:, :, 0].ravel()
        Eu_kp = 0.5 * np.bincount(kpb2d, weights=np.sum(pu, axis=2).ravel(), minlength=kmax)[:kmax]
        Eb_kp = 0.5 * np.bincount(kpb2d, weights=np.sum(pb, axis=2).ravel(), minlength=kmax)[:kmax]
        pu_3d_xy = np.sum(pu[:, :, 1:], axis=2)
        pb_3d_xy = np.sum(pb[:, :, 1:], axis=2)
        kz2_3d = (self.kz3[:, :, 1:] ** 2)
        kz2u_xy = np.sum(kz2_3d * pu[:, :, 1:], axis=2)
        kz2b_xy = np.sum(kz2_3d * pb[:, :, 1:], axis=2)
        Eu3d_kp = 0.5 * np.bincount(kpb2d, weights=pu_3d_xy.ravel(), minlength=kmax)[:kmax]
        Eb3d_kp = 0.5 * np.bincount(kpb2d, weights=pb_3d_xy.ravel(), minlength=kmax)[:kmax]
        kz2u_kp = 0.5 * np.bincount(kpb2d, weights=kz2u_xy.ravel(), minlength=kmax)[:kmax]
        kz2b_kp = 0.5 * np.bincount(kpb2d, weights=kz2b_xy.ravel(), minlength=kmax)[:kmax]

        E_kin = float(np.sum(Eu))
        E_mag = float(np.sum(Eb))
        eps_u = float(np.sum(Du))
        eps_b = float(np.sum(Db))
        k_arr = np.arange(kmax, dtype=np.float64)
        kd_lim = self.Nx // 3 + 1
        kDu = float(np.sum(k_arr[1:kd_lim] * Du[1:kd_lim]) / max(np.sum(Du[1:kd_lim]), 1e-30))
        kDb = float(np.sum(k_arr[1:kd_lim] * Db[1:kd_lim]) / max(np.sum(Db[1:kd_lim]), 1e-30))

        Pi_tot = None
        if compute_flux:
            fu, fb = self._eval_nl_numpy(self.uh, self.bh)
            fu64, fb64 = fu.astype(np.complex128), fb.astype(np.complex128)
            Tu = np.real(np.conj(uh64[0]) * fu64[0] + np.conj(uh64[1]) * fu64[1] + np.conj(uh64[2]) * fu64[2]) * self.wfac
            Tb = np.real(np.conj(bh64[0]) * fb64[0] + np.conj(bh64[1]) * fb64[1] + np.conj(bh64[2]) * fb64[2]) * self.wfac
            T_shell = np.bincount(kb, weights=(Tu + Tb).ravel(), minlength=kmax)[:kmax]
            Pi_tot = -np.cumsum(T_shell)

        return {
            "Eu": Eu, "Eb": Eb, "Es": zeros, "Eu_sol": Eu, "Eu_comp": zeros,
            "Du": Du, "Db": Db, "Ds": zeros,
            "Eu_2d": Eu_2d, "Eu_3d": Eu_3d, "Eb_2d": Eb_2d, "Eb_3d": Eb_3d,
            "Eu_kp": Eu_kp, "Eb_kp": Eb_kp, "Eu3d_kp": Eu3d_kp, "Eb3d_kp": Eb3d_kp,
            "kz2u_kp": kz2u_kp, "kz2b_kp": kz2b_kp,
            "Pi_tot": Pi_tot,
            "E_kin": E_kin, "E_mag": E_mag, "E_int": 0.0,
            "RA": E_kin / max(E_mag, 1e-30),
            "eps_u": eps_u, "eps_b": eps_b, "eps_s": 0.0,
            "kDu": kDu, "kDb": kDb,
            "f2d_u": float(np.sum(Eu_2d)) / max(E_kin, 1e-30),
            "f2d_b": float(np.sum(Eb_2d)) / max(E_mag, 1e-30),
            "Ec_over_Es": 0.0,
            "urms": float(np.sqrt(2.0 * E_kin)),
            "brms": float(np.sqrt(2.0 * E_mag)),
            "drho_rms": 0.0,
        }


def run_simulation(args):
    t_wall0 = time.perf_counter()
    sol = IncompressibleMHDSolver(
        Nx=args.nx, Ny=args.ny, Nz=args.nz,
        B0=args.B0, nu3=args.nu3, fd=args.fd,
        dt=args.dt, workers=args.workers, seed=args.seed,
        forcing=args.forcing, eps_inj=args.eps_inj,
        dtype=args.dtype, use_numba=(not args.no_numba),
    )
    if args.init_from:
        sol.load_or_prolongate(args.init_from)
        print(f"[{args.name}] Prolonged from {args.init_from} at t={sol.t:.2f}", flush=True)

    t_start = sol.t
    t_avg_start = t_start + args.t_transient
    t_end = t_start + args.t_run
    n_steps = int(round(args.t_run / args.dt))
    diag_every = max(1, int(round(args.diag_dt / args.dt)))
    avg_every = max(1, int(round(args.avg_dt / args.dt)))

    ts_keys = ["t", "E_kin", "E_mag", "E_int", "RA", "eps_u", "eps_b", "eps_s",
               "W_f", "kDu", "kDb", "f2d_u", "f2d_b", "Ec_over_Es", "urms", "brms", "drho_rms"]
    ts = {k: [] for k in ts_keys}

    spec_keys = ["Eu", "Eb", "Es", "Eu_sol", "Eu_comp", "Du", "Db", "Ds",
                 "Eu_2d", "Eu_3d", "Eb_2d", "Eb_3d",
                 "Eu_kp", "Eb_kp", "Eu3d_kp", "Eb3d_kp", "kz2u_kp", "kz2b_kp", "Pi_tot"]
    acc = {k: np.zeros(sol.kmax, dtype=np.float64) for k in spec_keys}
    acc_h1 = {k: np.zeros(sol.kmax, dtype=np.float64) for k in ["Eu", "Eb", "Du", "Db"]}
    acc_h2 = {k: np.zeros(sol.kmax, dtype=np.float64) for k in ["Eu", "Eb", "Du", "Db"]}
    t_mid = t_avg_start + 0.5 * (t_end - t_avg_start)
    navg = navg_h1 = navg_h2 = 0
    wf_accum = 0.0
    wf_count = 0

    print(f"[{args.name}] Starting incompressible MHD ({args.nx}x{args.ny}x{args.nz}, nu3={args.nu3:.2e}, "
          f"fd={args.fd}, forcing={args.forcing}, dt={args.dt}, steps={n_steps}, dtype={args.dtype}, numba={sol.use_numba})", flush=True)

    for step in range(1, n_steps + 1):
        sol.step()
        wf_accum += sol.last_W_f
        wf_count += 1
        do_diag = (step % diag_every == 0) or (step == n_steps)
        do_avg = (sol.t >= t_avg_start - 1e-9) and ((step % avg_every == 0) or (step == n_steps))
        if do_diag or do_avg:
            d = sol.diagnostics(compute_flux=do_avg)
            if do_diag:
                ts["t"].append(sol.t)
                for k in ts_keys[1:]:
                    if k == "W_f":
                        ts["W_f"].append(wf_accum / max(wf_count, 1))
                    else:
                        ts[k].append(d[k])
                wf_accum = 0.0
                wf_count = 0
            if do_avg:
                for k in spec_keys:
                    acc[k] += d[k]
                navg += 1
                if sol.t <= t_mid + 1e-9:
                    for k in ["Eu", "Eb", "Du", "Db"]:
                        acc_h1[k] += d[k]
                    navg_h1 += 1
                else:
                    for k in ["Eu", "Eb", "Du", "Db"]:
                        acc_h2[k] += d[k]
                    navg_h2 += 1
        if step % max(1, n_steps // 10) == 0 or step == n_steps:
            elapsed = time.perf_counter() - t_wall0
            d_now = sol.diagnostics(compute_flux=False)
            print(f"[{args.name}] step {step}/{n_steps} t={sol.t:.2f} ({elapsed:.1f}s): "
                  f"E_k={d_now['E_kin']:.3e} E_b={d_now['E_mag']:.3e} R_A={d_now['RA']:.2f} "
                  f"eps_u={d_now['eps_u']:.2e} eps_b={d_now['eps_b']:.2e} "
                  f"kDu={d_now['kDu']:.2f} kDb={d_now['kDb']:.2f} f2du={d_now['f2d_u']:.3f}", flush=True)

    for k in spec_keys:
        acc[k] /= max(navg, 1)
    for k in ["Eu", "Eb", "Du", "Db"]:
        acc_h1[k] /= max(navg_h1, 1)
        acc_h2[k] /= max(navg_h2, 1)

    if args.save_ckpt:
        os.makedirs(os.path.dirname(os.path.abspath(args.save_ckpt)), exist_ok=True)
        sol.save_checkpoint(args.save_ckpt)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    meta = {
        "name": args.name,
        "solver": "incompressible",
        "Nx": args.nx, "Ny": args.ny, "Nz": args.nz,
        "B0": args.B0, "cs": float("inf"), "nu3": args.nu3, "fd": args.fd,
        "forcing": args.forcing, "eps_inj": args.eps_inj,
        "dt": args.dt, "dtype": args.dtype, "seed": args.seed,
        "init_from": args.init_from or "",
        "t_start": t_start, "t_avg_start": t_avg_start, "t_end": sol.t,
        "n_avg": navg, "n_avg_h1": navg_h1, "n_avg_h2": navg_h2,
        "wall_seconds": time.perf_counter() - t_wall0,
        "cmd": "python3 " + " ".join(shlex.quote(a) for a in sys.argv),
    }
    payload = {"meta_json": np.array(json.dumps(meta)), "k": np.arange(sol.kmax, dtype=np.float64)}
    for k in spec_keys:
        payload[k] = acc[k]
    for k in ["Eu", "Eb", "Du", "Db"]:
        payload[f"{k}_h1"] = acc_h1[k]
        payload[f"{k}_h2"] = acc_h2[k]
    for k in ts_keys:
        payload[f"ts_{k}"] = np.array(ts[k], dtype=np.float64)
    np.savez_compressed(args.out, **payload)
    print(f"[{args.name}] Saved diagnostics to {args.out} in {meta['wall_seconds']:.1f}s.", flush=True)


def parse_args():
    p = argparse.ArgumentParser(description="3D Incompressible Hyper-Visco-Resistive MHD Solver (run_incomp.py)")
    p.add_argument("--name", type=str, required=True)
    p.add_argument("--nx", type=int, default=128)
    p.add_argument("--ny", type=int, default=128)
    p.add_argument("--nz", type=int, default=16)
    p.add_argument("--B0", type=float, default=2.0)
    p.add_argument("--nu3", type=float, default=2.5e-12)
    p.add_argument("--fd", type=int, default=0, help="0=spectral k^6, 1=PENCIL 6th-order FD (nabla^2)^3")
    p.add_argument("--forcing", type=str, default="K", choices=["K", "M", "k", "m"])
    p.add_argument("--eps-inj", type=float, default=4.5e-5)
    p.add_argument("--dt", type=float, default=0.02)
    p.add_argument("--t-run", type=float, default=60.0)
    p.add_argument("--t-transient", type=float, default=20.0)
    p.add_argument("--diag-dt", type=float, default=1.0)
    p.add_argument("--avg-dt", type=float, default=1.0)
    p.add_argument("--workers", type=int, default=16)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--dtype", type=str, default="float64", choices=["float32", "float64"])
    p.add_argument("--init-from", type=str, default="")
    p.add_argument("--save-ckpt", type=str, default="")
    p.add_argument("--out", type=str, required=True)
    p.add_argument("--no-numba", action="store_true")
    return p.parse_args()


if __name__ == "__main__":
    run_simulation(parse_args())
