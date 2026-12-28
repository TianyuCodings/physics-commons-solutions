#!/usr/bin/env python3
"""
Verification script for PC-000778 (Prebiotic Origin of Biological Homochirality):
Unified Quantitative Theory of Punctuated Symmetry Breaking, Hydrolysis-Driven
Chiral Proofreading, Peptide Error Catastrophe, and Coupled Two-Sector Lock-In.

Uses ONLY Python standard library, numpy, and scipy.
Reproduces every analytical identity, sensitivity check, benchmark table, and
stochastic simulation in SOLUTION.md and asserts all mathematical claims.
"""

import math
import time
import numpy as np
from scipy import integrate, linalg, optimize, special


def section(title: str) -> None:
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


def run_theorem_1(rng: np.random.Generator) -> None:
    section("THEOREM 1: Stage 1-2 Punctuated Symmetry Breaking & Sign-Selection Thresholds")

    # ------------------------------------------------------------------
    # 1A: Algebraic order-parameter reduction of open reversible Frank network
    # ------------------------------------------------------------------
    k0A, kaA, kI, kr, kd, kq = 0.05, 1.5, 2.0, 0.08, 0.4, 0.5
    g0, ga = 0.04, 0.02

    def frank_DL(t, y):
        D, L = y
        C = D + L
        dD = k0A * (1.0 + g0) + kaA * (1.0 + ga) * D - kI * D * L - kr * (D - L) - (kd + kq * C) * D
        dL = k0A * (1.0 - g0) + kaA * (1.0 - ga) * L - kI * D * L + kr * (D - L) - (kd + kq * C) * L
        return [dD, dL]

    def frank_Ce(t, y):
        C, e = y
        dC = 2.0 * k0A + (kaA - kd) * C + kaA * ga * C * e - 0.5 * kI * C**2 * (1.0 - e**2) - kq * C**2
        de = (
            0.5 * kI * C * e * (1.0 - e**2)
            - (2.0 * kr + 2.0 * k0A / C) * e
            + (2.0 * k0A / C) * g0
            + kaA * ga * (1.0 - e**2)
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
    print(f"[1A] Algebraic reduction verified: max|dC|={err_C:.2e}, max|de|={err_e:.2e}")

    # Sensitivity check: unconstrained variable-C(t) open Frank reactor vs constant-C_rac Bernoulli bound
    Aq_u = 0.5 * kI + kq
    Bq_u = kaA - kd
    C_rac_u = (Bq_u + math.sqrt(Bq_u**2 + 8.0 * Aq_u * k0A)) / (2.0 * Aq_u)
    GI_u = 0.5 * kI * C_rac_u
    Gd_u = 2.0 * kr + 2.0 * k0A / C_rac_u
    sig_u = GI_u - Gd_u
    estar_u = math.sqrt(1.0 - Gd_u / GI_u)

    def frank_unbiased(t, y):
        C, e = y
        dC = 2.0 * k0A + (kaA - kd) * C - 0.5 * kI * C**2 * (1.0 - e**2) - kq * C**2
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

    # ------------------------------------------------------------------
    # 1B: Closed-form PDMP stationary density & moments (constant-C full reset)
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
            # Closed-form logarithmic identity at critical mean transition kappa=1/2 (lam = sigma)
            if abs(lam_test - sigma_t) < 1e-12:
                crit_mean = (e0_test * e_star_t / math.sqrt(e_star_t**2 - e0_test**2)) * math.acosh(e_star_t / e0_test)
                assert abs(m1_h - crit_mean) < 1e-12
            # Closed-form identities at critical mode transition kappa=1 (lam = 2*sigma)
            if abs(lam_test - 2.0 * sigma_t) < 1e-12:
                harm_mean = 2.0 * e0_test * e_star_t / (e0_test + e_star_t)
                m2_crit = (2.0 * e0_test**2 * e_star_t**2 / (e_star_t**2 - e0_test**2)) * math.log(e_star_t / e0_test)
                assert abs(m1_h - harm_mean) < 1e-12
                assert abs(m2_h - m2_crit) < 1e-12
            # Monte Carlo verification via PASTA / renewal theorem
            taus = rng.exponential(1.0 / lam_test, size=200000)
            e_mc = e0_test * e_star_t / np.sqrt(
                e0_test**2 + (e_star_t**2 - e0_test**2) * np.exp(-2.0 * sigma_t * taus)
            )
            assert abs(m1_h - float(np.mean(e_mc))) < 4e-3
            assert abs(pdmp_survival(0.85, e0_test, e_star_t, lam_test, sigma_t) - float(np.mean(e_mc > 0.85))) < 5e-3
    print("[1B] Full-reset PDMP density, 2F1 moments, kappa=1/2 arccosh & kappa=1 harmonic mean, & MC verified!")

    # Stage 1 experimental benchmark table (e_* = 1.0, homochiral threshold e_th = 0.90)
    print("\nTable 1B: Full-reset punctuated survival P(e > 0.90) and <e>_ss at e_* = 1.0:")
    stage1_benchmarks = [
        ("Electroweak PVED (1e-17)", 1e-17),
        ("Electroweak PVED (1e-15)", 1e-15),
        ("UV CPL leucine (0.020)", 0.020),
        ("UV CPL leucine (0.025)", 0.025),
        ("Magnetite CISS RAO (0.60)", 0.60),
    ]
    for name, e0_val in stage1_benchmarks:
        t_amp_90 = 0.5 * math.log((0.90**2 * (1.0 - e0_val**2)) / (e0_val**2 * (1.0 - 0.90**2)))
        cols = []
        for lam_sig in [0.2, 0.5, 1.0, 2.0]:
            ps = pdmp_survival(0.90, e0_val, 1.0, lam_sig, 1.0)
            me = pdmp_moment_quad(1, e0_val, 1.0, lam_sig, 1.0)
            me_str = f"{me:.3e}" if me < 1e-2 else f"{me:.4f}"
            cols.append(f"lam/s={lam_sig:.1f}: P={ps:.3e}, <e>={me_str}")
        print(f"  {name:26s} | sig*t_90={t_amp_90:6.2f} | " + " | ".join(cols))

    # Verify asymptotic power-law prefactor (kappa < 1/2) & critical arccosh formula (kappa = 1/2) for e0=1e-17
    kappa_a = 0.1
    asymp_m1 = (1e-17) ** (2.0 * kappa_a) * special.gamma(1.0 + kappa_a) * special.gamma(0.5 - kappa_a) / math.sqrt(math.pi)
    exact_m1 = pdmp_moment_quad(1, 1e-17, 1.0, 0.2, 1.0)
    assert abs(asymp_m1 - exact_m1) / exact_m1 < 1e-10
    crit_pved = (1e-17 / math.sqrt(1.0 - 1e-34)) * math.acosh(1e17)
    quad_pved = pdmp_moment_quad(1, 1e-17, 1.0, 1.0, 1.0)
    assert abs(crit_pved - quad_pved) / quad_pved < 1e-10
    print(f"  Asymptotic check (e0=1e-17, lam/s=0.2): quad={exact_m1:.6e}, Gamma-formula={asymp_m1:.6e}")
    print(f"  Critical   check (e0=1e-17, lam/s=1.0): quad={quad_pved:.6e}, arccosh-formula={crit_pved:.6e}")

    # ------------------------------------------------------------------
    # 1C: Partial resets e -> (1 - rho)*e (Lambert-W 3-phase diagram)
    # ------------------------------------------------------------------
    def alpha_lambertw(lam: float, sigma: float, rho: float) -> float:
        a = (lam / sigma) * math.log(1.0 / (1.0 - rho))
        if a >= 1.0:
            return 0.0
        w_m1 = float(np.real(special.lambertw(-a * math.exp(-a), k=-1)))
        return (-w_m1 - a) / math.log(1.0 / (1.0 - rho))

    # Verify Phase II has positive width lam_c1 < lam_c2 for all rho in (0, 1)
    for rho_scan in np.linspace(0.05, 0.95, 19):
        lc1 = (1.0 - rho_scan) / rho_scan
        lc2 = 1.0 / math.log(1.0 / (1.0 - rho_scan))
        assert lc1 < lc2

    rho = 0.5
    sigma = 1.0
    e_star = 1.0
    lam_c1 = sigma * (1.0 - rho) / rho
    lam_c2 = sigma / math.log(1.0 / (1.0 - rho))
    rho_mode_cross = 1.0 - math.exp(-0.5)
    print(
        f"\n[1C] Partial resets (rho={rho}, sigma={sigma}): "
        f"lam_c1={lam_c1:.4f}, lam_c2={lam_c2:.4f}, rho_*=1-e^(-1/2)={rho_mode_cross:.5f}"
    )

    for label, lam_val in [("Phase I (lam=0.5)", 0.5), ("Phase II (lam=1.2)", 1.2), ("Phase III (lam=1.8)", 1.8)]:
        a_w = alpha_lambertw(lam_val, sigma, rho)
        if a_w > 0.0:
            resid = abs(sigma * a_w - lam_val * ((1.0 - rho) ** (-a_w) - 1.0))
            assert resid < 1e-12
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
    # 1D: Microscopic demographic noise & Gillespie SSA vs. Fokker-Planck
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
    Omega = 200.0
    N0 = int(round(Omega * C_rac))
    if N0 % 2 == 1:
        N0 += 1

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
            hit_pos = e_new >= e_hit
            hit_neg = e_new <= -e_hit
            wins[idx[hit_pos]] = True
            active[idx[hit_pos | hit_neg]] = False
        return float(np.mean(wins))

    def fp_sign_prob_quad(ga_val: float, e_hit: float = 0.65) -> float:
        xs = np.linspace(-e_hit, e_hit, 2001)
        dx = xs[1] - xs[0]
        vd = np.empty_like(xs)
        for i, e in enumerate(xs):
            Aq = 0.5 * kI_s * (1.0 - e**2) + kq_s
            Bq = kaA_s - kd_s + kaA_s * ga_val * e
            Ce = (Bq + math.sqrt(Bq**2 + 8.0 * Aq * k0A_s)) / (2.0 * Aq)
            Ne = Omega * Ce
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

    def fp_sign_prob_erf(ga_val: float) -> float:
        h = kaA_s * ga_val
        D0 = Gamma_fluct / (Omega * C_rac)
        return float(0.5 * (1.0 + special.erf(h / math.sqrt(2.0 * sigma_s * D0))))

    print(
        f"\n[1D] Gillespie SSA vs. Fokker-Planck (Omega={Omega:.0f}, N0={N0}, "
        f"sigma={sigma_s:.4f}, Gamma_fluct={Gamma_fluct:.4f}, e*={e_star_s:.4f}):"
    )
    for ga_val in [0.00, 0.02, 0.04, 0.08]:
        p_gill = vectorized_gillespie_sign_prob(ga_val, N0, Omega, M=4000, e_hit=0.65)
        p_fp = fp_sign_prob_quad(ga_val, e_hit=0.65)
        p_erf = fp_sign_prob_erf(ga_val)
        print(f"  ga={ga_val:.2f}: Gillespie={p_gill:.4f} | FP-quad={p_fp:.4f} | Saddle-erf={p_erf:.4f}")
        assert abs(p_gill - p_fp) < 0.025
        assert abs(p_fp - p_erf) < 0.003

    # Small-N discrete Gillespie stress test for strong CISS-scale bias (ga=0.60, N0=16)
    N_ciss_test = 16
    p_gill_ciss = vectorized_gillespie_sign_prob(0.60, N_ciss_test, N_ciss_test / C_rac, M=4000, e_hit=0.65)
    print(f"  Strong-bias discrete check (ga=0.60, N0={N_ciss_test}): Gillespie P+(0)={p_gill_ciss:.4f} (> 0.99)")
    assert p_gill_ciss > 0.99

    # Minimum molecular pool size N_c for 99% deterministic sign selection (dimensionless bias g_tilde = h / sqrt(sigma * Gamma_fluct))
    z99 = float(special.erfinv(0.98))
    pref_99 = 2.0 * z99**2
    print(f"\n  Minimum pool size N_c(99%) = {pref_99:.4f} / g_tilde^2  [g_tilde = h / sqrt(sigma * Gamma_fluct)]:")
    for label, g_val in [("PVED (1e-17)", 1e-17), ("PVED (1e-15)", 1e-15), ("UV CPL (0.020)", 0.020), ("Magnetite CISS (0.60)", 0.60)]:
        Nc = pref_99 / (g_val**2)
        print(f"    {label:24s}: N_c >= {Nc:.3e} molecules")


def run_theorem_2() -> None:
    section("THEOREM 2: Non-Equilibrium Hydrolysis Proofreading & Chiral Transfer Law")

    s1 = 13.0 / 7.0  # Singh et al. / Powner (2025 Nature): purine nucleosides ~0.3 d.e. => s1 = 13/7
    s2 = 170.0       # Kim, Todisco, Radakovic & Szostak (2025 JACS): D-RNA / L-Lys
    k1m, k2m = 1.0, 1.0
    k1p, k2p = s1 * k1m, s2 * k2m

    # Verify saturation invariance, proofreading law, waste cost, and trapping invariant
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

    # Verify generalized reversible Step 1 + stereoselective hydrolysis s_h = k_{h,-}/k_{h,+}
    # Detailed balance on Step 1: K1 = (k1+/k-1+)/(k1-/k-1-) = s1 * (k-1-/k-1+) => k-1-/k-1+ = K1 / s1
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
                # Trapping invariant S_eff * rho_trap = s2 holds for ALL sh, phi_h, K1 at eA=0
                rho_trap_gen = (k1m / (k2m + khm + km1m)) / (k1p / (k2p + khp + km1p))
                assert abs(S_num * rho_trap_gen - s2) < 1e-11

    # Verify hyperbolic chiral transfer map (unsaturated regime; also saturation-exact when eR=+-1 or eA=0)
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

    # Saturated mixed-RNA check: Z_D = Z_L when eA=0 (exact), while Z_D != Z_L when eR in (-1,1) & eA != 0
    a_p = k1p / (k2p + kh)
    a_m = k1m / (k2m + kh)
    for A_tot in [1e-4, 1e3]:
        L_c, D_c = 0.5 * A_tot, 0.5 * A_tot  # eA = 0
        ZD = 1.0 + a_p * L_c + a_m * D_c
        ZL = 1.0 + a_m * L_c + a_p * D_c
        assert abs(ZD - ZL) < 1e-12

    print("[2] Proofreading law, reversible-Step-1 + sh generalization, saturation invariance,")
    print("    trapping invariant S_eff*rho_trap=s2, waste cost W, and hyperbolic map PASSED!")

    print("\nTable 2A: Two-stage hydrolysis proofreading on 2004-2025 experimental benchmarks (eR=1, eA=0, sh=1):")
    s1_pyr_nuc = 21.0 / 19.0  # <0.05 d.e. (Singh et al. 2025 Nature, pyrimidine nucleosides upper bound)
    s1_pur_oli = 11.0 / 9.0   # ~0.10 d.e. (Singh et al. 2025 Nature, purine-terminated oligonucleotides)
    s1_chi = 1.5              # <0.20 d.e. (Singh et al. 2025 Nature, chimeric RNA-DNA oligos upper bound)
    s1_pur_nuc = 13.0 / 7.0   # ~0.30 d.e. (Singh et al. 2025 Nature, purine nucleosides)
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

    # Sensitivity across Kim et al. (2025) measured hydrolysis selectivity band s_h in [0.7, 1.6] at eta=0.5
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

    # D-AA template poisoning rescue numbers for Powner purine nucleosides (13/7) + Kim-Szostak (170)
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

    # Exhaustive 2^L brute-force verification at L=8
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

    # Arrhenius temperature window anchored to verified racemization barriers:
    # - Bada (1971 Adv. Chem. Ser. 106; 1972 JACS 94, 1371): 25 C, pH 7.6 free Asp t1/2=3,500 yr, Ala t1/2=12,000 yr;
    #   racemization Ea_Asp = 33.4 kcal/mol (139.75 kJ/mol), with sensitivity check at 31.2 kcal/mol (130.54 kJ/mol).
    # - Kawamura & Yukioka (2001 Thermochim. Acta 375, 9): Ea_Ala = 124.0 kJ/mol.
    # - Larralde, Robertson & Miller (1995 PNAS 92, 8158): pH 7.0 ribose t1/2 = 73 min (100 C), 44 yr (0 C).
    R_gas = 8.314462618
    Ea_asp = 33.4 * 4184.0     # 139.7456 kJ/mol
    Ea_asp_lo = 31.2 * 4184.0  # 130.5408 kJ/mol (sensitivity)
    Ea_ala = 124.0e3           # 124.0 kJ/mol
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
        # Verify relation t_epim(L) = (2/L) * t_rac(free)
        assert abs(t_epim30_d - (2.0 / 30.0) * t_asp_d) / t_epim30_d < 1e-13
        print(
            f"  T={T_C:5.1f} C | ribose t1/2={t_rib_d:9.3g} d | free Asp t1/2={t_asp_d:9.3g} d "
            f"| free Ala t1/2={t_ala_d:9.3g} d | 30-mer Asp 1st-epim={t_epim30_d:9.3g} d (sens {t_epim30_lo_d:8.3g} d)"
        )


def run_theorem_4(rng: np.random.Generator) -> None:
    section("THEOREM 4: Coupled Two-Sector Network (4A No-Go, 4B Symbiogenesis, 4C Buffering)")

    # ------------------------------------------------------------------
    # 4A: Global asymptotic stability of open-feed linear cross-templating (including |Sigma|=1)
    #     AND racemic-inflow kinetic-resolution steady-state no-go!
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

    # Check Lyapunov derivative negativity on dense grid in [-1, 1]^2 (even at Sigma = 1.0!)
    gRP_t, SRP_t, gPR_t, SPR_t = 10.0, 1.0, 15.0, 1.0
    GI_R_t, Gd_R_t, GI_P_t, Gd_P_t = 0.8, 1.0, 0.7, 1.0
    grid = np.linspace(-1.0, 1.0, 41)
    ER, EP = np.meshgrid(grid, grid)
    dER = GI_R_t * ER * (1.0 - ER**2) - Gd_R_t * ER + gRP_t * (SRP_t * EP - ER)
    dEP = GI_P_t * EP * (1.0 - EP**2) - Gd_P_t * EP + gPR_t * (SPR_t * ER - EP)
    dV = gPR_t * ER * dER + gRP_t * EP * dEP
    assert float(np.max(dV)) <= 1e-15
    assert float(np.max(dV[(ER != 0) | (EP != 0)])) < 0.0

    # Adversarial check: 4-species kinetic resolution replenished ONLY by achiral racemic inflow k0 (no linear autocatalysis)
    # Mass balance forces 2*k0/C -> gamma*(1 - Sigma*eR*eP), restoring the -gamma*e dilution penalty and forcing collapse!
    gRP_ng, SRP_ng = 1.8, 3.0 / 7.0
    gPR_ng, SPR_ng = 2.2, 11.0 / 13.0
    krR_ng, krP_ng = 0.25, 0.30
    k0R_ng, k0P_ng = 0.9, 1.1  # Fresh racemic inflows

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
    # 4B: 4-species mass-action kinetic-resolution reduction (with chiral-preserving linear
    #     autocatalytic replenishment muR*DR, muR*LR which cannot break symmetry alone) & equilibrium
    # ------------------------------------------------------------------
    gRP, SRP = 1.8, 3.0 / 7.0    # Hein-Tse-Blackmond 2011: s_RP = 2.5 => Sigma_RP = 3/7
    gPR, SPR = 2.2, 11.0 / 13.0  # Roberts-Sutherland 2022: s_PR = 12 => Sigma_PR = 11/13
    Gd_R, Gd_P = 0.5, 0.6        # Both sectors strictly subcritical alone (GI_R = GI_P = 0, kr_R=0.25, kr_P=0.30)

    def mass_action_4sp(t, y):
        DR, LR, LP, DP = y
        CR = DR + LR
        CP = LP + DP
        eR = (DR - LR) / CR
        eP = (LP - DP) / CP
        krR, krP = 0.5 * Gd_R, 0.5 * Gd_P
        # Chiral-preserving linear autocatalytic replenishment balancing total mass (cancels from deR, deP by Thm 1A)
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

    y0_4 = [0.55, 0.45, 0.48, 0.52]  # Mismatched initial signs (eR=+0.10, eP=-0.04)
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

    # Closed-form quadratic symbiogenic equilibrium & local stability check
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

    # Check subcritical C_coop < 1 collapses to (0,0)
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
    # 4C: Pfaff-hypergeometric Lyapunov exponent & nonlinear 2D PDMP verification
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
        f"\n[4C] Solid-phase chiral buffering (both sectors subcritical alone: "
        f"A11={A_mat[0,0]:.2f}, A22={A_mat[1,1]:.2f}; mu_+={mu_p:.5f}, mu_-={mu_m:.5f}, c_-={c_m:.5f}):"
    )
    print(f"     Critical reset rate lam_c(rho_R={rho_R}, rho_P=1.0) = {lam_c_coupled:.5f}")

    for lam_val in [0.1, 0.5, 1.0, 2.0, 10.0]:
        L_hyp = lambda_coupled_hyp(lam_val, rho_R)
        L_quad = lambda_coupled_quad(lam_val, rho_R)
        assert abs(L_hyp - L_quad) < 1e-12
        # Independent random-matrix product MC (std error scales with lam / sqrt(N_mc))
        taus = rng.exponential(1.0 / lam_val, size=400000)
        eAt11 = c_p * np.exp(mu_p * taus) + c_m * np.exp(mu_m * taus)
        L_mc = float(np.sum(np.log((1.0 - rho_R) * eAt11)) / np.sum(taus))
        assert abs(L_hyp - L_mc) < 0.005 * max(1.0, abs(L_hyp))
        print(
            f"     lam={lam_val:4.1f}: 2F1={L_hyp:+.6f} | Quad={L_quad:+.6f} (diff={abs(L_hyp-L_quad):.1e}) | MC={L_mc:+.6f}"
        )

    # Adversarial check 1: u = c_- / c_+ > 1 regime (A11 more negative than A22)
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
    # Eigenvector decomposition for fast exp(A*tau)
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

    # Verify lam -> 0+ and lam -> inf asymptotic limits of Lambda_coupled
    assert abs(lambda_coupled_hyp(1e-8, rho_R) - mu_p) < 1e-6
    lam_big = 1e6
    asymp_inf = lambda_coupled_hyp(lam_big, rho_R) + lam_big * math.log(1.0 / (1.0 - rho_R))
    assert abs(asymp_inf - A_mat[0, 0]) < 1e-4

    # Verify nonlinear 2D coupled PDMP survival below lam_c vs collapse above lam_c
    def simulate_nonlinear_2d_pdmp(lam_val: float, rho_R_val: float, n_resets: int = 300) -> tuple[float, float]:
        eR, eP = 0.4, 0.4
        samples_R, samples_P = [], []
        dt_max = 0.05
        for step in range(n_resets):
            tau = float(rng.exponential(1.0 / lam_val))
            n_sub = max(1, int(math.ceil(tau / dt_max)))
            dt = tau / n_sub
            for _ in range(n_sub):
                k1R = -Gd_R * eR + gRP * SRP * eP * (1.0 - eR**2)
                k1P = -Gd_P * eP + gPR * SPR * eR * (1.0 - eP**2)
                mR, mP = eR + 0.5 * dt * k1R, eP + 0.5 * dt * k1P
                k2R = -Gd_R * mR + gRP * SRP * mP * (1.0 - mR**2)
                k2P = -Gd_P * mP + gPR * SPR * mR * (1.0 - mP**2)
                mR2, mP2 = eR + 0.5 * dt * k2R, eP + 0.5 * dt * k2P
                k3R = -Gd_R * mR2 + gRP * SRP * mP2 * (1.0 - mR2**2)
                k3P = -Gd_P * mP2 + gPR * SPR * mR2 * (1.0 - mP2**2)
                eR3, eP3 = eR + dt * k3R, eP + dt * k3P
                k4R = -Gd_R * eR3 + gRP * SRP * eP3 * (1.0 - eR3**2)
                k4P = -Gd_P * eP3 + gPR * SPR * eR3 * (1.0 - eP3**2)
                eR += (dt / 6.0) * (k1R + 2.0 * k2R + 2.0 * k3R + k4R)
                eP += (dt / 6.0) * (k1P + 2.0 * k2P + 2.0 * k3P + k4P)
            if step >= 80:
                samples_R.append(eR)
                samples_P.append(eP)
            eR = max((1.0 - rho_R_val) * eR, 1e-300)
            eP = 0.0  # 100% aqueous peptide wipeout
        return float(np.mean(samples_R)), float(np.mean(samples_P))

    mR_surv, mP_surv = simulate_nonlinear_2d_pdmp(0.5, rho_R, n_resets=400)
    mR_coll, mP_coll = simulate_nonlinear_2d_pdmp(1.5, rho_R, n_resets=400)
    print(
        f"     Nonlinear 2D PDMP (rho_R={rho_R}, rho_P=1.0): "
        f"lam=0.5 (<lam_c): <eR>={mR_surv:.4f}, <eP>={mP_surv:.4f} (SURVIVES); "
        f"lam=1.5 (>lam_c): <eR>={mR_coll:.2e}, <eP>={mP_coll:.2e} (COLLAPSES)"
    )
    assert mR_surv > 0.25 and mP_surv > 0.25
    assert mR_coll < 1e-3 and mP_coll < 1e-3


def main() -> None:
    t0 = time.time()
    rng = np.random.default_rng(20260778)
    run_theorem_1(rng)
    run_theorem_2()
    run_theorem_3()
    run_theorem_4(rng)
    print("\n" + "=" * 78)
    print(f"ALL THEOREMS 1-4 VERIFIED SUCCESSFULLY in {time.time() - t0:.2f} s!")
    print("=" * 78)


if __name__ == "__main__":
    main()
