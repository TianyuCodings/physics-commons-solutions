#!/usr/bin/env python3
"""Production Numba-accelerated multi-seed Ewald-DMC script for PC-002333 (Revision Round 3).

Determines the isolated-stripe zero-pressure linear-density equation of state e_iso(nu)
at theta=1.08 (Lx=8.0 and Lx=12.0 finite-size check) and theta=1.12 (Lx=6.4), compares
matched-dt multi-seed periodic arrays against isolated stripes directly at the equilibrium
linear density nu* (and across the surrounding (nu, d) grid), checks 2-stripe fission at
high nu, and verifies dual-start ([str] vs [uni]) transverse coherence at nu=3.0.

Outputs compact raw multi-seed results to `qmc_production_data.json` in the script's
directory (which is loaded and independently audited by pure-NumPy `verify.py`).
"""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"
os.environ["NUMBA_NUM_THREADS"] = "1"

import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
from scipy.linalg import eig_banded
from scipy.interpolate import CubicSpline, RectBivariateSpline
from scipy.special import erfc, erf
from numba import njit


# ==============================================================================
# 2-BODY SOLVER, EWALD/1D IMAGE TABLES, AND SMOOTH ANISOTROPIC JASTROW
# ==============================================================================

def solve_two_body_ground(theta, Ch, M=6, Nr=420, rmin=0.09, rmax=40.0):
    umax = np.log(rmax / rmin)
    u = np.linspace(0.0, umax, Nr + 2)[1:-1]
    du = u[1] - u[0]
    r = rmin * np.exp(u)
    inv_r2 = 1.0 / (r * r)
    s2 = np.sin(theta) ** 2
    V_iso = 1.0 / (r ** 3) + (Ch ** 12) / (r ** 12)
    V_ani = -3.0 * s2 / (r ** 3)

    N_tot = Nr * M
    ab = np.zeros((M + 1, N_tot))
    diag_fac = np.full(Nr, 2.0 / (du * du))
    for m in range(M):
        ab[0, m::M] = (diag_fac + (2 * m) ** 2) * inv_r2 + V_iso + 0.5 * V_ani
    if M > 1:
        ab[1, 0::M] = (0.5 / np.sqrt(2.0)) * V_ani
        for m in range(1, M - 1):
            ab[1, m::M] = 0.25 * V_ani
    rad_off = -1.0 / (du * du * r[:-1] * r[1:])
    for m in range(M):
        ab[M, m:(Nr - 1) * M:M] = rad_off

    ev, vec = eig_banded(ab, lower=True, select='i', select_range=(0, 0))
    return float(ev[0]), u, r, vec[:, 0].reshape(Nr, M)


def ewald_2d_image_raw(x, y, Lx, Ly, theta, alpha=None, n_real=7, n_recip=20):
    s2 = np.sin(theta) ** 2
    c2 = np.cos(theta) ** 2
    if alpha is None:
        alpha = 2.0 / np.sqrt(Lx * Ly)
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    val = np.zeros_like(x)

    r2 = x * x + y * y
    r = np.sqrt(r2)
    zero_mask = r < 1e-10
    r_s = np.where(zero_mask, 1.0, r)
    r2_s = np.where(zero_mask, 1.0, r2)
    ar = alpha * r_s
    small = ar < 1e-3
    g_ratio = np.where(
        small,
        (2.0 / np.sqrt(np.pi)) * (-2.0 / 3.0 + 0.4 * ar ** 2 - (1.0 / 7.0) * ar ** 4) * (alpha ** 3),
        (-erf(ar) + (2.0 / np.sqrt(np.pi)) * ar * np.exp(-ar * ar)) / (r2_s * r_s),
    )
    cphi2 = np.where(zero_mask, 0.0, (x * x) / r2_s)
    m0_term = (1.0 - 3.0 * s2 * cphi2) * g_ratio - s2 * (4.0 * alpha ** 3 / np.sqrt(np.pi)) * cphi2 * np.exp(-ar * ar)
    m0_term = np.where(zero_mask, -4.0 * alpha ** 3 / (3.0 * np.sqrt(np.pi)), m0_term)
    val += m0_term

    nr_x = max(n_real, int(np.ceil(7.0 / (alpha * Lx))) + 1)
    nr_y = max(n_real, int(np.ceil(7.0 / (alpha * Ly))) + 1)
    for mx in range(-nr_x, nr_x + 1):
        for my in range(-nr_y, nr_y + 1):
            if mx == 0 and my == 0:
                continue
            xm = x + mx * Lx
            ym = y + my * Ly
            r2m = xm * xm + ym * ym
            rm = np.sqrt(r2m)
            arm = alpha * rm
            if np.min(arm) > 6.8:
                continue
            em = np.exp(-arm * arm)
            c2m = (xm * xm) / r2m
            val += ((1.0 - 3.0 * s2 * c2m) / (r2m * rm)) * (erfc(arm) + (2.0 / np.sqrt(np.pi)) * arm * em) \
                   - s2 * (4.0 * alpha ** 3 / np.sqrt(np.pi)) * c2m * em

    area = Lx * Ly
    val += (2.0 * np.pi / area) * c2 * (2.0 * alpha / np.sqrt(np.pi))
    nk_x = max(n_recip, int(np.ceil(6.8 * 2.0 * alpha * Lx / (2.0 * np.pi))) + 1)
    nk_y = max(n_recip, int(np.ceil(6.8 * 2.0 * alpha * Ly / (2.0 * np.pi))) + 1)
    for nx in range(-nk_x, nk_x + 1):
        for ny in range(-nk_y, nk_y + 1):
            if nx == 0 and ny == 0:
                continue
            kx = 2.0 * np.pi * nx / Lx
            ky = 2.0 * np.pi * ny / Ly
            k2 = kx * kx + ky * ky
            k = np.sqrt(k2)
            ka = k / (2.0 * alpha)
            if ka > 6.8:
                continue
            fk = c2 * (2.0 * alpha / np.sqrt(np.pi)) * np.exp(-ka * ka) + ((s2 * kx * kx - c2 * k2) / k) * erfc(ka)
            val += (2.0 * np.pi / area) * fk * np.cos(kx * x + ky * y)
    return val


def image_1d_raw(x, y, Lx, theta, M_dir=12):
    s2 = np.sin(theta) ** 2
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    val = np.zeros_like(x)
    for m in range(1, M_dir + 1):
        for sgn in (-1.0, 1.0):
            xm = x + sgn * m * Lx
            r2 = xm * xm + y * y
            val += (1.0 - 3.0 * s2 * (xm * xm / r2)) / (r2 * np.sqrt(r2))
    for sgn in (-1.0, 1.0):
        a = (M_dir + 0.5) * Lx + sgn * x
        r2a = a * a + y * y
        ra = np.sqrt(r2a)
        ua = a / ra
        val += (1.0 - s2 * (1.0 + ua + ua * ua)) / (ra * (ra + a)) / Lx
    return val


class FastImageTable:
    def __init__(self, Lx, Ly, theta, Ch, n_coarse=36, nx=160, ny=160, ymax_1d=60.0):
        self.Lx = Lx; self.Ly = Ly; self.theta = theta; self.Ch = Ch; self.Ch12 = Ch ** 12
        self.nx = nx; self.ny = ny
        if Lx is not None and Ly is not None:
            self.mode = '2D'
            gx0 = np.linspace(0.0, 0.5 * Lx, n_coarse)
            gy0 = np.linspace(0.0, 0.5 * Ly, n_coarse)
            X0, Y0 = np.meshgrid(gx0, gy0, indexing='ij')
            V0 = ewald_2d_image_raw(X0, Y0, Lx, Ly, theta)
            for mx in (-1, 0, 1):
                for my in (-1, 0, 1):
                    if mx == 0 and my == 0:
                        continue
                    r2m = (X0 + mx * Lx) ** 2 + (Y0 + my * Ly) ** 2
                    V0 += self.Ch12 / (r2m ** 6)
            self.v_self = float(V0[0, 0])
            spl = RectBivariateSpline(gx0, gy0, V0, kx=3, ky=3)
            gx = np.linspace(0.0, 0.5 * Lx, nx)
            gy = np.linspace(0.0, 0.5 * Ly, ny)
            X, Y = np.meshgrid(gx, gy, indexing='ij')
            V = spl.ev(X, Y)
            self.inv_dx = (nx - 1) / (0.5 * Lx)
            self.inv_dy = (ny - 1) / (0.5 * Ly)
        elif Lx is not None and Ly is None:
            self.mode = '1D'
            gx0 = np.linspace(0.0, 0.5 * Lx, n_coarse)
            gy0 = np.linspace(0.0, ymax_1d, 72)
            X0, Y0 = np.meshgrid(gx0, gy0, indexing='ij')
            V0 = image_1d_raw(X0, Y0, Lx, theta, M_dir=12)
            for mx in (-1, 1):
                r2m = (X0 + mx * Lx) ** 2 + Y0 ** 2
                V0 += self.Ch12 / (r2m ** 6)
            self.v_self = float(V0[0, 0])
            spl = RectBivariateSpline(gx0, gy0, V0, kx=3, ky=3)
            gx = np.linspace(0.0, 0.5 * Lx, nx)
            gy = np.linspace(0.0, ymax_1d, ny)
            X, Y = np.meshgrid(gx, gy, indexing='ij')
            V = spl.ev(X, Y)
            self.inv_dx = (nx - 1) / (0.5 * Lx)
            self.inv_dy = (ny - 1) / ymax_1d
        else:
            self.mode = '0D'; self.v_self = 0.0
            V = np.zeros((2, 2)); self.inv_dx = 1.0; self.inv_dy = 1.0
        self.V_flat = np.ascontiguousarray(V, dtype=np.float64).ravel()

    def eval_img(self, dx, dy):
        if self.mode == '0D':
            return 0.0
        fx = np.abs(dx) * self.inv_dx
        fy = np.abs(dy) * self.inv_dy
        ix = np.minimum(fx.astype(np.intp), self.nx - 2)
        iy = np.minimum(fy.astype(np.intp), self.ny - 2)
        tx = np.minimum(fx - ix, 1.0)
        ty = np.minimum(fy - iy, 1.0)
        base = ix * self.ny + iy
        V = self.V_flat
        omty = 1.0 - ty
        r0 = omty * V[base] + ty * V[base + 1]
        base = base + self.ny
        r1 = omty * V[base] + ty * V[base + 1]
        return (1.0 - tx) * r0 + tx * r1


class SmoothAnisoJastrow:
    def __init__(self, theta, Ch, R_m=2.8, R_in_frac=0.50, M=4, n_seg=512, pre_2b=None):
        self.theta = float(theta); self.Ch = float(Ch); self.R_m = float(R_m); self.M = int(M)
        self.Rm2 = self.R_m * self.R_m
        r_grid, g = pre_2b
        u_grid = np.log(r_grid)
        f = g[:, :M] / r_grid[:, None]
        if f[np.argmin(np.abs(r_grid - 1.0)), 0] < 0.0:
            f = -f
        c = np.zeros_like(f)
        c[:, 0] = f[:, 0] / np.sqrt(2.0 * np.pi)
        for m in range(1, M):
            c[:, m] = f[:, m] / np.sqrt(np.pi)
        c /= c[np.argmin(np.abs(r_grid - R_m)), 0]

        R_in = R_in_frac * R_m
        t = np.clip((u_grid - np.log(R_in)) / (np.log(R_m) - np.log(R_in)), 0.0, 1.0)
        sw = 1.0 - 10.0 * t ** 3 + 15.0 * t ** 4 - 6.0 * t ** 5
        c_mod = np.zeros_like(c)
        c_mod[:, 0] = 1.0 + sw * (c[:, 0] - 1.0)
        for m in range(1, M):
            c_mod[:, m] = sw * c[:, m]

        self.u_min = float(u_grid[0]); self.u_max = float(np.log(R_m))
        self.du = (self.u_max - self.u_min) / n_seg
        self.inv_du = 1.0 / self.du; self.n_seg = int(n_seg)
        u_tab = np.linspace(self.u_min, self.u_max, n_seg + 1)
        self.c3 = np.empty((n_seg, M)); self.c2 = np.empty((n_seg, M))
        self.c1 = np.empty((n_seg, M)); self.c0 = np.empty((n_seg, M))
        for m in range(M):
            sp_o = CubicSpline(u_grid, c_mod[:, m])
            sp_t = CubicSpline(u_tab, sp_o(u_tab))
            self.c3[:, m] = sp_t.c[0]; self.c2[:, m] = sp_t.c[1]
            self.c1[:, m] = sp_t.c[2]; self.c0[:, m] = sp_t.c[3]
        self.c3T = tuple(np.ascontiguousarray(self.c3[:, m]) for m in range(M))
        self.c2T = tuple(np.ascontiguousarray(self.c2[:, m]) for m in range(M))
        self.c1T = tuple(np.ascontiguousarray(self.c1[:, m]) for m in range(M))
        self.c0T = tuple(np.ascontiguousarray(self.c0[:, m]) for m in range(M))

    def eval_log_f(self, dx, dy, r2):
        shape = dx.shape
        dx_f = dx.ravel(); dy_f = dy.ravel(); r2_f = r2.ravel()
        idx_act = np.flatnonzero(r2_f < self.Rm2)
        log_f = np.zeros(dx_f.size, dtype=np.float64)
        if idx_act.size == 0:
            return log_f.reshape(shape)
        xa = dx_f[idx_act]; ya = dy_f[idx_act]; r2a = r2_f[idx_act]
        inv_r2 = 1.0 / r2a
        ua = np.clip(0.5 * np.log(np.maximum(r2a, 1e-24)), self.u_min, self.u_max - 1e-12)
        pos = (ua - self.u_min) * self.inv_du
        idx = np.minimum(pos.astype(np.intp), self.n_seg - 1)
        dt = (pos - idx) * self.du
        f_val = ((self.c3T[0][idx] * dt + self.c2T[0][idx]) * dt + self.c1T[0][idx]) * dt + self.c0T[0][idx]
        c2p = (xa * xa - ya * ya) * inv_r2; s2p = (2.0 * xa * ya) * inv_r2
        cm = c2p; sm = s2p
        for m in range(1, self.M):
            if m > 1:
                cm, sm = cm * c2p - sm * s2p, sm * c2p + cm * s2p
            vm = ((self.c3T[m][idx] * dt + self.c2T[m][idx]) * dt + self.c1T[m][idx]) * dt + self.c0T[m][idx]
            f_val += vm * cm
        log_f[idx_act] = np.log(np.maximum(f_val, 1e-30))
        return log_f.reshape(shape)


# ==============================================================================
# NUMBA-ACCELERATED EXACT EWALD-DMC KERNELS
# ==============================================================================

@njit(cache=True)
def eval_ewald_nb(
    R,
    c3, c2, c1, c0, M, n_seg, u_min, u_max, du, inv_du, Rm2,
    V_flat, nx, ny, inv_dx, inv_dy, v_self, mode_code,
    theta, Ch, Lx, Ly, has_Lx, has_Ly,
    kappa_y, ay_soft, eps_pin, Q_pin
):
    W = R.shape[0]
    N = R.shape[1]
    s2 = math.sin(theta) ** 2
    Ch12 = Ch ** 12
    a2 = ay_soft * ay_soft
    inv_Lx = (1.0 / Lx) if has_Lx else 0.0
    inv_Ly = (1.0 / Ly) if has_Ly else 0.0

    log_psi = np.empty(W, dtype=np.float64)
    F = np.zeros((W, N, 2), dtype=np.float64)
    e_loc = np.empty(W, dtype=np.float64)

    for w in range(W):
        log_pair = 0.0
        lap_pair = 0.0
        e_pot = 0.5 * N * v_self if mode_code != 0 else 0.0

        for i in range(N - 1):
            xi = R[w, i, 0]
            yi = R[w, i, 1]
            for j in range(i + 1, N):
                dx = xi - R[w, j, 0]
                dy = yi - R[w, j, 1]
                if has_Lx:
                    dx -= Lx * round(dx * inv_Lx)
                if has_Ly:
                    dy -= Ly * round(dy * inv_Ly)
                dx2 = dx * dx
                r2 = dx2 + dy * dy
                inv_r2 = 1.0 / r2

                if r2 < Rm2:
                    r2_safe = r2 if r2 > 1e-24 else 1e-24
                    ua = 0.5 * math.log(r2_safe)
                    if ua < u_min:
                        ua = u_min
                    elif ua > u_max - 1e-12:
                        ua = u_max - 1e-12
                    pos = (ua - u_min) * inv_du
                    idx = int(pos)
                    if idx >= n_seg:
                        idx = n_seg - 1
                    dt = (pos - idx) * du

                    a3 = c3[idx, 0]; a2c = c2[idx, 0]; a1 = c1[idx, 0]; a0 = c0[idx, 0]
                    f_val = ((a3 * dt + a2c) * dt + a1) * dt + a0
                    fu = (3.0 * a3 * dt + 2.0 * a2c) * dt + a1
                    fuu = 6.0 * a3 * dt + 2.0 * a2c

                    c2p = (dx2 - dy * dy) * inv_r2
                    s2p = (2.0 * dx * dy) * inv_r2
                    fphi = 0.0
                    fpp = 0.0
                    cm = c2p
                    sm = s2p
                    for m in range(1, M):
                        if m > 1:
                            cm_n = cm * c2p - sm * s2p
                            sm = sm * c2p + cm * s2p
                            cm = cm_n
                        twom = 2.0 * m
                        a3 = c3[idx, m]; a2c = c2[idx, m]; a1 = c1[idx, m]; a0 = c0[idx, m]
                        vm = ((a3 * dt + a2c) * dt + a1) * dt + a0
                        d1m = (3.0 * a3 * dt + 2.0 * a2c) * dt + a1
                        d2m = 6.0 * a3 * dt + 2.0 * a2c
                        f_val += vm * cm
                        fu += d1m * cm
                        fuu += d2m * cm
                        fphi -= twom * vm * sm
                        fpp -= (twom * twom) * vm * cm

                    f_safe = f_val if f_val > 1e-30 else 1e-30
                    inv_f = 1.0 / f_safe
                    log_pair += math.log(f_safe)
                    gx = ((dx * fu - dy * fphi) * inv_r2) * inv_f
                    gy = ((dy * fu + dx * fphi) * inv_r2) * inv_f
                    lap_f_f = ((fuu + fpp) * inv_r2) * inv_f
                    lap_pair += 2.0 * (lap_f_f - (gx * gx + gy * gy))

                    F[w, i, 0] += gx
                    F[w, i, 1] += gy
                    F[w, j, 0] -= gx
                    F[w, j, 1] -= gy

                inv_r = math.sqrt(inv_r2)
                inv_r6 = inv_r2 * inv_r2 * inv_r2
                v_bare = (1.0 - 3.0 * s2 * dx2 * inv_r2) * (inv_r2 * inv_r) + Ch12 * (inv_r6 * inv_r6)

                if mode_code != 0:
                    fx = abs(dx) * inv_dx
                    fy = abs(dy) * inv_dy
                    ix = int(fx)
                    if ix > nx - 2:
                        ix = nx - 2
                    iy = int(fy)
                    if iy > ny - 2:
                        iy = ny - 2
                    tx = fx - ix
                    if tx > 1.0:
                        tx = 1.0
                    ty = fy - iy
                    if ty > 1.0:
                        ty = 1.0
                    base = ix * ny + iy
                    omty = 1.0 - ty
                    r0 = omty * V_flat[base] + ty * V_flat[base + 1]
                    base += ny
                    r1 = omty * V_flat[base] + ty * V_flat[base + 1]
                    v_bare += (1.0 - tx) * r0 + tx * r1

                e_pot += v_bare

        log_1b = 0.0
        lap_1b = 0.0
        if kappa_y > 0.0:
            ym = 0.0
            for i in range(N):
                ym += R[w, i, 1]
            ym /= N
            s_sum = 0.0
            g_mean = 0.0
            lap_sum = 0.0
            for i in range(N):
                yr = R[w, i, 1] - ym
                s = math.sqrt(yr * yr + a2)
                s_sum += s
                g_mean += yr / s
                lap_sum += a2 / (s * s * s)
            g_mean /= N
            for i in range(N):
                yr = R[w, i, 1] - ym
                s = math.sqrt(yr * yr + a2)
                F[w, i, 1] -= kappa_y * (yr / s - g_mean)
            log_1b += -kappa_y * s_sum
            lap_1b += -kappa_y * (1.0 - 1.0 / N) * lap_sum

        if eps_pin != 0.0:
            scQp = 0.0
            for i in range(N):
                scQp += math.cos(Q_pin * R[w, i, 1])
            e_pot -= eps_pin * scQp

        grad2 = 0.0
        for i in range(N):
            grad2 += F[w, i, 0] * F[w, i, 0] + F[w, i, 1] * F[w, i, 1]
        log_psi[w] = log_1b + log_pair
        e_kin = -0.5 * (lap_pair + lap_1b + grad2)
        e_loc[w] = (e_kin + e_pot) / N

    return log_psi, F, e_loc


@njit(cache=True)
def dmc_step_unr_nb(
    R, lp, F, el,
    c3, c2, c1, c0, M, n_seg, u_min, u_max, du, inv_du, Rm2,
    V_flat, nx, ny, inv_dx, inv_dy, v_self, mode_code,
    theta, Ch, Lx, Ly, has_Lx, has_Ly,
    kappa_y, ay_soft, eps_pin, Q_pin,
    dt, E_ref, v_cap,
    gauss_R, unif_acc, unif_br
):
    W = R.shape[0]
    N = R.shape[1]
    sqdt = math.sqrt(dt)
    inv_Lx = (1.0 / Lx) if has_Lx else 0.0
    inv_Ly = (1.0 / Ly) if has_Ly else 0.0
    Rp = np.empty_like(R)
    Fc = np.empty_like(F)

    for w in range(W):
        for i in range(N):
            fx = F[w, i, 0]; fy = F[w, i, 1]
            v2dt = (fx * fx + fy * fy) * dt
            if v2dt > 1e-10:
                fac = (-1.0 + math.sqrt(1.0 + 2.0 * v2dt)) / v2dt
                fcx = fx * fac; fcy = fy * fac
            else:
                fcx = fx; fcy = fy
            fcm = math.sqrt(fcx * fcx + fcy * fcy)
            if fcm > v_cap:
                sc = v_cap / fcm
                fcx *= sc; fcy *= sc
            Fc[w, i, 0] = fcx; Fc[w, i, 1] = fcy
            rx = R[w, i, 0] + fcx * dt + sqdt * gauss_R[w, i, 0]
            ry = R[w, i, 1] + fcy * dt + sqdt * gauss_R[w, i, 1]
            if has_Lx:
                rx = rx % Lx
            if has_Ly:
                ry = ry % Ly
            Rp[w, i, 0] = rx
            Rp[w, i, 1] = ry

    lpp, Fp, elp = eval_ewald_nb(
        Rp, c3, c2, c1, c0, M, n_seg, u_min, u_max, du, inv_du, Rm2,
        V_flat, nx, ny, inv_dx, inv_dy, v_self, mode_code,
        theta, Ch, Lx, Ly, has_Lx, has_Ly,
        kappa_y, ay_soft, eps_pin, Q_pin
    )

    acc_count = 0
    prop_r2 = 0.0
    acc_r2 = 0.0
    elo = el.copy()
    inv_2dt = 0.5 / dt

    for w in range(W):
        s_fwd = 0.0
        s_rev = 0.0
        wr2 = 0.0
        for i in range(N):
            fx = Fp[w, i, 0]; fy = Fp[w, i, 1]
            v2dt = (fx * fx + fy * fy) * dt
            if v2dt > 1e-10:
                fac = (-1.0 + math.sqrt(1.0 + 2.0 * v2dt)) / v2dt
                fpcx = fx * fac; fpcy = fy * fac
            else:
                fpcx = fx; fpcy = fy
            fcm = math.sqrt(fpcx * fpcx + fpcy * fpcy)
            if fcm > v_cap:
                sc = v_cap / fcm
                fpcx *= sc; fpcy *= sc

            drx = Rp[w, i, 0] - R[w, i, 0]
            dry = Rp[w, i, 1] - R[w, i, 1]
            if has_Lx:
                drx -= Lx * round(drx * inv_Lx)
            if has_Ly:
                dry -= Ly * round(dry * inv_Ly)
            wr2 += drx * drx + dry * dry
            ax = drx - Fc[w, i, 0] * dt
            ay = dry - Fc[w, i, 1] * dt
            bx = -drx - fpcx * dt
            by = -dry - fpcy * dt
            s_fwd += ax * ax + ay * ay
            s_rev += bx * bx + by * by

        prop_r2 += wr2
        la = 2.0 * (lpp[w] - lp[w]) - (s_rev - s_fwd) * inv_2dt
        if math.log(unif_acc[w]) < la:
            acc_count += 1
            acc_r2 += wr2
            lp[w] = lpp[w]
            el[w] = elp[w]
            for i in range(N):
                R[w, i, 0] = Rp[w, i, 0]
                R[w, i, 1] = Rp[w, i, 1]
                F[w, i, 0] = Fp[w, i, 0]
                F[w, i, 1] = Fp[w, i, 1]

    if not has_Ly:
        for w in range(W):
            ym = 0.0
            for i in range(N):
                ym += R[w, i, 1]
            ym /= N
            for i in range(N):
                R[w, i, 1] -= ym

    ar = acc_count / W
    dte = dt * (acc_r2 / prop_r2) if prop_r2 > 0.0 else dt * ar
    cap = 0.4 * math.sqrt(N / max(dte, 1e-6))

    nc = np.empty(W, dtype=np.int64)
    tot_c = 0
    for w in range(W):
        dE = 0.5 * N * (elo[w] + el[w]) - E_ref
        if dE > cap:
            dE = cap
        elif dE < -cap:
            dE = -cap
        c = int(math.floor(math.exp(-dte * dE) + unif_br[w]))
        if c < 0:
            c = 0
        elif c > 5:
            c = 5
        nc[w] = c
        tot_c += c

    return nc, tot_c, ar, dte


def unpack_ji(jas, itab):
    c3 = np.ascontiguousarray(jas.c3, dtype=np.float64)
    c2 = np.ascontiguousarray(jas.c2, dtype=np.float64)
    c1 = np.ascontiguousarray(jas.c1, dtype=np.float64)
    c0 = np.ascontiguousarray(jas.c0, dtype=np.float64)
    mode_code = 1 if itab.mode == '1D' else 2
    V_flat = np.ascontiguousarray(itab.V_flat, dtype=np.float64)
    return (c3, c2, c1, c0, int(jas.M), int(jas.n_seg), float(jas.u_min), float(jas.u_max),
            float(jas.du), float(jas.inv_du), float(jas.Rm2),
            V_flat, int(itab.nx), int(itab.ny), float(itab.inv_dx), float(itab.inv_dy), float(itab.v_self), mode_code)


def init_stripe_config(W, N, Lx, Ly, M_stripes, sy=2.0, seed=0):
    rng = np.random.default_rng(seed)
    R = np.zeros((W, N, 2))
    per = N // M_stripes
    d = Ly / M_stripes
    for s in range(M_stripes):
        i0, i1 = s * per, (s + 1) * per
        R[:, i0:i1, 0] = (((np.arange(per) + 0.5) * Lx / per)[None, :] + rng.uniform(-0.1, 0.1, (W, per))) % Lx
        R[:, i0:i1, 1] = (s * d + rng.normal(0.0, sy, (W, per))) % Ly
    return R


def compute_ims_fast(R, w_desc, Lx, Ly, M_stripes, theta, Ch, img_tab, tab_1d, w_list):
    """Evaluate Qingyun Qian's (#9964) IMS cross-strip energy B, valley fraction eta, and K_cut."""
    W, N, _ = R.shape
    d = Ly / M_stripes
    s2 = math.sin(theta) ** 2; Ch12 = Ch ** 12
    iu, ju = np.triu_indices(N, k=1)
    wt = w_desc / np.sum(w_desc)

    dx = R[:, iu, 0] - R[:, ju, 0]; dx -= Lx * np.round(dx / Lx)
    dy = R[:, iu, 1] - R[:, ju, 1]; dy -= Ly * np.round(dy / Ly)
    r2 = dx * dx + dy * dy
    v_bare = (1.0 - 3.0 * s2 * (dx * dx / r2)) / (r2 * np.sqrt(r2)) + Ch12 / (r2 ** 6)
    v_img = img_tab.eval_img(dx, dy)
    v_pair_tot = v_bare + v_img
    dv_img_cross = v_img - tab_1d.eval_img(dx, dy)
    dv_self_cross = 0.5 * (img_tab.v_self - tab_1d.v_self)

    y_all = R[:, :, 1] % Ly
    j_near = np.round(y_all / d).astype(int) % M_stripes
    y_loc = (y_all - j_near * d + 0.5 * d) % d - 0.5 * d
    res = {}
    for w in w_list:
        core_half = 0.5 * (d - w)
        u2 = np.zeros((W, N, M_stripes))
        for j in range(M_stripes):
            dist = np.abs((y_all - j * d + 0.5 * Ly) % Ly - 0.5 * Ly)
            t = np.clip((dist - core_half) / w, 0.0, 1.0)
            u2[:, :, j] = np.where(dist <= core_half, 1.0, np.where(dist < core_half + w, np.cos(0.5 * np.pi * t) ** 2, 0.0))
        eta_w = float(np.sum(wt * np.mean((np.abs(y_loc) > core_half).astype(float), axis=1)))
        K_cut = (np.pi ** 2 / (8.0 * w * w)) * eta_w
        same_lbl = np.sum(u2[:, iu, :] * u2[:, ju, :], axis=2)
        B_w = (np.sum((1.0 - same_lbl) * v_pair_tot + same_lbl * dv_img_cross, axis=1) / N) + dv_self_cross
        B_val = float(np.sum(wt * B_w))
        res[w] = {'eta': eta_w, 'K_cut': K_cut, 'B': B_val, 'ims_rhs': B_val - K_cut}
    return res


def eval_mixed_obdm_y(R, jas, Lx, Ly, d):
    W, N, _ = R.shape
    eye = np.eye(N, dtype=bool)[None, :, :]
    dx = R[:, :, None, 0] - R[:, None, :, 0]; dx -= Lx * np.round(dx / Lx)
    dy = R[:, :, None, 1] - R[:, None, :, 1]; dy -= Ly * np.round(dy / Ly)
    dx_s = np.where(eye, 1e6, dx); dy_s = np.where(eye, 1e6, dy)
    lf0 = jas.eval_log_f(dx_s.reshape(W, -1), dy_s.reshape(W, -1), (dx_s * dx_s + dy_s * dy_s).reshape(W, -1))
    s0 = np.sum(np.where(eye, 0.0, lf0.reshape(W, N, N)), axis=2)
    out = []
    for ds in (0.5 * d, d):
        dyn = dy + ds; dyn -= Ly * np.round(dyn / Ly)
        dyn_s = np.where(eye, 1e6, dyn)
        lf1 = jas.eval_log_f(dx_s.reshape(W, -1), dyn_s.reshape(W, -1), (dx_s * dx_s + dyn_s * dyn_s).reshape(W, -1))
        s1 = np.sum(np.where(eye, 0.0, lf1.reshape(W, N, N)), axis=2)
        out.append(float(np.mean(np.exp(np.clip(s1 - s0, -50.0, 30.0)))))
    return out[0], out[1]


_G_JAS = {}
_G_ITAB = {}


def worker(task):
    jas = _G_JAS[task['jk']]
    itab = _G_ITAB[task['ik']]
    theta, Ch, N, Lx, Ly = task['theta'], task['Ch'], task['N'], task['Lx'], task['Ly']
    W = task['W']; seed = task['seed']
    rng = np.random.default_rng(seed)
    has_Lx = True; has_Ly = (Ly is not None)
    Lx_f = float(Lx); Ly_f = float(Ly) if has_Ly else 0.0
    args_ji = unpack_ji(jas, itab)
    kap = task.get('kappa_y', 0.0)
    eps_p = task.get('eps', 0.0)
    M_s = task.get('M_s', 1)
    Q_pin = (2.0 * np.pi * M_s / Ly_f) if (eps_p != 0.0 and has_Ly) else 0.0

    kind = task['kind']
    sy = task.get('sy_init', 3.5)
    if kind == 'dmc_two_stripes':
        d_sep = task['d_sep']
        h = N // 2
        R = np.zeros((W, N, 2))
        R[:, :h, 0] = (((np.arange(h) + 0.5) * Lx_f / h)[None, :] + rng.uniform(-0.1, 0.1, (W, h))) % Lx_f
        R[:, :h, 1] = -0.5 * d_sep + rng.normal(0.0, sy, (W, h))
        R[:, h:, 0] = (((np.arange(N - h) + 0.5) * Lx_f / (N - h))[None, :] + rng.uniform(-0.1, 0.1, (W, N - h))) % Lx_f
        R[:, h:, 1] = +0.5 * d_sep + rng.normal(0.0, sy, (W, N - h))
        R[:, :, 1] -= np.mean(R[:, :, 1], axis=1, keepdims=True)
    elif kind == 'dmc_pinned':
        if sy is None:
            R = np.zeros((W, N, 2))
            R[:, :, 0] = rng.uniform(0.0, Lx_f, (W, N))
            R[:, :, 1] = rng.uniform(0.0, Ly_f, (W, N))
        else:
            R = init_stripe_config(W, N, Lx_f, Ly_f, M_s, sy=min(sy, 0.35 * (Ly_f / M_s)), seed=seed + 2000)
    elif kind == 'dmc_box':
        R = np.zeros((W, N, 2))
        R[:, :, 0] = rng.uniform(0.0, Lx_f, (W, N))
        R[:, :, 1] = rng.uniform(0.0, Ly_f, (W, N))
    elif has_Ly:
        R = init_stripe_config(W, N, Lx_f, Ly_f, M_s, sy=min(sy, 0.35 * (Ly_f / M_s)), seed=seed + 1000)
    else:
        R = np.zeros((W, N, 2))
        R[:, :, 0] = (((np.arange(N) + 0.5) * Lx_f / N)[None, :] + rng.uniform(-0.1, 0.1, (W, N))) % Lx_f
        R[:, :, 1] = rng.normal(0.0, sy, (W, N))
        R[:, :, 1] -= np.mean(R[:, :, 1], axis=1, keepdims=True)

    lp, F, el = eval_ewald_nb(R, *args_ji, theta, Ch, Lx_f, Ly_f, has_Lx, has_Ly, kap, 2.5, eps_p, Q_pin)
    for _ in range(120):
        Rp = R + rng.normal(0.0, 0.14, R.shape)
        Rp[:, :, 0] %= Lx_f
        if has_Ly: Rp[:, :, 1] %= Ly_f
        else: Rp[:, :, 1] -= np.mean(Rp[:, :, 1], axis=1, keepdims=True)
        lpp, Fp, elp = eval_ewald_nb(Rp, *args_ji, theta, Ch, Lx_f, Ly_f, has_Lx, has_Ly, kap, 2.5, eps_p, Q_pin)
        acc = np.log(rng.uniform(size=len(R))) < 2.0 * (lpp - lp)
        R[acc] = Rp[acc]; lp[acc] = lpp[acc]; F[acc] = Fp[acc]; el[acc] = elp[acc]

    Wt = W
    E_avg = float(el.mean()) * N; E_ref = E_avg
    n_th1, n_th2, n_me = task['n_th1'], task['n_th2'], task['n_me']
    dt_th, dt_me = task['dt_th'], task['dt_me']
    n_th = n_th1 + n_th2
    es = np.empty(n_me); accs = np.empty(n_me)
    yrs = []; sqs = []
    fw_steps = 200; snap_R = None; snap_id = None
    yrms_pure_l = []; kurt_pure_l = []
    hl_l = []; hr_l = []; Sq_p_l = []; S1_p_l = []; cQ_l = []
    Q_box = (2.0 * np.pi * M_s / Ly_f) if has_Ly else 0.0
    Q1_box = (2.0 * np.pi / Ly_f) if has_Ly else 0.0
    d_cell = (Ly_f / M_s) if has_Ly else 0.0
    do_ims = (kind == 'dmc_pinned' and M_s >= 2)
    tab1 = _G_ITAB[task['tab1_key']] if do_ims else None
    w_list = [0.2 * d_cell, 0.3 * d_cell, 0.4 * d_cell] if do_ims else []
    ims_l = {w: [] for w in w_list}
    mix_obdm = None

    for it in range(n_th + n_me):
        dt = dt_th if it < n_th1 else dt_me
        Wn = len(R)
        nc, tot_c, ar, dte = dmc_step_unr_nb(
            R, lp, F, el, *args_ji, theta, Ch, Lx_f, Ly_f, has_Lx, has_Ly,
            kap, 2.5, eps_p, Q_pin, dt, E_ref, 20.0,
            rng.normal(0.0, 1.0, R.shape), rng.uniform(size=Wn), rng.uniform(size=Wn)
        )
        if tot_c == 0: nc[np.argmin(el)] = Wt
        idx = np.repeat(np.arange(Wn), nc)
        if len(idx) > 3 * Wt: idx = rng.choice(idx, size=Wt, replace=False)
        R = R[idx]; lp = lp[idx]; F = F[idx]; el = el[idx]
        if snap_id is not None: snap_id = snap_id[idx]
        E_avg = 0.98 * E_avg + 0.02 * float(el.mean()) * N
        E_ref = E_avg - (0.1 / max(dte, 1e-5)) * math.log(len(R) / Wt)

        if it >= n_th:
            im = it - n_th
            es[im] = float(el.mean()); accs[im] = ar
            if im % 40 == 0:
                if not has_Ly:
                    yr = R[:, :, 1] - np.mean(R[:, :, 1], axis=1, keepdims=True)
                    yrs.append(float(np.sqrt(np.mean(yr * yr))))
                else:
                    rhoQ = np.sum(np.exp(-1j * Q_box * R[:, :, 1]), axis=1)
                    sqs.append(float(np.mean(np.abs(rhoQ) ** 2) / N))
            if im % fw_steps == 0:
                if snap_R is not None:
                    wd = np.bincount(snap_id, minlength=len(snap_R)).astype(np.float64)
                    if wd.sum() > 0:
                        wt = wd / wd.sum()
                        if not has_Ly:
                            yr_s = snap_R[:, :, 1] - np.mean(snap_R[:, :, 1], axis=1, keepdims=True)
                            y2 = np.sum(wt * np.mean(yr_s * yr_s, axis=1))
                            y4 = np.sum(wt * np.mean(yr_s ** 4, axis=1))
                            yrms_pure_l.append(float(math.sqrt(y2)))
                            kurt_pure_l.append(float(y4 / max(y2 * y2, 1e-12)))
                        elif kind == 'dmc_pinned':
                            rhoQ = np.sum(np.exp(-1j * Q_pin * snap_R[:, :, 1]), axis=1)
                            rho1 = np.sum(np.exp(-1j * Q1_box * snap_R[:, :, 1]), axis=1)
                            Sq_p_l.append(float(np.sum(wt * (np.abs(rhoQ) ** 2)) / N))
                            S1_p_l.append(float(np.sum(wt * (np.abs(rho1) ** 2)) / N))
                            cQ_l.append(float(np.sum(wt * np.mean(np.cos(Q_pin * snap_R[:, :, 1]), axis=1))))
                            yf = (snap_R[:, :, 1] + 0.5 * d_cell) % d_cell - 0.5 * d_cell
                            hl, _ = np.histogram(yf.ravel(), bins=24, range=(-0.5 * d_cell, 0.5 * d_cell),
                                                 weights=np.repeat(wd, N), density=True)
                            hl_l.append(hl)
                            yr = (snap_R[:, :, 1] + (np.angle(rhoQ) / Q_pin)[:, None] + 0.5 * d_cell) % d_cell - 0.5 * d_cell
                            hr, _ = np.histogram(yr.ravel(), bins=24, range=(-0.5 * d_cell, 0.5 * d_cell),
                                                 weights=np.repeat(wd, N), density=True)
                            hr_l.append(hr)
                            if do_ims:
                                il = compute_ims_fast(snap_R, wd, Lx_f, Ly_f, M_s, theta, Ch, itab, tab1, w_list)
                                for wv in w_list:
                                    ims_l[wv].append(il[wv])
                snap_R = R.copy(); snap_id = np.arange(len(R))
            if it == n_th + n_me - 1 and task.get('do_mix_obdm', False):
                mix_obdm = eval_mixed_obdm_y(R[:min(80, len(R))], jas, Lx_f, Ly_f, d_cell)

    blks = [round(float(b.mean()), 6) for b in np.array_split(es, 4)]
    out = {
        'dataset': task['dataset'], 'group': task['group'], 'kind': kind, 'seed': seed,
        'theta': theta, 'Ch': Ch, 'N': N, 'Lx': Lx, 'Ly': Ly, 'nu': round(N / Lx, 6),
        'dt': dt_me, 'Rm': task['Rm'], 'W': W, 'kappa_y': kap,
        'e': float(es.mean()), 'e_blks': blks, 'acc': float(accs.mean()),
        'v_self_half': float(0.5 * itab.v_self),
    }
    if not has_Ly:
        out['y_rms'] = float(np.mean(yrs)) if yrs else 0.0
        out['y_rms_1st'] = float(np.mean(yrs[:len(yrs)//2])) if len(yrs) >= 2 else 0.0
        out['y_rms_2nd'] = float(np.mean(yrs[len(yrs)//2:])) if len(yrs) >= 2 else 0.0
        out['y_rms_pure'] = float(np.mean(yrms_pure_l)) if yrms_pure_l else 0.0
        out['kurt_pure'] = float(np.mean(kurt_pure_l)) if kurt_pure_l else 0.0
    else:
        out['Sq'] = float(np.mean(sqs)) if sqs else 0.0
    if kind == 'dmc_pinned':
        hl = np.mean(hl_l, axis=0); hr = np.mean(hr_l, axis=0); nb = 1.0 / d_cell
        cQ_m = float(np.mean(cQ_l))
        out['init'] = 'uni' if sy is None else 'str'
        out['eps'] = eps_p
        out['e_unpin'] = float(es.mean()) + eps_p * cQ_m
        out['Sq_pure'] = float(np.mean(Sq_p_l))
        out['S1_pure'] = float(np.mean(S1_p_l))
        out['cosQ'] = cQ_m
        out['f_leg_lab'] = float(1.0 / np.mean(nb / np.maximum(hl, 1e-12))) if hl.min() > 1e-8 else 0.0
        out['f_leg_rel'] = float(1.0 / np.mean(nb / np.maximum(hr, 1e-12))) if hr.min() > 1e-8 else 0.0
        out['nmin_lab'] = float(hl.min() / nb)
        out['nmin_rel'] = float(hr.min() / nb)
        out['cs_val'] = float(np.mean(np.sqrt(np.maximum(hr, 0.0) * np.maximum(np.roll(hr, 12), 0.0)) / nb))
        if mix_obdm is not None:
            out['mix_obdm'] = [float(mix_obdm[0]), float(mix_obdm[1])]
        if do_ims:
            bw = max(w_list, key=lambda wv: np.mean([x['ims_rhs'] for x in ims_l[wv]]))
            out['ims_w_over_d'] = float(bw / d_cell)
            out['ims_B'] = float(np.mean([x['B'] for x in ims_l[bw]]))
            out['ims_eta'] = float(np.mean([x['eta'] for x in ims_l[bw]]))
            out['ims_K'] = float(np.mean([x['K_cut'] for x in ims_l[bw]]))
            out['ims_rhs'] = float(np.mean([x['ims_rhs'] for x in ims_l[bw]]))
    return out


def main():
    t0 = time.time()
    tasks = []

    # --------------------------------------------------------------------------
    # DATASET A: Isolated-stripe linear-density EOS at theta=1.08, Ch=0.33, Lx=8.0
    # Matched dt=0.0025, Rm=3.5, W=240, n=6 seeds near minimum, n=4 seeds in wings.
    # --------------------------------------------------------------------------
    eos108_specs = [
        (8, 4), (12, 6), (16, 6), (20, 6), (24, 6), (28, 6), (32, 6), (36, 4), (40, 4), (48, 4)
    ]
    for N, nsd in eos108_specs:
        nu = N / 8.0
        for s in range(nsd):
            tasks.append({
                'dataset': 'A_eos108_Lx8', 'group': f'EOS108 Lx8 nu={nu:4.1f}',
                'kind': 'dmc_energy', 'theta': 1.08, 'Ch': 0.33, 'N': N, 'Lx': 8.0, 'Ly': None,
                'Rm': 3.5, 'dt_th': 0.0040, 'dt_me': 0.0025,
                'n_th1': 1500, 'n_th2': 400, 'n_me': 3200, 'W': 240,
                'sy_init': 3.6 if N <= 24 else 4.2, 'seed': 101000 + N * 10 + s,
            })

    # Systematics checks at equilibrium nu=3.0 (N=24, Lx=8.0): dt=0.0010 and kappa_y=0.06
    for s in range(4):
        tasks.append({
            'dataset': 'A_sys108', 'group': 'SYS108 nu=3.0 d=inf dt=.0010',
            'kind': 'dmc_energy', 'theta': 1.08, 'Ch': 0.33, 'N': 24, 'Lx': 8.0, 'Ly': None,
            'Rm': 3.5, 'dt_th': 0.0030, 'dt_me': 0.0010,
            'n_th1': 1500, 'n_th2': 500, 'n_me': 3400, 'W': 240,
            'sy_init': 3.8, 'seed': 102000 + s,
        })
        tasks.append({
            'dataset': 'A_sys108', 'group': 'SYS108 nu=3.0 d=inf kap=.06',
            'kind': 'dmc_energy', 'theta': 1.08, 'Ch': 0.33, 'N': 24, 'Lx': 8.0, 'Ly': None,
            'Rm': 3.5, 'dt_th': 0.0040, 'dt_me': 0.0025,
            'n_th1': 1500, 'n_th2': 400, 'n_me': 3200, 'W': 240, 'kappa_y': 0.06,
            'sy_init': 3.8, 'seed': 102100 + s,
        })
    # 2-stripe fission vs single compressed stripe at total nu=6.0 (N=48, Lx=8.0, matched Rm=2.7, dt=0.0015)
    for s in range(3):
        tasks.append({
            'dataset': 'A_fission', 'group': 'FISS108 nu=6.0 1-stripe',
            'kind': 'dmc_energy', 'theta': 1.08, 'Ch': 0.33, 'N': 48, 'Lx': 8.0, 'Ly': None,
            'Rm': 2.7, 'dt_th': 0.0025, 'dt_me': 0.0015,
            'n_th1': 1400, 'n_th2': 400, 'n_me': 2600, 'W': 220,
            'sy_init': 4.5, 'seed': 103000 + s,
        })
        tasks.append({
            'dataset': 'A_fission', 'group': 'FISS108 nu=6.0 2-stripes d0=20',
            'kind': 'dmc_two_stripes', 'theta': 1.08, 'Ch': 0.33, 'N': 48, 'Lx': 8.0, 'Ly': None,
            'Rm': 2.7, 'dt_th': 0.0025, 'dt_me': 0.0015,
            'n_th1': 1400, 'n_th2': 400, 'n_me': 2600, 'W': 220,
            'sy_init': 3.6, 'd_sep': 20.0, 'seed': 103100 + s,
        })

    # --------------------------------------------------------------------------
    # DATASET B: Finite-Lx scaling check at Lx=12.0 (theta=1.08, Ch=0.33, Rm=3.5)
    # --------------------------------------------------------------------------
    for N in [18, 24, 30, 36, 42, 48]:
        nu = N / 12.0
        for s in range(3):
            tasks.append({
                'dataset': 'B_eos108_Lx12', 'group': f'EOS108 Lx12 nu={nu:4.1f}',
                'kind': 'dmc_energy', 'theta': 1.08, 'Ch': 0.33, 'N': N, 'Lx': 12.0, 'Ly': None,
                'Rm': 3.5, 'dt_th': 0.0040, 'dt_me': 0.0025,
                'n_th1': 1400, 'n_th2': 400, 'n_me': 2800, 'W': 220,
                'sy_init': 3.8, 'seed': 110000 + N * 10 + s,
            })

    # --------------------------------------------------------------------------
    # DATASET C: Matched-dt multi-seed periodic arrays at equilibrium nu*=3.0
    # and surrounding (nu, d) grid (nu=2.0, 2.5, 3.0, 3.5, 4.0) at Lx=8.0
    # --------------------------------------------------------------------------
    # Primary full curve at nu=3.0 (N=24, Lx=8.0, n=6 seeds per spacing)
    for d in [6.0, 8.0, 12.0, 16.0, 20.0, 24.0]:
        Rm = min(3.5, 0.48 * min(8.0, d))
        for s in range(6):
            tasks.append({
                'dataset': 'C_arr108_nu30', 'group': f'ARR108 nu=3.0 d={d:4.1f}',
                'kind': 'dmc_energy', 'theta': 1.08, 'Ch': 0.33, 'N': 24, 'Lx': 8.0, 'Ly': d, 'M_s': 1,
                'Rm': Rm, 'dt_th': 0.0040, 'dt_me': 0.0025,
                'n_th1': 1500, 'n_th2': 400, 'n_me': 3200, 'W': 240,
                'sy_init': 3.6, 'seed': 120000 + int(d) * 10 + s,
            })
    # Matched dt=0.0010 check at nu=3.0, d=24.0
    for s in range(4):
        tasks.append({
            'dataset': 'A_sys108', 'group': 'SYS108 nu=3.0 d=24.0 dt=.0010',
            'kind': 'dmc_energy', 'theta': 1.08, 'Ch': 0.33, 'N': 24, 'Lx': 8.0, 'Ly': 24.0, 'M_s': 1,
            'Rm': 3.5, 'dt_th': 0.0030, 'dt_me': 0.0010,
            'n_th1': 1500, 'n_th2': 500, 'n_me': 3400, 'W': 240,
            'sy_init': 3.6, 'seed': 121000 + s,
        })
    # Surrounding (nu, d) grid at Lx=8.0: nu=2.0 (full d=6..24, n=4), nu=2.5 (d=12,16,24, n=4),
    # nu=3.5 (d=12,16,20,24, n=4), nu=4.0 (d=12,16,24, n=3)
    grid_specs = [
        (16, 2.0, [6.0, 8.0, 12.0, 16.0, 20.0, 24.0], 4),
        (20, 2.5, [12.0, 16.0, 24.0], 4),
        (28, 3.5, [12.0, 16.0, 20.0, 24.0], 4),
        (32, 4.0, [12.0, 16.0, 24.0], 3),
    ]
    for N, nu, ds, nsd in grid_specs:
        for d in ds:
            Rm = min(3.5, 0.48 * min(8.0, d))
            for s in range(nsd):
                tasks.append({
                    'dataset': 'C_arr108_grid', 'group': f'ARR108 nu={nu:3.1f} d={d:4.1f}',
                    'kind': 'dmc_energy', 'theta': 1.08, 'Ch': 0.33, 'N': N, 'Lx': 8.0, 'Ly': d, 'M_s': 1,
                    'Rm': Rm, 'dt_th': 0.0040, 'dt_me': 0.0025,
                    'n_th1': 1500, 'n_th2': 400, 'n_me': 3200, 'W': 240,
                    'sy_init': 3.6, 'seed': 125000 + N * 1000 + int(d) * 10 + s,
                })

    # --------------------------------------------------------------------------
    # DATASET D: Second parameter point theta=1.12, Ch=0.33, Lx=6.4, dt=0.0010, Rm=2.2
    # Isolated-stripe EOS (nu=1.25..6.25) + periodic arrays at equilibrium nu=2.50 & 1.88
    # --------------------------------------------------------------------------
    for N in [8, 12, 16, 20, 24, 32, 40]:
        nu = N / 6.4
        for s in range(4):
            tasks.append({
                'dataset': 'D_eos112_Lx64', 'group': f'EOS112 Lx6.4 nu={nu:4.2f}',
                'kind': 'dmc_energy', 'theta': 1.12, 'Ch': 0.33, 'N': N, 'Lx': 6.4, 'Ly': None,
                'Rm': 2.2, 'dt_th': 0.0020, 'dt_me': 0.0010,
                'n_th1': 1500, 'n_th2': 500, 'n_me': 3200, 'W': 240,
                'sy_init': 1.9, 'seed': 130000 + N * 10 + s,
            })
    for N, nu in [(12, 1.875), (16, 2.50)]:
        for d in [6.0, 8.0, 12.0, 16.0, 20.0]:
            for s in range(4):
                tasks.append({
                    'dataset': 'D_arr112', 'group': f'ARR112 nu={nu:4.2f} d={d:4.1f}',
                    'kind': 'dmc_energy', 'theta': 1.12, 'Ch': 0.33, 'N': N, 'Lx': 6.4, 'Ly': d, 'M_s': 1,
                    'Rm': 2.2, 'dt_th': 0.0020, 'dt_me': 0.0010,
                    'n_th1': 1500, 'n_th2': 500, 'n_me': 3200, 'W': 240,
                    'sy_init': 1.9, 'seed': 135000 + N * 1000 + int(d) * 10 + s,
                })

    # --------------------------------------------------------------------------
    # DATASET E: Dual-start ([str] vs [uni]) M=1 coherence at equilibrium nu=3.0
    # (theta=1.08, Ch=0.33, N=18, Lx=6.0, eps=0.010, eta_s=0, tau_th > d^2/8, n=3 seeds)
    # --------------------------------------------------------------------------
    m1_nu3_specs = [
        (12.0, 0.0050,  6500, 400, 3200, 90, 3, 141000),
        (16.0, 0.0060,  9000, 400, 3200, 90, 3, 142000),
        (20.0, 0.0060, 11500, 400, 3200, 90, 3, 143000),
        (24.0, 0.0060, 14000, 400, 3200, 90, 3, 144000),
    ]
    for d_v, dt_t, nth1, nth2, nme, Wp, n_sd, sdb in m1_nu3_specs:
        for sy_v, lbl in [(min(2.8, 0.35 * d_v), 'str'), (None, 'uni')]:
            for s in range(n_sd):
                tasks.append({
                    'dataset': 'E_coh108_nu30', 'group': f'M1 nu=3.0 d={d_v:4.1f} [{lbl}]',
                    'kind': 'dmc_pinned', 'theta': 1.08, 'Ch': 0.33, 'N': 18, 'M_s': 1,
                    'Lx': 6.0, 'Ly': d_v, 'eps': 0.010, 'Rm': 2.8,
                    'dt_th': dt_t, 'dt_me': 0.0025, 'n_th1': nth1, 'n_th2': nth2, 'n_me': nme,
                    'W': Wp, 'sy_init': sy_v, 'seed': sdb + (0 if lbl == 'str' else 20) + s,
                })

    # --------------------------------------------------------------------------
    # DATASET F: Isolated 1D stripe vs 2D periodic square box across phase diagram
    # --------------------------------------------------------------------------
    fgh_tasks = []
    pd_specs = [
        ("Ch0.33 th1.06", 1.06, 0.33, 1.5, 0.100,  0.0025, 3.2,  3.0, 4, 160,  800, 300, 2000),
        ("Ch0.33 th1.08", 1.08, 0.33, 2.0, 0.2023, 0.0025, 3.5,  3.6, 4, 180,  800, 300, 2200),
        ("Ch0.33 th1.10", 1.10, 0.33, 2.2, 0.312,  0.0018, 2.5,  2.0, 4, 160,  800, 300, 2000),
        ("Ch0.33 th1.12", 1.12, 0.33, 2.5, 0.413,  0.0010, 2.2,  1.9, 4, 200, 1200, 400, 2600),
        ("Ch0.33 th1.16", 1.16, 0.33, 3.0, 0.649,  0.0007, 1.45, 1.2, 4, 160,  800, 300, 2000),
        ("Ch0.33 th1.24", 1.24, 0.33, 3.8, 1.350,  0.0005, 1.0,  1.0, 4, 160,  800, 300, 2000),
        ("Ch0.29 th1.06", 1.06, 0.29, 2.0, 0.300,  0.0012, 1.4,  1.2, 4, 160,  800, 300, 2000),
    ]
    for k, (pfx, th, ch, nu1, rho2, dt_k, rm_k, sy1, n_sd, W_k, nth1, nth2, nme) in enumerate(pd_specs):
        N_p = 16
        L_sq = math.sqrt(N_p / rho2)
        Lx1 = N_p / nu1
        for s in range(n_sd):
            fgh_tasks.append({
                'dataset': 'F_phase_diag', 'group': f'PD {pfx} 1-str',
                'kind': 'dmc_energy', 'theta': th, 'Ch': ch, 'N': N_p, 'Lx': Lx1, 'Ly': None,
                'sy_init': sy1, 'dt_th': 2.0 * dt_k, 'dt_me': dt_k, 'n_th1': nth1, 'n_th2': nth2, 'n_me': nme,
                'W': W_k, 'Rm': min(rm_k, 0.48 * Lx1), 'seed': 150000 + k * 40 + s,
            })
            fgh_tasks.append({
                'dataset': 'F_phase_diag', 'group': f'PD {pfx} 2D-box',
                'kind': 'dmc_box', 'theta': th, 'Ch': ch, 'N': N_p, 'Lx': L_sq, 'Ly': L_sq,
                'sy_init': 0.0, 'dt_th': 2.0 * dt_k, 'dt_me': dt_k, 'n_th1': nth1, 'n_th2': nth2, 'n_me': nme,
                'W': W_k, 'Rm': min(rm_k, 0.48 * L_sq), 'seed': 150000 + k * 40 + 20 + s,
            })

    # --------------------------------------------------------------------------
    # DATASET G: Dual-start M=1 coherence at nu=2.0 (N=12, Lx=6.0, tau_th > d^2/8)
    # --------------------------------------------------------------------------
    m1_nu2_specs = [
        (12.0, 0.0050,  6500, 400, 3200, 80, 3, 161000),
        (16.0, 0.0060,  9000, 400, 3200, 80, 3, 162000),
        (20.0, 0.0060, 11500, 400, 3200, 80, 3, 163000),
        (24.0, 0.0060, 14000, 400, 3200, 80, 3, 164000),
    ]
    for d_v, dt_t, nth1, nth2, nme, Wp, n_sd, sdb in m1_nu2_specs:
        for sy_v, lbl in [(min(2.5, 0.35 * d_v), 'str'), (None, 'uni')]:
            for s in range(n_sd):
                fgh_tasks.append({
                    'dataset': 'G_coh108_nu20', 'group': f'M1 nu=2.0 d={d_v:4.1f} [{lbl}]',
                    'kind': 'dmc_pinned', 'theta': 1.08, 'Ch': 0.33, 'N': 12, 'M_s': 1,
                    'Lx': 6.0, 'Ly': d_v, 'eps': 0.010, 'Rm': 2.8,
                    'dt_th': dt_t, 'dt_me': 0.0025, 'n_th1': nth1, 'n_th2': nth2, 'n_me': nme,
                    'W': Wp, 'sy_init': sy_v, 'seed': sdb + (0 if lbl == 'str' else 20) + s,
                })

    # --------------------------------------------------------------------------
    # DATASET H: Dual-start M=2 IMS (#9964) audit & mixed-OBDM bias diagnostic
    # (N=24, Lx=6.0, nu=2.0, eps=0.010, eta_s=0, tau_th=30.8, n=3 seeds each)
    # --------------------------------------------------------------------------
    for d_v in [12.0, 16.0, 20.0, 24.0]:
        for sy_v, lbl in [(min(2.5, 0.35 * d_v), 'str'), (None, 'uni')]:
            for s in range(3):
                fgh_tasks.append({
                    'dataset': 'H_ims108_M2', 'group': f'M2 nu=2.0 d={d_v:4.1f} [{lbl}]',
                    'kind': 'dmc_pinned', 'theta': 1.08, 'Ch': 0.33, 'N': 24, 'M_s': 2,
                    'Lx': 6.0, 'Ly': 2.0 * d_v, 'eps': 0.010, 'Rm': 2.6,
                    'dt_th': 0.0060, 'dt_me': 0.0025, 'n_th1': 5000, 'n_th2': 300, 'n_me': 2200,
                    'W': 65, 'sy_init': sy_v,
                    'seed': 170000 + int(d_v) * 40 + (0 if lbl == 'str' else 20) + s,
                    'do_mix_obdm': (d_v >= 24.0 and lbl == 'str' and s == 0),
                })

    append_fgh = ("--append-fgh" in sys.argv)
    if append_fgh:
        tasks = fgh_tasks
    else:
        tasks.extend(fgh_tasks)

    # Precompute unique tables once before fork
    t_pre = time.time()
    tb = {}
    for t in tasks:
        th, ch, rm = t['theta'], t['Ch'], round(float(t['Rm']), 6)
        jk = (th, ch, rm)
        if jk not in _G_JAS:
            if (th, ch) not in tb:
                _, _, r_g, g = solve_two_body_ground(th, ch, M=6, Nr=420, rmin=0.09, rmax=40.0)
                tb[(th, ch)] = (r_g, g)
            _G_JAS[jk] = SmoothAnisoJastrow(th, ch, R_m=rm, R_in_frac=0.50, M=4, pre_2b=tb[(th, ch)])
        t['jk'] = jk
        Ly_r = None if t['Ly'] is None else round(float(t['Ly']), 6)
        ik = (round(float(t['Lx']), 6), Ly_r, th, ch)
        if ik not in _G_ITAB:
            _G_ITAB[ik] = FastImageTable(t['Lx'], t['Ly'], th, ch, ymax_1d=60.0)
        t['ik'] = ik
        if t['kind'] == 'dmc_pinned' and t.get('M_s', 1) >= 2:
            ik1 = (round(float(t['Lx']), 6), None, th, ch)
            if ik1 not in _G_ITAB:
                _G_ITAB[ik1] = FastImageTable(t['Lx'], None, th, ch, ymax_1d=60.0)
            t['tab1_key'] = ik1

    # Warm up JIT once before fork
    first_jk = next(iter(_G_JAS))
    first_ik = next(iter(_G_ITAB))
    _aj = unpack_ji(_G_JAS[first_jk], _G_ITAB[first_ik])
    _R0 = np.random.default_rng(0).uniform(0.0, 6.0, (8, 8, 2))
    _lp, _F, _el = eval_ewald_nb(_R0, *_aj, 1.08, 0.33, 6.0, 0.0, True, False, 0.0, 2.5, 0.0, 0.0)
    _ = dmc_step_unr_nb(_R0, _lp, _F, _el, *_aj, 1.08, 0.33, 6.0, 0.0, True, False, 0.0, 2.5, 0.0, 0.0,
                        0.0025, float(_el.mean()) * 8, 20.0,
                        np.zeros_like(_R0), np.full(8, 0.5), np.full(8, 0.5))

    print(f"Precomputed {len(_G_JAS)} Jastrow & {len(_G_ITAB)} Ewald tables in {time.time() - t_pre:.1f}s.", flush=True)
    print(f"Running {len(tasks)} deterministic production DMC jobs across 4 workers...", flush=True)

    tasks_sorted = sorted(tasks, key=lambda x: -(x['N'] ** 2 * x['W'] * (x['n_th1'] + x['n_th2'] + x['n_me'])))
    results = []
    with ProcessPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(worker, t) for t in tasks_sorted]
        done = 0
        for f in as_completed(futs):
            results.append(f.result())
            done += 1
            if done % 25 == 0 or done == len(tasks_sorted):
                print(f"  progress: {done}/{len(tasks_sorted)} done ({time.time() - t0:.1f}s)", flush=True)

    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "qmc_production_data.json")
    prev_elapsed = 0.0
    if append_fgh and os.path.exists(out_path):
        old = json.load(open(out_path))
        prev_elapsed = float(old['meta'].get('elapsed_sec', 0.0))
        keep = [r for r in old['records'] if r['dataset'] not in ('F_phase_diag', 'G_coh108_nu20', 'H_ims108_M2')]
        results = keep + results

    # Sort results deterministically by (dataset, group, seed)
    results.sort(key=lambda r: (r['dataset'], r['group'], r['seed']))
    payload = {
        'meta': {
            'problem': 'PC-002333',
            'revision': 'Round 3',
            'n_jobs': len(results),
            'elapsed_sec': round(prev_elapsed + (time.time() - t0), 2),
        },
        'records': results,
    }
    with open(out_path, "w") as f:
        json.dump(payload, f, indent=1)
    print(f"Saved {len(results)} records to {out_path} ({os.path.getsize(out_path)/1024:.1f} KB) in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
