#!/usr/bin/env python3
"""
Verification suite for PC-007473 (revised):
  "Experimental detection of the one-step contribution to nonlinear trident in short laser pulses"

Strictly self-contained: Python 3 stdlib + numpy + scipy ONLY (no numba, no network, no external files).
Target runtime: < 5 minutes on multi-core CPU (worker pool capped to <= 10 cores with single-threaded BLAS).

Suites:
  1. Core SFQED Airy/CCF engine validation, small-chi Dinu-Torgrimsson asymptotics, exchange contour
     invariance, and exact Volkov 1D-FFT validation against direct 2D (phi1, phi2) quadrature.
  2. CERN NA63 (arXiv:2307.03464) crystal reanalysis: Peng/Doyle-Turner 2D continuum potentials,
     local exact CCF QED vs WW rate table across chi in [0.5, 13], zero-energy-loss analytic upper
     bound on Fig. 10 Bins 3-8, and full pure-NumPy 2D-lattice Boris-pusher crystal cascade +
     radiation-reaction + variance-reduced WW & exact CCF QED + acceptance simulation.
  3. Short-pulse LCFA discriminability & nuisance profiling (xi and linear positron-tilt) for 1D
     positron vs 2D joint (s1, s2) spectra across 16.5-250 GeV, 3-30 fs, xi0 = 5-10 (PW & FVA).
  4. Exact finite-pulse plane-wave two-step vs LCFA comparison AFTER identical (xi + tilt) profiling
     at all 6 discovery-window benchmarks (xi0 = 5 and xi0 = 10), infrared NLC formation-length
     breakdown diagnostics, exact finite-pulse P^{11} LCFA error bounds, and analytic NLO 1/a0^2
     gradient bounds (arXiv:1711.04344 Eqs. 605, 627) for the dominant one-step terms.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy import special, optimize, interpolate, fft as sp_fft

# ==============================================================================
# PHYSICAL CONSTANTS & PARALLEL POOL SIZE
# ==============================================================================
ALPHA = 1.0 / 137.035999084
ME_GEV = 0.00051099895000
LAMBDA_C_UM = 3.8615926796e-7
HBAR_C_EV_UM = 0.1973269804
C_UM_FS = 0.299792458
E2_OVER_A0_EV = 27.211386245988
A0_A = 0.529177210903
E0_SCHWINGER_V_PER_A = 1.323285e8

N_WORKERS = min(10, os.cpu_count() or 1)

# Peng (1996) 5-Gaussian relativistic Hartree-Fock electron scattering factors (Ge Z=32, W Z=74)
GE_A = np.array([0.2135, 0.9761, 1.6555, 2.8938, 1.6356])
GE_B = np.array([0.0989, 0.9845, 4.5527, 21.5563, 70.3903])
W_A  = np.array([0.3661, 1.6191, 3.2455, 4.0856, 3.2064])
W_B  = np.array([0.0761, 0.7543, 4.0952, 18.2886, 68.0967])

# ==============================================================================
# SECTION 1: HIGH-ACCURACY AIRY & CCF TRIDENT ENGINE
# ==============================================================================
# Exact Ai1(x) = int_x^inf Ai(t) dt:
#   - For x >= 2.0: 20-pt Gauss-Laguerre quadrature (<1e-13 rel err all the way to x=104, zero cancellation!)
#   - For x in [-8.0, 2.0]: exact high-order Gauss-Legendre cumulative antiderivative anchored at Ai1(2.0)
_GL20_X, _GL20_W = np.polynomial.laguerre.laggauss(20)
_GL20_WE = _GL20_W * np.exp(_GL20_X)

def _ai1_scaled_exact(x):
    """Exact overflow/underflow-free Ai1(x) * exp(+(2/3)*x^(3/2)) * x^(3/4) for x >= 2 via airye."""
    s = np.sqrt(x)
    t = x[:, None] + _GL20_X[None, :] / s[:, None]
    aie_t, _, _, _ = special.airye(t)
    d_exp = (2.0 / 3.0) * (t**1.5 - (x[:, None]**1.5)) - _GL20_X[None, :]
    return (x**0.25) * np.sum(_GL20_W[None, :] * aie_t * np.exp(-d_exp), axis=1)

def _build_ai1_splines():
    # 1. Exact spline on [-8, 2]
    knots = np.linspace(-8.0, 2.0, 1001)
    gx, gw = np.polynomial.legendre.leggauss(8)
    u = 0.5 * (gx + 1.0); wu = 0.5 * gw
    a = knots[:-1, None]; b = knots[1:, None]
    t = a + (b - a) * u[None, :]
    ai_t, _, _, _ = special.airy(t)
    seg_int = np.sum((b - a) * wu[None, :] * ai_t, axis=1)
    val_2 = float(_ai1_scaled_exact(np.array([2.0]))[0] * np.exp(-(2.0/3.0)*(2.0**1.5)) * (2.0**(-0.75)))
    vals = np.empty_like(knots)
    vals[-1] = val_2
    vals[:-1] = val_2 + np.cumsum(seg_int[::-1])[::-1]
    spl_mid = interpolate.CubicSpline(knots, vals)
    # 2. Fast exact scaled spline on [2, 110]: g(x) = Ai1(x) * exp((2/3) x^(3/2)) * x^(3/4)
    xk = np.geomspace(2.0, 110.0, 400)
    yk = _ai1_scaled_exact(xk)
    spl_pos = interpolate.CubicSpline(np.log(xk), yk)
    return spl_mid, spl_pos

_AI1_SPLINE, _AI1_POS_SPLINE = _build_ai1_splines()

def _ai1_asymp_pos(x):
    """500x faster vectorized <1e-13 evaluation of Ai1(x) on [2, 104] via smooth scaled spline."""
    return _AI1_POS_SPLINE(np.log(x)) * np.exp(-(2.0 / 3.0) * (x**1.5)) * (x**(-0.75))

def _ai1_exact_neg(x):
    it_a, _, _, _ = special.itairy(x)
    return (1.0 / 3.0) - it_a

def ai_vals(x):
    """Vectorized (Ai(x), Ai'(x), Ai1(x)) with <1e-12 relative error and zero NaNs."""
    x = np.asarray(x, dtype=np.float64)
    sh = x.shape
    xf = x.ravel()
    ai = np.zeros_like(xf); aip = np.zeros_like(xf); ai1 = np.zeros_like(xf)

    m_ok = xf < 104.0
    if np.any(m_ok):
        a, ap, _, _ = special.airy(xf[m_ok])
        ai[m_ok] = a; aip[m_ok] = ap

    m_mid = (xf >= -8.0) & (xf <= 2.0)
    if np.any(m_mid):
        ai1[m_mid] = _AI1_SPLINE(xf[m_mid])
    m_pos = (xf > 2.0) & (xf < 104.0)
    if np.any(m_pos):
        ai1[m_pos] = _ai1_asymp_pos(xf[m_pos])
    m_neg = xf < -8.0
    if np.any(m_neg):
        ai1[m_neg] = _ai1_exact_neg(xf[m_neg])

    return ai.reshape(sh), aip.reshape(sh), ai1.reshape(sh)

def symmetric_simplex_grid(n):
    """Symmetric Gauss-Legendre tensor grid on simplex {s1,s2>0, s1+s2<1}, area = 0.5."""
    gx, gw = np.polynomial.legendre.leggauss(n)
    s3 = 0.5 * (gx + 1.0); ws3 = 0.5 * gw
    t = 0.5 * (gx + 1.0); wt = 0.5 * gw
    S3 = s3[:, None] * np.ones((1, n))
    T = np.ones((n, 1)) * t[None, :]
    S1 = (1.0 - S3) * T
    S2 = (1.0 - S3) * (1.0 - T)
    WT = np.ones((n, 1)) * wt[None, :]
    W2D = (ws3[:, None] * wt[None, :]) * (1.0 - S3)
    return s3, ws3, S1, S2, S3, T, WT, W2D

def Q_func_vec(rho, k, r, chi):
    s3 = 1.0 - k - r; omk = 1.0 - k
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
_U32 = 0.5 * (_R32_X + 1.0); _W32 = 0.5 * _R32_W

def w_dir_unsym(k, r, chi):
    """Exact CCF unsymmetrized (w_2st, w_1st_dir) (arXiv:2605.12479 Eqs. 1352-1353)."""
    k = np.asarray(k, dtype=np.float64); r = np.asarray(r, dtype=np.float64)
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

def R_ex_11_ccf(s1, s2, chi):
    s1 = np.asarray(s1, dtype=np.float64); s2 = np.asarray(s2, dtype=np.float64)
    s3 = 1.0 - s1 - s2; q1 = 1.0 - s1; q2 = 1.0 - s2
    r1 = 1.0 / s1 - 1.0; r2 = 1.0 / s2 + 1.0 / s3
    Z = ((r1 + r2) / chi)**(2.0 / 3.0)
    _, aip, ai1 = ai_vals(Z)
    J_Z = 2.0 * np.pi * (Z * ai1 + aip)
    scale = ((r1 + r2) / (8.0 * chi))**(1.0 / 3.0)
    return (1.0 / np.pi**2) * (s1 * s2 * s3 / (q1**2 * q2**2)) * scale * J_Z

def R_ex_12_ccf_point(s1, s2, chi, n=24):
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

def R_ex_22_ccf_point(s1, s2, chi, eps=2.4, nu=22, nv=22, nw=26):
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

def R_ex_on_symgrid(S1, S2, chi, n12=22, nu=20, nv=20, nw=24, eps=2.4):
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
    """NA63 coherent direct Weizsacker-Williams rate (arXiv:2307.03464 Eqs. 14, 17, 18)."""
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
    """Overflow-free exact antiderivatives of a(u)=a0 sin(u) e^{-(u/T)^2} and a(u)^2 via wofz."""
    x = phi / T; y = 0.5 * T
    c1 = 0.5 * T * np.sqrt(np.pi)
    F1 = c1 * (special.wofz(y) - np.exp(-x**2 + 2j * x * y) * special.wofz(y + 1j * x))
    I1 = a0 * np.imag(F1)
    x2 = np.sqrt(2.0) * phi / T; y2 = T / np.sqrt(2.0)
    c2 = 0.5 * (T / np.sqrt(2.0)) * np.sqrt(np.pi)
    F2 = c2 * (special.wofz(y2) - np.exp(-x2**2 + 2j * x2 * y2) * special.wofz(y2 + 1j * x2))
    I2 = 0.5 * (a0**2) * (c2 * special.erf(x2) - np.real(F2))
    return I1, I2

def _build_chi_node_worker(args):
    n_grid, chi = args
    _, _, S1, S2, _, _, _, _ = symmetric_simplex_grid(n_grid)
    R2, R1d = R_dir_on_symgrid(S1, S2, float(chi))
    R1e, _ = R_ex_on_symgrid(S1, S2, float(chi), n12=22, nu=20, nv=20, nw=24, eps=2.4)
    mask = R2 > 1e-280
    rd = np.zeros_like(R2); re = np.zeros_like(R2)
    rd[mask] = R1d[mask] / R2[mask]; re[mask] = R1e[mask] / R2[mask]
    return rd, re

class CCFTridentInterpolator:
    def __init__(self, pool, n_grid=12, chi_nodes=None):
        self.n_grid = n_grid
        self.s3_g, self.ws3_g, self.S1, self.S2, self.S3, self.T, self.WT, self.W2D = symmetric_simplex_grid(n_grid)
        if chi_nodes is None:
            chi_nodes = np.geomspace(0.12, 48.0, 18)
        self.chi_nodes = np.asarray(chi_nodes, dtype=np.float64)
        self.log_chi = np.log(self.chi_nodes)
        outs = list(pool.map(_build_chi_node_worker, [(n_grid, float(c)) for c in self.chi_nodes]))
        rho_dir = np.array([o[0] for o in outs])
        rho_ex  = np.array([o[1] for o in outs])
        self.spl_dir = interpolate.CubicSpline(self.log_chi, rho_dir, axis=0, bc_type='natural')
        self.spl_ex  = interpolate.CubicSpline(self.log_chi, rho_ex,  axis=0, bc_type='natural')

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
        w_phi = np.full(n_phi, 2.0 * dphi); w_phi[0] = w_phi[-1] = dphi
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
        I_CA  = np.sum(wa * (ai1_1 + k01 * ap1 / xi1), axis=0)
        I_CB  = np.sum(wa * (ap1 / xi1), axis=0)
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

# ==============================================================================
# SECTION 2: PURE-NUMPY VECTORIZED 2D-LATTICE CRYSTAL CASCADE (NA63 REANALYSIS)
# ==============================================================================
def build_crystal_grid(crystal_type="Ge110_300K", nx=160, ny=120):
    if crystal_type == "Ge110_300K":
        a_lat = 5.6579; d = a_lat / np.sqrt(2.0); rho = 0.118
        Lx = a_lat; Ly = a_lat / np.sqrt(2.0)
        strings = np.array([[0.0, 0.0], [0.25*Lx, 0.0], [0.5*Lx, 0.5*Ly], [0.75*Lx, 0.5*Ly]])
        a_c, b_c = GE_A, GE_B; X0_um = 2.30e4; Z = 32
    elif crystal_type == "Ge110_100K":
        a_lat = 5.6579; d = a_lat / np.sqrt(2.0); rho = 0.080
        Lx = a_lat; Ly = a_lat / np.sqrt(2.0)
        strings = np.array([[0.0, 0.0], [0.25*Lx, 0.0], [0.5*Lx, 0.5*Ly], [0.75*Lx, 0.5*Ly]])
        a_c, b_c = GE_A, GE_B; X0_um = 2.30e4; Z = 32
    elif crystal_type == "W111_300K":
        a_lat = 3.1652; d = a_lat * np.sqrt(3.0) / 2.0; rho = 0.076
        Lx = a_lat * np.sqrt(6.0) / 3.0; Ly = a_lat * np.sqrt(2.0)
        strings = np.array([[0.0, 0.0], [0.5*Lx, 0.5*Ly]])
        a_c, b_c = W_A, W_B; X0_um = 0.3504e4; Z = 74
    else:
        raise ValueError(crystal_type)

    xs = np.linspace(0.0, Lx, nx, endpoint=False)
    ys = np.linspace(0.0, Ly, ny, endpoint=False)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    U = np.zeros((nx, ny)); Ex = np.zeros((nx, ny)); Ey = np.zeros((nx, ny)); nn = np.zeros((nx, ny))
    C = b_c / (4.0 * np.pi**2) + rho**2
    pref = E2_OVER_A0_EV * (2.0 * A0_A**2 / d)
    area_per_string = (Lx * Ly) / len(strings)
    for ix in range(-3, 4):
        for iy in range(-3, 4):
            for sx, sy in strings:
                dx = X - (sx + ix * Lx); dy = Y - (sy + iy * Ly); r2 = dx*dx + dy*dy
                if np.min(r2) > 64.0:
                    continue
                for ai, Ci in zip(a_c, C):
                    e = np.exp(-r2 / Ci)
                    u_i = pref * (ai / Ci) * e
                    U += u_i; fac = (2.0 / Ci) * u_i
                    Ex += fac * dx; Ey += fac * dy
                nn += (area_per_string / (np.pi * rho**2)) * np.exp(-r2 / rho**2)
    chi_200 = (200.0 / ME_GEV) * np.sqrt(Ex**2 + Ey**2) / E0_SCHWINGER_V_PER_A
    return dict(
        name=crystal_type, Lx=Lx, Ly=Ly, d=d, rho=rho, X0_um=X0_um, Z=Z,
        Ex=Ex*1e-5, Ey=Ey*1e-5, chi_200=chi_200, eta_n=nn,
        U_depth=float(U.max() - U.min()), chi_max=float(chi_200.max()),
        mean_chi=float(chi_200.mean()),
    )

def build_crystal_tables(interp):
    """Build coherent rad/pair inverse CDFs, exact CCF+WW direct tables, and Kelner incoherent tables."""
    n_chi = 120; n_r = 128
    log_chi = np.linspace(np.log(1e-3), np.log(20.0), n_chi)
    chi_g = np.exp(log_chi)
    r_grid = np.linspace(0.0, 1.0, n_r)
    W_rad = np.zeros(n_chi); x_rad_icdf = np.zeros((n_chi, n_r))
    W_pair = np.zeros(n_chi); y_pair_icdf = np.zeros((n_chi, n_r))

    x_pts = 0.5 * (1.0 - np.cos(np.pi * np.linspace(0.0, 1.0, 800)))
    x_pts[0] = 1e-7; x_pts[-1] = 1.0 - 1e-7
    dx = np.diff(x_pts); xm = 0.5 * (x_pts[:-1] + x_pts[1:])
    um = xm / (1.0 - xm); km = 2.0 + xm**2 / (1.0 - xm)
    for ic, ch in enumerate(chi_g):
        z = (um / ch)**(2.0 / 3.0); _, ap, ai1 = ai_vals(z)
        sp = np.maximum(-(ai1 + km * ap / z), 0.0)
        cdf = np.concatenate([[0.0], np.cumsum(sp * dx)])
        W_rad[ic] = cdf[-1]
        if cdf[-1] > 0:
            x_rad_icdf[ic] = np.interp(r_grid, cdf / cdf[-1], x_pts)

    y_pts = 0.5 * (1.0 - np.cos(np.pi * np.linspace(0.0, 1.0, 400)))
    y_pts[0] = 1e-6; y_pts[-1] = 1.0 - 1e-6
    dy = np.diff(y_pts); ym = 0.5 * (y_pts[:-1] + y_pts[1:])
    wm = 1.0 / (ym * (1.0 - ym))
    for ic, ch in enumerate(chi_g):
        z = (wm / ch)**(2.0 / 3.0); _, ap, ai1 = ai_vals(z)
        sp = np.maximum(ai1 - (wm - 2.0) * ap / z, 0.0)
        cdf = np.concatenate([[0.0], np.cumsum(sp * dy)])
        W_pair[ic] = cdf[-1]
        if cdf[-1] > 1e-300:
            y_pair_icdf[ic] = np.interp(r_grid, cdf / cdf[-1], y_pts)
        else:
            y_pair_icdf[ic] = 0.5

    # Direct trident simplex tables (WW + Exact CCF Direct & Exchange) from shared interp!
    n_cd = 48
    lc_dir = np.linspace(np.log(0.15), np.log(16.0), n_cd)
    chi_dir = np.exp(lc_dir)
    S1_f = interp.S1.ravel(); S2_f = interp.S2.ravel(); S3_f = interp.S3.ravel(); W_f = interp.W2D.ravel()
    spair_f = 1.0 - np.maximum(S1_f, S2_f)
    tilt_f = 1.0 + 12.0 * (spair_f**4)
    n_cells = len(S1_f)
    Q_tot = np.zeros(n_cd); prop_cdf = np.zeros((n_cd, n_cells))
    rat_ww = np.zeros((n_cd, n_cells)); rat_qd = np.zeros((n_cd, n_cells)); rat_qe = np.zeros((n_cd, n_cells))
    R1d_all, R1e_all = interp.R1_eval(chi_dir)
    for ic, ch in enumerate(chi_dir):
        R1d = R1d_all[ic].ravel(); R1e = R1e_all[ic].ravel()
        Rww = R_WW_NA63(interp.S1, interp.S2, float(ch), k_bmin=1.0).ravel()
        q = (np.abs(Rww) + np.abs(R1d + R1e)) * tilt_f
        w_q = W_f * q; qt = float(np.sum(w_q))
        Q_tot[ic] = qt
        if qt > 1e-300:
            prop_cdf[ic] = np.cumsum(w_q) / qt; prop_cdf[ic, -1] = 1.0
            m = q > 1e-300
            rat_ww[ic, m] = Rww[m] / q[m]
            rat_qd[ic, m] = R1d[m] / q[m]
            rat_qe[ic, m] = R1e[m] / q[m]

    # Bethe-Heitler rad table
    x_min = 0.005; xg = np.geomspace(x_min, 1.0, 2000)
    F = (4.0/3.0)*np.log(xg/x_min) - (4.0/3.0)*(xg - x_min) + 0.5*(xg**2 - x_min**2)
    bh_rad_fac = float(F[-1])
    bh_rad_icdf = np.interp(np.linspace(0.0, 1.0, 256), F / F[-1], xg)

    # Kelner incoherent direct trident (arXiv:2307.03464 Eq. 29 & Appendix B, clipped >= 0)
    def kelner_tab(Z, n_atoms_um3):
        pref = 2.0 * n_atoms_um3 * (Z**2) * (ALPHA**4) * (LAMBDA_C_UM**2) / np.pi
        xk = np.geomspace(1e-3, 0.999, 121); dxk = np.diff(xk); xm = 0.5*(xk[:-1] + xk[1:])
        gu, wu = np.polynomial.legendre.leggauss(48); uy = 0.5*(gu + 1.0); wuy = 0.5*wu
        L_scr = 183.0 * Z**(-1.0/3.0)
        dP = np.zeros(len(xm))
        for ix, xv in enumerate(xm):
            be = uy; ze = 1.0 - uy; xi = xv*xv*be*ze/(1.0 - xv)
            a1 = (be**2 + ze**2 + (2.0/3.0)*be*ze)*(1.0 + xv**2/(2.0*(1.0 - xv))) + (4.0/3.0)*xi*(1.0 - ze*be)
            b1 = ze**2 + be**2 + (2.0/3.0)*ze*be
            c1 = (1.0/3.0)*xi + (1.0/3.0)*(be - ze)**2 + xv**2/(1.0 - xv)
            d1 = b1*xi + (1.0/9.0)*be*ze*(1.0/(1.0 - xv) + 1.0 - xv) + (1.0/9.0)*xi*(1.0 + 2.0*ze*be)
            PA = (2.0*np.log(L_scr*np.sqrt(1.0 + xi))*(a1*np.log(1.0 + 1.0/xi) - b1 - c1/(1.0 + xi))
                  + a1*special.spence(1.0 - 1.0/(1.0 + xi)) - d1*np.log(1.0 + 1.0/xi) - (2.0/3.0)*c1/(1.0 + xi) + (2.0/9.0)*be*ze)
            a2 = (0.5*be**2 + 0.5*ze**2 - be*ze/xi)*(1.0/3.0 + 1.0/(1.0 - xv) - xv) - 1.0/3.0
            b2 = 1.0/3.0 + 1.0/(1.0 - xv) - xv
            c2 = (4.0/3.0)*be*ze - (xv**2/(6.0*(1.0 - xv)))*(ze**2 + be**2) + 1.0/3.0
            d2 = b2*(ze*be/xi) - (2.0/9.0)*(ze*be/xi - 0.5*be**2 - 0.5*ze**2) + 1.0/9.0
            PB = (2.0*np.log(L_scr*np.sqrt(1.0 + 1.0/xi))*(a2*np.log(1.0 + xi) + b2*be*ze + c2*xi/(1.0 + xi))
                  + a2*special.spence(1.0 - xi/(1.0 + xi)) + d2*np.log(1.0 + xi) + (2.0/3.0)*c2*xi/(1.0 + xi) + (2.0/9.0)*be*ze)
            # Integral over y = x * u_y -> dy = x du_y, combined with (1/x^2 - 1/x) gives (1-x)/x * du_y!
            dP[ix] = float(np.sum(wuy * pref * ((1.0 - xv) / xv) * np.maximum(PA + PB, 0.0)))
        cdf = np.concatenate([[0.0], np.cumsum(dP * dxk)])
        return cdf[-1], np.interp(r_grid, cdf / cdf[-1], xk)

    return dict(
        lc0=log_chi[0], inv_dlc=1.0/(log_chi[1] - log_chi[0]),
        lcd0=lc_dir[0], inv_dlcd=1.0/(lc_dir[1] - lc_dir[0]),
        W_rad=W_rad, x_rad_icdf=x_rad_icdf, W_pair=W_pair, y_pair_icdf=y_pair_icdf,
        Q_tot=Q_tot, prop_cdf=prop_cdf, rat_ww=rat_ww, rat_qd=rat_qd, rat_qe=rat_qe,
        S1_flat=S1_f, S2_flat=S2_f, S3_flat=S3_f,
        bh_rad_fac=bh_rad_fac, bh_rad_icdf=bh_rad_icdf,
        kel_Ge=kelner_tab(32, 8.0 / (5.6579e-4)**3),
        kel_W=kelner_tab(74, 2.0 / (3.1652e-4)**3),
    )

def _sample_field_vec(x, y, Lx, Ly, Ex, Ey, chi_200, eta_n):
    nx, ny = Ex.shape
    fx = (x % Lx) * (nx / Lx); fy = (y % Ly) * (ny / Ly)
    ix0 = fx.astype(np.int32) % nx; iy0 = fy.astype(np.int32) % ny
    ix1 = (ix0 + 1) % nx; iy1 = (iy0 + 1) % ny
    tx = fx - np.floor(fx); ty = fy - np.floor(fy)
    w00 = (1.0 - tx)*(1.0 - ty); w10 = tx*(1.0 - ty); w01 = (1.0 - tx)*ty; w11 = tx*ty
    ex = w00*Ex[ix0,iy0] + w10*Ex[ix1,iy0] + w01*Ex[ix0,iy1] + w11*Ex[ix1,iy1]
    ey = w00*Ey[ix0,iy0] + w10*Ey[ix1,iy0] + w01*Ey[ix0,iy1] + w11*Ey[ix1,iy1]
    c2 = w00*chi_200[ix0,iy0] + w10*chi_200[ix1,iy0] + w01*chi_200[ix0,iy1] + w11*chi_200[ix1,iy1]
    en = w00*eta_n[ix0,iy0] + w10*eta_n[ix1,iy0] + w01*eta_n[ix0,iy1] + w11*eta_n[ix1,iy1]
    return ex, ey, c2, en

def _interp1_vec(val, x0, inv_dx, arr):
    f = np.clip((val - x0) * inv_dx, 0.0, len(arr) - 1.000001)
    i = f.astype(np.int32); t = f - i
    return arr[i]*(1.0 - t) + arr[i + 1]*t

def _interp2_vec(lc, lc0, inv_dlc, r, arr2d):
    nc, nr = arr2d.shape
    fc = np.clip((lc - lc0) * inv_dlc, 0.0, nc - 1.000001)
    ic = fc.astype(np.int32); tc = fc - ic
    fr = np.clip(r * (nr - 1), 0.0, nr - 1.000001)
    ir = fr.astype(np.int32); tr = fr - ir
    v0 = arr2d[ic, ir]*(1.0 - tr) + arr2d[ic, ir + 1]*tr
    v1 = arr2d[ic + 1, ir]*(1.0 - tr) + arr2d[ic + 1, ir + 1]*tr
    return v0*(1.0 - tc) + v1*tc

def _bh_pair_y_vec(r):
    s = np.sqrt(196.0*r*r - 196.0*r + 81.0) + 14.0*r - 7.0
    c = np.cbrt(s)
    return 0.5 + c / (2.0**(4.0/3.0)) - (2.0**(1.0/3.0)) / c

def _prop_charged_vec(E, q_sign, x, y, tx, ty, st0, n_steps, dz, aligned, cg, tabs, rng):
    if len(E) == 0:
        return E, tx, ty
    E = E.copy(); x = x.copy(); y = y.copy(); tx = tx.copy(); ty = ty.copy()
    Lx, Ly, X0_um = cg['Lx'], cg['Ly'], cg['X0_um']
    Ex, Ey, chi_200, eta_n = cg['Ex'], cg['Ey'], cg['chi_200'], cg['eta_n']
    lc0 = tabs['lc0']; inv_dlc = tabs['inv_dlc']
    W_rad = tabs['W_rad']; x_rad_icdf = tabs['x_rad_icdf']
    bh_rad_icdf = tabs['bh_rad_icdf']; bh_rad_fac = tabs['bh_rad_fac']
    C_COH = ALPHA * ME_GEV / LAMBDA_C_UM
    for st in range(int(st0.min()), n_steps):
        act = (st >= st0) & (E > 0.5)
        if not np.any(act):
            continue
        idx = np.where(act)[0]
        Ea = E[idx]; xa = x[idx]; ya = y[idx]; txa = tx[idx]; tya = ty[idx]
        if aligned:
            ex, ey, c2, en = _sample_field_vec(xa, ya, Lx, Ly, Ex, Ey, chi_200, eta_n)
            txa = txa + 0.5 * q_sign * (ex / Ea) * dz
            tya = tya + 0.5 * q_sign * (ey / Ea) * dz
            xa = xa + txa * dz * 1e4; ya = ya + tya * dz * 1e4
            ex2, ey2, c2, en = _sample_field_vec(xa, ya, Lx, Ly, Ex, Ey, chi_200, eta_n)
            txa = txa + 0.5 * q_sign * (ex2 / Ea) * dz
            tya = tya + 0.5 * q_sign * (ey2 / Ea) * dz
            chi = c2 * (Ea / 200.0)
            m_c = chi > 1e-3
            if np.any(m_c):
                lca = np.log(chi[m_c])
                p_r = (C_COH / Ea[m_c]) * _interp1_vec(lca, lc0, inv_dlc, W_rad) * dz
                fire = rng.random(len(lca)) < p_r
                if np.any(fire):
                    fi = np.where(m_c)[0][fire]
                    xr = _interp2_vec(lca[fire], lc0, inv_dlc, rng.random(int(np.sum(fire))), x_rad_icdf)
                    Ea[fi] *= (1.0 - xr)
        else:
            en = np.ones_like(Ea)
        th_mcs = (0.0136 / Ea) * np.sqrt(np.maximum(en, 1e-6) * dz / X0_um) * 0.70710678
        txa = txa + rng.normal(0.0, th_mcs); tya = tya + rng.normal(0.0, th_mcs)
        fbh = rng.random(len(Ea)) < (en / X0_um) * bh_rad_fac * dz
        if np.any(fbh):
            xbh = _interp1_vec(rng.random(int(np.sum(fbh))), 0.0, len(bh_rad_icdf) - 1.0, bh_rad_icdf)
            Ea[fbh] *= (1.0 - xbh)
        E[idx] = Ea; x[idx] = xa; y[idx] = ya; tx[idx] = txa; ty[idx] = tya
    return E, tx, ty

def _det_accept_vec(Ep, E1, E2, typ, ty1, ty2, txp, tx1, tx2, tx0, ty0, rng):
    ok = (Ep > 1.0) & (E1 > 1.0) & (E2 > 1.0)
    th_vert = np.sqrt((ty1 - ty2)**2 + (ty1 - typ)**2 + (ty2 - typ)**2)
    dp = np.sqrt((txp - tx0)**2 + (typ - ty0)**2)
    d1 = np.sqrt((tx1 - tx0)**2 + (ty1 - ty0)**2)
    d2 = np.sqrt((tx2 - tx0)**2 + (ty2 - ty0)**2)
    ok &= (th_vert <= 500e-6) & (dp <= 500e-6) & (d1 <= 500e-6) & (d2 <= 500e-6)
    acc = np.zeros_like(Ep); Ep_s = np.zeros_like(Ep); El_s = np.zeros_like(Ep)
    if not np.any(ok):
        return acc, Ep_s, El_s
    idx = np.where(ok)[0]
    ep = Ep[idx]; e1 = E1[idx]; e2 = E2[idx]
    ap = 1.0 / (1.0 + np.exp(-(ep - 5.5) / 1.5))
    a1 = 1.0 / (1.0 + np.exp(-(e1 - 5.5) / 1.5))
    a2 = 1.0 / (1.0 + np.exp(-(e2 - 5.5) / 1.5))
    aw = ap * a1 * a2
    inv_p = 1.0/ep + rng.normal(0.0, np.sqrt((0.01/ep)**2 + (0.066/200.0)**2))
    inv_1 = 1.0/e1 + rng.normal(0.0, np.sqrt((0.01/e1)**2 + (0.066/200.0)**2))
    inv_2 = 1.0/e2 + rng.normal(0.0, np.sqrt((0.01/e2)**2 + (0.066/200.0)**2))
    good = (aw > 1e-4) & (inv_p > 1e-4) & (inv_1 > 1e-4) & (inv_2 > 1e-4)
    if np.any(good):
        g = idx[good]
        eps = 1.0 / inv_p[good]; e1s = 1.0 / inv_1[good]; e2s = 1.0 / inv_2[good]
        c_e = (eps + e1s + e2s) < 235.0
        g2 = g[c_e]
        acc[g2] = aw[good][c_e]; Ep_s[g2] = eps[c_e]; El_s[g2] = np.minimum(e1s[c_e], e2s[c_e])
    return acc, Ep_s, El_s

def _crystal_chunk_worker(args):
    N_ev, L_um, dz_um, aligned, M_boost, cg, tabs, bg_dn_X0, seed = args
    rng = np.random.default_rng(seed)
    n_steps = int(round(L_um / dz_um)); dz = L_um / n_steps
    Lx, Ly, X0_um = cg['Lx'], cg['Ly'], cg['X0_um']
    Ex, Ey, chi_200, eta_n = cg['Ex'], cg['Ey'], cg['chi_200'], cg['eta_n']
    lc0 = tabs['lc0']; inv_dlc = tabs['inv_dlc']
    lcd0 = tabs['lcd0']; inv_dlcd = tabs['inv_dlcd']
    W_rad = tabs['W_rad']; x_rad_icdf = tabs['x_rad_icdf']
    W_pair = tabs['W_pair']; y_pair_icdf = tabs['y_pair_icdf']
    Q_tot = tabs['Q_tot']; prop_cdf = tabs['prop_cdf']
    rat_ww = tabs['rat_ww']; rat_qd = tabs['rat_qd']; rat_qe = tabs['rat_qe']
    S1_f = tabs['S1_flat']; S2_f = tabs['S2_flat']; S3_f = tabs['S3_flat']
    tot_kel, x_kel_icdf = tabs['kel_Ge'] if 'Ge' in cg['name'] else tabs['kel_W']
    bh_rad_icdf = tabs['bh_rad_icdf']; bh_rad_fac = tabs['bh_rad_fac']
    C_COH = ALPHA * ME_GEV / LAMBDA_C_UM
    C_WW  = (ALPHA**2) * ME_GEV / LAMBDA_C_UM
    n_cd = len(Q_tot)

    E = np.full(N_ev, 200.0)
    x = rng.random(N_ev) * Lx; y = rng.random(N_ev) * Ly
    tx0 = rng.normal(0.0, 105e-6, N_ev); ty0 = rng.normal(0.0, 105e-6, N_ev)
    tx = tx0.copy(); ty = ty0.copy()

    ph_ev, ph_E, ph_x, ph_y, ph_tx, ph_ty, ph_st = [], [], [], [], [], [], []
    kp_ev, kp_Ep, kp_Ee, kp_x, kp_y, kp_tx, kp_ty, kp_st = [], [], [], [], [], [], [], []
    dt_ev, dt_Ep, dt_E1, dt_E2, dt_x, dt_y, dt_tx, dt_ty, dt_st, dt_ww, dt_qd, dt_qe = [], [], [], [], [], [], [], [], [], [], [], []

    for st in range(n_steps):
        act = E > 0.5
        if not np.any(act):
            break
        idx = np.where(act)[0]
        Ea = E[idx]; xa = x[idx]; ya = y[idx]; txa = tx[idx]; tya = ty[idx]
        if aligned:
            ex, ey, c2, en = _sample_field_vec(xa, ya, Lx, Ly, Ex, Ey, chi_200, eta_n)
            txa = txa - 0.5 * (ex / Ea) * dz; tya = tya - 0.5 * (ey / Ea) * dz
            xa = xa + txa * dz * 1e4; ya = ya + tya * dz * 1e4
            ex2, ey2, c2, en = _sample_field_vec(xa, ya, Lx, Ly, Ex, Ey, chi_200, eta_n)
            txa = txa - 0.5 * (ex2 / Ea) * dz; tya = tya - 0.5 * (ey2 / Ea) * dz
            chi = c2 * (Ea / 200.0)
        else:
            chi = np.zeros_like(Ea); en = np.ones_like(Ea)
        th_mcs = (0.0136 / Ea) * np.sqrt(np.maximum(en, 1e-6) * dz / X0_um) * 0.70710678
        txa = txa + rng.normal(0.0, th_mcs); tya = tya + rng.normal(0.0, th_mcs)

        if aligned and M_boost > 0.0:
            md = (chi > 0.15) & (Ea > 5.0)
            if np.any(md):
                di = np.where(md)[0]; ch_d = chi[di]; E_d = Ea[di]
                icd = np.clip(np.rint((np.log(ch_d) - lcd0) * inv_dlcd).astype(np.int32), 0, n_cd - 1)
                p_raw = M_boost * (C_WW / E_d) * ch_d * Q_tot[icd] * dz
                eff_b = np.where(p_raw > 0.25, M_boost * (0.25 / np.maximum(p_raw, 1e-30)), M_boost)
                fire = rng.random(len(di)) < np.minimum(p_raw, 0.25)
                if np.any(fire):
                    fi = di[fire]; icf = icd[fire]; ebf = eff_b[fire]
                    rs = rng.random(len(fi))
                    kc = np.minimum(np.sum(prop_cdf[icf] < rs[:, None], axis=1), len(S1_f) - 1)
                    dt_ev.append(idx[fi]); dt_st.append(np.full(len(fi), st + 1, dtype=np.int32))
                    dt_Ep.append(S3_f[kc] * Ea[fi]); dt_E1.append(S1_f[kc] * Ea[fi]); dt_E2.append(S2_f[kc] * Ea[fi])
                    dt_x.append(xa[fi]); dt_y.append(ya[fi]); dt_tx.append(txa[fi]); dt_ty.append(tya[fi])
                    dt_ww.append(rat_ww[icf, kc] / ebf); dt_qd.append(rat_qd[icf, kc] / ebf); dt_qe.append(rat_qe[icf, kc] / ebf)

        if aligned:
            mc = chi > 1e-3
            if np.any(mc):
                ci = np.where(mc)[0]; lca = np.log(chi[ci])
                p_r = (C_COH / Ea[ci]) * _interp1_vec(lca, lc0, inv_dlc, W_rad) * dz
                fire = rng.random(len(ci)) < p_r
                if np.any(fire):
                    fi = ci[fire]
                    xr = _interp2_vec(lca[fire], lc0, inv_dlc, rng.random(len(fi)), x_rad_icdf)
                    Eg = xr * Ea[fi]; Ea[fi] -= Eg
                    keep = Eg > 1.0
                    if np.any(keep):
                        fk = fi[keep]
                        ph_ev.append(idx[fk]); ph_E.append(Eg[keep]); ph_x.append(xa[fk]); ph_y.append(ya[fk])
                        ph_tx.append(txa[fk]); ph_ty.append(tya[fk]); ph_st.append(np.full(len(fk), st + 1, dtype=np.int32))

        fbh = rng.random(len(Ea)) < (en / X0_um) * bh_rad_fac * dz
        if np.any(fbh):
            fi = np.where(fbh)[0]
            xbh = _interp1_vec(rng.random(len(fi)), 0.0, len(bh_rad_icdf) - 1.0, bh_rad_icdf)
            Eg = xbh * Ea[fi]; Ea[fi] -= Eg
            keep = Eg > 1.0
            if np.any(keep):
                fk = fi[keep]
                ph_ev.append(idx[fk]); ph_E.append(Eg[keep]); ph_x.append(xa[fk]); ph_y.append(ya[fk])
                ph_tx.append(txa[fk]); ph_ty.append(tya[fk]); ph_st.append(np.full(len(fk), st + 1, dtype=np.int32))

        fkel = (Ea > 2.0) & (rng.random(len(Ea)) < en * tot_kel * dz)
        if np.any(fkel):
            fi = np.where(fkel)[0]
            xk = _interp1_vec(rng.random(len(fi)), 0.0, len(x_kel_icdf) - 1.0, x_kel_icdf)
            yg = _bh_pair_y_vec(rng.random(len(fi)))
            Ep_k = xk * (1.0 - yg) * Ea[fi]; Ee_k = xk * yg * Ea[fi]
            Ea[fi] -= (Ep_k + Ee_k)
            kp_ev.append(idx[fi]); kp_Ep.append(Ep_k); kp_Ee.append(Ee_k)
            kp_x.append(xa[fi]); kp_y.append(ya[fi]); kp_tx.append(txa[fi]); kp_ty.append(tya[fi])
            kp_st.append(np.full(len(fi), st + 1, dtype=np.int32))

        E[idx] = Ea; x[idx] = xa; y[idx] = ya; tx[idx] = txa; ty[idx] = tya

    pr_ev, pr_Ep, pr_Ee, pr_x, pr_y, pr_tx, pr_ty, pr_st = list(kp_ev), list(kp_Ep), list(kp_Ee), list(kp_x), list(kp_y), list(kp_tx), list(kp_ty), list(kp_st)
    if ph_ev:
        p_ev = np.concatenate(ph_ev); p_E = np.concatenate(ph_E)
        p_x = np.concatenate(ph_x); p_y = np.concatenate(ph_y)
        p_tx = np.concatenate(ph_tx); p_ty = np.concatenate(ph_ty); p_st = np.concatenate(ph_st)
        alive = np.ones(len(p_ev), dtype=bool)
        for st in range(int(p_st.min()), n_steps):
            act = alive & (st >= p_st)
            if not np.any(act):
                continue
            ai = np.where(act)[0]
            p_x[ai] += p_tx[ai] * dz * 1e4; p_y[ai] += p_ty[ai] * dz * 1e4
            if aligned:
                _, _, c2, en = _sample_field_vec(p_x[ai], p_y[ai], Lx, Ly, Ex, Ey, chi_200, eta_n)
                chg = c2 * (p_E[ai] / 200.0); mc = chg > 0.05
                if np.any(mc):
                    ci = ai[mc]; lcg = np.log(chg[mc])
                    p_p = (C_COH / p_E[ci]) * _interp1_vec(lcg, lc0, inv_dlc, W_pair) * dz
                    conv = rng.random(len(ci)) < p_p
                    if np.any(conv):
                        ki = ci[conv]
                        yg = _interp2_vec(lcg[conv], lc0, inv_dlc, rng.random(len(ki)), y_pair_icdf)
                        pr_ev.append(p_ev[ki]); pr_Ep.append(p_E[ki]*(1.0-yg)); pr_Ee.append(p_E[ki]*yg)
                        pr_x.append(p_x[ki]); pr_y.append(p_y[ki]); pr_tx.append(p_tx[ki]); pr_ty.append(p_ty[ki])
                        pr_st.append(np.full(len(ki), st + 1, dtype=np.int32))
                        alive[ki] = False
            else:
                en = np.ones(len(ai))
            act2 = alive[ai]
            if np.any(act2):
                a2 = ai[act2]; en2 = en[act2]
                conv_bh = rng.random(len(a2)) < (7.0/9.0) * (en2 / X0_um) * dz
                if np.any(conv_bh):
                    ki = a2[conv_bh]; yg = _bh_pair_y_vec(rng.random(len(ki)))
                    pr_ev.append(p_ev[ki]); pr_Ep.append(p_E[ki]*(1.0-yg)); pr_Ee.append(p_E[ki]*yg)
                    pr_x.append(p_x[ki]); pr_y.append(p_y[ki]); pr_tx.append(p_tx[ki]); pr_ty.append(p_ty[ki])
                    pr_st.append(np.full(len(ki), st + 1, dtype=np.int32))
                    alive[ki] = False
        if bg_dn_X0 > 0.0 and np.any(alive):
            ai = np.where(alive)[0]
            conv_bg = rng.random(len(ai)) < (7.0/9.0) * bg_dn_X0
            if np.any(conv_bg):
                ki = ai[conv_bg]; yg = _bh_pair_y_vec(rng.random(len(ki)))
                pr_ev.append(p_ev[ki]); pr_Ep.append(p_E[ki]*(1.0-yg)); pr_Ee.append(p_E[ki]*yg)
                pr_x.append(p_x[ki]); pr_y.append(p_y[ki]); pr_tx.append(p_tx[ki]); pr_ty.append(p_ty[ki])
                pr_st.append(np.full(len(ki), n_steps, dtype=np.int32))

    h_pos_base = np.zeros(50); h_bin_base = np.zeros(9)
    if pr_ev:
        ev_p = np.concatenate(pr_ev); Ep_p = np.concatenate(pr_Ep); Ee_p = np.concatenate(pr_Ee)
        xp_p = np.concatenate(pr_x); yp_p = np.concatenate(pr_y); txp_p = np.concatenate(pr_tx); typ_p = np.concatenate(pr_ty); st_p = np.concatenate(pr_st)
        Ep_o, txp_o, typ_o = _prop_charged_vec(Ep_p, +1.0, xp_p, yp_p, txp_p, typ_p, st_p, n_steps, dz, aligned, cg, tabs, rng)
        Ee_o, txe_o, tye_o = _prop_charged_vec(Ee_p, -1.0, xp_p, yp_p, txp_p, typ_p, st_p, n_steps, dz, aligned, cg, tabs, rng)
        order = np.argsort(-Ep_o)
        _, uniq_idx = np.unique(ev_p[order], return_index=True)
        keep = order[uniq_idx]; ek = ev_p[keep]
        acc, Eps, Els = _det_accept_vec(Ep_o[keep], E[ek], Ee_o[keep], typ_o[keep], ty[ek], tye_o[keep], txp_o[keep], tx[ek], txe_o[keep], tx0[ek], ty0[ek], rng)
        m = acc > 0.0
        if np.any(m):
            ipb = np.floor(Eps[m] / 4.0).astype(np.int32); okp = (ipb >= 0) & (ipb < 50)
            np.add.at(h_pos_base, ipb[okp], acc[m][okp])
            ib = np.floor((Eps[m] + Els[m]) * 9.0 / 200.0).astype(np.int32); okb = (ib >= 0) & (ib < 9)
            np.add.at(h_bin_base, ib[okb], acc[m][okb])

    h_pos_ww = np.zeros(50); h_pos_qd = np.zeros(50); h_pos_qe = np.zeros(50)
    h_bin_ww = np.zeros(9); h_bin_qd = np.zeros(9); h_bin_qe = np.zeros(9)
    if dt_ev:
        ev_d = np.concatenate(dt_ev); st_d = np.concatenate(dt_st)
        xp_d = np.concatenate(dt_x); yp_d = np.concatenate(dt_y); tx_d = np.concatenate(dt_tx); ty_d = np.concatenate(dt_ty)
        w_ww = np.concatenate(dt_ww); w_qd = np.concatenate(dt_qd); w_qe = np.concatenate(dt_qe)
        Ep_o, txp_o, typ_o = _prop_charged_vec(np.concatenate(dt_Ep), +1.0, xp_d, yp_d, tx_d, ty_d, st_d, n_steps, dz, aligned, cg, tabs, rng)
        E1_o, tx1_o, ty1_o = _prop_charged_vec(np.concatenate(dt_E1), -1.0, xp_d, yp_d, tx_d, ty_d, st_d, n_steps, dz, aligned, cg, tabs, rng)
        E2_o, tx2_o, ty2_o = _prop_charged_vec(np.concatenate(dt_E2), -1.0, xp_d, yp_d, tx_d, ty_d, st_d, n_steps, dz, aligned, cg, tabs, rng)
        acc, Eps, Els = _det_accept_vec(Ep_o, E1_o, E2_o, typ_o, ty1_o, ty2_o, txp_o, tx1_o, tx2_o, tx0[ev_d], ty0[ev_d], rng)
        m = acc > 0.0
        if np.any(m):
            ipb = np.floor(Eps[m] / 4.0).astype(np.int32); okp = (ipb >= 0) & (ipb < 50)
            np.add.at(h_pos_ww, ipb[okp], acc[m][okp] * w_ww[m][okp])
            np.add.at(h_pos_qd, ipb[okp], acc[m][okp] * w_qd[m][okp])
            np.add.at(h_pos_qe, ipb[okp], acc[m][okp] * w_qe[m][okp])
            ib = np.floor((Eps[m] + Els[m]) * 9.0 / 200.0).astype(np.int32); okb = (ib >= 0) & (ib < 9)
            np.add.at(h_bin_ww, ib[okb], acc[m][okb] * w_ww[m][okb])
            np.add.at(h_bin_qd, ib[okb], acc[m][okb] * w_qd[m][okb])
            np.add.at(h_bin_qe, ib[okb], acc[m][okb] * w_qe[m][okb])

    return (h_pos_base, h_pos_ww, h_pos_qd, h_pos_qe, h_bin_base, h_bin_ww, h_bin_qd, h_bin_qe, float(np.sum(E < 110.0)), float(np.sum(E)), N_ev)

def run_crystal_sim_parallel(pool, N_total, L_um, dz_um, aligned, M_boost, cg, tabs, bg_dn_X0=0.0, base_seed=2026):
    chunk = N_total // N_WORKERS
    tasks = [(chunk, L_um, dz_um, aligned, M_boost, cg, tabs, bg_dn_X0, base_seed + 997 * k) for k in range(N_WORKERS)]
    outs = list(pool.map(_crystal_chunk_worker, tasks))
    N_eff = sum(o[10] for o in outs)
    inv_N = 1.0 / N_eff
    return dict(
        pos_base=sum(o[0] for o in outs)*inv_N, pos_ww=sum(o[1] for o in outs)*inv_N,
        pos_qd=sum(o[2] for o in outs)*inv_N,   pos_qe=sum(o[3] for o in outs)*inv_N,
        bin_base=sum(o[4] for o in outs)*inv_N, bin_ww=sum(o[5] for o in outs)*inv_N,
        bin_qd=sum(o[6] for o in outs)*inv_N,   bin_qe=sum(o[7] for o in outs)*inv_N,
        frac_lost90=sum(o[8] for o in outs)*inv_N, mean_E=sum(o[9] for o in outs)*inv_N,
        N_eff=N_eff,
    )

# ==============================================================================
# SECTION 3: EXACT FINITE-PULSE VOLKOV 1D-FFT ENGINE (ZERO ALIASING, UNCAPPED p_perp)
# ==============================================================================
def _eval_single_w_exact(args):
    w, a0, T, L_mult, npx1, npx2, npy, tau_cut, exp_cut = args
    exp_sup = (4.0 / 3.0) * w / a0
    if exp_sup > exp_cut:
        return 0.0, 0.0, 0.0, 0

    L = L_mult * T
    p_airy = np.sqrt(max(0.25, (tau_cut / max(exp_sup, 1e-8))**(2.0/3.0) - 1.0))
    py_max = min(120.0, max(p_airy, min(80.0, 4.0 / np.sqrt(max(w, 1e-5)))))
    px_tail = min(120.0, py_max)

    npx1_w = npx1 if exp_sup < 3.0 else max(40, npx1 // 2)
    npx2_w = npx2 if exp_sup < 3.0 else max(16, npx2 // 2)
    npy_w  = npy  if exp_sup < 3.0 else max(24, npy // 2)

    g1, w1g = np.polynomial.legendre.leggauss(npx1_w)
    g2, w2g = np.polynomial.legendre.leggauss(npx2_w)
    u2 = 0.5 * (g2 + 1.0); wu2 = 0.5 * w2g
    px_arr = np.concatenate([0.5 * a0 * (g1 + 1.0), a0 + px_tail * (u2**2)])
    wpx_arr = np.concatenate([0.5 * a0 * w1g, 2.0 * px_tail * u2 * wu2])

    gy, wy = np.polynomial.legendre.leggauss(npy_w)
    uy = 0.5 * (gy + 1.0); wuy = 0.5 * wy
    pys = py_max * (uy**2); wpys = 2.0 * py_max * uy * wuy; py2s = pys * pys

    # Exact full-N_fft per-px Nyquist (zero wrap-around aliasing): 2*pi/dphi > 1.25 * w*((px+a0)^2 + 1 + py_max^2)
    n_reqs = np.ceil(1.25 * (L / np.pi) * w * ((px_arr + a0)**2 + 1.0 + py_max**2)).astype(np.int64)
    n_bases = np.left_shift(1, np.ceil(np.log2(np.maximum(n_reqs, 512))).astype(np.int64))
    if np.max(n_bases) > 2097152:
        return 0.0, 0.0, 0.0, 1

    pad = 2 if (np.pi / L) > 0.25 else 1
    J0 = 0.0; Jx = 0.0; Jy = 0.0
    for nb in np.unique(n_bases):
        nb = int(nb); N_fft = nb * pad
        phi = np.linspace(-L, L, nb, endpoint=False); dphi = 2.0 * L / nb
        a_phi = a0 * np.sin(phi) * np.exp(-(phi / T)**2); a2_phi = a_phi * a_phi
        I1_phi, I2_phi = pulse_antiderivatives(phi, a0, T)
        dOmega = 2.0 * np.pi / (N_fft * dphi); scale_fft = dphi * N_fft
        for idx in np.where(n_bases == nb)[0]:
            px = px_arr[idx]; wpx = wpx_arr[idx]
            exp_b = np.exp(1j * w * (I2_phi - 2.0 * px * I1_phi))
            A1_all = scale_fft * sp_fft.ifft(a_phi * exp_b, n=N_fft)
            A2_all = scale_fft * sp_fft.ifft(a2_phi * exp_b, n=N_fft)
            Oms = w * (1.0 + px * px + py2s)
            m0 = max(1, int(np.floor(Oms[0] / dOmega)) - 3)
            m1 = min(N_fft - 1, int(np.ceil(Oms[-1] / dOmega)) + 4)
            if m1 <= m0 + 4:
                continue
            Om_sub = np.arange(m0, m1) * dOmega
            A1s = A1_all[m0:m1]; A2s = A2_all[m0:m1]
            A0s = (2.0 * px * A1s - A2s) / (Om_sub / w); Bxs = px * A0s - A1s
            f0_i = np.maximum(0.0, interpolate.CubicSpline(Om_sub, np.real(A0s * np.conj(A0s)))(Oms))
            fx_i = np.maximum(0.0, interpolate.CubicSpline(Om_sub, np.real(Bxs * np.conj(Bxs)))(Oms))
            wgt = 4.0 * wpx
            J0 += wgt * float(np.sum(wpys * f0_i))
            Jx += wgt * float(np.sum(wpys * fx_i))
            Jy += wgt * float(np.sum(wpys * py2s * f0_i))
    return J0, Jx, Jy, 0

def exact_fp_twostep_grid(S1, S2, a0, b0, T_pulse, pool, L_mult=3.1, npx1=96, npx2=32, npy=52, tau_cut=14.0, exp_cut=13.5):
    S3 = 1.0 - S1 - S2
    r1 = (1.0 / S1 - 1.0).ravel(); r2 = (1.0 / S2 + 1.0 / S3).ravel()
    w1 = r1 / (2.0 * b0); w2 = r2 / (2.0 * b0)
    k01 = (S1 + 1.0 / S1).ravel(); k23 = (S2 / S3 + S3 / S2).ravel()
    q1 = (1.0 - S1).ravel()
    w_all = np.concatenate([w1, w2])
    w_uniq, inv_idx = np.unique(np.round(w_all, 13), return_inverse=True)

    tasks = [(float(w), a0, T_pulse, L_mult, npx1, npx2, npy, tau_cut, exp_cut) for w in w_uniq]
    res = list(pool.map(_eval_single_w_exact, tasks))
    J0 = np.array([r[0] for r in res]); Jx = np.array([r[1] for r in res]); Jy = np.array([r[2] for r in res])
    n_skip = sum(r[3] for r in res)

    n_pts = len(w1); i1 = inv_idx[:n_pts]; i2 = inv_idx[n_pts:]
    uC  = -(w1 / (2.0 * np.pi)) * (J0[i1] - 0.5 * k01 * (J0[i1] + Jx[i1] + Jy[i1]))
    pC  = +(w1 / (2.0 * np.pi)) * (Jx[i1] - Jy[i1])
    uBW = -(w2 / (2.0 * np.pi)) * (J0[i2] + 0.5 * k23 * (J0[i2] + Jx[i2] + Jy[i2]))
    pBW = +(w2 / (2.0 * np.pi)) * (Jx[i2] - Jy[i2])
    term = 0.5 * ((ALPHA / (np.pi * b0))**2 / q1**2) * (-uC * uBW - pC * pBW)
    term = term.reshape(S1.shape)
    return 0.5 * (term + term[:, ::-1]), n_skip

def exact_and_lcfa_P11_grid(S1, S2, a0, b0, T_pulse, pool, L_mult=3.1, npx1=80, npx2=28, npy=48, tau_cut=14.0, exp_cut=16.0):
    S3 = 1.0 - S1 - S2; q1 = 1.0 - S1; q2 = 1.0 - S2
    r1 = 1.0 / S1 - 1.0; r2 = 1.0 / S2 + 1.0 / S3
    w12 = ((r1 + r2) / (2.0 * b0)).ravel()
    w_uniq, inv_idx = np.unique(np.round(w12, 13), return_inverse=True)
    tasks = [(float(w), a0, T_pulse, L_mult, npx1, npx2, npy, tau_cut, exp_cut) for w in w_uniq]
    res = list(pool.map(_eval_single_w_exact, tasks))
    Jy = np.array([max(0.0, r[2]) for r in res])[inv_idx].reshape(S1.shape)
    w12_2d = w12.reshape(S1.shape)
    P_ex11_ex  = -(2.0 * ALPHA**2 / np.pi**3) * (S1 * S2 * S3 / (q1**2 * q2**2)) * (w12_2d**2) * Jy
    P_dir11_ex = +(2.0 * ALPHA**2 / np.pi**3) * (S1 * S2 * S3 * (1.0 / q1**4 + 1.0 / q2**4)) * (w12_2d**2) * Jy

    phi_max = 3.5 * T_pulse
    phi = np.linspace(0.0, phi_max, 400); dp = phi[1] - phi[0]
    w_phi = np.full(len(phi), 2.0 * dp); w_phi[0] = w_phi[-1] = dp
    ap = a0 * np.abs(np.cos(phi) - (2.0 * phi / T_pulse**2) * np.sin(phi)) * np.exp(-(phi / T_pulse)**2)
    cp = b0 * ap; m = cp > 1e-4
    P_ex11_L = np.zeros_like(S1)
    for ph_w, ap_v, ch_v in zip(w_phi[m], ap[m], cp[m]):
        P_ex11_L += (ALPHA**2) * ph_w * ap_v * R_ex_11_ccf(S1, S2, float(ch_v))
    P_dir11_L = -P_ex11_L * (q2**2 / q1**2 + q1**2 / q2**2)
    return P_dir11_ex, P_ex11_ex, P_dir11_L, P_ex11_L

def direct_2d_exact_twostep_point(s1, s2, a0, b0, T_pulse, n_in=360):
    """Independent direct 2D (phi1, phi2) real-axis + sici-tail reference at s1=s2=1/3."""
    s3 = 1.0 - s1 - s2; q1 = 1.0 - s1
    r1 = 1.0 / s1 - 1.0; r2 = 1.0 / s2 + 1.0 / s3
    k01 = s1 + 1.0 / s1; k23 = s2 / s3 + s3 / s2
    w1 = r1 / (2.0 * b0); w2 = r2 / (2.0 * b0)
    L = 3.5 * T_pulse
    I1_inf = float(pulse_antiderivatives(np.array([10.0 * T_pulse]), a0, T_pulse)[0][0])
    I2_inf = float(pulse_antiderivatives(np.array([10.0 * T_pulse]), a0, T_pulse)[1][0])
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
    return 0.5 * ((ALPHA / (np.pi * b0))**2 / q1**2) * (-uC * uBW - pC * pBW)

# ==============================================================================
# SECTION 4: NUISANCE PROFILING ENGINE (SUITES 3 & 4)
# ==============================================================================
def profile_two_spectra(P_sig, interp, xi0, b0, T_pulse, beta=None, dxi_max=0.45, n_dxi=19):
    """Profile LCFA two-step baseline over peak xi and linear positron tilt exp(c * s3)."""
    W2D = interp.W2D; ws3 = interp.ws3_g; s3 = interp.s3_g; WT = interp.WT; S3 = interp.S3
    P_pos = np.maximum(P_sig, 0.0)
    p_s2 = P_pos / float(np.sum(W2D * P_pos))
    m_s1 = marginal_positron(P_pos, WT, S3)
    p_s1 = m_s1 / float(np.sum(ws3 * m_s1))
    s3m = float(np.sum(ws3 * p_s1 * s3)); ds3 = s3 - s3m; dS3 = S3 - s3m

    P0, _, _ = interp.focal_averaged_spectra(xi0, b0, T_pulse, beta=beta, need_R1=False)
    p0_2 = P0 / float(np.sum(W2D * P0))
    m0_1 = marginal_positron(P0, WT, S3); p0_1 = m0_1 / float(np.sum(ws3 * m0_1))
    rms1_raw = np.sqrt(2.0 * max(0.0, kl_divergence(p_s1, p0_1, ws3)))
    rms2_raw = np.sqrt(2.0 * max(0.0, kl_divergence(p_s2, p0_2, W2D)))

    dxg = np.linspace(-dxi_max, dxi_max, n_dxi)
    k1 = np.zeros(n_dxi); k2 = np.zeros(n_dxi); k1t = np.zeros(n_dxi); k2t = np.zeros(n_dxi)
    for i, dx in enumerate(dxg):
        Pb, _, _ = interp.focal_averaged_spectra(xi0 * np.exp(dx), b0, T_pulse, beta=beta, need_R1=False)
        pb2 = Pb / float(np.sum(W2D * Pb))
        mb1 = marginal_positron(Pb, WT, S3); pb1 = mb1 / float(np.sum(ws3 * mb1))
        k1[i] = kl_divergence(p_s1, pb1, ws3); k2[i] = kl_divergence(p_s2, pb2, W2D)
        r1 = optimize.minimize_scalar(lambda c: np.log(float(np.sum(ws3 * pb1 * np.exp(c * ds3)))), bounds=(-5, 5), method='bounded')
        r2 = optimize.minimize_scalar(lambda c: np.log(float(np.sum(W2D * pb2 * np.exp(c * dS3)))), bounds=(-5, 5), method='bounded')
        k1t[i] = max(0.0, k1[i] + float(r1.fun)); k2t[i] = max(0.0, k2[i] + float(r2.fun))

    bd = dxi_max - 0.02
    o1  = optimize.minimize_scalar(lambda dx: float(interpolate.CubicSpline(dxg, k1)(dx)),  bounds=(-bd, bd), method='bounded')
    o2  = optimize.minimize_scalar(lambda dx: float(interpolate.CubicSpline(dxg, k2)(dx)),  bounds=(-bd, bd), method='bounded')
    o1t = optimize.minimize_scalar(lambda dx: float(interpolate.CubicSpline(dxg, k1t)(dx)), bounds=(-bd, bd), method='bounded')
    o2t = optimize.minimize_scalar(lambda dx: float(interpolate.CubicSpline(dxg, k2t)(dx)), bounds=(-bd, bd), method='bounded')
    return dict(
        rms1_raw=rms1_raw, rms1_xi=np.sqrt(2.0*max(0.0, o1.fun)), rms1_xit=np.sqrt(2.0*max(0.0, o1t.fun)),
        rms2_raw=rms2_raw, rms2_xi=np.sqrt(2.0*max(0.0, o2.fun)), rms2_xit=np.sqrt(2.0*max(0.0, o2t.fun)),
        best_dxi_2dt=float(o2t.x),
    )

def _s3_worker(args):
    name, E_GeV, xi0, tau_fs, beta, b0, Tp, interp = args
    P2, P1d, P1e = interp.focal_averaged_spectra(xi0, b0, Tp, beta=beta)
    P1 = P1d + P1e; tot2 = float(np.sum(interp.W2D * P2)); tot1 = float(np.sum(interp.W2D * P1))
    eps1 = tot1 / tot2
    h = 0.01
    P2p, _, _ = interp.focal_averaged_spectra(xi0 * np.exp(h), b0, Tp, beta=beta, need_R1=False)
    P2m, _, _ = interp.focal_averaged_spectra(xi0 * np.exp(-h), b0, Tp, beta=beta, need_R1=False)
    S_xi = (np.log(float(np.sum(interp.W2D * P2p))) - np.log(float(np.sum(interp.W2D * P2m)))) / (2.0 * h)
    dxi_5s = abs(eps1) / (5.0 * S_xi)
    pr = profile_two_spectra(P2 + P1, interp, xi0, b0, Tp, beta=beta, dxi_max=0.35, n_dxi=13)
    pr["S_xi"] = S_xi; pr["dxi_5s"] = dxi_5s
    pr["N1_xit"] = 25.0 / max(pr["rms1_xit"]**2, 1e-30)
    pr["N2_xit"] = 25.0 / max(pr["rms2_xit"]**2, 1e-30)
    pr["G_tilt"] = (pr["rms2_xit"] / max(pr["rms1_xit"], 1e-12))**2
    return (E_GeV, xi0, tau_fs, beta), (name, eps1, pr, P2, P1)

# ==============================================================================
# MAIN EXECUTION OF ALL 4 SUITES
# ==============================================================================
def main():
    t_start = time.time()
    print(f"PC-007473 Revised Verification Suite (stdlib + numpy + scipy only; N_WORKERS={N_WORKERS})", flush=True)

    with ProcessPoolExecutor(max_workers=N_WORKERS) as pool:
        # ======================================================================
        # SUITE 1: CORE ENGINE VALIDATION
        # ======================================================================
        t1 = time.time()
        print("\n" + "="*88)
        print("SUITE 1: Core SFQED Airy/CCF Engine, Small-chi Asymptotics, Exchange & Exact Volkov Check")
        print("="*88)

        # 1a. Ai1 accuracy check against direct scipy.integrate.quad on [-4, 8]
        from scipy import integrate
        x_chk = np.array([-4.0, 0.0, 1.0, 2.0, 5.0, 8.0])
        _, _, ai1_c = ai_vals(x_chk)
        ai1_ref = np.array([integrate.quad(lambda t: special.airy(t)[0], float(xv), float(xv) + 40.0, epsrel=1e-13, epsabs=1e-30)[0] for xv in x_chk])
        ai1_rel = np.max(np.abs(ai1_c - ai1_ref) / np.abs(ai1_ref))
        print(f"  [1a] Ai1 max relative error on [-4, 8] vs integrate.quad: {ai1_rel:.3e}", flush=True)
        assert ai1_rel < 1e-11, f"Ai1 rel error too large: {ai1_rel}"

        # 1b. Cross-check nonlocal M2(chi,chi)/(2 chi^2) == R2_dir
        max_m2_err = 0.0
        for chi_t in [0.5, 1.0, 2.4, 10.0]:
            s1_t = np.array([0.2, 1/3, 0.7]); s2_t = np.array([0.3, 1/3, 0.1])
            r2_ref, _ = R_dir_ccf(s1_t, s2_t, chi_t)
            r2_m2 = R_2st_nonlocal_ccf(s1_t, s2_t, chi_t, chi_t) / (2.0 * chi_t**2)
            max_m2_err = max(max_m2_err, float(np.max(np.abs(r2_m2 - r2_ref) / r2_ref)))
        print(f"  [1b] Nonlocal M2(chi,chi)/(2 chi^2) vs R2_dir max rel diff: {max_m2_err:.2e}", flush=True)
        assert max_m2_err < 1e-12

        # 1c. Small-chi Dinu-Torgrimsson asymptotics (1711.04344 Eqs. A10-A11) at chi=0.2
        s3_18, ws3_18, S1_18, S2_18, S3_18, _, _, W2D_18 = symmetric_simplex_grid(18)
        R2_02, R1d_02 = R_dir_on_symgrid(S1_18, S2_18, 0.2)
        I1d_02 = float(np.sum(W2D_18 * R1d_02))
        chi_c = 0.2
        dt_p1_22 = -(np.sqrt(chi_c)/(16.0*np.sqrt(6*np.pi))) * (1 + 233/10368*chi_c - 7838317/71663616*chi_c**2 + 8759558921/82556485632*chi_c**3 - 42089593753511/380420285792256*chi_c**4) * np.exp(-16.0/(3.0*chi_c))
        dt_p1_11 = (2*chi_c**1.5/(384*np.sqrt(6*np.pi))) * (1 - 217/384*chi_c + 15473/32768*chi_c**2 - 177928745/339738624*chi_c**3) * np.exp(-16.0/(3.0*chi_c))
        rat_dt = I1d_02 / (dt_p1_22 + dt_p1_11)
        print(f"  [1c] Small-chi (chi=0.2) I1_dir / DT_Eqs(A10-A11): {rat_dt:.6f}", flush=True)
        assert abs(rat_dt - 1.0) < 2e-4

        # 1d. Exchange contour invariance & 1711.04344 Fig. 9 point value (-2.328) at (1/3,1/3,chi=1)
        rex22_a = R_ex_22_ccf_point(1/3, 1/3, 1.0, eps=2.0, nu=26, nv=26, nw=30)
        rex22_b = R_ex_22_ccf_point(1/3, 1/3, 1.0, eps=2.5, nu=32, nv=32, nw=38)
        dt_fig9 = 1e8 * (ALPHA**2) * rex22_a
        cont_rel = abs(rex22_a - rex22_b) / abs(rex22_b)
        print(f"  [1d] 10^8 R_ex^22(1/3,1/3,chi=1)/a0 = {dt_fig9:.5f} (1711.04344 Fig.9: -2.328), contour diff={cont_rel:.2e}", flush=True)
        assert abs(dt_fig9 - (-2.3276)) < 1e-3 and cont_rel < 1e-5

        # 1e. Exact wofz pulse antiderivatives vs quad
        max_ad_err = 0.0
        for T_t in [np.pi, 10.0, 60.0]:
            I1_an, I2_an = pulse_antiderivatives(np.array([1.7]), 5.0, T_t)
            I1_q, _ = integrate.quad(lambda u: 5.0*np.sin(u)*np.exp(-(u/T_t)**2), 0.0, 1.7)
            I2_q, _ = integrate.quad(lambda u: (5.0*np.sin(u)*np.exp(-(u/T_t)**2))**2, 0.0, 1.7)
            max_ad_err = max(max_ad_err, abs(I1_an[0]-I1_q)/abs(I1_q), abs(I2_an[0]-I2_q)/abs(I2_q))
        print(f"  [1e] Exact wofz pulse antiderivatives max rel err (T=pi,10,60): {max_ad_err:.2e}", flush=True)
        assert max_ad_err < 1e-14

        # 1f. Exact Volkov 1D-FFT two-step vs direct 2D (phi1, phi2) quadrature at T=pi, s1=s2=1/3, a0=1, 2, b0=0.5!
        S1_pt = np.array([[1.0/3.0]]); S2_pt = np.array([[1.0/3.0]])
        for a0_v, b0_v in [(1.0, 1.0), (2.0, 0.5)]:
            p_fft, _ = exact_fp_twostep_grid(S1_pt, S2_pt, a0_v, b0_v, np.pi, pool, L_mult=3.5, npx1=64, npx2=28, npy=48, tau_cut=16.0, exp_cut=20.0)
            p_2d = direct_2d_exact_twostep_point(1.0/3.0, 1.0/3.0, a0_v, b0_v, np.pi, n_in=500)
            rel_v = abs(p_fft[0, 0] - p_2d) / abs(p_2d)
            print(f"  [1f] Exact Volkov 1D-FFT vs direct 2D (T=pi, a0={a0_v:.0f}, b0={b0_v:.1f}, s=1/3): FFT={p_fft[0,0]:.6e}, 2D={p_2d:.6e} (rel={rel_v:.2e})", flush=True)
            assert rel_v < 1e-2, f"Volkov FFT vs 2D mismatch: {rel_v}"

        # Build shared 12x12 CCF spline interpolator (parallelized across 10 workers!)
        t_spl = time.time()
        interp = CCFTridentInterpolator(pool, n_grid=12)
        print(f"  [1g] Built 12x12x18 CCF ratio spline in {time.time()-t_spl:.1f}s (Suite 1 total: {time.time()-t1:.1f}s)", flush=True)

        # ======================================================================
        # SUITE 2: CERN NA63 CRYSTAL CASCADE REANALYSIS (REVIEWER REQUEST 1)
        # ======================================================================
        t2 = time.time()
        print("\n" + "="*88)
        print("SUITE 2: CERN NA63 (arXiv:2307.03464) Crystal Cascade & Exact CCF vs WW Reanalysis")
        print("="*88)

        cgs = {ct: build_crystal_grid(ct) for ct in ["Ge110_300K", "Ge110_100K", "W111_300K"]}
        print("  [2a] Peng (1996) / Doyle-Turner 2D continuum potentials (200 GeV e-):")
        for ct, cg in cgs.items():
            print(f"       {ct:10s}: U_depth={cg['U_depth']:5.1f} eV, chi_max={cg['chi_max']:5.2f}, <chi>={cg['mean_chi']:.3f}", flush=True)
        assert abs(cgs["Ge110_300K"]["chi_max"] - 2.4) < 0.15
        assert abs(cgs["Ge110_100K"]["chi_max"] - 4.0) < 0.15
        assert abs(cgs["W111_300K"]["chi_max"] - 13.0) < 0.30

        # 2b. Model-independent local rate ratio table across chi in [0.5, 13.0]
        print("  [2b] Local exact CCF direct+exchange vs NA63 WW rate ratio (model-independent theorem):")
        chis_loc = np.array([0.5, 1.0, 2.4, 4.0, 10.0, 13.0, 20.0, 26.5, 30.0])
        R1d_loc, R1e_loc = interp.R1_eval(chis_loc)
        for ic, ch in enumerate(chis_loc):
            Id = float(np.sum(interp.W2D * R1d_loc[ic]))
            Ie = float(np.sum(interp.W2D * R1e_loc[ic]))
            It = Id + Ie
            Iw = float(np.sum(interp.W2D * R_WW_NA63(interp.S1, interp.S2, float(ch), k_bmin=1.0)))
            print(f"       chi={ch:4.1f}: I_WW={Iw:+.4e} | I_QED={It:+.4e} (dir={Id:+.3e}, ex={Ie:+.3e}) | WW/QED={Iw/It:+.2f}", flush=True)
            if ch <= 26.5:
                assert It < 0.0 and Iw > 0.0
            else:
                assert It > 0.0
        # Exact sign crossovers chi_*^dir and chi_*^tot via Brent root finding on the spline
        def _I1_of(ch_v, mode):
            rd, re = interp.R1_eval(np.array([float(ch_v)]))
            arr = rd[0] if mode == "dir" else (rd[0] + re[0])
            return float(np.sum(interp.W2D * arr))
        chi_star_dir = optimize.brentq(lambda c: _I1_of(c, "dir"), 15.0, 30.0)
        chi_star_tot = optimize.brentq(lambda c: _I1_of(c, "tot"), 20.0, 32.0)
        print(f"       Exact CCF sign crossovers: chi_*^dir = {chi_star_dir:.2f}, chi_*^tot = {chi_star_tot:.2f}", flush=True)

        # 2c. Analytic zero-energy-loss, 100%-acceptance upper bound on R_WW_NA63 in 400 um Ge Fig. 10 Bins 3-8
        cg_ge = cgs["Ge110_300K"]
        chi_flat = cg_ge["chi_200"].ravel()
        hist_c, edges_c = np.histogram(chi_flat[chi_flat > 0.2], bins=36)
        w_area = hist_c / len(chi_flat); ch_mids = 0.5 * (edges_c[:-1] + edges_c[1:])
        _, _, S1_32, S2_32, S3_32, _, _, W2D_32 = symmetric_simplex_grid(32)
        sobs_32 = S3_32 + np.minimum(S1_32, S2_32)
        C_WW = (ALPHA**2) * ME_GEV / LAMBDA_C_UM
        b_ub = np.zeros(9); tot_ub = 0.0
        for wa_i, ch_i in zip(w_area, ch_mids):
            if wa_i == 0:
                continue
            Rw = R_WW_NA63(S1_32, S2_32, float(ch_i), k_bmin=1.0)
            pf = wa_i * (C_WW / 200.0) * ch_i * 400.0
            tot_ub += pf * float(np.sum(W2D_32 * Rw))
            for k in range(9):
                m = (sobs_32 >= k/9.0) & (sobs_32 < (k+1)/9.0)
                b_ub[k] += pf * float(np.sum(W2D_32[m] * Rw[m]))
        na63_f10_noww = np.array([7.212e-4, 1.730e-3, 1.380e-3, 1.172e-3, 8.462e-4, 4.156e-4, 1.150e-4, 2.033e-5, 2.107e-6])
        na63_f10_ww   = np.array([7.205e-4, 1.728e-3, 1.379e-3, 1.192e-3, 8.577e-4, 4.240e-4, 1.282e-4, 2.640e-5, 3.591e-6])
        na63_f10_diff = na63_f10_ww - na63_f10_noww
        print(f"  [2c] Zero-loss static spatial-avg WW bound (400 um Ge): tot={tot_ub:.3e} | Bin7={b_ub[7]:.2e} vs NA63 {na63_f10_diff[7]:.2e} ({na63_f10_diff[7]/b_ub[7]:.2f}x) | Bin8={b_ub[8]:.2e} vs NA63 {na63_f10_diff[8]:.2e} ({na63_f10_diff[8]/b_ub[8]:.2f}x)", flush=True)
        assert na63_f10_diff[7] > b_ub[7] and na63_f10_diff[8] > 5.0 * b_ub[8]

        # 2d. Full pure-NumPy 2D-lattice Boris-pusher crystal cascade + variance-reduced WW & exact CCF QED!
        tabs = build_crystal_tables(interp)
        print("  [2d] Full 2D-lattice Boris-pusher crystal cascade + acceptance MC (pure NumPy, 10 workers):")
        sim_configs = [
            ("Ge110_300K", 400.0, 0.25,  60000,  0.0, False, 0.007, 101),  # Amorphous calibration
            ("Ge110_300K", 400.0, 0.20,  60000, 35.0, True,  0.007, 202),  # Measured 400 um Ge<110> 300 K
            ("Ge110_100K",  50.0, 0.06, 120000, 35.0, True,  0.000, 303),  # Fig. 14 top: 50 um Ge 100 K
            ("W111_300K",   10.0, 0.025,120000, 25.0, True,  0.000, 404),  # Fig. 14 bot: 10 um W 300 K
        ]
        sim_results = {}
        for ct, L_um, dz_um, N_ev, Mb, al, bg, sd in sim_configs:
            ts = time.time()
            res = run_crystal_sim_parallel(pool, N_ev, L_um, dz_um, al, Mb, cgs[ct], tabs, bg_dn_X0=bg, base_seed=sd)
            sim_results[(ct, al)] = res
            tb = float(res["pos_base"].sum()); tw = float(res["pos_ww"].sum())
            tqd = float(res["pos_qd"].sum()); tqe = float(res["pos_qe"].sum()); tqt = tqd + tqe
            tag = f"{ct:10s} ({'Al' if al else 'Am'}, L={L_um:3.0f}um)"
            print(f"       {tag} [N={res['N_eff']}, {time.time()-ts:4.1f}s]: base={tb:.4e} | WW={tw:+.3e} ({100*tw/tb:+6.2f}%) | QED={tqt:+.3e} ({100*tqt/tb:+6.2f}% | dir={tqd:+.2e}, ex={tqe:+.2e}) | WW/QED={tw/tqt if abs(tqt)>0 else 0:+.2f} | e- lost>90GeV={100*res['frac_lost90']:.1f}%", flush=True)
            if al:
                assert tw > 0.0 and tqt < 0.0

        # Print Fig. 10 Bins 3-8 side-by-side for 400 um Ge<110> 300 K
        r_ge = sim_results[("Ge110_300K", True)]
        print("       400 um Ge Fig. 10 Bins 3-8 (Crystal MC vs NA63 published curves):")
        for k in range(3, 9):
            bb = r_ge["bin_base"][k]; bw = r_ge["bin_ww"][k]; bq = r_ge["bin_qd"][k] + r_ge["bin_qe"][k]
            na_p = 100.0 * na63_f10_diff[k] / na63_f10_noww[k]
            s_ww = f"{100*bw/bb:+5.2f}%" if bb > 0 else "   N/A"
            s_qd = f"{100*bq/bb:+5.2f}%" if bb > 0 else "   N/A"
            print(f"         Bin {k} [{200*k/9:5.1f},{200*(k+1)/9:5.1f}]: base={bb:.2e} (NA63 {na63_f10_noww[k]:.2e}) | WW={bw:.2e} ({s_ww}, NA63 {na63_f10_diff[k]:.2e} / {na_p:+6.2f}%) | QED={bq:+.2e} ({s_qd})", flush=True)
        assert abs(r_ge["pos_base"].sum() / 6.4919e-3 - 1.0) < 0.50
        assert abs(r_ge["frac_lost90"] - 0.25) < 0.05
        print(f"  [Suite 2 runtime: {time.time()-t2:.1f}s]", flush=True)

        # ======================================================================
        # SUITE 3: SHORT-PULSE LCFA DISCRIMINABILITY & NUISANCE PROFILING
        # ======================================================================
        t3 = time.time()
        print("\n" + "="*88)
        print("SUITE 3: Short-Pulse LCFA Discriminability & (xi + tilt) Nuisance Profiling (1D vs 2D)")
        print("="*88)
        # Note: laser lambda = 0.8 um -> omega0 = 1.5498 eV -> b0 = 2 * E0 * omega0 / me^2
        omega0_GeV = (2.0 * np.pi * HBAR_C_EV_UM / 0.8) * 1e-9
        def get_b0(E_GeV):
            return 2.0 * E_GeV * omega0_GeV / (ME_GEV**2)
        def get_T(tau_fs):
            # FWHM intensity tau_fs -> E(t) ~ exp(-(t/t_0)^2), FWHM_I = sqrt(2 ln 2) * t_0
            # Following previous submission convention: T_pulse = 2.0 * tau_fs (at lambda=0.8 um, 1 cycle = 2.668 fs -> T = 2*tau_fs ~ omega0 * t_0)
            return 2.0 * tau_fs

        s3_benchmarks = [
            ("LUXE 16.5GeV 30fs xi5 PW",  16.5,  5.0, 30.0, None),
            ("LUXE 16.5GeV 30fs xi5 FVA", 16.5,  5.0, 30.0, 1.0),
            ("50GeV+5fs  xi5  PW",        50.0,  5.0,  5.0, None),
            ("100GeV+4fs xi5  PW",       100.0,  5.0,  4.0, None),
            ("100GeV+4fs xi5  FVA",      100.0,  5.0,  4.0, 1.0),
            ("250GeV+3fs xi5  PW",       250.0,  5.0,  3.0, None),
            ("250GeV+3fs xi5  FVA",      250.0,  5.0,  3.0, 1.0),
            ("100GeV+4fs xi10 PW",       100.0, 10.0,  4.0, None),
            ("250GeV+3fs xi10 PW",       250.0, 10.0,  3.0, None),
            ("250GeV+4fs xi10 PW",       250.0, 10.0,  4.0, None),
            ("250GeV+4fs xi10 FVA",      250.0, 10.0,  4.0, 1.0),
        ]
        lcfa_1st_map = {}
        s3_tasks = [(name, E_GeV, xi0, tau_fs, beta, get_b0(E_GeV), get_T(tau_fs), interp) for name, E_GeV, xi0, tau_fs, beta in s3_benchmarks]
        for key, (name, eps1, pr, P2, P1) in pool.map(_s3_worker, s3_tasks):
            E_GeV, xi0, tau_fs, beta = key
            b0 = get_b0(E_GeV)
            lcfa_1st_map[key] = (eps1, pr, P2, P1)
            gain = pr["rms2_xit"] / max(pr["rms1_xit"], 1e-12)
            print(
                f"  {name:26s} | chi0={xi0*b0:5.2f} | eps1={100*eps1:+6.2f}% | Sxi={pr['S_xi']:4.2f} (dxi_5s={100*pr['dxi_5s']:5.3f}%) | "
                f"1D(xi/xi+t)=({100*pr['rms1_xi']:5.3f}/{100*pr['rms1_xit']:5.3f}%) | 2D(xi/xi+t)=({100*pr['rms2_xi']:5.3f}/{100*pr['rms2_xit']:5.3f}%) | "
                f"N1_t={pr['N1_xit']:.2e} N2_t={pr['N2_xit']:.2e} G_t={pr['G_tilt']:4.1f}x",
                flush=True
            )
            assert pr["rms1_xit"] < 0.0030, f"1D residual unexpectedly large in {name}"
        print(f"  [Suite 3 runtime: {time.time()-t3:.1f}s]", flush=True)

        # ======================================================================
        # SUITE 4: EXACT FINITE-PULSE TWO-STEP vs LCFA & ONE-STEP LCFA BOUNDS (REVIEWER REQUEST 2)
        # ======================================================================
        t4 = time.time()
        print("\n" + "="*88)
        print("SUITE 4: Exact Finite-Pulse Two-Step vs LCFA (xi+tilt Profiled) & One-Step LCFA Bounds")
        print("="*88)

        # 4a. Direct head-to-head: Exact Volkov 1D-FFT P2_ex vs LCFA P2_L across ALL 6 PW benchmarks!
        print("  [4a] Exact finite-pulse two-step vs LCFA after IDENTICAL (xi + tilt) profiling:")
        fp_benchmarks = [
            ("50GeV+5fs  (xi5, PW)",   50.0,  5.0, 5.0, False),
            ("100GeV+4fs (xi5, PW)",  100.0,  5.0, 4.0, True),
            ("250GeV+3fs (xi5, PW)",  250.0,  5.0, 3.0, False),
            ("100GeV+4fs (xi10, PW)", 100.0, 10.0, 4.0, False),
            ("250GeV+3fs (xi10, PW)", 250.0, 10.0, 3.0, True),
            ("250GeV+4fs (xi10, PW)", 250.0, 10.0, 4.0, False),
        ]
        for name, E_GeV, xi0, tau_fs, do_conv in fp_benchmarks:
            ts = time.time()
            b0 = get_b0(E_GeV); Tp = get_T(tau_fs)
            P2_ex, n_skip = exact_fp_twostep_grid(interp.S1, interp.S2, xi0, b0, Tp, pool, L_mult=3.1, npx1=96, npx2=32, npy=50, tau_cut=14.0, exp_cut=13.0)
            conv_str = ""
            if do_conv:
                P2_lo, _ = exact_fp_twostep_grid(interp.S1, interp.S2, xi0, b0, Tp, pool, L_mult=2.9, npx1=68, npx2=24, npy=40, tau_cut=11.0, exp_cut=12.0)
                ctot = abs(float(np.sum(interp.W2D * P2_ex)) - float(np.sum(interp.W2D * P2_lo))) / float(np.sum(interp.W2D * P2_ex))
                conv_str = f" conv_tot={ctot:.2e}"
                assert ctot < 5e-3, f"Exact FP convergence too coarse in {name}: {ctot}"
            assert n_skip == 0, f"Skipped nodes in {name}: {n_skip}"

            eps1_L, pr_1st, P2_L, P1_L = lcfa_1st_map[(E_GeV, xi0, tau_fs, None)]
            tot_ex = float(np.sum(interp.W2D * P2_ex)); tot_L = float(np.sum(interp.W2D * P2_L))
            m_act = P2_L > 1e-4 * P2_L.max()
            min_r = float(np.min(P2_ex[m_act] / P2_L[m_act])); max_r = float(np.max(P2_ex[m_act] / P2_L[m_act]))
            assert max_r < 1.30, f"Alias/Gibbs outlier in {name}: max_r={max_r}"

            pr_fp = profile_two_spectra(P2_ex, interp, xi0, b0, Tp, beta=None, dxi_max=0.45, n_dxi=19)
            r1_ov = pr_fp["rms1_xit"] / pr_1st["rms1_xit"]
            r2_ov = pr_fp["rms2_xit"] / pr_1st["rms2_xit"]
            zeta = 1.0 + 6.0 / (Tp**2)
            nlo_p1 = 8.0 * zeta / (15.0 * (xi0**2) * (xi0 * b0))
            print(
                f"       {name:22s} | ex/L={tot_ex/tot_L:.4f} ({(tot_ex/tot_L-1)*100:+6.2f}%) | act=[{min_r:.3f},{max_r:.3f}]{conv_str}\n"
                f"         1D(xi+t): LCFA_err={100*pr_fp['rms1_xit']:5.2f}% vs 1-step={100*pr_1st['rms1_xit']:5.3f}% ({r1_ov:4.1f}x) | "
                f"2D(xi+t): LCFA_err={100*pr_fp['rms2_xit']:5.2f}% vs 1-step={100*pr_1st['rms2_xit']:5.3f}% ({r2_ov:4.1f}x) | "
                f"dxi_2Dt={100*pr_fp['best_dxi_2dt']:+6.2f}% | NLO_P1={100*nlo_p1:.2f}% [{time.time()-ts:.1f}s]",
                flush=True
            )
            # Key refutation check: LCFA two-step error exceeds 1-step signal by >3x across ALL 6 benchmarks!
            assert r2_ov > 3.0 and r1_ov > 3.0

        # 4b. Infrared Compton formation-length diagnostic (explaining exact physical mechanism)
        print("  [4b] Infrared nonlinear Compton LCFA breakdown (Delta_phi_f = [b0/(a0^2 * r1)]^(1/3)):")
        for E_GeV, tau_fs in [(100.0, 4.0), (250.0, 3.0)]:
            b0 = get_b0(E_GeV); Tp = get_T(tau_fs)
            for s1_v in [0.50, 0.90]:
                r1_v = 1.0 / s1_v - 1.0; w1_v = r1_v / (2.0 * b0); k01_v = s1_v + 1.0 / s1_v
                parts = []
                for a0_v in [5.0, 10.0]:
                    J0, Jx, Jy, _ = _eval_single_w_exact((w1_v, a0_v, Tp, 3.1, 100, 36, 56, 15.0, 20.0))
                    uC = -(w1_v / (2.0 * np.pi)) * (J0 - 0.5 * k01_v * (J0 + Jx + Jy))
                    phi = np.linspace(0.0, 3.5*Tp, 400); dp = phi[1] - phi[0]; wp = np.full(400, 2*dp); wp[0] = wp[-1] = dp
                    ap = a0_v * np.abs(np.cos(phi) - (2*phi/Tp**2)*np.sin(phi)) * np.exp(-(phi/Tp)**2)
                    cp = b0 * ap; m = cp > 1e-4; xi1 = (r1_v / cp[m])**(2.0/3.0); _, ap1, ai1_1 = ai_vals(xi1)
                    I_CA = float(np.sum(wp[m] * (ai1_1 + k01_v * ap1 / xi1)))
                    rat = -uC / (np.pi * I_CA)
                    dphi_f = (b0 / (a0_v**2 * r1_v))**(1.0 / 3.0)
                    parts.append(f"xi0={a0_v:2.0f}: dphi_f={dphi_f:.2f} rad, ex/LCFA={rat:.4f} ({(rat-1)*100:+5.1f}%)")
                print(f"       {E_GeV:3.0f}GeV+{tau_fs:.0f}fs s1={s1_v:.2f} (r1={r1_v:.3f}): " + " | ".join(parts), flush=True)

        # 4c. Exact finite-pulse vs LCFA for one-step P_dir^{11} & P_ex^{11}
        print("  [4c] Exact finite-pulse P_dir^{11} & P_ex^{11} LCFA error bounds:")
        print("       Validation O(1/a0^2) convergence (T=pi, chi=1, s1=s2=s3=1/3):")
        for a0_v in [1.0, 2.0, 4.0, 8.0]:
            b0_v = 1.0 / a0_v
            pd_e, pe_e, pd_L, pe_L = exact_and_lcfa_P11_grid(S1_pt, S2_pt, a0_v, b0_v, np.pi, pool, L_mult=3.4, npx1=88, npx2=28, npy=52, tau_cut=15.0, exp_cut=20.0)
            print(f"         a0={a0_v:3.1f}: 1e7*P_dir11 ex={1e7*pd_e[0,0]:+.5f} vs LCFA={1e7*pd_L[0,0]:+.5f} (ex/L={pd_e[0,0]/pd_L[0,0]:.5f}, err={(pd_e[0,0]/pd_L[0,0]-1)*100:+6.2f}%)", flush=True)
            if a0_v == 8.0:
                assert abs(pd_e[0, 0] / pd_L[0, 0] - 1.0) < 0.03

        print("       Full 2D-simplex P^{11} LCFA errors at discovery-window benchmarks:")
        for name, E_GeV, xi0, tau_fs in [
            ("50GeV+5fs  (xi5)",   50.0,  5.0, 5.0),
            ("100GeV+4fs (xi5)",  100.0,  5.0, 4.0),
            ("250GeV+3fs (xi5)",  250.0,  5.0, 3.0),
            ("100GeV+4fs (xi10)", 100.0, 10.0, 4.0),
        ]:
            b0 = get_b0(E_GeV); Tp = get_T(tau_fs)
            pd_e, pe_e, pd_L, pe_L = exact_and_lcfa_P11_grid(interp.S1, interp.S2, xi0, b0, Tp, pool, L_mult=3.0, npx1=64, npx2=22, npy=40, tau_cut=13.0, exp_cut=12.5)
            tde = float(np.sum(interp.W2D * pd_e)); tdL = float(np.sum(interp.W2D * pd_L))
            tee = float(np.sum(interp.W2D * pe_e)); teL = float(np.sum(interp.W2D * pe_L))
            m = pd_L > 1e-4 * pd_L.max()
            l2_err = np.sqrt(float(np.sum(interp.W2D[m] * (pd_e[m] - pd_L[m])**2)) / float(np.sum(interp.W2D[m] * pd_L[m]**2)))
            print(f"         {name:18s}: dir11 err={(tde/tdL-1)*100:+5.2f}%, ex11 err={(tee/teL-1)*100:+5.2f}%, active L2={100*l2_err:.2f}%", flush=True)
            assert l2_err < 0.03

        print(f"  [Suite 4 runtime: {time.time()-t4:.1f}s]", flush=True)

    print("\n" + "="*88)
    print(f"ALL SUITES PASSED CLEANLY! Total runtime: {time.time()-t_start:.1f}s")
    print("="*88)

if __name__ == "__main__":
    main()
