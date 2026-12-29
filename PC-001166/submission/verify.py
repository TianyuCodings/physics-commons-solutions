#!/usr/bin/env python3
"""
Verification script for PC-001166 (Revision 1):
Origin of the two torque-speed curves of the E. coli flagellar motor.

Uses ONE consistent primary experimental dataset throughout:
  Yuan, Fahrner, Turner, & Berg (2010) PNAS 107(29):12846-12849 (PMC2919929),
  Fig. 1 (RP437-derived locked strains JY32 +/- pWB5):
    f_K,CCW = 190 Hz (~10% torque fall from stall -> tau_K/tau_0 = 0.90),
    f_0,CCW = 285 Hz, f_0,CW = 265 Hz  =>  u_K = 190/285 = 2/3, r_0 = 265/285,
    R_obs(f_K) = tau_CCW(190 Hz) / tau_CW(190 Hz) = 0.90 / (1 - 190/265) = 3.180.

Reproduces every number, analytical bound, calibrated plateau-and-knee motor
simulation across loads and hook stiffnesses (deterministic exact, stochastic
Markov-waiting, and exact OU-integrated Brownian Langevin), defined attribution
measure (additive log-ratio and excess-over-1 with interaction term), C34
structural audit, diffusive Fokker-Planck PDE cross-check, Pareto-monotonicity
ceiling at u_K = 2/3, and D2O kinetic-isotope prediction reported in SOLUTION.md
and CHANGES.md.

Dependencies: Python 3 standard library, numpy, scipy only.
"""

import math
import time
import numpy as np
from scipy import optimize, sparse
from scipy.sparse.linalg import spsolve


def section(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


def main():
    t0 = time.perf_counter()

    # ==========================================================================
    # PUBLISHED EXPERIMENTAL ANCHORS (strictly from retrieved sources)
    # ==========================================================================
    # Primary consistent dataset: Yuan et al. (2010) PNAS 107:12846-12849, Fig. 1 (RP437)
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

    # Hook elasticity measurements & precursor model values
    k_phi_CCW = 400.0                   # pN*nm/rad (Block, Blair, Berg 1989; Nord et al. 2022)
    L_h = 55.0                          # nm, hook length
    r_h = 10.0                          # nm, hook outer radius
    EI_CCW_SI = 1.67e-25                # N*m^2 (+/- 0.39e-25, Zhang et al. 2023 PRL 130:138401)
    EI_CW_SI = 3.75e-25                 # N*m^2 (+/- 0.75e-25, Zhang et al. 2023)
    EI_CCW = EI_CCW_SI * 1e30           # pN*nm^2
    EI_CW = EI_CW_SI * 1e30             # pN*nm^2
    kappa_CCW = EI_CCW / L_h            # 3036.4 pN*nm/rad
    kappa_CW = EI_CW / L_h              # 6818.2 pN*nm/rad
    stiff_ratio = EI_CW / EI_CCW        # 2.2455
    k_phi_CW = k_phi_CCW * stiff_ratio  # 898.2 pN*nm/rad (~900 pN*nm/rad)

    # Das & Ge (2021) arXiv:2109.01813 precursor model stiffness parameters
    kBT = 4.11                          # pN*nm at 298 K
    kh_CCW_DG = 100.0 * kBT             # 411.0 pN*nm/rad (psi ~ 85 deg)
    kh_CW_DG = 3310.0 * kBT             # 13604.1 pN*nm/rad (psi = 0.7 deg)
    lam_FM = 0.05                       # Flynn & Ma (2004) theoretical EI/GJ = 0.0512
    ksp_CW_DG = kh_CW_DG / lam_FM       # 272082.0 pN*nm/rad (662x kh_CCW_DG!)

    # Motor torque, stator count, fluid viscosity
    tau_1 = 150.0                       # pN*nm/stator (146-250 pN*nm; Wang et al. 2022: 160 on 1um bead, 250 stall)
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
    # SECTION 1: CONSISTENT YUAN ET AL. (2010) DATASET & 3D KIRCHHOFF-STOKES
    #            FIXED-CURVE BOUNDS (EXPLICITLY SCOPED)
    # ==========================================================================
    section("1. CONSISTENT YUAN (2010) DATASET & FIXED-CURVE KIRCHHOFF-STOKES BOUNDS")

    print("Primary consistent dataset: Yuan et al. (2010) Fig. 1 (RP437):")
    print(f"  f_K,CCW = {f_K_RP:.0f} Hz, tau_K/tau_0 = {tau_K_RP:.2f}, "
          f"f_0,CCW = {f_0_CCW_RP:.0f} Hz, f_0,CW = {f_0_CW_RP:.0f} Hz")
    print(f"  u_K = {u_K:.6f} (2/3), r_0 = {r0_exp:.6f} (53/57)")
    print(f"  tau_CW(f_K)/tau_0 = {tau_CW_K_RP:.6f} (RP437), {tau_CW_K_eq:.6f} (equal-f0 ref)")
    print(f"  Headline torque ratio at f_K=190 Hz: R_obs = {R_obs_RP:.3f} (RP437), "
          f"{R_obs_eq:.3f} (equal-f0 ref)")
    assert abs(R_obs_RP - 3.18) < 1e-4 and abs(R_obs_eq - 2.70) < 1e-4

    # Sensitivity bracket around Yuan et al. Fig. 1 reading (f_K in [185, 195] Hz, tau_K in [0.87, 0.90])
    R_lo = 0.87 / (1.0 - 185.0 / f_0_CW_RP)
    R_hi = 0.90 / (1.0 - 195.0 / f_0_CW_RP)
    print(f"  Sensitivity over f_K in [185, 195] Hz, tau_K in [0.87, 0.90]: R_obs in [{R_lo:.2f}, {R_hi:.2f}]")

    # Hook own fluid drag at f_0,CCW = 285 Hz
    omega_285 = 2.0 * np.pi * f_0_CCW_RP
    xi_hook_spin = 4.0 * np.pi * eta_water * (r_h ** 2) * L_h
    xi_hook_rev = (4.0 * np.pi * eta_water * (L_h ** 3)) / (3.0 * np.log(L_h / r_h))
    tau_hook_spin = xi_hook_spin * omega_285
    tau_hook_rev = xi_hook_rev * omega_285
    print(f"\nHook angular bending stiffness (Zhang et al. 2023, L_h={L_h:.0f} nm):")
    print(f"  kappa_h,CCW = {kappa_CCW:.1f} pN*nm/rad, kappa_h,CW = {kappa_CW:.1f} pN*nm/rad "
          f"(CW/CCW = {stiff_ratio:.3f})")
    print(f"  Experimental EI_CCW/GJ = {kappa_CCW/k_phi_CCW:.2f} vs Flynn & Ma (2004) 0.0512 "
          f"({(kappa_CCW/k_phi_CCW)/0.0512:.0f}x discrepancy)")
    print(f"Hook own fluid drag torque at {f_0_CCW_RP:.0f} Hz (vs {tau_motor_ref:.0f} pN*nm):")
    print(f"  spin = {tau_hook_spin:.4f} pN*nm ({100*tau_hook_spin/tau_motor_ref:.4f}%), "
          f"rev = {tau_hook_rev:.4f} pN*nm ({100*tau_hook_rev/tau_motor_ref:.4f}%)")
    assert tau_hook_rev / tau_motor_ref < 1e-3

    # Theorem 1A (memoryless linear motor cannot be amplified by passive hook)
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

    # Theorem 1B (fixed-intrinsic-curve Cardan speed-halving & full-filament RFT)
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

    # Theorem 1C (monotone internal hook friction bound at u_K = 2/3)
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
    # SECTION 2: DIRECT QUANTITATIVE TEST OF THE TIMESCALE-SEPARATION HOOK-SWITCH
    #            MECHANISM ON CALIBRATED PLATEAU-AND-KNEE MOTORS
    # ==========================================================================
    section("2. DIRECT TEST OF TIMESCALE-SEPARATION HOOK MECHANISM (CALIBRATED MOTORS)")

    # 2A. Exact closed-form deterministic-wait solution of the two-phase motor
    #     y(u) = (1 - u) / (1 - Delta_x / dtheta), controlled by Lambda = kappa * dtheta / tau_0
    def solve_exact_two_phase(kappa, xi_b, tau_0=1500.0, N_step=26, f0=f_0_CCW_RP, eps=0.05):
        dtheta = 2.0 * np.pi / N_step
        w0 = 2.0 * np.pi * f0
        t_w = dtheta / (w0 * (1.0 + eps))
        xi_r = eps * tau_0 * t_w / dtheta
        if not np.isfinite(kappa):
            t_m = (xi_r + xi_b) * dtheta / tau_0
            w = dtheta / (t_m + t_w)
            return w / (2.0 * np.pi), (xi_b * w) / tau_0

        z_w = min(kappa * t_w / xi_b, 700.0)
        alpha = math.exp(-z_w)
        one_m_a = -math.expm1(-z_w)
        x_eq = (tau_0 / kappa) * xi_b / (xi_r + xi_b)
        tau_f = xi_r * xi_b / (kappa * (xi_r + xi_b))
        x_tm0 = (xi_r + xi_b) * dtheta / (xi_b * one_m_a) if one_m_a > 1e-15 else np.inf
        x_hi = min(x_eq, x_tm0)

        def res(xm):
            tm = ((xi_r + xi_b) * dtheta - xi_b * one_m_a * xm) / tau_0
            z = tm / tau_f
            return (xm - x_eq) if z > 700.0 else (xm - (x_eq + (alpha * xm - x_eq) * math.exp(-z)))

        xm = x_hi if res(x_hi) <= 0.0 else optimize.brentq(res, 0.0, x_hi, xtol=1e-14, rtol=1e-13)
        tm = ((xi_r + xi_b) * dtheta - xi_b * one_m_a * xm) / tau_0
        w = dtheta / (tm + t_w)
        return w / (2.0 * np.pi), (xi_b * w) / tau_0

    def exact_curve_summary(kappa, tau_0=1500.0, N_step=26, eps=0.05):
        scale = tau_0 / 1500.0
        xi_grid = np.geomspace(1e-5 * scale, 2e2 * scale, 300)
        fs, ys = zip(*(solve_exact_two_phase(kappa, xi, tau_0=tau_0, N_step=N_step, eps=eps) for xi in xi_grid))
        fs = np.array(fs)[::-1]
        ys = np.array(ys)[::-1]
        y190 = float(np.interp(f_K_RP, fs, ys))
        Pmax = float(np.max(ys * fs / f_0_CCW_RP))
        area = float(np.trapezoid(ys, fs / f_0_CCW_RP))
        Lam = kappa * (2.0 * np.pi / N_step) / tau_0 if np.isfinite(kappa) else np.inf
        return Lam, float(fs[-1]), y190, Pmax, area

    print("2A. Exact deterministic-wait timescale-separation motor (f0=285 Hz, eps=0.05):")
    print(f"    Universal stiffness parameter Lambda = kappa * dtheta / tau_0")
    det_y190 = {}
    for label, tau0, Nst in [("Full motor (tau0=1500, N=26)", 1500.0, 26),
                             ("Full motor (tau0=1500, N=34)", 1500.0, 34),
                             ("Single stator (tau0=150, N=26)", 150.0, 26)]:
        print(f"  {label}:")
        det_y190[label] = {}
        for kp in [400.0, k_phi_CW, kappa_CCW, kappa_CW, 20000.0, ksp_CW_DG, np.inf]:
            Lam, f0_s, y190, Pm, Ar = exact_curve_summary(kp, tau_0=tau0, N_step=Nst)
            det_y190[label][kp] = y190
            print(f"    kappa={kp:8.1f} (Lam={Lam:6.3f}): f0={f0_s:5.1f} Hz | "
                  f"y(190Hz)={y190:.4f}, P_max={Pm:.4f}, Area={Ar:.4f}")
    # Verify soft limit hits CCW plateau (~0.91) and rigid/DG limit hits linear (~0.333)
    d26 = det_y190["Full motor (tau0=1500, N=26)"]
    assert d26[400.0] > 0.90 and abs(d26[np.inf] - 1.0 / 3.0) < 1e-3
    assert abs(d26[ksp_CW_DG] - 0.3404) < 2e-3
    print(f"  Exact deterministic ratio at 190 Hz (N=26, tau0=1500): "
          f"400->898 = {d26[400.0]/d26[k_phi_CW]:.4f}x ({100*(d26[k_phi_CW]/d26[400.0]-1):+.2f}%), "
          f"3036->6818 = {d26[kappa_CCW]/d26[kappa_CW]:.4f}x ({100*(d26[kappa_CW]/d26[kappa_CCW]-1):+.2f}%), "
          f"400->272k (Das&Ge) = {d26[400.0]/d26[ksp_CW_DG]:.3f}x")

    # 2B. Stochastic Markov-waiting (t_w ~ Exp(k_w)) exact event-driven sweep (N_s=10 vs N_s=1)
    def sim_stoch_wait_curve(kappa, tau_0=1500.0, N_step=26, eps=0.05, n_steps=3000, seed=2026):
        dtheta = 2.0 * np.pi / N_step
        w0 = 2.0 * np.pi * f_0_CCW_RP
        t_w_mean = dtheta / (w0 * (1.0 + eps))
        xi_r = eps * tau_0 * t_w_mean / dtheta
        scale = tau_0 / 1500.0
        xi_grid = np.geomspace(1e-4 * scale, 25.0 * scale, 28)
        fs, ys = [], []
        for idx, xi_b in enumerate(xi_grid):
            if not np.isfinite(kappa):
                tm = (xi_r + xi_b) * dtheta / tau_0
                w = dtheta / (tm + t_w_mean)
                fs.append(w / (2.0 * np.pi))
                ys.append((xi_b * w) / tau_0)
                continue
            rng = np.random.default_rng(seed + idx)
            x_eq = (tau_0 / kappa) * xi_b / (xi_r + xi_b)
            tau_f = xi_r * xi_b / (kappa * (xi_r + xi_b))
            tau_rel = xi_b / kappa
            x = x_eq * 0.8
            n_burn = 400
            tws = rng.exponential(t_w_mean, size=n_burn + n_steps)
            rhs_const = (xi_r + xi_b) * dtheta
            total_t = 0.0
            for i in range(n_burn + n_steps):
                tw = tws[i]
                x_min = x * math.exp(-min(tw / tau_rel, 700.0))
                lo, hi = 0.0, rhs_const / tau_0
                tm = 0.5 * hi
                for _ in range(30):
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
                        tm = tm_new
                        break
                    tm = tm_new
                z = tm / tau_f
                ez = math.exp(-z) if z < 700.0 else 0.0
                x = x_eq + (x_min - x_eq) * ez
                if i >= n_burn:
                    total_t += tw + tm
            w = (n_steps * dtheta) / total_t
            fs.append(w / (2.0 * np.pi))
            ys.append((xi_b * w) / tau_0)
        fs = np.array(fs)[::-1]
        ys = np.array(ys)[::-1]
        return float(np.interp(f_K_RP, fs, ys)), float(np.max(ys * fs / f_0_CCW_RP))

    print("\n2B. Stochastic Markov-waiting (t_w ~ Exp) full-motor vs single-stator scaling:")
    sw_res = {}
    for label, tau0, Nst in [("N_s=10 (tau0=1500, N=26)", 1500.0, 26),
                             ("N_s=10 (tau0=1500, N=34)", 1500.0, 34),
                             ("N_s= 1 (tau0= 150, N=26)", 150.0, 26),
                             ("N_s= 1 (tau0= 150, N=34)", 150.0, 34)]:
        print(f"  {label}:")
        sw_res[label] = {}
        for kp in [400.0, k_phi_CW, kappa_CCW, kappa_CW, ksp_CW_DG, np.inf]:
            y190, Pm = sim_stoch_wait_curve(kp, tau_0=tau0, N_step=Nst)
            sw_res[label][kp] = (y190, Pm)
            Lam = kp * (2.0 * np.pi / Nst) / tau0 if np.isfinite(kp) else np.inf
            print(f"    kappa={kp:8.1f} (Lam={Lam:6.3f}): y(190Hz)={y190:.4f}, P_max={Pm:.4f}")
    sw10_26 = sw_res["N_s=10 (tau0=1500, N=26)"]
    sw10_34 = sw_res["N_s=10 (tau0=1500, N=34)"]
    sw1_26 = sw_res["N_s= 1 (tau0= 150, N=26)"]
    print(f"  Stochastic-wait N_s=10 (N=26) 190 Hz ratios: "
          f"400->898 = {sw10_26[400.0][0]/sw10_26[k_phi_CW][0]:.3f}x ({100*(sw10_26[k_phi_CW][0]/sw10_26[400.0][0]-1):+.1f}%), "
          f"3036->6818 = {sw10_26[kappa_CCW][0]/sw10_26[kappa_CW][0]:.3f}x ({100*(sw10_26[kappa_CW][0]/sw10_26[kappa_CCW][0]-1):+.1f}%), "
          f"400->272k = {sw10_26[400.0][0]/sw10_26[ksp_CW_DG][0]:.3f}x")
    print(f"  Stochastic-wait N_s=10 (N=34) 190 Hz ratios: "
          f"400->898 = {sw10_34[400.0][0]/sw10_34[k_phi_CW][0]:.3f}x ({100*(sw10_34[k_phi_CW][0]/sw10_34[400.0][0]-1):+.1f}%), "
          f"3036->6818 = {sw10_34[kappa_CCW][0]/sw10_34[kappa_CW][0]:.3f}x ({100*(sw10_34[kappa_CW][0]/sw10_34[kappa_CCW][0]-1):+.1f}%)")
    assert sw10_26[400.0][0] > 0.86 and sw10_26[ksp_CW_DG][0] < 0.36
    assert sw1_26[kappa_CCW][0] < 0.42  # Single-stator CCW plateau destroyed at 3036 pN*nm/rad!

    # 2C. Full Brownian Langevin (exact OU integration for arbitrary kappa, with stationarity check)
    #     Motor Class A: Calibrated timescale-separation motor (f0=285 Hz, y(190Hz)~0.90 at kappa=400)
    def sim_brownian_timescale_ou(kappa, xi_b, tau_0=1500.0, N_step=26, eps=0.05,
                                  T_meas=0.012, M=48, seed=2026):
        rng = np.random.default_rng(seed)
        dtheta = 2.0 * np.pi / N_step
        w0 = 2.0 * np.pi * f_0_CCW_RP
        k_w = w0 * (1.0 + eps) / dtheta
        xi_r = eps * tau_0 / (w0 * (1.0 + eps))
        rigid = not np.isfinite(kappa)

        dt = min(0.02 / k_w, 0.05 * dtheta / (tau_0 / xi_r))
        xi_tot = xi_r + xi_b
        sig_Q = math.sqrt(2.0 * kBT * dt / xi_tot)
        if not rigid:
            tau_f = xi_r * xi_b / (kappa * xi_tot)
            tau_rel = xi_b / kappa
            ef = math.exp(-min(dt / tau_f, 700.0))
            er = math.exp(-min(dt / tau_rel, 700.0))
            x_eq = (tau_0 / kappa) * (xi_b / xi_tot)
            sig_xf = math.sqrt((kBT / kappa) * (1.0 - ef * ef))
            sig_xr = math.sqrt((kBT / kappa) * (1.0 - er * er))
            tau_burn = max(6.0 * tau_rel, 0.004)
        else:
            tau_burn = 0.004

        n_burn = int(math.ceil(tau_burn / dt))
        n_meas = int(math.ceil(T_meas / dt))
        n_half = n_meas // 2

        w_est = min(w0, tau_0 / (xi_b + xi_r + tau_0 / w0))
        theta_r = np.zeros(M)
        theta_b = np.full(M, -(xi_b * w_est) / kappa) if not rigid else np.zeros(M)
        step_off = np.zeros(M)
        state = np.zeros(M, dtype=np.int8)
        p_exit = 1.0 - math.exp(-k_w * dt)

        t_start = t_mid = None
        for step in range(n_burn + n_meas):
            if step == n_burn:
                t_start = theta_b.copy() if not rigid else theta_r.copy()
            elif step == n_burn + n_half:
                t_mid = theta_b.copy() if not rigid else theta_r.copy()
            moving = (state == 0)
            if rigid:
                dth = (tau_0 / xi_tot) * dt + sig_Q * rng.standard_normal(M)
                theta_r = np.where(moving, theta_r + dth, step_off + dtheta)
                theta_r = np.maximum(theta_r, step_off)
            else:
                Q = (xi_r * theta_r + xi_b * theta_b) / xi_tot
                x = theta_r - theta_b
                Q_new = Q + (tau_0 / xi_tot) * dt + sig_Q * rng.standard_normal(M)
                x_new_m = x_eq + (x - x_eq) * ef + sig_xf * rng.standard_normal(M)
                tr_m = Q_new + (xi_b / xi_tot) * x_new_m
                tb_m = Q_new - (xi_r / xi_tot) * x_new_m
                tr_w = step_off + dtheta
                x_new_w = x * er + sig_xr * rng.standard_normal(M)
                tb_w = tr_w - x_new_w
                theta_r = np.where(moving, tr_m, tr_w)
                theta_b = np.where(moving, tb_m, tb_w)
                theta_r = np.maximum(theta_r, step_off)

            hit = moving & (theta_r >= step_off + dtheta)
            theta_r[hit] = step_off[hit] + dtheta
            state[hit] = 1
            exits = (state == 1) & (rng.random(M) < p_exit)
            step_off[exits] += dtheta
            state[exits] = 0

        t_end = theta_b if not rigid else theta_r
        f_arr = (t_end - t_start) / (n_meas * dt) / (2.0 * np.pi)
        w1 = float(np.mean((t_mid - t_start) / (n_half * dt)) / (2.0 * np.pi))
        w2 = float(np.mean((t_end - t_mid) / ((n_meas - n_half) * dt)) / (2.0 * np.pi))
        f_m = float(np.mean(f_arr))
        f_se = float(np.std(f_arr, ddof=1) / math.sqrt(M))
        assert abs(w1 - w2) / f_m < 0.04, f"Non-stationary: {w1:.2f} vs {w2:.2f}"
        return f_m, f_se, (xi_b * f_m * 2.0 * np.pi) / tau_0

    print("\n2C-A. Full Brownian Langevin (Exact OU) — Calibrated Timescale-Separation Motor:")
    xi_sweep = [0.005, 0.35, 0.65, 1.13, 2.50]
    br_A = {}
    for kp in [400.0, k_phi_CW, kappa_CCW, kappa_CW, ksp_CW_DG, np.inf]:
        fs, ys, cols = [], [], []
        for xi_b in xi_sweep:
            f, se, y = sim_brownian_timescale_ou(kp, xi_b, T_meas=0.012, M=48, seed=2026)
            fs.append(f)
            ys.append(y)
            cols.append(f"{f:5.1f}Hz:{y:.3f}")
        y190 = float(np.interp(f_K_RP, fs[::-1], ys[::-1]))
        br_A[kp] = (fs, ys, y190)
        print(f"  kp={kp:8.1f} | y(190Hz)={y190:.3f} | " + " | ".join(cols))
    # Verify calibrated CCW plateau & knee at kp=400, weak shift at 400->898, linear at 272k/inf
    assert abs(br_A[400.0][0][0] - f_0_CCW_RP) < 5.0
    assert 0.88 <= br_A[400.0][2] <= 0.93
    assert abs(br_A[np.inf][2] - 1.0 / 3.0) < 0.02
    assert abs(br_A[ksp_CW_DG][2] - 0.345) < 0.02
    R_br_tors = br_A[400.0][2] / br_A[k_phi_CW][2]
    R_br_bend = br_A[kappa_CCW][2] / br_A[kappa_CW][2]
    R_br_DG = br_A[400.0][2] / br_A[ksp_CW_DG][2]
    print(f"  Brownian Motor A 190 Hz torque ratios: "
          f"400->898 = {R_br_tors:.3f}x ({100*(1/R_br_tors-1):+.1f}%), "
          f"3036->6818 = {R_br_bend:.3f}x ({100*(1/R_br_bend-1):+.1f}%), "
          f"400->272k (Das&Ge) = {R_br_DG:.3f}x")

    # Motor Class B: Intrinsic Contact-Gated Motor (Erlang-2, torque-free wait, arXiv:2604.00470)
    def S_erl2(s, lam):
        return (1.0 + lam * s) * math.exp(-lam * s)

    lam2_lo = optimize.brentq(lambda l: S_erl2(1.0, l) - r0_exp, 1e-5, 10.0)
    lam2_crit = optimize.brentq(
        lambda l: (r0_exp - S_erl2(1.0, l)) / (1.0 - r0_exp) - (l ** 2) * max(1.0, 1.0 / l) * math.exp(-max(l, 1.0)),
        lam2_lo + 1e-6, 10.0
    )
    g1_erl2 = (r0_exp - S_erl2(1.0, lam2_crit)) / (1.0 - r0_exp)

    def sim_brownian_intrinsic_ou(kappa, xi_b, tau_0=1500.0, N_step=34, T_meas=0.012, M=48, seed=2026):
        rng = np.random.default_rng(seed)
        dtheta = 2.0 * np.pi / N_step
        w0 = 2.0 * np.pi * f_0_CCW_RP
        T0 = 1.0 + S_erl2(1.0, lam2_crit) / g1_erl2
        t_f = dtheta / (w0 * T0)
        xi_r = tau_0 * t_f / dtheta
        k1 = g1_erl2 / t_f
        k2 = lam2_crit / t_f
        rigid = not np.isfinite(kappa)

        xi_tot = xi_r + xi_b
        dt = min(0.02 / k1, 0.02 / k2, 0.05 * t_f)
        sig_Q = math.sqrt(2.0 * kBT * dt / xi_tot)
        if not rigid:
            tau_f = xi_r * xi_b / (kappa * xi_tot)
            tau_rel = xi_b / kappa
            ef = math.exp(-min(dt / tau_f, 700.0))
            sig_xf = math.sqrt((kBT / kappa) * (1.0 - ef * ef))
            tau_burn = max(6.0 * tau_rel, 0.004)
        else:
            tau_burn = 0.004

        n_burn = int(math.ceil(tau_burn / dt))
        n_meas = int(math.ceil(T_meas / dt))
        n_half = n_meas // 2

        w_est = min(w0, tau_0 / (xi_b + tau_0 / w0))
        theta_r = np.zeros(M)
        theta_b = np.full(M, -(xi_b * w_est) / kappa) if not rigid else np.zeros(M)
        step_off = np.zeros(M)
        state = np.zeros(M, dtype=np.int8)  # 0,1=active pre-gated, 2=active gated, 3=torque-free wait
        p1 = 1.0 - math.exp(-k1 * dt)
        p2 = 1.0 - math.exp(-k2 * dt)

        t_start = t_mid = None
        for step in range(n_burn + n_meas):
            if step == n_burn:
                t_start = theta_b.copy() if not rigid else theta_r.copy()
            elif step == n_burn + n_half:
                t_mid = theta_b.copy() if not rigid else theta_r.copy()
            active = (state != 3)
            F_r = np.where(active, tau_0, 0.0)
            if rigid:
                theta_r += (F_r / xi_tot) * dt + sig_Q * rng.standard_normal(M)
            else:
                x = theta_r - theta_b
                Q = (xi_r * theta_r + xi_b * theta_b) / xi_tot
                Q_new = Q + (F_r / xi_tot) * dt + sig_Q * rng.standard_normal(M)
                x_eq = (F_r / kappa) * (xi_b / xi_tot)
                x_new = x_eq + (x - x_eq) * ef + sig_xf * rng.standard_normal(M)
                theta_r = Q_new + (xi_b / xi_tot) * x_new
                theta_b = Q_new - (xi_r / xi_tot) * x_new
            theta_r = np.where(active, np.maximum(theta_r, step_off), theta_r)

            u_rng = rng.random(M)
            adv01 = (state == 0) & (u_rng < p2)
            adv12 = (state == 1) & (u_rng < p2)
            state[adv01] = 1
            state[adv12] = 2

            hit = active & (theta_r >= step_off + dtheta)
            if np.any(hit):
                hit_post = hit & (state == 2)
                hit_pre = hit & (state < 2)
                step_off[hit_post] += dtheta
                state[hit_post] = 0
                state[hit_pre] = 3

            exits = (state == 3) & (rng.random(M) < p1)
            step_off[exits] += dtheta
            state[exits] = 0

        t_end = theta_b if not rigid else theta_r
        f_arr = (t_end - t_start) / (n_meas * dt) / (2.0 * np.pi)
        w1 = float(np.mean((t_mid - t_start) / (n_half * dt)) / (2.0 * np.pi))
        w2 = float(np.mean((t_end - t_mid) / ((n_meas - n_half) * dt)) / (2.0 * np.pi))
        f_m = float(np.mean(f_arr))
        assert abs(w1 - w2) / f_m < 0.04
        return f_m, (xi_b * f_m * 2.0 * np.pi) / tau_0

    print("\n2C-B. Full Brownian Langevin (Exact OU) — Intrinsic Contact-Gated Motor (Erlang-2):")
    br_B = {}
    for kp in [400.0, k_phi_CW, kappa_CCW, kappa_CW, np.inf]:
        fs, ys, cols = [], [], []
        for xi_b in xi_sweep:
            f, y = sim_brownian_intrinsic_ou(kp, xi_b, T_meas=0.012, M=48, seed=2026)
            fs.append(f)
            ys.append(y)
            cols.append(f"{f:5.1f}Hz:{y:.3f}")
        y190 = float(np.interp(f_K_RP, fs[::-1], ys[::-1]))
        br_B[kp] = (fs, ys, y190)
        print(f"  kp={kp:8.1f} | y(190Hz)={y190:.3f} | " + " | ".join(cols))
    assert br_B[400.0][2] > 0.85 and br_B[np.inf][2] > 0.82
    print(f"  Brownian Motor B 190 Hz shifts: "
          f"400->898 = {100*(br_B[k_phi_CW][2]/br_B[400.0][2]-1):+.1f}%, "
          f"3036->6818 = {100*(br_B[kappa_CW][2]/br_B[kappa_CCW][2]-1):+.1f}%, "
          f"400->inf = {100*(br_B[np.inf][2]/br_B[400.0][2]-1):+.1f}% (plateau preserved at all kappa!)")

    # ==========================================================================
    # SECTION 3: DEFINED ATTRIBUTION MEASURES & CATCH-BOND STATOR REMODELING
    # ==========================================================================
    section("3. DEFINED ATTRIBUTION MEASURES & CATCH-BOND REMODELING (u_K = 190/285)")

    c_knee = tau_K_RP / u_K
    u_CW_naive = 1.0 / (c_knee + 1.0 / r0_exp)
    ratio_naive = u_K / u_CW_naive
    ln_R_obs = np.log(R_obs_RP)
    print(f"Observed RP437 knee ratio: R_obs = {R_obs_RP:.4f} (ln R_obs = {ln_R_obs:.4f}, R_obs - 1 = {R_obs_RP-1:.4f})")
    print(f"Naive Fig.1 -> Fig.2A same-bead switching speed ratio at CCW knee: {ratio_naive:.4f}")
    print("\nPrimary measure: exact additive log-ratio share w_i^(ln) = ln(R_i) / ln(R_obs)")
    print("Secondary measure: excess-over-1 decomposition R_obs - 1 = (R_int - 1) + (R_cb - 1) + (R_int - 1)(R_cb - 1)")

    # Log-ratio shares of hook mechanisms alone against R_obs = 3.180:
    w_geom_max = np.log(R_geom_max) / ln_R_obs
    w_tors_det = np.log(d26[400.0] / d26[k_phi_CW]) / ln_R_obs
    w_tors_br = np.log(R_br_tors) / ln_R_obs
    w_bend_br = np.log(R_br_bend) / ln_R_obs
    print(f"\nHook log-ratio shares (relative to ln R_obs = {ln_R_obs:.4f}):")
    print(f"  Max 0.356 um bead-orbit drag bias (R_geom <= 1.10): {100*w_geom_max:.1f}% (0% for filaments/gold beads)")
    print(f"  Timescale-separation torsional stiffening (400->898): {100*w_tors_det:.1f}% (det) to {100*w_tors_br:.1f}% (Brownian)")
    print(f"  Timescale-separation direct bending (3036->6818):     {100*w_bend_br:.1f}% (Brownian; degrades CCW plateau)")

    for label, R_geom in [("R_geom = 1.00 (no orbit-drag bias: filaments / gold / large beads)", 1.00),
                          ("R_geom = 1.10 (max 0.356 um bead orbit-drag upper bound)", 1.10)]:
        print(f"\nSteady-state locked Fig. 1 inversion — {label}:")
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
            R_int = y1_CCW / y1_CW
            R_cb = (tau_K_RP / y_cw_eff) / R_int
            assert abs(R_int * R_cb * R_geom - R_obs_RP) < 1e-10

            w_int_ln = np.log(R_int) / ln_R_obs
            w_cb_ln = np.log(R_cb) / ln_R_obs
            w_g_ln = np.log(R_geom) / ln_R_obs
            assert abs(w_int_ln + w_cb_ln + w_g_ln - 1.0) < 1e-12

            # Excess-over-1 partition (when R_geom = 1.00):
            exc_tot = R_obs_RP - 1.0
            exc_int = (R_int - 1.0) / exc_tot
            exc_cb_marg = (R_obs_RP - R_int) / exc_tot
            exc_cb_solo = (R_cb - 1.0) / exc_tot
            exc_cross = ((R_int - 1.0) * (R_cb - 1.0)) / exc_tot

            # Frozen-N switching speed ratio prediction for Fig. 2A
            c_fr = y1_CCW / u_K
            u_cw_fr = optimize.brentq(
                lambda u: inv_y1(min(1.0, max(0.0, (1.0 - u / r0_exp) * R_geom))) - c_fr * u,
                1e-6, r0_exp - 1e-6
            )
            ratio_fr = u_K / u_cw_fr
            if R_geom == 1.0:
                print(f"  N(0)={N_zero:.1f}, N(st)={N_stall:4.1f}: R_int={R_int:.3f}, R_cb={R_cb:.3f} | "
                      f"ln-share: int={100*w_int_ln:.1f}%, cb={100*w_cb_ln:.1f}% | "
                      f"exc(R-1): int={100*exc_int:.1f}%, cb_marg={100*exc_cb_marg:.1f}% "
                      f"(solo {100*exc_cb_solo:.1f}% + cross {100*exc_cross:.1f}%) | "
                      f"frozen-N={ratio_fr:.3f} ({100*(ratio_fr/ratio_naive-1):+.1f}%)")
                assert 1.80 <= R_int <= 2.15 and 0.50 <= w_int_ln <= 0.66
            else:
                print(f"  N(0)={N_zero:.1f}, N(st)={N_stall:4.1f}: R_int={R_int:.3f}, R_cb={R_cb:.3f} | "
                      f"ln-share: int={100*w_int_ln:.1f}%, cb={100*w_cb_ln:.1f}%, geom={100*w_g_ln:.1f}%")
                assert 1.74 <= R_int <= 2.02

    # Frozen-N Fig. 2A switching speed ratio log-ratio share of orbit drag:
    w_geom_speed = np.log(R_geom_max) / np.log(ratio_naive)
    print(f"\nFrozen-N switching (Fig. 2A, R_cb = 1 -> w_cb = 0%): speed ratio S_obs = {ratio_naive:.3f}")
    print(f"  Max 0.356 um bead orbit-drag share of ln(S_obs): {100*w_geom_speed:.1f}% "
          f"(0% for gold beads and fixed-alignment fluorescent filaments)")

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

    # Single-channel uniform gating counter-example evaluated at u_K = 2/3
    s_grid = np.geomspace(1.0, 1e4, 4000)
    print("\nSingle-channel uniform gating (k_w = k_g) counter-example at u_K = 2/3:")
    for g in [0.05, 0.50, 5.00]:
        T = s_grid + np.exp(-g * s_grid) / g
        w = 1.0 / T
        y = (s_grid - 1.0) / T
        u = w / w[0]
        y_K_sc = float(np.interp(u_K, u[::-1], y[::-1]))
        print(f"  g={g:4.2f}: w0/w_free={w[0]:.4f}, y(u_K=2/3)={y_K_sc:.4f}, P_max={np.max(y*u):.4f}")

    # Two-channel monotonicity-Pareto ceiling at fixed r_0 = 265/285, evaluated at u_K = 190/285 = 2/3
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

    # Fine-tuning check (+8.6% above g2*)
    g2_off = 0.0850
    g1_off = (r0_exp - np.exp(-g2_off)) / (1.0 - r0_exp)
    T_off = s_grid + np.exp(-g2_off * s_grid) / g1_off
    u_off = T_off[0] / T_off
    y_off = (s_grid - 1.0) / T_off
    y_K_off = float(np.interp(u_K, u_off[::-1], y_off[::-1]))
    print(f"  Fine-tuning check (+8.6% above g2*: g2={g2_off:.4f}, g1={g1_off:.4f}): "
          f"y_CCW(2/3)={y_K_off:.4f}, P_max={np.max(y_off*u_off):.4f} (plateau collapses!)")
    assert np.max(y_off * u_off) < 0.39

    # Erlang-2 and force-modulated extensions at u_K = 2/3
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
        # Fixed knee bead at consistent u_K = 2/3:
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

    # Secondary consistency check noting earlier Intro literature benchmark (170/300 Hz)
    u_K_old = 170.0 / 300.0
    print(f"\nSecondary note (earlier Intro literature benchmark 170/300 Hz, NOT used as primary):")
    print(f"  u_K_intro = 170/300 = {u_K_old:.4f} -> equal-f0 ratio 0.90/(1-17/30) = {0.90/(1-u_K_old):.3f}")

    elapsed = time.perf_counter() - t0
    section(f"ALL ASSERTIONS PASSED IN {elapsed:.2f} s")


if __name__ == "__main__":
    main()
