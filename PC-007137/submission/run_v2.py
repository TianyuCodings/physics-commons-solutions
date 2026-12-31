#!/usr/bin/env python3
"""
Production 3D pseudospectral isothermal hyper-visco-resistive guide-field MHD solver
(run_v2.py) for PC-007137 (Skalidis et al. 2026, A&A 713, A7; arXiv:2512.11973v2).

Governing equations on [0, 2*pi)^3 with rho_0 = 1, c_s = 1, B = B_0 e_z + b, s = ln(rho):
  ds/dt + div(u) = -(u . grad) s - nu_3 * k_tilde^6 s
  du/dt + c_s^2 grad(s) - (curl b) x B_0 e_z
        = u x (curl u) - grad(|u|^2 / 2) + e^{-s} (curl b) x b
          + (e^{-s} - 1) (curl b) x B_0 e_z - nu_3 * k_tilde^6 u + f_K
  db/dt - curl(u x B_0 e_z) = curl(u x b) - eta_3 * k_tilde^6 b + f_M

Numerical method:
  - 2/3-dealiased 3D Fourier pseudospectral discretization (float64 or float32).
  - Exact analytical integrating factor for all linear MHD waves (Alfven, fast & slow
    magnetosonic via closed-form Lagrange-Sylvester matrix exponential exp(i H dt))
    combined with exact spectral (-nu_3 k^6) or PENCIL 6th-order FD (-nu_3 k_tilde_6^6)
    hyperviscosity / hyperdiffusion (Pr_M = eta_3 / nu_3 = 1).
  - 3rd-order integrating-factor Adams-Bashforth (IF-AB3) for nonlinear terms, fused
    into a single cache-local Fourier pass when numba is available.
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
    def _prep_iffts_iso_inplace(state, kx, ky, kz, inp):
        _, Nx, Ny, Nzh = state.shape
        for ix in prange(Nx):
            kxv = kx[ix]
            for iy in range(Ny):
                kyv = ky[iy]
                for iz in range(Nzh):
                    kzv = kz[iz]
                    ux = state[0, ix, iy, iz]; uy = state[1, ix, iy, iz]; uz = state[2, ix, iy, iz]
                    bx = state[3, ix, iy, iz]; by = state[4, ix, iy, iz]; bz = state[5, ix, iy, iz]
                    sv = state[6, ix, iy, iz]
                    inp[0, ix, iy, iz] = ux; inp[1, ix, iy, iz] = uy; inp[2, ix, iy, iz] = uz
                    inp[3, ix, iy, iz] = 1j * (kyv * uz - kzv * uy)
                    inp[4, ix, iy, iz] = 1j * (kzv * ux - kxv * uz)
                    inp[5, ix, iy, iz] = 1j * (kxv * uy - kyv * ux)
                    inp[6, ix, iy, iz] = bx; inp[7, ix, iy, iz] = by; inp[8, ix, iy, iz] = bz
                    inp[9, ix, iy, iz] = 1j * (kyv * bz - kzv * by)
                    inp[10, ix, iy, iz] = 1j * (kzv * bx - kxv * bz)
                    inp[11, ix, iy, iz] = 1j * (kxv * by - kyv * bx)
                    inp[12, ix, iy, iz] = sv
                    inp[13, ix, iy, iz] = 1j * kxv * sv
                    inp[14, ix, iy, iz] = 1j * kyv * sv
                    inp[15, ix, iy, iz] = 1j * kzv * sv

    @njit(parallel=True, fastmath=False, cache=True)
    def _mean_exp_s(s_arr):
        Nx, Ny, Nz = s_arr.shape
        acc = 0.0
        for ix in prange(Nx):
            loc = 0.0
            for iy in range(Ny):
                for iz in range(Nz):
                    loc += np.exp(float(s_arr[ix, iy, iz]))
            acc += loc
        return acc / float(Nx * Ny * Nz)

    @njit(parallel=True, fastmath=False, cache=True)
    def _realspace_nl_iso_inplace(rf, B0, shift_s, nl_r):
        _, Nx, Ny, Nz = nl_r.shape
        for ix in prange(Nx):
            for iy in range(Ny):
                for iz in range(Nz):
                    ux = rf[0, ix, iy, iz]; uy = rf[1, ix, iy, iz]; uz = rf[2, ix, iy, iz]
                    wx = rf[3, ix, iy, iz]; wy = rf[4, ix, iy, iz]; wz = rf[5, ix, iy, iz]
                    bx = rf[6, ix, iy, iz]; by = rf[7, ix, iy, iz]; bz = rf[8, ix, iy, iz]
                    jx = rf[9, ix, iy, iz]; jy = rf[10, ix, iy, iz]; jz = rf[11, ix, iy, iz]
                    inv_rho = np.exp(-(float(rf[12, ix, iy, iz]) - shift_s))
                    inv_rho_m1 = inv_rho - 1.0
                    nl_r[0, ix, iy, iz] = (uy * wz - uz * wy) + inv_rho * (jy * bz - jz * by) + inv_rho_m1 * (jy * B0)
                    nl_r[1, ix, iy, iz] = (uz * wx - ux * wz) + inv_rho * (jz * bx - jx * bz) - inv_rho_m1 * (jx * B0)
                    nl_r[2, ix, iy, iz] = (ux * wy - uy * wx) + inv_rho * (jx * by - jy * bx)
                    nl_r[3, ix, iy, iz] = 0.5 * (ux * ux + uy * uy + uz * uz)
                    nl_r[4, ix, iy, iz] = uy * bz - uz * by
                    nl_r[5, ix, iy, iz] = uz * bx - ux * bz
                    nl_r[6, ix, iy, iz] = ux * by - uy * bx
                    nl_r[7, ix, iy, iz] = -(ux * rf[13, ix, iy, iz] + uy * rf[14, ix, iy, iz] + uz * rf[15, ix, iy, iz])

    @njit(fastmath=False, cache=True)
    def _apply_mode_precomp(ux, uy, uz, bx, by, bz, sv,
                            ekx, eky, ekz, eAx, eAy, eMx, eMy, eMz,
                            a, b, c0, ca, sa, p0, p1, p2, p3, d, cs):
        uA = eAx * ux + eAy * uy
        bA = eAx * bx + eAy * by
        uk = ekx * ux + eky * uy + ekz * uz
        uM = eMx * ux + eMy * uy + eMz * uz
        bM = eMx * bx + eMy * by + eMz * bz
        v3 = cs * sv
        nuA = ca * uA + 1j * sa * bA
        nbA = 1j * sa * uA + ca * bA
        h1_0 = a * bM - c0 * v3; h1_1 = b * bM; h1_2 = a * uk + b * uM; h1_3 = -c0 * uk
        h2_0 = a * h1_2 - c0 * h1_3; h2_1 = b * h1_2; h2_2 = a * h1_0 + b * h1_1; h2_3 = -c0 * h1_0
        h3_0 = a * h2_2 - c0 * h2_3; h3_1 = b * h2_2; h3_2 = a * h2_0 + b * h2_1; h3_3 = -c0 * h2_0
        nuk = p0 * uk + p2 * h2_0 + 1j * (p1 * h1_0 + p3 * h3_0)
        nuM = p0 * uM + p2 * h2_1 + 1j * (p1 * h1_1 + p3 * h3_1)
        nbM = p0 * bM + p2 * h2_2 + 1j * (p1 * h1_2 + p3 * h3_2)
        nv3 = p0 * v3 + p2 * h2_3 + 1j * (p1 * h1_3 + p3 * h3_3)
        return (
            d * (ekx * nuk + eMx * nuM + eAx * nuA),
            d * (eky * nuk + eMy * nuM + eAy * nuA),
            d * (ekz * nuk + eMz * nuM),
            d * (eMx * nbM + eAx * nbA),
            d * (eMy * nbM + eAy * nbA),
            d * (eMz * nbM),
            d * (nv3 / cs),
        )

    @njit(parallel=True, fastmath=False, cache=True)
    def _fused_ab3_prop_iso(state, r1, r2, nlh, kx, ky, kz, damp, dealias, B0, cs, dt, stage):
        _, Nx, Ny, Nzh = state.shape
        c2_b2 = cs * cs + B0 * B0
        four_c2b2 = 4.0 * cs * cs * B0 * B0
        if stage == 0:
            c0_ab = dt; c1_ab = 0.0; c2_ab = 0.0
        elif stage == 1:
            c0_ab = 1.5 * dt; c1_ab = -0.5 * dt; c2_ab = 0.0
        else:
            c0_ab = (23.0 / 12.0) * dt; c1_ab = -(16.0 / 12.0) * dt; c2_ab = (5.0 / 12.0) * dt

        for ix in prange(Nx):
            kxv = kx[ix]
            for iy in range(Ny):
                kyv = ky[iy]
                kp2 = kxv * kxv + kyv * kyv
                kp = np.sqrt(kp2)
                for iz in range(Nzh):
                    if not dealias[ix, iy, iz]:
                        for c in range(7):
                            state[c, ix, iy, iz] = 0.0j
                            r1[c, ix, iy, iz] = 0.0j
                            r2[c, ix, iy, iz] = 0.0j
                        continue
                    kzv = kz[iz]
                    k2 = kp2 + kzv * kzv
                    if k2 == 0.0:
                        continue
                    k = np.sqrt(k2)
                    d = damp[ix, iy, iz]

                    n3 = complex(nlh[3, ix, iy, iz])
                    fu0 = complex(nlh[0, ix, iy, iz]) - 1j * kxv * n3
                    fu1 = complex(nlh[1, ix, iy, iz]) - 1j * kyv * n3
                    fu2 = complex(nlh[2, ix, iy, iz]) - 1j * kzv * n3
                    n4 = complex(nlh[4, ix, iy, iz]); n5 = complex(nlh[5, ix, iy, iz]); n6 = complex(nlh[6, ix, iy, iz])
                    fb0 = 1j * (kyv * n6 - kzv * n5)
                    fb1 = 1j * (kzv * n4 - kxv * n6)
                    fb2 = 1j * (kxv * n5 - kyv * n4)
                    fs0 = complex(nlh[7, ix, iy, iz])

                    r1_0 = complex(r1[0, ix, iy, iz]); r1_1 = complex(r1[1, ix, iy, iz]); r1_2 = complex(r1[2, ix, iy, iz])
                    r1_3 = complex(r1[3, ix, iy, iz]); r1_4 = complex(r1[4, ix, iy, iz]); r1_5 = complex(r1[5, ix, iy, iz])
                    r1_6 = complex(r1[6, ix, iy, iz])

                    u0 = complex(state[0, ix, iy, iz]) + c0_ab * fu0 + c1_ab * r1_0 + c2_ab * complex(r2[0, ix, iy, iz])
                    u1 = complex(state[1, ix, iy, iz]) + c0_ab * fu1 + c1_ab * r1_1 + c2_ab * complex(r2[1, ix, iy, iz])
                    u2 = complex(state[2, ix, iy, iz]) + c0_ab * fu2 + c1_ab * r1_2 + c2_ab * complex(r2[2, ix, iy, iz])
                    b0 = complex(state[3, ix, iy, iz]) + c0_ab * fb0 + c1_ab * r1_3 + c2_ab * complex(r2[3, ix, iy, iz])
                    b1 = complex(state[4, ix, iy, iz]) + c0_ab * fb1 + c1_ab * r1_4 + c2_ab * complex(r2[4, ix, iy, iz])
                    b2 = complex(state[5, ix, iy, iz]) + c0_ab * fb2 + c1_ab * r1_5 + c2_ab * complex(r2[5, ix, iy, iz])
                    s0 = complex(state[6, ix, iy, iz]) + c0_ab * fs0 + c1_ab * r1_6 + c2_ab * complex(r2[6, ix, iy, iz])

                    ang_a = kzv * B0 * dt
                    ca = np.cos(ang_a); sa = np.sin(ang_a)

                    if kp == 0.0:
                        ang_s = kzv * cs * dt
                        csa = np.cos(ang_s); ssa = np.sin(ang_s)
                        state[0, ix, iy, iz] = d * (ca * u0 + 1j * sa * b0)
                        state[3, ix, iy, iz] = d * (1j * sa * u0 + ca * b0)
                        state[1, ix, iy, iz] = d * (ca * u1 + 1j * sa * b1)
                        state[4, ix, iy, iz] = d * (1j * sa * u1 + ca * b1)
                        state[2, ix, iy, iz] = d * (csa * u2 - 1j * ssa * (cs * s0))
                        state[5, ix, iy, iz] = 0.0j
                        state[6, ix, iy, iz] = d * (-1j * ssa * u2 + csa * (cs * s0)) / cs
                        if stage >= 1:
                            r2[0, ix, iy, iz] = d * (ca * r1_0 + 1j * sa * r1_3)
                            r2[3, ix, iy, iz] = d * (1j * sa * r1_0 + ca * r1_3)
                            r2[1, ix, iy, iz] = d * (ca * r1_1 + 1j * sa * r1_4)
                            r2[4, ix, iy, iz] = d * (1j * sa * r1_1 + ca * r1_4)
                            r2[2, ix, iy, iz] = d * (csa * r1_2 - 1j * ssa * (cs * r1_6))
                            r2[5, ix, iy, iz] = 0.0j
                            r2[6, ix, iy, iz] = d * (-1j * ssa * r1_2 + csa * (cs * r1_6)) / cs
                        r1[0, ix, iy, iz] = d * (ca * fu0 + 1j * sa * fb0)
                        r1[3, ix, iy, iz] = d * (1j * sa * fu0 + ca * fb0)
                        r1[1, ix, iy, iz] = d * (ca * fu1 + 1j * sa * fb1)
                        r1[4, ix, iy, iz] = d * (1j * sa * fu1 + ca * fb1)
                        r1[2, ix, iy, iz] = d * (csa * fu2 - 1j * ssa * (cs * fs0))
                        r1[5, ix, iy, iz] = 0.0j
                        r1[6, ix, iy, iz] = d * (-1j * ssa * fu2 + csa * (cs * fs0)) / cs
                    else:
                        inv_k = 1.0 / k; inv_kp = 1.0 / kp; inv_kkp = inv_k * inv_kp
                        ekx = kxv * inv_k; eky = kyv * inv_k; ekz = kzv * inv_k
                        eAx = kyv * inv_kp; eAy = -kxv * inv_kp
                        eMx = kxv * kzv * inv_kkp; eMy = kyv * kzv * inv_kkp; eMz = -kp2 * inv_kkp
                        a = kp * B0; b = kzv * B0; c0 = k * cs
                        disc = np.sqrt(c2_b2 * c2_b2 - four_c2b2 * (kzv * kzv) / k2)
                        wf2 = 0.5 * k2 * (c2_b2 + disc)
                        ws2 = 0.5 * k2 * (c2_b2 - disc)
                        if ws2 < 0.0:
                            ws2 = 0.0
                        wf = np.sqrt(wf2); ws = np.sqrt(ws2)
                        inv_diff = 1.0 / (wf2 - ws2)
                        cwf = np.cos(wf * dt); cws = np.cos(ws * dt)
                        gf = np.sin(wf * dt) / wf
                        gs = (np.sin(ws * dt) / ws) if ws > 1e-12 else dt
                        p2 = (cwf - cws) * inv_diff; p0 = cws - p2 * ws2
                        p3 = (gf - gs) * inv_diff; p1 = gs - p3 * ws2

                        nu0, nu1, nu2, nb0, nb1, nb2, ns0 = _apply_mode_precomp(
                            u0, u1, u2, b0, b1, b2, s0,
                            ekx, eky, ekz, eAx, eAy, eMx, eMy, eMz,
                            a, b, c0, ca, sa, p0, p1, p2, p3, d, cs
                        )
                        state[0, ix, iy, iz] = nu0; state[1, ix, iy, iz] = nu1; state[2, ix, iy, iz] = nu2
                        state[3, ix, iy, iz] = nb0; state[4, ix, iy, iz] = nb1; state[5, ix, iy, iz] = nb2
                        state[6, ix, iy, iz] = ns0

                        if stage >= 1:
                            q0, q1, q2, q3, q4, q5, q6 = _apply_mode_precomp(
                                r1_0, r1_1, r1_2, r1_3, r1_4, r1_5, r1_6,
                                ekx, eky, ekz, eAx, eAy, eMx, eMy, eMz,
                                a, b, c0, ca, sa, p0, p1, p2, p3, d, cs
                            )
                            r2[0, ix, iy, iz] = q0; r2[1, ix, iy, iz] = q1; r2[2, ix, iy, iz] = q2
                            r2[3, ix, iy, iz] = q3; r2[4, ix, iy, iz] = q4; r2[5, ix, iy, iz] = q5
                            r2[6, ix, iy, iz] = q6

                        m0, m1, m2, m3, m4, m5, m6 = _apply_mode_precomp(
                            fu0, fu1, fu2, fb0, fb1, fb2, fs0,
                            ekx, eky, ekz, eAx, eAy, eMx, eMy, eMz,
                            a, b, c0, ca, sa, p0, p1, p2, p3, d, cs
                        )
                        r1[0, ix, iy, iz] = m0; r1[1, ix, iy, iz] = m1; r1[2, ix, iy, iz] = m2
                        r1[3, ix, iy, iz] = m3; r1[4, ix, iy, iz] = m4; r1[5, ix, iy, iz] = m5
                        r1[6, ix, iy, iz] = m6


class IsothermalMHDSolver:
    """3D pseudospectral isothermal hyper-visco-resistive guide-field MHD solver."""

    def __init__(self, Nx, Ny, Nz, B0=2.0, cs=1.0, nu3=2.5e-12, fd=0,
                 dt=0.02, workers=16, seed=42, forcing="K", eps_inj=4.5e-5,
                 dtype="float64", use_numba=True):
        self.Nx, self.Ny, self.Nz = int(Nx), int(Ny), int(Nz)
        self.Nzh = self.Nz // 2 + 1
        self.B0 = float(B0)
        self.cs = float(cs)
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

        self.damp = np.exp(-self.nu3 * self.k6 * self.dt)

        # Contiguous state: [0:3]=uh, [3:6]=bh, [6]=sh
        shape_st = (7, self.Nx, self.Ny, self.Nzh)
        self.state = np.zeros(shape_st, dtype=self.cdtype)
        self.uh = self.state[0:3]
        self.bh = self.state[3:6]
        self.sh = self.state[6]
        self.r1 = np.zeros(shape_st, dtype=self.cdtype)
        self.r2 = np.zeros(shape_st, dtype=self.cdtype)
        self._inp_buf = np.empty((16, self.Nx, self.Ny, self.Nzh), dtype=self.cdtype)
        self._nl_buf = np.empty((8, self.Nx, self.Ny, self.Nz), dtype=self.rdtype)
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

        if not self.use_numba:
            self._init_numpy_prop()

    def _init_numpy_prop(self):
        kp2 = self.kx3 ** 2 + self.ky3 ** 2
        kp = np.sqrt(kp2)
        k = np.sqrt(self.k2)
        safe_k = np.where(k > 0, k, 1.0)
        safe_kp = np.where(kp > 0, kp, 1.0)
        self._kp_pos = (kp > 0) & self.dealias
        self._kp_zero = (kp == 0) & (self.k2 > 0) & self.dealias
        self._ek = np.stack([self.kx3 / safe_k, self.ky3 / safe_k, self.kz3 / safe_k], axis=0)
        self._eA = np.stack([self.ky3 / safe_kp, -self.kx3 / safe_kp, np.zeros_like(safe_kp)], axis=0)
        self._eM = np.stack([
            self.kx3 * self.kz3 / (safe_k * safe_kp),
            self.ky3 * self.kz3 / (safe_k * safe_kp),
            -kp2 / (safe_k * safe_kp),
        ], axis=0)
        c2_b2 = self.cs ** 2 + self.B0 ** 2
        disc = np.sqrt(np.maximum(0.0, c2_b2 ** 2 - 4.0 * (self.cs * self.B0) ** 2 * (self.kz3 ** 2) / np.where(self.k2 > 0, self.k2, 1.0)))
        wf2 = 0.5 * self.k2 * (c2_b2 + disc)
        ws2 = np.maximum(0.0, 0.5 * self.k2 * (c2_b2 - disc))
        wf = np.sqrt(np.maximum(wf2, 1e-30))
        ws = np.sqrt(ws2)
        inv_diff = np.where(wf2 > ws2, 1.0 / np.where(wf2 > ws2, wf2 - ws2, 1.0), 0.0)
        cwf, cws = np.cos(wf * self.dt), np.cos(ws * self.dt)
        gf = np.sin(wf * self.dt) / wf
        gs = np.where(ws > 1e-12, np.sin(ws * self.dt) / np.where(ws > 1e-12, ws, 1.0), self.dt)
        self._p2 = (cwf - cws) * inv_diff
        self._p0 = cws - self._p2 * ws2
        self._p3 = (gf - gs) * inv_diff
        self._p1 = gs - self._p3 * ws2
        self._a = kp * self.B0
        self._b = self.kz3 * self.B0
        self._c0 = k * self.cs
        self._ca = np.cos(self.kz3 * self.B0 * self.dt)
        self._sa = np.sin(self.kz3 * self.B0 * self.dt)
        self._csa = np.cos(self.kz3 * self.cs * self.dt)
        self._ssa = np.sin(self.kz3 * self.cs * self.dt)

    def _prop_numpy(self, st):
        uh = st[0:3].astype(np.complex128)
        bh = st[3:6].astype(np.complex128)
        sh = st[6].astype(np.complex128)
        uA = self._eA[0] * uh[0] + self._eA[1] * uh[1]
        bA = self._eA[0] * bh[0] + self._eA[1] * bh[1]
        uk = self._ek[0] * uh[0] + self._ek[1] * uh[1] + self._ek[2] * uh[2]
        uM = self._eM[0] * uh[0] + self._eM[1] * uh[1] + self._eM[2] * uh[2]
        bM = self._eM[0] * bh[0] + self._eM[1] * bh[1] + self._eM[2] * bh[2]
        v3 = self.cs * sh
        nuA = self._ca * uA + 1j * self._sa * bA
        nbA = 1j * self._sa * uA + self._ca * bA
        a, b, c0 = self._a, self._b, self._c0
        h1_0 = a * bM - c0 * v3; h1_1 = b * bM; h1_2 = a * uk + b * uM; h1_3 = -c0 * uk
        h2_0 = a * h1_2 - c0 * h1_3; h2_1 = b * h1_2; h2_2 = a * h1_0 + b * h1_1; h2_3 = -c0 * h1_0
        h3_0 = a * h2_2 - c0 * h2_3; h3_1 = b * h2_2; h3_2 = a * h2_0 + b * h2_1; h3_3 = -c0 * h2_0
        nuk = self._p0 * uk + self._p2 * h2_0 + 1j * (self._p1 * h1_0 + self._p3 * h3_0)
        nuM = self._p0 * uM + self._p2 * h2_1 + 1j * (self._p1 * h1_1 + self._p3 * h3_1)
        nbM = self._p0 * bM + self._p2 * h2_2 + 1j * (self._p1 * h1_2 + self._p3 * h3_2)
        nv3 = self._p0 * v3 + self._p2 * h2_3 + 1j * (self._p1 * h1_3 + self._p3 * h3_3)

        out = np.zeros_like(st, dtype=np.complex128)
        m = self._kp_pos; d = self.damp
        out[0] = np.where(m, d * (self._ek[0] * nuk + self._eM[0] * nuM + self._eA[0] * nuA), 0.0j)
        out[1] = np.where(m, d * (self._ek[1] * nuk + self._eM[1] * nuM + self._eA[1] * nuA), 0.0j)
        out[2] = np.where(m, d * (self._ek[2] * nuk + self._eM[2] * nuM), 0.0j)
        out[3] = np.where(m, d * (self._eM[0] * nbM + self._eA[0] * nbA), 0.0j)
        out[4] = np.where(m, d * (self._eM[1] * nbM + self._eA[1] * nbA), 0.0j)
        out[5] = np.where(m, d * (self._eM[2] * nbM), 0.0j)
        out[6] = np.where(m, d * (nv3 / self.cs), 0.0j)
        mz = self._kp_zero
        if np.any(mz):
            out[0] = np.where(mz, d * (self._ca * uh[0] + 1j * self._sa * bh[0]), out[0])
            out[3] = np.where(mz, d * (1j * self._sa * uh[0] + self._ca * bh[0]), out[3])
            out[1] = np.where(mz, d * (self._ca * uh[1] + 1j * self._sa * bh[1]), out[1])
            out[4] = np.where(mz, d * (1j * self._sa * uh[1] + self._ca * bh[1]), out[4])
            out[2] = np.where(mz, d * (self._csa * uh[2] - 1j * self._ssa * (self.cs * sh)), out[2])
            out[6] = np.where(mz, d * (-1j * self._ssa * uh[2] + self._csa * (self.cs * sh)) / self.cs, out[6])
        return out.astype(self.cdtype)

    def _eval_nl_fields(self):
        s_xyz = (self.Nx, self.Ny, self.Nz)
        ax = (-3, -2, -1)
        w = self.workers
        if self.use_numba:
            _prep_iffts_iso_inplace(self.state, self.kx, self.ky, self.kz, self._inp_buf)
            rf = irfftn(self._inp_buf, s=s_xyz, axes=ax, workers=w)
            shift_s = float(np.log(_mean_exp_s(rf[12])))
            _realspace_nl_iso_inplace(rf, self.B0, shift_s, self._nl_buf)
            return rfftn(self._nl_buf, axes=ax, workers=w)

        kx, ky, kz = self.kx3, self.ky3, self.kz3
        inp = self._inp_buf
        inp[0:3] = self.uh
        inp[3] = (1j * (ky * self.uh[2] - kz * self.uh[1])).astype(self.cdtype)
        inp[4] = (1j * (kz * self.uh[0] - kx * self.uh[2])).astype(self.cdtype)
        inp[5] = (1j * (kx * self.uh[1] - ky * self.uh[0])).astype(self.cdtype)
        inp[6:9] = self.bh
        inp[9] = (1j * (ky * self.bh[2] - kz * self.bh[1])).astype(self.cdtype)
        inp[10] = (1j * (kz * self.bh[0] - kx * self.bh[2])).astype(self.cdtype)
        inp[11] = (1j * (kx * self.bh[1] - ky * self.bh[0])).astype(self.cdtype)
        inp[12] = self.sh
        inp[13] = (1j * kx * self.sh).astype(self.cdtype)
        inp[14] = (1j * ky * self.sh).astype(self.cdtype)
        inp[15] = (1j * kz * self.sh).astype(self.cdtype)
        rf = irfftn(inp, s=s_xyz, axes=ax, workers=w)
        u_r, w_r, b_r, j_r, s_r, ds_r = rf[0:3], rf[3:6], rf[6:9], rf[9:12], rf[12], rf[13:16]
        shift_s = float(np.log(np.mean(np.exp(s_r.astype(np.float64)))))
        inv_rho = np.exp(-(s_r.astype(np.float64) - shift_s)).astype(self.rdtype)
        inv_rho_m1 = inv_rho - self.rdtype(1.0)
        nl_r = self._nl_buf
        nl_r[0] = (u_r[1] * w_r[2] - u_r[2] * w_r[1]) + inv_rho * (j_r[1] * b_r[2] - j_r[2] * b_r[1]) + inv_rho_m1 * (j_r[1] * self.rdtype(self.B0))
        nl_r[1] = (u_r[2] * w_r[0] - u_r[0] * w_r[2]) + inv_rho * (j_r[2] * b_r[0] - j_r[0] * b_r[2]) - inv_rho_m1 * (j_r[0] * self.rdtype(self.B0))
        nl_r[2] = (u_r[0] * w_r[1] - u_r[1] * w_r[0]) + inv_rho * (j_r[0] * b_r[1] - j_r[1] * b_r[0])
        nl_r[3] = self.rdtype(0.5) * (u_r[0] ** 2 + u_r[1] ** 2 + u_r[2] ** 2)
        nl_r[4] = u_r[1] * b_r[2] - u_r[2] * b_r[1]
        nl_r[5] = u_r[2] * b_r[0] - u_r[0] * b_r[2]
        nl_r[6] = u_r[0] * b_r[1] - u_r[1] * b_r[0]
        nl_r[7] = -(u_r[0] * ds_r[0] + u_r[1] * ds_r[1] + u_r[2] * ds_r[2])
        return rfftn(nl_r, axes=ax, workers=w)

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
        self.state[:, 0, 0, 0] = 0.0j
        self.last_W_f = dE / self.dt

    def step(self):
        nlh = self._eval_nl_fields()
        if self.use_numba:
            _fused_ab3_prop_iso(
                self.state, self.r1, self.r2, nlh,
                self.kx, self.ky, self.kz, self.damp, self.dealias,
                self.B0, self.cs, self.dt, self._stage,
            )
            if self._stage < 2:
                self._stage += 1
        else:
            kx, ky, kz = self.kx3, self.ky3, self.kz3
            f0 = np.empty_like(self.state)
            f0[0] = (nlh[0] - 1j * kx * nlh[3]) * self.dealias
            f0[1] = (nlh[1] - 1j * ky * nlh[3]) * self.dealias
            f0[2] = (nlh[2] - 1j * kz * nlh[3]) * self.dealias
            f0[3] = (1j * (ky * nlh[6] - kz * nlh[5])) * self.dealias
            f0[4] = (1j * (kz * nlh[4] - kx * nlh[6])) * self.dealias
            f0[5] = (1j * (kx * nlh[5] - ky * nlh[4])) * self.dealias
            f0[6] = nlh[7] * self.dealias
            if self._stage == 0:
                self.state[:] += self.rdtype(self.dt) * f0
                self.state[:] = self._prop_numpy(self.state)
                self.r1[:] = self._prop_numpy(f0)
                self._stage = 1
            elif self._stage == 1:
                self.state[:] += self.rdtype(1.5 * self.dt) * f0 + self.rdtype(-0.5 * self.dt) * self.r1
                self.state[:] = self._prop_numpy(self.state)
                self.r2[:] = self._prop_numpy(self.r1)
                self.r1[:] = self._prop_numpy(f0)
                self._stage = 2
            else:
                self.state[:] += (
                    self.rdtype((23.0 / 12.0) * self.dt) * f0 +
                    self.rdtype(-(16.0 / 12.0) * self.dt) * self.r1 +
                    self.rdtype((5.0 / 12.0) * self.dt) * self.r2
                )
                self.state[:] = self._prop_numpy(self.state)
                self.r2[:] = self._prop_numpy(self.r1)
                self.r1[:] = self._prop_numpy(f0)

        self._apply_forcing()
        self.t += self.dt

    def save_checkpoint(self, path):
        np.savez(
            path,
            uh=self.uh.astype(np.complex128), bh=self.bh.astype(np.complex128),
            sh=self.sh.astype(np.complex128),
            Nx=self.Nx, Ny=self.Ny, Nz=self.Nz, t=self.t,
            B0=self.B0, cs=self.cs, nu3=self.nu3, fd=self.fd,
        )

    def load_or_prolongate(self, path):
        ck = np.load(path)
        uh_s, bh_s = ck["uh"], ck["bh"]
        sh_s = ck["sh"] if "sh" in ck else None
        sNx, sNy, sNz = int(ck["Nx"]), int(ck["Ny"]), int(ck["Nz"])
        sNzh = sNz // 2 + 1
        scale = float(self.Nx * self.Ny * self.Nz) / float(sNx * sNy * sNz)
        self.state.fill(0.0j)
        hx = min(sNx, self.Nx) // 2
        hy = min(sNy, self.Ny) // 2
        hz = min(sNzh, self.Nzh)
        for xs, xd in [(slice(0, hx), slice(0, hx)), (slice(sNx - hx + 1, sNx), slice(self.Nx - hx + 1, self.Nx))]:
            for ys, yd in [(slice(0, hy), slice(0, hy)), (slice(sNy - hy + 1, sNy), slice(self.Ny - hy + 1, self.Ny))]:
                self.uh[:, xd, yd, :hz] = (uh_s[:, xs, ys, :hz] * scale).astype(self.cdtype)
                self.bh[:, xd, yd, :hz] = (bh_s[:, xs, ys, :hz] * scale).astype(self.cdtype)
                if sh_s is not None:
                    self.sh[xd, yd, :hz] = (sh_s[xs, ys, :hz] * scale).astype(self.cdtype)
        self.state[:] *= self.dealias
        self.r1.fill(0.0j); self.r2.fill(0.0j)
        self.t = float(ck["t"])
        self._stage = 0

    def diagnostics(self, compute_flux=False):
        uh64 = self.uh.astype(np.complex128)
        bh64 = self.bh.astype(np.complex128)
        sh64 = self.sh.astype(np.complex128)
        pu = (np.abs(uh64[0]) ** 2 + np.abs(uh64[1]) ** 2 + np.abs(uh64[2]) ** 2) * self.wfac
        pb = (np.abs(bh64[0]) ** 2 + np.abs(bh64[1]) ** 2 + np.abs(bh64[2]) ** 2) * self.wfac
        ps = (np.abs(sh64) ** 2) * self.wfac

        kdu = self.kx3 * uh64[0] + self.ky3 * uh64[1] + self.kz3 * uh64[2]
        pu_comp = (np.abs(kdu) ** 2) * self.inv_k2 * self.wfac
        pu_sol = np.maximum(0.0, pu - pu_comp)

        kb = self.kb.ravel()
        kmax = self.kmax
        Eu = 0.5 * np.bincount(kb, weights=pu.ravel(), minlength=kmax)[:kmax]
        Eb = 0.5 * np.bincount(kb, weights=pb.ravel(), minlength=kmax)[:kmax]
        Es = 0.5 * (self.cs ** 2) * np.bincount(kb, weights=ps.ravel(), minlength=kmax)[:kmax]
        Eu_sol = 0.5 * np.bincount(kb, weights=pu_sol.ravel(), minlength=kmax)[:kmax]
        Eu_comp = 0.5 * np.bincount(kb, weights=pu_comp.ravel(), minlength=kmax)[:kmax]
        Du = self.nu3 * np.bincount(kb, weights=(self.k6 * pu).ravel(), minlength=kmax)[:kmax]
        Db = self.nu3 * np.bincount(kb, weights=(self.k6 * pb).ravel(), minlength=kmax)[:kmax]
        Ds = self.nu3 * (self.cs ** 2) * np.bincount(kb, weights=(self.k6 * ps).ravel(), minlength=kmax)[:kmax]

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
        E_int = float(np.sum(Es))
        E_sol = float(np.sum(Eu_sol))
        E_comp = float(np.sum(Eu_comp))
        eps_u = float(np.sum(Du))
        eps_b = float(np.sum(Db))
        eps_s = float(np.sum(Ds))
        k_arr = np.arange(kmax, dtype=np.float64)
        kd_lim = self.Nx // 3 + 1
        kDu = float(np.sum(k_arr[1:kd_lim] * Du[1:kd_lim]) / max(np.sum(Du[1:kd_lim]), 1e-30))
        kDb = float(np.sum(k_arr[1:kd_lim] * Db[1:kd_lim]) / max(np.sum(Db[1:kd_lim]), 1e-30))

        Pi_tot = None
        if compute_flux:
            nlh = self._eval_nl_fields().astype(np.complex128)
            kx, ky, kz = self.kx3, self.ky3, self.kz3
            fu0 = (nlh[0] - 1j * kx * nlh[3]) * self.dealias
            fu1 = (nlh[1] - 1j * ky * nlh[3]) * self.dealias
            fu2 = (nlh[2] - 1j * kz * nlh[3]) * self.dealias
            fb0 = (1j * (ky * nlh[6] - kz * nlh[5])) * self.dealias
            fb1 = (1j * (kz * nlh[4] - kx * nlh[6])) * self.dealias
            fb2 = (1j * (kx * nlh[5] - ky * nlh[4])) * self.dealias
            fs0 = nlh[7] * self.dealias
            Tu = np.real(np.conj(uh64[0]) * fu0 + np.conj(uh64[1]) * fu1 + np.conj(uh64[2]) * fu2) * self.wfac
            Tb = np.real(np.conj(bh64[0]) * fb0 + np.conj(bh64[1]) * fb1 + np.conj(bh64[2]) * fb2) * self.wfac
            Ts = (self.cs ** 2) * np.real(np.conj(sh64) * fs0) * self.wfac
            T_shell = np.bincount(kb, weights=(Tu + Tb + Ts).ravel(), minlength=kmax)[:kmax]
            Pi_tot = -np.cumsum(T_shell)

        return {
            "Eu": Eu, "Eb": Eb, "Es": Es, "Eu_sol": Eu_sol, "Eu_comp": Eu_comp,
            "Du": Du, "Db": Db, "Ds": Ds,
            "Eu_2d": Eu_2d, "Eu_3d": Eu_3d, "Eb_2d": Eb_2d, "Eb_3d": Eb_3d,
            "Eu_kp": Eu_kp, "Eb_kp": Eb_kp, "Eu3d_kp": Eu3d_kp, "Eb3d_kp": Eb3d_kp,
            "kz2u_kp": kz2u_kp, "kz2b_kp": kz2b_kp,
            "Pi_tot": Pi_tot,
            "E_kin": E_kin, "E_mag": E_mag, "E_int": E_int,
            "RA": E_kin / max(E_mag, 1e-30),
            "eps_u": eps_u, "eps_b": eps_b, "eps_s": eps_s,
            "kDu": kDu, "kDb": kDb,
            "f2d_u": float(np.sum(Eu_2d)) / max(E_kin, 1e-30),
            "f2d_b": float(np.sum(Eb_2d)) / max(E_mag, 1e-30),
            "Ec_over_Es": E_comp / max(E_sol, 1e-30),
            "urms": float(np.sqrt(2.0 * E_kin)),
            "brms": float(np.sqrt(2.0 * E_mag)),
            "drho_rms": float(np.sqrt(2.0 * E_int / max(self.cs ** 2, 1e-30))),
        }


def run_simulation(args):
    t_wall0 = time.perf_counter()
    sol = IsothermalMHDSolver(
        Nx=args.nx, Ny=args.ny, Nz=args.nz,
        B0=args.B0, cs=args.cs, nu3=args.nu3, fd=args.fd,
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

    print(f"[{args.name}] Starting isothermal MHD ({args.nx}x{args.ny}x{args.nz}, nu3={args.nu3:.2e}, "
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
        "solver": "isothermal",
        "Nx": args.nx, "Ny": args.ny, "Nz": args.nz,
        "B0": args.B0, "cs": args.cs, "nu3": args.nu3, "fd": args.fd,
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
    p = argparse.ArgumentParser(description="3D Isothermal Hyper-Visco-Resistive MHD Solver (run_v2.py)")
    p.add_argument("--name", type=str, required=True)
    p.add_argument("--nx", type=int, default=128)
    p.add_argument("--ny", type=int, default=128)
    p.add_argument("--nz", type=int, default=16)
    p.add_argument("--B0", type=float, default=2.0)
    p.add_argument("--cs", type=float, default=1.0)
    p.add_argument("--nu3", type=float, default=1.0e-10)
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
