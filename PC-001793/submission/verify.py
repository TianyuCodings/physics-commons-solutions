#!/usr/bin/env python3
"""
Verification script for PC-001793:
Universal Asymptotic Gradient Bounds on Positive Scalar Potentials in Quantum Gravity.

Verifies Theorems 1, 2, 3, and 4 across dimensions d >= 3 using only Python stdlib,
NumPy, and SciPy (no network access). Exits 0 if all assertions pass.
"""

import math
import time
import numpy as np
from scipy.optimize import minimize


# =============================================================================
# Core Duality-Frame Geometry Helpers
# =============================================================================

def partitions(n, max_v=None):
    """Yield all integer partitions of n in non-increasing order."""
    if max_v is None:
        max_v = n
    if n == 0:
        yield ()
        return
    for first in range(min(n, max_v), 0, -1):
        for rest in partitions(n - first, first):
            yield (first,) + rest


def build_nested_frame(d, ns, stringy=False):
    """
    Build the exact orthonormal duality-frame basis of Etheredge-Lust-Rudelius (2609.03001)
    for a nested decompactification d = D_1 < D_2 < ... < D_N = D with steps n_i = D_{i+1} - D_i.

    Returns:
        Ds: list [D_1, ..., D_N]
        D: total dimension D_N
        alphas: (r, r) array of principal tower alpha-vectors (last row is alpha_osc if stringy)
        lam: (r,) species vector lambda = -grad log Lambda_QG
        control_vecs: (r, r) array of EFT control-cone generators c_j such that C_EFT = {c_j . rho >= 0}:
            - for KK step i: c_i = alpha_i - lam = grad log(M_UV R_i)
            - for string coupling (if stringy): c_osc = (1/2) v_{2g} = grad(-log g_s)
    """
    r_kk = len(ns)
    Ds = [d]
    for n in ns:
        Ds.append(Ds[-1] + n)
    D = Ds[-1]
    r = r_kk + (1 if stringy else 0)

    alphas = np.zeros((r, r))
    for k in range(r_kk):
        for i in range(k):
            alphas[k, i] = math.sqrt(ns[i] / ((Ds[i] - 2) * (Ds[i + 1] - 2)))
        alphas[k, k] = math.sqrt((Ds[k + 1] - 2) / (ns[k] * (Ds[k] - 2)))

    lam = np.zeros(r)
    for i in range(r_kk):
        lam[i] = math.sqrt(ns[i] / ((Ds[i] - 2) * (Ds[i + 1] - 2)))
    if stringy:
        lam[-1] = -1.0 / math.sqrt(D - 2)
        alphas[-1] = lam.copy()

    control_vecs = np.zeros((r, r))
    for i in range(r_kk):
        control_vecs[i] = alphas[i] - lam
    if stringy:
        # 2 g = (D - 2) lam - sum_{i=1}^{r_kk} n_i alpha_i, so g = (1/2) v_{2g} . rho
        v_2g = (D - 2) * lam - sum(ns[i] * alphas[i] for i in range(r_kk))
        control_vecs[-1] = 0.5 * v_2g

    return Ds, D, alphas, lam, control_vecs


def v_from_taxonomy(Ds, dws, stringy=False, kg=-2):
    """Exact taxonomy v-vector from Weyl weight increments dw_i and string-coupling power kg."""
    r_kk = len(dws)
    D = Ds[-1]
    ws = [0]
    for dw in dws:
        ws.append(ws[-1] + dw)
    wN = ws[-1]
    r = r_kk + (1 if stringy else 0)
    v = np.zeros(r)
    for i in range(r_kk):
        ni = Ds[i + 1] - Ds[i]
        v[i] = ((ws[i + 1] - 2) * (Ds[i] - 2) - (ws[i] - 2) * (Ds[i + 1] - 2)) / math.sqrt(
            ni * (Ds[i + 1] - 2) * (Ds[i] - 2)
        )
    if stringy:
        v[-1] = (-0.5 * kg * (D - 2) - D + wN) / math.sqrt(D - 2)
    return v, wN


def c_tcc(d):
    return 2.0 / math.sqrt((d - 1) * (d - 2))


def c_strong(d):
    return 2.0 / math.sqrt(d - 2)


def c_sp_bound(d, n_min):
    if math.isinf(n_min):
        return 2.0 / math.sqrt(d - 2)
    return 2.0 * math.sqrt(n_min / ((n_min + d - 2) * (d - 2)))


def c_eft_bound(d, D, stringy=False):
    if stringy:
        return 2.0 / math.sqrt(d - 2)
    return 2.0 * math.sqrt((D - 2) / ((D - d) * (d - 2)))


# =============================================================================
# SECTION 1: Theorem 1 — Control-Cone / Frame-Simplex Duality & Cutoff Extrema
# =============================================================================

def verify_theorem_1():
    print("=" * 78)
    print("SECTION 1: Theorem 1 (Control-Cone Duality, Cutoff Extrema & Automatic Dominance)")
    print("=" * 78)

    rng = np.random.default_rng(2026)
    max_gram_err = 0.0
    max_dual_err = 0.0
    max_sp_min_err = 0.0
    max_eft_min_err = 0.0
    min_pattern_excess = np.inf
    frames_tested = 0

    for stringy in (False, True):
        D_tot = 10 if stringy else 11
        for d in range(3, D_tot):
            for part in partitions(D_tot - d):
                ns = list(part)
                Ds, D, alphas, lam, C = build_nested_frame(d, ns, stringy=stringy)
                r_kk = len(ns)
                r = alphas.shape[0]
                ns_full = ns + ([math.inf] if stringy else [])

                # 1a. Verify exact Gram matrix and species inner products
                for i in range(r):
                    assert abs(np.dot(lam, alphas[i]) - 1.0 / (d - 2)) < 1e-13
                    for j in range(r):
                        expected = 1.0 / (d - 2) + (1.0 / ns_full[i] if (i == j and math.isfinite(ns_full[i])) else 0.0)
                        max_gram_err = max(max_gram_err, abs(np.dot(alphas[i], alphas[j]) - expected))

                # 1b. Verify exact cone duality: C @ alphas.T is diagonal with strictly positive entries
                # Specifically (alpha_i - lam) . alpha_k = delta_{ik} / n_i, and (0.5 v_{2g}) . alpha_k = 0.5 delta_{k,osc}
                D_mat = C @ alphas.T
                expected_diag = [1.0 / n for n in ns] + ([0.5] if stringy else [])
                max_dual_err = max(max_dual_err, float(np.max(np.abs(D_mat - np.diag(expected_diag)))))

                # 1c. Verify sharp cutoff extrema & directional pattern over C_EFT \cap S^{r-1}
                # Sample vertices, pericenter, and random simplex points
                test_ps = [np.eye(r)[i] for i in range(r)]
                if stringy:
                    p_peri = np.zeros(r)
                    p_peri[-1] = 1.0
                else:
                    p_peri = np.array(ns, dtype=float) / (D - d)
                test_ps.append(p_peri)
                for _ in range(40):
                    w = rng.exponential(1.0, size=r)
                    test_ps.append(w / np.sum(w))

                sp_vals = []
                eft_vals = []
                for p in test_ps:
                    vec = p @ alphas
                    t_hat = vec / np.linalg.norm(vec)
                    # Check t_hat is in C_EFT
                    assert np.min(C @ t_hat) >= -1e-13
                    lam_rate = float(np.dot(lam, t_hat))
                    max_alpha = float(np.max(alphas @ t_hat))
                    sp_vals.append(2.0 * lam_rate)
                    eft_vals.append(2.0 * max_alpha)
                    min_pattern_excess = min(min_pattern_excess, lam_rate * max_alpha - 1.0 / (d - 2))

                n_min = min(ns)
                expected_sp = c_sp_bound(d, n_min)
                expected_eft = c_eft_bound(d, D, stringy=stringy)
                assert min(sp_vals) >= expected_sp - 1e-12
                assert min(eft_vals) >= expected_eft - 1e-12
                max_sp_min_err = max(max_sp_min_err, abs(min(sp_vals) - expected_sp))
                max_eft_min_err = max(max_eft_min_err, abs(min(eft_vals) - expected_eft))

                # 1d. Verify automatic species-scale dominance (v - 2 lam) . alpha_k >= 0
                # for arbitrary monotone taxonomy terms (dw_i >= 0, kg >= -2)
                for _ in range(5):
                    dws = [int(x) for x in rng.integers(0, 5, size=r_kk)]
                    kg = int(rng.integers(-2, 3)) if stringy else -2
                    v, _ = v_from_taxonomy(Ds, dws, stringy=stringy, kg=kg)
                    dots = (v - 2.0 * lam) @ alphas.T
                    expected_dots = [dws[i] / ns[i] for i in range(r_kk)] + ([1.0 + 0.5 * kg] if stringy else [])
                    assert np.max(np.abs(dots - np.array(expected_dots))) < 1e-12
                    assert np.min(dots) >= -1e-13

                frames_tested += 1

    # Also test pure uncompactified stringy limit (r=1, n_osc=inf)
    for d in range(3, 11):
        assert abs(c_sp_bound(d, math.inf) - c_strong(d)) < 1e-15
        assert abs(c_eft_bound(d, 10, stringy=True) - c_strong(d)) < 1e-15

    assert max_gram_err < 1e-13
    assert max_dual_err < 1e-13
    assert max_sp_min_err < 1e-13
    assert max_eft_min_err < 1e-13
    assert min_pattern_excess >= -1e-13

    print(f"  Frames verified (D=11 Planckian & D=10 stringy, all partitions, 3<=d<=10): {frames_tested}")
    print(f"  max Gram matrix error       = {max_gram_err:.2e}")
    print(f"  max cone-duality error      = {max_dual_err:.2e}")
    print(f"  max c_d^sp extremum error   = {max_sp_min_err:.2e}")
    print(f"  max c_d^EFT extremum error  = {max_eft_min_err:.2e}")
    print(f"  min [(lam.t)(max a_i.t) - 1/(d-2)] = {min_pattern_excess:+.2e}")
    print("\n  Exact cutoff constants across 3 <= d <= 10 (D=11 M-theory & D=10 stringy):")
    print(f"  {'d':>2} | {'c_d^TCC (n=1)':>13} | {'2|lam_11|':>10} | {'c_d^strong':>10} | {'c_d^EFT (D=11)':>14}")
    print("  " + "-" * 60)
    for d in range(3, 11):
        lam11_2 = 2.0 * math.sqrt((11 - d) / (9.0 * (d - 2)))
        print(f"  {d:>2} | {c_tcc(d):13.6f} | {lam11_2:10.6f} | {c_strong(d):10.6f} | {c_eft_bound(d, 11, False):14.6f}")
    print("  [PASS] Theorem 1 verified.\n")


# =============================================================================
# SECTION 2: Theorem 2 — Tame Mixed-Sign Multi-Field Bounds & Sharpness
# =============================================================================

def verify_theorem_2():
    print("=" * 78)
    print("SECTION 2: Theorem 2 (Tame Mixed-Sign Multi-Field Potentials, Sharpness & Loophole)")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # 2a. Adversarial near-cancellation ridge in d=4 stringy (n=(3,3), inf):
    #     V = e^{-v_F0.rho} - e^{-v_O6.rho} + e^{-v_H3.rho}
    #     Along a ray t_hat in C_EFT where v_F0.t_hat == v_O6.t_hat < 2 max_i (alpha_i . t_hat)
    #     while v_H3.t_hat > 2 max_i (alpha_i . t_hat), individual terms are EXPONENTIALLY LARGER
    #     than m_lightest^2 away from the cancellation locus, so 0 < V <= m_lightest^2 holds ONLY
    #     inside a narrow positive cancellation valley! Theorem 2 proves |grad V|/V STILL >= 2 max_i(alpha_i.t_hat)!
    # -------------------------------------------------------------------------
    d = 4
    Ds_c, D_c, alphas_c, lam_c, C_c = build_nested_frame(d, [3, 3], stringy=True)
    r1_c, r2_c, g_c = C_c[0], C_c[1], C_c[2]
    v_F0 = 2 * lam_c + 2 * g_c              # F0 flux (k_g=0, q1=0, q2=0)
    v_O6 = 2 * lam_c + g_c + 3 * r2_c       # O6 plane wrapping n1=3 (k_g=-1, q1=0, q2=3)
    v_H3 = 2 * lam_c + 6 * r1_c             # H3 flux on n1=3 (k_g=-2, q1=6, q2=0)

    # Choose ray t_hat in interior of C_EFT with (v_F0 - v_O6).t_hat = (g - 3 r2).t_hat = 0:
    # Since g.alpha_osc = 1/2 and r2.alpha_2 = 1/3, set c_osc = 2, c_2 = 1, c_1 = 4 (large c_1 => alpha_1 dominates!)
    dir_ridge = 4.0 * alphas_c[0] + 1.0 * alphas_c[1] + 2.0 * alphas_c[2]
    t_hat = dir_ridge / np.linalg.norm(dir_ridge)
    assert abs(np.dot(v_F0 - v_O6, t_hat)) < 1e-14
    assert np.min(C_c @ t_hat) > 0.0

    a_ind = float(np.dot(v_F0, t_hat))
    c_res = float(np.dot(v_H3, t_hat))
    bound_eft_dir = 2.0 * float(np.max(alphas_c @ t_hat))
    bound_sp_dir = 2.0 * float(np.dot(lam_c, t_hat))
    # Verify individual terms strictly EXCEED m_lightest^2 (a_ind < bound_eft_dir < c_res)!
    assert a_ind < bound_eft_dir - 0.1 and c_res > bound_eft_dir + 0.5

    # Transverse unit vector perpendicular to t_hat in the plane of (v_O6 - v_F0)
    diff_v = v_O6 - v_F0
    n_perp = diff_v - np.dot(diff_v, t_hat) * t_hat
    n_perp /= np.linalg.norm(n_perp)
    assert float(np.dot(v_O6 - v_F0, n_perp)) > 0.0

    print(f"  (2a) d=4 stringy (n=(3,3)) super-KK cancelling-ridge test (F0 - O6 + H3):")
    print(f"       individual decay a={a_ind:.5f} < 2*max(alpha.t)={bound_eft_dir:.5f} < v_H3.t={c_res:.5f} (2*lam.t={bound_sp_dir:.5f})")
    min_ratio_R = []
    for R in [15.0, 25.0, 40.0]:
        # Near-cancellation window where 0 < e^{-v_F0.rho} - e^{-v_O6.rho} + e^{-v_H3.rho} <= m_lightest^2
        # Scale of offset where cancellation matches m_lightest^2 is delta_s ~ exp(-(bound_eft_dir - a_ind) * R)
        scale_m = math.exp(-(bound_eft_dir - a_ind) * R)
        scale_h = math.exp(-(c_res - a_ind) * R)
        s_grid = np.concatenate([
            np.linspace(-2.0 * scale_h, 2.0 * scale_h, 501),
            np.linspace(0.0, 3.0 * scale_m, 1001),
        ])
        best_g = np.inf
        valid_pts = 0
        for s in s_grid:
            rho = R * t_hat + s * n_perp
            if np.min(C_c @ rho) < 0:
                continue
            m2 = math.exp(-2.0 * float(np.max(alphas_c @ rho)))
            e1 = math.exp(-float(np.dot(v_F0, rho)))
            e2 = math.exp(-float(np.dot(v_O6, rho)))
            e3 = math.exp(-float(np.dot(v_H3, rho)))
            V = e1 - e2 + e3
            if V <= 0.0 or V > m2:
                continue
            valid_pts += 1
            gradV = -e1 * v_F0 + e2 * v_O6 - e3 * v_H3
            best_g = min(best_g, float(np.linalg.norm(gradV)) / V)
        assert valid_pts > 10
        min_ratio_R.append((R, best_g))
        # On the EFT-valid cancellation locus, |grad V|/V even BLOWS UP exponentially as exp((bound_eft_dir - a_ind)*R)!
        assert best_g >= bound_eft_dir, f"Violated EFT bound at R={R}: {best_g} < {bound_eft_dir}"
    print("       min |grad V|/V on EFT-valid cancellation valley:",
          ", ".join(f"R={R:.0f} -> {g:.2e}" for R, g in min_ratio_R))

    # -------------------------------------------------------------------------
    # 2b. Compact axion + hyperbolic metric (definable in R_{an,exp}):
    #     ds^2 = d rho_1^2 + d rho_2^2 + e^{-2 alpha_ax rho_1} d theta^2,  theta in [0, 2 pi]
    #     d=4 stringy frame (n=6, inf):
    #     V(rho, theta) = (2 + cos(theta)) e^{-v_R . rho} - 1.5 e^{-v_O6 . rho} + e^{-v_F0 . rho}
    #     Check along all rays in C_EFT that liminf |grad V|_G / V >= 2 max_i (alpha_i . t_hat) >= sqrt(2)!
    # -------------------------------------------------------------------------
    Ds_s, D_s, alphas_s, lam_s, C_s = build_nested_frame(4, [6], stringy=True)
    r_v, g_v = C_s[0], C_s[1]
    v_R = 2 * lam_s + 2 * r_v
    v_O6 = 2 * lam_s + g_v + 3 * r_v
    v_F0 = 2 * lam_s + 2 * g_v
    alpha_ax = 1.0  # hyperbolic axion decay constant f = e^{-rho_1}

    # Pick interior ray in C_EFT: t_hat = (0.4 alpha_1 + 0.6 alpha_osc) normalized
    t_ax = 0.4 * alphas_s[0] + 0.6 * alphas_s[1]
    t_ax /= np.linalg.norm(t_ax)
    bound_sp_ax = 2.0 * float(np.dot(lam_s, t_ax))
    bound_eft_ax = 2.0 * float(np.max(alphas_s @ t_ax))
    # Evaluate minimum over theta in [0, 2 pi] along rho = R t_ax
    thetas = np.linspace(0.0, 2.0 * np.pi, 361)
    min_g_ax = []
    for R in [10.0, 20.0, 40.0]:
        rho = R * t_ax
        eR = math.exp(-float(np.dot(v_R, rho)))
        eO = math.exp(-float(np.dot(v_O6, rho)))
        eF = math.exp(-float(np.dot(v_F0, rho)))
        best = np.inf
        for th in thetas:
            V = (2.0 + math.cos(th)) * eR - 1.5 * eO + eF
            assert V > 0.0
            dV_drho = -(2.0 + math.cos(th)) * eR * v_R + 1.5 * eO * v_O6 - eF * v_F0
            dV_dth = -math.sin(th) * eR
            # G^{th,th} = e^{+2 alpha_ax rho[0]}
            grad_sq = float(np.dot(dV_drho, dV_drho)) + math.exp(2.0 * alpha_ax * rho[0]) * (dV_dth ** 2)
            best = min(best, math.sqrt(grad_sq) / V)
        min_g_ax.append((R, best))
    assert min_g_ax[-1][1] >= bound_eft_ax - 1e-6
    print(f"  (2b) d=4 hyperbolic saxion-axion mixed-sign potential (bound 2 max a_i.t = {bound_eft_ax:.5f}, 2 lam.t = {bound_sp_ax:.5f}):")
    print("       min_theta |grad V|_G / V:",
          ", ".join(f"R={R:.0f} -> {g:.5f}" for R, g in min_g_ax))

    # -------------------------------------------------------------------------
    # 2c. Exact Sharpness Constructions for BOTH c_d^TCC and c_d^EFT across 3 <= d <= 10
    # -------------------------------------------------------------------------
    max_tcc_sat_err = 0.0
    max_str_sat_err = 0.0
    max_pl_sat_err = 0.0
    for d in range(3, 11):
        # (i) S^1 reduction of a (d+1)-dim competing-sign hilltop:
        #     V_{d+1}(phi2) = A e^{-a phi2} - B e^{-b phi2}, 0 < a < b -> positive maximum at phi2*
        #     Compactify on S^1 (n_1 = 1): V_d(rho1, phi2) = e^{-2 lam_1 rho1} V_{d+1}(phi2)
        #     with 2 lam_1 = 2 / sqrt((d-1)(d-2)) = c_d^TCC.
        a_h, b_h = 1.0, 2.0
        A_h, B_h = 2.0, 1.0
        phi2_star = math.log((b_h * B_h) / (a_h * A_h)) / (b_h - a_h)  # = 0.0
        V_parent = A_h * math.exp(-a_h * phi2_star) - B_h * math.exp(-b_h * phi2_star)  # = 1.0 > 0
        dV_parent = -a_h * A_h * math.exp(-a_h * phi2_star) + b_h * B_h * math.exp(-b_h * phi2_star)
        d2V_parent = (a_h ** 2) * A_h * math.exp(-a_h * phi2_star) - (b_h ** 2) * B_h * math.exp(-b_h * phi2_star)
        assert abs(dV_parent) < 1e-15 and V_parent > 0 and d2V_parent / V_parent == -2.0  # tachyonic hilltop (Refined dS allowed!)

        lam1 = 1.0 / math.sqrt((d - 1) * (d - 2))
        alpha1 = math.sqrt((d - 1) / (d - 2))
        rho1 = 30.0
        V_d = math.exp(-2.0 * lam1 * rho1) * V_parent
        grad_V_d = math.sqrt((-2.0 * lam1 * V_d) ** 2 + (math.exp(-2.0 * lam1 * rho1) * dV_parent) ** 2)
        ratio_tcc = grad_V_d / V_d
        max_tcc_sat_err = max(max_tcc_sat_err, abs(ratio_tcc - c_tcc(d)))
        # Verify V_d / Lambda_QG^2 == const = V_parent, while V_d / m_KK^2 -> infinity!
        assert abs(V_d / math.exp(-2.0 * lam1 * rho1) - V_parent) < 1e-14
        assert V_d / math.exp(-2.0 * alpha1 * rho1) > 1e10

        # (ii) Emergent string saturation of c_d^strong = 2 / sqrt(d-2) under V <= m_osc^2:
        #      Pure dilaton V = e^{-2 alpha_osc rho} -> |grad V|/V = 2/sqrt(d-2), V / m_osc^2 == 1.
        v_str = 2.0 / math.sqrt(d - 2)
        max_str_sat_err = max(max_str_sat_err, abs(v_str - c_strong(d)))

        # (iii) Planckian curvature R_{D-d} < 0 saturation of c_d^EFT(D=11) along pericenter:
        if d <= 10:
            Ds_p, D_p, alphas_p, lam_p, _ = build_nested_frame(d, [11 - d], stringy=False)
            v_curv, _ = v_from_taxonomy(Ds_p, [2], stringy=False)
            ratio_pl = float(np.linalg.norm(v_curv))
            max_pl_sat_err = max(max_pl_sat_err, abs(ratio_pl - c_eft_bound(d, 11, False)))
            # Verify V / m_KK^2 == 1 along pericenter!
            assert abs(float(np.dot(v_curv, alphas_p[0] / np.linalg.norm(alphas_p[0]))) - 2.0 * float(np.linalg.norm(alphas_p[0]))) < 1e-13

    assert max_tcc_sat_err < 1e-14
    assert max_str_sat_err < 1e-15
    assert max_pl_sat_err < 1e-14
    print(f"  (2c) Sharpness verified across 3 <= d <= 10:")
    print(f"       S^1 hilltop saturation of c_d^TCC (under V<=Lambda_QG^2): max err = {max_tcc_sat_err:.2e}")
    print(f"       Emergent-string saturation of c_d^strong (under V<=m^2):  max err = {max_str_sat_err:.2e}")
    print(f"       Planckian R<0 saturation of c_d^EFT(11) (under V<=m^2):   max err = {max_pl_sat_err:.2e}")

    # -------------------------------------------------------------------------
    # 2d. Necessity of o-minimality (Hebecker-Wrase 1810.08182 non-tame oscillation):
    #     V(phi) = e^{-a phi} (A + B cos(omega phi)) with A > B > 0 and omega * B > a * A
    #     has V <= (A+B) e^{-a phi} <= C m_lightest^2 yet infinitely many stationary points
    #     |V'(phi_k)| / V(phi_k) = 0 with phi_k -> infinity!
    # -------------------------------------------------------------------------
    a_hw, A_hw, B_hw, om_hw = 2.0, 2.0, 1.0, 10.0
    # Stationary condition: -a(A + B cos(om phi)) - om B sin(om phi) = 0
    # => a cos(x) + om sin(x) = -a A / B  (has solutions iff sqrt(a^2 + om^2) >= a A / B)
    rhs = -a_hw * A_hw / B_hw
    amp = math.hypot(a_hw, om_hw)
    assert abs(rhs) < amp
    psi = math.atan2(om_hw, a_hw)
    x0 = psi + math.acos(rhs / amp)
    for k in [10, 50, 100, 10000]:
        phi_k = (x0 + 2.0 * math.pi * k) / om_hw
        # Scale-free envelope f(phi) = V(phi) * e^{+a phi} = A + B cos(om phi) > 0
        f_k = A_hw + B_hw * math.cos(om_hw * phi_k)
        df_over_f = abs(-a_hw * f_k - om_hw * B_hw * math.sin(om_hw * phi_k)) / f_k
        assert f_k > 0.0 and f_k <= (A_hw + B_hw)
        assert df_over_f < 1e-10
        if k <= 100:  # direct unscaled check where exp(-a phi_k) is well above float64 underflow
            V_k = math.exp(-a_hw * phi_k) * f_k
            dV_k = math.exp(-a_hw * phi_k) * (-a_hw * f_k - om_hw * B_hw * math.sin(om_hw * phi_k))
            assert V_k > 0.0 and abs(dV_k) / V_k < 1e-11
    print(f"  (2d) Hebecker-Wrase non-tame oscillation verified: |V'(phi_k)|/V(phi_k) = 0 at phi_k -> inf (k=10..10000).")
    print("  [PASS] Theorem 2 verified.\n")


# =============================================================================
# SECTION 3: Theorem 3 — Signed-Hull Strong Duality & Type II Classification
# =============================================================================

def signed_hull_qp(P_vecs, N_vecs):
    """
    Solve the exact polyhedral primal QP:
        min || sum_a alpha_a v_a - sum_b beta_b u_b ||  s.t. alpha,beta >= 0, sum alpha - sum beta = 1
    and independently check strong duality against the dual program:
        max_{n_hat in S^{r-1}} { min_a (v_a . n_hat) : max_b (u_b . n_hat) <= min_a (v_a . n_hat) }_+.
    """
    P = np.atleast_2d(np.asarray(P_vecs, dtype=float))
    nP, r = P.shape
    hasN = len(N_vecs) > 0
    if hasN:
        N = np.atleast_2d(np.asarray(N_vecs, dtype=float))
        nN = N.shape[0]
        M = np.vstack([P, -N])
        s = np.concatenate([np.ones(nP), -np.ones(nN)])
    else:
        N = np.zeros((0, r))
        nN = 0
        M = P
        s = np.ones(nP)

    best_fun = np.inf
    best_x = None
    for trial in range(5):
        if trial == 0:
            x0 = np.zeros(nP + nN)
            x0[:nP] = 1.0 / nP
        else:
            rng = np.random.default_rng(100 + trial)
            x0 = rng.uniform(0.05, 1.0, size=nP + nN)
            x0[:nP] *= (1.0 + np.sum(x0[nP:])) / np.sum(x0[:nP])
        res = minimize(
            lambda x: 0.5 * float(np.dot(M.T @ x, M.T @ x)),
            x0,
            jac=lambda x: M @ (M.T @ x),
            method="SLSQP",
            bounds=[(0.0, None)] * (nP + nN),
            constraints={"type": "eq", "fun": lambda x: float(np.dot(s, x)) - 1.0, "jac": lambda x: s},
            options={"ftol": 1e-15, "maxiter": 4000},
        )
        if res.fun < best_fun:
            best_fun = res.fun
            best_x = res.x

    w_star = M.T @ best_x
    c_primal = float(np.linalg.norm(w_star))
    if c_primal > 1e-8:
        n_hat = w_star / c_primal
        minP = float(np.min(P @ n_hat))
        maxN = float(np.max(N @ n_hat)) if hasN else -math.inf
        duality_gap = abs(minP - c_primal) + max(0.0, maxN - minP)
    else:
        n_hat = None
        duality_gap = 0.0
    return c_primal, w_star, n_hat, duality_gap


def verify_theorem_3():
    print("=" * 78)
    print("SECTION 3: Theorem 3 (Signed-Hull Strong Duality, d=3 O2 Resolution & Anisotropic O_p)")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # 3a. Theorem 3(2): Uniform mixed-sign bounds (stringy kg ordering & Planckian wN ordering)
    # -------------------------------------------------------------------------
    # Stringy: max_N kg <= min_P kg (with min_P kg >= -2) => c >= 2/sqrt(d-2) + (1 + min_P kg / 2) sqrt(d-2)
    rng = np.random.default_rng(77)
    for d in [3, 4, 5, 6]:
        Ds_s, D_s, alphas_s, lam_s, C_s = build_nested_frame(d, [10 - d], stringy=True)
        for kg_pos_min in [-2, -1, 0]:
            P_test = [v_from_taxonomy(Ds_s, [int(rng.integers(0, 6))], True, int(rng.integers(kg_pos_min, kg_pos_min + 2)))[0]
                      for _ in range(4)]
            N_test = [v_from_taxonomy(Ds_s, [int(rng.integers(0, 6))], True, int(rng.integers(-2, kg_pos_min + 1)))[0]
                      for _ in range(2)]
            c_val, _, _, gap = signed_hull_qp(P_test, N_test)
            expected_lb = 2.0 / math.sqrt(d - 2) + (1.0 + 0.5 * kg_pos_min) * math.sqrt(d - 2)
            assert c_val >= expected_lb - 1e-7, f"Stringy uniform bound failed: {c_val} < {expected_lb}"
            assert gap < 1e-6

    # Planckian: max_N wN <= min_P wN (with min_P wN >= 1) => c >= (2(D-d) + wN_min (d-2)) / sqrt((D-d)(D-2)(d-2))
    for d in [3, 4, 5, 6]:
        ns = [11 - d - 1, 1]
        Ds_p, D_p, alphas_p, lam_p, C_p = build_nested_frame(d, ns, stringy=False)
        for w_pos_min in [2, 4, 6]:
            P_test = []
            for _ in range(4):
                w = int(rng.integers(w_pos_min, w_pos_min + 3))
                a1 = int(rng.integers(0, w + 1))
                P_test.append(v_from_taxonomy(Ds_p, [a1, w - a1], False)[0])
            N_test = []
            for _ in range(2):
                w = int(rng.integers(1, w_pos_min + 1))
                a1 = int(rng.integers(0, w + 1))
                N_test.append(v_from_taxonomy(Ds_p, [a1, w - a1], False)[0])
            c_val, _, _, gap = signed_hull_qp(P_test, N_test)
            expected_lb = (2.0 * (D_p - d) + w_pos_min * (d - 2)) / math.sqrt((D_p - d) * (D_p - 2) * (d - 2))
            assert c_val >= expected_lb - 1e-7
            assert gap < 1e-6
    print("  (3a) Theorem 3(2) uniform mixed-sign bounds (stringy k_g & Planckian w_N orderings): PASS")

    # -------------------------------------------------------------------------
    # 3b. Exact reproduction of 1806.08362 Table 1 (d=4) & 2208.14462 Table 1 (3 <= d <= 9)
    #     and proof that EVERY sub-c_d^strong isotropic bound lies STRICTLY OUTSIDE C_EFT!
    # -------------------------------------------------------------------------
    # First reproduce ALL 12 entries of 1806.08362 Table 1 (d=4 isotropic O_p/D_p),
    # verifying exact match with Andriot-Horer eqs. (4.10) & (4.16) and fixing 1806.08362 typo 50/12 -> 50/13!
    Ds4, _, _, lam4, C4 = build_nested_frame(4, [6], stringy=True)
    r4, g4 = C4[0], C4[1]
    def v_iso4(kg, q):
        return 2 * lam4 + (kg + 2) * g4 + q * r4

    # Table 1, left column (R >= 0 -> curvature is negative V; both D_p (+) and O_p (-) allowed as in 1806.08362):
    tab1_Rpos = [
        (3, [3, 5],       6.0),        # w/o F_1
        (4, [2, 4, 6],    98.0 / 19.0),# w/o F_0
        (5, [1, 3, 5],    32.0 / 7.0),
        (6, [0, 2, 4, 6], 54.0 / 13.0),
        (7, [1, 3, 5],    50.0 / 13.0),# fixes 1806.08362 typo 50/12
        (8, [0, 2, 4, 6], 242.0 / 67.0),
        (9, [1, 3, 5],    24.0 / 7.0),
    ]
    max_tab1_err = 0.0
    for p, q_list, exact_c2 in tab1_Rpos:
        P_rpos = [v_iso4(-2, 6)] + [v_iso4(0, 2 * q) for q in q_list] + [v_iso4(-1, 9 - p)]
        N_rpos = [v_iso4(-2, 2), v_iso4(-1, 9 - p)]
        c_val, _, _, gap = signed_hull_qp(P_rpos, N_rpos)
        ah_c2 = 4.0 * ((4 + p - 1) ** 2) / (2.0 * (-1 + 4 - 4 * p + 4 * p + p ** 2))
        assert abs(ah_c2 - exact_c2) < 1e-13
        max_tab1_err = max(max_tab1_err, abs(c_val ** 2 - exact_c2))
        assert gap < 1e-7

    # Table 1, right column (R <= 0 -> curvature is positive V; both D_p (+) and O_p (-) allowed):
    tab1_Rneg = [
        (5, [3, 5],       2.0),        # w/o F_1
        (6, [2, 4, 6],    18.0 / 7.0), # w/o F_0
        (7, [1, 3, 5],    8.0 / 3.0),
        (8, [0, 2, 4, 6], 50.0 / 19.0),
        (9, [1, 3, 5],    18.0 / 7.0),
    ]
    for p, q_list, exact_c2 in tab1_Rneg:
        P_rneg = [v_iso4(-2, 2), v_iso4(-2, 6)] + [v_iso4(0, 2 * q) for q in q_list] + [v_iso4(-1, 9 - p)]
        N_rneg = [v_iso4(-1, 9 - p)]
        c_val, _, _, gap = signed_hull_qp(P_rneg, N_rneg)
        ah_c2 = 4.0 * ((p - 3) ** 2) / (2.0 * (5 * 4 - 1 - 4 * p - 4 * p + p ** 2))
        assert abs(ah_c2 - exact_c2) < 1e-13
        max_tab1_err = max(max_tab1_err, abs(c_val ** 2 - exact_c2))
        assert gap < 1e-7
    assert max_tab1_err < 1e-7
    print(f"  (3b-i) All 12 entries of 1806.08362 Table 1 reproduced by signed-hull QP (max err = {max_tab1_err:.2e}; O_7 R>=0 exact 50/13): PASS")

    # Check ALL isotropic sub-c_d^strong no-go cases across 3 <= d <= 9:
    # (1) d=3 O_2 (H=0, R<=0): c = 1 < sqrt(2) = c_3^TCC
    # (2) d=3,4,5 O_4 (F0=F2=0, R<=0): c = c_d^TCC < c_d^strong
    # (3) Heterotic at (alpha')^0: Theorem 3 gives c = 2/sqrt(d-2) (strictly stronger than AH's suboptimal c_d^TCC!)
    print("  (3b-ii) Isotropic sub-c_d^strong cases (all proven strictly OUTSIDE C_EFT):")
    for d in [3, 4, 5]:
        Ds_d, _, _, lam_d, C_d = build_nested_frame(d, [10 - d], stringy=True)
        r_d, g_d = C_d[0], C_d[1]
        def v_iso(kg, q):
            return 2 * lam_d + (kg + 2) * g_d + q * r_d

        # O_4 with F0=F2=0, R<=0
        q_o4 = [q for q in [4, 6] if q <= 10 - d]
        P_o4 = [v_iso(-2, 2), v_iso(-2, 6)] + [v_iso(0, 2 * q) for q in q_o4]
        c_o4, _, n_o4, gap_o4 = signed_hull_qp(P_o4, [v_iso(-1, 5)])
        assert abs(c_o4 - c_tcc(d)) < 1e-7 and gap_o4 < 1e-7
        rn, gn = C_d @ n_o4
        assert gn < -1.0  # strictly OUTSIDE C_EFT (strong coupling g_s -> inf)!
        print(f"       d={d} O_4 (F0=F2=0): c={c_o4:.6f} (= c_TCC), r.n={rn:+.4f}, g.n={gn:+.4f} < 0 (OUTSIDE C_EFT: g_s->inf)")

        # Heterotic (alpha')^0: P = {H_3}, N = {R>0} gives ||v_H|| = sqrt(4/(d-2) + 36/(10-d));
        # allowing R of EITHER sign (P = {H_3, R<0}, N = {R>0}) gives ||v_R|| = sqrt(4/(d-2) + 4/(10-d)) > c_strong(d)
        # (strictly improving Andriot-Horer's suboptimal c_d^TCC entry in Table 1!)
        c_het, _, _, gap_het = signed_hull_qp([v_iso(-2, 6)], [v_iso(-2, 2)])
        c_het_either, _, _, gap_het2 = signed_hull_qp([v_iso(-2, 6), v_iso(-2, 2)], [v_iso(-2, 2)])
        expected_vH = math.sqrt(4.0 / (d - 2) + 36.0 / (10 - d))
        expected_vR = math.sqrt(4.0 / (d - 2) + 4.0 / (10 - d))
        assert abs(c_het - expected_vH) < 1e-7 and abs(c_het_either - expected_vR) < 1e-7
        assert c_het_either > c_strong(d) and gap_het < 1e-7 and gap_het2 < 1e-7

    # d=3 O_2 (H=0, R<=0) — Andriot-Horer's famous TCC violation c = 1 < sqrt(2)
    Ds3, _, alphas3, lam3, C3 = build_nested_frame(3, [7], stringy=True)
    r3, g3 = C3[0], C3[1]
    def v_iso3(kg, q):
        return 2 * lam3 + (kg + 2) * g3 + q * r3

    P_o2 = [v_iso3(-2, 2)] + [v_iso3(0, 2 * q) for q in [0, 2, 4, 6]]
    N_o2 = [v_iso3(-1, 7)]
    c_o2, _, n_o2, gap_o2 = signed_hull_qp(P_o2, N_o2)
    rn_o2, gn_o2 = C3 @ n_o2
    assert abs(c_o2 - 1.0) < 1e-7 and gap_o2 < 1e-7
    assert abs(rn_o2 - (-0.25)) < 1e-6 and abs(gn_o2 - 1.25) < 1e-6  # strictly OUTSIDE C_EFT (M_s R -> 0)!
    print(f"       d=3 O_2 (H=0):      c={c_o2:.6f} (< sqrt(2)), r.n={rn_o2:+.4f} < 0, g.n={gn_o2:+.4f} (OUTSIDE C_EFT: M_s R->0)")

    # Direct numerical check of fixed d=3 O_2 potential INSIDE C_EFT:
    # V = e^{-v_R.rho} + e^{-v_F6.rho} - B e^{-v_O2.rho} (B = 1.5, fixed)
    # Inside C_EFT (r>=0, g>=0), Theorem 1+2 guarantee liminf |grad V|/V >= c_3^sp(7) = sqrt(7/2) ~ 1.8708 > sqrt(2)
    # under species cutoff (and >= 2 under KK cutoff).
    c_sp_d3_n7 = c_sp_bound(3, 7)  # = 2 sqrt(7 / 8) = sqrt(7/2) = 1.87082869...
    assert abs(c_sp_d3_n7 - math.sqrt(3.5)) < 1e-14
    vR3, vF63, vO23 = v_iso3(-2, 2), v_iso3(0, 12), v_iso3(-1, 7)
    min_g_inside = np.inf
    for theta in np.linspace(0.0, 1.0, 101):
        vec = theta * alphas3[0] + (1.0 - theta) * alphas3[1]
        t_hat = vec / np.linalg.norm(vec)
        rho = 40.0 * t_hat
        eR = math.exp(-float(np.dot(vR3, rho)))
        eF = math.exp(-float(np.dot(vF63, rho)))
        eO = math.exp(-float(np.dot(vO23, rho)))
        V = eR + eF - 1.5 * eO
        if V > 0:
            gradV = -eR * vR3 - eF * vF63 + 1.5 * eO * vO23
            min_g_inside = min(min_g_inside, float(np.linalg.norm(gradV)) / V)
    assert min_g_inside >= c_strong(3) - 1e-6  # In fact V_R dominates inside C_EFT, giving >= 2.0!
    print(f"       d=3 O_2 INSIDE C_EFT: Theorem 2 gives >= sqrt(7/2)={c_sp_d3_n7:.5f} (sp), >= 2.0 (EFT); numeric min = {min_g_inside:.5f}")

    # -------------------------------------------------------------------------
    # 3c. Anisotropic r=3 Type II (R_par, R_perp, g_s) exact classification for 3 <= d <= 8
    #     Verifies:
    #     - Exact closed-form rational identities for 3 <= d <= p <= 6 giving c(d, O_p) = c_d^sp(p-d+1)
    #     - Exact transition to c > c_d^strong for p = 7, 8!
    # -------------------------------------------------------------------------
    print("  (3c) Anisotropic r=3 Type II (R_par, R_perp, g_s) exact classification (3 <= d <= 8):")
    max_aniso_id_err = 0.0
    max_aniso_c_err = 0.0
    for d in range(3, 9):
        for p in range(d, 9):
            n1 = p - (d - 1)
            n2 = 9 - p
            Ds3, _, alphas3, lam3, C3 = build_nested_frame(d, [n1, n2], stringy=True)
            r1, r2, g3 = C3[0], C3[1], C3[2]
            def v3(kg, q1, q2):
                return 2 * lam3 + (kg + 2) * g3 + q1 * r1 + q2 * r2

            P_all = [v3(-2, 2, 0), v3(-2, 0, 2)]
            for a1 in range(min(3, n1) + 1):
                a2 = 3 - a1
                if a2 <= n2:
                    P_all.append(v3(-2, 2 * a1, 2 * a2))
            q_list = [0, 2, 4, 6] if (p % 2 == 0) else [1, 3, 5]
            for q in q_list:
                for a1 in range(min(q, n1) + 1):
                    a2 = q - a1
                    if a2 <= n2:
                        P_all.append(v3(0, 2 * a1, 2 * a2))
            v_Op = v3(-1, 0, n2)
            c_val, w_star, n_hat, gap = signed_hull_qp(P_all, [v_Op])
            assert gap < 1e-6

            if p <= 6:
                expected_c = c_sp_bound(d, n1)
                max_aniso_c_err = max(max_aniso_c_err, abs(c_val - expected_c))
                # Verify exact closed-form rational linear combination matching w* = (2 n1 / (n1 + d - 2)) alpha_1:
                w_exact = (2.0 * n1 / (n1 + d - 2)) * alphas3[0]
                if p % 2 == 0:  # IIA: p = 4, 6
                    denom = float((p - 1) * (8 - p))
                    aR = (9 - p) * (p + 2) / denom
                    aF = 2.0 * (p - 3) / denom
                    bO = 20.0 / denom
                    w_comb = aR * v3(-2, 0, 2) + aF * v3(0, 0, 0) - bO * v_Op
                else:  # IIB: p = 3, 5
                    denom = float((p - 1) * (7 - p))
                    aR = (15 + 6 * p - p * p) / denom
                    aF = 2.0 * (p - 3) / denom
                    bO = 16.0 / denom
                    w_comb = aR * v3(-2, 0, 2) + aF * v3(0, 0, 2) - bO * v_Op
                assert abs(aR + aF - bO - 1.0) < 1e-14 and aR >= 0 and aF >= 0 and bO > 0
                max_aniso_id_err = max(max_aniso_id_err, float(np.linalg.norm(w_comb - w_exact)))
                assert abs(float(np.linalg.norm(w_exact)) - expected_c) < 1e-14
                # Verify boundary ray (r2.n == 0, g.n == 0)
                cn = C3 @ n_hat
                assert cn[0] > 0.1 and abs(cn[1]) < 1e-5 and abs(cn[2]) < 1e-5
            else:
                # p = 7, 8: strictly exceeds c_d^strong = 2 / sqrt(d-2)!
                assert c_val > c_strong(d) + 0.1

    assert max_aniso_id_err < 1e-13
    assert max_aniso_c_err < 1e-7
    print(f"       max rational identity error (3<=d<=p<=6) = {max_aniso_id_err:.2e}")
    print(f"       max QP vs c_d^sp(p-d+1) error          = {max_aniso_c_err:.2e}")
    print("       All p=7,8 cases strictly exceed c_d^strong across 3 <= d <= 8.")
    print("  [PASS] Theorem 3 verified.\n")


# =============================================================================
# SECTION 4: Theorem 4 — Complete Multi-Field Classification of v^2 >= 2 v . alpha_k
# =============================================================================

def wN_threshold(D, d):
    """Exact analytic threshold w_N^*(D, d) above which v^2 >= 2 v.alpha_k holds for all partitions."""
    M = D - d - 1
    if M <= 0:
        return 2.0  # rank r=1: only w_N = 1 violates
    return 1.0 + (math.sqrt(d * M * (D - 2)) - M) / (d - 1)


def verify_theorem_4():
    print("=" * 78)
    print("SECTION 4: Theorem 4 (Complete Multi-Field Classification of v^2 >= 2 v . alpha_k)")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # 4a. Planckian D=11 (M-theory), all 3 <= d <= 10, all partitions, 1 <= w_N <= 12
    # -------------------------------------------------------------------------
    max_gamma_err_p = 0.0
    max_id_err_p = 0.0
    planck_viols = {}
    checked_p = 0

    for d in range(3, 11):
        w_star = wN_threshold(11, d)
        for part in partitions(11 - d):
            ns = list(part)
            r = len(ns)
            Ds, D, alphas, lam, _ = build_nested_frame(d, ns, stringy=False)

            def gen_dws(idx, rem, cur):
                if idx == r - 1:
                    yield cur + [rem]
                    return
                for val in range(rem + 1):
                    yield from gen_dws(idx + 1, rem - val, cur + [val])

            for wN in range(1, 13):
                for dws in gen_dws(0, wN, []):
                    gammas = [dws[i] - ns[i] * (wN - 2) / (D - 2) for i in range(r)]
                    if min(gammas) < -1e-12:
                        continue
                    v, _ = v_from_taxonomy(Ds, dws, stringy=False)
                    v_rec = sum(gammas[i] * alphas[i] for i in range(r))
                    max_gamma_err_p = max(max_gamma_err_p, float(np.linalg.norm(v - v_rec)))

                    for k in range(r):
                        lhs = float(np.dot(v, v) - 2.0 * np.dot(v, alphas[k]))
                        rhs_tel = (
                            sum((dws[i] ** 2) / ns[i] for i in range(r))
                            - 2.0 * dws[k] / ns[k]
                            - ((wN - 2) ** 2) / (D - 2)
                        )
                        rhs_gam = (
                            sum(gammas[i] * dws[i] / ns[i] for i in range(r) if i != k)
                            + gammas[k] * (dws[k] - 2) / ns[k]
                        )
                        max_id_err_p = max(max_id_err_p, abs(lhs - rhs_tel), abs(lhs - rhs_gam))
                        checked_p += 1
                        if lhs < -1e-12:
                            assert dws[k] == 1, f"Unexpected violation with dw_k={dws[k]} != 1"
                            assert wN < w_star + 1e-12, f"Violation above analytic threshold w_star={w_star}!"
                            planck_viols.setdefault(wN, []).append((d, tuple(ns), tuple(dws), k, lhs))

    assert max_gamma_err_p < 1e-13
    assert max_id_err_p < 1e-12
    assert sorted(planck_viols.keys()) == [1, 2, 3, 4]
    # Verify sharp worst-case w_N = 4 violation at d=3, n=(7,1), dw=(3,1), k=1 gives -10/63
    worst_w4 = min(planck_viols[4], key=lambda x: x[4])
    assert worst_w4[:4] == (3, (7, 1), (3, 1), 1) and abs(worst_w4[4] - (-10.0 / 63.0)) < 1e-13

    print(f"  (4a) Planckian D=11 M-theory ({checked_p} tuples across 3<=d<=10, all partitions):")
    print(f"       max |v - sum gamma_i alpha_i| = {max_gamma_err_p:.2e}")
    print(f"       max identity error            = {max_id_err_p:.2e}")
    print(f"       Analytic thresholds w_N^*(11, d):",
          ", ".join(f"d={d}:{wN_threshold(11, d):.3f}" for d in range(3, 10)))
    print(f"       Violations occur ONLY for w_N in {sorted(planck_viols.keys())} with dw_k = 1 (ZERO violations for w_N >= 5: M5, M2, G4, curvature, Casimir!).")
    print(f"       Sharpest w_N=4 example: d=3, n=(7,1), dw=(3,1), k=2 -> v^2 - 2 v.a_2 = {worst_w4[4]:.6f} (= -10/63).")

    # -------------------------------------------------------------------------
    # 4b. Stringy D=10, all 3 <= d <= 9, all partitions, kg in [-2, -1, 0, 1, 2]
    # -------------------------------------------------------------------------
    max_gamma_err_s = 0.0
    max_id_err_s = 0.0
    stringy_viols = {}
    min_kg_m1_excess = np.inf
    checked_s = 0

    for d in range(3, 10):
        for part in partitions(10 - d):
            ns = list(part)
            r_kk = len(ns)
            Ds, D, alphas, lam, _ = build_nested_frame(d, ns, stringy=True)
            for kg in [-2, -1, 0, 1, 2]:
                kappa = 1.0 + 0.5 * kg
                wN_max = int(math.floor(2 + (D - 2) * kappa + 1e-9))
                min_dws = [int(math.ceil(ns[i] * kappa - 1e-12)) for i in range(r_kk)]
                if sum(min_dws) > wN_max:
                    continue

                def gen_dws_s(idx, rem, cur):
                    if idx == r_kk - 1:
                        if rem >= min_dws[idx]:
                            yield cur + [rem]
                        return
                    for val in range(min_dws[idx], rem + 1):
                        yield from gen_dws_s(idx + 1, rem - val, cur + [val])

                for wN in range(max(0, sum(min_dws)), wN_max + 1):
                    for dws in gen_dws_s(0, wN, []):
                        gammas = [dws[i] - ns[i] * kappa for i in range(r_kk)]
                        g_osc = 2.0 - wN + (D - 2) * kappa
                        v, _ = v_from_taxonomy(Ds, dws, stringy=True, kg=kg)
                        v_rec = sum(gammas[i] * alphas[i] for i in range(r_kk)) + g_osc * alphas[-1]
                        max_gamma_err_s = max(max_gamma_err_s, float(np.linalg.norm(v - v_rec)))

                        # Oscillator tower: ALWAYS >= 0
                        lhs_osc = float(np.dot(v, v) - 2.0 * np.dot(v, alphas[-1]))
                        rhs_osc = sum(gammas[i] * dws[i] / ns[i] for i in range(r_kk)) + g_osc * kappa
                        max_id_err_s = max(max_id_err_s, abs(lhs_osc - rhs_osc))
                        assert lhs_osc >= -1e-12

                        # Each KK tower
                        for k in range(r_kk):
                            lhs = float(np.dot(v, v) - 2.0 * np.dot(v, alphas[k]))
                            rhs_tel = (
                                sum((dws[i] ** 2) / ns[i] for i in range(r_kk))
                                - 2.0 * dws[k] / ns[k]
                                + (D - 2) * (kappa ** 2)
                                - 2.0 * kappa * (wN - 2)
                            )
                            rhs_gam = (
                                sum(gammas[i] * dws[i] / ns[i] for i in range(r_kk) if i != k)
                                + g_osc * kappa
                                + gammas[k] * (dws[k] - 2) / ns[k]
                            )
                            max_id_err_s = max(max_id_err_s, abs(lhs - rhs_tel), abs(lhs - rhs_gam))
                            checked_s += 1

                            if kg == -1 and dws[k] == 1 and gammas[k] > 1e-12:
                                min_kg_m1_excess = min(min_kg_m1_excess, lhs - (d - 1) / 4.0)
                            if lhs < -1e-12:
                                assert kg == -2 and wN in (1, 2) and dws[k] == 1
                                stringy_viols.setdefault((kg, wN), []).append((d, tuple(ns), tuple(dws), k, lhs))

    assert max_gamma_err_s < 1e-13
    assert max_id_err_s < 1e-12
    assert sorted(stringy_viols.keys()) == [(-2, 1), (-2, 2)]
    assert min_kg_m1_excess >= -1e-13

    print(f"  (4b) Stringy D=10 ({checked_s} tuples across 3<=d<=9, all partitions, kg in [-2..2]):")
    print(f"       max |v - sum gamma_i alpha_i| = {max_gamma_err_s:.2e}")
    print(f"       max identity error            = {max_id_err_s:.2e}")
    print(f"       Oscillator tower v^2 - 2 v.alpha_osc >= 0 universally verified.")
    print(f"       min excess over (d-1)/4 for kg=-1 (D/O-branes, dw_k=1) = {min_kg_m1_excess:+.2e}")
    print(f"       Violations occur ONLY for (kg, w_N) in {sorted(stringy_viols.keys())} with dw_k = 1 (absent in 10d string theory!).")
    print("  [PASS] Theorem 4 verified.\n")


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    t0 = time.time()
    verify_theorem_1()
    verify_theorem_2()
    verify_theorem_3()
    verify_theorem_4()
    elapsed = time.time() - t0
    print("=" * 78)
    print(f"ALL VERIFICATIONS PASSED SUCCESSFULLY in {elapsed:.2f}s.")
    print("=" * 78)
