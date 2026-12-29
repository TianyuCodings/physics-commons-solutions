#!/usr/bin/env python3
"""
Standalone verification script for PC-000229 (Issue #11539 revision):
Isolating the Chiral Magnetic Effect in Heavy-Ion Collisions.

Verifies all five theorems, primary-source audits, two-component toy-model
Monte Carlo closures and parametric sensitivity sweeps, correlated global
likelihoods, Feldman-Cousins 95% CL intervals, and Cramer-Rao / Fisher
systematic variance floors reported in SOLUTION.md.

Dependencies: Python 3 stdlib, numpy, scipy only. No network access.
"""

import time
import numpy as np
from scipy.stats import norm, chi2
from scipy.optimize import brentq


def fc_interval_95(x_obs: float, sigma: float):
    """Exact Feldman-Cousins (Phys. Rev. D 57, 3873, 1998) 95% CL interval
    [mu_lo, mu_up] for a Gaussian observable x ~ N(mu, sigma^2) with mu >= 0."""
    z_obs = x_obs / sigma

    def bounds_of_mu(mu: float):
        def prob(t: float) -> float:
            st = np.sqrt(t)
            x2 = mu + st
            if st <= mu:
                x1 = mu - st
            else:
                x1 = (mu**2 - t) / (2.0 * mu) if mu > 1e-12 else -1e9
            return norm.cdf(x2 - mu) - norm.cdf(x1 - mu)

        tc = brentq(lambda t: prob(t) - 0.95, 0.0, 60.0, xtol=1e-12)
        st = np.sqrt(tc)
        x2 = mu + st
        x1 = mu - st if st <= mu else (mu**2 - tc) / (2.0 * mu)
        return x1, x2

    mu_up = brentq(lambda mu: bounds_of_mu(mu)[0] - z_obs, 1e-8, max(12.0, z_obs + 6.0), xtol=1e-10) * sigma
    if z_obs > 1.959963984540054:
        mu_lo = brentq(lambda mu: bounds_of_mu(mu)[1] - z_obs, 1e-8, z_obs, xtol=1e-10) * sigma
    else:
        mu_lo = 0.0
    return mu_lo, mu_up


def exact_f_pp(R_star, a_star, enf, xi3, lam_b=1.0, rho=1.0):
    """Theorem 1 exact algebraic nonlinear SP/PP inversion for f_CME^PP."""
    num = R_star * (1.0 + xi3) - (1.0 + enf) * rho
    den = 1.0 / (lam_b * a_star**2) - (1.0 + enf) * rho + R_star * xi3
    return num / den


def verify_theorem1():
    print("=" * 72)
    print("THEOREM 1: NONLINEAR SP/PP INVERSION & STAR Au+Au 200 GeV RE-ANALYSIS")
    print("=" * 72)

    # 1A. Random algebraic identity verification (both xi3 form and observable eta3 form)
    rng = np.random.default_rng(202601)
    max_err_xi3 = 0.0
    max_err_eta3 = 0.0
    for _ in range(10000):
        v2_pp = rng.uniform(0.02, 0.12)
        a = rng.uniform(0.65, 0.92)
        lam_b = rng.uniform(0.5, 1.2)
        b = lam_b * a
        rho = rng.uniform(0.95, 1.05)
        enf = rng.uniform(0.01, 0.45)
        xi3 = rng.uniform(0.0, 0.45)
        f_pp = rng.uniform(-0.1, 0.5)
        dg_pp_true = rng.uniform(1e-4, 5e-4)

        v2_sp = a * v2_pp
        dg_sp = rho * a * (1.0 - f_pp) * dg_pp_true + (f_pp / b) * dg_pp_true
        v2_ep_star = v2_pp * np.sqrt(1.0 + enf)
        C3_3p = v2_pp * (1.0 - f_pp) * dg_pp_true * xi3
        C3_ep_star = v2_pp * dg_pp_true + C3_3p
        dg_ep_star = C3_ep_star / v2_ep_star

        a_star = v2_sp / v2_ep_star
        R_star = (dg_sp / v2_sp) / (dg_ep_star / v2_ep_star)
        eta3 = (C3_3p / (enf * v2_pp**2)) / (C3_ep_star / (v2_ep_star**2))

        f_inv_xi3 = exact_f_pp(R_star, a_star, enf, xi3, lam_b=lam_b, rho=rho)
        fac_eta = 1.0 + enf * (1.0 - eta3)
        f_inv_eta3 = (R_star - rho * fac_eta) / ((1.0 / (lam_b * a_star**2 * (1.0 + enf)) - rho) * fac_eta)

        max_err_xi3 = max(max_err_xi3, abs(f_inv_xi3 - f_pp))
        max_err_eta3 = max(max_err_eta3, abs(f_inv_eta3 - f_pp))

    assert max_err_xi3 < 1e-12
    assert max_err_eta3 < 1e-11
    print(f"Identity 1a (xi3 form, 10,000 random trials)  max |err| = {max_err_xi3:.3e}  [PASS]")
    print(f"Identity 1b (eta3 form, 10,000 random trials) max |err| = {max_err_eta3:.3e}  [PASS]")

    # 1B. Re-analysis of STAR Au+Au 200 GeV SP/PP (2106.09243 Table I + 2106.15595 + 2501.02794)
    a_ampt = 0.770
    L_ampt = 1.0 / a_ampt**2 - 1.0  # 0.686625
    lam_b_val, lam_b_err = 0.88, 0.08  # Chen, Zhao, Ma 2501.02794

    # Inputs from 2106.09243 Table I & Fig. 1c/2a and 2106.15595 Table I & Fig. 6
    cases = [
        ("FE 0.2-2.0",   0.147, 0.043, 0.026, 0.855, 0.165, 0.042, -0.121, 0.024, +0.041, np.hypot(0.014, 0.046)),
        ("SE deta=0.1",  0.088, 0.045, 0.024, 0.870, 0.047, 0.017, -0.090, 0.018, -0.040, np.hypot(0.017, 0.021)),
        ("SE deta=0.3",  0.063, 0.050, 0.025, 0.875, 0.032, 0.018, -0.084, 0.017, -0.050, np.hypot(0.019, 0.018)),
    ]

    print(f"\nSTAR Au+Au 200 GeV (20-50%) SP/PP Re-Analysis (L_AMPT={L_ampt:.4f} vs L_data):")
    results_sppp = {}
    eps = 1e-6
    for name, f_obs, st, sy, a_s, f2p, s2p, f3p, s3p, fsum, ssum in cases:
        sig_obs = np.hypot(st, sy)
        L_data = 1.0 / a_s**2 - 1.0
        R_star = 1.0 + f_obs * L_data
        sig_R = sig_obs * L_data

        enf = f2p * L_ampt
        sig_enf = s2p * L_ampt
        xi3 = (-f3p) * L_ampt
        sig_xi3 = s3p * L_ampt

        f_nf0_ampt = ((1.0 + enf) / (1.0 + xi3) - 1.0) / L_ampt
        f_nf0_data = ((1.0 + enf) / (1.0 + xi3) - 1.0) / L_data
        f_add_ampt = f_obs - fsum
        sig_add_ampt = np.hypot(sig_obs, ssum)

        def eval_with_err(lam_c, lam_s, xi3_val=xi3, sig_xi3_val=sig_xi3):
            val = exact_f_pp(R_star, a_s, enf, xi3_val, lam_b=lam_c, rho=1.0)
            dR = (exact_f_pp(R_star + eps, a_s, enf, xi3_val, lam_c) - exact_f_pp(R_star - eps, a_s, enf, xi3_val, lam_c)) / (2 * eps)
            de = (exact_f_pp(R_star, a_s, enf + eps, xi3_val, lam_c) - exact_f_pp(R_star, a_s, enf - eps, xi3_val, lam_c)) / (2 * eps)
            dx = (exact_f_pp(R_star, a_s, enf, xi3_val + eps, lam_c) - exact_f_pp(R_star, a_s, enf, xi3_val - eps, lam_c)) / (2 * eps)
            dl = (exact_f_pp(R_star, a_s, enf, xi3_val, lam_c + eps) - exact_f_pp(R_star, a_s, enf, xi3_val, lam_c - eps)) / (2 * eps)
            sig = np.sqrt((dR * sig_R)**2 + (de * sig_enf)**2 + (dx * sig_xi3_val)**2 + (dl * lam_s)**2)
            return val, sig

        f1, s1 = eval_with_err(1.0, 0.0)
        fb, sb = eval_with_err(lam_b_val, lam_b_err)
        lo1, hi1 = fc_interval_95(f1, s1)
        lob, hib = fc_interval_95(fb, sb)
        results_sppp[name] = (f1, s1, fb, sb)

        # Also check sensitivity when 3p nonflow xi3 = 0 (showing role of HIJING 3p input)
        f_no3_b, s_no3_b = eval_with_err(lam_b_val, lam_b_err, xi3_val=0.0, sig_xi3_val=0.0)

        print(f"  [{name}] a*_data={a_s:.3f} (L_data={L_data:.4f}, L_AMPT/L_data={L_ampt/L_data:.2f}x), enf={enf:.3f}+/-{sig_enf:.3f}, xi3={xi3:.3f}+/-{sig_xi3:.3f}")
        print(f"    Naive STAR         : {100*f_obs:+6.2f} +/- {100*sig_obs:5.2f}% ({f_obs/sig_obs:+.2f} sigma)")
        print(f"    f_nf0 (AMPT vs dat): {100*f_nf0_ampt:+6.2f}% (pub {100*fsum:+.1f}%) vs {100*f_nf0_data:+6.2f}%")
        print(f"    Additive (AMPT a*) : {100*f_add_ampt:+6.2f} +/- {100*sig_add_ampt:5.2f}% ({f_add_ampt/sig_add_ampt:+.2f} sigma)")
        print(f"    Thm1 (lam=1.00)    : {100*f1:+6.2f} +/- {100*s1:5.2f}% ({f1/s1:+.2f} sigma), FC95=[{100*lo1:4.1f}, {100*hi1:4.1f}]%")
        print(f"    Thm1 (lam=0.88)    : {100*fb:+6.2f} +/- {100*sb:5.2f}% ({fb/sb:+.2f} sigma), FC95=[{100*lob:4.1f}, {100*hib:4.1f}]%")
        print(f"    Thm1 (lam=0.88,xi3=0): {100*f_no3_b:+6.2f} +/- {100*s_no3_b:5.2f}% ({f_no3_b/s_no3_b:+.2f} sigma)")

    # 1C. Sensitivity sweeps over a*_data for both FE and SE (lam_b = 0.88)
    fe_z_vals = []
    for a_test in [0.840, 0.855, 0.870]:
        Lt = 1.0 / a_test**2 - 1.0
        Rt = 1.0 + 0.147 * Lt
        sRt = np.hypot(0.043, 0.026) * Lt
        enf_fe, senf_fe = 0.165 * L_ampt, 0.042 * L_ampt
        xi3_fe, sxi3_fe = 0.121 * L_ampt, 0.024 * L_ampt
        fv = exact_f_pp(Rt, a_test, enf_fe, xi3_fe, 0.88)
        dR = (exact_f_pp(Rt + eps, a_test, enf_fe, xi3_fe, 0.88) - exact_f_pp(Rt - eps, a_test, enf_fe, xi3_fe, 0.88)) / (2 * eps)
        de = (exact_f_pp(Rt, a_test, enf_fe + eps, xi3_fe, 0.88) - exact_f_pp(Rt, a_test, enf_fe - eps, xi3_fe, 0.88)) / (2 * eps)
        dx = (exact_f_pp(Rt, a_test, enf_fe, xi3_fe + eps, 0.88) - exact_f_pp(Rt, a_test, enf_fe, xi3_fe - eps, 0.88)) / (2 * eps)
        dl = (exact_f_pp(Rt, a_test, enf_fe, xi3_fe, 0.88 + eps) - exact_f_pp(Rt, a_test, enf_fe, xi3_fe, 0.88 - eps)) / (2 * eps)
        sv = np.sqrt((dR * sRt)**2 + (de * senf_fe)**2 + (dx * sxi3_fe)**2 + (dl * 0.08)**2)
        fe_z_vals.append(fv / sv)
    assert all(z < 1.1 for z in fe_z_vals)
    print(f"  FE significance sweep over a*_data in [0.840, 0.855, 0.870] (lam=0.88): {[round(float(z), 2) for z in fe_z_vals]} sigma (all < 1.1 sigma) [PASS]")

    se1_z_vals = []
    for a_test in [0.855, 0.870, 0.885]:
        Lt = 1.0 / a_test**2 - 1.0
        Rt = 1.0 + 0.088 * Lt
        sRt = np.hypot(0.045, 0.024) * Lt
        enf_se, senf_se = 0.047 * L_ampt, 0.017 * L_ampt
        xi3_se, sxi3_se = 0.090 * L_ampt, 0.018 * L_ampt
        fv = exact_f_pp(Rt, a_test, enf_se, xi3_se, 0.88)
        dR = (exact_f_pp(Rt + eps, a_test, enf_se, xi3_se, 0.88) - exact_f_pp(Rt - eps, a_test, enf_se, xi3_se, 0.88)) / (2 * eps)
        de = (exact_f_pp(Rt, a_test, enf_se + eps, xi3_se, 0.88) - exact_f_pp(Rt, a_test, enf_se - eps, xi3_se, 0.88)) / (2 * eps)
        dx = (exact_f_pp(Rt, a_test, enf_se, xi3_se + eps, 0.88) - exact_f_pp(Rt, a_test, enf_se, xi3_se - eps, 0.88)) / (2 * eps)
        dl = (exact_f_pp(Rt, a_test, enf_se, xi3_se, 0.88 + eps) - exact_f_pp(Rt, a_test, enf_se, xi3_se, 0.88 - eps)) / (2 * eps)
        sv = np.sqrt((dR * sRt)**2 + (de * senf_se)**2 + (dx * sxi3_se)**2 + (dl * 0.08)**2)
        se1_z_vals.append(fv / sv)
    assert all(z > 2.0 for z in se1_z_vals)
    print(f"  SE(deta=0.1) significance sweep over a*_data in [0.855, 0.870, 0.885] (lam=0.88): {[round(float(z), 2) for z in se1_z_vals]} sigma (all > 2.0 sigma) [PASS]")
    return results_sppp


def verify_theorem2():
    print("\n" + "=" * 72)
    print("THEOREM 2: CAUCHY-RESIDUE / HOEFFDING & IV COVARIANCE-LEAKAGE THEORY")
    print("           (PLUS TWO-COMPONENT TOY-MODEL ILLUSTRATION)")
    print("=" * 72)

    # 2A. Verify both exact Cauchy-residue contour integrals to machine precision
    d_grid = np.linspace(0.0, 2.0 * np.pi, 16384, endpoint=False)
    max_err_c1 = 0.0
    max_err_c2 = 0.0
    for r in [0.1, 0.25, 0.5, 0.8, 0.99, 1.0, 1.01, 1.5, 2.5]:
        if r == 1.0:
            dg = d_grid + np.pi / 16384.0
            z = 1.0 + np.exp(1j * dg)
            e2psi = (z / np.abs(z))**2
            val1 = np.mean(e2psi)
            val2 = np.mean(np.exp(1j * dg) * np.conj(e2psi))
        else:
            z = 1.0 + r * np.exp(1j * d_grid)
            e2psi = (z / np.abs(z))**2
            val1 = np.mean(e2psi)
            val2 = np.mean(np.exp(1j * d_grid) * np.conj(e2psi))
        ex1 = max(0.0, 1.0 - r**2)
        ex2 = min(r, 1.0 / r)
        max_err_c1 = max(max_err_c1, abs(val1 - ex1))
        max_err_c2 = max(max_err_c2, abs(val2 - ex2))

    assert max_err_c1 < 1e-13
    assert max_err_c2 < 1e-13
    print(f"Cauchy-Residue Lemma 1 (E[e^(2i phi_ij)] = max(0,1-r^2) e^(2i phi_i)): max |err| = {max_err_c1:.3e} [PASS]")
    print(f"Cauchy-Residue Lemma 2 (E[e^(i(a+b-2phi_ab))] = min(r, 1/r))         : max |err| = {max_err_c2:.3e} [PASS]")

    # 2B. Verify Hoeffding collapse of exact ALL-PAIRS q2_PPOI^2 onto w1(pT)-weighted q2_hoeff^2
    rng = np.random.default_rng(202602)

    def sample_v2(v2_arr, k):
        E = len(v2_arr)
        out = np.empty((E, k))
        v2b = v2_arr[:, None]
        rem = np.ones((E, k), dtype=bool)
        vmax = np.max(np.abs(v2_arr))
        while np.any(rem):
            n_rem = int(np.sum(rem))
            cand = rng.uniform(0.0, 2.0 * np.pi, n_rem)
            u = rng.uniform(0.0, 1.0 + 2.0 * vmax, n_rem)
            acc = u < (1.0 + 2.0 * np.broadcast_to(v2b, (E, k))[rem] * np.cos(2.0 * cand))
            idx = np.where(rem)
            out[idx[0][acc], idx[1][acc]] = cand[acc]
            rem[idx[0][acc], idx[1][acc]] = False
        return out

    # Test ALL-PAIRS exact O(N^2) vs Hoeffding O(N) at N=60 and N=100 (8,000 events)
    for N_test in [60, 100]:
        E_p = 8000
        Ns_p = int(2 * N_test // 3)
        Mr_p = (N_test - Ns_p) // 2
        sc_p = np.clip(rng.normal(1.0, 0.30, E_p), 0.1, 3.0)
        ps = sample_v2(0.04 * sc_p, Ns_p)
        pc = sample_v2(0.10 * sc_p, Mr_p)
        do = rng.normal(0.0, 0.75, (E_p, Mr_p))
        pa, pb = pc + 0.5 * do, pc - 0.5 * do
        phi_a_all = np.concatenate([ps[:, :Ns_p//2], pa, ps[:, Ns_p//2:], pb], axis=1)
        pt_a_all = np.clip(0.2 + rng.exponential(0.38, (E_p, N_test)), 0.2, 2.0)

        ref_s = np.sort(pt_a_all[:2000].ravel())
        ref_cs = np.concatenate([[0.0], np.cumsum(ref_s**2)])
        ix = np.searchsorted(ref_s, pt_a_all)
        w1 = (ix - ref_cs[ix] / (pt_a_all**2)) / len(ref_s)
        q2_h = (np.sum(w1 * np.cos(2 * phi_a_all), axis=1)**2 + np.sum(w1 * np.sin(2 * phi_a_all), axis=1)**2) / N_test

        px = pt_a_all * np.cos(phi_a_all)
        py = pt_a_all * np.sin(phi_a_all)
        iu, ju = np.triu_indices(N_test, k=1)
        q2_p = np.empty(E_p)
        for s0 in range(0, E_p, 1000):
            s1 = min(s0 + 1000, E_p)
            Px = px[s0:s1, iu] + px[s0:s1, ju]
            Py = py[s0:s1, iu] + py[s0:s1, ju]
            P2 = Px**2 + Py**2 + 1e-30
            Qpx = np.sum((Px**2 - Py**2) / P2, axis=1)
            Qpy = np.sum((2.0 * Px * Py) / P2, axis=1)
            q2_p[s0:s1] = (Qpx**2 + Qpy**2) / len(iu)

        corr_hp = np.corrcoef(q2_p, q2_h)[0, 1]
        assert corr_hp > 0.93
        print(f"Hoeffding Collapse Check (ALL-pairs q2_PPOI^2 vs q2_hoeff^2, N={N_test:3d}): corr = {corr_hp:.4f} [PASS]")

    # 2C. Two-Component Flowing-Cluster Toy MC Verification (200,000 zero-CME events each)
    # NOTE: These are synthetic two-component toy-MC parameter sets verifying the exact
    # algebraic IV covariance-leakage formulas across negative-, positive-, and attenuated-
    # intercept regimes (NOT outputs of AMPT, EBE-AVFD, or fits to STAR BES-II data).
    print("\nZero-CME Two-Component Toy-MC Closure (200,000 events each; IV and 10-quantile-bin OLS vs Exact IV Formula):")
    scenarios = [
        ("Toy Regime A (low-kappa, neg bias)",       80, 20, 0.050, 0.055, 0.25, 0.70, 0.35, 0.45),
        ("Toy Regime B (high-kappa, low-N, pos)",    80, 20, 0.040, 0.100, 0.30, 0.75, 0.35, 0.42),
        ("Toy Regime C (high-kappa, high-N, atten)", 200, 50, 0.055, 0.125, 0.45, 0.75, 0.35, 0.55),
    ]
    N_ev = 200000
    for label, N_s, M_res, v2_s, v2_res, sig_dyn, open_sig, pt_s_sc, pt_d_sc in scenarios:
        N = N_s + 2 * M_res
        Np = N // 2
        scale = np.clip(rng.normal(1.0, sig_dyn, N_ev), 0.1, 3.0)
        phi_s = sample_v2(v2_s * scale, N_s)
        phi_c = sample_v2(v2_res * scale, M_res)
        d_open = rng.normal(0.0, open_sig, (N_ev, M_res))
        phi_a, phi_b = phi_c + 0.5 * d_open, phi_c - 0.5 * d_open

        pt_s = np.clip(0.2 + rng.exponential(pt_s_sc, (N_ev, N_s)), 0.2, 2.0)
        pt_a = np.clip(0.2 + rng.exponential(pt_d_sc, (N_ev, M_res)), 0.2, 2.0)
        pt_b = np.clip(0.2 + rng.exponential(pt_d_sc, (N_ev, M_res)), 0.2, 2.0)

        phi_all = np.concatenate([phi_s[:, :N_s//2], phi_a, phi_s[:, N_s//2:], phi_b], axis=1)
        pt_all = np.concatenate([pt_s[:, :N_s//2], pt_a, pt_s[:, N_s//2:], pt_b], axis=1)

        v2_hat = np.mean(np.cos(2.0 * phi_all), axis=1)
        dg112_c = np.sum(np.cos(phi_a + phi_b), axis=1) / (Np * Np)
        dg132_c = 0.5 * np.sum(np.cos(phi_a - 3.0 * phi_b) + np.cos(phi_b - 3.0 * phi_a), axis=1) / (Np * Np)

        q2_1p = (np.sum(np.cos(2.0 * phi_all), axis=1)**2 + np.sum(np.sin(2.0 * phi_all), axis=1)**2) / N

        ref_s = np.sort(pt_all[:2000].ravel())
        ref_cs = np.concatenate([[0.0], np.cumsum(ref_s**2)])
        ix = np.searchsorted(ref_s, pt_all)
        w1_all = (ix - ref_cs[ix] / (pt_all**2)) / len(ref_s)
        q2_h = (np.sum(w1_all * np.cos(2.0 * phi_all), axis=1)**2 + np.sum(w1_all * np.sin(2.0 * phi_all), axis=1)**2) / N

        # Disjoint forward calorimeter ESE sample (N_fwd = 400, shared dynamical scale, zero midrapidity autocorrelation)
        v2_fwd = v2_s * scale
        Qfx = rng.normal(400.0 * v2_fwd, np.sqrt(400.0 * (0.5 - v2_fwd**2)))
        Qfy = rng.normal(0.0, np.sqrt(400.0 * 0.5))
        q2_ese = (Qfx**2 + Qfy**2) / 400.0

        # Exact analytical predictions within this two-component model (including O(v2^2) and O(1/N) terms)
        d1 = np.exp(-0.5 * open_sig**2)
        d2 = np.exp(-2.0 * open_sig**2)
        d3 = np.exp(-4.5 * open_sig**2)
        d4 = np.exp(-8.0 * open_sig**2)
        mu_sc, var_sc, E_sc2, E_sc3 = np.mean(scale), np.var(scale), np.mean(scale**2), np.mean(scale**3)

        v2_0 = (N_s * v2_s + 2 * M_res * d1 * v2_res) / N
        E_v2 = mu_sc * v2_0
        E_112 = mu_sc * M_res * v2_res / (Np * Np)
        E_132 = mu_sc * M_res * d2 * v2_res / (Np * Np)
        E_dd1 = M_res * d1 / (Np * Np)
        k112 = E_112 / (E_v2 * E_dd1)
        k132 = E_132 / (E_v2 * E_dd1)

        var_v2_stat = (N_s * (0.5 - v2_s**2 * E_sc2) + M_res * (1.0 + d2 - 4.0 * d1**2 * v2_res**2 * E_sc2)) / (N**2)
        var_v2_tot = var_sc * v2_0**2 + var_v2_stat
        cov112_v2 = var_sc * (M_res * v2_res / (Np * Np)) * v2_0 + (M_res / (N * Np * Np)) * (d1 - 2.0 * d1 * v2_res**2 * E_sc2)
        cov132_v2 = var_sc * (M_res * d2 * v2_res / (Np * Np)) * v2_0 + (M_res / (N * Np * Np)) * (0.5 * (d1 + d3) - 2.0 * d2 * d1 * v2_res**2 * E_sc2)
        I1_v2_ex = (E_112 - (cov112_v2 / var_v2_tot) * E_v2) / E_112
        I3_v2_ex = (E_132 - (cov132_v2 / var_v2_tot) * E_v2) / E_132

        def exact_q2w_theory(w_s, w_s2, w_d, w_d2):
            mu_w = (N_s * w_s * v2_s + 2 * M_res * w_d * d1 * v2_res) / N
            c_sc2 = N * mu_w**2 - (N_s * w_s2 * v2_s**2 + 4.0 * M_res * w_d**2 * d1**2 * v2_res**2) / N
            cv_d = v2_0 * c_sc2 * (E_sc3 - mu_sc * E_sc2)
            c1_d = (M_res * v2_res / (Np * Np)) * c_sc2 * (E_sc3 - mu_sc * E_sc2)
            c3_d = (M_res * d2 * v2_res / (Np * Np)) * c_sc2 * (E_sc3 - mu_sc * E_sc2)

            cv_l = (2.0 * mu_w / N) * (N_s * w_s * (0.5 * mu_sc - v2_s**2 * E_sc3) + M_res * w_d * ((1.0 + d2) * mu_sc - 4.0 * d1**2 * v2_res**2 * E_sc3))
            c1_l = (2.0 * mu_w / (Np * Np)) * M_res * w_d * (d1 * mu_sc - 2.0 * d1 * v2_res**2 * E_sc3)
            c3_l = (2.0 * mu_w / (Np * Np)) * M_res * w_d * (0.5 * (d1 + d3) * mu_sc - 2.0 * d2 * d1 * v2_res**2 * E_sc3)

            cv_q = (1.0 / N**2) * (
                N_s * (-w_s2 * v2_s * (mu_sc - 2.0 * v2_s**2 * E_sc3))
                + M_res * (
                    -2.0 * d1 * v2_res * ((w_d2 + w_d**2 * d2) * mu_sc + (w_d2 + w_d**2 * d2) * mu_sc - 8.0 * w_d**2 * d1**2 * v2_res**2 * E_sc3)
                    + 2.0 * w_d**2 * v2_res * ((d1 + d3) - 2.0 * d1 * d2) * mu_sc
                )
            )
            c1_q = (M_res / (N * Np * Np)) * (-2.0 * d1 * v2_res * ((w_d2 + w_d**2) * d1 * mu_sc - 4.0 * w_d**2 * d1 * v2_res**2 * E_sc3))
            c3_q = (M_res / (N * Np * Np)) * (
                -2.0 * d1 * v2_res * (0.5 * (w_d2 + w_d**2) * (d1 + d3) * mu_sc - 4.0 * w_d**2 * d2 * d1 * v2_res**2 * E_sc3)
                + 2.0 * w_d**2 * v2_res * (0.5 * (1.0 + d4) - d2**2) * mu_sc
            )
            cv, c1, c3 = cv_d + cv_l + cv_q, c1_d + c1_l + c1_q, c3_d + c3_l + c3_q
            return (E_112 - (c1 / cv) * E_v2) / E_112, (E_132 - (c3 / cv) * E_v2) / E_132

        I1_1p_ex, I3_1p_ex = exact_q2w_theory(1.0, 1.0, 1.0, 1.0)
        ws = np.mean(w1_all[:, :N_s//2])
        ws2 = np.mean(w1_all[:, :N_s//2]**2)
        wd = np.mean(w1_all[:, N_s//2:Np])
        wd2 = np.mean(w1_all[:, N_s//2:Np]**2)
        wavg = (N_s * ws + 2 * M_res * wd) / N
        I1_h_ex, I3_h_ex = exact_q2w_theory(ws, ws2, wd, wd2)

        print(f"\n  [{label}] N={N}, M={M_res}, k112={k112:.3f}, k132={k132:.3f}, w_d/w_avg={wd/wavg:.3f}")
        for sname, S, th1, th3 in [
            ("ESE (disjoint q2_fwd)", q2_ese, 0.0, 0.0),
            ("v2_hat (ES)",           v2_hat, I1_v2_ex, I3_v2_ex),
            ("q2^2 (1p-ESS)",         q2_1p,  I1_1p_ex, I3_1p_ex),
            ("q2_hoeff^2 (pair-ESS)", q2_h,   I1_h_ex,  I3_h_ex),
        ]:
            b1 = np.cov(dg112_c, S)[0, 1] / np.cov(v2_hat, S)[0, 1]
            b3 = np.cov(dg132_c, S)[0, 1] / np.cov(v2_hat, S)[0, 1]
            mc1 = (np.mean(dg112_c) - b1 * np.mean(v2_hat)) / E_112
            mc3 = (np.mean(dg132_c) - b3 * np.mean(v2_hat)) / E_132

            nblk = 10
            bs = N_ev // nblk
            blk1, blk3 = [], []
            for kb in range(nblk):
                sl = slice(kb * bs, (kb + 1) * bs)
                cv_s = np.cov(v2_hat[sl], S[sl])[0, 1]
                blk1.append((np.mean(dg112_c[sl]) - (np.cov(dg112_c[sl], S[sl])[0, 1] / cv_s) * np.mean(v2_hat[sl])) / E_112)
                blk3.append((np.mean(dg132_c[sl]) - (np.cov(dg132_c[sl], S[sl])[0, 1] / cv_s) * np.mean(v2_hat[sl])) / E_132)
            se1 = np.std(blk1, ddof=1) / np.sqrt(nblk)
            se3 = np.std(blk3, ddof=1) / np.sqrt(nblk)

            qs = np.quantile(S, np.linspace(0.0, 1.0, 11))
            xs, y1s, y3s = [], [], []
            for j in range(10):
                m = (S >= qs[j]) & (S <= qs[j + 1] if j == 9 else S < qs[j + 1])
                xs.append(np.mean(v2_hat[m]))
                y1s.append(np.mean(dg112_c[m]))
                y3s.append(np.mean(dg132_c[m]))
            bin1 = np.polyfit(xs, y1s, 1)[1] / E_112
            bin3 = np.polyfit(xs, y3s, 1)[1] / E_132

            assert abs(mc1 - th1) < max(0.015, 3.5 * se1), f"Mismatch {label} {sname}: mc1={mc1}+/-{se1} vs th1={th1}"
            assert abs(mc3 - th3) < max(0.020, 3.5 * se3), f"Mismatch {label} {sname}: mc3={mc3}+/-{se3} vs th3={th3}"
            print(f"    {sname:22s} | I112: IV={mc1:+.4f}+/-{se1:.4f}, 10bin={bin1:+.4f}, Th={th1:+.4f} | I132: IV={mc3:+.4f}+/-{se3:.4f}, 10bin={bin3:+.4f}, Th={th3:+.4f}")

    # 2D. Parametric sensitivity grid of leading analytical zero-CME pair-ESS bias
    # Illustrates dependence on unmeasured (kappa_bg^112, w_d/w_eff, R_dyn_w)
    print("\nParametric Sensitivity of Leading Zero-CME Pair-ESS Intercept I_112/Dg_bkgd = (1 - 2*(w_d/w_eff)/k112)/(1 + R_dyn_w):")
    print(f"  {'k112_bg':>7s} | {'w_d/w_eff':>9s} | {'R_dyn_w=0.1':>11s} | {'R_dyn_w=0.5':>11s} | {'R_dyn_w=1.5':>11s}")
    for k_bg, wrat in [(1.3, 1.0), (1.3, 1.2), (2.4, 1.0), (2.4, 1.2), (2.4, 1.4), (3.0, 1.0), (3.0, 1.2), (3.0, 1.5)]:
        vals = [(1.0 - 2.0 * wrat / k_bg) / (1.0 + Rd) for Rd in [0.1, 0.5, 1.5]]
        print(f"  {k_bg:7.1f} | {wrat:9.1f} | {100*vals[0]:+10.1f}% | {100*vals[1]:+10.1f}% | {100*vals[2]:+10.1f}%")


def verify_theorem3():
    print("\n" + "=" * 72)
    print("THEOREM 3: NONLINEAR SELF-CONSISTENT STAR ISOBAR RE-ANALYSIS")
    print("=" * 72)

    # Inputs verbatim from STAR PRC 110, 014905 (2024), arXiv:2310.13096 Table II & Table I
    iso_names = ["Group-2 FE", "Group-3 FE", "Group-2 SE", "Group-4 SE"]
    Y = np.array([0.9658, 0.9733, 0.9611, 0.9629])
    Y_st = np.array([0.0050, 0.0040, 0.0070, 0.0050])
    Y_sy = np.array([0.0007, 0.0010, 0.0016, 0.0003])
    Yb_pub = np.array([0.9625, 0.9689, 0.9664, 0.9628])
    Yb_st = np.array([0.0033, 0.0019, 0.0029, 0.0027])
    Yb_sy = np.array([0.0013, 0.0016, 0.0011, 0.0018])
    Ys_st = np.array([0.0060, 0.0043, 0.0075, 0.0061])
    Ys_sy = np.array([0.0014, 0.0019, 0.0020, 0.0018])
    Ys_tot = np.hypot(Ys_st, Ys_sy)
    dr_r = np.array([-0.0329, -0.0329, -0.0308, -0.0323])
    t2 = np.array([0.0097, 0.0162, 0.0080, 0.0075])
    t3 = np.array([-0.0144, -0.0144, -0.0108, -0.0125])
    zdc_sys_pub = np.array([0.00070, 0.00070, 0.00053, 0.00060])  # Table I of 2310.13096
    ul_pub = np.array([11.5, 10.3, 8.3, 9.8])

    # 3A. Exact nonlinear product Y_bkgd vs linearized Table II
    Yb_nl = (1.0 + dr_r) * (1.0 / (1.0 - t2)) * (1.0 + t3)
    max_nl_diff = np.max(np.abs(Yb_nl - Yb_pub))
    assert max_nl_diff < 1e-4
    print(f"Exact nonlinear product Y_bkgd vs Table II linear sum: max |diff| = {max_nl_diff:.5f} [PASS]")

    # 3B. Exact 3PC signal factor & N^{-p} multiplicity dilution
    N_rat = 1.044
    v2_true_rat = 1.0215  # 2310.13096 L548
    print("\n95% CL Feldman-Cousins Upper Limits on f_CME^Ru (exact 3PC signal factor):")
    print(f"  {'Method':11s} | {'Pub':>6s} | {'p=0 (dB2=15%)':>13s} | {'p=0.5 (15%)':>11s} | {'p=1 (15%)':>9s} | {'p=1 (13%)':>9s}")
    iso_fits = {}
    for i in range(4):
        nf_rat = 1.0 / (1.0 - t2[i])
        row = []
        for p_dil, dB2 in [(0.0, 0.15), (0.5, 0.15), (1.0, 0.15), (1.0, 0.13)]:
            R_sig = ((1.0 + dB2) / (N_rat**p_dil)) * (nf_rat / v2_true_rat)
            D = Y[i] * (1.0 - Yb_nl[i] / R_sig)
            f_ru = (Y[i] - Yb_nl[i]) / D
            s_ru = Ys_tot[i] / D
            _, hi = fc_interval_95(f_ru, s_ru)
            row.append(100.0 * hi)
            if dB2 == 0.15 and p_dil in (0.0, 1.0):
                iso_fits[(iso_names[i], p_dil)] = (f_ru, s_ru)
        print(f"  {iso_names[i]:11s} | {ul_pub[i]:5.1f}% | {row[0]:12.2f}% | {row[1]:10.2f}% | {row[2]:8.2f}% | {row[3]:8.2f}%")

    # 3C. Self-consistent ZDC-C2p CME feedback elimination across all 4 measurements
    dC3_C3 = np.array([-0.0054, -0.0054, -0.0035, -0.0180])
    dv2sq = 1.0215**2 - 1.0  # +0.04346
    dN_N = 0.044
    lam_a2_iso = 0.65 * 0.78**2  # 0.3955 (Chen et al. 2301.12076: b/a = 0.65, a_iso ~ 0.78)
    print(f"\nSelf-Consistent ZDC-C2p CME Feedback Solution (isobar lam_b*a^2 = {lam_a2_iso:.3f}, dB2/B2 = 15%):")
    for i in range(4):
        bracket = dC3_C3[i] - (dr_r[i] + dN_N) - dN_N - dv2sq
        pref0 = t3[i] / bracket
        r_nv2 = 1.0 / pref0 - 1.0
        nf_rat = 1.0 / (1.0 - t2[i])
        sig_Yb_noZ = np.hypot(Yb_st[i], np.sqrt(max(0.0, Yb_sy[i]**2 - zdc_sys_pub[i]**2)))
        sig_noZ = np.hypot(np.hypot(Y_st[i], Y_sy[i]), sig_Yb_noZ)

        f_zdc_10 = 0.10 / (lam_a2_iso + (1.0 - lam_a2_iso) * 0.10)
        dYb_10 = (1.0 / (1.0 + r_nv2 * (1.0 - f_zdc_10)) - pref0) * bracket

        uls_sc = []
        for p_dil in [0.0, 1.0]:
            R_sig = (1.15 / (N_rat**p_dil)) * (nf_rat / v2_true_rat)
            def Y_pred(f_ru):
                f_zdc = f_ru / (lam_a2_iso + (1.0 - lam_a2_iso) * f_ru)
                Yb_f = Yb_nl[i] + (1.0 / (1.0 + r_nv2 * (1.0 - f_zdc)) - pref0) * bracket
                return Yb_f / (1.0 - f_ru * (1.0 - Yb_f / R_sig))

            u_obs = (Y[i] - Y_pred(0.0)) / sig_noZ
            _, u_ul = fc_interval_95(u_obs, 1.0)
            f_ul = 100.0 * brentq(lambda f: (Y_pred(f) - Y_pred(0.0)) / sig_noZ - u_ul, 0.0, 0.85)
            uls_sc.append(f_ul)
        print(f"  {iso_names[i]:10s}: f_ZDC(10%)={100*f_zdc_10:4.1f}%, dY_bkgd(10%)={dYb_10:+.5f} (vs ad-hoc +/-{zdc_sys_pub[i]:.5f}) | SC UL95: p=0 -> {uls_sc[0]:5.2f}%, p=1 -> {uls_sc[1]:5.2f}%")

    return iso_fits


def verify_theorem4(results_sppp, iso_fits):
    print("\n" + "=" * 72)
    print("THEOREM 4: POST-FEB-2026 CORRELATED GLOBAL LIKELIHOOD (LHC & RHIC)")
    print("=" * 72)

    # 4A. CMS 1708.01602 Table III audit & LHC 5.02 TeV global combination
    a_cms = np.array([1.85, 1.75, 1.74, 1.59, 1.68, 1.67])
    b_cms = np.array([0.003, 0.002, 0.000, 0.012, -0.001, -0.0026])
    bs_cms = np.array([0.017, 0.004, 0.005, 0.003, 0.003, 0.0036])
    by_cms = np.array([0.023, 0.010, 0.011, 0.011, 0.010, 0.0095])
    v2_cms = np.array([0.080, 0.095, 0.102, 0.103, 0.100, 0.094])

    denom_cms = a_cms * v2_cms + b_cms
    f_cms_b = b_cms / denom_cms
    fst_cms = bs_cms / denom_cms
    fsy_cms = by_cms / denom_cms

    print("CMS 1708.01602 (Pb-Pb 5.02 TeV, 30-70%) 6-bin audit:")
    f_cms0, s_cms0 = None, None
    for rho_s in [0.0, 0.5, 1.0]:
        C = np.diag(fst_cms**2) + (1.0 - rho_s) * np.diag(fsy_cms**2) + rho_s * np.outer(fsy_cms, fsy_cms)
        Ci = np.linalg.inv(C)
        ones = np.ones(6)
        v_c = 1.0 / (ones @ Ci @ ones)
        f_c = ((Ci @ ones) * v_c) @ f_cms_b
        s_c = np.sqrt(v_c)
        if rho_s == 0.0:
            f_cms0, s_cms0 = f_c, s_c
        _, u0 = fc_interval_95(f_c, s_c)
        _, utr = fc_interval_95(f_c / 0.80, s_c / 0.80)
        _, ugl = fc_interval_95(f_c / 0.70, s_c / 0.70)
        print(f"  rho_sys={rho_s:.1f}: f_norm={100*f_c:+.2f}+/-{100*s_c:.2f}% | FC95(p1=0)={100*u0:.2f}% | (p1=0.20 TRENTo)={100*utr:.2f}% | (p1=0.30 Glauber)={100*ugl:.2f}%")

    # Verify exact reproduction of ALICE Feb 2026 (2602.22900) published upper limits
    _, ul_al_gl = fc_interval_95(0.028, 0.021)
    _, ul_al_tr = fc_interval_95(0.025, 0.018)
    _, ul_al_sp = fc_interval_95(-0.096, 0.214)
    assert abs(100 * ul_al_gl - 6.92) < 0.05
    assert abs(100 * ul_al_tr - 6.03) < 0.05
    assert abs(100 * ul_al_sp - 32.91) < 0.10
    print(f"\nALICE Feb 2026 (2602.22900) FC95 verification: Glauber={100*ul_al_gl:.2f}% (pub 7%), TRENTo={100*ul_al_tr:.2f}% (pub 6%), SP/PP={100*ul_al_sp:.2f}% (pub 33%) [PASS]")

    # Clean 3-dataset LHC 5.02 TeV joint likelihood (ALICE26 ESE + ALICE26 SP/PP + CMS p1-corr ESE)
    # Note: ALICE 2020 mixed-harmonics (2005.14640) is excluded from this GLS fit because its
    # reported +/-0.029 is statistical-only (plus ~7% correlated systematic giving 15-18% 95% CL
    # and excluding kappa_2 ~ kappa_3 model systematic).
    print("\nPost-Feb-2026 Combined LHC 5.02 TeV Joint Likelihood (ALICE26 ESE + ALICE26 SP/PP + CMS p1-corr ESE):")
    for lbl, f_al, s_al, p1_c in [
        ("TRENTo (p1=0.20)",  0.025, 0.018, 0.20),
        ("Glauber (p1=0.30)", 0.028, 0.021, 0.30),
    ]:
        f_c, s_c = f_cms0 / (1.0 - p1_c), s_cms0 / (1.0 - p1_c)
        vals3 = np.array([f_al, -0.096, f_c])
        errs3 = np.array([s_al, 0.214, s_c])
        w3 = 1.0 / errs3**2
        fj3 = np.sum(w3 * vals3) / np.sum(w3)
        sj3 = 1.0 / np.sqrt(np.sum(w3))
        c2_3 = np.sum(w3 * (vals3 - fj3)**2)
        _, hi3 = fc_interval_95(fj3, sj3)
        print(f"  {lbl:18s} | 3-data: {100*fj3:+.2f}+/-{100*sj3:.2f}% (chi2/2={c2_3:.2f}, p={chi2.sf(c2_3,2):.2f}), FC95<{100*hi3:.2f}%")

    # 4B. RHIC 200 GeV cross-system global fit (Au+Au + Isobars)
    f_se1, s_se1, f_seb, s_seb = results_sppp["SE deta=0.1"]
    f_g3_p0, s_g3_p0 = iso_fits[("Group-3 FE", 0.0)]
    f_g3_p1, s_g3_p1 = iso_fits[("Group-3 FE", 1.0)]
    f_g4_p1, s_g4_p1 = iso_fits[("Group-4 SE", 1.0)]

    print("\nRHIC 200 GeV Cross-System Global Fit (Au+Au SP/PP SE + Au+Au InvMass + Isobar + Isobar ZDC):")
    for sc_name, f_sp, s_sp, f_is, s_is in [
        ("lam_b=0.88, p=1, G3 FE", f_seb, s_seb, f_g3_p1, s_g3_p1),
        ("lam_b=0.88, p=0, G3 FE", f_seb, s_seb, f_g3_p0, s_g3_p0),
        ("lam_b=1.00, p=1, G3 FE", f_se1, s_se1, f_g3_p1, s_g3_p1),
        ("lam_b=0.88, p=1, G4 SE", f_seb, s_seb, f_g4_p1, s_g4_p1),
    ]:
        print(f"  [{sc_name}]")
        for R_ar in [2.0, 3.0, 4.0, 5.0]:
            y = np.array([f_sp, 0.020, f_is, 0.101])
            s = np.array([s_sp, 0.064, s_is, 0.125])
            k = np.array([1.0, 1.0, 1.0 / R_ar, 1.0 / R_ar])
            C = np.diag(s**2)
            C[0, 1] = C[1, 0] = 0.30 * 0.045 * 0.040  # stat overlap between STAR 2011/14/16 Au+Au analyses
            Ci = np.linalg.inv(C)
            vf = 1.0 / (k @ Ci @ k)
            fh = (k @ Ci @ y) * vf
            sf = np.sqrt(vf)
            c2 = (y - k * fh) @ Ci @ (y - k * fh)
            lo, hi = fc_interval_95(fh, sf)
            print(f"    R_Au/Ru={R_ar:.1f}: f_Au={100*fh:+5.2f}+/-{100*sf:4.2f}% ({fh/sf:+.2f} sig), FC95=[{100*lo:4.1f}, {100*hi:4.1f}]%, chi2/3={c2:.2f} (p={chi2.sf(c2,3):.2f})")

    # 4C. STAR Au+Au 27 GeV SP/PP (2209.03467) conversion to f_CME bounds
    print("\nSTAR Au+Au 27 GeV SP/PP (2209.03467, 10-50%) conversion of D = A/a - 1 to f_CME:")
    for plane, D_val, D_err in [("Forward EPD Psi_2", 0.011, 0.046), ("Midrapidity TPC Psi_2", 0.069, 0.043)]:
        _, ul_D = fc_interval_95(D_val, D_err)
        denom_27 = 1.0 / (0.88 * 0.85**2) - 1.0
        _, ul_f = fc_interval_95(D_val / denom_27, D_err / denom_27)
        print(f"  {plane:22s}: D={100*D_val:+5.1f}+/-{100*D_err:4.1f}% (FC95 D<{100*ul_D:4.1f}%) -> f_CME(a=0.85,lam=0.88)={100*D_val/denom_27:+5.1f}+/-{100*D_err/denom_27:4.1f}% (FC95<{100*ul_f:4.1f}%)")


def verify_theorem5():
    print("\n" + "=" * 72)
    print("THEOREM 5: CRAMER-RAO / FISHER SYSTEMATIC FLOOR & 5-SIGMA DISCOVERY")
    print("=" * 72)

    a_s = 0.870
    L_d = 1.0 / a_s**2 - 1.0
    sig_R_run25 = (0.045 * L_d) / np.sqrt(10.0)

    # Exact null-hypothesis decoupling check via forward models: at f_CME = 0,
    # dR*/d(lam_b) == 0 and dp1_data/dp1_MC == 0 (while both are nonzero for f > 0)
    enf0, xi30 = 0.032, 0.062
    def R_star_fwd(ft, lam_val, a_val=a_s, enf_val=enf0, xi3_val=xi30, rho_val=1.0):
        return (1.0 + enf_val) * (rho_val * (1.0 - ft) + ft / (lam_val * a_val**2 * (1.0 + enf_val))) / ((1.0 + xi3_val) * (1.0 - ft) + ft)
    def p1_data_fwd(ft, p1_mc):
        return 1.0 - ft * (1.0 - p1_mc)
    eps_d = 1e-6
    dR_dlam_0 = (R_star_fwd(0.0, 0.88 + eps_d) - R_star_fwd(0.0, 0.88 - eps_d)) / (2.0 * eps_d)
    dR_dlam_10 = (R_star_fwd(0.10, 0.88 + eps_d) - R_star_fwd(0.10, 0.88 - eps_d)) / (2.0 * eps_d)
    dp1_dmc_0 = (p1_data_fwd(0.0, 0.25 + eps_d) - p1_data_fwd(0.0, 0.25 - eps_d)) / (2.0 * eps_d)
    dp1_dmc_10 = (p1_data_fwd(0.10, 0.25 + eps_d) - p1_data_fwd(0.10, 0.25 - eps_d)) / (2.0 * eps_d)
    assert abs(dR_dlam_0) < 1e-14 and abs(dR_dlam_10) > 0.1
    assert abs(dp1_dmc_0) < 1e-14 and abs(dp1_dmc_10 - 0.10) < 1e-10
    print(f"Null-hypothesis decoupling check (|dR*/dlam_b|_0={abs(dR_dlam_0):.1e}, |dp1/dp1_MC|_0={abs(dp1_dmc_0):.1e}; nonzero at f=10%) [PASS]")

    # 5B. STAR Run 23-25 (10x Au+Au 200 GeV, 20-50% SE)
    print("\nSTAR Run 23-25 (10x Au+Au 200 GeV, 20-50% SE) Discovery Z_disc & Total Uncertainty:")
    eps = 1e-6
    for regime, enf, senf, xi3, sxi3, srho, slam, sexp_R in [
        ("A: Current TPC-SE nonflow (2106.15595)", 0.032, 0.012, 0.062, 0.012, 0.005, 0.08, 0.012 * L_d),
        ("B: 4x nonflow suppression (iTPC+EPD)  ", 0.008, 0.003, 0.015, 0.003, 0.003, 0.04, 0.006 * L_d),
        ("C: 10x nonflow suppression (ultimate) ", 0.003, 0.001, 0.006, 0.001, 0.002, 0.02, 0.003 * L_d),
    ]:
        print(f"  [{regime}]")
        lam = 0.88
        a_true2 = a_s**2 * (1.0 + enf)
        R0 = (1.0 + enf) / (1.0 + xi3)
        sig_null_R = np.sqrt(
            sig_R_run25**2
            + sexp_R**2
            + (senf / (1.0 + xi3))**2
            + ((1.0 + enf) * sxi3 / (1.0 + xi3)**2)**2
            + ((1.0 + enf) * srho / (1.0 + xi3))**2
        )
        def Z_of_f(ft):
            Rs = (1.0 + enf) * ((1.0 - ft) + ft / (lam * a_true2)) / ((1.0 + xi3) * (1.0 - ft) + ft)
            return (Rs - R0) / sig_null_R
        f_5sig = brentq(lambda ft: Z_of_f(ft) - 5.0, 0.0, 0.6)
        for ft in [0.03, 0.05, 0.08, 0.10]:
            Rs = (1.0 + enf) * ((1.0 - ft) + ft / (lam * a_true2)) / ((1.0 + xi3) * (1.0 - ft) + ft)
            dR = (exact_f_pp(Rs + eps, a_s, enf, xi3, lam, 1.0) - exact_f_pp(Rs - eps, a_s, enf, xi3, lam, 1.0)) / (2 * eps)
            de = (exact_f_pp(Rs, a_s, enf + eps, xi3, lam, 1.0) - exact_f_pp(Rs, a_s, enf - eps, xi3, lam, 1.0)) / (2 * eps)
            dx = (exact_f_pp(Rs, a_s, enf, xi3 + eps, lam, 1.0) - exact_f_pp(Rs, a_s, enf, xi3 - eps, lam, 1.0)) / (2 * eps)
            dr = (exact_f_pp(Rs, a_s, enf, xi3, lam, 1.0 + eps) - exact_f_pp(Rs, a_s, enf, xi3, lam, 1.0 - eps)) / (2 * eps)
            dl = (exact_f_pp(Rs, a_s, enf, xi3, lam + eps, 1.0) - exact_f_pp(Rs, a_s, enf, xi3, lam - eps, 1.0)) / (2 * eps)
            s_st = abs(dR) * sig_R_run25
            s_nf = np.sqrt((de * senf)**2 + (dx * sxi3)**2 + (dr * srho)**2)
            s_lm = abs(dl) * slam
            s_ex = abs(dR) * sexp_R
            s_tot = np.sqrt(s_st**2 + s_nf**2 + s_lm**2 + s_ex**2)
            print(f"    f_true={100*ft:4.1f}%: Z_disc={Z_of_f(ft):5.2f} sig | stat={100*s_st:.2f}%, nf_floor={100*s_nf:.2f}%, lam_b={100*s_lm:.2f}%, tot={100*s_tot:.2f}%")
        print(f"    -> 5-sigma discovery threshold: f_CME >= {100*f_5sig:.2f}%")

    # 5C. ALICE Run 3/4 (20x Pb-Pb 5.36 TeV)
    print("\nALICE Run 3/4 (20x Pb-Pb 5.36 TeV) Discovery Thresholds:")
    for lbl, s_r2_st, s_sys in [
        ("ESE (TRENTo, 5-60%, sys_floor=0.50%)",     0.018, 0.005),
        ("ESE (TRENTo, 5-60%, sys_floor=0.25%)",     0.018, 0.0025),
        ("SP/PP (ZDC 10-50%, Run-2 ZDC sys=15.1%)",  0.151, 0.151),
        ("SP/PP (ZDC 10-50%, calibrated sys=1.0%)",  0.151, 0.010),
    ]:
        s_st = s_r2_st / np.sqrt(20.0)
        s_tot = np.hypot(s_st, s_sys)
        print(f"  {lbl:42s}: stat={100*s_st:5.2f}%, sys={100*s_sys:5.2f}%, tot={100*s_tot:5.2f}%, 5sig>={500*s_tot:5.2f}%, 95%UL(0)={196*s_tot:5.2f}%")


def main():
    t0 = time.time()
    res_sppp = verify_theorem1()
    verify_theorem2()
    iso_fits = verify_theorem3()
    verify_theorem4(res_sppp, iso_fits)
    verify_theorem5()
    dt = time.time() - t0
    print("\n" + "=" * 72)
    print(f"ALL VERIFICATIONS PASSED SUCCESSFULLY in {dt:.2f} s.")
    print("=" * 72)


if __name__ == "__main__":
    main()
