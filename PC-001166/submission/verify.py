#!/usr/bin/env python3
"""
Verification script for PC-001166:
Origin of the two torque-speed curves of the E. coli flagellar motor.

Reproduces every numerical bound, conservation check, coupled stochastic
rotor-hook-load compliance test, catch-bond stator-remodeling decomposition,
C34 vs C26 structural gear-ratio audit, exact diffusive Fokker-Planck gating
solution (with finite-volume PDE cross-check), Pareto-monotonicity frontier,
and asymmetric D2O solvent-isotope discriminator reported in SOLUTION.md.

Dependencies: Python 3 standard library, numpy, scipy only.
"""

import math
import time
import numpy as np
from scipy import optimize, sparse
from scipy.sparse.linalg import spsolve


def section(title):
    print("\n" + "=" * 76)
    print(title)
    print("=" * 76)


def main():
    t0 = time.perf_counter()

    # ==========================================================================
    # PUBLISHED EXPERIMENTAL ANCHORS (strictly from retrieved sources)
    # ==========================================================================
    # Yuan, Fahrner, Turner, Berg (2010) PNAS 107(29):12846-12849 (PMC2919929)
    f_K_ref = 170.0         # Hz, CCW knee speed at room temperature
    f_0_CCW_ref = 300.0     # Hz, CCW zero-torque reference speed
    f_0_CCW_RP = 285.0      # Hz, RP437 CCW zero-torque speed
    f_0_CW_RP = 265.0       # Hz, RP437 CW zero-torque speed
    r0_exp = f_0_CW_RP / f_0_CCW_RP     # 0.929825
    u_K = f_K_ref / f_0_CCW_ref         # 0.566667
    f_drag_ratio_max = 1.10             # Yuan et al. (2010) Fig. 2A CW/CCW drag bound
    a_bead = 178.0          # nm (0.356 um diameter latex bead)
    a_gold = 30.0           # nm (60 nm diameter gold nanosphere)

    # Block, Blair, Berg (1989) Nature 338:514-518; Xing et al. (2006) PNAS; Nord et al. (2022)
    k_phi_CCW = 400.0       # pN*nm/rad, hook torsional stiffness

    # Zhang, Zhang, Zhang, Yuan (2023) PRL 130:138401 & Nord et al. (2022) Nat Commun 13:2925
    L_h = 55.0              # nm, hook length
    r_h = 10.0              # nm, hook outer radius
    EI_CCW_SI = 1.67e-25    # N*m^2 (+/- 0.39e-25)
    EI_CW_SI = 3.75e-25     # N*m^2 (+/- 0.75e-25)
    EI_CCW = EI_CCW_SI * 1e30  # pN*nm^2
    EI_CW = EI_CW_SI * 1e30    # pN*nm^2
    kappa_CCW = EI_CCW / L_h   # pN*nm/rad
    kappa_CW = EI_CW / L_h     # pN*nm/rad
    stiff_ratio = EI_CW / EI_CCW

    # Single-stator torque & thermal energy
    tau_1 = 150.0           # pN*nm per stator (~146-160 pN*nm)
    N_max = 11.0            # max stator count in E. coli
    kBT = 4.11              # pN*nm at 298 K
    eta_water = 1.0e-9      # pN*s/nm^2 (1.0 mPa*s)

    # Hosu, Vrabioiu, Samuel (2025) PNAS 122(49):e2515291122
    stator_speed_ratio = 6.2
    stator_speed_sd = 3.4

    # Johnson et al. (2024) Nat Microbiol (C34 C-ring diameter contraction)
    D_CCW_A = 466.0         # Angstrom
    D_CW_A = 446.0          # Angstrom

    # Yuan & Berg (2010) Biophys J 98(10):2121-2126 (D2O solvent isotope effect)
    iso_ratio_obs = 1.53    # +/- 0.14
    eta_D2O_ratio = 1.23    # D2O / H2O dynamic viscosity ratio at 23 C

    # ==========================================================================
    # SECTION 1: 3D KIRCHHOFF-STOKES CONSERVATION & PASSIVE-HOOK NO-GO BOUNDS
    # ==========================================================================
    section("1. 3D KIRCHHOFF-STOKES CONSERVATION & PASSIVE-HOOK NO-GO BOUNDS")

    # 1A. Hook own fluid drag bound at 300 Hz
    omega_300 = 2.0 * np.pi * 300.0
    xi_hook_spin = 4.0 * np.pi * eta_water * (r_h ** 2) * L_h
    xi_hook_rev = (4.0 * np.pi * eta_water * (L_h ** 3)) / (3.0 * np.log(L_h / r_h))
    tau_hook_spin_300 = xi_hook_spin * omega_300
    tau_hook_rev_300 = xi_hook_rev * omega_300
    frac_hook_spin = tau_hook_spin_300 / 1500.0
    frac_hook_rev = tau_hook_rev_300 / 1500.0
    print(f"Hook angular bending stiffness (Zhang et al. 2023, L_h={L_h:.0f} nm):")
    print(f"  kappa_h,CCW = {kappa_CCW:.1f} pN*nm/rad, kappa_h,CW = {kappa_CW:.1f} pN*nm/rad "
          f"(CW/CCW = {stiff_ratio:.3f})")
    print(f"Hook own fluid drag torque at 300 Hz (vs 1500 pN*nm motor):")
    print(f"  spin = {tau_hook_spin_300:.4f} pN*nm ({100*frac_hook_spin:.4f}%), "
          f"rev = {tau_hook_rev_300:.4f} pN*nm ({100*frac_hook_rev:.4f}%)")
    assert frac_hook_spin < 1e-4 and frac_hook_rev < 1e-3

    # 1B. Theorem 1A: Power-Amplification Impossibility (Linear intrinsic -> Concave CCW)
    P_max_lin = 0.25
    print("\nTheorem 1A (Power-Amplification Impossibility, P_max^lin = 0.2500):")
    for tau_K in [0.85, 0.90, 0.92, 0.95]:
        P_CCW_K = tau_K * u_K
        tau_CW_eq = 1.0 - u_K
        tau_CW_RP = 1.0 - u_K / r0_exp
        # Same-bead switching speed ratio at CCW knee load c = tau_K / u_K:
        u_CW_eq = 1.0 / (tau_K / u_K + 1.0)
        u_CW_RP = 1.0 / (tau_K / u_K + 1.0 / r0_exp)
        print(f"  tau_K/tau_0={tau_K:.2f}: P_CCW(u_K)={P_CCW_K:.4f} ({P_CCW_K/P_max_lin:.3f}x P_max^lin) | "
              f"tau_CCW/tau_CW={tau_K/tau_CW_eq:.3f} (eq f0), {tau_K/tau_CW_RP:.3f} (RP437) | "
              f"w_CCW/w_CW={u_K/u_CW_eq:.3f} (eq f0), {u_K/u_CW_RP:.3f} (RP437)")
        assert P_CCW_K > 1.90 * P_max_lin
    assert 0.90 * u_K > 2.0 * P_max_lin

    # 1C. Theorem 1B: Branch II Cardan Universal-Joint Speed-Halving & Filament Control
    xi_0 = 8.0 * np.pi * eta_water * (a_bead ** 3)
    xi_t = 6.0 * np.pi * eta_water * a_bead
    print(f"\nTheorem 1B (Cardan Branch II speed-halving, 0.356 um bead: xi_0={xi_0:.5f} pN*nm*s/rad):")
    for d, ell, psi_deg in [(0.0, 200.0, 45.0), (0.0, 300.0, 45.0), (0.0, 300.0, 90.0),
                            (0.0, 500.0, 45.0), (100.0, 300.0, 45.0), (178.0, 300.0, 45.0)]:
        psi = np.radians(psi_deg)
        R_kk = xi_0 + xi_t * (d ** 2)
        R_nn = xi_0 + xi_t * ((ell ** 2) * np.sin(psi) ** 2 + (d ** 2) * (1.0 - 0.5 * np.sin(psi) ** 2))
        R_nk = R_kk * np.cos(psi)
        # Verify variational minimum of P_fluid(w_rev, 1 - w_rev) equals analytical Branch II formula!
        w_rev_ana = (R_kk - R_nk) / (R_nn + R_kk - 2.0 * R_nk)
        res = optimize.minimize_scalar(
            lambda wr: R_nn * wr**2 + 2.0 * R_nk * wr * (1.0 - wr) + R_kk * (1.0 - wr)**2,
            bounds=(0.0, 1.0), method="bounded", options={"xatol": 1e-12}
        )
        assert abs(w_rev_ana - res.x) < 1e-7
        dP_dw = 2.0 * ((R_nn + R_kk - 2.0 * R_nk) * w_rev_ana - (R_kk - R_nk))
        assert abs(dP_dw) < 1e-14
        xi_eff = (R_nn * R_kk - R_nk ** 2) / (R_nn + R_kk - 2.0 * R_nk)
        assert abs(xi_eff - res.fun) < 1e-12
        assert w_rev_ana <= 0.5
        print(f"  d={d:5.1f} nm, ell={ell:5.1f} nm, psi={psi_deg:4.1f} deg: "
              f"R_nn/R_kk={R_nn/R_kk:.3f}, w_rev/w_r={w_rev_ana:.4f} (f_rev,max={w_rev_ana*f_0_CCW_RP:.1f} Hz)")

    # Full-length normal helical filament control (Yuan et al. 2010 Fig. 2A red open circles)
    L_fil, pitch_fil, R_hel, r_f = 5000.0, 2300.0, 200.0, 10.0
    c_perp = 4.0 * np.pi * eta_water / (np.log(2.0 * pitch_fil / r_f) + 0.5)
    R_kk_fil = c_perp * L_fil * (R_hel ** 2)
    print("\nFull-length helical filament (L=5 um, R_hel=200 nm, RFT):")
    for psi_deg in [15.0, 30.0, 45.0]:
        psi = np.radians(psi_deg)
        R_nn_fil = c_perp * (L_fil ** 3 / 3.0) * (np.sin(psi) ** 2) + R_kk_fil * (np.cos(psi) ** 2)
        R_nk_fil = R_kk_fil * np.cos(psi)
        w_rev_fil = (R_kk_fil - R_nk_fil) / (R_nn_fil + R_kk_fil - 2.0 * R_nk_fil)
        assert w_rev_fil < 0.005
        print(f"  psi={psi_deg:4.1f} deg: R_nn/R_kk={R_nn_fil/R_kk_fil:6.1f}, w_rev/w_r={w_rev_fil:.5f} (pure spinning)")

    # 1D. Theorem 1C: Passive Internal Hook Dissipation Bound
    print("\nTheorem 1C (Internal hook dissipation bounds vs observed f_0,CW/f_0,CCW = 0.9298):")
    for tau_K in [0.90, 0.92, 0.95]:
        delta_eq = tau_K - (1.0 - u_K)              # conservative (equal f0)
        delta_RP = tau_K - (1.0 - u_K / r0_exp)     # RP437 f0_CW/f0_CCW = 265/285
        slope_hi = tau_K / (1.0 - u_K)
        c_visc = delta_eq / u_K
        u0_visc = slope_hi / (c_visc + slope_hi)
        u0_mono = 1.0 - delta_eq * (1.0 - u_K) / tau_K
        tau_CCW_at_r0 = slope_hi * (1.0 - r0_exp)
        drop_req = delta_RP / tau_CCW_at_r0
        print(f"  tau_K={tau_K:.2f}: deficit(u_K)={delta_eq:.3f} (RP:{delta_RP:.3f}) | "
              f"u0_visc<={u0_visc:.3f} ({u0_visc*f_0_CCW_ref:.1f} Hz), "
              f"u0_mono<={u0_mono:.3f} ({u0_mono*f_0_CCW_ref:.1f} Hz) | "
              f"req. friction drop={drop_req:.2f}x")
        assert u0_visc < 0.72 and u0_mono < 0.78 and drop_req > 3.4

    U_bend_CW = (1000.0 ** 2) / (2.0 * kappa_CW)
    U_bend_CCW = (1000.0 ** 2) / (2.0 * kappa_CCW)
    kappa_CW_lo = (3.75 - 0.75) * 1e5 / L_h
    kappa_CCW_hi = (1.67 + 0.39) * 1e5 / L_h
    U_bend_CW_hi = (1000.0 ** 2) / (2.0 * kappa_CW_lo)
    U_bend_CCW_lo = (1000.0 ** 2) / (2.0 * kappa_CCW_hi)
    print(f"  Elastic bending energy at M_b=1000 pN*nm: U_CW={U_bend_CW:.1f} pN*nm "
          f"(< {100*U_bend_CW/1500:.2f}% of 1500 pN*nm), U_CCW={U_bend_CCW:.1f} pN*nm "
          f"(CW is {U_bend_CCW/U_bend_CW:.2f}x smaller!)")
    print(f"  Zhang et al. +/-1 sigma sensitivity: U_CW(-1s)={U_bend_CW_hi:.1f} pN*nm "
          f"({100*U_bend_CW_hi/1500:.2f}% of 1500 pN*nm) < U_CCW(+1s)={U_bend_CCW_lo:.1f} pN*nm")
    assert U_bend_CW < 75.0 and U_bend_CW_hi < U_bend_CCW_lo

    # ==========================================================================
    # SECTION 2: COUPLED STOCHASTIC TORSIONAL HOOK-COMPLIANCE BOUNDS
    # ==========================================================================
    section("2. COUPLED STOCHASTIC TORSIONAL HOOK-COMPLIANCE BOUNDS")

    k_phi_CW = k_phi_CCW * stiff_ratio  # 898.2 pN*nm/rad
    print(f"Dimensionless timescale separation R_rel and elastic step energy dU_step:")
    for N_step in [26, 34]:
        dtheta = 2.0 * np.pi / N_step
        for N_s in [1, 10]:
            tau_st = N_s * tau_1
            R_CCW = N_s * tau_st / (k_phi_CCW * dtheta)
            R_CW = N_s * tau_st / (k_phi_CW * dtheta)
            dU_CCW = 0.5 * k_phi_CCW * (dtheta / N_s) ** 2 / kBT
            dU_CW = 0.5 * k_phi_CW * (dtheta / N_s) ** 2 / kBT
            print(f"  N_step={N_step}, N_s={N_s:2d}: k_phi*dtheta={k_phi_CCW*dtheta:5.1f}/{k_phi_CW*dtheta:5.1f} pN*nm | "
                  f"R_rel={R_CCW:5.1f} (CCW), {R_CW:4.1f} (CW) | "
                  f"dU_step={dU_CCW:.3f} (CCW), {dU_CW:.3f} (CW) kBT")
            if N_s == 10:
                assert R_CW > 60.0 and dU_CW < 0.1

    def sim_coupled_steady(k_phi, xi_b, N_s=10, N_step=34, f0_target=300.0,
                           T_burn_mult=6.0, T_meas_s=0.015, M=64, seed=2026):
        rng = np.random.default_rng(seed)
        dtheta = 2.0 * np.pi / N_step
        tau_stall = N_s * tau_1
        w0 = 2.0 * np.pi * f0_target
        w_free = 6.0 * w0
        xi_r = tau_stall / w_free
        k_g = w_free / (5.0 * dtheta)
        K_wall = 12.0 * tau_stall / dtheta
        rigid = not np.isfinite(k_phi)
        if rigid:
            xi_tot = xi_r + xi_b
            dt = min(0.10 * xi_tot / K_wall, 0.05 / k_g, 0.05 * dtheta / w_free)
            sig_tot = np.sqrt(2.0 * kBT * dt / xi_tot)
        else:
            dt = min(0.10 * xi_r / K_wall, 0.10 * xi_r / k_phi, 0.05 / k_g, 0.05 * dtheta / w_free)
            sig_r = np.sqrt(2.0 * kBT * dt / xi_r)
            sig_b = np.sqrt(2.0 * kBT * dt / xi_b)

        tau_est = min(0.60 * tau_stall, xi_b * w0 * 0.4)
        tau_rel = (xi_b / k_phi) if not rigid else 0.0
        T_burn = max(T_burn_mult * tau_rel, 0.008)
        n_burn = int(math.ceil(T_burn / dt))
        n_meas = int(math.ceil(T_meas_s / dt))
        n_half = n_meas // 2

        theta_r = np.zeros(M)
        theta_b = np.full(M, -tau_est / k_phi) if not rigid else np.zeros(M)
        stagger = np.linspace(0.0, dtheta, N_s, endpoint=False)
        step_off = np.broadcast_to(-stagger[None, :], (M, N_s)).copy()
        p_jump = 1.0 - np.exp(-k_g * dt)
        k_wall_per = K_wall / N_s

        t_start = t_mid = None
        for step in range(n_burn + n_meas):
            if step == n_burn:
                t_start = theta_b.copy() if not rigid else theta_r.copy()
            elif step == n_burn + n_half:
                t_mid = theta_b.copy() if not rigid else theta_r.copy()
            x = theta_r[:, None] - step_off
            F_tot = np.sum(np.where(x < dtheta, tau_1, -k_wall_per * (x - dtheta)), axis=1)
            jumps = (x >= 0.7 * dtheta) & (rng.random((M, N_s)) < p_jump)
            step_off += jumps * dtheta
            if rigid:
                theta_r += (F_tot / xi_tot) * dt + sig_tot * rng.standard_normal(M)
            else:
                tau_h = k_phi * (theta_r - theta_b)
                theta_r += ((F_tot - tau_h) / xi_r) * dt + sig_r * rng.standard_normal(M)
                theta_b += (tau_h / xi_b) * dt + sig_b * rng.standard_normal(M)

        t_end = theta_b if not rigid else theta_r
        w_all = (t_end - t_start) / (n_meas * dt) / (2.0 * np.pi)
        w1 = np.mean((t_mid - t_start) / (n_half * dt)) / (2.0 * np.pi)
        w2 = np.mean((t_end - t_mid) / ((n_meas - n_half) * dt)) / (2.0 * np.pi)
        f_mean = float(np.mean(w_all))
        f_se = float(np.std(w_all, ddof=1) / np.sqrt(M))
        return f_mean, f_se, xi_b * f_mean * 2.0 * np.pi, float(w1), float(w2)

    print("\nEquilibrated coupled Langevin test (k_phi = 400 -> 900 -> inf pN*nm/rad):")
    res_10 = {}
    for kp in [400.0, 900.0, np.inf]:
        f, se, tau_v, w1, w2 = sim_coupled_steady(kp, xi_b=1.40, N_s=10, seed=2026)
        res_10[kp] = (f, se, tau_v)
        print(f"  N_s=10, k_phi={kp:6.1f}: f={f:6.2f} +/- {se:.2f} Hz (h1/h2={w1:.2f}/{w2:.2f}), tau={tau_v:6.1f} pN*nm")
        assert abs(w1 - w2) / f < 0.03  # stationarity verified
    shift_10_225 = (res_10[900.0][0] - res_10[400.0][0]) / res_10[400.0][0]
    shift_10_inf = (res_10[np.inf][0] - res_10[400.0][0]) / res_10[400.0][0]
    print(f"  N_s=10 relative shift: 400->900 = {100*shift_10_225:+.2f}%, 400->inf = {100*shift_10_inf:+.2f}%")
    assert abs(shift_10_225) < 0.02 and abs(shift_10_inf) < 0.05

    res_1 = {}
    for kp in [400.0, 900.0, np.inf]:
        f, se, tau_v, w1, w2 = sim_coupled_steady(kp, xi_b=0.14, N_s=1, T_meas_s=0.030, M=128, seed=2026)
        res_1[kp] = (f, se, tau_v)
        print(f"  N_s= 1, k_phi={kp:6.1f}: f={f:6.2f} +/- {se:.2f} Hz (h1/h2={w1:.2f}/{w2:.2f}), tau={tau_v:6.1f} pN*nm")
        assert abs(w1 - w2) / f < 0.03
    shift_1_225 = (res_1[900.0][0] - res_1[400.0][0]) / res_1[400.0][0]
    shift_1_inf = (res_1[np.inf][0] - res_1[400.0][0]) / res_1[400.0][0]
    print(f"  N_s= 1 relative shift: 400->900 = {100*shift_1_225:+.2f}%, 400->inf = {100*shift_1_inf:+.2f}%")
    assert abs(shift_1_225) < 0.02 and abs(shift_1_inf) < 0.10

    # ==========================================================================
    # SECTION 3: CATCH-BOND STATOR-REMODELING FEEDBACK DECOMPOSITION
    # ==========================================================================
    section("3. CATCH-BOND STATOR-REMODELING FEEDBACK (FIG. 1 vs FIG. 2A)")

    tau_K_obs = 0.90
    c_knee = tau_K_obs / u_K
    u_CW_naive = 1.0 / (c_knee + 1.0 / r0_exp)
    ratio_naive = u_K / u_CW_naive
    print(f"Naive Fig.1 -> Fig.2A ratio at CCW knee (tau_K=0.90, u_K={u_K:.4f}): {ratio_naive:.4f}")

    for N_zero, N_stall in [(1.0, 10.0), (1.5, 10.0), (2.0, 9.5), (5.0, 10.0)]:
        K0 = (N_max - N_zero) / N_zero
        K1 = (N_max - N_stall) / N_stall
        a_cb = np.log(K0 / K1)

        def N_frac(y1):
            return (N_max / (1.0 + K0 * np.exp(-a_cb * y1))) / N_stall

        def inv_y1(y_obs):
            if y_obs <= 0.0:
                return 0.0
            if y_obs >= 1.0:
                return 1.0
            return optimize.brentq(lambda y1: y1 * N_frac(y1) - y_obs, 0.0, 1.0)

        # Forward amplification if intrinsic CW were already linear (y1_CW=0.433):
        amp_fwd = N_frac(0.90) / N_frac(1.0 - u_K)
        # Inverse fixed-N single-stator torque required to produce observed steady-state curves:
        y1_CCW_K = inv_y1(tau_K_obs)
        y1_CW_K = inv_y1(1.0 - u_K / r0_exp)
        c_frozen = y1_CCW_K / u_K
        u_CW_frozen = optimize.brentq(lambda u: inv_y1(max(0.0, 1.0 - u / r0_exp)) - c_frozen * u, 1e-6, r0_exp - 1e-6)
        ratio_frozen = u_K / u_CW_frozen
        disc_pct = 100.0 * (ratio_frozen / ratio_naive - 1.0)
        print(f"  N(0)={N_zero:.1f}, N(stall)={N_stall:.1f}: fwd amp={amp_fwd:.3f}x | "
              f"inv y1_CCW={y1_CCW_K:.3f}, y1_CW={y1_CW_K:.3f} (ratio={y1_CCW_K/y1_CW_K:.2f}x) | "
              f"frozen-N ratio={ratio_frozen:.3f} ({disc_pct:+.1f}% vs naive)")
        assert y1_CCW_K / y1_CW_K >= 1.55  # intrinsic asymmetry strictly required

    # ==========================================================================
    # SECTION 4: C34 vs C26 AUDIT OF arXiv:2604.00470 + DIFFUSIVE ION-GATING THEORY
    # ==========================================================================
    section("4. C34 vs C26 STRUCTURAL AUDIT & TWO-CHANNEL DIFFUSIVE ION GATING")

    # 4A. Structural gear-ratio audit
    alpha_26 = 5.0 / 26.0
    alpha_34 = 5.0 / 34.0
    gamma_26 = (1.0 / alpha_26) / stator_speed_ratio
    gamma_34_raw = (1.0 / alpha_34) / stator_speed_ratio
    sig_r_sem = 0.50  # Zhu et al. (2026) quoted SEM on Hosu et al. (2025) ratio 6.2 +/- 0.5
    delta_ln_R = np.log((alpha_34 / alpha_26) ** 2)
    print(f"Gear-ratio audit (Hosu et al. 2025 / Zhu et al. 2026: <w_s>/<w_r> = {stator_speed_ratio} +/- {sig_r_sem} SEM; SD {stator_speed_sd}):")
    print(f"  C26 (arXiv:2604.00470): alpha=5/26={alpha_26:.5f}, 1/alpha=5.20 -> gamma_26={gamma_26:.4f} (reported 0.84 +/- 0.07)")
    print(f"  C34 (Johnson 2024 / Hosu 2025): alpha=5/34={alpha_34:.5f}, 1/alpha=6.80 -> raw gamma_34={gamma_34_raw:.4f} (capped <=1.00)")
    print(f"    Zero-slip (r=6.80) is +{(6.8-6.2)/stator_speed_sd:.2f} SD (+{(6.8-6.2)/sig_r_sem:.2f} SEM) above 6.2")
    print(f"    Drag-ratio log shift ln((alpha_34/alpha_26)^2) = {delta_ln_R:+.4f} kBT")
    for k_sem in [2.0, 3.0]:
        r_hi = stator_speed_ratio + k_sem * sig_r_sem
        g_lo = 6.80 / r_hi
        dDh = delta_ln_R + np.log((g_lo / (1.0 - g_lo)) / (gamma_26 / (1.0 - gamma_26)))
        print(f"    At +{k_sem:.0f} SEM (r={r_hi:.2f}): gamma_34 >= {g_lo:.4f}, Dh_34 - Dh_26 = {dDh:+.2f} kBT")
    print(f"  C-ring contraction (Johnson et al. 2024): D_CW/D_CCW = {D_CW_A}/{D_CCW_A} = {D_CW_A/D_CCW_A:.4f}")
    print(f"    Friction-wheel gear would predict f_0,CW/f_0,CCW = {D_CCW_A/D_CW_A:.4f} (vs obs {r0_exp:.4f}, opposite sign!)")
    assert gamma_34_raw > 1.0 and D_CCW_A / D_CW_A > 1.04

    # 4B. Exact diffusive Fokker-Planck survival probability vs Scharfetter-Gummel FV PDE
    def survival_diffusive(s, g2, Pe_f):
        if g2 == 0.0:
            return 1.0
        if not np.isfinite(Pe_f):
            return float(np.exp(-g2 * s))
        Delta = np.sqrt(1.0 + 4.0 * g2 * s / Pe_f)
        exponent = -2.0 * g2 * s / (1.0 + Delta)
        num = 2.0 * Delta * np.exp(exponent)
        den = (Delta + 1.0) + (Delta - 1.0) * np.exp(-Pe_f * Delta)
        return float(num / den)

    def beta_Pe(Pe_f):
        if not np.isfinite(Pe_f):
            return 1.0
        return float(1.0 - (1.0 - np.exp(-Pe_f)) / Pe_f)

    def solve_P0_fv(s, g2, Pe_f, N=400):
        h = 1.0 / N
        v = 1.0 / s
        D = 1.0 / (Pe_f * s)
        def B(z):
            return (1.0 - 0.5*z + z*z/12.0) if abs(z) < 1e-8 else z / np.expm1(z)
        z = v * h / D
        ap = (D / h) * B(-z)
        am = (D / h) * B(z)
        ar = (D / (0.5 * h)) * B(-0.5 * z)
        rows, cols, vals = [], [], []
        rhs = np.zeros(N)
        for i in range(N):
            diag = h * g2
            if i == 0:
                rhs[0] = 1.0
            else:
                rows.append(i); cols.append(i - 1); vals.append(-ap)
                diag += am
            if i == N - 1:
                diag += ar
            else:
                diag += ap
                rows.append(i); cols.append(i + 1); vals.append(-am)
            rows.append(i); cols.append(i); vals.append(diag)
        A = sparse.csc_matrix((vals, (rows, cols)), shape=(N, N))
        P = spsolve(A, rhs)
        J_r = float(ar * P[-1])
        cons_err = abs(J_r + g2 * h * float(np.sum(P)) - 1.0)
        return J_r, cons_err

    print("\nFinite-volume Scharfetter-Gummel PDE convergence check (s=5, g2=0.5, Pe_f=6.74):")
    S_exact_test = survival_diffusive(5.0, 0.5, 6.74)
    errs_N = []
    for N_grid in [200, 400, 800, 1600]:
        S_num, cerr = solve_P0_fv(5.0, 0.5, 6.74, N=N_grid)
        rel_e = abs(S_num - S_exact_test) / S_exact_test
        errs_N.append(rel_e)
        assert cerr < 1e-10
        print(f"  N={N_grid:4d}: S_exact={S_exact_test:.8f}, S_FV={S_num:.8f}, rel_err={rel_e:.3e}")
    # Verify O(h^2) convergence: error drops by ~4x on each grid doubling!
    ratio_conv = errs_N[-2] / errs_N[-1]
    print(f"  Grid-doubling error reduction factor (800->1600): {ratio_conv:.3f} (O(h^2) -> 4.0)")
    assert errs_N[-1] < 2e-5 and ratio_conv > 3.9

    # 4C. Impossibility of single-channel uniform gating (k_w = k_g)
    s_grid = np.geomspace(1.0, 1e4, 4000)
    print("\nSingle-channel uniform gating (k_w = k_g) counter-example:")
    for g in [0.05, 0.50, 5.00]:
        T = s_grid + np.exp(-g * s_grid) / g
        w = 1.0 / T
        y = (s_grid - 1.0) / T
        u = w / w[0]
        idx_K = np.argmin(np.abs(u - u_K))
        print(f"  g={g:4.2f}: w0/w_free={w[0]:.4f}, y(u_K)={y[idx_K]:.4f}, P_max={np.max(y*u):.4f}")
    # Lowering g increases concavity and crashes w0 (opposite to CW linearity with w0_CW ~ 0.93 w0_CCW!)

    # 4D. Two-channel monotonicity-Pareto frontier across Pe_f = 6.74, 8.82, 11.7, inf
    print("\nTwo-channel monotonicity-Pareto ceiling at fixed r0 = 265/285 = 0.929825:")
    for Pe_f in [6.74, 8.82, 11.70, np.inf]:
        b = beta_Pe(Pe_f)
        def dS_ds_1(g2):
            eps = 1e-6
            return (survival_diffusive(1.0 + eps, g2, Pe_f) - survival_diffusive(1.0 - eps, g2, Pe_f)) / (2.0 * eps)
        def g1_crit_fn(g2):
            return -dS_ds_1(g2) / b
        def r0_on_bd(g2):
            g1 = g1_crit_fn(g2)
            S1 = survival_diffusive(1.0, g2, Pe_f)
            return (b + S1 / g1) / (b + 1.0 / g1)
        g2_star = optimize.brentq(lambda g2: r0_on_bd(g2) - r0_exp, 1e-4, 0.8)
        g1_star = g1_crit_fn(g2_star)

        S_ccw = np.array([survival_diffusive(s, g2_star, Pe_f) for s in s_grid])
        T_ccw = s_grid * b + S_ccw / g1_star
        w_ccw = 1.0 / T_ccw
        y_ccw = (s_grid - 1.0) * b / T_ccw
        u_ccw = w_ccw / w_ccw[0]

        T_cw = s_grid * b + 1.0 / g1_star
        w_cw = 1.0 / T_cw
        y_cw = (s_grid - 1.0) * b / T_cw
        u_cw = w_cw / w_cw[0]

        assert np.all(np.diff(w_ccw) <= 1e-11)
        assert np.max(np.abs(y_cw - (1.0 - u_cw))) < 1e-14
        assert abs(w_cw[0] / w_ccw[0] - r0_exp) < 1e-8
        T0_ccw = b + survival_diffusive(1.0, g2_star, Pe_f) / g1_star
        s_K = optimize.brentq(
            lambda s: (T0_ccw / (s * b + survival_diffusive(s, g2_star, Pe_f) / g1_star)) - u_K,
            1.0, 1e4
        )
        T_K = s_K * b + survival_diffusive(s_K, g2_star, Pe_f) / g1_star
        y_K_val = (s_K - 1.0) * b / T_K
        P_max = float(np.max(y_ccw * u_ccw))
        area = float(-np.trapezoid(y_ccw, u_ccw))
        phi_m = b / T0_ccw
        c_ld = y_K_val / u_K
        u_cw_sw = 1.0 / (c_ld + 1.0 / r0_exp)
        print(f"  Pe_f={Pe_f:6.2f}: g1*={g1_star:.5f}, g2*={g2_star:.5f}, phi_m={phi_m:.4f} | "
              f"y_CCW(u_K)={y_K_val:.4f}, P_max={P_max:.4f}, area={area:.4f}, switch={u_K/u_cw_sw:.3f}x")
        if not np.isfinite(Pe_f):
            assert abs(P_max - 0.5196) < 5e-4 and abs(y_K_val - 0.8557) < 2e-4

    # Sensitivity off the monotonicity boundary (Pe_f = inf, r0 = 265/285):
    g2_off = 0.0850
    g1_off = (r0_exp - np.exp(-g2_off)) / (1.0 - r0_exp)
    T_off = s_grid + np.exp(-g2_off * s_grid) / g1_off
    w_off = 1.0 / T_off
    y_off = (s_grid - 1.0) / T_off
    u_off = w_off / w_off[0]
    idx_off = np.argmin(np.abs(u_off - u_K))
    print(f"  Fine-tuning check (+8.6% above g2*: g2={g2_off:.4f}, g1={g1_off:.4f}): "
          f"y_CCW(u_K)={y_off[idx_off]:.4f}, P_max={np.max(y_off*u_off):.4f} (plateau collapses!)")
    assert np.max(y_off * u_off) < 0.39

    # Multi-step Erlang-2 & contact-force-modulated gating (c=1.0) overcoming the m=1 ceiling:
    def S_erl2(s, lam):
        return (1.0 + lam * s) * np.exp(-lam * s)
    lam2_pos = optimize.brentq(lambda l: S_erl2(1.0, l) - r0_exp, 1e-5, 10.0)
    lam2_crit = optimize.brentq(
        lambda l: (r0_exp - S_erl2(1.0, l)) / (1.0 - r0_exp) - (l ** 2) * max(1.0, 1.0 / l) * np.exp(-max(l, 1.0)),
        lam2_pos + 1e-6, 10.0
    )
    g1_erl2 = (r0_exp - S_erl2(1.0, lam2_crit)) / (1.0 - r0_exp)
    T_e2 = s_grid + S_erl2(s_grid, lam2_crit) / g1_erl2
    w_e2 = 1.0 / T_e2
    y_e2 = (s_grid - 1.0) / T_e2
    u_e2 = w_e2 / w_e2[0]
    assert np.all(np.diff(w_e2) <= 1e-11)
    idx_e2 = np.argmin(np.abs(u_e2 - u_K))
    print(f"  Erlang-2 (m=2): lam*={lam2_crit:.4f}, g1*={g1_erl2:.4f} -> "
          f"y_CCW(u_K)={y_e2[idx_e2]:.4f}, P_max={np.max(y_e2*u_e2):.4f}")
    assert y_e2[idx_e2] > 0.88 and np.max(y_e2 * u_e2) > 0.59

    # Contact-force-modulated gating g2(y) = g2_0 * exp(c * y) at g1=0.12, c=1.0
    g1_fm = 0.12
    g2_fm0 = -np.log(r0_exp - g1_fm * (1.0 - r0_exp))
    c_fm = 1.0
    y_fm = np.zeros_like(s_grid)
    w_fm = np.zeros_like(s_grid)
    for i, s in enumerate(s_grid):
        if s == 1.0:
            ys = 0.0
        else:
            ys = optimize.brentq(lambda y: y - (s - 1.0) / (s + np.exp(-g2_fm0 * np.exp(c_fm * y) * s) / g1_fm), 0.0, 1.0)
        y_fm[i] = ys
        w_fm[i] = 1.0 / (s + np.exp(-g2_fm0 * np.exp(c_fm * ys) * s) / g1_fm)
    assert np.all(np.diff(w_fm) <= 1e-11)
    u_fm = w_fm / w_fm[0]
    idx_fm = np.argmin(np.abs(u_fm - u_K))
    print(f"  Force-modulated (g1={g1_fm:.2f}, g2_0={g2_fm0:.4f}, c={c_fm:.1f}): "
          f"mon=True -> y_CCW(u_K)={y_fm[idx_fm]:.4f}, P_max={np.max(y_fm*u_fm):.4f}")
    assert y_fm[idx_fm] > 0.90 and np.max(y_fm * u_fm) > 0.60

    # ==========================================================================
    # SECTION 5: FALSIFIABLE D2O SOLVENT-ISOTOPE DISCRIMINATOR (CW vs CCW)
    # ==========================================================================
    section("5. ASYMMETRIC D2O SOLVENT-ISOTOPE DISCRIMINATOR (CW vs CCW)")
    print(f"Anchored to Yuan & Berg (2010) Biophys J 98:2121-2126: w0(H2O)/w0(D2O) = {iso_ratio_obs:.2f} +/- 0.14")
    print(f"Solvent viscosity ratio eta(D2O)/eta(H2O) = {eta_D2O_ratio:.2f} at 23 C")
    for phi_m in [0.0726, 0.10, 0.15, 0.18]:
        KIE = (iso_ratio_obs - phi_m * eta_D2O_ratio) / (1.0 - phi_m)
        # 1. Fixed speed omega = 0.50 * w0(H2O):
        #    CCW on plateau: y_CCW(H2O) = 1 - phi_m * 0.50; y_CCW(D2O) = 1 - eta_D2O_ratio * phi_m * 0.50
        #    CW linear:      y_CW(H2O)  = 1 - 0.50;          y_CW(D2O)  = 1 - iso_ratio_obs * 0.50
        y_ccw_H = 1.0 - phi_m * 0.50
        y_ccw_D = 1.0 - eta_D2O_ratio * phi_m * 0.50
        drop_ccw = 100.0 * (1.0 - y_ccw_D / y_ccw_H)
        # CW at 0.50 * w0_CW(H2O) (conservative equal-f0 reference) AND at 0.50 * w0_CCW(H2O) (RP437 r0=265/285)
        y_cw_H = 0.50
        y_cw_D = 1.0 - iso_ratio_obs * 0.50
        drop_cw = 100.0 * (1.0 - y_cw_D / y_cw_H)
        y_cw_H_rp = 1.0 - 0.50 / r0_exp
        y_cw_D_rp = 1.0 - iso_ratio_obs * 0.50 / r0_exp
        drop_cw_rp = 100.0 * (1.0 - y_cw_D_rp / y_cw_H_rp)
        # 2. Fixed bead drag (knee bead: f_b = y_CCW(u_K)/u_K in H2O; scales by eta_D2O_ratio in D2O):
        f_b_H = (1.0 - phi_m * u_K) / u_K
        u_ccw_D = 1.0 / (eta_D2O_ratio * f_b_H + eta_D2O_ratio * phi_m)
        slow_ccw_bead = u_K / u_ccw_D
        u_cw_H = 1.0 / (f_b_H + 1.0 / r0_exp)
        u_cw_D = 1.0 / (eta_D2O_ratio * f_b_H + iso_ratio_obs / r0_exp)
        slow_cw_bead = u_cw_H / u_cw_D
        print(f"  phi_m={phi_m:.4f} -> KIE={KIE:.3f} | fixed speed: CCW={drop_ccw:.2f}%, CW(0.5*w0_CW)={drop_cw:.1f}% "
              f"({drop_cw/drop_ccw:.1f}x), CW(0.5*w0_CCW,RP)={drop_cw_rp:.1f}% | knee bead: CCW={slow_ccw_bead:.3f}x, CW={slow_cw_bead:.3f}x")
        assert drop_cw / drop_ccw > 20.0
        assert abs(slow_ccw_bead - eta_D2O_ratio) < 1e-12
        assert slow_cw_bead > 1.34

    # +/- 1 sigma propagation of Yuan & Berg (2010) 1.53 +/- 0.14 ratio:
    for iso_b in [1.39, 1.67]:
        d_cw_eq = 100.0 * (1.0 - (1.0 - iso_b * 0.50) / 0.50)
        d_cw_rp = 100.0 * (1.0 - (1.0 - iso_b * 0.50 / r0_exp) / (1.0 - 0.50 / r0_exp))
        f_b_ref = (1.0 - 0.10 * u_K) / u_K
        slow_cw_b = (eta_D2O_ratio * f_b_ref + iso_b / r0_exp) / (f_b_ref + 1.0 / r0_exp)
        print(f"  Sensitivity w0(H2O)/w0(D2O)={iso_b:.2f}: CW drop(0.5*w0_CW)={d_cw_eq:.1f}%, "
              f"CW drop(0.5*w0_CCW,RP)={d_cw_rp:.1f}%, knee bead CW slow={slow_cw_b:.3f}x")
        assert d_cw_eq >= 38.0 and slow_cw_b > 1.29

    elapsed = time.perf_counter() - t0
    section(f"ALL ASSERTIONS PASSED IN {elapsed:.2f} s")


if __name__ == "__main__":
    main()
