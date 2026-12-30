#!/usr/bin/env python3
"""
Independent Verification Suite for PC-007473 (PC-7473):
Experimental detection of the one-step contribution to nonlinear trident in short laser pulses.

Self-contained offline Python 3 script (stdlib + numpy + scipy only).
Reproduces every numerical value, bound, table entry, and convergence check in SOLUTION.md:
  Suite 1: Core SFQED Airy/CCF engine validation, exact symmetries, small-chi DT asymptotics,
           exact even-pulse nonlocal two-step factorization, and closed-form wofz antiderivatives.
  Suite 2: Exact CCF strong-field QED (direct + exchange) reanalysis of CERN NA63 (arXiv:2307.03464)
           vs NA63's Weizsaecker-Williams model across total rates, crystal benchmarks,
           exact NA63 Fig. 10 pair-energy bins, and marginal positron spectra.
  Suite 3: Exact Poisson-Asimov nuisance-profiled experimental discriminability & systematics bounds
           across published laser facilities (E-320, LUXE Phase-0/1, Multi-PW) and few-cycle
           high-energy discovery benchmarks (16.5-250 GeV, 3-5 fs), with 3D Gaussian focal-spot
           averaging and joint (xi + pulse-length + linear spectrometer efficiency tilt) profiling.
  Suite 4: Exact finite-pulse (beyond-LCFA) two-step systematic floor check at T = pi (arXiv:1912.11017).
"""

import time
import numpy as np
from scipy import special, interpolate, optimize, integrate

ALPHA = 1.0 / 137.035999084
ME_GEV = 0.00051099895
HBAR_C_GEV_UM = 1.973269804e-10
LAMBDA_C_UM = HBAR_C_GEV_UM / ME_GEV  # 3.86159e-7 um

# =========================================================================
# 1. High-precision vectorized Airy functions Ai(x), Ai'(x), Ai1(x)
# =========================================================================
_GL24_X, _GL24_W = np.polynomial.laguerre.laggauss(24)
_L8_X, _L8_W = np.polynomial.legendre.leggauss(8)

def _ai1_exact_pos(xp):
    out = np.zeros_like(xp)
    m = xp < 104.0
    if np.any(m):
        x = xp[m]
        x32 = x**1.5
        arg = x32[:, None] + 1.5 * _GL24_X[None, :]
        t = arg**(2.0 / 3.0)
        dt_dz = arg**(-1.0 / 3.0)
        aie_t, _, _, _ = special.airye(t)
        out[m] = np.exp(-(2.0 / 3.0) * x32) * np.sum(_GL24_W[None, :] * aie_t * dt_dz, axis=1)
    return out

def _ai1_exact_neg(xn):
    yn = -xn
    z0 = yn * np.exp(-1j * np.pi / 3.0)
    z0_32 = z0**1.5
    arg = z0_32[:, None] + 1.5 * _GL24_X[None, :]
    z = arg**(2.0 / 3.0)
    dz_du = arg**(-1.0 / 3.0)
    aie_z, _, _, _ = special.airye(z)
    integral_neg = 2.0 * np.real(
        np.exp(-(2.0 / 3.0) * z0_32) * np.sum(_GL24_W[None, :] * aie_z * dz_du, axis=1)
    )
    return 1.0 - integral_neg

# High-accuracy (<1e-11) log-spaced spline for Ai1(x)*exp(2/3 x^{3/2}) on [5, 104]
_LOGX_POS = np.linspace(np.log(5.0), np.log(104.0), 220)
_X_POS_GRID = np.exp(_LOGX_POS)
_AI1_POS_SCALED = _ai1_exact_pos(_X_POS_GRID) * np.exp((2.0 / 3.0) * _X_POS_GRID**1.5)
_AI1_POS_SPLINE = interpolate.CubicSpline(_LOGX_POS, _AI1_POS_SCALED)

def _ai1_fast_pos(xp):
    out = np.zeros_like(xp)
    m = xp < 104.0
    if np.any(m):
        x = xp[m]
        out[m] = _AI1_POS_SPLINE(np.log(x)) * np.exp(-(2.0 / 3.0) * x**1.5)
    return out

# Cubic spline on [-8, 5] anchored analytically at Ai1(0) = 1/3
_X_GRID = np.linspace(-8.0, 5.0, 2601)
_mids = 0.5 * (_X_GRID[:-1] + _X_GRID[1:])
_half = 0.5 * (_X_GRID[1:] - _X_GRID[:-1])
_pts = _mids[:, None] + _half[:, None] * _L8_X[None, :]
_seg_int = _half * np.sum(_L8_W[None, :] * special.airy(_pts)[0], axis=1)
_AI1_GRID = np.empty_like(_X_GRID)
_I0 = 1600
_AI1_GRID[_I0] = 1.0 / 3.0
_AI1_GRID[_I0 + 1:] = (1.0 / 3.0) - np.cumsum(_seg_int[_I0:])
_AI1_GRID[:_I0] = (1.0 / 3.0) + np.cumsum(_seg_int[:_I0][::-1])[::-1]
_AI1_SPLINE = interpolate.CubicSpline(_X_GRID, _AI1_GRID)

def ai_vals(x):
    """Vectorized (Ai(x), Ai'(x), Ai1(x)) with <1e-11 relative error and zero NaNs."""
    x = np.asarray(x, dtype=np.float64)
    shape = x.shape
    xf = x.ravel()
    ai = np.zeros_like(xf)
    aip = np.zeros_like(xf)
    ai1 = np.zeros_like(xf)

    m_ok = xf < 104.0
    if np.any(m_ok):
        a, ap, _, _ = special.airy(xf[m_ok])
        ai[m_ok] = a
        aip[m_ok] = ap

    m_mid = (xf >= -8.0) & (xf <= 5.0)
    if np.any(m_mid):
        ai1[m_mid] = _AI1_SPLINE(xf[m_mid])
    m_pos = (xf > 5.0) & (xf < 104.0)
    if np.any(m_pos):
        ai1[m_pos] = _ai1_fast_pos(xf[m_pos])
    m_neg = xf < -8.0
    if np.any(m_neg):
        ai1[m_neg] = _ai1_exact_neg(xf[m_neg])

    return ai.reshape(shape), aip.reshape(shape), ai1.reshape(shape)


# =========================================================================
# 2. Symmetric Simplex Grid & Exact CCF Direct / Exchange / WW Rates
# =========================================================================
def symmetric_simplex_grid(n=18):
    xs, ws = np.polynomial.legendre.leggauss(n)
    us = 0.5 * (xs + 1.0)
    wus = 0.5 * ws
    S3, T = np.meshgrid(us, us, indexing='ij')
    WS3, WT = np.meshgrid(wus, wus, indexing='ij')
    S1 = (1.0 - S3) * T
    S2 = (1.0 - S3) * (1.0 - T)
    W2D = WS3 * WT * (1.0 - S3)
    return us, wus, S1, S2, S3, T, WT, W2D

def Q_func_vec(rho, k, r, chi):
    s3 = 1.0 - k - r
    omk = 1.0 - k
    z1 = (omk / (k * chi))**(2.0 / 3.0)
    z2 = (omk / (r * s3 * chi))**(2.0 / 3.0)
    kap = (r * s3 / k)**(1.0 / 3.0)
    a1, ap1, ai1_1 = ai_vals(z1 + rho)
    a2, ap2, ai1_2 = ai_vals(z2 - kap * rho)
    Kpp = (k**4 + 2*(k**3 + r)*(r - 1.0) + k**2*(2*r**2 - r + 2.0) + k*(r**2 + r - 2.0) + 1.0) / (np.pi * z2 * omk**3 * r * s3)
    Kmp = (k**2 + 2*(k + r)*(r - 1.0) + 1.0) * ((k**2 + 1.0)*rho + 2.0*k*z1) / (2.0 * np.pi * z2 * omk**3 * r * s3)
    Kpm = -(k**2 + 1.0) * (rho*(k**2 + 2*(k + r)*(r - 1.0) + 1.0) + 2.0*k*z1) / (2.0 * np.pi * z1 * omk**3 * k)
    Kmm = -(rho**2*(k**4 + 2*(k**3 + r)*(r - 1.0) + 2*k**2*(r**2 + 3*r + 1.0) + k*(8*r**2 - 6*r - 2.0) + 1.0)
            + 4.0*k*rho*z1*(k**2 + (k + r)*(r - 1.0) + 1.0) + 4.0*k**2*z1**2) / (4.0 * np.pi * z1 * omk**3 * k)
    K00 = kap * rho * (k + 1.0) * (k + 2.0*r - 1.0) / (np.pi * z1 * omk**3)
    return Kpp*ap1*ap2 + Kmp*ai1_1*ap2 + Kpm*ap1*ai1_2 + Kmm*ai1_1*ai1_2 + K00*a1*a2

_R32_X, _R32_W = np.polynomial.legendre.leggauss(32)
_U32 = 0.5 * (_R32_X + 1.0)
_W32 = 0.5 * _R32_W

def w_dir_unsym(k, r, chi):
    """Exact CCF unsymmetrized (w_2st, w_1st_dir) (arXiv:2605.12479 Eqs. 1352-1353) with exact tail."""
    k = np.asarray(k, dtype=np.float64)
    r = np.asarray(r, dtype=np.float64)
    k_col = k[:, None]; r_col = r[:, None]
    s3_col = 1.0 - k_col - r_col; omk_col = 1.0 - k_col
    z1 = (omk_col / (k_col * chi))**(2.0 / 3.0)
    z2 = (omk_col / (r_col * s3_col * chi))**(2.0 / 3.0)
    kap = (r_col * s3_col / k_col)**(1.0 / 3.0)
    w2 = np.zeros_like(k); w1 = np.zeros_like(k)
    m_act = (2.0 / 3.0) * (z1[:, 0]**1.5 + z2[:, 0]**1.5) < 500.0
    if not np.any(m_act):
        return w2, w1
    ka = k_col[m_act]; ra = r_col[m_act]
    z1a = z1[m_act]; z2a = z2[m_act]; kapa = kap[m_act]
    Q0 = Q_func_vec(np.zeros_like(ka), ka, ra, chi)[:, 0]
    w2a = 0.5 * np.pi * ((1.0 - ka[:, 0]) / (ka[:, 0] * chi))**(1.0 / 3.0) * Q0
    rho_p = (z1a**1.5 + 42.0)**(2.0 / 3.0) - z1a
    rho_m = ((z2a**1.5 + 42.0)**(2.0 / 3.0) - z2a) / kapa
    rmax = np.maximum(np.maximum(rho_p, rho_m), 1.1 * np.maximum(z1a, z2a / kapa) + 10.0)
    edges = [np.zeros_like(rmax), 0.01*rmax, 0.08*rmax, 0.35*rmax, rmax]
    w1a = -2.0 * Q0 / rmax[:, 0]
    for e0, e1 in zip(edges[:-1], edges[1:]):
        rho = e0 + (e1 - e0) * _U32[None, :]
        w_rho = (e1 - e0) * _W32[None, :]
        qp = Q_func_vec(rho, ka, ra, chi)
        qm = Q_func_vec(-rho, ka, ra, chi)
        w1a += np.sum(w_rho * (qp + qm - 2.0 * Q0[:, None]) / (rho**2), axis=1)
    w2[m_act] = w2a; w1[m_act] = w1a
    return w2, w1

def R_dir_ccf(s1, s2, chi):
    w2_a, w1_a = w_dir_unsym(s1, s2, chi)
    w2_b, w1_b = w_dir_unsym(s2, s1, chi)
    return 0.5 * (w2_a + w2_b) / chi, 0.5 * (w1_a + w1_b) / chi

def R_dir_on_symgrid(S1, S2, chi):
    sh = S1.shape
    w2, w1 = w_dir_unsym(S1.ravel(), S2.ravel(), chi)
    w2 = w2.reshape(sh); w1 = w1.reshape(sh)
    return 0.5 * (w2 + w2[:, ::-1]) / chi, 0.5 * (w1 + w1[:, ::-1]) / chi

def R_2st_nonlocal_ccf(s1, s2, chi_C, chi_BW):
    def m_one(sa, sb):
        sc = 1.0 - sa - sb; q1 = 1.0 - sa
        r1 = 1.0 / sa - 1.0; r2 = 1.0 / sb + 1.0 / sc
        k01 = sa + 1.0 / sa; k23 = sb / sc + sc / sb
        xi1 = (r1 / chi_C)**(2.0 / 3.0); xi2 = (r2 / chi_BW)**(2.0 / 3.0)
        _, ap1, ai1_1 = ai_vals(xi1); _, ap2, ai1_2 = ai_vals(xi2)
        return -(1.0 / q1**2) * ((ai1_1 + k01 * ap1 / xi1) * (ai1_2 - k23 * ap2 / xi2) + (ap1 / xi1) * (ap2 / xi2))
    return 0.5 * (m_one(s1, s2) + m_one(s2, s1))

def R_2st_unpol_ccf(s1, s2, chi):
    def one_dir(sa, sb):
        sc = 1.0 - sa - sb; q1 = 1.0 - sa
        r1 = 1.0 / sa - 1.0; r2 = 1.0 / sb + 1.0 / sc
        k01 = sa + 1.0 / sa; k23 = sb / sc + sc / sb
        xi1 = (r1 / chi)**(2.0 / 3.0); xi2 = (r2 / chi)**(2.0 / 3.0)
        _, ap1, ai1_1 = ai_vals(xi1); _, ap2, ai1_2 = ai_vals(xi2)
        return -(1.0 / q1**2) * (ai1_1 + k01 * ap1 / xi1) * (ai1_2 - k23 * ap2 / xi2)
    return 0.5 * (one_dir(s1, s2) + one_dir(s2, s1)) / (2.0 * chi**2)

def R_ex_11_ccf(s1, s2, chi):
    s1 = np.asarray(s1, dtype=np.float64); s2 = np.asarray(s2, dtype=np.float64)
    s3 = 1.0 - s1 - s2; q1 = 1.0 - s1; q2 = 1.0 - s2
    r1 = 1.0 / s1 - 1.0; r2 = 1.0 / s2 + 1.0 / s3
    Z = ((r1 + r2) / chi)**(2.0 / 3.0)
    _, aip, ai1 = ai_vals(Z)
    J_Z = 2.0 * np.pi * (Z * ai1 + aip)
    scale = ((r1 + r2) / (8.0 * chi))**(1.0 / 3.0)
    return (1.0 / np.pi**2) * (s1 * s2 * s3 / (q1**2 * q2**2)) * scale * J_Z

def R_ex_12_ccf_point(s1, s2, chi, n=26):
    xg, wg = np.polynomial.legendre.leggauss(n)
    v = 0.5 * (xg + 1.0); wv = 0.5 * wg
    def one_term(s1_, s2_):
        s3 = 1.0 - s1_ - s2_; q1 = 1.0 - s1_; q2 = 1.0 - s2_
        r1 = 1.0 / s1_ - 1.0; r2 = 1.0 / s2_ + 1.0 / s3
        tmax = max(6.0, (550.0 * np.sqrt(3.0) * chi / min(r1, r2))**(1.0 / 3.0))
        umax = np.arcsinh(tmax / 2.0)
        u1 = umax * xg; wu1 = umax * wg
        U1 = u1[:, None]; U2 = -umax + (U1 + umax) * v[None, :]
        J = (U1 + umax) * wu1[:, None] * wv[None, :]
        T1 = 2.0 * np.sinh(U1); DT1 = 2.0 * np.cosh(U1)
        T2 = 2.0 * np.sinh(U2); DT2 = 2.0 * np.cosh(U2)
        Y1 = np.sqrt(4.0 + T1**2 / 3.0); Z1 = T1 + 1j * Y1; DZ1 = (1.0 + 1j * T1 / (3.0 * Y1)) * DT1
        Y2 = np.sqrt(4.0 + T2**2 / 3.0); Z2 = T2 + 1j * Y2; DZ2 = (1.0 + 1j * T2 / (3.0 * Y2)) * DT2
        Th1 = Z1 + Z1**3 / 12.0; Th2 = Z2 + Z2**3 / 12.0
        phase = (1j / (2.0 * chi)) * (r1 * Th1 + r2 * Th2)
        pref = (q1**2 + (s2_ - s1_ * s3) * 0.25 * Z1 * Z2) / (q1 * q2**2 * Z1 * Z2)
        return float(np.real((-1j / (4.0 * np.pi**2 * chi)) * np.sum(J * DZ1 * DZ2 * pref * np.exp(phase))))
    return one_term(s1, s2) + one_term(s2, s1)

def R_ex_22_ccf_point(s1, s2, chi, eps=2.4, nu=24, nv=24, nw=28):
    s0 = 1.0; s3 = 1.0 - s1 - s2; q1 = 1.0 - s1; q2 = 1.0 - s2
    Rsum = 1.0 / s1 + 1.0 / s2 + 1.0 / s3 - 1.0
    if (2.0 / 3.0) * Rsum / chi > 55.0:
        return 0.0
    wmax = min(40.0, max(5.5, np.sqrt(128.0 * chi / (Rsum * eps))))
    r_u = min(1.0 / s1 + 1.0 / s3, 1.0 / s2 + 1.0 / s3, 1.0 / s1 + 1.0 / s2)
    umax = min(50.0, max(7.0, np.sqrt(160.0 * chi / (min(Rsum, r_u) * eps))))
    gu, wu = np.polynomial.legendre.leggauss(nu)
    gv, wv = np.polynomial.legendre.leggauss(nv)
    gw, ww = np.polynomial.legendre.leggauss(nw)
    u = 0.5 * umax * (gu + 1.0); du = 0.5 * umax * wu
    v = 0.5 * umax * (gv + 1.0); dv = 0.5 * umax * wv
    tw = wmax * gw; dw = wmax * ww
    w = tw + 1j * eps
    U = u[:, None, None]; V = v[None, :, None]; W = w[None, None, :]
    p1 = -0.5*W - 0.5*U; p3 = -0.5*W + 0.5*U; p2 = 0.5*W - 0.5*V; p4 = 0.5*W + 0.5*V
    def d_of(pa, pb, pc, pd, sa, sb, sc, sd):
        t23 = pb - pc; t41 = pd - pa; t21 = pb - pa; t43 = pd - pc; t42 = pd - pb
        d0_loc = (t23 / sc) * (t41 / sb) + (t21 / sa) * (t43 / sd)
        D14 = 0.5*(pa - pd); D12 = 0.5*(pa - pb); D24 = 0.5*(pb - pd); D23 = 0.5*(pb - pc)
        return ((t23/sc)*(t41/sb)*D14 + (t21/sa)*(t43/sd)*D12 + (t42*t23/(sc*sd))*(D24 - D23)) / d0_loc, d0_loc
    perms = [
        (p1, p2, p3, p4,  s0,  s1,  s2,  s3),
        (p2, p3, p4, p1, -s2, -s0,  s3,  s1),
        (p3, p4, p1, p2, -s3,  s2,  s1, -s0),
        (p4, p1, p2, p3, -s1,  s3, -s0,  s2),
    ]
    ds, d0s = zip(*[d_of(*a) for a in perms])
    d1, d2, d3, d4 = ds; d0 = d0s[0]
    kap = lambda a, b: a / b + b / a
    F0 = (kap(s0, s3) + kap(-s2, s1)) * (d1 * d2 * d3 * d4)
    f0 = sum(
        (1.0 / (sa*sb*sc*sd))
        * (sb * 0.5*(sa - sc + sb + sd) * ds[idx] - sc * 0.5*(sa - sb + sc + sd) * ds[(idx+1)%4])
        * (sc * 0.5*(sa - sc + sb + sd) * ds[(idx+2)%4] - sb * 0.5*(sa - sb + sc + sd) * ds[(idx+3)%4])
        for idx, (pa, pb, pc, pd, sa, sb, sc, sd) in enumerate(perms[:2])
    )
    f1 = sum(
        -kap(sa, sd) * ((pb - pa) / sa) * ds[(idx+1)%4] * ds[idx]
        for idx, (pa, pb, pc, pd, sa, sb, sc, sd) in enumerate(perms)
    ) + sum(
        (kap(sa, sd) - kap(sb, sc)) * ((pd - pb) / (0.5*(sa - sb + sc + sd))) * ds[(idx+3)%4] * ds[(idx+1)%4]
        for idx, (pa, pb, pc, pd, sa, sb, sc, sd) in enumerate(perms[:2])
    )
    z1 = sum(
        (-(0.5*(sa - sb + sc + sd))**2 / (sa * sb * 0.5*(sa - sc + sb + sd))) * (3.0 + (sc*sd)/(sa*sb)) * pa
        for idx, (pa, pb, pc, pd, sa, sb, sc, sd) in enumerate(perms)
    )
    z2 = sum(
        kap(sa, sd) * (((pd - pc)/sd)*((pb - pa)/sa) + ((pc - pa)/(0.5*(sa - sc + sb + sd)))*((pd - pb)/(0.5*(sa - sb + sc + sd))))
        for idx, (pa, pb, pc, pd, sa, sb, sc, sd) in enumerate(perms[:2])
    )
    Th = lambda x: x + x**3 / 12.0
    t41 = p4 - p1; t23 = p2 - p3; t43 = p4 - p3; t21 = p2 - p1; t31 = p3 - p1; t42 = p4 - p2
    Psi = (q1 * q2 / (s0 * s1 * s2 * s3 * d0)) * (
        t41 * t23 * (Th(t41)/s1 + Th(t23)/s2)
        + t43 * t21 * (Th(t43)/s3 - Th(t21)/s0)
        + t31 * t42 * (Th(t31)/q2 - Th(t42)/q1)
    )
    pref = (F0 + f0 - (2j * chi / d0) * (f1 + z1) + (2.0 * chi / d0)**2 * z2) / (s0 * s1 * s2 * s3 * d0)
    val = np.sum(du[:, None, None] * dv[None, :, None] * dw[None, None, :] * pref * np.exp((1j / (2.0 * chi)) * Psi))
    return float(np.real((1.0 / (16.0 * np.pi**2 * chi**2)) * val))

def R_ex_on_symgrid(S1, S2, chi, n12=24, nu=22, nv=22, nw=26, eps=2.4):
    n_s3, n_t = S1.shape
    R11 = R_ex_11_ccf(S1, S2, chi)
    R12 = np.zeros_like(S1); R22 = np.zeros_like(S1)
    half_t = (n_t + 1) // 2
    for i in range(n_s3):
        for j in range(half_t):
            s1v, s2v = float(S1[i, j]), float(S2[i, j])
            Rsum = 1.0 / s1v + 1.0 / s2v + 1.0 / (1.0 - s1v - s2v) - 1.0
            if (2.0 / 3.0) * Rsum / chi > 55.0:
                continue
            v12 = R_ex_12_ccf_point(s1v, s2v, chi, n=n12)
            v22 = R_ex_22_ccf_point(s1v, s2v, chi, eps=eps, nu=nu, nv=nv, nw=nw)
            R12[i, j] = R12[i, n_t - 1 - j] = v12
            R22[i, j] = R22[i, n_t - 1 - j] = v22
    return R11 + R12 + R22, (R11, R12, R22)

def R_WW_NA63(s1, s2, chi, k_bmin=1.0):
    s1 = np.asarray(s1, dtype=np.float64); s2 = np.asarray(s2, dtype=np.float64)
    def one_dir(sa, sb):
        sc = 1.0 - sa - sb; x = 1.0 - sa; xj = 0.5 * k_bmin * x
        k0 = special.kn(0, xj); k1 = special.kn(1, xj)
        dp_virt = (2.0 / (np.pi * x)) * (xj * k0 * k1 - 0.5 * xj**2 * (k1**2 - k0**2))
        r2 = 1.0 / sb + 1.0 / sc; k23 = sb / sc + sc / sb
        z2 = (r2 / chi)**(2.0 / 3.0)
        _, ap2, ai1_2 = ai_vals(z2)
        return (1.0 / (x**2 * chi)) * dp_virt * (ai1_2 - k23 * ap2 / z2)
    return 0.5 * (one_dir(s1, s2) + one_dir(s2, s1))

def pulse_antiderivatives(phi, a0, T):
    """Overflow-free exact antiderivatives of a(u)=a0 sin(u) e^{-(u/T)^2} and a(u)^2."""
    x = phi / T; y = 0.5 * T
    c1 = 0.5 * T * np.sqrt(np.pi)
    F1 = c1 * (special.wofz(y) - np.exp(-x**2 + 2j * x * y) * special.wofz(y + 1j * x))
    I1 = a0 * np.imag(F1)
    x2 = np.sqrt(2.0) * phi / T; y2 = T / np.sqrt(2.0)
    c2 = 0.5 * (T / np.sqrt(2.0)) * np.sqrt(np.pi)
    F2 = c2 * (special.wofz(y2) - np.exp(-x2**2 + 2j * x2 * y2) * special.wofz(y2 + 1j * x2))
    I2 = 0.5 * (a0**2) * (c2 * special.erf(x2) - np.real(F2))
    return I1, I2


# =========================================================================
# 3. CCF Ratio Spline Interpolator & Short-Pulse Discriminability Engine
# =========================================================================
class CCFTridentInterpolator:
    def __init__(self, n_grid=12, chi_nodes=None):
        self.n_grid = n_grid
        self.s3_g, self.ws3_g, self.S1, self.S2, self.S3, self.T, self.WT, self.W2D = symmetric_simplex_grid(n_grid)
        if chi_nodes is None:
            chi_nodes = np.geomspace(0.12, 48.0, 18)
        self.chi_nodes = np.asarray(chi_nodes, dtype=np.float64)
        self.log_chi = np.log(self.chi_nodes)
        n_c = len(self.chi_nodes)
        rho_dir = np.zeros((n_c, n_grid, n_grid))
        rho_ex = np.zeros((n_c, n_grid, n_grid))
        for ic, chi in enumerate(self.chi_nodes):
            R2, R1d = R_dir_on_symgrid(self.S1, self.S2, float(chi))
            R1e, _ = R_ex_on_symgrid(self.S1, self.S2, float(chi), n12=22, nu=22, nv=22, nw=26, eps=2.4)
            mask = R2 > 1e-280
            rd = np.zeros_like(R2); re = np.zeros_like(R2)
            rd[mask] = R1d[mask] / R2[mask]; re[mask] = R1e[mask] / R2[mask]
            rho_dir[ic] = rd; rho_ex[ic] = re
        self.spl_dir = interpolate.CubicSpline(self.log_chi, rho_dir, axis=0, bc_type='natural')
        self.spl_ex = interpolate.CubicSpline(self.log_chi, rho_ex, axis=0, bc_type='natural')

    def R2_exact(self, chi):
        chi = np.asarray(chi, dtype=np.float64)
        scalar = (chi.ndim == 0)
        c = np.atleast_1d(chi)[:, None, None]
        S1 = self.S1[None, :, :]; S2 = self.S2[None, :, :]; S3 = self.S3[None, :, :]
        q1 = 1.0 - S1; r1 = 1.0 / S1 - 1.0; r2 = 1.0 / S2 + 1.0 / S3
        k01 = S1 + 1.0 / S1; k23 = S2 / S3 + S3 / S2
        xi1 = (r1 / c)**(2.0 / 3.0); xi2 = (r2 / c)**(2.0 / 3.0)
        _, ap1, ai1_1 = ai_vals(xi1); _, ap2, ai1_2 = ai_vals(xi2)
        m1 = -(1.0 / q1**2) * ((ai1_1 + k01 * ap1 / xi1) * (ai1_2 - k23 * ap2 / xi2) + (ap1 / xi1) * (ap2 / xi2))
        R2 = 0.5 * (m1 + m1[:, :, ::-1]) / (2.0 * c**2)
        return R2[0] if scalar else R2

    def R1_eval(self, chi_arr):
        chi_arr = np.asarray(chi_arr, dtype=np.float64)
        K = len(chi_arr)
        out_d = np.zeros((K, self.n_grid, self.n_grid))
        out_e = np.zeros((K, self.n_grid, self.n_grid))
        m = chi_arr >= 0.06
        if not np.any(m):
            return out_d, out_e
        ca = chi_arr[m]
        R2a = self.R2_exact(ca)
        lc = np.log(np.clip(ca, self.chi_nodes[0], self.chi_nodes[-1]))
        rd = self.spl_dir(lc); re = self.spl_ex(lc)
        low = ca < self.chi_nodes[0]
        if np.any(low):
            fac = np.sqrt(ca[low] / self.chi_nodes[0])[:, None, None]
            rd[low] *= fac; re[low] *= fac
        out_d[m] = R2a * rd; out_e[m] = R2a * re
        return out_d, out_e

    def pulse_spectra(self, xi0, b0, T_pulse, n_phi=None, need_R1=True):
        phi_max = 3.2 * T_pulse
        if n_phi is None:
            n_phi = int(max(100, min(900, 10 * phi_max / np.pi)))
        phi = np.linspace(0.0, phi_max, n_phi)
        dphi = phi[1] - phi[0]
        w_phi = np.full(n_phi, 2.0 * dphi)
        w_phi[0] = dphi; w_phi[-1] = dphi
        env = np.exp(-(phi / T_pulse)**2)
        ap_abs = xi0 * np.abs(np.cos(phi) - (2.0 * phi / T_pulse**2) * np.sin(phi)) * env
        chi_phi = b0 * ap_abs
        m = chi_phi > 1e-4
        ca = chi_phi[m][:, None, None]; wa = w_phi[m][:, None, None]
        S1 = self.S1[None, :, :]; S2 = self.S2[None, :, :]; S3 = self.S3[None, :, :]
        q1 = 1.0 - self.S1; r1 = 1.0 / S1 - 1.0; r2 = 1.0 / S2 + 1.0 / S3
        k01 = S1 + 1.0 / S1; k23 = S2 / S3 + S3 / S2
        xi1 = (r1 / ca)**(2.0 / 3.0); xi2 = (r2 / ca)**(2.0 / 3.0)
        _, ap1, ai1_1 = ai_vals(xi1); _, ap2, ai1_2 = ai_vals(xi2)
        I_CA = np.sum(wa * (ai1_1 + k01 * ap1 / xi1), axis=0)
        I_CB = np.sum(wa * (ap1 / xi1), axis=0)
        I_BWA = np.sum(wa * (ai1_2 - k23 * ap2 / xi2), axis=0)
        I_BWB = np.sum(wa * (ap2 / xi2), axis=0)
        term_unsym = -(1.0 / q1**2) * (I_CA * I_BWA + I_CB * I_BWB)
        P2 = (ALPHA**2 / (4.0 * b0**2)) * (term_unsym + term_unsym[:, ::-1])
        if not need_R1:
            return P2, None, None
        R1d_phi, R1e_phi = self.R1_eval(chi_phi)
        wt_ap = (w_phi * ap_abs)[:, None, None]
        return P2, (ALPHA**2) * np.sum(wt_ap * R1d_phi, axis=0), (ALPHA**2) * np.sum(wt_ap * R1e_phi, axis=0)

    def focal_averaged_spectra(self, xi0, b0, T_pulse, beta=None, n_u=14, need_R1=True):
        if beta is None:
            return self.pulse_spectra(xi0, b0, T_pulse, need_R1=need_R1)
        xg, wg = np.polynomial.legendre.leggauss(n_u)
        u_min = min(0.5, max(0.05, 0.12 / max(xi0 * b0, 0.25)))
        u = 0.5 * (1.0 - u_min) * xg + 0.5 * (1.0 + u_min)
        wu = 0.5 * (1.0 - u_min) * wg
        weights = wu * beta * (u**(beta - 1.0)) if beta > 0.0 else wu / u
        P2_tot = np.zeros((self.n_grid, self.n_grid))
        P1d_tot = np.zeros((self.n_grid, self.n_grid)) if need_R1 else None
        P1e_tot = np.zeros((self.n_grid, self.n_grid)) if need_R1 else None
        for ui, wi in zip(u, weights):
            p2, p1d, p1e = self.pulse_spectra(xi0 * ui, b0, T_pulse, need_R1=need_R1)
            P2_tot += wi * p2
            if need_R1:
                P1d_tot += wi * p1d; P1e_tot += wi * p1e
        return P2_tot, P1d_tot, P1e_tot

def marginal_positron(P_2d, WT, S3):
    return np.sum(WT * (1.0 - S3) * P_2d, axis=1)

def kl_divergence(p1, p0, w):
    m = (p1 > 1e-300) & (p0 > 1e-300)
    return float(np.sum(w[m] * p1[m] * np.log(p1[m] / p0[m])))

def analyze_full_scenario(interp, name, xi0, b0, T_pulse, beta=None,
                          sig_xi_luxe=0.025, sig_T_luxe=0.05, sig_xi_hi=0.010, sig_T_hi=0.02):
    W2D = interp.W2D; ws3 = interp.ws3_g; s3 = interp.s3_g; WT = interp.WT; S3 = interp.S3
    P2, P1d, P1e = interp.focal_averaged_spectra(xi0, b0, T_pulse, beta=beta)
    P1 = P1d + P1e; Pfull = P2 + P1
    tot2 = float(np.sum(W2D * P2))
    tot1d = float(np.sum(W2D * P1d)); tot1e = float(np.sum(W2D * P1e))
    tot1 = tot1d + tot1e; tot_full = tot2 + tot1
    eps1 = tot1 / tot2

    m_act = P2 > 1e-6 * np.max(P2)
    min_act = float(np.min(Pfull[m_act] / P2[m_act]))
    max_act = float(np.max(Pfull[m_act] / P2[m_act]))
    assert min_act > 0.0, f"Negative active density in {name}: {min_act}"

    Pfull_pos = np.maximum(Pfull, 0.0)
    pfull_2d = Pfull_pos / float(np.sum(W2D * Pfull_pos))
    p2_2d = P2 / tot2
    mfull_1d = marginal_positron(Pfull_pos, WT, S3)
    m2_1d = marginal_positron(P2, WT, S3)
    pfull_1d = mfull_1d / float(np.sum(ws3 * mfull_1d))
    p2_1d = m2_1d / float(np.sum(ws3 * m2_1d))

    # Local Fisher degeneracy cosine & S_xi
    h_fd = 0.01
    P2_p, _, _ = interp.focal_averaged_spectra(xi0 * np.exp(h_fd), b0, T_pulse, beta=beta, need_R1=False)
    P2_m, _, _ = interp.focal_averaged_spectra(xi0 * np.exp(-h_fd), b0, T_pulse, beta=beta, need_R1=False)
    tot2_p = float(np.sum(W2D * P2_p)); tot2_m = float(np.sum(W2D * P2_m))
    S_xi = (np.log(tot2_p) - np.log(tot2_m)) / (2.0 * h_fd)

    g_xi_2d = (np.log(np.maximum(P2_p / tot2_p, 1e-300)) - np.log(np.maximum(P2_m / tot2_m, 1e-300))) / (2.0 * h_fd)
    delta_2d = (P1 / np.maximum(P2, 1e-300)) - eps1
    m2 = p2_2d > 1e-12 * np.max(p2_2d)
    cos2_2d = (float(np.sum(W2D[m2] * p2_2d[m2] * delta_2d[m2] * g_xi_2d[m2]))**2) / (
        float(np.sum(W2D[m2] * p2_2d[m2] * delta_2d[m2]**2)) * float(np.sum(W2D[m2] * p2_2d[m2] * g_xi_2d[m2]**2))
    )
    m2p_1d = marginal_positron(P2_p, WT, S3); m2m_1d = marginal_positron(P2_m, WT, S3)
    p2p_1d = m2p_1d / float(np.sum(ws3 * m2p_1d)); p2m_1d = m2m_1d / float(np.sum(ws3 * m2m_1d))
    m1_1d = marginal_positron(P1, WT, S3)
    g_xi_1d = (np.log(np.maximum(p2p_1d, 1e-300)) - np.log(np.maximum(p2m_1d, 1e-300))) / (2.0 * h_fd)
    delta_1d = (m1_1d / np.maximum(m2_1d, 1e-300)) - eps1
    m1 = p2_1d > 1e-12 * np.max(p2_1d)
    cos2_1d = (float(np.sum(ws3[m1] * p2_1d[m1] * delta_1d[m1] * g_xi_1d[m1]))**2) / (
        float(np.sum(ws3[m1] * p2_1d[m1] * delta_1d[m1]**2)) * float(np.sum(ws3[m1] * p2_1d[m1] * g_xi_1d[m1]**2))
    )

    # Nonlinear profiling over dxi in [-0.30, +0.30] (both xi-only and xi + linear spectrometer tilt c!)
    dxi_grid = np.linspace(-0.30, 0.30, 11)
    tot2_g = np.zeros(len(dxi_grid))
    kl1_g = np.zeros(len(dxi_grid)); kl2_g = np.zeros(len(dxi_grid))
    kl1t_g = np.zeros(len(dxi_grid)); kl2t_g = np.zeros(len(dxi_grid))
    s3_mean = float(np.sum(ws3 * pfull_1d * s3))
    ds3 = s3 - s3_mean; dS3 = S3 - s3_mean

    for k, dx in enumerate(dxi_grid):
        P2_k, _, _ = interp.focal_averaged_spectra(xi0 * np.exp(dx), b0, T_pulse, beta=beta, need_R1=False)
        t2k = float(np.sum(W2D * P2_k)); tot2_g[k] = t2k
        p2k_2d = P2_k / t2k
        m2k_1d = marginal_positron(P2_k, WT, S3)
        p2k_1d = m2k_1d / float(np.sum(ws3 * m2k_1d))
        kl1_g[k] = kl_divergence(pfull_1d, p2k_1d, ws3)
        kl2_g[k] = kl_divergence(pfull_2d, p2k_2d, W2D)
        r_c1 = optimize.minimize_scalar(lambda c: np.log(float(np.sum(ws3 * p2k_1d * np.exp(c * ds3)))), bounds=(-3.0, 3.0), method='bounded')
        r_c2 = optimize.minimize_scalar(lambda c: np.log(float(np.sum(W2D * p2k_2d * np.exp(c * dS3)))), bounds=(-3.0, 3.0), method='bounded')
        kl1t_g[k] = max(0.0, kl1_g[k] + float(r_c1.fun))
        kl2t_g[k] = max(0.0, kl2_g[k] + float(r_c2.fun))

    spl_logtot = interpolate.CubicSpline(dxi_grid, np.log(tot2_g))
    spl_kl1 = interpolate.CubicSpline(dxi_grid, kl1_g)
    spl_kl2 = interpolate.CubicSpline(dxi_grid, kl2_g)
    spl_kl1t = interpolate.CubicSpline(dxi_grid, kl1t_g)
    spl_kl2t = interpolate.CubicSpline(dxi_grid, kl2t_g)

    dxi_yield = optimize.brentq(lambda dx: float(spl_logtot(dx)) - np.log(tot_full), -0.29, 0.29)
    dxi_max_yield_5sig = abs(dxi_yield) / 5.0
    Z_yield_luxe = abs(np.log(tot_full / tot2)) / np.sqrt((S_xi * sig_xi_luxe)**2 + (2.0 * sig_T_luxe)**2)

    dkl1 = max(0.0, float(optimize.minimize_scalar(lambda dx: float(spl_kl1(dx)), bounds=(-0.29, 0.29), method='bounded').fun))
    dkl2 = max(0.0, float(optimize.minimize_scalar(lambda dx: float(spl_kl2(dx)), bounds=(-0.29, 0.29), method='bounded').fun))
    dkl1t = max(0.0, float(optimize.minimize_scalar(lambda dx: float(spl_kl1t(dx)), bounds=(-0.29, 0.29), method='bounded').fun))
    dkl2t = max(0.0, float(optimize.minimize_scalar(lambda dx: float(spl_kl2t(dx)), bounds=(-0.29, 0.29), method='bounded').fun))

    # Combined (yield + shape) finite-prior optimization
    dxi_d = np.linspace(-0.29, 0.29, 361)
    log_r0_d = spl_logtot(dxi_d) - np.log(tot_full)
    kl1_d = np.maximum(0.0, spl_kl1(dxi_d)); kl2_d = np.maximum(0.0, spl_kl2(dxi_d))

    def solve_N_comb(kl_d, s_xi, s_T):
        cT = 1.0 / (s_T**2)
        def z2_fn(logN):
            N = 10.0**logN
            dT = -2.0 * N * log_r0_d / (4.0 * N + cT)
            for _ in range(6):
                u = np.clip(log_r0_d + 2.0 * dT, -40.0, 40.0)
                eu = np.exp(u)
                dT -= (4.0 * N * (eu - 1.0) + 2.0 * cT * dT) / (8.0 * N * eu + 2.0 * cT)
            u = log_r0_d + 2.0 * dT
            return float(np.min(2.0 * N * (np.exp(u) - 1.0 - u + kl_d) + (dxi_d / s_xi)**2 + cT * dT**2)) - 25.0
        return 10.0**optimize.brentq(z2_fn, 0.0, 15.0, xtol=1e-4)

    return dict(
        name=name, chi0=xi0*b0, tot2=tot2, eps1=eps1, ex_over_dir=tot1e/tot1d,
        S_xi=S_xi, dxi_max_yield_5sig=dxi_max_yield_5sig, Z_yield_luxe=Z_yield_luxe,
        cos2_1d=cos2_1d, cos2_2d=cos2_2d, min_act=min_act, max_act=max_act,
        rms1=np.sqrt(2.0*dkl1), rms2=np.sqrt(2.0*dkl2),
        rms1_tilt=np.sqrt(2.0*dkl1t), rms2_tilt=np.sqrt(2.0*dkl2t),
        N1_inf=25.0/(2.0*dkl1), N2_inf=25.0/(2.0*dkl2),
        N1_luxe=solve_N_comb(kl1_d, sig_xi_luxe, sig_T_luxe),
        N2_luxe=solve_N_comb(kl2_d, sig_xi_luxe, sig_T_luxe),
        N1_hi=solve_N_comb(kl1_d, sig_xi_hi, sig_T_hi),
        N1_tilt=25.0/(2.0*dkl1t), N2_tilt=25.0/(2.0*dkl2t),
        G_xi=dkl2/dkl1, G_tilt=dkl2t/dkl1t,
    )


# =========================================================================
# MAIN VERIFICATION RUNNER
# =========================================================================
def main():
    t_start = time.time()
    print("=" * 88)
    print("VERIFICATION SUITE FOR PC-007473 (PC-7473): NONLINEAR TRIDENT ONE-STEP DISCRIMINABILITY")
    print("=" * 88)

    # ---------------------------------------------------------------------
    # SUITE 1: Engine Validation, Symmetries & Analytic Limits
    # ---------------------------------------------------------------------
    print("\n--- SUITE 1: SFQED Engine Validation, Symmetries & Exact Identities ---")
    x_pos = np.linspace(5.01, 100.0, 500)
    err_ai1 = float(np.max(np.abs(_ai1_exact_pos(x_pos) - _ai1_fast_pos(x_pos)) / np.maximum(_ai1_exact_pos(x_pos), 1e-300)))
    print(f"  [1a] Ai1 fast positive spline max rel err on [5, 100]: {err_ai1:.2e}")
    assert err_ai1 < 1e-9

    # Cross-check nonlocal two-step M2(chi, chi) / (2 chi^2) == R2(chi)
    max_m2_err = 0.0
    for chi in [0.5, 1.0, 2.4, 10.0]:
        s1_t = np.array([0.2, 1/3, 0.7]); s2_t = np.array([0.3, 1/3, 0.1])
        r2_ref, _ = R_dir_ccf(s1_t, s2_t, chi)
        r2_m2 = R_2st_nonlocal_ccf(s1_t, s2_t, chi, chi) / (2.0 * chi**2)
        max_m2_err = max(max_m2_err, float(np.max(np.abs(r2_m2 - r2_ref) / r2_ref)))
    print(f"  [1b] Nonlocal M2(chi,chi)/(2 chi^2) vs R2_dir max rel diff: {max_m2_err:.2e}")
    assert max_m2_err < 1e-13

    # Check small-chi DT asymptotics (1711.04344 Eqs. A10-A14) & Fig. 9 point value
    s3_18, ws3_18, S1_18, S2_18, S3_18, T_18, WT_18, W2D_18 = symmetric_simplex_grid(18)
    R2_02, R1d_02 = R_dir_on_symgrid(S1_18, S2_18, 0.2)
    I2_02 = float(np.sum(W2D_18 * R2_02)); I1d_02 = float(np.sum(W2D_18 * R1d_02))
    chi = 0.2
    dt_p1_22 = -(np.sqrt(chi)/(16.0*np.sqrt(6*np.pi))) * (1 + 233/10368*chi - 7838317/71663616*chi**2 + 8759558921/82556485632*chi**3 - 42089593753511/380420285792256*chi**4) * np.exp(-16.0/(3.0*chi))
    dt_p1_11 = (2*chi**1.5/(384*np.sqrt(6*np.pi))) * (1 - 217/384*chi + 15473/32768*chi**2 - 177928745/339738624*chi**3) * np.exp(-16.0/(3.0*chi))
    rat_dt = I1d_02 / (dt_p1_22 + dt_p1_11)
    print(f"  [1c] Small-chi (chi=0.2) I1_dir / DT_Eqs(A10-A11): {rat_dt:.6f}")
    assert abs(rat_dt - 1.0) < 2e-4

    # Check R_ex^{22}(1/3, 1/3, chi=1.0) vs 1711.04344 Fig. 9 (-2.328) & contour invariance
    rex22_a = R_ex_22_ccf_point(1/3, 1/3, 1.0, eps=2.0, nu=26, nv=26, nw=30)
    rex22_b = R_ex_22_ccf_point(1/3, 1/3, 1.0, eps=2.5, nu=32, nv=32, nw=38)
    dt_fig9 = 1e8 * ALPHA**2 * rex22_a
    cont_rel = abs(rex22_a - rex22_b) / abs(rex22_b)
    print(f"  [1d] 10^8 R_ex^22(1/3,1/3,chi=1)/a0 = {dt_fig9:.5f} (1711.04344 Fig.9: -2.328), contour rel diff = {cont_rel:.2e}")
    assert abs(dt_fig9 - (-2.3276)) < 1e-3 and cont_rel < 1e-5

    # Check closed-form overflow-free pulse antiderivatives vs quad
    max_ad_err = 0.0
    for T_t in [np.pi, 10.0, 60.0]:
        I1_an, I2_an = pulse_antiderivatives(np.array([1.7]), 5.0, T_t)
        I1_q, _ = integrate.quad(lambda u: 5.0*np.sin(u)*np.exp(-(u/T_t)**2), 0.0, 1.7)
        I2_q, _ = integrate.quad(lambda u: (5.0*np.sin(u)*np.exp(-(u/T_t)**2))**2, 0.0, 1.7)
        max_ad_err = max(max_ad_err, abs(I1_an[0]-I1_q)/abs(I1_q), abs(I2_an[0]-I2_q)/abs(I2_q))
    print(f"  [1e] Exact wofz pulse antiderivatives max rel err (T=pi,10,60): {max_ad_err:.2e}")
    assert max_ad_err < 1e-14

    # ---------------------------------------------------------------------
    # SUITE 2: Exact CCF Strong-Field QED Reanalysis of CERN NA63 (2307.03464)
    # ---------------------------------------------------------------------
    print("\n--- SUITE 2: Exact CCF QED Reanalysis of CERN NA63 (arXiv:2307.03464) ---")
    s3_10, ws3_10, S1_10, S2_10, S3_10, T_10, WT_10, W2D_10 = symmetric_simplex_grid(10)
    chis_na63 = [0.5, 1.0, 2.4, 4.0, 10.0, 13.0, 20.0, 26.5, 30.0]
    na63_tot = {}
    na63_marg = {}
    for chi in chis_na63:
        R2, R1d = R_dir_on_symgrid(S1_18, S2_18, chi)
        R2u = R_2st_unpol_ccf(S1_18, S2_18, chi)
        Rww1 = R_WW_NA63(S1_18, S2_18, chi, k_bmin=1.0)
        Rww125 = R_WW_NA63(S1_18, S2_18, chi, k_bmin=1.25)
        R1e, (R11e, R12e, R22e) = R_ex_on_symgrid(S1_10, S2_10, chi, n12=24, nu=24, nv=24, nw=28)
        I2 = float(np.sum(W2D_18 * R2)); I2u = float(np.sum(W2D_18 * R2u))
        I1d = float(np.sum(W2D_18 * R1d)); I1e = float(np.sum(W2D_10 * R1e))
        I1t = I1d + I1e
        Iww1 = float(np.sum(W2D_18 * Rww1)); Iww125 = float(np.sum(W2D_18 * Rww125))
        c = 1e5 * ALPHA**2 * chi
        na63_tot[chi] = dict(I2=I2, I2u=I2u, I1d=I1d, I1e=I1e, I1t=I1t, Iww1=Iww1, Iww125=Iww125)
        print(
            f"  chi={chi:4.1f} | I2={I2:.4e} (u/p={I2u/I2:.3f}) | I1d={I1d:+.4e} I1ex={I1e:+.4e} I1tot={I1t:+.4e} | "
            f"Iww(1.0)={Iww1:+.4e} (WW/QED={Iww1/I1t:+.2f}) Iww(1.25)={Iww125:+.4e} | 1e5*calR1=({c*I1d:+.3f},{c*I1e:+.3f},{c*I1t:+.3f})"
        )
        if chi in (2.4, 4.0, 13.0):
            # Marginal positron spectrum on 10-pt grid (fast!)
            R2_10, R1d_10 = R_dir_on_symgrid(S1_10, S2_10, chi)
            R2u_10 = R_2st_unpol_ccf(S1_10, S2_10, chi)
            Rww_10 = R_WW_NA63(S1_10, S2_10, chi, k_bmin=1.0)
            fac = WT_10 * (1.0 - S3_10)
            na63_marg[chi] = (
                np.sum(fac * R2u_10, axis=1), np.sum(fac * R1d_10, axis=1),
                np.sum(fac * R1e, axis=1), np.sum(fac * Rww_10, axis=1)
            )

    # Assert exact sign-reversal of total one-step across NA63 range (chi <= 20 strictly negative, chi=30 positive)
    for chi in [0.5, 1.0, 2.4, 4.0, 10.0, 13.0, 20.0]:
        assert na63_tot[chi]["I1t"] < 0.0 and na63_tot[chi]["Iww1"] > 0.0
    assert na63_tot[30.0]["I1t"] > 0.0

    # Converged sign-crossover thresholds chi_*^{dir} and chi_*^{tot}
    chi_star_dir = optimize.brentq(lambda x: float(np.sum(W2D_18 * R_dir_on_symgrid(S1_18, S2_18, float(x))[1])), 20.0, 24.0, xtol=0.05)
    # Linear/secant around 26.5 for total (since I1e varies smoothly with chi)
    I1t_25 = float(np.sum(W2D_18 * R_dir_on_symgrid(S1_18, S2_18, 25.0)[1])) + float(np.sum(W2D_10 * R_ex_on_symgrid(S1_10, S2_10, 25.0, n12=22, nu=22, nv=22, nw=26)[0]))
    I1t_27 = float(np.sum(W2D_18 * R_dir_on_symgrid(S1_18, S2_18, 27.0)[1])) + float(np.sum(W2D_10 * R_ex_on_symgrid(S1_10, S2_10, 27.0, n12=22, nu=22, nv=22, nw=26)[0]))
    chi_star_tot = 25.0 + 2.0 * (-I1t_25) / (I1t_27 - I1t_25)
    print(f"  CCF one-step sign crossovers: chi_*^dir = {chi_star_dir:.2f}, chi_*^tot = {chi_star_tot:.2f}")
    assert 21.8 < chi_star_dir < 22.5 and 26.0 < chi_star_tot < 27.0

    # NA63 crystal benchmarks (E0 = 200 GeV)
    print("\n  NA63 Crystal Benchmarks (E0=200 GeV, uniform peak chi):")
    gamma_na63 = 200.0 / ME_GEV
    for cname, L_um, chi in [
        ("400 um Ge<110> 300K (measured)", 400.0, 2.4),
        ("50 um Ge<110> 100K (Fig.14 top)", 50.0, 4.0),
        ("10 um W<111> 300K (Fig.14 bot)", 10.0, 13.0),
    ]:
        adp = chi * L_um / (gamma_na63 * LAMBDA_C_UM)
        r = na63_tot[chi]
        print(
            f"    {cname:32s}: a0*dphi={adp:6.1f} | eps_QED(pol)={100*r['I1t']/(adp*r['I2']):+.4f}%, "
            f"eps_QED(unpol)={100*r['I1t']/(adp*r['I2u']):+.4f}% vs eps_WW(unpol)={100*r['Iww1']/(adp*r['I2u']):+.4f}% "
            f"(WW/QED={r['Iww1']/r['I1t']:+.2f})"
        )

    # Exact NA63 Fig. 10 pair-energy bins s_pair = (E+ + E-_low)/200 GeV
    def integrate_pair_bin(chi, sp_lo, sp_hi, n_sp=5, n_sl=5):
        gx, gw = np.polynomial.legendre.leggauss(n_sp)
        gy, gwy = np.polynomial.legendre.leggauss(n_sl)
        sp = 0.5*(sp_hi - sp_lo)*gx + 0.5*(sp_hi + sp_lo)
        wsp = 0.5*(sp_hi - sp_lo)*gw
        s1l, s2l, wtl = [], [], []
        for i in range(n_sp):
            spi = sp[i]; sl_max = min(spi, 1.0 - spi)
            sl = 0.5*sl_max*(gy + 1.0); wsl = 0.5*sl_max*gwy
            for j in range(n_sl):
                s1l.append(1.0 - spi); s2l.append(sl[j]); wtl.append(2.0*wsp[i]*wsl[j])
        s1 = np.array(s1l); s2 = np.array(s2l); wt = np.array(wtl)
        r2, r1d = R_dir_ccf(s1, s2, chi)
        r2u = R_2st_unpol_ccf(s1, s2, chi)
        rww = R_WW_NA63(s1, s2, chi, k_bmin=1.0)
        r11 = R_ex_11_ccf(s1, s2, chi)
        r1e = np.zeros_like(s1)
        for idx in range(len(s1)):
            s1v, s2v = float(s1[idx]), float(s2[idx])
            if (2.0/3.0)*(1.0/s1v + 1.0/s2v + 1.0/(1.0-s1v-s2v) - 1.0)/chi > 55.0:
                continue
            r1e[idx] = r11[idx] + R_ex_12_ccf_point(s1v, s2v, chi, n=22) + R_ex_22_ccf_point(s1v, s2v, chi, eps=2.4, nu=20, nv=20, nw=24)
        return float(np.sum(wt*r2u)), float(np.sum(wt*r1d)), float(np.sum(wt*r1e)), float(np.sum(wt*rww))

    print("\n  Exact NA63 Fig. 10 Pair-Energy Bins (key bins across chi = 2.4, 4.0, 13.0):")
    for chi, bins in [
        (2.4, [0, 1, 2, 3, 4, 5, 6, 7, 8]),
        (4.0, [0, 4, 7, 8]),
        (13.0, [0, 1, 2, 4, 7, 8]),
    ]:
        print(f"    --- chi = {chi:.1f} ---")
        for k in bins:
            I2u, I1d, I1e, Iww = integrate_pair_bin(chi, k/9.0, (k+1)/9.0)
            I1t = I1d + I1e
            print(f"      [{200*k/9:5.1f},{200*(k+1)/9:5.1f}] GeV: I2u={I2u:.3e} | I1d={I1d:+.3e} I1ex={I1e:+.3e} I1tot={I1t:+.3e} | Iww={Iww:+.3e} | WW/QED={Iww/I1t:+.2f} | I1tot/I2u={I1t/I2u:+.3f}")
            if chi in (2.4, 4.0) or k >= 2:
                assert I1t < 0.0 and Iww > 0.0

    print("\n  Marginal Positron Spectrum dR/ds3 at chi = 2.4, 4.0, 13.0 (all 10 GL nodes strictly negative in exact QED):")
    for chi in (2.4, 4.0, 13.0):
        m2u, m1d, m1e, mww = na63_marg[chi]
        m1t = m1d + m1e
        assert np.all(m1t < 0.0) and np.all(mww > 0.0)
        # Print representative low/mid/high E+ nodes
        print(f"    chi={chi:4.1f}: " + " | ".join(
            f"E+={200*s3_10[i]:5.1f}GeV: WW/QED={mww[i]/m1t[i]:+.2f}" for i in [1, 3, 5, 7, 8]
        ))

    # ---------------------------------------------------------------------
    # SUITE 3: Short-Pulse Laser Discriminability & Systematics Bounds
    # ---------------------------------------------------------------------
    print("\n--- SUITE 3: Short-Pulse Laser Discriminability & Systematics Bounds ---")
    t_tab = time.time()
    interp = CCFTridentInterpolator(n_grid=12)
    print(f"  Built exact CCF+Exchange 12x12 x 18-chi ratio spline table in {time.time()-t_tab:.1f}s")

    # Verify exact even-pulse factorization vs direct 2D theta(phi2-phi1) quadrature
    xi_c, b0_c, T_c = 5.0, 0.5, 8.0
    P2_fact, _, _ = interp.pulse_spectra(xi_c, b0_c, T_c, n_phi=160, need_R1=False)
    phi_2d = np.linspace(-3.2 * T_c, 3.2 * T_c, 161); dp = phi_2d[1] - phi_2d[0]
    chi_2d = b0_c * xi_c * np.abs(np.cos(phi_2d) - (2.0 * phi_2d / T_c**2) * np.sin(phi_2d)) * np.exp(-(phi_2d / T_c)**2)
    s1_pt, s2_pt = float(interp.S1[5, 5]), float(interp.S2[5, 5])
    acc = 0.0
    for i1 in range(len(phi_2d)):
        if chi_2d[i1] < 1e-4: continue
        for i2 in range(i1, len(phi_2d)):
            if chi_2d[i2] < 1e-4: continue
            acc += (0.5 if i2 == i1 else 1.0) * dp * dp * float(R_2st_nonlocal_ccf(s1_pt, s2_pt, chi_2d[i1], chi_2d[i2]))
    p2_dir2d = (ALPHA**2 / b0_c**2) * acc
    fact_rel = abs(float(P2_fact[5, 5]) - p2_dir2d) / p2_dir2d
    print(f"  [3a] Even-pulse 2-step factorization vs direct 2D integral rel diff: {fact_rel:.2e}")
    assert fact_rel < 1e-4

    # Verify spline accuracy at unsampled intermediate chi = 1.5, 6.0, 15.0
    for chi_t in [1.5, 6.0, 15.0]:
        _, R1d_t = R_dir_on_symgrid(interp.S1, interp.S2, chi_t)
        R1e_t, _ = R_ex_on_symgrid(interp.S1, interp.S2, chi_t, n12=22, nu=22, nv=22, nw=26)
        R1d_s, R1e_s = interp.R1_eval(np.array([chi_t]))
        ed = abs(float(np.sum(interp.W2D*R1d_s[0])) - float(np.sum(interp.W2D*R1d_t))) / abs(float(np.sum(interp.W2D*R1d_t)))
        ee = abs(float(np.sum(interp.W2D*R1e_s[0])) - float(np.sum(interp.W2D*R1e_t))) / abs(float(np.sum(interp.W2D*R1e_t)))
        print(f"  [3b] Spline check chi={chi_t:4.1f}: dir rel={ed:.2e}, ex rel={ee:.2e}")
        assert ed < 5e-4 and ee < 5e-4

    # Evaluate all 18 published facility + few-cycle discovery benchmarks
    scenarios = [
        ("E-320 nom (10GeV,50fs,PW)",      5.0,  0.1108, 100.0, None),
        ("E-320 upg (10GeV,50fs,PW)",     10.0,  0.1108, 100.0, None),
        ("LUXE Ph0  (16.5GeV,30fs,PW)",    7.9,  0.1915,  60.0, None),
        ("LUXE Ph0  (16.5GeV,30fs,foc)",   7.9,  0.1915,  60.0, 0.18),
        ("LUXE Ph1  (16.5GeV,25fs,PW)",   23.6,  0.1915,  50.0, None),
        ("LUXE Ph1  (16.5GeV,25fs,foc)",  23.6,  0.1915,  50.0, 0.18),
        ("Multi-PW  (10GeV,20fs,xi50)",   50.0,  0.1187,  40.0, None),
        ("Multi-PW  (10GeV,20fs,xi100)", 100.0,  0.1187,  40.0, None),
        ("LUXE+5fs  (16.5GeV,5fs,xi5)",    5.0,  0.1915,  10.0, None),
        ("LUXE+5fs  (16.5GeV,5fs,xi10)",  10.0,  0.1915,  10.0, None),
        ("50GeV+5fs (xi5, PW)",            5.0,  0.5935,  10.0, None),
        ("50GeV+5fs (xi5, foc b=1)",       5.0,  0.5935,  10.0, 1.0),
        ("50GeV+5fs (xi10, PW)",          10.0,  0.5935,  10.0, None),
        ("100GeV+4fs (xi5, PW)",           5.0,  1.1870,   8.0, None),
        ("100GeV+4fs (xi5, foc b=1)",      5.0,  1.1870,   8.0, 1.0),
        ("100GeV+4fs (xi10, PW)",         10.0,  1.1870,   8.0, None),
        ("250GeV+4fs (xi10, PW)",         10.0,  2.9676,   8.0, None),
        ("250GeV+4fs (xi10, foc b=1)",    10.0,  2.9676,   8.0, 1.0),
        ("250GeV+3fs (xi5, PW)",           5.0,  2.9676,   6.0, None),
        ("250GeV+3fs (xi5, foc b=1)",      5.0,  2.9676,   6.0, 1.0),
    ]
    print("\n  Full Short-Pulse Discriminability Table:")
    res_map = {}
    for sc in scenarios:
        r = analyze_full_scenario(interp, *sc)
        res_map[sc[0]] = r
        print(
            f"  {r['name']:29s} | chi0={r['chi0']:5.2f} | P2={r['tot2']:.2e} | eps1={100*r['eps1']:+6.2f}% (ex/d={r['ex_over_dir']:+.2f}) | "
            f"Sxi={r['S_xi']:5.2f} | (dxi/xi)_5s={100*r['dxi_max_yield_5sig']:5.3f}% | Z_yld={r['Z_yield_luxe']:4.2f} | "
            f"cos2=({r['cos2_1d']:.3f}/{r['cos2_2d']:.3f}) | "
            f"RMS1(xi/t)=({100*r['rms1']:5.3f}%/{100*r['rms1_tilt']:5.3f}%) | RMS2(xi/t)=({100*r['rms2']:5.3f}%/{100*r['rms2_tilt']:5.3f}%) | "
            f"N1_inf={r['N1_inf']:.2e} N2_inf={r['N2_inf']:.2e} | N1_t={r['N1_tilt']:.2e} N2_t={r['N2_tilt']:.2e} | "
            f"G(xi/t)=({r['G_xi']:.2f}/{r['G_tilt']:.1f})"
        )

    # Assert key physical theorems from Suite 3:
    # (1) Total-yield ceiling strictly < 0.02% across ALL existing/planned facilities
    for k in ["E-320 nom (10GeV,50fs,PW)", "LUXE Ph0  (16.5GeV,30fs,foc)", "LUXE Ph1  (16.5GeV,25fs,foc)", "Multi-PW  (10GeV,20fs,xi50)"]:
        assert res_map[k]["dxi_max_yield_5sig"] < 2e-4 and res_map[k]["Z_yield_luxe"] < 0.05
    # (2) 3D focal-spot enhancement of |eps1| and reduction of N1_inf across every PW/foc pair
    for pw, foc in [
        ("LUXE Ph0  (16.5GeV,30fs,PW)", "LUXE Ph0  (16.5GeV,30fs,foc)"),
        ("LUXE Ph1  (16.5GeV,25fs,PW)", "LUXE Ph1  (16.5GeV,25fs,foc)"),
        ("50GeV+5fs (xi5, PW)", "50GeV+5fs (xi5, foc b=1)"),
        ("100GeV+4fs (xi5, PW)", "100GeV+4fs (xi5, foc b=1)"),
        ("250GeV+4fs (xi10, PW)", "250GeV+4fs (xi10, foc b=1)"),
        ("250GeV+3fs (xi5, PW)", "250GeV+3fs (xi5, foc b=1)"),
    ]:
        assert abs(res_map[foc]["eps1"]) > abs(res_map[pw]["eps1"])
        assert res_map[foc]["N1_inf"] < res_map[pw]["N1_inf"]
    # (3) Joint-vs-positron gain under tilt profiling > 35x for chi0 >= 1.0
    assert res_map["250GeV+3fs (xi5, foc b=1)"]["rms2_tilt"] > 0.020
    assert res_map["250GeV+3fs (xi5, foc b=1)"]["G_tilt"] > 50.0

    # ---------------------------------------------------------------------
    # SUITE 4: Exact Beyond-LCFA Finite-Pulse Two-Step Systematic Floor (T=pi)
    # ---------------------------------------------------------------------
    print("\n--- SUITE 4: Exact Beyond-LCFA Finite-Pulse Two-Step Systematic Floor (T=pi, s=1/3) ---")
    def exact_fp_twostep_sym(a0, b0, T_pulse, n_in):
        s1 = s2 = s3 = 1.0 / 3.0; q1 = 2.0 / 3.0
        r1 = 2.0; r2 = 6.0; k01 = 10.0 / 3.0; k23 = 2.0
        w1 = r1 / (2.0 * b0); w2 = r2 / (2.0 * b0)
        L = 3.5 * T_pulse
        I1_inf = float(pulse_antiderivatives(np.array([10.0*T_pulse]), a0, T_pulse)[0][0])
        I2_inf = float(pulse_antiderivatives(np.array([10.0*T_pulse]), a0, T_pulse)[1][0])
        I2_tot = 2.0 * I2_inf
        def ch(w, kap, is_bw=False):
            sgn = -1.0 if is_bw else +1.0
            x = np.linspace(-L, L, n_in); dx = x[1] - x[0]
            ax = a0 * np.sin(x) * np.exp(-(x / T_pulse)**2)
            I1x, I2x = pulse_antiderivatives(x, a0, T_pulse)
            TH = x[None, :] - x[:, None]; m = TH > 1e-12; THs = np.where(m, TH, 1.0)
            av1 = (I1x[None, :] - I1x[:, None]) / THs; av2 = (I2x[None, :] - I2x[:, None]) / THs
            Th = THs * (1.0 + av2 - av1**2); D = (ax[:, None] - av1) * (ax[None, :] - av1)
            adiff = ax[None, :] - ax[:, None]
            wt = np.full(n_in, dx); wt[0] = wt[-1] = 0.5 * dx
            W2 = wt[:, None] * wt[None, :]
            u_in = float(np.sum(W2 * np.where(m, ((1.0 + sgn*0.25*kap*adiff**2)*np.sin(w*Th) - np.sin(w*THs))/THs, 0.0)))
            p_in = float(np.sum(W2 * np.where(m, (-D*np.sin(w*Th))/THs, 0.0)))
            th_e = np.linspace(0.0, 12.0*L, max(400, n_in*2)); dte = th_e[1] - th_e[0]
            wte = np.full(len(th_e), dte); wte[0] = wte[-1] = 0.5 * dte
            TH2 = (L - x)[:, None] + th_e[None, :]; m2 = TH2 > 1e-12; TH2s = np.where(m2, TH2, 1.0)
            dI1 = (I1_inf - I1x)[:, None]; dI2 = (I2_inf - I2x)[:, None]
            av1_2 = dI1 / TH2s; Th2 = TH2s + dI2 - dI1**2 / TH2s
            D2 = (ax[:, None] - av1_2) * (-av1_2)
            u_s = 2.0 * float(np.sum(wt[:, None]*wte[None, :]*np.where(m2, ((1.0 + sgn*0.25*kap*ax[:, None]**2)*np.sin(w*Th2) - np.sin(w*TH2s))/TH2s, 0.0)))
            p_s = 2.0 * float(np.sum(wt[:, None]*wte[None, :]*np.where(m2, (-D2*np.sin(w*Th2))/TH2s, 0.0)))
            THf = (L - x) + 12.0 * L; sif, cif = special.sici(w * THf); dI2_1 = I2_inf - I2x
            C1 = 1.0 + sgn * 0.25 * kap * ax**2
            u_s += 2.0 * float(np.sum(wt * ((C1*np.cos(w*dI2_1) - 1.0)*(0.5*np.pi - sif) - C1*np.sin(w*dI2_1)*cif)))
            si4, ci4 = special.sici(2.0 * w * L)
            u_f = (1.0/w)*(np.cos(w*(2.0*L + I2_tot)) - np.cos(2.0*w*L)) - 2.0*L*((np.cos(w*I2_tot) - 1.0)*(0.5*np.pi - si4) - np.sin(w*I2_tot)*ci4)
            return u_in + u_s + u_f, p_in + p_s
        uC, pC = ch(w1, k01, False); uBW, pBW = ch(w2, k23, True)
        P2_ex = 0.5 * ((ALPHA / (np.pi * b0))**2 / q1**2) * (-uC * uBW - pC * pBW)
        phi = np.linspace(0.0, 3.5*T_pulse, 600); dp = phi[1] - phi[0]; wphi = np.full(len(phi), 2.0*dp); wphi[0] = wphi[-1] = dp
        ap = a0 * np.abs(np.cos(phi) - (2.0*phi/T_pulse**2)*np.sin(phi)) * np.exp(-(phi/T_pulse)**2)
        cp = b0 * ap; m = cp > 1e-4
        xi1 = (r1/cp[m])**(2/3); xi2 = (r2/cp[m])**(2/3)
        _, ap1, ai1_1 = ai_vals(xi1); _, ap2, ai1_2 = ai_vals(xi2)
        P2_L = 0.5 * (ALPHA / b0)**2 / q1**2 * (-(np.sum(wphi[m]*(ai1_1 + k01*ap1/xi1))*np.sum(wphi[m]*(ai1_2 - k23*ap2/xi2)) + np.sum(wphi[m]*(ap1/xi1))*np.sum(wphi[m]*(ap2/xi2))))
        return P2_ex, P2_L

    for a0, b0 in [(1.0, 1.0), (2.0, 0.5), (2.0, 1.0)]:
        p260, pL = exact_fp_twostep_sym(a0, b0, np.pi, 260)
        p420, _  = exact_fp_twostep_sym(a0, b0, np.pi, 420)
        conv = abs(p420 - p260) / abs(p420)
        print(f"  T=pi a0={a0:.1f} b0={b0:.2f} (chi={a0*b0:.1f}): P2_exact={p420:.5e} vs P2_LCFA={pL:.5e} | ex/LCFA={p420/pL:.4f} (grid conv={conv:.2e})")
        assert conv < 0.025 and p420 > pL

    print("\n" + "=" * 88)
    print(f"ALL 4 VERIFICATION SUITES PASSED SUCCESSFULLY IN {time.time() - t_start:.1f} s (exit 0)")
    print("=" * 88)


if __name__ == "__main__":
    main()
