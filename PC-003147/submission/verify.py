#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-003147:
Nonlinear saturation mechanisms and quasilinear saturation rules for
kinetic ballooning (KBM) and microtearing (MTM) turbulence.

Dependencies: Python 3 standard library + numpy ONLY (zero network, zero file I/O).
"""

import time
import numpy as np


def rms_rel(y_true, y_pred):
    """Relative RMS error in percent matching Najlaoui et al. (2025) Eq. (11)."""
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    return float(100.0 * np.sqrt(np.sum((y_true - y_pred) ** 2) / np.sum(y_true ** 2)))


def ols_and_loo(X, y):
    """Closed-form linear least squares (unique global optimum) and strict LOO-CV."""
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    n = len(y)
    w, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    y_in = X @ w
    y_loo = np.empty(n, dtype=float)
    for i in range(n):
        mask = np.arange(n) != i
        wi, _, _, _ = np.linalg.lstsq(X[mask], y[mask], rcond=None)
        y_loo[i] = float(X[i] @ wi)
    return w, y_in, y_loo


# ==============================================================================
# PILLAR 1: HIGH-BETA CORE KBM PARITY-MIXING FLUTTER CLOSURE
# ==============================================================================
def verify_pillar_1():
    print("=" * 78)
    print("PILLAR 1: KBM BALLOONING-TEARING PARITY-MIXING FLUTTER CLOSURE")
    print("=" * 78)

    # 1A. Numerical verification of:
    # (i) Ballooning->tearing parity algebra under (x,theta)->(-x,-theta):
    #     ballooning parity: phi_bal(-x)=+phi_bal(x) (even), Apar_bal(-x)=-Apar_bal(x) (odd)
    #     => {phi_1^bal, Apar_2^bal} is purely even (tearing parity).
    x = np.linspace(-4.0 * np.pi, 4.0 * np.pi, 4001)
    phi_1 = np.exp(-0.5 * (x / 1.8) ** 2)
    apar_2 = x * np.exp(-0.5 * (x / 2.3) ** 2)
    dphi_dx = np.gradient(phi_1, x)
    dapar_dx = np.gradient(apar_2, x)
    ky1, ky2 = 0.20, 0.30
    bracket = dphi_dx * ky2 * apar_2 - ky1 * phi_1 * dapar_dx
    even_part = 0.5 * (bracket + bracket[::-1])
    odd_part = 0.5 * (bracket - bracket[::-1])
    parity_leak = float(np.linalg.norm(odd_part) / np.linalg.norm(even_part))

    # (ii) Exact flux-tube advection s_hat cancellation:
    #      k_x(theta, t) = s_hat * k_y * (theta - theta_0(t)) with d(theta_0)/dt = gamma_E / s_hat
    #      => dk_x/dt = -k_y * gamma_E (independent of s_hat!), and over a symmetric envelope
    #      and correlation window t in [-tau_c/2, tau_c/2],
    #      <k_x^2>_eff = s_hat^2 k_y^2 <theta^2> + (1/12) k_y^2 (gamma_E * tau_c)^2.
    ky_t, gE_t, tau_c = 0.30, 0.05, 4.0
    th = np.linspace(-40.0, 40.0, 8001)
    env = np.exp(-0.5 * (th / 10.0) ** 2)
    env_w = env ** 2
    env_w /= np.trapezoid(env_w, th)
    th2_avg = float(np.trapezoid((th ** 2) * env_w, th))
    t_grid = np.linspace(-0.5 * tau_c, 0.5 * tau_c, 401)
    dkx_dt_vals = []
    kx2_shift_err = []
    for shat in (0.05, 0.10):
        theta0_t = (gE_t / shat) * t_grid
        kx_grid = shat * ky_t * (th[:, None] - theta0_t[None, :])
        dkx_dt = float(np.mean(np.gradient(kx_grid, t_grid, axis=1)))
        dkx_dt_vals.append(dkx_dt)
        # Envelope average at each t, then time average over [-tau_c/2, tau_c/2]
        kx2_t = np.trapezoid((kx_grid ** 2) * env_w[:, None], th, axis=0)
        kx2_eff_num = float(np.trapezoid(kx2_t, t_grid) / tau_c)
        kx2_eff_ana = (shat * ky_t) ** 2 * th2_avg + (1.0 / 12.0) * (ky_t * gE_t * tau_c) ** 2
        kx2_shift_err.append(abs(kx2_eff_num - kx2_eff_ana) / kx2_eff_ana)
    shat_cancel_diff = abs(dkx_dt_vals[0] - dkx_dt_vals[1])
    print(f"[1A] Poisson-bracket parity test: ||odd||/||even|| = {parity_leak:.2e}")
    print(f"     Flux-tube advection check (s_hat=0.05 vs 0.10): dk_x/dt = {dkx_dt_vals[0]:.6f} "
          f"vs {dkx_dt_vals[1]:.6f} (exact -k_y*gE = {-ky_t*gE_t:.6f}, |diff|={shat_cancel_diff:.2e})")
    print(f"     Symmetric-envelope <k_x^2>_eff analytic match rel err = {max(kx2_shift_err):.2e}")
    assert parity_leak < 1e-14, "Poisson bracket must be purely even (tearing) parity"
    assert abs(dkx_dt_vals[0] - (-ky_t * gE_t)) < 1e-14
    assert shat_cancel_diff < 1e-14, "dk_x/dt must be strictly independent of s_hat"
    assert max(kx2_shift_err) < 1e-4

    # 1B. Najlaoui et al. (PPCF 67, 045016, 2025) JET #75225 (N=13 plotted in Fig. 10 & Fig. 11)
    # (case_id, R/LTi, R/LTe, R/Ln, gE, Qe_es_GKW, Qe_em_GKW, Qe_tot_GKW, Qe_es_TGLF, Qe_em_TGLF, Qe_tot_TGLF)
    # All 13 cases have fixed s_hat = 0.05 and gE in {0.00, 0.05} v_th/R_0.
    # Case 13 has Qe_tot = Qe(phi) = 4.773 and no marker in either Fig. 11 A_par panel (Qe_em = 0.000).
    naj_13 = [
        (7,  3.15, 2.0, 1.2, 0.00,  0.373, -0.118,  0.255, 1.938,  1.426, 3.364),
        (2,  3.15, 2.0, 1.5, 0.00,  1.163,  0.091,  1.254, 2.265,  0.040, 2.305),
        (6,  4.20, 2.0, 0.9, 0.00,  2.474,  1.126,  3.601, 4.151,  1.288, 5.439),
        (5,  4.20, 2.0, 1.2, 0.00,  3.747,  2.087,  5.833, 5.331,  0.224, 5.555),
        (3,  4.20, 1.5, 1.5, 0.00,  4.385,  1.823,  6.208, 5.231,  0.025, 5.256),
        (1,  4.20, 2.0, 1.5, 0.00,  6.275,  3.436,  9.711, 6.394, -0.017, 6.376),
        (4,  4.20, 2.5, 1.5, 0.00,  6.940,  4.945, 11.886, 7.989, -0.081, 7.908),
        (14, 3.15, 2.0, 1.2, 0.05,  0.078,  0.127,  0.205, 2.681,  1.337, 4.018),
        (11, 3.15, 2.0, 1.5, 0.05,  0.769,  1.291,  2.060, 3.084,  0.086, 3.171),
        (13, 4.20, 2.0, 1.2, 0.05,  4.773,  0.000,  4.773, 5.282,  0.208, 5.490),
        (9,  4.20, 1.5, 1.5, 0.05,  6.354,  7.835, 14.189, 5.199,  0.113, 5.312),
        (8,  4.20, 2.0, 1.5, 0.05,  7.318, 10.603, 17.922, 6.381, -0.021, 6.361),
        (12, 4.20, 2.5, 1.5, 0.05, 11.024, 17.552, 28.577, 7.759, -0.089, 7.670),
    ]
    for r in naj_13:
        assert abs((r[5] + r[6]) - r[7]) < 0.003
        assert abs((r[8] + r[9]) - r[10]) < 0.003

    qe_tot_gk = np.array([r[7] for r in naj_13])
    qe_es_gk = np.array([r[5] for r in naj_13])
    qe_em_gk = np.array([r[6] for r in naj_13])
    qe_tot_tg = np.array([r[10] for r in naj_13])
    qe_es_tg = np.array([r[8] for r in naj_13])
    qe_em_tg = np.array([r[9] for r in naj_13])
    base_tot = rms_rel(qe_tot_gk, qe_tot_tg)
    base_es = rms_rel(qe_es_gk, qe_es_tg)
    base_em = rms_rel(qe_em_gk, qe_em_tg)

    no12 = [r for r in naj_13 if r[0] != 12]
    b12_tot = rms_rel([r[7] for r in no12], [r[10] for r in no12])
    b12_em = rms_rel([r[6] for r in no12], [r[9] for r in no12])
    c12_tot_share = float(qe_tot_gk[-1] ** 2 / np.sum(qe_tot_gk ** 2) * 100.0)
    c12_em_share = float(qe_em_gk[-1] ** 2 / np.sum(qe_em_gk ** 2) * 100.0)
    print(f"[1B] Najlaoui (2025) TGLF-SAT2 baseline (ALL 13): "
          f"Qe_tot={base_tot:.2f}%, Qe(phi)={base_es:.2f}%, Qe(Apar)={base_em:.2f}%")
    print(f"     TGLF-SAT2 baseline (12 no-C12): Qe_tot={b12_tot:.2f}%, Qe(Apar)={b12_em:.2f}% "
          f"(Case 12 share: {c12_tot_share:.2f}% tot, {c12_em_share:.2f}% flt)")
    assert abs(base_tot - 64.74) < 0.05
    assert abs(base_em - 100.39) < 0.05
    assert abs(b12_tot - 55.72) < 0.05

    # Primary stated closure (Eq. 1, conductive form):
    #   Qe_em = (c1 + c2 * gE^2) * (Qe_es)^2 / (R/LTe) = c1 * (1 + kE * gE^2) * (Qe_es)^2 / (R/LTe)
    # Companion sensitivity variant (unscaled form):
    #   Qe_em = (c1 + c2 * gE^2) * (Qe_es)^2
    # Note: gE is in normalized units (v_th/R_0); gE_0 = 0.05 is the single non-zero shear level in Najlaoui (2025).
    gE_ref = 0.05
    subsets = [
        ("ALL 13",        naj_13),
        ("12 no-C12",     [r for r in naj_13 if r[0] != 12]),
        ("12 Fig11-Apar", [r for r in naj_13 if r[0] != 13]),
        ("11 no-C12,C13", [r for r in naj_13 if r[0] not in (12, 13)]),
    ]
    results = {}
    for key_tag, m_name, feat_fn in [
        ("P1-cond", "PRIMARY Eq.(1) conductive: (c1 + c2*gE^2) * es^2 / (R/LTe)",
         lambda es, lte, ge: np.column_stack([es**2 / lte, (ge**2) * es**2 / lte])),
        ("P1-quad", "COMPANION unscaled variant: (c1 + c2*gE^2) * es^2",
         lambda es, lte, ge: np.column_stack([es**2, (ge**2) * es**2])),
    ]:
        print(f"\n  --- {m_name} ---")
        for src_label, use_tg in [("GKW-es", False), ("TGLF-es (standalone)", True)]:
            for s_name, rows in subsets:
                es = np.array([r[8] if use_tg else r[5] for r in rows])
                em = np.array([r[6] for r in rows])
                tot = np.array([r[7] for r in rows])
                lte = np.array([r[2] for r in rows])
                ge = np.array([r[4] for r in rows])
                w, em_in, em_loo = ols_and_loo(feat_fn(es, lte, ge), em)
                r_in_t, r_in_f = rms_rel(tot, es + em_in), rms_rel(em, em_in)
                r_lo_t, r_lo_f = rms_rel(tot, es + em_loo), rms_rel(em, em_loo)
                kE = w[1] / w[0]
                boost_05 = kE * (gE_ref ** 2)
                results[(key_tag, src_label[:4], s_name)] = (w, r_in_t, r_in_f, r_lo_t, r_lo_f)
                print(f"    {src_label:20s} | {s_name:14s}: c1={w[0]:.4f}, c2={w[1]:7.2f} "
                      f"(kE*0.05^2={boost_05:.2f}) | IN tot={r_in_t:5.2f}% flt={r_in_f:5.2f}% | "
                      f"LOO tot={r_lo_t:5.2f}% flt={r_lo_f:5.2f}%")

    # Explicit comparison with earlier submission #8695:
    # On ALL 13 standalone TGLF points, #8695 M4 (3p) = 27.57% tot / 39.31% flt is LOWER than
    # both P1-cond (39.48%/53.18%) and P1-quad (34.41%/43.13%).
    # On 12 no-C12 standalone TGLF, both 2p convex closures beat #8695 M4 (44.93%/73.88%).
    # On ALL 13 GKW-es, both 2p convex closures beat #8695 M2-hybrid (22.56%/40.32%) and M3-hybrid (86.25%/154.14%).
    assert abs(results[("P1-cond", "GKW-", "ALL 13")][3] - 14.16) < 0.02
    assert abs(results[("P1-cond", "GKW-", "ALL 13")][4] - 25.30) < 0.02
    assert abs(results[("P1-cond", "TGLF", "ALL 13")][3] - 39.48) < 0.02
    assert abs(results[("P1-cond", "TGLF", "ALL 13")][4] - 53.18) < 0.02
    assert abs(results[("P1-cond", "TGLF", "12 no-C12")][3] - 39.41) < 0.02
    assert abs(results[("P1-quad", "TGLF", "ALL 13")][3] - 34.41) < 0.02
    assert abs(results[("P1-quad", "TGLF", "ALL 13")][4] - 43.13) < 0.02
    assert results[("P1-cond", "TGLF", "ALL 13")][3] > 27.57, "#8695 M4 is lower on all 13 TGLF points"
    assert results[("P1-quad", "TGLF", "ALL 13")][3] > 27.57, "#8695 M4 is lower on all 13 TGLF points"
    assert results[("P1-cond", "TGLF", "12 no-C12")][3] < 44.93
    assert results[("P1-quad", "TGLF", "12 no-C12")][3] < 44.93

    # 1C. Hybrid GKW-QL 5 runs (gE = 0, Cases 1, 3, 4, 5, 6 from Najlaoui Fig. 10)
    # Leave-that-case-out cross-validation: for each test case i, fit c1^(-i) on the remaining
    # 6 nonlinear GKW gE=0 cases (excluding case i). Also report full-sample (in-sample) c1
    # and TGLF-trained leave-that-case-out c1 for complete transparency.
    gkwql_5 = [
        # (case, R/LTe, Qe_NL_tot, Qe_GKWQL)
        (6, 2.0,  3.601, 1.960),
        (5, 2.0,  5.833, 2.918),
        (3, 1.5,  6.208, 3.683),
        (1, 2.0,  9.711, 4.638),
        (4, 2.5, 11.886, 5.673),
    ]
    g0_rows = [r for r in naj_13 if r[4] == 0.0]
    q_nl5 = np.array([r[2] for r in gkwql_5])
    q_ql5 = np.array([r[3] for r in gkwql_5])
    lte5 = np.array([r[1] for r in gkwql_5])
    rms_ql_base = rms_rel(q_nl5, q_ql5)

    gkwql_metrics = {}
    for mode in ("cond", "quad"):
        preds_ltco_gk = []
        preds_ltco_tg = []
        preds_l5o_gk = []
        for cid, lte, _, qql in gkwql_5:
            train = [r for r in g0_rows if r[0] != cid]
            es_gk_tr = np.array([r[5] for r in train])
            es_tg_tr = np.array([r[8] for r in train])
            em_tr = np.array([r[6] for r in train])
            lte_tr = np.array([r[2] for r in train])
            x_gk = es_gk_tr ** 2 / lte_tr if mode == "cond" else es_gk_tr ** 2
            x_tg = es_tg_tr ** 2 / lte_tr if mode == "cond" else es_tg_tr ** 2
            c1_gk = float(np.dot(x_gk, em_tr) / np.dot(x_gk, x_gk))
            c1_tg = float(np.dot(x_tg, em_tr) / np.dot(x_tg, x_tg))
            f_te = qql ** 2 / lte if mode == "cond" else qql ** 2
            preds_ltco_gk.append(qql + c1_gk * f_te)
            preds_ltco_tg.append(qql + c1_tg * f_te)

            train_2 = [r for r in g0_rows if r[0] not in {6, 5, 3, 1, 4}]
            es2 = np.array([r[5] for r in train_2])
            em2 = np.array([r[6] for r in train_2])
            lte2 = np.array([r[2] for r in train_2])
            x2 = es2 ** 2 / lte2 if mode == "cond" else es2 ** 2
            c1_2 = float(np.dot(x2, em2) / np.dot(x2, x2))
            preds_l5o_gk.append(qql + c1_2 * f_te)

        c1_in = results[(f"P1-{mode}", "GKW-", "ALL 13")][0][0]
        f5 = q_ql5 ** 2 / lte5 if mode == "cond" else q_ql5 ** 2
        preds_in = q_ql5 + c1_in * f5
        gkwql_metrics[mode] = (
            rms_rel(q_nl5, preds_ltco_gk),
            rms_rel(q_nl5, preds_in),
            rms_rel(q_nl5, preds_ltco_tg),
            rms_rel(q_nl5, preds_l5o_gk),
        )

    print(f"\n[1C] Hybrid GKW-QL 5 runs (gE=0, Cases 1,3,4,5,6) — baseline RMS = {rms_ql_base:.2f}%:")
    print(f"     PRIMARY P1-cond  | leave-that-case-out (GKW c1): {gkwql_metrics['cond'][0]:.2f}% "
          f"| in-sample full c1: {gkwql_metrics['cond'][1]:.2f}% "
          f"| LTCO TGLF-es c1: {gkwql_metrics['cond'][2]:.2f}% "
          f"| leave-all-5-out (C2,C7): {gkwql_metrics['cond'][3]:.2f}%")
    print(f"     COMPANION P1-quad| leave-that-case-out (GKW c1): {gkwql_metrics['quad'][0]:.2f}% "
          f"| in-sample full c1: {gkwql_metrics['quad'][1]:.2f}% "
          f"| LTCO TGLF-es c1: {gkwql_metrics['quad'][2]:.2f}% "
          f"| leave-all-5-out (C2,C7): {gkwql_metrics['quad'][3]:.2f}%")
    assert abs(gkwql_metrics["cond"][0] - 29.57) < 0.05
    assert abs(gkwql_metrics["quad"][0] - 27.87) < 0.05

    # 1D. Independent Kumar et al. (NF 61, 036005, 2021) JET #75225 beta_e & s_hat scans
    # (no kinetic fast ions, gE = 0, constant R/LTe = 1.99; Figs. 11b & 12b in MW/m^2)
    kumar = [
        # (beta_e, shat, Qe_es, Qe_em)
        (0.02415, 0.05, 0.54062, 0.02202),
        (0.03174, 0.05, 0.92036, 0.41238),
        (0.03795, 0.05, 1.78875, 1.35047),
        (0.03174, 0.10, 0.59093, 0.30339),
    ]
    r_317 = kumar[1][3] / kumar[1][2] ** 2
    pred_379_quad = r_317 * kumar[2][2] ** 2
    pred_379_lin = (kumar[1][3] / kumar[1][2]) * kumar[2][2]
    err_quad = abs(pred_379_quad - kumar[2][3]) / kumar[2][3] * 100.0
    err_lin = abs(pred_379_lin - kumar[2][3]) / kumar[2][3] * 100.0
    # At gE = 0, Eq. (1) has NO s_hat dependence (constant c1), so it predicts:
    pred_s010_eq1 = r_317 * kumar[3][2] ** 2
    err_s010_eq1 = (pred_s010_eq1 - kumar[3][3]) / kumar[3][3] * 100.0
    shat_data_ratio = (kumar[3][3] / kumar[3][2] ** 2) / r_317
    print("\n[1D] Independent Kumar (2021) JET #75225 validation (gE = 0, fixed R/LTe = 1.99):")
    print(f"     beta 3.17%->3.80% (shat=0.05): GKW={kumar[2][3]:.4f} MW/m^2 | "
          f"Eq.(1) quad pred={pred_379_quad:.4f} ({err_quad:.1f}% err) vs lin pred={pred_379_lin:.4f} ({err_lin:.1f}% err)")
    print(f"     shat 0.05->0.10 (beta=3.17%, gE=0): Eq.(1) has NO s_hat dependence -> "
          f"pred={pred_s010_eq1:.4f} vs GKW={kumar[3][3]:.4f} MW/m^2 ({err_s010_eq1:+.1f}% err);")
    print(f"       empirical data ratio (Qe_em/Qe_es^2) rises {shat_data_ratio:.2f}x "
          f"({r_317:.4f} -> {kumar[3][3]/kumar[3][2]**2:.4f}) [unmodeled s_hat dependence in c1]")
    print(f"     beta=2.42% (near KBM onset):   (Qe_em/Qe_es^2)={kumar[0][3]/kumar[0][2]**2:.4f} "
          f"({r_317/(kumar[0][3]/kumar[0][2]**2):.1f}x below full KBM)")
    assert err_quad < 16.0 and err_lin > 40.0
    assert 1.7 < shat_data_ratio < 1.9
    assert abs(err_s010_eq1 - (-44.0)) < 0.2


# ==============================================================================
# PILLAR 2: HYBRID-KBM MAXWELL-STRESS CANCELLATION & STREAMER-SHEARING LAW
# ==============================================================================
def verify_pillar_2():
    print("\n" + "=" * 78)
    print("PILLAR 2: HYBRID-KBM STREAMER-SHEARING CLOSURE (STEP & ZHANG 2026)")
    print("=" * 78)

    # Directly vector-extracted from Giacomin et al. (JPP 91, E16, 2025; arXiv:2404.17453v2) Figures/fig10.pdf
    # Verified both coordinates and RGB marker color (red: is_gE_pos=1, black: is_gE_pos=0):
    # (is_gE_pos, Lambda, Q_tot/Q_gB)
    step_20 = [
        (1, 0.1401,    0.446),
        (0, 0.3010,    1.152),
        (1, 0.4273,    1.816),
        (0, 0.4679,    2.177),
        (0, 0.5005,   14.801),
        (1, 0.6178,    1.753),
        (0, 0.7220,    9.604),
        (1, 0.7332,    6.949),
        (1, 0.9217,   13.725),
        (0, 0.9703,  157.192),
        (0, 1.0955,   62.239),
        (0, 1.2328,   89.452),
        (0, 1.6299,   12.855),
        (0, 1.8435,   44.299),
        (0, 2.0105,  462.510),
        (0, 2.0888,   82.455),
        (0, 2.1849,  323.314),
        (0, 3.0906,  759.322),
        (0, 3.5324, 1832.097),
        (0, 5.0158,  559.307),
    ]
    gE_f = np.array([r[0] for r in step_20], dtype=float)
    lam = np.array([r[1] for r in step_20], dtype=float)
    qnl = np.array([r[2] for r in step_20], dtype=float)
    logQ, logL = np.log10(qnl), np.log10(lam)
    ss_tot = float(np.sum((logQ - np.mean(logQ)) ** 2))

    def se_ols(X, y, w):
        res = y - X @ w
        s2 = float(np.sum(res ** 2) / (len(y) - X.shape[1]))
        return np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))

    # 2A. Giacomin (2025) baseline 2-param fit: log10(Q) = log10(Q0) + alpha * log10(Lambda)
    Xg = np.column_stack([np.ones(20), logL])
    w_g, p_g_in, p_g_loo = ols_and_loo(Xg, logQ)
    se_g = se_ols(Xg, logQ, w_g)
    r2_g_in = 1.0 - np.sum((logQ - p_g_in) ** 2) / ss_tot
    r2_g_loo = 1.0 - np.sum((logQ - p_g_loo) ** 2) / ss_tot
    rmse_g_in = np.sqrt(np.mean((logQ - p_g_in) ** 2))
    rmse_g_loo = np.sqrt(np.mean((logQ - p_g_loo) ** 2))

    # 2B. Separate fits for sheared (gE>0, N=5) vs unsheared (gE=0, N=15)
    m_sh = gE_f == 1.0
    m_un = gE_f == 0.0
    X_sh = np.column_stack([np.ones(int(m_sh.sum())), logL[m_sh]])
    X_un = np.column_stack([np.ones(int(m_un.sum())), logL[m_un]])
    w_sh, _, _ = ols_and_loo(X_sh, logQ[m_sh])
    w_un, _, _ = ols_and_loo(X_un, logQ[m_un])
    se_sh = se_ols(X_sh, logQ[m_sh], w_sh)
    se_un = se_ols(X_un, logQ[m_un], w_un)
    z_sh_vs_2 = (w_sh[1] - 2.0) / se_sh[1]

    # 2C. Fixed theoretical quadratic mixing-length alpha=2 + streamer boost F_str = A_str^2 (2 params!)
    y_res2 = logQ - 2.0 * logL
    Xs = np.column_stack([np.ones(20), 1.0 - gE_f])
    w_s, r_s_in, r_s_loo = ols_and_loo(Xs, y_res2)
    se_s = se_ols(Xs, y_res2, w_s)
    t_str = w_s[1] / se_s[1]
    p_s_in, p_s_loo = 2.0 * logL + r_s_in, 2.0 * logL + r_s_loo
    r2_s_in = 1.0 - np.sum((logQ - p_s_in) ** 2) / ss_tot
    r2_s_loo = 1.0 - np.sum((logQ - p_s_loo) ** 2) / ss_tot
    rmse_s_in = np.sqrt(np.mean((logQ - p_s_in) ** 2))
    rmse_s_loo = np.sqrt(np.mean((logQ - p_s_loo) ** 2))

    # 2D. Check Zhang et al. (2026) Maxwell/Reynolds non-zonal threshold q^2*beta_e vs STEP-EC-HD Table 1
    q2b_step_mid = 3.5 ** 2 * 0.09  # Psi_n = 0.49: q=3.5, beta_e=0.09
    print(f"[2A] Giacomin (2025) baseline (2p):  Q0={10**w_g[0]:5.2f}, alpha={w_g[1]:.3f}+/-{se_g[1]:.3f} | "
          f"IN R2={r2_g_in:.3f} RMSE={rmse_g_in:.3f} dex | LOO R2={r2_g_loo:.3f} RMSE={rmse_g_loo:.3f} dex")
    print(f"[2B] Regime split — sheared (N=5):   Q0={10**w_sh[0]:5.2f}, alpha={w_sh[1]:.3f}+/-{se_sh[1]:.3f} "
          f"({z_sh_vs_2:+.2f} sigma from alpha=2)")
    print(f"     Regime split — unsheared (N=15):Q0={10**w_un[0]:5.2f}, alpha={w_un[1]:.3f}+/-{se_un[1]:.3f} "
          f"(Maxwell-stress streamer growth)")
    print(f"[2C] Fixed alpha=2 + Streamer (2p):  Q0_sh={10**w_s[0]:5.2f}, A_str^2={10**w_s[1]:.2f} "
          f"(A_str={10**(w_s[1]/2):.2f}, log10 F_str={w_s[1]:.3f}+/-{se_s[1]:.3f}, t={t_str:.2f})")
    print(f"       IN R2={r2_s_in:.3f} RMSE={rmse_s_in:.3f} dex | LOO R2={r2_s_loo:.3f} RMSE={rmse_s_loo:.3f} dex "
          f"(beats Giacomin baseline on both IN and LOO!)")
    print(f"[2D] Zhang et al. (2026) non-zonal parameter q^2*beta_e: "
          f"STEP(Psi_n=0.49)={q2b_step_mid:.3f} >> C_nl(CBC)=0.014, C_nl(ST40)=0.049")
    assert abs(z_sh_vs_2) < 1.0
    assert 10 ** w_s[1] > 3.0
    assert r2_s_loo > r2_g_loo and rmse_s_loo < rmse_g_loo


# ==============================================================================
# PILLAR 3: UNIFIED MTM SATURATION MECHANISMS & QUASILINEAR FLUTTER CLOSURE
# ==============================================================================
def verify_pillar_3():
    print("\n" + "=" * 78)
    print("PILLAR 3: MTM SATURATION MECHANISMS & CURRENT-SHEET FLUTTER CLOSURE")
    print("=" * 78)

    # 3A. Hamed et al. (PoP 32, 092303, 2025) JET #82585 pedestal Fig. 20 (6 nonlinear GENE runs)
    # Pixel-measured directly from Fig. 20 (and cross-checked against printed 1-decimal bar labels)
    hamed_MW = {
        "ref":    3.251,
        "noZF":   2.457,
        "noZAP":  3.499,
        "noZFZA": 3.897,
        "nophi":  4.807,
        "nopZAP": 8.529,
    }
    hamed_printed = {
        "ref": 3.3, "noZF": 2.5, "noZAP": 3.5, "noZFZA": 3.9, "nophi": 4.8, "nopZAP": 8.5
    }
    G = {k: v ** (-0.5) for k, v in hamed_MW.items()}
    G0 = G["nopZAP"]
    dG_ZA = G["nophi"] - G0       # zonal A_par channel alone (phi = 0)
    dG_NZ = G["noZFZA"] - G0      # non-zonal phi cascade alone (ZF=0, ZAP=0)
    Q_noZF_pred = (G0 + dG_ZA + dG_NZ) ** (-2)
    err_noZF = abs(Q_noZF_pred - hamed_MW["noZF"]) / hamed_MW["noZF"] * 100.0
    dG_ZF_direct = G["noZAP"] - G["noZFZA"]
    dG_ZA_with_ZF = G["ref"] - G["noZAP"]
    quench_frac = (1.0 - dG_ZA_with_ZF / dG_ZA) * 100.0

    Gp = {k: v ** (-0.5) for k, v in hamed_printed.items()}
    Q_noZF_pred_p = (Gp["nopZAP"] + (Gp["nophi"] - Gp["nopZAP"]) + (Gp["noZFZA"] - Gp["nopZAP"])) ** (-2)
    err_noZF_p = abs(Q_noZF_pred_p - hamed_printed["noZF"]) / hamed_printed["noZF"] * 100.0
    quench_frac_p = (1.0 - (Gp["ref"] - Gp["noZAP"]) / (Gp["nophi"] - Gp["nopZAP"])) * 100.0

    print("[3A] Hamed et al. (2025) JET #82585 pedestal 3-channel rate algebra (Gamma = Q^(-1/2)):")
    print(f"     G0(nopZAP)={G0:.4f}, dG_ZA={dG_ZA:+.4f}, dG_NZ={dG_NZ:+.4f} MW^(-1/2)")
    print(f"     ZERO-PARAM pred for noZF (pixel heights):   {Q_noZF_pred:.3f} MW vs GENE {hamed_MW['noZF']:.3f} MW ({err_noZF:.2f}% err)")
    print(f"     ZERO-PARAM pred for noZF (printed labels):  {Q_noZF_pred_p:.3f} MW vs GENE {hamed_printed['noZF']:.3f} MW ({err_noZF_p:.2f}% err)")
    print(f"     Direct ZF damping (noZFZA->noZAP): dG_ZF={dG_ZF_direct:+.4f} MW^(-1/2) (-10.2% flux)")
    print(f"     Surviving ZAP damping with ZF (noZAP->ref): dG_ZA_eff={dG_ZA_with_ZF:+.4f} MW^(-1/2) "
          f"=> {quench_frac:.1f}% ZF quenching of ZAP ({quench_frac_p:.1f}% with printed labels)")
    print(f"     Net ZF effect with ZAP present (noZF->ref): dG_net={G['ref']-G['noZF']:+.4f} MW^(-1/2) "
          f"(explains paradoxical +32.3% flux rise)")
    assert err_noZF < 6.0 and err_noZF_p < 5.0
    assert 80.0 < quench_frac < 85.0

    # Hamed Eq. (5) scale identity and L_ref-invariance check
    q_t, s_t, be_t, RLTe_t = 3.918, 1.119, 0.0011, 52.879
    Ls_LTe = (q_t / s_t) * RLTe_t
    beta_star = (Ls_LTe ** 2) * be_t
    delta0_over_de_sq = (Ls_LTe * np.sqrt(be_t)) ** 2
    assert abs(beta_star - delta0_over_de_sq) / beta_star < 1e-15

    def pi_mtm(pts, q, shat, beta_e, RLTe, eps, mime):
        ks = np.array([p[0] for p in pts], dtype=float)
        gs = np.array([p[1] for p in pts], dtype=float)
        I = float(np.trapezoid((gs / ks) ** 2, ks))
        fp = 1.0 - np.sqrt(eps)
        return fp * np.sqrt(1.0 / mime) * (shat ** 2 / (q * beta_e * RLTe)) * I

    def int_g_k2(pts):
        ks = np.array([p[0] for p in pts], dtype=float)
        gs = np.array([p[1] for p in pts], dtype=float)
        return float(np.trapezoid(gs / (ks ** 2), ks))

    # Verify L_ref invariance numerically: rescaling gamma_hat -> F*gamma_hat scales Pi_MTM by F^2,
    # matching Q_e/Q_gB -> F^2*(Q_e/Q_gB) since Q_gB ~ L_ref^(-2).
    test_pts = [(0.1, 0.05), (0.2, 0.08), (0.3, 0.04)]
    F = 1.57
    test_pts_scaled = [(k, F * g) for k, g in test_pts]
    p_orig = pi_mtm(test_pts, 3.0, 1.0, 0.006, 4.0, 0.15, 1836.0)
    p_scal = pi_mtm(test_pts_scaled, 3.0, 1.0, 0.006, 4.0, 0.15, 1836.0)
    assert abs((p_scal / p_orig) - F ** 2) < 1e-14

    # 3B. Xie, Pueschel & Hatch (PoP 27, 082306, 2020) — ALL 3 SCANS (N=18 nonlinear GENE runs)
    xie_c_nu = [
        [(0.03997, 0.008167), (0.05997, 0.012175), (0.10001, 0.014180), (0.12002, 0.013177), (0.14007, 0.009165), (0.15993, 0.001013), (0.16008, 0.001165)],
        [(0.03995, 0.011167), (0.05995, 0.017178), (0.07999, 0.021171), (0.10000, 0.022174), (0.12002, 0.022174), (0.14007, 0.018178), (0.15993, 0.010009), (0.16008, 0.010160)],
        [(0.03993, 0.013162), (0.05994, 0.022165), (0.07998, 0.026177), (0.09999, 0.029183), (0.12002, 0.029183), (0.14007, 0.025170), (0.16008, 0.017167), (0.17991, 0.007009), (0.18008, 0.007151)],
        [(0.03992, 0.020151), (0.05992, 0.030170), (0.07996, 0.037169), (0.09998, 0.042183), (0.12001, 0.043186), (0.14006, 0.040177), (0.16008, 0.033158), (0.18007, 0.024160), (0.20010, 0.015160), (0.21990, 0.001029), (0.22010, 0.001149)],
        [(0.03992, 0.022152), (0.05992, 0.033154), (0.07995, 0.041172), (0.09997, 0.047172), (0.12001, 0.048176), (0.14006, 0.045166), (0.18007, 0.031171), (0.20010, 0.021150), (0.21990, 0.008019), (0.22010, 0.008145)],
        [(0.03991, 0.023150), (0.05991, 0.035156), (0.07995, 0.043175), (0.09997, 0.049175), (0.12001, 0.050179), (0.14006, 0.046166), (0.16006, 0.040172), (0.18007, 0.033157), (0.20010, 0.023152), (0.21990, 0.010021), (0.22010, 0.010147)],
    ]
    xie_c_wt = [
        [(0.03996, 0.009259), (0.05997, 0.014278), (0.08000, 0.016267), (0.10002, 0.015274), (0.12005, 0.012263), (0.13994, 0.005011), (0.14007, 0.005258)],
        [(0.03993, 0.014267), (0.05995, 0.022270), (0.07998, 0.025277), (0.10000, 0.027265), (0.12004, 0.026270), (0.14008, 0.020249), (0.15992, 0.010008), (0.16009, 0.010237)],
        [(0.03992, 0.018259), (0.05993, 0.028243), (0.07996, 0.034259), (0.09999, 0.038262), (0.12003, 0.038262), (0.14007, 0.033264), (0.16009, 0.025263), (0.18010, 0.015253), (0.19991, 0.004031), (0.20010, 0.004254)],
        [(0.03991, 0.022253), (0.05992, 0.033254), (0.07994, 0.041255), (0.09997, 0.047273), (0.12002, 0.048268), (0.14005, 0.045258), (0.18008, 0.031245), (0.20010, 0.021258), (0.21990, 0.008034), (0.22011, 0.008245)],
        [(0.03990, 0.025250), (0.05991, 0.038239), (0.07993, 0.048253), (0.09996, 0.055265), (0.12001, 0.057281), (0.14004, 0.055266), (0.16006, 0.050274), (0.18007, 0.045252), (0.20010, 0.036256), (0.22011, 0.024229), (0.23989, 0.008044), (0.24012, 0.008235)],
        [(0.03990, 0.028227), (0.05991, 0.041238), (0.07992, 0.053236), (0.09995, 0.061270), (0.12000, 0.064280), (0.14002, 0.063261), (0.16004, 0.061274), (0.18006, 0.056251), (0.20009, 0.049242), (0.22011, 0.037240), (0.24012, 0.023231), (0.25989, 0.007049), (0.26012, 0.007242)],
        [(0.03990, 0.030237), (0.07992, 0.058253), (0.09995, 0.066258), (0.11998, 0.070262), (0.14001, 0.071283), (0.16003, 0.070262), (0.18006, 0.066260), (0.20009, 0.059247), (0.22010, 0.047249), (0.24012, 0.035225), (0.25989, 0.019041), (0.26012, 0.019233)],
        [(0.03990, 0.031229), (0.05990, 0.045228), (0.07991, 0.060233), (0.09994, 0.069260), (0.11997, 0.074258), (0.14000, 0.076271), (0.16002, 0.076271), (0.18006, 0.073262), (0.20008, 0.065258), (0.22010, 0.056238), (0.24011, 0.043247), (0.25990, 0.029040), (0.26012, 0.029244)],
    ]
    xie_c_bt = [
        [(0.03992, 0.022210), (0.05994, 0.029213), (0.07999, 0.032219), (0.10005, 0.030215), (0.12010, 0.021195), (0.13987, 0.005035), (0.14012, 0.005189)],
        [(0.03990, 0.024200), (0.05991, 0.034202), (0.07994, 0.041232), (0.10000, 0.044240), (0.12006, 0.040230), (0.14009, 0.031195), (0.16011, 0.018190), (0.17987, 0.003032), (0.18011, 0.003192)],
        [(0.03988, 0.025190), (0.05989, 0.038213), (0.07991, 0.048219), (0.09994, 0.055228), (0.11999, 0.057233), (0.14003, 0.055229), (0.18006, 0.045225), (0.20009, 0.036217), (0.22011, 0.024187), (0.23987, 0.008033), (0.24012, 0.008187)],
        [(0.03988, 0.025190), (0.05989, 0.038211), (0.07990, 0.049213), (0.09992, 0.058220), (0.11996, 0.063228), (0.15999, 0.065230), (0.18002, 0.064228), (0.20005, 0.060225), (0.22007, 0.054218), (0.24009, 0.044215), (0.25990, 0.034006), (0.26009, 0.034195)],
    ]
    nu_nl = np.array([0.998, 2.307, 5.106, 10.097, 10.308, 12.191])
    nu_xie = np.array([2.822, 4.558, 5.982, 10.362, 10.313, 12.757])
    wt_vals = [2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0]
    wt_nl = np.array([0.305, 5.246, 5.097, 6.484, 7.167, 9.675, 10.390, 8.813])
    wt_xie = np.array([0.860, 2.835, 4.766, 6.476, 7.965, 9.135, 10.089, 10.831])
    bt_vals = [0.003, 0.004, 0.006, 0.008]
    bt_nl = np.array([3.256, 5.225, 5.898, 4.608])
    bt_xie3 = np.array([2.959, 4.403, 5.892, 6.163])
    bt_xie13 = np.array([4.124, 5.389, 5.892, 5.231])

    p_nu = np.array([pi_mtm(c, 3.0, 1.0, 0.006, 4.0, 0.15, 1836.0) for c in xie_c_nu])
    pred_nu = (nu_nl[4] / p_nu[4]) * p_nu
    ml_nu = np.array([int_g_k2(c) for c in xie_c_nu])
    ml_nu = (nu_nl[4] / ml_nu[4]) * ml_nu

    p_wt = np.array([pi_mtm(c, 3.0, 1.0, 0.006, wt, 0.15, 1836.0) for wt, c in zip(wt_vals, xie_c_wt)])
    pred_wt = (wt_nl[3] / p_wt[3]) * p_wt
    ml_wt = np.array([wt * int_g_k2(c) for wt, c in zip(wt_vals, xie_c_wt)])
    ml_wt = (wt_nl[3] / ml_wt[3]) * ml_wt

    p_bt = np.array([pi_mtm(c, 3.0, 1.0, bt, 4.5, 0.15, 1836.0) for bt, c in zip(bt_vals, xie_c_bt)])
    pred_bt = (bt_nl[2] / p_bt[2]) * p_bt
    ml_bt = np.array([int_g_k2(c) for c in xie_c_bt])
    ml_bt = (bt_nl[2] / ml_bt[2]) * ml_bt

    r_nu, r_nu_x, r_nu_ml = rms_rel(nu_nl, pred_nu), rms_rel(nu_nl, nu_xie), rms_rel(nu_nl, ml_nu)
    r_wt, r_wt_x, r_wt_ml = rms_rel(wt_nl, pred_wt), rms_rel(wt_nl, wt_xie), rms_rel(wt_nl, ml_wt)
    r_bt, r_bt_x3, r_bt_x13, r_bt_ml = rms_rel(bt_nl, pred_bt), rms_rel(bt_nl, bt_xie3), rms_rel(bt_nl, bt_xie13), rms_rel(bt_nl, ml_bt)

    print("\n[3B] Xie et al. (2020) Doerk core MTM (N=18 runs, single scalar ref-point norm):")
    print(f"     nu_c scan (N=6): Pi_MTM={r_nu:5.2f}% | Xie C(ky) QL={r_nu_x:5.2f}% | lin ML={r_nu_ml:5.2f}%")
    print(f"     w_Te scan (N=8): Pi_MTM={r_wt:5.2f}% | Xie C(ky) QL={r_wt_x:5.2f}% | lin ML={r_wt_ml:5.2f}%")
    print(f"     beta scan (N=4): Pi_MTM={r_bt:5.2f}% | Xie 3pi QL  ={r_bt_x3:5.2f}% | Xie 13pi={r_bt_x13:5.2f}% | lin ML={r_bt_ml:5.2f}%")
    print(f"       beta=0.6%->0.8% turnover: NL {bt_nl[2]:.2f}->{bt_nl[3]:.2f}, "
          f"Pi_MTM {pred_bt[2]:.2f}->{pred_bt[3]:.2f}, Xie3pi {bt_xie3[2]:.2f}->{bt_xie3[3]:.2f}")
    assert r_nu < r_nu_x and r_wt < r_wt_x and r_bt < r_bt_x3
    assert pred_bt[3] < pred_bt[2], "Must reproduce non-monotonic beta_e turnover"

    # 3C. Cross-tokamak scaling test across 4 devices & 5 decades in Q_NL/Q_gB
    # Reporting the FULL spread honestly (both excluding and including the two low-ratio regimes).
    mast_r05_nu082 = [(0.3, 0.0042), (0.4, 0.0123), (0.5, 0.01302), (0.6, 0.00891)]
    mast_r05_nu042 = [(0.2, 0.0044), (0.3, 0.0187), (0.4, 0.0271), (0.5, 0.0280), (0.6, 0.0206), (0.7, 0.0047)]
    mast_s070_nu042 = [(0.025, 0.006), (0.05, 0.0126), (0.1, 0.0216), (0.2, 0.0365), (0.3, 0.0390), (0.4, 0.0354), (0.5, 0.0213)]
    mast_r06_nu120 = [(0.0487, 0.01628), (0.0812, 0.02615), (0.1624, 0.04610), (0.2436, 0.04786), (0.3248, 0.05052), (0.4061, 0.04247), (0.4873, 0.02517)]
    nstx_pts = [(0.1, 0.04694), (0.2, 0.09569), (0.3, 0.13321), (0.4, 0.16071), (0.5, 0.17846), (0.6, 0.18840), (0.7, 0.18984), (0.8, 0.18752), (0.9, 0.17791), (1.0, 0.16202), (1.1, 0.14432), (1.2, 0.11571), (1.3, 0.08966), (1.4, 0.05138), (1.5, 0.01121)]
    jet_ped = [(0.04, 0.49), (0.05, 0.92), (0.06, 1.06), (0.08, 1.08), (0.10, 0.61)]

    cross_cases = [
        ("Doerk/Xie Fig5 (GENE, s=1.0)",      xie_c_nu[4],     3.00, 1.00, 0.006,  4.00,     0.150, 1836.0, 10.308, True,  True),
        ("Doerk/Xie Fig6 (GENE, s=1.0)",      xie_c_wt[3],     3.00, 1.00, 0.006,  4.00,     0.150, 1836.0,  6.484, True,  True),
        ("MAST r/a=0.5 s=0.34 nu=0.82",       mast_r05_nu082,  1.07, 0.34, 0.057,  2.1*1.57, 0.5/1.57, 3672.0, 0.00112, True, True),
        ("MAST r/a=0.5 s=0.34 nu=0.42",       mast_r05_nu042,  1.07, 0.34, 0.057,  2.1*1.57, 0.5/1.57, 3672.0, 0.0181,  True, True),
        ("MAST r/a=0.5 s=0.70 nu=0.42",       mast_s070_nu042, 1.07, 0.70, 0.057,  2.1*1.57, 0.5/1.57, 3672.0, 0.400,   True, True),
        ("MAST r/a=0.6 s=1.10 nu=1.20",       mast_r06_nu120,  1.20, 1.10, 0.049,  2.2*1.57, 0.6/1.57, 3672.0, 0.200,   False, True),
        ("NSTX r/a=0.6 s=1.70 (Bunit=0.025)", nstx_pts,        1.71, 1.70, 0.025,  2.73*1.53,0.6/1.53, 3672.0, 34.0,    True, True),
        ("JET #82585 ped ref (R/LTe=52.9)",   jet_ped,         3.918,1.119,0.0011, 52.879,   0.315, 3672.0, 85.0,       False, True),
        ("JET #82585 ped nopZAP (pure EM)",   jet_ped,         3.918,1.119,0.0011, 52.879,   0.315, 3672.0, 223.0,      False, False),
    ]
    print("\n[3C] Cross-device scaling test (4 tokamaks, 5 decades in Q_NL/Q_gB; full spread reported):")
    core6_r1, phys8_r1, phys8_r2, no_m06_r2, all9_r2 = [], [], [], [], []
    ratios_1 = {}
    for label, pts, q, s, be, RLTe, eps, mime, qnl, is_core6, is_phys in cross_cases:
        p1 = pi_mtm(pts, q, s, be, RLTe, eps, mime)
        p2 = p1 / RLTe
        r1, r2 = qnl / p1, qnl / p2
        ratios_1[label] = r1
        if is_core6:
            core6_r1.append(r1)
        if is_phys:
            phys8_r1.append(r1)
            phys8_r2.append(r2)
            if "r/a=0.6 s=1.10" not in label:
                no_m06_r2.append(r2)
        all9_r2.append(r2)
        print(f"     {label:35s} | Q_NL={qnl:8.5f} | Pi_1={p1:9.3e} | Q/Pi_1={r1:7.1f} | Q/Pi_2={r2:8.1f}")

    spread_core6 = max(core6_r1) / min(core6_r1)
    gmean_core6 = float(np.exp(np.mean(np.log(core6_r1))))
    spread_phys8_r1 = max(phys8_r1) / min(phys8_r1)
    spread_no_m06_r2 = max(no_m06_r2) / min(no_m06_r2)
    spread_phys8_r2 = max(phys8_r2) / min(phys8_r2)
    spread_all9_r2 = max(all9_r2) / min(all9_r2)
    nstx_b0_r1 = 34.0 / pi_mtm(nstx_pts, 1.71, 1.70, 0.06, 2.73 * 1.53, 0.6 / 1.53, 3672.0)

    print(f"     Full spread Q/Pi_1 (6 core/ST cases, excl. MAST r/a=0.6 & JET ped): "
          f"{min(core6_r1):.1f} to {max(core6_r1):.1f} ({spread_core6:.2f}x; geom. mean {gmean_core6:.1f})")
    print(f"     Full spread Q/Pi_1 (all 8 physical cases, incl. MAST r/a=0.6 & JET ref): "
          f"{min(phys8_r1):.1f} to {max(phys8_r1):.1f} ({spread_phys8_r1:.2f}x)")
    print(f"     Full spread Q/Pi_2 (7 physical cases excl. MAST r/a=0.6): "
          f"{min(no_m06_r2):.1f} to {max(no_m06_r2):.1f} ({spread_no_m06_r2:.2f}x) | "
          f"all 8 phys: {min(phys8_r2):.1f} to {max(phys8_r2):.1f} ({spread_phys8_r2:.2f}x) | "
          f"all 9 incl. nopZAP: {spread_all9_r2:.2f}x")
    print(f"     Sensitivity note: NSTX with beta_e(B0)=0.06 instead of beta_e,unit=0.025 gives Q/Pi_1 = {nstx_b0_r1:.1f}")
    assert abs(min(core6_r1) - 1227.0) < 0.2
    assert abs(max(core6_r1) - 3354.5) < 0.2
    assert abs(spread_core6 - 2.73) < 0.02
    assert abs(spread_phys8_r1 - 20.15) < 0.05

    # 3D. Patel et al. (2024) NSTX one-constant empirical ExB suppression curve:
    # Q_e(gE) = 34.0 / (1 + gE / gE_c), calibrated on the gE = 0.09 nonlinear flux (3.5 Q_gB).
    # Explicitly note: NO linear growth rates and NO theta_0 integral enter this curve.
    gEc = 0.09 / (34.0 / 3.5 - 1.0)
    q_nstx_pred = 34.0 / (1.0 + 0.18 / gEc)
    z_nstx = (q_nstx_pred - 2.1) / 0.4
    # 3E. Ajay et al. (2023) Doerk zonal-dTe corrugation suppression
    ajay_ratio = 28.1 / 7.9
    print(f"\n[3D] Patel (2024) NSTX one-constant empirical curve Q(gE)=34/(1+gE/gE_c)")
    print(f"     (calibrated on gE=0.09 NL flux=3.5 Q_gB; no linear growth rates or theta_0 average):")
    print(f"     gE_c={gEc:.5f} c_s/a -> Q(gE=0.18)={q_nstx_pred:.2f} Q_gB vs CGYRO 2.10+/-0.40 ({z_nstx:+.2f} sigma)")
    print(f"[3E] Ajay (2023) Doerk zonal-dTe corrugation suppression: 28.1/7.9 = {ajay_ratio:.2f}x")
    assert abs(q_nstx_pred - 1.84) < 0.01
    assert abs(z_nstx) < 1.0


def main():
    t0 = time.perf_counter()
    verify_pillar_1()
    verify_pillar_2()
    verify_pillar_3()
    dt = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION ASSERTIONS PASSED in {dt:.3f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
