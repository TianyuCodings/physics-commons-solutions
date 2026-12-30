#!/usr/bin/env python3
"""
Verification script for PC-001166 (Revision Round 2):
Origin of the two torque-speed curves of the E. coli flagellar motor.

Uses ONE consistent primary experimental dataset throughout:
  Yuan, Fahrner, Turner, & Berg (2010) PNAS 107(29):12846-12849 (PMC2919929),
  Fig. 1 (RP437-derived locked strains JY32 +/- pWB5):
    f_K,CCW = 190 Hz (~10% torque fall from stall -> tau_K/tau_0 = 0.90),
    f_0,CCW = 285 Hz, f_0,CW = 265 Hz  =>  u_K = 190/285 = 2/3, r_0 = 265/285,
    R_obs(f_K) = tau_CCW(190 Hz) / tau_CW(190 Hz) = 0.90 / (1 - 190/265) = 3.180.

Key Round-2 additions & upgrades:
  1. Explicit hook-stiffness provenance audit separating directly measured quantities
     (Block et al. 1989 low-twist k_phi=400 pN*nm/rad; Zhang et al. 2023 bending
     kappa_h,CCW=3036.4 and kappa_h,CW=6818.2 pN*nm/rad; Nord et al. 2022 CCW dynamic
     bending stiffening) from unmeasured/inferred quantities (active CW torsional
     stiffness k_phi,CW is UNMEASURED; 898.2 pN*nm/rad is a bending-ratio-scaled
     estimate 400 * 3.75/1.67, not a direct measurement; Flynn & Ma 2004 EI/GJ=0.0512
     is computational).
  2. Direct quantitative test of the published Das & Ge (2021, arXiv:2109.01813,
     Eqs. 1-8; precursor to Das, Xing, Sharma, & Ge 2026 Biophys. J., full text
     embargoed) TWO-CHANNEL (separate revolution and spinning channels with their own
     drags and stiffnesses) hook-switch model:
       - Exact closed-form two-channel deterministic-wait solver & effective stiffness
         law 1/kappa_eff^2ch = w_rev^2/(kappa_h sin psi) + w_sp^2/(kappa_sp cos psi),
       - Exact unconditionally stable batched 3-coordinate Brownian Langevin solver
         (decaying matrix exponentials + exact 2x2 continuous Lyapunov covariance;
         FDT/reciprocity diagnostic & dt/2 convergence verified; interpolated @190 Hz
         channel splits & Monte Carlo SEs) reproducing Das & Ge's CCW plateau + 91.5%/8.5%
         channel split and linear CW curve + 3%/97% split at their published parameters,
         then testing directly measured Zhang/Block/Nord stiffnesses, Yuan Fig. 2A
         bead-orbit & filament constraints, and sweeping unmeasured CW torsional stiffness.
  3. Dual quantitative attribution:
       - Empirical multiplicative factorization R_obs = R_rem * R_cb * R_geom explicitly
         labeled as a conditional remainder attribution (with dynamic hook compliance
         staying inside R_rem unless explicitly separated), AND
       - Independent factorial / Shapley switching of intrinsic cycle (C), two-channel
         hook compliance (H_comp), catch-bond stator occupancy (N_cb), and orbit-drag
         geometry (H_geom) inside ONE thermodynamically reciprocal (exact FDT equipartition
         & power-conserving) multi-stator tug-of-war + contact-gating + two-channel
         flexible-hook + catch-bond model reproducing BOTH Yuan et al. (2010) Fig. 1 curves
         simultaneously (frozen-N Regime U1 and full steady-state catch-bond Regime U2
         with strictly bracketed N_s in {5, 6, 10} and matched self-consistent endpoints).
  4. C34 structural audit, Scharfetter-Gummel Fokker-Planck PDE cross-check,
     monotonicity-Pareto ceiling at u_K = 2/3, and D2O kinetic-isotope discriminator.

Dependencies: Python 3 standard library, numpy, scipy only. Offline, deterministic.
"""

import math
import time
import numpy as np
from scipy import optimize, sparse
from scipy.linalg import solve_continuous_lyapunov
from scipy.sparse.linalg import spsolve


def section(title):
    print("\n" + "=" * 78, flush=True)
    print(title, flush=True)
    print("=" * 78, flush=True)


def exact_2ch_step_stable(zeta_M, zeta_rev, zeta_sp, kappa_h, kappa_sp, psi_deg,
                          dt, kBT=4.11, reciprocal_noise=False):
    """
    Exact unconditionally stable Gaussian transition kernel for the two-channel
    elastic hook SDEs (Das & Ge 2021, arXiv:2109.01813 Eqs. 1-5):
      zeta_M * dth_M/dt     = F_r - (kappa_h sin psi)(th_M - th_rev) - (kappa_sp cos psi)(th_M - th_sp) + noise_M
      zeta_rev * dth_rev/dt = (kappa_h sin psi)(th_M - th_rev) + noise_rev
      zeta_sp * dth_sp/dt   = kappa_sp (th_M - th_sp) + noise_sp
    State Z = [Q, x1, x2], where Q = (zeta_M th_M + w1 th_rev + w2 th_sp)/zeta_tot,
    w1 = zeta_rev, w2 = zeta_sp cos psi, x1 = th_M - th_rev, x2 = th_M - th_sp.
    Uses ONLY decaying exponentials exp(-A2 * dt) and the exact 2x2 continuous
    Lyapunov equation A2 P + P A2^T = D_xx -> machine precision for all kappa in (0, inf).

    If reciprocal_noise=False (default), integrates Das & Ge's literal Eqs. (1)-(5)
    (where multiplying Eq. 3 by cos psi yields effective bath temperature T_eff,sp = T cos psi).
    If reciprocal_noise=True, replaces noise_sp in the projected spinning equation
    w2 dth_sp = K2 x2 + sqrt(2 kBT w2) xi_sp so the passive 2-channel hook obeys
    exact FDT equipartition (<K1 x1^2> = <K2 x2^2> = kBT, <x1 x2> = 0, D_Q = 2 kBT / zeta_tot).
    """
    psi = math.radians(psi_deg)
    cpsi = math.cos(psi)
    spsi = math.sin(psi)
    K1 = kappa_h * spsi
    K2 = kappa_sp * cpsi
    w1 = zeta_rev
    w2 = zeta_sp * cpsi
    zeta_B = w1 + w2
    zeta_tot = zeta_M + zeta_B
    r1 = K1 / w1
    r2 = kappa_sp / zeta_sp  # identically K2 / w2

    A2 = np.array([[K1 / zeta_M + r1, K2 / zeta_M],
                   [K1 / zeta_M,      K2 / zeta_M + r2]], dtype=float)
    sqK = np.array([math.sqrt(K1), math.sqrt(K2)])
    A_sym = np.array([[K1 / zeta_M + r1, sqK[0] * sqK[1] / zeta_M],
                      [sqK[0] * sqK[1] / zeta_M, K2 / zeta_M + r2]], dtype=float)
    evals, evecs = np.linalg.eigh(A_sym)
    e_dec = np.exp(-np.minimum(evals * dt, 700.0))
    Ex_sym = (evecs * e_dec[None, :]) @ evecs.T
    Ex = (Ex_sym / sqK[:, None]) * sqK[None, :]
    phi1 = np.where(
        evals * dt > 1e-8,
        -np.expm1(-np.minimum(evals * dt, 700.0)) / evals,
        dt * (1.0 - 0.5 * evals * dt),
    )
    IntEx_sym = (evecs * phi1[None, :]) @ evecs.T
    IntEx = (IntEx_sym / sqK[:, None]) * sqK[None, :]

    Phi = np.eye(3)
    Phi[1:, 1:] = Ex
    G_F = np.array([dt / zeta_tot, 0.0, 0.0])
    G_F[1:] = IntEx @ np.array([1.0 / zeta_M, 1.0 / zeta_M])

    if not reciprocal_noise:
        L3 = np.array([
            [math.sqrt(2.0 * kBT * zeta_M) / zeta_tot,
             math.sqrt(2.0 * kBT * w1) / zeta_tot,
             cpsi * math.sqrt(2.0 * kBT * zeta_sp) / zeta_tot],
            [math.sqrt(2.0 * kBT / zeta_M), -math.sqrt(2.0 * kBT / w1), 0.0],
            [math.sqrt(2.0 * kBT / zeta_M), 0.0, -math.sqrt(2.0 * kBT / zeta_sp)],
        ], dtype=float)
    else:
        L3 = np.array([
            [math.sqrt(2.0 * kBT * zeta_M) / zeta_tot,
             math.sqrt(2.0 * kBT * w1) / zeta_tot,
             math.sqrt(2.0 * kBT * w2) / zeta_tot],
            [math.sqrt(2.0 * kBT / zeta_M), -math.sqrt(2.0 * kBT / w1), 0.0],
            [math.sqrt(2.0 * kBT / zeta_M), 0.0, -math.sqrt(2.0 * kBT / w2)],
        ], dtype=float)
    D3 = L3 @ L3.T
    P_xx = solve_continuous_lyapunov(A2, D3[1:, 1:])
    Cov = np.zeros((3, 3))
    Cov[0, 0] = D3[0, 0] * dt
    Cov[1:, 0] = IntEx @ D3[1:, 0]
    Cov[0, 1:] = Cov[1:, 0]
    Cov[1:, 1:] = P_xx - Ex @ P_xx @ Ex.T
    Cov = 0.5 * (Cov + Cov.T)
    ev, evec = np.linalg.eigh(Cov)
    Chol = evec @ np.diag(np.sqrt(np.maximum(ev, 0.0)))
    return Phi, G_F, Chol, w1, w2, zeta_tot, K1, K2, r1, r2, P_xx, D3


def interp_y_with_se(f_target, fs, ys, f_ses, zb_arr, tau_0):
    """
    Linearly interpolate y(f_target) from descending speed array fs and compute
    its exact first-order delta-method standard error accounting for BOTH
    vertical torque variance and horizontal speed shift along the T-S slope.
    """
    f_asc = fs[::-1]
    y_asc = ys[::-1]
    fse_asc = f_ses[::-1]
    zb_asc = zb_arr[::-1]
    idx = int(np.searchsorted(f_asc, f_target))
    idx = min(max(idx, 1), len(f_asc) - 1)
    fa, fb = float(f_asc[idx - 1]), float(f_asc[idx])
    ya, yb = float(y_asc[idx - 1]), float(y_asc[idx])
    t = (f_target - fa) / (fb - fa)
    y_val = ya + t * (yb - ya)
    slope = (yb - ya) / (fb - fa)
    ca = float(zb_asc[idx - 1]) * 2.0 * math.pi / tau_0
    cb = float(zb_asc[idx]) * 2.0 * math.pi / tau_0
    dy_dfa = (1.0 - t) * (ca - slope)
    dy_dfb = t * (cb - slope)
    se_val = math.sqrt((dy_dfa * float(fse_asc[idx - 1])) ** 2 + (dy_dfb * float(fse_asc[idx])) ** 2)
    return y_val, se_val


def shapley_values_binary(L_dict, factor_names):
    """
    Exact Shapley values for d binary factors transitioning from (0,...,0) to (1,...,1).
    L_dict maps tuple of 0/1 of length d -> scalar value L(S).
    Returns dict {name: phi_i}, total delta L, and checks exact additivity.
    """
    d = len(factor_names)
    fact = [math.factorial(k) for k in range(d + 1)]
    phi = {name: 0.0 for name in factor_names}
    for i, name in enumerate(factor_names):
        for mask in range(1 << d):
            if (mask >> i) & 1:
                continue
            s_size = bin(mask).count("1")
            weight = fact[s_size] * fact[d - s_size - 1] / fact[d]
            key0 = tuple((mask >> j) & 1 for j in range(d))
            mask1 = mask | (1 << i)
            key1 = tuple((mask1 >> j) & 1 for j in range(d))
            phi[name] += weight * (L_dict[key1] - L_dict[key0])
    dL_tot = L_dict[tuple([1] * d)] - L_dict[tuple([0] * d)]
    assert abs(sum(phi.values()) - dL_tot) < 1e-12
    return phi, dL_tot


def main():
    t0 = time.perf_counter()

    # ==========================================================================
    # PUBLISHED EXPERIMENTAL ANCHORS (strictly from retrieved primary sources)
    # ==========================================================================
    f_K_RP = 190.0                      # Hz, CCW knee speed in Yuan et al. (2010) Fig. 1
    tau_K_RP = 0.90                     # ~10% drop from 0 to ~190 Hz
    f_0_CCW_RP = 285.0                  # Hz, RP437 CCW zero-torque speed
    f_0_CW_RP = 265.0                   # Hz, RP437 CW zero-torque speed
    u_K = f_K_RP / f_0_CCW_RP           # 2/3 = 0.666667
    r0_exp = f_0_CW_RP / f_0_CCW_RP     # 53/57 = 0.929825
    tau_CW_K_RP = 1.0 - f_K_RP / f_0_CW_RP   # 75/265 = 0.283019
    tau_CW_K_eq = 1.0 - u_K                  # 1/3 = 0.333333
    R_obs_RP = tau_K_RP / tau_CW_K_RP        # 3.180000
    R_obs_eq = tau_K_RP / tau_CW_K_eq        # 2.700000

    # Wild-type switching & bead geometry (Yuan et al. 2010 Fig. 2A & Methods)
    R_geom_max = 1.10                   # max CW/CCW drag ratio for 0.356 um latex beads
    a_bead = 178.0                      # nm (0.356 um diameter latex bead)

    # Hook elasticity measurements vs. unmeasured/inferred/computational parameters
    L_h = 55.0                          # nm, hook length
    r_h = 10.0                          # nm, hook outer radius
    k_phi_lowtwist = 400.0              # pN*nm/rad (Block, Blair, & Berg 1989; cited by Nord 2022)
    EI_CCW_SI = 1.67e-25                # N*m^2 (+/- 0.39e-25, Zhang et al. 2023 PRL 130:138401)
    EI_CW_SI = 3.75e-25                 # N*m^2 (+/- 0.75e-25, Zhang et al. 2023)
    kappa_CCW = EI_CCW_SI * 1e30 / L_h  # 3036.4 pN*nm/rad (DIRECTLY MEASURED)
    kappa_CW = EI_CW_SI * 1e30 / L_h    # 6818.2 pN*nm/rad (DIRECTLY MEASURED)
    stiff_ratio = EI_CW_SI / EI_CCW_SI  # 2.2455 (DIRECTLY MEASURED bending ratio)
    k_phi_CW_scaled = k_phi_lowtwist * stiff_ratio  # 898.2 pN*nm/rad (INFERRED/SCALED ESTIMATE; NOT measured)
    kappa_Nord22_CCW_hi = 1.0e-24 * 1e30 / L_h      # 18181.8 pN*nm/rad (DIRECTLY MEASURED in CCW, Nord 2022)

    # Das & Ge (2021) arXiv:2109.01813 published model parameters
    kBT = 4.11                          # pN*nm at 298 K
    kh_CCW_DG = 100.0 * kBT             # 411.0 pN*nm/rad (psi = 85 deg)
    kh_CW_DG = 3310.0 * kBT             # 13604.1 pN*nm/rad (psi = 0.7 deg)
    kh_crit_DG = 960.0                  # pN*nm/rad (Riley et al. 2018 critical threshold)
    lam_FM = 0.05                       # Flynn & Ma (2004) computational EI/GJ = 0.0512
    ksp_CCW_DG = kh_CCW_DG / lam_FM     # 8220.0 pN*nm/rad
    ksp_CW_DG = kh_CW_DG / lam_FM       # 272082.0 pN*nm/rad

    # Motor torque, stator count, fluid viscosity
    tau_1 = 150.0                       # pN*nm/stator
    tau_motor_ref = 1500.0              # pN*nm (N_s = 10 reference full motor)
    N_max = 11.0                        # max stator sites in E. coli
    eta_water = 1.0e-9                  # pN*s/nm^2 (1.0 mPa*s)

    # Hosu, Vrabioiu, & Samuel (2025) PNAS 122(49):e2515291122 (PMC12704724 full text)
    r_hosu_mean = 6.22                  # mean MotA5/rotor speed ratio (14.44/2 - 1)
    r_hosu_sd = 0.54                    # SD from CI fit to n=36 ensemble (1.07/2)

    # Johnson et al. (2024) Nat Microbiol 9:1282-1292 (C34 C-ring diameter contraction)
    D_CCW_A = 466.0                     # Angstrom
    D_CW_A = 446.0                      # Angstrom

    # Yuan & Berg (2010) Biophys J 98(10):2121-2126 (PMC2872210)
    iso_ratio_obs = 1.53                # +/- 0.14
    eta_D2O_ratio = 1.23                # D2O / H2O dynamic viscosity ratio at 23 C

    # ==========================================================================
    # SECTION 1: CONSISTENT YUAN ET AL. (2010) DATASET, STIFFNESS PROVENANCE &
    #            SCOPED 3D KIRCHHOFF-STOKES FIXED-CURVE BOUNDS
    # ==========================================================================
    section("1. CONSISTENT YUAN (2010) DATASET, STIFFNESS PROVENANCE & FIXED-CURVE BOUNDS")

    print("Primary consistent dataset: Yuan et al. (2010) Fig. 1 (RP437):")
    print(f"  f_K,CCW = {f_K_RP:.0f} Hz, tau_K/tau_0 = {tau_K_RP:.2f}, "
          f"f_0,CCW = {f_0_CCW_RP:.0f} Hz, f_0,CW = {f_0_CW_RP:.0f} Hz")
    print(f"  u_K = {u_K:.6f} (2/3), r_0 = {r0_exp:.6f} (53/57)")
    print(f"  tau_CW(f_K)/tau_0 = {tau_CW_K_RP:.6f} (RP437), {tau_CW_K_eq:.6f} (equal-f0 ref)")
    print(f"  Headline torque ratio at f_K=190 Hz: R_obs = {R_obs_RP:.3f} (RP437), "
          f"{R_obs_eq:.3f} (equal-f0 ref)")
    assert abs(R_obs_RP - 3.18) < 1e-4 and abs(R_obs_eq - 2.70) < 1e-4

    R_lo = 0.87 / (1.0 - 185.0 / f_0_CW_RP)
    R_hi = 0.90 / (1.0 - 195.0 / f_0_CW_RP)
    print(f"  Sensitivity over f_K in [185, 195] Hz, tau_K in [0.87, 0.90]: R_obs in [{R_lo:.2f}, {R_hi:.2f}]")

    print("\nHook stiffness provenance (directly measured vs. unmeasured/inferred):")
    print(f"  [MEASURED]      Low-twist torsion (Block 1989; cited Nord 2022): k_phi = {k_phi_lowtwist:.1f} pN*nm/rad")
    print(f"  [MEASURED]      CCW bending (Zhang 2023, 15% Ficoll, L=55 nm):   kappa_h,CCW = {kappa_CCW:.1f} +/- {0.39e5/L_h:.1f} pN*nm/rad")
    print(f"  [MEASURED]      CW  bending (Zhang 2023, 15% Ficoll, L=55 nm):   kappa_h,CW  = {kappa_CW:.1f} +/- {0.75e5/L_h:.1f} pN*nm/rad (ratio {stiff_ratio:.4f}x)")
    print(f"  [MEASURED]      CCW dynamic bending hi-torque (Nord 2022):       kappa_h,CCW -> {kappa_Nord22_CCW_hi:.1f} pN*nm/rad (EI~1e-24 N*m^2)")
    print(f"  [UNMEASURED]    Active CW torsional stiffness k_phi,CW:          scaled estimate = {k_phi_CW_scaled:.1f} pN*nm/rad (400 x 2.2455; NOT measured)")
    print(f"  [COMPUTATIONAL] Flynn & Ma (2004) EI/GJ = 0.0512 vs experimental EI_CCW/GJ = {kappa_CCW/k_phi_lowtwist:.2f} ({(kappa_CCW/k_phi_lowtwist)/0.0512:.0f}x discrepancy)")

    omega_285 = 2.0 * np.pi * f_0_CCW_RP
    xi_hook_spin = 4.0 * np.pi * eta_water * (r_h ** 2) * L_h
    xi_hook_rev = (4.0 * np.pi * eta_water * (L_h ** 3)) / (3.0 * np.log(L_h / r_h))
    tau_hook_spin = xi_hook_spin * omega_285
    tau_hook_rev = xi_hook_rev * omega_285
    print(f"\nHook own fluid drag torque at {f_0_CCW_RP:.0f} Hz (vs {tau_motor_ref:.0f} pN*nm):")
    print(f"  spin = {tau_hook_spin:.4f} pN*nm ({100*tau_hook_spin/tau_motor_ref:.4f}%), "
          f"rev = {tau_hook_rev:.4f} pN*nm ({100*tau_hook_rev/tau_motor_ref:.4f}%)")
    assert tau_hook_rev / tau_motor_ref < 1e-3

    # Theorem 1A
    P_max_lin = 0.25
    print("\nTheorem 1A (Memoryless linear-motor power bound, P_max^lin = 0.2500):")
    for tk in [0.85, 0.87, 0.90, 0.92]:
        P_K = tk * u_K
        c_K = tk / u_K
        u_cw_eq = 1.0 / (c_K + 1.0)
        u_cw_rp = 1.0 / (c_K + 1.0 / r0_exp)
        print(f"  tau_K={tk:.2f}: P_CCW(u_K)={P_K:.4f} ({P_K/P_max_lin:.3f}x P_max^lin) | "
              f"R_RP={tk/tau_CW_K_RP:.3f}, R_eq={tk/tau_CW_K_eq:.3f} | "
              f"w_CCW/w_CW={u_K/u_cw_rp:.3f} (RP), {u_K/u_cw_eq:.3f} (eq)")
        assert P_K > 2.25 * P_max_lin

    # Theorem 1B
    xi_0 = 8.0 * np.pi * eta_water * (a_bead ** 3)
    xi_t = 6.0 * np.pi * eta_water * a_bead
    print(f"\nTheorem 1B (Fixed-curve Cardan Branch II speed-halving, 0.356 um bead: xi_0={xi_0:.5f} pN*nm*s/rad):")
    for d, ell, psi_deg in [(0.0, 200.0, 45.0), (0.0, 300.0, 45.0), (0.0, 300.0, 90.0),
                            (0.0, 500.0, 45.0), (100.0, 300.0, 45.0), (178.0, 300.0, 45.0)]:
        psi = np.radians(psi_deg)
        R_kk = xi_0 + xi_t * (d ** 2)
        R_nn = xi_0 + xi_t * ((ell ** 2) * np.sin(psi) ** 2 + (d ** 2) * (1.0 - 0.5 * np.sin(psi) ** 2))
        R_nk = R_kk * np.cos(psi)
        w_rev_ana = (R_kk - R_nk) / (R_nn + R_kk - 2.0 * R_nk)
        res = optimize.minimize_scalar(
            lambda wr: R_nn * wr**2 + 2.0 * R_nk * wr * (1.0 - wr) + R_kk * (1.0 - wr)**2,
            bounds=(0.0, 1.0), method="bounded", options={"xatol": 1e-12}
        )
        assert abs(w_rev_ana - res.x) < 1e-7 and w_rev_ana <= 0.5
        print(f"  d={d:5.1f} nm, ell={ell:5.1f} nm, psi={psi_deg:4.1f} deg: "
              f"R_nn/R_kk={R_nn/R_kk:.3f}, w_rev/w_r={w_rev_ana:.4f} (f_rev,max={w_rev_ana*f_0_CCW_RP:.1f} Hz)")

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

    # Theorem 1C
    print("\nTheorem 1C (Passive internal hook dissipation bounds at u_K=2/3 vs r_0=0.9298):")
    for tk in [0.87, 0.90, 0.92]:
        d_eq = tk - tau_CW_K_eq
        d_rp = tk - tau_CW_K_RP
        slope_hi = tk / (1.0 - u_K)
        c_visc = d_eq / u_K
        u0_visc = slope_hi / (c_visc + slope_hi)
        u0_mono = 1.0 - d_eq * (1.0 - u_K) / tk
        drop_req = d_rp / (slope_hi * (1.0 - r0_exp))
        print(f"  tau_K={tk:.2f}: deficit(u_K)={d_eq:.3f} (RP:{d_rp:.3f}) | "
              f"u0_visc<={u0_visc:.3f} ({u0_visc*f_0_CCW_RP:.1f} Hz), "
              f"u0_mono<={u0_mono:.3f} ({u0_mono*f_0_CCW_RP:.1f} Hz) | req. drop={drop_req:.2f}x")
        assert u0_visc < 0.77 and u0_mono < 0.80 and drop_req > 3.1

    U_bend_CW = (1000.0 ** 2) / (2.0 * kappa_CW)
    U_bend_CCW = (1000.0 ** 2) / (2.0 * kappa_CCW)
    U_bend_CW_hi = (1000.0 ** 2) / (2.0 * ((3.75 - 0.75) * 1e5 / L_h))
    U_bend_CCW_lo = (1000.0 ** 2) / (2.0 * ((1.67 + 0.39) * 1e5 / L_h))
    print(f"  Bending energy at M_b=1000 pN*nm: U_CW={U_bend_CW:.1f} pN*nm ({100*U_bend_CW/1500:.2f}%), "
          f"U_CCW={U_bend_CCW:.1f} pN*nm (CW {U_bend_CCW/U_bend_CW:.2f}x smaller); "
          f"+/-1s: {U_bend_CW_hi:.1f} < {U_bend_CCW_lo:.1f} pN*nm")
    assert U_bend_CW_hi < U_bend_CCW_lo

    # ==========================================================================
    # SECTION 2: DIRECT QUANTITATIVE TEST OF THE PUBLISHED DAS & GE TWO-CHANNEL
    #            HOOK-SWITCH MODEL (arXiv:2109.01813 Eqs. 1-8) & 1-CH REFERENCE
    # ==========================================================================
    section("2. DIRECT TEST OF PUBLISHED DAS & GE TWO-CHANNEL MODEL (arXiv:2109.01813)")

    # 2A. Exact closed-form deterministic-wait solver for Das & Ge's TWO-CHANNEL model
    def solve_dg2ch_det(kappa_h, kappa_sp, psi_deg, frac_rev, zeta_B,
                        tau_0=1500.0, N_step=26, f0=f_0_CCW_RP, eps=0.05):
        psi = math.radians(psi_deg)
        dtheta = 2.0 * math.pi / N_step
        w0 = 2.0 * math.pi * f0
        t_w = dtheta / (w0 * (1.0 + eps))
        zeta_M = eps * tau_0 * t_w / dtheta
        K1 = kappa_h * math.sin(psi)
        K2 = kappa_sp * math.cos(psi)
        w1 = frac_rev * zeta_B
        w2 = (1.0 - frac_rev) * zeta_B
        zeta_tot = zeta_M + zeta_B

        Ks, ws = [], []
        if w1 > 1e-15 and K1 > 1e-15:
            Ks.append(K1); ws.append(w1)
        if w2 > 1e-15 and K2 > 1e-15:
            Ks.append(K2); ws.append(w2)
        if not Ks:
            tm = zeta_M * dtheta / tau_0
            w = dtheta / (tm + t_w)
            return w / (2.0 * math.pi), (zeta_B * w) / tau_0
        Ks = np.array(Ks, dtype=float)
        ws = np.array(ws, dtype=float)
        m = len(Ks)
        D = np.exp(-np.minimum((Ks / ws) * t_w, 700.0))
        one_m_D = -np.expm1(-np.minimum((Ks / ws) * t_w, 700.0))
        x_eq = (tau_0 / zeta_tot) * (ws / Ks)

        sqK = np.sqrt(Ks)
        A_sym = np.outer(sqK, sqK) / zeta_M + np.diag(Ks / ws)
        evals, evecs = np.linalg.eigh(A_sym)

        def expm_neg_A(t):
            E = (evecs * np.exp(-np.minimum(evals * t, 700.0))[None, :]) @ evecs.T
            return (E / sqK[:, None]) * sqK[None, :]

        I = np.eye(m)
        def res_tm(tm):
            E = expm_neg_A(tm)
            xm = np.linalg.solve(I - E * D[None, :], (I - E) @ x_eq)
            return tau_0 * tm + float(np.dot(ws, one_m_D * xm)) - zeta_tot * dtheta

        tm_hi = zeta_tot * dtheta / tau_0
        tm_lo = 1e-12 * tm_hi
        tm = tm_lo if res_tm(tm_lo) >= 0.0 else optimize.brentq(res_tm, tm_lo, tm_hi, xtol=1e-14, rtol=1e-13)
        w = dtheta / (tm + t_w)
        return w / (2.0 * math.pi), (zeta_B * w) / tau_0

    def sweep_dg2ch_det(kappa_h, kappa_sp, psi_deg, frac_rev, tau_0=1500.0, N_step=26, f0=f_0_CCW_RP, eps=0.05):
        scale = tau_0 / 1500.0
        z_grid = np.geomspace(1e-5 * scale, 2e2 * scale, 180)
        fs, ys = zip(*(solve_dg2ch_det(kappa_h, kappa_sp, psi_deg, frac_rev, z, tau_0, N_step, f0, eps) for z in z_grid))
        fs, ys = np.array(fs)[::-1], np.array(ys)[::-1]
        y190 = float(np.interp(f_K_RP, fs, ys))
        Pmax = float(np.max(ys * fs / f0))
        psi = math.radians(psi_deg)
        K1 = kappa_h * math.sin(psi)
        K2 = kappa_sp * math.cos(psi)
        inv_k = (frac_rev**2 / K1 if frac_rev > 0 and K1 > 0 else 0.0) + (
            (1.0 - frac_rev)**2 / K2 if frac_rev < 1 and K2 > 0 else 0.0
        )
        keff = 1.0 / inv_k if inv_k > 0 else np.inf
        Lam_eff = keff * (2.0 * math.pi / N_step) / tau_0
        return keff, Lam_eff, y190, Pmax

    print("2A. Exact deterministic-wait solution of Das & Ge's TWO-CHANNEL model (Eqs. 1-8):")
    print("    Effective 2-ch stiffness: 1/kappa_eff^2ch = w_rev^2/(k_h sin psi) + w_sp^2/(k_sp cos psi)")
    # Hill exponent bracket spanning DG21's CW (0.7 deg -> gamma=1.83) to CCW (85 deg -> gamma=3.34) at psi_max=90
    psi_hill_lo = 90.0 / (1.0 + (kappa_CCW / kh_crit_DG) ** 3.34)
    psi_hill_zhang_ccw = 90.0 / (1.0 + (kappa_CCW / kh_crit_DG) ** 2.0)
    psi_hill_hi = 90.0 / (1.0 + (kappa_CCW / kh_crit_DG) ** 1.83)
    print(f"    Hill eq. psi(Zhang CCW=3036.4, kh_sc=960) across gamma in [1.83, 3.34]: "
          f"psi in [{psi_hill_lo:.1f}, {psi_hill_hi:.1f}] deg (8.2 deg at gamma=2.0)")

    dg_det_cases = [
        ("DG21 pub CCW (kh=411, ksp=8220, psi=85, w_rev=0.915)",           kh_CCW_DG, ksp_CCW_DG, 85.0, 0.915, 1500.0),
        ("DG21 pub CW  (kh=13604, ksp=272082, psi=0.7, w_rev=0.03)",     kh_CW_DG,  ksp_CW_DG,   0.7, 0.030, 1500.0),
        ("DG21 pub CW  (kh=13604, ksp=272082, psi=0.7, w_rev=0.00)",     kh_CW_DG,  ksp_CW_DG,   0.7, 0.000, 1500.0),
        ("Zhang CCW + Block tors (kh=3036, ksp=400, psi=85, w=0.915)",   kappa_CCW, k_phi_lowtwist, 85.0, 0.915, 1500.0),
        ("Zhang CW  + Block tors (kh=6818, ksp=400, psi=0.7, w=0.03)",   kappa_CW,  k_phi_lowtwist,  0.7, 0.030, 1500.0),
        ("Zhang CW  + scaled tors est (kh=6818, ksp=898, psi=0.7)",      kappa_CW,  k_phi_CW_scaled, 0.7, 0.030, 1500.0),
        ("Zhang CW  + unmeas sweep ksp=3036 (psi=0.7, w=0.03)",          kappa_CW,  kappa_CCW,   0.7, 0.030, 1500.0),
        ("Zhang CW  + unmeas sweep ksp=6818 (psi=0.7, w=0.03)",          kappa_CW,  kappa_CW,    0.7, 0.030, 1500.0),
        ("Zhang CW  + unmeas sweep ksp=20000 (psi=0.7, w=0.03)",         kappa_CW,  20000.0,     0.7, 0.030, 1500.0),
        ("Zhang CW  + unmeas sweep ksp=50000 (psi=0.7, w=0.03)",         kappa_CW,  50000.0,     0.7, 0.030, 1500.0),
        ("Zhang CW  + unmeas sweep ksp=136364 [FM 20x] (psi=0.7)",       kappa_CW,  kappa_CW / lam_FM, 0.7, 0.030, 1500.0),
        ("Zhang CCW + FM 20x (kh=3036, ksp=60727, forced psi=85)",       kappa_CCW, kappa_CCW / lam_FM, 85.0, 0.915, 1500.0),
        ("Zhang CCW + FM 20x + Hill psi=8.2 deg (kh=3036 > 960)",        kappa_CCW, kappa_CCW / lam_FM, psi_hill_zhang_ccw, 0.050, 1500.0),
        ("Bead orbit kept CCW (kh=3036, ksp=400, psi=60, w=0.70)",       kappa_CCW, k_phi_lowtwist, 60.0, 0.700, 1500.0),
        ("Bead orbit kept CW  (kh=6818, ksp=898 est, psi=60, w=0.70)",   kappa_CW,  k_phi_CW_scaled, 60.0, 0.700, 1500.0),
        ("Bead orbit kept CW  (kh=6818, ksp=136364, psi=60, w=0.70)",    kappa_CW,  kappa_CW / lam_FM, 60.0, 0.700, 1500.0),
        ("Nord22 CCW dynamic stiff (kh=18182, ksp=400, psi=85)",         kappa_Nord22_CCW_hi, k_phi_lowtwist, 85.0, 0.915, 1500.0),
        ("Full filament CCW (kh=3036, ksp=400, psi=30, w=0.003)",        kappa_CCW, k_phi_lowtwist, 30.0, 0.003, 1500.0),
        ("Full filament CW  (kh=6818, ksp=898 est, psi=30, w=0.003)",    kappa_CW,  k_phi_CW_scaled, 30.0, 0.003, 1500.0),
        ("Single stator N_s=1 DG21 CCW (kh=411, ksp=8220, psi=85)",      kh_CCW_DG, ksp_CCW_DG, 85.0, 0.915, 150.0),
        ("Single stator N_s=1 Zhang CCW (kh=3036, ksp=400, psi=85)",     kappa_CCW, k_phi_lowtwist, 85.0, 0.915, 150.0),
    ]
    dg_det_map = {}
    for name, kh, ksp, psi_d, fr, t0_m in dg_det_cases:
        keff, Lam, y190, Pm = sweep_dg2ch_det(kh, ksp, psi_d, fr, tau_0=t0_m, N_step=26)
        dg_det_map[name] = (keff, Lam, y190, Pm)
        print(f"  {name:62s} | keff={keff:8.1f} (Lam={Lam:6.3f}) | y190={y190:.4f}, Pmax={Pm:.4f}")

    # Verify Hill collapse holds even at upper edge psi_hill_hi = 9.8 deg
    _, _, y_hill_hi, _ = sweep_dg2ch_det(kappa_CCW, kappa_CCW / lam_FM, psi_hill_hi, 0.060, tau_0=1500.0, N_step=26)
    assert y_hill_hi < 0.39

    y_dg_ccw_d = dg_det_map["DG21 pub CCW (kh=411, ksp=8220, psi=85, w_rev=0.915)"][2]
    y_dg_cw_d = dg_det_map["DG21 pub CW  (kh=13604, ksp=272082, psi=0.7, w_rev=0.03)"][2]
    y_zb_ccw_d = dg_det_map["Zhang CCW + Block tors (kh=3036, ksp=400, psi=85, w=0.915)"][2]
    y_zb_cw400_d = dg_det_map["Zhang CW  + Block tors (kh=6818, ksp=400, psi=0.7, w=0.03)"][2]
    y_zb_cw898_d = dg_det_map["Zhang CW  + scaled tors est (kh=6818, ksp=898, psi=0.7)"][2]
    assert y_dg_ccw_d > 0.89 and y_dg_cw_d < 0.35
    assert y_zb_cw400_d > y_zb_ccw_d and y_zb_cw898_d > y_zb_ccw_d
    assert dg_det_map["Nord22 CCW dynamic stiff (kh=18182, ksp=400, psi=85)"][2] < 0.51
    assert dg_det_map["Single stator N_s=1 Zhang CCW (kh=3036, ksp=400, psi=85)"][2] < 0.45
    print(f"  => DG21 pub 2-ch det ratio: {y_dg_ccw_d/y_dg_cw_d:.3f}x ({y_dg_ccw_d:.4f} -> {y_dg_cw_d:.4f})")
    print(f"  => Zhang+Block 2-ch det sign reversal: CCW={y_zb_ccw_d:.4f} < CW(400)={y_zb_cw400_d:.4f}, CW(898 est)={y_zb_cw898_d:.4f}")

    # 2B. Batched vectorized 3-coordinate Brownian Langevin of Das & Ge literal Eqs. (1)-(5)
    def run_dg2ch_batch(configs, tau_0=1500.0, N_step=26, f0=f_0_CCW_RP, eps=0.05,
                        T_meas=0.008, M=64, dt_scale=1.0, reciprocal_noise=False, seed=2026):
        rng = np.random.default_rng(seed)
        B = len(configs)
        dtheta = 2.0 * math.pi / N_step
        w0 = 2.0 * math.pi * f0
        k_w = w0 * (1.0 + eps) / dtheta
        zeta_M = eps * tau_0 / (w0 * (1.0 + eps))
        dt = dt_scale * min(0.025 / k_w, 0.06 * dtheta / (tau_0 / zeta_M))
        p_exit = 1.0 - math.exp(-k_w * dt)

        p11 = np.empty((B, 1)); p12 = np.empty((B, 1))
        p21 = np.empty((B, 1)); p22 = np.empty((B, 1))
        m0 = np.empty((B, 1)); m1 = np.empty((B, 1)); m2 = np.empty((B, 1))
        c00 = np.empty((B, 1)); c01 = np.empty((B, 1)); c02 = np.empty((B, 1))
        c10 = np.empty((B, 1)); c11 = np.empty((B, 1)); c12 = np.empty((B, 1))
        c20 = np.empty((B, 1)); c21 = np.empty((B, 1)); c22 = np.empty((B, 1))
        w1_z = np.empty((B, 1)); w2_z = np.empty((B, 1)); zm_z = np.empty((B, 1))
        e1w = np.empty((B, 1)); e2w = np.empty((B, 1))
        sig1w = np.empty((B, 1)); sig2w = np.empty((B, 1))
        K1_1d = np.empty(B); K2_1d = np.empty(B)
        x1 = np.empty((B, M)); x2 = np.empty((B, M))
        n_burn_arr = np.empty(B, dtype=int)
        zb_arr = np.empty(B)

        for b, (kh, ksp, psi_d, fr_raw, zb) in enumerate(configs):
            zb_arr[b] = zb
            cpsi = math.cos(math.radians(psi_d))
            fr = min(max(fr_raw, 1e-4), 1.0 - 1e-4)
            zeta_rev = fr * zb
            zeta_sp = (1.0 - fr) * zb / cpsi
            Phi, G_F, Chol, w1, w2, zeta_tot, K1, K2, r1, r2, _, _ = exact_2ch_step_stable(
                zeta_M, zeta_rev, zeta_sp, kh, ksp, psi_d, dt, kBT=kBT, reciprocal_noise=reciprocal_noise
            )
            p11[b, 0], p12[b, 0] = Phi[1, 1], Phi[1, 2]
            p21[b, 0], p22[b, 0] = Phi[2, 1], Phi[2, 2]
            m0[b, 0], m1[b, 0], m2[b, 0] = G_F[0] * tau_0, G_F[1] * tau_0, G_F[2] * tau_0
            c00[b, 0], c01[b, 0], c02[b, 0] = Chol[0, 0], Chol[0, 1], Chol[0, 2]
            c10[b, 0], c11[b, 0], c12[b, 0] = Chol[1, 0], Chol[1, 1], Chol[1, 2]
            c20[b, 0], c21[b, 0], c22[b, 0] = Chol[2, 0], Chol[2, 1], Chol[2, 2]
            w1_z[b, 0], w2_z[b, 0], zm_z[b, 0] = w1 / zeta_tot, w2 / zeta_tot, zeta_M / zeta_tot
            e1 = math.exp(-min(r1 * dt, 700.0))
            e2 = math.exp(-min(r2 * dt, 700.0))
            e1w[b, 0], e2w[b, 0] = e1, e2
            sig1w[b, 0] = math.sqrt((kBT / K1) * (1.0 - e1 * e1))
            sig2w[b, 0] = math.sqrt((kBT / (K2 if reciprocal_noise else ksp)) * (1.0 - e2 * e2))
            K1_1d[b], K2_1d[b] = K1, K2
            w_est = min(w0, tau_0 / (zb + zeta_M + tau_0 / w0))
            x1[b, :] = zeta_rev * w_est / K1
            x2[b, :] = zeta_sp * w_est / ksp
            tau_burn = max(3.5 * max(1.0 / r1, 1.0 / r2), 0.0035)
            n_burn_arr[b] = int(math.ceil(tau_burn / dt))

        n_burn = int(np.max(n_burn_arr))
        n_meas = int(math.ceil(T_meas / dt))
        n_half = n_meas // 2
        zm_broad = np.broadcast_to(zm_z, (B, M))

        th_M = np.zeros((B, M))
        Q = th_M - w1_z * x1 - w2_z * x2
        step_off = np.zeros((B, M))
        state = np.zeros((B, M), dtype=np.int8)

        Q_start = Q_mid = None
        sum_tm = np.zeros(B)
        sum_tk = np.zeros(B)

        for step in range(n_burn + n_meas):
            if step == n_burn:
                Q_start = Q.copy()
            elif step == n_burn + n_half:
                Q_mid = Q.copy()
            moving = (state == 0)
            n0 = rng.standard_normal((B, M))
            n1 = rng.standard_normal((B, M))
            n2 = rng.standard_normal((B, M))
            Q_act = Q + m0 + c00 * n0 + c01 * n1 + c02 * n2
            x1_act = p11 * x1 + p12 * x2 + m1 + c10 * n0 + c11 * n1 + c12 * n2
            x2_act = p21 * x1 + p22 * x2 + m2 + c20 * n0 + c21 * n1 + c22 * n2
            th_M_act = Q_act + w1_z * x1_act + w2_z * x2_act

            th_M_w = step_off + dtheta
            x1_w = x1 * e1w + sig1w * n1
            x2_w = x2 * e2w + sig2w * n2
            Q_w = th_M_w - w1_z * x1_w - w2_z * x2_w

            th_M = np.where(moving, th_M_act, th_M_w)
            x1 = np.where(moving, x1_act, x1_w)
            x2 = np.where(moving, x2_act, x2_w)
            Q = np.where(moving, Q_act, Q_w)

            below = moving & (th_M < step_off)
            if np.any(below):
                delta = step_off[below] - th_M[below]
                th_M[below] = step_off[below]
                x1[below] += delta
                x2[below] += delta
                Q[below] += zm_broad[below] * delta

            hit = moving & (th_M >= step_off + dtheta)
            if np.any(hit):
                delta = (step_off[hit] + dtheta) - th_M[hit]
                th_M[hit] = step_off[hit] + dtheta
                x1[hit] += delta
                x2[hit] += delta
                Q[hit] += zm_broad[hit] * delta
                state[hit] = 1

            exits = (state == 1) & (rng.random((B, M)) < p_exit)
            if np.any(exits):
                step_off[exits] += dtheta
                state[exits] = 0

            if step >= n_burn:
                sum_tm += K1_1d * np.mean(x1, axis=1)
                sum_tk += K2_1d * np.mean(x2, axis=1)

        f_arr = (Q - Q_start) / (n_meas * dt) / (2.0 * math.pi)
        w1_arr = (Q_mid - Q_start) / (n_half * dt) / (2.0 * math.pi)
        w2_arr = (Q - Q_mid) / ((n_meas - n_half) * dt) / (2.0 * math.pi)
        f_m = np.mean(f_arr, axis=1)
        f_se = np.std(f_arr, axis=1, ddof=1) / math.sqrt(M)
        w1_h = np.mean(w1_arr, axis=1)
        w2_h = np.mean(w2_arr, axis=1)
        se_diff = np.std(w1_arr - w2_arr, axis=1, ddof=1) / math.sqrt(M)
        for b in range(B):
            assert abs(w1_h[b] - w2_h[b]) < max(0.05 * max(f_m[b], 1.0), 3.5 * se_diff[b]), \
                f"Non-stationary b={b}: {w1_h[b]:.1f} vs {w2_h[b]:.1f}"
        y_m = (zb_arr * f_m * 2.0 * math.pi) / tau_0
        tm_m = (sum_tm / n_meas) / tau_0
        tk_m = (sum_tk / n_meas) / tau_0
        return f_m, f_se, y_m, tm_m, tk_m

    # FDT / thermal equipartition diagnostic (zero motor torque, F_r = 0)
    print("\n2B. Full 3-coordinate Brownian Langevin of Das & Ge literal TWO-CHANNEL Eqs. (1)-(5):", flush=True)
    _, _, _, _, _, zt_l, K1_l, K2_l, _, _, P_lit, D3_lit = exact_2ch_step_stable(
        0.04, 0.915 * 1.13, (0.085 * 1.13) / math.cos(math.radians(85.0)),
        kh_CCW_DG, ksp_CCW_DG, 85.0, 1e-6, kBT=kBT, reciprocal_noise=False
    )
    _, _, _, _, _, zt_r, K1_r, K2_r, _, _, P_rec, D3_rec = exact_2ch_step_stable(
        0.04, 0.915 * 1.13, (0.085 * 1.13) / math.cos(math.radians(85.0)),
        kh_CCW_DG, ksp_CCW_DG, 85.0, 1e-6, kBT=kBT, reciprocal_noise=True
    )
    print(f"  Zero-torque FDT check (psi=85 deg): literal DG21 Eqs. (1)-(5) has non-reciprocal T_eff,sp=T*cos(psi): "
          f"K1<x1^2>/kBT={K1_l*P_lit[0,0]/kBT:.3f}, K2<x2^2>/kBT={K2_l*P_lit[1,1]/kBT:.3f}, "
          f"D_Q/(2kBT/zt)={D3_lit[0,0]/(2*kBT/zt_l):.3f}")
    print(f"  Thermodynamically reciprocal 2-ch bath check (used in Sec. 3B): "
          f"K1<x1^2>/kBT={K1_r*P_rec[0,0]/kBT:.6f}, K2<x2^2>/kBT={K2_r*P_rec[1,1]/kBT:.6f}, "
          f"|<x1 x2>|={abs(P_rec[0,1]):.1e}, D_Q/(2kBT/zt)={D3_rec[0,0]/(2*kBT/zt_r):.6f}")
    assert abs(K1_r * P_rec[0, 0] / kBT - 1.0) < 1e-12
    assert abs(K2_r * P_rec[1, 1] / kBT - 1.0) < 1e-12
    assert abs(P_rec[0, 1]) < 1e-12
    assert abs(D3_rec[0, 0] / (2.0 * kBT / zt_r) - 1.0) < 1e-12

    xi_sweep_2ch = [0.005, 0.35, 0.65, 1.13, 2.50]
    dg_br_cases = [
        ("DG21 pub CCW (kh=411, ksp=8220, psi=85, w=0.915)",         kh_CCW_DG, ksp_CCW_DG, 85.0, 0.915),
        ("DG21 pub CW  (kh=13604, ksp=272082, psi=0.7, w=0.03)",   kh_CW_DG,  ksp_CW_DG,   0.7, 0.030),
        ("Zhang CCW + Block tors (kh=3036, ksp=400, psi=85)",      kappa_CCW, k_phi_lowtwist, 85.0, 0.915),
        ("Zhang CW  + Block tors (kh=6818, ksp=400, psi=0.7)",     kappa_CW,  k_phi_lowtwist,  0.7, 0.030),
        ("Zhang CW  + scaled tors est (kh=6818, ksp=898, psi=0.7)",kappa_CW,  k_phi_CW_scaled, 0.7, 0.030),
        ("Zhang CW  + unmeas ksp=50000 (psi=0.7, w=0.03)",         kappa_CW,  50000.0,     0.7, 0.030),
        ("Zhang CCW + FM 20x (kh=3036, ksp=60727, psi=85)",        kappa_CCW, kappa_CCW / lam_FM, 85.0, 0.915),
        ("Bead orbit kept CCW (kh=3036, ksp=400, psi=60, w=0.70)", kappa_CCW, k_phi_lowtwist, 60.0, 0.700),
        ("Bead orbit kept CW  (kh=6818, ksp=898 est, psi=60)",     kappa_CW,  k_phi_CW_scaled, 60.0, 0.700),
        ("Nord22 CCW dynamic stiff (kh=18182, ksp=400, psi=85)",   kappa_Nord22_CCW_hi, k_phi_lowtwist, 85.0, 0.915),
    ]
    dg_cfgs = [(kh, ksp, psi_d, fr, zb) for _, kh, ksp, psi_d, fr in dg_br_cases for zb in xi_sweep_2ch]
    f_all, fse_all, y_all, tm_all, tk_all = run_dg2ch_batch(dg_cfgs, T_meas=0.008, M=48, seed=2026)
    zb_2ch_arr = np.array(xi_sweep_2ch, dtype=float)

    dg_br_map = {}
    for i, (name, *_) in enumerate(dg_br_cases):
        sl = slice(5 * i, 5 * (i + 1))
        fs, fses, ys, tms, tks = f_all[sl], fse_all[sl], y_all[sl], tm_all[sl], tk_all[sl]
        y190, se190 = interp_y_with_se(f_K_RP, fs, ys, fses, zb_2ch_arr, 1500.0)
        tm190 = float(np.interp(f_K_RP, fs[::-1], tms[::-1]))
        tk190 = float(np.interp(f_K_RP, fs[::-1], tks[::-1]))
        assert abs((tm190 + tk190) - y190) < 0.015
        dg_br_map[name] = (float(fs[0]), y190, se190, tm190, tk190)
        print(f"  {name:57s} | f0={fs[0]:5.1f} | y190={y190:.3f}+/-{se190:.3f} | "
              f"@190Hz rev={tm190:.3f}, sp={tk190:.3f}", flush=True)

    # Timestep (dt/2) & reciprocity cross-check on headline DG21 CCW & CW knee loads
    _, fse_dt2, y_dt2, _, _ = run_dg2ch_batch(
        [(kh_CCW_DG, ksp_CCW_DG, 85.0, 0.915, 1.13), (kh_CW_DG, ksp_CW_DG, 0.7, 0.030, 0.65)],
        T_meas=0.008, M=48, dt_scale=0.5, reciprocal_noise=False, seed=2027
    )
    _, fse_rec, y_rec, _, _ = run_dg2ch_batch(
        [(kh_CCW_DG, ksp_CCW_DG, 85.0, 0.915, 1.13)],
        T_meas=0.008, M=48, dt_scale=1.0, reciprocal_noise=True, seed=2028
    )
    y_ref_ccw = float(y_all[3]); se_ref_ccw = float(1.13 * fse_all[3] * 2.0 * math.pi / 1500.0)
    y_ref_cw = float(y_all[7])
    se_dt2_ccw = float(1.13 * fse_dt2[0] * 2.0 * math.pi / 1500.0)
    se_rec_ccw = float(1.13 * fse_rec[0] * 2.0 * math.pi / 1500.0)
    print(f"  Convergence & reciprocity checks: DG21 CCW(zb=1.13) dt={y_ref_ccw:.4f}+/-{se_ref_ccw:.4f} vs "
          f"dt/2={y_dt2[0]:.4f}+/-{se_dt2_ccw:.4f} vs recip={y_rec[0]:.4f}+/-{se_rec_ccw:.4f}; "
          f"DG21 CW(zb=0.65) dt={y_ref_cw:.4f} vs dt/2={y_dt2[1]:.4f}")
    assert abs(y_ref_ccw - y_dt2[0]) < 0.025 and abs(y_ref_ccw - y_rec[0]) < 0.020
    assert abs(y_ref_cw - y_dt2[1]) < 0.025

    y_dg_ccw_b = dg_br_map["DG21 pub CCW (kh=411, ksp=8220, psi=85, w=0.915)"][1]
    y_dg_cw_b = dg_br_map["DG21 pub CW  (kh=13604, ksp=272082, psi=0.7, w=0.03)"][1]
    y_zb_ccw_b = dg_br_map["Zhang CCW + Block tors (kh=3036, ksp=400, psi=85)"][1]
    y_zb_cw400_b = dg_br_map["Zhang CW  + Block tors (kh=6818, ksp=400, psi=0.7)"][1]
    y_zb_cw898_b = dg_br_map["Zhang CW  + scaled tors est (kh=6818, ksp=898, psi=0.7)"][1]
    y_orb_ccw_b = dg_br_map["Bead orbit kept CCW (kh=3036, ksp=400, psi=60, w=0.70)"][1]
    y_orb_cw_b = dg_br_map["Bead orbit kept CW  (kh=6818, ksp=898 est, psi=60)"][1]
    assert y_dg_ccw_b > 0.85 and y_dg_cw_b < 0.37
    assert y_zb_cw400_b > y_zb_ccw_b and y_zb_cw898_b > y_zb_ccw_b
    assert dg_br_map["Nord22 CCW dynamic stiff (kh=18182, ksp=400, psi=85)"][1] < 0.51
    print(f"  => DG21 pub 2-ch Brownian ratio: {y_dg_ccw_b/y_dg_cw_b:.3f}x ({y_dg_ccw_b:.3f} -> {y_dg_cw_b:.3f})")
    print(f"  => Zhang+Block 2-ch Brownian sign reversal: CCW={y_zb_ccw_b:.3f} < CW(400)={y_zb_cw400_b:.3f}, CW(898 est)={y_zb_cw898_b:.3f}")
    print(f"  => Orbit-preserved 2-ch Brownian ratio (psi=60): {y_orb_ccw_b/y_orb_cw_b:.3f}x ({y_orb_ccw_b:.3f} -> {y_orb_cw_b:.3f})")

    # 2C. Single-channel reference & single-stator (N_s=1) stochastic Markov-waiting check
    def sim_stoch_wait_1ch(kappa, tau_0=1500.0, N_step=26, eps=0.05, n_steps=2000, seed=2026):
        dtheta = 2.0 * math.pi / N_step
        w0 = 2.0 * math.pi * f_0_CCW_RP
        t_w_mean = dtheta / (w0 * (1.0 + eps))
        xi_r = eps * tau_0 * t_w_mean / dtheta
        scale = tau_0 / 1500.0
        xi_grid = np.geomspace(1e-4 * scale, 25.0 * scale, 24)
        fs, ys = [], []
        for idx, xi_b in enumerate(xi_grid):
            if not np.isfinite(kappa):
                tm = (xi_r + xi_b) * dtheta / tau_0
                w = dtheta / (tm + t_w_mean)
                fs.append(w / (2.0 * math.pi)); ys.append((xi_b * w) / tau_0)
                continue
            rng = np.random.default_rng(seed + idx)
            x_eq = (tau_0 / kappa) * xi_b / (xi_r + xi_b)
            tau_f = xi_r * xi_b / (kappa * (xi_r + xi_b))
            tau_rel = xi_b / kappa
            x = x_eq * 0.8
            n_burn = 350
            tws = rng.exponential(t_w_mean, size=n_burn + n_steps)
            rhs_const = (xi_r + xi_b) * dtheta
            total_t = 0.0
            for i in range(n_burn + n_steps):
                tw = tws[i]
                x_min = x * math.exp(-min(tw / tau_rel, 700.0))
                lo, hi = 0.0, rhs_const / tau_0
                tm = 0.5 * hi
                for _ in range(25):
                    z = tm / tau_f
                    ez = math.exp(-z) if z < 700.0 else 0.0
                    F = tau_0 * tm + xi_b * (x_eq - x_min) * (1.0 - ez) - rhs_const
                    if F > 0.0:
                        hi = tm
                    else:
                        lo = tm
                    dF = tau_0 + (xi_b / tau_f) * (x_eq - x_min) * ez
                    tm_new = tm - F / dF
                    if not (lo < tm_new < hi):
                        tm_new = 0.5 * (lo + hi)
                    if abs(tm_new - tm) <= 1e-11 * max(tm, 1e-15):
                        tm = tm_new; break
                    tm = tm_new
                ez = math.exp(-tm / tau_f) if tm / tau_f < 700.0 else 0.0
                x = x_eq + (x_min - x_eq) * ez
                if i >= n_burn:
                    total_t += tw + tm
            w = (n_steps * dtheta) / total_t
            fs.append(w / (2.0 * math.pi)); ys.append((xi_b * w) / tau_0)
        fs, ys = np.array(fs)[::-1], np.array(ys)[::-1]
        return float(np.interp(f_K_RP, fs, ys)), float(np.max(ys * fs / f_0_CCW_RP))

    print("\n2C. Single-channel timescale-separation reference (stochastic wait, N_s=10 vs N_s=1):", flush=True)
    sw10, sw1 = {}, {}
    for kp in [k_phi_lowtwist, k_phi_CW_scaled, kappa_CCW, kappa_CW, ksp_CW_DG, np.inf]:
        y10, _ = sim_stoch_wait_1ch(kp, tau_0=1500.0, N_step=26)
        y1, _ = sim_stoch_wait_1ch(kp, tau_0=150.0, N_step=26)
        sw10[kp] = y10; sw1[kp] = y1
        Lam10 = kp * (2.0 * math.pi / 26) / 1500.0 if np.isfinite(kp) else np.inf
        Lam1 = kp * (2.0 * math.pi / 26) / 150.0 if np.isfinite(kp) else np.inf
        print(f"  kp={kp:8.1f} | N_s=10 (Lam={Lam10:6.3f}): y190={y10:.4f} | N_s=1 (Lam={Lam1:6.2f}): y190={y1:.4f}")
    R_1ch_tors = sw10[k_phi_lowtwist] / sw10[k_phi_CW_scaled]
    R_1ch_bend = sw10[kappa_CCW] / sw10[kappa_CW]
    assert sw1[kappa_CCW] < 0.42
    print(f"  1-ch stochastic-wait N_s=10 ratios: 400->898(est) = {R_1ch_tors:.3f}x ({100*(1/R_1ch_tors-1):+.1f}%), "
          f"3036->6818(bend) = {R_1ch_bend:.3f}x ({100*(1/R_1ch_bend-1):+.1f}%)")

    # ==========================================================================
    # SECTION 3: DUAL QUANTITATIVE ATTRIBUTION
    #   3A. EMPIRICAL CONDITIONAL REMAINDER FACTORIZATION (TRANSPARENT ACCOUNTING)
    #   3B. INDEPENDENT-SWITCHING UNIFIED MODEL (EXACT SHAPLEY ATTRIBUTION)
    # ==========================================================================
    section("3. DUAL QUANTITATIVE ATTRIBUTION (REMAINDER BOUNDS & UNIFIED SHAPLEY)")

    c_knee = tau_K_RP / u_K
    u_CW_naive = 1.0 / (c_knee + 1.0 / r0_exp)
    ratio_naive = u_K / u_CW_naive
    ln_R_obs = np.log(R_obs_RP)
    print(f"Observed RP437 knee ratio: R_obs = {R_obs_RP:.4f} (ln R_obs = {ln_R_obs:.4f}, R_obs - 1 = {R_obs_RP-1:.4f})")
    print(f"Same-bead frozen-N switching speed ratio at CCW knee load: S_obs = {ratio_naive:.4f}")

    print("\n3A. Empirical Conditional Remainder Factorization: R_obs = R_rem * R_cb * R_geom")
    print("    IMPORTANT: Under this assumed factorization and Wadhwa et al. (2021) catch-bond law,")
    print("    R_rem = y1_CCW / y1_CW is a REMAINDER combining the intrinsic rotor-stator cycle")
    print("    AND any dynamic hook-compliance factor R_comp (w_rem^(ln) = w_cycle^(ln) + w_comp^(ln)).")

    w_geom_max = np.log(R_geom_max) / ln_R_obs
    w_1ch_tors = np.log(R_1ch_tors) / ln_R_obs
    w_1ch_bend = np.log(R_1ch_bend) / ln_R_obs
    w_2ch_orb_br = np.log(y_orb_ccw_b / y_orb_cw_b) / ln_R_obs
    w_2ch_sw_br = np.log(y_zb_ccw_b / y_zb_cw898_b) / ln_R_obs
    print(f"\n  Reference standalone hook-compliance log-ratios (relative to ln R_obs = {ln_R_obs:.4f}):")
    print(f"    Max 0.356 um bead-orbit drag bias (R_geom <= 1.10):               {100*w_geom_max:+.1f}% (0% filaments/gold)")
    print(f"    1-ch Motor A scaled torsion (400->898 est, stoch wait):           {100*w_1ch_tors:+.1f}%")
    print(f"    1-ch Motor A direct bending (3036->6818, degrades CCW):           {100*w_1ch_bend:+.1f}%")
    print(f"    2-ch Das & Ge orbit-kept Brownian (3036/400 -> 6818/898, psi=60): {100*w_2ch_orb_br:+.1f}% (degrades CCW to {y_orb_ccw_b:.3f})")
    print(f"    2-ch Das & Ge bent->straight (3036/400 -> 6818/898, 85->0.7):     {100*w_2ch_sw_br:+.1f}% (WRONG SIGN!)")

    for label, R_geom in [("R_geom = 1.00 (no orbit-drag bias: filaments / gold / large beads)", 1.00),
                          ("R_geom = 1.10 (max 0.356 um bead orbit-drag upper bound)", 1.10)]:
        print(f"\n  Steady-state locked Fig. 1 inversion — {label}:")
        y_cw_eff = tau_CW_K_RP * R_geom
        for N_zero, N_stall in [(1.0, 10.0), (1.5, 10.0), (2.0, 9.5), (2.0, 10.5)]:
            K0 = (N_max - N_zero) / N_zero
            K1 = (N_max - N_stall) / N_stall
            a_cb = np.log(K0 / K1)
            def N_frac(y1):
                return (N_max / (1.0 + K0 * np.exp(-a_cb * y1))) / N_stall
            def inv_y1(y_obs):
                return optimize.brentq(lambda y1: y1 * N_frac(y1) - y_obs, 0.0, 1.0)
            y1_CCW = inv_y1(tau_K_RP)
            y1_CW = inv_y1(y_cw_eff)
            R_rem = y1_CCW / y1_CW
            R_cb = (tau_K_RP / y_cw_eff) / R_rem
            assert abs(R_rem * R_cb * R_geom - R_obs_RP) < 1e-10

            w_rem_ln = np.log(R_rem) / ln_R_obs
            w_cb_ln = np.log(R_cb) / ln_R_obs
            w_g_ln = np.log(R_geom) / ln_R_obs
            assert abs(w_rem_ln + w_cb_ln + w_g_ln - 1.0) < 1e-12

            exc_tot = R_obs_RP - 1.0
            exc_rem = (R_rem - 1.0) / exc_tot
            exc_cb_marg = (R_obs_RP - R_rem) / exc_tot
            exc_cb_solo = (R_cb - 1.0) / exc_tot
            exc_cross = ((R_rem - 1.0) * (R_cb - 1.0)) / exc_tot

            c_fr = y1_CCW / u_K
            u_cw_fr = optimize.brentq(
                lambda u: inv_y1(min(1.0, max(0.0, (1.0 - u / r0_exp) * R_geom))) - c_fr * u,
                1e-6, r0_exp - 1e-6
            )
            ratio_fr = u_K / u_cw_fr
            if R_geom == 1.0:
                print(f"    N(0)={N_zero:.1f}, N(st)={N_stall:4.1f}: R_rem={R_rem:.3f}, R_cb={R_cb:.3f} | "
                      f"ln-share: rem={100*w_rem_ln:.1f}%, cb={100*w_cb_ln:.1f}% | "
                      f"exc(R-1): rem={100*exc_rem:.1f}%, cb_marg={100*exc_cb_marg:.1f}% "
                      f"(solo {100*exc_cb_solo:.1f}% + cross {100*exc_cross:.1f}%) | "
                      f"frozen-N={ratio_fr:.3f} ({100*(ratio_fr/ratio_naive-1):+.1f}%)")
                assert 1.80 <= R_rem <= 2.15 and 0.50 <= w_rem_ln <= 0.66
            else:
                print(f"    N(0)={N_zero:.1f}, N(st)={N_stall:4.1f}: R_rem={R_rem:.3f}, R_cb={R_cb:.3f} | "
                      f"ln-share: rem={100*w_rem_ln:.1f}%, cb={100*w_cb_ln:.1f}%, geom={100*w_g_ln:.1f}%")
                assert 1.74 <= R_rem <= 2.02

    w_geom_speed = np.log(R_geom_max) / np.log(ratio_naive)
    S_cw_lin_factor = (R_geom_max * c_knee + 1.0 / r0_exp) / (c_knee + 1.0 / r0_exp)
    w_geom_speed_lin = np.log(S_cw_lin_factor) / np.log(ratio_naive)
    print(f"\n  Frozen-N switching (Fig. 2A, R_cb=1 -> w_cb=0%): S_obs = {ratio_naive:.3f}")
    print(f"    Max 0.356 um bead orbit-drag share of ln(S_obs): {100*w_geom_speed:.1f}% (conservative const-torque bound; "
          f"{100*w_geom_speed_lin:.1f}% with linear-CW torque recovery, factor {S_cw_lin_factor:.4f}x),")
    print(f"    leaving {100*(1-w_geom_speed):.1f}-100.0% ({100*(1-w_geom_speed_lin):.1f}-100.0% linear-CW) "
          f"as post-orbit-drag remainder (cycle + dynamic hook compliance).")

    # 3B. INDEPENDENT-SWITCHING UNIFIED MODEL (batched, FDT-exact, power-conserving, exact Shapley)
    print("\n3B. Independent-Switching Unified Model (Exact Shapley Attribution, Zero Remainder):", flush=True)
    print("    Thermodynamically reciprocal (FDT-exact) & power-conserving N_s-stator tug-of-war", flush=True)
    print("    + contact-gating + 2-channel flexible hook + Wadhwa et al. (2021) catch-bond", flush=True)

    def run_unified_batch(configs, N_s=10, tau_1_u=150.0, N_step=34,
                          k_s=4500.0, k1_rate=13500.0, xi_r1=0.0070,
                          tau_conf=2.5e-5, T_meas=0.0075, M=48, dt_scale=1.0, seed=2026):
        rng = np.random.default_rng(seed)
        B = len(configs)
        dtheta = 2.0 * math.pi / N_step
        tau_0 = N_s * tau_1_u
        xi_r = N_s * xi_r1
        inv_tau0 = 1.0 / tau_0

        dt = dt_scale * min(0.03 / k1_rate, 0.35 * xi_r1 / max(k_s, 1.0), 1.5e-6)
        for k2_0, c_fm, _, _ in configs:
            if k2_0 > 0.0:
                dt = min(dt, dt_scale * 0.03 / (k2_0 * math.exp(c_fm)))

        p11 = np.empty((B, 1)); p12 = np.empty((B, 1))
        p21 = np.empty((B, 1)); p22 = np.empty((B, 1))
        g0 = np.empty((B, 1)); g1f = np.empty((B, 1)); g2f = np.empty((B, 1))
        c00 = np.empty((B, 1)); c01 = np.empty((B, 1)); c02 = np.empty((B, 1))
        c10 = np.empty((B, 1)); c11 = np.empty((B, 1)); c12 = np.empty((B, 1))
        c20 = np.empty((B, 1)); c21 = np.empty((B, 1)); c22 = np.empty((B, 1))
        w1_z = np.empty((B, 1)); w2_z = np.empty((B, 1))
        K1_a = np.empty((B, 1)); K2_a = np.empty((B, 1))
        k2_arr = np.empty((B, 1)); cfm_arr = np.empty((B, 1))
        zb_arr = np.empty(B)
        x1 = np.empty((B, M)); x2 = np.empty((B, M)); y_filt = np.empty((B, M))
        n_burn_arr = np.empty(B, dtype=int)

        for b, (k2_0, c_fm, hook_cfg, zb) in enumerate(configs):
            zb_arr[b] = zb
            k2_arr[b, 0] = k2_0; cfm_arr[b, 0] = c_fm
            kh, ksp, psi_deg, fr_raw = hook_cfg
            fr = min(max(fr_raw, 1e-4), 1.0 - 1e-4)
            cpsi = math.cos(math.radians(psi_deg))
            zeta_rev = fr * zb
            zeta_sp = (1.0 - fr) * zb / cpsi
            Phi, G_F, Chol, w1, w2, zeta_tot, K1, K2, r1, r2, P_xx, D3 = exact_2ch_step_stable(
                xi_r, zeta_rev, zeta_sp, kh, ksp, psi_deg, dt, kBT=kBT, reciprocal_noise=True
            )
            # Assert exact zero-torque thermal equilibrium equipartition & Einstein relation
            assert abs(K1 * P_xx[0, 0] / kBT - 1.0) < 1e-11
            assert abs(K2 * P_xx[1, 1] / kBT - 1.0) < 1e-11
            assert abs(P_xx[0, 1]) < 1e-11
            assert abs(D3[0, 0] / (2.0 * kBT / zeta_tot) - 1.0) < 1e-11

            p11[b, 0], p12[b, 0] = Phi[1, 1], Phi[1, 2]
            p21[b, 0], p22[b, 0] = Phi[2, 1], Phi[2, 2]
            g0[b, 0], g1f[b, 0], g2f[b, 0] = G_F[0], G_F[1], G_F[2]
            c00[b, 0], c01[b, 0], c02[b, 0] = Chol[0, 0], Chol[0, 1], Chol[0, 2]
            c10[b, 0], c11[b, 0], c12[b, 0] = Chol[1, 0], Chol[1, 1], Chol[1, 2]
            c20[b, 0], c21[b, 0], c22[b, 0] = Chol[2, 0], Chol[2, 1], Chol[2, 2]
            w1_z[b, 0], w2_z[b, 0] = w1 / zeta_tot, w2 / zeta_tot
            K1_a[b, 0], K2_a[b, 0] = K1, K2
            w_est = min(2.0 * math.pi * f_0_CCW_RP, tau_0 / (zb + xi_r + 0.8))
            x1[b, :] = zeta_rev * w_est / K1
            x2[b, :] = zeta_sp * w_est / ksp
            y_filt[b, :] = min(1.0, (zb * w_est) * inv_tau0)
            tau_burn = max(3.5 * max(1.0 / r1, 1.0 / r2), 0.003)
            n_burn_arr[b] = int(math.ceil(tau_burn / dt))

        n_burn = int(np.max(n_burn_arr))
        n_meas = int(math.ceil(T_meas / dt))
        n_half = n_meas // 2
        alpha_f = 1.0 - math.exp(-dt / tau_conf)
        p1 = 1.0 - math.exp(-k1_rate * dt)
        has_k2 = bool(np.any(k2_arr > 0.0))

        theta_r = np.zeros((B, M))
        Q = theta_r - w1_z * x1 - w2_z * x2
        step_off = rng.uniform(-dtheta, 0.0, size=(B, M, N_s))
        st = np.zeros((B, M, N_s), dtype=np.int8)

        q_start = q_mid = None
        max_Fr_seen = 0.0
        sum_prot_steps = np.zeros(B)
        well_pos = np.empty((B, M, N_s))
        F_buf = np.empty((B, M, N_s))
        noise_buf = np.empty((3, B, M))

        for step in range(n_burn + n_meas):
            if step == n_burn:
                q_start = Q.copy()
            elif step == n_burn + n_half:
                q_mid = Q.copy()

            np.add(step_off, dtheta, out=well_pos)
            np.subtract(theta_r[:, :, None], well_pos, out=F_buf)
            F_buf *= -k_s
            np.clip(F_buf, -tau_1_u, tau_1_u, out=F_buf)
            F_buf[st != 2] = tau_1_u
            F_r = F_buf.sum(axis=2)
            if step >= n_burn:
                mf = float(F_r.max())
                if mf > max_Fr_seen:
                    max_Fr_seen = mf

            rng.standard_normal((3, B, M), out=noise_buf)
            n0, n1, n2 = noise_buf[0], noise_buf[1], noise_buf[2]
            Q += g0 * F_r + c00 * n0 + c01 * n1 + c02 * n2
            x1_new = p11 * x1 + p12 * x2 + g1f * F_r + c10 * n0 + c11 * n1 + c12 * n2
            x2_new = p21 * x1 + p22 * x2 + g2f * F_r + c20 * n0 + c21 * n1 + c22 * n2
            x1, x2 = x1_new, x2_new
            theta_r = Q + w1_z * x1 + w2_z * x2
            y_filt += alpha_f * ((K1_a * x1 + K2_a * x2) * inv_tau0 - y_filt)

            # Single uniform draw serves strictly disjoint pre-step states (st==0 gating vs st==2 exit)
            u_rand = rng.random((B, M, N_s))
            was_waiting = (st == 2)
            if has_k2:
                p2 = -np.expm1(-k2_arr * np.exp(cfm_arr * np.clip(y_filt, 0.0, 1.1)) * dt)
                st[(st == 0) & (u_rand < p2[:, :, None])] = 1

            hit = (~was_waiting) & (theta_r[:, :, None] >= well_pos)
            if np.any(hit):
                hit_post = hit & (st == 1)
                hit_pre = hit & (st == 0)
                if step >= n_burn:
                    sum_prot_steps += hit_post.sum(axis=(1, 2))
                step_off[hit_post] += dtheta
                st[hit_post] = 0
                st[hit_pre] = 2

            exits = was_waiting & (u_rand < p1)
            if np.any(exits):
                if step >= n_burn:
                    sum_prot_steps += exits.sum(axis=(1, 2))
                step_off[exits] += dtheta
                tr_broad = np.broadcast_to(theta_r[:, :, None], (B, M, N_s))
                behind = exits & (tr_broad - step_off > dtheta)
                if np.any(behind):
                    step_off[behind] += np.floor((tr_broad[behind] - step_off[behind]) / dtheta) * dtheta
                st[exits] = 0

        # Exact force & power conservation assertions:
        # instantaneous F_r <= tau_0, output power P_out <= tau_0 * omega and P_out <= P_prot,
        # and total drag power <= tau_0 * omega within finite-window thermal diffusion SE
        assert max_Fr_seen <= tau_0 + 1e-9
        f_arr = (Q - q_start) / (n_meas * dt) / (2.0 * math.pi)
        w1_arr = (q_mid - q_start) / (n_half * dt) / (2.0 * math.pi)
        w2_arr = (Q - q_mid) / ((n_meas - n_half) * dt) / (2.0 * math.pi)
        f_m = np.mean(f_arr, axis=1)
        f_se = np.std(f_arr, axis=1, ddof=1) / math.sqrt(M)
        w1_h = np.mean(w1_arr, axis=1)
        w2_h = np.mean(w2_arr, axis=1)
        se_diff = np.std(w1_arr - w2_arr, axis=1, ddof=1) / math.sqrt(M)
        for b in range(B):
            assert abs(w1_h[b] - w2_h[b]) < max(0.05 * max(f_m[b], 1.0), 3.5 * se_diff[b]), \
                f"Non-stationary b={b}: {w1_h[b]:.1f} vs {w2_h[b]:.1f}"
        w_m = f_m * 2.0 * math.pi
        w_se = f_se * 2.0 * math.pi
        y_m = (zb_arr * w_m) * inv_tau0
        y_se = (zb_arr * w_se) * inv_tau0
        P_out = zb_arr * w_m * w_m
        P_tot_drag = (zb_arr + xi_r) * w_m * w_m
        P_pmf_max = tau_0 * w_m
        P_prot = (sum_prot_steps / (M * n_meas * dt)) * (tau_1_u * dtheta)
        assert np.all(P_out <= P_pmf_max + 1e-9)
        assert np.all(P_tot_drag <= P_pmf_max + 3.5 * (zb_arr + xi_r) * w_m * w_se + 1e-9)
        assert np.all(P_out <= P_prot * 1.02)
        return f_m, f_se, y_m, y_se

    H_orb_CCW = (kappa_CCW, k_phi_lowtwist, 60.0, 0.70)
    H_orb_CW  = (kappa_CW,  k_phi_CW_scaled, 60.0, 0.70)
    H_sw_CCW  = (kappa_CCW, k_phi_lowtwist, 85.0, 0.915)
    H_sw_CW   = (kappa_CW,  k_phi_CW_scaled, 0.7,  0.030)
    H_dg_CCW  = (kh_CCW_DG, ksp_CCW_DG,     85.0, 0.915)
    H_dg_CW   = (kh_CW_DG,  ksp_CW_DG,       0.7,  0.030)

    # Regime U1: Frozen-N (N_s=10 fixed, k2_CW=0, k2_CCW=1800, c=2.60, k1=13500)
    print("\n  Regime U1 (Frozen-N, N_s=10 fixed; k1=13500, k2_CW=0, k2_CCW=1800, c=2.60):", flush=True)
    xi_sw_10 = [0.002, 0.30, 0.65, 1.10, 1.90]
    zb_10_arr = np.array(xi_sw_10, dtype=float)
    u1_pairs = [
        ("Pair 1: Orbit-preserved 2-ch (Zhang bend + Block/scaled tors est, psi=60)", H_orb_CW, H_orb_CCW),
        ("Pair 2: Bent->straight 2-ch (Zhang bend + Block/scaled tors est, 85->0.7)", H_sw_CW,  H_sw_CCW),
        ("Pair 3: Das & Ge 2021 662x 2-ch hook (411/8.2k -> 13.6k/272k)",             H_dg_CW,  H_dg_CCW),
    ]
    u1_ref_vals = {}
    for pname, H_cw, H_ccw in u1_pairs:
        print(f"    {pname}:", flush=True)
        pair_cfgs = [
            (k2v, 2.60, hcfg, zb)
            for k2v in [0.0, 1800.0]
            for hcfg in [H_cw, H_ccw]
            for zb in xi_sw_10
        ]
        fm, fse, ym, yse = run_unified_batch(pair_cfgs, N_s=10, k1_rate=13500.0, T_meas=0.0085, M=36, seed=2026)
        L2 = {}
        idx = 0
        for ci, c_lbl in enumerate(["CW", "CCW"]):
            for hi, h_lbl in enumerate(["CW", "CCW"]):
                sl = slice(5 * idx, 5 * (idx + 1))
                fs, fses, ys = fm[sl], fse[sl], ym[sl]
                mon = all(fs[j] > fs[j + 1] for j in range(len(fs) - 1))
                y190, se190 = interp_y_with_se(f_K_RP, fs, ys, fses, zb_10_arr, 1500.0)
                L2[(ci, hi)] = math.log(y190)
                if pname.startswith("Pair 1") and ci == hi:
                    k_pt = 1 if ci == 0 else 3
                    u1_ref_vals[c_lbl] = (float(ys[k_pt]), float(yse[sl][k_pt]))
                print(f"      (C={c_lbl:3s}, H={h_lbl:3s}): f0={fs[0]:5.1f} Hz, "
                      f"y(190Hz)={y190:.4f}+/-{se190:.4f}, mon={mon}", flush=True)
                assert mon
                idx += 1
        phi2, dL2 = shapley_values_binary(L2, ["Cycle", "Hook_comp"])
        inter2 = L2[(1, 1)] - L2[(1, 0)] - L2[(0, 1)] + L2[(0, 0)]
        R_u1 = math.exp(dL2)
        print(f"      Shapley 2-factor (R_geom=1.00): R_tot={R_u1:.3f} (ln={dL2:.4f}) | "
              f"Cycle={100*phi2['Cycle']/dL2:+.1f}%, Hook_comp={100*phi2['Hook_comp']/dL2:+.1f}% "
              f"(Inter={100*inter2/dL2:+.1f}%)", flush=True)
        L3g = {}
        for (ci, hi), lv in L2.items():
            L3g[(ci, hi, 0)] = lv - math.log(R_geom_max)
            L3g[(ci, hi, 1)] = lv
        phi3g, dL3g = shapley_values_binary(L3g, ["Cycle", "Hook_comp", "Hook_geom"])
        print(f"      Shapley 3-factor (R_geom=1.10): R_tot={math.exp(dL3g):.3f} | "
              f"Cycle={100*phi3g['Cycle']/dL3g:+.1f}%, Hook_comp={100*phi3g['Hook_comp']/dL3g:+.1f}%, "
              f"Hook_geom={100*phi3g['Hook_geom']/dL3g:+.1f}%", flush=True)
        if pname.startswith("Pair 1"):
            assert 2.95 <= R_u1 <= 3.45 and phi2["Cycle"] / dL2 > 0.90

    # dt/2 convergence check on U1 Pair 1 (CW knee zb=0.30 and CCW knee zb=1.10)
    _, _, ym_u1_dt2, yse_u1_dt2 = run_unified_batch(
        [(0.0, 2.60, H_orb_CW, 0.30), (1800.0, 2.60, H_orb_CCW, 1.10)],
        N_s=10, k1_rate=13500.0, T_meas=0.0085, M=36, dt_scale=0.5, seed=2027
    )
    print(f"    U1 dt/2 convergence check: CW(zb=0.30) dt={u1_ref_vals['CW'][0]:.4f}+/-{u1_ref_vals['CW'][1]:.4f} vs "
          f"dt/2={ym_u1_dt2[0]:.4f}+/-{yse_u1_dt2[0]:.4f} | "
          f"CCW(zb=1.10) dt={u1_ref_vals['CCW'][0]:.4f}+/-{u1_ref_vals['CCW'][1]:.4f} vs "
          f"dt/2={ym_u1_dt2[1]:.4f}+/-{yse_u1_dt2[1]:.4f}")
    assert abs(u1_ref_vals["CW"][0] - ym_u1_dt2[0]) < 0.012
    assert abs(u1_ref_vals["CCW"][0] - ym_u1_dt2[1]) < 0.015

    # Regime U2: Full Steady-State Catch-Bond Equilibration (Wadhwa 2021, N0=1.5, N_stall=10.0)
    # Simulates N_s in {5, 6, 10} so self-consistent N_ss (~5.7 in CW, ~9.6 in CCW) is STRICTLY
    # bracketed with zero extrapolation, and BOTH 3-factor and Causal 2-factor share IDENTICAL endpoints.
    print("\n  Regime U2 (Full Steady-State Catch-Bond, Wadhwa 2021 N0=1.5, N_stall=10.0):", flush=True)
    print("    Parameters: k1=12450, k2_CW=1080 (weak CW gating), k2_CCW=2450, c=2.45; Pair 1 2-ch hook", flush=True)
    K0_u2 = (N_max - 1.5) / 1.5
    K1_u2 = (N_max - 10.0) / 10.0
    a_cb_u2 = math.log(K0_u2 / K1_u2)
    def N_ss_u2(y1):
        return N_max / (1.0 + K0_u2 * math.exp(-a_cb_u2 * y1))

    ns_grid = [5, 6, 10]
    y1_grid = {}
    for ns_int in ns_grid:
        scale = ns_int / 10.0
        xi_sw_ns = [0.002 * scale, 0.30 * scale, 0.65 * scale, 1.10 * scale, 1.90 * scale]
        zb_ns_arr = np.array(xi_sw_ns, dtype=float)
        u2_cfgs = [
            (k2v, 2.45, hcfg, zb)
            for k2v in [1080.0, 2450.0]
            for hcfg in [H_orb_CW, H_orb_CCW]
            for zb in xi_sw_ns
        ]
        fm, fse, ym, _ = run_unified_batch(u2_cfgs, N_s=ns_int, k1_rate=12450.0, T_meas=0.0085, M=36, seed=2026)
        idx = 0
        for ci, c_lbl in enumerate(["CW", "CCW"]):
            for hi, h_lbl in enumerate(["CW", "CCW"]):
                sl = slice(5 * idx, 5 * (idx + 1))
                fs, fses, ys = fm[sl], fse[sl], ym[sl]
                mon = all(fs[j] > fs[j + 1] for j in range(len(fs) - 1))
                y1_val, se_val = interp_y_with_se(f_K_RP, fs, ys, fses, zb_ns_arr, ns_int * 150.0)
                y1_grid[(ci, hi, ns_int)] = (float(fs[0]), y1_val, se_val, mon)
                assert mon
                idx += 1

    for ci, c_lbl in enumerate(["CW", "CCW"]):
        for hi, h_lbl in enumerate(["CW", "CCW"]):
            f5, y5, s5, _ = y1_grid[(ci, hi, 5)]
            f6, y6, s6, _ = y1_grid[(ci, hi, 6)]
            f10, y10, s10, _ = y1_grid[(ci, hi, 10)]
            print(f"      (C={c_lbl:3s}, H={h_lbl:3s}): N_s=5 y1={y5:.4f}+/-{s5:.4f} (f0={f5:5.1f}) | "
                  f"N_s=6 y1={y6:.4f}+/-{s6:.4f} (f0={f6:5.1f}) | "
                  f"N_s=10 y1={y10:.4f}+/-{s10:.4f} (f0={f10:5.1f}), mon=True", flush=True)

    def y1_of_N(ci, hi, n):
        return float(np.interp(n, [5.0, 6.0, 10.0],
                               [y1_grid[(ci, hi, 5)][1], y1_grid[(ci, hi, 6)][1], y1_grid[(ci, hi, 10)][1]]))

    # Solve exact self-consistent catch-bond fixed point at every (C, H) corner (strictly inside [5, 10])
    eq_u2 = {}
    for ci in (0, 1):
        for hi in (0, 1):
            n_eq = optimize.brentq(lambda n: n - N_ss_u2(y1_of_N(ci, hi, n)), 5.0, 10.0)
            y1_eq = y1_of_N(ci, hi, n_eq)
            eq_u2[(ci, hi)] = (n_eq, y1_eq, y1_eq * (n_eq / 10.0))

    N_cw_ss, y1_cw_eq, yobs_cw_u2 = eq_u2[(0, 0)]
    N_ccw_ss, y1_ccw_eq, yobs_ccw_u2 = eq_u2[(1, 1)]
    R_u2_obs = yobs_ccw_u2 / yobs_cw_u2
    print(f"    Self-consistent U2 endpoints (strictly interpolated in N_s in [5, 10]):")
    print(f"      CW:  y1={y1_cw_eq:.4f} -> N_ss={N_cw_ss:.2f}, y_obs={yobs_cw_u2:.4f} | "
          f"CCW: y1={y1_ccw_eq:.4f} -> N_ss={N_ccw_ss:.2f}, y_obs={yobs_ccw_u2:.4f} | R_obs={R_u2_obs:.3f}")
    assert 5.0 < N_cw_ss < 7.0 and 8.0 < N_ccw_ss < 10.0
    assert 2.85 <= R_u2_obs <= 3.55

    L_u2_3 = {}
    for ci in (0, 1):
        for hi in (0, 1):
            for ni, n_occ in enumerate([N_cw_ss, N_ccw_ss]):
                L_u2_3[(ci, hi, ni)] = math.log(y1_of_N(ci, hi, n_occ) * (n_occ / 10.0))
    phi_u2_3, dL_u2_3 = shapley_values_binary(L_u2_3, ["Cycle", "Hook_comp", "CatchBond"])
    print(f"    Shapley 3-factor (R_geom=1.00, ZERO remainder): R_tot={math.exp(dL_u2_3):.3f} (ln={dL_u2_3:.4f})")
    print(f"      Cycle={100*phi_u2_3['Cycle']/dL_u2_3:+.1f}%, Hook_comp={100*phi_u2_3['Hook_comp']/dL_u2_3:+.1f}%, "
          f"CatchBond={100*phi_u2_3['CatchBond']/dL_u2_3:+.1f}% (sum=100.0%)")

    L_u2_4 = {}
    for (ci, hi, ni), lv in L_u2_3.items():
        L_u2_4[(ci, hi, ni, 0)] = lv - math.log(R_geom_max)
        L_u2_4[(ci, hi, ni, 1)] = lv
    phi_u2_4, dL_u2_4 = shapley_values_binary(L_u2_4, ["Cycle", "Hook_comp", "CatchBond", "Hook_geom"])
    print(f"    Shapley 4-factor (R_geom=1.10, ZERO remainder): R_tot={math.exp(dL_u2_4):.3f}")
    print(f"      Cycle={100*phi_u2_4['Cycle']/dL_u2_4:+.1f}%, Hook_comp={100*phi_u2_4['Hook_comp']/dL_u2_4:+.1f}%, "
          f"CatchBond={100*phi_u2_4['CatchBond']/dL_u2_4:+.1f}%, Hook_geom={100*phi_u2_4['Hook_geom']/dL_u2_4:+.1f}%")

    L_u2_causal = {(ci, hi): math.log(eq_u2[(ci, hi)][2]) for ci in (0, 1) for hi in (0, 1)}
    phi_u2_c, dL_u2_c = shapley_values_binary(L_u2_causal, ["Cycle_causal", "Hook_comp_causal"])
    assert abs(dL_u2_c - dL_u2_3) < 1e-12
    print(f"    Causal 2-factor Shapley (exact same self-consistent endpoints, R_tot={math.exp(dL_u2_c):.3f}, R_geom=1.00): "
          f"Cycle(+downstream CB)={100*phi_u2_c['Cycle_causal']/dL_u2_c:+.1f}%, "
          f"Hook_comp(+downstream CB)={100*phi_u2_c['Hook_comp_causal']/dL_u2_c:+.1f}%")

    # ==========================================================================
    # SECTION 4: C34 STRUCTURAL AUDIT & TWO-CHANNEL DIFFUSIVE ION GATING (u_K=2/3)
    # ==========================================================================
    section("4. C34 STRUCTURAL AUDIT & TWO-CHANNEL DIFFUSIVE ION GATING (u_K = 2/3)")

    alpha_26 = 5.0 / 26.0
    alpha_34 = 5.0 / 34.0
    gamma_26_hosu = (1.0 / alpha_26) / r_hosu_mean
    gamma_26_zhu = (1.0 / alpha_26) / 6.20
    gamma_34_raw = (1.0 / alpha_34) / r_hosu_mean
    delta_ln_R = np.log((alpha_34 / alpha_26) ** 2)
    z_zero_slip = (1.0 / alpha_34 - r_hosu_mean) / r_hosu_sd
    print(f"Gear-ratio audit (Hosu et al. 2025 full text: {r_hosu_mean:.2f} +/- {r_hosu_sd:.2f} SD, n=36; "
          f"Zhu et al. rounded 6.2 +/- 0.5):")
    print(f"  C26 (arXiv:2604.00470): 1/alpha=5.20 -> gamma_26={gamma_26_hosu:.4f} (at 6.2: {gamma_26_zhu:.4f})")
    print(f"  C34 (Johnson 2024 / Hosu 2025): 1/alpha=6.80 -> raw gamma_34={gamma_34_raw:.4f} (capped <=1.00)")
    print(f"    Zero-slip (r=6.80) is +{z_zero_slip:.2f} SD above 6.22 (+{(6.80-6.20)/0.50:.2f} SD above 6.20)")
    print(f"    Drag-ratio log shift ln((alpha_34/alpha_26)^2) = {delta_ln_R:+.4f} kBT")
    for k_sd in [2.0, 3.0]:
        r_hi = r_hosu_mean + k_sd * r_hosu_sd
        g_lo = 6.80 / r_hi
        dDh = delta_ln_R + np.log((g_lo / (1.0 - g_lo)) / (gamma_26_hosu / (1.0 - gamma_26_hosu)))
        print(f"    At +{k_sd:.0f} SD (r={r_hi:.2f}): gamma_34 >= {g_lo:.4f}, Dh_34 - Dh_26 = {dDh:+.2f} kBT")
    print(f"  C-ring contraction (Johnson 2024): D_CW/D_CCW = {D_CW_A}/{D_CCW_A} = {D_CW_A/D_CCW_A:.4f}")
    print(f"    Friction-wheel gear predicts f_0,CW/f_0,CCW = {D_CCW_A/D_CW_A:.4f} (vs obs {r0_exp:.4f}, opposite sign!)")
    assert gamma_34_raw > 1.0 and D_CCW_A / D_CW_A > 1.04

    def survival_diffusive(s, g2, Pe_f):
        if g2 == 0.0:
            return 1.0
        if not np.isfinite(Pe_f):
            return float(np.exp(-g2 * s))
        Delta = np.sqrt(1.0 + 4.0 * g2 * s / Pe_f)
        exponent = -2.0 * g2 * s / (1.0 + Delta)
        return float(2.0 * Delta * np.exp(exponent) / ((Delta + 1.0) + (Delta - 1.0) * np.exp(-Pe_f * Delta)))

    def beta_Pe(Pe_f):
        return 1.0 if not np.isfinite(Pe_f) else float(1.0 - (1.0 - np.exp(-Pe_f)) / Pe_f)

    def solve_P0_fv(s, g2, Pe_f, N=400):
        h = 1.0 / N
        v = 1.0 / s
        D = 1.0 / (Pe_f * s)
        def B(z):
            return (1.0 - 0.5 * z + z * z / 12.0) if abs(z) < 1e-8 else z / np.expm1(z)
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
    ratio_conv = errs_N[-2] / errs_N[-1]
    print(f"  Grid-doubling error reduction factor (800->1600): {ratio_conv:.3f} (O(h^2) -> 4.0)")
    assert errs_N[-1] < 2e-5 and ratio_conv > 3.9

    s_grid = np.geomspace(1.0, 1e4, 4000)
    print("\nSingle-channel uniform gating (k_w = k_g) counter-example at u_K = 2/3:")
    for g in [0.05, 0.50, 5.00]:
        T = s_grid + np.exp(-g * s_grid) / g
        w = 1.0 / T
        y = (s_grid - 1.0) / T
        u = w / w[0]
        y_K_sc = float(np.interp(u_K, u[::-1], y[::-1]))
        print(f"  g={g:4.2f}: w0/w_free={w[0]:.4f}, y(u_K=2/3)={y_K_sc:.4f}, P_max={np.max(y*u):.4f}")

    print("\nTwo-channel monotonicity-Pareto ceiling at r_0 = 265/285 and u_K = 190/285 = 2/3:")
    for Pe_f in [6.74, 8.82, 11.70, np.inf]:
        b = beta_Pe(Pe_f)
        def dS_ds_1(g2):
            eps = 1e-6
            return (survival_diffusive(1.0 + eps, g2, Pe_f) - survival_diffusive(1.0 - eps, g2, Pe_f)) / (2.0 * eps)
        def g1_crit_fn(g2):
            return -dS_ds_1(g2) / b
        def r0_on_bd(g2):
            g1 = g1_crit_fn(g2)
            return (b + survival_diffusive(1.0, g2, Pe_f) / g1) / (b + 1.0 / g1)
        g2_star = optimize.brentq(lambda g2: r0_on_bd(g2) - r0_exp, 1e-4, 0.8)
        g1_star = g1_crit_fn(g2_star)

        S_ccw = np.array([survival_diffusive(s, g2_star, Pe_f) for s in s_grid])
        T_ccw = s_grid * b + S_ccw / g1_star
        w_ccw = 1.0 / T_ccw
        y_ccw = (s_grid - 1.0) * b / T_ccw
        u_ccw = w_ccw / w_ccw[0]
        assert np.all(np.diff(w_ccw) <= 1e-11)

        T0_ccw = b + survival_diffusive(1.0, g2_star, Pe_f) / g1_star
        s_K = optimize.brentq(
            lambda s: (T0_ccw / (s * b + survival_diffusive(s, g2_star, Pe_f) / g1_star)) - u_K,
            1.0, 1e4
        )
        y_K_val = (s_K - 1.0) * b / (s_K * b + survival_diffusive(s_K, g2_star, Pe_f) / g1_star)
        P_max = float(np.max(y_ccw * u_ccw))
        area = float(-np.trapezoid(y_ccw, u_ccw))
        phi_m = b / T0_ccw
        u_cw_sw = 1.0 / (y_K_val / u_K + 1.0 / r0_exp)
        print(f"  Pe_f={Pe_f:6.2f}: g1*={g1_star:.5f}, g2*={g2_star:.5f}, phi_m={phi_m:.4f} | "
              f"y_CCW(2/3)={y_K_val:.4f}, P_max={P_max:.4f}, area={area:.4f}, switch={u_K/u_cw_sw:.3f}x")
        if not np.isfinite(Pe_f):
            assert abs(P_max - 0.5196) < 5e-4 and abs(y_K_val - 0.7751) < 3e-4

    g2_off = 0.0850
    g1_off = (r0_exp - np.exp(-g2_off)) / (1.0 - r0_exp)
    T_off = s_grid + np.exp(-g2_off * s_grid) / g1_off
    u_off = T_off[0] / T_off
    y_off = (s_grid - 1.0) / T_off
    y_K_off = float(np.interp(u_K, u_off[::-1], y_off[::-1]))
    print(f"  Fine-tuning check (+8.6% above g2*: g2={g2_off:.4f}, g1={g1_off:.4f}): "
          f"y_CCW(2/3)={y_K_off:.4f}, P_max={np.max(y_off*u_off):.4f} (plateau collapses!)")
    assert np.max(y_off * u_off) < 0.39

    def S_erl2(s, lam):
        return (1.0 + lam * s) * math.exp(-lam * s)
    lam2_lo = optimize.brentq(lambda l: S_erl2(1.0, l) - r0_exp, 1e-5, 10.0)
    lam2_crit = optimize.brentq(
        lambda l: (r0_exp - S_erl2(1.0, l)) / (1.0 - r0_exp) - (l ** 2) * max(1.0, 1.0 / l) * math.exp(-max(l, 1.0)),
        lam2_lo + 1e-6, 10.0
    )
    g1_erl2 = (r0_exp - S_erl2(1.0, lam2_crit)) / (1.0 - r0_exp)
    T_e2 = s_grid + np.array([S_erl2(s, lam2_crit) for s in s_grid]) / g1_erl2
    u_e2 = T_e2[0] / T_e2
    y_e2 = (s_grid - 1.0) / T_e2
    assert np.all(np.diff(1.0 / T_e2) <= 1e-11)
    y_K_e2 = float(np.interp(u_K, u_e2[::-1], y_e2[::-1]))
    print(f"  Erlang-2 (m=2): lam*={lam2_crit:.4f}, g1*={g1_erl2:.4f} -> "
          f"y_CCW(2/3)={y_K_e2:.4f}, P_max={np.max(y_e2*u_e2):.4f}")
    assert y_K_e2 > 0.84 and np.max(y_e2 * u_e2) > 0.59

    g1_fm, c_fm = 0.12, 1.0
    g2_fm0 = -np.log(r0_exp - g1_fm * (1.0 - r0_exp))
    y_fm = np.zeros_like(s_grid)
    w_fm = np.zeros_like(s_grid)
    for i, s in enumerate(s_grid):
        ys = 0.0 if s == 1.0 else optimize.brentq(
            lambda y: y - (s - 1.0) / (s + np.exp(-g2_fm0 * np.exp(c_fm * y) * s) / g1_fm), 0.0, 1.0
        )
        y_fm[i] = ys
        w_fm[i] = 1.0 / (s + np.exp(-g2_fm0 * np.exp(c_fm * ys) * s) / g1_fm)
    assert np.all(np.diff(w_fm) <= 1e-11)
    u_fm = w_fm / w_fm[0]
    y_K_fm = float(np.interp(u_K, u_fm[::-1], y_fm[::-1]))
    print(f"  Force-modulated (g1={g1_fm:.2f}, g2_0={g2_fm0:.4f}, c={c_fm:.1f}): "
          f"mon=True -> y_CCW(2/3)={y_K_fm:.4f}, P_max={np.max(y_fm*u_fm):.4f}")
    assert y_K_fm > 0.86 and np.max(y_fm * u_fm) > 0.60

    # ==========================================================================
    # SECTION 5: FALSIFIABLE D2O SOLVENT-ISOTOPE DISCRIMINATOR (u_K = 2/3)
    # ==========================================================================
    section("5. ASYMMETRIC D2O SOLVENT-ISOTOPE DISCRIMINATOR (CW vs CCW, u_K = 2/3)")
    print(f"Anchored to Yuan & Berg (2010) Biophys J 98:2121-2126: w0(H2O)/w0(D2O) = {iso_ratio_obs:.2f} +/- 0.14")
    print(f"Solvent viscosity ratio eta(D2O)/eta(H2O) = {eta_D2O_ratio:.2f} at 23 C; "
          f"Yuan (2010) Fig. 1 plateau slope phi_m = (1-0.90)/(2/3) = {(1-tau_K_RP)/u_K:.3f}")
    for phi_m in [0.0726, 0.10, 0.15, 0.18]:
        KIE = (iso_ratio_obs - phi_m * eta_D2O_ratio) / (1.0 - phi_m)
        y_ccw_H = 1.0 - phi_m * 0.50
        y_ccw_D = 1.0 - eta_D2O_ratio * phi_m * 0.50
        drop_ccw = 100.0 * (1.0 - y_ccw_D / y_ccw_H)
        drop_cw_eq = 100.0 * (1.0 - (1.0 - iso_ratio_obs * 0.50) / 0.50)
        drop_cw_rp = 100.0 * (1.0 - (1.0 - iso_ratio_obs * 0.50 / r0_exp) / (1.0 - 0.50 / r0_exp))
        f_b_H = (1.0 - phi_m * u_K) / u_K
        slow_ccw_bead = (eta_D2O_ratio * f_b_H + eta_D2O_ratio * phi_m) / (f_b_H + phi_m)
        slow_cw_bead = (eta_D2O_ratio * f_b_H + iso_ratio_obs / r0_exp) / (f_b_H + 1.0 / r0_exp)
        print(f"  phi_m={phi_m:.4f} -> KIE={KIE:.3f} | fixed 0.5w0: CCW={drop_ccw:.2f}%, "
              f"CW(0.5w0_CW)={drop_cw_eq:.1f}% ({drop_cw_eq/drop_ccw:.1f}x), "
              f"CW(0.5w0_CCW,RP)={drop_cw_rp:.1f}% | knee bead (u_K=2/3): "
              f"CCW={slow_ccw_bead:.3f}x, CW={slow_cw_bead:.3f}x")
        assert drop_cw_eq / drop_ccw > 20.0
        assert abs(slow_ccw_bead - eta_D2O_ratio) < 1e-12
        assert slow_cw_bead > 1.35

    for iso_b in [1.39, 1.67]:
        d_cw_eq = 100.0 * (1.0 - (1.0 - iso_b * 0.50) / 0.50)
        d_cw_rp = 100.0 * (1.0 - (1.0 - iso_b * 0.50 / r0_exp) / (1.0 - 0.50 / r0_exp))
        f_b_ref = (1.0 - 0.15 * u_K) / u_K
        slow_cw_b = (eta_D2O_ratio * f_b_ref + iso_b / r0_exp) / (f_b_ref + 1.0 / r0_exp)
        print(f"  Sensitivity w0(H2O)/w0(D2O)={iso_b:.2f} (phi_m=0.15): CW drop(0.5w0_CW)={d_cw_eq:.1f}%, "
              f"CW drop(0.5w0_CCW,RP)={d_cw_rp:.1f}%, knee bead CW slow={slow_cw_b:.3f}x")
        assert d_cw_eq >= 38.0 and slow_cw_b > 1.30

    elapsed = time.perf_counter() - t0
    section(f"ALL ASSERTIONS PASSED IN {elapsed:.2f} s")


if __name__ == "__main__":
    main()
