#!/usr/bin/env python3
"""
Verification script for PC-001164:
"Does proximity to criticality increase the dynamic range of awake visual cortex?"

Reproduces every analytical identity, model-illustration parameter sweep (spanning
m in {0.72, 0.85, 0.90, 0.92, 0.95, 0.98, 0.995, 1.00}, including the ~72% recurrent
fraction benchmark for awake mouse V1 layer 4 cited in Wilting & Priesemann 2019 /
Reinhold et al. 2015), discrete-synchronous artifact audit (reproducing all three
Issue #11643 reviewer counterexamples), continuous-time asynchronous restatement
(Theorems 4 and 6), subsampled common-input annihilation filter (Theorem 5 at
m_true = 0.72, lambda_c = 0.985), three-regime MILRO impulse-response sign-change
structure (Theorem 6, explicitly distinguishing overdamped/critical permanent sign
change from underdamped repeated oscillations), and direct finite-N asynchronous
stochastic network simulations (N = 20,000, K = 10, n = 5).

Dependencies: Python 3 standard library, numpy, scipy only (no network access).
Deterministic RNG seed (2026) throughout; runtime < 3 min.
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
        a = n * (n - 1.0)
        b = -(2.0 * n - 1.0)
        c = 1.0 - 1.0 / m
        lo = (-b - math.sqrt(max(0.0, b * b - 4.0 * a * c))) / (2.0 * a)
    if h0 == 0.0:
        if m <= 1.0 + 1e-11:
            return 0.0
        if h_kc(lo, m, n) >= 0.0:
            return lo
        return brentq(lambda F: h_kc(F, m, n), lo, hi, xtol=1e-14)
    return brentq(lambda F: h_kc(F, m, n) - h0, lo, hi, xtol=1e-14)


def delta_kc_steady(m, h0, n, x1=0.1, x2=0.9):
    F0 = F0_kc(m, h0, n)
    Fmax = 1.0 / n
    F1 = F0 + x1 * (Fmax - F0)
    F2 = F0 + x2 * (Fmax - F0)
    I1 = h_kc(F1, m, n) - h0
    I2 = h_kc(F2, m, n) - h0
    return 10.0 * math.log10(I2 / I1), F0, I1, I2


def dDelta_dm_kc_h0(m, h0, n, x1=0.1, x2=0.9):
    """Analytic partial_m Delta(m; h0) at fixed h0 > 0."""
    F0 = F0_kc(m, h0, n)
    Fmax = 1.0 / n
    F1 = F0 + x1 * (Fmax - F0)
    F2 = F0 + x2 * (Fmax - F0)
    I1 = h_kc(F1, m, n) - h0
    I2 = h_kc(F2, m, n) - h0
    dF0 = F0 / (gp_kc(F0, n) - m)
    dI1 = (gp_kc(F1, n) - m) * (1.0 - x1) * dF0 - F1
    dI2 = (gp_kc(F2, n) - m) * (1.0 - x2) * dF0 - F2
    return (10.0 / math.log(10.0)) * (dI2 / I2 - dI1 / I1)


def delta_kc_fixed_F0(m, F0, n, x1=0.1, x2=0.9):
    Fmax = 1.0 / n
    F1 = F0 + x1 * (Fmax - F0)
    F2 = F0 + x2 * (Fmax - F0)
    g1_bar = (g_kc(F1, n) - g_kc(F0, n)) / (F1 - F0)
    g2_bar = (g_kc(F2, n) - g_kc(F0, n)) / (F2 - F0)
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

def ct_kc_mean(I, m, h0, T, n, T_stim=None, erlang_k=1, F0_cached=None):
    """Continuous-time asynchronous n-state KC ODE with augmented integral state."""
    if T_stim is None:
        T_stim = T
    F0 = F0_kc(m, h0, n) if F0_cached is None else F0_cached

    if n == 2:
        def run_seg(y0, t_len, I_val):
            if t_len <= 0.0:
                return y0
            def rhs(t, y):
                a = y[0]
                x = h0 + I_val + m * a
                p = 1.0 if x > 50.0 else (1.0 - math.exp(-x))
                return [(1.0 - a) * p - a, a]
            sol = solve_ivp(rhs, [0.0, t_len], y0, method="RK45", rtol=1e-8, atol=1e-10)
            return sol.y[:, -1]
        y_init = [F0, 0.0]
    else:
        tau_R = n - 2.0
        rate_R = erlang_k / tau_R
        def run_seg(y0, t_len, I_val):
            if t_len <= 0.0:
                return y0
            if erlang_k == 1:
                def rhs(t, y):
                    a, r = y[0], y[1]
                    x = h0 + I_val + m * a
                    p = 1.0 if x > 50.0 else (1.0 - math.exp(-x))
                    s = max(0.0, 1.0 - a - r)
                    return [s * p - a, a - rate_R * r, a]
            else:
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
            sol = solve_ivp(rhs, [0.0, t_len], y0, method="RK45", rtol=1e-8, atol=1e-10)
            return sol.y[:, -1]
        y_init = [F0] + [((n - 2.0) / erlang_k) * F0] * erlang_k + [0.0]

    if T_stim < T:
        y1 = run_seg(y_init, T_stim, I)
        y2 = run_seg(y1, T - T_stim, 0.0)
        return float(y2[-1] / T), F0
    y1 = run_seg(y_init, T, I)
    return float(y1[-1] / T), F0


def ct_delta(m, h0, T, n, T_stim=None, erlang_k=1):
    F0 = F0_kc(m, h0, n)
    Fm, _ = ct_kc_mean(1e6, m, h0, T, n, T_stim, erlang_k, F0)
    F1, F2 = F0 + 0.1 * (Fm - F0), F0 + 0.9 * (Fm - F0)
    z1 = brentq(lambda z: ct_kc_mean(math.exp(z), m, h0, T, n, T_stim, erlang_k, F0)[0] - F1, -35.0, 15.0, xtol=1e-8)
    z2 = brentq(lambda z: ct_kc_mean(math.exp(z), m, h0, T, n, T_stim, erlang_k, F0)[0] - F2, -35.0, 15.0, xtol=1e-8)
    return 10.0 * (z2 - z1) / math.log(10.0), Fm


def find_mstar_ct(h0, T, n, T_stim=None, m_lo=0.95, m_hi=1.08):
    ms = np.linspace(m_lo, m_hi, 11)
    ds = [ct_delta(float(m), h0, T, n, T_stim)[0] for m in ms]
    i = int(np.argmax(ds))
    a = float(ms[max(0, i - 1)])
    b = float(ms[min(len(ms) - 1, i + 1)])
    res = minimize_scalar(
        lambda m: -ct_delta(float(m), h0, T, n, T_stim)[0],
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
    if lo == 0.0 and h_ss(0.0) >= h0:
        F0 = 0.0
    else:
        F0 = brentq(lambda F: h_ss(F) - h0, lo, 1.0 / n - 1e-12, xtol=1e-14)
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


def main():
    t_start = time.perf_counter()
    print("=" * 80)
    print("PC-001164 VERIFICATION SUITE (REVISED)")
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
        m_max = g_kc(F0, n) / F0
        assert m_max > 1.0 and gp_kc(F0, n) > m_max
        D_1_F0, _ = delta_kc_fixed_F0(1.0, F0, n)
        D_mmax_F0, _ = delta_kc_fixed_F0(m_max, F0, n)
        ms_grid = np.linspace(0.0, m_max, 200)
        Ds_grid = [delta_kc_fixed_F0(float(mv), F0, n)[0] for mv in ms_grid]
        assert np.all(np.diff(Ds_grid) > 0.0)
        # Verify multiplicative input-gain invariance (I -> gamma * I)
        F1 = F0 + 0.1 * (Fmax - F0)
        F2 = F0 + 0.9 * (Fmax - F0)
        g1_bar = (g_kc(F1, n) - g_kc(F0, n)) / (F1 - F0)
        print(f"\n  Model Illustration: {label} (F0={F0:.4f}, m_max={m_max:.5f}, D(1|F0)={D_1_F0:.3f} dB, D(m_max|F0)={D_mmax_F0:.3f} dB)")
        for m_val in m_sweep:
            D_m_F0, R_m = delta_kc_fixed_F0(m_val, F0, n)
            ub = 10.0 * math.log10(1.0 + (1.0 - m_val) / (g1_bar - 1.0))
            assert (D_1_F0 - D_m_F0) < ub
            h0 = g_kc(F0, n) - m_val * F0
            D_chk, F0_chk, I1, I2 = delta_kc_steady(m_val, h0, n)
            assert abs(D_chk - D_m_F0) < 1e-11 and abs(F0_chk - F0) < 1e-12
            # Multiplicative gain invariance check: scaling I by gamma=3.7 leaves I2/I1 invariant
            assert abs((I2 / 3.7) / (I1 / 3.7) - R_m) / R_m < 1e-11
            # Fixed-h0 gain from m_val -> 1.0 holding this h0 fixed
            D_h0_1, F0_at_1, _, _ = delta_kc_steady(1.0, h0, n)
            # Theorem 3: exact ensemble identity + local slope + exact nonlinear reversal delta_r0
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
            q_direct = (((gp_kc(F, n) - 1.0) / (2.0 * n - 1.0)) * (1.0 - y) - F) / (g_kc(F, n) - F)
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
        I1c, I2c = g_kc(F1, n) - F1, g_kc(F2, n) - F2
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
                print(f"    h0={h0:.0e} | m*={m_star:.8f} | (1-m*)/sqrt(h0)={ratio:.5f} (C_n={C_n:.5f}) | collapse err={max_rel:.3%}")
            else:
                print(
                    f"    h0={h0:.0e} | F0(1)/Fmax={F0_1*n:.4f} | m*={m_star:.6f} | "
                    f"D(0.72)={D_072:.4f} D(0.92)={D_092:.4f} D(0.98)={D_098:.4f} D(1)={D_1:.4f} D(m*)={D_star:.4f} | "
                    f"D(1)-D(0.72)={D_1-D_072:+.4f}, D(1)-D(0.98)={D_1-D_098:+.4f} dB"
                )

    # Finite-K KC sweep (K = 5, 10, 20, 50; n = 5, h0 = 1e-3)
    k_sweep_str = []
    for K in [5, 10, 20, 50]:
        n = 5
        def dD_dm_K(m, h0=1e-3, K_val=K):
            Fs = np.linspace(1e-12, 1.0 / n - 1e-7, 2000)
            hs = h_kc_finiteK(Fs, m, n, K_val)
            lo = float(Fs[int(np.argmin(hs))]) if np.min(hs) < h0 else 0.0
            F0 = brentq(lambda F: h_kc_finiteK(F, m, n, K_val) - h0, lo, 1.0 / n - 1e-12)
            F1, F2 = F0 + 0.1 * (0.2 - F0), F0 + 0.9 * (0.2 - F0)
            I1, I2 = h_kc_finiteK(F1, m, n, K_val) - h0, h_kc_finiteK(F2, m, n, K_val) - h0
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

    # Trichotomy: Exponential (n=1) m*(h0)=1 and Hyperbolic m*(h0)=1+h0/Fmax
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
    # THEOREM 4: Discrete-Synchronous Artifact Audit + Continuous-Time Restatement
    # ------------------------------------------------------------------------
    print("\n[Theorem 4] Fixed-Window Readout: Discrete-Synchronous Artifact Audit & Continuous-Time Restatement")

    # 4a. Closed-form linearized susceptibilities (both discrete and continuous time)
    for T in [10, 20, 50, 100]:
        for m in [0.95, 0.98, 1.0, 1.02]:
            # Discrete
            sum_val = float(np.mean([(1.0 - m ** t) / (1.0 - m) if m != 1.0 else float(t) for t in range(1, T + 1)]))
            f_disc = (T + 1.0) / 2.0 if m == 1.0 else (1.0 / (1.0 - m)) * (1.0 - m * (1.0 - m ** T) / (T * (1.0 - m)))
            assert abs(sum_val - f_disc) < 1e-12
            # Continuous-time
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

    # 4b. Discrete-synchronous artifact audit (reproducing ALL reviewer counterexamples)
    print("  [Audit of withdrawn discrete-synchronous claims]")
    h0_m098_n2 = g_kc(0.02, 2) - 0.98 * 0.02
    # Exact sawtooth saturation identity Fmax_sync(T) = F0 + ceil(T/n)/T * (1 - n*F0)
    F0_chk_s = F0_kc(0.98, 1e-4, 5)
    for T_s in [50, 51, 52, 55, 56, 100, 101]:
        fm_num = mean_rate_window_kc_sync(1e6, 0.98, 1e-4, T_s, 5, F0_cached=F0_chk_s)
        fm_ana = F0_chk_s + (math.ceil(T_s / 5.0) / T_s) * (1.0 - 5.0 * F0_chk_s)
        assert abs(fm_num - fm_ana) < 1e-12
    # Counterexample 1: n=2 alternates SUPER / SUB / SUPER / SUB at T=10, 11, 12, 13 bins
    m_sync_n2 = {}
    for Tb in [10, 11, 12, 13]:
        ms_v, dv = find_mstar_window_kc_sync(h0_m098_n2, Tb, 2, m_lo=0.95, m_hi=1.05)
        m_sync_n2[Tb] = ms_v
    assert m_sync_n2[10] > 1.0 and m_sync_n2[11] < 1.0 and m_sync_n2[12] > 1.0 and m_sync_n2[13] < 1.0
    print(
        f"    Counterexample 1 (sync n=2, h0={h0_m098_n2:.3e}): "
        + ", ".join(f"T={Tb}:{m_sync_n2[Tb]:.5f}({'SUPER' if m_sync_n2[Tb]>1 else 'SUB'})" for Tb in [10, 11, 12, 13])
    )
    # Counterexample 2: brief flash (20/100 -> 1.01298 SUPER vs 21/101 -> 0.98960 SUB)
    ms_fl20, _ = find_mstar_window_kc_sync(1e-4, 100, 5, T_stim=20, m_lo=0.95, m_hi=1.06)
    ms_fl21, _ = find_mstar_window_kc_sync(1e-4, 101, 5, T_stim=21, m_lo=0.95, m_hi=1.06)
    assert ms_fl20 > 1.01 and ms_fl21 < 0.995
    print(f"    Counterexample 2 (sync n=5 flash, h0=1e-4): (20/100) m*={ms_fl20:.5f} (SUPER) vs (21/101) m*={ms_fl21:.5f} (SUB)")
    # Counterexample 3: pure sync KC (n=5, m=0.98, h0=1e-4) drops from T=51 (25.125 dB) to T=55 (23.264 dB)
    D_s50, fm_s50 = delta_window_kc_sync(0.98, 1e-4, 50, 5)
    D_s51, fm_s51 = delta_window_kc_sync(0.98, 1e-4, 51, 5)
    D_s55, fm_s55 = delta_window_kc_sync(0.98, 1e-4, 55, 5)
    assert D_s51 > D_s55 + 1.8
    print(
        f"    Counterexample 3 (pure sync n=5, m=0.98, h0=1e-4): "
        f"T=50:{D_s50:.3f}dB(Fm={fm_s50:.5f}), T=51:{D_s51:.3f}dB(Fm={fm_s51:.5f}), T=55:{D_s55:.3f}dB(Fm={fm_s55:.5f})"
    )

    # 4c. Continuous-time asynchronous KC restatement (unrestricted T > 0!)
    print("  [Restated Continuous-Time Asynchronous KC: unrestricted T > 0]")
    # Verify smooth monotonic decrease of m*(T) across consecutive T = 10, 11, 12, 13, 14, 15, 16 (n=2, tau_a=4ms)
    n2_ct_Ts = [5, 10, 11, 12, 13, 14, 15, 16, 20, 50, 100]
    n2_ct_ms = []
    for Tb in n2_ct_Ts:
        mv, dv = find_mstar_ct(h0_m098_n2, float(Tb), 2, m_lo=0.96, m_hi=1.04)
        n2_ct_ms.append(mv)
    assert all(n2_ct_ms[i] > n2_ct_ms[i + 1] for i in range(len(n2_ct_ms) - 1)), "CT n=2 m*(T) must strictly decrease"
    print(
        "    CT n=2 (h0=1.019e-3) consecutive T=10..16 tau_a: "
        + ", ".join(f"{T}:{m:.5f}" for T, m in zip(n2_ct_Ts[1:8], n2_ct_ms[1:8]))
    )

    # Exact smooth crossover T_cross where dDelta/dm|_{m=1} = 0 (unrestricted continuous T)
    h0_m072_n2 = g_kc(0.02, 2) - 0.72 * 0.02
    h0_m092_n5 = g_kc(0.005, 5) - 0.92 * 0.005
    ct_cross_cases = [
        ("CT n=2, tau_a=4ms, h0=1.019e-3 (r0=5Hz @ m=0.98)", 2, 4.0, h0_m098_n2),
        ("CT n=2, tau_a=4ms, h0=6.219e-3 (r0=5Hz @ m=0.72)", 2, 4.0, h0_m072_n2),
        ("CT n=5, tau_a=1ms, h0=1.000e-3",                   5, 1.0, 1e-3),
        ("CT n=5, tau_a=1ms, h0=5.151e-4 (r0=5Hz @ m=0.92)", 5, 1.0, h0_m092_n5),
        ("CT n=5, tau_a=1ms, h0=1.000e-4",                   5, 1.0, 1e-4),
    ]
    for clab, cn, cdt, ch0 in ct_cross_cases:
        def sl1(Tv):
            eps = 1e-4
            return (ct_delta(1.0 + eps, ch0, Tv, cn)[0] - ct_delta(1.0 - eps, ch0, Tv, cn)[0]) / (2.0 * eps)
        Tc = brentq(sl1, 2.0, 300.0, xtol=1e-3)
        assert sl1(Tc - 1.0) > 0.0 and sl1(Tc + 1.0) < 0.0
        print(f"    {clab}: T_cross = {Tc:.3f} tau_a ({Tc*cdt:.2f} ms)")

    # CT n=5 consecutive T=50, 51, 55, 100, 150, 300 ms at h0=1e-3
    n5_ct_Ts = [10, 50, 51, 55, 100, 150, 300]
    n5_ct_ms = []
    for T_ms in n5_ct_Ts:
        mv, dv = find_mstar_ct(1e-3, float(T_ms), 5, m_lo=0.97, m_hi=1.06)
        n5_ct_ms.append(mv)
    assert all(n5_ct_ms[i] > n5_ct_ms[i + 1] for i in range(len(n5_ct_ms) - 1))
    print(
        "    CT n=5 (tau_a=1ms, h0=1e-3) step m*(T): "
        + ", ".join(f"T={T}ms:{m:.5f}" for T, m in zip(n5_ct_Ts, n5_ct_ms))
    )

    # CT n=5 brief flash (20/100 and 21/101): BOTH strictly subcritical!
    ms_ct_fl20, d_ct_fl20 = find_mstar_ct(1e-4, 100.0, 5, T_stim=20.0, m_lo=0.98, m_hi=1.02)
    ms_ct_fl21, d_ct_fl21 = find_mstar_ct(1e-4, 101.0, 5, T_stim=21.0, m_lo=0.98, m_hi=1.02)
    assert ms_ct_fl20 < 1.0 and ms_ct_fl21 < 1.0
    print(
        f"    CT n=5 brief flash (h0=1e-4): (20/100ms) m*={ms_ct_fl20:.5f} (SUB, D*={d_ct_fl20:.3f}dB); "
        f"(21/101ms) m*={ms_ct_fl21:.5f} (SUB, D*={d_ct_fl21:.3f}dB) [withdrawing sync 1.01298 shift]"
    )

    # ------------------------------------------------------------------------
    # THEOREM 5: Subsampled MR Common-Input Confound & Annihilation Filter (m_true=0.72)
    # ------------------------------------------------------------------------
    print("\n[Theorem 5] Subsampled MR Confound & Annihilation Filter (m_true=0.72, lam_c=0.985)")
    rng = np.random.default_rng(2026)
    m_true = 0.72
    lam_c = 0.985
    A_bar = 333.3333333333
    h_bar = A_bar * (1.0 - m_true)  # 93.3333 -> matched mean A_bar = 333.33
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

    # Matched-mean Class I (m=0.985, h_bar=5.0, sigma_c=0)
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

    # Trial-averaged subsampled impulse perturbation (alpha=0.01, eps=150, M=25000)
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
    # THEOREM 6: Three-Regime MILRO Impulse Response & CT Window Inversion
    # ------------------------------------------------------------------------
    print("\n[Theorem 6] MILRO Impulse-Response Damping Regimes & CT Window-Duration Inversion")
    # 6a. Overdamped & critically damped: UNIQUE zero crossing + strictly negative for ALL t > t0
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

    # 6b. Underdamped: infinite sequence of zero crossings t_k = t0 + k*pi/omega (repeated sign changes!)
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

    # 6c. Positive slow feedback contrast (facilitation, bd < 0): strictly positive everywhere
    J_fac = np.array([[-0.20, 0.04], [0.02, -0.01]])
    G_fac_min = min(float(expm(J_fac * t)[0, 0]) for t in np.linspace(0.0, 500.0, 501))
    assert G_fac_min > 0.0
    print(f"  2x2 Facilitation (bd<0)     : min G_FF(t)={G_fac_min:+.4e} > 0 (no zero crossing)")

    # 6d. Continuous-time 3x3 MILRO Jacobian across tau_x in {50, 100, 200, 500, 1000} ms
    n_m = 5; m0_j = 1.2; h0_j = 1e-4; gam_j = 20.0
    F0_j, x0_j = milro_ss(m0_j, h0_j, gam_j, n_m)
    meff_j = m0_j * x0_j
    S0_j = 1.0 - (n_m - 1.0) * F0_j
    p_ss_j = F0_j / S0_j
    one_mp_j = 1.0 - p_ss_j
    chi_ss_j = 1.0 / (gp_kc(F0_j, n_m) - m0_j / (1.0 + gam_j * F0_j) ** 2)
    print(f"  CT 3x3 MILRO Jacobian (n=5, m0=1.2, gamma=20, h0=1e-4; F0={F0_j:.5f}, meff={meff_j:.4f}, chi_ss={chi_ss_j:.6f}):")
    for taux_val in (50.0, 100.0, 200.0, 500.0, 1000.0):
        J3 = np.array([
            [-p_ss_j + S0_j * one_mp_j * meff_j - 1.0, -p_ss_j, S0_j * one_mp_j * m0_j * F0_j],
            [1.0, -1.0 / (n_m - 2.0), 0.0],
            [-(gam_j / taux_val) * x0_j, 0.0, -(1.0 + gam_j * F0_j) / taux_val],
        ])
        b3 = np.array([S0_j * one_mp_j, 0.0, 0.0])
        chi_lin = float((-np.linalg.solve(J3, b3))[0])
        assert abs(chi_lin - chi_ss_j) < 1e-10
        evals = sorted(np.linalg.eigvals(J3), key=lambda z: -z.real)[:2]
        is_under = abs(evals[0].imag) > 1e-9
        ts = np.arange(0.0, 1000.0, 0.5)
        E_step = expm(J3 * 0.5)
        v = b3.copy()
        G3 = np.empty(len(ts))
        for idx in range(len(ts)):
            G3[idx] = v[0]
            v = E_step @ v
        sc = np.where(np.sign(G3[:-1]) * np.sign(G3[1:]) < 0)[0]
        zeros_3 = [float(ts[i] - G3[i] * 0.5 / (G3[i + 1] - G3[i])) for i in sc[:4]]
        im = int(np.argmin(G3))
        if is_under:
            assert len(zeros_3) >= 2
        else:
            assert len(zeros_3) == 1
        print(
            f"    tau_x={int(taux_val):4d}ms ({'UNDERDAMPED' if is_under else 'OVERDAMPED '}) | "
            f"zeros(ms)={[round(z, 2) for z in zeros_3]} | min={G3[im]:.5f}@{ts[im]:.1f}ms"
        )

    # 6e. Continuous-time asynchronous window-duration curve Delta(T) (n=5, h0=1e-4)
    print("  CT asynchronous window-duration curve Delta(T) (n=5, h0=1e-4, unrestricted T):")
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
                # Exact edge transmissibility T_edge = (m_val/K) * x_j over Geom(p_exit) active duration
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
        h0v = max(1e-7, h_kc_finiteK(0.008, mv, 5, K_net))
        Dv, f0v, _ = stoch_delta_async(mv, h0v, [150], n_trials=5)[150]
        s1_Ds.append(Dv)
        assert abs(f0v - 0.008) < 0.0020, f"F0 mismatch at m={mv}: {f0v}"
        print(f"  [S1 Async Fixed-F0] m={mv:.2f} (h0={h0v:.2e}) | F0={f0v:.5f} | Delta={Dv:.2f} dB")
    assert all(s1_Ds[i] < s1_Ds[i + 1] for i in range(len(s1_Ds) - 1))

    # S2: Arousal contrast (baseline 5Hz -> 12Hz): m=0.72->1.00 INCREASES, m=0.98->1.00 DECREASES
    D72_lo, f72, _ = stoch_delta_async(0.72, h_kc_finiteK(0.005, 0.72, 5, K_net), [150], n_trials=4)[150]
    D98_lo, f98, _ = stoch_delta_async(0.98, h_kc_finiteK(0.005, 0.98, 5, K_net), [150], n_trials=4)[150]
    D100_hi, f100, _ = stoch_delta_async(1.00, h_kc_finiteK(0.012, 1.00, 5, K_net), [150], n_trials=4)[150]
    assert D100_hi > D72_lo + 1.5 and D100_hi < D98_lo - 0.4
    print(f"  [S2 Async Arousal Contrast] m=0.72 (F0={f72:.5f}): {D72_lo:.2f} dB -> m=1.00 (F0={f100:.5f}): {D100_hi:.2f} dB ({D100_hi-D72_lo:+.2f} dB)")
    print(f"                              m=0.98 (F0={f98:.5f}): {D98_lo:.2f} dB -> m=1.00 (F0={f100:.5f}): {D100_hi:.2f} dB ({D100_hi-D98_lo:+.2f} dB)")

    # S3: Pure async window monotonicity (incl. T=50, 51, 55, 400ms) vs per-neuron async MILRO inversion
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

    # S4: Per-neuron async MILRO subsampled impulse response negative excursion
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
    assert pk_full > 0.6 and mu_full < -0.02 and mu_sub < -0.02
    print(f"  [S4 Async MILRO Impulse] Full N: peak={pk_full:.3f}, mean(45..100ms)={mu_full:+.4f} | Sub 5%: peak={pk_sub:.3f}, mean(45..100ms)={mu_sub:+.4f}")

    elapsed = time.perf_counter() - t_start
    print("\n" + "=" * 80)
    print(f"ALL ASSERTIONS PASSED (exit 0). Total runtime: {elapsed:.2f} s")
    print("=" * 80)


if __name__ == "__main__":
    main()
