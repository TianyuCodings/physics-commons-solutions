#!/usr/bin/env python3
"""
Verification script for PC-002072 (PC-2072) — Revision Round 2:
Origin of normal-state Fermi arcs in underdoped cuprates:
true gap closure versus strong scattering.

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no network, no numba).
Recomputes every theorem, counterexample, Theorem 3 parity-preservation &
off-k_F / energy-dependent background / momentum-resolution confounder check,
synthetic free-1L identifiability comparison, convergence/sensitivity check,
and quantitative experimental dataset evaluation reported in SOLUTION.md,
README.md, and CHANGES.md.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import math
import time
import numpy as np
from scipy.special import wofz, erfcx
from scipy.integrate import quad
from scipy.optimize import brentq, minimize_scalar, minimize

FWHM_TO_SIG = 1.0 / (2.0 * math.sqrt(2.0 * math.log(2.0)))  # 0.42466090014400953
EDGE1090_TO_SIG = 1.0 / 2.5631031310892007                  # 1 / (2 * Phi^{-1}(0.9))
KB_MEV = 0.08617333262                                      # meV / K


# =============================================================================
# Core Spectral Functions & Exact Analytical Formulae
# =============================================================================

def A_1L(w, D, G):
    return (G / (2.0 * np.pi)) * (1.0 / ((w - D) ** 2 + G ** 2) + 1.0 / ((w + D) ** 2 + G ** 2))


def A_1L_eps_vec(w, eps, D, G):
    """Strictly particle-hole symmetric 1L BCS spectral function at arbitrary band energy eps."""
    w = np.asarray(w, dtype=float)
    E = math.sqrt(eps ** 2 + D ** 2)
    u2 = 0.5 * (1.0 + eps / E)
    v2 = 0.5 * (1.0 - eps / E)
    return (G / np.pi) * (u2 / ((w - E) ** 2 + G ** 2) + v2 / ((w + E) ** 2 + G ** 2))


def A_NF(w, D, G0, G1):
    c = D ** 2 + G0 * G1
    u = w ** 2
    return (1.0 / np.pi) * (G0 * c + G1 * u) / ((c - u) ** 2 + (G0 + G1) ** 2 * u)


def A_MRDP(w, D, G, Gs):
    """Consistent two-lifetime Dynes / MRDP spectral function at k=k_F (Herman & Hlubina 2017, 2026)."""
    w = np.asarray(w, dtype=float)
    ws2 = D ** 2 + G ** 2
    z = w ** 2 - ws2
    r = np.sqrt(z ** 2 + 4.0 * w ** 2 * G ** 2)
    O1 = np.sign(w) * np.sqrt(np.maximum(0.5 * (r + z), 0.0))
    O2 = np.sqrt(np.maximum(0.5 * (r - z), 0.0))
    num = G * (w ** 2 + ws2) + Gs * (w * O1 + G * O2)
    den = (O1 ** 2 + O2 ** 2) * (O1 ** 2 + (O2 + Gs) ** 2)
    return num / (np.pi * den)


def A_MRDP_eps(w, eps, D, G, Gs):
    """Full k-dependent MRDP spectral function at band energy eps (Herman et al. 2026, Eq. 1)."""
    ws2 = D ** 2 + G ** 2
    z = w ** 2 - ws2
    r = math.sqrt(z ** 2 + 4.0 * w ** 2 * G ** 2)
    O1 = (1.0 if w > 0 else (-1.0 if w < 0 else 0.0)) * math.sqrt(max(0.5 * (r + z), 0.0))
    O2 = math.sqrt(max(0.5 * (r - z), 0.0))
    Omega = complex(O1, O2)
    z1 = complex(w, G)
    U2 = 0.5 * (z1 + Omega) / Omega
    V2 = 0.5 * (z1 - Omega) / Omega
    G_val = U2 / (Omega + 1j * Gs - eps) + V2 / (Omega + 1j * Gs + eps)
    return -G_val.imag / math.pi


def A_MRDP_eps_vec(w, eps, D, G, Gs):
    """Vectorized full k-dependent MRDP spectral function at band energy eps."""
    w = np.asarray(w, dtype=float)
    ws2 = D ** 2 + G ** 2
    z = w ** 2 - ws2
    r = np.sqrt(z ** 2 + 4.0 * w ** 2 * G ** 2)
    O1 = np.sign(w) * np.sqrt(np.maximum(0.5 * (r + z), 0.0))
    O2 = np.sqrt(np.maximum(0.5 * (r - z), 0.0))
    Omega = O1 + 1j * O2
    z1 = w + 1j * G
    U2 = 0.5 * (z1 + Omega) / Omega
    V2 = 0.5 * (z1 - Omega) / Omega
    G_val = U2 / (Omega + 1j * Gs - eps) + V2 / (Omega + 1j * Gs + eps)
    return -np.imag(G_val) / np.pi


def rho_Dynes(w, D, G):
    w = np.asarray(w, dtype=float)
    ws2 = D ** 2 + G ** 2
    zr = w ** 2 - ws2
    r = np.sqrt(zr ** 2 + 4.0 * w ** 2 * G ** 2)
    O1 = np.sign(w) * np.sqrt(np.maximum(0.5 * (r + zr), 0.0))
    O2 = np.sqrt(np.maximum(0.5 * (r - zr), 0.0))
    return np.real((w + 1j * G) / (O1 + 1j * O2))


def w_dd(z):
    """Exact second derivative of Faddeeva function w(z) = exp(-z^2) erfc(-i z)."""
    return (4.0 * z ** 2 - 2.0) * wofz(z) - 4.0j * z / math.sqrt(math.pi)


def S_1L(w, D, G, sig):
    if sig == 0.0:
        return A_1L(w, D, G)
    zp = (w + D + 1j * G) / (math.sqrt(2.0) * sig)
    zm = (w - D + 1j * G) / (math.sqrt(2.0) * sig)
    return np.real(wofz(zp) + wofz(zm)) / (2.0 * math.sqrt(2.0 * math.pi) * sig)


def S_1L_curv0(D, G, sig):
    if sig == 0.0:
        return (2.0 * G / math.pi) * (3.0 * D ** 2 - G ** 2) / (D ** 2 + G ** 2) ** 3
    z = (D + 1j * G) / (math.sqrt(2.0) * sig)
    return float(np.real(w_dd(z))) / (2.0 * math.sqrt(2.0 * math.pi) * sig ** 3)


def S_NF(w, D, G0, G1, sig):
    if sig == 0.0:
        return A_NF(w, D, G0, G1)
    Gbar = 0.5 * (G0 + G1)
    dG = 0.5 * (G0 - G1)
    disc = D ** 2 - dG ** 2
    if abs(disc) < 1e-12 * (D ** 2 + dG ** 2 + 1e-30):
        disc = 1e-12 * (D ** 2 + dG ** 2 + 1e-30)
    Dt = np.sqrt(complex(disc))
    zm = (w - Dt + 1j * Gbar) / (math.sqrt(2.0) * sig)
    zp = (w + Dt + 1j * Gbar) / (math.sqrt(2.0) * sig)
    c1 = 1.0 + 1j * dG / Dt
    c2 = 1.0 - 1j * dG / Dt
    return np.real(c1 * wofz(zm) + c2 * wofz(zp)) / (2.0 * math.sqrt(2.0 * math.pi) * sig)


def S_NF_curv0(D, G0, G1, sig):
    if sig == 0.0:
        return (2.0 / math.pi) * (D ** 2 * (2.0 * G0 + G1) - G0 ** 3) / (D ** 2 + G0 * G1) ** 3
    Gbar = 0.5 * (G0 + G1)
    dG = 0.5 * (G0 - G1)
    disc = D ** 2 - dG ** 2
    if abs(disc) < 1e-11 * (D ** 2 + dG ** 2 + 1e-30):
        return 0.5 * (S_NF_curv0(D * (1.0 + 1e-5), G0, G1, sig) + S_NF_curv0(D * (1.0 - 1e-5), G0, G1, sig))
    Dt = np.sqrt(complex(disc))
    zm = (-Dt + 1j * Gbar) / (math.sqrt(2.0) * sig)
    zp = (Dt + 1j * Gbar) / (math.sqrt(2.0) * sig)
    c1 = 1.0 + 1j * dG / Dt
    c2 = 1.0 - 1j * dG / Dt
    return float(np.real(c1 * w_dd(zm) + c2 * w_dd(zp))) / (4.0 * math.sqrt(2.0 * math.pi) * sig ** 3)


def S_MRDP(w0, D, G, Gs, sig, nsig=12.0):
    if sig == 0.0:
        return float(A_MRDP(w0, D, G, Gs))
    pts = [p for p in (-D, 0.0, D) if abs(p - w0) < nsig * sig]
    inv_norm = 1.0 / (math.sqrt(2.0 * math.pi) * sig)
    val, _ = quad(
        lambda u: float(A_MRDP(u, D, G, Gs)) * math.exp(-0.5 * ((w0 - u) / sig) ** 2) * inv_norm,
        w0 - nsig * sig, w0 + nsig * sig,
        points=pts, epsabs=1e-12, epsrel=1e-10, limit=200
    )
    return val


def S_MRDP_vec(w_arr, D, G, Gs, sig, nsig=10.0):
    """Vectorized evaluation of resolution-convolved MRDP on a symmetric grid."""
    out = np.empty(len(w_arr), dtype=float)
    for i, w0 in enumerate(w_arr):
        out[i] = S_MRDP(float(w0), D, G, Gs, sig, nsig=nsig)
    return out


def S_MRDP_curv0(D, G, Gs, sig, nsig=12.0):
    if sig == 0.0:
        a = math.sqrt(D ** 2 + G ** 2)
        b = a + Gs
        return (2.0 * G / (math.pi * a * b)) * (
            1.5 * D ** 2 / a ** 4 + 1.5 * D ** 2 / (a ** 3 * b) - G ** 2 / (a ** 2 * b ** 2)
        )
    pts = [D] if 0.0 < D < nsig * sig else []
    inv_norm = 2.0 / (math.sqrt(2.0 * math.pi) * sig ** 3)
    val, _ = quad(
        lambda u: float(A_MRDP(u, D, G, Gs)) * ((u / sig) ** 2 - 1.0) * math.exp(-0.5 * (u / sig) ** 2) * inv_norm,
        0.0, nsig * sig,
        points=pts, epsabs=1e-12, epsrel=1e-10, limit=200
    )
    return val


def Dc_1L(G, sig):
    if sig == 0.0:
        return G / math.sqrt(3.0)
    if G == 0.0:
        return sig
    hi = max(G, sig) * 2.0
    while S_1L_curv0(hi, G, sig) <= 0.0:
        hi *= 2.0
    return brentq(lambda d: S_1L_curv0(d, G, sig), 1e-12, hi, xtol=1e-12)


def Dc_NF(G0, G1, sig):
    if sig == 0.0:
        return G0 ** 1.5 / math.sqrt(2.0 * G0 + G1)
    hi = max(G0, G1, sig) * 2.0
    while S_NF_curv0(hi, G0, G1, sig) <= 0.0:
        hi *= 2.0
    return brentq(lambda d: S_NF_curv0(d, G0, G1, sig), 1e-12, hi, xtol=1e-12)


def Dc_MRDP(G, Gs, sig, nsig=12.0):
    if Gs == 0.0:
        return Dc_1L(G, sig)
    hi = max(G, sig, 1.0) * 2.0
    while S_MRDP_curv0(hi, G, Gs, sig, nsig=nsig) <= 0.0:
        hi *= 2.0
    return brentq(lambda d: S_MRDP_curv0(d, G, Gs, sig, nsig=nsig), 1e-12, hi, xtol=1e-11)


def I2_closed(G, sig):
    """Exact closed-form asymptotic coefficient I_2(G, sig) for large-Gamma_s MRDP."""
    if sig == 0.0:
        return 3.0 / G ** 4
    if G == 0.0:
        return 1.0 / sig ** 4
    y = G / (math.sqrt(2.0) * sig)
    return ((1.0 + y ** 2) - 0.5 * math.sqrt(math.pi) * y * (3.0 + 2.0 * y ** 2) * float(erfcx(y))) / sig ** 4


def dip_depth_MRDP(D, G, Gs, sig, b_bg=0.0):
    """Return (dip_depth_L, w_peak) for S_MRDP with optional background fraction b_bg = B/(S_max+B)."""
    if S_MRDP_curv0(D, G, Gs, sig) <= 0.0:
        return 0.0, 0.0
    s0 = S_MRDP(0.0, D, G, Gs, sig)
    w_hi = max(2.5 * D, 2.5 * G, 3.0 * sig, 5.0) + 10.0
    grid = np.linspace(0.0, w_hi, 24)
    vals = [S_MRDP(w, D, G, Gs, sig) for w in grid]
    idx = int(np.argmax(vals))
    if idx == 0:
        return 0.0, 0.0
    lo = grid[max(0, idx - 1)]
    hi = grid[min(len(grid) - 1, idx + 1)]
    res = minimize_scalar(lambda w: -S_MRDP(w, D, G, Gs, sig), bounds=(lo, hi), method="bounded", options={"xatol": 1e-5})
    smax = -res.fun
    L_raw = max(0.0, 1.0 - s0 / smax)
    return L_raw * (1.0 - b_bg), float(res.x)


def D_vis_MRDP(G, Gs, sig, eps_dip, b_bg=0.0):
    """Minimum Delta achieving dip depth L >= eps_dip (with background fraction b_bg)."""
    dc = Dc_MRDP(G, Gs, sig)
    if eps_dip <= 0.0:
        return dc
    hi = max(dc * 1.5, G, sig, 1.0)
    while dip_depth_MRDP(hi, G, Gs, sig, b_bg=b_bg)[0] < eps_dip:
        hi *= 1.8
    return brentq(lambda d: dip_depth_MRDP(d, G, Gs, sig, b_bg=b_bg)[0] - eps_dip, dc, hi, xtol=1e-4)


def deltaD_sub(D, G, sig):
    """Exact Gaussian-subordination representation of TDoS depletion delta_D = 1 - D_MDC(E_F)."""
    if D == 0.0:
        return 0.0
    if sig == 0.0:
        return 1.0 - G / math.sqrt(D ** 2 + G ** 2)
    if G == 0.0:
        return 1.0 - math.exp(-D ** 2 / (2.0 * sig ** 2))
    c = 2.0 / math.sqrt(math.pi)
    val, _ = quad(
        lambda x: c * math.exp(-x ** 2) * (1.0 - math.exp(-D ** 2 / (2.0 * sig ** 2 + G ** 2 / x ** 2))),
        0.0, np.inf, epsabs=1e-13, epsrel=1e-11, limit=200
    )
    return val


def tdos_curv0_sub(D, G, sig):
    """Exact Gaussian-subordination representation of [rho_Dynes * R_sig]''(0)."""
    if D == 0.0:
        return 0.0
    if sig == 0.0:
        return 3.0 * G * D ** 2 / (D ** 2 + G ** 2) ** 2.5
    if G == 0.0:
        return (D ** 2 / sig ** 4) * math.exp(-D ** 2 / (2.0 * sig ** 2))
    c = 2.0 * D ** 2 / math.sqrt(math.pi)
    def integrand(x):
        v = sig ** 2 + G ** 2 / (2.0 * x ** 2)
        return c * (math.exp(-x ** 2) / v ** 2) * math.exp(-D ** 2 / (2.0 * v))
    val, _ = quad(integrand, 0.0, np.inf, epsabs=1e-14, epsrel=1e-11, limit=200)
    return val


def f_FD(u, T):
    x = max(-500.0, min(500.0, u / (KB_MEV * T)))
    return 1.0 / (1.0 + math.exp(x))


def f_FD_vec(u, T):
    x = np.clip(np.asarray(u, dtype=float) / (KB_MEV * T), -500.0, 500.0)
    return 1.0 / (1.0 + np.exp(x))


def conv_FD_A(w0, A_func, T, sig, pts=None, nsig=12.0):
    pts_loc = [p for p in (pts or (0.0,)) if abs(p - w0) < nsig * sig]
    inv_norm = 1.0 / (math.sqrt(2.0 * math.pi) * sig)
    val, _ = quad(
        lambda u: f_FD(u, T) * float(A_func(u)) * math.exp(-0.5 * ((w0 - u) / sig) ** 2) * inv_norm,
        w0 - nsig * sig, w0 + nsig * sig,
        points=pts_loc, epsabs=1e-12, epsrel=1e-10, limit=200
    )
    return val


def conv_FD(w0, T, sig, nsig=12.0):
    pts_loc = [0.0] if abs(w0) < nsig * sig else []
    inv_norm = 1.0 / (math.sqrt(2.0 * math.pi) * sig)
    val, _ = quad(
        lambda u: f_FD(u, T) * math.exp(-0.5 * ((w0 - u) / sig) ** 2) * inv_norm,
        w0 - nsig * sig, w0 + nsig * sig,
        points=pts_loc, epsabs=1e-12, epsrel=1e-10, limit=200
    )
    return val


# Fast, high-precision vectorized Gauss-Hermite convolution for smooth spectral functions
_GH_X, _GH_W = np.polynomial.hermite.hermgauss(100)
_GH_U = math.sqrt(2.0) * _GH_X
_GH_WT = _GH_W / math.sqrt(math.pi)


def conv_FD_A_gh(w_arr, A_vec_func, T, sig):
    """Evaluate [(f_T * A) * R_sig](w) and (f_T * R_sig)(w) via 100-pt Gauss-Hermite quadrature."""
    w_arr = np.asarray(w_arr, dtype=float)
    u = w_arr[:, None] - sig * _GH_U[None, :]
    f_vals = f_FD_vec(u, T)
    A_vals = A_vec_func(u)
    num = (f_vals * A_vals) @ _GH_WT
    den = f_vals @ _GH_WT
    return num, den


def g_conv_gh(w_arr, A_vec_func, T, sig):
    num, den = conv_FD_A_gh(w_arr, A_vec_func, T, sig)
    return num / den


def analyze_gconv_fast(A_vec_func, T, sig, w_scan=(-60.0, 60.0)):
    """Find occupied peak (w-, h-), unoccupied peak (w+, h+) if present, dip min, and ratio at +|w-|."""
    w_grid = np.linspace(w_scan[0], w_scan[1], 601)
    g_vals = g_conv_gh(w_grid, A_vec_func, T, sig)

    neg_mask = w_grid < 0.0
    w_neg, g_neg = w_grid[neg_mask], g_vals[neg_mask]
    wm0 = float(w_neg[int(np.argmax(g_neg))])
    res_m = minimize_scalar(
        lambda w: -float(g_conv_gh(np.array([w]), A_vec_func, T, sig)[0]),
        bounds=(max(w_scan[0], wm0 - 1.0), min(-0.05, wm0 + 1.0)),
        method="bounded", options={"xatol": 1e-6}
    )
    wm, hm = float(res_m.x), float(-res_m.fun)

    pos_mask = w_grid > 0.0
    w_pos, g_pos = w_grid[pos_mask], g_vals[pos_mask]
    loc_max = [i for i in range(1, len(g_pos) - 1) if g_pos[i] > g_pos[i - 1] and g_pos[i] > g_pos[i + 1]]
    if loc_max:
        wp0 = float(w_pos[max(loc_max, key=lambda idx: g_pos[idx])])
        res_p = minimize_scalar(
            lambda w: -float(g_conv_gh(np.array([w]), A_vec_func, T, sig)[0]),
            bounds=(max(0.05, wp0 - 1.0), min(w_scan[1], wp0 + 1.0)),
            method="bounded", options={"xatol": 1e-6}
        )
        wp, hp = float(res_p.x), float(-res_p.fun)
        res_d = minimize_scalar(
            lambda w: float(g_conv_gh(np.array([w]), A_vec_func, T, sig)[0]),
            bounds=(wm, wp), method="bounded", options={"xatol": 1e-6}
        )
        wd, hd = float(res_d.x), float(res_d.fun)
        has_unocc_peak = (hp > hd * (1.0 + 1e-7))
    else:
        wp, hp, wd, hd = None, None, None, None
        has_unocc_peak = False

    g_at_plus_wm = float(g_conv_gh(np.array([-wm]), A_vec_func, T, sig)[0])
    return wm, hm, wp, hp, wd, hd, has_unocc_peak, g_at_plus_wm / hm


def eta_1L_voigt(D, G, sig_fixed, free_sig=False, unit_area=False, N=20001):
    """Exact relative L2 residual eta_EDC via Parseval theorem."""
    tmax = 25.0 / max(G, sig_fixed, 1e-3)
    t = np.linspace(0.0, tmax, N)
    dt = t[1] - t[0]
    wt = np.full(N, dt)
    wt[0] *= 0.5
    wt[-1] *= 0.5
    S_hat = np.cos(D * t) * np.exp(-G * t - 0.5 * sig_fixed ** 2 * t ** 2)
    norm2 = float(np.sum(wt * S_hat ** 2))

    def obj(params):
        if free_sig:
            Ge, se = params
            if Ge < 0.0 or se < 0.0:
                return 1e9
        else:
            Ge = params[0]
            se = sig_fixed
            if Ge < 0.0:
                return 1e9
        B_hat = np.exp(-Ge * t - 0.5 * se ** 2 * t ** 2)
        c = 1.0 if unit_area else float(np.sum(wt * S_hat * B_hat) / np.sum(wt * B_hat ** 2))
        return float(np.sum(wt * (S_hat - c * B_hat) ** 2)) / norm2

    if not free_sig:
        res = minimize_scalar(lambda g: obj([g]), bounds=(max(0.0, G * 0.5), G + 3.0 * D + 2.0), method="bounded", options={"xatol": 1e-12})
        return math.sqrt(max(res.fun, 0.0)), (float(res.x), sig_fixed)
    else:
        if G == 0.0:
            res = minimize_scalar(lambda s: obj([0.0, s]), bounds=(sig_fixed, math.sqrt(sig_fixed ** 2 + 2.0 * D ** 2) + 1.0), method="bounded", options={"xatol": 1e-13})
            return math.sqrt(max(res.fun, 0.0)), (0.0, float(res.x))
        x0 = [G, math.sqrt(sig_fixed ** 2 + D ** 2)]
        res = minimize(obj, x0, method="Nelder-Mead", options={"xatol": 1e-11, "fatol": 1e-16, "maxiter": 8000})
        return math.sqrt(max(res.fun, 0.0)), (float(res.x[0]), float(res.x[1]))


def fit_free_1L_to_MRDP(D, G, Gs, sig, Wmax, allow_bg=True, n_half=100):
    """Fit 1L Voigt with free (D_1L, G_1L, A0, [B>=0]) to resolution-convolved MRDP on [-Wmax, Wmax]."""
    w_pos = np.linspace(0.0, Wmax, n_half + 1)
    y_pos = S_MRDP_vec(w_pos, D, G, Gs, sig, nsig=10.0)
    wt = np.full(n_half + 1, 2.0)
    wt[0] = 1.0
    wt[-1] = 1.0
    norm2 = float(np.sum(wt * y_pos ** 2))

    def solve_lin(s1):
        if allow_bg:
            sw = np.sqrt(wt)
            M = np.column_stack([s1 * sw, sw])
            coef, _, _, _ = np.linalg.lstsq(M, y_pos * sw, rcond=None)
            if coef[1] < 0.0:
                B = 0.0
                A0 = max(0.0, float(np.sum(wt * s1 * y_pos) / np.sum(wt * s1 ** 2)))
            else:
                A0, B = max(0.0, float(coef[0])), float(coef[1])
        else:
            B = 0.0
            A0 = max(0.0, float(np.sum(wt * s1 * y_pos) / np.sum(wt * s1 ** 2)))
        return A0, B

    def loss(p):
        D1, G1 = p
        if D1 < 0.0 or G1 <= 0.05:
            return 1e9
        s1 = S_1L(w_pos, D1, G1, sig)
        A0, B = solve_lin(s1)
        resid = y_pos - (A0 * s1 + B)
        return float(np.sum(wt * resid ** 2) / norm2)

    best = None
    for d0 in (0.5 * D, 1.5 * D, 2.5 * D):
        for g0 in (G, 0.5 * (G + Gs), G + Gs):
            r = minimize(loss, [d0, g0], method="Nelder-Mead", options={"xatol": 1e-7, "fatol": 1e-12, "maxiter": 4000})
            if best is None or r.fun < best.fun:
                best = r
    D1, G1 = float(best.x[0]), float(best.x[1])
    s1 = S_1L(w_pos, D1, G1, sig)
    A0, B = solve_lin(s1)
    y_fit = A0 * s1 + B
    rel_l2 = math.sqrt(max(float(best.fun), 0.0))
    dip_true = max(0.0, 1.0 - float(y_pos[0]) / float(np.max(y_pos)))
    dip_fit = max(0.0, 1.0 - float(y_fit[0]) / float(np.max(y_fit)))
    b_frac = B / float(np.max(y_fit))
    return D1, G1, b_frac, rel_l2, dip_fit, dip_true


def invert_G_from_dD(dD_obs, D, sig):
    hi = D * 2.0
    while deltaD_sub(D, hi, sig) > dD_obs:
        hi *= 2.0
    return brentq(lambda g: deltaD_sub(D, g, sig) - dD_obs, 1e-6, hi, xtol=1e-10)


def invert_D_from_dD(dD_obs, G, sig):
    hi = max(G, sig, 1.0)
    while deltaD_sub(hi, G, sig) < dD_obs:
        hi *= 2.0
    return brentq(lambda d: deltaD_sub(d, G, sig) - dD_obs, 1e-8, hi, xtol=1e-10)


def main():
    t0 = time.time()
    print("=" * 88)
    print("PC-002072 VERIFICATION SUITE (REVISION ROUND 2)")
    print("=" * 88)

    # -------------------------------------------------------------------------
    # SECTION 1: THEOREM 1 — Unconvolved (sig_R = 0) Peak-Merging & Momentum Equivalence
    # -------------------------------------------------------------------------
    print("\n[SECTION 1] Theorem 1: Unconvolved (sig_R = 0) Criteria & Momentum-Resolution Identity")
    max_nf_err = 0.0
    for G0, G1 in [(5.0, 5.0), (5.0, 15.0), (12.0, 4.0), (2.0, 40.0)]:
        dc = Dc_NF(G0, G1, 0.0)
        curv_at_dc = S_NF_curv0(dc, G0, G1, 0.0)
        assert abs(curv_at_dc) < 1e-14
        D_test = 1.6 * dc
        h = 1e-4
        fd_curv = (A_NF(h, D_test, G0, G1) - 2.0 * A_NF(0.0, D_test, G0, G1) + A_NF(-h, D_test, G0, G1)) / h ** 2
        ana_curv = S_NF_curv0(D_test, G0, G1, 0.0)
        max_nf_err = max(max_nf_err, abs(fd_curv - ana_curv) / abs(ana_curv))
        c = D_test ** 2 + G0 * G1
        u_pk = (math.sqrt(G0 ** 2 * c ** 2 + G1 * c * (D_test ** 2 * (2.0 * G0 + G1) - G0 ** 3)) - G0 * c) / G1
        w_pk_ana = math.sqrt(u_pk)
        res = minimize_scalar(lambda w: -A_NF(w, D_test, G0, G1), bounds=(0.0, 3.0 * D_test + G0 + G1), method="bounded", options={"xatol": 1e-11})
        assert abs(w_pk_ana - res.x) < 1e-6
        dA_pk = (A_NF(w_pk_ana + 1e-6, D_test, G0, G1) - A_NF(w_pk_ana - 1e-6, D_test, G0, G1)) / 2e-6
        assert abs(dA_pk) < 1e-10
    print(f"  1a. NF exact A''(0), Delta_c^NF, closed-form w_peak: PASS (max rel err = {max_nf_err:.2e})")

    max_mrdp_curv_err = 0.0
    prev_dc = float("inf")
    s_grid = [0.0, 0.25, 0.5, 1.0, 2.0, 3.0, 5.0, 10.0, 25.0, 100.0]
    print("  1b. MRDP dimensionless threshold x_c = Delta_c^MRDP / Gamma vs s = Gamma_s / Gamma:")
    for s in s_grid:
        dc = Dc_MRDP(1.0, s, 0.0)
        assert dc < prev_dc, "Dc_MRDP must be strictly decreasing in Gamma_s"
        prev_dc = dc
        D_t = 1.5 * dc
        h = 1e-4
        fd_c = (float(A_MRDP(h, D_t, 1.0, s)) - 2.0 * float(A_MRDP(0.0, D_t, 1.0, s)) + float(A_MRDP(-h, D_t, 1.0, s))) / h ** 2
        an_c = S_MRDP_curv0(D_t, 1.0, s, 0.0)
        max_mrdp_curv_err = max(max_mrdp_curv_err, abs(fd_c - an_c) / abs(an_c))
        w_chk = np.linspace(0.0, 4.0 * max(1.0, dc), 500)
        vals = A_MRDP(w_chk, 0.99 * dc, 1.0, s)
        assert int(np.argmax(vals)) == 0, f"Unexpected bimodal peak below Dc at s={s}"
        if s in (0.0, 0.5, 1.0, 2.0, 5.0, 10.0, 100.0):
            asym = math.sqrt(2.0 / 3.0) / s if s > 0 else float("nan")
            print(f"      s={s:6.1f}: x_c={dc:.6f}  (large-s asym sqrt(2/3)/s = {asym:.6f})")
    assert abs(Dc_MRDP(1.0, 0.0, 0.0) - 1.0 / math.sqrt(3.0)) < 1e-11
    assert abs(Dc_MRDP(1.0, 100.0, 0.0) / (math.sqrt(2.0 / 3.0) / 100.0) - 1.0) < 0.02
    print(f"      MRDP A''(0) & global unimodality check: PASS (max rel err = {max_mrdp_curv_err:.2e})")

    max_mom_err = 0.0
    for w0, eps0, D, G, Gk in [
        (0.0, 0.0, 10.0, 4.0, 15.0),
        (12.0, 0.0, 10.0, 4.0, 15.0),
        (15.0, 8.0, 10.0, 4.0, 12.0),
        (-22.0, -5.0, 14.0, 6.0, 20.0),
    ]:
        def A_1L_eps(eps):
            E = math.sqrt(eps ** 2 + D ** 2)
            u2 = 0.5 * (1.0 + eps / E)
            v2 = 0.5 * (1.0 - eps / E)
            return (G / math.pi) * (u2 / ((w0 - E) ** 2 + G ** 2) + v2 / ((w0 + E) ** 2 + G ** 2))
        val_conv, _ = quad(lambda e: (Gk / (math.pi * ((e - eps0) ** 2 + Gk ** 2))) * A_1L_eps(e), -np.inf, np.inf, limit=300, epsabs=1e-12, epsrel=1e-10)
        val_mrdp = A_MRDP_eps(w0, eps0, D, G, Gk)
        max_mom_err = max(max_mom_err, abs(val_conv - val_mrdp))
    assert max_mom_err < 1e-12
    print(f"  1c. Exact Lorentzian momentum-convolution == MRDP identity (at & off k_F): PASS (max abs err = {max_mom_err:.2e})")

    print("  1d. Gaussian momentum resolution sig_k vs Lorentzian Gamma_k (Gamma = 10 meV, sig_R = 0):")
    def gauss_mom_curv0(D, G, sk):
        val, _ = quad(
            lambda e: 2.0 * (math.exp(-0.5 * (e / sk) ** 2) / (math.sqrt(2.0 * math.pi) * sk))
            * (2.0 * G / math.pi) * (3.0 * (e ** 2 + D ** 2) - G ** 2) / (e ** 2 + D ** 2 + G ** 2) ** 3,
            0.0, 12.0 * sk, epsabs=1e-13, epsrel=1e-11, limit=200
        )
        return val
    for sk in [2.0, 5.0, 10.0, 20.0, 50.0]:
        dc_l = Dc_MRDP(10.0, sk, 0.0)
        dc_g = brentq(lambda d: gauss_mom_curv0(d, 10.0, sk), 1e-6, 20.0)
        print(f"      sig_k/G={sk/10.0:4.1f}: Dc(Lorentz Gk=sk)={dc_l:.4f} meV | Dc(Gauss sig_k)={dc_g:.4f} meV")

    # -------------------------------------------------------------------------
    # SECTION 2: THEOREM 2 — Finite Gaussian Resolution (sig_R > 0) & Dip Visibility
    # -------------------------------------------------------------------------
    print("\n[SECTION 2] Theorem 2: Finite Resolution (sig_R > 0) Exact Criteria & Dip Visibility")
    max_fad_err = 0.0
    for D, G0, G1, sig in [(5.0, 4.0, 20.0, 2.5), (15.0, 4.0, 20.0, 2.5), (8.0, 12.0, 4.0, 3.0), (10.0, 6.0, 6.0, 4.0)]:
        s_f = float(S_NF(0.0, D, G0, G1, sig))
        s_q, _ = quad(lambda u: A_NF(u, D, G0, G1) * math.exp(-0.5 * (u / sig) ** 2) / (math.sqrt(2.0 * math.pi) * sig), -12.0 * sig, 12.0 * sig, epsabs=1e-13)
        c_f = S_NF_curv0(D, G0, G1, sig)
        c_q, _ = quad(lambda u: A_NF(u, D, G0, G1) * ((u / sig) ** 2 - 1.0) / sig ** 2 * math.exp(-0.5 * (u / sig) ** 2) / (math.sqrt(2.0 * math.pi) * sig), -12.0 * sig, 12.0 * sig, epsabs=1e-13)
        max_fad_err = max(max_fad_err, abs(s_f - s_q), abs(c_f - c_q))
    assert max_fad_err < 1e-13
    print(f"  2a. Exact Faddeeva S_NF & S_NF''(0) (includes 1L Voigt) vs quadrature: PASS (max err = {max_fad_err:.2e})")

    print("  2b. 1L Voigt universal threshold Dc_1L / sig_R vs G / sig_R:")
    for r in [0.0, 0.25, 0.5, 1.0, 2.0, 4.0, 10.0]:
        dc = Dc_1L(r, 1.0)
        quad_approx = math.sqrt(1.0 + r ** 2 / 3.0)
        print(f"      G/sig_R={r:5.2f}: Dc/sig_R={dc:.5f}  (quadrature sqrt(1+r^2/3)={quad_approx:.5f}, G/sqrt(3)={r/math.sqrt(3.0):.5f})")
    assert abs(Dc_1L(0.0, 1.0) - 1.0) < 1e-12

    max_i2_err = 0.0
    for G, sig in [(0.5, 2.0), (5.0, 2.0), (10.0, 2.55), (0.01, 5.0)]:
        i2_c = I2_closed(G, sig)
        i2_q, _ = quad(lambda x: (2.0 / math.sqrt(math.pi)) * math.exp(-x ** 2) / (sig ** 2 + G ** 2 / (2.0 * x ** 2)) ** 2, 0.0, np.inf, epsabs=1e-14)
        max_i2_err = max(max_i2_err, abs(i2_c - i2_q) / i2_q)
    assert max_i2_err < 1e-12
    dc_asym_test = Dc_MRDP(5.0, 1000.0, 2.55)
    dc_asym_pred = math.sqrt(2.0 / I2_closed(5.0, 2.55)) / 1000.0
    assert abs(dc_asym_test / dc_asym_pred - 1.0) < 0.01
    print(f"  2c. Exact closed-form I_2(G, sig_R) via erfcx: PASS (max rel err = {max_i2_err:.2e}; Gs=1000 ratio = {dc_asym_test/dc_asym_pred:.5f})")

    print("  2d. Universal MRDP thresholds (units of Gamma=1): Dc, D_vis(L=5%), D_vis(L=10%), D_vis(L=5%, b=0.3):")
    for sr in [0.0, 0.5, 1.0]:
        for s in [0.0, 1.0, 2.0, 5.0]:
            dc = Dc_MRDP(1.0, s, sr)
            dv5 = D_vis_MRDP(1.0, s, sr, 0.05, b_bg=0.0)
            dv10 = D_vis_MRDP(1.0, s, sr, 0.10, b_bg=0.0)
            dv5b = D_vis_MRDP(1.0, s, sr, 0.05, b_bg=0.3)
            print(f"      sig/G={sr:3.1f}, Gs/G={s:3.1f}: Dc={dc:5.3f}, D_vis(5%)={dv5:5.3f}, D_vis(10%)={dv10:5.3f}, D_vis(5%,b=0.3)={dv5b:5.3f}")

    # -------------------------------------------------------------------------
    # SECTION 3: THEOREM 3 — Exact FD-Division Shift-Symmetry, Slope, Cor.(ii) & Confounders
    # -------------------------------------------------------------------------
    print("\n[SECTION 3] Theorem 3: Exact Non-Perturbative FD-Division Shift-Symmetry, Slope, Cor.(ii) & Confounders")
    max_sym_err = 0.0
    for label, Afn, T, dE, pts in [
        ("Gapless G=10, T=80K, dE=20 (Kanigel07)", lambda u: A_1L(u, 0.0, 10.0), 80.0, 20.0, (0.0,)),
        ("MRDP D=24.7,G=8,Gs=19.5, T=50K, dE=6", lambda u: A_MRDP(u, 24.7, 8.0, 19.5), 50.0, 6.0, (-24.7, 0.0, 24.7)),
        ("MRDP D=8.6,G=8,Gs=19.5, T=150K, dE=6", lambda u: A_MRDP(u, 8.6, 8.0, 19.5), 150.0, 6.0, (-8.6, 0.0, 8.6)),
    ]:
        sig = dE * FWHM_TO_SIG
        ws = sig ** 2 / (2.0 * KB_MEV * T)
        for delta in (1.0, 5.0, 15.0, 25.0):
            gp = conv_FD_A(ws + delta, Afn, T, sig, pts) / conv_FD(ws + delta, T, sig)
            gm = conv_FD_A(ws - delta, Afn, T, sig, pts) / conv_FD(ws - delta, T, sig)
            max_sym_err = max(max_sym_err, abs(gp - gm) / max(abs(gp), 1e-15))
    assert max_sym_err < 1e-13
    print(f"  3a. Exact shift-symmetry g_conv(w_s + d) == g_conv(w_s - d): PASS (max rel err = {max_sym_err:.2e})")

    max_slope_err = 0.0
    for label, Afn, T, dE, pts in [
        ("Gapless G=15, T=150K, dE=6", lambda u: A_1L(u, 0.0, 15.0), 150.0, 6.0, (0.0,)),
        ("Gapped MRDP D=8.6,G=8,Gs=19.5, T=150K, dE=6", lambda u: A_MRDP(u, 8.6, 8.0, 19.5), 150.0, 6.0, (-8.6, 0.0, 8.6)),
    ]:
        sig = dE * FWHM_TO_SIG
        inv_n = 2.0 / (math.sqrt(2.0 * math.pi) * sig)
        psi = lambda u: u * math.tanh(u / (2.0 * KB_MEV * T))
        E_psi, _ = quad(lambda u: psi(u) * math.exp(-0.5 * (u / sig) ** 2) * inv_n, 0.0, 12.0 * sig)
        E_A, _ = quad(lambda u: float(Afn(u)) * math.exp(-0.5 * (u / sig) ** 2) * inv_n, 0.0, 12.0 * sig, points=[p for p in pts if p > 0])
        E_psiA, _ = quad(lambda u: psi(u) * float(Afn(u)) * math.exp(-0.5 * (u / sig) ** 2) * inv_n, 0.0, 12.0 * sig, points=[p for p in pts if p > 0])
        gc_p0_ana = -(E_psiA - E_psi * E_A) / sig ** 2
        gb_p0_ana = gc_p0_ana + E_A * (1.0 / (2.0 * KB_MEV * T) - E_psi / sig ** 2)
        h = 1e-3
        gc_p0_num = (conv_FD_A(h, Afn, T, sig, pts) / conv_FD(h, T, sig) - conv_FD_A(-h, Afn, T, sig, pts) / conv_FD(-h, T, sig)) / (2.0 * h)
        gb_p0_num = (conv_FD_A(h, Afn, T, sig, pts) / f_FD(h, T) - conv_FD_A(-h, Afn, T, sig, pts) / f_FD(-h, T)) / (2.0 * h)
        max_slope_err = max(max_slope_err, abs(gc_p0_ana - gc_p0_num) / abs(gc_p0_ana), abs(gb_p0_ana - gb_p0_num) / abs(gb_p0_ana))
    assert max_slope_err < 1e-6
    print(f"  3b. Exact zero-energy slope identities g_conv'(0) & g_bare'(0): PASS (max rel err = {max_slope_err:.2e})")

    print("  3c. Quantitative FD-division shift w_s = sig_R^2/(2 k_B T) & bare-FD tail factor exp(sig_R^2/(2 k_B^2 T^2)):")
    for label, dE, T in [
        ("Ideta25 Bi-2223 (dE=6.0 meV, T=50K)", 6.0, 50.0),
        ("Ideta25 Bi-2223 (dE=6.0 meV, T=85K)", 6.0, 85.0),
        ("Ideta25 Bi-2223 (dE=6.0 meV, T=150K)", 6.0, 150.0),
        ("Ideta25 Bi-2223 (dE=6.0 meV, T=200K)", 6.0, 200.0),
        ("Lee07 Bi-2212 (dE=3.2 meV, T=100K)", 3.2, 100.0),
        ("Lee07 Bi-2212 (dE=5.0 meV, T=100K)", 5.0, 100.0),
        ("He21 OD Bi-2212 (dE=8.0 meV, T=80K)", 8.0, 80.0),
        ("Kanigel07 Bi-2212 (dE=20.0 meV, T=80K)", 20.0, 80.0),
        ("Kanigel07 Bi-2212 (dE=20.0 meV, T=115K)", 20.0, 115.0),
    ]:
        sig = dE * FWHM_TO_SIG
        ws = sig ** 2 / (2.0 * KB_MEV * T)
        chi_inf = math.exp(0.5 * (sig / (KB_MEV * T)) ** 2)
        print(f"      {label:40s}: w_s={ws:6.3f} meV, 2*w_s={2*ws:6.3f} meV, chi_bare(+inf)={chi_inf:.4f}")

    def Dc_FD_conv_1L(G, sig, T):
        def p_un(u):
            x = min(abs(u) / (2.0 * KB_MEV * T), 500.0)
            return (1.0 / math.cosh(x)) * math.exp(-0.5 * (u / sig) ** 2)
        Z, _ = quad(lambda u: 2.0 * p_un(u), 0.0, 12.0 * sig, epsabs=1e-12, epsrel=1e-10)
        Eu2, _ = quad(lambda u: 2.0 * u ** 2 * p_un(u), 0.0, 12.0 * sig, epsabs=1e-12, epsrel=1e-10)
        Eu2 /= Z
        def curv(D):
            val, _ = quad(lambda u: 2.0 * (u ** 2 - Eu2) * A_1L(u, D, G) * p_un(u), 0.0, 12.0 * sig,
                          points=[D] if 0.0 < D < 12.0 * sig else [], epsabs=1e-11, epsrel=1e-9)
            return val / (Z * sig ** 4)
        return brentq(curv, 1e-6, max(G, sig) * 3.0, xtol=1e-9), math.sqrt(Eu2)

    sig_k = 20.0 * FWHM_TO_SIG
    dc_fd_k, seff_k = Dc_FD_conv_1L(5.0, sig_k, 80.0)
    dc_sym_k = Dc_1L(5.0, sig_k)
    assert dc_fd_k < dc_sym_k
    print(f"  3d. Kanigel07 (G=5, dE=20, 80K): sig_eff={seff_k:.3f} < sig_R={sig_k:.3f}, Dc_FD={dc_fd_k:.3f} < Dc_sym={dc_sym_k:.3f} meV")

    # 3e. Explicit verification of reviewer counterexample to unrestricted Corollary (ii)
    D_ce, G_ce, T_ce = 5.0, 5.0, 80.0
    ws_ce = sig_k ** 2 / (2.0 * KB_MEV * T_ce)
    dc0_ce = G_ce / math.sqrt(3.0)
    wp_bare_ce = math.sqrt(2.0 * D_ce * math.sqrt(D_ce ** 2 + G_ce ** 2) - D_ce ** 2 - G_ce ** 2)
    L_bare_ce = 1.0 - A_1L(0.0, D_ce, G_ce) / A_1L(wp_bare_ce, D_ce, G_ce)
    assert D_ce > dc0_ce and S_1L_curv0(D_ce, G_ce, 0.0) > 0.0 and L_bare_ce > 0.15
    A_ce = lambda u: A_1L(u, D_ce, G_ce)
    g_ce = lambda w: conv_FD_A(w, A_ce, T_ce, sig_k, pts=(-D_ce, 0.0, D_ce)) / conv_FD(w, T_ce, sig_k)
    h_ce = 1e-2
    g_ce_curv = (g_ce(ws_ce + h_ce) - 2.0 * g_ce(ws_ce) + g_ce(ws_ce - h_ce)) / h_ce ** 2
    d_grid = np.linspace(0.0, 30.0, 61)
    g_ce_vals = [g_ce(ws_ce + d) for d in d_grid]
    assert g_ce_curv < 0.0 and all(g_ce_vals[i] > g_ce_vals[i + 1] for i in range(len(g_ce_vals) - 1))
    print(f"  3e. Theorem 3 Cor.(ii) counterexample (D=5, G=5, dE=20, 80K): bare A_1L bimodal (Dc0={dc0_ce:.3f}, w_p=+-{wp_bare_ce:.3f} meV, L_bare={100*L_bare_ce:.2f}%),")
    print(f"      yet g_conv is STRICTLY UNIMODAL (D < Dc_FD={dc_fd_k:.3f}, g_conv''(w_s)={g_ce_curv:.3e} < 0, single max at w_s={ws_ce:.3f} meV): PASS")

    # 3f. Restricted Corollary (ii) when g_conv IS two-peaked (D > Dc_FD = 9.105 meV)
    print("  3f. Restricted Corollary (ii) when g_conv is two-peaked (G=5, dE=20, 80K, w_s=5.232 meV):")
    for D_bi in (9.3, 10.0, 15.0):
        Abi = lambda u, _D=D_bi: A_1L(u, _D, G_ce)
        gbi = lambda w, _A=Abi, _D=D_bi: conv_FD_A(w, _A, T_ce, sig_k, pts=(-_D, 0.0, _D)) / conv_FD(w, T_ce, sig_k)
        curv_bi = (gbi(ws_ce + h_ce) - 2.0 * gbi(ws_ce) + gbi(ws_ce - h_ce)) / h_ce ** 2
        res_bi = minimize_scalar(lambda d: -gbi(ws_ce + d), bounds=(0.05, 30.0), method="bounded", options={"xatol": 1e-7})
        Op = float(res_bi.x)
        wp, wm = ws_ce + Op, ws_ce - Op
        hp, hm = gbi(wp), gbi(wm)
        assert curv_bi > 0.0 and abs(hp - hm) / hp < 1e-12 and abs(0.5 * (wp + wm) - ws_ce) < 1e-12
        if wm < 0.0:
            assert abs((wp - abs(wm)) - 2.0 * ws_ce) < 1e-12
        print(f"      D={D_bi:4.1f} meV: g''(w_s)={curv_bi:+.2e}>0, Omega_p={Op:6.3f}, w+={wp:6.3f}, w-={wm:7.3f}, h+==h-={hp:.6f}, (w++w-)/2={0.5*(wp+wm):.3f}, w+-|w-|={wp-abs(wm):6.3f}")

    # 3g. Exact g_bare peak-height ratio for an EVEN k=k_F spectrum at Ideta 2025 Bi-2223 200 K, phi=9.6 deg
    sig_id = 6.0 * FWHM_TO_SIG
    ws_200 = sig_id ** 2 / (2.0 * KB_MEV * 200.0)
    wp_id, wm_id = ws_200 + 24.7, ws_200 - 24.7
    chi_p_200 = conv_FD(wp_id, 200.0, sig_id) / f_FD(wp_id, 200.0)
    chi_m_200 = conv_FD(wm_id, 200.0, sig_id) / f_FD(wm_id, 200.0)
    ratio_bare_200 = chi_p_200 / chi_m_200
    assert ratio_bare_200 > 1.0
    print(f"  3g. Even k=k_F spectrum at 200K (dE=6.0, Omega_p=24.7 meV): g_bare h+/h- = {ratio_bare_200:.5f} ({100*(ratio_bare_200-1):+.2f}% unoccupied amplification, never suppression)")

    # 3h. NEW (Revision Round 2): Theorem 3 Parity-Preservation Lemma (Cor. v) & Non-Intrinsic Confounders
    #     for Bi-2223 UD75 IP (phi=9.6 deg, Delta=24.7 meV, T=200 K, dE=6.0 meV)
    print("  3h. Theorem 3 Cor.(v) Parity-Preservation & Non-Intrinsic Confounders (Bi-2223 UD75 IP 200K, D=24.7, dE=6.0 meV):")
    T_id, D_id = 200.0, 24.7

    # 3h-i: Verify exact odd-parity preservation R_T[A_o](w_s - d) == -R_T[A_o](w_s + d)
    max_odd_err = 0.0
    for A_odd_fn in [
        lambda u: -u,  # linear slope odd part
        lambda u: (15.0 / np.pi) * (1.0 / ((u - 25.2) ** 2 + 15.0 ** 2) - 1.0 / ((u + 25.2) ** 2 + 15.0 ** 2)),
    ]:
        deltas = np.array([2.0, 10.0, 20.0, 35.0])
        rp = g_conv_gh(ws_200 + deltas, A_odd_fn, T_id, sig_id)
        rm = g_conv_gh(ws_200 - deltas, A_odd_fn, T_id, sig_id)
        max_odd_err = max(max_odd_err, float(np.max(np.abs(rp + rm) / np.maximum(np.abs(rp), 1e-15))))
    assert max_odd_err < 1e-13
    print(f"      3h-i. Exact parity preservation R_T[A_o](w_s - d) == -R_T[A_o](w_s + d): PASS (max rel err = {max_odd_err:.2e})")

    # 3h-ii: Confounder (a) — Strictly particle-hole symmetric BCS / MRDP sampled slightly inside k_F (eps_k < 0)
    print("      3h-ii. Confounder (a) — Off-k_F (eps_k < 0) in STRICTLY PH-symmetric BCS/MRDP (hbar*vF = 1.5--2.0 eV*A):")
    for mlabel, G_m, Gs_m in [
        ("1L BCS (G=15, Gs=0)", 15.0, 0.0),
        ("1L BCS (G=25, Gs=0)", 25.0, 0.0),
        ("1L BCS (G=30, Gs=0)", 30.0, 0.0),
        ("MRDP (G=15, Gs=24.76, Gtot=39.76)", 15.0, 24.76),
        ("MRDP (G=25, Gs=14.76, Gtot=39.76)", 25.0, 14.76),
        ("MRDP (G=30, Gs=9.76, Gtot=39.76)", 30.0, 9.76),
    ]:
        print(f"        {mlabel}:")
        for eps in (0.0, -2.0, -5.0, -10.0, -15.0):
            E_k = math.sqrt(eps ** 2 + D_id ** 2)
            u2v2 = (E_k + eps) / (E_k - eps)
            dk_lo, dk_hi = abs(eps) / 2000.0, abs(eps) / 1500.0
            A_fn = (lambda u, _e=eps, _G=G_m: A_1L_eps_vec(u, _e, D_id, _G)) if Gs_m == 0.0 else (lambda u, _e=eps, _G=G_m, _Gs=Gs_m: A_MRDP_eps_vec(u, _e, D_id, _G, _Gs))
            wm, hm, wp, hp, wd, hd, has_pk, r_sym = analyze_gconv_fast(A_fn, T_id, sig_id)
            if eps == 0.0:
                assert has_pk and abs(hp / hm - 1.0) < 1e-11
            if has_pk:
                prom = (hp - hd) / hp
                print(f"          eps={eps:5.1f} meV (dk={dk_lo:.4f}-{dk_hi:.4f} A^-1, u2/v2={u2v2:.3f}): w-={wm:6.2f}, w+={wp:6.2f}, h+/h-={hp/hm:.3f} ({100*(hp/hm-1):+5.1f}%), unocc_dip={100*prom:5.1f}%")
            else:
                print(f"          eps={eps:5.1f} meV (dk={dk_lo:.4f}-{dk_hi:.4f} A^-1, u2/v2={u2v2:.3f}): w-={wm:6.2f}, NO UNOCC PEAK, g(+|w-|)/g(w-)={r_sym:.3f} ({100*(r_sym-1):+5.1f}%)")

    # Critical offset |eps_vanish| where unoccupied local peak disappears completely
    def find_eps_vanish(G_m, Gs_m, hi_abs=25.0):
        def has_peak_flag(abs_e):
            A_fn = (lambda u: A_1L_eps_vec(u, -abs_e, D_id, G_m)) if Gs_m == 0.0 else (lambda u: A_MRDP_eps_vec(u, -abs_e, D_id, G_m, Gs_m))
            return 1.0 if analyze_gconv_fast(A_fn, T_id, sig_id)[6] else -1.0
        lo, hi = 0.0, hi_abs
        assert has_peak_flag(lo) > 0 and has_peak_flag(hi) < 0
        for _ in range(32):
            mid = 0.5 * (lo + hi)
            if has_peak_flag(mid) > 0:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)

    ev_1L25 = find_eps_vanish(25.0, 0.0, 25.0)
    ev_1L30 = find_eps_vanish(30.0, 0.0, 20.0)
    ev_MR30 = find_eps_vanish(30.0, 9.76, 25.0)
    assert ev_1L30 < 6.0 and ev_MR30 < 15.0 and ev_1L25 < 17.0
    print(f"        Unoccupied-peak vanishing offset |eps_k^vanish|: 1L(G=25)={ev_1L25:.2f} meV (dk={ev_1L25/2000:.4f}-{ev_1L25/1500:.4f} A^-1), "
          f"1L(G=30)={ev_1L30:.2f} meV ({ev_1L30/2000:.4f}-{ev_1L30/1500:.4f}), MRDP(G=30,Gs=9.76)={ev_MR30:.2f} meV ({ev_MR30/2000:.4f}-{ev_MR30/1500:.4f})")

    # Verify g_bare at eps=-10 meV is also strongly suppressed (bare FD's +0.67% tail factor is swamped)
    for mlabel, G_m, Gs_m in [("1L (G=15, Gs=0)", 15.0, 0.0), ("MRDP (G=25, Gs=14.76)", 25.0, 14.76)]:
        A_fn = (lambda u: A_1L_eps_vec(u, -10.0, D_id, G_m)) if Gs_m == 0.0 else (lambda u: A_MRDP_eps_vec(u, -10.0, D_id, G_m, Gs_m))
        num_pm, den_pm = conv_FD_A_gh(np.array([-25.0, 25.0]), A_fn, T_id, sig_id)
        gc_rat = float((num_pm[1] / den_pm[1]) / (num_pm[0] / den_pm[0]))
        gb_rat = float((num_pm[1] / f_FD(25.0, T_id)) / (num_pm[0] / f_FD(-25.0, T_id)))
        assert gc_rat < 0.76 and gb_rat < 0.76
        print(f"        Check g_bare vs g_conv at eps=-10 meV [{mlabel}]: g_conv(+25)/g_conv(-25)={gc_rat:.4f}, g_bare(+25)/g_bare(-25)={gb_rat:.4f}")

    # 3h-iii: Confounder (b) — Energy-dependent backgrounds on STRICTLY EVEN k=k_F spectrum (eps_k = 0)
    print("      3h-iii. Confounder (b) — Energy-dependent backgrounds on STRICTLY EVEN k=k_F spectrum (eps_k = 0):")
    w_sh = np.linspace(-160.0, 120.0, 2801)
    dw_sh = w_sh[1] - w_sh[0]
    idx_m80 = int(np.argmin(np.abs(w_sh - (-80.0))))
    for mlabel, G_m, Gs_m in [
        ("1L (G=15, Gs=0)", 15.0, 0.0),
        ("MRDP (G=15, Gs=24.76)", 15.0, 24.76),
        ("MRDP (G=25, Gs=14.76)", 25.0, 14.76),
    ]:
        A_even = (lambda u, _G=G_m: A_1L_eps_vec(u, 0.0, D_id, _G)) if Gs_m == 0.0 else (lambda u, _G=G_m, _Gs=Gs_m: A_MRDP_eps_vec(u, 0.0, D_id, _G, _Gs))
        wm0, hm0, wp0, hp0, _, _, _, _ = analyze_gconv_fast(A_even, T_id, sig_id)
        # Constant background inside f_T preserves exact symmetry h+/h- == 1
        A_const = lambda u, _A=A_even, _B=0.5 * hm0: _A(u) + _B
        _, hm_c, _, hp_c, _, _, has_c, _ = analyze_gconv_fast(A_const, T_id, sig_id)
        assert has_c and abs(hp_c / hm_c - 1.0) < 1e-11
        print(f"        {mlabel} (const bg B0/h0=0.5: h+/h-={hp_c/hm_c:.6f}, exact symmetry PASS):")
        for b_frac, alpha in [(0.3, 0.005), (0.3, 0.010), (0.5, 0.010), (0.5, 0.015)]:
            B0 = b_frac * hm0
            A_lin = lambda u, _A=A_even, _B0=B0, _a=alpha: _A(u) + _B0 * np.maximum(0.0, 1.0 - _a * u)
            wm, hm, wp, hp, wd, hd, has_pk, r_sym = analyze_gconv_fast(A_lin, T_id, sig_id)
            if has_pk:
                print(f"          Linear bg (B0/h0={b_frac:.1f}, alpha={alpha:.3f}/meV): w-={wm:6.2f}, w+={wp:6.2f}, h+/h-={hp/hm:.3f} ({100*(hp/hm-1):+5.1f}%), unocc_dip={100*(hp-hd)/hp:5.1f}%")
            else:
                print(f"          Linear bg (B0/h0={b_frac:.1f}, alpha={alpha:.3f}/meV): w-={wm:6.2f}, NO UNOCC PEAK, g(+|w-|)/g(w-)={r_sym:.3f} ({100*(r_sym-1):+5.1f}%)")
        # Shirley inelastic background added to I_raw before FD division
        I_sig, FD_c = conv_FD_A_gh(w_sh, A_even, T_id, sig_id)
        cum_int = np.cumsum(I_sig[::-1])[::-1] * dw_sh
        idx_pk = int(np.argmin(np.abs(w_sh - wm0)))
        for sh_lvl in (0.15, 0.30, 0.50):
            c_sh = sh_lvl * I_sig[idx_pk] / cum_int[idx_m80]
            g_tot = (I_sig + c_sh * cum_int) / FD_c
            mask = (w_sh >= -60.0) & (w_sh <= 60.0)
            wf, gf = w_sh[mask], g_tot[mask]
            neg, pos = wf < 0.0, wf > 0.0
            im = int(np.argmax(gf[neg]))
            wm_s, hm_s = float(wf[neg][im]), float(gf[neg][im])
            gp, wp_arr = gf[pos], wf[pos]
            lmax = [i for i in range(1, len(gp) - 1) if gp[i] > gp[i - 1] and gp[i] > gp[i + 1]]
            if lmax:
                bi = max(lmax, key=lambda i: gp[i])
                wp_s, hp_s = float(wp_arr[bi]), float(gp[bi])
                hd_s = float(np.min(gf[(wf >= wm_s) & (wf <= wp_s)]))
                assert hp_s < hm_s
                print(f"          Shirley bg (B_Sh(-80)/I_pk={sh_lvl:.2f}): w-={wm_s:6.2f}, w+={wp_s:6.2f}, h+/h-={hp_s/hm_s:.3f} ({100*(hp_s/hm_s-1):+5.1f}%), unocc_dip={100*(hp_s-hd_s)/hp_s:5.1f}%")
            else:
                r_s = float(gf[int(np.argmin(np.abs(wf - (-wm_s))))]) / hm_s
                print(f"          Shirley bg (B_Sh(-80)/I_pk={sh_lvl:.2f}): w-={wm_s:6.2f}, NO UNOCC PEAK, g(+|w-|)/g(w-)={r_s:.3f} ({100*(r_s-1):+5.1f}%)")

    # 3h-iv: Confounder (c) — Finite momentum resolution sig_k + curvature / matrix-element slope, and combined confounder
    print("      3h-iv. Confounder (c) — Momentum resolution sig_k=0.008 A^-1 at nominal k_F (1L G=15) & combined confounders:")
    vF_mevA, sk_test, G_c = 1500.0, 0.008, 15.0
    dk_arr = np.linspace(-5.0 * sk_test, 5.0 * sk_test, 121)
    ddk = dk_arr[1] - dk_arr[0]
    w_dk = np.exp(-0.5 * (dk_arr / sk_test) ** 2) / (math.sqrt(2.0 * math.pi) * sk_test)
    for clabel, c2, gam_M in [
        ("Linear disp, const M (exact symmetry check)", 0.0, 0.0),
        ("Band curvature c2=-5000 meV*A^2", -5000.0, 0.0),
        ("Band curvature c2=-10000 meV*A^2", -10000.0, 0.0),
        ("Matrix-element slope gam_M=-10 A (10%/0.01 A^-1)", 0.0, -10.0),
        ("Matrix-element slope gam_M=-25 A (25%/0.01 A^-1)", 0.0, -25.0),
    ]:
        M_dk = np.maximum(0.0, 1.0 + gam_M * dk_arr)
        wt_k = w_dk * M_dk * ddk
        wt_k /= np.sum(wt_k)
        eps_k_arr = vF_mevA * dk_arr + 0.5 * c2 * dk_arr ** 2
        E_k_arr = np.sqrt(eps_k_arr ** 2 + D_id ** 2)
        u2_arr = 0.5 * (1.0 + eps_k_arr / E_k_arr)
        v2_arr = 0.5 * (1.0 - eps_k_arr / E_k_arr)
        eps_eff = float(np.sum(wt_k * eps_k_arr))
        def A_kavg_vec(u, _E=E_k_arr, _u2=u2_arr, _v2=v2_arr, _wt=wt_k):
            u_exp = u[..., None]
            return np.sum(_wt * (G_c / np.pi) * (_u2 / ((u_exp - _E) ** 2 + G_c ** 2) + _v2 / ((u_exp + _E) ** 2 + G_c ** 2)), axis=-1)
        wm, hm, wp, hp, wd, hd, has_pk, _ = analyze_gconv_fast(A_kavg_vec, T_id, sig_id)
        if c2 == 0.0 and gam_M == 0.0:
            assert has_pk and abs(hp / hm - 1.0) < 1e-11
        print(f"        {clabel:48s}: <eps>={eps_eff:+5.2f} meV, h+/h-={hp/hm:.4f} ({100*(hp/hm-1):+5.1f}%)")

    # Combined modest confounder: eps_k=-5 meV + linear bg (B0/h0=0.3, alpha=0.010/meV)
    for mlabel, G_m, Gs_m in [
        ("1L (G=15, Gs=0)", 15.0, 0.0),
        ("MRDP (G=25, Gs=14.76)", 25.0, 14.76),
        ("MRDP (G=30, Gs=9.76)", 30.0, 9.76),
    ]:
        A_e0 = (lambda u, _G=G_m: A_1L_eps_vec(u, 0.0, D_id, _G)) if Gs_m == 0.0 else (lambda u, _G=G_m, _Gs=Gs_m: A_MRDP_eps_vec(u, 0.0, D_id, _G, _Gs))
        _, hm0, _, _, _, _, _, _ = analyze_gconv_fast(A_e0, T_id, sig_id)
        B0 = 0.3 * hm0
        A_cb = (lambda u, _G=G_m, _B0=B0: A_1L_eps_vec(u, -5.0, D_id, _G) + _B0 * np.maximum(0.0, 1.0 - 0.010 * u)) if Gs_m == 0.0 else (lambda u, _G=G_m, _Gs=Gs_m, _B0=B0: A_MRDP_eps_vec(u, -5.0, D_id, _G, _Gs) + _B0 * np.maximum(0.0, 1.0 - 0.010 * u))
        wm, hm, wp, hp, wd, hd, has_pk, r_sym = analyze_gconv_fast(A_cb, T_id, sig_id)
        if has_pk:
            print(f"        Combined (eps=-5 + lin bg 0.3/0.01) [{mlabel:21s}]: w-={wm:6.2f}, w+={wp:6.2f}, h+/h-={hp/hm:.3f} ({100*(hp/hm-1):+5.1f}%), unocc_dip={100*(hp-hd)/hp:5.1f}%")
        else:
            print(f"        Combined (eps=-5 + lin bg 0.3/0.01) [{mlabel:21s}]: w-={wm:6.2f}, NO UNOCC PEAK, g(+|w-|)/g(w-)={r_sym:.3f} ({100*(r_sym-1):+5.1f}%)")

    # -------------------------------------------------------------------------
    # SECTION 4: THEOREM 4 — TDoS / D_MDC Thermal Invariance & Global Dip Immunity
    # -------------------------------------------------------------------------
    print("\n[SECTION 4] Theorem 4: TDoS / D_MDC Thermal Invariance & Global Dip Immunity")
    D_t, G_t, sig_t = 12.0, 18.0, 4.25
    ref_dmdc = 1.0 - deltaD_sub(D_t, G_t, sig_t)
    max_T_err = 0.0
    for T in (10.0, 50.0, 100.0, 200.0, 300.0):
        val = conv_FD_A(0.0, lambda u: rho_Dynes(u, D_t, G_t), T, sig_t, pts=(-D_t, 0.0, D_t)) / conv_FD(0.0, T, sig_t)
        max_T_err = max(max_T_err, abs(val - ref_dmdc))
    assert max_T_err < 1e-12
    print(f"  4a. Exact thermal invariance of D_MDC(E_F, T) across 10-300 K: PASS (max err = {max_T_err:.2e})")

    max_sub_rel = 0.0
    for D, G, sig in [
        (10.0, 5.0, 3.0),
        (0.1, 100.0, 50.0),
        (1.0, 0.5, 100.0),
        (20.0, 0.01, 4.0),
        (0.01, 10.0, 10.0),
    ]:
        dD_s = deltaD_sub(D, G, sig)
        dD_dir, _ = quad(lambda u: 2.0 * (1.0 - float(rho_Dynes(u, D, G))) * math.exp(-0.5 * (u / sig) ** 2) / (math.sqrt(2.0 * math.pi) * sig),
                         0.0, 12.0 * sig, points=[D] if D < 12.0 * sig else [], epsabs=1e-13, epsrel=1e-10, limit=200)
        c_s = tdos_curv0_sub(D, G, sig)
        c_dir, _ = quad(lambda u: 2.0 * (float(rho_Dynes(u, D, G)) - 1.0) * ((u / sig) ** 2 - 1.0) / sig ** 2 * math.exp(-0.5 * (u / sig) ** 2) / (math.sqrt(2.0 * math.pi) * sig),
                        0.0, 12.0 * sig, points=[D] if D < 12.0 * sig else [], epsabs=1e-14, epsrel=1e-10, limit=200)
        assert dD_s > 0.0 and c_s > 0.0
        max_sub_rel = max(max_sub_rel, abs(dD_s - dD_dir) / dD_s, abs(c_s - c_dir) / c_s)
    assert max_sub_rel < 1e-9
    print(f"  4b. Exact Gaussian-subordination dD & [rho_Dynes*R_sig]''(0) > 0 across G/D<=1000, sig/D<=1000: PASS (max rel err = {max_sub_rel:.2e})")

    sr_val, _ = quad(lambda u: 2.0 * (float(rho_Dynes(u, 10.0, 5.0)) - 1.0), 0.0, 1e4, points=[10.0], limit=300, epsabs=1e-10)
    sr_total = sr_val + 10.0 ** 2 / 1e4
    assert abs(sr_total) < 1e-6
    print(f"  4c. TDoS spectral sum rule int (rho_Dynes - 1) dw = {sr_total:.2e} (guarantees twin peaks > 1): PASS")

    # -------------------------------------------------------------------------
    # SECTION 5: THEOREM 5 — L2 / Cramér-Rao Identifiability Inside Single-Peaked Arc
    # -------------------------------------------------------------------------
    print("\n[SECTION 5] Theorem 5: L2 / Cramér-Rao Identifiability Inside Single-Peaked Arc")
    for dg in (0.02, 0.10, 1.0 / math.sqrt(3.0)):
        ef, (gf, _) = eta_1L_voigt(dg, 1.0, 0.0, free_sig=False, unit_area=False)
        en, (gn, _) = eta_1L_voigt(dg, 1.0, 0.0, free_sig=False, unit_area=True)
        af = 0.25 * dg ** 2
        an = (math.sqrt(6.0) / 8.0) * dg ** 2
        print(f"  5a. Laguerre (sig=0, D/G={dg:.4f}): free eta={ef:.6f} (asym={af:.6f}, ratio={ef/af:.4f}, Geff={gf:.4f}) | unit-area eta={en:.6f} (asym={an:.6f}, ratio={en/an:.4f})")
        if dg == 0.02:
            assert abs(ef / af - 1.0) < 1e-3 and abs(en / an - 1.0) < 1e-3

    for ds in (0.10, 0.20, 0.50):
        efs, (_, s_opt) = eta_1L_voigt(ds, 0.0, 1.0, free_sig=True, unit_area=False)
        efix, _ = eta_1L_voigt(ds, 0.0, 1.0, free_sig=False, unit_area=False)
        ah = (1.0 / (4.0 * math.sqrt(6.0))) * ds ** 4
        dD = deltaD_sub(ds, 0.0, 1.0)
        print(f"  5b. Hermite (G=0, D/sig={ds:.2f}): free-sig eta={100*efs:6.4f}% (asym={100*ah:6.4f}%, ratio={efs/ah:.4f}) | fixed-sig eta={100*efix:5.3f}% | TDoS dD={100*dD:5.2f}%")
        if ds == 0.10:
            assert abs(efs / ah - 1.0) < 2e-3

    print("  5c. Single-EDC L2 residuals & 3-sigma SNR_min (dw=1.0 meV) vs TDoS depletion dD:")
    w_grid = np.linspace(-200.0, 200.0, 40001)
    for label, D, G, dE in [
        ("Kanigel07 Bi2212 (D=4.0, G=2.0, dE=20)", 4.0, 2.0, 20.0),
        ("Kanigel07 Bi2212 (D=8.0, G=5.0, dE=20)", 8.0, 5.0, 20.0),
        ("Reber13 UD85 100K (D=6.8, G=16.5, dE=4)", 6.8, 16.5, 4.0),
        ("Ideta25 UD75 150K phi=1.7 (D=4.45, G=8, dE=6)", 4.45, 8.0, 6.0),
        ("Kondo15 OP92 92K th=4.4 (D=1.6, G=3.6, dE=1.4)", 1.6, 3.6, 1.4),
    ]:
        sig = dE * FWHM_TO_SIG
        efix, (gfix, _) = eta_1L_voigt(D, G, sig, free_sig=False)
        efree, _ = eta_1L_voigt(D, G, sig, free_sig=True)
        dD = deltaD_sub(D, G, sig)
        sw = S_1L(w_grid, D, G, sig)
        N_eq = float(np.trapezoid(sw ** 2, w_grid) / (sw.max() ** 2 * 1.0))
        snr_fix = 3.0 / (math.sqrt(N_eq) * efix)
        snr_free = 3.0 / (math.sqrt(N_eq) * efree)
        print(f"      {label:47s}: eta_fix={100*efix:5.2f}% (Geff={gfix:5.2f}, SNR={snr_fix:5.1f}) | eta_free={100*efree:6.3f}% (SNR={snr_free:6.1f}) | dD={100*dD:5.2f}%")

    # -------------------------------------------------------------------------
    # SECTION 6: MODEL-DEPENDENT ILLUSTRATIONS & QUANTITATIVE BOUNDS ON PUBLISHED DATA
    # -------------------------------------------------------------------------
    print("\n[SECTION 6] Model-Dependent Illustrations & Quantitative Bounds on Bi-2212 / Bi-2201 / Bi-2223")

    # 6a. Model-dependent cross-consistency illustration on Bi-2212 OP92 (Kondo 2015 / Herman et al. 2026 Figs. 13-14)
    print("  6a. Bi-2212 OP92 (Kondo 2015, dE=1.4 meV) — Model-dependent cross-consistency illustration (MRDP inputs from Herman et al. 2026 Figs. 13-14):")
    sig_k15 = 1.4 * FWHM_TO_SIG
    for label, D, G, Gs in [
        ("theta=4.4 deg, T=92K (Tc)", 1.6, 3.6, 8.0),
        ("theta=6.6 deg, T=92K (Tc)", 2.9, 4.2, 9.5),
        ("theta=10.0 deg, T=94K (>Tc)", 3.1, 6.0, 10.5),
    ]:
        dc_1L_G = Dc_1L(G, sig_k15)
        dc_1L_tot = Dc_1L(G + Gs, sig_k15)
        dc_mrdp = Dc_MRDP(G, Gs, sig_k15)
        L_1L, _ = dip_depth_MRDP(D, G, 0.0, sig_k15)
        L_mrdp, wp_mrdp = dip_depth_MRDP(D, G, Gs, sig_k15)
        print(f"      {label:28s}: D={D:.1f}, G={G:.1f}, Gs={Gs:.1f} | Dc_1L(G)={dc_1L_G:.2f}, Dc_1L(Gtot)={dc_1L_tot:.2f}, Dc_MRDP={dc_mrdp:.2f} | L_1L(G)={100*L_1L:.2f}%, L_MRDP={100*L_mrdp:.2f}% (wp={wp_mrdp:.2f} meV)")
        if "4.4" in label:
            assert D < dc_1L_G and D > dc_mrdp and L_1L == 0.0 and L_mrdp > 0.03

    # 6a-ii. Synthetic free-parameter 1L fit to MRDP target curves
    print("  6a-ii. Synthetic free-parameter 1L fit (with resolution sig_R & optional background B>=0) to MRDP target curves:")
    for label, D, G, Gs, dE, Wmax in [
        ("Bi-2212 OP92 th=4.4d 92K (|w|<=35)", 1.6, 3.6, 8.0, 1.4, 35.0),
        ("Bi-2212 OP92 th=10.0d 94K (|w|<=35)", 3.1, 6.0, 10.5, 1.4, 35.0),
        ("Bi-2223 UD75 IP phi=3.3d 150K (|w|<=80)", 8.62, 7.756, 19.394, 6.0, 80.0),
    ]:
        sig = dE * FWHM_TO_SIG
        for allow_bg in (False, True):
            D1, G1, b_frac, rel_l2, dip_fit, dip_true = fit_free_1L_to_MRDP(D, G, Gs, sig, Wmax, allow_bg=allow_bg, n_half=100)
            tag = "free B>=0" if allow_bg else "B=0      "
            print(f"      {label:40s} [{tag}]: D_1L={D1:5.2f} (MRDP {D:4.2f}), G_1L={G1:5.2f} (G={G:4.2f}, Gtot={G+Gs:5.2f}), b={100*b_frac:4.1f}% | rel L2={100*rel_l2:4.2f}% | dip={100*dip_fit:4.1f}% vs {100*dip_true:4.1f}%")
            if allow_bg:
                assert rel_l2 < 0.065 and D1 > 1.8 * D

    # 6b. Reber 2012/2013 & Kanigel 2007 Bi-2212 Regime I reconciliation
    print("  6b. Bi-2212 Regime I Reconciliation (Reber 2012/2013 dE=4 meV & Kanigel 2007 dE=20 meV):")
    for label, D, G, Gs, dE in [
        ("Reber13 UD85 80K th=12d (Fig.2d-e)", 9.8, 6.9, 14.0, 4.0),
        ("Reber13 UD85 90K th=12d (Fig.2d-e)", 8.3, 11.9, 14.0, 4.0),
        ("Reber13 UD85 100K th=12d (Fig.2d-e)", 6.8, 16.5, 16.0, 4.0),
        ("Reber12 UD65 75K th=10d (D0=30.2)", 10.3, 12.3, 18.0, 4.0),
        ("Kanigel07 UD80 70K th=10d (G=5,Gs=15)", 12.0, 5.0, 15.0, 20.0),
        ("Kanigel07 UD80 90K th=10d (G=12,Gs=20)", 12.0, 12.0, 20.0, 20.0),
        ("Kanigel07 UD80 90K th=15d (G=12,Gs=20)", 17.5, 12.0, 20.0, 20.0),
        ("Kanigel07 UD80 90K th=15d (1L,G=12,Gs=0)", 17.5, 12.0, 0.0, 20.0),
        ("Kanigel07 UD80 115K th=15d (G=18,Gs=25)", 17.5, 18.0, 25.0, 20.0),
    ]:
        sig = dE * FWHM_TO_SIG
        dc = Dc_MRDP(G, Gs, sig)
        L0, wp = dip_depth_MRDP(D, G, Gs, sig, b_bg=0.0)
        Lb, _ = dip_depth_MRDP(D, G, Gs, sig, b_bg=0.3)
        dD = deltaD_sub(D, G, sig)
        print(f"      {label:41s}: Dc={dc:5.2f}, L={100*L0:5.2f}% (b=0.3: {100*Lb:5.2f}%), TDoS dD={100*dD:5.2f}%")

    # 6c. Ideta et al. Nat. Commun. 2025 Bi-2223 UD75 IP (150 K vs 200 K) + UD80 IP (96 K) — model-dependent illustration
    print("  6c. Ideta 2025 Bi-2223 UD75 IP (150K & 200K) & UD80 IP (96K) — Model-dependent illustration (nodal FWHM + assumed d-wave D0=70-80 meV):")
    def voigt_deconv_G(target_fwhm, sig):
        return brentq(
            lambda g: float(np.real(wofz((0.5 * target_fwhm + 1j * g) / (math.sqrt(2.0) * sig))))
            - 0.5 * float(np.real(wofz(1j * g / (math.sqrt(2.0) * sig)))),
            0.5, target_fwhm
        )

    for dE in (5.0, 6.0, 7.0):
        sig = dE * FWHM_TO_SIG
        Gtot_150 = voigt_deconv_G(55.0, sig)
        Gtot_200 = voigt_deconv_G(80.0, sig)
        Dc_1L_150 = Dc_1L(Gtot_150, sig)
        D_33 = 75.0 * math.sin(math.radians(6.6))
        D_50 = 75.0 * math.sin(math.radians(10.0))
        Gmax_c = brentq(lambda g: S_MRDP_curv0(D_33, g, Gtot_150 - g, sig), 0.5, Gtot_150)
        Gmax_L5 = brentq(lambda g: dip_depth_MRDP(D_33, g, Gtot_150 - g, sig)[0] - 0.05, 0.5, Gmax_c)
        Gmax_L10 = brentq(lambda g: dip_depth_MRDP(D_33, g, Gtot_150 - g, sig)[0] - 0.10, 0.5, Gmax_c)
        Gmin_200_c = brentq(lambda g: S_MRDP_curv0(D_50, g, Gtot_200 - g, sig), 1.0, Gtot_200)
        Gmin_200_L5 = brentq(lambda g: dip_depth_MRDP(D_50, g, Gtot_200 - g, sig)[0] - 0.05, 1.0, Gmin_200_c)
        G_pl = 0.6 * KB_MEV * 150.0
        L_pl_33, _ = dip_depth_MRDP(D_33, G_pl, Gtot_150 - G_pl, sig)
        L_pl_17, _ = dip_depth_MRDP(75.0 * math.sin(math.radians(3.4)), G_pl, Gtot_150 - G_pl, sig)
        print(f"      dE={dE:.1f} (sig={sig:.2f}): 150K Gtot={Gtot_150:.2f}, 1L(Gtot) Dc={Dc_1L_150:.2f} (phi_c={0.5*math.degrees(math.asin(Dc_1L_150/75.0)):.1f}d) | MRDP phi=3.3d: G<={Gmax_c:.2f}(L>0), <={Gmax_L5:.2f}(L>=5%), <={Gmax_L10:.2f}(L>=10%)")
        print(f"        Planckian G=0.6kBT={G_pl:.2f} meV -> L(3.3d)={100*L_pl_33:.1f}%, L(1.7d)={100*L_pl_17:.1f}% | 200K Gtot={Gtot_200:.2f}, merge phi=5.0d needs G>={Gmin_200_L5:.2f}(L<5%), >={Gmin_200_c:.2f}(L=0)")
        assert Dc_1L_150 > D_50
    sig6 = 6.0 * FWHM_TO_SIG
    Gtot6 = voigt_deconv_G(55.0, sig6)
    for D0_s in (70.0, 80.0):
        D33_s = D0_s * math.sin(math.radians(6.6))
        Gm10 = brentq(lambda g: dip_depth_MRDP(D33_s, g, Gtot6 - g, sig6)[0] - 0.10, 0.5, Gtot6 - 0.5)
        Gm5 = brentq(lambda g: dip_depth_MRDP(D33_s, g, Gtot6 - g, sig6)[0] - 0.05, 0.5, Gtot6 - 0.5)
        print(f"      Sensitivity D0={D0_s:.0f} meV (dE=6.0, phi=3.3d, D={D33_s:.2f}): G<={Gm5:.2f}(L>=5%), G<={Gm10:.2f}(L>=10%)")
    Gtot_96 = voigt_deconv_G(26.0, sig6)
    Dc_1L_96 = Dc_1L(Gtot_96, sig6)
    G_pl_96 = 0.6 * KB_MEV * 96.0
    Dc_MRDP_96 = Dc_MRDP(G_pl_96, Gtot_96 - G_pl_96, sig6)
    print(f"      UD80 IP 96K (nodal FWHM~26 -> Gtot={Gtot_96:.2f}): 1L(Gtot) Dc={Dc_1L_96:.2f} (> D(2.7d)=7.06), MRDP(G=0.6kBT={G_pl_96:.2f}) Dc={Dc_MRDP_96:.2f} (< D(1.5d)=3.93)")

    # 6d. Regime II Quantitative Upper Bounds & Full Threshold Sensitivity (Kondo 2013 D_MDC, Figs. 2 & 3, dE=10 meV)
    print("  6d. Regime II Quantitative Upper Bounds & Full Threshold Sensitivity (Kondo 2013 D_MDC, dE=10 meV):")
    kondo_cases = [
        ("Bi-2212 OP93 165K (raw dD_AN=0.22, FWHM sig=4.25)", 38.0, 0.220, 20.0, 10.0 * FWHM_TO_SIG),
        ("Bi-2212 OP93 165K (12K-corr dD_AN=0.20, 10-90% sig=3.90)", 38.0, 0.200, 20.0, 10.0 * EDGE1090_TO_SIG),
        ("Bi-2212 OP93 180K (12K-corr dD_AN=0.143, FWHM sig=4.25)", 38.0, 0.143, 20.0, 10.0 * FWHM_TO_SIG),
        ("Bi-2201 OP32 140K (raw dD_AN=0.16, FWHM sig=4.25)", 34.0, 0.160, 24.0, 10.0 * FWHM_TO_SIG),
        ("Bi-2201 OP32 140K (12K-corr dD_AN=0.144, 10-90% sig=3.90)", 34.0, 0.144, 24.0, 10.0 * EDGE1090_TO_SIG),
    ]
    for label, D0, dD_an, th_arc, sig_r in kondo_cases:
        G_an = invert_G_from_dD(dD_an, D0, sig_r)
        D_dw = D0 * math.sin(2.0 * math.radians(th_arc))
        dD_iso = deltaD_sub(D_dw, G_an, sig_r)
        dD_05 = deltaD_sub(D_dw, 0.5 * G_an, sig_r)
        print(f"      {label}:")
        print(f"        G_AN={G_an:.2f} meV, D_dwave({th_arc:.0f}d)={D_dw:.2f} meV -> pred dD(iso)={100*dD_iso:.2f}%, dD(0.5*G_AN)={100*dD_05:.2f}%")
        row_parts = []
        for eps in (0.02, 0.03, 0.05, 0.08):
            D_max = invert_D_from_dD(eps, G_an, sig_r)
            G_req = invert_G_from_dD(eps, D_dw, sig_r)
            row_parts.append(f"eps={100*eps:.0f}%: D<={D_max:.2f} ({100*D_max/D_dw:.1f}% D_d, G_arc/G_AN>={G_req/G_an:.2f})")
        print("        " + " | ".join(row_parts[:2]))
        print("        " + " | ".join(row_parts[2:]))

    print("      Full-range summary across ALL 5 Kondo (2013) cases:")
    for eps in (0.02, 0.03, 0.05, 0.08):
        pcts, grats, ratios = [], [], []
        for _, D0, dD_an, th_arc, sig_r in kondo_cases:
            G_an = invert_G_from_dD(dD_an, D0, sig_r)
            D_dw = D0 * math.sin(2.0 * math.radians(th_arc))
            dD_iso = deltaD_sub(D_dw, G_an, sig_r)
            D_max = invert_D_from_dD(eps, G_an, sig_r)
            G_req = invert_G_from_dD(eps, D_dw, sig_r)
            pcts.append(100.0 * D_max / D_dw)
            grats.append(G_req / G_an)
            ratios.append(dD_iso / eps)
        print(f"        eps={100*eps:.0f}%: dD_iso/eps = {min(ratios):.2f}x--{max(ratios):.2f}x | D_max/D_d = {min(pcts):.1f}%--{max(pcts):.1f}% | req G_arc/G_AN >= {min(grats):.2f}--{max(grats):.2f}")
        if eps == 0.03:
            assert abs(max(pcts) - 64.9) < 0.1 and abs(min(grats) - 1.55) < 0.01
        if eps == 0.05:
            assert abs(min(pcts) - 64.0) < 0.1 and abs(max(pcts) - 85.1) < 0.1

    sig_k13 = 10.0 * FWHM_TO_SIG
    pct_d0 = []
    for D0_chk in (34.0, 38.0, 42.0):
        G_chk = invert_G_from_dD(0.220, D0_chk, sig_k13)
        Ddw_chk = D0_chk * math.sin(2.0 * math.radians(20.0))
        pct_d0.append(100.0 * invert_D_from_dD(0.03, G_chk, sig_k13) / Ddw_chk)
    assert max(pct_d0) - min(pct_d0) < 0.1
    print(f"      Delta_0 sensitivity check (Bi-2212 OP93 165K, D0=34/38/42 meV): D_max(3%)/D_d = {pct_d0[0]:.2f}%, {pct_d0[1]:.2f}%, {pct_d0[2]:.2f}% (spread < 0.1 pp)")

    # -------------------------------------------------------------------------
    # SECTION 7: CONVERGENCE CHECKS
    # -------------------------------------------------------------------------
    print("\n[SECTION 7] Numerical Convergence Checks")
    dcs_conv = [Dc_MRDP(8.0, 19.5, 2.55, nsig=ns) for ns in (8.0, 12.0, 16.0)]
    assert abs(dcs_conv[1] - dcs_conv[2]) < 1e-12
    print(f"  7a. Integration window (8/12/16 sig_R) for Dc_MRDP: {dcs_conv[0]:.10f}, {dcs_conv[1]:.10f}, {dcs_conv[2]:.10f} (diff 12-16 = {abs(dcs_conv[1]-dcs_conv[2]):.2e})")
    etas_conv = [eta_1L_voigt(4.0, 2.0, 20.0 * FWHM_TO_SIG, free_sig=False, N=n)[0] for n in (5001, 20001, 40001)]
    diff_12 = abs(etas_conv[0] - etas_conv[1])
    diff_23 = abs(etas_conv[1] - etas_conv[2])
    assert diff_23 < 1e-7 and diff_23 < diff_12 / 10.0
    print(f"  7b. Parseval grid (N=5001/20001/40001) for eta_fix: {etas_conv[0]:.10f}, {etas_conv[1]:.10f}, {etas_conv[2]:.10f} (diff 20k-40k = {diff_23:.2e})")
    # Cross-check 100-pt Gauss-Hermite convolution vs scipy.integrate.quad on off-k_F MRDP and 1L
    max_gh_err = 0.0
    for w_chk in (-28.0, -10.0, 0.0, 10.0, 28.0):
        g_gh_1 = float(g_conv_gh(np.array([w_chk]), lambda u: A_MRDP_eps_vec(u, -10.0, 24.7, 15.0, 24.76), 200.0, sig_id)[0])
        g_q_1 = conv_FD_A(w_chk, lambda u: A_MRDP_eps(u, -10.0, 24.7, 15.0, 24.76), 200.0, sig_id, pts=(-24.7, 0.0, 24.7)) / conv_FD(w_chk, 200.0, sig_id)
        max_gh_err = max(max_gh_err, abs(g_gh_1 - g_q_1) / abs(g_q_1))
    assert max_gh_err < 1e-12
    print(f"  7c. 100-pt Gauss-Hermite vs adaptive quad for off-k_F MRDP g_conv: PASS (max rel err = {max_gh_err:.2e})")

    elapsed = time.time() - t0
    print("\n" + "=" * 88)
    print(f"ALL CHECKS PASSED CLEANLY in {elapsed:.2f} s.")
    print("=" * 88)


if __name__ == "__main__":
    main()
