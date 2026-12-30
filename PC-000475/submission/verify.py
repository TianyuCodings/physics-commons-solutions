#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-000475 (PC-475):
Origin of quantum oscillations in insulating SmB6 and YbB12.

Verifies all five theorems and published-literature audits:
  1. Theorem 1: Mass- and Z-independent kinetic QO--kappa_0/T and QO--tan(theta_H)
     bounds, generalized inhomogeneous Ziman operator inequality (L^+ >= 0.5 D^-1 on 1^perp),
     cubic-ellipsoid AM-GM invariance, Hartstein Eq. (21) prefactor audit,
     explicit SmB6 transfer-assumption sensitivity audit (field transfer
     35-45 T -> 12-15 T and extremal-orbit -> FS-average lifetime transfer),
     matched-field 8-16 T checks, and B_0-independent Ioffe-Regel ceiling.
  2. Theorem 2: Exact analytical gapped Lifshitz-Kosevich (LK) Matsubara /
     Bessel-Poisson / Fourier identities, converged l = 0 direct 3D two-band
     Landau-level quadrature, justified YbB12 high-field gap benchmarks (Mizzi
     2024, Xiang 2018-2022), critical gap thresholds, heavy-f mass asymmetry
     (r = m_c/m_f), 9-temperature like-for-like comparison with Chen et al.
     (PRL 2025 Fig. 3a), explicit SmB6 heat-capacity & torque calculations, and
     Samanta-Randeria-Banerjee (Oct 2026) Appendix E Matsubara audit.
  3. Theorem 3: Periodic Landau-comb thermal-shift bound and fixed-mu / fixed-n
     ensemble peak tracking for Chen et al. (PRL 2025 Fig. 3b).
  4. Theorem 4: Universal 3D ellipsoid ceiling, matched-(B,T) Maxwell propagation
     (Xiang 2018 -> Chen 2025), 2D surface-state ceiling, puddle diameters 2*R_c,
     LaBarre (2022) flux-SmB6 audit, and Kurihara (May 2026) ultrasound audit.
  5. Theorem 5: Sodemann-Chowdhury-Senthil U(1) gauge-field pinning bounds.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network).
Exits 0 if all mathematical assertions pass.
"""

import math
import sys
import time
import numpy as np
from scipy import constants, integrate, optimize, special

# Fundamental CODATA constants (SI)
E_CHG = constants.e
HBAR = constants.hbar
KB = constants.k
ME = constants.m_e
NA = constants.N_A
MUB = constants.value("Bohr magneton")
PI = math.pi
KB_MEV = KB / E_CHG * 1e3  # meV / K

# Lifshitz-Kosevich constant lambda = 2 * pi^2 * kB * m_e / (e * hbar) [T/K]
LAM = 2.0 * PI**2 * KB * ME / (E_CHG * HBAR)

# Crystal parameters from primary sources
# SmB6: simple cubic, a = 4.13 A (Hartstein et al., arXiv:1710.08366, Methods p. 26), Z = 1
A_SMB6 = 4.13e-10
V_MOL_SMB6 = NA * A_SMB6**3

# YbB12: FCC (Fm-3m), a = 7.469 A (Kurihara et al., arXiv:2605.04350, Sec. II p. 3), Z = 4
A_YBB12 = 7.469e-10
V_MOL_YBB12 = NA * A_YBB12**3 / 4.0


def rt_func(z):
    """LK thermal damping factor R_T(z) = z / sinh(z)."""
    z = np.asarray(z, dtype=float)
    small = np.abs(z) < 1e-5
    z_safe = np.where(small, 1.0, z)
    return np.where(small, 1.0 - z**2 / 6.0 + 7.0 * z**4 / 360.0, z_safe / np.sinh(z_safe))


def rt_prime(z):
    """First derivative R_T'(z)."""
    z = np.asarray(z, dtype=float)
    small = np.abs(z) < 1e-4
    z_safe = np.where(small, 1.0, z)
    sh = np.sinh(z_safe)
    ch = np.cosh(z_safe)
    return np.where(small, -z / 3.0 + 7.0 * z**3 / 90.0, (sh - z_safe * ch) / sh**2)


def rt_pp(z):
    """Exact second derivative R_T''(z) = [z(cosh^2 z + 1) - 2 sinh z cosh z] / sinh^3 z."""
    z = np.asarray(z, dtype=float)
    small = np.abs(z) < 1e-3
    z_safe = np.where(small, 1.0, z)
    huge = z_safe > 100.0
    z_clip = np.where(huge, 100.0, z_safe)
    sh = np.sinh(z_clip)
    ch = np.cosh(z_clip)
    val = (z_clip * (ch**2 + 1.0) - 2.0 * sh * ch) / sh**3
    val = np.where(huge, 0.0, val)
    return np.where(small, -1.0 / 3.0 + 7.0 * z**2 / 30.0, val)


def rt_gap_matsubara(z, d):
    """Exact gapped LK thermal factor R_T^gap(z, d) = 2z sum_{n=0}^inf exp(-sqrt(((2n+1)z)^2 + d^2))."""
    w_max = max(65.0, d + 65.0)
    N = max(250, int(math.ceil(w_max / (2.0 * z))) + 50)
    ns = np.arange(0, N)
    return float(2.0 * z * np.sum(np.exp(-np.sqrt(((2.0 * ns + 1.0) * z) ** 2 + d**2))))


def rt_gap_poisson(z, d, M=50):
    """Exact Bessel-function Poisson representation of R_T^gap(z, d)."""
    if d == 0.0:
        return float(rt_func(z))
    ms = np.arange(1, M + 1, dtype=float)
    r = np.sqrt(1.0 + (PI * ms / z) ** 2)
    return float(d * special.kn(1, d) + 2.0 * d * np.sum(((-1.0) ** ms) * special.kn(1, d * r) / r))


def rt_gap_pp(z, d):
    """Exact second derivative d^2/dz^2 R_T^gap(z, d) to full machine precision across all (z, d).
    Uses exact Bessel-Poisson analytic differentiation when pi*d/z > 3 (zero catastrophic
    cancellation even at 1e-27), and exact Matsubara differentiation otherwise."""
    if d > 0.0 and (PI * d / z) > 3.0:
        ms = np.arange(1, 41, dtype=float)
        c = PI * ms * d
        u = np.sqrt(d**2 + (c / z) ** 2)
        mask = u < 680.0
        if not np.any(mask):
            return 0.0
        u = u[mask]
        ms = ms[mask]
        c = c[mask]
        up = -(c**2) / (u * z**3)
        upp = 3.0 * (c**2) / (u * z**4) - (c**4) / ((u**3) * (z**6))
        k1 = special.kn(1, u)
        k2 = special.kn(2, u)
        gp = -k2 / u
        gpp = k1 / u + 3.0 * k2 / (u**2)
        return float(2.0 * (d**2) * np.sum(((-1.0) ** ms) * (gpp * up**2 + gp * upp)))
    w_max = max(65.0, d + 65.0)
    N = max(250, int(math.ceil(w_max / (2.0 * z))) + 50)
    ns = np.arange(0, N)
    a = 2.0 * ns + 1.0
    r = np.sqrt((a * z) ** 2 + d**2)
    rp = (a**2) * z / r
    rpp = (a**2) * (d**2) / (r**3)
    return float(2.0 * np.sum(np.exp(-r) * (-2.0 * rp + z * rp**2 - z * rpp)))


def rt_gap_asym(z_c, d_c, r_mass):
    """Exact Matsubara magnetization factor for asymmetric inverted 2-band model (m_f = m_c / r_mass)."""
    fac = (1.0 + r_mass) / (2.0 * r_mass)
    tr = (1.0 - r_mass) / (1.0 + r_mass)
    w_s = d_c * (1.0 - r_mass) / (2.0 * math.sqrt(r_mass))
    w_max = max(65.0, w_s + 65.0 + 5.0 * d_c)
    N = max(250, int(math.ceil(w_max / (2.0 * z_c))) + 50)
    ns = np.arange(0, N)
    wn = (2.0 * ns + 1.0) * z_c
    rad = np.sqrt(wn**2 + d_c**2)
    return float(z_c * np.sum(np.exp(-fac * (rad - tr * wn)) + np.exp(-fac * (rad + tr * wn))))


def section_1_theorem_1():
    print("=" * 78)
    print("THEOREM 1: MASS- AND Z-INDEPENDENT KINETIC QO--kappa_0/T & QO--tan(theta_H)")
    print("=" * 78)

    # 1a. Exact fundamental constant C_K = (pi * kB^2 / (36 * e)) * (2*e/hbar)^(3/2)
    C_K_SI = (PI * KB**2 / (36.0 * E_CHG)) * (2.0 * E_CHG / HBAR) ** 1.5  # W / (K^2 m T^(1/2))
    C_K_mWcm = C_K_SI * 10.0  # 1 W/(K^2 m) = 10 mW/(K^2 cm)
    print(f"Fundamental constant C_K = {C_K_SI:.6e} W K^-2 m^-1 T^(-1/2)")
    print(f"                         = {C_K_mWcm:.6e} mW K^-2 cm^-1 T^(-1/2)")
    assert abs(C_K_SI - 1.739001e-5) / 1.739001e-5 < 1e-4

    # 1a-ii. Generalized Ziman / Loewner operator inequality for inhomogeneous elastic scattering:
    # For any symmetric W_ij >= 0 with d_i = sum_j W_ij > 0 and L = diag(d) - W,
    # 2*diag(d) - L = diag(d) + W >= 0 => v_x^T L^+ v_x >= 0.5 * sum_i v_{x,i}^2 / d_i = 0.5 * <tau_q(k)>_{v^2}.
    rng = np.random.default_rng(42)
    min_op_ratio = float("inf")
    n_k = 40
    half_k = n_k // 2
    for _ in range(200):
        vx_h = rng.normal(size=half_k)
        vx = np.concatenate([vx_h, -vx_h])
        scale = 10.0 ** rng.uniform(-2.0, 2.0, size=n_k)
        R = rng.exponential(size=(n_k, n_k))
        W = 0.5 * (R + R.T) * np.outer(scale, scale)
        np.fill_diagonal(W, 0.0)
        d_vec = W.sum(axis=1)
        L_op = np.diag(d_vec) - W
        lhs = float(vx @ (np.linalg.pinv(L_op) @ vx))
        rhs = 0.5 * float(np.sum((vx**2) / d_vec))
        assert lhs >= rhs - 1e-12 * abs(lhs)
        min_op_ratio = min(min_op_ratio, lhs / rhs)
    # Pure inhomogeneous 180-degree backscattering achieves exact equality lhs/rhs = 1
    vx_h = rng.normal(size=half_k)
    vx = np.concatenate([vx_h, -vx_h])
    gam = 10.0 ** rng.uniform(-2.0, 2.0, size=half_k)
    W_b = np.zeros((n_k, n_k))
    for i in range(half_k):
        W_b[i, i + half_k] = gam[i]
        W_b[i + half_k, i] = gam[i]
    d_b = W_b.sum(axis=1)
    eq_ratio = float(vx @ (np.linalg.pinv(np.diag(d_b) - W_b) @ vx)) / (0.5 * float(np.sum((vx**2) / d_b)))
    assert abs(eq_ratio - 1.0) < 1e-11
    print("Generalized Ziman operator bound tau_tr^FS >= 0.5 <tau_q(k)>_{v^2} (200 random 4-decade W):")
    print(f"  min(lhs/rhs) = {min_op_ratio:.4f} >= 1.0; inhomogeneous 180-deg backscattering = {eq_ratio:.12f}")

    # 1b. Exact cubic-ellipsoid AM-GM invariants for N_p = 3 cubic X-point spheroids
    etas = np.logspace(-2, 2, 100001)
    g_eta = (2.0 * etas + 1.0 / etas) / 3.0
    h_eta = (2.0 * np.sqrt(etas) + etas ** (-1.5)) / 3.0
    g_min_exact = 2.0 * math.sqrt(2.0) / 3.0
    h_min_exact = (8.0 / 9.0) * (1.5 ** 0.25)
    assert abs(np.min(g_eta) - g_min_exact) < 1e-7
    assert abs(np.min(h_eta) - h_min_exact) < 1e-7
    print("Cubic spheroid exact lower bounds (all eta > 0):")
    print(f"  g_min (from F_min) = 2*sqrt(2)/3      = {g_min_exact:.6f}")
    print(f"  h_min (from F_max) = (8/9)*(3/2)^(1/4)= {h_min_exact:.6f}")

    # 1c. Audit Hartstein et al. (2018, arXiv:1710.08366, Methods p. 36 Eq. 21) prefactor
    F_alpha_H = 11000.0
    kF_alpha_H = math.sqrt(2.0 * E_CHG * F_alpha_H / HBAR)
    pref_exact_3d = (2.0 * 3.0 / 18.0) * kF_alpha_H**2  # g_s=2, N_p=3
    pref_hartstein = 1.0 / (kF_alpha_H * A_SMB6**3)
    ratio_hartstein = pref_exact_3d / pref_hartstein
    ratio_analytic = (1.0 / 3.0) * (kF_alpha_H * A_SMB6) ** 3
    assert abs(ratio_hartstein - ratio_analytic) < 1e-12
    print(f"Hartstein Eq. (21) prefactor audit (F=11 kT, kF={kF_alpha_H:.3e} m^-1):")
    print(f"  Exact 3D (g_s=2, N_p=3) / Hartstein Eq.(21) = (1/3)(kF a)^3 = {ratio_hartstein:.3f}x")
    assert 4.5 < ratio_hartstein < 4.7

    # 1d. Evaluate conditional (kappa_0/T)_min across all published SmB6 and YbB12 regimes (at alpha=1,
    # assuming Assumptions (i) field-transfer and (ii) orbit-to-FS lifetime transfer, plus T > T_dec)
    print("\nConditional (kappa_0/T)_min [mW K^-2 cm^-1] at alpha = 1 (under Assumptions i & ii):")
    print(f"  {'System / Dataset':52s} | {'g=1/2,back':>10s} | {'g=2,back':>10s} | {'g=2,iso':>10s}")
    cases = [
        ("SmB6 FZ alpha (Hartstein 11kT, B0=200T, Np=3)", 11000.0, 200.0, 3),
        ("SmB6 FZ alpha (Tan 10kT, B=24T, XD=10=>B0=240T, Np=3)", 10000.0, 240.0, 3),
        ("SmB6 FZ rho (400T, B=14T, XD=5=>B0=70T, Np=12)", 400.0, 70.0, 12),
        ("SmB6 FZ rho (400T, B=14T, XD=10=>B0=140T, Np=12)", 400.0, 140.0, 12),
        ("SmB6 FZ rho' (Hartstein 31T, B0=30T, Np=6)", 31.0, 30.0, 6),
        ("SmB6 Flux LaBarre (1399T, TD*=1K=>B0=14.69T, Np=1)", 1399.0, LAM * 1.0, 1),
        ("SmB6 Flux LaBarre (341T, TD*=1K=>B0=14.69T, Np=1)", 341.0, LAM * 1.0, 1),
        ("YbB12 (670T, m*=6.6me, TD=0.3K=>B0=29.1T, Np=1)", 670.0, LAM * 6.6 * 0.3, 1),
        ("YbB12 (670T, m*=6.6me, TD=1.0K=>B0=97.0T, Np=1)", 670.0, LAM * 6.6 * 1.0, 1),
        ("YbB12 (670T, B=35T, XD=3=>B0=105T, Np=1)", 670.0, 105.0, 1),
    ]
    results_k = {}
    for name, F, B0, Np in cases:
        k_half_back = 0.5 * Np * C_K_mWcm * F**1.5 / B0
        k_2_back = 2.0 * Np * C_K_mWcm * F**1.5 / B0
        k_2_iso = 4.0 * Np * C_K_mWcm * F**1.5 / B0
        results_k[name] = (k_half_back, k_2_back, k_2_iso)
        print(f"  {name:52s} | {k_half_back:10.4f} | {k_2_back:10.4f} | {k_2_iso:10.4f}")

    # 1e. Quantitative sensitivity audit for SmB6 Theorem 1 transfer assumptions:
    #   Assumption (i): 35-45 T -> 12-15 T field-transfer ratio eta_B = <tau_q(B_k)>/<tau_q(B_QO)>
    #   Assumption (ii): extremal-orbit -> FS-average transfer ratio eta_orb = <tau_q(B_QO)>/tau_q^ext(B_QO)
    #   Combined evasion threshold: Lambda_eff = (eta_B * eta_orb)^(-1) = tau_q^ext(B_QO)/<tau_q(B_k)>_{v^2},
    #   and transport-rate enhancement Lambda_tr = B0_tr^eff(B_k)/B0^ext(B_QO) = tau_q^ext(B_QO)/tau_tr^FS(B_k) <= 2*Lambda_eff.
    #   Plus B_0- and Assumption-(ii)-independent Ioffe-Regel ceiling:
    #     kF * l_tr^FS(B_k) = 2*pi*F / B0_tr^eff(B_k) = 9*hbar^(3/2)*sqrt(2)/(sqrt(e)*g_s*N_p*kB^2*sqrt(alpha*F)) * (kappa_0/T).
    print("\nSmB6 Theorem 1 Transfer-Assumption Sensitivity Audit (evasion thresholds & B0-independent kF*l_tr^FS):")
    print(f"  {'QO Orbit [B_QO] vs Thermal Bound [B_k]':52s} | {'g_s':>3s} | {'Lam_eff(back)':>13s} | {'Lam_tr(iso)':>11s} | {'B0_tr(kT)':>9s} | {'l_tr(nm)':>8s} | {'kF*l_tr':>7s}")
    sens_specs = [
        ("FZ alpha 11kT [35-45T] vs Boulanger Z2 (0.02, 15T)", 11000.0, 200.0, 3, 0.02),
        ("FZ alpha 11kT [35-45T] vs Boulanger Z1 (0.04, 15T)", 11000.0, 200.0, 3, 0.04),
        ("FZ alpha 11kT [35-45T] vs Hartstein (0.40, 12T)", 11000.0, 200.0, 3, 0.40),
        ("FZ alpha 11kT [35-45T] vs Xu flux (0.005, 14.5T)", 11000.0, 200.0, 3, 0.005),
        ("FZ rho 400T [8-15T,XD=10] vs Boulanger Z2 (0.02)", 400.0, 140.0, 12, 0.02),
        ("FZ rho 400T [8-15T,XD=5]  vs Boulanger Z2 (0.02)", 400.0, 70.0, 12, 0.02),
        ("Flux LaBarre 1399T [10-16T] vs Xu (0.005, 14.5T)", 1399.0, LAM * 1.0, 1, 0.005),
    ]
    for lbl, F_v, B0_v, Np_v, kexp_mWcm in sens_specs:
        kexp_SI = kexp_mWcm * 0.1
        kF_v = math.sqrt(2.0 * E_CHG * F_v / HBAR)
        for gs_v in [0.5, 2.0]:
            k_back = gs_v * Np_v * C_K_mWcm * F_v**1.5 / B0_v
            k_iso = 2.0 * k_back
            lam_eff_back = k_back / kexp_mWcm
            lam_tr = k_iso / kexp_mWcm
            B0_tr_eff = lam_tr * B0_v
            l_tr_m = (9.0 * HBAR**2 / (gs_v * Np_v * E_CHG * KB**2 * F_v)) * kexp_SI
            kFl_tr_1 = kF_v * l_tr_m
            kFl_tr_2 = 2.0 * PI * F_v / B0_tr_eff
            assert abs(kFl_tr_1 - kFl_tr_2) / kFl_tr_2 < 1e-12
            print(
                f"  {lbl:52s} | {gs_v:3.1f} | {lam_eff_back:12.1f}x | {lam_tr:10.1f}x | "
                f"{B0_tr_eff*1e-3:9.2f} | {l_tr_m*1e9:8.2f} | {kFl_tr_1:7.2f}"
            )
            if "Boulanger Z2 (0.02, 15T)" in lbl and gs_v == 2.0:
                assert 300.0 < lam_eff_back < 302.0 and 601.0 < lam_tr < 603.0 and kFl_tr_1 < 0.60
            if "Boulanger Z2 (0.02, 15T)" in lbl and gs_v == 0.5:
                assert 75.0 < lam_eff_back < 75.5 and 150.0 < lam_tr < 151.0 and 2.25 < kFl_tr_1 < 2.35
            if "Hartstein (0.40, 12T)" in lbl and gs_v == 2.0:
                assert 15.0 < lam_eff_back < 15.2 and 30.0 < lam_tr < 30.2 and 11.4 < kFl_tr_1 < 11.6
            if "FZ rho 400T [8-15T,XD=10]" in lbl and gs_v == 2.0:
                assert 11.8 < lam_eff_back < 12.1 and kFl_tr_1 < 0.80
            if "Flux LaBarre 1399T" in lbl and gs_v == 2.0:
                assert 247.0 < lam_eff_back < 248.5 and 495.0 < lam_tr < 496.0 and 1.15 < kFl_tr_1 < 1.25

    # Contrast B_0-independent l_tr^FS and kF*l_tr^FS in YbB12 (Sato 2019, g_s=2, N_p=1, F=670 T)
    print("\nContrast: B0-independent transport mean free path in YbB12 (Sato 2019, F=670 T, g_s=2, N_p=1):")
    kF_yb_ref = math.sqrt(2.0 * E_CHG * 670.0 / HBAR)
    for lbl_y, k_mWcm in [
        ("Sato #1 (0 T: 0.14 mW K^-2 cm^-1)", 0.14),
        ("Sato #1 (12 T: 0.32 mW K^-2 cm^-1)", 0.32),
        ("Sato #3 (10 T: 0.08 mW K^-2 cm^-1)", 0.08),
    ]:
        l_tr_y = (9.0 * HBAR**2 / (2.0 * 1.0 * E_CHG * KB**2 * 670.0)) * (k_mWcm * 0.1)
        print(f"  {lbl_y:38s}: l_tr^FS = {l_tr_y*1e9:5.1f} nm, kF*l_tr^FS = {kF_yb_ref*l_tr_y:5.1f} >> 1")
        assert kF_yb_ref * l_tr_y > 25.0

    # 1f. Small-alpha loophole closure (conditional on Assumptions i & ii)
    k_fz_half, k_fz_2b, k_fz_2i = results_k["SmB6 FZ alpha (Hartstein 11kT, B0=200T, Np=3)"]
    alpha_max_boul_half = (0.02 / k_fz_half) ** 2
    alpha_max_boul_2i = (0.02 / k_fz_2i) ** 2
    alpha_max_xu_half = (0.005 / k_fz_half) ** 2
    alpha_max_xu_2i = (0.005 / k_fz_2i) ** 2
    print("\nSmall-alpha loophole closure (SmB6 FZ alpha, B0=200T, Np=3; under Assumptions i & ii):")
    print(f"  To evade Boulanger Z2 (0.02): alpha <= {alpha_max_boul_half:.2e} (g=1/2,back) or {alpha_max_boul_2i:.2e} (g=2,iso)")
    print(f"    => M_osc and gamma suppression alpha^(3/2) <= {alpha_max_boul_half**1.5:.2e} to {alpha_max_boul_2i**1.5:.2e}")
    print(f"  To evade Xu 2016 (0.005):     alpha <= {alpha_max_xu_half:.2e} (g=1/2,back) or {alpha_max_xu_2i:.2e} (g=2,iso)")
    print(f"    => M_osc and gamma suppression alpha^(3/2) <= {alpha_max_xu_half**1.5:.2e} to {alpha_max_xu_2i**1.5:.2e}")
    kFlq_smb6_alpha = 2.0 * PI * (11000.0 / 200.0)
    kFlq_ybb12 = 2.0 * PI * (670.0 / (LAM * 6.6 * 0.3))
    print(f"  High-field extremal Ioffe-Regel kF*l_q^ext = 2*pi*F/B0: SmB6 alpha(35-45T) = {kFlq_smb6_alpha:.1f}, YbB12(TD=0.3K) = {kFlq_ybb12:.1f} >> 1")
    assert kFlq_smb6_alpha > 300.0

    # 1g. Theorem 1b: Mass-independent thermal Hall angle & (m*, alpha)-independent bound in YbB12
    print("\nTheorem 1b: YbB12 Thermal Hall Angle (Sato 2019 Fig. 4: |tan theta_H| < 0.005 up to 12 T):")
    F_yb = 670.0
    kF_obs_yb = math.sqrt(2.0 * E_CHG * F_yb / HBAR)
    for label, kap_SI, B_val in [
        ("Sample #3 (Sato Fig.4, 10 T, 0.008 W/K^2m)", 0.008, 10.0),
        ("Sample #1 (Sato Fig.3c, 12 T, 0.032 W/K^2m)", 0.032, 12.0),
    ]:
        for gs in [2, 1]:
            for Np in [1, 3]:
                tan_th = (18.0 * E_CHG * B_val / (gs * Np * KB**2 * kF_obs_yb**3)) * kap_SI
                ratio_to_bound = tan_th / 0.005
                nl_bound = 0.005 / tan_th
                print(
                    f"  {label:43s} g_s={gs} N_p={Np}: tan(th_H)[alpha=1]={tan_th:.4f} "
                    f"({ratio_to_bound:5.1f}x bound; nl alpha(B)/alpha(40)^1.5 < {nl_bound:.4f})"
                )
    for td_yb in [0.3, 1.0]:
        B0_yb = LAM * 6.6 * td_yb
        tan_indep = 0.5 * PI * 10.0 / B0_yb
        print(f"  (m*, alpha, g_s, N_p)-independent bound at 10 T (TD={td_yb:.1f}K, B0={B0_yb:.1f}T): |tan th_H| >= {tan_indep:.3f}")
        assert tan_indep > 0.15


def section_2_theorem_2():
    print("\n" + "=" * 78)
    print("THEOREM 2: SPECTRAL-GAP HEAT-CAPACITY BOUNDS, LIKE-FOR-LIKE CHEN 2025")
    print("           COMPARISON, SmB6 CHECKS & SAMANTA ET AL. (OCT 2026) AUDIT")
    print("=" * 78)

    # 2a. Verify exact analytical gapped LK identities:
    #   R_T^gap(z, d) = 2z sum_{n>=0} exp(-sqrt(((2n+1)z)^2 + d^2))
    #                 = d K_1(d) + 2d sum_{m>=1} (-1)^m K_1(d sqrt(1+(pi m/z)^2)) / sqrt(1+(pi m/z)^2)
    #   -d^2 R_T^gap / dz^2 = (1/pi^2) int_{-inf}^{inf} K(sqrt(x^2 + (pi d/z)^2)) cos((z/pi) x) dx
    print("2a. Exact gapped LK Matsubara / Bessel-Poisson / Fourier identities:")
    max_pois_err = 0.0
    max_ft_err = 0.0
    for z_chk in [0.8, 1.94, 3.63]:
        for d_chk in [0.0, 0.5, 2.0, 6.0]:
            m_val = rt_gap_matsubara(z_chk, d_chk)
            p_val = rt_gap_poisson(z_chk, d_chk)
            rel_p = abs(m_val - p_val) / max(abs(m_val), 1e-30)
            max_pois_err = max(max_pois_err, rel_p)
            pp_val = -rt_gap_pp(z_chk, d_chk)
            dh_t = PI * d_chk / z_chk
            ft_val, _ = integrate.quad(
                lambda x: 0.0 if math.hypot(x, dh_t) > 700.0 else (math.hypot(x, dh_t) ** 2 / (4.0 * math.cosh(0.5 * math.hypot(x, dh_t)) ** 2)) * math.cos((z_chk / PI) * x),
                0.0, 120.0, epsabs=1e-14, epsrel=1e-12, limit=400,
            )
            ft_val *= 2.0 / PI**2
            rel_f = abs(pp_val - ft_val) / max(abs(pp_val), 1e-30)
            max_ft_err = max(max_ft_err, rel_f)
    print(f"  Max rel err: Matsubara vs Bessel-Poisson = {max_pois_err:.2e}, -R_T^gap'' vs Fourier = {max_ft_err:.2e}")
    assert max_pois_err < 1e-9 and max_ft_err < 1e-9

    # 2b. Converged direct 3D 2-band hybridization-gap Landau-level sum starting at l = 0
    F_yb = 670.0
    ms_r = 6.6
    ms = ms_r * ME
    EF_J = HBAR * E_CHG * F_yb / ms

    def c_over_t_2band_3d_direct(B_val, T_val, Delta_half_meV, E_cut_mult=40.0, l_pad=5):
        """Exact C/T [mJ mol^-1 K^-2] for spinful (g_s=2) 3D 2-band hybridization-gap insulator,
        summing ALL Landau levels starting at l = 0."""
        hwc = HBAR * E_CHG * B_val / ms
        kT = KB * T_val
        dh = Delta_half_meV * 1e-3 * E_CHG
        pref = (
            (KB / T_val)
            * 4.0
            * (E_CHG * B_val / (2.0 * PI * HBAR))
            * (1.0 / PI)
            * (math.sqrt(2.0 * ms * kT) / HBAR)
            * V_MOL_YBB12
            * 1e3
        )
        E_cut = max(E_cut_mult * kT, dh + 30.0 * kT)
        u_span = math.sqrt(max(E_cut**2 - dh**2, 0.0))
        l_max = int(math.ceil((EF_J + u_span) / hwc - 0.5)) + l_pad
        dh_tilde = dh / kT
        u_span_tilde = u_span / kT
        total = 0.0
        for l in range(0, l_max + 1):
            xi_tilde = ((l + 0.5) * hwc - EF_J) / kT
            if xi_tilde > u_span_tilde:
                continue
            s_lo = math.sqrt(max(-u_span_tilde - xi_tilde, 0.0))
            s_hi = math.sqrt(max(u_span_tilde - xi_tilde, 0.0) + 1e-30)

            def integrand(s):
                x = math.hypot(xi_tilde + s * s, dh_tilde)
                return 0.0 if x > 700.0 else (x * x) / (4.0 * math.cosh(0.5 * x) ** 2)

            pts = []
            if xi_tilde < 0.0:
                s0 = math.sqrt(-xi_tilde)
                if s_lo < s0 < s_hi:
                    pts.append(s0)
            val, _ = integrate.quad(integrand, s_lo, s_hi, points=pts, epsabs=1e-14, epsrel=1e-12, limit=250)
            total += val
        return pref * total

    def c_osc_gapped_lk_3d(B_val, T_val, Delta_I_meV, TD=0.0, Np=1.0, n_bands=2.0, ms_v=6.6, F_v=670.0, V_mol=V_MOL_YBB12):
        """Exact analytical 3D gapped LK oscillatory C/T [mJ mol^-1 K^-2]."""
        hwc = HBAR * E_CHG * B_val / (ms_v * ME)
        z1 = LAM * ms_v * T_val / B_val
        d1 = PI * (Delta_I_meV * 1e-3 * E_CHG) / hwc
        xD = LAM * ms_v * TD / B_val
        pref_Om = Np * n_bands * (E_CHG / (2.0 * PI * HBAR)) ** 1.5 * (E_CHG * HBAR / (ms_v * ME)) * (B_val**2.5) / (PI**2 * math.sqrt(2.0 * PI))
        pref_CT = pref_Om * ((LAM * ms_v / B_val) ** 2) * V_mol * 1e3
        s = 0.0
        for p in range(1, 22):
            s += ((-1.0) ** p / math.sqrt(p)) * (-rt_gap_pp(p * z1, p * d1)) * math.exp(-p * xD) * math.cos(2.0 * PI * p * F_v / B_val - PI / 4.0)
        return pref_CT * s

    # Convergence check in E_cut and l_max
    print("\n2b. Direct l = 0 Landau-sum convergence check (B = 40.0 T, E_cut=40 vs 80 kT, l_pad=5 vs 30):")
    for DI in [0.0, 0.4, 1.0, 2.0]:
        for Tv in [0.8, 1.5]:
            v1 = c_over_t_2band_3d_direct(40.0, Tv, 0.5 * DI, E_cut_mult=40.0, l_pad=5)
            v2 = c_over_t_2band_3d_direct(40.0, Tv, 0.5 * DI, E_cut_mult=80.0, l_pad=30)
            rd = abs(v1 - v2) / max(abs(v2), 1e-30)
            print(f"  Delta_I={DI:.1f} meV, T={Tv:.1f} K: C_el/T = {v1:.6e} mJ/(mol K^2), rel_diff = {rd:.2e}")
            assert rd < 1e-12

    # Direct l=0 quadrature vs exact analytical gapped LK on BOTH 26-pt and 101-pt grids
    B_26 = np.linspace(38.9, 41.4, 26)
    B_101 = np.linspace(38.9, 41.4, 101)
    print("\n2c. Converged l = 0 3D 2-band hybridization-gap results over B in [38.9, 41.4] T:")
    print("    (Comparing 26-pt grid, converged 101-pt grid, and exact analytical gapped LK)")
    for DI in [0.0, 0.4, 1.0, 2.0]:
        dh = 0.5 * DI
        print(f"\n  Delta_I = {DI:.1f} meV (half-gap = {dh:.2f} meV = {dh/KB_MEV:.2f} K):")
        p2p_26_map = {}
        p2p_101_map = {}
        for Tv in [0.8, 1.2, 1.5, 2.0, 3.0]:
            v26 = np.array([c_over_t_2band_3d_direct(bv, Tv, dh) for bv in B_26])
            osc26 = v26 - np.polyval(np.polyfit(B_26, v26, 1), B_26)
            p2p26 = float(np.ptp(osc26))
            mean_c = float(np.mean(v26))
            p2p_26_map[Tv] = p2p26
            a26 = np.array([c_osc_gapped_lk_3d(bv, Tv, DI) for bv in B_26])
            a26_osc = a26 - np.polyval(np.polyfit(B_26, a26, 1), B_26)
            ratio_dir_ana = p2p26 / float(np.ptp(a26_osc))
            assert abs(ratio_dir_ana - 1.0) < 1e-3, f"Direct vs gapped LK mismatch at DI={DI}, T={Tv}: {ratio_dir_ana}"
            a101 = np.array([c_osc_gapped_lk_3d(bv, Tv, DI) for bv in B_101])
            a101_osc = a101 - np.polyval(np.polyfit(B_101, a101, 1), B_101)
            p2p101 = float(np.ptp(a101_osc))
            p2p_101_map[Tv] = p2p101
            print(
                f"    T = {Tv:3.1f} K: mean C_el/T = {mean_c:.4e} | "
                f"p2p(26pt) = {p2p26:.4e} | p2p(101pt) = {p2p101:.4e} mJ/(mol K^2) [dir/LK={ratio_dir_ana:.6f}]"
            )
        r15_26 = p2p_26_map[1.5] / p2p_26_map[0.8]
        r15_101 = p2p_101_map[1.5] / p2p_101_map[0.8]
        print(f"    Ratio p2p(1.5 K) / p2p(0.8 K) = {r15_26:.2f}x (26pt) / {r15_101:.2f}x (101pt)")
        if DI == 2.0:
            assert 11.0 < r15_26 < 12.0 and 11.0 < r15_101 < 12.0
            assert 3.4e-5 < p2p_26_map[0.8] < 3.6e-5 and 3.9e-4 < p2p_26_map[1.5] < 4.1e-4
            print(f"    Shortfall vs Chen 2025 (0.5 at 0.8 K): {0.5/p2p_101_map[0.8]:.0f}x (101pt) / {0.5/p2p_26_map[0.8]:.0f}x (26pt)")
        elif DI == 1.0:
            assert 0.23 < r15_26 < 0.25 and 0.23 < r15_101 < 0.25
            assert 3.0e-2 < p2p_26_map[0.8] < 3.2e-2 and 7.3e-3 < p2p_26_map[1.5] < 7.6e-3
            print(
                f"    Shortfall vs Chen 2025 (0.5 at 0.8 K): {0.5/p2p_101_map[0.8]:.1f}x (101pt) / {0.5/p2p_26_map[0.8]:.1f}x (26pt); "
                f"FALLS {1.0/r15_101:.2f}x (101pt) / {1.0/r15_26:.2f}x (26pt) from 0.8 K to 1.5 K"
            )
        elif DI == 0.4:
            assert 0.43 < p2p_26_map[0.8] < 0.45 and 0.44 < p2p_101_map[0.8] < 0.45
        elif DI == 0.0:
            assert p2p_101_map[1.2] > p2p_101_map[0.8] and p2p_101_map[1.2] > p2p_101_map[1.5]

    # 2d. Justified YbB12 high-field gap benchmarks (Mizzi 2024 + optical/transport) & full gap map
    print("\n2d. Justified YbB12 gap benchmarks at B = 40 T (Mizzi 2024, Xiang 2018-2022):")
    H_IM_yb = 46.5
    Ea_40_K, Ea_445_K = 6.1, 8.3  # Mizzi 2024 Fig. 1c at 40 T and 44.5 T
    Ea_40_meV, Ea_445_meV = Ea_40_K * KB_MEV, Ea_445_K * KB_MEV
    D_tr_40, D_tr_445 = 2.0 * Ea_40_meV, 2.0 * Ea_445_meV  # Mizzi SI Eq. (198): 2 E_a = full charge gap
    D_rql_40 = 16.0 * (1.0 - 40.0 / H_IM_yb)  # Mizzi main text Delta_0 ~ 8 meV (half-gap) => 2 Delta_0 ~ 16 meV
    D_opt_40 = 15.0 * (1.0 - 40.0 / H_IM_yb)  # Zero-field optical gap E_g ~ 15 meV (Xiang 2021)
    print(f"  Mizzi Fig. 1c high-field transport E_a(40-44.5 T) = {Ea_40_K:.1f}-{Ea_445_K:.1f} K = {Ea_40_meV:.2f}-{Ea_445_meV:.2f} meV")
    print(f"    => Full transport gap 2*E_a (Mizzi SI Eq. 198)  = {D_tr_40:.2f}-{D_tr_445:.2f} meV")
    print(f"  Linear Zeeman closure (H_IM=46.5 T) of Mizzi main-text 2*Delta_0=16 meV: {D_rql_40:.2f} meV at 40 T")
    print(f"  Linear Zeeman closure (H_IM=46.5 T) of optical gap E_g=15 meV:           {D_opt_40:.2f} meV at 40 T")
    assert 1.0 < D_tr_40 < 1.1 and 2.0 < D_opt_40 < 2.3 and 2.1 < D_rql_40 < 2.3

    def p2p_3d_win(DI, Tv=0.8, TD=0.0, Np=1.0):
        arr = np.array([c_osc_gapped_lk_3d(bv, Tv, DI, TD=TD, Np=Np) for bv in B_101])
        return float(np.ptp(arr - np.polyval(np.polyfit(B_101, arr, 1), B_101)))

    def p2p_2d_win(DI, Tv=0.8, gamma_mol=3.8, TD=0.0):
        arr = []
        for bv in B_101:
            hwc = HBAR * E_CHG * bv / ms
            z1 = LAM * ms_r * Tv / bv
            d1 = PI * (DI * 1e-3 * E_CHG) / hwc
            xD = LAM * ms_r * TD / bv
            s = sum(((-1.0) ** p) * (-rt_gap_pp(p * z1, p * d1)) * math.exp(-p * xD) * math.cos(2.0 * PI * p * F_yb / bv) for p in range(1, 22))
            arr.append(6.0 * gamma_mol * s)
        arr = np.array(arr)
        return float(np.ptp(arr - np.polyval(np.polyfit(B_101, arr, 1), B_101)))

    # Critical gap thresholds (for Delta_I > 0.35 meV, where p2p(0.8 K) decreases with Delta_I)
    DI_50 = optimize.brentq(lambda d: p2p_3d_win(d, 0.8, 0.0, 1.0) - 0.25, 0.4, 2.0)
    DI_10 = optimize.brentq(lambda d: p2p_3d_win(d, 0.8, 0.0, 1.0) - 0.05, 0.4, 2.0)
    DI_10_td03 = optimize.brentq(lambda d: p2p_3d_win(d, 0.8, 0.3, 1.0) - 0.05, 0.4, 2.0)
    DI_50_2d = optimize.brentq(lambda d: p2p_2d_win(d, 0.8, 3.8, 0.0) - 0.25, 0.4, 2.0)
    DI_10_2d = optimize.brentq(lambda d: p2p_2d_win(d, 0.8, 3.8, 0.0) - 0.05, 0.4, 2.0)
    print("\n  Critical gap thresholds at T = 0.8 K (vs Chen 2025 0.5 mJ mol^-1 K^-2):")
    print(f"    3D Np=1 (TD=0.0 K): <50% (<0.25) for Delta_I > {DI_50:.2f} meV; <10% (<0.05) for Delta_I > {DI_10:.2f} meV")
    print(f"    3D Np=1 (TD=0.3 K): <10% (<0.05) for Delta_I > {DI_10_td03:.2f} meV")
    print(f"    2D (gamma=3.8, TD=0): <50% (<0.25) for Delta_I > {DI_50_2d:.2f} meV; <10% (<0.05) for Delta_I > {DI_10_2d:.2f} meV")

    print("\n  Full gap dependence at T = 0.8 K across geometries & Dingle broadening [mJ mol^-1 K^-2]:")
    print(f"  {'DI(meV)':>7s} | {'3D Np=1,TD=0':>12s} | {'3D Np=1,TD=0.3':>14s} | {'3D Np=6,TD=0':>12s} | {'2D(g=3.8,TD=0)':>14s} | {'T_pi(40T) K':>11s}")
    hwc_40 = (HBAR * E_CHG * 40.0 / ms) / E_CHG * 1e3
    for DI in [0.0, 0.2, 0.35, 0.4, 0.53, 0.6, 0.72, 0.8, 1.0, 1.05, 1.2, 1.5, 2.0, 2.24, 4.0, 8.0]:
        d1_40 = PI * DI / hwc_40
        t_lo = 0.3 if DI < 3.0 else 1.5
        T_pi_40 = optimize.brentq(lambda t: -rt_gap_pp(LAM * ms_r * t / 40.0, d1_40), t_lo, 10.0)
        assert T_pi_40 > 0.60
        print(
            f"  {DI:7.2f} | {p2p_3d_win(DI,0.8,0.0,1.0):12.3e} | {p2p_3d_win(DI,0.8,0.3,1.0):14.3e} | "
            f"{p2p_3d_win(DI,0.8,0.0,6.0):12.3e} | {p2p_2d_win(DI,0.8,3.8,0.0):14.3e} | {T_pi_40:11.3f}"
        )
    print("  Shortfall vs Chen 2025 (0.5 mJ mol^-1 K^-2 at 0.8 K) across justified gap range:")
    for DI in [1.00, 1.05, 1.50, 2.00, 2.24, 8.00]:
        s3 = 0.5 / p2p_3d_win(DI, 0.8, 0.0, 1.0)
        s2 = 0.5 / p2p_2d_win(DI, 0.8, 3.8, 0.0)
        print(f"    DI = {DI:4.2f} meV: 3D Np=1 shortfall = {s3:.3e}x | 2D (gamma=3.8) shortfall = {s2:.3e}x")

    # 2e. Asymmetric heavy-f band sensitivity (r = m_c/m_f < 1, fixed m_c = 6.6 m_e, direct l = 0 3D quadrature)
    def c_over_t_asym_3d_direct(B_val, T_val, Delta_I_meV, r_mass):
        hwc = HBAR * E_CHG * B_val / ms
        kT = KB * T_val
        dh = 0.5 * Delta_I_meV * 1e-3 * E_CHG
        V = dh * (1.0 + r_mass) / (2.0 * math.sqrt(r_mass))
        pref = (KB / T_val) * 2.0 * (E_CHG * B_val / (2.0 * PI * HBAR)) * (1.0 / PI) * (math.sqrt(2.0 * ms * kT) / HBAR) * V_MOL_YBB12 * 1e3
        E_cut = max(40.0 * kT, dh + 30.0 * kT)
        u_span = (E_cut + 2.0 * V) / r_mass
        l_max = int(math.ceil((EF_J + u_span) / hwc - 0.5)) + 5
        V_t = V / kT
        u_span_t = u_span / kT
        a_m = 0.5 * (1.0 - r_mass)
        a_p = 0.5 * (1.0 + r_mass)
        eps_pk = abs((1.0 - r_mass) / (2.0 * math.sqrt(r_mass) * a_p) * V_t)
        total = 0.0
        for l in range(0, l_max + 1):
            xi_t = ((l + 0.5) * hwc - EF_J) / kT
            if xi_t > u_span_t:
                continue
            s_lo = math.sqrt(max(-u_span_t - xi_t, 0.0))
            s_hi = math.sqrt(max(u_span_t - xi_t, 0.0) + 1e-30)

            def integrand(s):
                eps = xi_t + s * s
                rad = math.hypot(a_p * eps, V_t)
                ep = abs(a_m * eps + rad)
                em = abs(a_m * eps - rad)
                val = 0.0
                if ep < 700.0:
                    val += (ep * ep) / (4.0 * math.cosh(0.5 * ep) ** 2)
                if em < 700.0:
                    val += (em * em) / (4.0 * math.cosh(0.5 * em) ** 2)
                return val

            pts = []
            for eps0 in (-eps_pk, 0.0, eps_pk):
                if eps0 > xi_t:
                    s0 = math.sqrt(eps0 - xi_t)
                    if s_lo < s0 < s_hi:
                        pts.append(s0)
            val, _ = integrate.quad(integrand, s_lo, s_hi, points=pts, epsabs=1e-13, epsrel=1e-10, limit=250)
            total += val
        return pref * total

    print("\n2e. Heavy-f band mass asymmetry r = m_c/m_f < 1 (fixed m_c = 6.6 m_e, T = 0.8 K, B in [38.9, 41.4] T):")
    B_asym = np.linspace(38.9, 41.4, 26)
    for r_mass in [1.0, 0.5, 0.2, 0.1]:
        res_r = []
        for DI in [0.4, 1.0, 2.0]:
            vals = np.array([c_over_t_asym_3d_direct(bv, 0.8, DI, r_mass) for bv in B_asym])
            osc = vals - np.polyval(np.polyfit(B_asym, vals, 1), B_asym)
            res_r.append((DI, float(np.mean(vals)), float(np.ptp(osc))))
        print(
            f"  r = {r_mass:3.1f} (m_f={6.6/r_mass:4.1f} m_e): "
            + " | ".join(f"DI={d:.1f}: p2p={p:.2e} (mean={m:.2e})" for d, m, p in res_r)
        )
        if r_mass == 0.2:
            assert res_r[0][2] < 0.10
            assert res_r[1][2] < 3e-4

    # 2f. Like-for-like temperature comparison with Chen et al. (PRL 2025, arXiv:2501.07471) Fig. 3(a)
    chen_data = [
        # (T_K, 2*A1_670T, n17_p2v, n16_p2v)
        (0.80, 0.5504, 0.6510, 0.4868),
        (0.93, 0.5461, 0.6680, 0.4500),
        (1.30, 0.3548, 0.3099, 0.4769),
        (1.45, 0.3154, 0.2576, 0.4458),
        (1.80, 0.3091, 0.1755, 0.4161),
        (2.20, 0.2109, 0.1344, 0.2731),
        (2.40, 0.1164, 0.0722, 0.1727),
        (2.67, 0.0640, 0.0977, 0.1613),
        (3.00, 0.0503, 0.0665, 0.1160),
    ]
    B_chen = np.linspace(37.0, 41.4, 201)
    invB_c = 1.0 / B_chen
    X_fit = np.column_stack([np.ones_like(invB_c), invB_c, np.cos(2.0 * PI * F_yb * invB_c), np.sin(2.0 * PI * F_yb * invB_c)])

    def model_2A1(Tv, DI, TD=0.0):
        vals = np.array([c_osc_gapped_lk_3d(bv, Tv, DI, TD=TD) for bv in B_chen])
        coef, *_ = np.linalg.lstsq(X_fit, vals, rcond=None)
        return float(2.0 * math.hypot(coef[2], coef[3]))

    print("\n2f. Like-for-like comparison across ALL 9 temperatures of Chen et al. (2025) Fig. 3(a):")
    print("    (Fundamental 2*A_1(670 T) over [37.0, 41.4] T [mJ mol^-1 K^-2] and normalized A(T)/A(0.8 K))")
    print("  T(K) | Chen_2A1(norm)  | Gapless,TD=0(norm) | Gapless,TD=0.3(norm) | DI=0.4(norm)    | DI=1.0(norm)     | DI=2.0(norm)")
    base_m = {k: model_2A1(0.80, *k) for k in [(0.0, 0.0), (0.0, 0.3), (0.4, 0.0), (1.0, 0.0), (2.0, 0.0)]}
    for Tv, c2a1, n17, n16 in chen_data:
        g0 = model_2A1(Tv, 0.0, 0.0)
        g3 = model_2A1(Tv, 0.0, 0.3)
        d04 = model_2A1(Tv, 0.4, 0.0)
        d10 = model_2A1(Tv, 1.0, 0.0)
        d20 = model_2A1(Tv, 2.0, 0.0)
        print(
            f"  {Tv:4.2f} | {c2a1:.3f} ({c2a1/chen_data[0][1]:5.2f}x) | "
            f"{g0:.3f} ({g0/base_m[(0.0,0.0)]:5.2f}x)     | "
            f"{g3:.3f} ({g3/base_m[(0.0,0.3)]:5.2f}x)       | "
            f"{d04:.3f} ({d04/base_m[(0.4,0.0)]:5.2f}x) | "
            f"{d10:.2e} ({d10/base_m[(1.0,0.0)]:4.2f}x) | "
            f"{d20:.2e} ({d20/base_m[(2.0,0.0)]:5.2f}x)"
        )
    assert model_2A1(1.30, 0.0, 0.0) > model_2A1(0.80, 0.0, 0.0)
    assert model_2A1(3.00, 2.0, 0.0) / model_2A1(0.80, 2.0, 0.0) > 4.0
    assert model_2A1(0.93, 0.4, 0.0) / model_2A1(0.80, 0.4, 0.0) < 0.55

    # 2g. Explicit SmB6 Theorem 2 calculations (LaBarre 2022 heat capacity + Tan 2015 torque < 1 K)
    print("\n2g. Explicit SmB6 gapped two-band calculations (LaBarre 2022 C_V and Tan 2015 torque):")
    phi_sm = np.linspace(0, 2.0 * PI, 4000, endpoint=False)
    for lbl, Bv, Tv, msv, obs_C_semi in [
        ("LaBarre Fig. 5b (16 T, 0.58 K, m*=4.7 m_e)", 16.0, 0.58, 4.7, 0.20),
        ("LaBarre Fig. 4  (11.9 T, 0.518 K, m*=6.6 m_e)", 11.9, 0.518, 6.6, 0.015),
    ]:
        hwc_s = (HBAR * E_CHG * Bv / (msv * ME)) / E_CHG * 1e3
        z1_s = LAM * msv * Tv / Bv
        pref_Om_s = 2.0 * (E_CHG / (2.0 * PI * HBAR)) ** 1.5 * (E_CHG * HBAR / (msv * ME)) * (Bv**2.5) / (PI**2 * math.sqrt(2.0 * PI))
        pref_C_s = Tv * pref_Om_s * ((LAM * msv / Bv) ** 2) * V_MOL_SMB6 * 1e3
        print(f"  {lbl} (hwc={hwc_s:.3f} meV, obs C_semi={obs_C_semi} mJ/(mol K)):")
        for DI in [0.0, 0.5, 1.0, 3.5]:
            d1_s = PI * DI / hwc_s
            sig = np.zeros_like(phi_sm)
            for p in range(1, 22):
                sig += ((-1.0) ** p / math.sqrt(p)) * (-rt_gap_pp(p * z1_s, p * d1_s)) * np.cos(p * phi_sm - PI / 4.0)
            C_semi = 0.5 * pref_C_s * float(np.ptp(sig))
            print(f"    Delta_I = {DI:3.1f} meV: C_semi = {C_semi:.3e} mJ/(mol K) (shortfall: {obs_C_semi/max(C_semi,1e-300):.2e}x)")
            if "Fig. 5b" in lbl and DI == 3.5:
                assert obs_C_semi / C_semi > 1e15

    print("  Tan et al. (2015) FZ SmB6 torque dHvA R(0.03 K) / R(1.0 K) (bulk gap 3.5-15 meV, unchanged to 45 T):")
    for lbl, Bv, msv in [("rho 330 T (30 T, m*=0.18 m_e)", 30.0, 0.18), ("alpha 11 kT (35 T, m*=0.60 m_e)", 35.0, 0.60)]:
        hwc_s = (HBAR * E_CHG * Bv / (msv * ME)) / E_CHG * 1e3
        for r_m in [1.0, 0.2]:
            for DI in [3.5, 7.0]:
                d_c = PI * DI / hwc_s
                r003 = rt_gap_asym(LAM * msv * 0.03 / Bv, d_c, r_m)
                r100 = rt_gap_asym(LAM * msv * 1.00 / Bv, d_c, r_m)
                r10 = rt_gap_asym(LAM * msv * 10.0 / Bv, d_c, r_m)
                ratio = r003 / r100
                print(f"    {lbl:31s} r={r_m:.1f}, DI={DI:3.1f} meV: R(0.03)/R(1K) = {ratio:.8f} (R(0.03)={r003:.4e}, R(10K)={r10:.4e})")
                assert abs(ratio - 1.0) < 1e-7

    # 2h. Exact audit of Samanta, Randeria & Banerjee (Oct 2026, arXiv:2610.20734, Appendix E Eqs. E5 & E9)
    print("\n2h. Audit of Samanta, Randeria & Banerjee (arXiv:2610.20734, Appendix E Eqs. E5 & E9):")
    Delta = 1.0
    tr = 0.5
    alpha_s = 4.0

    def g_tot(w):
        return np.exp(-alpha_s * (np.sqrt((Delta / 2.0) ** 2 + w**2) - tr * w)) + np.exp(
            -alpha_s * (np.sqrt((Delta / 2.0) ** 2 + w**2) + tr * w)
        )

    for w_test in [0.05, 0.2, 0.7]:
        assert abs(g_tot(w_test) - g_tot(-w_test)) < 1e-15
    dw = 1e-4
    g1_0 = (g_tot(dw) - g_tot(-dw)) / (2.0 * dw)
    g3_0 = (g_tot(2 * dw) - 2 * g_tot(dw) + 2 * g_tot(-dw) - g_tot(-2 * dw)) / (2.0 * dw**3)
    assert abs(g1_0) < 1e-12 and abs(g3_0) < 1e-8

    I0, _ = integrate.quad(lambda w: g_tot(w) / (2.0 * PI), 0.0, np.inf, epsabs=1e-15, epsrel=1e-13)
    print(f"  Exact T=0 integral I_0 = {I0:.12e}")
    print(f"  {'T/Delta':>8s} | {'|S(T)-I_0| (exact)':>18s} | {'exp(-Delta/2T)':>14s} | {'Samanta Eq.(E9) O(T)':>20s} | {'Error factor':>12s}")
    for T in [0.02, 0.04, 0.06, 0.08, 0.10]:
        ns = np.arange(0, 30000)
        wn = (2.0 * ns + 1.0) * PI * T
        ST = T * np.sum(g_tot(wn))
        diff = abs(ST - I0)
        samanta_term = 0.5 * T * g_tot(PI * T)
        err_fac = samanta_term / diff
        print(f"  {T:8.2f} | {diff:18.4e} | {math.exp(-Delta/(2*T)):14.3e} | {samanta_term:20.4e} | {err_fac:12.2e}")
        if T == 0.02:
            assert err_fac > 1e10
        if T == 0.04:
            assert err_fac > 1e5


def section_3_theorem_3():
    print("\n" + "=" * 78)
    print("THEOREM 3: PERIODIC LANDAU-COMB THERMAL-SHIFT BOUND (CHEN ET AL. PRL 2025)")
    print("=" * 78)

    x_star = optimize.brentq(lambda x: x * math.tanh(0.5 * x) - 2.0, 1.0, 4.0)
    z_pi = optimize.brentq(rt_pp, 1.0, 2.5)
    print(f"Kernel maximum x* = {x_star:.8f} (2*x* = {2*x_star:.6f} => 4.80 kB T)")
    print(f"LK heat-capacity pi-phase-shift zero z_pi = {z_pi:.8f}")
    assert abs(x_star - 2.39935728) < 1e-7
    assert abs(z_pi - 1.60611530) < 1e-7

    for a_val in [0.2, 0.5, 1.0, 1.8]:
        num_int, _ = integrate.quad(
            lambda x: (x**2 / (4.0 * math.cosh(0.5 * x) ** 2)) * math.cos(a_val * x),
            -40.0, 40.0, epsabs=1e-13, epsrel=1e-12, limit=200
        )
        ana_val = -PI**2 * float(rt_pp(PI * a_val))
        assert abs(num_int - ana_val) < 1e-11, f"Fourier mismatch at a={a_val}"
    print("Exact kernel Fourier identity int K(x) cos(a x) dx = -pi^2 R_T''(pi a) verified to < 1e-11.")

    F_yb = 670.0
    ms_r = 6.6
    ms = ms_r * ME
    EF_meV = (HBAR * E_CHG * F_yb / ms) / E_CHG * 1e3
    hwc_per_T = (HBAR * E_CHG / ms) / E_CHG * 1e3

    def c_osc_direct_ibp(B_val, T_val):
        hwc = hwc_per_T * B_val
        kT = KB_MEV * T_val
        ns = np.arange(0, 60)
        En = (ns + 0.5) * hwc

        def Kp(x):
            ch = math.cosh(0.5 * x)
            sh = math.sinh(0.5 * x)
            return (2.0 * x * ch - x * x * sh) / (4.0 * ch**3)

        def integrand(x):
            E = EF_meV + x * kT
            if E <= 0.0:
                return 0.0
            diff = E - En
            mask = diff > 0.0
            G = 2.0 * np.sum(np.sqrt(diff[mask])) - (4.0 / (3.0 * hwc)) * (E ** 1.5) + hwc / (24.0 * math.sqrt(E))
            return -hwc * (G / kT) * Kp(x)

        pts = [float((en - EF_meV) / kT) for en in En if abs(en - EF_meV) < 25.0 * kT]
        val, _ = integrate.quad(integrand, -25.0, 25.0, points=pts, epsabs=1e-11, epsrel=1e-10, limit=250)
        return val

    def c_osc_fourier_3d(B_val, T_val, TD=0.0, ph_sign=-1):
        hwc = hwc_per_T * B_val
        z1 = LAM * ms_r * T_val / B_val
        xD = LAM * ms_r * TD / B_val
        ps = np.arange(1, 60)
        s = np.sum(((-1.0) ** ps / np.sqrt(ps)) * (-PI**2 * rt_pp(ps * z1)) * np.exp(-ps * xD) * np.cos(2 * PI * ps * F_yb / B_val + ph_sign * PI / 4.0))
        return math.sqrt(2.0 * hwc) * s

    max_rel_err = 0.0
    for B_chk in [39.5, 40.2, 40.8, 41.3]:
        for T_chk in [0.8, 1.3, 2.4]:
            v_dir = c_osc_direct_ibp(B_chk, T_chk)
            v_fou = c_osc_fourier_3d(B_chk, T_chk)
            err = abs(v_dir - v_fou) / max(abs(v_fou), 1e-6)
            max_rel_err = max(max_rel_err, err)
    print(f"Direct IBP quadrature of Chen Eq.(1) vs exact Poisson sum max rel err = {max_rel_err:.2e}")
    assert max_rel_err < 1e-5

    hwc_414 = (HBAR * E_CHG * 41.4 / (6.6 * ME)) / E_CHG * 1e3
    hwc_390 = (HBAR * E_CHG * 39.0 / (5.6 * ME)) / E_CHG * 1e3
    kern_width_24 = 2.0 * x_star * KB_MEV * 2.4
    T_pi_16 = z_pi * 41.4 / (LAM * 6.6)
    T_pi_17 = z_pi * 39.0 / (LAM * 5.6)
    print("\nInternal energy-scale audit of Chen et al. (PRL 2025):")
    print(f"  n=16 (41.4 T, 6.6 m_e): hbar*wc = {hwc_414:.3f} meV, T_pi = {T_pi_16:.3f} K")
    print(f"  n=17 (39.0 T, 5.6 m_e): hbar*wc = {hwc_390:.3f} meV, T_pi = {T_pi_17:.3f} K")
    print(f"  At T = 2.4 K: kernel double-peak separation 4.80*kB*T = {kern_width_24:.3f} meV > hbar*wc (BOTH levels!)")
    assert kern_width_24 > hwc_414 and kern_width_24 > hwc_390
    assert T_pi_16 < 0.8 and T_pi_17 < 0.8

    phi = np.linspace(-PI, PI, 20001, endpoint=False)
    print("\nDouble-peak merging threshold z_merge (clean limit T_D = 0):")
    for dim, nu, ph in [("3D (electron or hole)", 0.5, -PI / 4.0), ("2D (delta comb)", 0.0, 0.0)]:
        z_last_two = 0.0
        for zv in np.linspace(0.5, 3.0, 251):
            ps = np.arange(1, 50)
            sig = np.sum(((-1.0) ** ps[:, None] / (ps[:, None] ** nu)) * (-rt_pp(ps[:, None] * zv)) * np.cos(ps[:, None] * phi[None, :] + ph), axis=0)
            sig_c = np.concatenate([sig[-1:], sig, sig[:1]])
            nmax = int(np.sum((sig_c[1:-1] > sig_c[:-2]) & (sig_c[1:-1] > sig_c[2:])))
            if nmax >= 2:
                z_last_two = float(zv)
        Tm16 = z_last_two * 41.4 / (LAM * 6.6)
        Tm17 = z_last_two * 39.0 / (LAM * 5.6)
        print(f"  {dim:22s}: z_merge = {z_last_two:.2f} => T_merge = {Tm16:.3f} K (n=16), {Tm17:.3f} K (n=17)")
        assert Tm16 < 1.25 and Tm17 < 1.25

    print("\nClosed-form analytic upper bound on |Delta B_peak(1.3 -> 2.4 K)| (arbitrary phase, R_S, T_D >= 0):")
    for ms_v, B0_v in [(6.6, 41.4), (5.6, 39.0)]:
        dB_per = B0_v**2 / F_yb
        for nu, dlab in [(0.5, "3D (nu=1/2)"), (0.0, "2D (nu=0)")]:
            z13 = LAM * ms_v * 1.3 / B0_v
            z24 = LAM * ms_v * 2.4 / B0_v
            eps13 = sum(p ** (1.0 - nu) * abs(float(rt_pp(p * z13))) / abs(float(rt_pp(z13))) for p in range(2, 40))
            eps24 = sum(p ** (1.0 - nu) * abs(float(rt_pp(p * z24))) / abs(float(rt_pp(z24))) for p in range(2, 40))
            dB_max = (dB_per / (2.0 * PI)) * (math.asin(min(1.0, eps13)) + math.asin(min(1.0, eps24)))
            print(f"  m*={ms_v:.1f} m_e, B={B0_v:.1f} T ({dlab}): z(1.3K)={z13:.3f}, eps={eps13:.4f} => |dB(1.3->2.4K)| <= {dB_max:.4f} T")
            assert dB_max < 0.28

    print("\nExact periodic-comb peak trajectories under BOTH fixed-mu and fixed-n (T_D = 0):")
    ps = np.arange(1, 35)
    for dim, ph_sign in [("3D electron", -1), ("3D hole", +1), ("2D delta", 0)]:
        for ms_v, B_cen in [(6.6, 41.4), (5.6, 39.0)]:
            n_int = round(F_yb / B_cen - 0.5)
            B_n = F_yb / (n_int + 0.5)
            dB_per = B_n**2 / F_yb
            B_grid = np.linspace(B_n - 0.55 * dB_per, B_n + 0.55 * dB_per, 2001)

            def eval_ensembles(T_val):
                z1 = LAM * ms_v * T_val / B_grid
                x0 = F_yb / B_grid
                Cmu = np.zeros_like(B_grid)
                Cn = np.zeros_like(B_grid)
                for i in range(len(B_grid)):
                    z = z1[i]
                    xb = x0[i]
                    if dim.startswith("3D"):
                        ph = ph_sign * PI / 4.0
                        Cmu[i] = math.sqrt(2.0) * np.sum(((-1.0) ** ps / np.sqrt(ps)) * (-PI**2 * rt_pp(ps * z)) * np.cos(2 * PI * ps * xb + ph))
                        target = (4.0 / 3.0) * xb**1.5
                        f_n = lambda x: (4.0 / 3.0) * x**1.5 + (1.0 / (PI * math.sqrt(2.0))) * np.sum(((-1.0) ** ps / ps**1.5) * rt_func(ps * z) * np.sin(2 * PI * ps * x + ph)) - target
                        xs = optimize.brentq(f_n, xb - 0.5, xb + 0.5)
                        D_tot = 2.0 * math.sqrt(xs) + math.sqrt(2.0) * np.sum(((-1.0) ** ps / np.sqrt(ps)) * rt_func(ps * z) * np.cos(2 * PI * ps * xs + ph))
                        Cmu_s = (PI**2 / 3.0) * 2.0 * math.sqrt(xs) + math.sqrt(2.0) * np.sum(((-1.0) ** ps / np.sqrt(ps)) * (-PI**2 * rt_pp(ps * z)) * np.cos(2 * PI * ps * xs + ph))
                        dndtau = PI * math.sqrt(2.0) * np.sum(((-1.0) ** ps / np.sqrt(ps)) * rt_prime(ps * z) * np.sin(2 * PI * ps * xs + ph))
                        Cn[i] = (Cmu_s - (dndtau**2) / D_tot) - (PI**2 / 3.0) * 2.0 * math.sqrt(xb)
                    else:
                        Cmu[i] = 2.0 * np.sum(((-1.0) ** ps) * (-PI**2 * rt_pp(ps * z)) * np.cos(2 * PI * ps * xb))
                        f_n = lambda x: x + (1.0 / PI) * np.sum(((-1.0) ** ps / ps) * rt_func(ps * z) * np.sin(2 * PI * ps * x)) - xb
                        xs = optimize.brentq(f_n, xb - 0.5, xb + 0.5)
                        D_tot = 1.0 + 2.0 * np.sum(((-1.0) ** ps) * rt_func(ps * z) * np.cos(2 * PI * ps * xs))
                        Cmu_s = (PI**2 / 3.0) + 2.0 * np.sum(((-1.0) ** ps) * (-PI**2 * rt_pp(ps * z)) * np.cos(2 * PI * ps * xs))
                        dndtau = 2.0 * PI * np.sum(((-1.0) ** ps) * rt_prime(ps * z) * np.sin(2 * PI * ps * xs))
                        Cn[i] = (Cmu_s - (dndtau**2) / D_tot) - (PI**2 / 3.0)
                return Cmu, Cn

            res = {T: eval_ensembles(T) for T in [0.8, 1.3, 2.4]}

            def track(idx):
                a24 = res[2.4][idx]
                lm24 = np.where((a24[1:-1] > a24[:-2]) & (a24[1:-1] > a24[2:]))[0] + 1
                b24 = B_grid[lm24[np.argmin(np.abs(B_grid[lm24] - B_n))]]

                def near(arr, ref):
                    lm = np.where((arr[1:-1] > arr[:-2]) & (arr[1:-1] > arr[2:]))[0] + 1
                    lm = lm[np.abs(B_grid[lm] - ref) <= 0.45 * dB_per]
                    return B_grid[lm[np.argmax(arr[lm])]]

                b13 = near(res[1.3][idx], b24)
                b08 = near(res[0.8][idx], b13)
                return b08, b13, b24

            m08, m13, m24 = track(0)
            n08, n13, n24 = track(1)
            print(
                f"  {dim:11s} m*={ms_v:.1f} B={B_cen:.1f} | "
                f"Fixed-mu: dB(0.8->2.4)={m24-m08:+.3f}T, dB(1.3->2.4)={m24-m13:+.4f}T | "
                f"Fixed-n: dB(0.8->2.4)={n24-n08:+.3f}T, dB(1.3->2.4)={n24-n13:+.4f}T"
            )
            assert abs(m24 - m13) < 0.15 and abs(n24 - n13) < 0.13
            if dim == "3D electron":
                assert (m24 - m08) > 0.40 and (n24 - n08) > 0.35

    dcyc_16 = F_yb * (1.15 / 40.2**2)
    dcyc_17 = F_yb * (0.95 / 38.2**2)
    dFdT_16 = -F_yb * (0.74 / 40.2)
    dFdT_17 = -F_yb * (0.59 / 38.2)
    print(f"\nChen Fig. 3b observed drift: {dcyc_16:.2f} cycles (n=16, dF/dT={dFdT_16:.1f} T/K), {dcyc_17:.2f} cycles (n=17, dF/dT={dFdT_17:.1f} T/K)")
    assert 0.40 < dcyc_16 < 0.55 and 0.40 < dcyc_17 < 0.50


def section_4_theorem_4():
    print("\n" + "=" * 78)
    print("THEOREM 4: MAXWELL RELATION, 3D ELLIPSOID CEILING, LABARRE & KURIHARA AUDITS")
    print("=" * 78)

    B_t = 10.0
    m_t = ME
    wc_t = E_CHG * B_t / m_t
    EF_t = 1000.0 * HBAR * wc_t
    F_t = m_t * EF_t / (E_CHG * HBAR)

    def omega_3d_spinless(B_v):
        wcv = E_CHG * B_v / m_t
        lmax = int(math.floor(EF_t / (HBAR * wcv) - 0.5))
        ls = np.arange(0, lmax + 1)
        dE = EF_t - HBAR * wcv * (ls + 0.5)
        return (E_CHG * B_v / (2.0 * PI * HBAR)) * np.sum(-(2.0 / (3.0 * PI)) * math.sqrt(2.0 * m_t / HBAR**2) * dE**1.5)

    invB = np.linspace(1.0 / B_t - 10.0 / F_t, 1.0 / B_t + 10.0 / F_t, 20001)
    Om_arr = np.array([omega_3d_spinless(1.0 / ib) for ib in invB])
    Om_osc = Om_arr - np.polyval(np.polyfit(invB - 1.0 / B_t, Om_arr, 2), invB - 1.0 / B_t)
    ph = 2.0 * PI * F_t * invB
    amp1_spinful_num = 2.0 * math.hypot(
        2.0 * np.trapezoid(Om_osc * np.cos(ph), invB) / (invB[-1] - invB[0]),
        2.0 * np.trapezoid(Om_osc * np.sin(ph), invB) / (invB[-1] - invB[0]),
    )
    amp1_spinful_ana = (E_CHG / (2.0 * PI * HBAR)) ** 1.5 * (E_CHG * HBAR / m_t) * (B_t**2.5) / (PI**2 * math.sqrt(2.0 * PI))
    ratio_lk = amp1_spinful_num / amp1_spinful_ana
    print(f"Direct 3D Landau-sum verification of LK Omega_osc prefactor: num/ana = {ratio_lk:.6f}")
    assert abs(ratio_lk - 1.0) < 1e-3

    phi = np.linspace(0, 2 * PI, 10000)

    def U_3D_semi(z1):
        ps = np.arange(1, 50)
        sig = np.sum(((-1.0) ** ps[:, None] / np.sqrt(ps[:, None])) * (-rt_pp(ps[:, None] * z1)) * np.cos(ps[:, None] * phi[None, :] - PI / 4.0), axis=0)
        return (3.0 / math.sqrt(2.0)) * 0.5 * (float(np.max(sig)) - float(np.min(sig)))

    B_yb = 40.0
    T_yb = 0.8
    F_yb = 670.0
    ms_r = 6.6
    z1_yb = LAM * ms_r * T_yb / B_yb
    for mx_r, my_r, mz_r, alpha_v, gs_v, Np_v in [
        (6.6, 6.6, 6.6, 1.0, 2, 1),
        (3.3, 13.2, 1.5, 1.0, 1, 3),
        (6.6, 6.6, 20.0, 0.25, 2, 6),
    ]:
        mc_obs = math.sqrt(mx_r * my_r) * ME
        mc_true = alpha_v * mc_obs
        mz_true = alpha_v * mz_r * ME
        F_true = alpha_v * F_yb
        b_v = alpha_v * B_yb
        EF_v = HBAR * E_CHG * F_true / mc_true
        App_v = 2.0 * PI * mc_true / mz_true
        gamma_tot = Np_v * (gs_v * KB**2 / 6.0) * (math.sqrt(2.0 * EF_v) / HBAR**3) * mc_true * math.sqrt(mz_true)
        pref_Om = Np_v * (gs_v / 2.0) * (E_CHG / (2.0 * PI * HBAR)) ** 1.5 * (E_CHG * HBAR / mc_true) * (b_v**2.5) / (PI**2 * math.sqrt(App_v))
        ps = np.arange(1, 50)
        sig_C_T = pref_Om * ((z1_yb / T_yb) ** 2) * np.sum(((-1.0) ** ps[:, None] / np.sqrt(ps[:, None])) * (-rt_pp(ps[:, None] * z1_yb)) * np.cos(ps[:, None] * phi[None, :] - PI / 4.0), axis=0)
        semi_ratio = 0.5 * (float(np.max(sig_C_T)) - float(np.min(sig_C_T))) / gamma_tot
        expected = math.sqrt(B_yb / F_yb) * U_3D_semi(z1_yb)
        assert abs(semi_ratio - expected) / expected < 1e-12

    u3d_yb = U_3D_semi(z1_yb)
    ceil_semi_yb = math.sqrt(B_yb / F_yb) * u3d_yb
    ceil_p2p_yb = 2.0 * ceil_semi_yb
    print("Universal 3D ellipsoid bound verified invariant to <1e-12 across (mx, my, mz, alpha, g_s, N_p)!")
    print(f"  At YbB12 (40 T, 0.8 K, m*=6.6 m_e, z1={z1_yb:.4f}): U_3D = {u3d_yb:.4f}")
    print(f"  Max (Delta C/T)_semi / gamma = {100*ceil_semi_yb:.2f}%, max p2p / gamma = {100*ceil_p2p_yb:.2f}%")
    print(f"  With gamma = 3.8 mJ/(mol K^2): max 3D ellipsoid p2p = {3.8*ceil_p2p_yb:.3f} mJ/(mol K^2) (semi {3.8*ceil_semi_yb:.3f})")

    M_perp_Am2 = 1.4e-9
    phi_deg = 11.3
    M_par_Am2 = M_perp_Am2 / math.tan(math.radians(phi_deg))
    B1, T1 = 45.0, 0.35
    B2, T2 = 40.0, 0.80
    z1_1 = LAM * ms_r * T1 / B1
    z1_2 = LAM * ms_r * T2 / B2

    print("\nMatched-(B,T) exact Maxwell propagation (Xiang 2018 Fig. 1D -> Chen 2025 40 T, 0.8 K):")
    for V_mm3, v_lab in [(0.46, "Sample N2 (2.3x1.0x0.2 mm^3, Xiang 2022)"), (0.20, "Sample N1 ref (1.0x1.0x0.2 mm^3)")]:
        V_m3 = V_mm3 * 1e-9
        n_mol = V_m3 / V_MOL_YBB12
        M_par_mol_1 = M_par_Am2 / n_mol
        for dim_lab, p_exp_M, p_exp_C, ph0 in [
            ("3D", 1.5, 0.5, -PI / 4.0),
            ("2D", 1.0, 0.0, 0.0),
        ]:
            beta_Om = 2.5 if dim_lab == "3D" else 2.0
            for TD_v in [0.0, 0.3]:
                ps = np.arange(1, 50)
                RD1 = np.exp(-ps * LAM * ms_r * TD_v / B1)
                RD2 = np.exp(-ps * LAM * ms_r * TD_v / B2)
                sM = np.sum(((-1.0) ** ps[:, None] / (ps[:, None] ** p_exp_M)) * rt_func(ps[:, None] * z1_1) * RD1[:, None] * np.sin(ps[:, None] * phi[None, :] + ph0), axis=0)
                sC = np.sum(((-1.0) ** ps[:, None] / (ps[:, None] ** p_exp_C)) * (-rt_pp(ps[:, None] * z1_2)) * RD2[:, None] * np.cos(ps[:, None] * phi[None, :] + ph0), axis=0)
                amp_M_dimless = 0.5 * (float(np.max(sM)) - float(np.min(sM)))
                p2p_C_dimless = float(np.max(sC)) - float(np.min(sC))
                pref_ratio = ((B2 / B1) ** (beta_Om - 2.0)) * ((LAM * ms_r) ** 2 / (2.0 * PI * F_yb))
                dC_T_p2p_mJ = M_par_mol_1 * pref_ratio * (p2p_C_dimless / amp_M_dimless) * 1e3
                if V_mm3 == 0.46 or TD_v == 0.0:
                    print(f"  {v_lab:40s} | {dim_lab} TD={TD_v:.1f}K: pred p2p Delta C/T = {dC_T_p2p_mJ:.3f} mJ mol^-1 K^-2 (semi {0.5*dC_T_p2p_mJ:.3f})")
                if V_mm3 == 0.46 and dim_lab == "3D" and TD_v == 0.0:
                    assert 0.35 < dC_T_p2p_mJ < 0.50

    ps = np.arange(1, 50)
    sig_sph = np.sum(((-1.0) ** ps[:, None] / np.sqrt(ps[:, None])) * (-rt_pp(ps[:, None] * z1_2)) * np.cos(ps[:, None] * phi[None, :] - PI / 4.0), axis=0)
    p2p_sph_dimless = float(np.max(sig_sph)) - float(np.min(sig_sph))
    for gs_v in [2, 1]:
        pref_Om_1 = (gs_v / 2.0) * (E_CHG / (2.0 * PI * HBAR)) ** 1.5 * (E_CHG * HBAR / (ms_r * ME)) * (B2**2.5) / (PI**2 * math.sqrt(2.0 * PI))
        dCT_1sph_p2p = pref_Om_1 * ((LAM * ms_r / B2) ** 2) * p2p_sph_dimless * V_MOL_YBB12 * 1e3
        gamma_1sph = (gs_v * KB**2 / 6.0) * (math.sqrt(2.0 * (HBAR * E_CHG * F_yb / (ms_r * ME))) / HBAR**3) * ((ms_r * ME) ** 1.5) * V_MOL_YBB12 * 1e3
        print(f"  YbB12 single 3D sphere (g_s={gs_v}, TD=0, 40T, 0.8K): gamma_1 = {gamma_1sph:.2f}, max p2p Delta C/T = {dCT_1sph_p2p:.3f} mJ mol^-1 K^-2")

    t_yb = 0.2e-3
    A_per_mol = (2.0 / t_yb) * V_MOL_YBB12
    s2d = np.sum(((-1.0) ** ps[:, None]) * (-rt_pp(ps[:, None] * z1_2)) * np.cos(ps[:, None] * phi[None, :]), axis=0)
    p2p_2d_fac = float(np.max(s2d)) - float(np.min(s2d))
    print("\n2D surface-state ceiling on YbB12 Delta C/T (t = 0.2 mm, m* = 6.6 m_e, T_D = 0):")
    for gs_s in [1, 2]:
        gamma_2d = (PI / 6.0) * gs_s * KB**2 * (ms_r * ME) / HBAR**2
        dCT_surf = 6.0 * gamma_2d * p2p_2d_fac * A_per_mol * 1e3
        print(f"  g_s = {gs_s}: max p2p Delta C/T = {dCT_surf:.3e} mJ mol^-1 K^-2 ({0.5/dCT_surf:.0f}x below Chen 2025!)")
        assert 0.5 / dCT_surf > 5000.0

    print("\nMinimum metallic puddle diameter 2 R_c = 2 * sqrt(2*hbar*F/e) / B:")
    for lbl, Fv, Bv in [
        ("SmB6 alpha (11 kT, 24 T)", 11000.0, 24.0),
        ("SmB6 alpha (11 kT, 35 T)", 11000.0, 35.0),
        ("SmB6 rho (330 T, 10 T)", 330.0, 10.0),
        ("YbB12 (670 T, 35 T)", 670.0, 35.0),
        ("YbB12 (670 T, 40 T)", 670.0, 40.0),
    ]:
        Rc_nm = math.sqrt(2.0 * HBAR * Fv / E_CHG) / Bv * 1e9
        print(f"  {lbl:28s}: R_c = {Rc_nm:6.1f} nm, 2*R_c = {2*Rc_nm:6.1f} nm")

    dMdT_h = 7.3e-10 * MUB * NA
    d2MdT2_h = (7.3e-10 / 2.0) * MUB * NA
    dCT_h_alpha = (30.0**2 / (2.0 * PI * 14700.0)) * d2MdT2_h * 1e3
    M_rho_h = 2.2e-5 * MUB * NA
    c_rho_h = LAM * 0.12 / 18.0
    dCT_h_rho = (18.0**2 / (2.0 * PI * 31.0)) * M_rho_h * (c_rho_h**2 / 3.0) * 1e3
    print("\nHartstein 2018 FZ SmB6 Maxwell-implied Delta C/T:")
    print(f"  alpha (Fig. 2d, 14.7 kT, 30 T): ~ {dCT_h_alpha:.2e} mJ mol^-1 K^-2")
    print(f"  rho'  (Fig. 1e, 31 T, 18 T):    ~ {dCT_h_rho:.2e} mJ mol^-1 K^-2")

    print("\nLaBarre et al. (2022, arXiv:2204.05392) Flux SmB6 Audit:")
    for lbl, B_v, T_v, ms_v, TD_star in [
        ("Fig. 4 (11.9T, 0.518K, m*=6.6, TD*=2K)", 11.9, 0.518, 6.6, 2.0),
        ("Fig. 4 (11.9T, 0.518K, m*=6.6, TD_band=2K=>TD*=13.2K)", 11.9, 0.518, 6.6, 13.2),
        ("Fig. 5b (16T, 0.58K, m*=4.7, TD*=1K)", 16.0, 0.58, 4.7, 1.0),
        ("Fig. 5b (16T, 0.58K, m*=4.7, clean TD*=0K)", 16.0, 0.58, 4.7, 0.0),
    ]:
        z = LAM * ms_v * T_v / B_v
        fD = math.exp(-LAM * TD_star / B_v)
        sig_lb = np.sum(
            2.0 * KB * (E_CHG * B_v / (2.0 * PI * HBAR)) ** 1.5 / math.sqrt(2.0 * PI)
            * (ps[:, None] ** (-0.5)) * (-z * rt_pp(ps[:, None] * z)) * (fD ** ps[:, None]) * np.cos(ps[:, None] * phi[None, :]),
            axis=0,
        ) * V_MOL_SMB6 * 1e3
        C_semi = 0.5 * (float(np.max(sig_lb)) - float(np.min(sig_lb)))
        print(f"  {lbl:55s}: z={z:.3f}, C_semi={C_semi:.4e} mJ/(mol K)")
        if "TD*=1K" in lbl:
            assert 0.20 / C_semi > 15.0

    z_lb = LAM * 4.7 * 0.58 / 16.0
    for F_lb in [341.0, 1399.0]:
        M0_mol = (2.0 * PI * F_lb / 16.0**2) * (0.58 / z_lb**2) * (0.20e-3 / abs(float(rt_pp(z_lb))))
        M0_muB = M0_mol / (NA * MUB)
        MT_muB = M0_muB * float(rt_func(z_lb))
        print(f"  Maxwell M_osc for C_semi=0.20 mJ/molK (F={F_lb:.0f}T): M0(T->0)={M0_muB:.2e} muB/Sm (at 0.58K: {MT_muB:.2e} muB/Sm)")

    print("\nKurihara et al. (May 2026, arXiv:2605.04350) Appendix A Audit:")
    C11 = 36.0e10
    B_k, T_k = 39.0, 0.5
    C_semi_k = 2.5e-5 * C11
    xT_k = LAM * 15.0 * T_k / B_k
    xD_k = LAM * 15.0 * 0.01 / B_k
    pref_k_A2 = 4.0 * (E_CHG / (2.0 * PI * HBAR)) ** 1.5 * (E_CHG * HBAR / (15.0 * ME)) * math.sqrt(B_k) * float(rt_func(xT_k)) * math.exp(-xD_k)
    bound_k_semi = C_semi_k / pref_k_A2
    bound_k_p2p = (5.0e-5 * C11) / pref_k_A2
    ratio_k4 = bound_k_semi / 6.1e7
    print(f"  Kurihara Eq.(A2) with m*=15 m_e, TD=0.01 K, semi-amp 2.5e-5: {bound_k_semi:.3e} T^2 ({ratio_k4:.3f}x Kurihara Eq. A7 = 6.1e7)")
    print(f"  (If 5e-5 treated as semi-amplitude: {bound_k_p2p:.3e} T^2 = {bound_k_p2p/6.1e7:.3f}x Eq. A7)")
    assert abs(ratio_k4 - 4.0) < 0.02
    for ms_v in [15.0, 6.6]:
        for td_v in [0.01, 0.30]:
            for gs_v in [2, 1]:
                xT_ = LAM * ms_v * T_k / B_k
                xD_ = LAM * ms_v * td_v / B_k
                pref_ = (gs_v / 2.0) * 4.0 * (E_CHG / (2.0 * PI * HBAR)) ** 1.5 * (E_CHG * HBAR / (ms_v * ME)) * math.sqrt(B_k) * float(rt_func(xT_)) * math.exp(-xD_)
                bnd = C_semi_k / pref_
                dlnBF = math.sqrt(bnd * math.sqrt(2.0 * PI)) / 700.0
                Xi_meV = (HBAR * E_CHG * 700.0 / (ms_v * ME)) / E_CHG * 1e3 * dlnBF
                print(f"  m*={ms_v:4.1f} m_e, TD={td_v:4.2f} K, g_s={gs_v}: (S_F'')^-1/2 (dBF/de)^2 <= {bnd:.3e} T^2 | |dlnBF/de| <= {dlnBF:4.1f} | Xi <= {Xi_meV:5.1f} meV")


def section_5_theorem_5():
    print("\n" + "=" * 78)
    print("THEOREM 5: SODEMANN-CHOWDHURY-SENTHIL U(1) GAUGE-FIELD PINNING BOUND")
    print("=" * 78)
    scs_const = 6.0 * PI**2 * math.sqrt(2.0)
    print(f"Exact 3D SCS constant 2*pi^2*(chi_osc/chi_psi) = 6*pi^2*sqrt(2) = {scs_const:.6f}")
    assert abs(scs_const - 83.746370) < 1e-4

    for lbl, Fv, Bv, Tv, ms_v, RD_v in [
        ("YbB12 (40 T, 0.30 K, m*=6.6, RD=1.00)", 670.0, 40.0, 0.30, 6.6, 1.0),
        ("YbB12 (40 T, 0.30 K, m*=6.6, RD=0.30)", 670.0, 40.0, 0.30, 6.6, 0.30),
        ("YbB12 (40 T, 0.30 K, m*=6.6, RD=0.05)", 670.0, 40.0, 0.30, 6.6, 0.05),
        ("YbB12 (45 T, 0.35 K, m*=6.6, RD=0.30)", 670.0, 45.0, 0.35, 6.6, 0.30),
        ("SmB6 alpha (35 T, 1.0 K, m*=0.6, B0=200T)", 11000.0, 35.0, 1.0, 0.6, math.exp(-200.0 / 35.0)),
        ("SmB6 alpha (35 T, 0.3 K, m*=0.6, B0=200T)", 11000.0, 35.0, 0.3, 0.6, math.exp(-200.0 / 35.0)),
    ]:
        z1 = LAM * ms_v * Tv / Bv
        RT = float(rt_func(z1))
        oma_max = 1.0 / (scs_const * (Fv / Bv) ** 1.5 * RT * RD_v)
        chi_ratio_min = (1.0 / oma_max) - 1.0
        print(f"  {lbl:42s}: z1={z1:.3f}, RT={RT:.4f}, RD={RD_v:.4f} => 1-alpha < {oma_max:.2e} (chi_phi/chi_psi > {chi_ratio_min:.0f})")
        assert oma_max < 5e-3

    print("\nSCS pinning temperature T_1 solving Eq. (53) with Dingle factor R_D:")
    for lbl, Fv, Bv, ms_v, RD_v in [
        ("SmB6 alpha (35 T, m*=0.6, B0=200T)", 11000.0, 35.0, 0.6, math.exp(-200.0 / 35.0)),
        ("YbB12 (40 T, m*=6.6, RD=0.30)", 670.0, 40.0, 6.6, 0.30),
    ]:
        for alpha_v in [0.5, 0.9]:
            rhs_const = scs_const * (1.0 - alpha_v) * (Fv / Bv) ** 1.5 * RD_v
            if rhs_const > 1.0:
                z_pin = optimize.brentq(lambda z: float(rt_func(z)) - 1.0 / rhs_const, 1e-6, 50.0)
                T_pin = z_pin * Bv / (LAM * ms_v)
                print(f"  {lbl:36s}, alpha={alpha_v:.1f}: z_pin={z_pin:.2f} => T_1 = {T_pin:.2f} K")


def main():
    t0 = time.time()
    section_1_theorem_1()
    section_2_theorem_2()
    section_3_theorem_3()
    section_4_theorem_4()
    section_5_theorem_5()
    dt = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {dt:.2f} s.")
    print("=" * 78)
    return 0


if __name__ == "__main__":
    sys.exit(main())
