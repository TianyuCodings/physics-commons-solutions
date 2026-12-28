#!/usr/bin/env python3
"""
Verification script for PC-001507 (PC-1507):
Universal Log-Convexity Obstruction Theorem for tree-level heterotic AdS + dilaton
uplift potentials, complete quantitative refutation and audit of arXiv:2506.04059v2
(Faizal & Shabir, JCAP 04 (2026) 007), and sharpness verification via W0 + gaugino
condensate constructive interference.

Dependencies: Python 3 stdlib, numpy, scipy (no network).
"""

import math
import sys
import numpy as np
from scipy.optimize import brentq, minimize_scalar


def main():
    print("=" * 78)
    print("PC-001507 VERIFICATION SUITE")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # 1. Theorem 1 & Corollary 1: Single-exponential model (2506.04059 Eq. (17) / A.11)
    # -------------------------------------------------------------------------
    print("\n[1] Single-Exponential Model (arXiv:2506.04059v2 totalscalarpot L573 / eq:V_total_simple_full L892)")
    A_bm = 2.4e-5
    B_bm = 1.1e-4
    D_bm = 6.3e-6
    a_bm = 2.0 * math.pi / 9.0  # SU(5), beta_0 = 9
    K_bm = A_bm**2 / (4.0 * B_bm)

    # Test across a grid of positive (A, B, D) and all a in (0, 2)
    rng = np.random.default_rng(1507)
    max_ident_err = 0.0
    max_hess_err = 0.0
    for _ in range(200):
        A = 10.0 ** rng.uniform(-4, 1)
        B = 10.0 ** rng.uniform(-4, 1)
        D = 10.0 ** rng.uniform(-5, 1)
        a = rng.uniform(0.1, 1.9)
        sig_star = 0.5 * math.log(2.0 * B / A)
        phi_star = math.log(A**2 / (2.0 * a * D * B)) / (a - 2.0)

        def V_single(p, s):
            return math.exp(2.0 * p) * (-A * math.exp(-2.0 * s) + B * math.exp(-4.0 * s)) + D * math.exp(a * p)

        V_star = V_single(phi_star, sig_star)
        scale_term = (A**2 / (4.0 * B)) * math.exp(2.0 * phi_star)
        V_star_exact = scale_term * (2.0 / a - 1.0)
        V_pp_exact = (a - 2.0) * (A**2 / (2.0 * B)) * math.exp(2.0 * phi_star)
        V_ss_exact = (2.0 * A**2 / B) * math.exp(2.0 * phi_star)

        # Finite-difference check of gradient and Hessian
        h = 1e-5
        dVp = (V_single(phi_star + h, sig_star) - V_single(phi_star - h, sig_star)) / (2 * h)
        dVs = (V_single(phi_star, sig_star + h) - V_single(phi_star, sig_star - h)) / (2 * h)
        Vpp_fd = (V_single(phi_star + h, sig_star) - 2 * V_star + V_single(phi_star - h, sig_star)) / h**2
        Vss_fd = (V_single(phi_star, sig_star + h) - 2 * V_star + V_single(phi_star, sig_star - h)) / h**2
        Vps_fd = (
            V_single(phi_star + h, sig_star + h)
            - V_single(phi_star + h, sig_star - h)
            - V_single(phi_star - h, sig_star + h)
            + V_single(phi_star - h, sig_star - h)
        ) / (4 * h**2)

        assert V_star > 0.0
        assert abs(V_star - V_star_exact) / scale_term < 1e-12
        assert abs(dVp) / scale_term < 1e-6
        assert abs(dVs) / scale_term < 1e-6
        assert V_pp_exact < 0.0 and V_ss_exact > 0.0
        # Exact identity: V_pp = -2 a V_*
        rel_ident = abs(V_pp_exact - (-2.0 * a * V_star_exact)) / abs(V_pp_exact)
        max_ident_err = max(max_ident_err, rel_ident)
        rel_h = max(
            abs(Vpp_fd - V_pp_exact) / abs(V_pp_exact),
            abs(Vss_fd - V_ss_exact) / abs(V_ss_exact),
            abs(Vps_fd) / abs(V_ss_exact),
        )
        max_hess_err = max(max_hess_err, rel_h)

    # Benchmark single-exponential numbers
    sig_bm = 0.5 * math.log(2.0 * B_bm / A_bm)
    phi_bm = math.log(A_bm**2 / (2.0 * a_bm * D_bm * B_bm)) / (a_bm - 2.0)
    gs_bm = math.exp(phi_bm)
    V_bm = math.exp(2.0 * phi_bm) * K_bm * (2.0 / a_bm - 1.0)
    Vpp_bm = -2.0 * a_bm * V_bm
    Vss_bm = 8.0 * K_bm * math.exp(2.0 * phi_bm)
    ratio_paper_kin = Vpp_bm / (Vss_bm / 6.0)  # = 3(a-2)/2
    ratio_10d_kin = (Vpp_bm / 2.0) / (Vss_bm / 6.0)  # = 3(a-2)/4
    assert abs(ratio_paper_kin - 1.5 * (a_bm - 2.0)) < 1e-14
    assert abs(ratio_10d_kin - 0.75 * (a_bm - 2.0)) < 1e-14
    print(f"  200 random (A,B,D>0, 0<a<2) trials: ALL strictly tachyonic (V_pp = -2 a V_* < 0)")
    print(f"  Max rel error in V_pp = -2 a V_*: {max_ident_err:.2e}; max FD Hessian err: {max_hess_err:.2e}")
    print(f"  SU(5) benchmark (A={A_bm:.2e}, B={B_bm:.2e}, D={D_bm:.2e}, a=2pi/9={a_bm:.6f}):")
    print(f"    sigma_* = {sig_bm:.6f} (e^(2sigma_*) = {math.exp(2*sig_bm):.6f})")
    print(f"    Phi_* = {phi_bm:.6f} (g_s = {gs_bm:.6f}), V_* = {V_bm:.6e}")
    print(f"    V_pp = {Vpp_bm:.6e} < 0, V_ss = {Vss_bm:.6e} > 0, V_ps = 0")
    print(f"    eta_PhiPhi (gamma_Phi=1, paper) = {Vpp_bm/V_bm:.6f} = -2a")
    print(f"    eta_PhiPhi (gamma_Phi=2, 10D)   = {0.5*Vpp_bm/V_bm:.6f} = -a")
    print(f"    m_Phi^2 / m_sigma^2: paper kin = {ratio_paper_kin:.6f} = 3(a-2)/2; 10D kin = {ratio_10d_kin:.6f} = 3(a-2)/4")

    # -------------------------------------------------------------------------
    # 2. Corollary 2: Double-exponential model (2506.04059 App. A Eq. (A.23))
    # -------------------------------------------------------------------------
    print("\n[2] Double-Exponential Model (arXiv:2506.04059v2 App. A eq:V_total_double L1031)")
    b_bm = 1.0 / 3.0

    def V_dbl(phi, K=K_bm, D=D_bm, a=a_bm, b=b_bm):
        return -K * math.exp(2.0 * phi) + D * math.exp(b * phi - 2.0 * a * math.exp(-phi))

    def dV_dbl(phi, K=K_bm, D=D_bm, a=a_bm, b=b_bm):
        u = b + 2.0 * a * math.exp(-phi)
        return -2.0 * K * math.exp(2.0 * phi) + u * D * math.exp(b * phi - 2.0 * a * math.exp(-phi))

    def d2V_dbl(phi, K=K_bm, D=D_bm, a=a_bm, b=b_bm):
        x = 2.0 * a * math.exp(-phi)
        u = b + x
        return -4.0 * K * math.exp(2.0 * phi) + (u**2 - x) * D * math.exp(b * phi - x)

    # Locate all roots for paper benchmark
    phis = np.linspace(-15.0, 10.0, 50000)
    vals = np.array([dV_dbl(p) for p in phis])
    scs = np.where(np.diff(np.sign(vals)))[0]
    assert len(scs) == 2, f"Expected 2 roots, got {len(scs)}"
    roots_bm = []
    for i in scs:
        r = brentq(dV_dbl, phis[i], phis[i + 1], xtol=1e-14)
        V_r = V_dbl(r)
        Vpp_r = d2V_dbl(r)
        x_r = 2.0 * a_bm * math.exp(-r)
        u_r = b_bm + x_r
        # Check exact identity V'' = -2 u V - (2 x / u) K e^{2phi}
        Vpp_id = -2.0 * u_r * V_r - (2.0 * x_r / u_r) * K_bm * math.exp(2.0 * r)
        assert abs(Vpp_r - Vpp_id) / abs(Vpp_r) < 1e-12
        roots_bm.append((r, math.exp(r), u_r, V_r, Vpp_r))

    print("  Exact critical points for 2506.04059 benchmark (A=2.4e-5, B=1.1e-4, D=6.3e-6, a=2pi/9, b=1/3):")
    for idx, (r, gs, u, Vr, Vppr) in enumerate(roots_bm, 1):
        kind = "AdS minimum" if (Vr < 0 and Vppr > 0) else "dS saddle (tachyon)"
        print(f"    Root {idx}: Phi={r:+.6f}, g_s={gs:.6f}, u=b+2a/g_s={u:.4f}, V={Vr:+.6e}, V''={Vppr:+.6e} [{kind}]")
    assert roots_bm[0][3] < 0 and roots_bm[0][4] > 0  # AdS min
    assert roots_bm[1][3] > 0 and roots_bm[1][4] < 0  # dS saddle at strong coupling
    gs_lower_bound = 2.0 * a_bm / (2.0 - b_bm)
    assert abs(gs_lower_bound - 4.0 * math.pi / 15.0) < 1e-14
    assert roots_bm[1][1] > gs_lower_bound
    print(f"  Exact weak-coupling obstruction: any dS critical point requires g_s > 2a/(2-b) = 4pi/15 = {gs_lower_bound:.6f}")

    # Evaluate double-exp at paper's claimed g_s* = 0.137
    phi_claimed = math.log(0.137)
    print(f"  At paper's claimed g_s*=0.137 (Phi*={phi_claimed:.6f}):")
    print(f"    V = {V_dbl(phi_claimed):+.6e}, dV/dPhi = {dV_dbl(phi_claimed):+.6e} (NOT a critical point!)")
    assert abs(dV_dbl(phi_claimed)) > 1e-8

    # Randomized verification of no-go across 500 random (K, D, a > 0, b in [-5, 5])
    n_ds_crit = 0
    n_ds_min = 0
    for _ in range(500):
        K_t = 10.0 ** rng.uniform(-8, 1)
        D_t = 10.0 ** rng.uniform(-8, 3)
        a_t = 10.0 ** rng.uniform(-2, 1)
        b_t = rng.uniform(-5.0, 5.0)
        # Check roots on [-10, 6]
        ps = np.linspace(-10.0, 6.0, 800)
        dv = np.array([dV_dbl(p, K_t, D_t, a_t, b_t) for p in ps])
        for j in np.where(np.diff(np.sign(dv)))[0]:
            try:
                pr = brentq(dV_dbl, ps[j], ps[j + 1], args=(K_t, D_t, a_t, b_t), xtol=1e-12)
            except ValueError:
                continue
            Vr = V_dbl(pr, K_t, D_t, a_t, b_t)
            Vppr = d2V_dbl(pr, K_t, D_t, a_t, b_t)
            if Vr >= 0.0:
                n_ds_crit += 1
                assert Vppr < 0.0, f"Found non-tachyonic dS root: V={Vr}, V''={Vppr}"
                if Vppr >= 0.0:
                    n_ds_min += 1
    print(f"  500 random (K,D,a>0, b in [-5,5]) scans: {n_ds_crit} dS/Minkowski critical points found, {n_ds_min} local minima (ALL tachyonic)")

    # -------------------------------------------------------------------------
    # 3. Corollary 3: Full 4D N=1 Heterotic SUGRA Single Gaugino Condensate
    # -------------------------------------------------------------------------
    print("\n[3] 4D N=1 Heterotic SUGRA Single Gaugino Condensate Obstruction")
    xs_pos = np.concatenate([
        np.logspace(-10, -2, 20000),
        np.linspace(1e-2, 5.0, 40000),
        np.logspace(math.log10(5.0), 4, 20000),
    ])
    # Pure-S form: P(x) = (1+x)^2 - 3 = x^2 + 2x - 2, x > sqrt(3)-1
    x_min_pure = math.sqrt(3.0) - 1.0
    xs_pure = xs_pos[xs_pos > x_min_pure + 1e-8]
    # Exact numerator of -f''(Phi) / (alpha^2 x) = (x^4 + 4x^3 - 2x^2 + 8) / (x^2 + 2x - 2)^2
    sos_num = (xs_pure**2 - 1.0) ** 2 + 4.0 * xs_pure**3 + 7.0
    assert np.min(sos_num) > 7.0
    print(f"  Pure-S form [(1+x)^2 - 3] e^(-x): numerator (x^2-1)^2 + 4x^3 + 7 >= {np.min(sos_num):.4f} > 7 => f'' < 0 strictly for ALL x > sqrt(3)-1, ALL alpha>0, ALL b in R")

    # No-scale form: (1+x)^2 e^(-x), x > 0
    x_inflect = math.sqrt(2.0) - 1.0
    xs_wc = xs_pos[xs_pos >= x_inflect]
    fpp_wc_num = xs_wc**2 + 2.0 * xs_wc - 1.0
    assert np.min(fpp_wc_num) >= -1e-12
    print(f"  No-scale form (1+x)^2 e^(-x): f'' <= 0 for ALL x >= sqrt(2)-1 = {x_inflect:.6f} (all weak coupling), ALL alpha>0, ALL b in R")
    for alpha in (1.0, 2.0):
        for b in (0, 1, 2, 3):
            fp = b + alpha * xs_pos * (xs_pos - 1.0) / (xs_pos + 1.0)
            fpp = -(alpha**2) * xs_pos * (xs_pos**2 + 2.0 * xs_pos - 1.0) / (xs_pos + 1.0) ** 2
            M = fpp - fp * (2.0 - fp)
            in_ds = (fp > 0.0) & (fp < 2.0)
            if np.any(in_ds):
                # Analytic verification for b=2: M(x) = alpha*x/(x+1)^2 * [2(x^2-1) + alpha*(x^3 - 3x^2 - x + 1)]
                if b == 2:
                    bracket = 2.0 * (xs_pos[in_ds] ** 2 - 1.0) + alpha * (
                        xs_pos[in_ds] ** 3 - 3.0 * xs_pos[in_ds] ** 2 - xs_pos[in_ds] + 1.0
                    )
                    assert np.all(bracket < 0.0)
                    max_M = float(np.max(alpha * xs_pos[in_ds] * bracket / (xs_pos[in_ds] + 1.0) ** 2))
                else:
                    max_M = float(np.max(M[in_ds]))
                    assert max_M < -0.1
                print(f"    alpha={alpha:.0f}, b={b}: dS domain x in [{xs_pos[in_ds][0]:.2e}, {xs_pos[in_ds][-1]:.4f}], max(f''-f'(2-f')) = {max_M:.4e} < 0 [FORBIDDEN]")
            else:
                print(f"    alpha={alpha:.0f}, b={b}: NO dS domain (f' > 2 everywhere) [FORBIDDEN]")

    # -------------------------------------------------------------------------
    # 4. Complete Quantitative Audit of Appendix B, Figures 1 & 2, Appendix C/D
    # -------------------------------------------------------------------------
    print("\n[4] Audit of arXiv:2506.04059v2 Appendix B, TikZ Figures 1 & 2, and Appendix C/D")
    # 4a. Appendix B with C2 e^{-6sigma}
    C2_bm = 36.0
    s_fig2 = 1.108
    C2_term_at_s = C2_bm * math.exp(-6.0 * sig_bm)
    # Exact roots of Appendix B Eq. (B.1)-(B.4):
    # dV/dsig = 0 => e^{2phi} = 3 C2 y^2 / (2 B y - A), y = e^{-2sig} > A/B for dV/dphi = 0
    ys = np.logspace(math.log10(A_bm / B_bm) + 1e-7, math.log10(A_bm / B_bm) + 6, 50000)

    def dVp_appB(y):
        e2p = 3.0 * C2_bm * y**2 / (2.0 * B_bm * y - A_bm)
        p = 0.5 * math.log(e2p)
        u = b_bm + 2.0 * a_bm * math.exp(-p)
        vnp = D_bm * math.exp(b_bm * p - 2.0 * a_bm * math.exp(-p))
        return 2.0 * e2p * (A_bm * y - B_bm * y**2) + u * vnp

    dvB = np.array([dVp_appB(y) for y in ys])
    scB = np.where(np.diff(np.sign(dvB)))[0]
    assert len(scB) == 1
    y_B = brentq(dVp_appB, ys[scB[0]], ys[scB[0] + 1], xtol=1e-14)
    e2p_B = 3.0 * C2_bm * y_B**2 / (2.0 * B_bm * y_B - A_bm)
    p_B = 0.5 * math.log(e2p_B)
    s_B = -0.5 * math.log(y_B)
    u_B = b_bm + 2.0 * a_bm * math.exp(-p_B)
    x_B = 2.0 * a_bm * math.exp(-p_B)
    vnp_B = D_bm * math.exp(b_bm * p_B - x_B)
    V_B = e2p_B * (A_bm * y_B - B_bm * y_B**2) + C2_bm * y_B**3 + vnp_B
    H_B = np.array([
        [4.0 * e2p_B * (A_bm * y_B - B_bm * y_B**2) + (u_B**2 - x_B) * vnp_B, 2.0 * e2p_B * (-2.0 * A_bm * y_B + 4.0 * B_bm * y_B**2)],
        [2.0 * e2p_B * (-2.0 * A_bm * y_B + 4.0 * B_bm * y_B**2), e2p_B * (4.0 * A_bm * y_B - 16.0 * B_bm * y_B**2) + 36.0 * C2_bm * y_B**3],
    ])
    eigs_B = np.linalg.eigvalsh(H_B)
    assert eigs_B[0] < 0.0 and eigs_B[1] > 0.0
    print(f"  Appendix B eq:A.FullPotential-eq:A.NonPert (L1062-1080) with paper benchmark (C2=36):")
    print(f"    Omitted C2*e^(-6sigma_*) at sigma_*=1.1078 is {C2_term_at_s:.6e} (~{C2_term_at_s/1.55e-6:.0f}x claimed V*=1.55e-6)")
    print(f"    Unique exact critical point: Phi={p_B:.6f} (g_s={math.exp(p_B):.2f}), sigma={s_B:.6f}, V={V_B:.6f}")
    print(f"    Hessian eigenvalues = [{eigs_B[0]:+.6f}, {eigs_B[1]:+.6f}] (SADDLE POINT at strong coupling!)")

    # 4b. TikZ Figure 2 literal audit (lines 1167-1199 of 2506.04059/main.tex)
    coeff_fig2 = A_bm * math.exp(-2.0 * s_fig2) - B_bm * math.exp(-4.0 * s_fig2)
    phi_dot_fig2 = -1.985
    Vtree_f2 = coeff_fig2 * math.exp(2.0 * phi_dot_fig2)
    Vnp_f2 = D_bm * math.exp(b_bm * phi_dot_fig2 - 2.0 * a_bm * math.exp(-phi_dot_fig2))
    Vtot_f2 = Vtree_f2 + Vnp_f2
    dVtot_f2 = 2.0 * Vtree_f2 + (b_bm + 2.0 * a_bm * math.exp(-phi_dot_fig2)) * Vnp_f2
    assert coeff_fig2 > 0.0 and dVtot_f2 > 0.0
    print(f"  TikZ Figure 2 literal audit (s=1.108, phiStar=-1.985):")
    print(f"    Vtree coeff A*e^(-2s) - B*e^(-4s) = {coeff_fig2:+.6e} > 0 => Vtot'(Phi) > 0 for ALL Phi in R!")
    print(f"    At red dot Phi=-1.985: Vtot = {Vtot_f2:.6e} (vs claimed 1.55e-6), Vtot' = {dVtot_f2:+.6e} > 0")

    # 4c. TikZ Figure 1 literal audit (lines 988-1018 of 2506.04059/main.tex)
    D_fig1 = 5.0
    def Vtot_f1(g):
        return -(A_bm * g**2 - B_bm) + D_fig1 * (g**b_bm) * math.exp(-2.0 * a_bm / g)
    def dVtot_f1(g):
        return -2.0 * A_bm * g + D_fig1 * (g**b_bm) * math.exp(-2.0 * a_bm / g) * (b_bm / g + 2.0 * a_bm / g**2)
    res_f1 = minimize_scalar(Vtot_f1, bounds=(0.05, 0.25), method="bounded", options={"xatol": 1e-13})
    g_dot_fig1 = 0.14
    assert abs(res_f1.x - g_dot_fig1) > 0.05 and dVtot_f1(g_dot_fig1) > 0.0
    print(f"  TikZ Figure 1 literal audit (Vtree = B - A*g^2, D=5.0, red dot g=0.14):")
    print(f"    At red dot g=0.14: Vtot = {Vtot_f1(g_dot_fig1):.6e}, dVtot/dg = {dVtot_f1(g_dot_fig1):+.6e} > 0")
    print(f"    Actual minimum of Fig. 1 curve: g = {res_f1.x:.6f}, Vtot = {res_f1.fun:.6e}")

    # 4d. Appendix C/D algebraic contradiction check (lines 1231-1234, 1250)
    appC_ratio = 2.0 / (a_bm - 2.0)
    assert appC_ratio < 0.0
    print(f"  Appendix C/D claimed ratio 2/(a-2) at a=2pi/9: {appC_ratio:.6f} < 0 (paper line 1250 asserts it 'exceeds unity'!)")

    # -------------------------------------------------------------------------
    # 5. Exact 10D Heterotic Reduction Check (2506.04059 Eq. (6), (9), (11), (15))
    # -------------------------------------------------------------------------
    print("\n[5] Exact 10D Heterotic Dimensional Reduction Check (eq:S10string L274, eq:background_fields L336)")
    # 5a. Einstein-frame kinetic coefficients from S_10^S = int sqrt(-g) e^{-2phi} [R + 4(dphi)^2]
    # with ds_10^2 = e^{2Phi} g_E + e^{2sigma} delta_IJ and phi = Phi + 3 sigma:
    def L_kin_1d(Adot, Bdot):
        fip = np.array([Adot] * 3 + [Bdot] * 6)
        phi_p = Adot + 3.0 * Bdot
        return float(np.sum(fip**2 - 2.0 * Adot * fip) + np.sum(fip) ** 2 - 4.0 * phi_p**2)

    c_Phi = L_kin_1d(1.0, 0.0)
    c_sig = L_kin_1d(0.0, 1.0)
    c_mix = L_kin_1d(1.0, 1.0) - c_Phi - c_sig
    assert abs(c_Phi - 2.0) < 1e-14 and abs(c_sig - 6.0) < 1e-14 and abs(c_mix) < 1e-14
    print(f"  10D Weyl-rescaled kinetic term: -{c_Phi:.0f}(dPhi)^2 - {c_sig:.0f}(dsigma)^2 (paper L485 writes -(dPhi)^2 - 6(dsigma)^2)")

    # 5b. Torsionful curvature square R_(-)abcd R_(-)^abcd for H_abc = r eps_abc on flat T^3
    eps3 = np.zeros((3, 3, 3))
    for i in range(3):
        for j in range(3):
            for k in range(3):
                if (i, j, k) in [(0, 1, 2), (1, 2, 0), (2, 0, 1)]:
                    eps3[i, j, k] = 1.0
                elif (i, j, k) in [(0, 2, 1), (2, 1, 0), (1, 0, 2)]:
                    eps3[i, j, k] = -1.0
    for r_val, sig_val in [(1.0, 0.0), (2.5, 0.7)]:
        H_flat = r_val * math.exp(-3.0 * sig_val) * eps3
        om = -0.5 * H_flat
        R_t = np.zeros((3, 3, 3, 3))
        for c in range(3):
            for d in range(3):
                for a_i in range(3):
                    for b_i in range(3):
                        R_t[a_i, b_i, c, d] = sum(om[c, a_i, e] * om[d, e, b_i] - om[d, a_i, e] * om[c, e, b_i] for e in range(3))
        H2 = float(np.sum(H_flat**2))
        R2 = float(np.sum(R_t**2))
        assert abs(H2 - 6.0 * r_val**2 * math.exp(-6.0 * sig_val)) < 1e-12
        assert abs(R2 - 0.75 * r_val**4 * math.exp(-12.0 * sig_val)) < 1e-12
        assert abs(R2 - H2**2 / 48.0) < 1e-12
    print("  Flat T^3 with H_abc = r eps_abc, g_IJ = e^(2sigma) delta_IJ:")
    print("    H_abc H^abc = 6 r^2 e^(-6sigma)")
    print("    R_(-)abcd R_(-)^abcd = (3/4) r^4 e^(-12sigma) = (1/48) (H_abc H^abc)^2")
    print("    4D Einstein-frame potential: +(1/2) r^2 e^(2Phi-6sigma) - (3 alpha'/32) r^4 e^(2Phi-12sigma)")

    # -------------------------------------------------------------------------
    # 6. Sharpness Verification: W = W0 + A1 e^{-a1 S} (Constructive Interference)
    # -------------------------------------------------------------------------
    print("\n[6] Sharpness of Theorem 1: Weak-Coupling dS Minimum via W = W0 + A1 e^(-a1 S)")
    for alpha, g_t, b_s in [(1.0, 0.10, 1.0), (2.0, 0.25, 1.0)]:
        phi_t = math.log(g_t)
        S_t = math.exp(-alpha * phi_t)
        x_t = 2.0 * a_bm * S_t
        fp_t = 1.5
        emx2 = math.exp(-x_t / 2.0)
        r_ratio = alpha * x_t * (x_t - 1.0) * emx2 / (fp_t - b_s) - (1.0 + x_t) * emx2
        g_val = r_ratio + (1.0 + x_t) * emx2
        gp_val = 0.5 * (1.0 - x_t) * emx2
        gpp_val = 0.25 * (x_t - 3.0) * emx2
        fpp_val = 2.0 * alpha**2 * x_t * (gp_val / g_val + x_t * (gpp_val * g_val - gp_val**2) / g_val**2)
        D0 = (2.0 * K_bm * math.exp(2.0 * phi_t)) / (fp_t * math.exp(b_s * phi_t) * g_val**2)

        def V_sharp(p, s):
            S = math.exp(-alpha * p)
            x = 2.0 * a_bm * S
            vnp = D0 * math.exp(b_s * p) * (r_ratio + (1.0 + x) * math.exp(-x / 2.0)) ** 2
            return math.exp(2.0 * p) * (-A_bm * math.exp(-2.0 * s) + B_bm * math.exp(-4.0 * s)) + vnp

        V_min = V_sharp(phi_t, sig_bm)
        h1 = 1e-6
        h2 = 1e-4
        dVp = (V_sharp(phi_t + h1, sig_bm) - V_sharp(phi_t - h1, sig_bm)) / (2 * h1)
        dVs = (V_sharp(phi_t, sig_bm + h1) - V_sharp(phi_t, sig_bm - h1)) / (2 * h1)
        Vpp = (V_sharp(phi_t + h2, sig_bm) - 2 * V_min + V_sharp(phi_t - h2, sig_bm)) / h2**2
        Vss = (V_sharp(phi_t, sig_bm + h2) - 2 * V_min + V_sharp(phi_t, sig_bm - h2)) / h2**2
        Vps = (
            V_sharp(phi_t + h2, sig_bm + h2)
            - V_sharp(phi_t + h2, sig_bm - h2)
            - V_sharp(phi_t - h2, sig_bm + h2)
            + V_sharp(phi_t - h2, sig_bm - h2)
        ) / (4 * h2**2)
        Vpp_exact = (2.0 * K_bm * math.exp(2.0 * phi_t) / fp_t) * (fpp_val - fp_t * (2.0 - fp_t))
        assert V_min > 0.0 and Vpp > 0.0 and Vss > 0.0
        assert abs(dVp) / V_min < 1e-7 and abs(dVs) / V_min < 1e-7
        assert abs(Vpp - Vpp_exact) / Vpp_exact < 1e-6
        assert abs(Vps) / Vss < 1e-7

        # Locate left (weak-coupling) barrier and right (strong-coupling) barrier along sigma = sigma_*
        res_L = minimize_scalar(lambda p: -V_sharp(p, sig_bm), bounds=(phi_t - 4.0, phi_t - 1e-4), method="bounded", options={"xatol": 1e-12})
        phi_bL, V_bL = res_L.x, -res_L.fun
        res_R = minimize_scalar(lambda p: -V_sharp(p, sig_bm), bounds=(phi_t + 1e-4, 8.0), method="bounded", options={"xatol": 1e-12})
        phi_bR, V_bR = res_R.x, -res_R.fun
        B_HM_L = 24.0 * math.pi**2 * (1.0 / V_min - 1.0 / V_bL)
        assert V_bL > V_min and V_bR > V_min and B_HM_L > 0.0
        assert V_sharp(phi_bR + 4.0, sig_bm) < 0.0  # confirms turnover to V -> -inf at strong coupling
        print(f"  Case alpha={alpha:.0f}, g_s*={g_t:.2f} (Phi*={phi_t:.4f}, x*={x_t:.4f}, b={b_s:.0f}):")
        print(f"    W0/A1 = {r_ratio:.6e}, D0 = {D0:.6e}")
        print(f"    f'(Phi*) = {fp_t:.4f}, f''(Phi*) = {fpp_val:.4f} > f'(2-f') = {fp_t*(2-fp_t):.4f}")
        print(f"    V_* = {V_min:.6e} > 0, V_pp = {Vpp_exact:.6e} (FD rel err {abs(Vpp-Vpp_exact)/Vpp_exact:.2e}), V_ss = {Vss:.6e} > 0, V_ps = {Vps:.2e}")
        print(f"    Weak-coupling barrier (to Phi->-inf, V->0+): Phi_bar = {phi_bL:.4f} (g_s={math.exp(phi_bL):.4f}), V_bar/V_* = {V_bL/V_min:.4f}, B_HM = {B_HM_L:.4e}")
        print(f"    Strong-coupling barrier (to Phi->+inf, V->-inf): Phi_bar = {phi_bR:.4f}, V_bar = {V_bR:.4e}")

    print("\n" + "=" * 78)
    print("ALL VERIFICATION ASSERTIONS PASSED (EXIT 0)")
    print("=" * 78)


if __name__ == "__main__":
    main()
