#!/usr/bin/env python3
"""
Verification script for PC-000195 (Revision 2):
Exact Continuum Spectral Theory (across Unweighted L^2, Physical L^1,
Appendix A.7 / Weighted Odd Hilbert Spaces, and Smooth-Data Hydrodynamic
Green's Functions), Complete (w, k*tau_R) Phase Diagram (including both
k_{c,gap}^{(z)}(w) and k_{c,cut}^{(z)}(w)), Late-Time Moment Populations,
Attractor Deviation Time tau_D(k, m), and Time-Dependent Non-Adiabaticity,
Volterra Shear Dynamics, and Self-Consistent Conformal RTA Bjorken Background
(extending Sharell, Brewer, and Ke, arXiv:2609.20705).

Dependencies: Python 3 standard library, numpy, scipy only. No network calls.
Exits with status 0 iff all analytical identities, Weyl sequences, limiting
cases, matrix cross-checks, time-dependent Volterra evolutions, and numerical
assertions pass.
"""

import math
import time
import numpy as np
from scipy import integrate, linalg, optimize, sparse
from scipy.interpolate import CubicSpline
from scipy.special import digamma, j0, j1, jv, lpmv

# High-precision Catalan's constant G = sum_{n=0}^inf (-1)^n / (2n+1)^2
CATALAN_G = 0.91596559417721901505460351493238411
EULER_GAMMA = 0.57721566490153286060651209008240243


# ==============================================================================
# SECTION 1: EXACT 2609.20705 MOMENT MATRICES (FOR INDEPENDENT CROSS-CHECKS)
# ==============================================================================
def _A_coeff(l, m):
    return (7 * l * l + 7 * l - 5 * m * m - 4) / ((2 * l - 1) * (2 * l + 3))


def _B_coeff(l, m):
    if l < 2 or abs(m) > l - 2:
        return 0.0
    return ((l + 2) / (2 * l - 1)) * math.sqrt(
        ((l - 1) ** 2 - m ** 2) * (l ** 2 - m ** 2) / ((2 * l - 3) * (2 * l + 1))
    )


def _C_coeff(l, m):
    return _B_coeff(l + 2, m) * (5.0 / (4.0 + l) - 1.0)


def _D_coeff(l, m):
    val = (l + m - 1) * (l + m)
    if val <= 0 or l < 1:
        return 0.0
    return 0.5 * math.sqrt(val / ((2 * l + 1) * (2 * l - 1)))


def _t_coeff(l, m):
    """Appendix A.7 similarity-transformed off-diagonal t_l = sqrt((l-1)/(l+4)) B_{l+2}^m."""
    return math.sqrt((l - 1.0) / (l + 4.0)) * _B_coeff(l + 2, m)


def build_decoupled_matrices(lmax):
    """Build exact even-x (sound, shear) and odd-x (longitudinal shear) blocks of 2609.20705 Eqs. (2.10)-(2.11)."""
    even_full = [(l, m) for l in range(lmax + 1) for m in range(-l, l + 1) if (l + m) % 2 == 0]
    eidx = {st: i for i, st in enumerate(even_full)}
    Ne = len(even_full)
    Hf_e = np.zeros((Ne, Ne))
    Hg_e = np.zeros((Ne, Ne))
    C_e = np.zeros((Ne, Ne))
    for i, (l, m) in enumerate(even_full):
        Hf_e[i, i] = _A_coeff(l, m)
        if (l - 2, m) in eidx:
            Hf_e[i, eidx[(l - 2, m)]] = _B_coeff(l, m)
        if (l + 2, m) in eidx:
            Hf_e[i, eidx[(l + 2, m)]] = _C_coeff(l, m)
        if (l + 1, m - 1) in eidx:
            Hg_e[i, eidx[(l + 1, m - 1)]] += _D_coeff(l + 1, -(m - 1))
        if (l - 1, m - 1) in eidx:
            Hg_e[i, eidx[(l - 1, m - 1)]] -= _D_coeff(l, m)
        if (l - 1, m + 1) in eidx:
            Hg_e[i, eidx[(l - 1, m + 1)]] += _D_coeff(l, -m)
        if (l + 1, m + 1) in eidx:
            Hg_e[i, eidx[(l + 1, m + 1)]] -= _D_coeff(l + 1, m + 1)
        if l > 1:
            C_e[i, i] = 1.0

    Us_cols, Ush_cols = [], []
    for l in range(lmax + 1):
        for m in range(0, l + 1):
            if (l + m) % 2 != 0:
                continue
            if m == 0:
                v = np.zeros(Ne)
                v[eidx[(l, 0)]] = 1.0
                Us_cols.append(v)
            else:
                vp = np.zeros(Ne)
                vp[eidx[(l, m)]] = 1.0 / math.sqrt(2.0)
                vp[eidx[(l, -m)]] = ((-1) ** m) / math.sqrt(2.0)
                Us_cols.append(vp)
                vm = np.zeros(Ne)
                vm[eidx[(l, m)]] = 1.0 / math.sqrt(2.0)
                vm[eidx[(l, -m)]] = -((-1) ** m) / math.sqrt(2.0)
                Ush_cols.append(vm)
    Us = np.column_stack(Us_cols)
    Ush = np.column_stack(Ush_cols)
    cross_err = np.max(np.abs(Us.T @ (Hf_e + Hg_e + C_e) @ Ush))
    assert cross_err < 1e-14, f"Sound/shear cross coupling nonzero: {cross_err}"

    odd_full = [(l, m) for l in range(1, lmax + 1) for m in range(-l, l + 1) if (l + m) % 2 == 1]
    oidx = {st: i for i, st in enumerate(odd_full)}
    No = len(odd_full)
    Hf_o = np.zeros((No, No))
    Hg_o = np.zeros((No, No))
    C_o = np.zeros((No, No))
    for i, (l, m) in enumerate(odd_full):
        Hf_o[i, i] = _A_coeff(l, m)
        if (l - 2, m) in oidx:
            Hf_o[i, oidx[(l - 2, m)]] = _B_coeff(l, m)
        if (l + 2, m) in oidx:
            Hf_o[i, oidx[(l + 2, m)]] = _C_coeff(l, m)
        if (l + 1, m - 1) in oidx:
            Hg_o[i, oidx[(l + 1, m - 1)]] += _D_coeff(l + 1, -(m - 1))
        if (l - 1, m - 1) in oidx:
            Hg_o[i, oidx[(l - 1, m - 1)]] -= _D_coeff(l, m)
        if (l - 1, m + 1) in oidx:
            Hg_o[i, oidx[(l - 1, m + 1)]] += _D_coeff(l, -m)
        if (l + 1, m + 1) in oidx:
            Hg_o[i, oidx[(l + 1, m + 1)]] -= _D_coeff(l + 1, m + 1)
        if l > 1:
            C_o[i, i] = 1.0
    Uz_cols = []
    for l in range(1, lmax + 1):
        for m in range(0, l + 1):
            if (l + m) % 2 != 1:
                continue
            if m == 0:
                v = np.zeros(No)
                v[oidx[(l, 0)]] = 1.0
                Uz_cols.append(v)
            else:
                v = np.zeros(No)
                v[oidx[(l, m)]] = 1.0 / math.sqrt(2.0)
                v[oidx[(l, -m)]] = ((-1) ** m) / math.sqrt(2.0)
                Uz_cols.append(v)
    Uz = np.column_stack(Uz_cols)

    return (
        (Us.T @ Hf_e @ Us, Us.T @ Hg_e @ Us, Us.T @ C_e @ Us),
        (Ush.T @ Hf_e @ Ush, Ush.T @ Hg_e @ Ush, Ush.T @ C_e @ Ush),
        (Uz.T @ Hf_o @ Uz, Uz.T @ Hg_o @ Uz, Uz.T @ C_o @ Uz),
        cross_err,
    )


def build_Htilde_sector(m, N, parity=+1):
    """Build Appendix A.6/A.7 similarity-transformed Htilde^(m) = P^{1/2} H^(m) P^{-1/2} (m >= 2)."""
    l0 = m if parity == +1 else m + 1
    H = np.zeros((N, N))
    p = np.ones(N)
    for n in range(N - 1):
        l = l0 + 2 * n
        p[n + 1] = p[n] * (l - 1.0) / (l + 4.0)
    for n in range(N):
        l = l0 + 2 * n
        H[n, n] = _A_coeff(l, m)
        if n > 0:
            H[n, n - 1] = _B_coeff(l, m)
        if n + 1 < N:
            H[n, n + 1] = _C_coeff(l, m)
    sqp = np.sqrt(p)
    Htilde = (sqp[:, None] * H) / sqp[None, :]
    return Htilde


# ==============================================================================
# SECTION 2: EXACT CONTINUUM SECULAR MATRICES M_sound, M_yy, M_zz
# ==============================================================================
def M_even_exact(lam, w, k, ny=None, nd_per_panel=24):
    """
    Exact continuum secular matrices M_sound (2x2) and M_yy (scalar) for tau/tau_R = w,
    k*tau_R = k, eigenvalue lam*tau_R = lam, valid for Re(sigma) <= 1 (Re(lam) <= 1 + 1/w).
    Uses analytic asymptotic subtraction M = M^asymp + M^rem, quadratic node clustering
    near y = 1 (y = cos((pi/2) u^2)), overflow-free (1-y^2)/(1-q^2 y^2) evaluation, and
    geometrically graded d-panels near d = 0.
    """
    sigma = w * (lam - 1.0)
    kappa = k * w
    if ny is None:
        ny = max(64, min(320, int(64 + 3.5 * abs(sigma.imag))))
    xi_u, w_u = np.polynomial.legendre.leggauss(ny)
    u = 0.5 * (xi_u + 1.0)
    wu = 0.5 * w_u
    alpha = (0.5 * math.pi) * (u * u)
    y = np.cos(alpha)
    s_a = np.sin(alpha)
    y2 = y * y
    omy2 = s_a * s_a
    opy2 = 1.0 + y2
    wy = s_a * (math.pi * u * wu)

    pref0 = 2.0 * wy / (opy2 ** 3)
    pow_0 = np.exp((3.0 - sigma) * np.log(omy2))
    tanh_UP = omy2 / opy2
    c0 = np.sum(pref0 * pow_0)
    c1 = np.sum(pref0 * pow_0 * tanh_UP)

    if k == 0.0:
        inv = w / (1.0 - sigma)
        M00_a, M0x_a, Mx0_a, Mxx_a, Myy_a = c0 * inv, 0.0j, 0.0j, 1.5 * c1 * inv, 1.5 * c1 * inv
    else:
        z = (1.0 - sigma) / kappa
        R = np.sqrt(z * z + 1.0)
        L_J0 = 1.0 / R
        L_mIJ1 = -1j * (1.0 - z / R)
        L_J1_t = R - z
        L_cos2 = L_J0 - L_J1_t
        M00_a = (c0 / k) * L_J0
        M0x_a = (math.sqrt(3.0) * c1 / k) * L_mIJ1
        Mx0_a = (math.sqrt(3.0) * c0 / k) * L_mIJ1
        Mxx_a = (3.0 * c1 / k) * L_cos2
        Myy_a = (3.0 * c1 / k) * L_J1_t

    d_max = min(20.0, 36.0 / max(1.0, 3.0 - sigma.real))
    h_max = min(0.8, 8.0 / max(1.0, kappa))
    d_split = min(0.2, h_max)
    graded = [0.0, d_split * 1e-5, d_split * 1e-4, d_split * 1e-3, d_split * 1e-2, d_split * 0.1, d_split]
    n_unif = max(8, int(math.ceil((d_max - d_split) / h_max)))
    edges = np.concatenate([graded[:-1], np.linspace(d_split, d_max, n_unif + 1)])

    xi_d, w_d = np.polynomial.legendre.leggauss(nd_per_panel)
    d = np.concatenate([0.5 * (b - a) * xi_d + 0.5 * (a + b) for a, b in zip(edges[:-1], edges[1:])])
    wd = np.concatenate([0.5 * (b - a) * w_d for a, b in zip(edges[:-1], edges[1:])])

    q2 = np.exp(-2.0 * d)
    om_q2 = -np.expm1(-2.0 * d)
    chunk = 256
    M00_r = M0x_r = Mx0_r = Mxx_r = Myy_r = 0.0j
    for s0 in range(0, len(d), chunk):
        ds = d[s0 : s0 + chunk]
        wds = wd[s0 : s0 + chunk]
        q2s = q2[s0 : s0 + chunk]
        om_q2s = om_q2[s0 : s0 + chunk]
        om = omy2[:, None] + om_q2s[None, :] * y2[:, None]
        op = 1.0 + y2[:, None] * q2s[None, :]
        tanh_U = om / op
        ratio_pow = np.exp((3.0 - sigma) * np.log(omy2[:, None] / om))
        W_mat = pref0[:, None] * (op ** 2) * ratio_pow
        g00 = np.sum(W_mat, axis=0) - c0
        g0x = math.sqrt(3.0) * (np.sum(W_mat * tanh_UP[:, None], axis=0) - c1)
        gx0 = math.sqrt(3.0) * (np.sum(W_mat * tanh_U, axis=0) - c0)
        gxx = 3.0 * (np.sum(W_mat * tanh_U * tanh_UP[:, None], axis=0) - c1)
        exp_d = w * wds * np.exp(-(1.0 - sigma) * ds)
        A = kappa * ds
        J0 = j0(A)
        J1 = j1(A)
        J1A = np.where(np.abs(A) < 1e-8, 0.5 - A * A / 16.0, J1 / np.where(np.abs(A) < 1e-8, 1.0, A))
        M00_r += np.sum(exp_d * g00 * J0)
        M0x_r += np.sum(exp_d * g0x * (-1j * J1))
        Mx0_r += np.sum(exp_d * gx0 * (-1j * J1))
        Mxx_r += np.sum(exp_d * gxx * (J0 - J1A))
        Myy_r += np.sum(exp_d * gxx * J1A)
    return (
        np.array([[M00_a + M00_r, M0x_a + M0x_r], [Mx0_a + Mx0_r, Mxx_a + Mxx_r]], dtype=np.complex128),
        Myy_a + Myy_r,
    )


def M_zz_exact(lam, w, k, ny=96, nd_per_panel=28):
    """
    Exact continuum secular function M_zz for longitudinal shear (odd-x parity, T^{0z}),
    valid for Re(sigma) <= 2 (Re(lam) <= 1 + 2/w).
    """
    sigma = w * (lam - 1.0)
    kappa = k * w
    xi_u, w_u = np.polynomial.legendre.leggauss(ny)
    u = 0.5 * (xi_u + 1.0)
    wu = 0.5 * w_u
    alpha = (0.5 * math.pi) * (u * u)
    y = np.cos(alpha)
    s_a = np.sin(alpha)
    y2 = y * y
    omy2 = s_a * s_a
    opy2 = 1.0 + y2
    wy = s_a * (math.pi * u * wu)

    pref_y = 24.0 * wy * y2 / (opy2 ** 4)
    pow_0 = np.exp((3.0 - sigma) * np.log(omy2))
    cz = np.sum(pref_y * pow_0)

    if k == 0.0:
        Mzz_a = w * cz / (2.0 - sigma)
    else:
        z = (2.0 - sigma) / kappa
        Mzz_a = (cz / k) / np.sqrt(z * z + 1.0)

    d_max = min(24.0, 40.0 / max(0.5, 4.0 - sigma.real))
    h_max = min(0.8, 8.0 / max(1.0, kappa))
    d_split = min(0.2, h_max)
    graded = [0.0, d_split * 1e-6, d_split * 1e-5, d_split * 1e-4, d_split * 1e-3, d_split * 1e-2, d_split * 0.1, d_split]
    n_unif = max(10, int(math.ceil((d_max - d_split) / h_max)))
    edges = np.concatenate([graded[:-1], np.linspace(d_split, d_max, n_unif + 1)])
    xi_d, w_d = np.polynomial.legendre.leggauss(nd_per_panel)
    d = np.concatenate([0.5 * (b - a) * xi_d + 0.5 * (a + b) for a, b in zip(edges[:-1], edges[1:])])
    wd = np.concatenate([0.5 * (b - a) * w_d for a, b in zip(edges[:-1], edges[1:])])

    q2 = np.exp(-2.0 * d)
    om_q2 = -np.expm1(-2.0 * d)
    chunk = 256
    Mzz_r = 0.0j
    for s0 in range(0, len(d), chunk):
        ds = d[s0 : s0 + chunk]
        wds = wd[s0 : s0 + chunk]
        q2s = q2[s0 : s0 + chunk]
        om_q2s = om_q2[s0 : s0 + chunk]
        om = omy2[:, None] + om_q2s[None, :] * y2[:, None]
        op = 1.0 + y2[:, None] * q2s[None, :]
        ratio_pow = np.exp((3.0 - sigma) * np.log(omy2[:, None] / om))
        gz_rem = np.sum(pref_y[:, None] * op * ratio_pow, axis=0) - cz
        Mzz_r += np.sum(w * wds * np.exp(-(2.0 - sigma) * ds) * gz_rem * j0(kappa * ds))
    return Mzz_a + Mzz_r


def F_sh_closed(eps):
    """Exact closed-form transverse-shear boundary kernel F_sh(eps) at sigma = 1."""
    a = np.tanh(eps)
    b = 1.0 / np.cosh(eps)
    L = np.where(eps > 30.0, 2.0 * np.exp(-eps), np.log(1.0 / np.tanh(0.5 * eps)))
    return (2.0 / 3.0) * a + b * b * (math.pi / 4.0 - a + 0.5 * math.pi * a * a) - (a ** 3) * b * L


def F_z_closed(eps):
    """Exact closed-form longitudinal-shear boundary kernel F_z(eps) at sigma = 2."""
    a = np.tanh(eps)
    b = 1.0 / np.cosh(eps)
    L = np.where(eps > 30.0, 2.0 * np.exp(-eps), np.log(1.0 / np.tanh(0.5 * eps)))
    return (1.0 / 3.0) * a + b * b * (-math.pi / 4.0 + a + 0.5 * math.pi * b * b) - a * (b ** 3) * L


def _graded_eps_grid(kappa, emax=16.0, nd=24):
    h_max = min(1.0, 10.0 / max(1.0, kappa))
    e_split = min(0.2, h_max)
    graded = [0.0, e_split * 1e-6, e_split * 1e-5, e_split * 1e-4, e_split * 1e-3, e_split * 1e-2, e_split * 0.1, e_split]
    n_unif = max(12, int(math.ceil((emax - e_split) / h_max)))
    edges = np.concatenate([graded[:-1], np.linspace(e_split, emax, n_unif + 1)])
    xi, wt = np.polynomial.legendre.leggauss(nd)
    eps = np.concatenate([0.5 * (b - a) * xi + 0.5 * (a + b) for a, b in zip(edges[:-1], edges[1:])])
    we = np.concatenate([0.5 * (b - a) * wt for a, b in zip(edges[:-1], edges[1:])])
    return eps, we


def M_yy_at_cut(w, k):
    """Fast 1D exact evaluation of M_yy(1 + 1/w; w, k) via closed-form F_sh(eps) with graded panels."""
    kappa = k * w
    eps, we = _graded_eps_grid(kappa, emax=16.0, nd=24)
    A = kappa * eps
    J1A = np.where(A < 1e-8, 0.5 - A * A / 16.0, j1(A) / np.where(A < 1e-8, 1.0, A))
    return 2.0 / k + 3.0 * w * np.sum(we * J1A * (F_sh_closed(eps) - 2.0 / 3.0))


def M_zz_at_cut(w, k):
    """Fast 1D exact evaluation of M_zz(1 + 2/w; w, k) via closed-form F_z(eps) with graded panels."""
    kappa = k * w
    eps, we = _graded_eps_grid(kappa, emax=16.0, nd=24)
    return 1.0 / k + 3.0 * w * np.sum(we * j0(kappa * eps) * (F_z_closed(eps) - 1.0 / 3.0))


# ==============================================================================
# SECTION 3: EXACT CONTINUUM VOLTERRA SOLVERS (CONSTANT & ARBITRARY tau_R(tau))
# ==============================================================================
_NX = 48
_XI_V, _WX_V = np.polynomial.legendre.leggauss(_NX)
_XP = 0.5 * (_XI_V + 1.0)
_WXP = 0.5 * _WX_V
_XP2 = _XP * _XP
_SQ = np.sqrt(1.0 - _XP2)


def _exp_trap_weights(u, up):
    """Exact exponential product-trapezoidal quadrature weights for int e^{-(u - u')} f(u') du'."""
    M = len(up)
    W = np.zeros(M)
    h = np.diff(up)
    emh = np.exp(-h)
    phi1 = np.where(h < 1e-5, 1.0 - 0.5 * h + h * h / 6.0 - h ** 3 / 24.0, (1.0 - emh) / h)
    scale = np.exp(-(u - up[1:]))
    W[:-1] += scale * (phi1 - emh)
    W[1:] += scale * (1.0 - phi1)
    return W


def _volterra_kernels(tau, tp, k):
    r = tp / tau
    S = np.sqrt((1.0 - _XP2)[:, None] + (r[None, :] ** 2) * (_XP2[:, None]))
    A = k * (tau * tau - tp[None, :] ** 2) * _SQ[:, None] / (tau * S + tp[None, :])
    J0 = j0(A)
    J1 = j1(A)
    J1A = np.where(np.abs(A) < 1e-8, 0.5 - A * A / 16.0, J1 / np.where(np.abs(A) < 1e-8, 1.0, A))
    wx = _WXP[:, None]
    return (
        np.sum(wx * S * J0, axis=0),
        np.sum(wx * S * 3.0 * _SQ[:, None] * (-1j * J1), axis=0),
        np.sum(wx * _SQ[:, None] * (-1j * J1), axis=0),
        np.sum(wx * 3.0 * (1.0 - _XP2[:, None]) * (J0 - J1A), axis=0),
        np.sum(wx * 3.0 * (1.0 - _XP2[:, None]) * J1A, axis=0),
    )


def _K_yy(tau, tp, k):
    r = tp / tau
    S = np.sqrt((1.0 - _XP2)[:, None] + (r[None, :] ** 2) * (_XP2[:, None]))
    A = k * (tau * tau - tp[None, :] ** 2) * _SQ[:, None] / (tau * S + tp[None, :])
    J1A = np.where(np.abs(A) < 1e-8, 0.5 - A * A / 16.0, j1(A) / np.where(np.abs(A) < 1e-8, 1.0, A))
    return np.sum(_WXP[:, None] * 3.0 * (1.0 - _XP2[:, None]) * J1A, axis=0)


def _H_bg(r):
    """Exact conformal Bjorken energy kernel H(r) = int_0^1 dx' sqrt(1 - x'^2 + r^2 x'^2)."""
    r = np.asarray(r, dtype=np.float64)
    out = np.empty_like(r)
    small = (1.0 - r) < 1e-7
    omr2 = np.maximum(0.0, 1.0 - r * r)
    s = np.sqrt(omr2)
    out[small] = 1.0 - (1.0 / 3.0) * (1.0 - r[small]) - (1.0 / 15.0) * ((1.0 - r[small]) ** 2)
    out[~small] = 0.5 * (r[~small] + np.arcsin(s[~small]) / s[~small])
    return out


def solve_volterra(k, tau_grid, F0_modes):
    """Exact continuum Volterra solver for constant tau_R = 1."""
    M = len(tau_grid)
    tau0 = tau_grid[0]
    E0, Jx0, Jy0, Am_cos, Am_sin = F0_modes
    E_free = np.zeros(M, dtype=np.complex128)
    Jx_free = np.zeros(M, dtype=np.complex128)
    Jy_free = np.zeros(M, dtype=np.complex128)
    for i, tau in enumerate(tau_grid):
        r = tau0 / tau
        S = np.sqrt(1.0 - _XP2 + r * r * _XP2)
        A = k * (tau * tau - tau0 * tau0) * _SQ / (tau * S + tau0)
        efac = math.exp(-(tau - tau0))
        K00, K0x, Kx0, Kxx, Kyy = _volterra_kernels(tau, np.array([tau0]), k)
        ef = efac * (K00[0] * E0 + K0x[0] * Jx0)
        jxf = efac * (Kx0[0] * E0 + Kxx[0] * Jx0)
        jyf = efac * (Kyy[0] * Jy0)
        for m, amp in Am_cos.items():
            ef += efac * amp * np.sum(_WXP * S * (_SQ ** m) * 2.0 * ((-1j) ** m) * jv(m, A))
            jxf += efac * amp * np.sum(_WXP * (_SQ ** (m + 1)) * ((-1j) ** (m - 1)) * (jv(m - 1, A) - jv(m + 1, A)))
        for m, amp in Am_sin.items():
            jyf += efac * amp * np.sum(_WXP * (_SQ ** (m + 1)) * ((-1j) ** (m - 1)) * (jv(m - 1, A) + jv(m + 1, A)))
        E_free[i], Jx_free[i], Jy_free[i] = ef, jxf, jyf

    E, Jx, Jy = E_free.copy(), Jx_free.copy(), Jy_free.copy()
    for i in range(1, M):
        tau = tau_grid[i]
        tp = tau_grid[: i + 1]
        wt = _exp_trap_weights(tau, tp)
        K00, K0x, Kx0, Kxx, Kyy = _volterra_kernels(tau, tp, k)
        denom = 1.0 - wt[-1]
        E[i] = (E_free[i] + np.sum(wt[:-1] * (K00[:-1] * E[:i] + K0x[:-1] * Jx[:i]))) / denom
        Jx[i] = (Jx_free[i] + np.sum(wt[:-1] * (Kx0[:-1] * E[:i] + Kxx[:-1] * Jx[:i]))) / denom
        Jy[i] = (Jy_free[i] + np.sum(wt[:-1] * (Kyy[:-1] * Jy[:i]))) / denom
    return E, Jx, Jy


def solve_shear_volterra_squeezed(tau_grid, u_grid, k):
    """
    Exact continuum shear Volterra solver for arbitrary time-dependent tau_R(tau)
    with u(tau) = int_0^tau dtau'/tau_R(tau'), initialized in the longitudinally
    squeezed state F_0 = (4/tau_0) delta(x) sin(phi) (Jy(0+) = 1), whose exact
    free-streaming solution is Jy_free(tau) = exp(-u(tau)) * 2 J1(k*tau) / (k*tau).
    """
    M = len(tau_grid)
    Jy = np.zeros(M, dtype=np.float64)
    Jy[0] = 1.0
    for i in range(1, M):
        tau = tau_grid[i]
        u = u_grid[i]
        D0 = math.exp(-u)
        arg = k * tau
        j_free = D0 * (1.0 if arg < 1e-10 else 2.0 * j1(arg) / arg)
        if u_grid[0] > 0.0:
            D_sub = math.exp(-(u - u_grid[0])) - math.exp(-u)
            j_free += D_sub * float(_K_yy(tau, np.array([0.5 * tau_grid[0]]), k)[0]) * Jy[0]
        up = u_grid[: i + 1]
        tp = tau_grid[: i + 1]
        wt = _exp_trap_weights(u, up)
        Kvals = _K_yy(tau, tp, k)
        Jy[i] = (j_free + np.sum(wt[:-1] * Kvals[:-1] * Jy[:i])) / (1.0 - wt[-1])
    return Jy


def solve_conformal_rta_attractor(tau_min=1e-8, w_max=70.0, N_lo=400, du_mid=0.008, w_mid=6.0, du_hi=0.016):
    """
    Zero-truncation Volterra solution of the exact self-consistent conformal RTA
    Bjorken attractor (Florkowski-Ryblewski-Strickland / Romatschke / Kamata et al.):
      tau_R(tau) = 5(eta/s)/T(tau),  T(tau) propto e(tau)^{1/4},  E(tau) = tau * e(tau),
      E(tau) = D(tau, 0) + int_0^tau (dtau'/tau_R(tau')) D(tau, tau') H(tau'/tau) E(tau').
    Uses a graded u-grid, CubicSpline antiderivative for u(tau), and a banded damping
    cutoff u(tau) - u(tau') <= 38 (since exp(-38) < 3.2e-17).
    Returns normalized (tau/tau_*, w, w_id, T/T_id, u, E_inf, b1, A_fs, C_inf).
    """
    tau_lo = np.geomspace(tau_min, 0.5, N_lo, endpoint=False)
    s_mid = np.arange(0.5 ** (2.0 / 3.0), w_mid, du_mid / 1.5)
    s_hi = np.arange(w_mid, w_max, du_hi / 1.5)
    tau = np.unique(np.concatenate([tau_lo, s_mid ** 1.5, s_hi ** 1.5]))
    M = len(tau)
    c_fs0, _ = integrate.quad(lambda r: 0.75 * (r ** (-0.25)) * float(_H_bg(r)), 0.0, 1.0, epsabs=1e-14, epsrel=1e-14)
    E = 1.0 / ((1.0 + tau) ** (1.0 / 3.0))
    for _ in range(80):
        inv_tauR = (E / tau) ** 0.25
        u = np.zeros(M)
        u[0] = (4.0 / 3.0) * tau[0] * inv_tauR[0]
        s = tau ** 0.75
        f_s = (4.0 / 3.0) * (tau ** 0.25) * inv_tauR
        anti = CubicSpline(s, f_s).antiderivative()
        u[1:] = u[0] + (anti(s[1:]) - anti(s[0]))

        E_new = np.zeros(M)
        E_new[0] = math.exp(-u[0]) + (1.0 - math.exp(-u[0])) * c_fs0
        for i in range(1, M):
            ui = u[i]
            j0 = int(np.searchsorted(u[:i], ui - 38.0))
            if j0 == 0:
                D0_contrib = math.exp(-ui) + (math.exp(-(ui - u[0])) - math.exp(-ui)) * float(_H_bg(0.5 * tau[0] / tau[i]))
            else:
                D0_contrib = 0.0
            up = u[j0 : i + 1]
            tp = tau[j0 : i + 1]
            wt = _exp_trap_weights(ui, up)
            E_new[i] = (D0_contrib + np.sum(wt[:-1] * _H_bg(tp[:-1] / tau[i]) * E_new[j0:i])) / (1.0 - wt[-1])
        if np.max(np.abs(E_new - E) / E) < 1e-13:
            E = E_new
            break
        E = E_new

    w = tau * ((E / tau) ** 0.25)
    e43 = E * (tau ** (1.0 / 3.0))
    idx = np.where(w > 0.5 * w_max)[0]
    poly = np.polyfit(1.0 / w[idx], e43[idx], 4)
    E_inf = float(poly[4])
    b1 = float(poly[3] / E_inf)
    tau_star = E_inf ** (-3.0 / 8.0)
    tau_norm = tau / tau_star
    w_id = tau_norm ** (2.0 / 3.0)
    T_over_Tid = w / w_id
    A_fs = E_inf ** (-0.25)
    C_inf = ((5.0 / (4.0 * math.pi)) ** (4.0 / 9.0)) * E_inf
    return tau_norm, w, w_id, T_over_Tid, u, E_inf, b1, A_fs, C_inf


def eval_L_lm_volterra(l, m, tau_idx, k, tau_grid, E, Jx, Jy, F0_modes, channel="shear"):
    n_lm = math.sqrt(math.factorial(l + m) / ((2 * l + 1) * math.factorial(l - m)))
    tau = tau_grid[tau_idx]
    tau0 = tau_grid[0]
    E0, Jx0, Jy0, Am_cos, Am_sin = F0_modes
    r0 = tau0 / tau
    S0 = np.sqrt(1.0 - _XP2 + r0 * r0 * _XP2)
    Plm0 = lpmv(m, l, r0 * _XP / S0) / n_lm
    A0 = k * (tau * tau - tau0 * tau0) * _SQ / (tau * S0 + tau0)
    ef0 = math.exp(-(tau - tau0))
    u_free = 0.0j
    if channel == "shear":
        u_free += ef0 * 1.5 * Jy0 * np.sum(_WXP * S0 * Plm0 * _SQ * ((-1j) ** (m - 1)) * (jv(m - 1, A0) + jv(m + 1, A0)))
        for n, amp in Am_sin.items():
            u_free += ef0 * amp * np.sum(
                _WXP * S0 * Plm0 * (_SQ ** n) * (((-1j) ** abs(m - n)) * jv(abs(m - n), A0) - ((-1j) ** (m + n)) * jv(m + n, A0))
            )
    else:
        u_free += ef0 * E0 * np.sum(_WXP * S0 * Plm0 * ((-1j) ** m) * jv(m, A0))
        u_free += ef0 * 1.5 * Jx0 * np.sum(_WXP * S0 * Plm0 * _SQ * ((-1j) ** (m - 1)) * (jv(m - 1, A0) - jv(m + 1, A0)))
        for n, amp in Am_cos.items():
            u_free += ef0 * amp * np.sum(
                _WXP * S0 * Plm0 * (_SQ ** n) * (((-1j) ** abs(m - n)) * jv(abs(m - n), A0) + ((-1j) ** (m + n)) * jv(m + n, A0))
            )

    tp = tau_grid[: tau_idx + 1]
    wt = _exp_trap_weights(tau, tp)
    r = tp / tau
    S = np.sqrt((1.0 - _XP2)[:, None] + (r[None, :] ** 2) * (_XP2[:, None]))
    Plm = lpmv(m, l, (r[None, :] * _XP[:, None]) / S) / n_lm
    A = k * (tau * tau - tp[None, :] ** 2) * _SQ[:, None] / (tau * S + tp[None, :])
    wx = _WXP[:, None]
    if channel == "shear":
        kern = 1.5 * np.sum(wx * S * Plm * _SQ[:, None] * ((-1j) ** (m - 1)) * (jv(m - 1, A) + jv(m + 1, A)), axis=0)
        u_coll = np.sum(wt * kern * Jy[: tau_idx + 1])
    else:
        kE = np.sum(wx * S * Plm * ((-1j) ** m) * jv(m, A), axis=0)
        kJx = 1.5 * np.sum(wx * S * Plm * _SQ[:, None] * ((-1j) ** (m - 1)) * (jv(m - 1, A) - jv(m + 1, A)), axis=0)
        u_coll = np.sum(wt * (kE * E[: tau_idx + 1] + kJx * Jx[: tau_idx + 1]))
    return u_free, u_coll


# ==============================================================================
# MAIN VERIFICATION SUITE
# ==============================================================================
def main():
    t_start = time.perf_counter()
    print("=" * 78)
    print("PC-000195 VERIFICATION SUITE (boost-invariant RTA with transverse gradients)")
    print("=" * 78)

    # --------------------------------------------------------------------------
    # VERIFICATION 1: Function-space spectra, Weyl sequences, & continuum reduction
    # --------------------------------------------------------------------------
    print("\n[1] Function-space spectra, Weyl sequences, & continuum secular reduction")

    # 1a. Direct Weyl sequence checks in L^2(S^2), L^1(S^2), and H_{5/4}^{(-)}
    w_w, k_w, gamma_w, phi0_w = 1.0, 2.0, 1.5, 0.7
    omega_w = w_w * (gamma_w - k_w * math.cos(phi0_w))
    xi_q, wt_q = np.polynomial.legendre.leggauss(64)
    u_q, wu_q = xi_q, wt_q
    v_q, wv_q = xi_q, wt_q
    psi_L2 = math.sqrt(4.0 / 3.0) * (np.sin(0.5 * math.pi * (u_q + 1.0)) ** 2)
    dpsi_L2 = math.sqrt(4.0 / 3.0) * (0.5 * math.pi) * np.sin(math.pi * (u_q + 1.0))
    psi_L1 = np.sin(0.5 * math.pi * (u_q + 1.0)) ** 2
    dpsi_L1 = 0.5 * math.pi * np.sin(math.pi * (u_q + 1.0))
    raw_eta_L1 = np.sin(math.pi * v_q) * (np.sin(0.5 * math.pi * (v_q + 1.0)) ** 2)
    eta_L1_v = raw_eta_L1 / float(np.sum(wv_q * np.abs(raw_eta_L1)))

    print("    1a. Weyl sequence residual ||(H(tau) - lam) F_n|| / ||F_n|| (w=1, k=2, gamma=1.5):")
    l2_res_prev = l1_res_prev = hw_res_prev = 1e9
    for L in [5.0, 10.0, 20.0, 40.0, 80.0]:
        c = 2.0 * L
        delta = 1.0 / L
        t = c + L * u_q
        x = np.exp(-t)
        sq = np.sqrt(1.0 - x * x)
        phi = phi0_w + delta * v_q

        # Unweighted L^2(S^2) at Re(lam) = 1 + 1/(2w)
        res_l2 = (
            ((1.0 / w_w) * (x * x * (3.5 - 1j * omega_w) * psi_L2 + (1.0 - x * x) * dpsi_L2 / L))[:, None] * psi_L2[None, :]
            + 1j * k_w * (sq[:, None] * np.cos(phi)[None, :] - math.cos(phi0_w)) * psi_L2[:, None] * psi_L2[None, :]
        )
        n_nh_l2 = math.sqrt(float(np.sum((wu_q[:, None] * wv_q[None, :]) * (np.abs(res_l2) ** 2))))
        fx_l2 = math.sqrt(L) * (x ** (0.5 - 1j * omega_w)) * psi_L2
        fp_l2 = math.sqrt(delta / (2.0 * math.pi)) * psi_L2
        c0_l2 = np.sum(wu_q * fx_l2) * np.sum(wv_q * fp_l2)
        cx_l2 = math.sqrt(3.0) * np.sum(wu_q * sq * fx_l2) * np.sum(wv_q * np.cos(phi) * fp_l2)
        cy_l2 = math.sqrt(3.0) * np.sum(wu_q * sq * fx_l2) * np.sum(wv_q * np.sin(phi) * fp_l2)
        n_ph_l2 = math.sqrt(abs(c0_l2) ** 2 + abs(cx_l2) ** 2 + abs(cy_l2) ** 2)
        b_l2 = n_nh_l2 + n_ph_l2

        # Physical L^1(S^2) at Re(lam) = 1 + 1/w
        res_l1 = (
            ((1.0 / w_w) * (x * x * (3.0 - 1j * omega_w) * psi_L1 + (1.0 - x * x) * dpsi_L1 / L))[:, None] * eta_L1_v[None, :]
            + 1j * k_w * (sq[:, None] * np.cos(phi)[None, :] - math.cos(phi0_w)) * psi_L1[:, None] * eta_L1_v[None, :]
        )
        n_nh_l1 = float(np.sum((wu_q[:, None] * wv_q[None, :]) * np.abs(res_l1)))
        fx_l1 = np.exp(1j * omega_w * t) * psi_L1
        c0_l1 = np.sum(wu_q * fx_l1) * np.sum(wv_q * eta_L1_v)
        cx_l1 = math.sqrt(3.0) * np.sum(wu_q * sq * fx_l1) * np.sum(wv_q * np.cos(phi) * eta_L1_v)
        cy_l1 = math.sqrt(3.0) * np.sum(wu_q * sq * fx_l1) * np.sum(wv_q * np.sin(phi) * eta_L1_v)
        n_ph_l1 = abs(c0_l1) + 0.5 * math.sqrt(3.0) * (abs(cx_l1) + abs(cy_l1))
        b_l1 = n_nh_l1 + n_ph_l1

        # Weighted odd Hilbert space H_{5/4}^{(-)} at Re(lam) = 1 + 7/(4w)
        res_hw = (
            ((1.0 / w_w) * (x * x * (2.25 - 1j * omega_w) * psi_L2 + (1.0 - x * x) * dpsi_L2 / L))[:, None] * psi_L2[None, :]
            + 1j * k_w * (sq[:, None] * np.cos(phi)[None, :] - math.cos(phi0_w)) * psi_L2[:, None] * psi_L2[None, :]
        )
        n_nh_hw = math.sqrt(float(np.sum((wu_q[:, None] * wv_q[None, :]) * (np.abs(res_hw) ** 2))))
        cz_hw = math.sqrt(3.0) * np.sum(wu_q * math.sqrt(L) * (x ** (0.25 - 1j * omega_w)) * psi_L2) * np.sum(wv_q * fp_l2)
        n_pz_hw = abs(cz_hw) * math.sqrt(6.0 / 11.0)
        b_hw = n_nh_hw + n_pz_hw

        assert b_l2 < l2_res_prev and b_l1 < l1_res_prev and b_hw < hw_res_prev
        l2_res_prev, l1_res_prev, hw_res_prev = b_l2, b_l1, b_hw
        print(
            f"        L={L:4.1f}: L^2(1+1/2w) <= {b_l2:.4e} (P_H={n_ph_l2:.2e}) | "
            f"L^1(1+1/w) <= {b_l1:.4e} (P_H={n_ph_l1:.2e}) | "
            f"H_{{5/4}}^{{(-)}} (1+7/4w) <= {b_hw:.4e} (P_z={n_pz_hw:.2e})"
        )
    assert l2_res_prev < 3e-2 and l1_res_prev < 5e-2 and hw_res_prev < 3e-2

    # 1b. Appendix A.7 fixed-m weighted space H_P^{(m,s)} & isotropic H^{-5/4}(S^2) high-m check
    Ht_e = build_Htilde_sector(m=2, N=120, parity=+1)
    Ht_o = build_Htilde_sector(m=2, N=120, parity=-1)
    skew_err_e = float(np.max(np.abs((Ht_e + Ht_e.T) - 2.0 * np.diag(np.diag(Ht_e)))))
    skew_err_o = float(np.max(np.abs((Ht_o + Ht_o.T) - 2.0 * np.diag(np.diag(Ht_o)))))
    assert skew_err_e < 1e-13 and skew_err_o < 1e-13
    ev_e = np.sort(linalg.eigvals(Ht_e).real)
    ev_o = np.sort(linalg.eigvals(Ht_o).real)
    assert abs(ev_e[0] - 1.0) < 1e-3 and abs(ev_e[1] - 1.75) < 0.25 and ev_o[0] > 1.55
    m_big = 1000000
    a_big_err = abs(_A_coeff(m_big + 6, m_big) - 0.5)
    t_big_err = abs(_t_coeff(m_big + 6, m_big) - 0.5 * math.sqrt(7.0 * 8.0))
    assert a_big_err < 2e-5 and t_big_err < 2e-4
    print(
        f"    1b. App. A.7 H_P^(m=2, N=120): skew-sym err = {max(skew_err_e, skew_err_o):.2e}, "
        f"even Re(lam_0, lam_1) = ({ev_e[0]:.6f}, {ev_e[1]:.6f}), odd min Re(lam) = {ev_o[0]:.6f}"
    )
    print(
        f"        High-m isotropic H^(-5/4) check (m=10^6, n=3): "
        f"|A_{{m+6}}^m - 1/2| = {a_big_err:.2e}, |t_{{m+6}}^m - sqrt(14)| = {t_big_err:.2e}"
    )

    w_star_L2 = optimize.brentq(lambda ww: M_even_exact(1.0 + 0.5 / ww, ww, 0.0)[0][0, 0].real - 1.0, 0.1, 2.0, xtol=1e-13)
    assert abs(w_star_L2 - 0.598579617144) < 1e-10
    print(f"        k=0 L^2 exit thresholds: w_*^(0) = {w_star_L2:.8f} (m=0), w = 0.5 (m=+-1), w = 1.5 (z-shear; w=1 in L^1, w=0.25 in H_{{5/4}}^{{(-)}})")

    # 1c. Exact continuum secular equations vs truncated 2609.20705 matrices (l_max = 26)
    print("    1c. Exact continuum secular reduction vs 2609.20705 matrix (l_max = 26):")
    (Hfs, Hgs, Cs), (Hfsh, Hgsh, Csh), (Hfz, Hgz, Cz), cross_err = build_decoupled_matrices(26)
    print(f"        Sound/shear exact decoupling max cross entry: {cross_err:.2e}")

    for w_t, k_t in [(2.0, 1.0), (5.0, 2.0)]:
        ev_s = linalg.eigvals(Hfs / w_t + 1j * k_t * Hgs + Cs)
        lam_s = ev_s[np.argmin(ev_s.real)]
        if lam_s.imag < 0:
            lam_s = np.conj(lam_s)
        Ms, _ = M_even_exact(lam_s, w_t, k_t)
        det_s = abs((1.0 - Ms[0, 0]) * (1.0 - Ms[1, 1]) - Ms[0, 1] * Ms[1, 0])
        assert det_s < 1e-5, f"Sound secular mismatch: {det_s}"
        print(f"        w={w_t:3.1f}, k={k_t:3.1f} sound  matrix lam = {lam_s.real:.8f} + {lam_s.imag:.8f}j | |det(I-Ms)| = {det_s:.2e}")

    ev_sh = linalg.eigvals(Hfsh / 2.0 + 1j * 1.0 * Hgsh + Csh)
    lam_sh = ev_sh[np.argmin(ev_sh.real)].real
    _, Myy = M_even_exact(lam_sh, 2.0, 1.0)
    assert abs(1.0 - Myy) < 1e-5
    print(f"        w=2.0, k=1.0 shear  matrix lam = {lam_sh:.8f}              | |1-M_yy|    = {abs(1.0 - Myy):.2e}")

    ev_z = linalg.eigvals(Hfz / 2.0 + 1j * 0.8 * Hgz + Cz)
    lam_z = ev_z[np.argmin(ev_z.real)].real
    Mzz = M_zz_exact(lam_z, 2.0, 0.8)
    assert abs(1.0 - Mzz) < 5e-4
    print(f"        w=2.0, k=0.8 z-sh   matrix lam = {lam_z:.8f}              | |1-M_zz|    = {abs(1.0 - Mzz):.2e}")

    lam_m0_small = optimize.brentq(lambda lam: (1.0 - M_even_exact(lam, 0.005, 0.0)[0][0, 0]).real, 200.0, 200.99)
    shift_m0 = lam_m0_small - 200.0
    exact_shift_m0 = 1.0 - math.pi / 4.0
    assert abs(shift_m0 - exact_shift_m0) < 2e-3
    print(f"        k=0, w=0.005: lam_{{m=0}} - 1/w = {shift_m0:.8f} (exact 1 - pi/4 = {exact_shift_m0:.8f})")

    max_mzz_id_err = 0.0
    for w_z in [0.1, 0.25, 1.0, 5.0]:
        mz0 = M_zz_exact(2.0 / w_z, w_z, 0.0).real
        mz74 = M_zz_exact(1.0 + 7.0 / (4.0 * w_z), w_z, 0.0).real
        max_mzz_id_err = max(max_mzz_id_err, abs(mz0 - 1.0), abs(mz74 - 4.0 * w_z) / (4.0 * w_z))
    assert max_mzz_id_err < 1e-12
    print(f"        k=0 odd identities M_zz(2/w; w, 0) = 1 and M_zz(1+7/(4w); w, 0) = 4w verified (max rel err = {max_mzz_id_err:.2e}).")

    ev_trunc = linalg.eigvals(Hfs + Cs)
    min_nonhydro_l26 = min(ev_trunc.real[ev_trunc.real > 1.3])
    assert abs(min_nonhydro_l26 - (1.0 + _A_coeff(26, 26))) < 1e-12
    print(
        f"        Global l<=lmax boundary mode (w=1, k=0, L^2 edge = 1.5, smooth cut = 2.0): "
        f"lmax=26 -> {min_nonhydro_l26:.8f}, lmax=50 -> {1.0 + _A_coeff(50, 50):.8f}"
    )

    lam_sh_e = optimize.brentq(lambda lam: M_even_exact(lam, 0.002, 1.0, ny=56, nd_per_panel=20)[1].real - 1.0, 500.0, 500.99)
    lam_z_e = optimize.brentq(lambda lam: M_zz_exact(lam, 0.002, 0.6, ny=56, nd_per_panel=20).real - 1.0, 1000.0, 1000.99)
    assert abs((lam_sh_e - 500.0) - 0.25) < 5e-3 and abs((lam_z_e - 1000.0) - 0.20) < 5e-3
    print(
        f"        Early-time dispersion (w=0.002): shear(k=1) lam-1/w = {lam_sh_e - 500.0:.6f} (exact 0.25), "
        f"z-shear(k=0.6) lam-2/w = {lam_z_e - 1000.0:.6f} (exact 0.20)"
    )

    M_c1, _ = M_even_exact(1.1 + 3.831j, 10.0, 4.6691, ny=160, nd_per_panel=24)
    M_c2, _ = M_even_exact(1.1 + 3.831j, 10.0, 4.6691, ny=220, nd_per_panel=32)
    q_err = float(np.max(np.abs(M_c1 - M_c2)))
    Mz_c1 = M_zz_exact(2.75, 1.0, 1.3253, ny=96, nd_per_panel=28)
    Mz_c2 = M_zz_exact(2.75, 1.0, 1.3253, ny=144, nd_per_panel=40)
    qz_err = abs(Mz_c1 - Mz_c2)
    assert q_err < 1e-6 and qz_err < 1e-12
    print(f"        Quadrature refinement: even sound max diff = {q_err:.2e}, odd M_zz(2.75,1,1.3253) diff = {qz_err:.2e}")

    max_fsh_err = max(
        abs(integrate.quad(lambda u: (math.sinh(u) ** 3 / math.cosh(u) ** 4) / math.tanh(u + e), 0, 30)[0] - F_sh_closed(e))
        for e in [0.05, 0.5, 2.0]
    )
    max_fz_err = max(
        abs(integrate.quad(lambda u: (math.sinh(u) / math.cosh(u) ** 4) / math.tanh(u + e), 0, 30)[0] - F_z_closed(e))
        for e in [0.05, 0.5, 2.0]
    )
    assert max_fsh_err < 1e-11 and max_fz_err < 1e-13
    eps_t = 1e-4
    gz_num, _ = integrate.quad(
        lambda u: (math.sinh(u) ** 1.25 / math.cosh(u) ** 4) * (math.cosh(u + eps_t) / math.sinh(u + eps_t) ** 1.25),
        0.0,
        30.0,
        epsabs=1e-14,
        epsrel=1e-14,
    )
    c1_gz = 4.0 / 3.0 + 1.25 * (float(digamma(1.25)) + EULER_GAMMA)
    gz_asy = 0.25 * math.pi - 1.25 * eps_t * math.log(2.0 / eps_t) + c1_gz * eps_t
    gz_asy_err = abs(gz_num - gz_asy)
    assert gz_asy_err < 1e-6
    print(
        f"        Boundary kernels: max err F_sh = {max_fsh_err:.2e}, F_z = {max_fz_err:.2e}, "
        f"G_z(1e-4; 7/4) asymp err = {gz_asy_err:.2e}"
    )

    # --------------------------------------------------------------------------
    # VERIFICATION 2: Complete Exact (w, k*tau_R) Phase Diagram & Asymptotics
    # --------------------------------------------------------------------------
    print("\n[2] Complete exact phase diagram in (w = tau/tau_R, k*tau_R)")

    c0p_exact = CATALAN_G + 0.5 - math.pi / 4.0 - (math.pi / 4.0) * math.log(2.0)
    c1p_exact = (5.0 / 12.0) * math.pi - 1.0 / 3.0 - (4.0 / 3.0) * math.log(2.0)
    czp_exact = 1.0 + math.pi / 4.0 - 2.0 * math.log(2.0)
    c0p_num, _ = integrate.quad(lambda th: (math.cos(th) ** 2) * (2.0 * math.log(math.cos(0.5 * th)) - math.log(math.cos(th))), 0.0, 0.5 * math.pi, epsabs=1e-13, epsrel=1e-13)
    c1p_num, _ = integrate.quad(lambda th: (math.cos(th) ** 3) * (2.0 * math.log(math.cos(0.5 * th)) - math.log(math.cos(th))), 0.0, 0.5 * math.pi, epsabs=1e-13, epsrel=1e-13)
    czp_num, _ = integrate.quad(lambda th: 3.0 * (math.sin(th) ** 2) * math.cos(th) * (2.0 * math.log(math.cos(0.5 * th)) - math.log(math.cos(th))), 0.0, 0.5 * math.pi, epsabs=1e-13, epsrel=1e-13)
    assert abs(c0p_exact - c0p_num) < 1e-12 and abs(c1p_exact - c1p_num) < 1e-12 and abs(czp_exact - czp_num) < 1e-12
    denom_C = CATALAN_G + math.pi - 0.5 - (4.0 + math.pi / 4.0) * math.log(2.0)
    assert abs(denom_C - (c0p_exact + 3.0 * c1p_exact)) < 1e-15
    C_sound_exact = math.sqrt((4.0 + math.pi) / denom_C)
    s_coeff_sound = ((2.0 + math.pi / 4.0) ** 2) / (2.0 * C_sound_exact ** 2)
    slope_sh_small_w = 3.0 * c1p_exact
    slope_sh_large_w = 4.0 / (3.0 * math.pi)
    slope_zcut_large_w = 4.0 / math.pi
    slope_zgap_large_w = 5.0 / math.pi

    xi_i, w_i = np.polynomial.legendre.leggauss(128)
    u_i = 0.5 * (xi_i + 1.0)
    wu_i = 0.5 * w_i
    al_i = (0.5 * math.pi) * (u_i * u_i)
    y_i = np.cos(al_i)
    sa_i = np.sin(al_i)
    y2_i, omy2_i, opy2_i = y_i * y_i, sa_i * sa_i, 1.0 + y_i * y_i
    wy_i = sa_i * (math.pi * u_i * wu_i)
    pref_i = 24.0 * wy_i * y2_i / (opy2_i ** 4)
    cz_74 = float(np.sum(pref_i * (omy2_i ** 1.25)))

    def _gz_rem_74(eps):
        q2 = math.exp(-2.0 * eps)
        om_q2 = -math.expm1(-2.0 * eps)
        om = omy2_i + om_q2 * y2_i
        op = 1.0 + q2 * y2_i
        return float(np.sum(pref_i * op * ((omy2_i / om) ** 1.25))) - cz_74

    rem_I2, _ = integrate.quad(lambda e: (e * e) * math.exp(-0.25 * e) * _gz_rem_74(e), 0.0, 60.0, epsabs=1e-14, epsrel=1e-14)
    I2_74 = 128.0 * cz_74 + rem_I2
    Dz_quarter = I2_74 / 256.0
    Cz_gap_exact = 2.0 / math.sqrt(Dz_quarter)

    def _Dz_matrix(w_val, N=200):
        ls0 = [2 * n + 1 for n in range(N)]
        ls1 = [2 * n + 2 for n in range(N)]
        H0 = np.zeros((N, N))
        H1 = np.zeros((N, N))
        for i, l in enumerate(ls0):
            H0[i, i] = _A_coeff(l, 0) / w_val + (0.0 if l == 1 else 1.0)
            if i > 0:
                H0[i, i - 1] = _B_coeff(l, 0) / w_val
            if i + 1 < N:
                H0[i, i + 1] = _C_coeff(l, 0) / w_val
        for i, l in enumerate(ls1):
            H1[i, i] = _A_coeff(l, 1) / w_val + 1.0
            if i > 0:
                H1[i, i - 1] = _B_coeff(l, 1) / w_val
            if i + 1 < N:
                H1[i, i + 1] = _C_coeff(l, 1) / w_val
        lam0 = 2.0 / w_val
        r0 = np.zeros(N)
        r0[0] = 1.0
        r0[1:] = linalg.solve(H0[1:, 1:] - lam0 * np.eye(N - 1), -H0[1:, 0])
        V = np.zeros((N, N))
        for i, l1 in enumerate(ls1):
            for j, l0 in enumerate(ls0):
                if l0 == l1 + 1:
                    V[i, j] = math.sqrt(2.0) * _D_coeff(l0, 0)
                elif l0 == l1 - 1:
                    V[i, j] = -math.sqrt(2.0) * _D_coeff(l1, 1)
        sol = linalg.solve(H1 - lam0 * np.eye(N), V @ r0)
        return float(V[:, 0] @ sol)

    dz_cont_2 = (1.0 - M_zz_exact(1.0, 2.0, 1e-3).real) / 1e-6
    dz_mat_2 = _Dz_matrix(2.0, N=200)
    assert abs(dz_cont_2 - dz_mat_2) < 1e-6

    def rom_sound_cut(v):
        k, s = v
        a = -1j * s * k
        L = (math.pi + 1j * math.log((1.0 + s) / (1.0 - s))) / (2.0 * k)
        M00 = L
        M0x = -1j * math.sqrt(3.0) * (1.0 - a * L) / k
        Mxx = 3.0 * a * (1.0 - a * L) / (k * k)
        d = (1.0 - M00) * (1.0 - Mxx) - M0x * M0x
        return [d.real, d.imag]

    kc_snd_inf, sc_snd_inf = optimize.root(rom_sound_cut, [4.53, 0.80], tol=1e-14).x
    kc_sh_inf = 0.75 * math.pi

    def ep0_eqs(v):
        z, k = v
        R = math.sqrt(z * z + 1.0)
        F = 1.0 - math.pi / (4.0 * k * R) - (2.0 * z / k) * (1.0 - z / R) + (math.pi / (2.0 * k * k)) * (1.0 - z / R)
        dF = (
            -(math.pi / (4.0 * k)) * (-z / R ** 3)
            - (2.0 / k) * ((1.0 - z / R) - z / R ** 3)
            + (math.pi / (2.0 * k * k)) * (-1.0 / R ** 3)
        )
        return [F, dF]

    z_ep0, k_ep0 = optimize.root(ep0_eqs, [6.0, 0.15], tol=1e-14).x
    lam_ep0_shift = 1.0 - k_ep0 * z_ep0

    print("    Exact closed-form & threshold constants:")
    print(f"      k_c^sound(inf)*tau_R            = {kc_snd_inf:.12f}  (omega_c/k_c = {sc_snd_inf:.12f})")
    print(f"      k_c^shear(inf)*tau_R = 3pi/4    = {kc_sh_inf:.12f}")
    print(f"      k_c^shear(0+)*tau_R             = 2.000000000000  (small-w slope = {slope_sh_small_w:.12f}, -{(1-2/kc_sh_inf)*100:.2f}% vs static)")
    print(f"      k_{{c,gap}}^(z)(w) threshold       : w_c^(z) = 1/4, I_2(7/4) = {I2_74:.12f}, D_z(1/4) = {Dz_quarter:.12f}")
    print(f"        C_z^gap = 2/sqrt(D_z(1/4))    = {Cz_gap_exact:.12f}  (k_{{c,gap}}^(z) ~ C_z^gap * sqrt(w - 1/4) as w -> 1/4+)")
    print(f"        Large-w slope: -5/pi          = -{slope_zgap_large_w:.10f}  (vs D_z(2) cont={dz_cont_2:.8f}, mat={dz_mat_2:.8f})")
    print(f"      k_{{c,cut}}^(z)(0+)*tau_R          = 1.000000000000  (small-w slope = {czp_exact:.12f}, -{(1-1/kc_sh_inf)*100:.2f}% vs static)")
    print(f"        Large-w slopes: shear -4/(3pi)= -{slope_sh_large_w:.10f}, z-cut -4/pi = -{slope_zcut_large_w:.10f}")
    print(f"      c_0'(1) + 3 c_1'(1)             = {denom_C:.12f}  (Catalan G = {CATALAN_G:.12f})")
    print(f"      C_sound = lim k_c^snd*sqrt(w)   = {C_sound_exact:.12f}  ((1-omega_c/k_c)/w -> {s_coeff_sound:.7f})")
    print(f"      k_EP(0+)*tau_R                  = {k_ep0:.12f}  (z_EP = {z_ep0:.12f}, lam_EP - 1/w = {lam_ep0_shift:.12f})")

    def find_kc_sound(w, guess):
        def eqs(v):
            k, s = v
            if k <= 0.5 or s <= 0.1 or s >= 0.999999:
                return [1e3, 1e3]
            Ms, _ = M_even_exact(1.0 + 1.0 / w + 1j * s * k, w, k)
            d = (1.0 - Ms[0, 0]) * (1.0 - Ms[1, 1]) - Ms[0, 1] * Ms[1, 0]
            return [d.real, d.imag]

        sol = optimize.root(eqs, guess, tol=1e-11)
        assert np.linalg.norm(eqs(sol.x)) < 1e-9
        return sol.x

    def find_k_EP(w):
        def min_det(k):
            lo = max(1e-4, 0.95 / w)
            hi = min(1.0 + 1.0 / w - 1e-3, 1.0 / w + 0.35 / w + 0.25)

            def obj(lam):
                M, _ = M_even_exact(lam, w, k, ny=44, nd_per_panel=18)
                return ((1.0 - M[0, 0]) * (1.0 - M[1, 1]) - M[0, 1] * M[1, 0]).real

            res = optimize.minimize_scalar(obj, bounds=(lo, hi), method="bounded", options={"xatol": 1e-8})
            return res.fun

        k_est = min(0.1475, 1.0 / (2.0 * math.sqrt(3.0) * w))
        return optimize.brentq(min_det, 0.2 * k_est, min(0.3, 2.5 * k_est), xtol=1e-8)

    w_table = [10.0, 5.0, 2.0, 1.0, 0.5, 0.3, 0.26, 0.25, 0.2, 0.1, 0.05, 0.02, 0.01]
    print("\n    Phase boundary table (tau_R = 1):")
    print("       w        k_EP(w)     k_{c,gap}^(z)  k_{c,cut}^(z)   k_c^shear(w)   k_c^sound(w)   omega_c/k_c   k_c^snd*sqrt(w)")
    snd_guess = [4.67, 0.82]
    w_prev = None
    kc_snd_001 = s_snd_001 = None
    kz_gap_1 = kz_cut_1 = None
    for w in w_table:
        k_ep = find_k_EP(w)
        k_zcut = optimize.brentq(lambda k: M_zz_at_cut(w, k) - 1.0, 0.9, 2.4, xtol=1e-13)
        k_sh = optimize.brentq(lambda k: M_yy_at_cut(w, k) - 1.0, 1.9, 2.4, xtol=1e-13)
        if w > 0.25:
            k_zgap = optimize.brentq(lambda k: M_zz_exact(1.0 + 7.0 / (4.0 * w), w, k).real - 1.0, 1e-6, k_zcut, xtol=1e-13)
            zgap_str = f"{k_zgap:12.8f}"
            assert k_zgap < k_zcut
        else:
            k_zgap = None
            zgap_str = "   --- (0)  "
        if w == 1.0:
            kz_gap_1, kz_cut_1 = k_zgap, k_zcut
        if w_prev is not None and w < 0.5:
            snd_guess = [snd_guess[0] * math.sqrt(w_prev / w), 1.0 - (1.0 - snd_guess[1]) * (w / w_prev)]
        k_snd, s_snd = find_kc_sound(w, snd_guess)
        snd_guess = [k_snd, s_snd]
        w_prev = w
        if w == 0.01:
            kc_snd_001, s_snd_001 = k_snd, s_snd
        print(
            f"    {w:6.2f}   {k_ep:11.8f}   {zgap_str}   {k_zcut:12.8f}   {k_sh:12.8f}   {k_snd:12.8f}   {s_snd:11.8f}   {k_snd*math.sqrt(w):12.8f}"
        )

    assert abs(kz_gap_1 - 1.32529792) < 1e-7 and abs(kz_cut_1 - 1.50666359) < 1e-7
    assert abs(M_zz_exact(2.75, 1.0, kz_gap_1).real - 1.0) < 1e-11
    assert abs(M_zz_exact(3.00, 1.0, kz_cut_1).real - 1.0) < 1e-11
    assert abs(kc_snd_001 * math.sqrt(0.01) - C_sound_exact) < 0.015
    assert abs((1.0 - s_snd_001) / 0.01 - s_coeff_sound) < 2e-3

    k_sh_0001 = optimize.brentq(lambda k: M_yy_at_cut(0.001, k) - 1.0, 1.99, 2.02, xtol=1e-13)
    k_zcut_0001 = optimize.brentq(lambda k: M_zz_at_cut(0.001, k) - 1.0, 0.99, 1.02, xtol=1e-13)
    k_zgap_thresh = optimize.brentq(lambda k: M_zz_exact(1.0 + 7.0 / (4.0 * 0.25001), 0.25001, k).real - 1.0, 1e-6, 0.1, xtol=1e-13)
    k_sh_500 = optimize.brentq(lambda k: M_yy_at_cut(500.0, k) - 1.0, 2.34, 2.36, xtol=1e-13)
    k_zcut_500 = optimize.brentq(lambda k: M_zz_at_cut(500.0, k) - 1.0, 2.34, 2.36, xtol=1e-13)
    k_zgap_500 = optimize.brentq(lambda k: M_zz_exact(1.0 + 7.0 / (4.0 * 500.0), 500.0, k).real - 1.0, 2.34, 2.36, xtol=1e-13)
    assert abs((k_sh_0001 - 2.0) / 0.001 - slope_sh_small_w) < 2e-4
    assert abs((k_zcut_0001 - 1.0) / 0.001 - czp_exact) < 5e-4
    assert abs(k_zgap_thresh / math.sqrt(1e-5) - Cz_gap_exact) < 2e-4
    assert abs((kc_sh_inf - k_sh_500) * 500.0 - slope_sh_large_w) < 1e-3
    assert abs((kc_sh_inf - k_zcut_500) * 500.0 - slope_zcut_large_w) < 2e-3
    assert abs((kc_sh_inf - k_zgap_500) * 500.0 - slope_zgap_large_w) < 2e-3
    print(
        f"    Asymptotic checks:\n"
        f"      w=0.001    : (k_c^sh-2)/w = {(k_sh_0001-2)/0.001:.8f}, (k_{{c,cut}}^(z)-1)/w = {(k_zcut_0001-1)/0.001:.8f}\n"
        f"      w=1/4+1e-5 : k_{{c,gap}}^(z)/sqrt(w-1/4) = {k_zgap_thresh/math.sqrt(1e-5):.8f} (exact {Cz_gap_exact:.8f})\n"
        f"      w=500.0    : (3pi/4-k_c^sh)*w = {(kc_sh_inf-k_sh_500)*500:.8f}, "
        f"(3pi/4-k_{{c,cut}}^(z))*w = {(kc_sh_inf-k_zcut_500)*500:.8f}, "
        f"(3pi/4-k_{{c,gap}}^(z))*w = {(kc_sh_inf-k_zgap_500)*500:.8f}"
    )

    # --------------------------------------------------------------------------
    # VERIFICATION 3: Exact Spectral-Gap Identity & Late-Time Moment Populations
    # --------------------------------------------------------------------------
    print("\n[3] Exact late-time (w -> inf) moment & sector populations and spectral-gap identity")

    def static_sound_eval(k):
        def eq(v):
            eps = v[0] + 1j * v[1]
            a = 1.0 - eps
            L = np.arctan(k / a) / k
            M00 = L
            M0x = -1j * math.sqrt(3.0) * (1.0 - a * L) / k
            Mxx = 3.0 * a * (1.0 - a * L) / (k * k)
            d = (1.0 - M00) * (1.0 - Mxx) - M0x * M0x
            return [d.real, d.imag]

        g = [min(0.95, 2.0 * k * k / 15.0), k / math.sqrt(3.0) if k < 1.0 else 0.78 * k]
        sol = optimize.root(eq, g, tol=1e-14)
        return sol.x[0] + 1j * sol.x[1]

    def exact_late_pops(k):
        eps = static_sound_eval(k)
        a = 1.0 - eps
        v = eps / (1j * k)
        c1 = math.sqrt(3.0) * v
        c2 = math.sqrt(5.0) * 0.5 * (3.0 * v * v - 1.0)
        ar, ai, vr, vi = a.real, a.imag, v.real, v.imag
        norm2, _ = integrate.quad(
            lambda mu: 0.5 * ((1.0 + 3.0 * vr * mu) ** 2 + (3.0 * vi * mu) ** 2) / (ar * ar + (ai + k * mu) ** 2),
            -1.0,
            1.0,
            epsabs=1e-13,
            epsrel=1e-13,
        )
        p_l1 = (1.0 + abs(c1) ** 2) / norm2
        p_l2 = (1.0 + abs(c1) ** 2 + abs(c2) ** 2) / norm2
        gap = 1.0 - eps.real
        assert abs(p_l1 - gap) < 1e-11
        A0 = 3.0 * v / (1j * k)
        B0 = 1.0 - a * A0

        def m_int(x):
            s = math.sqrt(1.0 - x * x)
            if k * s < 1e-12:
                f0, f1, f2 = A0 + B0 / a, 0.0j, 0.0j
            else:
                W = np.sqrt(a * a + (k * s) ** 2)
                zeta = (W - a) / (1j * k * s)
                if abs(zeta) > 1.0:
                    W = -W
                    zeta = (W - a) / (1j * k * s)
                f0 = A0 + B0 / W
                f1 = (B0 / W) * zeta
                f2 = (B0 / W) * (zeta * zeta)
            return abs(f0) ** 2 + 2.0 * abs(f1) ** 2, abs(f0) ** 2 + 2.0 * abs(f1) ** 2 + 2.0 * abs(f2) ** 2

        m1, _ = integrate.quad(lambda x: m_int(x)[0], 0.0, 1.0, epsabs=1e-12, epsrel=1e-12)
        m2, _ = integrate.quad(lambda x: m_int(x)[1], 0.0, 1.0, epsabs=1e-12, epsrel=1e-12)
        return eps, p_l1, p_l2, m1 / norm2, m2 / norm2

    print("      k      Re(eps)    ||l<=1||^2   1-Re(eps)    ||l<=2||^2   r_{|m|<=1}   r_{|m|<=2}")
    for k in [0.1, 0.5, 1.0, 2.0, 3.0, 4.0, 4.5, 4.53]:
        eps, pl1, pl2, rm1, rm2 = exact_late_pops(k)
        print(f"    {k:5.2f}   {eps.real:9.6f}   {pl1:9.6f}   {1-eps.real:9.6f}   {pl2:9.6f}   {rm1:9.6f}   {rm2:9.6f}")

    _, pl1_s, _, rm1_s, _ = exact_late_pops(0.01)
    _, _, pl2_s, _, rm2_s = exact_late_pops(0.02)
    assert abs((1.0 - pl1_s) / (0.01 ** 2) - 2.0 / 15.0) < 1e-4
    assert abs((1.0 - rm1_s) / (0.01 ** 2) - 1.0 / 10.0) < 1e-4
    assert abs((1.0 - pl2_s) / (0.02 ** 4) - 6.0 / 175.0) < 5e-5
    assert abs((1.0 - rm2_s) / (0.02 ** 4) - 3.0 / 140.0) < 5e-5
    print(
        f"    Small-k coefficients: l<=1 -> {(1-pl1_s)/1e-4:.6f} (2/15={2/15:.6f}), "
        f"|m|<=1 -> {(1-rm1_s)/1e-4:.6f} (1/10=0.100000), "
        f"l<=2 -> {(1-pl2_s)/(0.02**4):.6f} (6/175={6/175:.6f}), "
        f"|m|<=2 -> {(1-rm2_s)/(0.02**4):.6f} (3/140={3/140:.6f})"
    )

    # --------------------------------------------------------------------------
    # VERIFICATION 4: Exact Continuum Volterra & Analytical tau_D(k, m) Theorem
    # --------------------------------------------------------------------------
    print("\n[4] Exact continuum Volterra solution & analytical tau_D(k, m) theorem")
    tau_grid = np.concatenate([np.geomspace(0.001, 1.0, 120, endpoint=False), np.linspace(1.0, 35.0, 450)])

    E_k0, Jx_k0, Jy_k0 = solve_volterra(0.0, tau_grid, (1.0, 1.0, 1.0, {}, {}))
    assert abs(Jy_k0[-1].real - 1.0) < 1e-13 and abs(Jx_k0[-1].real - 1.0) < 1e-13
    E_inf_k0 = E_k0[-1].real * (tau_grid[-1] ** (1.0 / 3.0)) / (1.0 - 16.0 / (45.0 * tau_grid[-1]))
    print(f"    k=0 conservation at tau=35: Jy={Jy_k0[-1].real:.15f}, Jx={Jx_k0[-1].real:.15f}, E_inf/E_0={E_inf_k0:.8f}")

    E_pf, Jx_pf, _ = solve_volterra(1e-4, tau_grid, (1.0, 0.0, 0.0, {}, {}))
    jx_exact_id = -0.5j * 1e-4 * (tau_grid[-1] * E_pf[-1] - tau_grid[0] * 1.0)
    pf_rel_err = abs(Jx_pf[-1] - jx_exact_id) / abs(jx_exact_id)
    assert pf_rel_err < 1e-5
    print(f"    Exact conformal pre-flow identity at tau=35, k=1e-4: rel_err = {pf_rel_err:.2e}")

    def exact_R0(lp, m):
        n_lp = math.sqrt(math.factorial(lp + m) / ((2 * lp + 1) * math.factorial(lp - m)))
        n_m = math.sqrt(math.factorial(2 * m) / (2 * m + 1))
        return (lpmv(m, lp, 0.0) / n_lp) / (lpmv(m, m, 0.0) / n_m)

    r42 = exact_R0(4, 2)
    assert abs(r42 + math.sqrt(3.0) / 2.0) < 1e-14
    print(
        f"    Exact k=0 attractor ratios: L42/L22={r42:.8f} (-sqrt(3)/2), "
        f"L62/L22={exact_R0(6,2):.8f}, L73/L33={exact_R0(7,3):.8f}, L84/L44={exact_R0(8,4):.8f}"
    )

    def a_lm(l, m):
        return math.sqrt((l - m) * (l + m) / ((2 * l + 1) * (2 * l - 1)))

    def find_tau_D_volterra(m, k, F0, channel, attr_exact):
        E, Jx, Jy = solve_volterra(k, tau_grid, F0)
        idxs = np.where(tau_grid > 0.5)[0]
        target = 0.5 * attr_exact
        prev_r = None
        r_prev_f = None
        for jj in range(0, len(idxs), 5):
            ii = idxs[jj]
            uf_n, uc_n = eval_L_lm_volterra(m + 4, m, ii, k, tau_grid, E, Jx, Jy, F0, channel)
            uf_d, uc_d = eval_L_lm_volterra(m, m, ii, k, tau_grid, E, Jx, Jy, F0, channel)
            rat = ((uf_n + uc_n) / (uf_d + uc_d)).real
            if prev_r is not None and rat <= target:
                for kk in range(idxs[jj - 5], ii + 1):
                    uf_n, uc_n = eval_L_lm_volterra(m + 4, m, kk, k, tau_grid, E, Jx, Jy, F0, channel)
                    uf_d, uc_d = eval_L_lm_volterra(m, m, kk, k, tau_grid, E, Jx, Jy, F0, channel)
                    r_cur = ((uf_n + uc_n) / (uf_d + uc_d)).real
                    if r_cur <= target:
                        return tau_grid[kk - 1] + (tau_grid[kk] - tau_grid[kk - 1]) * (r_prev_f - target) / (r_prev_f - r_cur)
                    r_prev_f = r_cur
            prev_r = rat
            r_prev_f = rat
        raise RuntimeError(f"Crossing not found for m={m}, k={k}")

    Am_sin = {2: (-1j) ** 1, 3: (-1j) ** 2, 4: (-1j) ** 3}
    F0_c1 = (0.0, 0.0, 1.0, {}, Am_sin)
    print("\n    Class 1 (nonzero initial transverse momentum, Jy0 = 1; slope = m - 1):")
    print("      m     k      tau_D(Volterra)  tau_D(lead)  tau_D(sublead)   err(lead)   err(sublead)")
    for m in [2, 3, 4]:
        n_mm = math.sqrt(math.factorial(2 * m) / (2 * m + 1))
        P_mm_0 = lpmv(m, m, 0.0) / n_mm
        I_free, _ = integrate.quad(lambda x: (1.0 - x * x) ** ((m + 1) / 2.0), 0.0, 1.0)
        I_coll, _ = integrate.quad(lambda x: (lpmv(m, m, x) / n_mm) * ((1.0 - x * x) ** (m / 2.0)), 0.0, 1.0)
        R_m = (1.5 / (2.0 ** (m - 1))) * (I_coll / (P_mm_0 * I_free)) * math.exp(-0.001)
        attr_exact = (lpmv(m, m + 4, 0.0) / math.sqrt(math.factorial(2 * m + 4) / ((2 * m + 9) * 24))) / P_mm_0
        c1_v = 3.0 * m * (m - 1.0) / (2.0 * (2 * m + 3.0))
        alpha_m2 = (
            m * (m + 1.0) * ((m * m + 21.0 * m + 118.0) / 8.0)
            * a_lm(m + 4, m) * a_lm(m + 3, m) * a_lm(m + 2, m) * a_lm(m + 1, m)
        )
        for k in [1e-4, 1e-3, 1e-2]:
            t_ex = find_tau_D_volterra(m, k, F0_c1, "shear", attr_exact)
            t_lead = (m - 1) * math.log(1.0 / k) - math.log(R_m)
            t_sub = t_lead
            for _ in range(25):
                arg_n = max(0.05, 1.0 - 2.0 * (alpha_m2 / attr_exact) / (t_sub * t_sub))
                t_sub = ((m - 1) * math.log(1.0 / k) - math.log(R_m) - math.log(1.0 + c1_v / t_sub) - math.log(arg_n)) / (1.0 - k * k / 5.0)
            if k == 1e-4:
                assert abs(t_ex - t_sub) < 0.04
            print(f"      {m}   {k:6.4f}     {t_ex:10.5f}     {t_lead:9.5f}     {t_sub:10.5f}     {t_ex-t_lead:+8.5f}    {t_ex-t_sub:+8.5f}")

    print("\n    Class 2 (zero initial transverse flow, E0 = 1, Jx0 = Jy0 = 0; slope = m with -(2/3)ln(tau_D)):")
    print("      m     k      tau_D(Volterra)  tau_D(asymp)  tau_D(sublead)   err(asymp)  err(sublead)")
    for m in [2, 3]:
        F0_c2 = (1.0, 0.0, 0.0, {m: (-1j) ** m}, {})
        n_mm = math.sqrt(math.factorial(2 * m) / (2 * m + 1))
        P_mm_0 = lpmv(m, m, 0.0) / n_mm
        I_free, _ = integrate.quad(lambda x: (1.0 - x * x) ** ((m + 1) / 2.0), 0.0, 1.0)
        I_coll, _ = integrate.quad(lambda x: (lpmv(m, m, x) / n_mm) * ((1.0 - x * x) ** (m / 2.0)), 0.0, 1.0)
        R_m_E = (1.5 / (2.0 ** m)) * (I_coll / (P_mm_0 * I_free)) * E_inf_k0 * math.exp(-0.001)
        attr_exact = (lpmv(m, m + 4, 0.0) / math.sqrt(math.factorial(2 * m + 4) / ((2 * m + 9) * 24))) / P_mm_0
        c1_v = 3.0 * m * (m - 1.0) / (2.0 * (2 * m + 3.0))
        c1_E = c1_v - (2.0 / 3.0) * (m - 1.0) - 16.0 / 45.0
        alpha_m2 = (
            m * (m + 1.0) * ((m * m + 21.0 * m + 118.0) / 8.0)
            * a_lm(m + 4, m) * a_lm(m + 3, m) * a_lm(m + 2, m) * a_lm(m + 1, m)
        )
        for k in [1e-4, 1e-3, 1e-2]:
            t_ex = find_tau_D_volterra(m, k, F0_c2, "sound", attr_exact)
            t_asy = m * math.log(1.0 / k) - math.log(R_m_E)
            for _ in range(25):
                t_asy = m * math.log(1.0 / k) - (2.0 / 3.0) * math.log(t_asy) - math.log(R_m_E)
            t_sub = t_asy
            for _ in range(25):
                arg_n = max(0.05, 1.0 - 2.0 * (alpha_m2 / attr_exact) / (t_sub * t_sub))
                t_sub = (
                    m * math.log(1.0 / k)
                    - (2.0 / 3.0) * math.log(t_sub)
                    - math.log(R_m_E)
                    - math.log(1.0 + c1_E / t_sub)
                    - math.log(arg_n)
                ) / (1.0 - 2.0 * k * k / 15.0)
            if m == 3 and k == 1e-4:
                assert abs(t_ex - t_sub) < 0.015
            print(f"      {m}   {k:6.4f}     {t_ex:10.5f}     {t_asy:9.5f}     {t_sub:10.5f}     {t_ex-t_asy:+8.5f}    {t_ex-t_sub:+8.5f}")

    # --------------------------------------------------------------------------
    # VERIFICATION 5: Non-Adiabaticity at w <= 1, Time-Dependent Volterra Shear
    #                 Evolution, Self-Consistent Conformal RTA Bjorken Background,
    #                 & Late-Time (w = 4pi/5) Instantaneous Phase Boundaries
    # --------------------------------------------------------------------------
    print("\n[5] Non-adiabaticity at w <= 1, time-dependent shear Volterra, & conformal RTA background")

    # 5a. Constant tau_R = 1, k*tau_R = 1: actual Volterra decay rate vs instantaneous eigenvalue
    def exact_lam_shear_shift(w_val, k_val):
        lam = optimize.brentq(
            lambda lm: M_even_exact(lm, w_val, k_val, ny=48, nd_per_panel=20)[1].real - 1.0,
            1.0 / w_val + 1e-7,
            1.0 + 1.0 / w_val - 1e-7,
            xtol=1e-10,
        )
        return lam - 1.0 / w_val

    tau_c = np.linspace(0.0, 12.0, 2401)
    # Verify exact k=0 conservation of solve_shear_volterra_squeezed
    Jy_c_k0 = solve_shear_volterra_squeezed(tau_c[:201], tau_c[:201], 0.0)
    assert np.max(np.abs(Jy_c_k0 - 1.0)) < 1e-13

    Jy_c_k1 = solve_shear_volterra_squeezed(tau_c, tau_c, 1.0)
    print("    5a. Constant tau_R = 1, k*tau_R = 1 (squeezed initial state): actual vs instantaneous rate:")
    print("         w       actual -dln(Jy)/dtau   free-stream k^2*tau/4   inst (lam_sh-1/w)   ratio actual/inst   Delta*tau")
    for w_chk in [0.05, 0.10, 0.25, 0.50, 1.00, 2.00, 4.00, 10.00]:
        ii = int(round(w_chk / (tau_c[1] - tau_c[0])))
        rate_act = -(math.log(Jy_c_k1[ii + 1]) - math.log(Jy_c_k1[ii - 1])) / (tau_c[ii + 1] - tau_c[ii - 1])
        lam_shift = exact_lam_shear_shift(w_chk, 1.0)
        gap_tau = (1.0 - lam_shift) * w_chk
        assert gap_tau <= w_chk + 1e-12
        if w_chk == 0.05:
            assert abs(rate_act / (0.25 * w_chk) - 1.0) < 0.03
        if w_chk == 1.00:
            assert 0.65 < rate_act / lam_shift < 0.70
        if w_chk == 10.00:
            assert abs(rate_act / lam_shift - 1.0) < 0.01
        print(
            f"       {w_chk:5.2f}         {rate_act:10.6f}            {0.25*w_chk:10.6f}          {lam_shift:10.6f}           {rate_act/lam_shift:7.4f}        {gap_tau:7.4f}"
        )

    # 5b. Power-law tau_R(tau) = tau_* (tau/tau_*)^{1/3}: K = 1.82369103 up to w = 1.41977538
    K_bench = 1.82369103
    w_bench = optimize.brentq(lambda ww: M_yy_at_cut(ww, K_bench * math.sqrt(ww)) - 1.0, 1.0, 2.0, xtol=1e-12)
    tau_bench_pl = w_bench ** 1.5
    assert abs(w_bench - 1.41977538) < 1e-6

    u_pl_400 = np.linspace(0.0, 1.5 * w_bench, 401)
    u_pl_800 = np.linspace(0.0, 1.5 * w_bench, 801)
    Jy_pl_400 = solve_shear_volterra_squeezed(((2.0 / 3.0) * u_pl_400) ** 1.5, u_pl_400, K_bench)
    Jy_pl_800 = solve_shear_volterra_squeezed(((2.0 / 3.0) * u_pl_800) ** 1.5, u_pl_800, K_bench)
    assert abs(Jy_pl_800[-1] - Jy_pl_400[-1]) < 2e-6
    efolds_pl_exact = -math.log(Jy_pl_800[-1])

    # Independent high-order spherical-harmonic (lmax=36) moment-ODE cross-check of K_yy(tau, tau'; k)
    # on a smooth pure (l=1, m=1) initial state F_0 = (3/tau_0) sqrt(1-x^2) sin(phi) from tau_0 = 0.1
    _, (Hfsh_36, Hgsh_36, Csh_36), _, _ = build_decoupled_matrices(36)
    st_36 = [(l, m) for l in range(37) for m in range(1, l + 1) if (l + m) % 2 == 0]
    ph_36 = np.array([1j ** m for (l, m) in st_36])
    Hg_36_r = (np.conj(ph_36)[:, None] * (1j * Hgsh_36) * ph_36[None, :]).real
    Hf_36_sp = sparse.csc_matrix(Hfsh_36 - np.eye(len(st_36)))
    Hg_36_sp = sparse.csc_matrix(Hg_36_r)
    C_36_sp = sparse.csc_matrix(Csh_36)
    y0_sm = np.zeros(len(st_36))
    y0_sm[0] = math.sqrt(3.0)
    tau0_sm = 0.1
    sol_sm = integrate.solve_ivp(
        lambda s, y: -(Hf_36_sp.dot(y) + math.exp(s) * K_bench * Hg_36_sp.dot(y) + (math.exp(s) ** (2.0 / 3.0)) * C_36_sp.dot(y)),
        (math.log(tau0_sm), math.log(tau_bench_pl)),
        y0_sm,
        method="BDF",
        jac=lambda s, y: -(Hf_36_sp + math.exp(s) * K_bench * Hg_36_sp + (math.exp(s) ** (2.0 / 3.0)) * C_36_sp),
        rtol=1e-11,
        atol=1e-13,
    )
    Jy_sm_ode = float(sol_sm.y[0, -1] / math.sqrt(3.0))
    u0_sm, u1_sm = 1.5 * (tau0_sm ** (2.0 / 3.0)), 1.5 * (tau_bench_pl ** (2.0 / 3.0))
    ug_sm = np.linspace(u0_sm, u1_sm, 801)
    tg_sm = ((2.0 / 3.0) * ug_sm) ** 1.5
    Jy_sm_vol = np.zeros(len(ug_sm))
    Jy_sm_vol[0] = 1.0
    for ii_sm in range(1, len(ug_sm)):
        jf_sm = math.exp(-(ug_sm[ii_sm] - u0_sm)) * float(_K_yy(tg_sm[ii_sm], np.array([tau0_sm]), K_bench)[0])
        wt_sm = _exp_trap_weights(ug_sm[ii_sm], ug_sm[: ii_sm + 1])
        kv_sm = _K_yy(tg_sm[ii_sm], tg_sm[: ii_sm + 1], K_bench)
        Jy_sm_vol[ii_sm] = (jf_sm + np.sum(wt_sm[:-1] * kv_sm[:-1] * Jy_sm_vol[:ii_sm])) / (1.0 - wt_sm[-1])
    ode_vol_err = abs(Jy_sm_vol[-1] - Jy_sm_ode)
    assert ode_vol_err < 1e-6, f"Shear kernel ODE vs Volterra mismatch: {ode_vol_err}"

    # Frozen-time eigenvalue integral int_0^{tau_bench} (lam_shear - 1/tau) dtau
    xi_g, wt_g = np.polynomial.legendre.leggauss(20)
    ws_g = 0.5 * w_bench * (xi_g + 1.0)
    wts_g = 0.5 * w_bench * wt_g
    I_eig_pl = 1.5 * sum(wi * exact_lam_shear_shift(w_i, K_bench * math.sqrt(w_i)) for w_i, wi in zip(ws_g, wts_g))
    assert abs(efolds_pl_exact - 0.697078) < 1e-4
    assert abs(I_eig_pl - 1.129663) < 1e-4
    print(
        f"\n    5b. Benchmark breakdown of frozen-time eigenvalue integral (tau_R ~ tau^(1/3), K={K_bench:.8f}, w={w_bench:.8f}, tau/tau_*={tau_bench_pl:.8f}):\n"
        f"        Exact continuum Volterra (squeezed IC): Jy = {Jy_pl_800[-1]:.8f} -> -ln(Jy) = {efolds_pl_exact:.6f} e-folds (N=400 vs 800 diff = {abs(Jy_pl_800[-1]-Jy_pl_400[-1]):.2e})\n"
        f"        Frozen-time eigenvalue integral       : int_0^tau (lam_sh - 1/tau') dtau' = {I_eig_pl:.6f} e-folds (+{(I_eig_pl/efolds_pl_exact - 1.0)*100:.2f}% overestimate!)\n"
        f"        Kernel cross-check vs lmax=36 ODE (smooth l=1,m=1 IC, tau0=0.1): Jy_Vol = {Jy_sm_vol[-1]:.8f}, Jy_ODE = {Jy_sm_ode:.8f} (diff = {ode_vol_err:.2e})"
    )

    # 5c. Exact self-consistent conformal RTA Bjorken attractor (tau_R = 5(eta/s)/T(tau), T ~ e^{1/4})
    tau_rta, w_rta, wid_rta, Tr_rta, u_rta, E_inf_rta, b1_rta, A_fs_rta, C_inf_rta = solve_conformal_rta_attractor()
    assert abs(b1_rta - (-8.0 / 15.0)) < 5e-5, f"Conformal RTA b1 mismatch: {b1_rta}"
    assert abs(A_fs_rta - 0.933545) < 5e-5 and abs(C_inf_rta - 0.874128) < 5e-5
    cs_tau_w = CubicSpline(w_rta, tau_rta)
    cs_wid_w = CubicSpline(w_rta, wid_rta)
    cs_Tr_w = CubicSpline(w_rta, Tr_rta)
    cs_u_w = CubicSpline(w_rta, u_rta)
    w_at_wt01 = 0.1 * (4.0 * math.pi / 5.0)
    C_eff_wt01 = (0.1 ** (4.0 / 9.0)) / (float(cs_Tr_w(w_at_wt01)) ** 4)
    print(
        f"\n    5c. Exact self-consistent conformal RTA Bjorken attractor (zero moment truncation):\n"
        f"        E_inf = {E_inf_rta:.8f}, late-time b_1 = {b1_rta:.7f} (exact -8/15 = {-8.0/15.0:.7f})\n"
        f"        Early-time T/T_id ~ A_fs * w^(1/9) with A_fs = E_inf^(-1/4) = {A_fs_rta:.8f}, C_inf = {C_inf_rta:.8f} (wtilde^(4/9)/E at wtilde=0.1: {C_eff_wt01:.6f})"
    )
    print("          w          tau/tau_*    w_id=(tau/tau_*)^(2/3)   T/T_id=tau_R^id/tau_R   u=int dtau/tau_R")
    w_hyd = 4.0 * math.pi / 5.0
    for wt in [0.001, 0.01, 0.1, 0.5, 1.0, w_bench, w_hyd, 10.0]:
        t_val = float(cs_tau_w(wt))
        wid_val = float(cs_wid_w(wt))
        tr_val = float(cs_Tr_w(wt))
        u_val = float(cs_u_w(wt))
        print(f"       {wt:9.6f}   {t_val:10.6f}        {wid_val:10.6f}              {tr_val:10.6f}          {u_val:10.6f}")

    # Shear Volterra evolution on exact self-consistent RTA background at K = K_bench
    idx_m = int(np.searchsorted(w_rta, 3.0)) + 2
    cs_tau_rta = CubicSpline(u_rta[:idx_m], tau_rta[:idx_m])
    cs_w_rta = CubicSpline(u_rta[:idx_m], w_rta[:idx_m])
    u_at_wb_rta = optimize.brentq(lambda uu: float(cs_w_rta(uu)) - w_bench, 0.01, u_rta[idx_m - 1])
    u_at_tb_rta = optimize.brentq(lambda uu: float(cs_tau_rta(uu)) - tau_bench_pl, 0.01, u_rta[idx_m - 1])

    ug_rta_w = np.linspace(u_rta[0], u_at_wb_rta, 801)
    Jy_rta_w = solve_shear_volterra_squeezed(cs_tau_rta(ug_rta_w), ug_rta_w, K_bench)
    efolds_rta_w = -math.log(Jy_rta_w[-1])
    tau_rta_wb = float(cs_tau_rta(u_at_wb_rta))

    ug_rta_t = np.linspace(u_rta[0], u_at_tb_rta, 801)
    Jy_rta_t = solve_shear_volterra_squeezed(cs_tau_rta(ug_rta_t), ug_rta_t, K_bench)
    efolds_rta_t = -math.log(Jy_rta_t[-1])
    w_rta_tb = float(cs_w_rta(u_at_tb_rta))
    assert abs(efolds_rta_w - 0.93928) < 5e-4 and abs(efolds_rta_t - 0.75585) < 5e-4
    print(
        f"        Linear shear Volterra on self-consistent RTA background (K={K_bench:.8f}):\n"
        f"          up to same w = {w_bench:.6f} (tau/tau_* = {tau_rta_wb:.6f}, u = {u_at_wb_rta:.6f}): Jy = {Jy_rta_w[-1]:.8f} -> -ln(Jy) = {efolds_rta_w:.6f} e-folds\n"
        f"          up to same tau/tau_* = {tau_bench_pl:.6f} (w = {w_rta_tb:.6f}, u = {u_at_tb_rta:.6f}): Jy = {Jy_rta_t[-1]:.8f} -> -ln(Jy) = {efolds_rta_t:.6f} e-folds"
    )

    # 5d. Late-time (w > 1) instantaneous phase boundaries at KoMPoST w_hyd = 4pi/5 = 2.513274
    kc_sh_whyd = optimize.brentq(lambda k: M_yy_at_cut(w_hyd, k) - 1.0, 2.0, 2.4, xtol=1e-12)
    kc_snd_whyd, _ = find_kc_sound(w_hyd, [5.15, 0.87])
    kc_zgap_whyd = optimize.brentq(lambda k: M_zz_exact(1.0 + 7.0 / (4.0 * w_hyd), w_hyd, k).real - 1.0, 1.0, 2.4, xtol=1e-12)
    kc_zcut_whyd = optimize.brentq(lambda k: M_zz_at_cut(w_hyd, k) - 1.0, 1.0, 2.4, xtol=1e-12)
    Tr_whyd = float(cs_Tr_w(w_hyd))
    print(
        f"\n    5d. Instantaneous spectral boundaries of H(tau) at KoMPoST w_hyd = 4pi/5 = {w_hyd:.6f} (T/T_id = {Tr_whyd:.6f}):\n"
        f"        k_c^shear*tau_R = {kc_sh_whyd:.8f} (-{(1-kc_sh_whyd/kc_sh_inf)*100:.2f}%), "
        f"k_c^sound*tau_R = {kc_snd_whyd:.8f} (+{(kc_snd_whyd/kc_snd_inf-1)*100:.2f}%),\n"
        f"        k_{{c,gap}}^(z)*tau_R = {kc_zgap_whyd:.8f} (-{(1-kc_zgap_whyd/kc_sh_inf)*100:.2f}%), "
        f"k_{{c,cut}}^(z)*tau_R = {kc_zcut_whyd:.8f} (-{(1-kc_zcut_whyd/kc_sh_inf)*100:.2f}%)"
    )

    elapsed = time.perf_counter() - t_start
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
