#!/usr/bin/env python3
r"""
Direct Real-Frequency Keldysh Luttinger-Ward (GG)G / (G0G0)G / (G0G0)G0 Solver Library
for Physics Commons Problem PC-001077 (PC-1077).

Units: hbar = k_B = 2m = T = 1 (m = 1/2, beta = 1, eps_p = p^2, E_F = T_F = k_F^2,
       v = 1/(k_F a) = a_inv / k_F, E_b = 2 * a_inv^2 for a > 0).

Key algorithmic elements:
  1. Exact-at-Tc Thouless-pinned iteration (Pini, Pieri & Strinati, Phys. Rev. B 99,
     094502 (2019), arXiv:1903.01960, Appendix B.3):
       inv_Gp(q, w) = -(Sigma_p^R(q, w) - Re Sigma_p^R(0, 0)) - eps_th,
     eliminating the infrared int dQ Gamma(Q)^2 iterative instability at Tc and reading
     off a_inv = 8*pi * Re Sigma_p^R(0, 0) at convergence.
  2. Branch-cut-safe, singularity-free 2D pair spectral cell integrator:
       - Smooth non-pole cells: 3x3 Gauss-Legendre on bilinear z(x, y) (eliminating
         corner-clamping branch-cut errors along Re z < 0, Im z -> 0+-).
       - Truly sharp-pole cells (has_pole & |Im z_mid| < 0.25 max(|b_r|, |c_r|)):
         un-clamped planar analytic formula with constant-Im fallback if a planar corner
         crosses Im=0, paired with exact 12-pt Gauss-Legendre in q for q^2 b(w_p(q)).
       - Near-(q=0, w=0) non-sharp/overdamped cells: 16x16 clustered 2D GL quadrature of
         q^2 b(w) A_p(q, w), strictly finite all the way to exact Tc (delta -> 0+), with
         effective fermion-loop weight q2bW / q_mid cancelling the odd [F(p+q)-F(|p-q|)]/q
         factor cleanly at q -> 0.
  3. Smooth causal vacuum subtraction Sigma_{p,ref}^R with 48-pt Gauss-Legendre exterior
     Kramers-Kronig tail, analytic fermion w^{-1/2} KK tail, exact Tan-contact density
     tail split, and 8x fine-p interpolated DOS.

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access.
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.fft import rfft, irfft, fft, ifft, next_fast_len
from scipy.optimize import brentq, least_squares
from scipy.special import lambertw, erfcx


# Precomputed Gauss-Legendre nodes/weights on [0, 1]
_GL3_X, _GL3_W = leggauss(3)
_GL3_U = 0.5 * (_GL3_X + 1.0)
_GL3_WT = 0.5 * _GL3_W

_GL12_X, _GL12_W = leggauss(12)
_GL12_U = 0.5 * (_GL12_X + 1.0)
_GL12_WT = 0.5 * _GL12_W

_GL16_X, _GL16_W = leggauss(16)
_GL16_U = 0.5 * (_GL16_X + 1.0)
_GL16_WT = 0.5 * _GL16_W
# Quadratic clustering u = t^2 near 0 to resolve small (q, w) scales down to delta = 0+
_CL_U = _GL16_U ** 2
_CL_WT = 2.0 * _GL16_U * _GL16_WT


# =============================================================================
# 1. Analytical Statistical, Non-Pairing DOS, & 3D Saha / Beth-Uhlenbeck Tools
# =============================================================================

def fermi(x):
    x = np.asarray(x, dtype=np.float64)
    out = np.empty_like(x, dtype=np.float64)
    pos = x >= 0
    ex = np.exp(-x[pos])
    out[pos] = ex / (1.0 + ex)
    exn = np.exp(x[~pos])
    out[~pos] = 1.0 / (1.0 + exn)
    return out


def bose_single(x):
    x = np.asarray(x, dtype=np.float64)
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


def n_ref_exact(omega, mu_eff, gamma):
    """Dimensionless non-pairing broadened 3D DOS N_ref(w)/N0 = Re sqrt(w + mu_eff + i Gamma)."""
    z = (np.asarray(omega, dtype=np.float64) + mu_eff) + 1j * gamma
    return np.real(np.sqrt(z))


def n_ref_derivs(omega, mu_eff, gamma):
    """Exact (N_ref, N_ref', N_ref'') for Re sqrt(w + mu_eff + i Gamma)."""
    z = (np.asarray(omega, dtype=np.float64) + mu_eff) + 1j * gamma
    f0 = np.real(np.sqrt(z))
    f1 = 0.5 * np.real(z ** (-0.5))
    f2 = -0.25 * np.real(z ** (-1.5))
    return f0, f1, f2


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
# 2. Core Real-Frequency Transforms, Integrators, and Radial Convolutions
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
    x_star = np.clip(
        np.where(cross & (np.abs(dr) > 1e-30), -r0 / np.where(np.abs(dr) > 1e-30, dr, 1.0), 0.5),
        0.0, 1.0,
    )
    p_eff = np.where(cross, np.sqrt(p0_2 + x_star * (p1_2 - p0_2)), p_rms)
    return p_eff * W


def cell_integrate_pair_2d(inv_Gp, q_grid, w_grid, eta_p=1e-10):
    """
    Branch-cut-safe, singularity-free 2D pair spectral cell integration returning:
      W_2d[k, n]           = (1/dw) int_{q_k}^{q_{k+1}} q dq   int_{w_n}^{w_{n+1}} dw A_p(q, w)
      bW_for_fermion[k, n] = q2bW_2d[k, n] / q_mid[k]
      q2bW_2d[k, n]        = (1/dw) int_{q_k}^{q_{k+1}} q^2 dq int_{w_n}^{w_{n+1}} dw b(w) A_p(q, w)
    """
    dw = w_grid[1] - w_grid[0]
    w_mid = 0.5 * (w_grid[:-1] + w_grid[1:])
    q_mid = 0.5 * (q_grid[:-1] + q_grid[1:])
    sgn_cell = np.where(w_mid > 0.0, 1.0, -1.0)[None, :]
    q0_2 = (q_grid[:-1] ** 2)[:, None]
    q1_2 = (q_grid[1:] ** 2)[:, None]
    dq2 = q1_2 - q0_2
    dp2_half = 0.5 * dq2
    dq_arr = (q_grid[1:] - q_grid[:-1])[:, None]

    def enforce_hp(z):
        im = np.imag(z)
        return np.real(z) + 1j * np.where(sgn_cell > 0, np.maximum(im, eta_p), np.minimum(im, -eta_p))

    z00 = enforce_hp(inv_Gp[:-1, :-1])
    z10 = enforce_hp(inv_Gp[1:, :-1])
    z01 = enforce_hp(inv_Gp[:-1, 1:])
    z11 = enforce_hp(inv_Gp[1:, 1:])

    # 1. Baseline 3x3 Gauss-Legendre on bilinear z(x, y) for all smooth/non-pole cells
    W_2d = np.zeros_like(z00, dtype=np.float64)
    q2bW_2d = np.zeros_like(z00, dtype=np.float64)
    b_cache = [
        bose_single(np.where(w_mid > 0, np.maximum(w_grid[:-1] + v * dw, 1e-12),
                             np.minimum(w_grid[:-1] + v * dw, -1e-12)))
        for v in _GL3_U
    ]
    for u, wu in zip(_GL3_U, _GL3_WT):
        q_u = q_grid[:-1, None] + u * dq_arr
        x_u = (q_u ** 2 - q0_2) / dq2
        z_y0 = (1.0 - x_u) * z00 + x_u * z10
        z_y1 = (1.0 - x_u) * z01 + x_u * z11
        for i_v, (v, wv) in enumerate(zip(_GL3_U, _GL3_WT)):
            z_uv = (1.0 - v) * z_y0 + v * z_y1
            A_uv = -(1.0 / np.pi) * np.imag(1.0 / z_uv)
            wt = wu * wv * dq_arr
            W_2d += wt * q_u * A_uv
            q2bW_2d += wt * (q_u ** 2) * b_cache[i_v][None, :] * A_uv

    W_2d = np.where(sgn_cell > 0, np.maximum(W_2d, 0.0), np.minimum(W_2d, 0.0))
    q2bW_2d = np.maximum(q2bW_2d, 0.0)

    # 2. Identify pole cells (Re z changes sign across the cell)
    z_mid = 0.25 * (z00 + z10 + z01 + z11)
    b = 0.5 * ((z10 - z00) + (z11 - z01))
    c = 0.5 * ((z01 - z00) + (z11 - z10))
    r00, r10, r01, r11 = np.real(z00), np.real(z10), np.real(z01), np.real(z11)
    has_pole = (np.minimum(np.minimum(r00, r10), np.minimum(r01, r11)) <= 0.0) & (
        np.maximum(np.maximum(r00, r10), np.maximum(r01, r11)) >= 0.0
    )
    cr, br = np.real(c), np.real(b)
    scale_r = np.maximum(np.abs(br), np.abs(cr))
    sharp_pole = has_pole & (np.abs(np.imag(z_mid)) < 0.25 * scale_r)

    # 3. Sharp-pole cells: un-clamped planar analytic formula + 12-pt GL in q along Re z = 0
    if np.any(sharp_pole):
        idx_k, idx_n = np.where(sharp_pole)
        sg = np.broadcast_to(sgn_cell, sharp_pole.shape)[idx_k, idx_n]
        zm = z_mid[idx_k, idx_n]
        bb = b[idx_k, idx_n].copy()
        cc = c[idx_k, idx_n].copy()
        p00 = zm - 0.5 * bb - 0.5 * cc
        p10 = zm + 0.5 * bb - 0.5 * cc
        p01 = zm - 0.5 * bb + 0.5 * cc
        p11 = zm + 0.5 * bb + 0.5 * cc
        # Guarantee all 4 planar corners lie strictly in the same open half-plane without breaking planarity
        bad_hp = (sg * np.minimum(np.minimum(np.imag(p00), np.imag(p10)),
                                  np.minimum(np.imag(p01), np.imag(p11)))) < 0.5 * eta_p
        if np.any(bad_hp):
            bb[bad_hp] = np.real(bb[bad_hp])
            cc[bad_hp] = np.real(cc[bad_hp])
            p00 = zm - 0.5 * bb - 0.5 * cc
            p10 = zm + 0.5 * bb - 0.5 * cc
            p01 = zm - 0.5 * bb + 0.5 * cc
            p11 = zm + 0.5 * bb + 0.5 * cc

        scale = np.maximum(np.abs(zm), 1e-30)
        sb = np.abs(bb) <= 1e-4 * scale
        sc = np.abs(cc) <= 1e-4 * scale
        I_p = np.empty_like(zm, dtype=np.complex128)
        m_bb = (~sb) & (~sc)
        if np.any(m_bb):
            I_p[m_bb] = (
                p11[m_bb] * np.log(p11[m_bb]) - p10[m_bb] * np.log(p10[m_bb])
                - p01[m_bb] * np.log(p01[m_bb]) + p00[m_bb] * np.log(p00[m_bb])
            ) / (bb[m_bb] * cc[m_bb])
        m_c = sb & (~sc)
        if np.any(m_c):
            I_p[m_c] = (np.log(zm[m_c] + 0.5 * cc[m_c]) - np.log(zm[m_c] - 0.5 * cc[m_c])) / cc[m_c]
        m_b = (~sb) & sc
        if np.any(m_b):
            I_p[m_b] = (np.log(zm[m_b] + 0.5 * bb[m_b]) - np.log(zm[m_b] - 0.5 * bb[m_b])) / bb[m_b]
        m_s = sb & sc
        if np.any(m_s):
            I_p[m_s] = 1.0 / zm[m_s]

        W_p = -(1.0 / np.pi) * dp2_half[idx_k, 0] * np.imag(I_p)
        W_p = np.where(sg > 0, np.maximum(W_p, 0.0), np.minimum(W_p, 0.0))
        W_2d[idx_k, idx_n] = W_p

        rm_, br_, cr_ = np.real(zm), np.real(bb), np.real(cc)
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
        Vmask = np.stack([v0, v1, v2, v3], axis=1)
        ok = np.sum(Vmask, axis=1) >= 2
        if np.any(ok):
            kk, nn = idx_k[ok], idx_n[ok]
            Xo, Vo = X_pts[ok], Vmask[ok]
            x_min = np.min(np.where(Vo, Xo, np.inf), axis=1)
            x_max = np.max(np.where(Vo, Xo, -np.inf), axis=1)
            rm_o, br_o, cr_o = rm_[ok], br_[ok], cr_[ok]
            qa = np.sqrt(q0_2[kk, 0] + x_min * dq2[kk, 0])
            qb = np.sqrt(q0_2[kk, 0] + x_max * dq2[kk, 0])
            pos_m = w_mid[nn] > 0.0
            vert = (qb - qa) < 1e-10
            q_seg = qa[:, None] + (qb - qa)[:, None] * _GL12_U[None, :]
            x_seg = (q_seg ** 2 - q0_2[kk, 0:1]) / dq2[kk, 0:1]
            cr_o_safe = np.where(np.abs(cr_o) > eps_s, cr_o, 1.0)
            y_seg = np.clip(0.5 - (rm_o[:, None] + br_o[:, None] * (x_seg - 0.5)) / cr_o_safe[:, None], 0.0, 1.0)
            w_seg = w_grid[nn, None] + y_seg * dw
            w_seg = np.where(pos_m[:, None], np.maximum(w_seg, 1e-12), np.minimum(w_seg, -1e-12))
            b_seg = bose_single(w_seg)
            num_q = np.sum(_GL12_WT[None, :] * (q_seg ** 2) * b_seg, axis=1) * (qb - qa)
            den_q = 0.5 * (qb ** 2 - qa ** 2)
            ratio = np.where(
                ~vert & (den_q > 1e-30),
                num_q / np.where(den_q > 1e-30, den_q, 1.0),
                np.sqrt(0.5 * (q0_2[kk, 0] + q1_2[kk, 0])) * bose_single(w_mid[nn]),
            )
            q2bW_2d[kk, nn] = np.maximum(ratio * W_p[ok], 0.0)

    # 4. Near-(q=0, w=0) non-sharp / overdamped critical cells: 16x16 clustered 2D GL quadrature
    truly_sharp = has_pole & (np.abs(np.imag(z_mid)) < 0.05 * scale_r)
    near_00 = (~truly_sharp) & (np.arange(len(q_grid) - 1)[:, None] < 16) & (np.abs(w_mid[None, :]) < 3.0)
    if np.any(near_00):
        ik_n, in_n = np.where(near_00)
        qa_n = q_grid[ik_n]
        qb_n = q_grid[ik_n + 1]
        wa_n = w_grid[in_n]
        sgn_n = np.where(w_mid[in_n] > 0.0, 1.0, -1.0)
        q_g = qa_n[:, None] + (qb_n - qa_n)[:, None] * _CL_U[None, :]
        x_g = (q_g ** 2 - q0_2[ik_n, 0:1]) / dq2[ik_n, 0:1]
        y_g = np.where(sgn_n[:, None] > 0, _CL_U[None, :], (1.0 - _CL_U)[None, :])
        wty = np.broadcast_to(_CL_WT[None, :], y_g.shape)
        z00_n, z10_n, z01_n, z11_n = z00[ik_n, in_n], z10[ik_n, in_n], z01[ik_n, in_n], z11[ik_n, in_n]
        xm = x_g[:, :, None]
        ym = y_g[:, None, :]
        z_xy = (
            (1.0 - xm) * (1.0 - ym) * z00_n[:, None, None]
            + xm * (1.0 - ym) * z10_n[:, None, None]
            + (1.0 - xm) * ym * z01_n[:, None, None]
            + xm * ym * z11_n[:, None, None]
        )
        im_xy = np.imag(z_xy)
        z_xy = np.real(z_xy) + 1j * np.where(sgn_n[:, None, None] > 0, np.maximum(im_xy, eta_p), np.minimum(im_xy, -eta_p))
        A_xy = -(1.0 / np.pi) * np.imag(1.0 / z_xy)
        w_xy = wa_n[:, None] + y_g * dw
        w_xy = np.where(sgn_n[:, None] > 0, np.maximum(w_xy, 1e-12), np.minimum(w_xy, -1e-12))
        b_xy = bose_single(w_xy)[:, None, :]
        val_q2b = (qb_n - qa_n) * np.sum(_CL_WT[None, :, None] * wty[:, None, :] * (q_g[:, :, None] ** 2) * b_xy * A_xy, axis=(1, 2))
        val_W = (qb_n - qa_n) * np.sum(_CL_WT[None, :, None] * wty[:, None, :] * q_g[:, :, None] * A_xy, axis=(1, 2))
        q2bW_2d[ik_n, in_n] = np.maximum(val_q2b, 0.0)
        W_2d[ik_n, in_n] = np.where(sgn_n > 0, np.maximum(val_W, 0.0), np.minimum(val_W, 0.0))

    bW_for_fermion = q2bW_2d / q_mid[:, None]
    return W_2d, bW_for_fermion, q2bW_2d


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
    return (1.0 / np.pi) * (
        diff_im(wp_neg) @ (1.0 / (wp_neg[:, None] - w_safe[None, :]))
        + diff_im(wp_pos) @ (1.0 / (wp_pos[:, None] - w_safe[None, :]))
    )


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


# =============================================================================
# 3. Main Self-Consistent Solver (Exact-at-Tc Pini B.3 AND General T > Tc)
# =============================================================================

def solve_lw_realfreq(
    mu, a_inv=None, pin_tc=False, scheme="GGG",
    Np=96, p_max=16.0, Nw=1201, w_max=150.0,
    max_iter=90, tol=2.0e-4, mix=0.25, eta_f=1e-8, eta_p=1e-10, eps_th=1e-9,
    init_sigma_f=None, stop_if_superfluid=False
):
    """
    Solve the real-frequency Keldysh Luttinger-Ward equations for scheme in
    {"GGG", "G0G0G", "G0G0G0"}.
      - If pin_tc=True (Pini et al. 2019, Appendix B.3): pins the Thouless criterion
        Re[inv_Gp(0, 0)] = -eps_th at every iteration and determines a_inv = 8*pi*Re Sigma_p(0,0)
        at convergence (zero infrared instability!).
      - If pin_tc=False: solves at fixed (mu, a_inv) in the normal phase T > Tc.
    """
    if (not pin_tc) and (a_inv is None):
        raise ValueError("a_inv must be supplied when pin_tc=False")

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

    sigma_f = (
        init_sigma_f.copy()
        if (init_sigma_f is not None and init_sigma_f.shape == (Np, Nw))
        else np.zeros((Np, Nw), dtype=np.complex128)
    )

    def build_fermion(sig_f):
        inv_G_ext = np.empty((Np_ext, Nw), dtype=np.complex128)
        eps_p = p_ext[:, None] ** 2
        inv_G_ext[:Np, :] = (w_grid[None, :] + mu - eps_p[:Np, :] - sig_f) + 1j * eta_f
        inv_G_ext[Np:, :] = (w_grid[None, :] + mu - eps_p[Np:, :]) + 1j * eta_f
        W_f_ext = np.maximum(cell_integrate_spectral_1d(inv_G_ext, p_ext), 0.0)
        F_f = np.zeros((Np_ext, Nw), dtype=np.float64)
        F_f[1:, :] = np.cumsum(W_f_ext, axis=0)
        return W_f_ext[:Np - 1, :], F_f, inv_G_ext

    _, F_f0, _ = build_fermion(np.zeros((Np, Nw), dtype=np.complex128))
    aa_x, aa_g, aa_f = [], [], []
    converged, sf_streak, thouless, rel = False, 0, np.nan, 1.0
    n_iters = 1 if scheme == "G0G0G0" else max_iter

    for it in range(n_iters):
        if scheme in ("G0G0G0", "G0G0G") or (it == 0 and init_sigma_f is None):
            sig_p = sig_p1
        else:
            W_fc, F_fc, _ = build_fermion(sigma_f)
            im_p = radial_freq_convolve_boson(W_fc, F_fc, w_grid, q_grid)
            sig_p = (re_pref_corr + hilbert_kk_fft(im_p - np.imag(sig_pref), dw)) + 1j * im_p

        if pin_tc:
            re_sigp_00 = float(np.real(sig_p[0, idx0]))
            inv_Gp = (re_sigp_00 - eps_th) - sig_p
            thouless = -eps_th
            clamped = False
        else:
            inv_Gp = (a_inv / (8.0 * np.pi)) - sig_p
            thouless = float(np.real(inv_Gp[0, idx0]))
            clamp_lim = 12 if init_sigma_f is None else 5
            clamped = (scheme == "GGG" and it < clamp_lim and thouless > -1e-6)
            if clamped:
                inv_Gp = inv_Gp - (thouless + 1e-4)
            if stop_if_superfluid and not clamped:
                if thouless > 1e-4:
                    sf_streak += 1
                    if sf_streak >= 3:
                        break
                else:
                    sf_streak = 0

        W2, bW2, q2bW2 = cell_integrate_pair_2d(inv_Gp, q_grid, w_grid, eta_p=eta_p)
        F_sig = F_f0 if scheme == "G0G0G0" else build_fermion(sigma_f)[1]
        im_sf_new = radial_freq_convolve_fermion_2d(W2, bW2, F_sig, w_grid, p_grid)
        sigma_f_new = hilbert_kk_fft(im_sf_new, dw, tail_type="fermion_sqrt", omega=w_grid) + 1j * im_sf_new

        rel = float(np.max(np.abs(sigma_f_new - sigma_f))) / max(float(np.max(np.abs(sigma_f_new))), 1e-8)
        if scheme == "G0G0G0" or (rel < tol and it >= 3 and not clamped):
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

    if pin_tc:
        re_sigp_00 = float(np.real(sig_p[0, idx0]))
        a_inv_out = 8.0 * np.pi * re_sigp_00
        inv_Gp = (re_sigp_00 - eps_th) - sig_p
        thouless = -eps_th
    else:
        a_inv_out = float(a_inv)
        inv_Gp = (a_inv_out / (8.0 * np.pi)) - sig_p
        thouless = float(np.real(inv_Gp[0, idx0]))

    W2, bW2, q2bW2 = cell_integrate_pair_2d(inv_Gp, q_grid, w_grid, eta_p=eta_p)

    # 8x fine-p interpolated DOS (eliminates weak-BCS momentum-shell rippling)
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
    C_pair = float((1.0 / (8.0 * np.pi ** 2)) * np.sum(q2bW2) * dw)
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
    # Check sum rule over physical momentum range p <= min(p_as, 4*k_F) as well as p <= p_as
    i_phys = max(min(int(np.searchsorted(p_grid, min(p_as, 4.0 * k_F))), ias), 5)
    return {
        "scheme": scheme, "pin_tc": bool(pin_tc),
        "mu": float(mu), "a_inv": float(a_inv_out), "converged": bool(converged),
        "rel_err": float(rel), "iters": int(it + 1),
        "thouless": float(thouless), "k_F": float(k_F), "E_F": float(E_F),
        "T_TF": float(1.0 / E_F), "mu_EF": float(mu / E_F), "v": float(a_inv_out / k_F),
        "C_pair_kF4": float(C_pair / (k_F ** 4)), "C_tail_kF4": float(C_tail / (k_F ** 4)),
        "SR_min": float(np.min(sr[:ias])), "SR_max": float(np.max(sr[:ias])),
        "SR_phys_min": float(np.min(sr[:i_phys])),
        "p_grid": p_grid, "w_grid": w_grid, "dos": dos, "N0": float(k_F / (4.0 * np.pi ** 2)),
        "A_f": A_f, "sigma_f": sigma_f, "inv_Gp": inv_Gp,
    }


def find_tc_at_v(v_target, mu_guess, scheme="GGG", tol_v=1.5e-3, max_steps=6, **kw):
    """
    Use Pini Appendix B.3 exact-at-Tc solver with secant updates on mu to hit
    exact v = v_target (|v - v_target| < tol_v).
    """
    r0 = solve_lw_realfreq(mu_guess, pin_tc=True, scheme=scheme, **kw)
    if abs(r0["v"] - v_target) < tol_v:
        return r0
    # Second point with small step
    dv_dmu = -0.18 if v_target < 0 else (-0.20 if v_target < 0.6 else -0.10)
    mu1 = mu_guess + np.clip((v_target - r0["v"]) / dv_dmu, -1.5, 1.5)
    r1 = solve_lw_realfreq(mu1, pin_tc=True, scheme=scheme, init_sigma_f=r0["sigma_f"], **kw)
    best = r1 if abs(r1["v"] - v_target) < abs(r0["v"] - v_target) else r0
    mu_a, v_a = mu_guess, r0["v"]
    mu_b, v_b = mu1, r1["v"]
    r_prev = r1
    for _ in range(max_steps):
        if abs(best["v"] - v_target) < tol_v:
            break
        if abs(v_b - v_a) < 1e-6:
            break
        mu_c = mu_b + np.clip((v_target - v_b) * (mu_b - mu_a) / (v_b - v_a), -1.5, 1.5)
        r_c = solve_lw_realfreq(mu_c, pin_tc=True, scheme=scheme, init_sigma_f=r_prev["sigma_f"], **kw)
        if abs(r_c["v"] - v_target) < abs(best["v"] - v_target):
            best = r_c
        mu_a, v_a = mu_b, v_b
        mu_b, v_b = mu_c, r_c["v"]
        r_prev = r_c
    return best


def solve_at_v_T(v_t, T_t, prev_r, scheme="GGG", gkw=None, max_secant=5, tol_T=6e-3, tol_v=4e-3):
    """
    Solve at constant coupling v = v_t and target temperature T/T_F = T_t in the normal phase.
    Setting a_inv = v_t / sqrt(T_t) guarantees v / sqrt(T/T_F) = v_t / sqrt(T_t) identically,
    so solving the 1D root T_TF(mu; a_inv) = T_t simultaneously locks both T/T_F and v!
    """
    gkw = gkw or {}
    a_inv = v_t / np.sqrt(T_t)
    if abs(v_t) < 1e-9:
        mu0 = prev_r["mu_EF"] / T_t
        if T_t > prev_r["T_TF"] and mu0 >= prev_r["mu"] - 0.03:
            mu0 = prev_r["mu"] - 0.25
    elif v_t > 0.4:
        mu0 = -(a_inv ** 2) + (prev_r["mu"] + prev_r["a_inv"] ** 2) - 1.0 * np.log(max(T_t / prev_r["T_TF"], 0.5))
    else:
        mu0 = prev_r["mu_EF"] / T_t

    if scheme in ("G0G0G", "G0G0G0"):
        while bare_thouless_value(mu0, a_inv) > -5e-4:
            mu0 -= 0.15

    r = solve_lw_realfreq(mu0, a_inv=a_inv, pin_tc=False, scheme=scheme,
                          init_sigma_f=prev_r["sigma_f"], max_iter=70, tol=2.5e-4,
                          stop_if_superfluid=True, **gkw)
    # If initial guess landed superfluid, push mu down until normal!
    tries = 0
    while (r["thouless"] >= -1e-7 or not r["converged"]) and tries < 6:
        mu0 -= 0.35
        r = solve_lw_realfreq(mu0, a_inv=a_inv, pin_tc=False, scheme=scheme,
                              init_sigma_f=prev_r["sigma_f"], max_iter=70, tol=2.5e-4,
                              stop_if_superfluid=True, **gkw)
        tries += 1

    if abs(v_t) < 1e-9 and abs(r["T_TF"] - T_t) / T_t < tol_T:
        return r

    mu_prev, f_prev = r["mu"], np.log(r["T_TF"] / T_t)
    mu_cur, f_cur = mu_prev, f_prev
    for step in range(max_secant):
        if abs(r["T_TF"] - T_t) / T_t < tol_T and abs(r["v"] - v_t) < tol_v:
            break
        if step == 0 or abs(f_cur - f_prev) < 1e-5:
            sl = 1.2 if r["mu"] < 0.5 else max(1.2, 0.7 * r["mu"])
            dmu = float(np.clip(sl * f_cur, -1.0, 1.0))
        else:
            dmu = float(np.clip(-f_cur * (mu_cur - mu_prev) / (f_cur - f_prev), -1.0, 1.0))
        mu_try = r["mu"] + dmu
        if scheme in ("G0G0G", "G0G0G0") and bare_thouless_value(mu_try, a_inv) > -2e-4:
            mu_try = r["mu"] + 0.5 * dmu
            if bare_thouless_value(mu_try, a_inv) > -2e-4:
                break
        rt = solve_lw_realfreq(mu_try, a_inv=a_inv, pin_tc=False, scheme=scheme,
                               init_sigma_f=r["sigma_f"], max_iter=70, tol=2.5e-4,
                               stop_if_superfluid=True, **gkw)
        if rt["converged"] and rt["thouless"] < -1e-7:
            mu_prev, f_prev = mu_cur, f_cur
            r = rt
            mu_cur, f_cur = r["mu"], np.log(r["T_TF"] / T_t)
        else:
            mu_try2 = r["mu"] + 0.4 * dmu
            rt2 = solve_lw_realfreq(mu_try2, a_inv=a_inv, pin_tc=False, scheme=scheme,
                                    init_sigma_f=r["sigma_f"], max_iter=70, tol=2.5e-4,
                                    stop_if_superfluid=True, **gkw)
            if rt2["converged"] and rt2["thouless"] < -1e-7:
                mu_prev, f_prev = mu_cur, f_cur
                r = rt2
                mu_cur, f_cur = r["mu"], np.log(r["T_TF"] / T_t)
            else:
                break
    return r


# =============================================================================
# 4. DOS, Slope-Competition (Point 2), & Microscopic Dimer-Onset Diagnostics
# =============================================================================

def analyze_dos(res):
    w, E_F, k_F, N0 = res["w_grid"], res["E_F"], res["k_F"], res["N0"]
    w_EF = w / E_F
    dos_n = res["dos"] / N0
    idx0 = len(w) // 2

    # 1. Raw DOS local minimum near chemical potential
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

    # 2. Broadening-subtracted Hartree reference DOS N_ref = Re sqrt(w + mu_eff + i Gamma_bg)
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
    ls = least_squares(
        lambda pr: np.real(np.sqrt((wf + pr[0]) + 1j * max(pr[1], 1e-6))) - nf,
        p0, bounds=([-6.0, g_lo], [3.0, 5.0]),
    )
    mu_eff, gam_bg = float(ls.x[0]), float(ls.x[1])
    N_ref, N_ref_p, N_ref_pp = n_ref_derivs(w_EF, mu_eff, gam_bg)
    dN_curve = N_ref - dos_n
    m0 = (w_EF >= -0.6) & (w_EF <= 0.5)
    im_max = int(np.argmax(dN_curve[m0]))
    w_dN_max = float(w_EF[m0][im_max])
    dN_0 = float(dN_curve[idx0])
    dN_max = float(dN_curve[m0][im_max])

    # 3. Exact slope-competition diagnostics (Point 2): N'(w) = N_ref'(w) + delta_N'(w)
    N_p = np.gradient(dos_n, w_EF)
    delta_Np = N_p - N_ref_p
    win = (w_EF >= -0.8) & (w_EF <= 0.4)
    iw_min_Np = np.where(win)[0][int(np.argmin(N_p[win]))]
    iw_min_dNp = np.where(win)[0][int(np.argmin(delta_Np[win]))]

    # 4. Unified Luttinger wavevector k_L / k_F and 2-peak diagnostic
    A_f = res["A_f"]
    diff_H = (
        np.max(A_f[:, (w_EF >= -4.0) & (w_EF < 0.0)], axis=1)
        - np.max(A_f[:, (w_EF >= 0.0) & (w_EF <= 4.0)], axis=1)
    )
    k_L = 0.0
    if diff_H[0] > 0.0:
        for ip in range(len(p_grid) - 1):
            if diff_H[ip] > 0.0 and diff_H[ip + 1] <= 0.0:
                k_L = float(p_grid[ip] + (diff_H[ip] / (diff_H[ip] - diff_H[ip + 1])) * (p_grid[ip + 1] - p_grid[ip]))
                break
    Ak = A_f[int(np.argmin(np.abs(p_grid - k_L))), (w_EF >= -3.0) & (w_EF <= 3.0)]
    n_pk = sum(1 for i in range(1, len(Ak) - 1) if Ak[i] > Ak[i - 1] and Ak[i] > Ak[i + 1] and Ak[i] > 0.02 * np.max(Ak))

    # 5. Bound-state pole diagnostic in inv_Gp(0, w >= 0)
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
        "has_min": bool(has_min), "w_min_EF": float(w_min), "dip_depth": float(depth),
        "dN_0": dN_0, "dN_max": dN_max, "w_dN_max": w_dN_max,
        "mu_eff": mu_eff, "gam_bg": gam_bg, "gam_w_EF": gam_w, "gam_0_EF": gam_0,
        "U_H_EF": float(U_H / E_F), "hit_glo": bool(abs(gam_bg - g_lo) < 1e-4),
        "Nref_0": float(N_ref[idx0]), "N_0": float(dos_n[idx0]),
        "Nref_p_0": float(N_ref_p[idx0]), "Nref_pp_0": float(N_ref_pp[idx0]),
        "N_p_min": float(N_p[iw_min_Np]), "w_Np_min": float(w_EF[iw_min_Np]),
        "Nref_p_w": float(N_ref_p[iw_min_Np]), "neg_dNp_w": float(-delta_Np[iw_min_Np]),
        "max_neg_dNp": float(-delta_Np[iw_min_dNp]), "w_dNp_min": float(w_EF[iw_min_dNp]),
        "k_L_kF": float(k_L / k_F), "has_2pk": bool(n_pk >= 2), "has_pole": bool(has_pole),
    }


def extract_crossing(traj, field, thresh):
    """
    Given a temperature-sorted trajectory (list of point dicts starting at Tc), find the
    first downward crossing of `field` below `thresh` by linear interpolation.
    Returns dict with {status, T_star, lo_idx, hi_idx}:
      - "below_at_Tc": field(Tc) < thresh
      - "crossed":     cleanly bracketed between traj[lo_idx] (>= thresh) and traj[hi_idx] (< thresh)
      - "above_Tmax":  still >= thresh at T_max
    """
    if not traj:
        return {"status": "empty", "T_star": None, "lo_idx": None, "hi_idx": None}
    if traj[0][field] < thresh:
        return {"status": "below_at_Tc", "T_star": None, "lo_idx": None, "hi_idx": None}
    for i in range(len(traj) - 1):
        y0, y1 = traj[i][field], traj[i + 1][field]
        if y0 >= thresh and y1 < thresh:
            T0, T1 = traj[i]["T_TF"], traj[i + 1]["T_TF"]
            frac = (y0 - thresh) / (y0 - y1) if abs(y0 - y1) > 1e-12 else 0.5
            return {"status": "crossed", "T_star": float(T0 + frac * (T1 - T0)), "lo_idx": i, "hi_idx": i + 1}
    return {"status": "above_Tmax", "T_star": float(traj[-1]["T_TF"]), "lo_idx": len(traj) - 1, "hi_idx": None}


def compact_record(res, feat):
    """Extract JSON-serializable summary record for a solved (mu, a_inv) point."""
    def _clean(x):
        if isinstance(x, (bool, np.bool_)):
            return bool(x)
        if isinstance(x, (int, np.integer)):
            return int(x)
        if x is None:
            return None
        fx = float(x)
        return None if (np.isnan(fx) or np.isinf(fx)) else fx

    rec = {
        "scheme": res["scheme"], "pin_tc": bool(res["pin_tc"]),
        "mu": _clean(res["mu"]), "a_inv": _clean(res["a_inv"]),
        "v": _clean(res["v"]), "T_TF": _clean(res["T_TF"]), "mu_EF": _clean(res["mu_EF"]),
        "k_F": _clean(res["k_F"]), "E_F": _clean(res["E_F"]),
        "C_pair_kF4": _clean(res["C_pair_kF4"]), "C_tail_kF4": _clean(res["C_tail_kF4"]),
        "thouless": _clean(res["thouless"]), "converged": bool(res["converged"]),
        "rel_err": _clean(res["rel_err"]), "iters": int(res["iters"]),
        "SR_min": _clean(res["SR_min"]), "SR_max": _clean(res["SR_max"]),
        "SR_phys_min": _clean(res["SR_phys_min"]),
    }
    for k, val in feat.items():
        rec[k] = _clean(val)
    return rec
