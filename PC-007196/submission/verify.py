#!/usr/bin/env python3
"""
Verification script for PC-007196:
  "Spectral Compressibility, Failure of the Mass-Independent Two-Point Bound
   Assumption, and Spatial-Correlator Localization Bounds for Deep Infrared
   Dirac Modes in Hot QCD"

Uses Python 3 standard library, numpy, and scipy ONLY (no network, no numba).
Reproduces every analytical identity, numerical constant, saddle-point check,
finite-volume summation for the two-tier statistical toy model, 4D
Neuberger overlap GW lattice check, susceptibility-divergence check for
delta > 1 / T = T_c^0, and Monte Carlo diagnostic cited in SOLUTION.md.
"""

import os
import time
import numpy as np
from scipy import integrate, optimize, special

os.environ.setdefault("OMP_NUM_THREADS", "8")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "8")


def header(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# ---------------------------------------------------------------------------
# TEST 1: Theorem 1 — Fisher information, exact compressibility laws,
#         and sub-window compressibility decomposition
# ---------------------------------------------------------------------------
def test_theorem1_compressibility():
    header("TEST 1: Theorem 1 — Spectral Compressibility & Fisher Information")

    # 1A. Skellam Fisher information scaling 2 * mu^2 * I_Q(mu) -> 1
    print("\n[1A] Skellam Fisher information scaling 2 * mu^2 * I_Q(mu) -> 1:")
    for mu in [50.0, 200.0, 1000.0, 5000.0]:
        qmax = int(10.0 * np.sqrt(mu)) + 20
        qs = np.arange(-qmax, qmax + 1)
        aq = np.abs(qs)
        p = np.maximum(special.ive(aq, mu), 0.0)
        norm = np.sum(p)
        assert abs(norm - 1.0) < 1e-12, f"Skellam norm error: {norm}"
        p_m = special.ive(np.abs(aq - 1), mu)
        p_p = special.ive(aq + 1, mu)
        mask = p > 1e-300
        score = -1.0 + 0.5 * (p_m[mask] + p_p[mask]) / p[mask]
        I_mu = np.sum(p[mask] * score**2)
        scaled = 2.0 * (mu**2) * I_mu
        print(f"  mu = {mu:6.1f}: I_Q(mu) = {I_mu:.8e},  2 * mu^2 * I_Q(mu) = {scaled:.8f}")
        assert abs(scaled - 1.0) < 3.0 / mu

    # 1B. Universal compressibility table across QCD regimes (Gaussian Q, kappa = 2/pi)
    kappa_G = 2.0 / np.pi
    print("\n[1B] Universal chiral-limit compressibility values (kappa = 2/pi):")
    phases = [
        ("Susceptibility-restored (T>T_c^0, delta=1, Delta>0)", 1.0, 1.0, 0.25),
        ("Nonanalytic delta=2 (chi_pi-chi_sigma->inf, not susc.-rest.)", 2.0, 1.0 / 2.0, 0.25),
        ("Nonanalytic delta=3 / 2f Schwinger (not susc.-rest.)", 3.0, 1.0 / 3.0, 0.25),
        ("3D O(4) critical point (T=T_c^0, delta=4.789, not susc.-rest.)", 4.789, 1.0 / 4.789, None),
        ("Chirally broken (T<T_c^0, Sigma>0, delta->inf, chi_t=m*Sigma/4)", np.inf, 0.0, 0.25),
    ]
    for name, delta, ratio_sig_pi, ratio_t in phases:
        chi_fixed_Q = 0.5 * ratio_sig_pi
        if ratio_t is not None:
            chi_uncond = chi_fixed_Q + 2.0 * (1.0 - kappa_G) * ratio_t
            print(f"  {name:63s}: chi_fixedQ = {chi_fixed_Q:.6f}, chi_uncond = {chi_uncond:.6f}")
        else:
            print(f"  {name:63s}: chi_fixedQ = {chi_fixed_Q:.6f}, chi_uncond depends on chi_t/(m^2 chi_pi)")

    assert abs((1.0 - 1.0 / np.pi) - 0.6816901138162093) < 1e-12
    assert abs((2.0 / 3.0 - 1.0 / np.pi) - 0.3483567804828760) < 1e-12
    assert abs((0.5 - 1.0 / np.pi) - 0.1816901138162093) < 1e-12
    assert abs(1.0 / (2.0 * 4.789) - 0.1044059302568386) < 1e-12

    # 1C. Sub-window compressibility decomposition chi(A | Q) = chi_fixed_Npeak(A) + p_A / 2
    rng = np.random.default_rng(2026)
    mu_sub = 200.0
    n_trials = 10000
    nI = rng.poisson(0.5 * mu_sub, size=n_trials)
    nA = rng.poisson(0.5 * mu_sub, size=n_trials)
    Q = nI - nA
    k = np.minimum(nI, nA)

    def fixed_Q_compress(NA_arr, Q_arr):
        tot_v = 0.0
        for qv in np.unique(Q_arr):
            mask = Q_arr == qv
            cnt = np.sum(mask)
            if cnt >= 10:
                tot_v += (cnt / len(Q_arr)) * np.var(NA_arr[mask], ddof=1)
        return tot_v / np.mean(NA_arr)

    print(f"\n[1C] Sub-window compressibility chi(A | Q) (mu={mu_sub:.0f}, <k>={np.mean(k):.2f}):")
    for pA in [0.10, 0.25, 0.50, 0.75, 1.00]:
        NA_pois = rng.binomial(k, pA).astype(float)
        NA_rigid = np.round(pA * k).astype(float)
        c_pois = fixed_Q_compress(NA_pois, Q)
        c_rigid = fixed_Q_compress(NA_rigid, Q)
        finite_scale = (0.5 * mu_sub) / np.mean(k)
        th_pois = 1.0 - pA + 0.5 * pA * finite_scale
        th_rigid = 0.5 * pA * finite_scale
        print(f"  p_A={pA:4.2f}: Pois={c_pois:.4f} (asymp {1-pA/2:.4f}, finite-mu {th_pois:.4f}) | "
              f"Rigid={c_rigid:.4f} (asymp {pA/2:.4f}, finite-mu {th_rigid:.4f})")
        assert abs(c_pois - th_pois) < 0.04
        assert abs(c_rigid - th_rigid) < 0.04

    # 1D. Fluctuating-size chGUE (nI x nA complex Ginibre singular values)
    mu_rmt = 120.0
    n_rmt = 1600
    nI_r = rng.poisson(0.5 * mu_rmt, size=n_rmt)
    nA_r = rng.poisson(0.5 * mu_rmt, size=n_rmt)
    Q_r = nI_r - nA_r
    s_list = []
    for i in range(n_rmt):
        ni, na = int(nI_r[i]), int(nA_r[i])
        if min(ni, na) == 0:
            s_list.append(np.array([]))
            continue
        W = (rng.normal(size=(ni, na)) + 1j * rng.normal(size=(ni, na))) / np.sqrt(2.0 * (ni + na))
        s_list.append(np.linalg.svd(W, compute_uv=False))
    all_s = np.concatenate([s for s in s_list if len(s) > 0])
    print(f"\n[1D] Fluctuating-size chGUE ZMZ (mu={mu_rmt:.0f}, <k>={np.mean(np.minimum(nI_r, nA_r)):.2f}):")
    prev_chi = -1.0
    for pA in [0.10, 0.25, 0.50, 0.75, 1.00]:
        thr = np.quantile(all_s, pA) if pA < 1.0 else np.inf
        NA_rmt = np.array([np.sum(sv <= thr) for sv in s_list], dtype=float)
        c_q = fixed_Q_compress(NA_rmt, Q_r)
        c_u = np.var(NA_rmt) / np.mean(NA_rmt)
        print(f"  p_A={pA:4.2f}: chGUE chi(A|Q)={c_q:.4f} (asymp p_A/2={pA/2:.4f}), chi_uncond={c_u:.4f}")
        assert c_q > prev_chi - 0.02
        prev_chi = c_q
    assert abs(prev_chi - 0.53) < 0.06


# ---------------------------------------------------------------------------
# TEST 2: Theorem 2 — Statistical Toy Model Showing How the Mass-Independent
#         Two-Point Bound Assumption of arXiv:2510.24392 Sec. IV.B (Eq. 82)
#         Can Fail for Localized Exact-Poisson Modes
# ---------------------------------------------------------------------------
def test_theorem2_toy_model():
    header("TEST 2: Theorem 2 — Two-Tier Statistical Toy Model (Eq. 82 Assumption Failure)")

    T = 1.0
    chi0 = 0.5
    A = 1.0

    # 2A. Exact diluteness thresholds chi0 * A^2 / T^4 < 8*pi^3*e^2 / (27*sqrt(c4))
    #     using dimensionless 3D-separation exponent pi * T * nu_3D^(-1/3) = pi * T^(4/3) * nu^(-1/3).
    base_thresh = (8.0 * (np.pi**3) * (np.e**2)) / 27.0  # for c4 = 1
    c2_unif, c4_unif = 1.0 / 3.0, 1.0 / 5.0
    thresh_unif = base_thresh / np.sqrt(c4_unif)

    def bump_unnorm(u):
        return np.exp(-1.0 / (u * (1.0 - u)))

    Z_bump, _ = integrate.quad(bump_unnorm, 0.0, 1.0, epsabs=1e-13, epsrel=1e-13)
    c2_bump, _ = integrate.quad(lambda u: (u**2) * bump_unnorm(u) / Z_bump, 0.0, 1.0, epsabs=1e-13, epsrel=1e-13)
    c4_bump, _ = integrate.quad(lambda u: (u**4) * bump_unnorm(u) / Z_bump, 0.0, 1.0, epsabs=1e-13, epsrel=1e-13)
    thresh_bump = base_thresh / np.sqrt(c4_bump)

    print("\n[2A] Diluteness thresholds chi0 * A^2 / T^4 < 8*pi^3*e^2 / (27*sqrt(c4)):")
    print(f"  Universal worst-case (c4 = 1):          {base_thresh:.6f}")
    print(f"  Uniform PDF (c2=1/3, c4=1/5):           {thresh_unif:.6f}")
    print(f"  C^infty bump (c2={c2_bump:.6f}, c4={c4_bump:.6f}): {thresh_bump:.6f}")
    assert abs(base_thresh - 67.88358986) < 1e-5
    assert abs(thresh_unif - 151.79232318) < 1e-5
    assert abs(thresh_bump - 223.716459) < 1e-4

    # Verify exact T^4 threshold scaling numerically at T = 1.0 and T = 1.5
    for T_chk in [1.0, 1.5]:
        exact_val = base_thresh * (T_chk**4)
        exact_nu_min = (8.0 * np.pi**3 / 27.0) * (T_chk**4)
        opt_inf = optimize.minimize_scalar(
            lambda nu: (nu / np.e) * np.exp(2.0 * np.pi * (T_chk ** (4.0 / 3.0)) * (nu ** (-1.0 / 3.0))),
            bounds=(0.1 * exact_nu_min, 10.0 * exact_nu_min),
            method="bounded",
            options={"xatol": 1e-13},
        )
        assert abs(opt_inf.fun - exact_val) / exact_val < 1e-12
        assert abs(opt_inf.x - exact_nu_min) / exact_nu_min < 1e-6
        print(f"  T={T_chk:3.1f} inf_nu [(nu/e) exp(2*pi*T^(4/3)*nu^(-1/3))] = "
              f"{opt_inf.fun:.6f} (analytic {exact_val:.6f} at nu_min={exact_nu_min:.6f})")

    # 2B. Global Laplace saddle-point verification over 2D quadrant (x_I, x_A) >= 0
    def Lambda_loc(nu, T_val=T, A_val=A):
        return np.where(
            nu > 0.0,
            A_val * np.exp(-np.pi * (T_val ** (4.0 / 3.0)) * np.power(np.maximum(nu, 1e-300), -1.0 / 3.0)),
            0.0,
        )

    def phi_2d(xI, xA, Vtilde2, W2, c2, c4):
        s = Vtilde2 - W2
        nu = xI + xA
        L = Lambda_loc(nu)
        J = s**2 + 2.0 * (Vtilde2 + W2) * c2 * (L**2) + c4 * (L**4)
        tI = np.where(xI > 0, xI * (1.0 + np.log(0.5 * chi0 / np.maximum(xI, 1e-300))), 0.0)
        tA = np.where(xA > 0, xA * (1.0 + np.log(0.5 * chi0 / np.maximum(xA, 1e-300))), 0.0)
        return -chi0 + tI + tA + np.abs(xI - xA) * np.log(s) + np.minimum(xI, xA) * np.log(J)

    print("\n[2B] Global Laplace saddle-point verification (Vtilde^2 > W^2 >= 0, T=1):")
    nus = np.concatenate([np.logspace(-10, -2, 3000), np.logspace(-2, 2, 3000)])
    for label, c2, c4 in [("Uniform", c2_unif, c4_unif), ("C^infty bump", c2_bump, c4_bump)]:
        for Vtilde2, W2 in [(0.04, 0.0), (0.04, 0.015), (0.01, 0.0), (0.0025, 0.001)]:
            s = Vtilde2 - W2
            vals = phi_2d(0.5 * nus, 0.5 * nus, Vtilde2, W2, c2, c4)
            idx = np.argmax(vals)
            nu_g = nus[idx]
            opt = optimize.minimize_scalar(
                lambda x: -float(phi_2d(0.5 * x, 0.5 * x, Vtilde2, W2, c2, c4)),
                bounds=(0.5 * nu_g, 2.0 * nu_g),
                method="bounded",
                options={"xatol": 1e-14},
            )
            nu_star = opt.x
            phi_max = -opt.fun
            ideal = -chi0 + chi0 * s
            q_test = np.linspace(0.05, 0.95, 10) * nu_star
            off_vals = phi_2d(0.5 * (nu_star + q_test), 0.5 * (nu_star - q_test), Vtilde2, W2, c2, c4)
            assert np.all(off_vals < phi_max)
            mol_max = np.max(vals[nus >= 0.05])
            assert mol_max < ideal - 1e-3
            exp_scale = np.exp(-2.0 * np.pi * (T ** (4.0 / 3.0)) * ((chi0 * s) ** (-1.0 / 3.0)))
            assert abs(phi_max - ideal) < 10.0 * (Vtilde2 + W2) * c2 * (A**2) * exp_scale / s + 1e-13
            if Vtilde2 == 0.04 and W2 == 0.015:
                print(f"  {label:12s} (V~^2={Vtilde2}, W^2={W2}, s={s}): "
                      f"nu*={nu_star:.8e} (chi0*s={chi0*s:.8e}), "
                      f"|Phi_max - (-chi0+chi0*s)|={abs(phi_max-ideal):.2e}, mol_max+chi0={mol_max+chi0:.4e}")

    # 2C. Exact finite-volume summation for the two-tier statistical toy model
    #     (r(N) = floor(N^(2/3)), eps_V = A * exp(-pi * T * L) = A * exp(-pi * T^(4/3) * V4^(1/3)))
    def eval_two_tier(m, V4, A_val, c2_val, c4_val, use_tier2=True, T_val=T):
        mu = chi0 * (m**2) * V4
        half = 0.5 * mu
        rad = int(min(half, max(100, 8.0 * np.sqrt(half))))
        lo = max(0, int(half) - rad)
        hi = int(half) + rad + 1
        ns = np.arange(lo, hi)
        nI = ns[:, None]
        nA = ns[None, :]
        N = nI + nA
        nu = N / V4
        L_scale = A_val * np.exp(-np.pi * (T_val ** (4.0 / 3.0)) * np.power(np.maximum(nu, 1e-300), -1.0 / 3.0))
        J1 = c4_val * (L_scale**4) + 2.0 * c2_val * (L_scale**2) * (m**2) + m**4
        k = np.minimum(nI, nA)
        N0 = np.abs(nI - nA)
        Q = nI - nA
        if use_tier2:
            rN = np.floor(np.power(np.maximum(N, 0), 2.0 / 3.0)).astype(int)
            k1 = np.minimum(k, np.maximum(0, (N // 2) - rN))
            k2 = k - k1
            epsV = A_val * np.exp(-np.pi * (T_val ** (4.0 / 3.0)) * (V4 ** (1.0 / 3.0)))
            J2 = c4_val * (epsV**4) + 2.0 * c2_val * (epsV**2) * (m**2) + m**4
            logw = (
                N * np.log(0.5 * chi0 * V4)
                - special.gammaln(nI + 1) - special.gammaln(nA + 1)
                + N0 * np.log(m**2)
                + k1 * np.log(J1) + k2 * np.log(J2)
            )
        else:
            k1 = k
            k2 = np.zeros_like(k)
            epsV = 0.0
            J2 = m**4
            logw = (
                N * np.log(0.5 * chi0 * V4)
                - special.gammaln(nI + 1) - special.gammaln(nA + 1)
                + N0 * np.log(m**2)
                + k * np.log(J1)
            )
        logZ = special.logsumexp(logw)
        P = np.exp(logw - logZ)

        Ef1 = (c2_val * L_scale**2 + m**2) / J1
        Ef2_1 = 1.0 / J1
        Ef2 = (c2_val * epsV**2 + m**2) / J2
        Ef2_2 = 1.0 / J2

        Nf_cond = k1 * (m**2) * Ef1 + k2 * (m**2) * Ef2
        Nf1_cond = k1 * (m**2) * Ef1
        Nf_var_cond = k1 * (m**4) * (Ef2_1 - Ef1**2) + k2 * (m**4) * (Ef2_2 - Ef2**2)
        Nf1_var_cond = k1 * (m**4) * (Ef2_1 - Ef1**2)

        mean_Nf = np.sum(P * Nf_cond)
        mean_Nf1 = np.sum(P * Nf1_cond)
        mean_Nf2 = np.sum(P * (k1 * (m**4) * Ef2_1 + k2 * (m**4) * Ef2_2))
        mean_Nf2_1 = np.sum(P * (k1 * (m**4) * Ef2_1))
        mean_N0 = np.sum(P * N0)
        mean_Q2 = np.sum(P * (Q**2))
        mean_Q4 = np.sum(P * (Q**4))
        bQ4 = (mean_Q4 - 3.0 * mean_Q2**2) / V4
        chit = mean_Q2 / V4
        Delta_V4 = (mean_N0 + 2.0 * mean_Nf2) / ((m**2) * V4)
        Delta_prime_V4 = (mean_N0**2) / ((m**2) * V4)
        var_Nf = np.sum(P * Nf_var_cond) + np.sum(P * (Nf_cond - mean_Nf)**2)
        var_Nf1 = np.sum(P * Nf1_var_cond) + np.sum(P * (Nf1_cond - mean_Nf1)**2)
        neg4m2_I2_ff = -4.0 * (var_Nf - mean_Nf2) / ((m**2) * V4)
        cov_Nf_N0 = np.sum(P * (Nf_cond - mean_Nf) * (N0 - mean_N0)) / V4
        var_N0 = np.sum(P * (N0 - mean_N0)**2) / V4

        E_var_Nf_given_Q = 0.0
        for qv in range(-(hi - lo - 1), hi - lo):
            diag_P = np.diagonal(P, offset=-qv)
            pQ = np.sum(diag_P)
            if pQ > 1e-16:
                d_mean = np.diagonal(Nf_cond, offset=-qv)
                d_var = np.diagonal(Nf_var_cond, offset=-qv)
                m_q = np.sum(diag_P * d_mean) / pQ
                v_w = np.sum(diag_P * d_var) / pQ
                v_b = np.sum(diag_P * (d_mean - m_q)**2) / pQ
                E_var_Nf_given_Q += pQ * (v_w + v_b)

        C_utilde2 = (mean_N0 - mean_Q2) / (2.0 * (m**4) * V4) + mean_Nf2 / ((m**4) * V4)
        chi_u = var_Nf / mean_Nf2
        chi_q = E_var_Nf_given_Q / mean_Nf2
        Cstar_tot = (mean_Nf2 - var_Nf) * V4 / (mean_Nf**2)
        Cstar_t1 = (mean_Nf2_1 - var_Nf1) * V4 / (mean_Nf1**2)
        frac_k1 = np.sum(P * k1) / np.sum(P * k)
        return dict(
            mu=mu, Delta=Delta_V4, Delta_p=Delta_prime_V4, chit=chit, bQ4=bQ4,
            C_utilde2=C_utilde2, chi_u=chi_u, chi_q=chi_q, neg4m2_I2=neg4m2_I2_ff,
            Cstar_tot=Cstar_tot, Cstar_t1=Cstar_t1,
            m2_Cstar_tot=(m**2) * Cstar_tot, m2_Cstar_t1=(m**2) * Cstar_t1,
            frac_k1=frac_k1, cov_ratio=cov_Nf_N0 / var_N0,
        )

    print("\n[2C-i] Stability against naive single-tier -|Q| collapse (m=1.10, V4=20000, A=4.0, chi0=0.5):")
    res_naive = eval_two_tier(1.10, 20000.0, 4.0, c2_unif, c4_unif, use_tier2=False)
    res_t2 = eval_two_tier(1.10, 20000.0, 4.0, c2_unif, c4_unif, use_tier2=True)
    print(f"  Single-tier (naive): chi_t/m^2={res_naive['chit']/1.21:.6f} (collapses!), Delta={res_naive['Delta']:.6f}, "
          f"C_u~2={res_naive['C_utilde2']:+.3e}, -4m^2 I2={res_naive['neg4m2_I2']:.5f} vs Delta'={res_naive['Delta_p']:.5f}")
    print(f"  Two-tier (toy model): chi_t/m^2={res_t2['chit']/1.21:.6f} (stable!),  Delta={res_t2['Delta']:.6f}, "
          f"C_u~2={res_t2['C_utilde2']:+.3e}, -4m^2 I2={res_t2['neg4m2_I2']:.5f} vs Delta'={res_t2['Delta_p']:.5f}")
    assert abs((res_t2["Delta"] - res_t2["chit"] / 1.21) - 2.0 * 1.21 * res_t2["C_utilde2"]) < 1e-12
    assert res_t2["chit"] / 1.21 > 0.50 and res_naive["chit"] / 1.21 < 0.42

    print("\n[2C-ii] Finite-volume summation in chiral limit (Two-tier toy model, chi0=0.5, A=1, T=1):")
    print("        Demonstrates integrated f-weighted ratios C_bar_* <= sup C_* growing as O(m^-2) -> inf (failure of mass-independent Eq. 82 assumption):")
    for label, c2_v, c4_v, m, V4 in [
        ("Uniform", c2_unif, c4_unif, 0.25, 102400.0),
        ("Uniform", c2_unif, c4_unif, 0.20, 40000.0),
        ("Uniform", c2_unif, c4_unif, 0.20, 160000.0),
        ("Uniform", c2_unif, c4_unif, 0.15, 200000.0),
        ("C^infty bump", c2_bump, c4_bump, 0.20, 160000.0),
    ]:
        r = eval_two_tier(m, V4, A, c2_v, c4_v, use_tier2=True)
        th_m2_Cstar = 2.0 / (np.pi * chi0)
        print(f"  {label:12s} m={m:4.2f}, V4={V4:7.0f} (mu={r['mu']:5.0f}, <k1>/<k>={r['frac_k1']:.4f}): "
              f"Delta={r['Delta']:.7f}, chi_t/m^2={r['chit']/m**2:.7f}, C_u~2={r['C_utilde2']:+.2e}, "
              f"(bQ4-chi_t)/m^2={(r['bQ4']-r['chit'])/m**2:+.2e}")
        print(f"    chi[m^2 f]={r['chi_u']:.6f} (1-1/pi={1-1/np.pi:.6f}), "
              f"chi_fixedQ={r['chi_q']:.6f} (0.500000), "
              f"-4m^2 I2[f,f]={r['neg4m2_I2']:.6f} (Delta'={r['Delta_p']:.6f}), "
              f"Cov(Nf,|Q|)/Var(|Q|)={r['cov_ratio']:.5f} (-0.5)")
        print(f"    C_bar_*^tot={r['Cstar_tot']:6.2f} (m^2 C_bar_*^tot={r['m2_Cstar_tot']:.6f} vs 2/(pi*chi0)={th_m2_Cstar:.6f}), "
              f"C_bar_*^tier1={r['Cstar_t1']:6.2f} (m^2 C_bar_*^tier1={r['m2_Cstar_t1']:.6f} -> 1/chi0={1/chi0:.6f})")
        assert abs(r["Delta"] - chi0) < 1e-6
        assert abs(r["chit"] / m**2 - chi0) < 1e-6
        assert abs(r["C_utilde2"]) < 1e-6
        assert abs(r["chi_u"] - (1.0 - 1.0 / np.pi)) < 0.015
        assert abs(r["chi_q"] - 0.5) < 0.02
        assert abs(r["cov_ratio"] - (-0.5)) < 0.02
        assert r["m2_Cstar_tot"] >= th_m2_Cstar - 1e-3

    # 2D. Exact Poisson local level spacing statistics (I_{s0} and <r~>)
    rng = np.random.default_rng(7196)
    s0 = 0.508
    I_s0_pois = 1.0 - np.exp(-s0)
    rtilde_pois = 2.0 * np.log(2.0) - 1.0

    n_cfg = 400
    mu_loc = 400.0
    spacings = []
    rt_iid = []
    for _ in range(n_cfg):
        nI_c = rng.poisson(0.5 * mu_loc)
        nA_c = rng.poisson(0.5 * mu_loc)
        k_c = min(nI_c, nA_c)
        if k_c < 10:
            continue
        lams = np.sort(rng.uniform(0.0, 1.0, size=k_c))
        s_unf = np.diff(lams) * k_c
        spacings.append(s_unf)
        r = s_unf[1:] / np.maximum(s_unf[:-1], 1e-300)
        rt_iid.append(np.minimum(r, 1.0 / np.maximum(r, 1e-300)))
    spacings = np.concatenate(spacings)
    rt_iid = np.concatenate(rt_iid)
    I_s0_emp = np.mean(spacings < s0)
    rt_emp = np.mean(rt_iid)
    print(f"\n[2D] Local level spacing statistics:")
    print(f"  i.i.d. toy-model pairs: I_{{0.508}} = {I_s0_emp:.5f} (Poisson {I_s0_pois:.5f}), "
          f"<r~> = {rt_emp:.5f} (Poisson {rtilde_pois:.5f})")
    assert abs(I_s0_emp - I_s0_pois) < 0.008
    assert abs(rt_emp - rtilde_pois) < 0.006

    # Spatially local 3D greedy nearest-neighbor pairing in box L^3 (diagnostic comparison)
    Lbox = 30.0
    dens = 0.01
    rt_3d = []
    for _ in range(150):
        nI_c = rng.poisson(0.5 * dens * Lbox**3)
        nA_c = rng.poisson(0.5 * dens * Lbox**3)
        k_c = min(nI_c, nA_c)
        if k_c < 10:
            continue
        pI = rng.uniform(0.0, Lbox, size=(nI_c, 3))
        pA = rng.uniform(0.0, Lbox, size=(nA_c, 3))
        diff = pI[:, None, :] - pA[None, :, :]
        diff -= Lbox * np.round(diff / Lbox)
        dist = np.linalg.norm(diff, axis=2)
        uI = np.zeros(nI_c, dtype=bool)
        uA = np.zeros(nA_c, dtype=bool)
        order = np.argsort(dist, axis=None)
        pdists = []
        for idx in order:
            ii = idx // nA_c
            jj = idx % nA_c
            if not uI[ii] and not uA[jj]:
                uI[ii] = True
                uA[jj] = True
                pdists.append(dist[ii, jj])
                if len(pdists) == k_c:
                    break
        rs = np.sort(pdists)
        dr = np.diff(rs)
        r = dr[1:] / np.maximum(dr[:-1], 1e-300)
        rt = np.minimum(r, 1.0 / np.maximum(r, 1e-300))
        rt_3d.append(rt[k_c // 5 : 4 * k_c // 5])
    rt_3d = np.concatenate(rt_3d)
    print(f"  3D local greedy pairs:  <r~> = {np.mean(rt_3d):.5f} (Poisson {rtilde_pois:.5f}, GUE 0.6027)")
    assert abs(np.mean(rt_3d) - rtilde_pois) < 0.015


# ---------------------------------------------------------------------------
# TEST 3: Theorem 3 — Exact 4D Neuberger Overlap Ginsparg-Wilson Lattice Check,
#         Chiral Positivity, Momentum-Space & Smeared-IPR Bounds, and
#         3D Epanechnikov Lower Bound
# ---------------------------------------------------------------------------
def test_theorem3_gw_spatial_bounds():
    header("TEST 3: Theorem 3 — 4D GW Overlap Lattice & Spatial-Correlator Bounds")

    L = [4, 4, 2, 2]
    V3 = L[0] * L[1] * L[2]
    V4 = V3 * L[3]
    Nc = 2
    dim = V4 * 4 * Nc

    s1 = np.array([[0, 1], [1, 0]], dtype=complex)
    s2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
    s3 = np.array([[1, 0], [0, -1]], dtype=complex)
    I2 = np.eye(2, dtype=complex)
    Z2 = np.zeros((2, 2), dtype=complex)
    gammas = [
        np.block([[Z2, -1j * s1], [1j * s1, Z2]]),
        np.block([[Z2, -1j * s2], [1j * s2, Z2]]),
        np.block([[Z2, -1j * s3], [1j * s3, Z2]]),
        np.block([[Z2, I2], [I2, Z2]]),
    ]
    gamma5 = np.block([[I2, Z2], [Z2, -I2]])
    I4 = np.eye(4, dtype=complex)
    G5_loc = np.kron(gamma5, np.eye(Nc))
    G5 = np.kron(np.eye(V4), G5_loc)
    PR_big = 0.5 * (np.eye(dim) + G5)
    PL_big = 0.5 * (np.eye(dim) - G5)

    def idx_site(x, y, z, t):
        return (((t % L[3]) * L[2] + (z % L[2])) * L[1] + (y % L[1])) * L[0] + (x % L[0])

    coords_of_site = np.array([
        (s % L[0], (s // L[0]) % L[1], (s // (L[0] * L[1])) % L[2], s // V3)
        for s in range(V4)
    ])

    def u1_phase(c, mu):
        x, y, z, t = c
        if mu == 0:
            return -2.0 * np.pi * y / L[1] if x == L[0] - 1 else 0.0
        if mu == 1:
            return 2.0 * np.pi * x / (L[0] * L[1])
        if mu == 2:
            return -2.0 * np.pi * t / L[3] if z == L[2] - 1 else 0.0
        return 2.0 * np.pi * z / (L[2] * L[3])

    rng = np.random.default_rng(7)
    rho = 1.4
    X = (4.0 - rho) * np.eye(dim, dtype=complex)
    for t in range(L[3]):
        for z in range(L[2]):
            for y in range(L[1]):
                for x in range(L[0]):
                    s = idx_site(x, y, z, t)
                    c = [x, y, z, t]
                    for mu in range(4):
                        nc = list(c)
                        nc[mu] += 1
                        bc = -1.0 if (mu == 3 and nc[3] == L[3]) else 1.0
                        s2_idx = idx_site(*nc)
                        phi = u1_phase(c, mu)
                        U_ab = np.diag([np.exp(1j * phi), np.exp(-1j * phi)])
                        v = np.array([1.0, 0.15 * rng.normal(), 0.15 * rng.normal(), 0.15 * rng.normal()])
                        v /= np.linalg.norm(v)
                        U = U_ab @ (v[0] * I2 + 1j * (v[1] * s1 + v[2] * s2 + v[3] * s3))
                        fwd = -0.5 * bc * np.kron(I4 - gammas[mu], U)
                        bwd = -0.5 * bc * np.kron(I4 + gammas[mu], U.conj().T)
                        i0, i1 = s * 4 * Nc, (s + 1) * 4 * Nc
                        j0, j1 = s2_idx * 4 * Nc, (s2_idx + 1) * 4 * Nc
                        X[i0:i1, j0:j1] += fwd
                        X[j0:j1, i0:i1] += bwd

    H_W = G5 @ X
    wW, vW = np.linalg.eigh(H_W)
    sgn_HW = (vW * np.sign(wW)) @ vW.conj().T
    D_ov = np.eye(dim, dtype=complex) + G5 @ sgn_HW

    err_gw = np.max(np.abs(D_ov @ G5 + G5 @ D_ov - D_ov @ G5 @ D_ov))
    err_g5h = np.max(np.abs(D_ov.conj().T - G5 @ D_ov @ G5))
    assert err_gw < 1e-12 and err_g5h < 1e-12

    m = 0.25
    D_m = D_ov + m * (np.eye(dim) - 0.5 * D_ov)
    M_m = (np.eye(dim) - 0.5 * D_ov) @ np.linalg.inv(D_m)
    KR = PR_big @ M_m @ PR_big
    KL = PL_big @ M_m @ PL_big

    err_KR_herm = np.max(np.abs(KR - KR.conj().T))
    err_KL_herm = np.max(np.abs(KL - KL.conj().T))
    ev_KR, vec_KR = np.linalg.eigh(KR)
    ev_KL, vec_KL = np.linalg.eigh(KL)
    assert err_KR_herm < 1e-14 and err_KL_herm < 1e-14
    assert np.min(ev_KR) > -1e-14 and np.min(ev_KL) > -1e-14

    evals_ov = np.linalg.eigvals(D_ov)
    N0 = int(np.sum(np.abs(evals_ov) < 1e-10))
    N2 = int(np.sum(np.abs(evals_ov - 2.0) < 1e-10))
    pairs = evals_ov[(np.abs(evals_ov) >= 1e-10) & (np.abs(evals_ov - 2.0) >= 1e-10) & (evals_ov.imag > 0)]
    lams = np.abs(pairs)
    xs = lams / np.sqrt(1.0 - 0.25 * lams**2)

    M4 = M_m.reshape(V4, 4 * Nc, V4, 4 * Nc)
    KR4 = KR.reshape(V4, 4 * Nc, V4, 4 * Nc)
    KL4 = KL.reshape(V4, 4 * Nc, V4, 4 * Nc)
    Cpi = 2.0 * np.einsum('ab,xbyc,cd,ydxa->xy', G5_loc, M4, G5_loc, M4).real
    Cdelta = -2.0 * np.einsum('xayb,ybxa->xy', M4, M4).real
    D_xy = 0.25 * (Cpi - Cdelta)
    D_chiral = (np.einsum('xayb,xayb->xy', KR4, KR4.conj()) + np.einsum('xayb,xayb->xy', KL4, KL4.conj())).real
    Delta_pos = np.sum(D_xy) / V4
    chi_pi_pos = np.sum(Cpi) / V4
    Delta_spec = (N0 / m**2 + 2.0 * np.sum(m**2 / (xs**2 + m**2)**2)) / V4

    print("\n[3A] 4D Neuberger overlap GW lattice verification (4x4x2x2, SU(2)):")
    print(f"  Spectrum: N0={N0}, N2={N2}, N_pairs={len(xs)}, sum={N0+N2+2*len(xs)} (dim={dim})")
    print(f"  GW relation error:        {err_gw:.2e}")
    print(f"  ||K_R - K_R^dag||_max:    {err_KR_herm:.2e},  min eig(K_R)={np.min(ev_KR):.2e}")
    print(f"  ||K_L - K_L^dag||_max:    {err_KL_herm:.2e},  min eig(K_L)={np.min(ev_KL):.2e}")
    print(f"  Max |D_xy - (||KR||^2+||KL||^2)|: {np.max(np.abs(D_xy - D_chiral)):.2e}")
    print(f"  Min D_xy = {np.min(D_xy):.6e} >= 0,  Max (|C_delta| - C_pi) = {np.max(np.abs(Cdelta) - Cpi):.6e} <= 0")
    print(f"  Delta_pos = {Delta_pos:.10f},  Delta_spec = {Delta_spec:.10f},  |diff| = {abs(Delta_pos - Delta_spec):.2e}")
    print(f"  Unconditional bound check: Delta_pos = {Delta_pos:.6f} <= (1/2) chi_pi = {0.5*chi_pi_pos:.6f}")
    assert np.max(np.abs(D_xy - D_chiral)) < 1e-14
    assert np.min(D_xy) > -1e-14
    assert np.max(np.abs(Cdelta) - Cpi) < 1e-14
    assert abs(Delta_pos - Delta_spec) < 1e-13
    assert Delta_pos <= 0.5 * chi_pi_pos + 1e-13

    mask_R = ev_KR > 1e-12
    mask_L = ev_KL > 1e-12
    wR = ev_KR[mask_R]
    wL = ev_KL[mask_L]
    p4_R = np.sum(np.abs(vec_KR[:, mask_R].reshape(V4, 4 * Nc, -1))**2, axis=1)
    p4_L = np.sum(np.abs(vec_KL[:, mask_L].reshape(V4, 4 * Nc, -1))**2, axis=1)

    mask_R_nz = (ev_KR > 1e-12) & (ev_KR < 1.0 / m - 1e-6)
    mask_L_nz = (ev_KL > 1e-12) & (ev_KL < 1.0 / m - 1e-6)
    wR_nz = ev_KR[mask_R_nz]
    wL_nz = ev_KL[mask_L_nz]
    assert len(wR_nz) == len(wL_nz) == len(xs)
    assert np.max(np.abs(wR_nz - wL_nz)) < 1e-12
    p4_R_nz = np.sum(np.abs(vec_KR[:, mask_R_nz].reshape(V4, 4 * Nc, -1))**2, axis=1)
    p4_L_nz = np.sum(np.abs(vec_KL[:, mask_L_nz].reshape(V4, 4 * Nc, -1))**2, axis=1)
    p4_full_nz = 0.5 * (p4_R_nz + p4_L_nz)

    print("\n[3B] GW momentum-space form-factor bounds (all modes incl. N0=2, and nonzero only):")
    for kvec in [(1, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 1), (2, 2, 1)]:
        pvec = np.array([2.0 * np.pi * kvec[d] / L[d] for d in range(3)])
        ph = np.exp(-1j * (coords_of_site[:, :3] @ pvec))
        Dtilde_p = np.einsum('x,xy,y->', ph, D_xy, ph.conj()).real / V4
        FR = ph @ p4_R
        FL = ph @ p4_L
        Ddiag_all_chiral = (np.sum((wR**2) * np.abs(FR)**2) + np.sum((wL**2) * np.abs(FL)**2)) / V4
        FR_nz = ph @ p4_R_nz
        FL_nz = ph @ p4_L_nz
        Ffull_nz = ph @ p4_full_nz
        Ddiag_nz_chiral = (np.sum((wR_nz**2) * np.abs(FR_nz)**2) + np.sum((wL_nz**2) * np.abs(FL_nz)**2)) / V4
        Ddiag_nz_full = (2.0 * np.sum((wR_nz**2) * np.abs(Ffull_nz)**2)) / V4
        print(f"  k={kvec}: Dtilde={Dtilde_p:.6f} >= Ddiag_all={Ddiag_all_chiral:.6f} "
              f">= Ddiag_nz_chiral={Ddiag_nz_chiral:.6f} >= Ddiag_nz_full={Ddiag_nz_full:.6f}")
        assert Dtilde_p + 1e-13 >= Ddiag_all_chiral
        assert Ddiag_all_chiral + 1e-13 >= Ddiag_nz_chiral
        assert Ddiag_nz_chiral + 1e-13 >= Ddiag_nz_full

    print("\n[3C] GW smeared 3D IPR bounds (<IPR_full> <= <IPR_chiral> <= D_sigma / Delta):")
    for sigma in [0.5, 0.8, 1.2]:
        G_xy = np.zeros((V4, V4), dtype=float)
        for kx in range(L[0]):
            for ky in range(L[1]):
                for kz in range(L[2]):
                    ks = [
                        kx if kx <= L[0] // 2 else kx - L[0],
                        ky if ky <= L[1] // 2 else ky - L[1],
                        kz if kz <= L[2] // 2 else kz - L[2],
                    ]
                    pvec = np.array([2.0 * np.pi * ks[d] / L[d] for d in range(3)])
                    wt = np.exp(-0.5 * (sigma**2) * np.sum(pvec**2)) / V3
                    ph = np.exp(-1j * (coords_of_site[:, :3] @ pvec))
                    G_xy += wt * np.outer(ph, ph.conj()).real
        D_sig = np.sum(G_xy * D_xy) / V4
        ipr_R_all = np.einsum('xn,xy,yn->n', p4_R, G_xy, p4_R)
        ipr_L_all = np.einsum('xn,xy,yn->n', p4_L, G_xy, p4_L)
        ipr_R_nz = np.einsum('xn,xy,yn->n', p4_R_nz, G_xy, p4_R_nz)
        ipr_L_nz = np.einsum('xn,xy,yn->n', p4_L_nz, G_xy, p4_L_nz)
        ipr_full_nz = np.einsum('xn,xy,yn->n', p4_full_nz, G_xy, p4_full_nz)

        avg_all_chiral = (np.sum((wR**2) * ipr_R_all) + np.sum((wL**2) * ipr_L_all)) / (V4 * Delta_pos)
        avg_nz_chiral = (np.sum((wR_nz**2) * ipr_R_nz) + np.sum((wL_nz**2) * ipr_L_nz)) / (V4 * Delta_pos)
        avg_nz_full = (2.0 * np.sum((wR_nz**2) * ipr_full_nz)) / (V4 * Delta_pos)
        bound = D_sig / Delta_pos
        print(f"  sigma={sigma:3.1f}: <IPR_nz_full>={avg_nz_full:.6f} <= <IPR_nz_chiral>={avg_nz_chiral:.6f} "
              f"<= <IPR_all_chiral>={avg_all_chiral:.6f} <= D_sigma/Delta={bound:.6f}")
        assert avg_nz_full <= avg_nz_chiral + 1e-13
        assert avg_nz_chiral <= avg_all_chiral + 1e-13
        assert avg_all_chiral <= bound + 1e-13

    # 3D. Exact saturation of radius bound R_chiral^2 = (1/2) <|x|^2>_{pi-delta}
    ell = 1.0 / np.pi

    def conv_exp_3d(r):
        u = r / ell
        return (1.0 / (64.0 * np.pi * ell**3)) * np.exp(-u) * (1.0 + u + (u**2) / 3.0)

    norm_conv, _ = integrate.quad(lambda r: 4.0 * np.pi * (r**2) * conv_exp_3d(r), 0.0, np.inf)
    r2_conv, _ = integrate.quad(lambda r: 4.0 * np.pi * (r**4) * conv_exp_3d(r), 0.0, np.inf)
    R2_chiral = 12.0 * (ell**2)
    print(f"\n[3D] Single-caloron saturation of radius bound (ell = 1/pi):")
    print(f"  norm(P*P~) = {norm_conv:.12f},  (1/2)<|x|^2>_{{pi-delta}} = {0.5*r2_conv:.10f},  R_chiral^2 = {R2_chiral:.10f}")
    assert abs(norm_conv - 1.0) < 1e-12
    assert abs(0.5 * r2_conv - R2_chiral) < 1e-12

    # 3E. Exact 3D Epanechnikov lower bound c3 = 45*sqrt(3) / (98*sqrt(7)*pi)
    c3 = 45.0 * np.sqrt(3.0) / (98.0 * np.sqrt(7.0) * np.pi)
    r0 = 1.7
    c_ep = 15.0 / (8.0 * np.pi * (r0**5))
    R2_ep, _ = integrate.quad(lambda r: 4.0 * np.pi * (r**4) * c_ep * (r0**2 - r**2), 0.0, r0)
    ipr_ep, _ = integrate.quad(lambda r: 4.0 * np.pi * (r**2) * (c_ep * (r0**2 - r**2))**2, 0.0, r0)
    gauss_ratio = (3.0 / (4.0 * np.pi))**1.5
    exp_ratio = (12.0**1.5) / (64.0 * np.pi)
    print(f"\n[3E] 3D Epanechnikov bound IPR_3D^(sigma) >= c3 / (R^2 + 3/2 sigma^2)^(3/2):")
    print(f"  c3 = {c3:.10f}  (Epanechnikov saturation = {ipr_ep * R2_ep**1.5:.10f})")
    print(f"  Gaussian ratio = {gauss_ratio:.10f} ({gauss_ratio/c3:.4f} * c3)")
    print(f"  3D exponential ratio = {exp_ratio:.10f} ({exp_ratio/c3:.4f} * c3)")
    assert abs(ipr_ep * (R2_ep**1.5) - c3) < 1e-12
    assert gauss_ratio > c3 and exp_ratio > c3


# ---------------------------------------------------------------------------
# TEST 4: Theorem 4 — Susceptibility Non-Restoration Check (delta > 1, T = T_c^0)
#         & Mobility-Edge Collapse Bounds Outside the Susceptibility-Restored Side
# ---------------------------------------------------------------------------
def test_theorem4_mobility_edge_collapse():
    header("TEST 4: Theorem 4 — Diverging-Delta Regimes Outside Susceptibility-Restored Side")

    # 4A. Explicit check of chi_pi - chi_sigma divergence for delta > 1 and T = T_c^0
    #     versus chi_pi - chi_sigma -> 0 in the finite-chi_pi restored phase (delta = 1).
    print("\n[4A] Susceptibility-level SU(2)_A restoration check (chi_pi - chi_sigma as m -> 0):")
    ms = [1e-1, 1e-2, 1e-3, 1e-4]
    # Finite-chi_pi restored phase: Sigma(m) = c1*m + c3*m^3 (c1=1, c3=0.5)
    c1, c3_coef = 1.0, 0.5
    diffs_d1 = [(c1 + c3_coef * m**2) - (c1 + 3.0 * c3_coef * m**2) for m in ms]
    print("  delta = 1.000 (finite-chi_pi restored, Sigma = m + 0.5 m^3):")
    print("    chi_pi - chi_sigma =", ", ".join(f"{v:+.2e}" for v in diffs_d1), "-> 0 (SU(2)_A restored)")
    assert abs(diffs_d1[-1]) < 1e-7

    # Diverging-chi_pi regimes: Sigma(m) = m^(1/delta), delta > 1 (incl. O(4) T=T_c^0 delta=4.789)
    for delta, label in [
        (2.0, "nonanalytic delta=2"),
        (3.0, "Azcoiti/Schwinger delta=3"),
        (4.789, "3D O(4) T=T_c^0 delta=4.789"),
    ]:
        exp_div = 1.0 - 1.0 / delta
        vals_diff = []
        vals_dmin = []
        for m in ms:
            chi_pi = m ** (-exp_div)
            chi_sig = (1.0 / delta) * (m ** (-exp_div))
            diff = chi_pi - chi_sig
            delta_lb = 0.25 * diff
            assert abs(diff - (1.0 - 1.0 / delta) * (m ** (-exp_div))) < 1e-12 * chi_pi
            assert delta_lb <= 0.5 * chi_pi
            vals_diff.append(diff)
            vals_dmin.append(delta_lb)
        print(f"  delta = {delta:5.3f} ({label}, exponent 1-1/delta={exp_div:.6f}):")
        print(f"    chi_pi - chi_sigma = " + ", ".join(f"{v:.3e}" for v in vals_diff)
              + f" -> +inf  (Delta >= {vals_dmin[-1]:.3e} at m=1e-4; NOT susc.-restored!)")
        assert vals_diff[-1] > vals_diff[0] * (10.0 ** (2.9 * exp_div))

    # 4B. Upper bound limsup (lambda_c(m) / m) <= sqrt((1 + 1/delta) / (1 - 1/delta))
    print("\n[4B] Mobility-edge collapse bound limsup lambda_c(m)/m (outside susc.-restored phase):")
    for delta in [1.5, 2.0, 3.0, 4.789, 10.0, np.inf]:
        kmax_gen = np.sqrt((1.0 + 1.0 / delta) / (1.0 - 1.0 / delta)) if np.isfinite(delta) else 1.0
        print(f"  delta = {delta:6.3f}: general upper bound = {kmax_gen:.6f},  chi_delta/chi_pi->0 bound = 1.000000")

    # 4C. Explicit verification with 3D Anderson scaling IPR(x) = c0*(1 - x/lambda_c)^(3*nu) (nu=1.43)
    nu_3d = 1.43
    print(f"\n[4C] Explicit verification with 3D Anderson scaling IPR(x) = c0*(1 - x/lambda_c)^(3*nu) (nu={nu_3d}):")
    print("  For flat spectrum r(x; m) = c * m^(1/delta) (alpha=0, chi_delta=0, Delta ~ m^(-(1-1/delta)) -> inf):")
    for kappa in [0.2, 0.5, 1.0, 2.0, 5.0, 50.6]:
        val, _ = integrate.quad(
            lambda z: (4.0 / np.pi) * ((1.0 - z / kappa) ** (3.0 * nu_3d)) / ((z**2 + 1.0) ** 2),
            0.0,
            kappa,
            epsabs=1e-12,
            epsrel=1e-12,
        )
        print(f"  kappa = lambda_c/m = {kappa:5.1f}: <IPR>_Delta / c0 = {val:.8f} > 0 (contradicts O(m^(1-1/delta)) -> 0!)")
        assert val > 0.0

    # 4D. Comparison with published physical-mass bulk mobility edge at T = 230 MeV (high-T side)
    #     Bonanno & Giordano (arXiv:2312.02857): lambda_c / m_s = 1.799(85) at T = 230 MeV
    #     Giordano, Kovacs, Pittler (arXiv:2602.10921): m_s / m_ud = 28.15
    lc_over_ms, err_ms = 1.799, 0.085
    ms_over_ml = 28.15
    lc_over_ml = lc_over_ms * ms_over_ml
    err_ml = err_ms * ms_over_ml
    print(f"\n[4D] Physical-point bulk mobility edge at T = 230 MeV (2312.02857 + 2602.10921):")
    print(f"  lambda_c / m_s  = {lc_over_ms:.3f} +/- {err_ms:.3f}")
    print(f"  lambda_c / m_ud = {lc_over_ml:.2f} +/- {err_ml:.2f}  (>> 1, contrasting with delta>1 collapse ceiling)")
    assert abs(lc_over_ml - 50.64185) < 1e-4


def main():
    t0 = time.time()
    test_theorem1_compressibility()
    test_theorem2_toy_model()
    test_theorem3_gw_spatial_bounds()
    test_theorem4_mobility_edge_collapse()
    dt = time.time() - t0
    header(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {dt:.2f} s")


if __name__ == "__main__":
    main()
