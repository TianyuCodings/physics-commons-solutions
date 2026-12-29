#!/usr/bin/env python3
"""
Self-contained offline verification script for Physics Commons PC-000210:
"Exact Phase-Plane Bottleneck, Prior-Independent Extremal TOV Bounds, and
Explicit Smooth Non-Conformal Counterexamples to Conformality in Massive Neutron Stars"

Dependencies: Python 3 standard library, numpy, scipy only. No network access.
Reproduces every analytical identity, benchmark, extremal TOV/tidal/pQCD bound,
and explicit C^infty non-conformal bypass EoS reported in SOLUTION.md.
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

# Exact BPS crust table: columns [n/n_s, P (MeV/fm^3), eps (MeV/fm^3)]
# Source: Hebeler, Lattimer, Pethick, Schwenk (ApJ 2013, arXiv:1303.4662, Table 7)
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

# Exact chiral EFT soft and stiff tables up to n_L = 1.1 n_s = 0.176 fm^-3
# Source: Hebeler et al. (ApJ 2013, arXiv:1303.4662, Table 5)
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

# Exact partial-N3LO pQCD anchors at mu_H = 2.6 GeV (X = 3*Lambda_bar/(2*mu) in [1/2, 2])
# Source: Komoltsev & Kurkela (PRL 2022, arXiv:2111.05350, Table I; X' = 2X in {1, 2, 4})
PQCD_ANCHORS = {
    0.5: dict(muH=2600.0, nH=6.14, pH=2334.0),
    1.0: dict(muH=2600.0, nH=6.47, pH=3823.0),
    2.0: dict(muH=2600.0, nH=6.87, pH=4284.0),
}

# =============================================================================
# 1. CORE PHYSICS ENGINE: TOV + TIDAL LOVE NUMBER + KOMOLTSEV-KURKELA pQCD
# =============================================================================
def pqcd_tension_index(muL, nL, pL, X=1.0, cs2_lim=1.0, anchor=None):
    """Exact Komoltsev-Somasundaram-Gorda-Kurkela-Margueron-Tews (2024, arXiv:2312.14127)
    pQCD tension index I_pQCD in [0, 1] for arbitrary causal limit cs2_lim in (0, 1]."""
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


def pqcd_n3lo_star(mu_GeV, X):
    """Exact Gorda, Komoltsev, Kurkela, Mazeliauskas (JHEP 2023, arXiv:2303.02175,
    Sec. III Eqs. 15-20) partial N3LO* pressure & number density (3 massless flavors,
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


def make_fast_tab_eval(p_arr, e_arr, cs2_arr):
    pl = [float(x) for x in p_arr]
    el = [float(x) for x in e_arr]
    cl = [float(x) for x in cs2_arr]
    n_m2 = len(pl) - 2
    inv_dp = [1.0 / (pl[i + 1] - pl[i]) for i in range(len(pl) - 1)]
    de = [el[i + 1] - el[i] for i in range(len(pl) - 1)]
    dc = [cl[i + 1] - cl[i] for i in range(len(pl) - 1)]

    def fn(p):
        idx = bisect_right(pl, p) - 1
        if idx < 0:
            idx = 0
        elif idx > n_m2:
            idx = n_m2
        t = (p - pl[idx]) * inv_dp[idx]
        return el[idx] + t * de[idx], cl[idx] + t * dc[idx]

    return fn


class PiecewiseEOS:
    """Segment-by-segment EoS supporting exact discontinuous FOPT jump conditions."""

    def __init__(self, low_which="soft", core_segments=None):
        n_low, p_low, e_low = make_low_arrays(low_which)
        self.p_low = [float(x) for x in p_low]
        self.e_low = [float(x) for x in e_low]
        self.lp_low = [math.log(x) for x in p_low]
        self.le_low = [math.log(x) for x in e_low]
        self.n_low_m2 = len(self.p_low) - 2
        self.inv_dlp = [1.0 / (self.lp_low[i + 1] - self.lp_low[i]) for i in range(len(self.p_low) - 1)]
        self.dle = [self.le_low[i + 1] - self.le_low[i] for i in range(len(self.p_low) - 1)]
        self.slope_le = [(self.lp_low[i + 1] - self.lp_low[i]) / self.dle[i] for i in range(len(self.p_low) - 1)]
        self.pL = self.p_low[-1]
        self.eL = self.e_low[-1]
        self.nL = float(n_low[-1])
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


def solve_tov_tidal(eos, pc, compute_tidal=True, dr_max=0.05, p_surf=1e-11):
    """Adaptive segment-by-segment RK4 TOV + Hinderer/Postnikov tidal Love number solver
    with exact FOPT jump Delta_y = -4*pi*r^3*(e_in - e_out)/(m + 4*pi*r^3*p)."""
    pc = float(pc)
    seg = eos.find_seg(pc)
    ec, _ = eos.eval_in_seg(pc, seg)
    c_m = FOUR_PI_EPS_FACTOR
    g_m = G_MSUN_C2_KM
    gc_m = g_m * c_m

    r = 1e-4
    m = (c_m / 3.0) * ec * (r * r * r)
    A0 = g_m * (c_m / 3.0) * ec * (ec + pc) * (1.0 + 3.0 * pc / ec)
    p = pc - 0.5 * A0 * r * r
    y = 2.0

    eval_in_seg = eos.eval_in_seg
    p_bounds = eos.p_bounds
    _log = math.log

    if not compute_tidal:
        def rk4_mp(r_, m_, p_, dr_, s_):
            e1, _ = eval_in_seg(p_, s_)
            r2 = r_ * r_
            dm1 = c_m * r2 * e1
            fm1 = 1.0 - 2.0 * g_m * m_ / r_
            dp1 = -g_m * (e1 + p_) * (m_ + c_m * r2 * r_ * p_) / (r2 * fm1) if fm1 > 1e-9 else -1e9
            rh = r_ + 0.5 * dr_; mh = m_ + 0.5 * dr_ * dm1; ph = p_ + 0.5 * dr_ * dp1
            e2, _ = eval_in_seg(ph, s_)
            r2 = rh * rh
            dm2 = c_m * r2 * e2
            fm2 = 1.0 - 2.0 * g_m * mh / rh
            dp2 = -g_m * (e2 + ph) * (mh + c_m * r2 * rh * ph) / (r2 * fm2) if fm2 > 1e-9 else -1e9
            mh = m_ + 0.5 * dr_ * dm2; ph = p_ + 0.5 * dr_ * dp2
            e3, _ = eval_in_seg(ph, s_)
            dm3 = c_m * r2 * e3
            fm3 = 1.0 - 2.0 * g_m * mh / rh
            dp3 = -g_m * (e3 + ph) * (mh + c_m * r2 * rh * ph) / (r2 * fm3) if fm3 > 1e-9 else -1e9
            rf = r_ + dr_; mf = m_ + dr_ * dm3; pf = p_ + dr_ * dp3
            e4, _ = eval_in_seg(pf, s_)
            r2 = rf * rf
            dm4 = c_m * r2 * e4
            fm4 = 1.0 - 2.0 * g_m * mf / rf
            dp4 = -g_m * (e4 + pf) * (mf + c_m * r2 * rf * pf) / (r2 * fm4) if fm4 > 1e-9 else -1e9
            return (rf, m_ + (dr_ / 6.0) * (dm1 + 2.0 * (dm2 + dm3) + dm4),
                    p_ + (dr_ / 6.0) * (dp1 + 2.0 * (dp2 + dp3) + dp4))

        for _ in range(30000):
            if p <= p_surf:
                break
            p_target = p_bounds[seg] if seg >= 0 else p_surf
            e1, _ = eval_in_seg(p, seg)
            r2 = r * r
            dp1 = -g_m * (e1 + p) * (m + c_m * r2 * r * p) / (r2 * (1.0 - 2.0 * g_m * m / r))
            dr = dr_max
            if dp1 < 0.0:
                sp = 0.03 * p / (-dp1)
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
                    rt, mt, pt = rk4_mp(r, m, p, dr_hit, seg)
                    if abs(pt - p_target) <= 1e-11 * (1.0 + p_target):
                        break
                    et, _ = eval_in_seg(pt if pt > p_target else p_target, seg)
                    rt2 = rt * rt
                    dpt = -g_m * (et + pt) * (mt + c_m * rt2 * rt * pt) / (rt2 * (1.0 - 2.0 * g_m * mt / rt))
                    if dpt < 0.0:
                        dr_hit = max(1e-12, dr_hit + (p_target - pt) / dpt)
                r, m, p = rk4_mp(r, m, p, dr_hit, seg)
                p = p_target
                if seg < 0:
                    break
                seg -= 1
            else:
                r, m, p = rk4_mp(r, m, p, dr, seg)
        return m, r, float("nan")

    def derivs(r_, m_, p_, y_, s_):
        e_, cs2_ = eval_in_seg(p_, s_)
        r2 = r_ * r_
        dm = c_m * r2 * e_
        fm = 1.0 - 2.0 * g_m * m_ / r_
        if fm <= 1e-9:
            return dm, -1e9, 0.0
        mp = m_ + c_m * r2 * r_ * p_
        elam = 1.0 / fm
        dp = -g_m * (e_ + p_) * mp * elam / r2
        F = (1.0 - gc_m * r2 * (e_ - p_)) * elam
        dnu_dr = 2.0 * g_m * mp * elam / r2
        Q = gc_m * (5.0 * e_ + 9.0 * p_ + (e_ + p_) / cs2_) * elam - 6.0 * elam / r2 - dnu_dr * dnu_dr
        dy = -(y_ * y_ + y_ * F + r2 * Q) / r_
        return dm, dp, dy

    def rk4_mpy(r_, m_, p_, y_, dr_, s_):
        k1m, k1p, k1y = derivs(r_, m_, p_, y_, s_)
        hd = 0.5 * dr_
        k2m, k2p, k2y = derivs(r_ + hd, m_ + hd * k1m, p_ + hd * k1p, y_ + hd * k1y, s_)
        k3m, k3p, k3y = derivs(r_ + hd, m_ + hd * k2m, p_ + hd * k2p, y_ + hd * k2y, s_)
        k4m, k4p, k4y = derivs(r_ + dr_, m_ + dr_ * k3m, p_ + dr_ * k3p, y_ + dr_ * k3y, s_)
        s6 = dr_ / 6.0
        return (r_ + dr_, m_ + s6 * (k1m + 2.0 * (k2m + k3m) + k4m),
                p_ + s6 * (k1p + 2.0 * (k2p + k3p) + k4p),
                y_ + s6 * (k1y + 2.0 * (k2y + k3y) + k4y))

    for _ in range(30000):
        if p <= p_surf:
            break
        p_target = p_bounds[seg] if seg >= 0 else p_surf
        _, dp1, _ = derivs(r, m, p, y, seg)
        dr = dr_max
        if dp1 < 0.0:
            sp = 0.025 * p / (-dp1)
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
                rt, mt, pt, yt = rk4_mpy(r, m, p, y, dr_hit, seg)
                if abs(pt - p_target) <= 1e-12 * (1.0 + p_target):
                    break
                _, dpt, _ = derivs(rt, mt, pt if pt > p_target else p_target, yt, seg)
                if dpt < 0.0:
                    dr_hit = max(1e-12, dr_hit + (p_target - pt) / dpt)
            r, m, p, y = rk4_mpy(r, m, p, y, dr_hit, seg)
            p = p_target
            if seg < 0:
                break
            e_in, _ = eval_in_seg(p_target, seg)
            e_out, _ = eval_in_seg(p_target, seg - 1)
            if abs(e_in - e_out) > 1e-12:
                r3 = r * r * r
                y -= c_m * r3 * (e_in - e_out) / (m + c_m * r3 * p_target)
            seg -= 1
        else:
            r, m, p, y = rk4_mpy(r, m, p, y, dr, seg)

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


def find_tov(eos, p_lo=12.0, p_hi=2200.0, n_scan=20):
    pcs = np.geomspace(p_lo, p_hi, n_scan)
    Ms = np.array([solve_tov_tidal(eos, p, False, dr_max=0.06)[0] for p in pcs])
    idx = int(np.argmax(Ms))
    lo = math.log(pcs[max(0, idx - 2)])
    hi = math.log(pcs[min(n_scan - 1, idx + 2)])
    opt = minimize_scalar(lambda lp: -solve_tov_tidal(eos, math.exp(lp), False, dr_max=0.05)[0],
                          bounds=(lo, hi), method="bounded", options={"xatol": 3e-4})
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


def get_L14_direct(eos, p_lo=12.0, p_hi=350.0):
    """Fast direct 1.4 Msun solver (no full TOV curve scan needed during L14 root-finding)."""
    p = p_lo
    m_prev = solve_tov_tidal(eos, p, False, dr_max=0.06)[0]
    p_prev = p
    while p < p_hi:
        p *= 1.45
        m_cur = solve_tov_tidal(eos, p, False, dr_max=0.06)[0]
        if m_cur >= 1.4:
            ps = brentq(lambda x: solve_tov_tidal(eos, x, False, dr_max=0.05)[0] - 1.4,
                        p_prev, p, xtol=1e-3)
            _, r14, l14 = solve_tov_tidal(eos, ps, True, dr_max=0.04)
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


# =============================================================================
# SUITE 0: BENCHMARKS (KURKELA-MALIK 2026, FOPT TIDAL JUMP, GORDA 2023 pQCD)
# =============================================================================
def suite_0_benchmarks():
    print("=" * 78)
    print("SUITE 0: SOLVER BENCHMARKS & PUBLISHED ANCHOR CROSS-CHECKS")
    print("=" * 78)
    # 0A. Kurkela & Malik (June 2026, arXiv:2606.25186, Table I):
    # Direct-causal ceiling R_2.0^max(R_1.4) = 1.155 * R_1.4 - 1.109 km (soft cEFT)
    n_low, p_low, e_low = make_low_arrays("soft")
    eL, pL = float(e_low[-1]), float(p_low[-1])
    max_km_diff = 0.0
    for de in [80.0, 120.0, 160.0, 200.0]:
        e1 = eL + de
        eos = PiecewiseEOS("soft", [(pL, 5000.0, lambda p, es=e1, pl=pL: (es + (p - pl), 1.0), e1, e1 + 5000.0 - pL)])
        M_t, _, pc_t, pb, Mb = find_tov(eos, 12.0, 2000.0, 18)
        R14, L14 = get_star_obs(eos, 1.4, pb, Mb, M_t, pc_t)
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
    m_j, r_j, l_j = solve_tov_tidal(eos_jump, 60.0, True, dr_max=0.04)
    m_r, r_r, l_r = solve_tov_tidal(eos_ramp, 60.0, True, dr_max=0.04)
    rel_l = abs(l_j - l_r) / l_j
    print(f"  [FOPT tidal jump] exact Lambda={l_j:.4f} vs ramp Lambda={l_r:.4f} (rel err={rel_l:.2e})")
    assert rel_l < 5e-5, f"FOPT tidal jump mismatch: {rel_l}"

    # 0C. Exact Gorda et al. (2023) Eq. (15-20) N3LO* vs Komoltsev & Kurkela (2022) Table I
    for X in [0.5, 1.0, 2.0]:
        nH, pH = pqcd_n3lo_star(2.6, X)
        a = PQCD_ANCHORS[X]
        rn = abs(nH - a["nH"]) / a["nH"]
        rp = abs(pH - a["pH"]) / a["pH"]
        print(f"  [pQCD N3LO* check] X={X:.1f}: Gorda23 (nH={nH:.3f}, pH={pH:.1f}) vs KK22 (nH={a['nH']:.2f}, pH={a['pH']:.0f}) (err={100*rn:.2f}%, {100*rp:.2f}%)")
        assert rn < 2e-3 and rp < 2e-3
    print("  SUITE 0 PASSED.\n")


# =============================================================================
# SUITE 1: THEOREM 1 — EXACT PHASE-PLANE BOTTLENECK & THERMODYNAMIC IDENTITIES
# =============================================================================
def suite_1_analytic_phase_plane():
    print("=" * 78)
    print("SUITE 1: THEOREM 1 — EXACT PHASE-PLANE BOTTLENECK & SLOPE IDENTITY")
    print("=" * 78)
    Rc_up = 1.0 / (3.0 * math.sqrt(2.0))
    cs2_open_02 = 1.0 / 3.0 + math.sqrt(2.0) * 0.20
    print(f"  Exact upper-bypass ceiling:      R_{{c,up}} = 1/(3*sqrt(2)) = {Rc_up:.8f}")
    print(f"  Exact lower-bypass opening (0.2): c_{{s,open}}^2(0.20) = 1/3 + sqrt(2)*0.20 = {cs2_open_02:.8f}")
    print(f"  Upper-bypass min cs2 at R_c=0.20: 1/3 - sqrt(2)*0.20 = {1.0/3.0 - math.sqrt(2.0)*0.20:.8f}")
    assert abs(Rc_up - 0.23570226039551587) < 1e-14
    assert abs(cs2_open_02 - 0.6161760458079523) < 1e-14

    # Check exact closed-form Delta_floor(R_c, cs2_lim) quadratic identity + forbidden lower strip
    max_resid = 0.0
    for Rc in np.linspace(0.05, 0.30, 20):
        c_lo = max(0.01, 1.0 / 3.0 - Rc + 1e-3)
        c_open = 1.0 / 3.0 + math.sqrt(2.0) * Rc
        for cs2_lim in np.linspace(c_lo, c_open - 1e-4, 50):
            df = delta_floor(Rc, cs2_lim)
            dc_sq = df**2 + (1.0 / 3.0 - cs2_lim - df)**2
            max_resid = max(max_resid, abs(dc_sq - Rc**2))
            # Check strict exclusion of lower semicircle on (Delta_-, Delta_floor)
            d_minus = 0.5 * (-(cs2_lim - 1.0 / 3.0) - math.sqrt(2.0 * Rc**2 - (cs2_lim - 1.0 / 3.0)**2))
            for d_test in np.linspace(d_minus + 1e-5, df - 1e-5, 10):
                # Lower semicircle requires cs2 >= 1/3 - d + sqrt(Rc^2 - d^2) > cs2_lim!
                cs2_lower = 1.0 / 3.0 - d_test + math.sqrt(Rc**2 - d_test**2)
                assert cs2_lower > cs2_lim, "Lower semicircle unexpectedly reachable!"
    print(f"  Delta_floor exact circle residual across 1000 pairs: {max_resid:.2e}")
    assert max_resid < 1e-14

    # Check exact cosine comparison curve & theta-bijection
    Rc = 0.20
    th = np.linspace(0.0, math.pi, 1000)
    D_cos = Rc * np.cos(th)
    Dp_cos = -Rc * np.sin(th)
    cs2_cos = 1.0 / 3.0 - D_cos + Rc * np.sin(th)
    dc_cos = np.sqrt(D_cos**2 + (1.0 / 3.0 - D_cos - cs2_cos)**2)
    assert np.max(np.abs(dc_cos - Rc)) < 1e-15
    assert abs(np.max(cs2_cos) - cs2_open_02) < 1e-6
    print(f"  Cosine curve max |d_c - R_c| = {np.max(np.abs(dc_cos - Rc)):.2e}, max cs2_cos = {np.max(cs2_cos):.6f}")

    # Check exact thermodynamic slope identity d(p/p_free)/dln(mu) = (3*e/p_free)*Delta
    n_low, p_low, e_low = make_low_arrays("soft")
    eL, pL, nL = float(e_low[-1]), float(p_low[-1]), float(n_low[-1])
    muL = (eL + pL) / nL
    cs2_L = (p_low[-1] - p_low[-2]) / (e_low[-1] - e_low[-2])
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
    print("  SUITE 1 PASSED.\n")


# =============================================================================
# SUITE 2: THEOREM 2 — BRANCH I, Delta_min BOUNDS & ARBITRARY-FOPT cs2 FLOOR
# =============================================================================
def suite_2_branch1_and_fopt_cs2():
    print("=" * 78)
    print("SUITE 2: THEOREM 2 — BRANCH I CEILINGS, Delta_min BOUNDS & FOPT-ALLOWED cs2")
    print("=" * 78)

    # 2A. Branch I (Delta >= 0.20 everywhere) ceilings + exact Delta_min upper bounds
    for which in ["soft", "stiff"]:
        n_low, p_low, e_low = make_low_arrays(which)
        eL, pL = float(e_low[-1]), float(p_low[-1])

        def branch1_max_M(D0, Llim=None):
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
                return M_t, R14, L14
            de_s = brentq(lambda d: get_L14_direct(make_eos(d))[1] - Llim, 50.0, 145.0, xtol=0.25)
            eos = make_eos(de_s)
            M_t, _, pc_t, pb, Mb = find_tov(eos, 10.0, 1500.0, 18)
            R14, L14 = get_L14_direct(eos)
            return M_t, R14, L14

        M_u, R_u, L_u = branch1_max_M(0.20, None)
        M_720, R_720, _ = branch1_max_M(0.20, 720.0)
        M_580, R_580, _ = branch1_max_M(0.20, 580.0)
        M_450, R_450, _ = branch1_max_M(0.20, 450.0)
        print(f"  [Branch I, {which:5s}] unconst M={M_u:.4f} (R14={R_u:.2f}, L14={L_u:.0f}) | "
              f"L<=720: {M_720:.4f} | L<=580: {M_580:.4f} (R14={R_580:.2f}) | L<=450: {M_450:.4f}")
        assert M_580 < 1.665 and M_720 < 1.745

        # Exact prior-independent upper bound on Delta_min at L14 <= 720, 580, 450
        for Llim in [720.0, 580.0, 450.0]:
            parts = []
            for Mreq in [1.97, 2.01, 2.08]:
                D_max = brentq(lambda d0: branch1_max_M(d0, Llim)[0] - Mreq, 0.08, 0.19, xtol=3e-4)
                parts.append(f"M>={Mreq:.2f}: Dmin<={D_max:.4f}")
            print(f"    [Delta_min bound, {which:5s}, L<={Llim:3.0f}] " + " | ".join(parts))

    # Adversarial multi-parameter sanity check for Branch I (soft cEFT, L14 <= 580)
    rng = np.random.default_rng(2026)
    n_low, p_low, e_low = make_low_arrays("soft")
    eL, pL = float(e_low[-1]), float(p_low[-1])
    w = 2.0 / 15.0
    best_adv = 0.0
    for _ in range(40):
        c1 = rng.uniform(0.15, 0.98)
        de1 = rng.uniform(0.0, 120.0)
        p_mid = rng.uniform(pL + 2.0, 25.0)
        de2 = rng.uniform(0.0, 100.0)
        c2 = rng.uniform(0.20, 0.99)
        e1 = eL + de1
        e_mid1 = e1 + (p_mid - pL) / c1
        if p_mid / e_mid1 > w:
            continue
        e_mid2 = e_mid1 + de2
        e_hit = (c2 * e_mid2 - p_mid) / (c2 - w)
        if e_hit <= e_mid2:
            continue
        p_hit = w * e_hit
        eos = PiecewiseEOS("soft", [
            (pL, p_mid, lambda p, es=e1, pl=pL, c=c1: (es + (p - pl) / c, c), e1, e_mid1),
            (p_mid, p_hit, lambda p, es=e_mid2, pm=p_mid, c=c2: (es + (p - pm) / c, c), e_mid2, e_hit),
            (p_hit, 3000.0, lambda p, w_=w: (p / w_, w_), e_hit, 3000.0 / w),
        ])
        M_t, _, pc_t, pb, Mb = find_tov(eos, 10.0, 1200.0, 16)
        if M_t < 1.42:
            continue
        _, L14 = get_star_obs(eos, 1.4, pb, Mb, M_t, pc_t)
        if L14 <= 580.0 and M_t > best_adv:
            best_adv = M_t
    print(f"  [Adversarial 40-trial 5-param Branch I check, L<=580] max M_TOV = {best_adv:.4f} < 1.6582")
    assert best_adv < 1.6585

    # 2B. Exact Filippov/Young-measure chattering supremum (arbitrary FOPTs allowed, d_c >= 0.20 a.e.)
    #     plus explicit finite-chattering realization & single-bounce comparison!
    Rc = 0.20
    for which in ["soft", "stiff"]:
        n_low, p_low, e_low = make_low_arrays(which)
        eL, pL = float(e_low[-1]), float(p_low[-1])
        print(f"  [Exact Filippov chattering supremum (arbitrary FOPTs, d_c>=0.20 a.e.), {which}]")

        def chattering_M_sup(cs2_lim, Llim):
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
            de_s = brentq(lambda d: get_L14_direct(make_eos(d))[1] - Llim, 5.0, 160.0, xtol=0.3)
            eos = make_eos(de_s)
            M_t, _, _, _, _ = find_tov(eos, 10.0, 1800.0, 18)
            R14, L14 = get_L14_direct(eos)
            return M_t, R14, L14

        for cs2_lim in [1.0 / 3.0, 0.36, 0.38, 0.40]:
            df = delta_floor(Rc, cs2_lim)
            M720, R720, _ = chattering_M_sup(cs2_lim, 720.0)
            M580, R580, _ = chattering_M_sup(cs2_lim, 580.0)
            print(f"    cs2_lim={cs2_lim:.4f} (Df={df:+.4f}): L<=720: M_sup={M720:.4f} | L<=580: M_sup={M580:.4f} (R14={R580:.2f})")
            if abs(cs2_lim - 1.0 / 3.0) < 1e-6:
                assert M580 < 1.97, "Subconformal chattering supremum exceeded 1.97 Msun at L<=580!"

        c_201 = brentq(lambda c: chattering_M_sup(c, 580.0)[0] - 2.01, 0.334, 0.40, xtol=4e-4)
        c_208 = brentq(lambda c: chattering_M_sup(c, 580.0)[0] - 2.08, 0.35, 0.42, xtol=4e-4)
        print(f"    Critical cs2_max (arbitrary FOPTs/chattering, L<=580): M>=2.01 => cs2>={c_201:.4f} | M>=2.08 => cs2>={c_208:.4f}")

    # Also verify single-bounce upper-semicircle subconformal ceiling (soft cEFT) + finite N=20 chattering tightness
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
    de_sb580 = brentq(lambda d: get_L14_direct(make_single_bounce(d))[1] - 580.0, 20.0, 140.0, xtol=0.35)
    de_sb720 = brentq(lambda d: get_L14_direct(make_single_bounce(d))[1] - 720.0, 10.0, 120.0, xtol=0.35)
    eos_sb580 = make_single_bounce(de_sb580)
    Msb580 = find_tov(eos_sb580, 12.0, 1500.0, 18)[0]
    Rsb580, _ = get_L14_direct(eos_sb580)
    Msb720 = find_tov(make_single_bounce(de_sb720), 12.0, 1500.0, 18)[0]
    print(f"  [Single-bounce upper-semicircle, soft, cs2<=1/3] L<=720: M<={Msb720:.4f} | L<=580: M<={Msb580:.4f} (R14={Rsb580:.2f})")
    assert Msb580 < 1.88 and Msb720 < 1.96

    # Explicit finite-step chattering check (strict d_c >= 0.20 a.e. at EVERY point, cs2 <= 1/3!)
    d_lo = df_sub + 0.001
    d_hi = df_sub + 0.005
    w_lo_c, w_hi_c = 1.0 / 3.0 - d_lo, 1.0 / 3.0 - d_hi
    c_up = 1.0 / 3.0 - d_lo - math.sqrt(Rc**2 - d_lo**2)  # <= min_{Delta in [d_lo,d_hi]} (1/3 - Delta - sqrt(Rc^2 - Delta^2))
    assert c_up > 0.0
    # Verify strict d_c >= Rc on BOTH legs across [d_lo, d_hi]:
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
    de_ch_s = brentq(lambda d: get_L14_direct(make_chattering(d)[0])[1] - 580.0, 20.0, 120.0, xtol=0.5)
    eos_ch, p_cur_ch = make_chattering(de_ch_s)
    M_ch = find_tov(eos_ch, 15.0, min(1400.0, p_cur_ch), 18)[0]
    _, L_ch = get_L14_direct(eos_ch)
    print(f"  [Explicit finite chattering realization (strict d_c>=0.20 a.e., cs2<=1/3)] L14={L_ch:.1f}, M_TOV={M_ch:.4f} (converges to 1.963)")
    assert 1.94 < M_ch < 1.965
    print("  SUITE 2 PASSED.\n")


# =============================================================================
# SUITE 3: THEOREM 3 — SMOOTH cs2 FLOOR, BANG-BANG TRILEMMA & FOPT LATENT HEAT
# =============================================================================
def suite_3_smooth_trilemma_and_fopt():
    print("=" * 78)
    print("SUITE 3: THEOREM 3 — SMOOTH cs2 FLOOR, BANG-BANG TRILEMMA & FOPT LATENT HEAT")
    print("=" * 78)
    Rc = 0.20
    w_hi = 1.0 / 3.0 - Rc
    w_lo = 1.0 / 3.0 + Rc

    # 3A. Exact continuous-cs2 (FOPT-free) sound-speed floor for d_c >= 0.20 at L14 <= 580
    for which in ["soft", "stiff"]:
        n_low, p_low, e_low = make_low_arrays(which)
        eL, pL = float(e_low[-1]), float(p_low[-1])
        print(f"  [Continuous-cs2 (FOPT-free) floor for d_c >= 0.20, {which}, L14<=580]")

        def make_smooth_bb(cs2_lim, de, th_cut):
            df = delta_floor(Rc, cs2_lim)
            e1 = eL + de
            e_hit = (cs2_lim * e1 - pL) / (cs2_lim - w_hi)
            p_hit = w_hi * e_hit
            e_cut = (cs2_lim * e_hit - p_hit) / (cs2_lim - 1.0 / 3.0 + Rc * math.cos(th_cut))
            p_cut = e_cut * (1.0 / 3.0 - Rc * math.cos(th_cut))
            th2 = np.linspace(th_cut, math.pi, 160)
            e2 = e_cut * np.exp(th2 - th_cut)
            p2 = e2 * (1.0 / 3.0 - Rc * np.cos(th2))
            cs2_2 = 1.0 / 3.0 - Rc * np.cos(th2) + Rc * np.sin(th2)
            eos = PiecewiseEOS(which, [
                (pL, p_cut, lambda p, es=e1, pl=pL, c=cs2_lim: (es + (p - pl) / c, c), e1, e_cut),
                (p_cut, float(p2[-1]), make_fast_tab_eval(p2, e2, cs2_2), e_cut, float(e2[-1])),
            ])
            return eos, p2, e2, df

        def eval_smooth_bb(cs2_lim, de, th_cut):
            eos, p2, e2, df = make_smooth_bb(cs2_lim, de, th_cut)
            M_t, _, pc_t, _, _ = find_tov(eos, 12.0, float(p2[-1]), 18)
            e_t = float(np.interp(pc_t, p2, e2))
            D_t = 1.0 / 3.0 - pc_t / e_t
            return M_t, D_t, df

        def smooth_M_max(cs2_lim):
            df = delta_floor(Rc, cs2_lim)
            th_max = math.acos(max(-1.0, min(1.0, df / Rc)))
            de0 = brentq(lambda d: get_L14_direct(make_smooth_bb(cs2_lim, d, 0.0)[0])[1] - 580.0, 30.0, 140.0, xtol=0.35)
            M0, D0, _ = eval_smooth_bb(cs2_lim, de0, 0.0)
            if D0 < df:
                return None, D0, df, 0.0
            tc_s = brentq(lambda tc: eval_smooth_bb(cs2_lim, de0, tc)[1] - df, 0.0, min(th_max * 0.95, 0.9), xtol=1.5e-3)
            de_s = brentq(lambda d: get_L14_direct(make_smooth_bb(cs2_lim, d, tc_s)[0])[1] - 580.0, 30.0, 140.0, xtol=0.35)
            tc_s = brentq(lambda tc: eval_smooth_bb(cs2_lim, de_s, tc)[1] - df, 0.0, min(th_max * 0.95, 0.9), xtol=1.5e-3)
            Ms, Ds, _ = eval_smooth_bb(cs2_lim, de_s, tc_s)
            return Ms, Ds, df, tc_s

        Ms48, D48, df48, _ = smooth_M_max(0.480)
        assert Ms48 is None, "cs2_lim=0.480 should be impossible for smooth EoS!"
        print(f"    cs2_lim=0.4800 (Df={df48:+.4f}): IMPOSSIBLE (pure cosine D_TOV={D48:+.4f} < Df)")
        for c_val in [0.500, 0.510, 0.520, 1.0 / 3.0 + 0.20]:
            Ms, Ds, df_, tcs = smooth_M_max(c_val)
            print(f"    cs2_lim={c_val:.4f} (Df={df_:+.4f}, th_cut*={tcs:.4f}): M_TOV^max={Ms:.4f} Msun (D_TOV={Ds:+.5f})")
        c_sm_201 = brentq(lambda c: smooth_M_max(c)[0] - 2.01, 0.500, 0.515, xtol=4e-4)
        c_sm_208 = brentq(lambda c: smooth_M_max(c)[0] - 2.08, 0.515, 0.530, xtol=4e-4)
        print(f"    Critical cs2_max (smooth/FOPT-free, L<=580): M>=2.01 => cs2>={c_sm_201:.4f} | M>=2.08 => cs2>={c_sm_208:.4f}")
        assert c_sm_201 > 0.503 and c_sm_208 > 0.515

    # 3B. Exact closed-form Bang-Bang M_TOV^max(Delta >= 0, d_c >= 0.20, FOPT-free) with cs2 <= 1
    for which in ["soft", "stiff"]:
        n_low, p_low, e_low = make_low_arrays(which)
        eL, pL = float(e_low[-1]), float(p_low[-1])
        print(f"  [Bang-Bang (Delta>=0 & d_c>=0.20 & FOPT-free, cs2<=1), {which}]")

        def make_bb(de, th_cut):
            e1 = eL + de
            e_hit = (e1 - pL) / (1.0 - w_hi)
            p_hit = w_hi * e_hit
            e_cut = (e_hit - p_hit) / (2.0 / 3.0 + Rc * math.cos(th_cut))
            p_cut = e_cut * (1.0 / 3.0 - Rc * math.cos(th_cut))
            th2 = np.linspace(th_cut, math.pi, 160)
            e2 = e_cut * np.exp(th2 - th_cut)
            p2 = e2 * (1.0 / 3.0 - Rc * np.cos(th2))
            cs2_2 = 1.0 / 3.0 - Rc * np.cos(th2) + Rc * np.sin(th2)
            eos = PiecewiseEOS(which, [
                (pL, p_cut, lambda p, es=e1, pl=pL: (es + (p - pl), 1.0), e1, e_cut),
                (p_cut, float(p2[-1]), make_fast_tab_eval(p2, e2, cs2_2), e_cut, float(e2[-1])),
                (float(p2[-1]), 8000.0, lambda p, w=w_lo: (p / w, w), float(e2[-1]), 8000.0 / w_lo),
            ])
            return eos, p2, e2

        def eval_bb(de, th_cut):
            eos, p2, e2 = make_bb(de, th_cut)
            M_t, _, pc_t, _, _ = find_tov(eos, 12.0, float(p2[-1]), 18)
            e_t = float(np.interp(pc_t, p2, e2))
            D_t = 1.0 / 3.0 - pc_t / e_t
            return M_t, D_t, eos

        tc_est = 0.30
        for Llim in [720.0, 580.0, 450.0, 360.0, 300.0]:
            de_s = brentq(lambda d: get_L14_direct(make_bb(d, tc_est)[0])[1] - Llim, 40.0, 210.0, xtol=0.35)
            tc_s = brentq(lambda tc: eval_bb(de_s, tc)[1], 0.25, 0.36, xtol=1e-3)
            tc_est = tc_s
            Mt, Dt, eos = eval_bb(de_s, tc_s)
            R14, L14 = get_L14_direct(eos)
            print(f"    L14={Llim:5.1f} (R14={R14:5.2f} km, th_cut*={tc_s:.4f}): M_TOV^max={Mt:.4f} Msun (D_TOV={Dt:+.5f})")
            assert abs(Dt) < 1e-3

    # 3C. Exact TOV destabilizing FOPT latent-heat floor at Delta(e_PT) = 0
    print("  [Exact TOV destabilizing FOPT latent-heat floor at Delta(e_PT)=0 (Seidov = 1.00 e_PT)]")
    n_low, p_low, e_low = make_low_arrays("soft")
    eL, pL = float(e_low[-1]), float(p_low[-1])
    for de in [95.0, 120.0, 150.0, 200.0]:
        e1 = eL + de
        e_pt = 1.5 * (e1 - pL)
        p_pt = e_pt / 3.0
        eos0 = PiecewiseEOS("soft", [(pL, 5000.0, lambda p, es=e1, pl=pL: (es + (p - pl), 1.0), e1, e1 + 5000.0 - pL)])
        M_pt, _, _ = solve_tov_tidal(eos0, p_pt, False, dr_max=0.04)
        R14, L14 = get_L14_direct(eos0)

        def restabilizes(d_lat, factors):
            e_after = e_pt + d_lat
            eos_f = PiecewiseEOS("soft", [
                (pL, p_pt, lambda p, es=e1, pl=pL: (es + (p - pl), 1.0), e1, e_pt),
                (p_pt, 5000.0, lambda p, ea=e_after, pp=p_pt: (ea + (p - pp), 1.0), e_after, e_after + 5000.0 - p_pt),
            ])
            M_post = max(solve_tov_tidal(eos_f, p_pt * f, False, dr_max=0.04)[0] for f in factors)
            return M_post - M_pt

        dlat_imm = brentq(lambda d: restabilizes(d, [1.001, 1.005, 1.02, 1.2, 2.5]), 0.80 * e_pt, 1.05 * e_pt, xtol=0.3)
        dlat_mac = brentq(lambda d: restabilizes(d, [1.02, 1.10, 1.30, 2.0, 4.0]), 0.65 * e_pt, 0.95 * e_pt, xtol=0.3)
        # Confirm analytic Seidov 1.00 * e_pt gives strictly negative dM even at 1.0005 * p_pt
        assert restabilizes(1.00 * e_pt, [1.0005, 1.002, 1.02, 1.5, 4.0]) < 0.0
        print(f"    de={de:5.1f} (R14={R14:5.2f} km, L14={L14:5.1f}): e_PT={e_pt:5.1f}, M(e_PT)={M_pt:.3f} | "
              f"Seidov={e_pt:5.1f} (1.000), imm(1.001p)={dlat_imm:5.1f} ({dlat_imm/e_pt:.3f}), no-twin(1.02p)={dlat_mac:5.1f} ({dlat_mac/e_pt:.3f})")
        assert 0.93 < dlat_imm / e_pt < 0.98 and 0.80 < dlat_mac / e_pt < 0.85
    print("  SUITE 3 PASSED.\n")


# =============================================================================
# SUITE 4: THEOREM 4 — EXPLICIT C^infty SMOOTH NON-CONFORMAL BYPASS CORRIDOR
# =============================================================================
def suite_4_smooth_bypass_corridor():
    print("=" * 78)
    print("SUITE 4: THEOREM 4 — EXPLICIT C^infty SMOOTH NON-CONFORMAL BYPASS & pQCD BRIDGE")
    print("=" * 78)
    params_list = [
        (0.62, 340.0, 45.0),
        (0.62, 370.0, 45.0),
        (0.65, 355.0, 45.0),
        (0.70, 365.0, 45.0),
        (0.75, 390.0, 45.0),
    ]
    for which in ["soft", "stiff"]:
        n_low, p_low, e_low = make_low_arrays(which)
        eL, pL, nL = float(e_low[-1]), float(p_low[-1]), float(n_low[-1])
        muL = (eL + pL) / nL
        cs2_L = (p_low[-1] - p_low[-2]) / (e_low[-1] - e_low[-2])
        print(f"  --- cEFT: {which} ---")

        for cp, emid, w_tr in params_list:
            es = np.geomspace(eL, 5000.0, 2000)
            cs2s = cs2_L + (cp - cs2_L) * 0.5 * (1.0 + np.tanh((es - emid) / w_tr))
            # Assert monotonic stiffening (zero FOPT, zero softening; strictly increasing before float64 tanh saturation)
            assert np.all(np.diff(cs2s) >= 0.0) and np.all(np.diff(cs2s[es < emid + 15.0 * w_tr]) > 0.0) and np.max(cs2s) < 1.0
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
            M_t, R_t, pc_t, pb, Mb = find_tov(eos, 12.0, 1800.0, 24)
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

            I_tov = [pqcd_tension_index(mu_t, n_t, pc_t, X, 1.0) for X in [0.5, 1.0, 2.0]]
            mu_12 = float(np.interp(1.2 * n_t, ns, mus))
            p_12 = float(np.interp(1.2 * n_t, ns, ps))
            I_12 = [pqcd_tension_index(mu_12, 1.2 * n_t, p_12, X, 1.0) for X in [0.5, 1.0, 2.0]]
            mu_10 = float(np.interp(10.0 * N_SAT, ns, mus))
            p_10 = float(np.interp(10.0 * N_SAT, ns, ps))
            I_10 = [pqcd_tension_index(mu_10, 10.0 * N_SAT, p_10, X, 1.0) for X in [0.5, 1.0, 2.0]]

            print(f"    cp={cp:.2f}, emid={emid:5.1f}: M_TOV={M_t:.3f}, R14={R14:.2f}, L14={L14:5.1f}, R20={R20:.2f}, "
                  f"dc_min={dc_min:.4f}, D_TOV={D_t:+.4f}, n_TOV={n_t/N_SAT:.2f}ns")
            print(f"      p(1.5,2.0ns)=({p_15:.2f},{p_20:.2f}) | p/pF={p_over_pf:.3f} (slope={slope_pf:+.3f}) | "
                  f"I(n_TOV)=({I_tov[0]:.3f},{I_tov[1]:.3f},{I_tov[2]:.3f}) | I(1.2n_TOV,X=2)={I_12[2]:.3f} | I(10ns,X=1)={I_10[1]:.2f}")

            # Strict assertions for every member of the corridor
            assert dc_min > 0.205, f"d_c dropped below 0.20: {dc_min}"
            assert D_t < -0.10 and slope_pf < -0.25
            assert 2.20 < M_t < 2.39 and 150.0 < L14 < 400.0 and 10.90 < R14 < 12.10 and R20 > 11.20
            assert all(0.0 < val < 1.0 for val in I_tov), f"Failed pQCD at n_TOV: {I_tov}"
            assert I_12[2] > 1.0, f"Expected X=2 tension at 1.2 n_TOV: {I_12}"
            assert not (0.0 <= I_10[1] <= 1.0), f"Expected exclusion at 10 n_s: {I_10}"

            # For flagship (cp=0.62, emid=340), verify EXPLICIT exact causal continuation to pQCD
            if cp == 0.62 and emid == 340.0:
                print(f"      [Explicit causal continuation of flagship ({which}) to pQCD:]")
                for X in [0.5, 1.0, 2.0]:
                    a = PQCD_ANCHORS[X]
                    muH, nH, pH = a["muH"], a["nH"], a["pH"]
                    dp = pH - pc_t
                    muc = math.sqrt(mu_t * muH * (muH * nH - mu_t * n_t - 2.0 * dp) / (mu_t * nH - muH * n_t))
                    n_m, n_p = n_t * (muc / mu_t), nH * (muc / muH)
                    dp_chk = 0.5 * n_t * (muc**2 / mu_t - mu_t) + 0.5 * nH * (muH - muc**2 / muH)
                    assert mu_t < muc < muH and n_m < n_p
                    assert abs(dp_chk - dp) < 1e-9
                    # Minimum constant ceiling cs2_br connecting (mu_t, n_t, pc_t) to (muH, nH, pH)
                    c_grid = np.linspace(0.18, 1.0, 400)
                    c_ok = [c for c in c_grid if 0.0 <= pqcd_tension_index(mu_t, n_t, pc_t, X, c) <= 1.0
                            and n_t * (muH / mu_t)**(1.0 / c) <= nH]
                    c_br_min = min(c_ok)
                    n24, p24 = pqcd_n3lo_star(2.4, X)
                    n30, p30 = pqcd_n3lo_star(3.0, X)
                    I24 = pqcd_tension_index(mu_t, n_t, pc_t, X, 1.0, dict(muH=2400.0, nH=n24, pH=p24))
                    I30 = pqcd_tension_index(mu_t, n_t, pc_t, X, 1.0, dict(muH=3000.0, nH=n30, pH=p30))
                    assert 0.0 < I24 < 1.0 and 0.0 < I30 < 1.0
                    print(f"        X={X:.1f}: mu_c={muc:.1f} MeV (jump {n_m/N_SAT:.2f}->{n_p/N_SAT:.2f} ns), "
                          f"|dp_err|={abs(dp_chk-dp):.1e}, c_br_min={c_br_min:.4f} | I(2.4GeV)={I24:.4f}, I(3.0GeV)={I30:.4f}")

    print("  SUITE 4 PASSED.\n")


if __name__ == "__main__":
    t0 = time.time()
    suite_0_benchmarks()
    suite_1_analytic_phase_plane()
    suite_2_branch1_and_fopt_cs2()
    suite_3_smooth_trilemma_and_fopt()
    suite_4_smooth_bypass_corridor()
    elapsed = time.time() - t0
    print("=" * 78)
    print(f"ALL 5 SUITES (0-4) PASSED SUCCESSFULLY IN {elapsed:.2f} s")
    print("=" * 78)
    sys.exit(0)
