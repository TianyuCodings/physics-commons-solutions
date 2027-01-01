"""
Production 2D3V electromagnetic Particle-in-Cell (PIC) solver and kinetic
relative-entropy diagnostic suite for PC-002654:
  "Parameter scaling and temporal evolution of kinetic relative entropy
   during magnetic reconnection."

Physics & Numerical Scheme
--------------------------
- 2D in position space (x periodic on [0, Lx), y conducting specular walls on [0, Ly]),
  3D in velocity space (vx, vy, vz) and electromagnetic fields (Ex, Ey, Ez, Bx, By, Bz).
- Unified pressure-balanced Harris + guide-field + asymmetric inflow current-sheet family
  normalized to side-1 upstream Alfven units (B1=1, n1=1, m_i=1, d_{i1}=1, V_{A1}=1,
  Omega_{ci1}=1, k_B=1, mu_0=1, eps_0=1/c^2).
- Leapfrog Yee FDTD field solver + Boris particle pusher + exact charge-conserving
  1st-order Esirkepov (2001) current deposition (with exact two-segment wall reflection
  so discrete continuity holds to machine precision even at y=0, Ly) + 2-pass exact
  divergence-preserving 1-2-1 binomial current filter.
- Diagnostics computed on a macro-grid (mx x my):
  * Full moments (n, u, P, T, heat-flux tensor Q, heat-flux vector q)
  * Exact 3-way Pythagorean relative-entropy decomposition:
      s_rel/n = s_aniso/n + s_agyro/n + s_HO/n
    using Wishart-bias-corrected second moments and bias-corrected whitened k-NN (k=4)
  * Thermal kinetic entropy flux J_th = q/T + J_{th,rel} via whitened k-NN
  * Centered Lagrangian rates dE_rel/dt, dE_Gauss/dt, dE_int/dt, Pi-D, and Theorem 2 RHS
  * Global Eq. (6) entropy budget: dS_M/dt, dS_rel/dt, -int(Pi-D/T), -int(q.grad(1/T))
  * Control-volume Eq. (7) exhaust entropy budget including Delta_Sigma_flux and
    Delta_Sigma_unsteady.

Note: Uses Numba JIT compilation for production speed. Pure-NumPy/SciPy verification
lives in verify.py.
"""

import os
import json
import time
import math
import numpy as np
from numba import njit
from scipy.spatial import cKDTree
from scipy.special import digamma
from scipy.signal import savgol_filter


# =============================================================================
# NUMBA-COMPILED ESIRKEPOV 2D3V EM-PIC KERNELS
# =============================================================================

@njit(cache=True)
def _wrap_idx(i, nx):
    if i < 0:
        i += nx
        if i < 0:
            i = i % nx
    elif i >= nx:
        i -= nx
        if i >= nx:
            i = i % nx
    return i


@njit(cache=True)
def _esirkepov_segment(x0, y0, x1, y1, vz_avg, qw, dx, dy, dt, nx, ny, Jx, Jy, Jz):
    """Deposit exact charge-conserving 1st-order Esirkepov current for one segment
    with |x1-x0| < dx and 0 <= y0, y1 <= Ly, |y1-y0| < dy."""
    inv_dx = 1.0 / dx
    inv_dy = 1.0 / dy
    fx0 = x0 * inv_dx
    fy0 = y0 * inv_dy
    fx1 = x1 * inv_dx
    fy1 = y1 * inv_dy

    i0 = int(math.floor(fx0))
    i1 = int(math.floor(fx1))
    j0 = int(math.floor(fy0))
    j1 = int(math.floor(fy1))
    if j0 < 0:
        j0 = 0
    elif j0 >= ny:
        j0 = ny - 1
    if j1 < 0:
        j1 = 0
    elif j1 >= ny:
        j1 = ny - 1

    ib = i0 if i0 < i1 else i1
    jb = j0 if j0 < j1 else j1

    wx0 = fx0 - i0
    wx1 = fx1 - i1
    wy0 = fy0 - j0
    wy1 = fy1 - j1
    if wy0 < 0.0:
        wy0 = 0.0
    elif wy0 > 1.0:
        wy0 = 1.0
    if wy1 < 0.0:
        wy1 = 0.0
    elif wy1 > 1.0:
        wy1 = 1.0

    sx0_0 = 0.0; sx0_1 = 0.0; sx0_2 = 0.0
    sx1_0 = 0.0; sx1_1 = 0.0; sx1_2 = 0.0
    sy0_0 = 0.0; sy0_1 = 0.0; sy0_2 = 0.0
    sy1_0 = 0.0; sy1_1 = 0.0; sy1_2 = 0.0

    di0 = i0 - ib
    if di0 == 0:
        sx0_0 = 1.0 - wx0; sx0_1 = wx0
    else:
        sx0_1 = 1.0 - wx0; sx0_2 = wx0

    di1 = i1 - ib
    if di1 == 0:
        sx1_0 = 1.0 - wx1; sx1_1 = wx1
    else:
        sx1_1 = 1.0 - wx1; sx1_2 = wx1

    dj0 = j0 - jb
    if dj0 == 0:
        sy0_0 = 1.0 - wy0; sy0_1 = wy0
    else:
        sy0_1 = 1.0 - wy0; sy0_2 = wy0

    dj1 = j1 - jb
    if dj1 == 0:
        sy1_0 = 1.0 - wy1; sy1_1 = wy1
    else:
        sy1_1 = 1.0 - wy1; sy1_2 = wy1

    dsx0 = sx1_0 - sx0_0
    dsx2 = sx1_2 - sx0_2
    dsy0 = sy1_0 - sy0_0
    dsy2 = sy1_2 - sy0_2

    asx0 = 0.5 * (sx0_0 + sx1_0)
    asx1 = 0.5 * (sx0_1 + sx1_1)
    asx2 = 0.5 * (sx0_2 + sx1_2)
    asy0 = 0.5 * (sy0_0 + sy1_0)
    asy1 = 0.5 * (sy0_1 + sy1_1)
    asy2 = 0.5 * (sy0_2 + sy1_2)

    cx = qw / (dt * dy)
    cy = qw / (dt * dx)
    cz = qw * vz_avg / (dx * dy)

    ix0 = _wrap_idx(ib, nx)
    ix1 = ix0 + 1
    if ix1 == nx:
        ix1 = 0
    ix2 = ix1 + 1
    if ix2 == nx:
        ix2 = 0

    # Jx at edges (ib+1/2, jb+b) and (ib+3/2, jb+b)
    # Note: -W_x(0) = -dsx0*asy_b; -(W_x(0)+W_x(1)) = +W_x(2) = +dsx2*asy_b
    Jx[ix0, jb] -= cx * dsx0 * asy0
    Jx[ix1, jb] += cx * dsx2 * asy0
    if jb + 1 <= ny:
        Jx[ix0, jb + 1] -= cx * dsx0 * asy1
        Jx[ix1, jb + 1] += cx * dsx2 * asy1
    if jb + 2 <= ny:
        Jx[ix0, jb + 2] -= cx * dsx0 * asy2
        Jx[ix1, jb + 2] += cx * dsx2 * asy2

    # Jy at edges (ib+a, jb+1/2) and (ib+a, jb+3/2)
    Jy[ix0, jb] -= cy * dsy0 * asx0
    Jy[ix1, jb] -= cy * dsy0 * asx1
    Jy[ix2, jb] -= cy * dsy0 * asx2
    if jb + 1 < ny:
        Jy[ix0, jb + 1] += cy * dsy2 * asx0
        Jy[ix1, jb + 1] += cy * dsy2 * asx1
        Jy[ix2, jb + 1] += cy * dsy2 * asx2

    # Jz at nodes (ib+a, jb+b) using time-centered shape 0.5*(S0 + S1)
    # Exact 2nd-order weights: 0.5*(sx0*sy0 + sx1*sy1)
    Jz[ix0, jb] += cz * 0.5 * (sx0_0 * sy0_0 + sx1_0 * sy1_0)
    Jz[ix1, jb] += cz * 0.5 * (sx0_1 * sy0_0 + sx1_1 * sy1_0)
    Jz[ix2, jb] += cz * 0.5 * (sx0_2 * sy0_0 + sx1_2 * sy1_0)
    if jb + 1 <= ny:
        Jz[ix0, jb + 1] += cz * 0.5 * (sx0_0 * sy0_1 + sx1_0 * sy1_1)
        Jz[ix1, jb + 1] += cz * 0.5 * (sx0_1 * sy0_1 + sx1_1 * sy1_1)
        Jz[ix2, jb + 1] += cz * 0.5 * (sx0_2 * sy0_1 + sx1_2 * sy1_1)
    if jb + 2 <= ny:
        Jz[ix0, jb + 2] += cz * 0.5 * (sx0_0 * sy0_2 + sx1_0 * sy1_2)
        Jz[ix1, jb + 2] += cz * 0.5 * (sx0_1 * sy0_2 + sx1_1 * sy1_2)
        Jz[ix2, jb + 2] += cz * 0.5 * (sx0_2 * sy0_2 + sx1_2 * sy1_2)


@njit(cache=True)
def _esirkepov_subdivide(x0, y0, x1, y1, vz_avg, qw, dx, dy, dt, nx, ny, Jx, Jy, Jz):
    """Safely subdivide if a rare high-speed particle traverses >= 0.9 cells."""
    adx = abs(x1 - x0)
    ady = abs(y1 - y0)
    if adx < 0.9 * dx and ady < 0.9 * dy:
        _esirkepov_segment(x0, y0, x1, y1, vz_avg, qw, dx, dy, dt, nx, ny, Jx, Jy, Jz)
    else:
        nseg = int(max(math.ceil(adx / (0.8 * dx)), math.ceil(ady / (0.8 * dy))))
        if nseg < 2:
            nseg = 2
        inv_n = 1.0 / nseg
        dsx = (x1 - x0) * inv_n
        dsy = (y1 - y0) * inv_n
        for k in range(nseg):
            xa = x0 + k * dsx
            ya = y0 + k * dsy
            xb = xa + dsx
            yb = ya + dsy
            _esirkepov_segment(xa, ya, xb, yb, vz_avg * inv_n, qw, dx, dy, dt, nx, ny, Jx, Jy, Jz)


@njit(cache=True)
def push_and_deposit_species(xp, yp, vx, vy, vz, q, m, w,
                             Ex, Ey, Ez, Bx, By, Bz,
                             Jx, Jy, Jz, dx, dy, dt, Lx, Ly, nx, ny):
    """Boris velocity push + position update + exact Esirkepov current deposition."""
    inv_dx = 1.0 / dx
    inv_dy = 1.0 / dy
    half_q_dt_m = 0.5 * q * dt / m
    qw = q * w
    Np = xp.shape[0]

    for p in range(Np):
        x0 = xp[p]
        y0 = yp[p]

        # Gather fields at (x0, y0) using Yee-staggered bilinear (CIC) interpolation
        fx = x0 * inv_dx
        fy = y0 * inv_dy
        ix = int(math.floor(fx))
        iy = int(math.floor(fy))
        if iy < 0:
            iy = 0
        elif iy >= ny:
            iy = ny - 1
        wx1 = fx - ix
        wx0 = 1.0 - wx1
        wy1 = fy - iy
        wy0 = 1.0 - wy1
        ix0 = _wrap_idx(ix, nx)
        ix1 = ix0 + 1
        if ix1 == nx:
            ix1 = 0

        fxh = fx - 0.5
        fyh = fy - 0.5
        ixh = int(math.floor(fxh))
        iyh = int(math.floor(fyh))
        wxh1 = fxh - ixh
        wxh0 = 1.0 - wxh1
        wyh1 = fyh - iyh
        wyh0 = 1.0 - wyh1
        ixh0 = _wrap_idx(ixh, nx)
        ixh1 = ixh0 + 1
        if ixh1 == nx:
            ixh1 = 0
        iyh0 = 0 if iyh < 0 else (ny - 1 if iyh >= ny else iyh)
        iyh1 = 0 if (iyh + 1) < 0 else (ny - 1 if (iyh + 1) >= ny else (iyh + 1))

        ex = (wxh0 * wy0 * Ex[ixh0, iy] + wxh1 * wy0 * Ex[ixh1, iy] +
              wxh0 * wy1 * Ex[ixh0, iy + 1] + wxh1 * wy1 * Ex[ixh1, iy + 1])
        ey = (wx0 * wyh0 * Ey[ix0, iyh0] + wx1 * wyh0 * Ey[ix1, iyh0] +
              wx0 * wyh1 * Ey[ix0, iyh1] + wx1 * wyh1 * Ey[ix1, iyh1])
        ez = (wx0 * wy0 * Ez[ix0, iy] + wx1 * wy0 * Ez[ix1, iy] +
              wx0 * wy1 * Ez[ix0, iy + 1] + wx1 * wy1 * Ez[ix1, iy + 1])
        bx = (wx0 * wyh0 * Bx[ix0, iyh0] + wx1 * wyh0 * Bx[ix1, iyh0] +
              wx0 * wyh1 * Bx[ix0, iyh1] + wx1 * wyh1 * Bx[ix1, iyh1])
        by = (wxh0 * wy0 * By[ixh0, iy] + wxh1 * wy0 * By[ixh1, iy] +
              wxh0 * wy1 * By[ixh0, iy + 1] + wxh1 * wy1 * By[ixh1, iy + 1])
        bz = (wxh0 * wyh0 * Bz[ixh0, iyh0] + wxh1 * wyh0 * Bz[ixh1, iyh0] +
              wxh0 * wyh1 * Bz[ixh0, iyh1] + wxh1 * wyh1 * Bz[ixh1, iyh1])

        # Boris rotation
        vmx = vx[p] + half_q_dt_m * ex
        vmy = vy[p] + half_q_dt_m * ey
        vmz = vz[p] + half_q_dt_m * ez

        tx = half_q_dt_m * bx
        ty = half_q_dt_m * by
        tz = half_q_dt_m * bz
        s = 2.0 / (1.0 + tx * tx + ty * ty + tz * tz)
        sx = s * tx; sy = s * ty; sz = s * tz

        vpx = vmx + vmy * tz - vmz * ty
        vpy = vmy + vmz * tx - vmx * tz
        vpz = vmz + vmx * ty - vmy * tx

        nvx = vmx + vpy * sz - vpz * sy + half_q_dt_m * ex
        nvy = vmy + vpz * sx - vpx * sz + half_q_dt_m * ey
        nvz = vmz + vpx * sy - vpy * sx + half_q_dt_m * ez

        vx[p] = nvx
        vy[p] = nvy
        vz[p] = nvz

        # Position advance + exact Esirkepov current deposition with specular wall split
        x1 = x0 + nvx * dt
        y1 = y0 + nvy * dt

        if y1 > 0.0 and y1 < Ly:
            _esirkepov_subdivide(x0, y0, x1, y1, nvz, qw, dx, dy, dt, nx, ny, Jx, Jy, Jz)
            yf = y1
        elif y1 <= 0.0:
            denom = y0 - y1
            frac = y0 / denom if denom > 1e-30 else 0.5
            xw = x0 + frac * (x1 - x0)
            yf = -y1
            if yf >= Ly:
                yf = Ly - 1e-9 * dy
            _esirkepov_subdivide(x0, y0, xw, 0.0, nvz * frac, qw, dx, dy, dt, nx, ny, Jx, Jy, Jz)
            _esirkepov_subdivide(xw, 0.0, x1, yf, nvz * (1.0 - frac), qw, dx, dy, dt, nx, ny, Jx, Jy, Jz)
            vy[p] = -nvy
        else:
            denom = y1 - y0
            frac = (Ly - y0) / denom if denom > 1e-30 else 0.5
            xw = x0 + frac * (x1 - x0)
            yf = 2.0 * Ly - y1
            if yf <= 0.0:
                yf = 1e-9 * dy
            _esirkepov_subdivide(x0, y0, xw, Ly, nvz * frac, qw, dx, dy, dt, nx, ny, Jx, Jy, Jz)
            _esirkepov_subdivide(xw, Ly, x1, yf, nvz * (1.0 - frac), qw, dx, dy, dt, nx, ny, Jx, Jy, Jz)
            vy[p] = -nvy

        xf = x1
        if xf < 0.0:
            xf += Lx
            if xf < 0.0:
                xf = xf % Lx
        elif xf >= Lx:
            xf -= Lx
            if xf >= Lx:
                xf = xf % Lx
        xp[p] = xf
        yp[p] = yf


@njit(cache=True)
def deposit_rho_nodes(xp, yp, qw, dx, dy, nx, ny, rho):
    """Exact 1st-order CIC node charge density deposition matching Esirkepov."""
    inv_dx = 1.0 / dx
    inv_dy = 1.0 / dy
    c = qw / (dx * dy)
    for p in range(xp.shape[0]):
        fx = xp[p] * inv_dx
        fy = yp[p] * inv_dy
        ix = int(math.floor(fx))
        iy = int(math.floor(fy))
        if iy < 0:
            iy = 0
        elif iy >= ny:
            iy = ny - 1
        wx1 = fx - ix; wx0 = 1.0 - wx1
        wy1 = fy - iy; wy0 = 1.0 - wy1
        ix0 = ix % nx; ix1 = (ix + 1) % nx
        rho[ix0, iy] += c * wx0 * wy0
        rho[ix1, iy] += c * wx1 * wy0
        rho[ix0, iy + 1] += c * wx0 * wy1
        rho[ix1, iy + 1] += c * wx1 * wy1


@njit(cache=True)
def smooth_j_binomial(Jx, Jy, Jz, passes):
    """Exact discrete divergence-preserving 1-2-1 binomial filter (commutes with div
    to machine precision at all interior nodes and walls)."""
    nx, ny1 = Jx.shape
    ny = ny1 - 1
    tmp_x = np.empty_like(Jx)
    tmp_y = np.empty_like(Jy)
    tmp_z = np.empty_like(Jz)
    for _ in range(passes):
        # X-pass (periodic)
        for i in range(nx):
            im = nx - 1 if i == 0 else i - 1
            ip = 0 if i == nx - 1 else i + 1
            for j in range(ny1):
                tmp_x[i, j] = 0.25 * Jx[im, j] + 0.5 * Jx[i, j] + 0.25 * Jx[ip, j]
                tmp_z[i, j] = 0.25 * Jz[im, j] + 0.5 * Jz[i, j] + 0.25 * Jz[ip, j]
            for j in range(ny):
                tmp_y[i, j] = 0.25 * Jy[im, j] + 0.5 * Jy[i, j] + 0.25 * Jy[ip, j]
        # Y-pass (exact wall commutation)
        for i in range(nx):
            Jx[i, 0] = 0.75 * tmp_x[i, 0] + 0.25 * tmp_x[i, 1]
            Jx[i, ny] = 0.25 * tmp_x[i, ny - 1] + 0.75 * tmp_x[i, ny]
            Jz[i, 0] = 0.75 * tmp_z[i, 0] + 0.25 * tmp_z[i, 1]
            Jz[i, ny] = 0.25 * tmp_z[i, ny - 1] + 0.75 * tmp_z[i, ny]
            for j in range(1, ny):
                Jx[i, j] = 0.25 * tmp_x[i, j - 1] + 0.5 * tmp_x[i, j] + 0.25 * tmp_x[i, j + 1]
                Jz[i, j] = 0.25 * tmp_z[i, j - 1] + 0.5 * tmp_z[i, j] + 0.25 * tmp_z[i, j + 1]
            Jy[i, 0] = 0.5 * tmp_y[i, 0] + 0.25 * tmp_y[i, 1]
            Jy[i, ny - 1] = 0.25 * tmp_y[i, ny - 2] + 0.5 * tmp_y[i, ny - 1]
            for j in range(1, ny - 1):
                Jy[i, j] = 0.25 * tmp_y[i, j - 1] + 0.5 * tmp_y[i, j] + 0.25 * tmp_y[i, j + 1]


@njit(cache=True)
def smooth_rho_binomial(rho, passes):
    """Matching 1-2-1 filter on node charge density rho for Gauss's law verification."""
    nx, ny1 = rho.shape
    ny = ny1 - 1
    out = rho.copy()
    tmp = np.empty_like(rho)
    for _ in range(passes):
        for i in range(nx):
            im = nx - 1 if i == 0 else i - 1
            ip = 0 if i == nx - 1 else i + 1
            for j in range(ny1):
                tmp[i, j] = 0.25 * out[im, j] + 0.5 * out[i, j] + 0.25 * out[ip, j]
        for i in range(nx):
            out[i, 0] = 0.75 * tmp[i, 0] + 0.25 * tmp[i, 1]
            out[i, ny] = 0.25 * tmp[i, ny - 1] + 0.75 * tmp[i, ny]
            for j in range(1, ny):
                out[i, j] = 0.25 * tmp[i, j - 1] + 0.5 * tmp[i, j] + 0.25 * tmp[i, j + 1]
    return out


@njit(cache=True)
def advance_B_half(Bx, By, Bz, Ex, Ey, Ez, dx, dy, dt_half):
    """Half-step Faraday advance on Yee grid."""
    nx, ny = Bx.shape
    cx = dt_half / dx
    cy = dt_half / dy
    for i in range(nx):
        ip = 0 if i == nx - 1 else i + 1
        for j in range(ny):
            Bx[i, j] -= cy * (Ez[i, j + 1] - Ez[i, j])
            Bz[i, j] += cy * (Ex[i, j + 1] - Ex[i, j]) - cx * (Ey[ip, j] - Ey[i, j])
        for j in range(1, ny):
            By[i, j] += cx * (Ez[ip, j] - Ez[i, j])


@njit(cache=True)
def advance_E_full(Ex, Ey, Ez, Bx, By, Bz, Jx, Jy, Jz, dx, dy, dt, c2):
    """Full-step Ampere-Maxwell advance on Yee grid (conducting walls: Ex=Ez=0 at j=0,ny)."""
    nx, ny = Bx.shape
    inv_dx = 1.0 / dx
    inv_dy = 1.0 / dy
    c2dt = c2 * dt
    for i in range(nx):
        im = nx - 1 if i == 0 else i - 1
        for j in range(1, ny):
            Ex[i, j] += c2dt * ((Bz[i, j] - Bz[i, j - 1]) * inv_dy - Jx[i, j])
            Ez[i, j] += c2dt * ((By[i, j] - By[im, j]) * inv_dx
                                - (Bx[i, j] - Bx[i, j - 1]) * inv_dy - Jz[i, j])
        for j in range(ny):
            Ey[i, j] += c2dt * (-(Bz[i, j] - Bz[im, j]) * inv_dx - Jy[i, j])


@njit(cache=True)
def _calc_Q_tensor(dv, scale):
    """Fast Numba computation of symmetric 3x3x3 third central moment tensor Q_{abc}."""
    Q = np.zeros((3, 3, 3))
    n = dv.shape[0]
    q000 = 0.0; q001 = 0.0; q002 = 0.0
    q011 = 0.0; q012 = 0.0; q022 = 0.0
    q111 = 0.0; q112 = 0.0; q122 = 0.0; q222 = 0.0
    for p in range(n):
        a = dv[p, 0]; b = dv[p, 1]; c = dv[p, 2]
        aa = a * a; ab = a * b; ac = a * c
        bb = b * b; bc = b * c; cc = c * c
        q000 += aa * a; q001 += aa * b; q002 += aa * c
        q011 += a * bb; q012 += a * bc; q022 += a * cc
        q111 += bb * b; q112 += bb * c; q122 += b * cc; q222 += cc * c
    Q[0, 0, 0] = q000 * scale
    Q[0, 0, 1] = Q[0, 1, 0] = Q[1, 0, 0] = q001 * scale
    Q[0, 0, 2] = Q[0, 2, 0] = Q[2, 0, 0] = q002 * scale
    Q[0, 1, 1] = Q[1, 0, 1] = Q[1, 1, 0] = q011 * scale
    Q[0, 1, 2] = Q[0, 2, 1] = Q[1, 0, 2] = Q[1, 2, 0] = Q[2, 0, 1] = Q[2, 1, 0] = q012 * scale
    Q[0, 2, 2] = Q[2, 0, 2] = Q[2, 2, 0] = q022 * scale
    Q[1, 1, 1] = q111 * scale
    Q[1, 1, 2] = Q[1, 2, 1] = Q[2, 1, 1] = q112 * scale
    Q[1, 2, 2] = Q[2, 1, 2] = Q[2, 2, 1] = q122 * scale
    Q[2, 2, 2] = q222 * scale
    return Q


# =============================================================================
# KINETIC RELATIVE ENTROPY, MOMENTS, AND THERMAL ENTROPY FLUX DIAGNOSTICS
# =============================================================================

_KNN_BIAS_CACHE = {}


def knn_gaussian_bias_3d(N, k=4):
    """Precomputed finite-N bias of whitened 3D Kozachenko-Leonenko entropy estimator
    relative to N(0, I_3). Uses 32 Monte Carlo draws per log2-bin so lookup error < 5e-4."""
    key = (int(round(math.log2(max(N, 64)) * 8)), k)
    if key not in _KNN_BIAS_CACHE:
        n_ref = int(round(2.0 ** (key[0] / 8.0)))
        rng = np.random.default_rng(202626540 + key[0] * 17 + k)
        h_norm = 1.5 * math.log(2.0 * math.pi * math.e)
        n_rep = 32 if n_ref <= 4096 else 16
        bs = np.empty(n_rep)
        for r_i in range(n_rep):
            pts = rng.standard_normal((n_ref, 3))
            pts -= pts.mean(axis=0)
            C = (pts.T @ pts) / n_ref
            ev, ec = np.linalg.eigh(C)
            pw = pts @ (ec @ np.diag(1.0 / np.sqrt(np.maximum(ev, 1e-30))) @ ec.T)
            d, _ = cKDTree(pw).query(pw, k=k + 1)
            rad = np.maximum(d[:, k], 1e-15)
            bs[r_i] = digamma(n_ref) - digamma(k) + math.log(4.0 * math.pi / 3.0) + 3.0 * np.mean(np.log(rad)) - h_norm
        _KNN_BIAS_CACHE[key] = float(np.mean(bs))
    return _KNN_BIAS_CACHE[key]


def eval_macro_diagnostics(xp, yp, vx, vy, vz, m, w, Bx, By, Bz, Lx, Ly,
                           mx=32, my=16, k=4, wishart_correct=True):
    """Evaluate all fluid moments, 3-way relative entropy decomposition, heat-flux
    tensor Q, heat-flux vector q, and thermal kinetic entropy flux J_th on an mx x my
    macro-grid."""
    dx_m = Lx / mx
    dy_m = Ly / my
    dV_m = dx_m * dy_m
    nx, ny = Bx.shape
    sx = nx // mx
    sy = ny // my

    B_mac = np.zeros((mx, my, 3))
    for i in range(mx):
        for j in range(my):
            B_mac[i, j, 0] = np.mean(Bx[i * sx:(i + 1) * sx, j * sy:(j + 1) * sy])
            B_mac[i, j, 1] = np.mean(By[i * sx:(i + 1) * sx, j * sy:(j + 1) * sy + 1])
            B_mac[i, j, 2] = np.mean(Bz[i * sx:(i + 1) * sx, j * sy:(j + 1) * sy])

    ix = np.clip((xp / dx_m).astype(np.int64), 0, mx - 1)
    iy = np.clip((yp / dy_m).astype(np.int64), 0, my - 1)
    cid = ix * my + iy
    order = np.argsort(cid)
    bnds = np.searchsorted(cid[order], np.arange(mx * my + 1))

    n_arr = np.zeros((mx, my))
    T_arr = np.zeros((mx, my))
    u_arr = np.zeros((mx, my, 3))
    P_arr = np.zeros((mx, my, 3, 3))
    Q_arr = np.zeros((mx, my, 3, 3, 3))
    q_arr = np.zeros((mx, my, 3))
    Jth_arr = np.zeros((mx, my, 3))
    s_rel = np.zeros((mx, my))
    s_an = np.zeros((mx, my))
    s_ag = np.zeros((mx, my))
    s_ho = np.zeros((mx, my))
    cnt_arr = np.zeros((mx, my), dtype=np.int64)

    h_norm = 1.5 * math.log(2.0 * math.pi * math.e)
    c_vol = math.log(4.0 * math.pi / 3.0)

    for c_idx in range(mx * my):
        i = c_idx // my
        j = c_idx % my
        a = bnds[c_idx]
        b = bnds[c_idx + 1]
        cnt = b - a
        cnt_arr[i, j] = cnt
        n_loc = cnt * w / dV_m
        n_arr[i, j] = n_loc
        if cnt >= 40:
            idx = order[a:b]
            v = np.empty((cnt, 3))
            v[:, 0] = vx[idx]
            v[:, 1] = vy[idx]
            v[:, 2] = vz[idx]
            u = v.mean(axis=0)
            dv = v - u
            C = (dv.T @ dv) / cnt
            ev, ec = np.linalg.eigh(C)
            ev = np.maximum(ev, 1e-30)
            c_tr = float((ev[0] + ev[1] + ev[2]) / 3.0)
            sg = -0.5 * math.log((c_tr ** 3) / float(ev[0] * ev[1] * ev[2]))

            Bn = float(np.linalg.norm(B_mac[i, j]))
            if Bn > 1e-10:
                bh = B_mac[i, j] / Bn
                cp = float(bh @ C @ bh)
                cperp = max(0.5 * (3.0 * c_tr - cp), 1e-30)
                san = -0.5 * math.log((c_tr ** 3) / (cp * cperp * cperp))
                sag = sg - san
            else:
                san = sg
                sag = 0.0

            if wishart_correct:
                # Exact asymptotic Wishart bias for N Gaussian samples in 3D:
                # E[s_aniso] = -1/(2(N-1)), E[s_agyro] = -2/(N-1)
                # Left unclamped so a true Maxwellian has unbiased expectation 0.0
                # while preserving exact additivity s_gauss = s_aniso + s_agyro.
                san = san + 0.5 / (cnt - 1.0)
                sag = sag + 2.0 / (cnt - 1.0)
                sg = san + sag

            # Whitened k-NN for s_HO and thermal entropy flux J_th = -k_B int v' f ln f d^3v
            vw = dv @ (ec @ np.diag(1.0 / np.sqrt(ev)) @ ec.T)
            dists, _ = cKDTree(vw).query(vw, k=k + 1)
            rad = np.maximum(dists[:, k], 1e-15)
            log_r = np.log(rad)
            h_est = digamma(cnt) - digamma(k) + c_vol + 3.0 * float(np.mean(log_r))
            sho = (h_est - h_norm) - knn_gaussian_bias_3d(cnt, k=k)

            # Thermal entropy flux per unit volume (k_B = 1):
            # J_th / n = -E[v' ln f] = +3 * E[v' ln r_k] (constants cancel since E[v']=0)
            Jth_arr[i, j] = n_loc * 3.0 * np.mean(dv * log_r[:, None], axis=0)

            # Pressure tensor P and heat-flux tensor Q, vector heat flux q
            u_arr[i, j] = u
            T_arr[i, j] = m * c_tr
            P_arr[i, j] = (n_loc * m) * C
            Q_loc = _calc_Q_tensor(dv, n_loc * m / cnt)
            Q_arr[i, j] = Q_loc
            q_arr[i, j, 0] = 0.5 * (Q_loc[0, 0, 0] + Q_loc[0, 1, 1] + Q_loc[0, 2, 2])
            q_arr[i, j, 1] = 0.5 * (Q_loc[1, 0, 0] + Q_loc[1, 1, 1] + Q_loc[1, 2, 2])
            q_arr[i, j, 2] = 0.5 * (Q_loc[2, 0, 0] + Q_loc[2, 1, 1] + Q_loc[2, 2, 2])

            s_an[i, j] = san
            s_ag[i, j] = sag
            s_ho[i, j] = sho
            s_rel[i, j] = sg + sho

    return {
        "n": n_arr, "T": T_arr, "u": u_arr, "P": P_arr, "Q": Q_arr, "q": q_arr,
        "Jth": Jth_arr, "s_rel": s_rel, "s_aniso": s_an, "s_agyro": s_ag, "s_ho": s_ho,
        "s_gauss": s_an + s_ag, "B": B_mac, "cnt": cnt_arr,
    }


def _grad_x_periodic(arr, dx):
    return (np.roll(arr, -1, axis=0) - np.roll(arr, 1, axis=0)) / (2.0 * dx)


def _grad_y_wall(arr, dy):
    out = np.zeros_like(arr)
    out[:, 1:-1] = (arr[:, 2:] - arr[:, :-2]) / (2.0 * dy)
    out[:, 0] = (arr[:, 1] - arr[:, 0]) / dy
    out[:, -1] = (arr[:, -1] - arr[:, -2]) / dy
    return out


def _smooth_macro_1pass(arr):
    """1-pass 1-2-1 spatial binomial filter on macro-grid (periodic x, Neumann y)
    used only for noisy finite-difference derivatives (dE/dt and Theorem 2 check)."""
    out = 0.25 * np.roll(arr, 1, axis=0) + 0.5 * arr + 0.25 * np.roll(arr, -1, axis=0)
    t = out.copy()
    out[:, 1:-1] = 0.25 * t[:, :-2] + 0.5 * t[:, 1:-1] + 0.25 * t[:, 2:]
    out[:, 0] = 0.75 * t[:, 0] + 0.25 * t[:, 1]
    out[:, -1] = 0.25 * t[:, -2] + 0.75 * t[:, -1]
    return out


def compute_triplet_rates_and_budgets(m0, m1, m2, dt_fd, dx_m, dy_m, xX, yX, Lx, Ly):
    """Compute Lagrangian rates (dE_rel/dt, dE_Gauss/dt, dE_int/dt), Theorem 2 RHS,
    Global Eq. (6) budget, and Control-Volume Eq. (7) budget from a centered triplet."""
    mx, my = m1["n"].shape
    dV_m = dx_m * dy_m
    n = np.maximum(m1["n"], 1e-12)
    T = np.maximum(m1["T"], 1e-12)
    u = m1["u"]
    P = m1["P"]
    Q = m1["Q"]
    q = m1["q"]
    Jth = m1["Jth"]

    # 1-pass spatially filtered macro-fields for low-noise finite-difference derivatives
    # (following Cassak et al. 2023 / Barbhuiya et al. 2024 noise-reduction practice;
    #  unsmoothed raw fields are retained for all s_rel values, Eq. 6, and Eq. 7.)
    ns = np.maximum(_smooth_macro_1pass(n), 1e-12)
    Ts = np.maximum(_smooth_macro_1pass(T), 1e-12)
    us = _smooth_macro_1pass(u)
    Ps = _smooth_macro_1pass(P)
    Qs = _smooth_macro_1pass(Q)
    qs = _smooth_macro_1pass(q)

    # Centered time and space derivatives for Lagrangian rates
    def lagr(f0, f1, f2, vel):
        dfdt = (f2 - f0) / (2.0 * dt_fd)
        dfdx = _grad_x_periodic(f1, dx_m)
        dfdy = _grad_y_wall(f1, dy_m)
        return dfdt + vel[:, :, 0] * dfdx + vel[:, :, 1] * dfdy

    dE_rel = Ts * lagr(_smooth_macro_1pass(m0["s_rel"]), _smooth_macro_1pass(m1["s_rel"]),
                       _smooth_macro_1pass(m2["s_rel"]), us)
    dE_gauss = Ts * lagr(_smooth_macro_1pass(m0["s_gauss"]), _smooth_macro_1pass(m1["s_gauss"]),
                         _smooth_macro_1pass(m2["s_gauss"]), us)
    dE_int = 1.5 * lagr(_smooth_macro_1pass(m0["T"]), _smooth_macro_1pass(m1["T"]),
                        _smooth_macro_1pass(m2["T"]), us)

    # Raw (unsmoothed) velocity gradient & Pi-D for exact unsmoothed Eq. (6) balance
    grad_u_raw = np.zeros((mx, my, 3, 3))
    grad_u_raw[:, :, 0, :] = _grad_x_periodic(u, dx_m)
    grad_u_raw[:, :, 1, :] = _grad_y_wall(u, dy_m)
    div_u_raw = grad_u_raw[:, :, 0, 0] + grad_u_raw[:, :, 1, 1]
    P_sc_raw = (P[:, :, 0, 0] + P[:, :, 1, 1] + P[:, :, 2, 2]) / 3.0
    I3 = np.eye(3)[None, None, :, :]
    Pi_raw = P - P_sc_raw[:, :, None, None] * I3
    D_raw = 0.5 * (grad_u_raw + np.swapaxes(grad_u_raw, -1, -2)) - (div_u_raw / 3.0)[:, :, None, None] * I3
    Pi_D_raw = -np.sum(Pi_raw * D_raw, axis=(-1, -2))

    # Smoothed velocity gradient, Pi-D, and Theorem 2 RHS
    grad_u = np.zeros((mx, my, 3, 3))
    grad_u[:, :, 0, :] = _grad_x_periodic(us, dx_m)
    grad_u[:, :, 1, :] = _grad_y_wall(us, dy_m)
    div_u = grad_u[:, :, 0, 0] + grad_u[:, :, 1, 1]

    P_scalar = (Ps[:, :, 0, 0] + Ps[:, :, 1, 1] + Ps[:, :, 2, 2]) / 3.0
    Pi = Ps - P_scalar[:, :, None, None] * I3
    D = 0.5 * (grad_u + np.swapaxes(grad_u, -1, -2)) - (div_u / 3.0)[:, :, None, None] * I3
    Pi_D = -np.sum(Pi * D, axis=(-1, -2))
    p_dil = -P_scalar * div_u

    # Heat-flux tensor divergence div_Q[i,j,b,c] = dQ_{0bc}/dx + dQ_{1bc}/dy
    div_Q = _grad_x_periodic(Qs[:, :, 0, :, :], dx_m) + _grad_y_wall(Qs[:, :, 1, :, :], dy_m)
    div_q = _grad_x_periodic(qs[:, :, 0], dx_m) + _grad_y_wall(qs[:, :, 1], dy_m)

    # Theorem 2 RHS: n dE_Gauss/dt = -Pi-D + div(q) - (P_s/2) Tr[P^{-1} div(Q)]
    thm2_rhs_n = np.zeros((mx, my))
    for i in range(mx):
        for j in range(my):
            if m1["cnt"][i, j] >= 40:
                Pinv = np.linalg.inv(Ps[i, j] + 1e-18 * np.eye(3))
                thm2_rhs_n[i, j] = (-Pi_D[i, j] + div_q[i, j]
                                    - 0.5 * P_scalar[i, j] * np.trace(Pinv @ div_Q[i, j]))
    thm2_rhs = thm2_rhs_n / ns

    # -------------------------------------------------------------------------
    # Global Eq. (6) Entropy Balance over full closed/periodic domain Omega
    # (computed on UNSMOOTHED raw fields for exact discrete IBP):
    #   d/dt int s_rel dV = -d/dt int s_M dV = -int (Pi-D / T) dV - int q . grad(1/T) dV
    # -------------------------------------------------------------------------
    def global_entropies(md):
        nm = np.maximum(md["n"], 1e-12)
        Tm = np.maximum(md["T"], 1e-12)
        sM_tilde = 1.5 * np.log(Tm) - np.log(nm)
        SM = float(np.sum(nm * sM_tilde) * dV_m)
        Srel = float(np.sum(nm * md["s_rel"]) * dV_m)
        return SM, Srel, SM + Srel

    SM0, Srel0, Stot0 = global_entropies(m0)
    SM1, Srel1, Stot1 = global_entropies(m1)
    SM2, Srel2, Stot2 = global_entropies(m2)
    dSM_dt = (SM2 - SM0) / (2.0 * dt_fd)
    dSrel_dt = (Srel2 - Srel0) / (2.0 * dt_fd)
    dStot_dt = (Stot2 - Stot0) / (2.0 * dt_fd)

    invT = 1.0 / T
    d_invT_dx = _grad_x_periodic(invT, dx_m)
    d_invT_dy = _grad_y_wall(invT, dy_m)
    int_PiD_over_T = float(np.sum(Pi_D_raw * invT) * dV_m)
    int_q_grad_invT = float(np.sum((q[:, :, 0] * d_invT_dx + q[:, :, 1] * d_invT_dy)) * dV_m)
    # Discrete flux-form divergence of q for exact integration-by-parts verification:
    # Use interior y-faces (q_y = 0 at y=0, Ly walls) and periodic x-faces
    qx_f = 0.5 * (q[:, :, 0] + np.roll(q[:, :, 0], -1, axis=0))
    qy_f = 0.5 * (q[:, :, 1][:, :-1] + q[:, :, 1][:, 1:])
    divq_cons = (qx_f - np.roll(qx_f, 1, axis=0)) / dx_m
    divq_cons[:, 0] += qy_f[:, 0] / dy_m
    divq_cons[:, 1:-1] += (qy_f[:, 1:] - qy_f[:, :-1]) / dy_m
    divq_cons[:, -1] += -qy_f[:, -1] / dy_m
    int_neg_divq_over_T = float(np.sum(-divq_cons * invT) * dV_m)
    # Exact discrete partner of divq_cons: sum q_f . grad_f(1/T)
    int_q_grad_invT_cons = float(
        (np.sum(qx_f * (np.roll(invT, -1, axis=0) - invT) / dx_m)
         + np.sum(qy_f * (invT[:, 1:] - invT[:, :-1]) / dy_m)) * dV_m
    )

    eq6 = {
        "SM": SM1, "Srel": Srel1, "Stot": Stot1,
        "dSM_dt": dSM_dt, "dSrel_dt": dSrel_dt, "dStot_dt": dStot_dt,
        "neg_dSM_dt": -dSM_dt,
        "int_PiD_over_T": int_PiD_over_T,
        "int_q_grad_invT": int_q_grad_invT,
        "int_q_grad_invT_cons": int_q_grad_invT_cons,
        "int_neg_divq_over_T": int_neg_divq_over_T,
        "rhs_eq6_correct": -int_PiD_over_T - int_q_grad_invT_cons,
        "rhs_eq6_wrong_sign": -int_PiD_over_T + int_q_grad_invT_cons,
    }

    # -------------------------------------------------------------------------
    # Control-Volume Eq. (7) Exhaust Budget around instantaneous X-line (xX, yX):
    #   Box: |x - xX| <= 4.5 (18 macro-cells in x), |y - yX| <= 1.5 (6 macro-cells in y)
    #   Exact discrete face fluxes so continuity holds cleanly.
    # -------------------------------------------------------------------------
    ixX = int(round(xX / dx_m - 0.5)) % mx
    iyX = int(np.clip(round(yX / dy_m - 0.5), 3, my - 4))
    hx = min(9, mx // 4 + 1)  # 9 cells -> half-width 4.5 d_i on 32x16
    hy = 3                     # 3 cells -> half-width 1.5 d_i on 32x16
    j_lo = max(1, iyX - hy)
    j_hi = min(my - 1, iyX + hy)  # exclusive: j in [j_lo, j_hi)
    i_cells = np.array([(ixX - hx + k) % mx for k in range(2 * hx)], dtype=np.int64)
    j_cells = np.arange(j_lo, j_hi, dtype=np.int64)

    def tilde_fields(md):
        nm = np.maximum(md["n"], 1e-12)
        Tm = np.maximum(md["T"], 1e-12)
        sM_t = 1.5 * np.log(Tm) - np.log(nm)
        srel_t = md["s_rel"]
        return nm, sM_t, srel_t, sM_t + srel_t

    n0, sM0_t, srel0_t, stot0_t = tilde_fields(m0)
    n1, sM1_t, srel1_t, stot1_t = tilde_fields(m1)
    n2, sM2_t, srel2_t, stot2_t = tilde_fields(m2)

    # Left outflow face (between i_left_out and i_left_in), outward normal = -x
    i_l_in = i_cells[0]
    i_l_out = (i_l_in - 1) % mx
    # Right outflow face (between i_right_in and i_right_out), outward normal = +x
    i_r_in = i_cells[-1]
    i_r_out = (i_r_in + 1) % mx

    def face_flux_x(arr_a, arr_b, sign):
        return float(np.sum(0.5 * (arr_a + arr_b) * sign) * dy_m)

    def face_flux_y(arr_a, arr_b, sign):
        return float(np.sum(0.5 * (arr_a + arr_b) * sign) * dx_m)

    # Advective particle flux n*u_x and n*u_y
    nux = n1 * u[:, :, 0]
    nuy = n1 * u[:, :, 1]
    Phi_N_left = face_flux_x(nux[i_l_in, j_cells], nux[i_l_out, j_cells], -1.0)
    Phi_N_right = face_flux_x(nux[i_r_in, j_cells], nux[i_r_out, j_cells], +1.0)
    Phi_N_out = Phi_N_left + Phi_N_right
    # Inflow faces (positive INWARD): bottom j_lo (normal -y, inward +y), top j_hi (normal +y, inward -y)
    Phi_N_in1 = face_flux_y(nuy[i_cells, j_lo - 1], nuy[i_cells, j_lo], +1.0)
    Phi_N_in2 = face_flux_y(nuy[i_cells, j_hi - 1], nuy[i_cells, j_hi], -1.0)
    Phi_N_in = Phi_N_in1 + Phi_N_in2

    # Advective entropy fluxes (Maxwellian and relative separately)
    def adv_flux_out(field):
        fl = face_flux_x((nux * field)[i_l_in, j_cells], (nux * field)[i_l_out, j_cells], -1.0)
        fr = face_flux_x((nux * field)[i_r_in, j_cells], (nux * field)[i_r_out, j_cells], +1.0)
        return fl + fr

    def adv_flux_in(field):
        f1 = face_flux_y((nuy * field)[i_cells, j_lo - 1], (nuy * field)[i_cells, j_lo], +1.0)
        f2 = face_flux_y((nuy * field)[i_cells, j_hi - 1], (nuy * field)[i_cells, j_hi], -1.0)
        return f1, f2

    Phi_sM_out = adv_flux_out(sM1_t)
    Phi_srel_out = adv_flux_out(srel1_t)
    Phi_T_out = adv_flux_out(m1["T"])
    Phi_n_out_w = adv_flux_out(n1)
    Phi_s_in1, Phi_s_in2 = adv_flux_in(stot1_t)
    Phi_s_in = Phi_s_in1 + Phi_s_in2
    Phi_sM_in1, Phi_sM_in2 = adv_flux_in(sM1_t)
    Phi_T_in1, Phi_T_in2 = adv_flux_in(m1["T"])
    Phi_n_in1_w, Phi_n_in2_w = adv_flux_in(n1)

    # Thermal kinetic entropy flux J_th (and fluid q/T part) OUTWARD through all 4 faces
    Jth_out_x = (face_flux_x(Jth[i_l_in, j_cells, 0], Jth[i_l_out, j_cells, 0], -1.0)
                 + face_flux_x(Jth[i_r_in, j_cells, 0], Jth[i_r_out, j_cells, 0], +1.0))
    Jth_out_y = (face_flux_y(Jth[i_cells, j_lo - 1, 1], Jth[i_cells, j_lo, 1], -1.0)
                 + face_flux_y(Jth[i_cells, j_hi - 1, 1], Jth[i_cells, j_hi, 1], +1.0))
    Phi_Jth = Jth_out_x + Jth_out_y

    qT_x = q[:, :, 0] / T
    qT_y = q[:, :, 1] / T
    Phi_qT = (face_flux_x(qT_x[i_l_in, j_cells], qT_x[i_l_out, j_cells], -1.0)
              + face_flux_x(qT_x[i_r_in, j_cells], qT_x[i_r_out, j_cells], +1.0)
              + face_flux_y(qT_y[i_cells, j_lo - 1], qT_y[i_cells, j_lo], -1.0)
              + face_flux_y(qT_y[i_cells, j_hi - 1], qT_y[i_cells, j_hi], +1.0))

    # Storage inside control volume (gauge-invariant with reference s_in_avg)
    sub = np.ix_(i_cells, j_cells)
    dN_dt = float(np.sum(n2[sub] - n0[sub]) * dV_m / (2.0 * dt_fd))
    dStot_cv_dt = float(np.sum(n2[sub] * stot2_t[sub] - n0[sub] * stot0_t[sub]) * dV_m / (2.0 * dt_fd))

    # Per-outgoing-particle budget (only well-defined when Phi_N_out > 0.05)
    s_in_avg = Phi_s_in / Phi_N_in if abs(Phi_N_in) > 1e-6 else 0.0
    if Phi_N_out > 0.05:
        neg_srel_out = -(Phi_srel_out / Phi_N_out)
        dsM_meas = (Phi_sM_out / Phi_N_out) - s_in_avg
        dSigma_flux = Phi_Jth / Phi_N_out
        dSigma_flux_qT = Phi_qT / Phi_N_out
        dSigma_unsteady = (dStot_cv_dt - s_in_avg * dN_dt) / Phi_N_out
        # Exact identity: neg_srel_out = dsM_meas + dSigma_flux + dSigma_unsteady - dSigma_cg
        # => dSigma_cg = dsM_meas + dSigma_flux + dSigma_unsteady - neg_srel_out
        dSigma_cg = dsM_meas + dSigma_flux + dSigma_unsteady - neg_srel_out
        T_out_meas = Phi_T_out / Phi_N_out
        n_out_meas = Phi_n_out_w / Phi_N_out
    else:
        neg_srel_out = dsM_meas = dSigma_flux = dSigma_flux_qT = dSigma_unsteady = dSigma_cg = 0.0
        T_out_meas = n_out_meas = 0.0

    eta1_meas = Phi_N_in1 / Phi_N_in if abs(Phi_N_in) > 1e-6 else 0.5
    T_in1_meas = Phi_T_in1 / Phi_N_in1 if abs(Phi_N_in1) > 1e-6 else 0.0
    T_in2_meas = Phi_T_in2 / Phi_N_in2 if abs(Phi_N_in2) > 1e-6 else 0.0
    n_in1_meas = Phi_n_in1_w / Phi_N_in1 if abs(Phi_N_in1) > 1e-6 else 0.0
    n_in2_meas = Phi_n_in2_w / Phi_N_in2 if abs(Phi_N_in2) > 1e-6 else 0.0

    eq7 = {
        "Phi_N_out": Phi_N_out, "Phi_N_in1": Phi_N_in1, "Phi_N_in2": Phi_N_in2,
        "dN_dt": dN_dt,
        "Phi_sM_out": Phi_sM_out, "Phi_srel_out": Phi_srel_out, "Phi_s_in": Phi_s_in,
        "Phi_sM_in1": Phi_sM_in1, "Phi_sM_in2": Phi_sM_in2,
        "Phi_Jth": Phi_Jth, "Phi_qT": Phi_qT,
        "dStot_cv_dt": dStot_cv_dt,
        "neg_srel_out": neg_srel_out, "dsM_meas": dsM_meas,
        "dSigma_flux": dSigma_flux, "dSigma_flux_qT": dSigma_flux_qT,
        "dSigma_unsteady": dSigma_unsteady, "dSigma_cg": dSigma_cg,
        "eta1_meas": eta1_meas, "T_out_meas": T_out_meas, "n_out_meas": n_out_meas,
        "T_in1_meas": T_in1_meas, "T_in2_meas": T_in2_meas,
        "n_in1_meas": n_in1_meas, "n_in2_meas": n_in2_meas,
    }

    return {
        "dE_rel": dE_rel, "dE_gauss": dE_gauss, "dE_int": dE_int,
        "Pi_D": Pi_D, "p_dil": p_dil, "neg_div_q": -div_q,
        "thm2_rhs": thm2_rhs,
        "eq6": eq6, "eq7": eq7,
    }


def _region_masks(mx, my, Lx, Ly, xX, yX):
    """Geometry-fixed measurement boxes centered on instantaneous X-line (xX, yX)."""
    dx_m = Lx / mx
    dy_m = Ly / my
    xc = (np.arange(mx) + 0.5) * dx_m
    yc = (np.arange(my) + 0.5) * dy_m
    adx = np.abs(((xc[:, None] - xX + 0.5 * Lx) % Lx) - 0.5 * Lx)
    dy_s = yc[None, :] - yX
    ady = np.abs(dy_s)

    edr = (adx <= 1.5) & (ady <= 0.5)
    idr = (adx <= 3.0) & (ady <= 1.5) & (~edr)
    exh = (adx >= 2.0) & (adx <= 5.5) & (ady <= 1.0)
    up = (adx <= 4.0) & (ady >= 2.5) & (ady <= 3.5)
    # Asymmetric side-1 (y < yX) and side-2 (y > yX) inflow/separatrix shells
    s1 = (adx <= 3.0) & (dy_s < 0.0) & (dy_s >= -1.5)
    s2 = (adx <= 3.0) & (dy_s > 0.0) & (dy_s <= 1.5)
    return {"EDR": edr, "IDR": idr, "Exh": exh, "Up": up, "Side1": s1, "Side2": s2}


def summarize_regions(md, rates, masks):
    """Density-weighted regional averages of entropy decomposition and rate diagnostics."""
    out = {}
    for name, mask in masks.items():
        if not np.any(mask):
            out[name] = {}
            continue
        nw = md["n"][mask]
        ns = float(np.sum(nw)) + 1e-30
        def wmean(arr):
            return float(np.sum(nw * arr[mask]) / ns)
        dE_r = rates["dE_rel"][mask]
        dE_g = rates["dE_gauss"][mask]
        dE_i = rates["dE_int"][mask]
        out[name] = {
            "n": float(np.mean(nw)),
            "T": wmean(md["T"]),
            "s_rel": wmean(md["s_rel"]),
            "s_aniso": wmean(md["s_aniso"]),
            "s_agyro": wmean(md["s_agyro"]),
            "s_ho": wmean(md["s_ho"]),
            "s_gauss": wmean(md["s_gauss"]),
            "dE_rel_mean": wmean(rates["dE_rel"]),
            "dE_rel_abs": float(np.sum(nw * np.abs(dE_r)) / ns),
            "dE_gauss_mean": wmean(rates["dE_gauss"]),
            "dE_gauss_abs": float(np.sum(nw * np.abs(dE_g)) / ns),
            "dE_int_mean": wmean(rates["dE_int"]),
            "dE_int_abs": float(np.sum(nw * np.abs(dE_i)) / ns),
            "PiD_mean": float(np.mean(rates["Pi_D"][mask])),
            "p_dil_mean": float(np.mean(rates["p_dil"][mask])),
            "neg_div_q_mean": float(np.mean(rates["neg_div_q"][mask])),
        }
    return out


# =============================================================================
# MAIN PRODUCTION SIMULATION DRIVER
# =============================================================================

def run_simulation(config, out_path=None, verbose=True):
    """Run one complete 2D3V EM-PIC simulation from config dict and save full JSON output."""
    t_wall0 = time.time()
    name = config["name"]
    beta_i1 = float(config["beta_i1"])
    beta_e1 = float(config["beta_e1"])
    Bg = float(config.get("Bg", 0.0))
    B2 = float(config.get("B2", 1.0))
    n2 = float(config.get("n2", 1.0))
    nx = int(config.get("nx", 128))
    ny = int(config.get("ny", 64))
    Lx = float(config.get("Lx", 16.0))
    Ly = float(config.get("Ly", 8.0))
    w0 = float(config.get("w0", 0.5))
    n_cs = float(config.get("n_cs", 1.0))
    mass_ratio = float(config.get("mass_ratio", 16.0))
    c = float(config.get("c", 10.0))
    ppc_bg = int(config.get("ppc_bg", 128))
    dt = float(config.get("dt", 0.006))
    t_end = float(config.get("t_end", 32.0))
    diag_dt = float(config.get("diag_dt", 1.0))
    fd_dt = float(config.get("fd_dt", 0.24))
    mx = int(config.get("mx", 32))
    my = int(config.get("my", 16))
    smooth_passes = int(config.get("smooth_passes", 2))
    perturb_amp = float(config.get("perturb_amp", 0.10))
    seed = int(config.get("seed", 20262654))

    dx = Lx / nx
    dy = Ly / ny
    dx_m = Lx / mx
    dy_m = Ly / my
    yc = 0.5 * Ly
    B1, n1 = 1.0, 1.0
    T_i1 = 0.5 * beta_i1
    T_e1 = 0.5 * beta_e1
    P1 = T_i1 + T_e1
    P2 = P1 + 0.5 * (B1 * B1 - B2 * B2)
    if P2 <= 0.0:
        raise ValueError(f"{name}: P2={P2} <= 0; pressure balance violated!")
    f_i = T_i1 / P1
    f_e = 1.0 - f_i
    B_bar = 0.5 * (B1 + B2)
    dB = 0.5 * (B2 - B1)
    B_eff = 2.0 * B1 * B2 / (B1 + B2)
    n_out_CS = (n1 * B2 + n2 * B1) / (B1 + B2)
    VA_asym = math.sqrt(B1 * B2 / n_out_CS)
    c2 = c * c

    # Initialize fields on Yee grid
    Ex = np.zeros((nx, ny + 1), dtype=np.float64)
    Ey = np.zeros((nx, ny), dtype=np.float64)
    Ez = np.zeros((nx, ny + 1), dtype=np.float64)
    yh = (np.arange(ny) + 0.5) * dy
    Bx = np.broadcast_to((dB + B_bar * np.tanh((yh - yc) / w0))[None, :], (nx, ny)).copy()
    By = np.zeros((nx, ny + 1), dtype=np.float64)
    Bz = np.full((nx, ny), Bg, dtype=np.float64)

    # Divergence-free GEM X-point perturbation: max|dBy| = perturb_amp * B_bar
    kx = 2.0 * math.pi / Lx
    ky = math.pi / Ly
    psi0 = perturb_amp * B_bar / kx
    xn = np.arange(nx) * dx
    yn = np.arange(ny + 1) * dy
    Az_p = psi0 * np.cos(kx * (xn[:, None] - 0.5 * Lx)) * np.sin(ky * yn[None, :])
    Bx += (Az_p[:, 1:] - Az_p[:, :-1]) / dy
    By -= (np.roll(Az_p, -1, axis=0) - Az_p) / dx

    # Unified pressure-balanced density & pressure profiles
    def n_prof(y):
        th = np.tanh((y - yc) / w0)
        return 0.5 * (n1 + n2) + 0.5 * (n2 - n1) * th + n_cs * (1.0 - th * th)

    def P_prof(y):
        th = np.tanh((y - yc) / w0)
        return 0.5 * (P1 + P2) + 0.5 * (P2 - P1) * th + 0.5 * B_bar * B_bar * (1.0 - th * th)

    yq = np.linspace(0.0, Ly, 4001)
    n_mean = float(np.trapezoid(n_prof(yq), yq) / Ly)
    Np = int(round(ppc_bg * nx * ny * n_mean))
    w = n_mean * Lx * Ly / Np

    rng = np.random.default_rng(seed)
    cdf = np.cumsum(0.5 * (n_prof(yq[:-1]) + n_prof(yq[1:])) * (yq[1] - yq[0]))
    cdf = np.concatenate(([0.0], cdf / cdf[-1]))
    uy = (np.arange(Np) + rng.random(Np)) / Np
    rng.shuffle(uy)
    y0 = np.clip(np.interp(uy, cdf, yq), 1e-5 * dy, Ly - 1e-5 * dy)
    x0 = rng.uniform(0.0, Lx, Np)

    nv = n_prof(y0)
    Pv = P_prof(y0)
    Jz0 = -(B_bar / w0) * (1.0 - np.tanh((y0 - yc) / w0) ** 2)
    mi = 1.0
    me = 1.0 / mass_ratio

    # Co-located ion-electron pairs => rho(0) = 0 identically, E(0) = 0 identically!
    xi = x0.copy(); yi = y0.copy()
    xe = x0.copy(); ye = y0.copy()
    vti = np.sqrt(f_i * Pv / (nv * mi))
    vte = np.sqrt(f_e * Pv / (nv * me))
    vxi = rng.standard_normal(Np) * vti
    vyi = rng.standard_normal(Np) * vti
    vzi = rng.standard_normal(Np) * vti + f_i * Jz0 / nv
    vxe = rng.standard_normal(Np) * vte
    vye = rng.standard_normal(Np) * vte
    vze = rng.standard_normal(Np) * vte - f_e * Jz0 / nv

    Jx = np.zeros((nx, ny + 1), dtype=np.float64)
    Jy = np.zeros((nx, ny), dtype=np.float64)
    Jz = np.zeros((nx, ny + 1), dtype=np.float64)

    def total_energy():
        dV = dx * dy
        ub = 0.5 * dV * (np.sum(Bx * Bx) + np.sum(By[:, 1:-1] ** 2) + np.sum(Bz * Bz))
        ue = 0.5 / c2 * dV * (np.sum(Ex[:, 1:-1] ** 2) + np.sum(Ey * Ey) + np.sum(Ez[:, 1:-1] ** 2))
        uki = 0.5 * mi * w * float(np.sum(vxi * vxi + vyi * vyi + vzi * vzi))
        uke = 0.5 * me * w * float(np.sum(vxe * vxe + vye * vye + vze * vze))
        return ub + ue + uki + uke, ub, ue, uki, uke

    def flux_and_xline():
        Az = np.zeros((nx, ny + 1), dtype=np.float64)
        Az[:, 1:] = np.cumsum(Bx * dy, axis=1)
        # Neutral line y_nl(x): minimum of Az along y (since Bx changes from -B1 to +B2)
        sub = Az[:, 2:-2]
        an = np.min(sub, axis=1)
        ixX = int(np.argmax(an))
        iyX = int(np.argmin(sub[ixX])) + 2
        psi = float(np.max(an) - np.min(an))
        return psi, ixX * dx, iyX * dy

    def field_errors():
        divB = float(np.max(np.abs((np.roll(Bx, -1, axis=0) - Bx) / dx + (By[:, 1:] - By[:, :-1]) / dy)))
        rho = np.zeros((nx, ny + 1), dtype=np.float64)
        deposit_rho_nodes(xi, yi, +w, dx, dy, nx, ny, rho)
        deposit_rho_nodes(xe, ye, -w, dx, dy, nx, ny, rho)
        rho_s = smooth_rho_binomial(rho, smooth_passes)
        divE = (Ex[:, 1:-1] - np.roll(Ex[:, 1:-1], 1, axis=0)) / dx + (Ey[:, 1:] - Ey[:, :-1]) / dy
        gauss = float(np.max(np.abs(divE - c2 * rho_s[:, 1:-1])))
        return divB, gauss

    U0, ub0, ue0, uki0, uke0 = total_energy()
    psi_init, xX0, yX0 = flux_and_xline()

    # Schedule diagnostic triplet steps (align diag_every = 2*fd_steps when diag_dt ~= 2*fd_dt
    # so adjacent triplets share boundary snapshots cleanly)
    n_steps = int(round(t_end / dt))
    fd_steps = max(4, int(round(fd_dt / dt)))
    dt_fd_actual = fd_steps * dt
    if abs(diag_dt - 2.0 * fd_dt) < 0.05 * diag_dt:
        diag_every = 2 * fd_steps
    else:
        diag_every = max(1, int(round(diag_dt / dt)))

    # Triplet centers: t = diag_dt, 2*diag_dt, ... up to t_end - dt_fd_actual
    centers = []
    sc = diag_every
    while sc + fd_steps <= n_steps:
        centers.append(sc)
        sc += diag_every
    needed_steps = set()
    for c_step in centers:
        needed_steps.add(c_step - fd_steps)
        needed_steps.add(c_step)
        needed_steps.add(c_step + fd_steps)

    # Also evaluate t=0 baseline noise floor
    me_0 = eval_macro_diagnostics(xe, ye, vxe, vye, vze, me, w, Bx, By, Bz, Lx, Ly, mx=mx, my=my)
    mi_0 = eval_macro_diagnostics(xi, yi, vxi, vyi, vzi, mi, w, Bx, By, Bz, Lx, Ly, mx=mx, my=my)
    t0_floor = {
        "e_s_rel_mean": float(np.mean(me_0["s_rel"])),
        "e_s_rel_std": float(np.std(me_0["s_rel"])),
        "e_s_gauss_mean": float(np.mean(me_0["s_gauss"])),
        "e_s_ho_mean": float(np.mean(me_0["s_ho"])),
        "i_s_rel_mean": float(np.mean(mi_0["s_rel"])),
        "i_s_rel_std": float(np.std(mi_0["s_rel"])),
        "i_s_gauss_mean": float(np.mean(mi_0["s_gauss"])),
        "i_s_ho_mean": float(np.mean(mi_0["s_ho"])),
    }

    # Fine-grained flux time series every ~0.2 Omega_ci^-1 for accurate R(t), t0, t_peak
    flux_every = max(1, int(round(0.2 / dt)))
    flux_ts = [{"t": 0.0, "psi": psi_init, "dpsi": 0.0, "xX": xX0, "yX": yX0, "U": U0}]

    # Buffer for triplet snapshots
    snap_buf_e = {}
    snap_buf_i = {}
    snap_meta = {}
    diag_records = []

    # Accumulators for Theorem 2 correlation (full interior AND reconnection layer)
    thm2_i_lhs_all = []
    thm2_i_rhs_all = []
    thm2_e_lhs_all = []
    thm2_e_rhs_all = []
    thm2_i_lhs_lay = []
    thm2_i_rhs_lay = []
    thm2_e_lhs_lay = []
    thm2_e_rhs_lay = []
    thm2_times = []

    max_divB = 0.0
    max_gauss = 0.0

    for step in range(1, n_steps + 1):
        advance_B_half(Bx, By, Bz, Ex, Ey, Ez, dx, dy, 0.5 * dt)

        Jx.fill(0.0); Jy.fill(0.0); Jz.fill(0.0)
        push_and_deposit_species(xi, yi, vxi, vyi, vzi, +1.0, mi, w,
                                 Ex, Ey, Ez, Bx, By, Bz, Jx, Jy, Jz,
                                 dx, dy, dt, Lx, Ly, nx, ny)
        push_and_deposit_species(xe, ye, vxe, vye, vze, -1.0, me, w,
                                 Ex, Ey, Ez, Bx, By, Bz, Jx, Jy, Jz,
                                 dx, dy, dt, Lx, Ly, nx, ny)
        smooth_j_binomial(Jx, Jy, Jz, smooth_passes)

        advance_B_half(Bx, By, Bz, Ex, Ey, Ez, dx, dy, 0.5 * dt)
        advance_E_full(Ex, Ey, Ez, Bx, By, Bz, Jx, Jy, Jz, dx, dy, dt, c2)

        t_now = step * dt
        if step % flux_every == 0 or step == n_steps:
            psi_now, xX_now, yX_now = flux_and_xline()
            U_now, _, _, _, _ = total_energy()
            flux_ts.append({
                "t": t_now, "psi": psi_now, "dpsi": psi_now - psi_init,
                "xX": xX_now, "yX": yX_now, "U": U_now,
            })

        if step in needed_steps:
            snap_buf_e[step] = eval_macro_diagnostics(xe, ye, vxe, vye, vze, me, w, Bx, By, Bz, Lx, Ly, mx=mx, my=my)
            snap_buf_i[step] = eval_macro_diagnostics(xi, yi, vxi, vyi, vzi, mi, w, Bx, By, Bz, Lx, Ly, mx=mx, my=my)
            psi_s, xXs, yXs = flux_and_xline()
            snap_meta[step] = (t_now, psi_s - psi_init, xXs, yXs)

        # Process any completed triplet whose right endpoint is step
        c_done = step - fd_steps
        if c_done in centers and (c_done - fd_steps) in snap_buf_e and c_done in snap_buf_e and step in snap_buf_e:
            tc, dpsi_c, xXc, yXc = snap_meta[c_done]
            masks = _region_masks(mx, my, Lx, Ly, xXc, yXc)
            rates_e = compute_triplet_rates_and_budgets(
                snap_buf_e[c_done - fd_steps], snap_buf_e[c_done], snap_buf_e[step],
                dt_fd_actual, dx_m, dy_m, xXc, yXc, Lx, Ly
            )
            rates_i = compute_triplet_rates_and_budgets(
                snap_buf_i[c_done - fd_steps], snap_buf_i[c_done], snap_buf_i[step],
                dt_fd_actual, dx_m, dy_m, xXc, yXc, Lx, Ly
            )
            divB_now, gauss_now = field_errors()
            max_divB = max(max_divB, divB_now)
            max_gauss = max(max_gauss, gauss_now)

            # Collect interior cells (away from y walls) and active reconnection layer for Theorem 2
            sl = (slice(None), slice(2, my - 2))
            lay_m = masks["EDR"] | masks["IDR"] | masks["Exh"]
            thm2_times.append(tc)
            thm2_i_lhs_all.append(rates_i["dE_gauss"][sl].ravel())
            thm2_i_rhs_all.append(rates_i["thm2_rhs"][sl].ravel())
            thm2_e_lhs_all.append(rates_e["dE_gauss"][sl].ravel())
            thm2_e_rhs_all.append(rates_e["thm2_rhs"][sl].ravel())
            thm2_i_lhs_lay.append(rates_i["dE_gauss"][lay_m].ravel())
            thm2_i_rhs_lay.append(rates_i["thm2_rhs"][lay_m].ravel())
            thm2_e_lhs_lay.append(rates_e["dE_gauss"][lay_m].ravel())
            thm2_e_rhs_lay.append(rates_e["thm2_rhs"][lay_m].ravel())

            diag_records.append({
                "t": tc, "dpsi": dpsi_c, "xX": xXc, "yX": yXc,
                "e": summarize_regions(snap_buf_e[c_done], rates_e, masks),
                "i": summarize_regions(snap_buf_i[c_done], rates_i, masks),
                "eq6_e": rates_e["eq6"], "eq6_i": rates_i["eq6"],
                "eq7_e": rates_e["eq7"], "eq7_i": rates_i["eq7"],
            })

            # Free snapshots no longer needed by future triplets
            old = c_done - fd_steps
            still_needed = any(old in (cc - fd_steps, cc, cc + fd_steps) for cc in centers if cc > c_done)
            if not still_needed:
                snap_buf_e.pop(old, None)
                snap_buf_i.pop(old, None)
                snap_meta.pop(old, None)

    U_end, ub1, ue1, uki1, uke1 = total_energy()
    divB_end, gauss_end = field_errors()
    max_divB = max(max_divB, divB_end)
    max_gauss = max(max_gauss, gauss_end)
    dU_pct = (U_end - U0) / U0 * 100.0

    # Compute normalized reconnection rate R(t) = (B_eff * V_{A,asym})^{-1} dpsi/dt
    # using a uniform-grid Savitzky-Golay derivative (excluding irregular final sub-step).
    ts_arr = np.array([r["t"] for r in flux_ts], dtype=float)
    dpsi_arr = np.array([r["dpsi"] for r in flux_ts], dtype=float)
    dt_med = float(np.median(np.diff(ts_arr))) if len(ts_arr) > 1 else dt
    use_n = len(ts_arr) - 1 if (len(ts_arr) > 3 and (ts_arr[-1] - ts_arr[-2]) < 0.5 * dt_med) else len(ts_arr)
    ts_u = ts_arr[:use_n]
    dpsi_u = dpsi_arr[:use_n]
    win = 11 if use_n >= 11 else (use_n if use_n % 2 == 1 else max(3, use_n - 1))
    if use_n >= 5:
        dpsi_s = savgol_filter(dpsi_u, window_length=win, polyorder=2)
        dpsi_dt_s = savgol_filter(dpsi_u, window_length=win, polyorder=2, deriv=1, delta=dt_med)
    else:
        dpsi_s = dpsi_u
        dpsi_dt_s = np.gradient(dpsi_u, ts_u) if use_n > 1 else np.zeros_like(dpsi_u)
    R_u = dpsi_dt_s / (B_eff * VA_asym)
    for k_i, r in enumerate(flux_ts):
        r["R"] = float(R_u[min(k_i, use_n - 1)])

    # Fixed onset criterion: dpsi_s(t0) = 0.08 * B_bar * d_{i1}
    onset_thresh = 0.08 * B_bar
    idx_on = np.where(dpsi_s >= onset_thresh)[0]
    t0_onset = float(ts_u[idx_on[0]]) if len(idx_on) > 0 else float(ts_u[0])
    # Peak reconnection rate time t_peak >= t0_onset (excluding final 1.0 Omega_ci^-1 edge)
    mask_after = (ts_u >= t0_onset) & (ts_u <= ts_u[-1] - 1.0)
    if not np.any(mask_after):
        mask_after = ts_u >= t0_onset
    idx_pk = int(np.argmax(np.where(mask_after, R_u, -1e9)))
    t_peak = float(ts_u[idx_pk])
    R_peak = float(R_u[idx_pk])

    # Theorem 2 Pearson correlations across active snapshots (t >= t0_onset)
    def pearson(a_list, b_list, times, tmin):
        sel_a = [x for x, tt in zip(a_list, times) if tt >= tmin]
        sel_b = [x for x, tt in zip(b_list, times) if tt >= tmin]
        if not sel_a:
            sel_a, sel_b = a_list, b_list
        if not sel_a:
            return 0.0
        a = np.concatenate(sel_a); b = np.concatenate(sel_b)
        if np.std(a) < 1e-15 or np.std(b) < 1e-15:
            return 0.0
        return float(np.corrcoef(a, b)[0, 1])

    thm2_r_i = pearson(thm2_i_lhs_all, thm2_i_rhs_all, thm2_times, t0_onset)
    thm2_r_e = pearson(thm2_e_lhs_all, thm2_e_rhs_all, thm2_times, t0_onset)
    thm2_r_i_lay = pearson(thm2_i_lhs_lay, thm2_i_rhs_lay, thm2_times, t0_onset)
    thm2_r_e_lay = pearson(thm2_e_lhs_lay, thm2_e_rhs_lay, thm2_times, t0_onset)

    # Global Liouville conservation across active phase
    if diag_records:
        Si_tot0 = diag_records[0]["eq6_i"]["Stot"]
        Se_tot0 = diag_records[0]["eq6_e"]["Stot"]
        Si_drift = max(abs(r["eq6_i"]["Stot"] - Si_tot0) for r in diag_records) / (n_mean * Lx * Ly)
        Se_drift = max(abs(r["eq6_e"]["Stot"] - Se_tot0) for r in diag_records) / (n_mean * Lx * Ly)
    else:
        Si_drift = Se_drift = 0.0

    elapsed = time.time() - t_wall0
    result = {
        "config": {
            "name": name, "beta_i1": beta_i1, "beta_e1": beta_e1, "Bg": Bg,
            "B2": B2, "n2": n2, "nx": nx, "ny": ny, "Lx": Lx, "Ly": Ly,
            "w0": w0, "n_cs": n_cs, "mass_ratio": mass_ratio, "c": c,
            "ppc_bg": ppc_bg, "Np_per_species": Np, "w": w, "dt": dt,
            "t_end": t_end, "diag_dt": diag_dt, "fd_dt": dt_fd_actual,
            "mx": mx, "my": my, "smooth_passes": smooth_passes,
            "perturb_amp": perturb_amp, "seed": seed,
            "B_bar": B_bar, "B_eff": B_eff, "VA_asym": VA_asym, "P1": P1, "P2": P2,
        },
        "summary": {
            "elapsed_s": elapsed,
            "t0": t0_onset, "t_peak": t_peak, "R_peak": R_peak,
            "dpsi_end": float(dpsi_arr[-1]),
            "U0": U0, "U_end": U_end, "dU_pct": dU_pct,
            "max_divB": max_divB, "max_gauss": max_gauss,
            "thm2_pearson_i": thm2_r_i, "thm2_pearson_e": thm2_r_e,
            "thm2_pearson_i_layer": thm2_r_i_lay, "thm2_pearson_e_layer": thm2_r_e_lay,
            "liouville_drift_i_per_particle": Si_drift,
            "liouville_drift_e_per_particle": Se_drift,
            "t0_noise_floor": t0_floor,
        },
        "flux_ts": flux_ts,
        "diagnostics": diag_records,
    }

    if out_path is not None:
        os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
        with open(out_path, "w") as f:
            json.dump(result, f, indent=1)

    if verbose:
        print(f"[{name:14s}] {elapsed:5.1f}s | Np={Np:7d} | t0={t0_onset:4.1f} tpk={t_peak:4.1f} "
              f"Rpk={R_peak:.3f} | dU={dU_pct:+.2f}% divB={max_divB:.1e} g={max_gauss:.1e} | "
              f"thm2_r(i/e)={thm2_r_i:.3f}/{thm2_r_e:.3f}", flush=True)
    return result


if __name__ == "__main__":
    # Quick single-run smoke test when invoked directly
    test_cfg = {
        "name": "smoke_R0", "beta_i1": 0.50, "beta_e1": 0.10, "Bg": 0.0,
        "B2": 1.0, "n2": 1.0, "ppc_bg": 32, "dt": 0.006, "t_end": 6.0,
    }
    run_simulation(test_cfg, verbose=True)
