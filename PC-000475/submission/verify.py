#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-000475 (PC-475):
Origin of quantum oscillations in insulating SmB6 and YbB12.

Reproduces EVERY numerical value, exact analytical identity, integral check,
inequality bound, and published-paper audit reported in SOLUTION.md.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network).
Exits 0 if all mathematical assertions pass.
"""

import math
import sys
import time
import numpy as np
from scipy import constants, integrate, optimize

# Fundamental CODATA constants (SI)
E_CHG = constants.e
HBAR = constants.hbar
KB = constants.k
ME = constants.m_e
NA = constants.N_A
MUB = constants.value("Bohr magneton")
PI = math.pi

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
    # Guard against overflow for large z (for z > 50, R_T''(z) < 1e-18)
    huge = z_safe > 100.0
    z_clip = np.where(huge, 100.0, z_safe)
    sh = np.sinh(z_clip)
    ch = np.cosh(z_clip)
    val = (z_clip * (ch**2 + 1.0) - 2.0 * sh * ch) / sh**3
    val = np.where(huge, 0.0, val)
    return np.where(small, -1.0 / 3.0 + 7.0 * z**2 / 30.0, val)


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

    # 1b. Exact cubic-ellipsoid AM-GM invariants for N_p = 3 cubic X-point spheroids
    etas = np.logspace(-2, 2, 100001)
    g_eta = (2.0 * etas + 1.0 / etas) / 3.0
    h_eta = (2.0 * np.sqrt(etas) + etas ** (-1.5)) / 3.0
    g_min_exact = 2.0 * math.sqrt(2.0) / 3.0
    h_min_exact = (8.0 / 9.0) * (1.5 ** 0.25)
    assert abs(np.min(g_eta) - g_min_exact) < 1e-7
    assert abs(np.min(h_eta) - h_min_exact) < 1e-7
    print(f"Cubic spheroid exact lower bounds (all eta > 0):")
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

    # 1d. Evaluate (kappa_0/T)_min across all published SmB6 and YbB12 regimes (at alpha=1)
    print("\nExact (kappa_0/T)_min [mW K^-2 cm^-1] at alpha = 1:")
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

    # Key ratios vs experiments
    k_fz_half, k_fz_2b, k_fz_2i = results_k["SmB6 FZ alpha (Hartstein 11kT, B0=200T, Np=3)"]
    # Compare vs Boulanger 2018 Z2 (<= 0.02 mW K^-2 cm^-1 at 70 mK, 15 T) & Z1 (<= 0.04) & Xu 2016 (<= 0.005)
    print("\nSmB6 FZ alpha (Hartstein B0=200T, Np=3) excess ratios:")
    print(f"  vs Boulanger Z2 (0.02 at 70mK,15T): {k_fz_half/0.02:.1f}x (g=1/2,back) to {k_fz_2i/0.02:.1f}x (g=2,iso)")
    print(f"  vs Boulanger Z1 (0.04 at 70mK,15T): {k_fz_half/0.04:.1f}x (g=1/2,back) to {k_fz_2i/0.04:.1f}x (g=2,iso)")
    print(f"  vs Hartstein 12T excess (0.40):     {k_fz_half/0.40:.2f}x (g=1/2,back) to {k_fz_2i/0.40:.2f}x (g=2,iso)")
    print(f"  vs Xu 2016 flux bound (0.005):      {k_fz_half/0.005:.1f}x (g=1/2,back) to {k_fz_2i/0.005:.1f}x (g=2,iso)")
    assert k_fz_half / 0.02 > 75.0
    assert k_fz_half / 0.005 > 300.0

    # Check LaBarre flux SmB6 vs Xu 2016
    k_lb_half, k_lb_2b, k_lb_2i = results_k["SmB6 Flux LaBarre (1399T, TD*=1K=>B0=14.69T, Np=1)"]
    print(f"SmB6 Flux LaBarre (1399T, TD*=1K, Np=1) vs Xu 2016 (0.005): {k_lb_half/0.005:.1f}x to {k_lb_2i/0.005:.1f}x")
    assert k_lb_half / 0.005 > 60.0

    # 1e. Close the small-alpha loophole in SmB6
    alpha_max_boul_half = (0.02 / k_fz_half) ** 2
    alpha_max_boul_2i = (0.02 / k_fz_2i) ** 2
    alpha_max_xu_half = (0.005 / k_fz_half) ** 2
    alpha_max_xu_2i = (0.005 / k_fz_2i) ** 2
    print("\nSmall-alpha loophole closure (SmB6 FZ alpha, B0=200T, Np=3):")
    print(f"  To evade Boulanger Z2 (0.02): alpha <= {alpha_max_boul_half:.2e} (g=1/2,back) or {alpha_max_boul_2i:.2e} (g=2,iso)")
    print(f"    => M_osc and gamma suppression alpha^(3/2) <= {alpha_max_boul_half**1.5:.2e} to {alpha_max_boul_2i**1.5:.2e}")
    print(f"  To evade Xu 2016 (0.005):     alpha <= {alpha_max_xu_half:.2e} (g=1/2,back) or {alpha_max_xu_2i:.2e} (g=2,iso)")
    print(f"    => M_osc and gamma suppression alpha^(3/2) <= {alpha_max_xu_half**1.5:.2e} to {alpha_max_xu_2i**1.5:.2e}")
    # Check 3D Anderson localization parameter kF * l_q = 2*pi*(F/B0)
    kFlq_smb6_alpha = 2.0 * PI * (11000.0 / 200.0)
    kFlq_ybb12 = 2.0 * PI * (670.0 / (LAM * 6.6 * 0.3))
    print(f"  Ioffe-Regel parameter kF*l_q = 2*pi*F/B0: SmB6 alpha = {kFlq_smb6_alpha:.1f}, YbB12 (TD=0.3K) = {kFlq_ybb12:.1f} >> 1")
    assert kFlq_smb6_alpha > 300.0

    # 1f. Theorem 1b: Mass-independent thermal Hall angle & (m*, alpha)-independent bound in YbB12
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
                # For nonlinear alpha(B): alpha(10T)/alpha(40T)^(3/2) < 0.005 / tan_th
                nl_bound = 0.005 / tan_th
                print(
                    f"  {label:43s} g_s={gs} N_p={Np}: tan(th_H)[alpha=1]={tan_th:.4f} "
                    f"({ratio_to_bound:5.1f}x bound; nl alpha(B)/alpha(40)^1.5 < {nl_bound:.4f})"
                )
    # Also (m*, alpha)-independent bound: |tan(theta_H)| >= (pi/2) * (B / B_0)
    for td_yb in [0.3, 1.0]:
        B0_yb = LAM * 6.6 * td_yb
        tan_indep = 0.5 * PI * 10.0 / B0_yb
        print(f"  (m*, alpha, g_s, N_p)-independent bound at 10 T (TD={td_yb:.1f}K, B0={B0_yb:.1f}T): |tan th_H| >= {tan_indep:.3f}")
        assert tan_indep > 0.15


def section_2_theorem_2():
    print("\n" + "=" * 78)
    print("THEOREM 2: MANY-BODY SPECTRAL GAP NO-GO & SAMANTA ET AL. (OCT 2026) AUDIT")
    print("=" * 78)

    # 2a. Exact 2-band hybridization-gap model for YbB12 (3D Landau bands)
    # H(k) = [[eps_c(k), V], [V, eps_f(k)]], with indirect gap Delta_I = 2 * Delta_half.
    # Take symmetric parabolic crossing (equivalent to Knolle-Cooper 2015 / Panda 2022 / Pushkar-Kumar 2025):
    # E_+(l, kz) = +sqrt( ( (l+1/2) hwc + hbar^2 kz^2/(2m) - EF )^2 + Delta_half^2 )
    # E_-(l, kz) = -E_+(l, kz), chemical potential at midgap E = 0.
    # Exact heat capacity per unit volume at fixed mu=0 (spinful g_s=2):
    # C/T = 2 * g_s * (eB / (2*pi*hbar)) * sum_l int_{-inf}^{inf} (dkz / (2*pi)) * kB^2 * (E_+(l,kz)/(kB T))^2 / (4 cosh^2(E_+(l,kz)/(2 kB T)))
    # Factor of 2 in front accounts for both + and - bands (identical contribution by p-h symmetry).
    # Note: for each l, let xi_l = (l+1/2) hwc - EF, u = hbar^2 kz^2 / (2 m) >= 0, dkz = sqrt(m / (2 hbar^2 u)) du.
    # Let us compute the exact oscillatory amplitude Delta C_osc / T per mole of YbB12 at B = 40 T, F = 670 T, m* = 6.6 me!
    F_yb = 670.0
    ms_r = 6.6
    ms = ms_r * ME
    EF_J = HBAR * E_CHG * F_yb / ms  # ~ 11.75 meV
    kB_meV = KB / E_CHG * 1e3

    def c_over_t_2band_3d(B_val, T_val, Delta_half_meV):
        """Exact C/T [mJ mol^-1 K^-2] for spinful (g_s=2) 3D 2-band hybridization-gap insulator."""
        hwc = HBAR * E_CHG * B_val / ms
        kT = KB * T_val
        dh = Delta_half_meV * 1e-3 * E_CHG
        # C/T = (kB / T) * 2 (bands) * 2 (spin) * (eB/(2*pi*hbar)) * (1/pi) * int_0^inf dkz K(E/(kBT))
        # Substitute u = hbar^2 kz^2 / (2*ms) = kT * s^2 => kz = sqrt(2*ms*kT)/hbar * s, dkz = sqrt(2*ms*kT)/hbar * ds!
        pref = (
            (KB / T_val)
            * 4.0
            * (E_CHG * B_val / (2.0 * PI * HBAR))
            * (1.0 / PI)
            * (math.sqrt(2.0 * ms * kT) / HBAR)
            * V_MOL_YBB12
            * 1e3
        )
        E_cut = max(40.0 * kT, dh + 25.0 * kT)
        u_span = math.sqrt(max(E_cut**2 - dh**2, 0.0))
        l_min = max(0, int(math.floor((EF_J - u_span) / hwc - 0.5)) - 2)
        l_max = int(math.ceil((EF_J + u_span) / hwc - 0.5)) + 2
        total = 0.0
        for l in range(l_min, l_max + 1):
            xi_tilde = ((l + 0.5) * hwc - EF_J) / kT
            dh_tilde = dh / kT
            u_span_tilde = u_span / kT
            if xi_tilde > u_span_tilde:
                continue
            s_max = math.sqrt(max(u_span_tilde - xi_tilde, 0.0) + 1e-30)

            def integrand(s):
                eps = xi_tilde + s * s
                x = math.hypot(eps, dh_tilde)
                if x > 700.0:
                    return 0.0
                return (x * x) / (4.0 * math.cosh(0.5 * x) ** 2)

            pts = [math.sqrt(-xi_tilde)] if xi_tilde < 0.0 else []
            val, _ = integrate.quad(integrand, 0.0, s_max, points=pts, epsabs=1e-13, epsrel=1e-10, limit=150)
            total += val
        return pref * total

    # Evaluate over 1 period around B = 40 T (n = 16.5 => B_cross = 670/16.5 = 40.606 T, half-period to 39.41 T)
    B_period = np.linspace(38.9, 41.4, 26)
    for Delta_I_meV in [2.0, 1.0]:
        dh_meV = 0.5 * Delta_I_meV
        print(f"\nExact 3D 2-band hybridization-gap model (Delta_I = {Delta_I_meV:.1f} meV, half-gap = {dh_meV:.1f} meV = {dh_meV/kB_meV:.2f} K):")
        amps = {}
        for T_val in [0.8, 1.2, 1.5, 2.0, 3.0]:
            vals = np.array([c_over_t_2band_3d(bv, T_val, dh_meV) for bv in B_period])
            # Subtract linear smooth background in B
            p1 = np.polyfit(B_period, vals, 1)
            osc = vals - np.polyval(p1, B_period)
            p2p = float(np.max(osc) - np.min(osc))
            mean_c = float(np.mean(vals))
            amps[T_val] = p2p
            print(f"  T = {T_val:3.1f} K: total C_el/T = {mean_c:.4e}, osc p2p Delta C/T = {p2p:.4e} mJ mol^-1 K^-2")
        growth_15 = amps[1.5] / max(amps[0.8], 1e-30)
        print(f"  Ratio osc(1.5 K) / osc(0.8 K) = {growth_15:.1f}x (GROWS sharply with T; Chen 2025 decays monotonically from 0.8 K!)")
        if Delta_I_meV == 2.0:
            ratio_to_chen = 0.5 / amps[0.8]
            print(f"  Shortfall vs Chen 2025 (0.5 mJ mol^-1 K^-2 at 0.8 K): {ratio_to_chen:.0f}x too small!")
            assert ratio_to_chen > 10000.0
            assert growth_15 > 300.0

    # 2b. Exact audit of Samanta, Randeria & Banerjee (Oct 2026, arXiv:2610.20734, Appendix E Eqs. E5 & E9)
    print("\nAudit of Samanta, Randeria & Banerjee (arXiv:2610.20734, Appendix E Eqs. E5 & E9):")
    Delta = 1.0
    tr = 0.5
    alpha_s = 4.0  # 2*pi*k / (Z * hbar * wc_tilde)

    def g_tot(w):
        return np.exp(-alpha_s * (np.sqrt((Delta / 2.0) ** 2 + w**2) - tr * w)) + np.exp(
            -alpha_s * (np.sqrt((Delta / 2.0) ** 2 + w**2) + tr * w)
        )

    # Verify g_tot(w) is strictly even => all odd derivatives at w=0 vanish identically
    for w_test in [0.05, 0.2, 0.7]:
        assert abs(g_tot(w_test) - g_tot(-w_test)) < 1e-15
    # Verify numerical 1st and 3rd derivatives at w=0 vanish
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

    # 3a. Verify exact constants x*, z_pi, and Fourier transform identity of Chen Eq. (1) kernel
    # Max of K(x) = x^2 / (4 cosh^2(x/2)) solves x * tanh(x/2) = 2
    x_star = optimize.brentq(lambda x: x * math.tanh(0.5 * x) - 2.0, 1.0, 4.0)
    z_pi = optimize.brentq(rt_pp, 1.0, 2.5)
    print(f"Kernel maximum x* = {x_star:.8f} (2*x* = {2*x_star:.6f} => 4.80 kB T)")
    print(f"LK heat-capacity pi-phase-shift zero z_pi = {z_pi:.8f}")
    assert abs(x_star - 2.39935728) < 1e-7
    assert abs(z_pi - 1.60611530) < 1e-7

    # Verify exact identity: int_{-inf}^{inf} K(x) cos(a*x) dx = -pi^2 * R_T''(pi*a)
    for a_val in [0.2, 0.5, 1.0, 1.8]:
        num_int, _ = integrate.quad(
            lambda x: (x**2 / (4.0 * math.cosh(0.5 * x) ** 2)) * math.cos(a_val * x),
            -40.0, 40.0, epsabs=1e-13, epsrel=1e-12, limit=200
        )
        ana_val = -PI**2 * float(rt_pp(PI * a_val))
        assert abs(num_int - ana_val) < 1e-11, f"Fourier mismatch at a={a_val}"
    print("Exact kernel Fourier identity int K(x) cos(a x) dx = -pi^2 R_T''(pi a) verified to < 1e-11.")

    # 3b. Verify exact Poisson Fourier series against direct smooth quadrature of Chen Eq. (1)
    # Using integration by parts on D_3D(E) = sum_n (E-E_n)^(-1/2) Theta(E-E_n):
    # int D_osc(E) K(x) dx = int [-N_osc(E)] K'(x) (dx / kT) -> Wait:
    # Let G(E) = sum_{n: E_n < E} 2*sqrt(E - E_n) - (4/(3*hwc))*E^(3/2) so dG/dE = D_osc(E)!
    # Then int D_osc(E) K((E-EF)/kT) dE = -(1/kT) int G(E) K'((E-EF)/kT) dE  (completely continuous integrand!)
    F_yb = 670.0
    ms_r = 6.6
    ms = ms_r * ME
    EF_meV = (HBAR * E_CHG * F_yb / ms) / E_CHG * 1e3
    kB_meV = KB / E_CHG * 1e3
    hwc_per_T = (HBAR * E_CHG / ms) / E_CHG * 1e3

    def c_osc_direct_ibp(B_val, T_val):
        hwc = hwc_per_T * B_val
        kT = kB_meV * T_val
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

        # Breakpoints at LL positions inside integration window for machine precision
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

    # 3c. Internal self-contradiction in Chen et al. PRL 2025 Fig. 3b
    hwc_414 = (HBAR * E_CHG * 41.4 / (6.6 * ME)) / E_CHG * 1e3
    hwc_390 = (HBAR * E_CHG * 39.0 / (5.6 * ME)) / E_CHG * 1e3
    kern_width_24 = 2.0 * x_star * kB_meV * 2.4
    T_pi_16 = z_pi * 41.4 / (LAM * 6.6)
    T_pi_17 = z_pi * 39.0 / (LAM * 5.6)
    print(f"\nInternal energy-scale audit of Chen et al. (PRL 2025):")
    print(f"  n=16 (41.4 T, 6.6 m_e): hbar*wc = {hwc_414:.3f} meV, T_pi = {T_pi_16:.3f} K")
    print(f"  n=17 (39.0 T, 5.6 m_e): hbar*wc = {hwc_390:.3f} meV, T_pi = {T_pi_17:.3f} K")
    print(f"  At T = 2.4 K: kernel double-peak separation 4.80*kB*T = {kern_width_24:.3f} meV > hbar*wc (BOTH levels!)")
    assert kern_width_24 > hwc_414 and kern_width_24 > hwc_390
    assert T_pi_16 < 0.8 and T_pi_17 < 0.8

    # 3d. Exact double-peak merging threshold z_merge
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

    # 3e. Exact closed-form analytic bound on |Delta B_peak(1.3 -> 2.4 K)| for ALL periodic combs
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
            assert dB_max < 0.28  # Chen et al. Fig. 3b reports -0.60 to -0.81 T over 1.3->2.4 K!

    # 3f. Exact peak trajectories under BOTH fixed-mu and fixed-n ensembles (2D & 3D, e & h)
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

    # Maxwell phase drift implied by Chen et al. Fig. 3b:
    # dB/dT = -0.74 T/K (n=16, 41.4 T) and -0.59 T/K (n=17, 39.0 T) over 0.8-2.4 K (Delta T = 1.6 K)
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

    # 4a. Exact verification of 3D LK Omega_osc prefactor against direct 3D Landau summation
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

    # 4b. Universal 3D Ellipsoid Ratio Bound: (Delta C/T)_semi / gamma <= sqrt(B/F) * U_3D(z_1)
    # Proof: For ANY 3D ellipsoid (semi-axes k_a, k_b, k_c; arbitrary orientation, aspect ratio eta, N_p, g_s, alpha):
    #   gamma_ell = (g_s * N_p * kB^2 / 6) * (m_c / hbar^2) * k_a * k_b * k_c / (sqrt(k_a*k_b) * ...)
    #   Actually exact invariant: for ellipsoid E = hbar^2/2 * (k_x^2/m_x + k_y^2/m_y + k_z^2/m_z) with B || z:
    #     m_c = sqrt(m_x m_y), A_F = pi * (2 EF / hbar^2) * sqrt(m_x m_y), F_true = (EF / (e hbar)) * m_c
    #     |A''| = 2*pi * sqrt(m_x m_y) / m_z = 2*pi * m_c / m_z
    #     N_1(EF) = (g_s / (2*pi^2)) * (sqrt(2 EF) / hbar^3) * sqrt(m_x m_y m_z) = (g_s / (2*pi^2)) * (sqrt(2 EF) / hbar^3) * m_c * sqrt(m_z)
    #     gamma_1 = (pi^2 / 3) * kB^2 * N_1(EF) = (g_s * kB^2 / 6) * (sqrt(2 EF) / hbar^3) * m_c * sqrt(m_z)
    #   Meanwhile, 3D LK oscillatory C/T = -d^2 Omega_osc / dT^2:
    #     (C_osc / T) = (g_s / 2) * 2 * kB * (e b / (2*pi*hbar))^(3/2) * (1 / sqrt(|A''|)) * (2*pi^2*kB*m_c/(e*hbar*b)) * sum_p p^(-1/2) (-RT''(p*z)) RD^p cos(...)
    #   Compute the exact ratio of prefactor to gamma_1:
    #     pref_C_over_T = g_s * kB^2 * (e b / (2*pi*hbar))^(1/2) * (pi * m_c / hbar^2) * sqrt(m_z / (2*pi*m_c))
    #                   = g_s * kB^2 * (1 / (2*hbar^3)) * sqrt(e * hbar * b * m_c * m_z)
    #     Divide by gamma_1 = (g_s * kB^2 / 6) * (sqrt(2 EF) / hbar^3) * m_c * sqrt(m_z):
    #     Ratio = 3 * sqrt(e * hbar * b / (2 * EF * m_c)) = (3 / sqrt(2)) * sqrt(b / F_true) = (3 / sqrt(2)) * sqrt(B / F_obs) !!
    #   WAIT: CHECK THAT FACTOR 3/sqrt(2) NUMERICALLY RIGHT NOW!
    #   In C_osc / T = sum_p [ prefactor * p^(-1/2) * (-RT''(p*z)) * cos(...) ]:
    #   Let us verify numerically for an arbitrary triaxial ellipsoid (m_x, m_y, m_z) and arbitrary alpha!
    phi = np.linspace(0, 2 * PI, 10000)

    def U_3D_semi(z1):
        """Universal 3D ellipsoid semi-amplitude factor U_3D(z1) so (Delta C/T)_semi / gamma = sqrt(B/F) * U_3D(z1)."""
        ps = np.arange(1, 50)
        sig = np.sum(((-1.0) ** ps[:, None] / np.sqrt(ps[:, None])) * (-rt_pp(ps[:, None] * z1)) * np.cos(ps[:, None] * phi[None, :] - PI / 4.0), axis=0)
        return (3.0 / math.sqrt(2.0)) * 0.5 * (float(np.max(sig)) - float(np.min(sig)))

    # Direct numerical check of ellipsoid invariance across arbitrary (m_x, m_y, m_z, alpha, g_s, N_p)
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
        mz_true = alpha_v * mz_r * ME  # any mz_true works; test scaling
        F_true = alpha_v * F_yb
        b_v = alpha_v * B_yb
        EF_v = HBAR * E_CHG * F_true / mc_true
        App_v = 2.0 * PI * mc_true / mz_true
        gamma_tot = Np_v * (gs_v * KB**2 / 6.0) * (math.sqrt(2.0 * EF_v) / HBAR**3) * mc_true * math.sqrt(mz_true)
        # C_osc/T = -d^2 Omega_osc / dT^2 where Omega_osc uses b_v, mc_true, App_v
        # Note: d(p*z)/dT = p * (2*pi^2*kB*mc_true/(e*hbar*b_v)) = p * (z1_yb / T_yb) (independent of alpha!)
        pref_Om = Np_v * (gs_v / 2.0) * (E_CHG / (2.0 * PI * HBAR)) ** 1.5 * (E_CHG * HBAR / mc_true) * (b_v**2.5) / (PI**2 * math.sqrt(App_v))
        ps = np.arange(1, 50)
        sig_C_T = pref_Om * ((z1_yb / T_yb) ** 2) * np.sum(((-1.0) ** ps[:, None] / np.sqrt(ps[:, None])) * (-rt_pp(ps[:, None] * z1_yb)) * np.cos(ps[:, None] * phi[None, :] - PI / 4.0), axis=0)
        semi_ratio = 0.5 * (float(np.max(sig_C_T)) - float(np.min(sig_C_T))) / gamma_tot
        expected = math.sqrt(B_yb / F_yb) * U_3D_semi(z1_yb)
        assert abs(semi_ratio - expected) / expected < 1e-12

    u3d_yb = U_3D_semi(z1_yb)
    ceil_semi_yb = math.sqrt(B_yb / F_yb) * u3d_yb
    ceil_p2p_yb = 2.0 * ceil_semi_yb
    print(f"Universal 3D ellipsoid bound verified invariant to <1e-12 across (mx, my, mz, alpha, g_s, N_p)!")
    print(f"  At YbB12 (40 T, 0.8 K, m*=6.6 m_e, z1={z1_yb:.4f}): U_3D = {u3d_yb:.4f}")
    print(f"  Max (Delta C/T)_semi / gamma = {100*ceil_semi_yb:.2f}%, max p2p / gamma = {100*ceil_p2p_yb:.2f}%")
    print(f"  With gamma = 3.8 mJ/(mol K^2): max 3D ellipsoid p2p = {3.8*ceil_p2p_yb:.3f} mJ/(mol K^2) (semi {3.8*ceil_semi_yb:.3f})")

    # 4c. Matched-(B,T) Maxwell propagation: Xiang 2018 torque (45 T, 0.35 K, phi=11.3 deg) -> Chen 2025 heat capacity (40 T, 0.8 K)
    # Xiang 2018 Fig. 1D: M_perp = 1.4e-9 A m^2 at B1=45 T, T1=0.35 K, phi=11.3 deg (sample N2).
    # Sample N2 dimensions (Xiang 2022 PRX Sec. II): 2.3 x 1.0 x 0.2 mm^3 => V_N2 = 0.46 mm^3 = 4.6e-10 m^3.
    # Also test sensitivity down to V = 0.20 mm^3 (sample N1 = 1.0 x 1.0 x 0.2 mm^3, Sato 2019 Methods).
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
        M_par_mol_1 = M_par_Am2 / n_mol  # J / (T mol)
        for dim_lab, p_exp_M, p_exp_C, b_pow_M, b_pow_C, ph0 in [
            ("3D", 1.5, 0.5, 0.5, 1.5, -PI / 4.0),
            ("2D", 1.0, 0.0, 0.0, 1.0, 0.0),
        ]:
            # Wait: check B-scaling of M_osc and C_osc/T at fixed T_D!
            # In 3D: Omega_osc ~ B^(5/2) => M_osc = -dOmega/dB ~ B^(1/2) * F * sum p^(-3/2) RT(p*z) RD^p sin(...)
            #        C_osc/T = -d^2 Omega / dT^2 ~ B^(1/2) * sum p^(-1/2) (-RT''(p*z)) RD^p cos(...) [since B^(5/2) * (1/B)^2 = B^(1/2)!]
            # Wait: CHECK EXACT RATIO OF C_osc/T(B2, T2) TO M_osc(B1, T1)!!
            # Omega_osc(B,T) = A_0 * B^beta_Om * sum_p ((-1)^p / p^alpha_Om) * RT(p*z) * RD(B)^p * cos(2*pi*p*F/B + ph0)
            #   where 3D: beta_Om = 5/2, alpha_Om = 5/2; 2D: beta_Om = 2, alpha_Om = 2.
            # Then:
            #   M_osc(B,T) = -dOmega/dB = A_0 * B^(beta_Om - 2) * (2*pi*F) * sum_p ((-1)^p / p^(alpha_Om - 1)) * RT(p*z) * RD(B)^p * sin(...)
            #   C_osc/T(B,T) = -d^2Omega/dT^2 = A_0 * B^(beta_Om - 2) * (LAM*ms_r)^2 * sum_p ((-1)^p / p^(alpha_Om - 2)) * (-RT''(p*z)) * RD(B)^p * cos(...)
            # Notice B^(beta_Om - 2) = B^(1/2) in 3D and B^0 in 2D FOR BOTH M_osc AND C_osc/T!!
            # Let us verify ratio: (C_osc/T)(B2,T2) / M_osc(B1,T1) = ((B2/B1)^(beta_Om-2)) * ((LAM*ms_r)^2 / (2*pi*F)) * [S_C(B2,T2) / S_M(B1,T1)] !
            beta_Om = 2.5 if dim_lab == "3D" else 2.0
            for TD_v in [0.0, 0.3]:
                ps = np.arange(1, 50)
                RD1 = np.exp(-ps * LAM * ms_r * TD_v / B1)
                RD2 = np.exp(-ps * LAM * ms_r * TD_v / B2)
                sM = np.sum(((-1.0) ** ps[:, None] / (ps[:, None] ** p_exp_M)) * rt_func(ps[:, None] * z1_1) * RD1[:, None] * np.sin(ps[:, None] * phi[None, :] + ph0), axis=0)
                sC = np.sum(((-1.0) ** ps[:, None] / (ps[:, None] ** p_exp_C)) * (-rt_pp(ps[:, None] * z1_2)) * RD2[:, None] * np.cos(ps[:, None] * phi[None, :] + ph0), axis=0)
                # Note: Xiang's 1.4e-9 A m^2 is amplitude (semi-amp; check both semi-amp -> p2p = 2*semi)
                amp_M_dimless = 0.5 * (float(np.max(sM)) - float(np.min(sM)))
                p2p_C_dimless = float(np.max(sC)) - float(np.min(sC))
                pref_ratio = ((B2 / B1) ** (beta_Om - 2.0)) * ((LAM * ms_r) ** 2 / (2.0 * PI * F_yb))
                dC_T_p2p_mJ = M_par_mol_1 * pref_ratio * (p2p_C_dimless / amp_M_dimless) * 1e3
                if V_mm3 == 0.46 or TD_v == 0.0:
                    print(f"  {v_lab:40s} | {dim_lab} TD={TD_v:.1f}K: pred p2p Delta C/T = {dC_T_p2p_mJ:.3f} mJ mol^-1 K^-2 (semi {0.5*dC_T_p2p_mJ:.3f})")
                if V_mm3 == 0.46 and dim_lab == "3D" and TD_v == 0.0:
                    assert 0.35 < dC_T_p2p_mJ < 0.50

    # Also compute absolute 3D LK prediction for 1 spherical pocket in YbB12 at (40 T, 0.8 K, T_D=0)
    ps = np.arange(1, 50)
    sig_sph = np.sum(((-1.0) ** ps[:, None] / np.sqrt(ps[:, None])) * (-rt_pp(ps[:, None] * z1_2)) * np.cos(ps[:, None] * phi[None, :] - PI / 4.0), axis=0)
    p2p_sph_dimless = float(np.max(sig_sph)) - float(np.min(sig_sph))
    for gs_v in [2, 1]:
        # Prefactor of C_osc/T per mole for 1 spherical pocket (|A''| = 2*pi):
        # Omega_osc pref = (gs/2) * (e/(2*pi*hbar))^(3/2) * (e*hbar/m*) * B^(5/2) / (pi^2 * sqrt(2*pi))
        # C_osc/T pref = Omega_osc pref * (LAM * ms_r / B)^2 * V_mol
        pref_Om_1 = (gs_v / 2.0) * (E_CHG / (2.0 * PI * HBAR)) ** 1.5 * (E_CHG * HBAR / (ms_r * ME)) * (B2**2.5) / (PI**2 * math.sqrt(2.0 * PI))
        dCT_1sph_p2p = pref_Om_1 * ((LAM * ms_r / B2) ** 2) * p2p_sph_dimless * V_MOL_YBB12 * 1e3
        gamma_1sph = (gs_v * KB**2 / 6.0) * (math.sqrt(2.0 * (HBAR * E_CHG * F_yb / (ms_r * ME))) / HBAR**3) * ((ms_r * ME) ** 1.5) * V_MOL_YBB12 * 1e3
        print(f"  YbB12 single 3D sphere (g_s={gs_v}, TD=0, 40T, 0.8K): gamma_1 = {gamma_1sph:.2f}, max p2p Delta C/T = {dCT_1sph_p2p:.3f} mJ mol^-1 K^-2")

    # 4d. 2D surface-state upper bound on YbB12 heat-capacity QOs & puddle diameters 2 R_c
    t_yb = 0.2e-3  # 0.2 mm crystal thickness (Xiang 2022 N2)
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

    # 4e. Hartstein 2018 FZ SmB6 Maxwell-implied Delta C/T
    dMdT_h = 7.3e-10 * MUB * NA  # Fig 2d: F=14.7 kT, B~30 T
    d2MdT2_h = (7.3e-10 / 2.0) * MUB * NA
    dCT_h_alpha = (30.0**2 / (2.0 * PI * 14700.0)) * d2MdT2_h * 1e3
    M_rho_h = 2.2e-5 * MUB * NA  # Fig 1e: F=31 T, B=18 T, sin(theta_M)=0.5
    c_rho_h = LAM * 0.12 / 18.0
    dCT_h_rho = (18.0**2 / (2.0 * PI * 31.0)) * M_rho_h * (c_rho_h**2 / 3.0) * 1e3
    print(f"\nHartstein 2018 FZ SmB6 Maxwell-implied Delta C/T:")
    print(f"  alpha (Fig. 2d, 14.7 kT, 30 T): ~ {dCT_h_alpha:.2e} mJ mol^-1 K^-2")
    print(f"  rho'  (Fig. 1e, 31 T, 18 T):    ~ {dCT_h_rho:.2e} mJ mol^-1 K^-2")

    # 4f. LaBarre et al. (2022, arXiv:2204.05392) Flux SmB6 Specific Heat QO Audit
    print("\nLaBarre et al. (2022, arXiv:2204.05392) Flux SmB6 Audit:")
    for lbl, B_v, T_v, ms_v, TD_star in [
        ("Fig. 4 (11.9T, 0.518K, m*=6.6, TD*=2K)", 11.9, 0.518, 6.6, 2.0),
        ("Fig. 4 (11.9T, 0.518K, m*=6.6, TD_band=2K=>TD*=13.2K)", 11.9, 0.518, 6.6, 13.2),
        ("Fig. 5b (16T, 0.58K, m*=4.7, TD*=1K)", 16.0, 0.58, 4.7, 1.0),
        ("Fig. 5b (16T, 0.58K, m*=4.7, clean TD*=0K)", 16.0, 0.58, 4.7, 0.0),
    ]:
        z = LAM * ms_v * T_v / B_v
        fD = math.exp(-LAM * TD_star / B_v)
        C_p1 = 2.0 * KB * (E_CHG * B_v / (2.0 * PI * HBAR)) ** 1.5 / math.sqrt(2.0 * PI) * abs(z * float(rt_pp(z))) * fD * V_MOL_SMB6 * 1e3
        sig_lb = np.sum(
            2.0 * KB * (E_CHG * B_v / (2.0 * PI * HBAR)) ** 1.5 / math.sqrt(2.0 * PI)
            * (ps[:, None] ** (-0.5)) * (-z * rt_pp(ps[:, None] * z)) * (fD ** ps[:, None]) * np.cos(ps[:, None] * phi[None, :]),
            axis=0,
        ) * V_MOL_SMB6 * 1e3
        C_semi = 0.5 * (float(np.max(sig_lb)) - float(np.min(sig_lb)))
        print(f"  {lbl:55s}: z={z:.3f}, C_semi={C_semi:.4e} mJ/(mol K)")
        if "TD*=1K" in lbl:
            assert 0.20 / C_semi > 15.0
    # Maxwell-required magnetization for LaBarre Fig. 5b (C_semi = 0.20 mJ/(mol K) at 16 T, 0.58 K, m*=4.7)
    z_lb = LAM * 4.7 * 0.58 / 16.0
    for F_lb in [341.0, 1399.0]:
        M0_mol = (2.0 * PI * F_lb / 16.0**2) * (0.58 / z_lb**2) * (0.20e-3 / abs(float(rt_pp(z_lb))))
        M0_muB = M0_mol / (NA * MUB)
        MT_muB = M0_muB * float(rt_func(z_lb))
        print(f"  Maxwell M_osc for C_semi=0.20 mJ/molK (F={F_lb:.0f}T): M0(T->0)={M0_muB:.2e} muB/Sm (at 0.58K: {MT_muB:.2e} muB/Sm)")

    # 4g. Kurihara et al. (May 2026, arXiv:2605.04350) Ultrasound MAQO Audit (Eq. A2 vs Eq. A7)
    print("\nKurihara et al. (May 2026, arXiv:2605.04350) Appendix A Audit:")
    C11 = 36.0e10
    B_k, T_k = 39.0, 0.5
    C_semi_k = 2.5e-5 * C11  # Fig. 4 inset shaded resolution band is +-2.5e-5 (p2p = 5e-5)
    # Reproduce Kurihara's exact Eq. (A2) with their parameters m*=15 me, TD=0.01 K, g=2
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
    # Exact 3D ratio from SCS (arXiv:1708.06354, Eqs. 37-39, 53, Table I):
    # chi_osc / chi_psi = 3*sqrt(2) => 2*pi^2 * chi_osc / chi_psi = 6*pi^2*sqrt(2)
    scs_const = 6.0 * PI**2 * math.sqrt(2.0)
    print(f"Exact 3D SCS constant 2*pi^2*(chi_osc/chi_psi) = 6*pi^2*sqrt(2) = {scs_const:.6f}")
    assert abs(scs_const - 83.746370) < 1e-4

    # No pinning at (B, T) requires: 1 - alpha < [6*pi^2*sqrt(2) * (F_obs/B)^(3/2) * R_T(z1) * R_D]^(-1)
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

    # Also compute exact pinning temperature T_1 solving Eq. (53) with Dingle factor for SmB6 alpha at alpha=0.5, 0.9
    print("\nSCS pinning temperature T_1 solving Eq. (53) with Dingle factor R_D:")
    for lbl, Fv, Bv, ms_v, RD_v in [
        ("SmB6 alpha (35 T, m*=0.6, B0=200T)", 11000.0, 35.0, 0.6, math.exp(-200.0 / 35.0)),
        ("YbB12 (40 T, m*=6.6, RD=0.30)", 670.0, 40.0, 6.6, 0.30),
    ]:
        for alpha_v in [0.5, 0.9]:
            rhs_const = scs_const * (1.0 - alpha_v) * (Fv / Bv) ** 1.5 * RD_v
            # Solve R_T(z1) = 1 / rhs_const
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
