#!/usr/bin/env python3
"""
Self-contained offline verification script for Physics Commons PC-000210 (revised):
"Phase-Plane Thresholds for Conformality Distance, Jump-Free & Extremal TOV Bounds,
and Explicit Smooth Non-Conformal Equations of State Consistent with 2026 Data"

Dependencies: Python 3 standard library, numpy, scipy only. No network access.
Reproduces every analytical identity, published benchmark, numerical family extremum,
jump-free / C^1-continuous sound-speed realization, shifted-jump counterexample,
Seidov latent-heat analysis (and pre-PT softening counterexample), and
explicit smooth zero-FOPT non-conformal bypass EoS reported in SOLUTION.md and CHANGES.md.
Exits with code 0 iff all assertions pass.
"""

import math
import sys
import time
from bisect import bisect_right

import numpy as np
from scipy.optimize import brentq, minimize_scalar

# =============================================================================
# 0. EXACT PHYSICAL CONSTANTS & PUBLISHED MICROSCOPIC ANCHOR TABLES
# =============================================================================
# CODATA 2018 / IAU 2015 nominal constants
G_CGS = 6.67430e-8                   # cm^3 g^-1 s^-2
C_CGS = 2.99792458e10                # cm s^-1
GM_SUN_CGS = 1.3271244e26            # cm^3 s^-2
G_MSUN_C2_KM = GM_SUN_CGS / (C_CGS**2) / 1e5          # 1.476625038 km
MEV_FM3_TO_ERG_CM3 = 1.602176634e33  # erg cm^-3 per (MeV fm^-3)
G_C4_KM2_PER_MEVFM3 = (G_CGS / C_CGS**4) * MEV_FM3_TO_ERG_CM3 * 1e10
FOUR_PI_EPS_FACTOR = 4.0 * math.pi * G_C4_KM2_PER_MEVFM3 / G_MSUN_C2_KM
HBARC = 197.3269804                  # MeV fm
N_SAT = 0.16                         # fm^-3

# BPS crust table: columns [n/n_s, P (MeV/fm^3), eps (MeV/fm^3)]
# Source: Hebeler, Lattimer, Pethick, Schwenk (ApJ 773, 11, 2013, arXiv:1303.4662, Table 7;
# omitting the single typographical non-monotonic row n/n_0 = 6.250e-3 to give 77 strictly monotonic rows)
BPS_DATA = np.array([
    [2.956e-14, 6.303e-25, 4.385e-12], [2.975e-14, 6.303e-24, 4.407e-12],
    [3.069e-14, 6.303e-23, 4.547e-12], [4.369e-14, 7.551e-22, 6.472e-12],
    [6.187e-14, 8.737e-21, 9.150e-12], [1.700e-13, 1.061e-19, 2.516e-11],
    [7.937e-13, 3.632e-18, 1.183e-10], [4.331e-12, 1.186e-16, 6.416e-10],
    [3.934e-11, 6.081e-15, 5.825e-9],  [9.881e-11, 3.100e-14, 1.463e-8],
    [2.483e-10, 1.517e-13, 3.675e-8],  [6.235e-10, 7.183e-13, 9.228e-8],
    [1.566e-9,  3.286e-12, 2.319e-7],  [3.934e-9,  1.447e-11, 5.825e-7],
    [9.881e-9,  6.088e-11, 1.463e-6],  [2.483e-8,  2.441e-10, 3.676e-6],
    [3.125e-8,  3.282e-10, 4.627e-6],  [6.235e-8,  8.955e-10, 9.233e-6],
    [1.244e-7,  2.392e-9,  1.842e-5],  [2.482e-7,  6.278e-9,  3.676e-5],
    [4.953e-7,  1.625e-8,  7.337e-5],  [9.881e-7,  4.166e-8,  1.464e-4],
    [1.244e-6,  5.453e-8,  1.843e-4],  [1.972e-6,  1.017e-7,  2.922e-4],
    [3.125e-6,  1.890e-7,  4.631e-4],  [3.934e-6,  2.577e-7,  5.830e-4],
    [4.952e-6,  3.143e-7,  7.342e-4],  [6.235e-6,  4.281e-7,  9.245e-4],
    [9.881e-6,  7.938e-7,  1.465e-3],  [1.566e-5,  1.470e-6,  2.323e-3],
    [2.482e-5,  2.722e-6,  3.683e-3],  [3.125e-5,  3.533e-6,  4.637e-3],
    [3.934e-5,  4.807e-6,  5.836e-3],  [4.952e-5,  6.540e-6,  7.353e-3],
    [6.235e-5,  8.893e-6,  9.256e-3],  [7.850e-5,  1.209e-5,  1.166e-2],
    [9.881e-5,  1.562e-5,  1.468e-2],  [1.244e-4,  2.124e-5,  1.848e-2],
    [1.566e-4,  2.888e-5,  2.328e-2],  [1.972e-4,  3.713e-5,  2.931e-2],
    [2.482e-4,  5.048e-5,  3.692e-2],  [3.125e-4,  6.865e-5,  4.649e-2],
    [3.934e-4,  9.330e-5,  5.852e-2],  [4.953e-4,  1.269e-4,  7.376e-2],
    [6.235e-4,  1.621e-4,  9.284e-2],  [6.906e-4,  1.805e-4,  1.029e-1],
    [7.850e-4,  2.053e-4,  1.169e-1],  [9.881e-4,  2.791e-4,  1.473e-1],
    [1.244e-3,  3.630e-4,  1.855e-1],  [1.608e-3,  4.871e-4,  2.398e-1],
    [1.669e-3,  4.924e-4,  2.488e-1],  [1.954e-3,  5.212e-4,  2.917e-1],
    [2.469e-3,  5.678e-4,  3.688e-1],  [2.974e-3,  6.135e-4,  4.443e-1],
    [3.633e-3,  6.759e-4,  5.427e-1],  [4.464e-3,  7.601e-4,  6.673e-1],
    [5.491e-3,  8.731e-4,  8.207e-1],  [2.500e-2,  5.799e-3,  3.762],
    [5.000e-2,  1.166e-2,  7.530],     [7.500e-2,  2.085e-2,  11.30],
    [1.000e-1,  3.216e-2,  15.08],     [1.250e-1,  4.515e-2,  18.86],
    [1.500e-1,  5.961e-2,  22.64],     [1.750e-1,  7.544e-2,  26.42],
    [2.000e-1,  9.260e-2,  30.21],     [2.250e-1,  1.110e-1,  34.00],
    [2.500e-1,  1.308e-1,  37.79],     [2.750e-1,  1.518e-1,  41.58],
    [3.000e-1,  1.742e-1,  45.38],     [3.250e-1,  1.980e-1,  49.18],
    [3.500e-1,  2.231e-1,  52.98],     [3.750e-1,  2.497e-1,  56.78],
    [4.000e-1,  2.777e-1,  60.58],     [4.250e-1,  3.073e-1,  64.38],
    [4.500e-1,  3.385e-1,  68.19],     [4.750e-1,  3.713e-1,  72.00],
    [5.000e-1,  4.054e-1,  75.81],
])

# Chiral EFT soft and stiff tables up to n_L = 1.1 n_s = 0.176 fm^-3
# Source: Hebeler et al. (ApJ 773, 11, 2013, arXiv:1303.4662, Table 5)
CEFT_SOFT = np.array([
    [0.5792, 0.4470, 87.90], [0.7124, 0.7162, 108.2], [0.7861, 0.9094, 119.5],
    [0.8646, 1.154,  131.5], [0.9483, 1.464,  144.4], [1.0371, 1.851,  158.0],
    [1.1000, 2.163,  167.8],
])

CEFT_STIFF = np.array([
    [0.5792, 0.6960, 87.99], [0.7124, 1.150,  108.4], [0.7861, 1.473,  119.7],
    [0.8646, 1.880,  131.9], [0.9483, 2.392,  144.8], [1.0371, 3.028,  158.7],
    [1.1000, 3.542,  168.5],
])

# Partial-N3LO pQCD anchors at mu_H = 2.6 GeV (X = 3*Lambda_bar/(2*mu) in [1/2, 2])
# Source: Komoltsev & Kurkela (PRL 128, 202701, 2022, arXiv:2111.05350, Table I; X' = 2X in {1, 2, 4})
PQCD_ANCHORS = {
    0.5: dict(muH=2600.0, nH=6.14, pH=2334.0),
    1.0: dict(muH=2600.0, nH=6.47, pH=3823.0),
    2.0: dict(muH=2600.0, nH=6.87, pH=4284.0),
}


# =============================================================================
# 1. CORE PHYSICS ENGINE: TOV + TIDAL LOVE NUMBER + KOMOLTSEV-KURKELA pQCD
# =============================================================================
def pqcd_tension_index(muL, nL, pL, X=1.0, cs2_lim=1.0, anchor=None):
    """Komoltsev et al. (PRD 109, 094030, 2024, arXiv:2312.14127, Eq. 6) pQCD tension
    index I_pQCD in [0, 1] for arbitrary causal limit cs2_lim in (0, 1] (Gorda et al.
    JHEP 06, 002, 2023, arXiv:2303.02175, Sec. V Eqs. 37-38)."""
    a = anchor if anchor is not None else PQCD_ANCHORS[X]
    muH, nH, pH = a["muH"], a["nH"], a["pH"]
    if cs2_lim == 1.0:
        dp_min = 0.5 * nL * (muH**2 / muL - muL)
        dp_max = 0.5 * nH * (muH - muL**2 / muH)
    else:
        c = cs2_lim
        dp_min = (c / (1.0 + c)) * nL * (muH * (muH / muL)**(1.0 / c) - muL)
        dp_max = (c / (1.0 + c)) * nH * (muH - muL * (muL / muH)**(1.0 / c))
    return (pH - pL - dp_min) / (dp_max - dp_min)


def pqcd_is_allowed(muL, nL, pL, X=1.0, cs2_lim=1.0, anchor=None):
    """Full Komoltsev-Kurkela causal+stable+consistent check (muL < muH, causal density bound, 0<=I<=1)."""
    a = anchor if anchor is not None else PQCD_ANCHORS[X]
    muH, nH = a["muH"], a["nH"]
    if muL >= muH:
        return False, pqcd_tension_index(muL, nL, pL, X, cs2_lim, anchor)
    if nL * (muH / muL)**(1.0 / cs2_lim) > nH:
        return False, pqcd_tension_index(muL, nL, pL, X, cs2_lim, anchor)
    I_val = pqcd_tension_index(muL, nL, pL, X, cs2_lim, anchor)
    return (0.0 <= I_val <= 1.0), I_val


def pqcd_n3lo_star(mu_GeV, X):
    """Gorda, Komoltsev, Kurkela, Mazeliauskas (JHEP 06, 002, 2023, arXiv:2303.02175,
    Sec. III Eqs. 12-17) partial N3LO* pressure & number density (3 massless flavors,
    2-loop running alpha_s with Lambda_QCD = 378 MeV). Returns (n_H [fm^-3], p_H [MeV/fm^3])."""
    Nf, CA, CF, dA = 3.0, 3.0, 4.0 / 3.0, 8.0
    b0 = 11.0 - 2.0 * Nf / 3.0    # 9
    b1 = 102.0 - 38.0 * Nf / 3.0  # 64
    Lam_QCD = 0.378               # GeV (fixes alpha_s(2 GeV) = 0.2994)
    gammaE = 0.5772156649015329

    def alpha_s(Lam):
        t = 2.0 * math.log(Lam / Lam_QCD)
        return (4.0 * math.pi / (b0 * t)) * (1.0 - (b1 / (b0**2)) * math.log(t) / t)

    def p_GeV4(mu):
        muq = mu / 3.0
        a = alpha_s(2.0 * muq * X)
        p0 = 3.0 * (muq**4) / (4.0 * math.pi**2)
        p1 = -(2.0 / math.pi) * a * p0
        mE2 = (2.0 * a / math.pi) * Nf * muq**2
        c_hard = (284.0 * CA - 153.0 * CF
                  + 2.0 * Nf * (11.0 - 36.0 * gammaE + 48.0 * math.log(2.0))
                  + 12.0 * (11.0 * CA - 2.0 * Nf) * math.log(X))
        p2_hard = -(a**2) * (dA / (96.0 * CA * math.pi**2)) * c_hard * p0
        p2_soft = (dA * (mE2**2) / (128.0 * math.pi**2)) * (
            math.log(muq**2 / (4.0 * math.pi**2 * mE2)) + 6.6719)
        p3_soft = 0.26587 * (a * CA * dA * (mE2**2)) / ((8.0 * math.pi)**2)
        return p0 + p1 + p2_hard + p2_soft + p3_soft

    conv_n = (1000.0 / HBARC)**3
    conv_p = 1000.0 * conv_n
    p_val = p_GeV4(mu_GeV) * conv_p
    dmu = 1e-5
    n_val = ((p_GeV4(mu_GeV + dmu) - p_GeV4(mu_GeV - dmu)) / (2.0 * dmu)) * conv_n
    return n_val, p_val


def make_low_arrays(which="soft"):
    ceft = CEFT_STIFF if which == "stiff" else CEFT_SOFT
    full = np.vstack([BPS_DATA, ceft])
    return full[:, 0] * N_SAT, full[:, 1], full[:, 2]


_LOW_CACHE = {}


def get_low_data(which="soft"):
    """Cache precomputed BPS + cEFT log-log interpolation tables (lossless)."""
    if which not in _LOW_CACHE:
        n_low, p_low, e_low = make_low_arrays(which)
        pl = [float(x) for x in p_low]
        el = [float(x) for x in e_low]
        lpl = [math.log(x) for x in p_low]
        lel = [math.log(x) for x in e_low]
        nm2 = len(pl) - 2
        inv_dlp = [1.0 / (lpl[i + 1] - lpl[i]) for i in range(len(pl) - 1)]
        dle = [lel[i + 1] - lel[i] for i in range(len(pl) - 1)]
        slope_le = [(lpl[i + 1] - lpl[i]) / dle[i] for i in range(len(pl) - 1)]
        cs2_L = (pl[-1] / el[-1]) * slope_le[-1]
        _LOW_CACHE[which] = (pl, el, lpl, lel, nm2, inv_dlp, dle, slope_le, float(n_low[-1]), cs2_L)
    return _LOW_CACHE[which]


def ceft_boundary_cs2(which="soft"):
    """Exact left-hand thermodynamic sound speed c_s^2(n_L^-) of the log-log cEFT table at n_L = 1.1 n_s."""
    return get_low_data(which)[9]


def make_fast_tab_eval(p_arr, e_arr, cs2_arr):
    pl = [float(x) for x in p_arr]
    el = [float(x) for x in e_arr]
    cl = [float(x) for x in cs2_arr]
    n_m2 = len(pl) - 2
    inv_dp = [1.0 / (pl[i + 1] - pl[i]) for i in range(len(pl) - 1)]
    de = [el[i + 1] - el[i] for i in range(len(pl) - 1)]
    dc = [cl[i + 1] - cl[i] for i in range(len(pl) - 1)]
    _bisect = bisect_right
    cache = [n_m2]

    def fn(p):
        idx = cache[0]
        if not (pl[idx] <= p < pl[idx + 1]):
            if idx > 0 and pl[idx - 1] <= p < pl[idx]:
                idx -= 1
            else:
                idx = _bisect(pl, p) - 1
                if idx < 0:
                    idx = 0
                elif idx > n_m2:
                    idx = n_m2
            cache[0] = idx
        t = (p - pl[idx]) * inv_dp[idx]
        return el[idx] + t * de[idx], cl[idx] + t * dc[idx]

    return fn


def make_hermite_p_eval(p_arr, e_arr, cs2_arr):
    """C^1-in-eps(p) cubic Hermite interpolant matching de/dp = 1/cs2 at every knot.
    Guarantees exact thermodynamic consistency dp/de == cs2(p) at every interior p."""
    pl = [float(x) for x in p_arr]
    el = [float(x) for x in e_arr]
    dl = [1.0 / float(x) for x in cs2_arr]
    n = len(pl) - 1
    n_m2 = n - 1
    dp_arr = [pl[i + 1] - pl[i] for i in range(n)]
    inv_dp = [1.0 / h for h in dp_arr]
    a0 = el[:-1]
    a1 = [dl[i] * dp_arr[i] for i in range(n)]
    a2 = [3.0 * (el[i + 1] - el[i]) - (2.0 * dl[i] + dl[i + 1]) * dp_arr[i] for i in range(n)]
    a3 = [2.0 * (el[i] - el[i + 1]) + (dl[i] + dl[i + 1]) * dp_arr[i] for i in range(n)]
    _bisect = bisect_right
    cache = [n_m2]

    def fn(p):
        idx = cache[0]
        if not (pl[idx] <= p < pl[idx + 1]):
            if idx > 0 and pl[idx - 1] <= p < pl[idx]:
                idx -= 1
            else:
                idx = _bisect(pl, p) - 1
                if idx < 0:
                    idx = 0
                elif idx > n_m2:
                    idx = n_m2
            cache[0] = idx
        h_inv = inv_dp[idx]
        t = (p - pl[idx]) * h_inv
        e_val = a0[idx] + t * (a1[idx] + t * (a2[idx] + t * a3[idx]))
        dedp = (a1[idx] + t * (2.0 * a2[idx] + 3.0 * t * a3[idx])) * h_inv
        return e_val, 1.0 / dedp

    return fn


def make_analytic_cos_ramp_eval(p0, e0, r_w, ca, cb):
    """Closed-form analytic cosine-blend segment:
      cs2(e) = ca + (cb - ca) * 0.5 * (1 - cos(pi * (e - e0) / r_w))
      p(e)   = p0 + 0.5*(ca + cb)*(e - e0) - 0.5*(cb - ca)*(r_w/pi)*sin(pi*(e - e0)/r_w)
    Inverted via table guess + Newton-Raphson to <1e-13 (exact dp/de == cs2)."""
    half_sum = 0.5 * (ca + cb)
    half_diff = 0.5 * (cb - ca)
    pi_inv_rw = math.pi / r_w
    coeff_sin = half_diff * (r_w / math.pi)
    _sin = math.sin
    _cos = math.cos
    n_tab = 64
    du_tab = [r_w * k / n_tab for k in range(n_tab + 1)]
    p_tab = [p0 + half_sum * u - coeff_sin * _sin(pi_inv_rw * u) for u in du_tab]
    p_end = p_tab[-1]
    n_m2 = n_tab - 1
    inv_dp = [1.0 / (p_tab[i + 1] - p_tab[i]) for i in range(n_tab)]
    du_step = r_w / n_tab
    _bisect = bisect_right
    cache = [n_m2]

    def fn(p):
        if p <= p0:
            return e0, ca
        if p >= p_end:
            return e0 + r_w, cb
        idx = cache[0]
        if not (p_tab[idx] <= p < p_tab[idx + 1]):
            if idx > 0 and p_tab[idx - 1] <= p < p_tab[idx]:
                idx -= 1
            else:
                idx = _bisect(p_tab, p) - 1
                if idx < 0:
                    idx = 0
                elif idx > n_m2:
                    idx = n_m2
            cache[0] = idx
        u = du_tab[idx] + (p - p_tab[idx]) * inv_dp[idx] * du_step
        for _ in range(4):
            arg = pi_inv_rw * u
            res = p0 + half_sum * u - coeff_sin * _sin(arg) - p
            cs2 = half_sum - half_diff * _cos(arg)
            du = res / cs2
            u -= du
            if abs(du) <= 1e-13 * (1.0 + u):
                break
        if u < 0.0:
            u = 0.0
        elif u > r_w:
            u = r_w
        return e0 + u, half_sum - half_diff * _cos(pi_inv_rw * u)

    return fn, p_end


def make_analytic_cosine_arc_eval(e_cut, th_cut, Rc_w):
    """Closed-form analytic cosine arc:
      e(th)   = e_cut * exp(th - th_cut)
      p(th)   = e(th) * (1/3 - Rc_w * cos(th))
      cs2(th) = 1/3 - Rc_w * cos(th) + Rc_w * sin(th)
    Guarantees d_c == Rc_w and dp/de == cs2 to <1e-12 everywhere."""
    n_tab = 128
    ths = [th_cut + (math.pi - th_cut) * k / n_tab for k in range(n_tab + 1)]
    _exp = math.exp
    _cos = math.cos
    _sin = math.sin
    p_tab = [e_cut * _exp(t - th_cut) * (1.0 / 3.0 - Rc_w * _cos(t)) for t in ths]
    p_lo, p_hi = p_tab[0], p_tab[-1]
    e_hi = e_cut * _exp(math.pi - th_cut)
    n_m2 = n_tab - 1
    inv_dp = [1.0 / (p_tab[i + 1] - p_tab[i]) for i in range(n_tab)]
    dth_step = (math.pi - th_cut) / n_tab
    _bisect = bisect_right
    cache = [n_m2]

    def fn(p):
        if p <= p_lo:
            return e_cut, 1.0 / 3.0 - Rc_w * _cos(th_cut) + Rc_w * _sin(th_cut)
        if p >= p_hi:
            return e_hi, 1.0 / 3.0 + Rc_w
        idx = cache[0]
        if not (p_tab[idx] <= p < p_tab[idx + 1]):
            if idx > 0 and p_tab[idx - 1] <= p < p_tab[idx]:
                idx -= 1
            else:
                idx = _bisect(p_tab, p) - 1
                if idx < 0:
                    idx = 0
                elif idx > n_m2:
                    idx = n_m2
            cache[0] = idx
        th = ths[idx] + (p - p_tab[idx]) * inv_dp[idx] * dth_step
        for _ in range(4):
            e_t = e_cut * _exp(th - th_cut)
            c_t = _cos(th)
            s_t = _sin(th)
            res = e_t * (1.0 / 3.0 - Rc_w * c_t) - p
            dp_dth = e_t * (1.0 / 3.0 - Rc_w * c_t + Rc_w * s_t)
            dth = res / dp_dth
            th -= dth
            if abs(dth) <= 1e-13:
                break
        e_t = e_cut * _exp(th - th_cut)
        return e_t, 1.0 / 3.0 - Rc_w * _cos(th) + Rc_w * _sin(th)

    return fn, p_lo, p_hi, e_hi


class PiecewiseEOS:
    """Segment-by-segment EoS supporting exact discontinuous FOPT jump conditions."""

    def __init__(self, low_which="soft", core_segments=None):
        (self.p_low, self.e_low, self.lp_low, self.le_low, self.n_low_m2,
         self.inv_dlp, self.dle, self.slope_le, self.nL, self.cs2_L) = get_low_data(low_which)
        self.pL = self.p_low[-1]
        self.eL = self.e_low[-1]
        self.muL = (self.eL + self.pL) / self.nL
        self.segments = core_segments or []
        self.p_bounds = [seg[0] for seg in self.segments]
        self.seg_fns = [seg[2] for seg in self.segments]
        self.seg_lims = [(seg[0], seg[1]) for seg in self.segments]

    def eval_low(self, p):
        if p <= self.p_low[0]:
            return self.e_low[0] * math.sqrt(p / self.p_low[0]), 1e-4
        idx = bisect_right(self.p_low, p) - 1
        if idx < 0:
            idx = 0
        elif idx > self.n_low_m2:
            idx = self.n_low_m2
        t = (math.log(p) - self.lp_low[idx]) * self.inv_dlp[idx]
        e = math.exp(self.le_low[idx] + t * self.dle[idx])
        cs2 = (p / e) * self.slope_le[idx]
        return e, cs2 if cs2 > 1e-6 else 1e-6

    def eval_in_seg(self, p, seg_idx):
        if seg_idx < 0:
            return self.eval_low(p)
        p_lo, p_hi = self.seg_lims[seg_idx]
        if p < p_lo:
            p = p_lo
        elif p > p_hi:
            p = p_hi
        return self.seg_fns[seg_idx](p)

    def find_seg(self, p):
        if p <= self.pL:
            return -1
        idx = bisect_right(self.p_bounds, p) - 1
        return 0 if idx < 0 else idx


def solve_tov_tidal(eos, pc, compute_tidal=True, dr_max=0.05, p_surf=1e-11, sp_fac=None):
    """Adaptive segment-by-segment RK4 TOV + Hinderer/Postnikov tidal Love number solver
    with exact FOPT jump Delta_y = -4*pi*r^3*(e_in - e_out)/(m + 4*pi*r^3*p).
    Uses lossless k1 reuse and inlined low-density cursor lookup (bit-for-bit identical)."""
    pc = float(pc)
    seg = eos.find_seg(pc)
    ec, _ = eos.eval_in_seg(pc, seg)
    c_m = FOUR_PI_EPS_FACTOR
    g_m = G_MSUN_C2_KM
    two_g = 2.0 * g_m
    gc_m = g_m * c_m

    r = 1e-4
    m = (c_m / 3.0) * ec * (r * r * r)
    A0 = g_m * (c_m / 3.0) * ec * (ec + pc) * (1.0 + 3.0 * pc / ec)
    p = pc - 0.5 * A0 * r * r
    y = 2.0

    p_bounds = eos.p_bounds
    seg_fns = eos.seg_fns
    seg_lims = eos.seg_lims
    p_low = eos.p_low
    e_low = eos.e_low
    lp_low = eos.lp_low
    le_low = eos.le_low
    inv_dlp = eos.inv_dlp
    dle = eos.dle
    slope_le = eos.slope_le
    n_low_m2 = eos.n_low_m2
    p_low0 = p_low[0]
    e_low0 = e_low[0]
    _log = math.log
    _exp = math.exp
    _sqrt = math.sqrt
    _bisect = bisect_right

    if not compute_tidal:
        sp_f = 0.03 if sp_fac is None else sp_fac
        max_steps = 120000 if sp_f < 0.02 else 30000
        steps = 0
        # Phase 1: core segments (seg >= 0)
        while seg >= 0 and p > p_surf and steps < max_steps:
            p_lo, p_hi = seg_lims[seg]
            fn = seg_fns[seg]
            p_target = p_bounds[seg]
            while steps < max_steps and p > p_surf:
                steps += 1
                pc1 = p_lo if p < p_lo else (p_hi if p > p_hi else p)
                e1, _ = fn(pc1)
                r2 = r * r
                dm1 = c_m * r2 * e1
                fm1 = 1.0 - two_g * m / r
                dp1 = -g_m * (e1 + p) * (m + c_m * r2 * r * p) / (r2 * fm1) if fm1 > 1e-9 else -1e9
                dr = dr_max
                if dp1 < 0.0:
                    sp = sp_f * p / (-dp1)
                    if sp < dr:
                        dr = sp
                sr = 0.25 * r
                if sr < dr:
                    dr = sr
                if dr < 1e-6:
                    dr = 1e-6
                if dp1 < 0.0 and p + dp1 * dr <= p_target:
                    dr_hit = (p - p_target) / (-dp1)
                    for _it in range(3):
                        hd = 0.5 * dr_hit
                        rh = r + hd; mh = m + hd * dm1; ph = p + hd * dp1
                        pc_ = p_lo if ph < p_lo else (p_hi if ph > p_hi else ph)
                        e2, _ = fn(pc_); r2 = rh * rh; dm2 = c_m * r2 * e2
                        fm2 = 1.0 - two_g * mh / rh
                        dp2 = -g_m * (e2 + ph) * (mh + c_m * r2 * rh * ph) / (r2 * fm2) if fm2 > 1e-9 else -1e9
                        mh = m + hd * dm2; ph = p + hd * dp2
                        pc_ = p_lo if ph < p_lo else (p_hi if ph > p_hi else ph)
                        e3, _ = fn(pc_); dm3 = c_m * r2 * e3
                        fm3 = 1.0 - two_g * mh / rh
                        dp3 = -g_m * (e3 + ph) * (mh + c_m * r2 * rh * ph) / (r2 * fm3) if fm3 > 1e-9 else -1e9
                        rf = r + dr_hit; mf = m + dr_hit * dm3; pf = p + dr_hit * dp3
                        pc_ = p_lo if pf < p_lo else (p_hi if pf > p_hi else pf)
                        e4, _ = fn(pc_); r2 = rf * rf; dm4 = c_m * r2 * e4
                        fm4 = 1.0 - two_g * mf / rf
                        dp4 = -g_m * (e4 + pf) * (mf + c_m * r2 * rf * pf) / (r2 * fm4) if fm4 > 1e-9 else -1e9
                        s6 = dr_hit / 6.0
                        rt = rf; mt = m + s6 * (dm1 + 2.0 * (dm2 + dm3) + dm4); pt = p + s6 * (dp1 + 2.0 * (dp2 + dp3) + dp4)
                        if abs(pt - p_target) <= 1e-11 * (1.0 + p_target):
                            break
                        ptc = pt if pt > p_target else p_target
                        pc_ = p_lo if ptc < p_lo else (p_hi if ptc > p_hi else ptc)
                        et, _ = fn(pc_); rt2 = rt * rt
                        dpt = -g_m * (et + pt) * (mt + c_m * rt2 * rt * pt) / (rt2 * (1.0 - two_g * mt / rt))
                        if dpt < 0.0:
                            dr_hit = max(1e-12, dr_hit + (p_target - pt) / dpt)
                    hd = 0.5 * dr_hit
                    rh = r + hd; mh = m + hd * dm1; ph = p + hd * dp1
                    pc_ = p_lo if ph < p_lo else (p_hi if ph > p_hi else ph)
                    e2, _ = fn(pc_); r2 = rh * rh; dm2 = c_m * r2 * e2
                    fm2 = 1.0 - two_g * mh / rh
                    dp2 = -g_m * (e2 + ph) * (mh + c_m * r2 * rh * ph) / (r2 * fm2) if fm2 > 1e-9 else -1e9
                    mh = m + hd * dm2; ph = p + hd * dp2
                    pc_ = p_lo if ph < p_lo else (p_hi if ph > p_hi else ph)
                    e3, _ = fn(pc_); dm3 = c_m * r2 * e3
                    fm3 = 1.0 - two_g * mh / rh
                    dp3 = -g_m * (e3 + ph) * (mh + c_m * r2 * rh * ph) / (r2 * fm3) if fm3 > 1e-9 else -1e9
                    rf = r + dr_hit; mf = m + dr_hit * dm3; pf = p + dr_hit * dp3
                    pc_ = p_lo if pf < p_lo else (p_hi if pf > p_hi else pf)
                    e4, _ = fn(pc_); r2 = rf * rf; dm4 = c_m * r2 * e4
                    fm4 = 1.0 - two_g * mf / rf
                    dp4 = -g_m * (e4 + pf) * (mf + c_m * r2 * rf * pf) / (r2 * fm4) if fm4 > 1e-9 else -1e9
                    s6 = dr_hit / 6.0
                    r = rf; m += s6 * (dm1 + 2.0 * (dm2 + dm3) + dm4); p = p_target
                    seg -= 1
                    break
                else:
                    hd = 0.5 * dr
                    rh = r + hd; mh = m + hd * dm1; ph = p + hd * dp1
                    pc_ = p_lo if ph < p_lo else (p_hi if ph > p_hi else ph)
                    e2, _ = fn(pc_); r2 = rh * rh; dm2 = c_m * r2 * e2
                    fm2 = 1.0 - two_g * mh / rh
                    dp2 = -g_m * (e2 + ph) * (mh + c_m * r2 * rh * ph) / (r2 * fm2) if fm2 > 1e-9 else -1e9
                    mh = m + hd * dm2; ph = p + hd * dp2
                    pc_ = p_lo if ph < p_lo else (p_hi if ph > p_hi else ph)
                    e3, _ = fn(pc_); dm3 = c_m * r2 * e3
                    fm3 = 1.0 - two_g * mh / rh
                    dp3 = -g_m * (e3 + ph) * (mh + c_m * r2 * rh * ph) / (r2 * fm3) if fm3 > 1e-9 else -1e9
                    rf = r + dr; mf = m + dr * dm3; pf = p + dr * dp3
                    pc_ = p_lo if pf < p_lo else (p_hi if pf > p_hi else pf)
                    e4, _ = fn(pc_); r2 = rf * rf; dm4 = c_m * r2 * e4
                    fm4 = 1.0 - two_g * mf / rf
                    dp4 = -g_m * (e4 + pf) * (mf + c_m * r2 * rf * pf) / (r2 * fm4) if fm4 > 1e-9 else -1e9
                    s6 = dr / 6.0
                    r = rf; m += s6 * (dm1 + 2.0 * (dm2 + dm3) + dm4); p += s6 * (dp1 + 2.0 * (dp2 + dp3) + dp4)

        # Phase 2: crust + cEFT (seg == -1), fully inlined with cached index
        idx = n_low_m2
        while p > p_surf and steps < max_steps:
            steps += 1
            if p <= p_low0:
                e1 = e_low0 * _sqrt(p / p_low0)
            else:
                if not (p_low[idx] <= p < p_low[idx + 1]):
                    if idx > 0 and p_low[idx - 1] <= p < p_low[idx]:
                        idx -= 1
                    else:
                        idx = _bisect(p_low, p) - 1
                        if idx < 0:
                            idx = 0
                        elif idx > n_low_m2:
                            idx = n_low_m2
                e1 = _exp(le_low[idx] + (_log(p) - lp_low[idx]) * inv_dlp[idx] * dle[idx])
            r2 = r * r
            dm1 = c_m * r2 * e1
            fm1 = 1.0 - two_g * m / r
            dp1 = -g_m * (e1 + p) * (m + c_m * r2 * r * p) / (r2 * fm1) if fm1 > 1e-9 else -1e9
            dr = dr_max
            if dp1 < 0.0:
                sp = sp_f * p / (-dp1)
                if sp < dr:
                    dr = sp
            sr = 0.25 * r
            if sr < dr:
                dr = sr
            if dr < 1e-6:
                dr = 1e-6
            if dp1 < 0.0 and p + dp1 * dr <= p_surf:
                dr_hit = (p - p_surf) / (-dp1)
                for _it in range(3):
                    hd = 0.5 * dr_hit
                    rh = r + hd; mh = m + hd * dm1; ph = p + hd * dp1
                    e2, _ = eos.eval_low(ph); r2 = rh * rh; dm2 = c_m * r2 * e2
                    fm2 = 1.0 - two_g * mh / rh
                    dp2 = -g_m * (e2 + ph) * (mh + c_m * r2 * rh * ph) / (r2 * fm2) if fm2 > 1e-9 else -1e9
                    mh = m + hd * dm2; ph = p + hd * dp2
                    e3, _ = eos.eval_low(ph); dm3 = c_m * r2 * e3
                    fm3 = 1.0 - two_g * mh / rh
                    dp3 = -g_m * (e3 + ph) * (mh + c_m * r2 * rh * ph) / (r2 * fm3) if fm3 > 1e-9 else -1e9
                    rf = r + dr_hit; mf = m + dr_hit * dm3; pf = p + dr_hit * dp3
                    e4, _ = eos.eval_low(pf); r2 = rf * rf; dm4 = c_m * r2 * e4
                    fm4 = 1.0 - two_g * mf / rf
                    dp4 = -g_m * (e4 + pf) * (mf + c_m * r2 * rf * pf) / (r2 * fm4) if fm4 > 1e-9 else -1e9
                    s6 = dr_hit / 6.0
                    rt = rf; mt = m + s6 * (dm1 + 2.0 * (dm2 + dm3) + dm4); pt = p + s6 * (dp1 + 2.0 * (dp2 + dp3) + dp4)
                    if abs(pt - p_surf) <= 1e-11 * (1.0 + p_surf):
                        break
                    et, _ = eos.eval_low(pt if pt > p_surf else p_surf)
                    rt2 = rt * rt
                    dpt = -g_m * (et + pt) * (mt + c_m * rt2 * rt * pt) / (rt2 * (1.0 - two_g * mt / rt))
                    if dpt < 0.0:
                        dr_hit = max(1e-12, dr_hit + (p_surf - pt) / dpt)
                hd = 0.5 * dr_hit
                rh = r + hd; mh = m + hd * dm1; ph = p + hd * dp1
                e2, _ = eos.eval_low(ph); r2 = rh * rh; dm2 = c_m * r2 * e2
                fm2 = 1.0 - two_g * mh / rh
                dp2 = -g_m * (e2 + ph) * (mh + c_m * r2 * rh * ph) / (r2 * fm2) if fm2 > 1e-9 else -1e9
                mh = m + hd * dm2; ph = p + hd * dp2
                e3, _ = eos.eval_low(ph); dm3 = c_m * r2 * e3
                fm3 = 1.0 - two_g * mh / rh
                dp3 = -g_m * (e3 + ph) * (mh + c_m * r2 * rh * ph) / (r2 * fm3) if fm3 > 1e-9 else -1e9
                rf = r + dr_hit; mf = m + dr_hit * dm3; pf = p + dr_hit * dp3
                e4, _ = eos.eval_low(pf); r2 = rf * rf; dm4 = c_m * r2 * e4
                fm4 = 1.0 - two_g * mf / rf
                dp4 = -g_m * (e4 + pf) * (mf + c_m * r2 * rf * pf) / (r2 * fm4) if fm4 > 1e-9 else -1e9
                s6 = dr_hit / 6.0
                r = rf; m += s6 * (dm1 + 2.0 * (dm2 + dm3) + dm4); p = p_surf
                break
            else:
                hd = 0.5 * dr
                rh = r + hd; mh = m + hd * dm1; ph = p + hd * dp1
                if ph <= p_low0:
                    e2 = e_low0 * _sqrt(ph / p_low0)
                else:
                    i2 = idx
                    if not (p_low[i2] <= ph < p_low[i2 + 1]):
                        if i2 > 0 and p_low[i2 - 1] <= ph < p_low[i2]:
                            i2 -= 1
                        else:
                            i2 = _bisect(p_low, ph) - 1
                            if i2 < 0:
                                i2 = 0
                            elif i2 > n_low_m2:
                                i2 = n_low_m2
                    e2 = _exp(le_low[i2] + (_log(ph) - lp_low[i2]) * inv_dlp[i2] * dle[i2])
                r2 = rh * rh; dm2 = c_m * r2 * e2
                fm2 = 1.0 - two_g * mh / rh
                dp2 = -g_m * (e2 + ph) * (mh + c_m * r2 * rh * ph) / (r2 * fm2) if fm2 > 1e-9 else -1e9
                mh = m + hd * dm2; ph = p + hd * dp2
                if ph <= p_low0:
                    e3 = e_low0 * _sqrt(ph / p_low0)
                else:
                    i3 = idx
                    if not (p_low[i3] <= ph < p_low[i3 + 1]):
                        if i3 > 0 and p_low[i3 - 1] <= ph < p_low[i3]:
                            i3 -= 1
                        else:
                            i3 = _bisect(p_low, ph) - 1
                            if i3 < 0:
                                i3 = 0
                            elif i3 > n_low_m2:
                                i3 = n_low_m2
                    e3 = _exp(le_low[i3] + (_log(ph) - lp_low[i3]) * inv_dlp[i3] * dle[i3])
                dm3 = c_m * r2 * e3
                fm3 = 1.0 - two_g * mh / rh
                dp3 = -g_m * (e3 + ph) * (mh + c_m * r2 * rh * ph) / (r2 * fm3) if fm3 > 1e-9 else -1e9
                rf = r + dr; mf = m + dr * dm3; pf = p + dr * dp3
                if pf <= p_low0:
                    e4 = e_low0 * _sqrt(pf / p_low0)
                else:
                    i4 = idx
                    if not (p_low[i4] <= pf < p_low[i4 + 1]):
                        if i4 > 0 and p_low[i4 - 1] <= pf < p_low[i4]:
                            i4 -= 1
                        else:
                            i4 = _bisect(p_low, pf) - 1
                            if i4 < 0:
                                i4 = 0
                            elif i4 > n_low_m2:
                                i4 = n_low_m2
                    e4 = _exp(le_low[i4] + (_log(pf) - lp_low[i4]) * inv_dlp[i4] * dle[i4])
                r2 = rf * rf; dm4 = c_m * r2 * e4
                fm4 = 1.0 - two_g * mf / rf
                dp4 = -g_m * (e4 + pf) * (mf + c_m * r2 * rf * pf) / (r2 * fm4) if fm4 > 1e-9 else -1e9
                s6 = dr / 6.0
                r = rf; m += s6 * (dm1 + 2.0 * (dm2 + dm3) + dm4); p += s6 * (dp1 + 2.0 * (dp2 + dp3) + dp4)
        return m, r, float("nan")

    # compute_tidal = True
    sp_f = 0.025 if sp_fac is None else sp_fac
    max_steps = 120000 if sp_f < 0.02 else 30000
    low_cache = [n_low_m2]

    def eval_low_fast(p_):
        if p_ <= p_low0:
            return e_low0 * _sqrt(p_ / p_low0), 1e-4
        idx = low_cache[0]
        if not (p_low[idx] <= p_ < p_low[idx + 1]):
            if idx > 0 and p_low[idx - 1] <= p_ < p_low[idx]:
                idx -= 1
            else:
                idx = _bisect(p_low, p_) - 1
                if idx < 0:
                    idx = 0
                elif idx > n_low_m2:
                    idx = n_low_m2
            low_cache[0] = idx
        e_ = _exp(le_low[idx] + (_log(p_) - lp_low[idx]) * inv_dlp[idx] * dle[idx])
        cs2_ = (p_ / e_) * slope_le[idx]
        return e_, cs2_ if cs2_ > 1e-6 else 1e-6

    def derivs(r_, m_, p_, y_, s_):
        if s_ < 0:
            e_, cs2_ = eval_low_fast(p_)
        else:
            p_lo, p_hi = seg_lims[s_]
            pc_ = p_lo if p_ < p_lo else (p_hi if p_ > p_hi else p_)
            e_, cs2_ = seg_fns[s_](pc_)
        r2 = r_ * r_
        dm = c_m * r2 * e_
        fm = 1.0 - two_g * m_ / r_
        if fm <= 1e-9:
            return dm, -1e9, 0.0
        mp = m_ + c_m * r2 * r_ * p_
        elam = 1.0 / fm
        dp = -g_m * (e_ + p_) * mp * elam / r2
        F = (1.0 - gc_m * r2 * (e_ - p_)) * elam
        dnu_dr = two_g * mp * elam / r2
        Q = gc_m * (5.0 * e_ + 9.0 * p_ + (e_ + p_) / cs2_) * elam - 6.0 * elam / r2 - dnu_dr * dnu_dr
        dy = -(y_ * y_ + y_ * F + r2 * Q) / r_
        return dm, dp, dy

    def rk4_mpy_k1(r_, m_, p_, y_, dr_, s_, k1m, k1p, k1y):
        hd = 0.5 * dr_
        k2m, k2p, k2y = derivs(r_ + hd, m_ + hd * k1m, p_ + hd * k1p, y_ + hd * k1y, s_)
        k3m, k3p, k3y = derivs(r_ + hd, m_ + hd * k2m, p_ + hd * k2p, y_ + hd * k2y, s_)
        k4m, k4p, k4y = derivs(r_ + dr_, m_ + dr_ * k3m, p_ + dr_ * k3p, y_ + dr_ * k3y, s_)
        s6 = dr_ / 6.0
        return (r_ + dr_, m_ + s6 * (k1m + 2.0 * (k2m + k3m) + k4m),
                p_ + s6 * (k1p + 2.0 * (k2p + k3p) + k4p),
                y_ + s6 * (k1y + 2.0 * (k2y + k3y) + k4y))

    for _ in range(max_steps):
        if p <= p_surf:
            break
        p_target = p_bounds[seg] if seg >= 0 else p_surf
        k1m, dp1, k1y = derivs(r, m, p, y, seg)
        dr = dr_max
        if dp1 < 0.0:
            sp = sp_f * p / (-dp1)
            if sp < dr:
                dr = sp
        sr = 0.25 * r
        if sr < dr:
            dr = sr
        if dr < 1e-6:
            dr = 1e-6
        if dp1 < 0.0 and p + dp1 * dr <= p_target:
            dr_hit = (p - p_target) / (-dp1)
            for _it in range(4):
                rt, mt, pt, yt = rk4_mpy_k1(r, m, p, y, dr_hit, seg, k1m, dp1, k1y)
                if abs(pt - p_target) <= 1e-12 * (1.0 + p_target):
                    break
                _, dpt, _ = derivs(rt, mt, pt if pt > p_target else p_target, yt, seg)
                if dpt < 0.0:
                    dr_hit = max(1e-12, dr_hit + (p_target - pt) / dpt)
            r, m, p, y = rk4_mpy_k1(r, m, p, y, dr_hit, seg, k1m, dp1, k1y)
            p = p_target
            if seg < 0:
                break
            e_in, _ = eos.eval_in_seg(p_target, seg)
            e_out, _ = eos.eval_in_seg(p_target, seg - 1)
            if abs(e_in - e_out) > 1e-12:
                r3 = r * r * r
                y -= c_m * r3 * (e_in - e_out) / (m + c_m * r3 * p_target)
            seg -= 1
        else:
            r, m, p, y = rk4_mpy_k1(r, m, p, y, dr, seg, k1m, dp1, k1y)

    C = g_m * m / r
    yR = y
    om2c = 1.0 - 2.0 * C
    num = (8.0 / 5.0) * (C**5) * (om2c * om2c) * (2.0 + 2.0 * C * (yR - 1.0) - yR)
    den = (2.0 * C * (6.0 - 3.0 * yR + 3.0 * C * (5.0 * yR - 8.0))
           + 4.0 * (C**3) * (13.0 - 11.0 * yR + C * (3.0 * yR - 2.0) + 2.0 * C * C * (1.0 + yR))
           + 3.0 * (om2c * om2c) * (2.0 - yR + 2.0 * C * (yR - 1.0)) * _log(om2c))
    k2 = num / den
    Lambda = (2.0 / 3.0) * k2 / (C**5)
    return m, r, Lambda


def find_tov(eos, p_lo=40.0, p_hi=2200.0, n_scan=14, xatol=1e-3):
    pcs = np.geomspace(p_lo, p_hi, n_scan)
    Ms = np.array([solve_tov_tidal(eos, p, False, dr_max=0.07)[0] for p in pcs])
    idx = int(np.argmax(Ms))
    lo = math.log(pcs[max(0, idx - 2)])
    hi = math.log(pcs[min(n_scan - 1, idx + 2)])
    opt = minimize_scalar(lambda lp: -solve_tov_tidal(eos, math.exp(lp), False, dr_max=0.055)[0],
                          bounds=(lo, hi), method="bounded", options={"xatol": xatol})
    pc_tov = math.exp(opt.x)
    M_tov, R_tov, _ = solve_tov_tidal(eos, pc_tov, False, dr_max=0.04)
    return M_tov, R_tov, pc_tov, pcs[: idx + 1], Ms[: idx + 1]


def get_star_obs(eos, mt, pcs_br, Ms_br, M_tov, pc_tov):
    if M_tov < mt:
        return float("nan"), float("nan")
    p_br = list(pcs_br) + ([pc_tov] if pc_tov > pcs_br[-1] else [])
    M_br = list(Ms_br) + ([M_tov] if pc_tov > pcs_br[-1] else [])
    for k in range(len(p_br) - 1):
        if M_br[k] <= mt <= M_br[k + 1]:
            ps = brentq(lambda p: solve_tov_tidal(eos, p, False, dr_max=0.05)[0] - mt,
                        p_br[k], p_br[k + 1], xtol=1e-3)
            _, r_, l_ = solve_tov_tidal(eos, ps, True, dr_max=0.04)
            return r_, l_
    return float("nan"), float("nan")


def get_L14_direct(eos, p_lo=16.0, p_hi=350.0, dr_tidal=0.04, sp_fac=None):
    """Fast direct 1.4 Msun solver (no full TOV curve scan needed during L14 root-finding)."""
    dr_m = min(0.055, dr_tidal)
    sp_m = None if sp_fac is None else sp_fac
    p = p_lo
    m_prev = solve_tov_tidal(eos, p, False, dr_max=0.07)[0]
    if m_prev >= 1.4:
        p = 8.0
        m_prev = solve_tov_tidal(eos, p, False, dr_max=0.07)[0]
    p_prev = p
    while p < p_hi:
        p *= 1.5
        m_cur = solve_tov_tidal(eos, p, False, dr_max=0.07)[0]
        if m_cur >= 1.4:
            ps = brentq(lambda x: solve_tov_tidal(eos, x, False, dr_max=dr_m, sp_fac=sp_m)[0] - 1.4,
                        p_prev, p, xtol=5e-4 if dr_tidal < 0.04 else 2e-3)
            _, r14, l14 = solve_tov_tidal(eos, ps, True, dr_max=dr_tidal, sp_fac=sp_fac)
            return r14, l14
        if m_cur < m_prev:
            return float("nan"), float("nan")
        p_prev, m_prev = p, m_cur
    return float("nan"), float("nan")


def delta_floor(Rc, cs2_lim):
    dc = cs2_lim - 1.0 / 3.0
    disc = 2.0 * Rc**2 - dc**2
    if disc < 0.0:
        return None
    return 0.5 * (-dc + math.sqrt(disc))


def cos_blend(t):
    t = np.clip(t, 0.0, 1.0)
    return 0.5 * (1.0 - np.cos(math.pi * t))


# =============================================================================
# SUITE 0: BENCHMARKS (KURKELA-MALIK 2026, FOPT TIDAL JUMP, GORDA 2023 pQCD)
# =============================================================================
def suite_0_benchmarks():
    print("=" * 78)
    print("SUITE 0: SOLVER BENCHMARKS & PUBLISHED ANCHOR CROSS-CHECKS")
    print("=" * 78)
    # 0A. Kurkela & Malik (2026, arXiv:2606.25186, Table I):
    # Direct-causal ceiling R_2.0^max(R_1.4) = 1.155 * R_1.4 - 1.109 km (soft cEFT)
    n_low, p_low, e_low = make_low_arrays("soft")
    eL, pL = float(e_low[-1]), float(p_low[-1])
    max_km_diff = 0.0
    for de in [80.0, 120.0, 160.0, 200.0]:
        e1 = eL + de
        eos = PiecewiseEOS("soft", [(pL, 5000.0, lambda p, es=e1, pl=pL: (es + (p - pl), 1.0), e1, e1 + 5000.0 - pL)])
        M_t, _, pc_t, pb, Mb = find_tov(eos, 12.0, 2000.0, 18)
        R14, _ = get_star_obs(eos, 1.4, pb, Mb, M_t, pc_t)
        R20, _ = get_star_obs(eos, 2.0, pb, Mb, M_t, pc_t)
        R20_km = 1.155 * R14 - 1.109
        diff = abs(R20 - R20_km)
        max_km_diff = max(max_km_diff, diff)
        print(f"  [KM26 check] de={de:5.1f}: R14={R14:.3f} km, R20={R20:.3f} km vs KM26 fit {R20_km:.3f} km (|diff|={diff:.3f} km)")
    assert max_km_diff < 0.13, f"KM26 ceiling mismatch: {max_km_diff}"

    # 0B. Exact FOPT tidal jump vs narrow continuous ramp (dp = 0.001 MeV/fm^3)
    e1 = eL + 100.0
    eos_jump = PiecewiseEOS("soft", [(pL, 5000.0, lambda p, es=e1, pl=pL: (es + (p - pl), 1.0), e1, e1 + 5000.0 - pL)])
    dp_sm = 1e-3
    eos_ramp = PiecewiseEOS("soft", [
        (pL, pL + dp_sm, lambda p, el=eL, pl=pL, d=100.0, dp=dp_sm: (el + d * (p - pl) / dp, dp / d), eL, e1),
        (pL + dp_sm, 5000.0, lambda p, es=e1, pl=pL + dp_sm: (es + (p - pl), 1.0), e1, e1 + 5000.0 - pL),
    ])
    _, _, l_j = solve_tov_tidal(eos_jump, 60.0, True, dr_max=0.04)
    _, _, l_r = solve_tov_tidal(eos_ramp, 60.0, True, dr_max=0.04)
    rel_l = abs(l_j - l_r) / l_j
    print(f"  [FOPT tidal jump] exact Lambda={l_j:.4f} vs ramp Lambda={l_r:.4f} (rel err={rel_l:.2e})")
    assert rel_l < 5e-5, f"FOPT tidal jump mismatch: {rel_l}"

    # 0C. Gorda et al. (2023, Sec. III Eqs. 12-17) N3LO* vs Komoltsev & Kurkela (2022) Table I
    for X in [0.5, 1.0, 2.0]:
        nH, pH = pqcd_n3lo_star(2.6, X)
        a = PQCD_ANCHORS[X]
        rn = abs(nH - a["nH"]) / a["nH"]
        rp = abs(pH - a["pH"]) / a["pH"]
        print(f"  [pQCD N3LO* check] X={X:.1f}: Gorda23 (nH={nH:.3f}, pH={pH:.1f}) vs KK22 (nH={a['nH']:.2f}, pH={a['pH']:.0f}) (err={100*rn:.2f}%, {100*rp:.2f}%)")
        assert rn < 2e-3 and rp < 2e-3
    print("  SUITE 0 PASSED.\n")


# =============================================================================
# SUITE 1: RESULT 1 — PROVED ANALYTIC PHASE-PLANE & THERMODYNAMIC IDENTITIES
# =============================================================================
def suite_1_analytic_phase_plane():
    print("=" * 78)
    print("SUITE 1: RESULT 1 — PROVED ANALYTIC PHASE-PLANE & SEIDOV IDENTITIES")
    print("=" * 78)
    Rc_up = 1.0 / (3.0 * math.sqrt(2.0))
    cs2_open_02 = 1.0 / 3.0 + math.sqrt(2.0) * 0.20
    print(f"  Exact upper-bypass ceiling:       R_{{c,up}} = 1/(3*sqrt(2)) = {Rc_up:.8f}")
    print(f"  Exact lower-bypass opening (0.2): c_{{s,open}}^2(0.20) = 1/3 + sqrt(2)*0.20 = {cs2_open_02:.8f}")
    print(f"  Upper-bypass min cs2 at R_c=0.20: 1/3 - sqrt(2)*0.20 = {1.0/3.0 - math.sqrt(2.0)*0.20:.8f}")
    assert abs(Rc_up - 0.23570226039551587) < 1e-14
    assert abs(cs2_open_02 - 0.6161760458079523) < 1e-14

    # Verify Delta_floor(R_c, cs2_lim) circle identity + forbidden lower strip
    max_resid = 0.0
    for Rc in np.linspace(0.05, 0.30, 20):
        c_lo = max(0.01, 1.0 / 3.0 - Rc + 1e-3)
        c_open = 1.0 / 3.0 + math.sqrt(2.0) * Rc
        for cs2_lim in np.linspace(c_lo, c_open - 1e-4, 50):
            df = delta_floor(Rc, cs2_lim)
            dc_sq = df**2 + (1.0 / 3.0 - cs2_lim - df)**2
            max_resid = max(max_resid, abs(dc_sq - Rc**2))
            d_minus = 0.5 * (-(cs2_lim - 1.0 / 3.0) - math.sqrt(2.0 * Rc**2 - (cs2_lim - 1.0 / 3.0)**2))
            for d_test in np.linspace(d_minus + 1e-5, df - 1e-5, 10):
                cs2_lower = 1.0 / 3.0 - d_test + math.sqrt(Rc**2 - d_test**2)
                assert cs2_lower > cs2_lim, "Lower semicircle unexpectedly reachable!"
    print(f"  Delta_floor exact circle residual across 1000 pairs: {max_resid:.2e}")
    assert max_resid < 1e-14

    # Exact cosine comparison curve & theta-bijection
    Rc = 0.20
    th = np.linspace(0.0, math.pi, 1000)
    D_cos = Rc * np.cos(th)
    cs2_cos = 1.0 / 3.0 - D_cos + Rc * np.sin(th)
    dc_cos = np.sqrt(D_cos**2 + (1.0 / 3.0 - D_cos - cs2_cos)**2)
    assert np.max(np.abs(dc_cos - Rc)) < 1e-15
    assert abs(np.max(cs2_cos) - cs2_open_02) < 1e-6
    print(f"  Cosine curve max |d_c - R_c| = {np.max(np.abs(dc_cos - Rc)):.2e}, max cs2_cos = {np.max(cs2_cos):.6f}")

    # Exact thermodynamic slope identity d(p/p_free)/dln(mu) = (3*e/p_free)*Delta
    n_low, p_low, e_low = make_low_arrays("soft")
    eL, pL, nL = float(e_low[-1]), float(p_low[-1]), float(n_low[-1])
    muL = (eL + pL) / nL
    cs2_L = ceft_boundary_cs2("soft")
    es = np.geomspace(eL, 3000.0, 4000)
    cs2s = cs2_L + (0.62 - cs2_L) * 0.5 * (1.0 + np.tanh((es - 340.0) / 45.0))
    ps = np.empty_like(es); ps[0] = pL
    ps[1:] = pL + np.cumsum(0.5 * (cs2s[:-1] + cs2s[1:]) * np.diff(es))
    h = es + ps
    dln_mu = np.diff(ps) * np.log(h[1:] / h[:-1]) / np.diff(h)
    mus = muL * np.exp(np.concatenate([[0.0], np.cumsum(dln_mu)]))
    p_free = 3.0 * ((mus / 3.0)**4) / (4.0 * math.pi**2 * (HBARC**3))
    ratio = ps / p_free
    num_slope = np.gradient(ratio, np.log(mus))
    ana_slope = (3.0 * es / p_free) * (1.0 / 3.0 - ps / es)
    rel_slope_err = np.max(np.abs(num_slope[5:-5] - ana_slope[5:-5])) / np.max(np.abs(ana_slope[5:-5]))
    print(f"  Slope identity d(p/p_free)/dln(mu) = (3e/p_free)*Delta max rel err = {rel_slope_err:.2e}")
    assert rel_slope_err < 1e-4

    # Exact Seidov algebraic identity: 1/2 + (3/2)(p/e) == 1 - (3/2)Delta
    for w_val in np.linspace(0.0, 1.0, 21):
        D_val = 1.0 / 3.0 - w_val
        assert abs((0.5 + 1.5 * w_val) - (1.0 - 1.5 * D_val)) < 1e-15
    print("  Exact Seidov identity: 1/2 + (3/2)(p_PT/e_PT) == 1 - (3/2)*Delta_PT verified (err < 1e-15)")
    print("  SUITE 1 PASSED.\n")


# =============================================================================
# SUITE 2: NUMERICAL EXTREMA FOR BRANCH I, Delta_min, CHATTERING FAMILIES
#          + SHIFTED-JUMP COUNTEREXAMPLE & L14=580-SATURATED ADVERSARIAL CHECKS
# =============================================================================
def suite_2_branch1_and_fopt_cs2():
    print("=" * 78)
    print("SUITE 2: NUMERICAL FAMILY EXTREMA (BRANCH I, Delta_min, CHATTERING)")
    print("         + SHIFTED-JUMP COUNTEREXAMPLE & L14=580-SATURATED ADVERSARIAL CHECKS")
    print("=" * 78)

    # 2A. Branch I (Delta >= 0.20) & Delta_min ceilings on 1-jump-at-pL causal-capped family
    for which in ["soft", "stiff"]:
        n_low, p_low, e_low = make_low_arrays(which)
        eL, pL = float(e_low[-1]), float(p_low[-1])

        def branch1_family_M(D0, Llim=None, de_bracket=(50.0, 145.0), need_obs=True):
            w = 1.0 / 3.0 - D0
            def make_eos(de):
                e1 = eL + de
                e_hit = (e1 - pL) / (1.0 - w)
                p_hit = w * e_hit
                return PiecewiseEOS(which, [
                    (pL, p_hit, lambda p, es=e1, pl=pL: (es + (p - pl), 1.0), e1, e_hit),
                    (p_hit, 4000.0, lambda p, w_=w: (p / w_, w_), e_hit, 4000.0 / w),
                ])
            if Llim is None:
                eos = make_eos(0.0)
                M_t, _, pc_t, pb, Mb = find_tov(eos, 10.0, 1500.0, 18)
                R14, L14 = get_star_obs(eos, 1.4, pb, Mb, M_t, pc_t)
                return M_t, R14, L14, 0.0
            de_s = brentq(lambda d: get_L14_direct(make_eos(d))[1] - Llim, de_bracket[0], de_bracket[1], xtol=0.1)
            eos = make_eos(de_s)
            M_t, _, _, _, _ = find_tov(eos, 60.0, 1500.0, 12)
            R14, L14 = get_L14_direct(eos) if need_obs else (float("nan"), Llim)
            return M_t, R14, L14, de_s

        M_u, R_u, L_u, _ = branch1_family_M(0.20, None)
        M_720, _, _, de_720 = branch1_family_M(0.20, 720.0, (55.0, 90.0))
        M_580, R_580, _, de_580 = branch1_family_M(0.20, 580.0, (80.0, 115.0))
        M_450, _, _, de_450 = branch1_family_M(0.20, 450.0, (105.0, 145.0))
        print(f"  [Branch I 1-jump family, {which:5s}] unconst M={M_u:.4f} (R14={R_u:.2f}, L14={L_u:.0f}) | "
              f"L=720: {M_720:.4f} (de={de_720:.1f}) | L=580: {M_580:.4f} (R14={R_580:.2f}, de={de_580:.1f}) | "
              f"L=450: {M_450:.4f} (de={de_450:.1f})")
        assert M_580 < 1.665 and M_720 < 1.745

        de_map = {720.0: (de_720 - 4.0, de_720 + 6.0), 580.0: (de_580 - 4.0, de_580 + 6.0), 450.0: (de_450 - 4.0, de_450 + 6.0)}
        d0_map = {720.0: (0.157, 0.178), 580.0: (0.144, 0.166), 450.0: (0.126, 0.151)}
        for Llim in [720.0, 580.0, 450.0]:
            parts = []
            d_hi_cur = d0_map[Llim][1]
            for Mreq in [1.97, 2.01, 2.08]:
                d_lo_cur = max(d0_map[Llim][0], d_hi_cur - 0.015) if Mreq > 1.97 else d0_map[Llim][0]
                D_max = brentq(lambda d0: branch1_family_M(d0, Llim, de_map[Llim], need_obs=False)[0] - Mreq,
                               d_lo_cur, d_hi_cur, xtol=5e-4)
                d_hi_cur = D_max
                parts.append(f"M>={Mreq:.2f}: Dmin<={D_max:.4f}")
            print(f"    [Delta_min 1-jump family, {which:5s}, L={Llim:3.0f}] " + " | ".join(parts))

    # 2B. Arbitrary-FOPT chattering-envelope family p_relax(e; de_L)
    Rc = 0.20
    for which in ["soft", "stiff"]:
        n_low, p_low, e_low = make_low_arrays(which)
        eL, pL = float(e_low[-1]), float(p_low[-1])
        print(f"  [Chattering-envelope 1-jump family (arbitrary FOPTs, d_c>=0.20 a.e.), {which}]")

        def chattering_family_M(cs2_lim, Llim, de_bracket=(25.0, 85.0), need_obs=True):
            df = delta_floor(Rc, cs2_lim)
            w_eff = 1.0 / 3.0 - df
            def make_eos(de):
                e1 = eL + de
                e_hit = (cs2_lim * e1 - pL) / (cs2_lim - w_eff)
                p_hit = w_eff * e_hit
                return PiecewiseEOS(which, [
                    (pL, p_hit, lambda p, es=e1, pl=pL, c=cs2_lim: (es + (p - pl) / c, c), e1, e_hit),
                    (p_hit, 4000.0, lambda p, w_=w_eff: (p / w_, w_), e_hit, 4000.0 / w_eff),
                ])
            de_s = brentq(lambda d: get_L14_direct(make_eos(d))[1] - Llim, de_bracket[0], de_bracket[1], xtol=0.1)
            eos = make_eos(de_s)
            M_t, _, _, _, _ = find_tov(eos, 60.0, 1800.0, 12)
            R14, L14 = get_L14_direct(eos) if need_obs else (float("nan"), Llim)
            return M_t, R14, L14, de_s

        for cs2_lim in [1.0 / 3.0, 0.36, 0.38, 0.40]:
            df = delta_floor(Rc, cs2_lim)
            M720, _, _, de720 = chattering_family_M(cs2_lim, 720.0, (25.0, 65.0), need_obs=False)
            M580, R580, _, de580 = chattering_family_M(cs2_lim, 580.0, (42.0, 82.0), need_obs=True)
            print(f"    cs2_lim={cs2_lim:.4f} (Df={df:+.4f}): L=720: M={M720:.4f} (de={de720:.1f}) | "
                  f"L=580: M={M580:.4f} (R14={R580:.2f}, de={de580:.1f})")
            if abs(cs2_lim - 1.0 / 3.0) < 1e-6:
                assert M580 < 1.97

        c_201 = brentq(lambda c: chattering_family_M(c, 580.0, (48.0, 72.0), need_obs=False)[0] - 2.01, 0.345, 0.360, xtol=4e-4)
        c_208 = brentq(lambda c: chattering_family_M(c, 580.0, (54.0, 76.0), need_obs=False)[0] - 2.08, 0.368, 0.386, xtol=4e-4)
        print(f"    Critical cs2_max (chattering family, L=580): M>=2.01 => cs2>={c_201:.4f} | M>=2.08 => cs2>={c_208:.4f}")

    # Single-bounce upper-semicircle & explicit finite-step chattering realization (soft cEFT)
    n_low, p_low, e_low = make_low_arrays("soft")
    eL, pL = float(e_low[-1]), float(p_low[-1])
    cs2_sub = 1.0 / 3.0
    df_sub = delta_floor(Rc, cs2_sub)
    w_bot = 1.0 / 3.0 - df_sub
    phi0 = math.asin(df_sub / Rc)

    def make_single_bounce(de):
        e1 = eL + de
        e_bot = (cs2_sub * e1 - pL) / (cs2_sub - w_bot)
        p_bot = w_bot * e_bot
        phi_g = np.linspace(phi0, 0.5 * math.pi, 100)
        e_up = e_bot * np.exp(phi_g - phi0)
        p_up = e_up * (1.0 / 3.0 - Rc * np.sin(phi_g))
        cs2_up = np.maximum(1.0 / 3.0 - Rc * np.sin(phi_g) - Rc * np.cos(phi_g), 1e-6)
        e_top, p_top = float(e_up[-1]), float(p_up[-1])
        return PiecewiseEOS("soft", [
            (pL, p_bot, lambda p, es=e1, pl=pL: (es + 3.0 * (p - pl), cs2_sub), e1, e_bot),
            (p_bot, p_top, make_fast_tab_eval(p_up, e_up, cs2_up), e_bot, e_top),
            (p_top, 4000.0, lambda p, et=e_top, pt=p_top: (et + 3.0 * (p - pt), cs2_sub), e_top, e_top + 3.0 * (4000.0 - p_top)),
        ])

    de_sb580 = brentq(lambda d: get_L14_direct(make_single_bounce(d))[1] - 580.0, 20.0, 140.0, xtol=0.05)
    de_sb720 = brentq(lambda d: get_L14_direct(make_single_bounce(d))[1] - 720.0, 10.0, 120.0, xtol=0.05)
    eos_sb580 = make_single_bounce(de_sb580)
    Msb580 = find_tov(eos_sb580, 12.0, 1500.0, 18)[0]
    Rsb580, _ = get_L14_direct(eos_sb580)
    Msb720 = find_tov(make_single_bounce(de_sb720), 12.0, 1500.0, 18)[0]
    print(f"  [Single-bounce upper-semicircle, soft, cs2<=1/3] L=720: M={Msb720:.4f} | L=580: M={Msb580:.4f} (R14={Rsb580:.2f})")
    assert Msb580 < 1.88 and Msb720 < 1.96

    d_lo, d_hi = df_sub + 0.001, df_sub + 0.005
    w_lo_c, w_hi_c = 1.0 / 3.0 - d_lo, 1.0 / 3.0 - d_hi
    c_up = 1.0 / 3.0 - d_lo - math.sqrt(Rc**2 - d_lo**2)
    assert c_up > 0.0
    for d_chk in [d_lo, d_hi]:
        assert math.hypot(d_chk, 1.0 / 3.0 - d_chk - c_up) >= Rc - 1e-12
        assert math.hypot(d_chk, 1.0 / 3.0 - d_chk - cs2_sub) >= Rc - 1e-12

    def make_chattering(de_c):
        e1_c = eL + de_c
        e_cur = (cs2_sub * e1_c - pL) / (cs2_sub - w_lo_c)
        p_cur = w_lo_c * e_cur
        segs_ch = [(pL, p_cur, lambda p, es=e1_c, pl=pL: (es + 3.0 * (p - pl), cs2_sub), e1_c, e_cur)]
        for _k in range(60):
            e_next = (p_cur - c_up * e_cur) / (w_hi_c - c_up)
            p_next = w_hi_c * e_next
            segs_ch.append((p_cur, p_next, lambda p, ec=e_cur, pc=p_cur, c=c_up: (ec + (p - pc) / c, c), e_cur, e_next))
            e_cur, p_cur = e_next, p_next
            e_next = (cs2_sub * e_cur - p_cur) / (cs2_sub - w_lo_c)
            p_next = w_lo_c * e_next
            segs_ch.append((p_cur, p_next, lambda p, ec=e_cur, pc=p_cur: (ec + 3.0 * (p - pc), cs2_sub), e_cur, e_next))
            e_cur, p_cur = e_next, p_next
            if p_cur > 1500.0:
                break
        return PiecewiseEOS("soft", segs_ch), p_cur

    de_ch_s = brentq(lambda d: get_L14_direct(make_chattering(d)[0])[1] - 580.0, 20.0, 120.0, xtol=0.1)
    eos_ch, p_cur_ch = make_chattering(de_ch_s)
    M_ch = find_tov(eos_ch, 15.0, min(1400.0, p_cur_ch), 18)[0]
    _, L_ch = get_L14_direct(eos_ch)
    print(f"  [Explicit finite chattering realization (strict d_c>=0.20 a.e., cs2<=1/3)] L14={L_ch:.1f}, M_TOV={M_ch:.4f}")
    assert 1.94 < M_ch < 1.965

    # 2C. REQUEST 2: Explicit verification of shifted-jump counterexample to pointwise pressure majorization
    #     under Lambda_1.4 = 580, plus L14=580-saturated multi-segment adversarial searches
    print("  [Request 2: Shifted-jump counterexample to pointwise pressure majorization (soft, cs2<=1/3, L14=580)]")

    def make_shifted_sub(dp_shift, de_jump):
        if dp_shift <= 0.0:
            e1 = eL + de_jump
            e_hit = (cs2_sub * e1 - pL) / (cs2_sub - w_bot)
            p_hit = w_bot * e_hit
            return PiecewiseEOS("soft", [
                (pL, p_hit, lambda p, es=e1, pl=pL: (es + 3.0 * (p - pl), cs2_sub), e1, e_hit),
                (p_hit, 4000.0, lambda p, w_=w_bot: (p / w_, w_), e_hit, 4000.0 / w_bot),
            ]), (eL, e1, pL)
        p_pt = pL + dp_shift
        e_bef = eL + dp_shift / cs2_sub
        e_aft = e_bef + de_jump
        e_hit = (cs2_sub * e_aft - p_pt) / (cs2_sub - w_bot)
        p_hit = w_bot * e_hit
        return PiecewiseEOS("soft", [
            (pL, p_pt, lambda p, el=eL, pl=pL: (el + 3.0 * (p - pl), cs2_sub), eL, e_bef),
            (p_pt, p_hit, lambda p, ea=e_aft, pp=p_pt: (ea + 3.0 * (p - pp), cs2_sub), e_aft, e_hit),
            (p_hit, 4000.0, lambda p, w_=w_bot: (p / w_, w_), e_hit, 4000.0 / w_bot),
        ]), (e_bef, e_aft, p_pt)

    M_dp0, p_at_eL10_dp0 = None, None
    for dp_sh in [0.0, 1.0, 3.0, 5.0]:
        de_s = brentq(lambda d: get_L14_direct(make_shifted_sub(dp_sh, d)[0])[1] - 580.0, 5.0, 95.0, xtol=0.02)
        eos_sh, (eb, ea, pp) = make_shifted_sub(dp_sh, de_s)
        M_sh = find_tov(eos_sh, 10.0, 1800.0, 18)[0]
        R_sh, L_sh = get_L14_direct(eos_sh)
        e_test = eL + 10.0
        p_test = pL if dp_sh <= 0.0 else (pL + cs2_sub * (e_test - eL) if e_test <= eb else pp)
        print(f"    dp_shift={dp_sh:4.1f} MeV/fm^3: de={de_s:5.2f}, p(eL+10)={p_test:5.3f}, "
              f"R14={R_sh:.3f} km, L14={L_sh:.1f}, M_TOV={M_sh:.4f}")
        if dp_sh == 0.0:
            M_dp0, p_at_eL10_dp0 = M_sh, p_test
        else:
            assert p_test > p_at_eL10_dp0 + 0.5, "Expected p_shifted > p_relax just above eL!"
            assert M_sh < M_dp0, "Expected lower M_TOV for shifted jump!"

    # L14=580-saturated multi-segment adversarial tests for Branch I & Subconformal
    print("  [Request 2: L14=580-saturated multi-segment adversarial stress tests (soft cEFT)]")

    def make_3seg_capped(cs2_cap, w_cap, de0, dp1, c1, de1, c2):
        segs = []
        p_cur, e_cur = pL, eL + de0
        for (dp_s, c_s, de_next) in [(dp1, c1, de1), (4000.0, c2, 0.0)]:
            if p_cur / e_cur >= w_cap - 1e-12:
                p_next = p_cur + dp_s
                segs.append((p_cur, p_next, lambda p, w_=w_cap: (p / w_, w_), e_cur, p_next / w_cap))
                p_cur, e_cur = p_next, p_next / w_cap + de_next
                continue
            p_t = p_cur + dp_s
            p_hit = w_cap * (c_s * e_cur - p_cur) / (c_s - w_cap) if c_s > w_cap else 1e99
            if p_hit < p_t:
                e_hit = p_hit / w_cap
                segs.append((p_cur, p_hit, lambda p, ec=e_cur, pc=p_cur, c=c_s: (ec + (p - pc) / c, c), e_cur, e_hit))
                segs.append((p_hit, p_t, lambda p, w_=w_cap: (p / w_, w_), e_hit, p_t / w_cap))
                p_cur, e_cur = p_t, p_t / w_cap + de_next
            else:
                e_n = e_cur + dp_s / c_s
                segs.append((p_cur, p_t, lambda p, ec=e_cur, pc=p_cur, c=c_s: (ec + (p - pc) / c, c), e_cur, e_n))
                p_cur, e_cur = p_t, e_n + de_next
            if p_cur >= 2500.0:
                break
        return PiecewiseEOS("soft", segs)

    rng = np.random.default_rng(2026)
    for name, c_cap, w_cap, ref_M in [
        ("Branch I (cs2<=1, D>=0.20)", 1.0, 2.0 / 15.0, 1.6581),
        ("Subconformal (cs2<=1/3, D>=Df)", 1.0 / 3.0, w_bot, 1.9627),
    ]:
        best_M, n_ok = 0.0, 0
        for _ in range(18):
            dp1 = float(10.0 ** rng.uniform(-0.2, 1.2))
            c1 = float(rng.uniform(0.03, c_cap))
            de1 = float(rng.uniform(0.0, 35.0)) if rng.random() < 0.7 else 0.0
            c2 = float(rng.uniform(0.65 * c_cap, c_cap))
            l0 = get_L14_direct(make_3seg_capped(c_cap, w_cap, 0.0, dp1, c1, de1, c2))[1]
            if math.isnan(l0) or l0 < 580.0:
                continue
            de_hi = 130.0
            l_hi = get_L14_direct(make_3seg_capped(c_cap, w_cap, de_hi, dp1, c1, de1, c2))[1]
            while (math.isnan(l_hi) or l_hi > 580.0) and de_hi > 2.0:
                if math.isnan(l_hi):
                    de_hi *= 0.6
                else:
                    break
                l_hi = get_L14_direct(make_3seg_capped(c_cap, w_cap, de_hi, dp1, c1, de1, c2))[1]
            if math.isnan(l_hi) or l_hi > 580.0:
                continue
            de0_s = brentq(lambda d: get_L14_direct(make_3seg_capped(c_cap, w_cap, d, dp1, c1, de1, c2))[1] - 580.0,
                           0.0, de_hi, xtol=0.1)
            Mt = find_tov(make_3seg_capped(c_cap, w_cap, de0_s, dp1, c1, de1, c2), 60.0, 1800.0, 12)[0]
            n_ok += 1
            if Mt > best_M:
                best_M = Mt
        print(f"    {name:32s}: {n_ok:2d} L14=580-saturated trials -> max M_TOV = {best_M:.4f} (1-jump ref {ref_M:.4f})")
        assert n_ok >= 10 and best_M <= ref_M + 2e-4
    print("  SUITE 2 PASSED.\n")


# =============================================================================
# SUITE 3: JUMP-FREE & C^1-CONTINUOUS-cs2 REALIZATIONS, LIMITING JUMP SIZES,
#          NON-BANG-BANG TESTS, AND CORRECTED SEIDOV LATENT-HEAT ANALYSIS
# =============================================================================
def build_c1_bb(which, cs2_lim, de_plat, th_cut, c_plat=0.01, ramp_e=5.0, ramp_th=0.03, Rc_w=0.20005, n_mult=2):
    """Explicit globally C^1-continuous, strictly positive c_s^2(eps) witness with:
    - ZERO density jumps anywhere,
    - ZERO sound-speed jumps anywhere INCLUDING AT n_L = 1.1 n_s (matching eval_low(p_L)[1] to <1e-14),
    - Closed-form analytic cosine ramps (r1, r2), cubic Hermite theta-blend, closed-form analytic cosine arc,
      ensuring |dp/de - c_s^2| < 1e-7 across all interior pressures,
    - Strictly d_c(eps) >= 0.20000 pointwise everywhere on [e_L, e_TOV]."""
    w_lo = 1.0 / 3.0 + Rc_w
    _, pl, el = make_low_arrays(which)
    eL_, pL_ = float(el[-1]), float(pl[-1])
    cL_ = ceft_boundary_cs2(which)

    r1 = min(ramp_e, 0.2 * de_plat) if abs(c_plat - cL_) > 1e-9 else 0.0
    r2 = min(ramp_e, 0.2 * de_plat)
    e1 = eL_ + de_plat

    segs = []
    p_cur, e_cur = pL_, eL_
    if r1 > 0.0:
        fn_r1, p_r1 = make_analytic_cos_ramp_eval(p_cur, e_cur, r1, cL_, c_plat)
        segs.append((p_cur, p_r1, fn_r1, e_cur, e_cur + r1))
        p_cur, e_cur = p_r1, e_cur + r1
    e_plat_end = e1 - r2
    if e_plat_end > e_cur + 1e-12:
        p_plat_end = p_cur + c_plat * (e_plat_end - e_cur)
        segs.append((p_cur, p_plat_end, lambda p, ec=e_cur, pc=p_cur, cp=c_plat: (ec + (p - pc) / cp, cp), e_cur, e_plat_end))
        p_cur, e_cur = p_plat_end, e_plat_end
    fn_r2, p1_end = make_analytic_cos_ramp_eval(p_cur, e_cur, r2, c_plat, cs2_lim)
    segs.append((p_cur, p1_end, fn_r2, e_cur, e1))

    th_a = max(0.0, th_cut - ramp_th)
    e_a = (cs2_lim * e1 - p1_end) / (cs2_lim - (1.0 / 3.0 - Rc_w * math.cos(th_a)))
    p_a = p1_end + cs2_lim * (e_a - e1)
    segs.append((p1_end, p_a, lambda p, es_=e1, ps_=p1_end, c=cs2_lim: (es_ + (p - ps_) / c, c), e1, e_a))

    x_cur = math.log(e_a)
    if th_cut > th_a + 1e-12:
        n_r = 60 * n_mult
        ths_r = np.linspace(th_a, th_cut, n_r + 1)

        def cs2_th(th):
            cc = 1.0 / 3.0 - Rc_w * math.cos(th) + Rc_w * math.sin(th)
            u = 1.0 - float(cos_blend((th - th_a) / (th_cut - th_a)))
            return cc + u * (cs2_lim - cc)

        def dxdt(th):
            return Rc_w * math.sin(th) / (cs2_th(th) - 1.0 / 3.0 + Rc_w * math.cos(th))

        e_p3_l, p_p3_l, c_p3_l = [e_a], [p_a], [cs2_lim]
        for k in range(n_r):
            t0, t1 = float(ths_r[k]), float(ths_r[k + 1]); dt = t1 - t0
            x_cur += (dt / 6.0) * (dxdt(t0) + 4.0 * dxdt(0.5 * (t0 + t1)) + dxdt(t1))
            ek = math.exp(x_cur)
            e_p3_l.append(ek); p_p3_l.append(ek * (1.0 / 3.0 - Rc_w * math.cos(t1))); c_p3_l.append(cs2_th(t1))
        segs.append((p_a, p_p3_l[-1], make_hermite_p_eval(p_p3_l, e_p3_l, c_p3_l), e_a, e_p3_l[-1]))

    e_cut = math.exp(x_cur)
    fn_arc, p_cut, p_pi, e_pi = make_analytic_cosine_arc_eval(e_cut, th_cut, Rc_w)
    segs.append((p_cut, p_pi, fn_arc, e_cut, e_pi))
    segs.append((p_pi, 8000.0, lambda p, w=w_lo: (p / w, w), e_pi, 8000.0 / w_lo))
    return PiecewiseEOS(which, segs), p_pi, cL_


def audit_c1_eos(eos, pc_tov):
    """Independent interior & boundary audit of a C^1 witness EoS on [p_L, pc_TOV]."""
    max_bnd_de, max_bnd_dcs2 = 0.0, 0.0
    for s in range(len(eos.segments)):
        pb = eos.p_bounds[s]
        e_in, c_in = eos.eval_in_seg(pb, s)
        e_out, c_out = eos.eval_in_seg(pb, s - 1)
        max_bnd_de = max(max_bnd_de, abs(e_in - e_out))
        max_bnd_dcs2 = max(max_bnd_dcs2, abs(c_in - c_out))
    p_samples = np.geomspace(eos.pL * 1.0001, pc_tov * 0.9999, 600)
    max_td_err = 0.0
    min_dc_an, min_dc_fd = 999.0, 999.0
    cmin, cmax = 999.0, -1.0
    for pp in p_samples:
        s = eos.find_seg(pp)
        dh = 1e-6 * pp
        if eos.find_seg(pp + dh) != s or eos.find_seg(pp - dh) != s:
            continue
        ep, cs2_p = eos.eval_in_seg(pp, s)
        ep_p, _ = eos.eval_in_seg(pp + dh, s)
        ep_m, _ = eos.eval_in_seg(pp - dh, s)
        cs2_fd = (2.0 * dh) / (ep_p - ep_m)
        max_td_err = max(max_td_err, abs(cs2_fd - cs2_p))
        D = 1.0 / 3.0 - pp / ep
        min_dc_an = min(min_dc_an, math.hypot(D, pp / ep - cs2_p))
        min_dc_fd = min(min_dc_fd, math.hypot(D, pp / ep - cs2_fd))
        cmin = min(cmin, cs2_p)
        cmax = max(cmax, cs2_p)
    et, _ = eos.eval_in_seg(pc_tov, eos.find_seg(pc_tov))
    Dt = 1.0 / 3.0 - pc_tov / et
    return Dt, max_bnd_de, max_bnd_dcs2, max_td_err, min_dc_an, min_dc_fd, cmin, cmax


def suite_3_smooth_trilemma_and_fopt():
    print("=" * 78)
    print("SUITE 3: JUMP-FREE & LIMITING BANG-BANG FAMILIES + CORRECTED SEIDOV ANALYSIS")
    print("=" * 78)
    Rc = 0.20
    w_hi = 1.0 / 3.0 - Rc
    w_lo = 1.0 / 3.0 + Rc

    # -------------------------------------------------------------------------
    # 3A. Sound-speed floor (no disk-crossing jump inside |Delta| < 0.20) at L14 <= 580:
    #     Compare (i) c_plat->0^+ jump-at-1.1ns limit (explicitly reporting de_L!),
    #     (ii) jump-free piecewise plateau (c_plat=0.01 and no-dip c_plat=cs2_L),
    #     (iii) explicit globally C^1-continuous-cs2 witnesses.
    # -------------------------------------------------------------------------
    for which in ["soft", "stiff"]:
        n_low, p_low, e_low = make_low_arrays(which)
        eL, pL = float(e_low[-1]), float(p_low[-1])
        cs2_L = ceft_boundary_cs2(which)
        print(f"  [3A. No-disk-crossing sound-speed floor (d_c>=0.20, L14=580), {which}, cs2_L={cs2_L:.5f}]")

        def make_plat_bb(cs2_lim, de_plat, th_cut, c_plat):
            df = delta_floor(Rc, cs2_lim)
            e1 = eL + de_plat
            p1 = pL + c_plat * de_plat
            e_hit = (cs2_lim * e1 - p1) / (cs2_lim - w_hi)
            p_hit = w_hi * e_hit
            e_cut = (cs2_lim * e_hit - p_hit) / (cs2_lim - 1.0 / 3.0 + Rc * math.cos(th_cut))
            p_cut = e_cut * (1.0 / 3.0 - Rc * math.cos(th_cut))
            th2 = np.linspace(th_cut, math.pi, 180)
            e2 = e_cut * np.exp(th2 - th_cut)
            p2 = e2 * (1.0 / 3.0 - Rc * np.cos(th2))
            cs2_2 = 1.0 / 3.0 - Rc * np.cos(th2) + Rc * np.sin(th2)
            segs = []
            if c_plat > 0.0 and de_plat > 0.0:
                segs.append((pL, p1, lambda p, el=eL, pl=pL, cp=c_plat: (el + (p - pl) / cp, cp), eL, e1))
            segs.append((p1, p_cut, lambda p, es=e1, ps=p1, c=cs2_lim: (es + (p - ps) / c, c), e1, e_cut))
            segs.append((p_cut, float(p2[-1]), make_fast_tab_eval(p2, e2, cs2_2), e_cut, float(e2[-1])))
            return PiecewiseEOS(which, segs), p2, e2, df

        def solve_3A(cs2_lim, c_plat, tc_br=None, de_br=None):
            df = delta_floor(Rc, cs2_lim)
            th_max = math.acos(max(-1.0, min(1.0, df / Rc)))

            def ev(d, tc):
                eos, p2, e2, _ = make_plat_bb(cs2_lim, d, tc, c_plat)
                M_t, _, pc_t, _, _ = find_tov(eos, 90.0, float(p2[-1]), 11)
                e_t = float(np.interp(pc_t, p2, e2))
                return M_t, 1.0 / 3.0 - pc_t / e_t, eos

            de_lo, de_hi = de_br if de_br is not None else ((65.0, 95.0) if c_plat < 0.02 else (72.0, 118.0))
            tc_guess = 0.5 * (tc_br[0] + tc_br[1]) if tc_br is not None else 0.16
            de0 = brentq(lambda d: get_L14_direct(make_plat_bb(cs2_lim, d, tc_guess, c_plat)[0])[1] - 580.0, de_lo, de_hi, xtol=0.15)
            if tc_br is None:
                M0, D0, _ = ev(de0, 0.0)
                if D0 < df:
                    return None, D0, df, 0.0, de0
                tc_lo, tc_hi = 0.0, min(th_max * 0.90, 0.45)
            else:
                tc_lo, tc_hi = tc_br
            tc_s = brentq(lambda tc: ev(de0, tc)[1] - df, tc_lo, tc_hi, xtol=1.5e-3)
            # Lossless shortcut: only re-solve de if L14 changed when tc moved from tc_guess to tc_s
            _, l_chk = get_L14_direct(make_plat_bb(cs2_lim, de0, tc_s, c_plat)[0])
            if abs(l_chk - 580.0) > 0.05:
                de_s = brentq(lambda d: get_L14_direct(make_plat_bb(cs2_lim, d, tc_s, c_plat)[0])[1] - 580.0,
                              max(de_lo - 5.0, de0 - 5.0), min(de_hi + 5.0, de0 + 5.0), xtol=0.08)
                if abs(de_s - de0) > 0.2:
                    tc_s = brentq(lambda tc: ev(de_s, tc)[1] - df, max(0.0, tc_s - 0.03), min(th_max * 0.95, tc_s + 0.03), xtol=1e-3)
            else:
                de_s = de0
            Ms, Ds, _ = ev(de_s, tc_s)
            return Ms, Ds, df, tc_s, de_s

        # (i) c_plat = 0 (jump at 1.1 n_s limiting family)
        Ms48, D48, df48, _, de48 = solve_3A(0.480, 0.0)
        assert Ms48 is None
        print(f"    [c_plat->0^+ jump limit] cs2=0.4800 (Df={df48:+.4f}): IMPOSSIBLE (pure cosine D_TOV={D48:+.4f} < Df, de_L={de48:.1f})")
        for c_val in [0.500, 0.510, 0.520, 1.0 / 3.0 + 0.20]:
            Ms, Ds, df_, tcs, des = solve_3A(c_val, 0.0)
            print(f"    [c_plat->0^+ jump limit] cs2={c_val:.4f} (Df={df_:+.4f}, th_cut*={tcs:.4f}, de_L={des:5.1f}): M_TOV={Ms:.4f} (D_TOV={Ds:+.5f})")

        c1_br = (0.5060, 0.5085) if which == "soft" else (0.5070, 0.5110)
        c8_br = (0.5185, 0.5210) if which == "soft" else (0.5198, 0.5238)
        for cp, lbl in [(0.0, "jump-at-1.1ns (c_plat=0)"), (0.01, "jump-free plat (c_plat=0.01)"), (cs2_L, "no-dip plat (c_plat=cs2_L)")]:
            de_b = (68.0, 88.0) if cp < 0.02 else (75.0, 115.0)
            c_201 = brentq(lambda c: solve_3A(c, cp, tc_br=(0.10, 0.24), de_br=de_b)[0] - 2.01, c1_br[0], c1_br[1], xtol=4e-4)
            de_201 = solve_3A(c_201, cp, tc_br=(0.10, 0.24), de_br=de_b)[4]
            c_208 = brentq(lambda c: solve_3A(c, cp, tc_br=(0.20, 0.36), de_br=de_b)[0] - 2.08, c8_br[0], c8_br[1], xtol=4e-4)
            de_208 = solve_3A(c_208, cp, tc_br=(0.20, 0.36), de_br=de_b)[4]
            print(f"    {lbl:28s}: M>=2.01 => cs2>={c_201:.4f} (de={de_201:5.1f}) | M>=2.08 => cs2>={c_208:.4f} (de={de_208:5.1f})")
            assert c_201 > 0.503 and c_208 > 0.515

    # Explicit globally C^1-continuous-cs2 witnesses for 3A (soft cEFT, zero jumps anywhere incl. n_L!)
    print("  [3A. Explicit globally C^1-continuous-cs2 witnesses (soft cEFT, L14<=580, ZERO jumps incl. n_L)]")
    cs2_L_s = ceft_boundary_cs2("soft")
    for cp, lbl in [(0.01, "C1(c_plat=0.01)"), (cs2_L_s, "C1(no-dip=cs2_L)")]:
        for cs2_t in [0.508, 0.521]:
            df = delta_floor(Rc, cs2_t)
            df_tgt = df + 0.0002

            def ev_c1_3A(d, tc, nm=1):
                eos, p_pi, _ = build_c1_bb("soft", cs2_t, d, tc, c_plat=cp, ramp_e=5.0, ramp_th=0.03, Rc_w=0.20005, n_mult=nm)
                Mt, _, pc_t, _, _ = find_tov(eos, 80.0, p_pi, 12)
                et, _ = eos.eval_in_seg(pc_t, eos.find_seg(pc_t))
                return Mt, 1.0 / 3.0 - pc_t / et, pc_t, eos

            de0 = brentq(lambda d: get_L14_direct(build_c1_bb("soft", cs2_t, d, 0.16, c_plat=cp, ramp_e=5.0, ramp_th=0.03, Rc_w=0.20005, n_mult=1)[0])[1] - 579.0,
                         60.0, 115.0, xtol=0.2)
            tc_s = brentq(lambda tc: ev_c1_3A(de0, tc, 1)[1] - df_tgt, 0.10, 0.35, xtol=1.5e-3)
            _, l_chk = get_L14_direct(build_c1_bb("soft", cs2_t, de0, tc_s, c_plat=cp, ramp_e=5.0, ramp_th=0.03, Rc_w=0.20005, n_mult=1)[0])
            if abs(l_chk - 579.0) > 0.05:
                de_s = brentq(lambda d: get_L14_direct(build_c1_bb("soft", cs2_t, d, tc_s, c_plat=cp, ramp_e=5.0, ramp_th=0.03, Rc_w=0.20005, n_mult=1)[0])[1] - 579.0,
                              de0 - 8.0, de0 + 8.0, xtol=0.08)
                tc_s = brentq(lambda tc: ev_c1_3A(de_s, tc, 1)[1] - df_tgt, max(0.05, tc_s - 0.03), tc_s + 0.03, xtol=1e-3)
            else:
                de_s = de0
            Mt, Dt, pc_t, eos = ev_c1_3A(de_s, tc_s, 2)
            Dt_a, bde, bdcs, td_err, dc_an, dc_fd, cmin, cmax = audit_c1_eos(eos, pc_t)
            Mt_2x = solve_tov_tidal(eos, pc_t, False, dr_max=0.02, sp_fac=0.015)[0]
            R14, L14 = get_L14_direct(eos)
            _, L14_2x = get_L14_direct(eos, dr_tidal=0.02, sp_fac=0.0125)
            print(f"    {lbl:18s} cs2={cs2_t:.3f}: M_TOV={Mt:.4f} (2x:{Mt_2x:.4f}), L14={L14:.2f} (2x:{L14_2x:.2f}), R14={R14:.3f}, "
                  f"de_plat={de_s:.1f}, min(d_c)={dc_an:.5f}/{dc_fd:.5f}, bnd|dcs2|={bdcs:.1e}, |dp/de-cs2|={td_err:.1e}")
            assert bde < 1e-12 and bdcs < 1e-12 and td_err < 1e-6
            assert dc_an >= 0.20 and dc_fd >= 0.20 and Dt_a > df
            assert cmin >= min(cp, cs2_L_s) - 1e-9 and cmax <= cs2_t + 1e-9
            assert L14 <= 580.0 and L14_2x <= 580.0 and abs(Mt - Mt_2x) < 1e-5
            assert Mt > (2.01 if cs2_t < 0.515 else 2.08)

    # -------------------------------------------------------------------------
    # 3B. Bang-Bang (Delta >= 0 & d_c >= 0.20, cs2 <= 1) across L14 = 720..300:
    #     Self-consistently converged (de, th_cut) for c_plat=0 (with exact de_L),
    #     jump-free c_plat=0.01, and zero-softening c_plat=cs2_L, PLUS globally
    #     C^1-continuous-cs2 witnesses & non-Bang-Bang/shifted-jump tests.
    # -------------------------------------------------------------------------
    M_bb_soft_580 = None
    for which in ["soft", "stiff"]:
        n_low, p_low, e_low = make_low_arrays(which)
        eL, pL = float(e_low[-1]), float(p_low[-1])
        cs2_L = ceft_boundary_cs2(which)
        print(f"  [3B. Bang-Bang (Delta>=0 & d_c>=0.20, cs2<=1), {which}, cs2_L={cs2_L:.5f}]")

        def make_bb_plat(de_plat, th_cut, c_plat):
            e1 = eL + de_plat
            p1 = pL + c_plat * de_plat
            e_hit = (e1 - p1) / (1.0 - w_hi)
            p_hit = w_hi * e_hit
            e_cut = (e_hit - p_hit) / (2.0 / 3.0 + Rc * math.cos(th_cut))
            p_cut = e_cut * (1.0 / 3.0 - Rc * math.cos(th_cut))
            th2 = np.linspace(th_cut, math.pi, 180)
            e2 = e_cut * np.exp(th2 - th_cut)
            p2 = e2 * (1.0 / 3.0 - Rc * np.cos(th2))
            cs2_2 = 1.0 / 3.0 - Rc * np.cos(th2) + Rc * np.sin(th2)
            segs = []
            if c_plat > 0.0 and de_plat > 0.0:
                segs.append((pL, p1, lambda p, el=eL, pl=pL, cp=c_plat: (el + (p - pl) / cp, cp), eL, e1))
            segs.append((p1, p_cut, lambda p, es=e1, ps=p1: (es + (p - ps), 1.0), e1, e_cut))
            segs.append((p_cut, float(p2[-1]), make_fast_tab_eval(p2, e2, cs2_2), e_cut, float(e2[-1])))
            segs.append((float(p2[-1]), 8000.0, lambda p, w=w_lo: (p / w, w), float(e2[-1]), 8000.0 / w_lo))
            return PiecewiseEOS(which, segs), p2, e2

        def solve_3B(Llim, c_plat, tc_init=0.30, de_br=None, need_r14=True):
            def ev(d, tc):
                eos, p2, e2 = make_bb_plat(d, tc, c_plat)
                M_t, _, pc_t, _, _ = find_tov(eos, 100.0, float(p2[-1]), 11)
                e_t = float(np.interp(pc_t, p2, e2))
                return M_t, 1.0 / 3.0 - pc_t / e_t, eos

            de_lo, de_hi = de_br if de_br is not None else (55.0, 260.0)
            de_s = brentq(lambda d: get_L14_direct(make_bb_plat(d, tc_init, c_plat)[0])[1] - Llim, de_lo, de_hi, xtol=0.12)
            tc_s = brentq(lambda tc: ev(de_s, tc)[1], tc_init - 0.020, tc_init + 0.045, xtol=8e-4)
            _, l_chk = get_L14_direct(make_bb_plat(de_s, tc_s, c_plat)[0])
            if abs(l_chk - Llim) > 0.05:
                de_s2 = brentq(lambda d: get_L14_direct(make_bb_plat(d, tc_s, c_plat)[0])[1] - Llim,
                               max(30.0, de_s - 4.0), de_s + 4.0, xtol=0.08)
                if abs(de_s2 - de_s) > 0.25:
                    tc_s = brentq(lambda tc: ev(de_s2, tc)[1], tc_s - 0.012, tc_s + 0.012, xtol=6e-4)
            else:
                de_s2 = de_s
            Mt, Dt, eos = ev(de_s2, tc_s)
            R14, L14 = get_L14_direct(eos) if need_r14 else (float("nan"), Llim)
            return Mt, Dt, R14, L14, de_s2, tc_s

        tc_prev = 0.300 if which == "soft" else 0.307
        for Llim, br0 in [(720.0, (62.0, 84.0)), (580.0, (85.0, 108.0)), (450.0, (114.0, 140.0)),
                          (360.0, (140.0, 168.0)), (300.0, (164.0, 192.0))]:
            M0, D0, R0, _, de0, tc0 = solve_3B(Llim, 0.0, tc_prev, br0, need_r14=True)
            tc_prev = tc0
            M1, D1, _, _, de1, _ = solve_3B(Llim, 0.01, tc0 + 0.002, (de0 - 1.0, de0 + 8.0), need_r14=False)
            ML, DL, _, _, deL, _ = solve_3B(Llim, cs2_L, tc0 + 0.008, (de0 + 1.0, de0 + 80.0), need_r14=False)
            if which == "soft" and Llim == 580.0:
                M_bb_soft_580 = M0
            print(f"    L14={Llim:5.1f}: jump(c=0) M={M0:.4f} (R14={R0:5.2f}, de_L={de0:5.1f}, tc={tc0:.4f}) | "
                  f"plat(0.01) M={M1:.4f} (de={de1:5.1f}) | no-dip(cs2_L) M={ML:.4f} (de={deL:5.1f})")
            assert abs(D0) < 5e-4 and abs(D1) < 5e-4 and abs(DL) < 5e-4
            assert abs(M0 - M1) < 0.004

        # Globally C^1-continuous-cs2 witnesses at L14 <= 580 and <= 360:
        # strictly Delta_TOV > 0, strictly d_c >= 0.20, ZERO jump at n_L, verified on 2x finer grid!
        for Llim in [580.0, 360.0]:
            L_tgt = Llim - 2.0
            D_tgt = 0.0005  # strictly positive Delta_TOV > 0
            for cp, lbl in [(0.01, "C1(0.01)"), (cs2_L, "C1(cs2_L)")]:
                def ev_c1_3B(d, tc, nm=1):
                    eos, p_pi, _ = build_c1_bb(which, 1.0, d, tc, c_plat=cp, ramp_e=5.0, ramp_th=0.05, Rc_w=0.20005, n_mult=nm)
                    Mt, _, pc_t, _, _ = find_tov(eos, 100.0, p_pi, 11)
                    et, _ = eos.eval_in_seg(pc_t, eos.find_seg(pc_t))
                    return Mt, 1.0 / 3.0 - pc_t / et, pc_t, eos

                de_lo, de_hi = (90.0, 135.0) if Llim > 450.0 else (148.0, 240.0)
                de_s = brentq(lambda d: get_L14_direct(build_c1_bb(which, 1.0, d, 0.32, c_plat=cp, ramp_e=5.0, ramp_th=0.05, Rc_w=0.20005, n_mult=1)[0])[1] - L_tgt,
                              de_lo, de_hi, xtol=0.15)
                tc_s = brentq(lambda tc: ev_c1_3B(de_s, tc, 1)[1] - D_tgt, 0.28, 0.42, xtol=1e-3)
                _, l_chk = get_L14_direct(build_c1_bb(which, 1.0, de_s, tc_s, c_plat=cp, ramp_e=5.0, ramp_th=0.05, Rc_w=0.20005, n_mult=1)[0])
                if abs(l_chk - L_tgt) > 0.05:
                    de_s2 = brentq(lambda d: get_L14_direct(build_c1_bb(which, 1.0, d, tc_s, c_plat=cp, ramp_e=5.0, ramp_th=0.05, Rc_w=0.20005, n_mult=1)[0])[1] - L_tgt,
                                   max(de_lo, de_s - 4.0), min(de_hi, de_s + 4.0), xtol=0.08)
                    if abs(de_s2 - de_s) > 0.25:
                        tc_s = brentq(lambda tc: ev_c1_3B(de_s2, tc, 1)[1] - D_tgt, tc_s - 0.012, tc_s + 0.012, xtol=8e-4)
                else:
                    de_s2 = de_s
                Mt, Dt, pc_t, eos = ev_c1_3B(de_s2, tc_s, 2)
                Dt_a, bde, bdcs, td_err, dc_an, dc_fd, cmin, cmax = audit_c1_eos(eos, pc_t)
                Mt_2x = solve_tov_tidal(eos, pc_t, False, dr_max=0.02, sp_fac=0.015)[0]
                R14, L14 = get_L14_direct(eos)
                _, L14_2x = get_L14_direct(eos, dr_tidal=0.02, sp_fac=0.0125)
                print(f"    [{which:5s} {lbl:9s} L14<={Llim:3.0f}] M_TOV={Mt:.4f} (2x:{Mt_2x:.4f}), R14={R14:.3f}, L14={L14:.2f} (2x:{L14_2x:.2f}), "
                      f"de_plat={de_s2:.1f}, D_TOV={Dt_a:+.5f}, min(d_c)={dc_an:.5f}/{dc_fd:.5f}, bnd|dcs2|={bdcs:.1e}, |dp/de-cs2|={td_err:.1e}")
                assert bde < 1e-12 and bdcs < 1e-12 and td_err < 1e-6
                assert dc_an >= 0.20 and dc_fd >= 0.20 and Dt_a > 0.0
                assert cmin >= min(cp, cs2_L) - 1e-9 and cmax <= 1.0 + 1e-9
                assert L14 <= Llim and L14_2x <= Llim and abs(Mt - Mt_2x) < 1e-5

    # Request 2: Non-Bang-Bang u(theta) & shifted-jump adversarial tests for 3B (soft, L14=580)
    print("  [3B. Request 2 adversarial tests: non-Bang-Bang u(theta) & shifted jump (soft, L14=580)]")
    _, p_low, e_low = make_low_arrays("soft")
    eL, pL = float(e_low[-1]), float(p_low[-1])

    def build_general_u_eos(de0, u_func, dp_shift=0.0):
        if dp_shift > 0.0:
            p_pt, e_bef = pL + dp_shift, eL + dp_shift
            e1, p1 = e_bef + de0, p_pt
            segs_pre = [(pL, p_pt, lambda p, el=eL, pl=pL: (el + (p - pl), 1.0), eL, e_bef)]
        else:
            e1, p1, segs_pre = eL + de0, pL, []
        e_hit = (e1 - p1) / (1.0 - w_hi); p_hit = w_hi * e_hit
        ths = np.linspace(0.0, math.pi, 300)
        x = math.log(e_hit)
        es = [e_hit]; ps = [p_hit]; cs2s = [1.0 / 3.0 - Rc + u_func(0.0) * (2.0 / 3.0 + Rc)]
        for k in range(len(ths) - 1):
            t0, t1 = float(ths[k]), float(ths[k + 1]); dt = t1 - t0

            def c_fn(t):
                cc = 1.0 / 3.0 - Rc * math.cos(t) + Rc * math.sin(t)
                return cc + u_func(t) * (1.0 - cc)

            def dxdt(t):
                ut, st = u_func(t), math.sin(t)
                if abs(st) < 1e-12:
                    return 1.0 if ut < 1e-12 else 0.0
                return Rc * st / (c_fn(t) - 1.0 / 3.0 + Rc * math.cos(t))

            x += (dt / 6.0) * (dxdt(t0) + 4.0 * dxdt(0.5 * (t0 + t1)) + dxdt(t1))
            ek = math.exp(x)
            es.append(ek); ps.append(ek * (1.0 / 3.0 - Rc * math.cos(t1))); cs2s.append(c_fn(t1))
        es, ps, cs2s = np.array(es), np.array(ps), np.array(cs2s)
        eos = PiecewiseEOS("soft", segs_pre + [
            (p1, p_hit, lambda p, es_=e1, ps_=p1: (es_ + (p - ps_), 1.0), e1, e_hit),
            (p_hit, float(ps[-1]), make_fast_tab_eval(ps, es, cs2s), e_hit, float(es[-1])),
            (float(ps[-1]), 8000.0, lambda p, w=w_lo: (p / w, w), float(es[-1]), 8000.0 / w_lo),
        ])
        return eos, ps, es

    def eval_cu(de0, u0):
        eos, ps, es = build_general_u_eos(de0, lambda t, u=u0: u)
        Mt, _, pc_t, _, _ = find_tov(eos, 12.0, float(ps[-1]), 18)
        return Mt, 1.0 / 3.0 - pc_t / float(np.interp(pc_t, ps, es)), eos

    de_cu = brentq(lambda d: get_L14_direct(build_general_u_eos(d, lambda t: 0.02)[0])[1] - 580.0, 50.0, 140.0, xtol=0.1)
    u0_s = brentq(lambda u: eval_cu(de_cu, u)[1], 0.0, 0.3, xtol=1e-3)
    de_cu = brentq(lambda d: get_L14_direct(build_general_u_eos(d, lambda t, u=u0_s: u)[0])[1] - 580.0, 50.0, 140.0, xtol=0.05)
    u0_s = brentq(lambda u: eval_cu(de_cu, u)[1], 0.0, 0.3, xtol=1e-3)
    Mt_cu, Dt_cu, _ = eval_cu(de_cu, u0_s)
    print(f"    Constant u={u0_s:.4f}: de={de_cu:.2f}, M_TOV={Mt_cu:.4f} (D_TOV={Dt_cu:+.5f}) < {M_bb_soft_580:.4f}")
    assert Mt_cu < 2.12

    def eval_rb(de0, th_sw):
        eos, ps, es = build_general_u_eos(de0, lambda t, ts=th_sw: 1.0 if t >= ts else 0.0)
        Mt, _, pc_t, _, _ = find_tov(eos, 12.0, float(ps[-1]), 18)
        return Mt, 1.0 / 3.0 - pc_t / float(np.interp(pc_t, ps, es)), eos

    de_rb = brentq(lambda d: get_L14_direct(build_general_u_eos(d, lambda t: 1.0 if t >= 1.35 else 0.0)[0])[1] - 580.0, 40.0, 140.0, xtol=0.05)
    ts_s = brentq(lambda ts: eval_rb(de_rb, ts)[1], 0.5, 1.56, xtol=1e-3)
    Mt_rb, Dt_rb, _ = eval_rb(de_rb, ts_s)
    print(f"    Reversed Bang-Bang (th_sw={ts_s:.4f}): de={de_rb:.2f}, M_TOV={Mt_rb:.4f} < {M_bb_soft_580:.4f}")
    assert Mt_rb < 2.00

    for dp_sh in [3.0, 6.0]:
        def ev_sh(d, tc):
            eos, ps, es = build_general_u_eos(d, lambda t, tc_=tc: 1.0 if t <= tc_ else 0.0, dp_shift=dp_sh)
            Mt, _, pc_t, _, _ = find_tov(eos, 12.0, float(ps[-1]), 18)
            return Mt, 1.0 / 3.0 - pc_t / float(np.interp(pc_t, ps, es)), eos

        de_sh = brentq(lambda d: get_L14_direct(build_general_u_eos(d, lambda t: 1.0 if t <= 0.31 else 0.0, dp_shift=dp_sh)[0])[1] - 580.0,
                       40.0, 140.0, xtol=0.05)
        tc_sh = brentq(lambda tc: ev_sh(de_sh, tc)[1], 0.20, 0.45, xtol=1e-3)
        de_sh = brentq(lambda d: get_L14_direct(build_general_u_eos(d, lambda t, tc_=tc_sh: 1.0 if t <= tc_ else 0.0, dp_shift=dp_sh)[0])[1] - 580.0,
                       40.0, 140.0, xtol=0.05)
        tc_sh = brentq(lambda tc: ev_sh(de_sh, tc)[1], 0.20, 0.45, xtol=1e-3)
        Mt_sh, Dt_sh, eos_sh = ev_sh(de_sh, tc_sh)
        R14_sh, L14_sh = get_L14_direct(eos_sh)
        print(f"    Shifted-jump BB (dp={dp_sh:3.1f}): de={de_sh:.2f}, tc={tc_sh:.4f}, R14={R14_sh:.2f}, L14={L14_sh:.1f}, M_TOV={Mt_sh:.4f} < {M_bb_soft_580:.4f}")
        assert Mt_sh < M_bb_soft_580

    # -------------------------------------------------------------------------
    # 3C. REQUEST 3: Corrected Seidov latent-heat analysis:
    #     (i) Delta_e_Seidov/e_PT = 1 - (3/2)*Delta_PT across Delta_PT in {0.00, 0.05, 0.10, 0.1477}
    #         and c_post^2 in {1.0, 1/3} (global twin-star max over full high-p range up to 15000 MeV/fm^3!),
    #     (ii) Explicit counterexample proving Delta_min <= 0.1477 does NOT bound Delta_PT,
    #     (iii) Special-case Delta_PT = 0 compactness scan (explicitly labeled Delta_PT = 0!).
    # -------------------------------------------------------------------------
    print("  [3C. Request 3: Seidov 1-(3/2)Delta_PT & full-range nonlinear TOV across Delta_PT and c_post^2 (soft, de=95)]")
    e1 = eL + 95.0
    for D_pt in [0.00, 0.05, 0.10, 0.1477]:
        w_pt = 1.0 / 3.0 - D_pt
        e_pt = (e1 - pL) / (1.0 - w_pt)
        p_pt = w_pt * e_pt
        eos0 = PiecewiseEOS("soft", [(pL, 5000.0, lambda p, es=e1, pl=pL: (es + (p - pl), 1.0), e1, e1 + 5000.0 - pL)])
        M_pt = solve_tov_tidal(eos0, p_pt, False, dr_max=0.04)[0]
        seidov = 1.0 - 1.5 * D_pt
        row = f"    D_PT={D_pt:.4f} (e_PT={e_pt:5.1f}, p_PT={p_pt:5.1f}, M_PT={M_pt:.3f}): Seidov={seidov:.4f} ({seidov*e_pt:5.1f})"
        for c_post in [1.0, 1.0 / 3.0]:
            def make_fopt_eos(d_lat, cp=c_post):
                ea = e_pt + d_lat
                return PiecewiseEOS("soft", [
                    (pL, p_pt, lambda p, es=e1, pl=pL: (es + (p - pl), 1.0), e1, e_pt),
                    (p_pt, 20000.0, lambda p, ea_=ea, pp=p_pt, c=cp: (ea_ + (p - pp) / c, c), ea, ea + (20000.0 - p_pt) / cp),
                ])

            def restab_loc(d_lat, cp=c_post):
                return solve_tov_tidal(make_fopt_eos(d_lat, cp), 1.001 * p_pt, False, dr_max=0.04)[0] - M_pt

            def restab_global(d_lat, cp=c_post):
                eos_f = make_fopt_eos(d_lat, cp)
                grid = np.geomspace(1.02 * p_pt, 15000.0, 22)
                ms = [solve_tov_tidal(eos_f, pc, False, dr_max=0.05)[0] for pc in grid]
                idx = int(np.argmax(ms))
                if idx == 0:
                    return solve_tov_tidal(eos_f, grid[0], False, dr_max=0.04)[0] - M_pt
                lo = math.log(grid[max(0, idx - 1)])
                hi = math.log(grid[min(len(grid) - 1, idx + 1)])
                opt = minimize_scalar(lambda lp: -solve_tov_tidal(eos_f, math.exp(lp), False, dr_max=0.04)[0],
                                      bounds=(lo, hi), method="bounded", options={"xatol": 1e-3})
                return (-opt.fun) - M_pt

            d_loc = brentq(restab_loc, 0.05 * e_pt, 1.05 * e_pt, xtol=0.05)
            hi_g = 0.6 * e_pt
            while restab_global(hi_g) > 0.0 and hi_g < 5.0 * e_pt:
                hi_g *= 1.5
            d_glob = brentq(restab_global, 0.01 * e_pt, hi_g, xtol=0.05)
            row += f" | c_post={c_post:.2f}: loc={d_loc/e_pt:.3f}, no-twin={d_glob/e_pt:.3f}"
            assert abs(d_loc / e_pt - seidov) < 0.06
        print(row)

    print("  [3C. Request 3 counterexample: pre-PT softening (gamma<1) gives Delta_PT > 0.1477 & Seidov < 0.7785]")
    e1_ce = eL + 95.0
    p_a = 80.0
    e_a = e1_ce + (p_a - pL)
    D_min_ce = 1.0 / 3.0 - p_a / e_a
    eos_ce = PiecewiseEOS("soft", [
        (pL, p_a, lambda p, es=e1_ce, pl=pL: (es + (p - pl), 1.0), e1_ce, e_a),
        (p_a, 5000.0, lambda p, ea=e_a, pa=p_a: (ea + (p - pa) / 0.05, 0.05), e_a, e_a + (5000.0 - p_a) / 0.05),
    ])
    M_ce, _, pc_ce, _, _ = find_tov(eos_ce, 15.0, 300.0, 24)
    R14_ce, L14_ce = get_L14_direct(eos_ce)
    e_ce, _ = eos_ce.eval_in_seg(pc_ce, eos_ce.find_seg(pc_ce))
    D_pt_ce = 1.0 / 3.0 - pc_ce / e_ce
    seidov_ce = 1.0 - 1.5 * D_pt_ce
    # Verify stability (dM/dp_c > 0) all the way up to pc_ce
    ms_ce = [solve_tov_tidal(eos_ce, pc, False, dr_max=0.04)[0] for pc in np.linspace(20.0, pc_ce, 12)]
    assert np.all(np.diff(ms_ce) > 0.0)
    print(f"    Continuous softening (c=0.05 above p_a=80): L14={L14_ce:.1f}, R14={R14_ce:.2f}, M_TOV={M_ce:.4f} (>2.08), "
          f"Delta_min={D_min_ce:.4f} -> Delta_PT(p_TOV)={D_pt_ce:.4f} (>0.1477) => Seidov={seidov_ce:.4f} (<0.7785)")
    assert L14_ce <= 580.0 and M_ce > 2.08 and D_min_ce < 0.1477 and D_pt_ce > 0.18 and seidov_ce < 0.73

    print("  [3C. Special-case Delta_PT = 0 compactness scan (Seidov = 1.000 e_PT holds ONLY at Delta_PT = 0)]")
    for de in [95.0, 120.0, 150.0, 200.0]:
        e1_s = eL + de
        e_pt = 1.5 * (e1_s - pL)
        p_pt = e_pt / 3.0
        eos0 = PiecewiseEOS("soft", [(pL, 5000.0, lambda p, es=e1_s, pl=pL: (es + (p - pl), 1.0), e1_s, e1_s + 5000.0 - pL)])
        M_pt = solve_tov_tidal(eos0, p_pt, False, dr_max=0.04)[0]
        R14, L14 = get_L14_direct(eos0)

        def restab0(d_lat, factors):
            ea = e_pt + d_lat
            eos_f = PiecewiseEOS("soft", [
                (pL, p_pt, lambda p, es=e1_s, pl=pL: (es + (p - pl), 1.0), e1_s, e_pt),
                (p_pt, 20000.0, lambda p, ea_=ea, pp=p_pt: (ea_ + (p - pp), 1.0), ea, ea + 20000.0 - p_pt),
            ])
            return max(solve_tov_tidal(eos_f, p_pt * f, False, dr_max=0.04)[0] for f in factors) - M_pt

        dlat_imm = brentq(lambda d: restab0(d, [1.001, 1.005, 1.02, 1.2, 2.5, 5.0]), 0.80 * e_pt, 1.05 * e_pt, xtol=0.05)
        dlat_mac = brentq(lambda d: restab0(d, [1.02, 1.10, 1.30, 2.0, 4.0, 8.0, 15.0]), 0.65 * e_pt, 0.95 * e_pt, xtol=0.05)
        assert restab0(1.00 * e_pt, [1.0005, 1.002, 1.02, 1.5, 4.0, 10.0]) < 0.0
        print(f"    de_L={de:5.1f} (R14={R14:5.2f} km, L14={L14:5.1f}): e_PT={e_pt:5.1f}, M(e_PT)={M_pt:.3f} | "
              f"Seidov={e_pt:5.1f} (1.000), imm(1.001p)={dlat_imm:5.1f} ({dlat_imm/e_pt:.3f}), no-twin(1.02p)={dlat_mac:5.1f} ({dlat_mac/e_pt:.3f})")
        assert 0.93 < dlat_imm / e_pt < 0.98 and 0.80 < dlat_mac / e_pt < 0.85
    print("  SUITE 3 PASSED.\n")


# =============================================================================
# SUITE 4: RESULT 4 — EXPLICIT SMOOTH (ZERO-FOPT) NON-CONFORMAL BYPASS CORRIDOR
# =============================================================================
def suite_4_smooth_bypass_corridor():
    print("=" * 78)
    print("SUITE 4: RESULT 4 — EXPLICIT SMOOTH (ZERO-FOPT) NON-CONFORMAL BYPASS & pQCD BRIDGE")
    print("=" * 78)
    params_list = [
        (0.62, 340.0, 45.0),
        (0.62, 370.0, 45.0),
        (0.65, 355.0, 45.0),
        (0.70, 365.0, 45.0),
        (0.75, 390.0, 45.0),
    ]
    n_excl_10_X05 = 0
    for which in ["soft", "stiff"]:
        n_low, p_low, e_low = make_low_arrays(which)
        eL, pL, nL = float(e_low[-1]), float(p_low[-1]), float(n_low[-1])
        muL = (eL + pL) / nL
        cs2_L = ceft_boundary_cs2(which)
        print(f"  --- cEFT: {which} (cs2_L={cs2_L:.5f}) ---")

        for cp, emid, w_tr in params_list:
            es = np.geomspace(eL, 5000.0, 2000)
            cs2s = cs2_L + (cp - cs2_L) * 0.5 * (1.0 + np.tanh((es - emid) / w_tr))
            match_offset = float(cs2s[0] - cs2_L)
            assert np.all(np.diff(cs2s) >= 0.0) and np.all(np.diff(cs2s[es < emid + 15.0 * w_tr]) > 0.0) and np.max(cs2s) < 1.0
            assert match_offset < 4e-4
            ps = np.empty_like(es); ps[0] = pL
            ps[1:] = pL + np.cumsum(0.5 * (cs2s[:-1] + cs2s[1:]) * np.diff(es))
            h = es + ps
            dln_mu = np.diff(ps) * np.log(h[1:] / h[:-1]) / np.diff(h)
            mus = muL * np.exp(np.concatenate([[0.0], np.cumsum(dln_mu)]))
            ns = h / mus
            Ds = 1.0 / 3.0 - ps / es
            Dps = ps / es - cs2s
            dcs = np.sqrt(Ds**2 + Dps**2)

            eos = PiecewiseEOS(which, [(pL, float(ps[-1]), make_fast_tab_eval(ps, es, cs2s), eL, float(es[-1]))])
            M_t, _, pc_t, pb, Mb = find_tov(eos, 12.0, 1800.0, 24)
            R14, L14 = get_star_obs(eos, 1.4, pb, Mb, M_t, pc_t)
            R20, _ = get_star_obs(eos, 2.0, pb, Mb, M_t, pc_t)

            e_t = float(np.interp(pc_t, ps, es))
            n_t = float(np.interp(pc_t, ps, ns))
            mu_t = float(np.interp(pc_t, ps, mus))
            D_t = 1.0 / 3.0 - pc_t / e_t
            dc_min = float(np.min(dcs[es <= e_t]))
            p_15 = float(np.interp(1.5 * N_SAT, ns, ps))
            p_20 = float(np.interp(2.0 * N_SAT, ns, ps))
            p_free_t = 3.0 * ((mu_t / 3.0)**4) / (4.0 * math.pi**2 * (HBARC**3))
            p_over_pf = pc_t / p_free_t
            slope_pf = (3.0 * e_t / p_free_t) * D_t

            chk_tov = [pqcd_is_allowed(mu_t, n_t, pc_t, X, 1.0) for X in [0.5, 1.0, 2.0]]
            I_tov = [c[1] for c in chk_tov]
            mu_12 = float(np.interp(1.2 * n_t, ns, mus))
            p_12 = float(np.interp(1.2 * n_t, ns, ps))
            chk_12 = [pqcd_is_allowed(mu_12, 1.2 * n_t, p_12, X, 1.0) for X in [0.5, 1.0, 2.0]]
            I_12 = [c[1] for c in chk_12]
            mu_10 = float(np.interp(10.0 * N_SAT, ns, mus))
            p_10 = float(np.interp(10.0 * N_SAT, ns, ps))
            chk_10 = [pqcd_is_allowed(mu_10, 10.0 * N_SAT, p_10, X, 1.0) for X in [0.5, 1.0, 2.0]]
            I_10 = [c[1] for c in chk_10]
            if not chk_10[0][0]:
                n_excl_10_X05 += 1

            print(f"    cp={cp:.2f}, emid={emid:5.1f}: M_TOV={M_t:.3f}, R14={R14:.2f}, L14={L14:5.1f}, R20={R20:.2f}, "
                  f"dc_min={dc_min:.4f}, D_TOV={D_t:+.4f}, n_TOV={n_t/N_SAT:.2f}ns (cs2(eL+)-cs2_L={match_offset:.1e})")
            print(f"      p(1.5,2.0ns)=({p_15:.2f},{p_20:.2f}) | p/pF={p_over_pf:.3f} (slope={slope_pf:+.3f}) | "
                  f"I(n_TOV)=({I_tov[0]:.3f},{I_tov[1]:.3f},{I_tov[2]:.3f}) | I(1.2n_TOV,X=2)={I_12[2]:.3f} | "
                  f"10ns pass(X=0.5,1,2)=({int(chk_10[0][0])},{int(chk_10[1][0])},{int(chk_10[2][0])}) I0.5={I_10[0]:.2f}")

            assert dc_min > 0.205, f"d_c dropped below 0.20: {dc_min}"
            assert D_t < -0.10 and slope_pf < -0.25
            assert 2.20 < M_t < 2.39 and 150.0 < L14 < 400.0 and 10.90 < R14 < 12.10 and R20 > 11.20
            assert all(c[0] and 0.0 < c[1] < 1.0 for c in chk_tov), f"Failed pQCD at n_TOV: {chk_tov}"
            assert (not chk_12[2][0]) and I_12[2] > 1.0, f"Expected X=2 exclusion at 1.2 n_TOV: {chk_12}"
            assert (not chk_10[1][0]) and (not chk_10[2][0]), f"Expected X>=1 exclusion at 10 n_s: {chk_10}"

            if cp == 0.62 and emid == 340.0:
                print(f"      [Explicit causal continuation of flagship ({which}) to pQCD (mu_TOV={mu_t:.1f} MeV, p_TOV={pc_t:.1f} MeV/fm^3):]")
                for X in [0.5, 1.0, 2.0]:
                    a = PQCD_ANCHORS[X]
                    muH, nH, pH = a["muH"], a["nH"], a["pH"]
                    dp = pH - pc_t
                    muc = math.sqrt(mu_t * muH * (muH * nH - mu_t * n_t - 2.0 * dp) / (mu_t * nH - muH * n_t))
                    n_m, n_p = n_t * (muc / mu_t), nH * (muc / muH)
                    dp_chk = 0.5 * n_t * (muc**2 / mu_t - mu_t) + 0.5 * nH * (muH - muc**2 / muH)
                    assert mu_t < muc < muH and n_m < n_p and abs(dp_chk - dp) < 1e-9
                    c_grid = np.linspace(0.18, 1.0, 400)
                    c_ok = [c for c in c_grid if pqcd_is_allowed(mu_t, n_t, pc_t, X, c)[0]]
                    c_br_min = min(c_ok)
                    n24, p24 = pqcd_n3lo_star(2.4, X)
                    n30, p30 = pqcd_n3lo_star(3.0, X)
                    ok24, I24 = pqcd_is_allowed(mu_t, n_t, pc_t, X, 1.0, dict(muH=2400.0, nH=n24, pH=p24))
                    ok30, I30 = pqcd_is_allowed(mu_t, n_t, pc_t, X, 1.0, dict(muH=3000.0, nH=n30, pH=p30))
                    assert ok24 and ok30 and 0.0 < I24 < 1.0 and 0.0 < I30 < 1.0
                    print(f"        X={X:.1f}: mu_c={muc:.1f} MeV (jump {n_m/N_SAT:.2f}->{n_p/N_SAT:.2f} ns), "
                          f"|dp_err|={abs(dp_chk-dp):.1e}, c_br_min={c_br_min:.4f} | I(2.4GeV)={I24:.4f}, I(3.0GeV)={I30:.4f}")

    print(f"  [10 n_s pQCD exclusion summary across all 10 corridor models: 10/10 excluded for X=1,2; {n_excl_10_X05}/10 excluded at X=0.5]")
    assert n_excl_10_X05 == 9
    print("  SUITE 4 PASSED.\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    t0 = time.time()
    for fn in [
        suite_0_benchmarks,
        suite_1_analytic_phase_plane,
        suite_2_branch1_and_fopt_cs2,
        suite_3_smooth_trilemma_and_fopt,
        suite_4_smooth_bypass_corridor,
    ]:
        ts = time.time()
        fn()
        print(f"  [{fn.__name__} elapsed: {time.time() - ts:.2f} s]\n")
    elapsed = time.time() - t0
    print("=" * 78)
    print(f"ALL 5 SUITES (0-4) PASSED SUCCESSFULLY IN {elapsed:.2f} s")
    print("=" * 78)
    sys.exit(0)
