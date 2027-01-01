#!/usr/bin/env python3
"""Standalone verification script for Physics Commons PC-006483:
Leading-order bubble wall collision integrals for infrared power-enhanced
W^{+-}-exchange channels with full momentum-dependent HTL self-energies
and background-Higgs-field screening on the xSM benchmark BM:xSM2 (arXiv:2510.27691).

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network, no external files).
Reproduces every analytical identity, collision-rate table, benchmark wall speed, HTL+Higgs
shift Delta v_w (both Method 1 leading-power AGZ sum rule extending Ghiglieri & Laine
arXiv:1605.07720 Eqs. (3.17), (5.32), (5.33) and Method 2 full 5D AMY2 HTL), physical
mechanism ablation, WallGoMatrix v1.1.0 C-symmetry bug shift, headline range & c_M sign
check, spectral convergence check, and the lambda_hs = 0.72 baseline diagnostic
(spatial continuum convergence M=20..60, WallGo AUTO-truncation check, and standalone
reproduction of the WallGo v1.1.1 stale-grid warm-start bug) reported in SOLUTION.md.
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

import multiprocessing as mp
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy import integrate
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.linalg import solve as scipy_solve
from scipy.optimize import minimize, minimize_scalar, brentq, root, root_scalar
from scipy.sparse.linalg import gmres, LinearOperator

# =============================================================================
# 1. Analytical HTL Self-Energies & AGZ Sum Rule
#    (arXiv:1605.07720 Eqs. (3.4), (3.17), (5.27), (5.32), (5.33), App. B;
#     hep-ph/0204146 Eq. (17); arXiv:2505.05206 Eqs. (3.9)-(3.18))
# =============================================================================
def pi_T_htl(x, mD2):
    """Transverse retarded HTL self-energy Pi_T(q0/q) for spacelike |x| < 1."""
    L_re = 0.5 * np.log((1.0 + x) / (1.0 - x))
    L_im = -0.5 * np.pi
    re = mD2 * (0.5 * x**2 + 0.5 * x * (1.0 - x**2) * L_re)
    im = mD2 * (0.5 * x * (1.0 - x**2) * L_im)
    return re + 1j * im


def pi_E_htl(x, mD2):
    """Covariant electric retarded HTL self-energy Pi_E(q0/q) = (1-x^2) Pi_00(x) for |x| < 1."""
    L_re = 0.5 * np.log((1.0 + x) / (1.0 - x))
    L_im = -0.5 * np.pi
    re = mD2 * (1.0 - x**2) * (1.0 - x * L_re)
    im = mD2 * (1.0 - x**2) * (-x * L_im)
    return re + 1j * im


def agz_softW_factor(gw: float, mHiggs_over_T, m_mag_over_T: float,
                     include_higgs: bool = False, mW_reg_over_T=None):
    """Leading-power broken-phase HTL + Higgs-mass dimensionless soft-W factor.
    Applies and extends Ghiglieri & Laine (arXiv:1605.07720 Eqs. (3.17), (5.32), (5.33))
    across the bubble wall down to h(z) = 0 via separate transverse/electric AGZ sum rules
    (hep-ph/0204146 Eq. (17)) with magnetic screening m_mag = c_M g_w^2 T.
    Returns (I_HTL, I_const, I_T, I_E) where:
      C_a^{P,HTL}[delta f](p1, z) = (gw^2 p1 T / 8pi) * I_HTL(z) * sum_b M_{ab} delta f^b(p1, z).
    """
    mD2 = ((11.0 / 6.0) if include_higgs else (5.0 / 3.0)) * gw**2
    mW_reg2 = (11.0 / 12.0) * gw**2 if mW_reg_over_T is None else float(mW_reg_over_T) ** 2
    mH2 = np.asarray(mHiggs_over_T, dtype=float) ** 2
    mm2 = float(m_mag_over_T) ** 2
    mT2 = mH2 + mm2
    I_T = np.log(1.0 + mD2 / (3.0 * mT2))
    I_E = np.log((mH2 + mD2) / (mH2 + mD2 / 3.0))
    return I_T + I_E, mD2 / mW_reg2, I_T, I_E


def gamma_htl_2d(p1: float, mW: float, mD: float) -> float:
    """Full 2D (q0, q) HTL spectral integral (arXiv:1605.07720 Eq. (5.27)) normalized by (gw^2 p1 T / 8pi)."""
    mW2 = mW * mW
    mD2 = mD * mD
    qs = np.sqrt(mW2 + mD2)

    def inner_q(x):
        qmax = 2.0 * p1 / (1.0 + x)
        if x < -1e-6:
            qmax = min(qmax, 50.0 / abs(x))
        pT = pi_T_htl(x, mD2)
        pE = pi_E_htl(x, mD2)
        omx2 = 1.0 - x * x
        pts = [pt for pt in (0.05 * qs, 0.2 * qs, qs, 4.0 * qs, 15.0 * qs) if pt < qmax]

        def fq(q):
            q0 = x * q
            Q2 = omx2 * q * q
            if abs(q0) < 1e-6:
                stat = 1.0 / q0 + 0.5 - 1.0 / (np.exp(p1) + 1.0)
            else:
                nb = 0.0 if q0 > 100.0 else (-1.0 if q0 < -100.0 else 1.0 / np.expm1(q0))
                argf = p1 - q0
                nf = 0.0 if argf > 100.0 else (1.0 if argf < -100.0 else 1.0 / (np.exp(argf) + 1.0))
                stat = 1.0 + nb - nf
            rhoT = np.imag(1.0 / (Q2 + mW2 + pT))
            rhoE = np.imag(1.0 / (Q2 + mW2 + pE))
            bracket = 0.25 * omx2 * ((q0 - 2.0 * p1) ** 2 - q * q) * (rhoT - rhoE) + 0.5 * Q2 * rhoT
            return (2.0 / (np.pi * p1 * p1)) * q * q * stat * bracket

        val, _ = integrate.quad(fq, 0.0, qmax, points=pts, epsabs=1e-10, epsrel=1e-6, limit=150)
        return val

    res_pos, _ = integrate.quad(inner_q, 1e-6, 1.0 - 1e-6, epsabs=1e-7, epsrel=1e-5, limit=80)
    res_neg, _ = integrate.quad(inner_q, -1.0 + 1e-5, -1e-6, epsabs=1e-7, epsrel=1e-5, limit=80)
    return float(res_pos + res_neg)


# =============================================================================
# 2. On-Shell xSM Effective Potential & WallGo Hydrodynamics (arXiv:2411.04970 Eqs. (6.1)-(6.3))
# =============================================================================
_GL_X, _GL_W = np.polynomial.legendre.leggauss(64)
_GL_X01 = 0.5 * (_GL_X + 1.0)
_GL_W01 = 0.5 * _GL_W


def _jb_exact(y2: float) -> float:
    if y2 >= 0.0:
        x = np.concatenate([3.0 * _GL_X01, 3.0 + 42.0 * _GL_X01])
        w = np.concatenate([3.0 * _GL_W01, 42.0 * _GL_W01])
        om = np.sqrt(x * x + y2)
        om_c = np.minimum(om, 50.0)
        val = np.where(om < 50.0, x * x * np.log(-np.expm1(-om_c)), 0.0)
        return float(np.sum(w * val))
    a = np.sqrt(-y2)
    pts = [0.0]
    k = 1
    while 2.0 * np.pi * k < a:
        pts.append(2.0 * np.pi * k)
        k += 1
    pts.append(a)
    v1 = 0.0
    for i in range(len(pts) - 1):
        ua, ub = pts[i], pts[i + 1]
        u = ua + (ub - ua) * _GL_X01
        w = (ub - ua) * _GL_W01
        s = np.maximum(np.abs(np.sin(0.5 * u)), 1e-300)
        v1 += float(np.sum(w * u * np.sqrt(np.maximum(0.0, a * a - u * u)) * np.log(2.0 * s)))
    t = np.concatenate([3.0 * _GL_X01, 3.0 + 42.0 * _GL_X01])
    wt = np.concatenate([3.0 * _GL_W01, 42.0 * _GL_W01])
    v2 = float(np.sum(wt * np.sqrt(a * a + t * t) * t * np.log(-np.expm1(-t))))
    return v1 + v2


def _jf_exact(y2: float) -> float:
    if y2 >= 0.0:
        x = np.concatenate([3.0 * _GL_X01, 3.0 + 42.0 * _GL_X01])
        w = np.concatenate([3.0 * _GL_W01, 42.0 * _GL_W01])
        om = np.sqrt(x * x + y2)
        om_c = np.minimum(om, 50.0)
        val = np.where(om < 50.0, -x * x * np.log1p(np.exp(-om_c)), 0.0)
        return float(np.sum(w * val))
    a = np.sqrt(-y2)
    pts = [0.0]
    k = 0
    while (2 * k + 1) * np.pi < a:
        pts.append((2 * k + 1) * np.pi)
        k += 1
    pts.append(a)
    v1 = 0.0
    for i in range(len(pts) - 1):
        ua, ub = pts[i], pts[i + 1]
        u = ua + (ub - ua) * _GL_X01
        w = (ub - ua) * _GL_W01
        c = np.maximum(np.abs(np.cos(0.5 * u)), 1e-300)
        v1 += float(np.sum(-w * u * np.sqrt(np.maximum(0.0, a * a - u * u)) * np.log(2.0 * c)))
    t = np.concatenate([3.0 * _GL_X01, 3.0 + 42.0 * _GL_X01])
    wt = np.concatenate([3.0 * _GL_W01, 42.0 * _GL_W01])
    v2 = float(np.sum(-wt * np.sqrt(a * a + t * t) * t * np.log1p(np.exp(-t))))
    return v1 + v2


class ThermalIntegrals:
    def __init__(self):
        y_neg = -np.geomspace(1e-6, 4.841234281, 80)[::-1]
        y_pos = np.concatenate([[0.0], np.geomspace(1e-6, 150.0, 160), np.geomspace(155.0, 1410.0, 40)])
        self.y_grid = np.concatenate([y_neg, y_pos])
        self._jb = CubicSpline(self.y_grid, np.array([_jb_exact(y) for y in self.y_grid]))
        self._jf = CubicSpline(self.y_grid, np.array([_jf_exact(y) for y in self.y_grid]))
        self._ymin, self._ymax = self.y_grid[0], self.y_grid[-1]

    def Jb(self, y2):
        y2_arr = np.asarray(y2, dtype=float)
        return np.where(y2_arr > self._ymax, 0.0, self._jb(np.clip(y2_arr, self._ymin, self._ymax)))

    def Jf(self, y2):
        y2_arr = np.asarray(y2, dtype=float)
        return np.where(y2_arr > self._ymax, 0.0, self._jf(np.clip(y2_arr, self._ymin, self._ymax)))


_INTEGRALS = None


def get_integrals():
    global _INTEGRALS
    if _INTEGRALS is None:
        _INTEGRALS = ThermalIntegrals()
    return _INTEGRALS


class XSMModel:
    """Z2-symmetric singlet extension of the SM (arXiv:2411.04970 Eqs. (6.1)-(6.3), arXiv:2510.27691)."""
    def __init__(self, ms: float, lhs: float, ls: float = 1.0,
                 v0: float = 246.0, mh: float = 125.0, mW: float = 80.379,
                 mZ: float = 91.1876, mt: float = 173.0, g3: float = 1.2279920495357861,
                 g_tilde: float = 83.25):
        self.ms, self.lhs, self.ls = float(ms), float(lhs), float(ls)
        self.v0, self.mh, self.mW, self.mZ, self.mt = float(v0), float(mh), float(mW), float(mZ), float(mt)
        self.g3, self.g_tilde = float(g3), float(g_tilde)
        self.integrals = get_integrals()
        self.lh = 0.5 * mh**2 / v0**2
        self.muh2 = -self.lh * v0**2
        self.mus2 = ms**2 - 0.5 * lhs * v0**2
        self.g2 = 2.0 * mW / v0
        self.g1 = self.g2 * np.sqrt((mZ / mW) ** 2 - 1.0)
        self.yt = np.sqrt(2.0) * mt / v0
        self.mbar_b = np.array([min(mh, ms) ** 2, max(mh, ms) ** 2, mh**2, mW**2, mZ**2])
        self.nb = np.array([1.0, 1.0, 3.0, 6.0, 3.0])
        self.mbar_f = np.array([mt**2])
        self.nf = np.array([12.0])

    def V(self, h, s, T):
        h, s, T = np.broadcast_arrays(np.asarray(h, dtype=float), np.asarray(s, dtype=float), np.asarray(T, dtype=float))
        V0 = 0.5 * self.muh2 * h**2 + 0.25 * self.lh * h**4 + 0.5 * self.mus2 * s**2 + 0.25 * self.ls * s**4 + 0.25 * self.lhs * h**2 * s**2
        m00 = self.muh2 + 3.0 * self.lh * h**2 + 0.5 * self.lhs * s**2
        m11 = self.mus2 + 3.0 * self.ls * s**2 + 0.5 * self.lhs * h**2
        m01 = self.lhs * h * s
        disc = np.sqrt((m00 - m11) ** 2 + 4.0 * m01**2)
        m1, m2 = 0.5 * (m00 + m11 - disc), 0.5 * (m00 + m11 + disc)
        mG = self.muh2 + self.lh * h**2 + 0.5 * self.lhs * s**2
        mW2 = 0.25 * self.g2**2 * h**2
        mZ2 = 0.25 * (self.g2**2 + self.g1**2) * h**2
        mt2 = 0.5 * self.yt**2 * h**2
        mb2 = np.stack([m1, m2, mG, mW2, mZ2], axis=-1)
        mf2 = mt2[..., None]

        a_b = np.abs(mb2)
        lg_b = np.where(a_b > 1e-30, np.log(np.maximum(a_b, 1e-30) / self.mbar_b), 0.0)
        lin_b = 2.0 * mb2 * self.mbar_b
        lin_b[..., 2] = 0.0
        vcw_b = np.sum(self.nb * (mb2**2 * (lg_b - 1.5) + lin_b), axis=-1)

        a_f = np.abs(mf2)
        lg_f = np.where(a_f > 1e-30, np.log(np.maximum(a_f, 1e-30) / self.mbar_f), 0.0)
        vcw_f = np.sum(self.nf * (mf2**2 * (lg_f - 1.5) + 2.0 * mf2 * self.mbar_f), axis=-1)
        VCW = (vcw_b - vcw_f) / (64.0 * np.pi**2)

        T2 = T[..., None] ** 2
        VT = (T**4 / (2.0 * np.pi**2)) * (
            np.sum(self.nb * self.integrals.Jb(mb2 / T2), axis=-1) + np.sum(self.nf * self.integrals.Jf(mf2 / T2), axis=-1)
        ) - self.g_tilde * np.pi**2 * T**4 / 90.0
        res = V0 + VCW + VT
        return float(res) if res.ndim == 0 else res

    def dV_dT(self, h, s, T, dT=1e-3):
        return (self.V(h, s, T + dT) - self.V(h, s, T - dT)) / (2.0 * dT)

    def grad_V(self, h, s, T, dh=1e-3, ds=1e-3):
        return (self.V(h + dh, s, T) - self.V(h - dh, s, T)) / (2.0 * dh), (self.V(h, s + ds, T) - self.V(h, s - ds, T)) / (2.0 * ds)

    def min_highT(self, T: float):
        res = minimize_scalar(lambda s: self.V(0.0, s, T), bounds=(1e-3, 400.0), method="bounded", options={"xatol": 1e-11})
        return float(res.x), float(res.fun)

    def min_lowT(self, T: float):
        res = minimize_scalar(lambda h: self.V(h, 0.0, T), bounds=(1e-3, 400.0), method="bounded", options={"xatol": 1e-11})
        return float(res.x), float(res.fun)

    def find_Tc(self, Tmin=40.0, Tmax=180.0):
        return float(brentq(lambda T: self.min_lowT(T)[1] - self.min_highT(T)[1], Tmin, Tmax, xtol=1e-9))


def gamma_sq(v):
    return 1.0 / (1.0 - v * v)


def boost_vel(v1, v2):
    return (v1 - v2) / (1.0 - v1 * v2)


class XSMThermodynamics:
    def __init__(self, model: XSMModel, Tn: float, Tmin_fac=0.6, Tmax_fac=1.4, n_pts=90):
        self.model = model
        self.Tn = float(Tn)
        T_lo, T_hi = max(15.0, Tmin_fac * Tn), Tmax_fac * Tn

        def trace_phase(kind):
            Ts = np.linspace(T_lo, T_hi, n_pts)
            Tv, fv, vv = [], [], []
            for T in Ts:
                vev, fval = model.min_highT(T) if kind == "high" else model.min_lowT(T)
                if vev > 1.0:
                    fp, fm = (model.V(0.0, vev + 0.5, T), model.V(0.0, vev - 0.5, T)) if kind == "high" else (model.V(vev + 0.5, 0.0, T), model.V(vev - 0.5, 0.0, T))
                    if fp > fval and fm > fval:
                        Tv.append(T); fv.append(fval); vv.append(vev)
            Ta = np.array(Tv)
            return Ta[0], Ta[-1], CubicSpline(Ta, fv), CubicSpline(Ta, vv)

        self.TminH, self.TmaxH, self._fH, self._vH = trace_phase("high")
        self.TminL, self.TmaxL, self._fL, self._vL = trace_phase("low")
        self._extrap_H_lo = self._fit_extrap("high", self.TminH)
        self._extrap_H_hi = self._fit_extrap("high", self.TmaxH)
        self._extrap_L_lo = self._fit_extrap("low", self.TminL)
        self._extrap_L_hi = self._fit_extrap("low", self.TmaxL)
        pH, wH, eH, cs2H = self.thermo_high(Tn)
        pL, wL, eL, cs2L = self.thermo_low(Tn)
        self.cb2, self.cs2 = cs2L, cs2H
        self.alpha_n = float(((eH - eL) - (pH - pL) / cs2L) / (3.0 * wH))

    def _fit_extrap(self, kind, T0):
        sp = self._fH if kind == "high" else self._fL
        p0, dp0, d2p0 = -float(sp(T0)), -float(sp(T0, 1)), -float(sp(T0, 2))
        w0 = T0 * dp0
        cs2 = dp0 / (T0 * d2p0)
        mu = 1.0 + 1.0 / cs2
        a = 3.0 * w0 / (mu * (T0 ** mu))
        eps = (1.0 / 3.0) * a * (T0 ** mu) - p0
        return mu, a, eps

    def _eval_phase(self, kind, T):
        if kind == "high":
            Tmin, Tmax, sp, elo, ehi = self.TminH, self.TmaxH, self._fH, self._extrap_H_lo, self._extrap_H_hi
        else:
            Tmin, Tmax, sp, elo, ehi = self.TminL, self.TmaxL, self._fL, self._extrap_L_lo, self._extrap_L_hi
        if Tmin <= T <= Tmax:
            p, dp, d2p = -float(sp(T)), -float(sp(T, 1)), -float(sp(T, 2))
        else:
            mu, a, eps = elo if T < Tmin else ehi
            p = (1.0 / 3.0) * a * (T ** mu) - eps
            dp = (1.0 / 3.0) * a * mu * (T ** (mu - 1.0))
            d2p = (1.0 / 3.0) * a * mu * (mu - 1.0) * (T ** (mu - 2.0))
        w = T * dp
        return p, w, w - p, dp / (T * d2p), dp, d2p

    def thermo_high(self, T): return self._eval_phase("high", T)[:4]
    def thermo_low(self, T):  return self._eval_phase("low", T)[:4]
    def pH(self, T):  return self._eval_phase("high", T)[0]
    def wH(self, T):  return self._eval_phase("high", T)[1]
    def eH(self, T):  return self._eval_phase("high", T)[2]
    def cs2H(self, T): return self._eval_phase("high", T)[3]
    def pL(self, T):  return self._eval_phase("low", T)[0]
    def eL(self, T):  return self._eval_phase("low", T)[2]
    def cs2L(self, T): return self._eval_phase("low", T)[3]
    def dpL(self, T): return self._eval_phase("low", T)[4]
    def deL(self, T): return T * self._eval_phase("low", T)[5]
    def vev_high(self, T): return np.array([0.0, float(self._vH(np.clip(T, self.TminH, self.TmaxH)))])
    def vev_low(self, T):  return np.array([float(self._vL(np.clip(T, self.TminL, self.TmaxL))), 0.0])


class XSMHydrodynamics:
    def __init__(self, thermo: XSMThermodynamics, rtol=1e-7, atol=1e-10):
        self.th = thermo
        self.Tn = thermo.Tn
        self.Tmin, self.Tmax = 0.05 * self.Tn, 5.0 * self.Tn
        self.rtol, self.atol = rtol, atol
        self.vJ = self._find_vJ()
        self.vBracketLow = 1e-3
        self.vMin = max(self.vBracketLow, self._find_vMin())

    def _mapT(self, Tp, Tm):
        span, mid = self.Tmax - self.Tmin, 0.5 * (self.Tmax + self.Tmin)
        return [np.tan(np.pi / span * (Tp - mid)), np.tan(np.pi / span * (Tm - mid))]

    def _unmapT(self, u):
        span, mid = self.Tmax - self.Tmin, 0.5 * (self.Tmax + self.Tmin)
        return [np.arctan(u[0]) * span / np.pi + mid, np.arctan(u[1]) * span / np.pi + mid]

    def _find_vJ(self):
        pH, eH = self.th.pH(self.Tn), self.th.eH(self.Tn)
        def num(tm):
            pL, eL, dpL, deL = self.th.pL(tm), self.th.eL(tm), self.th.dpL(tm), self.th.deL(tm)
            n1, n2, d1, d2 = pH - pL, pH + eL, eH - eL, eH + pL
            return (-dpL)*n2*d1*d2 + n1*deL*d1*d2 - n1*n2*(-deL)*d2 - n1*n2*d1*dpL
        t1, t2 = self.Tn, min(2.0 * self.Tn, self.Tmax)
        while num(t1) * num(t2) > 0 and t2 < self.Tmax:
            t1, t2 = t2, min(t2 + self.Tn, self.Tmax)
        tmSol = brentq(num, self.Tn, t2, xtol=self.atol, rtol=self.rtol)
        pL, eL = self.th.pL(tmSol), self.th.eL(tmSol)
        return float(np.sqrt((pH - pL) * (pH + eL) / ((eH - eL) * (eH + pL))))

    def vpvm_vpovm(self, Tp, Tm):
        pH, eH, pL, eL = self.th.pH(Tp), self.th.eH(Tp), self.th.pL(Tm), self.th.eL(Tm)
        vpvm = (pH - pL) / (eH - eL) if abs(eH - eL) > 1e-30 else (pH - pL) * 1e50
        return vpvm, (eL + pH) / (eH + pL)

    def match_deflag_hyb(self, vw, vp=None):
        vmsq0 = min(vw * vw, self.th.cb2)
        Tm0 = self.Tn
        Tp0 = Tm0 * 0.5 * (1.0 + 1.0 / np.sqrt(1.0 - vmsq0)) if vp is None else 1.01 * self.Tn
        Tpm0 = [Tp0, Tm0]
        def eqs(u):
            Tp, Tm = self._unmapT(u)
            vmsq = min(vw * vw, self.th.cs2L(Tm))
            vpsq = (Tm * Tm - Tp * Tp * (1.0 - vmsq)) / (Tm * Tm) if vp is None else vp * vp
            vpvm, vpovm = self.vpvm_vpovm(Tp, Tm)
            c = (4.0 + (Tp / Tpm0[0]) ** 2 + (Tm / Tpm0[1]) ** 2) * (4.0 + (Tpm0[0] / Tp) ** 2 + (Tpm0[1] / Tm) ** 2)
            return [(vpvm * vpovm - vpsq) * c, (vpvm / vpovm - vmsq) * c]
        sol = root(eqs, self._mapT(*Tpm0), method="hybr", options={"xtol": self.atol})
        Tp, Tm = self._unmapT(sol.x)
        vm = np.sqrt(max(min(vw * vw, self.th.cs2L(Tm)), 0.0))
        if vp is None:
            arg = Tm * Tm - Tp * Tp * (1.0 - vm * vm)
            if arg < 0:
                return float("nan"), float(vm), float(Tp), float(Tm), False
            vp_out = np.sqrt(arg) / Tm
        else:
            vp_out = vp
        return float(vp_out), float(vm), float(Tp), float(Tm), bool(sol.success or np.sum(sol.fun**2) < 1e-6)

    def _shock_de(self, v, y):
        xi, T = y
        vb = boost_vel(xi, v)
        return [gamma_sq(v) * (1.0 - v * xi) * (vb * vb / self.th.cs2H(T) - 1.0) * xi / (2.0 * v), T * gamma_sq(v) * vb]

    def solve_shock(self, vw, vp, Tp):
        def shock_ev(v, y):
            return float(boost_vel(y[0], v) * y[0] - self.th.cs2H(y[1]))
        shock_ev.terminal = True
        y0 = [vw, Tp]
        vpcent = boost_vel(vw, vp)
        if shock_ev(vpcent, y0) > 0:
            vmS, xiS, TmS = vpcent, vw, Tp
        elif abs(vw - vp) < 1e-14:
            vmS, xiS, TmS = 0.0, np.sqrt(self.th.cs2H(Tp)), Tp
        else:
            sol = solve_ivp(self._shock_de, [vpcent, 1e-8], y0, events=shock_ev, rtol=self.rtol, atol=0.0)
            vmS = sol.t[-1]
            xiS, TmS = sol.y[:, -1]
        vbS = boost_vel(xiS, vmS)
        rhs = self.th.wH(TmS) * vbS * gamma_sq(vbS)
        def Tii(tn): return self.th.wH(tn) * xiS / (1.0 - xiS * xiS) - rhs
        t1, t2 = max(0.5 * self.Tn, self.Tmin), TmS
        b1, b2 = Tii(t1), Tii(t2)
        while b1 * b2 > 0 and t1 > self.Tmin:
            t2, b2 = t1, b1
            t1 = max(t1 / 1.5, self.Tmin)
            b1 = Tii(t1)
        if b1 * b2 <= 0:
            return float(brentq(Tii, t1, t2, xtol=self.atol, rtol=self.rtol))
        return float(root_scalar(Tii, method="secant", x0=self.Tn, x1=TmS, xtol=self.atol, rtol=self.rtol).root)

    def _find_vMin(self):
        def f(vw):
            try:
                Tp_s = brentq(lambda Tp: self.th.pH(Tp) - self.th.pL(self.Tmin), self.Tmin, self.Tmax, xtol=self.atol, rtol=self.rtol)
                return self.solve_shock(vw, 0.0, Tp_s) - self.Tn
            except ValueError:
                return -self.Tn
        try:
            if f(self.vBracketLow) * f(self.vJ - 1e-4) <= 0:
                return float(brentq(f, self.vBracketLow, self.vJ - 1e-4, xtol=self.atol, rtol=self.rtol))
        except Exception:
            pass
        return 0.0

    def find_matching(self, vw):
        if vw > self.vJ:
            vp, Tp = vw, self.Tn
            pH, eH = self.th.pH(Tp), self.th.eH(Tp)
            def f_tm(tm):
                pL, eL = self.th.pL(tm), self.th.eL(tm)
                return vp * vp * (eH - eL) - (pH - pL) * (eL + pH) / (eH + pL)
            res_min = minimize_scalar(f_tm, bounds=(self.Tn, self.Tmax), method="bounded")
            Tm = float(brentq(f_tm, self.Tn, res_min.x, xtol=self.atol, rtol=self.rtol))
            vpvm, vpovm = self.vpvm_vpovm(Tp, Tm)
            return vp, float(np.sqrt(vpvm / vpovm)), Tp, Tm
        vpmin = self.vBracketLow
        vpmax = min(vw, self.th.cs2H(self.Tn) / vw)
        def diff(vp_try):
            _, _, Tp, _, _ = self.match_deflag_hyb(vw, vp_try)
            return self.solve_shock(vw, vp_try, Tp) - self.Tn
        d1, d2 = diff(vpmin), diff(vpmax)
        if d1 * d2 > 0:
            def solve_vpmax(vp_try):
                _, _, Tp, _, _ = self.match_deflag_hyb(vw, vp_try)
                return vp_try - self.th.cs2H(Tp) / vw
            if solve_vpmax(vw) * solve_vpmax(vpmax) <= 0:
                vpmax = brentq(solve_vpmax, vpmax, vw, xtol=self.atol, rtol=self.rtol)
                d2 = diff(vpmax)
        if d1 * d2 <= 0:
            vp_sol = brentq(diff, vpmin, vpmax, xtol=self.atol, rtol=self.rtol)
        else:
            ext = minimize_scalar(lambda x: np.sign(d2) * diff(x), bounds=(vpmin, vpmax), method="bounded")
            vp_sol = brentq(diff, vpmin, ext.x, xtol=self.atol, rtol=self.rtol)
        vp, vm, Tp, Tm, _ = self.match_deflag_hyb(vw, vp_sol)
        return vp, vm, Tp, Tm

    def find_hydro_boundaries(self, vw):
        vp, vm, Tp, Tm = self.find_matching(vw)
        wH = self.th.wH(Tp)
        return -wH * gamma_sq(vp) * vp, self.th.pH(Tp) + wH * gamma_sq(vp) * vp * vp, Tp, Tm, -0.5 * (vm + vp), vp, vm

    def find_vwLTE(self):
        def shock_fn(vw):
            vp, _, Tp, _, ok = self.match_deflag_hyb(vw, None)
            return 1.0 if (not ok or np.isnan(vp)) else vp * vw - self.th.cs2H(Tp)
        def diff_fn(vw):
            vp, _, Tp, _, ok = self.match_deflag_hyb(vw, None)
            return 1e9 if (not ok or np.isnan(vp)) else self.solve_shock(vw, vp, Tp) - self.Tn
        vmin, vmax = self.vMin, self.vJ - 1e-6
        if shock_fn(vmax) > 0:
            try:
                vmax = brentq(shock_fn, np.sqrt(self.th.cs2H(self.Tn)), self.vJ - 1e-6, xtol=self.atol, rtol=self.rtol) - 1e-6
            except ValueError:
                return 1.0
        if diff_fn(vmax) > 0:
            return 1.0
        if diff_fn(vmin) < 0:
            return 0.0
        return float(brentq(diff_fn, vmin, vmax, xtol=self.atol, rtol=self.rtol))


def recover_Tn(m: XSMModel, al_pub: float) -> float:
    tc = m.find_Tc()
    def al_fn(T):
        dT = 1e-3
        def _t(fn):
            f0, fp, fm = fn(T)[1], fn(T + dT)[1], fn(T - dT)[1]
            p = -f0; dp = -(fp - fm) / (2.0 * dT); d2p = -(fp - 2.0 * f0 + fm) / dT**2
            return p, T * dp, T * dp - p, dp / (T * d2p)
        ps, ws, es, _ = _t(m.min_highT)
        pb, _, eb, cs2b = _t(m.min_lowT)
        return ((es - eb) - (ps - pb) / cs2b) / (3.0 * ws)
    return float(brentq(lambda T: al_fn(T) - al_pub, 50.0, tc - 0.05, xtol=1e-7))


# =============================================================================
# 3. Deterministic BLAS-Accelerated Chebyshev Collision Builder (Const & AMY2 HTL)
# =============================================================================
def momentum_grid(N: int):
    rz = -np.cos(np.arange(1, N) * np.pi / N)
    rp = -np.cos(np.arange(0, N - 1) * np.pi / (N - 1))
    pz = 2.0 * np.arctanh(rz)
    pp = -np.log((1.0 - rp) / 2.0)
    return rz, rp, pz, pp, 2.0 / (1.0 - rz**2), 1.0 / (1.0 - rp)


def eval_Tbar_pz_flat(pz_flat: np.ndarray, N: int) -> np.ndarray:
    rz = np.tanh(0.5 * pz_flat)
    out = np.empty((rz.size, N - 1), dtype=float)
    t_prev, t_curr, two_rz = np.ones(rz.size), rz, 2.0 * rz
    for j in range(2, N + 1):
        t_next = two_rz * t_curr - t_prev
        out[:, j - 2] = (t_next - 1.0) if (j % 2 == 0) else (t_next - rz)
        t_prev, t_curr = t_curr, t_next
    return out


def eval_Ttilde_pp_flat(pp_flat: np.ndarray, N: int) -> np.ndarray:
    rp = 1.0 - 2.0 * np.exp(-np.clip(pp_flat, 0.0, 700.0))
    out = np.empty((rp.size, N - 1), dtype=float)
    t_prev, t_curr, two_rp = np.ones(rp.size), rp, 2.0 * rp
    out[:, 0] = t_curr - 1.0
    for k in range(2, N):
        t_next = two_rp * t_curr - t_prev
        out[:, k - 1] = t_next - 1.0
        t_prev, t_curr = t_curr, t_next
    return out


def basis_change_matrices_momentum(N: int):
    _, _, pz, pp, _, _ = momentum_grid(N)
    return eval_Tbar_pz_flat(pz, N), eval_Ttilde_pp_flat(pp, N)


def f_eq(p, stat):
    p_c = np.clip(p, 1e-12, 700.0)
    return 1.0 / (np.exp(p_c) + 1.0) if stat == -1 else 1.0 / np.expm1(p_c)


def one_plus_sf(p, stat):
    p_c = np.clip(p, 1e-12, 700.0)
    return 1.0 / (1.0 + np.exp(-p_c)) if stat == -1 else -1.0 / np.expm1(-p_c)


def f_1pmf(p, stat):
    p_c = np.clip(p, 1e-12, 350.0)
    ep = np.exp(p_c)
    return 1.0 / (ep - 2.0 * stat + 1.0 / ep)


def htl_denominators(q, omega, mD2, mHiggs2, m_mag2=0.0):
    x = np.clip(omega / np.maximum(q, 1e-30), -1.0 + 1e-12, 1.0 - 1e-12)
    t_mag = np.maximum(q * q - omega * omega, 0.0)
    one_mx2 = 1.0 - x * x
    L = 0.5 * np.log((1.0 + x) / (1.0 - x))
    D_E = (t_mag + mHiggs2 + one_mx2 * mD2 * (1.0 - x * L)) + 1j * (one_mx2 * mD2 * (0.5 * np.pi * x))
    D_T = (t_mag + mHiggs2 + m_mag2 + 0.5 * mD2 * (x * x + x * one_mx2 * L)) + 1j * (-0.25 * np.pi * mD2 * x * one_mx2)
    return D_E, D_T


def htl_kernel_msu_phiavg(q, omega, p1, p2, mD2, mHiggs2, m_mag2=0.0):
    D_E, D_T = htl_denominators(q, omega, mD2, mHiggs2, m_mag2)
    x = np.clip(omega / np.maximum(q, 1e-30), -1.0 + 1e-12, 1.0 - 1e-12)
    one_mx2 = 1.0 - x * x
    t = omega * omega - q * q
    c1 = np.clip((2.0 * p1 * omega - t) / np.maximum(2.0 * p1 * q, 1e-30), -1.0, 1.0)
    c2 = np.clip((2.0 * p2 * omega + t) / np.maximum(2.0 * p2 * q, 1e-30), -1.0, 1.0)
    s1_sq, s2_sq = np.maximum(0.0, 1.0 - c1 * c1), np.maximum(0.0, 1.0 - c2 * c2)
    v0, w0 = 2.0 * p1 - omega, 2.0 * p2 + omega
    A_E2 = (one_mx2 * v0 * w0) ** 2
    A_T2_avg = 0.5 * 16.0 * (p1 * p2) ** 2 * s1_sq * s2_sq
    W_E2, W_T2 = one_mx2 * w0 * w0, 4.0 * p2 * p2 * s2_sq
    iDE2 = 1.0 / (D_E.real**2 + D_E.imag**2)
    iDT2 = 1.0 / (D_T.real**2 + D_T.imag**2)
    return np.maximum(0.0, 0.25 * (A_E2 * iDE2 + A_T2_avg * iDT2) + 0.25 * t * (W_E2 * iDE2 - W_T2 * iDT2))


class CollisionIntegrator:
    def __init__(self, N: int = 11, n_q: int = 22, n_om: int = 14, n_p2: int = 16,
                 n_alpha: int = 8, n_phi: int = 6, q_scale: float = 0.7, y_scale: float = 2.0):
        self.N, self.n_q, self.n_om, self.n_p2, self.n_alpha, self.n_phi = N, n_q, n_om, n_p2, n_alpha, n_phi
        self.rz, self.rp, self.pz, self.pp, _, _ = momentum_grid(N)
        self.M_rz, self.M_rp = basis_change_matrices_momentum(N)
        self.half = (N - 1) // 2
        self.pos_betas = np.arange(self.half, N - 1)
        self.parity_j = np.where((np.arange(2, N + 1) % 2) == 0, 1.0, -1.0)
        xq, wq = np.polynomial.legendre.leggauss(n_q)
        uq, wuq = 0.5 * (xq + 1.0), 0.5 * wq
        self.q_nodes, self.q_weights = q_scale * uq / (1.0 - uq), q_scale * wuq / (1.0 - uq) ** 2
        xom, wom = np.polynomial.legendre.leggauss(n_om)
        self.u_om, self.wu_om = 0.5 * (xom + 1.0), 0.5 * wom
        xy, wy = np.polynomial.legendre.leggauss(n_p2)
        uy, wuy = 0.5 * (xy + 1.0), 0.5 * wy
        self.y_nodes, self.y_weights = y_scale * uy / (1.0 - uy), y_scale * wuy / (1.0 - uy) ** 2
        self.alpha_nodes = (np.arange(n_alpha) + 0.5) * (np.pi / n_alpha)
        self.cos_alpha, self.sin_alpha = np.cos(self.alpha_nodes), np.sin(self.alpha_nodes)
        self.phi_nodes = (np.arange(n_phi) + 0.5) * (2.0 * np.pi / n_phi)
        self.cos_phi, self.sin_phi = np.cos(self.phi_nodes), np.sin(self.phi_nodes)

    def _fill_parity(self, C):
        Nm1 = self.N - 1
        for b in self.pos_betas:
            b_neg = Nm1 - 1 - b
            if b_neg != b:
                C[:, b_neg, :, :, :, :] = C[:, b, :, :, :, :] * self.parity_j[None, None, None, :, None]
        return C

    def integrate_channels(self, channels, n_spec: int):
        Nm1 = self.N - 1
        C = np.zeros((n_spec, Nm1, Nm1, n_spec, Nm1, Nm1), dtype=float)
        q_1d, wq_1d, y_1d, wy_1d = self.q_nodes, self.q_weights, self.y_nodes, self.y_weights
        cphi, sphi, cphi2 = self.cos_phi, self.sin_phi, self.cos_phi * self.cos_phi
        inv_n = 1.0 / (self.n_alpha * self.n_phi)
        ac_pairs = sorted(set((ch["a"], ch["c"]) for ch in channels if ch["a"] is not None and ch["c"] is not None))
        ae_pairs = sorted(set((ch["a"], ch["e"]) for ch in channels if ch["a"] is not None and ch["e"] is not None))
        ad_pairs = sorted(set((ch["a"], ch["d"]) for ch in channels if ch["a"] is not None and ch["d"] is not None))
        need_p2, need_p4 = len(ac_pairs) > 0, len(ae_pairs) > 0

        for b in self.pos_betas:
            pz1 = self.pz[b]
            for g in range(Nm1):
                pp1 = self.pp[g]
                p1 = np.hypot(pz1, pp1)
                cth1, sth1 = pz1 / p1, pp1 / p1
                pref = 1.0 / (256.0 * np.pi**3 * p1)
                Phi1 = np.outer(self.M_rz[b], self.M_rp[g])

                om_min = -q_1d[:, None]
                om_max = np.minimum(q_1d, 2.0 * p1 - q_1d)[:, None]
                dom = om_max - om_min
                om = om_min + dom * self.u_om[None, :]
                q = q_1d[:, None] * np.ones_like(om)
                w_qom = (wq_1d[:, None] * dom) * self.wu_om[None, :]
                t = om * om - q * q
                p3 = p1 - om
                c1q = np.clip((2.0 * p1 * om - t) / np.maximum(2.0 * p1 * q, 1e-30), -1.0, 1.0)
                s1q = np.sqrt(np.maximum(0.0, 1.0 - c1q * c1q))

                p2 = (0.5 * (q - om))[:, :, None] + y_1d[None, None, :]
                p4 = p2 + om[:, :, None]
                q3, om3, t3, p3_3 = q[:, :, None], om[:, :, None], t[:, :, None], p3[:, :, None]
                c1q3, s1q3 = c1q[:, :, None], s1q[:, :, None]
                c2q3 = np.clip((2.0 * p2 * om3 + t3) / np.maximum(2.0 * p2 * q3, 1e-30), -1.0, 1.0)
                s2q3 = np.sqrt(np.maximum(0.0, 1.0 - c2q3 * c2q3))
                w_3d = pref * w_qom[:, :, None] * wy_1d[None, None, :]

                A_s = 2.0 * p1 * p2 * (1.0 - c1q3 * c2q3)
                B_s = 2.0 * p1 * p2 * s1q3 * s2q3
                s2_avg = A_s * A_s + 0.5 * B_s * B_s
                u2_avg = (A_s + t3) ** 2 + 0.5 * B_s * B_s
                msu_avg = A_s * (A_s + t3) + 0.5 * B_s * B_s
                mst_avg = -t3 * A_s
                tu_avg = -t3 * (A_s + t3)

                stat_cache = {}
                def get_stats(sa, sc, sd, se):
                    key = (sa, sc, sd, se)
                    if key not in stat_cache:
                        f1, op1 = f_eq(p1, sa), one_plus_sf(p1, sa)
                        f2, op2 = f_eq(p2, sc), one_plus_sf(p2, sc)
                        f3, op3 = f_eq(p3_3, sd), one_plus_sf(p3_3, sd)
                        f4, op4 = f_eq(p4, se), one_plus_sf(p4, se)
                        stat_cache[key] = (f2 * op3 * op4 / op1, f1 * op3 * op4 / op2, f4 * op1 * op2 / op3, f3 * op1 * op2 / op4)
                    return stat_cache[key]

                loss_rate = np.zeros(n_spec)
                S3_map = {pair: np.zeros((self.n_q, self.n_om)) for pair in ad_pairs}
                S2_map = {pair: [np.zeros((self.n_q, self.n_om, self.n_p2)) for _ in range(3)] for pair in ac_pairs}
                S4_map = {pair: [np.zeros((self.n_q, self.n_om, self.n_p2)) for _ in range(3)] for pair in ae_pairs}
                htl_cache = {}

                for ch in channels:
                    a, c, d, e = ch["a"], ch["c"], ch["d"], ch["e"]
                    if a is None:
                        continue
                    W1, W2, W3, W4 = get_stats(ch["sa"], ch["sc"], ch["sd"], ch["se"])
                    kind, coeff = ch["kind"], ch["coeff"]
                    need_ce = (c is not None) or (e is not None)

                    if kind == "s2u2":
                        inv_d2 = 1.0 / (ch["m2"] - t3) ** 2
                        M_avg = coeff * (s2_avg + u2_avg) * inv_d2
                        if need_ce:
                            M0, M1, M2 = coeff * (A_s**2 + (A_s + t3) ** 2) * inv_d2, coeff * (-2.0 * B_s * (2.0 * A_s + t3)) * inv_d2, coeff * (2.0 * B_s**2) * inv_d2
                    elif kind == "s2":
                        inv_d2 = 1.0 / (ch["m2"] - t3) ** 2
                        M_avg = coeff * s2_avg * inv_d2
                        if need_ce:
                            M0, M1, M2 = coeff * (A_s**2) * inv_d2, coeff * (-2.0 * A_s * B_s) * inv_d2, coeff * (B_s**2) * inv_d2
                    elif kind == "u2":
                        inv_d2 = 1.0 / (ch["m2"] - t3) ** 2
                        M_avg = coeff * u2_avg * inv_d2
                        if need_ce:
                            M0, M1, M2 = coeff * ((A_s + t3) ** 2) * inv_d2, coeff * (-2.0 * (A_s + t3) * B_s) * inv_d2, coeff * (B_s**2) * inv_d2
                    elif kind == "msu":
                        inv_d2 = 1.0 / (ch["m2"] - t3) ** 2
                        M_avg = coeff * msu_avg * inv_d2
                        if need_ce:
                            M0, M1, M2 = coeff * (A_s * (A_s + t3)) * inv_d2, coeff * (-B_s * (2.0 * A_s + t3)) * inv_d2, coeff * (B_s**2) * inv_d2
                    elif kind == "mst":
                        inv_d2 = 1.0 / (ch["m2"] - t3) ** 2
                        M_avg = coeff * mst_avg * inv_d2
                        if need_ce:
                            M0, M1, M2 = coeff * (-t3 * A_s) * inv_d2, coeff * (t3 * B_s) * inv_d2, 0.0
                    elif kind == "tu":
                        inv_d2 = 1.0 / (ch["m2"] - t3) ** 2
                        M_avg = coeff * tu_avg * inv_d2
                        if need_ce:
                            M0, M1, M2 = coeff * (-t3 * (A_s + t3)) * inv_d2, coeff * (t3 * B_s) * inv_d2, 0.0
                    elif kind in ("s2u2_htl", "s2_htl", "u2_htl"):
                        htl_key = ("s2u2_htl", ch["htl"])
                        if htl_key not in htl_cache:
                            mD2, mH2, mm2 = ch["htl"]
                            D_E, D_T = htl_denominators(q3, om3, mD2, mH2, mm2)
                            x3 = np.clip(om3 / np.maximum(q3, 1e-30), -1.0 + 1e-12, 1.0 - 1e-12)
                            one_mx2 = 1.0 - x3 * x3
                            v0, w0 = 2.0 * p1 - om3, 2.0 * p2 + om3
                            AE, AT0 = one_mx2 * v0 * w0, 4.0 * p1 * p2 * s1q3 * s2q3
                            VE2, WE2 = one_mx2 * v0 * v0, one_mx2 * w0 * w0
                            VT2, WT2 = 4.0 * p1 * p1 * (1.0 - c1q3 * c1q3), 4.0 * p2 * p2 * (1.0 - c2q3 * c2q3)
                            iDE2 = 1.0 / (D_E.real**2 + D_E.imag**2)
                            iDT2 = 1.0 / (D_T.real**2 + D_T.imag**2)
                            re_cross = (D_E.real * D_T.real + D_E.imag * D_T.imag) * iDE2 * iDT2
                            m0_u = 0.5 * AE**2 * iDE2 + 0.5 * t3 * ((VE2 + WE2) * iDE2 - (VT2 + WT2) * iDT2) + 0.5 * t3**2 * (iDE2 + 2.0 * iDT2)
                            m1_u = -AE * AT0 * re_cross
                            m2_u = 0.5 * AT0**2 * iDT2
                            htl_cache[htl_key] = (np.maximum(0.0, m0_u + 0.5 * m2_u), m0_u, m1_u, m2_u, AE, AT0, iDT2, re_cross)
                        mavg_u, m0_u, m1_u, m2_u, AE, AT0, iDT2, re_cross = htl_cache[htl_key]
                        if kind == "s2u2_htl":
                            M_avg = coeff * mavg_u
                            if need_ce:
                                M0, M1, M2 = coeff * m0_u, coeff * m1_u, coeff * m2_u
                        else:
                            sgn = -1.0 if kind == "s2_htl" else +1.0
                            M0_c = 0.5 * m0_u + sgn * 0.5 * t3 * AE * iDT2
                            M1_c = 0.5 * m1_u - sgn * 0.5 * t3 * AT0 * re_cross
                            M2_c = 0.5 * m2_u
                            M_avg = coeff * np.maximum(0.0, M0_c + 0.5 * M2_c)
                            if need_ce:
                                M0, M1, M2 = coeff * M0_c, coeff * M1_c, coeff * M2_c
                    elif kind == "msu_htl":
                        mD2, mH2, mm2 = ch["htl"]
                        M_avg = coeff * htl_kernel_msu_phiavg(q3, om3, p1, p2, mD2, mH2, mm2)
                        if need_ce:
                            D_E, D_T = htl_denominators(q3, om3, mD2, mH2, mm2)
                            x3 = np.clip(om3 / np.maximum(q3, 1e-30), -1.0 + 1e-12, 1.0 - 1e-12)
                            one_mx2 = 1.0 - x3 * x3
                            AE = one_mx2 * (2.0 * p1 - om3) * (2.0 * p2 + om3)
                            AT0 = 4.0 * p1 * p2 * s1q3 * s2q3
                            WE2, WT2 = one_mx2 * (2.0 * p2 + om3) ** 2, 4.0 * p2 * p2 * (1.0 - c2q3 * c2q3)
                            iDE2 = 1.0 / (D_E.real**2 + D_E.imag**2)
                            iDT2 = 1.0 / (D_T.real**2 + D_T.imag**2)
                            re_cross = (D_E.real * D_T.real + D_E.imag * D_T.imag) * iDE2 * iDT2
                            M0 = coeff * (0.25 * AE**2 * iDE2 + 0.25 * t3 * (WE2 * iDE2 - WT2 * iDT2))
                            M1, M2 = coeff * (-0.5 * AE * AT0 * re_cross), coeff * (0.25 * AT0**2 * iDT2)
                    else:
                        raise ValueError(kind)

                    loss_rate[a] += np.sum(w_3d * M_avg * W1)
                    if d is not None:
                        S3_map[(a, d)] += np.sum(w_3d * M_avg * W3, axis=2)
                    if c is not None:
                        w2 = w_3d * W2
                        S2_map[(a, c)][0] += w2 * M0
                        S2_map[(a, c)][1] += w2 * M1
                        if np.ndim(M2) > 0:
                            S2_map[(a, c)][2] += w2 * M2
                    if e is not None:
                        w4 = w_3d * W4
                        S4_map[(a, e)][0] += w4 * M0
                        S4_map[(a, e)][1] += w4 * M1
                        if np.ndim(M2) > 0:
                            S4_map[(a, e)][2] += w4 * M2

                for a in range(n_spec):
                    if loss_rate[a] != 0.0:
                        C[a, b, g, a] += loss_rate[a] * Phi1

                if ad_pairs:
                    qz_a = q[:, :, None] * (c1q[:, :, None] * cth1 - s1q[:, :, None] * sth1 * self.cos_alpha[None, None, :])
                    p3z_f = (pz1 - qz_a).ravel()
                    p3p_f = np.sqrt(np.maximum(0.0, (p3[:, :, None] ** 2 - (pz1 - qz_a) ** 2).ravel()))
                    Tb3, Tt3 = eval_Tbar_pz_flat(p3z_f, self.N), eval_Ttilde_pp_flat(p3p_f, self.N)
                    inv_na = 1.0 / self.n_alpha
                    for (a, d), K3 in S3_map.items():
                        w3_f = np.repeat(K3.ravel(), self.n_alpha) * inv_na
                        C[a, b, g, d] -= (Tb3 * w3_f[:, None]).T @ Tt3

                if need_p2 or need_p4:
                    S2_flat = {p: (s[0][..., None] + s[1][..., None] * cphi + s[2][..., None] * cphi2).ravel() * inv_n for p, s in S2_map.items()}
                    S4_flat = {p: (s[0][..., None] + s[1][..., None] * cphi + s[2][..., None] * cphi2).ravel() * inv_n for p, s in S4_map.items()}
                    p2_sq, p4_sq = (p2 * p2)[..., None], (p4 * p4)[..., None]
                    p2_e, c2q_e, s2q_e = p2[..., None], c2q3[..., None], s2q3[..., None]
                    for ia in range(self.n_alpha):
                        ca, sa_a = self.cos_alpha[ia], self.sin_alpha[ia]
                        qz_u = c1q3 * cth1 - s1q3 * sth1 * ca
                        uz = s1q3 * cth1 + c1q3 * sth1 * ca
                        vz = -sth1 * sa_a
                        p2z = p2_e * (c2q_e * qz_u[..., None] + s2q_e * (cphi * uz[..., None] + sphi * vz))
                        if need_p2:
                            Tb2 = eval_Tbar_pz_flat(p2z.ravel(), self.N)
                            Tt2 = eval_Ttilde_pp_flat(np.sqrt(np.maximum(0.0, (p2_sq - p2z * p2z).ravel())), self.N)
                            for (a, c), w2_f in S2_flat.items():
                                C[a, b, g, c] += (Tb2 * w2_f[:, None]).T @ Tt2
                        if need_p4:
                            p4z = p2z + (q3 * qz_u)[..., None]
                            Tb4 = eval_Tbar_pz_flat(p4z.ravel(), self.N)
                            Tt4 = eval_Ttilde_pp_flat(np.sqrt(np.maximum(0.0, (p4_sq - p4z * p4z).ravel())), self.N)
                            for (a, e), w4_f in S4_flat.items():
                                C[a, b, g, e] -= (Tb4 * w4_f[:, None]).T @ Tt4

        return self._fill_parity(C)


def _ch(a, c, d, e, sa, sc, sd, se, kind, coeff, m2=0.0, htl=None):
    return dict(a=a, c=c, d=d, e=e, sa=sa, sc=sc, sd=sd, se=se, kind=kind, coeff=coeff, m2=m2, htl=htl)


def sm_qcd_top_channels(gs: float):
    mg2, mq2, gs4 = gs**2, gs**2 / 3.0, gs**4
    return [
        _ch(0, 0, 0, 0, -1, -1, -1, -1, "s2u2", 2.0 * (16.0 / 3.0) * gs4, m2=mg2),
        _ch(0, None, 0, None, -1, -1, -1, -1, "s2u2", 2.0 * (80.0 / 3.0) * gs4, m2=mg2),
        _ch(0, None, 0, None, -1, +1, -1, +1, "s2u2", 2.0 * 16.0 * gs4, m2=mg2),
        _ch(0, None, None, 0, -1, +1, +1, -1, "mst",  2.0 * (64.0 / 9.0) * gs4, m2=mq2),
        _ch(0, 0, None, None, -1, -1, +1, +1, "tu",   2.0 * (64.0 / 9.0) * gs4, m2=mq2),
    ]


def sm_qcd_ew_channels(gs: float, gw: float, species_mode: str = "tb",
                       include_higgs: bool = False, wallgo_bug: bool = False,
                       softW_mode: str = "const", mHiggs2: float = 0.0, m_mag2: float = 0.0,
                       mW_reg2=None):
    mg2, mq2 = gs**2, gs**2 / 3.0
    mw2 = (11.0 / 12.0) * gw**2 if mW_reg2 is None else mW_reg2
    mD_W2 = ((11.0 / 6.0) if include_higgs else (5.0 / 3.0)) * gw**2
    gs4, gw4, gs2gw2 = gs**4, gw**4, gs**2 * gw**2
    tL, tR = 0, 1
    bL = 2 if species_mode == "tb" else None
    n_spec = 3 if species_mode == "tb" else 2
    ch, htl_p = [], (mD_W2, mHiggs2, m_mag2)
    is_htl_softW = softW_mode in ("htl", "only_softW_htl")
    only_softW = softW_mode in ("only_softW_const", "only_softW_htl")

    def add_charged_W_for(q1, q2):
        if q1 is None:
            return
        k_s2u2 = "s2u2_htl" if is_htl_softW else "s2u2"
        k_s2   = "s2_htl"   if is_htl_softW else "s2"
        k_u2   = "u2_htl"   if is_htl_softW else "u2"
        k_msu  = "msu_htl"  if is_htl_softW else "msu"
        if wallgo_bug:
            ch.append(_ch(q1, q2, q2, q1, -1, -1, -1, -1, k_s2u2, 2.0 * 3.0 * gw4, m2=mw2, htl=htl_p))
        else:
            ch.append(_ch(q1, q2, q2, q1, -1, -1, -1, -1, k_s2, 2.0 * 3.0 * gw4, m2=mw2, htl=htl_p))
            ch.append(_ch(q1, q1, q2, q2, -1, -1, -1, -1, k_u2, 2.0 * 3.0 * gw4, m2=mw2, htl=htl_p))
        ch.append(_ch(q1, None, q2, None, -1, -1, -1, -1, k_s2u2, 2.0 * 6.0 * gw4, m2=mw2, htl=htl_p))
        ch.append(_ch(q1, None, q2, None, -1, -1, -1, -1, k_s2u2, 2.0 * 3.0 * gw4, m2=mw2, htl=htl_p))
        ch.append(_ch(q1, None, q2, None, -1, +1, -1, +1, k_s2u2, 2.0 * 4.0 * gw4, m2=mw2, htl=htl_p))
        if include_higgs:
            ch.append(_ch(q1, None, q2, None, -1, +1, -1, +1, k_msu, 2.0 * 2.0 * gw4, m2=mw2, htl=htl_p))

    add_charged_W_for(tL, bL)
    if bL is not None:
        add_charged_W_for(bL, tL)
    if only_softW:
        return ch, n_spec

    ooe_quarks = [tL, tR] + ([bL] if bL is not None else [])
    n_light_weyl = 12 - len(ooe_quarks)
    for qa in ooe_quarks:
        ch.append(_ch(qa, qa, qa, qa, -1, -1, -1, -1, "s2u2", 2.0 * (8.0 / 3.0) * gs4, m2=mg2))
        for qb in ooe_quarks:
            if qb != qa:
                ch.append(_ch(qa, qb, qa, qb, -1, -1, -1, -1, "s2u2", 2.0 * (8.0 / 3.0) * gs4, m2=mg2))
        ch.append(_ch(qa, None, qa, None, -1, -1, -1, -1, "s2u2", 2.0 * n_light_weyl * (8.0 / 3.0) * gs4, m2=mg2))
        ch.append(_ch(qa, None, qa, None, -1, +1, -1, +1, "s2u2", 2.0 * 16.0 * gs4, m2=mg2))
        ch.append(_ch(qa, None, None, qa, -1, +1, +1, -1, "mst",  2.0 * (64.0 / 9.0) * gs4, m2=mq2))
        ch.append(_ch(qa, qa, None, None, -1, -1, +1, +1, "tu",   2.0 * (64.0 / 9.0) * gs4, m2=mq2))

    lh_ooe = [tL] + ([bL] if bL is not None else [])
    n_light_lh = 6 - len(lh_ooe)
    for qa in lh_ooe:
        qb = bL if qa == tL else tL
        ch.append(_ch(qa, qa, qa, qa, -1, -1, -1, -1, "s2u2", 2.0 * (3.0 / 4.0) * gw4, m2=mw2))
        if qb is not None:
            ch.append(_ch(qa, qb, qa, qb, -1, -1, -1, -1, "s2u2", 2.0 * (3.0 / 4.0) * gw4, m2=mw2))
        ch.append(_ch(qa, None, qa, None, -1, -1, -1, -1, "s2u2", 2.0 * n_light_lh * (3.0 / 4.0) * gw4, m2=mw2))
        ch.append(_ch(qa, None, qa, None, -1, -1, -1, -1, "s2u2", 2.0 * (3.0 / 2.0) * gw4, m2=mw2))
        ch.append(_ch(qa, None, qa, None, -1, +1, -1, +1, "s2u2", 2.0 * 2.0 * gw4, m2=mw2))
        ch.append(_ch(qa, None, None, qa, -1, +1, +1, -1, "mst",  2.0 * (5.0 / 4.0) * gw4, m2=mq2))
        ch.append(_ch(qa, None, None, qb, -1, +1, +1, -1, "mst",  2.0 * 1.0 * gw4, m2=mq2))
        ch.append(_ch(qa, None, None, qa, -1, +1, +1, -1, "mst",  4.0 * (4.0 / 3.0) * gs2gw2, m2=mq2))
        ch.append(_ch(qa, None, None, qb, -1, +1, +1, -1, "mst",  4.0 * (8.0 / 3.0) * gs2gw2, m2=mq2))
        ch.append(_ch(qa, qa, None, None, -1, -1, +1, +1, "tu",   4.0 * (4.0 / 3.0) * gs2gw2, m2=mq2))
        ch.append(_ch(qa, qa, None, None, -1, -1, +1, +1, "tu",   2.0 * (5.0 / 4.0) * gw4,    m2=mq2))
        ch.append(_ch(qa, qb, None, None, -1, -1, +1, +1, "tu",   4.0 * (8.0 / 3.0) * gs2gw2, m2=mq2))
        ch.append(_ch(qa, qb, None, None, -1, -1, +1, +1, "tu",   2.0 * 1.0 * gw4,            m2=mq2))
        if include_higgs:
            ch.append(_ch(qa, None, qa, None, -1, +1, -1, +1, "msu", 2.0 * 1.0 * gw4, m2=mw2))
    return ch, n_spec


def integrate_softW_isospin(ci: CollisionIntegrator, gw: float, include_higgs: bool,
                            softW_mode: str, mHiggs2: float, m_mag2: float, mW_reg2: float):
    ch_all, n_spec = sm_qcd_ew_channels(0.0, gw, "tb", include_higgs, False, softW_mode, mHiggs2, m_mag2, mW_reg2)
    C = ci.integrate_channels([c for c in ch_all if c["a"] == 0], n_spec=n_spec)
    C[2, :, :, 2, :, :] = C[0, :, :, 0, :, :]
    C[2, :, :, 0, :, :] = C[0, :, :, 2, :, :]
    return C


def check_smooth_detailed_balance(C, N: int, dofs, stats):
    rz, rp, pz, pp, dpz_drz, dpp_drp = momentum_grid(N)
    M_rz, M_rp = basis_change_matrices_momentum(N)
    inv_Mrz, inv_Mrp = np.linalg.inv(M_rz), np.linalg.inv(M_rp)
    p1 = np.hypot(pz[:, None], pp[None, :])
    w_rz = (np.pi / N) * np.sqrt(1.0 - rz**2)
    w_rp = (np.pi / (N - 1)) * np.sqrt(1.0 - rp**2)
    w_rp[0] *= 0.5
    vol = (w_rz[:, None] * dpz_drz[:, None]) * (w_rp[None, :] * dpp_drp[None, :] * pp[None, :]) / (8.0 * np.pi**2 * p1)
    n_spec = C.shape[0]
    moms = [np.ones_like(p1), pz[:, None] * np.ones_like(p1), p1, (pz[:, None] ** 2) * np.ones_like(p1)]
    vecs_chi, vecs_c = [], []
    for a in range(n_spec):
        w_a = f_1pmf(p1, stats[a])
        for m in moms:
            chi_full = np.zeros((n_spec, N - 1, N - 1)); chi_full[a] = m
            c_full = np.zeros((n_spec, N - 1, N - 1)); c_full[a] = inv_Mrz @ (w_a * m) @ inv_Mrp.T
            vecs_chi.append(chi_full); vecs_c.append(c_full)
    nv = len(vecs_chi)
    B = np.zeros((nv, nv))
    for i in range(nv):
        for j in range(nv):
            C_df = np.einsum("abgcjk,cjk->abg", C, vecs_c[j])
            B[i, j] = sum(dofs[a] * np.sum(vol * vecs_chi[i][a] * C_df[a]) for a in range(n_spec))
    asym = float(np.linalg.norm(B - B.T) / max(np.linalg.norm(B), 1e-30))
    eigs = np.linalg.eigvalsh(0.5 * (B + B.T))
    return asym, float(eigs[0]), float(eigs[-1])


# =============================================================================
# 4. WallGo-Compatible Spectral Boltzmann & EOM Solver (GMRES Preconditioned)
# =============================================================================
class Grid3Scales:
    def __init__(self, M: int, N: int, tail_in: float, tail_out: float, L_wall: float,
                 T_mom: float, ratio_wall: float = 0.5, smoothing: float = 0.1, wall_center: float = 0.0):
        self.M, self.N, self.ratio_wall, self.smoothing = M, N, ratio_wall, smoothing
        self.chi = -np.cos(np.arange(1, M) * np.pi / M)
        self.chi_full = -np.cos(np.arange(0, M + 1) * np.pi / M)
        self.rz = -np.cos(np.arange(1, N) * np.pi / N)
        self.rp = -np.cos(np.arange(0, N - 1) * np.pi / (N - 1))
        self.w_chi = (np.pi / M) * np.sqrt(1.0 - self.chi**2)
        self.w_rz = (np.pi / N) * np.sqrt(1.0 - self.rz**2)
        self.w_rp = (np.pi / (N - 1)) * np.sqrt(1.0 - self.rp**2)
        self.w_rp[0] *= 0.5
        self.D_chi_full = self._cardinal_deriv(self.chi_full)
        self.D_chi_int = self.D_chi_full[1:-1, 1:-1]
        self.M_rz, self.M_rp = basis_change_matrices_momentum(N)
        self.inv_M_rz, self.inv_M_rp = np.linalg.inv(self.M_rz), np.linalg.inv(self.M_rp)
        self.D_rz_card = self._cheb_deriv_full_restricted(self.rz, N) @ self.inv_M_rz
        self.update_scales(tail_in, tail_out, L_wall, wall_center)
        self.update_momentum_scale(T_mom)

    @staticmethod
    def _cardinal_deriv(x):
        n = len(x)
        diff = x[:, None] - x[None, :]
        np.fill_diagonal(diff, 1.0)
        w = np.ones(n); w[0] = 0.5; w[-1] = 0.5; w *= (-1.0) ** np.arange(n)
        D = (w[None, :] / w[:, None]) / diff
        np.fill_diagonal(D, 0.0)
        np.fill_diagonal(D, -np.sum(D, axis=1))
        return D

    @staticmethod
    def _cheb_deriv_full_restricted(rz, N):
        theta = np.arccos(rz)
        ns = np.arange(2, N + 1)
        dT = ns[None, :] * np.sin(theta[:, None] * ns[None, :]) / np.sin(theta)[:, None]
        return dT - np.where(ns % 2 == 0, 0.0, 1.0)[None, :]

    def update_momentum_scale(self, T_mom: float):
        self.T_mom = float(T_mom)
        self.pz = 2.0 * self.T_mom * np.arctanh(self.rz)
        self.pp = -self.T_mom * np.log((1.0 - self.rp) / 2.0)
        self.dpz_drz = 2.0 * self.T_mom / (1.0 - self.rz**2)
        self.dpp_drp = self.T_mom / (1.0 - self.rp)

    def update_scales(self, tail_in: float, tail_out: float, L_wall: float, wall_center: float = 0.0):
        r, sm, L = self.ratio_wall, self.smoothing, float(L_wall)
        min_tail = L * (0.5 + 1.05 * sm) / r
        tail_in, tail_out = max(float(tail_in), min_tail), max(float(tail_out), min_tail)
        aIn = np.sqrt(4.0 * sm * L * r**2 * (2.0 * r * tail_in - L * (1.0 + sm))) / abs(2.0 * r * tail_in - L * (1.0 + 2.0 * sm))
        aOut = np.sqrt(4.0 * sm * L * r**2 * (2.0 * r * tail_out - L * (1.0 + sm))) / abs(2.0 * r * tail_out - L * (1.0 + 2.0 * sm))
        def total_map(x):
            t1 = (1 - r) * (2 * r * tail_out - L) * np.arctanh((1 - x + np.sqrt(aOut**2 + (x - r)**2)) / np.sqrt(aOut**2 + (1 - r)**2) + 0j).real / np.sqrt(aOut**2 + (1 - r)**2) / r
            t2 = -(1 + r) * (2 * r * tail_out - L) * np.arctanh((1 + x - np.sqrt(aOut**2 + (x - r)**2)) / np.sqrt(aOut**2 + (1 + r)**2) + 0j).real / np.sqrt(aOut**2 + (1 + r)**2) / r
            t3 = (1 - r) * (2 * r * tail_in - L) * np.arctanh((1 + x - np.sqrt(aIn**2 + (x + r)**2)) / np.sqrt(aIn**2 + (1 - r)**2) + 0j).real / np.sqrt(aIn**2 + (1 - r)**2) / r
            t4 = -(1 + r) * (2 * r * tail_in - L) * np.arctanh((1 - x + np.sqrt(aIn**2 + (x + r)**2)) / np.sqrt(aIn**2 + (1 + r)**2) + 0j).real / np.sqrt(aIn**2 + (1 + r)**2) / r
            t5 = (2 * tail_in + 2 * tail_out - 4 * sm * L / r) * np.arctanh(x)
            return 0.5 * (t1 + t2 + t3 + t4 + t5)
        self.xi = total_map(self.chi) - total_map(0.0) + float(wall_center)
        dxi = (0.5 * (2 * tail_in - L / r) * (1 - (self.chi + r) / np.sqrt(aIn**2 + (self.chi + r)**2))
               + 0.5 * (2 * tail_out - L / r) * (1 + (self.chi - r) / np.sqrt(aOut**2 + (self.chi - r)**2))
               + (1 - 2 * sm) * L / r)
        self.dxi_dchi = dxi / (1.0 - self.chi**2)

    def integrate_chi(self, f_vals, weight=1.0):
        return float(np.sum(f_vals * weight * self.w_chi))


class ParticleSpec:
    def __init__(self, name: str, dofs: int, stat: int, msq_fn, dmsq_dphi_fn):
        self.name, self.dofs, self.stat = name, int(dofs), int(stat)
        self.msq_fn, self.dmsq_dphi_fn = msq_fn, dmsq_dphi_fn


def make_xsm_particles(model: XSMModel, mode: str):
    yt = model.yt
    def msq_t(fields):  return 0.5 * yt**2 * fields[..., 0] ** 2
    def dmsq_t(fields):
        out = np.zeros_like(fields); out[..., 0] = yt**2 * fields[..., 0]; return out
    def msq_0(fields):  return np.zeros(fields.shape[:-1])
    def dmsq_0(fields): return np.zeros_like(fields)
    if mode == "t_qcd":
        return [ParticleSpec("Top", 12, -1, msq_t, dmsq_t)]
    if mode == "t_ew":
        return [ParticleSpec("TopL", 6, -1, msq_t, dmsq_t), ParticleSpec("TopR", 6, -1, msq_t, dmsq_t)]
    if mode == "tb_ew":
        return [ParticleSpec("TopL", 6, -1, msq_t, dmsq_t), ParticleSpec("TopR", 6, -1, msq_t, dmsq_t), ParticleSpec("BottomL", 6, -1, msq_0, dmsq_0)]
    raise ValueError(mode)


class SpectralBoltzmannSolver:
    def __init__(self, grid: Grid3Scales, particles, C_base: np.ndarray,
                 C_z_modifier=None, C_z_local_modifier=None):
        self.grid = grid
        self.particles = particles
        self.C_base_card = np.einsum("abgcjk,jd,ke->abgcde", C_base, grid.inv_M_rz, grid.inv_M_rp)
        self.C_z_modifier = C_z_modifier
        self.C_z_local_modifier = C_z_local_modifier
        _, _, pz_d, pp_d, _, _ = momentum_grid(grid.N)
        self.p1_dimless = np.hypot(pz_d[:, None], pp_d[None, :])
        self._last_sol = None

    @staticmethod
    def _dfeq(x, stat):
        xc = np.clip(x, -350.0, 350.0)
        return np.where(np.abs(x) > 350.0, 0.0, -1.0 / (np.exp(xc) - 2.0 * stat + np.exp(-xc)))

    def solve(self, fields_full, T_full, v_wall_full, vMid, return_residual=False):
        g = self.grid
        n_sp, Mm1, Nm1 = len(self.particles), g.M - 1, g.N - 1
        v_pl_full = boost_vel(v_wall_full, vMid)
        v_w = boost_vel(0.0, vMid)
        dTdChi = (g.D_chi_full @ T_full)[1:-1]
        dvdChi = (g.D_chi_full @ v_pl_full)[1:-1]
        msq_full = np.array([p.msq_fn(fields_full) for p in self.particles])
        dMsqdChi = (msq_full @ g.D_chi_full.T)[:, 1:-1]

        T = T_full[None, 1:-1, None, None]
        v = v_pl_full[None, 1:-1, None, None]
        msq = msq_full[:, 1:-1, None, None]
        pz, pp = g.pz[None, None, :, None], g.pp[None, None, None, :]
        E = np.sqrt(msq + pz**2 + pp**2)
        stats = np.array([p.stat for p in self.particles])[:, None, None, None]
        gamma_w = 1.0 / np.sqrt(1.0 - v_w**2)
        P_w = gamma_w * (pz - v_w * E)
        gamma_p = 1.0 / np.sqrt(1.0 - v**2)
        E_p = gamma_p * (E - v * pz)
        P_p = gamma_p * (pz - v * E)
        uw_baru = gamma_w * gamma_p * (v_w - v)
        dchi_dxi = (1.0 / g.dxi_dchi)[None, :, None, None]
        drz_dpz = (1.0 / g.dpz_drz)[None, None, :, None]

        dfEq = self._dfeq(E_p / T, stats)
        source = (dfEq / T) * dchi_dxi * (
            P_w * P_p * gamma_p**2 * dvdChi[None, :, None, None]
            + P_w * E_p * dTdChi[None, :, None, None] / T
            + 0.5 * dMsqdChi[:, :, None, None] * uw_baru
        )

        n_mom = Nm1 * Nm1
        n_loc = n_sp * n_mom
        Ntot = Mm1 * n_loc
        c1_a = np.ascontiguousarray((dchi_dxi * P_w).transpose(1, 0, 2, 3).reshape(Mm1, n_loc))
        c2 = -0.5 * gamma_w * dchi_dxi * drz_dpz * dMsqdChi[:, :, None, None]
        al_idx, b_idx, g_idx = np.arange(Mm1), np.arange(Nm1), np.arange(Nm1)

        T2 = T_full[1:-1] ** 2
        if self.C_z_modifier is not None:
            B_loc = T2[:, None, None, None, None, None, None] * (self.C_base_card[None, ...] + self.C_z_modifier(fields_full[1:-1, 0], T_full[1:-1]))
        else:
            B_loc = T2[:, None, None, None, None, None, None] * self.C_base_card[None, ...].copy()

        if self.C_z_local_modifier is not None:
            coeff_z = self.C_z_local_modifier(fields_full[1:-1, 0], T_full[1:-1])
            w_loc = (T2[:, None, None] * coeff_z)[:, :, None, None, :] * self.p1_dimless[None, None, :, :, None]
            for a in range(n_sp):
                for c in range(n_sp):
                    if np.any(coeff_z[:, a, c] != 0.0):
                        B_loc[al_idx[:, None, None], a, b_idx[None, :, None], g_idx[None, None, :],
                              c, b_idx[None, :, None], g_idx[None, None, :]] += w_loc[:, a, :, :, c]

        for a in range(n_sp):
            c2_a = c2[a, :, :, 0, None] * g.D_rz_card[None, :, :]
            for ga in range(Nm1):
                B_loc[al_idx, a, :, ga, a, :, ga] += c2_a

        B_mat = np.ascontiguousarray(B_loc.reshape(Mm1, n_loc, n_loc))
        D_chi = np.ascontiguousarray(g.D_chi_int)

        P_sp = np.zeros((n_mom, n_sp, Mm1, n_sp, Mm1), dtype=float)
        c1_am = c1_a.reshape(Mm1, n_sp, n_mom)
        for a in range(n_sp):
            P_sp[:, a, :, a, :] = c1_am[:, a, :].T[:, :, None] * D_chi[None, :, :]
        B_same_m = B_loc[:, :, b_idx[:, None], g_idx[None, :], :, b_idx[:, None], g_idx[None, :]].reshape(n_mom, Mm1, n_sp, n_sp)
        for a in range(n_sp):
            for c in range(n_sp):
                P_sp[:, a, al_idx, c, al_idx] += B_same_m[:, :, a, c]
        P_inv = np.linalg.inv(P_sp.reshape(n_mom, n_sp * Mm1, n_sp * Mm1))

        def matvec(x):
            X = x.reshape(Mm1, n_loc)
            return (c1_a * (D_chi @ X) + (B_mat @ X[:, :, None])[..., 0]).ravel()

        def psolve(x):
            X_m = np.ascontiguousarray(x.reshape(Mm1, n_sp, n_mom).transpose(2, 1, 0)).reshape(n_mom, n_sp * Mm1, 1)
            return np.ascontiguousarray((P_inv @ X_m)[..., 0].reshape(n_mom, n_sp, Mm1).transpose(2, 1, 0)).ravel()

        rhs = np.ascontiguousarray(source.transpose(1, 0, 2, 3)).reshape(Ntot)
        x0 = self._last_sol if (self._last_sol is not None and self._last_sol.shape == (Ntot,)) else None
        sol, info = gmres(LinearOperator((Ntot, Ntot), matvec=matvec, dtype=float), rhs, x0=x0,
                          M=LinearOperator((Ntot, Ntot), matvec=psolve, dtype=float),
                          rtol=1e-8, atol=0.0, restart=60, maxiter=400)
        if info != 0:
            op = np.zeros((Mm1, n_loc, Mm1, n_loc), dtype=float)
            k_idx = np.arange(n_loc)
            op[:, k_idx, :, k_idx] += (c1_a[:, :, None] * D_chi[:, None, :]).transpose(1, 0, 2)
            op[al_idx, :, al_idx, :] += B_mat
            sol = scipy_solve(op.reshape(Ntot, Ntot), rhs, overwrite_a=True, overwrite_b=True, check_finite=False)
        self._last_sol = sol
        df_card = sol.reshape(Mm1, n_sp, Nm1, Nm1).transpose(1, 0, 2, 3)

        w_mom = (g.w_rz * g.dpz_drz)[None, None, :, None] * (g.w_rp * g.dpp_drp * g.pp)[None, None, None, :] / (4.0 * np.pi**2 * E)
        D00 = np.sum(df_card * w_mom, axis=(2, 3))
        D02 = np.sum(df_card * (pz**2) * w_mom, axis=(2, 3))
        D20 = np.sum(df_card * (E**2) * w_mom, axis=(2, 3))
        D11 = np.sum(df_card * (E * pz) * w_mom, axis=(2, 3))
        if return_residual:
            rel_res = float(np.linalg.norm(matvec(sol) - rhs) / np.linalg.norm(rhs))
            return df_card, D00, D02, D20, D11, rel_res
        return df_card, D00, D02, D20, D11


class WallSolver:
    def __init__(self, model: XSMModel, thermo: XSMThermodynamics, hydro: XSMHydrodynamics,
                 particles, C_base: np.ndarray, C_z_modifier=None, C_z_local_modifier=None,
                 M: int = 24, N: int = 11):
        self.model, self.th, self.hy, self.particles = model, thermo, hydro, particles
        self.M, self.N = M, N
        self.mfp = 50.0 / thermo.Tn
        self.grid = Grid3Scales(M, N, self.mfp, self.mfp, 5.0 / thermo.Tn, thermo.Tn)
        self.boltz = SpectralBoltzmannSolver(self.grid, particles, C_base, C_z_modifier, C_z_local_modifier)

    @staticmethod
    def wall_profile(z, vev_lo, vev_hi, widths, offsets):
        zL = np.clip(z[:, None] / widths[None, :] + offsets[None, :], -300.0, 300.0)
        return vev_lo[None, :] + 0.5 * (vev_hi - vev_lo)[None, :] * (1.0 + np.tanh(zL)), 0.5 * (vev_hi - vev_lo)[None, :] / (widths[None, :] * np.cosh(zL) ** 2)

    def _update_grid(self, widths, offsets, vMid):
        w_thick = 0.5 * (np.max((1.0 - offsets) * widths) - np.min((-1.0 - offsets) * widths))
        w_cent = 0.5 * (np.max((1.0 - offsets) * widths) + np.min((-1.0 - offsets) * widths)) - 0.5 * w_thick * np.log(2.0)
        gamma_w = 1.0 / np.sqrt(1.0 - vMid**2)
        self.grid.update_scales(self.mfp * gamma_w, self.mfp / gamma_w, w_thick, w_cent)

    def _delta_to_Tmunu(self, fields, vMid, D00, D02, D20, D11):
        gam = np.sqrt(gamma_sq(vMid))
        u0, u3, ub0, ub3 = gam, gam * vMid, gam * vMid, gam
        T30, T33 = np.zeros(fields.shape[0]), np.zeros(fields.shape[0])
        for i, p in enumerate(self.particles):
            m2 = p.msq_fn(fields)
            a_u = 3.0 * D20[i] - D02[i] - m2 * D00[i]
            a_ub = 3.0 * D02[i] - D20[i] + m2 * D00[i]
            T30 += p.dofs * 0.5 * (a_u * u3 * u0 + a_ub * ub3 * ub0 + 2.0 * D11[i] * (u3 * ub0 + ub3 * u0))
            T33 += p.dofs * (0.5 * (a_u * u3 * u3 + a_ub * ub3 * ub3 + 4.0 * D11[i] * u3 * ub3) - 0.5 * (m2 * D00[i] + D02[i] - D20[i]))
        return T30, T33

    def _find_plasma_profile(self, c1, c2, vMid, fields, dphidz, D00, D02, D20, D11, Tp, Tm):
        T30, T33 = self._delta_to_Tmunu(fields, vMid, D00, D02, D20, D11)
        s1_arr, s2_arr = c1 - T30, c2 - T33
        kin_arr = 0.5 * np.sum(dphidz**2, axis=1)
        T_prof, v_prof = np.zeros(fields.shape[0]), np.zeros(fields.shape[0])
        T_hi = 2.0 * max(Tp, Tm)
        is_deton = abs(self.th.Tn - Tp) < 1e-10
        for idx in range(fields.shape[0]):
            h, s, kin, s1, s2 = fields[idx, 0], fields[idx, 1], kin_arr[idx], s1_arr[idx], s2_arr[idx]
            def lhs(T):
                w = -T * self.model.dV_dT(h, s, T)
                return kin - self.model.V(h, s, T) - 0.5 * w + 0.5 * np.sqrt(4.0 * s1 * s1 + w * w) - s2
            min_res = minimize_scalar(lhs, bounds=(0.1 * self.th.Tn, T_hi), method="bounded")
            if lhs(min_res.x) >= 0.0:
                T_sol = float(min_res.x)
            else:
                T_m = float(min_res.x)
                mult = min(Tm / T_m, 0.8) if is_deton else max(Tp / T_m, 1.2)
                T_test = T_m * mult
                it = 0
                while lhs(T_test) < 0.0 and it < 60:
                    T_m, T_test = T_test, T_test * mult
                    it += 1
                T_sol = float(brentq(lhs, min(T_m, T_test), max(T_m, T_test), xtol=1e-9, rtol=1e-6)) if lhs(T_test) >= 0.0 else float(min_res.x)
            w_sol = -T_sol * self.model.dV_dT(h, s, T_sol)
            T_prof[idx] = T_sol
            v_prof[idx] = (-w_sol + np.sqrt(4.0 * s1 * s1 + w_sol * w_sol)) / (2.0 * s1)
        return T_prof, v_prof

    def _action(self, widths, offsets, vev_lo, vev_hi, T_prof, D00):
        fields, _ = self.wall_profile(self.grid.xi, vev_lo, vev_hi, widths, offsets)
        V_eq = self.model.V(fields[:, 0], fields[:, 1], T_prof)
        V_out = np.zeros(fields.shape[0])
        for i, p in enumerate(self.particles):
            V_out += 0.5 * p.dofs * p.msq_fn(fields) * D00[i]
        V_ref = 0.5 * (self.model.V(vev_lo[0], vev_lo[1], T_prof[0]) + self.model.V(vev_hi[0], vev_hi[1], T_prof[-1]))
        return self.grid.integrate_chi(V_eq + V_out - V_ref, self.grid.dxi_dchi) + float(np.sum((vev_hi - vev_lo) ** 2 / (6.0 * widths)))

    def wall_pressure(self, vw: float, widths_init=None, offsets_init=None, deltas_init=None, max_iter=15, rtol=0.005):
        c1, c2, Tp, Tm, vMid, _, _ = self.hy.find_hydro_boundaries(vw)
        vev_lo, vev_hi = self.th.vev_low(Tm), self.th.vev_high(Tp)
        self.grid.update_momentum_scale(self.th.Tn)
        widths = np.array([5.0 / self.th.Tn, 5.0 / self.th.Tn]) if widths_init is None else np.array(widths_init, dtype=float)
        offsets = np.array([0.0, 0.0]) if offsets_init is None else np.array(offsets_init, dtype=float)
        self._update_grid(widths, offsets, vMid)
        n_sp, Mm1 = len(self.particles), self.M - 1
        D00, D02, D20, D11 = ([np.zeros((n_sp, Mm1)) for _ in range(4)] if deltas_init is None else [np.array(d, dtype=float) for d in deltas_init])
        pressures, mult = [], 1.0
        L_lo, L_hi = 0.1 / self.th.Tn, 100.0 / self.th.Tn
        xi_prev = self.grid.xi.copy()

        for it in range(max_iter):
            if it > 0:
                self._update_grid(widths, offsets, vMid)
                xi_new = self.grid.xi
                for arr in (D00, D02, D20, D11):
                    for sp in range(n_sp):
                        arr[sp] = np.interp(xi_new, xi_prev, arr[sp])
                xi_prev = xi_new.copy()
            fields, dphidz = self.wall_profile(self.grid.xi, vev_lo, vev_hi, widths, offsets)
            T_prof, v_prof = self._find_plasma_profile(c1, c2, vMid, fields, dphidz, D00, D02, D20, D11, Tp, Tm)
            T_full = np.concatenate([[Tm], T_prof, [Tp]])
            fields_full = np.vstack([vev_lo[None, :], fields, vev_hi[None, :]])
            v_full = np.concatenate([[v_prof[0]], v_prof, [v_prof[-1]]])
            _, D00_n, D02_n, D20_n, D11_n = self.boltz.solve(fields_full, T_full, v_full, vMid)
            D00 = mult * D00_n + (1.0 - mult) * D00
            D02 = mult * D02_n + (1.0 - mult) * D02
            D20 = mult * D20_n + (1.0 - mult) * D20
            D11 = mult * D11_n + (1.0 - mult) * D11

            sol = minimize(
                lambda x: self._action(np.array([x[0], x[1]]), np.array([0.0, x[2]]), vev_lo, vev_hi, T_prof, D00),
                np.array([widths[0], widths[1], offsets[1]]),
                method="Nelder-Mead", bounds=[(L_lo, L_hi), (L_lo, L_hi), (-10.0, 10.0)],
                options={"xatol": 1e-4, "fatol": 1e-4}
            )
            widths = mult * np.array([sol.x[0], sol.x[1]]) + (1.0 - mult) * widths
            offsets = mult * np.array([0.0, sol.x[2]]) + (1.0 - mult) * offsets

            fields, dphidz = self.wall_profile(self.grid.xi, vev_lo, vev_hi, widths, offsets)
            dVh, dVs = self.model.grad_V(fields[:, 0], fields[:, 1], T_prof)
            dVfull = np.column_stack([dVh, dVs])
            for i, p in enumerate(self.particles):
                dVfull += 0.5 * p.dofs * p.dmsq_dphi_fn(fields) * D00[i, :, None]
            P = self.grid.integrate_chi(np.sum(dVfull * dphidz, axis=1), -self.grid.dxi_dchi)
            pressures.append(P)
            if it >= 1:
                err = abs(pressures[-1] - pressures[-2])
                if err < max(rtol * abs(P), 1e-3 * abs(pressures[0]) + 1.0) * mult:
                    break
                if it >= 4 and err > 0.7 * abs(pressures[-2] - pressures[-3]):
                    mult = max(0.25, 0.5 * mult)
        return float(pressures[-1]), widths, offsets, (D00, D02, D20, D11)

    def solve_vw(self, vw_guess=None, xtol=1e-5, rtol_p=0.001):
        v_lte = self.hy.find_vwLTE()
        vw_hi = min(self.hy.vJ - 1e-3, v_lte if v_lte < 1.0 else self.hy.vJ - 1e-3)
        vw_lo = max(0.05, self.hy.vMin + 1e-3)
        state = {"w": None, "o": None, "d": None}
        cache = {}
        def f(vw):
            for k, v in cache.items():
                if abs(vw - k) < 1e-11:
                    return v
            P, w, o, d = self.wall_pressure(vw, state["w"], state["o"], state["d"], rtol=rtol_p)
            state["w"], state["o"], state["d"] = w, o, d
            cache[vw] = P
            return P
        if vw_guess is not None and vw_lo < vw_guess < vw_hi:
            P0 = f(vw_guess)
            step = 0.025
            if P0 < 0.0:
                a, b = vw_guess, min(vw_hi, vw_guess + step)
                Pb = f(b)
                while Pb < 0.0 and b < vw_hi:
                    a, step = b, step * 1.5
                    b = min(vw_hi, b + step); Pb = f(b)
                return (1.0 if Pb < 0.0 else float(brentq(f, a, b, xtol=xtol))), state["w"], state["o"]
            else:
                b, a = vw_guess, max(vw_lo, vw_guess - step)
                Pa = f(a)
                while Pa > 0.0 and a > vw_lo:
                    b, step = a, step * 1.5
                    a = max(vw_lo, a - step); Pa = f(a)
                return (0.0 if Pa > 0.0 else float(brentq(f, a, b, xtol=xtol))), state["w"], state["o"]
        P_hi = f(vw_hi)
        if P_hi < 0.0:
            return 1.0, state["w"], state["o"]
        P_lo = f(vw_lo)
        if P_lo > 0.0:
            return 0.0, state["w"], state["o"]
        return float(brentq(f, vw_lo, vw_hi, xtol=xtol)), state["w"], state["o"]


# =============================================================================
# 5. HTL+Higgs Collision Modifiers (Method 1 AGZ & Method 2 AMY2 Spline)
# =============================================================================
def make_agz_local_modifier(gw: float, c_mag: float, species_mode: str, include_higgs: bool, mode: str):
    n_sp = 3 if species_mode == "tb" else 2
    M_iso = np.zeros((n_sp, n_sp))
    if species_mode == "tb":
        M_iso[0, 0] = +1.0; M_iso[0, 2] = -1.0; M_iso[2, 0] = -1.0; M_iso[2, 2] = +1.0
    else:
        M_iso[0, 0] = +1.0
    m_mag_T = c_mag * gw**2
    mW_reg2 = (11.0 / 12.0) * gw**2
    mD0_2 = ((11.0 / 6.0) if include_higgs else (5.0 / 3.0)) * gw**2
    I_const = mD0_2 / mW_reg2
    pref = gw**2 / (8.0 * np.pi)
    x_gl, w_gl = np.polynomial.legendre.leggauss(48)
    u_gl, wu_gl = 0.5 * (x_gl + 1.0), 0.5 * w_gl
    xg, wg = 2.0 * u_gl / (1.0 - u_gl), 2.0 * wu_gl / (1.0 - u_gl) ** 2
    yt = np.sqrt(2.0) * 173.0 / 246.0

    def chi_F(y):
        Ec = np.minimum(np.sqrt(xg[None, :] ** 2 + np.asarray(y)[:, None] ** 2), 300.0)
        return (6.0 / np.pi**2) * np.sum(wg[None, :] * xg[None, :] ** 2 / (np.exp(Ec) + 2.0 + np.exp(-Ec)), axis=1)

    def chi_B(y):
        Ec = np.minimum(np.sqrt(xg[None, :] ** 2 + np.asarray(y)[:, None] ** 2), 300.0)
        return (3.0 / np.pi**2) * np.sum(wg[None, :] * xg[None, :] ** 2 / np.maximum(np.exp(Ec) - 2.0 + np.exp(-Ec), 1e-30), axis=1)

    def modifier(h_int, T_int):
        mW_T = 0.5 * gw * h_int / T_int
        if mode == "htl_higgs":
            I_htl, _, _, _ = agz_softW_factor(gw, mW_T, m_mag_T, include_higgs=include_higgs)
            dI = pref * (I_htl - I_const)
        elif mode == "htl_sym_only":
            I_htl, _, _, _ = agz_softW_factor(gw, np.zeros_like(mW_T), m_mag_T, include_higgs=include_higgs)
            dI = pref * (I_htl - I_const)
        elif mode == "const_plus_higgs":
            dI = pref * (mD0_2 / (mW_reg2 + mW_T**2) - I_const)
        elif mode == "htl_higgs_mag_mw":
            I_htl, _, _, _ = agz_softW_factor(gw, mW_T, np.sqrt(mW_reg2), include_higgs=include_higgs)
            dI = pref * (I_htl - I_const)
        elif mode == "htl_higgs_mD_z":
            cF = chi_F((yt / np.sqrt(2.0)) * h_int / T_int)
            cB = chi_B(mW_T)
            mD2_z = gw**2 * ((10.5 + 1.5 * cF) / 12.0 + (2.0 / 3.0) * cB + ((1.0 / 6.0) * cB if include_higgs else 0.0))
            mH2, mm2 = mW_T**2, m_mag_T**2
            I_htl = np.log(1.0 + mD2_z / (3.0 * (mH2 + mm2))) + np.log((mH2 + mD2_z) / (mH2 + mD2_z / 3.0))
            dI = pref * (I_htl - I_const)
        else:
            raise ValueError(mode)
        return dI[:, None, None] * M_iso[None, :, :]
    return modifier


def make_amy2_modifier(rW_grid, dC_arr, gw: float, c_mag: float, species_mode: str):
    m_mag_T = c_mag * gw**2
    s_grid = np.log(rW_grid**2 + m_mag_T**2)
    arr = dC_arr if species_mode == "tb" else dC_arr[:, :2, :, :, :2, :, :]
    sp = CubicSpline(s_grid, arr, axis=0)
    s_min, s_max = s_grid[0], s_grid[-1]
    def modifier(h_int, T_int):
        rW = 0.5 * gw * h_int / T_int
        return sp(np.clip(np.log(rW**2 + m_mag_T**2), s_min, s_max))
    return modifier


# =============================================================================
# 6. Parallel Worker Entry Points (fork-shared read-only state)
# =============================================================================
_SHARED = {}


def _build_tensor_job(job):
    kind = job[0]
    if kind == "qcd_top":
        _, gs, N = job
        return job[1:], CollisionIntegrator(N=N).integrate_channels(sm_qcd_top_channels(gs), 1)
    if kind == "ew_base":
        _, key, gs, gw, sp_mode, inc_H, wg_bug, N = job
        ch, ns = sm_qcd_ew_channels(gs, gw, sp_mode, inc_H, wg_bug)
        return key, CollisionIntegrator(N=N).integrate_channels(ch, ns)
    if kind == "softW_const":
        _, key, gw, inc_H, mW_reg2, N = job
        ci = CollisionIntegrator(N=N)
        inv_rz, inv_rp = np.linalg.inv(ci.M_rz), np.linalg.inv(ci.M_rp)
        C = integrate_softW_isospin(ci, gw, inc_H, "only_softW_const", 0.0, 0.0, mW_reg2)
        return key, np.einsum("abgcjk,jd,ke->abgcde", C, inv_rz, inv_rp)
    if kind == "softW_htl_node":
        _, key, ir, rW, c_mag, gw, inc_H, mW_reg2, N = job
        m_mag_T = c_mag * gw**2
        q_sc = max(0.25, min(0.9, float(np.sqrt(rW**2 + m_mag_T**2 + 0.25 * gw**2))))
        ci = CollisionIntegrator(N=N, q_scale=q_sc)
        inv_rz, inv_rp = np.linalg.inv(ci.M_rz), np.linalg.inv(ci.M_rp)
        C = integrate_softW_isospin(ci, gw, inc_H, "only_softW_htl", rW**2, m_mag_T**2, mW_reg2)
        return (key, ir), np.einsum("abgcjk,jd,ke->abgcde", C, inv_rz, inv_rp)
    if kind == "softW_weak_test":
        _, gw_t = job
        mD = np.sqrt(11.0 / 6.0) * gw_t
        mH = 0.5 * mD
        ci = CollisionIntegrator(N=11, n_q=28, n_om=18, n_p2=18, n_alpha=10, n_phi=8, q_scale=max(0.15, mD))
        C = integrate_softW_isospin(ci, gw_t, True, "only_softW_htl", mH**2, 0.0, (11.0 / 12.0) * gw_t**2)
        return gw_t, C
    if kind == "powerlaw_test":
        _, gw_t, mW_reg2 = job
        ci = CollisionIntegrator(N=11, n_q=26, n_om=16, n_p2=16, n_alpha=8, n_phi=6, q_scale=max(0.10, np.sqrt(mW_reg2)))
        C = integrate_softW_isospin(ci, gw_t, False, "only_softW_const", 0.0, 0.0, mW_reg2)
        return gw_t, C
    if kind == "tt_elastic":
        _, gs = job
        ci = CollisionIntegrator(N=11)
        C_el = ci.integrate_channels([_ch(0, 0, 0, 0, -1, -1, -1, -1, "s2u2", 2.0 * (16.0 / 3.0) * gs**4, m2=gs**2)], 1)
        C_loss = ci.integrate_channels([_ch(0, None, None, None, -1, -1, -1, -1, "s2u2", 2.0 * (16.0 / 3.0) * gs**4, m2=gs**2)], 1)
        return "tt_elastic", (C_el, C_loss)
    raise ValueError(kind)


def eval_Tbar_x(x_flat: np.ndarray, M: int) -> np.ndarray:
    """Restricted Chebyshev basis Tbar_j(x) (degrees 2..M, vanishing at x=+-1) used by WallGo."""
    out = np.empty((x_flat.size, M - 1), dtype=float)
    t_prev, t_curr, two_x = np.ones(x_flat.size), x_flat, 2.0 * x_flat
    for j in range(2, M + 1):
        t_next = two_x * t_curr - t_prev
        out[:, j - 2] = (t_next - 1.0) if (j % 2 == 0) else (t_next - x_flat)
        t_prev, t_curr = t_curr, t_next
    return out


def check_wallgo_auto_truncation(ws: WallSolver, vw: float, widths, offsets, deltas):
    """Evaluate WallGo v1.1.1's truncationOption=AUTO spectral-tail convergence rule
    (WallGo/boltzmann.py:386-441 & WallGo/polynomial.py:1008-1017) on the converged
    Cardinal solution df_card without requiring the WallGo package.
    Returns (slopes_dict, triggers_bool).
    """
    c1, c2, Tp, Tm, vMid, _, _ = ws.hy.find_hydro_boundaries(vw)
    vev_lo, vev_hi = ws.th.vev_low(Tm), ws.th.vev_high(Tp)
    ws._update_grid(widths, offsets, vMid)
    fields, dphidz = ws.wall_profile(ws.grid.xi, vev_lo, vev_hi, widths, offsets)
    T_prof, v_prof = ws._find_plasma_profile(c1, c2, vMid, fields, dphidz, *deltas, Tp, Tm)
    df_card, _, _, _, _ = ws.boltz.solve(
        np.vstack([vev_lo[None, :], fields, vev_hi[None, :]]),
        np.concatenate([[Tm], T_prof, [Tp]]),
        np.concatenate([[v_prof[0]], v_prof, [v_prof[-1]]]),
        vMid,
    )
    inv_M_chi = np.linalg.inv(eval_Tbar_x(ws.grid.chi, ws.M))
    c_cheb = np.einsum("ai,bj,gk,sijk->sabg", inv_M_chi, ws.grid.inv_M_rz, ws.grid.inv_M_rp, df_card)
    cut_chi = -((ws.M - 1) // 3)
    cut_mom = -((ws.N - 1) // 3)
    tails = {
        "chi": np.sum(np.abs(c_cheb), axis=(0, 2, 3))[cut_chi:],
        "pz":  np.sum(np.abs(c_cheb), axis=(0, 1, 3))[cut_mom:],
        "pp":  np.sum(np.abs(c_cheb), axis=(0, 1, 2))[cut_mom:],
    }
    slopes = {}
    for axis_name, tail in tails.items():
        slopes[axis_name] = float(np.polyfit(np.arange(len(tail)), np.log(np.maximum(tail, 1e-300)), 1)[0])
    triggers = any(s >= 0.0 for s in slopes.values())
    return slopes, triggers


def solve_vw_wallgo_stale_grid(ws: WallSolver):
    """Standalone reproduction of the WallGo v1.1.1 stale-grid warm-start bug
    (src/WallGo/equationOfMotion.py lines 468, 509, 578, 909):
      1. Evaluates wallPressure at bracket endpoints vmax=vJ and vmin=0.001.
      2. Linearly interpolates wallParamsMin and wallParamsMax for each brentq query.
      3. Calls _update_grid ONCE at entry to wallPressure (line 909) and freezes Grid3Scales
         throughout all fixed-point iterations (rtol=0.1, WallGo default pressRelErrTol).
    """
    tn = ws.th.Tn

    def hydro_bc(vw):
        if vw <= 0.01:
            vp = vm = vw
            Tp = Tm = tn
            wH = ws.th.wH(Tp)
            return -wH * gamma_sq(vp) * vp, ws.th.pH(Tp) + wH * gamma_sq(vp) * vp**2, Tp, Tm, -vw
        c1, c2, Tp, Tm, vMid, _, _ = ws.hy.find_hydro_boundaries(vw)
        return c1, c2, Tp, Tm, vMid

    def wp_frozen(vw, w_in, o_in, d_in=None, max_iter=15, rtol=0.1):
        c1, c2, Tp, Tm, vMid = hydro_bc(vw)
        vev_lo, vev_hi = ws.th.vev_low(Tm), ws.th.vev_high(Tp)
        ws.grid.update_momentum_scale(tn)
        widths = np.array(w_in, dtype=float)
        offsets = np.array(o_in, dtype=float)
        ws._update_grid(widths, offsets, vMid)  # Frozen at entry (WallGo v1.1.1 line 909)
        n_sp, Mm1 = len(ws.particles), ws.M - 1
        D00, D02, D20, D11 = (
            [np.zeros((n_sp, Mm1)) for _ in range(4)]
            if d_in is None
            else [np.array(d, dtype=float) for d in d_in]
        )
        pressures, mult = [], 1.0
        L_lo, L_hi = 0.1 / tn, 100.0 / tn
        for it in range(max_iter):
            widths = np.clip(widths, 1.1 * L_lo, 0.9 * L_hi)
            offsets = np.clip(offsets, -9.0, 9.0)
            fields, dphidz = ws.wall_profile(ws.grid.xi, vev_lo, vev_hi, widths, offsets)
            Tp_branch = Tp + (1e-6 if vw <= 0.01 else 0.0)
            T_prof, v_prof = ws._find_plasma_profile(c1, c2, vMid, fields, dphidz, D00, D02, D20, D11, Tp_branch, Tm)
            T_full = np.concatenate([[Tm], T_prof, [Tp]])
            fields_full = np.vstack([vev_lo[None, :], fields, vev_hi[None, :]])
            v_full = np.concatenate([[v_prof[0]], v_prof, [v_prof[-1]]])
            _, D00_n, D02_n, D20_n, D11_n = ws.boltz.solve(fields_full, T_full, v_full, vMid)
            D00 = mult * D00_n + (1.0 - mult) * D00
            D02 = mult * D02_n + (1.0 - mult) * D02
            D20 = mult * D20_n + (1.0 - mult) * D20
            D11 = mult * D11_n + (1.0 - mult) * D11
            sol = minimize(
                lambda x: ws._action(np.array([x[0], x[1]]), np.array([0.0, x[2]]), vev_lo, vev_hi, T_prof, D00),
                np.array([widths[0], widths[1], offsets[1]]),
                method="Nelder-Mead",
                bounds=[(L_lo, L_hi), (L_lo, L_hi), (-10.0, 10.0)],
                options={"xatol": 1e-4, "fatol": 1e-4},
            )
            widths = mult * np.array([sol.x[0], sol.x[1]]) + (1.0 - mult) * widths
            offsets = mult * np.array([0.0, sol.x[2]]) + (1.0 - mult) * offsets
            fields, dphidz = ws.wall_profile(ws.grid.xi, vev_lo, vev_hi, widths, offsets)
            dVh, dVs = ws.model.grad_V(fields[:, 0], fields[:, 1], T_prof)
            dVfull = np.column_stack([dVh, dVs])
            for i, p in enumerate(ws.particles):
                dVfull += 0.5 * p.dofs * p.dmsq_dphi_fn(fields) * D00[i, :, None]
            P = ws.grid.integrate_chi(np.sum(dVfull * dphidz, axis=1), -ws.grid.dxi_dchi)
            pressures.append(P)
            if it >= 1:
                err = abs(pressures[-1] - pressures[-2])
                if err < max(rtol * abs(P), 1e-8) * mult:
                    break
                if it >= 3 and abs(pressures[-1] - pressures[-3]) < max(rtol * abs(P), 1e-8) * mult:
                    mult *= 0.5
        return float(pressures[-1]), widths, offsets, (D00, D02, D20, D11)

    w0, o0 = np.array([5.0 / tn, 5.0 / tn]), np.array([0.0, 0.0])
    vmax, vmin = ws.hy.vJ, 0.001
    Pmax, wmax, omax, dmax = wp_frozen(vmax, w0, o0)
    Pmin, wmin, omin, dmin = wp_frozen(vmin, w0, o0)

    def f(vw):
        if abs(vw - vmin) < 1e-10:
            return Pmin
        if abs(vw - vmax) < 1e-10:
            return Pmax
        frac = (vw - vmin) / (vmax - vmin)
        wi = wmin + (wmax - wmin) * frac
        oi = omin + (omax - omin) * frac
        di = tuple(dm1 + (dm2 - dm1) * frac for dm1, dm2 in zip(dmin, dmax))
        return wp_frozen(vw, wi, oi, di)[0]

    vw_sol = float(brentq(f, vmin, vmax, xtol=1e-3))
    frac = (vw_sol - vmin) / (vmax - vmin)
    wi = wmin + (wmax - wmin) * frac
    oi = omin + (omax - omin) * frac
    w_thick = 0.5 * (np.max((1.0 - oi) * wi) - np.min((-1.0 - oi) * wi))
    w_cent = 0.5 * (np.max((1.0 - oi) * wi) + np.min((-1.0 - oi) * wi)) - 0.5 * w_thick * np.log(2.0)
    return vw_sol, float(w_thick * tn), float(w_cent * tn), wmax * tn


def _solve_vw_job(job):
    """Run a single wall velocity job (or stale-grid diagnostic) using fork-shared state."""
    if job[0] == "stale_grid":
        _, job_id, lhs_key, p_mode, c_key, M, N = job
        m, th, hy = _SHARED["models"][lhs_key]
        ws = WallSolver(m, th, hy, make_xsm_particles(m, p_mode), _SHARED["tensors"][c_key], M=M, N=N)
        vw_s, grid_wT, grid_cT, wmaxT = solve_vw_wallgo_stale_grid(ws)
        return job_id, vw_s, (grid_wT, grid_cT, float(wmaxT[0]), float(wmaxT[1]))
    job_id, lhs_key, p_mode, c_key, mod_spec, M, N, vw_guess = job
    m, th, hy = _SHARED["models"][lhs_key]
    C_base = _SHARED["tensors"][c_key]
    gw = _SHARED["gw"]
    rW_grid = _SHARED["rW_grid"]
    C_z_mod, C_z_loc = None, None
    if mod_spec is not None:
        mtype = mod_spec[0]
        if mtype == "agz":
            _, c_mag, sp_mode, inc_H, mode_name = mod_spec
            C_z_loc = make_agz_local_modifier(gw, c_mag, sp_mode, inc_H, mode_name)
        elif mtype == "amy2":
            _, dC_key, c_mag, sp_mode = mod_spec
            C_z_mod = make_amy2_modifier(rW_grid, _SHARED["dC"][dC_key], gw, c_mag, sp_mode)
    ws = WallSolver(m, th, hy, make_xsm_particles(m, p_mode), C_base, C_z_mod, C_z_loc, M=M, N=N)
    vw, widths, _ = ws.solve_vw(vw_guess=vw_guess)
    return job_id, float(vw), float(widths[0] * th.Tn)


# =============================================================================
# 7. Main Verification Suite
# =============================================================================
def main():
    t_total = time.time()
    gs = 1.2279920495357861
    gw = 2.0 * 80.379 / 246.0
    mW_reg2 = (11.0 / 12.0) * gw**2
    n_workers = min(20, os.cpu_count() or 4)
    ctx = mp.get_context("fork") if "fork" in mp.get_all_start_methods() else mp.get_context()

    # Published BM:xSM2 benchmark data from arXiv:2510.27691 (doi:10.5281/zenodo.16761243, Fig2Left_xSM_BM1_OutofEq.csv)
    # Columns: (lhs, alpha_pub, vwLTE_pub, t_QCD, e_tQCD, t_EW, e_tEW, tb_EW, e_tbEW)
    BM_XSM2 = [
        (0.72, 0.007040, 0.580505, 0.227195, 0.004064, 0.330515, 0.008419, 0.299396, 0.006922),
        (0.74, 0.008208, 0.586762, 0.280335, 0.002852, 0.355165, 0.009642, 0.335254, 0.011571),
        (0.76, 0.009913, 0.598278, 0.300963, 0.009305, 0.374505, 0.012120, 0.358080, 0.011392),
        (0.78, 0.013210, 0.625907, 0.370986, 0.011387, 0.451689, 0.010569, 0.435068, 0.011203),
        (0.80, 0.021410, 1.000000, 0.516912, 0.009175, 0.562776, 0.004687, 0.554068, 0.003725),
    ]
    rW_grid = np.array([0.0, 0.08, 0.16, 0.28, 0.42, 0.60, 0.80, 1.05, 1.35])

    print("=" * 78)
    print("CHECK 1: Analytical Broken-Phase AGZ Sum Rule, AMY2 Identity & 2D Spectral Limit")
    print("=" * 78)
    t1 = time.time()
    mD2_H = (11.0 / 6.0) * gw**2
    qp = 0.5 * gw
    max_agz_err = 0.0
    for mW_ratio in [0.1, 0.5, 1.0, 2.0]:
        mW2 = (mW_ratio * gw) ** 2
        IT, _ = integrate.quad(lambda x: (2.0 / np.pi) * np.imag(1.0 / (qp**2 + mW2 + pi_T_htl(x, mD2_H))) / x, 1e-12, 1.0 - 1e-12, epsabs=1e-13, epsrel=1e-12)
        IE, _ = integrate.quad(lambda x: -(2.0 / np.pi) * np.imag(1.0 / (qp**2 + mW2 + pi_E_htl(x, mD2_H))) / x, 1e-12, 1.0 - 1e-12, epsabs=1e-13, epsrel=1e-12)
        IT_ex = 1.0 / (qp**2 + mW2) - 1.0 / (qp**2 + mW2 + mD2_H / 3.0)
        IE_ex = 1.0 / (qp**2 + mW2 + mD2_H / 3.0) - 1.0 / (qp**2 + mW2 + mD2_H)
        max_agz_err = max(max_agz_err, abs(IT - IT_ex), abs(IE - IE_ex))
    assert max_agz_err < 1e-10, f"AGZ sum rule error too large: {max_agz_err}"

    # Machine-precision AMY2 azimuthal identity
    x_t, mW2_t, qp_t = 0.43, 0.25 * gw**2, 0.4
    GT = 1.0 / (qp_t**2 + mW2_t + pi_T_htl(x_t, mD2_H))
    GE = 1.0 / (qp_t**2 + mW2_t + pi_E_htl(x_t, mD2_H))
    lhs_sp = (2.0 / np.pi) * (np.imag(GT) - np.imag(GE)) / x_t
    rhs_am = mD2_H * (1.0 - x_t**2) * (abs(GE) ** 2 + 0.5 * abs(GT) ** 2)
    rel_amy_id = abs(lhs_sp - rhs_am) / lhs_sp
    assert rel_amy_id < 1e-14, f"AMY2 azimuthal identity mismatch: {rel_amy_id}"

    # Explicit 4x4 chiral Dirac trace check for AMY2 HTL kernels (s2_htl, u2_htl, s2u2_htl, msu_htl)
    I2, Z2 = np.eye(2, dtype=complex), np.zeros((2, 2), dtype=complex)
    s1 = np.array([[0, 1], [1, 0]], dtype=complex)
    s2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
    s3 = np.array([[1, 0], [0, -1]], dtype=complex)
    gam = [np.block([[Z2, I2], [I2, Z2]]), np.block([[Z2, s1], [-s1, Z2]]),
           np.block([[Z2, s2], [-s2, Z2]]), np.block([[Z2, s3], [-s3, Z2]])]
    PL = 0.5 * (np.eye(4) - 1j * gam[0] @ gam[1] @ gam[2] @ gam[3])
    eta = np.diag([1.0, -1.0, -1.0, -1.0])
    q_d, om_d, p1_d, p2_d, phi_d = 0.7, 0.23, 1.9, 1.4, 0.87
    t_d = om_d**2 - q_d**2
    c1_d, c2_d = (2 * p1_d * om_d - t_d) / (2 * p1_d * q_d), (2 * p2_d * om_d + t_d) / (2 * p2_d * q_d)
    s1_d, s2_d = np.sqrt(1 - c1_d**2), np.sqrt(1 - c2_d**2)
    Q_d = np.array([om_d, 0.0, 0.0, q_d])
    P1_d = np.array([p1_d, p1_d * s1_d, 0.0, p1_d * c1_d])
    P3_d = P1_d - Q_d
    DE_d, DT_d = htl_denominators(q_d, om_d, mD2_H, 0.16, 0.04)
    GE_d, GT_d = 1.0 / DE_d, 1.0 / DT_d
    uT_d = np.array([1.0, 0.0, 0.0, 0.0]) - (om_d / t_d) * Q_d
    PE_d = np.outer(eta @ uT_d, eta @ uT_d) / (uT_d @ eta @ uT_d)
    PT_d = np.diag([0.0, -1.0, -1.0, 0.0])
    D_d = PE_d * GE_d + PT_d * GT_d
    sl = lambda P: sum((eta @ P)[m] * gam[m] for m in range(4))
    T1_d = np.array([[np.trace(sl(P3_d) @ gam[m] @ PL @ sl(P1_d) @ gam[r] @ PL) for r in range(4)] for m in range(4)])
    def _tr_even(ph):
        P2 = np.array([p2_d, p2_d * s2_d * np.cos(ph), p2_d * s2_d * np.sin(ph), p2_d * c2_d])
        P4 = P2 + Q_d
        T2 = np.array([[np.trace(sl(P4) @ gam[m] @ PL @ sl(P2) @ gam[r] @ PL) for r in range(4)] for m in range(4)])
        W = P2 + P4
        return (
            np.einsum("mr,ns,mn,rs->", T1_d, T2, D_d, D_d.conj()).real / 4.0,
            np.einsum("mr,ns,mn,rs->", T1_d, T2.T, D_d, D_d.conj()).real / 4.0,
            np.einsum("mr,n,s,mn,rs->", T1_d, W, W, D_d, D_d.conj()).real / 4.0,
        )
    tr_p, tr_m = _tr_even(phi_d), _tr_even(-phi_d)
    M_LL_dirac, M_LLb_dirac, M_fs_dirac = [0.5 * (a + b) for a, b in zip(tr_p, tr_m)]
    x_d, omx2_d = om_d / q_d, 1.0 - (om_d / q_d) ** 2
    AE_d, AT0_d = omx2_d * (2 * p1_d - om_d) * (2 * p2_d + om_d), 4 * p1_d * p2_d * s1_d * s2_d
    VE2_d, WE2_d = omx2_d * (2 * p1_d - om_d) ** 2, omx2_d * (2 * p2_d + om_d) ** 2
    VT2_d, WT2_d = 4 * p1_d**2 * s1_d**2, 4 * p2_d**2 * s2_d**2
    iDE2_d, iDT2_d = abs(GE_d) ** 2, abs(GT_d) ** 2
    rec_d = (GE_d * GT_d.conjugate()).real
    m0_d = 0.5 * AE_d**2 * iDE2_d + 0.5 * t_d * ((VE2_d + WE2_d) * iDE2_d - (VT2_d + WT2_d) * iDT2_d) + 0.5 * t_d**2 * (iDE2_d + 2.0 * iDT2_d)
    sum_u_d = m0_d - AE_d * AT0_d * np.cos(phi_d) * rec_d + 0.5 * AT0_d**2 * np.cos(phi_d) ** 2 * iDT2_d
    M_LL_ker = 0.5 * sum_u_d - 0.5 * t_d * AE_d * iDT2_d + 0.5 * t_d * AT0_d * np.cos(phi_d) * rec_d
    M_LLb_ker = 0.5 * sum_u_d + 0.5 * t_d * AE_d * iDT2_d - 0.5 * t_d * AT0_d * np.cos(phi_d) * rec_d
    M_fs_ker = 0.25 * AE_d**2 * iDE2_d + 0.25 * t_d * (WE2_d * iDE2_d - WT2_d * iDT2_d) - 0.5 * AE_d * AT0_d * np.cos(phi_d) * rec_d + 0.25 * AT0_d**2 * np.cos(phi_d) ** 2 * iDT2_d
    dirac_err = max(abs(M_LL_ker - M_LL_dirac) / M_LL_dirac, abs(M_LLb_ker - M_LLb_dirac) / M_LLb_dirac, abs(M_fs_ker - M_fs_dirac) / M_fs_dirac)
    assert dirac_err < 1e-13 and M_LL_ker > 0.0 and M_LLb_ker > 0.0 and M_fs_ker > 0.0, f"Dirac trace mismatch: {dirac_err}"

    # Constant-mass WallGo limit & 2D spectral weak-coupling limit (arXiv:1605.07720 Eq. (5.27))
    _, I_con_noH, _, _ = agz_softW_factor(gw, 0.0, 0.5 * gw**2, include_higgs=False)
    _, I_con_H, _, _ = agz_softW_factor(gw, 0.0, 0.5 * gw**2, include_higgs=True)
    assert abs(I_con_noH - 20.0 / 11.0) < 1e-14 and abs(I_con_H - 2.0) < 1e-14
    g2d_005 = gamma_htl_2d(3.0, 0.5 * np.sqrt(11.0 / 6.0) * 0.05, np.sqrt(11.0 / 6.0) * 0.05)
    g2d_phys = gamma_htl_2d(3.0, 0.5 * np.sqrt(11.0 / 6.0) * gw, np.sqrt(11.0 / 6.0) * gw)
    ln5 = np.log(5.0)
    assert abs(g2d_005 / ln5 - 1.0) < 0.02
    print(f"  AGZ sum rule max error (IT, IE)   = {max_agz_err:.2e}  [PASS]")
    print(f"  AMY2 azimuthal identity rel diff  = {rel_amy_id:.2e}  [PASS]")
    print(f"  4x4 chiral Dirac HTL trace err    = {dirac_err:.2e}  [PASS]")
    print(f"  WallGo const-mass factors         = {I_con_noH:.6f} (no Higgs, 20/11), {I_con_H:.6f} (with Higgs, 2.0)  [PASS]")
    print(f"  2D spectral vs AGZ (ln 5={ln5:.4f}): gw=0.05 -> {g2d_005:.4f} ({g2d_005/ln5:.4f}x), gw=0.653 -> {g2d_phys:.4f} ({g2d_phys/ln5:.4f}x) [{time.time()-t1:.2f}s]")

    print("\n" + "=" * 78)
    print(f"CHECK 2: Parallel N=11 Collision Tensors, Symmetry, Positivity & Soft-W Rates ({n_workers} workers)")
    print("=" * 78)
    t2 = time.time()
    tensor_jobs = [
        ("qcd_top", gs, 11),
        ("ew_base", "C_lr_qcd", gs, 0.0, "t", False, False, 11),
        ("ew_base", "C_t_ex",   gs, gw,  "t", False, False, 11),
        ("ew_base", "C_t_wg",   gs, gw,  "t", False, True,  11),
        ("ew_base", "C_tb_ex",  gs, gw,  "tb", False, False, 11),
        ("ew_base", "C_tb_wg",  gs, gw,  "tb", False, True,  11),
        ("ew_base", "C_tb_H",   gs, gw,  "tb", True,  False, 11),
        ("ew_base", "C_tb9",    gs, gw,  "tb", False, False, 9),
        ("softW_const", "C_con_noH_card", gw, False, mW_reg2, 11),
        ("softW_const", "C_con_H_card",   gw, True,  mW_reg2, 11),
        ("tt_elastic", gs),
        ("softW_weak_test", 0.1),
        ("softW_weak_test", 0.3),
        ("softW_weak_test", gw),
        ("powerlaw_test", 0.05, (11.0 / 12.0) * 0.05**2),
        ("powerlaw_test", 0.10, (11.0 / 12.0) * 0.10**2),
        ("powerlaw_test", 0.20, (11.0 / 12.0) * 0.20**2),
    ]
    for cm in [0.25, 0.5, 1.0]:
        for ir, rW in enumerate(rW_grid):
            tensor_jobs.append(("softW_htl_node", f"dC_{cm}", ir, float(rW), cm, gw, False, mW_reg2, 11))
    for ir, rW in enumerate(rW_grid):
        tensor_jobs.append(("softW_htl_node", "dC_H_0.5", ir, float(rW), 0.5, gw, True, mW_reg2, 11))

    tensors = {}
    htl_nodes = {k: [None] * len(rW_grid) for k in ("dC_0.25", "dC_0.5", "dC_1.0", "dC_H_0.5")}
    weak_C, pl_C = {}, {}
    with ProcessPoolExecutor(max_workers=n_workers, mp_context=ctx) as ex:
        for job, (key, val) in zip(tensor_jobs, ex.map(_build_tensor_job, tensor_jobs)):
            kind = job[0]
            if kind == "qcd_top":
                tensors["C_t_qcd"] = val
            elif kind in ("ew_base", "softW_const"):
                tensors[key] = val
            elif kind == "softW_htl_node":
                htl_nodes[key[0]][key[1]] = val
            elif kind == "softW_weak_test":
                weak_C[key] = val
            elif kind == "powerlaw_test":
                pl_C[key] = val
            elif kind == "tt_elastic":
                C_el, C_loss = val

    dC_dict = {
        "0.25":  np.array([n - tensors["C_con_noH_card"] for n in htl_nodes["dC_0.25"]]),
        "0.5":   np.array([n - tensors["C_con_noH_card"] for n in htl_nodes["dC_0.5"]]),
        "1.0":   np.array([n - tensors["C_con_noH_card"] for n in htl_nodes["dC_1.0"]]),
        "H_0.5": np.array([n - tensors["C_con_H_card"]   for n in htl_nodes["dC_H_0.5"]]),
    }
    print(f"  Built all {len(tensor_jobs)} collision tensors & 4 AMY2 HTL spline tables in {time.time()-t2:.2f}s")

    # Structural unit tests
    rel_lr = float(np.linalg.norm((tensors["C_lr_qcd"][0, :, :, 0] + tensors["C_lr_qcd"][0, :, :, 1]) - tensors["C_t_qcd"][0, :, :, 0]) / np.linalg.norm(tensors["C_t_qcd"][0, :, :, 0]))
    assert rel_lr < 1e-14, f"(tL+tR) QCD mismatch: {rel_lr}"

    _, _, pz11, pp11, _, _ = momentum_grid(11)
    M_rz11, M_rp11 = basis_change_matrices_momentum(11)
    inv_rz11, inv_rp11 = np.linalg.inv(M_rz11), np.linalg.inv(M_rp11)
    p1_g = np.hypot(pz11[:, None], pp11[None, :])
    w_f = f_1pmf(p1_g, -1)
    core = p1_g < 4.5
    zm_res = {}
    for nm, chi in [("1", np.ones_like(p1_g)), ("pz", pz11[:, None] * np.ones_like(p1_g)), ("p", p1_g)]:
        cv = inv_rz11 @ (w_f * chi) @ inv_rp11.T
        zm_res[nm] = float(np.linalg.norm(np.einsum("bgjk,jk->bg", C_el[0, :, :, 0], cv)[core]) / np.linalg.norm(np.einsum("bgjk,jk->bg", C_loss[0, :, :, 0], cv)[core]))
    assert zm_res["1"] < 0.01 and zm_res["pz"] < 0.03 and zm_res["p"] < 0.05

    asym_tb, min_eig_tb, max_eig_tb = check_smooth_detailed_balance(tensors["C_tb_ex"], 11, [6, 6, 6], [-1, -1, -1])
    assert asym_tb < 0.02 and min_eig_tb > 0.0

    # 5D AMY2 HTL weak-coupling convergence & C-symmetry singlet decoupling
    c_w = inv_rz11 @ w_f @ inv_rp11.T
    b0, g0 = 7, 4
    p1_0 = float(p1_g[b0, g0])
    print(f"  (tL+tR) QCD vs Top(12) rel diff   = {rel_lr:.3e}  [PASS]")
    print(f"  Elastic t t->t t zero modes (1,pz,p) = {zm_res['1']:.3e}, {zm_res['pz']:.3e}, {zm_res['p']:.3e}  [PASS]")
    print(f"  tb_EW detailed balance asym       = {asym_tb:.3e}, min_eig = {min_eig_tb:.3e} > 0  [PASS]")
    for gw_t in [0.1, 0.3, gw]:
        pref_t = 2.0 * (gw_t**2 * p1_0 / (8.0 * np.pi)) * w_f[b0, g0]
        I_tr = float(np.einsum("bgjk,jk->bg", weak_C[gw_t][0, :, :, 0] - weak_C[gw_t][0, :, :, 2], c_w)[b0, g0] / pref_t)
        I_si = float(np.einsum("bgjk,jk->bg", weak_C[gw_t][0, :, :, 0] + weak_C[gw_t][0, :, :, 2], c_w)[b0, g0] / pref_t)
        assert abs(I_si / I_tr) < 1e-3, f"Singlet failed to decouple: {I_si/I_tr}"
        if gw_t == 0.1:
            assert abs(I_tr / ln5 - 1.0) < 0.03
        print(f"  5D AMY2 weak-coupling gw={gw_t:.4f}: I_triplet={I_tr:.5f} (AGZ ln5={ln5:.5f}, ratio={I_tr/ln5:.4f}), singlet/triplet={I_si/I_tr:+.4e}  [PASS]")

    # Power-law scaling check (arXiv:2510.27691 Fig. 4 left: C_P / gw^4 ~ gw^{-a} with a ~ 2)
    pl_vals = []
    for gw_t in [0.05, 0.10, 0.20]:
        val = float(np.einsum("bgjk,jk->bg", pl_C[gw_t][0, :, :, 0] - pl_C[gw_t][0, :, :, 2], c_w)[b0, g0] / (gw_t**4))
        pl_vals.append(val)
    a_fit = float(-np.polyfit(np.log([0.05, 0.10, 0.20]), np.log(pl_vals), 1)[0])
    assert 1.90 < a_fit < 2.15, f"Unexpected power-law exponent: {a_fit}"
    print(f"  Power-law scaling (gw=0.05,0.10,0.20): ratios = 1.0000, {pl_vals[1]/pl_vals[0]:.4f}, {pl_vals[2]/pl_vals[0]:.4f} -> exponent a={a_fit:.3f} (asymptotic LP=2.00)  [PASS]")

    # Dimensionless soft-W rate table at p1 = 1.624 T (no Higgs, WallGo baseline I_const_LP = 20/11 = 1.8182)
    pref_0 = 2.0 * (gw**2 * p1_0 / (8.0 * np.pi)) * w_f[b0, g0]
    C_con_card = tensors["C_con_noH_card"]
    I_con_num = float(np.einsum("bgde,de->bg", C_con_card[0, :, :, 0] - C_con_card[0, :, :, 2], w_f)[b0, g0] / pref_0)
    print(f"\n  Soft-W+- dimensionless factor I(rW = mW/T) at p1={p1_0:.3f}T (I_const_LP={I_con_noH:.4f}, I_const_num={I_con_num:.4f}):")
    print("  rW    | I_AGZ(0.25) I_AMY2(0.25) | I_AGZ(0.50) I_AMY2(0.50) [I_T, I_E] | I_AGZ(1.00) I_AMY2(1.00)")
    for ir in [0, 2, 4, 5, 6, 7, 8]:
        rW = rW_grid[ir]
        vals = {}
        for cm in ("0.25", "0.5", "1.0"):
            I_a, _, IT_a, IE_a = agz_softW_factor(gw, rW, float(cm) * gw**2, False)
            dI_m = float(np.einsum("bgde,de->bg", dC_dict[cm][ir, 0, :, :, 0] - dC_dict[cm][ir, 0, :, :, 2], w_f)[b0, g0] / pref_0)
            vals[cm] = (float(I_a), I_con_num + dI_m, float(IT_a), float(IE_a))
        print(f"  {rW:4.2f}  | {vals['0.25'][0]:10.4f}  {vals['0.25'][1]:11.4f}  | {vals['0.5'][0]:10.4f}  {vals['0.5'][1]:11.4f} [{vals['0.5'][2]:.3f},{vals['0.5'][3]:.3f}] | {vals['1.0'][0]:10.4f}  {vals['1.0'][1]:11.4f}")

    print("\n" + "=" * 78)
    print("CHECK 3: BM:xSM2 Effective Potential & Hydrodynamics Validation")
    print("=" * 78)
    t3 = time.time()
    models_map = {}
    meta_map = {}
    for row in BM_XSM2:
        lhs, al_pub, lte_pub = row[0], row[1], row[2]
        m = XSMModel(85.0, lhs, 1.0)
        tc = m.find_Tc()
        tn = recover_Tn(m, al_pub)
        th = XSMThermodynamics(m, tn, n_pts=90)
        hy = XSMHydrodynamics(th)
        lte = hy.find_vwLTE()
        vn = th.vev_low(tn)[0]
        assert abs(lte - lte_pub) < 3e-4, f"vwLTE mismatch at lhs={lhs}: {lte} vs {lte_pub}"
        k_lhs = f"{lhs:.2f}"
        models_map[k_lhs] = (m, th, hy)
        meta_map[k_lhs] = dict(lhs=lhs, Tc=tc, Tn=tn, alpha_n=th.alpha_n, vn_T=vn / tn, mW_T=0.5 * gw * vn / tn, vJ=hy.vJ, vwLTE=lte, row=row)
        print(f"  lhs={lhs:.2f}: Tc={tc:7.3f}, Tn={tn:7.3f}, alpha={th.alpha_n:.6f} (pub {al_pub:.6f}), vn/Tn={vn/tn:.3f}, mW/T={0.5*gw*vn/tn:.3f}, vwLTE={lte:.6f} (pub {lte_pub:.6f}) [PASS]")
    # Verify LTE runaway jump at lhs=0.79 -> 0.80
    m79 = XSMModel(85.0, 0.79, 1.0)
    tn79 = recover_Tn(m79, 0.016418)
    lte79 = XSMHydrodynamics(XSMThermodynamics(m79, tn79, n_pts=90)).find_vwLTE()
    assert abs(lte79 - 0.652295) < 5e-4 and abs(meta_map["0.80"]["vwLTE"] - 1.0) < 1e-12
    print(f"  LTE runaway threshold check: lhs=0.79 -> vwLTE={lte79:.6f} (pub 0.652295), lhs=0.80 -> 1.000000  [PASS, {time.time()-t3:.2f}s]")

    print("\n" + "=" * 78)
    print("CHECK 4: GMRES PDE Residual & History-Independence Verification")
    print("=" * 78)
    m74, th74, hy74 = models_map["0.74"]
    ws_chk = WallSolver(m74, th74, hy74, make_xsm_particles(m74, "tb_ew"), tensors["C_tb_ex"], M=24, N=11)
    P_cold, w1, o1, d1 = ws_chk.wall_pressure(0.335, rtol=0.005)
    P_warm, _, _, _ = ws_chk.wall_pressure(0.335, widths_init=w1 * 0.85, offsets_init=o1, deltas_init=d1, rtol=0.005)
    rel_hist = abs(P_warm - P_cold) / abs(P_cold)
    c1, c2, Tp, Tm, vMid, _, _ = hy74.find_hydro_boundaries(0.335)
    vev_lo, vev_hi = th74.vev_low(Tm), th74.vev_high(Tp)
    fields, dphidz = ws_chk.wall_profile(ws_chk.grid.xi, vev_lo, vev_hi, w1, o1)
    T_prof, v_prof = ws_chk._find_plasma_profile(c1, c2, vMid, fields, dphidz, *d1, Tp, Tm)
    _, _, _, _, _, pde_res = ws_chk.boltz.solve(
        np.vstack([vev_lo[None, :], fields, vev_hi[None, :]]),
        np.concatenate([[Tm], T_prof, [Tp]]),
        np.concatenate([[v_prof[0]], v_prof, [v_prof[-1]]]),
        vMid, return_residual=True
    )
    assert pde_res < 1e-7 and rel_hist < 1e-3
    print(f"  GMRES Cardinal PDE relative residual = {pde_res:.3e} (< 1e-7)  [PASS]")
    print(f"  wall_pressure history independence (vw=0.335): P_cold={P_cold:.2f}, P_warm={P_warm:.2f} (rel={rel_hist:.2e})  [PASS]")

    # Check 4b part 1: WallGo AUTO spectral-tail slope rule on converged M=30, N=11 solution at lhs=0.72
    m72, th72, hy72 = models_map["0.72"]
    ws72_30 = WallSolver(m72, th72, hy72, make_xsm_particles(m72, "t_qcd"), tensors["C_t_qcd"], M=30, N=11)
    vw72_30, w72_30, o72_30 = ws72_30.solve_vw(vw_guess=0.273)
    _, w72_30, o72_30, d72_30 = ws72_30.wall_pressure(vw72_30, w72_30, o72_30)
    auto_slopes, auto_triggers = check_wallgo_auto_truncation(ws72_30, vw72_30, w72_30, o72_30, d72_30)
    assert not auto_triggers, f"Unexpected AUTO trigger on updated M=30 grid: {auto_slopes}"
    print(f"  lhs=0.72 t_QCD (M=30, N=11) converged vw={vw72_30:.5f}; WallGo AUTO tail slopes: "
          f"chi={auto_slopes['chi']:+.4f}, pz={auto_slopes['pz']:+.4f}, pp={auto_slopes['pp']:+.4f} -> triggers={auto_triggers}  [PASS]")
    # Check shock heating T+(vJ), T-(vJ) vs Tc across all 5 BM:xSM2 points
    shock_info = {}
    for row in BM_XSM2:
        k = f"{row[0]:.2f}"
        _, _, hy_k = models_map[k]
        _, _, Tp_k, Tm_k, _, _, _ = hy_k.find_hydro_boundaries(hy_k.vJ)
        Tc_k = meta_map[k]["Tc"]
        shock_info[k] = (hy_k.vJ, Tp_k, Tm_k, Tc_k)
        if row[0] <= 0.76:
            assert Tp_k > Tc_k and Tm_k > Tc_k
        else:
            assert Tm_k < Tc_k
    print("  Shock heating at v_max=v_J across BM:xSM2 (T- > Tc for lhs<=0.76, T- < Tc for lhs>=0.78):")
    for row in BM_XSM2:
        k = f"{row[0]:.2f}"
        vJ_k, Tp_k, Tm_k, Tc_k = shock_info[k]
        print(f"    lhs={k}: vJ={vJ_k:.4f}, T+={Tp_k:6.2f} GeV, T-={Tm_k:6.2f} GeV vs Tc={Tc_k:6.2f} GeV (T- - Tc = {Tm_k - Tc_k:+5.2f} GeV)")

    # Share read-only state with forked workers
    _SHARED["models"] = models_map
    _SHARED["tensors"] = tensors
    _SHARED["dC"] = dC_dict
    _SHARED["gw"] = gw
    _SHARED["rW_grid"] = rW_grid

    print("\n" + "=" * 78)
    print(f"CHECK 5 & 6: Full BM:xSM2 Scan, Ablations & Spectral Convergence ({n_workers} workers)")
    print("=" * 78)
    t5 = time.time()

    # Wave 1: All M=24 baselines (27 jobs) in parallel
    wave1 = []
    for row in BM_XSM2:
        k = f"{row[0]:.2f}"
        wave1.append((("base", k, "t_QCD"),       k, "t_qcd", "C_t_qcd", None, 24, 11, row[3]))
        wave1.append((("base", k, "t_EW_exact"),  k, "t_ew",  "C_t_ex",  None, 24, 11, row[5]))
        wave1.append((("base", k, "t_EW_wgBug"),  k, "t_ew",  "C_t_wg",  None, 24, 11, row[5]))
        wave1.append((("base", k, "tb_EW_exact"), k, "tb_ew", "C_tb_ex", None, 24, 11, row[7]))
        wave1.append((("base", k, "tb_EW_wgBug"), k, "tb_ew", "C_tb_wg", None, 24, 11, row[7]))
    for k in ("0.74", "0.78"):
        wave1.append((("ab_H", k, "const"), k, "tb_ew", "C_tb_H", None, 24, 11, meta_map[k]["row"][7]))

    res = {}
    stale_meta = {}
    LhT_tb = {}
    with ProcessPoolExecutor(max_workers=n_workers, mp_context=ctx) as ex:
        for job_id, vw, lh_t in ex.map(_solve_vw_job, wave1):
            res[job_id] = vw
            if job_id[0] == "base" and job_id[2] == "tb_EW_exact":
                LhT_tb[job_id[1]] = lh_t
    res[("conv72", "M24", "t_QCD")] = res[("base", "0.72", "t_QCD")]
    res[("conv72", "M30", "t_QCD")] = vw72_30

    # Wave 2: Place longest diagnostic & M=60 jobs FIRST so they overlap with fast AGZ/AMY2 jobs
    wave2 = [
        ("stale_grid", ("stale72", "t_EW",  "M30"), "0.72", "t_ew",  "C_t_wg",  30, 11),
        ("stale_grid", ("stale72", "t_QCD", "M50"), "0.72", "t_qcd", "C_t_qcd", 50, 11),
        ("stale_grid", ("stale72", "tb_EW", "M30"), "0.72", "tb_ew", "C_tb_wg", 30, 11),
        ("stale_grid", ("stale72", "t_QCD", "M30"), "0.72", "t_qcd", "C_t_qcd", 30, 11),
        ("stale_grid", ("stale_all", "0.74", "M30"), "0.74", "t_qcd", "C_t_qcd", 30, 11),
        ("stale_grid", ("stale_all", "0.76", "M30"), "0.76", "t_qcd", "C_t_qcd", 30, 11),
        ("stale_grid", ("stale_all", "0.78", "M30"), "0.78", "t_qcd", "C_t_qcd", 30, 11),
        ("stale_grid", ("stale_all", "0.80", "M30"), "0.80", "t_qcd", "C_t_qcd", 30, 11),
        (("conv72", "M60", "t_QCD"),       "0.72", "t_qcd", "C_t_qcd", None, 60, 11, 0.273),
        (("conv72", "M40", "t_QCD"),       "0.72", "t_qcd", "C_t_qcd", None, 40, 11, 0.273),
        (("conv72", "M20", "t_QCD"),       "0.72", "t_qcd", "C_t_qcd", None, 20, 11, 0.273),
        (("conv72", "M30", "t_EW_wgBug"),  "0.72", "t_ew",  "C_t_wg",  None, 30, 11, 0.354),
        (("conv72", "M30", "tb_EW_wgBug"), "0.72", "tb_ew", "C_tb_wg", None, 30, 11, 0.336),
    ]
    for row in BM_XSM2:
        k = f"{row[0]:.2f}"
        vt0, vtb0 = res[("base", k, "t_EW_exact")], res[("base", k, "tb_EW_exact")]
        for cm in (0.25, 0.5, 0.7, 1.0):
            wave2.append((("AGZ_t",  k, str(cm)), k, "t_ew",  "C_t_ex",  ("agz", cm, "t",  False, "htl_higgs"), 24, 11, vt0))
            wave2.append((("AGZ_tb", k, str(cm)), k, "tb_ew", "C_tb_ex", ("agz", cm, "tb", False, "htl_higgs"), 24, 11, vtb0))
        for cm in (0.25, 0.5, 1.0):
            wave2.append((("AMY2_t",  k, str(cm)), k, "t_ew",  "C_t_ex",  ("amy2", str(cm), cm, "t"),  24, 11, vt0))
            wave2.append((("AMY2_tb", k, str(cm)), k, "tb_ew", "C_tb_ex", ("amy2", str(cm), cm, "tb"), 24, 11, vtb0))
    for k in ("0.74", "0.78"):
        vt0, vtb0, vh0 = res[("base", k, "t_EW_exact")], res[("base", k, "tb_EW_exact")], res[("ab_H", k, "const")]
        for mode_name in ("htl_sym_only", "const_plus_higgs", "htl_higgs_mag_mw", "htl_higgs_mD_z"):
            wave2.append((("ab_t",  k, mode_name), k, "t_ew",  "C_t_ex",  ("agz", 0.5, "t",  False, mode_name), 24, 11, vt0))
            wave2.append((("ab_tb", k, mode_name), k, "tb_ew", "C_tb_ex", ("agz", 0.5, "tb", False, mode_name), 24, 11, vtb0))
        wave2.append((("ab_H", k, "AGZ_0.5"),  k, "tb_ew", "C_tb_H", ("agz", 0.5, "tb", True, "htl_higgs"), 24, 11, vh0))
        wave2.append((("ab_H", k, "AMY2_0.5"), k, "tb_ew", "C_tb_H", ("amy2", "H_0.5", 0.5, "tb"),           24, 11, vh0))
    # Convergence checks at lhs=0.74 (M=20, 30 at N=11; M=24 at N=9)
    v74 = res[("base", "0.74", "tb_EW_exact")]
    for M_c in (20, 30):
        wave2.append((("conv", f"M{M_c}_N11", "base"),     "0.74", "tb_ew", "C_tb_ex", None,                              M_c, 11, v74))
        wave2.append((("conv", f"M{M_c}_N11", "AGZ_0.5"),  "0.74", "tb_ew", "C_tb_ex", ("agz", 0.5, "tb", False, "htl_higgs"), M_c, 11, v74))
        wave2.append((("conv", f"M{M_c}_N11", "AMY2_0.5"), "0.74", "tb_ew", "C_tb_ex", ("amy2", "0.5", 0.5, "tb"),        M_c, 11, v74))
    wave2.append((("conv", "M24_N9", "base"),    "0.74", "tb_ew", "C_tb9", None,                              24, 9, v74))
    wave2.append((("conv", "M24_N9", "AGZ_0.5"), "0.74", "tb_ew", "C_tb9", ("agz", 0.5, "tb", False, "htl_higgs"), 24, 9, v74))

    with ProcessPoolExecutor(max_workers=n_workers, mp_context=ctx) as ex:
        for job_id, vw, extra in ex.map(_solve_vw_job, wave2):
            res[job_id] = vw
            if job_id[0] in ("stale72", "stale_all"):
                stale_meta[job_id] = extra
    print(f"  Completed all {len(wave1)+len(wave2)} wall-velocity solves in {time.time()-t5:.1f}s!\n")

    # Print & Assert BM:xSM2 Full Results
    for row in BM_XSM2:
        k = f"{row[0]:.2f}"
        mt = meta_map[k]
        v_qcd = res[("base", k, "t_QCD")]
        v_te  = res[("base", k, "t_EW_exact")]
        v_teb = res[("base", k, "t_EW_wgBug")]
        v_tb  = res[("base", k, "tb_EW_exact")]
        v_tbb = res[("base", k, "tb_EW_wgBug")]
        print(f"--- lhs={k} (Tn={mt['Tn']:.2f} GeV, vn/Tn={mt['vn_T']:.3f}, mW/T={mt['mW_T']:.3f}, Lh*T={LhT_tb[k]:.2f}) ---")
        print(f"  t_QCD : {v_qcd:.4f} (pub {row[3]:.4f}+-{row[4]:.4f})")
        print(f"  t_EW  : Csym={v_te:.4f}, wgBug={v_teb:.4f} (bug={v_teb-v_te:+.4f}), pub={row[5]:.4f}+-{row[6]:.4f}")
        print(f"          AGZ [0.25/0.5/0.7/1.0]: {res[('AGZ_t',k,'0.25')]:.4f} / {res[('AGZ_t',k,'0.5')]:.4f} / {res[('AGZ_t',k,'0.7')]:.4f} / {res[('AGZ_t',k,'1.0')]:.4f} "
              f"(d@0.5={res[('AGZ_t',k,'0.5')]-v_te:+.4f}, {(res[('AGZ_t',k,'0.5')]/v_te-1)*100:+.2f}%, "
              f"[1.0,0.25]=[{res[('AGZ_t',k,'1.0')]-v_te:+.4f}, {res[('AGZ_t',k,'0.25')]-v_te:+.4f}])")
        print(f"          AMY2[0.25/0.5/1.0]    : {res[('AMY2_t',k,'0.25')]:.4f} / {res[('AMY2_t',k,'0.5')]:.4f} / {res[('AMY2_t',k,'1.0')]:.4f} "
              f"(d@0.5={res[('AMY2_t',k,'0.5')]-v_te:+.4f}, {(res[('AMY2_t',k,'0.5')]/v_te-1)*100:+.2f}%, "
              f"[1.0,0.25]=[{res[('AMY2_t',k,'1.0')]-v_te:+.4f}, {res[('AMY2_t',k,'0.25')]-v_te:+.4f}])")
        print(f"  tb_EW : Csym={v_tb:.4f}, wgBug={v_tbb:.4f} (bug={v_tbb-v_tb:+.4f}), pub={row[7]:.4f}+-{row[8]:.4f}")
        print(f"          AGZ [0.25/0.5/0.7/1.0]: {res[('AGZ_tb',k,'0.25')]:.4f} / {res[('AGZ_tb',k,'0.5')]:.4f} / {res[('AGZ_tb',k,'0.7')]:.4f} / {res[('AGZ_tb',k,'1.0')]:.4f} "
              f"(d@0.5={res[('AGZ_tb',k,'0.5')]-v_tb:+.4f}, {(res[('AGZ_tb',k,'0.5')]/v_tb-1)*100:+.2f}%, "
              f"[1.0,0.25]=[{res[('AGZ_tb',k,'1.0')]-v_tb:+.4f}, {res[('AGZ_tb',k,'0.25')]-v_tb:+.4f}])")
        print(f"          AMY2[0.25/0.5/1.0]    : {res[('AMY2_tb',k,'0.25')]:.4f} / {res[('AMY2_tb',k,'0.5')]:.4f} / {res[('AMY2_tb',k,'1.0')]:.4f} "
              f"(d@0.5={res[('AMY2_tb',k,'0.5')]-v_tb:+.4f}, {(res[('AMY2_tb',k,'0.5')]/v_tb-1)*100:+.2f}%, "
              f"[1.0,0.25]=[{res[('AMY2_tb',k,'1.0')]-v_tb:+.4f}, {res[('AMY2_tb',k,'0.25')]-v_tb:+.4f}])")

        # Strict physics & benchmark assertions
        if row[0] >= 0.74:
            assert abs(v_teb - row[5]) < max(0.005, 1.0 * row[6]), f"t_EW wgBug mismatch at {k}"
            assert abs(v_tbb - row[7]) < max(0.005, 1.0 * row[8]), f"tb_EW wgBug mismatch at {k}"
        assert res[("AGZ_t", k, "0.25")] > res[("AGZ_t", k, "0.5")] > res[("AGZ_t", k, "0.7")] > res[("AGZ_t", k, "1.0")]
        assert res[("AGZ_tb", k, "0.25")] > res[("AGZ_tb", k, "0.5")] > res[("AGZ_tb", k, "0.7")] > res[("AGZ_tb", k, "1.0")]
        assert res[("AMY2_t", k, "0.25")] > res[("AMY2_t", k, "0.5")] > res[("AMY2_t", k, "1.0")]
        assert res[("AMY2_tb", k, "0.25")] > res[("AMY2_tb", k, "0.5")] > res[("AMY2_tb", k, "1.0")]
        assert abs((res[("AMY2_tb", k, "0.5")] - v_tb) - (res[("AGZ_tb", k, "0.5")] - v_tb)) < 0.0015
        assert abs((res[("AMY2_t", k, "0.5")] - v_te) - (res[("AGZ_t", k, "0.5")] - v_te)) < 0.0015
        if row[0] >= 0.74:
            assert abs(res[("AGZ_tb", k, "0.5")] - v_tb) < abs(res[("AGZ_t", k, "0.5")] - v_te)
            assert abs(res[("AMY2_tb", k, "0.5")] - v_tb) < abs(res[("AMY2_t", k, "0.5")] - v_te)

    # Print & Assert Ablations
    print("\n  Physical Mechanism Ablations (c_M = 0.5):")
    for k in ("0.74", "0.78"):
        vt0, vtb0 = res[("base", k, "t_EW_exact")], res[("base", k, "tb_EW_exact")]
        print(f"  lhs={k} (base t={vt0:.4f}, tb={vtb0:.4f}):")
        for mode_name in ("htl_sym_only", "const_plus_higgs", "htl_higgs_mag_mw", "htl_higgs_mD_z"):
            vt, vtb = res[("ab_t", k, mode_name)], res[("ab_tb", k, mode_name)]
            print(f"    {mode_name:18s}: t={vt:.4f} ({vt-vt0:+.4f}, {(vt/vt0-1)*100:+.2f}%) | tb={vtb:.4f} ({vtb-vtb0:+.4f}, {(vtb/vtb0-1)*100:+.2f}%)")
        assert res[("ab_tb", k, "htl_sym_only")] > vtb0 and res[("ab_tb", k, "const_plus_higgs")] < vtb0
        assert res[("ab_tb", k, "htl_higgs_mag_mw")] < res[("ab_tb", k, "const_plus_higgs")]
        assert res[("ab_tb", k, "htl_higgs_mD_z")] < res[("AGZ_tb", k, "0.5")]
        vh0, vha, vhm = res[("ab_H", k, "const")], res[("ab_H", k, "AGZ_0.5")], res[("ab_H", k, "AMY2_0.5")]
        print(f"    {'with_higgs_bath_tb':18s}: const={vh0:.4f}, AGZ(0.5)={vha:.4f} ({vha-vh0:+.4f}, {(vha/vh0-1)*100:+.2f}%), AMY2(0.5)={vhm:.4f} ({vhm-vh0:+.4f}, {(vhm/vh0-1)*100:+.2f}%)")

    # Print & Assert Spectral Convergence
    print("\n  Spectral Basis Convergence Check (tb_EW, lhs=0.74, c_M=0.5):")
    d_agz_24 = res[("AGZ_tb", "0.74", "0.5")] - res[("base", "0.74", "tb_EW_exact")]
    d_amy_24 = res[("AMY2_tb", "0.74", "0.5")] - res[("base", "0.74", "tb_EW_exact")]
    d_agz_20 = res[("conv", "M20_N11", "AGZ_0.5")] - res[("conv", "M20_N11", "base")]
    d_amy_20 = res[("conv", "M20_N11", "AMY2_0.5")] - res[("conv", "M20_N11", "base")]
    d_agz_30 = res[("conv", "M30_N11", "AGZ_0.5")] - res[("conv", "M30_N11", "base")]
    d_amy_30 = res[("conv", "M30_N11", "AMY2_0.5")] - res[("conv", "M30_N11", "base")]
    d_agz_n9 = res[("conv", "M24_N9",  "AGZ_0.5")] - res[("conv", "M24_N9",  "base")]
    print(f"    M=20, N=11: base={res[('conv','M20_N11','base')]:.5f}, d_AGZ={d_agz_20:+.5f}, d_AMY2={d_amy_20:+.5f}")
    print(f"    M=24, N=11: base={res[('base','0.74','tb_EW_exact')]:.5f}, d_AGZ={d_agz_24:+.5f}, d_AMY2={d_amy_24:+.5f}")
    print(f"    M=30, N=11: base={res[('conv','M30_N11','base')]:.5f}, d_AGZ={d_agz_30:+.5f}, d_AMY2={d_amy_30:+.5f}")
    print(f"    M=24, N= 9: base={res[('conv','M24_N9','base')]:.5f}, d_AGZ={d_agz_n9:+.5f}")
    assert max(abs(d_agz_20 - d_agz_24), abs(d_agz_30 - d_agz_24), abs(d_agz_n9 - d_agz_24)) < 1e-4
    assert max(abs(d_amy_20 - d_amy_24), abs(d_amy_30 - d_amy_24)) < 1e-4

    # Print & Assert lhs=0.72 Continuum Convergence & WallGo v1.1.1 Stale-Grid Bug Reproduction
    print("\n  lhs=0.72 Baseline Diagnostic (Continuum Convergence & WallGo v1.1.1 Stale-Grid Bug):")
    c72_vals = [res[("conv72", f"M{M_72}", "t_QCD")] for M_72 in (20, 24, 30, 40, 60)]
    print("    t_QCD continuum convergence (N=11, updated grid): "
          + ", ".join(f"M={M_72}:{v:.5f}" for M_72, v in zip((20, 24, 30, 40, 60), c72_vals)))
    assert abs(c72_vals[3] - c72_vals[4]) < 2e-4 and abs(c72_vals[4] - 0.2731) < 5e-4
    st_q30, st_q50 = res[("stale72", "t_QCD", "M30")], res[("stale72", "t_QCD", "M50")]
    st_t30, st_tb30 = res[("stale72", "t_EW", "M30")], res[("stale72", "tb_EW", "M30")]
    gw_q30, gc_q30, wmh_q, wms_q = stale_meta[("stale72", "t_QCD", "M30")]
    gw_q50, gc_q50, _, _ = stale_meta[("stale72", "t_QCD", "M50")]
    gw_t30, gc_t30, wmh_t, wms_t = stale_meta[("stale72", "t_EW", "M30")]
    gw_tb30, gc_tb30, wmh_tb, wms_tb = stale_meta[("stale72", "tb_EW", "M30")]
    print(f"    t_QCD  M=30: updated={res[('conv72','M30','t_QCD')]:.4f}, staleGrid={st_q30:.4f} (pub 0.2272+-0.0041), "
          f"grid_wT={gw_q30:.2f}, grid_cT={gc_q30:+.2f}, wmaxT=[{wmh_q:.1f},{wms_q:.1f}]")
    print(f"    t_QCD  M=50: staleGrid={st_q50:.4f} (grid_wT={gw_q50:.2f}, grid_cT={gc_q50:+.2f}) -> recovers continuum 0.2731 once M resolves the wall")
    print(f"    t_EW   M=30: updated={res[('conv72','M30','t_EW_wgBug')]:.4f}, staleGrid={st_t30:.4f} (pub 0.3305+-0.0084), "
          f"grid_wT={gw_t30:.2f}, grid_cT={gc_t30:+.2f}, wmaxT=[{wmh_t:.1f},{wms_t:.1f}]")
    print(f"    tb_EW  M=30: updated={res[('conv72','M30','tb_EW_wgBug')]:.4f}, staleGrid={st_tb30:.4f} (pub 0.2994+-0.0069), "
          f"grid_wT={gw_tb30:.2f}, grid_cT={gc_tb30:+.2f}, wmaxT=[{wmh_tb:.1f},{wms_tb:.1f}]")
    print("    5-point t_QCD stale-grid contrast across BM:xSM2 (M=30 vs published Fig. 2 left):")
    for row in BM_XSM2:
        k = f"{row[0]:.2f}"
        if k == "0.72":
            vs, (gw_k, gc_k, wh_k, ws_k) = st_q30, (gw_q30, gc_q30, wmh_q, wms_q)
        else:
            vs, (gw_k, gc_k, wh_k, ws_k) = res[("stale_all", k, "M30")], stale_meta[("stale_all", k, "M30")]
        vu = res[("base", k, "t_QCD")]
        print(f"      lhs={k}: updated(M=24)={vu:.4f}, staleGrid(M=30)={vs:.4f} (pub {row[3]:.4f}+-{row[4]:.4f}), "
              f"grid_wT={gw_k:5.2f}, grid_cT={gc_k:+6.2f}, wmaxT=[{wh_k:4.1f},{ws_k:4.1f}]")
        assert abs(vs - row[3]) < max(0.002, 1.0 * row[4]), f"Stale-grid t_QCD M=30 mismatch at lhs={k}: {vs} vs {row[3]}"
    assert st_q50 > 0.270, f"Stale-grid t_QCD M=50 failed to recover continuum: {st_q50}"
    assert st_t30 < res[("conv72", "M30", "t_EW_wgBug")] - 0.010
    assert st_tb30 < res[("conv72", "M30", "tb_EW_wgBug")] - 0.020

    # Print & Assert Headline Range & c_M Sign-Dependence Summary (Reviewer Request 1)
    print("\n  Headline Range & Magnetic-Screening Sign-Dependence Summary:")
    pct_central_all = []
    pct_by_series = {}
    for label, sp_prefix, base_key, meth in [
        ("tb_EW AGZ",  "AGZ_tb",  "tb_EW_exact", "AGZ"),
        ("tb_EW AMY2", "AMY2_tb", "tb_EW_exact", "AMY2"),
        ("t_EW  AGZ",  "AGZ_t",   "t_EW_exact",  "AGZ"),
        ("t_EW  AMY2", "AMY2_t",  "t_EW_exact",  "AMY2"),
    ]:
        vals_05 = []
        vals_full = []
        for row in BM_XSM2:
            k = f"{row[0]:.2f}"
            vb = res[("base", k, base_key)]
            p05 = (res[(sp_prefix, k, "0.5")] / vb - 1.0) * 100.0
            vals_05.append((p05, k))
            pct_central_all.append((p05, label, k))
            for cm in ("0.25", "0.5", "1.0"):
                vals_full.append(((res[(sp_prefix, k, cm)] / vb - 1.0) * 100.0, k, cm))
        pct_by_series[label] = (vals_05, vals_full)
        lo05, hi05 = min(vals_05), max(vals_05)
        loF, hiF = min(vals_full), max(vals_full)
        print(f"    {label:10s} (c_M=0.5): {lo05[0]:+.2f}% (lhs={lo05[1]}) to {hi05[0]:+.2f}% (lhs={hi05[1]}) | "
              f"full c_M in [0.25,1.0]: {loF[0]:+.2f}% to {hiF[0]:+.2f}%")
    lo_all, hi_all = min(pct_central_all), max(pct_central_all)
    tb_full_all = [x[0] for x in pct_by_series["tb_EW AGZ"][1] + pct_by_series["tb_EW AMY2"][1]]
    t_full_all = [x[0] for x in pct_by_series["t_EW  AGZ"][1] + pct_by_series["t_EW  AMY2"][1]]
    print(f"    OVERALL central (c_M=0.5): {lo_all[0]:+.2f}% ({lo_all[1]}, lhs={lo_all[2]}) to {hi_all[0]:+.2f}% ({hi_all[1]}, lhs={hi_all[2]})")
    print(f"    OVERALL c_M in [0.25,1.0]: tb_EW [{min(tb_full_all):+.2f}%, {max(tb_full_all):+.2f}%], "
          f"t_EW [{min(t_full_all):+.2f}%, {max(t_full_all):+.2f}%]")
    # Verify sign reversal across c_M at weaker transitions (0.72, 0.74) and strictly negative at stronger (0.76-0.80)
    assert hi_all[0] > 0.0 and abs(round(hi_all[0], 2) - 0.01) < 1e-9 and abs(round(lo_all[0], 2) - (-1.52)) < 1e-9
    for k in ("0.72", "0.74"):
        for sp_prefix, base_key in [("AGZ_t", "t_EW_exact"), ("AMY2_t", "t_EW_exact"), ("AGZ_tb", "tb_EW_exact"), ("AMY2_tb", "tb_EW_exact")]:
            vb = res[("base", k, base_key)]
            assert res[(sp_prefix, k, "0.25")] > vb > res[(sp_prefix, k, "1.0")], f"Expected c_M sign flip at lhs={k}, {sp_prefix}"
    for k in ("0.76", "0.78", "0.80"):
        for sp_prefix, base_key in [("AGZ_t", "t_EW_exact"), ("AMY2_t", "t_EW_exact"), ("AGZ_tb", "tb_EW_exact"), ("AMY2_tb", "tb_EW_exact")]:
            vb = res[("base", k, base_key)]
            for cm in ("0.25", "0.5", "1.0"):
                assert res[(sp_prefix, k, cm)] < vb, f"Expected negative shift at lhs={k}, {sp_prefix}, c_M={cm}"
    print("    Sign dependence verified: flips sign with c_M at lhs=0.72, 0.74; strictly negative at lhs=0.76-0.80  [PASS]")

    print("\n" + "=" * 78)
    print(f"ALL CHECKS PASSED in {time.time() - t_total:.1f}s!")
    print("=" * 78)


if __name__ == "__main__":
    main()
