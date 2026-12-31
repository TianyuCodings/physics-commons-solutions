#!/usr/bin/env python3
"""
3D Relativistic Coupled Scalar-Fluid + Direct Gravitational-Wave Solvers (PC-007009)
====================================================================================
Contains BOTH:
  1. 3D Axisymmetric (r, z) solver (2nd-order Kurganov-Tadmor + Klein-Gordon) with
     exact 3D Fourier-Bessel Transverse-Traceless GW extraction (Neumann zeros j_{1,m})
     and Helmholtz azimuthal vorticity decomposition — accesses Cutting+20 full scale
     R_* = 480 T_c^{-1} (dx = 1.0 - 2.0) and R_* = 960 T_c^{-1}.
  2. Full 3D Cartesian periodic cubic-box solver (2nd-order KT + KG) with direct
     6-component auxiliary-tensor leapfrog and 3D FFT TT GW extraction (Cutting, Hindmarsh
     & Weir 2020 method) and exact 3D Helmholtz vorticity decomposition.

Both solvers accelerate automatically with Numba JIT when installed and fall back cleanly
to pure vectorized NumPy (stdlib + numpy + scipy ONLY) for standalone verification.
"""
import argparse
import json
import math
import os
import sys
import time
import numpy as np
from scipy.special import j0, j1, jv, jn_zeros

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bag_model import BagModel, expand_profile, shock_reflection_exact, CS

try:
    from numba import njit, prange
    HAS_NUMBA = True
except ImportError:
    HAS_NUMBA = False
    def njit(*args, **kwargs):
        def dec(f): return f
        return dec
    prange = range


# ==============================================================================
# PART A: 3D Axisymmetric (r, z) Solver (Numba + Pure-NumPy Fallback)
# ==============================================================================

@njit(inline='always')
def _minmod3(a, b, c):
    lo = min(a, min(b, c))
    hi = max(a, max(b, c))
    return max(0.0, lo) + min(0.0, hi)


@njit(inline='always')
def _char_max_2v(vd, v2):
    omv2 = max(1.0 - v2, 1e-8)
    s = math.sqrt(max(omv2 * (3.0 - v2 - 2.0 * vd * vd), 0.0))
    inv_d = 1.0 / (3.0 - v2)
    return max(abs((2.0 * vd + s) * inv_d), abs((2.0 * vd - s) * inv_d))


@njit(fastmath=True)
def _recover_prim_axi_nb(tau, sr, sz, p, vr, vz):
    Nr, Nz = tau.shape
    for i in range(Nr):
        for j in range(Nz):
            t = max(tau[i, j], 1e-12)
            src = sr[i, j]; szc = sz[i, j]
            s2 = src * src + szc * szc
            lim = 0.99999 * t
            if s2 > lim * lim:
                sc = lim / math.sqrt(s2)
                src *= sc; szc *= sc
                s2 = lim * lim
            disc = max(4.0 * t * t - 3.0 * s2, 0.0)
            pc = max((-t + math.sqrt(disc)) / 3.0, 1e-18)
            inv_tp = 1.0 / (t + pc)
            p[i, j] = pc; vr[i, j] = src * inv_tp; vz[i, j] = szc * inv_tp


@njit(fastmath=True)
def _rhs_axisym_nb(phi, pi, tau, sr, sz, p, vr, vz,
                   dphi, dpi, dtau, dsr, dsz,
                   rL, rR, inv_Vi, geom_fac, dr, dz,
                   eta, phi_b, M2, mu, lam, a0, da, scalar_active):
    Nr, Nz = tau.shape
    inv_dr = 1.0 / dr; inv_dz = 1.0 / dz
    inv_2dr = 0.5 * inv_dr; inv_2dz = 0.5 * inv_dz
    inv_dz2 = inv_dz * inv_dz

    _recover_prim_axi_nb(tau, sr, sz, p, vr, vz)

    # Axial sweep (periodic in z, contiguous in j)
    sp = np.empty(Nz, dtype=np.float64)
    svr = np.empty(Nz, dtype=np.float64)
    svz = np.empty(Nz, dtype=np.float64)
    ft = np.empty(Nz, dtype=np.float64)
    fr = np.empty(Nz, dtype=np.float64)
    fz = np.empty(Nz, dtype=np.float64)

    for i in range(Nr):
        for j in range(1, Nz - 1):
            sp[j] = _minmod3(1.5*(p[i,j]-p[i,j-1]), 0.5*(p[i,j+1]-p[i,j-1]), 1.5*(p[i,j+1]-p[i,j]))
            svr[j] = _minmod3(1.5*(vr[i,j]-vr[i,j-1]), 0.5*(vr[i,j+1]-vr[i,j-1]), 1.5*(vr[i,j+1]-vr[i,j]))
            svz[j] = _minmod3(1.5*(vz[i,j]-vz[i,j-1]), 0.5*(vz[i,j+1]-vz[i,j-1]), 1.5*(vz[i,j+1]-vz[i,j]))
        for j in (0, Nz - 1):
            jm = Nz - 1 if j == 0 else j - 1
            jp = 1 if j == 0 else 0
            sp[j] = _minmod3(1.5*(p[i,j]-p[i,jm]), 0.5*(p[i,jp]-p[i,jm]), 1.5*(p[i,jp]-p[i,j]))
            svr[j] = _minmod3(1.5*(vr[i,j]-vr[i,jm]), 0.5*(vr[i,jp]-vr[i,jm]), 1.5*(vr[i,jp]-vr[i,j]))
            svz[j] = _minmod3(1.5*(vz[i,j]-vz[i,jm]), 0.5*(vz[i,jp]-vz[i,jm]), 1.5*(vz[i,jp]-vz[i,j]))
        for j in range(Nz):
            jp = j + 1 if j < Nz - 1 else 0
            pL = max(p[i,j] + 0.5*sp[j], 1e-18); pR = max(p[i,jp] - 0.5*sp[jp], 1e-18)
            vrL = vr[i,j] + 0.5*svr[j]; vrR = vr[i,jp] - 0.5*svr[jp]
            vzL = vz[i,j] + 0.5*svz[j]; vzR = vz[i,jp] - 0.5*svz[jp]
            v2L = vrL*vrL + vzL*vzL
            if v2L > 0.99998:
                sc = math.sqrt(0.99998 / v2L); vrL *= sc; vzL *= sc; v2L = 0.99998
            v2R = vrR*vrR + vzR*vzR
            if v2R > 0.99998:
                sc = math.sqrt(0.99998 / v2R); vrR *= sc; vzR *= sc; v2R = 0.99998
            w4L = 4.0*pL/(1.0 - v2L); w4R = 4.0*pR/(1.0 - v2R)
            tL = w4L - pL; tR = w4R - pR
            srL = w4L*vrL; srR = w4R*vrR; szL = w4L*vzL; szR = w4R*vzR
            a = max(_char_max_2v(vzL, v2L), _char_max_2v(vzR, v2R))
            ft[j] = 0.5*(szL + szR) - 0.5*a*(tR - tL)
            fr[j] = 0.5*(srL*vzL + srR*vzR) - 0.5*a*(srR - srL)
            fz[j] = 0.5*(szL*vzL + pL + szR*vzR + pR) - 0.5*a*(szR - szL)
        gf = geom_fac[i]
        dtau[i, 0] = -(ft[0] - ft[Nz - 1]) * inv_dz
        dsr[i, 0] = -(fr[0] - fr[Nz - 1]) * inv_dz + gf * p[i, 0]
        dsz[i, 0] = -(fz[0] - fz[Nz - 1]) * inv_dz
        for j in range(1, Nz):
            dtau[i, j] = -(ft[j] - ft[j - 1]) * inv_dz
            dsr[i, j] = -(fr[j] - fr[j - 1]) * inv_dz + gf * p[i, j]
            dsz[i, j] = -(fz[j] - fz[j - 1]) * inv_dz

    # Radial sweep (reflecting at r=0 and r=R_cyl, outer i, inner contiguous j)
    sp_c = np.empty(Nz, dtype=np.float64); sp_p = np.empty(Nz, dtype=np.float64)
    svr_c = np.empty(Nz, dtype=np.float64); svr_p = np.empty(Nz, dtype=np.float64)
    svz_c = np.empty(Nz, dtype=np.float64); svz_p = np.empty(Nz, dtype=np.float64)
    ft_prev = np.zeros(Nz, dtype=np.float64); fr_prev = np.zeros(Nz, dtype=np.float64); fz_prev = np.zeros(Nz, dtype=np.float64)
    ft_cur = np.empty(Nz, dtype=np.float64); fr_cur = np.empty(Nz, dtype=np.float64); fz_cur = np.empty(Nz, dtype=np.float64)

    for j in range(Nz):
        sp_c[j] = _minmod3(0.0, 0.5*(p[1,j]-p[0,j]), 1.5*(p[1,j]-p[0,j]))
        svr_c[j] = _minmod3(3.0*vr[0,j], 0.5*(vr[1,j]+vr[0,j]), 1.5*(vr[1,j]-vr[0,j]))
        svz_c[j] = _minmod3(0.0, 0.5*(vz[1,j]-vz[0,j]), 1.5*(vz[1,j]-vz[0,j]))

    for i in range(Nr):
        if i < Nr - 1:
            ip = i + 1
            if ip < Nr - 1:
                ip2 = ip + 1
                for j in range(Nz):
                    sp_p[j] = _minmod3(1.5*(p[ip,j]-p[i,j]), 0.5*(p[ip2,j]-p[i,j]), 1.5*(p[ip2,j]-p[ip,j]))
                    svr_p[j] = _minmod3(1.5*(vr[ip,j]-vr[i,j]), 0.5*(vr[ip2,j]-vr[i,j]), 1.5*(vr[ip2,j]-vr[ip,j]))
                    svz_p[j] = _minmod3(1.5*(vz[ip,j]-vz[i,j]), 0.5*(vz[ip2,j]-vz[i,j]), 1.5*(vz[ip2,j]-vz[ip,j]))
            else:
                for j in range(Nz):
                    sp_p[j] = _minmod3(1.5*(p[ip,j]-p[i,j]), 0.5*(p[ip,j]-p[i,j]), 0.0)
                    svr_p[j] = _minmod3(1.5*(vr[ip,j]-vr[i,j]), 0.5*(-vr[ip,j]-vr[i,j]), -3.0*vr[ip,j])
                    svz_p[j] = _minmod3(1.5*(vz[ip,j]-vz[i,j]), 0.5*(vz[ip,j]-vz[i,j]), 0.0)
            for j in range(Nz):
                pL = max(p[i,j] + 0.5*sp_c[j], 1e-18); pR = max(p[ip,j] - 0.5*sp_p[j], 1e-18)
                vrL = vr[i,j] + 0.5*svr_c[j]; vrR = vr[ip,j] - 0.5*svr_p[j]
                vzL = vz[i,j] + 0.5*svz_c[j]; vzR = vz[ip,j] - 0.5*svz_p[j]
                v2L = vrL*vrL + vzL*vzL
                if v2L > 0.99998:
                    sc = math.sqrt(0.99998 / v2L); vrL *= sc; vzL *= sc; v2L = 0.99998
                v2R = vrR*vrR + vzR*vzR
                if v2R > 0.99998:
                    sc = math.sqrt(0.99998 / v2R); vrR *= sc; vzR *= sc; v2R = 0.99998
                w4L = 4.0*pL/(1.0 - v2L); w4R = 4.0*pR/(1.0 - v2R)
                tL = w4L - pL; tR = w4R - pR
                srL = w4L*vrL; srR = w4R*vrR; szL = w4L*vzL; szR = w4R*vzR
                a = max(_char_max_2v(vrL, v2L), _char_max_2v(vrR, v2R))
                ft_cur[j] = 0.5*(srL + srR) - 0.5*a*(tR - tL)
                fr_cur[j] = 0.5*(srL*vrL + pL + srR*vrR + pR) - 0.5*a*(srR - srL)
                fz_cur[j] = 0.5*(szL*vrL + szR*vrR) - 0.5*a*(szR - szL)
        else:
            for j in range(Nz):
                pL = max(p[i,j] + 0.5*sp_c[j], 1e-18)
                vrL = vr[i,j] + 0.5*svr_c[j]; vzL = vz[i,j] + 0.5*svz_c[j]
                v2L = vrL*vrL + vzL*vzL
                if v2L > 0.99998:
                    sc = math.sqrt(0.99998 / v2L); vrL *= sc; vzL *= sc; v2L = 0.99998
                srL = 4.0*pL*vrL/(1.0 - v2L)
                a = _char_max_2v(vrL, v2L)
                ft_cur[j] = 0.0; fr_cur[j] = srL*vrL + pL + a*srL; fz_cur[j] = 0.0

        rLi = rL[i]; rRi = rR[i]; ivi = inv_Vi[i]
        for j in range(Nz):
            dtau[i, j] -= (rRi * ft_cur[j] - rLi * ft_prev[j]) * ivi
            dsr[i, j] -= (rRi * fr_cur[j] - rLi * fr_prev[j]) * ivi
            dsz[i, j] -= (rRi * fz_cur[j] - rLi * fz_prev[j]) * ivi
            ft_prev[j] = ft_cur[j]; fr_prev[j] = fr_cur[j]; fz_prev[j] = fz_cur[j]
            sp_c[j] = sp_p[j]; svr_c[j] = svr_p[j]; svz_c[j] = svz_p[j]

    if scalar_active:
        for i in range(Nr):
            im = 0 if i == 0 else i - 1
            ip = Nr - 1 if i == Nr - 1 else i + 1
            rLi = rL[i]; rRi = rR[i]; ivi = inv_Vi[i]
            for j in range(Nz):
                jm = Nz - 1 if j == 0 else j - 1
                jp = 0 if j == Nz - 1 else j + 1
                ph = phi[i, j]; pv = pi[i, j]
                ph_rm = phi[im, j]; ph_rp = phi[ip, j]
                dph_r = (ph_rp - ph_rm) * inv_2dr
                dph_z = (phi[i, jp] - phi[i, jm]) * inv_2dz
                lap_r = (rRi*(ph_rp - ph)*inv_dr - rLi*(ph - ph_rm)*inv_dr) * ivi
                lap_z = (phi[i, jp] - 2.0*ph + phi[i, jm]) * inv_dz2
                vrc = vr[i, j]; vzc = vz[i, j]
                v2 = min(vrc*vrc + vzc*vzc, 0.999998)
                gam = 1.0 / math.sqrt(1.0 - v2)
                u = ph / phi_b
                a_val = a0 - da * (3.0*u*u - 2.0*u*u*u)
                da_val = -da * (6.0*u - 6.0*u*u) / phi_b
                dV0_val = ph * (M2 - mu*ph + lam*ph*ph)
                T4 = p[i, j] / a_val
                C = eta * gam * (pv + vrc*dph_r + vzc*dph_z) - da_val * T4
                dphi[i, j] = pv
                dpi[i, j] = lap_r + lap_z - dV0_val - C
                dtau[i, j] += C * pv
                dsr[i, j] -= C * dph_r
                dsz[i, j] -= C * dph_z


@njit(fastmath=True)
def _rk2_combine_axi_nb(phi, pi, tau, sr, sz, phi1, pi1, tau1, sr1, sz1,
                        dphi, dpi, dtau, dsr, dsz, dt, stage, scalar_active):
    Nr, Nz = tau.shape
    if stage == 1:
        for i in range(Nr):
            for j in range(Nz):
                t1 = max(tau[i, j] + dt*dtau[i, j], 1e-12)
                srn = sr[i, j] + dt*dsr[i, j]; szn = sz[i, j] + dt*dsz[i, j]
                s2 = srn*srn + szn*szn; lim = 0.9999 * t1
                if s2 > lim * lim:
                    sc = lim / math.sqrt(s2); srn *= sc; szn *= sc
                tau1[i, j] = t1; sr1[i, j] = srn; sz1[i, j] = szn
                if scalar_active:
                    phi1[i, j] = phi[i, j] + dt*dphi[i, j]; pi1[i, j] = pi[i, j] + dt*dpi[i, j]
    else:
        for i in range(Nr):
            for j in range(Nz):
                t2 = max(0.5*(tau[i, j] + tau1[i, j] + dt*dtau[i, j]), 1e-12)
                srn = 0.5*(sr[i, j] + sr1[i, j] + dt*dsr[i, j])
                szn = 0.5*(sz[i, j] + sz1[i, j] + dt*dsz[i, j])
                s2 = srn*srn + szn*szn; lim = 0.9999 * t2
                if s2 > lim * lim:
                    sc = lim / math.sqrt(s2); srn *= sc; szn *= sc
                tau[i, j] = t2; sr[i, j] = srn; sz[i, j] = szn
                if scalar_active:
                    phi[i, j] = 0.5*(phi[i, j] + phi1[i, j] + dt*dphi[i, j])
                    pi[i, j] = 0.5*(pi[i, j] + pi1[i, j] + dt*dpi[i, j])


@njit(fastmath=True)
def _diag_axi_nb(phi, pi, tau, p, vr, vz, Vi_2pi, dr, dz,
                 phi_b, M2, mu, lam, Vc, a0, da, scalar_active):
    Nr, Nz = tau.shape
    Ek = 0.0; Wsum = 0.0; Etot = 0.0; Ephi = 0.0; Vbrok = 0.0; Vtot = 0.0
    v2_sum = 0.0; T4_max = 0.0
    inv_2dr = 0.5 / dr; inv_2dz = 0.5 / dz
    for i in range(Nr):
        dv = Vi_2pi[i] * dz
        im = 0 if i == 0 else i - 1
        ip = Nr - 1 if i == Nr - 1 else i + 1
        for j in range(Nz):
            pc = p[i, j]; vrc = vr[i, j]; vzc = vz[i, j]
            v2 = min(vrc*vrc + vzc*vzc, 0.999998)
            wc = 4.0 * pc
            Ek += dv * wc * v2 / (1.0 - v2)
            Wsum += dv * wc; v2_sum += dv * v2; Vtot += dv
            if scalar_active:
                ph = phi[i, j]; pv = pi[i, j]
                u = ph / phi_b
                a_val = a0 - da*(3.0*u*u - 2.0*u*u*u)
                T4 = pc / a_val
                if T4 > T4_max: T4_max = T4
                jm = Nz - 1 if j == 0 else j - 1
                jp = 0 if j == Nz - 1 else j + 1
                dph_r = (phi[ip, j] - phi[im, j]) * inv_2dr
                dph_z = (phi[i, jp] - phi[i, jm]) * inv_2dz
                V0 = 0.5*M2*ph*ph - (1.0/3.0)*mu*ph*ph*ph + 0.25*lam*ph*ph*ph*ph - Vc
                ep = 0.5*pv*pv + 0.5*(dph_r*dph_r + dph_z*dph_z) + V0
                Ephi += dv * ep; Etot += dv * (tau[i, j] + ep)
                if ph >= 0.5 * phi_b: Vbrok += dv
            else:
                T4 = pc / (a0 - da)
                if T4 > T4_max: T4_max = T4
                Etot += dv * tau[i, j]; Vbrok += dv
    return Ek, Wsum, Etot, Ephi, Vbrok / Vtot, v2_sum / Vtot, T4_max**0.25


def _minmod3_np(a, b, c):
    lo = np.minimum(a, np.minimum(b, c))
    hi = np.maximum(a, np.maximum(b, c))
    return np.maximum(0.0, lo) + np.minimum(0.0, hi)


def _prim_2v_np(tau, sr, sz):
    t = np.maximum(tau, 1e-12)
    s2 = sr*sr + sz*sz
    lim = 0.99999 * t
    m = s2 > lim*lim
    if np.any(m):
        sc = lim[m] / np.sqrt(s2[m])
        sr = sr.copy(); sz = sz.copy()
        sr[m] *= sc; sz[m] *= sc
        s2 = sr*sr + sz*sz
    disc = np.maximum(4.0*t*t - 3.0*s2, 0.0)
    p = np.maximum((-t + np.sqrt(disc)) / 3.0, 1e-18)
    inv_tp = 1.0 / (t + p)
    return p, sr * inv_tp, sz * inv_tp


def _char_max_np(vd, v2):
    omv2 = np.maximum(1.0 - v2, 1e-8)
    s = np.sqrt(np.maximum(omv2 * (3.0 - v2 - 2.0*vd*vd), 0.0))
    inv_d = 1.0 / (3.0 - v2)
    return np.maximum(np.abs((2.0*vd + s)*inv_d), np.abs((2.0*vd - s)*inv_d))


def _rhs_axisym_numpy(phi, pi, tau, sr, sz, rL, rR, inv_Vi, geom_fac, dr, dz, eta, bm, scalar_active):
    """Pure vectorized NumPy fallback for 3D axisymmetric KT + KG RHS."""
    Nr, Nz = tau.shape
    inv_dr = 1.0 / dr; inv_dz = 1.0 / dz
    p, vr, vz = _prim_2v_np(tau, sr, sz)

    # Axial sweep (axis=1)
    pm = np.roll(p, 1, axis=1); pp = np.roll(p, -1, axis=1)
    vrm = np.roll(vr, 1, axis=1); vrp = np.roll(vr, -1, axis=1)
    vzm = np.roll(vz, 1, axis=1); vzp = np.roll(vz, -1, axis=1)
    sp = _minmod3_np(1.5*(p-pm), 0.5*(pp-pm), 1.5*(pp-p))
    svr = _minmod3_np(1.5*(vr-vrm), 0.5*(vrp-vrm), 1.5*(vrp-vr))
    svz = _minmod3_np(1.5*(vz-vzm), 0.5*(vzp-vzm), 1.5*(vzp-vz))
    pL = np.maximum(p + 0.5*sp, 1e-18); pR = np.maximum(pp - 0.5*np.roll(sp, -1, axis=1), 1e-18)
    vrL = vr + 0.5*svr; vrR = vrp - 0.5*np.roll(svr, -1, axis=1)
    vzL = vz + 0.5*svz; vzR = vzp - 0.5*np.roll(svz, -1, axis=1)
    v2L = np.minimum(vrL*vrL + vzL*vzL, 0.99998); v2R = np.minimum(vrR*vrR + vzR*vzR, 0.99998)
    w4L = 4.0*pL/(1.0-v2L); w4R = 4.0*pR/(1.0-v2R)
    tL = w4L - pL; tR = w4R - pR
    srL = w4L*vrL; srR = w4R*vrR; szL = w4L*vzL; szR = w4R*vzR
    a = np.maximum(_char_max_np(vzL, v2L), _char_max_np(vzR, v2R))
    ft = 0.5*(szL + szR) - 0.5*a*(tR - tL)
    fr = 0.5*(srL*vzL + srR*vzR) - 0.5*a*(srR - srL)
    fz = 0.5*(szL*vzL + pL + szR*vzR + pR) - 0.5*a*(szR - szL)
    dtau = -(ft - np.roll(ft, 1, axis=1)) * inv_dz
    dsr = -(fr - np.roll(fr, 1, axis=1)) * inv_dz + geom_fac[:, None] * p
    dsz = -(fz - np.roll(fz, 1, axis=1)) * inv_dz

    # Radial sweep (axis=0, reflecting BC with 2 ghosts each side)
    pg = np.empty((Nr+4, Nz)); vrg = np.empty((Nr+4, Nz)); vzg = np.empty((Nr+4, Nz))
    pg[2:Nr+2] = p; pg[1] = p[0]; pg[0] = p[1]; pg[Nr+2] = p[-1]; pg[Nr+3] = p[-2]
    vrg[2:Nr+2] = vr; vrg[1] = -vr[0]; vrg[0] = -vr[1]; vrg[Nr+2] = -vr[-1]; vrg[Nr+3] = -vr[-2]
    vzg[2:Nr+2] = vz; vzg[1] = vz[0]; vzg[0] = vz[1]; vzg[Nr+2] = vz[-1]; vzg[Nr+3] = vz[-2]
    sp = _minmod3_np(1.5*(pg[1:-1]-pg[:-2]), 0.5*(pg[2:]-pg[:-2]), 1.5*(pg[2:]-pg[1:-1]))
    svr = _minmod3_np(1.5*(vrg[1:-1]-vrg[:-2]), 0.5*(vrg[2:]-vrg[:-2]), 1.5*(vrg[2:]-vrg[1:-1]))
    svz = _minmod3_np(1.5*(vzg[1:-1]-vzg[:-2]), 0.5*(vzg[2:]-vzg[:-2]), 1.5*(vzg[2:]-vzg[1:-1]))
    pL = np.maximum(pg[1:Nr+2] + 0.5*sp[:Nr+1], 1e-18); pR = np.maximum(pg[2:Nr+3] - 0.5*sp[1:Nr+2], 1e-18)
    vrL = vrg[1:Nr+2] + 0.5*svr[:Nr+1]; vrR = vrg[2:Nr+3] - 0.5*svr[1:Nr+2]
    vzL = vzg[1:Nr+2] + 0.5*svz[:Nr+1]; vzR = vzg[2:Nr+3] - 0.5*svz[1:Nr+2]
    v2L = np.minimum(vrL*vrL + vzL*vzL, 0.99998); v2R = np.minimum(vrR*vrR + vzR*vzR, 0.99998)
    w4L = 4.0*pL/(1.0-v2L); w4R = 4.0*pR/(1.0-v2R)
    tL = w4L - pL; tR = w4R - pR
    srL = w4L*vrL; srR = w4R*vrR; szL = w4L*vzL; szR = w4R*vzR
    a = np.maximum(_char_max_np(vrL, v2L), _char_max_np(vrR, v2R))
    ft = 0.5*(srL + srR) - 0.5*a*(tR - tL)
    fr = 0.5*(srL*vrL + pL + srR*vrR + pR) - 0.5*a*(srR - srL)
    fz = 0.5*(szL*vrL + szR*vrR) - 0.5*a*(szR - szL)
    dtau -= (rR[:, None]*ft[1:] - rL[:, None]*ft[:-1]) * inv_Vi[:, None]
    dsr -= (rR[:, None]*fr[1:] - rL[:, None]*fr[:-1]) * inv_Vi[:, None]
    dsz -= (rR[:, None]*fz[1:] - rL[:, None]*fz[:-1]) * inv_Vi[:, None]

    if scalar_active:
        phg = np.empty((Nr+2, Nz)); phg[1:Nr+1] = phi; phg[0] = phi[0]; phg[Nr+1] = phi[-1]
        dph_r = (phg[2:] - phg[:-2]) * (0.5 * inv_dr)
        dph_z = (np.roll(phi, -1, axis=1) - np.roll(phi, 1, axis=1)) * (0.5 * inv_dz)
        lap_r = (rR[:, None]*(phg[2:]-phi)*inv_dr - rL[:, None]*(phi-phg[:-2])*inv_dr) * inv_Vi[:, None]
        lap_z = (np.roll(phi, -1, axis=1) - 2.0*phi + np.roll(phi, 1, axis=1)) * (inv_dz*inv_dz)
        gam = 1.0 / np.sqrt(np.maximum(1.0 - vr*vr - vz*vz, 1e-6))
        u = phi / bm.phi_b
        a_val = bm.a0 - bm.da*(3.0*u*u - 2.0*u*u*u)
        da_val = -bm.da*(6.0*u - 6.0*u*u) / bm.phi_b
        dV0_val = phi * (bm.M2 - bm.mu*phi + bm.lam*phi*phi)
        C = eta * gam * (pi + vr*dph_r + vz*dph_z) - da_val * (p / a_val)
        return pi, lap_r + lap_z - dV0_val - C, dtau + C*pi, dsr - C*dph_r, dsz - C*dph_z
    return None, None, dtau, dsr, dsz


def run_3d_axisymmetric(bm, alpha_N, eta, R_cyl=261.0, Lz=1044.0, dr=1.5, dz=1.5, dt=0.3,
                        bubbles=None, t_fin=2800.0, gw_every=5, diag_every=25, R0=15.0,
                        Nkp_max=64, save_series=False, use_numba=True):
    Nr = int(round(R_cyl / dr))
    Nz = int(round(Lz / dz))
    rL = np.arange(Nr, dtype=np.float64) * dr
    rR = (np.arange(Nr, dtype=np.float64) + 1.0) * dr
    rc = 0.5 * (rL + rR)
    Vi = 0.5 * (rR * rR - rL * rL)
    inv_Vi = 1.0 / Vi
    geom_fac = (rR - rL) * inv_Vi
    Vi_2pi = 2.0 * math.pi * Vi
    V_tot = math.pi * R_cyl * R_cyl * Lz

    if bubbles is None:
        bubbles = [(0.25 * Lz, 0.0), (0.75 * Lz, 0.0)]
    Nb = len(bubbles)
    R_star = (V_tot / Nb) ** (1.0 / 3.0)

    Tn = bm.Tn_from_alpha(alpha_N)
    tauN = 3.0 * bm.a0 * Tn**4

    tau = np.full((Nr, Nz), tauN, dtype=np.float64)
    sr = np.zeros((Nr, Nz), dtype=np.float64)
    sz = np.zeros((Nr, Nz), dtype=np.float64)
    phi = np.zeros((Nr, Nz), dtype=np.float64)
    pi = np.zeros((Nr, Nz), dtype=np.float64)

    zc = (np.arange(Nz, dtype=np.float64) + 0.5) * dz
    RR, ZZ = np.meshgrid(rc, zc, indexing='ij')
    for zb, tn in bubbles:
        if tn <= 0.0:
            dz_p = np.abs(ZZ - zb); dz_p = np.minimum(dz_p, Lz - dz_p)
            dist = np.sqrt(RR * RR + dz_p * dz_p)
            phi = np.maximum(phi, bm.phi_b * np.exp(-0.5 * (dist / R0)**2))

    # Exact 3D Fourier-Bessel TT GW projector (Neumann zeros j_{1,m})
    kz_v = np.fft.rfftfreq(Nz, d=dz) * 2.0 * math.pi
    Nkp = min(Nr, Nkp_max)
    j1m = jn_zeros(1, Nkp)
    kp = j1m / R_cyl
    w_kp = 1.0 / (math.pi * R_cyl**2 * j0(j1m)**2)
    wz = np.full(len(kz_v), 2.0); wz[0] = 1.0
    if Nz % 2 == 0: wz[-1] = 1.0
    KP = kp[:, None]; KZ = kz_v[None, :]
    K = np.sqrt(KP**2 + KZ**2)
    st = KP / K; ct = KZ / K
    kr_m = np.outer(kp, rc)
    pref = (2.0 * math.pi / math.sqrt(2.0)) * (rc * dr * dz)[None, :]
    M0 = pref * j0(kr_m); M1 = pref * j1(kr_m); M2 = pref * jv(2, kr_m)
    kw = (1.0 / Lz) * wz[None, :] * w_kp[:, None]
    M0_v = (2.0 * math.pi) * (rc * dr * dz)[None, :] * j0(kr_m)
    M1_v = (2.0 * math.pi) * (rc * dr * dz)[None, :] * j1(kr_m)

    dt_gw = gw_every * dt
    cos_kt = np.cos(K * dt_gw); sin_kt = np.sin(K * dt_gw)
    inv_K = 1.0 / K; inv_K2 = 1.0 / (K * K)
    c1_u = (1.0 - cos_kt) * inv_K2
    c2_u = (dt_gw - sin_kt * inv_K) / (K * K * dt_gw)
    c1_v = sin_kt * inv_K
    c2_v = (1.0 - cos_kt) / (K * K * dt_gw)

    u_gw = np.zeros((Nkp, len(kz_v)), dtype=np.complex128)
    v_gw = np.zeros((Nkp, len(kz_v)), dtype=np.complex128)
    Pi_prev = np.zeros((Nkp, len(kz_v)), dtype=np.complex128)

    do_nb = use_numba and HAS_NUMBA
    if do_nb:
        p = np.empty_like(tau); vr = np.empty_like(tau); vz = np.empty_like(tau)
        phi1 = np.empty_like(phi); pi1 = np.empty_like(pi)
        tau1 = np.empty_like(tau); sr1 = np.empty_like(sr); sz1 = np.empty_like(sz)
        dphi = np.empty_like(phi); dpi = np.empty_like(pi)
        dtau = np.empty_like(tau); dsr = np.empty_like(sr); dsz = np.empty_like(sz)

    nsteps = int(round(t_fin / dt))
    scalar_active = True
    t_cmp = None; e0_init = None
    ts = []; Qs = []; Ufs = []; Ks = []; v2s = []; vperp2s = []; Ets = []; fbs = []; Tmaxs = []

    for step in range(nsteps + 1):
        t_cur = step * dt
        for zb, tn in bubbles:
            if tn > 0.0 and abs(t_cur - tn) < 0.5 * dt:
                dz_p = np.abs(ZZ - zb); dz_p = np.minimum(dz_p, Lz - dz_p)
                dist = np.sqrt(RR * RR + dz_p * dz_p)
                phi = np.maximum(phi, bm.phi_b * np.exp(-0.5 * (dist / R0)**2))
                scalar_active = True

        need_prim = (step % gw_every == 0) or (step % diag_every == 0) or (step == nsteps)
        if need_prim:
            if do_nb:
                _recover_prim_axi_nb(tau, sr, sz, p, vr, vz)
            else:
                p, vr, vz = _prim_2v_np(tau, sr, sz)

        if step % gw_every == 0:
            Ah = np.fft.rfft(sz * vz - 0.5 * sr * vr, axis=1)
            Bh = np.fft.rfft(sr * vz + sz * vr, axis=1)
            Ch = np.fft.rfft(-0.5 * sr * vr, axis=1)
            Pi_now = (st * st) * (M0 @ Ah) + 1j * (st * ct) * (M1 @ Bh) + (1.0 + ct * ct) * (M2 @ Ch)
            if step > 0:
                df = Pi_now - Pi_prev
                u_new = cos_kt * u_gw + sin_kt * inv_K * v_gw + c1_u * Pi_prev + c2_u * df
                v_new = -K * sin_kt * u_gw + cos_kt * v_gw + c1_v * Pi_prev + c2_v * df
                u_gw = u_new; v_gw = v_new
            Pi_prev = Pi_now

        if step % diag_every == 0 or step == nsteps:
            if do_nb:
                Ek, Wsum, Etot, Ephi, fb, v2_m, Tmax = _diag_axi_nb(
                    phi, pi, tau, p, vr, vz, Vi_2pi, dr, dz,
                    bm.phi_b, bm.M2, bm.mu, bm.lam, bm.Vc, bm.a0, bm.da, scalar_active
                )
            else:
                dv = Vi_2pi[:, None] * dz
                v2 = np.minimum(vr*vr + vz*vz, 0.999998)
                wc = 4.0 * p
                Ek = float(np.sum(dv * wc * v2 / (1.0 - v2)))
                Wsum = float(np.sum(dv * wc))
                v2_m = float(np.sum(dv * v2) / V_tot)
                if scalar_active:
                    phg = np.empty((Nr+2, Nz)); phg[1:Nr+1] = phi; phg[0] = phi[0]; phg[Nr+1] = phi[-1]
                    dph_r = (phg[2:] - phg[:-2]) / (2.0 * dr)
                    dph_z = (np.roll(phi, -1, axis=1) - np.roll(phi, 1, axis=1)) / (2.0 * dz)
                    ep = 0.5*pi*pi + 0.5*(dph_r*dph_r + dph_z*dph_z) + bm.V0(phi)
                    Ephi = float(np.sum(dv * ep)); Etot = float(np.sum(dv * (tau + ep)))
                    fb = float(np.sum(dv * (phi >= 0.5*bm.phi_b)) / V_tot)
                    Tmax = float(np.max(p / bm.a_phi(phi)) ** 0.25)
                else:
                    Ephi = 0.0; Etot = float(np.sum(dv * tau)); fb = 1.0
                    Tmax = float(np.max(p / (bm.a0 - bm.da)) ** 0.25)

            if e0_init is None: e0_init = Etot / V_tot
            if scalar_active and fb >= 0.9999 and Ephi < 1e-4 * Etot:
                scalar_active = False; phi[:] = bm.phi_b; pi[:] = 0.0
            if t_cmp is None and fb >= 0.99: t_cmp = t_cur
            Uf = math.sqrt(Ek / max(Wsum, 1e-30))
            K_frac = Ek / (e0_init * V_tot)
            gw_sum = float(np.sum(kw * 0.5 * ((v_gw.real**2 + v_gw.imag**2) + (K*K)*(u_gw.real**2 + u_gw.imag**2))))
            Q_gw = (3.0 / (e0_init * e0_init * R_star * V_tot)) * gw_sum
            vr_h = M1_v @ np.fft.rfft(vr, axis=1)
            vz_h = M0_v @ np.fft.rfft(vz, axis=1)
            v_perp_h = (1j * ct) * vr_h + st * vz_h
            vperp2 = float(np.sum((kw / V_tot) * (v_perp_h.real**2 + v_perp_h.imag**2)))
            ts.append(t_cur); Qs.append(Q_gw); Ufs.append(Uf); Ks.append(K_frac)
            v2s.append(v2_m); vperp2s.append(vperp2); Ets.append(Etot); fbs.append(fb); Tmaxs.append(Tmax)

        if step < nsteps:
            if do_nb:
                _rhs_axisym_nb(phi, pi, tau, sr, sz, p, vr, vz, dphi, dpi, dtau, dsr, dsz,
                               rL, rR, inv_Vi, geom_fac, dr, dz,
                               eta, bm.phi_b, bm.M2, bm.mu, bm.lam, bm.a0, bm.da, scalar_active)
                _rk2_combine_axi_nb(phi, pi, tau, sr, sz, phi1, pi1, tau1, sr1, sz1,
                                    dphi, dpi, dtau, dsr, dsz, dt, 1, scalar_active)
                _rhs_axisym_nb(phi1, pi1, tau1, sr1, sz1, p, vr, vz, dphi, dpi, dtau, dsr, dsz,
                               rL, rR, inv_Vi, geom_fac, dr, dz,
                               eta, bm.phi_b, bm.M2, bm.mu, bm.lam, bm.a0, bm.da, scalar_active)
                _rk2_combine_axi_nb(phi, pi, tau, sr, sz, phi1, pi1, tau1, sr1, sz1,
                                    dphi, dpi, dtau, dsr, dsz, dt, 2, scalar_active)
            else:
                dph, dpi_, dta, dsr_, dsz_ = _rhs_axisym_numpy(
                    phi, pi, tau, sr, sz, rL, rR, inv_Vi, geom_fac, dr, dz, eta, bm, scalar_active
                )
                tau1 = np.maximum(tau + dt*dta, 1e-12); sr1 = sr + dt*dsr_; sz1 = sz + dt*dsz_
                phi1 = phi + dt*dph if scalar_active else phi; pi1 = pi + dt*dpi_ if scalar_active else pi
                dph2, dpi2, dta2, dsr2, dsz2 = _rhs_axisym_numpy(
                    phi1, pi1, tau1, sr1, sz1, rL, rR, inv_Vi, geom_fac, dr, dz, eta, bm, scalar_active
                )
                tau = np.maximum(0.5*(tau + tau1 + dt*dta2), 1e-12)
                sr = 0.5*(sr + sr1 + dt*dsr2); sz = 0.5*(sz + sz1 + dt*dsz2)
                if scalar_active:
                    phi = 0.5*(phi + phi1 + dt*dph2); pi = 0.5*(pi + pi1 + dt*dpi2)

    ts = np.array(ts); Qs = np.array(Qs); Ufs = np.array(Ufs); Ks = np.array(Ks)
    v2s = np.array(v2s); vperp2s = np.array(vperp2s); Ets = np.array(Ets); Tmaxs = np.array(Tmaxs); fbs = np.array(fbs)
    dE_rel = float(np.max(np.abs(Ets - Ets[0])) / Ets[0])
    win = ts >= (t_fin - 2.0 * R_star)
    if np.sum(win) < 3:
        win = ts >= (0.6 * t_fin)
    Q_over_t_chw = float(np.mean(Qs[win] / np.maximum(ts[win], 1e-12)))
    slope_Q = float(np.polyfit(ts[win], Qs[win], 1)[0])
    K_rms = float(np.sqrt(np.mean(Ks[win]**2)))
    Uf_max = float(np.max(Ufs))
    vperp_ratio = float(np.max(vperp2s) / max(np.max(v2s), 1e-30))
    out = dict(
        geometry="3d_axisymmetric", alpha_N=alpha_N, eta=eta,
        R_cyl=R_cyl, Lz=Lz, dr=dr, dz=dz, dt=dt, Nb=Nb, R_star=R_star, R_star_over_lw=R_star / bm.lw,
        t_fin=t_fin, t_cmp=t_cmp, dE_rel=dE_rel, Uf_max=Uf_max, K_max=float(np.max(Ks)), K_rms=K_rms,
        vperp2_max=float(np.max(vperp2s)), v2_max=float(np.max(v2s)),
        vperp_ratio=vperp_ratio, Tpk_over_Tn=float(np.max(Tmaxs) / Tn),
        Q_over_t_chw=Q_over_t_chw, slope_Q=slope_Q,
        om_til_slope=slope_Q / max(3.0 * K_rms * K_rms, 1e-30),
        om_til_chw=Q_over_t_chw / max(3.0 * (4.0/3.0)**2 * Uf_max**4, 1e-30),
        Q_end=float(Qs[-1]),
    )
    if save_series:
        out['ts'] = ts.tolist(); out['Qs'] = Qs.tolist(); out['Ufs'] = Ufs.tolist()
        out['Ks'] = Ks.tolist(); out['fbs'] = fbs.tolist(); out['vperp2s'] = vperp2s.tolist()
    return out


# ==============================================================================
# PART B: Full 3D Cartesian Periodic Solver (Numba + Pure-NumPy Fallback)
# ==============================================================================

@njit(inline='always')
def _char_max_3d(vd, v2):
    omv2 = max(1.0 - v2, 1e-8)
    s = math.sqrt(max(omv2 * (3.0 - v2 - 2.0 * vd * vd), 0.0))
    inv_d = 1.0 / (3.0 - v2)
    return max(abs((2.0 * vd + s) * inv_d), abs((2.0 * vd - s) * inv_d))


@njit(fastmath=True)
def _recover_prim_3d_nb(tau, sx, sy, sz, p, vx, vy, vz):
    N = tau.shape[0]
    for i in range(N):
        for j in range(N):
            for k in range(N):
                t = max(tau[i, j, k], 1e-12)
                sxc = sx[i, j, k]; syc = sy[i, j, k]; szc = sz[i, j, k]
                s2 = sxc*sxc + syc*syc + szc*szc
                lim = 0.99999 * t
                if s2 > lim * lim:
                    sc = lim / math.sqrt(s2); sxc *= sc; syc *= sc; szc *= sc; s2 = lim * lim
                disc = max(4.0*t*t - 3.0*s2, 0.0)
                pc = max((-t + math.sqrt(disc)) / 3.0, 1e-18)
                inv_tp = 1.0 / (t + pc)
                p[i, j, k] = pc; vx[i, j, k] = sxc * inv_tp; vy[i, j, k] = syc * inv_tp; vz[i, j, k] = szc * inv_tp


@njit(fastmath=True)
def _sweep_z_3d_nb(p, vx, vy, vz, dtau, dsx, dsy, dsz, inv_dx):
    N = p.shape[0]
    sp = np.empty(N, dtype=np.float64); svx = np.empty(N, dtype=np.float64)
    svy = np.empty(N, dtype=np.float64); svz = np.empty(N, dtype=np.float64)
    ft = np.empty(N, dtype=np.float64); fx = np.empty(N, dtype=np.float64)
    fy = np.empty(N, dtype=np.float64); fz = np.empty(N, dtype=np.float64)
    for i in range(N):
        for j in range(N):
            for k in range(1, N - 1):
                sp[k] = _minmod3(1.5*(p[i,j,k]-p[i,j,k-1]), 0.5*(p[i,j,k+1]-p[i,j,k-1]), 1.5*(p[i,j,k+1]-p[i,j,k]))
                svx[k] = _minmod3(1.5*(vx[i,j,k]-vx[i,j,k-1]), 0.5*(vx[i,j,k+1]-vx[i,j,k-1]), 1.5*(vx[i,j,k+1]-vx[i,j,k]))
                svy[k] = _minmod3(1.5*(vy[i,j,k]-vy[i,j,k-1]), 0.5*(vy[i,j,k+1]-vy[i,j,k-1]), 1.5*(vy[i,j,k+1]-vy[i,j,k]))
                svz[k] = _minmod3(1.5*(vz[i,j,k]-vz[i,j,k-1]), 0.5*(vz[i,j,k+1]-vz[i,j,k-1]), 1.5*(vz[i,j,k+1]-vz[i,j,k]))
            for k in (0, N - 1):
                km = N - 1 if k == 0 else k - 1; kp = 1 if k == 0 else 0
                sp[k] = _minmod3(1.5*(p[i,j,k]-p[i,j,km]), 0.5*(p[i,j,kp]-p[i,j,km]), 1.5*(p[i,j,kp]-p[i,j,k]))
                svx[k] = _minmod3(1.5*(vx[i,j,k]-vx[i,j,km]), 0.5*(vx[i,j,kp]-vx[i,j,km]), 1.5*(vx[i,j,kp]-vx[i,j,k]))
                svy[k] = _minmod3(1.5*(vy[i,j,k]-vy[i,j,km]), 0.5*(vy[i,j,kp]-vy[i,j,km]), 1.5*(vy[i,j,kp]-vy[i,j,k]))
                svz[k] = _minmod3(1.5*(vz[i,j,k]-vz[i,j,km]), 0.5*(vz[i,j,kp]-vz[i,j,km]), 1.5*(vz[i,j,kp]-vz[i,j,k]))
            for k in range(N):
                kp = k + 1 if k < N - 1 else 0
                pL = max(p[i,j,k] + 0.5*sp[k], 1e-18); pR = max(p[i,j,kp] - 0.5*sp[kp], 1e-18)
                vxL = vx[i,j,k] + 0.5*svx[k]; vxR = vx[i,j,kp] - 0.5*svx[kp]
                vyL = vy[i,j,k] + 0.5*svy[k]; vyR = vy[i,j,kp] - 0.5*svy[kp]
                vzL = vz[i,j,k] + 0.5*svz[k]; vzR = vz[i,j,kp] - 0.5*svz[kp]
                v2L = vxL*vxL + vyL*vyL + vzL*vzL
                if v2L > 0.99998:
                    sc = math.sqrt(0.99998 / v2L); vxL *= sc; vyL *= sc; vzL *= sc; v2L = 0.99998
                v2R = vxR*vxR + vyR*vyR + vzR*vzR
                if v2R > 0.99998:
                    sc = math.sqrt(0.99998 / v2R); vxR *= sc; vyR *= sc; vzR *= sc; v2R = 0.99998
                w4L = 4.0*pL/(1.0-v2L); w4R = 4.0*pR/(1.0-v2R)
                tL = w4L - pL; tR = w4R - pR
                sxL = w4L*vxL; sxR = w4R*vxR; syL = w4L*vyL; syR = w4R*vyR; szL = w4L*vzL; szR = w4R*vzR
                a = max(_char_max_3d(vzL, v2L), _char_max_3d(vzR, v2R))
                ft[k] = 0.5*(szL + szR) - 0.5*a*(tR - tL)
                fx[k] = 0.5*(sxL*vzL + sxR*vzR) - 0.5*a*(sxR - sxL)
                fy[k] = 0.5*(syL*vzL + syR*vzR) - 0.5*a*(syR - syL)
                fz[k] = 0.5*(szL*vzL + pL + szR*vzR + pR) - 0.5*a*(szR - szL)
            dtau[i,j,0] = -(ft[0] - ft[N-1]) * inv_dx; dsx[i,j,0] = -(fx[0] - fx[N-1]) * inv_dx
            dsy[i,j,0] = -(fy[0] - fy[N-1]) * inv_dx; dsz[i,j,0] = -(fz[0] - fz[N-1]) * inv_dx
            for k in range(1, N):
                dtau[i,j,k] = -(ft[k] - ft[k-1]) * inv_dx; dsx[i,j,k] = -(fx[k] - fx[k-1]) * inv_dx
                dsy[i,j,k] = -(fy[k] - fy[k-1]) * inv_dx; dsz[i,j,k] = -(fz[k] - fz[k-1]) * inv_dx


@njit(fastmath=True)
def _sweep_y_3d_nb(p, vx, vy, vz, dtau, dsx, dsy, dsz, inv_dx):
    N = p.shape[0]
    sp_c = np.empty(N, dtype=np.float64); sp_p = np.empty(N, dtype=np.float64); sp_0 = np.empty(N, dtype=np.float64)
    svx_c = np.empty(N, dtype=np.float64); svx_p = np.empty(N, dtype=np.float64); svx_0 = np.empty(N, dtype=np.float64)
    svy_c = np.empty(N, dtype=np.float64); svy_p = np.empty(N, dtype=np.float64); svy_0 = np.empty(N, dtype=np.float64)
    svz_c = np.empty(N, dtype=np.float64); svz_p = np.empty(N, dtype=np.float64); svz_0 = np.empty(N, dtype=np.float64)
    ft_prev = np.empty(N, dtype=np.float64); ft_cur = np.empty(N, dtype=np.float64); ft_first = np.empty(N, dtype=np.float64)
    fx_prev = np.empty(N, dtype=np.float64); fx_cur = np.empty(N, dtype=np.float64); fx_first = np.empty(N, dtype=np.float64)
    fy_prev = np.empty(N, dtype=np.float64); fy_cur = np.empty(N, dtype=np.float64); fy_first = np.empty(N, dtype=np.float64)
    fz_prev = np.empty(N, dtype=np.float64); fz_cur = np.empty(N, dtype=np.float64); fz_first = np.empty(N, dtype=np.float64)
    for i in range(N):
        for k in range(N):
            sp_0[k] = _minmod3(1.5*(p[i,0,k]-p[i,N-1,k]), 0.5*(p[i,1,k]-p[i,N-1,k]), 1.5*(p[i,1,k]-p[i,0,k]))
            svx_0[k] = _minmod3(1.5*(vx[i,0,k]-vx[i,N-1,k]), 0.5*(vx[i,1,k]-vx[i,N-1,k]), 1.5*(vx[i,1,k]-vx[i,0,k]))
            svy_0[k] = _minmod3(1.5*(vy[i,0,k]-vy[i,N-1,k]), 0.5*(vy[i,1,k]-vy[i,N-1,k]), 1.5*(vy[i,1,k]-vy[i,0,k]))
            svz_0[k] = _minmod3(1.5*(vz[i,0,k]-vz[i,N-1,k]), 0.5*(vz[i,1,k]-vz[i,N-1,k]), 1.5*(vz[i,1,k]-vz[i,0,k]))
            sp_c[k] = sp_0[k]; svx_c[k] = svx_0[k]; svy_c[k] = svy_0[k]; svz_c[k] = svz_0[k]
        for j in range(N):
            jp = j + 1 if j < N - 1 else 0; jp2 = jp + 1 if jp < N - 1 else 0
            if jp == 0:
                for k in range(N):
                    sp_p[k] = sp_0[k]; svx_p[k] = svx_0[k]; svy_p[k] = svy_0[k]; svz_p[k] = svz_0[k]
            else:
                for k in range(N):
                    sp_p[k] = _minmod3(1.5*(p[i,jp,k]-p[i,j,k]), 0.5*(p[i,jp2,k]-p[i,j,k]), 1.5*(p[i,jp2,k]-p[i,jp,k]))
                    svx_p[k] = _minmod3(1.5*(vx[i,jp,k]-vx[i,j,k]), 0.5*(vx[i,jp2,k]-vx[i,j,k]), 1.5*(vx[i,jp2,k]-vx[i,jp,k]))
                    svy_p[k] = _minmod3(1.5*(vy[i,jp,k]-vy[i,j,k]), 0.5*(vy[i,jp2,k]-vy[i,j,k]), 1.5*(vy[i,jp2,k]-vy[i,jp,k]))
                    svz_p[k] = _minmod3(1.5*(vz[i,jp,k]-vz[i,j,k]), 0.5*(vz[i,jp2,k]-vz[i,j,k]), 1.5*(vz[i,jp2,k]-vz[i,jp,k]))
            for k in range(N):
                pL = max(p[i,j,k] + 0.5*sp_c[k], 1e-18); pR = max(p[i,jp,k] - 0.5*sp_p[k], 1e-18)
                vxL = vx[i,j,k] + 0.5*svx_c[k]; vxR = vx[i,jp,k] - 0.5*svx_p[k]
                vyL = vy[i,j,k] + 0.5*svy_c[k]; vyR = vy[i,jp,k] - 0.5*svy_p[k]
                vzL = vz[i,j,k] + 0.5*svz_c[k]; vzR = vz[i,jp,k] - 0.5*svz_p[k]
                v2L = vxL*vxL + vyL*vyL + vzL*vzL
                if v2L > 0.99998:
                    sc = math.sqrt(0.99998 / v2L); vxL *= sc; vyL *= sc; vzL *= sc; v2L = 0.99998
                v2R = vxR*vxR + vyR*vyR + vzR*vzR
                if v2R > 0.99998:
                    sc = math.sqrt(0.99998 / v2R); vxR *= sc; vyR *= sc; vzR *= sc; v2R = 0.99998
                w4L = 4.0*pL/(1.0-v2L); w4R = 4.0*pR/(1.0-v2R)
                tL = w4L - pL; tR = w4R - pR
                sxL = w4L*vxL; sxR = w4R*vxR; syL = w4L*vyL; syR = w4R*vyR; szL = w4L*vzL; szR = w4R*vzR
                a = max(_char_max_3d(vyL, v2L), _char_max_3d(vyR, v2R))
                ft_cur[k] = (0.5*(syL + syR) - 0.5*a*(tR - tL)) * inv_dx
                fx_cur[k] = (0.5*(sxL*vyL + sxR*vyR) - 0.5*a*(sxR - sxL)) * inv_dx
                fy_cur[k] = (0.5*(syL*vyL + pL + syR*vyR + pR) - 0.5*a*(syR - syL)) * inv_dx
                fz_cur[k] = (0.5*(szL*vyL + szR*vyR) - 0.5*a*(szR - szL)) * inv_dx
            if j == 0:
                for k in range(N):
                    ft_first[k] = ft_cur[k]; fx_first[k] = fx_cur[k]; fy_first[k] = fy_cur[k]; fz_first[k] = fz_cur[k]
            else:
                for k in range(N):
                    dtau[i,j,k] -= (ft_cur[k] - ft_prev[k]); dsx[i,j,k] -= (fx_cur[k] - fx_prev[k])
                    dsy[i,j,k] -= (fy_cur[k] - fy_prev[k]); dsz[i,j,k] -= (fz_cur[k] - fz_prev[k])
            if j == N - 1:
                for k in range(N):
                    dtau[i,0,k] -= (ft_first[k] - ft_cur[k]); dsx[i,0,k] -= (fx_first[k] - fx_cur[k])
                    dsy[i,0,k] -= (fy_first[k] - fy_cur[k]); dsz[i,0,k] -= (fz_first[k] - fz_cur[k])
            for k in range(N):
                ft_prev[k] = ft_cur[k]; fx_prev[k] = fx_cur[k]; fy_prev[k] = fy_cur[k]; fz_prev[k] = fz_cur[k]
                sp_c[k] = sp_p[k]; svx_c[k] = svx_p[k]; svy_c[k] = svy_p[k]; svz_c[k] = svz_p[k]


@njit(fastmath=True)
def _sweep_x_3d_nb(p, vx, vy, vz, dtau, dsx, dsy, dsz, inv_dx):
    N = p.shape[0]
    sp_c = np.empty(N, dtype=np.float64); sp_p = np.empty(N, dtype=np.float64); sp_0 = np.empty(N, dtype=np.float64)
    svx_c = np.empty(N, dtype=np.float64); svx_p = np.empty(N, dtype=np.float64); svx_0 = np.empty(N, dtype=np.float64)
    svy_c = np.empty(N, dtype=np.float64); svy_p = np.empty(N, dtype=np.float64); svy_0 = np.empty(N, dtype=np.float64)
    svz_c = np.empty(N, dtype=np.float64); svz_p = np.empty(N, dtype=np.float64); svz_0 = np.empty(N, dtype=np.float64)
    ft_prev = np.empty(N, dtype=np.float64); ft_cur = np.empty(N, dtype=np.float64); ft_first = np.empty(N, dtype=np.float64)
    fx_prev = np.empty(N, dtype=np.float64); fx_cur = np.empty(N, dtype=np.float64); fx_first = np.empty(N, dtype=np.float64)
    fy_prev = np.empty(N, dtype=np.float64); fy_cur = np.empty(N, dtype=np.float64); fy_first = np.empty(N, dtype=np.float64)
    fz_prev = np.empty(N, dtype=np.float64); fz_cur = np.empty(N, dtype=np.float64); fz_first = np.empty(N, dtype=np.float64)
    for j in range(N):
        for k in range(N):
            sp_0[k] = _minmod3(1.5*(p[0,j,k]-p[N-1,j,k]), 0.5*(p[1,j,k]-p[N-1,j,k]), 1.5*(p[1,j,k]-p[0,j,k]))
            svx_0[k] = _minmod3(1.5*(vx[0,j,k]-vx[N-1,j,k]), 0.5*(vx[1,j,k]-vx[N-1,j,k]), 1.5*(vx[1,j,k]-vx[0,j,k]))
            svy_0[k] = _minmod3(1.5*(vy[0,j,k]-vy[N-1,j,k]), 0.5*(vy[1,j,k]-vy[N-1,j,k]), 1.5*(vy[1,j,k]-vy[0,j,k]))
            svz_0[k] = _minmod3(1.5*(vz[0,j,k]-vz[N-1,j,k]), 0.5*(vz[1,j,k]-vz[N-1,j,k]), 1.5*(vz[1,j,k]-vz[0,j,k]))
            sp_c[k] = sp_0[k]; svx_c[k] = svx_0[k]; svy_c[k] = svy_0[k]; svz_c[k] = svz_0[k]
        for i in range(N):
            ip = i + 1 if i < N - 1 else 0; ip2 = ip + 1 if ip < N - 1 else 0
            if ip == 0:
                for k in range(N):
                    sp_p[k] = sp_0[k]; svx_p[k] = svx_0[k]; svy_p[k] = svy_0[k]; svz_p[k] = svz_0[k]
            else:
                for k in range(N):
                    sp_p[k] = _minmod3(1.5*(p[ip,j,k]-p[i,j,k]), 0.5*(p[ip2,j,k]-p[i,j,k]), 1.5*(p[ip2,j,k]-p[ip,j,k]))
                    svx_p[k] = _minmod3(1.5*(vx[ip,j,k]-vx[i,j,k]), 0.5*(vx[ip2,j,k]-vx[i,j,k]), 1.5*(vx[ip2,j,k]-vx[ip,j,k]))
                    svy_p[k] = _minmod3(1.5*(vy[ip,j,k]-vy[i,j,k]), 0.5*(vy[ip2,j,k]-vy[i,j,k]), 1.5*(vy[ip2,j,k]-vy[ip,j,k]))
                    svz_p[k] = _minmod3(1.5*(vz[ip,j,k]-vz[i,j,k]), 0.5*(vz[ip2,j,k]-vz[i,j,k]), 1.5*(vz[ip2,j,k]-vz[ip,j,k]))
            for k in range(N):
                pL = max(p[i,j,k] + 0.5*sp_c[k], 1e-18); pR = max(p[ip,j,k] - 0.5*sp_p[k], 1e-18)
                vxL = vx[i,j,k] + 0.5*svx_c[k]; vxR = vx[ip,j,k] - 0.5*svx_p[k]
                vyL = vy[i,j,k] + 0.5*svy_c[k]; vyR = vy[ip,j,k] - 0.5*svy_p[k]
                vzL = vz[i,j,k] + 0.5*svz_c[k]; vzR = vz[ip,j,k] - 0.5*svz_p[k]
                v2L = vxL*vxL + vyL*vyL + vzL*vzL
                if v2L > 0.99998:
                    sc = math.sqrt(0.99998 / v2L); vxL *= sc; vyL *= sc; vzL *= sc; v2L = 0.99998
                v2R = vxR*vxR + vyR*vyR + vzR*vzR
                if v2R > 0.99998:
                    sc = math.sqrt(0.99998 / v2R); vxR *= sc; vyR *= sc; vzR *= sc; v2R = 0.99998
                w4L = 4.0*pL/(1.0-v2L); w4R = 4.0*pR/(1.0-v2R)
                tL = w4L - pL; tR = w4R - pR
                sxL = w4L*vxL; sxR = w4R*vxR; syL = w4L*vyL; syR = w4R*vyR; szL = w4L*vzL; szR = w4R*vzR
                a = max(_char_max_3d(vxL, v2L), _char_max_3d(vxR, v2R))
                ft_cur[k] = (0.5*(sxL + sxR) - 0.5*a*(tR - tL)) * inv_dx
                fx_cur[k] = (0.5*(sxL*vxL + pL + sxR*vxR + pR) - 0.5*a*(sxR - sxL)) * inv_dx
                fy_cur[k] = (0.5*(syL*vxL + syR*vxR) - 0.5*a*(syR - syL)) * inv_dx
                fz_cur[k] = (0.5*(szL*vxL + szR*vxR) - 0.5*a*(szR - szL)) * inv_dx
            if i == 0:
                for k in range(N):
                    ft_first[k] = ft_cur[k]; fx_first[k] = fx_cur[k]; fy_first[k] = fy_cur[k]; fz_first[k] = fz_cur[k]
            else:
                for k in range(N):
                    dtau[i,j,k] -= (ft_cur[k] - ft_prev[k]); dsx[i,j,k] -= (fx_cur[k] - fx_prev[k])
                    dsy[i,j,k] -= (fy_cur[k] - fy_prev[k]); dsz[i,j,k] -= (fz_cur[k] - fz_prev[k])
            if i == N - 1:
                for k in range(N):
                    dtau[0,j,k] -= (ft_first[k] - ft_cur[k]); dsx[0,j,k] -= (fx_first[k] - fx_cur[k])
                    dsy[0,j,k] -= (fy_first[k] - fy_cur[k]); dsz[0,j,k] -= (fz_first[k] - fz_cur[k])
            for k in range(N):
                ft_prev[k] = ft_cur[k]; fx_prev[k] = fx_cur[k]; fy_prev[k] = fy_cur[k]; fz_prev[k] = fz_cur[k]
                sp_c[k] = sp_p[k]; svx_c[k] = svx_p[k]; svy_c[k] = svy_p[k]; svz_c[k] = svz_p[k]


@njit(fastmath=True)
def _scalar_coupling_3d_nb(phi, pi, p, vx, vy, vz, dphi, dpi, dtau, dsx, dsy, dsz,
                           inv_dx, eta, phi_b, M2, mu, lam, a0, da):
    N = phi.shape[0]
    inv_2dx = 0.5 * inv_dx; inv_dx2 = inv_dx * inv_dx
    for i in range(N):
        im = N - 1 if i == 0 else i - 1; ip = 0 if i == N - 1 else i + 1
        for j in range(N):
            jm = N - 1 if j == 0 else j - 1; jp = 0 if j == N - 1 else j + 1
            for k in range(N):
                km = N - 1 if k == 0 else k - 1; kp = 0 if k == N - 1 else k + 1
                ph = phi[i,j,k]; pv = pi[i,j,k]
                dpx = (phi[ip,j,k] - phi[im,j,k]) * inv_2dx
                dpy = (phi[i,jp,k] - phi[i,jm,k]) * inv_2dx
                dpz = (phi[i,j,kp] - phi[i,j,km]) * inv_2dx
                lap = (phi[ip,j,k]+phi[im,j,k]+phi[i,jp,k]+phi[i,jm,k]+phi[i,j,kp]+phi[i,j,km]-6.0*ph)*inv_dx2
                vxc = vx[i,j,k]; vyc = vy[i,j,k]; vzc = vz[i,j,k]
                v2 = min(vxc*vxc + vyc*vyc + vzc*vzc, 0.999998)
                gam = 1.0 / math.sqrt(1.0 - v2)
                u = ph / phi_b
                a_val = a0 - da*(3.0*u*u - 2.0*u*u*u)
                da_val = -da*(6.0*u - 6.0*u*u) / phi_b
                dV0_val = ph * (M2 - mu*ph + lam*ph*ph)
                C = eta * gam * (pv + vxc*dpx + vyc*dpy + vzc*dpz) - da_val * (p[i,j,k] / a_val)
                dphi[i,j,k] = pv; dpi[i,j,k] = lap - dV0_val - C
                dtau[i,j,k] += C * pv; dsx[i,j,k] -= C * dpx; dsy[i,j,k] -= C * dpy; dsz[i,j,k] -= C * dpz


@njit(fastmath=True)
def _rk2_combine_3d_nb(phi, pi, tau, sx, sy, sz, phi1, pi1, tau1, sx1, sy1, sz1,
                       dphi, dpi, dtau, dsx, dsy, dsz, dt, stage, scalar_active):
    N = tau.shape[0]
    if stage == 1:
        for i in range(N):
            for j in range(N):
                for k in range(N):
                    t1 = max(tau[i,j,k] + dt*dtau[i,j,k], 1e-12)
                    sxn = sx[i,j,k]+dt*dsx[i,j,k]; syn = sy[i,j,k]+dt*dsy[i,j,k]; szn = sz[i,j,k]+dt*dsz[i,j,k]
                    s2 = sxn*sxn + syn*syn + szn*szn; lim = 0.9999 * t1
                    if s2 > lim * lim:
                        sc = lim / math.sqrt(s2); sxn *= sc; syn *= sc; szn *= sc
                    tau1[i,j,k] = t1; sx1[i,j,k] = sxn; sy1[i,j,k] = syn; sz1[i,j,k] = szn
                    if scalar_active:
                        phi1[i,j,k] = phi[i,j,k] + dt*dphi[i,j,k]; pi1[i,j,k] = pi[i,j,k] + dt*dpi[i,j,k]
    else:
        for i in range(N):
            for j in range(N):
                for k in range(N):
                    t2 = max(0.5*(tau[i,j,k] + tau1[i,j,k] + dt*dtau[i,j,k]), 1e-12)
                    sxn = 0.5*(sx[i,j,k]+sx1[i,j,k]+dt*dsx[i,j,k])
                    syn = 0.5*(sy[i,j,k]+sy1[i,j,k]+dt*dsy[i,j,k])
                    szn = 0.5*(sz[i,j,k]+sz1[i,j,k]+dt*dsz[i,j,k])
                    s2 = sxn*sxn + syn*syn + szn*szn; lim = 0.9999 * t2
                    if s2 > lim * lim:
                        sc = lim / math.sqrt(s2); sxn *= sc; syn *= sc; szn *= sc
                    tau[i,j,k] = t2; sx[i,j,k] = sxn; sy[i,j,k] = syn; sz[i,j,k] = szn
                    if scalar_active:
                        phi[i,j,k] = 0.5*(phi[i,j,k] + phi1[i,j,k] + dt*dphi[i,j,k])
                        pi[i,j,k] = 0.5*(pi[i,j,k] + pi1[i,j,k] + dt*dpi[i,j,k])


@njit(fastmath=True)
def _gw_one_diag_nb(u, v, s, w, dt, inv_dx2):
    N = u.shape[0]
    for i in range(N):
        im = N - 1 if i == 0 else i - 1
        ip = 0 if i == N - 1 else i + 1
        for j in range(N):
            jm = N - 1 if j == 0 else j - 1
            jp = 0 if j == N - 1 else j + 1
            # k = 0
            l0 = (u[ip,j,0]+u[im,j,0]+u[i,jp,0]+u[i,jm,0]+u[i,j,1]+u[i,j,N-1]-6.0*u[i,j,0])*inv_dx2
            v[i,j,0] += dt * (l0 + s[i,j,0] * w[i,j,0])
            # k = 1 .. N-2 (branchless, auto-vectorized)
            for k in range(1, N - 1):
                lc = (u[ip,j,k]+u[im,j,k]+u[i,jp,k]+u[i,jm,k]+u[i,j,k+1]+u[i,j,k-1]-6.0*u[i,j,k])*inv_dx2
                v[i,j,k] += dt * (lc + s[i,j,k] * w[i,j,k])
            # k = N - 1
            ln = (u[ip,j,N-1]+u[im,j,N-1]+u[i,jp,N-1]+u[i,jm,N-1]+u[i,j,0]+u[i,j,N-2]-6.0*u[i,j,N-1])*inv_dx2
            v[i,j,N-1] += dt * (ln + s[i,j,N-1] * w[i,j,N-1])
    for i in range(N):
        for j in range(N):
            for k in range(N):
                u[i,j,k] += dt * v[i,j,k]


@njit(fastmath=True)
def _gw_one_off_nb(u, v, sa, wb, sb, wa, dt, inv_dx2):
    N = u.shape[0]
    for i in range(N):
        im = N - 1 if i == 0 else i - 1
        ip = 0 if i == N - 1 else i + 1
        for j in range(N):
            jm = N - 1 if j == 0 else j - 1
            jp = 0 if j == N - 1 else j + 1
            l0 = (u[ip,j,0]+u[im,j,0]+u[i,jp,0]+u[i,jm,0]+u[i,j,1]+u[i,j,N-1]-6.0*u[i,j,0])*inv_dx2
            v[i,j,0] += dt * (l0 + 0.5*(sa[i,j,0]*wb[i,j,0] + sb[i,j,0]*wa[i,j,0]))
            for k in range(1, N - 1):
                lc = (u[ip,j,k]+u[im,j,k]+u[i,jp,k]+u[i,jm,k]+u[i,j,k+1]+u[i,j,k-1]-6.0*u[i,j,k])*inv_dx2
                v[i,j,k] += dt * (lc + 0.5*(sa[i,j,k]*wb[i,j,k] + sb[i,j,k]*wa[i,j,k]))
            ln = (u[ip,j,N-1]+u[im,j,N-1]+u[i,jp,N-1]+u[i,jm,N-1]+u[i,j,0]+u[i,j,N-2]-6.0*u[i,j,N-1])*inv_dx2
            v[i,j,N-1] += dt * (ln + 0.5*(sa[i,j,N-1]*wb[i,j,N-1] + sb[i,j,N-1]*wa[i,j,N-1]))
    for i in range(N):
        for j in range(N):
            for k in range(N):
                u[i,j,k] += dt * v[i,j,k]


@njit(fastmath=True)
def _gw_leapfrog_3d_nb(uxx, uyy, uzz, uxy, uxz, uyz,
                       vxx, vyy, vzz, vxy, vxz, vyz,
                       sx, sy, sz, vx, vy, vz, dt, inv_dx2):
    _gw_one_diag_nb(uxx, vxx, sx, vx, dt, inv_dx2)
    _gw_one_diag_nb(uyy, vyy, sy, vy, dt, inv_dx2)
    _gw_one_diag_nb(uzz, vzz, sz, vz, dt, inv_dx2)
    _gw_one_off_nb(uxy, vxy, sx, vy, sy, vx, dt, inv_dx2)
    _gw_one_off_nb(uxz, vxz, sx, vz, sz, vx, dt, inv_dx2)
    _gw_one_off_nb(uyz, vyz, sy, vz, sz, vy, dt, inv_dx2)


@njit(fastmath=True)
def _diag_3d_nb(phi, pi, tau, p, vx, vy, vz, inv_dx,
                phi_b, M2, mu, lam, Vc, a0, da, scalar_active):
    N = tau.shape[0]; inv_2dx = 0.5 * inv_dx
    Ek = 0.0; Wsum = 0.0; Etot = 0.0; Ephi = 0.0; Vbrok = 0.0; v2_sum = 0.0
    for i in range(N):
        im = N - 1 if i == 0 else i - 1; ip = 0 if i == N - 1 else i + 1
        for j in range(N):
            jm = N - 1 if j == 0 else j - 1; jp = 0 if j == N - 1 else j + 1
            for k in range(N):
                km = N - 1 if k == 0 else k - 1; kp = 0 if k == N - 1 else k + 1
                pc = p[i,j,k]
                v2 = min(vx[i,j,k]**2 + vy[i,j,k]**2 + vz[i,j,k]**2, 0.999998)
                wc = 4.0 * pc
                Ek += wc * v2 / (1.0 - v2); Wsum += wc; v2_sum += v2
                if scalar_active:
                    ph = phi[i,j,k]; pv = pi[i,j,k]
                    dpx = (phi[ip,j,k]-phi[im,j,k])*inv_2dx
                    dpy = (phi[i,jp,k]-phi[i,jm,k])*inv_2dx
                    dpz = (phi[i,j,kp]-phi[i,j,km])*inv_2dx
                    V0 = 0.5*M2*ph*ph - (1.0/3.0)*mu*ph*ph*ph + 0.25*lam*ph*ph*ph*ph - Vc
                    ep = 0.5*pv*pv + 0.5*(dpx*dpx + dpy*dpy + dpz*dpz) + V0
                    Ephi += ep; Etot += tau[i,j,k] + ep
                    if ph >= 0.5 * phi_b: Vbrok += 1.0
                else:
                    Etot += tau[i,j,k]; Vbrok += 1.0
    N3 = float(N * N * N)
    return Ek / N3, Wsum / N3, Etot / N3, Ephi / N3, Vbrok / N3, v2_sum / N3


def _rhs_3d_numpy(phi, pi, tau, sx, sy, sz, dx, eta, bm, scalar_active):
    """Pure vectorized NumPy fallback for 3D Cartesian KT + KG RHS (for verify.py live tests)."""
    inv_dx = 1.0 / dx; inv_2dx = 0.5 * inv_dx; inv_dx2 = inv_dx * inv_dx
    t = np.maximum(tau, 1e-12)
    s2 = sx*sx + sy*sy + sz*sz
    lim = 0.99999 * t
    m = s2 > lim*lim
    if np.any(m):
        sc = lim[m] / np.sqrt(s2[m])
        sx = sx.copy(); sy = sy.copy(); sz = sz.copy()
        sx[m] *= sc; sy[m] *= sc; sz[m] *= sc
        s2 = sx*sx + sy*sy + sz*sz
    p = np.maximum((-t + np.sqrt(np.maximum(4.0*t*t - 3.0*s2, 0.0))) / 3.0, 1e-18)
    inv_tp = 1.0 / (t + p)
    vx = sx * inv_tp; vy = sy * inv_tp; vz = sz * inv_tp

    dtau = np.zeros_like(tau); dsx = np.zeros_like(sx); dsy = np.zeros_like(sy); dsz = np.zeros_like(sz)
    for ax in (0, 1, 2):
        pm = np.roll(p, 1, axis=ax); pp = np.roll(p, -1, axis=ax)
        vxm = np.roll(vx, 1, axis=ax); vxp = np.roll(vx, -1, axis=ax)
        vym = np.roll(vy, 1, axis=ax); vyp = np.roll(vy, -1, axis=ax)
        vzm = np.roll(vz, 1, axis=ax); vzp = np.roll(vz, -1, axis=ax)
        sp = _minmod3_np(1.5*(p-pm), 0.5*(pp-pm), 1.5*(pp-p))
        svx = _minmod3_np(1.5*(vx-vxm), 0.5*(vxp-vxm), 1.5*(vxp-vx))
        svy = _minmod3_np(1.5*(vy-vym), 0.5*(vyp-vym), 1.5*(vyp-vy))
        svz = _minmod3_np(1.5*(vz-vzm), 0.5*(vzp-vzm), 1.5*(vzp-vz))
        pL = np.maximum(p + 0.5*sp, 1e-18); pR = np.maximum(pp - 0.5*np.roll(sp, -1, axis=ax), 1e-18)
        vxL = vx + 0.5*svx; vxR = vxp - 0.5*np.roll(svx, -1, axis=ax)
        vyL = vy + 0.5*svy; vyR = vyp - 0.5*np.roll(svy, -1, axis=ax)
        vzL = vz + 0.5*svz; vzR = vzp - 0.5*np.roll(svz, -1, axis=ax)
        v2L = np.minimum(vxL*vxL+vyL*vyL+vzL*vzL, 0.99998); v2R = np.minimum(vxR*vxR+vyR*vyR+vzR*vzR, 0.99998)
        w4L = 4.0*pL/(1.0-v2L); w4R = 4.0*pR/(1.0-v2R)
        tL = w4L - pL; tR = w4R - pR
        sxL = w4L*vxL; sxR = w4R*vxR; syL = w4L*vyL; syR = w4R*vyR; szL = w4L*vzL; szR = w4R*vzR
        vdL = (vxL, vyL, vzL)[ax]; vdR = (vxR, vyR, vzR)[ax]
        sdL = (sxL, syL, szL)[ax]; sdR = (sxR, syR, szR)[ax]
        a = np.maximum(_char_max_np(vdL, v2L), _char_max_np(vdR, v2R))
        ft = 0.5*(sdL + sdR) - 0.5*a*(tR - tL)
        fx = 0.5*(sxL*vdL + sxR*vdR + (pL+pR if ax == 0 else 0.0)) - 0.5*a*(sxR - sxL)
        fy = 0.5*(syL*vdL + syR*vdR + (pL+pR if ax == 1 else 0.0)) - 0.5*a*(syR - syL)
        fz = 0.5*(szL*vdL + szR*vdR + (pL+pR if ax == 2 else 0.0)) - 0.5*a*(szR - szL)
        dtau -= (ft - np.roll(ft, 1, axis=ax)) * inv_dx
        dsx -= (fx - np.roll(fx, 1, axis=ax)) * inv_dx
        dsy -= (fy - np.roll(fy, 1, axis=ax)) * inv_dx
        dsz -= (fz - np.roll(fz, 1, axis=ax)) * inv_dx

    if scalar_active:
        dpx = (np.roll(phi, -1, axis=0) - np.roll(phi, 1, axis=0)) * inv_2dx
        dpy = (np.roll(phi, -1, axis=1) - np.roll(phi, 1, axis=1)) * inv_2dx
        dpz = (np.roll(phi, -1, axis=2) - np.roll(phi, 1, axis=2)) * inv_2dx
        lap = (np.roll(phi, -1, axis=0) + np.roll(phi, 1, axis=0)
               + np.roll(phi, -1, axis=1) + np.roll(phi, 1, axis=1)
               + np.roll(phi, -1, axis=2) + np.roll(phi, 1, axis=2) - 6.0*phi) * inv_dx2
        gam = 1.0 / np.sqrt(np.maximum(1.0 - vx*vx - vy*vy - vz*vz, 1e-6))
        u = phi / bm.phi_b
        a_val = bm.a0 - bm.da*(3.0*u*u - 2.0*u*u*u)
        da_val = -bm.da*(6.0*u - 6.0*u*u) / bm.phi_b
        dV0_val = phi * (bm.M2 - bm.mu*phi + bm.lam*phi*phi)
        C = eta * gam * (pi + vx*dpx + vy*dpy + vz*dpz) - da_val * (p / a_val)
        return pi, lap - dV0_val - C, dtau + C*pi, dsx - C*dpx, dsy - C*dpy, dsz - C*dpz
    return None, None, dtau, dsx, dsy, dsz


def _build_kgrid_3d(N, dx):
    kf = np.fft.fftfreq(N, d=dx) * 2.0 * math.pi
    kr = np.fft.rfftfreq(N, d=dx) * 2.0 * math.pi
    KX, KY, KZ = np.meshgrid(kf, kf, kr, indexing='ij')
    K2_eff = (4.0 / (dx * dx)) * (np.sin(0.5*KX*dx)**2 + np.sin(0.5*KY*dx)**2 + np.sin(0.5*KZ*dx)**2)
    K2 = KX*KX + KY*KY + KZ*KZ
    Kn = np.sqrt(np.where(K2 > 0.0, K2, 1.0))
    kx = KX / Kn; ky = KY / Kn; kz = KZ / Kn
    wt = np.full(KZ.shape, 2.0, dtype=np.float64)
    wt[:, :, 0] = 1.0
    if N % 2 == 0: wt[:, :, -1] = 1.0
    return kx, ky, kz, K2_eff, wt


def measure_gw_and_vort_3d(uxx, uyy, uzz, uxy, uxz, uyz,
                           vxx, vyy, vzz, vxy, vxz, vyz,
                           vx, vy, vz, dx, e0_init, R_star, kgrid=None):
    N = uxx.shape[0]
    if kgrid is None:
        kx, ky, kz, K2_eff, wt = _build_kgrid_3d(N, dx)
    else:
        kx, ky, kz, K2_eff, wt = kgrid

    def tt_norm2(txx, tyy, tzz, txy, txz, tyz):
        Txx = np.fft.rfftn(txx); Tyy = np.fft.rfftn(tyy); Tzz = np.fft.rfftn(tzz)
        Txy = np.fft.rfftn(txy); Txz = np.fft.rfftn(txz); Tyz = np.fft.rfftn(tyz)
        kTx = kx*Txx + ky*Txy + kz*Txz; kTy = kx*Txy + ky*Tyy + kz*Tyz; kTz = kx*Txz + ky*Tyz + kz*Tzz
        kkT = kx*kTx + ky*kTy + kz*kTz
        Uxx = Txx - 2.0*kx*kTx + kx*kx*kkT; Uyy = Tyy - 2.0*ky*kTy + ky*ky*kkT; Uzz = Tzz - 2.0*kz*kTz + kz*kz*kkT
        Uxy = Txy - kx*kTy - ky*kTx + kx*ky*kkT; Uxz = Txz - kx*kTz - kz*kTx + kx*kz*kkT; Uyz = Tyz - ky*kTz - kz*kTy + ky*kz*kkT
        trU = Uxx + Uyy + Uzz
        TTxx = Uxx - 0.5*(1.0-kx*kx)*trU; TTyy = Uyy - 0.5*(1.0-ky*ky)*trU; TTzz = Uzz - 0.5*(1.0-kz*kz)*trU
        TTxy = Uxy + 0.5*kx*ky*trU; TTxz = Uxz + 0.5*kx*kz*trU; TTyz = Uyz + 0.5*ky*kz*trU
        n2 = (TTxx.real**2 + TTxx.imag**2 + TTyy.real**2 + TTyy.imag**2 + TTzz.real**2 + TTzz.imag**2
              + 2.0*(TTxy.real**2 + TTxy.imag**2 + TTxz.real**2 + TTxz.imag**2 + TTyz.real**2 + TTyz.imag**2))
        n2[0, 0, 0] = 0.0
        return n2

    n2_v = tt_norm2(vxx, vyy, vzz, vxy, vxz, vyz)
    n2_u = tt_norm2(uxx, uyy, uzz, uxy, uxz, uyz)
    N6 = float(N) ** 6
    gw_avg = float(np.sum(wt * 0.5 * (n2_v + K2_eff * n2_u))) / N6
    Q_gw = (3.0 / (e0_init * e0_init * R_star)) * gw_avg

    Vx = np.fft.rfftn(vx); Vy = np.fft.rfftn(vy); Vz = np.fft.rfftn(vz)
    kdotV = kx*Vx + ky*Vy + kz*Vz
    Vpx = Vx - kx*kdotV; Vpy = Vy - ky*kdotV; Vpz = Vz - kz*kdotV
    vp2 = Vpx.real**2 + Vpx.imag**2 + Vpy.real**2 + Vpy.imag**2 + Vpz.real**2 + Vpz.imag**2
    vp2[0, 0, 0] = 0.0
    vperp2 = float(np.sum(wt * vp2)) / N6
    return Q_gw, vperp2


def make_bubbles_3d(L, Nb=4, seed=42):
    rng = np.random.default_rng(seed)
    if Nb == 8:
        pts = []; cell = L / 2.0
        for ix in range(2):
            for iy in range(2):
                for iz in range(2):
                    j = rng.uniform(-0.22 * cell, 0.22 * cell, size=3)
                    pts.append((((ix+0.5)*cell + j[0]) % L, ((iy+0.5)*cell + j[1]) % L, ((iz+0.5)*cell + j[2]) % L))
        return pts
    elif Nb == 4:
        base = [(0.0, 0.0, 0.0), (0.0, 0.5, 0.5), (0.5, 0.0, 0.5), (0.5, 0.5, 0.0)]
        pts = []
        for bx, by, bz in base:
            j = rng.uniform(-0.10, 0.10, size=3)
            pts.append((((bx+0.25+j[0]) % 1.0)*L, ((by+0.25+j[1]) % 1.0)*L, ((bz+0.25+j[2]) % 1.0)*L))
        return pts
    pts = []
    min_d = 0.45 * L / (Nb ** (1.0 / 3.0))
    while len(pts) < Nb:
        c = rng.uniform(0.0, L, size=3)
        ok = True
        for q in pts:
            d = np.abs(c - np.array(q)); d = np.minimum(d, L - d)
            if np.linalg.norm(d) < min_d:
                ok = False; break
        if ok: pts.append(tuple(c))
    return pts


def run_3d_cartesian(bm, alpha_N, eta, N=160, dx=2.0, dt=0.4, Nb=4, seed=42,
                     t_fin_over_Rstar=5.8333, diag_every=40, R0=15.0,
                     save_series=False, use_numba=True):
    L = N * dx
    R_star = L / (Nb ** (1.0 / 3.0))
    t_fin = t_fin_over_Rstar * R_star
    nsteps = int(round(t_fin / dt))
    inv_dx = 1.0 / dx; inv_dx2 = inv_dx * inv_dx

    Tn = bm.Tn_from_alpha(alpha_N)
    tauN = 3.0 * bm.a0 * Tn**4

    tau = np.full((N, N, N), tauN, dtype=np.float64)
    sx = np.zeros((N, N, N), dtype=np.float64)
    sy = np.zeros((N, N, N), dtype=np.float64)
    sz = np.zeros((N, N, N), dtype=np.float64)
    phi = np.zeros((N, N, N), dtype=np.float64)
    pi = np.zeros((N, N, N), dtype=np.float64)

    coords = (np.arange(N, dtype=np.float64) + 0.5) * dx
    bubbles = make_bubbles_3d(L, Nb=Nb, seed=seed)
    for bx, by, bz in bubbles:
        dxp = np.abs(coords - bx); dxp = np.minimum(dxp, L - dxp)
        dyp = np.abs(coords - by); dyp = np.minimum(dyp, L - dyp)
        dzp = np.abs(coords - bz); dzp = np.minimum(dzp, L - dzp)
        r2 = dxp[:, None, None]**2 + dyp[None, :, None]**2 + dzp[None, None, :]**2
        phi = np.maximum(phi, bm.phi_b * np.exp(-0.5 * r2 / (R0 * R0)))

    do_nb = use_numba and HAS_NUMBA
    if do_nb:
        p = np.empty_like(tau); vx = np.empty_like(tau); vy = np.empty_like(tau); vz = np.empty_like(tau)
        phi1 = np.empty_like(phi); pi1 = np.empty_like(pi)
        tau1 = np.empty_like(tau); sx1 = np.empty_like(sx); sy1 = np.empty_like(sy); sz1 = np.empty_like(sz)
        dphi = np.empty_like(phi); dpi = np.empty_like(pi)
        dtau = np.empty_like(tau); dsx = np.empty_like(sx); dsy = np.empty_like(sy); dsz = np.empty_like(sz)

    gw_dtype = np.float32 if N >= 96 else np.float64
    uxx = np.zeros((N, N, N), dtype=gw_dtype); uyy = np.zeros((N, N, N), dtype=gw_dtype); uzz = np.zeros((N, N, N), dtype=gw_dtype)
    uxy = np.zeros((N, N, N), dtype=gw_dtype); uxz = np.zeros((N, N, N), dtype=gw_dtype); uyz = np.zeros((N, N, N), dtype=gw_dtype)
    vxx = np.zeros((N, N, N), dtype=gw_dtype); vyy = np.zeros((N, N, N), dtype=gw_dtype); vzz = np.zeros((N, N, N), dtype=gw_dtype)
    vxy = np.zeros((N, N, N), dtype=gw_dtype); vxz = np.zeros((N, N, N), dtype=gw_dtype); vyz = np.zeros((N, N, N), dtype=gw_dtype)

    kgrid = _build_kgrid_3d(N, dx)
    scalar_active = True
    t_cmp = None; e0_init = None
    ts = []; Qs = []; Ufs = []; Ks = []; v2s = []; vperp2s = []; Ets = []; fbs = []

    for step in range(nsteps + 1):
        t_cur = step * dt
        if do_nb:
            _recover_prim_3d_nb(tau, sx, sy, sz, p, vx, vy, vz)
        else:
            t_ = np.maximum(tau, 1e-12); s2_ = sx*sx + sy*sy + sz*sz
            p = np.maximum((-t_ + np.sqrt(np.maximum(4.0*t_*t_ - 3.0*s2_, 0.0))) / 3.0, 1e-18)
            itp = 1.0 / (t_ + p); vx = sx*itp; vy = sy*itp; vz = sz*itp

        if step % diag_every == 0 or step == nsteps:
            if do_nb:
                Ek, Wsum, Etot, Ephi, fb, v2_m = _diag_3d_nb(
                    phi, pi, tau, p, vx, vy, vz, inv_dx,
                    bm.phi_b, bm.M2, bm.mu, bm.lam, bm.Vc, bm.a0, bm.da, scalar_active
                )
            else:
                v2 = np.minimum(vx*vx + vy*vy + vz*vz, 0.999998)
                wc = 4.0 * p
                Ek = float(np.mean(wc * v2 / (1.0 - v2)))
                Wsum = float(np.mean(wc)); v2_m = float(np.mean(v2))
                if scalar_active:
                    dpx = (np.roll(phi, -1, 0) - np.roll(phi, 1, 0)) / (2.0*dx)
                    dpy = (np.roll(phi, -1, 1) - np.roll(phi, 1, 1)) / (2.0*dx)
                    dpz = (np.roll(phi, -1, 2) - np.roll(phi, 1, 2)) / (2.0*dx)
                    ep = 0.5*pi*pi + 0.5*(dpx*dpx + dpy*dpy + dpz*dpz) + bm.V0(phi)
                    Ephi = float(np.mean(ep)); Etot = float(np.mean(tau + ep))
                    fb = float(np.mean(phi >= 0.5*bm.phi_b))
                else:
                    Ephi = 0.0; Etot = float(np.mean(tau)); fb = 1.0
            if e0_init is None: e0_init = Etot
            if scalar_active and fb >= 0.9999 and Ephi < 1e-4 * Etot:
                scalar_active = False; phi[:] = bm.phi_b; pi[:] = 0.0
            if t_cmp is None and fb >= 0.99: t_cmp = t_cur
            Uf = math.sqrt(Ek / max(Wsum, 1e-30))
            K_frac = Ek / e0_init
            Q_gw, vperp2 = measure_gw_and_vort_3d(
                uxx, uyy, uzz, uxy, uxz, uyz, vxx, vyy, vzz, vxy, vxz, vyz,
                vx, vy, vz, dx, e0_init, R_star, kgrid=kgrid
            )
            ts.append(t_cur); Qs.append(Q_gw); Ufs.append(Uf); Ks.append(K_frac)
            v2s.append(v2_m); vperp2s.append(vperp2); Ets.append(Etot); fbs.append(fb)

        if step < nsteps:
            if do_nb:
                _gw_leapfrog_3d_nb(uxx, uyy, uzz, uxy, uxz, uyz,
                                   vxx, vyy, vzz, vxy, vxz, vyz,
                                   sx, sy, sz, vx, vy, vz, dt, inv_dx2)
                _sweep_z_3d_nb(p, vx, vy, vz, dtau, dsx, dsy, dsz, inv_dx)
                _sweep_y_3d_nb(p, vx, vy, vz, dtau, dsx, dsy, dsz, inv_dx)
                _sweep_x_3d_nb(p, vx, vy, vz, dtau, dsx, dsy, dsz, inv_dx)
                if scalar_active:
                    _scalar_coupling_3d_nb(phi, pi, p, vx, vy, vz, dphi, dpi, dtau, dsx, dsy, dsz,
                                           inv_dx, eta, bm.phi_b, bm.M2, bm.mu, bm.lam, bm.a0, bm.da)
                _rk2_combine_3d_nb(phi, pi, tau, sx, sy, sz, phi1, pi1, tau1, sx1, sy1, sz1,
                                   dphi, dpi, dtau, dsx, dsy, dsz, dt, 1, scalar_active)
                _recover_prim_3d_nb(tau1, sx1, sy1, sz1, p, vx, vy, vz)
                _sweep_z_3d_nb(p, vx, vy, vz, dtau, dsx, dsy, dsz, inv_dx)
                _sweep_y_3d_nb(p, vx, vy, vz, dtau, dsx, dsy, dsz, inv_dx)
                _sweep_x_3d_nb(p, vx, vy, vz, dtau, dsx, dsy, dsz, inv_dx)
                if scalar_active:
                    _scalar_coupling_3d_nb(phi1, pi1, p, vx, vy, vz, dphi, dpi, dtau, dsx, dsy, dsz,
                                           inv_dx, eta, bm.phi_b, bm.M2, bm.mu, bm.lam, bm.a0, bm.da)
                _rk2_combine_3d_nb(phi, pi, tau, sx, sy, sz, phi1, pi1, tau1, sx1, sy1, sz1,
                                   dphi, dpi, dtau, dsx, dsy, dsz, dt, 2, scalar_active)
            else:
                def lap3(f):
                    return (np.roll(f,-1,0)+np.roll(f,1,0)+np.roll(f,-1,1)+np.roll(f,1,1)+np.roll(f,-1,2)+np.roll(f,1,2)-6.0*f)*inv_dx2
                vxx += dt*(lap3(uxx) + sx*vx); vyy += dt*(lap3(uyy) + sy*vy); vzz += dt*(lap3(uzz) + sz*vz)
                vxy += dt*(lap3(uxy) + 0.5*(sx*vy+sy*vx)); vxz += dt*(lap3(uxz) + 0.5*(sx*vz+sz*vx)); vyz += dt*(lap3(uyz) + 0.5*(sy*vz+sz*vy))
                uxx += dt*vxx; uyy += dt*vyy; uzz += dt*vzz; uxy += dt*vxy; uxz += dt*vxz; uyz += dt*vyz
                dph, dpi_, dta, dsx_, dsy_, dsz_ = _rhs_3d_numpy(phi, pi, tau, sx, sy, sz, dx, eta, bm, scalar_active)
                tau1 = np.maximum(tau+dt*dta, 1e-12); sx1 = sx+dt*dsx_; sy1 = sy+dt*dsy_; sz1 = sz+dt*dsz_
                phi1 = phi+dt*dph if scalar_active else phi; pi1 = pi+dt*dpi_ if scalar_active else pi
                dph2, dpi2, dta2, dsx2, dsy2, dsz2 = _rhs_3d_numpy(phi1, pi1, tau1, sx1, sy1, sz1, dx, eta, bm, scalar_active)
                tau = np.maximum(0.5*(tau+tau1+dt*dta2), 1e-12)
                sx = 0.5*(sx+sx1+dt*dsx2); sy = 0.5*(sy+sy1+dt*dsy2); sz = 0.5*(sz+sz1+dt*dsz2)
                if scalar_active:
                    phi = 0.5*(phi+phi1+dt*dph2); pi = 0.5*(pi+pi1+dt*dpi2)

    ts = np.array(ts); Qs = np.array(Qs); Ufs = np.array(Ufs); Ks = np.array(Ks)
    v2s = np.array(v2s); vperp2s = np.array(vperp2s); Ets = np.array(Ets)
    dE_rel = float(np.max(np.abs(Ets - Ets[0])) / Ets[0])
    win = ts >= (t_fin - 2.0 * R_star)
    if np.sum(win) < 3:
        win = ts >= (0.6 * t_fin)
    Q_over_t_chw = float(np.mean(Qs[win] / np.maximum(ts[win], 1e-12)))
    slope_Q = float(np.polyfit(ts[win], Qs[win], 1)[0])
    K_rms = float(np.sqrt(np.mean(Ks[win]**2)))
    Uf_max = float(np.max(Ufs))
    vperp_ratio = float(np.max(vperp2s) / max(np.max(v2s), 1e-30))
    out = dict(
        geometry="3d_cartesian", alpha_N=alpha_N, eta=eta,
        N=N, dx=dx, dt=dt, L=L, Nb=Nb, seed=seed, R_star=R_star, R_star_over_lw=R_star / bm.lw,
        t_fin=t_fin, t_cmp=t_cmp, dE_rel=dE_rel, Uf_max=Uf_max, K_max=float(np.max(Ks)), K_rms=K_rms,
        vperp2_max=float(np.max(vperp2s)), v2_max=float(np.max(v2s)),
        vperp_ratio=vperp_ratio, Q_over_t_chw=Q_over_t_chw, slope_Q=slope_Q,
        om_til_slope=slope_Q / max(3.0 * K_rms * K_rms, 1e-30),
        om_til_chw=Q_over_t_chw / max(3.0 * (4.0/3.0)**2 * Uf_max**4, 1e-30),
        Q_end=float(Qs[-1]),
    )
    if save_series:
        out['ts'] = ts.tolist(); out['Qs'] = Qs.tolist(); out['Ufs'] = Ufs.tolist()
        out['Ks'] = Ks.tolist(); out['fbs'] = fbs; out['vperp2s'] = vperp2s.tolist()
    return out


def main():
    ap = argparse.ArgumentParser(description="Run 3D axisymmetric or 3D Cartesian scalar-fluid + GW simulation.")
    ap.add_argument("--geom", choices=["axisym", "cartesian"], default="axisym")
    ap.add_argument("--alpha", type=float, required=True)
    ap.add_argument("--xiw", type=float, required=True)
    ap.add_argument("--eta", type=float, default=None)
    ap.add_argument("--dr", type=float, default=1.5)
    ap.add_argument("--Rcyl", type=float, default=261.0)
    ap.add_argument("--Lz", type=float, default=1044.0)
    ap.add_argument("--N", type=int, default=160)
    ap.add_argument("--dx", type=float, default=2.0)
    ap.add_argument("--Nb", type=int, default=4)
    ap.add_argument("--tfin", type=float, default=2800.0)
    ap.add_argument("--no-numba", action="store_true")
    ap.add_argument("--out", type=str, default=None)
    args = ap.parse_args()

    bm = BagModel()
    eta = args.eta if args.eta is not None else bm.eta_for_point(args.alpha, args.xiw)[0]
    t0 = time.time()
    if args.geom == "axisym":
        dt = 0.2 * args.dr
        res = run_3d_axisymmetric(bm, args.alpha, eta, R_cyl=args.Rcyl, Lz=args.Lz, dr=args.dr, dz=args.dr,
                                  dt=dt, t_fin=args.tfin, gw_every=max(1, int(round(1.5/dt))),
                                  diag_every=max(1, int(round(8.0/dt))), save_series=True,
                                  use_numba=not args.no_numba)
    else:
        dt = 0.2 * args.dx
        res = run_3d_cartesian(bm, args.alpha, eta, N=args.N, dx=args.dx, dt=dt, Nb=args.Nb,
                               save_series=True, use_numba=not args.no_numba)
    res["xi_w"] = args.xiw
    res["elapsed_s"] = time.time() - t0
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w") as f:
            json.dump(res, f, indent=2)
    print(f"3D-{args.geom} aN={args.alpha:.2f} xw={args.xiw:.2f}: R*={res['R_star']:.1f} "
          f"Ufm={res['Uf_max']:.3f} Q/t={res['Q_over_t_chw']:.3e} dQ/dt={res['slope_Q']:.3e} "
          f"vperp={res['vperp_ratio']:.4f} dE={res['dE_rel']:.1e} ({res['elapsed_s']:.1f}s)")


if __name__ == "__main__":
    main()
