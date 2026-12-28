#!/usr/bin/env python3
"""
Verification script for PC-001164:
"Does proximity to criticality increase the dynamic range of awake visual cortex?"

Reproduces every analytical identity, awake-V1 numerical evaluation, adversarial
sensitivity sweep (finite-K, refractory-cycle T_cross, finite-sample delta_m,
two-mode colored input, MILRO tau_x & positive-feedback contrast), and direct
finite-N stochastic network simulation (N=20,000, K=10, n=5) reported in SOLUTION.md,
asserts all six theorems, and exits with code 0 on complete verification.

Dependencies: Python 3 standard library, numpy, scipy only (no network access).
Deterministic RNG seed (2026) throughout; runtime < 30 s.
"""

import math
import time
import numpy as np
from scipy import sparse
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
# Mean-field discrete-time fixed-window dynamics (Pure KC & MILRO)
# ============================================================================

def mean_rate_window_kc(I, m, h0, T_steps, n, T_stim=None, F0_cached=None):
    """Fast scalar mean-field fixed-window average rate for n-state KC."""
    if T_stim is None:
        T_stim = T_steps
    F0 = F0_kc(m, h0, n) if F0_cached is None else F0_cached
    nm1 = n - 1
    if nm1 == 1:
        Fc = F0
        s = 0.0
        for t in range(T_steps):
            p0 = 1.0 - Fc
            if p0 < 0.0:
                p0 = 0.0
            h_t = h0 + (I if t < T_stim else 0.0)
            Fn = p0 * (1.0 - math.exp(-(h_t + m * Fc)))
            s += Fn
            Fc = Fn
        return s / T_steps
    # Circular ring buffer: hist[head] is F_t (most recent), hist[(head-1)%nm1] is F_{t-(n-2)}
    hist = [F0] * nm1
    head = 0
    sh = F0 * nm1
    s = 0.0
    for t in range(T_steps):
        p0 = 1.0 - sh
        if p0 < 0.0:
            p0 = 0.0
        Fc = hist[head]
        h_t = h0 + (I if t < T_stim else 0.0)
        Fn = p0 * (1.0 - math.exp(-(h_t + m * Fc)))
        s += Fn
        head = (head - 1) % nm1
        sh += Fn - hist[head]
        hist[head] = Fn
    return s / T_steps


def delta_window_kc(m, h0, T_steps, n, T_stim=None):
    F0 = F0_kc(m, h0, n)
    Fmax = mean_rate_window_kc(1e6, m, h0, T_steps, n, T_stim, F0)
    F1 = F0 + 0.1 * (Fmax - F0)
    F2 = F0 + 0.9 * (Fmax - F0)
    z1 = brentq(lambda z: mean_rate_window_kc(math.exp(z), m, h0, T_steps, n, T_stim, F0) - F1, -40.0, 15.0)
    z2 = brentq(lambda z: mean_rate_window_kc(math.exp(z), m, h0, T_steps, n, T_stim, F0) - F2, -40.0, 15.0)
    return 10.0 * (z2 - z1) / math.log(10.0)


def find_mstar_window_kc(h0, T_steps, n, T_stim=None, m_lo=0.92, m_hi=1.12):
    ms = np.linspace(m_lo, m_hi, 17)
    ds = [delta_window_kc(float(m), h0, T_steps, n, T_stim) for m in ms]
    i = int(np.argmax(ds))
    a = float(ms[max(0, i - 1)])
    b = float(ms[min(len(ms) - 1, i + 1)])
    res = minimize_scalar(
        lambda m: -delta_window_kc(float(m), h0, T_steps, n, T_stim),
        bounds=(a, b),
        method="bounded",
        options={"xatol": 1e-7},
    )
    mstar = float(res.x)
    return mstar, float(-res.fun)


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


def delta_window_milro(m0, h0, gamma, tau_x, T_steps, n=5):
    F0, x0 = milro_ss(m0, h0, gamma, n)
    u_dep = gamma / tau_x
    nm1 = n - 1

    def mean_F(I):
        hist = [F0] * nm1
        head = 0
        sh = F0 * nm1
        x = x0
        s = 0.0
        for _ in range(T_steps):
            p0 = 1.0 - sh
            if p0 < 0.0:
                p0 = 0.0
            Fc = hist[head]
            Fn = p0 * (1.0 - math.exp(-(h0 + I + m0 * x * Fc)))
            x = x + (1.0 - x) / tau_x - u_dep * x * Fc
            if x < 0.0:
                x = 0.0
            elif x > 1.0:
                x = 1.0
            s += Fn
            head = (head - 1) % nm1
            sh += Fn - hist[head]
            hist[head] = Fn
        return s / T_steps

    Fmax = mean_F(1e6)
    F1 = F0 + 0.1 * (Fmax - F0)
    F2 = F0 + 0.9 * (Fmax - F0)
    z1 = brentq(lambda z: mean_F(math.exp(z)) - F1, -35.0, 15.0)
    z2 = brentq(lambda z: mean_F(math.exp(z)) - F2, -35.0, 15.0)
    return 10.0 * (z2 - z1) / math.log(10.0), F0, x0


def main():
    t_start = time.perf_counter()
    print("=" * 78)
    print("PC-001164 VERIFICATION SUITE")
    print("=" * 78)

    # ------------------------------------------------------------------------
    # THEOREM 1: Fixed-Baseline Control (F0 fixed) & Supercritical Continuation
    # ------------------------------------------------------------------------
    print("\n[Theorem 1] Baseline-Matched Control (F0 fixed) vs. Supercritical Continuation")
    t1_cases = [
        ("V1 (dt=4ms, n=2, rmax=125Hz, r0=5Hz)", 2, 4.0, 5.0, 0.98),
        ("V1 (dt=4ms, n=2, rmax=125Hz, r0=10Hz)", 2, 4.0, 10.0, 0.98),
        ("V1 (dt=1ms, n=5, rmax=200Hz, r0=5Hz)", 5, 1.0, 5.0, 0.98),
        ("V1 (dt=1ms, n=5, rmax=200Hz, r0=5Hz, m=0.995)", 5, 1.0, 5.0, 0.995),
    ]
    for label, n, dt_ms, r0_Hz, m_rev in t1_cases:
        F0 = r0_Hz * dt_ms / 1000.0
        m_max = g_kc(F0, n) / F0
        assert m_max > 1.0 and gp_kc(F0, n) > m_max, "m_max(F0) must be strictly supercritical and linearly stable"
        D_rev, _ = delta_kc_fixed_F0(m_rev, F0, n)
        D_1, _ = delta_kc_fixed_F0(1.0, F0, n)
        D_max, _ = delta_kc_fixed_F0(m_max, F0, n)
        ms_grid = np.linspace(0.0, m_max, 200)
        Ds = [delta_kc_fixed_F0(float(m), F0, n)[0] for m in ms_grid]
        assert np.all(np.diff(Ds) > 0.0), "Delta(m|F0) must strictly increase up to m_max(F0)"
        F1 = F0 + 0.1 * (1.0 / n - F0)
        g1_bar = (g_kc(F1, n) - g_kc(F0, n)) / (F1 - F0)
        ub = 10.0 * math.log10(1.0 + (1.0 - m_rev) / (g1_bar - 1.0))
        assert (D_1 - D_rev) < ub
        h0_rev = g_kc(F0, n) - m_rev * F0
        D_check, F0_chk, _, _ = delta_kc_steady(m_rev, h0_rev, n)
        assert abs(D_check - D_rev) < 1e-11 and abs(F0_chk - F0) < 1e-12
        print(
            f"  {label:46s} | F0={F0:.4f} m_max={m_max:.5f} | "
            f"D(m_rev)={D_rev:6.3f} D(1)={D_1:6.3f} D(m_max)={D_max:6.3f} | "
            f"gain(m_rev->1)={D_1-D_rev:+.3f} dB (UB={ub:.3f} dB)"
        )

    # ------------------------------------------------------------------------
    # THEOREM 2: Finite-Field Scaling Collapse, Cusp-Asymmetry Proof & Trichotomy
    # ------------------------------------------------------------------------
    print("\n[Theorem 2] Taylor Proof of Refractory Subcritical Peak & Trichotomy")
    for n in [2, 3, 5, 10, 50]:
        beta = (n - 1.0) / n
        ms = np.arange(1, 301, dtype=float)
        cm = ((ms + 1.0) - beta * (1.0 - beta ** (ms + 1.0)) / (1.0 - beta)) / ((ms + 1.0) * (ms + 2.0))
        assert np.all(cm > 0.0), "All Taylor coefficients c_r(beta) must be strictly positive"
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
            D_098, _, _, _ = delta_kc_steady(0.98, h0, n)
            D_1, F0_1, _, _ = delta_kc_steady(1.0, h0, n)
            assert m_star < 1.0, "Refractory KC peak must be strictly subcritical"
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
                    f"D(0.98)={D_098:.4f} D(1)={D_1:.4f} D(m*)={D_star:.4f} | D(1)-D(0.98)={D_1-D_098:+.4f} dB"
                )

    # 2c. Finite-K sweep (K = 5, 10, 20, 50; n = 5, h0 = 1e-3)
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

    # 2d. Exponential (n=1) m*(h0)=1 and Hyperbolic m*(h0)=1+h0/Fmax
    for h0 in [1e-4, 1e-3, 1e-2, 5e-2]:
        def dD_exp(m):
            lo = 0.0 if m <= 1.0 else 1.0 - 1.0 / m
            F0 = brentq(lambda F: -math.log(1.0 - F) - m * F - h0, lo, 1.0 - 1e-13, xtol=1e-15, rtol=1e-14)
            F1, F2 = F0 + 0.1 * (1.0 - F0), F0 + 0.9 * (1.0 - F0)
            I1 = -math.log(1.0 - F1) - m * F1 - h0
            I2 = -math.log(1.0 - F2) - m * F2 - h0
            dF0 = F0 / (1.0 / (1.0 - F0) - m)
            return ((1.0 / (1.0 - F2) - m) * 0.1 * dF0 - F2) / I2 - ((1.0 / (1.0 - F1) - m) * 0.9 * dF0 - F1) / I1
        m_exp = brentq(dD_exp, 0.5, 1.5, xtol=1e-13)
        assert abs(m_exp - 1.0) < 1e-11

        Fmax_h = 0.2
        def dD_hyp(m):
            lo = 0.0 if m <= 1.0 else Fmax_h * (1.0 - 1.0 / math.sqrt(m))
            F0 = brentq(lambda F: F / (1.0 - F / Fmax_h) - m * F - h0, lo, Fmax_h - 1e-13, xtol=1e-15, rtol=1e-14)
            F1, F2 = F0 + 0.1 * (Fmax_h - F0), F0 + 0.9 * (Fmax_h - F0)
            I1 = F1 / (1.0 - F1 / Fmax_h) - m * F1 - h0
            I2 = F2 / (1.0 - F2 / Fmax_h) - m * F2 - h0
            dF0 = F0 / (1.0 / (1.0 - F0 / Fmax_h) ** 2 - m)
            return ((1.0 / (1.0 - F2 / Fmax_h) ** 2 - m) * 0.1 * dF0 - F2) / I2 - ((1.0 / (1.0 - F1 / Fmax_h) ** 2 - m) * 0.9 * dF0 - F1) / I1
        m_hyp = brentq(dD_hyp, 0.5, 2.0, xtol=1e-13)
        assert abs(m_hyp - (1.0 + h0 / Fmax_h)) < 1e-11
    print("  Trichotomy verified to 1e-11: Exponential m*(h0)=1.0; Hyperbolic m*(h0)=1+h0/Fmax.")

    # ------------------------------------------------------------------------
    # THEOREM 3: Non-Asymptotic Arousal Sign-Reversal Criterion
    # ------------------------------------------------------------------------
    print("\n[Theorem 3] Arousal Sign-Reversal Thresholds in Awake V1 Regimes")
    for label, n, dt_ms, r0_Hz, m_rev in t1_cases:
        Fmax = 1.0 / n
        F0 = r0_Hz * dt_ms / 1000.0
        h0 = g_kc(F0, n) - m_rev * F0
        F1, F2 = F0 + 0.1 * (Fmax - F0), F0 + 0.9 * (Fmax - F0)
        I1, I2 = h_kc(F1, m_rev, n) - h0, h_kc(F2, m_rev, n) - h0
        dD_dm_F0 = (10.0 / math.log(10.0)) * ((F1 - F0) / I1 - (F2 - F0) / I2)
        dI1_dF0 = (gp_kc(F1, n) - m_rev) * 0.9 - (gp_kc(F0, n) - m_rev)
        dI2_dF0 = (gp_kc(F2, n) - m_rev) * 0.1 - (gp_kc(F0, n) - m_rev)
        dD_dF0_m = (10.0 / math.log(10.0)) * (dI2_dF0 / I2 - dI1_dF0 / I1)
        dD_dm_h0 = dD_dm_F0 + dD_dF0_m * (F0 / (gp_kc(F0, n) - m_rev))
        assert abs(dD_dm_h0 - dDelta_dm_kc_h0(m_rev, h0, n)) < 1e-11
        assert dD_dm_F0 > 0.0 and dD_dF0_m < 0.0
        dr0_dm_crit = (-dD_dm_F0 / dD_dF0_m) * (1000.0 / dt_ms)
        dr0_needed = dr0_dm_crit * (1.0 - m_rev)
        print(
            f"  {label:46s} | dD/dm|_F0={dD_dm_F0:+6.2f} dD/dm|_h0={dD_dm_h0:+5.2f} | "
            f"(dr0/dm)_crit={dr0_dm_crit:5.1f} Hz/m => delta_r0 > {dr0_needed:.2f} Hz reverses sign"
        )

    # ------------------------------------------------------------------------
    # THEOREM 4: Fixed-Window Slowing Down & Supercritical-to-Subcritical Crossover
    # ------------------------------------------------------------------------
    print("\n[Theorem 4] Fixed-Window Linearized Susceptibility & Crossover m*(h0, T)")
    for T in [10, 20, 50, 100]:
        for m in [0.95, 0.98, 1.0, 1.02]:
            sum_val = float(np.mean([(1.0 - m ** t) / (1.0 - m) if m != 1.0 else float(t) for t in range(1, T + 1)]))
            formula = (T + 1.0) / 2.0 if m == 1.0 else (1.0 / (1.0 - m)) * (1.0 - m * (1.0 - m ** T) / (T * (1.0 - m)))
            assert abs(sum_val - formula) < 1e-12
        z = 1.0 + 1j * 1e-30
        dchi = (sum(sum(z ** s for s in range(t)) for t in range(1, T + 1)) / T).imag / 1e-30
        assert abs(dchi - (T * T - 1.0) / 6.0) < 1e-12
    print("  Closed-form chi_T(m) and dchi_T/dm|_{m=1} = (T^2-1)/6 verified to 1e-12.")

    # Evaluate on integer refractory-cycle multiples T in n*Z (eliminating synchronous phase clipping)
    print("  KC n=5 (dt=1ms), h0=1e-3 step stimulus (multiples of n=5 bins):")
    n5_res = {}
    for T_ms in [10, 50, 100, 105, 150, 300]:
        ms_v, dv = find_mstar_window_kc(1e-3, T_ms, 5)
        d098 = delta_window_kc(0.98, 1e-3, T_ms, 5)
        d100 = delta_window_kc(1.00, 1e-3, T_ms, 5)
        n5_res[T_ms] = ms_v
        print(f"    T={T_ms:3d}ms | m*={ms_v:.5f} ({'SUPER' if ms_v > 1 else 'SUB  '}) | D*={dv:.4f} dB | D(1)-D(0.98)={d100-d098:+.4f} dB")
    assert n5_res[10] > 1.0 and n5_res[50] > 1.0 and n5_res[100] > 1.0 and n5_res[105] < 1.0 and n5_res[150] < 1.0
    T_cross_n5 = 100.0 + 5.0 * (n5_res[100] - 1.0) / (n5_res[100] - n5_res[105])
    print(f"    Integer-cycle crossover T_cross(n=5, dt=1ms): {T_cross_n5:.1f} ms (bracketed [100, 105] ms)")

    print("  Awake V1 (dt=4ms, n=2, r0=5Hz => h0=1.02e-3 at m=0.98) step stimulus (multiples of n=2 bins):")
    h0_v1 = g_kc(0.02, 2) - 0.98 * 0.02
    v1_res = {}
    for T_ms in [40, 64, 72, 80, 200, 400]:
        Tb = T_ms // 4
        ms_v, dv = find_mstar_window_kc(h0_v1, Tb, 2, m_lo=0.95, m_hi=1.05)
        d098 = delta_window_kc(0.98, h0_v1, Tb, 2)
        d100 = delta_window_kc(1.00, h0_v1, Tb, 2)
        v1_res[T_ms] = ms_v
        print(f"    T={T_ms:3d}ms ({Tb:3d} bins) | m*={ms_v:.5f} ({'SUPER' if ms_v > 1 else 'SUB  '}) | D*={dv:.4f} dB | D(1)-D(0.98)={d100-d098:+.4f} dB")
    assert v1_res[40] > 1.0 and v1_res[64] > 1.0 and v1_res[72] < 1.0 and v1_res[80] < 1.0
    T_cross_v1 = 64.0 + 8.0 * (v1_res[64] - 1.0) / (v1_res[64] - v1_res[72])
    print(f"    Integer-cycle crossover T_cross(n=2, dt=4ms): {T_cross_v1:.1f} ms (bracketed [64, 72] ms)")

    # Brief flash (20ms flash, 100ms readout, n=5)
    ms_fl0, d_fl0 = find_mstar_window_kc(0.0, 100, 5, T_stim=20, m_lo=0.96, m_hi=1.04)
    ms_fl4, d_fl4 = find_mstar_window_kc(1e-4, 100, 5, T_stim=20, m_lo=0.98, m_hi=1.05)
    d_fl0_098 = delta_window_kc(0.98, 0.0, 100, 5, T_stim=20)
    d_fl4_098 = delta_window_kc(0.98, 1e-4, 100, 5, T_stim=20)
    d_fl4_100 = delta_window_kc(1.00, 1e-4, 100, 5, T_stim=20)
    assert ms_fl4 > 1.01 and d_fl0 > 27.0
    print(f"  Brief flash (20ms/100ms, n=5): h0=0 => m*={ms_fl0:.5f}, D*={d_fl0:.3f} dB (D(1)-D(0.98)={d_fl0-d_fl0_098:+.3f} dB); "
          f"h0=1e-4 => m*={ms_fl4:.5f}, D*={d_fl4:.3f} dB (D(1)-D(0.98)={d_fl4_100-d_fl4_098:+.3f} dB)")

    # ------------------------------------------------------------------------
    # THEOREM 5: Subsampled MR Estimator Common-Input Confound & Annihilation Filter
    # ------------------------------------------------------------------------
    print("\n[Theorem 5] Subsampled MR Confound, Subsample-Scaling Failure & Annihilation Filter")
    rng = np.random.default_rng(2026)
    m_true = 0.70
    lam_c = 0.985
    h_bar = 100.0
    sigma_c = 15.0
    T_sim = 1200000
    A_bar = h_bar / (1.0 - m_true)
    var_int_true = A_bar / (1.0 - m_true ** 2)
    var_ext_true = (sigma_c ** 2 * (1.0 + m_true * lam_c)) / ((1.0 - m_true ** 2) * (1.0 - m_true * lam_c))

    def cov_ext(k, m, lc, sc2):
        if abs(lc - m) < 1e-12:
            return (sc2 * (m ** k) / (1.0 - m * m) ** 2) * (k * (1.0 - m * m) + 1.0 + m * m)
        return (sc2 / ((1.0 - m * lc) * (lc - m))) * (lc ** (k + 1) - (m ** (k + 1)) * (1.0 - lc * lc) / (1.0 - m * m))

    for lc_chk in [0.985, 0.70, 0.40]:
        for k_chk in [1, 5, 15]:
            dk_num = cov_ext(k_chk + 1, m_true, lc_chk, sigma_c ** 2) - m_true * cov_ext(k_chk, m_true, lc_chk, sigma_c ** 2)
            dk_ana = (sigma_c ** 2) * (lc_chk ** (k_chk + 1)) / (1.0 - m_true * lc_chk)
            assert abs(dk_num - dk_ana) < 1e-10
    # Also verify exact linearity for two-mode colored common input (sigma_1^2 lam_1^k + sigma_2^2 lam_2^k)
    for k_chk in [1, 5, 10]:
        c_two_kp1 = cov_ext(k_chk + 1, m_true, 0.985, 12.0 ** 2) + cov_ext(k_chk + 1, m_true, 0.90, 9.0 ** 2)
        c_two_k = cov_ext(k_chk, m_true, 0.985, 12.0 ** 2) + cov_ext(k_chk, m_true, 0.90, 9.0 ** 2)
        dk_two = c_two_kp1 - m_true * c_two_k
        dk_two_ana = (12.0 ** 2) * (0.985 ** (k_chk + 1)) / (1.0 - m_true * 0.985) + (9.0 ** 2) * (0.90 ** (k_chk + 1)) / (1.0 - m_true * 0.90)
        assert abs(dk_two - dk_two_ana) < 1e-10
    print("  D_k annihilation identity verified (incl. lam_c=m & two-mode colored input) to 1e-10.")

    # Fast AR(1) generation via scipy.signal.lfilter (mathematically identical to loop)
    xi_std = sigma_c * math.sqrt(1.0 - lam_c ** 2)
    norms = rng.normal(0.0, xi_std, size=T_sim)
    c_arr = np.empty(T_sim, dtype=np.float64)
    c_arr[0] = 0.0
    c_arr[1:] = lfilter([1.0], [1.0, -lam_c], norms[:-1])
    A_comm = np.empty(T_sim, dtype=np.int64)
    a_cur = int(A_bar)
    A_comm[0] = a_cur
    pois = rng.poisson
    for t in range(T_sim - 1):
        lam_p = m_true * a_cur + h_bar + c_arr[t]
        a_cur = pois(lam_p) if lam_p > 0.0 else 0
        A_comm[t + 1] = a_cur
    A_comm_ss = A_comm[5000:]

    # Matched-mean Class I true reverberating process (m = 0.985, h_bar = 5.0, sigma_c = 0)
    A_crit = np.empty(300000, dtype=np.int64)
    a_cur = int(A_bar)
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

    # Trial-averaged subsampled impulse perturbation experiment (alpha = 0.01, eps = 150, M = 25000)
    M_trials = 25000
    L_imp = 20
    eps_pulse = 150.0
    alpha_pert = 0.01
    A_ctrl = np.full(M_trials, int(A_bar), dtype=np.int64)
    A_pert = np.full(M_trials, int(A_bar), dtype=np.int64)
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
    popt_p, _ = curve_fit(lambda k, amp, m: amp * (m ** k), np.arange(L_imp), resp_sub, p0=[alpha_pert * eps_pulse, 0.8])
    m_pert_hat = float(popt_p[1])
    assert abs(m_pert_hat - m_true) < 0.015
    print(f"  Subsampled perturbation NLS (alpha=0.01): m_pert_hat={m_pert_hat:.4f} (true {m_true:.4f}), amp={popt_p[0]:.4f} (true {alpha_pert*eps_pulse:.4f})")

    # Analytical r_k match + alpha-invariant confound + annihilation-filter inversion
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

    # Sensitivity of annihilation filter to finite-sample m-estimation error delta_m in [-0.02, +0.02]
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
    # THEOREM 6: MILRO Biphasic Impulse-Response Undershoot & Window Inversion
    # ------------------------------------------------------------------------
    print("\n[Theorem 6] MILRO Slow-Resource Biphasic Undershoot & Window-Duration Inversion")
    milro_2x2 = [
        ("Overdamped",        0.20, 0.04, 0.02, 0.01),
        ("Critically damped", 0.21, 0.10, 0.10, 0.01),
        ("Underdamped",       0.20, 0.15, 0.15, 0.01),
    ]
    for name, a, b, d, e in milro_2x2:
        J2 = np.array([[-a, b], [-d, -e]])
        disc = (a - e) ** 2 - 4.0 * b * d
        if disc > 1e-12:
            l1 = 0.5 * (a + e + math.sqrt(disc))
            l2 = 0.5 * (a + e - math.sqrt(disc))
            t_star = math.log((l1 - e) / (l2 - e)) / (l1 - l2)
        elif abs(disc) <= 1e-12:
            t_star = 2.0 / (a - e)
        else:
            w = 0.5 * math.sqrt(-disc)
            t_star = math.atan(2.0 * w / (a - e)) / w
        G_star = float(expm(J2 * t_star)[0, 0])
        G_post = float(expm(J2 * (t_star + 1.0))[0, 0])
        assert abs(G_star) < 1e-12 and G_post < 0.0
        print(f"  2x2 MILRO {name:18s}: t*={t_star:7.4f}, G(t*)={G_star:+.2e}, G(t*+1)={G_post:+.5f} < 0")

    # Positive slow feedback contrast (facilitation, bd < 0): strictly positive, no undershoot
    J_fac = np.array([[-0.20, 0.04], [0.02, -0.01]])
    G_fac_min = min(float(expm(J_fac * t)[0, 0]) for t in np.linspace(0.0, 500.0, 501))
    assert G_fac_min > 0.0
    print(f"  2x2 Positive-feedback contrast (facilitation, bd<0): min G_FF(t)={G_fac_min:+.4e} > 0 (no undershoot)")

    # Discrete 5x5 MILRO Jacobian + tau_x sensitivity (50, 100, 200, 500, 1000 ms)
    n_m = 5; m0_j = 1.2; h0_j = 1e-4; gam_j = 20.0
    F0_j, x0_j = milro_ss(m0_j, h0_j, gam_j, n_m)
    meff_j = m0_j * x0_j
    p0_ss = 1.0 - (n_m - 1.0) * F0_j
    q_ss = F0_j / p0_ss
    one_mq = 1.0 - q_ss
    chi_ss = 1.0 / (gp_kc(F0_j, n_m) - m0_j / (1.0 + gam_j * F0_j) ** 2)
    taux_notes = []
    for taux_val in (50.0, 100.0, 200.0, 500.0, 1000.0):
        J_disc = np.zeros((n_m, n_m))
        J_disc[0, 0] = -q_ss + p0_ss * one_mq * meff_j
        for j in range(1, n_m - 1):
            J_disc[0, j] = -q_ss
            J_disc[j, j - 1] = 1.0
        J_disc[0, n_m - 1] = p0_ss * one_mq * m0_j * F0_j
        J_disc[n_m - 1, 0] = -(gam_j / taux_val) * x0_j
        J_disc[n_m - 1, n_m - 1] = 1.0 - (1.0 + gam_j * F0_j) / taux_val
        b_vec = np.zeros(n_m); b_vec[0] = p0_ss * one_mq
        v = b_vec.copy()
        G_lin = np.zeros(400)
        for t in range(400):
            G_lin[t] = v[0]
            v = J_disc @ v
        tc = int(np.where(G_lin < 0.0)[0][0])
        tm = int(np.argmin(G_lin))
        chi_lin = float(np.linalg.solve(np.eye(n_m) - J_disc, b_vec)[0])
        assert abs(chi_lin - chi_ss) < 1e-10 and G_lin[tm] < -0.04
        if taux_val == 200.0:
            print(f"  Discrete 5x5 MILRO Jacobian (m0=1.2, gamma=20, tau_x=200ms): F0={F0_j:.5f}, meff={meff_j:.4f}, "
                  f"t*={tc}ms, min={G_lin[tm]:.5f} at {tm}ms, sum(G)={chi_lin:.6f}==chi_ss")
        taux_notes.append(f"tau_x={int(taux_val)}ms: t*={tc}ms (min={G_lin[tm]:.4f}@{tm}ms)")
    print("  MILRO tau_x sweep: " + " | ".join(taux_notes))

    # Mean-field window-duration inversion
    print("  Mean-field window-duration curve Delta(T) (n=5, h0=1e-4):")
    pure_vals = []
    milro_vals = []
    for T_w in [10, 20, 50, 100, 200, 500, 1000, 2000]:
        Dp = delta_window_kc(0.98, 1e-4, T_w, 5)
        Dm, _, _ = delta_window_milro(1.10, 1e-4, 30.0, 200.0, T_w, 5)
        pure_vals.append(Dp)
        milro_vals.append(Dm)
        print(f"    T={T_w:4d}ms | Pure KC (m=0.98): {Dp:6.3f} dB | MILRO (m0=1.10, gamma=30, tau_x=200ms): {Dm:6.3f} dB")
    assert all(pure_vals[i] < pure_vals[i + 1] for i in range(len(pure_vals) - 1))
    assert milro_vals[2] > milro_vals[0] and milro_vals[2] > milro_vals[-1] + 2.0

    # ------------------------------------------------------------------------
    # DIRECT FINITE-N STOCHASTIC NETWORK VALIDATION (N=20000, K=10, n=5)
    # ------------------------------------------------------------------------
    print("\n[Stochastic Validation] Direct Finite-N Product-Probability KC & MILRO Networks (N=20000, K=10, n=5)")
    N = 20000; K_net = 10; n_st = 5
    rows = np.repeat(np.arange(N, dtype=np.int32), K_net)
    cols = rng.integers(0, N - 1, size=N * K_net, dtype=np.int32)
    cols = np.where(cols >= rows, cols + 1, cols)
    out_nbrs = cols.reshape(N, K_net)
    adj_T = sparse.csr_matrix((np.ones(N * K_net, dtype=np.float32), (cols, rows)), shape=(N, N))

    def step_net(st, xv, m_val, one_ml, gamma, tau_x, rng_local):
        act = (st == 1)
        rest = (st == 0)
        act_idx = np.flatnonzero(act)
        rest_idx = np.flatnonzero(rest)
        if gamma > 0.0:
            if act_idx.size == 0:
                p_act = 1.0 - one_ml
            elif act_idx.size < 3500:
                w_act = np.log(np.maximum(1e-12, 1.0 - np.minimum(0.999999, (m_val / K_net) * xv[act_idx])))
                log_surv = np.bincount(out_nbrs[act_idx].ravel(), weights=np.repeat(w_act, K_net), minlength=N)
                p_act = 1.0 - one_ml * np.exp(log_surv[rest_idx])
            else:
                w = np.zeros(N, dtype=np.float32)
                w[act_idx] = np.log(np.maximum(1e-12, 1.0 - np.minimum(0.999999, (m_val / K_net) * xv[act_idx])))
                log_surv = adj_T @ w
                p_act = 1.0 - one_ml * np.exp(log_surv[rest_idx])
            u_dep = gamma / tau_x
            inv_tx = 1.0 / tau_x
            xv[:] = np.clip(xv + (1.0 - xv) * inv_tx - u_dep * xv * act, 0.0, 1.0)
        else:
            if act_idx.size == 0:
                p_act = 1.0 - one_ml
            else:
                log_1mp = math.log(max(1e-15, 1.0 - m_val / K_net))
                if act_idx.size < 4000:
                    k_act = np.bincount(out_nbrs[act_idx].ravel(), minlength=N)
                else:
                    k_act = adj_T @ act.astype(np.float32)
                p_act = 1.0 - one_ml * np.exp(k_act[rest_idx] * log_1mp)
        fire = rng_local.random(rest_idx.size) < p_act
        nz = ~rest
        st[nz] = (st[nz] + 1) % n_st
        st[rest_idx[fire]] = 1

    def stoch_delta(m_val, h0, T_win, n_trials, gamma=0.0, tau_x=200.0):
        st = np.zeros(N, dtype=np.int8)
        st[: int(0.01 * N)] = 1
        xv = np.ones(N, dtype=np.float32)
        one_ml0 = math.exp(-h0)
        for _ in range(600):
            step_net(st, xv, m_val, one_ml0, gamma, tau_x, rng)
        snaps = []
        f0_samples = []
        for _ in range(n_trials):
            for _ in range(120):
                step_net(st, xv, m_val, one_ml0, gamma, tau_x, rng)
                f0_samples.append(float(np.count_nonzero(st == 1)) / N)
            snaps.append((st.copy(), xv.copy()))
        F0_est = float(np.mean(f0_samples))

        def eval_I(I_val):
            one_ml = math.exp(-(h0 + I_val))
            tot = 0.0
            for st0, x0 in snaps:
                s_c = st0.copy(); x_c = x0.copy()
                run_s = 0.0
                for _ in range(T_win):
                    step_net(s_c, x_c, m_val, one_ml, gamma, tau_x, rng)
                    run_s += float(np.count_nonzero(s_c == 1)) / N
                tot += run_s / T_win
            return tot / n_trials

        Fmax_est = eval_I(1e4)
        I_grid = np.array([2e-4, 5e-4, 1e-3, 2e-3, 4e-3, 8e-3, 1.6e-2, 4e-2, 0.4, 0.8, 1.5, 2.5, 4.5, 10.0])
        F_vals = np.array([eval_I(float(Iv)) for Iv in I_grid])
        F10 = F0_est + 0.1 * (Fmax_est - F0_est)
        F90 = F0_est + 0.9 * (Fmax_est - F0_est)
        assert F_vals[0] < F10 < F90 < F_vals[-1], f"Grid failed to bracket: F10={F10}, F90={F90}"
        logI = np.log10(I_grid)
        logI10 = float(np.interp(F10, F_vals, logI))
        logI90 = float(np.interp(F90, F_vals, logI))
        return 10.0 * (logI90 - logI10), F0_est, Fmax_est

    # S1: Stochastic fixed-baseline continuation across m=1 into supercritical m=1.03 (target F0 = 0.008 = 8 Hz)
    stoch_f0_Ds = []
    for m_v in [0.85, 0.98, 1.00, 1.03]:
        h0_v = max(1e-7, h_kc_finiteK(0.008, m_v, 5, K_net))
        D_v, f0_v, _ = stoch_delta(m_v, h0_v, T_win=150, n_trials=6)
        stoch_f0_Ds.append(D_v)
        assert abs(f0_v - 0.008) < 0.0015, f"F0 mismatch at m={m_v}: {f0_v}"
        print(f"  [S1 Fixed-F0] m={m_v:.2f} (h0={h0_v:.2e}) | F0={f0_v:.5f} | Delta={D_v:.2f} dB")
    assert stoch_f0_Ds[0] < stoch_f0_Ds[1] < stoch_f0_Ds[2] < stoch_f0_Ds[3]

    # S2: Stochastic arousal sign-reversal (m: 0.98 -> 1.00 while arousal raises baseline r0: 5 Hz -> 12 Hz)
    D_lo, f0_lo, _ = stoch_delta(0.98, h_kc_finiteK(0.005, 0.98, 5, K_net), T_win=150, n_trials=6)
    D_hi, f0_hi, _ = stoch_delta(1.00, h_kc_finiteK(0.012, 1.00, 5, K_net), T_win=150, n_trials=6)
    print(f"  [S2 Arousal Sign-Reversal] (m=0.98, F0={f0_lo:.5f}): {D_lo:.2f} dB -> (m=1.00, F0={f0_hi:.5f}): {D_hi:.2f} dB (change={D_hi-D_lo:+.2f} dB)")
    assert D_hi < D_lo - 0.3

    # S3: Stochastic per-neuron MILRO window-duration inversion
    D_ms, f0_ms, _ = stoch_delta(1.15, 1e-4, T_win=50, n_trials=5, gamma=30.0, tau_x=200.0)
    D_ml, f0_ml, _ = stoch_delta(1.15, 1e-4, T_win=400, n_trials=4, gamma=30.0, tau_x=200.0)
    assert D_ml < D_ms - 1.0
    print(f"  [S3 MILRO Window Inversion] T=50ms: {D_ms:.2f} dB -> T=400ms: {D_ml:.2f} dB (change={D_ml-D_ms:+.2f} dB)")

    # S4: Stochastic per-neuron MILRO subsampled impulse response biphasic undershoot
    st_m = np.zeros(N, dtype=np.int8); st_m[: int(0.02 * N)] = 1
    x_m = np.ones(N, dtype=np.float32)
    one_ml_m = math.exp(-1e-4)
    for _ in range(800):
        step_net(st_m, x_m, 1.20, one_ml_m, 20.0, 200.0, rng)
    sub_idx = rng.choice(N, size=int(0.05 * N), replace=False)
    M_imp_tr = 60; T_post = 130; eps_m = 0.02
    G_full = np.zeros(T_post); G_sub = np.zeros(T_post)
    for _ in range(M_imp_tr):
        for _ in range(20):
            step_net(st_m, x_m, 1.20, one_ml_m, 20.0, 200.0, rng)
        stc, xc = st_m.copy(), x_m.copy()
        stp, xp = st_m.copy(), x_m.copy()
        for t in range(T_post):
            one_mlp = math.exp(-(1e-4 + eps_m)) if t == 0 else one_ml_m
            step_net(stc, xc, 1.20, one_ml_m, 20.0, 200.0, rng)
            step_net(stp, xp, 1.20, one_mlp, 20.0, 200.0, rng)
            G_full[t] += (float(np.count_nonzero(stp == 1)) - float(np.count_nonzero(stc == 1))) / (N * eps_m)
            G_sub[t] += (float(np.count_nonzero(stp[sub_idx] == 1)) - float(np.count_nonzero(stc[sub_idx] == 1))) / (sub_idx.size * eps_m)
    G_full /= M_imp_tr; G_sub /= M_imp_tr
    mean_under_full = float(np.mean(G_full[45:100]))
    mean_under_sub = float(np.mean(G_sub[45:100]))
    assert G_full[0] > 0.7 and mean_under_full < -0.02 and mean_under_sub < -0.02
    print(f"  [S4 MILRO Stochastic Impulse] Full N: G[0]={G_full[0]:.3f}, mean(45..100ms)={mean_under_full:+.4f} | "
          f"Sub 5%: G[0]={G_sub[0]:.3f}, mean(45..100ms)={mean_under_sub:+.4f}")

    elapsed = time.perf_counter() - t_start
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED (exit 0). Total runtime: {elapsed:.2f} s")
    print("=" * 78)


if __name__ == "__main__":
    main()
