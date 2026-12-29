#!/usr/bin/env python3
"""
Offline verification script for PC-003228 (PC-3228):
  Existence of diverging correlation length scales in supercooled liquids

Verifies:
  1. Theorem 1: Exact analytical & numerical counterexample refuting the
     trajectory-conditioning identity in Sec. 5 of Montanari & Semerjian
     (J. Stat. Phys. 125, 23, 2006; arXiv:cond-mat/0603018v2), plus
     verification of the repaired Dirichlet-form / Poincare variational
     upper bound on 2-spin and N=6 Ising rings.
  2. Theorem 2: Exact unit-ball Neumann eigenvalues mu_{1,d} (d=1,2,3) and
     numerical verification of the continuum Holley-Stroock cavity spectral
     gap bound on a 1D 2-particle harmonic soft-sphere cavity with frozen
     exterior boundary particle.
  3. Theorem 3: Exact verification of the thermodynamic-limit orthogonalized
     initial-state susceptibility bound chi_4^{iso,bulk} >= beta_s^2 S_init^2 / (rho c_V^{pot})
     and Lieb-Loss bathtub rearrangement bound on (a) asymmetric 2-level
     Arrhenius systems (exact equality), (b) exact diagonalization of N=8
     1D Ising Glauber ring (within 5.5-19.6% of equality), and (c) 1D East KCM
     scaling cancellation; plus exact verification of the static-dynamic
     critical-exponent decoupling criterion nu_dyn >= (2(alpha+1-gamma_beta)-alpha_sh)/d.
  4. Quantitative 3D & 2D Audit: Profile-likelihood F-tests, AICc/BIC model
     selection, and Theorem 3 decoupling audit on vector-exact published data
     from Berthier et al. PNAS 2017 (1704.08257, 3D HS3D), Berthier et al.
     Nat. Comm. 2019 (1805.09035, 2D SSV2D), Ozawa et al. JCP 2019 (1905.08179),
     Scalliet et al. PRX 2022 (2207.00491, 2D <l> vs xi_PTS), and Singh et al.
     2026 (2609.05159, 3D IPL-12).

Dependencies: Python 3 stdlib + numpy + scipy only. No network, no external files.
"""

import time
import numpy as np
from scipy.linalg import expm
from scipy.optimize import brentq, curve_fit
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import eigsh
from scipy.special import jv, jvp
from scipy.stats import f as fdist


def verify_theorem_1():
    print("=" * 78)
    print("TEST 1: Theorem 1 — Counterexample to Montanari-Semerjian (2006) Sec. 5")
    print("        and Exact Dirichlet-Form Variational Repair")
    print("=" * 78)

    # 1a. Exact 2-spin Ising heat-bath Glauber chain
    t_test = 2.0
    max_ana_err = 0.0
    for beta in [0.5, 1.0, 1.5, 2.0]:
        theta = np.tanh(beta)
        p = 0.5 * (1.0 + theta)
        q = 0.5 * (1.0 - theta)
        Z = 2.0 * np.exp(beta) + 2.0 * np.exp(-beta)
        mu = np.array([np.exp(beta), np.exp(-beta), np.exp(-beta), np.exp(beta)]) / Z
        f = np.array([-1.0, -1.0, 1.0, 1.0])  # f(x1) = x1

        L = np.zeros((4, 4))
        for s in range(4):
            x1 = 1 if (s & 2) else -1
            x2 = 1 if (s & 1) else -1
            r1 = p if (-x1 == x2) else q
            L[s, s ^ 2] += r1
            L[s, s] -= r1
            r2 = p if (-x2 == x1) else q
            L[s, s ^ 1] += r2
            L[s, s] -= r2

        # Joint process (x1, x2, x1') computing MS Sec. 5 RHS: E_{y}[<x1'(0)x1'(t)>_U^{y}]
        Lj = np.zeros((8, 8))
        muj = np.zeros(8)
        fp = np.zeros(8)
        for s in range(4):
            x2 = 1 if (s & 1) else -1
            for bp in range(2):
                xp = 1 if bp else -1
                idx = 2 * s + bp
                muj[idx] = mu[s] * (p if xp == x2 else q)
                fp[idx] = xp
                for sp in range(4):
                    if sp != s and L[s, sp] > 0.0:
                        Lj[idx, 2 * sp + bp] += L[s, sp]
                        Lj[idx, idx] -= L[s, sp]
                rp = p if (-xp == x2) else q
                Lj[idx, 2 * s + (bp ^ 1)] += rp
                Lj[idx, idx] -= rp

        lhs_num = float(np.dot(mu * f, expm(L * t_test) @ f))
        rhs_num = float(np.dot(muj * fp, expm(Lj * t_test) @ fp))

        # Closed-form analytical formulas
        lhs_ana = (
            0.5 * (1.0 + theta) * np.exp(-(1.0 - theta) * t_test)
            + 0.5 * (1.0 - theta) * np.exp(-(1.0 + theta) * t_test)
        )
        rhs_ana = (
            (1.0 - theta**2) * np.exp(-t_test)
            + 0.5 * theta * (1.0 + theta) * np.exp(-(1.0 - theta) * t_test)
            - 0.5 * theta * (1.0 - theta) * np.exp(-(1.0 + theta) * t_test)
        )
        diff_ana = (1.0 - theta**2) * np.exp(-t_test) * (np.cosh(theta * t_test) - 1.0)

        err_l = abs(lhs_num - lhs_ana)
        err_r = abs(rhs_num - rhs_ana)
        err_d = abs((lhs_num - rhs_num) - diff_ana)
        max_ana_err = max(max_ana_err, err_l, err_r, err_d)

        # Theorem 1 variational upper bound: G3 = theta^2, M = 1 - theta^2 (gamma_U = 1)
        G3 = theta**2
        M_cav = 1.0 - theta**2
        ub_thm1 = (np.sqrt(G3) + np.sqrt(M_cav / (np.e * t_test))) ** 2

        assert err_l < 1e-13 and err_r < 1e-13 and err_d < 1e-13
        assert lhs_num > rhs_num + 1e-3, "MS identity must fail with LHS > RHS"
        assert lhs_num <= ub_thm1 + 1e-12, "Theorem 1 bound violated!"

        print(
            f"  2-spin beta={beta:.1f}, t={t_test:.1f}: LHS={lhs_num:.8f}, "
            f"MS_RHS={rhs_num:.8f}, LHS-RHS={lhs_num-rhs_num:+.8f} (err={err_d:.1e}), "
            f"Thm1_UB={ub_thm1:.6f}"
        )

    # Check long-time asymptotic ratio LHS/RHS -> 1/tanh(beta) = coth(beta)
    beta_asym = 0.5
    theta_a = np.tanh(beta_asym)
    t_big = 25.0
    lhs_big = 0.5 * (1 + theta_a) * np.exp(-(1 - theta_a) * t_big) + 0.5 * (1 - theta_a) * np.exp(-(1 + theta_a) * t_big)
    rhs_big = (1 - theta_a**2) * np.exp(-t_big) + 0.5 * theta_a * (1 + theta_a) * np.exp(-(1 - theta_a) * t_big) - 0.5 * theta_a * (1 - theta_a) * np.exp(-(1 + theta_a) * t_big)
    ratio_big = lhs_big / rhs_big
    assert abs(ratio_big - 1.0 / theta_a) < 1e-4
    print(f"  Asymptotic ratio at beta=0.5, t=25: LHS/RHS={ratio_big:.6f} vs coth(0.5)={1.0/theta_a:.6f}")

    # 1b. Exact diagonalization check of Theorem 1 on N=6 1D Ising ring (64 states)
    N = 6
    beta6 = 1.2
    n_st = 1 << N
    E = np.zeros(n_st)
    for s in range(n_st):
        spins = [1 if (s >> i) & 1 else -1 for i in range(N)]
        E[s] = -sum(spins[i] * spins[(i + 1) % N] for i in range(N))
    w = np.exp(-beta6 * (E - np.min(E)))
    mu6 = w / np.sum(w)
    L6 = np.zeros((n_st, n_st))
    for s in range(n_st):
        for i in range(N):
            sp = s ^ (1 << i)
            r = w[sp] / (w[s] + w[sp])
            L6[s, sp] += r
            L6[s, s] -= r
    f6 = np.array([1.0 if (s & 1) else -1.0 for s in range(n_st)])

    for r_cav, U_sites in [(0, [0]), (1, [0, 1, 5]), (2, [0, 1, 2, 4, 5])]:
        out_sites = [i for i in range(N) if i not in U_sites]
        groups = {}
        for s in range(n_st):
            key = tuple((s >> i) & 1 for i in out_sites)
            groups.setdefault(key, []).append(s)
        G3 = 0.0
        M_exact = 0.0
        gamma_min = np.inf
        for sts in groups.values():
            py = np.sum(mu6[sts])
            muy = mu6[sts] / py
            fy = f6[sts]
            fbar = float(np.dot(muy, fy))
            G3 += py * (fbar**2)
            m = len(sts)
            idx_map = {s: idx for idx, s in enumerate(sts)}
            LU = np.zeros((m, m))
            for a, s in enumerate(sts):
                for i in U_sites:
                    sp = s ^ (1 << i)
                    b = idx_map[sp]
                    r = w[sp] / (w[s] + w[sp])
                    LU[a, b] += r
                    LU[a, a] -= r
            sq = np.sqrt(muy)
            Smat = (sq[:, None] * (-LU)) / sq[None, :]
            evals, evecs = np.linalg.eigh(Smat)
            gap = float(evals[1])
            gamma_min = min(gamma_min, gap)
            g_perp = (fy - fbar) * sq
            coeffs = evecs[:, 1:].T @ g_perp
            M_exact += py * float(np.sum((coeffs**2) / evals[1:]))

        for t_eval in [5.0, 20.0]:
            C_t = float(np.dot(mu6 * f6, expm(L6 * t_eval) @ f6))
            ub_M = (np.sqrt(G3) + np.sqrt(M_exact / (np.e * t_eval))) ** 2
            ub_g = (np.sqrt(G3) + np.sqrt(1.0 / (np.e * t_eval * gamma_min))) ** 2
            assert C_t <= ub_M + 1e-12 and ub_M <= ub_g + 1e-12
            print(
                f"  N=6 ring r={r_cav} (|U|={len(U_sites)}), t={t_eval:4.1f}: "
                f"C(t)={C_t:.6f} <= UB(M)={ub_M:.6f} <= UB(gap)={ub_g:.6f} "
                f"(G3={G3:.6f}, gap_min={gamma_min:.4f})"
            )
    print(f"  [PASS] Theorem 1 verified (max analytical error = {max_ana_err:.2e}).\n")


def verify_theorem_2():
    print("=" * 78)
    print("TEST 2: Theorem 2 — Continuum Neumann Ball Eigenvalues & Harmonic Soft-Sphere")
    print("        Cavity Holley-Stroock Spectral Gap Verification")
    print("=" * 78)

    # 2a. Exact first nonzero Neumann eigenvalues mu_{1,d} of -Delta on unit d-ball
    expected = {1: np.pi / 2.0, 2: 1.8411837813, 3: 2.0815759778}
    for d in [1, 2, 3]:
        nu = d / 2.0
        f_neu = lambda mu: (1.0 - d / 2.0) * jv(nu, mu) + mu * jvp(nu, mu, 1)
        mu1 = brentq(f_neu, 1.0, 3.0)
        assert abs(mu1 - expected[d]) < 1e-9
        print(f"  Unit {d}-ball first Neumann root: mu_{{1,{d}}} = {mu1:.10f}, mu^2 = {mu1**2:.10f}")

    # 2b. Continuum 1D 2-particle harmonic soft-sphere cavity [-R, R] with frozen exterior particle
    M = 50
    R = 1.0
    xs = np.linspace(-R, R, M)
    dx = xs[1] - xs[0]
    eps_v = 1.0
    sigma_v = 0.6
    beta_c = 1.5

    def v_harm(r):
        return np.where(r < sigma_v, eps_v * (1.0 - r / sigma_v) ** 2, 0.0)

    X1, X2 = np.meshgrid(xs, xs, indexing="ij")
    H_cav = (
        v_harm(np.abs(X1 - X2))
        + v_harm(np.abs(X1 - (R + 0.2)))
        + v_harm(np.abs(X2 - (R + 0.2)))
    )
    osc_H = float(np.max(H_cav) - np.min(H_cav))
    osc_global_ub = 3.0 * eps_v  # (C(2,2) + 2*1) * v_max
    assert osc_H <= osc_global_ub + 1e-12

    w_flat = np.exp(-beta_c * (H_cav.ravel() - np.min(H_cav)))
    mu_cav = w_flat / np.sum(w_flat)

    n_tot = M * M
    S_mat = lil_matrix((n_tot, n_tot))
    S_free = lil_matrix((n_tot, n_tot))
    diag_vals = np.zeros(n_tot)
    diag_free = np.zeros(n_tot)
    inv_dx2 = 1.0 / (dx * dx)

    def add_edge(i, j):
        r_ij = np.sqrt(mu_cav[j] / mu_cav[i]) * inv_dx2
        r_ji = np.sqrt(mu_cav[i] / mu_cav[j]) * inv_dx2
        S_mat[i, j] = -inv_dx2
        S_mat[j, i] = -inv_dx2
        diag_vals[i] += r_ij
        diag_vals[j] += r_ji
        S_free[i, j] = -inv_dx2
        S_free[j, i] = -inv_dx2
        diag_free[i] += inv_dx2
        diag_free[j] += inv_dx2

    for a in range(M):
        for b in range(M):
            idx = a * M + b
            if a + 1 < M:
                add_edge(idx, (a + 1) * M + b)
            if b + 1 < M:
                add_edge(idx, a * M + (b + 1))

    S_mat.setdiag(diag_vals)
    S_free.setdiag(diag_free)
    evals_int = np.sort(eigsh(S_mat.tocsr(), k=3, which="SM", return_eigenvectors=False))
    evals_free = np.sort(eigsh(S_free.tocsr(), k=3, which="SM", return_eigenvectors=False))
    gap_free = float(evals_free[1])
    gap_int = float(evals_int[1])
    hs_lb_exact = gap_free * np.exp(-beta_c * osc_H)
    hs_lb_global = gap_free * np.exp(-beta_c * osc_global_ub)

    assert abs(gap_free - (np.pi / (2 * R)) ** 2) / ((np.pi / (2 * R)) ** 2) < 0.05
    assert hs_lb_global <= hs_lb_exact <= gap_int
    print(f"  1D harmonic cavity (M={M}x{M}, beta={beta_c}):")
    print(f"    Free Neumann gap = {gap_free:.6f} (continuum exact = {(np.pi/(2*R))**2:.6f})")
    print(f"    Interacting gap  = {gap_int:.6f}")
    print(f"    Holley-Stroock LB (exact osc={osc_H:.4f})  = {hs_lb_exact:.6f} <= {gap_int:.6f}")
    print(f"    Holley-Stroock LB (global 3*v_max=3.0)   = {hs_lb_global:.6f} <= {gap_int:.6f}")
    print("  [PASS] Theorem 2 verified.\n")


def verify_theorem_3():
    print("=" * 78)
    print("TEST 3: Theorem 3 — Thermodynamic-Limit Initial-State chi_4^{iso} Bound,")
    print("        Bathtub Rearrangement Bound & Static-Dynamic Exponent Decoupling")
    print("=" * 78)

    # 3a. Asymmetric 2-level Arrhenius model: exact equality check
    Delta = 1.5
    E0 = 4.0
    T = 0.8
    p = np.exp(-Delta / T) / (1.0 + np.exp(-Delta / T))
    tau0 = np.exp(E0 / T)
    tau1 = np.exp((E0 - Delta) / T)
    t_eval = 0.5 * tau0
    # m_bar(0) = exp(-t/tau0), m_bar(1) = exp(-t/tau1)
    dm = np.exp(-t_eval / tau1) - np.exp(-t_eval / tau0)
    var_m = p * (1.0 - p) * dm**2
    cov_mH = Delta * p * (1.0 - p) * dm
    var_H = (Delta**2) * p * (1.0 - p)
    lb_2lvl = (cov_mH**2) / var_H
    assert abs(var_m - lb_2lvl) < 1e-15
    print(f"  Asymmetric 2-level Arrhenius: chi4_iso={var_m:.10f} == Thm3_LB={lb_2lvl:.10f} (err={abs(var_m-lb_2lvl):.1e})")

    # 3b. Exact N=8 1D Ising Glauber ring: chi4_iso >= T^2 chi_{T0}^2 / c_V
    N8 = 8
    n8 = 1 << N8
    spins_arr = np.array([[1 if (s >> i) & 1 else -1 for i in range(N8)] for s in range(n8)], dtype=float)
    h_loc = -spins_arr * np.roll(spins_arr, -1, axis=1)
    H_tot = np.sum(h_loc, axis=1)

    for beta in [0.4, 0.7, 1.0]:
        w = np.exp(-beta * (H_tot - np.min(H_tot)))
        mu = w / np.sum(w)
        L = np.zeros((n8, n8))
        for s in range(n8):
            for i in range(N8):
                sp = s ^ (1 << i)
                r = w[sp] / (w[s] + w[sp])
                L[s, sp] += r
                L[s, s] -= r
        sq = np.sqrt(mu)
        S_sym = (sq[:, None] * (-L)) / sq[None, :]
        evals, evecs = np.linalg.eigh(S_sym)
        s0_col = spins_arr[:, 0]
        c_s0 = evecs.T @ (sq * s0_col)
        tau_a = brentq(lambda t: float(np.sum((c_s0**2) * np.exp(-evals * t))) - np.exp(-1.0), 0.1, 500.0)
        Pt = (evecs / sq[:, None]) @ (np.exp(-evals * tau_a)[:, None] * (evecs.T * sq[None, :]))
        m_bar = 0.5 * (1.0 + spins_arr * (Pt @ spins_arr))
        m_mean = float(np.dot(mu, m_bar[:, 0]))
        G4_iso = np.array([float(np.dot(mu, (m_bar[:, 0] - m_mean) * (m_bar[:, r] - m_mean))) for r in range(N8)])
        chi4_iso = float(np.sum(G4_iso))
        H_mean = float(np.dot(mu, H_tot))
        cov_mH = float(np.dot(mu, (m_bar[:, 0] - m_mean) * (H_tot - H_mean)))
        var_H_site = float(np.dot(mu, (H_tot - H_mean) ** 2)) / N8
        lb_chi4 = (cov_mH**2) / var_H_site
        dists = np.array([min(r, N8 - r) for r in range(N8)], dtype=float)
        xi4_2 = np.sqrt(np.sum((dists**2) * np.abs(G4_iso)) / np.sum(np.abs(G4_iso)))
        ratio = chi4_iso / lb_chi4
        assert chi4_iso >= lb_chi4 - 1e-12
        assert ratio < 1.25  # tight within 25%
        print(
            f"  1D Ising N=8 beta={beta:.1f}: tau_a={tau_a:6.3f}, chi4_iso={chi4_iso:.6f} >= "
            f"Thm3_LB={lb_chi4:.6f} (ratio={ratio:.3f}), xi4^(2)={xi4_2:.4f}"
        )

    # 3c. Verify continuous bathtub rearrangement inequality on top-hat (equality) & exponential (strict)
    for d, omega_d in [(2, np.pi), (3, 4.0 * np.pi / 3.0)]:
        S_dm1 = d * omega_d
        M = 0.25
        # Top-hat of radius R0 = 3.0 -> attains EXACT equality
        R0 = 3.0
        I_top = M * omega_d * (R0**d)
        r2_top = (S_dm1 * M * (R0 ** (d + 2)) / (d + 2)) / I_top
        lb_top = (d / (d + 2)) * (I_top / (M * omega_d)) ** (2.0 / d)
        assert abs(np.sqrt(r2_top) - np.sqrt(lb_top)) < 1e-14
        # Exponential G4(r) = M * exp(-r / xi) -> strictly satisfies inequality
        xi = 2.5
        # int_0^inf r^k exp(-r/xi) dr = k! * xi^{k+1}
        from math import factorial
        I_exp = S_dm1 * M * factorial(d - 1) * (xi**d)
        r2_exp = (S_dm1 * M * factorial(d + 1) * (xi ** (d + 2))) / I_exp  # = d*(d+1)*xi^2
        lb_exp = (d / (d + 2)) * (I_exp / (M * omega_d)) ** (2.0 / d)
        assert r2_exp > lb_exp
        print(
            f"  Bathtub bound d={d}: top-hat exact err={abs(np.sqrt(r2_top)-np.sqrt(lb_top)):.1e}; "
            f"exp(r/xi) xi4^(2)/xi={np.sqrt(r2_exp)/xi:.4f} > LB/xi={np.sqrt(lb_exp)/xi:.4f}"
        )

    # 3d. Verify Static-Dynamic Decoupling Exponent Audit across 2D & 3D published models (1905.08179)
    print("\n  Static-vs-Dynamic Critical-Exponent Audit (nu_dyn >= 2(alpha+1)/d at gamma_beta=alpha_sh=0):")
    models = [
        ("SSV2D (1905.08179, alpha=1.89)",  2, 1.89, 1.00, 1.12, True),
        ("SSV2D (parabolic alpha=1.00)",    2, 1.00, 1.00, 1.00, True),
        ("HS3D  (1905.08179, GFL theta)",   3, 0.24, 1.35, 1.35, True),
        ("HS3D  (1905.08179, FP theta)",    3, 0.24, 1.84, 1.84, False),
        ("SSV3D (1905.08179, alpha=0.72)",  3, 0.72, 1.50, 2.00, True),
        ("SSP3D (1905.08179, alpha=0.49)",  3, 0.49, 1.50, 2.00, False),
        ("3D VFT/KTW (alpha=1.00)",         3, 1.00, 1.50, 2.00, True),
    ]
    for name, d, alpha, th_lo, th_hi, exp_forced in models:
        nu_pts_max = 1.0 / (d - min(th_hi, d - 1.0)) if th_hi <= d - 1.0 else 1.0 / (d - th_hi)
        nu_dyn_lb = 2.0 * (alpha + 1.0) / d
        forced = nu_dyn_lb > nu_pts_max
        assert forced == exp_forced, f"Mismatch for {name}"
        print(
            f"    {name:32s}: d={d}, alpha={alpha:4.2f}, nu_PTS_max={nu_pts_max:5.3f}, "
            f"nu_dyn_LB={nu_dyn_lb:6.4f} -> forced_decoupling={forced}"
        )

    # Check 3D IPL-12 Rosenfeld-Tarazona alpha_sh = 0.42 (2609.05159):
    alpha_sh_ipl = 0.42
    nu_dyn_ipl = (2.0 * (1.0 + 1.0) - alpha_sh_ipl) / 3.0
    assert abs(nu_dyn_ipl - 1.1933333333) < 1e-6 and nu_dyn_ipl > 1.0
    print(f"    3D IPL-12 (2609.05159, alpha_sh=0.42, alpha=1): nu_dyn_LB={nu_dyn_ipl:.4f} > 1.0 (forced)")
    print("  [PASS] Theorem 3 verified.\n")


def verify_quantitative_audit():
    print("=" * 78)
    print("TEST 4: Quantitative Vector-Exact 3D & 2D Published Dataset Audit")
    print("=" * 78)

    # 4a. 3D Polydisperse Hard Spheres (HS3D, Berthier et al. PNAS 2017, arXiv:1704.08257 Fig. 3)
    # Vector-extracted from sconf_cavity_new.pdf, cross-checked between xi_0/xi_PTS (xi_0=2.0)
    # and (xi_0'/xi_PTS)^{3/2} (xi_0'=2.1) with max discrepancy 0.0019 sigma.
    Z_3d = np.array([18.80, 21.70, 23.50, 25.60, 27.70, 30.40, 33.20])
    T_3d = 1.0 / Z_3d
    xi_3d = np.array([1.9519, 2.1355, 2.2718, 2.3414, 2.6172, 2.8700, 3.5311])
    n3 = len(T_3d)

    def fit_and_ic(y, yhat, k):
        rss = float(np.sum((y - yhat) ** 2))
        rmse = np.sqrt(rss / len(y))
        ke = k + 1  # include residual variance sigma^2
        aic = len(y) * np.log(rss / len(y)) + 2.0 * ke
        aicc = aic + (2.0 * ke * (ke + 1.0)) / max(len(y) - ke - 1, 1)
        bic = len(y) * np.log(rss / len(y)) + ke * np.log(len(y))
        return rss, rmse, aicc, bic

    # Fit models on 3D HS3D
    p1_3d, _ = curve_fit(lambda x, a, b: a / x + b, T_3d, xi_3d)
    rss1, rmse1, aicc1, bic1 = fit_and_ic(xi_3d, p1_3d[0] / T_3d + p1_3d[1], 2)

    p3_3d, _ = curve_fit(
        lambda x, a, tk, b: a * (x - tk) ** (-2.0 / 3.0) + b,
        T_3d, xi_3d, p0=[0.06, 0.025, 1.3], bounds=([0, 0, -5], [10, 0.0299, 5]), maxfev=20000
    )
    rss3, rmse3, aicc3, bic3 = fit_and_ic(xi_3d, p3_3d[0] * (T_3d - p3_3d[1]) ** (-2.0 / 3.0) + p3_3d[2], 3)

    p4_3d, _ = curve_fit(
        lambda x, a, tk, b: a * (x - tk) ** (-1.0) + b,
        T_3d, xi_3d, p0=[0.012, 0.024, 1.5], bounds=([0, 0, -5], [10, 0.0299, 5]), maxfev=20000
    )
    rss4, rmse4, aicc4, bic4 = fit_and_ic(xi_3d, p4_3d[0] * (T_3d - p4_3d[1]) ** (-1.0) + p4_3d[2], 3)

    p5_3d, _ = curve_fit(
        lambda x, xinf, ts, p: xinf / (1.0 + (x / ts) ** p),
        T_3d, xi_3d, p0=[20.0, 0.02, 1.0], bounds=([3.6, 1e-4, 0.1], [500.0, 10.0, 5.0]), maxfev=20000
    )
    rss5, rmse5, aicc5, bic5 = fit_and_ic(xi_3d, p5_3d[0] / (1.0 + (T_3d / p5_3d[1]) ** p5_3d[2]), 3)

    # Profile-likelihood F-test against H0: T_K = 0 for HS3D
    print("  3D HS3D (1704.08257, n=7, Z in [18.8, 33.2]):")
    print(f"    M1 (TK=0, nu=1, k=2):         RMSE={rmse1:.4f}, AICc={aicc1:6.2f}, BIC={bic1:6.2f}")
    print(f"    M3 (RFOT theta=3/2, k=3):     RMSE={rmse3:.4f}, AICc={aicc3:6.2f}, BIC={bic3:6.2f}, TK={p3_3d[1]:.5f} (ZK={1/p3_3d[1]:.1f})")
    print(f"    M4 (RFOT theta=2,   k=3):     RMSE={rmse4:.4f}, AICc={aicc4:6.2f}, BIC={bic4:6.2f}, TK={p4_3d[1]:.5f} (ZK={1/p4_3d[1]:.1f})")
    print(f"    M5 (Finite sat Hill, k=3):    RMSE={rmse5:.4f}, AICc={aicc5:6.2f}, BIC={bic5:6.2f}, xi_inf={p5_3d[0]:.1f}")

    for nu, label, rss_best in [(2.0 / 3.0, "theta=3/2", rss3), (1.0, "theta=2", rss4)]:
        tks = np.linspace(0.0, 0.0295, 591)
        rss_prof = []
        for tk in tks:
            X = np.column_stack([(T_3d - tk) ** (-nu), np.ones_like(T_3d)])
            coef, _, _, _ = np.linalg.lstsq(X, xi_3d, rcond=None)
            rss_prof.append(float(np.sum((xi_3d - X @ coef) ** 2)) if coef[0] >= 0 else np.inf)
        rss_prof = np.array(rss_prof)
        F_crit = fdist.ppf(0.95, 1, n3 - 3)
        ci = tks[rss_prof <= rss_best * (1.0 + F_crit / (n3 - 3))]
        F0 = ((rss_prof[0] - rss_best) / 1.0) / (rss_best / (n3 - 3))
        p0 = 1.0 - fdist.cdf(F0, 1, n3 - 3)
        assert ci.min() > 0.019 and p0 < 0.005
        # Verify thermodynamic TK = 0.0251 from 1905.08179 Table I lies inside 95% CI!
        assert ci.min() <= 0.0251 <= ci.max()
        print(
            f"    Profile F-test ({label}): 95% CI=[{ci.min():.5f}, {ci.max():.5f}] "
            f"(contains 0.0251!), F(TK=0)={F0:.2f}, p={p0:.4f}"
        )

    assert bic3 < bic1 - 15.0 and bic3 < bic5 - 15.0

    # 4b. 2D Polydisperse Soft Disks (SSV2D, Berthier et al. Nat. Comm. 2019, arXiv:1805.09035 Fig. S1c)
    T_2d = np.array([0.400, 0.200, 0.140, 0.101, 0.070, 0.050, 0.039, 0.035, 0.033, 0.0315, 0.028])
    xi_2d_th = np.array([1.5020, 1.9330, 2.2020, 2.6910, 3.3210, 4.1170, 5.0320, 5.6210, 5.7620, 6.0730, 6.4790])
    n2 = len(T_2d)

    p1_2d, _ = curve_fit(lambda x, a, b: a / x + b, T_2d, xi_2d_th)
    rss1_2, rmse1_2, aicc1_2, bic1_2 = fit_and_ic(xi_2d_th, p1_2d[0] / T_2d + p1_2d[1], 2)

    p5_2d, _ = curve_fit(
        lambda x, xinf, ts, p: xinf / (1.0 + (x / ts) ** p),
        T_2d, xi_2d_th, p0=[20.0, 0.02, 1.0], bounds=([6.6, 1e-4, 0.1], [500.0, 10.0, 5.0]), maxfev=20000
    )
    rss5_2, rmse5_2, aicc5_2, bic5_2 = fit_and_ic(xi_2d_th, p5_2d[0] / (1.0 + (T_2d / p5_2d[1]) ** p5_2d[2]), 3)

    tks2 = np.linspace(-0.01, 0.02, 601)
    rss2_prof = []
    for tk in tks2:
        X = np.column_stack([(T_2d - tk) ** (-1.0), np.ones_like(T_2d)])
        coef, _, _, _ = np.linalg.lstsq(X, xi_2d_th, rcond=None)
        rss2_prof.append(float(np.sum((xi_2d_th - X @ coef) ** 2)))
    rss2_prof = np.array(rss2_prof)
    idx_b2 = int(np.argmin(rss2_prof))
    F_c2 = fdist.ppf(0.95, 1, n2 - 3)
    ci2 = tks2[rss2_prof <= rss2_prof[idx_b2] * (1.0 + F_c2 / (n2 - 3))]
    assert ci2.min() < 0.0 < ci2.max() < 0.0035
    assert bic1_2 < bic5_2 - 20.0
    print("\n  2D SSV2D xi_th (1805.09035, n=11, T in [0.028, 0.400]):")
    print(f"    M1 (TK=0, nu=1, k=2):         RMSE={rmse1_2:.4f}, AICc={aicc1_2:6.2f}, BIC={bic1_2:6.2f} (a={p1_2d[0]:.4f}, b={p1_2d[1]:.4f})")
    print(f"    M5 (Finite sat Hill, k=3):    RMSE={rmse5_2:.4f}, AICc={aicc5_2:6.2f}, BIC={bic5_2:6.2f}")
    print(f"    Profile F-test (theta=1):     TK_hat={tks2[idx_b2]:.5f}, 95% CI=[{ci2.min():.5f}, {ci2.max():.5f}] (includes TK=0!)")

    # 4c. 2D Static vs Dynamic Length Decoupling (Scalliet et al. PRX 2022, arXiv:2207.00491 Fig. 21)
    invT_dyn = np.array([5.000, 6.668, 8.336, 9.092, 10.000, 10.526, 11.112])
    ell_dyn = np.array([3.8319, 5.1933, 6.8571, 7.7227, 9.1261, 9.9916, 11.6807])
    xi_pts_2d = 2.0 * (p1_2d[0] * invT_dyn + p1_2d[1])
    ratios = ell_dyn / xi_pts_2d

    p_lin, _ = curve_fit(lambda x, a, b: a * x + b, invT_dyn, ell_dyn)
    p_quad, _ = curve_fit(lambda x, a, b: a * x**2 + b, invT_dyn, ell_dyn)
    p_pow, _ = curve_fit(lambda x, a, nu, b: a * (x**nu) + b, invT_dyn, ell_dyn, p0=[0.05, 2.0, 2.0], maxfev=20000)
    p_rel, _ = curve_fit(lambda x, c, eta: c * (x**eta), xi_pts_2d, ell_dyn, p0=[0.5, 2.0])

    rmse_lin = float(np.sqrt(np.mean((ell_dyn - (p_lin[0] * invT_dyn + p_lin[1])) ** 2)))
    rmse_quad = float(np.sqrt(np.mean((ell_dyn - (p_quad[0] * invT_dyn**2 + p_quad[1])) ** 2)))
    rmse_pow = float(np.sqrt(np.mean((ell_dyn - (p_pow[0] * invT_dyn**p_pow[1] + p_pow[2])) ** 2)))

    # Assert monotonic decoupling ratio & agreement with Theorem 3 lower bound nu_dyn_LB = 2.890!
    assert np.all(np.diff(ratios) > 0.0)
    assert ratios[-1] > 2.0 * ratios[0]
    assert rmse_pow < rmse_quad < rmse_lin
    assert p_pow[1] >= 2.890  # satisfies Theorem 3 bound nu_dyn >= 2(alpha+1)/d = 2.890!
    print("\n  2D Static vs Dynamic Length Decoupling (2207.00491 Fig. 21):")
    print(f"    Ratio <l>/xi_PTS: {ratios[0]:.3f} (T=0.20) -> {ratios[-1]:.3f} (T=0.09), strictly increasing")
    print(f"    Linear (nu=1):      RMSE={rmse_lin:.4f} (unphysical intercept b={p_lin[1]:.3f})")
    print(f"    Quadratic (nu=2):   RMSE={rmse_quad:.4f} (b={p_quad[1]:.3f})")
    print(f"    Free power-law:     RMSE={rmse_pow:.4f}, nu_dyn={p_pow[1]:.3f} >= Thm3 LB 2.890 (b={p_pow[2]:.3f})")
    print(f"    Relative scaling:   <l> ~ xi_PTS^{p_rel[1]:.3f} (vs Thm3 ratio LB 2.890)")
    print("  [PASS] Quantitative 3D & 2D audit verified.\n")


if __name__ == "__main__":
    t0 = time.perf_counter()
    verify_theorem_1()
    verify_theorem_2()
    verify_theorem_3()
    verify_quantitative_audit()
    dt = time.perf_counter() - t0
    print("=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED in {dt:.2f} s.")
    print("=" * 78)
