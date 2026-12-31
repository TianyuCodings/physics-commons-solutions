#!/usr/bin/env python3
"""
2D Multi-Bubble Relativistic Coupled Scalar-Fluid Solver (PC-007009)
====================================================================
2nd-order Kurganov-Tadmor relativistic hydrodynamics coupled to Klein-Gordon
scalar field with constant local wall friction (and matched prescribed-wall
Higgsless-like twin mode).

Runs with optional Numba JIT acceleration when installed, and falls back
cleanly to pure vectorized NumPy (stdlib + numpy + scipy ONLY) for standalone
reproducibility and verify.py live tests.
"""
import argparse
import json
import math
import os
import sys
import time
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bag_model import BagModel, expand_profile, shock_reflection_exact, CS

try:
    from numba import njit
    HAS_NUMBA = True
except ImportError:
    HAS_NUMBA = False
    def njit(*args, **kwargs):
        def dec(f): return f
        return dec


# ==============================================================================
# Pure-NumPy Vectorized 2D KT + KG Core
# ==============================================================================

def _minmod3_np(a, b, c):
    lo = np.minimum(a, np.minimum(b, c))
    hi = np.maximum(a, np.maximum(b, c))
    return np.maximum(0.0, lo) + np.minimum(0.0, hi)


def _prim_2d_np(tau, sx, sy):
    t = np.maximum(tau, 1e-12)
    s2 = sx * sx + sy * sy
    lim = 0.99999 * t
    mask = s2 > lim * lim
    if np.any(mask):
        sc = lim[mask] / np.sqrt(s2[mask])
        sx = sx.copy(); sy = sy.copy()
        sx[mask] *= sc; sy[mask] *= sc
        s2 = sx * sx + sy * sy
    disc = np.maximum(4.0 * t * t - 3.0 * s2, 0.0)
    p = np.maximum((-t + np.sqrt(disc)) / 3.0, 1e-18)
    inv_tp = 1.0 / (t + p)
    return p, sx * inv_tp, sy * inv_tp


def _char_max_np(vd, v2):
    omv2 = np.maximum(1.0 - v2, 1e-8)
    s = np.sqrt(np.maximum(omv2 * (3.0 - v2 - 2.0 * vd * vd), 0.0))
    inv_d = 1.0 / (3.0 - v2)
    return np.maximum(np.abs((2.0 * vd + s) * inv_d), np.abs((2.0 * vd - s) * inv_d))


def _rhs_2d_numpy(phi, pi, tau, sx, sy, dx, eta, bm, scalar_active,
                  dyn_wall, bubbles, xw_target, t_cur, R0, xx, yy, L):
    inv_dx = 1.0 / dx
    inv_2dx = 0.5 * inv_dx
    inv_dx2 = inv_dx * inv_dx

    # X-sweep (axis 0)
    tm = np.roll(tau, 1, axis=0); tp = np.roll(tau, -1, axis=0)
    sxm = np.roll(sx, 1, axis=0); sxp = np.roll(sx, -1, axis=0)
    sym = np.roll(sy, 1, axis=0); syp = np.roll(sy, -1, axis=0)
    st = _minmod3_np(1.5*(tau - tm), 0.5*(tp - tm), 1.5*(tp - tau))
    ssx = _minmod3_np(1.5*(sx - sxm), 0.5*(sxp - sxm), 1.5*(sxp - sx))
    ssy = _minmod3_np(1.5*(sy - sym), 0.5*(syp - sym), 1.5*(syp - sy))
    tL = np.where(tau + 0.5*st < 1e-16, tau, tau + 0.5*st)
    tR = np.where(tp - 0.5*np.roll(st, -1, axis=0) < 1e-16, tp, tp - 0.5*np.roll(st, -1, axis=0))
    sxL = sx + 0.5*ssx; sxR = sxp - 0.5*np.roll(ssx, -1, axis=0)
    syL = sy + 0.5*ssy; syR = syp - 0.5*np.roll(ssy, -1, axis=0)
    pL, vxL, vyL = _prim_2d_np(tL, sxL, syL)
    pR, vxR, vyR = _prim_2d_np(tR, sxR, syR)
    a = np.maximum(_char_max_np(vxL, vxL*vxL + vyL*vyL), _char_max_np(vxR, vxR*vxR + vyR*vyR))
    ft = 0.5*(sxL + sxR) - 0.5*a*(tR - tL)
    fx = 0.5*(sxL*vxL + pL + sxR*vxR + pR) - 0.5*a*(sxR - sxL)
    fy = 0.5*(syL*vxL + syR*vxR) - 0.5*a*(syR - syL)
    dtau = -(ft - np.roll(ft, 1, axis=0)) * inv_dx
    dsx = -(fx - np.roll(fx, 1, axis=0)) * inv_dx
    dsy = -(fy - np.roll(fy, 1, axis=0)) * inv_dx

    # Y-sweep (axis 1)
    tm = np.roll(tau, 1, axis=1); tp = np.roll(tau, -1, axis=1)
    sxm = np.roll(sx, 1, axis=1); sxp = np.roll(sx, -1, axis=1)
    sym = np.roll(sy, 1, axis=1); syp = np.roll(sy, -1, axis=1)
    st = _minmod3_np(1.5*(tau - tm), 0.5*(tp - tm), 1.5*(tp - tau))
    ssx = _minmod3_np(1.5*(sx - sxm), 0.5*(sxp - sxm), 1.5*(sxp - sx))
    ssy = _minmod3_np(1.5*(sy - sym), 0.5*(syp - sym), 1.5*(syp - sy))
    tL = np.where(tau + 0.5*st < 1e-16, tau, tau + 0.5*st)
    tR = np.where(tp - 0.5*np.roll(st, -1, axis=1) < 1e-16, tp, tp - 0.5*np.roll(st, -1, axis=1))
    sxL = sx + 0.5*ssx; sxR = sxp - 0.5*np.roll(ssx, -1, axis=1)
    syL = sy + 0.5*ssy; syR = syp - 0.5*np.roll(ssy, -1, axis=1)
    pL, vxL, vyL = _prim_2d_np(tL, sxL, syL)
    pR, vxR, vyR = _prim_2d_np(tR, sxR, syR)
    a = np.maximum(_char_max_np(vyL, vxL*vxL + vyL*vyL), _char_max_np(vyR, vxR*vxR + vyR*vyR))
    ft = 0.5*(syL + syR) - 0.5*a*(tR - tL)
    fx = 0.5*(sxL*vyL + sxR*vyR) - 0.5*a*(sxR - sxL)
    fy = 0.5*(syL*vyL + pL + syR*vyR + pR) - 0.5*a*(syR - syL)
    dtau -= (ft - np.roll(ft, 1, axis=1)) * inv_dx
    dsx -= (fx - np.roll(fx, 1, axis=1)) * inv_dx
    dsy -= (fy - np.roll(fy, 1, axis=1)) * inv_dx

    if scalar_active:
        dpx = (np.roll(phi, -1, axis=0) - np.roll(phi, 1, axis=0)) * inv_2dx
        dpy = (np.roll(phi, -1, axis=1) - np.roll(phi, 1, axis=1)) * inv_2dx
        lap = (np.roll(phi, -1, axis=0) + np.roll(phi, 1, axis=0)
               + np.roll(phi, -1, axis=1) + np.roll(phi, 1, axis=1) - 4.0 * phi) * inv_dx2
        p_c, vx_c, vy_c = _prim_2d_np(tau, sx, sy)
        gam = 1.0 / np.sqrt(np.maximum(1.0 - vx_c*vx_c - vy_c*vy_c, 1e-6))
        u = phi / bm.phi_b
        a_val = bm.a0 - bm.da * (3.0*u*u - 2.0*u*u*u)
        da_val = -bm.da * (6.0*u - 6.0*u*u) / bm.phi_b
        dV0_val = phi * (bm.M2 - bm.mu*phi + bm.lam*phi*phi)
        T4 = p_c / a_val
        C = eta * gam * (pi + vx_c*dpx + vy_c*dpy) - da_val * T4
        return pi, lap - dV0_val - C, dtau + C * pi, dsx - C * dpx, dsy - C * dpy
    elif not dyn_wall:
        Rw_t = R0 + xw_target * t_cur
        if Rw_t < 0.85 * L + 16.0 * bm.lw:
            s_min = np.full_like(tau, 1e9)
            nx_min = np.zeros_like(tau)
            ny_min = np.zeros_like(tau)
            for bx, by in bubbles:
                dxp = xx - bx; dxp -= L * np.round(dxp / L)
                dyp = yy - by; dyp -= L * np.round(dyp / L)
                r = np.sqrt(dxp*dxp + dyp*dyp)
                s_b = r - Rw_t
                closer = s_b < s_min
                s_min = np.where(closer, s_b, s_min)
                inv_r = 1.0 / np.maximum(r, 1e-8)
                nx_min = np.where(closer, dxp * inv_r, nx_min)
                ny_min = np.where(closer, dyp * inv_r, ny_min)
            arg = s_min / bm.lw
            mask = np.abs(arg) < 16.0
            if np.any(mask):
                dVds = 0.5 * bm.dV0 / (bm.lw * np.cosh(arg[mask])**2)
                dtau[mask] += xw_target * dVds
                dsx[mask] += dVds * nx_min[mask]
                dsy[mask] += dVds * ny_min[mask]
        return None, None, dtau, dsx, dsy
    else:
        return None, None, dtau, dsx, dsy


# ==============================================================================
# Fast Stride-1 Numba 2D KT + KG Core
# ==============================================================================

@njit(inline='always')
def _minmod3_nb(a, b, c):
    lo = min(a, min(b, c))
    hi = max(a, max(b, c))
    return max(0.0, lo) + min(0.0, hi)


@njit(inline='always')
def _char_max_nb(vd, v2):
    omv2 = max(1.0 - v2, 1e-8)
    s = math.sqrt(max(omv2 * (3.0 - v2 - 2.0 * vd * vd), 0.0))
    inv_d = 1.0 / (3.0 - v2)
    return max(abs((2.0 * vd + s) * inv_d), abs((2.0 * vd - s) * inv_d))


@njit(fastmath=True)
def _prim_all_2d_nb(tau, sx, sy, p, vx, vy):
    N = tau.shape[0]
    for i in range(N):
        for j in range(N):
            t = max(tau[i, j], 1e-12)
            sxc = sx[i, j]; syc = sy[i, j]
            s2 = sxc*sxc + syc*syc
            lim = 0.99999 * t
            if s2 > lim * lim:
                sc = lim / math.sqrt(s2)
                sxc *= sc; syc *= sc
                s2 = lim * lim
            disc = max(4.0*t*t - 3.0*s2, 0.0)
            pc = max((-t + math.sqrt(disc)) / 3.0, 1e-18)
            inv_tp = 1.0 / (t + pc)
            p[i, j] = pc; vx[i, j] = sxc * inv_tp; vy[i, j] = syc * inv_tp


@njit(fastmath=True)
def _rhs_2d_numba(phi, pi, tau, sx, sy, p, vx, vy,
                  dphi, dpi, dtau, dsx, dsy,
                  dx, eta, phi_b, M2, mu, lam, a0, da, dV0, lw,
                  scalar_active, dyn_wall, bx_arr, by_arr, xw_target, t_cur, R0, L):
    N = tau.shape[0]
    inv_dx = 1.0 / dx
    inv_2dx = 0.5 * inv_dx
    inv_dx2 = inv_dx * inv_dx

    _prim_all_2d_nb(tau, sx, sy, p, vx, vy)

    # Sweep Y (contiguous j)
    sp = np.empty(N, dtype=np.float64)
    svx = np.empty(N, dtype=np.float64)
    svy = np.empty(N, dtype=np.float64)
    ft = np.empty(N, dtype=np.float64)
    fx = np.empty(N, dtype=np.float64)
    fy = np.empty(N, dtype=np.float64)

    for i in range(N):
        for j in range(1, N - 1):
            sp[j] = _minmod3_nb(1.5*(p[i,j]-p[i,j-1]), 0.5*(p[i,j+1]-p[i,j-1]), 1.5*(p[i,j+1]-p[i,j]))
            svx[j] = _minmod3_nb(1.5*(vx[i,j]-vx[i,j-1]), 0.5*(vx[i,j+1]-vx[i,j-1]), 1.5*(vx[i,j+1]-vx[i,j]))
            svy[j] = _minmod3_nb(1.5*(vy[i,j]-vy[i,j-1]), 0.5*(vy[i,j+1]-vy[i,j-1]), 1.5*(vy[i,j+1]-vy[i,j]))
        for j in (0, N - 1):
            jm = N - 1 if j == 0 else j - 1
            jp = 1 if j == 0 else 0
            sp[j] = _minmod3_nb(1.5*(p[i,j]-p[i,jm]), 0.5*(p[i,jp]-p[i,jm]), 1.5*(p[i,jp]-p[i,j]))
            svx[j] = _minmod3_nb(1.5*(vx[i,j]-vx[i,jm]), 0.5*(vx[i,jp]-vx[i,jm]), 1.5*(vx[i,jp]-vx[i,j]))
            svy[j] = _minmod3_nb(1.5*(vy[i,j]-vy[i,jm]), 0.5*(vy[i,jp]-vy[i,jm]), 1.5*(vy[i,jp]-vy[i,j]))
        for j in range(N):
            jp = j + 1 if j < N - 1 else 0
            pL = max(p[i,j] + 0.5*sp[j], 1e-18); pR = max(p[i,jp] - 0.5*sp[jp], 1e-18)
            vxL = vx[i,j] + 0.5*svx[j]; vxR = vx[i,jp] - 0.5*svx[jp]
            vyL = vy[i,j] + 0.5*svy[j]; vyR = vy[i,jp] - 0.5*svy[jp]
            v2L = vxL*vxL + vyL*vyL
            if v2L > 0.99998:
                sc = math.sqrt(0.99998 / v2L); vxL *= sc; vyL *= sc; v2L = 0.99998
            v2R = vxR*vxR + vyR*vyR
            if v2R > 0.99998:
                sc = math.sqrt(0.99998 / v2R); vxR *= sc; vyR *= sc; v2R = 0.99998
            w4L = 4.0*pL/(1.0 - v2L); w4R = 4.0*pR/(1.0 - v2R)
            tL = w4L - pL; tR = w4R - pR
            sxL = w4L*vxL; sxR = w4R*vxR; syL = w4L*vyL; syR = w4R*vyR
            a = max(_char_max_nb(vyL, v2L), _char_max_nb(vyR, v2R))
            ft[j] = 0.5*(syL + syR) - 0.5*a*(tR - tL)
            fx[j] = 0.5*(sxL*vyL + sxR*vyR) - 0.5*a*(sxR - sxL)
            fy[j] = 0.5*(syL*vyL + pL + syR*vyR + pR) - 0.5*a*(syR - syL)
        dtau[i, 0] = -(ft[0] - ft[N - 1]) * inv_dx
        dsx[i, 0] = -(fx[0] - fx[N - 1]) * inv_dx
        dsy[i, 0] = -(fy[0] - fy[N - 1]) * inv_dx
        for j in range(1, N):
            dtau[i, j] = -(ft[j] - ft[j - 1]) * inv_dx
            dsx[i, j] = -(fx[j] - fx[j - 1]) * inv_dx
            dsy[i, j] = -(fy[j] - fy[j - 1]) * inv_dx

    # Sweep X (outer i, inner contiguous j!)
    sp_c = np.empty(N, dtype=np.float64); sp_p = np.empty(N, dtype=np.float64); sp_0 = np.empty(N, dtype=np.float64)
    svx_c = np.empty(N, dtype=np.float64); svx_p = np.empty(N, dtype=np.float64); svx_0 = np.empty(N, dtype=np.float64)
    svy_c = np.empty(N, dtype=np.float64); svy_p = np.empty(N, dtype=np.float64); svy_0 = np.empty(N, dtype=np.float64)
    ft_prev = np.empty(N, dtype=np.float64); ft_cur = np.empty(N, dtype=np.float64); ft_first = np.empty(N, dtype=np.float64)
    fx_prev = np.empty(N, dtype=np.float64); fx_cur = np.empty(N, dtype=np.float64); fx_first = np.empty(N, dtype=np.float64)
    fy_prev = np.empty(N, dtype=np.float64); fy_cur = np.empty(N, dtype=np.float64); fy_first = np.empty(N, dtype=np.float64)

    for j in range(N):
        sp_0[j] = _minmod3_nb(1.5*(p[0,j]-p[N-1,j]), 0.5*(p[1,j]-p[N-1,j]), 1.5*(p[1,j]-p[0,j]))
        svx_0[j] = _minmod3_nb(1.5*(vx[0,j]-vx[N-1,j]), 0.5*(vx[1,j]-vx[N-1,j]), 1.5*(vx[1,j]-vx[0,j]))
        svy_0[j] = _minmod3_nb(1.5*(vy[0,j]-vy[N-1,j]), 0.5*(vy[1,j]-vy[N-1,j]), 1.5*(vy[1,j]-vy[0,j]))
        sp_c[j] = sp_0[j]; svx_c[j] = svx_0[j]; svy_c[j] = svy_0[j]

    for i in range(N):
        ip = i + 1 if i < N - 1 else 0
        ip2 = ip + 1 if ip < N - 1 else 0
        if ip == 0:
            for j in range(N):
                sp_p[j] = sp_0[j]; svx_p[j] = svx_0[j]; svy_p[j] = svy_0[j]
        else:
            for j in range(N):
                sp_p[j] = _minmod3_nb(1.5*(p[ip,j]-p[i,j]), 0.5*(p[ip2,j]-p[i,j]), 1.5*(p[ip2,j]-p[ip,j]))
                svx_p[j] = _minmod3_nb(1.5*(vx[ip,j]-vx[i,j]), 0.5*(vx[ip2,j]-vx[i,j]), 1.5*(vx[ip2,j]-vx[ip,j]))
                svy_p[j] = _minmod3_nb(1.5*(vy[ip,j]-vy[i,j]), 0.5*(vy[ip2,j]-vy[i,j]), 1.5*(vy[ip2,j]-vy[ip,j]))
        for j in range(N):
            pL = max(p[i,j] + 0.5*sp_c[j], 1e-18); pR = max(p[ip,j] - 0.5*sp_p[j], 1e-18)
            vxL = vx[i,j] + 0.5*svx_c[j]; vxR = vx[ip,j] - 0.5*svx_p[j]
            vyL = vy[i,j] + 0.5*svy_c[j]; vyR = vy[ip,j] - 0.5*svy_p[j]
            v2L = vxL*vxL + vyL*vyL
            if v2L > 0.99998:
                sc = math.sqrt(0.99998 / v2L); vxL *= sc; vyL *= sc; v2L = 0.99998
            v2R = vxR*vxR + vyR*vyR
            if v2R > 0.99998:
                sc = math.sqrt(0.99998 / v2R); vxR *= sc; vyR *= sc; v2R = 0.99998
            w4L = 4.0*pL/(1.0 - v2L); w4R = 4.0*pR/(1.0 - v2R)
            tL = w4L - pL; tR = w4R - pR
            sxL = w4L*vxL; sxR = w4R*vxR; syL = w4L*vyL; syR = w4R*vyR
            a = max(_char_max_nb(vxL, v2L), _char_max_nb(vxR, v2R))
            ft_cur[j] = (0.5*(sxL + sxR) - 0.5*a*(tR - tL)) * inv_dx
            fx_cur[j] = (0.5*(sxL*vxL + pL + sxR*vxR + pR) - 0.5*a*(sxR - sxL)) * inv_dx
            fy_cur[j] = (0.5*(syL*vxL + syR*vxR) - 0.5*a*(syR - syL)) * inv_dx
        if i == 0:
            for j in range(N):
                ft_first[j] = ft_cur[j]; fx_first[j] = fx_cur[j]; fy_first[j] = fy_cur[j]
        else:
            for j in range(N):
                dtau[i, j] -= (ft_cur[j] - ft_prev[j])
                dsx[i, j] -= (fx_cur[j] - fx_prev[j])
                dsy[i, j] -= (fy_cur[j] - fy_prev[j])
        if i == N - 1:
            for j in range(N):
                dtau[0, j] -= (ft_first[j] - ft_cur[j])
                dsx[0, j] -= (fx_first[j] - fx_cur[j])
                dsy[0, j] -= (fy_first[j] - fy_cur[j])
        for j in range(N):
            ft_prev[j] = ft_cur[j]; fx_prev[j] = fx_cur[j]; fy_prev[j] = fy_cur[j]
            sp_c[j] = sp_p[j]; svx_c[j] = svx_p[j]; svy_c[j] = svy_p[j]

    if scalar_active:
        for i in range(N):
            im = N - 1 if i == 0 else i - 1
            ip = 0 if i == N - 1 else i + 1
            for j in range(N):
                jm = N - 1 if j == 0 else j - 1
                jp = 0 if j == N - 1 else j + 1
                ph = phi[i, j]; pv = pi[i, j]
                dpx = (phi[ip, j] - phi[im, j]) * inv_2dx
                dpy = (phi[i, jp] - phi[i, jm]) * inv_2dx
                lap = (phi[ip, j] + phi[im, j] + phi[i, jp] + phi[i, jm] - 4.0*ph) * inv_dx2
                vxc = vx[i, j]; vyc = vy[i, j]
                v2 = min(vxc*vxc + vyc*vyc, 0.999998)
                gam = 1.0 / math.sqrt(1.0 - v2)
                u = ph / phi_b
                a_val = a0 - da * (3.0*u*u - 2.0*u*u*u)
                da_val = -da * (6.0*u - 6.0*u*u) / phi_b
                dV0_val = ph * (M2 - mu*ph + lam*ph*ph)
                T4 = p[i, j] / a_val
                C = eta * gam * (pv + vxc*dpx + vyc*dpy) - da_val * T4
                dphi[i, j] = pv
                dpi[i, j] = lap - dV0_val - C
                dtau[i, j] += C * pv
                dsx[i, j] -= C * dpx
                dsy[i, j] -= C * dpy
    elif not dyn_wall:
        Rw_t = R0 + xw_target * t_cur
        nb = bx_arr.shape[0]
        if Rw_t < 0.85 * L + 16.0 * lw:
            for i in range(N):
                xc = (i + 0.5) * dx
                for j in range(N):
                    yc = (j + 0.5) * dx
                    s_min = 1e9
                    nx_m = 0.0; ny_m = 0.0
                    for b in range(nb):
                        dxp = xc - bx_arr[b]
                        if dxp > 0.5 * L: dxp -= L
                        elif dxp < -0.5 * L: dxp += L
                        dyp = yc - by_arr[b]
                        if dyp > 0.5 * L: dyp -= L
                        elif dyp < -0.5 * L: dyp += L
                        r = math.sqrt(dxp*dxp + dyp*dyp)
                        sb = r - Rw_t
                        if sb < s_min:
                            s_min = sb
                            inv_r = 1.0 / max(r, 1e-8)
                            nx_m = dxp * inv_r; ny_m = dyp * inv_r
                    arg = s_min / lw
                    if abs(arg) < 16.0:
                        ch = math.cosh(arg)
                        dVds = 0.5 * dV0 / (lw * ch * ch)
                        dtau[i, j] += xw_target * dVds
                        dsx[i, j] += dVds * nx_m
                        dsy[i, j] += dVds * ny_m


@njit(fastmath=True)
def _rk2_combine_2d(phi, pi, tau, sx, sy, phi1, pi1, tau1, sx1, sy1,
                    dphi, dpi, dtau, dsx, dsy, dt, stage, scalar_active):
    N = tau.shape[0]
    if stage == 1:
        for i in range(N):
            for j in range(N):
                t1 = max(tau[i, j] + dt * dtau[i, j], 1e-12)
                sxn = sx[i, j] + dt * dsx[i, j]; syn = sy[i, j] + dt * dsy[i, j]
                s2 = sxn*sxn + syn*syn; lim = 0.9999 * t1
                if s2 > lim * lim:
                    sc = lim / math.sqrt(s2); sxn *= sc; syn *= sc
                tau1[i, j] = t1; sx1[i, j] = sxn; sy1[i, j] = syn
                if scalar_active:
                    phi1[i, j] = phi[i, j] + dt * dphi[i, j]
                    pi1[i, j] = pi[i, j] + dt * dpi[i, j]
    else:
        for i in range(N):
            for j in range(N):
                t2 = max(0.5 * (tau[i, j] + tau1[i, j] + dt * dtau[i, j]), 1e-12)
                sxn = 0.5 * (sx[i, j] + sx1[i, j] + dt * dsx[i, j])
                syn = 0.5 * (sy[i, j] + sy1[i, j] + dt * dsy[i, j])
                s2 = sxn*sxn + syn*syn; lim = 0.9999 * t2
                if s2 > lim * lim:
                    sc = lim / math.sqrt(s2); sxn *= sc; syn *= sc
                tau[i, j] = t2; sx[i, j] = sxn; sy[i, j] = syn
                if scalar_active:
                    phi[i, j] = 0.5 * (phi[i, j] + phi1[i, j] + dt * dphi[i, j])
                    pi[i, j] = 0.5 * (pi[i, j] + pi1[i, j] + dt * dpi[i, j])


def make_bubbles_2d(L, Nb=4, seed=42):
    rng = np.random.default_rng(seed)
    if Nb == 4:
        pts = []
        cell = L / 2.0
        for ix in range(2):
            for iy in range(2):
                j = rng.uniform(-0.18 * cell, 0.18 * cell, size=2)
                pts.append((((ix + 0.5) * cell + j[0]) % L, ((iy + 0.5) * cell + j[1]) % L))
        return pts
    pts = []
    min_d = 0.45 * L / math.sqrt(Nb)
    while len(pts) < Nb:
        c = rng.uniform(0.0, L, size=2)
        ok = True
        for q in pts:
            d = np.abs(c - np.array(q)); d = np.minimum(d, L - d)
            if np.linalg.norm(d) < min_d:
                ok = False; break
        if ok:
            pts.append(tuple(c))
    return pts


def run_2d_multibubble(bm, alpha_N, eta, xw_target, N=256, dx=2.0, dt=0.4, Nb=4, seed=42,
                       dyn_wall=True, t_fin=None, diag_every=20, R0=15.0, use_numba=True):
    L = N * dx
    R_star = L / math.sqrt(Nb)
    if t_fin is None:
        t_fin = max(1600.0, 5.5 * R_star)
    nsteps = int(round(t_fin / dt))

    Tn = bm.Tn_from_alpha(alpha_N)
    tauN = 3.0 * bm.a0 * Tn**4
    eN = tauN + bm.dV0

    tau = np.full((N, N), tauN, dtype=np.float64)
    sx = np.zeros((N, N), dtype=np.float64)
    sy = np.zeros((N, N), dtype=np.float64)
    phi = np.zeros((N, N), dtype=np.float64)
    pi = np.zeros((N, N), dtype=np.float64)

    bubbles = make_bubbles_2d(L, Nb=Nb, seed=seed)
    coords = (np.arange(N, dtype=np.float64) + 0.5) * dx
    xx, yy = np.meshgrid(coords, coords, indexing='ij')
    if dyn_wall:
        for bx, by in bubbles:
            dxp = np.abs(xx - bx); dxp = np.minimum(dxp, L - dxp)
            dyp = np.abs(yy - by); dyp = np.minimum(dyp, L - dyp)
            r2 = dxp * dxp + dyp * dyp
            phi = np.maximum(phi, bm.phi_b * np.exp(-0.5 * r2 / (R0 * R0)))

    bx_arr = np.array([b[0] for b in bubbles], dtype=np.float64)
    by_arr = np.array([b[1] for b in bubbles], dtype=np.float64)

    kf = np.fft.fftfreq(N, d=dx) * 2.0 * math.pi
    KX, KY = np.meshgrid(kf, kf, indexing='ij')
    K2 = KX * KX + KY * KY
    Kn = np.sqrt(np.where(K2 > 0.0, K2, 1.0))
    kx = KX / Kn; ky = KY / Kn

    do_nb = use_numba and HAS_NUMBA
    if do_nb:
        p = np.empty_like(tau); vx = np.empty_like(tau); vy = np.empty_like(tau)
        phi1 = np.empty_like(phi); pi1 = np.empty_like(pi)
        tau1 = np.empty_like(tau); sx1 = np.empty_like(sx); sy1 = np.empty_like(sy)
        dphi = np.empty_like(phi); dpi = np.empty_like(pi)
        dtau = np.empty_like(tau); dsx = np.empty_like(sx); dsy = np.empty_like(sy)

    scalar_active = dyn_wall
    e0_init = None
    t_cmp = None
    pocket_ar_late = []
    ts = []; Ks = []; Ufs = []; v2s = []; vperp2s = []; Ets = []; fbs = []

    for step in range(nsteps + 1):
        t_cur = step * dt
        if step % diag_every == 0 or step == nsteps:
            p_c, vx_c, vy_c = _prim_2d_np(tau, sx, sy)
            v2 = np.minimum(vx_c*vx_c + vy_c*vy_c, 0.999998)
            w_c = 4.0 * p_c
            Ek = float(np.mean(w_c * v2 / (1.0 - v2)))
            Wbar = float(np.mean(w_c))
            v2_m = float(np.mean(v2))
            if scalar_active:
                dpx = (np.roll(phi, -1, axis=0) - np.roll(phi, 1, axis=0)) / (2.0 * dx)
                dpy = (np.roll(phi, -1, axis=1) - np.roll(phi, 1, axis=1)) / (2.0 * dx)
                ep = 0.5 * pi * pi + 0.5 * (dpx*dpx + dpy*dpy) + bm.V0(phi)
                Ephi = float(np.mean(ep))
                Etot = float(np.mean(tau + ep))
                fb = float(np.mean(phi >= 0.5 * bm.phi_b))
                if 0.70 <= fb <= 0.96:
                    sym_mask = phi < 0.5 * bm.phi_b
                    if np.sum(sym_mask) >= 16:
                        ang_x = 2.0 * math.pi * xx[sym_mask] / L
                        ang_y = 2.0 * math.pi * yy[sym_mask] / L
                        cx = (math.atan2(float(np.mean(np.sin(ang_x))), float(np.mean(np.cos(ang_x)))) % (2.0*math.pi)) * L / (2.0*math.pi)
                        cy = (math.atan2(float(np.mean(np.sin(ang_y))), float(np.mean(np.cos(ang_y)))) % (2.0*math.pi)) * L / (2.0*math.pi)
                        dxp = xx[sym_mask] - cx; dxp -= L * np.round(dxp / L)
                        dyp = yy[sym_mask] - cy; dyp -= L * np.round(dyp / L)
                        cov = np.cov(np.vstack([dxp, dyp]))
                        evals = np.linalg.eigvalsh(cov)
                        if evals[0] > 1e-6:
                            pocket_ar_late.append(math.sqrt(evals[1] / evals[0]))
                if fb >= 0.9999 and Ephi < 1e-4 * Etot:
                    scalar_active = False
                    phi[:] = bm.phi_b; pi[:] = 0.0
            else:
                Etot = float(np.mean(tau))
                if dyn_wall:
                    fb = 1.0
                else:
                    Rw_t = R0 + xw_target * t_cur
                    inside = np.zeros((N, N), dtype=bool)
                    for bx, by in bubbles:
                        dxp = np.abs(xx - bx); dxp = np.minimum(dxp, L - dxp)
                        dyp = np.abs(yy - by); dyp = np.minimum(dyp, L - dyp)
                        inside |= (dxp*dxp + dyp*dyp) <= Rw_t*Rw_t
                    fb = float(np.mean(inside))
            if e0_init is None:
                e0_init = Etot if dyn_wall else eN
            if t_cmp is None and fb >= 0.99:
                t_cmp = t_cur
            Vx = np.fft.fft2(vx_c); Vy = np.fft.fft2(vy_c)
            Vp = -ky * Vx + kx * Vy
            Vp[0, 0] = 0.0
            vperp2 = float(np.sum(Vp.real**2 + Vp.imag**2)) / (float(N)**4)

            ts.append(t_cur); Ks.append(Ek / e0_init); Ufs.append(math.sqrt(Ek / max(Wbar, 1e-30)))
            v2s.append(v2_m); vperp2s.append(vperp2); Ets.append(Etot); fbs.append(fb)

        if step < nsteps:
            if do_nb:
                _rhs_2d_numba(phi, pi, tau, sx, sy, p, vx, vy, dphi, dpi, dtau, dsx, dsy,
                              dx, eta, bm.phi_b, bm.M2, bm.mu, bm.lam, bm.a0, bm.da, bm.dV0, bm.lw,
                              scalar_active, dyn_wall, bx_arr, by_arr, xw_target, t_cur, R0, L)
                _rk2_combine_2d(phi, pi, tau, sx, sy, phi1, pi1, tau1, sx1, sy1,
                                dphi, dpi, dtau, dsx, dsy, dt, 1, scalar_active)
                _rhs_2d_numba(phi1, pi1, tau1, sx1, sy1, p, vx, vy, dphi, dpi, dtau, dsx, dsy,
                              dx, eta, bm.phi_b, bm.M2, bm.mu, bm.lam, bm.a0, bm.da, bm.dV0, bm.lw,
                              scalar_active, dyn_wall, bx_arr, by_arr, xw_target, t_cur + dt, R0, L)
                _rk2_combine_2d(phi, pi, tau, sx, sy, phi1, pi1, tau1, sx1, sy1,
                                dphi, dpi, dtau, dsx, dsy, dt, 2, scalar_active)
            else:
                dph, dpi_, dta, dsx_, dsy_ = _rhs_2d_numpy(
                    phi, pi, tau, sx, sy, dx, eta, bm, scalar_active, dyn_wall, bubbles, xw_target, t_cur, R0, xx, yy, L
                )
                tau1 = np.maximum(tau + dt * dta, 1e-12)
                sx1 = sx + dt * dsx_; sy1 = sy + dt * dsy_
                phi1 = phi + dt * dph if scalar_active else phi
                pi1 = pi + dt * dpi_ if scalar_active else pi
                dph2, dpi2, dta2, dsx2, dsy2 = _rhs_2d_numpy(
                    phi1, pi1, tau1, sx1, sy1, dx, eta, bm, scalar_active, dyn_wall, bubbles, xw_target, t_cur + dt, R0, xx, yy, L
                )
                tau = np.maximum(0.5 * (tau + tau1 + dt * dta2), 1e-12)
                sx = 0.5 * (sx + sx1 + dt * dsx2); sy = 0.5 * (sy + sy1 + dt * dsy2)
                if scalar_active:
                    phi = 0.5 * (phi + phi1 + dt * dph2); pi = 0.5 * (pi + pi1 + dt * dpi2)

    ts = np.array(ts); Ks = np.array(Ks); Ufs = np.array(Ufs)
    v2s = np.array(v2s); vperp2s = np.array(vperp2s); Ets = np.array(Ets)
    dE_rel = float(np.max(np.abs(Ets - Ets[0])) / Ets[0]) if dyn_wall else float(abs(Ets[-1] - eN) / eN)
    if t_cmp is None:
        t_cmp = t_fin
    win = ts >= (t_fin - 2.0 * R_star)
    K_ac = float(np.mean(Ks[win]))
    K_rms = float(np.sqrt(np.mean(Ks[win]**2)))
    vperp_ratio = float(np.max(vperp2s) / max(np.max(v2s), 1e-30))
    ar_med = float(np.median(pocket_ar_late)) if len(pocket_ar_late) > 0 else 1.0
    return dict(
        alpha_N=alpha_N, xi_w=xw_target, eta=eta,
        N=N, dx=dx, dt=dt, L=L, Nb=Nb, R_star=R_star, R_star_over_lw=R_star / bm.lw,
        dyn_wall=dyn_wall, t_fin=t_fin, t_cmp=t_cmp, dE_rel=dE_rel,
        K_ac=K_ac, K_rms=K_rms, K_max=float(np.max(Ks)), Uf_max=float(np.max(Ufs)),
        vperp2_max=float(np.max(vperp2s)), v2_max=float(np.max(v2s)),
        vperp_ratio=vperp_ratio, pocket_aspect_ratio=ar_med,
        ts=ts.tolist(), Ks=Ks.tolist(), Ufs=Ufs.tolist(), fbs=fbs, vperp2s=vperp2s.tolist(),
    )


def main():
    ap = argparse.ArgumentParser(description="Run 2D multi-bubble scalar-fluid simulation.")
    ap.add_argument("--alpha", type=float, required=True)
    ap.add_argument("--xiw", type=float, required=True)
    ap.add_argument("--eta", type=float, default=None)
    ap.add_argument("--N", type=int, default=256)
    ap.add_argument("--dx", type=float, default=2.0)
    ap.add_argument("--Nb", type=int, default=4)
    ap.add_argument("--fixed", action="store_true", help="Run prescribed fixed-wall twin instead of dynamical wall")
    ap.add_argument("--no-numba", action="store_true")
    ap.add_argument("--out", type=str, default=None)
    args = ap.parse_args()

    bm = BagModel()
    eta = args.eta if args.eta is not None else bm.eta_for_point(args.alpha, args.xiw)[0]
    t0 = time.time()
    res = run_2d_multibubble(bm, args.alpha, eta, args.xiw, N=args.N, dx=args.dx, dt=0.2*args.dx,
                             Nb=args.Nb, dyn_wall=not args.fixed, use_numba=not args.no_numba)
    res["elapsed_s"] = time.time() - t0
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w") as f:
            json.dump(res, f, indent=2)
    print(f"2D ({'fix' if args.fixed else 'dyn'}) aN={args.alpha:.2f} xw={args.xiw:.2f} N={args.N} dx={args.dx}: "
          f"K_ac={res['K_ac']:.5f} Uf_max={res['Uf_max']:.4f} vperp/v2={res['vperp_ratio']:.4f} "
          f"AR={res['pocket_aspect_ratio']:.2f} dE={res['dE_rel']:.1e} ({res['elapsed_s']:.1f}s)")


if __name__ == "__main__":
    main()
