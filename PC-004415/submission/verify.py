#!/usr/bin/env python3
"""Self-contained independent verification suite for PC-004415 (revised):
Location, Critical Structure, and Global Phase Diagram of the Hessian
Spectral-Edge Transition (Lambda = 0) Inside the Zero-Temperature KHGPS Glass Phase.

Requirements: Python 3 stdlib + numpy + scipy ONLY (no numba, no matplotlib, no network).
Single-threaded BLAS enforced; multiprocessing pool capped to <= 24 workers (<= 32 cap).
Target runtime: < 3 minutes (exits with code 0 iff all checks pass).

Suites:
  [Suite 1] Literature RS benchmarks (arXiv:2012.11558, arXiv:2611.27564), exact
            Table 2 J_c(0) column across alpha in (-1, alpha_0] with alpha -> -1^+
            limit J_c(0) -> kappa_min/2 = 0.05 (Reviewer Request 1), exact Table 2
            RS special points (J_sp, h_sp, q_sp) via singularity-free theta/x quadrature,
            and exact alpha > 1/2 corner slope discontinuity at (J_sp, h_sp).
  [Suite 2] Theorem 1 self-organized fractional pseudogap: exact theta_0'(0), all 9 rows
            of Table 1 (coarse & fine grids), and dense monotonicity/single-crossing scan
            of R(c, alpha) - c on (0, c_crit(alpha)) across all tested alpha
            (Reviewer Request 3).
  [Suite 3] PDE validation against exact Hopf-Cole solutions (single-well m > 0 and
            double-well m < 0), Crank-Nicolson Nyquist sawtooth diagnostic, and exact
            dimensional scale invariance.
  [Suite 4] Full-RSB glass-phase transition line: all 12 full-RSB rows of Table 2
            (K=36, Ny/2=160, Nm=32), two-sided continuum K-convergence bracket at
            alpha = 0, r = 10 (K=24..64), and all 16 finite-field points of Table 3
            (alpha = 0.60, 0.00, -0.60).
  [Suite 5] Global double-well phase diagram (J^2 chi > kappa_max) & Reviewer Request 2:
            exact 1D Pankov (2006) SK constants (alpha_SK, c_SK), exact narrow-width
            asymptotic quadrature of Eq. (13) at w/J = 1e-2..1e-5 across alpha in
            [-0.75, 4.0] confirming alpha-independent slope (4/3)*c0*chi_KH and O(1)
            harmonic-number shift H_{alpha+1}, pure-quartic universal constants
            (m = 0 vs kappa = 0), all Table 4 rows (J_{GD,1}, J_max), K-convergence
            audit of Lambda_edge at r = 1.5 (exposing the finite-K pseudogap-floor
            artifact vs positive exact-tail gapped DIAG-RSB), and independent finite-N
            L-BFGS ground-state + exact Hessian eigh check.
"""
from __future__ import annotations

import os
import sys
import time

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.linalg import eigh, eigh_tridiagonal, solve_banded
from scipy.optimize import brentq, minimize
from scipy.special import digamma, erf, gamma as gamma_fn


MAX_WORKERS = min(os.cpu_count() or 1, 24)


# ============================================================================
# CORE NUMERICAL PRIMITIVES
# ============================================================================

def bernoulli(z: np.ndarray) -> np.ndarray:
    z = np.asarray(z, dtype=float)
    out = np.empty_like(z)
    small = np.abs(z) < 1e-4
    zs = z[small]
    out[small] = 1.0 - 0.5 * zs + (zs * zs) / 12.0 - (zs ** 4) / 720.0
    bp = z > 60.0
    bn = z < -60.0
    out[bp] = 0.0
    out[bn] = -z[bn]
    mid = ~(small | bp | bn)
    zm = z[mid]
    out[mid] = zm / np.expm1(zm)
    return out


def solve_x_star(m: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Global minimizer x*(m, y) of V_eff(x) = x^4/24 + m x^2/2 - y x for m >= 0."""
    m_b, y_b = np.broadcast_arrays(np.asarray(m, dtype=float), np.asarray(y, dtype=float))
    out = np.empty_like(m_b, dtype=float)
    pos = m_b > 1e-30
    if np.any(pos):
        s2m = np.sqrt(2.0 * m_b[pos])
        out[pos] = 2.0 * s2m * np.sinh(np.arcsinh(3.0 * y_b[pos] / (s2m**3)) / 3.0)
    if np.any(~pos):
        out[~pos] = np.cbrt(6.0 * y_b[~pos])
    return out


def solve_x_star_dw(m: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Global minimizer x*(m, y) of V_eff(x) = x^4/24 + m x^2/2 - y x for arbitrary real m."""
    m_b, y_b = np.broadcast_arrays(np.asarray(m, dtype=float), np.asarray(y, dtype=float))
    out = np.empty_like(m_b, dtype=float)
    pos = m_b > 1e-30
    neg = m_b < -1e-30
    zero = ~(pos | neg)
    if np.any(pos):
        s2m = np.sqrt(2.0 * m_b[pos])
        out[pos] = 2.0 * s2m * np.sinh(np.arcsinh(3.0 * y_b[pos] / s2m**3) / 3.0)
    if np.any(zero):
        out[zero] = np.cbrt(6.0 * y_b[zero])
    if np.any(neg):
        mn = -m_b[neg]
        yn = y_b[neg]
        s2m = np.sqrt(2.0 * mn)
        xi = 3.0 * np.abs(yn) / s2m**3
        sgn = np.where(yn >= 0.0, 1.0, -1.0)
        res = np.empty_like(xi)
        dw = xi <= 1.0
        if np.any(dw):
            res[dw] = np.cos(np.arccos(xi[dw]) / 3.0)
        if np.any(~dw):
            res[~dw] = np.cosh(np.arccosh(xi[~dw]) / 3.0)
        out[neg] = 2.0 * sgn * s2m * res
    return out


_M_QUAD_CACHE: dict[tuple[float, float, int], tuple[np.ndarray, np.ndarray]] = {}


def make_m_quadrature(w: float, alpha: float, Nm: int):
    key = (round(w, 12), round(alpha, 12), Nm)
    if key not in _M_QUAD_CACHE:
        p = max(2.5, 4.0 / (alpha + 1.0))
        xg, wg = np.polynomial.legendre.leggauss(Nm)
        t = 0.5 * (xg + 1.0)
        wt = 0.5 * wg
        dk = w * t**p
        weights = (alpha + 1.0) * p * t**(p * (alpha + 1.0) - 1.0) * wt
        _M_QUAD_CACHE[key] = (dk, weights)
    return _M_QUAD_CACHE[key]


# ============================================================================
# PART 1: EXACT REPLICA-SYMMETRIC (RS) SOLVER (SINGULARITY-FREE THETA/X QUAD)
# ============================================================================

def find_rs_Jc_h0(alpha: float, kmin: float = 0.1, kmax: float = 1.0, Nm: int = 80):
    """Exact zero-field RS instability J_c(0): m_min + I_1(m_min)/I_2(m_min) = kmin, J_c = I_2^(-1/2)."""
    w = kmax - kmin
    p = max(3.0, 5.0 / (alpha + 1.0))
    xg, wg = np.polynomial.legendre.leggauss(Nm)
    t = 0.5 * (xg + 1.0); wt = 0.5 * wg
    dk = w * t**p
    wm = (alpha + 1.0) * p * t**(p * (alpha + 1.0) - 1.0) * wt

    def eval_m(mm):
        d = mm + dk
        return float(np.sum(wm / d)), float(np.sum(wm / (d * d)))

    if w > kmin and alpha >= w / (w - kmin) - 1e-12:
        return float(np.sqrt(kmin * alpha * w / (alpha + 1.0))), 0.0
    mm = brentq(lambda m: m + eval_m(m)[0] / eval_m(m)[1] - kmin, 1e-14, kmin, xtol=1e-14)
    _, i2 = eval_m(mm)
    return float(1.0 / np.sqrt(i2)), float(mm)


def exact_rs_eval_h_sig(alpha: float, h: float, sig: float, mmin: float = 0.0,
                        w: float = 0.9, Nm: int = 64, Nth: int = 92, calc_edge: bool = False):
    """Evaluate RS averages (q, chi, I2[, I2_edge]) as exact functions of (h, sig = J*sqrt(q)).
    Uses change of variables H = m*x + x^3/6:
      dH / (m + x^2/2)   = dx                           (non-singular for chi and q)
      dH / (m + x^2/2)^2 = sqrt(2/m) dtheta             (x = sqrt(2m) tan(theta), non-singular for I2)
      dH / (dk + x^2/2)^2 = sqrt(2/dk) (1 + (mmin/dk) cos^2(phi)) dphi (x = sqrt(2*dk) tan(phi) for I2_edge)
    """
    if mmin == 0.0 and alpha > -0.5:
        p = max(3.5, 4.5 / (alpha + 0.5))
    elif calc_edge and alpha > 0.5:
        p = max(3.5, 4.5 / (alpha - 0.5))
    else:
        p = max(3.0, 4.5 / (alpha + 1.0))
    xg, wg = np.polynomial.legendre.leggauss(Nm)
    t = 0.5 * (xg + 1.0); wt = 0.5 * wg
    dk = w * t**p
    m = mmin + dk
    wm = (alpha + 1.0) * p * t**(p * (alpha + 1.0) - 1.0) * wt

    s2m = np.sqrt(2.0 * m)[:, None]
    x_lo = solve_x_star(m, h - 9.0 * sig)
    x_hi = solve_x_star(m, h + 9.0 * sig)
    th_lo = np.arctan(x_lo / np.sqrt(2.0 * m))
    th_hi = np.arctan(x_hi / np.sqrt(2.0 * m))
    tg, wtg = np.polynomial.legendre.leggauss(Nth)

    th = 0.5 * (th_hi + th_lo)[:, None] + 0.5 * (th_hi - th_lo)[:, None] * tg[None, :]
    wth = 0.5 * (th_hi - th_lo)[:, None] * wtg[None, :]
    x = s2m * np.tan(th)
    H = m[:, None] * x + (x**3) / 6.0
    g = np.exp(-0.5 * ((H - h) / sig)**2) / (np.sqrt(2.0 * np.pi) * sig)
    I2_m = np.sqrt(2.0 / m) * np.sum(wth * g, axis=1)

    xg2 = 0.5 * (x_hi + x_lo)[:, None] + 0.5 * (x_hi - x_lo)[:, None] * tg[None, :]
    wxg2 = 0.5 * (x_hi - x_lo)[:, None] * wtg[None, :]
    H2 = m[:, None] * xg2 + (xg2**3) / 6.0
    g2 = np.exp(-0.5 * ((H2 - h) / sig)**2) / (np.sqrt(2.0 * np.pi) * sig)
    curv2 = m[:, None] + 0.5 * xg2 * xg2
    qn = float(np.sum(wm * np.sum(wxg2 * g2 * curv2 * xg2 * xg2, axis=1)))
    chi = float(np.sum(wm * np.sum(wxg2 * g2, axis=1)))
    I2 = float(np.sum(wm * I2_m))

    if not calc_edge:
        return qn, chi, I2

    s2dk = np.sqrt(2.0 * dk)[:, None]
    phi_lo = np.arctan(x_lo / np.sqrt(2.0 * dk))
    phi_hi = np.arctan(x_hi / np.sqrt(2.0 * dk))
    phi = 0.5 * (phi_hi + phi_lo)[:, None] + 0.5 * (phi_hi - phi_lo)[:, None] * tg[None, :]
    wphi = 0.5 * (phi_hi - phi_lo)[:, None] * wtg[None, :]
    xe = s2dk * np.tan(phi)
    He = m[:, None] * xe + (xe**3) / 6.0
    ge = np.exp(-0.5 * ((He - h) / sig)**2) / (np.sqrt(2.0 * np.pi) * sig)
    fac_e = 1.0 + (mmin / dk[:, None]) * (np.cos(phi)**2)
    I2e_m = np.sqrt(2.0 / dk) * np.sum(wphi * ge * fac_e, axis=1)
    I2e = float(np.sum(wm * I2e_m))
    return qn, chi, I2, I2e


def solve_rs_m0_exact(alpha: float, h: float, kmin: float = 0.1, w: float = 0.9,
                      Nm: int = 64, Nth: int = 92):
    """Solve RS m_min = 0 equations at given h via 1D brentq on log(sigma)."""
    def res_sig(ls):
        s = np.exp(ls)
        qn, chi, _ = exact_rs_eval_h_sig(alpha, h, s, 0.0, w, Nm, Nth)
        return s * s - kmin * qn / chi

    ls = brentq(res_sig, -22.0, 4.0, xtol=1e-12)
    s = np.exp(ls)
    qn, chi, I2 = exact_rs_eval_h_sig(alpha, h, s, 0.0, w, Nm, Nth)
    J = float(np.sqrt(kmin / chi))
    return J, qn, float(1.0 - J * J * I2)


def find_rs_special_point(alpha: float, kmin: float = 0.1, kmax: float = 1.0,
                          Nm: int = 64, Nth: int = 92):
    w = kmax - kmin
    lh = brentq(lambda lh: solve_rs_m0_exact(alpha, np.exp(lh), kmin, w, Nm, Nth)[2],
                -15.5, 2.0, xtol=1e-11)
    h_sp = float(np.exp(lh))
    J_sp, q_sp, lr = solve_rs_m0_exact(alpha, h_sp, kmin, w, Nm, Nth)
    return J_sp, h_sp, q_sp, lr


def find_rs_cont_at_h(alpha: float, h: float, kmin: float = 0.1, kmax: float = 1.0,
                      Nm: int = 56, Nth: int = 80):
    """RS continuous glass-transition line J_c(h) (lambda_R = 0, m_min > 0)."""
    w = kmax - kmin
    def eval_mm(mm):
        S_tgt = kmin - mm
        def res_sig(ls):
            s = np.exp(ls)
            qn, chi, _ = exact_rs_eval_h_sig(alpha, h, s, mm, w, Nm, Nth)
            return s * s - S_tgt * qn / chi
        ls = brentq(res_sig, -22.0, 4.0, xtol=1e-11)
        s = np.exp(ls)
        qn, chi, I2 = exact_rs_eval_h_sig(alpha, h, s, mm, w, Nm, Nth)
        J = float(np.sqrt(S_tgt / chi))
        return J, qn, float(1.0 - J * J * I2)
    mm = brentq(lambda m: eval_mm(m)[2], 1e-8, kmin - 1e-8, xtol=1e-11)
    J, q, _ = eval_mm(mm)
    return J, mm, q


def solve_rs_lam0_at_mmin(alpha: float, mmin: float, h_init: float,
                          kmin: float = 0.1, w: float = 0.9, Nm: int = 64, Nth: int = 92):
    """Solve RS Lambda = 0 line at small m_min > 0 (for alpha > 1/2 corner jump)."""
    S_tgt = kmin - mmin
    def eval_h(h):
        def res_sig(ls):
            s = np.exp(ls)
            qn, chi, _, _ = exact_rs_eval_h_sig(alpha, h, s, mmin, w, Nm, Nth, calc_edge=True)
            return s * s - S_tgt * qn / chi
        ls = brentq(res_sig, -22.0, 2.0, xtol=1e-12)
        s = np.exp(ls)
        qn, chi, _, I2e = exact_rs_eval_h_sig(alpha, h, s, mmin, w, Nm, Nth, calc_edge=True)
        J = float(np.sqrt(S_tgt / chi))
        return J, qn, float(1.0 - J * J * I2e)
    h_lo = h_init * 1.0000001
    h_hi = h_init * 1.15
    while eval_h(h_hi)[2] < 0.0:
        h_hi *= 2.0
    h_sol = brentq(lambda h: eval_h(h)[2], h_lo, h_hi, xtol=1e-14, rtol=1e-12)
    J_sol, q_sol, _ = eval_h(h_sol)
    return J_sol, h_sol, q_sol


# ============================================================================
# PART 2: EXACT 1D+1D SELF-SIMILAR PSEUDOGAP SOLVER & PANKOV 1D ODE
# ============================================================================

def _solve_tridiag_1d(sub, diag, sup, rhs):
    ab = np.zeros((3, len(diag)), dtype=float)
    ab[0, 1:] = sup[:-1]
    ab[1, :] = diag
    ab[2, :-1] = sub[1:]
    return solve_banded((1, 1), ab, rhs.copy(), overwrite_ab=True, overwrite_b=True, check_finite=False)


def _build_s_grid(Ns: int, S_max: float, a_s: float = 3.5):
    jf = np.arange(Ns + 1) / Ns
    sf = S_max * np.sinh(a_s * jf) / np.sinh(a_s) if a_s > 0.1 else S_max * jf
    sl, sr = sf[:-1], sf[1:]
    ds = sr - sl
    s = 0.5 * (sl + sr)
    dc = s[1:] - s[:-1]
    dL = np.empty(Ns); dR = np.empty(Ns)
    dL[0] = 2.0 * s[0]; dL[1:] = dc
    dR[:-1] = dc; dR[-1] = dc[-1]
    d_avg = 0.5 * (dL + dR)
    w_r = (sf[1:-1] - s[:-1]) / dc
    return sf, s, ds, dc, dL, dR, d_avg, w_r


def solve_mu0_1d(c: float, Ns: int = 360, S_max: float = 20.0, a_s: float = 3.5):
    sf, s, ds, dc, dL, dR, d_avg, w_r = _build_s_grid(Ns, S_max, a_s)
    M_asym = (np.cbrt(6.0 * s) + 12.0 * c * (6.0**(-1.0 / 3.0)) * s**(-1.0 / 3.0)
              - 8.0 * (6.0**(-5.0 / 3.0)) * s**(-5.0 / 3.0))
    M = np.minimum(solve_x_star(1.0, s), np.cbrt(6.0 * s))
    dt_p = 0.25
    for it in range(180):
        v = 0.5 * s + 2.0 * c * M
        cR = bernoulli(-v * dR) / (dR * d_avg)
        cL = bernoulli(v * dL) / (dL * d_avg)
        diag = 1.0 + dt_p * (cR + cL + 1.0 / 6.0)
        sub = -dt_p * cL; sup = -dt_p * cR; rhs = M.copy()
        diag[0] = 1.0 + dt_p * (cR[0] + 2.0 * cL[0] + 1.0 / 6.0)
        sub[0] = 0.0
        diag[-1] = 1.0; sub[-1] = 0.0; sup[-1] = 0.0; rhs[-1] = M_asym[-1]
        M_new = _solve_tridiag_1d(sub, diag, sup, rhs)
        diff = np.max(np.abs(M_new - M))
        M = M_new
        if diff < 1e-13:
            break
        if it > 20 and dt_p < 5.0:
            dt_p *= 1.15

    dMR = np.empty(Ns); dML = np.empty(Ns)
    dMR[:-1] = M[1:] - M[:-1]; dMR[-1] = M_asym[-1] - M[-2]
    dML[0] = 2.0 * M[0]; dML[1:] = M[1:] - M[:-1]
    Mp = (dL * dMR / dR + dR * dML / dL) / (dL + dR)
    Mpp = (2.0 / (dL + dR)) * (dMR / dR - dML / dL)

    intM = np.zeros(Ns); intM[0] = 0.5 * s[0] * M[0]
    intM[1:] = intM[0] + np.cumsum(0.5 * dc * (M[:-1] + M[1:]))
    logw = -0.25 * s**2 - 2.0 * c * intM
    logw_f = (1.0 - w_r) * logw[:-1] + w_r * logw[1:]
    off = -np.exp(logw_f - 0.5 * (logw[:-1] + logw[1:])) / (dc * np.sqrt(ds[:-1] * ds[1:]))
    diag_H = 2.0 * c * Mp.copy()
    diag_H[:-1] += np.exp(logw_f - logw[:-1]) / (dc * ds[:-1])
    diag_H[1:] += np.exp(logw_f - logw[1:]) / (dc * ds[1:])
    evals, _ = eigh_tridiagonal(diag_H, off, select="i", select_range=(0, 0))
    theta0 = float(2.0 * evals[0])

    r = np.zeros(Ns); r[-1] = theta0 / s[-1]
    for i in range(Ns - 2, -1, -1):
        h = dc[i]
        a1 = 0.5 * s[i + 1] + 2.0 * c * M[i + 1]; b1 = 0.5 * theta0 - 2.0 * c * Mp[i + 1]
        F1 = a1 * r[i + 1] - r[i + 1]**2 - b1
        a0 = 0.5 * s[i] + 2.0 * c * M[i]; b0 = 0.5 * theta0 - 2.0 * c * Mp[i]
        qa = 0.5 * h; qb = -(1.0 + 0.5 * h * a0)
        qc = r[i + 1] - 0.5 * h * F1 + 0.5 * h * b0
        r[i] = (-qb - np.sqrt(max(qb * qb - 4.0 * qa * qc, 0.0))) / (2.0 * qa)

    logPhi = np.zeros(Ns); logPhi[0] = 0.5 * s[0] * r[0]
    logPhi[1:] = logPhi[0] + np.cumsum(0.5 * dc * (r[:-1] + r[1:]))
    logPhi -= logPhi[-1] - theta0 * np.log(s[-1])
    Phi = np.exp(logPhi)

    A2_inf = float(np.sum(ds * Phi * Mpp**2)) + 64.0 * (6.0**(-10.0 / 3.0)) * S_max**(theta0 - 7.0 / 3.0) / (7.0 / 3.0 - theta0)
    A3_inf = float(np.sum(ds * Phi * Mp**3)) + (2.0 / 9.0) * S_max**(theta0 - 1.0) / max(1.0 - theta0, 1e-6)
    return {
        "c": c, "theta0": theta0, "R0": A2_inf / (2.0 * A3_inf),
        "A2_inf": A2_inf, "A3_inf": A3_inf,
        "sf": sf, "s": s, "ds": ds, "dc": dc, "dL": dL, "dR": dR, "d_avg": d_avg, "w_r": w_r,
        "Phi0": Phi,
    }


def eval_R_2d(c: float, alphas: np.ndarray, Ns: int = 240, S_max: float = 18.0,
              Ku: int = 120, u_max: float = 3.8):
    mu0 = solve_mu0_1d(c, Ns=Ns, S_max=S_max)
    theta0 = mu0["theta0"]
    s, ds, dc, dL, dR, d_avg, w_r = mu0["s"], mu0["ds"], mu0["dc"], mu0["dL"], mu0["dR"], mu0["d_avg"], mu0["w_r"]
    Phi0 = mu0["Phi0"]
    j = np.arange(Ku + 1) / Ku
    u = u_max * (0.35 * j + 0.65 * j**1.6)
    eu = np.exp(u)
    t = (eu - 1.0)**3
    sigma = np.log1p(t)
    gx = np.array([-0.8611363116, -0.3399810436, 0.3399810436, 0.8611363116])
    gw = np.array([0.3478548451, 0.6521451549, 0.6521451549, 0.3478548451])

    M_all = np.empty((Ku + 1, Ns), dtype=float)
    M_all[0] = solve_x_star(1.0, s)
    M_cur = M_all[0].copy()
    drift_facs = np.empty(Ku)
    for k in range(Ku):
        dsig = sigma[k + 1] - sigma[k]
        wk, wk1 = eu[k] - 1.0, eu[k + 1] - 1.0
        wq = 0.5 * (wk + wk1) + 0.5 * (wk1 - wk) * gx
        int_drift = 3.0 * 0.5 * (wk1 - wk) * float(np.sum(gw * (1.0 + wq**3)**(-1.0 / 3.0)))
        drift_fac = int_drift / max(dsig, 1e-30)
        drift_facs[k] = drift_fac
        M1 = M_cur.copy()
        for _ in range(2):
            v = 0.5 * s + 2.0 * c * drift_fac * M1
            cR = bernoulli(-v * dR) / (dR * d_avg)
            cL = bernoulli(v * dL) / (dL * d_avg)
            diag = 1.0 + dsig * (cR + cL + 1.0 / 6.0)
            sub = -dsig * cL; sup = -dsig * cR; rhs = M_cur.copy()
            diag[0] = 1.0 + dsig * (cR[0] + 2.0 * cL[0] + 1.0 / 6.0)
            sub[0] = 0.0
            diag[-1] = 1.0; sub[-1] = 0.0; sup[-1] = 0.0
            rhs[-1] = solve_x_star(1.0, s[-1] * np.sqrt(1.0 + t[k + 1])) / ((1.0 + t[k + 1])**(1.0 / 6.0))
            M1 = _solve_tridiag_1d(sub, diag, sup, rhs)
        M_cur = M1
        M_all[k + 1] = M_cur

    P_all = np.empty((Ku + 1, Ns), dtype=float)
    P_all[Ku] = Phi0.copy()
    p_cur = Phi0 * ds
    sf_int = mu0["sf"][1:-1]
    for k in range(Ku - 1, -1, -1):
        dsig = sigma[k + 1] - sigma[k]
        M_mid = 0.5 * (M_all[k] + M_all[k + 1])
        Mf = (1.0 - w_r) * M_mid[:-1] + w_r * M_mid[1:]
        vf = 0.5 * sf_int + 2.0 * c * drift_facs[k] * Mf
        pe = vf * dc
        fp = bernoulli(pe) / (dc * ds[1:])
        fm = bernoulli(-pe) / (dc * ds[:-1])
        n_sub = max(1, int(np.ceil(dsig * (1.0 + theta0) / 0.3)))
        h_s = dsig / n_sub
        growth = np.exp(0.5 * (1.0 + theta0) * h_s)
        diag = np.ones(Ns); sub = np.zeros(Ns); sup = np.zeros(Ns)
        diag[0] = 1.0 + h_s * fm[0]; sup[0] = -h_s * fp[0]
        diag[1:-1] = 1.0 + h_s * (fm[1:] + fp[:-1])
        sub[1:-1] = -h_s * fm[:-1]; sup[1:-1] = -h_s * fp[1:]
        diag[-1] = 1.0; sub[-1] = 0.0; sup[-1] = 0.0
        for _ in range(n_sub):
            rhs = p_cur * growth
            rhs[-1] = Phi0[-1] * ds[-1]
            p_cur = _solve_tridiag_1d(sub, diag, sup, rhs)
        P_all[k] = p_cur / ds

    A2 = np.empty(Ku + 1); A3 = np.empty(Ku + 1)
    for k in range(Ku + 1):
        Mk, Pk = M_all[k], P_all[k]
        dMR = np.empty(Ns); dML = np.empty(Ns)
        dMR[:-1] = Mk[1:] - Mk[:-1]; dMR[-1] = dMR[-2]
        dML[0] = 2.0 * Mk[0]; dML[1:] = Mk[1:] - Mk[:-1]
        Mp = (dL * dMR / dR + dR * dML / dL) / (dL + dR)
        Mpp = (2.0 / (dL + dR)) * (dMR / dR - dML / dL)
        A2[k] = float(np.sum(ds * Pk * Mpp**2)) + 64.0 * (6.0**(-10.0 / 3.0)) * S_max**(theta0 - 7.0 / 3.0) / (7.0 / 3.0 - theta0)
        A3[k] = float(np.sum(ds * Pk * Mp**3)) + (2.0 / 9.0) * S_max**(theta0 - 1.0) / max(1.0 - theta0, 1e-6)

    w_grid = eu - 1.0
    w_max = w_grid[-1]
    w0, w1 = w_grid[:-1], w_grid[1:]
    dw = w1 - w0
    R_out = np.full(len(alphas), np.nan)
    for ia, alpha in enumerate(alphas):
        p_den = 0.5 * (1.0 - 2.0 * alpha - 3.0 * theta0)
        p_num = 0.5 * (5.0 - 2.0 * alpha - 3.0 * theta0)
        if p_den <= 1e-6:
            R_out[ia] = 0.0
            continue
        g_num = (1.0 + w_grid**3)**((3.0 * theta0 - 7.0) / 6.0) * A2
        g_den = (1.0 + w_grid**3)**((3.0 * theta0 - 3.0) / 6.0) * A3
        def pow_int(g, p):
            I0 = (w1**p - w0**p) / p
            I1 = (w1**(p + 1.0) - w0**(p + 1.0)) / (p + 1.0)
            return float(np.sum(((g[:-1] * w1 - g[1:] * w0) * I0 + (g[1:] - g[:-1]) * I1) / dw))
        num_t = 3.0 * (pow_int(g_num, p_num) + mu0["A2_inf"] * w_max**(-(alpha + 1.0)) / (alpha + 1.0))
        den_t = 6.0 * (pow_int(g_den, p_den) + mu0["A3_inf"] * w_max**(-(alpha + 1.0)) / (alpha + 1.0))
        R_out[ia] = num_t / den_t
    return R_out, theta0, mu0["R0"]


def solve_pankov_1d(c: float, Ns: int = 600, S_max: float = 40.0, a_s: float = 4.0):
    """Exact 1D Pankov (2006) Ising SK boundary-layer ODE: F'' + (z/2 + 2 c F) F' = 0."""
    sf, s, ds, dc, dL, dR, d_avg, w_r = _build_s_grid(Ns, S_max, a_s)
    F = np.tanh(s)
    dt_p = 0.25
    for it in range(250):
        v = 0.5 * s + 2.0 * c * F
        cR = bernoulli(-v * dR) / (dR * d_avg)
        cL = bernoulli(v * dL) / (dL * d_avg)
        diag = 1.0 + dt_p * (cR + cL)
        sub = -dt_p * cL; sup = -dt_p * cR; rhs = F.copy()
        diag[0] = 1.0 + dt_p * (cR[0] + 2.0 * cL[0]); sub[0] = 0.0
        diag[-1] = 1.0; sub[-1] = 0.0; sup[-1] = 0.0; rhs[-1] = 1.0
        F_new = _solve_tridiag_1d(sub, diag, sup, rhs)
        diff = np.max(np.abs(F_new - F)); F = F_new
        if diff < 1e-13:
            break
        if it > 20 and dt_p < 5.0:
            dt_p *= 1.15
    dFR = np.empty(Ns); dFL = np.empty(Ns)
    dFR[:-1] = F[1:] - F[:-1]; dFR[-1] = 1.0 - F[-2]
    dFL[0] = 2.0 * F[0]; dFL[1:] = F[1:] - F[:-1]
    Fp = (dL * dFR / dR + dR * dFL / dL) / (dL + dR)
    Fpp = (2.0 / (dL + dR)) * (dFR / dR - dFL / dL)

    intF = np.zeros(Ns); intF[0] = 0.5 * s[0] * F[0]
    intF[1:] = intF[0] + np.cumsum(0.5 * dc * (F[:-1] + F[1:]))
    logw = -0.25 * s**2 - 2.0 * c * intF
    logw_f = (1.0 - w_r) * logw[:-1] + w_r * logw[1:]
    off = -np.exp(logw_f - 0.5 * (logw[:-1] + logw[1:])) / (dc * np.sqrt(ds[:-1] * ds[1:]))
    diag_H = 2.0 * c * Fp.copy()
    diag_H[:-1] += np.exp(logw_f - logw[:-1]) / (dc * ds[:-1])
    diag_H[1:] += np.exp(logw_f - logw[1:]) / (dc * ds[1:])
    evals, _ = eigh_tridiagonal(diag_H, off, select="i", select_range=(0, 0))
    theta = float(2.0 * evals[0])

    r = np.zeros(Ns); r[-1] = theta / (s[-1] + 4.0 * c)
    for i in range(Ns - 2, -1, -1):
        h = dc[i]
        a1 = 0.5 * s[i + 1] + 2.0 * c * F[i + 1]; b1 = 0.5 * theta - 2.0 * c * Fp[i + 1]
        F1 = a1 * r[i + 1] - r[i + 1]**2 - b1
        a0 = 0.5 * s[i] + 2.0 * c * F[i]; b0 = 0.5 * theta - 2.0 * c * Fp[i]
        qa = 0.5 * h; qb = -(1.0 + 0.5 * h * a0)
        qc = r[i + 1] - 0.5 * h * F1 + 0.5 * h * b0
        r[i] = (-qb - np.sqrt(max(qb * qb - 4.0 * qa * qc, 0.0))) / (2.0 * qa)
    logPhi = np.zeros(Ns); logPhi[0] = 0.5 * s[0] * r[0]
    logPhi[1:] = logPhi[0] + np.cumsum(0.5 * dc * (r[:-1] + r[1:]))
    logPhi -= logPhi[-1] - np.log(s[-1] + 4.0 * c)
    Phi = np.exp(logPhi)
    I2_full = 2.0 * float(np.sum(ds * Phi * Fp**2))
    A2 = float(np.sum(ds * Phi * Fpp**2))
    A3 = float(np.sum(ds * Phi * Fp**3))
    return {"c": c, "theta": theta, "R_sk": A2 / (2.0 * A3), "alpha_SK": 1.0 / I2_full}


# ============================================================================
# PART 3: VECTORIZED CONTINUUM T=0 FULL-RSB PDE ENGINE (m >= 0 & DOUBLE WELLS)
# ============================================================================

class VectorizedFullRSB:
    """Block-banded L-stable SDIRK2 + exact power-law tail full-RSB PDE solver (m_min >= 0)."""

    def __init__(self, w: float, alpha: float, h: float, Nm: int, Ny_half: int,
                 L_half: float, a_sinh: float = 5.5):
        self.w = w; self.alpha = alpha; self.h = h; self.Nm = Nm
        self.h0_sym = (h == 0.0)
        if w > 1e-14:
            self.dk, self.wm = make_m_quadrature(w, alpha, Nm)
        else:
            self.Nm = 1
            self.dk = np.array([0.0])
            self.wm = np.array([1.0])

        jf = np.arange(Ny_half + 1) / Ny_half
        yf_pos = L_half * np.sinh(a_sinh * jf) / np.sinh(a_sinh) if a_sinh > 0.1 else L_half * jf
        if self.h0_sym:
            self.yf = yf_pos
            self.Ny = Ny_half
        else:
            self.yf = np.concatenate((-yf_pos[:0:-1], yf_pos))
            self.Ny = 2 * Ny_half
        self.yl = self.yf[:-1]; self.yr = self.yf[1:]
        self.dy = self.yr - self.yl
        self.y = 0.5 * (self.yl + self.yr)
        self.dc = self.y[1:] - self.y[:-1]
        self.dL = np.empty(self.Ny); self.dR = np.empty(self.Ny)
        self.dL[0] = 2.0 * self.y[0] if self.h0_sym else self.dc[0]
        self.dL[1:] = self.dc
        self.dR[:-1] = self.dc; self.dR[-1] = self.dc[-1]
        self.d_avg = 0.5 * (self.dL + self.dR)
        self.w_r = (self.yf[1:-1] - self.y[:-1]) / self.dc
        self.Ntot = self.Nm * self.Ny
        self.a_rk = 1.0 - 1.0 / np.sqrt(2.0)

    def _solve_block(self, sub, diag, sup, rhs):
        ab = np.zeros((3, self.Ntot), dtype=float)
        sup_f = sup.copy(); sup_f[:, -1] = 0.0
        ab[0, 1:] = sup_f.ravel()[:-1]
        ab[1, :] = diag.ravel()
        sub_f = sub.copy(); sub_f[:, 0] = 0.0
        ab[2, :-1] = sub_f.ravel()[1:]
        sol = solve_banded((1, 1), ab, rhs.ravel().copy(), overwrite_ab=True, overwrite_b=True, check_finite=False)
        return sol.reshape(self.Nm, self.Ny)

    def _burgers_ie(self, M0, dt_s, g, rhs_in=None):
        if rhs_in is None:
            rhs_in = M0
        M1 = M0.copy()
        dR = self.dR[None, :]; dL = self.dL[None, :]; d_avg = self.d_avg[None, :]
        for _ in range(2):
            v = 2.0 * g * M1
            cR = bernoulli(-v * dR) / (dR * d_avg)
            cL = bernoulli(v * dL) / (dL * d_avg)
            diag = 1.0 + dt_s * (cR + cL)
            sub = -dt_s * cL; sup = -dt_s * cR
            rhs = rhs_in.copy()
            if self.h0_sym:
                diag[:, 0] = 1.0 + dt_s * (cR[:, 0] + 2.0 * cL[:, 0])
                sub[:, 0] = 0.0
            else:
                diag[:, 0] = 1.0; sup[:, 0] = -1.0; sub[:, 0] = 0.0
                rhs[:, 0] = M0[:, 0] - M0[:, 1]
            diag[:, -1] = 1.0; sub[:, -1] = -1.0; sup[:, -1] = 0.0
            rhs[:, -1] = M0[:, -1] - M0[:, -2]
            M1 = self._solve_block(sub, diag, sup, rhs)
        return M1

    def _burgers_sdirk2(self, M0, dt_s, g):
        h1 = self.a_rk * dt_s
        M1 = self._burgers_ie(M0, h1, g, M0)
        rhs_mid = ((1.0 - self.a_rk) / self.a_rk) * M1 + ((2.0 * self.a_rk - 1.0) / self.a_rk) * M0
        return self._burgers_ie(M1, h1, g, rhs_mid)

    def _fp_ie(self, P0, dt_s, g, M_eval):
        w_r = self.w_r[None, :]; dc = self.dc[None, :]; dy = self.dy[None, :]
        Mf = (1.0 - w_r) * M_eval[:, :-1] + w_r * M_eval[:, 1:]
        pe = 2.0 * g * Mf * dc
        fp = bernoulli(pe) / (dc * dy[:, 1:])
        fm = bernoulli(-pe) / (dc * dy[:, :-1])
        diag = np.ones((self.Nm, self.Ny))
        sub = np.zeros((self.Nm, self.Ny))
        sup = np.zeros((self.Nm, self.Ny))
        diag[:, 0] = 1.0 + dt_s * fm[:, 0]; sup[:, 0] = -dt_s * fp[:, 0]
        diag[:, 1:-1] = 1.0 + dt_s * (fm[:, 1:] + fp[:, :-1])
        sub[:, 1:-1] = -dt_s * fm[:, :-1]; sup[:, 1:-1] = -dt_s * fp[:, 1:]
        diag[:, -1] = 1.0 + dt_s * fp[:, -1]; sub[:, -1] = -dt_s * fm[:, -1]
        return self._solve_block(sub, diag, sup, P0)

    def _fp_sdirk2(self, P0, dt_s, g, Ma, Mb):
        h1 = self.a_rk * dt_s
        M1 = (1.0 - self.a_rk) * Ma + self.a_rk * Mb
        P1 = self._fp_ie(P0, h1, g, M1)
        rhs2 = ((1.0 - self.a_rk) / self.a_rk) * P1 + ((2.0 * self.a_rk - 1.0) / self.a_rk) * P0
        return self._fp_ie(rhs2, h1, g, Mb)

    def run_pass(self, J: float, mmin: float, q: np.ndarray, gm: np.ndarray,
                 rannacher_steps: int = 8, exact_tail: bool = True, p_tail: float = 2.0 / 3.0):
        K = len(gm)
        m = mmin + self.dk
        m_col = m[:, None]
        s2m = np.sqrt(2.0 * np.maximum(m_col, 1e-30))
        xl = solve_x_star(m_col, self.yl[None, :])
        xr = solve_x_star(m_col, self.yr[None, :])
        dy_row = self.dy[None, :]
        avg_x2_K = ((m_col / 3.0) * (xr**3 - xl**3) + 0.1 * (xr**5 - xl**5)) / dy_row
        avg_mp_K = (xr - xl) / dy_row
        avg_i2_K = (2.0 / s2m) * (np.arctan(xr / s2m) - np.arctan(xl / s2m)) / dy_row

        M_all = np.empty((K + 1, self.Nm, self.Ny), dtype=float)
        M_all[K] = solve_x_star(m_col, self.y[None, :])
        M_sub = u_sub = t_sub = g_sub = None
        for l in range(K, 0, -1):
            dt_tot = 0.5 * J * J * max(q[l] - q[l - 1], 0.0)
            if dt_tot < 1e-30:
                M_all[l - 1] = M_all[l]
                continue
            g = gm[l - 1]
            if l == K:
                M_cur = M_all[l].copy()
                if exact_tail and mmin <= 1e-14 and self.w > 1e-14:
                    u_sub = (np.arange(rannacher_steps + 1) / rannacher_steps)**3.0
                    t_sub = dt_tot * u_sub
                    g_sub = np.empty(rannacher_steps)
                    M_sub = np.empty((rannacher_steps + 1, self.Nm, self.Ny), dtype=float)
                    M_sub[0] = M_cur
                    pt = min(max(p_tail, 0.05), 0.85)
                    for j in range(rannacher_steps):
                        dt_j = t_sub[j + 1] - t_sub[j]
                        avg_pow = (u_sub[j + 1]**(1.0 - pt) - u_sub[j]**(1.0 - pt)) / (
                            (1.0 - pt) * (u_sub[j + 1] - u_sub[j])
                        )
                        g_sub[j] = g * avg_pow
                        M_cur = self._burgers_ie(M_cur, dt_j, g_sub[j])
                        M_sub[j + 1] = M_cur
                else:
                    tsub = dt_tot * (np.arange(rannacher_steps + 1) / rannacher_steps)**2
                    for j in range(rannacher_steps):
                        M_cur = self._burgers_ie(M_cur, tsub[j + 1] - tsub[j], g)
                M_all[l - 1] = M_cur
            elif l >= K - 2:
                M_cur = M_all[l].copy()
                for _ in range(3):
                    M_cur = self._burgers_ie(M_cur, dt_tot / 3.0, g)
                M_all[l - 1] = M_cur
            else:
                M_all[l - 1] = self._burgers_sdirk2(M_all[l], dt_tot, g)

        exact_h0 = self.h0_sym and q[0] < 1e-18
        B_l = np.zeros(K + 1); lamR_l = np.zeros(K + 1); gam_sd = np.zeros(K + 1)
        wm = self.wm
        if exact_h0:
            v1 = J * J * q[1]; g0 = gm[0]; M1 = M_all[1]
            phi1 = np.zeros_like(M1)
            phi1[:, 0] = 0.5 * self.y[0] * M1[:, 0]
            phi1[:, 1:] = phi1[:, :1] + np.cumsum(0.5 * self.dc[None, :] * (M1[:, :-1] + M1[:, 1:]), axis=1)
            ex = -0.5 * (self.y[None, :]**2) / v1 + g0 * phi1 + np.log(dy_row)
            ex -= np.max(ex, axis=1, keepdims=True)
            P_cur = np.exp(ex); P_cur /= np.sum(P_cur, axis=1, keepdims=True)
            ey2 = np.sum(P_cur * (self.y[None, :]**2), axis=1)
            m0p = (ey2 / v1 - 1.0) / (g0 * v1)
            lamR_l[0] = 1.0 - J * J * float(np.sum(wm * m0p * m0p))
            l_start = 1
        else:
            sig0 = J * np.sqrt(max(q[0], 1e-30))
            p0 = 0.5 * (erf((self.yr - self.h) / (np.sqrt(2.0) * sig0)) - erf((self.yl - self.h) / (np.sqrt(2.0) * sig0)))
            p0 = np.maximum(p0, 0.0); p0 /= np.sum(p0)
            P_cur = np.broadcast_to(p0[None, :], (self.Nm, self.Ny)).copy()
            l_start = 0

        dL = self.dL[None, :]; dR = self.dR[None, :]
        chi = 0.0
        for l in range(l_start, K + 1):
            Ml = M_all[l]
            if l == K:
                B_l[K] = float(np.sum(wm * np.sum(P_cur * avg_x2_K, axis=1)))
                chi = float(np.sum(wm * np.sum(P_cur * avg_mp_K, axis=1)))
                if self.w > 1e-14:
                    i2 = float(np.sum(wm * np.sum(P_cur * avg_i2_K, axis=1)))
                    lamR_l[K] = 1.0 - J * J * i2
            else:
                B_l[l] = float(np.sum(wm * np.sum(P_cur * Ml * Ml, axis=1)))
                dM_R = np.empty_like(Ml); dM_L = np.empty_like(Ml)
                dM_R[:, :-1] = Ml[:, 1:] - Ml[:, :-1]; dM_R[:, -1] = dM_R[:, -2]
                dM_L[:, 0] = 2.0 * Ml[:, 0] if self.h0_sym else dM_R[:, 0]
                dM_L[:, 1:] = Ml[:, 1:] - Ml[:, :-1]
                m1 = (dL * dM_R / dR + dR * dM_L / dL) / (dL + dR)
                m2 = (2.0 / (dL + dR)) * (dM_R / dR - dM_L / dL)
                if not self.h0_sym:
                    m2[:, 0] = 0.0; m2[:, -1] = 0.0
                i2 = float(np.sum(wm * np.sum(P_cur * m1 * m1, axis=1)))
                i3 = float(np.sum(wm * np.sum(P_cur * m1 * m1 * m1, axis=1)))
                m22 = float(np.sum(wm * np.sum(P_cur * m2 * m2, axis=1)))
                lamR_l[l] = 1.0 - J * J * i2
                gam_sd[l] = m22 / (2.0 * max(i3, 1e-30))
            if l < K:
                dt_tot = 0.5 * J * J * max(q[l + 1] - q[l], 0.0)
                if dt_tot >= 1e-30:
                    if l == K - 1 and M_sub is not None:
                        for j in range(rannacher_steps - 1, -1, -1):
                            P_cur = self._fp_ie(P_cur, t_sub[j + 1] - t_sub[j], g_sub[j], 0.5 * (M_sub[j + 1] + M_sub[j]))
                    else:
                        g = gm[l]
                        if l >= K - 3:
                            for j in range(4):
                                frac = (j + 0.5) / 4.0
                                P_cur = self._fp_ie(P_cur, dt_tot / 4.0, g, (1.0 - frac) * M_all[l] + frac * M_all[l + 1])
                        else:
                            P_cur = self._fp_sdirk2(P_cur, dt_tot, g, M_all[l], M_all[l + 1])
        return {"chi": chi, "B_l": B_l, "lamR_l": lamR_l, "gam_sd": gam_sd,
                "max_Bq": float(np.max(np.abs(B_l - q))), "P_K": P_cur}


def solve_transition_point(kmin: float, kmax: float, alpha: float, h: float,
                           J_init: float, q0_init: float, qEA_init: float,
                           K: int = 24, Ny_half: int = 120, Nm: int = 28,
                           a_sinh: float = 5.5, p_q: float = 2.5, max_it: int = 130,
                           exact_tail: bool = True):
    w = kmax - kmin
    s = 1.0 - (1.0 - np.arange(K + 1) / K)**p_q
    J = J_init
    q0 = 0.0 if h == 0.0 else q0_init
    qEA = max(qEA_init, q0 * 1.002 + 1e-12)
    p_tail = 2.0 / 3.0 if alpha <= 0.5 else max(0.15, (5.0 - 2.0 * alpha) / 6.0)
    t_mid = 0.5 * J * J * max(qEA - q0, 1e-10) * (1.0 - 0.5 * (s[:-1] + s[1:]))
    gm = 0.03 * t_mid**(-p_tail)
    gm[K - 1] = 0.03 * (0.5 * J * J * max(qEA - q0, 1e-10) * (1.0 - s[K - 1]))**(-p_tail)

    def run_stage(L_half: float, nit: int):
        nonlocal J, q0, qEA, gm, p_tail
        solver = VectorizedFullRSB(w, alpha, h, Nm, Ny_half, L_half, a_sinh=a_sinh)
        for it in range(nit):
            if h == 0.0:
                q0 = 0.0
            q = q0 + (qEA - q0) * s
            out = solver.run_pass(J, 0.0, q, gm, exact_tail=exact_tail, p_tail=p_tail)
            dq0 = (out["B_l"][0] - q0) if h > 0.0 else 0.0
            dqEA = out["B_l"][K] - qEA
            if h > 0.0:
                lr = float(np.clip(out["lamR_l"][K // 2], -0.25, 0.25))
                q0 = float(np.clip(max(1e-16, q0 + 0.45 * dq0) * np.exp(0.12 * lr), 1e-16, qEA * 0.999))
            qEA = max(q0 * 1.001 + 1e-15, qEA + 0.45 * dqEA)
            gsd = out["gam_sd"]
            gnew = np.zeros(K)
            for l in range(1, K - 1):
                gnew[l] = np.sqrt(max(1e-8, gsd[l]) * max(1e-8, gsd[l + 1]))
            if h > 0.0 and gsd[0] > 1e-8 and gsd[1] > 1e-8:
                gnew[0] = np.sqrt(gsd[0] * gsd[1])
            else:
                gnew[0] = max(1e-8, gsd[1]) * np.sqrt(float(np.clip(gsd[1] / max(gsd[2], 1e-8), 0.2, 1.5)))
            p_est = np.log(max(gsd[K - 1], 1e-8) / max(gsd[K - 2], 1e-8)) / np.log((1.0 - s[K - 2]) / (1.0 - s[K - 1]))
            p_cl = float(np.clip(p_est, 0.15, 0.85))
            if exact_tail:
                gnew[K - 1] = max(1e-8, gsd[K - 1])
            else:
                gnew[K - 1] = max(1e-8, gsd[K - 1]) * ((1.0 - s[K - 1]) / (1.0 - 0.5 * (s[K - 1] + 1.0)))**p_cl
            p_tail = 0.7 * p_tail + 0.3 * p_cl
            for l in range(1, K):
                if gnew[l] < gnew[l - 1]:
                    gnew[l] = gnew[l - 1]
            err_g = float(np.max(np.abs(gnew - gm) / np.maximum(gm, 1e-8)))
            dlog = np.clip(np.log(np.maximum(gnew, 1e-8) / np.maximum(gm, 1e-8)), -1.5, 1.5)
            gm = np.minimum(gm * np.exp(0.42 * dlog), 1e10)
            S = J * J * out["chi"]
            if it >= 3:
                J *= (kmin / S)**0.35
            if (abs(dqEA) < 1e-8 * max(qEA, 1e-9) and abs(dq0) < 1e-8 * max(qEA, 1e-9)
                    and abs(out["lamR_l"][K // 2]) < 5e-4 and err_g < 4e-4 and abs(S - kmin) / kmin < 2e-6 and it > 15):
                break
        q = q0 + (qEA - q0) * s
        out = solver.run_pass(J, 0.0, q, gm, exact_tail=exact_tail, p_tail=p_tail)
        out["J"] = J; out["q0"] = q0; out["qEA"] = qEA; out["q"] = q; out["gm"] = gm
        return out

    run_stage(max(h + 7.5 * J * np.sqrt(max(qEA, 1e-12)), 1e-6), 16)
    return run_stage(max(h + 7.5 * J * np.sqrt(max(qEA, 1e-12)), 1e-6), max_it)


# Double-well half-line (h = 0) full-RSB solver for J^2 chi > kmax & pure-quartic DW SK
def _cell_i2_antideriv(m, xl, xr):
    out = np.empty_like(xl)
    pos = m > 1e-14; neg = m < -1e-14; zero = ~(pos | neg)
    if np.any(pos):
        s = np.sqrt(2.0 * m[pos])
        out[pos] = (2.0 / s) * (np.arctan(xr[pos] / s) - np.arctan(xl[pos] / s))
    if np.any(neg):
        s = np.sqrt(-2.0 * m[neg])
        out[neg] = -(2.0 / s) * (np.arctanh(s / xr[neg]) - np.arctanh(s / xl[neg]))
    if np.any(zero):
        out[zero] = 2.0 * (1.0 / np.maximum(xl[zero], 1e-30) - 1.0 / xr[zero])
    return out


def _cell_shifted_integrals(m, d, xl, xr):
    s = np.sqrt(2.0 * d)
    f1 = -(2.0 / s) * (np.arctanh(s / xr) - np.arctanh(s / xl))
    f2 = (-xr / (2.0 * d * (0.5 * xr * xr - d)) + xl / (2.0 * d * (0.5 * xl * xl - d))) - f1 / (2.0 * d)
    return (xr - xl) + (m + d) * f1, f1 + (m + d) * f2


class DoubleWellFullRSB(VectorizedFullRSB):
    """Half-line (h = 0) full-RSB PDE solver for arbitrary real m (including double wells m < 0)."""

    def __init__(self, kmin: float, kmax: float, alpha: float, Nm: int, Ny: int,
                 L_half: float, a_sinh: float = 6.0):
        super().__init__(kmax - kmin, alpha, 0.0, Nm, Ny, L_half, a_sinh=a_sinh)
        self.kmin = kmin; self.kmax = kmax
        if self.w > 1e-14:
            n1 = Nm // 2; n2 = Nm - n1
            xg1, wg1 = np.polynomial.legendre.leggauss(n1)
            xg2, wg2 = np.polynomial.legendre.leggauss(n2)
            p1 = max(2.5, 3.5 / (alpha + 1.0)); p2 = 3.0
            t1 = 0.5 * (xg1 + 1.0); wt1 = 0.5 * wg1
            t2 = 0.5 * (xg2 + 1.0); wt2 = 0.5 * wg2
            u = np.concatenate([0.5 * t1**p1, (1.0 - 0.5 * t2**p2)[::-1]])
            du = np.concatenate([0.5 * p1 * t1**(p1 - 1.0) * wt1, (0.5 * p2 * t2**(p2 - 1.0) * wt2)[::-1]])
            self.kappa = kmin + self.w * u
            self.wm = (alpha + 1.0) * (u**alpha) * du
            self.wm /= np.sum(self.wm)
        else:
            self.kappa = np.array([kmin])
            self.wm = np.array([1.0])

    def run_pass_dw(self, J: float, S_shift: float, q: np.ndarray, gm: np.ndarray,
                    calc_edge: bool = False, exact_sk_tail: bool = False, n_sub: int = 20):
        K = len(gm)
        m_col = (self.kappa - S_shift)[:, None]
        dy_row = self.dy[None, :]
        xl = solve_x_star_dw(m_col, self.yl[None, :])
        xr = solve_x_star_dw(m_col, self.yr[None, :])
        avg_x2_K = ((m_col / 3.0) * (xr**3 - xl**3) + 0.1 * (xr**5 - xl**5)) / dy_row
        avg_mp_K = (xr - xl) / dy_row
        avg_i2_K = _cell_i2_antideriv(np.broadcast_to(m_col, xl.shape), xl, xr) / dy_row

        M_all = np.empty((K + 1, self.Nm, self.Ny), dtype=float)
        M_all[K] = solve_x_star_dw(m_col, self.y[None, :])
        M_sub = t_sub = g_sub = None
        for l in range(K, 0, -1):
            dt_tot = 0.5 * J * J * max(q[l] - q[l - 1], 0.0)
            g = gm[l - 1]
            if l == K:
                Mc = M_all[l].copy()
                if exact_sk_tail:
                    u_sub = (np.arange(n_sub + 1) / n_sub)**3.0
                    t_sub = dt_tot * u_sub
                    g_sub = np.empty(n_sub)
                    M_sub = np.empty((n_sub + 1, self.Nm, self.Ny), dtype=float)
                    M_sub[0] = Mc
                    for j in range(n_sub):
                        g_sub[j] = g * 2.0 * (np.sqrt(u_sub[j + 1]) - np.sqrt(u_sub[j])) / (u_sub[j + 1] - u_sub[j])
                        Mc = self._burgers_ie(Mc, t_sub[j + 1] - t_sub[j], g_sub[j])
                        M_sub[j + 1] = Mc
                else:
                    tsub = dt_tot * (np.arange(9) / 8.0)**2
                    for j in range(8):
                        Mc = self._burgers_ie(Mc, tsub[j + 1] - tsub[j], g)
                M_all[l - 1] = Mc
            elif l >= K - 2:
                Mc = M_all[l].copy()
                for _ in range(4):
                    Mc = self._burgers_ie(Mc, dt_tot / 4.0, g)
                M_all[l - 1] = Mc
            else:
                M_all[l - 1] = self._burgers_sdirk2(M_all[l], dt_tot, g)

        v1 = J * J * q[1]; g0 = gm[0]; M1 = M_all[1]
        phi1 = np.zeros_like(M1)
        phi1[:, 0] = 0.5 * self.y[0] * M1[:, 0]
        phi1[:, 1:] = phi1[:, :1] + np.cumsum(0.5 * self.dc[None, :] * (M1[:, :-1] + M1[:, 1:]), axis=1)
        ex = -0.5 * (self.y[None, :]**2) / v1 + g0 * phi1 + np.log(dy_row)
        ex -= np.max(ex, axis=1, keepdims=True)
        P_cur = np.exp(ex); P_cur /= np.sum(P_cur, axis=1, keepdims=True)

        B_l = np.zeros(K + 1); lamR_l = np.zeros(K + 1); gam_sd = np.zeros(K + 1)
        wm = self.wm; dL = self.dL[None, :]; dR = self.dR[None, :]
        chi = 0.0
        for l in range(1, K + 1):
            Ml = M_all[l]
            if l == K:
                B_l[K] = float(np.sum(wm * np.sum(P_cur * avg_x2_K, axis=1)))
                chi = float(np.sum(wm * np.sum(P_cur * avg_mp_K, axis=1)))
                i2_intra = float(np.sum(wm * np.sum(P_cur * avg_i2_K, axis=1)))
                lamR_l[K] = 1.0 - J * J * i2_intra
            else:
                B_l[l] = float(np.sum(wm * np.sum(P_cur * Ml * Ml, axis=1)))
                dM_R = np.empty_like(Ml); dM_L = np.empty_like(Ml)
                dM_R[:, :-1] = Ml[:, 1:] - Ml[:, :-1]; dM_R[:, -1] = dM_R[:, -2]
                dM_L[:, 0] = 2.0 * Ml[:, 0]; dM_L[:, 1:] = Ml[:, 1:] - Ml[:, :-1]
                m1 = (dL * dM_R / dR + dR * dM_L / dL) / (dL + dR)
                m2 = (2.0 / (dL + dR)) * (dM_R / dR - dM_L / dL)
                i2 = float(np.sum(wm * np.sum(P_cur * m1 * m1, axis=1)))
                i3 = float(np.sum(wm * np.sum(P_cur * m1 * m1 * m1, axis=1)))
                m22 = float(np.sum(wm * np.sum(P_cur * m2 * m2, axis=1)))
                lamR_l[l] = 1.0 - J * J * i2
                gam_sd[l] = m22 / (2.0 * max(i3, 1e-30))
            if l < K:
                dt_tot = 0.5 * J * J * max(q[l + 1] - q[l], 0.0)
                if l == K - 1 and M_sub is not None:
                    for j in range(n_sub - 1, -1, -1):
                        P_cur = self._fp_ie(P_cur, t_sub[j + 1] - t_sub[j], g_sub[j], 0.5 * (M_sub[j + 1] + M_sub[j]))
                elif l >= K - 3:
                    for j in range(4):
                        frac = (j + 0.5) / 4.0
                        P_cur = self._fp_ie(P_cur, dt_tot / 4.0, gm[l], (1.0 - frac) * M_all[l] + frac * M_all[l + 1])
                else:
                    P_cur = self._fp_sdirk2(P_cur, dt_tot, gm[l], M_all[l], M_all[l + 1])

        Lambda_edge = np.nan; lam_gap = 0.0; a_min = S_shift
        if calc_edge and S_shift > self.kmax + 1e-12:
            a_min = 3.0 * S_shift - 2.0 * self.kmax
            def zp(zeta):
                dz = (zeta - self.kappa)[:, None]
                _, i2z = _cell_shifted_integrals(np.broadcast_to(m_col, xl.shape), np.broadcast_to(dz, xl.shape), xl, xr)
                return 1.0 - J * J * float(np.sum(wm * np.sum(P_cur * (i2z / dy_row), axis=1)))
            if self.w > 1e-14:
                d_edge = (a_min - self.kappa)[:, None]
                I1_e, I2_e = _cell_shifted_integrals(np.broadcast_to(m_col, xl.shape), np.broadcast_to(d_edge, xl.shape), xl, xr)
                Lambda_edge = 1.0 - J * J * float(np.sum(wm * np.sum(P_cur * (I2_e / dy_row), axis=1)))
                z_edge = a_min - J * J * float(np.sum(wm * np.sum(P_cur * (I1_e / dy_row), axis=1)))
                if Lambda_edge >= 0.0:
                    lam_gap = z_edge
                else:
                    za = S_shift + 1e-9 * (a_min - S_shift); zb = a_min - 1e-9 * (a_min - S_shift)
                    z_star = brentq(zp, za, zb) if zp(za) > 0.0 > zp(zb) else a_min
                    dz = (z_star - self.kappa)[:, None]
                    i1z, _ = _cell_shifted_integrals(np.broadcast_to(m_col, xl.shape), np.broadcast_to(dz, xl.shape), xl, xr)
                    lam_gap = z_star - J * J * float(np.sum(wm * np.sum(P_cur * (i1z / dy_row), axis=1)))
            else:
                Lambda_edge = -np.inf
                za = S_shift + 1e-9 * (a_min - S_shift); zb = a_min - 1e-9 * (a_min - S_shift)
                z_star = brentq(zp, za, zb)
                dz = (z_star - self.kappa)[:, None]
                i1z, _ = _cell_shifted_integrals(np.broadcast_to(m_col, xl.shape), np.broadcast_to(dz, xl.shape), xl, xr)
                lam_gap = z_star - J * J * float(np.sum(wm * np.sum(P_cur * (i1z / dy_row), axis=1)))

        return {"chi": chi, "S_out": J * J * chi, "B_l": B_l, "lamR_l": lamR_l, "gam_sd": gam_sd,
                "max_Bq": float(np.max(np.abs(B_l - q))), "J2_Delta_DW": lamR_l[K],
                "a_min": a_min, "Lambda_edge": Lambda_edge, "lam_gap": lam_gap,
                "P_K": P_cur, "y": self.y, "dy": self.dy}


def solve_dw_point(kmin: float, kmax: float, alpha: float, J: float, S_init: float, qEA_init: float,
                   K: int = 36, Ny: int = 180, Nm: int = 24, a_sinh: float = 6.5,
                   p_q: float = 2.5, max_it: int = 90, exact_sk_tail: bool = True):
    s = 1.0 - (1.0 - np.arange(K + 1) / K)**p_q
    S = S_init; qEA = qEA_init
    gm = 0.25 * (0.5 * J * J * qEA * (1.0 - 0.5 * (s[:-1] + s[1:])))**(-0.5)
    if exact_sk_tail:
        gm[K - 1] = 0.25 * (0.5 * J * J * qEA * (1.0 - s[K - 1]))**(-0.5)

    def stage(L_half, nit):
        nonlocal S, qEA, gm
        sv = DoubleWellFullRSB(kmin, kmax, alpha, Nm, Ny, L_half, a_sinh=a_sinh)
        for it in range(nit):
            q = qEA * s
            out = sv.run_pass_dw(J, S, q, gm, calc_edge=False, exact_sk_tail=exact_sk_tail)
            dqEA = out["B_l"][K] - qEA
            dS = out["S_out"] - S
            qEA = max(1e-8, qEA + 0.45 * dqEA)
            S = max(1e-8, S + 0.45 * dS)
            gsd = out["gam_sd"]
            gnew = np.zeros(K)
            for l in range(1, K - 1):
                gnew[l] = np.sqrt(max(1e-8, gsd[l]) * max(1e-8, gsd[l + 1]))
            gnew[0] = max(1e-8, gsd[1]) * np.sqrt(float(np.clip(gsd[1] / max(gsd[2], 1e-8), 0.2, 1.5)))
            if exact_sk_tail:
                gnew[K - 1] = max(1e-8, gsd[K - 1])
            else:
                p_est = float(np.clip(np.log(max(gsd[K - 1], 1e-8) / max(gsd[K - 2], 1e-8))
                                      / np.log((1.0 - s[K - 2]) / (1.0 - s[K - 1])), 0.2, 0.85))
                gnew[K - 1] = max(1e-8, gsd[K - 1]) * ((1.0 - s[K - 1]) / (1.0 - 0.5 * (s[K - 1] + 1.0)))**p_est
            for l in range(1, K):
                if gnew[l] < gnew[l - 1]:
                    gnew[l] = gnew[l - 1]
            err_g = float(np.max(np.abs(gnew - gm) / np.maximum(gm, 1e-8)))
            gm = np.exp(0.58 * np.log(gm) + 0.42 * np.log(np.maximum(gnew, 1e-8)))
            if abs(dqEA) < 1e-7 * qEA and abs(dS) < 1e-6 * S and err_g < 4e-4 and it > 20:
                break
        q = qEA * s
        out = sv.run_pass_dw(J, S, q, gm, calc_edge=True, exact_sk_tail=exact_sk_tail)
        out["J"] = J; out["S"] = S; out["qEA"] = qEA
        return out

    stage(7.5 * J * np.sqrt(qEA), 16)
    return stage(7.5 * J * np.sqrt(qEA), max_it)


# ============================================================================
# TOP-LEVEL PARALLEL WORKER FUNCTIONS (PICKLABLE)
# ============================================================================

def _w_rs_sp(alpha):
    Jsp, hsp, qsp, lr = find_rs_special_point(alpha, 0.1, 1.0, Nm=64, Nth=92)
    dh = hsp * 1e-4
    Jp, _, _ = solve_rs_m0_exact(alpha, hsp + dh, 0.1, 0.9, Nm=64, Nth=92)
    Jm, _, _ = solve_rs_m0_exact(alpha, hsp - dh, 0.1, 0.9, Nm=64, Nth=92)
    s_m0 = (Jp - Jm) / (2.0 * dh)
    s_rs = lin = np.nan
    if alpha in (0.60, 0.80):
        m1 = 1e-6
        J1, h1, _ = solve_rs_lam0_at_mmin(alpha, m1, hsp, 0.1, 0.9, Nm=120, Nth=140)
        J2, h2, _ = solve_rs_lam0_at_mmin(alpha, 2.0 * m1, h1, 0.1, 0.9, Nm=120, Nth=140)
        s_rs = (J1 - Jsp) / (h1 - hsp)
        lin = (h2 - hsp) / (h1 - hsp)
    return (alpha, Jsp, hsp, qsp, lr, s_m0, s_rs, lin)


def _w_table1_row(args):
    alpha, Ns, S_max, Ku, u_max = args
    c_m1 = brentq(lambda c: solve_mu0_1d(c, Ns=Ns, S_max=S_max)["R0"] - c, 0.02, 0.14, xtol=1e-7)
    if alpha < -0.999:
        th = solve_mu0_1d(c_m1, Ns=Ns, S_max=S_max)["theta0"]
        return (alpha, c_m1, th, 0.5 + 1.5 * th)
    th_max = (1.0 - 2.0 * alpha) / 3.0
    c_hi = min(c_m1 * 1.01, brentq(lambda c: solve_mu0_1d(c, Ns=220, S_max=16.0)["theta0"] - th_max, 1e-5, 0.16, xtol=1e-6) * 0.995)
    c_star = brentq(lambda c: float(eval_R_2d(c, np.array([alpha]), Ns=Ns, S_max=S_max, Ku=Ku, u_max=u_max)[0][0]) - c,
                    1e-4, c_hi, xtol=1e-6)
    th = solve_mu0_1d(c_star, Ns=Ns, S_max=S_max)["theta0"]
    return (alpha, c_star, th, 1.5 + alpha + 1.5 * th)


def _w_scan_R(args):
    c, alphas = args
    Rvec, th, R0 = eval_R_2d(c, alphas, Ns=220, S_max=18.0, Ku=100, u_max=3.8)
    return (c, th, R0, Rvec)


def _w_table2_frsb(args):
    alpha, J_init, qEA_init = args
    res = solve_transition_point(0.1, 1.0, alpha, 0.0, J_init, 0.0, qEA_init,
                                 K=36, Ny_half=160, Nm=32, max_it=120, exact_tail=True)
    return (alpha, res["J"], res["qEA"], res["lamR_l"][18])


def _w_a0_conv(args):
    K, Ny_half, Nm, exact_tail = args
    J0 = 0.16348 if exact_tail else 0.16312
    q0 = 0.01593 if exact_tail else 0.01555
    res = solve_transition_point(0.1, 1.0, 0.0, 0.0, J0, 0.0, q0,
                                 K=K, Ny_half=Ny_half, Nm=Nm, max_it=95, exact_tail=exact_tail)
    return (exact_tail, K, res["J"], res["qEA"], res["lamR_l"][K // 2], res["lamR_l"][K])


def _w_table3_pt(args):
    alpha, lbl, h, J_init, q0_init, qEA_init = args
    res = solve_transition_point(0.1, 1.0, alpha, h, J_init, q0_init, qEA_init,
                                 K=28, Ny_half=120, Nm=28, max_it=110, exact_tail=True)
    J_rs_m0 = J_c_h = np.nan
    if h > 0.0:
        J_rs_m0, _, _ = solve_rs_m0_exact(alpha, h, 0.1, 0.9, Nm=56, Nth=80)
        J_c_h, _, _ = find_rs_cont_at_h(alpha, h, 0.1, 1.0, Nm=48, Nth=72)
    return (alpha, lbl, h, J_c_h, J_rs_m0, res["J"], res["q0"], res["qEA"], res["lamR_l"][14])


def _w_m0_pure(args):
    K, Ny, exact_c = args
    sv = VectorizedFullRSB(0.0, 0.0, 0.0, 1, Ny, 28.0, a_sinh=8.0)
    s0 = 1.0 - (1.0 - np.arange(K + 1) / K)**2.0
    qEA = 7.11
    gm = 0.07935 * (0.5 * qEA * (1.0 - 0.5 * (s0[:-1] + s0[1:])))**(-2.0 / 3.0)
    n_sub = 16
    u_sub = (np.arange(n_sub + 1) / n_sub)**3.0
    for it in range(95):
        q = qEA * s0
        m_col = np.array([[0.0]]); dy_row = sv.dy[None, :]
        xl = solve_x_star(m_col, sv.yl[None, :]); xr = solve_x_star(m_col, sv.yr[None, :])
        avg_x2_K = 0.1 * (xr**5 - xl**5) / dy_row
        avg_mp_K = (xr - xl) / dy_row
        M_all = np.empty((K + 1, 1, Ny)); M_all[K] = solve_x_star(m_col, sv.y[None, :])
        M_sub = t_sub = g_sub = None
        for l in range(K, 0, -1):
            dt_tot = 0.5 * (q[l] - q[l - 1]); g = gm[l - 1]
            if l == K:
                Mc = M_all[l].copy()
                if exact_c:
                    t_sub = dt_tot * u_sub; g_sub = np.empty(n_sub)
                    M_sub = np.empty((n_sub + 1, 1, Ny)); M_sub[0] = Mc
                    g_edge = 0.07935 * dt_tot**(-2.0 / 3.0)
                    for j in range(n_sub):
                        g_sub[j] = g_edge * 3.0 * (u_sub[j + 1]**(1.0 / 3.0) - u_sub[j]**(1.0 / 3.0)) / (u_sub[j + 1] - u_sub[j])
                        Mc = sv._burgers_ie(Mc, t_sub[j + 1] - t_sub[j], g_sub[j])
                        M_sub[j + 1] = Mc
                else:
                    tsub = dt_tot * (np.arange(9) / 8.0)**2
                    for j in range(8):
                        Mc = sv._burgers_ie(Mc, tsub[j + 1] - tsub[j], g)
                M_all[l - 1] = Mc
            elif l >= K - 2:
                Mc = M_all[l].copy()
                for _ in range(4):
                    Mc = sv._burgers_ie(Mc, dt_tot / 4.0, g)
                M_all[l - 1] = Mc
            else:
                M_all[l - 1] = sv._burgers_sdirk2(M_all[l], dt_tot, g)
        v1 = q[1]; g0 = gm[0]; M1 = M_all[1]
        phi1 = np.zeros_like(M1); phi1[:, 0] = 0.5 * sv.y[0] * M1[:, 0]
        phi1[:, 1:] = phi1[:, :1] + np.cumsum(0.5 * sv.dc[None, :] * (M1[:, :-1] + M1[:, 1:]), axis=1)
        ex = -0.5 * sv.y[None, :]**2 / v1 + g0 * phi1 + np.log(dy_row)
        P_cur = np.exp(ex - np.max(ex, axis=1, keepdims=True)); P_cur /= np.sum(P_cur, axis=1, keepdims=True)
        gsd = np.zeros(K + 1); lamR = np.zeros(K + 1)
        dL = sv.dL[None, :]; dR = sv.dR[None, :]
        for l in range(1, K + 1):
            Ml = M_all[l]
            if l == K:
                BK = float(np.sum(P_cur * avg_x2_K)); chi = float(np.sum(P_cur * avg_mp_K))
            else:
                dMR = np.empty_like(Ml); dML = np.empty_like(Ml)
                dMR[:, :-1] = Ml[:, 1:] - Ml[:, :-1]; dMR[:, -1] = dMR[:, -2]
                dML[:, 0] = 2.0 * Ml[:, 0]; dML[:, 1:] = Ml[:, 1:] - Ml[:, :-1]
                m1 = (dL * dMR / dR + dR * dML / dL) / (dL + dR)
                m2 = (2.0 / (dL + dR)) * (dMR / dR - dML / dL)
                lamR[l] = 1.0 - float(np.sum(P_cur * m1 * m1))
                gsd[l] = float(np.sum(P_cur * m2 * m2)) / (2.0 * max(float(np.sum(P_cur * m1**3)), 1e-30))
            if l < K:
                dt_tot = 0.5 * (q[l + 1] - q[l])
                if l == K - 1 and M_sub is not None:
                    for j in range(n_sub - 1, -1, -1):
                        P_cur = sv._fp_ie(P_cur, t_sub[j + 1] - t_sub[j], g_sub[j], 0.5 * (M_sub[j + 1] + M_sub[j]))
                elif l >= K - 3:
                    for j in range(4):
                        frac = (j + 0.5) / 4.0
                        P_cur = sv._fp_ie(P_cur, dt_tot / 4.0, gm[l], (1.0 - frac) * M_all[l] + frac * M_all[l + 1])
                else:
                    P_cur = sv._fp_sdirk2(P_cur, dt_tot, gm[l], M_all[l], M_all[l + 1])
        dqEA = BK - qEA
        qEA += 0.45 * dqEA
        gn = np.zeros(K)
        for l in range(1, K - 1):
            gn[l] = np.sqrt(max(1e-8, gsd[l]) * max(1e-8, gsd[l + 1]))
        gn[0] = gsd[1] * np.sqrt(float(np.clip(gsd[1] / gsd[2], 0.2, 1.5)))
        gn[K - 1] = gsd[K - 1] * ((1.0 - s0[K - 1]) / (1.0 - 0.5 * (s0[K - 1] + 1.0)))**(2.0 / 3.0)
        for l in range(1, K):
            if gn[l] < gn[l - 1]:
                gn[l] = gn[l - 1]
        err_g = float(np.max(np.abs(gn - gm) / gm))
        gm = np.exp(0.55 * np.log(gm) + 0.45 * np.log(gn))
        if abs(dqEA) < 1e-7 * qEA and err_g < 3e-4 and it > 25:
            break
    t_last = 0.5 * qEA * (1.0 - s0[K - 1])
    return (exact_c, K, 1.0 / chi, chi, qEA, gsd[K - 1] * t_last**(2.0 / 3.0), lamR[K // 2])


def _w_kh_pure(args):
    K, Ny = args
    o = solve_dw_point(0.0, 0.0, 0.0, 1.0, 0.271, 9.45, K=K, Ny=Ny, Nm=1,
                       a_sinh=9.0, p_q=3.0, max_it=95, exact_sk_tail=True)
    y = o["y"]; dy = o["dy"]; S = o["S"]; DW = o["J2_Delta_DW"]
    P_full = 0.5 * o["P_K"][0] / dy
    return (K, Ny, S, 1.0 / S, o["qEA"], DW, o["lam_gap"], o["lamR_l"][K // 2], y, dy, P_full)


def _w_table4_jgd1(r):
    kmin = 0.1; kmax = kmin * r
    J0 = 0.1 * (2.2 if r < 1.35 else (1.8 if r < 1.75 else (1.5 if r < 2.5 else (1.3 if r < 4 else (1.35 if r < 7 else (1.63 if r < 15 else (2.1 if r < 30 else 3.0)))))))
    q0 = 0.016 if r == 10.0 else (1.0 if r < 1.5 else (0.3 if r < 3 else (0.05 if r < 8 else 0.004)))
    res = solve_transition_point(kmin, kmax, 0.0, 0.0, J0, 0.0, q0,
                                 K=32, Ny_half=140, Nm=32, max_it=120, exact_tail=True)
    return (r, res["J"] / kmin, res["qEA"], res["lamR_l"][16])


def _w_table4_jmax(r):
    """Find J_max where S = J^2 * chi = kmax directly in one self-consistent PDE solve."""
    kmin = 0.1; kmax = kmin * r
    K, Ny, Nm = 40, 180, 24
    s = 1.0 - (1.0 - np.arange(K + 1) / K)**2.5
    J = kmin * (3.3 if r < 1.35 else (4.4 if r < 1.75 else 6.1))
    qEA = max(1.0, 8.0 * J)
    gm = 0.25 * (0.5 * J * J * qEA * (1.0 - 0.5 * (s[:-1] + s[1:])))**(-0.5)
    gm[K - 1] = 0.25 * (0.5 * J * J * qEA * (1.0 - s[K - 1]))**(-0.5)
    for nit in [16, 80]:
        sv = DoubleWellFullRSB(kmin, kmax, 0.0, Nm, Ny, 7.5 * J * np.sqrt(qEA), a_sinh=6.5)
        for it in range(nit):
            q = qEA * s
            out = sv.run_pass_dw(J, kmax, q, gm, calc_edge=False, exact_sk_tail=True)
            dqEA = out["B_l"][K] - qEA
            qEA = max(1e-8, qEA + 0.45 * dqEA)
            S_out = out["S_out"]
            if it >= 2:
                J *= (kmax / S_out)**0.35
            gsd = out["gam_sd"]
            gnew = np.zeros(K)
            for l in range(1, K - 1):
                gnew[l] = np.sqrt(max(1e-8, gsd[l]) * max(1e-8, gsd[l + 1]))
            gnew[0] = max(1e-8, gsd[1]) * np.sqrt(float(np.clip(gsd[1] / max(gsd[2], 1e-8), 0.2, 1.5)))
            gnew[K - 1] = max(1e-8, gsd[K - 1])
            for l in range(1, K):
                if gnew[l] < gnew[l - 1]:
                    gnew[l] = gnew[l - 1]
            err_g = float(np.max(np.abs(gnew - gm) / np.maximum(gm, 1e-8)))
            gm = np.exp(0.58 * np.log(gm) + 0.42 * np.log(np.maximum(gnew, 1e-8)))
            if abs(dqEA) < 1e-7 * qEA and abs(S_out - kmax) < 1e-5 * kmax and err_g < 4e-4 and it > 20:
                break
    return (r, J / kmin)


def _w_r15_audit(args):
    J_val, S0, q0, K, Ny, exact_sk = args
    pq = 3.0 if exact_sk else 2.5
    o = solve_dw_point(0.1, 0.15, 0.0, J_val, S0, q0, K=K, Ny=Ny, Nm=24,
                       a_sinh=6.5, p_q=pq, max_it=80, exact_sk_tail=exact_sk)
    return (J_val, K, Ny, exact_sk, o["S"], o["lam_gap"], o["Lambda_edge"], o["J2_Delta_DW"])


# ============================================================================
# VERIFICATION SUITES
# ============================================================================

def run_suite_1(pool: ProcessPoolExecutor):
    print("\n[Suite 1] Literature RS Benchmarks, Exact Table 2 J_c(0) & Special Points (Request 1), Corner Jump")
    # 1a. Exact literature benchmarks (kmin=0.1, kmax=1.0, w=0.9)
    Jc0, _ = find_rs_Jc_h0(0.0, 0.1, 1.0)
    assert abs(Jc0 - 0.137138) < 1e-5, f"Jc0 mismatch: {Jc0}"
    print(f"  2012.11558 Fig. 2 (h=0, alpha=0):    J_c(0) = {Jc0:.6f} (paper: 0.137138) OK")
    for a, ref in [(0.0, 0.2273), (1.0, 0.2512), (2.0, 0.2642)]:
        Jc, _, _ = solve_rs_m0_exact(a, 0.1975, 0.1, 0.9)
        assert abs(Jc - ref) < 1e-4, f"2611.27564 Fig. 2b mismatch for a={a}: {Jc}"
        print(f"  2611.27564 Fig. 2b (h=0.1975, a={a:.0f}):  J_c    = {Jc:.6f} (paper: {ref:.4f})   OK")
    alpha0 = 0.9 / (0.9 - 0.1)
    Jstar = float(np.sqrt((alpha0 / (alpha0 + 1.0)) * 0.1 * 0.9))
    assert abs(alpha0 - 1.125) < 1e-12 and abs(Jstar - 0.218282) < 1e-5
    print(f"  2611.27564 Fig. 3 (alpha_0, J*):     ({alpha0:.3f}, {Jstar:.6f}) OK")

    # 1b. Request 1: Exact Table 2 J_c(0) across (-1, alpha_0] and alpha -> -1^+ limit = kmin/2 = 0.05
    print("  Table 2 exact J_c(0) (Request 1, kmin=0.1, kmax=1.0):")
    jc_m999, mm_m999 = find_rs_Jc_h0(-0.999, 0.1, 1.0, Nm=120)
    jc_m99, mm_m99 = find_rs_Jc_h0(-0.99, 0.1, 1.0, Nm=100)
    assert abs(jc_m999 - 0.05) < 2e-4 and abs(mm_m999 - 0.05) < 1e-4
    print(f"    alpha=-0.999: J_c(0)={jc_m999:.6f}, m_min={mm_m999:.6f} -> exact limit kmin/2 = 0.050000 OK")
    print(f"    alpha=-0.990: J_c(0)={jc_m99:.6f}, m_min={mm_m99:.6f}")
    alphas_jc = [-0.90, -0.75, -0.60, -0.50, -0.35, -0.25, -0.10, 0.00, 0.15, 0.30, 0.60, 0.90, 1.125]
    jc_vals = {}
    for a in alphas_jc:
        jc, mm = find_rs_Jc_h0(a, 0.1, 1.0)
        jc_vals[a] = jc
        print(f"    alpha={a:+6.3f}: J_c(0) = {jc:.5f} (m_min = {mm:.5f})")
    assert abs(jc_vals[-0.90] - 0.05759) < 2e-5 and abs(jc_vals[-0.25] - 0.11439) < 2e-5
    assert abs(jc_vals[0.90] - 0.20656) < 2e-5

    # 1c. Exact Table 2 special points (J_sp, h_sp, q_sp) and alpha > 1/2 corner slope discontinuity
    print("  Table 2 exact RS special points & alpha > 1/2 corner slope jump:")
    alphas_sp = [-0.35, -0.25, -0.10, 0.00, 0.15, 0.30, 0.60, 0.80, 0.90]
    sp_res = list(pool.map(_w_rs_sp, alphas_sp))
    for a, Jsp, hsp, qsp, lr, s_m0, s_rs, lin in sp_res:
        assert abs(lr) < 1e-10, f"Unconverged special point at a={a}: lamR={lr}"
        if a in (0.60, 0.80):
            assert s_rs < s_m0 - 0.4 and abs(lin - 2.0) < 0.01
            print(f"    a={a:+5.2f}: J_sp={Jsp:.7f}, h_sp={hsp:.5e}, q_sp={qsp:.4e} | "
                  f"(dJ/dh)_m0={s_m0:+.4f} vs (dJ/dh)_RS={s_rs:+.4f} (jump={s_rs-s_m0:+.4f}, lin={lin:.4f}) OK")
        else:
            print(f"    a={a:+5.2f}: J_sp={Jsp:.7f}, h_sp={hsp:.5e}, q_sp={qsp:.4e} | (dJ/dh)_m0={s_m0:+.4f} OK")


def run_suite_2(pool: ProcessPoolExecutor):
    print("\n[Suite 2] Theorem 1 Fractional Pseudogap: Table 1 & Dense Uniqueness Scan (Request 3)")
    theta1_exact = float(4.0 * (6.0**(1.0 / 3.0)) * gamma_fn(7.0 / 6.0) / np.sqrt(np.pi))
    th_tiny = solve_mu0_1d(1e-4, Ns=360, S_max=20.0)["theta0"]
    rel_err = abs(th_tiny / 1e-4 - theta1_exact) / theta1_exact
    assert rel_err < 2e-3, f"theta_0'(0) mismatch: {rel_err}"
    print(f"  Exact theta_0'(0) = {theta1_exact:.6f}, numeric = {th_tiny/1e-4:.6f} (rel err {rel_err:.2e}) OK")

    # 2a. Full Table 1 (coarse vs fine grid)
    alphas_t1 = [-1.0, -0.90, -0.75, -0.60, -0.50, -0.25, 0.00, 0.25, 0.40]
    coarse = list(pool.map(_w_table1_row, [(a, 240, 18.0, 120, 3.8) for a in alphas_t1]))
    fine = list(pool.map(_w_table1_row, [(a, 360, 22.0, 200, 4.4) for a in alphas_t1]))
    print("  Table 1 (all 9 rows, coarse Ns=240/Ku=120 vs fine Ns=360/Ku=200):")
    for (a, cc, _, _), (_, cf, thf, nuf) in zip(coarse, fine):
        vdos = 1.0 + 2.0 / nuf
        assert nuf > 1.09, f"nu_fRSB <= 1.09 at alpha={a}: {nuf}"
        lbl = "-1^+ " if a < -0.99 else f"{a:+5.2f}"
        print(f"    alpha={lbl}: c*(coarse)={cc:.5f}, c*(fine)={cf:.5f}, theta*={thf:.5f}, "
              f"nu_fRSB={nuf:.4f} (RS={1.5+a:.2f}), D(w)~w^{vdos:.4f} OK")

    # 2b. Request 3: Dense scan of R(c, alpha) - c on (0, c_crit(alpha)) across all tested alpha
    #     Demonstrates analytically non-monotone R(c, alpha) (dR/dc > 0 for alpha <= 0) yet
    #     strictly decreasing g(c) = R(c, alpha) - c (max dR/dc <= +0.37 < 1, single zero crossing).
    alphas_scan = np.array([-0.90, -0.75, -0.60, -0.50, -0.25, 0.00, 0.25, 0.40])
    cs = np.linspace(0.002, 0.148, 30)
    rows = list(pool.map(_w_scan_R, [(float(c), alphas_scan) for c in cs]))
    R0_arr = np.array([r[2] for r in rows])
    th_arr = np.array([r[1] for r in rows])
    # Check c_crit(-1^+) where theta_0(c) crosses 1
    c_crit_m1 = brentq(lambda c: solve_mu0_1d(c, Ns=300, S_max=24.0)["theta0"] - 1.0, 0.14, 0.16, xtol=1e-6)
    print(f"  Request 3 dense monotonicity/uniqueness scan (30 points on c in [0.002, 0.148], c_crit(-1^+)={c_crit_m1:.5f}):")
    dR0 = np.diff(R0_arr) / np.diff(cs)
    cross0 = int(np.sum(np.diff(np.sign(R0_arr - cs)) != 0))
    assert np.max(dR0) < 0.45 and np.max(dR0 - 1.0) < -0.55 and cross0 == 1
    print(f"    alpha=-1^+ : min/max dR/dc = ({np.min(dR0):+.4f}, {np.max(dR0):+.4f}), "
          f"max d(R-c)/dc = {np.max(dR0-1.0):+.4f} < 0, crossings = {cross0} OK")
    for ia, a in enumerate(alphas_scan):
        Ra = np.array([r[3][ia] for r in rows])
        pos = Ra > 1e-6
        dRa = np.diff(Ra[pos]) / np.diff(cs[pos])
        cross = int(np.sum(np.diff(np.sign(Ra - cs)) != 0))
        assert np.max(dRa - 1.0) < -0.55 and cross == 1, f"Uniqueness scan failed at alpha={a}"
        print(f"    alpha={a:+5.2f}: min/max dR/dc = ({np.min(dRa):+.4f}, {np.max(dRa):+.4f}), "
              f"max d(R-c)/dc = {np.max(dRa-1.0):+.4f} < 0, crossings = {cross} OK")


def run_suite_3():
    print("\n[Suite 3] Exact Hopf-Cole PDE Validation, CN Sawtooth Diagnostic & Scale Invariance")
    # 3a. Exact Hopf-Cole for single well (m = 0.05, g = 5.0, T = 0.05)
    m_sw, g_sw, T_sw = 0.05, 5.0, 0.05
    sv_sw = VectorizedFullRSB(0.0, 0.0, 0.0, 1, 200, 4.0, a_sinh=3.0)
    sv_sw.dk = np.array([m_sw])
    q_sw = np.linspace(0.0, 2.0 * T_sw, 21)
    out_sw = sv_sw.run_pass(1.0, 0.0, q_sw, np.full(20, g_sw), exact_tail=False)
    x_sw = solve_x_star(m_sw, sv_sw.y)
    fK_sw = sv_sw.y * x_sw - x_sw**4 / 24.0 - 0.5 * m_sw * x_sw**2
    lp_sw = -sv_sw.y**2 / (4.0 * T_sw) + g_sw * fK_sw + np.log(sv_sw.dy)
    p_sw = np.exp(lp_sw - np.max(lp_sw)); p_sw /= np.sum(p_sw)
    chi_sw_ex = float(np.sum(p_sw / (m_sw + 0.5 * x_sw**2)))
    err_sw = abs(out_sw["chi"] - chi_sw_ex) / chi_sw_ex
    assert err_sw < 5e-4, f"Single-well Hopf-Cole err: {err_sw}"
    print(f"  Hopf-Cole single-well (m=+0.05, g=5.0): chi err = {err_sw:.2e} OK")

    # 3b. Exact Hopf-Cole for double well (m = -0.35, g = 1.5, T = 0.25)
    m_dw, g_dw, T_dw = -0.35, 1.5, 0.25
    sv_dw = DoubleWellFullRSB(0.0, 0.0, 0.0, 1, 200, 8.0, a_sinh=5.0)
    q_dw = np.linspace(0.0, 2.0 * T_dw, 21)
    out_dw = sv_dw.run_pass_dw(1.0, -m_dw, q_dw, np.full(20, g_dw), exact_sk_tail=False)
    x_dw = solve_x_star_dw(m_dw, sv_dw.y)
    fK_dw = sv_dw.y * x_dw - x_dw**4 / 24.0 - 0.5 * m_dw * x_dw**2
    lp_dw = -sv_dw.y**2 / (4.0 * T_dw) + g_dw * fK_dw + np.log(sv_dw.dy)
    p_dw = np.exp(lp_dw - np.max(lp_dw)); p_dw /= np.sum(p_dw)
    chi_dw_ex = float(np.sum(p_dw / (m_dw + 0.5 * x_dw**2)))
    err_dw = abs(out_dw["chi"] - chi_dw_ex) / chi_dw_ex
    assert err_dw < 5e-4, f"Double-well Hopf-Cole err: {err_dw}"
    print(f"  Hopf-Cole double-well (m=-0.35, g=1.5): chi err = {err_dw:.2e} OK")

    # 3c. Crank-Nicolson Nyquist sawtooth diagnostic
    J, qEA, K, Nyh = 0.1638, 0.01631, 28, 192
    sl = 1.0 - (1.0 - np.arange(K + 1) / K)**2.0
    q = qEA * sl
    gm = np.interp(np.arange(K), [0, 7, 14, 21, 25, 26, 27], [2.26, 11.61, 27.98, 78.80, 283.1, 646.5, 1931.8])
    sv = VectorizedFullRSB(0.9, 0.0, 0.0, 24, Nyh, 7.2 * J * np.sqrt(qEA), a_sinh=0.0)
    dy = sv.dy[0]; inv_dy2 = 1.0 / (dy * dy); m = sv.dk[:, None]
    M_sdirk = solve_x_star(m, sv.y[None, :])
    M_cn = M_sdirk.copy()
    for l in range(K, 0, -1):
        dt_tot = 0.5 * J * J * (q[l] - q[l - 1]); g = gm[l - 1]
        if l == K:
            tsub = dt_tot * (np.arange(7) / 6.0)**2
            for j in range(6):
                M_sdirk = sv._burgers_ie(M_sdirk, tsub[j + 1] - tsub[j], g)
        elif l >= K - 2:
            for _ in range(3):
                M_sdirk = sv._burgers_ie(M_sdirk, dt_tot / 3.0, g)
        else:
            M_sdirk = sv._burgers_sdirk2(M_sdirk, dt_tot, g)
        ns = 3 if l == K else 1; dt = dt_tot / ns
        for s_idx in range(ns):
            th = 1.0 if (l == K and s_idx < 2) else 0.5
            c_imp = th * dt * inv_dy2; c_exp = (1.0 - th) * dt * inv_dy2
            Mn = M_cn.copy()
            for _ in range(2):
                pe = 2.0 * g * 0.5 * (M_cn + Mn) * dy
                bm = bernoulli(-pe); bp = bernoulli(pe)
                Mp1 = np.empty_like(M_cn); Mp1[:, :-1] = M_cn[:, 1:]; Mp1[:, -1] = 2 * M_cn[:, -1] - M_cn[:, -2]
                Mm1 = np.empty_like(M_cn); Mm1[:, 0] = -M_cn[:, 0]; Mm1[:, 1:] = M_cn[:, :-1]
                Lcur = bm * (Mp1 - M_cn) - bp * (M_cn - Mm1)
                diag = 1.0 + c_imp * (bp + bm); sub = -c_imp * bp; sup = -c_imp * bm; rhs = M_cn + c_exp * Lcur
                diag[:, 0] = 1.0 + c_imp * (bm[:, 0] + 2.0 * bp[:, 0]); sub[:, 0] = 0.0
                diag[:, -1] = 1.0; sub[:, -1] = -1.0; sup[:, -1] = 0.0; rhs[:, -1] = M_cn[:, -1] - M_cn[:, -2]
                Mn = sv._solve_block(sub, diag, sup, rhs)
            M_cn = Mn
        if l == 2:
            M1_sd, M1_cn = M_sdirk.copy(), M_cn.copy()

    def gsd_orders(M1):
        v1 = J * J * q[1]; g0 = gm[0]
        phi1 = np.zeros_like(M1); phi1[:, 0] = 0.5 * sv.y[0] * M1[:, 0]
        phi1[:, 1:] = phi1[:, :1] + np.cumsum(0.5 * dy * (M1[:, :-1] + M1[:, 1:]), axis=1)
        ex = -0.5 * sv.y[None, :]**2 / v1 + g0 * phi1
        P1 = np.exp(ex - np.max(ex, axis=1, keepdims=True)); P1 /= np.sum(P1, axis=1, keepdims=True)
        Mf = np.concatenate([-M1[:, ::-1], M1], axis=1)
        m1_2 = (Mf[:, 2:] - Mf[:, :-2])[:, Nyh - 1:2 * Nyh - 2] / (2 * dy)
        m2_2 = (Mf[:, 2:] - 2 * Mf[:, 1:-1] + Mf[:, :-2])[:, Nyh - 1:2 * Nyh - 2] / (dy * dy)
        m1_4 = (-Mf[:, 4:] + 8 * Mf[:, 3:-1] - 8 * Mf[:, 1:-3] + Mf[:, :-4])[:, Nyh - 2:2 * Nyh - 4] / (12 * dy)
        m2_4 = (-Mf[:, 4:] + 16 * Mf[:, 3:-1] - 30 * Mf[:, 2:-2] + 16 * Mf[:, 1:-3] - Mf[:, :-4])[:, Nyh - 2:2 * Nyh - 4] / (12 * dy * dy)
        g2 = np.sum(sv.wm * np.sum(P1[:, :-1] * m2_2**2, axis=1)) / (2 * np.sum(sv.wm * np.sum(P1[:, :-1] * m1_2**3, axis=1)))
        g4 = np.sum(sv.wm * np.sum(P1[:, :-2] * m2_4**2, axis=1)) / (2 * np.sum(sv.wm * np.sum(P1[:, :-2] * m1_4**3, axis=1)))
        return g2, g4

    g2_sd, g4_sd = gsd_orders(M1_sd)
    g2_cn, g4_cn = gsd_orders(M1_cn)
    assert abs(g4_sd - g2_sd) / g2_sd < 2e-3 and (g4_cn - g4_sd) / g4_sd > 0.25
    print(f"  Sawtooth test at l=1: SDIRK2 gsd(2o,4o)=({g2_sd:.4f},{g4_sd:.4f}) vs CN=({g2_cn:.4f},{g4_cn:.4f}) (+{100*(g4_cn/g4_sd-1):.1f}% CN bias!) OK")

    # 3d. Exact dimensional scale invariance (kmin = 0.10 vs 0.35 at r = 10, alpha = 0)
    o1 = solve_transition_point(0.10, 1.00, 0.0, 0.0, 0.1636, 0.0, 0.016, K=16, Ny_half=72, Nm=16, max_it=55)
    o2 = solve_transition_point(0.35, 3.50, 0.0, 0.0, 0.1636 * 3.5, 0.0, 0.016 * 3.5, K=16, Ny_half=72, Nm=16, max_it=55)
    rel_sc = abs(o1["J"] / 0.10 - o2["J"] / 0.35) / (o1["J"] / 0.10)
    assert rel_sc < 1e-4, f"Scale invariance err: {rel_sc}"
    print(f"  Scale invariance (kmin=0.10 vs 0.35): J/kmin = ({o1['J']/0.10:.6f}, {o2['J']/0.35:.6f}), rel err = {rel_sc:.2e} OK")


def run_suite_4(pool: ProcessPoolExecutor):
    print("\n[Suite 4] Full-RSB Glass-Phase Line: Full Table 2, Continuum Bracket & Full Table 3")
    t2_jobs = [
        (-0.90, 0.228, 1.27), (-0.75, 0.193, 0.66), (-0.60, 0.174, 0.34), (-0.50, 0.167, 0.21),
        (-0.35, 0.162, 0.10), (-0.25, 0.1605, 0.063), (-0.10, 0.1615, 0.028), (0.00, 0.1634, 0.0158),
        (0.15, 0.1681, 0.0062), (0.30, 0.1742, 0.00205), (0.60, 0.1895, 9.0e-5), (0.90, 0.20668, 7.6e-8),
    ]
    conv_jobs = [
        (24, 130, 28, False), (36, 150, 28, False), (48, 160, 32, False), (64, 170, 32, False),
        (24, 130, 28, True),  (36, 150, 28, True),  (48, 160, 32, True),
    ]
    hsp6 = 5.678613e-4
    hsp0 = 1.782715e-2
    t3_jobs = [
        (0.60, "0.00 h_sp", 0.0,         0.189516, 0.0,      9.01e-5),
        (0.60, "0.50 h_sp", 0.50 * hsp6, 0.189526, 7.80e-5,  9.24e-5),
        (0.60, "0.70 h_sp", 0.70 * hsp6, 0.189543, 9.08e-5,  9.51e-5),
        (0.60, "0.80 h_sp", 0.80 * hsp6, 0.189556, 9.54e-5,  9.70e-5),
        (0.60, "0.85 h_sp", 0.85 * hsp6, 0.189563, 9.73e-5,  9.81e-5),
        (0.60, "0.90 h_sp", 0.90 * hsp6, 0.189572, 9.90e-5,  9.93e-5),
        (0.60, "0.95 h_sp", 0.95 * hsp6, 0.189584, 1.0065e-4, 1.0085e-4),
        (0.00, "0.00 h_sp", 0.0,         0.16350,  0.0,      1.595e-2),
        (0.00, "0.10 h_sp", 0.10 * hsp0, 0.16355,  6.17e-3,  1.605e-2),
        (0.00, "0.20 h_sp", 0.20 * hsp0, 0.16362,  1.04e-2,  1.615e-2),
        (0.00, "0.30 h_sp", 0.30 * hsp0, 0.16375,  1.30e-2,  1.635e-2),
        (0.00, "0.50 h_sp", 0.50 * hsp0, 0.16416,  1.66e-2,  1.745e-2),
        (0.00, "0.70 h_sp", 0.70 * hsp0, 0.16485,  1.89e-2,  1.910e-2),
        (-0.60, "h=0.00",   0.00,        0.17412,  0.0,      0.335),
        (-0.60, "h=0.01",   0.01,        0.17420,  0.115,    0.336),
        (-0.60, "h=0.03",   0.03,        0.17460,  0.233,    0.340),
    ]

    # Submit longest jobs first (K=64/48 conv, then Table 3 full-line finite-h, then Table 2)
    cv_order = [3, 6, 2, 5, 1, 4, 0]
    f_cv_ord = [pool.submit(_w_a0_conv, conv_jobs[i]) for i in cv_order]
    f_cv = [None] * len(conv_jobs)
    for pos, i in enumerate(cv_order):
        f_cv[i] = f_cv_ord[pos]
    f_t3 = [pool.submit(_w_table3_pt, j) for j in t3_jobs]
    f_t2 = [pool.submit(_w_table2_frsb, j) for j in t2_jobs]

    print("  Table 2 full-RSB zero-field endpoints (K=36, Ny/2=160, Nm=32, exact tail):")
    J_by_a = {}
    for f in f_t2:
        a, Jend, qEA, lr = f.result()
        J_by_a[a] = Jend
        assert abs(lr) < 1e-3, f"Unconverged lamR at a={a}: {lr}"
        print(f"    alpha={a:+5.2f}: J_end={Jend:.5f} (J/km={Jend/0.1:.4f}), qEA={qEA:.3e}, lamR(mid)={lr:+.4f} OK")
    assert J_by_a[-0.90] > J_by_a[-0.75] > J_by_a[-0.50] > J_by_a[-0.25] < J_by_a[0.00] < J_by_a[0.60] < J_by_a[0.90]
    print("  Verified non-monotonic J_end(alpha) with minimum near alpha ~ -0.25 & existence for alpha <= -1/2 OK")

    print("  Two-sided continuum K-convergence at alpha=0.00, r=10:")
    mid_J = []; ex_J = []
    for f in f_cv:
        et, K, J, qEA, lmid, lK = f.result()
        tag = "exact-tail" if et else "midpt-tail"
        (ex_J if et else mid_J).append((K, J, qEA))
        print(f"    {tag} K={K:2d}: J_end={J:.6f}, qEA={qEA:.5f}, lamR(mid)={lmid:+.4f}, lamR(K)={lK:+.4f}")
    assert mid_J[-1][1] < ex_J[-1][1] and 0.1631 < mid_J[-1][1] and ex_J[-1][1] < 0.1635
    J_mid = 0.5 * (mid_J[-1][1] + ex_J[-1][1])
    J_half = 0.5 * (ex_J[-1][1] - mid_J[-1][1])
    print(f"    Two-sided continuum bracket (K=64 midpt, K=48 exact): J_end = {J_mid:.5f} +/- {J_half:.5f} OK")

    print("  Table 3 finite-field curves (K=28, Ny/2=120, Nm=28):")
    for f in f_t3:
        a, lbl, h, Jch, Jrsm0, Jgd, q0, qEA, lr = f.result()
        assert abs(lr) < 4e-3, f"Unconverged finite-h point a={a}, {lbl}: lamR={lr}"
        if h > 0.0:
            assert Jch < Jrsm0 < Jgd, f"Ordering failed at a={a}, {lbl}: {Jch}, {Jrsm0}, {Jgd}"
            print(f"    a={a:+5.2f} {lbl:9s}: J_c={Jch:.6f} < J_RS_m0={Jrsm0:.6f} < J_GD={Jgd:.6f} | q0={q0:.3e}, qEA={qEA:.3e}, lamR={lr:+.4f} OK")
        else:
            print(f"    a={a:+5.2f} {lbl:9s}: J_GD={Jgd:.6f} | q0={q0:.3e}, qEA={qEA:.3e}, lamR={lr:+.4f} OK")


def run_suite_5(pool: ProcessPoolExecutor):
    print("\n[Suite 5] Global Double-Well Phase Diagram, Eq. (13) Audit (Request 2) & Finite-N Check")
    # 5a. Exact 1D Pankov (2006) Ising SK boundary-layer constants
    c_sk = brentq(lambda c: solve_pankov_1d(c, Ns=500, S_max=40.0)["theta"] - 1.0, 0.2, 1.0, xtol=1e-9)
    pk = solve_pankov_1d(c_sk, Ns=500, S_max=40.0)
    alpha_sk = pk["alpha_SK"]
    assert abs(c_sk - 0.45321) < 2e-4 and abs(alpha_sk - 0.30105) < 2e-4 and abs(pk["R_sk"] - c_sk) < 1e-4
    print(f"  Exact 1D Pankov SK constants: c_SK={c_sk:.6f}, R_SK={pk['R_sk']:.6f}, alpha_SK={alpha_sk:.6f} OK")

    # 5b. Request 2: Exact narrow-width asymptotic quadrature of Eq. (13) across alpha in [-0.75, 4.0]
    #     Verifies coefficient of ln(J/w) is (4/3)*c0*chi_KH (NO factor of alpha+1!) and O(1) shift is H_{alpha+1}.
    chi_test = 0.274; sig_test = 2.4; c0_test = 1.0 / (2.0 * sig_test**2)
    coeff_exact = (4.0 / 3.0) * c0_test * chi_test

    def make_y_quad(ymin, ymax=25.0):
        pts = [ymin]; p = max(ymin * 1.5, 1e-11)
        while p < ymax:
            pts.append(p); p *= 1.5
        pts.append(ymax); pts = np.array(pts)
        gx, gw = np.polynomial.legendre.leggauss(12)
        a, b = pts[:-1], pts[1:]
        return ((0.5 * (a + b)[:, None] + 0.5 * (b - a)[:, None] * gx[None, :]).ravel(),
                (0.5 * (b - a)[:, None] * gw[None, :]).ravel())

    eps_b = 1e-6
    yb, wyb = make_y_quad(eps_b)
    Xb = solve_x_star_dw(-chi_test, yb)
    Pb = c0_test * yb * np.exp(-0.5 * (yb / sig_test)**2)
    C_bulk_t = 2.0 * float(np.sum(wyb * Pb / (0.5 * Xb**2 - 3.0 * chi_test)**2)) + coeff_exact * np.log(eps_b)
    y_full, wy_full = make_y_quad(0.0)
    P_full_t = c0_test * y_full * np.exp(-0.5 * (y_full / sig_test)**2)

    def eval_eq13_integral(w_val, alpha):
        gx1, gw1 = np.polynomial.legendre.leggauss(36)
        gx2, gw2 = np.polynomial.legendre.leggauss(36)
        t1 = 0.5 * (gx1 + 1.0); wt1 = 0.5 * gw1
        t2 = 0.5 * (gx2 + 1.0); wt2 = 0.5 * gw2
        p1 = 4.0; p2 = max(3.0, 4.0 / (alpha + 1.0))
        u1 = 0.5 * t1**p1
        wu1 = (alpha + 1.0) * (1.0 - u1)**alpha * (0.5 * p1 * t1**(p1 - 1.0) * wt1)
        v2 = 0.5 * t2**p2; u2 = 1.0 - v2
        wu2 = (alpha + 1.0) * (0.5**(alpha + 1.0)) * p2 * t2**(p2 * (alpha + 1.0) - 1.0) * wt2
        u = np.concatenate([u1, u2[::-1]])
        wu = np.concatenate([wu1, wu2[::-1]]); wu /= np.sum(wu)
        dk = w_val * u; kappa = w_val - dk; m = kappa - chi_test
        a_min = 3.0 * chi_test - 2.0 * w_val
        X = solve_x_star_dw(m[:, None], y_full[None, :])
        da = (kappa[:, None] + 0.5 * X * X) - a_min
        return 2.0 * float(np.sum(wu * ((1.0 / (da * da)) @ (wy_full * P_full_t))))

    print(f"  Request 2 exact Eq. (13) quadrature check (exact coeff (4/3)*c0*chi = {coeff_exact:.6f}, NO alpha+1 factor):")
    ws = [1e-2, 1e-3, 1e-4, 1e-5]
    for a in [-0.75, -0.50, 0.00, 1.00, 2.00, 4.00]:
        H_ap1 = float(digamma(a + 2.0) + np.euler_gamma)
        Iv = [eval_eq13_integral(wv, a) for wv in ws]
        slope_last = (Iv[-1] - Iv[-2]) / np.log(ws[-2] / ws[-1])
        asym_w5 = coeff_exact * (np.log(1.0 / ws[-1]) + H_ap1 - 1.0 + np.log(0.5 * np.sqrt(3.0 / (2.0 * chi_test)))) + C_bulk_t
        assert abs(slope_last - coeff_exact) / coeff_exact < 3e-3 and abs(Iv[-1] - asym_w5) < 5e-5
        print(f"    alpha={a:+5.2f} (alpha+1={a+1:4.2f}, H_{{a+1}}={H_ap1:.4f}): "
              f"slope(1e-4->1e-5)={slope_last:.6f}, I(1e-5)={Iv[-1]:.6f} vs asym={asym_w5:.6f} (diff={Iv[-1]-asym_w5:+.1e}) OK")

    # 5c. Submit all parallel PDE jobs for Suite 5:
    #     - Pure-quartic m=0 (midpt vs exact-c two-sided K=40, 60, 90)
    #     - Pure-quartic DW SK kappa=0 (K=48, 72, 96)
    #     - Table 4 J_GD,1(r) across 8 values of r, and J_max(r) at r=1.2, 1.5, 2.0
    #     - K-convergence audit of Lambda_edge at r=1.5 (J=0.85, 2.60, 5.00)
    # Submit longest jobs first (J_max root finds & K=96 pure DW SK & r=1.5 audit)
    f_jm = [pool.submit(_w_table4_jmax, r) for r in [1.2, 1.5, 2.0]]
    f_kh = [pool.submit(_w_kh_pure, j) for j in [(96, 360), (72, 300), (48, 240)]]
    audit_jobs = [
        (2.60, 0.716, 24.0, 22, 120, False),
        (2.60, 0.716, 24.0, 48, 200, False),
        (0.85, 0.254,  7.3, 48, 200, True),
        (2.60, 0.720, 24.0, 48, 200, True),
        (5.00, 1.370, 47.0, 48, 200, True),
    ]
    f_au = [pool.submit(_w_r15_audit, j) for j in audit_jobs]
    f_m0 = [pool.submit(_w_m0_pure, j) for j in [(90, 380, False), (60, 300, False), (40, 240, False),
                                                  (90, 380, True),  (60, 300, True),  (40, 240, True)]]
    rs = [1.2, 1.5, 2.0, 3.0, 5.0, 10.0, 20.0, 50.0]
    f_j1 = [pool.submit(_w_table4_jgd1, r) for r in rs]
    # Re-order futures for clean ascending-K printout
    f_m0 = [f_m0[2], f_m0[1], f_m0[0], f_m0[5], f_m0[4], f_m0[3]]
    f_kh = [f_kh[2], f_kh[1], f_kh[0]]

    print("  Pure-quartic m=0 two-sided K-convergence (p_q=2.0):")
    m0_mid = []; m0_ex = []
    for f in f_m0:
        ec, K, ichi, chi, qEA, cK, lmid = f.result()
        (m0_ex if ec else m0_mid).append((K, ichi, qEA))
        tag = "exact-c" if ec else "midpt  "
        print(f"    {tag} K={K:2d}: 1/chi_0={ichi:.5f} (chi_0={chi:.5f}), qEA={qEA:.4f}, c(K-1)={cK:.5f}, lamR={lmid:+.4f}")
    assert 2.40 < m0_mid[-1][1] < 2.61 and 2.55 < m0_ex[-1][1] < 2.62

    print("  Pure-quartic double-well SK (kappa=0, J=1) with exact t^(-1/2) tail:")
    for f in f_kh:
        K, Ny, S, ichi, qEA, DW, gap, lmid, y, dy, P_full = f.result()
        c0_ex = alpha_sk * DW / (6.0 * S)
        slope_ex = (2.0 / 9.0) * alpha_sk * DW
        m = y > 0.02
        Xb = solve_x_star_dw(-S, y[m])
        C_b = 2.0 * float(np.sum(dy[m] * P_full[m] / (0.5 * Xb**2 - 3.0 * S)**2)) + slope_ex * np.log(0.02)
        ln_Jw = (1.0 - C_b) / slope_ex - np.log(0.5 * np.sqrt(3.0 / (2.0 * S)))
        print(f"    K={K:2d}, Ny={Ny:3d}: chi_KH={S:.5f} (1/chi_KH={ichi:.4f}), qEA={qEA:.4f}, DW={DW:.5f}, "
              f"gap={gap:.5f}, c0_exact={c0_ex:.5f}, (2/9)aSK*DW={slope_ex:.5f}, C_bulk(0.02)={C_b:.4f}, ln(J_GD2/w)~{ln_Jw:.1f}")
        last_ichi_kh = ichi; last_gap_kh = gap
    assert 3.62 < last_ichi_kh < 3.76 and last_gap_kh > 0.45
    print("  Verified 1/chi_0 (~2.55) != 1/chi_KH (~3.65-3.68, >40% separation) & strictly positive DW gap OK")

    print("  Table 4 stiffness-interval diagram at h=0, alpha=0:")
    jmax_map = {r: jm for (r, jm) in [f.result() for f in f_jm]}
    jgd1_map = {}
    for f in f_j1:
        r, j1, qEA, lr = f.result()
        jgd1_map[r] = j1
        jm_str = f", J_max/km={jmax_map[r]:.4f}" if r in jmax_map else ""
        print(f"    r={r:5.1f}: J_GD1/km={j1:.4f}{jm_str}, qEA={qEA:.3e}, lamR={lr:+.4f} OK")
    assert jgd1_map[1.2] > jgd1_map[2.0] > jgd1_map[3.0] < jgd1_map[5.0] < jgd1_map[10.0] < jgd1_map[50.0]

    print("  K-convergence audit of Lambda_edge at r=1.5 (kmin=0.1, kmax=0.15, alpha=0):")
    au_res = [f.result() for f in f_au]
    for J_val, K, Ny, esk, S, gap, Lam, DW in au_res:
        tag = "exact-SK-tail" if esk else "const-g-tail "
        print(f"    J={J_val:4.2f} (J/w={J_val/0.05:5.1f}), K={K:2d} ({tag}): S={S:.5f}>0.15, gap={gap:.5f}>0, Lambda_edge={Lam:+.5f}, DW={DW:.5f}")
    # Verify finite-K artifact flips sign from negative (K=22 const-g) to positive (K=48 const-g & exact-SK-tail),
    # and exact-SK-tail Lambda_edge stays strictly positive and decreases monotonically with J/w!
    assert au_res[0][6] < -0.5 and au_res[1][6] > 0.1
    assert au_res[2][6] > au_res[3][6] > au_res[4][6] > 0.6
    assert au_res[2][5] > 0.15 and au_res[3][5] > 0.90 and au_res[4][5] > 2.00
    print("  Verified finite-K sign-flip artifact vs positive continuum gapped DIAG-RSB (Lambda > 0, gap > 0) OK")

    # 5d. Independent finite-N (N=140, 6 samples) L-BFGS + exact Hessian eigh check of gap re-opening & a_min = 3S - 2kmax
    def sample_stats(kmin, kmax, J, N=140, nsamp=6):
        vals = []
        for s in range(nsamp):
            rng = np.random.default_rng(441500 + int(J * 1000) * 31 + s)
            kappa = kmin + (kmax - kmin) * rng.uniform(0.0, 1.0, N) if kmax > kmin else np.full(N, kmin)
            M = rng.normal(0.0, J / np.sqrt(N), (N, N))
            Jmat = np.triu(M, 1); Jmat = Jmat + Jmat.T
            def fg(x):
                Jx = Jmat @ x; x2 = x * x
                return (np.sum(x2 * x2 / 24.0 + 0.5 * kappa * x2) + 0.5 * np.dot(x, Jx),
                        x2 * x / 6.0 + kappa * x + Jx)
            best_E, best_x = np.inf, None
            for _ in range(2):
                res = minimize(fg, rng.normal(0.0, max(0.3, np.sqrt(J)), N), jac=True, method="L-BFGS-B",
                               options={"gtol": 1e-9, "ftol": 1e-13, "maxiter": 600})
                if res.fun < best_E:
                    best_E, best_x = res.fun, res.x
            a = kappa + 0.5 * best_x**2
            H = Jmat.copy(); np.fill_diagonal(H, a)
            evals = eigh(H, eigvals_only=True)
            S_mat = (J * J / N) * np.sum(1.0 / np.maximum(evals, 1e-7))
            vals.append((evals[0], S_mat, np.min(a)))
        return np.mean(vals, axis=0)

    lm_lo, S_lo, am_lo = sample_stats(0.1, 0.2, 0.12)
    lm_hi, S_hi, am_hi = sample_stats(0.1, 0.2, 0.90)
    pred_am_hi = 3.0 * S_hi - 2.0 * 0.2
    assert S_lo < 0.10 and S_hi > 0.20 and lm_hi > 15.0 * lm_lo and abs(am_hi - pred_am_hi) / am_hi < 0.12
    print(f"  Finite-N (N=140, r=2): J=0.12 -> S={S_lo:.4f}<0.10, lam_min={lm_lo:.4f}; "
          f"J=0.90 -> S={S_hi:.4f}>0.20, lam_min={lm_hi:.4f} (gap!), a_min={am_hi:.4f} vs 3S-2kM={pred_am_hi:.4f} OK")


def main():
    t0 = time.time()
    print("=" * 80)
    print(f"PC-004415 INDEPENDENT VERIFICATION SUITE (Pure Python + NumPy + SciPy, {MAX_WORKERS} workers)")
    print("=" * 80)
    with ProcessPoolExecutor(max_workers=MAX_WORKERS) as pool:
        for name, fn, use_pool in [
            ("Suite 1", run_suite_1, True),
            ("Suite 2", run_suite_2, True),
            ("Suite 3", run_suite_3, False),
            ("Suite 4", run_suite_4, True),
            ("Suite 5", run_suite_5, True),
        ]:
            ts = time.time()
            fn(pool) if use_pool else fn()
            print(f"  [elapsed: {time.time() - ts:.1f}s]", flush=True)
    dt = time.time() - t0
    print("\n" + "=" * 80)
    print(f"ALL 5 VERIFICATION SUITES PASSED ({dt:.1f}s)")
    print("=" * 80)
    return 0


if __name__ == "__main__":
    sys.exit(main())
