#!/usr/bin/env python3
"""
Verification script for PC-004018:
Universal repetition versus distinct cataclysmic and repeating populations
of fast radio bursts.

Uses only Python stdlib, numpy, and scipy; no network access.
Reproduces every theorem check, bound, p-value, and table entry in SOLUTION.md
and asserts all mathematical and numerical claims.
"""

import math
import numpy as np
from scipy import integrate, optimize, special, stats


def pois_binom_sf(probs, k_obs):
    """Exact survival probability P(sum_i Bernoulli(p_i) >= k_obs) via DP."""
    dp = np.array([1.0], dtype=np.float64)
    for p in probs:
        dp_new = np.zeros(len(dp) + 1, dtype=np.float64)
        dp_new[:-1] += dp * (1.0 - p)
        dp_new[1:] += dp * p
        dp = dp_new
    return float(np.sum(dp[k_obs:]))


def phi_weibull_scalar(u, k):
    """Exact Laplace transform phi_k(u) = E[exp(-u T)] for Weibull(shape=k, mean=1)."""
    lam = 1.0 / special.gamma(1.0 + 1.0 / k)
    ul = u * lam
    if ul <= 1.0:
        val, _ = integrate.quad(
            lambda y: np.exp(-ul * (y ** (1.0 / k)) - y),
            0.0,
            np.inf,
            epsabs=1e-13,
            epsrel=1e-11,
            limit=200,
        )
    else:
        ulk = ul ** k
        val, _ = integrate.quad(
            lambda w: np.exp(-(w ** (1.0 / k)) - w / ulk) / ulk,
            0.0,
            np.inf,
            epsabs=1e-13,
            epsrel=1e-11,
            limit=200,
        )
    return float(val)


def phi_and_uphi_weibull(u, k):
    """Exact phi_k(u) and -u*phi_k'(u) = E[u T exp(-u T)] for Weibull(k, mean=1)."""
    lam = 1.0 / special.gamma(1.0 + 1.0 / k)
    ul = u * lam
    if ul <= 1.0:
        phi, _ = integrate.quad(
            lambda y: np.exp(-ul * (y ** (1.0 / k)) - y),
            0.0,
            np.inf,
            epsabs=1e-13,
            epsrel=1e-11,
            limit=200,
        )
        uphi, _ = integrate.quad(
            lambda y: ul * (y ** (1.0 / k)) * np.exp(-ul * (y ** (1.0 / k)) - y),
            0.0,
            np.inf,
            epsabs=1e-13,
            epsrel=1e-11,
            limit=200,
        )
    else:
        ulk = ul ** k
        phi, _ = integrate.quad(
            lambda w: np.exp(-(w ** (1.0 / k)) - w / ulk) / ulk,
            0.0,
            np.inf,
            epsabs=1e-13,
            epsrel=1e-11,
            limit=200,
        )
        uphi, _ = integrate.quad(
            lambda w: (w ** (1.0 / k)) * np.exp(-(w ** (1.0 / k)) - w / ulk) / ulk,
            0.0,
            np.inf,
            epsabs=1e-13,
            epsrel=1e-11,
            limit=200,
        )
    return float(phi), float(uphi)


def main():
    rng = np.random.default_rng(20261227)

    # =========================================================================
    # THEOREM 1: NONPARAMETRIC FALSIFICATION OF STATIONARY POISSON CLASS M_Pois
    # =========================================================================
    print("=" * 72)
    print("THEOREM 1: STATIONARY POISSON IDENTITIES & CATALOG 2 FALSIFICATION")
    print("=" * 72)

    # --- 1A. Verify exact Good-Turing / Poisson flow identities on diverse mixtures ---
    # Test on (i) LPO (log-normal + one-off), (ii) bimodal + declination-weighted,
    # (iii) power-law + one-off, under nonlinear global time-warping tau(t) = t^1.3.
    def eval_poisson_mixture(rates, weights, r_oo, t_val, warp_exp=1.3):
        tau = t_val ** warp_exp
        lam = rates * tau
        e = np.exp(-lam)
        N1 = r_oo * tau + np.sum(weights * lam * e)
        N2 = np.sum(weights * 0.5 * (lam ** 2) * e)
        Nr = np.sum(weights * (1.0 - (1.0 + lam) * e))
        Ntot = N1 + Nr
        frep = Nr / Ntot
        return N1, N2, Nr, Ntot, frep

    test_mixtures = [
        ("LPO", np.exp(np.linspace(-6, 4, 200)), stats.norm.pdf(np.linspace(-6, 4, 200), -2.5, 2.2), 15.0),
        ("Bimodal+Dec", np.concatenate([np.full(50, 0.08), np.full(50, 4.5)]) * np.linspace(0.3, 3.0, 100), np.ones(100), 8.0),
        ("PPO", np.geomspace(1e-3, 50.0, 300), np.geomspace(1e-3, 50.0, 300) ** (-1.1), 25.0),
    ]
    t0 = 1.7
    eps_t = 1e-6
    for name, rates, wts, r_oo in test_mixtures:
        N1, N2, Nr, Ntot, frep = eval_poisson_mixture(rates, wts, r_oo, t0)
        N1p, _, Nrp, Ntotp, frepp = eval_poisson_mixture(rates, wts, r_oo, t0 * np.exp(eps_t))
        N1m, _, Nrm, Ntotm, frepm = eval_poisson_mixture(rates, wts, r_oo, t0 * np.exp(-eps_t))
        dlnNr_dlnNtot_num = (np.log(Nrp) - np.log(Nrm)) / (np.log(Ntotp) - np.log(Ntotm))
        dlnfrep_dlnNtot_num = (np.log(frepp) - np.log(frepm)) / (np.log(Ntotp) - np.log(Ntotm))
        p2 = N2 / Nr
        dlnNr_dlnNtot_exact = (2.0 * p2) / (1.0 - frep)
        dlnfrep_dlnNtot_exact = dlnNr_dlnNtot_exact - 1.0
        assert abs(dlnNr_dlnNtot_num - dlnNr_dlnNtot_exact) < 1e-7, f"Flow identity failed for {name}"
        assert abs(dlnfrep_dlnNtot_num - dlnfrep_dlnNtot_exact) < 1e-7, f"f_rep identity failed for {name}"
    print("[1A] Verified exact Poisson flow & time-warping invariance on 3 mixtures (<1e-7).")

    # Catalog 2 data (Yamasaki et al. 2026, arXiv:2611.15099; CHIME/FRB Cat 2, arXiv:2601.09399):
    N_r = 77
    N_ge3 = 52
    N_ge5 = 31
    N_2 = N_r - N_ge3       # 25
    N_34 = N_ge3 - N_ge5    # 21
    B_r77 = 870             # 874 bursts from 81 repeaters minus 4 single-burst repeaters after cuts
    B_r81 = 874             # conservative upper bound including all 874 bursts
    N_s = 3076
    f_rep_yam = 81.0 / (3076.0 + 81.0)
    p2_obs = N_2 / N_r
    p2_crit = 0.5 * (1.0 - f_rep_yam)
    beta_r_pois_end = 2.0 * p2_obs
    dlnf_dlnNtot_pois = (2.0 * p2_obs) / (1.0 - f_rep_yam) - 1.0
    p_binom_const_frep = float(stats.binom.cdf(N_2, N_r, p2_crit))

    print(f"     Catalog 2 (Yamasaki+26): N_r={N_r}, N_2={N_2}, N_34={N_34}, N_>=5={N_ge5}, B_r77={B_r77}")
    print(f"     p2_obs = {p2_obs:.4f}, beta_r^Pois(T) = 2*p2 = {beta_r_pois_end:.4f}")
    print(f"     dln(f_rep)/dln(N_tot)|_T = {dlnf_dlnNtot_pois:.4f} (critical p2 = {p2_crit:.4f})")
    print(f"     Exact binomial P(N_2 <= 25 | N_r=77, p={p2_crit:.4f}) = {p_binom_const_frep:.5f}")
    assert abs(p2_obs - 25.0 / 77.0) < 1e-12
    assert p_binom_const_frep < 0.003

    # Exact Binomial-Thinning LP bounds on chord slope beta_bar(alpha, 1) over ALL nonnegative {N_m}:
    ms = np.arange(2, 501, dtype=np.float64)
    A_eq = np.zeros((4, len(ms)))
    A_eq[0, ms == 2] = 1.0
    A_eq[1, (ms == 3) | (ms == 4)] = 1.0
    A_eq[2, ms >= 5] = 1.0
    A_eq[3, :] = ms
    b_eq = np.array([25.0, 21.0, 31.0, float(B_r77)])

    print("     Binomial-thinning LP bounds on E[N_r(alpha*T)] and chord slope beta_bar(alpha, 1):")
    lp_results = {}
    for alpha in [0.5, 0.7, 0.9]:
        h = 1.0 - (1.0 - alpha) ** ms - ms * alpha * ((1.0 - alpha) ** (ms - 1.0))
        r_min = optimize.linprog(h, A_eq=A_eq, b_eq=b_eq, bounds=(0, None), method="highs")
        r_max = optimize.linprog(-h, A_eq=A_eq, b_eq=b_eq, bounds=(0, None), method="highs")
        assert r_min.success and r_max.success
        nr_min, nr_max = float(r_min.fun), float(-r_max.fun)
        slope_max = math.log(N_r / nr_min) / math.log(1.0 / alpha)
        slope_min = math.log(N_r / nr_max) / math.log(1.0 / alpha)
        lp_results[alpha] = (nr_min, nr_max, slope_min, slope_max)
        print(f"       alpha={alpha:.1f}: E[Nr] in [{nr_min:.3f}, {nr_max:.3f}], chord slope in [{slope_min:.4f}, {slope_max:.4f}]")
    assert lp_results[0.5][3] < 0.87
    assert lp_results[0.7][3] < 0.76

    # --- 1B. Exact Chebyshev Same-Transit Lemma & Nonparametric Hypothesis Test ---
    max_ratio = 0.0
    for trial in range(2000):
        D = int(rng.integers(5, 200))
        kind = trial % 4
        if kind == 0:
            w = np.ones(D) / D
        elif kind == 1:
            w = rng.exponential(scale=1.0, size=D)
            w[rng.random(D) < 0.3] = 0.0
            if w.sum() == 0:
                w[0] = 1.0
            w /= w.sum()
        elif kind == 2:
            w = rng.pareto(a=1.5, size=D) + 1e-3
            w /= w.sum()
        else:
            w = np.ones(D)
            w[: D // 2] *= 0.2
            w /= w.sum()
        W_after = np.cumsum(w[::-1])[::-1] - w
        w_max = float(np.max(w))
        for m in (2, 3, 4, 10, 50, 200):
            p_exact = float(1.0 - m * np.sum(w * (W_after ** (m - 1))))
            bound = 0.5 * m * w_max
            assert p_exact <= bound + 1e-12
            if bound < 1.0:
                max_ratio = max(max_ratio, p_exact / bound)
    print(f"[1B] Verified Chebyshev same-transit lemma on 12,000 adversarial cases (max ratio={max_ratio:.6f} <= 1).")

    D_cal = 1837.0
    uptime = 0.76  # CHIME/FRB Catalog 2 (arXiv:2601.09399)
    D_op = D_cal * uptime  # 1396.12 operational days
    print(f"     Catalog 2 operational days: D_op = {uptime:.2f} * {D_cal:.0f} = {D_op:.2f}")
    for label, B_use, D_eff, k_obs in [
        ("D_cal=1837, B=870, N_same=6", B_r77, D_cal, 6),
        ("D_op=1396.12, B=870, N_same=6 (baseline)", B_r77, D_op, 6),
        ("D_op=1396.12, B=874, N_same=6 (all 81 rep bursts)", B_r81, D_op, 6),
        ("D_eff=698.06 (2x swing), B=870, N_same=6", B_r77, D_op / 2.0, 6),
        ("D_eff=465.37 (3x swing), B=870, N_same=6", B_r77, D_op / 3.0, 6),
        ("D_op=1396.12, B=870, N_same=5 (robustness)", B_r77, D_op, 5),
        ("D_op=1396.12, B=870, N_same=4 (robustness)", B_r77, D_op, 4),
    ]:
        mu_max = B_use / (2.0 * D_eff)
        p_bin = float(stats.binom.sf(k_obs - 1, N_r, mu_max / N_r))
        p_poi = float(stats.poisson.sf(k_obs - 1, mu_max))
        z_eq = float(stats.norm.isf(p_bin))
        print(f"       {label:50s}: mu<={mu_max:.4f}, p_Bin<={p_bin:.3e}, p_Poi<={p_poi:.3e} (Z>={z_eq:.2f}s)")
    p_same_baseline = float(stats.binom.sf(5, N_r, (B_r77 / (2.0 * D_op)) / N_r))
    assert p_same_baseline < 1e-6

    # --- 1C. Exact Beta-Order-Statistic / Jensen 101-day Median-Wait Bound ---
    # Verify Beta(1, m) law for first spacing U_(2) - U_(1) via Monte Carlo:
    for m_chk in (2, 5, 20):
        U = np.sort(rng.uniform(0.0, 1.0, size=(100000, m_chk)), axis=1)
        dt12 = U[:, 1] - U[:, 0]
        u_chk = 0.1
        emp = float(np.mean(dt12 <= u_chk))
        exact = 1.0 - (1.0 - u_chk) ** m_chk
        assert abs(emp - exact) < 0.005

    u_101 = 101.0 / 1837.0
    for B_lim in (B_r77, B_r81):
        rem = B_lim - 2 * 25 - 4 * 21
        m_lo = rem // 31
        n_hi = rem - m_lo * 31
        m_worst = np.array([2] * 25 + [4] * 21 + [m_lo] * (31 - n_hi) + [m_lo + 1] * n_hi)
        assert len(m_worst) == 77 and int(np.sum(m_worst)) == B_lim
        probs_w = 1.0 - (1.0 - u_101) ** m_worst
        mu_101 = float(np.sum(probs_w))
        p_pb = pois_binom_sf(probs_w, 39)
        p_hoeff = float(stats.binom.sf(38, 77, mu_101 / 77.0))
        # Verify against 500 random feasible multiplicity perturbations:
        p_pert_max = p_pb
        for _ in range(500):
            m_try = m_worst.copy()
            for _ in range(12):
                i = int(rng.integers(25, 77))
                j = int(rng.integers(25, 77))
                if i == j:
                    continue
                min_i = 3 if i < 46 else 5
                max_j = 4 if j < 46 else 500
                if m_try[i] > min_i and m_try[j] < max_j:
                    m_try[i] -= 1
                    m_try[j] += 1
            p_pert_max = max(p_pert_max, pois_binom_sf(1.0 - (1.0 - u_101) ** m_try, 39))
        assert p_pert_max <= p_pb + 1e-12
        print(
            f"[1C] 101-day median test (B_lim={B_lim}, u={u_101:.5f}): "
            f"mu_max={mu_101:.3f}, p_PB={p_pb:.5f} (Z={stats.norm.isf(p_pb):.2f}s), "
            f"Hoeffding p<={p_hoeff:.5f} (Z>={stats.norm.isf(p_hoeff):.2f}s)"
        )
        assert p_pb < 0.007 and p_hoeff < 0.025

    # =========================================================================
    # THEOREM 2: EXACT LAPLACE-MELLIN RENEWAL MULTIPLICITY THEOREM
    # =========================================================================
    print("\n" + "=" * 72)
    print("THEOREM 2: LAPLACE-MELLIN RENEWAL THEORY (GAMMA, WEIBULL, EPISODIC)")
    print("=" * 72)

    obs_mult = np.array([25.0, 21.0, 31.0])

    # --- 2A. Exact closed-form Gamma(a) digamma verification ---
    ts_g = np.linspace(-20.0, 50.0, 7001)
    us_g = np.exp(ts_g)
    u_max_g = float(us_g[-1])
    print("[2A] Closed-form Gamma(a) renewal at alpha=2 (verified against Laplace quadrature):")
    for a in [0.1, 0.25, 0.5, 1.0, 2.0, 10.0, 100.0]:
        d2 = special.digamma(2.0 * a) - special.digamma(a)
        d3 = special.digamma(3.0 * a) - special.digamma(2.0 * a)
        d5 = special.digamma(5.0 * a) - special.digamma(4.0 * a)
        p2_ex = float(1.0 - d3 / d2)
        pge5_ex = float(d5 / d2)
        p34_ex = float(1.0 - p2_ex - pge5_ex)
        # Cross-check with direct Laplace integral + exact asymptotic upper tail of (phi^m - phi^{m+1}):
        ph = (1.0 + us_g / a) ** (-a)
        c_g = (a / u_max_g) ** a
        I2 = float(integrate.simpson((1.0 - ph) * ph, x=ts_g)) + c_g / a - (c_g ** 2) / (2.0 * a)
        I3 = float(integrate.simpson((1.0 - ph) * (ph ** 2), x=ts_g)) + (c_g ** 2) / (2.0 * a) - (c_g ** 3) / (3.0 * a)
        p2_num = (I2 - I3) / I2
        assert abs(p2_ex - p2_num) < 1e-8, f"Gamma quadrature mismatch at a={a}: {p2_ex} vs {p2_num}"
        exp_v = N_r * np.array([p2_ex, p34_ex, pge5_ex])
        g2 = float(2.0 * np.sum(obs_mult * np.log(obs_mult / exp_v)))
        pval = float(stats.chi2.sf(g2, 2))
        print(f"     Gamma(a={a:6.2f}): p2={p2_ex:.5f}, p34={p34_ex:.5f}, p>=5={pge5_ex:.5f} | G2={g2:6.2f}, p={pval:.2e}")
        if a < 1.0:
            assert p2_ex > 0.5
        elif a == 1.0:
            assert abs(p2_ex - 0.5) < 1e-12
        else:
            assert math.log(4.0 / 3.0) / math.log(2.0) < p2_ex < 0.5

    # --- 2B. Scale-free Weibull(k in (0, 1]) at alpha = 2.00 ---
    # Verify phi_weibull(u, k=1) == 1/(1+u):
    for u_chk in (0.01, 1.0, 50.0):
        assert abs(phi_weibull_scalar(u_chk, 1.0) - 1.0 / (1.0 + u_chk)) < 1e-10

    ts_w = np.linspace(-18.0, 26.0, 441)
    us_w = np.exp(ts_w)
    u_max_w = float(us_w[-1])
    print("[2B] Scale-free stationary Weibull(k) renewal at alpha=2.00 (beta_r=1, constant f_rep):")
    weib_p2_map = {}
    for k in [1.0, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.15]:
        phis = np.array([phi_weibull_scalar(u, k) for u in us_w])
        lam = 1.0 / special.gamma(1.0 + 1.0 / k)
        c_w = (special.gamma(k + 1.0) / (lam ** k)) * (u_max_w ** (-k))
        w_base = 1.0 - phis
        I_ge2 = float(integrate.simpson(w_base * phis, x=ts_w)) + c_w / k - (c_w ** 2) / (2.0 * k)
        I_ge3 = float(integrate.simpson(w_base * (phis ** 2), x=ts_w)) + (c_w ** 2) / (2.0 * k) - (c_w ** 3) / (3.0 * k)
        I_ge5 = float(integrate.simpson(w_base * (phis ** 4), x=ts_w)) + (c_w ** 4) / (4.0 * k) - (c_w ** 5) / (5.0 * k)
        p2 = (I_ge2 - I_ge3) / I_ge2
        p34 = (I_ge3 - I_ge5) / I_ge2
        pge5 = I_ge5 / I_ge2
        exp_v = N_r * np.array([p2, p34, pge5])
        g2 = float(2.0 * np.sum(obs_mult * np.log(obs_mult / exp_v)))
        pval = float(stats.chi2.sf(g2, 2))
        weib_p2_map[k] = (p2, p34, pge5, g2, pval)
        print(f"     Weibull(k={k:4.2f}): p2={p2:.4f}, p34={p34:.4f}, p>=5={pge5:.4f} | G2={g2:6.2f}, p={pval:.3e}")
        if k < 1.0:
            assert p2 > 0.5

    # Verify monotonicity of W_k(u) for k = 0.5:
    us_mon = np.geomspace(1e-4, 1e4, 25)
    Ws_05 = []
    for u in us_mon:
        y, up = phi_and_uphi_weibull(u, 0.5)
        Ws_05.append(y * (1.0 - y) / up)
    assert np.all(np.diff(Ws_05) >= -1e-8), "W_{0.5}(u) monotonicity failed!"
    assert abs(weib_p2_map[0.5][0] - 0.5505) < 0.001
    assert weib_p2_map[0.5][4] < 5e-5

    # --- 2C. Two-state episodic (hyperexponential) renewal at alpha = 2.00 ---
    def hyperexp_eval(eps, R):
        r_slow = eps + (1.0 - eps) / R
        r_fast = R * r_slow
        t_min = math.log(r_slow) - 22.0
        t_max = math.log(r_fast) + 22.0
        ts_h = np.linspace(t_min, t_max, 2501)
        us_h = np.exp(ts_h)
        ph = (1.0 - eps) * r_fast / (r_fast + us_h) + eps * r_slow / (r_slow + us_h)
        I_ge2 = float(integrate.simpson((1.0 - ph) * ph, x=ts_h))
        I_ge3 = float(integrate.simpson((1.0 - ph) * (ph ** 2), x=ts_h))
        I_ge5 = float(integrate.simpson((1.0 - ph) * (ph ** 4), x=ts_h))
        p2 = (I_ge2 - I_ge3) / I_ge2
        p34 = (I_ge3 - I_ge5) / I_ge2
        pge5 = I_ge5 / I_ge2
        exp_v = N_r * np.array([p2, p34, pge5])
        g2 = float(2.0 * np.sum(obs_mult * np.log(obs_mult / exp_v)))
        return p2, p34, pge5, g2

    def min_g2_at_R(R):
        res = optimize.minimize_scalar(lambda e: hyperexp_eval(e, R)[3], bounds=(0.02, 0.95), method="bounded")
        p2, p34, pge5, g2 = hyperexp_eval(float(res.x), R)
        return g2, float(res.x), p2, p34, pge5

    print("[2C] Two-state episodic (hyperexponential) renewal at alpha=2.00:")
    for R in [1.0, 10.0, 100.0, 1000.0, 1e4, 1e5]:
        g2, e_opt, p2, p34, pge5 = min_g2_at_R(R)
        print(f"     R={R:8.1f}: eps={e_opt:.3f} (M_ep={1/e_opt:.2f}), (p2,p34,p>=5)=({p2:.4f},{p34:.4f},{pge5:.4f}), G2={g2:.2f}")
    g2_min_inf, _, _, _, _ = min_g2_at_R(1e6)
    logR_gof95 = optimize.brentq(lambda lR: min_g2_at_R(10.0 ** lR)[0] - stats.chi2.isf(0.05, 2), 1.0, 3.0)
    logR_prof95 = optimize.brentq(lambda lR: min_g2_at_R(10.0 ** lR)[0] - (g2_min_inf + stats.chi2.isf(0.05, 1)), 1.0, 4.0)
    logR_prof90 = optimize.brentq(lambda lR: min_g2_at_R(10.0 ** lR)[0] - (g2_min_inf + stats.chi2.isf(0.10, 1)), 1.0, 4.0)
    print(f"     Minimum contrast bounds at alpha=2: R >= {10**logR_gof95:.1f} (95% GoF), R >= {10**logR_prof95:.1f} (95% profile), R >= {10**logR_prof90:.1f} (90% profile)")
    assert 55.0 < 10 ** logR_gof95 < 65.0
    assert 160.0 < 10 ** logR_prof95 < 185.0

    # =========================================================================
    # THEOREM 3: MORPHOLOGICAL MIXTURE DECONVOLUTION & COUPLING (arXiv:2601.16048)
    # =========================================================================
    print("\n" + "=" * 72)
    print("THEOREM 3: SOURCE-LEVEL MORPHOLOGICAL DECONVOLUTION (SUN+2026)")
    print("=" * 72)
    N1_sun = 3373
    k1_sun = 1518
    B_rep_sun = 1154
    N_rep_src = 83
    n_pure_typ = 49
    n_pure_atyp = 11
    n_mixed = 23
    assert n_pure_typ + n_pure_atyp + n_mixed == N_rep_src
    f_rep_c2 = 83.0 / 3641.0  # CHIME/FRB Catalog 2 (arXiv:2601.09399)

    p1_hat = k1_sun / N1_sun
    p1_hi95 = float(stats.beta.ppf(0.975, k1_sun + 1, N1_sun - k1_sun))
    A_tot_60 = 0.06 * B_rep_sun
    A_mixed_max_60 = A_tot_60 - 2.0 * n_pure_atyp
    kR_jensen_60 = n_pure_typ + n_mixed / (1.0 + A_mixed_max_60 / n_mixed)
    pR_jensen_60 = kR_jensen_60 / N_rep_src

    A_tot_65 = 0.065 * B_rep_sun
    A_mixed_max_65 = A_tot_65 - 2.0 * n_pure_atyp
    kR_jensen_65 = n_pure_typ + n_mixed / (1.0 + A_mixed_max_65 / n_mixed)
    pR_jensen_65 = kR_jensen_65 / N_rep_src

    p1_samp = rng.beta(k1_sun + 0.5, N1_sun - k1_sun + 0.5, size=250000)

    def report_morph(label, kR_eff):
        pR = kR_eff / N_rep_src
        pR_lo95 = float(stats.beta.ppf(0.025, kR_eff, N_rep_src - kR_eff + 1.0))
        piC_pt = 1.0 - p1_hat / pR
        piC_bonf95 = 1.0 - p1_hi95 / pR_lo95
        pR_samp = rng.beta(kR_eff + 0.5, N_rep_src - kR_eff + 0.5, size=250000)
        piC_b95 = float(np.percentile(1.0 - p1_samp / pR_samp, 5))
        OR_pt = (pR * (1.0 - p1_hat)) / (p1_hat * (1.0 - pR))
        OR_b95 = float(np.percentile((pR_samp * (1.0 - p1_samp)) / (p1_samp * (1.0 - pR_samp)), 5))
        fr_R = (pR * f_rep_c2) / (pR * f_rep_c2 + p1_hat * (1.0 - f_rep_c2))
        fr_N = ((1.0 - pR) * f_rep_c2) / ((1.0 - pR) * f_rep_c2 + (1.0 - p1_hat) * (1.0 - f_rep_c2))
        # Mutual information I(M; Y) in bits:
        pM1 = f_rep_c2 * pR + (1.0 - f_rep_c2) * p1_hat
        joint = np.array([
            [f_rep_c2 * pR, f_rep_c2 * (1.0 - pR)],
            [(1.0 - f_rep_c2) * p1_hat, (1.0 - f_rep_c2) * (1.0 - p1_hat)],
        ])
        mi_bits = float(np.sum(joint * np.log2(joint / np.outer([f_rep_c2, 1.0 - f_rep_c2], [pM1, 1.0 - pM1]))))
        _, p_fish = stats.fisher_exact([[int(math.floor(kR_eff)), N_rep_src - int(math.floor(kR_eff))], [k1_sun, N1_sun - k1_sun]])
        print(
            f"  [{label:28s}] pR={pR:.4f}, pi_C>={piC_pt:.4f} (95%B:{piC_b95:.4f}, Bonf:{piC_bonf95:.4f}) | "
            f"OR={OR_pt:5.2f} (95%B:{OR_b95:4.2f}) | f_rep:{fr_R*100:.2f}%/{fr_N*100:.2f}% ({fr_R/fr_N:.2f}x) | "
            f"MI={mi_bits:.5f}b | Fisher p={p_fish:.2e}"
        )
        return piC_pt, piC_b95, OR_pt

    print(f"p1 = {k1_sun}/{N1_sun} = {p1_hat:.4f} (95% Clopper-Pearson upper = {p1_hi95:.4f})")
    report_morph("Hard min (49/83)", 49.0)
    piC_j60, piC_j60_95, OR_j60 = report_morph("Jensen min (6.0% atyp)", kR_jensen_60)
    report_morph("Jensen min (6.5% rounding)", kR_jensen_65)
    report_morph("Source upper (72/83)", 72.0)
    # Burst-level recall (0.94) point values only (bursts within repeaters are not independent):
    pR_b = 0.94
    piC_b = 1.0 - p1_hat / pR_b
    OR_b = (pR_b * (1.0 - p1_hat)) / (p1_hat * (1.0 - pR_b))
    fr_R_b = (pR_b * f_rep_c2) / (pR_b * f_rep_c2 + p1_hat * (1.0 - f_rep_c2))
    fr_N_b = ((1.0 - pR_b) * f_rep_c2) / ((1.0 - pR_b) * f_rep_c2 + (1.0 - p1_hat) * (1.0 - f_rep_c2))
    print(f"  [Burst-level recall (0.94)   ] pR={pR_b:.4f}, pi_C>={piC_b:.4f} (point only) | OR={OR_b:5.2f} | f_rep:{fr_R_b*100:.2f}%/{fr_N_b*100:.2f}% ({fr_R_b/fr_N_b:.2f}x)")
    assert piC_j60 > 0.33 and piC_j60_95 > 0.23 and OR_j60 > 2.55

    # =========================================================================
    # THEOREM 4: VOLUMETRIC-RATE + BEAMING SQUEEZE & SIROTA-LORIMER DIAGNOSIS
    # =========================================================================
    print("\n" + "=" * 72)
    print("THEOREM 4: VOLUMETRIC RATE, BEAMING SQUEEZE & arXiv:2610.18710 DIAGNOSIS")
    print("=" * 72)

    # Planck18 cosmology (H0=67.4 km/s/Mpc, Omega_m=0.315, Omega_L=0.685):
    c_km_s = 299792.458
    H0 = 67.4
    Om, Ol = 0.315, 0.685
    d_H = c_km_s / H0 / 1000.0  # Gpc
    Mpc_cm = 3.08567758e24

    def chi_of_z(z):
        val, _ = integrate.quad(lambda zp: d_H / np.sqrt(Om * (1.0 + zp) ** 3 + Ol), 0.0, z)
        return float(val)

    chi_2 = chi_of_z(2.0)
    V_z2 = (4.0 / 3.0) * math.pi * (chi_2 ** 3)
    R_sky_cat1 = 820.0 * 365.25  # yr^-1 (CHIME/FRB Cat 1, arXiv:2106.04352)
    R39_med = 7.3e4              # Gpc^-3 yr^-1 (Shin et al. 2023, arXiv:2207.14316)
    V_eff_obs = R_sky_cat1 / R39_med
    R_oo_sl26 = 19.0 * 365.25 / V_z2  # Sirota & Lorimer (2026) <=19/day over V(z<2)

    # CHIME 5 Jy ms Euclidean/Planck18 horizon for E = 1e39 erg across 400 MHz band:
    F_bol_5 = 5e-26 * 4e8  # 2e-17 erg cm^-2
    dL_39 = math.sqrt(1e39 / (4.0 * math.pi * F_bol_5)) / (1e3 * Mpc_cm)
    z_39 = optimize.brentq(lambda z: (1.0 + z) * chi_of_z(z) - dL_39, 1e-4, 1.0)
    V_39 = (4.0 / 3.0) * math.pi * ((dL_39 / (1.0 + z_39)) ** 3)

    fov_factor = 820.0 / 19.0
    vol_factor = V_z2 / V_eff_obs
    total_factor = R39_med / R_oo_sl26
    assert abs(fov_factor * vol_factor - total_factor) / total_factor < 1e-10
    print(f"V(z<2) = {V_z2:.1f} Gpc^3; V_max(1e39 erg, 5 Jy ms) = {V_39:.3f} Gpc^3 (z={z_39:.4f}); V_eff,obs = {V_eff_obs:.2f} Gpc^3")
    print(f"Sirota-Lorimer R_oo = 19*365.25/V(z<2) = {R_oo_sl26:.2f} Gpc^-3 yr^-1 vs Shin+23 = {R39_med:.1e} Gpc^-3 yr^-1")
    print(f"Exact decomposition: {total_factor:.0f}x = {fov_factor:.2f}x (all-sky/strip) * {vol_factor:.1f}x (V(z<2)/V_eff,obs)")

    # Schechter function median & Monte Carlo 90%/95% lower bounds (Shin et al. 2023):
    gamma_med = -1.3
    E_char_med = 2.38e41

    def upper_sch(E_cut, gam=gamma_med, Echar=E_char_med):
        a = E_cut / Echar
        val, _ = integrate.quad(lambda s: np.exp((gam + 1.0) * s - np.exp(s)), math.log(a), math.log(a + 50.0), epsrel=1e-11)
        return float(val)

    I39_med = upper_sch(1e39)

    def R_frb_med(E_cut):
        return R39_med * upper_sch(E_cut) / I39_med

    # Split-lognormal/split-normal MC error propagation (N=20,000):
    N_mc = 20000
    def sample_split_ln(med, ep, em):
        z = rng.normal(size=N_mc)
        sp = math.log((med + ep) / med)
        sm = math.log(med / (med - em))
        return med * np.exp(np.where(z >= 0, sp * z, sm * z))

    R39_mc = sample_split_ln(7.3e4, math.hypot(8.8e4, 2.0e4), math.hypot(3.8e4, 1.8e4))
    z_g = rng.normal(size=N_mc)
    gam_mc = np.clip(-1.3 + np.where(z_g >= 0, 0.7 * z_g, 0.4 * z_g), -2.5, -0.1)
    Echar_mc = sample_split_ln(2.38e41, 5.35e41, 1.64e41)
    gl_x, gl_w = np.polynomial.legendre.leggauss(64)

    def sch_vec(E_val):
        a = E_val / Echar_mc
        lo = np.log(a)
        hi = np.log(a + 40.0)
        mid = 0.5 * (lo + hi)[:, None]
        half = 0.5 * (hi - lo)[:, None]
        s = mid + half * gl_x[None, :]
        return np.sum(np.exp((gam_mc[:, None] + 1.0) * s - np.exp(s)) * gl_w[None, :], axis=1) * half[:, 0]

    Ipiv_mc = sch_vec(1e39)
    print("\nSchechter volumetric rate R_FRB(>E) with Shin+23 uncertainties:")
    R_lo90_map = {}
    for logE in [39.0, 39.5, 40.0, 40.5, 41.0, 41.5]:
        R_s = R39_mc * (sch_vec(10.0 ** logE) / Ipiv_mc)
        r_m = R_frb_med(10.0 ** logE)
        r_10 = float(np.percentile(R_s, 10))
        r_05 = float(np.percentile(R_s, 5))
        R_lo90_map[logE] = r_10
        print(f"  E > 10^{logE:4.1f} erg: med={r_m:.2e}, MC-med={np.median(R_s):.2e}, 90%-LB={r_10:.2e}, 95%-LB={r_05:.2e} Gpc^-3 yr^-1")

    # Joint exclusion table coupling Theorem 3 (f_cat_burst = 0.7839 * pi_C) with transient rates:
    f_oneoff_c2 = 3558.0 / 4539.0
    f_cat_pt = f_oneoff_c2 * piC_j60      # 0.2659
    f_cat_95 = f_oneoff_c2 * piC_j60_95   # ~0.1874
    print(f"\nCatalog 2 one-off burst share = {f_oneoff_c2:.4f}; Branch-1 f_cat_burst >= {f_cat_pt:.4f} (pt), >= {f_cat_95:.4f} (95% LB)")

    progenitors = [
        ("CCSNe (Frohmaier+21, med)", 9.10e4),
        ("CCSNe (Frohmaier+21, +1sig)", 10.66e4),
        ("Magnetars (Beniamini+19, 0.4*CCSN)", 0.4 * 9.10e4),
        ("Type Ia SNe (Frohmaier+19, med)", 2.43e4),
        ("BNS mergers (GWTC-3 90% upper)", 1700.0),
        ("NSBH mergers (GWTC-3 90% upper)", 140.0),
        ("BBH mergers (GWTC-3 90% upper)", 44.0),
    ]
    print("Progenitor                           | max_fcat(1e39,iso) | min_fb(pt) | min_fb(95%LB,90%R) | E_split(iso,pt) | E_split(fb=0.1,pt)")
    R39_lo90 = R_lo90_map[39.0]
    for pname, Rp in progenitors:
        max_f = min(1.0, Rp / R39_med)
        min_fb_pt = f_cat_pt * R39_med / Rp
        min_fb_cons = f_cat_95 * R39_lo90 / Rp

        def solve_esplit(fb):
            target = Rp * fb / f_cat_pt
            if target >= R39_med:
                return "<10^39.00"
            le = optimize.brentq(lambda x: R_frb_med(10.0 ** x) - target, 39.0, 42.5)
            return f"10^{le:.2f}"

        print(f"  {pname:36s} |       {max_f:6.4f}       |   {min_fb_pt:6.3f}   |       {min_fb_cons:6.3f}       |    {solve_esplit(1.0):>9s}    |      {solve_esplit(0.1):>9s}")

    # Key assertions on BNS exclusion:
    assert 1700.0 / R39_med < 0.024
    assert f_cat_95 * R39_lo90 / 1700.0 > 2.5  # Even conservatively (95% LB pi_C + 90% LB R_FRB), BNS fails even isotropically (f_b > 2.5 > 1)!

    print("\nALL ASSERTIONS PASSED SUCCESSFULLY.")


if __name__ == "__main__":
    main()
