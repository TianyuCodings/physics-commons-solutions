#!/usr/bin/env python3
"""Self-contained independent verification suite for PC-004415:
Location, Structure, and Global Phase Diagram of the Hessian Spectral-Edge
Transition (Lambda = 0) Inside the Zero-Temperature KHGPS Glass Phase.

Requirements: Python 3 stdlib + numpy + scipy ONLY (no numba, no network, no compiler).
Target runtime: < 3 minutes on a single core (exits with code 0 on all checks passing).

Suites:
  [Suite 1] Literature RS benchmarks (arXiv:2012.11558, arXiv:2611.27564), exact RS
            special points, and exact alpha > 1/2 corner slope discontinuity at (J_sp, h_sp).
  [Suite 2] Self-organized fractional pseudogap (c_*(alpha), theta_*(alpha), nu_fRSB(alpha))
            from exact 1D Sturm-Liouville + 1D m=1 boundary-layer reduction, verifying
            exact theta_0'(0), nu_fRSB(-1^+) = 1.095 > 1, and critical VDoS shift.
  [Suite 3] PDE validation against exact 15-digit Hopf-Cole solutions (both single-well
            m >= 0 and double-well m < 0), Crank-Nicolson Nyquist sawtooth diagnostic,
            and exact dimensional scale invariance.
  [Suite 4] Exact-tail L-stable full-RSB glass-phase transition line: non-monotonic
            J_end(alpha, r=10) across alpha in [-0.75, 0.60] (including -1 < alpha <= -1/2),
            converged finite-field curves (J_GD(h), h) for alpha = 0.60, 0.00, and -0.60.
  [Suite 5] Global double-well phase diagram (J^2 chi > kappa_max): separation of pure-quartic
            universal constants 1/chi_0 != 1/chi_KH, gap re-opening (J_max), gapped DIAG-RSB
            strip, re-entrant gapped GOE-RSB transition (J_{GD,2}), and direct finite-N
            L-BFGS ground-state + exact Hessian verification.
"""
from __future__ import annotations

import os
import sys
import time

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import numpy as np
from scipy.linalg import eigh, eigh_tridiagonal, solve_banded
from scipy.optimize import brentq, minimize
from scipy.special import erf, gamma as gamma_fn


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


_GL6_X, _GL6_W = np.polynomial.legendre.leggauss(6)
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
# PART 1: EXACT REPLICA-SYMMETRIC (RS) SOLVER
# ============================================================================

def exact_rs_eval(alpha: float, J: float, h: float, q: float, mmin: float, w: float = 0.9, Nm: int = 56):
    dk, wm = make_m_quadrature(w, alpha, Nm)
    m = mmin + dk
    sig = J * np.sqrt(max(q, 0.0))
    if sig < 1e-30:
        H = np.array([h])
        wH = np.array([1.0])
    else:
        z0 = -h / sig
        pts = [-9.5, 9.5]
        if abs(z0) < 9.0:
            for d in [0.0, 1e-10, 1e-7, 1e-5, 3e-4, 5e-3, 5e-2, 0.3, 1.5, 4.0]:
                if -9.5 < z0 + d < 9.5:
                    pts.append(z0 + d)
                if d > 0 and -9.5 < z0 - d < 9.5:
                    pts.append(z0 - d)
        else:
            pts.extend([-4.5, -2.0, -0.5, 0.5, 2.0, 4.5])
        pts = np.array(sorted(set(pts)))
        keep = np.concatenate([[True], np.diff(pts) > 1e-13])
        pts = pts[keep]
        a, b = pts[:-1], pts[1:]
        half = 0.5 * (b - a)
        mid = 0.5 * (a + b)
        z = (mid[:, None] + half[:, None] * _GL6_X[None, :]).ravel()
        wH = (half[:, None] * _GL6_W[None, :]).ravel() * np.exp(-0.5 * z * z) / np.sqrt(2.0 * np.pi)
        H = h + sig * z

    X = solve_x_star(m[:, None], H[None, :])
    x2h = 0.5 * X * X
    curv = m[:, None] + x2h
    curv_e = dk[:, None] + x2h
    qn = float(np.sum(wm * ((X * X) @ wH)))
    chi = float(np.sum(wm * ((1.0 / curv) @ wH)))
    I2 = float(np.sum(wm * ((1.0 / (curv * curv)) @ wH)))
    I2e = float(np.sum(wm * ((1.0 / np.maximum(curv_e * curv_e, 1e-300)) @ wH)))
    return qn, chi, I2, I2e


def solve_rs_m0(alpha: float, kmin: float, w: float, h: float, J_init=None, q_init=None, Nm: int = 56):
    J = J_init if J_init is not None else np.sqrt(kmin)
    q = q_init if q_init is not None else max(1e-14, h**1.3)
    for _ in range(85):
        qn, chi, I2, _ = exact_rs_eval(alpha, J, h, q, 0.0, w=w, Nm=Nm)
        Jn = np.sqrt(kmin / chi)
        rel = abs(Jn - J) / J + (abs(qn - q) / max(q, 1e-30) if h > 0 else 0.0)
        J = 0.3 * J + 0.7 * Jn
        q = np.sqrt(q * max(qn, 1e-300)) if h > 0 else 0.0
        if rel < 1e-12:
            break
    qn, chi, I2, _ = exact_rs_eval(alpha, J, h, q, 0.0, w=w, Nm=Nm)
    return J, q, 1.0 - J * J * I2


def find_rs_special_point(alpha: float, kmin: float = 0.1, kmax: float = 1.0, Nm: int = 56):
    w = kmax - kmin
    state = [None, None]
    def f(lh):
        J, q, lr = solve_rs_m0(alpha, kmin, w, np.exp(lh), state[0], state[1], Nm=Nm)
        state[0], state[1] = J, q
        return lr
    lh = brentq(f, -15.0, 2.0, xtol=1e-11)
    h_sp = float(np.exp(lh))
    J_sp, q_sp, _ = solve_rs_m0(alpha, kmin, w, h_sp, state[0], state[1], Nm=Nm)
    return J_sp, h_sp, q_sp


def find_rs_Jc_h0(alpha: float, kmin: float = 0.1, kmax: float = 1.0, Nm: int = 56):
    w = kmax - kmin
    dk, wm = make_m_quadrature(w, alpha, Nm)
    def eval_m(mm):
        d = mm + dk
        return float(np.sum(wm / d)), float(np.sum(wm / (d * d)))
    ch0, i20 = eval_m(1e-14)
    if 1e-14 + ch0 / i20 >= kmin:
        return np.sqrt(kmin * alpha * w / (alpha + 1.0))
    mm = brentq(lambda m: m + eval_m(m)[0] / eval_m(m)[1] - kmin, 1e-14, kmin, xtol=1e-12)
    _, i2 = eval_m(mm)
    return 1.0 / np.sqrt(i2)


def solve_rs_lam0_at_mmin(alpha: float, kmin: float, w: float, mmin: float,
                          J_init: float, h_init: float, q_init: float, Nm: int = 56):
    S_tgt = kmin - mmin
    def solve_Jq(h):
        J, q = J_init, q_init
        for _ in range(85):
            qn, chi, _, _ = exact_rs_eval(alpha, J, h, q, mmin, w=w, Nm=Nm)
            Jn = np.sqrt(S_tgt / chi)
            rel = abs(Jn - J) / J + abs(qn - q) / max(q, 1e-30)
            J = 0.3 * J + 0.7 * Jn
            q = np.sqrt(q * max(qn, 1e-300))
            if rel < 1e-12:
                break
        qn, chi, _, I2e = exact_rs_eval(alpha, J, h, q, mmin, w=w, Nm=Nm)
        return J, q, 1.0 - J * J * I2e

    h_lo = h_init * 1.0000001
    h_hi = h_init * 1.15
    while solve_Jq(h_hi)[2] < 0.0:
        h_hi *= 2.0
    if solve_Jq(h_lo)[2] > 0.0:
        h_hi = h_lo
        h_lo = h_init * 0.5
    h_sol = brentq(lambda h: solve_Jq(h)[2], h_lo, h_hi, xtol=1e-14, rtol=1e-12)
    J_sol, q_sol, _ = solve_Jq(h_sol)
    return J_sol, h_sol, q_sol


# ============================================================================
# PART 2: EXACT 1D+1D SELF-SIMILAR PSEUDOGAP SOLVER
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
        sub = -dt_p * cL
        sup = -dt_p * cR
        rhs = M.copy()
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

    intM = np.zeros(Ns)
    intM[0] = 0.5 * s[0] * M[0]
    intM[1:] = intM[0] + np.cumsum(0.5 * dc * (M[:-1] + M[1:]))
    logw = -0.25 * s**2 - 2.0 * c * intM
    logw_f = (1.0 - w_r) * logw[:-1] + w_r * logw[1:]
    off = -np.exp(logw_f - 0.5 * (logw[:-1] + logw[1:])) / (dc * np.sqrt(ds[:-1] * ds[1:]))
    diag_H = 2.0 * c * Mp.copy()
    diag_H[:-1] += np.exp(logw_f - logw[:-1]) / (dc * ds[:-1])
    diag_H[1:] += np.exp(logw_f - logw[1:]) / (dc * ds[1:])
    evals, _ = eigh_tridiagonal(diag_H, off, select="i", select_range=(0, 0))
    theta0 = float(2.0 * evals[0])

    # Riccati backward integration for Phi_0(s) normalized as Phi_0(s) ~ s^{theta0}
    r = np.zeros(Ns)
    r[-1] = theta0 / s[-1]
    for i in range(Ns - 2, -1, -1):
        h = dc[i]
        a1 = 0.5 * s[i + 1] + 2.0 * c * M[i + 1]
        b1 = 0.5 * theta0 - 2.0 * c * Mp[i + 1]
        F1 = a1 * r[i + 1] - r[i + 1]**2 - b1
        a0 = 0.5 * s[i] + 2.0 * c * M[i]
        b0 = 0.5 * theta0 - 2.0 * c * Mp[i]
        qa = 0.5 * h
        qb = -(1.0 + 0.5 * h * a0)
        qc = r[i + 1] - 0.5 * h * F1 + 0.5 * h * b0
        r[i] = (-qb - np.sqrt(max(qb * qb - 4.0 * qa * qc, 0.0))) / (2.0 * qa)

    logPhi = np.zeros(Ns)
    logPhi[0] = 0.5 * s[0] * r[0]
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


def eval_R_2d(c: float, alphas: np.ndarray, Ns: int = 260, S_max: float = 18.0, Ku: int = 140, u_max: float = 4.0):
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
            sub = -dsig * cL
            sup = -dsig * cR
            rhs = M_cur.copy()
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
    return R_out, theta0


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
            sub = -dt_s * cL
            sup = -dt_s * cR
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
                           a_sinh: float = 5.5, p_q: float = 2.5, max_it: int = 110):
    w = kmax - kmin
    s = 1.0 - (1.0 - np.arange(K + 1) / K)**p_q
    J = J_init
    q0 = 0.0 if h == 0.0 else q0_init
    qEA = qEA_init
    p_tail = 2.0 / 3.0 if alpha <= 0.5 else max(0.15, (5.0 - 2.0 * alpha) / 6.0)
    t_mid = 0.5 * J * J * max(qEA - q0, 1e-10) * (1.0 - 0.5 * (s[:-1] + s[1:]))
    gm = 0.03 * t_mid**(-p_tail)
    gm[K - 1] = 0.03 * (0.5 * J * J * max(qEA - q0, 1e-10) * (1.0 - s[K - 1]))**(-p_tail)

    def run_stage(L_half: float, nit: int):
        nonlocal J, q0, qEA, gm, p_tail
        solver = VectorizedFullRSB(w, alpha, h, Nm, Ny_half, L_half, a_sinh=a_sinh)
        out = None
        for it in range(nit):
            if h == 0.0:
                q0 = 0.0
            q = q0 + (qEA - q0) * s
            out = solver.run_pass(J, 0.0, q, gm, exact_tail=True, p_tail=p_tail)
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
            gnew[K - 1] = max(1e-8, gsd[K - 1])
            p_tail = 0.7 * p_tail + 0.3 * float(np.clip(p_est, 0.15, 0.85))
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
        out = solver.run_pass(J, 0.0, q, gm, exact_tail=True, p_tail=p_tail)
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

    def run_pass_dw(self, J: float, S_shift: float, q: np.ndarray, gm: np.ndarray, calc_edge: bool = False):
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
        for l in range(K, 0, -1):
            dt_tot = 0.5 * J * J * max(q[l] - q[l - 1], 0.0)
            g = gm[l - 1]
            if l == K:
                Mc = M_all[l].copy()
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
                g = gm[l]
                if l >= K - 3:
                    for j in range(4):
                        frac = (j + 0.5) / 4.0
                        P_cur = self._fp_ie(P_cur, dt_tot / 4.0, g, (1.0 - frac) * M_all[l] + frac * M_all[l + 1])
                else:
                    P_cur = self._fp_sdirk2(P_cur, dt_tot, g, M_all[l], M_all[l + 1])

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
                "a_min": a_min, "Lambda_edge": Lambda_edge, "lam_gap": lam_gap}


def solve_dw_point(kmin: float, kmax: float, alpha: float, J: float, S_init: float, qEA_init: float,
                   K: int = 32, Ny: int = 160, Nm: int = 28, a_sinh: float = 6.0, p_q: float = 2.5, max_it: int = 100):
    s = 1.0 - (1.0 - np.arange(K + 1) / K)**p_q
    S = S_init; qEA = qEA_init
    gm = 0.25 * (0.5 * J * J * qEA * (1.0 - 0.5 * (s[:-1] + s[1:])))**(-0.5)

    def stage(L_half, nit):
        nonlocal S, qEA, gm
        sv = DoubleWellFullRSB(kmin, kmax, alpha, Nm, Ny, L_half, a_sinh=a_sinh)
        for it in range(nit):
            q = qEA * s
            out = sv.run_pass_dw(J, S, q, gm, calc_edge=False)
            dqEA = out["B_l"][K] - qEA
            dS = out["S_out"] - S
            qEA = max(1e-8, qEA + 0.45 * dqEA)
            S = max(1e-8, S + 0.45 * dS)
            gsd = out["gam_sd"]
            gnew = np.zeros(K)
            for l in range(1, K - 1):
                gnew[l] = np.sqrt(max(1e-8, gsd[l]) * max(1e-8, gsd[l + 1]))
            gnew[0] = max(1e-8, gsd[1]) * np.sqrt(float(np.clip(gsd[1] / max(gsd[2], 1e-8), 0.2, 1.5)))
            p_est = float(np.clip(np.log(max(gsd[K - 1], 1e-8) / max(gsd[K - 2], 1e-8))
                                  / np.log((1.0 - s[K - 2]) / (1.0 - s[K - 1])), 0.2, 0.85))
            gnew[K - 1] = max(1e-8, gsd[K - 1]) * ((1.0 - s[K - 1]) / (1.0 - 0.5 * (s[K - 1] + 1.0)))**p_est
            for l in range(1, K):
                if gnew[l] < gnew[l - 1]:
                    gnew[l] = gnew[l - 1]
            err_g = float(np.max(np.abs(gnew - gm) / np.maximum(gm, 1e-8)))
            gm = np.exp(0.58 * np.log(gm) + 0.42 * np.log(np.maximum(gnew, 1e-8)))
            if abs(dqEA) < 1e-7 * qEA and abs(dS) < 1e-6 * S and err_g < 5e-4 and it > 20:
                break
        q = qEA * s
        out = sv.run_pass_dw(J, S, q, gm, calc_edge=True)
        out["J"] = J; out["S"] = S; out["qEA"] = qEA
        return out

    stage(7.5 * J * np.sqrt(qEA), 16)
    return stage(7.5 * J * np.sqrt(qEA), max_it)


# ============================================================================
# VERIFICATION SUITES
# ============================================================================

def run_suite_1():
    print("\n[Suite 1] Literature RS Benchmarks, Special Points & alpha > 1/2 Corner Jump")
    # 1a. Exact literature benchmarks (kmin=0.1, kmax=1.0, w=0.9)
    Jc0 = find_rs_Jc_h0(0.0, 0.1, 1.0)
    assert abs(Jc0 - 0.137138) < 1e-5, f"Jc0 mismatch: {Jc0}"
    print(f"  2012.11558 Fig. 2 (h=0, alpha=0):   J_c(0) = {Jc0:.6f} (paper: 0.137138) OK")
    for a, ref in [(0.0, 0.2273), (1.0, 0.2512), (2.0, 0.2642)]:
        Jc, _, _ = solve_rs_m0(a, 0.1, 0.9, 0.1975)
        assert abs(Jc - ref) < 1e-4, f"2611.27564 Fig. 2b mismatch for a={a}: {Jc}"
        print(f"  2611.27564 Fig. 2b (h=0.1975, a={a:.0f}): J_c    = {Jc:.6f} (paper: {ref:.4f})   OK")
    alpha0 = 0.9 / (0.9 - 0.1)
    Jstar = np.sqrt((alpha0 / (alpha0 + 1.0)) * 0.1 * 0.9)
    assert abs(alpha0 - 1.125) < 1e-12 and abs(Jstar - 0.218282) < 1e-5
    print(f"  2611.27564 Fig. 3 (alpha_0, J*):    ({alpha0:.3f}, {Jstar:.6f}) OK")

    # 1b. Exact special points and corner slope discontinuity for alpha > 1/2
    for a in [-0.25, 0.00, 0.60, 0.80]:
        J_sp, h_sp, q_sp = find_rs_special_point(a, 0.1, 1.0)
        dh = h_sp * 1e-4
        Jp, _, _ = solve_rs_m0(a, 0.1, 0.9, h_sp + dh, J_sp, q_sp)
        Jm, _, _ = solve_rs_m0(a, 0.1, 0.9, h_sp - dh, J_sp, q_sp)
        s_m0 = (Jp - Jm) / (2.0 * dh)
        if a > 0.5:
            m1 = 1e-6
            J1, h1, q1 = solve_rs_lam0_at_mmin(a, 0.1, 0.9, m1, J_sp, h_sp, q_sp)
            J2, h2, _ = solve_rs_lam0_at_mmin(a, 0.1, 0.9, 2.0 * m1, J1, h1, q1)
            s_rs = (J1 - J_sp) / (h1 - h_sp)
            lin_ratio = (h2 - h_sp) / (h1 - h_sp)
            assert s_rs < s_m0 - 0.4 and abs(lin_ratio - 2.0) < 0.05, f"Corner check failed at a={a}: {s_rs} vs {s_m0}, lin={lin_ratio}"
            print(f"  a={a:+5.2f}: J_sp={J_sp:.6f}, h_sp={h_sp:.4e} | (dJ/dh)_m0={s_m0:+.4f} vs (dJ/dh)_RS={s_rs:+.4f} (jump={s_rs-s_m0:+.4f}, lin={lin_ratio:.3f}) OK")
        else:
            print(f"  a={a:+5.2f}: J_sp={J_sp:.6f}, h_sp={h_sp:.4e} | (dJ/dh)_m0={s_m0:+.4f} (Lambda_RS=-inf for m_min>0) OK")


def run_suite_2():
    print("\n[Suite 2] Self-Organized Fractional Pseudogap (Discovery 1 & Refutation of alpha > -1/2 Cutoff)")
    theta1_exact = 4.0 * (6.0**(1.0 / 3.0)) * gamma_fn(7.0 / 6.0) / np.sqrt(np.pi)
    th_tiny = solve_mu0_1d(1e-4, Ns=360, S_max=20.0)["theta0"]
    rel_err = abs(th_tiny / 1e-4 - theta1_exact) / theta1_exact
    assert rel_err < 2e-3, f"theta_0'(0) mismatch: {rel_err}"
    print(f"  Exact theta_0'(0) = {theta1_exact:.6f}, numeric = {th_tiny/1e-4:.6f} (rel err {rel_err:.2e}) OK")

    # Exact mu = 0 (alpha -> -1^+) fixed point
    c_m1 = brentq(lambda c: solve_mu0_1d(c, Ns=360, S_max=20.0)["R0"] - c, 0.02, 0.14, xtol=1e-7)
    th_m1 = solve_mu0_1d(c_m1, Ns=360, S_max=20.0)["theta0"]
    nu_m1 = 0.5 + 1.5 * th_m1
    assert abs(c_m1 - 0.07935) < 3e-4 and abs(th_m1 - 0.3967) < 1e-3 and nu_m1 > 1.09
    print(f"  alpha -> -1^+: c_*={c_m1:.5f}, theta_*={th_m1:.5f}, nu_fRSB={nu_m1:.5f} > 1 (integrable!) OK")

    # 2D self-similar fixed points across alpha in [-0.75, +0.40]
    for alpha, c_ref, th_ref in [(-0.75, 0.0648, 0.3075), (-0.50, 0.0504, 0.2276),
                                 (-0.25, 0.0366, 0.1574), (0.00, 0.0234, 0.0963), (0.25, 0.0111, 0.0439)]:
        th_max = (1.0 - 2.0 * alpha) / 3.0
        c_hi = min(c_m1 * 1.01, brentq(lambda c: solve_mu0_1d(c, Ns=200, S_max=16.0)["theta0"] - th_max, 1e-5, 0.16, xtol=1e-5) * 0.995)
        c_star = brentq(lambda c: float(eval_R_2d(c, np.array([alpha]), Ns=220, S_max=18.0, Ku=120, u_max=3.8)[0][0]) - c,
                        1e-4, c_hi, xtol=5e-5)
        th_star = solve_mu0_1d(c_star, Ns=260, S_max=18.0)["theta0"]
        nu_frsb = 1.5 + alpha + 1.5 * th_star
        vdos = 1.0 + 2.0 / nu_frsb
        assert abs(c_star - c_ref) < 5e-4 and abs(th_star - th_ref) < 2e-3 and nu_frsb > 1.0
        print(f"  alpha={alpha:+5.2f}: c_*={c_star:.5f}, theta_*={th_star:.5f}, nu_fRSB={nu_frsb:.4f} (RS={1.5+alpha:.2f}), D(w)~w^{vdos:.4f} OK")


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
    out_dw = sv_dw.run_pass_dw(1.0, -m_dw, q_dw, np.full(20, g_dw))
    x_dw = solve_x_star_dw(m_dw, sv_dw.y)
    fK_dw = sv_dw.y * x_dw - x_dw**4 / 24.0 - 0.5 * m_dw * x_dw**2
    lp_dw = -sv_dw.y**2 / (4.0 * T_dw) + g_dw * fK_dw + np.log(sv_dw.dy)
    p_dw = np.exp(lp_dw - np.max(lp_dw)); p_dw /= np.sum(p_dw)
    chi_dw_ex = float(np.sum(p_dw / (m_dw + 0.5 * x_dw**2)))
    err_dw = abs(out_dw["chi"] - chi_dw_ex) / chi_dw_ex
    assert err_dw < 5e-4, f"Double-well Hopf-Cole err: {err_dw}"
    print(f"  Hopf-Cole double-well (m=-0.35, g=1.5): chi err = {err_dw:.2e} OK")

    # 3c. Crank-Nicolson Nyquist sawtooth diagnostic (explaining Issue #13611's +0.00038 bias)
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
        # C++ Crank-Nicolson scheme (ns=3 with theta=1,1,0.5 at l=K; CN elsewhere)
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


def run_suite_4():
    print("\n[Suite 4] Full-RSB Glass-Phase Line: Non-Monotonic J_end(alpha), alpha <= -1/2 & Finite-h Curves")
    # 4a. Non-monotonic J_end(alpha, r=10) across alpha in [-0.75, +0.60] (including alpha <= -1/2!)
    J_by_a = {}
    for a, J0, q0 in [(-0.75, 0.194, 0.67), (-0.50, 0.1676, 0.215), (-0.25, 0.1608, 0.0635),
                      (0.00, 0.1636, 0.0161), (0.60, 0.18952, 9.06e-5)]:
        o = solve_transition_point(0.1, 1.0, a, 0.0, J0, 0.0, q0, K=18, Ny_half=72, Nm=18, max_it=60)
        J_by_a[a] = o["J"]
        assert abs(o["lamR_l"][9]) < 3e-3, f"Unconverged lamR at a={a}: {o['lamR_l'][9]}"
        print(f"  h=0, a={a:+5.2f}: J_end={o['J']:.6f} (J/km={o['J']/0.1:.4f}), qEA={o['qEA']:.3e}, lamR(mid)={o['lamR_l'][9]:+.4f} OK")
    # Verify non-monotonicity: minimum near alpha = -0.25, and J_end(0) < 0.16375 (Issue #13611 CN bias)
    assert J_by_a[-0.75] > J_by_a[-0.50] > J_by_a[-0.25] < J_by_a[0.00] < J_by_a[0.60]
    assert 0.1631 < J_by_a[0.00] < 0.16372
    print("  Verified non-monotonic J_end(alpha) with minimum near alpha ~ -0.25 & existence for alpha <= -1/2 OK")

    # 4b. Converged finite-field curves (J_GD(h), h): alpha=0.60 (high h/h_sp), alpha=0.00, and NEW alpha=-0.60!
    Jsp6, hsp6, _ = find_rs_special_point(0.6, 0.1, 1.0)
    o6_85 = solve_transition_point(0.1, 1.0, 0.6, 0.85 * hsp6, 0.18957, 9.73e-5, 9.81e-5, K=16, Ny_half=64, Nm=16, max_it=65)
    assert abs(o6_85["lamR_l"][8]) < 3e-3 and J_by_a[0.60] < o6_85["J"] < Jsp6
    print(f"  a=+0.60, h=0.85 h_sp: J_GD={o6_85['J']:.6f} in ({J_by_a[0.60]:.6f}, {Jsp6:.6f}), lamR(mid)={o6_85['lamR_l'][8]:+.4f} OK")

    Jsp0, hsp0, _ = find_rs_special_point(0.0, 0.1, 1.0)
    o0_50 = solve_transition_point(0.1, 1.0, 0.0, 0.50 * hsp0, 0.1643, 0.0167, 0.0175, K=16, Ny_half=64, Nm=16, max_it=65)
    assert abs(o0_50["lamR_l"][8]) < 5e-3 and J_by_a[0.00] < o0_50["J"] < Jsp0
    print(f"  a= 0.00, h=0.50 h_sp: J_GD={o0_50['J']:.6f} in ({J_by_a[0.00]:.6f}, {Jsp0:.6f}), lamR(mid)={o0_50['lamR_l'][8]:+.4f} OK")

    # NEW regime alpha = -0.60 (h_sp = inf): finite-h glass-phase transition point!
    om6_h = solve_transition_point(0.1, 1.0, -0.60, 0.03, 0.1755, 0.235, 0.347, K=16, Ny_half=64, Nm=16, max_it=65)
    assert abs(om6_h["lamR_l"][8]) < 5e-3 and om6_h["J"] > 0.173
    print(f"  a=-0.60, h=0.03 (h_sp=inf): J_GD={om6_h['J']:.6f}, q0={om6_h['q0']:.3e}, qEA={om6_h['qEA']:.3e}, lamR(mid)={om6_h['lamR_l'][8]:+.4f} OK")


def run_suite_5():
    print("\n[Suite 5] Global Double-Well Phase Diagram (J^2 chi > kmax) & Independent Finite-N Check")
    # 5a. Pure-quartic universal constants: m = 0 (1/chi_0 ~ 2.55) vs double-well SK kappa = 0 (1/chi_KH ~ 3.65)
    K0, Ny0 = 48, 180
    sv0 = VectorizedFullRSB(0.0, 0.0, 0.0, 1, Ny0, 28.0, a_sinh=5.0)
    s0 = 1.0 - (1.0 - np.arange(K0 + 1) / K0)**2.5
    qEA0 = 7.09
    gm0 = 0.08 * (0.5 * qEA0 * (1.0 - 0.5 * (s0[:-1] + s0[1:])))**(-2.0 / 3.0)
    for it in range(65):
        q = qEA0 * s0
        o = sv0.run_pass(1.0, 0.0, q, gm0, rannacher_steps=6, exact_tail=False)
        qEA0 += 0.45 * (o["B_l"][K0] - qEA0)
        gsd = o["gam_sd"]; gn = np.zeros(K0)
        for l in range(1, K0 - 1):
            gn[l] = np.sqrt(max(1e-8, gsd[l]) * max(1e-8, gsd[l + 1]))
        gn[0] = gsd[1] * np.sqrt(float(np.clip(gsd[1] / gsd[2], 0.2, 1.5)))
        gn[K0 - 1] = gsd[K0 - 1] * ((1.0 - s0[K0 - 1]) / (1.0 - 0.5 * (s0[K0 - 1] + 1.0)))**(2.0 / 3.0)
        for l in range(1, K0):
            if gn[l] < gn[l - 1]:
                gn[l] = gn[l - 1]
        gm0 = np.exp(0.55 * np.log(gm0) + 0.45 * np.log(gn))
        if abs(o["B_l"][K0] - qEA0) < 1e-6 * qEA0 and it > 25:
            break
    inv_chi0 = 1.0 / o["chi"]
    res_kh = solve_dw_point(0.0, 0.0, 0.0, 1.0, 0.27, 9.5, K=32, Ny=160, Nm=1, a_sinh=6.0, p_q=2.5, max_it=80)
    inv_chi_kh = 1.0 / res_kh["chi"]
    print(f"  Pure-quartic m=0:  1/chi_0  = {inv_chi0:.4f}, qEA = {qEA0:.3f} (continuum extrap: 2.551, 7.110)")
    print(f"  Pure-quartic k=0:  1/chi_KH = {inv_chi_kh:.4f}, qEA = {res_kh['qEA']:.3f}, J2*Delta_DW={res_kh['J2_Delta_DW']:.4f}, gap={res_kh['lam_gap']:.4f}")
    assert 2.43 < inv_chi0 < 2.60 and 3.60 < inv_chi_kh < 3.82 and res_kh["lam_gap"] > 0.42
    print("  Verified 1/chi_0 != 1/chi_KH (43% separation) & strictly positive pure-quartic DW gap OK")

    # 5b. Direct 4-phase verification at r = 1.5 (k in [0.1, 0.15], alpha = 0, h = 0):
    #     J_mid = 0.85 -> gapped DIAG-RSB (S > 0.15, gap > 0, Lambda > 0)
    #     J_hi  = 2.60 -> re-entrant gapped GOE-RSB (S > 0.15, gap > 0, Lambda < 0)
    r_mid = solve_dw_point(0.1, 0.15, 0.0, 0.85, 0.254, 6.8, K=22, Ny=120, Nm=16, max_it=60)
    r_hi = solve_dw_point(0.1, 0.15, 0.0, 2.60, 0.716, 24.0, K=22, Ny=120, Nm=16, max_it=60)
    assert r_mid["S"] > 0.15 and r_mid["lam_gap"] > 0.10 and r_mid["Lambda_edge"] > 0.08
    assert r_hi["S"] > 0.15 and r_hi["lam_gap"] > 0.70 and r_hi["Lambda_edge"] < -0.50
    print(f"  r=1.5, J=0.85 (gapped DIAG-RSB):  S={r_mid['S']:.4f}>0.15, gap={r_mid['lam_gap']:.4f}>0, Lambda={r_mid['Lambda_edge']:+.4f}>0 OK")
    print(f"  r=1.5, J=2.60 (gapped GOE-RSB):   S={r_hi['S']:.4f}>0.15, gap={r_hi['lam_gap']:.4f}>0, Lambda={r_hi['Lambda_edge']:+.4f}<0 OK")

    # 5c. Independent finite-N (N=140, 6 samples) L-BFGS + exact Hessian eigh check of gap re-opening & a_min = 3S - 2kmax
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
    print("=" * 78)
    print("PC-004415 INDEPENDENT VERIFICATION SUITE (Pure Python + NumPy + SciPy)")
    print("=" * 78)
    for fn in [run_suite_1, run_suite_2, run_suite_3, run_suite_4, run_suite_5]:
        ts = time.time()
        fn()
        print(f"  [elapsed: {time.time() - ts:.1f}s]", flush=True)
    dt = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL 5 VERIFICATION SUITES PASSED ({dt:.1f}s)")
    print("=" * 78)
    return 0


if __name__ == "__main__":
    sys.exit(main())
