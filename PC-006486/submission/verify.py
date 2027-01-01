#!/usr/bin/env python3
"""
Standalone verification suite for Physics Commons problem PC-006486:
  "Bubble wall velocity from a consistent inhomogeneous EFT scalar equation of
   motion with coupled soft-mode propagators"

Dependencies: Python 3 standard library + numpy + scipy only (zero network,
zero external data files; runnable from any working directory).

Verifies:
  Suite 1: Analytical identities & physical limits (bulk Lorentz invariance,
           static functional identity & positive dissipative pressure, exact
           capillary zero-mode decoupling & mu_IR invariance vs 2411.05075,
           and exact Landau-gauge Goldstone zero-mode decoupling, pole
           cancellation, broken-phase dimReg log tail, tachyonic undamped
           bound state, and mu_IR,G invariance vs 2411.05075 App. A.1).
  Suite 2: Independent 3-way cross-verification (stochastic BAOAB Langevin MC
           vs exact discrete phase-space Lyapunov matrix vs continuum
           Riccati-Wronskian integral, plus >40 sigma rejection of 2411.05075).
  Suite 3: Exact large-k_perp WKB-Boltzmann wake asymptotics c_3(z), smooth
           vw -> 0 overdamped limit, and spatial/quadrature convergence.
  Suite 4: Pillar 1A - Exact baseline reproduction of Dashko & Ekstedt
           (2411.05075) Figs. 1-2 & S_b = 126 nucleation curve + master scan
           across x in [0.01, 0.50] and vw in [0.0, 0.9].
  Suite 5: Pillar 1B - Self-consistent nonlinear soft-mode backreaction at
           fixed damping eta (x = 0.10, 0.20, 0.24, 0.30) & nonlinear mu_IR
           stability across a 16x range.
  Suite 6: Pillar 2 - Radiative barrier model (2411.05075 Sec. 5.2, Fig. 3):
           bulk Lorentz invariance refuting spurious damping-induced second-order
           transition, 3D thermal Casimir tail, and dynamical wake friction.
  Suite 7: Pillar 3 - WallGo Standard Model with light Higgs (KNR potential,
           2411.04970 Sec. 6.2 + 2512.16663 Sec. 4, mh = 34, 45, 55, 65 GeV):
             7A: Radial-Higgs-only truncation (1H baseline, fixed Tn & coupled hydro).
             7B: Full SM Higgs doublet in Landau gauge xi=0 (1 radial + 3 Goldstones,
                 m_G^2(h) = V_hard'(h)/h) at both strict linearised NLO and
                 self-consistent nonlinear backreaction (symH & rawH Hartree schemes,
                 fixed Tn & coupled hydro with consistent 1H+3G EOS), plus
                 perturbativity, 16x mu_IR, and Goldstone-damping diagnostics.
"""

import os
for _var in (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    os.environ[_var] = "1"
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.linalg import eigh_tridiagonal, solve_continuous_lyapunov
from scipy.optimize import brentq
from scipy.sparse import bmat, csc_matrix, diags
from scipy.sparse.linalg import spsolve


# =============================================================================
# CORE SOLVER LIBRARY (vectorized infinite-domain Riccati-Wronskian + WKB c3)
# =============================================================================

def sech4_laplace(b):
    """Exact integral int_{-inf}^{inf} sech^4(u) exp(-b*u) du for |b| < 4."""
    ab = abs(b)
    if ab < 1e-6:
        return 4.0 / 3.0 + (2.0 * np.pi**2 / 9.0 - 4.0 / 3.0) * (b**2 / 6.0)
    if abs(ab - 2.0) < 1e-6:
        return 8.0 / 3.0
    return (np.pi * b / 6.0) * (4.0 - b**2) / np.sin(0.5 * np.pi * b)


def solve_cubic_quartic_LO(x, y):
    """Analytic LO planar wall for V(phi) = 0.5*y*phi^2 - (1/6)*phi^3 + 0.25*x*phi^4."""
    disc = np.sqrt(1.0 - 16.0 * x * y)
    phi_b = (1.0 + disc) / (4.0 * x)
    a = phi_b * np.sqrt(x / 8.0)
    w0 = (phi_b / (2.0 * a)) * (1.5 * x * phi_b - 0.5)
    return phi_b, a, w0


def _pos_sqrt(z):
    s = np.sqrt(z)
    return np.where(s.real < 0.0, -s, s)


def compute_I_batch(W_mid, W_m, W_p, w0, h, shift_arr):
    """
    Vectorized piecewise-constant Mobius Riccati + exponential J sweep for
      I(z; shift) = int_{-inf}^{inf} dy |G_R(z, y; shift)|^2
    where (-d_z^2 + w0*d_z + M^2(z) + shift) G_R = delta(z-y), W = M^2 + w0^2/4.
    Uses exact algebraic identities emL*exp(-h*(w0-2ib)) = conj(e2_all) to avoid
    redundant complex exponentials (matches direct expm1 formula to <1e-15).
    """
    N = len(W_mid) + 1
    M = len(shift_arr)
    km = _pos_sqrt(W_m + shift_arr)
    kp = _pos_sqrt(W_p + shift_arr)

    kap_all = _pos_sqrt(W_mid[:, None] + shift_arr[None, :])
    a_all = kap_all.real
    b_all = kap_all.imag
    e2_all = np.exp((-2.0 * h) * kap_all)
    th_all = (1.0 - e2_all) / (1.0 + e2_all)

    abs_e2 = np.hypot(e2_all.real, e2_all.imag)
    ew = np.exp(h * w0)
    emL = abs_e2 * ew
    emR = abs_e2 / ew

    amL = 2.0 * a_all - w0
    apL = 2.0 * a_all + w0
    x = amL * h
    sm = np.abs(x) < 1e-4
    q_am = np.where(sm, h, (1.0 - emL) / np.where(sm, 1.0, amL))
    if np.any(sm):
        xs = x[sm]
        q_am[sm] = h * (1.0 - 0.5 * xs + xs**2 / 6.0 - xs**3 / 24.0 + xs**4 / 120.0)

    x = apL * h
    sm = np.abs(x) < 1e-4
    q_ap = np.where(sm, h, (1.0 - emR) / np.where(sm, 1.0, apL))
    if np.any(sm):
        xs = x[sm]
        q_ap[sm] = h * (1.0 - 0.5 * xs + xs**2 / 6.0 - xs**3 / 24.0 + xs**4 / 120.0)

    e2c = np.conj(e2_all)
    alL = w0 - 2j * b_all
    x = alL * h
    sm = (x.real * x.real + x.imag * x.imag) < 1e-8
    r_cL = np.where(sm, 0.0, (emL - e2c) / np.where(sm, 1.0, alL))
    if np.any(sm):
        xs = x[sm]
        r_cL[sm] = emL[sm] * h * (1.0 - 0.5 * xs + xs**2 / 6.0 - xs**3 / 24.0 + xs**4 / 120.0)

    alR = -w0 - 2j * b_all
    x = alR * h
    sm = (x.real * x.real + x.imag * x.imag) < 1e-8
    r_cR = np.where(sm, 0.0, (emR - e2c) / np.where(sm, 1.0, alR))
    if np.any(sm):
        xs = x[sm]
        r_cR[sm] = emR[sm] * h * (1.0 - 0.5 * xs + xs**2 / 6.0 - xs**3 / 24.0 + xs**4 / 120.0)

    r_apL = emL * q_ap
    r_apR = emR * q_am

    PL = np.empty((N, M), dtype=np.complex128)
    JL = np.empty((N, M), dtype=np.float64)
    PL[0] = km
    JL[0] = 1.0 / (2.0 * km.real - w0)
    for j in range(N - 1):
        kap = kap_all[j]
        th = th_all[j]
        e2 = e2_all[j]
        Pj = PL[j]
        PL[j + 1] = kap * (Pj + kap * th) / (kap + Pj * th)
        rat = Pj / kap
        cp = 0.5 * (1.0 + rat)
        cm = 0.5 * (1.0 - rat)
        rt = cp + cm * e2
        inv_r2 = 1.0 / (rt.real * rt.real + rt.imag * rt.imag)
        tpp = (cp.real * cp.real + cp.imag * cp.imag) * q_am[j]
        tmm = (cm.real * cm.real + cm.imag * cm.imag) * r_apL[j]
        tc = 2.0 * (cp * np.conj(cm) * r_cL[j]).real
        JL[j + 1] = inv_r2 * (emL[j] * JL[j] + tpp + tmm + tc)

    PR = np.empty((N, M), dtype=np.complex128)
    JR = np.empty((N, M), dtype=np.float64)
    PR[-1] = kp
    JR[-1] = 1.0 / (2.0 * kp.real + w0)
    for j in range(N - 2, -1, -1):
        kap = kap_all[j]
        th = th_all[j]
        e2 = e2_all[j]
        Pj = PR[j + 1]
        PR[j] = kap * (Pj + kap * th) / (kap + Pj * th)
        rat = Pj / kap
        cp = 0.5 * (1.0 + rat)
        cm = 0.5 * (1.0 - rat)
        rt = cp + cm * e2
        inv_r2 = 1.0 / (rt.real * rt.real + rt.imag * rt.imag)
        tpp = (cp.real * cp.real + cp.imag * cp.imag) * q_ap[j]
        tmm = (cm.real * cm.real + cm.imag * cm.imag) * r_apR[j]
        tc = 2.0 * (cp * np.conj(cm) * r_cR[j]).real
        JR[j] = inv_r2 * (emR[j] * JR[j + 1] + tpp + tmm + tc)

    denom = PL + PR
    return (JL + JR) / (denom.real * denom.real + denom.imag * denom.imag)


def riccati_wronskian_at_0(W_mid, W_m, W_p, h, ip):
    """Evaluate real Riccati Wronskian P_L(z[ip]) + P_R(z[ip]) at shift = 0."""
    N = len(W_mid) + 1
    W_safe = np.where(np.abs(W_mid) < 1e-12, 1e-12, W_mid)
    kap = np.sqrt(W_safe + 0j)
    e2 = np.exp(-2.0 * h * kap)
    th = (1.0 - e2) / (1.0 + e2)
    PL = np.sqrt(W_m + 0j)
    for j in range(ip):
        PL = kap[j] * (PL + kap[j] * th[j]) / (kap[j] + PL * th[j])
    PR = np.sqrt(W_p + 0j)
    for j in range(N - 2, ip - 1, -1):
        PR = kap[j] * (PR + kap[j] * th[j]) / (kap[j] + PR * th[j])
    return (PL + PR).real


def riccati_zero_mode(z, W_mid, W_m, W_p, w, h, ip):
    """Exact L^2-normalized zero-mode eigenfunction psi(z) and Ie = int e^(-w z) psi^2 dz of the piecewise-constant Riccati operator."""
    N = len(z)
    W_safe = np.where(np.abs(W_mid) < 1e-12, 1e-12, W_mid)
    kap = np.sqrt(W_safe + 0j)
    e2 = np.exp(-2.0 * h * kap)
    th = (1.0 - e2) / (1.0 + e2)
    PL = np.empty(N, dtype=np.complex128)
    PR = np.empty(N, dtype=np.complex128)
    PL[0] = np.sqrt(W_m + 0j)
    for j in range(ip):
        PL[j + 1] = kap[j] * (PL[j] + kap[j] * th[j]) / (kap[j] + PL[j] * th[j])
    PR[-1] = np.sqrt(W_p + 0j)
    for j in range(N - 2, ip - 1, -1):
        PR[j] = kap[j] * (PR[j + 1] + kap[j] * th[j]) / (kap[j] + PR[j + 1] * th[j])
    log_u = np.zeros(N, dtype=np.float64)
    for j in range(ip - 1, -1, -1):
        rat = PL[j] / kap[j]
        step = (np.exp(kap[j] * h) * (0.5 * (1.0 + rat) + 0.5 * (1.0 - rat) * e2[j])).real
        log_u[j] = log_u[j + 1] - np.log(step)
    for j in range(ip, N - 1):
        rat = PR[j + 1] / kap[j]
        step = (np.exp(kap[j] * h) * (0.5 * (1.0 + rat) + 0.5 * (1.0 - rat) * e2[j])).real
        log_u[j + 1] = log_u[j] - np.log(step)
    u = np.exp(log_u)
    km = np.sqrt(W_m)
    kp = np.sqrt(W_p)
    norm2 = np.trapezoid(u**2, z) + u[0]**2 / (2.0 * km) + u[-1]**2 / (2.0 * kp)
    psi = u / np.sqrt(norm2)
    Ie = (np.trapezoid(np.exp(-w * z) * psi**2, z)
          + np.exp(-w * z[0]) * psi[0]**2 / (2.0 * km - w)
          + np.exp(-w * z[-1]) * psi[-1]**2 / (2.0 * kp + w))
    return psi, Ie


def tune_riccati_zero_mode(z, Vpp, Vppm, ls, lm, w, a_scale):
    """Tune c_sym so the exact piecewise-constant Riccati operator has lambda_0 = 0 (eliminating FD-vs-Riccati O(h^2) pole mismatch)."""
    h = z[1] - z[0]
    ip = np.argmin(np.abs(z))
    W_m = Vpp[0] + 0.25 * w**2
    W_p = Vpp[-1] + 0.25 * w**2
    c0 = 0.0
    for _ in range(4):
        l0, psi_fd = find_ground_state(z, Vpp + c0 * ls + 0.25 * w**2)
        if abs(l0) < 1e-8 * a_scale**2:
            break
        c0 -= l0 / np.trapezoid(psi_fd**2 * ls, z)
    f0 = riccati_wronskian_at_0(Vppm + c0 * lm + 0.25 * w**2, W_m, W_p, h, ip)
    dc = 0.04 * a_scale**2
    if f0 > 0.0:
        hi, lo = c0, c0 - dc
        while riccati_wronskian_at_0(Vppm + lo * lm + 0.25 * w**2, W_m, W_p, h, ip) > 0.0:
            hi = lo; dc *= 2.0; lo -= dc
    else:
        lo, hi = c0, c0 + dc
        while riccati_wronskian_at_0(Vppm + hi * lm + 0.25 * w**2, W_m, W_p, h, ip) < 0.0:
            lo = hi; dc *= 2.0; hi += dc
    c_sym = brentq(lambda c: riccati_wronskian_at_0(Vppm + c * lm + 0.25 * w**2, W_m, W_p, h, ip),
                   lo, hi, xtol=1e-12 * max(1.0, a_scale**2))
    psi, Ie = riccati_zero_mode(z, Vppm + c_sym * lm + 0.25 * w**2, W_m, W_p, w, h, ip)
    assert np.all(psi > 0.0), "Riccati zero mode must be nodeless ground state"
    return c_sym, psi, Ie


def _nu_nodes_for_k(k_perp, W_m, W_p, eta, vw, a_scale, pts_nu, wts_nu, overdamped=False):
    """Build adaptive Gauss-Legendre frequency panels for a given transverse momentum k_perp."""
    if overdamped:
        s_lo = max(k_perp**2, 1e-6 * a_scale**2)
        s_hi = k_perp**2 + max(0.5 * (W_m + W_p), a_scale**2)
        nu_split = np.sqrt(s_lo * s_hi)
        th1_b = np.arctan(np.sqrt(nu_split / s_lo))
        th1 = 0.5 * th1_b * (pts_nu + 1.0)
        w1 = 0.5 * th1_b * wts_nu
        nu1 = s_lo * np.tan(th1)**2
        dnu1 = 2.0 * s_lo * np.tan(th1) / np.cos(th1)**2
        th2_a = np.arctan(np.sqrt(nu_split / s_hi))
        th2_b = 0.5 * np.pi
        th2 = 0.5 * (th2_b - th2_a) * pts_nu + 0.5 * (th2_b + th2_a)
        w2 = 0.5 * (th2_b - th2_a) * wts_nu
        nu2 = s_hi * np.tan(th2)**2
        dnu2 = 2.0 * s_hi * np.tan(th2) / np.cos(th2)**2
        nu_k = np.concatenate([nu1, nu2])
        w_k = np.concatenate([w1 * dnu1, w2 * dnu2])
        return k_perp**2 - 1j * nu_k, (2.0 / np.pi) * w_k

    gamma = 1.0 / np.sqrt(1.0 - vw**2)
    gamma_eta = eta * gamma
    nu_zero = k_perp**2 / max(gamma_eta, 1e-12)
    nu_res = np.sqrt(k_perp**2 + max(0.5 * (W_m + W_p), 0.0))
    nl, wl = [], []
    if gamma_eta > 2.0 * nu_res:
        nu_rel = max(nu_res**2 / gamma_eta, 2.0 * nu_zero)
        sc1 = max(nu_zero, 1e-6 * a_scale)
        nu_cut = np.sqrt(sc1 * nu_rel)
        tb1 = np.arctan(nu_cut / sc1)
        th = 0.5 * tb1 * (pts_nu + 1.0)
        nl.append(sc1 * np.tan(th))
        wl.append(0.5 * tb1 * wts_nu * sc1 / np.cos(th)**2)
        ta2 = np.arctan(nu_cut / nu_rel)
        tb2 = np.arctan(gamma_eta / nu_rel)
        th = 0.5 * (tb2 - ta2) * pts_nu + 0.5 * (tb2 + ta2)
        nl.append(nu_rel * np.tan(th))
        wl.append(0.5 * (tb2 - ta2) * wts_nu * nu_rel / np.cos(th)**2)
        ta3 = 0.25 * np.pi
        tb3 = 0.5 * np.pi
        th = 0.5 * (tb3 - ta3) * pts_nu + 0.5 * (tb3 + ta3)
        nl.append(gamma_eta * np.tan(th))
        wl.append(0.5 * (tb3 - ta3) * wts_nu * gamma_eta / np.cos(th)**2)
    else:
        Gam = max(0.5 * gamma_eta, 1e-6 * a_scale)
        th_split = min(0.5, np.sqrt(max(Gam / nu_res, 1e-12)))
        nu_lo = 0.0
        if nu_zero < 0.25 * nu_res:
            nu_lo = min(0.5 * nu_res, 10.0 * nu_zero + 0.1 * nu_res)
            sc1 = max(nu_zero, 1e-6 * a_scale)
            tb = np.arctan(nu_lo / sc1)
            th = 0.5 * tb * (pts_nu + 1.0)
            nl.append(sc1 * np.tan(th))
            wl.append(0.5 * tb * wts_nu * sc1 / np.cos(th)**2)
        th_max = np.arccos(min(nu_lo / nu_res, 1.0))
        if th_max > 0.0:
            t_b = np.arcsinh(th_max / th_split)
            t = 0.5 * t_b * (pts_nu + 1.0)
            dt = 0.5 * t_b * wts_nu
            th = th_split * np.sinh(t)
            dth = th_split * np.cosh(t) * dt
            nl.append(nu_res * np.cos(th))
            wl.append(dth * nu_res * np.sin(th))
        t_a = np.arcsinh((0.25 * np.pi) / th_split)
        t = 0.5 * t_a * (pts_nu + 1.0)
        dt = 0.5 * t_a * wts_nu
        th = th_split * np.sinh(t)
        dth = th_split * np.cosh(t) * dt
        nl.append(nu_res / np.cos(th))
        wl.append(dth * nu_res * np.tan(th) / np.cos(th))
        thC = 0.125 * np.pi * pts_nu + 0.375 * np.pi
        dthC = 0.125 * np.pi * wts_nu
        nl.append(nu_res / np.cos(thC))
        wl.append(dthC * nu_res * np.tan(thC) / np.cos(thC))
    nu_k = np.concatenate(nl)
    w_k = np.concatenate(wl)
    return k_perp**2 - nu_k**2 - 1j * gamma_eta * nu_k, (2.0 * eta / np.pi) * w_k


def compute_C_k(z_grid, M2_mid, M2_m, M2_p, eta, vw, k_perp, a_scale,
                n_seg=24, overdamped=False, w0_od=None):
    """Exact equal-time correlator C(z, z; k_perp) (in units T = 1)."""
    pts_nu, wts_nu = np.polynomial.legendre.leggauss(n_seg)
    w0 = w0_od if overdamped else (eta * vw / np.sqrt(1.0 - vw**2))
    W_mid = M2_mid + 0.25 * w0**2
    W_m = M2_m + 0.25 * w0**2
    W_p = M2_p + 0.25 * w0**2
    sh, wk = _nu_nodes_for_k(k_perp, W_m, W_p, eta, vw, a_scale, pts_nu, wts_nu, overdamped)
    I = compute_I_batch(W_mid, W_m, W_p, w0, z_grid[1] - z_grid[0], sh)
    return I @ wk


def compute_c3(z_grid, dM2_dz_fn, eta, vw):
    """Closed-form WKB-Boltzmann O(1/k_perp^3) wake coefficient c_3(z) (T = 1)."""
    if vw == 0.0:
        return np.zeros_like(z_grid)
    gamma = 1.0 / np.sqrt(1.0 - vw**2)
    u_pts, u_wts = np.polynomial.laguerre.laggauss(24)
    th_pts, th_wts = np.polynomial.legendre.leggauss(48)
    th = 0.5 * np.pi * th_pts
    wth = 0.5 * np.pi * th_wts
    s = np.tan(th)
    ds = 1.0 / np.cos(th)**2
    sq = np.sqrt(1.0 + s**2)
    shift_su = (gamma / eta) * ((s + vw * sq) / sq)[:, None] * u_pts[None, :]
    wt_s = (vw * gamma / (4.0 * np.pi * eta)) * wth * ds / (1.0 + s**2)**2
    dm2 = dM2_dz_fn(z_grid[:, None, None] - shift_su[None, :, :])
    return np.einsum('s,zsu,u->z', wt_s, dm2, u_wts)


def compute_G_exact(
    z_grid, M2_grid, M2_mid, M2_m, M2_p, dM2_dz_fn,
    eta, vw, a_scale,
    zero_prof=None, mu_IR=None,
    overdamped=False, w0_od=None,
    k_max_factor=16.0, k_min_factor=0.015, n_k=40, n_nu_seg=24
):
    """
    Full dimReg-renormalized coinciding-point equal-time propagator G(z) (T = 1),
    computed in a single vectorized (k_perp, nu) Riccati-Wronskian sweep.
    """
    if mu_IR is None:
        mu_IR = a_scale
    has_zero = zero_prof is not None
    if not has_zero:
        zero_prof = np.zeros_like(z_grid)
        k_min = 0.0
    else:
        k_min = k_min_factor * a_scale

    w0 = w0_od if overdamped else (eta * vw / np.sqrt(1.0 - vw**2))
    W_mid = M2_mid + 0.25 * w0**2
    W_m = M2_m + 0.25 * w0**2
    W_p = M2_p + 0.25 * w0**2

    k_mid = 2.0 * a_scale
    k_max = k_max_factor * a_scale
    pts_k, wts_k = np.polynomial.legendre.leggauss(n_k // 2)
    s1 = 0.5 * (pts_k + 1.0)
    k1 = k_min + (k_mid - k_min) * s1**2
    dk1 = (k_mid - k_min) * 2.0 * s1 * 0.5 * wts_k
    lnk = 0.5 * (np.log(k_max) - np.log(k_mid)) * pts_k + 0.5 * (np.log(k_max) + np.log(k_mid))
    k2 = np.exp(lnk)
    dk2 = k2 * 0.5 * (np.log(k_max) - np.log(k_mid)) * wts_k
    k_arr = np.concatenate([k1, k2])
    dk_arr = np.concatenate([dk1, dk2])

    pts_nu, wts_nu = np.polynomial.legendre.leggauss(n_nu_seg)
    shifts, weights = [], []
    for k, dk in zip(k_arr, dk_arr):
        sh, wk = _nu_nodes_for_k(k, W_m, W_p, eta, vw, a_scale, pts_nu, wts_nu, overdamped)
        shifts.append(sh)
        weights.append((k * dk / (2.0 * np.pi)) * wk)
    if has_zero:
        sh0, wk0 = _nu_nodes_for_k(k_min, W_m, W_p, eta, vw, a_scale, pts_nu, wts_nu, overdamped)
        shifts.append(sh0)
        weights.append((k_min**2 / (4.0 * np.pi)) * wk0)

    shift_all = np.concatenate(shifts)
    w_all = np.concatenate(weights)
    I_all = compute_I_batch(W_mid, W_m, W_p, w0, z_grid[1] - z_grid[0], shift_all)
    G_Ck = I_all @ w_all

    m_ref2 = max(M2_p, a_scale**2)
    sub_free = np.sum((k_arr * dk_arr / (2.0 * np.pi)) / (2.0 * np.sqrt(k_arr**2 + m_ref2)))
    sub_zero = np.sum((k_arr * dk_arr / (2.0 * np.pi)) / k_arr**2) if has_zero else 0.0
    if has_zero:
        sub_free += (np.sqrt(k_min**2 + m_ref2) - np.sqrt(m_ref2)) / (4.0 * np.pi)
        sub_zero += 1.0 / (4.0 * np.pi)

    c3 = np.zeros_like(z_grid) if overdamped else compute_c3(z_grid, dM2_dz_fn, eta, vw)
    G_free_dimreg = -np.sqrt(m_ref2) / (4.0 * np.pi)
    G_zero_log = (zero_prof / (2.0 * np.pi)) * np.log(k_max / mu_IR) if has_zero else 0.0
    G_tail = (0.25 * (m_ref2 - M2_grid) + c3) / (2.0 * np.pi * np.sqrt(k_max**2 + m_ref2))
    return G_free_dimreg + G_Ck - sub_free - sub_zero * zero_prof + G_zero_log + G_tail


# =============================================================================
# DASHKO & EKSTEDT (2411.05075) BASELINE & 3D BOUNCE NUCLEATION SOLVER
# =============================================================================

def dV_cq(phi, x, y): return y * phi - 0.5 * phi**2 + x * phi**3
def d2V_cq(phi, x, y): return y - phi + 3.0 * x * phi**2
def d3V_cq(phi, x, y): return -1.0 + 6.0 * x * phi


def Vpp_cq_z(z, x, y, phi_b, a):
    az = np.clip(a * z, -300.0, 300.0)
    phi = 0.5 * phi_b * (1.0 + np.tanh(az))
    return y - phi + 3.0 * x * phi**2


def dVpp_cq_dz(z, x, y, phi_b, a):
    az = np.clip(a * z, -300.0, 300.0)
    phi = 0.5 * phi_b * (1.0 + np.tanh(az))
    dphi = 0.5 * phi_b * a / np.cosh(az)**2
    return (-1.0 + 6.0 * x * phi) * dphi


def solve_y_nucl_Sb(x, S_target=126.0):
    """Compute nucleation parameter y_nucl(x) where 3D critical bubble action S_b = S_target."""
    def S_b(y):
        if 18.0 * x * y >= 1.0:
            return 1e9
        disc = np.sqrt(1.0 - 16.0 * x * y)
        pb = (1.0 + disc) / (4.0 * x)
        pesc = (1.0 - np.sqrt(1.0 - 18.0 * x * y)) / (3.0 * x)
        rmin = 1e-4 / np.sqrt(y)
        rmax = 60.0 / np.sqrt(y)
        def shoot(p0):
            vp0 = dV_cq(p0, x, y)
            y0 = [p0 + vp0 * rmin**2 / 6.0, vp0 * rmin / 3.0]
            def rhs(r, Y): return [Y[1], dV_cq(Y[0], x, y) - (2.0 / r) * Y[1]]
            def eu(r, Y): return Y[1]
            eu.terminal = True; eu.direction = 1
            def eo(r, Y): return Y[0]
            eo.terminal = True; eo.direction = -1
            sol = solve_ivp(rhs, [rmin, rmax], y0, events=[eu, eo], rtol=1e-6, atol=1e-8)
            return (+1 if len(sol.t_events[1]) > 0 else -1), sol
        ulo = -np.log(pb - (pesc + 1e-6 * (pb - pesc)))
        uhi = -np.log(1e-12 * (pb - pesc))
        for _ in range(34):
            um = 0.5 * (ulo + uhi)
            s, _ = shoot(pb - np.exp(-um))
            if s > 0:
                uhi = um
            else:
                ulo = um
        _, sol = shoot(pb - np.exp(-0.5 * (ulo + uhi)))
        idx = np.argmin(np.abs(sol.y[0]))
        r, dph = sol.t[:idx + 1], sol.y[1][:idx + 1]
        return (4.0 * np.pi / 3.0) * np.trapezoid(r**2 * dph**2, r)
    y_max = 1.0 / (18.0 * x) - 1e-5 / x
    y_lo = 0.05 / (18.0 * x)
    return brentq(lambda y: S_b(y) - S_target, y_lo, y_max, xtol=1e-5)


def compute_G_DE_k_ode(z_grid, x, y, k):
    """Static Dashko-Ekstedt operator Green's function G_DE(z, z; k) via DOP853 Riccati."""
    phi_b, a, w0 = solve_cubic_quartic_LO(x, y)
    W_m = y + 0.25 * w0**2
    W_p = (y - phi_b + 3.0 * x * phi_b**2) + 0.25 * w0**2
    def rhs_L(z, P): return (Vpp_cq_z(z, x, y, phi_b, a) + 0.25 * w0**2 + k**2) - P**2
    def rhs_R(s, P): return (Vpp_cq_z(-s, x, y, phi_b, a) + 0.25 * w0**2 + k**2) - P**2
    sol_L = solve_ivp(rhs_L, [z_grid[0], z_grid[-1]], [np.sqrt(W_m + k**2)],
                      t_eval=z_grid, method='DOP853', rtol=1e-10, atol=1e-12)
    sol_R = solve_ivp(rhs_R, [-z_grid[-1], -z_grid[0]], [np.sqrt(W_p + k**2)],
                      t_eval=-z_grid[::-1], method='DOP853', rtol=1e-10, atol=1e-12)
    return 1.0 / (sol_L.y[0] + sol_R.y[0][::-1])


def compute_G_DE(z_grid, x, y, mu_zero=1.0, k_max_factor=20.0, n_k=36):
    """Reproduce Dashko & Ekstedt (2411.05075) static coinciding-point propagator G_DE(z)."""
    phi_b, a, w0 = solve_cubic_quartic_LO(x, y)
    W = Vpp_cq_z(z_grid, x, y, phi_b, a) + 0.25 * w0**2
    W_m = y + 0.25 * w0**2
    W_p = (y - phi_b + 3.0 * x * phi_b**2) + 0.25 * w0**2
    dphi = 0.5 * phi_b * a / np.cosh(np.clip(a * z_grid, -300.0, 300.0))**2
    N_phi = (0.5 * phi_b)**2 * a * sech4_laplace(w0 / a)
    psi0_sq = (dphi**2 * np.exp(-w0 * z_grid)) / N_phi

    k_min, k_mid, k_max = 0.01 * a, 2.0 * a, k_max_factor * a
    pts, wts = np.polynomial.legendre.leggauss(n_k // 2)
    s1 = 0.5 * (pts + 1.0)
    k1 = k_min + (k_mid - k_min) * s1**2
    dk1 = (k_mid - k_min) * 2.0 * s1 * 0.5 * wts
    lnk = 0.5 * (np.log(k_max) - np.log(k_mid)) * pts + 0.5 * (np.log(k_max) + np.log(k_mid))
    k2 = np.exp(lnk)
    dk2 = k2 * 0.5 * (np.log(k_max) - np.log(k_mid)) * wts
    k_arr = np.concatenate([k1, k2, [k_min]])
    k2_arr = k_arr**2

    def rhs_L(z, P): return (Vpp_cq_z(z, x, y, phi_b, a) + 0.25 * w0**2 + k2_arr) - P * P
    def rhs_R(s, P): return (Vpp_cq_z(-s, x, y, phi_b, a) + 0.25 * w0**2 + k2_arr) - P * P
    sol_L = solve_ivp(rhs_L, [z_grid[0], z_grid[-1]], np.sqrt(W_m + k2_arr),
                      t_eval=z_grid, method='DOP853', rtol=1e-9, atol=1e-11)
    sol_R = solve_ivp(rhs_R, [-z_grid[-1], -z_grid[0]], np.sqrt(W_p + k2_arr),
                      t_eval=-z_grid[::-1], method='DOP853', rtol=1e-9, atol=1e-11)
    G_all = 1.0 / (sol_L.y.T + sol_R.y[:, ::-1].T)
    w_k = np.concatenate([(k_arr[:-1] * np.concatenate([dk1, dk2])) / (2.0 * np.pi), [k_min**2 / (4.0 * np.pi)]])
    G_int = (G_all - 1.0 / (2.0 * np.sqrt(k2_arr[None, :] + W_p)) - psi0_sq[:, None] / k2_arr[None, :]) @ w_k
    G_free = -np.sqrt(W_p) / (4.0 * np.pi)
    G_log = (psi0_sq / (2.0 * np.pi)) * np.log(k_max / mu_zero)
    G_tail = (W_p - W) / (8.0 * np.pi * np.sqrt(k_max**2 + W_p))
    return G_free + G_int + G_log + G_tail, psi0_sq


def find_ground_state(z, W_grid):
    h = z[1] - z[0]
    vals, vecs = eigh_tridiagonal(2.0 / h**2 + W_grid[1:-1], -np.ones(len(z) - 3) / h**2,
                                  select='i', select_range=(0, 0))
    psi = np.zeros_like(z); psi[1:-1] = vecs[:, 0] / np.sqrt(h)
    if psi[np.argmax(np.abs(psi))] < 0.0:
        psi = -psi
    return vals[0], psi


# =============================================================================
# STANDARD MODEL KNR POTENTIAL & GOLDSTONE DEFINITIONS (used in Suites 1D & 7)
# =============================================================================

V0, MW, MZ, MT = 246.0, 80.4, 91.2, 174.0
AB, AF = 49.78019250, 3.111262032
GSTAR = 106.75; A_RAD = (np.pi**2 / 90.0) * GSTAR
D_COEFF = (2.0 * MW**2 + MZ**2 + 2.0 * MT**2) / (8.0 * V0**2)
B_COEFF = (3.0 / (64.0 * np.pi**2 * V0**4)) * (2.0 * MW**4 + MZ**4 - 4.0 * MT**4)
E_KNR = 1.5 * (4.0 * (MW / V0)**3 + 2.0 * (MZ / V0)**3) / (12.0 * np.pi)


def sm_params(mh, T):
    T0 = np.sqrt((mh**2 - 8.0 * B_COEFF * V0**2) / (4.0 * D_COEFF))
    lam_T = mh**2 / (2.0 * V0**2) - (3.0 / (16.0 * np.pi**2 * V0**4)) * (
        2.0 * MW**4 * np.log(MW**2 / (AB * T**2))
        + MZ**4 * np.log(MZ**2 / (AB * T**2))
        - 4.0 * MT**4 * np.log(MT**2 / (AF * T**2))
    )
    return T0, lam_T, 2.0 * D_COEFF * (T**2 - T0**2), 6.0 * E_KNR * T


def V_sm(h, mh, T):
    _, l, m2, a3 = sm_params(mh, T); return 0.5 * m2 * h**2 - (1.0 / 6.0) * a3 * h**3 + 0.25 * l * h**4
def dV_sm(h, mh, T):
    _, l, m2, a3 = sm_params(mh, T); return m2 * h - 0.5 * a3 * h**2 + l * h**3
def d2V_sm(h, mh, T):
    _, l, m2, a3 = sm_params(mh, T); return m2 - a3 * h + 3.0 * l * h**2
def d3V_sm(h, mh, T):
    _, l, m2, a3 = sm_params(mh, T); return -a3 + 6.0 * l * h
def mG2_sm(h, mh, T):
    """Landau-gauge (xi = 0) Goldstone mass squared m_G^2(h) = V_hard'(h) / h."""
    _, l, m2, a3 = sm_params(mh, T); return m2 - 0.5 * a3 * h + l * h**2
def dmG2_dh_sm(h, mh, T):
    _, l, m2, a3 = sm_params(mh, T); return -0.5 * a3 + 2.0 * l * h


# =============================================================================
# SUITE 1: ANALYTICAL IDENTITIES & PHYSICAL LIMITS (INCLUDING GOLDSTONE 1D)
# =============================================================================

def run_suite_1():
    print("=" * 95)
    print("SUITE 1: Analytical Identities & Physical Limits (Radial & Landau-Gauge Goldstones)")
    print("=" * 95)
    # 1A: Homogeneous bulk Lorentz invariance across (vw, eta)
    z_hom = np.linspace(-2.0, 2.0, 9)
    m2 = 0.542
    k_test = 0.5
    C_exact_bulk = 0.5 / np.sqrt(k_test**2 + m2)
    G_exact_bulk = -np.sqrt(m2) / (4.0 * np.pi)
    max_rel_C = 0.0
    max_rel_G = 0.0
    for eta in [0.01, 0.1, 1.0, 10.0]:
        for vw in [0.0, 0.1, 0.5, 0.8, 0.95]:
            od = (vw == 0.0)
            w0_od = eta if od else None
            C = compute_C_k(z_hom, np.full(8, m2), m2, m2, eta, vw, k_test, 1.0,
                            n_seg=24, overdamped=od, w0_od=w0_od)
            G = compute_G_exact(z_hom, np.full(9, m2), np.full(8, m2), m2, m2,
                                lambda q: np.zeros_like(q), eta, vw, 1.0,
                                overdamped=od, w0_od=w0_od, n_k=36, n_nu_seg=24)
            max_rel_C = max(max_rel_C, np.max(np.abs(C - C_exact_bulk)) / C_exact_bulk)
            max_rel_G = max(max_rel_G, np.max(np.abs(G - G_exact_bulk)) / abs(G_exact_bulk))
    print(f"  [1A] Bulk Lorentz invariance (eta in {{0.01,0.1,1,10}}, vw in [0,0.95]):")
    print(f"       max rel err C(0;k) = {max_rel_C:.2e} (< 1e-5),  max rel err G_bulk = {max_rel_G:.2e} (< 1e-4)")
    assert max_rel_C < 1e-5 and max_rel_G < 1e-4

    # 1B: Static functional identity & strict positivity of dissipative pressure
    m_m2, m_p2 = 0.542, 1.800
    z_k = np.linspace(-12.0, 12.0, 321)
    zm_k = 0.5 * (z_k[:-1] + z_k[1:])
    M2_k = 0.5 * (m_m2 + m_p2) + 0.5 * (m_p2 - m_m2) * np.tanh(z_k)
    M2_km = 0.5 * (m_m2 + m_p2) + 0.5 * (m_p2 - m_m2) * np.tanh(zm_k)
    dM2_k = lambda q: 0.5 * (m_p2 - m_m2) / np.cosh(np.clip(q, -300.0, 300.0))**2
    G_stat = compute_G_exact(z_k, M2_k, M2_km, m_m2, m_p2, dM2_k,
                             eta=1.0, vw=0.0, a_scale=1.0, overdamped=True, w0_od=0.0,
                             k_max_factor=20.0, n_k=44, n_nu_seg=24)
    lhs_stat = 0.5 * np.trapezoid(dM2_k(z_k) * G_stat, z_k)
    rhs_stat = -(m_p2**1.5 - m_m2**1.5) / (12.0 * np.pi)
    rel_stat = abs(lhs_stat - rhs_stat) / abs(rhs_stat)
    print(f"  [1B] Static functional identity (1/2) int dM2 G_stat dz = -(M_+^3 - M_-^3)/(12pi):")
    print(f"       LHS = {lhs_stat:+.7f},  RHS = {rhs_stat:+.7f},  rel err = {rel_stat:.2e}")
    assert rel_stat < 6e-4

    G_hom_k = -np.sqrt(M2_k) / (4.0 * np.pi)
    p_diss = []
    for vw in [0.1, 0.3, 0.5, 0.7]:
        G_v = compute_G_exact(z_k, M2_k, M2_km, m_m2, m_p2, dM2_k,
                              eta=1.0, vw=vw, a_scale=1.0, overdamped=False,
                              k_max_factor=20.0, n_k=44, n_nu_seg=24)
        Pd = 0.5 * np.trapezoid(dM2_k(z_k) * (G_v - G_hom_k), z_k)
        p_diss.append((vw, Pd))
        assert Pd > 0.0
    print("       Dissipative wake pressure P_diss(vw) [eta=1]: " +
          ", ".join(f"vw={v:.1f}: {p:+.5f}" for v, p in p_diss) + " (all > 0)")

    # 1C: Exact capillary zero-mode decoupling theorem & mu_IR invariance vs DE drift
    print("  [1C] Capillary zero-mode decoupling theorem & mu_IR invariance:")
    for x, y in [(0.05, 0.542), (0.20, 0.23301), (0.50, 0.103)]:
        pb, a, w0 = solve_cubic_quartic_LO(x, y)
        z = np.linspace(-12.0 / a, 16.0 / a, 481)
        phi = 0.5 * pb * (1.0 + np.tanh(np.clip(a * z, -300.0, 300.0)))
        dphi = 0.5 * pb * a / np.cosh(np.clip(a * z, -300.0, 300.0))**2
        integrand = np.exp(-w0 * z) * dphi * d3V_cq(phi, x, y) * (dphi**2)
        rel_zm = abs(np.trapezoid(integrand, z)) / np.trapezoid(np.abs(integrand), z)
        assert rel_zm < 1e-13
        print(f"       x={x:.2f}, y={y:.5f}: |int e^(-w0 z) phi' V''' (phi')^2| / int |...| = {rel_zm:.2e}")

    x, y = 0.50, 0.103
    pb, a, w0 = solve_cubic_quartic_LO(x, y)
    z = np.linspace(-10.0 / a, 14.0 / a, 361)
    zm = 0.5 * (z[:-1] + z[1:])
    phi = 0.5 * pb * (1.0 + np.tanh(np.clip(a * z, -300.0, 300.0)))
    dphi = 0.5 * pb * a / np.cosh(np.clip(a * z, -300.0, 300.0))**2
    wt = dphi * np.exp(-w0 * z)
    denom = np.trapezoid(dphi * wt, z)
    dw_pct = lambda G: -100.0 * np.trapezoid(wt * 0.5 * G * d3V_cq(phi, x, y), z) / denom / w0
    Vpp = d2V_cq(phi, x, y)
    Vpp_m = Vpp_cq_z(zm, x, y, pb, a)
    N1 = (0.5 * pb)**2 * a * sech4_laplace(w0 / a)
    N2 = (0.5 * pb)**2 * a * sech4_laplace(2.0 * w0 / a)
    vw = 0.5
    gamma = 1.0 / np.sqrt(1.0 - vw**2)
    eta = w0 / (gamma * vw)
    zp = (1.0 / gamma) * (N2 / N1**2) * dphi**2

    G_ex_a = compute_G_exact(z, Vpp, Vpp_m, y, y - pb + 3 * x * pb**2,
                             lambda q: dVpp_cq_dz(q, x, y, pb, a),
                             eta, vw, a, zero_prof=zp, mu_IR=a, n_k=40, n_nu_seg=24)
    G_ex_1 = G_ex_a + (zp / (2.0 * np.pi)) * np.log(a / 1.0)
    G_ex_2 = G_ex_a + (zp / (2.0 * np.pi)) * np.log(a / 2.0)
    dw_ex_a, dw_ex_1, dw_ex_2 = dw_pct(G_ex_a), dw_pct(G_ex_1), dw_pct(G_ex_2)
    G_de1, psi0_sq = compute_G_DE(z, x, y, mu_zero=1.0)
    dw_de_a = dw_pct(G_de1 + (psi0_sq / (2.0 * np.pi)) * np.log(1.0 / a))
    dw_de_1 = dw_pct(G_de1)
    dw_de_2 = dw_pct(G_de1 - (psi0_sq / (2.0 * np.pi)) * np.log(2.0))
    print(f"       x=0.50 mu_IR test [a={a:.4f}]:")
    print(f"         Lorentz-consistent (vw=0.5): mu=a: {dw_ex_a:+.4f}%, mu=1: {dw_ex_1:+.4f}%, mu=2: {dw_ex_2:+.4f}% (spread {max(abs(dw_ex_1-dw_ex_a), abs(dw_ex_2-dw_ex_a)):.2e}%)")
    print(f"         Dashko-Ekstedt static      : mu=a: {dw_de_a:+.2f}%, mu=1: {dw_de_1:+.2f}%, mu=2: {dw_de_2:+.2f}% (spurious drift {dw_de_2-dw_de_a:+.2f}%)")
    assert max(abs(dw_ex_1 - dw_ex_a), abs(dw_ex_2 - dw_ex_a)) < 1e-11

    # 1D: Landau-gauge Goldstone zero-mode decoupling, pole cancellation, tachyonic undamped bound state & DE drift
    print("  [1D] Landau-gauge (xi=0) Goldstone zero-mode decoupling, spectrum & pole cancellation:")
    sm_ref_Tn = [(34.0, 71.1793), (45.0, 79.7849), (55.0, 88.6276), (65.0, 98.1667)]
    for mh, Tn in sm_ref_Tn:
        _, l, m2_s, a3 = sm_params(mh, Tn)
        hb = (a3 + np.sqrt(a3**2 - 16.0 * l * m2_s)) / (4.0 * l)
        aw0 = hb * np.sqrt(l / 8.0)
        w0 = (hb / (2.0 * aw0)) * (1.5 * l * hb - 0.5 * a3)
        z_ext = np.linspace(-15.0 / aw0, 60.0 / aw0, 2001)
        h_ext = 0.5 * hb * (1.0 + np.tanh(np.clip(aw0 * z_ext, -300.0, 300.0)))
        dh_ext = 0.5 * hb * aw0 / np.cosh(np.clip(aw0 * z_ext, -300.0, 300.0))**2
        wt_ext = dh_ext * np.exp(-w0 * z_ext)
        den_ext = np.trapezoid(dh_ext * wt_ext, z_ext)
        dmG2_ext = dmG2_dh_sm(h_ext, mh, Tn)
        NG1 = np.trapezoid(np.exp(-w0 * z_ext) * h_ext**2, z_ext)
        zm_rel_G = abs(np.trapezoid(wt_ext * dmG2_ext * h_ext**2, z_ext)) / np.trapezoid(np.abs(wt_ext * dmG2_ext * h_ext**2), z_ext)
        # Dashko-Ekstedt static Goldstone operator (2411.05075 App. A.1) drift per 2x change in mu
        de_drift_2x = 100.0 * (3.0 * Tn * np.log(2.0) / (4.0 * np.pi * NG1)) * np.trapezoid(wt_ext * np.exp(-w0 * z_ext) * dmG2_ext * h_ext**2, z_ext) / den_ext / w0
        # Spectrum check on [-10/a, 20/a]: l0_G(w_G=w0) ~ 0 vs tachyonic l0_G(w_G=0) ~ -0.25*w0^2 < 0
        zg = np.linspace(-10.0 / aw0, 20.0 / aw0, 361)
        hg = 0.5 * hb * (1.0 + np.tanh(np.clip(aw0 * zg, -300.0, 300.0)))
        mG2_g = mG2_sm(hg, mh, Tn)
        l0_iso, _ = find_ground_state(zg, mG2_g + 0.25 * w0**2)
        l0_und, _ = find_ground_state(zg, mG2_g)
        assert zm_rel_G < 1e-14 and abs(l0_iso) / aw0**2 < 5e-4 and l0_und < -0.9 * 0.25 * w0**2
        print(f"       mh={mh:4.1f} GeV: |int wt dmG2 h^2|/int|...|={zm_rel_G:.2e}, l0_G(wG=w0)/a^2={l0_iso/aw0**2:+.2e}, "
              f"l0_G(wG=0)/a^2={l0_und/aw0**2:+.4f} [-w0^2/4a^2={-0.25*(w0/aw0)**2:+.4f}], DE_drift(2x mu)={de_drift_2x:+.3f} pp")

    # Pole cancellation, broken-phase dimReg log tail & exact mu_IR,G invariance at mh = 34 GeV
    mh, Tn = 34.0, 71.1793
    _, l, m2_s, a3 = sm_params(mh, Tn)
    hb = (a3 + np.sqrt(a3**2 - 16.0 * l * m2_s)) / (4.0 * l)
    aw0 = hb * np.sqrt(l / 8.0)
    w0 = (hb / (2.0 * aw0)) * (1.5 * l * hb - 0.5 * a3)
    eta_w = 0.3 * (2.37 / Tn) * hb**2
    vw0 = w0 / np.sqrt(eta_w**2 + w0**2)
    gamma = 1.0 / np.sqrt(1.0 - vw0**2)
    zg = np.linspace(-10.0 / aw0, 20.0 / aw0, 361)
    zmg = 0.5 * (zg[:-1] + zg[1:])
    hg = 0.5 * hb * (1.0 + np.tanh(np.clip(aw0 * zg, -300.0, 300.0)))
    hgm = 0.5 * hb * (1.0 + np.tanh(np.clip(aw0 * zmg, -300.0, 300.0)))
    dhg = 0.5 * hb * aw0 / np.cosh(np.clip(aw0 * zg, -300.0, 300.0))**2
    wtg = dhg * np.exp(-w0 * zg); deng = np.trapezoid(dhg * wtg, zg)
    mG2_g = mG2_sm(hg, mh, Tn); mG2_gm = mG2_sm(hgm, mh, Tn); dmG2_g = dmG2_dh_sm(hg, mh, Tn)
    lm_g = 1.0 / np.cosh(np.clip(aw0 * zmg, -300.0, 300.0))**2
    ls_g = 1.0 / np.cosh(np.clip(aw0 * zg, -300.0, 300.0))**2
    ip0 = np.argmin(np.abs(zg))
    c_pw = brentq(lambda c: riccati_wronskian_at_0(mG2_gm + c * lm_g + 0.25 * w0**2, m2_s + 0.25 * w0**2, 0.25 * w0**2, zg[1] - zg[0], ip0),
                  -0.02 * aw0**2, 0.02 * aw0**2, xtol=1e-13)
    mG2_gt = mG2_g + c_pw * ls_g; mG2_gmt = mG2_gm + c_pw * lm_g
    z_ext = np.linspace(-15.0 / aw0, 60.0 / aw0, 2001)
    h_ext = 0.5 * hb * (1.0 + np.tanh(np.clip(aw0 * z_ext, -300.0, 300.0)))
    NG1 = np.trapezoid(np.exp(-w0 * z_ext) * h_ext**2, z_ext)
    NG2 = np.trapezoid(np.exp(-2.0 * w0 * z_ext) * h_ext**2, z_ext)
    A_G0 = (1.0 / gamma) * (NG2 / NG1**2)
    zp_G = A_G0 * hg**2
    kp_test = 0.005 * aw0
    Ck_G = compute_C_k(zg, mG2_gmt, m2_s, 0.0, eta_w, vw0, kp_test, aw0, n_seg=18)
    pole_err = abs(Ck_G[ip0] - zp_G[ip0] / kp_test**2) / (zp_G[ip0] / kp_test**2)
    csGt = CubicSpline(zg, mG2_gt)
    GG_a = Tn * compute_G_exact(zg, mG2_gt, mG2_gmt, m2_s, 0.0,
                                lambda q: np.where((q >= zg[0]) & (q <= zg[-1]), csGt(np.clip(q, zg[0], zg[-1]), 1), 0.0),
                                eta_w, vw0, aw0, zero_prof=zp_G, mu_IR=aw0, n_k=36, n_nu_seg=18)
    dw_Ga = -100.0 * np.trapezoid(wtg * 1.5 * dmG2_g * GG_a, zg) / deng / w0
    dw_G2 = -100.0 * np.trapezoid(wtg * 1.5 * dmG2_g * (GG_a + Tn * (zp_G / (2.0 * np.pi)) * np.log(0.5)), zg) / deng / w0
    dw_G4 = -100.0 * np.trapezoid(wtg * 1.5 * dmG2_g * (GG_a + Tn * (zp_G / (2.0 * np.pi)) * np.log(0.25)), zg) / deng / w0
    i10 = np.argmin(np.abs(zg - 10.0 / aw0)); i20 = np.argmin(np.abs(zg - 20.0 / aw0))
    log_slope_num = GG_a[i20] - GG_a[i10]
    log_slope_pred = -(Tn * A_G0 * hb**2 / (4.0 * np.pi)) * np.log(2.0)
    log_rel = abs(log_slope_num - log_slope_pred) / abs(log_slope_pred)
    print(f"       mh=34 GeV Goldstone pole check (k=0.005a): C_GG(0)/T={Ck_G[ip0]:.2f} vs (A_G0/T) h^2/k^2={zp_G[ip0]/kp_test**2:.2f} (rel={pole_err:.2e})")
    print(f"       mh=34 GeV broken-phase dimReg log tail [G(20/a)-G(10/a)]: num={log_slope_num:+.3f} vs analytic={log_slope_pred:+.3f} (rel={log_rel:.2e})")
    print(f"       mh=34 GeV Goldstone mu_IR invariance: mu=a: {dw_Ga:+.4f}%, mu=2a: {dw_G2:+.4f}%, mu=4a: {dw_G4:+.4f}% (spread {max(abs(dw_G2-dw_Ga), abs(dw_G4-dw_Ga)):.2e}%)")
    GG_kmin = Tn * compute_G_exact(zg, mG2_gt, mG2_gmt, m2_s, 0.0,
                                   lambda q: np.where((q >= zg[0]) & (q <= zg[-1]), csGt(np.clip(q, zg[0], zg[-1]), 1), 0.0),
                                   eta_w, vw0, aw0, zero_prof=zp_G, mu_IR=aw0, k_min_factor=0.005, n_k=36, n_nu_seg=18)
    dw_Gk = -100.0 * np.trapezoid(wtg * 1.5 * dmG2_g * GG_kmin, zg) / deng / w0
    print(f"       mh=34 GeV Goldstone k_min invariance [0.015a vs 0.005a]: |diff|={abs(dw_Gk - dw_Ga):.4f} pp (< 0.01 pp)")
    assert abs(dw_Gk - dw_Ga) < 1e-2, f"Goldstone k_min drift too large: {dw_Gk - dw_Ga}"
    assert pole_err < 2e-3 and log_rel < 0.02 and max(abs(dw_G2 - dw_Ga), abs(dw_G4 - dw_Ga)) < 1e-11
    print("  ==> SUITE 1 PASSED\n")


# =============================================================================
# SUITE 2: 3-WAY CROSS-VERIFICATION (BAOAB MC vs LYAPUNOV vs RICCATI)
# =============================================================================

def discrete_lyapunov(z, x, y, vw, k_perp):
    """Exact stationary covariance of the discretized Langevin PDE."""
    pb, a, w0 = solve_cubic_quartic_LO(x, y)
    gamma = 1.0 / np.sqrt(1.0 - vw**2)
    eta = w0 / (gamma * vw)
    gamma_eta = w0 / vw
    N = len(z)
    dz = z[1] - z[0]
    mass2 = Vpp_cq_z(z, x, y, pb, a) + k_perp**2
    L = np.zeros((N, N))
    for i in range(1, N - 1):
        L[i, i] = 2.0 / dz**2 + mass2[i]
        L[i, i + 1] = -1.0 / dz**2 + w0 / (2.0 * dz)
        L[i, i - 1] = -1.0 / dz**2 - w0 / (2.0 * dz)
    L[0, 0] = 1.0 / dz**2 + mass2[0]; L[0, 1] = -1.0 / dz**2
    L[-1, -1] = 1.0 / dz**2 + mass2[-1]; L[-1, -2] = -1.0 / dz**2
    A = np.zeros((2 * N, 2 * N))
    A[:N, N:] = np.eye(N)
    A[N:, :N] = -L
    A[N:, N:] = -gamma_eta * np.eye(N)
    Q = np.zeros((2 * N, 2 * N))
    Q[N:, N:] = (2.0 * eta / dz) * np.eye(N)
    Sigma = solve_continuous_lyapunov(A, -Q)
    return np.diag(Sigma[:N, :N])


def run_baoab_mc(z, x, y, vw, k_perp, n_ens=2500, dt=0.02, t_therm=15.0, t_meas=25.0, seed=42):
    """Direct real-time stochastic BAOAB Langevin PDE ensemble simulation."""
    pb, a, w0 = solve_cubic_quartic_LO(x, y)
    gamma = 1.0 / np.sqrt(1.0 - vw**2)
    gamma_eta = w0 / vw
    N = len(z); dz = z[1] - z[0]
    mass2 = Vpp_cq_z(z, x, y, pb, a) + k_perp**2
    c1 = np.exp(-gamma_eta * dt)
    sigma_O = np.sqrt((1.0 - c1**2) / (gamma * dz))
    rng = np.random.default_rng(seed)
    phi = np.zeros((n_ens, N))
    pi = rng.normal(0.0, 1.0 / np.sqrt(gamma * dz), size=(n_ens, N))
    inv_dz2 = 1.0 / (dz * dz); w0_2dz = w0 / (2.0 * dz)

    def force(p):
        f = np.empty_like(p)
        f[:, 1:-1] = (p[:, 2:] - 2.0 * p[:, 1:-1] + p[:, :-2]) * inv_dz2 - w0_2dz * (p[:, 2:] - p[:, :-2]) - mass2[1:-1] * p[:, 1:-1]
        f[:, 0] = (p[:, 1] - p[:, 0]) * inv_dz2 - mass2[0] * p[:, 0]
        f[:, -1] = (p[:, -2] - p[:, -1]) * inv_dz2 - mass2[-1] * p[:, -1]
        return f

    F = force(phi)
    for _ in range(int(t_therm / dt)):
        pi += 0.5 * dt * F; phi += 0.5 * dt * pi
        pi = c1 * pi + sigma_O * rng.standard_normal(pi.shape)
        phi += 0.5 * dt * pi; F = force(phi); pi += 0.5 * dt * F
    n_blocks = 10
    steps_per = int(t_meas / dt) // n_blocks
    blks = np.zeros((n_blocks, N))
    for b in range(n_blocks):
        acc = np.zeros(N); cnt = 0
        for s in range(steps_per):
            pi += 0.5 * dt * F; phi += 0.5 * dt * pi
            pi = c1 * pi + sigma_O * rng.standard_normal(pi.shape)
            phi += 0.5 * dt * pi; F = force(phi); pi += 0.5 * dt * F
            if s % 10 == 0:
                acc += np.mean(phi**2, axis=0); cnt += 1
        blks[b] = acc / cnt
    return np.mean(blks, axis=0), np.std(blks, axis=0, ddof=1) / np.sqrt(n_blocks)


def run_suite_2():
    print("=" * 95)
    print("SUITE 2: 3-Way Verification (BAOAB Stochastic MC vs Discrete Lyapunov vs Continuum Riccati)")
    print("=" * 95)
    x, y, k_perp, vw = 0.05, 0.542, 0.5, 0.8
    pb, a, w0 = solve_cubic_quartic_LO(x, y)

    z121 = np.linspace(-12.0, 12.0, 121)
    C_lyap_121 = discrete_lyapunov(z121, x, y, vw, k_perp)
    mc_mean, mc_sem = run_baoab_mc(z121, x, y, vw, k_perp, n_ens=2500, dt=0.02, seed=42)
    G_de_121 = compute_G_DE_k_ode(z121, x, y, k_perp)

    print("  [2A] Identical-grid BAOAB MC (N_ens=2500) vs Exact Discrete Lyapunov vs DE (x=0.05, k=0.5, vw=0.8):")
    print("        z    |  MC Langevin (+/- SEM) | Disc. Lyap | z(MC-Lyap) |  DE static | z(MC-DE)")
    max_z = 0.0
    for zt in [-6.0, -2.0, -0.6, 0.0, 0.6, 2.0, 6.0]:
        i = np.argmin(np.abs(z121 - zt))
        z_lyap = (mc_mean[i] - C_lyap_121[i]) / mc_sem[i]
        z_de = (mc_mean[i] - G_de_121[i]) / mc_sem[i]
        max_z = max(max_z, abs(z_lyap))
        print(f"      {z121[i]:+5.2f}  | {mc_mean[i]:8.5f} +/- {mc_sem[i]:7.5f} | {C_lyap_121[i]:10.5f} | {z_lyap:+10.2f} | {G_de_121[i]:10.5f} | {z_de:+8.1f}")
    i0 = np.argmin(np.abs(z121))
    z_de_wall = abs((mc_mean[i0] - G_de_121[i0]) / mc_sem[i0])
    assert max_z < 3.0 and z_de_wall > 40.0

    print("  [2B] Continuum convergence of Discrete Lyapunov (L=16) vs Infinite-Domain Riccati:")
    z_ref = np.linspace(-16.0, 16.0, 321)
    zm_ref = 0.5 * (z_ref[:-1] + z_ref[1:])
    th_lat = np.linspace(0.0, np.pi, 4000)
    for vw_t in [0.5, 0.8]:
        gt = 1.0 / np.sqrt(1.0 - vw_t**2)
        et = w0 / (gt * vw_t)
        C_ricc = compute_C_k(z_ref, Vpp_cq_z(zm_ref, x, y, pb, a), y, y - pb + 3 * x * pb**2,
                             et, vw_t, k_perp, a, n_seg=28)
        for N in [121, 201]:
            zg = np.linspace(-16.0, 16.0, N)
            dz = zg[1] - zg[0]
            Cl = discrete_lyapunov(zg, x, y, vw_t, k_perp)
            im, i0, ip = np.argmin(np.abs(zg + 6.0)), N // 2, np.argmin(np.abs(zg - 6.0))
            rm, r0, rp = np.argmin(np.abs(z_ref + 6.0)), 160, np.argmin(np.abs(z_ref - 6.0))
            err0 = abs(Cl[i0] - C_ricc[r0]) / C_ricc[r0]
            R_lat = (4.0 / dz**2) * np.sin(0.5 * th_lat)**2 + k_perp**2 + y
            S_lat = (vw_t**2 / dz**2) * np.sin(th_lat)**2
            C_lat_fv = np.trapezoid(1.0 / (gt * (R_lat - S_lat)), th_lat) / (np.pi * dz)
            print(f"       vw={vw_t:.1f}, N={N:3d} (dz={dz:.3f}): C(-6)={Cl[im]:.5f} [lat={C_lat_fv:.5f}, cont={C_ricc[rm]:.5f}], "
                  f"C(0)={Cl[i0]:.5f} [Ricc={C_ricc[r0]:.5f}, err={100*err0:.3f}%], C(+6)={Cl[ip]:.5f} [cont={C_ricc[rp]:.5f}]")
        assert err0 < (0.008 if vw_t == 0.5 else 0.015)
    print("  ==> SUITE 2 PASSED\n")


# =============================================================================
# SUITE 3: WKB-BOLTZMANN c_3(z), vw -> 0 CONTINUITY & CONVERGENCE
# =============================================================================

def run_suite_3():
    print("=" * 95)
    print("SUITE 3: Closed-Form Large-k_perp WKB-Boltzmann c_3(z), vw -> 0 Limit & Convergence")
    print("=" * 95)
    x, y, vw = 0.05, 0.542, 0.8
    pb, a, w0 = solve_cubic_quartic_LO(x, y)
    gamma = 1.0 / np.sqrt(1.0 - vw**2)
    eta = w0 / (gamma * vw)
    z = np.linspace(-8.0, 8.0, 641)
    zm = 0.5 * (z[:-1] + z[1:])
    M2 = Vpp_cq_z(z, x, y, pb, a)
    M2m = Vpp_cq_z(zm, x, y, pb, a)
    c3_wkb = compute_c3(z, lambda q: dVpp_cq_dz(q, x, y, pb, a), eta, vw)
    c3_loc = (gamma * vw / (8.0 * eta)) * dVpp_cq_dz(z, x, y, pb, a)
    C_k40 = compute_C_k(z, M2m, y, y - pb + 3 * x * pb**2, eta, vw, 40.0, a, n_seg=32)
    c3_num = (40.0**3) * (C_k40 - 0.5 / np.sqrt(40.0**2 + M2))
    print("  [3A] Large-k_perp wake asymptotics k^3*(C_exact - C_loc) at k=40 (x=0.05, y=0.542, vw=0.8):")
    print("         z    |  Num (k=40) |  Exact WKB c3 |  Local c3_loc | rel err(WKB)")
    for zt in [-2.0, -0.6, 0.0, 0.6, 2.0]:
        i = np.argmin(np.abs(z - zt))
        re = abs(c3_num[i] - c3_wkb[i]) / max(abs(c3_wkb[i]), 1e-3)
        print(f"       {z[i]:+5.2f}  |  {c3_num[i]:+10.5f} |  {c3_wkb[i]:+12.5f} |  {c3_loc[i]:+12.5f} | {100*re:6.2f}%")
        assert re < 0.01
    i0 = np.argmin(np.abs(z))
    assert c3_num[i0] < 0.0 and c3_wkb[i0] < 0.0 and c3_loc[i0] > 0.0

    x, y = 0.50, 0.103
    pb, a, w0 = solve_cubic_quartic_LO(x, y)
    N1 = (0.5 * pb)**2 * a * sech4_laplace(w0 / a)
    N2 = (0.5 * pb)**2 * a * sech4_laplace(2.0 * w0 / a)
    print("  [3B] Grid/quadrature convergence & vw -> 0 continuity at x=0.50, y=0.103:")
    dws_conv = {}
    for vw_t in [0.0, 0.005, 0.5]:
        vals = []
        for N, n_k, n_nu in [(241, 32, 20), (321, 40, 24), (441, 52, 32)]:
            zg = np.linspace(-10.0 / a, 14.0 / a, N)
            zmg = 0.5 * (zg[:-1] + zg[1:])
            phi = 0.5 * pb * (1.0 + np.tanh(np.clip(a * zg, -300.0, 300.0)))
            dphi = 0.5 * pb * a / np.cosh(np.clip(a * zg, -300.0, 300.0))**2
            wt = dphi * np.exp(-w0 * zg)
            denom = np.trapezoid(dphi * wt, zg)
            od = (vw_t == 0.0)
            gt = 1.0 if od else 1.0 / np.sqrt(1.0 - vw_t**2)
            et = 1.0 if od else w0 / (gt * vw_t)
            zp = (1.0 / gt) * (N2 / N1**2) * dphi**2
            G = compute_G_exact(zg, d2V_cq(phi, x, y), Vpp_cq_z(zmg, x, y, pb, a),
                                y, y - pb + 3 * x * pb**2, lambda q: dVpp_cq_dz(q, x, y, pb, a),
                                et, vw_t, a, zero_prof=zp, mu_IR=a, overdamped=od, w0_od=w0,
                                k_max_factor=16.0, k_min_factor=0.015, n_k=n_k, n_nu_seg=n_nu)
            dw = -100.0 * np.trapezoid(wt * 0.5 * G * d3V_cq(phi, x, y), zg) / denom / w0
            vals.append(dw)
        dws_conv[vw_t] = vals
        print(f"       vw={vw_t:5.3f}: coarse={vals[0]:+.4f}%, med={vals[1]:+.4f}%, fine={vals[2]:+.4f}% (|med-fine|={abs(vals[1]-vals[2]):.4f}%)")
        assert abs(vals[1] - vals[2]) < 0.05
    assert abs(dws_conv[0.005][2] - dws_conv[0.0][2]) < 0.05
    print(f"       vw->0 continuity: |dw(0.005) - dw(0.0)| = {abs(dws_conv[0.005][2] - dws_conv[0.0][2]):.4f}% (< 0.05%)")
    print("  ==> SUITE 3 PASSED\n")


# =============================================================================
# SUITE 4: PILLAR 1A - 2411.05075 FIGS. 1-2 REPRO & MASTER SCAN (S_b = 126)
# =============================================================================

def run_suite_4():
    print("=" * 95)
    print("SUITE 4: Pillar 1A - Baseline 2411.05075 Figs. 1-2 & Master Scan (S_b = 126)")
    print("=" * 95)
    xs_sb = [0.05, 0.10, 0.15, 0.20, 0.24, 0.30, 0.40, 0.50]
    ys_sb = {x: solve_y_nucl_Sb(x, 126.0) for x in xs_sb}
    print("  [4A] 3D nucleation curve y_nucl(x) at S_b = 126:")
    print("       " + ", ".join(f"({x:.2f}: {ys_sb[x]:.5f})" for x in xs_sb))
    assert abs(ys_sb[0.05] - 0.54203) < 5e-4 and abs(ys_sb[0.50] - 0.10340) < 5e-4

    print("\n  [4B] 2411.05075 Fig. 1 propagator diagnostics (FV, peak, TV):")
    print("       (x, y)        |  DE(-inf)  DE(peak)   DE(+inf) | Ex(-inf) [true]   Ex0(peak) Ex.5(peak) Ex(+inf) [true]")
    for x, y in [(0.01, 0.747), (0.05, 0.542), (0.50, 0.103)]:
        pb, a, w0 = solve_cubic_quartic_LO(x, y)
        z = np.linspace(-10.0 / a, 14.0 / a, 361)
        zm = 0.5 * (z[:-1] + z[1:])
        phi = 0.5 * pb * (1.0 + np.tanh(np.clip(a * z, -300.0, 300.0)))
        dphi = 0.5 * pb * a / np.cosh(np.clip(a * z, -300.0, 300.0))**2
        Vpp = d2V_cq(phi, x, y); Vpp_m = Vpp_cq_z(zm, x, y, pb, a)
        m_m2, m_p2 = y, y - pb + 3.0 * x * pb**2
        N1 = (0.5 * pb)**2 * a * sech4_laplace(w0 / a)
        N2 = (0.5 * pb)**2 * a * sech4_laplace(2.0 * w0 / a)
        ls_b = 1.0 / np.cosh(np.clip(a * z, -300.0, 300.0))**2
        lm_b = 1.0 / np.cosh(np.clip(a * zm, -300.0, 300.0))**2
        cpw_b, psi_b, Ie_b = tune_riccati_zero_mode(z, Vpp, Vpp_m, ls_b, lm_b, w0, a)
        zp_b0 = Ie_b * np.exp(w0 * z) * psi_b**2
        G_de, _ = compute_G_DE(z, x, y, mu_zero=1.0)
        G_ex0 = compute_G_exact(z, Vpp + cpw_b * ls_b, Vpp_m + cpw_b * lm_b, m_m2, m_p2,
                                lambda q: dVpp_cq_dz(q, x, y, pb, a),
                                1.0, 0.0, a, zero_prof=zp_b0, mu_IR=a,
                                overdamped=True, w0_od=w0, n_k=40, n_nu_seg=24)
        vw = 0.5; g = 1.0 / np.sqrt(1.0 - vw**2); et = w0 / (g * vw)
        G_ex5 = compute_G_exact(z, Vpp + cpw_b * ls_b, Vpp_m + cpw_b * lm_b, m_m2, m_p2,
                                lambda q: dVpp_cq_dz(q, x, y, pb, a),
                                et, vw, a, zero_prof=(1.0 / g) * zp_b0, mu_IR=a,
                                overdamped=False, n_k=40, n_nu_seg=24)
        print(f"       ({x:4.2f}, {y:5.3f}) | {G_de[0]:+9.5f} {np.max(G_de):+9.5f} {G_de[-1]:+9.5f} | "
              f"{G_ex0[0]:+8.5f} [{-np.sqrt(m_m2)/(4*np.pi):+7.4f}] {np.max(G_ex0):+9.5f} {np.max(G_ex5):+9.5f} {G_ex0[-1]:+8.5f} [{-np.sqrt(m_p2)/(4*np.pi):+7.4f}]")
        assert abs(G_ex0[0] - (-np.sqrt(m_m2) / (4 * np.pi))) < 5e-4
        assert abs(G_ex0[-1] - (-np.sqrt(m_p2) / (4 * np.pi))) < 5e-4

    print("\n  [4C] Pillar 1A Master Table: dw/w0 (%) across x and vw (S_b = 126 + Fig. 1 points):")
    print("   x   |    y    |    w0   |  HomRe  | HomAbs  | DE(mu=1)| DE(mu=2)| Ex(0.0) | Ex(0.1) | Ex(0.3) | Ex(0.5) | Ex(0.7) | Ex(0.9) | Ex(0)/Re | Ex(.5)/Re")
    print("  -----+---------+---------+---------+---------+---------+---------+---------+---------+---------+---------+---------+---------+----------+----------")
    points = [(0.01, 0.74700)] + [(x, ys_sb[x]) for x in xs_sb] + [(0.50, 0.10300)]
    for x, y in points:
        pb, a, w0 = solve_cubic_quartic_LO(x, y)
        z = np.linspace(-10.0 / a, 14.0 / a, 361)
        zm = 0.5 * (z[:-1] + z[1:])
        phi = 0.5 * pb * (1.0 + np.tanh(np.clip(a * z, -300.0, 300.0)))
        dphi = 0.5 * pb * a / np.cosh(np.clip(a * z, -300.0, 300.0))**2
        Vpp = d2V_cq(phi, x, y); Vpp_m = Vpp_cq_z(zm, x, y, pb, a); Vppp = d3V_cq(phi, x, y)
        m_m2, m_p2 = y, y - pb + 3.0 * x * pb**2
        wt = dphi * np.exp(-w0 * z)
        denom = np.trapezoid(dphi * wt, z)
        dw_pct = lambda G: -100.0 * np.trapezoid(wt * 0.5 * G * Vppp, z) / denom / w0

        dw_re = dw_pct(-np.sqrt(np.maximum(Vpp, 0.0)) / (4.0 * np.pi))
        dw_abs = dw_pct(-np.sqrt(np.abs(Vpp)) / (4.0 * np.pi))
        G_de1, psi0_sq = compute_G_DE(z, x, y, mu_zero=1.0)
        dw_de1 = dw_pct(G_de1)
        dw_de2 = dw_pct(G_de1 - (psi0_sq / (2.0 * np.pi)) * np.log(2.0))

        N1 = (0.5 * pb)**2 * a * sech4_laplace(w0 / a)
        N2 = (0.5 * pb)**2 * a * sech4_laplace(2.0 * w0 / a)
        dws = {}
        for vw in [0.0, 0.1, 0.3, 0.5, 0.7, 0.9]:
            od = (vw == 0.0)
            g = 1.0 if od else 1.0 / np.sqrt(1.0 - vw**2)
            et = 1.0 if od else w0 / (g * vw)
            zp = (1.0 / g) * (N2 / N1**2) * dphi**2
            G_ex = compute_G_exact(z, Vpp, Vpp_m, m_m2, m_p2, lambda q: dVpp_cq_dz(q, x, y, pb, a),
                                   et, vw, a, zero_prof=zp, mu_IR=a, overdamped=od, w0_od=w0,
                                   k_max_factor=16.0, k_min_factor=0.015, n_k=36, n_nu_seg=18)
            dws[vw] = dw_pct(G_ex)
        print(f"  {x:4.2f} | {y:7.5f} | {w0:7.5f} | {dw_re:+6.2f}% | {dw_abs:+6.2f}% | {dw_de1:+6.2f}% | {dw_de2:+6.2f}% | "
              f"{dws[0.0]:+6.2f}% | {dws[0.1]:+6.2f}% | {dws[0.3]:+6.2f}% | {dws[0.5]:+6.2f}% | {dws[0.7]:+6.2f}% | {dws[0.9]:+6.2f}% | "
              f"{dws[0.0]/dw_re:8.3f} | {dws[0.5]/dw_re:8.3f}")
        assert 0.85 <= dws[0.0] / dw_re <= 1.15
    print("  ==> SUITE 4 PASSED\n")
    return ys_sb


# =============================================================================
# SUITE 5: PILLAR 1B - SELF-CONSISTENT NONLINEAR BACKREACTION AT FIXED ETA
# =============================================================================

def solve_wall_BVP_cq(z, x, y, Omega_grid, phi_init, w_init):
    N = len(z); h = z[1] - z[0]
    disc = np.sqrt(1.0 - 16.0 * x * y)
    pt = (1.0 - disc) / (4.0 * x); pb = (1.0 + disc) / (4.0 * x)
    pm = brentq(lambda p: dV_cq(p, x, y) + Omega_grid[0], -0.5 * pt, 0.9 * pt)
    pp = brentq(lambda p: dV_cq(p, x, y) + Omega_grid[-1], 0.5 * (pt + pb), 1.5 * pb)
    pmid = 0.5 * (pm + pp); ip = np.argmin(np.abs(z))
    phi = phi_init.copy(); phi[0] = pm; phi[-1] = pp; w = w_init; ni = N - 2
    ih2 = 1.0 / (h * h); i2h = 0.5 / h
    e_row = csc_matrix(([1.0], ([0], [ip - 1])), shape=(1, ni))
    z00 = csc_matrix((1, 1))
    for _ in range(25):
        F = np.zeros(ni + 1)
        d2 = (phi[2:] - 2.0 * phi[1:-1] + phi[:-2]) * ih2
        dp = (phi[2:] - phi[:-2]) * i2h
        F[:ni] = -d2 + w * dp + dV_cq(phi[1:-1], x, y) + Omega_grid[1:-1]
        F[ni] = phi[ip] - pmid
        if np.max(np.abs(F)) < 1e-11:
            break
        Vpp = d2V_cq(phi[1:-1], x, y)
        A = diags([np.full(ni - 1, -ih2 - w * i2h), 2.0 * ih2 + Vpp, np.full(ni - 1, -ih2 + w * i2h)],
                  [-1, 0, 1], format='csc')
        J = bmat([[A, csc_matrix(dp[:, None])], [e_row, z00]], format='csc')
        dl = spsolve(J, -F)
        phi[1:-1] += dl[:ni]; w += dl[ni]
    return phi, w


def solve_sc_cq(x, y, eta_fix, mu_fac=1.0, N=321, n_iter=14, mix=0.6):
    pb, a, w0 = solve_cubic_quartic_LO(x, y)
    z = np.linspace(-10.0 / a, 14.0 / a, N)
    zm = 0.5 * (z[:-1] + z[1:])
    phi0 = 0.5 * pb * (1.0 + np.tanh(np.clip(a * z, -300.0, 300.0)))
    phi0, w_lo = solve_wall_BVP_cq(z, x, y, np.zeros_like(z), phi0, w0)
    vw_lo = w_lo / np.sqrt(eta_fix**2 + w_lo**2)

    hom = {}
    for mode in ('hom_Re', 'hom_Abs'):
        ph, wh = phi0.copy(), w_lo
        for _ in range(40):
            Vpp = d2V_cq(ph, x, y)
            Gh = -np.sqrt(np.maximum(Vpp, 0.0)) / (4.0 * np.pi) if mode == 'hom_Re' else -np.sqrt(np.abs(Vpp)) / (4.0 * np.pi)
            phn, wn = solve_wall_BVP_cq(z, x, y, 0.5 * d3V_cq(ph, x, y) * Gh, ph, wh)
            if abs(wn - wh) / w_lo < 1e-9:
                wh = wn; break
            ph, wh = 0.5 * ph + 0.5 * phn, 0.5 * wh + 0.5 * wn
        hom[mode] = (wh, wh / np.sqrt(eta_fix**2 + wh**2))

    ls = 1.0 / np.cosh(np.clip(a * z, -300.0, 300.0))**2
    lm = 1.0 / np.cosh(np.clip(a * zm, -300.0, 300.0))**2
    phi, w, Om = phi0.copy(), w_lo, np.zeros_like(z)
    h = z[1] - z[0]
    w_nlo = w_lo; res_nl = np.nan; dw_it = 1.0; c_sym = 0.0
    prev_Om = None; prev_R = None
    for it in range(n_iter):
        vw = w / np.sqrt(eta_fix**2 + w**2)
        g = 1.0 / np.sqrt(1.0 - vw**2)
        cs = CubicSpline(z, phi); pm = cs(zm); dp = cs(z, 1)
        Vpp = d2V_cq(phi, x, y); Vppm = d2V_cq(pm, x, y)
        c_sym, psi, Ie = tune_riccati_zero_mode(z, Vpp, Vppm, ls, lm, w, a)
        M2 = Vpp + c_sym * ls; M2m = Vppm + c_sym * lm
        zp = (1.0 / g) * Ie * np.exp(w * z) * psi**2
        csM = CubicSpline(z, M2)
        G = compute_G_exact(z, M2, M2m, Vpp[0], Vpp[-1],
                            lambda q: np.where((q >= z[0]) & (q <= z[-1]), csM(np.clip(q, z[0], z[-1]), 1), 0.0),
                            eta_fix, vw, a, zero_prof=zp, mu_IR=mu_fac * a,
                            k_max_factor=16.0, k_min_factor=0.015, n_k=32, n_nu_seg=18)
        Omn = 0.5 * d3V_cq(phi, x, y) * G
        if it == 0:
            wt = dp * np.exp(-w * z)
            w_nlo = w_lo - np.trapezoid(wt * Omn, z) / np.trapezoid(dp * wt, z)
        else:
            res_nl = np.max(np.abs(-(phi[2:] - 2 * phi[1:-1] + phi[:-2]) / h**2
                                   + w * (phi[2:] - phi[:-2]) / (2 * h) + dV_cq(phi[1:-1], x, y) + Omn[1:-1]))
        R = Omn - Om
        if it == 0:
            Om_next = Omn.copy()
        elif prev_R is not None:
            dR = R - prev_R
            denom_aa = float(np.dot(dR, dR))
            beta = float(np.clip(np.dot(R, dR) / denom_aa, -0.5, 1.2)) if denom_aa > 1e-30 else 0.0
            Om_next = (1.0 - beta) * (Om + mix * R) + beta * (prev_Om + mix * prev_R)
        else:
            Om_next = (1.0 - mix) * Om + mix * Omn
        prev_Om = Om.copy(); prev_R = R.copy()
        Om = Om_next
        phi_n, w_n = solve_wall_BVP_cq(z, x, y, Om, phi, w)
        dw_it = abs(w_n - w) / w_lo
        phi, w = phi_n, w_n
        if it > 0 and dw_it < 2e-5:
            break
    return dict(w0=w_lo, vw0=vw_lo, w_nlo=w_nlo, vw_nlo=w_nlo / np.sqrt(eta_fix**2 + w_nlo**2),
                w_sc=w, vw_sc=w / np.sqrt(eta_fix**2 + w**2), hom=hom,
                dw_it=dw_it, res_nl=res_nl, c_sym=c_sym, iters=it + 1)


def run_suite_5(ys_sb):
    print("=" * 95)
    print("SUITE 5: Pillar 1B - Fully Self-Consistent Nonlinear Backreaction at Fixed Damping eta")
    print("=" * 95)
    print("  (x, vw0)    |   eta   | vw_HomRe | vw_HomAb | vw_NLO   | vw_SC    | dvw_SC/HomRe | dw_SC/w0 | res_nl")
    print("  ------------+---------+----------+----------+----------+----------+--------------+----------+--------")
    cases = [
        (0.10, ys_sb[0.10], 0.50),
        (0.20, ys_sb[0.20], 0.30),
        (0.20, ys_sb[0.20], 0.50),
        (0.20, ys_sb[0.20], 0.70),
        (0.24, ys_sb[0.24], 0.50),
        (0.30, ys_sb[0.30], 0.50),
    ]
    for x, y, vw0_t in cases:
        _, _, w0 = solve_cubic_quartic_LO(x, y)
        eta_fix = w0 / (vw0_t / np.sqrt(1.0 - vw0_t**2))
        r = solve_sc_cq(x, y, eta_fix, mu_fac=1.0, N=321, n_iter=14, mix=0.6)
        _, vw_re = r['hom']['hom_Re']
        _, vw_ab = r['hom']['hom_Abs']
        rel_hom = 100.0 * (r['vw_sc'] / vw_re - 1.0)
        dw_sc = 100.0 * (r['w_sc'] / r['w0'] - 1.0)
        print(f"  ({x:.2f}, {vw0_t:.2f}) | {eta_fix:7.4f} | {vw_re:8.5f} | {vw_ab:8.5f} | {r['vw_nlo']:8.5f} | "
              f"{r['vw_sc']:8.5f} | {rel_hom:+11.3f}% | {dw_sc:+7.3f}% | {r['res_nl']:.1e}")
        assert r['dw_it'] < 5e-4 and r['res_nl'] < 5e-4

    x, y, vw0_t = 0.20, ys_sb[0.20], 0.50
    _, _, w0 = solve_cubic_quartic_LO(x, y)
    eta_fix = w0 / (vw0_t / np.sqrt(1.0 - vw0_t**2))
    vws_mu = []
    for mf in [0.25, 1.0, 4.0]:
        r = solve_sc_cq(x, y, eta_fix, mu_fac=mf, N=321, n_iter=14, mix=0.6)
        vws_mu.append((mf, r['vw_sc']))
    spread_pct = 100.0 * (max(v for _, v in vws_mu) - min(v for _, v in vws_mu)) / vws_mu[1][1]
    print("  Nonlinear mu_IR stability (x=0.20, vw0=0.50): " +
          ", ".join(f"mu={m:4.2f}a: vw={v:.5f}" for m, v in vws_mu) + f" (16x spread = {spread_pct:.3f}%)")
    assert spread_pct < 0.30
    print("  ==> SUITE 5 PASSED\n")


# =============================================================================
# SUITE 6: PILLAR 2 - RADIATIVE BARRIER BENCHMARKS (2411.05075 Sec. 5.2, Fig. 3)
# =============================================================================

def run_suite_6():
    print("=" * 95)
    print("SUITE 6: Pillar 2 - Radiative Barrier Benchmarks (2411.05075 Sec. 5.2, Fig. 3, g_psi = 1)")
    print("=" * 95)
    bms = [(0.01, 0.034, 15.0), (0.05, 0.0134, 25.0), (0.10, 0.00726, 30.0)]
    g = 1.0
    for lam, m2, z_fig in bms:
        c = g**3 / (4.0 * np.pi)
        pb = (c + np.sqrt(c**2 - 4.0 * lam * m2)) / (2.0 * lam)
        a = pb * np.sqrt(lam / 8.0)
        w0 = (pb / (2.0 * a)) * (1.5 * lam * pb - c)
        G_plus_ex = -g * pb / (4.0 * np.pi)
        dV_lo = -(0.5 * m2 * pb**2 - (g**3 / (12.0 * np.pi)) * pb**3 + 0.25 * lam * pb**4)
        w_tach_de = 8.0 * np.pi * m2 / g**2

        z = np.linspace(-2.0 * z_fig, 2.0 * z_fig, 401)
        zm = 0.5 * (z[:-1] + z[1:])
        phi = 0.5 * pb * (1.0 + np.tanh(np.clip(a * z, -300.0, 300.0)))
        phim = 0.5 * pb * (1.0 + np.tanh(np.clip(a * zm, -300.0, 300.0)))
        dphi = 0.5 * pb * a / np.cosh(np.clip(a * z, -300.0, 300.0))**2
        M2 = (g * phi)**2; M2m = (g * phim)**2; M2_p = (g * pb)**2
        dM2 = lambda q: 2.0 * g**2 * (0.5 * pb * (1.0 + np.tanh(np.clip(a * q, -300.0, 300.0)))) * (0.5 * pb * a / np.cosh(np.clip(a * q, -300.0, 300.0))**2)
        wt = dphi * np.exp(-w0 * z)
        denom = np.trapezoid(dphi * wt, z)
        G_hom = -g * phi / (4.0 * np.pi)
        a_sc = max(a, 0.2 * g * pb)

        G_stat = compute_G_exact(z, M2, M2m, 1e-10 * M2_p, M2_p, dM2,
                                 eta=1.0, vw=0.0, a_scale=a_sc, overdamped=True, w0_od=0.0,
                                 k_max_factor=20.0, n_k=44, n_nu_seg=24)
        imf = np.argmin(np.abs(z + z_fig)); i0 = np.argmin(np.abs(z)); ipf = np.argmin(np.abs(z - z_fig))
        casimir = -1.0 / (8.0 * np.pi * z_fig)
        dw_stat = -100.0 * np.trapezoid(wt * g**2 * phi * (G_stat - G_hom), z) / denom / w0
        print(f"  [lam={lam:.2f}, m^2={m2:.5f}] phi_b={pb:.4f}, a={a:.5f}, w0={w0:.5f}, G(+inf)={G_plus_ex:+.5f}, w_tach^DE={w_tach_de:.4f}")
        print(f"    Static (eta=0): G(-{z_fig:.0f})={G_stat[imf]:+.5f} [Casimir={casimir:+.5f}], G(0)={G_stat[i0]:+.5f} [hom={G_hom[i0]:+.5f}], G(+{z_fig:.0f})={G_stat[ipf]:+.5f} | dw_psi/w0={dw_stat:+.3f}%")
        assert abs(G_stat[ipf] - G_plus_ex) < 2e-3

        for fac, vw in [(0.5, 0.3), (0.5, 0.7), (0.5, 0.9), (0.1, 0.7)]:
            eta_p = fac * g * pb
            w_p = eta_p * vw / np.sqrt(1.0 - vw**2)
            G_d = compute_G_exact(z, M2, M2m, 1e-10 * M2_p, M2_p, dM2,
                                  eta=eta_p, vw=vw, a_scale=a_sc, overdamped=False,
                                  k_max_factor=20.0, n_k=40, n_nu_seg=24)
            dw_d = -100.0 * np.trapezoid(wt * g**2 * phi * (G_d - G_hom), z) / denom / w0
            dP_d = 100.0 * np.trapezoid(g**2 * phi * dphi * (G_d - G_hom), z) / dV_lo
            G_de_fv = -w_p / (8.0 * np.pi)
            print(f"    Damped (eta={fac:.1f}g*pb, vw={vw:.1f}, w_psi={w_p:.3f}={w_p/w_tach_de:.1f}x w_tach^DE): "
                  f"G(-2L)={G_d[0]:+.5f} [DE:{G_de_fv:+.4f}], G(+2L)={G_d[-1]:+.5f} | dw_psi/w0={dw_d:+7.2f}%, dP_psi/dV={dP_d:+6.2f}%")
            assert abs(G_d[-1] - G_plus_ex) < 2e-3 and abs(G_d[0]) < 5e-3 and dP_d > 0.0
    print("  ==> SUITE 6 PASSED\n")


# =============================================================================
# SUITE 7: PILLAR 3 - WALLGO SM WITH LIGHT HIGGS (1H vs FULL 1H+3G LANDAU GAUGE)
# =============================================================================

_SYM_EOS_CACHE = {}


def _get_sym_eos_spline(mh, nG):
    key = (mh, nG)
    if key not in _SYM_EOS_CACHE:
        T0, _, _, _ = sm_params(mh, 80.0)
        # Parameterize by u = sqrt(T - T0) so m_T^3 ~ (T - T0)^{3/2} = u^3 is C^inf smooth at T0!
        u_max = np.sqrt(1.2 * T0 + 5.0)
        us = np.geomspace(1e-3, u_max, 320)
        Vs = np.array([Veff_sm_phase_raw(mh, T0 + u * u, 'sym', nG) for u in us])
        _SYM_EOS_CACHE[key] = (T0, u_max, CubicSpline(us, Vs))
    return _SYM_EOS_CACHE[key]


def Veff_sm_phase_raw(mh, T, phase, nG=0):
    _, l, m2, a3 = sm_params(mh, T)
    disc = a3**2 - 16.0 * l * m2
    def dVe(h):
        mH2 = d2V_sm(h, mh, T)
        val = dV_sm(h, mh, T) + 0.5 * d3V_sm(h, mh, T) * (-T * np.sqrt(max(mH2, 0.0)) / (4.0 * np.pi))
        if nG > 0:
            mG2 = mG2_sm(h, mh, T)
            val += 0.5 * nG * dmG2_dh_sm(h, mh, T) * (-T * np.sqrt(max(mG2, 0.0)) / (4.0 * np.pi))
        return val
    if phase == 'sym':
        if m2 <= 0.0:
            return 0.0
        hfv = brentq(dVe, -5.0 * a3 / l, 0.0)
        res = V_sm(hfv, mh, T) - (T / (12.0 * np.pi)) * max(d2V_sm(hfv, mh, T), 0.0)**1.5
        if nG > 0:
            res -= (nG * T / (12.0 * np.pi)) * max(mG2_sm(hfv, mh, T), 0.0)**1.5
        return res
    if disc <= 0.0:
        return np.nan
    ht = (a3 - np.sqrt(disc)) / (4.0 * l); hb = (a3 + np.sqrt(disc)) / (4.0 * l)
    htv = brentq(dVe, 0.5 * (ht + hb), 2.0 * hb)
    res = V_sm(htv, mh, T) - (T / (12.0 * np.pi)) * max(d2V_sm(htv, mh, T), 0.0)**1.5
    if nG > 0:
        res -= (nG * T / (12.0 * np.pi)) * max(mG2_sm(htv, mh, T), 0.0)**1.5
    return res


def Veff_sm_phase(mh, T, phase, nG=0):
    if phase == 'sym':
        T0, u_max, cs = _get_sym_eos_spline(mh, nG)
        if T <= T0:
            return 0.0
        u = np.sqrt(T - T0)
        if 1e-3 <= u <= u_max:
            return float(cs(u))
    return Veff_sm_phase_raw(mh, T, phase, nG)


def sm_eos(mh, T, phase, nG=0):
    p = lambda TT: A_RAD * TT**4 - Veff_sm_phase(mh, TT, phase, nG)
    dT = 1e-5 * T
    pv = p(T)
    s = (p(T + dT) - p(T - dT)) / (2.0 * dT)
    return pv, T * s, s


def find_sm_temps(mh, S3_target=140.0):
    T0, _, _, _ = sm_params(mh, 80.0)
    Tc_hard = brentq(lambda T: sm_params(mh, T)[3]**2 - 18.0 * sm_params(mh, T)[1] * sm_params(mh, T)[2],
                     T0 + 1e-4, T0 + 5.0)
    T1 = brentq(lambda T: sm_params(mh, T)[3]**2 - 16.0 * sm_params(mh, T)[1] * sm_params(mh, T)[2],
                Tc_hard, Tc_hard + 3.0)
    Tc_1H = brentq(lambda T: Veff_sm_phase(mh, T, 'sym', 0) - Veff_sm_phase(mh, T, 'brk', 0),
                   T0 + 0.1, T1 - 1e-4)
    Tc_4S = brentq(lambda T: Veff_sm_phase(mh, T, 'sym', 3) - Veff_sm_phase(mh, T, 'brk', 3),
                   T0 + 0.05, T1 - 1e-4)
    def S3_T(T):
        _, l, m2, a3 = sm_params(mh, T)
        x = l * (T / a3)**(2.0 / 3.0)
        y = m2 / (a3**4 * T**2)**(1.0 / 3.0)
        if 18.0 * x * y >= 1.0:
            return 1e9
        disc = np.sqrt(1.0 - 16.0 * x * y)
        pb = (1.0 + disc) / (4.0 * x); pesc = (1.0 - np.sqrt(1.0 - 18.0 * x * y)) / (3.0 * x)
        rmin = 1e-4 / np.sqrt(y); rmax = 60.0 / np.sqrt(y)
        def shoot(p0):
            vp0 = dV_cq(p0, x, y)
            y0 = [p0 + vp0 * rmin**2 / 6.0, vp0 * rmin / 3.0]
            def rhs(r, Y): return [Y[1], dV_cq(Y[0], x, y) - (2.0 / r) * Y[1]]
            def eu(r, Y): return Y[1]
            eu.terminal = True; eu.direction = 1
            def eo(r, Y): return Y[0]
            eo.terminal = True; eo.direction = -1
            sol = solve_ivp(rhs, [rmin, rmax], y0, events=[eu, eo], rtol=1e-6, atol=1e-8)
            return (+1 if len(sol.t_events[1]) > 0 else -1), sol
        ulo = -np.log(pb - (pesc + 1e-6 * (pb - pesc)))
        uhi = -np.log(1e-12 * (pb - pesc))
        for _ in range(30):
            um = 0.5 * (ulo + uhi)
            s, _ = shoot(pb - np.exp(-um))
            if s > 0: uhi = um
            else: ulo = um
        _, sol = shoot(pb - np.exp(-0.5 * (ulo + uhi)))
        idx = np.argmin(np.abs(sol.y[0]))
        r, dph = sol.t[:idx + 1], sol.y[1][:idx + 1]
        return (4.0 * np.pi / 3.0) * np.trapezoid(r**2 * dph**2, r)
    Tn = brentq(lambda T: S3_T(T) - S3_target, T0 + 0.5 * (Tc_hard - T0), Tc_hard - 1e-4, xtol=1e-5)
    return T0, Tc_hard, Tc_1H, Tc_4S, T1, Tn


def solve_sm_hydro_deflag(mh, T0, Tn, Tc, T1, vw, nG=0):
    cs2 = 1.0 / 3.0
    v_m = vw; g_m = 1.0 / np.sqrt(1.0 - v_m**2)
    def match_Tp(T_m):
        p_m, w_m, s_m = sm_eos(mh, T_m, 'brk', nG)
        if not np.isfinite(p_m):
            return None
        j = w_m * g_m**2 * v_m
        M = w_m * g_m**2 * v_m**2 + p_m
        T_hi = brentq(lambda T: sm_eos(mh, T, 'sym', nG)[0] - M, 0.5 * T0, 2.0 * Tc)
        T_cs = brentq(lambda T: sm_eos(mh, T, 'sym', nG)[0] - (M - j / np.sqrt(3.0)), 0.5 * T0, T_hi)
        def eq(T_p):
            p_p, w_p, _ = sm_eos(mh, T_p, 'sym', nG)
            v_p = (M - p_p) / j
            return np.nan if (v_p <= 0.0 or v_p >= 1.0) else (w_p * v_p / (1.0 - v_p**2) - j)
        if eq(T_cs) * eq(T_hi - 1e-10) <= 0.0:
            T_p = brentq(eq, T_cs, T_hi - 1e-10, xtol=1e-11)
            p_p, w_p, s_p = sm_eos(mh, T_p, 'sym', nG)
            return T_p, (M - p_p) / j, p_p, w_p, s_p, p_m, w_m, s_m
        return None
    def shock_Tn(T_p, v_p):
        v_fl0 = (vw - v_p) / (1.0 - vw * v_p)
        if v_fl0 <= 1e-12:
            return T_p
        _, w_p, _ = sm_eos(mh, T_p, 'sym', nG)
        def rhs(xi, Y):
            v, lnw = Y
            g2 = 1.0 / (1.0 - v**2); mu = (xi - v) / (1.0 - xi * v)
            dv = (2.0 * v / xi) / (g2 * (1.0 - v * xi) * (mu**2 / cs2 - 1.0))
            return [dv, (1.0 + 1.0 / cs2) * g2 * mu * dv]
        def ev(xi, Y): return ((xi - Y[0]) / (1.0 - xi * Y[0])) * xi - cs2
        ev.terminal = True; ev.direction = 1
        sol = solve_ivp(rhs, [vw, 0.999], [v_fl0, np.log(w_p)], events=ev, rtol=1e-9, atol=1e-11)
        if len(sol.t_events[0]) == 0:
            return np.nan
        xi_sh = sol.t_events[0][0]; v_sh, lnw_sh = sol.y_events[0][0]
        v1 = xi_sh; v2 = (xi_sh - v_sh) / (1.0 - xi_sh * v_sh)
        w_n_pred = np.exp(lnw_sh) * (v2 / (1.0 - v2**2)) / (v1 / (1.0 - v1**2))
        return brentq(lambda T: sm_eos(mh, T, 'sym', nG)[1] - w_n_pred, 0.5 * T0, 1.5 * Tc, xtol=1e-10)
    T_m_sol = brentq(lambda Tm: shock_Tn(*match_Tp(Tm)[:2]) - Tn, Tn - 0.1, T1 - 0.005, xtol=1e-10)
    T_p, v_p, p_p, w_p, s_p, p_m, w_m, s_m = match_Tp(T_m_sol)
    g_p = 1.0 / np.sqrt(1.0 - v_p**2)
    T_w = 0.5 * (T_p + T_m_sol); v_fl = 0.5 * (v_p + v_m); g_fl = 1.0 / np.sqrt(1.0 - v_fl**2)
    P_diss_req = T_w * (s_m * g_m * v_m - s_p * g_p * v_p) / (g_fl * v_fl)
    return dict(T_w=T_w, v_fl=v_fl, T_p=T_p, T_m=T_m_sol, P_diss_req=P_diss_req)


def solve_wall_BVP_sm(z, mh, T, Om, hi, wi):
    N = len(z); h = z[1] - z[0]; _, l, m2, a3 = sm_params(mh, T)
    disc = np.sqrt(a3**2 - 16.0 * l * m2)
    ht = (a3 - disc) / (4.0 * l); hb = (a3 + disc) / (4.0 * l)
    hm = brentq(lambda p: dV_sm(p, mh, T) + Om[0], -5.0 * ht, 0.8 * ht)
    hp = brentq(lambda p: dV_sm(p, mh, T) + Om[-1], 0.5 * (ht + hb), 2.0 * hb)
    hmid = 0.5 * (hm + hp); ip = np.argmin(np.abs(z))
    phi = hi.copy(); phi[0] = hm; phi[-1] = hp; w = wi; ni = N - 2
    ih2 = 1.0 / (h * h); i2h = 0.5 / h
    e_row = csc_matrix(([1.0], ([0], [ip - 1])), shape=(1, ni))
    z00 = csc_matrix((1, 1))
    for _ in range(25):
        F = np.zeros(ni + 1)
        d2 = (phi[2:] - 2.0 * phi[1:-1] + phi[:-2]) * ih2
        dp = (phi[2:] - phi[:-2]) * i2h
        F[:ni] = -d2 + w * dp + dV_sm(phi[1:-1], mh, T) + Om[1:-1]
        F[ni] = phi[ip] - hmid
        if np.max(np.abs(F)) < 1e-10 * max(1.0, abs(dV_sm(hmid, mh, T))):
            break
        Vpp = d2V_sm(phi[1:-1], mh, T)
        A = diags([np.full(ni - 1, -ih2 - w * i2h), 2.0 * ih2 + Vpp, np.full(ni - 1, -ih2 + w * i2h)],
                  [-1, 0, 1], format='csc')
        J = bmat([[A, csc_matrix(dp[:, None])], [e_row, z00]], format='csc')
        dl = spsolve(J, -F)
        phi[1:-1] += dl[:ni]; w += dl[ni]
    return phi, w


def solve_sm_wall(mh, T0, Tn, Tc, T1, eta_phi_T, mode='inhom_SC', coupled_hydro=False,
                  overdamped=False, nG=0, sym_H=True, mu_fac=1.0, etaG_fac=1.0,
                  N=241, n_k=24, n_nu=14, init_state=None):
    """
    Solve SM light-Higgs wall EOM (fixed T=Tn or coupled deflagration hydrodynamics)
    for either radial-only (nG=0) or full SM doublet in Landau gauge xi=0 (nG=3).
    """
    T_w = Tn if init_state is None else init_state['T_w']
    ratio = 1.0 if init_state is None else init_state.get('ratio', 1.0)
    _, l, m2, a3 = sm_params(mh, Tn)
    hb0 = (a3 + np.sqrt(a3**2 - 16.0 * l * m2)) / (4.0 * l)
    aw0 = hb0 * np.sqrt(l / 8.0)
    w0_g = (hb0 / (2.0 * aw0)) * (1.5 * l * hb0 - 0.5 * a3)
    z = np.linspace(-10.0 / aw0, 14.0 / aw0, 481 if mode in ('hard', 'hom_Re', 'hom_Abs') else N)
    zm = 0.5 * (z[:-1] + z[1:])
    ls = 1.0 / np.cosh(np.clip(aw0 * z, -300.0, 300.0))**2
    lm = 1.0 / np.cosh(np.clip(aw0 * zm, -300.0, 300.0))**2
    ph = (0.5 * hb0 * (1.0 + np.tanh(np.clip(aw0 * z, -300.0, 300.0)))) if init_state is None else init_state['ph'].copy()
    w = w0_g if init_state is None else init_state['w']

    if mode == 'hard':
        for _ in range(5 if coupled_hydro else 1):
            _, l, m2, a3 = sm_params(mh, T_w)
            hb = (a3 + np.sqrt(a3**2 - 16.0 * l * m2)) / (4.0 * l)
            eta_w = 0.3 * (eta_phi_T / T_w) * hb**2
            ph, w = solve_wall_BVP_sm(z, mh, T_w, np.zeros_like(z), ph, w)
            vw = (w / np.sqrt(eta_w**2 + w**2)) / ratio
            if coupled_hydro:
                hs = solve_sm_hydro_deflag(mh, T0, Tn, Tc, T1, vw, nG=nG)
                new_ratio = hs['v_fl'] / vw
                if abs(hs['T_w'] - T_w) < 1e-6 and abs(new_ratio - ratio) < 1e-6:
                    T_w, ratio = hs['T_w'], new_ratio
                    vw = (w / np.sqrt(eta_w**2 + w**2)) / ratio
                    break
                T_w, ratio = hs['T_w'], new_ratio
        return dict(vw=vw, w=w, T_w=T_w, eta_w=eta_w, ph=ph, ratio=ratio)

    if mode in ('hom_Re', 'hom_Abs'):
        for _ in range(5 if coupled_hydro else 1):
            _, l, m2, a3 = sm_params(mh, T_w)
            hb = (a3 + np.sqrt(a3**2 - 16.0 * l * m2)) / (4.0 * l)
            eta_w = 0.3 * (eta_phi_T / T_w) * hb**2
            for _ in range(80):
                Vpp = d2V_sm(ph, mh, T_w)
                Gh = (-T_w * np.sqrt(np.maximum(Vpp, 0.0)) / (4.0 * np.pi)) if mode == 'hom_Re' else (-T_w * np.sqrt(np.abs(Vpp)) / (4.0 * np.pi))
                Om = 0.5 * d3V_sm(ph, mh, T_w) * Gh
                if nG > 0:
                    mG2 = mG2_sm(ph, mh, T_w)
                    Gg = (-T_w * np.sqrt(np.maximum(mG2, 0.0)) / (4.0 * np.pi)) if mode == 'hom_Re' else (-T_w * np.sqrt(np.abs(mG2)) / (4.0 * np.pi))
                    Om = Om + 0.5 * nG * dmG2_dh_sm(ph, mh, T_w) * Gg
                phn, wn = solve_wall_BVP_sm(z, mh, T_w, Om, ph, w)
                if abs(wn - w) / w0_g < 1e-9:
                    ph, w = phn, wn; break
                ph, w = 0.6 * ph + 0.4 * phn, 0.6 * w + 0.4 * wn
            vw = (w / np.sqrt(eta_w**2 + w**2)) / ratio
            if coupled_hydro:
                hs = solve_sm_hydro_deflag(mh, T0, Tn, Tc, T1, vw, nG=nG)
                new_ratio = hs['v_fl'] / vw
                if abs(hs['T_w'] - T_w) < 1e-6 and abs(new_ratio - ratio) < 1e-6:
                    T_w, ratio = hs['T_w'], new_ratio
                    vw = (w / np.sqrt(eta_w**2 + w**2)) / ratio
                    break
                T_w, ratio = hs['T_w'], new_ratio
        return dict(vw=vw, w=w, T_w=T_w, eta_w=eta_w, ph=ph, Om=Om, ratio=ratio)

    # Full self-consistent inhomogeneous EFT
    if init_state is None:
        if nG == 0:
            ph, w = solve_wall_BVP_sm(z, mh, T_w, np.zeros_like(z), ph, w)
            Om = np.zeros_like(z)
        else:
            # Warm-start 1H+3G SC from its HomRe profile on the same N grid
            for _ in range(70):
                Vpp = d2V_sm(ph, mh, T_w); mG2 = mG2_sm(ph, mh, T_w)
                Om = (0.5 * d3V_sm(ph, mh, T_w) * (-T_w * np.sqrt(np.maximum(Vpp, 0.0)) / (4.0 * np.pi))
                      + 0.5 * nG * dmG2_dh_sm(ph, mh, T_w) * (-T_w * np.sqrt(np.maximum(mG2, 0.0)) / (4.0 * np.pi)))
                phn, wn = solve_wall_BVP_sm(z, mh, T_w, Om, ph, w)
                if abs(wn - w) / w0_g < 1e-8:
                    ph, w = phn, wn; break
                ph, w = 0.6 * ph + 0.4 * phn, 0.6 * w + 0.4 * wn
    else:
        Om = init_state['Om'].copy()

    w_lo = w0_g
    vw_nlo = np.nan
    c_sym = 0.0
    l0G = np.nan
    GG_tv = np.nan
    GG_tv_bulk = np.nan
    max_it = 10 if nG == 0 else 15
    prev_Om = None
    prev_R = None
    for it in range(max_it):
        _, l, m2, a3 = sm_params(mh, T_w)
        hb = (a3 + np.sqrt(a3**2 - 16.0 * l * m2)) / (4.0 * l)
        eta_w = 0.3 * (eta_phi_T / T_w) * hb**2
        vf = 0.0 if overdamped else (w / np.sqrt(eta_w**2 + w**2))
        g = 1.0 if overdamped else (1.0 / np.sqrt(1.0 - vf**2))
        cs = CubicSpline(z, ph); pm = cs(zm); dp = cs(z, 1)
        Vpp = d2V_sm(ph, mh, T_w); Vppm = d2V_sm(pm, mh, T_w)
        if sym_H:
            c_sym, psi, Ie = tune_riccati_zero_mode(z, Vpp, Vppm, ls, lm, w, aw0)
            MH2 = Vpp + c_sym * ls; MH2m = Vppm + c_sym * lm
            zpH = (1.0 / g) * Ie * np.exp(w * z) * psi**2
        else:
            c_sym = 0.0
            MH2, MH2m, zpH = Vpp, Vppm, None
        csH = CubicSpline(z, MH2)
        GH = T_w * compute_G_exact(
            z, MH2, MH2m, Vpp[0], Vpp[-1],
            lambda q: np.where((q >= z[0]) & (q <= z[-1]), csH(np.clip(q, z[0], z[-1]), 1), 0.0),
            eta_w, vf, aw0, zero_prof=zpH, mu_IR=mu_fac * aw0,
            overdamped=overdamped, w0_od=w,
            k_max_factor=16.0, k_min_factor=0.015, n_k=n_k, n_nu_seg=n_nu
        )
        Omn = 0.5 * d3V_sm(ph, mh, T_w) * GH
        if nG > 0:
            mG2 = mG2_sm(ph, mh, T_w); mG2m = mG2_sm(pm, mh, T_w)
            l0G, _ = find_ground_state(z, mG2 + 0.25 * (etaG_fac * w)**2)
            assert l0G > 0.0, f"Unexpected non-positive Goldstone ground state {l0G}"
            csG = CubicSpline(z, mG2)
            GG = T_w * compute_G_exact(
                z, mG2, mG2m, mG2[0], mG2[-1],
                lambda q: np.where((q >= z[0]) & (q <= z[-1]), csG(np.clip(q, z[0], z[-1]), 1), 0.0),
                etaG_fac * eta_w, vf, aw0, zero_prof=None, mu_IR=aw0,
                overdamped=overdamped, w0_od=etaG_fac * w,
                k_max_factor=16.0, k_min_factor=0.015, n_k=n_k, n_nu_seg=n_nu
            )
            GG_tv = GG[-1]
            GG_tv_bulk = -T_w * np.sqrt(max(mG2[-1], 0.0)) / (4.0 * np.pi)
            Omn = Omn + 0.5 * nG * dmG2_dh_sm(ph, mh, T_w) * GG

        if nG == 0 and it == 0 and init_state is None:
            wt = dp * np.exp(-w * z)
            w_nlo = w - np.trapezoid(wt * Omn, z) / np.trapezoid(dp * wt, z)
            vw_nlo = (w_nlo / np.sqrt(eta_w**2 + w_nlo**2)) / ratio
        R = Omn - Om
        om_res = np.max(np.abs(R)) / max(np.max(np.abs(Omn)), 1e-12)
        if nG == 0 and it == 0 and init_state is None:
            Om_next = Omn.copy()
        elif prev_R is not None and not coupled_hydro:
            dR = R - prev_R
            denom_aa = float(np.dot(dR, dR))
            beta = float(np.clip(np.dot(R, dR) / denom_aa, -0.5, 1.2)) if denom_aa > 1e-30 else 0.0
            alpha_aa = 0.75
            Om_next = (1.0 - beta) * (Om + alpha_aa * R) + beta * (prev_Om + alpha_aa * prev_R)
        else:
            mix_w = 0.80 if (init_state is not None and nG > 0) else 0.65
            Om_next = (1.0 - mix_w) * Om + mix_w * Omn
        prev_Om = Om.copy()
        prev_R = R.copy()
        Om = Om_next
        ph_n, w_n = solve_wall_BVP_sm(z, mh, T_w, Om, ph, w)
        vw_n = (w_n / np.sqrt(eta_w**2 + w_n**2)) / ratio
        T_prev = T_w
        ratio_prev = ratio
        if coupled_hydro:
            hs = solve_sm_hydro_deflag(mh, T0, Tn, Tc, T1, vw_n, nG=nG)
            T_w, ratio = hs['T_w'], hs['v_fl'] / vw_n
        dw_it = abs(w_n - w) / w_lo
        ph, w = ph_n, w_n
        if nG == 0:
            if (it > 0 or init_state is not None) and dw_it < 1e-4 and abs(T_w - T_prev) < 1e-5 and abs(ratio - ratio_prev) < 1e-5:
                break
        else:
            if dw_it < 1e-4 and om_res < 2.5e-3 and abs(T_w - T_prev) < 1e-5 and abs(ratio - ratio_prev) < 1e-5:
                break
    vw_final = (w / np.sqrt(eta_w**2 + w**2)) / ratio
    return dict(vw=vw_final, vw_nlo=vw_nlo, w=w, T_w=T_w, eta_w=eta_w, ph=ph, Om=Om,
                ratio=ratio, iters=it + 1, c_sym=c_sym, l0G=l0G,
                GG_tv=GG_tv, GG_tv_bulk=GG_tv_bulk, om_res=om_res, aw0=aw0)


def compute_sm_nlo_1H3G(mh, Tn, eta_phi_T, etaG_fac=1.0):
    """Strict linearised NLO (Fredholm) around hard LO wall (m_G^2(h_b) = 0) in Landau gauge xi=0."""
    _, l, m2, a3 = sm_params(mh, Tn)
    hb = (a3 + np.sqrt(a3**2 - 16.0 * l * m2)) / (4.0 * l)
    aw0 = hb * np.sqrt(l / 8.0)
    w0 = (hb / (2.0 * aw0)) * (1.5 * l * hb - 0.5 * a3)
    eta_w = 0.3 * (eta_phi_T / Tn) * hb**2
    vw0 = w0 / np.sqrt(eta_w**2 + w0**2)
    gamma = 1.0 / np.sqrt(1.0 - vw0**2)

    z = np.linspace(-10.0 / aw0, 20.0 / aw0, 361)
    zm = 0.5 * (z[:-1] + z[1:])
    hp = 0.5 * hb * (1.0 + np.tanh(np.clip(aw0 * z, -300.0, 300.0)))
    hm = 0.5 * hb * (1.0 + np.tanh(np.clip(aw0 * zm, -300.0, 300.0)))
    dh = 0.5 * hb * aw0 / np.cosh(np.clip(aw0 * z, -300.0, 300.0))**2
    wt = dh * np.exp(-w0 * z)
    denom = np.trapezoid(dh * wt, z)
    mH2 = d2V_sm(hp, mh, Tn); mH2_m = d2V_sm(hm, mh, Tn); dmH2 = d3V_sm(hp, mh, Tn)
    mG2 = mG2_sm(hp, mh, Tn); mG2_m = mG2_sm(hm, mh, Tn); dmG2 = dmG2_dh_sm(hp, mh, Tn)

    GH_re = -Tn * np.sqrt(np.maximum(mH2, 0.0)) / (4.0 * np.pi)
    GG_re = -Tn * np.sqrt(np.maximum(mG2, 0.0)) / (4.0 * np.pi)
    GH_abs = -Tn * np.sqrt(np.abs(mH2)) / (4.0 * np.pi)
    GG_abs = -Tn * np.sqrt(np.abs(mG2)) / (4.0 * np.pi)

    dw_H_re = -100.0 * np.trapezoid(wt * 0.5 * dmH2 * GH_re, z) / denom / w0
    dw_G_re = -100.0 * np.trapezoid(wt * 1.5 * dmG2 * GG_re, z) / denom / w0
    dw_H_abs = -100.0 * np.trapezoid(wt * 0.5 * dmH2 * GH_abs, z) / denom / w0
    dw_G_abs = -100.0 * np.trapezoid(wt * 1.5 * dmG2 * GG_abs, z) / denom / w0

    N1_H = (0.5 * hb)**2 * aw0 * sech4_laplace(w0 / aw0)
    N2_H = (0.5 * hb)**2 * aw0 * sech4_laplace(2.0 * w0 / aw0)
    zp_H = (1.0 / gamma) * (N2_H / N1_H**2) * dh**2
    csH = CubicSpline(z, mH2)
    GH_ex = Tn * compute_G_exact(
        z, mH2, mH2_m, m2, d2V_sm(hb, mh, Tn),
        lambda q: np.where((q >= z[0]) & (q <= z[-1]), csH(np.clip(q, z[0], z[-1]), 1), 0.0),
        eta_w, vw0, aw0, zero_prof=zp_H, mu_IR=aw0, n_k=32, n_nu_seg=18
    )
    dw_H_ex = -100.0 * np.trapezoid(wt * 0.5 * dmH2 * GH_ex, z) / denom / w0

    if etaG_fac == 1.0:
        z_ext = np.linspace(-15.0 / aw0, 60.0 / aw0, 2001)
        h_ext = 0.5 * hb * (1.0 + np.tanh(np.clip(aw0 * z_ext, -300.0, 300.0)))
        NG1 = np.trapezoid(np.exp(-w0 * z_ext) * h_ext**2, z_ext)
        NG2 = np.trapezoid(np.exp(-2.0 * w0 * z_ext) * h_ext**2, z_ext)
        zp_G = (1.0 / gamma) * (NG2 / NG1**2) * hp**2
    else:
        zp_G = None
    csG = CubicSpline(z, mG2)
    GG_ex = Tn * compute_G_exact(
        z, mG2, mG2_m, m2, 0.0,
        lambda q: np.where((q >= z[0]) & (q <= z[-1]), csG(np.clip(q, z[0], z[-1]), 1), 0.0),
        etaG_fac * eta_w, vw0, aw0, zero_prof=zp_G, mu_IR=aw0, n_k=32, n_nu_seg=18
    )
    dw_G_ex = -100.0 * np.trapezoid(wt * 1.5 * dmG2 * GG_ex, z) / denom / w0

    dw_tot_re = dw_H_re + dw_G_re
    dw_tot_abs = dw_H_abs + dw_G_abs
    dw_tot_ex = dw_H_ex + dw_G_ex
    rel_1H = 100.0 * ((1.0 + dw_H_ex / 100.0) / (1.0 + dw_H_re / 100.0) - 1.0)
    rel_4S = 100.0 * ((1.0 + dw_tot_ex / 100.0) / (1.0 + dw_tot_re / 100.0) - 1.0)
    return dict(dw_H_re=dw_H_re, dw_H_abs=dw_H_abs, dw_H_ex=dw_H_ex,
                dw_G_re=dw_G_re, dw_G_abs=dw_G_abs, dw_G_ex=dw_G_ex,
                dw_tot_re=dw_tot_re, dw_tot_abs=dw_tot_abs, dw_tot_ex=dw_tot_ex,
                rel_1H=rel_1H, rel_4S=rel_4S, vw0=vw0)


def run_suite_7():
    print("=" * 95)
    print("SUITE 7: Pillar 3 - WallGo SM Light Higgs (7A: Radial-Only 1H; 7B: Full Doublet 1H+3G, xi=0)")
    print("=" * 95)
    temps_cache = {}
    hard_cache = {}

    # --- PART 7A: Radial-Higgs-Only Truncation (1H baseline) ---
    print("  [7A] Radial-Higgs-Only Truncation (1H baseline):")
    for mh in [34.0, 45.0, 55.0, 65.0]:
        T0, Tc_hard, Tc_1H, Tc_4S, T1, Tn = find_sm_temps(mh, S3_target=140.0)
        temps_cache[mh] = (T0, Tc_hard, Tc_1H, Tc_4S, T1, Tn)
        _, lam_T, mT2, a3 = sm_params(mh, Tn)
        x_eff = lam_T * (Tn / a3)**(2.0 / 3.0)
        p_s, w_s, _ = sm_eos(mh, Tn, 'sym', 0)
        p_b, w_b, _ = sm_eos(mh, Tn, 'brk', 0)
        alpha_th = ((w_s - p_s) - (w_b - p_b) - (p_s - p_b) / 3.0) / (4.0 / 3.0 * w_s)
        vw_lte_1H = brentq(lambda v: solve_sm_hydro_deflag(mh, T0, Tn, Tc_1H, T1, v, 0)['P_diss_req'], 0.05, 0.55, xtol=1e-5)
        print(f"    [mh={mh:.1f} GeV] T0={T0:.3f}, Tc(1H)={Tc_1H:.3f}, Tn={Tn:.3f} GeV | x_eff={x_eff:.4f}, alpha_th={alpha_th:.3e}, vw_LTE(1H)={vw_lte_1H:.4f}")

        ro_base = solve_sm_wall(mh, T0, Tn, Tc_1H, T1, 2.37, 'inhom_SC', False, overdamped=True, nG=0, n_k=24, n_nu=14)
        for tag, eta_phi_T in [("Weak+Asym (2.37)", 2.37), ("LL QCD+W  (3.22)", 3.22)]:
            rh = solve_sm_wall(mh, T0, Tn, Tc_1H, T1, eta_phi_T, 'hard', False, nG=0)
            rr = solve_sm_wall(mh, T0, Tn, Tc_1H, T1, eta_phi_T, 'hom_Re', False, nG=0)
            ra = solve_sm_wall(mh, T0, Tn, Tc_1H, T1, eta_phi_T, 'hom_Abs', False, nG=0)
            vw_od = ro_base['w'] / np.sqrt(rh['eta_w']**2 + ro_base['w']**2)
            ri = solve_sm_wall(mh, T0, Tn, Tc_1H, T1, eta_phi_T, 'inhom_SC', False, overdamped=False, nG=0, n_k=24, n_nu=14)
            hard_cache[(mh, eta_phi_T, False)] = rh['vw']
            print(f"      Fixed Tn | {tag}: Hard={rh['vw']:.5f}, HomRe={rr['vw']:.5f} ({100*(rr['vw']/rh['vw']-1):+.2f}%), "
                  f"HomAbs={ra['vw']:.5f}, InhOD={vw_od:.5f}, InhNLO={ri['vw_nlo']:.5f}, "
                  f"InhSC={ri['vw']:.5f} (vs HomRe={100*(ri['vw']/rr['vw']-1):+.2f}%, vs Hard={100*(ri['vw']/rh['vw']-1):+.2f}%)")
            assert abs(ri['vw'] / rr['vw'] - 1.0) < 0.015

            if eta_phi_T == 2.37:
                ch = solve_sm_wall(mh, T0, Tn, Tc_1H, T1, eta_phi_T, 'hard', True, nG=0)
                cr = solve_sm_wall(mh, T0, Tn, Tc_1H, T1, eta_phi_T, 'hom_Re', True, nG=0)
                ca = solve_sm_wall(mh, T0, Tn, Tc_1H, T1, eta_phi_T, 'hom_Abs', True, nG=0)
                hs0 = solve_sm_hydro_deflag(mh, T0, Tn, Tc_1H, T1, ri['vw'], nG=0)
                init_h = dict(ph=ri['ph'], w=ri['w'], Om=ri['Om'], T_w=hs0['T_w'], ratio=hs0['v_fl'] / ri['vw'])
                ci = solve_sm_wall(mh, T0, Tn, Tc_1H, T1, eta_phi_T, 'inhom_SC', True, overdamped=False, nG=0, n_k=24, n_nu=14, init_state=init_h)
                hard_cache[(mh, eta_phi_T, True)] = ch['vw']
                print(f"      CouplHyd | {tag}: Hard={ch['vw']:.5f}, HomRe={cr['vw']:.5f} ({100*(cr['vw']/ch['vw']-1):+.2f}%), "
                      f"HomAbs={ca['vw']:.5f}, InhSC={ci['vw']:.5f} (vs HomRe={100*(ci['vw']/cr['vw']-1):+.2f}%, "
                      f"vs Hard={100*(ci['vw']/ch['vw']-1):+.2f}%, Tw={ci['T_w']:.5f})")
                assert abs(ci['vw'] / cr['vw'] - 1.0) < 0.015

    # --- PART 7B-1: Full SM Doublet (1H + 3G, Landau gauge xi = 0) — Strict Linearised NLO ---
    print("\n  [7B-1] Full SM Higgs Doublet in Landau Gauge (xi=0): Strict Linearised NLO (m_G^2(h_b)=0):")
    print("    mh  | e_phiT |  1H HomRe / Inhom (diff)   |  3G HomRe / Inhom (diff)    | 1H+3G HomRe / Inhom (diff)  | Rel(1H) | Rel(1H+3G)")
    for mh in [34.0, 45.0, 55.0, 65.0]:
        Tn = temps_cache[mh][5]
        for ept in [2.37, 3.22]:
            n = compute_sm_nlo_1H3G(mh, Tn, ept, etaG_fac=1.0)
            print(f"   {mh:4.1f} |  {ept:4.2f}  | {n['dw_H_re']:+6.2f}% / {n['dw_H_ex']:+6.2f}% ({n['dw_H_ex']-n['dw_H_re']:+5.2f}pp) | "
                  f"{n['dw_G_re']:+6.2f}% / {n['dw_G_ex']:+6.2f}% ({n['dw_G_ex']-n['dw_G_re']:+5.2f}pp) | "
                  f"{n['dw_tot_re']:+6.2f}% / {n['dw_tot_ex']:+6.2f}% ({n['dw_tot_ex']-n['dw_tot_re']:+5.2f}pp) | "
                  f"{n['rel_1H']:+6.2f}% |  {n['rel_4S']:+7.2f}%")
            assert n['dw_G_ex'] - n['dw_G_re'] < -0.6 and n['rel_4S'] < -1.5

    # --- PART 7B-2: Full SM Doublet (1H + 3G, Landau gauge xi = 0) — EOS & Self-Consistent Nonlinear ---
    print("\n  [7B-2] Full SM Higgs Doublet in Landau Gauge (xi=0): EOS & Self-Consistent Nonlinear Backreaction:")
    sc_store = {}
    for mh in [34.0, 45.0, 55.0, 65.0]:
        T0, Tc_hard, Tc_1H, Tc_4S, T1, Tn = temps_cache[mh]
        _, l, m2, a3 = sm_params(mh, Tn)
        hb = (a3 + np.sqrt(a3**2 - 16.0 * l * m2)) / (4.0 * l)
        dV_hard = -V_sm(hb, mh, Tn)
        dV_4S_poly = Veff_sm_phase(mh, Tn, 'sym', 3) - Veff_sm_phase(mh, Tn, 'brk', 3)
        V0_4S = -(Tn / (12.0 * np.pi)) * (m2**1.5 + 3.0 * m2**1.5)
        dV_4S_h0 = V0_4S - Veff_sm_phase(mh, Tn, 'brk', 3)
        vw_lte_4S = brentq(lambda v: solve_sm_hydro_deflag(mh, T0, Tn, Tc_4S, T1, v, 3)['P_diss_req'], 0.02, 0.55, xtol=1e-4)

        hr2 = solve_sm_wall(mh, T0, Tn, Tc_4S, T1, 2.37, 'hom_Re', False, nG=3)
        ha2 = solve_sm_wall(mh, T0, Tn, Tc_4S, T1, 2.37, 'hom_Abs', False, nG=3)
        sc2_sym = solve_sm_wall(mh, T0, Tn, Tc_4S, T1, 2.37, 'inhom_SC', False, nG=3, sym_H=True, N=241, n_k=20, n_nu=12)
        sc2_raw = solve_sm_wall(mh, T0, Tn, Tc_4S, T1, 2.37, 'inhom_SC', False, nG=3, sym_H=False, N=241, n_k=20, n_nu=12)
        sc_store[mh] = (hr2, sc2_sym, sc2_raw)
        h_fv, h_tv = hr2['ph'][0], hr2['ph'][-1]
        mG2_tv = mG2_sm(h_tv, mh, Tn)
        print(f"    [mh={mh:.1f} GeV] Tc(1H+3G)={Tc_4S:.3f} [hard={Tc_hard:.3f}], dV(h_FV=0)={100*(dV_4S_h0/dV_hard-1):+.1f}%, "
              f"dV(poly)={100*(dV_4S_poly/dV_hard-1):+.1f}%, h_FV={h_fv:+.2f} ({100*abs(h_fv)/hb:.1f}% hb), "
              f"mG2(TV)={mG2_tv:+.2f}, l0G/a^2={sc2_sym['l0G']/sc2_sym['aw0']**2:+.3f}, GG(TV)={sc2_sym['GG_tv']:+.2f} [bulk={sc2_sym['GG_tv_bulk']:+.2f}], vw_LTE={vw_lte_4S:.4f}")
        assert abs(sc2_sym['GG_tv'] - sc2_sym['GG_tv_bulk']) / abs(sc2_sym['GG_tv_bulk']) < 2e-3

        vh2 = hard_cache[(mh, 2.37, False)]
        print(f"      Fixed Tn | Weak+Asym (2.37): HomRe={hr2['vw']:.5f} ({100*(hr2['vw']/vh2-1):+.2f}% vs Hard), HomAbs={ha2['vw']:.5f} ({100*(ha2['vw']/hr2['vw']-1):+.2f}%), "
              f"SC(symH)={sc2_sym['vw']:.5f} (vs HomRe={100*(sc2_sym['vw']/hr2['vw']-1):+.2f}%, vs Hard={100*(sc2_sym['vw']/vh2-1):+.2f}%, c_sym/a^2={sc2_sym['c_sym']/sc2_sym['aw0']**2:+.3f}), "
              f"SC(rawH)={sc2_raw['vw']:.5f} (vs HomRe={100*(sc2_raw['vw']/hr2['vw']-1):+.2f}%)")

        # Coupled hydro with consistent 1H+3G EOS (warm-started from fixed-Tn SC)
        ch4 = solve_sm_wall(mh, T0, Tn, Tc_4S, T1, 2.37, 'hard', True, nG=3)
        cr4 = solve_sm_wall(mh, T0, Tn, Tc_4S, T1, 2.37, 'hom_Re', True, nG=3)
        ca4 = solve_sm_wall(mh, T0, Tn, Tc_4S, T1, 2.37, 'hom_Abs', True, nG=3)
        hs_s = solve_sm_hydro_deflag(mh, T0, Tn, Tc_4S, T1, sc2_sym['vw'], nG=3)
        init_s = dict(ph=sc2_sym['ph'], w=sc2_sym['w'], Om=sc2_sym['Om'], T_w=hs_s['T_w'], ratio=hs_s['v_fl'] / sc2_sym['vw'])
        csc_sym = solve_sm_wall(mh, T0, Tn, Tc_4S, T1, 2.37, 'inhom_SC', True, nG=3, sym_H=True, N=241, n_k=20, n_nu=12, init_state=init_s)
        hs_r = solve_sm_hydro_deflag(mh, T0, Tn, Tc_4S, T1, sc2_raw['vw'], nG=3)
        init_r = dict(ph=sc2_raw['ph'], w=sc2_raw['w'], Om=sc2_raw['Om'], T_w=hs_r['T_w'], ratio=hs_r['v_fl'] / sc2_raw['vw'])
        csc_raw = solve_sm_wall(mh, T0, Tn, Tc_4S, T1, 2.37, 'inhom_SC', True, nG=3, sym_H=False, N=241, n_k=20, n_nu=12, init_state=init_r)
        print(f"      CouplHyd | Weak+Asym (2.37): Hard={ch4['vw']:.5f}, HomRe={cr4['vw']:.5f} ({100*(cr4['vw']/ch4['vw']-1):+.2f}%), HomAbs={ca4['vw']:.5f}, "
              f"SC(symH)={csc_sym['vw']:.5f} (vs HomRe={100*(csc_sym['vw']/cr4['vw']-1):+.2f}%, vs Hard={100*(csc_sym['vw']/ch4['vw']-1):+.2f}%, Tw={csc_sym['T_w']:.5f}), "
              f"SC(rawH)={csc_raw['vw']:.5f} (vs HomRe={100*(csc_raw['vw']/cr4['vw']-1):+.2f}%)")

        # LL QCD+W (eta_phi*T = 3.22) warm-started from 2.37 fixed-Tn profiles
        vh3 = hard_cache[(mh, 3.22, False)]
        hr3 = solve_sm_wall(mh, T0, Tn, Tc_4S, T1, 3.22, 'hom_Re', False, nG=3)
        ha3 = solve_sm_wall(mh, T0, Tn, Tc_4S, T1, 3.22, 'hom_Abs', False, nG=3)
        init_3s = dict(ph=sc2_sym['ph'], w=sc2_sym['w'], Om=sc2_sym['Om'], T_w=Tn, ratio=1.0)
        sc3_sym = solve_sm_wall(mh, T0, Tn, Tc_4S, T1, 3.22, 'inhom_SC', False, nG=3, sym_H=True, N=241, n_k=20, n_nu=12, init_state=init_3s)
        init_3r = dict(ph=sc2_raw['ph'], w=sc2_raw['w'], Om=sc2_raw['Om'], T_w=Tn, ratio=1.0)
        sc3_raw = solve_sm_wall(mh, T0, Tn, Tc_4S, T1, 3.22, 'inhom_SC', False, nG=3, sym_H=False, N=241, n_k=20, n_nu=12, init_state=init_3r)
        print(f"      Fixed Tn | LL QCD+W  (3.22): HomRe={hr3['vw']:.5f} ({100*(hr3['vw']/vh3-1):+.2f}% vs Hard), HomAbs={ha3['vw']:.5f}, "
              f"SC(symH)={sc3_sym['vw']:.5f} (vs HomRe={100*(sc3_sym['vw']/hr3['vw']-1):+.2f}%, vs Hard={100*(sc3_sym['vw']/vh3-1):+.2f}%), "
              f"SC(rawH)={sc3_raw['vw']:.5f} (vs HomRe={100*(sc3_raw['vw']/hr3['vw']-1):+.2f}%)")
        assert sc2_raw['vw'] / hr2['vw'] - 1.0 < -0.012

    # --- PART 7B-3: Perturbativity, 16x mu_IR, Overdamped & Goldstone-Damping Diagnostics ---
    print("\n  [7B-3] Perturbativity, 16x mu_IR, Overdamped & Goldstone-Damping Diagnostics (1H+3G):")
    for mh in [34.0, 65.0]:
        T0, Tc_hard, Tc_1H, Tc_4S, T1, Tn = temps_cache[mh]
        hr2, sc2_sym, sc2_raw = sc_store[mh]
        init_b = dict(ph=sc2_sym['ph'], w=sc2_sym['w'], Om=sc2_sym['Om'], T_w=Tn, ratio=1.0)
        r_lo = solve_sm_wall(mh, T0, Tn, Tc_4S, T1, 2.37, 'inhom_SC', False, nG=3, sym_H=True, mu_fac=0.25, N=241, n_k=20, n_nu=12, init_state=init_b)
        r_hi = solve_sm_wall(mh, T0, Tn, Tc_4S, T1, 2.37, 'inhom_SC', False, nG=3, sym_H=True, mu_fac=4.0, N=241, n_k=20, n_nu=12, init_state=init_b)
        r_od = solve_sm_wall(mh, T0, Tn, Tc_4S, T1, 2.37, 'inhom_SC', False, overdamped=True, nG=3, sym_H=True, N=241, n_k=20, n_nu=12, init_state=init_b)
        vw_od = r_od['w'] / np.sqrt(hr2['eta_w']**2 + r_od['w']**2)
        sp_mu = 100.0 * (max(r_lo['vw'], sc2_sym['vw'], r_hi['vw']) - min(r_lo['vw'], sc2_sym['vw'], r_hi['vw'])) / sc2_sym['vw']
        sp_sch = 100.0 * (sc2_sym['vw'] - sc2_raw['vw']) / hr2['vw']
        print(f"    mh={mh:4.1f} GeV: 16x mu_IR [0.25a, a, 4a] = [{r_lo['vw']:.5f}, {sc2_sym['vw']:.5f}, {r_hi['vw']:.5f}] (spread={sp_mu:.2f}%), "
              f"symH-rawH spread={sp_sch:+.2f} pp, OD={vw_od:.5f} (vs HomRe={100*(vw_od/hr2['vw']-1):+.2f}%)")
        n_e2 = compute_sm_nlo_1H3G(mh, Tn, 2.37, etaG_fac=2.0)
        if mh == 34.0:
            sc_e2 = solve_sm_wall(mh, T0, Tn, Tc_4S, T1, 2.37, 'inhom_SC', False, nG=3, sym_H=True, etaG_fac=2.0, N=241, n_k=20, n_nu=12, init_state=init_b)
            print(f"    mh=34.0 GeV eta_G=2*eta_w sensitivity: NLO dw_G={n_e2['dw_G_ex']:+.2f}% (diff vs HomRe={n_e2['dw_G_ex']-n_e2['dw_G_re']:+.2f}pp), "
                  f"SC(symH)={sc_e2['vw']:.5f} (vs HomRe={100*(sc_e2['vw']/hr2['vw']-1):+.2f}%)")
        else:
            print(f"    mh=65.0 GeV eta_G=2*eta_w sensitivity: NLO dw_G={n_e2['dw_G_ex']:+.2f}% (diff vs HomRe={n_e2['dw_G_ex']-n_e2['dw_G_re']:+.2f}pp)")
    print("  ==> SUITE 7 PASSED\n")


def main():
    t_start = time.time()
    t0 = time.time(); run_suite_1(); print(f"  [Suite 1 runtime: {time.time()-t0:.1f}s]")
    t0 = time.time(); run_suite_2(); print(f"  [Suite 2 runtime: {time.time()-t0:.1f}s]")
    t0 = time.time(); run_suite_3(); print(f"  [Suite 3 runtime: {time.time()-t0:.1f}s]")
    t0 = time.time(); ys_sb = run_suite_4(); print(f"  [Suite 4 runtime: {time.time()-t0:.1f}s]")
    t0 = time.time(); run_suite_5(ys_sb); print(f"  [Suite 5 runtime: {time.time()-t0:.1f}s]")
    t0 = time.time(); run_suite_6(); print(f"  [Suite 6 runtime: {time.time()-t0:.1f}s]")
    t0 = time.time(); run_suite_7(); print(f"  [Suite 7 runtime: {time.time()-t0:.1f}s]")
    print("=" * 95)
    print(f"ALL 7 VERIFICATION SUITES PASSED SUCCESSFULLY! Total runtime: {time.time()-t_start:.1f}s")
    print("=" * 95)


if __name__ == '__main__':
    main()
