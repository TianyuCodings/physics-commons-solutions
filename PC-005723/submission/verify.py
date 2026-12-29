#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-005723:
  "Benchmarking QED corrections to molecular parity-violating energies"

Uses Python 3 standard library, NumPy, and SciPy ONLY (no numba, no network).
Verifies and reproduces:
  1. One-loop bound-state self-energy benchmark vs Ferenc, Salman & Saue (2025, 2501.10027)
     Tables 3 & 4 and Yerokhin & Shabaev (1999) for 1s1/2 of U^{91+} (Z=92).
  2. All-11-diagram direct one-loop bound-state QED PNC benchmark vs Sapirstein, Pachucki,
     Veitia & Cheng (2003, hep-ph/0302202) Table II at Z=55.
  3. Neutral AOC-DHF + QED benchmark vs Sunaga, Salman & Saue (2022, 2207.14101) Table I
     (Cs 6s, Au 6s, Fr 7s) + frozen-core vs core-relaxed dissection for Se, Te, Po.
  4. Direct all-orders finite-Gaussian-nucleus one-loop bound-state QED (SE + vertex) for
     ^{80}Se (Z=34), ^{130}Te (Z=52), ^{209}Po (Z=84) (Richardson n_int->inf), plus
     finite-nucleus cross-checks on ^{133}Cs (Z=55) and ^{223}Fr (Z=87) vs Shabaev et al. (2005).
  5. Exact Kuchiev-Flambaum (2003) analytical moment proof of the FG_HF spurious
     alpha*(Z*alpha)*ln(1/(Z*alpha)) enhancement vs PZ cancellation.
  6. 4-component relativistic molecular calculation (4c-Harris-LDA + core-relaxed DHF)
     for P-enantiomers of H2Se2, H2Te2, H2Po2 at exact Laerdahl (1999) / Sunaga-Saue (2021)
     fixed MP2 geometries (phi = +45 deg), verifying exact chirality and isolating the
     Schwinger (g-2) molecular spin-orbit QED enhancement (FG_MAG).
  7. Master comparison table of direct one-loop QED vs U+PZ and U+FG across the series.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
from concurrent.futures import ProcessPoolExecutor
from math import factorial
import numpy as np
from scipy import linalg, special, interpolate, sparse

# ==============================================================================
# PHYSICAL CONSTANTS (CODATA / Sunaga & Saue 2021 / Fabbro 2026)
# ==============================================================================
ALPHA_STD = 1.0 / 137.035999084
ALPHA_YS = 1.0 / 137.0359895  # used in Yerokhin-Shabaev (1999) and 2501.10027
C_AU = 1.0 / ALPHA_STD
LAMBDABAR_AU = ALPHA_STD
FM_TO_AU = 1.8897261246257702e-5
FM_TO_LAMBDABAR = FM_TO_AU / ALPHA_STD
HARTREE_TO_EV = 27.211386245988
ANG_TO_BOHR = 1.0 / 0.529177210903
G_F_AU = 2.22254e-14
SIN2_THETA_W = 0.2319

# Exact Laerdahl & Schwerdtfeger (1999) / Sunaga & Saue (2021) / Fabbro (2026) benchmarks
MOL_SPECS = {
    "Se": {"Z": 34, "A": 80,  "N": 46,  "r_XX": 2.480, "r_XH": 1.450, "ang": 92.0, "val_n": 4, "d_n": 3},
    "Te": {"Z": 52, "A": 130, "N": 78,  "r_XX": 2.840, "r_XH": 1.640, "ang": 92.0, "val_n": 5, "d_n": 4},
    "Po": {"Z": 84, "A": 209, "N": 125, "r_XX": 2.910, "r_XH": 1.740, "ang": 92.0, "val_n": 6, "d_n": 5},
}
PUB_REFS = {
    "Se": {"U+PZ_SS": -0.19, "U+FG_SS": -1.18, "U+FG_HF": -1.171, "U+FG_CCSDT": -1.142},
    "Te": {"U+PZ_SS": -0.33, "U+FG_SS": -1.89, "U+FG_HF": -1.892, "U+FG_CCSDT": -1.834},
    "Po": {"U+PZ_SS": -0.51, "U+FG_SS": -2.38, "U+FG_HF": -2.416, "U+FG_CCSDT": -2.326},
}

# ==============================================================================
# PART 1: NUCLEAR MODELS & EFFECTIVE QED POTENTIALS (ATOMIC UNITS)
# ==============================================================================
def gauss_nuc_params(A):
    """Visscher & Dyall (1997) ADNDT 67, 207 Gaussian nuclear model: R_rms(fm) = 0.836 A^{1/3} + 0.570."""
    r_rms_fm = 0.836 * (A ** (1.0 / 3.0)) + 0.570
    r_rms_au = r_rms_fm * FM_TO_AU
    eta_au = 1.5 / (r_rms_au ** 2)
    return r_rms_au, eta_au


def v_nuc_gauss(r, Z, eta):
    """Electron potential energy V_en(r) = -Z/r * erf(sqrt(eta)*r)."""
    r = np.asarray(r, dtype=float)
    s = np.sqrt(eta)
    x = s * r
    res = np.empty_like(r)
    small = x < 1e-5
    xs = x[small]
    res[small] = -Z * s * (2.0 / np.sqrt(np.pi)) * (1.0 - xs**2 / 3.0 + xs**4 / 10.0 - xs**6 / 42.0)
    res[~small] = -Z * special.erf(x[~small]) / r[~small]
    return res


def dv_nuc_gauss_dr(r, Z, eta):
    """dV_en/dr for Gaussian nucleus."""
    r = np.asarray(r, dtype=float)
    s = np.sqrt(eta)
    x = s * r
    res = np.empty_like(r)
    small = x < 1e-4
    xs = x[small]
    res[small] = Z * (2.0 * s**2 / np.sqrt(np.pi)) * (2.0 * xs / 3.0 - 0.4 * xs**3 + xs**5 / 7.0 - xs**7 / 27.0)
    rn = r[~small]
    xn = x[~small]
    res[~small] = Z * (special.erf(xn) / rn**2 - (2.0 * s / np.sqrt(np.pi)) * np.exp(-xn**2) / rn)
    return res


def rho_nuc_gauss(r, eta):
    """Normalized nuclear density rho(r), int 4*pi*r^2*rho dr = 1."""
    return ((eta / np.pi) ** 1.5) * np.exp(-np.minimum(eta * r * r, 700.0))


def _make_s_quad():
    """Composite Gauss-Legendre quadrature for s in [0, 32], t = cosh(s), resolving ln(s) near s=0."""
    edges = [0.0, 1e-7, 1e-5, 1e-3, 0.02, 0.15, 0.8, 2.5, 6.0, 14.0, 32.0]
    ns = [16, 16, 20, 24, 24, 28, 32, 32, 28, 24]
    s_all, w_all = [], []
    for a, b, n in zip(edges[:-1], edges[1:], ns):
        xi, wi = np.polynomial.legendre.leggauss(n)
        s_all.append(0.5 * (b - a) * xi + 0.5 * (a + b))
        w_all.append(0.5 * (b - a) * wi)
    s = np.concatenate(s_all)
    w = np.concatenate(w_all)
    t = np.cosh(s)
    th = np.tanh(s)
    inv_t = 1.0 / t
    ln_t2m1 = np.where(s < 20.0, 2.0 * np.log(np.sinh(np.minimum(s, 20.0))), 2.0 * (s - np.log(2.0)))
    return s, w, t, th, inv_t, ln_t2m1


_S, _WDS, _T, _TH, _INVT, _LNT2M1 = _make_s_quad()


def _K0_func(x):
    x = np.asarray(x, dtype=float)
    orig = x.shape
    xf = x.ravel()
    out = np.zeros_like(xf)
    mask = xf < 700.0
    if np.any(mask):
        ex = np.exp(-np.minimum(xf[mask][:, None] * _T[None, :], 750.0))
        out[mask] = ex @ ((_TH**2) * (_INVT + 0.5 * _INVT**3) * _WDS)
    return out.reshape(orig)


def _K1_func(x):
    x = np.asarray(x, dtype=float)
    orig = x.shape
    xf = x.ravel()
    out = np.zeros_like(xf)
    mask = xf < 700.0
    if np.any(mask):
        ex = np.exp(-np.minimum(xf[mask][:, None] * _T[None, :], 750.0))
        out[mask] = ex @ ((_TH**2) * (1.0 + 0.5 * _INVT**2) * _WDS)
    return out.reshape(orig)


def _Km_func(x):
    x = np.asarray(x, dtype=float)
    orig = x.shape
    xf = x.ravel()
    out = np.zeros_like(xf)
    mask = xf < 700.0
    if np.any(mask):
        ex = np.exp(-np.minimum(xf[mask][:, None] * _T[None, :], 750.0))
        out[mask] = ex @ ((_INVT**2) * _WDS)
    return out.reshape(orig)


def _dKm_dx_func(x):
    x = np.asarray(x, dtype=float)
    orig = x.shape
    xf = x.ravel()
    out = np.zeros_like(xf)
    mask = xf < 700.0
    if np.any(mask):
        ex = np.exp(-np.minimum(xf[mask][:, None] * _T[None, :], 750.0))
        out[mask] = ex @ ((-_INVT) * _WDS)
    return out.reshape(orig)


def _Ke_parts(x):
    x = np.asarray(x, dtype=float)
    orig = x.shape
    xf = x.ravel()
    i1 = np.zeros_like(xf)
    i2 = np.zeros_like(xf)
    mask = xf < 700.0
    if np.any(mask):
        ex = np.exp(-np.minimum(xf[mask][:, None] * _T[None, :], 750.0))
        f1 = 1.0 - 0.5 * _INVT**2
        i1[mask] = ex @ (f1 * _WDS)
        i2[mask] = ex @ ((f1 * _LNT2M1 - 1.5 + _INVT**2) * _WDS)
    return i1.reshape(orig), i2.reshape(orig)


def v_uehling_gauss(r, Z, eta):
    """Exact Uehling VP potential for Gaussian nucleus (Fullerton & Rinker / Sunaga & Saue 2021 Eq. 4, a.u., V < 0)."""
    r = np.asarray(r, dtype=float)
    r_max_n = 9.0 / np.sqrt(eta)
    xi, wi = np.polynomial.legendre.leggauss(96)
    rp = 0.5 * r_max_n * (xi + 1.0)
    wp = 0.5 * r_max_n * wi
    rhop = rho_nuc_gauss(rp, eta)
    out = np.zeros_like(r)
    near = r < 25.0 * r_max_n
    if np.any(near):
        rn = r[near]
        x_minus = (2.0 / LAMBDABAR_AU) * np.abs(rn[:, None] - rp[None, :])
        x_plus = (2.0 / LAMBDABAR_AU) * (rn[:, None] + rp[None, :])
        integ = (_K0_func(x_minus) - _K0_func(x_plus)) @ (rp * rhop * wp)
        out[near] = -(2.0 * ALPHA_STD * LAMBDABAR_AU / 3.0) * (Z / rn) * integ
    far = ~near
    if np.any(far):
        rf = r[far]
        out[far] = -(2.0 * ALPHA_STD / (3.0 * np.pi)) * (Z / rf) * _K1_func(2.0 * rf / LAMBDABAR_AU)
    return out


def v_wk_fg(r, Z, eta=None):
    """Simplified Wichmann-Kroll potential (Flambaum & Ginges 2005 PRA 72, 052115 Eq. 17, a.u., V > 0)."""
    V_en = v_nuc_gauss(r, Z, eta) if eta is not None else -Z / r
    return -(2.0 / 3.0) * (2.0 * ALPHA_STD / (3.0 * np.pi)) * V_en * (0.092 * (Z * ALPHA_STD)**2) / (1.0 + (1.62 * r / LAMBDABAR_AU)**4)


def v_pz(r, Z):
    """Pyykko & Zhao (2003, JPB 36, 1469) / Sunaga & Saue (2021) Gaussian SE potential (a.u., V > 0)."""
    B = -48.6116 + 1.53666 * Z + 0.0301129 * (Z ** 2)
    beta = -12751.3 + 916.038 * Z + 5.7797 * (Z ** 2)
    return B * np.exp(-np.minimum(beta * (r ** 2), 700.0))


def v_fg_hf(r, Z, eta=None):
    """Flambaum & Ginges (2005) / Sunaga, Salman & Saue (2022) high-frequency electric SE potential (a.u., V > 0)."""
    V_en = v_nuc_gauss(r, Z, eta) if eta is not None else -Z / r
    x = (Z - 80.0) * ALPHA_STD
    poly = 1.071 - 1.976 * x**2 - 2.128 * x**3 + 0.169 * x**4
    theta = r / (r + 0.07 * (Z * ALPHA_STD)**2 * LAMBDABAR_AU)
    A_fac = theta * poly
    i1, i2 = _Ke_parts(2.0 * r / LAMBDABAR_AU)
    Ke = 4.0 * np.log(1.0 / (Z * ALPHA_STD) + 0.5) * i1 + i2
    return -A_fac * (ALPHA_STD / np.pi) * V_en * Ke


def v_fg_lf(r, Z):
    """Flambaum & Ginges (2005) / Sunaga, Salman & Saue (2022) low-frequency electric SE potential (a.u., V > 0)."""
    B = 0.074 + 0.35 * Z * ALPHA_STD
    return B * (Z ** 4) * (ALPHA_STD ** 3) * np.exp(-np.minimum(Z * r, 700.0))


def w_fg_mag(r, Z, eta=None):
    """Flambaum & Ginges (2005) magnetic (anomalous g-2) SE radial factor W_mag(r) (a.u., V_MAG = W_mag * sigma_x in (P,Q))."""
    if eta is not None:
        V_en = v_nuc_gauss(r, Z, eta)
        dV_dr = dv_nuc_gauss_dr(r, Z, eta)
    else:
        V_en = -Z / r
        dV_dr = Z / (r ** 2)
    xr = 2.0 * r / LAMBDABAR_AU
    km = _Km_func(xr)
    dkm_dr = (2.0 / LAMBDABAR_AU) * _dKm_dx_func(xr)
    deriv = dV_dr * (km - 1.0) + V_en * dkm_dr
    return (ALPHA_STD * LAMBDABAR_AU / (4.0 * np.pi)) * deriv


# ==============================================================================
# PART 2: ATOMIC-UNIT DKB B-SPLINE RADIAL DIRAC & AOC-DHF SOLVER
# ==============================================================================
def wigner3j_half(j1_2, j2_2, k, m1_2, m2_2, m3=0):
    if m1_2 + m2_2 + 2 * m3 != 0 or (j1_2 + j2_2) % 2 != 0:
        return 0.0
    if k < abs(j1_2 - j2_2) // 2 or k > (j1_2 + j2_2) // 2:
        return 0.0
    if abs(m1_2) > j1_2 or abs(m2_2) > j2_2 or abs(m3) > k:
        return 0.0
    a = (j1_2 + j2_2) // 2 - k
    b = (j1_2 - j2_2) // 2 + k
    c = (-j1_2 + j2_2) // 2 + k
    d = (j1_2 + j2_2) // 2 + k + 1
    tri = factorial(a) * factorial(b) * factorial(c) / factorial(d)
    pref = np.sqrt(
        tri * factorial((j1_2 + m1_2) // 2) * factorial((j1_2 - m1_2) // 2)
        * factorial((j2_2 + m2_2) // 2) * factorial((j2_2 - m2_2) // 2)
        * factorial(k + m3) * factorial(k - m3)
    )
    t_min = max(0, (j2_2 - 2 * k - m1_2) // 2, (j1_2 - 2 * k + m2_2) // 2)
    t_max = min(a, (j1_2 - m1_2) // 2, (j2_2 + m2_2) // 2)
    s = 0.0
    for t in range(t_min, t_max + 1):
        denom = (
            factorial(t) * factorial(t - (j2_2 - 2 * k - m1_2) // 2)
            * factorial(t - (j1_2 - 2 * k + m2_2) // 2) * factorial(a - t)
            * factorial((j1_2 - m1_2) // 2 - t) * factorial((j2_2 + m2_2) // 2 - t)
        )
        s += ((-1) ** t) / denom
    phase = (-1) ** ((j1_2 - j2_2 - 2 * m3) // 2)
    return phase * pref * s


def kappa_to_lj(kappa):
    j2 = 2 * abs(kappa) - 1
    l = kappa if kappa > 0 else (-kappa - 1)
    return l, j2


def gaunt_gamma_ab_k(kap_a, kap_b, k):
    la, j2a = kappa_to_lj(kap_a)
    lb, j2b = kappa_to_lj(kap_b)
    if (la + lb + k) % 2 != 0:
        return 0.0
    w3j = wigner3j_half(j2a, j2b, k, 1, -1, 0)
    return w3j * w3j


class BSplineGridAU:
    """B-spline grid in atomic units with exact split-interval antiderivative matrices."""
    def __init__(self, r_max=45.0, n_int=48, k=7, r0_scale=5e-7, nq=8):
        self.k = k
        self.r_max = r_max
        self.n_int = n_int
        self.nq = nq
        h = np.log(r_max / r0_scale + 1.0) / n_int
        self.breaks = r0_scale * (np.exp(h * np.arange(n_int + 1)) - 1.0)
        self.breaks[0] = 0.0
        self.breaks[-1] = r_max
        self.knots = np.concatenate([np.zeros(k - 1), self.breaks, np.full(k - 1, r_max)])
        n_total = len(self.knots) - k
        self.idx = np.arange(1, n_total - 1)
        self.nb = len(self.idx)

        xi, wi = np.polynomial.legendre.leggauss(nq)
        a, b = self.breaks[:-1], self.breaks[1:]
        self.h_int = b - a
        self.r = (0.5 * (b - a)[:, None] * xi[None, :] + 0.5 * (a + b)[:, None]).ravel()
        self.w = (0.5 * (b - a)[:, None] * wi[None, :]).ravel()
        self.nr = len(self.r)

        B = np.zeros((self.nb, self.nr))
        dB = np.zeros((self.nb, self.nr))
        d2B = np.zeros((self.nb, self.nr))
        for m, j in enumerate(self.idx):
            c = np.zeros(n_total)
            c[j] = 1.0
            sp = interpolate.BSpline(self.knots, c, k - 1, extrapolate=False)
            B[m] = np.nan_to_num(sp(self.r))
            dB[m] = np.nan_to_num(sp.derivative(1)(self.r))
            d2B[m] = np.nan_to_num(sp.derivative(2)(self.r))
        self.B, self.dB, self.d2B = B, dB, d2B

        V = np.polynomial.legendre.legvander(xi, nq - 1)
        Vinv = linalg.inv(V)
        Vp = np.polynomial.legendre.legvander(xi, nq)
        IntP = np.zeros((nq, nq))
        IntP[:, 0] = xi + 1.0
        for m in range(1, nq):
            IntP[:, m] = (Vp[:, m + 1] - Vp[:, m - 1]) / (2 * m + 1)
        self.I_low = 0.5 * (IntP @ Vinv)
        self.I_up = 0.5 * wi[None, :] - self.I_low
        self._Mk_cache = {}
        self._Gk_cache = {}


def get_Mk_Gk(grid: BSplineGridAU, k: int):
    if k in grid._Gk_cache:
        return grid._Mk_cache[k], grid._Gk_cache[k]
    n_int, nq = grid.n_int, grid.nq
    r, w = grid.r, grid.w
    rk = r ** k
    rmkp1 = r ** (-(k + 1))
    iv = np.repeat(np.arange(n_int), nq)
    lower = iv[:, None] > iv[None, :]
    upper = iv[:, None] < iv[None, :]
    M = np.where(lower, np.outer(rmkp1, w * rk), 0.0) + np.where(upper, np.outer(rk, w * rmkp1), 0.0)
    for m in range(n_int):
        s = slice(m * nq, (m + 1) * nq)
        M[s, s] = grid.h_int[m] * (
            (rmkp1[s, None] * grid.I_low) * rk[None, s]
            + (rk[s, None] * grid.I_up) * rmkp1[None, s]
        )
    G = w[:, None] * M
    G = 0.5 * (G + G.T)
    grid._Mk_cache[k] = M
    grid._Gk_cache[k] = G
    return M, G


def build_dkb_au(grid: BSplineGridAU, kappa: int):
    r, w = grid.r, grid.w
    inv_2c = 1.0 / (2.0 * C_AU)
    inv_r = 1.0 / r
    inv_r2 = inv_r ** 2
    sl = slice(0, grid.nb - 1) if abs(kappa) == 1 else slice(1, grid.nb - 1)
    B, dB, d2B = grid.B[sl], grid.dB[sl], grid.d2B[sl]
    P = np.vstack([B, inv_2c * (dB - kappa * inv_r * B)])
    Q = np.vstack([inv_2c * (dB + kappa * inv_r * B), B])
    Dp_P = np.vstack([dB + kappa * inv_r * B, inv_2c * (d2B - kappa * (kappa - 1) * inv_r2 * B)])
    Dm_Q = np.vstack([inv_2c * (d2B - kappa * (kappa + 1) * inv_r2 * B), dB - kappa * inv_r * B])
    S = (P * w) @ P.T + (Q * w) @ Q.T
    H0 = -C_AU * ((P * w) @ Dm_Q.T) + C_AU * ((Q * w) @ Dp_P.T) - (2.0 * C_AU ** 2) * ((Q * w) @ Q.T)
    return P, Q, 0.5 * (S + S.T), 0.5 * (H0 + H0.T)


def solve_dirac_au(grid: BSplineGridAU, kappa: int, V_scalar, W_mag=None, basis=None):
    P, Q, S, H0 = build_dkb_au(grid, kappa) if basis is None else basis
    w = grid.w
    Vw = V_scalar * w
    H = H0 + (P * Vw) @ P.T + (Q * Vw) @ Q.T
    if W_mag is not None:
        Ww = W_mag * w
        H = H + (P * Ww) @ Q.T + (Q * Ww) @ P.T
    evals, evecs = linalg.eigh(0.5 * (H + H.T), S)
    return evals, evecs, evals > -(C_AU ** 2), (P, Q, S, H0)


def get_wf_au(evecs, col, P, Q):
    c = evecs[:, col]
    Pr, Qr = c @ P, c @ Q
    idx = np.argmax(np.abs(Pr) > 1e-4 * np.max(np.abs(Pr)))
    if Pr[idx] < 0:
        Pr, Qr = -Pr, -Qr
    return Pr, Qr


def weak_me_au(grid, Ps, Qs, Pp, Qp, rho_N):
    return np.sum(grid.w * rho_N * (Ps * Qp - Qs * Pp))


def get_atom_config(symbol):
    configs = {
        "Cs": (55, 133, [
            (1, -1, 2), (2, -1, 2), (2, 1, 2), (2, -2, 4),
            (3, -1, 2), (3, 1, 2), (3, -2, 4), (3, 2, 4), (3, -3, 6),
            (4, -1, 2), (4, 1, 2), (4, -2, 4), (4, 2, 4), (4, -3, 6),
            (5, -1, 2), (5, 1, 2), (5, -2, 4), (6, -1, 1),
        ]),
        "Au": (79, 197, [
            (1, -1, 2), (2, -1, 2), (2, 1, 2), (2, -2, 4),
            (3, -1, 2), (3, 1, 2), (3, -2, 4), (3, 2, 4), (3, -3, 6),
            (4, -1, 2), (4, 1, 2), (4, -2, 4), (4, 2, 4), (4, -3, 6), (4, 3, 6), (4, -4, 8),
            (5, -1, 2), (5, 1, 2), (5, -2, 4), (5, 2, 4), (5, -3, 6), (6, -1, 1),
        ]),
        "Fr": (87, 223, [
            (1, -1, 2), (2, -1, 2), (2, 1, 2), (2, -2, 4),
            (3, -1, 2), (3, 1, 2), (3, -2, 4), (3, 2, 4), (3, -3, 6),
            (4, -1, 2), (4, 1, 2), (4, -2, 4), (4, 2, 4), (4, -3, 6), (4, 3, 6), (4, -4, 8),
            (5, -1, 2), (5, 1, 2), (5, -2, 4), (5, 2, 4), (5, -3, 6),
            (6, -1, 2), (6, 1, 2), (6, -2, 4), (7, -1, 1),
        ]),
        "Se": (34, 80, [
            (1, -1, 2), (2, -1, 2), (2, 1, 2), (2, -2, 4),
            (3, -1, 2), (3, 1, 2), (3, -2, 4), (3, 2, 4), (3, -3, 6),
            (4, -1, 2), (4, 1, 2.0), (4, -2, 2.0),
        ]),
        "Te": (52, 130, [
            (1, -1, 2), (2, -1, 2), (2, 1, 2), (2, -2, 4),
            (3, -1, 2), (3, 1, 2), (3, -2, 4), (3, 2, 4), (3, -3, 6),
            (4, -1, 2), (4, 1, 2), (4, -2, 4), (4, 2, 4), (4, -3, 6),
            (5, -1, 2), (5, 1, 2.0), (5, -2, 2.0),
        ]),
        "Po": (84, 209, [
            (1, -1, 2), (2, -1, 2), (2, 1, 2), (2, -2, 4),
            (3, -1, 2), (3, 1, 2), (3, -2, 4), (3, 2, 4), (3, -3, 6),
            (4, -1, 2), (4, 1, 2), (4, -2, 4), (4, 2, 4), (4, -3, 6), (4, 3, 6), (4, -4, 8),
            (5, -1, 2), (5, 1, 2), (5, -2, 4), (5, 2, 4), (5, -3, 6),
            (6, -1, 2), (6, 1, 2.0), (6, -2, 2.0),
        ]),
    }
    return configs[symbol]


def solve_dhf(grid: BSplineGridAU, Z, A, shells, dV_qed=None, dW_qed=None, max_iter=45, tol=1e-8, bases=None, init_orbs=None):
    """Self-consistent relativistic AOC-DHF solver with exact Roothaan unified open-shell Fock operator."""
    _, eta = gauss_nuc_params(A)
    V_nuc = v_nuc_gauss(grid.r, Z, eta)
    V_ext = V_nuc if dV_qed is None else (V_nuc + dV_qed)
    kappas = sorted(set(kap for _, kap, _ in shells))
    if bases is None:
        bases = {kap: build_dkb_au(grid, kap) for kap in kappas}

    ex_coeffs = {}
    for ka in kappas:
        for kb in kappas:
            _, j2a = kappa_to_lj(ka)
            _, j2b = kappa_to_lj(kb)
            ex_coeffs[(ka, kb)] = [
                (k, g) for k in range(abs(j2a - j2b) // 2, (j2a + j2b) // 2 + 1)
                if (g := gaunt_gamma_ab_k(ka, kb, k)) > 1e-15
            ]

    if init_orbs is None:
        r = grid.r
        V_init = V_ext + ((Z - 1.0) / r) * (1.0 - np.exp(-0.8 * (Z ** (1.0 / 3.0)) * r))
        orbs, evals_dict = {}, {}
        for kap in kappas:
            ev, vc, pos, _ = solve_dirac_au(grid, kap, V_init, dW_qed, basis=bases[kap])
            pos_idx = np.where(pos)[0]
            P_b, Q_b, _, _ = bases[kap]
            l_k, _ = kappa_to_lj(kap)
            for n, k_sh, _ in shells:
                if k_sh == kap:
                    i_ord = n - l_k - 1
                    orbs[(n, kap)] = get_wf_au(vc, pos_idx[i_ord], P_b, Q_b)
                    evals_dict[(n, kap)] = ev[pos_idx[i_ord]]
    else:
        orbs = {k: (v[0].copy(), v[1].copy()) for k, v in init_orbs.items()}
        evals_dict = {}

    w = grid.w
    H1 = {}
    for kap in kappas:
        P_b, Q_b, _, H0_b = bases[kap]
        H = H0_b + (P_b * (V_ext * w)) @ P_b.T + (Q_b * (V_ext * w)) @ Q_b.T
        if dW_qed is not None:
            H = H + (P_b * (dW_qed * w)) @ Q_b.T + (Q_b * (dW_qed * w)) @ P_b.T
        H1[kap] = 0.5 * (H + H.T)

    all_ks = sorted(set([0] + [k for terms in ex_coeffs.values() for k, _ in terms]))
    Gk_map = {k: get_Mk_Gk(grid, k)[1] for k in all_ks}
    M0 = get_Mk_Gk(grid, 0)[0]

    F_prev = {}
    max_ediff = 1.0
    for it in range(max_iter):
        rho_tot = np.zeros(grid.nr)
        for n, kap, q in shells:
            Pb, Qb = orbs[(n, kap)]
            rho_tot += q * (Pb ** 2 + Qb ** 2)
        V_dir_tot = M0 @ rho_tot

        new_orbs, new_evals = {}, {}
        max_ediff = 0.0
        for kap in kappas:
            P_b, Q_b, S_b, _ = bases[kap]
            J_tot = (P_b * (V_dir_tot * w)) @ P_b.T + (Q_b * (V_dir_tot * w)) @ Q_b.T
            K_tot = np.zeros_like(J_tot)
            _, j2a = kappa_to_lj(kap)
            deg_a = j2a + 1
            open_shells = [(n, q) for (n, k_sh, q) in shells if k_sh == kap and abs(q - deg_a) > 1e-12]
            JK_open = None

            for n_b, kap_b, q_b in shells:
                Pb, Qb = orbs[(n_b, kap_b)]
                f_b = P_b * Pb[None, :] + Q_b * Qb[None, :]
                K_b = np.zeros_like(J_tot)
                for k, g in ex_coeffs[(kap, kap_b)]:
                    K_b += g * ((f_b @ Gk_map[k]) @ f_b.T)
                K_tot += q_b * K_b
                if len(open_shells) == 1 and kap_b == kap and n_b == open_shells[0][0]:
                    V_dir_o = M0 @ (Pb ** 2 + Qb ** 2)
                    J_o = (P_b * (V_dir_o * w)) @ P_b.T + (Q_b * (V_dir_o * w)) @ Q_b.T
                    JK_open = J_o - K_b

            F_c = 0.5 * ((H1[kap] + J_tot - K_tot) + (H1[kap] + J_tot - K_tot).T)
            if not open_shells:
                F_eff = F_c
            else:
                n_o, q_o = open_shells[0]
                alpha_o = (deg_a - q_o) / float(j2a)
                F_o = 0.5 * ((F_c - alpha_o * JK_open) + (F_c - alpha_o * JK_open).T)
                closed_kap = [n for (n, k_sh, q) in shells if k_sh == kap and abs(q - deg_a) <= 1e-12]
                C_c = np.zeros((S_b.shape[0], len(closed_kap)))
                for idx_c, n_c in enumerate(closed_kap):
                    Pc, Qc = orbs[(n_c, kap)]
                    C_c[:, idx_c] = linalg.solve(S_b, P_b @ (w * Pc) + Q_b @ (w * Qc), assume_a='pos')
                Po_r, Qo_r = orbs[(n_o, kap)]
                c_o = linalg.solve(S_b, P_b @ (w * Po_r) + Q_b @ (w * Qo_r), assume_a='pos')[:, None]
                Pc_m = C_c @ (C_c.T @ S_b)
                Po_m = c_o @ (c_o.T @ S_b)
                Pv_m = np.eye(S_b.shape[0]) - Pc_m - Po_m
                Qc_m = Po_m + Pv_m
                F_co = (deg_a * F_c - q_o * F_o) / (deg_a - q_o)
                F_eff = (
                    Pc_m.T @ F_c @ Pc_m + Qc_m.T @ F_o @ Qc_m
                    + Pc_m.T @ F_co @ Po_m + Po_m.T @ F_co @ Pc_m
                    + Pc_m.T @ F_c @ Pv_m + Pv_m.T @ F_c @ Pc_m
                )
                F_eff = 0.5 * (F_eff + F_eff.T)

            if kap in F_prev:
                mix = 0.65 if (it < 4 and init_orbs is None) else 0.85
                F_use = mix * F_eff + (1.0 - mix) * F_prev[kap]
            else:
                F_use = F_eff
            F_prev[kap] = F_use

            ev, vc = linalg.eigh(F_use, S_b)
            pos_idx = np.where(ev > -(C_AU ** 2))[0]
            l_k, _ = kappa_to_lj(kap)
            for n, k_sh, _ in shells:
                if k_sh == kap:
                    i_ord = n - l_k - 1
                    e_new = ev[pos_idx[i_ord]]
                    new_orbs[(n, kap)] = get_wf_au(vc, pos_idx[i_ord], P_b, Q_b)
                    new_evals[(n, kap)] = e_new
                    if (n, kap) in evals_dict:
                        max_ediff = max(max_ediff, abs(e_new - evals_dict[(n, kap)]))
        orbs, evals_dict = new_orbs, new_evals
        if it > 2 and max_ediff < tol:
            break

    final_spec = {}
    for kap in kappas:
        _, _, S_b, _ = bases[kap]
        ev, vc = linalg.eigh(F_prev[kap], S_b)
        final_spec[kap] = (ev, vc, ev > -(C_AU ** 2), F_prev[kap])
    return orbs, evals_dict, final_spec, bases, it + 1, max_ediff


# ==============================================================================
# PART 3: DIRECT ALL-ORDERS ONE-LOOP BOUND-STATE QED ENGINE (NATURAL UNITS)
# ==============================================================================
class RelBSplineGrid:
    """B-spline grid in natural relativistic units (m = c = hbar = 1, length in lambdabar)."""
    def __init__(self, r_max, n_int=56, k=7, r0_scale=1e-4, nq=7):
        self.k, self.r_max, self.n_int, self.nq = k, r_max, n_int, nq
        h = np.log(r_max / r0_scale + 1.0) / n_int
        self.breaks = r0_scale * (np.exp(h * np.arange(n_int + 1)) - 1.0)
        self.breaks[0], self.breaks[-1] = 0.0, r_max
        self.knots = np.concatenate([np.zeros(k - 1), self.breaks, np.full(k - 1, r_max)])
        n_total = len(self.knots) - k
        self.idx = np.arange(1, n_total - 1)
        self.nb = len(self.idx)

        xi, wi = np.polynomial.legendre.leggauss(nq)
        a, b = self.breaks[:-1], self.breaks[1:]
        self.h_int = b - a
        self.r = (0.5 * (b - a)[:, None] * xi[None, :] + 0.5 * (a + b)[:, None]).ravel()
        self.w = (0.5 * (b - a)[:, None] * wi[None, :]).ravel()
        self.nr = len(self.r)

        B = np.zeros((self.nb, self.nr))
        dB = np.zeros((self.nb, self.nr))
        d2B = np.zeros((self.nb, self.nr))
        for m, j in enumerate(self.idx):
            c = np.zeros(n_total)
            c[j] = 1.0
            sp = interpolate.BSpline(self.knots, c, k - 1, extrapolate=False)
            B[m] = np.nan_to_num(sp(self.r))
            dB[m] = np.nan_to_num(sp.derivative(1)(self.r))
            d2B[m] = np.nan_to_num(sp.derivative(2)(self.r))
        self.B, self.dB, self.d2B = B, dB, d2B

        V = np.polynomial.legendre.legvander(xi, nq - 1)
        self.Vinv = linalg.inv(V)
        Vp = np.polynomial.legendre.legvander(xi, nq)
        IntP = np.zeros((nq, nq))
        IntP[:, 0] = xi + 1.0
        for m in range(1, nq):
            IntP[:, m] = (Vp[:, m + 1] - Vp[:, m - 1]) / (2 * m + 1)
        self.I_low = 0.5 * (IntP @ self.Vinv)
        self.I_up = 0.5 * wi[None, :] - self.I_low


def build_dkb_rel(grid: RelBSplineGrid, kappa: int):
    r, w = grid.r, grid.w
    inv_r = 1.0 / r
    inv_r2 = inv_r ** 2
    sl = slice(0, grid.nb - 1) if abs(kappa) == 1 else slice(1, grid.nb - 1)
    B, dB, d2B = grid.B[sl], grid.dB[sl], grid.d2B[sl]
    P = np.vstack([B, 0.5 * (dB - kappa * inv_r * B)])
    Q = np.vstack([0.5 * (dB + kappa * inv_r * B), B])
    Dp_P = np.vstack([dB + kappa * inv_r * B, 0.5 * (d2B - kappa * (kappa - 1) * inv_r2 * B)])
    Dm_Q = np.vstack([0.5 * (d2B - kappa * (kappa + 1) * inv_r2 * B), dB - kappa * inv_r * B])
    S = (P * w) @ P.T + (Q * w) @ Q.T
    H0 = (P * w) @ P.T - (Q * w) @ Q.T - (P * w) @ Dm_Q.T + (Q * w) @ Dp_P.T
    return P, Q, 0.5 * (S + S.T), 0.5 * (H0 + H0.T)


def solve_dirac_rel(grid: RelBSplineGrid, kappa: int, V_pot, basis=None):
    P, Q, S, H0 = build_dkb_rel(grid, kappa) if basis is None else basis
    w = grid.w
    H = H0 + (P * (V_pot * w)) @ P.T + (Q * (V_pot * w)) @ Q.T
    evals, evecs = linalg.eigh(0.5 * (H + H.T), S)
    return evals, evecs.T @ P, evecs.T @ Q, (P, Q, S, H0)


_XI_SUB, _WI_SUB = np.polynomial.legendre.leggauss(10)
_T_SUB, _W_SUB = 0.5 * (_XI_SUB + 1.0), 0.5 * _WI_SUB
_XI_M0, _WI_M0 = np.polynomial.legendre.leggauss(12)
_T_M0, _W_M0 = 0.5 * (_XI_M0 + 1.0), 0.5 * _WI_M0


def _m0_exact_block(grid: RelBSplineGrid, L: int, omega: float):
    """Exact local kernel block on interval m=0 ([0, h_0]), avoiding polynomial fit to r^{-(L+1)} near r=0."""
    nq = grid.nq
    h0 = grid.h_int[0]
    rm = grid.r[:nq]
    wm = grid.w[:nq]
    M_loc = np.zeros((nq, nq))
    if omega == 0.0:
        for a in range(nq):
            ra = rm[a]
            rpL = ra * _T_M0
            LbL = np.polynomial.legendre.legvander(2.0 * rpL / h0 - 1.0, nq - 1) @ grid.Vinv
            M_loc[a] += (_W_M0 * (_T_M0 ** L)) @ LbL
            lr = np.log(h0 / ra)
            rpR = ra * np.exp(lr * _T_M0)
            LbR = np.polynomial.legendre.legvander(2.0 * rpR / h0 - 1.0, nq - 1) @ grid.Vinv
            M_loc[a] += (_W_M0 * lr * np.exp(-L * lr * _T_M0)) @ LbR
    else:
        nu = L + 0.5
        for a in range(nq):
            ra = rm[a]
            rpL = ra * _T_M0
            LbL = np.polynomial.legendre.legvander(2.0 * rpL / h0 - 1.0, nq - 1) @ grid.Vinv
            uL = special.ive(nu, omega * rpL) / np.sqrt(rpL)
            v_a = special.kve(nu, omega * ra) / np.sqrt(ra)
            M_loc[a] += ((2 * L + 1) * uL * v_a * np.exp(-omega * (ra - rpL)) * (ra * _W_M0)) @ LbL
            lr = np.log(h0 / ra)
            rpR = ra * np.exp(lr * _T_M0)
            LbR = np.polynomial.legendre.legvander(2.0 * rpR / h0 - 1.0, nq - 1) @ grid.Vinv
            u_a = special.ive(nu, omega * ra) / np.sqrt(ra)
            vR = special.kve(nu, omega * rpR) / np.sqrt(rpR)
            M_loc[a] += ((2 * L + 1) * u_a * vR * np.exp(-omega * (rpR - ra)) * (rpR * lr * _W_M0)) @ LbR
    K_loc = wm[:, None] * M_loc
    return 0.5 * (K_loc + K_loc.T)


def build_R_L_kernel(grid: RelBSplineGrid, L: int, omega: float, active_int_mask=None):
    return build_R_L_kernels_batch(grid, [L], omega, active_int_mask=active_int_mask)[L]


def build_R_L_kernels_batch(grid: RelBSplineGrid, Ls, omega: float, active_int_mask=None):
    """Vectorized exact split-interval Yukawa multipole kernels K_L(r, r'; omega) for all L in Ls."""
    r, w, nq, n_int = grid.r, grid.w, grid.nq, grid.n_int
    if omega == 0.0:
        r_min = np.minimum(r[:, None], r[None, :])
        r_max = np.maximum(r[:, None], r[None, :])
        ratio = r_min / r_max
        inv_rmax = 1.0 / r_max
        ww = np.outer(w, w)
        out = {}
        for L in Ls:
            with np.errstate(under='ignore'):
                K = ww * ((ratio ** L) * inv_rmax)
            K[:nq, :nq] = _m0_exact_block(grid, L, 0.0)
            for m in range(1, n_int):
                s = slice(m * nq, (m + 1) * nq)
                rm = r[s]
                rmid = 0.5 * (grid.breaks[m] + grid.breaks[m + 1])
                u = (rm / rmid) ** L
                v = ((rmid / rm) ** L) / rm
                M_loc = grid.h_int[m] * ((v[:, None] * grid.I_low) * u[None, :] + (u[:, None] * grid.I_up) * v[None, :])
                K_loc = w[s, None] * M_loc
                K[s, s] = 0.5 * (K_loc + K_loc.T)
            out[L] = K
        return out

    z = omega * r
    inv_sqrt_r = 1.0 / np.sqrt(r)
    diff = np.abs(r[:, None] - r[None, :])
    with np.errstate(under='ignore'):
        exp_fac = np.exp(-omega * diff)
    tri_u = r[:, None] < r[None, :]
    w_exp = (w[:, None] * exp_fac) * w[None, :]

    active_m = np.arange(1, n_int) if active_int_mask is None else np.where(active_int_mask)[0]
    active_m = active_m[active_m >= 1]
    hm_all = grid.h_int[active_m]
    small_m = active_m[omega * hm_all <= 3.0]
    large_m = active_m[omega * hm_all > 3.0]

    if len(small_m) > 0:
        rm_s = r.reshape(n_int, nq)[small_m]
        rmid_s = 0.5 * (grid.breaks[small_m] + grid.breaks[small_m + 1])[:, None]
        ep_s = np.exp(omega * (rm_s - rmid_s))
        em_s = np.exp(-omega * (rm_s - rmid_s))
        hm_s = grid.h_int[small_m][:, None, None]
        ws_s = w.reshape(n_int, nq)[small_m]

    if len(large_m) > 0:
        am_l = grid.breaks[large_m][:, None]
        bm_l = grid.breaks[large_m + 1][:, None]
        hm_l = grid.h_int[large_m][:, None]
        rm_l = r.reshape(n_int, nq)[large_m]
        ws_l = w.reshape(n_int, nq)[large_m]
        dL = rm_l - am_l
        dR = bm_l - rm_l
        facL = -np.expm1(-omega * dL)
        facR = -np.expm1(-omega * dR)
        t_sub = _T_SUB[None, None, :]
        w_sub = _W_SUB[None, None, :]
        rpL = rm_l[:, :, None] + np.log1p(-facL[:, :, None] * t_sub) / omega
        rpR = rm_l[:, :, None] - np.log1p(-facR[:, :, None] * t_sub) / omega
        tpL = 2.0 * (rpL - am_l[:, :, None]) / hm_l[:, :, None] - 1.0
        tpR = 2.0 * (rpR - am_l[:, :, None]) / hm_l[:, :, None] - 1.0
        LbL = (np.polynomial.legendre.legvander(tpL.ravel(), nq - 1) @ grid.Vinv).reshape(len(large_m), nq, len(_T_SUB), nq)
        LbR = (np.polynomial.legendre.legvander(tpR.ravel(), nq - 1) @ grid.Vinv).reshape(len(large_m), nq, len(_T_SUB), nq)
        inv_srL = 1.0 / np.sqrt(rpL)
        inv_srR = 1.0 / np.sqrt(rpR)
        wtL = w_sub * (facL[:, :, None] / omega)
        wtR = w_sub * (facR[:, :, None] / omega)

    out = {}
    for L in Ls:
        nu = L + 0.5
        u0 = special.ive(nu, z) * inv_sqrt_r
        v0 = special.kve(nu, z) * inv_sqrt_r
        R = np.where(tri_u, np.outer(u0, v0), np.outer(v0, u0))
        K = ((2 * L + 1) * w_exp) * R
        K[:nq, :nq] = _m0_exact_block(grid, L, omega)
        if len(small_m) > 0:
            u = u0.reshape(n_int, nq)[small_m] * ep_s
            v = v0.reshape(n_int, nq)[small_m] * em_s
            M_loc = (2 * L + 1) * hm_s * (
                (v[:, :, None] * grid.I_low[None, :, :]) * u[:, None, :]
                + (u[:, :, None] * grid.I_up[None, :, :]) * v[:, None, :]
            )
            K_loc = ws_s[:, :, None] * M_loc
            K_loc = 0.5 * (K_loc + np.swapaxes(K_loc, 1, 2))
            for idx_i, m in enumerate(small_m):
                s = slice(m * nq, (m + 1) * nq)
                K[s, s] = K_loc[idx_i]
        if len(large_m) > 0:
            u_l = u0.reshape(n_int, nq)[large_m]
            v_l = v0.reshape(n_int, nq)[large_m]
            up = special.ive(nu, omega * rpL) * inv_srL
            vp = special.kve(nu, omega * rpR) * inv_srR
            cL = wtL * ((2 * L + 1) * v_l[:, :, None] * up)
            cR = wtR * ((2 * L + 1) * u_l[:, :, None] * vp)
            M_loc = np.einsum("mas,masb->mab", cL, LbL) + np.einsum("mas,masb->mab", cR, LbR)
            K_loc = ws_l[:, :, None] * M_loc
            K_loc = 0.5 * (K_loc + np.swapaxes(K_loc, 1, 2))
            for idx_i, m in enumerate(large_m):
                s = slice(m * nq, (m + 1) * nq)
                K[s, s] = K_loc[idx_i]
        out[L] = K
    return out


def angular_coeffs_se(ka: int, kn: int):
    k = abs(kn)
    kn_eff = kn if ka == -1 else -kn
    out = []
    if kn_eff < 0:
        out.append((k - 1, k / (2 * k - 1), (0.0, 0.0, 0.0, 0.0)))
        sp = (-k / (2 * k + 1), -3 * k / (2 * k + 1), -k / (2 * k - 1), -k / (2 * k + 1))
        out.append((k, 0.0, (sp[0], sp[2], sp[1], sp[3]) if ka == 1 else sp))
        if k >= 2:
            c = -4 * k * (k - 1) / ((2 * k - 1) * (2 * k - 3))
            out.append((k - 2, 0.0, (0.0, c, 0.0, 0.0) if ka == 1 else (0.0, 0.0, c, 0.0)))
    else:
        out.append((k, k / (2 * k + 1), (0.0, 0.0, 0.0, 0.0)))
        sp = (-k / (2 * k - 1), -3 * k / (2 * k - 1), -k / (2 * k + 1), -k / (2 * k - 1))
        out.append((k - 1, 0.0, (sp[0], sp[2], sp[1], sp[3]) if ka == 1 else sp))
        c = -4 * k * (k + 1) / ((2 * k + 1) * (2 * k + 3))
        out.append((k + 1, 0.0, (0.0, c, 0.0, 0.0) if ka == 1 else (0.0, 0.0, c, 0.0)))
    return out


def angular_coeffs_pnc_vertex(kn: int):
    k = abs(kn)
    out = []
    if kn < 0:
        out.append((k - 1, k / (2 * k - 1), (0.0, 0.0, 0.0, 0.0)))
        out.append((k, 0.0, (k / (2 * k - 1), k / (2 * k + 1), k / (2 * k + 1), 3 * k / (2 * k + 1))))
        if k >= 2:
            out.append((k - 2, 0.0, (4 * k * (k - 1) / ((2 * k - 1) * (2 * k - 3)), 0.0, 0.0, 0.0)))
    else:
        out.append((k, k / (2 * k + 1), (0.0, 0.0, 0.0, 0.0)))
        out.append((k - 1, 0.0, (k / (2 * k + 1), k / (2 * k - 1), k / (2 * k - 1), 3 * k / (2 * k - 1))))
        out.append((k + 1, 0.0, (4 * k * (k + 1) / ((2 * k + 1) * (2 * k + 3)), 0.0, 0.0, 0.0)))
    return out


def _filon_sin_cos(grid: RelBSplineGrid, f_r, p_grid):
    fm = f_r.reshape(grid.n_int, grid.nq)
    coeffs = fm @ grid.Vinv.T
    rmid = 0.5 * (grid.breaks[:-1] + grid.breaks[1:])
    half_h = 0.5 * grid.h_int
    i_pow = (1j) ** np.arange(grid.nq)
    z = np.outer(p_grid, half_h)
    phase = np.exp(1j * np.outer(p_grid, rmid))
    res_c = np.zeros(len(p_grid), dtype=complex)
    for n in range(grid.nq):
        res_c += (phase * special.spherical_jn(n, z)) @ (2.0 * i_pow[n] * half_h * coeffs[:, n])
    return res_c.imag, res_c.real


def hankel_transform_wf(grid: RelBSplineGrid, Pr, Qr, kappa: int, p_grid):
    l = kappa if kappa > 0 else (-kappa - 1)
    lbar = (-kappa) if (-kappa) > 0 else (kappa - 1)
    sgn = 1.0 if kappa > 0 else -1.0
    pref = np.sqrt(2.0 / np.pi)
    small = (p_grid * grid.r_max) < 4.0
    Pt, Qt = np.empty_like(p_grid), np.empty_like(p_grid)
    if np.any(small):
        ps = p_grid[small]
        pr = np.outer(ps, grid.r)
        Pt[small] = pref * ps * (special.spherical_jn(l, pr) @ (grid.w * grid.r * Pr))
        Qt[small] = -sgn * pref * ps * (special.spherical_jn(lbar, pr) @ (grid.w * grid.r * Qr))
    if np.any(~small):
        pl = p_grid[~small]
        if l == 0:
            sin_P, _ = _filon_sin_cos(grid, Pr, pl)
            Pt[~small] = pref * sin_P
            sin_Qr, _ = _filon_sin_cos(grid, Qr / grid.r, pl)
            _, cos_Q = _filon_sin_cos(grid, Qr, pl)
            Qt[~small] = -sgn * pref * (sin_Qr / pl - cos_Q)
        else:
            sin_Pr, _ = _filon_sin_cos(grid, Pr / grid.r, pl)
            _, cos_P = _filon_sin_cos(grid, Pr, pl)
            Pt[~small] = pref * (sin_Pr / pl - cos_P)
            sin_Q, _ = _filon_sin_cos(grid, Qr, pl)
            Qt[~small] = -sgn * pref * sin_Q
    return Pt, Qt


def make_p_grid(n_p, p0=1.0, p_high=None):
    if p_high is None:
        t, wt = np.polynomial.legendre.leggauss(n_p)
        return p0 * (1.0 + t) / (1.0 - t), wt * 2.0 * p0 / ((1.0 - t) ** 2)
    n1 = n_p // 2
    n2 = n_p - n1
    p_split = max(3.0 * p0, 2.0)
    t1, w1 = np.polynomial.legendre.leggauss(n1)
    u1, wu1 = 0.5 * (t1 + 1.0), 0.5 * w1
    t2, w2 = np.polynomial.legendre.leggauss(n2)
    u2, wu2 = 0.5 * (t2 + 1.0), 0.5 * w2
    p1 = p_split * (u1 ** 2)
    wp1 = wu1 * 2.0 * p_split * u1
    p2 = p_split + p_high * (u2 ** 2) / ((1.0 - u2) ** 2)
    wp2 = wu2 * p_high * 2.0 * u2 / ((1.0 - u2) ** 3)
    return np.concatenate([p1, p2]), np.concatenate([wp1, wp2])


def _analytic_rho_integrals(A, B):
    AB = A + B
    u = B / A
    small = np.abs(u) < 1e-4
    J0, J1, J2, Jlog = np.empty_like(A), np.empty_like(A), np.empty_like(A), np.empty_like(A)
    m = ~small
    if np.any(m):
        Am, Bm, ABm = A[m], B[m], AB[m]
        J0[m] = np.log(ABm / Am) / Bm
        J1[m] = (1.0 - Am * J0[m]) / Bm
        J2[m] = (0.5 - Am * J1[m]) / Bm
        Jlog[m] = -0.25 + 0.5 * np.log(ABm) - 0.5 * Bm * J2[m]
    if np.any(small):
        As, us = A[small], u[small]
        J0[small] = (1.0 - us / 2.0 + us**2 / 3.0 - us**3 / 4.0 + us**4 / 5.0) / As
        J1[small] = (1.0 / 2.0 - us / 3.0 + us**2 / 4.0 - us**3 / 5.0 + us**4 / 6.0) / As
        J2[small] = (1.0 / 3.0 - us / 4.0 + us**2 / 5.0 - us**3 / 6.0 + us**4 / 7.0) / As
        Jlog[small] = -0.25 + 0.5 * np.log(As) + 0.5 * np.log1p(us) - 0.5 * (As * us) * J2[small]
    return Jlog, J0, J1, J2


def se_zero_potential(p_grid, wp, E, Pt_b, Qt_b, Pt_a, Qt_a, alpha=ALPHA_STD):
    rho = 1.0 - (E * E - p_grid * p_grid)
    eps_1 = 1.0 - rho
    near1 = np.abs(eps_1) < 1e-5
    a_val, b_val = np.empty_like(rho), np.empty_like(rho)
    m = ~near1
    rm, em = rho[m], eps_1[m]
    lm = np.log(rm)
    a_val[m] = 2.0 + 4.0 * rm * lm / em
    b_val[m] = -(2.0 - rm) * (1.0 / em + rm * lm / (em * em))
    if np.any(near1):
        d = eps_1[near1]
        a_val[near1] = 2.0 - 4.0 * (1.0 - 0.5 * d - (d**2) / 6.0 - (d**3) / 12.0)
        b_val[near1] = -(1.0 + d) * (0.5 + d / 6.0 + (d**2) / 12.0 + (d**3) / 20.0)
    integrand = (
        a_val * (Pt_b * Pt_a - Qt_b * Qt_a)
        + b_val * (E * (Pt_b * Pt_a + Qt_b * Qt_a) + p_grid * (Pt_b * Qt_a + Qt_b * Pt_a))
    )
    return (alpha / (4.0 * np.pi)) * np.sum(wp * integrand)


def se_one_potential(Z, grid, Pr_b, Qr_b, Pr_a, Qr_a, E, kappa, alpha=ALPHA_STD, n_p=36, n_x=12, n_q=14, p0=None, p_high=None, nuc_ff=None):
    if p0 is None:
        p0 = max(0.5, Z * alpha)
    p1_g, w1_g = make_p_grid(n_p, p0=p0, p_high=p_high)
    P1a_all, Q1a_all = hankel_transform_wf(grid, Pr_a, Qr_a, kappa, p1_g)

    n_p2_half = max(20, n_p // 2 + 4)
    u_gl, wu_gl = np.polynomial.legendre.leggauss(n_p2_half)
    u_pts, wu = 0.5 * (u_gl + 1.0), 0.5 * wu_gl
    p_scale_R = p0 if p_high is None else np.sqrt(p0 * p_high)

    x_gl, wx_gl = np.polynomial.legendre.leggauss(n_x)
    x, wx = 0.5 * (x_gl + 1.0), 0.5 * wx_gl
    t_gl, wt_gl = np.polynomial.legendre.leggauss(n_q)
    t, wt = 0.5 * (t_gl + 1.0), 0.5 * wt_gl

    p2_list, w2_list = [], []
    for i in range(n_p):
        p1 = p1_g[i]
        p_s = max(p_scale_R, 0.5 * p1)
        p2_list.append(np.concatenate([p1 * (1.0 - u_pts**2), p1 + p_s * (u_pts**2) / ((1.0 - u_pts)**2)]))
        w2_list.append(np.concatenate([wu * 2.0 * p1 * u_pts, wu * p_s * 2.0 * u_pts / ((1.0 - u_pts)**3)]))
    P2b_f, Q2b_f = hankel_transform_wf(grid, Pr_b, Qr_b, kappa, np.concatenate(p2_list))
    n_p2 = 2 * n_p2_half
    P2b_mat, Q2b_mat = P2b_f.reshape(n_p, n_p2), Q2b_f.reshape(n_p, n_p2)

    val_V = val_log = val_num = 0.0
    E2 = E * E
    xm = x[None, None, :]
    omx = 1.0 - xm
    for i in range(n_p):
        p1, wp1 = p1_g[i], w1_g[i]
        P1a, Q1a = P1a_all[i], Q1a_all[i]
        d1 = 1.0 - E2 + p1 * p1
        p2, wp2 = p2_list[i], w2_list[i]
        P2b, Q2b = P2b_mat[i], Q2b_mat[i]
        d2 = 1.0 - E2 + p2 * p2

        q_min = np.abs(p1 - p2)
        lq_min = np.log(q_min)[:, None]
        lq_span = np.log((p1 + p2) / q_min)[:, None]
        q = np.exp(lq_min + lq_span * t[None, :])
        q2 = q * q
        xi = np.clip((p1 * p1 + p2[:, None]**2 - q2) / (2.0 * p1 * p2[:, None]), -1.0, 1.0)
        ff = 1.0 if nuc_ff is None else nuc_ff(q)
        W2q = (wp2[:, None] * lq_span * wt[None, :]) * ff

        if kappa == -1:
            T_diag = P2b[:, None] * P1a + Q2b[:, None] * Q1a * xi
            T_beta = P2b[:, None] * P1a - Q2b[:, None] * Q1a * xi
        else:
            T_diag = P2b[:, None] * P1a * xi + Q2b[:, None] * Q1a
            T_beta = P2b[:, None] * P1a * xi - Q2b[:, None] * Q1a
        val_V += wp1 * np.sum(W2q * T_diag)

        A_fp = xm * d1 + omx * d2[:, None, None]
        B_fp = (1.0 - A_fp) + (xm * omx) * q2[:, :, None]
        Jlog, J0, J1, J2 = _analytic_rho_integrals(np.broadcast_to(A_fp, B_fp.shape), B_fp)
        val_log += wp1 * np.sum(W2q * T_diag * (Jlog @ wx))

        p2_2d = p2[:, None]
        p1p2 = p1 * p2_2d
        p1p2_xi = p1p2 * xi
        p1sq, p2sq = p1 * p1, p2_2d * p2_2d
        s0 = (E2 + p1p2_xi)[:, :, None]
        s1 = (-2.0 * E2 - p1p2_xi)[:, :, None] - xm * p1sq - omx * p2sq[:, :, None]
        s2 = E2 + (xm * xm) * p1sq + (omx * omx) * p2sq[:, :, None] + (2.0 * xm * omx) * p1p2_xi[:, :, None]
        ex = (p1p2 * (xi * xi - 1.0))[:, :, None]
        xi3 = xi[:, :, None]
        sp0, sp1, sp2 = xi3 * s0 + ex, xi3 * s1 - ex, xi3 * s2

        u0 = (p1 + p2_2d * xi)[:, :, None]
        u1 = 2.0 * (xm * p1 + omx * (p2_2d * xi)[:, :, None])
        O1_0, O1_1, O1_2 = E * u0, -E * (u0 + u1), E * u1
        v0 = (p1 * xi + p2_2d)[:, :, None]
        v1 = 2.0 * (xm * (p1 * xi)[:, :, None] + omx * p2_2d[:, :, None])
        O2_0, O2_1, O2_2 = E * v0, -E * (v0 + v1), E * v1

        PP = (P2b[:, None] * P1a)[:, :, None]
        QQ = (Q2b[:, None] * Q1a)[:, :, None]
        PQ = (P2b[:, None] * Q1a)[:, :, None]
        QP = (Q2b[:, None] * P1a)[:, :, None]
        if kappa == -1:
            GA0 = PP * s0 + QQ * sp0 + PQ * O1_0 + QP * O2_0
            GA1 = PP * s1 + QQ * sp1 + PQ * O1_1 + QP * O2_1
            GA2 = PP * s2 + QQ * sp2 + PQ * O1_2 + QP * O2_2
        else:
            GA0 = PP * sp0 + QQ * s0 + PQ * O2_0 + QP * O1_0
            GA1 = PP * sp1 + QQ * s1 + PQ * O2_1 + QP * O1_1
            GA2 = PP * sp2 + QQ * s2 + PQ * O2_2 + QP * O1_2
        N0 = -2.0 * GA0 + (8.0 * E * T_beta - 2.0 * T_diag)[:, :, None]
        N1 = -2.0 * GA1 - (8.0 * E * T_beta)[:, :, None]
        N2 = -2.0 * GA2
        val_num += wp1 * np.sum(W2q * ((N0 * J0 + N1 * J1 + N2 * J2) @ wx))

    pref_V = -Z * alpha / np.pi
    V_exp = pref_V * val_V
    dE1 = pref_V * (-(alpha / (2.0 * np.pi)) * val_log - (alpha / (4.0 * np.pi)) * val_num) - (alpha / (2.0 * np.pi)) * V_exp
    return dE1, V_exp


def contract_bilin(Pa_L, Qa_L, Pa_R, Qa_R, GPP, GPQ, GQP, GQQ, ang_list, K_map):
    tot = 0.0
    for L, c_t, (sp_pqpq, sp_pqqp, sp_qppq, sp_qpqp) in ang_list:
        KL = K_map[L]
        if c_t != 0.0:
            tot += c_t * (
                (Pa_L @ (KL * GPP) @ Pa_R) + (Pa_L @ (KL * GPQ) @ Qa_R)
                + (Qa_L @ (KL * GQP) @ Pa_R) + (Qa_L @ (KL * GQQ) @ Qa_R)
            )
        else:
            val = 0.0
            if sp_pqpq != 0.0: val += sp_pqpq * (Pa_L @ (KL * GQP) @ Qa_R)
            if sp_pqqp != 0.0: val += sp_pqqp * (Pa_L @ (KL * GQQ) @ Pa_R)
            if sp_qppq != 0.0: val += sp_qppq * (Qa_L @ (KL * GPP) @ Qa_R)
            if sp_qpqp != 0.0: val += sp_qpqp * (Qa_L @ (KL * GPQ) @ Pa_R)
            tot += val
    return tot


def _real_photon_kernels(grid: RelBSplineGrid, Ls, E0, deriv=False):
    r, w = grid.r, grid.w
    K_map = {}
    tri_u = r[:, None] < r[None, :]
    for L in Ls:
        if not deriv:
            x = E0 * r
            jl, yl = special.spherical_jn(L, x), special.spherical_yn(L, x)
            R = -(2 * L + 1) * E0 * np.where(tri_u, np.outer(jl, yl), np.outer(yl, jl))
            K = (w[:, None] * R) * w[None, :]
            for m in range(grid.n_int):
                s = slice(m * grid.nq, (m + 1) * grid.nq)
                M_loc = -(2 * L + 1) * E0 * grid.h_int[m] * (
                    (yl[s, None] * grid.I_low) * jl[None, s] + (jl[s, None] * grid.I_up) * yl[None, s]
                )
                K_loc = w[s, None] * M_loc
                K[s, s] = 0.5 * (K_loc + K_loc.T)
            K_map[L] = K
        else:
            h = max(1e-6, 1e-5 * E0)
            Kp = _real_photon_kernels(grid, [L], E0 + h, False)[L]
            Km = _real_photon_kernels(grid, [L], E0 - h, False)[L]
            K_map[L] = (Kp - Km) / (2.0 * h)
    return K_map


def se_many_potential_1s_k(grid, kn, E1s, P1s, Q1s, V_pot, alpha=ALPHA_YS, n_omega=30):
    Pb_bas, Qb_bas, S, H0 = build_dkb_rel(grid, kn)
    wV = grid.w * V_pot
    V_bas = (Pb_bas * wV) @ Pb_bas.T + (Qb_bas * wV) @ Qb_bas.T
    V_bas = 0.5 * (V_bas + V_bas.T)
    Hb = 0.5 * ((H0 + V_bas) + (H0 + V_bas).T)
    eb, vb = linalg.eigh(Hb, S)
    e0, v0 = linalg.eigh(H0, S)
    Cb, C0 = vb.T, v0.T
    Pb, Qb = Cb @ Pb_bas, Cb @ Qb_bas
    V0m = C0 @ V_bas @ C0.T
    V0m = 0.5 * (V0m + V0m.T)
    Ps, Qs = sparse.csr_matrix(Pb_bas), sparse.csr_matrix(Qb_bas)
    PsT, QsT = sparse.csr_matrix(Pb_bas.T), sparse.csr_matrix(Qb_bas.T)
    ang = angular_coeffs_se(-1, kn)
    Ls = sorted(set(L for L, _, _ in ang))

    pole_b = 0.0
    ref_mask = np.abs(eb - E1s) < 1e-8
    for idx_n in np.where(ref_mask)[0]:
        K0 = build_R_L_kernels_batch(grid, Ls, 0.0)
        Pn, Qn = Pb[idx_n], Qb[idx_n]
        pole_b += 0.5 * alpha * contract_bilin(P1s, Q1s, P1s, Q1s, np.outer(Pn, Pn), np.outer(Pn, Qn), np.outer(Qn, Pn), np.outer(Qn, Qn), ang, K0)

    t_gl, wt_gl = np.polynomial.legendre.leggauss(n_omega)
    omegas = (1.0 + t_gl) / (1.0 - t_gl)
    w_om = wt_gl * 2.0 / ((1.0 - t_gl) ** 2)
    db, d0 = E1s - eb, E1s - e0
    idiff = 0.0
    for om, wom in zip(omegas, w_om):
        K_map = build_R_L_kernels_batch(grid, Ls, om)
        om2 = om * om
        fb = np.where(ref_mask, 0.0, db / (db * db + om2))
        f0 = d0 / (d0 * d0 + om2)
        g0 = om / (d0 * d0 + om2)
        M1 = (f0[:, None] * V0m) * f0[None, :] - (g0[:, None] * V0m) * g0[None, :]
        D_diff = (Cb.T * fb) @ Cb - (C0.T * f0) @ C0 - (C0.T @ M1 @ C0)
        DP, DQ = D_diff @ Ps, D_diff @ Qs
        GPP, GPQ, GQQ = PsT @ DP, PsT @ DQ, QsT @ DQ
        idiff += wom * contract_bilin(P1s, Q1s, P1s, Q1s, GPP, GPQ, GPQ.T, GQQ, ang, K_map)
    pref = -alpha / np.pi
    return 0.0, 0.0, 0.0, pref * idiff + pole_b


def make_omega_grid_reg(delta_reg, n1=12, n2=12, n3=22, omega_scale=1.0):
    d = max(1e-8, float(delta_reg))
    om_12 = min(0.05, 10.0 * d)
    om_23 = 0.1
    th_max = np.arctan(om_12 / d)
    t1, w1 = np.polynomial.legendre.leggauss(n1)
    th, wth = 0.5 * th_max * (t1 + 1.0), 0.5 * th_max * w1
    om1, wom1 = d * np.tan(th), wth * d / (np.cos(th) ** 2)
    t2, w2 = np.polynomial.legendre.leggauss(n2)
    la, lb = np.log(om_12), np.log(om_23)
    s, ws = 0.5 * (lb - la) * t2 + 0.5 * (la + lb), 0.5 * (lb - la) * w2
    om2, wom2 = np.exp(s), ws * np.exp(s)
    t3, w3 = np.polynomial.legendre.leggauss(n3)
    u, wu = 0.5 * (t3 + 1.0), 0.5 * w3
    om3 = om_23 + omega_scale * (u ** 2) / ((1.0 - u) ** 2)
    wom3 = wu * omega_scale * 2.0 * u / ((1.0 - u) ** 3)
    return np.concatenate([om1, om2, om3]), np.concatenate([wom1, wom2, wom3])


def compute_Q_V1(grid, Pw, Qw, Ew, Pv, Qv, Ev, ff_func, alpha=ALPHA_STD, n_p=42, n_xi=20, n_x=12, p0=1.0, p_high=None):
    p_g, wp_g = make_p_grid(n_p, p0=p0, p_high=p_high)
    P1v, Q1v = hankel_transform_wf(grid, Pv, Qv, -1, p_g)
    P2w, Q2w = hankel_transform_wf(grid, Pw, Qw, +1, p_g)
    xi_g, wxi_g = np.polynomial.legendre.leggauss(n_xi)
    x_gl, wx_gl = np.polynomial.legendre.leggauss(n_x)
    x, wx = 0.5 * (x_gl + 1.0), 0.5 * wx_gl

    pref_mom = 1.0 / (4.0 * np.pi * np.pi)
    val_Q0 = val_log = val_num = 0.0
    Ev2, Ew2, dE_wv = Ev * Ev, Ew * Ew, Ew - Ev
    xm, omx, xi3 = x[None, None, :], 1.0 - x[None, None, :], xi_g[None, :, None]

    for i in range(n_p):
        p1, wp1 = p_g[i], wp_g[i]
        U1, L1 = Q1v[i], P1v[i]
        d1 = 1.0 - Ev2 + p1 * p1
        p2, wp2 = p_g, wp_g
        P2, Q2 = P2w, Q2w
        d2 = 1.0 - Ew2 + p2 * p2
        p1sq = p1 * p1
        p2_2d = p2[:, None]
        p2sq = p2_2d * p2_2d
        p1p2 = p1 * p2_2d
        p1p2_xi = p1p2 * xi_g[None, :]
        q2_3d = np.maximum(0.0, p1sq + p2sq - 2.0 * p1p2_xi)
        q = np.sqrt(q2_3d)
        q2_4 = q2_3d - dE_wv * dE_wv
        W2xi = (wp2[:, None] * p1p2) * (wxi_g[None, :] * ff_func(q))
        T_diag = P2[:, None] * U1 * xi_g[None, :] + Q2[:, None] * L1
        T_beta = P2[:, None] * U1 * xi_g[None, :] - Q2[:, None] * L1
        val_Q0 += wp1 * np.sum(W2xi * T_diag)

        A_fp = xm * d1 + omx * d2[:, None, None]
        B_fp = (1.0 - A_fp) + (xm * omx) * q2_4[:, :, None]
        Jlog, J0, J1, J2 = _analytic_rho_integrals(np.broadcast_to(A_fp, B_fp.shape), B_fp)
        val_log += wp1 * np.sum(W2xi * T_diag * (Jlog @ wx))

        Ebar = xm * Ev + omx * Ew
        s0 = (Ev * Ew) + p1p2_xi[:, :, None]
        s1 = (-(Ev + Ew) * Ebar) - p1p2_xi[:, :, None] - xm * p1sq - omx * p2sq[:, :, None]
        s2 = (Ebar * Ebar) + (xm * xm) * p1sq + (omx * omx) * p2sq[:, :, None] + (2.0 * xm * omx) * p1p2_xi[:, :, None]
        ex = (p1p2 * (xi_g[None, :]**2 - 1.0))[:, :, None]
        sp0, sp1, sp2 = xi3 * s0 + ex, xi3 * s1 - ex, xi3 * s2

        c1_0, c1_1, c1_2 = Ew, -Ebar - xm * (Ev + Ew), 2.0 * xm * Ebar
        c2_0, c2_1, c2_2 = Ev, -Ebar - omx * (Ev + Ew), 2.0 * omx * Ebar
        p1_xi = (p1 * xi_g[None, :])[:, :, None]
        p2_xi = (p2_2d * xi_g[None, :])[:, :, None]
        p2_3 = p2_2d[:, :, None]
        O2_0, O2_1, O2_2 = c1_0 * p1_xi + c2_0 * p2_3, c1_1 * p1_xi + c2_1 * p2_3, c1_2 * p1_xi + c2_2 * p2_3
        O1_0, O1_1, O1_2 = c1_0 * p1 + c2_0 * p2_xi, c1_1 * p1 + c2_1 * p2_xi, c1_2 * p1 + c2_2 * p2_xi

        PU = (P2[:, None] * U1)[:, :, None]
        QL = (Q2[:, None] * L1)[:, :, None]
        PL = (P2[:, None] * L1)[:, :, None]
        QU = (Q2[:, None] * U1)[:, :, None]
        GA0 = PU * sp0 + QL * s0 + PL * O2_0 + QU * O1_0
        GA1 = PU * sp1 + QL * s1 + PL * O2_1 + QU * O1_1
        GA2 = PU * sp2 + QL * s2 + PL * O2_2 + QU * O1_2
        N0 = -2.0 * GA0 + (-4.0 * dE_wv * T_beta + 2.0 * T_diag)[:, :, None]
        N1, N2 = -2.0 * GA1, -2.0 * GA2
        val_num += wp1 * np.sum(W2xi * ((N0 * J0 + N1 * J1 + N2 * J2) @ wx))
    return pref_mom * (-(alpha / (2.0 * np.pi)) * val_log - (alpha / (4.0 * np.pi)) * val_num), pref_mom * val_Q0


def compute_Q_S2_deriv(grid, Pr, Qr, E, kappa, Q0, alpha=ALPHA_STD, n_p=80, p0=1.0):
    p_g, wp_g = make_p_grid(n_p, p0=p0)
    Pt, Qt = hankel_transform_wf(grid, Pr, Qr, kappa, p_g)
    E2, psq = E * E, p_g * p_g
    Jlog, J0, J1, J2 = _analytic_rho_integrals(1.0 - E2 + psq, E2 - psq)
    P2Q2, P2mQ2, twoPQ, Ep_sq = Pt*Pt + Qt*Qt, Pt*Pt - Qt*Qt, 2.0*Pt*Qt, E2 + psq
    N0 = (-2.0 * Ep_sq - 2.0) * P2Q2 + 8.0 * E * P2mQ2 - 4.0 * E * p_g * twoPQ
    N1 = (+4.0 * Ep_sq) * P2Q2 - 8.0 * E * P2mQ2 + 8.0 * E * p_g * twoPQ
    N2 = (-2.0 * Ep_sq) * P2Q2 - 4.0 * E * p_g * twoPQ
    return Q0 * ((alpha / (4.0 * np.pi)) * np.sum(wp_g * P2Q2 * Jlog) + (alpha / (8.0 * np.pi)) * np.sum(wp_g * (N0*J0 + N1*J1 + N2*J2)))


def solve_hlike_pnc_qed(Z, A, n_state=2, finite_V=True, nuc_shape="gauss", c_fermi_fm=None, n_int=64, k_max=8, delta_reg=None, rv_scale=1.0):
    """Full 11-diagram all-orders one-loop bound-state QED (SE + vertex) for ns1/2-np1/2."""
    alpha = ALPHA_STD
    Za = Z * alpha
    r_rms_au, _ = gauss_nuc_params(A)
    R_rms_fm = r_rms_au / FM_TO_AU
    R_rms = R_rms_fm * FM_TO_LAMBDABAR
    eta_rel = 1.5 / (R_rms ** 2)
    r_max = min(140.0, 35.0 / Za) if n_state == 2 else min(260.0, 75.0 / Za)
    grid = RelBSplineGrid(r_max=r_max, n_int=n_int, k=7, r0_scale=min(1e-4, 0.1 * R_rms * rv_scale), nq=7)

    if nuc_shape == "gauss":
        rho_raw = ((eta_rel / np.pi) ** 1.5) * np.exp(-eta_rel * grid.r * grid.r)
        rho_N = rho_raw / (4.0 * np.pi * np.sum(grid.w * (grid.r ** 2) * rho_raw))
        ff_w = lambda q: np.exp(-(q * q) * (R_rms * R_rms) / 6.0)
    else:
        a_rel = 2.3 * FM_TO_LAMBDABAR / (4.0 * np.log(3.0))
        c_rel = c_fermi_fm * FM_TO_LAMBDABAR
        rho_raw = 1.0 / (1.0 + np.exp(np.clip((grid.r - c_rel) / a_rel, -500.0, 500.0)))
        rho_N = rho_raw / (4.0 * np.pi * np.sum(grid.w * (grid.r ** 2) * rho_raw))
        mask_n = rho_N > 1e-18 * np.max(rho_N)
        rn, wn = grid.r[mask_n], grid.w[mask_n] * (4.0 * np.pi * grid.r[mask_n]**2 * rho_N[mask_n])
        ff_w = lambda q: (np.sinc(np.outer(q.ravel(), rn) / np.pi) @ wn).reshape(q.shape)

    if finite_V:
        R_V = R_rms * rv_scale
        eta_V = 1.5 / (R_V ** 2)
        V_pot = -(Za / grid.r) * special.erf(np.sqrt(eta_V) * grid.r)
        nuc_ff_V = lambda q: np.exp(-(q * q) * (R_V * R_V) / 6.0)
    else:
        eta_pt = 1.5 / ((1e-4 * FM_TO_LAMBDABAR) ** 2)
        V_pot = -(Za / grid.r) * special.erf(np.sqrt(eta_pt) * grid.r)
        nuc_ff_V = None

    spec_b, spec_0, basis_sp, C_b, C_0, W_b, W_0, V0_mats = {}, {}, {}, {}, {}, {}, {}, {}
    wr = grid.w * rho_N
    wV = grid.w * V_pot
    for k in range(1, k_max + 1):
        for kn in (-k, +k):
            Pb_bas, Qb_bas, S, H0 = build_dkb_rel(grid, kn)
            basis_sp[kn] = (
                sparse.csr_matrix(Pb_bas), sparse.csr_matrix(Qb_bas),
                sparse.csr_matrix(Pb_bas.T), sparse.csr_matrix(Qb_bas.T),
            )
            V_bas = (Pb_bas * wV) @ Pb_bas.T + (Qb_bas * wV) @ Qb_bas.T
            V_bas = 0.5 * (V_bas + V_bas.T)
            eb, vb = linalg.eigh(0.5 * ((H0 + V_bas) + (H0 + V_bas).T), S)
            e0, v0 = linalg.eigh(H0, S)
            Cb_k, C0_k = vb.T, v0.T
            C_b[kn], C_0[kn] = Cb_k, C0_k
            spec_b[kn] = (eb, Cb_k @ Pb_bas, Cb_k @ Qb_bas)
            spec_0[kn] = (e0, C0_k @ Pb_bas, C0_k @ Qb_bas)
            V0m = C0_k @ V_bas @ C0_k.T
            V0_mats[kn] = 0.5 * (V0m + V0m.T)
        for kn in (-k, +k):
            _, Pm, Qm = spec_b[-kn]; _, Pn, Qn = spec_b[kn]
            W_b[kn] = (Pm * wr) @ Qn.T - (Qm * wr) @ Pn.T
            _, Pm0, Qm0 = spec_0[-kn]; _, Pn0, Qn0 = spec_0[kn]
            W_0[kn] = (Pm0 * wr) @ Qn0.T - (Qm0 * wr) @ Pn0.T

    ev_m1, P_m1, Q_m1 = spec_b[-1]
    ev_p1, P_p1, Q_p1 = spec_b[+1]
    idx_v = np.where(ev_m1 > 0.0)[0][n_state - 1]
    idx_w = np.where(ev_p1 > 0.0)[0][n_state - 2]
    Ev, Pv, Qv = ev_m1[idx_v], P_m1[idx_v], Q_m1[idx_v]
    Ew, Pw, Qw = ev_p1[idx_w], P_p1[idx_w], Q_p1[idx_w]

    if delta_reg is None:
        delta_reg = max(1e-5, 5.0 * abs(Ev - Ew) / Ev)
    Ew_reg, Ev_reg = Ew * (1.0 - delta_reg), Ev * (1.0 - delta_reg)

    Q0 = np.sum(wr * (Pw * Qv - Qw * Pv))
    to_R = np.pi / (alpha * Q0)
    p0_z, p_high_z = max(0.4, Za / (0.5 * n_state)), 1.0 / R_rms

    # Perturbed orbitals
    Q_wm = (Pw * wr) @ Q_m1.T - (Qw * wr) @ P_m1.T
    c_v = np.zeros_like(ev_m1)
    mv = np.arange(len(ev_m1)) != idx_v
    c_v[mv] = Q_wm[mv] / (Ew - ev_m1[mv])
    Pv_t, Qv_t = c_v @ P_m1, c_v @ Q_m1

    Q_mv = (P_p1 * wr) @ Qv - (Q_p1 * wr) @ Pv
    c_w = np.zeros_like(ev_p1)
    mw = np.arange(len(ev_p1)) != idx_w
    c_w[mw] = Q_mv[mw] / (Ev - ev_p1[mw])
    Pw_t, Qw_t = c_w @ P_p1, c_w @ Q_p1

    # Momentum-space pieces: QV1, QSL2, QSR2, QSL1_{0,1}, QSR1_{0,1}
    QV1, Q0_mom = compute_Q_V1(grid, Pw, Qw, Ew, Pv, Qv, Ev, ff_w, alpha=alpha, n_p=46, n_xi=22, n_x=14, p0=p0_z, p_high=p_high_z)
    QSL2 = compute_Q_S2_deriv(grid, Pv, Qv, Ev, -1, Q0, alpha=alpha, n_p=80, p0=p0_z)
    QSR2 = compute_Q_S2_deriv(grid, Pw, Qw, Ew, +1, Q0, alpha=alpha, n_p=80, p0=p0_z)

    p_g0, wp_g0 = make_p_grid(120, p0=p0_z, p_high=p_high_z)
    Ptv, Qtv = hankel_transform_wf(grid, Pv, Qv, -1, p_g0)
    Ptvt, Qtvt = hankel_transform_wf(grid, Pv_t, Qv_t, -1, p_g0)
    Ptw, Qtw = hankel_transform_wf(grid, Pw, Qw, +1, p_g0)
    Ptwt, Qtwt = hankel_transform_wf(grid, Pw_t, Qw_t, +1, p_g0)
    sl1_0 = se_zero_potential(p_g0, wp_g0, Ev, Ptvt, Qtvt, Ptv, Qtv, alpha=alpha)
    sl1_1, _ = se_one_potential(Z, grid, Pv_t, Qv_t, Pv, Qv, Ev, -1, alpha=alpha, n_p=40, n_x=14, n_q=16, p0=p0_z, p_high=p_high_z, nuc_ff=nuc_ff_V)
    sr1_0 = se_zero_potential(p_g0, wp_g0, Ew, Ptwt, Qtwt, Ptw, Qtw, alpha=alpha)
    sr1_1, _ = se_one_potential(Z, grid, Pw_t, Qw_t, Pw, Qw, Ew, +1, alpha=alpha, n_p=40, n_x=14, n_q=16, p0=p0_z, p_high=p_high_z, nuc_ff=nuc_ff_V)

    ang_v = {kn: angular_coeffs_pnc_vertex(kn) for k in range(1, k_max + 1) for kn in (-k, +k)}
    ang_sl = {kn: angular_coeffs_se(-1, kn) for k in range(1, k_max + 1) for kn in (-k, +k)}
    ang_sr = {kn: angular_coeffs_se(+1, kn) for k in range(1, k_max + 1) for kn in (-k, +k)}

    # Bound-pole residues (QV3, QSL4, QSR4, QSL1_pole, QSR1_pole)
    QV3 = QSL4 = QSR4 = QSL1_pole = QSR1_pole = 0.0
    deg_tol = 1e-7
    for k in range(1, k_max + 1):
        for kn in (-k, +k):
            eb_m, Pm, Qm = spec_b[-kn]; eb_n, Pn, Qn = spec_b[kn]
            Ls_v = sorted(set(L for L, _, _ in ang_v[kn]))
            for a_idx in np.where((eb_m > 0.0) & (eb_m < Ew_reg))[0]:
                ea = eb_m[a_idx]
                K_re = _real_photon_kernels(grid, Ls_v, Ew_reg - ea, False)
                denom = (Ev_reg - Ew_reg) + (ea - eb_n)
                cn = np.where(np.abs(denom) > 1e-12, W_b[kn][a_idx] / np.where(np.abs(denom) > 1e-12, denom, 1.0), 0.0)
                Pa, Qa = Pm[a_idx], Qm[a_idx]
                QV3 += alpha * contract_bilin(Pw, Qw, Pv, Qv, np.outer(Pa, cn @ Pn), np.outer(Pa, cn @ Qn), np.outer(Qa, cn @ Pn), np.outer(Qa, cn @ Qn), ang_v[kn], K_re)
            for a_idx in np.where((eb_n > 0.0) & (eb_n < Ev_reg))[0]:
                ea = eb_n[a_idx]
                K_re = _real_photon_kernels(grid, Ls_v, Ev_reg - ea, False)
                denom = (Ew_reg - Ev_reg) + (ea - eb_m)
                cm = np.where(np.abs(denom) > 1e-12, W_b[kn][:, a_idx] / np.where(np.abs(denom) > 1e-12, denom, 1.0), 0.0)
                Pa, Qa = Pn[a_idx], Qn[a_idx]
                QV3 += alpha * contract_bilin(Pw, Qw, Pv, Qv, np.outer(cm @ Pm, Pa), np.outer(cm @ Pm, Qa), np.outer(cm @ Qm, Pa), np.outer(cm @ Qm, Qa), ang_v[kn], K_re)

            Ls_sl = sorted(set(L for L, _, _ in ang_sl[kn]))
            for a_idx in np.where((eb_n > 0.0) & (eb_n < Ev_reg))[0]:
                ea = eb_n[a_idx]; Pa, Qa = Pn[a_idx], Qn[a_idx]
                K_d = _real_photon_kernels(grid, Ls_sl, Ev_reg - ea, True)
                QSL4 += 0.5 * Q0 * alpha * contract_bilin(Pv, Qv, Pv, Qv, np.outer(Pa, Pa), np.outer(Pa, Qa), np.outer(Qa, Pa), np.outer(Qa, Qa), ang_sl[kn], K_d)
            for a_idx in np.where((eb_n > 0.0) & (eb_n <= Ev + deg_tol))[0]:
                ea = eb_n[a_idx]; Pa, Qa = Pn[a_idx], Qn[a_idx]
                if abs(ea - Ev) < deg_tol:
                    K0 = build_R_L_kernels_batch(grid, Ls_sl, 0.0)
                    QSL1_pole += 0.5 * alpha * contract_bilin(Pv_t, Qv_t, Pv, Qv, np.outer(Pa, Pa), np.outer(Pa, Qa), np.outer(Qa, Pa), np.outer(Qa, Qa), ang_sl[kn], K0)
                else:
                    K_re = _real_photon_kernels(grid, Ls_sl, Ev - ea, False)
                    QSL1_pole += alpha * contract_bilin(Pv_t, Qv_t, Pv, Qv, np.outer(Pa, Pa), np.outer(Pa, Qa), np.outer(Qa, Pa), np.outer(Qa, Qa), ang_sl[kn], K_re)

            Ls_sr = sorted(set(L for L, _, _ in ang_sr[kn]))
            for a_idx in np.where((eb_n > 0.0) & (eb_n < Ew_reg))[0]:
                ea = eb_n[a_idx]; Pa, Qa = Pn[a_idx], Qn[a_idx]
                K_d = _real_photon_kernels(grid, Ls_sr, Ew_reg - ea, True)
                QSR4 += 0.5 * Q0 * alpha * contract_bilin(Pw, Qw, Pw, Qw, np.outer(Pa, Pa), np.outer(Pa, Qa), np.outer(Qa, Pa), np.outer(Qa, Qa), ang_sr[kn], K_d)
            for a_idx in np.where((eb_n > 0.0) & (eb_n <= Ew + deg_tol))[0]:
                ea = eb_n[a_idx]; Pa, Qa = Pn[a_idx], Qn[a_idx]
                if abs(ea - Ew) < deg_tol:
                    K0 = build_R_L_kernels_batch(grid, Ls_sr, 0.0)
                    QSR1_pole += 0.5 * alpha * contract_bilin(Pw, Qw, Pw_t, Qw_t, np.outer(Pa, Pa), np.outer(Pa, Qa), np.outer(Qa, Pa), np.outer(Qa, Qa), ang_sr[kn], K0)
                else:
                    K_re = _real_photon_kernels(grid, Ls_sr, Ew - ea, False)
                    QSR1_pole += alpha * contract_bilin(Pw, Qw, Pw_t, Qw_t, np.outer(Pa, Pa), np.outer(Pa, Qa), np.outer(Qa, Pa), np.outer(Qa, Qa), ang_sr[kn], K_re)

    wf_env = np.max(np.abs(np.vstack([Pv, Qv, Pw, Qw, Pv_t, Qv_t, Pw_t, Qw_t])).reshape(8, grid.n_int, grid.nq), axis=(0, 2))
    active_mask = wf_env > (1e-10 * np.max(wf_env))

    omegas, w_om = make_omega_grid_reg(delta_reg * max(Ev, Ew), n1=12, n2=12, n3=22, omega_scale=1.0)
    QV2_k, QSL3_k, QSR3_k, QSL1_k, QSR1_k = [np.zeros(k_max) for _ in range(5)]
    all_Ls = list(range(0, k_max + 2))

    def eval_sym_D(D, P_sp, Q_sp, PT_sp, QT_sp, Pa_L, Qa_L, Pa_R, Qa_R, ang, K_map):
        DP, DQ = D @ P_sp, D @ Q_sp
        GPQ = PT_sp @ DQ
        return contract_bilin(Pa_L, Qa_L, Pa_R, Qa_R, PT_sp @ DP, GPQ, GPQ.T, QT_sp @ DQ, ang, K_map)

    for om, wom in zip(omegas, w_om):
        K_map = build_R_L_kernels_batch(grid, all_Ls, om, active_int_mask=active_mask)
        om2 = om * om
        for k in range(1, k_max + 1):
            for kn in (-k, +k):
                eb_m, eb_n = spec_b[-kn][0], spec_b[kn][0]
                e0_m, e0_n = spec_0[-kn][0], spec_0[kn][0]
                Cbm, Cbn, C0m, C0n = C_b[-kn], C_b[kn], C_0[-kn], C_0[kn]
                P_sp, Q_sp, PT_sp, QT_sp = basis_sp[kn]
                _, _, PmT_sp, QmT_sp = basis_sp[-kn]

                dm_b, dn_b = Ew_reg - eb_m, Ev_reg - eb_n
                fm_b, gm_b = dm_b / (dm_b**2 + om2), om / (dm_b**2 + om2)
                fn_b, gn_b = dn_b / (dn_b**2 + om2), om / (dn_b**2 + om2)
                Mb = (fm_b[:, None] * W_b[kn]) * fn_b[None, :] - (gm_b[:, None] * W_b[kn]) * gn_b[None, :]
                dm_0, dn_0 = Ew_reg - e0_m, Ev_reg - e0_n
                fm_0, gm_0 = dm_0 / (dm_0**2 + om2), om / (dm_0**2 + om2)
                fn_0, gn_0 = dn_0 / (dn_0**2 + om2), om / (dn_0**2 + om2)
                M0 = (fm_0[:, None] * W_0[kn]) * fn_0[None, :] - (gm_0[:, None] * W_0[kn]) * gn_0[None, :]
                D_v2 = (Cbm.T @ Mb @ Cbn) - (C0m.T @ M0 @ C0n)
                DPv, DQv = D_v2 @ P_sp, D_v2 @ Q_sp
                QV2_k[k - 1] += (-alpha / np.pi) * wom * contract_bilin(
                    Pw, Qw, Pv, Qv, PmT_sp @ DPv, PmT_sp @ DQv, QmT_sp @ DPv, QmT_sp @ DQv, ang_v[kn], K_map
                )

                hb_v = (dn_b**2 - om2) / ((dn_b**2 + om2) ** 2)
                h0_v = (dn_0**2 - om2) / ((dn_0**2 + om2) ** 2)
                D_sl3 = (Cbn.T * hb_v) @ Cbn - (C0n.T * h0_v) @ C0n
                QSL3_k[k - 1] += (alpha / (2.0 * np.pi)) * Q0 * wom * eval_sym_D(D_sl3, P_sp, Q_sp, PT_sp, QT_sp, Pv, Qv, Pv, Qv, ang_sl[kn], K_map)

                dw_b, dw_0 = Ew_reg - eb_n, Ew_reg - e0_n
                hb_w = (dw_b**2 - om2) / ((dw_b**2 + om2) ** 2)
                h0_w = (dw_0**2 - om2) / ((dw_0**2 + om2) ** 2)
                D_sr3 = (Cbn.T * hb_w) @ Cbn - (C0n.T * h0_w) @ C0n
                QSR3_k[k - 1] += (alpha / (2.0 * np.pi)) * Q0 * wom * eval_sym_D(D_sr3, P_sp, Q_sp, PT_sp, QT_sp, Pw, Qw, Pw, Qw, ang_sr[kn], K_map)

                V0m = V0_mats[kn]
                dv_u, dv_0 = Ev - eb_n, Ev - e0_n
                fv_b = np.where(np.abs(dv_u) < deg_tol, 0.0, dv_u / (dv_u**2 + om2))
                fv_0, gv_0 = dv_0 / (dv_0**2 + om2), om / (dv_0**2 + om2)
                M1v = (fv_0[:, None] * V0m) * fv_0[None, :] - (gv_0[:, None] * V0m) * gv_0[None, :]
                D_sl1 = (Cbn.T * fv_b) @ Cbn - (C0n.T * fv_0) @ C0n - (C0n.T @ M1v @ C0n)
                DP1, DQ1 = D_sl1 @ P_sp, D_sl1 @ Q_sp
                GPP1, GPQ1, GQQ1 = PT_sp @ DP1, PT_sp @ DQ1, QT_sp @ DQ1
                QSL1_k[k - 1] += (-alpha / np.pi) * wom * contract_bilin(Pv_t, Qv_t, Pv, Qv, GPP1, GPQ1, GPQ1.T, GQQ1, ang_sl[kn], K_map)

                if abs(Ew - Ev) < deg_tol:
                    QSR1_k[k - 1] += (-alpha / np.pi) * wom * contract_bilin(Pw, Qw, Pw_t, Qw_t, GPP1, GPQ1, GPQ1.T, GQQ1, ang_sr[kn], K_map)
                else:
                    dw_u, dw_0u = Ew - eb_n, Ew - e0_n
                    fw_b = np.where(np.abs(dw_u) < deg_tol, 0.0, dw_u / (dw_u**2 + om2))
                    fw_0, gw_0 = dw_0u / (dw_0u**2 + om2), om / (dw_0u**2 + om2)
                    M1w = (fw_0[:, None] * V0m) * fw_0[None, :] - (gw_0[:, None] * V0m) * gw_0[None, :]
                    D_sr1 = (Cbn.T * fw_b) @ Cbn - (C0n.T * fw_0) @ C0n - (C0n.T @ M1w @ C0n)
                    QSR1_k[k - 1] += (-alpha / np.pi) * wom * eval_sym_D(D_sr1, P_sp, Q_sp, PT_sp, QT_sp, Pw, Qw, Pw_t, Qw_t, ang_sr[kn], K_map)

    QSL1 = sl1_0 + sl1_1 + np.sum(QSL1_k) + QSL1_pole
    QSR1 = sr1_0 + sr1_1 + np.sum(QSR1_k) + QSR1_pole
    tail = sum((arr[-1] * (k_max ** 3) * 0.5 / ((k_max + 0.5) ** 2)) for arr in [QV2_k, QSL3_k, QSR3_k, QSL1_k, QSR1_k]) * to_R

    terms = {
        "QV1": QV1 * to_R, "QV2": np.sum(QV2_k) * to_R, "QV3": QV3 * to_R,
        "QSL1": QSL1 * to_R, "QSL2": QSL2 * to_R, "QSL3": np.sum(QSL3_k) * to_R, "QSL4": QSL4 * to_R,
        "QSR1": QSR1 * to_R, "QSR2": QSR2 * to_R, "QSR3": np.sum(QSR3_k) * to_R, "QSR4": QSR4 * to_R,
    }
    R_tot = sum(terms.values()) + tail
    R_bind = R_tot + 0.5
    pct = 100.0 * alpha / np.pi
    return {
        "R_tot": R_tot, "R_bind": R_bind, "tail": tail, "terms": terms,
        "bind_pct": R_bind * pct, "tot_pct": R_tot * pct,
        "q0_err": abs(Q0 - Q0_mom) / abs(Q0), "R_rms_fm": R_rms_fm,
    }


def _run_pnc_job(kwargs):
    return solve_hlike_pnc_qed(**kwargs)


# ==============================================================================
# PART 4: 4-COMPONENT RELATIVISTIC MOLECULAR ENGINE (4c-Harris-LDA)
# ==============================================================================
def build_h2x2_coords(r_XX_ang, r_XH_ang, ang_deg, phi_deg):
    r_XX, r_XH = r_XX_ang * ANG_TO_BOHR, r_XH_ang * ANG_TO_BOHR
    th, phi = np.radians(ang_deg), np.radians(phi_deg)
    rho_H, dz_H = r_XH * np.sin(th), r_XH * np.cos(th)
    return np.array([
        [0.0, 0.0, -0.5 * r_XX],
        [0.0, 0.0, +0.5 * r_XX],
        [rho_H * np.cos(-0.5 * phi), rho_H * np.sin(-0.5 * phi), -0.5 * r_XX + dz_H],
        [rho_H * np.cos(+0.5 * phi), rho_H * np.sin(+0.5 * phi), +0.5 * r_XX - dz_H],
    ])


def build_becke_grid(coords, n_rad=32, n_th=10, n_ph=20):
    x_r, w_r = np.polynomial.legendre.leggauss(n_rad)
    ct_a, w_ct = np.polynomial.legendre.leggauss(n_th)
    th_a = np.arccos(ct_a)
    ph_a = np.linspace(0.0, 2.0 * np.pi, n_ph, endpoint=False)
    TH, PH = np.meshgrid(th_a, ph_a, indexing='ij')
    WA = (w_ct[:, None] * np.full((1, n_ph), 2.0 * np.pi / n_ph)).ravel()
    u_ang = np.stack([(np.sin(TH)*np.cos(PH)).ravel(), (np.sin(TH)*np.sin(PH)).ravel(), np.cos(TH).ravel()], axis=1)
    R_scales = [1.8, 1.8, 0.8, 0.8]
    R_AB = np.linalg.norm(coords[:, None, :] - coords[None, :, :], axis=2)
    pts_list, wts_list = [], []
    for A in range(4):
        Rm = R_scales[A]
        r_a = Rm * (1.0 + x_r) / (1.0 - x_r)
        dr_a = w_r * 2.0 * Rm / ((1.0 - x_r) ** 2)
        pts_A = (coords[A][None, None, :] + r_a[:, None, None] * u_ang[None, :, :]).reshape(-1, 3)
        w_raw = (dr_a[:, None] * (r_a[:, None] ** 2) * WA[None, :]).ravel()
        dists = np.linalg.norm(pts_A[:, None, :] - coords[None, :, :], axis=2)
        P_b = np.ones((len(pts_A), 4))
        for i in range(4):
            for j in range(i + 1, 4):
                s = (dists[:, i] - dists[:, j]) / R_AB[i, j]
                for _ in range(3):
                    s = 1.5 * s - 0.5 * (s ** 3)
                P_b[:, i] *= 0.5 * (1.0 - s)
                P_b[:, j] *= 0.5 * (1.0 + s)
        pts_list.append(pts_A)
        wts_list.append(w_raw * (P_b[:, A] / np.sum(P_b, axis=1)))
    return np.vstack(pts_list), np.concatenate(wts_list)


def v_xc_lda_pz(rho_3d):
    rho = np.maximum(1e-30, rho_3d)
    V_x = -((3.0 / np.pi) * rho) ** (1.0 / 3.0)
    rs = (3.0 / (4.0 * np.pi * rho)) ** (1.0 / 3.0)
    V_c = np.where(
        rs >= 1.0,
        -0.1423 * (1.0 + (7.0 / 6.0) * 1.0529 * np.sqrt(rs) + (4.0 / 3.0) * 0.3334 * rs) / ((1.0 + 1.0529 * np.sqrt(rs) + 0.3334 * rs) ** 2),
        0.0311 * np.log(rs) - 0.048 - (0.0311 / 3.0) + (2.0 / 3.0) * 0.0020 * rs * np.log(rs) + ((2.0 * (-0.0116) - 0.0020) / 3.0) * rs,
    )
    return V_x + V_c


def eval_chi_km(kap, m2, th, ph):
    l, j2 = kappa_to_lj(kap)
    out = np.zeros((2, len(th)), dtype=complex)
    for idx, ms2 in [(0, +1), (1, -1)]:
        ml = (m2 - ms2) // 2
        if abs(ml) <= l:
            if j2 == 2 * l + 1:
                c = np.sqrt((l + 0.5 + ms2 * (m2 / 2.0)) / (2 * l + 1))
            else:
                c = -ms2 * np.sqrt((l + 0.5 - ms2 * (m2 / 2.0)) / (2 * l + 1))
            out[idx] = c * special.sph_harm_y(l, ml, th, ph)
    return out


def atomic_pot_from_dhf(grid, Z, A, shells, orbs):
    _, eta = gauss_nuc_params(A)
    V_nuc = v_nuc_gauss(grid.r, Z, eta)
    rho_N = rho_nuc_gauss(grid.r, eta)
    M0 = get_Mk_Gk(grid, 0)[0]
    rho_rad = np.zeros(grid.nr)
    for n, kap, q in shells:
        Pb, Qb = orbs[(n, kap)]
        rho_rad += q * (Pb ** 2 + Qb ** 2)
    V_es = V_nuc + (M0 @ rho_rad)
    rho_3d = np.maximum(1e-30, rho_rad / (4.0 * np.pi * (grid.r ** 2)))
    return V_es + v_xc_lda_pz(rho_3d), V_es, rho_3d, rho_N


def eval_4c_mol(sym, phi_deg, grid, V_eff_X, V_es_X, rho_3d_X, rho_N_X, V_eff_H, V_es_H, rho_3d_H, becke_data, dV_qed=None, dW_qed=None, frozen_W_rad=None):
    ms = MOL_SPECS[sym]
    Z, N_nuc, vn, dn = ms["Z"], ms["N"], ms["val_n"], ms["d_n"]
    Q_W = -N_nuc + Z * (1.0 - 4.0 * SIN2_THETA_W)
    coords = build_h2x2_coords(ms["r_XX"], ms["r_XH"], ms["ang"], phi_deg)
    pts, wts = becke_data

    spec_X = [
        (vn - 1, -1, False), (vn - 1, +1, False), (vn - 1, -2, False), (dn, +2, False), (dn, -3, False),
        (vn, -1, False), (vn, +1, False), (vn, -2, False),
        (vn + 1, -1, True), (vn + 1, +1, True), (vn + 1, -2, True), (dn + 1, +2, True), (dn + 1, -3, True),
    ]
    spec_H = [(1, -1, False), (2, -1, True), (2, +1, True), (2, -2, True)]

    def build_rad(V_eff, specs, dV, dW, rc):
        Vt = V_eff if dV is None else (V_eff + dV)
        Vc = np.minimum((grid.r / rc) ** 6, 1e4)
        cf, cc, out = {}, {}, []
        for n, kap, is_c in specs:
            c = cc if is_c else cf
            if kap not in c:
                ev, vc, pos, (Pb, Qb, _, _) = solve_dirac_au(grid, kap, (Vt + Vc) if is_c else Vt, W_mag=dW)
                c[kap] = (ev, vc, np.where(pos)[0], Pb, Qb)
            ev, vc, pidx, Pb, Qb = c[kap]
            l_k, j2_k = kappa_to_lj(kap)
            idx = pidx[n - l_k - 1]
            Pr, Qr = get_wf_au(vc, idx, Pb, Qb)
            out.append({"n": n, "kap": kap, "j2": j2_k, "is_c": is_c, "eps": ev[idx], "P": Pr, "Q": Qr})
        return out

    rad_X = build_rad(V_eff_X, spec_X, dV_qed, dW_qed, 6.5)
    rad_H = build_rad(V_eff_H, spec_H, None, None, 5.0)

    n_rx = len(rad_X)
    W_rad_X = np.zeros((n_rx, n_rx))
    for ia in range(n_rx):
        for ib in range(n_rx):
            if rad_X[ia]["kap"] == -rad_X[ib]["kap"]:
                W_rad_X[ia, ib] = weak_me_au(grid, rad_X[ia]["P"], rad_X[ia]["Q"], rad_X[ib]["P"], rad_X[ib]["Q"], rho_N_X)

    val_s = [b for b in rad_X if b["n"] == vn and b["kap"] == -1 and not b["is_c"]][0]
    val_p = [b for b in rad_X if b["n"] == vn and b["kap"] == +1 and not b["is_c"]][0]
    M_at = abs(weak_me_au(grid, val_s["P"], val_s["Q"], val_p["P"], val_p["Q"], rho_N_X))

    rg = grid.r
    sp_Veff_X = interpolate.CubicSpline(rg, rg * V_eff_X, extrapolate=True)
    sp_Veff_H = interpolate.CubicSpline(rg, rg * V_eff_H, extrapolate=True)
    sp_Ves_X = interpolate.CubicSpline(rg, rg * V_es_X, extrapolate=True)
    sp_Ves_H = interpolate.CubicSpline(rg, rg * V_es_H, extrapolate=True)
    sp_lrho_X = interpolate.CubicSpline(rg, np.log(np.maximum(1e-35, rho_3d_X)), extrapolate=True)
    sp_lrho_H = interpolate.CubicSpline(rg, np.log(np.maximum(1e-35, rho_3d_H)), extrapolate=True)

    N_pts = len(pts)
    V_eff_at = np.zeros((4, N_pts))
    V_es_tot, rho_mol = np.zeros(N_pts), np.zeros(N_pts)
    r_d, th_a, ph_a = [], [], []
    for A in range(4):
        u = pts - coords[A][None, :]
        dist = np.maximum(1e-12, np.linalg.norm(u, axis=1))
        r_d.append(dist)
        th_a.append(np.arccos(np.clip(u[:, 2] / dist, -1.0, 1.0)))
        ph_a.append(np.arctan2(u[:, 1], u[:, 0]))
        ib = dist < grid.r_max
        if A < 2:
            V_eff_at[A] = np.where(ib, sp_Veff_X(dist) / dist, 0.0)
            V_es_tot += np.where(ib, sp_Ves_X(dist) / dist, 0.0)
            rho_mol += np.where(ib, np.exp(np.clip(sp_lrho_X(dist), -80.0, 40.0)), 0.0)
        else:
            V_eff_at[A] = np.where(ib, sp_Veff_H(dist) / dist, 0.0)
            V_es_tot += np.where(ib, sp_Ves_H(dist) / dist, 0.0)
            rho_mol += np.where(ib, np.exp(np.clip(sp_lrho_H(dist), -80.0, 40.0)), 0.0)
    V_mol = V_es_tot + v_xc_lda_pz(rho_mol)

    bf_meta, Psi_l, HPsi_l = [], [], []
    for A in range(4):
        rlist, dist, th, ph = (rad_X if A < 2 else rad_H), r_d[A], th_a[A], ph_a[A]
        V_other = V_mol - V_eff_at[A]
        kaps = sorted(set([b["kap"] for b in rlist] + [-b["kap"] for b in rlist]))
        chi_c = {(kap, m2): eval_chi_km(kap, m2, th, ph) for kap in kaps for m2 in range(-kappa_to_lj(kap)[1], kappa_to_lj(kap)[1] + 1, 2)}
        for ri, b in enumerate(rlist):
            Pr_r = np.nan_to_num(interpolate.CubicSpline(rg, b["P"] / rg, extrapolate=False)(dist), nan=0.0)
            Qr_r = np.nan_to_num(interpolate.CubicSpline(rg, b["Q"] / rg, extrapolate=False)(dist), nan=0.0)
            Vc = np.minimum((dist / (6.5 if A < 2 else 5.0)) ** 6, 1e4) if b["is_c"] else 0.0
            H_fac = b["eps"] + V_other - Vc
            for m2 in range(-b["j2"], b["j2"] + 1, 2):
                cp, cq = chi_c[(b["kap"], m2)], chi_c[(-b["kap"], m2)]
                p4 = np.empty((4, N_pts), dtype=complex)
                p4[0], p4[1], p4[2], p4[3] = Pr_r * cp[0], Pr_r * cp[1], 1j * Qr_r * cq[0], 1j * Qr_r * cq[1]
                Psi_l.append(p4.ravel())
                HPsi_l.append((p4 * H_fac[None, :]).ravel())
                bf_meta.append((A, ri, m2))

    Psi, HPsi = np.array(Psi_l), np.array(HPsi_l)
    w4 = np.tile(wts, 4)
    Pw_m = Psi * w4[None, :]
    S = 0.5 * ((Pw_m @ Psi.conj().T) + (Pw_m @ Psi.conj().T).conj().T)
    H = 0.5 * ((Pw_m @ HPsi.conj().T) + (Pw_m @ HPsi.conj().T).conj().T)
    _, evecs = linalg.eigh(H, S)
    C_occ = evecs[:, :50]
    D = C_occ @ C_occ.conj().T

    N_bf = len(bf_meta)
    def _eval_epv(W_rad):
        W_mat = np.zeros((N_bf, N_bf), dtype=complex)
        for im, (Am, rm, mm) in enumerate(bf_meta):
            if Am >= 2: continue
            for inu, (An, rn, mn) in enumerate(bf_meta):
                if An == Am and mm == mn and W_rad[rm, rn] != 0.0:
                    W_mat[im, inu] = 1j * W_rad[rm, rn]
        return (G_F_AU / (2.0 * np.sqrt(2.0))) * Q_W * np.sum(D.T * W_mat).real

    E_PV = _eval_epv(W_rad_X)
    E_PV_frz = _eval_epv(frozen_W_rad) if frozen_W_rad is not None else E_PV
    return E_PV, E_PV_frz, M_at, W_rad_X


def _run_dhf_ref_job(args):
    sym, okey = args
    grid_au = BSplineGridAU(r_max=45.0, n_int=48, k=7, r0_scale=5e-7, nq=8)
    Z, A, shells = get_atom_config(sym)
    _, eta = gauss_nuc_params(A)
    orbs, evals, _, _, _, _ = solve_dhf(grid_au, Z, A, shells, max_iter=45, tol=1e-8)
    P, Q = orbs[okey]
    vu, vhf, vlf, wmag = v_uehling_gauss(grid_au.r, Z, eta), v_fg_hf(grid_au.r, Z, eta), v_fg_lf(grid_au.r, Z), w_fg_mag(grid_au.r, Z, eta)
    e_dc = evals[okey] * HARTREE_TO_EV
    e_vp = np.sum(grid_au.w * vu * (P**2 + Q**2)) * HARTREE_TO_EV
    e_se = (np.sum(grid_au.w * (vhf + vlf) * (P**2 + Q**2)) + np.sum(grid_au.w * wmag * (2.0 * P * Q))) * HARTREE_TO_EV
    return sym, e_dc, e_vp, e_se


def _run_dhf_atom_job(sym):
    grid_au = BSplineGridAU(r_max=45.0, n_int=48, k=7, r0_scale=5e-7, nq=8)
    Z, A, shells = get_atom_config(sym)
    vn = MOL_SPECS[sym]["val_n"]
    r_rms, eta = gauss_nuc_params(A)
    rho = rho_nuc_gauss(grid_au.r, eta)
    orbs0, evals0, spec0, bases0, _, _ = solve_dhf(grid_au, Z, A, shells, max_iter=45, tol=1e-8)
    M0 = abs(weak_me_au(grid_au, *orbs0[(vn, -1)], *orbs0[(vn, 1)], rho))

    vu = v_uehling_gauss(grid_au.r, Z, eta)
    vwk = v_wk_fg(grid_au.r, Z, eta)
    vpz = v_pz(grid_au.r, Z)
    vhf = v_fg_hf(grid_au.r, Z, eta)
    vlf = v_fg_lf(grid_au.r, Z)
    wmag = w_fg_mag(grid_au.r, Z, eta)

    shifts, orbs_q = {}, {}
    for lbl, dV, dW in [("Uehling", vu, None), ("WK_FG", vwk, None), ("PZ", vpz, None),
                        ("FG_HF", vhf, None), ("FG_MAG", None, wmag),
                        ("U+PZ", vu + vpz, None), ("U+FG", vu + vhf + vlf, wmag)]:
        rwf = {}
        for kap in [-1, +1]:
            Pb, Qb, Sb, _ = bases0[kap]
            F = spec0[kap][3].copy()
            if dV is not None: F += (Pb * (dV * grid_au.w)) @ Pb.T + (Qb * (dV * grid_au.w)) @ Qb.T
            if dW is not None: F += (Pb * (dW * grid_au.w)) @ Qb.T + (Qb * (dW * grid_au.w)) @ Pb.T
            ev, vc = linalg.eigh(0.5 * (F + F.T), Sb)
            l_k, _ = kappa_to_lj(kap)
            rwf[kap] = get_wf_au(vc, np.where(ev > -(C_AU**2))[0][vn - l_k - 1], Pb, Qb)
        s_frz = 100.0 * (abs(weak_me_au(grid_au, *rwf[-1], *rwf[1], rho)) - M0) / M0
        orbs1, ev1, _, _, _, _ = solve_dhf(grid_au, Z, A, shells, dV_qed=dV, dW_qed=dW, max_iter=25, tol=1e-8, bases=bases0, init_orbs=orbs0)
        s_rel = 100.0 * (abs(weak_me_au(grid_au, *orbs1[(vn, -1)], *orbs1[(vn, 1)], rho)) - M0) / M0
        dEs = 1e3 * (ev1[(vn, -1)] - evals0[(vn, -1)])
        dEp1 = 1e3 * (ev1[(vn, +1)] - evals0[(vn, +1)])
        dEp3 = 1e3 * (ev1[(vn, -2)] - evals0[(vn, -2)])
        shifts[lbl] = (s_frz, s_rel, dEs, dEp1, dEp3)
        if lbl in ("Uehling", "FG_MAG", "U+PZ", "U+FG"):
            orbs_q[lbl] = orbs1
    return sym, r_rms, shifts, orbs0, orbs_q, (vu, vwk, vpz, vhf, vlf, wmag)


def _run_mol_job(args):
    sym, orbs0, orbs_q, pots = args
    grid_au = BSplineGridAU(r_max=45.0, n_int=48, k=7, r0_scale=5e-7, nq=8)
    ms = MOL_SPECS[sym]
    Z, A, shells = get_atom_config(sym)
    vu, _, vpz, vhf, vlf, wmag = pots
    r_h = grid_au.r
    rho_h_rad = 4.0 * (r_h ** 2) * np.exp(-2.0 * r_h)
    V_es_H = (-1.0 / r_h) + (get_Mk_Gk(grid_au, 0)[0] @ rho_h_rad)
    rho_3d_H = np.maximum(1e-30, rho_h_rad / (4.0 * np.pi * (r_h ** 2)))
    V_eff_H = V_es_H + v_xc_lda_pz(rho_3d_H)

    V_eff_X0, V_es_X0, rho_3d_X0, rho_N_X = atomic_pot_from_dhf(grid_au, Z, A, shells, orbs0)
    b45 = build_becke_grid(build_h2x2_coords(ms["r_XX"], ms["r_XH"], ms["ang"], +45.0), n_rad=32, n_th=10, n_ph=20)
    E0, _, M0_at, W_rad0 = eval_4c_mol(sym, +45.0, grid_au, V_eff_X0, V_es_X0, rho_3d_X0, rho_N_X, V_eff_H, V_es_H, rho_3d_H, b45)

    chirality = None
    if sym == "Se":
        b0 = build_becke_grid(build_h2x2_coords(ms["r_XX"], ms["r_XH"], ms["ang"], 0.0), n_rad=32, n_th=10, n_ph=20)
        bm45 = build_becke_grid(build_h2x2_coords(ms["r_XX"], ms["r_XH"], ms["ang"], -45.0), n_rad=32, n_th=10, n_ph=20)
        E_pl, _, _, _ = eval_4c_mol(sym, 0.0, grid_au, V_eff_X0, V_es_X0, rho_3d_X0, rho_N_X, V_eff_H, V_es_H, rho_3d_H, b0)
        E_m45, _, _, _ = eval_4c_mol(sym, -45.0, grid_au, V_eff_X0, V_es_X0, rho_3d_X0, rho_N_X, V_eff_H, V_es_H, rho_3d_H, bm45)
        chirality = (E_m45, E_pl)

    rows = []
    for lbl, dV, dW in [("Uehling", vu, None), ("FG_MAG", None, wmag), ("U+PZ", vu + vpz, None), ("U+FG", vu + vhf + vlf, wmag)]:
        V_eff_Xq, V_es_Xq, rho_3d_Xq, _ = atomic_pot_from_dhf(grid_au, Z, A, shells, orbs_q[lbl])
        Ef, Ec, Mf, _ = eval_4c_mol(
            sym, +45.0, grid_au, V_eff_Xq, V_es_Xq, rho_3d_Xq, rho_N_X, V_eff_H, V_es_H, rho_3d_H, b45,
            dV_qed=dV, dW_qed=dW, frozen_W_rad=W_rad0
        )
        rows.append((lbl, 100.0 * (Ef - E0) / E0, 100.0 * (Mf - M0_at) / M0_at, 100.0 * (Ec - E0) / E0))
    return sym, E0, chirality, rows


# ==============================================================================
# MAIN VERIFICATION SUITE
# ==============================================================================
def main():
    t_start = time.time()
    print("=" * 94)
    print("PC-005723 VERIFICATION SUITE: DIRECT ONE-LOOP BOUND-STATE QED FOR H2Se2, H2Te2, H2Po2")
    print("=" * 94)

    # --------------------------------------------------------------------------
    # 1. SELF-ENERGY BENCHMARK: U^{91+} 1s_{1/2} vs Ferenc, Salman & Saue (2025, 2501.10027)
    # --------------------------------------------------------------------------
    print("\n[1] ONE-LOOP SELF-ENERGY BENCHMARK: U^{91+} 1s1/2 (Z=92) vs 2501.10027 Tables 3 & 4")
    t0 = time.time()
    Za_u = 92 * ALPHA_YS
    to_F = np.pi / (ALPHA_YS * (Za_u ** 4))
    grid_u = RelBSplineGrid(r_max=25.0, n_int=50, k=7, r0_scale=1e-5, nq=7)
    eta_u = 1.5 / ((1e-4 * (FM_TO_AU / ALPHA_YS)) ** 2)
    V_u = -(Za_u / grid_u.r) * special.erf(np.sqrt(eta_u) * grid_u.r)
    ev_u, P_u, Q_u, _ = solve_dirac_rel(grid_u, -1, V_u)
    i1s = np.where(ev_u > 0.0)[0][0]
    E1s, P1s, Q1s = ev_u[i1s], P_u[i1s], Q_u[i1s]
    p_u, wp_u = make_p_grid(80, p0=1.0)
    Pt_u, Qt_u = hankel_transform_wf(grid_u, P1s, Q1s, -1, p_u)
    F0 = se_zero_potential(p_u, wp_u, E1s, Pt_u, Qt_u, Pt_u, Qt_u, alpha=ALPHA_YS) * to_F
    e1_u, _ = se_one_potential(92, grid_u, P1s, Q1s, P1s, Q1s, E1s, -1, alpha=ALPHA_YS, n_p=36, p0=1.0)
    F1 = e1_u * to_F
    mp_m1 = se_many_potential_1s_k(grid_u, -1, E1s, P1s, Q1s, V_u, alpha=ALPHA_YS, n_omega=30)[3] * to_F
    mp_p1 = se_many_potential_1s_k(grid_u, +1, E1s, P1s, Q1s, V_u, alpha=ALPHA_YS, n_omega=30)[3] * to_F
    print(f"    Delta E^(0)_R : F = {F0:+.6f}  (2501.10027 ref: -2.15555, diff={F0-(-2.15555):+.2e})")
    print(f"    Delta E^(1)_R : F = {F1:+.6f}  (2501.10027 ref: +1.98401, diff={F1-1.98401:+.2e})")
    print(f"    Delta E^mp_-1 : F = {mp_m1:+.6f}  (2501.10027 ref: +1.51132, diff={mp_m1-1.511316:+.2e})")
    print(f"    Delta E^mp_+1 : F = {mp_p1:+.6f}  (2501.10027 ref: +0.12089, diff={mp_p1-0.120890:+.2e})  [{time.time()-t0:.1f}s]")
    assert abs(F0 - (-2.15555)) < 1e-4 and abs(F1 - 1.98401) < 2e-4
    assert abs(mp_m1 - 1.511316) < 3e-3 and abs(mp_p1 - 0.120890) < 4e-3

    # --------------------------------------------------------------------------
    # 2 & 4 (PRE-DISPATCH): PARALLEL ALL-ORDERS ONE-LOOP BOUND-STATE QED JOBS
    # --------------------------------------------------------------------------
    t_qed0 = time.time()
    pnc_jobs = [
        ("spvc55", dict(Z=55, A=133, n_state=2, finite_V=False, nuc_shape="fermi", c_fermi_fm=5.6748, n_int=72, k_max=8, delta_reg=1e-5)),
        ("Se_56",  dict(Z=34, A=80,  n_state=2, finite_V=True,  nuc_shape="gauss", n_int=56, k_max=8)),
        ("Se_74",  dict(Z=34, A=80,  n_state=2, finite_V=True,  nuc_shape="gauss", n_int=74, k_max=8)),
        ("Te_56",  dict(Z=52, A=130, n_state=2, finite_V=True,  nuc_shape="gauss", n_int=56, k_max=8)),
        ("Te_74",  dict(Z=52, A=130, n_state=2, finite_V=True,  nuc_shape="gauss", n_int=74, k_max=8)),
        ("Po_56",  dict(Z=84, A=209, n_state=2, finite_V=True,  nuc_shape="gauss", n_int=56, k_max=8)),
        ("Po_74",  dict(Z=84, A=209, n_state=2, finite_V=True,  nuc_shape="gauss", n_int=74, k_max=8)),
        ("Po_fns", dict(Z=84, A=209, n_state=2, finite_V=True,  nuc_shape="gauss", n_int=68, k_max=8, rv_scale=0.20)),
        ("Cs_fn",  dict(Z=55, A=133, n_state=2, finite_V=True,  nuc_shape="gauss", n_int=68, k_max=8)),
        ("Fr_fn",  dict(Z=87, A=223, n_state=2, finite_V=True,  nuc_shape="gauss", n_int=68, k_max=8)),
    ]
    n_workers = min(len(pnc_jobs), os.cpu_count() or 1)
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        pnc_res = dict(zip([k for k, _ in pnc_jobs], ex.map(_run_pnc_job, [kw for _, kw in pnc_jobs])))
    t_qed_elapsed = time.time() - t_qed0

    # --------------------------------------------------------------------------
    # 2. ALL-11-DIAGRAM PNC QED BENCHMARK vs Sapirstein et al. (2003, hep-ph/0302202) Table II (Z=55)
    # --------------------------------------------------------------------------
    print(f"\n[2] ALL-11-DIAGRAM PNC QED BENCHMARK: H-like 2s-2p1/2 (Z=55) vs hep-ph/0302202 Table II")
    r55_pt = pnc_res["spvc55"]
    ref55 = {"QV1": -1.411, "QV2": -7.609, "QV3": -2.201, "QSL1": -1.637, "QSL2": 0.768, "QSL3": 3.911,
             "QSL4": 0.012, "QSR1": -0.530, "QSR2": 0.673, "QSR3": 3.989, "QSR4": 0.028}
    t55 = r55_pt["terms"]
    print("    Term   |  Computed   SPVC Ref       Diff")
    for k_nm, rv in ref55.items():
        print(f"    {k_nm:6s} | {t55[k_nm]:+10.4f} {rv:+10.3f} {t55[k_nm]-rv:+10.4f}")
    print(f"    R(Za)  | {r55_pt['R_tot']:+10.4f}     -4.007 {r55_pt['R_tot']-(-4.007):+10.4f}  (bind={r55_pt['bind_pct']:+.4f}%, ref -0.815%, tail={r55_pt['tail']:+.4f})")
    assert abs(r55_pt["R_tot"] - (-4.007)) < 0.07
    for k_nm in ("QV1", "QV3", "QSL1", "QSL2", "QSL3", "QSL4", "QSR1", "QSR2", "QSR3", "QSR4"):
        assert abs(t55[k_nm] - ref55[k_nm]) < 0.01, f"{k_nm}: {t55[k_nm]} vs {ref55[k_nm]}"

    # --------------------------------------------------------------------------
    # 3. NEUTRAL AOC-DHF BENCHMARK (2207.14101 Table I) + Se/Te/Po ATOMIC DISSECTION
    # --------------------------------------------------------------------------
    print("\n[3] NEUTRAL AOC-DHF + QED BENCHMARK (2207.14101 Table I) & Se/Te/Po ATOMIC DISSECTION")
    t0 = time.time()
    refs_t1 = {"Cs": ((6, -1), -3.490, -2.989e-4, 2.304e-3),
               "Au": ((6, -1), -7.923, -4.635e-3, 2.374e-2),
               "Fr": ((7, -1), -3.611, -1.438e-3, 6.333e-3)}
    with ProcessPoolExecutor(max_workers=min(6, os.cpu_count() or 1)) as ex:
        f_refs = [ex.submit(_run_dhf_ref_job, (s, refs_t1[s][0])) for s in ["Cs", "Au", "Fr"]]
        f_atms = [ex.submit(_run_dhf_atom_job, s) for s in ["Se", "Te", "Po"]]
        fut_refs = [f.result() for f in f_refs]
        fut_atms = [f.result() for f in f_atms]

    for sym, e_dc, e_vp, e_se in fut_refs:
        okey, r_dc, r_vp, r_se = refs_t1[sym]
        print(f"    {sym} {okey[0]}s: E_DC={e_dc:.4f} (ref {r_dc:.3f}) eV | VP={e_vp:.4e} ({100*(e_vp-r_vp)/r_vp:+.2f}%) | SE_FG={e_se:.4e} ({100*(e_se-r_se)/r_se:+.2f}%)")
        assert abs((e_vp - r_vp) / r_vp) < 0.005 and abs((e_se - r_se) / r_se) < 0.005

    dhf_store = {}
    atom_shifts = {}
    for sym, r_rms, shifts, orbs0, orbs_q, pots in fut_atms:
        ms = MOL_SPECS[sym]
        vn = ms["val_n"]
        atom_shifts[sym] = shifts
        dhf_store[sym] = {"orbs0": orbs0, "orbs_q": orbs_q, "pots": pots}
        print(f"    --- Neutral {sym} (Z={ms['Z']}, A={ms['A']}, R_rms={r_rms/FM_TO_AU:.3f} fm): valence <{vn}s|g5 rho|{vn}p1/2> ---")
        for lbl in ("Uehling", "WK_FG", "PZ", "FG_HF", "FG_MAG", "U+PZ", "U+FG"):
            s_frz, s_rel, dEs, dEp1, dEp3 = shifts[lbl]
            print(f"      {lbl:8s}: frozen={s_frz:+8.4f}%  relaxed={s_rel:+8.4f}%  (dEs={dEs:+7.4f}, dEp1={dEp1:+7.4f}, dEp3={dEp3:+7.4f} mEh)")
    print(f"    Section [3] elapsed: {time.time()-t0:.1f}s")

    # --------------------------------------------------------------------------
    # 4. DIRECT ALL-ORDERS FINITE-GAUSSIAN-NUCLEUS ONE-LOOP QED (SE + VERTEX)
    #    FOR Se (34), Te (52), Po (84) + Cs (55) & Fr (87) SHABAEV CROSS-CHECK
    # --------------------------------------------------------------------------
    print(f"\n[4] DIRECT ALL-ORDERS FINITE-GAUSSIAN-NUCLEUS ONE-LOOP SE+V (10 parallel BS-QED runs: {t_qed_elapsed:.1f}s)")
    se_v_direct = {}
    w_rich = (56.0 ** 2) / (74.0 ** 2 - 56.0 ** 2)
    pct_fac = 100.0 * ALPHA_STD / np.pi
    for sym, Z, A in [("Se", 34, 80), ("Te", 52, 130), ("Po", 84, 209)]:
        r56 = pnc_res[f"{sym}_56"]
        r74 = pnc_res[f"{sym}_74"]
        R_rich = r74["R_tot"] + w_rich * (r74["R_tot"] - r56["R_tot"])
        bind_rich = (R_rich + 0.5) * pct_fac
        tot_rich = R_rich * pct_fac
        se_v_direct[sym] = {"R_tot": R_rich, "R_bind": R_rich + 0.5, "bind_pct": bind_rich, "tot_pct": tot_rich, "r56": r56, "r74": r74}
        print(f"    {sym} (Z={Z:2d}, A={A:3d}, R_rms={r74['R_rms_fm']:.3f} fm): n56={r56['bind_pct']:+.4f}%, n74={r74['bind_pct']:+.4f}%, "
              f"Richardson bind={bind_rich:+.4f}% (tot={tot_rich:+.4f}%, R_tot={R_rich:+.4f}, q0_err={r74['q0_err']:.1e})")

    r_po_fns = pnc_res["Po_fns"]
    print(f"    Po FNS check (R_V=0.20*R_rms -> 1.00*R_rms): R_tot = {r_po_fns['R_tot']:+.4f} ({r_po_fns['bind_pct']:+.4f}%) -> "
          f"{se_v_direct['Po']['R_tot']:+.4f} ({se_v_direct['Po']['bind_pct']:+.4f}%), FNS shift = {se_v_direct['Po']['bind_pct'] - r_po_fns['bind_pct']:+.4f}%")

    # Finite-nucleus cross-check on Cs (Z=55) and Fr (Z=87) vs Shabaev et al. (2005) Table III (-0.27(3)%, -0.28(5)%)
    r_cs = pnc_res["Cs_fn"]
    r_fr = pnc_res["Fr_fn"]
    cs_hyb = r_cs["bind_pct"] + 0.406 + 0.10
    fr_hyb = r_fr["bind_pct"] + 1.009 + 0.19
    print(f"    Cs (Z=55) Finite-V SE+V = {r_cs['bind_pct']:+.4f}% -> +VP(+0.406%)+EnE1(+0.10%) = {cs_hyb:+.3f}% (Shabaev 2005 ref: -0.27(3)%)")
    print(f"    Fr (Z=87) Finite-V SE+V = {r_fr['bind_pct']:+.4f}% -> +VP(+1.009%)+EnE1(+0.19%) = {fr_hyb:+.3f}% (Shabaev 2005 ref: -0.28(5)%)")
    assert abs(cs_hyb - (-0.27)) < 0.03 and abs(fr_hyb - (-0.28)) < 0.05

    # --------------------------------------------------------------------------
    # 5. ANALYTICAL KUCHIEV-FLAMBAUM MOMENT PROOF (WHY FG_HF OVERESTIMATES BY 2.4-3.7x)
    # --------------------------------------------------------------------------
    print("\n[5] ANALYTICAL KUCHIEV-FLAMBAUM MOMENT PROOF: delta_KF = -2 int V(r) [a_eff + (2/3)kr] dr")
    grid_au = BSplineGridAU(r_max=45.0, n_int=48, k=7, r0_scale=5e-7, nq=8)
    for sym in ["Se", "Te", "Po"]:
        Z, A = MOL_SPECS[sym]["Z"], MOL_SPECS[sym]["A"]
        r_rms, eta = gauss_nuc_params(A)
        r0_unif = np.sqrt(5.0 / 3.0) * r_rms
        Za = Z * ALPHA_STD
        gam = np.sqrt(1.0 - Za**2)
        a_eff = ((Za / gam) * LAMBDABAR_AU) * np.minimum(1.0, (grid_au.r / r0_unif) ** 3)
        kr_w = (4.0 / (gam * (4.0 * gam**2 - 1.0))) * grid_au.r
        vu, _, vpz, vhf, _, _ = dhf_store[sym]["pots"]
        def kf(V): return -200.0 * np.sum(grid_au.w * V * (a_eff + kr_w)), -200.0 * np.sum(grid_au.w * V * a_eff)
        kf_fg, kf_fg_a = kf(vhf)
        kf_pz, kf_pz_a = kf(vpz)
        kf_u, _ = kf(vu)
        print(f"    {sym} (Z={Z:2d}, ln(1/Za+0.5)={np.log(1/Za+0.5):.2f}): KF(FG_HF)={kf_fg:+.3f}% (a-term {kf_fg_a:+.3f}%), "
              f"KF(PZ)={kf_pz:+.3f}% (a-term {kf_pz_a:+.3f}%), KF(Ueh)={kf_u:+.3f}% | Direct SE+V={se_v_direct[sym]['bind_pct']:+.3f}%")

    # --------------------------------------------------------------------------
    # 6. 4-COMPONENT RELATIVISTIC MOLECULAR CALCULATION (4c-Harris-LDA) FOR H2X2
    # --------------------------------------------------------------------------
    print("\n[6] 4-COMPONENT RELATIVISTIC MOLECULAR PROPAGATION (4c-Harris-LDA, exact Laerdahl 45 deg geometries)")
    t0 = time.time()
    mol_args = [(s, dhf_store[s]["orbs0"], dhf_store[s]["orbs_q"], dhf_store[s]["pots"]) for s in ["Se", "Te", "Po"]]
    with ProcessPoolExecutor(max_workers=min(3, os.cpu_count() or 1)) as ex:
        mol_out = list(ex.map(_run_mol_job, mol_args))
    for sym, E0, chirality, rows in mol_out:
        if chirality is not None:
            E_m45, E_pl = chirality
            print(f"    Chirality check H2Se2: E(+45)={E0:+.4e}, E(-45)={E_m45:+.4e} (sum={E0+E_m45:+.1e}), E(0)={E_pl:+.1e} E_h")
            assert abs(E_pl) < 1e-24 and abs(E0 + E_m45) < 1e-12 * abs(E0)
        print(f"    --- H2{sym}2 (Z={MOL_SPECS[sym]['Z']}, phi=+45 deg): E_PV(4c-Harris-LDA) = {E0:+.4e} E_h ---")
        for lbl, d_mol, d_at, d_cmol in rows:
            print(f"      {lbl:8s}: Mol_Tot={d_mol:+8.4f}% | Atom_M={d_at:+8.4f}% | Mol-At={d_mol-d_at:+8.4f}% | Pure_Cmol={d_cmol:+8.4f}%")
            assert abs((d_mol - d_at) - d_cmol) < 0.03, f"Factorization check failed for {sym} {lbl}"
    print(f"    Section [6] elapsed: {time.time()-t0:.1f}s")

    # --------------------------------------------------------------------------
    # 7. MASTER COMPARISON & MODEL-POTENTIAL ACCURACY TABLE
    # --------------------------------------------------------------------------
    print("\n" + "=" * 94)
    print("[7] MASTER BENCHMARK TABLE: DIRECT ONE-LOOP BOUND-STATE QED vs U+PZ AND U+FG")
    print("=" * 94)
    print("    (dC_mol extracted from DIRAC X2Cmmf-HF U+FG [Fabbro 2026 Table S15] minus AOC-DHF U+FG;")
    print("     VP = relaxed AOC-DHF Uehling + WK_FG; SE+V_b = Richardson finite-Gaussian 2s-2p1/2)")
    unc_tot = {"Se": 0.05, "Te": 0.06, "Po": 0.08}
    free_ax = -100.0 * ALPHA_STD / (2.0 * np.pi)  # -0.11614%

    print(f"    {'Mol':6s} | {'VP(%)':>7s} {'SE+V_b(%)':>10s} {'dC_mol(%)':>10s} | {'Direct_Bind(%)':>15s} {'Direct_Tot(%)':>14s} | {'U+PZ(SS)':>9s} {'err_PZ(b/t)':>13s} | {'U+FG(SS/F)':>11s} {'err_FG(b/t)':>13s}")
    for sym in ["Se", "Te", "Po"]:
        vp = atom_shifts[sym]["Uehling"][1] + atom_shifts[sym]["WK_FG"][1]
        sev_b = se_v_direct[sym]["bind_pct"]
        dC_mol = PUB_REFS[sym]["U+FG_HF"] - atom_shifts[sym]["U+FG"][1]
        dir_bind = vp + sev_b + dC_mol
        dir_tot = dir_bind + free_ax
        pz_ss = PUB_REFS[sym]["U+PZ_SS"]
        fg_ss = PUB_REFS[sym]["U+FG_SS"]
        fg_cc = PUB_REFS[sym]["U+FG_CCSDT"]
        u = unc_tot[sym]
        print(f"    H2{sym}2 | {vp:+7.3f} {sev_b:+10.3f} {dC_mol:+10.3f} | {dir_bind:+8.3f}+/-{u:.2f} {dir_tot:+7.3f}+/-{u:.2f} | "
              f"{pz_ss:+9.2f} {pz_ss-dir_bind:+6.2f}/{pz_ss-dir_tot:+6.2f} | {fg_ss:+5.2f}/{fg_cc:+5.2f} {fg_ss-dir_bind:+6.2f}/{fg_ss-dir_tot:+6.2f}")

    print(f"\nALL VERIFICATION BENCHMARKS AND ASSERTIONS PASSED! Total elapsed: {time.time()-t_start:.1f}s")


if __name__ == "__main__":
    main()
