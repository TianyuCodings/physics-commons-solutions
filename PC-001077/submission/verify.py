#!/usr/bin/env python3
r"""
Standalone Verification Script for Physics Commons Problem PC-1077 (PC-001077):
  Temperature extent of a pairing pseudogap across the strongly interacting BCS-BEC crossover

Implements a self-contained, analytic-continuation-free, direct real-frequency Keldysh
self-consistent Luttinger-Ward (GG)G solver (alongside direct real-frequency (G0G0)G and
(G0G0)G0 comparison schemes), exact analytical 3D broadened non-pairing DOS reference
theorems, and exact 3D classical (Lambert-W) / quantum Saha + Beth-Uhlenbeck dimer
dissociation equilibrium.

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access.
Expected runtime: ~65-110 seconds (uses multiprocessing with single-threaded BLAS).
Exits 0 if all analytical, convergence, sum-rule, benchmark, and physics assertions pass.
"""

import os
# Prevent BLAS/OpenMP oversubscription across worker processes before importing numpy/scipy
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.fft import rfft, irfft, fft, ifft, next_fast_len
from scipy.optimize import brentq, least_squares
from scipy.special import lambertw, erfcx


# =============================================================================
# 1. Analytical 3D Non-Pairing Broadened DOS & Saha / Beth-Uhlenbeck Functions
# =============================================================================

def fermi(x):
    out = np.empty_like(x, dtype=np.float64)
    pos = x >= 0
    ex = np.exp(-x[pos])
    out[pos] = ex / (1.0 + ex)
    exn = np.exp(x[~pos])
    out[~pos] = 1.0 / (1.0 + exn)
    return out


def bose_single(x):
    out = np.empty_like(x, dtype=np.float64)
    pos = x > 0
    xp = x[pos]
    bp = np.empty_like(xp)
    sp = xp < 1e-4
    bp[sp] = 1.0 / np.expm1(xp[sp])
    ep = np.exp(-xp[~sp])
    bp[~sp] = ep / (1.0 - ep)
    out[pos] = bp

    xn = x[~pos]
    bn = np.empty_like(xn)
    sn = xn > -1e-4
    bn[sn] = 1.0 / np.expm1(xn[sn])
    bn[~sn] = -1.0 / (1.0 - np.exp(xn[~sn]))
    out[~pos] = bn
    return out


def bose_avg_segment(wa, wb):
    """Exact segment average (1/(wb - wa)) int_{wa}^{wb} b(w) dw on same side of w=0."""
    def antideriv(w):
        out = np.empty_like(w, dtype=np.float64)
        pos = w > 0
        wp = w[pos]
        ap = np.empty_like(wp)
        small = wp < 30.0
        ap[small] = np.log(-np.expm1(-wp[small]))
        ap[~small] = -np.exp(-wp[~small])
        out[pos] = ap

        wn = w[~pos]
        an = np.empty_like(wn)
        smalln = wn > -30.0
        an[smalln] = np.log(np.expm1(-wn[smalln]))
        an[~smalln] = -wn[~smalln] - np.exp(wn[~smalln])
        out[~pos] = an
        return out

    dw_seg = wb - wa
    small = np.abs(dw_seg) < 1e-6 * np.maximum(np.abs(wa), 1e-12)
    wmid = 0.5 * (wa + wb)
    out = np.empty_like(wa, dtype=np.float64)
    if np.any(small):
        out[small] = bose_single(wmid[small])
    ns = ~small
    if np.any(ns):
        out[ns] = (antideriv(wb[ns]) - antideriv(wa[ns])) / dw_seg[ns]
    return out


def polylog_32(x, sign=-1):
    if sign == 1 and x >= 1.0:
        return 2.6123753486854883
    if x <= 0.0:
        return 0.0
    u = np.linspace(0.0, 8.0, 4001)
    xe = x * np.exp(-(u * u))
    return float((4.0 / np.sqrt(np.pi)) * np.trapezoid((u * u) * xe / (1.0 - sign * xe), u))


def saha_classical_T_diss(v, f_dimer=0.5):
    """Exact Lambert-W 3D classical Saha dissociation temperature T/T_F."""
    v = np.asarray(v, dtype=np.float64)
    pref = (3.0 * np.sqrt(np.pi)) / (8.0 * np.sqrt(2.0))
    rhs = (4.0 * v * v / 3.0) * (pref * f_dimer / ((1.0 - f_dimer) ** 2)) ** (2.0 / 3.0)
    u = np.real(lambertw(rhs))
    return (4.0 * v * v) / (3.0 * u)


def saha_quantum_dimer_fraction(v, T_TF):
    """Exact 3D quantum ideal atom-dimer equilibrium dimer fraction 2 n_d / n."""
    bEb = 2.0 * v * v / T_TF
    target = 4.0 / (3.0 * np.sqrt(np.pi) * (T_TF ** 1.5))
    bmu_max = -0.5 * bEb
    n_f_max = polylog_32(np.exp(bmu_max), sign=-1)
    n_b_max = (2.0 ** 1.5) * 2.6123753486854883
    if n_f_max + n_b_max < target:
        return (target - n_f_max) / target, bmu_max, 0.0, True

    def resid(bmu):
        return polylog_32(np.exp(bmu), -1) + (2.0 ** 1.5) * polylog_32(np.exp(2.0 * bmu + bEb), +1) - target

    bmu_lo = bmu_max - 20.0
    while resid(bmu_lo) > 0:
        bmu_lo -= 20.0
    bmu = brentq(resid, bmu_lo, bmu_max, xtol=1e-10)
    nf = polylog_32(np.exp(bmu), -1)
    return 1.0 - nf / target, bmu, 2.0 * bmu + bEb, False


def saha_quantum_T_diss(v, f_dimer=0.5):
    t_cl = float(saha_classical_T_diss(v, f_dimer))
    lo, hi = max(0.05, 0.2 * t_cl), max(5.0, 3.0 * t_cl)
    return float(brentq(lambda T: saha_quantum_dimer_fraction(v, T)[0] - f_dimer, lo, hi, xtol=1e-5))


def beth_uhlenbeck_b2(v, T_TF):
    """Exact Beth-Uhlenbeck second virial coefficient b_2(T, a) in 3D."""
    x = abs(v) * np.sqrt(2.0 / T_TF)
    if v >= 0.0:
        b2_bound = (1.0 / np.sqrt(2.0)) * np.exp(min(x * x, 500.0))
        b2_scatt = -(1.0 / (2.0 * np.sqrt(2.0))) * float(erfcx(x))
        return b2_bound + b2_scatt, b2_bound, b2_scatt
    b2_scatt = +(1.0 / (2.0 * np.sqrt(2.0))) * float(erfcx(x))
    return b2_scatt, 0.0, b2_scatt


# =============================================================================
# 2. Direct Real-Frequency Keldysh Luttinger-Ward (GG)G / (G0G0)G / (G0G0)G0
#    Units: hbar = k_B = 2m = T = 1 (m = 1/2, beta = 1, E_F = T_F = k_F^2)
# =============================================================================

def hilbert_kk_fft(im_f, dw, tail_type=None, omega=None):
    N = im_f.shape[-1]
    M = next_fast_len(2 * N)
    d = np.arange(1, N, dtype=np.float64)
    K_pos = np.empty_like(d)
    K_pos[0] = 2.0 * np.log(2.0)
    d2 = d[1:]
    invd = 1.0 / d2
    K_pos[1:] = (d2 + 1.0) * np.log1p(invd) + (d2 - 1.0) * np.log1p(-invd)

    h = np.zeros(M, dtype=np.float64)
    h[1:N] = -K_pos / np.pi
    h[M - N + 1:M] = +K_pos[::-1] / np.pi

    re_f = irfft(rfft(im_f, n=M, axis=-1) * rfft(h), n=M, axis=-1)[..., :N]

    if tail_type == "fermion_sqrt" and omega is not None:
        w_max = omega[-1]
        if w_max > 0:
            c = np.mean(im_f[..., -5:] * np.sqrt(omega[-5:])[None, :], axis=-1)
            swm = np.sqrt(w_max)
            tail = np.zeros_like(omega)
            pos = (omega > 1e-12) & (omega < w_max - 0.25 * dw)
            sw = np.sqrt(omega[pos])
            tail[pos] = (1.0 / (np.pi * sw)) * np.log((swm + sw) / (swm - sw))
            tail[np.abs(omega) <= 1e-12] = 2.0 / (np.pi * swm)
            neg = omega < -1e-12
            swn = np.sqrt(-omega[neg])
            tail[neg] = (2.0 / (np.pi * swn)) * np.arctan(swn / swm)
            near = omega >= w_max - 0.25 * dw
            if np.any(near):
                tail[near] = tail[np.where(~near)[0][-1]]
            re_f = re_f + c[:, None] * tail[None, :]
    return re_f


def cell_integrate_spectral_1d(inv_G, p_grid):
    dp2_half = 0.5 * (p_grid[1:] ** 2 - p_grid[:-1] ** 2)[:, None]
    z0, z1 = inv_G[:-1, :], inv_G[1:, :]
    dz = z1 - z0
    z_sum = z0 + z1
    small = np.abs(dz) <= 1e-5 * np.maximum(np.abs(z_sum), 1e-30)
    ratio = np.empty_like(dz, dtype=np.complex128)
    ns = ~small
    ratio[ns] = (np.log(z1[ns]) - np.log(z0[ns])) / dz[ns]
    if np.any(small):
        zs = np.where(np.abs(z_sum[small]) > 1e-30, z_sum[small], 1e-30)
        u = dz[small] / zs
        ratio[small] = (2.0 / zs) * (1.0 + (u * u) / 3.0)
    return -(1.0 / np.pi) * dp2_half * np.imag(ratio)


def cell_integrate_p2_spectral_1d(inv_G, p_grid):
    W = np.maximum(cell_integrate_spectral_1d(inv_G, p_grid), 0.0)
    r0, r1 = np.real(inv_G[:-1, :]), np.real(inv_G[1:, :])
    p0_2 = (p_grid[:-1] ** 2)[:, None]
    p1_2 = (p_grid[1:] ** 2)[:, None]
    p_rms = np.sqrt(0.5 * (p0_2 + p1_2))
    cross = (r0 * r1) <= 0.0
    dr = r1 - r0
    x_star = np.clip(np.where(cross & (np.abs(dr) > 1e-30), -r0 / np.where(np.abs(dr) > 1e-30, dr, 1.0), 0.5), 0.0, 1.0)
    p_eff = np.where(cross, np.sqrt(p0_2 + x_star * (p1_2 - p0_2)), p_rms)
    return p_eff * W


def _enforce_hp_scalar(z, sgn, eta_p=1e-10):
    im = np.imag(z)
    return np.real(z) + 1j * np.where(sgn > 0, np.maximum(im, eta_p), np.minimum(im, -eta_p))


def cell_integrate_pair_2d(inv_Gp, q_grid, w_grid, eta_p=1e-10):
    """Exact 2D planar-denominator spectral cell integration capturing sharp BEC poles down to q=0."""
    dw = w_grid[1] - w_grid[0]
    w_mid = 0.5 * (w_grid[:-1] + w_grid[1:])
    sgn_cell = np.where(w_mid > 0.0, 1.0, -1.0)[None, :]
    dp2_half = 0.5 * (q_grid[1:] ** 2 - q_grid[:-1] ** 2)[:, None]

    def enforce_hp(z):
        im = np.imag(z)
        return np.real(z) + 1j * np.where(sgn_cell > 0, np.maximum(im, eta_p), np.minimum(im, -eta_p))

    z00 = enforce_hp(inv_Gp[:-1, :-1])
    z10 = enforce_hp(inv_Gp[1:, :-1])
    z01 = enforce_hp(inv_Gp[:-1, 1:])
    z11 = enforce_hp(inv_Gp[1:, 1:])

    z_mid = 0.25 * (z00 + z10 + z01 + z11)
    b = 0.5 * ((z10 - z00) + (z11 - z01))
    c = 0.5 * ((z01 - z00) + (z11 - z10))

    p00 = enforce_hp(z_mid - 0.5 * b - 0.5 * c)
    p10 = enforce_hp(z_mid + 0.5 * b - 0.5 * c)
    p01 = enforce_hp(z_mid - 0.5 * b + 0.5 * c)
    p11 = enforce_hp(z_mid + 0.5 * b + 0.5 * c)

    scale = np.maximum(np.abs(z_mid), 1e-30)
    small_b = np.abs(b) <= 1e-4 * scale
    small_c = np.abs(c) <= 1e-4 * scale

    I = np.empty_like(z_mid, dtype=np.complex128)
    both_big = (~small_b) & (~small_c)
    if np.any(both_big):
        q00, q10, q01, q11 = p00[both_big], p10[both_big], p01[both_big], p11[both_big]
        I[both_big] = (q11 * np.log(q11) - q10 * np.log(q10) - q01 * np.log(q01) + q00 * np.log(q00)) / (b[both_big] * c[both_big])

    only_c = small_b & (~small_c)
    if np.any(only_c):
        sg = np.broadcast_to(sgn_cell, only_c.shape)[only_c]
        zm, cc = z_mid[only_c], c[only_c]
        I[only_c] = (np.log(_enforce_hp_scalar(zm + 0.5 * cc, sg, eta_p)) - np.log(_enforce_hp_scalar(zm - 0.5 * cc, sg, eta_p))) / cc

    only_b = (~small_b) & small_c
    if np.any(only_b):
        sg = np.broadcast_to(sgn_cell, only_b.shape)[only_b]
        zm, bb = z_mid[only_b], b[only_b]
        I[only_b] = (np.log(_enforce_hp_scalar(zm + 0.5 * bb, sg, eta_p)) - np.log(_enforce_hp_scalar(zm - 0.5 * bb, sg, eta_p))) / bb

    both_small = small_b & small_c
    if np.any(both_small):
        I[both_small] = 1.0 / z_mid[both_small]

    W_2d = -(1.0 / np.pi) * dp2_half * np.imag(I)
    W_2d = np.where(sgn_cell > 0, np.maximum(W_2d, 0.0), np.minimum(W_2d, 0.0))

    r00, r10, r01, r11 = np.real(p00), np.real(p10), np.real(p01), np.real(p11)
    has_pole = (np.minimum(np.minimum(r00, r10), np.minimum(r01, r11)) <= 0.0) & (
        np.maximum(np.maximum(r00, r10), np.maximum(r01, r11)) >= 0.0
    )

    b_eff = np.broadcast_to(bose_single(w_mid)[None, :], W_2d.shape).copy()
    q0_2 = (q_grid[:-1] ** 2)[:, None]
    q1_2 = (q_grid[1:] ** 2)[:, None]
    q_eff = np.broadcast_to(np.sqrt(0.5 * (q0_2 + q1_2)), W_2d.shape).copy()

    cr, br, rm = np.real(c), np.real(b), np.real(z_mid)
    sharp_pole = has_pole & (np.abs(np.imag(z_mid)) < 0.5 * np.maximum(np.abs(br), np.abs(cr)))
    if np.any(sharp_pole):
        idx_k, idx_n = np.where(sharp_pole)
        rm_, br_, cr_ = rm[idx_k, idx_n], br[idx_k, idx_n], cr[idx_k, idx_n]
        eps_s = 1e-14
        cr_safe = np.where(np.abs(cr_) > eps_s, cr_, 1.0)
        br_safe = np.where(np.abs(br_) > eps_s, br_, 1.0)
        y_x0 = 0.5 - (rm_ - 0.5 * br_) / cr_safe
        y_x1 = 0.5 - (rm_ + 0.5 * br_) / cr_safe
        x_y0 = 0.5 - (rm_ - 0.5 * cr_) / br_safe
        x_y1 = 0.5 - (rm_ + 0.5 * cr_) / br_safe
        v0 = (np.abs(cr_) > eps_s) & (y_x0 >= -1e-12) & (y_x0 <= 1.0 + 1e-12)
        v1 = (np.abs(cr_) > eps_s) & (y_x1 >= -1e-12) & (y_x1 <= 1.0 + 1e-12)
        v2 = (np.abs(br_) > eps_s) & (x_y0 >= -1e-12) & (x_y0 <= 1.0 + 1e-12)
        v3 = (np.abs(br_) > eps_s) & (x_y1 >= -1e-12) & (x_y1 <= 1.0 + 1e-12)
        X_pts = np.stack([np.zeros_like(rm_), np.ones_like(rm_), np.clip(x_y0, 0.0, 1.0), np.clip(x_y1, 0.0, 1.0)], axis=1)
        Y_pts = np.stack([np.clip(y_x0, 0.0, 1.0), np.clip(y_x1, 0.0, 1.0), np.zeros_like(rm_), np.ones_like(rm_)], axis=1)
        V = np.stack([v0, v1, v2, v3], axis=1)
        ok = np.sum(V, axis=1) >= 2
        if np.any(ok):
            kk, nn = idx_k[ok], idx_n[ok]
            Xo, Yo, Vo = X_pts[ok], Y_pts[ok], V[ok]
            x_avg = 0.5 * (np.min(np.where(Vo, Xo, np.inf), axis=1) + np.max(np.where(Vo, Xo, -np.inf), axis=1))
            y_min = np.min(np.where(Vo, Yo, np.inf), axis=1)
            y_max = np.max(np.where(Vo, Yo, -np.inf), axis=1)
            q_eff[kk, nn] = np.sqrt(q0_2[kk, 0] + x_avg * (q1_2[kk, 0] - q0_2[kk, 0]))
            wa = w_grid[nn] + y_min * dw
            wb = w_grid[nn] + y_max * dw
            pos_m = w_mid[nn] > 0.0
            wa = np.where(pos_m, np.maximum(wa, 1e-7), wa)
            wb = np.where(pos_m, np.maximum(wb, wa), np.minimum(wb, -1e-7))
            wa = np.where(~pos_m, np.minimum(wa, wb), wa)
            b_eff[kk, nn] = bose_avg_segment(wa, wb)

    return W_2d, b_eff * W_2d, q_eff


def radial_freq_convolve_fermion_2d(W_p_2d, bW_p_2d, F_f, w_grid, p_grid):
    Np, Nq, Nw = len(p_grid), W_p_2d.shape[0], len(w_grid)
    Nw_c = Nw - 1
    dw = w_grid[1] - w_grid[0]
    idx0 = Nw // 2
    F_w_half = 0.5 * (F_f[:, :-1] + F_f[:, 1:])
    F_half = 0.5 * (F_w_half[:-1, :] + F_w_half[1:, :])
    M_f = F_half.shape[0]
    f_mid = fermi(0.5 * (w_grid[:-1] + w_grid[1:]))

    M_w = next_fast_len(2 * Nw)
    L_g = Nq + M_f
    L_p = next_fast_len(L_g + Nq)

    def convolve_pair(H, G_half):
        G_ext = np.empty((L_g, Nw_c), dtype=np.float64)
        G_ext[:Nq, :] = G_half[Nq - 1::-1, :]
        G_ext[Nq:, :] = G_half
        H_w = rfft(H, n=M_w, axis=1)
        G_w = np.conj(rfft(G_ext, n=M_w, axis=1))
        K_p = np.zeros((L_p, H_w.shape[1]), dtype=np.complex128)
        K_p[0, :] += H_w[0, :]
        K_p[L_p - Nq + 1:L_p, :] += H_w[Nq - 1:0:-1, :]
        K_p[1:Nq + 1, :] -= H_w[:, :]
        out_w = ifft(fft(K_p, n=L_p, axis=0) * fft(G_w, n=L_p, axis=0), n=L_p, axis=0)[Nq:Nq + Np, :]
        out_full = irfft(out_w, n=M_w, axis=1) * dw
        out = np.empty((Np, Nw), dtype=np.float64)
        out[:, idx0:] = out_full[:, :Nw - idx0]
        out[:, :idx0] = out_full[:, M_w - idx0:]
        return out

    res = convolve_pair(bW_p_2d, F_half) + convolve_pair(W_p_2d, F_half * f_mid[None, :])
    im_sigma = np.zeros((Np, Nw), dtype=np.float64)
    im_sigma[1:, :] = -res[1:, :] / (4.0 * np.pi * p_grid[1:, None])
    im_sigma[0, :] = (4.0 * im_sigma[1, :] - im_sigma[2, :]) / 3.0
    return np.minimum(im_sigma, 0.0)


def radial_freq_convolve_boson(W_f, F_f, w_grid, q_grid):
    Nq, Np_in, Nw = len(q_grid), W_f.shape[0], len(w_grid)
    dw = w_grid[1] - w_grid[0]
    idx0 = Nw // 2
    F_half = 0.5 * (F_f[:-1, :] + F_f[1:, :])
    M_f = F_half.shape[0]
    M_w = next_fast_len(2 * Nw)
    L_g = Np_in + M_f
    L_p = next_fast_len(L_g + Np_in)

    G_half = F_half * (1.0 - 2.0 * fermi(w_grid))[None, :]
    G_ext = np.empty((L_g, Nw), dtype=np.float64)
    G_ext[:Np_in, :] = G_half[Np_in - 1::-1, :]
    G_ext[Np_in:, :] = G_half

    H_w = rfft(W_f, n=M_w, axis=1)
    G_w = rfft(G_ext, n=M_w, axis=1)
    K_p = np.zeros((L_p, H_w.shape[1]), dtype=np.complex128)
    K_p[0, :] += H_w[0, :]
    K_p[L_p - Np_in + 1:L_p, :] += H_w[Np_in - 1:0:-1, :]
    K_p[1:Np_in + 1, :] -= H_w[:, :]
    out_w = ifft(fft(K_p, n=L_p, axis=0) * fft(G_w, n=L_p, axis=0), n=L_p, axis=0)[Np_in:Np_in + Nq, :]
    res = irfft(out_w, n=M_w, axis=1)[:, idx0:idx0 + Nw] * dw

    im_sigp = np.zeros((Nq, Nw), dtype=np.float64)
    im_sigp[1:, :] = -res[1:, :] / (4.0 * np.pi * q_grid[1:, None])
    im_sigp[0, :] = (4.0 * im_sigp[1, :] - im_sigp[2, :]) / 3.0
    im_sigp[:, w_grid > 0] = np.minimum(im_sigp[:, w_grid > 0], 0.0)
    im_sigp[:, w_grid < 0] = np.maximum(im_sigp[:, w_grid < 0], 0.0)
    im_sigp[:, idx0] = 0.0
    return im_sigp


def sigma_p0_ret(q_grid, w_grid, mu):
    sp = w_grid[None, :] + 2.0 * mu - 0.5 * (q_grid[:, None] ** 2)
    return np.where(sp < 0.0, (1.0 / (8.0 * np.pi)) * np.sqrt(np.maximum(-0.5 * sp, 0.0)), 0.0) + 1j * np.where(
        sp > 0.0, -(1.0 / (8.0 * np.pi)) * np.sqrt(np.maximum(0.5 * sp, 0.0)), 0.0
    )


def sigma_p0_smooth(q_grid, w_grid, mu, gamma=2.0):
    sp = w_grid[None, :] + 2.0 * mu - 0.5 * (q_grid[:, None] ** 2)
    return (1.0 / (8.0 * np.pi)) * np.sqrt(-0.5 * (sp + 1j * gamma))


def sigma_pref_tail_kk(q_grid, w_grid, mu, gamma=2.0, n_gl=48):
    w_max = float(w_grid[-1])
    nodes, weights = leggauss(n_gl)
    u = 0.5 * (nodes + 1.0)
    wu = 0.5 * weights
    wp_neg, wp_pos = -w_max / (u ** 2), +w_max / (u ** 2)
    jac = (2.0 * w_max / (u ** 3)) * wu

    def diff_im(wp):
        sp = wp[None, :] + 2.0 * mu - 0.5 * (q_grid[:, None] ** 2)
        im_r = np.imag((1.0 / (8.0 * np.pi)) * np.sqrt(-0.5 * (sp + 1j * gamma)))
        im_0 = np.where(sp > 0.0, -(1.0 / (8.0 * np.pi)) * np.sqrt(np.maximum(0.5 * sp, 0.0)), 0.0)
        return (im_r - im_0) * jac[None, :]

    w_safe = np.clip(w_grid, -w_max + 1e-6, w_max - 1e-6)
    return (1.0 / np.pi) * (diff_im(wp_neg) @ (1.0 / (wp_neg[:, None] - w_safe[None, :])) + diff_im(wp_pos) @ (1.0 / (wp_pos[:, None] - w_safe[None, :])))


def sigma_p1_bare_im(q_grid, w_grid, mu):
    sp = w_grid[None, :] + 2.0 * mu - 0.5 * (q_grid[:, None] ** 2)
    delta_im = np.zeros_like(sp, dtype=np.float64)
    q2 = q_grid[1:, None]
    sp_nz = sp[1:, :]
    pos_nz = sp_nz > 0.0
    root = np.sqrt(np.where(pos_nz, 0.5 * sp_nz, 0.0))
    half_w = 0.5 * w_grid[None, :]
    ln_ratio = np.logaddexp(0.0, -(half_w - q2 * root)) - np.logaddexp(0.0, -(half_w + q2 * root))
    delta_im[1:, :] = np.where(pos_nz, ln_ratio / (8.0 * np.pi * q2), 0.0)
    sp0 = sp[0, :]
    pos0 = sp0 > 0.0
    delta_im[0, :] = np.where(pos0, (1.0 / (4.0 * np.pi)) * np.sqrt(np.where(pos0, 0.5 * sp0, 0.0)) * fermi(0.5 * w_grid), 0.0)
    return delta_im


def bare_thouless_value(mu, a_inv):
    w = np.linspace(-150.0, 150.0, 1201)
    dw = w[1] - w[0]
    q0 = np.array([0.0])
    sp0 = sigma_p0_ret(q0, w, mu)
    spref = sigma_p0_smooth(q0, w, mu, gamma=2.0)
    tail = sigma_pref_tail_kk(q0, w, mu, gamma=2.0)
    im_p1 = np.imag(sp0) + sigma_p1_bare_im(q0, w, mu)
    re_p1 = np.real(spref) - tail + hilbert_kk_fft(im_p1 - np.imag(spref), dw)
    return float((a_inv / (8.0 * np.pi)) - re_p1[0, 600])


def solve_lw_realfreq(
    mu, a_inv, scheme="GGG", Np=96, p_max=16.0, Nw=1201, w_max=150.0,
    max_iter=70, tol=2.5e-4, mix=0.25, eta_f=1e-8, eta_p=1e-10,
    init_sigma_f=None, stop_if_superfluid=False
):
    p_grid = np.linspace(0.0, p_max, Np)
    dp = p_grid[1] - p_grid[0]
    q_grid = p_grid.copy()
    Np_ext = 2 * Np
    p_ext = np.arange(Np_ext, dtype=np.float64) * dp
    if Nw % 2 == 0:
        Nw += 1
    w_grid = np.linspace(-w_max, w_max, Nw)
    dw = w_grid[1] - w_grid[0]
    idx0 = Nw // 2

    sig_p0 = sigma_p0_ret(q_grid, w_grid, mu)
    sig_pref = sigma_p0_smooth(q_grid, w_grid, mu, gamma=2.0)
    re_pref_corr = np.real(sig_pref) - sigma_pref_tail_kk(q_grid, w_grid, mu, gamma=2.0)
    im_p1_full = np.imag(sig_p0) + sigma_p1_bare_im(q_grid, w_grid, mu)
    sig_p1 = (re_pref_corr + hilbert_kk_fft(im_p1_full - np.imag(sig_pref), dw)) + 1j * im_p1_full

    sigma_f = init_sigma_f.copy() if (init_sigma_f is not None and init_sigma_f.shape == (Np, Nw)) else np.zeros((Np, Nw), dtype=np.complex128)

    def build_fermion(sig_f):
        inv_G_ext = np.empty((Np_ext, Nw), dtype=np.complex128)
        eps_p = p_ext[:, None] ** 2
        inv_G_ext[:Np, :] = (w_grid[None, :] + mu - eps_p[:Np, :] - sig_f) + 1j * eta_f
        inv_G_ext[Np:, :] = (w_grid[None, :] + mu - eps_p[Np:, :]) + 1j * eta_f
        W_f_ext = np.maximum(cell_integrate_spectral_1d(inv_G_ext, p_ext), 0.0)
        F_f = np.zeros((Np_ext, Nw), dtype=np.float64)
        F_f[1:, :] = np.cumsum(W_f_ext, axis=0)
        return W_f_ext[:Np - 1, :], F_f, inv_G_ext

    def build_pair(sig_p, clamp_normal=False):
        inv_Gp = (a_inv / (8.0 * np.pi)) - sig_p
        th = float(np.real(inv_Gp[0, idx0]))
        if clamp_normal and th > -1e-6:
            inv_Gp = inv_Gp - (th + 1e-4)
        W2, bW2, qe = cell_integrate_pair_2d(inv_Gp, q_grid, w_grid, eta_p=eta_p)
        return W2, bW2, qe, inv_Gp, th

    _, F_f0, _ = build_fermion(np.zeros((Np, Nw), dtype=np.complex128))
    aa_x, aa_g, aa_f = [], [], []
    converged, sf_streak, thouless = False, 0, np.nan
    n_iters = 1 if scheme == "G0G0G0" else max_iter

    for it in range(n_iters):
        if scheme in ("G0G0G0", "G0G0G"):
            sig_p = sig_p1
        elif it == 0 and init_sigma_f is None:
            sig_p = sig_p1
        else:
            W_fc, F_fc, _ = build_fermion(sigma_f)
            im_p = radial_freq_convolve_boson(W_fc, F_fc, w_grid, q_grid)
            sig_p = (re_pref_corr + hilbert_kk_fft(im_p - np.imag(sig_pref), dw)) + 1j * im_p

        clamp_lim = 12 if init_sigma_f is None else 5
        W2, bW2, qe, inv_Gp, thouless = build_pair(sig_p, clamp_normal=(scheme == "GGG" and it < clamp_lim))
        clamped = (scheme == "GGG" and it < clamp_lim and thouless > -1e-6)

        if stop_if_superfluid and not clamped:
            if thouless > 1e-4:
                sf_streak += 1
                if sf_streak >= 3:
                    break
            else:
                sf_streak = 0

        F_sig = F_f0 if scheme == "G0G0G0" else build_fermion(sigma_f)[1]
        im_sf_new = radial_freq_convolve_fermion_2d(W2, bW2, F_sig, w_grid, p_grid)
        sigma_f_new = hilbert_kk_fft(im_sf_new, dw, tail_type="fermion_sqrt", omega=w_grid) + 1j * im_sf_new

        rel = float(np.max(np.abs(sigma_f_new - sigma_f))) / max(float(np.max(np.abs(sigma_f_new))), 1e-8)
        if scheme == "G0G0G0" or (rel < tol and it >= 2 and not clamped):
            sigma_f = sigma_f_new
            converged = True
            break

        if clamped:
            aa_x.clear(); aa_g.clear(); aa_f.clear()
            sigma_f = mix * sigma_f_new + (1.0 - mix) * sigma_f
        else:
            xk = sigma_f.view(np.float64).ravel().copy()
            gk = sigma_f_new.view(np.float64).ravel().copy()
            aa_x.append(xk); aa_g.append(gk); aa_f.append(gk - xk)
            if len(aa_x) > 7:
                aa_x.pop(0); aa_g.pop(0); aa_f.pop(0)
            m_cur = len(aa_x) - 1
            if m_cur >= 1:
                dF = np.column_stack([aa_f[-1] - aa_f[j] for j in range(m_cur)])
                G_mat = dF.T @ dF
                reg = 1e-9 * max(float(np.trace(G_mat)) / m_cur, 1e-30)
                try:
                    gamma = np.linalg.solve(G_mat + reg * np.eye(m_cur), dF.T @ aa_f[-1])
                    if np.linalg.norm(gamma) > 20.0:
                        x_next = (1.0 - mix) * xk + mix * gk
                    else:
                        x_bar, g_bar = xk.copy(), gk.copy()
                        for j in range(m_cur):
                            x_bar -= gamma[j] * (xk - aa_x[j])
                            g_bar -= gamma[j] * (gk - aa_g[j])
                        x_next = 0.65 * x_bar + 0.35 * g_bar
                except np.linalg.LinAlgError:
                    x_next = (1.0 - mix) * xk + mix * gk
            else:
                x_next = (1.0 - mix) * xk + mix * gk
            sigma_f = x_next.view(np.complex128).reshape(sigma_f.shape).copy()
            sigma_f = np.real(sigma_f) + 1j * np.minimum(np.imag(sigma_f), 0.0)

    # Final unclamped mutually consistent observables
    W_fin, F_fin, inv_G_ext = build_fermion(sigma_f)
    if scheme == "GGG":
        im_p = radial_freq_convolve_boson(W_fin, F_fin, w_grid, q_grid)
        sig_p = (re_pref_corr + hilbert_kk_fft(im_p - np.imag(sig_pref), dw)) + 1j * im_p
    else:
        sig_p = sig_p1
    W2, bW2, qe, inv_Gp, thouless = build_pair(sig_p, clamp_normal=False)

    # 8x fine-p interpolated DOS (eliminates BCS momentum-shell rippling)
    n_sub = 8
    Np_dos = (Np - 1) * n_sub + 1
    p_dos = np.linspace(0.0, p_max, Np_dos)
    idx_lo = np.minimum(np.arange(Np_dos) // n_sub, Np - 2)
    frac = ((np.arange(Np_dos) - idx_lo * n_sub) / float(n_sub))[:, None]
    sig_f_dos = (1.0 - frac) * sigma_f[idx_lo, :] + frac * sigma_f[idx_lo + 1, :]
    p_tail = p_ext[Np:]
    p_dos_ext = np.concatenate([p_dos, p_tail])
    inv_G_dos = np.empty((len(p_dos_ext), Nw), dtype=np.complex128)
    inv_G_dos[:Np_dos, :] = (w_grid[None, :] + mu - (p_dos[:, None] ** 2) - sig_f_dos) + 1j * eta_f
    inv_G_dos[Np_dos:, :] = (w_grid[None, :] + mu - (p_tail[:, None] ** 2)) + 1j * eta_f
    dos = (1.0 / (2.0 * np.pi ** 2)) * np.sum(cell_integrate_p2_spectral_1d(inv_G_dos, p_dos_ext), axis=0)

    W_p2_ext = cell_integrate_p2_spectral_1d(inv_G_ext, p_ext)
    C_pair = float((1.0 / (8.0 * np.pi ** 2)) * np.sum(qe * bW2) * dw)
    f_w = fermi(w_grid)
    A_f = -(1.0 / np.pi) * np.imag(1.0 / inv_G_ext[:Np, :])
    sr = np.trapezoid(A_f, w_grid, axis=1)

    p_as_lim = min(0.75 * p_max, np.sqrt(max(0.65 * w_max - abs(mu), 16.0)))
    ias = max(min(int(np.searchsorted(p_grid, p_as_lim)) - 1, Np - 2), 10)
    p_as = float(p_grid[ias])
    n_low = 2.0 * float(np.trapezoid(f_w * (1.0 / (2.0 * np.pi ** 2)) * np.sum(W_p2_ext[:ias, :], axis=0), w_grid))
    n_tot = n_low + C_pair / (np.pi ** 2 * p_as)
    n_p = np.trapezoid(A_f * f_w[None, :], w_grid, axis=1)
    tmask = (p_grid >= 0.65 * p_as) & (p_grid <= p_as)
    C_tail = float(np.median((p_grid[tmask] ** 4) * n_p[tmask]))

    k_F = (3.0 * np.pi ** 2 * n_tot) ** (1.0 / 3.0)
    E_F = k_F ** 2
    return {
        "scheme": scheme, "mu": float(mu), "a_inv": float(a_inv), "converged": bool(converged),
        "rel_err": float(rel), "iters": int(it + 1),
        "thouless": float(thouless), "k_F": float(k_F), "E_F": float(E_F),
        "T_TF": float(1.0 / E_F), "mu_EF": float(mu / E_F), "v": float(a_inv / k_F),
        "C_pair_kF4": float(C_pair / (k_F ** 4)), "C_tail_kF4": float(C_tail / (k_F ** 4)),
        "SR_min": float(np.min(sr[:ias])), "SR_max": float(np.max(sr[:ias])),
        "p_grid": p_grid, "w_grid": w_grid, "dos": dos, "N0": float(k_F / (4.0 * np.pi ** 2)),
        "A_f": A_f, "sigma_f": sigma_f, "inv_Gp": inv_Gp,
    }


def find_tc(a_inv, mu_lo, mu_hi, scheme="GGG", max_bisect=7, tol_mu=6e-3, **kw):
    if scheme in ("G0G0G", "G0G0G0"):
        lo, hi = mu_lo, mu_hi
        while bare_thouless_value(lo, a_inv) >= 0: lo -= 1.0
        while bare_thouless_value(hi, a_inv) <= 0: hi += 1.0
        mu_c = brentq(lambda m: bare_thouless_value(m, a_inv), lo, hi, xtol=1e-4) - 2e-3
        return solve_lw_realfreq(mu_c, a_inv, scheme=scheme, **kw)
    r_lo = solve_lw_realfreq(mu_lo, a_inv, scheme=scheme, stop_if_superfluid=True, **kw)
    while r_lo["thouless"] >= 0:
        mu_lo -= 0.5
        r_lo = solve_lw_realfreq(mu_lo, a_inv, scheme=scheme, stop_if_superfluid=True, **kw)
    lo, hi, best = mu_lo, mu_hi, r_lo
    for _ in range(max_bisect):
        mid = 0.5 * (lo + hi)
        rm = solve_lw_realfreq(mid, a_inv, scheme=scheme, init_sigma_f=best["sigma_f"], stop_if_superfluid=True, **kw)
        if rm["thouless"] < 0 and rm["converged"]:
            lo, best = mid, rm
        elif rm["thouless"] < -2e-4:
            lo, best = mid, rm
        else:
            hi = mid
        if abs(hi - lo) < tol_mu or abs(best["thouless"]) < 2e-5:
            break
    if not best["converged"]:
        best = solve_lw_realfreq(best["mu"], a_inv, scheme=scheme, init_sigma_f=best["sigma_f"], stop_if_superfluid=False, **kw)
    return best


def analyze_dos(res):
    w, E_F, k_F, N0 = res["w_grid"], res["E_F"], res["k_F"], res["N0"]
    w_EF = w / E_F
    dos_n = res["dos"] / N0
    idx0 = len(w) // 2

    mask = (w_EF >= -3.5) & (w_EF <= 1.5)
    wm, nm = w_EF[mask], dos_n[mask]
    cands = []
    for i in range(1, len(wm) - 1):
        if nm[i] <= nm[i - 1] and nm[i] <= nm[i + 1] and (nm[i] < nm[i - 1] or nm[i] < nm[i + 1]):
            left = nm[:i]
            imax = int(np.argmax(left))
            if left[imax] > nm[i]:
                depth = (left[imax] - nm[i]) / left[imax]
                y0, y1, y2 = nm[i - 1], nm[i], nm[i + 1]
                den = y0 - 2.0 * y1 + y2
                sh = float(np.clip(0.5 * (y0 - y2) / den, -0.5, 0.5)) if abs(den) > 1e-14 else 0.0
                cands.append((wm[i] + sh * (wm[1] - wm[0]), depth))
    w_lo = -0.7 if res["mu_EF"] > 0.05 else -2.5
    w_hi = 0.45 if res["mu_EF"] > 0.05 else max(1.2, abs(res["mu_EF"]) + 0.5)
    cands = [c for c in cands if c[1] > 5e-4 and w_lo <= c[0] <= w_hi]
    if cands:
        cands.sort(key=lambda x: -x[1])
        has_min, w_min, depth = True, float(cands[0][0]), float(cands[0][1])
    else:
        has_min, w_min, depth = False, float("nan"), 0.0

    # Broadening-subtracted Hartree reference DOS N_ref = Re sqrt(w + mu_eff + i Gamma_bg)
    p_grid = res["p_grid"]
    ikF = int(np.argmin(np.abs(p_grid - k_F)))
    sig_kF = res["sigma_f"][ikF, :]
    U_H = float(np.real(sig_kF[idx0]))
    gam_w = float(-np.imag(sig_kF[int(np.argmin(np.abs(w_EF - 1.5)))])) / E_F
    gam_0 = float(-np.imag(sig_kF[idx0])) / E_F

    fmask = (w_EF >= 1.5) & (w_EF <= 4.0)
    wf, nf = w_EF[fmask], dos_n[fmask]
    g_lo = max(0.5 * gam_w, 0.02)
    p0 = [float(np.clip(res["mu_EF"] - U_H / E_F, -5.5, 2.5)), max(gam_w, g_lo + 0.01)]
    ls = least_squares(lambda pr: np.real(np.sqrt((wf + pr[0]) + 1j * max(pr[1], 1e-6))) - nf, p0, bounds=([-6.0, g_lo], [3.0, 5.0]))
    N_ref = np.real(np.sqrt((w_EF + ls.x[0]) + 1j * ls.x[1]))
    dN_curve = N_ref - dos_n
    m0 = (w_EF >= -0.6) & (w_EF <= 0.5)
    dN_0 = float(dN_curve[idx0])
    dN_max = float(np.max(dN_curve[m0]))

    # Unified Luttinger wavevector k_L / k_F and 2-peak diagnostic
    A_f = res["A_f"]
    diff_H = np.max(A_f[:, (w_EF >= -4.0) & (w_EF < 0.0)], axis=1) - np.max(A_f[:, (w_EF >= 0.0) & (w_EF <= 4.0)], axis=1)
    k_L = 0.0
    if diff_H[0] > 0.0:
        for ip in range(len(p_grid) - 1):
            if diff_H[ip] > 0.0 and diff_H[ip + 1] <= 0.0:
                k_L = float(p_grid[ip] + (diff_H[ip] / (diff_H[ip] - diff_H[ip + 1])) * (p_grid[ip + 1] - p_grid[ip]))
                break
    Ak = A_f[int(np.argmin(np.abs(p_grid - k_L))), (w_EF >= -3.0) & (w_EF <= 3.0)]
    n_pk = sum(1 for i in range(1, len(Ak) - 1) if Ak[i] > Ak[i - 1] and Ak[i] > Ak[i + 1] and Ak[i] > 0.02 * np.max(Ak))

    # Bound-state pole diagnostic in inv_Gp(0, w > 0)
    pos_w = w >= 0.0
    wp, rp, ip_a = w[pos_w], np.real(res["inv_Gp"][0, pos_w]), np.imag(res["inv_Gp"][0, pos_w])
    has_pole = False
    for j in range(len(wp) - 1):
        if rp[j] <= 0.0 and rp[j + 1] > 0.0:
            frac = -rp[j] / (rp[j + 1] - rp[j])
            w_p = wp[j] + frac * (wp[j + 1] - wp[j])
            slope = (rp[j + 1] - rp[j]) / (wp[j + 1] - wp[j])
            gam_p = abs((ip_a[j] + frac * (ip_a[j + 1] - ip_a[j])) / slope) / E_F if abs(slope) > 1e-12 else np.inf
            gap_c = (-2.0 * res["mu"] - w_p) / E_F
            has_pole = bool((gap_c > 0.1) and (gam_p < 0.5 * gap_c))
            break

    return {
        "has_min": has_min, "w_min_EF": w_min, "dip_depth": depth,
        "dN_0": dN_0, "dN_max": dN_max, "k_L_kF": k_L / k_F,
        "has_2pk": bool(n_pk >= 2), "has_pole": has_pole, "gam_0_EF": gam_0,
    }


def solve_v_T(v_t, T_t, scheme, prev_r, gkw):
    a_inv = v_t / np.sqrt(T_t)
    if abs(v_t) < 1e-9:
        mu_g = prev_r["mu_EF"] / T_t
        if T_t > prev_r["T_TF"] and mu_g >= prev_r["mu"] - 0.05:
            mu_g = prev_r["mu"] - 0.35
    elif v_t > 0.35:
        mu_g = -(a_inv ** 2) + (prev_r["mu"] + prev_r["a_inv"] ** 2) - 0.3 * np.log(max(T_t / prev_r["T_TF"], 0.5))
    else:
        mu_g = prev_r["mu_EF"] / T_t
    if scheme in ("G0G0G", "G0G0G0"):
        while bare_thouless_value(mu_g, a_inv) > -5e-4:
            mu_g -= 0.25
    r = solve_lw_realfreq(mu_g, a_inv, scheme=scheme, init_sigma_f=prev_r["sigma_f"], max_iter=55, tol=3e-4, **gkw)
    if abs(v_t) < 1e-9:
        return r
    for _ in range(2):
        if abs(r["v"] - v_t) < 0.018 and abs(r["T_TF"] - T_t) / T_t < 0.09:
            break
        sl = 1.5 if r["mu"] < 1.0 else max(1.5, 0.75 * r["mu"])
        mu_try = r["mu"] + np.clip(sl * np.log(r["T_TF"] / T_t), -1.2, 1.2)
        if scheme in ("G0G0G", "G0G0G0") and bare_thouless_value(mu_try, a_inv) > -5e-4:
            break
        rt = solve_lw_realfreq(mu_try, a_inv, scheme=scheme, init_sigma_f=r["sigma_f"], max_iter=55, tol=3e-4, **gkw)
        if rt["thouless"] < -1e-6:
            r = rt
        else:
            break
    return r


# =============================================================================
# 3. Worker Functions for Parallel Verification
# =============================================================================

def _worker_grid_conv(args):
    label, mu, a_inv, kw = args
    r = solve_lw_realfreq(mu, a_inv, scheme="GGG", max_iter=60, tol=2e-4, **kw)
    return label, r["T_TF"], r["mu_EF"], r["C_pair_kF4"], r["SR_min"], r["SR_max"], r["converged"]


def _worker_solve_point(args):
    """Solve one (scheme, mu, a_inv) point fresh from bare Sigma_f = 0 and return observables."""
    tag, scheme, mu, a_inv, kw = args
    r = solve_lw_realfreq(mu, a_inv, scheme=scheme, max_iter=140, tol=5e-4, **kw)
    f = analyze_dos(r)
    return {
        "tag": tag, "scheme": scheme, "mu": mu, "a_inv": a_inv,
        "v": r["v"], "T_TF": r["T_TF"], "mu_EF": r["mu_EF"],
        "C_p": r["C_pair_kF4"], "C_t": r["C_tail_kF4"],
        "SR_min": r["SR_min"], "SR_max": r["SR_max"],
        "conv": r["converged"], "rel_err": r["rel_err"], "iters": r["iters"], "th": r["thouless"],
        "has_min": f["has_min"], "w_min_EF": f["w_min_EF"], "depth": f["dip_depth"],
        "dN_0": f["dN_0"], "dN_max": f["dN_max"], "kL": f["k_L_kF"],
        "has_2pk": f["has_2pk"], "has_pole": f["has_pole"], "gam_0": f["gam_0_EF"],
    }


# =============================================================================
# 4. Main Verification Suite
# =============================================================================

def main():
    t0 = time.time()
    print("=" * 78)
    print("PC-1077 VERIFICATION SUITE: Direct Real-Frequency Luttinger-Ward (GG)G")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # CHECK 1: Exact Analytical Theorems & Identities
    # -------------------------------------------------------------------------
    print("\n[Check 1] Analytical Theorems, 2D Pole Integrator, KK Tail, & 3D Saha/Virial")

    # 1a. Exact broadened non-pairing 3D DOS theorem:
    #     N_ref(w) = (1/(4 pi^2)) Re[sqrt(w + mu_eff + i Gamma)]
    #     Strict monotonicity N_ref'(w) > 0, exact inflection at x = +Gamma / sqrt(3).
    mu_e, gam = 0.25, 0.60
    p_quad = np.linspace(0.0, 200.0, 200001)
    for w_test in [-0.5, 0.0, 0.5, 1.5]:
        exact_val = np.real(np.sqrt((w_test + mu_e) + 1j * gam)) / (4.0 * np.pi ** 2)
        num_val = (1.0 / (2.0 * np.pi ** 2)) * np.trapezoid(
            (p_quad ** 2) * (gam / np.pi) / ((w_test + mu_e - p_quad ** 2) ** 2 + gam ** 2), p_quad
        )
        # Asymptotic tail above p_max = 200: (1/(2 pi^2)) * (gam/pi) * int_P^inf dp / p^2 = gam/(2 pi^3 P)
        num_val += gam / (2.0 * np.pi ** 3 * p_quad[-1])
        assert abs(exact_val - num_val) < 1e-6, f"N_ref integral mismatch: {exact_val} vs {num_val}"

    xs = np.linspace(-3.0, 3.0, 6001)
    f_vals = np.real(np.sqrt(xs + 1j * gam))
    fp_vals = 0.5 * np.real((xs + 1j * gam) ** (-0.5))
    fpp_vals = -0.25 * np.real((xs + 1j * gam) ** (-1.5))
    assert np.all(fp_vals > 0.0), "N_ref'(x) must be strictly positive!"
    x_infl_exact = gam / np.sqrt(3.0)
    fpp_at_infl = float(-0.25 * np.real((x_infl_exact + 1j * gam) ** (-1.5)))
    assert abs(fpp_at_infl) < 1e-12, f"Inflection curvature not zero: {fpp_at_infl}"
    assert np.all(fpp_vals[xs < x_infl_exact - 1e-3] > 0.0), "Convex below +Gamma/sqrt(3)"
    assert np.all(fpp_vals[xs > x_infl_exact + 1e-3] < 0.0), "Concave above +Gamma/sqrt(3)"
    print(f"  1a. Non-pairing DOS theorem: max integral err < 1e-6, N_ref'>0 everywhere, "
          f"exact inflection x = +Gamma/sqrt(3) (|f''|={abs(fpp_at_infl):.2e}) [PASS]")

    # 1b. Exact 2D planar-denominator cell integrator on sharp delta-pole at q = 0
    q_t = np.linspace(0.0, 1.0, 11)
    w_t = np.linspace(-2.0, 2.0, 41)  # dw = 0.1
    # Test sharp bound state z(q, w) = w - (0.37 + 0.5*q^2) + i*1e-8 => int dq q A_p = int_{0}^{q_max} q dq delta(w - 0.37 - 0.5 q^2)
    # Total weight \int dw \int_0^1 dq q delta(...) = \int_0^1 q dq = 0.5 exactly!
    inv_G_test = (w_t[None, :] - 0.37 - 0.5 * (q_t[:, None] ** 2)) + 1j * 1e-9
    W2_t, _, _ = cell_integrate_pair_2d(inv_G_test, q_t, w_t, eta_p=1e-10)
    tot_wt = float(np.sum(W2_t[:, w_t[:-1] >= 0.0]) * (w_t[1] - w_t[0]))
    err_2d = abs(tot_wt - 0.5)
    assert err_2d < 1e-7, f"2D pole cell integral err {err_2d}"
    print(f"  1b. 2D bilinear-denominator delta-pole integral at q=0: {tot_wt:.10f} vs 0.5 (err={err_2d:.2e}) [PASS]")

    # 1c. Exact Kramers-Kronig tail identity for smooth vacuum reference & bare Thouless point
    q_k = np.linspace(0.0, 16.0, 32)
    w_k = np.linspace(-150.0, 150.0, 1201)
    sp0_k = sigma_p0_ret(q_k, w_k, -4.0)
    spref_k = sigma_p0_smooth(q_k, w_k, -4.0, gamma=2.0)
    tail_k = sigma_pref_tail_kk(q_k, w_k, -4.0, gamma=2.0)
    re_rec = np.real(spref_k) - tail_k + hilbert_kk_fft(np.imag(sp0_k) - np.imag(spref_k), w_k[1] - w_k[0])
    err_kk = abs(re_rec[0, 600] - np.real(sp0_k[0, 600]))
    assert err_kk < 5e-5, f"KK tail err {err_kk}"
    mu_c0 = brentq(lambda m: bare_thouless_value(m, 0.0), 1.0, 2.0, xtol=1e-5)
    assert abs(mu_c0 - 1.50448) < 2e-3, f"Bare Thouless mu_c0={mu_c0}"
    print(f"  1c. Smooth-reference KK tail err={err_kk:.2e}; bare unitary Thouless beta*mu_c={mu_c0:.5f} (exact 1.50448) [PASS]")

    # 1d. Exact 3D Saha (classical Lambert-W & quantum) + Beth-Uhlenbeck continuity at unitarity
    b2_p, _, _ = beth_uhlenbeck_b2(+1e-9, 1.0)
    b2_m, _, _ = beth_uhlenbeck_b2(-1e-9, 1.0)
    b2_unit = 1.0 / (2.0 * np.sqrt(2.0))
    assert abs(b2_p - b2_unit) < 1e-7 and abs(b2_m - b2_unit) < 1e-7
    ts50_1 = float(saha_classical_T_diss(1.0, 0.5))
    tq80_1 = saha_quantum_T_diss(1.0, 0.8)
    f_dim_at_Tstar = saha_quantum_dimer_fraction(1.0, 0.613)[0]
    assert abs(ts50_1 - 2.018) < 0.01 and abs(tq80_1 - 0.985) < 0.01 and f_dim_at_Tstar > 0.90
    print(f"  1d. Beth-Uhlenbeck b2(0+/-)={b2_p:.6f} (exact {b2_unit:.6f}); "
          f"Saha(v=1): T_50={ts50_1:.3f}, T_Q80={tq80_1:.3f}, f_dim(T*=0.613)={f_dim_at_Tstar:.3f} [PASS]")

    # -------------------------------------------------------------------------
    # CHECK 2: Unitarity Grid Convergence & Literature Benchmarks (Parallel)
    # -------------------------------------------------------------------------
    print("\n[Check 2] Direct Real-Frequency (GG)G Grid Convergence & Literature Benchmarks")
    conv_jobs = [
        ("Std  (96,16,1201,150)", 2.658, 0.0, dict(Np=96, p_max=16.0, Nw=1201, w_max=150.0)),
        ("Fine (128,20,2001,250)", 2.658, 0.0, dict(Np=128, p_max=20.0, Nw=2001, w_max=250.0)),
        ("Enss BEC (bEb=8,mu=-4)", -4.0, 2.0, dict(Np=96, p_max=16.0, Nw=1201, w_max=150.0)),
    ]
    with ProcessPoolExecutor(max_workers=3) as ex:
        conv_res = list(ex.map(_worker_grid_conv, conv_jobs))

    for lbl, t_tf, mu_ef, cp, smin, smax, ok in conv_res:
        print(f"  {lbl:24s}: T/TF={t_tf:.4f}, mu/EF={mu_ef:+.4f}, C/kF^4={cp:.4f}, SR=[{smin:.4f},{smax:.4f}], conv={ok}")
        assert ok and smin > 0.99 and smax < 1.01
    rel_grid_diff = abs(conv_res[0][1] - conv_res[1][1]) / conv_res[1][1]
    assert rel_grid_diff < 0.01, f"Grid convergence shift {rel_grid_diff}"
    assert abs(conv_res[0][1] - 0.1505) / 0.1505 < 0.03, "Unitarity Pini Table III T/TF check"
    assert abs(conv_res[2][1] - 0.52) / 0.52 < 0.08, "Enss Fig. 6 BEC T/TF check"
    print(f"  Grid convergence shift in T/TF = {100*rel_grid_diff:.2f}% (<1%), Pini/Enss benchmarks [PASS]")

    # -------------------------------------------------------------------------
    # CHECK 3: Full Direct Real-Frequency BCS-BEC Crossover & Scheme Verification
    #   Solves 35 independent (mu, a_inv) points fresh from bare Sigma_f = 0 in
    #   parallel, verifying Tc^+, T*_min brackets (lo=True, hi=False), the
    #   disconnected gap window, broadening-subtracted dN continuity, dimer onset
    #   milestones (mu_c=0, pole, k_L->0, 2-peak), and (G0G0)G / (G0G0)G0 schemes.
    # -------------------------------------------------------------------------
    print("\n[Check 3] Direct Real-Frequency BCS-BEC Crossover & Scheme Verification (35 parallel fresh solves)")
    g_bcs = dict(Np=96, p_max=18.0, Nw=1401, w_max=210.0)
    g_std = dict(Np=96, p_max=16.0, Nw=1201, w_max=150.0)

    pts_spec = [
        # --- (GG)G at Tc^+ across -0.90 <= v <= +1.00 (13 couplings spanning all 3 regimes) ---
        ("GGG_-0.90_Tc", "GGG", +9.6594, -3.2800, g_bcs),
        ("GGG_-0.70_Tc", "GGG", +7.3867, -2.3000, g_bcs),
        ("GGG_-0.50_Tc", "GGG", +5.6906, -1.5000, g_std),
        ("GGG_-0.15_Tc", "GGG", +3.4766, -0.4000, g_std),
        ("GGG_+0.00_Tc", "GGG", +2.6758,  0.0000, g_std),
        ("GGG_+0.30_Tc", "GGG", +1.0437, +0.7300, g_std),
        ("GGG_+0.40_Tc", "GGG", +0.4750, +0.9600, g_std),
        ("GGG_+0.46_Tc", "GGG", +0.1012, +1.0700, g_std),
        ("GGG_+0.51_Tc", "GGG", -0.1906, +1.1800, g_std),
        ("GGG_+0.56_Tc", "GGG", -0.4742, +1.2800, g_std),
        ("GGG_+0.61_Tc", "GGG", -0.8070, +1.3800, g_std),
        ("GGG_+0.66_Tc", "GGG", -1.1540, +1.4800, g_std),
        ("GGG_+0.71_Tc", "GGG", -1.4426, +1.5600, g_std),
        ("GGG_+0.83_Tc", "GGG", -2.3687, +1.8200, g_std),
        ("GGG_+1.00_Tc", "GGG", -3.6793, +2.1200, g_std),
        # --- T*_min brackets (lo: has_min=True, hi: has_min=False) across BCS, unitarity, BEC ---
        ("GGG_-0.50_lo", "GGG", +5.0834, -1.4196, g_std),
        ("GGG_-0.50_hi", "GGG", +4.8701, -1.3914, g_std),
        ("GGG_-0.15_lo", "GGG", +3.0474, -0.3753, g_std),
        ("GGG_-0.15_hi", "GGG", +2.9849, -0.3723, g_std),
        ("GGG_+0.00_lo", "GGG", +2.4393,  0.0000, g_std),
        ("GGG_+0.00_hi", "GGG", +2.3848,  0.0000, g_std),
        ("GGG_+0.00_T23","GGG", +1.6400,  0.0000, g_std),
        ("GGG_+0.30_lo", "GGG", +1.0240, +0.7184, g_std),
        ("GGG_+0.30_hi", "GGG", +1.0109, +0.7138, g_std),
        ("GGG_+0.56_dn", "GGG", -0.4224, +1.0694, g_std),
        ("GGG_+0.71_lo", "GGG", -1.1957, +1.3925, g_std),
        ("GGG_+0.71_hi", "GGG", -1.0861, +1.3464, g_std),
        ("GGG_+1.00_lo", "GGG", -1.9211, +1.3072, g_std),
        ("GGG_+1.00_hi", "GGG", -1.7521, +1.2219, g_std),
        # --- Direct real-frequency (G0G0)G and (G0G0)G0 scheme comparisons ---
        ("G0G0G_+0.00_Tc",  "G0G0G",  +1.5038,  0.0000, g_std),
        ("G0G0G_+0.40_Tc",  "G0G0G",  -0.3556, +0.8300, g_std),
        ("G0G0G_+0.50_Tc",  "G0G0G",  -0.8300, +1.0200, g_std),
        ("G0G0G0_+0.00_Tc", "G0G0G0", +1.5038,  0.0000, g_std),
        ("G0G0G0_+0.00_lo", "G0G0G0", +1.3058,  0.0000, g_std),
        ("G0G0G0_+0.00_hi", "G0G0G0", +1.2327,  0.0000, g_std),
    ]

    n_workers = min(len(pts_spec), os.cpu_count() or 8)
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        solved = list(ex.map(_worker_solve_point, pts_spec))
    S = {r["tag"]: r for r in solved}

    print(f"  {'Tag':<16s} {'v':>6s} {'T/TF':>7s} {'mu/EF':>7s} {'C_p':>6s} {'th':>9s} {'SR_min':>6s} {'min':>5s} {'depth':>6s} {'dNmax':>6s} {'kL':>5s} {'2pk':>5s} {'pole':>5s} {'rel':>7s}")
    for r in solved:
        print(f"  {r['tag']:<16s} {r['v']:+6.3f} {r['T_TF']:7.4f} {r['mu_EF']:+7.3f} {r['C_p']:6.3f} "
              f"{r['th']:+9.2e} {r['SR_min']:6.4f} {str(r['has_min']):>5s} {r['depth']:6.3f} "
              f"{r['dN_max']:6.3f} {r['kL']:5.2f} {str(r['has_2pk']):>5s} {str(r['has_pole']):>5s} {r['rel_err']:7.1e}")
    for r in solved:
        assert r["conv"] or r["rel_err"] < 1.5e-3, f"{r['tag']} did not converge (rel={r['rel_err']:.2e})"
        assert r["th"] < 0.0, f"{r['tag']} not in normal phase (th={r['th']})"
        if r["scheme"] != "G0G0G0":
            assert r["SR_min"] > 0.97, f"{r['tag']} sum rule {r['SR_min']}"

    # --- Quantitative Physics Assertions ---
    # 1. All Tc^+ points sit strictly in normal phase right at Thouless instability (-5e-4 < th < 0)
    for tag in [k for k in S if k.endswith("_Tc")]:
        assert -5e-4 < S[tag]["th"] < 0.0, f"{tag} thouless={S[tag]['th']}"

    # 2. Regime I (BCS & unitarity): narrow Fermi-surface pseudogap brackets
    for v_s, tlo_exp, thi_exp in [("-0.50", 0.124, 0.129), ("-0.15", 0.159, 0.162), ("+0.00", 0.165, 0.168), ("+0.30", 0.175, 0.178)]:
        r_tc, r_lo, r_hi = S[f"GGG_{v_s}_Tc"], S[f"GGG_{v_s}_lo"], S[f"GGG_{v_s}_hi"]
        assert r_tc["has_min"] and r_lo["has_min"] and (not r_hi["has_min"]), f"T*_min bracket failed for v={v_s}"
        assert abs(r_lo["T_TF"] - tlo_exp) < 0.004 and abs(r_hi["T_TF"] - thi_exp) < 0.004
    # Unitarity benchmarks & broadening separation (dN_max still ~0.05 near T = 0.23 T_F)
    assert 0.146 < S["GGG_+0.00_Tc"]["T_TF"] < 0.156 and 0.395 < S["GGG_+0.00_Tc"]["mu_EF"] < 0.410
    assert 0.06 < S["GGG_+0.00_Tc"]["depth"] < 0.12 and S["GGG_+0.00_T23"]["dN_max"] > 0.04

    # 3. Regime II (Disconnected gap / band-edge masking window: +0.46 <= v <= +0.61)
    #    ZERO local minimum even at Tc, YET continuous broadening-subtracted depression dN_max > 0.13!
    for v_s in ["+0.46", "+0.51", "+0.56", "+0.61"]:
        r = S[f"GGG_{v_s}_Tc"]
        assert (not r["has_min"]) and r["depth"] == 0.0, f"Expected NO local min at Tc for v={v_s}"
        assert r["dN_max"] > 0.13 and r["kL"] > 0.40
    assert S["GGG_+0.56_dn"]["dN_max"] > 0.085 and S["GGG_+0.56_dn"]["T_TF"] > 0.25
    # Exact mu_c=0 crossing between +0.46 and +0.51; bound-state pole onset between +0.51 and +0.56
    assert S["GGG_+0.46_Tc"]["mu_EF"] > 0.0 and S["GGG_+0.51_Tc"]["mu_EF"] < 0.0
    assert (not S["GGG_+0.51_Tc"]["has_pole"]) and S["GGG_+0.56_Tc"]["has_pole"]

    # 4. Regime III (Tightly bound molecular dimer gap: v >= +0.66)
    #    Re-emergence of DOS minimum + 2-peak A(k_L, w) at v=+0.66; k_L->0 by +0.71;
    #    steep climb of T*_min up to ~0.61 T_F at v=+1.00 (still << T_Saha(50%) due to Gamma_0 ~ 0.6 E_F!)
    assert S["GGG_+0.66_Tc"]["has_min"] and S["GGG_+0.66_Tc"]["has_2pk"] and S["GGG_+0.66_Tc"]["has_pole"]
    assert S["GGG_+0.71_Tc"]["kL"] == 0.0 and S["GGG_+0.71_lo"]["has_min"] and (not S["GGG_+0.71_hi"]["has_min"])
    assert S["GGG_+1.00_Tc"]["depth"] > 0.80 and S["GGG_+1.00_lo"]["has_min"] and (not S["GGG_+1.00_hi"]["has_min"])
    Tstar_100 = 0.5 * (S["GGG_+1.00_lo"]["T_TF"] + S["GGG_+1.00_hi"]["T_TF"])
    assert 0.59 < Tstar_100 < 0.64 and Tstar_100 < 0.35 * ts50_1 and S["GGG_+1.00_hi"]["gam_0"] > 0.50
    c_dimer_ratio = S["GGG_+1.00_Tc"]["C_p"] / ((4.0 / (3.0 * np.pi)) * S["GGG_+1.00_Tc"]["v"])
    assert 0.95 < c_dimer_ratio < 1.10

    # 5. Direct real-frequency scheme comparison: (G0G0)G vs (G0G0)G0 vs (GG)G
    assert (not S["G0G0G_+0.00_Tc"]["has_min"]) and S["G0G0G_+0.00_Tc"]["dN_max"] > 0.18
    assert (not S["G0G0G_+0.40_Tc"]["has_min"]) and S["G0G0G_+0.50_Tc"]["has_min"]
    assert S["G0G0G0_+0.00_Tc"]["has_min"] and S["G0G0G0_+0.00_Tc"]["depth"] > 0.35
    assert S["G0G0G0_+0.00_lo"]["has_min"] and (not S["G0G0G0_+0.00_hi"]["has_min"])

    elapsed = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL CHECKS PASSED cleanly in {elapsed:.1f}s (35 fresh real-frequency solves + theorems).")
    print(f"Key verified metrics: v=0 Tc={S['GGG_+0.00_Tc']['T_TF']:.4f}, T*_min={0.5*(S['GGG_+0.00_lo']['T_TF']+S['GGG_+0.00_hi']['T_TF']):.4f}; "
          f"gap v in [0.46,0.61]; v=1 T*_min={Tstar_100:.4f}, C/C_dim={c_dimer_ratio:.3f}.")
    print("=" * 78)
    return 0


if __name__ == "__main__":
    sys.exit(main())
