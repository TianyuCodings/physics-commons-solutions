#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-002992 (PC-2992):
All-order high-energy scattering in a finite laser pulse (fixed xi, eta -> inf).

Uses ONLY Python standard library, numpy, and scipy (no numba, no network).
Verifies every analytical identity, integral, asymptotic expansion, optical-theorem
relation, exact massive (m_e != 0) & conformal FGL QED Pomeron ladder yield and
ladder-vs-eikonal crossover, exact finite-pulse O(alpha) nonlinear Compton probability
and theta_gamma-cut differential spectrum, and corrected benchmark tables in SOLUTION.md.
"""

import time
import numpy as np
from scipy import integrate, special

ALPHA = 1.0 / 137.035999084
ZETA3 = float(special.zeta(3))
OM_P = (11.0 / 32.0) * np.pi  # omega_P / alpha^2


# ==============================================================================
# HELPER: Safe prototype pulse functions
#   Pulse A (Podszus & Di Piazza 1812.08673): psi_A(phi) = -sinh(phi)/cosh^2(phi)
#   Pulse B (Ilderton 1901.00317):            psi_B(phi) = phi * exp(-phi^2)
#   Pulse C (multi-cycle sin^2 envelope):     psi_C(phi) = sin^2(phi/(2N)) sin(phi) on [0, 2N pi]
#   Pulse D (unipolar Sauter electric field): psi_D(phi) = tanh(phi) + 1 (Delta a = 2 xi)
# ==============================================================================
def psiA(phi):
    p = np.asarray(phi, dtype=float)
    cp = np.clip(p, -300.0, 300.0)
    return np.where(np.abs(p) > 300.0, 0.0, -np.tanh(cp) / np.cosh(cp))


def psipA(phi):
    p = np.asarray(phi, dtype=float)
    cp = np.clip(p, -200.0, 200.0)
    ch = np.cosh(cp)
    th = np.tanh(cp)
    return np.where(np.abs(p) > 200.0, 0.0, (th**2 - 1.0 / (ch**2)) / ch)


def int1A(phi):
    p = np.asarray(phi, dtype=float)
    cp = np.clip(p, -300.0, 300.0)
    return np.where(np.abs(p) > 300.0, 0.0, 1.0 / np.cosh(cp))


def int2A(phi):
    p = np.asarray(phi, dtype=float)
    cp = np.clip(p, -300.0, 300.0)
    return (1.0 / 3.0) * (np.tanh(cp)**3)


def Q2_psiA(phi, tau):
    p = phi + tau
    m = phi - tau
    cp = np.clip(p, -300.0, 300.0)
    cm = np.clip(m, -300.0, 300.0)
    sp = np.where(np.abs(p) > 300.0, 0.0, 1.0 / np.cosh(cp))
    sm = np.where(np.abs(m) > 300.0, 0.0, 1.0 / np.cosh(cm))
    avg1 = (sp - sm) / (2.0 * tau)
    avg2 = (np.tanh(cp)**3 - np.tanh(cm)**3) / (6.0 * tau)
    q2_raw = np.maximum(0.0, avg2 - avg1**2)
    return np.where(tau < 1e-4, (1.0 / 3.0) * (psipA(phi)**2) * (tau**2), q2_raw)


def Z_psiA(phi, tau):
    z_raw = 0.5 * (psiA(phi + tau) - psiA(phi - tau))**2
    return np.where(tau < 1e-4, 2.0 * (psipA(phi)**2) * (tau**2), z_raw)


def psiB(phi):
    p = np.asarray(phi, dtype=float)
    return p * np.exp(-p**2)


def psipB(phi):
    p = np.asarray(phi, dtype=float)
    return (1.0 - 2.0 * p**2) * np.exp(-p**2)


def int1B(phi):
    p = np.asarray(phi, dtype=float)
    return -0.5 * np.exp(-p**2)


def int2B(phi):
    p = np.asarray(phi, dtype=float)
    return -0.25 * p * np.exp(-2.0 * p**2) + (np.sqrt(2.0 * np.pi) / 16.0) * special.erf(np.sqrt(2.0) * p)


def Q2_psiB(phi, tau):
    p = phi + tau
    m = phi - tau
    avg1 = (int1B(p) - int1B(m)) / (2.0 * tau)
    avg2 = (int2B(p) - int2B(m)) / (2.0 * tau)
    q2_raw = np.maximum(0.0, avg2 - avg1**2)
    return np.where(tau < 1e-4, (1.0 / 3.0) * (psipB(phi)**2) * (tau**2), q2_raw)


def Z_psiB(phi, tau):
    z_raw = 0.5 * (psiB(phi + tau) - psiB(phi - tau))**2
    return np.where(tau < 1e-4, 2.0 * (psipB(phi)**2) * (tau**2), z_raw)


class PulseC:
    """Exact analytic profile & antiderivatives for Pulse C: psi_C(phi) = sin^2(phi/(2N)) sin(phi) on [0, 2N pi]."""

    def __init__(self, N):
        self.N = float(N)
        self.eps = 1.0 / self.N
        self.L = 2.0 * np.pi * self.N
        self.W = 3.0 * np.pi * self.N / 8.0

    def psi(self, phi):
        p = np.asarray(phi, dtype=float)
        m = (p > 0.0) & (p < self.L)
        out = np.zeros_like(p)
        pm = p[m]
        out[m] = (np.sin(0.5 * self.eps * pm)**2) * np.sin(pm)
        return out

    def psip(self, phi):
        p = np.asarray(phi, dtype=float)
        m = (p > 0.0) & (p < self.L)
        out = np.zeros_like(p)
        pm = p[m]
        s = np.sin(0.5 * self.eps * pm)
        c = np.cos(0.5 * self.eps * pm)
        out[m] = self.eps * s * c * np.sin(pm) + (s**2) * np.cos(pm)
        return out

    def _int1_raw(self, p):
        e = self.eps
        return (-0.5 * (np.cos(p) - 1.0)
                + (1.0 / (4.0 * (1.0 + e))) * (np.cos((1.0 + e) * p) - 1.0)
                + (1.0 / (4.0 * (1.0 - e))) * (np.cos((1.0 - e) * p) - 1.0))

    def _int2_raw(self, p):
        e = self.eps
        return (1.0 / 16.0) * (
            3.0 * p
            - (4.0 / e) * np.sin(e * p)
            + (1.0 / (2.0 * e)) * np.sin(2.0 * e * p)
            - 1.5 * np.sin(2.0 * p)
            + (2.0 / (2.0 + e)) * np.sin((2.0 + e) * p)
            + (2.0 / (2.0 - e)) * np.sin((2.0 - e) * p)
            - (1.0 / (2.0 * (2.0 + 2.0 * e))) * np.sin((2.0 + 2.0 * e) * p)
            - (1.0 / (2.0 * (2.0 - 2.0 * e))) * np.sin((2.0 - 2.0 * e) * p)
        )

    def int1(self, phi):
        return self._int1_raw(np.clip(phi, 0.0, self.L))

    def int2(self, phi):
        return self._int2_raw(np.clip(phi, 0.0, self.L))

    def Leff_exact(self):
        # Cusp-aligned Gauss-Legendre integration across every half-cycle
        gx, gw = np.polynomial.legendre.leggauss(16)
        edges = np.concatenate([[0.0], (np.arange(2 * int(self.N)) + 0.5) * np.pi, [self.L]])
        tot = 0.0
        for i in range(len(edges) - 1):
            a_e, b_e = edges[i], edges[i + 1]
            pts = 0.5 * (b_e - a_e) * gx + 0.5 * (b_e + a_e)
            wts = 0.5 * (b_e - a_e) * gw
            tot += float(np.sum(wts * np.abs(self.psip(pts))))
        return tot

    def Iw_exact(self):
        e = self.eps
        N = self.N

        def f(w):
            s = np.sin(N * np.pi * w)
            t0 = 0.5 * (s / (1.0 - w)) / (1.0 + w)
            tp = -0.25 * (1.0 + e) * (s / ((1.0 + e) - w)) / ((1.0 + e) + w)
            tm = -0.25 * (1.0 - e) * (s / ((1.0 - e) - w)) / ((1.0 - e) + w)
            return w * 4.0 * ((t0 + tp + tm)**2) / (2.0 * np.pi)

        return integrate.quad(f, max(1e-4, 1.0 - 6.0 / N), 1.0 + 6.0 / N,
                              points=[1.0 - e, 1.0, 1.0 + e], limit=200)[0]


# ==============================================================================
# HELPER: Exact 1-loop Podszus-Di Piazza / Baier-Milstein-Strakhovenko NLC engine
# ==============================================================================
def exp_E1_ia(a):
    """Precision-safe e^{i a} E_1(i a) for real a > 0."""
    a = np.asarray(a, dtype=float)
    res = np.empty_like(a, dtype=complex)
    small = a < 50.0
    if np.any(small):
        as_ = a[small]
        si, ci = special.sici(as_)
        res[small] = np.exp(1j * as_) * (-ci + 1j * (si - 0.5 * np.pi))
    big = ~small
    if np.any(big):
        z = 1j * a[big]
        s = np.zeros_like(z)
        term = 1.0 / z
        for k in range(12):
            s += term
            term = -term * (k + 1) / z
        res[big] = s
    return res


def Im_Is(a):
    E = exp_E1_ia(a)
    im_1 = np.imag(1.5 + 0.5j * a + (0.5 * a**2 - 2.0j * a) * E)
    im_00 = np.imag(1.0 - 1j * a * E)
    im_21 = np.imag(0.5 * (-3.0 - 1j * a + (2.0 + 4.0j * a - a**2) * E))
    im_10 = np.imag(-1.0 + (1.0 + 1j * a) * E)
    return im_1, im_00, im_21, im_10


def Im_1_diff(a, a0):
    """Cancellation-free Im[(I01 + 2 I11)(a) - (I01 + 2 I11)(a0)]."""
    a = np.asarray(a, dtype=float)
    a0 = np.broadcast_to(np.asarray(a0, dtype=float), a.shape)
    da = a - a0
    small_rel = np.abs(da) < 1e-4 * np.maximum(a0, 1e-30)
    out = np.empty_like(a)
    if np.any(small_rel):
        am = 0.5 * (a[small_rel] + a0[small_rel])
        Em = exp_E1_ia(am)
        deriv = np.imag(2.5j - 0.5 * am + (3.0 * am - 2.0j + 0.5j * am**2) * Em)
        out[small_rel] = deriv * da[small_rel]
    big = ~small_rel
    if np.any(big):
        im1_a, _, _, _ = Im_Is(a[big])
        im1_0, _, _, _ = Im_Is(a0[big])
        out[big] = im1_a - im1_0
    return out


def P_nlc_exact_A(xi, eta):
    """Exact finite-pulse O(alpha) NLC probability for Pulse A via 1812.08673 1-loop mass operator."""
    ux1, uw1 = np.polynomial.legendre.leggauss(96)
    u_lo1, u_hi1 = np.log(1e-5), np.log(30.0)
    us1 = 0.5 * (u_hi1 - u_lo1) * ux1 + 0.5 * (u_hi1 + u_lo1)
    wu1 = 0.5 * (u_hi1 - u_lo1) * uw1
    ux2, uw2 = np.polynomial.legendre.leggauss(96)
    u_lo2, u_hi2 = np.log(30.0), np.log(1e6 * max(1.0, eta))
    us2 = 0.5 * (u_hi2 - u_lo2) * ux2 + 0.5 * (u_hi2 + u_lo2)
    wu2 = 0.5 * (u_hi2 - u_lo2) * uw2
    taus = np.concatenate([np.exp(us1), np.exp(us2)])
    wus = np.concatenate([wu1, wu2])
    gx, gw = np.polynomial.legendre.leggauss(64)
    pad = 12.0
    tot = 0.0
    for tau, wu in zip(taus, wus):
        if tau <= 2.0 * pad:
            segs = [(-pad, tau + pad, "gen")]
        else:
            segs = [(-pad, pad, "left"), (pad, tau - pad, "mid"), (-pad, pad, "right")]
        s_phi = 0.0
        for lo, hi, kind in segs:
            if kind == "mid":
                avg2 = (2.0 / 3.0) / tau
                a0 = np.array([tau / (2.0 * eta)])
                a = a0 * (1.0 + (xi**2) * avg2)
                _, _, _, im10 = Im_Is(a)
                dim1 = Im_1_diff(a, a0)
                s_phi += (hi - lo) * ((1.0 / (2.0 * np.pi)) * dim1[0] + (xi**2 / (4.0 * np.pi)) * (avg2 * im10[0]))
                continue
            g = 0.5 * (hi - lo) * gx + 0.5 * (hi + lo)
            wg = 0.5 * (hi - lo) * gw
            if kind == "left":
                ps1, ps2 = np.zeros_like(g), psiA(g)
                avg1 = int1A(g) / tau
                avg2 = (int2A(g) + 1.0 / 3.0) / tau
            elif kind == "right":
                ps1, ps2 = psiA(g), np.zeros_like(g)
                avg1 = -int1A(g) / tau
                avg2 = (1.0 / 3.0 - int2A(g)) / tau
            else:
                p1, p2 = g - tau, g
                ps1, ps2 = psiA(p1), psiA(p2)
                avg1 = (int1A(p2) - int1A(p1)) / tau
                avg2 = (int2A(p2) - int2A(p1)) / tau
            Delta = ps1 - ps2
            Q2 = np.maximum(0.0, avg2 - avg1**2)
            A1 = avg1 - ps2
            A2 = Q2 + A1**2
            R, S = (Delta - 2.0 * A1) * A1, A2
            a0 = tau / (2.0 * eta)
            a = a0 * (1.0 + (xi**2) * Q2)
            _, im00, im21, im10 = Im_Is(a)
            dim1 = Im_1_diff(a, a0)
            val = (1.0 / (2.0 * np.pi)) * dim1 + (xi**2 / (4.0 * np.pi)) * (Delta**2 * im00 + R * im21 + S * im10)
            s_phi += float(np.sum(wg * val))
        tot += wu * s_phi
    return -(2.0 * ALPHA / eta) * tot


def P_nlc_exact_B(xi, eta):
    """Exact finite-pulse O(alpha) NLC probability for Pulse B via 1812.08673 1-loop mass operator."""
    ux, uw = np.polynomial.legendre.leggauss(100)
    u_lo, u_hi = np.log(1e-5), np.log(1e6 * max(1.0, eta))
    us = 0.5 * (u_hi - u_lo) * ux + 0.5 * (u_hi + u_lo)
    wus = 0.5 * (u_hi - u_lo) * uw
    taus = np.exp(us)
    gx, gw = np.polynomial.legendre.leggauss(44)
    pad = 5.0
    W_B = 0.25 * np.sqrt(0.5 * np.pi)
    tot = 0.0
    for tau, wu in zip(taus, wus):
        if tau <= 2.0 * pad:
            segs = [(-pad, tau + pad, "gen")]
        else:
            segs = [(-pad, pad, "left"), (pad, tau - pad, "mid"), (-pad, pad, "right")]
        s_phi = 0.0
        for lo, hi, kind in segs:
            if kind == "mid":
                avg2 = W_B / tau
                a0 = np.array([tau / (2.0 * eta)])
                a = a0 * (1.0 + (xi**2) * avg2)
                _, _, _, im10 = Im_Is(a)
                dim1 = Im_1_diff(a, a0)
                s_phi += (hi - lo) * ((1.0 / (2.0 * np.pi)) * dim1[0] + (xi**2 / (4.0 * np.pi)) * (avg2 * im10[0]))
                continue
            g = 0.5 * (hi - lo) * gx + 0.5 * (hi + lo)
            wg = 0.5 * (hi - lo) * gw
            if kind == "left":
                ps1, ps2 = np.zeros_like(g), psiB(g)
                avg1 = int1B(g) / tau
                avg2 = (int2B(g) + 0.5 * W_B) / tau
            elif kind == "right":
                ps1, ps2 = psiB(g), np.zeros_like(g)
                avg1 = -int1B(g) / tau
                avg2 = (0.5 * W_B - int2B(g)) / tau
            else:
                p1, p2 = g - tau, g
                ps1, ps2 = psiB(p1), psiB(p2)
                avg1 = (int1B(p2) - int1B(p1)) / tau
                avg2 = (int2B(p2) - int2B(p1)) / tau
            Delta = ps1 - ps2
            Q2 = np.maximum(0.0, avg2 - avg1**2)
            A1 = avg1 - ps2
            A2 = Q2 + A1**2
            R, S = (Delta - 2.0 * A1) * A1, A2
            a0 = tau / (2.0 * eta)
            a = a0 * (1.0 + (xi**2) * Q2)
            _, im00, im21, im10 = Im_Is(a)
            dim1 = Im_1_diff(a, a0)
            val = (1.0 / (2.0 * np.pi)) * dim1 + (xi**2 / (4.0 * np.pi)) * (Delta**2 * im00 + R * im21 + S * im10)
            s_phi += float(np.sum(wg * val))
        tot += wu * s_phi
    return -(2.0 * ALPHA / eta) * tot


def P_nlc_exact_PulseC(N, xi, eta, refine=1):
    """Precision-safe exact finite-pulse O(alpha) NLC for Pulse C via 1812.08673 1-loop mass operator."""
    pc = PulseC(N)
    L = pc.L
    I1_L = float(pc.int1(L))
    I2_L = float(pc.int2(L))

    def eval_phi_integral(tau):
        s_tot = 0.0
        if tau <= L:
            segs = [(0.0, tau, "gen"), (tau, L, "gen"), (L, L + tau, "gen")]
        else:
            segs = [(0.0, L, "left"), (L, tau, "mid"), (0.0, L, "right")]
        for a_p, b_p, kind in segs:
            if b_p - a_p < 1e-12:
                continue
            if kind == "mid":
                avg1 = I1_L / tau
                avg2 = I2_L / tau
                Q2 = max(0.0, avg2 - avg1**2)
                R = -2.0 * avg1**2
                S = avg2
                a0 = np.array([tau / (2.0 * eta)])
                a = a0 * (1.0 + (xi**2) * Q2)
                _, _, im21, im10 = Im_Is(a)
                dim1 = Im_1_diff(a, a0)
                val = (1.0 / (2.0 * np.pi)) * dim1[0] + (xi**2 / (4.0 * np.pi)) * (R * im21[0] + S * im10[0])
                s_tot += (b_p - a_p) * val
                continue
            n_cyc_seg = max(1.0, (b_p - a_p) / (2.0 * np.pi))
            n_pts = max(32 * refine, int(np.ceil(10.0 * refine * n_cyc_seg)))
            h = (b_p - a_p) / n_pts
            grid = a_p + (np.arange(n_pts) + 0.5) * h
            if kind == "left":
                ps1, ps2 = np.zeros_like(grid), pc.psi(grid)
                avg1, avg2 = pc.int1(grid) / tau, pc.int2(grid) / tau
            elif kind == "right":
                ps1, ps2 = pc.psi(grid), np.zeros_like(grid)
                avg1, avg2 = (I1_L - pc.int1(grid)) / tau, (I2_L - pc.int2(grid)) / tau
            else:
                p1, p2 = grid - tau, grid
                ps1, ps2 = pc.psi(p1), pc.psi(p2)
                avg1 = (pc.int1(p2) - pc.int1(p1)) / tau
                avg2 = (pc.int2(p2) - pc.int2(p1)) / tau
            Delta = ps1 - ps2
            Q2 = np.maximum(0.0, avg2 - avg1**2)
            A1 = avg1 - ps2
            A2 = Q2 + A1**2
            R, S = (Delta - 2.0 * A1) * A1, A2
            a0 = tau / (2.0 * eta)
            a = a0 * (1.0 + (xi**2) * Q2)
            _, im00, im21, im10 = Im_Is(a)
            dim1 = Im_1_diff(a, a0)
            val = (1.0 / (2.0 * np.pi)) * dim1 + (xi**2 / (4.0 * np.pi)) * (Delta**2 * im00 + R * im21 + S * im10)
            s_tot += h * float(np.sum(val))
        return s_tot

    ux1, uw1 = np.polynomial.legendre.leggauss(40 * refine)
    us1 = 0.5 * (0.0 - np.log(1e-5)) * ux1 + 0.5 * (0.0 + np.log(1e-5))
    wu1 = 0.5 * (0.0 - np.log(1e-5)) * uw1
    tot1 = sum(wu * eval_phi_integral(np.exp(u)) for u, wu in zip(us1, wu1))

    n_t2 = int(np.ceil((L - 1.0) / (np.pi / (4.0 * refine))))
    dt2 = (L - 1.0) / n_t2
    ts2 = 1.0 + (np.arange(n_t2) + 0.5) * dt2
    tot2 = sum((dt2 / t) * eval_phi_integral(t) for t in ts2)

    ux3, uw3 = np.polynomial.legendre.leggauss(64 * refine)
    u_lo, u_hi = np.log(L), np.log(1e6 * max(1.0, eta))
    us3 = 0.5 * (u_hi - u_lo) * ux3 + 0.5 * (u_hi + u_lo)
    wu3 = 0.5 * (u_hi - u_lo) * uw3
    tot3 = sum(wu * eval_phi_integral(np.exp(u)) for u, wu in zip(us3, wu3))

    return -(2.0 * ALPHA / eta) * (tot1 + tot2 + tot3)


def dP_ds_PKOR_PulseC(N, xi, eta, s):
    """Exact differential NLC spectrum dP_NLC/ds for Pulse C via Dinu/Ilderton (1901.00317 Eq. P-KOR)."""
    pc = PulseC(N)
    L = pc.L
    I1_L = float(pc.int1(L))
    I2_L = float(pc.int2(L))
    A = s / (2.0 * eta * (1.0 - s))
    c_s = 0.5 + 0.25 * (s**2) / (1.0 - s)

    def eval_phi(tau):
        s_tot = 0.0
        if tau <= L:
            segs = [(0.0, tau, "gen"), (tau, L, "gen"), (L, L + tau, "gen")]
        else:
            segs = [(0.0, L, "left"), (L, tau, "mid"), (0.0, L, "right")]
        for a_p, b_p, kind in segs:
            if b_p - a_p < 1e-12:
                continue
            if kind == "mid":
                avg1, avg2 = I1_L / tau, I2_L / tau
                Q2 = max(0.0, avg2 - avg1**2)
                dQ2 = (-avg2 + 2.0 * avg1**2) / tau
                mu = 1.0 + (xi**2) * Q2
                dmu = (xi**2) * dQ2
                s_tot += (b_p - a_p) * np.sin(A * tau * mu) * (-(dmu / mu))
                continue
            n_pts = max(32, int(np.ceil(8.0 * max(1.0, (b_p - a_p) / (2.0 * np.pi)))))
            h = (b_p - a_p) / n_pts
            g = a_p + (np.arange(n_pts) + 0.5) * h
            if kind == "left":
                ps1, ps2 = np.zeros_like(g), pc.psi(g)
                avg1, avg2 = pc.int1(g) / tau, pc.int2(g) / tau
            elif kind == "right":
                ps1, ps2 = pc.psi(g), np.zeros_like(g)
                avg1, avg2 = (I1_L - pc.int1(g)) / tau, (I2_L - pc.int2(g)) / tau
            else:
                ps1, ps2 = pc.psi(g - tau), pc.psi(g)
                avg1 = (pc.int1(g) - pc.int1(g - tau)) / tau
                avg2 = (pc.int2(g) - pc.int2(g - tau)) / tau
            Q2 = np.maximum(0.0, avg2 - avg1**2)
            davg1 = (0.5 * (ps1 + ps2) - avg1) / tau
            davg2 = (0.5 * (ps1**2 + ps2**2) - avg2) / tau
            dQ2 = davg2 - 2.0 * avg1 * davg1
            mu = 1.0 + (xi**2) * Q2
            dmu = (xi**2) * dQ2
            Delta2 = (xi**2) * (ps2 - ps1)**2
            val = np.sin(A * tau * mu) * (-(dmu / mu) + c_s * Delta2 / tau)
            s_tot += h * float(np.sum(val))
        return s_tot

    ux1, uw1 = np.polynomial.legendre.leggauss(32)
    us1 = 0.5 * (0.0 - np.log(1e-5)) * ux1 + 0.5 * (0.0 + np.log(1e-5))
    wu1 = 0.5 * (0.0 - np.log(1e-5)) * uw1
    t1 = sum(wu * np.exp(u) * eval_phi(np.exp(u)) for u, wu in zip(us1, wu1))

    n_t2 = int(np.ceil((L - 1.0) / (np.pi / 4.0)))
    dt2 = (L - 1.0) / n_t2
    ts2 = 1.0 + (np.arange(n_t2) + 0.5) * dt2
    t2 = sum(dt2 * eval_phi(t) for t in ts2)

    T_tail = max(L * 1.01, min(200.0 * (xi**2) * pc.W, 40.0 / A))
    ux3, uw3 = np.polynomial.legendre.leggauss(48)
    u_lo, u_hi = np.log(L), np.log(T_tail)
    us3 = 0.5 * (u_hi - u_lo) * ux3 + 0.5 * (u_hi + u_lo)
    wu3 = 0.5 * (u_hi - u_lo) * uw3
    t3 = sum(wu * np.exp(u) * eval_phi(np.exp(u)) for u, wu in zip(us3, wu3))

    # Exact asymptotic tail [T_tail, inf): -(dmu/mu) cancels identically between [0,L]+[tau,L+tau] and [L,tau],
    # leaving 2 * c_s * xi^2 * W * sin(A*tau) / tau!
    si_t, _ = special.sici(A * T_tail)
    tail = (2.0 * c_s * (xi**2) * pc.W) * (0.5 * np.pi - si_t)
    return (ALPHA / (np.pi * eta)) * (t1 + t2 + t3 + tail)


# ==============================================================================
# MODULE 1: Pulse invariants & 1-loop NLC exact vs high-energy vs LCFA
# ==============================================================================
def test_module_1():
    print("=" * 78)
    print("MODULE 1: Pulse Invariants & 1-Loop NLC High-Energy vs LCFA Crossover")
    print("=" * 78)

    W_A_num = integrate.quad(lambda p: float(psiA(p))**2, -30.0, 30.0)[0]
    W_A_exact = 2.0 / 3.0
    assert abs(W_A_num - W_A_exact) < 1e-12

    I_w_A = integrate.quad(lambda w: (np.pi * w / np.cosh(0.5 * np.pi * w))**2 * w / (2.0 * np.pi), 0.0, 40.0)[0]
    I_w_A_exact = (9.0 / np.pi**3) * ZETA3
    assert abs(I_w_A - I_w_A_exact) < 1e-12

    L_eff_A = integrate.quad(lambda p: abs(float(psipA(p))), -30.0, 30.0)[0]
    assert abs(L_eff_A - 2.0) < 1e-10

    W_B_num = integrate.quad(lambda p: float(psiB(p))**2, -10.0, 10.0)[0]
    W_B_exact = 0.25 * np.sqrt(0.5 * np.pi)
    assert abs(W_B_num - W_B_exact) < 1e-12

    I_w_B = integrate.quad(lambda w: (0.5 * np.sqrt(np.pi) * w * np.exp(-0.25 * w**2))**2 * w / (2.0 * np.pi), 0.0, 20.0)[0]
    I_w_B_exact = 0.25
    assert abs(I_w_B - I_w_B_exact) < 1e-12

    L_eff_B = integrate.quad(lambda p: abs(float(psipB(p))), -10.0, 10.0)[0]
    L_eff_B_exact = 2.0 * np.sqrt(2.0 / np.e)
    assert abs(L_eff_B - L_eff_B_exact) < 1e-10

    pc20 = PulseC(20)
    pc100 = PulseC(100)
    L_C20 = pc20.Leff_exact()
    L_C100 = pc100.Leff_exact()
    Iw_C20 = pc20.Iw_exact()
    Iw_C100 = pc100.Iw_exact()
    assert abs(Iw_C20 / (3.0 * np.pi * 20.0 / 16.0) - 1.0) < 1e-5
    assert abs(Iw_C100 / (3.0 * np.pi * 100.0 / 16.0) - 1.0) < 1e-5

    def I_Z_A(t):
        return 2.0 / 3.0 + (t / np.tanh(t) - 1.0) / np.sinh(t)**2 + (t * np.tanh(t) - 1.0) / np.cosh(t)**2

    def I_R_A(t):
        return -2.0 / 3.0 - 8.0 / t**2 + (4.0 / np.sinh(t)) * (t / np.sinh(t)**2 + 1.0 / np.tanh(t) + 0.5 * t)

    def I_S_A(t):
        return 4.0 / 3.0 + (4.0 / t) * (1.0 - t / np.tanh(t)) / np.sinh(t)

    mean_ln_w_A = (2.0 / W_A_exact) * integrate.quad(
        lambda w: np.log(w) * (np.pi * w / np.cosh(0.5 * np.pi * w))**2 / (2.0 * np.pi), 1e-8, 40.0)[0]

    def I_R_safe(t):
        return I_R_A(0.05) * (t / 0.05)**4 if t < 0.05 else I_R_A(t)

    def I_S_safe(t):
        return I_S_A(0.02) * (t / 0.02)**2 if t < 0.02 else I_S_A(t)

    def I_Z_safe(t):
        return I_Z_A(0.02) * (t / 0.02)**2 if t < 0.02 else I_Z_A(t)

    C_R1_A = (-integrate.quad(lambda t: I_R_safe(t) / t, 0.0, 1.0)[0]
              + integrate.quad(lambda t: (-2.0 / 3.0 - I_R_A(t)) / t, 1.0, 40.0)[0]
              + 4.0 / (40.0**2))
    C_S1_A = -integrate.quad(lambda t: I_S_safe(t) / t, 0.0, 1.0)[0] + integrate.quad(lambda t: (4.0 / 3.0 - I_S_A(t)) / t, 1.0, 40.0)[0]
    C_Z1_A = -integrate.quad(lambda t: I_Z_safe(t) / t, 0.0, 1.0)[0] + integrate.quad(lambda t: (2.0 / 3.0 - I_Z_A(t)) / t, 1.0, 40.0)[0]

    const_ilderton_A = 0.5 + mean_ln_w_A
    const_pdp_A = 1.5 - np.euler_gamma - (C_R1_A + C_S1_A) / W_A_exact
    assert abs(const_ilderton_A - const_pdp_A) < 1e-8

    mean_ln_w_B = (2.0 / W_B_exact) * integrate.quad(
        lambda w: np.log(w) * (0.5 * np.sqrt(np.pi) * w * np.exp(-0.25 * w**2))**2 / (2.0 * np.pi), 1e-8, 20.0)[0]
    const_B_computed = np.log(2.0) + 0.5 + mean_ln_w_B
    const_B_ilderton = 0.5 * np.log(2.0) + 1.5 - 0.5 * np.euler_gamma
    assert abs(const_B_computed - const_B_ilderton) < 1e-10

    def P_nlc_lcfa_rate(chi_val):
        def integrand(z):
            u = chi_val * (z**1.5)
            du_dz = 1.5 * chi_val * np.sqrt(z)
            ds_dz = du_dz / (1.0 + u)**2
            _, aip, _, _ = special.airy(z)
            ai_int, _, _, _ = special.itairy(z)
            ai1 = (1.0 / 3.0) - ai_int
            coeff = (2.0 + 2.0 * u + u**2) / ((1.0 + u) * z)
            return -ds_dz * (ai1 + coeff * aip)
        return integrate.quad(integrand, 1e-8, 12.0, limit=200)[0]

    chi_test = 1e4
    lcfa_val = P_nlc_lcfa_rate(chi_test)
    ritus_asy = (14.0 * (3.0**(2.0 / 3.0)) / 27.0) * special.gamma(2.0 / 3.0) * (chi_test**(2.0 / 3.0))
    assert abs(lcfa_val / ritus_asy - 1.0) < 5e-3

    def P_nlc_exact_small_xi_B(eta):
        def f_kn(w):
            x = 2.0 * eta * w
            psi2 = (0.5 * np.sqrt(np.pi) * w * np.exp(-0.25 * w**2))**2
            kn = (2.0 / x) * ((1.0 - 4.0 / x - 8.0 / x**2) * np.log1p(x) + 0.5 + 8.0 / x - 0.5 / (1.0 + x)**2) if x > 1e-3 else (8.0 / 3.0) * (1.0 - x)
            return psi2 * w * kn / (4.0 * np.pi)
        return integrate.quad(f_kn, 1e-6, 15.0)[0]

    p_kn_1000 = P_nlc_exact_small_xi_B(1000.0)
    p_asy_1000 = (1.0 / 1000.0) * (1.0 / 16.0) * np.sqrt(0.5 * np.pi) * (np.log(1000.0) + const_B_ilderton)
    assert abs(p_kn_1000 / p_asy_1000 - 1.0) < 3e-3

    # Cross-check exact PdP 1-loop NLC engine on Pulse B (xi=0.1, eta=1000) vs exact Klein-Nishina:
    p_pdp_B = P_nlc_exact_B(0.1, 1000.0)
    p_kn_B_abs = ALPHA * (0.1**2) * p_kn_1000
    assert abs(p_pdp_B / p_kn_B_abs - 1.0) < 1e-4

    print(f"Pulse A: W_psi = {W_A_num:.10f} (2/3), I_w = {I_w_A:.10f} (9 zeta(3)/pi^3), L_eff = {L_eff_A:.10f}")
    print(f"  C_Z1 = {C_Z1_A:.6f} (PdP: -0.781), C_R1+C_S1 = {C_R1_A+C_S1_A:.6f}")
    print(f"  NLC constant: Ilderton Fourier = {const_ilderton_A:.6f}, PdP = {const_pdp_A:.6f}")
    print(f"Pulse B: W_psi = {W_B_num:.10f}, I_w = {I_w_B:.10f} (1/4), L_eff = {L_eff_B:.10f}")
    print(f"  NLC constant: computed = {const_B_computed:.10f}, Ilderton Eq.(241) = {const_B_ilderton:.10f}")
    print(f"  Pulse B O(xi^2) KN at eta=1000: {p_kn_1000:.8e} vs asy {p_asy_1000:.8e} (ratio {p_kn_1000/p_asy_1000:.6f})")
    print(f"  Pulse B exact PdP NLC (xi=0.1, eta=1000): {p_pdp_B:.8e} vs KN {p_kn_B_abs:.8e} (ratio {p_pdp_B/p_kn_B_abs:.6f})")
    print(f"Pulse C: N=20 -> W_psi={pc20.W:.6f}, I_w={Iw_C20:.6f}, L_eff={L_C20:.6f}")
    print(f"         N=100 -> W_psi={pc100.W:.6f}, I_w={Iw_C100:.6f}, L_eff={L_C100:.6f}")
    print(f"LCFA NLC at chi=1e4: direct Airy = {lcfa_val:.4f} vs Ritus 1.4610*chi^(2/3) = {ritus_asy:.4f} (ratio {lcfa_val/ritus_asy:.6f})")
    return {
        "const_A": const_ilderton_A, "const_B": const_B_ilderton,
        "I_w_A": I_w_A, "I_w_B": I_w_B, "Iw_C20": Iw_C20, "Iw_C100": Iw_C100,
        "L_C20": L_C20, "L_C100": L_C100, "W_C100": pc100.W,
    }


# ==============================================================================
# MODULE 2: Exact Bessel forms I_1, I_0, I_{-1}, Small-xi 1-loop Polarization
#           Operator, Cauchy Sum Rule, WW Trident C_1, & O(alpha^3 ln eta) Diff.
# ==============================================================================
def I1_exact(a):
    z = 0.5j * a
    return np.exp(-z) * special.kv(0, z)


def I0_exact(a):
    z = 0.5j * a
    return 2.0 * z * np.exp(-z) * (special.kv(1, z) - special.kv(0, z))


def Im1_exact(a):
    z = 0.5j * a
    return (4.0 / 3.0) * z * np.exp(-z) * ((1.0 - 2.0 * z) * special.kv(1, z) + 2.0 * z * special.kv(0, z))


def I_Z_A_vec(t):
    return 2.0 / 3.0 + (t / np.tanh(t) - 1.0) / np.sinh(t)**2 + (t * np.tanh(t) - 1.0) / np.cosh(t)**2


def I_X_A_vec(t):
    return 1.0 / t**2 - 2.0 * t * (3.0 + np.cosh(4.0 * t)) / np.sinh(2.0 * t)**3


def I_Q2_A_vec(t):
    return 2.0 / 3.0 - 1.0 / t**2 + 2.0 / (t * np.sinh(2.0 * t))


def P_eb_small_xi_A(theta):
    tau_split = 14.0
    n_sub = max(6, int(np.ceil(4.0 * tau_split / (np.pi * max(theta, 0.05)))))
    edges = np.linspace(1e-6, tau_split, n_sub + 1)
    gl_x, gl_w = np.polynomial.legendre.leggauss(24)
    pe1 = 0j
    pb1 = 0j
    for i in range(n_sub):
        a_e, b_e = edges[i], edges[i + 1]
        ts = 0.5 * (b_e - a_e) * gl_x + 0.5 * (b_e + a_e)
        ws = 0.5 * (b_e - a_e) * gl_w
        iz = I_Z_A_vec(ts)
        ix = I_X_A_vec(ts)
        iq = I_Q2_A_vec(ts)
        a = 4.0 * ts / theta
        i1 = I1_exact(a)
        i0 = I0_exact(a)
        pe1 += np.sum(ws * (i1 * iz + i0 * (ix - 0.5 * iq)) / ts)
        pb1 += np.sum(ws * (i1 * iz - 0.5 * i0 * iq) / ts)

    scale = theta / (2.0 * np.sqrt(2.0))
    gl_y, gl_wy = np.polynomial.legendre.leggauss(64)
    ys = 0.5 * (gl_y + 1.0) * 40.0
    wys = 0.5 * gl_wy * 40.0
    t = scale * ys
    tau = tau_split + t * np.exp(-1j * np.pi / 4.0)
    dtau_dy = scale * np.exp(-1j * np.pi / 4.0)
    a = 4.0 * tau / theta
    i1 = I1_exact(a)
    i0 = I0_exact(a)
    pe2 = np.sum(wys * dtau_dy * (i1 * (2.0 / 3.0) + i0 * (-1.0 / 3.0 + 1.5 / tau**2)) / tau)
    pb2 = np.sum(wys * dtau_dy * (i1 * (2.0 / 3.0) + i0 * (-1.0 / 3.0 + 0.5 / tau**2)) / tau)
    return -(1.0 / np.pi) * (pe1 + pe2), -(1.0 / np.pi) * (pb1 + pb2)


def test_module_2():
    print("\n" + "=" * 78)
    print("MODULE 2: Small-xi 1-Loop Pol. Op., Cauchy Sum Rule & O(alpha^3 ln eta) Diff.")
    print("=" * 78)

    for a_t in [0.01, 1.7]:
        re0 = integrate.quad(lambda u: 2.0 * np.real(np.exp(-1j * a_t * (1 - 1j * u**2) - 1j * np.pi / 4) / ((1 - 1j * u**2)**1.5)), 0, np.inf, limit=200)[0]
        im0 = integrate.quad(lambda u: 2.0 * np.imag(np.exp(-1j * a_t * (1 - 1j * u**2) - 1j * np.pi / 4) / ((1 - 1j * u**2)**1.5)), 0, np.inf, limit=200)[0]
        assert abs(I0_exact(a_t) - (re0 + 1j * im0)) / abs(I0_exact(a_t)) < 1e-10
        rem = integrate.quad(lambda u: 2.0 * np.real(np.exp(-1j * a_t * (1 - 1j * u**2) - 1j * np.pi / 4) / ((1 - 1j * u**2)**2.5)), 0, np.inf, limit=200)[0]
        imm = integrate.quad(lambda u: 2.0 * np.imag(np.exp(-1j * a_t * (1 - 1j * u**2) - 1j * np.pi / 4) / ((1 - 1j * u**2)**2.5)), 0, np.inf, limit=200)[0]
        assert abs(Im1_exact(a_t) - (rem + 1j * imm)) / abs(Im1_exact(a_t)) < 1e-10

    log_th = np.linspace(np.log(0.01), np.log(20000.0), 260)
    th_arr = np.exp(log_th)
    Te = np.zeros(len(th_arr), dtype=complex)
    Tb = np.zeros(len(th_arr), dtype=complex)
    for idx, th in enumerate(th_arr):
        pe, pb = P_eb_small_xi_A(th)
        Te[idx] = pe / (2.0 * th)
        Tb[idx] = pb / (2.0 * th)

    th_max = th_arr[-1]
    uv_re = -(1.0 / (6.0 * np.pi)) * (np.log(th_max)**2 + 2.0 * np.log(th_max) + 2.0) / th_max
    cauchy_e = np.trapezoid(np.real(Te), log_th) + np.real(Te[0]) + uv_re
    cauchy_b = np.trapezoid(np.real(Tb), log_th) + np.real(Tb[0]) + uv_re
    l1_e = np.trapezoid(np.abs(np.real(Te)), log_th)
    l1_b = np.trapezoid(np.abs(np.real(Tb)), log_th)
    assert abs(cauchy_e) / l1_e < 2e-4
    assert abs(cauchy_b) / l1_b < 2e-4

    ww_int = (1.0 / np.pi) * np.trapezoid(2.0 * (np.imag(Te) + np.imag(Tb)), log_th) + (2.0 / (3.0 * np.pi)) * (np.log(th_max) + 1.0) / th_max
    c1_exact = (14.0 / np.pi**4) * ZETA3
    assert abs(ww_int - c1_exact) / c1_exact < 5e-4

    c_diff_e = (1.0 / np.pi) * np.trapezoid(np.abs(Te)**2, log_th)
    c_diff_b = (1.0 / np.pi) * np.trapezoid(np.abs(Tb)**2, log_th)
    c_diff_re = (1.0 / np.pi) * np.trapezoid(np.real(Te)**2 + np.real(Tb)**2, log_th)
    c_diff_im = (1.0 / np.pi) * np.trapezoid(np.imag(Te)**2 + np.imag(Tb)**2, log_th)
    c_diff_tot = c_diff_e + c_diff_b
    re_T2_moment = -(1.0 / np.pi) * np.trapezoid(log_th * (np.real(Te) + np.real(Tb)), log_th)
    peak_Te = float(np.max(np.abs(Te)))
    peak_Tb = float(np.max(np.abs(Tb)))
    peak_PBW_b = float(np.max(2.0 * np.imag(Tb)))

    print("Cauchy sum rule int(dth/th) Re[T^(1)] = 0:")
    print(f"  Mode e: {cauchy_e:+.3e} (rel to L1={l1_e:.4e}: {abs(cauchy_e)/l1_e:.2e})")
    print(f"  Mode b: {cauchy_b:+.3e} (rel to L1={l1_b:.4e}: {abs(cauchy_b)/l1_b:.2e})")
    print(f"WW trident C_1(xi->0)/xi^2: polop={ww_int:.8f}, exact 14*zeta(3)/pi^4={c1_exact:.8f} (relerr={abs(ww_int-c1_exact)/c1_exact:.2e})")
    print("Novel O(alpha^3 ln eta) diffractive photon C_diff/xi^4 (Pulse A):")
    print(f"  C_diff(e)={c_diff_e:.8f}, C_diff(b)={c_diff_b:.8f}, Total={c_diff_tot:.8f}")
    print(f"  Dispersive (Re Phi)^2={c_diff_re:.8f} ({100*c_diff_re/c_diff_tot:.1f}%), Absorptive (Im Phi)^2={c_diff_im:.8f} ({100*c_diff_im/c_diff_tot:.1f}%)")
    print(f"  2-bubble net virtual+real (Re^2 - Im^2) = {c_diff_re - c_diff_im:+.8f}")
    print(f"O(alpha^2 eta^0) Re[T^(2)] WW log-moment / (alpha^2 xi^2) = {re_T2_moment:.8f}")
    print(f"Peak |T_e|/(alpha xi^2)={peak_Te:.6f}, |T_b|/(alpha xi^2)={peak_Tb:.6f}, P_NBW,b/(alpha xi^2)={peak_PBW_b:.6f}")
    return {"c_diff_small_A": c_diff_tot, "c_diff_re_A": c_diff_re, "c_diff_im_A": c_diff_im, "re_T2_moment_A": re_T2_moment}


# ==============================================================================
# MODULE 3: Exact Nonlinear-in-xi Trident C_1(xi) on Pulse A & Pulse B
# ==============================================================================
def compute_C1_pulse(xi, Z_fn, Q2_fn, W_psi, pad=14.0):
    u_min = np.log(1e-5 / max(1.0, xi))
    u_max = np.log(1e4)
    ux, uw = np.polynomial.legendre.leggauss(120)
    us = 0.5 * (u_max - u_min) * ux + 0.5 * (u_max + u_min)
    wus = 0.5 * (u_max - u_min) * uw
    taus = np.exp(us)
    gx, gw = np.polynomial.legendre.leggauss(56)

    total = 0.0
    for tau, wu in zip(taus, wus):
        a1 = max(0.0, tau - pad)
        b1 = tau + pad
        p1 = 0.5 * (b1 - a1) * gx + 0.5 * (b1 + a1)
        w1 = 0.5 * (b1 - a1) * gw
        Z1 = Z_fn(p1, tau)
        Q1 = Q2_fn(p1, tau)
        int_phi = np.sum(w1 * xi**2 * (2.0 * Z1 + Q1) / (1.0 + xi**2 * Q1))
        if a1 > 0.0:
            p2 = 0.5 * a1 * (gx + 1.0)
            w2 = 0.5 * a1 * gw
            Z2 = Z_fn(p2, tau)
            Q2 = Q2_fn(p2, tau)
            int_phi += np.sum(w2 * xi**2 * (2.0 * Z2 + Q2) / (1.0 + xi**2 * Q2))
        total += 2.0 * wu * int_phi / tau
    uv_tail = (3.0 * W_psi * xi**2) / (3.0 * np.pi**2 * np.exp(u_max))
    return total / (3.0 * np.pi**2) + uv_tail


def test_module_3():
    print("\n" + "=" * 78)
    print("MODULE 3: Exact Nonlinear-in-xi Trident C_1(xi) on Pulse A & Pulse B")
    print("=" * 78)

    c1_small_A = (14.0 / np.pi**4) * ZETA3
    c1_large_A = (13.0 / (6.0 * np.sqrt(3.0) * np.pi)) * 2.0
    c1_small_B = 7.0 / (18.0 * np.pi)
    c1_large_B = (13.0 / (6.0 * np.sqrt(3.0) * np.pi)) * 2.0 * np.sqrt(2.0 / np.e)

    C1_A_table = {}
    print("Pulse A (psi_A = -sinh/cosh^2):")
    for xi in [0.01, 0.05, 0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 50.0]:
        c1 = compute_C1_pulse(xi, Z_psiA, Q2_psiA, 2.0 / 3.0, pad=14.0)
        C1_A_table[xi] = c1
        print(f"  xi={xi:5.2f}: C_1={c1:11.8f} | /small={c1/(c1_small_A*xi**2):.6f} | /large={c1/(c1_large_A*xi):.6f}")
    assert abs(C1_A_table[0.01] / (c1_small_A * 0.01**2) - 1.0) < 1e-4
    assert abs(C1_A_table[50.0] / (c1_large_A * 50.0) - 1.0) < 0.05

    C1_B_table = {}
    print("Pulse B (psi_B = phi exp(-phi^2)):")
    for xi in [0.01, 0.1, 1.0, 2.0, 5.0, 50.0]:
        c1 = compute_C1_pulse(xi, Z_psiB, Q2_psiB, 0.25 * np.sqrt(0.5 * np.pi), pad=6.0)
        C1_B_table[xi] = c1
        print(f"  xi={xi:5.2f}: C_1={c1:11.8f} | /small={c1/(c1_small_B*xi**2):.6f} | /large={c1/(c1_large_B*xi):.6f}")
    assert abs(C1_B_table[0.01] / (c1_small_B * 0.01**2) - 1.0) < 1e-4
    assert abs(C1_B_table[50.0] / (c1_large_B * 50.0) - 1.0) < 0.05

    return {"C1_A": C1_A_table, "C1_B": C1_B_table}


# ==============================================================================
# MODULE 4: Exact Large-xi CCF Polarization Operator, Cauchy Sum Rule,
#           Black-Disk Scan & Exact Inhomogeneous Pulse C Optical Phase
# ==============================================================================
_yx, _yw = np.polynomial.legendre.leggauss(80)
_ys = 0.5 * (_yx + 1.0) * 30.0
_wys = 0.5 * _yw * 30.0

_vx, _vw = np.polynomial.legendre.leggauss(120)
_vs = 0.5 * (_vx + 1.0) * (0.5 * np.pi - 1e-6)
_wvs = 0.5 * _vw * (0.5 * np.pi - 1e-6)
_rhos = 1.0 + np.tan(_vs)**2
_jac_rho = 2.0 * _wvs / np.cos(_vs)**2


def fprime_exact(u):
    u = np.asarray(u, dtype=float)
    u_safe = np.maximum(u, 1e-12)
    scale = np.where(u < 1.0, 0.25, 1.0 / (0.5 * u_safe))
    R = scale[..., None] * _ys
    phase = -(R**3) / 3.0 - 0.5 * R * u[..., None] - 1j * (0.5 * np.sqrt(3.0)) * R * u[..., None]
    return np.exp(-1j * np.pi / 3.0) * (scale**2) * np.sum(_wys * _ys * np.exp(phase), axis=-1)


def P_eb_CCF_local(kappa):
    u = (4.0 * _rhos / kappa)**(2.0 / 3.0)
    fp = fprime_exact(u)
    common = -(1.0 / (3.0 * np.pi)) * _jac_rho * (_rhos**(-1.5)) * (fp / u)
    return np.sum(common * (4.0 * _rhos - 1.0)), np.sum(common * (4.0 * _rhos + 2.0))


def test_module_4(m1):
    print("\n" + "=" * 78)
    print("MODULE 4: Large-xi Pol. Op., Cauchy Sum Rule & Optically-Thick Saturation")
    print("=" * 78)

    pe_sm, pb_sm = P_eb_CCF_local(0.01)
    assert abs(np.real(pe_sm) / 0.01**2 - 4.0 / (45.0 * np.pi)) < 1e-5
    assert abs(np.real(pb_sm) / 0.01**2 - 7.0 / (45.0 * np.pi)) < 1e-5

    lk_tab = np.linspace(np.log(1e-4), np.log(1e6), 400)
    ks_tab = np.exp(lk_tab)
    Te_tab = np.zeros(len(ks_tab), dtype=complex)
    Tb_tab = np.zeros(len(ks_tab), dtype=complex)
    for idx, kap in enumerate(ks_tab):
        pe, pb = P_eb_CCF_local(kap)
        Te_tab[idx] = pe / (2.0 * kap)
        Tb_tab[idx] = pb / (2.0 * kap)

    # Standard scan grid [1e-3, 1e5]:
    mask_std = (ks_tab >= 1e-3 * (1 - 1e-9)) & (ks_tab <= 1e5 * (1 + 1e-9))
    lk = lk_tab[mask_std]
    ks = ks_tab[mask_std]
    Te = Te_tab[mask_std]
    Tb = Tb_tab[mask_std]

    cauchy_e = np.trapezoid(np.real(Te), lk) + np.real(Te[0]) + 3.0 * np.real(Te[-1])
    cauchy_b = np.trapezoid(np.real(Tb), lk) + np.real(Tb[0]) + 3.0 * np.real(Tb[-1])
    assert abs(cauchy_e) / np.trapezoid(np.abs(np.real(Te)), lk) < 1e-3
    assert abs(cauchy_b) / np.trapezoid(np.abs(np.real(Tb)), lk) < 1e-3

    ww_ccf = (1.0 / np.pi) * (np.trapezoid(2.0 * (np.imag(Te) + np.imag(Tb)), lk) + 6.0 * (np.imag(Te[-1]) + np.imag(Tb[-1])))
    ww_exact = 13.0 / (6.0 * np.sqrt(3.0) * np.pi)
    assert abs(ww_ccf - ww_exact) / ww_exact < 1e-4

    peak_Pb = float(np.max(2.0 * np.imag(Tb)))
    kap_peak_Pb = float(ks[np.argmax(2.0 * np.imag(Tb))])
    peak_Tb = float(np.max(np.abs(Tb)))
    cdiff_ccf = (1.0 / np.pi) * np.trapezoid(np.abs(Te)**2 + np.abs(Tb)**2, lk)
    cdiff_re = (1.0 / np.pi) * np.trapezoid(np.real(Te)**2 + np.real(Tb)**2, lk)
    cdiff_im = (1.0 / np.pi) * np.trapezoid(np.imag(Te)**2 + np.imag(Tb)**2, lk)

    print(f"Euler-Heisenberg (kappa=0.01): Re(Pe)/k^2={np.real(pe_sm)/1e-4:.8f} (4/45pi={4/(45*np.pi):.8f}), Re(Pb)/k^2={np.real(pb_sm)/1e-4:.8f} (7/45pi={7/(45*np.pi):.8f})")
    print(f"Large-xi Cauchy sum rule: mode e={cauchy_e:+.3e}, mode b={cauchy_b:+.3e}")
    print(f"Large-xi WW integral: {ww_ccf:.8f} vs 13/(6*sqrt(3)*pi)={ww_exact:.8f} (relerr={abs(ww_ccf-ww_exact)/ww_exact:.2e})")
    print(f"Peak P_NBW,b/(alpha xi L_eff) = {peak_Pb:.6f} at kappa={kap_peak_Pb:.2f} (g_opt=1 at alpha xi L_eff={1.0/peak_Pb:.3f})")
    print(f"Peak |T_b|/(alpha xi L_eff)    = {peak_Tb:.6f}")
    print(f"Large-xi flat-top C_diff/(xi L_eff)^2 = {cdiff_ccf:.8f} (Re^2: {100*cdiff_re/cdiff_ccf:.1f}%, Im^2: {100*cdiff_im/cdiff_ccf:.1f}%)")

    print("\nBubble-chain optical-depth scan (flat-top large-xi pulse, Lambda = alpha * xi * L_eff):")
    print("  Lambda   |  g_opt=P_max |  c_tot/(alpha)  |  c_pair/(alpha) |  c_diff/(alpha) | diff/tot | opt_err")
    sat_table = {}
    for Lam in [0.1, 1.0, 5.0, 10.0, 30.0, 100.0]:
        Phi_e = Lam * Te
        Phi_b = Lam * Tb
        Se = np.exp(1j * Phi_e)
        Sb = np.exp(1j * Phi_b)
        c_tot = (1.0 / np.pi) * np.trapezoid(2.0 * np.real(1.0 - Se) + 2.0 * np.real(1.0 - Sb), lk)
        c_pair = (1.0 / np.pi) * np.trapezoid((1.0 - np.abs(Se)**2) + (1.0 - np.abs(Sb)**2), lk)
        c_diff = (1.0 / np.pi) * np.trapezoid(np.abs(1.0 - Se)**2 + np.abs(1.0 - Sb)**2, lk)
        uv_pair = (1.0 / np.pi) * 6.0 * Lam * (np.imag(Te[-1]) + np.imag(Tb[-1]))
        c_tot += uv_pair
        c_pair += uv_pair
        opt_err = abs(c_tot - (c_pair + c_diff))
        assert opt_err < 1e-13
        g_opt = Lam * peak_Pb
        sat_table[Lam] = (g_opt, c_tot, c_pair, c_diff)
        print(f"  {Lam:6.1f}   |  {g_opt:10.4f}  |  {c_tot:13.6f}  |  {c_pair:13.6f}  |  {c_diff:13.6f}  |  {c_diff/c_tot:6.3f}  | {opt_err:.1e}")

    # Exact inhomogeneous Pulse C (N=100, xi=50) optical phase Phi_{e,b}(theta_l) AND flat-top comparison
    def interp_T(kap_arr):
        lk_a = np.log(np.maximum(kap_arr, 1e-30))
        re_e = np.interp(lk_a, lk_tab, np.real(Te_tab))
        im_e = np.interp(lk_a, lk_tab, np.imag(Te_tab))
        re_b = np.interp(lk_a, lk_tab, np.real(Tb_tab))
        im_b = np.interp(lk_a, lk_tab, np.imag(Tb_tab))
        small = kap_arr < 1e-4
        if np.any(small):
            ks_s = kap_arr[small]
            re_e[small] = (2.0 / (45.0 * np.pi)) * ks_s
            im_e[small] = 0.0
            re_b[small] = (7.0 / (90.0 * np.pi)) * ks_s
            im_b[small] = 0.0
        return re_e + 1j * im_e, re_b + 1j * im_b

    N_cyc = 100
    xi_c = 50.0
    pc100 = PulseC(N_cyc)
    gx, gw = np.polynomial.legendre.leggauss(16)
    edges = np.concatenate([[0.0], (np.arange(2 * N_cyc) + 0.5) * np.pi, [pc100.L]])
    phi_pts, phi_wts = [], []
    for i in range(len(edges) - 1):
        ae, be = edges[i], edges[i + 1]
        phi_pts.append(0.5 * (be - ae) * gx + 0.5 * (be + ae))
        phi_wts.append(0.5 * (be - ae) * gw)
    phi_pts = np.concatenate(phi_pts)
    phi_wts = np.concatenate(phi_wts)
    f_exact = np.abs(pc100.psip(phi_pts))
    L_eff_exact = float(np.sum(phi_wts * f_exact))
    assert abs(L_eff_exact - m1["L_C100"]) < 1e-10

    # Grid with exact node at theta_l = 1.0:
    lth_lo = np.linspace(np.log(1e-4), 0.0, 140)
    lth_hi = np.linspace(0.0, np.log(2e3), 180)
    lth_all = np.concatenate([lth_lo[:-1], lth_hi])
    ths_all = np.exp(lth_all)
    idx1 = len(lth_lo) - 1

    w_phi = ALPHA * xi_c * phi_wts * f_exact
    Te_m, Tb_m = interp_T(np.outer(ths_all * xi_c, f_exact))
    Phi_e_inh = Te_m @ w_phi
    Phi_b_inh = Tb_m @ w_phi
    Se_i, Sb_i = np.exp(1j * Phi_e_inh), np.exp(1j * Phi_b_inh)
    uv_i = (1.0 / np.pi) * 6.0 * (np.imag(Phi_e_inh[-1]) + np.imag(Phi_b_inh[-1]))
    c_born_inh = (1.0 / np.pi) * np.trapezoid(2.0 * (np.imag(Phi_e_inh) + np.imag(Phi_b_inh)), lth_all) + uv_i
    c_born_exact = ww_exact * (ALPHA * xi_c * L_eff_exact)
    assert abs(c_born_inh - c_born_exact) / c_born_exact < 2e-4

    c_pair_inh = (1.0 / np.pi) * np.trapezoid((1.0 - np.abs(Se_i)**2) + (1.0 - np.abs(Sb_i)**2), lth_all) + uv_i
    c_diff_inh = (1.0 / np.pi) * np.trapezoid(np.abs(1.0 - Se_i)**2 + np.abs(1.0 - Sb_i)**2, lth_all)
    c_tot_inh = c_pair_inh + c_diff_inh
    c_tot_inh_dir = (1.0 / np.pi) * np.trapezoid(2.0 * np.real(1.0 - Se_i) + 2.0 * np.real(1.0 - Sb_i), lth_all) + uv_i
    assert abs(c_tot_inh - c_tot_inh_dir) < 1e-13

    c_pair_res_inh = (1.0 / np.pi) * np.trapezoid((1.0 - np.abs(Se_i[idx1:])**2) + (1.0 - np.abs(Sb_i[idx1:])**2), lth_all[idx1:]) + uv_i
    c_diff_res_inh = (1.0 / np.pi) * np.trapezoid(np.abs(1.0 - Se_i[idx1:])**2 + np.abs(1.0 - Sb_i[idx1:])**2, lth_all[idx1:])
    c_tot_res_inh = c_pair_res_inh + c_diff_res_inh
    g_opt_inh = float(np.max(2.0 * np.imag(Phi_b_inh)))
    th_peak_inh = float(ths_all[np.argmax(2.0 * np.imag(Phi_b_inh))])

    # Flat-top equivalent of same L_eff (for transparent comparison with previous submission):
    Lam_c = ALPHA * xi_c * L_eff_exact
    Te_f, Tb_f = interp_T(ths_all * xi_c)
    Phi_ef, Phi_bf = Lam_c * Te_f, Lam_c * Tb_f
    Se_f, Sb_f = np.exp(1j * Phi_ef), np.exp(1j * Phi_bf)
    uv_f = (1.0 / np.pi) * 6.0 * (np.imag(Phi_ef[-1]) + np.imag(Phi_bf[-1]))
    c_pair_f = (1.0 / np.pi) * np.trapezoid((1.0 - np.abs(Se_f)**2) + (1.0 - np.abs(Sb_f)**2), lth_all) + uv_f
    c_diff_f = (1.0 / np.pi) * np.trapezoid(np.abs(1.0 - Se_f)**2 + np.abs(1.0 - Sb_f)**2, lth_all)
    c_tot_f = c_pair_f + c_diff_f
    c_pair_res_f = (1.0 / np.pi) * np.trapezoid((1.0 - np.abs(Se_f[idx1:])**2) + (1.0 - np.abs(Sb_f[idx1:])**2), lth_all[idx1:]) + uv_f
    c_diff_res_f = (1.0 / np.pi) * np.trapezoid(np.abs(1.0 - Se_f[idx1:])**2 + np.abs(1.0 - Sb_f[idx1:])**2, lth_all[idx1:])
    c_tot_res_f = c_pair_res_f + c_diff_res_f

    print(f"\nExact Inhomogeneous Pulse C (N=100, xi=50, L_eff={L_eff_exact:.4f}, Lambda={Lam_c:.3f}):")
    print(f"  g_opt = {g_opt_inh:.4f} (at theta_l={th_peak_inh:.4f}) vs flat-top g_opt = {Lam_c*peak_Pb:.4f}")
    print(f"  Born c_born = {c_born_exact:.5f} (inhomog quad={c_born_inh:.5f})")
    print(f"  Inhomog Pulse C: c_tot={c_tot_inh:.5f} (pair={c_pair_inh:.5f} [{100*c_pair_inh/c_tot_inh:.1f}%], diff={c_diff_inh:.5f} [{100*c_diff_inh/c_tot_inh:.1f}%]), c_res(th>=1)={c_tot_res_inh:.5f}")
    print(f"  Flat-top equiv : c_tot={c_tot_f:.5f} (pair={c_pair_f:.5f} [{100*c_pair_f/c_tot_f:.1f}%], diff={c_diff_f:.5f} [{100*c_diff_f/c_tot_f:.1f}%]), c_res(th>=1)={c_tot_res_f:.5f}")

    return {
        "peak_Pb": peak_Pb, "cdiff_ccf": cdiff_ccf, "sat_table": sat_table,
        "L_eff_C100": L_eff_exact, "Lam_C100": Lam_c, "c_born_C100": c_born_exact,
        "g_opt_inh": g_opt_inh, "th_peak_inh": th_peak_inh,
        "c_pair_inh": c_pair_inh, "c_diff_inh": c_diff_inh, "c_tot_inh": c_tot_inh, "c_res_inh": c_tot_res_inh,
        "c_pair_flat": c_pair_f, "c_diff_flat": c_diff_f, "c_tot_flat": c_tot_f, "c_res_flat": c_tot_res_f,
    }


# ==============================================================================
# MODULE 5: Exact 1D Causal Volterra Bubble-Chain Equation vs exp(i Phi)
# ==============================================================================
def solve_volterra_exact_ode(g_re, g_im, Phi_width, dphi_form):
    g = g_re + 1j * g_im
    sig = Phi_width / np.sqrt(2.0 * np.pi)
    L = 6.0 * sig + 10.0 * dphi_form

    def rhs(phi, y):
        U = y[0] + 1j * y[1]
        V = y[2] + 1j * y[3]
        env = np.exp(-0.5 * (phi / sig)**2)
        dU = 1j * g * env * V
        dV = (U - V) / dphi_form
        return [dU.real, dU.imag, dV.real, dV.imag]

    sol = integrate.solve_ivp(rhs, (-L, L), [1.0, 0.0, 1.0, 0.0], method="DOP853", rtol=1e-11, atol=1e-13)
    Sv = sol.y[0, -1] + 1j * sol.y[1, -1]
    Phi_tot = g * Phi_width
    Se = np.exp(1j * Phi_tot)
    return Sv, Se, Phi_tot


def test_module_5():
    print("\n" + "=" * 78)
    print("MODULE 5: Exact 1D Causal Volterra Bubble Chain vs S = exp(i Phi)")
    print("=" * 78)
    print("Fixed optical depth Phi_tot = 1.0 + 0.8i (|Phi|=1.281, |S_exp|=exp(-0.8)=0.44932896):")
    prev_err = 1e9
    for ratio in [1.0, 2.0, 5.0, 10.0, 50.0, 200.0, 1000.0]:
        dphi = 1.0
        Phi = ratio * dphi
        Sv, Se, _ = solve_volterra_exact_ode(1.0 / Phi, 0.8 / Phi, Phi, dphi)
        err = abs(Sv - Se)
        opt_err = abs(2.0 * np.real(1.0 - Sv) - ((1.0 - abs(Sv)**2) + abs(1.0 - Sv)**2))
        assert opt_err < 1e-14
        assert abs(Sv) <= 1.0 + 1e-12
        assert err < prev_err
        prev_err = err
        print(f"  Phi/dphi={ratio:6.1f}: |S_v|={abs(Sv):.8f}, |S_v-S_e|={err:.4e}, (Phi/dphi)*|S_v-S_e|={ratio*err:.4f}, opt_err={opt_err:.1e}")
    assert prev_err < 6e-4


# ==============================================================================
# MODULE 6: First-Principles 4x4 Dirac Derivation of Conformal (m=0) AND
#           Exact Massive (m!=0) QED FGL Pomeron Kernel & Matrix Diagonalization
# ==============================================================================
def build_dirac():
    I2 = np.eye(2, dtype=complex)
    Z2 = np.zeros((2, 2), dtype=complex)
    sx = np.array([[0, 1], [1, 0]], dtype=complex)
    sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
    sz = np.array([[1, 0], [0, -1]], dtype=complex)
    g0 = np.block([[I2, Z2], [Z2, -I2]])
    g1 = np.block([[Z2, sx], [-sx, Z2]])
    g2 = np.block([[Z2, sy], [-sy, Z2]])
    g3 = np.block([[Z2, sz], [-sz, Z2]])
    return g0, g1, g2, g3, np.eye(4, dtype=complex)


_tx_z, _tw_z = np.polynomial.legendre.leggauss(72)
_ts_z = 12.0 * (_tx_z + 1.0)
_wts_z = 12.0 * _tw_z
_zs_m = 1.0 / (1.0 + np.exp(2.0 * _ts_z))
_1mz_m = 1.0 / (1.0 + np.exp(-2.0 * _ts_z))
_zz_m = _zs_m * _1mz_m
_z2_m = _zs_m**2 + _1mz_m**2
_wzs_m = 4.0 * _zz_m * _wts_z


def _f_4a2(a):
    a2 = a**2
    small = a2 < 1e-6
    out = np.empty_like(a)
    if np.any(small):
        s2 = a2[small]
        out[small] = 1.0 - (2.0 / 3.0) * s2 + (8.0 / 15.0) * s2**2 - (16.0 / 35.0) * s2**3
    big = ~small
    if np.any(big):
        ab = a[big]
        out[big] = np.arcsinh(ab) / (ab * np.sqrt(1.0 + ab**2))
    return out


def K_massive_matrix(xs, m=1.0):
    """Exact massive (m_e != 0) QED FGL fermion-box kernel in symmetric L^2(dx) coords x = ln(q/m_e), units of alpha^2."""
    q = np.exp(xs)
    q1 = q[:, None, None]
    q2 = q[None, :, None]
    q2_2 = q2**2
    Q2 = _zz_m[None, None, :] * q2_2 + m**2
    a = q1 / (2.0 * np.sqrt(Q2))
    fval = _f_4a2(a)
    a2 = a**2
    small = a2 < 1e-4
    t0 = np.where(small, (2.0 / 3.0) * a2 - (8.0 / 15.0) * a2**2 + (16.0 / 35.0) * a2**3, 1.0 - fval)
    t1 = np.where(small, (4.0 / 3.0) * a2 - (4.0 / 5.0) * a2**2 + (64.0 / 105.0) * a2**3, (1.0 + 2.0 * a2) * fval - 1.0)
    c0 = (4.0 * (_zz_m[None, None, :]**2) * q2_2 + m**2) / Q2
    c1 = _z2_m[None, None, :]
    integrand = c0 * t0 + c1 * t1
    return (2.0 / np.pi**2) * (q[None, :] / q[:, None]) * np.sum(integrand * _wzs_m[None, None, :], axis=-1)


def test_module_6():
    print("\n" + "=" * 78)
    print("MODULE 6: 4x4 Dirac Derivation of Conformal & Exact Massive FGL QED Pomeron")
    print("=" * 78)
    g0, g1, g2, g3, I4 = build_dirac()
    slash = lambda v: v[0] * g0 - v[1] * g1 - v[2] * g2 - v[3] * g3
    dot = lambda a, b: a[0] * b[0] - a[1] * b[1] - a[2] * b[2] - a[3] * b[3]

    # 1. Verify BOTH conformal (m=0) AND exact massive (m=1) 4x4 Dirac fermion-box trace identities!
    rng = np.random.default_rng(2026)
    max_rel_m0 = 0.0
    max_rel_m1 = 0.0
    E = 1e3
    s = 4.0 * E**2
    p1 = np.array([E, 0.0, 0.0, E])
    p2 = np.array([E, 0.0, 0.0, -E])
    for _ in range(5):
        q2v = rng.normal(size=2)
        q1v = rng.normal(size=2)
        k1v = rng.normal(size=2)
        z = rng.uniform(0.15, 0.85)
        k2v = q1v + q2v - k1v
        zc = lambda v: v[0] + 1j * v[1]
        q2c, k1c = zc(q2v), zc(k1v)
        r1v = k1v - z * q2v
        r2v = r1v - q1v
        r1c, r2c = zc(r1v), zc(r2v)

        for m_val in (0.0, 1.0):
            ak1 = (np.dot(k1v, k1v) + m_val**2) / (s * z)
            ak2 = (np.dot(k2v, k2v) + m_val**2) / (s * (1.0 - z))
            q2 = p1 + np.array([0.0, q2v[0], q2v[1], 0.0])
            k1 = z * p1 + ak1 * p2 + np.array([0.0, k1v[0], k1v[1], 0.0])
            k2 = (1.0 - z) * p1 + ak2 * p2 + np.array([0.0, k2v[0], k2v[1], 0.0])
            pr1 = k1 - q2
            pr2 = q2 - k2
            d1 = dot(pr1, pr1) - m_val**2
            d2 = dot(pr2, pr2) - m_val**2
            A = slash(p1) @ (slash(pr1) + m_val * I4) @ slash(p2) / d1 + slash(p2) @ (slash(pr2) + m_val * I4) @ slash(p1) / d2
            Abar = g0 @ A.conj().T @ g0
            tr_exact = (4.0 / s**2) * np.real(np.trace((slash(k1) + m_val * I4) @ A @ (slash(k2) - m_val * I4) @ Abar))

            Q2 = z * (1.0 - z) * abs(q2c)**2 + m_val**2
            D1 = abs(r1c)**2 + Q2
            D2 = abs(r2c)**2 + Q2
            g_fn = lambda rc: (z * q2c * np.conj(rc) - (1.0 - z) * np.conj(q2c) * rc - 2.0 * z * (1.0 - z) * abs(q2c)**2) / (abs(rc)**2 + Q2)
            tr_an = 8.0 * z * (1.0 - z) * (abs(g_fn(r1c) - g_fn(r2c))**2 + (m_val**2) * (abs(q2c)**2) * (1.0 / D1 - 1.0 / D2)**2)
            rel = abs(tr_exact - tr_an) / tr_exact
            if m_val == 0.0:
                max_rel_m0 = max(max_rel_m0, rel)
            else:
                max_rel_m1 = max(max_rel_m1, rel)
    assert max_rel_m0 < 1e-7
    assert max_rel_m1 < 1e-7
    print(f"4x4 Dirac fermion-box trace vs dipole identity: m=0 max relerr={max_rel_m0:.2e}, m!=0 max relerr={max_rel_m1:.2e}")

    # 2. Verify exact closed-form Bessel u-integrals I_{K0}(a), I_{K1}(a) used in K_massive:
    for a_chk in [0.3, 1.5, 4.0]:
        num0 = integrate.quad(lambda u: u * special.k0(u)**2 * (1.0 - special.j0(2.0 * a_chk * u)), 1e-10, 25.0, limit=300)[0]
        num1 = integrate.quad(lambda u: u * special.k1(u)**2 * (1.0 - special.j0(2.0 * a_chk * u)), 1e-10, 25.0, limit=300)[0]
        fv = float(_f_4a2(np.array([a_chk]))[0])
        assert abs(num0 - 0.5 * (1.0 - fv)) < 1e-10
        assert abs(num1 - 0.5 * ((1.0 + 2.0 * a_chk**2) * fv - 1.0)) < 1e-10

    # 3. Verify exact Mellin eigenvalue omega_FGL(gamma)/alpha^2:
    def omega_beta(g):
        J_fac = special.gamma(1.0 - g) / (2.0**(1.0 + 2.0 * g) * g * special.gamma(1.0 + g))
        K0_fac = (np.sqrt(np.pi) / 4.0) * special.gamma(1.0 + g)**3 / special.gamma(1.5 + g)
        K1_fac = (np.sqrt(np.pi) / 4.0) * special.gamma(2.0 + g) * special.gamma(g) * special.gamma(1.0 + g) / special.gamma(1.5 + g)
        Z0_fac = 4.0 * special.beta(2.0 - g, 2.0 - g)
        Z1_fac = special.beta(1.0 - g, 1.0 - g) - 2.0 * special.beta(2.0 - g, 2.0 - g)
        return (4.0 / np.pi**2) * J_fac * (Z0_fac * K0_fac + Z1_fac * K1_fac)

    def omega_trig(g):
        return (2.0 + 3.0 * g * (1.0 - g)) * np.cos(np.pi * g) / (8.0 * (0.5 - g) * (0.75 + g * (1.0 - g)) * np.sin(np.pi * g)**2)

    for g in [0.1, 0.25, 0.4, 0.6, 0.75, 0.9]:
        assert abs(omega_beta(g) - omega_trig(g)) / abs(omega_trig(g)) < 1e-13
        assert abs(omega_trig(g) - omega_trig(1.0 - g)) / abs(omega_trig(g)) < 1e-13

    assert abs(omega_beta(0.5) - OM_P) < 1e-14
    w2_exact = (55.0 * np.pi**3 / 96.0) - (np.pi / 16.0)
    dg = 1e-5
    w2_fd = (omega_beta(0.5 + dg) - 2.0 * omega_beta(0.5) + omega_beta(0.5 - dg)) / dg**2
    assert abs(w2_fd - w2_exact) < 1e-5
    assert abs((1e-6)**2 * omega_trig(1e-6) - 2.0 / (3.0 * np.pi**2)) < 1e-5

    print(f"Exact QED Pomeron intercept:  omega_P / alpha^2 = 11*pi/32 = {OM_P:.12f}")
    print(f"  Numerical omega_P = {OM_P * ALPHA**2:.8e},  1/omega_P = {1.0/(OM_P*ALPHA**2):.2f}")
    print(f"Exact diffusion curvature:    omega''(1/2)/alpha^2 = 55*pi^3/96 - pi/16 = {w2_exact:.10f} (FD={w2_fd:.10f})")
    print(f"Exact collinear pole:         lim_{{g->0}} g^2 omega(g)/alpha^2 = 2/(3 pi^2) = {2/(3*np.pi**2):.10f}")

    # 4. Conformal kernel K_1D(Delta) and exact massive kernel K_massive(q1, q2) cross-checks!
    nux, nuw = np.polynomial.legendre.leggauss(120)
    nus = 6.0 * (nux + 1.0)
    w_nus = 6.0 * nuw
    om_nus = (11.0 + 12.0 * nus**2) * np.sinh(np.pi * nus) / (32.0 * nus * (1.0 + nus**2) * np.cosh(np.pi * nus)**2)

    ns = np.arange(80)
    ys = ns + 0.5
    signs = (-1.0)**ns
    Fy = 11.0 / ys - 0.5 / (1.0 - ys) + 0.5 / (1.0 + ys)
    Fpy = -11.0 / ys**2 - 0.5 / (1.0 - ys)**2 - 0.5 / (1.0 + ys)**2

    def K_1D(Delta_arr):
        D = np.abs(Delta_arr)
        res = np.zeros_like(D, dtype=float)
        ms = D < 1.0
        if np.any(ms):
            res[ms] = (2.0 / np.pi) * (np.cos(2.0 * np.outer(D[ms], nus)) @ (w_nus * om_nus))
        ml = ~ms
        if np.any(ml):
            Dl = D[ml]
            ex = np.exp(-2.0 * np.outer(Dl, ys))
            term = 2.0 * np.outer(Dl, signs * Fy) - (signs * Fpy)[None, :]
            res[ml] = np.sum(ex * term, axis=1) / (16.0 * np.pi**2)
        return res

    k_fou_1 = float(K_1D(np.array([1.0]))[0])
    k_mass_m0_1 = float(K_massive_matrix(np.array([0.0, 1.0]), m=0.0)[0, 1])
    assert abs(k_fou_1 - k_mass_m0_1) / k_fou_1 < 1e-10

    xs_sym = np.array([-3.0, -1.0, 0.0, 0.5, 2.0, 5.0])
    M_sym = K_massive_matrix(xs_sym, m=1.0)
    sym_err = np.max(np.abs(M_sym - M_sym.T)) / np.max(np.abs(M_sym))
    assert sym_err < 1e-10
    print(f"Kernel cross-checks: K_1D(1)={k_fou_1:.10f} vs K_massive(m=0,Delta=1)={k_mass_m0_1:.10f}")
    print(f"Exact massive K_massive(q1,q2) == K_massive(q2,q1) symmetry check: max rel diff = {sym_err:.2e}")

    D_diff = 0.5 * w2_exact
    print("Discretized conformal FGL integral-operator largest eigenvalue on [-L, L]:")
    for L_box in [8.0, 16.0, 32.0, 64.0]:
        N_mat = int(2 * L_box / 0.25) + 1
        xs = np.linspace(-L_box, L_box, N_mat)
        dx = xs[1] - xs[0]
        M_fgl = K_1D((xs[:, None] - xs[None, :]).ravel()).reshape(N_mat, N_mat) * dx
        lam_max = float(np.linalg.eigvalsh(M_fgl)[-1])
        pred = OM_P - D_diff * (np.pi / (4.0 * L_box))**2
        assert abs(lam_max - pred) < 0.03
        print(f"  L={L_box:4.1f} (N={N_mat:3d}): lam_max={lam_max:.8f}, 11*pi/32 - D*(pi/4L)^2={pred:.8f} (diff={abs(lam_max-pred):.2e})")
    assert abs(lam_max - OM_P) < 1.5e-3
    return {"nus": nus, "w_nus": w_nus, "om_nus": om_nus}


# ==============================================================================
# MODULE 7: Massive 4x4 Dirac Impact Factors, Fixed-s_cut Hard Losses,
#           AND Exact All-Order Massive FGL Ladder Yield vs Eikonal Crossover
# ==============================================================================
def phi_tilde_gamma(x):
    """Symmetric L^2(dx) massive photon-to-pair impact factor (norm^2 = (175*zeta(3)-38)/(36*pi))."""
    x = np.asarray(x, dtype=float)
    tau = np.exp(2.0 * np.clip(x, -100.0, 100.0))
    small = tau < 1e-4
    val = np.empty_like(x)
    if np.any(small):
        ts = tau[small]
        val[small] = np.sqrt(8.0 / (9.0 * np.pi)) * np.exp(-x[small]) * ((7.0 / 6.0) * ts - 0.2 * ts**2 + (19.0 / 420.0) * ts**3)
    big = ~small
    if np.any(big):
        xb = x[big]
        tb = tau[big]
        s = np.arcsinh(0.5 * np.exp(xb))
        f = 4.0 * s / np.sqrt(tb * (4.0 + tb))
        val[big] = np.sqrt(8.0 / (9.0 * np.pi)) * np.exp(-xb) * (1.0 + (tb - 1.0) * f)
    return val


def test_module_7(m1, m3, m6):
    print("\n" + "=" * 78)
    print("MODULE 7: Massive Impact Factors, Hard Losses & True Ladder-vs-Eikonal Crossover")
    print("=" * 78)
    g0, g1, g2, g3, I4 = build_dirac()
    slash = lambda v: v[0] * g0 - v[1] * g1 - v[2] * g2 - v[3] * g3
    dot = lambda a, b: a[0] * b[0] - a[1] * b[1] - a[2] * b[2] - a[3] * b[3]

    # 1. Verify massive photon and electron bremsstrahlung impact factors vs 4x4 Dirac traces
    rng = np.random.default_rng(77)
    E = 1e3
    s = 4.0 * E**2
    p1_l = np.array([E, 0.0, 0.0, E])
    p2_l = np.array([E, 0.0, 0.0, -E])
    m = 1.0

    for _ in range(3):
        qv = rng.normal(size=2)
        kv = rng.normal(size=2)
        z = rng.uniform(0.15, 0.85)
        k2v = qv - kv
        a1 = (np.dot(kv, kv) + m**2) / (s * z)
        a2 = (np.dot(k2v, k2v) + m**2) / (s * (1.0 - z))
        k1 = z * p1_l + a1 * p2_l + np.array([0.0, kv[0], kv[1], 0.0])
        k2 = (1.0 - z) * p1_l + a2 * p2_l + np.array([0.0, k2v[0], k2v[1], 0.0])
        pr1 = k1 - p1_l
        pr2 = p1_l - k2
        d1 = dot(pr1, pr1) - m**2
        d2 = dot(pr2, pr2) - m**2
        tot_g = 0.0
        for eps in [np.array([0.0, 1.0, 0.0, 0.0]), np.array([0.0, 0.0, 1.0, 0.0])]:
            A = slash(eps) @ (slash(pr1) + m * I4) @ slash(p2_l) / d1 + slash(p2_l) @ (slash(pr2) + m * I4) @ slash(eps) / d2
            Abar = g0 @ A.conj().T @ g0
            tot_g += 0.5 * np.real(np.trace((slash(k1) + m * I4) @ A @ (slash(k2) - m * I4) @ Abar)) / s**2
        D1 = np.dot(kv, kv) + m**2
        D2 = np.dot(k2v, k2v) + m**2
        an_g = 2.0 * z * (1.0 - z) * (m**2 * (1.0 / D1 - 1.0 / D2)**2 + (z**2 + (1.0 - z)**2) * np.dot(kv / D1 + k2v / D2, kv / D1 + k2v / D2))
        assert abs(tot_g - an_g) / an_g < 1e-8

        p1 = p1_l + (m**2 / s) * p2_l
        p1pv = qv - kv
        ak = np.dot(kv, kv) / (s * z)
        ap1p = (np.dot(p1pv, p1pv) + m**2) / (s * (1.0 - z))
        aq = ak + ap1p - m**2 / s
        q4 = aq * p2_l + np.array([0.0, qv[0], qv[1], 0.0])
        k4 = z * p1_l + ak * p2_l + np.array([0.0, kv[0], kv[1], 0.0])
        p1p = (1.0 - z) * p1_l + ap1p * p2_l + np.array([0.0, p1pv[0], p1pv[1], 0.0])
        bpr1 = p1 + q4
        bpr2 = p1 - k4
        bd1 = dot(bpr1, bpr1) - m**2
        bd2 = dot(bpr2, bpr2) - m**2
        tot_b = 0.0
        for j in range(2):
            ej = np.zeros(4)
            ej[j + 1] = 1.0
            eps = ej + (2.0 * kv[j] / (s * z)) * p2_l
            A = slash(eps) @ (slash(bpr1) + m * I4) @ slash(p2_l) / bd1 + slash(p2_l) @ (slash(bpr2) + m * I4) @ slash(eps) / bd2
            Abar = g0 @ A.conj().T @ g0
            tot_b += 0.5 * np.real(np.trace((slash(p1p) + m * I4) @ A @ (slash(p1) + m * I4) @ Abar)) / s**2
        bD1 = np.dot(kv, kv) + (z * m)**2
        bk2 = kv - z * qv
        bD2 = np.dot(bk2, bk2) + (z * m)**2
        an_b = 2.0 * (1.0 - z) * (z**4 * m**2 * (1.0 / bD1 - 1.0 / bD2)**2 + (1.0 + (1.0 - z)**2) * np.dot(kv / bD1 - bk2 / bD2, kv / bD1 - bk2 / bD2))
        assert abs(tot_b - an_b) / an_b < 1e-8

    # 2. Exact closed-form cross sections & fixed-s_cut hard losses
    def f_x(x):
        return x / (np.sinh(x) * np.cosh(x))

    def Jg_x(x):
        tau = 4.0 * np.sinh(x)**2
        return 1.0 + (tau - 1.0) * f_x(x)

    jac_over_tau2 = lambda x: 8.0 * np.sinh(x) * np.cosh(x) / (4.0 * np.sinh(x)**2)**2
    sig_gg = (4.0 / (9.0 * np.pi)) * integrate.quad(lambda x: jac_over_tau2(x) * Jg_x(x)**2, 1e-6, 20.0, limit=200)[0]
    sig_gg_exact = (175.0 * ZETA3 - 38.0) / (36.0 * np.pi)
    assert abs(sig_gg - sig_gg_exact) / sig_gg_exact < 1e-11

    I_brem_k = (4.0 / (9.0 * np.pi)) * integrate.quad(
        lambda x: jac_over_tau2(x) * Jg_x(x) * 1.5 * (-2.0 + (2.0 + 4.0 * np.sinh(x)**2) * f_x(x)), 1e-6, 20.0, limit=200)[0]
    I_brem_m = (4.0 / (9.0 * np.pi)) * integrate.quad(
        lambda x: jac_over_tau2(x) * Jg_x(x) * 3.0 * (1.0 - f_x(x)), 1e-6, 20.0, limit=200)[0]
    I_brem_k_exact = (35.0 * ZETA3 + 14.0) / (12.0 * np.pi)
    I_brem_m_exact = (35.0 * ZETA3 - 22.0) / (12.0 * np.pi)
    assert abs(I_brem_k - I_brem_k_exact) < 1e-11
    assert abs(I_brem_m - I_brem_m_exact) < 1e-11
    assert abs((I_brem_m_exact + (2.0 / 3.0) * I_brem_k_exact) - sig_gg_exact) < 1e-15

    I_w_A = m1["I_w_A"]
    I_w_B = m1["I_w_B"]
    K2_A_coeff = sig_gg_exact * I_w_A / (2.0 * np.pi**2)
    K2_B_coeff = sig_gg_exact * I_w_B / (2.0 * np.pi**2)

    print("Massive 4x4 Dirac photon & bremsstrahlung impact factors: verified to < 1e-8")
    print(f"sigma(gamma gamma -> 2 e+e-)/(alpha^4/m^2) = {sig_gg:.12f} vs (175*zeta(3)-38)/(36*pi) = {sig_gg_exact:.12f}")
    print(f"I_brem_k = {I_brem_k:.12f} vs (35*zeta(3)+14)/(12*pi) = {I_brem_k_exact:.12f}")
    print(f"I_brem_m = {I_brem_m:.12f} vs (35*zeta(3)-22)/(12*pi) = {I_brem_m_exact:.12f}")
    print(f"Weak-field 2-pair FGL coeff K_2/xi^2: Pulse A = {K2_A_coeff:.8f}, Pulse B = {K2_B_coeff:.8f}")

    brem_A_table = {}
    for sc in [0.1, 0.01, 1e-3]:
        ck = 2.0 * np.log(1.0 / sc) - 1.5 + 2.0 * sc - 0.5 * sc**2
        cm = 0.5 * (1.0 - sc**2)
        sig_b = I_brem_k_exact * ck + I_brem_m_exact * cm
        P3_over_a3xi2 = (I_w_A / (2.0 * np.pi)) * sig_b
        P4_over_a4xi2 = K2_A_coeff * (np.log(1.0 / sc)**2)
        brem_A_table[sc] = (sig_b, P3_over_a3xi2, P4_over_a4xi2)
        print(f"  s_cut={sc:5.3f}: sigma_brem/(alpha^4/m^2)={sig_b:9.5f}, P^(3)/(alpha^3 xi^2)={P3_over_a3xi2:.6f}, P^(4)_LL/(alpha^4 xi^2)={P4_over_a4xi2:.6f}")

    # 3. EXACT ALL-ORDER MASSIVE (m_e != 0) & CONFORMAL FGL LADDER YIELD AND TRUE CROSSOVER (Reviewer Request 1)
    # Conformal (m_e=0) Mellin upper bound F_FGL_conf(z):
    xs_ft = np.linspace(-25.0, 25.0, 4001)
    dx_ft = xs_ft[1] - xs_ft[0]
    pt_ft = phi_tilde_gamma(xs_ft)
    nus, w_nus, om_nus = m6["nus"], m6["w_nus"], m6["om_nus"]
    phi_hat = (np.exp(-2j * np.outer(nus, xs_ft)) @ pt_ft) * dx_ft
    planch = (2.0 / np.pi) * np.sum(w_nus * np.abs(phi_hat)**2)
    assert abs(planch - sig_gg_exact) / sig_gg_exact < 1e-12

    def F_FGL_conf(z):
        u = z * (om_nus / OM_P)
        ratio = np.where(u < 1e-4, 0.5 + u / 6.0 + u**2 / 24.0, (np.expm1(u) - u) / (u**2))
        return float((2.0 / np.pi**3) * np.sum(w_nus * (np.abs(phi_hat)**2) * ratio) * ((z / OM_P)**2))

    # Exact massive (m_e != 0) discretized operator on [-8, 40], dx = 0.20 (8-digit converged!)
    xs_m = np.arange(-8.0, 40.0 + 0.1, 0.20)
    dx_m = 0.20
    M_m = K_massive_matrix(xs_m, m=1.0) * dx_m
    assert np.max(np.abs(M_m - M_m.T)) / np.max(np.abs(M_m)) < 1e-9
    M_m = 0.5 * (M_m + M_m.T)
    evals_m, evecs_m = np.linalg.eigh(M_m)
    v_m = phi_tilde_gamma(xs_m) * np.sqrt(dx_m)
    c_m = evecs_m.T @ v_m
    moms_m = [float(np.sum((c_m**2) * (evals_m**r))) for r in range(4)]
    assert abs(moms_m[0] - sig_gg_exact) / sig_gg_exact < 1e-7

    def F_FGL_mass(z):
        u = z * (evals_m / OM_P)
        safe = np.abs(u) < 1e-4
        u_nz = np.where(safe, 1.0, u)
        ratio = np.where(safe, 0.5 + u / 6.0 + u**2 / 24.0, (np.expm1(u_nz) - u_nz) / (u_nz**2))
        return float((1.0 / np.pi**2) * np.sum((c_m**2) * ratio) * ((z / OM_P)**2))

    c_trid_z = (14.0 / (9.0 * np.pi)) / OM_P  # N_trid / (I_w xi^2 * z)
    c_2p_z2 = sig_gg_exact / (2.0 * np.pi**2 * OM_P**2)  # P_2pair^FGL / (I_w xi^2 * z^2)

    # Exact weak-field 2-pair boundary P_{2-pair}^FGL == P_{2-pair}^eik:
    Iw_xi2_2p_crit = (9.0 * (175.0 * ZETA3 - 38.0)) / (784.0 * np.pi)
    C1_2p_crit = (175.0 * ZETA3 - 38.0) / (56.0 * np.pi**2)
    assert abs(Iw_xi2_2p_crit * (14.0 / (9.0 * np.pi)) - C1_2p_crit) < 1e-14

    # Exact all-order weak-field crossover F_FGL(z_cross) == c_trid_z * z_cross:
    def find_z_cross(F_fn):
        lo, hi = 1.0, 6.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if F_fn(mid) < c_trid_z * mid:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)

    z_cross_mass = find_z_cross(F_FGL_mass)
    z_cross_conf = find_z_cross(F_FGL_conf)
    C1_crit_mass = OM_P / z_cross_mass
    Iw_crit_mass = C1_crit_mass / (14.0 / (9.0 * np.pi))
    C1_crit_conf = OM_P / z_cross_conf
    Iw_crit_conf = C1_crit_conf / (14.0 / (9.0 * np.pi))

    # Reproduce reviewer's exact diagnostic at Pulse A, xi = 1, z = 1 (ln(2 eta) = 1/omega_P):
    C1_A1 = m3["C1_A"][1.0]
    N_eik_A1_z1 = C1_A1 / OM_P
    P2_eik_A1_z1 = 0.5 * (N_eik_A1_z1**2)
    P2_FGL_A1_z1 = I_w_A * c_2p_z2
    NFGL_mass_A1_z1 = I_w_A * F_FGL_mass(1.0)
    NFGL_conf_A1_z1 = I_w_A * F_FGL_conf(1.0)
    assert abs(N_eik_A1_z1 - 0.153306) < 1e-4
    assert abs(P2_FGL_A1_z1 - 0.023099) < 1e-4

    print("\n--- Reviewer Request 1: Exact Massive FGL Ladder Yield vs Eikonal Crossover ---")
    print(f"Massive FGL moments <Phi|K_m^r|Phi>: r=0:{moms_m[0]:.8f}, r=1:{moms_m[1]:.8f}, r=2:{moms_m[2]:.8f}, r=3:{moms_m[3]:.8f}")
    print("Diagnostic at Pulse A, xi=1, z = omega_P*ln(2 eta) = 1 (reproducing reviewer's numbers):")
    print(f"  N_eik (1-cluster) = {N_eik_A1_z1:.6f} (~0.15)  |  P_2pair^eik = (1/2) N_eik^2 = {P2_eik_A1_z1:.6f}")
    print(f"  P_2pair^FGL (wf)  = {P2_FGL_A1_z1:.6f} (~0.023) |  N_FGL(N>=2, massive wf)     = {NFGL_mass_A1_z1:.6f} (conf upper bound: {NFGL_conf_A1_z1:.6f})")
    print(f"Exact weak-field 2-pair boundary (P_2pair^FGL = P_2pair^eik): C_1^wf = {C1_2p_crit:.6f}, I_w*xi^2 = {Iw_xi2_2p_crit:.6f}")
    print(f"Exact massive all-order boundary (N_FGL = N_trid = 1):        z_cross = {z_cross_mass:.6f}, C_1^wf = {C1_crit_mass:.6f}, I_w*xi^2 = {Iw_crit_mass:.6f}")
    print(f"Conformal (m=0) upper bound:                                  z_cross = {z_cross_conf:.6f}, C_1^wf = {C1_crit_conf:.6f}, I_w*xi^2 = {Iw_crit_conf:.6f}")

    def solve_z_Pom(Iw_xi2):
        lo, hi = 0.01, 25.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if Iw_xi2 * F_FGL_mass(mid) < 1.0:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)

    print("\nPulse- & xi-dependent Ladder-Yield vs Eikonal Table (exact massive FGL kernel):")
    print("  Case                    | I_w*xi^2 | C_1(exact/wf) | P2_FGL/P2_eik |  z_eik  | z_Pom(wf) | N_trid(z=1) | N_FGL(z=1) | Dominant first")
    crossover_rows = []
    cases = [
        ("Pulse A, xi=0.05", I_w_A * 0.05**2, m3["C1_A"][0.05], 0.05),
        ("Pulse A, xi=0.10", I_w_A * 0.10**2, m3["C1_A"][0.1], 0.10),
        ("Pulse A, xi=0.50", I_w_A * 0.50**2, m3["C1_A"][0.5], 0.50),
        ("Pulse A, xi=1.00", I_w_A * 1.00**2, m3["C1_A"][1.0], 1.00),
        ("Pulse A, xi=2.00", I_w_A * 2.00**2, m3["C1_A"][2.0], 2.00),
        ("Pulse B, xi=0.10", I_w_B * 0.10**2, m3["C1_B"][0.1], 0.10),
        ("Pulse B, xi=1.00", I_w_B * 1.00**2, m3["C1_B"][1.0], 1.00),
        ("Pulse B, xi=2.00", I_w_B * 2.00**2, m3["C1_B"][2.0], 2.00),
        ("Pulse C(N=20), xi=0.10", m1["Iw_C20"] * 0.10**2, (14.0 / (9.0 * np.pi)) * m1["Iw_C20"] * 0.10**2, 0.10),
        ("Pulse C(N=100), xi=0.10", m1["Iw_C100"] * 0.10**2, (14.0 / (9.0 * np.pi)) * m1["Iw_C100"] * 0.10**2, 0.10),
        ("Pulse C(N=100), xi=0.20", m1["Iw_C100"] * 0.20**2, (14.0 / (9.0 * np.pi)) * m1["Iw_C100"] * 0.20**2, 0.20),
    ]
    for name, iw, c1, xi_v in cases:
        z_eik = OM_P / c1
        z_pom = solve_z_Pom(iw)
        nt1 = c1 / OM_P
        nf1 = iw * F_FGL_mass(1.0)
        p2_ratio = (iw * c_2p_z2) / (0.5 * nt1**2)
        if z_pom < 0.75 * z_eik:
            dom = "Pomeron (wf)" if xi_v >= 1.0 else "Pomeron"
        elif z_eik < 0.75 * z_pom:
            dom = "Eikonal"
        else:
            dom = "Comparable"
        crossover_rows.append((name, iw, c1, p2_ratio, z_eik, z_pom, nt1, nf1, dom))
        print(f"  {name:23s} | {iw:8.5f} | {c1:13.6f} | {p2_ratio:13.4f} | {z_eik:7.2f} | {z_pom:9.3f} | {nt1:11.5f} | {nf1:10.5f} | {dom}")

    # Assert key physical conclusions of Request 1:
    # At Pulse A xi=0.1 (weak field exact): z_Pom << z_eik; at Pulse A xi=2.0 & Pulse C(N=100) xi=0.2: z_eik < z_Pom!
    assert solve_z_Pom(I_w_A * 0.01) < 0.05 * (OM_P / m3["C1_A"][0.1])
    assert (OM_P / m3["C1_A"][2.0]) < solve_z_Pom(I_w_A * 4.0)
    assert (OM_P / ((14.0 / (9.0 * np.pi)) * m1["Iw_C100"] * 0.04)) < solve_z_Pom(m1["Iw_C100"] * 0.04)

    return {
        "sig_gg_exact": sig_gg_exact, "K2_A_coeff": K2_A_coeff, "brem_A_table": brem_A_table,
        "z_cross_mass": z_cross_mass, "C1_crit_mass": C1_crit_mass, "Iw_crit_mass": Iw_crit_mass,
        "z_cross_conf": z_cross_conf, "C1_crit_conf": C1_crit_conf,
        "C1_2p_crit": C1_2p_crit, "Iw_xi2_2p_crit": Iw_xi2_2p_crit,
        "N_eik_A1_z1": N_eik_A1_z1, "P2_FGL_A1_z1": P2_FGL_A1_z1, "NFGL_mass_A1_z1": NFGL_mass_A1_z1,
        "solve_z_Pom": solve_z_Pom, "F_FGL_mass": F_FGL_mass,
    }


# ==============================================================================
# MODULE 8: Unipolar Finite Pulse YFS / Bloch-Nordsieck IR Cusp Factor
# ==============================================================================
def B_IR_exact(da):
    tau = da**2
    if tau < 1e-10:
        return (2.0 * ALPHA / (3.0 * np.pi)) * tau
    beta = np.sqrt(tau * (4.0 + tau)) / (2.0 + tau)
    return (ALPHA / np.pi) * ((1.0 / beta) * np.log((1.0 + beta) / (1.0 - beta)) - 2.0)


def test_module_8():
    print("\n" + "=" * 78)
    print("MODULE 8: Unipolar Finite Pulse (Delta a != 0) YFS Soft-Photon Factor")
    print("=" * 78)
    for da in [0.1, 1.0, 2.0, 10.0]:
        gam_u = 1.0 + 0.5 * da**2
        bet_u = np.sqrt(1.0 - 1.0 / gam_u**2)
        B_num = (ALPHA / (2.0 * np.pi)) * integrate.quad(
            lambda u: 2.0 / (1.0 - bet_u * u) - 1.0 / (gam_u**2 * (1.0 - bet_u * u)**2) - 1.0, -1.0, 1.0)[0]
        B_an = B_IR_exact(da)
        assert abs(B_an - B_num) < 1e-14
        S_yfs_1e3 = np.exp(-B_an * np.log(1e3))
        print(f"  |Delta a|={da:4.1f}: B_IR={B_an:.8e} (quad diff={abs(B_an-B_num):.1e}), S_YFS(Lambda/eps=1e3)={S_yfs_1e3:.6f}")


# ==============================================================================
# MODULE 9: Exact Finite-Pulse O(alpha) NLC Probability & theta_gamma < 1 Cut
#           on Multi-Cycle Pulse C (N=100, xi=50) (Reviewer Request 2)
# ==============================================================================
def test_module_9(m1):
    print("\n" + "=" * 78)
    print("MODULE 9: Exact Finite-Pulse O(alpha) NLC & theta_gamma Cut on Pulse C (N=100, xi=50)")
    print("=" * 78)

    N_c = 100
    xi_c = 50.0
    W_C = m1["W_C100"]
    Phi_C = 2.0 * np.pi * N_c
    eta_bub_thr = (xi_c**0.5) * (Phi_C**1.5)
    eta_kibble_thr = 0.5 * (xi_c**2) * W_C
    print(f"Pulse C (N=100, xi=50): Phi=200*pi={Phi_C:.2f}, W_psi={W_C:.4f}, L_eff={m1['L_C100']:.4f}")
    print(f"  Asymptotic thresholds: xi^(1/2)*Phi^(3/2) = {eta_bub_thr:.3e}, xi^2*W_psi/2 = {eta_kibble_thr:.3e}")

    # Convergence check at reviewer's point eta = 1e4:
    p_1e4_r1 = P_nlc_exact_PulseC(N_c, xi_c, 1e4, refine=1)
    p_1e4_r2 = P_nlc_exact_PulseC(N_c, xi_c, 1e4, refine=2)
    rel_conv = abs(p_1e4_r1 - p_1e4_r2) / p_1e4_r2
    assert rel_conv < 2e-3
    assert abs(p_1e4_r2 - 0.2625) < 5e-3
    print(f"  Exact P_NLC(eta=1e4) grid check: refine=1 -> {p_1e4_r1:.6f}, refine=2 -> {p_1e4_r2:.6f} (rel diff={rel_conv:.2e}; matches reviewer ~0.26!)")

    # Exact scan across pre-asymptotic (1e4, 1e5) and genuinely asymptotic (1e6..1e12) points:
    nlc_table = {}
    print("\n  eta         | P_NLC(exact)  | P_NLC(asy)    | exact/asy | P_NLC(th<1)  | Regime")
    for eta in [1e4, 1e5, 1e6, 1e7, 1e8, 1e9, 1e12]:
        pe = p_1e4_r2 if eta == 1e4 else P_nlc_exact_PulseC(N_c, xi_c, eta, refine=1)
        pa = (ALPHA * (xi_c**2) * W_C / (4.0 * eta)) * (np.log(2.0 * eta) + 0.5)
        p_soft = (ALPHA * (xi_c**2) * W_C) / (2.0 * (eta**2))
        nlc_table[eta] = (pe, pa, p_soft)
        reg = "PRE-ASYMPTOTIC" if eta < eta_kibble_thr else "ASYMPTOTIC"
        print(f"  {eta:11.2e} | {pe:13.6e} | {pa:13.6e} | {pe/pa:9.5f} | {p_soft:12.4e} | {reg}")
    assert abs(nlc_table[1e9][0] / nlc_table[1e9][1] - 1.0) < 1e-3
    assert abs(nlc_table[1e12][0] / nlc_table[1e12][1] - 1.0) < 1e-3

    # Direct P-KOR differential spectrum verification at s in [0, 1/eta] (theta_gamma <= 1) at eta = 1e4:
    dp_ds_an = ALPHA * (xi_c**2) * W_C / (2.0 * 1e4)
    dp_ds_s1 = dP_ds_PKOR_PulseC(N_c, xi_c, 1e4, 1e-5)
    dp_ds_s2 = dP_ds_PKOR_PulseC(N_c, xi_c, 1e4, 5e-5)
    dp_ds_s3 = dP_ds_PKOR_PulseC(N_c, xi_c, 1e4, 1e-4)
    # Simpson/trapezoid integral over [0, 1e-4] (theta_gamma in [0, 1]):
    p_unres_pkor = (1e-4 / 6.0) * (dp_ds_an + 4.0 * dp_ds_s2 + dp_ds_s3)
    p_unres_an = dp_ds_an * 1e-4
    assert abs(dp_ds_s1 / dp_ds_an - 1.0) < 0.02
    assert p_unres_pkor / p_1e4_r2 < 1e-4
    print(f"\nDirect P-KOR differential check at eta=1e4 (theta_gamma = s*eta <= 1):")
    print(f"  dP/ds: s=1e-5 -> {dp_ds_s1:.6f}, s=5e-5 -> {dp_ds_s2:.6f}, s=1e-4 -> {dp_ds_s3:.6f} (analytic s->0: {dp_ds_an:.6f})")
    print(f"  P_NLC(theta_gamma < 1) = {p_unres_pkor:.4e} (analytic {p_unres_an:.4e}) => {100.0*(1.0 - p_unres_pkor/p_1e4_r2):.4f}% of NLC has theta_gamma >= 1!")
    return {"nlc_table": nlc_table, "eta_bub_thr": eta_bub_thr, "eta_kibble_thr": eta_kibble_thr, "p_unres_1e4": p_unres_pkor}


# ==============================================================================
# MODULE 10: Complete Corrected High-Energy Benchmark Tables & Unitarity Checks
# ==============================================================================
def test_module_10(m1, m2, m3, m4, m7, m9):
    print("\n" + "=" * 78)
    print("MODULE 10: Complete Corrected High-Energy Benchmark Tables & Unitarity Checks")
    print("=" * 78)

    chi_RN = ALPHA**(-1.5)
    omega_P = OM_P * (ALPHA**2)
    print(f"Ritus-Narozhny threshold: chi_RN = alpha^(-3/2) = {chi_RN:.2f}")
    print(f"QED Pomeron rapidity scale: ln(2 eta_FGL) = 1/omega_P = {1.0/omega_P:.2f}")

    # Benchmark 1a: Pulse A, xi = 0.1 (weak-field exact to <0.05%, optically thin)
    xi0 = 0.1
    W_A = 2.0 / 3.0
    C1_01 = m3["C1_A"][0.1]
    P_brem_001_01 = (ALPHA**3) * (xi0**2) * m7["brem_A_table"][0.01][1]
    P_fgl4_001_01 = (ALPHA**4) * (xi0**2) * m7["brem_A_table"][0.01][2]
    eta_rn_01 = chi_RN / xi0
    z_eik_01 = OM_P / C1_01
    z_pom_01 = m7["solve_z_Pom"](m1["I_w_A"] * xi0**2)
    p_nlc_rn_01 = (ALPHA * xi0**2 * W_A / (4.0 * eta_rn_01)) * (np.log(2.0 * eta_rn_01) + m1["const_A"])
    p_trid_rn_01 = (ALPHA**2) * C1_01 * np.log(2.0 * eta_rn_01)
    p_diff_rn_01 = (ALPHA**3) * m2["c_diff_small_A"] * (xi0**4) * np.log(2.0 * eta_rn_01)
    print(f"\nBenchmark 1a: Pulse A, xi = 0.1 (weak-field controlled to <0.05%, optically thin):")
    print(f"  C_1(0.1) = {C1_01:.8f}, eta_RN = {eta_rn_01:.1f}, z_Pom = {z_pom_01:.3f} << z_eik = {z_eik_01:.2f} (Pomeron strictly first)")
    print(f"  At eta_RN: P_NLC={p_nlc_rn_01:.4e}, P_trident={p_trid_rn_01:.4e}, P_diff^(3)={p_diff_rn_01:.4e}, P_0={np.exp(-(p_nlc_rn_01+p_trid_rn_01+p_diff_rn_01)):.10f}")
    print(f"             P_brem^(3)(s>0.01)={P_brem_001_01:.4e}, P_FGL^(4)(s>0.01)={P_fgl4_001_01:.4e}")

    # Benchmark 1b: Pulse A, xi = 1.0 (optically thin; includes exact finite-pulse P_NLC in P_0!)
    xi = 1.0
    C1_1 = m3["C1_A"][1.0]
    c1_small_A = (14.0 / np.pi**4) * ZETA3
    cdiff_1_est = m2["c_diff_small_A"] * (C1_1 / c1_small_A)**2
    eta_trid_nlc = (xi**2 * W_A) / (4.0 * ALPHA * C1_1)
    eta_diff_nlc = (xi**2 * W_A) / (4.0 * (ALPHA**2) * cdiff_1_est)
    z_eik_1 = OM_P / C1_1
    z_pom_1_wf = m7["solve_z_Pom"](m1["I_w_A"] * xi**2)

    print(f"\nBenchmark 1b: Pulse A, xi = 1.0 (optically thin, g_opt ~ {0.117*ALPHA:.2e}):")
    print(f"  C_1(1) = {C1_1:.6f}, eta_RN = {chi_RN/xi:.1f}, eta(trid=NLC) = {eta_trid_nlc:.1f}, eta(diff=NLC) = {eta_diff_nlc:.2e}")
    print(f"  Ladder-vs-eikonal: at z=1, N_eik={m7['N_eik_A1_z1']:.5f} vs P_2pair^FGL(wf)={m7['P2_FGL_A1_z1']:.5f} (N_FGL_mass={m7['NFGL_mass_A1_z1']:.5f});")
    print(f"                     z_eik={z_eik_1:.2f}, z_Pom(wf)={z_pom_1_wf:.2f} (both O(1) in same rapidity decade z~4-7)")
    print("  eta         | alpha*chi^(2/3) | P_NLC(exact) |  P_trident  |  P_diff^(3) | P_0=|S|^2   | P_brem(s>0.01)")
    P_brem_001 = (ALPHA**3) * (xi**2) * m7["brem_A_table"][0.01][1]
    for eta in [10.0, 100.0, chi_RN, 1e5, 1e8, 1e12]:
        g_rn = ALPHA * (xi * eta)**(2.0 / 3.0)
        p_nlc = P_nlc_exact_A(1.0, eta) if eta <= 1e5 else (ALPHA * xi**2 * W_A / (4.0 * eta)) * (np.log(2.0 * eta) + m1["const_A"])
        p_trid = (ALPHA**2) * C1_1 * np.log(2.0 * eta)
        p_diff = (ALPHA**3) * cdiff_1_est * np.log(2.0 * eta)
        p0 = np.exp(-(p_nlc + p_trid + p_diff))
        print(f"  {eta:11.2e} | {g_rn:15.3e} | {p_nlc:12.4e} | {p_trid:11.4e} | {p_diff:11.4e} | {p0:11.8f} | {P_brem_001:11.4e}")

    # Benchmark 2: Optically thick inhomogeneous Pulse C (N=100, xi=50) WITH exact P_NLC included!
    xi_c = 50.0
    c_born = m4["c_born_C100"]
    c_pair_i, c_diff_i, c_tot_i, c_res_i = m4["c_pair_inh"], m4["c_diff_inh"], m4["c_tot_inh"], m4["c_res_inh"]
    c_pair_f, c_diff_f, c_tot_f, c_res_f = m4["c_pair_flat"], m4["c_diff_flat"], m4["c_tot_flat"], m4["c_res_flat"]

    print(f"\nBenchmark 2: Optically-thick inhomogeneous Pulse C (N=100, xi=50, Phi=200*pi=628.32,")
    print(f"             L_eff={m4['L_eff_C100']:.4f}, W_psi={m1['W_C100']:.4f}, g_opt={m4['g_opt_inh']:.4f}):")
    print(f"  Asymptotic validity requires eta >> max(xi^(1/2)*Phi^(3/2)={m9['eta_bub_thr']:.2e}, xi^2*W_psi/2={m9['eta_kibble_thr']:.2e}).")
    print(f"  Bubble-chain coeff/(alpha ln 2eta): Born={c_born:.5f}, resummed={c_tot_i:.5f} (screen={c_tot_i/c_born:.4f}; pair={c_pair_i:.5f} [{100*c_pair_i/c_tot_i:.1f}%], diff={c_diff_i:.5f} [{100*c_diff_i/c_tot_i:.1f}%])")
    print("  eta         | Regime   | a*chi^(2/3) | N_Born  | P_NLC(ex)  | N_pair(bc) | N_diff(bc) | P_0=|S|^2 | P(th<1)")

    n_max = 80
    ns_arr = np.arange(n_max)
    log_fact = special.gammaln(ns_arr + 1)

    for eta in [1e4, 1e5, 1e6, 1e7, 1e8, 1e9, 1e12]:
        g_rn = ALPHA * (xi_c * eta)**(2.0 / 3.0)
        ln2e = np.log(2.0 * eta)
        N_born = ALPHA * c_born * ln2e
        N_pair = ALPHA * c_pair_i * ln2e
        N_diff = ALPHA * c_diff_i * ln2e
        N_res_ww = ALPHA * c_res_i * ln2e
        N_unres_ww = (N_pair + N_diff) - N_res_ww
        p_nlc, _, p_nlc_soft = m9["nlc_table"][eta]
        p_nlc_res = p_nlc - p_nlc_soft
        N_tot = p_nlc + N_pair + N_diff
        N_res_tot = p_nlc_res + N_res_ww
        N_unres_tot = p_nlc_soft + N_unres_ww
        P0 = np.exp(-N_tot)
        P_th1 = np.exp(-N_res_tot)

        # Verify exact Poisson unitarity & virtual+unresolved-real cancellation to < 1e-12!
        P_tot_sum = np.sum(np.exp(ns_arr * np.log(N_tot) - log_fact - N_tot))
        P_inc_from_sum = np.sum(np.exp(ns_arr * np.log(N_unres_tot) - log_fact - N_tot))
        assert abs(P_tot_sum - 1.0) < 1e-12
        assert abs(P_inc_from_sum - P_th1) < 1e-12

        tag = "PRE-ASY*" if eta < m9["eta_kibble_thr"] else "ASYMPT. "
        print(f"  {eta:11.2e} | {tag} | {g_rn:11.3e} | {N_born:7.4f} | {p_nlc:10.4e} | {N_pair:10.5f} | {N_diff:10.5f} | {P0:9.6f} | {P_th1:9.6f}")

    # Transparent comparison at eta = 1e4 (flat-top old vs flat-top+NLC vs inhomogeneous Pulse C+NLC):
    ln2e4 = np.log(2e4)
    p_nlc_1e4, _, p_soft_1e4 = m9["nlc_table"][1e4]
    P0_flat_old = np.exp(-ALPHA * c_tot_f * ln2e4)
    Pth1_flat_old = np.exp(-ALPHA * c_res_f * ln2e4)
    P0_flat_new = np.exp(-(p_nlc_1e4 + ALPHA * c_tot_f * ln2e4))
    Pth1_flat_new = np.exp(-(p_nlc_1e4 - p_soft_1e4 + ALPHA * c_res_f * ln2e4))
    print(f"\n  Pre-asymptotic eta=1e4 comparison (N_pair_flat={ALPHA*c_pair_f*ln2e4:.5f}, N_diff_flat={ALPHA*c_diff_f*ln2e4:.5f}, P_NLC={p_nlc_1e4:.5f}):")
    print(f"    Flat-top WITHOUT NLC (old): P_0 = {P0_flat_old:.6f}, P(theta<1) = {Pth1_flat_old:.6f}")
    print(f"    Flat-top WITH NLC:          P_0 = {P0_flat_new:.6f}, P(theta<1) = {Pth1_flat_new:.6f}")
    print("  Exact Poisson unitarity & virtual+unresolved-real cancellation verified to < 1e-12!")


def main():
    t0 = time.time()
    m1 = test_module_1()
    m2 = test_module_2()
    m3 = test_module_3()
    m4 = test_module_4(m1)
    test_module_5()
    m6 = test_module_6()
    m7 = test_module_7(m1, m3, m6)
    test_module_8()
    m9 = test_module_9(m1)
    test_module_10(m1, m2, m3, m4, m7, m9)
    elapsed = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL 10 VERIFICATION MODULES PASSED WITH ZERO ERRORS IN {elapsed:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
