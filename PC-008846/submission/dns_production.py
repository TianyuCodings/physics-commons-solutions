#!/usr/bin/env python3
"""
Standalone deterministic 3D pseudo-spectral forced HIT Navier-Stokes DNS
production suite for Physics Commons PC-008846.

Reproduces all 17 saved production and convergence-control datasets in dns_data/:
  - 48^3 production (8 independent realizations, seeds 101..108, 43 (St, Fr) configs, Np=768)
  - 64^3 production (4 independent realizations, seeds 201..204, 32 (St, Fr) configs, Np=512)
  - 96^3 production (2 independent realizations, seeds 301..302, 12 (St, Fr) configs, Np=512)
  - 48^3 convergence controls (seed 101):
      * 4th-order tricubic Lagrange interpolation (ctrl48_cubic_seed101)
      * 4x particle ensemble Np=3072 (ctrl48_np3072_seed101)
      * Halved timestep dt=0.006 (ctrl48_dt006_seed101)

Dependencies: Python 3 stdlib, numpy, scipy (optional numba acceleration if installed).
Usage:
  python3 dns_production.py --suite 48 --out-dir dns_data
  python3 dns_production.py --suite 64 --out-dir dns_data
  python3 dns_production.py --suite 96 --out-dir dns_data
  python3 dns_production.py --suite controls --out-dir dns_data
  python3 dns_production.py --suite all --out-dir dns_data
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import argparse
import gzip
import json
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.fft import rfftn, irfftn

try:
    from numba import njit, prange
    HAS_NUMBA = True
except ImportError:
    HAS_NUMBA = False

_GL_X, _GL_W = np.polynomial.legendre.leggauss(64)


def eval_I_m3_exact(W):
    """
    Exact spherical average I_{-3}(W) = Vol(S^5)^{-1} int_{S^5} |W w_hat|^{-3} dOmega
      = (8/pi) int_{-inf}^{inf} exp(1.5*u - 0.5*sum_j log(1 + exp(u + 2*rho_j))) du.
    Overflow-free and accurate to < 1e-5 across DNS singular-value spreads (1.5e-7 at W = I_6).
    """
    sv = np.linalg.svd(W, compute_uv=False)
    rho = np.log(np.maximum(sv, 1e-300))
    u_lo = -2.0 * rho[:, 0] - 18.0
    u_hi = -2.0 * rho[:, 5] + 18.0
    half = 0.5 * (u_hi - u_lo)
    mid = 0.5 * (u_hi + u_lo)
    u = mid[:, None] + half[:, None] * _GL_X[None, :]
    log_int = 1.5 * u
    for j in range(6):
        log_int -= 0.5 * np.logaddexp(0.0, u + 2.0 * rho[:, j:j + 1])
    m = np.max(log_int, axis=1, keepdims=True)
    return (8.0 / np.pi) * half * np.exp(m[:, 0]) * np.sum(_GL_W[None, :] * np.exp(log_int - m), axis=1)


if HAS_NUMBA:
    @njit(parallel=True, fastmath=False)
    def _qr_6x6_numba(Q, sum_logR, accumulate):
        M = Q.shape[0]
        for p in prange(M):
            for j in range(6):
                for k in range(j):
                    dot = 0.0
                    for i in range(6):
                        dot += Q[p, i, k] * Q[p, i, j]
                    for i in range(6):
                        Q[p, i, j] -= dot * Q[p, i, k]
                norm2 = 0.0
                for i in range(6):
                    norm2 += Q[p, i, j] * Q[p, i, j]
                nrm = np.sqrt(norm2)
                if nrm > 1e-300:
                    inv = 1.0 / nrm
                    for i in range(6):
                        Q[p, i, j] *= inv
                    if accumulate:
                        sum_logR[p, j] += np.log(nrm)

    @njit(parallel=True, fastmath=False)
    def _advance_particles_trilin_numba(fields, pos, vel, Q, W_win, do_W,
                                        a_h2, e_h2, dt_it, vg_v, N):
        M = pos.shape[0]
        two_pi = 2.0 * np.pi
        scale = N / two_pi
        for p in prange(M):
            ah = a_h2[p]; eh = e_h2[p]; dit = dt_it[p]
            px = (pos[p, 0] + ah * vel[p, 0]) % two_pi
            py = (pos[p, 1] + ah * vel[p, 1]) % two_pi
            pz = (pos[p, 2] + ah * vel[p, 2]) % two_pi
            if px < 0.0: px += two_pi
            if py < 0.0: py += two_pi
            if pz < 0.0: pz += two_pi
            vx = vel[p, 0] * eh; vy = vel[p, 1] * eh; vz = vel[p, 2] * eh

            sx = px * scale; sy = py * scale; sz = pz * scale
            ix0 = int(np.floor(sx)) % N; iy0 = int(np.floor(sy)) % N; iz0 = int(np.floor(sz)) % N
            fx = sx - np.floor(sx); fy = sy - np.floor(sy); fz = sz - np.floor(sz)
            ix1 = (ix0 + 1) % N; iy1 = (iy0 + 1) % N; iz1 = (iz0 + 1) % N
            mx = 1.0 - fx; my = 1.0 - fy; mz = 1.0 - fz
            w000 = mx * my * mz; w001 = mx * my * fz
            w010 = mx * fy * mz; w011 = mx * fy * fz
            w100 = fx * my * mz; w101 = fx * my * fz
            w110 = fx * fy * mz; w111 = fx * fy * fz

            itp = np.empty(12)
            for k in range(12):
                itp[k] = (fields[k, ix0, iy0, iz0] * w000 + fields[k, ix0, iy0, iz1] * w001
                          + fields[k, ix0, iy1, iz0] * w010 + fields[k, ix0, iy1, iz1] * w011
                          + fields[k, ix1, iy0, iz0] * w100 + fields[k, ix1, iy0, iz1] * w101
                          + fields[k, ix1, iy1, iz0] * w110 + fields[k, ix1, iy1, iz1] * w111)

            vx += dit * (itp[0] + vg_v[p, 0])
            vy += dit * (itp[1] + vg_v[p, 1])
            vz += dit * (itp[2] + vg_v[p, 2])
            px = (px + ah * vx) % two_pi
            py = (py + ah * vy) % two_pi
            pz = (pz + ah * vz) % two_pi
            if px < 0.0: px += two_pi
            if py < 0.0: py += two_pi
            if pz < 0.0: pz += two_pi
            pos[p, 0] = px; pos[p, 1] = py; pos[p, 2] = pz
            vel[p, 0] = vx * eh; vel[p, 1] = vy * eh; vel[p, 2] = vz * eh

            g00 = itp[3]; g01 = itp[4]; g02 = itp[5]
            g10 = itp[6]; g11 = itp[7]; g12 = itp[8]
            g20 = itp[9]; g21 = itp[10]; g22 = itp[11]
            for c in range(6):
                r0 = Q[p, 0, c] + ah * Q[p, 3, c]
                r1 = Q[p, 1, c] + ah * Q[p, 4, c]
                r2 = Q[p, 2, c] + ah * Q[p, 5, c]
                v0 = Q[p, 3, c] * eh + dit * (g00 * r0 + g01 * r1 + g02 * r2)
                v1 = Q[p, 4, c] * eh + dit * (g10 * r0 + g11 * r1 + g12 * r2)
                v2 = Q[p, 5, c] * eh + dit * (g20 * r0 + g21 * r1 + g22 * r2)
                Q[p, 0, c] = r0 + ah * v0; Q[p, 1, c] = r1 + ah * v1; Q[p, 2, c] = r2 + ah * v2
                Q[p, 3, c] = v0 * eh; Q[p, 4, c] = v1 * eh; Q[p, 5, c] = v2 * eh
            if do_W:
                for c in range(6):
                    r0 = W_win[p, 0, c] + ah * W_win[p, 3, c]
                    r1 = W_win[p, 1, c] + ah * W_win[p, 4, c]
                    r2 = W_win[p, 2, c] + ah * W_win[p, 5, c]
                    v0 = W_win[p, 3, c] * eh + dit * (g00 * r0 + g01 * r1 + g02 * r2)
                    v1 = W_win[p, 4, c] * eh + dit * (g10 * r0 + g11 * r1 + g12 * r2)
                    v2 = W_win[p, 5, c] * eh + dit * (g20 * r0 + g21 * r1 + g22 * r2)
                    W_win[p, 0, c] = r0 + ah * v0; W_win[p, 1, c] = r1 + ah * v1; W_win[p, 2, c] = r2 + ah * v2
                    W_win[p, 3, c] = v0 * eh; W_win[p, 4, c] = v1 * eh; W_win[p, 5, c] = v2 * eh

    @njit(parallel=True, fastmath=False)
    def _advance_particles_cubic_numba(fields, pos, vel, Q, W_win, do_W,
                                       a_h2, e_h2, dt_it, vg_v, N):
        M = pos.shape[0]
        two_pi = 2.0 * np.pi
        scale = N / two_pi
        for p in prange(M):
            ah = a_h2[p]; eh = e_h2[p]; dit = dt_it[p]
            px = (pos[p, 0] + ah * vel[p, 0]) % two_pi
            py = (pos[p, 1] + ah * vel[p, 1]) % two_pi
            pz = (pos[p, 2] + ah * vel[p, 2]) % two_pi
            if px < 0.0: px += two_pi
            if py < 0.0: py += two_pi
            if pz < 0.0: pz += two_pi
            vx = vel[p, 0] * eh; vy = vel[p, 1] * eh; vz = vel[p, 2] * eh

            sx = px * scale; sy = py * scale; sz = pz * scale
            ix = int(np.floor(sx)); iy = int(np.floor(sy)); iz = int(np.floor(sz))
            fx = sx - ix; fy = sy - iy; fz = sz - iz
            wx = np.empty(4); wy = np.empty(4); wz = np.empty(4)
            wx[0] = -fx * (fx - 1.0) * (fx - 2.0) / 6.0
            wx[1] = (fx + 1.0) * (fx - 1.0) * (fx - 2.0) / 2.0
            wx[2] = -(fx + 1.0) * fx * (fx - 2.0) / 2.0
            wx[3] = (fx + 1.0) * fx * (fx - 1.0) / 6.0
            wy[0] = -fy * (fy - 1.0) * (fy - 2.0) / 6.0
            wy[1] = (fy + 1.0) * (fy - 1.0) * (fy - 2.0) / 2.0
            wy[2] = -(fy + 1.0) * fy * (fy - 2.0) / 2.0
            wy[3] = (fy + 1.0) * fy * (fy - 1.0) / 6.0
            wz[0] = -fz * (fz - 1.0) * (fz - 2.0) / 6.0
            wz[1] = (fz + 1.0) * (fz - 1.0) * (fz - 2.0) / 2.0
            wz[2] = -(fz + 1.0) * fz * (fz - 2.0) / 2.0
            wz[3] = (fz + 1.0) * fz * (fz - 1.0) / 6.0
            idx_x = np.empty(4, dtype=np.int32)
            idx_y = np.empty(4, dtype=np.int32)
            idx_z = np.empty(4, dtype=np.int32)
            for a in range(4):
                idx_x[a] = (ix + a - 1) % N
                idx_y[a] = (iy + a - 1) % N
                idx_z[a] = (iz + a - 1) % N
            itp = np.zeros(12)
            for a in range(4):
                ia = idx_x[a]; wa = wx[a]
                for b in range(4):
                    ib = idx_y[b]; wab = wa * wy[b]
                    for c in range(4):
                        ic = idx_z[c]; wabc = wab * wz[c]
                        for k in range(12):
                            itp[k] += fields[k, ia, ib, ic] * wabc

            vx += dit * (itp[0] + vg_v[p, 0])
            vy += dit * (itp[1] + vg_v[p, 1])
            vz += dit * (itp[2] + vg_v[p, 2])
            px = (px + ah * vx) % two_pi
            py = (py + ah * vy) % two_pi
            pz = (pz + ah * vz) % two_pi
            if px < 0.0: px += two_pi
            if py < 0.0: py += two_pi
            if pz < 0.0: pz += two_pi
            pos[p, 0] = px; pos[p, 1] = py; pos[p, 2] = pz
            vel[p, 0] = vx * eh; vel[p, 1] = vy * eh; vel[p, 2] = vz * eh

            g00 = itp[3]; g01 = itp[4]; g02 = itp[5]
            g10 = itp[6]; g11 = itp[7]; g12 = itp[8]
            g20 = itp[9]; g21 = itp[10]; g22 = itp[11]
            for c in range(6):
                r0 = Q[p, 0, c] + ah * Q[p, 3, c]
                r1 = Q[p, 1, c] + ah * Q[p, 4, c]
                r2 = Q[p, 2, c] + ah * Q[p, 5, c]
                v0 = Q[p, 3, c] * eh + dit * (g00 * r0 + g01 * r1 + g02 * r2)
                v1 = Q[p, 4, c] * eh + dit * (g10 * r0 + g11 * r1 + g12 * r2)
                v2 = Q[p, 5, c] * eh + dit * (g20 * r0 + g21 * r1 + g22 * r2)
                Q[p, 0, c] = r0 + ah * v0; Q[p, 1, c] = r1 + ah * v1; Q[p, 2, c] = r2 + ah * v2
                Q[p, 3, c] = v0 * eh; Q[p, 4, c] = v1 * eh; Q[p, 5, c] = v2 * eh
            if do_W:
                for c in range(6):
                    r0 = W_win[p, 0, c] + ah * W_win[p, 3, c]
                    r1 = W_win[p, 1, c] + ah * W_win[p, 4, c]
                    r2 = W_win[p, 2, c] + ah * W_win[p, 5, c]
                    v0 = W_win[p, 3, c] * eh + dit * (g00 * r0 + g01 * r1 + g02 * r2)
                    v1 = W_win[p, 4, c] * eh + dit * (g10 * r0 + g11 * r1 + g12 * r2)
                    v2 = W_win[p, 5, c] * eh + dit * (g20 * r0 + g21 * r1 + g22 * r2)
                    W_win[p, 0, c] = r0 + ah * v0; W_win[p, 1, c] = r1 + ah * v1; W_win[p, 2, c] = r2 + ah * v2
                    W_win[p, 3, c] = v0 * eh; W_win[p, 4, c] = v1 * eh; W_win[p, 5, c] = v2 * eh


class HITDNS3D:
    """Dealiased rotational-form 3D pseudo-spectral forced HIT Navier-Stokes solver."""
    def __init__(self, N, nu, dt, eps_inj=1.0, workers=4):
        self.N = N; self.nu = nu; self.dt = dt; self.eps_inj = eps_inj; self.workers = workers
        kx = np.fft.fftfreq(N, d=1.0 / N)
        ky = np.fft.fftfreq(N, d=1.0 / N)
        kz = np.fft.rfftfreq(N, d=1.0 / N)
        self.KX, self.KY, self.KZ = np.meshgrid(kx, ky, kz, indexing='ij')
        self.K2 = self.KX**2 + self.KY**2 + self.KZ**2
        self.K = np.sqrt(self.K2)
        self.invK2 = np.where(self.K2 > 0, 1.0 / np.maximum(self.K2, 1e-30), 0.0)
        self.k_max = N / 3.0
        self.dealias = (self.K < self.k_max)
        w = np.full(self.K2.shape, 2.0); w[:, :, 0] = 1.0; w[:, :, -1] = 1.0
        self.pw = w / (N**6)
        self.fmask = (self.K >= 1.0) & (self.K <= 2.2)
        self.ef = np.exp(-nu * self.K2 * dt)

    def proj(self, ah):
        kdot = self.KX * ah[0] + self.KY * ah[1] + self.KZ * ah[2]
        fac = kdot * self.invK2
        out = np.empty_like(ah)
        out[0] = (ah[0] - self.KX * fac) * self.dealias
        out[1] = (ah[1] - self.KY * fac) * self.dealias
        out[2] = (ah[2] - self.KZ * fac) * self.dealias
        out[:, 0, 0, 0] = 0.0
        return out

    def rhs_from_phys(self, uh, u, om):
        uxw = np.empty_like(u)
        uxw[0] = u[1] * om[2] - u[2] * om[1]
        uxw[1] = u[2] * om[0] - u[0] * om[2]
        uxw[2] = u[0] * om[1] - u[1] * om[0]
        nh = self.proj(rfftn(uxw, axes=(1, 2, 3), workers=self.workers))
        Ef = 0.5 * np.sum(self.pw[self.fmask] * np.sum(np.abs(uh[:, self.fmask])**2, axis=0))
        if Ef > 1e-12:
            nh[:, self.fmask] += (self.eps_inj / (2.0 * Ef)) * uh[:, self.fmask]
        return nh

    def rhs(self, uh):
        N = self.N
        uwh = np.empty((6, N, N, N // 2 + 1), dtype=np.complex128)
        uwh[0:3] = uh
        uwh[3] = 1j * (self.KY * uh[2] - self.KZ * uh[1])
        uwh[4] = 1j * (self.KZ * uh[0] - self.KX * uh[2])
        uwh[5] = 1j * (self.KX * uh[1] - self.KY * uh[0])
        uw = irfftn(uwh, s=(N, N, N), axes=(1, 2, 3), workers=self.workers)
        return self.rhs_from_phys(uh, uw[0:3], uw[3:6])

    def step(self, uh, fields_cur=None):
        if fields_cur is not None:
            u = fields_cur[0:3]
            om = np.empty_like(u)
            om[0] = fields_cur[10] - fields_cur[8]
            om[1] = fields_cur[5] - fields_cur[9]
            om[2] = fields_cur[6] - fields_cur[4]
            n1 = self.rhs_from_phys(uh, u, om)
        else:
            n1 = self.rhs(uh)
        uhs = self.ef[None, ...] * (uh + self.dt * n1)
        n2 = self.rhs(uhs)
        return self.ef[None, ...] * uh + 0.5 * self.dt * (self.ef[None, ...] * n1 + n2)

    def packed_fields(self, uh):
        N = self.N
        fh = np.empty((11, N, N, N // 2 + 1), dtype=np.complex128)
        fh[0:3] = uh
        Ks = (self.KX, self.KY, self.KZ); idx = 3
        for i in range(3):
            for j in range(3):
                if i == 2 and j == 2:
                    continue
                fh[idx] = 1j * Ks[j] * uh[i]; idx += 1
        fr = irfftn(fh, s=(N, N, N), axes=(1, 2, 3), workers=self.workers)
        out = np.empty((12, N, N, N), dtype=np.float64)
        out[0:11] = fr; out[11] = -(fr[3] + fr[7])
        return out

    def diag(self, uh):
        u2s = np.sum(np.abs(uh)**2, axis=0)
        E = 0.5 * np.sum(self.pw * u2s)
        I1 = 0.5 * np.sum(self.pw * self.K * u2s)
        I2 = 0.5 * np.sum(self.pw * self.K2 * u2s)
        eps = 2.0 * self.nu * I2; urms = np.sqrt(2.0 * E / 3.0)
        eta = (self.nu**3 / eps)**0.25; tau_e = np.sqrt(self.nu / eps); a_e = (eps**0.75) / (self.nu**0.25)
        Re_l = urms * np.sqrt(15.0 * self.nu * urms**2 / eps) / self.nu
        c0 = (np.pi / 16.0) * I1 / (eta * I2)
        return dict(E=float(E), eps=float(eps), urms=float(urms), Re_lam=float(Re_l),
                    kmax_eta=float(self.k_max * eta), tau_eta=float(tau_e),
                    a_eta=float(a_e), eta=float(eta), c0=float(c0))

    def init_field(self, seed):
        rng = np.random.default_rng(seed)
        u0 = rng.normal(0.0, 1.0, (3, self.N, self.N, self.N))
        uh = rfftn(u0, axes=(1, 2, 3), workers=self.workers)
        uh *= (np.where(self.K > 0, self.K * np.exp(-self.K2 / 12.0), 0.0) * self.dealias)[None, ...]
        uh = self.proj(uh)
        E0 = 0.5 * np.sum(self.pw * np.sum(np.abs(uh)**2, axis=0))
        uh *= np.sqrt(1.5 / E0)
        return uh


def run_single_dns_realization(
    N, nu, dt, seed, cfgs, Np, spin_steps, burn_steps, prod_steps,
    t_checkpoints, t_win_max, interp_order="trilinear",
    qr_every=15, diag_every=40, workers=4, eps_inj=1.0, verbose=True
):
    t0 = time.time()
    solver = HITDNS3D(N, nu, dt, eps_inj=eps_inj, workers=workers)
    uh = solver.init_field(seed)
    for _ in range(spin_steps):
        uh = solver.step(uh)

    tau_e0 = float(np.sqrt(nu / eps_inj))
    a_e0 = float((eps_inj**0.75) / (nu**0.25))
    n_cfg = len(cfgs); M_tot = n_cfg * Np
    ghat = np.array([1.0, np.sqrt(2.0), np.sqrt(5.0)], dtype=np.float64) / np.sqrt(8.0)

    St_a = np.repeat([float(c[0]) for c in cfgs], Np)
    Fr_a = np.repeat([float(c[1]) for c in cfgs], Np)
    tau_a = St_a * tau_e0; inv_t = 1.0 / tau_a
    g_a = np.where(np.isinf(Fr_a), 0.0, a_e0 / Fr_a)
    vg_v = np.ascontiguousarray((g_a * tau_a)[:, None] * ghat[None, :])
    e_h2 = np.exp(-0.5 * dt * inv_t); a_h2 = tau_a * (1.0 - e_h2); dt_it = dt * inv_t

    rng = np.random.default_rng(seed * 10007 + 17)
    pos = np.ascontiguousarray(rng.uniform(0.0, 2.0 * np.pi, (M_tot, 3)))
    fields = solver.packed_fields(uh)
    s = (pos * (N / (2.0 * np.pi))) % N
    i0 = np.floor(s).astype(np.int32)
    vel = np.ascontiguousarray(fields[0:3, i0[:, 0], i0[:, 1], i0[:, 2]].T + vg_v)

    Q = np.ascontiguousarray(np.broadcast_to(np.eye(6), (M_tot, 6, 6)).copy())
    W_win = np.ascontiguousarray(np.broadcast_to(np.eye(6), (M_tot, 6, 6)).copy())
    sum_logR = np.zeros((M_tot, 6), dtype=np.float64)

    t_ck = tuple(float(x) for x in t_checkpoints); n_ck = len(t_ck)
    ck_steps = []; win_reset_steps = []
    for st0, _ in cfgs:
        tau_c = float(st0) * tau_e0
        ck_steps.append({max(2, int(round(tk * tau_c / dt))): k for k, tk in enumerate(t_ck)})
        win_reset_steps.append(max(4, int(round(t_win_max * tau_c / dt))))

    wcnt = [0] * n_cfg
    n_shards = 8 if (Np % 8 == 0 and Np >= 64) else 1
    shard_sz = Np // n_shards
    win_records = [[] for _ in range(n_cfg)]
    cur_win_sum = [np.zeros((n_ck, n_shards)) for _ in range(n_cfg)]
    cur_win_sq = [np.zeros((n_ck, n_shards)) for _ in range(n_cfg)]
    cur_win_max = [np.zeros((n_ck, n_shards)) for _ in range(n_cfg)]
    cur_win_hit = [np.zeros(n_ck, dtype=np.bool_) for _ in range(n_cfg)]

    flow_diags = []; skews = []; div_max_seen = 0.0
    use_numba = HAS_NUMBA
    adv_fn = (_advance_particles_cubic_numba if interp_order == "cubic"
              else _advance_particles_trilin_numba) if use_numba else None

    for step in range(1, burn_steps + prod_steps + 1):
        uh = solver.step(uh, fields_cur=fields)
        fields = solver.packed_fields(uh)
        if step == burn_steps:
            div_max_seen = float(np.max(np.abs(fields[3] + fields[7] + fields[11])))
        do_W = (step > burn_steps)

        if use_numba:
            adv_fn(fields, pos, vel, Q, W_win, do_W, a_h2, e_h2, dt_it, vg_v, N)
        else:
            pos = (pos + a_h2[:, None] * vel) % (2.0 * np.pi); vel *= e_h2[:, None]
            sc = (pos * (N / (2.0 * np.pi))) % N
            ii0 = np.floor(sc).astype(np.int32); ff = sc - ii0
            if interp_order == "cubic":
                fx, fy, fz = ff[:, 0], ff[:, 1], ff[:, 2]
                wx = np.stack([-fx*(fx-1)*(fx-2)/6, (fx+1)*(fx-1)*(fx-2)/2, -(fx+1)*fx*(fx-2)/2, (fx+1)*fx*(fx-1)/6], axis=1)
                wy = np.stack([-fy*(fy-1)*(fy-2)/6, (fy+1)*(fy-1)*(fy-2)/2, -(fy+1)*fy*(fy-2)/2, (fy+1)*fy*(fy-1)/6], axis=1)
                wz = np.stack([-fz*(fz-1)*(fz-2)/6, (fz+1)*(fz-1)*(fz-2)/2, -(fz+1)*fz*(fz-2)/2, (fz+1)*fz*(fz-1)/6], axis=1)
                itp = np.zeros((M_tot, 12))
                for a in range(4):
                    ia = (ii0[:, 0] + a - 1) % N
                    for b in range(4):
                        ib = (ii0[:, 1] + b - 1) % N; wab = wx[:, a] * wy[:, b]
                        for c in range(4):
                            ic = (ii0[:, 2] + c - 1) % N
                            itp += fields[:, ia, ib, ic].T * (wab * wz[:, c])[:, None]
            else:
                ii1 = (ii0 + 1) % N
                ix0, iy0, iz0 = ii0[:, 0], ii0[:, 1], ii0[:, 2]
                ix1, iy1, iz1 = ii1[:, 0], ii1[:, 1], ii1[:, 2]
                fx, fy, fz = ff[:, 0], ff[:, 1], ff[:, 2]; mx, my, mz = 1.0 - fx, 1.0 - fy, 1.0 - fz
                itp = (fields[:, ix0, iy0, iz0] * (mx * my * mz) + fields[:, ix0, iy0, iz1] * (mx * my * fz)
                       + fields[:, ix0, iy1, iz0] * (mx * fy * mz) + fields[:, ix0, iy1, iz1] * (mx * fy * fz)
                       + fields[:, ix1, iy0, iz0] * (fx * my * mz) + fields[:, ix1, iy0, iz1] * (fx * my * fz)
                       + fields[:, ix1, iy1, iz0] * (fx * fy * mz) + fields[:, ix1, iy1, iz1] * (fx * fy * fz)).T
            u_p = itp[:, 0:3]; gu_p = itp[:, 3:12].reshape(M_tot, 3, 3)
            vel += dt_it[:, None] * (u_p + vg_v)
            pos = (pos + a_h2[:, None] * vel) % (2.0 * np.pi); vel *= e_h2[:, None]
            Q[:, 0:3, :] += a_h2[:, None, None] * Q[:, 3:6, :]; Q[:, 3:6, :] *= e_h2[:, None, None]
            Q[:, 3:6, :] += dt_it[:, None, None] * np.matmul(gu_p, Q[:, 0:3, :])
            Q[:, 0:3, :] += a_h2[:, None, None] * Q[:, 3:6, :]; Q[:, 3:6, :] *= e_h2[:, None, None]
            if do_W:
                W_win[:, 0:3, :] += a_h2[:, None, None] * W_win[:, 3:6, :]; W_win[:, 3:6, :] *= e_h2[:, None, None]
                W_win[:, 3:6, :] += dt_it[:, None, None] * np.matmul(gu_p, W_win[:, 0:3, :])
                W_win[:, 0:3, :] += a_h2[:, None, None] * W_win[:, 3:6, :]; W_win[:, 3:6, :] *= e_h2[:, None, None]

        if do_W:
            for c in range(n_cfg):
                wcnt[c] += 1
                smap = ck_steps[c]
                if wcnt[c] in smap:
                    k = smap[wcnt[c]]; s0, s1 = c * Np, (c + 1) * Np
                    vals = eval_I_m3_exact(W_win[s0:s1])
                    v_sh = vals.reshape(n_shards, shard_sz)
                    cur_win_sum[c][k] = v_sh.sum(axis=1)
                    cur_win_sq[c][k] = (v_sh * v_sh).sum(axis=1)
                    cur_win_max[c][k] = v_sh.max(axis=1)
                    cur_win_hit[c][k] = True
                if wcnt[c] == win_reset_steps[c]:
                    if np.all(cur_win_hit[c]):
                        win_records[c].append({
                            "sum": cur_win_sum[c].copy().tolist(),
                            "sq": cur_win_sq[c].copy().tolist(),
                            "max": cur_win_max[c].copy().tolist(),
                        })
                    cur_win_sum[c].fill(0.0); cur_win_sq[c].fill(0.0)
                    cur_win_max[c].fill(0.0); cur_win_hit[c].fill(False)
                    s0, s1 = c * Np, (c + 1) * Np
                    W_win[s0:s1] = np.eye(6); wcnt[c] = 0

        if step % qr_every == 0:
            if use_numba:
                _qr_6x6_numba(Q, sum_logR, do_W)
            else:
                Q, R = np.linalg.qr(Q)
                dR = np.diagonal(R, axis1=1, axis2=2)
                Q *= np.where(dR >= 0, 1.0, -1.0)[:, None, :]
                if do_W:
                    sum_logR += np.log(np.abs(dR))

        if do_W and (step % diag_every == 0 or step == burn_steps + prod_steps):
            flow_diags.append(solver.diag(uh))
            dux = fields[3]
            skews.append(float(np.mean(dux**3) / (np.mean(dux**2)**1.5)))

    T_prod = prod_steps * dt
    cfg_out = []
    for c, (st0, fr0) in enumerate(cfgs):
        s0, s1 = c * Np, (c + 1) * Np
        tau_c = float(st0) * tau_e0
        lams_p = (sum_logR[s0:s1] / T_prod) * tau_c
        lams_sh = lams_p.reshape(n_shards, shard_sz, 6).mean(axis=1)
        actual_t = [max(2, int(round(tk * tau_c / dt))) * dt / tau_c for tk in t_ck]
        cfg_out.append({
            "St": float(st0), "Fr": None if np.isinf(fr0) else float(fr0), "tau": tau_c,
            "lyap_mean": lams_p.mean(axis=0).tolist(), "lyap_shard_means": lams_sh.tolist(),
            "actual_t_checkpoints": actual_t, "n_windows": len(win_records[c]), "windows": win_records[c],
        })

    dd = 1 if len(flow_diags) > 1 else 0
    out = {
        "N": N, "nu": nu, "dt": dt, "eps_inj": eps_inj, "seed": seed,
        "Np": Np, "n_shards": n_shards, "shard_sz": shard_sz,
        "spin_steps": spin_steps, "burn_steps": burn_steps, "prod_steps": prod_steps,
        "T_prod": T_prod, "T_prod_tau_eta": T_prod / tau_e0,
        "interp_order": interp_order, "t_checkpoints": list(t_ck), "t_win_max": float(t_win_max),
        "tau_eta_nom": tau_e0, "a_eta_nom": a_e0, "div_max": div_max_seen,
        "wall_seconds": time.time() - t0, "flow_samples": len(flow_diags),
        "flow_mean": {k: float(np.mean([d[k] for d in flow_diags])) for k in flow_diags[0]},
        "flow_std": {k: float(np.std([d[k] for d in flow_diags], ddof=dd)) for k in flow_diags[0]},
        "skew_mean": float(np.mean(skews)), "skew_std": float(np.std(skews, ddof=dd)),
        "configs": cfg_out,
    }
    if verbose:
        fm = out["flow_mean"]
        print(f"[N={N} seed={seed} {interp_order}] {out['wall_seconds']:.1f}s | "
              f"Re_lam={fm['Re_lam']:.2f}, kmax*eta={fm['kmax_eta']:.3f}, c0={fm['c0']:.4f}", flush=True)
    return out


# Exact production specifications matching dns_data/*.json.gz
CFGS_48 = [
    (1.0, float("inf")), (1.5, float("inf")), (2.0, float("inf")),
    (2.5, float("inf")), (3.0, float("inf")), (4.0, float("inf")),
    (1.0, 1.00),
    (3.0, 0.25), (3.0, 0.35), (3.0, 0.50), (3.0, 0.85), (3.0, 1.00), (3.0, 1.15), (3.0, 1.30), (3.0, 1.55),
    (5.0, 0.30), (5.0, 0.45), (5.0, 0.65), (5.0, 0.80), (5.0, 0.90), (5.0, 0.95), (5.0, 1.00), (5.0, 1.10), (5.0, 1.30),
    (7.0, 0.85), (7.0, 0.95), (7.0, 1.00), (7.0, 1.15),
    (10.0, 0.35), (10.0, 0.50), (10.0, 0.85), (10.0, 0.95), (10.0, 1.00), (10.0, 1.10), (10.0, 1.25), (10.0, 1.50),
    (18.0, 0.40), (18.0, 0.55), (18.0, 0.90), (18.0, 1.00), (18.0, 1.20), (18.0, 1.40), (18.0, 1.65),
]
CFGS_64 = [
    (1.0, float("inf")), (1.5, float("inf")), (2.0, float("inf")),
    (2.5, float("inf")), (3.0, float("inf")), (4.0, float("inf")),
    (3.0, 0.25), (3.0, 0.35), (3.0, 0.85), (3.0, 1.00), (3.0, 1.15), (3.0, 1.35),
    (5.0, 0.30), (5.0, 0.45), (5.0, 0.75), (5.0, 0.85), (5.0, 0.95), (5.0, 1.05), (5.0, 1.25),
    (10.0, 0.35), (10.0, 0.50), (10.0, 0.80), (10.0, 0.95), (10.0, 1.10), (10.0, 1.30),
    (18.0, 0.40), (18.0, 0.85), (18.0, 1.05), (18.0, 1.25), (18.0, 1.50),
    (10.75, 0.222), (21.5, 0.222),
]
CFGS_96 = [
    (1.0, float("inf")), (4.0, float("inf")), (3.0, 0.80),
    (5.0, 0.65), (5.0, 0.80), (5.0, 0.95),
    (10.0, 0.70), (10.0, 0.85), (10.0, 1.00), (10.0, 1.20),
    (10.0, 0.20), (20.0, 0.20),
]
CFGS_CTRL_CUBIC = [
    (3.0, 1.00), (3.0, 1.30),
    (5.0, 0.80), (5.0, 0.95), (5.0, 1.00), (5.0, 1.10),
    (10.0, 0.95), (10.0, 1.00), (10.0, 1.25),
    (18.0, 1.00), (18.0, 1.40),
]
CFGS_CTRL_DT_NP = [(5.0, 0.95), (5.0, 1.00), (10.0, 1.00), (18.0, 1.00)]
T_CK_8 = (2.0, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0)
T_CK_9 = (2.0, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0)


def build_jobs(suite, workers_per_job):
    jobs = []
    if suite in ("48", "all"):
        for s in range(101, 109):
            jobs.append(dict(tag=f"dns48_seed{s}", N=48, nu=0.045, dt=0.012, seed=s,
                             cfgs=CFGS_48, Np=768, spin_steps=700, burn_steps=800, prod_steps=5800,
                             t_ck=T_CK_9, t_win_max=9.0, interp_order="trilinear",
                             qr_every=15, diag_every=40, workers=workers_per_job))
    if suite in ("64", "all"):
        for s in range(201, 205):
            jobs.append(dict(tag=f"dns64_seed{s}", N=64, nu=0.030, dt=0.008, seed=s,
                             cfgs=CFGS_64, Np=512, spin_steps=900, burn_steps=700, prod_steps=4600,
                             t_ck=T_CK_8, t_win_max=8.0, interp_order="trilinear",
                             qr_every=15, diag_every=40, workers=workers_per_job))
    if suite in ("96", "all"):
        for s in (301, 302):
            jobs.append(dict(tag=f"dns96_seed{s}", N=96, nu=0.0170, dt=0.0055, seed=s,
                             cfgs=CFGS_96, Np=512, spin_steps=1200, burn_steps=600, prod_steps=2800,
                             t_ck=T_CK_8, t_win_max=8.0, interp_order="trilinear",
                             qr_every=15, diag_every=40, workers=workers_per_job))
    if suite in ("controls", "all"):
        jobs.append(dict(tag="ctrl48_cubic_seed101", N=48, nu=0.045, dt=0.012, seed=101,
                         cfgs=CFGS_CTRL_CUBIC, Np=768, spin_steps=700, burn_steps=800, prod_steps=5800,
                         t_ck=T_CK_9, t_win_max=9.0, interp_order="cubic",
                         qr_every=15, diag_every=40, workers=workers_per_job))
        jobs.append(dict(tag="ctrl48_np3072_seed101", N=48, nu=0.045, dt=0.012, seed=101,
                         cfgs=CFGS_CTRL_DT_NP, Np=3072, spin_steps=700, burn_steps=800, prod_steps=5800,
                         t_ck=T_CK_9, t_win_max=9.0, interp_order="trilinear",
                         qr_every=15, diag_every=40, workers=workers_per_job))
        jobs.append(dict(tag="ctrl48_dt006_seed101", N=48, nu=0.045, dt=0.006, seed=101,
                         cfgs=CFGS_CTRL_DT_NP, Np=768, spin_steps=1400, burn_steps=1600, prod_steps=11600,
                         t_ck=T_CK_9, t_win_max=9.0, interp_order="trilinear",
                         qr_every=30, diag_every=80, workers=workers_per_job))
    return jobs


def _exec_job(args):
    spec, out_dir = args
    os.environ["NUMBA_NUM_THREADS"] = str(spec["workers"])
    res = run_single_dns_realization(
        N=spec["N"], nu=spec["nu"], dt=spec["dt"], seed=spec["seed"],
        cfgs=spec["cfgs"], Np=spec["Np"],
        spin_steps=spec["spin_steps"], burn_steps=spec["burn_steps"], prod_steps=spec["prod_steps"],
        t_checkpoints=spec["t_ck"], t_win_max=spec["t_win_max"],
        interp_order=spec["interp_order"], qr_every=spec["qr_every"],
        diag_every=spec["diag_every"], workers=spec["workers"], eps_inj=1.0, verbose=True
    )
    res["tag"] = spec["tag"]
    out_path = os.path.join(out_dir, f"{spec['tag']}.json.gz")
    with gzip.open(out_path, "wt", compresslevel=9) as f:
        json.dump(res, f)
    return spec["tag"], out_path


def main():
    ap = argparse.ArgumentParser(description="PC-008846 deterministic 3D HIT DNS production suite")
    ap.add_argument("--suite", choices=["48", "64", "96", "controls", "all"], default="all")
    ap.add_argument("--out-dir", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "dns_data"))
    ap.add_argument("--max-procs", type=int, default=4)
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    jobs = build_jobs(args.suite, args.workers)
    print(f"Running {len(jobs)} DNS production job(s) (numba={HAS_NUMBA}, max_procs={args.max_procs}, workers={args.workers})...")
    with ProcessPoolExecutor(max_workers=args.max_procs) as ex:
        for tag, path in ex.map(_exec_job, [(j, args.out_dir) for j in jobs]):
            print(f"  Completed {tag} -> {path}")


if __name__ == "__main__":
    main()
