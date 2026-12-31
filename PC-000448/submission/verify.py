#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-000448 (PC-448):
Origin of spontaneous nematic order in bulk FeSe (Revision 2).

Self-contained (Python 3 stdlib + numpy + scipy only; zero network; zero external files).
Reproduces and asserts every theorem, inequality, sensitivity table, and numerical value
in SOLUTION.md and CHANGES.md:
  Module 1: Multi-Probe Landau, Partial-Clamping, Closed-Form Spectral-Weight Bound,
            and Full Two-Field Parameter-Space Audit (auditing Occhialini et al.
            Nat. Mater. 2023 [including vector-PDF Fig. S13g systematic sensitivity &
            conditional Fig. 4a quartic/strain sensitivity] vs Raman B1g, shear modulus
            C_S, and official Figshare source data of Liu et al. Nat. Commun. 2025 Fig. 3e).
  Module 2: Exact SU(3) Variational No-Go, K2-Cancellation Theorem, Classical + LSW ZPE,
            and N=8 & N=12 Quantum Lanczos ED Audit of Liu et al. (Nat. Commun. 2025)'s
            S=1 J1-K-J2 model for FeSe (and Hu et al. PRR 2020 benchmarks).
  Module 3: Microscopic 10-Orbital (2-Fe) 3D ARPES-Fitted Bulk FeSe Audit
            (Rhodes et al. npj Quantum Mater. 6, 45 (2021) / Eschrig-Koepernik (2009)
            tight-binding transformed to the physical real-orbital basis D_10 with
            exact time-reversal symmetry + explicit x||a, y||b axis verification +
            exact 1-site Fock-space Kanamori vertex verification + full-BZ real-orbital
            RPA Stoner no-go & 4-channel AL kernel + converged 3D 2-Fe BZ (Nk2=64,
            Nkz=4, equiv. 91x91x4 1-Fe grid) full-SOC & exact 2-Fe spin+orbital+total
            RPA uniform susceptibility audit reconciling He et al. PRB 2018 (~6% bulk),
            Li et al. PRX 2020 (~14% NMR spin estimate), Zhou et al. npj QM 2020,
            and Botzel & Eremin arXiv:2205.07718 / Front. Phys. 2022).
"""

import time
import numpy as np
from scipy.optimize import minimize, curve_fit
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh

T_START = time.time()


# =============================================================================
# MODULE 1: MULTI-PROBE LANDAU, PARTIAL-CLAMPING & TWO-FIELD PARAMETER-SPACE AUDIT
# =============================================================================
def run_module_1():
    t0 = time.time()
    print("=" * 78)
    print("MODULE 1: MULTI-PROBE LANDAU, PARTIAL-CLAMPING & TWO-FIELD AUDIT")
    print("=" * 78)

    # Bartlett et al. PRX 11, 021038 (2021), Appendix 9 approximate bulk FeSe parameters:
    # F(psi, eps) = 0.5*alpha*(T - T0)*psi^2 + 0.25*b*psi^4 + 0.5*c*eps^2 - lam*eps*psi
    c_el = 60.0   # GPa (approximate bare c11 - c12)
    lam = 3.2     # GPa/eV
    Ts = 90.0     # K
    T_fit = np.linspace(90.0, 120.0, 31)   # Occhialini Fig. 4a fit window
    Ts_r250 = np.linspace(90.0, 250.0, 81) # Massat 2016 Fig. 3 window
    Ts_r150 = np.linspace(90.0, 150.0, 61) # Chibani 2021 Fig. 4a / Massat Fig. 5b window

    def solve_clamped_1comp(T, eps_B1g, T0, alpha, b):
        if b <= 0.0 or eps_B1g == 0.0:
            return float(lam * eps_B1g / (alpha * (T - T0)))
        roots = np.roots([1.0, 0.0, alpha * (T - T0) / b, -lam * eps_B1g / b])
        real_r = roots[np.abs(roots.imag) < 1e-12].real
        return float(np.max(real_r) if eps_B1g >= 0 else np.min(real_r))

    # -------------------------------------------------------------------------
    # 1A. Single-Component Clamped-Strain Theorem & Reassessment of Occhialini (2023)
    # -------------------------------------------------------------------------
    # Exact vector-PDF extraction of Occhialini et al. (2023) Fig. S13g (Sample 2)
    # d(Delta n)/d(eps_xx) [arb. units], statistical linear-fit errors ONLY.
    # NOTE: Occhialini et al. Supplementary Information explicitly caution that Fig. S13g
    # "should be considered an estimate only, as there is insufficient data in the
    # post-detwinning range to make an accurate determination" (150 K slope rests on only
    # 2 strain points; 70 K & 50 K post-detwinning slopes rest on 3 points).
    chi150, s150 = 2.825, 0.385
    chi90,  s90  = 15.490, 0.460
    chi70,  s70  = 4.040, 0.750
    chi50,  s50  = 0.660, 1.745
    chi30,  s30  = -1.412, 3.482

    r_lin_exp = chi90 / chi150
    sr_lin_stat = r_lin_exp * np.hypot(s90 / chi90, s150 / chi150)
    T0_lin = (90.0 * r_lin_exp - 150.0) / (r_lin_exp - 1.0)
    sT0_lin = abs(60.0 / (r_lin_exp - 1.0) ** 2) * sr_lin_stat

    R70_exp = chi70 / chi90
    sR70_stat = R70_exp * np.hypot(s70 / chi70, s90 / chi90)
    T0_70 = (90.0 - 130.0 * R70_exp) / (1.0 - R70_exp)
    sT0_70 = abs(-40.0 / (1.0 - R70_exp) ** 2) * sR70_stat

    R50_exp = chi50 / chi90
    sR50_stat = np.hypot(s50 / chi90, chi50 * s90 / chi90 ** 2)

    print("\n(1A) Single-Component Clamped-Strain Theorem & Occhialini (2023) Reassessment:")
    print("  Vector-PDF Fig. S13g ('estimate only' per supplement; 2-pt 150 K slope; stat errors only):")
    print(f"    chi(90)/chi(150) = {r_lin_exp:.3f} +/- {sr_lin_stat:.3f} (stat) => nominal T0 = {T0_lin:.2f} +/- {sT0_lin:.2f} K")
    print(f"    R_post(70 K)     = {R70_exp:.3f} +/- {sR70_stat:.3f} (stat) => nominal T0 = {T0_70:.2f} +/- {sT0_70:.2f} K")
    print(f"    R_post(50 K)     = {R50_exp:.3f} +/- {sR50_stat:.3f} (stat)")
    assert abs(T0_lin - 76.62) < 0.05 and abs(T0_70 - 75.89) < 0.05

    print("\n  Systematic-uncertainty degradation of Fig. S13g ratios vs T0 = 30 K (r=2.00, R70=0.600):")
    z_sys = {}
    for fs in [0.0, 0.20, 0.35, 0.50, 0.75]:
        s150_t = np.hypot(s150, fs * chi150)
        s70_t = np.hypot(s70, fs * chi70)
        sr_t = r_lin_exp * np.hypot(s90 / chi90, s150_t / chi150)
        sR70_t = R70_exp * np.hypot(s70_t / chi70, s90 / chi90)
        zl = (r_lin_exp - 2.0) / sr_t
        z7 = (0.600 - R70_exp) / sR70_t
        z_sys[fs] = (zl, z7)
        print(f"    frac_sys={fs*100:3.0f}% on chi(150), chi_post(70): z_lin = {zl:.2f} sigma, z_R70 = {z7:.2f} sigma")
    # Adding 35-50% systematic uncertainty collapses the above-Ts tension to 1.2-1.7 sigma
    # and below-Ts tension to 2.4-3.3 sigma -> Fig. S13g withdrawn as quantitative exclusion!
    assert z_sys[0.35][0] < 1.8 and z_sys[0.50][0] < 1.3 and z_sys[0.50][1] < 2.5

    # Verify exact parameter-free post-detwinning identity & downward-shift theorem T*_app < T0
    print("\n  Main-text Fig. 4a (T*_XLD = 62.5 +/- 5.0 K, 6-pt cooldown 90-120 K):")
    print("  1. Parameter-free linear upper bound (b -> 0+, T*_app <= T0):")
    z_pf_20 = (62.5 - 20.0) / 5.0
    z_pf_30 = (62.5 - 30.0) / 5.0
    z_pf_35 = (62.5 - 35.0) / 5.0
    z_pf_quad = (62.5 - 20.0) / np.hypot(10.0, 5.0)
    print(f"     vs fixed T0=20 K: {z_pf_20:.2f}s | fixed T0=30 K: {z_pf_30:.2f}s | fixed T0=35 K: {z_pf_35:.2f}s | T0=20+/-10 K (quad): {z_pf_quad:.2f}s")
    assert abs(z_pf_30 - 6.50) < 1e-9 and abs(z_pf_quad - 3.8013) < 1e-3

    print("  2. Conditional finite-strain sensitivity to quartic b/b_Bartlett and eps_B1g:")
    cond_grid = {}
    for T0 in [20.0, 30.0, 35.0, 60.0, 75.0]:
        alpha = (lam ** 2 / c_el) / (Ts - T0)
        b_bart = alpha * (Ts - 81.0) / (0.025 ** 2)
        # Verify exact parameter-free R_post against numerical derivative of free-energy minimum
        R70_th = (Ts - T0) / (3.0 * Ts - 2.0 * 70.0 - T0)
        psi_s70 = np.sqrt(alpha * (Ts - 70.0) / b_bart)
        eps_s70 = (lam / c_el) * psi_s70
        deps = 1e-8
        slope70_num = (solve_clamped_1comp(70.0, eps_s70 + deps, T0, alpha, b_bart)
                       - solve_clamped_1comp(70.0, eps_s70 - deps, T0, alpha, b_bart)) / (2.0 * deps)
        slope90_lin = lam / (alpha * (Ts - T0))
        assert abs(slope70_num / slope90_lin - R70_th) < 1e-8

        for b_fac in [0.0, 0.25, 0.5, 1.0, 2.0]:
            row_vals = []
            for eps_val in [0.0005, 0.0010, 0.00132, 0.0020]:
                if b_fac == 0.0:
                    Tst = T0
                else:
                    psi_g = np.array([solve_clamped_1comp(T, eps_val, T0, alpha, b_fac * b_bart) for T in T_fit])
                    Tst = float(curve_fit(lambda T, A, T_: A / (T - T_), T_fit, psi_g, p0=[1.0, T0])[0][1])
                    assert Tst < T0 - 0.1  # Exact downward-shift theorem T*_app < T0
                z_cond = (62.5 - Tst) / 5.0
                cond_grid[(T0, b_fac, eps_val)] = (Tst, z_cond)
                row_vals.append(f"eps={eps_val*100:.3f}%:{Tst:+5.1f}K({z_cond:+4.1f}s)")
            if T0 in (30.0, 75.0) or b_fac == 1.0:
                print(f"     T0={T0:4.1f}K b/b_B={b_fac:4.2f}: " + " | ".join(row_vals))

    # Propagated Raman uncertainty T0 = 20 +/- 10 K at conditional benchmark (b=b_B, eps=0.132%):
    Tst_20, _ = cond_grid[(20.0, 1.0, 0.00132)]
    Tst_30, z_cond_97 = cond_grid[(30.0, 1.0, 0.00132)]
    dTst_dT0 = (Tst_30 - Tst_20) / 10.0
    z_cond_quad = (62.5 - Tst_20) / np.hypot(10.0 * dTst_dT0, 5.0)
    print(f"  Conditional (b=b_B, eps_B1g=0.132%): fixed T0=30 K -> {z_cond_97:.2f} sigma; T0=20+/-10 K (quad) -> {z_cond_quad:.2f} sigma")
    assert abs(z_cond_97 - 9.66) < 0.05 and abs(z_cond_quad - 4.94) < 0.05

    # -------------------------------------------------------------------------
    # 1B. Exact Partial-Clamping Identity (calibrated against Fig. S14b & Peak C)
    # -------------------------------------------------------------------------
    print("\n(1B) Exact Partial-Clamping Identity:")
    for T0_eff in [62.5, 75.0]:
        for T0_true in [20.0, 30.0]:
            eta = (T0_eff - T0_true) / (Ts - T0_true)
            C_ratio = (1.0 - eta) / eta
            CS0 = 1.0; Ccl = C_ratio * CS0; alpha_u = 1.0
            lam_u = np.sqrt(CS0 * alpha_u * (Ts - T0_true))
            def solve_eps(T):
                M = np.array([[CS0 + Ccl, -lam_u], [-lam_u, alpha_u * (T - T0_true)]])
                return np.linalg.solve(M, np.array([Ccl, 0.0]))[0]
            r90_120_num = solve_eps(90.0) / solve_eps(120.0)
            r90_120_ana = ((90.0 - T0_true) / (120.0 - T0_true)) * ((120.0 - T0_eff) / (90.0 - T0_eff))
            r90_150_ana = ((90.0 - T0_true) / (150.0 - T0_true)) * ((150.0 - T0_eff) / (90.0 - T0_eff))
            assert abs(r90_120_num - r90_120_ana) < 1e-12
            print(f"  T0={T0_true:4.1f} K -> T0_eff={T0_eff:4.1f} K: eta={eta:.3f} (C_clamp/C_S^0={C_ratio:.3f}), "
                  f"eps(90)/eps(120)={r90_120_ana:.3f} (+{(r90_120_ana-1)*100:5.1f}%), "
                  f"eps(90)/eps(150)={r90_150_ana:.3f} (+{(r90_150_ana-1)*100:5.1f}%)")
    # Fig. S14b XRD relative strain check: a110(120K)=5.3277+/-0.0017 A, a110(90K)=5.3316+/-0.0016 A, unstrained 5.317 A
    a0 = 5.317
    eps120 = (5.3277 - a0) / a0
    seps120 = 0.0017 / a0
    eps90 = (5.3316 - a0) / a0
    seps90 = 0.0016 / a0
    frac_chg = (eps90 - eps120) / eps120
    s_frac_chg = np.hypot(seps90 / eps120, eps90 * seps120 / eps120**2)
    print(f"  Fig. S14b XRD check: eps_xx(120K)={eps120*100:.2f}+/-{seps120*100:.2f}%, eps_xx(90K)={eps90*100:.2f}+/-{seps90*100:.2f}% "
          f"=> Delta eps/eps = {frac_chg*100:+.1f}% +/- {s_frac_chg*100:.1f}%")

    # -------------------------------------------------------------------------
    # 1C. Exact Two-Field Concavity/Convexity, Closed-Form Spectral-Weight Bound,
    #     Corrected Liu (2025) Official Figshare INS Data, and Full Space Audit
    # -------------------------------------------------------------------------
    print("\n(1C) Exact Closed-Form R_+ Minimum-Ratio Theorem & Two-Field Parameter-Space Audit:")

    # 1. Verify exact closed-form minimum-ratio theorem for chi(T) = R_+/(T-T_+) + (1-R_+)/(T-T_-):
    #    r_min(T_+, R_+) = (y/x) * ((sqrt(x) + sqrt(R_+ y)) / (sqrt(y) + sqrt(R_+ x)))^2
    #    achieved uniquely at Delta^* = T_+ - T_- = sqrt(x * y / R_+).
    for Ta, Tb in [(90.0, 250.0), (90.0, 150.0)]:
        for Tp_chk in [50.0, 60.0, 70.0]:
            x, y = Ta - Tp_chk, Tb - Tp_chk
            Rp = 0.5
            D_star = np.sqrt(x * y / Rp)
            r_exact = (y / x) * ((np.sqrt(x) + np.sqrt(Rp * y)) / (np.sqrt(y) + np.sqrt(Rp * x))) ** 2
            r_at_star = (Rp / x + (1.0 - Rp) / (x + D_star)) / (Rp / y + (1.0 - Rp) / (y + D_star))
            Ds = np.geomspace(1e-3, 1e5, 5000)
            rs = (Rp / x + (1.0 - Rp) / (x + Ds)) / (Rp / y + (1.0 - Rp) / (y + Ds))
            assert abs(r_exact - r_at_star) < 1e-14 and float(np.min(rs)) >= r_exact - 1e-12

    # Compute exact upper bounds on T_+ whenever T1 >= T2 (R_+ >= 1/2) and Raman = chi_11:
    def min_Tram_Rp05(Tp_val, Tgrid, mode="cw"):
        best = 1e9
        for D in np.geomspace(1.0, 5000.0, 250):
            ys = 0.5 / (Tgrid - Tp_val) + 0.5 / (Tgrid - (Tp_val - D))
            if mode == "cw":
                popt, _ = curve_fit(lambda t, A, T0: A / (t - T0), Tgrid, ys, p0=[1.0, min(Tp_val, 80.0)])
                v = float(popt[1])
            else:
                sl, ic = np.polyfit(Tgrid, 1.0 / ys, 1)
                v = float(-ic / sl)
            if v < best:
                best = v
        return best

    tp_bounds = {}
    for T_lim in [20.0, 30.0, 35.0]:
        for key_m, Tg, md in [("cw250", Ts_r250, "cw"), ("inv150", Ts_r150, "inv")]:
            lo, hi = T_lim, 89.5
            for _ in range(25):
                mid = 0.5 * (lo + hi)
                if min_Tram_Rp05(mid, Tg, md) <= T_lim:
                    lo = mid
                else:
                    hi = mid
            tp_bounds[(T_lim, key_m)] = lo
        print(f"  Exact R_+ >= 1/2 bound (T1 >= T2, Raman=chi_11): T_Ram <= {T_lim:4.1f} K => "
              f"T_+ <= {tp_bounds[(T_lim, 'cw250')]:.2f} K (CW[90-250]), <= {tp_bounds[(T_lim, 'inv150')]:.2f} K (inv[90-150])")
    assert abs(tp_bounds[(30.0, "cw250")] - 46.51) < 0.1 and abs(tp_bounds[(35.0, "cw250")] - 50.36) < 0.1

    # Exact linear (b -> 0) upper bound on T_XLD[90-120] for T1 >= T2 (R_+ >= 1/2) & T_Ram <= 35 K:
    print("  Exact linear (b->0) max T_XLD[90-120] for T1 >= T2 & Raman=chi_11 <= 35 K:")
    lin_t1ge_max = {}
    for ratio_b in [0.0, 0.5, 1.0, 2.0, 5.0, np.inf]:
        u1b, u2b = (0.0, 1.0) if np.isinf(ratio_b) else (np.cos(np.arctan(ratio_b)), np.sin(np.arctan(ratio_b)))
        best_l = -999.0
        for Tp_v in np.linspace(35.0, 50.4, 32):
            for gv in np.geomspace(1.0, 100.0, 40):
                T2v = Tp_v - gv; Tmv = Tp_v - 2.0 * gv
                c11v = 0.5 / (Ts_r250 - Tp_v) + 0.5 / (Ts_r250 - Tmv)
                tr_v = float(curve_fit(lambda t, A, T0: A / (t - T0), Ts_r250, c11v, p0=[1.0, Tp_v])[0][1])
                if tr_v > 35.0:
                    continue
                dPv = (u1b * (T_fit - T2v) + u2b * gv) / ((T_fit - Tp_v) * (T_fit - Tmv))
                tx_v = float(curve_fit(lambda t, A, T0: A / (t - T0), T_fit, dPv, p0=[1.0, Tp_v])[0][1])
                if tx_v > best_l:
                    best_l = tx_v
        lin_t1ge_max[ratio_b] = best_l
        rstr = "inf" if np.isinf(ratio_b) else f"{ratio_b:.1f}"
        print(f"    l2/l1={rstr:>3s}: max linear T_XLD[90-120] = {best_l:.2f} K")
    assert lin_t1ge_max[0.0] < 41.5 and lin_t1ge_max[0.5] < 47.5 and lin_t1ge_max[1.0] < 50.5 and lin_t1ge_max[2.0] < 55.0

    # 2. Exact Liu et al. (2025) Fig. 3e official Figshare source data (Figure3.xlsx, E=55+/-7 meV):
    liu_fig3e = {
        90:  (1.259173697299715, 0.089142299932719, 0.652330113314307, 0.080946076396364),
        105: (1.140069563000143, 0.087140718083388, 0.751660975192469, 0.083160947646386),
        120: (1.080202942047879, 0.082017154030854, 0.805739806506855, 0.081331289078778),
        150: (0.962266139712685, 0.065304936082109, 0.892600920092535, 0.085300946169908),
    }
    print("\n  Official Liu et al. (2025) Figshare Figure3.xlsx (E = 55 +/- 7 meV) INS ratios:")
    liu_d, liu_p = {}, {}
    for Tk, (a, sa, b, sb) in liu_fig3e.items():
        diff = a - b; sdiff = np.hypot(sa, sb)
        summ = a + b; psi = diff / summ
        spsi = np.hypot(2.0 * b / summ**2 * sa, 2.0 * a / summ**2 * sb)
        liu_d[Tk] = (diff, sdiff); liu_p[Tk] = (psi, spsi)
    for Tk in [105, 120, 150]:
        rd = liu_d[Tk][0] / liu_d[90][0]
        srd = abs(rd) * np.hypot(liu_d[Tk][1] / liu_d[Tk][0], liu_d[90][1] / liu_d[90][0])
        rp = liu_p[Tk][0] / liu_p[90][0]
        srp = abs(rp) * np.hypot(liu_p[Tk][1] / liu_p[Tk][0], liu_p[90][1] / liu_p[90][0])
        print(f"    {Tk:3d} K / 90 K: (I10-I01) = {rd:.3f} +/- {srd:.3f} | psi = {rp:.3f} +/- {srp:.3f}")
    assert abs(liu_d[105][0] / liu_d[90][0] - 0.640) < 0.002
    assert abs(liu_d[120][0] / liu_d[90][0] - 0.452) < 0.002
    assert abs(liu_p[120][0] / liu_p[90][0] - 0.458) < 0.002

    # 3. Evaluate representative two-field regimes using exact scipy curve_fit & BFGS:
    def eval_2comp_exact(label, T1, T2, g, lam2_over_lam1, b1, b2, c_ram=(1.0, 0.0)):
        Tp = 0.5 * (T1 + T2 + np.sqrt((T1 - T2) ** 2 + 4.0 * g ** 2))
        Tm = 0.5 * (T1 + T2 - np.sqrt((T1 - T2) ** 2 + 4.0 * g ** 2))
        if np.isinf(lam2_over_lam1):
            u1, u2 = 0.0, 1.0
        else:
            th = np.arctan(lam2_over_lam1)
            u1, u2 = np.cos(th), np.sin(th)
        denom = u1 ** 2 * (Ts - T2) + u2 ** 2 * (Ts - T1) + 2.0 * u1 * u2 * g
        L = np.sqrt((Ts - Tp) * (Ts - Tm) / denom)
        l1, l2 = L * u1, L * u2
        cr = np.array(c_ram, dtype=float)

        def chi_mat(T):
            return np.linalg.inv(np.array([[T - T1, -g], [-g, T - T2]]))

        # Verify exact concavity of diagonal chi_PP^-1 and convexity of cross chi_12^-1 at T=120 K:
        dt = 1e-3; Tchk = 120.0
        c_ram_fn = lambda T: float(cr @ chi_mat(T) @ cr)
        d2_inv_diag = (1.0 / c_ram_fn(Tchk + dt) - 2.0 / c_ram_fn(Tchk) + 1.0 / c_ram_fn(Tchk - dt)) / dt ** 2
        d2_inv_c12 = (1.0 / chi_mat(Tchk + dt)[0, 1] - 2.0 / chi_mat(Tchk)[0, 1] + 1.0 / chi_mat(Tchk - dt)[0, 1]) / dt ** 2
        assert d2_inv_diag <= 1e-6 and abs(d2_inv_c12 - 2.0 / g) < 1e-4

        dPhi = lambda T: float((chi_mat(T) @ np.array([l1, l2]))[0])
        c_el = lambda T: float(np.array([l1, l2]) @ chi_mat(T) @ np.array([l1, l2]))

        T_ram_250 = float(curve_fit(lambda t, A, T0: A / (t - T0), Ts_r250, [c_ram_fn(t) for t in Ts_r250], p0=[1.0, min(Tp, 75.0)])[0][1])
        sl, ic = np.polyfit(Ts_r150, [1.0 / c_ram_fn(t) for t in Ts_r150], 1)
        T_ram_150i = float(-ic / sl)
        assert T_ram_250 <= Tp + 1e-4

        r90_150 = dPhi(90.0) / dPhi(150.0)
        T0_xld_lin = (r90_150 * 90.0 - 150.0) / (r90_150 - 1.0)
        CS_150 = 1.0 - c_el(150.0)  # since c_el(Ts) == 1 identically!
        assert abs(c_el(90.0) - 1.0) < 1e-12

        def solve_free(T):
            def fg(x):
                P, p = x; e = l1 * P + l2 * p
                val = 0.5*(T-T1)*P**2 + 0.5*(T-T2)*p**2 - g*P*p + 0.25*b1*P**4 + 0.25*b2*p**4 - 0.5*e**2
                grad = np.array([(T-T1)*P - g*p + b1*P**3 - l1*e, (T-T2)*p - g*P + b2*p**3 - l2*e])
                return val, grad
            res = minimize(fg, np.array([0.5, 0.5]), jac=True, method="BFGS", options={"gtol": 1e-13})
            P, p = res.x; e = l1 * P + l2 * p
            return (P, p, e) if e >= 0 else (-P, -p, -e)

        def solve_clamp(T, eps):
            def fg(x):
                P, p = x
                val = 0.5*(T-T1)*P**2 + 0.5*(T-T2)*p**2 - g*P*p + 0.25*b1*P**4 + 0.25*b2*p**4 - (l1*P + l2*p)*eps
                grad = np.array([(T-T1)*P - g*p + b1*P**3 - l1*eps, (T-T2)*p - g*P + b2*p**3 - l2*eps])
                return val, grad
            return minimize(fg, np.array([0.1, 0.1]), jac=True, method="BFGS", options={"gtol": 1e-13}).x

        rpost = {}
        for Tsub in [70.0, 50.0]:
            Ps, ps, _ = solve_free(Tsub)
            H = np.array([[Tsub - T1 + 3.0 * b1 * Ps ** 2, -g], [-g, Tsub - T2 + 3.0 * b2 * ps ** 2]])
            rpost[Tsub] = float((np.linalg.inv(H) @ np.array([l1, l2]))[0] / dPhi(90.0))

        _, _, es0 = solve_free(10.0)
        efix = 0.5 * es0
        Pg = [solve_clamp(t, efix)[0] for t in T_fit]
        Tstar_xld = float(curve_fit(lambda t, A, T0: A / (t - T0), T_fit, Pg, p0=[1.0, min(Tp, 75.0)])[0][1])
        p90 = solve_clamp(90.0, efix)[1]
        p105 = solve_clamp(105.0, efix)[1]
        p120 = solve_clamp(120.0, efix)[1]
        p150 = solve_clamp(150.0, efix)[1]
        # Also evaluate with 40% linear thermal strain relaxation between 5 K and 150 K (Liu 2025):
        def eps_rel(T):
            return efix * (1.0 - 0.40 * (T - 5.0) / 145.0) / (1.0 - 0.40 * (90.0 - 5.0) / 145.0)
        p105_r = solve_clamp(105.0, eps_rel(105.0))[1] / p90
        p120_r = solve_clamp(120.0, eps_rel(120.0))[1] / p90
        p150_r = solve_clamp(150.0, eps_rel(150.0))[1] / p90

        Rp_orb = (Tp - T2) / (Tp - Tm)
        print(f"  [{label}]")
        print(f"    T+={Tp:5.2f} K (orb wt R+={Rp_orb:.3f}) | Raman CW[90-250]={T_ram_250:4.1f} K (inv150={T_ram_150i:4.1f} K)")
        print(f"    XLD lin r90/150={r90_150:4.2f} (T0={T0_xld_lin:4.1f} K), finite-eps T*={Tstar_xld:4.1f} K | R70={rpost[70.0]:.3f}, R50={rpost[50.0]:.3f}")
        print(f"    INS fixed (105,120,150)/90=({p105/p90:.3f},{p120/p90:.3f},{p150/p90:.3f}) | relaxed=({p105_r:.3f},{p120_r:.3f},{p150_r:.3f}) | CS(150)/CS0={CS_150:.3f}")
        return dict(Tp=Tp, Rp=Rp_orb, T_ram=T_ram_250, T_ram150=T_ram_150i, r90_150=r90_150, T0_xld=T0_xld_lin,
                    Tstar=Tstar_xld, R70=rpost[70.0], R50=rpost[50.0],
                    ins105=p105/p90, ins120=p120/p90, ins150=p150/p90,
                    ins105_r=p105_r, ins120_r=p120_r, ins150_r=p150_r, CS_150=CS_150)

    print("\n  Full Two-Field Parameter-Space Benchmarks (T_+ free):")
    # (1) Reviewer's exact equal-coupling counterexample (lam1 = lam2):
    m_rev = eval_2comp_exact(
        "1. Reviewer equal-coupling (l2/l1=1, T1=-67, T2=68, g=40, b1=1.3, b2=0.2, Ram=chi11)",
        -67.0, 68.0, 40.0, 1.0, 1.3, 0.2, c_ram=(1.0, 0.0)
    )
    # (2) Orbital-dominated strain coupling (lam2/lam1 = 0.5, T2 > T1):
    m_orbdom = eval_2comp_exact(
        "2. Orbital-dom strain (l2/l1=0.5, T1=-250, T2=68.2, g=67, b1=16.2, b2=1, Ram=chi11)",
        -250.0, 68.2, 67.0, 0.5, 16.2, 1.0, c_ram=(1.0, 0.0)
    )
    # (3) Spin-dominated strain coupling (lam2/lam1 = 5, T2 > T1):
    m_spindom = eval_2comp_exact(
        "3. Spin-dom strain (l2/l1=5, T1=3.7, T2=76.1, g=11.1, b1=37.6, b2=1, Ram=chi11)",
        3.7, 76.1, 11.1, 5.0, 37.6, 1.0, c_ram=(1.0, 0.0)
    )
    # (4) Pure cross-strain with broad shear softening C_S(150)/C_S^0 = 0.66 (l1=0):
    m_cross = eval_2comp_exact(
        "4. Pure cross-strain (l2/l1=inf, T1=10, T2=55, g=16, b1=15, b2=1, Ram=chi11)",
        10.0, 55.0, 16.0, np.inf, 15.0, 1.0, c_ram=(1.0, 0.0)
    )
    # (5) Pure orbital strain (lam2 = 0) with identical-operator Raman = chi_11 (fails T*_XLD):
    m_l2zero = eval_2comp_exact(
        "5. Pure orb-strain (l2/l1=0, T1=-250, T2=77.1, g=52.9, b1=90, b2=1, Ram=chi11) [FAILS]",
        -250.0, 77.1, 52.9, 0.0, 90.0, 1.0, c_ram=(1.0, 0.0)
    )
    # (6) Orbital-led (T1 >= T2) with identical-operator Raman = chi_11 (fails via R_+ >= 1/2 bound):
    m_t1ge = eval_2comp_exact(
        "6. Orbital-led (T1=22.3, T2=20.4, g=23.4, l2/l1=0.5, b1=12.2, b2=1, Ram=chi11) [FAILS]",
        22.3, 20.4, 23.4, 0.5, 12.2, 1.0, c_ram=(1.0, 0.0)
    )
    # (7) Primary-orbital (T1 >> T2, R+=0.94) + pure orbital strain (l2=0) when Raman != XLD (Ram=chi_22):
    m_dist_orb = eval_2comp_exact(
        "7. Primary-orbital + pure orb-strain (l2=0, T1=57.7, T2=-250, g=78.8, Ram=chi22)",
        57.7, -250.0, 78.8, 0.0, 0.02, 1.0, c_ram=(0.0, 1.0)
    )
    # (8) Primary-orbital (T1 >> T2, R+=0.92) + modest orbital-dom strain (l2/l1=0.2, Ram=chi_22):
    m_dist_mod = eval_2comp_exact(
        "8. Primary-orbital + orb-dom strain (l2/l1=0.2, T1=67.8, T2=-21.2, g=29.4, Ram=chi22)",
        67.8, -21.2, 29.4, 0.2, 0.07, 1.0, c_ram=(0.0, 1.0)
    )

    # Assert key revised findings of Module 1C:
    # 1. Reviewer's equal-coupling set reproduces ALL observables including true Liu 2025 INS ratios!
    assert abs(m_rev["Tp"] - 78.96) < 0.05 and abs(m_rev["T_ram"] - 25.5) < 0.2
    assert abs(m_rev["T0_xld"] - 72.6) < 0.2 and abs(m_rev["Tstar"] - 59.0) < 0.2
    assert abs(m_rev["r90_150"] - 4.44) < 0.02 and abs(m_rev["R70"] - 0.314) < 0.005 and abs(m_rev["R50"] - 0.214) < 0.005
    assert abs(m_rev["ins105"] - 0.631) < 0.005 and abs(m_rev["ins120"] - 0.428) < 0.005
    # 2. Orbital-dominated strain (l2/l1 = 0.5) ALSO fits all observables cleanly!
    assert 57.5 < m_orbdom["Tstar"] < 67.5 and m_orbdom["T_ram"] < 30.0 and 0.25 < m_orbdom["ins120"] < 0.65
    # 3. Same-operator pure orbital strain (l2=0) and orbital-led (T1>=T2) both fall short on T*_XLD!
    assert m_l2zero["Tstar"] < 52.0 and m_t1ge["Tstar"] < 45.0
    # 4. Distinct-operator primary-orbital + pure orbital strain (l2=0) reproduces EVERYTHING!
    assert m_dist_orb["Rp"] > 0.90 and 60.0 < m_dist_orb["Tstar"] < 65.0 and m_dist_orb["T_ram"] < 25.0
    assert m_dist_mod["Rp"] > 0.90 and 60.0 < m_dist_mod["Tstar"] < 65.0 and m_dist_mod["T_ram"] < 31.0
    # 5. Shear-modulus diagnostic separates high-T+ equal-coupling (CS150 ~ 0.83) from cross-strain (0.66)!
    assert m_rev["CS_150"] > 0.80 and m_cross["CS_150"] < 0.68
    print(f"  [PASS] Module 1 verified in {time.time()-t0:.2f} s.\n")


# =============================================================================
# MODULE 2: AUDIT OF LIU ET AL. (2025) S=1 J1-K-J2 MODEL (SU(3), LSW, N=8 & N=12 ED)
# =============================================================================
def run_module_2():
    t0 = time.time()
    print("=" * 78)
    print("MODULE 2: S=1 J1-K-J2 AUDIT (SU(3) NO-GO, K2-CANCELLATION, LSW+ZPE, N=8,12 ED)")
    print("=" * 78)

    Sx = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], dtype=float) / np.sqrt(2.0)
    Sy = np.array([[0, -1j, 0], [1j, 0, -1j], [0, 1j, 0]], dtype=complex) / np.sqrt(2.0)
    Sz = np.array([[1, 0, 0], [0, 0, 0], [0, 0, -1]], dtype=float)
    I3 = np.eye(3, dtype=complex)
    SdotS = (np.kron(Sx, Sx) + np.kron(Sy, Sy) + np.kron(Sz, Sz)).real
    SdotS2 = SdotS @ SdotS
    Q_list = [
        Sz @ Sz - (2.0 / 3.0) * I3,
        (Sx @ Sx - Sy @ Sy) / np.sqrt(3.0),
        (Sx @ Sy + Sy @ Sx) / np.sqrt(3.0),
        (Sy @ Sz + Sz @ Sy) / np.sqrt(3.0),
        (Sz @ Sx + Sx @ Sz) / np.sqrt(3.0),
    ]
    Q_std = [np.sqrt(3.0) * q for q in Q_list]
    QdotQ = sum(np.kron(q, q) for q in Q_std).real
    assert np.max(np.abs(QdotQ - (2.0 * SdotS2 + SdotS - (8.0 / 3.0) * np.eye(9)))) < 1e-12

    st_p = np.array([1.0, 0.0, 0.0], dtype=complex)
    st_m = np.array([0.0, 0.0, 1.0], dtype=complex)
    st_z = np.array([0.0, 1.0, 0.0], dtype=complex)
    st_x = (st_m - st_p) / np.sqrt(2.0)
    st_xp = np.array([0.5, 1.0 / np.sqrt(2.0), 0.5], dtype=complex)

    def bond_exp(v1, v2):
        ket = np.kron(v1, v2)
        return float(np.real(ket.conj() @ SdotS @ ket)), float(np.real(ket.conj() @ SdotS2 @ ket))

    e_FM = bond_exp(st_p, st_p)
    e_AF = bond_exp(st_p, st_m)
    e_OR = bond_exp(st_p, st_xp)
    e_FQ = bond_exp(st_z, st_z)
    e_AQ = bond_exp(st_x, st_z)
    assert np.allclose(e_FM, (1.0, 1.0))
    assert np.allclose(e_AF, (-1.0, 2.0))
    assert np.allclose(e_OR, (0.0, 1.25))
    assert np.allclose(e_FQ, (0.0, 2.0))
    assert np.allclose(e_AQ, (0.0, 1.0))

    print("\n(2A) Exact Quantum S=1 SU(3) Site-Factorized Energies & K2-Cancellation Theorem:")
    print(f"  Verified S=1 bond expectations (<S.S>, <(S.S)^2>): FM={e_FM}, AF={e_AF}, Orth={e_OR}, FQ={e_FQ}, AFQ={e_AQ}")

    def su3_energies(J1, J2, J3, K1, K2, K3):
        return {
            "Neel (pi,pi)":   -2*J1 + 2*J2 + 2*J3 + 4.00*K1 + 2.0*K2 + 2.0*K3,
            "CAFM (pi,0)":    -2*J2 + 2*J3        + 3.00*K1 + 4.0*K2 + 2.0*K3,
            "AFM* (pi/2,pi)": -1*J1               + 3.25*K1 + 2.5*K2 + 3.0*K3,
            "FQ (0,0)":                             4.00*K1 + 4.0*K2 + 4.0*K3,
            "AFQ (pi,0)":                           3.00*K1 + 2.0*K2 + 4.0*K3,
        }

    J1_f, K_f, J2_f = 29.9, 11.9, 11.0
    K3_crit_neel = -(J1_f - J2_f + 0.5 * K_f)
    K2_crit_fq = 0.5 * K_f
    print(f"  Liu (2025) FeSe fit: J1={J1_f}, K={K_f}, J2={J2_f} meV (J2/J1={J2_f/J1_f:.3f}, K/J1={K_f/J1_f:.3f})")
    print("  Exact K2-cancellation theorem: dE(AFQ - Neel)/dK2 == 0 identically!")
    print("  Exact stabilization bounds for (pi,0) AFQ at Liu (2025) FeSe (J3=0):")
    print(f"    vs Neel : -K3 > J1 - J2 + |K1|/2 = {-K3_crit_neel:.2f} meV ({-K3_crit_neel/K_f:.2f} * |K1|)")
    print(f"    vs FQ   :  K2 > |K1|/2           = {K2_crit_fq:.2f} meV")
    print(f"    vs CAFM :  K2 - K3 > J2          = {J2_f:.1f} meV")
    print(f"    vs AFM* : -K3 + K2/2 > J1 + |K1|/4 = {J1_f + 0.25*K_f:.3f} meV")

    for lbl, K2v, K3v in [("Minimal K2=K3=0", 0.0, 0.0), ("Hu20 -K1=K2=-K3=K", K_f, -K_f),
                          ("Beyond bound K2=11.9, K3=-28", K_f, -28.0)]:
        en = su3_energies(J1_f, J2_f, 0.0, -K_f, K2v, K3v)
        assert abs((en["AFQ (pi,0)"] - en["Neel (pi,pi)"]) - (2*J1_f - 2*J2_f + K_f + 2*K3v)) < 1e-12
        if abs(K2v - K_f) < 1e-12 and abs(K3v + K_f) < 1e-12:
            assert abs((en["AFM* (pi/2,pi)"] - en["Neel (pi,pi)"]) - (J1_f - 2*J2_f + 0.25*K_f)) < 1e-12
        win = min(en, key=en.get)
        print(f"  SU(3) [{lbl:28s}]: Neel={en['Neel (pi,pi)']:+6.2f}, CAFM={en['CAFM (pi,0)']:+6.2f}, "
              f"AFM*={en['AFM* (pi/2,pi)']:+6.2f}, FQ={en['FQ (0,0)']:+6.2f}, AFQ={en['AFQ (pi,0)']:+6.2f} => {win}")
    en_min = su3_energies(J1_f, J2_f, 0.0, -K_f, 0.0, 0.0)
    assert abs((en_min["AFQ (pi,0)"] - en_min["FQ (0,0)"]) - K_f) < 1e-12
    assert abs((en_min["AFQ (pi,0)"] - en_min["CAFM (pi,0)"]) - 2.0 * J2_f) < 1e-12
    assert en_min["Neel (pi,pi)"] < en_min["CAFM (pi,0)"] - 27.0

    print("\n(2B) Classical & LSW Zero-Point Energy Audit at Liu (2025) FeSe:")
    J1a, J1b = J1_f + 2.0 * K_f, J1_f - 2.0 * K_f
    Nq = 128
    qs = np.linspace(0.0, 2.0 * np.pi, Nq, endpoint=False)
    QX, QY = np.meshgrid(qs, qs, indexing="ij")
    A_st = 2.0 * (J1a - J1b * (1.0 - np.cos(QY)) + 2.0 * J2_f)
    B_st = 2.0 * (J1a * np.cos(QX) + 2.0 * J2_f * np.cos(QX) * np.cos(QY))
    rad_st = A_st ** 2 - B_st ** 2
    assert rad_st.min() >= -1e-10
    w_pi_pi2 = float(np.sqrt(max(0.0, (2*(J1a - J1b + 2*J2_f))**2 - (-2*J1a)**2)))
    w_pi_pi  = float(np.sqrt(max(0.0, (2*(J1a - 2*J1b + 2*J2_f))**2 - (-2*J1a + 4*J2_f)**2)))
    E_st_cl = -2.0 * J2_f - 2.0 * K_f
    ZPE_st = float(0.5 * np.mean(np.sqrt(np.maximum(rad_st, 0.0)) - A_st))

    A_ne = 4.0 * J1a - 4.0 * J2_f * (1.0 - np.cos(QX) * np.cos(QY))
    B_ne = 2.0 * J1a * (np.cos(QX) + np.cos(QY))
    rad_ne = A_ne ** 2 - B_ne ** 2
    assert rad_ne.min() >= -1e-10
    E_ne_cl = -2.0 * J1_f + 2.0 * J2_f - 2.0 * K_f
    ZPE_ne = float(0.5 * np.mean(np.sqrt(np.maximum(rad_ne, 0.0)) - A_ne))
    dE_cl = E_st_cl - E_ne_cl
    dE_lsw = (E_st_cl + ZPE_st) - (E_ne_cl + ZPE_ne)
    print(f"  Stripe LSW locally metastable (2*J2 - J1b = {2*J2_f - J1b:+.1f} meV > 0): "
          f"w(pi,pi/2)={w_pi_pi2:.2f} meV, w(pi,pi)={w_pi_pi:.2f} meV")
    print(f"  Classical: E_Neel={E_ne_cl:.2f}, E_Stripe={E_st_cl:.2f} => Neel wins by {dE_cl:+.2f} meV/Fe")
    print(f"  LSW + ZPE: E_Neel={E_ne_cl+ZPE_ne:.2f} (ZPE={ZPE_ne:.2f}), E_Stripe={E_st_cl+ZPE_st:.2f} (ZPE={ZPE_st:.2f}) "
          f"=> Neel advantage WIDENS to {dE_lsw:+.2f} meV/Fe!")
    assert abs(dE_cl - 15.80) < 0.05 and dE_lsw > 21.8

    def build_torus(T1, T2):
        M = np.array([[T1[0], T2[0]], [T1[1], T2[1]]], dtype=float)
        N_s = int(round(abs(np.linalg.det(M))))
        Minv = np.linalg.inv(M)
        sites, idx_map = [], {}
        R = int(max(abs(T1[0]) + abs(T2[0]), abs(T1[1]) + abs(T2[1]))) + 2
        for x in range(-R, R + 1):
            for y in range(-R, R + 1):
                uv = Minv @ np.array([x, y], dtype=float)
                u, v = uv[0] - np.floor(uv[0] + 1e-10), uv[1] - np.floor(uv[1] + 1e-10)
                key = (round(u, 7), round(v, 7))
                if key not in idx_map:
                    idx_map[key] = len(sites)
                    sites.append((x, y))
        assert len(sites) == N_s
        def wrap(x, y):
            uv = Minv @ np.array([x, y], dtype=float)
            u, v = uv[0] - np.floor(uv[0] + 1e-10), uv[1] - np.floor(uv[1] + 1e-10)
            return idx_map[(round(u, 7), round(v, 7))]
        b1, b2, b3 = [], [], []
        for i, (x, y) in enumerate(sites):
            for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]: b1.append((i, wrap(x + dx, y + dy)))
            for dx, dy in [(1, 1), (1, -1), (-1, 1), (-1, -1)]: b2.append((i, wrap(x + dx, y + dy)))
            for dx, dy in [(2, 0), (-2, 0), (0, 2), (0, -2)]: b3.append((i, wrap(x + dx, y + dy)))
        return sites, b1, b2, b3

    def build_sz0_basis(N_s):
        res = []
        pow3 = [3 ** i for i in range(N_s)]
        def rec(pos, s_rem, val):
            left = N_s - pos
            if abs(s_rem) > left:
                return
            if pos == N_s:
                res.append(val)
                return
            p3 = pow3[pos]
            rec(pos + 1, s_rem - 1, val)
            rec(pos + 1, s_rem,     val + p3)
            rec(pos + 1, s_rem + 1, val + 2 * p3)
        rec(0, 0, 0)
        arr = np.array(res, dtype=np.int64)
        arr.sort()
        return arr

    def build_bond_op(N_s, basis, bonds, op2_mat):
        dim = len(basis)
        pow3 = 3 ** np.arange(N_s, dtype=np.int64)
        trits = (basis[:, None] // pow3[None, :]) % 3
        pair_w = {}
        for i, j in bonds:
            if i == j:
                continue
            a, b = (i, j) if i < j else (j, i)
            pair_w[(a, b)] = pair_w.get((a, b), 0.0) + 0.5
        nz = []
        for t1 in range(3):
            for t2 in range(3):
                r = 3 * t1 + t2
                for u1 in range(3):
                    for u2 in range(3):
                        c = 3 * u1 + u2
                        if abs(op2_mat[r, c]) > 1e-12 and (t1 + t2 == u1 + u2):
                            nz.append((t1, t2, u1, u2, op2_mat[r, c]))
        rows_l, cols_l, vals_l = [], [], []
        for (i, j), w in pair_w.items():
            ti, tj = trits[:, i], trits[:, j]
            for t1, t2, u1, u2, mel in nz:
                cols = np.where((ti == u1) & (tj == u2))[0]
                if len(cols) == 0:
                    continue
                new_vals = basis[cols] + (t1 - u1) * pow3[i] + (t2 - u2) * pow3[j]
                rows = np.searchsorted(basis, new_vals)
                rows_l.append(rows)
                cols_l.append(cols)
                vals_l.append(np.full(len(cols), w * mel))
        return csr_matrix((np.concatenate(vals_l), (np.concatenate(rows_l), np.concatenate(cols_l))), shape=(dim, dim))

    def run_ed_cluster(name, T1, T2, models):
        sites, b1, b2, b3 = build_torus(T1, T2)
        N_s = len(sites)
        basis = build_sz0_basis(N_s)
        H_J1 = build_bond_op(N_s, basis, b1, SdotS)
        H_K1 = build_bond_op(N_s, basis, b1, SdotS2)
        H_J2 = build_bond_op(N_s, basis, b2, SdotS)
        H_K2 = build_bond_op(N_s, basis, b2, SdotS2)
        H_J3 = build_bond_op(N_s, basis, b3, SdotS)
        H_K3 = build_bond_op(N_s, basis, b3, SdotS2)
        S0_ops = [None if j == 0 else build_bond_op(N_s, basis, [(0, j), (j, 0)], SdotS) for j in range(N_s)]
        Q0_ops = [None if j == 0 else build_bond_op(N_s, basis, [(0, j), (j, 0)], QdotQ) for j in range(N_s)]
        r0 = np.array(sites[0])
        print(f"\n(2C) Exact Quantum S=1 Lanczos ED on {name} (N={N_s}, Sz=0 dim={len(basis)}):")
        out = {}
        for tag, J1, J2, J3, K1, K2, K3 in models:
            H = J1 * H_J1 + K1 * H_K1 + J2 * H_J2 + K2 * H_K2 + J3 * H_J3 + K3 * H_K3
            ev, vec = eigsh(H, k=2, which="SA", tol=1e-9)
            idx = np.argsort(ev)
            psi = vec[:, idx[0]]
            cS = np.array([2.0] + [float(psi @ (S0_ops[j] @ psi)) for j in range(1, N_s)])
            cQ = np.array([16.0 / 3.0] + [float(psi @ (Q0_ops[j] @ psi)) for j in range(1, N_s)])
            def sf(corr, q):
                return sum(corr[j] * np.cos(q[0] * (sites[j][0] - r0[0]) + q[1] * (sites[j][1] - r0[1])) for j in range(N_s)) / N_s
            mS_pp = sf(cS, (np.pi, np.pi))
            mS_p0 = 0.5 * (sf(cS, (np.pi, 0.0)) + sf(cS, (0.0, np.pi)))
            mQ_00 = sf(cQ, (0.0, 0.0))
            mQ_p0 = 0.5 * (sf(cQ, (np.pi, 0.0)) + sf(cQ, (0.0, np.pi)))
            out[tag] = (ev[idx[0]] / N_s, mS_pp, mS_p0, mQ_00, mQ_p0)
            print(f"  {tag:36s}: E0/N={ev[idx[0]]/N_s:+7.2f} | "
                  f"mS^2(pi,pi)={mS_pp:.3f}, mS^2(pi,0)={mS_p0:.3f} | "
                  f"mQ^2(0,0)={mQ_00:.3f}, mQ^2(pi,0)={mQ_p0:.3f}")
        return out

    models_N8 = [
        ("FeSe Liu25 minimal (K2=K3=0)",      29.9, 11.0, 0.0, -11.9,  0.0,   0.0),
        ("FeSe Liu25 + Hu20 (-K1=K2=-K3=K)",  29.9, 11.0, 0.0, -11.9, 11.9, -11.9),
        ("FeSe Liu25 + K2=11.9, K3=-28",      29.9, 11.0, 0.0, -11.9, 11.9, -28.0),
        ("NaFeAs Liu25 minimal (K2=K3=0)",    28.8, 13.4, 0.0, -11.2,  0.0,   0.0),
        ("BaFe2As2 Liu25 minimal (K2=K3=0)",  23.5, 15.0, 0.0, -16.1,  0.0,   0.0),
        ("Hu20 CAFM benchmark (J2=1.5,K=0.4)",20.0, 30.0, 0.0,  -8.0,  8.0,  -8.0),
        ("Hu20 AFQ benchmark (J2=1.5,K=0.8)", 20.0, 30.0, 0.0, -16.0, 16.0, -16.0),
    ]
    ed8 = run_ed_cluster("C4-symmetric torus (2,2)x(2,-2)", (2, 2), (2, -2), models_N8)

    models_N12 = [
        ("FeSe Liu25 minimal (K2=K3=0)",      29.9, 11.0, 0.0, -11.9,  0.0,   0.0),
        ("FeSe Liu25 + Hu20 (-K1=K2=-K3=K)",  29.9, 11.0, 0.0, -11.9, 11.9, -11.9),
        ("FeSe Liu25 + K2=11.9, K3=-28",      29.9, 11.0, 0.0, -11.9, 11.9, -28.0),
        ("Hu20 CAFM benchmark (J2=1.5,K=0.4)",20.0, 30.0, 0.0,  -8.0,  8.0,  -8.0),
        ("Hu20 AFQ benchmark (J2=1.5,K=0.8)", 20.0, 30.0, 0.0, -16.0, 16.0, -16.0),
    ]
    ed12 = run_ed_cluster("12-site torus (2,2)x(2,-4)", (2, 2), (2, -4), models_N12)

    assert ed12["Hu20 CAFM benchmark (J2=1.5,K=0.4)"][2] > 5.0 * ed12["Hu20 CAFM benchmark (J2=1.5,K=0.4)"][1]
    assert ed12["Hu20 AFQ benchmark (J2=1.5,K=0.8)"][4] > 0.85 and ed12["Hu20 AFQ benchmark (J2=1.5,K=0.8)"][1] < 0.12
    assert ed8["FeSe Liu25 minimal (K2=K3=0)"][1] > 9.0 * ed8["FeSe Liu25 minimal (K2=K3=0)"][2]
    assert ed12["FeSe Liu25 minimal (K2=K3=0)"][1] > 12.0 * ed12["FeSe Liu25 minimal (K2=K3=0)"][2]
    assert ed12["FeSe Liu25 + Hu20 (-K1=K2=-K3=K)"][1] > 12.0 * ed12["FeSe Liu25 + Hu20 (-K1=K2=-K3=K)"][2]
    assert ed8["FeSe Liu25 + K2=11.9, K3=-28"][4] > 1.0 and ed8["FeSe Liu25 + K2=11.9, K3=-28"][1] < 0.05
    assert ed12["FeSe Liu25 + K2=11.9, K3=-28"][4] > 0.70 and ed12["FeSe Liu25 + K2=11.9, K3=-28"][1] < 0.20
    print(f"  [PASS] Module 2 verified in {time.time()-t0:.2f} s.\n")


# =============================================================================
# MODULE 3: MICROSCOPIC 2-Fe 10-ORBITAL 3D BULK FeSe AUDIT (TRS + 2-Fe RPA + AL)
# =============================================================================
def run_module_3():
    t0 = time.time()
    print("=" * 78)
    print("MODULE 3: 2-Fe 10-ORBITAL 3D BULK FeSe AUDIT (REAL-ORBITAL TRS, 2-Fe RPA, AL)")
    print("=" * 78)

    # Atomic orbital angular momentum operators in the REAL Fe 3d basis:
    # [0: d_xy, 1: d_{x^2-y^2}, 2: d_xz, 3: d_yz, 4: d_{z^2}] (Rhodes et al. 2021 SI Eqs. 45-47).
    lx = np.array([[0, 0, -1j, 0, 0], [0, 0, 0, 1j, 0], [1j, 0, 0, 0, 0],
                   [0, -1j, 0, 0, -np.sqrt(3)*1j], [0, 0, 0, np.sqrt(3)*1j, 0]], dtype=complex)
    ly = np.array([[0, 0, 0, 1j, 0], [0, 0, 1j, 0, 0], [0, -1j, 0, 0, np.sqrt(3)*1j],
                   [-1j, 0, 0, 0, 0], [0, 0, -np.sqrt(3)*1j, 0, 0]], dtype=complex)
    lz = np.array([[0, 2j, 0, 0, 0], [-2j, 0, 0, 0, 0], [0, 0, 0, -1j, 0],
                   [0, 0, 1j, 0, 0], [0, 0, 0, 0, 0]], dtype=complex)
    I2 = np.eye(2, dtype=complex); I5 = np.eye(5, dtype=complex)
    sx = np.array([[0, 1], [1, 0]], dtype=complex)
    sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
    sz = np.array([[1, 0], [0, -1]], dtype=complex)
    Sx10 = 0.5 * np.kron(sx, I5); Sy10 = 0.5 * np.kron(sy, I5); Sz10 = 0.5 * np.kron(sz, I5)
    Lx10 = np.kron(I2, lx); Ly10 = np.kron(I2, ly); Lz10 = np.kron(I2, lz)

    # Verify exact SU(2) orbital angular momentum algebra and [J_i, L.S] = 0:
    assert np.max(np.abs((lx @ ly - ly @ lx) - 1j * lz)) < 1e-14
    assert np.max(np.abs((ly @ lz - lz @ ly) - 1j * lx)) < 1e-14
    assert np.max(np.abs((lz @ lx - lx @ lz) - 1j * ly)) < 1e-14
    assert np.allclose(np.linalg.eigvalsh(lx @ lx + ly @ ly + lz @ lz), 6.0)
    LdotS = Lx10 @ Sx10 + Ly10 @ Sy10 + Lz10 @ Sz10
    for Li, Si in [(Lx10, Sx10), (Ly10, Sy10), (Lz10, Sz10)]:
        Ji = Li + Si
        assert np.max(np.abs(Ji @ LdotS - LdotS @ Ji)) < 1e-14

    # Eschrig & Koepernik (PRB 80, 104503, 2009, Eq. 6) phase-rotated site-orbital basis:
    #   Fe1 (+): [xy, x^2-y^2, +i*xz, +i*yz, z^2] = D_+ * [real 3d orbitals]
    #   Fe2 (-): [xy, x^2-y^2, -i*xz, -i*yz, z^2] = D_- * [real 3d orbitals]
    # Transforming H_10^real = D_10 H_10^EK D_10^dag restores exact real-orbital TRS
    # H_10^real(-k) = (H_10^real(k))^* and exact 2-Fe glide-folded L_x, L_y couplings!
    d_p = np.array([1.0, 1.0, 1j, 1j, 1.0], dtype=complex)
    d_m = np.array([1.0, 1.0, -1j, -1j, 1.0], dtype=complex)
    d10 = np.concatenate([d_p, d_m])

    def build_H_blocks(kx, ky, kz=0.0):
        k1 = kx + ky; k2 = -kx + ky
        ck1, ck2 = np.cos(k1), np.cos(k2); sk1, sk2 = np.sin(k1), np.sin(k2)
        ckx, cky = np.cos(kx), np.cos(ky); skx, sky = np.sin(kx), np.sin(ky)
        c2kx, c2ky = np.cos(2*kx), np.cos(2*ky); s2kx, s2ky = np.sin(2*kx), np.sin(2*ky)
        ckz, skz = np.cos(kz), np.sin(kz); epkz, emkz = np.exp(1j*kz), np.exp(-1j*kz)
        t11_11=0.01818; t10_16=-0.03133; t11_33=0.02433; t20_11=0.00093; t21_16=-0.00231; t20_33=0.00096
        t11_13=-0.01226j; t10_18=0.11516j; t02_33=-0.00717; t11_15=-0.01817; t10_27=-0.04988; t22_33=0.00758
        t11_22=-0.01669; t10_29=-0.09492j; t10_38=0.00868; t11_23=0.01484j; t10_2_10=0.059659; t21_38=-0.00493
        t11_34=0.01650; t11_35=0.00569j; t10_4_10=-0.00902j; t10_49=0.05023; t21_49=-0.00008
        eps1=0.03405; eps2=0.0200; eps3=0.00310; eps4=0.00310; eps5=-0.19398
        t101_16=0.00270; t001_11=0.0; t201_14=0.00950j; t121_16=-0.00283; t111_11=0.0; t101_19=0.00333j
        t101_18=0.00150j; t201_11=0.00013; t121_19=0.00517j; t001_33=0.00183; t101_38=0.00300; t121_49=0.00100
        t201_33=-0.00133; t121_38=-0.00050; t101_49=0.00217; t021_33=0.00333; t101_39=0.00250

        shape = kx.shape
        Hpp = np.zeros(shape + (5, 5), dtype=complex)
        Hpm = np.zeros(shape + (5, 5), dtype=complex)
        Hpp[...,0,0] = eps1 + 2*t11_11*(ck1+ck2) + 2*t20_11*(np.cos(2*k1)+np.cos(2*k2)) + (2*t001_11+4*t111_11*(ck1+ck2)+4*t201_11*(c2kx+c2ky))*ckz
        Hpp[...,0,2] = 2j*t11_13*(sk1-sk2) - 4*t201_14*s2ky*skz
        Hpp[...,0,3] = 2j*t11_13*(sk1+sk2) - 4*t201_14*s2kx*skz
        Hpp[...,0,4] = 2*t11_15*(ck1-ck2)
        Hpp[...,1,1] = eps2 + 2*t11_22*(ck1+ck2)
        Hpp[...,1,2] = 2j*t11_23*(sk1+sk2)
        Hpp[...,1,3] = 2j*t11_23*(-sk1+sk2)
        Hpp[...,2,2] = eps3 + 2*t11_33*(ck1+ck2) + 2*t20_33*c2kx + 2*t02_33*c2ky + 4*t22_33*c2kx*c2ky + (2*t001_33+4*t201_33*c2kx+4*t021_33*c2ky)*ckz
        Hpp[...,2,3] = 2*t11_34*(ck1-ck2)
        Hpp[...,2,4] = 2j*t11_35*(sk1+sk2)
        Hpp[...,3,3] = eps4 + 2*t11_33*(ck1+ck2) + 2*t02_33*c2kx + 2*t20_33*c2ky + 4*t22_33*c2kx*c2ky + (2*t001_33+4*t021_33*c2kx+4*t201_33*c2ky)*ckz
        Hpp[...,3,4] = 2j*t11_35*(sk1-sk2)
        Hpp[...,4,4] = eps5

        Hpm[...,0,0] = 2*t10_16*(ckx+cky) + 2*t21_16*((ck1+ck2)*(ckx+cky)-sk1*(skx+sky)+sk2*(skx-sky)) + 4*t101_16*(ckx+cky)*ckz + 2*t121_16*((np.cos(k1+ky)+np.cos(k1+kx))*epkz+(np.cos(k2+ky)+np.cos(k2-kx))*emkz)
        Hpm[...,0,2] = 2j*t10_18*skx - 4*(t101_18*skx+t101_19*sky)*skz + 2j*t121_19*(np.sin(k1+ky)*epkz-np.sin(k2+ky)*emkz)
        Hpm[...,0,3] = 2j*t10_18*sky - 4*(t101_19*skx+t101_18*sky)*skz + 2j*t121_19*(np.sin(k1+kx)*epkz+np.sin(k2-kx)*emkz)
        Hpm[...,1,1] = 2*t10_27*(ckx+cky)
        Hpm[...,1,2] = -2j*t10_29*sky
        Hpm[...,1,3] = 2j*t10_29*skx
        Hpm[...,1,4] = 2*t10_2_10*(ckx-cky)
        Hpm[...,2,2] = 2*t10_38*ckx+2*t10_49*cky + 2*t21_38*((ck1+ck2)*ckx-(sk1-sk2)*skx) + 2*t21_49*((ck1+ck2)*cky-(sk1+sk2)*sky) + 4*(t101_38*ckx+t101_49*cky)*ckz + 2*t121_38*(np.cos(k1+kx)*epkz+np.cos(k2-kx)*emkz) + 2*t121_49*(np.cos(k1+ky)*epkz+np.cos(k2+ky)*emkz)
        Hpm[...,2,3] = 4j*t101_39*(ckx+cky)*skz
        Hpm[...,2,4] = 2j*t10_4_10*sky
        Hpm[...,3,3] = 2*t10_49*ckx+2*t10_38*cky + 2*t21_49*((ck1+ck2)*ckx-(sk1-sk2)*skx) + 2*t21_38*((ck1+ck2)*cky-(sk1+sk2)*sky) + 4*(t101_49*ckx+t101_38*cky)*ckz + 2*t121_49*(np.cos(k1+kx)*epkz+np.cos(k2-kx)*emkz) + 2*t121_38*(np.cos(k1+ky)*epkz+np.cos(k2+ky)*emkz)
        Hpm[...,3,4] = 2j*t10_4_10*skx
        for i in range(5):
            for j in range(i + 1, 5):
                Hpp[..., j, i] = np.conj(Hpp[..., i, j])
                Hpm[..., j, i] = Hpm[..., i, j]
        return Hpp, Hpm

    def build_H5_real(kx, ky, kz=0.0):
        """1-Fe 5-orbital block in physical real-orbital basis (D_+ restored; valid for SOC=0)."""
        Hpp, Hpm = build_H_blocks(kx, ky, kz)
        return (Hpp - Hpm) * (d_p[:, None] * d_p.conj()[None, :])

    def build_H10_real(kx, ky, kz=0.0, Phi_h=0.0, Phi_e=0.0, Phi_4=0.0, dExy=0.0, Phi_1=0.0):
        """Exact 2-Fe 10-orbital Hamiltonian in the physical real-orbital Fe1(+) (+) Fe2(-) basis.
        In Eschrig-Koepernik blocks, on-site terms enter Hpp and NN bond terms (proportional to
        cos(kx) +/- cos(ky), odd under k -> k+(pi,pi)) enter -Hpm so that Hpp - Hpm = H_5(k)
        and Hpp + Hpm = H_5(k+(pi,pi)) receive identical momentum-space nematic form factors
        (Rhodes et al. 2021 Table 1) before D_10 transforms to real orbitals.
        """
        Hpp, Hpm = build_H_blocks(kx, ky, kz)
        sf = 0.5 * (np.cos(kx) + np.cos(ky))
        df = 0.5 * (np.cos(kx) - np.cos(ky))
        if Phi_1 != 0.0:
            Hpp[..., 2, 2] += Phi_1; Hpp[..., 3, 3] -= Phi_1
        if dExy != 0.0:
            Hpp[..., 0, 0] += dExy
        if Phi_h != 0.0:
            Hpm[..., 2, 2] -= Phi_h * sf; Hpm[..., 3, 3] += Phi_h * sf
        if Phi_e != 0.0:
            Hpm[..., 2, 2] -= Phi_e * df; Hpm[..., 3, 3] -= Phi_e * df
        if Phi_4 != 0.0:
            Hpm[..., 0, 0] -= Phi_4 * df
        H10 = np.zeros(kx.shape + (10, 10), dtype=complex)
        H10[..., :5, :5] = Hpp; H10[..., :5, 5:] = Hpm
        H10[..., 5:, :5] = Hpm.conj(); H10[..., 5:, 5:] = Hpp.conj()
        return H10 * (d10[:, None] * d10.conj()[None, :])

    Lx10_2 = np.kron(I2, lx); Ly10_2 = np.kron(I2, ly); Lz10_2 = np.kron(I2, lz)

    def build_H20_real(kx, ky, kz=0.0, Phi_h=0.0, Phi_e=0.0, Phi_4=0.0, dExy=0.0, Phi_1=0.0,
                       lam_z=0.019, lam_xy=0.005):
        H10 = build_H10_real(kx, ky, kz, Phi_h, Phi_e, Phi_4, dExy, Phi_1)
        H20 = np.zeros(kx.shape + (20, 20), dtype=complex)
        H20[..., :10, :10] = H10 + 0.5 * lam_z * Lz10_2
        H20[..., 10:, 10:] = H10 - 0.5 * lam_z * Lz10_2
        H20[..., :10, 10:] = 0.5 * lam_xy * (Lx10_2 - 1j * Ly10_2)
        H20[..., 10:, :10] = 0.5 * lam_xy * (Lx10_2 + 1j * Ly10_2)
        return H20

    # -------------------------------------------------------------------------
    # 3A. Exact Symmetry, Eschrig-Koepernik TRS Restoration, Fock-Space Kanamori
    #     Vertex Check, and Explicit Crystal-Axis (x || a, y || b) Justification
    # -------------------------------------------------------------------------
    kx_t, ky_t, kz_t = np.array([0.37]), np.array([1.12]), 0.43
    Hpp_p, Hpm_p = build_H_blocks(kx_t, ky_t, kz_t)
    Hpp_m, Hpm_m = build_H_blocks(-kx_t, -ky_t, -kz_t)
    H10_ek_p = np.block([[Hpp_p[0], Hpm_p[0]], [Hpm_p[0].conj(), Hpp_p[0].conj()]])
    H10_ek_m = np.block([[Hpp_m[0], Hpm_m[0]], [Hpm_m[0].conj(), Hpp_m[0].conj()]])
    trs_err_raw_ek = float(np.max(np.abs(H10_ek_m - H10_ek_p.conj())))
    H10_rp = build_H10_real(kx_t, ky_t, kz_t, 0.015, -0.026, 0.045, 0.040)[0]
    H10_rm = build_H10_real(-kx_t, -ky_t, -kz_t, 0.015, -0.026, 0.045, 0.040)[0]
    trs_err_real = float(np.max(np.abs(H10_rm - H10_rp.conj())))
    H20_rp = build_H20_real(kx_t, ky_t, kz_t, 0.015, -0.026, 0.045, 0.040, lam_z=0.020, lam_xy=0.020)[0]
    H20_rm = build_H20_real(-kx_t, -ky_t, -kz_t, 0.015, -0.026, 0.045, 0.040, lam_z=0.020, lam_xy=0.020)[0]
    Tmat20 = np.kron(1j * sy, np.eye(10))
    trs_err_soc20 = float(np.max(np.abs(Tmat20 @ H20_rm.conj() @ Tmat20.conj().T - H20_rp)))
    ev20_t = np.linalg.eigvalsh(H20_rp)
    kramers_err = float(np.max(np.abs(ev20_t[0::2] - ev20_t[1::2])))
    assert trs_err_raw_ek > 0.40  # Raw EK phase basis violates real-orbital TRS by 0.440 eV!
    assert trs_err_real < 1e-15 and trs_err_soc20 < 1e-15 and kramers_err < 1e-14

    # Verify 10-orb / 5-orb folding at kz = 0, pi (SOC=0):
    for kz_f in [0.0, np.pi]:
        e10 = np.sort(np.linalg.eigvalsh(build_H10_real(kx_t, ky_t, kz_f)[0]))
        e5 = np.sort(np.concatenate([np.linalg.eigvalsh(build_H5_real(kx_t, ky_t, kz_f)[0]),
                                     np.linalg.eigvalsh(build_H5_real(kx_t + np.pi, ky_t + np.pi, kz_f)[0])]))
        assert np.max(np.abs(e10 - e5)) < 1e-14

    # Verify Kanamori spin-orbital RPA interaction vertex V_mat against exact 1-site 2-orbital Fock space!
    def kanamori_matrices(U_hub, J_over_U):
        J = J_over_U * U_hub; Up = U_hub - 2.0 * J; Jp = J
        Gs = np.zeros((25, 25)); Gc = np.zeros((25, 25))
        for l1 in range(5):
            for l2 in range(5):
                r = 5 * l1 + l2
                for l3 in range(5):
                    for l4 in range(5):
                        c = 5 * l3 + l4
                        if l1 == l2 == l3 == l4: Gs[r, c] = U_hub; Gc[r, c] = -U_hub
                        elif l1 == l3 and l2 == l4 and l1 != l2: Gs[r, c] = Up; Gc[r, c] = Up - 2.0 * J
                        elif l1 == l2 and l3 == l4 and l1 != l3: Gs[r, c] = J; Gc[r, c] = -2.0 * Up + J
                        elif l1 == l4 and l2 == l3 and l1 != l2: Gs[r, c] = Jp; Gc[r, c] = -Jp
        return Gs, Gc

    Gs_sig = sum(np.einsum("ab,dc->abcd", s, s) for s in [sx, sy, sz])
    del_del = np.einsum("ab,dc->abcd", I2, I2)

    # Exact 1-site 2-orbital Fock-space check of V_mat (confirming spin = U+J, orbital L = U'-J):
    def _c_fock(mode):
        mat = np.zeros((16, 16), dtype=complex)
        for st in range(16):
            if (st >> mode) & 1:
                mat[st ^ (1 << mode), st] = (-1.0) ** bin(st & ((1 << mode) - 1)).count("1")
        return mat
    cf = [_c_fock(m) for m in range(4)]; cdf = [op.conj().T for op in cf]
    Ut, Jt = 1.0, 0.2; Upt = Ut - 2.0 * Jt
    H_k2 = np.zeros((16, 16), dtype=complex)
    for m in range(2):
        for s in range(2):
            H_k2 += 0.5 * Ut * cdf[2*s+m] @ cdf[2*(1-s)+m] @ cf[2*(1-s)+m] @ cf[2*s+m]
        for n in range(2):
            if m == n: continue
            for s in range(2):
                for sp in range(2):
                    H_k2 += 0.5 * Upt * cdf[2*s+m] @ cdf[2*sp+n] @ cf[2*sp+n] @ cf[2*s+m]
                    H_k2 += 0.5 * Jt  * cdf[2*s+n] @ cdf[2*sp+m] @ cf[2*sp+n] @ cf[2*s+m]
                H_k2 += 0.5 * Jt * cdf[2*s+m] @ cdf[2*(1-s)+m] @ cf[2*(1-s)+n] @ cf[2*s+n]
    vac = np.zeros(16, dtype=complex); vac[0] = 1.0
    V_fock = np.zeros((16, 16), dtype=complex)
    for a in range(4):
        for b in range(4):
            for c_ in range(4):
                for d in range(4):
                    V_fock[4*b+a, 4*d+c_] = -np.vdot(cdf[a] @ cdf[c_] @ vac, H_k2 @ (cdf[b] @ cdf[d] @ vac))
    V_fock_rpa = V_fock.reshape(4, 4, 4, 4).transpose(1, 0, 2, 3).reshape(16, 16)
    Gs2, Gc2 = kanamori_matrices(Ut, Jt / Ut)
    Us2 = Gs2.reshape(5, 5, 5, 5)[:2, :2, :2, :2]; Uc2 = (-Gc2).reshape(5, 5, 5, 5)[:2, :2, :2, :2]
    V_code2 = (0.5 * np.einsum("abcd,pqrs->apbqcrds", Gs_sig, Us2)
               - 0.5 * np.einsum("abcd,pqrs->apbqcrds", del_del, Uc2)).reshape(16, 16)
    v_fock_err = float(np.max(np.abs(V_code2 - V_fock_rpa)))
    assert v_fock_err < 1e-14

    print("\n(3A) Exact Symmetry, Eschrig-Koepernik Real-Orbital TRS, Kanamori Vertex & Axis Verification:")
    print(f"  Raw EK basis TRS error = {trs_err_raw_ek:.3f} eV -> Real-orbital D_10 basis TRS error = {trs_err_real:.2e} eV")
    print(f"  20x20 SOC TRS err = {trs_err_soc20:.2e}, Kramers err = {kramers_err:.2e}, 1-site Fock Kanamori V err = {v_fock_err:.2e}: PASS")

    # Programmatic proof of crystal-axis assignment (x || a longer, y || b shorter) for
    # Phi_h = +15 meV, Phi_e = -26 meV, Phi_4 = +45 meV, dExy = +40 meV (Rhodes 2021, Botzel 2022):
    def fermi(e, T):
        return 1.0 / (np.exp(np.clip(e / T, -200.0, 200.0)) + 1.0)

    k1_chk = np.linspace(-np.pi, np.pi, 32, endpoint=False)
    K1c, K2c = np.meshgrid(k1_chk, k1_chk, indexing="ij")
    KXc, KYc = 0.5 * (K1c - K2c), 0.5 * (K1c + K2c)
    ev_c = np.concatenate([np.linalg.eigvalsh(build_H20_real(KXc, KYc, kz, 0.015, -0.026, 0.045, 0.040)).ravel()
                           for kz in [0.0, 0.5*np.pi, np.pi, 1.5*np.pi]])
    ev_c.sort()
    mu_chk = 0.5 * (ev_c[int(0.6 * ev_c.size) - 1] + ev_c[int(0.6 * ev_c.size)])
    ks_cut = np.linspace(0.0, 0.8, 161)
    def find_kF(kxs, kys):
        H20_c = build_H20_real(kxs, kys, np.pi, 0.015, -0.026, 0.045, 0.040)
        ev, U = np.linalg.eigh(H20_c)
        ev -= mu_chk
        out = []
        for m in range(0, 20, 2):
            s = np.sign(ev[:, m])
            for ii in np.where(s[:-1] * s[1:] <= 0)[0]:
                w = np.abs(U[ii, :, m]) ** 2
                w5 = w[:5] + w[5:10] + w[10:15] + w[15:20]
                out.append((float(ks_cut[ii]), ["xy", "x2-y2", "xz", "yz", "z2"][int(np.argmax(w5))]))
        return out
    kF_Zx = find_kF(ks_cut, np.zeros_like(ks_cut))
    kF_Zy = find_kF(np.zeros_like(ks_cut), ks_cut)
    kF_Ax = find_kF(np.pi + ks_cut, np.zeros_like(ks_cut))
    kF_Ay = find_kF(np.full_like(ks_cut, np.pi), ks_cut)
    # Check lifted Y-pocket d_xy energy at A=(pi,0,pi):
    evA, UA = np.linalg.eigh(build_H20_real(np.array([np.pi]), np.array([0.0]), np.pi, 0.015, -0.026, 0.045, 0.040)[0])
    evA_rel = (evA[0::2] - mu_chk) * 1000.0
    lifted_xy_mev = float([e for e in evA_rel if 5.0 < e < 80.0][0])
    print("  Crystal-axis assignment check (Phi_h=+15, Phi_e=-26, Phi_4=+45, dExy=+40 meV, lam=(19,5)):")
    print(f"    Z=(0,0,pi) hole pocket: kF_x={kF_Zx[0][0]:.3f} ({kF_Zx[0][1]}) < kF_y={kF_Zy[0][0]:.3f} ({kF_Zy[0][1]}) [elongated along ky || b]")
    print(f"    A=(pi,0,pi) electron pocket: kF_x={kF_Ax[0][0]:.3f} ({kF_Ax[0][1]} tip) > kF_y={kF_Ay[0][0]:.3f} ({kF_Ay[0][1]} side) [X peanut along kx || a]")
    print(f"    Lifted Y=(0,pi) d_xy band bottom at A: {lifted_xy_mev:+.1f} meV above EF (single-electron-pocket Lifshitz state)")
    print("    => UNIFIED CONVENTION: x || a (longer Fe-Fe axis), y || b (shorter Fe-Fe axis), z || c;")
    print("       experimental chi_a > chi_b (He 2018, Zhou 2020) corresponds strictly to Delta chi = (chi_xx - chi_yy)/avg > 0.")
    assert kF_Zx[0][1] == "xz" and kF_Zy[0][1] == "xz" and kF_Zy[0][0] > kF_Zx[0][0] + 0.08
    assert kF_Ax[0][1] == "xy" and kF_Ay[0][1] == "yz" and kF_Ax[0][0] > kF_Ay[0][0] + 0.12
    assert lifted_xy_mev > 15.0

    # -------------------------------------------------------------------------
    # 3B. Full-BZ Real-Orbital Bare RPA Stoner No-Go & 4-Channel AL Kernel
    # -------------------------------------------------------------------------
    def compute_chi0_all_q(H5_grid, T=0.008, Z_orb=None):
        Nk = H5_grid.shape[0]
        evals, evecs = np.linalg.eigh(H5_grid)
        fe = np.sort(evals.ravel())
        mu = 0.5 * (fe[int(0.6 * fe.size) - 1] + fe[int(0.6 * fe.size)])
        lo, hi = mu - 0.05, mu + 0.05
        for _ in range(36):
            mid = 0.5 * (lo + hi)
            if np.mean(np.sum(fermi(evals - mid, T), axis=-1)) < 3.0: lo = mid
            else: hi = mid
        mu = 0.5 * (lo + hi)
        ek = evals - mu; fk = fermi(ek, T)
        UZ = evecs * np.sqrt(Z_orb)[None, None, :, None] if Z_orb is not None else evecs
        P = np.einsum("ijam,ijcm->ijmac", UZ, UZ.conj()).reshape(Nk, Nk, 5, 25)
        chi0 = np.zeros((Nk, Nk, 25, 25), dtype=complex)
        for ix in range(Nk):
            ek_q = np.roll(ek, -ix, axis=0); fk_q = np.roll(fk, -ix, axis=0); P_q = np.roll(P, -ix, axis=0)
            for iy in range(Nk):
                ekq = np.roll(ek_q, -iy, axis=1); fkq = np.roll(fk_q, -iy, axis=1); Pq = np.roll(P_q, -iy, axis=1)
                de = ekq[..., :, None] - ek[..., None, :]
                df = fkq[..., :, None] - fk[..., None, :]
                sm = np.abs(de) < 1e-8
                W = np.where(sm, fk[..., None, :] * (1.0 - fk[..., None, :]) / T, -df / np.where(sm, 1.0, de))
                WP = np.einsum("ijmn,ijma->ijna", W, Pq)
                c_ac_bd = np.einsum("ijna,ijnb->ab", WP, P.conj()) / (Nk * Nk)
                chi0[ix, iy] = c_ac_bd.reshape(5, 5, 5, 5).transpose(0, 2, 1, 3).reshape(25, 25)
        return chi0, mu

    NkA = 20
    k1dA = np.linspace(0.0, 2.0 * np.pi, NkA, endpoint=False)
    KXA, KYA = np.meshgrid(k1dA, k1dA, indexing="ij")
    H5A = build_H5_real(KXA, KYA, 0.0)
    T_AL = 0.008
    chi0_q, muA = compute_chi0_all_q(H5A, T=T_AL)
    idx_pi = NkA // 2
    print(f"\n(3B) Full-BZ Real-Orbital Bare RPA Stoner No-Go & 4-Channel AL Kernel (Nk={NkA}x{NkA}, T={T_AL*11604.5:.1f} K, mu={muA*1000:+.2f} meV):")
    for J_U in [0.0, 0.0945, 1.0 / 6.0, 0.25]:
        Gs1, Gc1 = kanamori_matrices(1.0, J_U)
        aS_all = np.array([[np.max(np.linalg.eigvals(Gs1 @ chi0_q[ix, iy]).real)
                            for iy in range(NkA)] for ix in range(NkA)])
        aS_max = float(np.max(aS_all))
        aS_pi0 = float(aS_all[idx_pi, 0])
        aS_pipi = float(aS_all[idx_pi, idx_pi])
        aC_0 = float(np.max(np.linalg.eigvals(Gc1 @ chi0_q[0, 0]).real))
        ratio = aC_0 / aS_max
        print(f"  J/U={J_U:.4f}: aS_max/U={aS_max:.4f} [(pi,0)={aS_pi0:.4f}, (pi,pi)={aS_pipi:.4f}] | "
              f"aC(0)/U={aC_0:+.4f} | aC/aS={ratio:+.4f}")
        if J_U == 0.0:
            assert abs(ratio - 1.0) < 1e-6
        else:
            assert ratio < 1.0
        if abs(J_U - 0.0945) < 1e-6:
            assert abs(ratio - 0.5177) < 0.01
            assert aS_pipi / aS_pi0 > 1.30

    O1A = np.zeros((NkA, NkA, 5, 5), dtype=complex); O1A[..., 2, 2] = 1.0; O1A[..., 3, 3] = -1.0
    O2A = np.zeros((NkA, NkA, 5, 5), dtype=complex)
    O2A[..., 2, 2] = 0.5*(np.cos(KXA)-np.cos(KYA)); O2A[..., 3, 3] = 0.5*(np.cos(KXA)-np.cos(KYA))
    O3A = np.zeros((NkA, NkA, 5, 5), dtype=complex)
    O3A[..., 2, 2] = 0.5*(np.cos(KXA)+np.cos(KYA)); O3A[..., 3, 3] = -0.5*(np.cos(KXA)+np.cos(KYA))
    O4A = np.zeros((NkA, NkA, 5, 5), dtype=complex); O4A[..., 0, 0] = 0.5*(np.cos(KXA)-np.cos(KYA))
    ops_B1g = [O1A, O2A, O3A, O4A]
    dh = 2e-4

    def eval_AL(Z_orb, alpha_S_tgt, label):
        c0_loc, _ = compute_chi0_all_q(H5A, T=T_AL, Z_orb=Z_orb)
        dc0 = np.array([(compute_chi0_all_q(H5A + dh*O, T=T_AL, Z_orb=Z_orb)[0]
                         - compute_chi0_all_q(H5A - dh*O, T=T_AL, Z_orb=Z_orb)[0]) / (2.0 * dh)
                        for O in ops_B1g])
        Gs1, _ = kanamori_matrices(1.0, 0.0945)
        aS_all = np.array([[np.max(np.linalg.eigvals(Gs1 @ c0_loc[ix, iy]).real)
                            for iy in range(NkA)] for ix in range(NkA)])
        U_loc = alpha_S_tgt / float(np.max(aS_all))
        Gs, _ = kanamori_matrices(U_loc, 0.0945)
        I25 = np.eye(25)
        X_AL = np.zeros((4, 4))
        for ix in range(NkA):
            for iy in range(NkA):
                Vs = Gs @ np.linalg.inv(I25 - c0_loc[ix, iy] @ Gs)
                for a in range(4):
                    Af = dc0[a, ix, iy] @ Vs; Ab = dc0[a, ix, iy] @ Gs
                    for b in range(a, 4):
                        Bf = dc0[b, ix, iy] @ Vs; Bb = dc0[b, ix, iy] @ Gs
                        v = (0.75 * T_AL / (NkA * NkA)) * (np.trace(Af @ Bf).real - np.trace(Ab @ Bb).real)
                        X_AL[a, b] += v
                        if b != a: X_AL[b, a] += v
        ev, evec = np.linalg.eigh(X_AL)
        vt = evec[:, np.argmax(ev)]
        if vt[0] + vt[2] < 0: vt = -vt
        rat_xy = abs(vt[3]) / (abs(vt[0] + vt[1]) + 1e-12)
        print(f"  AL [{label:28s}]: aS(pi,0)/aS(pi,pi)={aS_all[idx_pi,0]/aS_all[idx_pi,idx_pi]:.3f} | "
              f"max_eig={np.max(ev):.2f} | evec={np.round(vt, 3)} | |Phi4/Phi_M|={rat_xy:.3f}")
        return aS_all[idx_pi, 0] / aS_all[idx_pi, idx_pi], rat_xy

    st_z1, rxy_z1 = eval_AL(None, 0.90, "Coherent Z=1 (cRPA)")
    st_os, rxy_os = eval_AL(np.array([0.15, 0.90, 0.50, 0.50, 0.60]), 0.90, "Tetragonal OS Z_xy=0.15")
    assert st_z1 < 0.76 and st_z1 + 0.10 < st_os < 1.0
    assert rxy_os < 0.06 and rxy_os < 0.5 * rxy_z1

    # -------------------------------------------------------------------------
    # 3C. Converged 3D Exact 2-Fe 20x20 Full-SOC + Spin/Orbital/Total RPA Audit
    # -------------------------------------------------------------------------
    # Experimental benchmarks explicitly distinguished (Reviewer Request 1):
    #   (i) He et al. (PRB 97, 104107, 2018; Fig. 2a & Supplement Sec. IV):
    #       total bulk VSM chi_a - chi_b ~ 7.5e-6 over avg ~ 12.25e-5 at 10 K => ~ +6%
    #       (corroborated by Zhou et al. npj QM 5, 93, 2020 detwinned 77Se NMR K_b/K_a ~ 0.93 => ~ +7%).
    #   (ii) Li et al. (PRX 10, 011034, 2020; Sec. III.C):
    #       NMR-based spin-only estimate Delta chi_s / chi_s ~ +14% at ~10 K (assuming T-indep K_orb).
    U_rpa, JU_rpa = 0.30, 0.0945
    Nk2_conv = 64
    kz_4 = [0.0, 0.5 * np.pi, np.pi, 1.5 * np.pi]
    print(f"\n(3C) Exact 2-Fe 3D Full-SOC + Spin/Orbital/Total RPA (Nk2={Nk2_conv}x{Nk2_conv} [equiv 91x91 1-Fe], Nkz=4, U={U_rpa:.2f} eV, J/U={JU_rpa:.4f}):")
    print("  Experimental benchmarks: He et al. (2018) bulk total Delta chi_tot/chi_tot ~ +6% at 10 K (chi_a > chi_b);")
    print("                           Zhou et al. (2020) detwinned 77Se NMR ~ +7%; Li et al. (2020) NMR spin-only estimate ~ +14%.")

    vSx, vSy, vSz = (2.0 * Sx10).ravel(), (2.0 * Sy10).ravel(), (2.0 * Sz10).ravel()
    vLx, vLy, vLz = Lx10.ravel(), Ly10.ravel(), Lz10.ravel()
    vMx, vMy, vMz = vLx + vSx, vLy + vSy, vLz + vSz
    perm20 = [10 * s + 5 * a + l for a in range(2) for s in range(2) for l in range(5)]
    Gs_r, Gc_r = kanamori_matrices(U_rpa, JU_rpa)
    Us_r = Gs_r.reshape(5, 5, 5, 5); Uc_r = (-Gc_r).reshape(5, 5, 5, 5)
    V100_r = (0.5 * np.einsum("abcd,pqrs->apbqcrds", Gs_sig, Us_r)
              - 0.5 * np.einsum("abcd,pqrs->apbqcrds", del_del, Uc_r)).reshape(100, 100)

    def eval_2fe_rpa(Nk2, kz_list, Phi_h, Phi_e, Phi_4=0.0, dExy=0.0, Phi_1=0.0, T_K=20.0,
                     lam_z=0.019, lam_xy=0.005, Z_orb=None):
        T = T_K / 11604.5
        k1d = np.linspace(-np.pi, np.pi, Nk2, endpoint=False)
        K1, K2 = np.meshgrid(k1d, k1d, indexing="ij")
        KX = 0.5 * (K1 - K2); KY = 0.5 * (K1 + K2)
        evs_l, Uvs_l = [], []
        for kz in kz_list:
            H20 = build_H20_real(KX, KY, kz, Phi_h, Phi_e, Phi_4, dExy, Phi_1, lam_z, lam_xy)
            ev, Uv = np.linalg.eigh(H20)
            evs_l.append(ev.reshape(-1, 20))
            Uvs_l.append(Uv.reshape(-1, 20, 20))
        evals = np.concatenate(evs_l, axis=0)
        evecs = np.concatenate(Uvs_l, axis=0)
        ntot = evals.shape[0]
        fe = np.sort(evals.ravel())
        mu = 0.5 * (fe[int(0.6 * fe.size) - 1] + fe[int(0.6 * fe.size)])
        lo, hi = mu - 0.05, mu + 0.05
        for _ in range(36):
            mid = 0.5 * (lo + hi)
            if np.mean(fermi(fe - mid, T)) * 20.0 < 12.0: lo = mid
            else: hi = mid
        mu = 0.5 * (lo + hi)

        evecs_p = evecs[:, perm20, :]
        if Z_orb is not None:
            sqZ10 = np.sqrt(np.concatenate([Z_orb, Z_orb]))
            evecs_p = evecs_p * np.concatenate([sqZ10, sqZ10])[None, :, None]

        # By Fe1 <-> Fe2 inversion symmetry (verified < 1e-15), chi0_BB = chi0_AA & chi0_BA = chi0_AB,
        # so the 200x200 2-Fe RPA decouples exactly into symmetric uniform (A+B) and staggered (pi,pi) (A-B) 100x100 blocks!
        cAA = np.zeros((100, 100), dtype=complex)
        cAB = np.zeros((100, 100), dtype=complex)
        for b0 in range(0, ntot, 512):
            b1 = min(ntot, b0 + 512)
            B = b1 - b0
            ek = evals[b0:b1] - mu
            fk = fermi(ek, T)
            de = ek[:, :, None] - ek[:, None, :]
            df_m = fk[:, :, None] - fk[:, None, :]
            sm = np.abs(de) < 1e-8
            W = np.where(sm, fk[:, :, None] * (1.0 - fk[:, :, None]) / T, -df_m / np.where(sm, 1.0, de))
            Uv = evecs_p[b0:b1]
            UA, UB = Uv[:, :10, :], Uv[:, 10:, :]
            PAA = (UA[:, :, None, :] * UA[:, None, :, :].conj()).transpose(0, 3, 1, 2).reshape(B, 20, 100)
            cAA += np.matmul(W, PAA).reshape(B * 20, 100).T @ PAA.reshape(B * 20, 100).conj()
            PAB = (UA[:, :, None, :] * UB[:, None, :, :].conj()).transpose(0, 3, 1, 2).reshape(B, 20, 100)
            cAB += np.matmul(W, PAB).reshape(B * 20, 100).T @ PAB.reshape(B * 20, 100).conj()

        chi0_AA = (cAA / ntot).reshape(10, 10, 10, 10).transpose(0, 2, 1, 3).reshape(100, 100)
        chi0_AB = (cAB / ntot).reshape(10, 10, 10, 10).transpose(0, 2, 1, 3).reshape(100, 100)
        chi0_plus = chi0_AA + chi0_AB
        chi0_minus = chi0_AA - chi0_AB

        def ext(mat):
            sx_ = float(np.real(vSx.conj() @ mat @ vSx)); sy_ = float(np.real(vSy.conj() @ mat @ vSy))
            lx_ = float(np.real(vLx.conj() @ mat @ vLx)); ly_ = float(np.real(vLy.conj() @ mat @ vLy))
            mx_ = float(np.real(vMx.conj() @ mat @ vMx)); my_ = float(np.real(vMy.conj() @ mat @ vMy))
            mz_ = float(np.real(vMz.conj() @ mat @ vMz))
            return dict(Sx=sx_, Sy=sy_, Lx=lx_, Ly=ly_, Mix_x=mx_-sx_-lx_, Mix_y=my_-sy_-ly_,
                        Tot_x=mx_, Tot_y=my_, Tot_z=mz_,
                        dS=(sx_-sy_)/(0.5*(sx_+sy_)), dL=(lx_-ly_)/(0.5*(lx_+ly_)), dT=(mx_-my_)/(0.5*(mx_+my_)))

        bare = ext(chi0_plus)
        st_q0 = float(np.max(np.linalg.eigvals(V100_r @ chi0_plus).real))
        st_pipi = float(np.max(np.linalg.eigvals(V100_r @ chi0_minus).real))
        chi_rpa = chi0_plus @ np.linalg.inv(np.eye(100) - V100_r @ chi0_plus)
        return bare, ext(chi_rpa), st_q0, st_pipi

    Z_zhou1 = np.array([1.0, 1.0, 0.95, 1.05, 1.0])
    Z_zhou2 = np.array([0.20, 1.0, 0.95, 1.05, 1.0])
    Z_kreisel = np.array([0.2715, 0.9717, 0.4048, 0.9236, 0.5916]) ** 2

    cases_3c = [
        ("0. Tetragonal (C4 & easy-plane check)",     dict(Phi_h=0.0,   Phi_e=0.0,   lam_z=0.020, lam_xy=0.020)),
        ("1. Pure ferro-orb +15 meV, lam=20",         dict(Phi_h=0.0,   Phi_e=0.0,   Phi_1=0.015, lam_z=0.020, lam_xy=0.020)),
        ("2. Scen A: Sign-rev (+15,-26), lam=(19,5)", dict(Phi_h=0.015, Phi_e=-0.026, lam_z=0.019, lam_xy=0.005)),
        ("3. Scen A: Sign-rev (+15,-26), lam=(20,20)",dict(Phi_h=0.015, Phi_e=-0.026, lam_z=0.020, lam_xy=0.020)),
        ("4. Scen B: +Phi4=45,dExy=40, lam=(19,5)",   dict(Phi_h=0.015, Phi_e=-0.026, Phi_4=0.045, dExy=0.040, lam_z=0.019, lam_xy=0.005)),
        ("5. Scen B: +Phi4=45,dExy=40, lam=(20,20)",  dict(Phi_h=0.015, Phi_e=-0.026, Phi_4=0.045, dExy=0.040, lam_z=0.020, lam_xy=0.020)),
        ("6. Scen A + Zhou dZ=-0.05 (Zxz=0.95,1.05)", dict(Phi_h=0.015, Phi_e=-0.026, lam_z=0.019, lam_xy=0.005, Z_orb=Z_zhou1)),
        ("7. Scen A + Zhou dZ=-0.05, Zxy=0.20",       dict(Phi_h=0.015, Phi_e=-0.026, lam_z=0.019, lam_xy=0.005, Z_orb=Z_zhou2)),
        ("8. Scen A + Kreisel Z_set1 (Zyz/Zxz=5.2)",  dict(Phi_h=0.015, Phi_e=-0.026, lam_z=0.019, lam_xy=0.005, Z_orb=Z_kreisel)),
    ]
    out_3c = {}
    for lbl, kw in cases_3c:
        bare, rpa, st0, stp = eval_2fe_rpa(Nk2_conv, kz_4, T_K=20.0, **kw)
        out_3c[lbl] = (bare, rpa, st0, stp)
        print(f"  {lbl:44s}: bare(dS={bare['dS']*100:+5.2f}%, dL={bare['dL']*100:+6.2f}%, dT={bare['dT']*100:+6.2f}%) | "
              f"RPA(dS={rpa['dS']*100:+5.2f}%, dL={rpa['dL']*100:+6.2f}%, dT={rpa['dT']*100:+6.2f}%) [st0={st0:.3f},pipi={stp:.3f}]")

    # Assert exact symmetries & core reconciled physics:
    b0, r0, _, _ = out_3c["0. Tetragonal (C4 & easy-plane check)"]
    assert abs(b0["dS"]) < 1e-12 and abs(b0["dL"]) < 1e-12 and abs(r0["dT"]) < 1e-12
    assert r0["Tot_x"] > 2.0 * r0["Tot_z"]  # Easy-plane chi_xx = chi_yy > chi_zz
    # Ferro-orbital and coherent Scenario A (Phi4=0) BOTH give wrong sign (chi_a < chi_b) on total & orbital:
    assert out_3c["1. Pure ferro-orb +15 meV, lam=20"][1]["dT"] < 0.0
    assert out_3c["2. Scen A: Sign-rev (+15,-26), lam=(19,5)"][1]["dT"] < -0.02
    assert out_3c["3. Scen A: Sign-rev (+15,-26), lam=(20,20)"][1]["dT"] < -0.03
    # Scenario B (Phi4=45, dExy=40, Rhodes SOC) reproduces RIGHT SIGN, orbital dominance & He2018 ~6% bulk magnitude,
    # while pure spin remains < 1% (29x below Li2020's +14% spin estimate at 20 K; 67x at 10 K)!
    b4, r4, _, _ = out_3c["4. Scen B: +Phi4=45,dExy=40, lam=(19,5)"]
    assert 0.045 < b4["dT"] < 0.060 and 0.060 < r4["dT"] < 0.080
    assert r4["dL"] > 0.055 and abs(r4["dS"]) < 0.01
    # Zhou small dZ=-0.05 flips Scenario A positive; Kreisel Z_set1 wildly overshoots (>80%):
    assert out_3c["6. Scen A + Zhou dZ=-0.05 (Zxz=0.95,1.05)"][1]["dT"] > 0.01
    assert out_3c["7. Scen A + Zhou dZ=-0.05, Zxy=0.20"][1]["dT"] > 0.06
    assert out_3c["8. Scen A + Kreisel Z_set1 (Zyz/Zxz=5.2)"][1]["dT"] > 0.80 and abs(out_3c["8. Scen A + Kreisel Z_set1 (Zyz/Zxz=5.2)"][1]["dS"]) < 0.005

    # Phi_4 lower-threshold sweep (replacing the withdrawn Rev-1 upper bound!):
    print("\n  Lower-threshold crossover in Phi_4 (Nk2=64, Nkz=4, T=20 K, Rhodes SOC lam=(19,5)):")
    p4_prop = {0.0: out_3c["2. Scen A: Sign-rev (+15,-26), lam=(19,5)"],
               0.045: out_3c["4. Scen B: +Phi4=45,dExy=40, lam=(19,5)"]}
    for p4 in [0.010, 0.020, 0.025, 0.030, 0.035]:
        p4_prop[p4] = eval_2fe_rpa(Nk2_conv, kz_4, 0.015, -0.026, p4, p4 * 40.0 / 45.0, T_K=20.0, lam_z=0.019, lam_xy=0.005)
    for p4 in sorted(p4_prop):
        b, r, _, _ = p4_prop[p4]
        print(f"    prop dExy | Phi4={p4*1000:4.1f}, dExy={p4*40/45*1000:4.1f} meV: "
              f"bare dT={b['dT']*100:+5.2f}% | RPA dS={r['dS']*100:+5.2f}%, dL={r['dL']*100:+5.2f}%, dT={r['dT']*100:+5.2f}%")
    assert p4_prop[0.020][1]["dT"] < -0.005 and abs(p4_prop[0.025][1]["dT"]) < 0.003 and p4_prop[0.030][1]["dT"] > 0.005

    p4_noH = {0.0: out_3c["2. Scen A: Sign-rev (+15,-26), lam=(19,5)"]}
    for p4 in [0.030, 0.045, 0.055]:
        p4_noH[p4] = eval_2fe_rpa(Nk2_conv, kz_4, 0.015, -0.026, p4, 0.0, T_K=20.0, lam_z=0.019, lam_xy=0.005)
    for p4 in sorted(p4_noH):
        b, r, _, _ = p4_noH[p4]
        print(f"    dExy=0    | Phi4={p4*1000:4.1f}, dExy= 0.0 meV: "
              f"bare dT={b['dT']*100:+5.2f}% | RPA dS={r['dS']*100:+5.2f}%, dL={r['dL']*100:+5.2f}%, dT={r['dT']*100:+5.2f}%")
    assert p4_noH[0.030][1]["dT"] < -0.01 and p4_noH[0.045][1]["dT"] < 0.002 and p4_noH[0.055][1]["dT"] > 0.02

    # Mean-field T-dependence Phi(T) = Phi(0)*sqrt(1 - T/Ts) with RPA for Scenario B & Scenario A:
    print("\n  Mean-field T-dependence with RPA (Nk2=64, Nkz=4, lam=(19,5), U=0.30 eV, J/U=0.0945):")
    t_B = {}
    for T_K in [10.0, 20.0, 40.0, 60.0, 80.0, 95.0]:
        fac = np.sqrt(max(0.0, 1.0 - T_K / 90.0))
        b, r, _, _ = eval_2fe_rpa(Nk2_conv, kz_4, 0.015*fac, -0.026*fac, 0.045*fac, 0.040*fac, T_K=T_K, lam_z=0.019, lam_xy=0.005)
        t_B[T_K] = (b, r)
        print(f"    Scen B T={T_K:4.0f} K: RPA Sx={r['Sx']:4.2f}({r['dS']*100:+5.2f}%), "
              f"Lx={r['Lx']:5.2f}({r['dL']*100:+5.2f}%), Tot={r['Tot_x']:5.2f}({r['dT']*100:+5.2f}%) [bare dT={b['dT']*100:+5.2f}%]")
    t_A = {95.0: t_B[95.0]}
    for T_K in [10.0, 60.0]:
        fac = np.sqrt(max(0.0, 1.0 - T_K / 90.0))
        b, r, _, _ = eval_2fe_rpa(Nk2_conv, kz_4, 0.015*fac, -0.026*fac, 0.0, 0.0, T_K=T_K, lam_z=0.019, lam_xy=0.005)
        t_A[T_K] = (b, r)
        print(f"    Scen A T={T_K:4.0f} K: RPA Sx={r['Sx']:4.2f}({r['dS']*100:+5.2f}%), "
              f"Lx={r['Lx']:5.2f}({r['dL']*100:+5.2f}%), Tot={r['Tot_x']:5.2f}({r['dT']*100:+5.2f}%) [bare dT={b['dT']*100:+5.2f}%]")
    # Assert monotonic positive growth of Scenario B to ~+6.3% at 10 K + Lifshitz drop in chi_spin,
    # contrasted with monotonic negative Scenario A (-2.7% at 10 K):
    assert t_B[10.0][1]["dT"] > t_B[20.0][1]["dT"] > t_B[40.0][1]["dT"] > t_B[60.0][1]["dT"] > t_B[80.0][1]["dT"] > 0.0
    assert 0.055 < t_B[10.0][1]["dT"] < 0.070 and abs(t_B[10.0][1]["dS"]) < 0.005
    assert t_B[95.0][1]["Sx"] > 1.7 * t_B[10.0][1]["Sx"]  # Lifshitz-transition drop in chi_spin
    assert t_A[10.0][1]["dT"] < -0.02

    # -------------------------------------------------------------------------
    # 3D. Direct Pocket-Resolved Cross-Check on Botzel & Eremin (arXiv:2205.07718)
    #     3-Orbital Low-Energy Model (Gamma vs M Van Vleck Mechanism)
    # -------------------------------------------------------------------------
    print("\n(3D) Direct Pocket-Resolved Cross-Check on Botzel & Eremin (arXiv:2205.07718) 3-Orbital Model (T=10 K, bare):")
    lx3 = np.array([[0, 0, 1j], [0, 0, 0], [-1j, 0, 0]], dtype=complex)
    ly3 = np.array([[0, 0, 0], [0, 0, -1j], [0, 1j, 0]], dtype=complex)
    lz3 = np.array([[0, -1j, 0], [1j, 0, 0], [0, 0, 0]], dtype=complex)
    I3 = np.eye(3, dtype=complex)
    # Real-orbital M-point L_x, L_y in basis [0: yz^X, 1: xy^X, 2: xz^Y, 3: xy^Y] (Rhodes SI Eqs. 45-46:
    # <xy|lx|xz> = -i, <xy|ly|yz> = +i), preserving exact real-orbital TRS T H8(-k) T^-1 = H8(k):
    Lx4 = np.zeros((4, 4), dtype=complex); Lx4[1, 2] = -1j; Lx4[2, 1] = 1j
    Ly4 = np.zeros((4, 4), dtype=complex); Ly4[0, 3] = -1j; Ly4[3, 0] = 1j

    def eval_botzel_3orb(Phi_h, Phi_e, Phi_xy, dExy, T_K=10.0, lam1=0.023, lam2=0.004, k_cut=0.45, Nk=80):
        T = T_K / 11604.5
        ks = np.linspace(-k_cut, k_cut, Nk)
        KX, KY = np.meshgrid(ks, ks, indexing="ij")
        m = (KX**2 + KY**2) <= k_cut**2
        kx, ky = KX[m], KY[m]; k2 = kx**2 + ky**2
        wt = (2.0 * k_cut / Nk) ** 2 / ((2.0 * np.pi / 3.77) ** 2)
        H3 = np.zeros((len(kx), 3, 3), dtype=complex)
        H3[:, 0, 0] = 0.025 - 2.841*k2 - 0.5*2.8013*(kx**2 - ky**2) + Phi_h
        H3[:, 1, 1] = 0.025 - 2.841*k2 - 0.5*2.8013*(ky**2 - kx**2) - Phi_h
        H3[:, 0, 1] = 2.8013*kx*ky; H3[:, 1, 0] = 2.8013*kx*ky
        H3[:, 2, 2] = -0.045 - 0.20*k2
        H6 = np.zeros((len(kx), 6, 6), dtype=complex)
        H6[:, :3, :3] = H3 + 0.5*lam1*lz3; H6[:, 3:, 3:] = H3 - 0.5*lam1*lz3
        H6[:, :3, 3:] = 0.5*lam2*(lx3 - 1j*ly3); H6[:, 3:, :3] = 0.5*lam2*(lx3 + 1j*ly3)
        evG, UG = np.linalg.eigh(H6)

        vX = np.sqrt(2)*(-0.2196)*ky + (-0.80027/np.sqrt(2))*(ky**3 + 3*ky*kx**2) - (-0.06806/np.sqrt(2))*ky*(kx**2 - ky**2)
        vY = np.sqrt(2)*(-0.2196)*kx + (-0.80027/np.sqrt(2))*(kx**3 + 3*kx*ky**2) + (-0.06806/np.sqrt(2))*kx*(kx**2 - ky**2)
        H4 = np.zeros((len(kx), 4, 4), dtype=complex)
        H4[:, 0, 0] = -0.0306 + 0.00454*k2 - 0.5*0.44064*(kx**2 - ky**2) - Phi_e
        H4[:, 1, 1] = -0.0486 + 0.60264*k2 - 0.5*(-1.3057)*(kx**2 - ky**2) - Phi_xy + dExy
        H4[:, 0, 1] = -1j*vX; H4[:, 1, 0] = 1j*vX
        H4[:, 2, 2] = -0.0306 + 0.00454*k2 + 0.5*0.44064*(kx**2 - ky**2) + Phi_e
        H4[:, 3, 3] = -0.0486 + 0.60264*k2 + 0.5*(-1.3057)*(kx**2 - ky**2) + Phi_xy + dExy
        H4[:, 2, 3] = -1j*vY; H4[:, 3, 2] = 1j*vY
        H8 = np.zeros((len(kx), 8, 8), dtype=complex)
        H8[:, :4, :4] = H4; H8[:, 4:, 4:] = H4
        H8[:, :4, 4:] = 0.5*lam2*(Lx4 - 1j*Ly4); H8[:, 4:, :4] = 0.5*lam2*(Lx4 + 1j*Ly4)
        # Verify exact real-orbital TRS and Kramers degeneracy of H8:
        T8 = np.kron(1j * sy, np.eye(4))
        idx_k0 = len(kx) // 3
        k0x, k0y = kx[idx_k0], ky[idx_k0]
        k0m = int(np.argmin((kx + k0x)**2 + (ky + k0y)**2))
        assert np.max(np.abs(T8 @ H8[k0m].conj() @ T8.conj().T - H8[idx_k0])) < 1e-14
        evM, UM = np.linalg.eigh(H8)
        assert np.max(np.abs(evM[:, 0::2] - evM[:, 1::2])) < 1e-14

        def cb(ev, U, Sx, Sy, Lx, Ly):
            fk = fermi(ev, T)
            de = ev[:, :, None] - ev[:, None, :]; df = fk[:, :, None] - fk[:, None, :]
            sm = np.abs(de) < 1e-8
            W = np.where(sm, fk[:, :, None]*(1-fk[:, :, None])/T, -df/np.where(sm, 1.0, de))
            UH = np.swapaxes(U.conj(), -1, -2)
            return {nm: float(np.sum(W * np.abs(np.matmul(np.matmul(UH, op), U))**2) * wt)
                    for nm, op in [("Sx", 2*Sx), ("Sy", 2*Sy), ("Lx", Lx), ("Ly", Ly), ("Mx", Lx+2*Sx), ("My", Ly+2*Sy)]}

        cG = cb(evG, UG, 0.5*np.kron(sx, I3), 0.5*np.kron(sy, I3), np.kron(I2, lx3), np.kron(I2, ly3))
        cM = cb(evM, UM, 0.5*np.kron(sx, np.eye(4)), 0.5*np.kron(sy, np.eye(4)), np.kron(I2, Lx4), np.kron(I2, Ly4))
        return cG, cM

    be_A = eval_botzel_3orb(0.015, -0.026, 0.0, 0.0)
    be_B = eval_botzel_3orb(0.015, -0.026, 0.045, 0.040)
    for tag, (cG, cM) in [("Scen A (Phi_xy=0)", be_A), ("Scen B (Phi_xy=45, dExy=40)", be_B)]:
        tot = {k: cG[k] + cM[k] for k in cG}
        dS = (tot["Sx"] - tot["Sy"]) / (0.5 * (tot["Sx"] + tot["Sy"])) * 100
        dL = (tot["Lx"] - tot["Ly"]) / (0.5 * (tot["Lx"] + tot["Ly"])) * 100
        dM = (tot["Mx"] - tot["My"]) / (0.5 * (tot["Mx"] + tot["My"])) * 100
        print(f"  {tag:28s}: dL_Gamma={cG['Lx']-cG['Ly']:+.3f}, dL_M={cM['Lx']-cM['Ly']:+.3f} => "
              f"dS={dS:+5.2f}%, dL={dL:+6.2f}%, dTot={dM:+6.2f}%")
    # Verify exact Gamma (+0.78) vs M (-1.97 -> -0.65) cancellation mechanism:
    assert (be_A[0]["Lx"] - be_A[0]["Ly"]) > 0.5 and (be_A[1]["Lx"] - be_A[1]["Ly"]) < -1.5
    assert (be_A[0]["Mx"] + be_A[1]["Mx"]) < (be_A[0]["My"] + be_A[1]["My"])  # Scen A negative!
    assert (be_B[0]["Lx"] + be_B[1]["Lx"]) > (be_B[0]["Ly"] + be_B[1]["Ly"])  # Scen B positive orbital!
    assert (be_B[0]["Mx"] + be_B[1]["Mx"]) > (be_B[0]["My"] + be_B[1]["My"])  # Scen B positive total!
    print(f"  [PASS] Module 3 verified in {time.time()-t0:.2f} s.\n")


if __name__ == "__main__":
    run_module_1()
    run_module_2()
    run_module_3()
    print("=" * 78)
    print(f"ALL ASSERTIONS PASSED! Total runtime: {time.time() - T_START:.2f} s")
    print("=" * 78)
