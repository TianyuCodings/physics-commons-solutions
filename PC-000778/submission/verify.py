#!/usr/bin/env python3
"""
Verification script for PC-000778 (Prebiotic Origin of Biological Homochirality):
Unified Quantitative Theory of Punctuated Symmetry Breaking, Exact Discrete
Sign-Selection Thresholds, Sign-Flipping Resets, Hydrolysis-Driven Chiral
Proofreading, Peptide Error Catastrophe, and Coupled Two-Sector Dynamics.

Uses ONLY Python standard library, numpy, and scipy (no network calls).
Reproduces every analytical identity, exact master-equation calculation,
sensitivity check, benchmark table, and stochastic simulation in SOLUTION.md
and CHANGES.md, and asserts all mathematical/numerical claims.
"""

import math
import time
import numpy as np
from scipy import integrate, linalg, optimize, sparse, special
from scipy.sparse.linalg import spsolve


def section(title: str) -> None:
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


def run_theorem_1(rng: np.random.Generator) -> None:
    section("THEOREM 1: Stage 1-2 Punctuated Symmetry Breaking, Exact CME & Sign-Flipping")

    # ------------------------------------------------------------------
    # 1A: Algebraic order-parameter reduction of open reversible Frank network
    #     (including asymmetric first-order photolysis -k_ph*(1 -/+ g_ph))
    # ------------------------------------------------------------------
    k0A, kaA, kI, kr, kd, kph, kq = 0.05, 1.8, 2.0, 0.08, 0.3, 0.25, 0.5
    g0, ga, gph = 0.04, 0.02, 0.022

    def frank_DL(t, y):
        D, L = y
        C = D + L
        dD = (
            k0A * (1.0 + g0)
            + kaA * (1.0 + ga) * D
            - kI * D * L
            - kr * (D - L)
            - (kd + kph * (1.0 - gph) + kq * C) * D
        )
        dL = (
            k0A * (1.0 - g0)
            + kaA * (1.0 - ga) * L
            - kI * D * L
            + kr * (D - L)
            - (kd + kph * (1.0 + gph) + kq * C) * L
        )
        return [dD, dL]

    def frank_Ce(t, y):
        C, e = y
        dC = (
            2.0 * k0A
            + (kaA - kd - kph) * C
            + (kaA * ga + kph * gph) * C * e
            - 0.5 * kI * C**2 * (1.0 - e**2)
            - kq * C**2
        )
        de = (
            0.5 * kI * C * e * (1.0 - e**2)
            - (2.0 * kr + 2.0 * k0A / C) * e
            + (2.0 * k0A / C) * g0
            + (kaA * ga + kph * gph) * (1.0 - e**2)
        )
        return [dC, de]

    D0, L0 = 0.9, 0.6
    sol_DL = integrate.solve_ivp(frank_DL, [0.0, 25.0], [D0, L0], rtol=1e-12, atol=1e-14, dense_output=True)
    sol_Ce = integrate.solve_ivp(
        frank_Ce, [0.0, 25.0], [D0 + L0, (D0 - L0) / (D0 + L0)], rtol=1e-12, atol=1e-14, dense_output=True
    )
    ts = np.linspace(0.0, 25.0, 500)
    D_t, L_t = sol_DL.sol(ts)
    C_t, e_t = sol_Ce.sol(ts)
    err_C = float(np.max(np.abs((D_t + L_t) - C_t)))
    err_e = float(np.max(np.abs((D_t - L_t) / (D_t + L_t) - e_t)))
    assert err_C < 1e-11 and err_e < 1e-11
    print(f"[1A] Algebraic reduction (with photolysis channel) verified: max|dC|={err_C:.2e}, max|de|={err_e:.2e}")

    # Sensitivity check: unconstrained variable-C(t) open Frank reactor vs constant-C_rac Bernoulli bound
    kaA_u, kd_u = 1.5, 0.4
    Aq_u = 0.5 * kI + kq
    Bq_u = kaA_u - kd_u
    C_rac_u = (Bq_u + math.sqrt(Bq_u**2 + 8.0 * Aq_u * k0A)) / (2.0 * Aq_u)
    GI_u = 0.5 * kI * C_rac_u
    Gd_u = 2.0 * kr + 2.0 * k0A / C_rac_u
    sig_u = GI_u - Gd_u
    estar_u = math.sqrt(1.0 - Gd_u / GI_u)

    def frank_unbiased(t, y):
        C, e = y
        dC = 2.0 * k0A + (kaA_u - kd_u) * C - 0.5 * kI * C**2 * (1.0 - e**2) - kq * C**2
        de = 0.5 * kI * C * e * (1.0 - e**2) - (2.0 * kr + 2.0 * k0A / C) * e
        return [dC, de]

    sol_varC = integrate.solve_ivp(frank_unbiased, [0.0, 25.0], [C_rac_u, 0.05], rtol=1e-12, atol=1e-14, dense_output=True)
    C_var, e_var = sol_varC.sol(ts)
    e_bern = 0.05 * estar_u / np.sqrt(0.05**2 + (estar_u**2 - 0.05**2) * np.exp(-2.0 * sig_u * ts))
    assert np.all(C_var >= C_rac_u - 1e-12)
    assert np.all(e_var >= e_bern - 1e-10)
    print(
        f"[1A-Sens] Unconstrained open reactor C(t) >= C_rac ({C_rac_u:.4f} -> {C_var[-1]:.4f}): "
        f"e_var(t) >= e_Bernoulli(t) everywhere (final {e_var[-1]:.4f} vs {e_bern[-1]:.4f})."
    )

    # Exact Balavoine-Kagan (1974) CPL asymmetric photolysis inversion for Flores-Bonner-Massey (1977)
    # Pure photolysis: de/dt = k_ph*g_ph*(1 - e^2) => e(t) = tanh(g_ph*u), 1-xi = exp(-u)*cosh(g_ph*u), u = k_ph*t
    print("\n[1A-CPL] Exact Balavoine-Kagan photolysis inversion (Flores, Bonner & Massey 1977):")
    cpl_inverted = {}
    for label, e_obs, xi_obs in [
        ("r-CPL -> D-Leu (59% photolysis)", 0.0198, 0.59),
        ("l-CPL -> L-Leu (75% photolysis)", 0.0250, 0.75),
    ]:
        u = -math.log((1.0 - xi_obs) * math.sqrt(1.0 - e_obs**2))
        g_ph_inv = math.atanh(e_obs) / u
        g_CD_inv = 2.0 * g_ph_inv
        cpl_inverted[label] = (g_ph_inv, g_CD_inv)
        # Forward check
        assert abs(math.tanh(g_ph_inv * u) - e_obs) < 1e-15
        assert abs(math.exp(-u) * math.cosh(g_ph_inv * u) - (1.0 - xi_obs)) < 1e-15
        print(f"  {label}: e_prod={e_obs:.4f}, xi={xi_obs:.2f} => g_ph={g_ph_inv:.5f}, |g_CD|={g_CD_inv:.5f}")

    # ------------------------------------------------------------------
    # 1B: Closed-form PDMP stationary density & moments (sign-preserving full reset)
    #     + Continuous-Drift Effective-Seed Equivalence Lemma
    # ------------------------------------------------------------------
    def pdmp_survival(e_th: float, e0: float, e_star: float, lam: float, sigma: float) -> float:
        kappa = lam / (2.0 * sigma)
        return float(((e0**2 * (e_star**2 - e_th**2)) / (e_th**2 * (e_star**2 - e0**2))) ** kappa)

    def pdmp_moment_quad(m: float, e0: float, e_star: float, lam: float, sigma: float) -> float:
        """Underflow/overflow-safe quadrature over y = 2*sigma*t with pure relative tolerance."""
        kappa = lam / (2.0 * sigma)
        y0 = math.log((e_star / e0) ** 2 - 1.0)

        def integrand(y: float) -> float:
            z = y0 - y
            if z > 50.0:
                log_ratio = -0.5 * z - 0.5 * math.log1p(math.exp(-z))
            else:
                log_ratio = -0.5 * math.log1p(math.exp(z))
            return kappa * (e_star**m) * math.exp(-kappa * y + m * log_ratio)

        ymax = max(y0, 0.0) + max(80.0 / kappa, 80.0)
        if y0 > 0.0:
            v1, _ = integrate.quad(integrand, 0.0, y0, epsabs=0.0, epsrel=1e-12, limit=200)
            v2, _ = integrate.quad(integrand, y0, ymax, epsabs=0.0, epsrel=1e-12, limit=200)
            return float(v1 + v2)
        v, _ = integrate.quad(integrand, 0.0, ymax, epsabs=0.0, epsrel=1e-12, limit=200)
        return float(v)

    def pdmp_moment_hyp(m: float, e0: float, e_star: float, lam: float, sigma: float) -> float:
        kappa = lam / (2.0 * sigma)
        w = 1.0 - (e0 / e_star) ** 2
        return float((e0**m) * special.hyp2f1(m / 2.0, 1.0, kappa + 1.0, w))

    e_star_t, sigma_t = 0.95, 1.0
    for e0_test in [0.02, 0.20, 0.60]:
        for lam_test in [0.4, 1.0, 2.0, 4.0]:
            norm_val = pdmp_moment_quad(0, e0_test, e_star_t, lam_test, sigma_t)
            m1_q = pdmp_moment_quad(1, e0_test, e_star_t, lam_test, sigma_t)
            m1_h = pdmp_moment_hyp(1, e0_test, e_star_t, lam_test, sigma_t)
            m2_q = pdmp_moment_quad(2, e0_test, e_star_t, lam_test, sigma_t)
            m2_h = pdmp_moment_hyp(2, e0_test, e_star_t, lam_test, sigma_t)
            assert abs(norm_val - 1.0) < 1e-10
            assert abs(m1_q - m1_h) < 1e-11
            assert abs(m2_q - m2_h) < 1e-11
            if abs(lam_test - sigma_t) < 1e-12:
                crit_mean = (e0_test * e_star_t / math.sqrt(e_star_t**2 - e0_test**2)) * math.acosh(e_star_t / e0_test)
                assert abs(m1_h - crit_mean) < 1e-12
            if abs(lam_test - 2.0 * sigma_t) < 1e-12:
                harm_mean = 2.0 * e0_test * e_star_t / (e0_test + e_star_t)
                m2_crit = (2.0 * e0_test**2 * e_star_t**2 / (e_star_t**2 - e0_test**2)) * math.log(e_star_t / e0_test)
                assert abs(m1_h - harm_mean) < 1e-12
                assert abs(m2_h - m2_crit) < 1e-12
            taus = rng.exponential(1.0 / lam_test, size=200000)
            e_mc = e0_test * e_star_t / np.sqrt(
                e0_test**2 + (e_star_t**2 - e0_test**2) * np.exp(-2.0 * sigma_t * taus)
            )
            assert abs(m1_h - float(np.mean(e_mc))) < 4e-3
            assert abs(pdmp_survival(0.85, e0_test, e_star_t, lam_test, sigma_t) - float(np.mean(e_mc > 0.85))) < 5e-3
    print("\n[1B] Sign-preserving full-reset PDMP density, 2F1 moments, kappa=1/2 & kappa=1 laws, & MC verified!")

    # Continuous-drift effective-seed lemma: de/dt = sigma*e*(1 - e^2/e*^2) + h*(1 - e^2) from e(0)=0
    # matches unbiased Bernoulli arrival time t(e_th) from e0_eff = h/sigma to O(h/(sigma*e*))
    print("\n[1B-Drift] Continuous-drift equivalence lemma (e(0)=0, e*=1, sigma=1, e_th=0.90):")
    for h_val in [5e-18, 1e-17, 1e-12, 1e-8, 1e-5]:
        s_max = min(1e4, 0.1 * 0.90 / h_val)
        t1, _ = integrate.quad(
            lambda s: 1.0 / (s * (1.0 - (h_val * s) ** 2) + (1.0 - (h_val * s) ** 2)), 0.0, s_max, epsrel=1e-12
        )
        t2, _ = integrate.quad(
            lambda e: 1.0 / (e * (1.0 - e**2) + h_val * (1.0 - e**2)), h_val * s_max, 0.90, epsrel=1e-12
        )
        t_exact = t1 + t2
        t_bern = 0.5 * math.log((0.90**2 * (1.0 - h_val**2)) / (h_val**2 * (1.0 - 0.90**2)))
        assert abs(t_exact - t_bern) < 5.0 * h_val + 1e-11
        print(f"  h/sigma={h_val:.1e}: t_exact(0->0.9)={t_exact:.6f}, t_Bernoulli(e0_eff=h/sigma)={t_bern:.6f}, diff={t_exact - t_bern:+.2e}")

    # Table 1B: STRICTLY SEPARATED measured product seeds (two-stage) vs derived continuous-drift seeds
    print("\nTable 1B-I (Two-stage measured product/seed excesses e0, unbiased amplifier h=0, e*=1, e_th=0.90):")
    measured_seeds = [
        ("UV CPL D-Leu (e0=0.0198, Flores 1977)", 0.0198),
        ("UV CPL L-Leu (e0=0.0250, Flores 1977)", 0.0250),
        ("Magnetite-RAO mean (e0=0.35, Ozturk 2023)", 0.35),
        ("Magnetite-RAO peak (e0=0.60, Ozturk 2023)", 0.60),
    ]
    for name, e0_val in measured_seeds:
        t_amp_90 = 0.5 * math.log((0.90**2 * (1.0 - e0_val**2)) / (e0_val**2 * (1.0 - 0.90**2)))
        cols = []
        for lam_sig in [0.2, 0.5, 1.0, 2.0]:
            ps = pdmp_survival(0.90, e0_val, 1.0, lam_sig, 1.0)
            me = pdmp_moment_quad(1, e0_val, 1.0, lam_sig, 1.0)
            cols.append(f"lam/s={lam_sig:.1f}: P={ps:.3e}, <e>={me:.4f}")
        print(f"  {name:42s} | sig*t_90={t_amp_90:5.2f} | " + " | ".join(cols))

    print("\nTable 1B-II (Hypothetical/derived continuous-drift effective seed e0_eff = h/sigma, N->inf limit):")
    derived_seeds = [
        ("Derived PVED-scale (e0_eff=5e-18)", 5e-18),
        ("Illustrative ultra-weak (e0_eff=1e-17)", 1e-17),
        ("Illustrative ultra-weak (e0_eff=1e-15)", 1e-15),
    ]
    for name, e0_val in derived_seeds:
        t_amp_90 = 0.5 * math.log((0.90**2 * (1.0 - e0_val**2)) / (e0_val**2 * (1.0 - 0.90**2)))
        cols = []
        for lam_sig in [0.2, 0.5, 1.0, 2.0]:
            ps = pdmp_survival(0.90, e0_val, 1.0, lam_sig, 1.0)
            me = pdmp_moment_quad(1, e0_val, 1.0, lam_sig, 1.0)
            cols.append(f"lam/s={lam_sig:.1f}: P={ps:.3e}, <e>={me:.3e}")
        print(f"  {name:42s} | sig*t_90={t_amp_90:5.2f} | " + " | ".join(cols))

    # Verify asymptotic power-law prefactor & critical arccosh formula at e0_eff=5e-18 and 1e-17
    for e_chk in [5e-18, 1e-17]:
        kappa_a = 0.1
        asymp_m1 = (e_chk) ** (2.0 * kappa_a) * special.gamma(1.0 + kappa_a) * special.gamma(0.5 - kappa_a) / math.sqrt(math.pi)
        exact_m1 = pdmp_moment_quad(1, e_chk, 1.0, 0.2, 1.0)
        assert abs(asymp_m1 - exact_m1) / exact_m1 < 1e-10
        crit_v = (e_chk / math.sqrt(1.0 - e_chk**2)) * math.acosh(1.0 / e_chk)
        quad_v = pdmp_moment_quad(1, e_chk, 1.0, 1.0, 1.0)
        assert abs(crit_v - quad_v) / quad_v < 1e-10
        print(f"  Asymptotic/critical check (e0={e_chk:.0e}): lam/s=0.2 -> {exact_m1:.6e}; lam/s=1.0 -> {quad_v:.6e}")

    # ------------------------------------------------------------------
    # 1C: Sign-preserving partial resets e -> (1 - rho)*e (Lambert-W 3-phase diagram)
    # ------------------------------------------------------------------
    def alpha_lambertw(lam: float, sigma: float, rho: float) -> float:
        a = (lam / sigma) * math.log(1.0 / (1.0 - rho))
        if a >= 1.0:
            return 0.0
        w_m1 = float(np.real(special.lambertw(-a * math.exp(-a), k=-1)))
        return (-w_m1 - a) / math.log(1.0 / (1.0 - rho))

    for rho_scan in np.linspace(0.05, 0.95, 19):
        assert (1.0 - rho_scan) / rho_scan < 1.0 / math.log(1.0 / (1.0 - rho_scan))

    rho = 0.5
    sigma = 1.0
    e_star = 1.0
    lam_c1 = sigma * (1.0 - rho) / rho
    lam_c2 = sigma / math.log(1.0 / (1.0 - rho))
    rho_mode_cross = 1.0 - math.exp(-0.5)
    print(
        f"\n[1C] Sign-preserving partial resets (rho={rho}, sigma={sigma}): "
        f"lam_c1={lam_c1:.4f}, lam_c2={lam_c2:.4f}, rho_*=1-e^(-1/2)={rho_mode_cross:.5f}"
    )

    for label, lam_val in [("Phase I (lam=0.5)", 0.5), ("Phase II (lam=1.2)", 1.2), ("Phase III (lam=1.8)", 1.8)]:
        a_w = alpha_lambertw(lam_val, sigma, rho)
        if a_w > 0.0:
            assert abs(sigma * a_w - lam_val * ((1.0 - rho) ** (-a_w) - 1.0)) < 1e-12
        M = 80000
        e_arr = np.full(M, 0.5)
        for _ in range(300):
            taus = rng.exponential(1.0 / lam_val, size=M)
            e_arr = e_arr * e_star / np.sqrt(e_arr**2 + (e_star**2 - e_arr**2) * np.exp(-2.0 * sigma * taus))
            e_arr = np.maximum((1.0 - rho) * e_arr, 1e-300)
        taus = rng.exponential(1.0 / lam_val, size=M)
        e_obs = e_arr * e_star / np.sqrt(e_arr**2 + (e_star**2 - e_arr**2) * np.exp(-2.0 * sigma * taus))
        mean_e = float(np.mean(e_obs))
        p_gt05 = float(np.mean(e_obs > 0.5))
        p_lt001 = float(np.mean(e_obs < 0.01))
        info = f"  {label}: alpha*_W={a_w:.4f}, <e>={mean_e:.4f}, P(e>0.5)={p_gt05:.4f}, P(e<0.01)={p_lt001:.4f}"
        if 0.0 < a_w < 1.0:
            f1 = float(np.mean(e_obs < 0.005))
            f2 = float(np.mean(e_obs < 0.02))
            emp_a = math.log(f2 / f1) / math.log(4.0)
            info += f", emp_alpha={emp_a:.4f}"
            assert abs(emp_a - a_w) < 0.03
        elif lam_val > lam_c2:
            assert mean_e < 1e-3 and p_lt001 > 0.999
        else:
            assert p_lt001 < 1e-3 and mean_e > 0.70
        print(info)

    # ------------------------------------------------------------------
    # 1D: Microscopic Demographic Noise — Exact 2D Discrete CME, Gillespie SSA,
    #     Nonlinear FP Quadrature, & Weak-Bias Saddle-Point Breakdown
    # ------------------------------------------------------------------
    k0A_s, kaA_s, kd_s, kI_s, kr_s, kq_s = 0.02, 2.0, 0.2, 2.4, 0.04, 1.0
    Aq0 = 0.5 * kI_s + kq_s
    Bq0 = kaA_s - kd_s
    C_rac = (Bq0 + math.sqrt(Bq0**2 + 8.0 * Aq0 * k0A_s)) / (2.0 * Aq0)
    Gamma_I = 0.5 * kI_s * C_rac
    Gamma_d = 2.0 * kr_s + 2.0 * k0A_s / C_rac
    sigma_s = Gamma_I - Gamma_d
    Gamma_fluct = 2.0 * kr_s + k0A_s / C_rac + 0.5 * (kaA_s + kd_s + kq_s * C_rac)
    e_star_s = math.sqrt(1.0 - Gamma_d / Gamma_I)
    phi_kin = kaA_s / math.sqrt(sigma_s * Gamma_fluct)  # exact conversion: g_tilde = phi_kin * g_a

    def exact_cme_splitting(ga_val: float, N_init: int, e_hit: float = 0.65, N_cap: int | None = None) -> float:
        """Exact backward-Kolmogorov linear system for the 2D discrete 9-channel CME on (ND, NL)."""
        Omega_val = N_init / C_rac
        if N_cap is None:
            N_cap = max(100, int(6 * N_init))
        idx_map = {}
        states = []
        for nd in range(N_cap + 1):
            for nl in range(N_cap + 1 - nd):
                n = nd + nl
                if n > 0:
                    e = (nd - nl) / n
                    if e >= e_hit - 1e-12 or e <= -e_hit + 1e-12:
                        continue
                idx_map[(nd, nl)] = len(states)
                states.append((nd, nl))
        M_st = len(states)
        rows, cols, vals = [], [], []
        rhs = np.zeros(M_st, dtype=np.float64)
        for i, (nd, nl) in enumerate(states):
            n = nd + nl
            r1 = Omega_val * k0A_s
            r2 = Omega_val * k0A_s
            r3 = kaA_s * (1.0 + ga_val) * nd
            r4 = kaA_s * (1.0 - ga_val) * nl
            r5 = (kI_s / Omega_val) * nd * nl
            r6 = kr_s * nd
            r7 = kr_s * nl
            r8 = (kd_s + (kq_s / Omega_val) * n) * nd
            r9 = (kd_s + (kq_s / Omega_val) * n) * nl
            trans = [
                (r1 + r3, nd + 1, nl),
                (r2 + r4, nd, nl + 1),
                (r5, nd - 1, nl - 1),
                (r6, nd - 1, nl + 1),
                (r7, nd + 1, nl - 1),
                (r8, nd - 1, nl),
                (r9, nd, nl - 1),
            ]
            diag = 0.0
            for rate, nnd, nnl in trans:
                if rate <= 0.0 or nnd < 0 or nnl < 0 or nnd + nnl > N_cap:
                    continue
                nn = nnd + nnl
                if nn > 0:
                    ee = (nnd - nnl) / nn
                    if ee >= e_hit - 1e-12:
                        diag += rate
                        rhs[i] -= rate
                        continue
                    if ee <= -e_hit + 1e-12:
                        diag += rate
                        continue
                diag += rate
                rows.append(i)
                cols.append(idx_map[(nnd, nnl)])
                vals.append(rate)
            rows.append(i)
            cols.append(i)
            vals.append(-diag)
        A_sp = sparse.csc_matrix((vals, (rows, cols)), shape=(M_st, M_st))
        sol = spsolve(A_sp, rhs)
        return float(sol[idx_map[(N_init // 2, N_init // 2)]])

    def vectorized_gillespie_sign_prob(ga_val: float, N_init: int, Omega_val: float, M: int = 4000, e_hit: float = 0.65) -> float:
        ND = np.full(M, N_init // 2, dtype=np.int64)
        NL = np.full(M, N_init // 2, dtype=np.int64)
        active = np.ones(M, dtype=bool)
        wins = np.zeros(M, dtype=bool)
        while np.any(active):
            idx = np.nonzero(active)[0]
            nd = ND[idx]
            nl = NL[idx]
            n = nd + nl
            r1 = np.full(len(idx), Omega_val * k0A_s, dtype=np.float64)
            r2 = r1
            r3 = kaA_s * (1.0 + ga_val) * nd
            r4 = kaA_s * (1.0 - ga_val) * nl
            r5 = (kI_s / Omega_val) * nd * nl
            r6 = kr_s * nd
            r7 = kr_s * nl
            r8 = (kd_s + (kq_s / Omega_val) * n) * nd
            r9 = (kd_s + (kq_s / Omega_val) * n) * nl
            R = r1 + r2 + r3 + r4 + r5 + r6 + r7 + r8 + r9
            u = rng.random(len(idx)) * R
            c1 = r1
            c2 = c1 + r2
            c3 = c2 + r3
            c4 = c3 + r4
            c5 = c4 + r5
            c6 = c5 + r6
            c7 = c6 + r7
            c8 = c7 + r8
            m1 = u < c1
            m2 = (~m1) & (u < c2)
            m3 = (u >= c2) & (u < c3)
            m4 = (u >= c3) & (u < c4)
            m5 = (u >= c4) & (u < c5)
            m6 = (u >= c5) & (u < c6)
            m7 = (u >= c6) & (u < c7)
            m8 = (u >= c7) & (u < c8)
            m9 = u >= c8
            nd_new = nd + m1.astype(np.int64) + m3 - m5 - m6 + m7 - m8
            nl_new = nl + m2.astype(np.int64) + m4 - m5 + m6 - m7 - m9
            ND[idx] = nd_new
            NL[idx] = nl_new
            n_new = nd_new + nl_new
            e_new = np.where(n_new > 0, (nd_new - nl_new) / np.maximum(n_new, 1), 0.0)
            hit_pos = e_new >= e_hit - 1e-12
            hit_neg = e_new <= -e_hit + 1e-12
            wins[idx[hit_pos]] = True
            active[idx[hit_pos | hit_neg]] = False
        return float(np.mean(wins))

    def fp_sign_prob_quad(ga_val: float, N_init: int, e_hit: float = 0.65) -> float:
        Omega_val = N_init / C_rac
        xs = np.linspace(-e_hit, e_hit, 2001)
        dx = xs[1] - xs[0]
        vd = np.empty_like(xs)
        for i, e in enumerate(xs):
            Aq = 0.5 * kI_s * (1.0 - e**2) + kq_s
            Bq = kaA_s - kd_s + kaA_s * ga_val * e
            Ce = (Bq + math.sqrt(Bq**2 + 8.0 * Aq * k0A_s)) / (2.0 * Aq)
            Ne = Omega_val * Ce
            v = 0.5 * kI_s * Ce * e * (1.0 - e**2) - (2.0 * kr_s + 2.0 * k0A_s / Ce) * e + kaA_s * ga_val * (1.0 - e**2)
            D = (
                2.0 * kr_s
                + (k0A_s / Ce) * (1.0 + e**2)
                + 0.5 * (kaA_s * (1.0 - ga_val * e) + kd_s + kq_s * Ce + kI_s * Ce * e**2) * (1.0 - e**2)
            ) / Ne
            vd[i] = v / D
        mid = 1000
        Phi = np.zeros_like(xs)
        Phi[mid + 1 :] = -np.cumsum(0.5 * (vd[mid:-1] + vd[mid + 1 :]) * dx)
        Phi[:mid] = np.cumsum(0.5 * (vd[mid:0:-1] + vd[mid - 1 :: -1]) * dx)[::-1]
        Phi -= np.max(Phi)
        psi = np.exp(Phi)
        return float(np.trapezoid(psi[: mid + 1], xs[: mid + 1]) / np.trapezoid(psi, xs))

    def fp_sign_prob_erf(g_tilde_val: float, N_init: int) -> float:
        return float(0.5 * (1.0 + special.erf(g_tilde_val * math.sqrt(N_init / 2.0))))

    # Weak-to-moderate bias check at N0 = 168 (Omega = 200.04)
    N0_large = 168
    Omega_large = N0_large / C_rac
    print(
        f"\n[1D] Weak-bias verification (N0={N0_large}, C_rac={C_rac:.6f}, sigma={sigma_s:.4f}, "
        f"Gamma_fluct={Gamma_fluct:.4f}, Phi_kin={phi_kin:.6f}, e*={e_star_s:.4f}):"
    )
    for ga_val in [0.00, 0.02, 0.04, 0.08]:
        gt_val = phi_kin * ga_val
        p_gill = vectorized_gillespie_sign_prob(ga_val, N0_large, Omega_large, M=5000, e_hit=0.65)
        p_fp = fp_sign_prob_quad(ga_val, N0_large, e_hit=0.65)
        p_erf = fp_sign_prob_erf(gt_val, N0_large)
        print(
            f"  ga={ga_val:.2f} (g_tilde={gt_val:.4f}): Gillespie={p_gill:.4f} | FP-quad={p_fp:.4f} | Saddle-erf={p_erf:.4f}"
        )
        assert abs(p_gill - p_fp) < 0.022
        assert abs(p_fp - p_erf) < 0.003

    # Deterministic saddle-node threshold where negative branch disappears
    def min_drift_neg(ga_val: float) -> float:
        def drift(e: float) -> float:
            Aq = 0.5 * kI_s * (1.0 - e**2) + kq_s
            Bq = kaA_s - kd_s + kaA_s * ga_val * e
            Ce = (Bq + math.sqrt(Bq**2 + 8.0 * Aq * k0A_s)) / (2.0 * Aq)
            return 0.5 * kI_s * Ce * e * (1.0 - e**2) - (2.0 * kr_s + 2.0 * k0A_s / Ce) * e + kaA_s * ga_val * (1.0 - e**2)

        res = optimize.minimize_scalar(drift, bounds=(-0.999, 0.0), method="bounded", options={"xatol": 1e-12})
        return float(res.fun)

    ga_sn = float(optimize.brentq(min_drift_neg, 0.05, 0.50))
    gt_sn = phi_kin * ga_sn
    print(f"\n[1D-SN] Saddle-node disappearance of negative branch: ga_SN={ga_sn:.5f} (g_tilde_SN={gt_sn:.5f})")

    # Point 2: EXACT 2D CME solve at properly converted g_tilde = 0.60 (ga = 0.358642)
    gt_strong = 0.60
    ga_strong = gt_strong / phi_kin
    print(f"\n[1D-ExactCME] Corrected discrete check at g_tilde={gt_strong:.2f} (ga={ga_strong:.6f}, h/sigma={kaA_s*ga_strong/sigma_s:.4f}):")
    for eh in [0.65, 0.80, 0.90]:
        line_parts = []
        n_first_99 = None
        for n_test in [14, 16, 18, 20, 22, 24]:
            p_cme = exact_cme_splitting(ga_strong, n_test, e_hit=eh, N_cap=max(100, 5 * n_test))
            if n_test in (16, 20, 22, 24) and eh == 0.65:
                p_cme_hi = exact_cme_splitting(ga_strong, n_test, e_hit=eh, N_cap=max(140, 7 * n_test))
                assert abs(p_cme - p_cme_hi) < 1e-12
            if n_first_99 is None and p_cme >= 0.99:
                n_first_99 = (n_test, p_cme)
            line_parts.append(f"N0={n_test}:{p_cme:.5f}")
        print(f"  e_hit={eh:.2f} | " + " | ".join(line_parts) + f"  => N_c^CME(99%)={n_first_99[0]} (P+={n_first_99[1]:.5f})")
        if eh == 0.65:
            assert n_first_99[0] == 24
        elif eh == 0.80:
            assert n_first_99[0] == 22
        elif eh == 0.90:
            assert n_first_99[0] == 20

    # Cross-check exact CME against high-precision Gillespie SSA at N0=16 & N0=24 (e_hit=0.65, g_tilde=0.60)
    p_cme_16 = exact_cme_splitting(ga_strong, 16, e_hit=0.65, N_cap=110)
    p_fp_16 = fp_sign_prob_quad(ga_strong, 16, e_hit=0.65)
    p_erf_16 = fp_sign_prob_erf(gt_strong, 16)
    p_gill_16 = vectorized_gillespie_sign_prob(ga_strong, 16, 16.0 / C_rac, M=20000, e_hit=0.65)
    p_cme_24 = exact_cme_splitting(ga_strong, 24, e_hit=0.65, N_cap=130)
    p_fp_24 = fp_sign_prob_quad(ga_strong, 24, e_hit=0.65)
    p_gill_24 = vectorized_gillespie_sign_prob(ga_strong, 24, 24.0 / C_rac, M=20000, e_hit=0.65)
    assert abs(p_cme_16 - 0.962441) < 1e-5
    assert abs(p_gill_16 - p_cme_16) < 0.005
    assert abs(p_cme_24 - 0.990486) < 1e-5
    assert abs(p_gill_24 - p_cme_24) < 0.004
    print(
        f"  At g_tilde=0.60, e_hit=0.65: N0=16 => CME={p_cme_16:.6f}, Gillespie(20k)={p_gill_16:.4f}, "
        f"FP-quad={p_fp_16:.6f}, Saddle-erf={p_erf_16:.6f}"
    )
    print(
        f"                               N0=24 => CME={p_cme_24:.6f}, Gillespie(20k)={p_gill_24:.4f}, "
        f"FP-quad={p_fp_24:.6f}"
    )

    # Diagnostic reproduction of previous verify.py bug (ga=0.60 => g_tilde=1.0038)
    p_cme_bug = exact_cme_splitting(0.60, 16, e_hit=0.65, N_cap=110)
    print(f"  [Prev-bug diagnostic] ga=0.60 => g_tilde={0.60*phi_kin:.4f}, N0=16 exact CME P+(0)={p_cme_bug:.6f}")

    # Crossover table: weak-bias Saddle-erf vs Nonlinear FP-quad vs Exact 2D CME (e_hit=0.65)
    z99 = float(special.erfinv(0.98))
    pref_99 = 2.0 * z99**2
    print(f"\nTable 1D-I: Weak-bias Saddle-erf N_c = {pref_99:.4f}/g_tilde^2 vs Nonlinear FP vs Exact 2D CME (e_hit=0.65):")
    for gt_v in [0.15, 0.20, 0.30, 0.40, 0.60]:
        ga_v = gt_v / phi_kin
        Nc_erf = pref_99 / (gt_v**2)
        N_fp = next(n for n in range(2, 400, 2) if fp_sign_prob_quad(ga_v, n, 0.65) >= 0.99)
        if gt_v >= 0.30:
            N_cme = next(
                (n, exact_cme_splitting(ga_v, n, 0.65, N_cap=max(100, 4 * n)))
                for n in range(max(2, N_fp - 4), N_fp + 20, 2)
                if exact_cme_splitting(ga_v, n, 0.65, N_cap=max(100, 4 * n)) >= 0.99
            )
            print(
                f"  g_tilde={gt_v:.2f} (ga={ga_v:.4f}) | Nc_erf={Nc_erf:6.2f} | N_FP={N_fp:3d} "
                f"| N_CME={N_cme[0]:2d} (P+={N_cme[1]:.5f})"
            )
        else:
            print(f"  g_tilde={gt_v:.2f} (ga={ga_v:.4f}) | Nc_erf={Nc_erf:6.2f} | N_FP={N_fp:3d}")

    print(f"\nTable 1D-II: Hypothetical/illustrative dimensionless rate-bias benchmarks (weak-bias N_c^erf = {pref_99:.4f}/g_tilde^2):")
    for label, gt_v, note in [
        ("Hypothetical ultra-weak (g_tilde=1e-17)", 1e-17, "weak-bias asymptotic"),
        ("Hypothetical ultra-weak (g_tilde=1e-15)", 1e-15, "weak-bias asymptotic"),
        ("Hypothetical weak (g_tilde=1e-2)", 1e-2, "weak-bias asymptotic"),
        ("Hypothetical moderate (g_tilde=0.10)", 0.10, "weak-bias asymptotic"),
        ("Hypothetical moderate-strong (g_tilde=0.30)", 0.30, "asymptotic=60.13; exact CME N0=64"),
        ("Hypothetical strong (g_tilde=0.60)", 0.60, "asymptotic=15.03; exact CME N0=20-24"),
    ]:
        Nc = pref_99 / (gt_v**2)
        print(f"  {label:44s}: N_c^erf >= {Nc:.3e}  [{note}]")

    print("\n[1D-Map] Model-dependent kinetic-to-g_tilde mapping (g_tilde = Phi_kin * g_elem):")
    for dE_kT in [1e-17, 1e-15]:
        g_pved = 0.5 * dE_kT
        print(f"  PVED (dE_PV^ddagger/kT={dE_kT:.0e}): g_elem={g_pved:.1e} => N_c >= {pref_99 / g_pved**2:.3e} / Phi_kin^2")
    for lbl_cpl, key_cpl in [
        ("l-CPL Leu", "l-CPL -> L-Leu (75% photolysis)"),
        ("r-CPL Leu", "r-CPL -> D-Leu (59% photolysis)"),
    ]:
        g_ph_v, g_cd_v = cpl_inverted[key_cpl]
        print(f"  UV CPL {lbl_cpl} (|g_CD|={g_cd_v:.4f}): g_ph={g_ph_v:.5f} => N_c >= {pref_99 / g_ph_v**2:.3e} / Phi_ph^2")
    kBT_meV = 8.617333262e-2 * 298.15
    g_ciss_lo = math.tanh(0.1 / (2.0 * kBT_meV))
    g_ciss_hi = math.tanh(150.0 / (2.0 * kBT_meV))
    print(
        f"  CISS interfacial Arrhenius (298.15 K, kBT={kBT_meV:.2f} meV, dE in [0.1, 150] meV): "
        f"tanh(dE/2kBT) in [{g_ciss_lo:.4f}, {g_ciss_hi:.4f}]; P_eff and Phi_kin unmeasured in Frank kinetics"
    )

    # ------------------------------------------------------------------
    # 1E: NEW — Sign-Flipping Full-Reset PDMP & Multi-Reset Reversal Criterion
    # ------------------------------------------------------------------
    e0_sf, lam_sf, sig_sf = 0.35, 1.0, 1.0
    kap_sf = lam_sf / (2.0 * sig_sf)
    mean_abs_sf = e0_sf * float(special.hyp2f1(0.5, 1.0, kap_sf + 1.0, 1.0 - e0_sf**2))
    print(f"\n[1E] Sign-flipping full-reset PDMP (e0={e0_sf}, lam={lam_sf}, sigma={sig_sf}, <|e|>_ss={mean_abs_sf:.5f}):")
    T_win = 5.0
    for p_plus in [0.50, 0.80, 0.95, 0.99]:
        n_res = 100000
        taus_sf = rng.exponential(1.0 / lam_sf, size=n_res)
        signs_sf = np.where(rng.random(n_res) < p_plus, 1.0, -1.0)
        mags_sf = e0_sf / np.sqrt(e0_sf**2 + (1.0 - e0_sf**2) * np.exp(-2.0 * sig_sf * taus_sf))
        e_sf = signs_sf * mags_sf
        flips_sf = int(np.sum(signs_sf[1:] != signs_sf[:-1]))
        gr_mc = flips_sf / float(np.sum(taus_sf))
        gr_th = 2.0 * lam_sf * p_plus * (1.0 - p_plus)
        m_mc = float(np.mean(e_sf))
        m_th = (2.0 * p_plus - 1.0) * mean_abs_sf
        n_ev = rng.poisson(lam_sf * T_win, size=40000)
        n_neg = rng.binomial(n_ev, 1.0 - p_plus)
        pnr_mc = float(np.mean(n_neg == 0))
        pnr_th = math.exp(-lam_sf * (1.0 - p_plus) * T_win)
        assert abs(gr_mc - gr_th) < 0.01
        assert abs(m_mc - m_th) < 0.01
        assert abs(pnr_mc - pnr_th) < 0.01
        print(
            f"  p+={p_plus:.2f}: Gamma_rev MC={gr_mc:.4f} (Th={gr_th:.4f}) | "
            f"<e>_ss MC={m_mc:+.4f} (Th={m_th:+.4f}) | P_no_rev(T={T_win:.0f}) MC={pnr_mc:.4f} (Th={pnr_th:.4f})"
        )

    # Multi-reset locking upgrade factor N_c^lock(lam*T, delta=0.01) / N_c(1, delta=0.01)
    delta_lock = 0.01
    c_single = 2.0 * float(special.erfcinv(2.0 * delta_lock)) ** 2
    print(f"  Multi-reset zero-reversal prefactor 2*[erfc^-1(2*delta/(lam*T))]^2 (delta={delta_lock}, single={c_single:.4f}):")
    for M_res in [1, 10, 100, 10000, 1000000]:
        c_M = 2.0 * float(special.erfcinv(2.0 * delta_lock / M_res)) ** 2
        print(f"    lam*T={M_res:7d}: prefactor={c_M:7.4f} ({c_M/c_single:.2f}x single-event N_c)")


def run_theorem_2() -> None:
    section("THEOREM 2: Non-Equilibrium Hydrolysis Proofreading & Chiral Transfer Law")

    s1 = 13.0 / 7.0  # Singh et al. / Powner (2025 Nature): purine nucleosides ~0.3 d.e. => s1 = 13/7
    s2 = 170.0       # Kim, Todisco, Radakovic & Szostak (2025 JACS): D-RNA / L-Lys
    k1m, k2m = 1.0, 1.0
    k1p, k2p = s1 * k1m, s2 * k2m

    for eta in [0.05, 0.25, 0.50, 0.75, 0.90, 0.999]:
        kh = k2p * (1.0 - eta) / eta
        for A_tot in [1e-4, 1.0, 1e3]:
            for eA in [-0.4, 0.0, 0.3]:
                L_c = 0.5 * (1.0 + eA) * A_tot
                D_c = 0.5 * (1.0 - eA) * A_tot
                aL = k1p * L_c / (k2p + kh)
                aD = k1m * D_c / (k2m + kh)
                RD_free = 1.0 / (1.0 + aL + aD)
                RD_L, RD_D = aL * RD_free, aD * RD_free
                JL, JD = k2p * RD_L, k2m * RD_D
                S_num = (JL / L_c) / (JD / D_c)
                S_exact = s1 * (s2 * (1.0 - eta) + eta)
                assert abs(S_num - S_exact) / S_exact < 1e-12
                waste_num = (kh * RD_L) / (k2p * RD_L)
                waste_exact = (1.0 - eta) / eta
                waste_from_S = (S_exact / s1 - 1.0) / (s2 - S_exact / s1)
                assert abs(waste_num - waste_exact) < 1e-12
                assert abs(waste_num - waste_from_S) < 1e-11
                if eA == 0.0:
                    rho_trap = RD_D / RD_L
                    assert abs(S_exact * rho_trap - s2) < 1e-11

    for sh in [0.7, 1.0, 1.6]:
        for phi_h in [0.0, 0.5, 1.0]:
            for K1 in [0.5, 1.0, 2.0]:
                eta_tot = 0.4
                k_disc_p = k2p * (1.0 - eta_tot) / eta_tot
                khp = phi_h * k_disc_p
                km1p = (1.0 - phi_h) * k_disc_p
                khm = sh * khp
                km1m = (K1 / s1) * km1p
                S_num = (k1p * k2p / (k2p + khp + km1p)) / (k1m * k2m / (k2m + khm + km1m))
                S_gen = s1 * eta_tot + s2 * (1.0 - eta_tot) * (phi_h * s1 * sh + (1.0 - phi_h) * K1)
                assert abs(S_num - S_gen) / S_gen < 1e-12
                rho_trap_gen = (k1m / (k2m + khm + km1m)) / (k1p / (k2p + khp + km1p))
                assert abs(S_num * rho_trap_gen - s2) < 1e-11

    eta = 0.5
    kh = k2p * (1.0 - eta) / eta
    S_eff = s1 * (s2 * (1.0 - eta) + eta)
    Sigma = (S_eff - 1.0) / (S_eff + 1.0)
    for eR in [-0.6, 0.0, 0.6, 1.0]:
        for eA in [-0.5, 0.0, 0.4]:
            for beta in [0.0, 0.2, 1.5]:
                RD, RL = 0.5 * (1.0 + eR), 0.5 * (1.0 - eR)
                L_c, D_c = 0.5 * (1.0 + eA), 0.5 * (1.0 - eA)
                r_p = k1p * k2p / (k2p + kh)
                r_m = k1m * k2m / (k2m + kh)
                kbg = beta * 0.5 * (r_p + r_m)
                JL = L_c * (RD * r_p + RL * r_m + kbg)
                JD = D_c * (RD * r_m + RL * r_p + kbg)
                eP_num = (JL - JD) / (JL + JD)
                Sigma_net = Sigma / (1.0 + beta)
                eP_exact = (eA + Sigma_net * eR) / (1.0 + Sigma_net * eR * eA)
                assert abs(eP_num - eP_exact) < 1e-13

    a_p = k1p / (k2p + kh)
    a_m = k1m / (k2m + kh)
    for A_tot in [1e-4, 1e3]:
        L_c, D_c = 0.5 * A_tot, 0.5 * A_tot
        ZD = 1.0 + a_p * L_c + a_m * D_c
        ZL = 1.0 + a_m * L_c + a_p * D_c
        assert abs(ZD - ZL) < 1e-12

    print("[2] Proofreading law, reversible-Step-1 + sh generalization, saturation invariance,")
    print("    trapping invariant S_eff*rho_trap=s2, waste cost W, and hyperbolic map PASSED!")

    print("\nTable 2A: Two-stage hydrolysis proofreading on 2004-2025 experimental benchmarks (eR=1, eA=0, sh=1):")
    s1_pyr_nuc = 21.0 / 19.0
    s1_pur_oli = 11.0 / 9.0
    s1_chi = 1.5
    s1_pur_nuc = 13.0 / 7.0
    pairs = [
        ("Powner 2025 (pyr nuc, s1=21/19) + Su-Sutherland 2024 (s2=1)", s1_pyr_nuc, 1.0),
        ("Powner 2025 (pur nuc, s1=13/7) + Su-Sutherland 2024 (s2=1)", s1_pur_nuc, 1.0),
        ("Powner 2025 (pyr nuc, s1=21/19) + Kim-Szostak 2025 (s2=170)", s1_pyr_nuc, 170.0),
        ("Powner 2025 (pur oligo, s1=11/9) + Kim-Szostak 2025 (s2=170)", s1_pur_oli, 170.0),
        ("Powner 2025 (chimeric, s1=3/2) + Kim-Szostak 2025 (s2=170)", s1_chi, 170.0),
        ("Powner 2025 (pur nuc, s1=13/7) + Kim-Szostak 2025 (s2=170)", s1_pur_nuc, 170.0),
        ("Tamura-Schimmel 2004 (s1=4) + Kim-Szostak 2025 (s2=170)", 4.0, 170.0),
        ("Roberts-Sutherland 2022 (s1=12) + Kim-Szostak 2025 (s2=170)", 12.0, 170.0),
    ]
    for name, s1_v, s2_v in pairs:
        parts = []
        for eta_v in [1.0, 0.9, 0.5, 0.1]:
            Se = s1_v * (s2_v * (1.0 - eta_v) + eta_v)
            ee = 100.0 * (Se - 1.0) / (Se + 1.0)
            parts.append(f"eta={eta_v:.1f}: S={Se:6.1f} ({ee:5.2f}%)")
        print(f"  {name:61s} | " + " | ".join(parts))

    print("\nTable 2B: Sensitivity across Kim et al. (2025) experimental hydrolysis ratio sh in [0.7, 1.6] (eta=0.5, s2=170):")
    for label, s1_v in [
        ("Powner pyr nuc (21/19)", s1_pyr_nuc),
        ("Powner pur oligo (11/9)", s1_pur_oli),
        ("Powner pur nuc (13/7)", s1_pur_nuc),
    ]:
        parts = []
        for sh_v in [0.7, 1.0, 1.6]:
            Se = s1_v * (170.0 * sh_v * 0.5 + 0.5)
            ee = 100.0 * (Se - 1.0) / (Se + 1.0)
            parts.append(f"sh={sh_v:.1f}: S={Se:5.1f} ({ee:5.2f}%)")
        print(f"  {label:24s} | " + " | ".join(parts))

    rho_no_hyd = 170.0 / s1_pur_nuc
    frac_trapped_no_hyd = rho_no_hyd / (1.0 + rho_no_hyd)
    rho_eta05 = 170.0 / (s1_pur_nuc * (170.0 * 0.5 + 0.5))
    frac_trapped_eta05 = rho_eta05 / (1.0 + rho_eta05)
    print(
        f"\n  Template poisoning rescue (s1=13/7, s2=170, racemic bath): "
        f"eta->1: rho_trap={rho_no_hyd:.2f} ({100*frac_trapped_no_hyd:.2f}% trapped); "
        f"eta=0.5: rho_trap={rho_eta05:.4f} ({100*frac_trapped_eta05:.2f}% trapped, {rho_no_hyd/rho_eta05:.1f}x reduction)"
    )


def run_theorem_3() -> None:
    section("THEOREM 3: Peptide Chiral Error Catastrophe & Arrhenius Temperature Window")

    def peptide_transfer(S: float, L: int, chi: float = 1.0, theta: float = 0.0, gamma_term: float = 0.0):
        pL = S / (S + 1.0)
        pD = 1.0 / (S + 1.0)
        q = (1.0 - theta) / chi
        dL = pL + pD / chi + gamma_term
        dD = pD + pL / chi + gamma_term
        M = np.array([[pL / dL, q * pL / dD], [q * pD / dL, pD / dD]], dtype=np.float64)
        v1 = np.array([pL, pD], dtype=np.float64)
        vL = np.linalg.matrix_power(M, L - 1) @ v1
        Y_tot = float(np.sum(vL))
        Y_allL = float(pL * (M[0, 0] ** (L - 1)))
        Pi_allL = Y_allL / Y_tot
        Dmat = np.array([[M[0, 0], M[0, 1]], [-M[1, 0], -M[1, 1]]], dtype=np.float64)
        B = np.block([[M, Dmat], [np.zeros((2, 2)), M]])
        w1 = np.array([pL, -pD, pL, pD], dtype=np.float64)
        wL = np.linalg.matrix_power(B, L - 1) @ w1
        e_res = float(np.sum(wL[:2]) / (L * Y_tot))
        return Y_allL, Y_tot, Pi_allL, e_res

    L_bf = 8
    for S_t, chi_t, th_t in [(4.0, 1.0, 0.0), (4.0, 5.0, 0.0), (4.0, 1.0, 1.0), (4.0, 3.0, 0.5)]:
        Y_allL, Y_tot, Pi_allL, e_res = peptide_transfer(S_t, L_bf, chi_t, th_t)
        pL, pD = S_t / (S_t + 1.0), 1.0 / (S_t + 1.0)
        q = (1.0 - th_t) / chi_t
        dL, dD = pL + pD / chi_t, pD + pL / chi_t
        bf_tot = bf_ex = bf_allL = 0.0
        for mask in range(1 << L_bf):
            bits = [(mask >> k) & 1 for k in range(L_bf)]
            prob = pL if bits[0] == 1 else pD
            for k in range(1, L_bf):
                prev, cur = bits[k - 1], bits[k]
                if prev == 1 and cur == 1:
                    prob *= pL / dL
                elif prev == 1 and cur == 0:
                    prob *= q * pD / dL
                elif prev == 0 and cur == 0:
                    prob *= pD / dD
                else:
                    prob *= q * pL / dD
            bf_tot += prob
            nL = sum(bits)
            bf_ex += prob * (2 * nL - L_bf) / L_bf
            if nL == L_bf:
                bf_allL = prob
        assert abs(Y_tot - bf_tot) < 1e-13
        assert abs(Y_allL - bf_allL) < 1e-13
        assert abs(e_res - bf_ex / bf_tot) < 1e-13
        if th_t == 0.0 and chi_t > 1.0:
            _, _, _, e_long = peptide_transfer(S_t, 500, chi_t, 0.0)
            pi_L = S_t * (chi_t * S_t + 1.0) / (S_t * (chi_t * S_t + 1.0) + (chi_t + S_t))
            assert abs(e_long - (2.0 * pi_L - 1.0)) < 5e-3
        if th_t == 1.0:
            assert abs(e_res - (S_t**L_bf - 1.0) / (S_t**L_bf + 1.0)) < 1e-13
    print("[3] 2x2 transfer matrix, brute-force 2^8, isotactic S^2 limit, & cross-inhibition law PASSED!")

    print("\nTable 3A: Defect-free homochiral peptide fraction Pi_allL(L) and elongation scale L_max = 1/ln(1 + 1/(chi*S)):")
    s_powner_pur_sz = (13.0 / 7.0) * (170.0 * 0.5 + 0.5)
    s_powner_oli_sz = (11.0 / 9.0) * (170.0 * 0.5 + 0.5)
    exp_S = [
        ("Powner 2025 (pyr nuc, S=21/19)", 21.0 / 19.0),
        ("Powner 2025 (pur oligo, S=11/9)", 11.0 / 9.0),
        ("Powner 2025 (pur nuc, S=13/7)", 13.0 / 7.0),
        ("Tamura-Schimmel 2004 (S=4)", 4.0),
        ("Roberts-Sutherland 2022 (S=12)", 12.0),
        ("Powner(pur oligo)+Szostak(eta=0.5)", s_powner_oli_sz),
        ("Powner(pur nuc)+Szostak(eta=0.5)", s_powner_pur_sz),
        ("Kim-Szostak 2025 (S=170)", 170.0),
    ]
    for label, S_v in exp_S:
        Lmax_1 = 1.0 / math.log(1.0 + 1.0 / S_v)
        Lmax_5 = 1.0 / math.log(1.0 + 1.0 / (5.0 * S_v))
        _, _, p10_1, _ = peptide_transfer(S_v, 10, chi=1.0, theta=0.0)
        _, _, p20_1, _ = peptide_transfer(S_v, 20, chi=1.0, theta=0.0)
        _, _, p20_5, _ = peptide_transfer(S_v, 20, chi=5.0, theta=0.0)
        y20_t, _, p20_t, e20_t = peptide_transfer(S_v, 20, chi=1.0, theta=1.0)
        print(
            f"  {label:36s} | Lmax(chi=1)={Lmax_1:5.1f} | P(10)={100*p10_1:5.2f}% P(20)={100*p20_1:5.2f}% "
            f"| chi=5: Lmax={Lmax_5:5.1f} P(20)={100*p20_5:5.2f}% | term: Y(20)={y20_t:.2e} e(20)={100*e20_t:6.2f}%"
        )

    R_gas = 8.314462618
    Ea_asp = 33.4 * 4184.0
    Ea_asp_lo = 31.2 * 4184.0
    Ea_ala = 124.0e3
    sec_per_yr = 365.25 * 86400.0
    k_r_asp_25 = math.log(2.0) / (2.0 * 3500.0 * sec_per_yr)
    k_r_ala_25 = math.log(2.0) / (2.0 * 12000.0 * sec_per_yr)
    k_rib_100 = math.log(2.0) / (73.0 * 60.0)
    k_rib_0 = math.log(2.0) / (44.0 * sec_per_yr)
    Ea_rib = R_gas * math.log(k_rib_100 / k_rib_0) / (1.0 / 273.15 - 1.0 / 373.15)

    print(
        f"\nTable 3B: Arrhenius thermal-stability & racemization window "
        f"(Ea_rib={Ea_rib/1e3:.2f}, Ea_Asp={Ea_asp/1e3:.2f} [sens {Ea_asp_lo/1e3:.2f}], Ea_Ala={Ea_ala/1e3:.1f} kJ/mol):"
    )
    for T_C in [0.0, 25.0, 60.0, 80.0, 100.0]:
        T_K = T_C + 273.15
        k_asp = k_r_asp_25 * math.exp(-(Ea_asp / R_gas) * (1.0 / T_K - 1.0 / 298.15))
        k_asp_lo = k_r_asp_25 * math.exp(-(Ea_asp_lo / R_gas) * (1.0 / T_K - 1.0 / 298.15))
        k_ala = k_r_ala_25 * math.exp(-(Ea_ala / R_gas) * (1.0 / T_K - 1.0 / 298.15))
        k_rib = k_rib_0 * math.exp(-(Ea_rib / R_gas) * (1.0 / T_K - 1.0 / 273.15))
        t_rib_d = (math.log(2.0) / k_rib) / 86400.0
        t_asp_d = (math.log(2.0) / (2.0 * k_asp)) / 86400.0
        t_ala_d = (math.log(2.0) / (2.0 * k_ala)) / 86400.0
        t_epim30_d = (math.log(2.0) / (30.0 * k_asp)) / 86400.0
        t_epim30_lo_d = (math.log(2.0) / (30.0 * k_asp_lo)) / 86400.0
        assert abs(t_epim30_d - (2.0 / 30.0) * t_asp_d) / t_epim30_d < 1e-13
        print(
            f"  T={T_C:5.1f} C | ribose t1/2={t_rib_d:9.3g} d | free Asp t1/2={t_asp_d:9.3g} d "
            f"| free Ala t1/2={t_ala_d:9.3g} d | 30-mer Asp 1st-epim={t_epim30_d:9.3g} d (sens {t_epim30_lo_d:8.3g} d)"
        )


def run_theorem_4(rng: np.random.Generator) -> None:
    section("THEOREM 4: Coupled Two-Sector Network (4A No-Go, 4B Symbiogenesis, 4C & 4C-flip)")

    # ------------------------------------------------------------------
    # 4A: Global asymptotic stability of open-feed & racemic-inflow no-go
    # ------------------------------------------------------------------
    def open_feed_ode(t, y, GI_R, Gd_R, GI_P, Gd_P, gRP, SRP, gPR, SPR):
        eR, eP = y
        deR = GI_R * eR * (1.0 - eR**2) - Gd_R * eR + gRP * (SRP * eP - eR)
        deP = GI_P * eP * (1.0 - eP**2) - Gd_P * eP + gPR * (SPR * eR - eP)
        return [deR, deP]

    for Sigma_test in [0.999, 1.0]:
        for init in [(0.99, 0.99), (0.99, -0.99), (-0.95, -0.95)]:
            sol = integrate.solve_ivp(
                open_feed_ode,
                [0.0, 300.0],
                init,
                args=(0.95, 1.0, 0.95, 1.0, 100.0, Sigma_test, 100.0, Sigma_test),
                rtol=1e-10,
                atol=1e-12,
            )
            assert float(np.linalg.norm(sol.y[:, -1])) < 1e-4

    gRP_t, SRP_t, gPR_t, SPR_t = 10.0, 1.0, 15.0, 1.0
    GI_R_t, Gd_R_t, GI_P_t, Gd_P_t = 0.8, 1.0, 0.7, 1.0
    grid = np.linspace(-1.0, 1.0, 41)
    ER, EP = np.meshgrid(grid, grid)
    dER = GI_R_t * ER * (1.0 - ER**2) - Gd_R_t * ER + gRP_t * (SRP_t * EP - ER)
    dEP = GI_P_t * EP * (1.0 - EP**2) - Gd_P_t * EP + gPR_t * (SPR_t * ER - EP)
    dV = gPR_t * ER * dER + gRP_t * EP * dEP
    assert float(np.max(dV)) <= 1e-15
    assert float(np.max(dV[(ER != 0) | (EP != 0)])) < 0.0

    gRP_ng, SRP_ng = 1.8, 3.0 / 7.0
    gPR_ng, SPR_ng = 2.2, 11.0 / 13.0
    krR_ng, krP_ng = 0.25, 0.30
    k0R_ng, k0P_ng = 0.9, 1.1

    def racemic_inflow_res_4sp(t, y):
        DR, LR, LP, DP = y
        eR = (DR - LR) / (DR + LR)
        eP = (LP - DP) / (LP + DP)
        dDR = k0R_ng - krR_ng * (DR - LR) - gRP_ng * (1.0 - SRP_ng * eP) * DR
        dLR = k0R_ng + krR_ng * (DR - LR) - gRP_ng * (1.0 + SRP_ng * eP) * LR
        dLP = k0P_ng - krP_ng * (LP - DP) - gPR_ng * (1.0 - SPR_ng * eR) * LP
        dDP = k0P_ng + krP_ng * (LP - DP) - gPR_ng * (1.0 + SPR_ng * eR) * DP
        return [dDR, dLR, dLP, dDP]

    sol_ng = integrate.solve_ivp(racemic_inflow_res_4sp, [0.0, 80.0], [0.95, 0.05, 0.95, 0.05], rtol=1e-11, atol=1e-13)
    eR_ng_end = (sol_ng.y[0, -1] - sol_ng.y[1, -1]) / (sol_ng.y[0, -1] + sol_ng.y[1, -1])
    eP_ng_end = (sol_ng.y[2, -1] - sol_ng.y[3, -1]) / (sol_ng.y[2, -1] + sol_ng.y[3, -1])
    assert abs(eR_ng_end) < 1e-8 and abs(eP_ng_end) < 1e-8
    print("[4A] Open-feed Lyapunov no-go (up to |Sigma|=1) & racemic-inflow kinetic-resolution no-go PASSED!")

    # ------------------------------------------------------------------
    # 4B: 4-species mass-action kinetic-resolution reduction & equilibrium
    # ------------------------------------------------------------------
    gRP, SRP = 1.8, 3.0 / 7.0    # Hein-Tse-Blackmond 2011: s_RP = 2.5 => Sigma_RP = 3/7
    gPR, SPR = 2.2, 11.0 / 13.0  # Roberts-Sutherland 2022: s_PR = 12 => Sigma_PR = 11/13
    Gd_R, Gd_P = 0.5, 0.6

    def mass_action_4sp(t, y):
        DR, LR, LP, DP = y
        CR = DR + LR
        CP = LP + DP
        eR = (DR - LR) / CR
        eP = (LP - DP) / CP
        krR, krP = 0.5 * Gd_R, 0.5 * Gd_P
        muR = gRP * (1.0 - SRP * eP * eR)
        muP = gPR * (1.0 - SPR * eR * eP)
        dDR = -krR * (DR - LR) - gRP * (1.0 - SRP * eP) * DR + muR * DR
        dLR = +krR * (DR - LR) - gRP * (1.0 + SRP * eP) * LR + muR * LR
        dLP = -krP * (LP - DP) - gPR * (1.0 - SPR * eR) * LP + muP * LP
        dDP = +krP * (LP - DP) - gPR * (1.0 + SPR * eR) * DP + muP * DP
        return [dDR, dLR, dLP, dDP]

    def reduced_coop_2d(t, y):
        eR, eP = y
        deR = -Gd_R * eR + gRP * SRP * eP * (1.0 - eR**2)
        deP = -Gd_P * eP + gPR * SPR * eR * (1.0 - eP**2)
        return [deR, deP]

    y0_4 = [0.55, 0.45, 0.48, 0.52]
    y0_2 = [(y0_4[0] - y0_4[1]) / (y0_4[0] + y0_4[1]), (y0_4[2] - y0_4[3]) / (y0_4[2] + y0_4[3])]
    sol4 = integrate.solve_ivp(mass_action_4sp, [0.0, 60.0], y0_4, rtol=1e-12, atol=1e-14, dense_output=True)
    sol2 = integrate.solve_ivp(reduced_coop_2d, [0.0, 60.0], y0_2, rtol=1e-12, atol=1e-14, dense_output=True)
    ts = np.linspace(0.0, 60.0, 400)
    DR_t, LR_t, LP_t, DP_t = sol4.sol(ts)
    eR_4 = (DR_t - LR_t) / (DR_t + LR_t)
    eP_4 = (LP_t - DP_t) / (LP_t + DP_t)
    eR_2, eP_2 = sol2.sol(ts)
    assert float(np.max(np.abs(eR_4 - eR_2))) < 1e-11
    assert float(np.max(np.abs(eP_4 - eP_2))) < 1e-11

    aR = gRP * SRP / Gd_R
    aP = gPR * SPR / Gd_P
    C_coop = aR * aP
    r_star = ((aR - aP) + math.sqrt((aR - aP) ** 2 + 4.0 * (aR * aP) ** 2)) / (2.0 * aR * aP)
    eR_star = math.sqrt(1.0 - r_star / aR)
    eP_star = math.sqrt(1.0 - 1.0 / (aP * r_star))
    assert abs(eR_2[-1] - eR_star) < 1e-10
    assert abs(eP_2[-1] - eP_star) < 1e-10
    assert eR_2[-1] * eP_2[-1] > 0.0
    J_eq = np.array(
        [
            [-Gd_R - 2.0 * gRP * SRP * eP_star * eR_star, gRP * SRP * (1.0 - eR_star**2)],
            [gPR * SPR * (1.0 - eP_star**2), -Gd_P - 2.0 * gPR * SPR * eR_star * eP_star],
        ]
    )
    assert np.all(np.real(linalg.eigvals(J_eq)) < 0.0)

    sol_sub = integrate.solve_ivp(
        lambda t, y: [-1.5 * y[0] + 0.8 * y[1] * (1.0 - y[0] ** 2), -1.5 * y[1] + 0.8 * y[0] * (1.0 - y[1] ** 2)],
        [0.0, 100.0],
        [0.9, 0.9],
        rtol=1e-10,
        atol=1e-12,
    )
    assert float(np.linalg.norm(sol_sub.y[:, -1])) < 1e-10
    print(
        f"[4B] 4-species kinetic-resolution reduction, mismatched->matched locking, "
        f"Jacobian stability, & closed-form equilibrium PASSED!\n"
        f"     C_coop={C_coop:.4f}, aR={aR:.4f}, aP={aP:.4f}, r*={r_star:.6f}, "
        f"(eR*, eP*)=({eR_star:.6f}, {eP_star:.6f})"
    )

    # ------------------------------------------------------------------
    # 4C: Pfaff-hypergeometric Lyapunov exponent & partial-excess persistence sweep
    # ------------------------------------------------------------------
    A_mat = np.array([[-Gd_R, gRP * SRP], [gPR * SPR, -Gd_P]], dtype=np.float64)
    evals = np.sort(np.real(linalg.eigvals(A_mat)))[::-1]
    mu_p, mu_m = float(evals[0]), float(evals[1])
    dmu = mu_p - mu_m
    c_p = (mu_p - A_mat[1, 1]) / dmu
    c_m = (mu_p - A_mat[0, 0]) / dmu
    assert abs(c_p + c_m - 1.0) < 1e-14

    def lambda_coupled_hyp(lam: float, rho_R: float, mp=mu_p, dm=dmu, cm=c_m) -> float:
        alpha = lam / dm
        return float(
            mp
            - lam * math.log(1.0 / (1.0 - rho_R))
            - (lam * cm / (1.0 + alpha)) * special.hyp2f1(1.0, 1.0, 2.0 + alpha, cm)
        )

    def lambda_coupled_quad(lam: float, rho_R: float, mp=mu_p, dm=dmu, cp=c_p, cm=c_m) -> float:
        val, _ = integrate.quad(
            lambda t: math.exp(-lam * t) * math.log1p((cm / cp) * math.exp(-dm * t)),
            0.0,
            np.inf,
            epsabs=1e-13,
            epsrel=1e-12,
        )
        return float(mp + lam * math.log((1.0 - rho_R) * cp) + (lam**2) * val)

    rho_R = 0.2
    lam_c_coupled = float(optimize.brentq(lambda l: lambda_coupled_hyp(l, rho_R), 1e-4, 10.0))
    print(
        f"\n[4C] Solid-phase chiral buffering — persistence of partial excess (sign-preserving reset):\n"
        f"     A11={A_mat[0,0]:.2f}, A22={A_mat[1,1]:.2f}; mu_+={mu_p:.5f}, mu_-={mu_m:.5f}, c_-={c_m:.5f}\n"
        f"     Critical collapse rate lam_c(rho_R={rho_R}, rho_P=1.0) = {lam_c_coupled:.5f}"
    )

    for lam_val in [0.1, 0.5, 1.0, 2.0, 10.0]:
        L_hyp = lambda_coupled_hyp(lam_val, rho_R)
        L_quad = lambda_coupled_quad(lam_val, rho_R)
        assert abs(L_hyp - L_quad) < 1e-12
        taus = rng.exponential(1.0 / lam_val, size=400000)
        eAt11 = c_p * np.exp(mu_p * taus) + c_m * np.exp(mu_m * taus)
        L_mc = float(np.sum(np.log((1.0 - rho_R) * eAt11)) / np.sum(taus))
        assert abs(L_hyp - L_mc) < 0.005 * max(1.0, abs(L_hyp))
        print(
            f"     lam={lam_val:4.1f}: 2F1={L_hyp:+.6f} | Quad={L_quad:+.6f} (diff={abs(L_hyp-L_quad):.1e}) | MC={L_mc:+.6f}"
        )

    # Adversarial check 1: u = c_- / c_+ > 1 regime
    A_u = np.array([[-1.2, 2.0], [1.5, -0.3]], dtype=np.float64)
    ev_u = np.sort(np.real(linalg.eigvals(A_u)))[::-1]
    mp_u, mm_u = float(ev_u[0]), float(ev_u[1])
    dm_u = mp_u - mm_u
    cp_u, cm_u = (mp_u - A_u[1, 1]) / dm_u, (mp_u - A_u[0, 0]) / dm_u
    assert cm_u / cp_u > 1.0
    for lv in [0.2, 1.0, 5.0]:
        assert abs(lambda_coupled_hyp(lv, 0.2, mp_u, dm_u, cm_u) - lambda_coupled_quad(lv, 0.2, mp_u, dm_u, cp_u, cm_u)) < 1e-13

    # Adversarial check 2: rho_P = 1 gives strict lower bound vs partial aqueous reset rho_P = 0.5
    v_dir = np.array([1.0, 0.0], dtype=np.float64)
    log_norm_sum = 0.0
    t_sum = 0.0
    lam_test_p = 1.0
    R_part = np.diag([1.0 - rho_R, 1.0 - 0.5])
    vals_A, vecs_A = linalg.eig(A_mat)
    vecs_A = np.real(vecs_A)
    vals_A = np.real(vals_A)
    inv_vecs_A = linalg.inv(vecs_A)
    taus_p = rng.exponential(1.0 / lam_test_p, size=50000)
    for tau in taus_p:
        eAt = (vecs_A * np.exp(vals_A * tau)) @ inv_vecs_A
        v_dir = R_part @ (eAt @ v_dir)
        nrm = float(np.linalg.norm(v_dir))
        log_norm_sum += math.log(nrm)
        v_dir /= nrm
        t_sum += tau
    L_partial_P = log_norm_sum / t_sum
    L_full_P = lambda_coupled_hyp(lam_test_p, rho_R)
    assert L_partial_P > L_full_P
    print(
        f"     u>1 Pfaff check (c_-={cm_u:.4f}, u={cm_u/cp_u:.3f}) PASSED; "
        f"lower-bound check at lam=1.0: Lambda(rho_P=0.5)={L_partial_P:+.4f} > Lambda(rho_P=1.0)={L_full_P:+.4f}"
    )

    assert abs(lambda_coupled_hyp(1e-8, rho_R) - mu_p) < 1e-6
    lam_big = 1e6
    asymp_inf = lambda_coupled_hyp(lam_big, rho_R) + lam_big * math.log(1.0 / (1.0 - rho_R))
    assert abs(asymp_inf - A_mat[0, 0]) < 1e-4

    # High-statistics stationary partial-excess sweep vs lambda (PASTA + exact time-weighted average)
    def rk4_step_2d(eR: float, eP: float, dt: float, hR: float = 0.0) -> tuple[float, float]:
        k1R = -Gd_R * eR + (gRP * SRP * eP + hR) * (1.0 - eR**2)
        k1P = -Gd_P * eP + gPR * SPR * eR * (1.0 - eP**2)
        mR, mP = eR + 0.5 * dt * k1R, eP + 0.5 * dt * k1P
        k2R = -Gd_R * mR + (gRP * SRP * mP + hR) * (1.0 - mR**2)
        k2P = -Gd_P * mP + gPR * SPR * mR * (1.0 - mP**2)
        mR2, mP2 = eR + 0.5 * dt * k2R, eP + 0.5 * dt * k2P
        k3R = -Gd_R * mR2 + (gRP * SRP * mP2 + hR) * (1.0 - mR2**2)
        k3P = -Gd_P * mP2 + gPR * SPR * mR2 * (1.0 - mP2**2)
        eR3, eP3 = eR + dt * k3R, eP + dt * k3P
        k4R = -Gd_R * eR3 + (gRP * SRP * eP3 + hR) * (1.0 - eR3**2)
        k4P = -Gd_P * eP3 + gPR * SPR * eR3 * (1.0 - eP3**2)
        return (
            eR + (dt / 6.0) * (k1R + 2.0 * k2R + 2.0 * k3R + k4R),
            eP + (dt / 6.0) * (k1P + 2.0 * k2P + 2.0 * k3P + k4P),
        )

    def simulate_4c_partial_excess(lam_val: float, rho_R_val: float, n_resets: int = 4000, burn: int = 400):
        eR, eP = 0.5, 0.5
        sR, sP = [], []
        intR = intP = totT = 0.0
        dt_max = 0.05
        for step in range(n_resets):
            tau = float(rng.exponential(1.0 / lam_val))
            n_sub = max(1, int(math.ceil(tau / dt_max)))
            dt = tau / n_sub
            locR = locP = 0.0
            for _ in range(n_sub):
                eR0, eP0 = eR, eP
                eR, eP = rk4_step_2d(eR, eP, dt)
                locR += 0.5 * (eR0 + eR) * dt
                locP += 0.5 * (eP0 + eP) * dt
            if step >= burn:
                sR.append(eR)
                sP.append(eP)
                intR += locR
                intP += locP
                totT += tau
            eR = max((1.0 - rho_R_val) * eR, 1e-300)
            eP = 0.0
        return float(np.mean(sR)), float(np.mean(sP)), intR / totT, intP / totT

    print(
        f"\nTable 4C-I: Stationary partial excess (<eR>_ss, <eP>_ss) vs lambda "
        f"(rho_R={rho_R}, rho_P=1.0; lam=0 eq: ({eR_star:.4f}, {eP_star:.4f}), lam_c={lam_c_coupled:.5f}):"
    )
    prev_mR = eR_star
    for lam_v in [0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 1.20]:
        mRp, mPp, mRt, mPt = simulate_4c_partial_excess(lam_v, rho_R, n_resets=4000, burn=400)
        print(f"  lam={lam_v:4.2f}: Time-avg (<eR>,<eP>)=({mRt:.4f}, {mPt:.4f}) | PASTA=({mRp:.4f}, {mPp:.4f})")
        assert mRt <= prev_mR + 0.015
        if lam_v < lam_c_coupled:
            assert mRt > 0.05 and mPt > 0.05
        else:
            assert mRt < 1e-3 and mPt < 1e-3
        prev_mR = mRt

    # ------------------------------------------------------------------
    # 4C-flip: NEW — Sign-Flipping Aqueous Shocks, Basin Separatrix,
    #          Metastable Suppression, Surface Re-seeding, & Continuous-Bias Invariance
    # ------------------------------------------------------------------
    vL_ratio = (mu_p + Gd_R) / (gPR * SPR)
    print(f"\n[4C-flip] Basin separatrix for opposite-sign aqueous shock eP = -sP (linear slope vL_P/vL_R = {vL_ratio:.5f}):")
    sep_vals = {}
    for sP in [0.2, 0.5, 0.8, 1.0]:
        lo, hi = 0.0, 0.999
        for _ in range(40):
            mid = 0.5 * (lo + hi)
            er_t, ep_t = mid, -sP
            for _ in range(500):
                er_t, ep_t = rk4_step_2d(er_t, ep_t, 0.05)
            if er_t > 0.0:
                hi = mid
            else:
                lo = mid
        eR_sep = 0.5 * (lo + hi)
        sep_vals[sP] = eR_sep
        print(f"  sP={sP:.1f}: nonlinear eR_sep={eR_sep:.5f} (linear approx={vL_ratio*sP:.5f})")

    assert (1.0 - rho_R) * eR_star > sep_vals[0.5]
    assert (1.0 - rho_R) * eR_star < sep_vals[1.0]

    def simulate_4c_signflip(
        lam_val: float, rho_R_val: float, sP: float, e_surf: float = 0.0, hR: float = 0.0, n_resets: int = 3500, burn: int = 200
    ):
        eR, eP = eR_star, eP_star
        flips = 0
        totT = 0.0
        prev_sign = 1
        sum_eR = sum_eP = sum_abs_eR = 0.0
        pos_cnt = cnt = 0
        min_eR_seen = eR
        dt_max = 0.05
        for step in range(n_resets):
            tau = float(rng.exponential(1.0 / lam_val))
            n_sub = max(1, int(math.ceil(tau / dt_max)))
            dt = tau / n_sub
            for _ in range(n_sub):
                eR, eP = rk4_step_2d(eR, eP, dt, hR=hR)
                if step >= burn and eR < min_eR_seen:
                    min_eR_seen = eR
            if step >= burn:
                cur_sign = 1 if eR >= 0.0 else -1
                if cur_sign != prev_sign:
                    flips += 1
                    prev_sign = cur_sign
                totT += tau
                sum_eR += eR
                sum_eP += eP
                sum_abs_eR += abs(eR)
                if eR > 0.0:
                    pos_cnt += 1
                cnt += 1
            else:
                prev_sign = 1 if eR >= 0.0 else -1
            xi_P = sP if rng.random() < 0.5 else -sP
            eR = (1.0 - rho_R_val) * eR + rho_R_val * e_surf
            eP = xi_P
        return flips, flips / totT, sum_eR / cnt, sum_eP / cnt, sum_abs_eR / cnt, pos_cnt / cnt, min_eR_seen

    print("\nTable 4C-II: Unbiased symmetric sign-flipping aqueous shocks (e_surf=0, hR=0, rho_R=0.2):")
    gr_s05_l02 = None
    gr_s10_l02 = None
    row_s05_l05_es0 = None
    for sP in [0.5, 1.0]:
        for lam_v in [0.2, 0.5, 1.0, 1.5]:
            fl, gr, meR, meP, mabs, pf, _ = simulate_4c_signflip(lam_v, rho_R, sP, e_surf=0.0, n_resets=4200, burn=200)
            print(
                f"  sP={sP:.1f}, lam={lam_v:4.1f}: flips={fl:4d}/4000, Gamma_rev={gr:.4f}, "
                f"P(eR>0)={pf:.4f}, <eR>={meR:+.4f}, <|eR|>={mabs:.4f}"
            )
            assert fl > 100  # genuine reversals occur in all unbiased cases!
            if sP == 0.5 and lam_v == 0.2:
                gr_s05_l02 = gr
            if sP == 1.0 and lam_v == 0.2:
                gr_s10_l02 = gr
            if sP == 0.5 and lam_v == 0.5:
                row_s05_l05_es0 = (fl, gr, meR, meP, mabs, pf)
    assert gr_s05_l02 < 0.35 * gr_s10_l02  # metastable suppression when (1-rho_R)*eR* > eR_sep

    print("\nTable 4C-III: Persistent surface re-seeding e_surf > 0 under symmetric shocks (sP=0.5, lam=0.5, rho_R=0.2):")
    fl0, gr0, meR0, meP0, _, pf0 = row_s05_l05_es0
    print(
        f"  e_surf=0.00: flips={fl0:4d}/4000, Gamma_rev={gr0:.5f}, "
        f"P(eR>0)={pf0:.4f}, <eR>={meR0:+.4f}, <eP>={meP0:+.4f}"
    )
    gr_prev = gr0
    for es in [0.20, 0.35, 0.60]:
        fl, gr, meR, meP, mabs, pf, _ = simulate_4c_signflip(0.5, rho_R, 0.5, e_surf=es, n_resets=4200, burn=200)
        print(
            f"  e_surf={es:.2f}: flips={fl:4d}/4000, Gamma_rev={gr:.5f}, "
            f"P(eR>0)={pf:.4f}, <eR>={meR:+.4f}, <eP>={meP:+.4f}"
        )
        assert gr < gr_prev
        gr_prev = gr
        if es == 0.60:
            assert pf > 0.90 and meR > 0.40 and fl > 0  # strongly biased partial excess, yet rare reversals still occur

    # Strict deterministic invariance under continuous surface bias hR > gRP*SRP*sP
    hR_crit = gRP * SRP * 0.5
    hR_above = 0.45
    assert hR_above > hR_crit
    fl_inv, gr_inv, meR_inv, meP_inv, _, pf_inv, min_eR_inv = simulate_4c_signflip(
        0.5, rho_R, 0.5, e_surf=0.0, hR=hR_above, n_resets=4200, burn=200
    )
    assert fl_inv == 0 and min_eR_inv > 0.0 and pf_inv == 1.0
    print(
        f"\n[4C-Invariant] Continuous directional surface bias hR={hR_above:.2f} > gRP*SRP*sP={hR_crit:.4f} "
        f"(sP=0.5, lam=0.5, rho_R=0.2):\n"
        f"     flips={fl_inv}/4000 (strictly 0), min(eR)={min_eR_inv:.4f} > 0, "
        f"P(eR>0)={pf_inv:.4f}, <eR>={meR_inv:+.4f}, <eP>={meP_inv:+.4f}"
    )


def main() -> None:
    t0 = time.time()
    rng = np.random.default_rng(20260778)
    run_theorem_1(rng)
    run_theorem_2()
    run_theorem_3()
    run_theorem_4(rng)
    print("\n" + "=" * 78)
    print(f"ALL THEOREMS 1-4 (REVISED) VERIFIED SUCCESSFULLY in {time.time() - t0:.2f} s!")
    print("=" * 78)


if __name__ == "__main__":
    main()
