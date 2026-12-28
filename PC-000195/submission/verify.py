#!/usr/bin/env python3
"""
Verification script for PC-000195:
Exact Continuum Spectral Theory, Phase Diagram, Moment Populations,
Attractor Deviation Time, and Conformal Hydrodynamic Windows for
Boost-Invariant RTA Kinetic Theory with Transverse Spatial Gradients
(extending Sharell, Brewer, and Ke, arXiv:2609.20705).

Dependencies: Python 3 standard library, numpy, scipy only. No network calls.
Exits with status 0 iff all analytical identities, limiting cases, matrix
cross-checks, and numerical assertions pass.
"""

import math
import time
import numpy as np
from scipy import integrate, linalg, optimize
from scipy.special import j0, j1, jv, lpmv

# High-precision Catalan's constant G = sum_{n=0}^inf (-1)^n / (2n+1)^2
CATALAN_G = 0.91596559417721901505460351493238411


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


def build_decoupled_matrices(lmax):
    """Build exact even-x (sound, shear) and odd-x (longitudinal shear) blocks of 2609.20705 Eqs. (2.10)-(2.11)."""
    # Even-x parity: (l + m) even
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

    # Orthogonal phi-reflection basis (sound: phi-even, shear: phi-odd)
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

    # Odd-x parity, phi-even (contains T^{0z} = L_{10}/sqrt(3))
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


# ==============================================================================
# SECTION 2: EXACT CONTINUUM SECULAR MATRICES M_sound, M_yy, M_zz
# ==============================================================================
def M_even_exact(lam, w, k, ny=None, nd_per_panel=24):
    """
    Exact continuum secular matrices M_sound (2x2) and M_yy (scalar) for tau/tau_R = w,
    k*tau_R = k, eigenvalue lam*tau_R = lam, valid for Re(sigma) <= 1 (Re(lam) <= 1 + 1/w).
    Uses analytic asymptotic subtraction M = M^asymp + M^rem, quadratic node clustering
    near y = 1 (y = cos((pi/2) u^2)), cancellation-free 1 - q^2 y^2 evaluation, and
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

    pow_0 = np.exp((3.0 - sigma) * np.log(omy2))
    c0 = 2.0 * np.sum(wy * pow_0 / (opy2 ** 3))
    c1 = 2.0 * np.sum(wy * pow_0 * omy2 / (opy2 ** 4))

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
    graded = [0.0, d_split * 1e-4, d_split * 1e-3, d_split * 1e-2, d_split * 0.1, d_split]
    n_unif = max(8, int(math.ceil((d_max - d_split) / h_max)))
    edges = np.concatenate([graded[:-1], np.linspace(d_split, d_max, n_unif + 1)])

    xi_d, w_d = np.polynomial.legendre.leggauss(nd_per_panel)
    d = np.concatenate([0.5 * (b - a) * xi_d + 0.5 * (a + b) for a, b in zip(edges[:-1], edges[1:])])
    wd = np.concatenate([0.5 * (b - a) * w_d for a, b in zip(edges[:-1], edges[1:])])

    q2 = np.exp(-2.0 * d)
    om_q2 = -np.expm1(-2.0 * d)
    base_y = 2.0 * wy * pow_0 / (opy2 ** 3)
    tanh_UP = omy2 / opy2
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
        q_fac = (op ** 2) * np.exp(-(3.0 - sigma) * np.log(om))
        W_mat = base_y[:, None] * q_fac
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


def M_zz_exact(lam, w, k, ny=72, nd_per_panel=28):
    """Exact continuum secular function M_zz for longitudinal shear (odd-x parity, T^{0z})."""
    sigma = w * (lam - 1.0)
    kappa = k * w
    xi_y, w_y = np.polynomial.legendre.leggauss(ny)
    y = 0.5 * (xi_y + 1.0)
    wy = 0.5 * w_y
    y2 = y * y
    omy2 = 1.0 - y2
    opy2 = 1.0 + y2
    pow_0 = np.exp((3.0 - sigma) * np.log(omy2))
    cz = 24.0 * np.sum(wy * y2 * pow_0 / (opy2 ** 4))

    if k == 0.0:
        Mzz_a = w * cz / (2.0 - sigma)
    else:
        z = (2.0 - sigma) / kappa
        Mzz_a = (cz / k) / np.sqrt(z * z + 1.0)

    d_max = min(20.0, 36.0 / max(1.0, 4.0 - sigma.real))
    h_max = min(0.9, 10.0 / max(1.0, kappa))
    n_pan = max(12, int(math.ceil(d_max / h_max)))
    edges = np.linspace(0.0, d_max, n_pan + 1)
    xi_d, w_d = np.polynomial.legendre.leggauss(nd_per_panel)
    d = np.concatenate([0.5 * (b - a) * xi_d + 0.5 * (a + b) for a, b in zip(edges[:-1], edges[1:])])
    wd = np.concatenate([0.5 * (b - a) * w_d for a, b in zip(edges[:-1], edges[1:])])

    q2 = np.exp(-2.0 * d)
    base_y = 24.0 * wy * y2 * pow_0 / (opy2 ** 4)
    chunk = 256
    Mzz_r = 0.0j
    for s0 in range(0, len(d), chunk):
        ds = d[s0 : s0 + chunk]
        wds = wd[s0 : s0 + chunk]
        q2s = q2[s0 : s0 + chunk]
        q2y2 = y2[:, None] * q2s[None, :]
        om = 1.0 - q2y2
        op = 1.0 + q2y2
        gz_rem = np.sum(base_y[:, None] * op * np.exp(-(3.0 - sigma) * np.log(om)), axis=0) - cz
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


def M_yy_at_cut(w, k):
    """Fast 1D exact evaluation of M_yy(1 + 1/w; w, k) via closed-form F_sh(eps)."""
    kappa = k * w
    emax = 14.0
    n_pan = max(14, int(math.ceil(emax * max(1.0, kappa) / 10.0)))
    edges = np.linspace(0.0, emax, n_pan + 1)
    xi, wt = np.polynomial.legendre.leggauss(24)
    eps = np.concatenate([0.5 * (b - a) * xi + 0.5 * (a + b) for a, b in zip(edges[:-1], edges[1:])])
    we = np.concatenate([0.5 * (b - a) * wt for a, b in zip(edges[:-1], edges[1:])])
    A = kappa * eps
    J1A = np.where(A < 1e-8, 0.5 - A * A / 16.0, j1(A) / np.where(A < 1e-8, 1.0, A))
    return 2.0 / k + 3.0 * w * np.sum(we * J1A * (F_sh_closed(eps) - 2.0 / 3.0))


def M_zz_at_cut(w, k):
    """Fast 1D exact evaluation of M_zz(1 + 2/w; w, k) via closed-form F_z(eps)."""
    kappa = k * w
    emax = 14.0
    n_pan = max(14, int(math.ceil(emax * max(1.0, kappa) / 10.0)))
    edges = np.linspace(0.0, emax, n_pan + 1)
    xi, wt = np.polynomial.legendre.leggauss(24)
    eps = np.concatenate([0.5 * (b - a) * xi + 0.5 * (a + b) for a, b in zip(edges[:-1], edges[1:])])
    we = np.concatenate([0.5 * (b - a) * wt for a, b in zip(edges[:-1], edges[1:])])
    return 1.0 / k + 3.0 * w * np.sum(we * j0(kappa * eps) * (F_z_closed(eps) - 1.0 / 3.0))


# ==============================================================================
# SECTION 3: EXACT CONTINUUM VOLTERRA SOLVER (EXPONENTIAL PRODUCT-TRAPEZOIDAL)
# ==============================================================================
_NX = 32
_XI_V, _WX_V = np.polynomial.legendre.leggauss(_NX)
_XP = 0.5 * (_XI_V + 1.0)
_WXP = 0.5 * _WX_V
_XP2 = _XP * _XP
_SQ = np.sqrt(1.0 - _XP2)


def _exp_trap_weights(tau, tp):
    M = len(tp)
    W = np.zeros(M)
    h = np.diff(tp)
    emh = np.exp(-h)
    phi1 = np.where(h < 1e-5, 1.0 - 0.5 * h + h * h / 6.0 - h ** 3 / 24.0, (1.0 - emh) / h)
    scale = np.exp(-(tau - tp[1:]))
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


def solve_volterra(k, tau_grid, F0_modes):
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
    # VERIFICATION 1: Exact continuum secular equations vs truncated 2609.20705 matrices
    # --------------------------------------------------------------------------
    print("\n[1] Exact continuum secular reduction vs 2609.20705 matrix (l_max = 26)")
    (Hfs, Hgs, Cs), (Hfsh, Hgsh, Csh), (Hfz, Hgz, Cz), cross_err = build_decoupled_matrices(26)
    print(f"    Sound/shear exact decoupling max cross entry: {cross_err:.2e}")

    for w_t, k_t in [(2.0, 1.0), (5.0, 2.0)]:
        ev_s = linalg.eigvals(Hfs / w_t + 1j * k_t * Hgs + Cs)
        lam_s = ev_s[np.argmin(ev_s.real)]
        if lam_s.imag < 0:
            lam_s = np.conj(lam_s)
        Ms, _ = M_even_exact(lam_s, w_t, k_t)
        det_s = abs((1.0 - Ms[0, 0]) * (1.0 - Ms[1, 1]) - Ms[0, 1] * Ms[1, 0])
        assert det_s < 1e-5, f"Sound secular mismatch: {det_s}"
        print(f"    w={w_t:3.1f}, k={k_t:3.1f} sound  matrix lam = {lam_s.real:.8f} + {lam_s.imag:.8f}j | |det(I-Ms)| = {det_s:.2e}")

    ev_sh = linalg.eigvals(Hfsh / 2.0 + 1j * 1.0 * Hgsh + Csh)
    lam_sh = ev_sh[np.argmin(ev_sh.real)].real
    _, Myy = M_even_exact(lam_sh, 2.0, 1.0)
    assert abs(1.0 - Myy) < 1e-5
    print(f"    w=2.0, k=1.0 shear  matrix lam = {lam_sh:.8f}              | |1-M_yy|    = {abs(1.0 - Myy):.2e}")

    ev_z = linalg.eigvals(Hfz / 2.0 + 1j * 0.8 * Hgz + Cz)
    lam_z = ev_z[np.argmin(ev_z.real)].real
    Mzz = M_zz_exact(lam_z, 2.0, 0.8)
    assert abs(1.0 - Mzz) < 5e-4
    print(f"    w=2.0, k=0.8 z-sh   matrix lam = {lam_z:.8f}              | |1-M_zz|    = {abs(1.0 - Mzz):.2e}")

    # Verify k=0 exact early-time shift lambda_{m=0}(w->0+, 0) - 1/w = 1 - pi/4
    lam_m0_small = optimize.brentq(lambda lam: (1.0 - M_even_exact(lam, 0.005, 0.0)[0][0, 0]).real, 200.0, 200.99)
    shift_m0 = lam_m0_small - 200.0
    exact_shift_m0 = 1.0 - math.pi / 4.0
    assert abs(shift_m0 - exact_shift_m0) < 2e-3
    print(f"    k=0, w=0.005: lam_{{m=0}} - 1/w = {shift_m0:.8f} (exact 1 - pi/4 = {exact_shift_m0:.8f})")

    # Verify k=0 exact odd-sector identity M_zz(2/w; w, 0) = 1 for all w (even w < 1/4)
    for w_z in [0.1, 0.25, 1.0, 5.0]:
        mz0 = M_zz_exact(2.0 / w_z, w_z, 0.0).real
        assert abs(mz0 - 1.0) < 1e-5, f"M_zz(2/w; w, 0) failed at w={w_z}: {mz0}"
    print("    k=0 odd-sector identity M_zz(2/w; w, 0) = 1 verified for w in {0.1, 0.25, 1, 5}.")

    # Verify spurious finite-l_max truncation artifact: high-m boundary mode sits at 1 + A_{lmax}^{lmax}/w -> 1 + 1/(2w)
    ev_trunc = linalg.eigvals(Hfs + Cs)
    min_nonhydro_l26 = min(ev_trunc.real[ev_trunc.real > 1.3])
    assert abs(min_nonhydro_l26 - (1.0 + _A_coeff(26, 26))) < 1e-12 and min_nonhydro_l26 < 1.6
    print(
        f"    Finite-l_max spurious mode at w=1, k=0 (true cut = 2.0): "
        f"lmax=26 min nonhydro Re(lam) = {min_nonhydro_l26:.8f} (lmax=50: {1.0 + _A_coeff(50, 50):.8f})"
    )

    # Verify exact early-time dispersion laws at w = 0.002
    lam_sh_e = optimize.brentq(lambda lam: M_even_exact(lam, 0.002, 1.0, ny=56, nd_per_panel=20)[1].real - 1.0, 500.0, 500.99)
    lam_z_e = optimize.brentq(lambda lam: M_zz_exact(lam, 0.002, 0.6, ny=56, nd_per_panel=20).real - 1.0, 1000.0, 1000.99)
    assert abs((lam_sh_e - 500.0) - 0.25) < 5e-3 and abs((lam_z_e - 1000.0) - 0.20) < 5e-3
    print(
        f"    Early-time dispersion (w=0.002): shear(k=1) lam-1/w = {lam_sh_e - 500.0:.6f} (exact 0.25), "
        f"z-shear(k=0.6) lam-2/w = {lam_z_e - 1000.0:.6f} (exact 0.20)"
    )

    # Verify quadrature convergence of M_even_exact at w=10, k=4.67
    M_c1, _ = M_even_exact(1.1 + 3.831j, 10.0, 4.6691, ny=160, nd_per_panel=24)
    M_c2, _ = M_even_exact(1.1 + 3.831j, 10.0, 4.6691, ny=220, nd_per_panel=32)
    q_err = float(np.max(np.abs(M_c1 - M_c2)))
    assert q_err < 1e-6, f"Quadrature convergence error too large: {q_err}"
    print(f"    Quadrature refinement check at w=10, k=4.6691: max|M(160,24) - M(220,32)| = {q_err:.2e}")

    # Verify closed-form boundary kernels F_sh(eps) and F_z(eps) against direct quadrature
    max_fsh_err = max(
        abs(integrate.quad(lambda u: (math.sinh(u) ** 3 / math.cosh(u) ** 4) / math.tanh(u + e), 0, 30)[0] - F_sh_closed(e))
        for e in [0.05, 0.5, 2.0]
    )
    max_fz_err = max(
        abs(integrate.quad(lambda u: (math.sinh(u) / math.cosh(u) ** 4) / math.tanh(u + e), 0, 30)[0] - F_z_closed(e))
        for e in [0.05, 0.5, 2.0]
    )
    assert max_fsh_err < 1e-11 and max_fz_err < 1e-13
    print(f"    Closed-form F_sh(eps), F_z(eps) max quadrature error: {max_fsh_err:.2e}, {max_fz_err:.2e}")

    # --------------------------------------------------------------------------
    # VERIFICATION 2: Complete Exact (w, k*tau_R) Phase Diagram & Asymptotics
    # --------------------------------------------------------------------------
    print("\n[2] Complete exact phase diagram in (w = tau/tau_R, k*tau_R)")

    # Exact closed-form analytical constants (verified against direct quadrature)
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
    slope_sh_small_w = 3.0 * c1p_exact  # (5/4)pi - 1 - 4 ln 2
    slope_sh_large_w = 4.0 / (3.0 * math.pi)
    slope_z_large_w = 4.0 / math.pi

    # Static Romatschke sound critical point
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

    # Exact early-time (w -> 0^+) sound-onset exceptional point k_EP(0^+)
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

    print(f"    Exact closed-form constants:")
    print(f"      k_c^sound(inf)*tau_R          = {kc_snd_inf:.12f}  (omega_c/k_c = {sc_snd_inf:.12f})")
    print(f"      k_c^shear(inf)*tau_R = 3pi/4  = {kc_sh_inf:.12f}")
    print(f"      k_c^shear(0+)*tau_R           = 2.000000000000  (small-w slope = {slope_sh_small_w:.12f}, -{(1-2/kc_sh_inf)*100:.2f}% vs static)")
    print(f"      k_c^(z)(0+)*tau_R             = 1.000000000000  (small-w slope = {czp_exact:.12f}, -{(1-1/kc_sh_inf)*100:.2f}% vs static)")
    print(f"      c_0'(1) + 3 c_1'(1)           = {denom_C:.12f}  (Catalan G = {CATALAN_G:.12f})")
    print(f"      C_sound = lim k_c^snd*sqrt(w) = {C_sound_exact:.12f}  ((1-omega_c/k_c)/w -> {s_coeff_sound:.7f})")
    print(f"      k_EP(0+)*tau_R                = {k_ep0:.12f}  (z_EP = {z_ep0:.12f}, lam_EP - 1/w = {lam_ep0_shift:.12f})")
    print(f"      Large-w slopes: shear -4/(3pi)= -{slope_sh_large_w:.10f}, z-shear -4/pi = -{slope_z_large_w:.10f}")

    # Compute full phase-boundary table across w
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

    w_table = [10.0, 5.0, 2.0, 1.0, 0.5, 0.2, 0.1, 0.05, 0.02, 0.01]
    print("\n    Phase boundary table (tau_R = 1):")
    print("       w        k_EP(w)      k_c^(z)(w)    k_c^shear(w)   k_c^sound(w)    omega_c/k_c    k_c^snd*sqrt(w)")
    snd_guess = [4.67, 0.82]
    w_prev = None
    kc_snd_001 = None
    s_snd_001 = None
    for w in w_table:
        k_ep = find_k_EP(w)
        k_z = optimize.brentq(lambda k: M_zz_at_cut(w, k) - 1.0, 0.9, 2.4, xtol=1e-12)
        k_sh = optimize.brentq(lambda k: M_yy_at_cut(w, k) - 1.0, 1.9, 2.4, xtol=1e-12)
        if w_prev is not None and w < 0.5:
            snd_guess = [snd_guess[0] * math.sqrt(w_prev / w), 1.0 - (1.0 - snd_guess[1]) * (w / w_prev)]
        k_snd, s_snd = find_kc_sound(w, snd_guess)
        snd_guess = [k_snd, s_snd]
        w_prev = w
        if w == 0.01:
            kc_snd_001 = k_snd
            s_snd_001 = s_snd
        print(
            f"    {w:6.2f}   {k_ep:11.8f}   {k_z:11.8f}   {k_sh:12.8f}   {k_snd:12.8f}   {s_snd:11.8f}   {k_snd*math.sqrt(w):12.8f}"
        )

    # Check small-w and large-w asymptotic laws quantitatively
    assert abs(kc_snd_001 * math.sqrt(0.01) - C_sound_exact) < 0.015
    assert abs((1.0 - s_snd_001) / 0.01 - s_coeff_sound) < 2e-3
    k_sh_0001 = optimize.brentq(lambda k: M_yy_at_cut(0.001, k) - 1.0, 1.99, 2.02, xtol=1e-13)
    k_z_0001 = optimize.brentq(lambda k: M_zz_at_cut(0.001, k) - 1.0, 0.99, 1.02, xtol=1e-13)
    k_sh_500 = optimize.brentq(lambda k: M_yy_at_cut(500.0, k) - 1.0, 2.34, 2.36, xtol=1e-13)
    k_z_500 = optimize.brentq(lambda k: M_zz_at_cut(500.0, k) - 1.0, 2.34, 2.36, xtol=1e-13)
    assert abs((k_sh_0001 - 2.0) / 0.001 - slope_sh_small_w) < 2e-4
    assert abs((k_z_0001 - 1.0) / 0.001 - czp_exact) < 5e-4
    assert abs((kc_sh_inf - k_sh_500) * 500.0 - slope_sh_large_w) < 1e-3
    assert abs((kc_sh_inf - k_z_500) * 500.0 - slope_z_large_w) < 2e-3
    print(f"    Asymptotic check w=0.001: (k_c^sh-2)/w = {(k_sh_0001-2)/0.001:.8f}, (k_c^z-1)/w = {(k_z_0001-1)/0.001:.8f}")
    print(f"    Asymptotic check w=500.0: (3pi/4-k_c^sh)*w = {(kc_sh_inf-k_sh_500)*500:.8f}, (3pi/4-k_c^z)*w = {(kc_sh_inf-k_z_500)*500:.8f}")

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
        # Exact identity check: p_l1 == 1 - Re(eps)
        gap = 1.0 - eps.real
        assert abs(p_l1 - gap) < 1e-11, f"Spectral-gap identity failed at k={k}: {p_l1} vs {gap}"
        # Sector populations r_{|m|<=1}, r_{|m|<=2} via exact residue formula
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

    # Verify exact small-k rational coefficients: 2/15, 1/10, 6/175, 3/140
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

    # Check k=0 exact conservation and universal Bjorken energy constant E_inf / E_0
    E_k0, Jx_k0, Jy_k0 = solve_volterra(0.0, tau_grid, (1.0, 1.0, 1.0, {}, {}))
    assert abs(Jy_k0[-1].real - 1.0) < 1e-13 and abs(Jx_k0[-1].real - 1.0) < 1e-13
    E_inf = E_k0[-1].real * (tau_grid[-1] ** (1.0 / 3.0)) / (1.0 - 16.0 / (45.0 * tau_grid[-1]))
    print(f"    k=0 conservation at tau=35: Jy={Jy_k0[-1].real:.15f}, Jx={Jx_k0[-1].real:.15f}, E_inf/E_0={E_inf:.8f}")

    # Check exact conformal pre-flow identity at k = 1e-4, E0 = 1, Jx0 = Jy0 = 0
    E_pf, Jx_pf, _ = solve_volterra(1e-4, tau_grid, (1.0, 0.0, 0.0, {}, {}))
    jx_exact_id = -0.5j * 1e-4 * (tau_grid[-1] * E_pf[-1] - tau_grid[0] * 1.0)
    pf_rel_err = abs(Jx_pf[-1] - jx_exact_id) / abs(jx_exact_id)
    assert pf_rel_err < 1e-5, f"Pre-flow identity error: {pf_rel_err}"
    print(f"    Exact conformal pre-flow identity at tau=35, k=1e-4: rel_err = {pf_rel_err:.2e}")

    # Exact k=0 continuum attractor ratios R_0 = P_{l'}^m(0) / P_m^m(0)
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

    # Class 1: Generic nonzero initial transverse momentum (shear channel, Jy0 = 1)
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
                assert abs(t_ex - t_sub) < 0.04, f"Class 1 mismatch m={m}: {t_ex} vs {t_sub}"
            print(f"      {m}   {k:6.4f}     {t_ex:10.5f}     {t_lead:9.5f}     {t_sub:10.5f}     {t_ex-t_lead:+8.5f}    {t_ex-t_sub:+8.5f}")

    # Class 2: Zero initial transverse flow (pure energy perturbation E0 = 1, Jx0 = Jy0 = 0)
    # Test single-sector initial perturbation for each m=2, 3 (and show exact pre-flow law!)
    print("\n    Class 2 (zero initial transverse flow, E0 = 1, Jx0 = Jy0 = 0; slope = m with -(2/3)ln(tau_D)):")
    print("      m     k      tau_D(Volterra)  tau_D(asymp)  tau_D(sublead)   err(asymp)  err(sublead)")
    for m in [2, 3]:
        # Only initialize sector m (so for m=3, Delta Jx^{(m=2)} = 0 identically!)
        F0_c2 = (1.0, 0.0, 0.0, {m: (-1j) ** m}, {})
        n_mm = math.sqrt(math.factorial(2 * m) / (2 * m + 1))
        P_mm_0 = lpmv(m, m, 0.0) / n_mm
        I_free, _ = integrate.quad(lambda x: (1.0 - x * x) ** ((m + 1) / 2.0), 0.0, 1.0)
        I_coll, _ = integrate.quad(lambda x: (lpmv(m, m, x) / n_mm) * ((1.0 - x * x) ** (m / 2.0)), 0.0, 1.0)
        R_m_E = (1.5 / (2.0 ** m)) * (I_coll / (P_mm_0 * I_free)) * E_inf * math.exp(-0.001)
        attr_exact = (lpmv(m, m + 4, 0.0) / math.sqrt(math.factorial(2 * m + 4) / ((2 * m + 9) * 24))) / P_mm_0
        c1_v = 3.0 * m * (m - 1.0) / (2.0 * (2 * m + 3.0))
        c1_E = c1_v - (2.0 / 3.0) * (m - 1.0) - 16.0 / 45.0
        alpha_m2 = (
            m * (m + 1.0) * ((m * m + 21.0 * m + 118.0) / 8.0)
            * a_lm(m + 4, m) * a_lm(m + 3, m) * a_lm(m + 2, m) * a_lm(m + 1, m)
        )
        for k in [1e-4, 1e-3, 1e-2]:
            t_ex = find_tau_D_volterra(m, k, F0_c2, "sound", attr_exact)
            # Asymptotic leading equation: t = m ln(1/k) - (2/3) ln(t) - ln(R_m_E)
            t_asy = m * math.log(1.0 / k) - math.log(R_m_E)
            for _ in range(25):
                t_asy = m * math.log(1.0 / k) - (2.0 / 3.0) * math.log(t_asy) - math.log(R_m_E)
            # Subleading equation for m=3 (zero m=2 initial quadrupole -> no Delta Jx^{(m=2)}!)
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
                assert abs(t_ex - t_sub) < 0.015, f"Class 2 m=3 mismatch: {t_ex} vs {t_sub}"
            print(f"      {m}   {k:6.4f}     {t_ex:10.5f}     {t_asy:9.5f}     {t_sub:10.5f}     {t_ex-t_asy:+8.5f}    {t_ex-t_sub:+8.5f}")

    # --------------------------------------------------------------------------
    # VERIFICATION 5: Conformal Time-Dependent tau_R(tau) = tau_* (tau/tau_*)^{1/3}
    # --------------------------------------------------------------------------
    print("\n[5] Conformal QGP hydrodynamic window & integrated spectral gap (tau_R ~ tau^{1/3})")

    def w_dehydro_shear(K):
        return optimize.brentq(lambda w: M_yy_at_cut(w, K * math.sqrt(w)) - 1.0, (1.99 / K) ** 2, (2.36 / K) ** 2, xtol=1e-11)

    def shear_gap(w, K):
        k = K * math.sqrt(w)

        def f(gap):
            _, myy = M_even_exact(1.0 + 1.0 / w - gap, w, k, ny=40, nd_per_panel=18)
            return myy.real - 1.0

        if f(1e-7) <= 0:
            return 0.0
        return optimize.brentq(f, 1e-7, 1.0 - 1e-9, xtol=1e-8)

    def Gamma_shear(K):
        wd = w_dehydro_shear(K)
        xi, wt = np.polynomial.legendre.leggauss(14)
        ws = 0.5 * wd * (xi + 1.0)
        wts = 0.5 * wd * wt
        return 1.5 * sum(wt_i * shear_gap(w_i, K) for w_i, wt_i in zip(ws, wts)), wd

    def w_dehydro_sound(K):
        w_est = 20.53 / (K * K) if K < 1.5 else 5.5 / K
        s_est = 0.85 if K < 2.0 else max(0.92, 1.0 - 0.12 * w_est)

        def eqs(v):
            w, s = v
            if w <= 1e-4 or s <= 0.5 or s >= 0.999999:
                return [1e3, 1e3]
            k = K * math.sqrt(w)
            Ms, _ = M_even_exact(1.0 + 1.0 / w + 1j * s * k, w, k, ny=52, nd_per_panel=20)
            d = (1.0 - Ms[0, 0]) * (1.0 - Ms[1, 1]) - Ms[0, 1] * Ms[1, 0]
            return [d.real, d.imag]

        sol = optimize.root(eqs, [w_est, s_est], tol=1e-10)
        return sol.x[0], sol.x[1]

    def Gamma_sound(K):
        wd, sc = w_dehydro_sound(K)

        def min_det_w(w):
            k = K * math.sqrt(w)
            lo = max(1e-4, 0.95 / w)
            hi = min(1.0 + 1.0 / w - 1e-3, 1.0 / w + 0.35 / w + 0.25)

            def obj(lam):
                M, _ = M_even_exact(lam, w, k, ny=36, nd_per_panel=16)
                return ((1.0 - M[0, 0]) * (1.0 - M[1, 1]) - M[0, 1] * M[1, 0]).real

            return optimize.minimize_scalar(obj, bounds=(lo, hi), method="bounded", options={"xatol": 1e-7}).fun

        w_ep_est = min((0.1475 / K) ** 2, (1.0 / (2.0 * math.sqrt(3.0) * K)) ** (2.0 / 3.0))
        w_ep = optimize.brentq(min_det_w, 0.2 * w_ep_est, min(0.9 * wd, 3.0 * w_ep_est), xtol=1e-7)

        xi, wt = np.polynomial.legendre.leggauss(12)
        ws = 0.5 * (wd - w_ep) * (xi + 1.0) + w_ep
        wts = 0.5 * (wd - w_ep) * wt
        gaps = np.zeros(len(ws))
        guess = [1.0 + 1.0 / wd - 0.02, sc * K * math.sqrt(wd)]
        for i in range(len(ws) - 1, -1, -1):
            w = ws[i]
            k = K * math.sqrt(w)
            cut = 1.0 + 1.0 / w
            if i < len(ws) - 1:
                guess[0] = min(cut - 1e-3, cut - gaps[i + 1] * 1.05)
                guess[1] = guess[1] * math.sqrt(w / ws[i + 1])
            else:
                guess = [cut - 0.03, sc * k * 0.98]

            def eqs(v):
                if v[0] >= cut - 1e-8:
                    return [1e3, 1e3]
                Ms, _ = M_even_exact(v[0] + 1j * v[1], w, k, ny=48, nd_per_panel=18)
                d = (1.0 - Ms[0, 0]) * (1.0 - Ms[1, 1]) - Ms[0, 1] * Ms[1, 0]
                return [d.real, d.imag]

            sol = optimize.root(eqs, guess, tol=1e-9)
            gaps[i] = cut - sol.x[0]
            guess = [sol.x[0], sol.x[1]]
        return 1.5 * float(np.sum(wts * gaps)), w_ep, wd

    K1_sh = optimize.brentq(lambda K: Gamma_shear(K)[0] - 1.0, 1.5, 2.2, xtol=1e-6)
    _, wd_sh_K1 = Gamma_shear(K1_sh)
    K1_snd = optimize.brentq(lambda K: Gamma_sound(K)[0] - 1.0, 3.5, 5.0, xtol=1e-5)
    _, wep_snd_K1, wd_snd_K1 = Gamma_sound(K1_snd)

    # Compare with static Romatschke estimate at K = K1_snd
    wd_snd_static = (kc_snd_inf / K1_snd) ** 2
    ratio_sound_shear = K1_snd / K1_sh
    static_ratio = kc_snd_inf / kc_sh_inf
    lifetime_boost = (wd_snd_K1 / wd_snd_static - 1.0) * 100.0
    tau_boost = ((wd_snd_K1 / wd_snd_static) ** 1.5 - 1.0) * 100.0

    # Values at KoMPoST hydrodynamization scale w_hyd = 4*pi/5
    w_hyd = 4.0 * math.pi / 5.0
    kc_sh_whyd = optimize.brentq(lambda k: M_yy_at_cut(w_hyd, k) - 1.0, 2.0, 2.4, xtol=1e-12)
    kc_snd_whyd, _ = find_kc_sound(w_hyd, [5.15, 0.87])

    print(f"    1-e-fold transverse shear cutoff: K_1^shear = {K1_sh:.8f} (w_dehydro = {wd_sh_K1:.8f}, tau_d/tau_* = {wd_sh_K1**1.5:.8f})")
    print(f"    1-e-fold sound cutoff:            K_1^sound = {K1_snd:.8f} (w_EP = {wep_snd_K1:.8f}, w_dehydro = {wd_snd_K1:.8f}, tau_d/tau_* = {wd_snd_K1**1.5:.8f})")
    print(f"    Sound/shear survival ratio K_1^sound/K_1^shear = {ratio_sound_shear:.6f} (vs static {static_ratio:.6f})")
    print(f"    At K = K_1^sound: static w_dehydro = {wd_snd_static:.6f} vs expanding {wd_snd_K1:.6f} (+{lifetime_boost:.2f}% in w, +{tau_boost:.2f}% in proper time tau!)")
    print(f"    At KoMPoST w_hyd = 4pi/5 = {w_hyd:.6f}: k_c^shear*tau_R = {kc_sh_whyd:.8f} (-{(1-kc_sh_whyd/kc_sh_inf)*100:.2f}%), k_c^sound*tau_R = {kc_snd_whyd:.8f} (+{(kc_snd_whyd/kc_snd_inf-1)*100:.2f}%)")

    # Sanity assertions
    assert 1.823 < K1_sh < 1.824
    assert 4.154 < K1_snd < 4.156
    assert ratio_sound_shear > 2.27

    elapsed = time.perf_counter() - t_start
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
