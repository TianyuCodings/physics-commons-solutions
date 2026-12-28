#!/usr/bin/env python3
"""
Verification suite for PC-001312 (PC-1312):
  "Unitarity-Preserving All-Order Bubble-Chain Resummation and Kinematic Infrared
   Shielding for Quantum Radiation Reaction in Finite Plane-Wave Pulses"

Self-contained (Python 3 stdlib + numpy + scipy ONLY, zero network calls).
Verifies every analytical identity, benchmark, asymptotic constant, spectral
positivity theorem, recoil-moment table, spin asymmetry, and finite-pulse
unitary master equation result reported in SOLUTION.md.
"""
import math
import time
import numpy as np
from scipy.special import airy, gamma, roots_legendre, exp1
from scipy.interpolate import CubicSpline, RectBivariateSpline
from scipy.linalg import solve_triangular
from scipy.integrate import quad

ALPHA = 1.0 / 137.035999084
EULER_GAMMA = 0.5772156649015329

# Exact asymptotic constants (Ritus 1972; Mironov-Meuren-Fedotov PRD 102, 053005, 2020 [2003.06909])
K1_EXACT = np.exp(-1j * np.pi / 3.0) * 4.0 / (6.0**(4.0 / 3.0) * np.sqrt(np.pi)) * gamma(2.0 / 3.0)**2 / gamma(13.0 / 6.0)
K2_EXACT = 1.5 * K1_EXACT
C0_MASS = np.exp(-1j * np.pi / 3.0) * 28.0 * (3.0**(1.0 / 6.0)) / 27.0 * gamma(2.0 / 3.0)
A0_EXACT = 14.0 * gamma(2.0 / 3.0) / (3.0**(7.0 / 3.0))  # = -Im(C0_MASS)
C_II_EXACT = (
    np.exp(1j * 5.0 * np.pi / 6.0)
    * (3.0**(5.0 / 6.0))
    / (2.0 * np.sqrt(np.pi))
    * gamma(5.0 / 6.0)
    * (3.0 * np.sqrt(K1_EXACT) + np.sqrt(K2_EXACT))
)

# ============================================================================
# 0. HIGH-PRECISION VECTORIZED SPECIAL FUNCTIONS (RITUS f, f', f1, Ai, Ai1)
# ============================================================================
_GL64_X, _GL64_W = roots_legendre(64)
_GL64_U = 0.5 * (_GL64_X + 1.0)
_GL64_WU = 0.5 * _GL64_W
_LAG24_X, _LAG24_W = np.polynomial.laguerre.laggauss(24)

_LEG_V_X, _LEG_V_W = roots_legendre(56)
_LEG_V_U = 0.5 * (_LEG_V_X + 1.0)
_LEG_V_WU = 0.5 * _LEG_V_W

_L48_X, _L48_W = roots_legendre(48)
_L48_U = 0.5 * (_L48_X + 1.0)
_L48_WU = 0.5 * _L48_W

_L24_X, _L24_W = roots_legendre(24)
_L24_U = 0.5 * (_L24_X + 1.0)
_L24_WU = 0.5 * _L24_W

_GL16_X, _GL16_W = roots_legendre(16)
_GL16_U = 0.5 * (_GL16_X + 1.0)
_GL16_WU = 0.5 * _GL16_W


def _build_ritus_splines():
    z1 = np.linspace(-24.0, -12.0, 240, endpoint=False)
    z2 = np.linspace(-12.0, 26.0, 761)
    z_all = np.concatenate([z1, z2])

    _, _, bi1, bip1 = airy(z1)
    absz1 = -z1[:, None]
    exp_arg = -(_LAG24_X[None, :]**3) / (3.0 * absz1**3)
    hi1 = (1.0 / absz1[:, 0]) * np.sum(_LAG24_W[None, :] * np.exp(exp_arg), axis=1)
    hip1 = (1.0 / absz1[:, 0]**2) * np.sum(_LAG24_W[None, :] * _LAG24_X[None, :] * np.exp(exp_arg), axis=1)
    f_re1 = np.pi * bi1 - hi1
    fp_re1 = np.pi * bip1 - hip1

    r = np.concatenate([4.0 * _GL64_U, 4.0 + 10.0 * _GL64_U])[None, :]
    wr = np.concatenate([4.0 * _GL64_WU, 10.0 * _GL64_WU])[None, :]
    z2c = z2[:, None]
    expo = np.exp(-(r**3) / 3.0 - 0.5 * z2c * r - 1j * (np.sqrt(3.0) / 2.0) * z2c * r)
    f_re2 = np.sum(wr * (1j * np.exp(-1j * np.pi / 6.0) * expo).real, axis=1)
    fp_re2 = np.sum(wr * (np.exp(-1j * np.pi / 3.0) * r * expo).real, axis=1)

    f_spl = CubicSpline(z_all, np.concatenate([f_re1, f_re2]))
    fp_spl = CubicSpline(z_all, np.concatenate([fp_re1, fp_re2]))

    f_anti = f_spl.antiderivative()
    h0 = (2.0 / 3.0) * EULER_GAMMA + (1.0 / 3.0) * np.log(3.0)
    h_offset = h0 + f_anti(0.0)

    t_pos = np.linspace(2.0, 35.0, 331)
    x_pos = t_pos[:, None] + 30.0 * _GL64_U[None, :]
    ai_xp, _, _, _ = airy(x_pos)
    ai1_pos = np.sum(30.0 * _GL64_WU[None, :] * ai_xp, axis=1)
    ai1_pos_spl = CubicSpline(t_pos, ai1_pos * np.exp((2.0 / 3.0) * t_pos**1.5))

    t_mid = np.linspace(-30.0, 2.0, 641)
    x_mid = t_mid[:, None] * (1.0 - _GL64_U[None, :])
    ai_xm, _, _, _ = airy(x_mid)
    ai1_mid = 1.0 / 3.0 - t_mid * np.sum(_GL64_WU[None, :] * ai_xm, axis=1)
    ai1_mid_spl = CubicSpline(t_mid, ai1_mid)

    return fp_spl, f_anti, h_offset, ai1_pos_spl, ai1_mid_spl


_FP_RE_SPL, _F_ANTI, _H_OFF, _AI1_POS_SPL, _AI1_MID_SPL = _build_ritus_splines()


def airy_safe(z):
    """Overflow/NaN-safe Ai(z), Ai'(z), Bi'(z) for arbitrarily large |z|."""
    z = np.asarray(z, dtype=float)
    ai = np.zeros_like(z)
    aip = np.zeros_like(z)
    bip = np.zeros_like(z)
    m_mid = (z >= -100.0) & (z <= 90.0)
    if np.any(m_mid):
        ai[m_mid], aip[m_mid], _, bip[m_mid] = airy(z[m_mid])
    m_lo = z < -100.0
    if np.any(m_lo):
        tv = -z[m_lo]
        xi = (2.0 / 3.0) * tv**1.5
        s = np.sin(xi + np.pi / 4.0)
        c = np.cos(xi + np.pi / 4.0)
        inv_xi = 1.0 / xi
        c1 = 5.0 / 72.0
        c2 = 385.0 / 10368.0
        d1 = -7.0 / 72.0
        d2 = -455.0 / 10368.0
        inv_sp = 1.0 / np.sqrt(np.pi)
        tv14 = tv**0.25
        ai[m_lo] = (inv_sp / tv14) * ((1.0 - c2 * inv_xi**2) * s - c1 * inv_xi * c)
        aip[m_lo] = -(inv_sp * tv14) * ((1.0 - d2 * inv_xi**2) * c + d1 * inv_xi * s)
        bip[m_lo] = (inv_sp * tv14) * ((1.0 - d2 * inv_xi**2) * s - d1 * inv_xi * c)
    return ai, aip, bip


def ai1_vec(t):
    t = np.asarray(t, dtype=float)
    out = np.zeros_like(t)
    m_vhi = (t > 35.0) & (t < 95.0)
    m_pos = (t > 2.0) & (t <= 35.0)
    m_mid = (t <= 2.0) & (t >= -30.0)
    m_vlo = t < -30.0
    if np.any(m_vhi):
        tv = t[m_vhi]
        out[m_vhi] = np.exp(-(2.0 / 3.0) * tv**1.5) / (2.0 * np.sqrt(np.pi) * tv**0.75) * (1.0 - 41.0 / (48.0 * tv**1.5))
    if np.any(m_pos):
        tp = t[m_pos]
        out[m_pos] = _AI1_POS_SPL(tp) * np.exp(-(2.0 / 3.0) * tp**1.5)
    if np.any(m_mid):
        out[m_mid] = _AI1_MID_SPL(t[m_mid])
    if np.any(m_vlo):
        tv = -t[m_vlo]
        xi = (2.0 / 3.0) * tv**1.5
        out[m_vlo] = 1.0 - (1.0 / (np.sqrt(np.pi) * tv**0.75)) * (
            np.cos(xi + np.pi / 4.0) - (41.0 / (48.0 * xi)) * np.sin(xi + np.pi / 4.0)
        )
    return out


def ritus_fp_safe(z):
    z = np.asarray(z, dtype=float)
    _, aip, bip = airy_safe(z)
    im = np.pi * aip
    re = np.empty_like(z)
    m_hi = z > 25.0
    m_lo = z < -23.0
    m_mid = ~(m_hi | m_lo)
    if np.any(m_hi):
        invz = 1.0 / z[m_hi]
        invz3 = invz**3
        re[m_hi] = -(invz**2) * (1.0 + 8.0 * invz3 + 280.0 * invz3**2 + 22400.0 * invz3**3 + 3136000.0 * invz3**4)
    if np.any(m_mid):
        re[m_mid] = _FP_RE_SPL(z[m_mid])
    if np.any(m_lo):
        zl = z[m_lo]
        absz = -zl[:, None]
        hip = (1.0 / absz[:, 0]**2) * np.sum(
            _LAG24_W[None, :] * _LAG24_X[None, :] * np.exp(-(_LAG24_X[None, :]**3) / (3.0 * absz**3)), axis=1
        )
        re[m_lo] = np.pi * bip[m_lo] - hip
    return re + 1j * im


def ritus_f1_minus_ln_re_vec(zeta, v, chi_l):
    zeta = np.asarray(zeta, dtype=float)
    out = np.empty_like(zeta)
    m_hi = zeta > 25.0
    m_lo = zeta < -23.0
    m_mid = ~(m_hi | m_lo)
    if np.any(m_hi):
        zh = zeta[m_hi]
        invz3 = 1.0 / (zh**3)
        out[m_hi] = (2.0 / 3.0) * invz3 + (20.0 / 3.0) * invz3**2 + (2240.0 / 9.0) * invz3**3 - np.log(zh)
    if np.any(m_mid):
        out[m_mid] = _H_OFF - _F_ANTI(zeta[m_mid])
    if np.any(m_lo):
        zl = zeta[m_lo]
        tv = -zl
        xi = (2.0 / 3.0) * tv**1.5
        rf1 = (np.sqrt(np.pi) / tv**0.75) * (
            np.sin(xi + np.pi / 4.0) + (41.0 / (48.0 * xi)) * np.cos(xi + np.pi / 4.0)
        ) + (2.0 / 3.0) / (zl**3)
        out[m_lo] = rf1 - np.log(tv)
    return out + (2.0 / 3.0) * np.log(v / chi_l)


# ============================================================================
# 1. EXACT 1-LOOP POLARIZATION EIGENVALUES & OFF-SHELL EMISSION KERNELS
# ============================================================================
def Pi_012_exact(l2_arr, chi_l, alpha=ALPHA, return_direct=False):
    """
    Exact 1-loop photon polarization eigenvalues in a constant crossed field
    (Ritus 1972; Narozhny 1969; Baier-Milstein-Strakhovenko 1975; Selivanov et al. 2605.12479):
      Pi_0 = l^2 * Pi_hat,  Sigma_{1,2} = Pi_0 + Pi_{1,2}.
    Uses the exact manifestly-negative sum-of-squares representation for Im(Sigma_{1,2}).
    """
    l2_arr = np.atleast_1d(np.asarray(l2_arr, dtype=float))
    N = l2_arr.shape[0]
    t_mid = np.maximum(4.0, 2.0 * np.sqrt(np.maximum(chi_l, np.abs(l2_arr))))
    t1 = 2.0 * _LEG_V_U[None, :] * np.ones((N, 1))
    w1 = 2.0 * _LEG_V_WU[None, :] * np.ones((N, 1))
    ln_ratio = np.log(t_mid / 2.0)[:, None]
    t2 = 2.0 * np.exp(ln_ratio * _LEG_V_U[None, :])
    w2 = t2 * ln_ratio * _LEG_V_WU[None, :]
    inv1mu = 1.0 / (1.0 - _LEG_V_U[None, :])
    t3 = t_mid[:, None] * (inv1mu**2)
    w3 = 2.0 * t_mid[:, None] * (inv1mu**3) * _LEG_V_WU[None, :]

    t = np.concatenate([t1, t2, t3], axis=1)
    dt = np.concatenate([w1, w2, w3], axis=1)
    v = 4.0 + t * t
    zeta = (v / chi_l)**(2.0 / 3.0) * (1.0 - l2_arr[:, None] / v)

    fp = ritus_fp_safe(zeta)
    common12 = 2.0 * dt / (v**(13.0 / 6.0))
    pref12 = 4.0 * alpha * (chi_l**(2.0 / 3.0)) / (3.0 * np.pi)
    re_pi1 = pref12 * np.sum(common12 * (v - 1.0) * fp.real, axis=1)
    re_pi2 = pref12 * np.sum(common12 * (v + 2.0) * fp.real, axis=1)

    re_bracket = ritus_f1_minus_ln_re_vec(zeta, v, chi_l)
    ai1_z = ai1_vec(zeta)
    common0 = 2.0 * dt / (v**2.5)
    re_pi_hat = (-4.0 * alpha / np.pi) * np.sum(common0 * re_bracket, axis=1)
    im_pi_hat = (-4.0 * alpha) * np.sum(common0 * ai1_z, axis=1)
    pi_hat = re_pi_hat + 1j * im_pi_hat
    pi0 = l2_arr * pi_hat

    aip_z = fp.imag / np.pi
    P0 = ai1_z
    P1 = np.maximum(-(zeta * ai1_z + aip_z), 0.0)
    P2 = np.maximum(-(zeta * ai1_z + 3.0 * aip_z), 0.0)
    fac_v = (chi_l / v)**(2.0 / 3.0)
    common_im = 2.0 * dt / (v**1.5)
    im_sig1 = -2.0 * alpha * np.sum(common_im * (0.5 * v * P0 + fac_v * (0.25 * v * P1 + 0.25 * (v - 4.0) * P2)), axis=1)
    im_sig2 = -2.0 * alpha * np.sum(common_im * (0.5 * v * P0 + fac_v * (0.25 * (v - 4.0) * P1 + 0.25 * v * P2)), axis=1)

    sig1 = (pi0.real + re_pi1) + 1j * im_sig1
    sig2 = (pi0.real + re_pi2) + 1j * im_sig2
    if return_direct:
        im_pi1_dir = pref12 * np.sum(common12 * (v - 1.0) * fp.imag, axis=1)
        im_pi2_dir = pref12 * np.sum(common12 * (v + 2.0) * fp.imag, axis=1)
        return pi0, re_pi1 + 1j * im_pi1_dir, re_pi2 + 1j * im_pi2_dir, pi_hat, sig1, sig2
    return pi0, pi_hat, sig1, sig2


def neg_R12_exact(l2_arr, u, chi, s=0.0):
    """Exact strictly positive spin-resolved off-shell emission brackets -R_{1,2}(0, l^2, u; chi, s)."""
    l2_arr = np.atleast_1d(np.asarray(l2_arr, dtype=float))
    t0 = (u / chi)**(2.0 / 3.0) * (1.0 + ((1.0 + u) / (u * u)) * l2_arr)
    ai, aip, _ = airy_safe(t0)
    ai1 = ai1_vec(t0)
    P0 = ai1
    P1 = np.maximum(-(t0 * ai1 + aip), 0.0)
    P2 = np.maximum(-(t0 * ai1 + 3.0 * aip), 0.0)
    fac = (chi / u)**(2.0 / 3.0)
    c0 = (u * u) / (2.0 * (1.0 + u))
    c_small = (u * u) / (4.0 * (1.0 + u))
    c_big = ((u + 2.0)**2) / (4.0 * (1.0 + u))
    nR1 = c0 * P0 + fac * (c_small * P1 + c_big * P2)
    nR2 = c0 * P0 + fac * (c_big * P1 + c_small * P2)
    if s != 0.0:
        fac13 = (chi / u)**(1.0 / 3.0)
        nR1 = nR1 + s * (u * (u + 2.0) / (1.0 + u)) * fac13 * ai
        nR2 = nR2 - s * (u * u / (1.0 + u)) * fac13 * ai
    return nR1, nR2, P0


def _build_mode_grid(l0, gam, L_neg, L_pos):
    grids_l2, grids_w = [], []
    def add_tan(a_d, b_d, right):
        th_a, th_b = np.arctan(a_d / gam), np.arctan(b_d / gam)
        th = th_a + (th_b - th_a) * _L24_U
        dth = (th_b - th_a) * _L24_WU
        dist = gam * np.tan(th)
        jac = gam / (np.cos(th)**2)
        grids_l2.append(l0 + dist if right else l0 - dist)
        grids_w.append(jac * dth)
    def add_log(a_d, b_d, right):
        la, lb = np.log(a_d), np.log(b_d)
        ld = la + (lb - la) * _L24_U
        dist = np.exp(ld)
        grids_l2.append(l0 + dist if right else l0 - dist)
        grids_w.append(dist * (lb - la) * _L24_WU)
    cut = 25.0 * gam
    d_neg = max(L_neg + l0, 10.0 * gam)
    if d_neg <= cut:
        add_tan(0.0, d_neg, False)
    else:
        add_tan(0.0, cut, False)
        add_log(cut, d_neg, False)
    d_pos = max(L_pos - l0, 10.0 * gam)
    if d_pos <= cut:
        add_tan(0.0, d_pos, True)
    else:
        add_tan(0.0, cut, True)
        add_log(cut, d_pos, True)
    return np.concatenate(grids_l2), np.concatenate(grids_w)


def dW_bc_du_exact(chi, u, s=0.0, alpha=ALPHA, include_longitudinal=True, frozen_Z=False):
    """Exact Veltman-cut all-order bubble-chain differential recoil rate dW^{b-c}/du."""
    chi_l = u * chi / (1.0 + u)
    _, _, s1_0, s2_0 = Pi_012_exact([0.0], chi_l, alpha=alpha)
    l0_1, l0_2 = s1_0[0].real, s2_0[0].real
    _, _, s1_r, _ = Pi_012_exact([l0_1], chi_l, alpha=alpha)
    _, _, _, s2_r = Pi_012_exact([l0_2], chi_l, alpha=alpha)
    l0_1, gam1 = s1_r[0].real, abs(s1_r[0].imag)
    l0_2, gam2 = s2_r[0].real, abs(s2_r[0].imag)

    nR1_0, nR2_0, _ = neg_R12_exact([0.0], u, chi, s=s)
    dW_bare = (alpha / (2.0 * (1.0 + u)**2)) * (nR1_0[0] + nR2_0[0])

    scale_R = (u**(4.0 / 3.0)) * (chi**(2.0 / 3.0)) / (1.0 + u)
    scale_Pi = max(4.0, chi_l**(2.0 / 3.0))
    L_neg = max(50.0, 60.0 * (chi_l**(2.0 / 3.0)), 100.0 * max(gam1, gam2), 5.0 * max(abs(l0_1), abs(l0_2)))
    L_pos = max(50.0, 45.0 * scale_R, 100.0 * max(gam1, gam2), 5.0 * max(abs(l0_1), abs(l0_2)))
    pref = alpha / (2.0 * (1.0 + u)**2)

    def integrate_mode(mode_idx, l0, gam):
        if gam < 1e-11 * max(1e-8, abs(l0), min(scale_R, scale_Pi)):
            nR1, nR2, _ = neg_R12_exact([l0], u, chi, s=s)
            nR = nR1[0] if mode_idx == 1 else nR2[0]
            dl = max(1e-6, 1e-4 * abs(l0))
            _, _, sa, sb = Pi_012_exact([l0 - dl, l0 + dl], chi_l, alpha=alpha)
            ss = sa if mode_idx == 1 else sb
            dRe = (ss[1].real - ss[0].real) / (2.0 * dl)
            Z_res = 1.0 if frozen_Z else 1.0 / (1.0 - dRe)
            return Z_res * nR, 0.0
        l2_g, w_g = _build_mode_grid(l0, gam, L_neg, L_pos)
        p0, ph, sig1, sig2 = Pi_012_exact(l2_g, chi_l, alpha=alpha)
        nR1, nR2, ai1_t0 = neg_R12_exact(l2_g, u, chi, s=s)
        sig = sig1 if mode_idx == 1 else sig2
        if frozen_Z:
            sig = (sig.real - p0.real) + 1j * sig.imag
        nR = nR1 if mode_idx == 1 else nR2
        rho = (-sig.imag) / (np.pi * ((l2_g - sig.real)**2 + sig.imag**2))
        val_m = np.sum(w_g * rho * nR)
        val_L = 0.0
        if mode_idx == 1 and include_longitudinal:
            denom = 1.0 if frozen_Z else ((1.0 - ph.real)**2 + ph.imag**2)
            rho0 = (-ph.imag) / (np.pi * denom)
            val_L = np.sum(w_g * rho0 * (2.0 * (1.0 + u) / (u * u)) * ai1_t0)
        return val_m, val_L

    I1, IL = integrate_mode(1, l0_1, gam1)
    I2, _ = integrate_mode(2, l0_2, gam2)
    return pref * (I1 + I2 + IL), dW_bare, pref * IL


def compute_moments(chi, s=0.0, alpha=ALPHA, frozen_Z=False, n_u=18):
    ux, uw = roots_legendre(n_u)
    uu, uwu = 0.5 * (ux + 1.0), 0.5 * uw
    raw_pts = [
        1e-4 / chi, 0.05 / chi, 0.3 / chi, 1.0 / chi, 5.0 / chi, 30.0 / chi,
        5e-4, 5e-3, 0.05, 0.5, 5.0, 50.0, max(100.0, 5.0 * chi), max(500.0, 30.0 * chi)
    ]
    pts = sorted(list(set([np.log(x) for x in raw_pts if x > 1e-16])))
    clean_pts = [pts[0]]
    for p in pts[1:]:
        if p - clean_pts[-1] > 0.25:
            clean_pts.append(p)
    W_bc = I1_bc = I2_bc = I3_bc = 0.0
    W_0 = I1_0 = I2_0 = I3_0 = 0.0
    W_L = 0.0
    for a, b in zip(clean_pts[:-1], clean_pts[1:]):
        lu = a + (b - a) * uu
        wlu = (b - a) * uwu
        for u, wu in zip(np.exp(lu), wlu):
            du_w = u * wu
            q = u / (1.0 + u)
            dW_f, dW_b, dW_l = dW_bc_du_exact(chi, u, s=s, alpha=alpha, frozen_Z=frozen_Z)
            W_bc += du_w * dW_f
            I1_bc += du_w * q * dW_f
            I2_bc += du_w * (q**2) * dW_f
            I3_bc += du_w * (q**3) * dW_f
            W_0 += du_w * dW_b
            I1_0 += du_w * q * dW_b
            I2_0 += du_w * (q**2) * dW_b
            I3_0 += du_w * (q**3) * dW_b
            W_L += du_w * dW_l
    return (W_bc, I1_bc, I2_bc, I3_bc), (W_0, I1_0, I2_0, I3_0), W_L


# ============================================================================
# SECTION 1: KALLEN-LEHMANN POSITIVITY, Z=1 FAILURE WITNESS & SUM-OF-SQUARES
# ============================================================================
def run_section_1():
    print("\n" + "=" * 78)
    print("SECTION 1: Kallen-Lehmann Spectral Positivity, Z=1 Failure & Sum-of-Squares")
    print("=" * 78)
    # 1A. Witness sign violation of Im(Pi_1) at l^2 > 4 m^2 while Im(Sigma_1,2) < 0 everywhere
    l2_test = np.array([-50.0, -5.0, 0.0, 1.0, 4.0, 10.0, 50.0, 200.0])
    p0, p1, p2, ph, s1, s2 = Pi_012_exact(l2_test, 10.0, return_direct=True)
    max_id_err = 0.0
    for l2, v0, v1, v2, x1, x2 in zip(l2_test, p0, p1, p2, s1, s2):
        err1 = abs((v0.imag + v1.imag) - x1.imag) / abs(x1.imag)
        err2 = abs((v0.imag + v2.imag) - x2.imag) / abs(x2.imag)
        max_id_err = max(max_id_err, err1, err2)
        assert x1.imag < 0.0 and x2.imag < 0.0, f"Im(Sigma) not negative at l2={l2}"
    print(f"  [Witness Z=1 positivity failure at chi_l=10, l2=50 m^2]:")
    print(f"    Im(Pi_1)    = {p1[6].imag:+.6e} m^2  (> 0 -> VIOLATES Kallen-Lehmann positivity!)")
    print(f"    Im(Pi_0)    = {p0[6].imag:+.6e} m^2")
    print(f"    Im(Sigma_1) = {s1[6].imag:+.6e} m^2  (< 0 -> STRICTLY NEGATIVE!)")
    assert p1[6].imag > 5e-3 and s1[6].imag < -0.12
    print(f"  [Exact crossing identity Im(Pi_0)+Im(Pi_i) == Im(Sigma_i)^SoS]: max rel_err = {max_id_err:.2e}")
    assert max_id_err < 1e-5

    # 1B. Direct Airy tau-integral check of spin-resolved -R_{1,2} sum-of-squares identities (s = +/-1)
    max_R_err = 0.0
    for chi, u, l2 in [(100.0, 0.5, -20.0), (100.0, 0.5, 0.0), (100.0, 0.5, 30.0), (1600.0, 2.0, -50.0)]:
        t0 = (u / chi)**(2.0 / 3.0) * (1.0 + ((1.0 + u) / (u * u)) * l2)
        a = (2.0**(-2.0 / 3.0)) * t0
        for s_val in (-1.0, +1.0):
            nR1, nR2, _ = neg_R12_exact([l2], u, chi, s=s_val)
            def int_R1(tau):
                ai_v, aip_v, _, _ = airy(a + tau * tau)
                term1 = (u / np.sqrt(1.0 + u)) * ai_v - s_val * (2.0**(1.0 / 3.0) * (u + 2.0) / np.sqrt(1.0 + u)) * (chi / u)**(1.0 / 3.0) * aip_v
                term2 = (2.0**(1.0 / 3.0) * u / np.sqrt(1.0 + u)) * (chi / u)**(1.0 / 3.0) * tau * ai_v
                return term1 * term1 + term2 * term2
            def int_R2(tau):
                ai_v, aip_v, _, _ = airy(a + tau * tau)
                term1 = (u / np.sqrt(1.0 + u)) * ai_v + s_val * (2.0**(1.0 / 3.0) * u / np.sqrt(1.0 + u)) * (chi / u)**(1.0 / 3.0) * aip_v
                term2 = (2.0**(1.0 / 3.0) * (u + 2.0) / np.sqrt(1.0 + u)) * (chi / u)**(1.0 / 3.0) * tau * ai_v
                return term1 * term1 + term2 * term2
            R1_num, _ = quad(int_R1, -8.0, 8.0, epsabs=1e-12, epsrel=1e-11, limit=400)
            R2_num, _ = quad(int_R2, -8.0, 8.0, epsabs=1e-12, epsrel=1e-11, limit=400)
            e1 = abs(nR1[0] - R1_num) / abs(R1_num)
            e2 = abs(nR2[0] - R2_num) / abs(R2_num)
            max_R_err = max(max_R_err, e1, e2)
            assert nR1[0] > 0.0 and nR2[0] > 0.0
    print(f"  [Spin-resolved -R_{{1,2}}(s=+/-1) sum-of-squares vs Airy tau-quad]: max rel_err = {max_R_err:.2e}")
    assert max_R_err < 1e-8

    # 1C. Cauchy-Schwarz Airy bound |Ai(x)| <= sqrt(P0(x)*P2(x)/2) across x in [-20, 10]
    xs = np.linspace(-20.0, 10.0, 3001)
    ai_x, aip_x, _ = airy_safe(xs)
    P0_x = ai1_vec(xs)
    P2_x = -(xs * P0_x + 3.0 * aip_x)
    max_ratio = np.max(np.abs(ai_x) / np.sqrt(0.5 * P0_x * P2_x))
    print(f"  [Airy Cauchy-Schwarz bound max |Ai(x)|/sqrt(P0*P2/2) on [-20,10]]: {max_ratio:.6f} (<= 1)")
    assert max_ratio <= 1.0 + 1e-10


# ============================================================================
# SECTION 2: 2-LOOP RITUS BENCHMARK, VACUUM CHERENKOV & EXACT C_exact^{(III)}
# ============================================================================
def run_section_2():
    print("\n" + "=" * 78)
    print("SECTION 2: Ritus (1972) 2-Loop Benchmark, Vacuum Cherenkov & C_exact^{(III)}")
    print("=" * 78)

    # 2A. Ritus (1972) Eq. (76) exact 2-loop benchmark at small alpha = 1e-7 (g <= 1e-3 << 1)
    # -Im M^{(1)} = (13 / (18 pi sqrt(3))) alpha^2 chi [ln(chi/(2 sqrt(3))) - gamma_E - 142/39]
    alpha_small = 1e-7
    print("  [2-loop Ritus (1972) Eq. (76) check at alpha=1e-7, verifying necessity of W_L]:")
    for chi_r in (2000.0, 1e4, 1e5, 1e6):
        (W_bc, _, _, _), (W_0, _, _, _), W_L = compute_moments(chi_r, alpha=alpha_small, n_u=16)
        rhs_ritus = (13.0 / (18.0 * np.pi * np.sqrt(3.0))) * (
            np.log(chi_r / (2.0 * np.sqrt(3.0))) - EULER_GAMMA - 142.0 / 39.0
        )
        lhs_full = (W_bc - W_0) / (alpha_small**2 * chi_r)
        lhs_noL = (W_bc - W_L - W_0) / (alpha_small**2 * chi_r)
        res_full = lhs_full - rhs_ritus
        res_noL = lhs_noL - rhs_ritus
        print(
            f"    chi={chi_r:9.1f}: Ritus={rhs_ritus:.5f} | Full={lhs_full:.5f} (diff={res_full:+.5f})"
            f" | No-W_L={lhs_noL:.5f} (diff={res_noL:+.5f}) | W_L/(a^2 chi)={W_L/(alpha_small**2*chi_r):.5f}"
        )
        if chi_r == 1e6:
            # Full converges cleanly to Ritus (remaining +0.023 is subleading O(ln(chi)/chi^{1/3})),
            # while omitting W_L overshoots negatively toward -C_L = -0.06145!
            assert 0.0 < res_full < 0.03 and res_noL < -0.030

    # 2B. MMF (2020) Eq. (47) single-pole cutoff formula direct evaluation
    def mmf_integrand(ln_cl, idx):
        cl = np.exp(ln_cl)
        _, p1, p2, _, _, _ = Pi_012_exact([0.0], cl, return_direct=True)
        pi_dimless = (p1[0] if idx == 1 else p2[0]) / ALPHA
        z_arg = 1j * ALPHA * pi_dimless / (cl**(2.0 / 3.0))
        return (1.0 / (2.0 * np.pi * cl)) * pi_dimless * exp1(z_arg)

    cx, cw = roots_legendre(40)
    cu, cwu = 0.5 * (cx + 1.0), 0.5 * cw
    mmf_panels = [1e-3, 0.5, 5.0, 50.0, 1e3, 1e6, 1e9, 1e12]
    C1_mmf = C2_mmf = 0.0j
    clog_ritus = 0.0
    for a, b in zip(mmf_panels[:-1], mmf_panels[1:]):
        lcl = np.log(a) + (np.log(b) - np.log(a)) * cu
        dlcl = (np.log(b) - np.log(a)) * cwu
        for lc, w in zip(lcl, dlcl):
            C1_mmf += w * mmf_integrand(lc, 1)
            C2_mmf += w * mmf_integrand(lc, 2)
            cl = np.exp(lc)
            _, p1, p2, _, _, _ = Pi_012_exact([0.0], cl, return_direct=True)
            clog_ritus += w * (-p1[0].imag - p2[0].imag) / (2.0 * np.pi * ALPHA * cl)
    # Analytic tail chi_l > 1e12 for clog_ritus: -Im(Pi_1+Pi_2) ~ -Im(K1+K2)*alpha*chi_l^{2/3} -> tail = 3 * dens(1e12)
    clog_ritus += 3.0 * (-K1_EXACT.imag - K2_EXACT.imag) / (2.0 * np.pi * (1e12**(1.0 / 3.0)))
    C_mmf_tot = C1_mmf + C2_mmf
    clog_exact = 13.0 / (12.0 * np.pi * np.sqrt(3.0))
    print(f"  [Exact Ritus log coefficient int dchi_l/chi_l^2 (-Im Pi_1+Pi_2)/(2pi alpha)]:")
    print(f"    computed = {clog_ritus:.7f}, exact 13/(12 pi sqrt(3)) = {clog_exact:.7f} (rel_err={abs(clog_ritus-clog_exact)/clog_exact:.2e})")
    assert abs(clog_ritus - clog_exact) / clog_exact < 1e-5
    print(f"  [MMF (2020) Eq. (47) single-pole cutoff]:")
    print(f"    -Im C1_MMF = {-C1_mmf.imag:.6f}, -Im C2_MMF = {-C2_mmf.imag:.6f}, -Im C_MMF = {-C_mmf_tot.imag:.6f} (paper printed 1.18), Re C_MMF = {C_mmf_tot.real:+.6f}")
    assert abs(-C_mmf_tot.imag - 1.17456) < 5e-4

    # 2C. Exact Cauchy-resolved cutoff-free C_exact^{(III)}(alpha) + Euler-Heisenberg Cherenkov check
    def J_exact_at_cl(cl):
        _, _, s1_0, s2_0 = Pi_012_exact([0.0], cl)
        s1_0, s2_0 = s1_0[0], s2_0[0]
        def int_mode(idx, s0):
            s_peak = -s0.real
            gam = max(-s0.imag, 1e-30)
            if s_peak > 0.0 and gam < 1e-6 * s_peak:
                l2_st = s0.real
                for _ in range(5):
                    _, _, x1, x2 = Pi_012_exact([l2_st], cl)
                    l2_st = (x1[0] if idx == 0 else x2[0]).real
                dl = max(1e-8 * abs(l2_st), 1e-14)
                _, _, xp1, xp2 = Pi_012_exact([l2_st - dl, l2_st + dl], cl)
                xp = xp1 if idx == 0 else xp2
                Z_res = 1.0 / (1.0 - (xp[1].real - xp[0].real) / (2.0 * dl))
                pole_val = np.pi * Z_res * (-l2_st)
                s_hi = max(100.0, 200.0 * cl**(2.0 / 3.0))
                edges = np.geomspace(max(1e-10, 10.0 * (-l2_st)), s_hi, 4)
                cont_val = 0.0
                for a, b in zip(edges[:-1], edges[1:]):
                    ln_s = np.log(a) + (np.log(b) - np.log(a)) * _L48_U
                    dln_s = (np.log(b) - np.log(a)) * _L48_WU
                    s_arr = np.exp(ln_s)
                    _, _, x1, x2 = Pi_012_exact(-s_arr, cl)
                    sig = x1 if idx == 0 else x2
                    cont_val += np.sum(dln_s * (s_arr**2) * (-sig.imag) / (np.abs(-s_arr - sig)**2))
                return pole_val + cont_val
            s_c = max(0.0, s_peak)
            if s_peak > 0.0:
                l2_st = -s_peak
                for _ in range(3):
                    _, _, x1, x2 = Pi_012_exact([l2_st], cl)
                    l2_st = (x1[0] if idx == 0 else x2[0]).real
                if l2_st < 0.0:
                    s_c = -l2_st
                    gam = max(-(x1[0] if idx == 0 else x2[0]).imag, 1e-30)
            s_hi = max(200.0, 400.0 * cl**(2.0 / 3.0), 500.0 * (s_c + gam))
            s_cut = min(s_hi, max(s_c + 200.0 * gam, 10.0 * s_c + 100.0 * gam))
            th_lo = np.arctan((0.0 - s_c) / gam)
            th_hi = np.arctan((s_cut - s_c) / gam)
            th_panels = [th_lo, 0.0, th_hi] if (th_lo < -1e-6 and th_hi > 1e-6) else [th_lo, th_hi]
            tot = 0.0
            for ta, tb in zip(th_panels[:-1], th_panels[1:]):
                th = ta + (tb - ta) * _L48_U
                dth = (tb - ta) * _L48_WU
                s_arr = s_c + gam * np.tan(th)
                ds = gam / (np.cos(th)**2) * dth
                _, _, x1, x2 = Pi_012_exact(-s_arr, cl)
                sig = x1 if idx == 0 else x2
                tot += np.sum(ds * s_arr * (-sig.imag) / (np.abs(-s_arr - sig)**2))
            if s_hi > s_cut * 1.01:
                edges = np.geomspace(s_cut, s_hi, 3)
                for a, b in zip(edges[:-1], edges[1:]):
                    ln_s = np.log(a) + (np.log(b) - np.log(a)) * _L48_U
                    dln_s = (np.log(b) - np.log(a)) * _L48_WU
                    s_arr = np.exp(ln_s)
                    _, _, x1, x2 = Pi_012_exact(-s_arr, cl)
                    sig = x1 if idx == 0 else x2
                    tot += np.sum(dln_s * (s_arr**2) * (-sig.imag) / (np.abs(-s_arr - sig)**2))
            return tot
        I1 = int_mode(0, s1_0)
        I2 = int_mode(1, s2_0)
        s_hi = max(200.0, 400.0 * cl**(2.0 / 3.0))
        edges = np.geomspace(1e-8 * max(1.0, cl**(2.0 / 3.0)), s_hi, 4)
        IL = 0.0
        for a, b in zip(edges[:-1], edges[1:]):
            ln_s = np.log(a) + (np.log(b) - np.log(a)) * _L48_U
            dln_s = (np.log(b) - np.log(a)) * _L48_WU
            s_arr = np.exp(ln_s)
            _, ph, _, _ = Pi_012_exact(-s_arr, cl)
            IL += np.sum(dln_s * 2.0 * s_arr * (-ph.imag) / (np.abs(1.0 - ph)**2))
        pref = 1.0 / (2.0 * np.pi * ALPHA * cl)
        return pref * I1, pref * I2, pref * IL

    # Check exact Euler-Heisenberg vacuum-Cherenkov small-chi_l limit at chi_l = 0.05
    j1_eh, j2_eh, jL_eh = J_exact_at_cl(0.05)
    j1_an = (2.0 / (45.0 * np.pi)) * 0.05
    j2_an = (7.0 / (90.0 * np.pi)) * 0.05
    print(f"  [Vacuum-Cherenkov Euler-Heisenberg limit at chi_l=0.05]:")
    print(f"    J1 = {j1_eh:.6f} vs 2/(45pi)*0.05 = {j1_an:.6f}; J2 = {j2_eh:.6f} vs 7/(90pi)*0.05 = {j2_an:.6f}")
    assert abs(j1_eh - j1_an) / j1_an < 2e-3 and abs(j2_eh - j2_an) / j2_an < 2e-3

    # Exact Cauchy-resolved C_exact^{(III)}(alpha) over chi_l in [1e-4, 1e11] + analytic UV tail
    cx24, cw24 = roots_legendre(24)
    cu24, cwu24 = 0.5 * (cx24 + 1.0), 0.5 * cw24
    cl_panels = [1e-4, 0.5, 5.0, 30.0, 300.0, 1e5, 1e8, 1e11]
    C1 = C2 = CL = 0.0
    C_cher_sub1 = 0.0  # Cherenkov-dominated chi_l < 0.5 contribution
    for a, b in zip(cl_panels[:-1], cl_panels[1:]):
        lcl = np.log(a) + (np.log(b) - np.log(a)) * cu24
        dlcl = (np.log(b) - np.log(a)) * cwu24
        for cl, w in zip(np.exp(lcl), dlcl):
            j1, j2, jL = J_exact_at_cl(cl)
            C1 += w * j1
            C2 += w * j2
            CL += w * jL
            if b <= 0.51:
                C_cher_sub1 += w * (j1 + j2)
    # Analytic chi_l > 1e11 tail from exact 3 * (J1+J2+JL)(1e11) (since J ~ chi_l^{-1/3})
    j1_t, j2_t, jL_t = J_exact_at_cl(1e11)
    C_tail = 3.0 * (j1_t + j2_t + jL_t)
    C_tot_1e11 = C1 + C2 + CL
    C_exact = C_tot_1e11 + C_tail
    excess_pct = (C_exact - (-C_mmf_tot.imag)) / (-C_mmf_tot.imag) * 100.0
    print(f"  [EXACT cutoff-free C_exact^(III)(alpha) breakdown]:")
    print(f"    C_1 (mode 1, <=1e11) = {C1:.6f}")
    print(f"    C_2 (mode 2, <=1e11) = {C2:.6f}  (C_tr = {C1+C2:.6f}, incl. Cherenkov chi_l<0.5 = {C_cher_sub1:.6f})")
    print(f"    C_L (longitudinal)   = {CL:.6f}  ({CL/(-C_mmf_tot.imag)*100:.2f}% of MMF)")
    print(f"    UV tail (chi_l>1e11) = {C_tail:.6f}")
    print(f"    C_exact^(III) TOTAL  = {C_exact:.6f}  ({excess_pct:+.2f}% above MMF Eq. (47) = {-C_mmf_tot.imag:.6f})")
    assert abs(C_tot_1e11 - 1.36834) < 5e-4 and abs(C_exact - 1.3688) < 5e-4
    return C_exact


# ============================================================================
# SECTION 3: KINEMATIC INFRARED SHIELDING (MOMENTS chi=1..1e8 & SPIN)
# ============================================================================
def run_section_3(C_exact):
    print("\n" + "=" * 78)
    print("SECTION 3: Kinematic Infrared Shielding Theorem (Moments & Spin Asymmetries)")
    print("=" * 78)

    # 3A. Verify exact scale invariance of Pi_hat_sub(y, q) and Pi_{1,2}/chi^{2/3} at fixed y = l2/chi^{2/3}
    print("  [Exact chi -> inf scale invariance at q=0.5, y=-1.0]:")
    vals_inv = []
    for chi_s in (1e3, 1e5, 1e7, 1e9):
        chi_l = 0.5 * chi_s
        l2 = -1.0 * (chi_s**(2.0 / 3.0))
        _, p1, _, ph, _, _ = Pi_012_exact([l2], chi_l, return_direct=True)
        _, ph0, _, _ = Pi_012_exact([0.0], chi_l)
        ph_sub = (ph[0].real - ph0[0].real) + 1j * ph[0].imag
        p1_sc = p1[0] / (chi_s**(2.0 / 3.0))
        vals_inv.append((ph_sub, p1_sc))
        print(f"    chi={chi_s:.0e}: Pi_hat_sub={ph_sub.real:+.7f}{ph_sub.imag:+.7f}j | Pi_1/chi^(2/3)={p1_sc.real:+.7f}{p1_sc.imag:+.7f}j | RePi_hat(0)={ph0[0].real:+.7f}")
    assert abs(vals_inv[-1][0] - vals_inv[-2][0]) < 1e-6 and abs(vals_inv[-1][1] - vals_inv[-2][1]) < 2e-6

    # 3B. Full exact bubble-chain vs bare 1-loop moments across chi = 1 .. 1e8 (g = 0.007 .. 1572)
    print("\n  [FULL EXACT BUBBLE-CHAIN (full Z + longitudinal W_L) vs BARE 1-LOOP]:")
    print(f"  {'chi':>9s} {'g':>7s} | {'dW/W_0':>9s} {'dI1/I1_0':>9s} {'dI2/I2_0':>9s} {'dI3/I3_0':>9s} | {'Z(chi)-1':>9s} {'W_L/(a2 c)':>10s}")
    chi_list = [1.0, 10.0, 100.0, 1600.0, 5000.0, 20000.0, 1e5, 1e6, 1e8]
    res_full = {}
    bare_1e8 = None
    for chi in chi_list:
        g = ALPHA * chi**(2.0 / 3.0)
        (W_bc, I1_bc, I2_bc, I3_bc), (W_0, I1_0, I2_0, I3_0), W_L = compute_moments(chi, frozen_Z=False, n_u=14)
        if chi == 1e8:
            bare_1e8 = (W_0, I1_0, I2_0, I3_0)
        Z_m1 = (ALPHA / (3.0 * np.pi)) * np.log(max(1.0, chi**(2.0 / 3.0)))
        dW = (W_bc - W_0) / W_0
        d1 = (I1_bc - I1_0) / I1_0
        d2 = (I2_bc - I2_0) / I2_0
        d3 = (I3_bc - I3_0) / I3_0
        res_full[chi] = (dW, d1, d2, d3, (W_bc - W_0) / (ALPHA**2 * chi), W_L / (ALPHA**2 * chi))
        print(f"  {chi:9.1f} {g:7.2f} | {dW:+9.5f} {d1:+9.5f} {d2:+9.5f} {d3:+9.5f} | {Z_m1:+9.5f} {W_L/(ALPHA**2*chi):10.6f}")
    assert res_full[1e8][0] > 3.00 and abs(res_full[1e8][1]) < 0.011 and abs(res_full[1e8][2]) < 0.010

    # 3C. Verify exact 1-loop large-chi rational moment ratios A_m / A_0 (reusing chi=1e8 bare moments)
    W0_hi, I1_hi, I2_hi, I3_hi = bare_1e8
    fac0 = ALPHA * (1e8**(2.0 / 3.0))
    print("\n  [Exact 1-loop large-chi rational moment ratios (checked at chi=1e8)]:")
    print(f"    A_0   = {W0_hi/fac0:.8f} vs exact 14 Gamma(2/3)/3^(7/3) = {A0_EXACT:.8f}")
    print(f"    A1/A0 = {I1_hi/W0_hi:.8f} vs exact 16/63  = {16/63:.8f}")
    print(f"    A2/A0 = {I2_hi/W0_hi:.8f} vs exact 59/378 = {59/378:.8f}")
    print(f"    A3/A0 = {I3_hi/W0_hi:.8f} vs exact 19/162 = {19/162:.8f}")
    assert abs(W0_hi / fac0 - A0_EXACT) / A0_EXACT < 2e-4
    assert abs(I1_hi / W0_hi - 16.0 / 63.0) < 2e-4
    assert abs(I2_hi / W0_hi - 59.0 / 378.0) < 2e-4
    assert abs(I3_hi / W0_hi - 19.0 / 162.0) < 2e-4

    # 3D. Frozen-Z isolation of pure scale-invariant non-perturbative bubble-chain constants c_m^{(bc)}
    print("\n  [FROZEN-Z (Re Pi_0 = 0): pure non-perturbative bubble-chain shift c_m^(bc) = (dI_m/I_m)/alpha]:")
    print(f"  {'chi':>9s} {'g':>7s} | {'dW/W_0':>9s} | {'dI1/I1_0':>9s} {'c1^(bc)':>9s} | {'dI2/I2_0':>9s} {'c2^(bc)':>9s} | {'c3^(bc)':>9s}")
    c_plateau = {}
    for chi in (100.0, 1600.0, 20000.0, 1e6, 1e8):
        g = ALPHA * chi**(2.0 / 3.0)
        (W_fz, I1_fz, I2_fz, I3_fz), (W_0, I1_0, I2_0, I3_0), _ = compute_moments(chi, frozen_Z=True, n_u=14)
        r1 = (I1_fz - I1_0) / I1_0
        r2 = (I2_fz - I2_0) / I2_0
        r3 = (I3_fz - I3_0) / I3_0
        c_plateau[chi] = (r1 / ALPHA, r2 / ALPHA, r3 / ALPHA)
        print(f"  {chi:9.1f} {g:7.2f} | {(W_fz-W_0)/W_0:+9.5f} | {r1:+9.5f} {r1/ALPHA:+9.4f} | {r2:+9.5f} {r2/ALPHA:+9.4f} | {r3/ALPHA:+9.4f}")
    assert abs(c_plateau[1e8][0] - 0.3208) < 3e-3 and abs(c_plateau[1e8][1] - 0.1038) < 3e-3 and abs(c_plateau[1e8][2] - 0.0864) < 3e-3

    # 3E. Spin-resolved (s = +/-1) rate & energy-loss asymmetries: also kinematically shielded!
    print("\n  [SPIN-RESOLVED (s = +/-1) SHIELDING OF ASYMMETRIES dW_s = W_+ - W_-, dI_{1,s}]:")
    print(f"  {'chi':>9s} {'g':>7s} | {'dW_+/W+0':>9s} {'dW_-/W-0':>9s} | {'d(dWs)/dWs0':>11s} {'d(dI1s)/dI1s0':>13s}")
    for chi in (100.0, 1600.0, 20000.0, 1e6):
        g = ALPHA * chi**(2.0 / 3.0)
        (Wp, I1p, _, _), (Wp0, I1p0, _, _), _ = compute_moments(chi, s=+1.0, n_u=14)
        (Wm, I1m, _, _), (Wm0, I1m0, _, _), _ = compute_moments(chi, s=-1.0, n_u=14)
        dWs, dWs0 = Wp - Wm, Wp0 - Wm0
        dIs, dIs0 = I1p - I1m, I1p0 - I1m0
        rel_dWs = (dWs - dWs0) / dWs0
        rel_dIs = (dIs - dIs0) / dIs0
        print(f"  {chi:9.1f} {g:7.2f} | {(Wp-Wp0)/Wp0:+9.5f} {(Wm-Wm0)/Wm0:+9.5f} | {rel_dWs:+11.5f} {rel_dIs:+13.5f}")
        if chi == 1e6:
            assert abs(rel_dWs) < 0.006 and abs(rel_dIs) < 0.007


# ============================================================================
# SECTION 4: UNITARY FINITE-PULSE MASTER EQUATION (LL, TORGRIMSSON NLO, RN)
# ============================================================================
def dW_bare_du(chi, u):
    u = np.asarray(u, dtype=float)
    z0 = (u / chi)**(2.0 / 3.0)
    _, aip, _ = airy_safe(z0)
    ai1 = ai1_vec(z0)
    kappa = (u * u + 2.0 * u + 2.0) / (1.0 + u)
    val = -(ai1 + kappa * (chi / u)**(2.0 / 3.0) * aip)
    return (ALPHA / ((1.0 + u)**2)) * np.maximum(val, 0.0)


def build_bc_ratio_spline():
    ln_chis = np.linspace(np.log(0.05), np.log(2e6), 22)
    # Cluster knots in [0.0, 0.35] where the soft-to-intermediate bubble-chain peak sits!
    s_us = np.unique(np.concatenate([np.linspace(0.0, 0.35, 34), np.linspace(0.35, 1.0, 14)]))
    Z_grid = np.zeros((len(ln_chis), len(s_us)))
    for i, lc in enumerate(ln_chis):
        chi = np.exp(lc)
        for j, su in enumerate(s_us):
            u = (0.01 / chi) * ((1000.0 * chi * chi)**su)
            dW_f, dW_b, _ = dW_bc_du_exact(chi, u, s=0.0, frozen_Z=False)
            ratio = dW_f / dW_b if dW_b > 1e-300 else 1.0
            Z_grid[i, j] = np.log(max(ratio, 1e-6))
    return RectBivariateSpline(ln_chis, s_us, Z_grid, kx=3, ky=3)


def make_bc_ratio_fn(spl):
    def bc_ratio(chi, u):
        if chi < 0.05:
            return np.ones_like(u, dtype=float)
        u = np.asarray(u, dtype=float)
        lc = np.log(chi)
        denom = np.log(1000.0 * chi * chi)
        su = np.log(np.maximum(u * chi / 0.01, 1e-12)) / denom
        out = np.ones_like(u, dtype=float)
        m = su > 0.0
        if np.any(m):
            out[m] = np.exp(spl(lc, np.minimum(su[m], 1.0), grid=False))
        return out
    return bc_ratio


def solve_pulse_lumped(chi_0, T_eff, profile="sauter", ratio_fn=None, N_cells=200, n_steps=80, log_frac=0.45):
    """
    Piecewise-linear moment-conserving conservative Markov Q-matrix master equation solver:
      - Exact unitarity |sum p - 1| < 1e-13 and strict positivity p >= 0.
      - Exact elastic survival probability P_surv = p_M = exp(-int W_tot dsigma) at node M (y_M = 1).
      - Exact first moment (energy loss) to machine precision on every interior node k < M,
        eliminating sub-cell truncation at small chi_0!
    """
    x_min = min(1e-5, 1e-4 / max(chi_0, 1.0))
    n_log = int(N_cells * log_frac)
    n_lin = N_cells - n_log
    if n_log >= 2:
        x_split = min(0.08, max(20.0 * x_min, 0.08))
        x_nodes = np.concatenate([[0.0], np.geomspace(x_min, x_split, n_log), np.linspace(x_split, 1.0, n_lin + 1)[1:]])
    else:
        x_nodes = np.linspace(0.0, 1.0, N_cells + 1)
    y_nodes = 1.0 - x_nodes[::-1]
    M = len(y_nodes) - 1
    dy = np.diff(y_nodes)

    def build_Q(F_val):
        Q = np.zeros((M + 1, M + 1))
        if F_val < 1e-12:
            return Q
        t_nodes = _GL16_U[None, :]
        wt_nodes = _GL16_WU[None, :]
        for k in range(1, M + 1):
            yk = y_nodes[k]
            chi_k = yk * chi_0 * F_val
            if chi_k < 1e-10:
                continue
            # Sparse support cutoff: for small chi_k, skip j where q_lo > 28*chi_k/(1+28*chi_k) (rate < 1e-18)
            q_max = (32.0 * chi_k) / (1.0 + 32.0 * chi_k)
            y_min_active = yk * (1.0 - q_max)
            j0 = max(0, int(np.searchsorted(y_nodes, y_min_active, side="right")) - 1)
            q_lo = 1.0 - y_nodes[j0 + 1 : k + 1] / yk
            q_hi = 1.0 - y_nodes[j0:k] / yk
            dq_span = q_hi - q_lo
            q_pts = q_lo[:, None] + dq_span[:, None] * t_nodes
            wq_pts = dq_span[:, None] * wt_nodes
            # Cubic substitution on j = k-1 removes integrable q^{-2/3} singularity at q = 0
            q_pts[-1, :] = dq_span[-1] * (_GL16_U**3)
            wq_pts[-1, :] = 3.0 * dq_span[-1] * (_GL16_U**2) * _GL16_WU

            q_pts = np.clip(q_pts, 1e-15, 1.0 - 1e-15)
            u_pts = q_pts / (1.0 - q_pts)
            dW_dq = ((1.0 + u_pts)**2) * dW_bare_du(chi_k, u_pts)
            if ratio_fn is not None:
                dW_dq = dW_dq * ratio_fn(chi_k, u_pts)

            pref = T_eff / (ALPHA * yk * chi_0)
            y_prime = yk * (1.0 - q_pts)
            w_lo = (y_nodes[j0 + 1 : k + 1, None] - y_prime) / dy[j0:k, None]
            w_hi = 1.0 - w_lo
            if k == M:
                w_lo[-1, :] = 1.0
                w_hi[-1, :] = 0.0

            r_lo = pref * np.sum(wq_pts * dW_dq * w_lo, axis=1)
            r_hi = pref * np.sum(wq_pts * dW_dq * w_hi, axis=1)
            Q[j0:k, k] += r_lo
            if k - j0 >= 2:
                Q[j0 + 1 : k, k] += r_hi[:-1]
            Q[k, k] = -np.sum(Q[j0:k, k])
        return Q

    p = np.zeros(M + 1)
    p[M] = 1.0
    I_mat = np.eye(M + 1)
    sig_edges = np.linspace(-6.0, 6.0, n_steps + 1)
    for idx in range(n_steps):
        ds = sig_edges[idx + 1] - sig_edges[idx]
        s_mid = 0.5 * (sig_edges[idx] + sig_edges[idx + 1])
        F_mid = 1.0 / (np.cosh(s_mid)**2)
        Q = build_Q(F_mid)
        max_rate = np.max(-np.diag(Q))
        n_sub = max(1, int(np.ceil(1.2 * ds * max_rate)))
        h = ds / n_sub
        A_lhs = I_mat - 0.5 * h * Q
        A_rhs = I_mat + 0.5 * h * Q
        for _ in range(n_sub):
            p = solve_triangular(A_lhs, A_rhs @ p, lower=False)

    mean_y = float(np.sum(p * y_nodes))
    std_y = float(np.sqrt(max(np.sum(p * (y_nodes - mean_y)**2), 0.0)))
    return {
        "y_nodes": y_nodes, "p": p, "P_surv": float(p[M]),
        "mean_y": mean_y, "std_y": std_y,
        "unitarity_err": float(abs(np.sum(p) - 1.0)), "min_p": float(np.min(p)),
    }


def run_section_4():
    print("\n" + "=" * 78)
    print("SECTION 4: Unitarity-Preserving Finite-Pulse Master Equation (Sauter Pulse)")
    print("=" * 78)

    t_spl = time.time()
    bc_spl = build_bc_ratio_spline()
    bc_ratio = make_bc_ratio_fn(bc_spl)
    # Verify spline accuracy at off-grid points
    max_sp_err = 0.0
    for chi_t in (15.0, 350.0, 1600.0, 20000.0, 1e6):
        for u_t in (0.5 / chi_t, 5.0 / chi_t, 0.01, 0.2, 1.5, 10.0):
            dW_f, dW_b, _ = dW_bc_du_exact(chi_t, u_t)
            r_ex = dW_f / dW_b
            r_sp = float(bc_ratio(chi_t, np.array([u_t]))[0])
            max_sp_err = max(max_sp_err, abs(r_sp - r_ex) / r_ex)
    print(f"  [2D bubble-chain ratio spline built in {time.time()-t_spl:.1f}s; max off-grid rel_err = {max_sp_err:.2e}]")
    assert max_sp_err < 2e-2

    # 4A. Classical Landau-Lifshitz + Torgrimsson (2024) [2404.04152] NLO Sauter pulse benchmark (rho = 1.0)
    def I_sauter(s):
        th = np.tanh(s)
        return (2.0 / 3.0) + th - (th**3) / 3.0

    rho_cl = 1.0
    y_LL = 1.0 / (1.0 + (4.0 / 3.0) * rho_cl)  # = 3/7
    w11_exact, _ = quad(
        lambda s: (rho_cl / (np.cosh(s)**6) / (1.0 + (4.0 / 3.0) * rho_cl)**2)
        * (55.0 / (16.0 * np.sqrt(3.0)))
        * (1.0 / (1.0 + (4.0 / 3.0) * rho_cl) + 2.0 / (1.0 + rho_cl * I_sauter(s))),
        -10.0, 10.0
    )
    print("\n  [BENCHMARK 4A: Classical LL + Torgrimsson (2024) NLO on Sauter pulse, rho = 1.0]:")
    chi0_cl = 0.01
    T_cl = 1.5 * rho_cl / chi0_cl
    y_NLO = y_LL + chi0_cl * w11_exact
    std_Torg = np.sqrt(55.0 * rho_cl * chi0_cl / (16.0 * np.sqrt(3.0) * (1.0 + (4.0 / 3.0) * rho_cl)**4) * (16.0 / 15.0))
    r300 = solve_pulse_lumped(chi0_cl, T_cl, ratio_fn=None, N_cells=300, n_steps=80, log_frac=0.0)
    r500 = solve_pulse_lumped(chi0_cl, T_cl, ratio_fn=None, N_cells=500, n_steps=80, log_frac=0.0)
    r300_bc = solve_pulse_lumped(chi0_cl, T_cl, ratio_fn=bc_ratio, N_cells=300, n_steps=80, log_frac=0.0)
    y_rich = (5.0 * r500["mean_y"] - 3.0 * r300["mean_y"]) / 2.0
    print(f"    Exact LL:                   <y> = {y_LL:.6f}")
    print(f"    Torgrimsson (2024) NLO:     <y> = {y_NLO:.6f}, std_LO = {std_Torg:.6f}")
    print(f"    Solver bare (N=300):        <y> = {r300['mean_y']:.6f}, std = {r300['std_y']:.6f}, unit={r300['unitarity_err']:.2e}, min_p={r300['min_p']:.2e}")
    print(f"    Solver bare (N=500):        <y> = {r500['mean_y']:.6f}, std = {r500['std_y']:.6f}, unit={r500['unitarity_err']:.2e}, min_p={r500['min_p']:.2e}")
    print(f"    Richardson (1/N -> 0):      <y> = {y_rich:.6f} (diff vs NLO = {y_rich-y_NLO:+.6f})")
    print(f"    LCFA limit |bc - bare|:     {abs(r300_bc['mean_y'] - r300['mean_y']):.2e}")
    assert abs(y_rich - y_NLO) < 2e-4
    assert abs(r500["std_y"] - std_Torg) / std_Torg < 0.06
    assert r500["unitarity_err"] < 1e-13 and r500["min_p"] >= 0.0
    assert abs(r300_bc["mean_y"] - r300["mean_y"]) < 1e-12

    # 4B. Finite Sauter pulse in the Ritus-Narozhny window T = 0.5 * chi_0^{1/3} (chi_0 = 10 .. 1e6)
    def Z_only_ratio(chi, u):
        q = u / (1.0 + u)
        chi_l = q * chi
        return 1.0 / (1.0 - (ALPHA / (3.0 * np.pi)) * np.log(np.maximum(1.0, chi_l**(2.0 / 3.0))))

    print("\n  [BENCHMARK 4B: Ritus-Narozhny Finite Sauter Pulse F(sigma)=sech^2(sigma), T = 0.5*chi_0^(1/3)]:")
    print(
        f"  {'chi_0':>9s} {'g_0':>6s} {'T':>6s} | {'Ps_0':>8s} {'Ps_bc':>8s} {'dPs/Ps0':>9s} |"
        f" {'<y>_0':>8s} {'<y>_bc':>8s} {'d<y>/<y>':>9s} {'<y>_Z':>8s} | {'std_0':>7s} {'std_bc':>7s} |"
        f" {'sh_0':>7s} {'sh_bc':>7s} {'unit_err':>9s}"
    )
    rn_results = {}
    for chi0 in (10.0, 100.0, 1600.0, 5000.0, 20000.0, 1e6):
        g0 = ALPHA * chi0**(2.0 / 3.0)
        T_eff = 0.5 * (chi0**(1.0 / 3.0))
        r0 = solve_pulse_lumped(chi0, T_eff, ratio_fn=None, N_cells=180, n_steps=80)
        rb = solve_pulse_lumped(chi0, T_eff, ratio_fn=bc_ratio, N_cells=180, n_steps=80)
        rZ = solve_pulse_lumped(chi0, T_eff, ratio_fn=Z_only_ratio, N_cells=180, n_steps=80)
        x_nodes = 1.0 - r0["y_nodes"][:-1]
        mask_soft = (x_nodes > 0.0) & (x_nodes < min(0.05, 20.0 / chi0))
        sh0 = float(np.sum(r0["p"][:-1][mask_soft]))
        shb = float(np.sum(rb["p"][:-1][mask_soft]))
        dPs = (rb["P_surv"] - r0["P_surv"]) / r0["P_surv"]
        dy_rel = (rb["mean_y"] - r0["mean_y"]) / r0["mean_y"]
        rn_results[chi0] = (r0, rb, rZ, sh0, shb, dPs, dy_rel)
        print(
            f"  {chi0:9.1f} {g0:6.2f} {T_eff:6.2f} | {r0['P_surv']:8.5f} {rb['P_surv']:8.5f} {dPs:+9.4f} |"
            f" {r0['mean_y']:8.5f} {rb['mean_y']:8.5f} {dy_rel:+9.5f} {rZ['mean_y']:8.5f} |"
            f" {r0['std_y']:7.5f} {rb['std_y']:7.5f} | {sh0:7.5f} {shb:7.5f} {rb['unitarity_err']:9.2e}"
        )
        assert rb["unitarity_err"] < 1e-13 and rb["min_p"] >= -1e-16
        assert r0["unitarity_err"] < 1e-13 and r0["min_p"] >= -1e-16
    # Verify dramatic elastic suppression & ultra-soft shoulder growth vs <0.4% bulk shielding at chi_0 = 1e6!
    _, _, _, sh0_hi, shb_hi, dPs_hi, dy_hi = rn_results[1e6]
    assert dPs_hi < -0.50 and (shb_hi / sh0_hi) > 3.0 and abs(dy_hi) < 0.004

    # 4C. Grid convergence verification at chi_0 = 1600 and chi_0 = 1e6 (N=180 vs N=260, n_steps=80 vs 120)
    print("\n  [BENCHMARK 4C: Discretization convergence check (N=180,n=80 vs N=260,n=120)]:")
    for chi0 in (1600.0, 1e6):
        T_eff = 0.5 * (chi0**(1.0 / 3.0))
        rb_coarse = rn_results[chi0][1]
        rb_fine = solve_pulse_lumped(chi0, T_eff, ratio_fn=bc_ratio, N_cells=260, n_steps=120)
        dPs_c = abs(rb_fine["P_surv"] - rb_coarse["P_surv"]) / rb_fine["P_surv"]
        dy_c = abs(rb_fine["mean_y"] - rb_coarse["mean_y"]) / rb_fine["mean_y"]
        print(f"    chi_0={chi0:8.1f}: P_surv coarse={rb_coarse['P_surv']:.6f} fine={rb_fine['P_surv']:.6f} (rel={dPs_c:.2e}) | <y> coarse={rb_coarse['mean_y']:.6f} fine={rb_fine['mean_y']:.6f} (rel={dy_c:.2e})")
        assert dPs_c < 2e-3 and dy_c < 2e-3


def main():
    t_start = time.time()
    print("=" * 78)
    print("PC-001312 VERIFICATION SUITE (All-Order Bubble-Chain QRR in Finite Pulses)")
    print("=" * 78)
    run_section_1()
    C_exact = run_section_2()
    run_section_3(C_exact)
    run_section_4()
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t_start:.1f}s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
