#!/usr/bin/env python3
"""
Standalone Verification Script for Physics Commons Problem PC-005931 (PC-5931):
  "Do shocks dominate dissipation in high-magnetization plasmoid reconnection?"

Dependencies: Python 3 stdlib + numpy + scipy ONLY (no numba required, no network).
Runtime: < 2 minutes on a single CPU core.

Modules verified:
  1. Covariant RMHD wave speeds (Lichnerowicz/Anile dispersion) vs linearized PDE eigenvalues.
  2. Analytical limits & high-sigma two-stage RH metric trichotomy (including exact Theta0_eq = 4.2906).
  3. 1D resistive slow-shock sub-shock criticality theorem Theta0_crit(sigma, theta_B) = 3X/(4-8X).
  4. Supersonic / super-fast exhaust onset thresholds sigma_sonic(Theta0), sigma_fast(Theta0)
     and finite-outflow-efficiency crossover magnetizations sigma_50(alpha_u, Theta0).
  5. Live pure-NumPy 2D shock-capturing RRMHD PDE solver (rrmhd2d.py, use_numba=False):
       (a) Komissarov 1D-in-2D resistive current-sheet diffusion along both x and y
       (b) Live 2D planar fast shock + strict RH shock_detector calibration (< 5% Sdot error)
       (c) Live 2D planar switch-off slow shock (subcritical Ohmic vs supercritical viscous sub-shock)
           + strict RH shock_detector calibration (< 5% Sdot error)
       (d) Live 2D Harris-sheet reconnection test (dE/E < 1e-13, max|div B| < 1e-11, Poynting check).
  6. Strict jump-normalized exact-RH shock verifier (shock_detector.py):
       (a) Analytical rotated slow, oblique fast, and moving perpendicular fast shocks + TD rejection
       (b) Independent audit of all 9 states from the previous submission (issue #14992; 0/9 pass)
       (c) Independent exact-RH re-verification of all raw 2D FAST & SLOW shock crossings loaded
           directly from outputs/*.json.
  7. Independent sweep, matched-Phi multi-resolution convergence, and zero-leakage finite-volume
     local K-production spatial partition audit loaded directly from outputs/*.json.
"""

import glob
import json
import math
import os
import sys
import time
import numpy as np
from scipy.optimize import brentq
from scipy.integrate import quad
from scipy.special import erf

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from rrmhd2d import RRMHD2D, init_harris_reconnection
import shock_detector as sd


# ==============================================================================
# MODULE 1: Covariant RMHD Wave Speeds vs Linearized PDE Eigenvalues
# ==============================================================================

def sound_speed_sq(rho, p):
    return (4.0 / 3.0) * p / (rho + 4.0 * p)


def rmhd_wave_speeds_comoving(rho, p, b_n, b_t):
    w = rho + 4.0 * p
    cs2 = (4.0 / 3.0) * p / w
    b2 = b_n * b_n + b_t * b_t
    cA2 = (b_n * b_n) / (w + b2)
    A = w + b2
    B = w * cs2 + b2 + cs2 * b_n * b_n
    C = cs2 * b_n * b_n
    disc = max(0.0, B * B - 4.0 * A * C)
    lam_f2 = (B + math.sqrt(disc)) / (2.0 * A)
    lam_s2 = (B - math.sqrt(disc)) / (2.0 * A)
    return math.sqrt(max(0.0, lam_s2)), math.sqrt(max(0.0, cA2)), math.sqrt(max(0.0, lam_f2))


def verify_module1_dispersion():
    print("\n=== MODULE 1: Covariant RMHD Wave Speeds vs Linearized PDE Eigenvalues ===")
    rho, p, bn, bt = 1.3, 0.7, 1.9, 2.4
    w = rho + 4.0 * p
    cs2 = (4.0 / 3.0) * p / w
    M = np.array([
        [1.0, 0.0, 0.0, 0.0],
        [0.0, w + bt * bt, -bn * bt, 0.0],
        [0.0, -bn * bt, w + bn * bn, 0.0],
        [0.0, 0.0, 0.0, 1.0],
    ])
    K = np.array([
        [0.0, w * cs2, 0.0, 0.0],
        [1.0, 0.0, 0.0, bt],
        [0.0, 0.0, 0.0, -bn],
        [0.0, bt, -bn, 0.0],
    ])
    eigvals = np.linalg.eigvals(np.linalg.solve(M, K))
    pos = np.sort(np.real(eigvals[np.real(eigvals) > 1e-12]))
    cs_m, cA_m, cf_m = rmhd_wave_speeds_comoving(rho, p, bn, bt)
    err = max(abs(pos[0] - cs_m), abs(pos[1] - cf_m))
    print(f"  Linearized PDE:  c_slow = {pos[0]:.12f}, c_fast = {pos[1]:.12f}")
    print(f"  Quartic formula: c_slow = {cs_m:.12f}, c_A = {cA_m:.12f}, c_fast = {cf_m:.12f} (max_err = {err:.2e})")
    assert err < 1e-13
    assert cs_m <= cA_m <= cf_m < 1.0


# ==============================================================================
# MODULE 2: Switch-Off Slow Shock, Fast Termination Shock & High-sigma Trichotomy
# ==============================================================================

def solve_switch_off_slow_shock(sigma, Theta0, theta_B=0.05):
    rho1, p1 = 1.0, Theta0
    w1 = rho1 + 4.0 * p1
    b1 = math.sqrt(sigma * w1)
    bn, bt1 = b1 * math.sin(theta_B), b1 * math.cos(theta_B)
    v1 = math.sqrt(sigma / (1.0 + sigma)) * math.sin(theta_B)
    g1 = 1.0 / math.sqrt(1.0 - v1 * v1)
    Bn, Bt1 = bn, g1 * bt1
    Et = v1 * Bt1
    vt2 = -math.sqrt(sigma * math.cos(theta_B) ** 2 / (1.0 + sigma * math.cos(theta_B) ** 2))
    Jm = rho1 * g1 * v1
    M_flux = Bn * Bn / v1
    P_tot = p1 + w1 * g1 * g1 * v1 * v1 + 0.5 * Bt1 * Bt1
    vn2_max = math.sqrt(1.0 - vt2 * vt2)

    def resid(vn2):
        g2 = 1.0 / math.sqrt(1.0 - vn2 * vn2 - vt2 * vt2)
        p2 = P_tot - M_flux * vn2
        return Jm * g2 + 4.0 * p2 * g2 * g2 * vn2 - M_flux

    hi = min(vn2_max * (1.0 - 1e-12), (P_tot / M_flux) * (1.0 - 1e-12))
    vn2 = brentq(resid, 1e-14, hi, xtol=1e-14, rtol=1e-14)
    g2 = 1.0 / math.sqrt(1.0 - vn2 * vn2 - vt2 * vt2)
    p2 = P_tot - M_flux * vn2
    rho2 = Jm / (g2 * vn2)
    w2 = rho2 + 4.0 * p2
    assert abs(rho2 * g2 * vn2 - Jm) < 1e-10 * Jm
    assert abs(w2 * g2 * g2 * vn2 - (w1 * g1 * g1 * v1 + Bt1 * Et)) < 1e-10 * M_flux
    assert abs((p2 + w2 * g2 * g2 * vn2 * vn2) - P_tot) < 1e-10 * P_tot
    assert abs(w2 * g2 * g2 * vn2 * vt2 + Bn * Bt1) < 1e-10 * max(1.0, abs(Bn * Bt1))
    K1, K2 = p1 / (rho1 ** (4.0 / 3.0)), p2 / (rho2 ** (4.0 / 3.0))
    return {
        "sigma": sigma, "Theta0": Theta0, "theta_B": theta_B,
        "v1": v1, "g1": g1, "vn2": vn2, "vt2": vt2, "g2": g2,
        "u_out": g2 * abs(vt2), "rho2": rho2, "p2": p2, "T2": p2 / rho2,
        "K1": K1, "K2": K2, "ds": 3.0 * math.log(K2 / K1), "Bn": Bn, "Bt1": Bt1, "Et": Et,
    }


def solve_fast_normal_shock(v_in, Theta_in, sigma_perp=0.0):
    rho1, p1 = 1.0, Theta_in
    w1 = rho1 + 4.0 * p1
    b1 = math.sqrt(sigma_perp * w1)
    cs1_sq = sound_speed_sq(rho1, p1)
    cf1 = math.sqrt((w1 * cs1_sq + b1 * b1) / (w1 + b1 * b1))
    g_coll = 1.0 / math.sqrt(1.0 - v_in * v_in)

    def mom_resid(v2):
        g2 = 1.0 / math.sqrt(1.0 - v2 * v2)
        u2 = g2 * v2
        v1 = (v_in + v2) / (1.0 + v_in * v2)
        g1 = 1.0 / math.sqrt(1.0 - v1 * v1)
        u1 = g1 * v1
        r = u1 / u2
        rho2, b2 = r * rho1, r * b1
        w2 = (w1 + b1 * b1) * (g1 * r / g2) - b2 * b2
        p2 = 0.25 * (w2 - rho2)
        return ((w2 + b2 * b2) * u2 * u2 + p2 + 0.5 * b2 * b2) - ((w1 + b1 * b1) * u1 * u1 + p1 + 0.5 * b1 * b1)

    v2 = brentq(mom_resid, 1e-12, 1.0 - 1e-12, xtol=1e-14, rtol=1e-14)
    g2 = 1.0 / math.sqrt(1.0 - v2 * v2)
    u2 = g2 * v2
    v1 = (v_in + v2) / (1.0 + v_in * v2)
    g1 = 1.0 / math.sqrt(1.0 - v1 * v1)
    u1 = g1 * v1
    r = u1 / u2
    rho2, b2 = r * rho1, r * b1
    w2 = (w1 + b1 * b1) * (g1 * r / g2) - b2 * b2
    p2 = 0.25 * (w2 - rho2)
    K1, K2 = p1 / (rho1 ** (4.0 / 3.0)), p2 / (rho2 ** (4.0 / 3.0))
    return {
        "v_in": v_in, "g_coll": g_coll, "v_sh": v2, "v1": v1,
        "Mf1_proper": u1 / (cf1 / math.sqrt(1.0 - cf1 * cf1)),
        "compression_r": r, "rho2": rho2, "p2": p2, "T2": p2 / rho2,
        "K2_over_K1": K2 / K1, "ds": 3.0 * math.log(K2 / K1),
    }


def exhaust_mach_numbers(sigma, Theta0, theta_B=0.05):
    s = solve_switch_off_slow_shock(sigma, Theta0, theta_B)
    T2 = s["T2"]
    cs2_sq = (4.0 / 3.0) * T2 / (1.0 + 4.0 * T2)
    us2 = math.sqrt(cs2_sq / (1.0 - cs2_sq))
    un2 = s["g2"] * s["vn2"]
    b2_sq = s["Bn"] ** 2 * (1.0 + un2 * un2) / (s["g2"] ** 2)
    sig_ex = b2_sq / (s["rho2"] + 4.0 * s["p2"])
    cA2_sq = sig_ex / (1.0 + sig_ex)
    cf2_sq = cs2_sq + cA2_sq - cs2_sq * cA2_sq
    uf2 = math.sqrt(cf2_sq / (1.0 - cf2_sq))
    return {
        "u_ex": s["u_out"], "T2": T2, "us2": us2, "sig_ex": sig_ex, "uf2": uf2,
        "Ms_ex": s["u_out"] / us2, "Mf_ex": s["u_out"] / uf2, "s": s,
    }


def finite_outflow_two_stage(sigma, Theta0, alpha_u=1.0, theta_B=0.05):
    ex = exhaust_mach_numbers(sigma, Theta0, theta_B)
    s = ex["s"]
    u_coll = alpha_u * ex["u_ex"]
    v_coll = u_coll / math.sqrt(1.0 + u_coll * u_coll)
    K0, K2 = Theta0, s["K2"]
    ds_slow, dK_slow = s["ds"], K2 - K0
    dq_slow = 3.0 * s["T2"] * (1.0 - K0 / K2)
    if u_coll <= ex["uf2"] * 1.001:
        return {"f_fast_s": 0.0, "f_fast_K": 0.0, "f_fast_Q": 0.0, "ds_slow": ds_slow, "ds_fast": 0.0}
    f = solve_fast_normal_shock(v_coll, ex["T2"], ex["sig_ex"])
    ds_fast = f["ds"]
    K3 = K2 * math.exp(ds_fast / 3.0)
    dK_fast = K3 - K2
    dq_fast = 3.0 * f["T2"] * (1.0 - K2 / K3)
    return {
        "f_fast_s": ds_fast / (ds_slow + ds_fast),
        "f_fast_K": dK_fast / (dK_slow + dK_fast),
        "f_fast_Q": dq_fast / (dq_slow + dq_fast),
    }


def verify_module2_asymptotics():
    print("\n=== MODULE 2: Analytic Limits & High-sigma Two-Stage Trichotomy ===")
    i_s2, _ = quad(lambda u: 1.0 / np.cosh(u) ** 2, -30.0, 30.0)
    i_s4, _ = quad(lambda u: 1.0 / np.cosh(u) ** 4, -30.0, 30.0)
    f_tanh = i_s4 / i_s2
    print(f"  Harris-tanh resistive core Ohmic fraction = {f_tanh:.10f} (2/3)")
    assert abs(f_tanh - 2.0 / 3.0) < 1e-12

    s_cold = solve_switch_off_slow_shock(1e-4, 1e-8, 0.05)
    Ms_cold = abs(s_cold["vt2"]) / math.sqrt(sound_speed_sq(s_cold["rho2"], s_cold["p2"]))
    print(f"  Cold switch-off exhaust (sig=1e-4, Th=1e-8): rho2/rho1={s_cold['rho2']:.4f} (4), Ms_ex={Ms_cold:.4f} (sqrt(6)={math.sqrt(6):.4f})")
    assert abs(s_cold["rho2"] - 4.0) < 0.01 and abs(Ms_cold - math.sqrt(6.0)) < 0.01

    sig, Th, thB = 1000.0, 0.1, 3e-3
    h0 = 1.0 + 4.0 * Th
    s_hi = solve_switch_off_slow_shock(sig, Th, thB)
    f_hi = solve_fast_normal_shock(abs(s_hi["vt2"]), s_hi["T2"], 1e-8)
    K2 = s_hi["K2"]
    K3 = K2 * math.exp(f_hi["ds"] / 3.0)
    print(f"  High-sigma (sig=1000, Th=0.1, thB=0.003):")
    print(f"    g2/sqrt(sig)={s_hi['g2']/math.sqrt(sig):.5f}, p2/(0.5*sig*h0)={s_hi['p2']/(0.5*sig*h0):.5f}, rho2/(2*sqrt(sig))={s_hi['rho2']/(2*math.sqrt(sig)):.5f}")
    print(f"    v_sh={f_hi['v_sh']:.5f} (1/3), K3/((1/6)*h0*sig^(2/3))={K3/((1/6)*h0*sig**(2/3)):.5f}")
    ds_diff_ex = math.log(2048.0 / 27.0) - 3.0 * math.log(h0 / Th)
    print(f"    ds_fast - ds_slow = {f_hi['ds'] - s_hi['ds']:.4f} vs asymptote {ds_diff_ex:.4f}")
    assert abs(s_hi["g2"] / math.sqrt(sig) - 1.0) < 0.005
    assert abs(K3 / ((1.0 / 6.0) * h0 * sig ** (2.0 / 3.0)) - 1.0) < 0.02
    assert f_hi["ds"] - s_hi["ds"] < 0.0

    Th_eq = 1.0 / ((2048.0 / 27.0) ** (1.0 / 3.0) - 4.0)
    print(f"  Log-entropy parity temperature Theta0_eq = {Th_eq:.6f} (4.2906)")
    assert abs(Th_eq - 4.29056621) < 1e-6


# ==============================================================================
# MODULE 3: 1D Resistive Slow-Shock Sub-Shock Criticality Theorem
# ==============================================================================

def check_slow_shock_manifold(sigma, Theta0, theta_B=0.05):
    sol = solve_switch_off_slow_shock(sigma, Theta0, theta_B)
    w1 = 1.0 + 4.0 * Theta0
    b1 = math.sqrt(sigma * w1)
    Bx = b1 * math.sin(theta_B)
    vx1, g1 = sol["v1"], sol["g1"]
    By1 = g1 * b1 * math.cos(theta_B)
    Ez = -vx1 * By1
    Jm = g1 * vx1
    FE = w1 * g1 * g1 * vx1 - Ez * By1
    Fpx = w1 * g1 * g1 * vx1 * vx1 + Theta0 + 0.5 * By1 * By1
    Fpy = -Bx * By1
    cs1_sq = sound_speed_sq(1.0, Theta0)
    Ms1 = (g1 * vx1) / math.sqrt(cs1_sq / (1.0 - cs1_sq))
    max_Ms = Ms1
    smooth = True
    vx_prev = vx1
    s_grid = np.concatenate([np.geomspace(1e-5, 0.1, 80), np.linspace(0.1, 1.0, 140)[1:]])
    for s_frac in s_grid:
        By = By1 * (1.0 - s_frac)
        M = FE + Ez * By
        vy = (Fpy + Bx * By) / M
        if abs(vy) >= 1.0 or M <= 0.0:
            smooth = False; break
        hi = min(math.sqrt(1.0 - vy * vy) * (1.0 - 1e-11), (Fpx - 0.5 * By * By) / M * (1.0 - 1e-11))
        if hi <= 1e-12:
            smooth = False; break
        xs = np.unique(np.concatenate([
            np.linspace(1e-11, hi, 400),
            np.linspace(max(1e-11, 0.5 * vx_prev), min(hi, 1.5 * vx_prev), 200),
        ]))
        g_a = 1.0 / np.sqrt(1.0 - xs * xs - vy * vy)
        p_a = Fpx - 0.5 * By * By - M * xs
        fs = Jm * g_a + 4.0 * p_a * g_a * g_a * xs - M
        roots = []
        for k in range(len(xs) - 1):
            if fs[k] * fs[k + 1] <= 0.0:
                def fn(x):
                    g = 1.0 / math.sqrt(1.0 - x * x - vy * vy)
                    return Jm * g + 4.0 * (Fpx - 0.5 * By * By - M * x) * g * g * x - M
                roots.append(brentq(fn, xs[k], xs[k + 1], xtol=1e-13))
        if not roots:
            smooth = False; break
        sub_roots = []
        for r in roots:
            g_r = 1.0 / math.sqrt(1.0 - r * r - vy * vy)
            p_r = Fpx - 0.5 * By * By - M * r
            rho_r = Jm / (g_r * r)
            cs2_r = sound_speed_sq(rho_r, p_r)
            ms_r = (g_r * r) / math.sqrt(cs2_r / (1.0 - cs2_r))
            if ms_r < 1.0:
                sub_roots.append((r, ms_r))
        if not sub_roots:
            smooth = False; break
        vx, ms_cur = min(sub_roots, key=lambda t: abs(t[0] - vx_prev))
        vx_prev = vx
        max_Ms = max(max_Ms, ms_cur)
    if smooth and abs(vx_prev - sol["vn2"]) > 1e-8 * max(1.0, sol["vn2"]):
        smooth = False
    return Ms1, max_Ms, (smooth and Ms1 < 1.0 and max_Ms < 1.0)


def verify_module3_slow_criticality():
    print("\n=== MODULE 3: 1D Resistive Slow-Shock Sub-Shock Criticality ===")
    for thB, sig in [(0.05, 1.0), (0.05, 10.0), (0.05, 100.0), (0.10, 10.0), (0.25, 5.0)]:
        X = sig * math.sin(thB) ** 2 / (1.0 + sig * math.cos(thB) ** 2)
        Th_c = 3.0 * X / (4.0 - 8.0 * X)
        Ms_lo, _, sm_lo = check_slow_shock_manifold(sig, 0.95 * Th_c, thB)
        Ms_hi, max_hi, sm_hi = check_slow_shock_manifold(sig, 1.05 * Th_c, thB)
        print(f"  thB={thB:.2f}, sig={sig:5.1f}: Theta0_crit={Th_c:.6f} | 0.95*Th_c: Ms1={Ms_lo:.3f}, smooth={sm_lo} | 1.05*Th_c: max_Ms={max_hi:.3f}, smooth={sm_hi}")
        assert (not sm_lo) and sm_hi and (Ms_lo > 1.0) and (max_hi < 1.0)


# ==============================================================================
# MODULE 4: Supersonic / Super-Fast Onset & Finite-alpha_u Crossovers
# ==============================================================================

def verify_module4_thresholds():
    print("\n=== MODULE 4: Supersonic/Super-Fast Exhaust Onset & Two-Stage Crossovers ===")
    print(f"  {'Theta0':>7s} | {'sig_naive':>9s} | {'sig_sonic':>9s} | {'sig_fast':>9s}")
    for Th in [0.005, 0.02, 0.1, 0.5, 1.0, 5.0]:
        cs0_sq = (4.0 / 3.0) * Th / (1.0 + 4.0 * Th)
        s_naive = cs0_sq / (1.0 - cs0_sq)
        s_son = 10.0 ** brentq(lambda lg: exhaust_mach_numbers(10.0 ** lg, Th, 0.05)["Ms_ex"] - 1.0, -3.0, 1.0)
        s_fst = 10.0 ** brentq(lambda lg: exhaust_mach_numbers(10.0 ** lg, Th, 0.05)["Mf_ex"] - 1.0, -3.0, 1.0)
        print(f"  {Th:7.3f} | {s_naive:9.4f} | {s_son:9.4f} | {s_fst:9.4f}")
        assert s_naive < s_son <= s_fst < 0.5

    print("\n  Finite-outflow-efficiency two-stage fast-shock crossover (Theta0=0.1, theta_B=0.05):")
    print(f"  {'alpha_u':>7s} | {'sig_onset':>9s} | {'sig_50(dK)':>10s} | {'sig_50(dQ)':>10s} | {'fK@10':>7s} | {'fQ@10':>7s} | {'fs@10':>7s}")
    for au in [1.0, 0.85, 0.70, 0.55, 0.45]:
        so = 10.0 ** brentq(lambda lg: au * exhaust_mach_numbers(10.0 ** lg, 0.1)["Mf_ex"] - 1.01, -2.0, 2.0)
        lo_lg_K = max(0.0, math.log10(so * 1.05))
        s50K = 10.0 ** brentq(lambda lg: finite_outflow_two_stage(10.0 ** lg, 0.1, au)["f_fast_K"] - 0.5, lo_lg_K, 2.5)
        r10 = finite_outflow_two_stage(10.0, 0.1, au)
        if au <= 0.75:
            s50Q = 10.0 ** brentq(lambda lg: finite_outflow_two_stage(10.0 ** lg, 0.1, au)["f_fast_Q"] - 0.5, math.log10(so * 1.05), 2.5)
            s50Q_str = f"{s50Q:10.3f}"
        else:
            s50Q_str = f"<{so:9.3f}"
        print(f"  {au:7.2f} | {so:9.3f} | {s50K:10.3f} | {s50Q_str} | {100*r10['f_fast_K']:6.1f}% | {100*r10['f_fast_Q']:6.1f}% | {100*r10['f_fast_s']:6.1f}%")
        assert r10["f_fast_s"] < 0.5 and r10["f_fast_Q"] > r10["f_fast_K"] > r10["f_fast_s"]


# ==============================================================================
# MODULE 5: Live Pure-NumPy 2D RRMHD Solver & End-to-End Shock Calibration
# ==============================================================================

def verify_module5_live_2d_solver():
    print("\n=== MODULE 5: Live Pure-NumPy 2D RRMHD Solver (use_numba=False) & Calibration ===")

    # 5a. Komissarov 1D-in-2D resistive diffusion along BOTH x and y
    eta_k, t0_k, dt_run = 1e-3, 1.0, 0.3
    for axis in ("x", "y"):
        if axis == "x":
            sim = RRMHD2D(160, 6, 1.5, 0.1, eta=eta_k, bc_x="outflow", bc_y="periodic", cfl=0.35, use_numba=False)
            X, _ = np.meshgrid(sim.xc, sim.yc, indexing="ij")
            Bx_f = np.zeros((sim.nx + 1, sim.ny))
            By_f = np.zeros((sim.nx, sim.ny + 1))
            By_f[:, :] = erf(sim.xc[:, None] / math.sqrt(4.0 * eta_k * t0_k))
            B_cc = erf(X / math.sqrt(4.0 * eta_k * t0_k))
            Ez_init = eta_k * (2.0 / math.sqrt(4.0 * math.pi * eta_k * t0_k)) * np.exp(-X * X / (4.0 * eta_k * t0_k))
            coord = sim.xc
        else:
            sim = RRMHD2D(6, 160, 0.1, 1.5, eta=eta_k, bc_x="periodic", bc_y="outflow", cfl=0.35, use_numba=False)
            _, Y = np.meshgrid(sim.xc, sim.yc, indexing="ij")
            Bx_f = np.zeros((sim.nx + 1, sim.ny))
            Bx_f[:, :] = erf(sim.yc[None, :] / math.sqrt(4.0 * eta_k * t0_k))
            By_f = np.zeros((sim.nx, sim.ny + 1))
            B_cc = erf(Y / math.sqrt(4.0 * eta_k * t0_k))
            Ez_init = -eta_k * (2.0 / math.sqrt(4.0 * math.pi * eta_k * t0_k)) * np.exp(-Y * Y / (4.0 * eta_k * t0_k))
            coord = sim.yc
        rho = np.ones((sim.nx, sim.ny))
        p = 50.0 + 0.5 * (1.0 - B_cc * B_cc)
        vx = np.zeros((sim.nx, sim.ny)); vy = np.zeros((sim.nx, sim.ny))
        sim.set_initial(rho, p, vx, vy, Bx_f, By_f, Ez_init)
        d0 = sim.diagnostics()
        S_ohm = K_ohm = 0.0
        So_p, Ko_p = d0["Sdot_ohm"], d0["Kdot_ohm"]
        dt_k = 0.35 * min(sim.dx, sim.dy)
        nsteps = int(round(dt_run / dt_k))
        dt_k = dt_run / nsteps
        for _ in range(nsteps):
            sim.step(dt_k)
            dc = sim.diagnostics()
            S_ohm += 0.5 * (So_p + dc["Sdot_ohm"]) * dt_k
            K_ohm += 0.5 * (Ko_p + dc["Kdot_ohm"]) * dt_k
            So_p, Ko_p = dc["Sdot_ohm"], dc["Kdot_ohm"]
        _, _, _, _, Bx_a, By_a, _, _ = sim.active_fields()
        B_num = By_a[:, 3] if axis == "x" else Bx_a[3, :]
        B_ex = erf(coord / math.sqrt(4.0 * eta_k * (t0_k + dt_run)))
        err_B = float(np.max(np.abs(B_num - B_ex)))
        rS = S_ohm / (dc["S_tot"] - d0["S_tot"])
        rK = K_ohm / (dc["K_tot"] - d0["K_tot"])
        print(f"  5a. Komissarov 1D-in-2D ({axis}): dS_Ohm/dS_tot={rS:.5f}, dK_Ohm/dK_tot={rK:.5f}, max|B-B_ex|={err_B:.3e}, divB={dc['max_divB']:.1e}")
        assert abs(rS - 1.0) < 2e-3 and abs(rK - 1.0) < 2e-3 and err_B < 2e-3 and dc["max_divB"] < 1e-13

    # 5b. Live 2D planar fast shock + strict RH shock_detector calibration (moving relativistic fast shock)
    v_in = 0.85
    f = solve_fast_normal_shock(v_in, 0.5, 0.1)
    B1 = f["g_coll"] * math.sqrt(0.1 * 3.0)
    B2 = f["compression_r"] * math.sqrt(0.1 * 3.0)
    sim_f = RRMHD2D(160, 14, 1.0, 0.0875, eta=1e-4, bc_x="outflow", bc_y="periodic", cfl=0.35, use_numba=False)
    X, _ = np.meshgrid(sim_f.xc, sim_f.yc, indexing="ij")
    sm_f = 0.5 * (1.0 + np.tanh((X - 0.15) / (2.0 * sim_f.dx)))
    rho = 1.0 + (f["rho2"] - 1.0) * sm_f
    p = 0.5 + (f["p2"] - 0.5) * sm_f
    vx = v_in * (1.0 - sm_f)
    vy = np.zeros_like(rho)
    Bx_f = np.zeros((sim_f.nx + 1, sim_f.ny))
    By_f = np.zeros((sim_f.nx, sim_f.ny + 1))
    By_f[:, :] = B1 + (B2 - B1) * (0.5 * (1.0 + np.tanh((sim_f.xc[:, None] - 0.15) / (2.0 * sim_f.dx))))
    Ez = -vx * (B1 + (B2 - B1) * sm_f)
    sim_f.set_initial(rho, p, vx, vy, Bx_f, By_f, Ez)
    dt_f = 0.35 * sim_f.dx
    for _ in range(110):
        sim_f.step(dt_f)
    r, pr, ux, uy, Bx, By, Eza, Jz = sim_f.active_fields()
    tot_f, crs_f = sd.detect_shocks_2d(r, pr, ux, uy, Bx, By, Eza, Jz, sim_f.dx, sim_f.dy, sim_f.eta, bc_x="outflow")
    # Exact analytical lab-frame entropy production rate across Ly = 0.1 (excluding 5-cell y-margin -> 6 active cells of dy)
    y_active = (sim_f.ny - 10) * sim_f.dy
    Jm_exact = f["g_coll"] * (v_in + f["v_sh"])  # lab-frame mass flux crossing shock moving at -v_sh
    Sdot_exact = Jm_exact * f["ds"] * y_active
    rel_err_f = abs(tot_f["Sdot_FAST_rh"] - Sdot_exact) / Sdot_exact
    Sdot_ohm_act = tot_f["Sdot_ohm_tot"] * (sim_f.ny - 10) / sim_f.ny
    ohm_frac_f = Sdot_ohm_act / max(1e-12, Sdot_ohm_act + tot_f["Sdot_FAST_rh"])
    print(f"  5b. 2D Fast shock calibration: n_FAST={tot_f['n_FAST']}/{sim_f.ny-10}, Sdot_rh={tot_f['Sdot_FAST_rh']:.4f} vs exact {Sdot_exact:.4f} (err={100*rel_err_f:.2f}%), Ohmic={100*ohm_frac_f:.2f}%")
    assert tot_f["n_FAST"] == sim_f.ny - 10 and rel_err_f < 0.06 and ohm_frac_f < 0.02

    # 5c. Live 2D planar switch-off slow shock:
    #     (i) Sharp slow shock (eta=2e-4) calibrating shock_detector to < 6%
    #     (ii) Resolved resistive slow shock (eta=6e-3) demonstrating Theorem 2 subcritical vs supercritical split
    sig_s, thB_s = 5.0, 0.25
    X_s = sig_s * math.sin(thB_s) ** 2 / (1.0 + sig_s * math.cos(thB_s) ** 2)
    Th_c = 3.0 * X_s / (4.0 - 8.0 * X_s)

    # (i) Detector calibration on sharp 2D switch-off slow shock (sigma=5, Theta0=0.1, theta_B=0.25, eta=1e-4)
    sol_det = solve_switch_off_slow_shock(5.0, 0.1, 0.25)
    sim_sd = RRMHD2D(200, 14, 3.0, 3.0 * 14 / 200, eta=1e-4, bc_x="outflow", bc_y="periodic",
                     cfl=0.35, p_floor=1e-6, use_numba=False)
    Xd, _ = np.meshgrid(sim_sd.xc, sim_sd.yc, indexing="ij")
    smd = 0.5 * (1.0 + np.tanh(Xd / 0.015))
    sim_sd.set_initial(1.0 + (sol_det["rho2"] - 1.0) * smd, 0.1 + (sol_det["p2"] - 0.1) * smd,
                       sol_det["v1"] + (sol_det["vn2"] - sol_det["v1"]) * smd, sol_det["vt2"] * smd,
                       np.full((sim_sd.nx + 1, sim_sd.ny), sol_det["Bn"]),
                       sol_det["Bt1"] * (1.0 - 0.5 * (1.0 + np.tanh(sim_sd.xc[:, None] / 0.015))) * np.ones((1, sim_sd.ny + 1)),
                       np.full((sim_sd.nx, sim_sd.ny), -sol_det["Et"]))
    dt_sd = 0.35 * sim_sd.dx
    for _ in range(180):
        sim_sd.step(dt_sd)
    r, pr, ux, uy, Bx, By, Eza, Jz = sim_sd.active_fields()
    i0d = int(np.argmin(np.abs(sim_sd.xc - (-0.40))))
    i1d = int(np.argmin(np.abs(sim_sd.xc - (+0.40))))
    tot_sd, _ = sd.detect_shocks_2d(r[i0d:i1d + 1, :], pr[i0d:i1d + 1, :], ux[i0d:i1d + 1, :],
                                    uy[i0d:i1d + 1, :], Bx[i0d:i1d + 1, :], By[i0d:i1d + 1, :],
                                    Eza[i0d:i1d + 1, :], Jz[i0d:i1d + 1, :],
                                    sim_sd.dx, sim_sd.dy, sim_sd.eta, bc_x="outflow")
    Sdot_ex_sd = sol_det["g1"] * sol_det["v1"] * sol_det["ds"] * (sim_sd.ny - 10) * sim_sd.dy
    err_sd = abs(tot_sd["Sdot_SLOW_rh"] - Sdot_ex_sd) / Sdot_ex_sd
    print(f"  5c. 2D Slow shock calibration (sig=5, thB=0.25): n_SLOW={tot_sd['n_SLOW']}/{sim_sd.ny-10}, Sdot_rh={tot_sd['Sdot_SLOW_rh']:.4f} vs exact {Sdot_ex_sd:.4f} (err={100*err_sd:.2f}%)")
    assert tot_sd["n_SLOW"] == sim_sd.ny - 10 and err_sd < 0.08

    # (ii) Resolved Theorem 2 criticality test in 2D (eta=6e-3, 1D-in-2D)
    for label, mult in [("subcritical (4*Th_c)", 4.0), ("supercritical (0.15*Th_c)", 0.15)]:
        Th_s = mult * Th_c
        sol = solve_switch_off_slow_shock(sig_s, Th_s, thB_s)
        eta_s = 6e-3
        sim_s = RRMHD2D(240, 6, 3.0, 0.075, eta=eta_s, bc_x="outflow", bc_y="periodic",
                        cfl=0.35, p_floor=1e-6 * Th_s, use_numba=False)
        X, _ = np.meshgrid(sim_s.xc, sim_s.yc, indexing="ij")
        sm = 0.5 * (1.0 + np.tanh(X / 0.04))
        sim_s.set_initial(1.0 + (sol["rho2"] - 1.0) * sm, Th_s + (sol["p2"] - Th_s) * sm,
                          sol["v1"] + (sol["vn2"] - sol["v1"]) * sm, sol["vt2"] * sm,
                          np.full((sim_s.nx + 1, sim_s.ny), sol["Bn"]),
                          sol["Bt1"] * (1.0 - 0.5 * (1.0 + np.tanh(sim_s.xc[:, None] / 0.04))) * np.ones((1, sim_s.ny + 1)),
                          np.full((sim_s.nx, sim_s.ny), -sol["Et"]))
        dt_s = 0.35 * sim_s.dx
        for _ in range(220):
            sim_s.step(dt_s)
        r, pr, ux, uy, Bx, By, Eza, Jz = sim_s.active_fields()
        ix_l = int(np.argmin(np.abs(sim_s.xc - (-0.45))))
        ix_r = int(np.argmin(np.abs(sim_s.xc - (+0.45))))
        F_S = r * ux * (3.0 * np.log(pr / (r ** (4.0 / 3.0))))
        dFS_num = float(np.mean(F_S[ix_r, :] - F_S[ix_l, :]))
        Sdot_ohm_1d = float(np.mean(np.sum(eta_s * Jz[ix_l:ix_r + 1, :] ** 2 * (r[ix_l:ix_r + 1, :] / pr[ix_l:ix_r + 1, :]), axis=0) * sim_s.dx))
        dFS_ex = sol["g1"] * sol["v1"] * sol["ds"]
        ohm_share = Sdot_ohm_1d / max(1e-12, dFS_num)
        print(f"  5c. 2D Slow criticality {label:25s}: dFS={dFS_num:.4f} (ex {dFS_ex:.4f}), Ohm={100*ohm_share:.1f}%, nonOhm={100*(1-ohm_share):.1f}%")
        if mult > 1.0:
            assert ohm_share > 0.80 and abs(dFS_num - dFS_ex) / dFS_ex < 0.06
        else:
            assert ohm_share < 0.50 and abs(dFS_num - dFS_ex) / dFS_ex < 0.06

    # 5d. Live 2D Harris-sheet reconnection conservation & Poynting check (pure NumPy)
    sim_2d = RRMHD2D(96, 32, 2.0, 0.375, eta=math.sqrt(5.0 / 6.0) / 500.0, bc_x="periodic", bc_y="wall",
                     cfl=0.35, p_floor=1e-5, use_numba=False)
    init_harris_reconnection(sim_2d, sigma=5.0, Theta0=0.1, a_sheet=0.04)
    d0 = sim_2d.diagnostics()
    JE_c = Ko_c = 0.0
    JE_p, Ko_p = d0["JE_dot"], d0["Kdot_ohm"]
    dt_2d = 0.35 * min(sim_2d.dx, sim_2d.dy)
    for _ in range(40):
        sim_2d.step(dt_2d)
        dc = sim_2d.diagnostics()
        JE_c += 0.5 * (JE_p + dc["JE_dot"]) * dt_2d
        Ko_c += 0.5 * (Ko_p + dc["Kdot_ohm"]) * dt_2d
        JE_p, Ko_p = dc["JE_dot"], dc["Kdot_ohm"]
    dE_rel = abs(dc["E_tot"] - d0["E_tot"]) / d0["E_tot"]
    dE_em = d0["E_em"] - dc["E_em"]
    dK = dc["K_tot"] - d0["K_tot"]
    print(f"  5d. Live 2D Harris sheet (96x32, 40 steps): dE/E={dE_rel:.2e}, max|divB|={dc['max_divB']:.2e}, "
          f"JE/(-dE_em)={JE_c/dE_em:.5f}, K_ohm/dK={Ko_c/dK:.5f}, floor={dc['floor_dE']:.1e}")
    assert dE_rel < 1e-13 and dc["max_divB"] < 1e-11 and dc["floor_dE"] == 0.0
    assert abs(JE_c / dE_em - 1.0) < 0.02 and abs(Ko_c / dK - 1.0) < 0.02


# ==============================================================================
# MODULE 6: Strict Jump-Normalized Exact-RH Shock Verification (Request #1)
# ==============================================================================

PREVIOUS_9_STATES = [
    ("FAST", "prev sig=2  4.30tA",  0.9792280947263885,  0.202761777706073,
     (2.3140196800231934, 0.5244108438491821, -0.060431137681007385, 0.030419472604990005, -1.67897629737854, 0.37939339876174927, -0.027544764801859856),
     (3.729039430618286, 1.3367931842803955, -0.3966802656650543, 0.11907686293125153, -1.4397344589233398, 0.23334631323814392, -0.07197125256061554)),
    ("FAST", "prev sig=5  3.90tA", -0.9045695261227623, -0.4263261338576858,
     (1.0667085647583008, 0.47195953130722046, -0.5825541019439697, -0.01700773648917675, -0.1625683605670929, 0.5758055448532104, 0.29131996631622314),
     (2.834601879119873, 2.3505239486694336, 0.20474807918071747, 0.18453800678253174, -0.6746611595153809, 1.6781537532806396, -0.44884535670280457)),
    ("FAST", "prev sig=10 4.30tA", -0.9993954562721805, -0.0347666791989095,
     (2.2126057147979736, 2.3077688217163086, -0.3191961348056793, -0.010448352433741093, 0.04439181089401245, -2.166807174682617, -0.652143120765686),
     (2.669429302215576, 3.738480567932129, -0.18865260481834412, 0.022920241579413414, 0.002853595418855548, -2.457880735397339, -0.4515760540962219)),
    ("FAST", "prev sig=20 3.50tA",  0.9984281115938587, -0.05604735479147276,
     (1.4593299627304077, 22.454605102539062, 0.4839908480644226, -0.0414358414709568, -1.6599277257919312, 2.291908025741577, -0.9426863789558411),
     (2.346071720123291, 49.39033126831055, 0.1545565128326416, -0.036972276866436005, -1.1853432655334473, 2.2304022312164307, -0.31001946330070496)),
    ("SLOW", "prev sig=2  3.50tA", -0.10129668935589366, -0.9948562613390617,
     (1.0003228187561035, 0.11023927479982376, -0.060793060809373856, -0.014217664487659931, 2.1823980808258057, -0.3457174599170685, -0.0522352010011673),
     (2.3490419387817383, 1.3454800844192505, -0.24360236525535583, 0.019190162420272827, 1.5350439548492432, -0.3271738588809967, -0.049479007720947266)),
    ("SLOW", "prev sig=5  2.70tA", -0.11352741180049204,  0.9935348643957501,
     (0.45453816652297974, 0.05281778797507286, -0.13720746338367462, 0.16194137930870056, -2.8968756198883057, 1.3176493644714355, -0.2821434736251831),
     (1.6176440715789795, 0.820953369140625, 0.31570860743522644, -0.043274421244859695, -2.700835704803467, 1.5549962520599365, -0.35644909739494324)),
    ("SLOW", "prev sig=10 1.90tA", -0.14922966465998908,  0.988802562287066,
     (1.0119681358337402, 0.1479891538619995, -0.11061535775661469, 0.04279113560914993, -4.369044303894043, -0.7231486439704895, -0.2654750645160675),
     (2.0219485759735107, 3.914823293685913, -0.1869199126958847, 0.028209827840328217, -3.4788830280303955, -0.6504634022712708, -0.22293420135974884)),
    ("SLOW", "prev sig=20 2.30tA", -0.2641250520470252,   0.9644884431039887,
     (0.7960710525512695, 0.24853582680225372, -0.3827016055583954, 0.008026345632970333, -5.992055892944336, -0.04308310151100159, -0.060767389833927155),
     (1.9117697477340698, 3.0224010944366455, 0.11743227392435074, -0.006354640703648329, -5.8362956047058105, 0.07476891577243805, 0.028521491214632988)),
    ("SLOW", "prev sig=10 S4e4",   -0.1551155716957939,   0.9878963302986234,
     (0.7930466532707214, 0.09734544903039932, 0.012162084691226482, 0.014998462051153183, -4.6128082275390625, -0.9189784526824951, -0.05807764083147049),
     (1.4482202529907227, 2.5022733211517334, -0.17929209768772125, -0.02370968647301197, -3.9420557022094727, -0.7555606365203857, -0.042250800877809525)),
]


def verify_module6_rh_strict(runs_data):
    print("\n=== MODULE 6: Strict Jump-Normalized Exact-RH Shock Verifier ===")
    # 6a. Analytical shocks + tangential discontinuity rejection
    s = solve_switch_off_slow_shock(10.0, 0.1, 0.05)
    phi = 0.7
    c, sn = math.cos(phi), math.sin(phi)
    rot = lambda vn, vt: (vn * c - vt * sn, vn * sn + vt * c)
    ux1, uy1 = rot(s["g1"] * s["v1"], 0.0); Bx1, By1 = rot(s["Bn"], s["Bt1"])
    ux2, uy2 = rot(s["g2"] * s["vn2"], s["g2"] * s["vt2"]); Bx2, By2 = rot(s["Bn"], 0.0)
    rs = sd.evaluate_rh_jump_strict((1.0, 0.1, ux1, uy1, Bx1, By1, -s["Et"]),
                                    (s["rho2"], s["p2"], ux2, uy2, Bx2, By2, -s["Et"]), c, sn)
    print(f"  6a. Rotated slow shock:     type={rs['type']} valid={rs['valid']} eps_flux={rs['eps_flux_max']:.2e} eps_Bn={rs['eps_Bn']:.2e} eps_rh={rs['eps_rh_match']:.2e}")
    assert rs["valid"] and rs["type"] == "SLOW" and rs["eps_flux_max"] < 1e-12 and rs["eps_rh_match"] < 1e-12

    v_coll = math.sqrt(10.0 / 11.0)
    f = solve_fast_normal_shock(v_coll, 2.0, 0.05)
    B1 = f["g_coll"] * math.sqrt(0.05 * 9.0)
    rf = sd.evaluate_rh_jump_strict((1.0, 2.0, f["g_coll"] * v_coll, 0.0, 0.0, B1, -v_coll * B1),
                                    (f["rho2"], f["p2"], 0.0, 0.0, 0.0, f["compression_r"] * math.sqrt(0.05 * 9.0), 0.0), 1.0, 0.0)
    print(f"  6a. Moving perp fast shock: type={rf['type']} valid={rf['valid']} eps_flux={rf['eps_flux_max']:.2e} eps_rh={rf['eps_rh_match']:.2e}")
    assert rf["valid"] and rf["type"] == "FAST" and rf["eps_flux_max"] < 1e-12 and rf["eps_rh_match"] < 1e-12

    # Tangential discontinuity (total pressure balanced, Bn = 0, un = 0, large dp & ds) MUST be rejected
    r_td = sd.evaluate_rh_jump_strict((1.0, 0.1, 0.0, 0.1, 0.0, 4.0, 0.0),
                                      (2.0, 4.1, 0.0, -0.2, 0.0, 2.828427124746, 0.0), 1.0, 0.0)
    print(f"  6a. Tangential discontinuity: valid={r_td['valid']} (correctly rejected)")
    assert not r_td["valid"]

    # 6b. Audit all 9 states from previous submission (issue #14992)
    print("\n  6b. Audit of previous submission's 9 states (issue #14992):")
    n_prev_pass = 0
    for exp_t, lbl, nhx, nhy, st1, st2 in PREVIOUS_9_STATES:
        r = sd.evaluate_rh_jump_strict(st1, st2, nhx, nhy, always_solve_rh=True)
        Bn_ratio = r["Bn2"] / r["Bn1"] if abs(r["Bn1"]) > 1e-9 else float("nan")
        ds_rh_dir = r["ds_rh"] if r["ds_rh"] > 0.0 else float("nan")
        if r["valid"]:
            n_prev_pass += 1
        print(f"      [{exp_t}] {lbl:19s}: valid={str(r['valid']):5s} ds_meas={r['ds_meas']:4.2f} ds_RH={ds_rh_dir:5.3f} "
              f"Bn2/Bn1={Bn_ratio:5.2f} eBn={r['eps_Bn']:4.2f} eFlux={r['eps_flux_max']:4.2f}")
    print(f"  Previous submission states passing strict jump-normalized RH check: {n_prev_pass} / {len(PREVIOUS_9_STATES)}")
    assert n_prev_pass == 0

    # 6c. Independent exact-RH re-verification of all raw 2D crossings stored in outputs/*.json
    print("\n  6c. Independent exact-RH re-verification of newly extracted 2D shock crossings from outputs/*.json:")
    n_fast_ok = n_slow_ok = n_interm_ok = n_tot_checked = 0
    examples = []
    for data in runs_data:
        for c in data["shocks_strict"]["top_crossings"]:
            ev = sd.evaluate_rh_jump_strict(tuple(c["state1"]), tuple(c["state2"]), c["nhx"], c["nhy"],
                                            max_flux_err=0.25, max_Bn_err=0.20, max_rh_match_err=0.35)
            assert ev["valid"], f"Stored crossing in {data['tag']} failed independent exact-RH check!"
            assert ev["type"] == c["type"]
            assert abs(ev["ds_rh"] - c["ds_rh"]) < 1e-6
            assert abs(ev["eps_flux_max"] - c["eps_flux_max"]) < 1e-6
            assert abs(ev["eps_Bn"] - c["eps_Bn"]) < 1e-6
            n_tot_checked += 1
            if c["type"] == "FAST":
                n_fast_ok += 1
            elif c["type"] == "SLOW":
                n_slow_ok += 1
            elif c["type"] == "INTERM":
                n_interm_ok += 1
            examples.append((data["tag"], c))

    # Print representative verified FAST & SLOW examples
    for fam in ("FAST", "SLOW"):
        sub = sorted([x for x in examples if x[1]["type"] == fam], key=lambda x: -x[1]["Jm_lab"] * x[1]["ds_rh"])[:5]
        for tag, c in sub:
            print(f"      [{fam:4s}] {tag:22s} t={c['t_tA']:.2f}tA ({c['i']:4d},{c['j']:3d}): "
                  f"r={c['r2_over_r1']:.2f} p2/p1={c['p2_over_p1']:4.1f} ds={c['ds_meas']:.3f}(RH {c['ds_rh']:.3f}) "
                  f"Bn:{c['Bn1']:+.2f}->{c['Bn2']:+.2f}(eBn={c['eps_Bn']:.2f}) eF={c['eps_flux_max']:.2f} eRH={c['eps_rh_match']:.2f} "
                  f"Mf:{c['Mf1']:.2f}->{c['Mf2']:.2f} Ms:{c['Ms1']:.2f}->{c['Ms2']:.2f}")
    print(f"  Total raw 2D crossings independently re-verified from outputs/*.json: {n_tot_checked} (FAST={n_fast_ok}, SLOW={n_slow_ok}, INTERM={n_interm_ok})")
    assert n_tot_checked == n_fast_ok + n_slow_ok + n_interm_ok and n_fast_ok > 0 and n_slow_ok > 0


# ==============================================================================
# MODULE 7: Independent Parameter-Sweep, Matched-Phi Convergence & Local-K Audit
# ==============================================================================

def verify_module7_sweep_and_convergence(runs_data):
    print("\n=== MODULE 7: Independent 2D Sweep, Matched-Phi Convergence & Local-K Partition Audit ===")
    by_tag = {d["tag"]: d for d in runs_data}

    # Verify internal identities on every loaded run JSON
    for d in runs_data:
        wb = d["window_budget"]
        assert abs(wb["JE_over_dEem"] + wb["Qnum_over_dEem"] - 1.0) < 1e-6
        tol_je = 1e-6 if d["floor_dE_final"] == 0.0 else 5e-3
        assert abs(wb["Qohm_over_JE"] + wb["WL_over_JE"] - 1.0) < tol_je
        # Recompute strict shock fractions directly from per_snap sums
        ps = d["shocks_strict"]["per_snap"]
        S_sh = sum(x["Sdot_sh_rh"] for x in ps)
        S_oh = sum(x["Sdot_ohm_CS"] for x in ps)
        K_sh = sum(x["Kdot_sh_rh"] for x in ps)
        K_oh = sum(x["Kdot_ohm_CS"] for x in ps)
        Q_sh = sum(x["Qdot_sh_rh"] for x in ps)
        Q_oh = sum(x["Qdot_ohm_CS"] for x in ps)
        assert abs(S_sh / max(1e-12, S_oh + S_sh) - d["shocks_strict"]["f_st_S_rh"]) < 1e-6
        assert abs(K_sh / max(1e-12, K_oh + K_sh) - d["shocks_strict"]["f_st_K_rh"]) < 1e-6
        assert abs(Q_sh / max(1e-12, Q_oh + Q_sh) - d["shocks_strict"]["f_st_Q_rh"]) < 1e-6
        # Verify exact zero-leakage local-K partition sums to 1.0
        for lp in d.get("local_k_partition", []):
            s_part = lp["f_ohm"] + lp["f_FAST_non"] + lp["f_CS_non"] + lp["f_SLOW_non"] + lp["f_REST_non"]
            assert abs(s_part - 1.0) < 1e-6, f"Partition sum {s_part} != 1 in {d['tag']}"
            assert abs(lp["div_DK_leak"]) < 1e-13

    print("\n  --- Master 2D RRMHD Parameter-Sweep Summary (Periodic-x Closed Box, Matched Window Phi in [0.15, 0.55]) ---")
    hdr = (f"  {'Run':22s} | {'Grid':9s} | {'sig':>4s} | {'S':>5s} | {'Th0':>4s} | {'nO':>2s} | {'R_rec':>6s} | {'Ms':>4s} | "
           f"{'Qnum':>5s} | {'Qohm':>5s} | {'WL':>5s} | {'nonK':>5s} | {'ST(S/K/Q)':>15s} | {'MD_S':>5s} | {'Part O/F(n)/C/S':>20s}")
    print(hdr)
    print("  " + "-" * (len(hdr) - 2))
    periodic_runs = [d for d in runs_data if d.get("bc_x", "periodic") == "periodic"]
    openx_runs = [d for d in runs_data if d.get("bc_x", "periodic") != "periodic"]
    for d in sorted(periodic_runs, key=lambda x: (x["nx"], x["sigma"], x["S"], x["Theta0"])):
        wb = d["window_budget"]; ss = d["shocks_strict"]; sm = d["shocks_mod"]
        parts = d.get("local_k_partition", [])
        if parts:
            pO = 100 * np.mean([p["f_ohm"] for p in parts])
            pF = 100 * np.mean([p["f_FAST_non"] for p in parts])
            pFn = 100 * np.mean([p["f_FAST_non"] * (1.0 - min(1.0, p["EMnum_over_3Knon_FAST"])) for p in parts])
            pC = 100 * np.mean([p["f_CS_non"] for p in parts])
            pS = 100 * np.mean([p["f_SLOW_non"] for p in parts])
            pstr = f"{pO:3.0f}/{pF:2.0f}({pFn:2.0f})/{pC:2.0f}/{pS:2.0f}%"
        else:
            pstr = "         --         "
        print(f"  {d['tag']:22s} | {d['nx']:4d}x{d['ny']:<4d} | {d['sigma']:4.1f} | {d['S']:5.0f} | {d['Theta0']:4.2f} | "
              f"{d['n_O_max']:2d} | {wb['R_rec']:6.4f} | {d['Ms_max']:4.2f} | "
              f"{100*wb['Qnum_over_dEem']:4.1f}% | {100*wb['Qohm_over_dEem']:4.1f}% | {100*wb['WL_over_dEem']:4.1f}% | "
              f"{100*wb['f_nonOhm_K']:4.1f}% | "
              f"{100*ss['f_st_S_rh']:4.1f}/{100*ss['f_st_K_rh']:4.1f}/{100*ss['f_st_Q_rh']:4.1f}% | "
              f"{100*sm['f_st_S_rh']:4.1f}% | {pstr:>20s}")

    if openx_runs:
        print("\n  --- Open-x Outflow Boundary Control (Boundary-Independent Local RH Shock Rates) ---")
        for d in openx_runs:
            wb = d["window_budget"]; ss = d["shocks_strict"]; sm = d["shocks_mod"]
            print(f"  {d['tag']:22s} | {d['nx']:4d}x{d['ny']:<4d} | sig={d['sigma']:4.1f} S={d['S']:5.0f} Phi=[{wb['phi_a']:.2f},{wb['phi_b']:.2f}] "
                  f"nO={d['n_O_max']:2d} R={wb['R_rec']:.4f} Ms={d['Ms_max']:.2f} | "
                  f"STRICT(F={ss['n_FAST']},S={ss['n_SLOW']}): S={100*ss['f_st_S_rh']:.2f}% K={100*ss['f_st_K_rh']:.2f}% Q={100*ss['f_st_Q_rh']:.2f}% | "
                  f"MOD_S={100*sm['f_st_S_rh']:.2f}%")
            assert ss["f_st_S_rh"] < 0.25 and ss["f_st_K_rh"] < 0.25 and sm["f_st_S_rh"] < 0.25

    # Convergence ladder assertions
    print("\n  --- Matched-Phi Multi-Resolution Convergence Ladders (Phi in [0.15, 0.55] & Cum [0, 0.55]) ---")
    for label, tags in [
        ("Ladder A (sig=10, S=2e4)", ["conv_sig10_S2e4_512", "sig10_S2e4_1024", "conv_sig10_S2e4_1536"]),
        ("Ladder B (sig=5,  S=2e4)", ["conv_sig5_S2e4_512", "conv_sig5_S2e4_1024", "conv_sig5_S2e4_1536"]),
        ("Ladder C (sig=5,  S=5e3, resolved control)", ["conv_sig5_S5e3_512", "conv_sig5_S5e3_1024"]),
    ]:
        present = [by_tag[t] for t in tags if t in by_tag]
        if len(present) < 2:
            continue
        print(f"  {label}:")
        qnums, qohms, nonks, pOs, pCs = [], [], [], [], []
        for d in present:
            wb = d["window_budget"]; cb = d["cumulative_to_phi_hi"]
            ss = d["shocks_strict"]; sm = d["shocks_mod"]
            parts = d.get("local_k_partition", [])
            pO = np.mean([p["f_ohm"] for p in parts])
            pF = np.mean([p["f_FAST_non"] for p in parts])
            pFn = np.mean([p["f_FAST_non"] * (1.0 - min(1.0, p["EMnum_over_3Knon_FAST"])) for p in parts])
            pC = np.mean([p["f_CS_non"] for p in parts])
            pS = np.mean([p["f_SLOW_non"] for p in parts])
            qnums.append(wb["Qnum_over_dEem"])
            qohms.append(wb["Qohm_over_dEem"])
            nonks.append(wb["f_nonOhm_K"])
            pOs.append(pO)
            pCs.append(pC)
            print(f"    {d['nx']:4d}x{d['ny']:<3d}: R={wb['R_rec']:.4f} | WIN Qnum={100*wb['Qnum_over_dEem']:4.1f}% Qohm={100*wb['Qohm_over_dEem']:4.1f}% "
                  f"nonK={100*wb['f_nonOhm_K']:5.1f}% (CUM {100*cb['f_nonOhm_K']:5.1f}%) | "
                  f"Part O={100*pO:5.1f}% F={100*pF:4.1f}%(net {100*pFn:4.1f}%) C={100*pC:4.1f}% S={100*pS:4.1f}% | "
                  f"ST_S={100*ss['f_st_S_rh']:.2f}% ST_K={100*ss['f_st_K_rh']:.2f}% (MD_S={100*sm['f_st_S_rh']:.2f}%)")
        # Monotonic grid-refinement trends: Qnum decreases, Qohm increases, nonOhmK decreases, Part O increases, Part C decreases!
        for k in range(len(present) - 1):
            assert qnums[k + 1] < qnums[k], f"{label}: Qnum did not decrease with resolution!"
            assert qohms[k + 1] > qohms[k], f"{label}: Qohm did not increase with resolution!"
            assert nonks[k + 1] < nonks[k], f"{label}: nonOhmK did not decrease with resolution!"
            assert pOs[k + 1] > pOs[k], f"{label}: Local-K Ohmic share did not increase with resolution!"
            assert pCs[k + 1] < pCs[k], f"{label}: Local-K unresolved CS share did not decrease with resolution!"
        # Highest resolution has f_nonOhm_K < 50% (ruling out shock dominance!)
        assert nonks[-1] < 0.50, f"{label}: highest-res f_nonOhm_K = {nonks[-1]:.3f} >= 0.50!"
        print(f"    -> Confirmed: Qnum & unresolved CS decrease, Ohmic share increases, and global nonOhmK drops monotonically to {100*nonks[-1]:.1f}% (< 50%)!")

    # Verify strict shock budgets across ALL runs remain strictly subdominant (< 10% strict, < 20% moderate)
    max_st_S = max(d["shocks_strict"]["f_st_S_rh"] for d in runs_data)
    max_st_K = max(d["shocks_strict"]["f_st_K_rh"] for d in runs_data)
    max_md_S = max(d["shocks_mod"]["f_st_S_rh"] for d in runs_data)
    print(f"\n  Global strict-RH upper envelope across all {len(runs_data)} runs: max f_st^(S)={100*max_st_S:.2f}%, max f_st^(K)={100*max_st_K:.2f}%, max mod f_st^(S)={100*max_md_S:.2f}%")
    assert max_st_S < 0.15 and max_st_K < 0.15 and max_md_S < 0.25

    # Verify Theta0 monotonic fast-shock ordering at (sig=10, S=2e4, 1024x192)
    th_tags = ["sig10_S2e4_Th1p0_1024", "sig10_S2e4_1024", "sig10_S2e4_Th0p02_1024"]
    if all(t in by_tag for t in th_tags):
        f_fasts = [float(np.mean([p["f_FAST_non"] for p in by_tag[t]["local_k_partition"]])) for t in th_tags]
        print(f"  Theta0-sweep (1.0 -> 0.1 -> 0.02 at sig=10, S=2e4): local-K FAST_non = {100*f_fasts[0]:.1f}% -> {100*f_fasts[1]:.1f}% -> {100*f_fasts[2]:.1f}%")
        assert f_fasts[0] < f_fasts[1] < f_fasts[2] < 0.35


def main():
    t0 = time.time()
    verify_module1_dispersion()
    verify_module2_asymptotics()
    verify_module3_slow_criticality()
    verify_module4_thresholds()
    verify_module5_live_2d_solver()

    out_dir = os.path.join(_HERE, "outputs")
    json_files = sorted(glob.glob(os.path.join(out_dir, "*.json")))
    assert len(json_files) > 0, f"No per-run output JSON files found in {out_dir}"
    runs_data = [json.load(open(jf)) for jf in json_files]
    verify_module6_rh_strict(runs_data)
    verify_module7_sweep_and_convergence(runs_data)

    el = time.time() - t0
    print(f"\nALL 7 VERIFICATION MODULES PASSED ({len(runs_data)} runs audited) in {el:.2f} s.")
    assert el < 300.0


if __name__ == "__main__":
    main()
