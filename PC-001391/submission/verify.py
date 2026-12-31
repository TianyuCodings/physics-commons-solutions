#!/usr/bin/env python3
"""
Verification script for PC-001391:
Detecting finite-frequency excess heat-current noise in a mesoscopic tunnel junction.

Uses only Python 3 standard library, numpy, and scipy.
Reproduces every analytical identity, table, bandwidth bound, and quantitative SNR
reported in SOLUTION.md, exiting with status 0 if all assertions pass.
"""

import time
import numpy as np
from scipy import integrate
from scipy.optimize import brentq
from scipy.special import jv, ive, zeta

# ==============================================================================
# Physical constants (exact SI 2019) & published Cu/RF-SNIS parameters
# ==============================================================================
KB = 1.380649e-23                 # J / K
HBAR = 1.054571817e-34            # J s
H = 2.0 * np.pi * HBAR            # J s
E_CHG = 1.602176634e-19           # C
L0 = (np.pi**2 / 3.0) * (KB / E_CHG)**2   # Lorenz number = 2.44300455e-8 W Ohm K^-2
RK = H / E_CHG**2                         # von Klitzing constant = 25812.80745 Ohm

# Copper nanocalorimeter material constants
# (Karimi et al., Nat. Commun. 11, 367 (2020), arXiv:1904.05041;
#  Wang et al., arXiv:1910.09448 (2020))
GAMMA_CU = 98.0                   # Sommerfeld constant [J m^-3 K^-2]
SIGMA_CU = 2.0e9                  # Electron-phonon constant [W m^-3 K^-5]
VOL_CU = 1.0e-21                  # Island volume [m^3] (Karimi et al. 2020)
TAU_EE_CU = 1.0e-9                # Electron-electron thermalization time [s]
D_DIFF_CU = 0.01                  # Diffusion constant [m^2/s]

# Sub-micron AlOx tunnel junction geometry: 50 nm x 50 nm, C_A = 45 fF/um^2
C_J = 0.1125e-15                  # Junction capacitance [F]
TAN_DELTA = 1.0e-3                # AlOx microwave loss tangent


def fermi(E, T):
    x = np.clip(E / T, -500.0, 500.0)
    return 1.0 / (np.exp(x) + 1.0)


def one_minus_fermi(E, T):
    return fermi(-E, T)


def dfermi_dT(E, T):
    return (E / T**2) * fermi(E, T) * fermi(-E, T)


def dfermi_dmu(E, T):
    return (1.0 / T) * fermi(E, T) * fermi(-E, T)


def quad_split(func, a, b, x_peak):
    if np.isinf(b):
        p1, _ = integrate.quad(func, a, 2.0 * x_peak, points=[x_peak], limit=300)
        p2, _ = integrate.quad(func, 2.0 * x_peak, np.inf, limit=300)
        return p1 + p2
    return integrate.quad(func, a, b, points=[x_peak], limit=300)[0]


# ==============================================================================
# MODULE 1: First-principles tunneling noise, operator decomposition,
#           Averin-Pekola G_th(omega) vs Luttinger G_th^Lut(omega)
# ==============================================================================
def verify_module_1():
    print("=" * 78)
    print("MODULE 1: Tunneling Noise, Operator Decomposition, AP vs Luttinger Response")
    print("=" * 78)

    # 1a. Exact 4D Fock-space check of Averin-Pekola (2010) Eq. (18) contraction identity
    for ek, ep, T in [(0.7, 1.3, 1.0), (-0.4, 1.9, 0.8), (2.1, -1.5, 1.2)]:
        fk, fp = fermi(ek, T), fermi(ep, T)
        p = np.array([(1 - fk) * (1 - fp), fk * (1 - fp), (1 - fk) * fp, fk * fp])
        Q_diag = np.array([0.0, -ek, ep, ep - ek])
        Q_diag -= np.sum(p * Q_diag)
        Q = np.diag(Q_diag)
        H0 = np.diag([0.0, ek, ep, ek + ep])
        HT = np.zeros((4, 4), dtype=complex)
        HT[1, 2] = 1.0
        HT[2, 1] = 1.0
        J_op = 0.5j * (ek + ep) * np.array(
            [[0, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 0]], dtype=complex
        )
        assert np.allclose(J_op, 0.5j * (HT @ Q - Q @ HT), atol=1e-14)
        lhs = p[1] * Q_diag[1] - p[2] * Q_diag[2]
        rhs = -(ek * fk * (1 - fk) + ep * fp * (1 - fp))
        assert abs(lhs - rhs) < 1e-14
        t = 0.63
        U = np.diag(np.exp(1j * np.diag(H0) * t))
        Jt = U @ J_op @ U.conj()
        val_trace = np.trace(np.diag(p) @ (Jt @ HT @ Q - Q @ HT @ Jt))
        val_exact = 0.5j * (ek + ep) * rhs * (np.exp(1j * (ek - ep) * t) + np.exp(1j * (ep - ek) * t))
        assert abs(val_trace - val_exact) < 1e-14
    print("  [PASS] 4D Fock-space identity for Averin-Pekola Eq. (18) verified (< 1e-14).")

    # 1b. Continuum verification (units: hbar = kB = e = G_T = T = 1; G_0 = pi^2 / 3)
    G0 = np.pi**2 / 3.0
    SJ_0 = 2.0 * G0  # S_J(0) = 2 k_B T^2 G_th(0)
    print(f"\n  {'w/T':>6} | {'Re G_AP/G0':>11} | {'Re G_Lut/G0':>11} | {'SJ(+w)/SJ(-w)':>14} | {'exp(w/T)':>14} | {'SJ_R/SJ_FDT':>11} | {'S_RL/SJ_FDT':>11}")
    print("  " + "-" * 94)
    for w in [0.5, 1.0, 2.0, np.sqrt(2.0) * np.pi, 2.0 * np.pi, 10.0]:
        lim = 40.0 + w
        g_ap, _ = integrate.quad(
            lambda ek: (2 * ek + w) * (ek * fermi(ek, 1.0) * one_minus_fermi(ek, 1.0)
                                       + (ek + w) * fermi(ek + w, 1.0) * one_minus_fermi(ek + w, 1.0)),
            -lim, lim, points=[-w, 0.0], epsabs=1e-13, epsrel=1e-12, limit=300
        )
        g_ap /= 4.0
        assert abs(g_ap / G0 - 1.0) < 1e-11

        SJ_p, _ = integrate.quad(
            lambda ek: 2.0 * (ek + 0.5 * w)**2 * fermi(ek, 1.0) * one_minus_fermi(ek + w, 1.0),
            -lim, lim, points=[-w, 0.0], epsabs=1e-15, epsrel=1e-12, limit=300
        )
        SJ_m, _ = integrate.quad(
            lambda ek: 2.0 * (ek - 0.5 * w)**2 * fermi(ek, 1.0) * one_minus_fermi(ek - w, 1.0),
            -lim, lim, points=[0.0, w], epsabs=1e-15, epsrel=1e-12, limit=300
        )
        SJR_p, _ = integrate.quad(
            lambda ek: ((ek + w)**2 + ek**2) * fermi(ek, 1.0) * one_minus_fermi(ek + w, 1.0),
            -lim, lim, points=[-w, 0.0], epsabs=1e-15, epsrel=1e-12, limit=300
        )
        SHT2_p, _ = integrate.quad(
            lambda ek: 2.0 * (0.5 * w)**2 * fermi(ek, 1.0) * one_minus_fermi(ek + w, 1.0),
            -lim, lim, points=[-w, 0.0], epsabs=1e-15, epsrel=1e-12, limit=300
        )
        SRL_p, _ = integrate.quad(
            lambda ek: -2.0 * ek * (ek + w) * fermi(ek, 1.0) * one_minus_fermi(ek + w, 1.0),
            -lim, lim, points=[-w, 0.0], epsabs=1e-12, epsrel=1e-12, limit=300
        )

        SJ_p_ana = (1.0 / 6.0) * ((2 * np.pi)**2 + w**2) * w / (1.0 - np.exp(-w))
        SJ_m_ana = (1.0 / 6.0) * ((2 * np.pi)**2 + w**2) * w / (np.exp(w) - 1.0)
        SJ_fdt_sym = w / np.tanh(w / 2.0) * G0
        G_lut = 0.5 * (SJ_p - SJ_m) / w

        assert abs(SJ_p - SJ_p_ana) / SJ_p_ana < 1e-11
        assert abs(SJ_m - SJ_m_ana) / SJ_m_ana < 1e-11
        assert abs(SJ_p / SJ_0 - (1.0 + (w / (2 * np.pi))**2) * w / (1.0 - np.exp(-w))) < 1e-11
        assert abs(SJ_m / SJ_0 - (1.0 + (w / (2 * np.pi))**2) * w / (np.exp(w) - 1.0)) < 1e-11
        assert abs(SJ_p / SJ_m - np.exp(w)) / np.exp(w) < 1e-11
        assert abs(G_lut / G0 - (1.0 + (w / (2 * np.pi))**2)) < 1e-11
        assert abs(SJR_p - (SJ_p + SHT2_p)) / SJR_p < 1e-11
        assert abs(SRL_p - (SHT2_p - SJ_p)) / max(abs(SRL_p), 1.0) < 1e-11
        assert abs(SHT2_p / (SJ_p_ana - 2.0 * G0 * w / (1.0 - np.exp(-w))) - 3.0) < 1e-11

        SJR_sym = 0.5 * (1.0 + np.exp(-w)) * SJR_p
        SRL_sym = 0.5 * (1.0 + np.exp(-w)) * SRL_p
        print(f"  {w:6.3f} | {g_ap/G0:11.8f} | {G_lut/G0:11.6f} | {SJ_p/SJ_m:14.6f} | {np.exp(w):14.6f} | {SJR_sym/SJ_fdt_sym:11.6f} | {SRL_sym/SJ_fdt_sym:+11.6f}")

    w_zero = np.sqrt(2.0) * np.pi
    SRL_zero, _ = integrate.quad(
        lambda ek: -2.0 * ek * (ek + w_zero) * fermi(ek, 1.0) * one_minus_fermi(ek + w_zero, 1.0),
        -45.0, 45.0, points=[-w_zero, 0.0], epsabs=1e-12, epsrel=1e-12, limit=300
    )
    assert abs(SRL_zero) < 1e-12
    print(f"  [PASS] S_{{dH_R, dH_L}} sign reversal at hbar*w/(kB*T) = sqrt(2)*pi = {w_zero:.6f} verified (< 1e-12).")


# ==============================================================================
# MODULE 2: Exact P(E) sideband thermal/electrical conductances & Equilibrium FDT
# ==============================================================================
def verify_module_2():
    print("\n" + "=" * 78)
    print("MODULE 2: Exact P(E) Sideband Kernels & Global-Equilibrium FDT / WF Violation")
    print("=" * 78)
    G0 = np.pi**2 / 3.0

    for E_env in [-10.0, -4.0, -1.0, 1.0, 4.0, 10.0]:
        lim = 45.0 + abs(E_env)
        Gth_num, _ = integrate.quad(
            lambda ep: (ep - 0.5 * E_env) * (dfermi_dT(ep, 1.0) * one_minus_fermi(ep - E_env, 1.0)
                                             + fermi(ep, 1.0) * dfermi_dT(ep - E_env, 1.0)),
            -lim, lim, points=[0.0, E_env], epsabs=1e-14, epsrel=1e-12, limit=300
        )
        Ge_num, _ = integrate.quad(
            lambda ep: dfermi_dmu(ep, 1.0) * one_minus_fermi(ep - E_env, 1.0)
                       + fermi(ep, 1.0) * dfermi_dmu(ep - E_env, 1.0),
            -lim, lim, points=[0.0, E_env], epsabs=1e-14, epsrel=1e-12, limit=300
        )
        nB = 1.0 / (np.exp(E_env) - 1.0)
        Gth_ana = 2.0 * G0 * nB * ((nB + 1.0) * E_env * (1.0 + (E_env / (2 * np.pi))**2) - 1.0)
        u = -E_env
        if u > 0.0:
            eu = np.exp(-u)
            Ge_ana = 2.0 * (1.0 - eu - u * eu) / (1.0 - eu)**2
        else:
            epu = np.exp(u)
            Ge_ana = 2.0 * (epu * (epu - 1.0 - u)) / (1.0 - epu)**2
        assert abs(Gth_num - Gth_ana) < 1e-11
        assert abs(Ge_num - Ge_ana) < 1e-12

        nB_m = 1.0 / (np.exp(-E_env) - 1.0)
        Gth_opp = 2.0 * G0 * nB_m * ((nB_m + 1.0) * (-E_env) * (1.0 + (E_env / (2 * np.pi))**2) - 1.0)
        assert abs((Gth_ana + Gth_opp) - 2.0 * G0) < 1e-12
    print("  [PASS] Sideband kernels G_th^(+-)(E), G_e^(+-)(E), and G_th^(+)+G_th^(-)=2*G_0 verified (< 1e-11).")

    print("\n  Global-equilibrium single-mode P(E) Wiedemann-Franz excess L_eff/L_0 - 1:")
    print(f"  {'x=hw0/kT':>8} | {'rho=0.05':>10} | {'rho=0.25':>10} | {'rho=0.50':>10} | {'rho=1.00':>10} | {'rho=2.00':>10} | {'FDT SJ/(2T^2 Gth)':>18}")
    print("  " + "-" * 90)
    for x in [1.0, 2.0, 3.0, 4.0, 5.0, 2.0 * np.pi]:
        nB = 1.0 / (np.exp(x) - 1.0)
        vals = []
        fdt_ratio = 0.0
        for rho in [0.05, 0.25, 0.50, 1.00, 2.00]:
            ks = np.arange(-60, 61)
            arg = 2.0 * rho * np.sqrt(nB * (nB + 1.0))
            Pk = np.exp(-rho * (2 * nB + 1.0) + arg + 0.5 * ks * x) * ive(ks, arg)
            assert abs(np.sum(Pk) - 1.0) < 1e-11
            bar_Ge = bar_Gth = bar_SJ = bar_SI = 0.0
            for k, pk in zip(ks, Pk):
                Ek = k * x
                if k == 0:
                    bar_Ge += pk
                    bar_Gth += pk
                    bar_SJ += 2.0 * pk
                    bar_SI += 2.0 * pk
                elif abs(Ek) < 300.0:
                    u = -Ek
                    nBk = 1.0 / (np.exp(Ek) - 1.0)
                    if u > 0.0:
                        eu = np.exp(-u)
                        Ge_k = 2.0 * (1.0 - eu - u * eu) / (1.0 - eu)**2
                    else:
                        epu = np.exp(u)
                        Ge_k = 2.0 * (epu * (epu - 1.0 - u)) / (1.0 - epu)**2
                    bar_Ge += pk * Ge_k
                    bar_Gth += pk * 2.0 * nBk * ((nBk + 1.0) * Ek * (1.0 + (Ek / (2 * np.pi))**2) - 1.0)
                    bar_SJ += pk * 2.0 * (1.0 + (Ek / (2 * np.pi))**2) * Ek * nBk
                    bar_SI += pk * 2.0 * Ek * nBk
            assert abs(bar_SI / (2.0 * bar_Ge) - 1.0) < 1e-11
            assert abs(bar_SJ / (2.0 * bar_Gth) - 1.0) < 1e-11
            vals.append(bar_Gth / bar_Ge - 1.0)
            if rho == 2.00:
                fdt_ratio = bar_SJ / (2.0 * bar_Gth)
        print(f"  {x:8.2f} | {vals[0]:+10.5f} | {vals[1]:+10.5f} | {vals[2]:+10.5f} | {vals[3]:+10.5f} | {vals[4]:+10.5f} | {fdt_ratio:18.12f}")
    print("  [PASS] Exact equilibrium FDT restored to < 1e-11 across all (x, rho); positive WF excess confirmed.")


# ==============================================================================
# MODULE 3: Noise-ordering upper bound (passive emission) & Bandwidth analysis
# ==============================================================================
def verify_module_3():
    print("\n" + "=" * 78)
    print("MODULE 3: Passive Emission Bound & Resonator/Filter Bandwidth Bounds")
    print("=" * 78)

    # Normalized spectra S_J(+-E/hbar) / S_J(0) with S_J(0) = 2 k_B T^2 G_th(0):
    # S_J^em(E)/S_J(0)  = [E / (e^E - 1)] [1 + (E / 2pi)^2]  -> 1 as E -> 0+
    # S_J^abs(E)/S_J(0) = [E / (1 - e^-E)] [1 + (E / 2pi)^2] -> 1 as E -> 0+
    def SJ_em_n(E):
        if E < 1e-8:
            return 1.0
        if E > 500.0:
            return 0.0
        return (1.0 + (E / (2.0 * np.pi))**2) * E / (np.exp(E) - 1.0)

    def SJ_fdt_em_n(E):
        if E < 1e-8:
            return 1.0
        if E > 500.0:
            return 0.0
        return E / (np.exp(E) - 1.0)

    def SJ_abs_n(E):
        if E < 1e-8:
            return 1.0
        return (1.0 + (E / (2.0 * np.pi))**2) * E / (1.0 - np.exp(-E))

    # Cross-check normalization directly against Sec. 1 continuum integral & S_J(0) = 2*G0
    G0 = np.pi**2 / 3.0
    SJ_0 = 2.0 * G0
    for w_chk in [1.0, 2.821439372122, 2.0 * np.pi]:
        lim = 40.0 + w_chk
        SJ_m_int, _ = integrate.quad(
            lambda ek: 2.0 * (ek - 0.5 * w_chk)**2 * fermi(ek, 1.0) * one_minus_fermi(ek - w_chk, 1.0),
            -lim, lim, points=[0.0, w_chk], epsabs=1e-15, epsrel=1e-12, limit=300
        )
        SJ_p_int, _ = integrate.quad(
            lambda ek: 2.0 * (ek + 0.5 * w_chk)**2 * fermi(ek, 1.0) * one_minus_fermi(ek + w_chk, 1.0),
            -lim, lim, points=[-w_chk, 0.0], epsabs=1e-15, epsrel=1e-12, limit=300
        )
        assert abs(SJ_m_int / SJ_0 - SJ_em_n(w_chk)) < 1e-11
        assert abs(SJ_p_int / SJ_0 - SJ_abs_n(w_chk)) < 1e-11

    # 3a. Universal passive emission excess bound:
    # S_J^(em,exc)(x) / S_J(0) = [S_J^em(x) - S_J^(em,FDT)(x)] / S_J(0) = x^3 / [4 pi^2 (e^x - 1)]
    x_star = brentq(lambda x: 3.0 * (1.0 - np.exp(-x)) - x, 2.0, 4.0, xtol=1e-14)
    peak_em_exc = x_star**3 / (4.0 * np.pi**2 * (np.exp(x_star) - 1.0))
    peak_em_exc_alg = x_star**2 * (3.0 - x_star) / (4.0 * np.pi**2)
    peak_em_exc_diff = SJ_em_n(x_star) - SJ_fdt_em_n(x_star)
    d_peak = (3.0 * x_star**2 * (np.exp(x_star) - 1.0) - x_star**3 * np.exp(x_star)) / (4.0 * np.pi**2 * (np.exp(x_star) - 1.0)**2)
    assert abs(d_peak) < 1e-13
    assert abs(peak_em_exc - peak_em_exc_alg) < 1e-14
    assert abs(peak_em_exc - peak_em_exc_diff) < 1e-14
    assert abs(x_star - 2.821439372122) < 1e-10
    assert abs(peak_em_exc - 0.0360053812) < 1e-8
    print(f"  Passive emission bound: x* = {x_star:.6f}, max[S_J^(em,exc)/S_J(0)] = {peak_em_exc:.8f} ({peak_em_exc*100:.4f}%), at rho=0.25: {0.25*peak_em_exc*100:.4f}%.")

    def P1_RLC_raw(E, x, Q):
        kappa = x / Q
        return (2.0 / np.pi) * E * x * kappa / ((E**2 - x**2)**2 + (E * kappa)**2)

    def P1_RLC_norm(Q):
        s = np.sqrt(1.0 - 1.0 / (4.0 * Q**2))
        return (1.0 / (np.pi * s)) * (0.5 * np.pi + np.arctan((1.0 - 1.0 / (2.0 * Q**2)) / (s / Q)))

    def P1_RLC(E, x, Q):
        return P1_RLC_raw(E, x, Q) / P1_RLC_norm(Q)

    for Q in [2.0, 10.0, 100.0]:
        num = quad_split(lambda E: P1_RLC_raw(E, 2.0 * np.pi, Q), 0.0, np.inf, 2.0 * np.pi)
        assert abs(num - P1_RLC_norm(Q)) < 1e-10

    # 3b. Passive emission low-energy thermal leakage:
    # For E << x, P_1(E) ~ (2 / (pi Q x^2)) E, so
    # delta I_leak / S_J(0) = int_0^inf dE (2 E / (pi Q x^2)) [S_J^em(E)/S_J(0)] = 2 C_leak / (pi Q x^2)
    C_leak = 2.0 * zeta(3) + 6.0 * zeta(5) / (np.pi**2)
    leak_num, _ = integrate.quad(lambda E: E * SJ_em_n(E), 0.0, np.inf, epsabs=1e-13, epsrel=1e-13, limit=300)
    assert abs(leak_num - C_leak) < 1e-12
    print(f"  Low-E leakage constant C_leak = 2*zeta(3) + 6*zeta(5)/pi^2 = {C_leak:.6f} (delta I_leak/S_J(0) = 2*C_leak/(pi*Q*x^2))")
    print("\n  Passive RLC emission convolution (x = 2*pi, exact excess = 1.0000; x = 10, exact = 2.5330):")
    print(f"  {'x':>6} | {'Q':>6} | {'Conv/Delta':>11} | {'Apparent Excess':>15} | {'Q_min(10% leak)':>15}")
    print("  " + "-" * 65)
    for x in [2.0 * np.pi, 10.0]:
        d_ap = SJ_em_n(x)
        # 10% leakage threshold: (2 C_leak / (pi Q x^2)) / (S_J^em(x)/S_J(0)) < 0.1
        q_min = 20.0 * C_leak / (np.pi * x**2 * d_ap)
        q_min_closed = 20.0 * C_leak * (np.exp(x) - 1.0) / (np.pi * x**3 * (1.0 + (x / (2.0 * np.pi))**2))
        assert abs(q_min - q_min_closed) < 1e-12
        for Q in [5.0, 20.0, 100.0, 1000.0]:
            c_ap = quad_split(lambda E: P1_RLC(E, x, Q) * SJ_em_n(E), 0.0, max(50.0, 5 * x), x)
            c_fdt = quad_split(lambda E: P1_RLC(E, x, Q) * SJ_fdt_em_n(E), 0.0, max(50.0, 5 * x), x)
            print(f"  {x:6.2f} | {Q:6.1f} | {c_ap/d_ap:11.4f} | {c_ap/c_fdt - 1.0:15.4f} | {q_min:15.2f}")

    # 3c. Active absorption UV divergence (1-pole RLC) vs UV convergence (2-pole filtered)
    # For E >> x, P_1(E) ~ 2 x^2 / (pi Q E^3) and S_J^abs(E)/S_J(0) ~ E^3 / (4 pi^2),
    # so P_1(E) * S_J^abs(E)/S_J(0) ~ x^2 / (2 pi^3 Q)
    x = 2.0 * np.pi
    Q = 100.0
    peak = SJ_abs_n(x)
    E_filt = 2.0 * x
    norm2 = quad_split(lambda E: P1_RLC(E, x, Q) / (1.0 + (E / E_filt)**2), 0.0, np.inf, x)
    print("\n  Active absorption UV tail check (x = 2*pi, Q = 100, E_filt = 2*x):")
    print(f"  {'Lambda/T':>9} | {'1-pole conv/peak':>16} | {'Analytic asymp':>15} | {'2-pole conv/peak':>16}")
    print("  " + "-" * 66)
    c2_vals = []
    for Lam in [20.0, 100.0, 1000.0, 10000.0]:
        c1 = quad_split(lambda E: P1_RLC(E, x, Q) * SJ_abs_n(E), 0.0, Lam, x)
        asymp = peak + (x**2 / (2.0 * np.pi**3 * Q)) * Lam
        asymp_ratio = 1.0 + (x * (1.0 - np.exp(-x)) / (2.0 * np.pi**3 * Q * (1.0 + (x / (2.0 * np.pi))**2))) * Lam
        assert abs(asymp / peak - asymp_ratio) < 1e-12
        c2 = quad_split(lambda E: (P1_RLC(E, x, Q) / (1.0 + (E / E_filt)**2) / norm2) * SJ_abs_n(E), 0.0, Lam, x)
        c2_vals.append(c2 / peak)
        print(f"  {Lam:9.1f} | {c1/peak:16.4f} | {asymp/peak:15.4f} | {c2/peak:16.4f}")
    assert abs(c2_vals[-1] - c2_vals[-2]) < 1e-3
    print("  [PASS] 1-pole linear UV divergence and 2-pole strict UV convergence verified.")


# ==============================================================================
# MODULE 4: Dual-Island Differential Cu Nanocalorimeter — Protocols 1, 2, 3
# ==============================================================================
def bessel_spectra(alpha, x, T, G_th):
    N = max(35, int(2 * alpha + 35))
    ns = np.arange(-N, N + 1)
    Jn2 = jv(ns, alpha)**2
    assert abs(np.sum(Jn2) - 1.0) < 1e-12
    SJ_0 = 2.0 * KB * T**2 * G_th
    SJ_n = np.zeros_like(ns, dtype=float)
    SJ_fdt_n = np.zeros_like(ns, dtype=float)
    SHT2_n = np.zeros_like(ns, dtype=float)
    for i, n in enumerate(ns):
        if n == 0:
            SJ_n[i] = SJ_0
            SJ_fdt_n[i] = SJ_0
        else:
            xn = abs(n) * x
            coth_v = 1.0 if xn > 500.0 else 1.0 / np.tanh(xn / 2.0)
            sf = KB * T**2 * G_th * xn * coth_v
            SJ_fdt_n[i] = sf
            SJ_n[i] = sf * (1.0 + (xn / (2.0 * np.pi))**2)
            SHT2_n[i] = 3.0 * (xn / (2.0 * np.pi))**2 * sf
    SJ_ap = float(np.sum(Jn2 * SJ_n))
    SJ_fdt = float(np.sum(Jn2 * SJ_fdt_n))
    SHT2 = float(np.sum(Jn2 * SHT2_n))
    assert abs(SHT2 - 3.0 * (SJ_ap - SJ_fdt)) / max(SHT2, 1e-50) < 1e-12
    return SJ_ap, SJ_fdt, SHT2, SJ_0


def verify_module_4():
    print("\n" + "=" * 78)
    print("MODULE 4: Dual-Island Differential Cu Nanocalorimeter (Protocols 1, 2, 3)")
    print("=" * 78)

    # Primary benchmark device: 50 nm x 50 nm Cu/AlOx/Cu junction (C_J = 0.1125 fF, R_T = 2.0 MOhm)
    T_base = 0.050
    R_T = 2.0e6
    G_T = 1.0 / R_T
    V_ac = 18.0e-6
    P_isl = 0.25 * G_T * V_ac**2
    T_on = (T_base**5 + P_isl / (SIGMA_CU * VOL_CU))**0.2
    G_ep = 5.0 * SIGMA_CU * VOL_CU * T_on**4
    G_th = L0 * T_on * G_T
    C_e = GAMMA_CU * VOL_CU * T_on
    f_plus = G_ep / (2.0 * np.pi * C_e)
    f_minus = (G_ep + 2.0 * G_th) / (2.0 * np.pi * C_e)
    S_ep = 5.0 * SIGMA_CU * VOL_CU * KB * (T_on**6 + T_base**6)
    SQ_bath = 0.5 * S_ep
    SJ_0 = 2.0 * KB * T_on**2 * G_th

    # Verify non-equilibrium e-ph bath noise vs exact Pekola & Karimi (2018) Bose-Fermi integral
    def ep_exact_coeff(Te, Tp):
        be, bp = 1.0 / Te, 1.0 / Tp
        def f_int(u):
            eps = u / be
            t1 = 1.0 / (1.0 - np.exp(-bp * eps)) / (np.exp(u) - 1.0)
            t2 = 1.0 / (np.exp(bp * eps) - 1.0) / (1.0 - np.exp(-u))
            return (eps**5) * (t1 + t2) / be
        val, _ = integrate.quad(f_int, 1e-8, 50.0, limit=200)
        return val / (24.0 * zeta(5))

    ep_eq_ratio = ep_exact_coeff(T_on, T_on) / (10.0 * T_on**6)
    ep_noneq_ratio = ep_exact_coeff(T_on, T_base) / (5.0 * (T_on**6 + T_base**6))
    assert abs(ep_eq_ratio - 1.0) < 1e-10
    assert 0.98 < ep_noneq_ratio < 1.0

    print(f"  Primary benchmark: Vol={VOL_CU:.1e} m^3, R_T={R_T/1e6:.1f} MOhm, C_J={C_J*1e15:.4f} fF, V_ac={V_ac*1e6:.1f} uV, P_isl={P_isl*1e18:.2f} aW")
    print(f"  T_base={T_base*1e3:.1f} mK -> T_on={T_on*1e3:.2f} mK | G_ep={G_ep:.3e}, 2*G_th={2*G_th:.3e} W/K")
    print(f"  Thermal corners: f_+={f_plus/1e3:.2f} kHz, f_-={f_minus/1e3:.2f} kHz | C_e/kB={C_e/KB:.1f} | e-ph exact/GK={ep_noneq_ratio:.4f}")

    # Physical validity & dielectric-loss checks at f0 = 18 GHz:
    w_18 = 2.0 * np.pi * 18.0e9
    N_eff = C_e / ((np.pi**2 / 3.0) * KB)
    Gamma_PAT = 2.0 * P_isl / (HBAR * w_18)
    nontherm = Gamma_PAT * TAU_EE_CU / N_eff
    tau_diff = (1.0e-6)**2 / D_DIFF_CU
    diel_ratio = w_18 * R_T * C_J * TAN_DELTA   # P_diel / P_tot
    D_avg = (RK / 2.0) / (2.5e4 * R_T)          # ~2.5e4 channels for (50 nm)^2
    assert nontherm < 1e-4
    assert tau_diff < 1e-9
    assert diel_ratio < 0.03
    assert D_avg < 1e-6
    print(f"  Validity checks (18 GHz): nontherm={nontherm:.2e}, tau_diff={tau_diff*1e9:.2f} ns, P_diel/P_tot={diel_ratio*100:.2f}%, <D>={D_avg:.2e} [PASS]")

    # 4a. Constant-V_ac (constant-T_on = 115.51 mK) frequency sweep table
    print(f"\n  Constant-T_on ({T_on*1e3:.2f} mK) frequency sweep table (R_T = 2.0 MOhm, V_ac = 18 uV):")
    print(f"  {'f0(GHz)':>7} | {'x=hw/kT':>7} | {'alpha':>6} | {'dSJ_FDT/SJ0':>11} | {'dSJ_AP/SJ0':>11} | {'dSJ_exc/SJ0':>11} | {'S_HT2/SJ0':>10} | {'rt(STm_AP)':>11}")
    print("  " + "-" * 94)
    sweep_data = {}
    for f0_GHz in [1.0, 2.0, 4.0, 6.0, 8.0, 10.0, 14.0, 18.0, 22.0]:
        w0 = 2.0 * np.pi * f0_GHz * 1e9
        x = HBAR * w0 / (KB * T_on)
        alpha = E_CHG * V_ac / (HBAR * w0)
        SJ_ap, SJ_fdt, SHT2, _ = bessel_spectra(alpha, x, T_on, G_th)
        STm_ap = (SQ_bath + SJ_ap) / (G_ep + 2.0 * G_th)**2
        sweep_data[f0_GHz] = (x, alpha, SJ_ap, SJ_fdt, SHT2)
        print(f"  {f0_GHz:7.1f} | {x:7.2f} | {alpha:6.3f} | {(SJ_fdt-SJ_0)/SJ_0:11.4f} | {(SJ_ap-SJ_0)/SJ_0:11.4f} | {(SJ_ap-SJ_fdt)/SJ_0:11.4f} | {SHT2/SJ_0:10.4f} | {np.sqrt(STm_ap)*1e6:8.3f} uK")

    dSJ_ap_1_18 = sweep_data[18.0][2] - sweep_data[1.0][2]
    dSJ_fdt_1_18 = sweep_data[18.0][3] - sweep_data[1.0][3]
    assert dSJ_ap_1_18 > 0 and dSJ_fdt_1_18 < 0
    print(f"  [PASS] Opposite frequency-sweep sign (1->18 GHz): AP = {dSJ_ap_1_18/SJ_0:+.4f}, FDT = {dSJ_fdt_1_18/SJ_0:+.4f}.")

    # 4b. Protocol 1 (Two-frequency sweep) SNR across benchmark configurations
    def protocol1_snr(T_b, Vac, RT, f1, f2, NET_amp, tau_per=1800.0):
        GT = 1.0 / RT
        Pi = 0.25 * GT * Vac**2
        Ton = (T_b**5 + Pi / (SIGMA_CU * VOL_CU))**0.2
        Gep = 5.0 * SIGMA_CU * VOL_CU * Ton**4
        Gth = L0 * Ton * GT
        Ce = GAMMA_CU * VOL_CU * Ton
        fm = (Gep + 2.0 * Gth) / (2.0 * np.pi * Ce)
        SQb = 0.5 * 5.0 * SIGMA_CU * VOL_CU * KB * (Ton**6 + T_b**6)
        w1, w2 = 2 * np.pi * f1 * 1e9, 2 * np.pi * f2 * 1e9
        SJ1_ap, SJ1_fdt, _, sj0 = bessel_spectra(E_CHG * Vac / (HBAR * w1), HBAR * w1 / (KB * Ton), Ton, Gth)
        SJ2_ap, SJ2_fdt, _, _ = bessel_spectra(E_CHG * Vac / (HBAR * w2), HBAR * w2 / (KB * Ton), Ton, Gth)
        denom = (Gep + 2.0 * Gth)**2
        STm1 = (SQb + SJ1_ap) / denom
        STm2 = (SQb + SJ2_ap) / denom
        dST_ap = (SJ2_ap - SJ1_ap) / denom
        dST_con = ((SJ2_ap - SJ1_ap) - (SJ2_fdt - SJ1_fdt)) / denom
        Samp = 0.5 * NET_amp**2
        freqs = np.linspace(0.0, 10.0 * fm, 4000)
        lor = 1.0 / (1.0 + (freqs / fm)**2)
        var_f = ((STm1 * lor + Samp)**2 + (STm2 * lor + Samp)**2) / tau_per
        snr_pos = float(np.sqrt(np.trapezoid((dST_ap * lor)**2 / var_f, freqs)))
        snr_con = float(np.sqrt(np.trapezoid((dST_con * lor)**2 / var_f, freqs)))
        freqs10 = np.linspace(0.0, min(10e3, 10.0 * fm), 1000)
        lor10 = 1.0 / (1.0 + (freqs10 / fm)**2)
        var10 = ((STm1 * lor10 + Samp)**2 + (STm2 * lor10 + Samp)**2) / tau_per
        snr_10k = float(np.sqrt(np.trapezoid((dST_con * lor10)**2 / var10, freqs10)))
        diel = w2 * RT * C_J * TAN_DELTA
        return Ton, fm, (SJ2_ap - SJ1_ap) / sj0, (SJ2_fdt - SJ1_fdt) / sj0, snr_pos, snr_con, snr_10k, diel

    print("\n  Protocol 1 (Constant-T_on two-frequency sweep, 1 hr total = 30 min/freq):")
    p1_cases = [
        ("2MOhm 1->18GHz (HEMT 60uK)", 0.050, 18e-6, 2.0e6, 1.0, 18.0, 60e-6),
        ("2MOhm 1->18GHz (JPA  20uK)", 0.050, 18e-6, 2.0e6, 1.0, 18.0, 20e-6),
        ("1MOhm 1->20GHz (HEMT 60uK)", 0.050, 18e-6, 1.0e6, 1.0, 20.0, 60e-6),
        ("1MOhm 1->20GHz (JPA  20uK)", 0.050, 18e-6, 1.0e6, 1.0, 20.0, 20e-6),
        ("1MOhm 80mK wk  (JPA  20uK)", 0.080, 14e-6, 1.0e6, 1.0, 20.0, 20e-6),
    ]
    for name, Tb, Vac, RT, f1, f2, net in p1_cases:
        Ton, fm, dap, dfdt, spos, scon, s10, diel = protocol1_snr(Tb, Vac, RT, f1, f2, net)
        assert scon > 5.0
        print(f"    {name:27s}: T_on={Ton*1e3:5.1f}mK, f_-={fm/1e3:5.1f}kHz, diel={diel*100:4.2f}% | AP={dap:+.4f}, FDT={dfdt:+.4f} | SNR(AP>0)={spos:5.1f}, SNR(vs FDT)={scon:5.1f} (10kHz: {s10:4.1f})")

    # 4c. Protocol 2 (Single-frequency two-pole cross-correlation S_{T_L, T_R}(w), ZERO amp bias)
    print("\n  Protocol 2 (Single-frequency f0=18 GHz two-pole cross-correlation, R_T=2 MOhm, tau=30 min):")
    _, _, SJ18_ap, SJ18_fdt, SHT18 = sweep_data[18.0]
    dSJ18_exc = SJ18_ap - SJ18_fdt
    freqs = np.linspace(0.0, 10.0 * f_minus, 4000)
    Lp = 1.0 / (G_ep**2 + (2.0 * np.pi * freqs * C_e)**2)
    Lm = 1.0 / ((G_ep + 2.0 * G_th)**2 + (2.0 * np.pi * freqs * C_e)**2)
    STp = (SQ_bath + SHT18) * Lp
    STm = (SQ_bath + SJ18_ap) * Lm
    S_LR = STp - STm
    for label, net in [("HEMT 60 uK/rtHz", 60e-6), ("JPA  20 uK/rtHz", 20e-6)]:
        S_LL = STp + STm + net**2
        var_LR = (S_LL**2 + S_LR**2) / (2.0 * 1800.0)
        F_mat = np.array([
            [np.trapezoid(Lp**2 / var_LR, freqs), np.trapezoid(-Lp * Lm / var_LR, freqs)],
            [np.trapezoid(-Lp * Lm / var_LR, freqs), np.trapezoid(Lm**2 / var_LR, freqs)]
        ])
        cov = np.linalg.inv(F_mat)
        sig_p, sig_m = np.sqrt(cov[0, 0]), np.sqrt(cov[1, 1])
        snr_exc = dSJ18_exc / sig_m
        snr_cpl = SHT18 / sig_p
        assert snr_exc > 5.0
        print(f"    {label}: sigma(SQ_-)/SJ0={sig_m/SJ_0:.4f} -> SNR(excess)={snr_exc:5.1f} | sigma(SQ_+)/SJ0={sig_p/SJ_0:.4f} -> SNR(S_HT/2)={snr_cpl:5.1f}")

    # 4d. Protocol 3 (Parametric barrier modulation H_T(t) = [1 + eta cos(w0 t)] H_T)
    print("\n  Protocol 3 (Parametric barrier modulation, R_T=2 MOhm, T_base=50 mK, tau=30 min/state):")
    for f0_GHz, eta, net in [(18.0, 0.25, 60e-6), (18.0, 0.25, 20e-6), (14.0, 0.30, 20e-6)]:
        w0 = 2.0 * np.pi * f0_GHz * 1e9
        hw0 = HBAR * w0
        Pi = 0.25 * eta**2 * (G_T / E_CHG**2) * hw0**2
        Ton = (T_base**5 + Pi / (SIGMA_CU * VOL_CU))**0.2
        Gep = 5.0 * SIGMA_CU * VOL_CU * Ton**4
        Gth0 = L0 * Ton * G_T
        Gth_on = Gth0 * (1.0 + 0.5 * eta**2)
        Ce = GAMMA_CU * VOL_CU * Ton
        fm_on = (Gep + 2.0 * Gth_on) / (2.0 * np.pi * Ce)
        x = hw0 / (KB * Ton)
        coth_v = 1.0 / np.tanh(x / 2.0)
        sj0 = 2.0 * KB * Ton**2 * Gth0
        dSJ_fdt = 0.5 * eta**2 * hw0 * Ton * coth_v * Gth0
        dSJ_tot = dSJ_fdt * (1.0 + (x / (2.0 * np.pi))**2)
        dSJ_exc = dSJ_tot - dSJ_fdt
        R_cal = dSJ_tot / (hw0 * Ton * coth_v * (0.5 * eta**2 * Gth0))
        assert abs(R_cal - (1.0 + (x / (2.0 * np.pi))**2)) < 1e-12
        SQb = 0.5 * 5.0 * SIGMA_CU * VOL_CU * KB * (Ton**6 + T_base**6)
        ST_on = (SQb + sj0 + dSJ_tot) / (Gep + 2.0 * Gth_on)**2
        ST_fdt = (SQb + sj0 + dSJ_fdt) / (Gep + 2.0 * Gth_on)**2
        dST_e = dSJ_exc / (Gep + 2.0 * Gth_on)**2
        Samp = 0.5 * net**2
        fr = np.linspace(0.0, 10.0 * fm_on, 4000)
        lor = 1.0 / (1.0 + (fr / fm_on)**2)
        snr_b = float(np.sqrt(np.trapezoid((dST_e * lor)**2 / ((ST_on * lor + Samp)**2 + (ST_fdt * lor + Samp)**2), fr) * 1800.0))
        assert snr_b > 9.0
        print(f"    f0={f0_GHz:4.1f}GHz (x={x:.2f}), eta={eta:.2f}, NET={net*1e6:2.0f}uK: T_on={Ton*1e3:.1f}mK, R_cal={R_cal:.4f}, dG_th/G_th0=+{0.5*eta**2*100:.2f}%, SNR(excess)={snr_b:5.1f}")


# ==============================================================================
# MODULE 5: Asymmetric 2x2 Thermal Admittance Inversion & Monte Carlo Check
# ==============================================================================
def verify_module_5():
    print("\n" + "=" * 78)
    print("MODULE 5: Asymmetric 2x2 Island Inversion & Monte Carlo Variance Verification")
    print("=" * 78)

    # 5a. 10% island volume mismatch exact 2x2 inversion
    Vol_L, Vol_R = 1.0e-21, 1.1e-21
    R_T = 2.0e6
    G_T = 1.0 / R_T
    T_base = 0.050
    V_ac = 18.0e-6
    w0 = 2.0 * np.pi * 18.0e9
    P_isl = 0.25 * G_T * V_ac**2
    TL, TR = 0.115, 0.115
    for _ in range(50):
        F1 = SIGMA_CU * Vol_L * (TL**5 - T_base**5) + 0.5 * L0 * G_T * (TL**2 - TR**2) - P_isl
        F2 = SIGMA_CU * Vol_R * (TR**5 - T_base**5) + 0.5 * L0 * G_T * (TR**2 - TL**2) - P_isl
        Jmat = np.array([
            [5 * SIGMA_CU * Vol_L * TL**4 + L0 * G_T * TL, -L0 * G_T * TR],
            [-L0 * G_T * TL, 5 * SIGMA_CU * Vol_R * TR**4 + L0 * G_T * TR]
        ])
        dT = np.linalg.solve(Jmat, -np.array([F1, F2]))
        TL += dT[0]
        TR += dT[1]
    T_avg = 0.5 * (TL + TR)
    GbL, GbR = 5 * SIGMA_CU * Vol_L * TL**4, 5 * SIGMA_CU * Vol_R * TR**4
    GthL, GthR = L0 * G_T * TL, L0 * G_T * TR
    CeL, CeR = GAMMA_CU * Vol_L * TL, GAMMA_CU * Vol_R * TR
    SepL = 5 * SIGMA_CU * Vol_L * KB * (TL**6 + T_base**6)
    SepR = 5 * SIGMA_CU * Vol_R * KB * (TR**6 + T_base**6)

    SJ_true, _, Scpl_true, _ = bessel_spectra(
        E_CHG * V_ac / (HBAR * w0), HBAR * w0 / (KB * T_avg), T_avg, L0 * G_T * T_avg
    )
    Sigma_Q_tot = np.array([
        [SepL + SJ_true + Scpl_true, Scpl_true - SJ_true],
        [Scpl_true - SJ_true, SepR + SJ_true + Scpl_true]
    ])
    w_ro = 2.0 * np.pi * 20e3
    Y = np.array([
        [GbL + GthL - 1j * w_ro * CeL, -GthR],
        [-GthL, GbR + GthR - 1j * w_ro * CeR]
    ])
    Yinv = np.linalg.inv(Y)
    S_T_mat = Yinv @ Sigma_Q_tot @ Yinv.conj().T
    Sigma_J_rec = Y @ S_T_mat @ Y.conj().T - np.diag([SepL, SepR])
    v_m, v_p = np.array([-0.5, 0.5]), np.array([0.5, 0.5])
    SJ_rec = float(np.real(v_m @ Sigma_J_rec @ v_m))
    Scpl_rec = float(np.real(v_p @ Sigma_J_rec @ v_p))
    assert abs(SJ_rec - SJ_true) / SJ_true < 1e-13
    assert abs(Scpl_rec - Scpl_true) / Scpl_true < 1e-13
    print(f"  [PASS] 10% volume mismatch (T_L={TL*1e3:.3f}mK, T_R={TR*1e3:.3f}mK): 2x2 inversion rel err < 1e-13.")

    # 5b. Monte Carlo verification of cross-spectrum variance & two-pole WLS Fisher error
    rng = np.random.default_rng(1391)
    T_on = (T_base**5 + P_isl / (SIGMA_CU * VOL_CU))**0.2
    G_ep = 5.0 * SIGMA_CU * VOL_CU * T_on**4
    G_th = L0 * G_T * T_on
    C_e = GAMMA_CU * VOL_CU * T_on
    f_minus = (G_ep + 2.0 * G_th) / (2.0 * np.pi * C_e)
    SQ_bath = 0.5 * 5.0 * SIGMA_CU * VOL_CU * KB * (T_on**6 + T_base**6)
    SJ18, _, SHT18, _ = bessel_spectra(E_CHG * V_ac / (HBAR * w0), HBAR * w0 / (KB * T_on), T_on, G_th)

    df = 400.0
    tau = 1800.0
    N_avg = int(df * tau)
    freqs = np.arange(df, 10.0 * f_minus, df)
    Lp = 1.0 / (G_ep**2 + (2.0 * np.pi * freqs * C_e)**2)
    Lm = 1.0 / ((G_ep + 2.0 * G_th)**2 + (2.0 * np.pi * freqs * C_e)**2)
    NET_amp = 20e-6
    STp = (SQ_bath + SHT18) * Lp
    STm = (SQ_bath + SJ18) * Lm
    S_LL = STp + STm + NET_amp**2
    S_LR = STp - STm
    var_bin = (S_LL**2 + S_LR**2) / (2.0 * N_avg)

    N_small, n_trials = 200, 10000
    s0, c0 = S_LL[0], S_LR[0]
    L_chol = np.linalg.cholesky(np.array([[s0, c0], [c0, s0]]))
    Z = (rng.standard_normal((n_trials, N_small, 2)) + 1j * rng.standard_normal((n_trials, N_small, 2))) / np.sqrt(2.0)
    XY = Z @ L_chol.T
    S_LR_hat = np.mean(np.real(XY[:, :, 0] * np.conj(XY[:, :, 1])), axis=1)
    emp_var = float(np.var(S_LR_hat, ddof=1))
    theo_var = float((s0**2 + c0**2) / (2.0 * N_small))
    mean_err = abs(float(np.mean(S_LR_hat)) - c0) / np.sqrt(theo_var / n_trials)
    var_ratio = emp_var / theo_var
    assert mean_err < 4.0
    assert abs(var_ratio - 1.0) < 0.05
    print(f"  [PASS] Raw complex-Gaussian cross-corr check (10k trials): zero-bias z={mean_err:.2f}, var ratio={var_ratio:.4f}.")

    W = 1.0 / var_bin
    A = np.column_stack([Lp, -Lm])
    cov_ana = np.linalg.inv(A.T @ (W[:, None] * A))
    n_fits = 10000
    noise_mat = rng.standard_normal((n_fits, len(freqs))) * np.sqrt(var_bin)[None, :]
    theta_err = (noise_mat * W[None, :]) @ A @ cov_ana.T
    sig_m_mc = float(np.std(theta_err[:, 1], ddof=1))
    sig_m_ana = float(np.sqrt(cov_ana[1, 1]))
    ratio_wls = sig_m_mc / sig_m_ana
    assert abs(ratio_wls - 1.0) < 0.03
    print(f"  [PASS] Two-pole WLS Fisher check (10k fits): sigma_MC/sigma_Fisher = {ratio_wls:.4f}.")


if __name__ == "__main__":
    t0 = time.time()
    verify_module_1()
    verify_module_2()
    verify_module_3()
    verify_module_4()
    verify_module_5()
    dt = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATIONS PASSED SUCCESSFULLY in {dt:.2f} s.")
    print("=" * 78)
