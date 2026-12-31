#!/usr/bin/env python3
"""
Verification script for PC-004018 (revision round 2 for Physics Commons issue #11759):
Universal repetition versus distinct cataclysmic and repeating populations
of fast radio bursts.

Uses only Python stdlib, numpy, and scipy; no network access.
Reproduces every theorem check, bound, p-value, and table entry in SOLUTION.md
and asserts all mathematical and numerical claims.
"""

import datetime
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
    rng = np.random.default_rng(20261229)

    # =========================================================================
    # THEOREM 1: STATIONARY POISSON CLASS M_Pois (EXPLICIT EXPOSURE CONDITIONS)
    # =========================================================================
    print("=" * 74)
    print("THEOREM 1: STATIONARY POISSON IDENTITIES & CATALOG 2 FALSIFICATION")
    print("=" * 74)

    # --- 1A. Flow & thinning identities (invariant to monotone global tau(t)) ---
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
        _, _, Nrp, Ntotp, frepp = eval_poisson_mixture(rates, wts, r_oo, t0 * np.exp(eps_t))
        _, _, Nrm, Ntotm, frepm = eval_poisson_mixture(rates, wts, r_oo, t0 * np.exp(-eps_t))
        dlnNr_dlnNtot_num = (np.log(Nrp) - np.log(Nrm)) / (np.log(Ntotp) - np.log(Ntotm))
        dlnfrep_dlnNtot_num = (np.log(frepp) - np.log(frepm)) / (np.log(Ntotp) - np.log(Ntotm))
        p2 = N2 / Nr
        dlnNr_dlnNtot_exact = (2.0 * p2) / (1.0 - frep)
        dlnfrep_dlnNtot_exact = dlnNr_dlnNtot_exact - 1.0
        assert abs(dlnNr_dlnNtot_num - dlnNr_dlnNtot_exact) < 1e-7, f"Flow identity failed for {name}"
        assert abs(dlnfrep_dlnNtot_num - dlnfrep_dlnNtot_exact) < 1e-7, f"f_rep identity failed for {name}"
    print("[1A] Verified Poisson flow & time-warping invariance in tau on 3 mixtures (<1e-7).")

    # Catalog 2 data (Yamasaki et al. 2026, arXiv:2611.15099; CHIME/FRB Cat 2, arXiv:2601.09399):
    N_r = 77
    N_ge3 = 52
    N_ge5 = 31
    N_2 = N_r - N_ge3       # 25
    N_34 = N_ge3 - N_ge5    # 21
    B_r77 = 870             # 874 bursts from 81 repeaters minus 4 single-burst repeaters after cuts
    B_r81 = 874             # conservative upper bound including all 874 bursts
    N_s = 3076
    f_rep_yam = 81.0 / (3076.0 + 81.0)         # conservative CHIME-ID repeater fraction (2.566%)
    f_rep_cut = float(N_r) / (3076.0 + 81.0)   # self-consistent post-cut fraction (77/3157 = 2.439%)
    p2_obs = N_2 / N_r
    p2_crit = 0.5 * (1.0 - f_rep_yam)
    p2_crit_cut = 0.5 * (1.0 - f_rep_cut)
    beta_r_pois_end = 2.0 * p2_obs
    dlnf_dlnNtot_pois = (2.0 * p2_obs) / (1.0 - f_rep_yam) - 1.0
    p_binom_const_frep = float(stats.binom.cdf(N_2, N_r, p2_crit))
    p_binom_const_frep_cut = float(stats.binom.cdf(N_2, N_r, p2_crit_cut))

    print(f"     Catalog 2 (Yamasaki+26): N_r={N_r}, N_2={N_2}, N_34={N_34}, N_>=5={N_ge5}, B_r77={B_r77}")
    print(f"     p2_obs = {p2_obs:.4f}, beta_r^Pois(tau_max) = 2*p2 = {beta_r_pois_end:.4f}")
    print(f"     dln(f_rep)/dln(N_tot)|_T = {dlnf_dlnNtot_pois:.4f} (critical p2 = {p2_crit:.4f}; post-cut 77/3157: {p2_crit_cut:.4f})")
    print(f"     Binomial P(N_2 <= 25 | N_r=77, p={p2_crit:.4f}) = {p_binom_const_frep:.5f} (post-cut 77/3157: {p_binom_const_frep_cut:.5f})")
    assert abs(p2_obs - 25.0 / 77.0) < 1e-12
    assert p_binom_const_frep_cut < p_binom_const_frep < 0.003

    # Binomial-thinning LP bounds over full integer-feasible support m in [2, 607]
    # (max single-source burst count = 870 - 2*25 - 3*21 - 5*30 = 607):
    m_max_int = B_r77 - 2 * N_2 - 3 * N_34 - 5 * (N_ge5 - 1)
    assert m_max_int == 607
    ms = np.arange(2, m_max_int + 1, dtype=np.float64)
    A_eq = np.zeros((4, len(ms)))
    A_eq[0, ms == 2] = 1.0
    A_eq[1, (ms == 3) | (ms == 4)] = 1.0
    A_eq[2, ms >= 5] = 1.0
    A_eq[3, :] = ms
    b_eq = np.array([25.0, 21.0, 31.0, float(B_r77)])

    print(f"     Binomial-thinning LP bounds (integer-feasible support 2 <= m <= {m_max_int}) on E[N_r(alpha*tau_max)] and exposure chord slope:")
    lp_results = {}
    for alpha in [0.5, 0.7, 0.9]:
        h = 1.0 - (1.0 - alpha) ** ms - ms * alpha * ((1.0 - alpha) ** (ms - 1.0))
        r_min = optimize.linprog(h, A_eq=A_eq, b_eq=b_eq, bounds=(0, None), method="highs")
        r_max = optimize.linprog(-h, A_eq=A_eq, b_eq=b_eq, bounds=(0, None), method="highs")
        assert r_min.success and r_max.success
        # Cross-check LP minimum against exact integer extreme vector (25@2, 21@3, 30@5, 1@607):
        nr_min_int = float(25.0 * h[0] + 21.0 * h[1] + 30.0 * h[3] + 1.0 * h[-1])
        assert abs(float(r_min.fun) - nr_min_int) < 1e-9
        nr_min, nr_max = float(r_min.fun), float(-r_max.fun)
        slope_max = math.log(N_r / nr_min) / math.log(1.0 / alpha)
        slope_min = math.log(N_r / nr_max) / math.log(1.0 / alpha)
        lp_results[alpha] = (nr_min, nr_max, slope_min, slope_max)
        print(f"       alpha={alpha:.1f}: E[Nr] in [{nr_min:.3f}, {nr_max:.3f}], chord slope in [{slope_min:.4f}, {slope_max:.4f}]")
    assert lp_results[0.5][3] < 0.871 and lp_results[0.7][3] < 0.757

    # --- 1B. Chebyshev Same-Transit Lemma & Explicit Peak-Weight Condition ---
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

    # Counterexample verifying non-invariance under extreme exposure concentration (arbitrary time-warping):
    w_conc = np.array([0.25, 0.25, 0.25, 0.25])
    W_conc_after = np.cumsum(w_conc[::-1])[::-1] - w_conc
    p_same_conc_m2 = float(1.0 - 2.0 * np.sum(w_conc * W_conc_after))
    assert abs(p_same_conc_m2 - 0.25) < 1e-12
    print(f"     Concentrated-exposure counterexample (4 equal transits, w_max=0.25): P_same(m=2) = {p_same_conc_m2:.4f} (fails uniform bound).")

    D_cal = 1837.0
    uptime = 0.76  # CHIME/FRB Catalog 2 (arXiv:2601.09399)
    D_op = D_cal * uptime  # 1396.12 operational days
    print(f"     Catalog 2 operational days: D_op = {uptime:.2f} * {D_cal:.0f} = {D_op:.2f} (w_max = kappa / D_op)")
    for label, B_use, D_eff, k_obs in [
        ("D_cal=1837 (uniform cal), B=870, N_same=6", B_r77, D_cal, 6),
        ("D_op=1396.12 (kappa=1.0), B=870, N_same=6", B_r77, D_op, 6),
        ("D_op=1396.12 (kappa=1.0), B=874, N_same=6", B_r81, D_op, 6),
        ("D_eff=698.06 (kappa=2.0), B=870, N_same=6", B_r77, D_op / 2.0, 6),
        ("D_eff=465.37 (kappa=3.0), B=870, N_same=6", B_r77, D_op / 3.0, 6),
        ("D_op=1396.12 (kappa=1.0), B=870, N_same=5", B_r77, D_op, 5),
        ("D_op=1396.12 (kappa=1.0), B=870, N_same=4", B_r77, D_op, 4),
    ]:
        mu_max = B_use / (2.0 * D_eff)
        p_bin = float(stats.binom.sf(k_obs - 1, N_r, mu_max / N_r))
        p_poi = float(stats.poisson.sf(k_obs - 1, mu_max))
        z_eq = float(stats.norm.isf(p_bin))
        print(f"       {label:46s}: mu<={mu_max:.4f}, p_Bin<={p_bin:.3e}, p_Poi<={p_poi:.3e} (Z>={z_eq:.2f}s)")
    p_same_baseline = float(stats.binom.sf(5, N_r, (B_r77 / (2.0 * D_op)) / N_r))
    assert p_same_baseline < 1e-6

    kappa_001 = optimize.brentq(lambda kap: float(stats.binom.sf(5, N_r, (kap * B_r77 / (2.0 * D_op)) / N_r)) - 0.001, 1.0, 50.0)
    kappa_01 = optimize.brentq(lambda kap: float(stats.binom.sf(5, N_r, (kap * B_r77 / (2.0 * D_op)) / N_r)) - 0.01, 1.0, 50.0)
    kappa_05 = optimize.brentq(lambda kap: float(stats.binom.sf(5, N_r, (kap * B_r77 / (2.0 * D_op)) / N_r)) - 0.05, 1.0, 50.0)
    # Continuous polar-cap check (delta >= 89.5 deg) under Yamasaki+26 C(0.5 d) definition:
    for m_ncp in (2, 5, 20, 100):
        assert 1.0 - (1.0 - 0.5 / D_op) ** m_ncp <= 0.5 * m_ncp / D_op + 1e-15
    print(f"     Peak-transit concentration tolerance kappa = D_op * w_max: p<=0.001 for kappa<={kappa_001:.2f}, p<=0.01 for kappa<={kappa_01:.2f}, p<=0.05 for kappa<={kappa_05:.2f}")
    assert 8.4 < kappa_05 < 8.6 and 5.7 < kappa_01 < 6.0

    # --- 1C. Generalized Exposure-Window 101-Day Median-Wait Bound ---
    for m_chk in (2, 5, 20):
        U = np.sort(rng.uniform(0.0, 1.0, size=(100000, m_chk)), axis=1)
        dt12 = U[:, 1] - U[:, 0]
        u_chk = 0.1
        emp = float(np.mean(dt12 <= u_chk))
        exact = 1.0 - (1.0 - u_chk) ** m_chk
        assert abs(emp - exact) < 0.005

    u_101 = 101.0 / 1837.0
    grid_t = np.linspace(0.0, 1.0, 50001)
    step_101 = int(round(u_101 * 50000))
    for prof_name, prof_fn in [
        ("uniform", lambda t: t),
        ("power t^1.5", lambda t: t ** 1.5),
        ("seasonal sine", lambda t: t + 0.08 * np.sin(2.0 * np.pi * t)),
        ("piecewise 5.7x jump", lambda t: np.where(t < 0.5, 0.3 * t, 0.15 + 1.7 * (t - 0.5))),
        ("concentrated logistic", lambda t: special.expit(10.0 * (t - 0.5))),
    ]:
        tau_g = prof_fn(grid_t)
        tau_g = (tau_g - tau_g[0]) / (tau_g[-1] - tau_g[0])
        u_max_p = float(np.max(tau_g[step_101:] - tau_g[:-step_101]))
        dtau = np.diff(tau_g)
        tau_shift = np.ones_like(tau_g[:-1])
        tau_shift[:-step_101] = tau_g[step_101:-1]
        for m in (2, 5, 24):
            p_le = 1.0 - float(np.sum(m * ((1.0 - tau_shift) ** (m - 1)) * dtau))
            assert p_le <= 1.0 - (1.0 - u_max_p) ** m + 1e-4, f"Generalized 101-d bound failed on {prof_name}"
    print("[1C] Verified Beta(1, m) uniform law and generalized P(dt12<=dt|m) <= 1-(1-u_max)^m on 5 non-uniform tau(t) profiles.")

    m_worst_870 = None
    for B_lim in (B_r77, B_r81):
        rem = B_lim - 2 * 25 - 4 * 21
        m_lo = rem // 31
        n_hi = rem - m_lo * 31
        m_worst = np.array([2] * 25 + [4] * 21 + [m_lo] * (31 - n_hi) + [m_lo + 1] * n_hi)
        assert len(m_worst) == 77 and int(np.sum(m_worst)) == B_lim
        if B_lim == B_r77:
            m_worst_870 = m_worst.copy()
        probs_w = 1.0 - (1.0 - u_101) ** m_worst
        mu_101 = float(np.sum(probs_w))
        p_pb = pois_binom_sf(probs_w, 39)
        p_hoeff = float(stats.binom.sf(38, 77, mu_101 / 77.0))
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
            f"     Uniform-exposure 101-d test (B_lim={B_lim}, u={u_101:.5f}): "
            f"mu_max={mu_101:.3f}, p_PB={p_pb:.5f} (Z={stats.norm.isf(p_pb):.2f}s), "
            f"Hoeffding p<={p_hoeff:.5f} (Z>={stats.norm.isf(p_hoeff):.2f}s)"
        )
        assert p_pb < 0.007 and p_hoeff < 0.025

    eta_hoeff05 = optimize.brentq(
        lambda eta: float(stats.binom.sf(38, 77, np.sum(1.0 - (1.0 - eta * u_101) ** m_worst_870) / 77.0)) - 0.05,
        1.0,
        3.0,
    )
    eta_pb05 = optimize.brentq(
        lambda eta: pois_binom_sf(1.0 - (1.0 - eta * u_101) ** m_worst_870, 39) - 0.05,
        1.0,
        3.0,
    )
    assert 39.0 >= float(np.sum(1.0 - (1.0 - eta_hoeff05 * u_101) ** m_worst_870)) + 1.0  # Hoeffding condition c >= mu + 1
    print(f"     101-d window concentration tolerance eta = u_max/(101/1837) for p=0.05: Hoeffding eta<={eta_hoeff05:.3f}x, PB eta<={eta_pb05:.3f}x")
    assert 1.08 < eta_hoeff05 < 1.11 and 1.17 < eta_pb05 < 1.21

    # =========================================================================
    # THEOREM 2: EXACT LAPLACE-MELLIN RENEWAL MULTIPLICITY THEOREM
    # =========================================================================
    print("\n" + "=" * 74)
    print("THEOREM 2: LAPLACE-MELLIN RENEWAL THEORY (GAMMA, WEIBULL, HYPEREXPONENTIAL)")
    print("=" * 74)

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

    def gamma_g2(a):
        d2 = special.digamma(2.0 * a) - special.digamma(a)
        d3 = special.digamma(3.0 * a) - special.digamma(2.0 * a)
        d5 = special.digamma(5.0 * a) - special.digamma(4.0 * a)
        p2 = 1.0 - d3 / d2
        p5 = d5 / d2
        p34 = 1.0 - p2 - p5
        return float(2.0 * np.sum(obs_mult * np.log(obs_mult / (N_r * np.array([p2, p34, p5])))))

    a_gof95 = optimize.brentq(lambda a: gamma_g2(a) - stats.chi2.isf(0.05, 2), 1.0, 10.0)
    p2_per = math.log(4.0 / 3.0) / math.log(2.0)
    p34_per = math.log(6.0 / 5.0) / math.log(2.0)
    p5_per = math.log(5.0 / 4.0) / math.log(2.0)
    g2_per = float(2.0 * np.sum(obs_mult * np.log(obs_mult / (N_r * np.array([p2_per, p34_per, p5_per])))))
    print(f"     Regular Gamma(a>1) passes 95% GoF (G2<=5.99) for ALL a >= {a_gof95:.3f} (single timescale; periodic limit a->inf: p2={p2_per:.5f}, G2={g2_per:.2f}, p={stats.chi2.sf(g2_per,2):.3f}).")
    assert 2.5 < a_gof95 < 2.6 and g2_per < 3.2

    w_tr = 0.0022 * 24.0  # 0.0528 hr (Yamasaki+26 <f>_delta = 0.0022)
    rw_hi = 1.5 * w_tr    # 0.0792 at upper end of probed rate range [0.01, 1.5] hr^-1
    p2_pois_rw = 1.0 - (1.0 + rw_hi) * math.exp(-rw_hi)
    for a_reg in (2.545, 10.0, 100.0):
        p2_gam_rw, _ = integrate.quad(
            lambda t: (1.0 - stats.gamma.cdf(t, a_reg, scale=1.0 / a_reg)) * stats.gamma.cdf(rw_hi - t, a_reg, scale=1.0 / a_reg),
            0.0,
            rw_hi,
        )
        xc = optimize.brentq(
            lambda x: integrate.quad(
                lambda t: (1.0 - stats.gamma.cdf(t, a_reg, scale=1.0 / a_reg)) * stats.gamma.cdf(x - t, a_reg, scale=1.0 / a_reg),
                0.0,
                x,
            )[0] - (1.0 - (1.0 + x) * math.exp(-x)),
            0.5,
            3.0,
        )
        print(f"     Anti-clustering check Gamma(a={a_reg:6.3f}): P_gam(N(w)>=2) < P_Pois for 0<r*w<{xc:.3f}; at r=1.5/hr (rw={rw_hi:.4f}), ratio={p2_gam_rw/p2_pois_rw:.2e}")
        assert xc > 1.3 and p2_gam_rw < 0.05 * p2_pois_rw

    # --- 2B. Scale-free Weibull(k) at alpha = 2.00 (both clustered k<1 and regular k>1) ---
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

    ts_wr = np.linspace(-15.0, 15.0, 601)
    us_wr = np.exp(ts_wr)
    for k_reg in [2.0, 5.0]:
        phis = np.array([phi_weibull_scalar(u, k_reg) for u in us_wr])
        I_ge2 = float(integrate.simpson((1.0 - phis) * phis, x=ts_wr))
        I_ge3 = float(integrate.simpson((1.0 - phis) * (phis ** 2), x=ts_wr))
        I_ge5 = float(integrate.simpson((1.0 - phis) * (phis ** 4), x=ts_wr))
        p2 = (I_ge2 - I_ge3) / I_ge2
        p34 = (I_ge3 - I_ge5) / I_ge2
        pge5 = I_ge5 / I_ge2
        g2 = float(2.0 * np.sum(obs_mult * np.log(obs_mult / (N_r * np.array([p2, p34, pge5])))))
        lam_reg = 1.0 / special.gamma(1.0 + 1.0 / k_reg)
        p2_weib_rw, _ = integrate.quad(
            lambda t: math.exp(-((t / lam_reg) ** k_reg)) * (1.0 - math.exp(-(((rw_hi - t) / lam_reg) ** k_reg))),
            0.0,
            rw_hi,
        )
        print(f"     Weibull(k={k_reg:4.2f}, regular): p2={p2:.4f}, p34={p34:.4f}, p>=5={pge5:.4f} | G2={g2:6.2f}, p={stats.chi2.sf(g2,2):.3e} | same-transit ratio={p2_weib_rw/p2_pois_rw:.2e}")
        assert p2 < 0.5 and g2 < 5.991 and p2_weib_rw < 0.05 * p2_pois_rw

    us_mon = np.geomspace(1e-4, 1e4, 25)
    for k_mon in (0.15, 0.30, 0.50, 0.70, 0.90):
        Ws_k = []
        for u in us_mon:
            y, up = phi_and_uphi_weibull(u, k_mon)
            Ws_k.append(y * (1.0 - y) / up)
        assert np.all(np.diff(Ws_k) >= -1e-8), f"W_{k_mon}(u) monotonicity failed!"
    print("     Verified monotonic growth of W_k(u) on u in [1e-4, 1e4] across k in {0.15, 0.30, 0.50, 0.70, 0.90}.")
    assert abs(weib_p2_map[0.5][0] - 0.5505) < 0.001 and weib_p2_map[0.5][4] < 5e-5

    # --- 2C. Two-state hyperexponential (episodic, CV > 1) family at alpha = 2.00 ---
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

    print("[2C] Within the two-state hyperexponential (episodic, CV>1) family at alpha=2.00:")
    for R in [1.0, 10.0, 100.0, 1000.0, 1e4, 1e5]:
        g2, e_opt, p2, p34, pge5 = min_g2_at_R(R)
        print(f"     R={R:8.1f}: eps={e_opt:.3f} (M_ep={1/e_opt:.2f}), (p2,p34,p>=5)=({p2:.4f},{p34:.4f},{pge5:.4f}), G2={g2:.2f}")
    g2_min_inf, _, _, _, _ = min_g2_at_R(1e6)
    logR_gof95 = optimize.brentq(lambda lR: min_g2_at_R(10.0 ** lR)[0] - stats.chi2.isf(0.05, 2), 1.0, 3.0)
    logR_prof95 = optimize.brentq(lambda lR: min_g2_at_R(10.0 ** lR)[0] - (g2_min_inf + stats.chi2.isf(0.05, 1)), 1.0, 4.0)
    logR_prof90 = optimize.brentq(lambda lR: min_g2_at_R(10.0 ** lR)[0] - (g2_min_inf + stats.chi2.isf(0.10, 1)), 1.0, 4.0)
    print(f"     Family-specific contrast bounds (two-state hyperexponential only): R >= {10**logR_gof95:.1f} (95% GoF), R >= {10**logR_prof95:.1f} (95% profile), R >= {10**logR_prof90:.1f} (90% profile)")
    assert 55.0 < 10 ** logR_gof95 < 65.0 and 160.0 < 10 ** logR_prof95 < 185.0

    # =========================================================================
    # THEOREM 3: SOURCE-LEVEL MORPHOLOGICAL DECONVOLUTION (SUN+2026 APPENDIX A)
    # =========================================================================
    print("\n" + "=" * 74)
    print("THEOREM 3: SOURCE-LEVEL MORPHOLOGICAL DECONVOLUTION (arXiv:2601.16048)")
    print("=" * 74)
    N_R_src = 83
    k_R_src = 60
    N_1_src = 3190
    k_1_src_hi = 1319  # conservative upper endpoint of [1315, 1319]
    k_1_src_lo = 1315  # lower endpoint of [1315, 1319]
    f_rep_src = N_R_src / (N_R_src + N_1_src)  # 83 / 3273 = 0.025359
    f_rep_c2 = 83.0 / 3641.0                   # full Catalog 2 = 0.022796

    def analyze_2x2(label, kR, NR, k1, N1, frep_use, independent=True):
        pR = kR / NR
        p1 = k1 / N1
        piC_pt = 1.0 - p1 / pR
        OR_pt = (pR * (1.0 - p1)) / (p1 * (1.0 - pR))
        fr_R = (pR * frep_use) / (pR * frep_use + p1 * (1.0 - frep_use))
        fr_N = ((1.0 - pR) * frep_use) / ((1.0 - pR) * frep_use + (1.0 - p1) * (1.0 - frep_use))
        pM1 = frep_use * pR + (1.0 - frep_use) * p1
        joint = np.array([
            [frep_use * pR, frep_use * (1.0 - pR)],
            [(1.0 - frep_use) * p1, (1.0 - frep_use) * (1.0 - p1)],
        ])
        mi_bits = float(np.sum(joint * np.log2(joint / np.outer([frep_use, 1.0 - frep_use], [pM1, 1.0 - pM1]))))
        if independent:
            p1_hi95 = float(stats.beta.ppf(0.975, k1 + 1, N1 - k1))
            pR_lo95 = float(stats.beta.ppf(0.025, kR, NR - kR + 1))
            piC_bonf = 1.0 - p1_hi95 / pR_lo95
            aR, bR = kR + 0.5, NR - kR + 0.5
            a1, b1 = k1 + 0.5, N1 - k1 + 0.5
            q_lo = float(stats.beta.ppf(1e-12, aR, bR))
            q_hi = float(stats.beta.ppf(1.0 - 1e-12, aR, bR))
            pR_grid = np.linspace(q_lo, q_hi, 2001)
            pdf_R = stats.beta.pdf(pR_grid, aR, bR)
            piC_b95 = float(
                optimize.brentq(
                    lambda x: float(integrate.simpson(stats.beta.sf((1.0 - x) * pR_grid, a1, b1) * pdf_R, x=pR_grid)) - 0.05,
                    -0.5,
                    0.99,
                    xtol=1e-10,
                )
            )
            OR_b95 = float(
                optimize.brentq(
                    lambda o: float(integrate.simpson(stats.beta.sf(pR_grid / (pR_grid + o * (1.0 - pR_grid)), a1, b1) * pdf_R, x=pR_grid)) - 0.05,
                    0.1,
                    20.0,
                    xtol=1e-10,
                )
            )
            table = [[int(kR), int(NR - kR)], [int(k1), int(N1 - k1)]]
            _, p_fish = stats.fisher_exact(table)
            or_ci = stats.contingency.odds_ratio(table).confidence_interval(confidence_level=0.95)
            print(
                f"  [{label:36s}] pR={pR:.4f}, p1={p1:.4f} | pi_C>={piC_pt:.4f} (95%B:{piC_b95:.4f}, Bonf:{piC_bonf:.4f}) | "
                f"OR={OR_pt:5.2f} (95%B>={OR_b95:4.2f}, 95%CI:[{or_ci.low:.2f},{or_ci.high:.2f}]) | "
                f"f_rep:{fr_R*100:.2f}%/{fr_N*100:.2f}% ({fr_R/fr_N:.2f}x) | MI={mi_bits:.5f}b | Fisher p={p_fish:.2e}"
            )
            return piC_pt, piC_b95, piC_bonf, OR_pt, OR_b95, p_fish
        else:
            print(
                f"  [{label:36s}] pR={pR:.4f}, p1={p1:.4f} | pi_C>={piC_pt:.4f} (sub-burst pt only) | "
                f"OR={OR_pt:5.2f} | f_rep:{fr_R*100:.2f}%/{fr_N*100:.2f}% ({fr_R/fr_N:.2f}x) | MI={mi_bits:.5f}b"
            )
            return piC_pt, None, None, OR_pt, None, None

    pR_src_lo95 = float(stats.beta.ppf(0.025, k_R_src, N_R_src - k_R_src + 1))
    pR_src_hi95 = float(stats.beta.ppf(0.975, k_R_src + 1, N_R_src - k_R_src))
    p1_src_hi95 = float(stats.beta.ppf(0.975, k_1_src_hi + 1, N_1_src - k_1_src_hi))
    print(f"Appendix A source-level repeaters: kR={k_R_src}/{N_R_src} = {k_R_src/N_R_src:.4f} (95% CP: [{pR_src_lo95:.4f}, {pR_src_hi95:.4f}])")
    print(f"Appendix A Fig. 9 non-repeaters:   k1 in [{k_1_src_lo}, {k_1_src_hi}]/{N_1_src} (p1 in [{k_1_src_lo/N_1_src:.4f}, {k_1_src_hi/N_1_src:.4f}], 95% CP upper={p1_src_hi95:.4f})")

    piC_src_pt, piC_src_95, piC_src_bonf, OR_src_pt, OR_src_95, p_fish_src = analyze_2x2(
        "App. A source (k1=1319, conserv.)", k_R_src, N_R_src, k_1_src_hi, N_1_src, f_rep_src, True
    )
    analyze_2x2("App. A source (k1=1315, lower end)", k_R_src, N_R_src, k_1_src_lo, N_1_src, f_rep_src, True)
    analyze_2x2("App. A source (Cat 2 f_rep=2.28%)", k_R_src, N_R_src, k_1_src_hi, N_1_src, f_rep_c2, True)
    analyze_2x2("Text-only algebraic upper (1518/3190)", k_R_src, N_R_src, 1518, N_1_src, f_rep_src, True)
    print("  --- Sub-burst-level main-text reference (NOT source-level; bursts within sources are correlated) ---")
    analyze_2x2("Sub-burst main text (1090/1154)", 1090, 1154, 1518, 3373, f_rep_c2, False)
    A_mixed_60 = 64.0 - 2.0 * 11.0
    pR_sub_jensen = (49.0 + 23.0 / (1.0 + A_mixed_60 / 23.0)) / 83.0
    analyze_2x2("Sub-burst Jensen avg (64 atyp)", pR_sub_jensen * 83.0, 83.0, 1518, 3373, f_rep_c2, False)

    frac_flux_c2 = N_1_src / 3558.0  # 0.89657
    piC_c2_adv_pt = frac_flux_c2 * piC_src_pt
    piC_c2_adv_95 = frac_flux_c2 * piC_src_95
    print(f"  Flux-cut coverage: {N_1_src}/3558 = {frac_flux_c2*100:.2f}%; adversarial all-Cat-2 pi_C >= {piC_c2_adv_pt:.4f} (pt), >= {piC_c2_adv_95:.4f} (95% LB)")
    assert piC_src_pt > 0.425 and piC_src_95 > 0.34 and OR_src_pt > 3.65 and p_fish_src < 3e-8

    # =========================================================================
    # THEOREM 4: WITHIN-LPO v2 ONE-OFF SHARE & VOLUMETRIC-RATE BEAMING SQUEEZE
    # =========================================================================
    print("\n" + "=" * 74)
    print("THEOREM 4: WITHIN-LPO v2 ONE-OFF SHARE & VOLUMETRIC BEAMING SQUEEZE")
    print("=" * 74)

    # --- 4A. Within-LPO v2 burst accounting & generative-model share ---
    # Table numbering in compiled arXiv:2610.18710v2 PDF:
    #   Table 1 = polynomial fit (a0, a1, a3, a4); Table 2 = SBI priors;
    #   Table 3 = Bayes factors & posterior 95% CIs; Table 4 = hyperactive counts;
    #   Table 5 = Catalog 1 & Catalog 2 forward predictions (N_rep = 80, N_anr = 105 +/- 22).
    T_lpo_days = float((datetime.date(2023, 9, 15) - datetime.date(2018, 12, 31)).days)  # 1719 days
    T_lpo_hr = T_lpo_days * 24.0  # 41,256 hours
    assert T_lpo_days == 1719.0 and T_lpo_hr == 41256.0

    # Digitized integer multiplicity counts from Fig. 4a of Sirota & Lorimer v2 (arXiv:2610.18710v2):
    # Cross-checked against Table 5 (N_rep = 80, f_rep = 2.3%), Sec. 2.1 (3,854 bursts), Sec. 4.3 (m_max = 35).
    obs_lpo_map = {
        1: 3378, 2: 28, 3: 16, 4: 6, 5: 2, 6: 5, 7: 6, 8: 4, 9: 1,
        11: 1, 12: 1, 13: 1, 14: 1, 15: 1, 17: 1, 18: 3, 20: 1, 34: 1, 35: 1,
    }
    obs_lpo_v = np.array([obs_lpo_map.get(m, 0) for m in range(1, 36)], dtype=np.float64)
    N_rep_lpo = int(np.sum(obs_lpo_v[1:]))                  # 80
    B_rep_lpo = int(np.sum(np.arange(2, 36) * obs_lpo_v[1:]))  # 476
    N_1_lpo = int(obs_lpo_v[0])                             # 3,378
    B_tot_lpo = N_1_lpo + B_rep_lpo                         # 3,854
    f_rep_lpo = N_rep_lpo / (N_1_lpo + N_rep_lpo)           # 80 / 3458 = 2.313%
    assert N_rep_lpo == 80 and B_rep_lpo == 476 and B_tot_lpo == 3854

    # Table 5 LPO latent single-detection repeaters: N_anr = 105 +/- 22 (prose Sec. 4.5/5 also cites ~80)
    N_anr_mean, N_anr_sd = 105.0, 22.0
    B_oo_det = N_1_lpo - N_anr_mean                                    # 3,273
    B_oo_det_lo95 = N_1_lpo - (N_anr_mean + 1.96 * N_anr_sd)           # 3,229.88
    B_oo_det_hi95 = N_1_lpo - (N_anr_mean - 1.96 * N_anr_sd)           # 3,316.12
    f_oo_single = B_oo_det / N_1_lpo                                   # 0.9689
    f_oo_single_sd = N_anr_sd / N_1_lpo                                # 0.0065
    f_oo_3854_pt = B_oo_det / B_tot_lpo                                # 0.8492
    f_oo_3854_sd = N_anr_sd / B_tot_lpo                                # 0.0057
    f_oo_3854_lo95 = B_oo_det_lo95 / B_tot_lpo                         # 0.8381
    f_oo_3854_hi95 = B_oo_det_hi95 / B_tot_lpo                         # 0.8604
    f_oo_3854_prose80 = (N_1_lpo - 80.0) / B_tot_lpo                   # 0.8557
    # Purely from Table 5 rounded 2.3% (without Fig. 4a):
    N_1_tab5 = 80.0 / 0.023 - 80.0                                     # 3,398.3
    f_oo_3854_tab5 = (N_1_tab5 - N_anr_mean) / B_tot_lpo               # 0.8545

    # Restoring the 2 excluded hyperactive repeaters (FRB 20220912A: 373; FRB 20180916B: 113; sum 486):
    B_hyper_excl = 373 + 113                                           # 486
    B_tot_incl_hyper = B_tot_lpo + B_hyper_excl                        # 4,340
    f_oo_incl_hyper_pt = B_oo_det / B_tot_incl_hyper                   # 0.7541
    f_oo_incl_hyper_sd = N_anr_sd / B_tot_incl_hyper                   # 0.0051
    f_oo_incl_hyper_lo95 = B_oo_det_lo95 / B_tot_incl_hyper            # 0.7442
    f_oo_incl_hyper_hi95 = B_oo_det_hi95 / B_tot_incl_hyper            # 0.7641
    # Full Catalog 2 (3,558 singles out of 4,539 bursts) at the same 96.89% single-detection purity:
    f_oo_cat2_all = (3558.0 * f_oo_single) / 4539.0                    # 0.7595
    f_oo_cat2_all_sd = (3558.0 * f_oo_single_sd) / 4539.0              # 0.0051

    # Table 1 declination selection polynomial anchored at P_sel(89.5 deg) = 0.99:
    a0_lpo, a1_lpo, a3_lpo, a4_lpo = 102.0, 9.6, -2.7e-3, 2.0e-5

    def f_poly_lpo(dec_deg):
        return np.maximum(0.0, a0_lpo + a1_lpo * dec_deg + a3_lpo * (dec_deg ** 3) + a4_lpo * (dec_deg ** 4))

    dec_anchor = 89.5
    ratio_anchor = f_poly_lpo(dec_anchor) / math.cos(math.radians(dec_anchor))

    def psel_lpo(dec_deg):
        cos_d = np.cos(np.radians(dec_deg))
        raw = np.where(dec_deg >= dec_anchor, 1.0, (f_poly_lpo(dec_deg) / np.maximum(cos_d, 1e-12)) / ratio_anchor)
        return 0.99 * np.minimum(1.0, raw)

    # 60-node split Gauss-Legendre quadrature over sin(dec) in [sin(-11 deg), 1]:
    sin_min = math.sin(math.radians(-11.0))

    def gl_int(a, b, n):
        x, w = np.polynomial.legendre.leggauss(n)
        return 0.5 * (b - a) * x + 0.5 * (b + a), 0.5 * (b - a) * w

    s1, w1 = gl_int(sin_min, math.sin(math.radians(88.0)), 40)
    s2, w2 = gl_int(math.sin(math.radians(88.0)), math.sin(math.radians(89.5)), 16)
    s3, w3 = gl_int(math.sin(math.radians(89.5)), 1.0, 4)
    s_q = np.concatenate([s1, s2, s3])
    w_q = np.concatenate([w1, w2, w3]) / (1.0 - sin_min)
    p_q_raw = psel_lpo(np.degrees(np.arcsin(s_q)))
    avg_p_raw = float(np.sum(w_q * p_q_raw))

    # Cross-check against 200k-point trapezoid integral:
    decs_ref = np.linspace(-11.0, 90.0, 200001)
    dr_ref = np.radians(decs_ref)
    avg_p_ref = float(np.trapezoid(psel_lpo(decs_ref) * np.cos(dr_ref), dr_ref) / np.trapezoid(np.cos(dr_ref), dr_ref))
    assert abs(avg_p_raw - avg_p_ref) < 2e-5

    f_sky_chime = 0.5 * (1.0 + math.sin(math.radians(11.0)))  # 0.5954
    area_chime_deg2 = 4.0 * math.pi * ((180.0 / math.pi) ** 2) * f_sky_chime
    r_oo_v2 = 175.0
    r_oo_v2_lo = 10.0 ** 2.23
    r_oo_v2_hi = 10.0 ** 2.26
    N_oo_pred_raw = r_oo_v2 * T_lpo_days * avg_p_raw
    avg_p_implied = B_oo_det / (r_oo_v2 * T_lpo_days)  # 0.010880
    ps_scale = avg_p_implied / avg_p_raw               # 0.9528 (matches Fig. 1 unrounded f(89.5)~330 vs 308.8)

    # Catalog-averaged rates of the two excluded hyperactive repeaters at their CHIME declinations:
    r_20220912A = 373.0 / (T_lpo_hr * float(psel_lpo(48.7)) * ps_scale)
    r_20180916B = 113.0 / (T_lpo_hr * float(psel_lpo(65.7)) * ps_scale)

    print(f"[4A] Sirota & Lorimer v2 (arXiv:2610.18710v2, 13 Dec 2026) within-model accounting:")
    print(f"     CHIME sky (delta > -11 deg): f_sky = {f_sky_chime:.4f} ({area_chime_deg2:.0f} deg^2); span = {T_lpo_days:.0f} d ({T_lpo_hr:.0f} hr)")
    print(f"     3,854-burst sample (Fig. 4a & Table 5): N_rep={N_rep_lpo} ({B_rep_lpo} bursts, {B_rep_lpo/B_tot_lpo*100:.2f}%), N_1={N_1_lpo} ({N_1_lpo/B_tot_lpo*100:.2f}%), f_rep={f_rep_lpo*100:.3f}%")
    print(f"     Table 5 LPO latent repeaters N_anr = {N_anr_mean:.0f} +/- {N_anr_sd:.0f} -> B_oo,det = {B_oo_det:.0f} +/- {N_anr_sd:.0f} ({f_oo_single*100:.2f}% +/- {f_oo_single_sd*100:.2f}% of singles)")
    print(f"     Within-sample one-off burst share (3,854 bursts, m<=35): {f_oo_3854_pt*100:.2f}% +/- {f_oo_3854_sd*100:.2f}% (95% CI [{f_oo_3854_lo95*100:.2f}%, {f_oo_3854_hi95*100:.2f}%]; Table-5-only: {f_oo_3854_tab5*100:.2f}%; prose N_anr=80: {f_oo_3854_prose80*100:.2f}%)")
    print(f"     Restoring 2 excluded hyperactives (+{B_hyper_excl} -> {B_tot_incl_hyper} bursts): {f_oo_incl_hyper_pt*100:.2f}% +/- {f_oo_incl_hyper_sd*100:.2f}% (95% CI [{f_oo_incl_hyper_lo95*100:.2f}%, {f_oo_incl_hyper_hi95*100:.2f}%]; full Cat 2 4,539 bursts: {f_oo_cat2_all*100:.2f}%)")
    print(f"     Table 1 P_sel(delta) (anchor 89.5 deg, max 0.99): <P_sel>={avg_p_raw:.5f} (ref={avg_p_ref:.5f}); r_oo*T*<P_sel>={N_oo_pred_raw:.1f} vs B_oo,det={B_oo_det:.0f} (implied <P_sel>={avg_p_implied:.5f})")
    print(f"     Excluded hyperactive catalog-avg rates: FRB 20220912A ~ {r_20220912A:.2f} hr^-1 (dec=48.7 deg), FRB 20180916B ~ {r_20180916B:.2f} hr^-1 (dec=65.7 deg)")
    print(f"     [WITHDRAWN] Previous 293.9/525 = 56.0% claim withdrawn: r_oo={r_oo_v2:.1f} day^-1 (95% CI [{r_oo_v2_lo:.1f}, {r_oo_v2_hi:.1f}]) is at CHIME meridian threshold, NOT Cat 1's F0=5 Jy ms / tau<10 ms / DM>100 selection.")
    assert 0.84 < f_oo_3854_pt < 0.86 and 0.75 < f_oo_incl_hyper_pt < 0.76

    # Verify burst-level vs source-level thinning at posterior ridge point (mu=-8.0, sig=2.0, logN=4.4),
    # and confirm burst-level linearity E[B_rep,det] = <P_sel> * T_obs * R_rep,sky despite nonlinear source P(K>=2):
    gh_x, gh_w = np.polynomial.hermite.hermgauss(48)
    z_q = math.sqrt(2.0) * gh_x
    w_z = gh_w / math.sqrt(math.pi)
    p_use = np.minimum(0.99, p_q_raw * ps_scale)
    avg_p = float(np.sum(w_q * p_use))

    def check_thinning(mu, sig, logN):
        N = 10.0 ** logN
        r = 10.0 ** (mu + sig * z_q)
        lam_b = r[:, None] * T_lpo_hr * p_use[None, :]
        p0_b = np.exp(-np.minimum(lam_b, 700.0))
        p1_b = np.where(lam_b < 700.0, lam_b * p0_b, 0.0)
        n_rep_b = N * float(np.sum(w_z * np.dot(1.0 - p0_b - p1_b, w_q)))
        n_anr_b = N * float(np.sum(w_z * np.dot(p1_b, w_q)))
        # Verify burst-level linearity for any rate r (using a capped rate r_test = 0.05 hr^-1):
        b_det_test = float(np.sum(w_q * (0.05 * T_lpo_hr * p_use)))
        b_lin_test = 0.05 * T_lpo_hr * avg_p
        assert abs(b_det_test - b_lin_test) < 1e-12
        # Contrast with nonlinear source detection probability:
        p_src_avg = float(np.sum(w_q * (1.0 - np.exp(-0.05 * T_lpo_hr * p_use))))
        p_src_lin = 1.0 - math.exp(-0.05 * T_lpo_hr * avg_p)
        assert abs(p_src_avg - p_src_lin) > 0.01  # strictly nonlinear in P_sel(delta)
        lam_s = r * T_lpo_hr
        p0_s = np.exp(-np.minimum(lam_s, 700.0))
        p1_s = np.where(lam_s < 700.0, lam_s * p0_s, 0.0)
        n_rep_s = N * avg_p * float(np.sum(w_z * (1.0 - p0_s - p1_s)))
        n_anr_s = N * avg_p * float(np.sum(w_z * p1_s))
        return n_rep_b, n_anr_b, n_rep_s, n_anr_s

    nr_b, na_b, nr_s, na_s = check_thinning(-8.0, 2.0, 4.4)
    print(f"     Thinning check at (mu=-8.0, sig=2.0, logN=4.4): burst-level gives N_rep={nr_b:.1f}, N_anr={na_b:.1f} (matches Table 5: 80+/-14, 105+/-22); source-level gives N_rep={nr_s:.1f}, N_anr={na_s:.1f} (fails by ~7x)")
    assert 65.0 < nr_b < 95.0 and nr_s < 20.0

    # Discretized Poisson-histogram LPO v2 posterior over Table 2 prior with full 1D marginalization
    # over log10(r_oo) (including N_1 = 3,378 Poisson variance; verifies invariance to P_sel normalization):
    ms_lpo = np.arange(1, 36, dtype=np.float64)
    log_fact_lpo = special.gammaln(ms_lpo + 1.0)
    obs_rep_lpo = obs_lpo_v[1:]
    u1_grid = np.linspace(float(N_1_lpo) - 6.0 * math.sqrt(float(N_1_lpo)), float(N_1_lpo) + 6.0 * math.sqrt(float(N_1_lpo)), 81)
    log_pois_u1 = float(N_1_lpo) * np.log(u1_grid) - u1_grid - special.gammaln(float(N_1_lpo) + 1.0)
    log_pois_u1 -= float(np.max(log_pois_u1))
    pois_u1_exp = np.exp(log_pois_u1)

    def solve_lpo_posterior(p_vec, run_mc=True):
        ap = float(np.sum(w_q * p_vec))
        mus = np.linspace(-9.0, -3.5, 45)
        sigs = np.linspace(0.8, 2.6, 37)
        logNs = np.linspace(3.0, 5.2, 45)
        sum_obs_rep = float(np.sum(obs_rep_lpo))
        recs = []
        for mu in mus:
            mu_ln = mu * math.log(10.0)
            for sig in sigs:
                sig_ln = sig * math.log(10.0)
                r = 10.0 ** (mu + sig * z_q)
                lam = r[:, None] * T_lpo_hr * p_vec[None, :]
                log_lam = np.log(np.maximum(lam, 1e-300))
                log_pm = ms_lpo[None, None, :] * log_lam[:, :, None] - lam[:, :, None] - log_fact_lpo[None, None, :]
                pm = np.exp(np.clip(log_pm, -700.0, 0.0))
                mean_pm = np.tensordot(w_z, np.tensordot(pm, w_q, axes=([1], [0])), axes=([0], [0]))
                p0 = np.exp(-np.minimum(lam, 700.0))
                phyp = special.gammainc(36.0, lam)
                n_rep1 = float(np.sum(w_z * np.dot(1.0 - p0 - pm[:, :, 0], w_q)))
                n_hyp1 = float(np.sum(w_z * np.dot(phyp, w_q)))
                n_anr1 = float(mean_pm[0])
                E_rep_unit = mean_pm[1:]
                b_all_le35_1 = float(np.sum(ms_lpo * mean_pm))
                R_sky1_le35 = 24.0 * float(np.sum(w_z * r * np.dot(1.0 - phyp, w_q)))
                R_mean1_uncap = 24.0 * math.exp(mu_ln + 0.5 * sig_ln ** 2)
                zc15 = (math.log(1.5) - mu_ln) / sig_ln
                zc10 = (math.log(10.0) - mu_ln) / sig_ln
                R_c15 = R_mean1_uncap * float(special.ndtr(zc15 - sig_ln))
                R_c10 = R_mean1_uncap * float(special.ndtr(zc10 - sig_ln))

                Ns = 10.0 ** logNs
                n_anrs = Ns * n_anr1
                valid = n_anrs < float(u1_grid[0]) - 1.0
                if not np.any(valid):
                    continue
                Ns_v = Ns[valid]
                logNs_v = logNs[valid]
                n_anrs_v = n_anrs[valid]
                E_oo_mat = u1_grid[None, :] - n_anrs_v[:, None]
                log_marg_1 = np.log(np.sum(pois_u1_exp[None, :] / E_oo_mat, axis=1))
                c_unit = float(np.sum(obs_rep_lpo * np.log(np.maximum(E_rep_unit, 1e-300))))
                sum_E_unit = float(np.sum(E_rep_unit))
                lls = sum_obs_rep * np.log(Ns_v) + c_unit - Ns_v * sum_E_unit + log_marg_1
                for j in range(len(Ns_v)):
                    N = float(Ns_v[j])
                    recs.append((
                        float(lls[j]), mu, sig, float(logNs_v[j]),
                        float(n_anrs_v[j]), N * n_rep1, N * n_hyp1, N * b_all_le35_1,
                        N * R_sky1_le35, N * R_c15, N * R_c10, N * R_mean1_uncap,
                    ))
        arr = np.array(recs)
        w = np.exp(arr[:, 0] - np.max(arr[:, 0]))
        w /= np.sum(w)

        def wq_stats(v):
            idx = np.argsort(v)
            vv, ww = v[idx], w[idx]
            c = np.cumsum(ww)
            return tuple(float(np.interp(q, c, vv)) for q in (0.025, 0.16, 0.5, 0.84, 0.975))

        # Joint 4D posterior draws including conditional E_oo ~ p(u1 | N_1, N_anr) (captures N_1 Poisson variance):
        rng_4d = np.random.default_rng(261018711)
        n_4d = 20000
        idx_4d = rng_4d.choice(len(arr), size=n_4d, p=w)
        n_anr_4d = arr[idx_4d, 4]
        E_oo_4d = np.empty(n_4d)
        for ii in range(n_4d):
            pu = pois_u1_exp / (u1_grid - n_anr_4d[ii])
            pu /= np.sum(pu)
            E_oo_4d[ii] = float(rng_4d.choice(u1_grid, p=pu)) - n_anr_4d[ii]
        r_oo_4d = E_oo_4d / (T_lpo_days * ap)
        log_roo_4d = np.log10(r_oo_4d)

        def pct_stats(v):
            return tuple(float(x) for x in np.percentile(v, [2.5, 16, 50, 84, 97.5]))

        out = {
            "log_roo": pct_stats(log_roo_4d),
            "N_anr": wq_stats(arr[:, 4]),
            "N_hyp": wq_stats(arr[:, 6]),
            "f_det_le35": pct_stats(E_oo_4d / (E_oo_4d + arr[idx_4d, 7])),
            "f_sky_le35": pct_stats(r_oo_4d / (r_oo_4d + arr[idx_4d, 8])),
            "f_sky_c15": pct_stats(r_oo_4d / (r_oo_4d + arr[idx_4d, 9])),
            "f_sky_c10": pct_stats(r_oo_4d / (r_oo_4d + arr[idx_4d, 10])),
            "f_sky_uncap": pct_stats(r_oo_4d / (r_oo_4d + arr[idx_4d, 11])),
        }
        if run_mc:
            rng_lpo = np.random.default_rng(261018710)
            n_draws = 4000
            idxs = rng_lpo.choice(len(arr), size=n_draws, p=w)
            f_real_all = np.empty(n_draws)
            f_real_c15 = np.empty(n_draws)
            f_real_c10 = np.empty(n_draws)
            f_real_nh = np.empty(n_draws)
            f_det_nh = np.empty(n_draws)
            n_hyp_mc = np.empty(n_draws, dtype=np.int64)
            scale_rel = ap / avg_p_raw
            for ii, idx in enumerate(idxs):
                _, mu, sig, logN, n_anr_i = arr[idx, :5]
                N = int(round(10.0 ** logN))
                pu = pois_u1_exp / (u1_grid - n_anr_i)
                pu /= np.sum(pu)
                E_oo_i = float(rng_lpo.choice(u1_grid, p=pu)) - n_anr_i
                r_oo = E_oo_i / (T_lpo_days * ap)
                r_hr = 10.0 ** rng_lpo.normal(mu, sig, size=N)
                sin_d = rng_lpo.uniform(sin_min, 1.0, size=N)
                ps = np.minimum(0.99, psel_lpo(np.degrees(np.arcsin(sin_d))) * scale_rel)
                k = rng_lpo.poisson(np.minimum(r_hr * T_lpo_hr * ps, 1e9))
                n_oo_d = rng_lpo.poisson(r_oo * T_lpo_days * ap)
                R_all = float(np.sum(r_hr) * 24.0)
                R_c15 = float(np.sum(r_hr[r_hr <= 1.5]) * 24.0)
                R_c10 = float(np.sum(r_hr[r_hr <= 10.0]) * 24.0)
                R_nh = float(np.sum(r_hr[k <= 35]) * 24.0)
                B_nh = int(np.sum(k[k <= 35]))
                f_real_all[ii] = r_oo / (r_oo + R_all)
                f_real_c15[ii] = r_oo / (r_oo + R_c15)
                f_real_c10[ii] = r_oo / (r_oo + R_c10)
                f_real_nh[ii] = r_oo / (r_oo + R_nh)
                f_det_nh[ii] = n_oo_d / (n_oo_d + B_nh)
                n_hyp_mc[ii] = int(np.sum(k > 35))
            out["mc_det_nh"] = pct_stats(f_det_nh)
            out["mc_sky_nh"] = pct_stats(f_real_nh)
            out["mc_sky_c15"] = pct_stats(f_real_c15)
            out["mc_sky_c10"] = pct_stats(f_real_c10)
            out["mc_sky_uncap"] = pct_stats(f_real_all)
            out["mc_hyp_bins"] = (
                float(np.mean(n_hyp_mc == 0)),
                float(np.mean((n_hyp_mc >= 1) & (n_hyp_mc <= 4))),
                float(np.mean((n_hyp_mc >= 5) & (n_hyp_mc <= 10))),
                float(np.mean((n_hyp_mc >= 11) & (n_hyp_mc <= 15))),
                float(np.mean(n_hyp_mc > 15)),
            )
        return out

    lpo_cal = solve_lpo_posterior(p_use, run_mc=True)
    lpo_raw = solve_lpo_posterior(p_q_raw, run_mc=False)
    # Selection-cancellation invariance check between raw Table 1 and calibrated P_sel:
    assert abs(lpo_cal["f_det_le35"][2] - lpo_raw["f_det_le35"][2]) < 0.002
    assert abs(lpo_cal["f_sky_le35"][2] - lpo_raw["f_sky_le35"][2]) < 0.002

    print("     Discretized 4D Poisson-histogram LPO v2 posterior (verified invariant to <0.2% between raw & calibrated P_sel):")
    print(f"       Posterior checks: log10(r_oo)={lpo_cal['log_roo'][2]:.4f} [{lpo_cal['log_roo'][0]:.4f}, {lpo_cal['log_roo'][4]:.4f}] (Table 3: [2.23, 2.26]), N_anr={lpo_cal['N_anr'][2]:.1f} [{lpo_cal['N_anr'][0]:.1f}, {lpo_cal['N_anr'][4]:.1f}], N_hyp(>35)={lpo_cal['N_hyp'][2]:.2f} [{lpo_cal['N_hyp'][0]:.2f}, {lpo_cal['N_hyp'][4]:.2f}]")
    hb = lpo_cal["mc_hyp_bins"]
    print(f"       Table 4 disjoint hyperactive bins (0 / 1-4 / 5-10 / 11-15 / >15): {hb[0]:.2f} / {hb[1]:.2f} / {hb[2]:.2f} / {hb[3]:.2f} / {hb[4]:.2f}")
    for lbl, st in [
        ("f_oo,det (K<=35, analytic)", lpo_cal["f_det_le35"]),
        ("f_oo,sky (K<=35, analytic)", lpo_cal["f_sky_le35"]),
        ("f_oo,sky (r<=1.5/hr, ens mean)", lpo_cal["f_sky_c15"]),
        ("f_oo,sky (r<=10/hr, ens mean)", lpo_cal["f_sky_c10"]),
        ("f_oo,sky (uncapped, ens mean)", lpo_cal["f_sky_uncap"]),
        ("f_oo,sky (r<=1.5/hr, finite-N)", lpo_cal["mc_sky_c15"]),
        ("f_oo,sky (r<=10/hr, finite-N)", lpo_cal["mc_sky_c10"]),
        ("f_oo,sky (uncapped, finite-N)", lpo_cal["mc_sky_uncap"]),
    ]:
        print(f"       {lbl:32s}: med={st[2]*100:5.2f}%, 68%=[{st[1]*100:5.2f}%, {st[3]*100:5.2f}%], 95%=[{st[0]*100:5.2f}%, {st[4]*100:5.2f}%]")

    f_lpo_cap15_med = lpo_cal["f_sky_c15"][2]
    f_lpo_cap15_lo95 = lpo_cal["f_sky_c15"][0]
    assert 0.84 < lpo_cal["f_det_le35"][2] < 0.86
    assert 2.22 < lpo_cal["log_roo"][0] < 2.235 and 2.255 < lpo_cal["log_roo"][4] < 2.265
    assert 0.68 < f_lpo_cap15_med < 0.72 and 0.50 < f_lpo_cap15_lo95 < 0.54

    # --- 4B. Schechter volumetric rate R_FRB(>E) with Shin et al. (2023) uncertainties ---
    R39_med = 7.3e4      # Gpc^-3 yr^-1 (Shin et al. 2023, arXiv:2207.14316)
    gamma_med = -1.3
    E_char_med = 2.38e41

    def upper_sch(E_cut, gam=gamma_med, Echar=E_char_med):
        a = E_cut / Echar
        val, _ = integrate.quad(lambda s: np.exp((gam + 1.0) * s - np.exp(s)), math.log(a), math.log(a + 50.0), epsrel=1e-11)
        return float(val)

    I39_med = upper_sch(1e39)

    def R_frb_med(E_cut):
        return R39_med * upper_sch(E_cut) / I39_med

    rng_t4 = np.random.default_rng(4018004)
    N_mc = 100000

    def sample_split_ln(med, ep, em):
        z = rng_t4.normal(size=N_mc)
        sp = math.log((med + ep) / med)
        sm = math.log(med / (med - em))
        return med * np.exp(np.where(z >= 0, sp * z, sm * z))

    em_R39 = math.hypot(3.8e4, 1.8e4)
    ep_R39 = math.hypot(8.8e4, 2.0e4)
    sm_R39 = math.log(7.3e4 / (7.3e4 - em_R39))
    R39_lo90_exact = 7.3e4 * math.exp(sm_R39 * float(stats.norm.ppf(0.10)))
    R39_lo95_exact = 7.3e4 * math.exp(sm_R39 * float(stats.norm.ppf(0.05)))

    R39_mc = sample_split_ln(7.3e4, ep_R39, em_R39)
    z_g = rng_t4.normal(size=N_mc)
    gam_mc = np.clip(-1.3 + np.where(z_g >= 0, 0.7 * z_g, 0.4 * z_g), -2.5, -0.1)
    Echar_mc = sample_split_ln(2.38e41, 5.35e41, 1.64e41)
    gl_x, gl_w = np.polynomial.legendre.leggauss(48)

    def sch_vec(E_val):
        a = E_val / Echar_mc
        lo = np.log(a)
        hi = np.log(a + 40.0)
        mid = 0.5 * (lo + hi)[:, None]
        half = 0.5 * (hi - lo)[:, None]
        s = mid + half * gl_x[None, :]
        return np.sum(np.exp((gam_mc[:, None] + 1.0) * s - np.exp(s)) * gl_w[None, :], axis=1) * half[:, 0]

    Ipiv_mc = sch_vec(1e39)
    print("\n[4B] Schechter volumetric rate R_FRB(>E) with Shin+23 uncertainties (100k MC; analytic split-lognormal at 10^39):")
    print(f"     Analytic split-lognormal at E > 10^39.0 erg: 90%-LB={R39_lo90_exact:.2e}, 95%-LB={R39_lo95_exact:.2e} Gpc^-3 yr^-1")
    R_lo90_map = {}
    for logE in [39.0, 39.5, 40.0, 40.5, 41.0, 41.5]:
        R_s = R39_mc * (sch_vec(10.0 ** logE) / Ipiv_mc)
        r_m = R_frb_med(10.0 ** logE)
        r_10 = float(np.percentile(R_s, 10))
        r_05 = float(np.percentile(R_s, 5))
        R_lo90_map[logE] = r_10
        print(f"     E > 10^{logE:4.1f} erg: med={r_m:.2e}, MC-med={np.median(R_s):.2e}, 90%-LB={r_10:.2e}, 95%-LB={r_05:.2e} Gpc^-3 yr^-1")
    assert abs(R_lo90_map[39.0] - R39_lo90_exact) / R39_lo90_exact < 0.015

    # Joint exclusion tables:
    # (1) Source-level Branch 1 representative: f_cat_burst = (3558/4539) * pi_C,src
    # (2) Source-level Branch 1 adversarial flux-cut LB: f_cat_burst = (3190/4539) * pi_C,src
    # (3) LPO v2 Catalog-2 observed (restoring 2 excluded hyperactives): f_cat_burst = 3273/4340 = 0.7541 (95% LB 0.7442)
    # (4) LPO v2 3,854-burst sample (m <= 35): f_cat_burst = 3273/3854 = 0.8492 (95% LB 0.8381)
    # (5) Within-LPO v2 generative model (rate-capped r <= 1.5 hr^-1): median 0.6970 (95% LB 0.5143)
    f_oneoff_c2 = 3558.0 / 4539.0
    f_cat_rep_pt = f_oneoff_c2 * piC_src_pt
    f_cat_rep_95 = f_oneoff_c2 * piC_src_95
    f_cat_adv_pt = (N_1_src / 4539.0) * piC_src_pt
    f_cat_adv_95 = (N_1_src / 4539.0) * piC_src_95

    progenitors = [
        ("CCSNe (Frohmaier+21, med, h70=1)", 9.10e4),
        ("CCSNe (Frohmaier+21, +1sig, h70=1)", 10.66e4),
        ("Magnetars (Beniamini+19, 0.4*CCSN)", 0.4 * 9.10e4),
        ("Type Ia SNe (Frohmaier+19, med)", 2.43e4),
        ("BNS mergers (GWTC-3 90% upper)", 1700.0),
        ("NSBH mergers (GWTC-3 90% upper)", 140.0),
        ("BBH mergers (GWTC-3 z=0.2 90% up)", 44.0),
    ]
    R39_lo90 = R39_lo90_exact
    h70_cube = (67.4 / 70.0) ** 3  # 0.8927 Planck18 scaling note for SN rates

    def print_prog_table(title, fc_pt, fc_cons):
        print(f"\n{title} (f_cat_burst = {fc_pt:.4f} pt, {fc_cons:.4f} conservative):")
        print("Progenitor                           | max_fcat(1e39,iso) | min_fb(pt) | min_fb(cons,90%R) | E_split(iso,pt) | E_split(fb=0.1,pt)")
        for pname, Rp in progenitors:
            max_f = min(1.0, Rp / R39_med)
            min_fb_pt = fc_pt * R39_med / Rp
            min_fb_cons = fc_cons * R39_lo90 / Rp

            def solve_esplit(fb):
                target = Rp * fb / fc_pt
                if target >= R39_med:
                    return "<10^39.00"
                le = optimize.brentq(lambda x: R_frb_med(10.0 ** x) - target, 39.0, 42.5)
                return f"10^{le:.2f}"

            print(f"  {pname:36s} |       {max_f:6.4f}       |  {min_fb_pt:7.3f}   |      {min_fb_cons:7.3f}      |    {solve_esplit(1.0):>9s}    |      {solve_esplit(0.1):>9s}")

    print_prog_table("Source-level Branch 1 (representative 3558/4539)", f_cat_rep_pt, f_cat_rep_95)
    print_prog_table("Source-level Branch 1 (adversarial flux-cut 3190/4539)", f_cat_adv_pt, f_cat_adv_95)
    print_prog_table("LPO v2 Catalog-2 observed (incl. 2 excluded hyperactives, 3273/4340)", f_oo_incl_hyper_pt, f_oo_incl_hyper_lo95)
    print_prog_table("LPO v2 3,854-burst sample (non-hyperactive m<=35, 3273/3854)", f_oo_3854_pt, f_oo_3854_lo95)
    print_prog_table("Within-LPO v2 generative model (rate-capped r <= 1.5 hr^-1)", f_lpo_cap15_med, f_lpo_cap15_lo95)
    print(f"\nNote: Rescaling Frohmaier+19/21 SN rates from h70=1 to Planck18 (H0=67.4, h70^3={h70_cube:.4f}) tightens SN min_fb by {(1.0/h70_cube - 1.0)*100:.1f}%.")

    # Differential energy-function / threshold-transfer Malmquist sensitivity:
    # f_cat,vol(>10^39) = f_cat,obs / [f_cat,obs + B * (1 - f_cat,obs)], B = <V_eff>_cat / <V_eff>_rep.
    def mean_vmax_eucl(gam, Echar, E0=1e39):
        a = E0 / Echar
        num, _ = integrate.quad(lambda s: np.exp((gam + 2.5) * s - np.exp(s)), math.log(a), math.log(a + 50.0), epsrel=1e-11)
        den, _ = integrate.quad(lambda s: np.exp((gam + 1.0) * s - np.exp(s)), math.log(a), math.log(a + 50.0), epsrel=1e-11)
        return ((Echar / E0) ** 1.5) * num / den

    v_base = mean_vmax_eucl(gamma_med, E_char_med)
    B_gam17 = v_base / mean_vmax_eucl(-1.7, E_char_med)
    B_gam20 = v_base / mean_vmax_eucl(-2.0, E_char_med)
    B_oo10 = mean_vmax_eucl(-1.0, E_char_med) / v_base
    B_ec2 = v_base / mean_vmax_eucl(gamma_med, E_char_med / 2.0)
    B_ec5 = v_base / mean_vmax_eucl(gamma_med, E_char_med / 5.0)
    print("\n[4C] Threshold-transfer / differential energy-function sensitivity (B = <V_eff>_cat / <V_eff>_rep):")
    print(f"     Euclidean Schechter B vs Shin+23 baseline (gamma=-1.3, E_c=2.38e41): rep gamma=-1.7 -> B={B_gam17:.2f}, rep gamma=-2.0 -> B={B_gam20:.2f}, oo gamma=-1.0 -> B={B_oo10:.2f}, E_c,rep=E_c/2 -> B={B_ec2:.2f}, E_c/5 -> B={B_ec5:.2f}")
    fmax_bns_med = 1700.0 / R39_med
    fmax_bns_cons = 1700.0 / R39_lo90
    print("     Isotropic BNS viability threshold B_crit (R_BNS<=1,700) & min_fb at B=3, B=10:")
    for lbl, f_pt, f_cs in [
        ("Branch 1 rep (33.55% / 27.30%)", f_cat_rep_pt, f_cat_rep_95),
        ("Branch 1 adv (30.08% / 24.47%)", f_cat_adv_pt, f_cat_adv_95),
        ("LPO Cat 2 obs (75.41% / 74.42%)", f_oo_incl_hyper_pt, f_oo_incl_hyper_lo95),
        ("LPO 3,854 obs (84.92% / 83.81%)", f_oo_3854_pt, f_oo_3854_lo95),
        (f"LPO gen r<=1.5 ({f_lpo_cap15_med*100:.2f}% / {f_lpo_cap15_lo95*100:.2f}%)", f_lpo_cap15_med, f_lpo_cap15_lo95),
    ]:
        B_crit_med = (f_pt / (1.0 - f_pt)) * ((1.0 - fmax_bns_med) / fmax_bns_med)
        B_crit_cons = (f_cs / (1.0 - f_cs)) * ((1.0 - fmax_bns_cons) / fmax_bns_cons)
        fb_B3_med = (f_pt / (f_pt + 3.0 * (1.0 - f_pt))) * R39_med / 1700.0
        fb_B3_cons = (f_cs / (f_cs + 3.0 * (1.0 - f_cs))) * R39_lo90 / 1700.0
        fb_B10_med = (f_pt / (f_pt + 10.0 * (1.0 - f_pt))) * R39_med / 1700.0
        fb_B10_cons = (f_cs / (f_cs + 10.0 * (1.0 - f_cs))) * R39_lo90 / 1700.0
        print(f"       {lbl:32s}: B_crit={B_crit_med:6.1f} (med), {B_crit_cons:5.1f} (cons) | B=3: min_fb={fb_B3_med:5.2f} ({fb_B3_cons:4.2f} cons) | B=10: min_fb={fb_B10_med:5.2f} ({fb_B10_cons:4.2f} cons)")
    assert B_gam17 > 3.5 and B_gam20 > 9.5

    # Key assertions on BNS exclusion under source-level Branch 1 and self-consistent within-LPO v2 regimes:
    assert 1700.0 / R39_med < 0.024
    assert f_cat_rep_95 * R39_lo90 / 1700.0 > 3.5
    assert f_cat_adv_95 * R39_lo90 / 1700.0 > 3.2
    assert f_oo_incl_hyper_lo95 * R39_lo90 / 1700.0 > 10.0
    assert f_oo_3854_lo95 * R39_lo90 / 1700.0 > 11.5
    assert f_lpo_cap15_lo95 * R39_lo90 / 1700.0 > 7.0

    print("\nALL ASSERTIONS PASSED SUCCESSFULLY.")


if __name__ == "__main__":
    main()
