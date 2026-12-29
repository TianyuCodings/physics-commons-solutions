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
           capillary zero-mode decoupling & mu_IR invariance vs 2411.05075).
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
           2411.04970 Sec. 6.2 + 2512.16663 Sec. 4, mh = 34, 45, 55, 65 GeV)
           at both fixed T = T_n and with fully coupled relativistic
           deflagration hydrodynamics.
"""

import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.linalg import eigh_tridiagonal, solve_continuous_lyapunov
from scipy.optimize import brentq
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import spsolve


# =============================================================================
# CORE SOLVER LIBRARY (vectorized infinite-domain Riccati-Wronskian + WKB c3)
# =============================================================================

def expm1_ratio(alpha, h):
    """Compute (1 - exp(-alpha*h)) / alpha accurately for real or complex alpha."""
    x = alpha * h
    small = np.abs(x) < 1e-5
    out = np.empty_like(x)
    if np.any(small):
        xs = x[small]
        out[small] = h * (1.0 - 0.5 * xs + xs**2 / 6.0 - xs**3 / 24.0 + xs**4 / 120.0)
    if np.any(~small):
        xl = x[~small]
        out[~small] = -np.expm1(-xl) / alpha[~small]
    return out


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
    Precomputes transcendental factors across all spatial cells and (k, nu) nodes.
    """
    N = len(W_mid) + 1
    M = len(shift_arr)
    km = _pos_sqrt(W_m + shift_arr)
    kp = _pos_sqrt(W_p + shift_arr)

    # Precompute all cell-level quantities in vectorized 2D NumPy ops (N-1, M)
    kap_all = _pos_sqrt(W_mid[:, None] + shift_arr[None, :])
    a_all = kap_all.real
    b_all = kap_all.imag
    e2_all = np.exp((-2.0 * h) * kap_all)
    th_all = (1.0 - e2_all) / (1.0 + e2_all)

    # Left-to-right exponential ratios
    amL = 2.0 * a_all - w0
    apL = 2.0 * a_all + w0
    emL = np.exp((-h) * amL)
    r_amL = expm1_ratio(amL, h)
    r_apL = emL * expm1_ratio(apL, h)
    r_cL = emL * expm1_ratio(w0 - 2j * b_all, h)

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
        tpp = (cp.real * cp.real + cp.imag * cp.imag) * r_amL[j]
        tmm = (cm.real * cm.real + cm.imag * cm.imag) * r_apL[j]
        tc = 2.0 * (cp * np.conj(cm) * r_cL[j]).real
        JL[j + 1] = inv_r2 * (emL[j] * JL[j] + tpp + tmm + tc)

    # Right-to-left exponential ratios (w0 -> -w0)
    emR = np.exp((-h) * apL)
    r_amR = expm1_ratio(apL, h)
    r_apR = emR * expm1_ratio(amL, h)
    r_cR = emR * expm1_ratio(-w0 - 2j * b_all, h)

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
        tpp = (cp.real * cp.real + cp.imag * cp.imag) * r_amR[j]
        tmm = (cm.real * cm.real + cm.imag * cm.imag) * r_apR[j]
        tc = 2.0 * (cp * np.conj(cm) * r_cR[j]).real
        JR[j] = inv_r2 * (emR[j] * JR[j + 1] + tpp + tmm + tc)

    denom = PL + PR
    return (JL + JR) / (denom.real * denom.real + denom.imag * denom.imag)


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
        # Overdamped relativistic regime: resolve nu_zero, nu_rel = nu_res^2/gamma_eta, and gamma_eta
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
        # Below nu_res: optional zero-mode panel [0, nu_lo], then [nu_lo, nu_res] via nu = nu_res*cos(th)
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
        # Above nu_res: exact mass-shell parametrization nu = nu_res * sec(th)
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
    """Exact WKB-Boltzmann O(1/k_perp^3) wake coefficient c_3(z) (T = 1)."""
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

    m_ref2 = max(M2_p, 1e-6 * a_scale**2)
    sub_free = np.sum((k_arr * dk_arr / (2.0 * np.pi)) / (2.0 * np.sqrt(k_arr**2 + m_ref2)))
    sub_zero = np.sum((k_arr * dk_arr / (2.0 * np.pi)) / k_arr**2) if has_zero else 0.0
    if has_zero:
        sub_free += (k_min**2 / (4.0 * np.pi)) / (2.0 * np.sqrt(k_min**2 + m_ref2))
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
    """Reproduce Dashko & Ekstedt (2411.05075) static coinciding-point propagator G_DE(z)
    via batched piecewise-constant Mobius Riccati (matches DOP853 to <1e-5)."""
    phi_b, a, w0 = solve_cubic_quartic_LO(x, y)
    zm = 0.5 * (z_grid[:-1] + z_grid[1:])
    h = z_grid[1] - z_grid[0]
    W = Vpp_cq_z(z_grid, x, y, phi_b, a) + 0.25 * w0**2
    W_mid = Vpp_cq_z(zm, x, y, phi_b, a) + 0.25 * w0**2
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

    # Vectorized continuum Riccati ODE across all k simultaneously (exact continuum lambda_0 = 0!)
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


# =============================================================================
# SUITE 1: ANALYTICAL IDENTITIES & PHYSICAL LIMITS
# =============================================================================

def run_suite_1():
    print("=" * 95)
    print("SUITE 1: Exact Mathematical Identities & Physical Limits")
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
    # Fixed kink mass profile M^2(z) = 0.5*(m_m^2 + m_p^2) + 0.5*(m_p^2 - m_m^2)*tanh(z)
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

    # Contrast exact mu_IR invariance vs Dashko-Ekstedt spurious mu drift at x=0.50, y=0.103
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
    gamma = 1.0 / np.sqrt(1.0 - vw**2)
    eta = w0 / (gamma * vw)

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

    # 2B: Continuum limit of discrete Lyapunov (L=16, dz=0.20 -> 0.133) vs infinite-domain Riccati
    # Note: 2nd-order centered-difference discretization introduces a known O(vw^2 * dz) UV lattice
    # dispersion shift C_lat(dz) = (1/(pi*dz)) int_0^pi dth / [gamma*(4/dz^2 sin^2(th/2) - vw^2/dz^2 sin^2(th) + k^2 + m^2)]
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
            # Exact analytic centered-difference lattice dispersion prediction in FV (z = -6):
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
    print("SUITE 3: Exact Large-k_perp WKB-Boltzmann c_3(z), vw -> 0 Limit & Convergence")
    print("=" * 95)
    # 3A: WKB-Boltzmann c_3(z) check at x=0.05, y=0.542, vw=0.8 (fine spatial grid so k*h <= 1)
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
    # Verify exact sign flip at z=0 (true wake c3 < 0 while local c3_loc > 0)
    i0 = np.argmin(np.abs(z))
    assert c3_num[i0] < 0.0 and c3_wkb[i0] < 0.0 and c3_loc[i0] > 0.0

    # 3B: vw -> 0 continuity & grid/quadrature convergence at x=0.50, y=0.103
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
    # 4A: Verify nucleation curve y_nucl(x) from S_b = 126 via shooting ODE
    xs_sb = [0.05, 0.10, 0.15, 0.20, 0.24, 0.30, 0.40, 0.50]
    ys_sb = {x: solve_y_nucl_Sb(x, 126.0) for x in xs_sb}
    print("  [4A] 3D nucleation curve y_nucl(x) at S_b = 126:")
    print("       " + ", ".join(f"({x:.2f}: {ys_sb[x]:.5f})" for x in xs_sb))
    assert abs(ys_sb[0.05] - 0.54203) < 5e-4 and abs(ys_sb[0.50] - 0.10340) < 5e-4

    # 4B: Exact Fig. 1 propagator comparison (DE vs Lorentz-consistent)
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
        G_de, _ = compute_G_DE(z, x, y, mu_zero=1.0)
        G_ex0 = compute_G_exact(z, Vpp, Vpp_m, m_m2, m_p2, lambda q: dVpp_cq_dz(q, x, y, pb, a),
                                1.0, 0.0, a, zero_prof=(N2 / N1**2) * dphi**2, mu_IR=a,
                                overdamped=True, w0_od=w0, n_k=40, n_nu_seg=24)
        vw = 0.5; g = 1.0 / np.sqrt(1.0 - vw**2); et = w0 / (g * vw)
        G_ex5 = compute_G_exact(z, Vpp, Vpp_m, m_m2, m_p2, lambda q: dVpp_cq_dz(q, x, y, pb, a),
                                et, vw, a, zero_prof=(1.0 / g) * (N2 / N1**2) * dphi**2, mu_IR=a,
                                overdamped=False, n_k=40, n_nu_seg=24)
        print(f"       ({x:4.2f}, {y:5.3f}) | {G_de[0]:+9.5f} {np.max(G_de):+9.5f} {G_de[-1]:+9.5f} | "
              f"{G_ex0[0]:+8.5f} [{-np.sqrt(m_m2)/(4*np.pi):+7.4f}] {np.max(G_ex0):+9.5f} {np.max(G_ex5):+9.5f} {G_ex0[-1]:+8.5f} [{-np.sqrt(m_p2)/(4*np.pi):+7.4f}]")
        assert abs(G_ex0[0] - (-np.sqrt(m_m2) / (4 * np.pi))) < 5e-4
        assert abs(G_ex0[-1] - (-np.sqrt(m_p2) / (4 * np.pi))) < 5e-4

    # 4C: Complete Master Table of dw/w0 across x and vw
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
    for _ in range(25):
        F = np.zeros(ni + 1)
        d2 = (phi[2:] - 2.0 * phi[1:-1] + phi[:-2]) / h**2
        dp = (phi[2:] - phi[:-2]) / (2.0 * h)
        F[:ni] = -d2 + w * dp + dV_cq(phi[1:-1], x, y) + Omega_grid[1:-1]
        F[ni] = phi[ip] - pmid
        if np.max(np.abs(F)) < 1e-11:
            break
        J = lil_matrix((ni + 1, ni + 1))
        Vpp = d2V_cq(phi[1:-1], x, y)
        for k in range(ni):
            J[k, k] = 2.0 / h**2 + Vpp[k]
            if k > 0: J[k, k - 1] = -1.0 / h**2 - w / (2.0 * h)
            if k < ni - 1: J[k, k + 1] = -1.0 / h**2 + w / (2.0 * h)
            J[k, ni] = dp[k]
        J[ni, ip - 1] = 1.0
        dl = spsolve(J.tocsc(), -F)
        phi[1:-1] += dl[:ni]; w += dl[ni]
    return phi, w


def find_ground_state(z, W_grid):
    h = z[1] - z[0]
    vals, vecs = eigh_tridiagonal(2.0 / h**2 + W_grid[1:-1], -np.ones(len(z) - 3) / h**2,
                                  select='i', select_range=(0, 0))
    psi = np.zeros_like(z); psi[1:-1] = vecs[:, 0] / np.sqrt(h)
    if psi[np.argmax(np.abs(psi))] < 0.0:
        psi = -psi
    return vals[0], psi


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
    for it in range(n_iter):
        vw = w / np.sqrt(eta_fix**2 + w**2)
        g = 1.0 / np.sqrt(1.0 - vw**2)
        cs = CubicSpline(z, phi); pm = cs(zm); dp = cs(z, 1)
        Vpp = d2V_cq(phi, x, y); Vppm = d2V_cq(pm, x, y)
        c_sym = 0.0
        for _ in range(5):
            l0, psi = find_ground_state(z, Vpp + c_sym * ls + 0.25 * w**2)
            if abs(l0) < 1e-11:
                break
            c_sym -= l0 / np.trapezoid(psi**2 * ls, z)
        M2 = Vpp + c_sym * ls; M2m = Vppm + c_sym * lm
        Ie = np.trapezoid(np.exp(-w * z) * psi**2, z)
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
        Om = Omn if it == 0 else (1.0 - mix) * Om + mix * Omn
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

    # Nonlinear mu_IR stability across 16x range at x=0.20, vw0=0.50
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
    assert spread_pct < 0.15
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
# SUITE 7: PILLAR 3 - WALLGO SM WITH LIGHT HIGGS (2411.04970 + 2512.16663)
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


def Veff_sm_phase(mh, T, phase):
    _, l, m2, a3 = sm_params(mh, T)
    disc = a3**2 - 16.0 * l * m2
    dVe = lambda h: dV_sm(h, mh, T) + 0.5 * d3V_sm(h, mh, T) * (-T * np.sqrt(max(d2V_sm(h, mh, T), 0.0)) / (4.0 * np.pi))
    if phase == 'sym':
        if m2 <= 0.0:
            return 0.0
        hfv = brentq(dVe, -2.0 * a3 / l, 0.0)
        return V_sm(hfv, mh, T) - (T / (12.0 * np.pi)) * max(d2V_sm(hfv, mh, T), 0.0)**1.5
    if disc <= 0.0:
        return np.nan
    ht = (a3 - np.sqrt(disc)) / (4.0 * l); hb = (a3 + np.sqrt(disc)) / (4.0 * l)
    htv = brentq(dVe, 0.5 * (ht + hb), 1.5 * hb)
    return V_sm(htv, mh, T) - (T / (12.0 * np.pi)) * max(d2V_sm(htv, mh, T), 0.0)**1.5


def sm_eos(mh, T, phase):
    p = lambda TT: A_RAD * TT**4 - Veff_sm_phase(mh, TT, phase)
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
    Tc_1L = brentq(lambda T: Veff_sm_phase(mh, T, 'sym') - Veff_sm_phase(mh, T, 'brk'),
                   T0 + 0.3, T1 - 1e-4)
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
        for _ in range(34):
            um = 0.5 * (ulo + uhi)
            s, _ = shoot(pb - np.exp(-um))
            if s > 0: uhi = um
            else: ulo = um
        _, sol = shoot(pb - np.exp(-0.5 * (ulo + uhi)))
        idx = np.argmin(np.abs(sol.y[0]))
        r, dph = sol.t[:idx + 1], sol.y[1][:idx + 1]
        return (4.0 * np.pi / 3.0) * np.trapezoid(r**2 * dph**2, r)
    Tn = brentq(lambda T: S3_T(T) - S3_target, T0 + 0.05, Tc_hard - 1e-4, xtol=1e-5)
    return T0, Tc_1L, T1, Tn


def solve_sm_hydro_deflag(mh, T0, Tn, Tc, T1, vw):
    cs2 = 1.0 / 3.0
    v_m = vw; g_m = 1.0 / np.sqrt(1.0 - v_m**2)
    def match_Tp(T_m):
        p_m, w_m, s_m = sm_eos(mh, T_m, 'brk')
        if not np.isfinite(p_m):
            return None
        j = w_m * g_m**2 * v_m
        M = w_m * g_m**2 * v_m**2 + p_m
        T_hi = brentq(lambda T: sm_eos(mh, T, 'sym')[0] - M, 0.5 * T0, 2.0 * Tc)
        T_cs = brentq(lambda T: sm_eos(mh, T, 'sym')[0] - (M - j / np.sqrt(3.0)), 0.5 * T0, T_hi)
        def eq(T_p):
            p_p, w_p, _ = sm_eos(mh, T_p, 'sym')
            v_p = (M - p_p) / j
            return np.nan if (v_p <= 0.0 or v_p >= 1.0) else (w_p * v_p / (1.0 - v_p**2) - j)
        if eq(T_cs) * eq(T_hi - 1e-10) <= 0.0:
            T_p = brentq(eq, T_cs, T_hi - 1e-10, xtol=1e-11)
            p_p, w_p, s_p = sm_eos(mh, T_p, 'sym')
            return T_p, (M - p_p) / j, p_p, w_p, s_p, p_m, w_m, s_m
        return None
    def shock_Tn(T_p, v_p):
        v_fl0 = (vw - v_p) / (1.0 - vw * v_p)
        if v_fl0 <= 1e-12:
            return T_p
        _, w_p, _ = sm_eos(mh, T_p, 'sym')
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
        return brentq(lambda T: sm_eos(mh, T, 'sym')[1] - w_n_pred, 0.5 * T0, 1.5 * Tc, xtol=1e-10)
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
    hm = brentq(lambda p: dV_sm(p, mh, T) + Om[0], -2.0 * ht, 0.7 * ht)
    hp = brentq(lambda p: dV_sm(p, mh, T) + Om[-1], 0.5 * (ht + hb), 1.5 * hb)
    hmid = 0.5 * (hm + hp); ip = np.argmin(np.abs(z))
    phi = hi.copy(); phi[0] = hm; phi[-1] = hp; w = wi; ni = N - 2
    for _ in range(25):
        F = np.zeros(ni + 1)
        d2 = (phi[2:] - 2.0 * phi[1:-1] + phi[:-2]) / h**2
        dp = (phi[2:] - phi[:-2]) / (2.0 * h)
        F[:ni] = -d2 + w * dp + dV_sm(phi[1:-1], mh, T) + Om[1:-1]
        F[ni] = phi[ip] - hmid
        if np.max(np.abs(F)) < 1e-10 * max(1.0, abs(dV_sm(hmid, mh, T))):
            break
        J = lil_matrix((ni + 1, ni + 1)); Vpp = d2V_sm(phi[1:-1], mh, T)
        for k in range(ni):
            J[k, k] = 2.0 / h**2 + Vpp[k]
            if k > 0: J[k, k - 1] = -1.0 / h**2 - w / (2.0 * h)
            if k < ni - 1: J[k, k + 1] = -1.0 / h**2 + w / (2.0 * h)
            J[k, ni] = dp[k]
        J[ni, ip - 1] = 1.0
        dl = spsolve(J.tocsc(), -F)
        phi[1:-1] += dl[:ni]; w += dl[ni]
    return phi, w


def solve_sm_wall(mh, T0, Tn, Tc, T1, eta_phi_T, mode='inhom_SC', coupled_hydro=False, overdamped=False, N=241, init_state=None):
    """Solve SM light-Higgs wall EOM (fixed T=Tn or self-consistently coupled to hydrodynamics)."""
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
                hs = solve_sm_hydro_deflag(mh, T0, Tn, Tc, T1, vw)
                if abs(hs['T_w'] - T_w) < 1e-6:
                    T_w, ratio = hs['T_w'], hs['v_fl'] / vw; break
                T_w, ratio = hs['T_w'], hs['v_fl'] / vw
        return dict(vw=vw, w=w, T_w=T_w, eta_w=eta_w, ph=ph, ratio=ratio)

    if mode in ('hom_Re', 'hom_Abs'):
        for _ in range(5 if coupled_hydro else 1):
            _, l, m2, a3 = sm_params(mh, T_w)
            hb = (a3 + np.sqrt(a3**2 - 16.0 * l * m2)) / (4.0 * l)
            eta_w = 0.3 * (eta_phi_T / T_w) * hb**2
            for _ in range(35):
                Vpp = d2V_sm(ph, mh, T_w)
                Gh = (-T_w * np.sqrt(np.maximum(Vpp, 0.0)) / (4.0 * np.pi)) if mode == 'hom_Re' else (-T_w * np.sqrt(np.abs(Vpp)) / (4.0 * np.pi))
                phn, wn = solve_wall_BVP_sm(z, mh, T_w, 0.5 * d3V_sm(ph, mh, T_w) * Gh, ph, w)
                if abs(wn - w) / w0_g < 1e-9:
                    ph, w = phn, wn; break
                ph, w = 0.5 * ph + 0.5 * phn, 0.5 * w + 0.5 * wn
            vw = (w / np.sqrt(eta_w**2 + w**2)) / ratio
            if coupled_hydro:
                hs = solve_sm_hydro_deflag(mh, T0, Tn, Tc, T1, vw)
                if abs(hs['T_w'] - T_w) < 1e-6:
                    T_w, ratio = hs['T_w'], hs['v_fl'] / vw; break
                T_w, ratio = hs['T_w'], hs['v_fl'] / vw
        return dict(vw=vw, w=w, T_w=T_w, eta_w=eta_w, ph=ph, ratio=ratio)

    # Full self-consistent inhomogeneous EFT (with optional inline hydrodynamic update)
    if init_state is None:
        ph, w = solve_wall_BVP_sm(z, mh, T_w, np.zeros_like(z), ph, w)
        Om = np.zeros_like(z)
    else:
        Om = init_state['Om'].copy()
    w_lo = w0_g
    vw_nlo = np.nan
    for it in range(10):
        _, l, m2, a3 = sm_params(mh, T_w)
        hb = (a3 + np.sqrt(a3**2 - 16.0 * l * m2)) / (4.0 * l)
        eta_w = 0.3 * (eta_phi_T / T_w) * hb**2
        vf = 0.0 if overdamped else (w / np.sqrt(eta_w**2 + w**2))
        g = 1.0 if overdamped else (1.0 / np.sqrt(1.0 - vf**2))
        cs = CubicSpline(z, ph); pm = cs(zm); dp = cs(z, 1)
        Vpp = d2V_sm(ph, mh, T_w); Vppm = d2V_sm(pm, mh, T_w)
        c_sym = 0.0
        for _ in range(5):
            l0, psi = find_ground_state(z, Vpp + c_sym * ls + 0.25 * w**2)
            if abs(l0) < 1e-10 * aw0**2:
                break
            c_sym -= l0 / np.trapezoid(psi**2 * ls, z)
        M2 = Vpp + c_sym * ls; M2m = Vppm + c_sym * lm
        Ie = np.trapezoid(np.exp(-w * z) * psi**2, z)
        zp = (1.0 / g) * Ie * np.exp(w * z) * psi**2
        csM = CubicSpline(z, M2)
        G = T_w * compute_G_exact(
            z, M2, M2m, Vpp[0], Vpp[-1],
            lambda q: np.where((q >= z[0]) & (q <= z[-1]), csM(np.clip(q, z[0], z[-1]), 1), 0.0),
            eta_w, vf, aw0, zero_prof=zp, mu_IR=aw0,
            overdamped=overdamped, w0_od=w,
            k_max_factor=16.0, k_min_factor=0.015, n_k=32, n_nu_seg=18
        )
        Omn = 0.5 * d3V_sm(ph, mh, T_w) * G
        if it == 0 and init_state is None:
            wt = dp * np.exp(-w * z)
            w_nlo = w - np.trapezoid(wt * Omn, z) / np.trapezoid(dp * wt, z)
            vw_nlo = (w_nlo / np.sqrt(eta_w**2 + w_nlo**2)) / ratio
        Om = Omn if (it == 0 and init_state is None) else 0.35 * Om + 0.65 * Omn
        ph_n, w_n = solve_wall_BVP_sm(z, mh, T_w, Om, ph, w)
        vw_n = (w_n / np.sqrt(eta_w**2 + w_n**2)) / ratio
        T_prev = T_w
        if coupled_hydro:
            hs = solve_sm_hydro_deflag(mh, T0, Tn, Tc, T1, vw_n)
            T_w, ratio = hs['T_w'], hs['v_fl'] / vw_n
        dw_it = abs(w_n - w) / w_lo
        ph, w = ph_n, w_n
        if (it > 0 or init_state is not None) and dw_it < 1e-4 and abs(T_w - T_prev) < 1e-5:
            break
    vw_final = (w / np.sqrt(eta_w**2 + w**2)) / ratio
    return dict(vw=vw_final, vw_nlo=vw_nlo, w=w, T_w=T_w, eta_w=eta_w, ph=ph, Om=Om, ratio=ratio, iters=it + 1)


def run_suite_7():
    print("=" * 95)
    print("SUITE 7: Pillar 3 - WallGo SM with Light Higgs (2411.04970 Sec. 6.2 + 2512.16663 Sec. 4)")
    print("=" * 95)
    for mh in [34.0, 45.0, 55.0, 65.0]:
        T0, Tc, T1, Tn = find_sm_temps(mh, S3_target=140.0)
        _, lam_T, mT2, a3 = sm_params(mh, Tn)
        x_eff = lam_T * (Tn / a3)**(2.0 / 3.0)
        p_s, w_s, _ = sm_eos(mh, Tn, 'sym')
        p_b, w_b, _ = sm_eos(mh, Tn, 'brk')
        alpha_th = ((w_s - p_s) - (w_b - p_b) - (p_s - p_b) / 3.0) / (4.0 / 3.0 * w_s)
        vw_lte = brentq(lambda v: solve_sm_hydro_deflag(mh, T0, Tn, Tc, T1, v)['P_diss_req'], 0.05, 0.55, xtol=1e-5)
        print(f"  [mh={mh:.1f} GeV] T0={T0:.3f}, Tc={Tc:.3f}, Tn={Tn:.3f} GeV | x_eff={x_eff:.4f}, alpha_theta={alpha_th:.3e}, vw_LTE={vw_lte:.4f}")

        # Overdamped w_od is independent of eta_phi_T: solve once per mh!
        ro_base = solve_sm_wall(mh, T0, Tn, Tc, T1, 2.37, 'inhom_SC', False, overdamped=True)
        for tag, eta_phi_T in [("Weak+Asym (eta_phi*T=2.37)", 2.37), ("LL QCD+W  (eta_phi*T=3.22)", 3.22)]:
            rh = solve_sm_wall(mh, T0, Tn, Tc, T1, eta_phi_T, 'hard', False)
            rr = solve_sm_wall(mh, T0, Tn, Tc, T1, eta_phi_T, 'hom_Re', False)
            ra = solve_sm_wall(mh, T0, Tn, Tc, T1, eta_phi_T, 'hom_Abs', False)
            vw_od = ro_base['w'] / np.sqrt(rh['eta_w']**2 + ro_base['w']**2)
            ri = solve_sm_wall(mh, T0, Tn, Tc, T1, eta_phi_T, 'inhom_SC', False, overdamped=False)
            print(f"    Fixed Tn  | {tag}: Hard={rh['vw']:.5f}, HomRe={rr['vw']:.5f} ({100*(rr['vw']/rh['vw']-1):+.2f}%), "
                  f"HomAbs={ra['vw']:.5f}, InhOD={vw_od:.5f}, InhNLO={ri['vw_nlo']:.5f}, "
                  f"InhSC={ri['vw']:.5f} (vs HomRe={100*(ri['vw']/rr['vw']-1):+.2f}%, vs Hard={100*(ri['vw']/rh['vw']-1):+.2f}%)")
            assert abs(ri['vw'] / rr['vw'] - 1.0) < 0.015

            if eta_phi_T == 2.37:
                ch = solve_sm_wall(mh, T0, Tn, Tc, T1, eta_phi_T, 'hard', True)
                cr = solve_sm_wall(mh, T0, Tn, Tc, T1, eta_phi_T, 'hom_Re', True)
                ca = solve_sm_wall(mh, T0, Tn, Tc, T1, eta_phi_T, 'hom_Abs', True)
                # Warm-start coupled hydro SC from fixed-Tn SC solution
                hs0 = solve_sm_hydro_deflag(mh, T0, Tn, Tc, T1, ri['vw'])
                init_h = dict(ph=ri['ph'], w=ri['w'], Om=ri['Om'], T_w=hs0['T_w'], ratio=hs0['v_fl'] / ri['vw'])
                ci = solve_sm_wall(mh, T0, Tn, Tc, T1, eta_phi_T, 'inhom_SC', True, overdamped=False, init_state=init_h)
                print(f"    CouplHyd  | {tag}: Hard={ch['vw']:.5f}, HomRe={cr['vw']:.5f} ({100*(cr['vw']/ch['vw']-1):+.2f}%), "
                      f"HomAbs={ca['vw']:.5f}, InhSC={ci['vw']:.5f} (vs HomRe={100*(ci['vw']/cr['vw']-1):+.2f}%, "
                      f"vs Hard={100*(ci['vw']/ch['vw']-1):+.2f}%, Tw={ci['T_w']:.5f})")
                assert abs(ci['vw'] / cr['vw'] - 1.0) < 0.015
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
