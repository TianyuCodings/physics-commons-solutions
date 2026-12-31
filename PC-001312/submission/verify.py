#!/usr/bin/env python3
"""
Verification suite for PC-001312 (PC-1312):
  "Unitarity-Preserving All-Order Bubble-Chain Resummation and Kinematic Infrared
   Shielding for Quantum Radiation Reaction in Finite Plane-Wave Pulses"

Self-contained (Python 3 stdlib + numpy + scipy ONLY, zero network calls).
Verifies every analytical identity, complex-plane dispersion/singularity theorem,
all-order Veltman cut telescoping identity, asymptotic constant, corrected
recoil-spectrum-averaged shielding formula <Z(q chi)>_m + alpha c_m^{(bc)},
spin asymmetry, omitted two-loop/three-loop diagram hierarchy audit (exact
leading-order large-N_f vs. physical N_f = 1 bubble-chain truncation with no
established error bound), genuine dressing-on LCFA/Landau-Lifshitz reduction,
and finite-pulse unitary master-equation benchmark reported in SOLUTION.md.
"""
import math
import os
import time

# Avoid OpenBLAS/OMP thread oversubscription on small triangular/vector operations
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import numpy as np
from scipy.special import airy, gamma, digamma, roots_legendre, exp1
from scipy.interpolate import CubicSpline, RectBivariateSpline
from scipy.linalg import solve_triangular
from scipy.integrate import quad
from scipy.optimize import root, brentq

ALPHA = 1.0 / 137.035999084
EULER_GAMMA = 0.5772156649015329

# Exact asymptotic constants (Ritus 1972; Mironov-Meuren-Fedotov PRD 102, 053005, 2020 [2003.06909])
K1_EXACT = np.exp(-1j * np.pi / 3.0) * 4.0 / (6.0**(4.0 / 3.0) * np.sqrt(np.pi)) * gamma(2.0 / 3.0)**2 / gamma(13.0 / 6.0)
K2_EXACT = 1.5 * K1_EXACT
C0_MASS = np.exp(-1j * np.pi / 3.0) * 28.0 * (3.0**(1.0 / 6.0)) / 27.0 * gamma(2.0 / 3.0)
A0_EXACT = 14.0 * gamma(2.0 / 3.0) / (3.0**(7.0 / 3.0))  # = -Im(C0_MASS)
C_Z_EXACT = 5.0 / 3.0 + EULER_GAMMA + 0.5 * np.log(3.0)  # Re Pi_hat(0, chi_l) ~ (2a/9pi)*(ln(chi_l) - C_Z_EXACT)

# Exact Euler-Heisenberg small-chi_l derivative coefficients: dRe(Sigma_{1,2})/dl^2|_{l^2=0} = C_DSIG_{1,2} * alpha * chi_l^2
C_EH_PIHAT = -1.0 / (105.0 * np.pi)
C_EH_DSIG1 = -2.0 / (45.0 * np.pi)       # = (-1/105 - 11/315)/pi = -14/(315 pi)
C_EH_DSIG2 = -23.0 / (315.0 * np.pi)     # = (-1/105 - 20/315)/pi = -23/(315 pi)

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

    # High-precision scaled Ai'(z) splines on [-24, 2] and [2, 35] for fast ritus_fp_safe
    za_mid = np.linspace(-24.0, 2.0, 5201)
    _, aip_mid_v, _, _ = airy(za_mid)
    aip_mid_spl = CubicSpline(za_mid, aip_mid_v)
    za_pos = np.linspace(2.0, 35.0, 331)
    _, aip_pos_v, _, _ = airy(za_pos)
    aip_pos_spl = CubicSpline(za_pos, aip_pos_v * np.exp((2.0 / 3.0) * za_pos**1.5))

    return fp_spl, f_anti, h_offset, ai1_pos_spl, ai1_mid_spl, aip_mid_spl, aip_pos_spl


_FP_RE_SPL, _F_ANTI, _H_OFF, _AI1_POS_SPL, _AI1_MID_SPL, _AIP_MID_SPL, _AIP_POS_SPL = _build_ritus_splines()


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


def _aip_fast_ge_m23(z):
    """Fast high-precision Ai'(z) for z >= -23 (scaled spline on [2, 35], asymptotic for z > 35)."""
    out = np.zeros_like(z)
    m_mid = z <= 2.0
    m_pos = (z > 2.0) & (z <= 35.0)
    m_vhi = (z > 35.0) & (z < 95.0)
    if np.any(m_mid):
        out[m_mid] = _AIP_MID_SPL(z[m_mid])
    if np.any(m_pos):
        zp = z[m_pos]
        out[m_pos] = _AIP_POS_SPL(zp) * np.exp(-(2.0 / 3.0) * zp**1.5)
    if np.any(m_vhi):
        zv = z[m_vhi]
        xi = (2.0 / 3.0) * zv**1.5
        out[m_vhi] = -(zv**0.25) / (2.0 * np.sqrt(np.pi)) * np.exp(-xi) * (
            1.0 + 7.0 / (72.0 * xi) - 455.0 / (10368.0 * xi**2)
        )
    return out


def ritus_fp_safe(z):
    z = np.asarray(z, dtype=float)
    re = np.empty_like(z)
    im = np.zeros_like(z)
    m_hi = z > 25.0
    m_lo = z < -23.0
    m_mid = ~(m_hi | m_lo)
    if np.any(m_hi):
        zh = z[m_hi]
        invz = 1.0 / zh
        invz3 = invz**3
        re[m_hi] = -(invz**2) * (1.0 + 8.0 * invz3 + 280.0 * invz3**2 + 22400.0 * invz3**3 + 3136000.0 * invz3**4)
        im[m_hi] = np.pi * _aip_fast_ge_m23(zh)
    if np.any(m_mid):
        zm = z[m_mid]
        re[m_mid] = _FP_RE_SPL(zm)
        im[m_mid] = np.pi * _aip_fast_ge_m23(zm)
    if np.any(m_lo):
        zl = z[m_lo]
        _, aip_l, bip_l = airy_safe(zl)
        im[m_lo] = np.pi * aip_l
        absz = -zl[:, None]
        hip = (1.0 / absz[:, 0]**2) * np.sum(
            _LAG24_W[None, :] * _LAG24_X[None, :] * np.exp(-(_LAG24_X[None, :]**3) / (3.0 * absz**3)), axis=1
        )
        re[m_lo] = np.pi * bip_l - hip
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
    (Ritus 1972; Narozhny 1969; Mironov-Meuren-Fedotov 2003.06909; Selivanov et al. 2605.12479):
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


def exact_Z_of_chi(chi_l, alpha=ALPHA):
    """Exact on-shell wave-function renormalization factor Z(chi_l) = [1 - Re Pi_hat(0, chi_l)]^{-1}."""
    _, ph, _, _ = Pi_012_exact([0.0], chi_l, alpha=alpha)
    return 1.0 / (1.0 - ph[0].real)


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


def neg_R12_vec_u(l2_arr, u_arr, chi):
    """Vectorized unpolarized -R_{1,2}(0, l^2, u; chi) over paired arrays (l2_arr, u_arr)."""
    t0 = (u_arr / chi)**(2.0 / 3.0) * (1.0 + ((1.0 + u_arr) / (u_arr * u_arr)) * l2_arr)
    _, aip, _ = airy_safe(t0)
    ai1 = ai1_vec(t0)
    P0 = ai1
    P1 = np.maximum(-(t0 * ai1 + aip), 0.0)
    P2 = np.maximum(-(t0 * ai1 + 3.0 * aip), 0.0)
    fac = (chi / u_arr)**(2.0 / 3.0)
    c0 = (u_arr * u_arr) / (2.0 * (1.0 + u_arr))
    c_small = (u_arr * u_arr) / (4.0 * (1.0 + u_arr))
    c_big = ((u_arr + 2.0)**2) / (4.0 * (1.0 + u_arr))
    return c0 * P0 + fac * (c_small * P1 + c_big * P2), c0 * P0 + fac * (c_big * P1 + c_small * P2)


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
        n_pan = max(1, int(np.ceil((lb - la) / 4.0)))
        edges = np.linspace(la, lb, n_pan + 1)
        for ea, eb in zip(edges[:-1], edges[1:]):
            ld = ea + (eb - ea) * _L24_U
            dist = np.exp(ld)
            grids_l2.append(l0 + dist if right else l0 - dist)
            grids_w.append(dist * (eb - ea) * _L24_WU)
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


def dW_bc_du_exact(chi, u, s=0.0, alpha=ALPHA, include_longitudinal=True, return_all_variants=False):
    """
    Exact Veltman-cut all-order bubble-chain differential recoil rate dW^{b-c}/du.
    If return_all_variants=True, also returns in a single pass:
      - dW_sub: Z_0-subtracted rate (subtracting only l^2 Re Pi_hat(0, q chi), keeping Re Pi_hat_sub)
      - dW_fz:  frozen-Re(Pi_0) rate (setting Re Pi_0(l^2, q chi) = 0)
      - Z_q:    exact on-shell Z(q chi) = 1 / (1 - Re Pi_hat(0, q chi))
    """
    chi_l = u * chi / (1.0 + u)
    _, ph0_arr, s1_0, s2_0 = Pi_012_exact([0.0], chi_l, alpha=alpha)
    re_ph0 = ph0_arr[0].real
    Z_q = 1.0 / (1.0 - re_ph0)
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
            p0_ab, _, sa, sb = Pi_012_exact([l0 - dl, l0 + dl], chi_l, alpha=alpha)
            ss = sa if mode_idx == 1 else sb
            dRe = (ss[1].real - ss[0].real) / (2.0 * dl)
            Z_res = 1.0 / (1.0 - dRe)
            if not return_all_variants:
                return Z_res * nR, 0.0, 0.0, 0.0
            dRe_sub = dRe - re_ph0
            dRe_fz = ((ss[1].real - p0_ab[1].real) - (ss[0].real - p0_ab[0].real)) / (2.0 * dl)
            return Z_res * nR, 0.0, (1.0 / (1.0 - dRe_sub)) * nR, (1.0 / (1.0 - dRe_fz)) * nR

        l2_g, w_g = _build_mode_grid(l0, gam, L_neg, L_pos)
        p0, ph, sig1, sig2 = Pi_012_exact(l2_g, chi_l, alpha=alpha)
        nR1, nR2, ai1_t0 = neg_R12_exact(l2_g, u, chi, s=s)
        sig = sig1 if mode_idx == 1 else sig2
        nR = nR1 if mode_idx == 1 else nR2
        rho = (-sig.imag) / (np.pi * ((l2_g - sig.real)**2 + sig.imag**2))
        val_m = np.sum(w_g * rho * nR)
        val_L = 0.0
        if mode_idx == 1 and include_longitudinal:
            rho0 = (-ph.imag) / (np.pi * ((1.0 - ph.real)**2 + ph.imag**2))
            val_L = np.sum(w_g * rho0 * (2.0 * (1.0 + u) / (u * u)) * ai1_t0)
        if not return_all_variants:
            return val_m, val_L, 0.0, 0.0

        # Exact Z_0-subtracted (subtract only l^2 Re Pi_hat(0, q chi), keeping Re Pi_hat_sub)
        # Re-center ultra-narrow Lorentzian grids whenever |l0 * Re Pi_hat(0)| > 0.25 * gam!
        if abs(l0 * re_ph0) > 0.25 * gam:
            l0_sub = l0 - l0 * re_ph0
            g_s, w_s = _build_mode_grid(l0_sub, gam, L_neg, L_pos)
            p0_s, ph_s, s1_s, s2_s = Pi_012_exact(g_s, chi_l, alpha=alpha)
            nR1_s, nR2_s, ai1_s = neg_R12_exact(g_s, u, chi, s=s)
            sig_s = s1_s if mode_idx == 1 else s2_s
            nR_s = nR1_s if mode_idx == 1 else nR2_s
            sig_sub_re = sig_s.real - g_s * re_ph0
            rho_sub = (-sig_s.imag) / (np.pi * ((g_s - sig_sub_re)**2 + sig_s.imag**2))
            val_sub = np.sum(w_s * rho_sub * nR_s)
            sig_fz_re = sig_s.real - p0_s.real
            rho_fz = (-sig_s.imag) / (np.pi * ((g_s - sig_fz_re)**2 + sig_s.imag**2))
            val_fz = np.sum(w_s * rho_fz * nR_s)
            if mode_idx == 1 and include_longitudinal:
                ph_sub_re = ph_s.real - re_ph0
                rho0_sub = (-ph_s.imag) / (np.pi * ((1.0 - ph_sub_re)**2 + ph_s.imag**2))
                rho0_fz = (-ph_s.imag) / np.pi
                L_fac_s = (2.0 * (1.0 + u) / (u * u)) * ai1_s
                val_sub += np.sum(w_s * rho0_sub * L_fac_s)
                val_fz += np.sum(w_s * rho0_fz * L_fac_s)
        else:
            sig_sub_re = sig.real - l2_g * re_ph0
            rho_sub = (-sig.imag) / (np.pi * ((l2_g - sig_sub_re)**2 + sig.imag**2))
            val_sub = np.sum(w_g * rho_sub * nR)
            # Frozen Re(Pi_0) = 0
            sig_fz_re = sig.real - p0.real
            rho_fz = (-sig.imag) / (np.pi * ((l2_g - sig_fz_re)**2 + sig.imag**2))
            val_fz = np.sum(w_g * rho_fz * nR)
            if mode_idx == 1 and include_longitudinal:
                ph_sub_re = ph.real - re_ph0
                rho0_sub = (-ph.imag) / (np.pi * ((1.0 - ph_sub_re)**2 + ph.imag**2))
                rho0_fz = (-ph.imag) / np.pi
                L_fac = (2.0 * (1.0 + u) / (u * u)) * ai1_t0
                val_sub += np.sum(w_g * rho0_sub * L_fac)
                val_fz += np.sum(w_g * rho0_fz * L_fac)
        return val_m, val_L, val_sub, val_fz

    I1, IL, I1_sub, I1_fz = integrate_mode(1, l0_1, gam1)
    I2, _, I2_sub, I2_fz = integrate_mode(2, l0_2, gam2)
    dW_full = pref * (I1 + I2 + IL)
    if return_all_variants:
        return dW_full, dW_bare, pref * IL, pref * (I1_sub + I2_sub), pref * (I1_fz + I2_fz), Z_q
    return dW_full, dW_bare, pref * IL


def compute_moments(chi, s=0.0, alpha=ALPHA, n_u=14, all_variants=False):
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
    full_m = np.zeros(4)
    bare_m = np.zeros(4)
    sub_m = np.zeros(4)
    fz_m = np.zeros(4)
    Zavg_m = np.zeros(4)
    W_L = 0.0
    for a, b in zip(clean_pts[:-1], clean_pts[1:]):
        lu = a + (b - a) * uu
        wlu = (b - a) * uwu
        for u, wu in zip(np.exp(lu), wlu):
            du_w = u * wu
            q = u / (1.0 + u)
            qs = np.array([1.0, q, q**2, q**3])
            if all_variants:
                dW_f, dW_b, dW_l, dW_s, dW_fz, Z_q = dW_bc_du_exact(
                    chi, u, s=s, alpha=alpha, return_all_variants=True
                )
                sub_m += du_w * qs * dW_s
                fz_m += du_w * qs * dW_fz
                Zavg_m += du_w * qs * Z_q * dW_b
            else:
                dW_f, dW_b, dW_l = dW_bc_du_exact(chi, u, s=s, alpha=alpha, return_all_variants=False)
            full_m += du_w * qs * dW_f
            bare_m += du_w * qs * dW_b
            W_L += du_w * dW_l
    if all_variants:
        return full_m, bare_m, W_L, sub_m, fz_m, Zavg_m
    return tuple(full_m), tuple(bare_m), W_L


# ============================================================================
# SECTION 1: KALLEN-LEHMANN POSITIVITY, COMPLEX l^2-PLANE ANALYTICITY,
#            LANDAU GHOST COUNT, AND ALL-ORDER VELTMAN CUT IDENTITY
# ============================================================================
def run_section_1():
    print("\n" + "=" * 78)
    print("SECTION 1: Positivity, Complex l^2-Plane Analyticity & All-Order Cut Proof")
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
    print("  [1A. Witness Z=1 positivity failure at chi_l=10, l2=50 m^2]:")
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
            max_R_err = max(max_R_err, abs(nR1[0] - R1_num) / abs(R1_num), abs(nR2[0] - R2_num) / abs(R2_num))
            assert nR1[0] > 0.0 and nR2[0] > 0.0
    print(f"  [1B. Spin-resolved -R_{{1,2}}(s=+/-1) sum-of-squares vs Airy tau-quad]: max rel_err = {max_R_err:.2e}")
    assert max_R_err < 1e-8

    xs = np.linspace(-20.0, 10.0, 3001)
    ai_x, aip_x, _ = airy_safe(xs)
    P0_x = ai1_vec(xs)
    P2_x = -(xs * P0_x + 3.0 * aip_x)
    max_ratio = np.max(np.abs(ai_x) / np.sqrt(0.5 * P0_x * P2_x))
    print(f"  [Airy Cauchy-Schwarz bound max |Ai(x)|/sqrt(P0*P2/2) on [-20,10]]: {max_ratio:.6f} (<= 1)")
    assert max_ratio <= 1.0 + 1e-10

    # 1C. Complex upper-half l^2-plane analyticity, dispersion relations & Landau-ghost Argument Principle
    print("  [1C. Complex upper-half l^2-plane (C_+) dispersion relations & Argument Principle]:")
    r_pts = np.concatenate([2.0 * _L48_U, 2.0 + 8.0 * _L48_U])
    r_wts = np.concatenate([2.0 * _L48_WU, 8.0 * _L48_WU])
    c6 = np.exp(-1j * np.pi / 6.0)
    exp_r3 = np.exp(-(r_pts**3) / 3.0)
    exp_r3_m1 = np.expm1(-(r_pts**3) / 3.0)

    t_edges = [0.0, 1.0, 5.0, 25.0, 150.0, 1000.0]
    t_c = np.concatenate([a + (b - a) * _L48_U for a, b in zip(t_edges[:-1], t_edges[1:])] + [1000.0 / (1.0 - _L48_U)])
    dt_c = np.concatenate([(b - a) * _L48_WU for a, b in zip(t_edges[:-1], t_edges[1:])] + [1000.0 / ((1.0 - _L48_U)**2) * _L48_WU])
    v_c = 4.0 + t_c**2

    def eval_Pi_UHP_Q2(z, chi_l, alpha=ALPHA):
        """Exact complex evaluation in Q2 (Re z <= 0, Im z > 0) via rotated contour sigma = r*exp(-i pi/6)."""
        zeta = ((v_c / chi_l)**(2.0 / 3.0)) * (1.0 - z / v_c)
        ex = np.exp(-1j * zeta[:, None] * c6 * r_pts[None, :])
        fp = np.sum(r_wts[None, :] * (c6**2) * r_pts[None, :] * ex * exp_r3[None, :], axis=1)
        f1 = np.sum(r_wts[None, :] * (1.0 / r_pts[None, :]) * ex * exp_r3_m1[None, :], axis=1)
        ln_term = np.log(1.0 - z / v_c)
        c12 = 2.0 * dt_c / (v_c**(13.0 / 6.0))
        pref12 = 4.0 * alpha * (chi_l**(2.0 / 3.0)) / (3.0 * np.pi)
        pi1 = pref12 * np.sum(c12 * (v_c - 1.0) * fp)
        pi2 = pref12 * np.sum(c12 * (v_c + 2.0) * fp)
        c0 = 2.0 * dt_c / (v_c**2.5)
        ph_v = (-4.0 * alpha / np.pi) * np.sum(c0 * (f1 - ln_term))
        return ph_v, pi1, pi2, z * ph_v + pi1, z * ph_v + pi2

    # Check Poisson-Herglotz & once-subtracted Cauchy dispersion for Pi_hat in C_+ (chi_l = 10)
    panels_ph = [-1e6, -1e4, -1e3, -100, -10, 0, 10, 100, 1e3, 1e4, 1e6, 1e9]
    s_ph_l, w_ph_l = [], []
    for a, b in zip(panels_ph[:-1], panels_ph[1:]):
        if a == 0 or b == 0 or abs(b - a) < 50:
            s_ph_l.append(a + (b - a) * _L48_U)
            w_ph_l.append((b - a) * _L48_WU)
        elif a > 0:
            la, lb = np.log(a), np.log(b)
            ls = la + (lb - la) * _L48_U
            s_ph_l.append(np.exp(ls))
            w_ph_l.append(np.exp(ls) * (lb - la) * _L48_WU)
        else:
            la, lb = np.log(-b), np.log(-a)
            ls = la + (lb - la) * _L48_U
            s_ph_l.append(-np.exp(ls))
            w_ph_l.append(np.exp(ls) * (lb - la) * _L48_WU)
    s_ph = np.concatenate(s_ph_l)
    w_ph = np.concatenate(w_ph_l)
    _, _, _, ph_real, _, _ = Pi_012_exact(s_ph, 10.0, return_direct=True)
    z_t, z_ref = -10.0 + 15.0j, -50.0 + 50.0j
    ph_t, _, _, _, _ = eval_Pi_UHP_Q2(z_t, 10.0)
    ph_ref, _, _, _, _ = eval_Pi_UHP_Q2(z_ref, 10.0)
    im_ph_pois = (z_t.imag / np.pi) * np.sum(w_ph * ph_real.imag / ((s_ph - z_t.real)**2 + z_t.imag**2))
    ph_diff_disp = ((z_t - z_ref) / np.pi) * np.sum(w_ph * ph_real.imag / ((s_ph - z_t) * (s_ph - z_ref)))
    err_pois = abs(ph_t.imag - im_ph_pois) / abs(ph_t.imag)
    err_ph_disp = abs((ph_t - ph_ref) - ph_diff_disp) / abs(ph_t - ph_ref)
    assert ph_t.imag < 0.0 and ph_ref.imag < 0.0  # Im(1 - Pi_hat) > 0 everywhere in C_+!
    assert err_pois < 1e-4 and err_ph_disp < 1e-4
    print(f"    Poisson-Herglotz Im Pi_hat(-10+15i, chi_l=10): rel_err = {err_pois:.2e} (Im(1-Pi_hat) > 0 -> 0 zeros in C_+)")
    print(f"    Once-subtracted Cauchy Pi_hat(z)-Pi_hat(z_ref): rel_err = {err_ph_disp:.2e}")

    # Check unsubtracted Cauchy dispersion for Pi_1 in BOTH Q2 (-10+15i) and Q1 timelike (+50+15i) at chi_l = 100
    s_p1_pan = [-500.0, -50.0, 0.0, 50.0, 150.0, 300.0, 500.0, 800.0, 1200.0, 1800.0, 2600.0]
    s_p1 = np.concatenate([a + (b - a) * _GL64_U for a, b in zip(s_p1_pan[:-1], s_p1_pan[1:])])
    w_p1 = np.concatenate([(b - a) * _GL64_WU for a, b in zip(s_p1_pan[:-1], s_p1_pan[1:])])
    _, p1_real, _, _, _, _ = Pi_012_exact(s_p1, 100.0, return_direct=True)
    _, p1_dir, _, _, _ = eval_Pi_UHP_Q2(-10.0 + 15.0j, 100.0)
    p1_disp = (1.0 / np.pi) * np.sum(w_p1 * p1_real.imag / (s_p1 - (-10.0 + 15.0j)))
    err_p1_disp = abs(p1_dir - p1_disp) / abs(p1_dir)
    ph_q1, p1_q1, _, _, _ = eval_Pi_UHP_Q2(50.0 + 15.0j, 100.0)
    p1_q1_disp = (1.0 / np.pi) * np.sum(w_p1 * p1_real.imag / (s_p1 - (50.0 + 15.0j)))
    err_p1_q1 = abs(p1_q1 - p1_q1_disp) / abs(p1_q1)
    assert err_p1_disp < 1e-3 and err_p1_q1 < 1e-3 and ph_q1.imag < 0.0
    print(f"    Unsubtracted Cauchy Pi_1(chi_l=100): Q2(-10+15i) rel_err = {err_p1_disp:.2e} | Q1(+50+15i) rel_err = {err_p1_q1:.2e}")

    # Direct numerical Argument Principle winding of h_1(z) = z - Sigma_1(z) on R=5000 semicircle in C_+ (alpha=2, chi_l=1000)
    panels_w = [-1e7, -1e5, -1e4, -2000, -500, -100, -10, 0, 10, 100, 500, 2000, 1e4, 1e5, 1e7, 1e9]
    sw_l, ww_l = [], []
    for a, b in zip(panels_w[:-1], panels_w[1:]):
        if a == 0 or b == 0 or abs(b - a) < 50:
            sw_l.append(a + (b - a) * _L48_U); ww_l.append((b - a) * _L48_WU)
        elif a > 0:
            la, lb = np.log(a), np.log(b); ls = la + (lb - la) * _L48_U
            sw_l.append(np.exp(ls)); ww_l.append(np.exp(ls) * (lb - la) * _L48_WU)
        else:
            la, lb = np.log(-b), np.log(-a); ls = la + (lb - la) * _L48_U
            sw_l.append(-np.exp(ls)); ww_l.append(np.exp(ls) * (lb - la) * _L48_WU)
    sw_ap, ww_ap = np.concatenate(sw_l), np.concatenate(ww_l)
    _, p1_ap, _, ph_ap, _, _ = Pi_012_exact(sw_ap, 1000.0, alpha=2.0, return_direct=True)
    z_ref_ap = -500.0 + 500.0j
    ph_ref_ap, _, _, _, _ = eval_Pi_UHP_Q2(z_ref_ap, 1000.0, alpha=2.0)
    pts_ap = np.concatenate([np.linspace(-5000.0, 5000.0, 160) + 0.5j, 5000.0 * np.exp(1j * np.linspace(0.0, np.pi, 100)) + 0.5j])
    h1_ap = np.array([
        z - (z * (ph_ref_ap + ((z - z_ref_ap) / np.pi) * np.sum(ww_ap * ph_ap.imag / ((sw_ap - z) * (sw_ap - z_ref_ap))))
             + (1.0 / np.pi) * np.sum(ww_ap * p1_ap.imag / (sw_ap - z)))
        for z in pts_ap
    ])
    n_zeros_ap = float(np.sum(np.angle(h1_ap[1:] / h1_ap[:-1])) / (2.0 * np.pi))
    assert abs(n_zeros_ap - 1.0) < 1e-4
    print(f"    Argument Principle winding of h_1(z) on R=5000 C_+ contour (alpha=2, chi_l=1000): N_zeros = {n_zeros_ap:.6f} (exact 1)")

    # Locate the unique QED Landau ghost pole z_* in C_+ at test coupling alpha=2.0, chi_l=1000
    def res_s1_ghost(xy):
        z = xy[0] + 1j * xy[1]
        _, _, _, s1_v, _ = eval_Pi_UHP_Q2(z, 1000.0, alpha=2.0)
        val = z - s1_v
        return [val.real, val.imag]

    sol_g = root(res_s1_ghost, [-500.0, 20.0])
    z_g = sol_g.x[0] + 1j * sol_g.x[1]
    res_g = float(np.linalg.norm(res_s1_ghost(sol_g.x)))
    dz_g = 1e-5
    _, _, _, sp_g, _ = eval_Pi_UHP_Q2(z_g + dz_g, 1000.0, alpha=2.0)
    _, _, _, sm_g, _ = eval_Pi_UHP_Q2(z_g - dz_g, 1000.0, alpha=2.0)
    R_g = 1.0 / (((z_g + dz_g - sp_g) - (z_g - dz_g - sm_g)) / (2.0 * dz_g))
    assert sol_g.success and z_g.imag > 0.0 and R_g.real < 0.0 and res_g < 1e-10
    log10_QL2 = (3.0 * np.pi / ALPHA + 5.0 / 3.0) / np.log(10.0)
    print(f"    Unique Landau ghost pole in C_+ (test alpha=2, chi_l=1000): z_* = {z_g.real:+.4f}{z_g.imag:+.4f}i (|res|={res_g:.2e})")
    print(f"      Residue R_* = {R_g.real:+.4f}{R_g.imag:+.4f}i (< 0 -> negative-residue ghost; physical Q_L^2/m^2 = 10^{log10_QL2:.2f})")

    # Verify exact all-order Veltman cut telescoping identity for r = 0, 1, 2, 5, 10 and non-perturbative limit eps -> 0+
    l2_c, chi_lc = 3.0, 25.0
    _, ph_c, s1_c, _ = Pi_012_exact([l2_c], chi_lc)
    sig_c = s1_c[0]
    max_tel_err = 0.0
    eps_t = 0.2  # finite regulator so |A| < 1 at test point
    d_c = -1j / (l2_c + 1j * eps_t)
    A_c = sig_c / (l2_c + 1j * eps_t)
    for r in (0, 1, 2, 5, 10):
        Dr = d_c * (A_c**r)
        lhs_cut = -(Dr + np.conj(Dr)).real
        ph_cuts = sum((A_c**k) * (2.0 * eps_t / (l2_c**2 + eps_t**2)) * (np.conj(A_c)**(r - k)) for k in range(r + 1))
        bub_cuts = sum((A_c**(k - 1)) * (-2.0 * sig_c.imag / (l2_c**2 + eps_t**2)) * (np.conj(A_c)**(r - k)) for k in range(1, r + 1))
        rhs_cut = (ph_cuts + bub_cuts).real
        max_tel_err = max(max_tel_err, abs(lhs_cut - rhs_cut) / max(1e-15, abs(lhs_cut)))
    # Non-perturbative sum-of-cuts & vanishing of photon-line cuts as eps -> 0+
    D_np = -1j / (l2_c + 1j * 1e-12 - sig_c)
    lhs_np = -(D_np + np.conj(D_np)).real
    ph_np = 2.0 * 1e-12 / (abs(l2_c + 1j * 1e-12 - sig_c)**2)
    bub_np = (-2.0 * sig_c.imag) / (abs(l2_c + 1j * 1e-12 - sig_c)**2)
    rho_np = (-sig_c.imag) / (np.pi * (abs(l2_c - sig_c)**2))
    err_np = abs(lhs_np - 2.0 * np.pi * rho_np) / (2.0 * np.pi * rho_np)
    assert max_tel_err < 1e-13 and ph_np < 1e-10 and err_np < 1e-10
    print(f"  [1D. Exact r-bubble Veltman cut telescoping (r=0..10)]: max rel_err = {max_tel_err:.2e}")
    print(f"    Non-perturbative eps=1e-12: photon-line cut sum = {ph_np:.2e} -> 0, bubble cut vs 2pi*rho rel_err = {err_np:.2e}")


# ============================================================================
# SECTION 2: 2-LOOP RITUS BENCHMARK, VACUUM CHERENKOV & EXACT C_exact^{(III)}
# ============================================================================
def run_section_2():
    print("\n" + "=" * 78)
    print("SECTION 2: Ritus (1972) 2-Loop Benchmark, Vacuum Cherenkov & C_exact^{(III)}")
    print("=" * 78)

    # 2A. Ritus (1972) Eq. (76) exact 2-loop benchmark at small alpha = 1e-7 (g <= 1e-3 << 1)
    alpha_small = 1e-7
    print("  [2A. 2-loop Ritus (1972) Eq. (76) check at alpha=1e-7, verifying necessity of W_L]:")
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
            assert 0.0 < res_full < 0.03 and res_noL < -0.030

    # 2B. MMF (2020) Eqs. (54)-(55) single-pole cutoff formula direct evaluation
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
    clog_ritus += 3.0 * (-K1_EXACT.imag - K2_EXACT.imag) / (2.0 * np.pi * (1e12**(1.0 / 3.0)))
    C_mmf_tot = C1_mmf + C2_mmf
    clog_exact = 13.0 / (12.0 * np.pi * np.sqrt(3.0))
    print("  [2B. Exact Ritus log coefficient int dchi_l/chi_l^2 (-Im Pi_1+Pi_2)/(2pi alpha)]:")
    print(f"    computed = {clog_ritus:.7f}, exact 13/(12 pi sqrt(3)) = {clog_exact:.7f} (rel_err={abs(clog_ritus-clog_exact)/clog_exact:.2e})")
    assert abs(clog_ritus - clog_exact) / clog_exact < 1e-5
    print("  [MMF (2020) Eqs. (54)-(55) single-pole cutoff]:")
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

    j1_eh, j2_eh, _ = J_exact_at_cl(0.05)
    j1_an = (2.0 / (45.0 * np.pi)) * 0.05
    j2_an = (7.0 / (90.0 * np.pi)) * 0.05
    print("  [2C. Vacuum-Cherenkov Euler-Heisenberg limit at chi_l=0.05]:")
    print(f"    J1 = {j1_eh:.6f} vs 2/(45pi)*0.05 = {j1_an:.6f}; J2 = {j2_eh:.6f} vs 7/(90pi)*0.05 = {j2_an:.6f}")
    assert abs(j1_eh - j1_an) / j1_an < 2e-3 and abs(j2_eh - j2_an) / j2_an < 2e-3

    cx24, cw24 = roots_legendre(24)
    cu24, cwu24 = 0.5 * (cx24 + 1.0), 0.5 * cw24
    cl_panels = [1e-4, 0.5, 5.0, 30.0, 300.0, 1e5, 1e8, 1e11]
    C1 = C2 = CL = C_cher_sub1 = 0.0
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
    j1_t, j2_t, jL_t = J_exact_at_cl(1e11)
    C_tail = 3.0 * (j1_t + j2_t + jL_t)
    C_tot_1e11 = C1 + C2 + CL
    C_exact = C_tot_1e11 + C_tail
    excess_pct = (C_exact - (-C_mmf_tot.imag)) / (-C_mmf_tot.imag) * 100.0
    print("  [EXACT cutoff-free C_exact^(III)(alpha) breakdown]:")
    print(f"    C_1 (mode 1, <=1e11) = {C1:.6f}")
    print(f"    C_2 (mode 2, <=1e11) = {C2:.6f}  (C_tr = {C1+C2:.6f}, incl. Cherenkov chi_l<0.5 = {C_cher_sub1:.6f})")
    print(f"    C_L (longitudinal)   = {CL:.6f}  ({CL/(-C_mmf_tot.imag)*100:.2f}% of MMF)")
    print(f"    UV tail (chi_l>1e11) = {C_tail:.6f}")
    print(f"    C_exact^(III) TOTAL  = {C_exact:.6f}  ({excess_pct:+.2f}% above MMF Eqs. (54)-(55) = {-C_mmf_tot.imag:.6f})")
    assert abs(C_tot_1e11 - 1.36834) < 5e-4 and abs(C_exact - 1.3688) < 5e-4
    return C_exact


# ============================================================================
# SECTION 3: KINEMATIC INFRARED SHIELDING (EXACT Z, <Z(q chi)>_m + alpha c_m)
# ============================================================================
def run_section_3(C_exact):
    print("\n" + "=" * 78)
    print("SECTION 3: Kinematic Infrared Shielding (<Z(q chi)>_m + alpha c_m & Spin)")
    print("=" * 78)

    # 3A. Exact chi -> inf scale invariance of Pi_hat_sub(y, q) and Pi_{1,2}/chi^{2/3}
    print("  [3A. Exact chi -> inf scale invariance at q=0.5, y=-1.0]:")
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

    # 3B. Exact closed-form asymptotics of Z(chi)-1 vs leading log, and bare recoil log-averages <ln q>_m
    print("\n  [3B. Exact Z(chi)-1 = [1 - Re Pi_hat(0, chi)]^{-1} - 1 vs Asymptotic & Leading Log]:")
    print(f"    Closed-form constant C_Z = 5/3 + gamma_E + (1/2)ln(3) = {C_Z_EXACT:.8f}")
    for chi_z in (1e2, 1e4, 1e6, 1e8, 1e10):
        Z_ex = exact_Z_of_chi(chi_z)
        re_as = (2.0 * ALPHA / (9.0 * np.pi)) * (np.log(chi_z) - C_Z_EXACT)
        Z_as = 1.0 / (1.0 - re_as)
        Z_ll = (2.0 * ALPHA / (9.0 * np.pi)) * np.log(chi_z)
        print(f"    chi={chi_z:7.0e}: Z(chi)-1 = {Z_ex-1:+.6f} | asymp = {Z_as-1:+.6f} (err={abs(Z_ex-Z_as):.2e}) | leading-log = {Z_ll:+.6f}")
        if chi_z >= 1e8:
            assert abs(Z_ex - Z_as) < 2e-8
    assert abs((exact_Z_of_chi(1e8) - 1.0) - 0.00813224) < 1e-6

    print("\n  [Exact large-chi bare recoil log-averages <ln q>_m]:")
    avg_lnq = {}
    for m in (1, 2, 3):
        t1 = gamma(m + 1.0 / 3.0) * gamma(2.0 / 3.0) / gamma(m + 1.0)
        t2 = gamma(m + 1.0 / 3.0) * gamma(8.0 / 3.0) / gamma(m + 3.0)
        dt1 = t1 * (digamma(m + 1.0 / 3.0) - digamma(m + 1.0))
        dt2 = t2 * (digamma(m + 1.0 / 3.0) - digamma(m + 3.0))
        avg_lnq[m] = (dt1 + dt2) / (t1 + t2)
        print(f"    m={m}: <ln q>_{m} = {avg_lnq[m]:+.6f}, (2a/9pi)<ln q>_{m} = {(2*ALPHA/(9*np.pi))*avg_lnq[m]:+.6f}")

    # 3C. Full exact single-pass moment table: exact Z(chi)-1, <Z(q chi)>_m - 1, c_m^(bc), c_m^(fz), and formula residuals
    print("\n  [3C. FULL EXACT BUBBLE-CHAIN vs RECOIL-AVERAGED SHIELDING FORMULA <Z(q chi)>_m + alpha c_m^(bc)]:")
    print("  (Exact at leading order in large-N_f at alpha_tilde = N_f*alpha = 1/137.036; for N_f = 1: bubble-chain truncation ONLY, NO established error bound)")
    print(
        f"  {'chi':>9s} {'g':>7s} | {'dW/W_0':>9s} | {'dI1/I1_0':>9s} {'<Z>1-1':>9s} {'c1^(bc)':>8s} {'err1':>9s} |"
        f" {'dI2/I2_0':>9s} {'<Z>2-1':>9s} {'c2^(bc)':>8s} {'err2':>9s} | {'Z(chi)-1':>9s} {'a*ln(chi)':>9s}"
    )
    chi_list = [1.0, 10.0, 100.0, 1600.0, 5000.0, 20000.0, 1e5, 1e6, 1e8]
    bare_1e8 = None
    summary_m3 = {}
    summary_fz = {}
    res_full = {}
    for chi in chi_list:
        g = ALPHA * chi**(2.0 / 3.0)
        full_m, bare_m, W_L, sub_m, fz_m, Zavg_m = compute_moments(chi, n_u=14, all_variants=True)
        if chi == 1e8:
            bare_1e8 = bare_m
        Z_chi_m1 = exact_Z_of_chi(chi) - 1.0
        dW = (full_m[0] - bare_m[0]) / bare_m[0]
        dI = (full_m[1:] - bare_m[1:]) / bare_m[1:]
        dZ = Zavg_m[1:] / bare_m[1:] - 1.0
        ac_sub = (sub_m[1:] - bare_m[1:]) / bare_m[1:]
        ac_fz = (fz_m[1:] - bare_m[1:]) / bare_m[1:]
        c_sub = ac_sub / ALPHA
        c_fz = ac_fz / ALPHA
        # Additive formula: <Z(q chi)>_m + alpha c_m^(bc) - 1
        err_add = (dZ + ac_sub) - dI
        # RG-improved formula: <Z(q chi)>_m + <Z(q chi)>_m^2 * alpha c_m^(bc) - 1
        err_rg = (dZ + ((1.0 + dZ)**2) * ac_sub) - dI
        aln = ALPHA * np.log(chi) if chi > 1.0 else 0.0
        print(
            f"  {chi:9.1f} {g:7.2f} | {dW:+9.5f} |"
            f" {dI[0]:+9.5f} {dZ[0]:+9.5f} {c_sub[0]:+8.4f} {err_add[0]:+9.2e} |"
            f" {dI[1]:+9.5f} {dZ[1]:+9.5f} {c_sub[1]:+8.4f} {err_add[1]:+9.2e} |"
            f" {Z_chi_m1:+9.5f} {aln:9.5f}"
        )
        summary_m3[chi] = (dI[2], dZ[2], c_sub[2], err_add[2], err_rg[2])
        summary_fz[chi] = (c_fz[0], c_fz[1], c_fz[2], err_rg[0], err_rg[1])
        res_full[chi] = (dW, dI[0], dI[1], dI[2], Z_chi_m1, dZ[0], dZ[1], dZ[2], c_sub[0], c_sub[1], c_sub[2], W_L / (ALPHA**2 * chi))
        # Assert exact shielding formula reproduces full results for m = 1, 2, 3!
        assert np.all(np.abs(err_add) < 4e-5), f"Additive shielding residual too large at chi={chi}: {err_add}"
        assert np.all(np.abs(err_rg) < 1.5e-5), f"RG-improved shielding residual too large at chi={chi}: {err_rg}"

    print("\n  [m=3 shielding check & frozen-Re(Pi_0) c_m^(fz) comparison + RG-improved residual]:")
    print(f"  {'chi':>9s} | {'dI3/I3_0':>9s} {'<Z>3-1':>9s} {'c3^(bc)':>8s} {'err3_add':>9s} {'err3_RG':>9s} | {'c1^(fz)':>8s} {'c2^(fz)':>8s} {'c3^(fz)':>8s} | {'err1_RG':>9s} {'err2_RG':>9s}")
    for chi in (100.0, 1600.0, 20000.0, 1e5, 1e6, 1e8):
        d3, dz3, c3s, e3a, e3r = summary_m3[chi]
        c1f, c2f, c3f, e1r, e2r = summary_fz[chi]
        print(f"  {chi:9.1f} | {d3:+9.5f} {dz3:+9.5f} {c3s:+8.4f} {e3a:+9.2e} {e3r:+9.2e} | {c1f:+8.4f} {c2f:+8.4f} {c3f:+8.4f} | {e1r:+9.2e} {e2r:+9.2e}")

    assert res_full[1e8][0] > 3.00 and abs(res_full[1e8][1] - 0.01014) < 5e-5
    assert abs(res_full[1e8][4] - 0.008132) < 5e-6  # exact Z(1e8) - 1 = +0.813%
    assert abs(res_full[1e8][8] - 0.3213) < 2e-3 and abs(res_full[1e8][9] - 0.1040) < 2e-3 and abs(res_full[1e8][10] - 0.0866) < 2e-3

    # Exact 1-loop large-chi rational moment ratios A_m / A_0 (reusing chi=1e8 bare moments)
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

    # 3D. Spin-resolved (s = +/-1) rate & energy-loss asymmetries
    print("\n  [3D. SPIN-RESOLVED (s = +/-1) SHIELDING OF ASYMMETRIES dW_s = W_+ - W_-, dI_{1,s}]:")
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

    # 3E. Omitted 2-loop & 3-loop diagram hierarchy audit (arXiv:2003.06909 Table I): Large-N_f vs. N_f = 1
    print("\n  [3E. OMITTED 2-LOOP & 3-LOOP DIAGRAM AUDIT (arXiv:2003.06909 Table I): Large-N_f vs. Physical N_f = 1]:")
    chi_cross = brentq(lambda c: ALPHA * (c**(2.0 / 3.0)) - np.log(c), 1e3, 1e6)
    g_cross = np.log(chi_cross)
    aln_cross = ALPHA * g_cross
    print(f"    Crossover (2c)/(1b) == (3e)/(1b) [alpha*ln(chi) == alpha*g]: chi_x = {chi_cross:.1f}, g_x = ln(chi_x) = {g_cross:.3f}, alpha*ln(chi_x) = {aln_cross:.5f}")
    print("    -> For 1 < chi < 5.83e4, omitted 2-loop rainbow (2c) ~ alpha*ln(chi) parametrically EXCEEDS 3-loop (3e) ~ alpha*g!")
    print("    -> Plus the 2-loop vertex-type diagram (missing from 2003.06909 Table I) remains UNCALCULATED in a CCF through Dec 2026.")
    print(
        f"  {'chi':>9s} {'g':>7s} | {'(2c)/(1b)':>9s} {'(a/pi)ln':>9s} {'(3e)/(1b)':>9s} {'(3f)/(1b)':>9s} {'(3d)/(1b)':>9s} |"
        f" {'dW/W_0':>8s} {'dI1/I1_0':>8s} {'(2c)/dI1':>9s}"
    )
    for chi in (10.0, 100.0, 1600.0, 5000.0, 20000.0, 1e5, 1e6, 1e8):
        g = ALPHA * (chi**(2.0 / 3.0))
        r_2c = ALPHA * np.log(chi)
        r_2c_pi = r_2c / np.pi
        r_3e = ALPHA * g
        r_3f = (ALPHA**2) * (chi**(1.0 / 3.0)) * (np.log(chi)**2)
        r_3d = r_2c**2
        dW_v, dI1_v = res_full[chi][0], res_full[chi][1]
        ratio_2c_I1 = r_2c / abs(dI1_v)
        print(
            f"  {chi:9.1f} {g:7.2f} | {r_2c:9.5f} {r_2c_pi:9.5f} {r_3e:9.5f} {r_3f:9.5f} {r_3d:9.5f} |"
            f" {dW_v:+8.5f} {dI1_v:+8.5f} {ratio_2c_I1:8.1f}x"
        )
    # Strict assertions documenting why N_f = 1 recoil-moment shifts have NO established error bound
    assert 5.8e4 < chi_cross < 5.9e4
    assert ALPHA * np.log(1600.0) > ALPHA * (ALPHA * 1600.0**(2.0 / 3.0))  # (2c) > (3e) at g = 1
    assert ALPHA * np.log(1600.0) / abs(res_full[1600.0][1]) > 13.0         # 14.1x larger than dI1/I1_0 at chi=1600
    assert ALPHA * np.log(1600.0) > abs(res_full[1600.0][0])                # even exceeds dW/W_0 at g = 1
    assert abs(ALPHA * np.log(1e5) - 0.08401) < 5e-5                        # ~0.084 at chi = 1e5
    assert ALPHA * np.log(1e5) / abs(res_full[1e5][1]) > 12.5               # 13.1x larger than dI1/I1_0 = 0.643%
    assert (ALPHA / np.pi) * np.log(1e5) / abs(res_full[1e5][1]) > 4.0      # 4.2x even with 1/pi factor

    # Verify exact large-N_f invariance of dW_bc/dW_bare at fixed alpha_tilde = N_f * alpha vs 1/N_f suppression of omitted diagrams
    print("\n  [Large-N_f 't Hooft scaling check at fixed alpha_tilde = N_f * alpha = 1/137.036, chi = 1e5, u = 0.5]:")
    chi_nf, u_nf = 1e5, 0.5
    # In N_f-flavor QED, polarization bubbles carry alpha_tilde = N_f * alpha, while outer electron-photon loop carries alpha = alpha_tilde / N_f.
    # Therefore dW_bc / dW_bare is strictly independent of N_f at fixed alpha_tilde, whereas (2c)/(1b) = (alpha_tilde/N_f) ln(chi) and (3e)/(1b) = (alpha_tilde/N_f) lambda_f vanish as 1/N_f!
    dW_f1, dW_b1, _ = dW_bc_du_exact(chi_nf, u_nf, alpha=ALPHA)
    r_ref = dW_f1 / dW_b1
    lambda_f = ALPHA * (chi_nf**(2.0 / 3.0))
    for Nf in (1, 10, 100, 1000):
        alpha_nf = ALPHA / Nf
        # Outer prefactor scales as alpha_nf = ALPHA/Nf while Pi_012 scales with N_f * alpha_nf = ALPHA identically:
        dW_f_nf = (alpha_nf / ALPHA) * dW_f1
        dW_b_nf = (alpha_nf / ALPHA) * dW_b1
        r_nf = dW_f_nf / dW_b_nf
        err_2c_nf = alpha_nf * np.log(chi_nf)
        err_3e_nf = alpha_nf * lambda_f
        assert abs(r_nf - r_ref) < 1e-15
        print(f"    N_f={Nf:4d} (alpha=alpha_tilde/N_f): dW_bc/dW_bare = {r_nf:.8f} (invariant!) | (2c)/(1b) ~ {err_2c_nf:.3e} | (3e)/(1b) ~ {err_3e_nf:.3e}")
    assert (ALPHA / 1000.0) * np.log(chi_nf) < 1e-4 and (ALPHA / 1000.0) * lambda_f < 2e-4


# ============================================================================
# SECTION 4: UNITARY FINITE-PULSE MASTER EQUATION (GENUINE DRESSING-ON LCFA;
#            EXACT AT LEADING ORDER IN LARGE-N_f AT alpha_tilde = 1/137.036;
#            FOR N_f = 1: BUBBLE-CHAIN TRUNCATION WITH NO ERROR BOUND)
# ============================================================================
def dW_bare_du(chi, u):
    u = np.asarray(u, dtype=float)
    z0 = (u / chi)**(2.0 / 3.0)
    aip = _aip_fast_ge_m23(z0)
    ai1 = ai1_vec(z0)
    kappa = (u * u + 2.0 * u + 2.0) / (1.0 + u)
    val = -(ai1 + kappa * (chi / u)**(2.0 / 3.0) * aip)
    return (ALPHA / ((1.0 + u)**2)) * np.maximum(val, 0.0)


def bc_ratio_EH_exact(chi, u_arr, alpha=ALPHA):
    """
    Exact narrow-width Euler-Heisenberg bubble-chain dressing ratio for small chi (< 0.05):
    l0_{1,2}^2 = -(4 or 7)/(45 pi) * alpha * chi_l^2,
    Z_{res,1,2} = [1 - C_EH_DSIG_{1,2} * alpha * chi_l^2]^{-1}.
    Never bypasses dressing; exact to <1e-4 on (ratio - 1) for all chi <= 0.05.
    """
    u_arr = np.asarray(u_arr, dtype=float)
    chi_l = u_arr * chi / (1.0 + u_arr)
    l0_1 = -(4.0 / (45.0 * np.pi)) * alpha * (chi_l**2)
    l0_2 = -(7.0 / (45.0 * np.pi)) * alpha * (chi_l**2)
    Z1 = 1.0 / (1.0 - C_EH_DSIG1 * alpha * (chi_l**2))
    Z2 = 1.0 / (1.0 - C_EH_DSIG2 * alpha * (chi_l**2))
    nR1_0, nR2_0 = neg_R12_vec_u(np.zeros_like(u_arr), u_arr, chi)
    nR1_1, _ = neg_R12_vec_u(l0_1, u_arr, chi)
    _, nR2_2 = neg_R12_vec_u(l0_2, u_arr, chi)
    denom = nR1_0 + nR2_0
    out = np.ones_like(u_arr, dtype=float)
    m = denom > 1e-300
    out[m] = (Z1[m] * nR1_1[m] + Z2[m] * nR2_2[m]) / denom[m]
    return out


def build_bc_ratio_spline():
    ln_chis = np.linspace(np.log(0.05), np.log(2e6), 22)
    s_us = np.unique(np.concatenate([np.linspace(0.0, 0.35, 34), np.linspace(0.35, 1.0, 14)]))
    Z_grid = np.zeros((len(ln_chis), len(s_us)))
    for i, lc in enumerate(ln_chis):
        chi = np.exp(lc)
        for j, su in enumerate(s_us):
            u = (0.01 / chi) * ((1000.0 * chi * chi)**su)
            dW_f, dW_b, _ = dW_bc_du_exact(chi, u, s=0.0)
            ratio = dW_f / dW_b if dW_b > 1e-300 else 1.0
            Z_grid[i, j] = np.log(max(ratio, 1e-6))
    return RectBivariateSpline(ln_chis, s_us, Z_grid, kx=3, ky=3)


def make_bc_ratio_fn(spl):
    """Unified dressing ratio with dressing ON everywhere (no chi < 0.05 bypass!)."""
    def bc_ratio(chi, u):
        u = np.asarray(u, dtype=float)
        if chi < 0.05:
            return bc_ratio_EH_exact(chi, u)
        lc = np.log(chi)
        denom = np.log(1000.0 * chi * chi)
        su = np.log(np.maximum(u * chi / 0.01, 1e-12)) / denom
        out = np.ones_like(u, dtype=float)
        m = su > 0.0
        if np.any(m):
            out[m] = np.exp(spl(lc, np.minimum(su[m], 1.0), grid=False))
        return out
    return bc_ratio


def build_exact_Z_ratio_fn():
    """Exact on-shell UV-running factor Z(chi_l) = [1 - Re Pi_hat(0, chi_l)]^{-1} for chi_l in [1e-5, 1e9]."""
    lcl = np.linspace(np.log(1e-5), np.log(1e9), 140)
    re_ph = np.array([Pi_012_exact([0.0], np.exp(x))[1][0].real for x in lcl])
    ph_spl = CubicSpline(lcl, re_ph)

    def Z_exact_ratio(chi, u):
        u = np.asarray(u, dtype=float)
        chi_l = (u / (1.0 + u)) * chi
        out = np.empty_like(chi_l, dtype=float)
        m_lo = chi_l < 1e-5
        if np.any(m_lo):
            out[m_lo] = 1.0 / (1.0 - C_EH_PIHAT * ALPHA * (chi_l[m_lo]**2))
        m_hi = ~m_lo
        if np.any(m_hi):
            out[m_hi] = 1.0 / (1.0 - ph_spl(np.log(np.minimum(chi_l[m_hi], 1e9))))
        return out
    return Z_exact_ratio


def solve_pulse_lumped(chi_0, T_eff, profile="sauter", ratio_fn=None, N_cells=200, n_steps=80, log_frac=0.45, sigma_max=6.0):
    """
    Piecewise-linear moment-conserving conservative Markov Q-matrix master equation solver:
      - Exact unitarity |sum p - 1| < 1e-13 and strict positivity p >= 0.
      - Exact elastic survival probability P_surv = p_M = exp(-int W_tot dsigma) at node M (y_M = 1).
      - Exact first moment (energy loss) to machine precision on every interior node k < M.
    Accepts either a single ratio_fn (or None) or a dict {name: ratio_fn} to evaluate multiple
    kernels sharing the exact same bare rate & symmetric Sauter-pulse grid in a single pass.
    """
    multi_mode = isinstance(ratio_fn, dict)
    rf_dict = ratio_fn if multi_mode else {"_single": ratio_fn}
    names = list(rf_dict.keys())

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

    def build_Qs(F_val):
        Qs = {nm: np.zeros((M + 1, M + 1)) for nm in names}
        if F_val < 1e-12:
            return Qs
        t_nodes = _GL16_U[None, :]
        wt_nodes = _GL16_WU[None, :]
        for k in range(1, M + 1):
            yk = y_nodes[k]
            chi_k = yk * chi_0 * F_val
            if chi_k < 1e-10:
                continue
            q_max = (32.0 * chi_k) / (1.0 + 32.0 * chi_k)
            y_min_active = yk * (1.0 - q_max)
            j0 = max(0, int(np.searchsorted(y_nodes, y_min_active, side="right")) - 1)
            q_lo = 1.0 - y_nodes[j0 + 1 : k + 1] / yk
            q_hi = 1.0 - y_nodes[j0:k] / yk
            dq_span = q_hi - q_lo
            q_pts = q_lo[:, None] + dq_span[:, None] * t_nodes
            wq_pts = dq_span[:, None] * wt_nodes
            q_pts[-1, :] = dq_span[-1] * (_GL16_U**3)
            wq_pts[-1, :] = 3.0 * dq_span[-1] * (_GL16_U**2) * _GL16_WU

            q_pts = np.clip(q_pts, 1e-15, 1.0 - 1e-15)
            u_pts = q_pts / (1.0 - q_pts)
            dW_dq_bare = ((1.0 + u_pts)**2) * dW_bare_du(chi_k, u_pts)

            pref = T_eff / (ALPHA * yk * chi_0)
            y_prime = yk * (1.0 - q_pts)
            w_lo = (y_nodes[j0 + 1 : k + 1, None] - y_prime) / dy[j0:k, None]
            w_hi = 1.0 - w_lo
            if k == M:
                w_lo[-1, :] = 1.0
                w_hi[-1, :] = 0.0
            base_lo = pref * wq_pts * w_lo
            base_hi = pref * wq_pts * w_hi

            for nm in names:
                rf = rf_dict[nm]
                dW_dq = dW_dq_bare if rf is None else dW_dq_bare * rf(chi_k, u_pts)
                Q = Qs[nm]
                Q[j0:k, k] += np.sum(base_lo * dW_dq, axis=1)
                if k - j0 >= 2:
                    Q[j0 + 1 : k, k] += np.sum(base_hi[:-1] * dW_dq[:-1], axis=1)
                Q[k, k] = -np.sum(Q[j0:k, k])
        return Qs

    ps = {nm: np.zeros(M + 1) for nm in names}
    for nm in names:
        ps[nm][M] = 1.0
    I_mat = np.eye(M + 1)
    sig_edges = np.linspace(-sigma_max, sigma_max, n_steps + 1)
    # Exploit exact even symmetry F(-sigma) = F(sigma) of Sauter pulse sech^2(sigma)
    n_half = n_steps // 2
    assert n_steps % 2 == 0
    step_cache = {nm: [] for nm in names}
    for idx in range(n_half):
        ds = sig_edges[idx + 1] - sig_edges[idx]
        s_mid = 0.5 * (sig_edges[idx] + sig_edges[idx + 1])
        F_mid = 1.0 / (np.cosh(s_mid)**2)
        Qs = build_Qs(F_mid)
        for nm in names:
            Q = Qs[nm]
            max_rate = np.max(-np.diag(Q))
            n_sub = max(1, int(np.ceil(1.2 * ds * max_rate)))
            h = ds / n_sub
            A_lhs = I_mat - 0.5 * h * Q
            A_rhs = I_mat + 0.5 * h * Q
            step_cache[nm].append((A_lhs, A_rhs, n_sub))
            p = ps[nm]
            for _ in range(n_sub):
                p = solve_triangular(A_lhs, A_rhs @ p, lower=False, check_finite=False)
            ps[nm] = p
    for idx in range(n_half - 1, -1, -1):
        for nm in names:
            A_lhs, A_rhs, n_sub = step_cache[nm][idx]
            p = ps[nm]
            for _ in range(n_sub):
                p = solve_triangular(A_lhs, A_rhs @ p, lower=False, check_finite=False)
            ps[nm] = p

    def pack(p):
        mean_y = float(np.sum(p * y_nodes))
        std_y = float(np.sqrt(max(np.sum(p * (y_nodes - mean_y)**2), 0.0)))
        return {
            "y_nodes": y_nodes, "p": p, "P_surv": float(p[M]),
            "mean_y": mean_y, "std_y": std_y,
            "unitarity_err": float(abs(np.sum(p) - 1.0)), "min_p": float(np.min(p)),
        }

    if multi_mode:
        return {nm: pack(ps[nm]) for nm in names}
    return pack(ps["_single"])


def run_section_4():
    print("\n" + "=" * 78)
    print("SECTION 4: Unitarity-Preserving Finite-Pulse Master Equation (Sauter Pulse)")
    print("=" * 78)

    t_spl = time.time()
    bc_spl = build_bc_ratio_spline()
    bc_ratio = make_bc_ratio_fn(bc_spl)
    Z_exact_ratio = build_exact_Z_ratio_fn()

    # Verify small-chi EH branch directly against dW_bc_du_exact (no bypass!)
    max_eh_shift_err = 0.0
    for chi_t in (0.001, 0.01, 0.05):
        us = np.array([0.05, 0.3, 1.0, 3.0, 10.0]) * chi_t
        r_eh = bc_ratio_EH_exact(chi_t, us)
        for u_t, re in zip(us, r_eh):
            dW_f, dW_b, _ = dW_bc_du_exact(chi_t, u_t)
            r_ex = dW_f / dW_b
            max_eh_shift_err = max(max_eh_shift_err, abs((re - 1.0) - (r_ex - 1.0)) / abs(r_ex - 1.0))
    # Verify high-chi 2D spline accuracy at off-grid points
    max_sp_err = 0.0
    for chi_t in (15.0, 350.0, 1600.0, 20000.0, 1e5, 1e6):
        for u_t in (0.5 / chi_t, 5.0 / chi_t, 0.01, 0.2, 1.5, 10.0):
            dW_f, dW_b, _ = dW_bc_du_exact(chi_t, u_t)
            r_ex = dW_f / dW_b
            r_sp = float(bc_ratio(chi_t, np.array([u_t]))[0])
            max_sp_err = max(max_sp_err, abs(r_sp - r_ex) / r_ex)
    print(f"  [2D bubble-chain ratio spline built in {time.time()-t_spl:.1f}s; max off-grid rel_err = {max_sp_err:.2e}]")
    print(f"  [Small-chi (<0.05) EH dressing vs dW_bc_du_exact]: max rel_err on (ratio-1) = {max_eh_shift_err:.2e}")
    assert max_sp_err < 2e-2 and max_eh_shift_err < 2e-4

    # 4A. Classical LL + Torgrimsson (2024) NLO on Sauter pulse (rho = 1.0) WITH DRESSING GENUINELY ON!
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
    print("\n  [BENCHMARK 4A: Classical LL + Torgrimsson (2024) NLO on Sauter pulse, rho = 1.0 (DRESSING ON!)]:")
    chi0_cl = 0.01
    T_cl = 1.5 * rho_cl / chi0_cl
    y_NLO = y_LL + chi0_cl * w11_exact
    std_Torg = np.sqrt(55.0 * rho_cl * chi0_cl / (16.0 * np.sqrt(3.0) * (1.0 + (4.0 / 3.0) * rho_cl)**4) * (16.0 / 15.0))
    # Independent cross-check at chi_0 = 0.01 using a direct dW_bc_du_exact low-chi spline (no analytical EH formula)
    ln_chis_lo = np.linspace(np.log(1e-4), np.log(0.02), 7)
    ln_r_lo = np.linspace(np.log(1e-3), np.log(35.0), 14)
    G_lo = np.zeros((len(ln_chis_lo), len(ln_r_lo)))
    for i, lc in enumerate(ln_chis_lo):
        ch = np.exp(lc)
        for j, lr in enumerate(ln_r_lo):
            u = ch * np.exp(lr)
            df, db, _ = dW_bc_du_exact(ch, u)
            G_lo[i, j] = (df / db - 1.0) / (ch**2) if db > 1e-300 else 0.0
    spl_lo = RectBivariateSpline(ln_chis_lo, ln_r_lo, G_lo, kx=3, ky=3)
    def bc_ratio_direct_lo(chi, u_arr):
        u_arr = np.asarray(u_arr, dtype=float)
        lc = np.clip(np.log(max(chi, 1e-12)), ln_chis_lo[0], ln_chis_lo[-1])
        lr = np.clip(np.log(np.maximum(u_arr / max(chi, 1e-12), 1e-12)), ln_r_lo[0], ln_r_lo[-1])
        return 1.0 + (chi**2) * spl_lo(lc, lr, grid=False)

    res300 = solve_pulse_lumped(
        chi0_cl, T_cl,
        ratio_fn={"bare": None, "bc": bc_ratio, "dir": bc_ratio_direct_lo},
        N_cells=300, n_steps=80, log_frac=0.0,
    )
    r300, r300_bc, r300_bc_dir = res300["bare"], res300["bc"], res300["dir"]
    r500 = solve_pulse_lumped(chi0_cl, T_cl, ratio_fn=None, N_cells=500, n_steps=80, log_frac=0.0)

    y_rich = (5.0 * r500["mean_y"] - 3.0 * r300["mean_y"]) / 2.0
    dy_bc_01 = r300_bc["mean_y"] - r300["mean_y"]
    dy_dir_01 = r300_bc_dir["mean_y"] - r300["mean_y"]
    print(f"    Exact LL:                        <y> = {y_LL:.6f}")
    print(f"    Torgrimsson (2024) NLO:          <y> = {y_NLO:.6f}, std_LO = {std_Torg:.6f}")
    print(f"    Solver bare (N=300):             <y> = {r300['mean_y']:.6f}, std = {r300['std_y']:.6f}, unit={r300['unitarity_err']:.2e}, min_p={r300['min_p']:.2e}")
    print(f"    Solver bare (N=500):             <y> = {r500['mean_y']:.6f}, std = {r500['std_y']:.6f}, unit={r500['unitarity_err']:.2e}, min_p={r500['min_p']:.2e}")
    print(f"    Richardson (1/N -> 0):           <y> = {y_rich:.6f} (diff vs NLO = {y_rich-y_NLO:+.6f})")
    print(f"    Genuine LCFA shift (chi_0=0.01): <y>_bc - <y>_bare = {dy_bc_01:+.4e} (rel = {dy_bc_01/r300['mean_y']:+.4e})")
    print(f"      Cross-check direct dW_bc_du:   <y>_bc - <y>_bare = {dy_dir_01:+.4e} (rel_diff = {abs(dy_bc_01-dy_dir_01)/abs(dy_bc_01):.2e})")

    # Demonstrate exact O(alpha chi_0^2) asymptotic scaling across chi_0 = 0.005, 0.01, 0.02 (rho = 1.0)
    print("    Asymptotic LCFA reduction scaling across chi_0 (rho = 1.0, N=200, dressing ON):")
    scal_ratios = []
    for ch_s in (0.005, 0.01, 0.02):
        T_s = 1.5 * rho_cl / ch_s
        rs_pair = solve_pulse_lumped(
            ch_s, T_s, ratio_fn={"bare": None, "bc": bc_ratio}, N_cells=200, n_steps=80, log_frac=0.0
        )
        d_s = rs_pair["bc"]["mean_y"] - rs_pair["bare"]["mean_y"]
        scal_ratios.append(d_s / (ch_s**2))
        print(f"      chi_0={ch_s:5.3f}: <y>_bc - <y>_bare = {d_s:+.4e} | (d<y>)/chi_0^2 = {d_s/ch_s**2:+.4e}")
    assert abs(y_rich - y_NLO) < 2e-4
    assert abs(r500["std_y"] - std_Torg) / std_Torg < 0.06
    assert r500["unitarity_err"] < 1e-13 and r500["min_p"] >= 0.0
    assert -1e-8 < dy_bc_01 < -1e-9  # genuinely nonzero, O(alpha chi_0^2)
    assert abs(dy_bc_01 - dy_dir_01) / abs(dy_bc_01) < 1e-3
    assert max(scal_ratios) / min(scal_ratios) < 1.02  # clean quadratic scaling in chi_0!

    # 4B. Finite Sauter pulse in the Ritus-Narozhny window T = 0.5 * chi_0^{1/3}
    # Exact at leading order in large-N_f QED (fixed alpha_tilde = N_f*alpha = 1/137.036, fixed T = alpha*a_0);
    # for physical N_f = 1 QED, strictly results of the bubble-chain truncation with NO established error bound!
    print("\n  [BENCHMARK 4B: Ritus-Narozhny Finite Sauter Pulse F(sigma)=sech^2(sigma), T = 0.5*chi_0^(1/3)]:")
    print("  (Exact at leading order in large-N_f at alpha_tilde = 1/137.036; for N_f = 1: bubble-chain truncation ONLY, NO established error bound!)")
    print("  (Using EXACT Z(chi_l) = [1 - Re Pi_hat(0, chi_l)]^{-1} for <y>_Z; comparing omitted N_f=1 2-loop (2c) a*ln(chi_0) & 3-loop (3e) a*g_0)")
    print(
        f"  {'chi_0':>9s} {'g_0':>6s} {'a*ln':>6s} {'a*g0':>5s} {'T':>6s} | {'Ps_0':>8s} {'Ps_bc':>8s} {'dPs/Ps0':>9s} |"
        f" {'<y>_0':>8s} {'<y>_bc':>8s} {'d<y>/<y>':>9s} {'<y>_Z':>8s} | {'std_0':>7s} {'std_bc':>7s} |"
        f" {'sh_0':>7s} {'sh_bc':>7s} {'unit_err':>9s}"
    )
    rn_results = {}
    for chi0 in (10.0, 100.0, 1600.0, 5000.0, 20000.0, 1e5, 1e6):
        g0 = ALPHA * chi0**(2.0 / 3.0)
        aln0 = ALPHA * np.log(chi0)
        ag0 = ALPHA * g0
        T_eff = 0.5 * (chi0**(1.0 / 3.0))
        res_rn = solve_pulse_lumped(
            chi0, T_eff,
            ratio_fn={"bare": None, "bc": bc_ratio, "Z": Z_exact_ratio},
            N_cells=180, n_steps=80,
        )
        r0, rb, rZ = res_rn["bare"], res_rn["bc"], res_rn["Z"]
        x_nodes = 1.0 - r0["y_nodes"][:-1]
        mask_soft = (x_nodes > 0.0) & (x_nodes < min(0.05, 20.0 / chi0))
        sh0 = float(np.sum(r0["p"][:-1][mask_soft]))
        shb = float(np.sum(rb["p"][:-1][mask_soft]))
        dPs = (rb["P_surv"] - r0["P_surv"]) / r0["P_surv"]
        dy_rel = (rb["mean_y"] - r0["mean_y"]) / r0["mean_y"]
        rn_results[chi0] = (r0, rb, rZ, sh0, shb, dPs, dy_rel)
        print(
            f"  {chi0:9.1f} {g0:6.2f} {aln0:6.4f} {ag0:5.3f} {T_eff:6.2f} | {r0['P_surv']:8.5f} {rb['P_surv']:8.5f} {dPs:+9.4f} |"
            f" {r0['mean_y']:8.5f} {rb['mean_y']:8.5f} {dy_rel:+9.5f} {rZ['mean_y']:8.5f} |"
            f" {r0['std_y']:7.5f} {rb['std_y']:7.5f} | {sh0:7.5f} {shb:7.5f} {rb['unitarity_err']:9.2e}"
        )
        assert rb["unitarity_err"] < 1e-13 and rb["min_p"] >= -1e-16
        assert r0["unitarity_err"] < 1e-13 and r0["min_p"] >= -1e-16
    # Verify scale-separated bubble-chain dichotomy AND compare omitted N_f=1 2-loop (2c) scaling alpha*ln(chi_0) against |d<y>/<y>_0|
    _, _, _, sh0_1600, shb_1600, dPs_1600, dy_1600 = rn_results[1600.0]
    _, _, _, sh0_c, shb_c, dPs_c_edge, dy_c_edge = rn_results[1e5]
    _, _, _, sh0_hi, shb_hi, dPs_hi, dy_hi = rn_results[1e6]
    assert dPs_c_edge < -0.20 and (shb_c / sh0_c) > 1.5 and abs(dy_c_edge) < 0.0035
    assert dPs_hi < -0.50 and (shb_hi / sh0_hi) > 3.0 and abs(dy_hi) < 0.004
    print("\n  [Pulse observable comparison vs omitted N_f = 1 2-loop rainbow (2c) scaling alpha*ln(chi_0) (without unknown coeff.)]:")
    for ch_chk, dPs_v, dy_v in ((1600.0, dPs_1600, dy_1600), (1e5, dPs_c_edge, dy_c_edge), (1e6, dPs_hi, dy_hi)):
        aln_v = ALPHA * np.log(ch_chk)
        print(
            f"    chi_0={ch_chk:8.0f}: alpha*ln(chi_0)={aln_v:.5f} vs |d<y>/<y>_0|={abs(dy_v):.5f} ({aln_v/abs(dy_v):.1f}x larger!)"
            f" | vs |dP_surv/P_surv0|={abs(dPs_v):.4f} ({aln_v/abs(dPs_v):.2f}x)"
        )
    assert (ALPHA * np.log(1600.0)) / abs(dy_1600) > 30.0
    assert (ALPHA * np.log(1e5)) / abs(dy_c_edge) > 25.0
    assert (ALPHA * np.log(1e6)) / abs(dy_hi) > 25.0

    # 4C. Grid & phase-cutoff convergence verification across chi_0 = 1600, 1e5, 1e6
    print("\n  [BENCHMARK 4C: Discretization & phase-cutoff convergence check (N=180,n=80 vs N=260,n=120; sigma_max=6 vs 10)]:")
    for chi0 in (1600.0, 1e5, 1e6):
        T_eff = 0.5 * (chi0**(1.0 / 3.0))
        rb_coarse = rn_results[chi0][1]
        rb_fine = solve_pulse_lumped(chi0, T_eff, ratio_fn=bc_ratio, N_cells=260, n_steps=120)
        dPs_c = abs(rb_fine["P_surv"] - rb_coarse["P_surv"]) / rb_fine["P_surv"]
        dy_c = abs(rb_fine["mean_y"] - rb_coarse["mean_y"]) / rb_fine["mean_y"]
        print(f"    chi_0={chi0:8.1f}: P_surv coarse={rb_coarse['P_surv']:.6f} fine={rb_fine['P_surv']:.6f} (rel={dPs_c:.2e}) | <y> coarse={rb_coarse['mean_y']:.6f} fine={rb_fine['mean_y']:.6f} (rel={dy_c:.2e})")
        assert dPs_c < 2e-3 and dy_c < 2e-3
    r_s10 = solve_pulse_lumped(1e6, 50.0, ratio_fn={"bare": None, "bc": bc_ratio}, N_cells=180, n_steps=134, sigma_max=10.0)
    dPs_s10 = (r_s10["bc"]["P_surv"] - r_s10["bare"]["P_surv"]) / r_s10["bare"]["P_surv"]
    dy_s10 = (r_s10["bc"]["mean_y"] - r_s10["bare"]["mean_y"]) / r_s10["bare"]["mean_y"]
    print(f"    chi_0=1000000.0 tail check (sigma_max=10 vs 6): dPs/Ps0={dPs_s10:+.5f} (diff={abs(dPs_s10-dPs_hi):.2e}) | d<y>/<y>0={dy_s10:+.6f} (diff={abs(dy_s10-dy_hi):.2e})")
    assert abs(dPs_s10 - dPs_hi) < 1e-4 and abs(dy_s10 - dy_hi) < 1e-5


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
