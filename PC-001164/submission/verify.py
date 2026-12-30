#!/usr/bin/env python3
"""
Verification script for PC-001164 (Revision Round 2 — Red-Teamed):
"Does proximity to criticality increase the dynamic range of awake visual cortex?"

Reproduces every analytical identity, model-illustration parameter sweep (spanning
m in {0.72, 0.85, 0.90, 0.92, 0.95, 0.98, 0.995, 1.00}, including the ~72% recurrent
fraction benchmark for awake mouse V1 layer 4 cited in Wilting & Priesemann 2019 /
Reinhold et al. 2015), discrete-synchronous artifact audit (reproducing all Round-1
counterexamples), continuous-time asynchronous Theorem 4 analysis INCLUDING the exact
small-T asymptotic theorem, Round-2 non-monotonicity / double-crossing counterexamples
for m*(h0, T) (n=2 and n=5) and the n=2 crossing-annihilation threshold h0_crit ~ 0.0320,
Theorem 5 subsampled common-input annihilation filter (m_true=0.72, lambda_c=0.985),
Theorem 6 exact 2x2 positivity-negativity dichotomy for pure refractory KC (incl.
negative-a cases and all three Round-2 n=5 negative-excursion points), universal
parameter-free post-refractory ceiling (1 + t/tau_a)*exp(-t/(2*tau_R)) for k=1 alongside
the exact Erlang-k Laplace transform, low-n spectral-abscissa check, and high-n/supercritical
Erlang k>=2 breakdown & Hopf-instability counterexamples, comparison against 3x3
slow-resource MILRO, pure-network Delta(T) high-n supercritical non-monotonicity
counterexample (n=20, m=1.2, h0=1e-4) alongside restricted low-n subcritical/near-
critical monotonicity, and direct finite-N asynchronous stochastic network
simulations (N = 20,000, K = 10, n = 5).

Dependencies: Python 3 standard library, numpy, scipy only (no network access).
Deterministic RNG seed (2026) throughout; runtime < 4 min.
"""

import math
import time
import numpy as np
from scipy import sparse
from scipy.integrate import quad, solve_ivp
from scipy.linalg import expm
from scipy.optimize import brentq, curve_fit, minimize_scalar
from scipy.signal import lfilter


# ============================================================================
# Canonical inverse transfer functions g(F) for h(F; m) = g(F) - m * F
# ============================================================================

def g_kc(F, n):
    return np.log((1.0 - (n - 1.0) * F) / (1.0 - n * F))


def gp_kc(F, n):
    return 1.0 / ((1.0 - (n - 1.0) * F) * (1.0 - n * F))


def h_kc(F, m, n):
    return g_kc(F, n) - m * F


def h_kc_finiteK(F, m, n, K):
    return g_kc(F, n) + K * np.log(1.0 - (m / K) * F)


def F0_kc(m, h0, n):
    """Stable steady-state baseline rate F0(m, h0) in [0, 1/n)."""
    hi = 1.0 / n - 1e-13
    if m <= 1.0:
        lo = 0.0
    else:
        if n == 1:
            lo = 1.0 - 1.0 / m
        else:
            a = n * (n - 1.0)
            b = -(2.0 * n - 1.0)
            c = 1.0 - 1.0 / m
            lo = (-b - math.sqrt(max(0.0, b * b - 4.0 * a * c))) / (2.0 * a)
    if h0 == 0.0:
        if m <= 1.0 + 1e-11:
            return 0.0
        if float(h_kc(lo, m, n)) >= 0.0:
            return lo
        return brentq(lambda F: float(h_kc(F, m, n)), lo, hi, xtol=1e-14)
    return brentq(lambda F: float(h_kc(F, m, n)) - h0, lo, hi, xtol=1e-14)


def delta_kc_steady(m, h0, n, x1=0.1, x2=0.9):
    F0 = F0_kc(m, h0, n)
    Fmax = 1.0 / n
    F1 = F0 + x1 * (Fmax - F0)
    F2 = F0 + x2 * (Fmax - F0)
    I1 = float(h_kc(F1, m, n)) - h0
    I2 = float(h_kc(F2, m, n)) - h0
    return 10.0 * math.log10(I2 / I1), F0, I1, I2


def dDelta_dm_kc_h0(m, h0, n, x1=0.1, x2=0.9):
    """Analytic partial_m Delta(m; h0) at fixed h0 > 0."""
    F0 = F0_kc(m, h0, n)
    Fmax = 1.0 / n
    F1 = F0 + x1 * (Fmax - F0)
    F2 = F0 + x2 * (Fmax - F0)
    I1 = float(h_kc(F1, m, n)) - h0
    I2 = float(h_kc(F2, m, n)) - h0
    dF0 = F0 / (gp_kc(F0, n) - m)
    dI1 = (gp_kc(F1, n) - m) * (1.0 - x1) * dF0 - F1
    dI2 = (gp_kc(F2, n) - m) * (1.0 - x2) * dF0 - F2
    return (10.0 / math.log(10.0)) * (dI2 / I2 - dI1 / I1)


def delta_kc_fixed_F0(m, F0, n, x1=0.1, x2=0.9):
    Fmax = 1.0 / n
    F1 = F0 + x1 * (Fmax - F0)
    F2 = F0 + x2 * (Fmax - F0)
    g1_bar = (float(g_kc(F1, n)) - float(g_kc(F0, n))) / (F1 - F0)
    g2_bar = (float(g_kc(F2, n)) - float(g_kc(F0, n))) / (F2 - F0)
    R = (x2 / x1) * (g2_bar - m) / (g1_bar - m)
    return 10.0 * math.log10(R), R


# ============================================================================
# Discrete-time synchronous KC (retained solely to audit the period-n artifact)
# ============================================================================

def mean_rate_window_kc_sync(I, m, h0, T_steps, n, T_stim=None, F0_cached=None):
    """Mean-field fixed-window average rate for synchronous discrete-time KC."""
    if T_stim is None:
        T_stim = T_steps
    F0 = F0_kc(m, h0, n) if F0_cached is None else F0_cached
    nm1 = n - 1
    if nm1 == 1:
        Fc = F0
        s = 0.0
        for t in range(T_steps):
            p0 = max(0.0, 1.0 - Fc)
            h_t = h0 + (I if t < T_stim else 0.0)
            ex = 1.0 if (h_t + m * Fc) > 50.0 else (1.0 - math.exp(-(h_t + m * Fc)))
            Fn = p0 * ex
            s += Fn
            Fc = Fn
        return s / T_steps
    hist = [F0] * nm1
    head = 0
    sh = F0 * nm1
    s = 0.0
    for t in range(T_steps):
        p0 = max(0.0, 1.0 - sh)
        Fc = hist[head]
        h_t = h0 + (I if t < T_stim else 0.0)
        ex = 1.0 if (h_t + m * Fc) > 50.0 else (1.0 - math.exp(-(h_t + m * Fc)))
        Fn = p0 * ex
        s += Fn
        head = (head - 1) % nm1
        sh += Fn - hist[head]
        hist[head] = Fn
    return s / T_steps


def delta_window_kc_sync(m, h0, T_steps, n, T_stim=None):
    F0 = F0_kc(m, h0, n)
    Fmax = mean_rate_window_kc_sync(1e6, m, h0, T_steps, n, T_stim, F0)
    F1 = F0 + 0.1 * (Fmax - F0)
    F2 = F0 + 0.9 * (Fmax - F0)
    z1 = brentq(lambda z: mean_rate_window_kc_sync(math.exp(z), m, h0, T_steps, n, T_stim, F0) - F1, -40.0, 15.0)
    z2 = brentq(lambda z: mean_rate_window_kc_sync(math.exp(z), m, h0, T_steps, n, T_stim, F0) - F2, -40.0, 15.0)
    return 10.0 * (z2 - z1) / math.log(10.0), Fmax


def find_mstar_window_kc_sync(h0, T_steps, n, T_stim=None, m_lo=0.92, m_hi=1.08):
    ms = np.linspace(m_lo, m_hi, 17)
    ds = [delta_window_kc_sync(float(m), h0, T_steps, n, T_stim)[0] for m in ms]
    i = int(np.argmax(ds))
    a = float(ms[max(0, i - 1)])
    b = float(ms[min(len(ms) - 1, i + 1)])
    res = minimize_scalar(
        lambda m: -delta_window_kc_sync(float(m), h0, T_steps, n, T_stim)[0],
        bounds=(a, b),
        method="bounded",
        options={"xatol": 1e-7},
    )
    return float(res.x), float(-res.fun)


# ============================================================================
# Continuous-time asynchronous KC & MILRO (identical steady-state manifold!)
# ============================================================================

def _rk45_n2_seg(a0, int0, m, base_x, t_len, rtol, atol):
    """Exact Dormand-Prince RK45 for 2-state CT KC (identical Butcher tableau to scipy RK45)."""
    if t_len <= 0.0:
        return a0, int0
    a21 = 0.2
    a31, a32 = 3.0 / 40.0, 9.0 / 40.0
    a41, a42, a43 = 44.0 / 45.0, -56.0 / 15.0, 32.0 / 9.0
    a51, a52, a53, a54 = 19372.0 / 6561.0, -25360.0 / 2187.0, 64448.0 / 6561.0, -212.0 / 729.0
    a61, a62, a63, a64, a65 = 9017.0 / 3168.0, -355.0 / 33.0, 46732.0 / 5247.0, 49.0 / 176.0, -5103.0 / 18656.0
    b1, b3, b4, b5, b6 = 35.0 / 384.0, 500.0 / 1113.0, 125.0 / 192.0, -2187.0 / 6784.0, 11.0 / 84.0
    e1, e3, e4, e5, e6, e7 = 71.0 / 57600.0, -71.0 / 16695.0, 71.0 / 1920.0, -17253.0 / 339200.0, 22.0 / 525.0, -1.0 / 40.0
    exp_fn = math.exp
    sqrt_fn = math.sqrt
    y0, y1 = a0, int0
    x = base_x + m * y0
    p = 1.0 if x > 50.0 else (1.0 - exp_fn(-x))
    f1_0, f1_1 = (1.0 - y0) * p - y0, y0
    t = 0.0
    h = t_len if t_len < 0.1 else 0.1
    while t < t_len:
        if t + h > t_len:
            h = t_len - t
        u0 = y0 + h * a21 * f1_0
        x = base_x + m * u0
        p = 1.0 if x > 50.0 else (1.0 - exp_fn(-x))
        f2_0, f2_1 = (1.0 - u0) * p - u0, u0

        u0 = y0 + h * (a31 * f1_0 + a32 * f2_0)
        x = base_x + m * u0
        p = 1.0 if x > 50.0 else (1.0 - exp_fn(-x))
        f3_0, f3_1 = (1.0 - u0) * p - u0, u0

        u0 = y0 + h * (a41 * f1_0 + a42 * f2_0 + a43 * f3_0)
        x = base_x + m * u0
        p = 1.0 if x > 50.0 else (1.0 - exp_fn(-x))
        f4_0, f4_1 = (1.0 - u0) * p - u0, u0

        u0 = y0 + h * (a51 * f1_0 + a52 * f2_0 + a53 * f3_0 + a54 * f4_0)
        x = base_x + m * u0
        p = 1.0 if x > 50.0 else (1.0 - exp_fn(-x))
        f5_0, f5_1 = (1.0 - u0) * p - u0, u0

        u0 = y0 + h * (a61 * f1_0 + a62 * f2_0 + a63 * f3_0 + a64 * f4_0 + a65 * f5_0)
        x = base_x + m * u0
        p = 1.0 if x > 50.0 else (1.0 - exp_fn(-x))
        f6_0, f6_1 = (1.0 - u0) * p - u0, u0

        yn0 = y0 + h * (b1 * f1_0 + b3 * f3_0 + b4 * f4_0 + b5 * f5_0 + b6 * f6_0)
        yn1 = y1 + h * (b1 * f1_1 + b3 * f3_1 + b4 * f4_1 + b5 * f5_1 + b6 * f6_1)

        x = base_x + m * yn0
        p = 1.0 if x > 50.0 else (1.0 - exp_fn(-x))
        f7_0, f7_1 = (1.0 - yn0) * p - yn0, yn0

        er0 = h * (e1 * f1_0 + e3 * f3_0 + e4 * f4_0 + e5 * f5_0 + e6 * f6_0 + e7 * f7_0)
        er1 = h * (e1 * f1_1 + e3 * f3_1 + e4 * f4_1 + e5 * f5_1 + e6 * f6_1 + e7 * f7_1)
        sc0 = atol + rtol * (abs(y0) if abs(y0) > abs(yn0) else abs(yn0))
        sc1 = atol + rtol * (abs(y1) if abs(y1) > abs(yn1) else abs(yn1))
        err = sqrt_fn(0.5 * ((er0 / sc0) ** 2 + (er1 / sc1) ** 2))
        if err <= 1.0:
            t += h
            y0, y1 = yn0, yn1
            f1_0, f1_1 = f7_0, f7_1
            h *= 10.0 if err == 0.0 else min(10.0, max(0.2, 0.9 * (err ** -0.2)))
        else:
            h *= max(0.2, 0.9 * (err ** -0.2))
    return y0, y1


def _rk45_k1_seg(a0, r0, int0, m, base_x, rate_R, t_len, rtol, atol):
    """Exact Dormand-Prince RK45 for 3-state (n>=3, erlang_k=1) CT KC."""
    if t_len <= 0.0:
        return a0, r0, int0
    a21 = 0.2
    a31, a32 = 3.0 / 40.0, 9.0 / 40.0
    a41, a42, a43 = 44.0 / 45.0, -56.0 / 15.0, 32.0 / 9.0
    a51, a52, a53, a54 = 19372.0 / 6561.0, -25360.0 / 2187.0, 64448.0 / 6561.0, -212.0 / 729.0
    a61, a62, a63, a64, a65 = 9017.0 / 3168.0, -355.0 / 33.0, 46732.0 / 5247.0, 49.0 / 176.0, -5103.0 / 18656.0
    b1, b3, b4, b5, b6 = 35.0 / 384.0, 500.0 / 1113.0, 125.0 / 192.0, -2187.0 / 6784.0, 11.0 / 84.0
    e1, e3, e4, e5, e6, e7 = 71.0 / 57600.0, -71.0 / 16695.0, 71.0 / 1920.0, -17253.0 / 339200.0, 22.0 / 525.0, -1.0 / 40.0
    inv3 = 1.0 / 3.0
    exp_fn = math.exp
    sqrt_fn = math.sqrt
    y0, y1, y2 = a0, r0, int0
    x = base_x + m * y0
    p = 1.0 if x > 50.0 else (1.0 - exp_fn(-x))
    s = 1.0 - y0 - y1
    f1_0 = (s * p if s > 0.0 else 0.0) - y0
    f1_1 = y0 - rate_R * y1
    f1_2 = y0
    t = 0.0
    h = t_len if t_len < 0.1 else 0.1
    while t < t_len:
        if t + h > t_len:
            h = t_len - t
        u0 = y0 + h * a21 * f1_0
        u1 = y1 + h * a21 * f1_1
        x = base_x + m * u0
        p = 1.0 if x > 50.0 else (1.0 - exp_fn(-x))
        s = 1.0 - u0 - u1
        f2_0, f2_1, f2_2 = (s * p if s > 0.0 else 0.0) - u0, u0 - rate_R * u1, u0

        u0 = y0 + h * (a31 * f1_0 + a32 * f2_0)
        u1 = y1 + h * (a31 * f1_1 + a32 * f2_1)
        x = base_x + m * u0
        p = 1.0 if x > 50.0 else (1.0 - exp_fn(-x))
        s = 1.0 - u0 - u1
        f3_0, f3_1, f3_2 = (s * p if s > 0.0 else 0.0) - u0, u0 - rate_R * u1, u0

        u0 = y0 + h * (a41 * f1_0 + a42 * f2_0 + a43 * f3_0)
        u1 = y1 + h * (a41 * f1_1 + a42 * f2_1 + a43 * f3_1)
        x = base_x + m * u0
        p = 1.0 if x > 50.0 else (1.0 - exp_fn(-x))
        s = 1.0 - u0 - u1
        f4_0, f4_1, f4_2 = (s * p if s > 0.0 else 0.0) - u0, u0 - rate_R * u1, u0

        u0 = y0 + h * (a51 * f1_0 + a52 * f2_0 + a53 * f3_0 + a54 * f4_0)
        u1 = y1 + h * (a51 * f1_1 + a52 * f2_1 + a53 * f3_1 + a54 * f4_1)
        x = base_x + m * u0
        p = 1.0 if x > 50.0 else (1.0 - exp_fn(-x))
        s = 1.0 - u0 - u1
        f5_0, f5_1, f5_2 = (s * p if s > 0.0 else 0.0) - u0, u0 - rate_R * u1, u0

        u0 = y0 + h * (a61 * f1_0 + a62 * f2_0 + a63 * f3_0 + a64 * f4_0 + a65 * f5_0)
        u1 = y1 + h * (a61 * f1_1 + a62 * f2_1 + a63 * f3_1 + a64 * f4_1 + a65 * f5_1)
        x = base_x + m * u0
        p = 1.0 if x > 50.0 else (1.0 - exp_fn(-x))
        s = 1.0 - u0 - u1
        f6_0, f6_1, f6_2 = (s * p if s > 0.0 else 0.0) - u0, u0 - rate_R * u1, u0

        yn0 = y0 + h * (b1 * f1_0 + b3 * f3_0 + b4 * f4_0 + b5 * f5_0 + b6 * f6_0)
        yn1 = y1 + h * (b1 * f1_1 + b3 * f3_1 + b4 * f4_1 + b5 * f5_1 + b6 * f6_1)
        yn2 = y2 + h * (b1 * f1_2 + b3 * f3_2 + b4 * f4_2 + b5 * f5_2 + b6 * f6_2)

        x = base_x + m * yn0
        p = 1.0 if x > 50.0 else (1.0 - exp_fn(-x))
        s = 1.0 - yn0 - yn1
        f7_0, f7_1, f7_2 = (s * p if s > 0.0 else 0.0) - yn0, yn0 - rate_R * yn1, yn0

        er0 = h * (e1 * f1_0 + e3 * f3_0 + e4 * f4_0 + e5 * f5_0 + e6 * f6_0 + e7 * f7_0)
        er1 = h * (e1 * f1_1 + e3 * f3_1 + e4 * f4_1 + e5 * f5_1 + e6 * f6_1 + e7 * f7_1)
        er2 = h * (e1 * f1_2 + e3 * f3_2 + e4 * f4_2 + e5 * f5_2 + e6 * f6_2 + e7 * f7_2)
        sc0 = atol + rtol * (abs(y0) if abs(y0) > abs(yn0) else abs(yn0))
        sc1 = atol + rtol * (abs(y1) if abs(y1) > abs(yn1) else abs(yn1))
        sc2 = atol + rtol * (abs(y2) if abs(y2) > abs(yn2) else abs(yn2))
        err = sqrt_fn(inv3 * ((er0 / sc0) ** 2 + (er1 / sc1) ** 2 + (er2 / sc2) ** 2))
        if err <= 1.0:
            t += h
            y0, y1, y2 = yn0, yn1, yn2
            f1_0, f1_1, f1_2 = f7_0, f7_1, f7_2
            h *= 10.0 if err == 0.0 else min(10.0, max(0.2, 0.9 * (err ** -0.2)))
        else:
            h *= max(0.2, 0.9 * (err ** -0.2))
    return y0, y1, y2


def ct_kc_mean(I, m, h0, T, n, T_stim=None, erlang_k=1, F0_cached=None, rtol=1e-8, atol=1e-10):
    """Continuous-time asynchronous n-state KC ODE with augmented integral state."""
    if T_stim is None:
        T_stim = T
    F0 = F0_kc(m, h0, n) if F0_cached is None else F0_cached

    if n == 2:
        if T_stim < T:
            a1, int1 = _rk45_n2_seg(F0, 0.0, m, h0 + I, T_stim, rtol, atol)
            _, int2 = _rk45_n2_seg(a1, int1, m, h0, T - T_stim, rtol, atol)
            return float(int2 / T), F0
        _, int1 = _rk45_n2_seg(F0, 0.0, m, h0 + I, T, rtol, atol)
        return float(int1 / T), F0

    tau_R = n - 2.0
    rate_R = erlang_k / tau_R
    if erlang_k == 1:
        r_init = tau_R * F0
        if T_stim < T:
            a1, r1, int1 = _rk45_k1_seg(F0, r_init, 0.0, m, h0 + I, rate_R, T_stim, rtol, atol)
            _, _, int2 = _rk45_k1_seg(a1, r1, int1, m, h0, rate_R, T - T_stim, rtol, atol)
            return float(int2 / T), F0
        _, _, int1 = _rk45_k1_seg(F0, r_init, 0.0, m, h0 + I, rate_R, T, rtol, atol)
        return float(int1 / T), F0

    def run_seg(y0, t_len, I_val):
        if t_len <= 0.0:
            return y0
        def rhs(t, y):
            a = y[0]
            x = h0 + I_val + m * a
            p = 1.0 if x > 50.0 else (1.0 - math.exp(-x))
            s = max(0.0, 1.0 - sum(y[:-1]))
            out = [0.0] * (erlang_k + 2)
            out[0] = s * p - a
            out[1] = a - rate_R * y[1]
            for j in range(2, erlang_k + 1):
                out[j] = rate_R * (y[j - 1] - y[j])
            out[-1] = a
            return out
        sol = solve_ivp(rhs, [0.0, t_len], y0, method="RK45", rtol=rtol, atol=atol)
        return sol.y[:, -1]

    y_init = [F0] + [((n - 2.0) / erlang_k) * F0] * erlang_k + [0.0]
    if T_stim < T:
        y1 = run_seg(y_init, T_stim, I)
        y2 = run_seg(y1, T - T_stim, 0.0)
        return float(y2[-1] / T), F0
    y1 = run_seg(y_init, T, I)
    return float(y1[-1] / T), F0


def ct_delta(m, h0, T, n, T_stim=None, erlang_k=1, rtol=1e-8, atol=1e-10):
    F0 = F0_kc(m, h0, n)
    Fm, _ = ct_kc_mean(1e6, m, h0, T, n, T_stim, erlang_k, F0, rtol=rtol, atol=atol)
    F1, F2 = F0 + 0.1 * (Fm - F0), F0 + 0.9 * (Fm - F0)
    z1 = brentq(lambda z: ct_kc_mean(math.exp(z), m, h0, T, n, T_stim, erlang_k, F0, rtol=rtol, atol=atol)[0] - F1, -35.0, 15.0, xtol=1e-8)
    z2 = brentq(lambda z: ct_kc_mean(math.exp(z), m, h0, T, n, T_stim, erlang_k, F0, rtol=rtol, atol=atol)[0] - F2, -35.0, 15.0, xtol=1e-8)
    return 10.0 * (z2 - z1) / math.log(10.0), Fm


def find_mstar_ct(h0, T, n, T_stim=None, m_lo=0.95, m_hi=1.08, n_grid=11, rtol=1e-8, atol=1e-10):
    ms = np.linspace(m_lo, m_hi, n_grid)
    ds = [ct_delta(float(m), h0, T, n, T_stim, rtol=rtol, atol=atol)[0] for m in ms]
    i = int(np.argmax(ds))
    a = float(ms[max(0, i - 1)])
    b = float(ms[min(len(ms) - 1, i + 1)])
    res = minimize_scalar(
        lambda m: -ct_delta(float(m), h0, T, n, T_stim, rtol=rtol, atol=atol)[0],
        bounds=(a, b),
        method="bounded",
        options={"xatol": 1e-6},
    )
    return float(res.x), float(-res.fun)


def milro_ss(m0, h0, gamma, n=5):
    def h_ss(F):
        return g_kc(F, n) - m0 * F / (1.0 + gamma * F)
    Fs = np.linspace(1e-12, 1.0 / n - 1e-6, 4000)
    hs = h_ss(Fs)
    imin = int(np.argmin(hs))
    lo = float(Fs[imin]) if hs[imin] < h0 else 0.0
    if lo == 0.0 and float(h_ss(0.0)) >= h0:
        F0 = 0.0
    else:
        F0 = brentq(lambda F: float(h_ss(F)) - h0, lo, 1.0 / n - 1e-12, xtol=1e-14)
    x0 = 1.0 / (1.0 + gamma * F0)
    return F0, x0


def ct_milro_mean(I, m0, h0, gamma, tau_x, T, n=5, ss_cached=None):
    F0, x0 = milro_ss(m0, h0, gamma, n) if ss_cached is None else ss_cached
    tau_R = n - 2.0
    inv_tx = 1.0 / tau_x
    u_dep = gamma / tau_x
    def rhs(t, y):
        a, r, xv = y[0], y[1], y[2]
        inp = h0 + I + m0 * xv * a
        p = 1.0 if inp > 50.0 else (1.0 - math.exp(-inp))
        s = max(0.0, 1.0 - a - r)
        return [s * p - a, a - r / tau_R, (1.0 - xv) * inv_tx - u_dep * xv * a, a]
    sol = solve_ivp(rhs, [0.0, T], [F0, tau_R * F0, x0, 0.0], method="RK45", rtol=1e-8, atol=1e-10)
    return float(sol.y[-1, -1] / T), F0


def ct_milro_delta(m0, h0, gamma, tau_x, T, n=5):
    ss = milro_ss(m0, h0, gamma, n)
    F0 = ss[0]
    Fm, _ = ct_milro_mean(1e6, m0, h0, gamma, tau_x, T, n, ss)
    F1, F2 = F0 + 0.1 * (Fm - F0), F0 + 0.9 * (Fm - F0)
    z1 = brentq(lambda z: ct_milro_mean(math.exp(z), m0, h0, gamma, tau_x, T, n, ss)[0] - F1, -35.0, 15.0, xtol=1e-8)
    z2 = brentq(lambda z: ct_milro_mean(math.exp(z), m0, h0, gamma, tau_x, T, n, ss)[0] - F2, -35.0, 15.0, xtol=1e-8)
    return 10.0 * (z2 - z1) / math.log(10.0), Fm


def exact_2x2_negfb_min(a, b, d, e):
    """Exact positivity/negativity classification & minimum of (e^{J t})_{11}
    for stable 2x2 negative-feedback J = [[-a, -b], [d, -e]] (bd > 0, e > 0)."""
    bd = b * d
    if (e - a) >= 2.0 * math.sqrt(bd):
        return "STRICTLY_POSITIVE", None, 0.0, None
    disc = (a - e) ** 2 - 4.0 * bd
    if disc < 0.0:
        mu = 0.5 * (a + e)
        w = 0.5 * math.sqrt(-disc)
        phi = math.atan2(a - e, 2.0 * w)
        t0 = (0.5 * math.pi - phi) / w
        psi = math.atan2(mu, w)
        tmin = (math.pi - psi - phi) / w
        gmin = -math.sqrt(bd / (a * e + bd)) * math.exp(-mu * tmin)
        return "UNDERDAMPED", t0, gmin, tmin
    if abs(disc) < 1e-14:
        lam = 0.5 * (a + e)
        t0 = 2.0 / (a - e)
        tmin = t0 + 1.0 / lam
        gmin = -((a - e) / (2.0 * lam)) * math.exp(-lam * tmin)
        return "CRITICALLY_DAMPED_NEG", t0, gmin, tmin
    l1 = 0.5 * (a + e + math.sqrt(disc))
    l2 = 0.5 * (a + e - math.sqrt(disc))
    t0 = math.log((l1 - e) / (l2 - e)) / (l1 - l2)
    tmin = math.log((l1 * (l1 - e)) / (l2 * (l2 - e))) / (l1 - l2)
    gmin = -((l2 - e) / l1) * math.exp(-l2 * tmin)
    return "OVERDAMPED_NEG", t0, gmin, tmin


def main():
    t_start = time.perf_counter()
    print("=" * 80)
    print("PC-001164 VERIFICATION SUITE (REVISION ROUND 2)")
    print("=" * 80)

    # ------------------------------------------------------------------------
    # THEOREM 1 & THEOREM 3: Full Parameter Sweep Across m in [0.72, 0.995]
    # ------------------------------------------------------------------------
    print("\n[Theorems 1 & 3] Model Illustrations Across Physiologically Plausible m in [0.72, 0.995]")
    print("  (Benchmarking m=0.72 at dt=4ms / m=0.92 at dt=1ms [awake mouse V1 L4 tau~12ms]")
    print("   through m=0.98 at dt=4ms / m=0.995 at dt=1ms [anesthetized cat V1 tau~188ms])")

    m_sweep = [0.72, 0.85, 0.90, 0.92, 0.95, 0.98, 0.995]
    illustrations = [
        ("n=2, dt=4ms, rmax=125Hz, r0=5Hz",  2, 4.0,  5.0),
        ("n=2, dt=4ms, rmax=125Hz, r0=10Hz", 2, 4.0, 10.0),
        ("n=5, dt=1ms, rmax=200Hz, r0=5Hz",  5, 1.0,  5.0),
        ("n=5, dt=1ms, rmax=200Hz, r0=10Hz", 5, 1.0, 10.0),
    ]
    for label, n, dt_ms, r0_Hz in illustrations:
        Fmax = 1.0 / n
        F0 = r0_Hz * dt_ms / 1000.0
        m_max = float(g_kc(F0, n)) / F0
        assert m_max > 1.0 and gp_kc(F0, n) > m_max
        D_1_F0, _ = delta_kc_fixed_F0(1.0, F0, n)
        D_mmax_F0, _ = delta_kc_fixed_F0(m_max, F0, n)
        ms_grid = np.linspace(0.0, m_max, 200)
        Ds_grid = [delta_kc_fixed_F0(float(mv), F0, n)[0] for mv in ms_grid]
        assert np.all(np.diff(Ds_grid) > 0.0)
        F1 = F0 + 0.1 * (Fmax - F0)
        F2 = F0 + 0.9 * (Fmax - F0)
        g1_bar = (float(g_kc(F1, n)) - float(g_kc(F0, n))) / (F1 - F0)
        print(f"\n  Model Illustration: {label} (F0={F0:.4f}, m_max={m_max:.5f}, D(1|F0)={D_1_F0:.3f} dB, D(m_max|F0)={D_mmax_F0:.3f} dB)")
        for m_val in m_sweep:
            D_m_F0, R_m = delta_kc_fixed_F0(m_val, F0, n)
            ub = 10.0 * math.log10(1.0 + (1.0 - m_val) / (g1_bar - 1.0))
            assert (D_1_F0 - D_m_F0) < ub
            h0 = float(g_kc(F0, n)) - m_val * F0
            D_chk, F0_chk, I1, I2 = delta_kc_steady(m_val, h0, n)
            assert abs(D_chk - D_m_F0) < 1e-11 and abs(F0_chk - F0) < 1e-12
            assert abs((I2 / 3.7) / (I1 / 3.7) - R_m) / R_m < 1e-11
            D_h0_1, F0_at_1, _, _ = delta_kc_steady(1.0, h0, n)
            dD_dm_F0 = (10.0 / math.log(10.0)) * ((F1 - F0) / I1 - (F2 - F0) / I2)
            dI1_dF0 = (gp_kc(F1, n) - m_val) * 0.9 - (gp_kc(F0, n) - m_val)
            dI2_dF0 = (gp_kc(F2, n) - m_val) * 0.1 - (gp_kc(F0, n) - m_val)
            dD_dF0_m = (10.0 / math.log(10.0)) * (dI2_dF0 / I2 - dI1_dF0 / I1)
            dD_dm_h0 = dD_dm_F0 + dD_dF0_m * (F0 / (gp_kc(F0, n) - m_val))
            assert abs(dD_dm_h0 - dDelta_dm_kc_h0(m_val, h0, n)) < 1e-11
            assert dD_dm_F0 > 0.0 and dD_dF0_m < 0.0
            dr0_dm_crit = (-dD_dm_F0 / dD_dF0_m) * (1000.0 / dt_ms)
            F0_crit = brentq(lambda f: delta_kc_fixed_F0(1.0, f, n)[0] - D_m_F0, F0, Fmax - 1e-6, xtol=1e-13)
            dr0_exact_crit = (F0_crit - F0) * (1000.0 / dt_ms)
            print(
                f"    m={m_val:5.3f} (h0={h0:.2e}) | Fix-F0: D={D_m_F0:6.3f}, gain->1={D_1_F0-D_m_F0:+6.3f} (UB={ub:.3f}) | "
                f"Fix-h0: gain->1={D_h0_1-D_chk:+6.3f} (r0@1={F0_at_1*1000/dt_ms:5.1f}Hz) | "
                f"(dr0/dm)_c={dr0_dm_crit:5.1f} | dr0_crit={dr0_exact_crit:5.2f}Hz"
            )

    # ------------------------------------------------------------------------
    # THEOREM 2: Finite-Field Scaling Collapse, Taylor Proof & Trichotomy
    # ------------------------------------------------------------------------
    print("\n[Theorem 2] Positive-Coefficient Taylor Proof, Finite-Field Collapse & Trichotomy")
    for n in [2, 3, 5, 10, 50]:
        beta = (n - 1.0) / n
        ms = np.arange(1, 301, dtype=float)
        cm = ((ms + 1.0) - beta * (1.0 - beta ** (ms + 1.0)) / (1.0 - beta)) / ((ms + 1.0) * (ms + 2.0))
        assert np.all(cm > 0.0)
        q_vals = []
        for y in [0.05, 0.1, 0.5, 0.9]:
            F = y / n
            q_direct = (((gp_kc(F, n) - 1.0) / (2.0 * n - 1.0)) * (1.0 - y) - F) / (float(g_kc(F, n)) - F)
            H_val = 0.5 * (1.0 + beta) + float(np.sum(cm * (y ** ms)))
            q_series = (beta * beta / (1.0 + beta)) / H_val
            assert abs(q_direct - q_series) < 1e-10
            q_vals.append(q_direct)
        assert all(q_vals[i] > q_vals[i + 1] for i in range(len(q_vals) - 1))
        A_n = (10.0 / math.log(10.0)) * (q_vals[3] - q_vals[1])
        assert A_n < 0.0
        print(f"  KC n={n:2d} (beta={beta:.4f}): q(0.1)={q_vals[1]:.5f} > q(0.9)={q_vals[3]:.5f} => A_n={A_n:+.4f} dB < 0")

    for n in [5, 2]:
        a2 = 2.0 * n - 1.0
        F1, F2 = 0.1 / n, 0.9 / n
        I1c, I2c = float(g_kc(F1, n)) - F1, float(g_kc(F2, n)) - F2
        Dc0 = 10.0 * math.log10(I2c / I1c)
        S_minus = (10.0 / math.log(10.0)) * (F1 / I1c - F2 / I2c)
        dI1_r = (gp_kc(F1, n) - 1.0) * 0.9 * (2.0 / a2) - F1
        dI2_r = (gp_kc(F2, n) - 1.0) * 0.1 * (2.0 / a2) - F2
        S_plus_abs = -(10.0 / math.log(10.0)) * (dI2_r / I2c - dI1_r / I1c)
        u_star = (S_plus_abs - S_minus) / (2.0 * math.sqrt(S_minus * S_plus_abs))
        C_n = u_star * math.sqrt(2.0 * a2)
        print(f"\n  KC n={n}: Delta_c(0)={Dc0:.4f} dB, S_-={S_minus:.4f}, |S_+|={S_plus_abs:.4f}, u*={u_star:.6f}, C_n={C_n:.6f}")
        for h0 in [1e-8, 1e-6, 1e-4, 1e-3]:
            m_star = brentq(lambda m: dDelta_dm_kc_h0(m, h0, n), 0.5, 1.05, xtol=1e-13)
            D_star, _, _, _ = delta_kc_steady(m_star, h0, n)
            D_072, _, _, _ = delta_kc_steady(0.72, h0, n)
            D_092, _, _, _ = delta_kc_steady(0.92, h0, n)
            D_098, _, _, _ = delta_kc_steady(0.98, h0, n)
            D_1, F0_1, _, _ = delta_kc_steady(1.0, h0, n)
            assert m_star < 1.0
            ratio = (1.0 - m_star) / math.sqrt(h0)
            if h0 == 1e-8:
                assert abs(ratio - C_n) / C_n < 2e-3
                scale = math.sqrt(2.0 * a2 * h0)
                max_rel = 0.0
                for u in [-2.0, -1.0, 0.0, 0.5, 1.0, 2.0]:
                    D_ex, _, _, _ = delta_kc_steady(1.0 - u * scale, h0, n)
                    Phi_th = 0.5 * (S_minus + S_plus_abs) * math.sqrt(1.0 + u * u) - 0.5 * (S_plus_abs - S_minus) * u
                    Phi_num = (Dc0 - D_ex) / scale
                    max_rel = max(max_rel, abs(Phi_num - Phi_th) / Phi_th)
                assert max_rel < 1e-2
                # Verify exact curvature at u*: Phi''(u*) = 4*(S_-*|S_+|)^(3/2)/(S_-+|S_+|)^2
                Phi_pp_ustar = 4.0 * ((S_minus * S_plus_abs) ** 1.5) / ((S_minus + S_plus_abs) ** 2)
                dm_curv = 1e-4 * scale
                curv_num = -(dDelta_dm_kc_h0(m_star + dm_curv, h0, n) - dDelta_dm_kc_h0(m_star - dm_curv, h0, n)) / (2.0 * dm_curv)
                curv_ana = Phi_pp_ustar / scale
                assert abs(curv_num - curv_ana) / curv_ana < 1e-2
                print(f"    h0={h0:.0e} | m*={m_star:.8f} | (1-m*)/sqrt(h0)={ratio:.5f} (C_n={C_n:.5f}) | collapse err={max_rel:.3%}")
            else:
                print(
                    f"    h0={h0:.0e} | F0(1)/Fmax={F0_1*n:.4f} | m*={m_star:.6f} | "
                    f"D(0.72)={D_072:.4f} D(0.92)={D_092:.4f} D(0.98)={D_098:.4f} D(1)={D_1:.4f} D(m*)={D_star:.4f} | "
                    f"D(1)-D(0.72)={D_1-D_072:+.4f}, D(1)-D(0.98)={D_1-D_098:+.4f} dB"
                )

    k_sweep_str = []
    for K in [5, 10, 20, 50]:
        n = 5
        def dD_dm_K(m, h0=1e-3, K_val=K):
            Fs = np.linspace(1e-12, 1.0 / n - 1e-7, 2000)
            hs = h_kc_finiteK(Fs, m, n, K_val)
            lo = float(Fs[int(np.argmin(hs))]) if np.min(hs) < h0 else 0.0
            F0 = brentq(lambda F: float(h_kc_finiteK(F, m, n, K_val)) - h0, lo, 1.0 / n - 1e-12)
            F1, F2 = F0 + 0.1 * (0.2 - F0), F0 + 0.9 * (0.2 - F0)
            I1 = float(h_kc_finiteK(F1, m, n, K_val)) - h0
            I2 = float(h_kc_finiteK(F2, m, n, K_val)) - h0
            dh_dF = lambda F: gp_kc(F, n) - m / (1.0 - (m / K_val) * F)
            dh_dm = lambda F: -F / (1.0 - (m / K_val) * F)
            dF0 = -dh_dm(F0) / dh_dF(F0)
            dI1 = dh_dF(F1) * 0.9 * dF0 + dh_dm(F1)
            dI2 = dh_dF(F2) * 0.1 * dF0 + dh_dm(F2)
            return (10.0 / math.log(10.0)) * (dI2 / I2 - dI1 / I1)
        ms_K = brentq(dD_dm_K, 0.5, 1.05, xtol=1e-12)
        assert ms_K < 1.0
        k_sweep_str.append(f"K={K}:{ms_K:.6f}")
    print("  Finite-K KC sweep (n=5, h0=1e-3, all < 1): " + ", ".join(k_sweep_str))

    for h0 in [1e-4, 1e-3, 1e-2, 5e-2]:
        def dD_exp(m):
            lo = 0.0 if m <= 1.0 else 1.0 - 1.0 / m
            F0 = brentq(lambda F: -math.log(1.0 - F) - m * F - h0, lo, 1.0 - 1e-13, xtol=1e-15, rtol=1e-14)
            F1, F2 = F0 + 0.1 * (1.0 - F0), F0 + 0.9 * (1.0 - F0)
            I1 = -math.log(1.0 - F1) - m * F1 - h0
            I2 = -math.log(1.0 - F2) - m * F2 - h0
            dF0 = F0 / (1.0 / (1.0 - F0) - m)
            return ((1.0 / (1.0 - F2) - m) * 0.1 * dF0 - F2) / I2 - ((1.0 / (1.0 - F1) - m) * 0.9 * dF0 - F1) / I1
        assert abs(brentq(dD_exp, 0.5, 1.5, xtol=1e-13) - 1.0) < 1e-11

        Fmax_h = 0.2
        def dD_hyp(m):
            lo = 0.0 if m <= 1.0 else Fmax_h * (1.0 - 1.0 / math.sqrt(m))
            F0 = brentq(lambda F: F / (1.0 - F / Fmax_h) - m * F - h0, lo, Fmax_h - 1e-13, xtol=1e-15, rtol=1e-14)
            F1, F2 = F0 + 0.1 * (Fmax_h - F0), F0 + 0.9 * (Fmax_h - F0)
            I1 = F1 / (1.0 - F1 / Fmax_h) - m * F1 - h0
            I2 = F2 / (1.0 - F2 / Fmax_h) - m * F2 - h0
            dF0 = F0 / (1.0 / (1.0 - F0 / Fmax_h) ** 2 - m)
            return ((1.0 / (1.0 - F2 / Fmax_h) ** 2 - m) * 0.1 * dF0 - F2) / I2 - ((1.0 / (1.0 - F1 / Fmax_h) ** 2 - m) * 0.9 * dF0 - F1) / I1
        assert abs(brentq(dD_hyp, 0.5, 2.0, xtol=1e-13) - (1.0 + h0 / Fmax_h)) < 1e-11
    print("  Trichotomy verified to 1e-11: Exponential m*(h0)=1.0; Hyperbolic m*(h0)=1+h0/Fmax.")

    # ------------------------------------------------------------------------
    # THEOREM 4: Discrete-Synchronous Audit + Continuous-Time Small-T & Non-Monotonicity
    # ------------------------------------------------------------------------
    print("\n[Theorem 4] Fixed-Window Readout: Discrete Audit, Small-T Theorem & Non-Monotonic m*(h0, T)")

    # 4a. Closed-form linearized susceptibilities (discrete & continuous time)
    for T in [10, 20, 50, 100]:
        for m in [0.95, 0.98, 1.0, 1.02]:
            sum_val = float(np.mean([(1.0 - m ** t) / (1.0 - m) if m != 1.0 else float(t) for t in range(1, T + 1)]))
            f_disc = (T + 1.0) / 2.0 if m == 1.0 else (1.0 / (1.0 - m)) * (1.0 - m * (1.0 - m ** T) / (T * (1.0 - m)))
            assert abs(sum_val - f_disc) < 1e-12
            f_ct = 0.5 * T if m == 1.0 else (1.0 / (1.0 - m)) * (1.0 - (1.0 - math.exp(-(1.0 - m) * T)) / ((1.0 - m) * T))
            num_ct = quad(lambda t: t if m == 1.0 else (1.0 - math.exp(-(1.0 - m) * t)) / (1.0 - m), 0.0, float(T), epsabs=1e-13, epsrel=1e-13)[0] / T
            assert abs(num_ct - f_ct) < 1e-12
        z = 1.0 + 1j * 1e-30
        dchi_disc = (sum(sum(z ** s for s in range(t)) for t in range(1, T + 1)) / T).imag / 1e-30
        assert abs(dchi_disc - (T * T - 1.0) / 6.0) < 1e-12
        def chi_ct_quad(mv):
            return quad(lambda t: -math.expm1(-(1.0 - mv) * t) / (1.0 - mv), 0.0, float(T), epsabs=1e-13, epsrel=1e-13)[0] / T
        eps_c = 1e-6
        dchi_ct = (chi_ct_quad(1.0 + eps_c) - chi_ct_quad(1.0 - eps_c)) / (2.0 * eps_c)
        assert abs(dchi_ct - (T * T) / 6.0) / ((T * T) / 6.0) < 1e-9
    print("  Closed-form chi_T(m) (discrete & continuous-time) and dchi_T/dm|_{m=1} verified to <1e-10.")

    # 4b. Discrete-synchronous artifact audit (reproducing Round-1 counterexamples)
    print("  [Audit of withdrawn discrete-synchronous claims]")
    h0_m098_n2 = float(g_kc(0.02, 2)) - 0.98 * 0.02
    F0_chk_s = F0_kc(0.98, 1e-4, 5)
    for T_s in [50, 51, 52, 55, 56, 100, 101]:
        fm_num = mean_rate_window_kc_sync(1e6, 0.98, 1e-4, T_s, 5, F0_cached=F0_chk_s)
        fm_ana = F0_chk_s + (math.ceil(T_s / 5.0) / T_s) * (1.0 - 5.0 * F0_chk_s)
        assert abs(fm_num - fm_ana) < 1e-12
    m_sync_n2 = {}
    for Tb in [10, 11, 12, 13]:
        ms_v, _ = find_mstar_window_kc_sync(h0_m098_n2, Tb, 2, m_lo=0.95, m_hi=1.05)
        m_sync_n2[Tb] = ms_v
    assert m_sync_n2[10] > 1.0 and m_sync_n2[11] < 1.0 and m_sync_n2[12] > 1.0 and m_sync_n2[13] < 1.0
    print(
        f"    Sync n=2 (h0={h0_m098_n2:.3e}): "
        + ", ".join(f"T={Tb}:{m_sync_n2[Tb]:.5f}({'SUPER' if m_sync_n2[Tb]>1 else 'SUB'})" for Tb in [10, 11, 12, 13])
    )
    ms_fl20, _ = find_mstar_window_kc_sync(1e-4, 100, 5, T_stim=20, m_lo=0.95, m_hi=1.06)
    ms_fl21, _ = find_mstar_window_kc_sync(1e-4, 101, 5, T_stim=21, m_lo=0.95, m_hi=1.06)
    assert ms_fl20 > 1.01 and ms_fl21 < 0.995
    print(f"    Sync n=5 flash (h0=1e-4): (20/100) m*={ms_fl20:.5f} (SUPER) vs (21/101) m*={ms_fl21:.5f} (SUB)")
    D_s50, fm_s50 = delta_window_kc_sync(0.98, 1e-4, 50, 5)
    D_s51, fm_s51 = delta_window_kc_sync(0.98, 1e-4, 51, 5)
    D_s55, fm_s55 = delta_window_kc_sync(0.98, 1e-4, 55, 5)
    assert D_s51 > D_s55 + 1.8
    print(
        f"    Pure sync n=5 (m=0.98, h0=1e-4): "
        f"T=50:{D_s50:.3f}dB(Fm={fm_s50:.5f}), T=51:{D_s51:.3f}dB(Fm={fm_s51:.5f}), T=55:{D_s55:.3f}dB(Fm={fm_s55:.5f})"
    )

    # 4c. Exact small-T asymptotic theorem (T/tau_a -> 0+) explaining non-monotonicity & n=2 double crossing
    print("  [Exact Small-T Asymptotic Theorem (T/tau_a -> 0+) & Round-2 Non-Monotonicity Audit]")
    Delta_0 = 10.0 * math.log10(math.log(10.0) / math.log(10.0 / 9.0))
    kappa = 0.1 / (-math.log(0.9)) - 0.9 / (-math.log(0.1))
    for n_chk in [2, 3, 5, 10, 20]:
        F0_t = F0_kc(1.0, 1e-3, n_chk)
        p0_t = F0_t / (1.0 - (n_chk - 1.0) * F0_t)
        Gam_t = (1.0 - p0_t) + 1.0 * (1.0 - n_chk * F0_t)
        for T_sm in (1e-4, 1e-3, 1e-2):
            d_num_t, _ = ct_delta(1.0, 1e-3, T_sm, n_chk, rtol=1e-11, atol=1e-13)
            d_ana_t = Delta_0 + (10.0 / math.log(10.0)) * kappa * (T_sm / 3.0) * Gam_t
            assert abs(d_num_t - d_ana_t) < 2.0 * (T_sm ** 2)
    for n_chk in [1, 2, 3, 5, 10, 20]:
        F0_t = F0_kc(1.0, 1e-3, n_chk)
        def Gam_fn(mv, nv=n_chk):
            f = F0_kc(mv, 1e-3, nv)
            p0 = f / (1.0 - (nv - 1.0) * f)
            return (1.0 - p0) + mv * (1.0 - nv * f)
        eps_g = 1e-6
        dg_num = (Gam_fn(1.0 + eps_g) - Gam_fn(1.0 - eps_g)) / (2.0 * eps_g)
        dg_ana = ((1.0 - n_chk * F0_t) * ((n_chk - 2.0) - (n_chk - 1.0) ** 2 * F0_t)) / (
            (1.0 - (n_chk - 1.0) * F0_t) * ((2.0 * n_chk - 1.0) - n_chk * (n_chk - 1.0) * F0_t)
        )
        assert abs(dg_num - dg_ana) < 1e-7
        if n_chk == 2:
            assert dg_ana < 0.0
        elif n_chk >= 3:
            assert dg_ana > 0.0
    m0p_n2 = minimize_scalar(
        lambda mv: -((1.0 - F0_kc(mv, 1e-3, 2) / (1.0 - F0_kc(mv, 1e-3, 2))) + mv * (1.0 - 2.0 * F0_kc(mv, 1e-3, 2))),
        bounds=(0.95, 1.05), method="bounded", options={"xatol": 1e-10}
    ).x
    m0p_n5 = minimize_scalar(
        lambda mv: -((1.0 - F0_kc(mv, 1e-3, 5) / (1.0 - 4.0 * F0_kc(mv, 1e-3, 5))) + mv * (1.0 - 5.0 * F0_kc(mv, 1e-3, 5))),
        bounds=(0.95, 1.20), method="bounded", options={"xatol": 1e-10}
    ).x
    assert m0p_n2 < 1.0 and m0p_n5 > 1.0
    print(
        f"    Small-T limit (h0=1e-3): Delta_0={Delta_0:.5f} dB, kappa={kappa:.5f}; "
        f"m*(0+)={m0p_n2:.6f} < 1 (n=2, exact dGamma/dm|_1 < 0) vs m*(0+)={m0p_n5:.6f} > 1 (n=5)"
    )

    # Round-2 Counterexample R2-1: n=2, h0=1e-3 is hump-shaped and crosses m=1 TWICE!
    n2_r2_Ts = [0.1, 0.5, 2.0, 5.0, 10.0, 14.0, 15.0]
    n2_r2_ms = {}
    for Tb in n2_r2_Ts:
        mv, _ = find_mstar_ct(1e-3, Tb, 2, m_lo=0.985, m_hi=1.015, n_grid=15, rtol=1e-10, atol=1e-12)
        n2_r2_ms[Tb] = mv
    assert n2_r2_ms[0.1] < 1.0 < n2_r2_ms[0.5] < n2_r2_ms[2.0] and n2_r2_ms[2.0] > n2_r2_ms[5.0] > n2_r2_ms[14.0] > 1.0 > n2_r2_ms[15.0]
    def sl1_n2(Tv, h0_val):
        eps = 1e-5
        return (ct_delta(1.0 + eps, h0_val, Tv, 2, rtol=1e-10, atol=1e-12)[0]
                - ct_delta(1.0 - eps, h0_val, Tv, 2, rtol=1e-10, atol=1e-12)[0]) / (2.0 * eps)
    Tc1_n2_1e3 = brentq(lambda Tv: sl1_n2(Tv, 1e-3), 0.01, 0.5, xtol=1e-5)
    Tc2_n2_1e3 = brentq(lambda Tv: sl1_n2(Tv, 1e-3), 5.0, 30.0, xtol=1e-4)
    assert Tc1_n2_1e3 < 0.5 and 14.0 < Tc2_n2_1e3 < 15.0
    print(
        "    Round-2 Counterexample (n=2, h0=1e-3): "
        + ", ".join(f"T/tau_a={T:g}:{n2_r2_ms[T]:.5f}" for T in n2_r2_Ts)
        + f" | TWO crossings: T_c1={Tc1_n2_1e3:.5f}, T_c2={Tc2_n2_1e3:.4f} tau_a"
    )
    # Scope check for n=2: above h0_crit ~ 0.03198, the two crossings annihilate (m* < 1 for all T > 0!)
    def max_sl1_n2(h0_val):
        res = minimize_scalar(
            lambda logT: -sl1_n2(math.exp(logT), h0_val),
            bounds=(math.log(0.2), math.log(15.0)), method="bounded", options={"xatol": 1e-4}
        )
        return -res.fun, math.exp(res.x)
    h0_ann_n2 = brentq(lambda h: max_sl1_n2(h)[0], 0.02, 0.05, xtol=1e-4)
    _, T_ann_n2 = max_sl1_n2(h0_ann_n2)
    n2_hi_ms = {Tb: find_mstar_ct(0.05, Tb, 2, m_lo=0.95, m_hi=1.01, n_grid=11, rtol=1e-9, atol=1e-11)[0] for Tb in (0.1, 2.0, 50.0)}
    assert n2_hi_ms[0.1] < n2_hi_ms[2.0] < 1.0 and n2_hi_ms[50.0] < n2_hi_ms[2.0]
    print(
        f"    n=2 crossing-annihilation threshold: h0_crit={h0_ann_n2:.5f} (at T/tau_a={T_ann_n2:.3f}); "
        f"at h0=0.05: m*={n2_hi_ms[0.1]:.5f} (T=0.1), {n2_hi_ms[2.0]:.5f} (T=2), {n2_hi_ms[50.0]:.5f} (T=50) — all < 1 (0 crossings)"
    )

    # Round-2 Counterexample R2-2: n=5, h0=1e-3 rises between T/tau_a = 1 and 3!
    n5_short_Ts = [0.1, 1.0, 2.5, 3.0, 5.0]
    n5_short_ms = {}
    for Tb in n5_short_Ts:
        mv, _ = find_mstar_ct(1e-3, Tb, 5, m_lo=1.02, m_hi=1.12, n_grid=15, rtol=1e-10, atol=1e-12)
        n5_short_ms[Tb] = mv
    assert n5_short_ms[1.0] < n5_short_ms[3.0] and n5_short_ms[3.0] > n5_short_ms[5.0]
    print(
        "    Round-2 Counterexample (n=5, h0=1e-3 short T): "
        + ", ".join(f"T/tau_a={T:g}:{n5_short_ms[T]:.5f}" for T in n5_short_Ts)
        + " (rises between T/tau_a=1 and 3 before post-refractory decline)"
    )

    # 4d. Tested post-refractory monotonic ranges (explicitly restricted to tested T >= 5 tau_a!)
    print("  [Tested Post-Refractory Monotonic Ranges & Downward Crossings T_cross (T/tau_a >= 5)]")
    n2_ct_Ts = [5, 10, 11, 12, 13, 14, 15, 16, 20, 50, 100]
    n2_ct_ms = []
    for Tb in n2_ct_Ts:
        mv, _ = find_mstar_ct(h0_m098_n2, float(Tb), 2, m_lo=0.96, m_hi=1.04)
        n2_ct_ms.append(mv)
    assert all(n2_ct_ms[i] > n2_ct_ms[i + 1] for i in range(len(n2_ct_ms) - 1))
    print(
        "    CT n=2 (h0=1.019e-3) tested T=10..16 tau_a: "
        + ", ".join(f"{T}:{m:.5f}" for T, m in zip(n2_ct_Ts[1:8], n2_ct_ms[1:8]))
    )

    h0_m072_n2 = float(g_kc(0.02, 2)) - 0.72 * 0.02
    h0_m092_n5 = float(g_kc(0.005, 5)) - 0.92 * 0.005
    ct_cross_cases = [
        ("CT n=2, tau_a=4ms, h0=1.019e-3 (r0=5Hz @ m=0.98)", 2, 4.0, h0_m098_n2, True),
        ("CT n=2, tau_a=4ms, h0=6.219e-3 (r0=5Hz @ m=0.72)", 2, 4.0, h0_m072_n2, True),
        ("CT n=5, tau_a=1ms, h0=1.000e-3",                   5, 1.0, 1e-3,       False),
        ("CT n=5, tau_a=1ms, h0=5.151e-4 (r0=5Hz @ m=0.92)", 5, 1.0, h0_m092_n5, False),
        ("CT n=5, tau_a=1ms, h0=1.000e-4",                   5, 1.0, 1e-4,       False),
    ]
    for clab, cn, cdt, ch0, has_up in ct_cross_cases:
        def sl1(Tv):
            eps = 1e-4
            return (ct_delta(1.0 + eps, ch0, Tv, cn, rtol=1e-10, atol=1e-12)[0]
                    - ct_delta(1.0 - eps, ch0, Tv, cn, rtol=1e-10, atol=1e-12)[0]) / (2.0 * eps)
        Tc = brentq(sl1, 2.0, 300.0, xtol=1e-3)
        assert sl1(Tc - 1.0) > 0.0 and sl1(Tc + 1.0) < 0.0
        if has_up:
            Tc_up = brentq(lambda Tv: sl1_n2(Tv, ch0), 0.01, 1.0, xtol=1e-5)
            print(f"    {clab}: T_cross1 = {Tc_up:.5f} tau_a ({Tc_up*cdt:.3f} ms, up), T_cross2 = {Tc:.3f} tau_a ({Tc*cdt:.2f} ms, down)")
        else:
            print(f"    {clab}: T_cross = {Tc:.3f} tau_a ({Tc*cdt:.2f} ms, down)")

    n5_ct_Ts = [10, 50, 51, 55, 100, 150, 300]
    n5_ct_ms = []
    for T_ms in n5_ct_Ts:
        mv, _ = find_mstar_ct(1e-3, float(T_ms), 5, m_lo=0.97, m_hi=1.06)
        n5_ct_ms.append(mv)
    assert all(n5_ct_ms[i] > n5_ct_ms[i + 1] for i in range(len(n5_ct_ms) - 1))
    print(
        "    CT n=5 (tau_a=1ms, h0=1e-3) tested T>=10ms: "
        + ", ".join(f"T={T}ms:{m:.5f}" for T, m in zip(n5_ct_Ts, n5_ct_ms))
    )

    ms_ct_fl20, d_ct_fl20 = find_mstar_ct(1e-4, 100.0, 5, T_stim=20.0, m_lo=0.98, m_hi=1.02)
    ms_ct_fl21, d_ct_fl21 = find_mstar_ct(1e-4, 101.0, 5, T_stim=21.0, m_lo=0.98, m_hi=1.02)
    assert ms_ct_fl20 < 1.0 and ms_ct_fl21 < 1.0
    print(
        f"    CT n=5 brief flash (h0=1e-4): (20/100ms) m*={ms_ct_fl20:.5f} (SUB, D*={d_ct_fl20:.3f}dB); "
        f"(21/101ms) m*={ms_ct_fl21:.5f} (SUB, D*={d_ct_fl21:.3f}dB)"
    )

    # ------------------------------------------------------------------------
    # THEOREM 5: Subsampled MR Common-Input Confound & Annihilation Filter (m_true=0.72)
    # ------------------------------------------------------------------------
    print("\n[Theorem 5] Subsampled MR Confound & Annihilation Filter (m_true=0.72, lam_c=0.985)")
    rng = np.random.default_rng(2026)
    m_true = 0.72
    lam_c = 0.985
    A_bar = 333.3333333333
    h_bar = A_bar * (1.0 - m_true)
    sigma_c = 15.0
    T_sim = 1200000
    var_int_true = A_bar / (1.0 - m_true ** 2)
    var_ext_true = (sigma_c ** 2 * (1.0 + m_true * lam_c)) / ((1.0 - m_true ** 2) * (1.0 - m_true * lam_c))

    def cov_ext(k, m, lc, sc2):
        if abs(lc - m) < 1e-12:
            return (sc2 * (m ** k) / (1.0 - m * m) ** 2) * (k * (1.0 - m * m) + 1.0 + m * m)
        return (sc2 / ((1.0 - m * lc) * (lc - m))) * (lc ** (k + 1) - (m ** (k + 1)) * (1.0 - lc * lc) / (1.0 - m * m))

    for lc_chk in [0.985, 0.72, 0.40]:
        for k_chk in [1, 5, 15]:
            dk_num = cov_ext(k_chk + 1, m_true, lc_chk, sigma_c ** 2) - m_true * cov_ext(k_chk, m_true, lc_chk, sigma_c ** 2)
            dk_ana = (sigma_c ** 2) * (lc_chk ** (k_chk + 1)) / (1.0 - m_true * lc_chk)
            assert abs(dk_num - dk_ana) < 1e-10
    for k_chk in [1, 5, 10]:
        c_two_kp1 = cov_ext(k_chk + 1, m_true, 0.985, 12.0 ** 2) + cov_ext(k_chk + 1, m_true, 0.90, 9.0 ** 2)
        c_two_k = cov_ext(k_chk, m_true, 0.985, 12.0 ** 2) + cov_ext(k_chk, m_true, 0.90, 9.0 ** 2)
        dk_two = c_two_kp1 - m_true * c_two_k
        dk_two_ana = (12.0 ** 2) * (0.985 ** (k_chk + 1)) / (1.0 - m_true * 0.985) + (9.0 ** 2) * (0.90 ** (k_chk + 1)) / (1.0 - m_true * 0.90)
        assert abs(dk_two - dk_two_ana) < 1e-10
    print("  D_k annihilation identity verified (incl. lam_c=m & two-mode colored input) to 1e-10.")

    xi_std = sigma_c * math.sqrt(1.0 - lam_c ** 2)
    norms = rng.normal(0.0, xi_std, size=T_sim)
    c_arr = np.empty(T_sim, dtype=np.float64)
    c_arr[0] = 0.0
    c_arr[1:] = lfilter([1.0], [1.0, -lam_c], norms[:-1])
    A_comm = np.empty(T_sim, dtype=np.int64)
    a_cur = int(round(A_bar))
    A_comm[0] = a_cur
    pois = rng.poisson
    for t in range(T_sim - 1):
        lam_p = m_true * a_cur + h_bar + c_arr[t]
        a_cur = pois(lam_p) if lam_p > 0.0 else 0
        A_comm[t + 1] = a_cur
    A_comm_ss = A_comm[5000:]

    A_crit = np.empty(300000, dtype=np.int64)
    a_cur = int(round(A_bar))
    A_crit[0] = a_cur
    for t in range(len(A_crit) - 1):
        a_cur = pois(0.985 * a_cur + 5.0)
        A_crit[t + 1] = a_cur
    A_crit_ss = A_crit[5000:]

    alphas_ff = np.array([0.01, 0.05, 0.25])
    ff_crit = [float(np.var(s) / np.mean(s)) for s in (rng.binomial(A_crit_ss, a).astype(float) for a in alphas_ff)]
    ff_comm = [float(np.var(s) / np.mean(s)) for s in (rng.binomial(A_comm_ss[:295000], a).astype(float) for a in alphas_ff)]
    assert ff_crit[0] < ff_crit[1] < ff_crit[2] and ff_comm[0] < ff_comm[1] < ff_comm[2]
    print(f"  Subsample Fano scaling (alpha=0.01,0.05,0.25): Class I={[round(v,2) for v in ff_crit]}, Class II={[round(v,2) for v in ff_comm]}")

    M_trials = 25000
    L_imp = 20
    eps_pulse = 150.0
    alpha_pert = 0.01
    A_ctrl = np.full(M_trials, int(round(A_bar)), dtype=np.int64)
    A_pert = np.full(M_trials, int(round(A_bar)), dtype=np.int64)
    c_ctrl = rng.normal(0.0, sigma_c, size=M_trials)
    c_pert = rng.normal(0.0, sigma_c, size=M_trials)
    for _ in range(150):
        c_ctrl = lam_c * c_ctrl + rng.normal(0.0, xi_std, size=M_trials)
        c_pert = lam_c * c_pert + rng.normal(0.0, xi_std, size=M_trials)
        A_ctrl = rng.poisson(np.maximum(0.0, m_true * A_ctrl + h_bar + c_ctrl))
        A_pert = rng.poisson(np.maximum(0.0, m_true * A_pert + h_bar + c_pert))
    resp_sub = np.zeros(L_imp)
    for k in range(L_imp):
        c_ctrl = lam_c * c_ctrl + rng.normal(0.0, xi_std, size=M_trials)
        c_pert = lam_c * c_pert + rng.normal(0.0, xi_std, size=M_trials)
        add = eps_pulse if k == 0 else 0.0
        A_ctrl = rng.poisson(np.maximum(0.0, m_true * A_ctrl + h_bar + c_ctrl))
        A_pert = rng.poisson(np.maximum(0.0, m_true * A_pert + h_bar + c_pert + add))
        resp_sub[k] = float(np.mean(rng.binomial(A_pert, alpha_pert) - rng.binomial(A_ctrl, alpha_pert)))
    popt_p, _ = curve_fit(lambda k, amp, m: amp * (m ** k), np.arange(L_imp), resp_sub, p0=[alpha_pert * eps_pulse, 0.75])
    m_pert_hat = float(popt_p[1])
    assert abs(m_pert_hat - m_true) < 0.015
    print(f"  Subsampled perturbation NLS (alpha=0.01): m_pert_hat={m_pert_hat:.4f} (true {m_true:.4f}), amp={popt_p[0]:.4f} (true {alpha_pert*eps_pulse:.4f})")

    var_A_ana = var_int_true + var_ext_true
    f_ext_true = var_ext_true / var_A_ana
    ks = np.arange(1, 45)
    for alpha in [0.01, 0.05, 0.25]:
        A_sub = rng.binomial(A_comm_ss, alpha).astype(np.float64)
        xc = A_sub - np.mean(A_sub)
        v = float(np.dot(xc, xc) / len(xc))
        r = np.array([float(np.dot(xc[:-k], xc[k:]) / ((len(xc) - k) * v)) for k in ks])
        var_sub_ana = alpha ** 2 * var_A_ana + alpha * (1.0 - alpha) * A_bar
        r1_ana = alpha ** 2 * (var_int_true * m_true + cov_ext(1, m_true, lam_c, sigma_c ** 2)) / var_sub_ana
        r10_ana = alpha ** 2 * (var_int_true * (m_true ** 10) + cov_ext(10, m_true, lam_c, sigma_c ** 2)) / var_sub_ana
        assert abs(r[0] - r1_ana) / r1_ana < 0.05
        assert abs(r[9] - r10_ana) / r10_ana < 0.08
        popt_mr, _ = curve_fit(lambda k, b, m: b * (m ** k), ks[9:40], r[9:40], p0=[r[9], 0.98])
        m_naive = float(popt_mr[1])
        assert abs(m_naive - lam_c) < 0.008
        D = r[1:] - m_pert_hat * r[:-1]
        ks_D = np.arange(1, len(D) + 1)
        popt_D, _ = curve_fit(lambda k, a, lc: a * (lc ** k), ks_D[:35], D[:35], p0=[D[0], 0.98])
        lam_hat = float(popt_D[1])
        D1_hat = float(popt_D[0] * lam_hat)
        f_ext_hat = (m_pert_hat * (1.0 + m_pert_hat * lam_hat) * D1_hat) / (
            (1.0 - m_pert_hat ** 2) * lam_hat * (lam_hat * r[0] - D1_hat)
        )
        ratio_hat = f_ext_hat / (1.0 - f_ext_hat)
        assert abs(lam_hat - lam_c) < 0.008
        assert abs(f_ext_hat - f_ext_true) < 0.05
        print(
            f"    alpha={alpha:4.2f} | r1={r[0]:.4f} (ana {r1_ana:.4f}), r10={r[9]:.4f} (ana {r10_ana:.4f}) | "
            f"naive MR={m_naive:.4f} | lam_c={lam_hat:.4f} | f_ext={f_ext_hat:.3f} (true {f_ext_true:.3f}, ratio={ratio_hat:.2f})"
        )

    var_sub_05 = 0.05 ** 2 * var_A_ana + 0.05 * 0.95 * A_bar
    r_ana_05 = np.array([0.05 ** 2 * (var_int_true * (m_true ** k) + cov_ext(k, m_true, lam_c, sigma_c ** 2)) / var_sub_05 for k in ks])
    dm_errs = []
    for dm in (-0.02, 0.02):
        mh = m_true + dm
        D_dm = r_ana_05[1:] - mh * r_ana_05[:-1]
        ks_D = np.arange(1, len(D_dm) + 1)
        p_dm, _ = curve_fit(lambda k, a, lc: a * (lc ** k), ks_D[4:35], D_dm[4:35], p0=[D_dm[4] / (0.985 ** 5), 0.98])
        lc_h = float(p_dm[1])
        d1_h = float(p_dm[0] * lc_h)
        fe_h = (mh * (1.0 + mh * lc_h) * d1_h) / ((1.0 - mh ** 2) * lc_h * (lc_h * r_ana_05[0] - d1_h))
        assert abs(lc_h - lam_c) < 1e-3 and abs(fe_h - f_ext_true) < 2e-3
        dm_errs.append(f"dm={dm:+.2f}: lam_c={lc_h:.5f}, f_ext={fe_h:.4f}")
    print("  m-estimation error sensitivity (lags 5..35): " + " | ".join(dm_errs))

    # ------------------------------------------------------------------------
    # THEOREM 6: Pure-Refractory Positivity/Bound Audit, MILRO Regimes & Window Inversion
    # ------------------------------------------------------------------------
    print("\n[Theorem 6] Pure-Refractory Negative Feedback Audit, Post-Refractory Bound, MILRO & Window Scaling")

    # 6a. Exact 2x2 positivity-negativity dichotomy for pure CT KC (n=5, k=1) & Round-2 Request-1 audit
    print("  [Round-2 Request-1 Audit: Pure Continuous-Time KC (n=5, k=1) Impulse Response G_AA(t)=(e^{J t})_11]")
    # Verify exact positivity thresholds F0_pos(m, 5) and h0_pos(m, 5) where e_r - a_r = 2*sqrt(p0)
    pos_thresh_strs = []
    for mv in [0.72, 0.85, 0.92, 0.98, 1.00]:
        def margin_n5(f0, m_val=mv):
            p0 = f0 / (1.0 - 4.0 * f0)
            ar = 1.0 + p0 - m_val * (1.0 - 5.0 * f0)
            return (1.0 / 3.0) - ar - 2.0 * math.sqrt(p0)
        f0_c = brentq(margin_n5, 1e-12, 0.2 - 1e-8, xtol=1e-14)
        h0_c = float(h_kc(f0_c, mv, 5))
        pos_thresh_strs.append(f"m={mv:.2f}:F0<={f0_c:.5f}(h0<={h0_c:.2e})")
    print("    Exact strict-positivity boundary (n=5, k=1, e_r - a_r >= 2*sqrt(p0)):")
    print("      " + " | ".join(pos_thresh_strs))

    # Reproduce all three Round-2 Request-1 points + Table B & h0=1e-4 checks against closed-form formula
    r1_cases = [
        ("Reviewer pt 1 (m=0.92, h0=0.02)",       0.92, 0.02,                      True),
        ("Reviewer pt 2 (m=0.98, h0=0.05)",       0.98, 0.05,                      True),
        ("Reviewer pt 3 (m=0.72, h0=1.52e-3)",    0.72, 1.52e-3,                   True),
        ("Table B exact (m=0.72, F0=0.005)",      0.72, float(h_kc(0.005,0.72,5)), True),
        ("Table B exact (m=0.85, F0=0.005)",      0.85, float(h_kc(0.005,0.85,5)), False),
        ("Table B exact (m=0.92, F0=0.005)",      0.92, float(h_kc(0.005,0.92,5)), False),
        ("Table B exact (m=0.98, F0=0.005)",      0.98, float(h_kc(0.005,0.98,5)), False),
        ("Low drive     (m=0.72, h0=1e-4)",       0.72, 1e-4,                      False),
        ("Low drive     (m=0.98, h0=1e-4)",       0.98, 1e-4,                      False),
    ]
    for clab, mv, h0v, expect_neg in r1_cases:
        F0v = F0_kc(mv, h0v, 5)
        S0v = 1.0 - 4.0 * F0v
        p0v = F0v / S0v
        ar = 1.0 + p0v - mv * (1.0 - 5.0 * F0v)
        er = 1.0 / 3.0
        reg, t0, gmin, tmin = exact_2x2_negfb_min(ar, p0v, 1.0, er)
        J_p = np.array([[-ar, -p0v], [1.0, -er]])
        if expect_neg:
            assert reg != "STRICTLY_POSITIVE" and gmin < 0.0
            assert abs(float(expm(J_p * t0)[0, 0])) < 1e-12
            assert abs(float(expm(J_p * tmin)[0, 0]) - gmin) < 1e-12
            g30 = float(expm(J_p * 30.0)[0, 0])
            g45 = float(expm(J_p * 45.0)[0, 0])
            assert abs(g45) < 1e-6
            print(f"    {clab:35s} | {reg:11s} | t0={t0:6.3f}, tmin={tmin:6.3f}, min G_AA={gmin:+.5e} | G(30)={g30:+.2e}, G(45)={g45:+.2e}")
        else:
            assert reg == "STRICTLY_POSITIVE"
            g_grid = [float(expm(J_p * t)[0, 0]) for t in np.linspace(0.0, 200.0, 401)]
            assert min(g_grid) > 0.0
            print(f"    {clab:35s} | STRICT_POS  | (e_r-a_r)-2sqrt(p0)={er-ar-2*math.sqrt(p0v):+.5f} >= 0, G_AA(t) > 0 for all t >= 0")

    # Verify universal parameter-free post-refractory bound for k=1 across 756 extreme (n, m, h0) points
    max_ratio_k1 = 0.0
    n_k1_pts = 0
    for n_b in [3, 4, 5, 8, 10, 20, 50]:
        er_b = 1.0 / (n_b - 2.0)
        tauR_b = float(n_b - 2)
        for m_b in [0.0, 0.1, 0.5, 0.72, 0.92, 0.98, 1.0, 1.05, 1.2, 1.5, 2.0, 2.5]:
            for h_b in [1e-6, 1e-5, 1e-4, 1.52e-3, 1e-2, 0.02, 0.05, 0.2, 1.0]:
                n_k1_pts += 1
                F0_b = F0_kc(m_b, h_b, n_b)
                p0_b = F0_b / (1.0 - (n_b - 1.0) * F0_b)
                ar_b = 1.0 + p0_b - m_b * (1.0 - n_b * F0_b)
                assert ar_b > p0_b - 1e-12
                J_b = np.array([[-ar_b, -p0_b], [1.0, -er_b]])
                ts_b = np.linspace(0.5, 20.0 * tauR_b, 160)
                E_b = expm(J_b * (ts_b[1] - ts_b[0]))
                v_b = expm(J_b * ts_b[0])[:, 0]
                for t_b in ts_b:
                    if v_b[0] < 0.0:
                        max_ratio_k1 = max(max_ratio_k1, (-v_b[0]) / ((1.0 + t_b) * math.exp(-0.5 * t_b / tauR_b)))
                    v_b = E_b @ v_b
    assert max_ratio_k1 < 1.0

    # Erlang k >= 2: verify exact Laplace transform, low-n physiological grid (incl. spectral abscissa),
    # AND explicit high-n/supercritical breakdown & Hopf-instability counterexamples!
    def build_erlang_J(k_e, n_b, m_b, h_b):
        tauR_b = float(n_b - 2)
        rate_e = k_e / tauR_b
        F0_b = F0_kc(m_b, h_b, n_b)
        p0_b = F0_b / (1.0 - (n_b - 1.0) * F0_b)
        ar_b = 1.0 + p0_b - m_b * (1.0 - n_b * F0_b)
        J_e = np.zeros((k_e + 1, k_e + 1))
        J_e[0, 0] = -ar_b; J_e[0, 1:] = -p0_b; J_e[1, 0] = 1.0; J_e[1, 1] = -rate_e
        for j in range(2, k_e + 1):
            J_e[j, j - 1] = rate_e; J_e[j, j] = -rate_e
        return J_e, ar_b, p0_b, tauR_b, rate_e

    for k_l, n_l, m_l, h_l in [(1, 5, 0.92, 0.02), (3, 5, 0.98, 0.05), (5, 20, 1.5, 1e-6), (10, 50, 1.2, 1e-6)]:
        J_l, ar_l, p0_l, _, beta_l = build_erlang_J(k_l, n_l, m_l, h_l)
        for s_l in (0.1 + 0.3j, 1.0 + 0.0j):
            g_mat = np.linalg.inv(s_l * np.eye(k_l + 1) - J_l)[0, 0]
            g_ana = 1.0 / (s_l + ar_l + (p0_l / s_l) * (1.0 - (beta_l / (s_l + beta_l)) ** k_l))
            assert abs(g_mat - g_ana) < 1e-13

    erlang_ratios = []
    for k_e in [2, 3, 5]:
        mr_e = 0.0
        max_osc_re_e = -1e9
        for n_b in [3, 5, 10]:
            for m_b in [0.5, 0.72, 0.92, 0.98, 1.0, 1.2, 2.0]:
                for h_b in [1e-4, 1.52e-3, 0.02, 0.05, 0.2]:
                    J_e, _, _, tauR_b, _ = build_erlang_J(k_e, n_b, m_b, h_b)
                    osc_e = [ev for ev in np.linalg.eigvals(J_e) if abs(ev.imag) > 1e-9]
                    if osc_e:
                        max_osc_re_e = max(max_osc_re_e, max(ev.real for ev in osc_e) * tauR_b)
                    ts_b = np.linspace(0.5, 20.0 * tauR_b, 120)
                    E_e = expm(J_e * (ts_b[1] - ts_b[0]))
                    v_e = expm(J_e * ts_b[0])[:, 0]
                    for t_b in ts_b:
                        if v_e[0] < 0.0:
                            mr_e = max(mr_e, (-v_e[0]) / ((1.0 + t_b) * math.exp(-0.5 * t_b / tauR_b)))
                        v_e = E_e @ v_e
        assert mr_e < 1.0 and max_osc_re_e < -0.5
        erlang_ratios.append(f"k={k_e}:{mr_e:.4f}(Re*tauR<={max_osc_re_e:.3f})")
    # Cortical n=5 check up to k=50 across wide (m, h0)
    max_osc_n5 = -1e9
    for k_e in [2, 3, 5, 10, 20, 50]:
        for m_b in [0.0, 0.5, 0.92, 1.0, 1.5, 3.0, 5.0]:
            for h_b in [1e-6, 1e-4, 1e-2, 0.2, 5.0]:
                J_e, _, _, tauR_b, _ = build_erlang_J(k_e, 5, m_b, h_b)
                osc_e = [ev for ev in np.linalg.eigvals(J_e) if abs(ev.imag) > 1e-9]
                if osc_e:
                    max_osc_n5 = max(max_osc_n5, max(ev.real for ev in osc_e) * tauR_b)
    assert max_osc_n5 < -0.5
    print(
        f"    Universal pure-KC neg-excursion bound max(0,-G_AA(t)) < (1+t/tau_a)*exp(-t/(2*tau_R)): "
        f"k=1 max ratio={max_ratio_k1:.4f} ({n_k1_pts} pts) | low-n Erlang " + ", ".join(erlang_ratios)
        + f" | n=5 (k<=50) Re*tauR<={max_osc_n5:.4f}"
    )
    # Explicit Erlang k >= 2 counterexamples outside low-n domain (sharp delay -> weaker damping & Hopf bifurcation)
    erlang_breaks = []
    for k_e, n_b, m_b, h_b in [(2, 50, 1.2, 1e-6), (3, 50, 1.2, 1e-6), (5, 20, 1.5, 1e-6), (10, 50, 1.2, 1e-6), (50, 50, 1.0, 1.0)]:
        J_e, _, _, tauR_b, _ = build_erlang_J(k_e, n_b, m_b, h_b)
        osc_e = [ev for ev in np.linalg.eigvals(J_e) if abs(ev.imag) > 1e-9]
        re_s = max(ev.real for ev in osc_e) * tauR_b
        assert re_s > -0.5
        if k_e == 10:
            assert re_s > 0.0  # Hopf bifurcation!
        erlang_breaks.append(f"k={k_e},n={n_b},m={m_b}:Re*tauR={re_s:+.4f}")
    # Direct time-domain violation check at k=5, n=20, m=1.5, h0=1e-6
    J_k5, _, _, tauR_k5, _ = build_erlang_J(5, 20, 1.5, 1e-6)
    ts_k5 = np.linspace(1.0, 80.0 * tauR_k5, 600)
    E_k5 = expm(J_k5 * (ts_k5[1] - ts_k5[0]))
    v_k5 = expm(J_k5 * ts_k5[0])[:, 0]
    r_k5_max = 0.0
    for t_b in ts_k5:
        if v_k5[0] < 0.0:
            r_k5_max = max(r_k5_max, (-v_k5[0]) / ((1.0 + t_b) * math.exp(-0.5 * t_b / tauR_k5)))
        v_k5 = E_k5 @ v_k5
    assert r_k5_max > 500.0
    print("    Erlang k>=2 breakdown outside low-n domain: " + " | ".join(erlang_breaks) + f" (k=5,n=20,m=1.5 ratio={r_k5_max:.1f}x at <=80*tau_R)")

    # Verify unified 2x2 Dichotomy Lemma across all 5 regimes including negative a (a + e > 0, ae + bd > 0)
    for a_t, b_t, d_t, e_t, exp_reg in [
        (-1.0, 1.0, 2.1,  2.0, "STRICTLY_POSITIVE"),
        (-1.0, 1.0, 2.25, 2.0, "STRICTLY_POSITIVE"),
        (-0.5, 1.0, 1.0,  1.0, "UNDERDAMPED"),
        ( 0.8, 0.09, 1.0, 0.2, "CRITICALLY_DAMPED_NEG"),
        ( 0.8, 0.05, 1.0, 0.2, "OVERDAMPED_NEG"),
    ]:
        reg_t, t0_t, gmin_t, tmin_t = exact_2x2_negfb_min(a_t, b_t, d_t, e_t)
        assert reg_t == exp_reg
        J_t = np.array([[-a_t, -b_t], [d_t, -e_t]])
        if reg_t == "STRICTLY_POSITIVE":
            assert min(float(expm(J_t * t)[0, 0]) for t in np.linspace(0.0, 50.0, 201)) > 0.0
        else:
            assert abs(float(expm(J_t * t0_t)[0, 0])) < 1e-12
            assert abs(float(expm(J_t * tmin_t)[0, 0]) - gmin_t) < 1e-12

    # 6b. 2x2 fast-slow MILRO damping regimes (overdamped, critical, underdamped) + facilitation contrast
    for name, a, b, d, e in [
        ("Overdamped",        0.20, 0.04, 0.02, 0.01),
        ("Critically damped", 0.21, 0.10, 0.10, 0.01),
    ]:
        J2 = np.array([[-a, b], [-d, -e]])
        disc = (a - e) ** 2 - 4.0 * b * d
        if disc > 1e-12:
            l1 = 0.5 * (a + e + math.sqrt(disc))
            l2 = 0.5 * (a + e - math.sqrt(disc))
            t0 = math.log((l1 - e) / (l2 - e)) / (l1 - l2)
        else:
            t0 = 2.0 / (a - e)
        G_t0 = float(expm(J2 * t0)[0, 0])
        G_pre = [float(expm(J2 * t)[0, 0]) for t in np.linspace(0.0, t0 - 0.1, 40)]
        G_post = [float(expm(J2 * t)[0, 0]) for t in np.linspace(t0 + 0.1, 500.0, 200)]
        assert abs(G_t0) < 1e-12 and all(v > 0.0 for v in G_pre) and all(v < 0.0 for v in G_post)
        print(
            f"  2x2 MILRO {name:18s}: unique t0={t0:7.4f}, G(t0)={G_t0:+.2e}, "
            f"min(t>t0)={min(G_post):+.5f}, max(t>t0)={max(G_post):+.2e} < 0 (permanent)"
        )

    a_u, b_u, d_u, e_u = 0.20, 0.15, 0.15, 0.01
    J_u = np.array([[-a_u, b_u], [-d_u, -e_u]])
    w_u = 0.5 * math.sqrt(4.0 * b_u * d_u - (a_u - e_u) ** 2)
    t0_u = math.atan(2.0 * w_u / (a_u - e_u)) / w_u
    half_per = math.pi / w_u
    t_zeros = [t0_u + k * half_per for k in range(4)]
    mid_vals = []
    for k, tk in enumerate(t_zeros):
        assert abs(float(expm(J_u * tk)[0, 0])) < 1e-12
        gm = float(expm(J_u * (tk + 0.5 * half_per))[0, 0])
        assert (gm < 0.0) if (k % 2 == 0) else (gm > 0.0)
        mid_vals.append(gm)
    print(
        f"  2x2 MILRO Underdamped       : omega={w_u:.6f}, pi/omega={half_per:.4f}, "
        f"zeros={[round(z, 4) for z in t_zeros]}"
    )
    print(
        f"                                alternating half-cycle values: "
        + ", ".join(f"({t_zeros[k]:.2f},{t_zeros[k]+half_per:.2f}): {mid_vals[k]:+.4e}" for k in range(4))
    )

    J_fac = np.array([[-0.20, 0.04], [0.02, -0.01]])
    G_fac_min = min(float(expm(J_fac * t)[0, 0]) for t in np.linspace(0.0, 500.0, 501))
    assert G_fac_min > 0.0
    print(f"  2x2 Facilitation (bd<0)     : min G_FF(t)={G_fac_min:+.4e} > 0 (no zero crossing)")

    # 6c. Continuous-time 3x3 MILRO Jacobian vs Universal Pure-Refractory Bound
    n_m = 5; m0_j = 1.2; h0_j = 1e-4; gam_j = 20.0
    F0_j, x0_j = milro_ss(m0_j, h0_j, gam_j, n_m)
    meff_j = m0_j * x0_j
    S0_j = 1.0 - (n_m - 1.0) * F0_j
    p_ss_j = F0_j / S0_j
    one_mp_j = 1.0 - p_ss_j
    b_in_j = S0_j * one_mp_j
    chi_ss_j = 1.0 / (gp_kc(F0_j, n_m) - m0_j / (1.0 + gam_j * F0_j) ** 2)
    print(f"  CT 3x3 MILRO Jacobian (n=5, m0=1.2, gamma=20, h0=1e-4; F0={F0_j:.5f}, meff={meff_j:.4f}, chi_ss={chi_ss_j:.6f}):")
    for taux_val in (50.0, 100.0, 200.0, 500.0, 1000.0):
        J3 = np.array([
            [-p_ss_j + b_in_j * meff_j - 1.0, -p_ss_j, b_in_j * m0_j * F0_j],
            [1.0, -1.0 / (n_m - 2.0), 0.0],
            [-(gam_j / taux_val) * x0_j, 0.0, -(1.0 + gam_j * F0_j) / taux_val],
        ])
        b3 = np.array([b_in_j, 0.0, 0.0])
        chi_lin = float((-np.linalg.solve(J3, b3))[0])
        assert abs(chi_lin - chi_ss_j) < 1e-10
        evals = sorted(np.linalg.eigvals(J3), key=lambda z: -z.real)[:2]
        is_under = abs(evals[0].imag) > 1e-9
        ts = np.arange(0.0, 1000.0, 0.5)
        E_step = expm(J3 * 0.5)
        v = np.array([1.0, 0.0, 0.0])  # Normalized G_AA(t) = (e^{J3 t})_{11}
        G3_norm = np.empty(len(ts))
        for idx in range(len(ts)):
            G3_norm[idx] = v[0]
            v = E_step @ v
        sc = np.where(np.sign(G3_norm[:-1]) * np.sign(G3_norm[1:]) < 0)[0]
        zeros_3 = [float(ts[i] - G3_norm[i] * 0.5 / (G3_norm[i + 1] - G3_norm[i])) for i in sc[:4]]
        im = int(np.argmin(G3_norm))
        tmin_3 = float(ts[im])
        gmin_norm = float(G3_norm[im])
        gmin_inp = b_in_j * gmin_norm
        ub_tmin = (1.0 + tmin_3) * math.exp(-tmin_3 / 6.0)
        ratio_ub = (-gmin_norm) / ub_tmin
        assert ratio_ub > 3.5
        if is_under:
            assert len(zeros_3) >= 2
        else:
            assert len(zeros_3) == 1
        print(
            f"    tau_x={int(taux_val):4d}ms ({'UNDERDAMPED' if is_under else 'OVERDAMPED '}) | "
            f"zeros={[round(z, 2) for z in zeros_3]} | norm_min={gmin_norm:.5f} (inp={gmin_inp:.5f})@{tmin_3:.1f}ms "
            f"| pure-KC UB={ub_tmin:.2e} ({ratio_ub:.1f}x)"
        )

    # 6d. Continuous-time asynchronous window-duration curve Delta(T):
    #     Restricted low-n subcritical/near-critical monotonicity vs Round-2 high-n supercritical counterexample!
    print("  CT asynchronous window-duration curve Delta(T) (n=5, h0=1e-4, tested subcritical/near-critical range):")
    Ts_w = [5, 10, 20, 50, 51, 55, 100, 150, 200, 500, 1000, 2000]
    p72_vals, p92_vals, p98_vals, e3_vals, m_vals = [], [], [], [], []
    for Tw in Ts_w:
        d72, _ = ct_delta(0.72, 1e-4, float(Tw), 5)
        d92, _ = ct_delta(0.92, 1e-4, float(Tw), 5)
        d98, _ = ct_delta(0.98, 1e-4, float(Tw), 5)
        de3, _ = ct_delta(0.98, 1e-4, float(Tw), 5, erlang_k=3)
        dm, _ = ct_milro_delta(1.10, 1e-4, 30.0, 200.0, float(Tw), 5)
        p72_vals.append(d72); p92_vals.append(d92); p98_vals.append(d98); e3_vals.append(de3); m_vals.append(dm)
        print(
            f"    T={Tw:4d}ms | Pure(0.72):{d72:6.3f} | Pure(0.92):{d92:6.3f} | "
            f"Pure(0.98):{d98:6.3f} | Erlang3(0.98):{de3:6.3f} | MILRO:{dm:6.3f} dB"
        )
    assert all(p72_vals[i] < p72_vals[i + 1] for i in range(len(Ts_w) - 1))
    assert all(p92_vals[i] < p92_vals[i + 1] for i in range(len(Ts_w) - 1))
    assert all(p98_vals[i] < p98_vals[i + 1] for i in range(len(Ts_w) - 1))
    assert all(e3_vals[i] < e3_vals[i + 1] for i in range(len(Ts_w) - 1))
    assert m_vals[3] > m_vals[0] and m_vals[3] > m_vals[-1] + 2.9

    # Round-2 Counterexample R2-3: pure CT KC (n=20, m=1.2, h0=1e-4) falls between T/tau_a=30 and 50!
    Ts_n20 = [10, 20, 25, 30, 40, 50, 100, 200, 2000]
    d_n20 = {T: ct_delta(1.2, 1e-4, float(T), 20, rtol=1e-10, atol=1e-12)[0] for T in Ts_n20}
    assert d_n20[25] > d_n20[30] > d_n20[50] and (d_n20[30] - d_n20[50]) > 0.12
    print(
        "  [Round-2 Counterexample: Pure CT KC non-monotonic Delta(T) at large n=20, supercritical m=1.2, h0=1e-4 (tau_R=18 tau_a)]"
    )
    print("    " + ", ".join(f"T={T}:{d_n20[T]:.4f}dB" for T in Ts_n20) + f" (drop 30->50: {d_n20[50]-d_n20[30]:+.4f} dB)")

    # ------------------------------------------------------------------------
    # DIRECT FINITE-N ASYNCHRONOUS STOCHASTIC NETWORK VALIDATION (N=20000, K=10, n=5)
    # ------------------------------------------------------------------------
    print("\n[Stochastic Validation] Direct Finite-N Asynchronous Networks (N=20000, K=10, n=5, dt=0.5ms)")
    N = 20000; K_net = 10; n_st = 5
    rows = np.repeat(np.arange(N, dtype=np.int32), K_net)
    cols = rng.integers(0, N - 1, size=N * K_net, dtype=np.int32)
    cols = np.where(cols >= rows, cols + 1, cols)
    out_nbrs = cols.reshape(N, K_net)
    adj_T = sparse.csr_matrix((np.ones(N * K_net, dtype=np.float32), (cols, rows)), shape=(N, N))

    dt_sub = 0.5
    p_exit = dt_sub
    p_r2s = dt_sub / (n_st - 2.0)

    def step_async_net(st, xv, m_val, h_val, gamma, tau_x, rng_local):
        act = (st == 1); rest = (st == 0); refr = (st == 2)
        act_idx = np.flatnonzero(act); rest_idx = np.flatnonzero(rest); refr_idx = np.flatnonzero(refr)
        one_m_qh = 1.0 - p_exit * (1.0 if h_val > 50.0 else (1.0 - math.exp(-h_val)))
        if gamma > 0.0:
            if act_idx.size == 0:
                p_fire = 1.0 - one_m_qh
            else:
                t_e = np.minimum(0.999999, (m_val / K_net) * xv[act_idx])
                q_e = (p_exit * t_e) / (1.0 - (1.0 - p_exit) * t_e)
                w_act = np.log(np.maximum(1e-12, 1.0 - q_e))
                if act_idx.size < 3500:
                    log_surv = np.bincount(out_nbrs[act_idx].ravel(), weights=np.repeat(w_act, K_net), minlength=N)
                else:
                    w = np.zeros(N, dtype=np.float32)
                    w[act_idx] = w_act
                    log_surv = adj_T @ w
                p_fire = 1.0 - one_m_qh * np.exp(log_surv[rest_idx])
            xv[:] = np.clip(xv + dt_sub * ((1.0 - xv) / tau_x - (gamma / tau_x) * xv * act), 0.0, 1.0)
        else:
            if act_idx.size == 0:
                p_fire = 1.0 - one_m_qh
            else:
                t_e = m_val / K_net
                q_e = (p_exit * t_e) / (1.0 - (1.0 - p_exit) * t_e)
                log_1mq = math.log(max(1e-15, 1.0 - q_e))
                k_act = np.bincount(out_nbrs[act_idx].ravel(), minlength=N) if act_idx.size < 4000 else (adj_T @ act.astype(np.float32))
                p_fire = 1.0 - one_m_qh * np.exp(k_act[rest_idx] * log_1mq)
        fire = rng_local.random(rest_idx.size) < p_fire
        a_exit = rng_local.random(act_idx.size) < p_exit
        r_exit = rng_local.random(refr_idx.size) < p_r2s
        st[act_idx[a_exit]] = 2
        st[refr_idx[r_exit]] = 0
        st[rest_idx[fire]] = 1

    def stoch_delta_async(m_val, h0, T_list_ms, n_trials, gamma=0.0, tau_x=200.0):
        T_max_ms = max(T_list_ms)
        n_steps_max = int(round(T_max_ms / dt_sub))
        T_indices = [int(round(T / dt_sub)) for T in T_list_ms]
        st = np.zeros(N, dtype=np.int8); st[: int(0.01 * N)] = 1
        xv = np.ones(N, dtype=np.float32)
        for _ in range(int(round(600 / dt_sub))):
            step_async_net(st, xv, m_val, h0, gamma, tau_x, rng)
        snaps, f0_samples = [], []
        for _ in range(n_trials):
            for _ in range(int(round(120 / dt_sub))):
                step_async_net(st, xv, m_val, h0, gamma, tau_x, rng)
                f0_samples.append(float(np.count_nonzero(st == 1)) / N)
            snaps.append((st.copy(), xv.copy()))
        F0_est = float(np.mean(f0_samples))

        def eval_I_allT(I_val):
            sums = np.zeros(len(T_indices), dtype=np.float64)
            for st0, x0 in snaps:
                sc = st0.copy(); xc = x0.copy()
                cum = 0.0; ptr = 0
                for step in range(1, n_steps_max + 1):
                    step_async_net(sc, xc, m_val, h0 + I_val, gamma, tau_x, rng)
                    cum += float(np.count_nonzero(sc == 1)) / N
                    while ptr < len(T_indices) and step == T_indices[ptr]:
                        sums[ptr] += cum / step
                        ptr += 1
            return sums / n_trials

        Fmax_arr = eval_I_allT(1e4)
        I_grid = np.array([1e-4, 3e-4, 8e-4, 2e-3, 5e-3, 1.2e-2, 3e-2, 8e-2, 0.25, 0.6, 1.2, 2.5, 5.0, 12.0])
        F_mat = np.array([eval_I_allT(float(Iv)) for Iv in I_grid])
        logI = np.log10(I_grid)
        out = {}
        for j, T_ms in enumerate(T_list_ms):
            Fm = float(Fmax_arr[j]); Fc = F_mat[:, j]
            F10 = F0_est + 0.1 * (Fm - F0_est)
            F90 = F0_est + 0.9 * (Fm - F0_est)
            assert Fc[0] < F10 < F90 < Fc[-1], f"Bracket failed at T={T_ms}"
            out[T_ms] = (10.0 * (float(np.interp(F90, Fc, logI)) - float(np.interp(F10, Fc, logI))), F0_est, Fm)
        return out

    # S1: Fixed-F0 continuation across m = 0.72, 0.92, 0.98, 1.00, 1.03 (target F0 = 0.008)
    s1_Ds = []
    for mv in [0.72, 0.92, 0.98, 1.00, 1.03]:
        h0v = max(1e-7, float(h_kc_finiteK(0.008, mv, 5, K_net)))
        Dv, f0v, _ = stoch_delta_async(mv, h0v, [150], n_trials=5)[150]
        s1_Ds.append(Dv)
        assert abs(f0v - 0.008) < 0.0020, f"F0 mismatch at m={mv}: {f0v}"
        print(f"  [S1 Async Fixed-F0] m={mv:.2f} (h0={h0v:.2e}) | F0={f0v:.5f} | Delta={Dv:.2f} dB")
    assert all(s1_Ds[i] < s1_Ds[i + 1] for i in range(len(s1_Ds) - 1))

    # S2: Arousal contrast (baseline 5Hz -> 12Hz): m=0.72->1.00 INCREASES, m=0.98->1.00 DECREASES
    D72_lo, f72, _ = stoch_delta_async(0.72, float(h_kc_finiteK(0.005, 0.72, 5, K_net)), [150], n_trials=4)[150]
    D98_lo, f98, _ = stoch_delta_async(0.98, float(h_kc_finiteK(0.005, 0.98, 5, K_net)), [150], n_trials=4)[150]
    D100_hi, f100, _ = stoch_delta_async(1.00, float(h_kc_finiteK(0.012, 1.00, 5, K_net)), [150], n_trials=4)[150]
    assert D100_hi > D72_lo + 1.5 and D100_hi < D98_lo - 0.4
    print(f"  [S2 Async Arousal Contrast] m=0.72 (F0={f72:.5f}): {D72_lo:.2f} dB -> m=1.00 (F0={f100:.5f}): {D100_hi:.2f} dB ({D100_hi-D72_lo:+.2f} dB)")
    print(f"                              m=0.98 (F0={f98:.5f}): {D98_lo:.2f} dB -> m=1.00 (F0={f100:.5f}): {D100_hi:.2f} dB ({D100_hi-D98_lo:+.2f} dB)")

    # S3: Pure async window monotonicity (tested low-n subcritical m=0.98) vs per-neuron async MILRO inversion
    pure_s3 = stoch_delta_async(0.98, 1e-4, [50, 51, 55, 400], n_trials=4)
    milro_s3 = stoch_delta_async(1.15, 1e-4, [50, 55, 400], n_trials=4, gamma=30.0, tau_x=200.0)
    assert pure_s3[50][0] < pure_s3[51][0] < pure_s3[55][0] < pure_s3[400][0]
    assert milro_s3[400][0] < milro_s3[50][0] - 1.5
    print(
        "  [S3 Async Window Scaling] Pure KC (m=0.98): "
        + ", ".join(f"T={T}ms:{pure_s3[T][0]:.2f}dB" for T in [50, 51, 55, 400])
    )
    print(
        "                            Async MILRO:      "
        + ", ".join(f"T={T}ms:{milro_s3[T][0]:.2f}dB" for T in [50, 55, 400])
        + f" (change 50->400ms={milro_s3[400][0]-milro_s3[50][0]:+.2f} dB)"
    )

    # S4: Per-neuron async MILRO subsampled impulse response vs universal pure-KC post-refractory ceiling
    st_m = np.zeros(N, dtype=np.int8); st_m[: int(0.02 * N)] = 1
    x_m = np.ones(N, dtype=np.float32)
    for _ in range(int(round(600 / dt_sub))):
        step_async_net(st_m, x_m, 1.20, 1e-4, 20.0, 200.0, rng)
    sub_idx = rng.choice(N, size=int(0.05 * N), replace=False)
    M_imp = 50; n_post = int(round(130 / dt_sub)); eps_m = 0.04
    G_full = np.zeros(n_post); G_sub = np.zeros(n_post)
    for _ in range(M_imp):
        for _ in range(int(round(20 / dt_sub))):
            step_async_net(st_m, x_m, 1.20, 1e-4, 20.0, 200.0, rng)
        stc, xc = st_m.copy(), x_m.copy()
        stp, xp = st_m.copy(), x_m.copy()
        for step in range(n_post):
            hp = 1e-4 + eps_m if step < int(round(1.0 / dt_sub)) else 1e-4
            step_async_net(stc, xc, 1.20, 1e-4, 20.0, 200.0, rng)
            step_async_net(stp, xp, 1.20, hp, 20.0, 200.0, rng)
            G_full[step] += (float(np.count_nonzero(stp == 1)) - float(np.count_nonzero(stc == 1))) / (N * eps_m)
            G_sub[step] += (float(np.count_nonzero(stp[sub_idx] == 1)) - float(np.count_nonzero(stc[sub_idx] == 1))) / (sub_idx.size * eps_m)
    G_full /= M_imp; G_sub /= M_imp
    i45, i100 = int(round(45 / dt_sub)), int(round(100 / dt_sub))
    mu_full = float(np.mean(G_full[i45:i100]))
    mu_sub = float(np.mean(G_sub[i45:i100]))
    pk_full = float(np.max(G_full[:6]))
    pk_sub = float(np.max(G_sub[:6]))
    avg_ub_45_100 = quad(lambda t: (1.0 + t) * math.exp(-t / 6.0), 45.0, 100.0)[0] / 55.0
    norm_full = -mu_full / pk_full
    norm_sub = -mu_sub / pk_sub
    assert pk_full > 0.6 and mu_full < -0.02 and mu_sub < -0.02
    assert norm_full > 10.0 * avg_ub_45_100 and norm_sub > 10.0 * avg_ub_45_100
    print(
        f"  [S4 Async MILRO Impulse] Full N: peak={pk_full:.3f}, mean(45..100ms)={mu_full:+.4f} "
        f"(norm {-norm_full:+.4f}, {norm_full/avg_ub_45_100:.1f}x pure-KC UB={avg_ub_45_100:.4e})"
    )
    print(
        f"                           Sub 5%: peak={pk_sub:.3f}, mean(45..100ms)={mu_sub:+.4f} "
        f"(norm {-norm_sub:+.4f}, {norm_sub/avg_ub_45_100:.1f}x pure-KC UB)"
    )

    elapsed = time.perf_counter() - t_start
    print("\n" + "=" * 80)
    print(f"ALL ASSERTIONS PASSED (exit 0). Total runtime: {elapsed:.2f} s")
    print("=" * 80)


if __name__ == "__main__":
    main()
