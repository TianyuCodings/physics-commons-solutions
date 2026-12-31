#!/usr/bin/env python3
"""
pic2d_rad_v2.py — High-Performance Numba-Accelerated 2D3V Relativistic Radiative PIC
Simulation & Zhang et al. (2024) A_y + Otsu Plasmoid Segmentation Engine
for Physics Commons Problem PC-006650.

Physics & Numerical Algorithms:
  - 2D3V electromagnetic PIC in the x-z plane (periodic in x; conducting fields
    and specularly reflecting particles at z = 0, L_z).
  - Units: lengths in d_{e0} = c / omega_{pe0}, times in t_0 = omega_{pe0}^{-1},
    fields in B_0, densities in initial uniform n_0, currents in e n_0 c.
  - Initial condition: Zhang et al. (2020, 2022, 2024) uniform-density force-free
    current sheet B_x = B_0 tanh((z - L_z/2)/lam), B_y = B_0 sqrt(sech^2 + b_g^2),
    with exact Ampere-law counter-drifting relativistic Maxwell-Juttner electrons
    and protons (Zenitani 2015 flipping boost) plus a long-wavelength GEM-style
    divergence-free magnetic perturbation delta A_y.
  - Field solver: 2nd-order staggered Yee FDTD (float64) with machine-precision
    div(B) = 0 preservation.
  - Particle pusher: relativistic Vay (2008) pusher + exact Pade [1/1]
    ultra-relativistic Landau-Lifshitz synchrotron + optional external IC drag on
    electrons (protons uncooled; (m_e/m_p)^4 ~ 9e-14).
  - Current deposition: exact 2D charge-conserving Esirkepov (2001) linear-spline
    scheme (scalar-unrolled with exact intra-cell fast-path; direct deposition at
    threads=1 or lock-free thread-private buffers at threads>1), followed by
    optional charge-conserving 2D binomial (1-2-1) digital current filtering.
  - Segmentation: Zhang, Dong & Giannios (2024) binary-search maximal closed A_y
    isocontours per O-point combined with Otsu density thresholding to reject
    ongoing plasmoid mergers and measure isolated plasmoids and their exact 2D
    virial pressure budgets.

Usage example:
  OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 python3 pic2d_rad_v2.py \
      --name FB02_sig21.8_Lx16k --sigma-e 40000 --Lx 16000 --nx 1600 --nz 800 \
      --nppc 8 --bg 0.2 --C104 200 --rad-mode C104 --cfl 0.55 --t-end 2.5 --out out.json
"""

import argparse
import json
import math
import os
import time
import numpy as np
from scipy import ndimage
import numba as nb


# =============================================================================
# 1. RELATIVISTIC MAXWELL-JUTTNER SAMPLING (SOBOL / MIXTURE + ZENITANI BOOST)
# =============================================================================

def sample_maxwell_juttner_3d(n, theta, rng):
    """Exact 3D Maxwell-Juttner proper velocity u = gamma*v/c via rejection."""
    if theta < 0.02:
        sig = math.sqrt(theta)
        return rng.normal(0.0, sig, n), rng.normal(0.0, sig, n), rng.normal(0.0, sig, n)

    u_mag = np.empty(n, dtype=np.float64)
    filled = 0
    while filled < n:
        batch = max(int(1.6 * (n - filled)) + 1024, 4096)
        if theta >= 0.5:
            # Exact Sobol (1976) / Zenitani (2015) rejection method
            u1 = rng.random(batch)
            u2 = rng.random(batch)
            u3 = rng.random(batch)
            u4 = rng.random(batch)
            p3 = np.maximum(u1 * u2 * u3, 1e-300)
            x1 = -theta * np.log(p3)
            x2 = x1 - theta * np.log(np.maximum(u4, 1e-300))
            vals = x1[(x2 * x2 - x1 * x1) >= 1.0]
        else:
            # Exact Gamma(1.5) + Gamma(3.0) envelope in kinetic energy E = gamma - 1
            I1 = 2.2 * (0.5 * math.sqrt(math.pi)) * (theta ** 1.5)
            I2 = 1.4 * 2.0 * (theta ** 3)
            p1 = I1 / (I1 + I2)
            sel = rng.random(batch) < p1
            E = np.empty(batch, dtype=np.float64)
            n1 = int(np.sum(sel))
            E[sel] = rng.gamma(1.5, theta, n1)
            E[~sel] = rng.gamma(3.0, theta, batch - n1)
            lhs = np.sqrt(E * (E + 2.0)) * (E + 1.0)
            rhs = 2.2 * np.sqrt(E) + 1.4 * (E * E)
            E_acc = E[rng.random(batch) * rhs <= lhs]
            vals = np.sqrt(E_acc * (E_acc + 2.0))
        take = min(len(vals), n - filled)
        u_mag[filled:filled + take] = vals[:take]
        filled += take

    cos_t = 2.0 * rng.random(n) - 1.0
    sin_t = np.sqrt(np.maximum(0.0, 1.0 - cos_t * cos_t))
    phi = 2.0 * math.pi * rng.random(n)
    return u_mag * sin_t * np.cos(phi), u_mag * sin_t * np.sin(phi), u_mag * cos_t


def zenitani_boost_xy(ux, uy, uz, bdx, bdy, rng):
    """Exact Zenitani (2015) volume-element flipping Lorentz boost to drift (bdx, bdy, 0)."""
    b2 = bdx * bdx + bdy * bdy
    mask = b2 > 1e-14
    if not np.any(mask):
        return ux, uy, uz
    bm = np.sqrt(b2[mask])
    ex = bdx[mask] / bm
    ey = bdy[mask] / bm
    gm = 1.0 / np.sqrt(np.maximum(1e-12, 1.0 - b2[mask]))

    u0x = ux[mask]
    u0y = uy[mask]
    u0z = uz[mask]
    g0 = np.sqrt(1.0 + u0x * u0x + u0y * u0y + u0z * u0z)
    u_par = u0x * ex + u0y * ey
    u_perp = -u0x * ey + u0y * ex

    flip = (-bm * (u_par / g0)) > rng.random(len(bm))
    u_par = np.where(flip, -u_par, u_par)
    u_par_lab = gm * (u_par + bm * g0)

    ux = ux.copy()
    uy = uy.copy()
    ux[mask] = u_par_lab * ex - u_perp * ey
    uy[mask] = u_par_lab * ey + u_perp * ex
    return ux, uy, uz


# =============================================================================
# 2. NUMBA 2D3V PIC KERNELS (YEE FDTD + VAY + PADE LL + EXACT ESIRKEPOV)
# =============================================================================

@nb.njit(fastmath=False, cache=True)
def _push_range_exact(
    start, end, x, z, ux, uy, uz,
    Ex, Ey, Ez, Bx, By, Bz,
    Jx_t, Jy_t, Jz_t,
    h_v, r_dt, ic_ratio, qw, cfl, fac, nx, nz
):
    """Push particles [start, end) and deposit exact Esirkepov currents into Jx_t, Jy_t, Jz_t."""
    er_loc = 0.0
    nz_f = float(nz)
    nx_f = float(nx)
    for p in range(start, end):
        xp = x[p]
        zp = z[p]
        uxp = ux[p]
        uyp = uy[p]
        uzp = uz[p]

        # 1. Bilinear field interpolation (xp in [0, nx), zp in [0, nz))
        i0 = int(xp)
        if i0 >= nx:
            i0 = nx - 1
        fx = xp - i0
        i1 = i0 + 1
        if i1 == nx:
            i1 = 0

        k0 = int(zp)
        if k0 >= nz:
            k0 = nz - 1
        fz = zp - k0
        k1 = k0 + 1

        xh = xp - 0.5
        if xh < 0.0:
            ih0 = nx - 1
            fxh = xh + 1.0
        else:
            ih0 = int(xh)
            fxh = xh - ih0
        ih1 = ih0 + 1
        if ih1 == nx:
            ih1 = 0

        zh = zp - 0.5
        if zh < 0.0:
            kh0_c = 0
            kh1_c = 0
            fzh = zh + 1.0
        else:
            kh0_c = int(zh)
            if kh0_c >= nz:
                kh0_c = nz - 1
            fzh = zh - kh0_c
            kh1_c = kh0_c + 1
            if kh1_c >= nz:
                kh1_c = nz - 1

        om_fx = 1.0 - fx
        om_fz = 1.0 - fz
        om_fxh = 1.0 - fxh
        om_fzh = 1.0 - fzh

        ex_p = om_fxh * (om_fz * Ex[ih0, k0] + fz * Ex[ih0, k1]) + fxh * (om_fz * Ex[ih1, k0] + fz * Ex[ih1, k1])
        ey_p = om_fx * (om_fz * Ey[i0, k0] + fz * Ey[i0, k1]) + fx * (om_fz * Ey[i1, k0] + fz * Ey[i1, k1])
        ez_p = om_fx * (om_fzh * Ez[i0, kh0_c] + fzh * Ez[i0, kh1_c]) + fx * (om_fzh * Ez[i1, kh0_c] + fzh * Ez[i1, kh1_c])

        bx_p = om_fx * (om_fzh * Bx[i0, kh0_c] + fzh * Bx[i0, kh1_c]) + fx * (om_fzh * Bx[i1, kh0_c] + fzh * Bx[i1, kh1_c])
        by_p = om_fxh * (om_fzh * By[ih0, kh0_c] + fzh * By[ih0, kh1_c]) + fxh * (om_fzh * By[ih1, kh0_c] + fzh * By[ih1, kh1_c])
        bz_p = om_fxh * (om_fz * Bz[ih0, k0] + fz * Bz[ih0, k1]) + fxh * (om_fz * Bz[ih1, k0] + fz * Bz[ih1, k1])

        # 2. Relativistic Vay (2008) momentum advance
        inv_g0 = 1.0 / np.sqrt(1.0 + uxp * uxp + uyp * uyp + uzp * uzp)
        ux_pr = uxp + h_v * (2.0 * ex_p + (uyp * bz_p - uzp * by_p) * inv_g0)
        uy_pr = uyp + h_v * (2.0 * ey_p + (uzp * bx_p - uxp * bz_p) * inv_g0)
        uz_pr = uzp + h_v * (2.0 * ez_p + (uxp * by_p - uyp * bx_p) * inv_g0)

        tx = h_v * bx_p
        ty = h_v * by_p
        tz = h_v * bz_p
        t2 = tx * tx + ty * ty + tz * tz
        gp2 = 1.0 + ux_pr * ux_pr + uy_pr * uy_pr + uz_pr * uz_pr
        udt = ux_pr * tx + uy_pr * ty + uz_pr * tz
        sig_v = gp2 - t2
        inv_g1 = 1.0 / np.sqrt(0.5 * (sig_v + np.sqrt(sig_v * sig_v + 4.0 * (t2 + udt * udt))))

        sx = tx * inv_g1
        sy = ty * inv_g1
        sz = tz * inv_g1
        uds = ux_pr * sx + uy_pr * sy + uz_pr * sz
        inv_d = 1.0 / (1.0 + sx * sx + sy * sy + sz * sz)

        ux1 = (ux_pr + uds * sx + (uy_pr * sz - uz_pr * sy)) * inv_d
        uy1 = (uy_pr + uds * sy + (uz_pr * sx - ux_pr * sz)) * inv_d
        uz1 = (uz_pr + uds * sz + (ux_pr * sy - uy_pr * sx)) * inv_d

        # 3. Exact Pade [1/1] Landau-Lifshitz radiation reaction (electrons / positrons)
        # By Vay (2008) identity, 1/sqrt(1 + u1^2) == inv_g1 identically to float64 precision.
        if r_dt > 0.0:
            u2 = ux1 * ux1 + uy1 * uy1 + uz1 * uz1
            inv_gb = inv_g1
            gb = 1.0 / inv_gb
            vx = ux1 * inv_gb
            vy = uy1 * inv_gb
            vz = uz1 * inv_gb
            ffx = ex_p + vy * bz_p - vz * by_p
            ffy = ey_p + vz * bx_p - vx * bz_p
            ffz = ez_p + vx * by_p - vy * bx_p
            vE = vx * ex_p + vy * ey_p + vz * ez_p
            chi2 = ffx * ffx + ffy * ffy + ffz * ffz - vE * vE
            if chi2 < 0.0:
                chi2 = 0.0
            adt = r_dt * (chi2 + ic_ratio)
            ga = (gb + adt) / (1.0 + gb * adt)
            if ga < 1.0:
                ga = 1.0
            er_loc += (gb - ga)
            if u2 > 1e-30:
                u1_sq = ga * ga - 1.0
                if u1_sq < 0.0:
                    u1_sq = 0.0
                sc = np.sqrt(u1_sq / u2)
                ux1 *= sc
                uy1 *= sc
                uz1 *= sc
            inv_g1_f = 1.0 / ga
        else:
            inv_g1_f = inv_g1

        # 4. Position advance + reflecting z walls
        x1 = xp + (ux1 * inv_g1_f) * cfl
        z1 = zp + (uz1 * inv_g1_f) * cfl
        vy1 = uy1 * inv_g1_f

        if z1 < 0.0:
            z1 = -z1
            uz1 = -uz1
            if z1 >= nz_f:
                z1 = nz_f - 1e-12
        elif z1 >= nz_f:
            z1 = 2.0 * nz_f - z1 - 1e-12
            uz1 = -uz1
            if z1 < 0.0:
                z1 = 1e-12

        # 5. Exact 2D Esirkepov current deposition
        if x1 >= 0.0:
            i1_raw = int(x1)
        else:
            i1_raw = int(math.floor(x1))
        k1_e = int(z1)
        if k1_e >= nz:
            k1_e = nz - 1

        di = i1_raw - i0
        dk = k1_e - k0

        if di == 0 and dk == 0:
            dx_f = fac * (x1 - xp)
            dz_f = fac * (z1 - zp)
            fxm = 0.5 * (fx + (x1 - i1_raw))
            fzm = 0.5 * (fz + (z1 - k1_e))
            om_fxm = 1.0 - fxm
            om_fzm = 1.0 - fzm
            Jx_t[i0, k0] += dx_f * om_fzm
            Jx_t[i0, k1] += dx_f * fzm
            Jz_t[i0, k0] += dz_f * om_fxm
            Jz_t[i1, k0] += dz_f * fxm
            qv = qw * vy1
            Jy_t[i0, k0] += qv * om_fxm * om_fzm
            Jy_t[i1, k0] += qv * fxm * om_fzm
            Jy_t[i0, k1] += qv * om_fxm * fzm
            Jy_t[i1, k1] += qv * fxm * fzm
        else:
            if di < -1:
                di = -1
            elif di > 1:
                di = 1
            if dk < -1:
                dk = -1
            elif dk > 1:
                dk = 1
            fx1 = x1 - i1_raw
            fz1 = z1 - k1_e

            s0x1 = om_fx; s0x2 = fx
            s0z1 = om_fz; s0z2 = fz
            s1x0 = 0.0; s1x1 = 0.0; s1x2 = 0.0; s1x3 = 0.0
            if di == -1:
                s1x0 = 1.0 - fx1; s1x1 = fx1
            elif di == 0:
                s1x1 = 1.0 - fx1; s1x2 = fx1
            else:
                s1x2 = 1.0 - fx1; s1x3 = fx1

            s1z0 = 0.0; s1z1 = 0.0; s1z2 = 0.0; s1z3 = 0.0
            if dk == -1:
                s1z0 = 1.0 - fz1; s1z1 = fz1
            elif dk == 0:
                s1z1 = 1.0 - fz1; s1z2 = fz1
            else:
                s1z2 = 1.0 - fz1; s1z3 = fz1

            cx0 = -s1x0
            cx1 = cx0 - (s1x1 - s0x1)
            cx2 = cx1 - (s1x2 - s0x2)
            cz0 = -s1z0
            cz1 = cz0 - (s1z1 - s0z1)
            cz2 = cz1 - (s1z2 - s0z2)

            az0 = 0.5 * s1z0
            az1 = 0.5 * (s0z1 + s1z1)
            az2 = 0.5 * (s0z2 + s1z2)
            az3 = 0.5 * s1z3
            ax0 = 0.5 * s1x0
            ax1 = 0.5 * (s0x1 + s1x1)
            ax2 = 0.5 * (s0x2 + s1x2)
            ax3 = 0.5 * s1x3

            im1 = i0 - 1 if i0 > 0 else nx - 1
            ip2 = i1 + 1 if i1 + 1 < nx else 0

            if cx0 != 0.0:
                v = cx0 * fac
                if az0 != 0.0 and k0 >= 1: Jx_t[im1, k0 - 1] += v * az0
                if az1 != 0.0: Jx_t[im1, k0] += v * az1
                if az2 != 0.0: Jx_t[im1, k1] += v * az2
                if az3 != 0.0 and k1 + 1 <= nz: Jx_t[im1, k1 + 1] += v * az3
            if cx1 != 0.0:
                v = cx1 * fac
                if az0 != 0.0 and k0 >= 1: Jx_t[i0, k0 - 1] += v * az0
                if az1 != 0.0: Jx_t[i0, k0] += v * az1
                if az2 != 0.0: Jx_t[i0, k1] += v * az2
                if az3 != 0.0 and k1 + 1 <= nz: Jx_t[i0, k1 + 1] += v * az3
            if cx2 != 0.0:
                v = cx2 * fac
                if az0 != 0.0 and k0 >= 1: Jx_t[i1, k0 - 1] += v * az0
                if az1 != 0.0: Jx_t[i1, k0] += v * az1
                if az2 != 0.0: Jx_t[i1, k1] += v * az2
                if az3 != 0.0 and k1 + 1 <= nz: Jx_t[i1, k1 + 1] += v * az3

            if cz0 != 0.0 and k0 >= 1:
                v = cz0 * fac
                if ax0 != 0.0: Jz_t[im1, k0 - 1] += v * ax0
                if ax1 != 0.0: Jz_t[i0, k0 - 1] += v * ax1
                if ax2 != 0.0: Jz_t[i1, k0 - 1] += v * ax2
                if ax3 != 0.0: Jz_t[ip2, k0 - 1] += v * ax3
            if cz1 != 0.0:
                v = cz1 * fac
                if ax0 != 0.0: Jz_t[im1, k0] += v * ax0
                if ax1 != 0.0: Jz_t[i0, k0] += v * ax1
                if ax2 != 0.0: Jz_t[i1, k0] += v * ax2
                if ax3 != 0.0: Jz_t[ip2, k0] += v * ax3
            if cz2 != 0.0 and k1 < nz:
                v = cz2 * fac
                if ax0 != 0.0: Jz_t[im1, k1] += v * ax0
                if ax1 != 0.0: Jz_t[i0, k1] += v * ax1
                if ax2 != 0.0: Jz_t[i1, k1] += v * ax2
                if ax3 != 0.0: Jz_t[ip2, k1] += v * ax3

            xm = 0.5 * (xp + x1)
            zm = 0.5 * (zp + z1)
            if xm < 0.0:
                im = nx - 1
                fxm = xm + 1.0
            else:
                im_r = int(xm)
                fxm = xm - im_r
                im = im_r if im_r < nx else im_r - nx
            im_p = im + 1 if im + 1 < nx else 0
            km = int(zm)
            if km >= nz:
                km = nz - 1
            fzm = zm - km
            qv = qw * vy1
            Jy_t[im, km] += qv * (1.0 - fxm) * (1.0 - fzm)
            Jy_t[im_p, km] += qv * fxm * (1.0 - fzm)
            Jy_t[im, km + 1] += qv * (1.0 - fxm) * fzm
            Jy_t[im_p, km + 1] += qv * fxm * fzm

        if x1 >= nx_f:
            x1 -= nx_f
        elif x1 < 0.0:
            x1 += nx_f

        x[p] = x1
        z[p] = z1
        ux[p] = ux1
        uy[p] = uy1
        uz[p] = uz1

    return er_loc


@nb.njit(fastmath=False, cache=True)
def push_and_deposit_1t(
    x, z, ux, uy, uz, Ex, Ey, Ez, Bx, By, Bz, Jx, Jy, Jz,
    h_v, r_dt, ic_ratio, qw, cfl, inv_cfl, nx, nz
):
    return _push_range_exact(
        0, x.shape[0], x, z, ux, uy, uz, Ex, Ey, Ez, Bx, By, Bz,
        Jx, Jy, Jz, h_v, r_dt, ic_ratio, qw, cfl, qw * inv_cfl, nx, nz
    )


@nb.njit(parallel=True, fastmath=False, cache=True)
def push_and_deposit_par(
    x, z, ux, uy, uz, Ex, Ey, Ez, Bx, By, Bz, Jx_buf, Jy_buf, Jz_buf,
    h_v, r_dt, ic_ratio, qw, cfl, inv_cfl, nx, nz, n_chunks
):
    N = x.shape[0]
    chunk_sz = (N + n_chunks - 1) // n_chunks
    er_chunks = np.zeros(n_chunks, dtype=np.float64)
    fac = qw * inv_cfl
    for tid in nb.prange(n_chunks):
        start = tid * chunk_sz
        end = start + chunk_sz
        if end > N:
            end = N
        if start < end:
            er_chunks[tid] = _push_range_exact(
                start, end, x, z, ux, uy, uz, Ex, Ey, Ez, Bx, By, Bz,
                Jx_buf[tid], Jy_buf[tid], Jz_buf[tid],
                h_v, r_dt, ic_ratio, qw, cfl, fac, nx, nz
            )
    return np.sum(er_chunks)


@nb.njit(parallel=True, fastmath=False, cache=True)
def update_B_half(Bx, By, Bz, Ex, Ey, Ez, half_cfl, nx, nz):
    for i in nb.prange(nx):
        ip = i + 1 if i + 1 < nx else 0
        for k in range(nz):
            Bx[i, k] += half_cfl * (Ey[i, k + 1] - Ey[i, k])
            By[i, k] += half_cfl * ((Ez[ip, k] - Ez[i, k]) - (Ex[i, k + 1] - Ex[i, k]))
        for k in range(1, nz):
            Bz[i, k] -= half_cfl * (Ey[ip, k] - Ey[i, k])


@nb.njit(fastmath=False, cache=True)
def update_B_half_1t(Bx, By, Bz, Ex, Ey, Ez, half_cfl, nx, nz):
    for i in range(nx):
        ip = i + 1 if i + 1 < nx else 0
        for k in range(nz):
            Bx[i, k] += half_cfl * (Ey[i, k + 1] - Ey[i, k])
            By[i, k] += half_cfl * ((Ez[ip, k] - Ez[i, k]) - (Ex[i, k + 1] - Ex[i, k]))
        for k in range(1, nz):
            Bz[i, k] -= half_cfl * (Ey[ip, k] - Ey[i, k])


@nb.njit(parallel=True, fastmath=False, cache=True)
def update_E_full(Ex, Ey, Ez, Bx, By, Bz, Jx, Jy, Jz, cfl, dJ, nx, nz):
    for i in nb.prange(nx):
        im = i - 1 if i > 0 else nx - 1
        for k in range(1, nz):
            Ex[i, k] += -cfl * (By[i, k] - By[i, k - 1]) - dJ * Jx[i, k]
            Ey[i, k] += cfl * ((Bx[i, k] - Bx[i, k - 1]) - (Bz[i, k] - Bz[im, k])) - dJ * Jy[i, k]
        Ex[i, 0] = 0.0
        Ex[i, nz] = 0.0
        Ey[i, 0] = 0.0
        Ey[i, nz] = 0.0
        for k in range(nz):
            Ez[i, k] += cfl * (By[i, k] - By[im, k]) - dJ * Jz[i, k]


@nb.njit(fastmath=False, cache=True)
def update_E_full_1t(Ex, Ey, Ez, Bx, By, Bz, Jx, Jy, Jz, cfl, dJ, nx, nz):
    for i in range(nx):
        im = i - 1 if i > 0 else nx - 1
        for k in range(1, nz):
            Ex[i, k] += -cfl * (By[i, k] - By[i, k - 1]) - dJ * Jx[i, k]
            Ey[i, k] += cfl * ((Bx[i, k] - Bx[i, k - 1]) - (Bz[i, k] - Bz[im, k])) - dJ * Jy[i, k]
        Ex[i, 0] = 0.0
        Ex[i, nz] = 0.0
        Ey[i, 0] = 0.0
        Ey[i, nz] = 0.0
        for k in range(nz):
            Ez[i, k] += cfl * (By[i, k] - By[im, k]) - dJ * Jz[i, k]


@nb.njit(fastmath=False, cache=True)
def filter_current_2d_1t(Jx, Jy, Jz, tmp_x, tmp_y, tmp_z, nx, nz):
    for i in range(nx):
        im = i - 1 if i > 0 else nx - 1
        ip = i + 1 if i + 1 < nx else 0
        for k in range(nz + 1):
            tmp_x[i, k] = 0.25 * Jx[im, k] + 0.5 * Jx[i, k] + 0.25 * Jx[ip, k]
            tmp_y[i, k] = 0.25 * Jy[im, k] + 0.5 * Jy[i, k] + 0.25 * Jy[ip, k]
        for k in range(nz):
            tmp_z[i, k] = 0.25 * Jz[im, k] + 0.5 * Jz[i, k] + 0.25 * Jz[ip, k]
    for i in range(nx):
        Jx[i, 0] = 0.0; Jx[i, nz] = 0.0
        Jy[i, 0] = 0.0; Jy[i, nz] = 0.0
        for k in range(1, nz):
            Jx[i, k] = 0.25 * tmp_x[i, k - 1] + 0.5 * tmp_x[i, k] + 0.25 * tmp_x[i, k + 1]
            Jy[i, k] = 0.25 * tmp_y[i, k - 1] + 0.5 * tmp_y[i, k] + 0.25 * tmp_y[i, k + 1]
        for k in range(nz):
            zm = -tmp_z[i, 0] if k == 0 else tmp_z[i, k - 1]
            zp = -tmp_z[i, nz - 1] if k == nz - 1 else tmp_z[i, k + 1]
            Jz[i, k] = 0.25 * zm + 0.5 * tmp_z[i, k] + 0.25 * zp


@nb.njit(parallel=True, fastmath=False, cache=True)
def filter_current_2d_par(Jx, Jy, Jz, tmp_x, tmp_y, tmp_z, nx, nz):
    for i in nb.prange(nx):
        im = i - 1 if i > 0 else nx - 1
        ip = i + 1 if i + 1 < nx else 0
        for k in range(nz + 1):
            tmp_x[i, k] = 0.25 * Jx[im, k] + 0.5 * Jx[i, k] + 0.25 * Jx[ip, k]
            tmp_y[i, k] = 0.25 * Jy[im, k] + 0.5 * Jy[i, k] + 0.25 * Jy[ip, k]
        for k in range(nz):
            tmp_z[i, k] = 0.25 * Jz[im, k] + 0.5 * Jz[i, k] + 0.25 * Jz[ip, k]
    for i in nb.prange(nx):
        Jx[i, 0] = 0.0; Jx[i, nz] = 0.0
        Jy[i, 0] = 0.0; Jy[i, nz] = 0.0
        for k in range(1, nz):
            Jx[i, k] = 0.25 * tmp_x[i, k - 1] + 0.5 * tmp_x[i, k] + 0.25 * tmp_x[i, k + 1]
            Jy[i, k] = 0.25 * tmp_y[i, k - 1] + 0.5 * tmp_y[i, k] + 0.25 * tmp_y[i, k + 1]
        for k in range(nz):
            zm = -tmp_z[i, 0] if k == 0 else tmp_z[i, k - 1]
            zp = -tmp_z[i, nz - 1] if k == nz - 1 else tmp_z[i, k + 1]
            Jz[i, k] = 0.25 * zm + 0.5 * tmp_z[i, k] + 0.25 * zp


@nb.njit(parallel=True, fastmath=False, cache=True)
def zero_and_reduce_currents(Jx, Jy, Jz, Jx_buf, Jy_buf, Jz_buf, nx, nz, n_chunks):
    for i in nb.prange(nx):
        for k in range(nz + 1):
            Jx[i, k] = 0.0
            Jy[i, k] = 0.0
        for k in range(nz):
            Jz[i, k] = 0.0
        for t in range(n_chunks):
            for k in range(nz + 1):
                Jx[i, k] += Jx_buf[t, i, k]
                Jy[i, k] += Jy_buf[t, i, k]
                Jx_buf[t, i, k] = 0.0
                Jy_buf[t, i, k] = 0.0
            for k in range(nz):
                Jz[i, k] += Jz_buf[t, i, k]
                Jz_buf[t, i, k] = 0.0


@nb.njit(fastmath=False, cache=True)
def deposit_cell_moments_1t(x, z, ux, uy, uz, w_ppc, nx, nz):
    out = np.zeros((9, nx, nz), dtype=np.float64)
    N = x.shape[0]
    for p in range(N):
        ix = int(x[p])
        if ix >= nx:
            ix = nx - 1
        iz = int(z[p])
        if iz >= nz:
            iz = nz - 1
        uxp = ux[p]; uyp = uy[p]; uzp = uz[p]
        g = np.sqrt(1.0 + uxp * uxp + uyp * uyp + uzp * uzp)
        inv_g = 1.0 / g
        out[0, ix, iz] += w_ppc
        out[1, ix, iz] += w_ppc * (g - 1.0)
        out[2, ix, iz] += w_ppc * (uxp * inv_g)
        out[3, ix, iz] += w_ppc * (uzp * inv_g)
        out[4, ix, iz] += w_ppc * (uxp * uxp * inv_g)
        out[5, ix, iz] += w_ppc * (uzp * uzp * inv_g)
        out[6, ix, iz] += w_ppc * uxp
        out[7, ix, iz] += w_ppc * uzp
        out[8, ix, iz] += w_ppc * g
    return out


@nb.njit(fastmath=False, cache=True)
def deposit_electron_peak_gamma_1t(x, z, ux, uy, uz, mask_id, n_islands, nx, nz):
    n_bins = 60
    lmin = 1.0  # log10(10)
    inv_dl = n_bins / 5.0  # log10(1e6) - log10(10) = 5
    out = np.zeros((n_islands, n_bins), dtype=np.float64)
    N = x.shape[0]
    for p in range(N):
        ix = int(x[p])
        if ix >= nx:
            ix = nx - 1
        iz = int(z[p])
        if iz >= nz:
            iz = nz - 1
        mid = mask_id[ix, iz]
        if mid > 0:
            g = np.sqrt(1.0 + ux[p] * ux[p] + uy[p] * uy[p] + uz[p] * uz[p])
            ke = g - 1.0
            if ke > 10.0:
                b = int((math.log10(ke) - lmin) * inv_dl)
                if 0 <= b < n_bins:
                    out[mid - 1, b] += g
    return out


@nb.njit(fastmath=False, cache=True)
def total_kinetic_energy_1t(ux, uy, uz):
    N = ux.shape[0]
    s = 0.0
    for p in range(N):
        s += np.sqrt(1.0 + ux[p] * ux[p] + uy[p] * uy[p] + uz[p] * uz[p]) - 1.0
    return s


# =============================================================================
# 3. ZHANG ET AL. (2024) A_y + OTSU SEGMENTATION & 2D VIRIAL DIAGNOSTICS
# =============================================================================

def compute_Ay_cell(Bx, Bz, dx):
    nx, nz = Bx.shape
    Ay_node = np.zeros((nx, nz + 1), dtype=np.float64)
    Ay_node[:, 1:] = -np.cumsum(Bx, axis=1) * dx
    Ay_cell = 0.5 * (Ay_node[:, :-1] + Ay_node[:, 1:])
    Ay_cell -= np.min(Ay_cell)
    return Ay_cell


def otsu_threshold(arr):
    vals = arr.ravel()
    vmin, vmax = float(np.min(vals)), float(np.max(vals))
    if vmax <= vmin + 1e-12:
        return vmax
    hist, edges = np.histogram(vals, bins=256, range=(vmin, vmax))
    w0 = np.cumsum(hist).astype(np.float64)
    total = w0[-1]
    w1 = total - w0
    ctrs = 0.5 * (edges[:-1] + edges[1:])
    m0 = np.cumsum(hist * ctrs)
    m_tot = m0[-1]
    ok = (w0 > 0) & (w1 > 0)
    sig_b = np.zeros_like(w0)
    sig_b[ok] = ((m_tot * w0[ok] / total - m0[ok]) ** 2) / (w0[ok] * w1[ok])
    return float(ctrs[int(np.argmax(sig_b))])


def label_periodic_x(binary_mask):
    nx, nz = binary_mask.shape
    lbl, n = ndimage.label(binary_mask, structure=np.ones((3, 3), dtype=int))
    if n == 0:
        return lbl, 0
    parent = np.arange(n + 1, dtype=np.int64)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            if ra < rb:
                parent[rb] = ra
            else:
                parent[ra] = rb

    for k in range(nz):
        l0 = lbl[0, k]
        if l0 > 0:
            for dk in (-1, 0, 1):
                kk = k + dk
                if 0 <= kk < nz:
                    l1 = lbl[nx - 1, kk]
                    if l1 > 0:
                        union(l0, l1)

    roots = np.array([find(i) for i in range(n + 1)], dtype=np.int64)
    uniq = np.unique(roots)
    remap = np.zeros(n + 1, dtype=np.int64)
    for new_id, u in enumerate(uniq):
        remap[u] = new_id
    lbl = remap[roots[lbl]]
    return lbl, int(len(uniq) - 1)


def find_maximal_single_opoint_mask(Ay, op_x, op_z, all_ops_x, all_ops_z, ay_floor):
    nx, nz = Ay.shape
    a_hi = float(Ay[op_x, op_z])
    a_lo = float(ay_floor)
    if a_hi <= a_lo + 1e-12:
        return None

    other_mask = np.zeros((nx, nz), dtype=bool)
    for ox, oz in zip(all_ops_x, all_ops_z):
        if ox != op_x or oz != op_z:
            other_mask[ox, oz] = True

    def is_valid(level):
        reg = Ay >= level
        if not reg[op_x, op_z]:
            return False, None
        lbl, _ = label_periodic_x(reg)
        cid = lbl[op_x, op_z]
        if cid == 0:
            return False, None
        comp = (lbl == cid)
        if np.any(comp[:, 0]) or np.any(comp[:, nz - 1]):
            return False, None
        if np.all(np.any(comp, axis=1)):
            return False, None
        if np.any(comp & other_mask):
            return False, None
        return True, comp

    best_comp = None
    lo, hi = a_lo, a_hi
    for _ in range(18):
        mid = 0.5 * (lo + hi)
        ok, comp = is_valid(mid)
        if ok:
            best_comp = comp
            hi = mid
        else:
            lo = mid
    return best_comp


def segment_and_measure_plasmoids(
    t_lc, Bx, By, Bz, Ex, Ey, Ez,
    xe, ze, uxe, uye, uze,
    xp, zp, uxp, uyp, uzp,
    w_ppc, dx, m_ratio, sigma_e, bg, beta_up,
    min_cells_side=None
):
    nx, nz = Bx.shape
    L_box = nz * dx

    Bx_c = Bx
    By_c = 0.5 * (By + np.roll(By, 1, axis=0))
    Bz_c = 0.5 * (Bz[:, :-1] + Bz[:, 1:])
    Bz_c = 0.5 * (Bz_c + np.roll(Bz_c, 1, axis=0))
    Ex_c = 0.5 * (Ex[:, :-1] + Ex[:, 1:])
    Ex_c = 0.5 * (Ex_c + np.roll(Ex_c, 1, axis=0))
    Ey_c = 0.25 * (Ey[:, :-1] + Ey[:, 1:] + np.roll(Ey[:, :-1], -1, axis=0) + np.roll(Ey[:, 1:], -1, axis=0))
    Ez_c = Ez

    Ay = compute_Ay_cell(Bx, Bz, dx)

    me = deposit_cell_moments_1t(xe, ze, uxe, uye, uze, w_ppc, nx, nz)
    mp = deposit_cell_moments_1t(xp, zp, uxp, uyp, uzp, w_ppc, nx, nz)
    ne = me[0]

    iz_lo1, iz_lo2 = max(1, int(0.05 * nz)), max(2, int(0.15 * nz))
    iz_hi1, iz_hi2 = min(nz - 2, int(0.85 * nz)), min(nz - 1, int(0.95 * nz))
    far_up_mask = np.zeros((nx, nz), dtype=bool)
    far_up_mask[:, iz_lo1:iz_lo2] = True
    far_up_mask[:, iz_hi1:iz_hi2] = True
    n_far_up = float(np.mean(ne[far_up_mask]))
    PB_up = float(np.mean(Bx_c[far_up_mask] ** 2 + Bz_c[far_up_mask] ** 2))

    # Otsu on log(1+ne) smoothed by physical scale ~0.5 d_e (1-2 cells)
    sig_ne = max(1.0, 5.0 / dx)
    log_ne = np.log1p(ndimage.gaussian_filter(ne, sigma=sig_ne, mode=("wrap", "nearest")))
    th_otsu = otsu_threshold(log_ne)
    fg_mask = log_ne > th_otsu
    fg_lbl, _ = label_periodic_x(fg_mask)
    bg_mask = ~fg_mask
    n_bg_otsu = float(np.mean(ne[bg_mask])) if np.any(bg_mask) else n_far_up

    near_mask = np.zeros((nx, nz), dtype=bool)
    near_mask[:, int(0.20 * nz):int(0.42 * nz)] = True
    near_mask[:, int(0.58 * nz):int(0.80 * nz)] = True
    near_bg = near_mask & bg_mask
    n_near_inflow = float(np.mean(ne[near_bg])) if np.any(near_bg) else n_far_up

    ay_open_max = float(np.min(np.max(Ay, axis=1)))
    psi_rec = max(0.0, min(1.0, 1.0 - ay_open_max / (0.5 * L_box)))

    sig_ay = max(1.5, 10.0 / dx)
    Ay_sm = ndimage.gaussian_filter(Ay, sigma=sig_ay, mode=("wrap", "nearest"))
    pad = max(4, int(round(sig_ay)) + 2)
    Ay_pad = np.concatenate([Ay_sm[-pad:, :], Ay_sm, Ay_sm[:pad, :]], axis=0)
    win = max(5, 2 * int(round(sig_ay)) + 1)
    loc_max = (Ay_pad == ndimage.maximum_filter(Ay_pad, size=win))[pad:-pad, :]
    cand_x, cand_z = np.where(loc_max & (ne > 1.15 * n_far_up))
    keep = [(int(ix), int(iz)) for ix, iz in zip(cand_x, cand_z) if int(0.06 * nz) <= iz <= int(0.94 * nz)]

    min_sep = max(4, int(round(0.008 * nz)))
    keep.sort(key=lambda pt: -Ay_sm[pt[0], pt[1]])
    ops = []
    for ox, oz in keep:
        too_close = False
        for px, pz in ops:
            ddx = min(abs(ox - px), nx - abs(ox - px))
            ddz = abs(oz - pz)
            if ddx * ddx + ddz * ddz < min_sep * min_sep:
                too_close = True
                break
        if not too_close:
            ops.append((ox, oz))

    if not ops:
        return [], {"n_far_up": round(n_far_up, 4), "n_near_inflow": round(n_near_inflow, 4),
                    "n_bg_otsu": round(n_bg_otsu, 4), "PB_up": round(PB_up, 4),
                    "psi_rec": round(psi_rec, 4), "n_opoints": 0, "n_isolated": 0, "n_mergers": 0}

    patch_ops = {}
    for oid, (ox, oz) in enumerate(ops):
        pl = int(fg_lbl[ox, oz])
        if pl > 0:
            patch_ops.setdefault(pl, []).append(oid)

    isolated_ids = []
    n_mergers = 0
    for pl, oids in patch_ops.items():
        if len(oids) == 1:
            isolated_ids.append(oids[0])
        else:
            n_mergers += 1

    all_ox = [p[0] for p in ops]
    all_oz = [p[1] for p in ops]
    ay_floor = float(np.percentile(Ay, 10))
    min_w_cells = min_cells_side if min_cells_side is not None else max(3, int(round(0.0078 * nz)))

    iso_masks = []
    iso_meta = []
    for oid in isolated_ids:
        ox, oz = ops[oid]
        comp = find_maximal_single_opoint_mask(Ay, ox, oz, all_ox, all_oz, ay_floor)
        if comp is None:
            continue
        xs_c, zs_c = np.where(comp)
        if len(xs_c) < min_w_cells * min_w_cells:
            continue
        w_z = int(zs_c.max() - zs_c.min() + 1)
        x_present = np.any(comp, axis=1)
        not_p = ~x_present
        if not np.any(not_p):
            continue
        first_false = int(np.argmax(not_p))
        rolled = np.roll(x_present, -first_false)
        on_idx = np.where(rolled)[0]
        w_x = int(on_idx[-1] - on_idx[0] + 1)
        if w_z < min_w_cells or w_x < min_w_cells:
            continue
        iso_masks.append(comp)
        iso_meta.append((ox, oz, w_x, w_z))

    if not iso_masks:
        return [], {"n_far_up": round(n_far_up, 4), "n_near_inflow": round(n_near_inflow, 4),
                    "n_bg_otsu": round(n_bg_otsu, 4), "PB_up": round(PB_up, 4),
                    "psi_rec": round(psi_rec, 4), "n_opoints": len(ops), "n_isolated": 0, "n_mergers": n_mergers}

    mask_id = np.zeros((nx, nz), dtype=np.int32)
    for idx_m, comp in enumerate(iso_masks):
        mask_id[comp] = idx_m + 1
    g_hists = deposit_electron_peak_gamma_1t(xe, ze, uxe, uye, uze, mask_id, len(iso_masks), nx, nz)
    bin_ctrs = 10.0 ** (np.linspace(1.0, 6.0, 61)[:-1] + 0.5 * (5.0 / 60.0))

    rows = []
    inv_PB0 = 2.0 / sigma_e

    for idx_m, (comp, (ox, oz, w_x, w_z)) in enumerate(zip(iso_masks, iso_meta)):
        n_cells = int(np.sum(comp))
        area_frac = n_cells / float(nx * nz)
        w_over_L = w_z / float(nz)
        wpar_over_w = w_x / float(w_z)

        ne_in = ne[comp]
        ne_mean = float(np.mean(ne_in))
        ne_max = float(np.max(ne_in))

        fg_in = comp & fg_mask
        fg_frac = float(np.sum(fg_in)) / float(n_cells)
        ne_fg_mean = float(np.mean(ne[fg_in])) if np.any(fg_in) else ne_mean

        tot_n_e = float(np.sum(me[0][comp]))
        tot_n_p = float(np.sum(mp[0][comp]))
        if tot_n_e <= 1e-12 or tot_n_p <= 1e-12:
            continue
        bx_v = float(np.sum(mp[2][comp]) / tot_n_p)
        bz_v = float(np.sum(mp[3][comp]) / tot_n_p)
        b2 = bx_v * bx_v + bz_v * bz_v
        if b2 >= 0.99:
            sc = math.sqrt(0.99 / b2)
            bx_v *= sc; bz_v *= sc; b2 = 0.99
        Gamma_pl = 1.0 / math.sqrt(1.0 - b2)
        n_comov = ne_mean / Gamma_pl

        g2 = Gamma_pl * Gamma_pl
        Ep_lab = float(np.mean(mp[8][comp]))
        px_p = float(np.mean(mp[6][comp]))
        Txx_p = float(np.mean(mp[4][comp]))
        Tzz_p = float(np.mean(mp[5][comp]))
        Ep_comov = g2 * (Ep_lab - 2.0 * bx_v * px_p + bx_v * bx_v * Txx_p)
        Pxx_p = g2 * (Txx_p - 2.0 * bx_v * px_p + bx_v * bx_v * Ep_lab)
        Pp_2d = 0.5 * (Pxx_p + Tzz_p) * m_ratio * inv_PB0
        eps_p_comov = max(0.0, (Ep_comov / max(tot_n_p / n_cells / Gamma_pl, 1e-12)) - 1.0)

        Ee_lab = float(np.mean(me[8][comp]))
        px_e = float(np.mean(me[6][comp]))
        Txx_e = float(np.mean(me[4][comp]))
        Tzz_e = float(np.mean(me[5][comp]))
        Ee_comov = g2 * (Ee_lab - 2.0 * bx_v * px_e + bx_v * bx_v * Txx_e)
        Pxx_e = g2 * (Txx_e - 2.0 * bx_v * px_e + bx_v * bx_v * Ee_lab)
        Pe_2d = 0.5 * (Pxx_e + Tzz_e) * inv_PB0
        eps_e_comov = max(0.0, (Ee_comov / max(tot_n_e / n_cells / Gamma_pl, 1e-12)) - 1.0)

        Bxp = Bx_c[comp]
        Byp = Gamma_pl * (By_c[comp] + bx_v * Ez_c[comp])
        Bzp = Gamma_pl * (Bz_c[comp] - bx_v * Ey_c[comp])
        P_By = float(np.mean(Byp * Byp))
        P_Bperp = float(np.mean(Bxp * Bxp + Bzp * Bzp))
        virial_lhs = Pp_2d + Pe_2d + P_By

        comp_pad = np.concatenate([comp[-1:, :], comp, comp[:1, :]], axis=0)
        dil = ndimage.binary_dilation(comp_pad, structure=np.ones((3, 3)))[1:-1, :]
        bdy = dil & (~comp)
        if np.any(bdy):
            Bxp_b = Bx_c[bdy]
            Byp_b = Gamma_pl * (By_c[bdy] + bx_v * Ez_c[bdy])
            Bzp_b = Gamma_pl * (Bz_c[bdy] - bx_v * Ey_c[bdy])
            P_B_bdy = float(np.mean(Bxp_b ** 2 + Byp_b ** 2 + Bzp_b ** 2))
            Pp_b = 0.5 * (float(np.mean(mp[4][bdy])) + float(np.mean(mp[5][bdy]))) * m_ratio * inv_PB0
            Pe_b = 0.5 * (float(np.mean(me[4][bdy])) + float(np.mean(me[5][bdy]))) * inv_PB0
            P_tot_bdy = P_B_bdy + Pp_b + Pe_b
        else:
            P_tot_bdy = float("nan")

        kappa_bdy = P_tot_bdy / (1.0 + bg * bg + beta_up) if math.isfinite(P_tot_bdy) else float("nan")

        mean_By = float(np.mean(Byp))
        alpha_g = P_By / (mean_By * mean_By) if abs(mean_By) > 1e-8 else float("nan")
        if bg > 0.0 and n_comov > 1e-8:
            phi_g = abs(mean_By) / (bg * (n_comov / max(n_far_up, 1e-8)))
            phi_g_n0 = abs(mean_By) / (bg * n_comov)
        else:
            phi_g = float("nan")
            phi_g_n0 = float("nan")

        ekin_cell = (me[1][comp] + m_ratio * mp[1][comp]) * inv_PB0
        emag_cell = Bx_c[comp] ** 2 + By_c[comp] ** 2 + Bz_c[comp] ** 2
        ek_sum = float(np.sum(ekin_cell))
        chi_eq = float(np.sum(ekin_cell / (1.0 + emag_cell / np.maximum(ekin_cell, 1e-30))) / ek_sum) if ek_sum > 1e-12 else 0.0

        gh = g_hists[idx_m]
        gamma_e_pk = float(bin_ctrs[int(np.argmax(gh))]) if np.sum(gh) > 0 else float("nan")

        rows.append([
            round(t_lc, 4),
            round(w_over_L, 5),
            round(wpar_over_w, 4),
            round(area_frac, 5),
            round(fg_frac, 4),
            round(ne_mean, 4),
            round(ne_mean / max(n_far_up, 1e-8), 4),
            round(ne_mean / max(n_near_inflow, 1e-8), 4),
            round(ne_mean / max(n_bg_otsu, 1e-8), 4),
            round(ne_fg_mean, 4),
            round(ne_fg_mean / max(n_far_up, 1e-8), 4),
            round(ne_fg_mean / max(n_near_inflow, 1e-8), 4),
            round(ne_max, 3),
            round(n_comov, 4),
            round(n_comov / max(n_far_up, 1e-8), 4),
            round(n_far_up, 4),
            round(n_near_inflow, 4),
            round(PB_up, 4),
            round(Gamma_pl, 4),
            round(bx_v, 4),
            round(Pp_2d, 5),
            round(Pe_2d, 5),
            round(P_By, 5),
            round(P_Bperp, 5),
            round(P_tot_bdy, 5) if math.isfinite(P_tot_bdy) else None,
            round(virial_lhs, 5),
            round(kappa_bdy, 4) if math.isfinite(kappa_bdy) else None,
            round(alpha_g, 4) if math.isfinite(alpha_g) else None,
            round(phi_g, 4) if math.isfinite(phi_g) else None,
            round(phi_g_n0, 4) if math.isfinite(phi_g_n0) else None,
            round(eps_p_comov, 4),
            round(eps_e_comov, 2),
            round(chi_eq, 4),
            round(gamma_e_pk, 1) if math.isfinite(gamma_e_pk) else None,
        ])

    snap_info = {
        "n_far_up": round(n_far_up, 4),
        "n_near_inflow": round(n_near_inflow, 4),
        "n_bg_otsu": round(n_bg_otsu, 4),
        "PB_up": round(PB_up, 4),
        "psi_rec": round(psi_rec, 4),
        "n_opoints": len(ops),
        "n_isolated": len(rows),
        "n_mergers": n_mergers,
    }
    return rows, snap_info


CATALOG_FIELDS = [
    "t_lc", "w_over_L", "wpar_over_w", "area_frac", "fg_frac",
    "ne_over_n0", "ne_over_ninflow", "ne_over_nearinflow", "ne_over_nbg",
    "ne_fg_over_n0", "ne_fg_over_ninflow", "ne_fg_over_nearinflow", "ne_max_over_n0",
    "n_comov_over_n0", "n_comov_over_ninflow",
    "n_inflow", "n_near_inflow", "PB_up", "Gamma_pl", "beta_x",
    "Pp_2d", "Pe_2d", "P_By", "P_Bperp", "P_tot_bdy", "virial_lhs", "kappa_bdy",
    "alpha_g", "phi_g", "phi_g_n0", "eps_p_comov", "eps_e_comov", "chi_eq", "gamma_e_pk",
]


# =============================================================================
# 4. MAIN SIMULATION DRIVER
# =============================================================================

def compute_rad_c(sigma_e, C104, rad_mode, Lx_de0, L_ref_rad=16000.0):
    if rad_mode == "none" or C104 <= 0.0:
        return 0.0
    if rad_mode == "C104":
        return math.sqrt(sigma_e) / (2.0e7 * C104)
    if rad_mode == "C104_scaled_L":
        return (math.sqrt(sigma_e) / (2.0e7 * C104)) * (L_ref_rad / Lx_de0)
    if rad_mode == "fixed_cool_ratio":
        return 32.0 / (sigma_e * Lx_de0)
    raise ValueError(f"Unknown rad_mode: {rad_mode}")


def run_simulation(args):
    t_wall0 = time.time()
    n_threads = max(1, min(int(args.threads), 48))
    if n_threads > 1:
        nb.set_num_threads(n_threads)

    nx = args.nx
    nz = args.nz
    Lx = float(args.Lx)
    dx = Lx / nx
    Lz = nz * dx
    cfl = float(args.cfl)
    dt = cfl * dx
    n_ppc = int(args.nppc)
    m_ratio = float(args.m_ratio)
    sigma_e = float(args.sigma_e)
    sigma = sigma_e / m_ratio
    sqrt_se = math.sqrt(sigma_e)
    bg = float(args.bg)
    theta_e = float(args.theta_e)
    theta_p = theta_e / m_ratio
    C104 = float(args.C104)
    rad_mode = args.rad_mode
    ic_ratio = float(args.ic_ratio)
    L_ref_rad = float(args.L_ref_rad)
    rad_c = compute_rad_c(sigma_e, C104, rad_mode, Lx, L_ref_rad=L_ref_rad)
    lam = float(args.lam) if args.lam > 0 else 0.6 * sqrt_se
    n_filter = int(args.n_filter)
    pert_amp = float(args.pert_amp)
    t_end_lc = float(args.t_end)
    snap_dt_lc = float(args.snap_dt)
    seed = int(args.seed)
    beta_up = 4.0 * theta_e / sigma_e

    n_steps = int(round(t_end_lc * Lx / dt))
    snap_every = max(1, int(round(snap_dt_lc * Lx / dt)))
    snap_start = int(round(args.t_snap_start * Lx / dt))

    if args.verbose:
        print(f"[{args.name}] nx={nx}x{nz}, Lx={Lx:.1f}, dx={dx:.3f}, dt={dt:.4f} (CFL={cfl}), "
              f"ppc={n_ppc}, sig_e={sigma_e:.0f} (sig={sigma:.2f}), bg={bg}, lam={lam:.2f}, "
              f"rad={rad_mode} (rad_c={rad_c:.3e}), steps={n_steps}, th={n_threads}", flush=True)

    Ex = np.zeros((nx, nz + 1), dtype=np.float64)
    Ey = np.zeros((nx, nz + 1), dtype=np.float64)
    Ez = np.zeros((nx, nz), dtype=np.float64)
    Bx = np.zeros((nx, nz), dtype=np.float64)
    By = np.zeros((nx, nz), dtype=np.float64)
    Bz = np.zeros((nx, nz + 1), dtype=np.float64)

    z_h = (np.arange(nz, dtype=np.float64) + 0.5) * dx
    xi = (z_h - 0.5 * Lz) / lam
    Bx[:, :] = np.tanh(xi)[None, :]
    By[:, :] = np.sqrt(1.0 / (np.cosh(xi) ** 2) + bg * bg)[None, :]

    x_n = np.arange(nx, dtype=np.float64) * dx
    z_n = np.arange(nz + 1, dtype=np.float64) * dx
    dAy = pert_amp * (Lx / (2.0 * math.pi)) * (
        np.cos(2.0 * math.pi * x_n / Lx)[:, None] *
        (np.cos(math.pi * (z_n - 0.5 * Lz) / Lz)[None, :] ** 2)
    )
    Bx += -(dAy[:, 1:] - dAy[:, :-1]) / dx
    Bz += (np.roll(dAy, -1, axis=0) - dAy) / dx
    Bz[:, 0] = 0.0
    Bz[:, nz] = 0.0

    rng = np.random.default_rng(seed)
    N_p = nx * nz * n_ppc
    ix0 = np.repeat(np.arange(nx, dtype=np.float64), nz * n_ppc)
    iz0 = np.tile(np.repeat(np.arange(nz, dtype=np.float64), n_ppc), nx)
    xe = ix0 + rng.random(N_p)
    ze = iz0 + rng.random(N_p)
    xp = xe.copy()
    zp = ze.copy()

    uxe, uye, uze = sample_maxwell_juttner_3d(N_p, theta_e, rng)
    uxp, uyp, uzp = sample_maxwell_juttner_3d(N_p, theta_p, rng)

    xi_p = (ze * dx - 0.5 * Lz) / lam
    sech_p = 1.0 / np.cosh(xi_p)
    sech2_p = sech_p * sech_p
    tanh_p = np.tanh(xi_p)
    Jx_req = (sqrt_se / lam) * (sech2_p * tanh_p) / np.sqrt(sech2_p + bg * bg + 1e-30)
    Jy_req = (sqrt_se / lam) * sech2_p

    vdx = 0.5 * Jx_req
    vdy = 0.5 * Jy_req
    vmag = np.sqrt(vdx * vdx + vdy * vdy)
    over = vmag > 0.92
    if np.any(over):
        sc = 0.92 / vmag[over]
        vdx[over] *= sc
        vdy[over] *= sc

    uxe, uye, uze = zenitani_boost_xy(uxe, uye, uze, -vdx, -vdy, rng)
    uxp, uyp, uzp = zenitani_boost_xy(uxp, uyp, uzp, +vdx, +vdy, rng)

    w_ppc = 1.0 / float(n_ppc)
    inv_cfl = 1.0 / cfl
    h_e = -0.5 * sqrt_se * dt
    h_p = +0.5 * (sqrt_se / m_ratio) * dt
    r_dt = rad_c * dt
    r_dt_p = rad_c * dt / (m_ratio ** 3) if m_ratio <= 10.0 else 0.0
    dJ = dt / sqrt_se
    half_cfl = 0.5 * cfl
    ca = dx * dx

    Jx = np.zeros((nx, nz + 1), dtype=np.float64)
    Jy = np.zeros((nx, nz + 1), dtype=np.float64)
    Jz = np.zeros((nx, nz), dtype=np.float64)
    tmp_x = np.zeros_like(Jx)
    tmp_y = np.zeros_like(Jy)
    tmp_z = np.zeros_like(Jz)

    use_par = (n_threads > 1)
    if use_par:
        Jx_buf = np.zeros((n_threads, nx, nz + 1), dtype=np.float64)
        Jy_buf = np.zeros((n_threads, nx, nz + 1), dtype=np.float64)
        Jz_buf = np.zeros((n_threads, nx, nz), dtype=np.float64)

    def calc_energies():
        uB = 0.5 * sigma_e * ca * (float(np.sum(Bx * Bx)) + float(np.sum(By * By)) + float(np.sum(Bz[:, 1:-1] ** 2)))
        uE = 0.5 * sigma_e * ca * (float(np.sum(Ex[:, 1:-1] ** 2)) + float(np.sum(Ey[:, 1:-1] ** 2)) + float(np.sum(Ez * Ez)))
        uke = w_ppc * ca * float(total_kinetic_energy_1t(uxe, uye, uze))
        ukp = w_ppc * ca * m_ratio * float(total_kinetic_energy_1t(uxp, uyp, uzp))
        return uB, uE, uke, ukp

    uB0, uE0, uke0, ukp0 = calc_energies()
    U0 = uB0 + uE0 + uke0 + ukp0
    E_rad_tot = 0.0
    max_dE = 0.0
    rel_dE = 0.0
    divB_max = 0.0
    psi_list = []
    all_rows = []
    timeseries = []

    t_loop0 = time.time()
    for step in range(1, n_steps + 1):
        if use_par:
            update_B_half(Bx, By, Bz, Ex, Ey, Ez, half_cfl, nx, nz)
            er_e = push_and_deposit_par(
                xe, ze, uxe, uye, uze, Ex, Ey, Ez, Bx, By, Bz,
                Jx_buf, Jy_buf, Jz_buf, h_e, r_dt, ic_ratio, -w_ppc, cfl, inv_cfl, nx, nz, n_threads
            )
            E_rad_tot += er_e * w_ppc * ca
            er_p = push_and_deposit_par(
                xp, zp, uxp, uyp, uzp, Ex, Ey, Ez, Bx, By, Bz,
                Jx_buf, Jy_buf, Jz_buf, h_p, r_dt_p, ic_ratio, +w_ppc, cfl, inv_cfl, nx, nz, n_threads
            )
            E_rad_tot += er_p * w_ppc * m_ratio * ca
            zero_and_reduce_currents(Jx, Jy, Jz, Jx_buf, Jy_buf, Jz_buf, nx, nz, n_threads)
            for _ in range(n_filter):
                filter_current_2d_par(Jx, Jy, Jz, tmp_x, tmp_y, tmp_z, nx, nz)
            update_E_full(Ex, Ey, Ez, Bx, By, Bz, Jx, Jy, Jz, cfl, dJ, nx, nz)
            update_B_half(Bx, By, Bz, Ex, Ey, Ez, half_cfl, nx, nz)
        else:
            update_B_half_1t(Bx, By, Bz, Ex, Ey, Ez, half_cfl, nx, nz)
            Jx.fill(0.0); Jy.fill(0.0); Jz.fill(0.0)
            er_e = push_and_deposit_1t(
                xe, ze, uxe, uye, uze, Ex, Ey, Ez, Bx, By, Bz,
                Jx, Jy, Jz, h_e, r_dt, ic_ratio, -w_ppc, cfl, inv_cfl, nx, nz
            )
            E_rad_tot += er_e * w_ppc * ca
            er_p = push_and_deposit_1t(
                xp, zp, uxp, uyp, uzp, Ex, Ey, Ez, Bx, By, Bz,
                Jx, Jy, Jz, h_p, r_dt_p, ic_ratio, +w_ppc, cfl, inv_cfl, nx, nz
            )
            E_rad_tot += er_p * w_ppc * m_ratio * ca
            for _ in range(n_filter):
                filter_current_2d_1t(Jx, Jy, Jz, tmp_x, tmp_y, tmp_z, nx, nz)
            update_E_full_1t(Ex, Ey, Ez, Bx, By, Bz, Jx, Jy, Jz, cfl, dJ, nx, nz)
            update_B_half_1t(Bx, By, Bz, Ex, Ey, Ez, half_cfl, nx, nz)

        if step % snap_every == 0 or step == n_steps:
            t_lc = (step * dt) / Lx
            uB, uE, uke, ukp = calc_energies()
            Utot = uB + uE + uke + ukp + E_rad_tot
            rel_dE = abs(Utot - U0) / U0
            if rel_dE > max_dE:
                max_dE = rel_dE
            divB = float(np.max(np.abs(((np.roll(Bx, -1, axis=0) - Bx) + (Bz[:, 1:] - Bz[:, :-1])) / dx)))
            if divB > divB_max:
                divB_max = divB

            if step >= snap_start:
                rows, sinfo = segment_and_measure_plasmoids(
                    t_lc, Bx, By, Bz, Ex, Ey, Ez,
                    xe, ze, uxe, uye, uze, xp, zp, uxp, uyp, uzp,
                    w_ppc, dx, m_ratio, sigma_e, bg, beta_up
                )
                all_rows.extend(rows)
                if t_lc >= 1.0:
                    psi_list.append(sinfo["psi_rec"])
                timeseries.append({
                    "t_lc": round(t_lc, 4),
                    "uB": round(uB / U0, 5),
                    "uE": round(uE / U0, 5),
                    "uke": round(uke / U0, 5),
                    "ukp": round(ukp / U0, 5),
                    "erad": round(E_rad_tot / U0, 5),
                    "rel_dE": round(rel_dE, 6),
                    **sinfo,
                })
                if args.verbose and (len(timeseries) % 10 == 0 or step == n_steps):
                    elap = time.time() - t_loop0
                    print(f"  [{args.name}] step={step}/{n_steps} (t={t_lc:.2f}) "
                          f"dE={100*rel_dE:.2f}% psi={sinfo['psi_rec']:.2f} "
                          f"iso={sinfo['n_isolated']} tot={len(all_rows)} ({elap:.1f}s)", flush=True)

    wall_s = time.time() - t_wall0
    psi_mean = float(np.mean(psi_list)) if psi_list else 0.0
    psi_max = float(np.max(psi_list)) if psi_list else 0.0

    result = {
        "name": args.name,
        "fields": CATALOG_FIELDS,
        "params": {
            "sigma_e": sigma_e,
            "sigma": round(sigma, 6),
            "m_ratio": m_ratio,
            "bg": bg,
            "theta_e": theta_e,
            "theta_p": round(theta_p, 8),
            "C104": C104,
            "rad_mode": rad_mode,
            "rad_c": rad_c,
            "L_ref_rad": L_ref_rad,
            "ic_ratio": ic_ratio,
            "Lx_de0": Lx,
            "Lz_de0": Lz,
            "nx": nx,
            "nz": nz,
            "dx": round(dx, 6),
            "cfl": cfl,
            "dt": round(dt, 6),
            "n_steps": n_steps,
            "n_ppc": n_ppc,
            "n_filter": n_filter,
            "pert_amp": pert_amp,
            "t_end_lc": t_end_lc,
            "snap_dt_lc": snap_dt_lc,
            "lam": round(lam, 4),
            "seed": seed,
        },
        "diag": {
            "wall_s": round(wall_s, 2),
            "max_dE": round(max_dE, 6),
            "final_dE": round(rel_dE, 6),
            "divB_max": float(f"{divB_max:.3e}"),
            "psi_mean": round(psi_mean, 4),
            "psi_max": round(psi_max, 4),
            "n_total": len(all_rows),
            "n_tge1": sum(1 for r in all_rows if r[0] >= 1.0),
            "f_rad_final": round(E_rad_tot / U0, 5),
        },
        "timeseries": timeseries,
        "rows": all_rows,
    }

    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w") as f:
            json.dump(result, f)
    if args.verbose:
        print(f"[{args.name}] DONE in {wall_s:.1f}s | max_dE={100*max_dE:.3f}% | divB={divB_max:.2e} | "
              f"psi_mean={psi_mean:.3f} | n_total={len(all_rows)} (t>=1: {result['diag']['n_tge1']})", flush=True)
    return result


def parse_args():
    p = argparse.ArgumentParser(description="2D3V Relativistic Radiative PIC for PC-006650")
    p.add_argument("--name", type=str, default="test_run")
    p.add_argument("--sigma-e", type=float, default=40000.0)
    p.add_argument("--m-ratio", type=float, default=1836.0)
    p.add_argument("--bg", type=float, default=0.2)
    p.add_argument("--theta-e", type=float, default=100.0)
    p.add_argument("--C104", type=float, default=200.0)
    p.add_argument("--rad-mode", type=str, default="C104", choices=["C104", "C104_scaled_L", "fixed_cool_ratio", "none"])
    p.add_argument("--L-ref-rad", type=float, default=16000.0)
    p.add_argument("--ic-ratio", type=float, default=0.0)
    p.add_argument("--Lx", type=float, default=16000.0)
    p.add_argument("--nx", type=int, default=1600)
    p.add_argument("--nz", type=int, default=800)
    p.add_argument("--nppc", type=int, default=8)
    p.add_argument("--cfl", type=float, default=0.5)
    p.add_argument("--lam", type=float, default=0.0, help="Sheet half-thickness in d_e0 (<=0 => 0.6*sqrt(sigma_e))")
    p.add_argument("--n-filter", type=int, default=2)
    p.add_argument("--pert-amp", type=float, default=0.04)
    p.add_argument("--t-end", type=float, default=2.5)
    p.add_argument("--snap-dt", type=float, default=0.05)
    p.add_argument("--t-snap-start", type=float, default=0.5)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--threads", type=int, default=1)
    p.add_argument("--out", type=str, default="")
    p.add_argument("--verbose", action="store_true")
    return p.parse_args()


if __name__ == "__main__":
    run_simulation(parse_args())
