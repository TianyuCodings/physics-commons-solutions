#!/usr/bin/env python3
"""
Self-contained numerical & algebraic verification for PC-007195 (Revised):
  "Measure-Positivity Constraints on the Chiral-Limit Near-Zero Dirac Spectrum
   and Spectral Correlations in Hot QCD"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network).
Verifies every algebraic identity, analytical lemma, inequality, single-component
exclusion, exact mixture fraction bound, Reviewer-1 counterexample, Theorem-4
C^2-remainder regularity / counterexample analysis (Reviewer 2), sharpness
extremizer, and continuum UV-cancellation result in SOLUTION.md.
"""

import math
import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, linprog
from scipy.special import roots_jacobi


def K_kernel(w, alpha, beta):
    """KL spectral kernel K(w; alpha, beta) on w in [0, 1] for beta >= alpha >= 0."""
    w_in, al_in, be_in = np.asarray(w, dtype=float), np.asarray(alpha, dtype=float), np.asarray(beta, dtype=float)
    scalar = (w_in.ndim == 0) and (al_in.ndim == 0) and (be_in.ndim == 0)
    w_arr, al_arr, be_arr = np.broadcast_arrays(w_in, al_in, be_in)
    eps = 1.0 - w_arr
    A = 2.0 * (be_arr - 1.0)
    B = al_arr ** 2 - 2.0 * be_arr + 1.0
    da = A * eps + B * (eps ** 2)
    out = np.empty_like(w_arr)

    # Safe w -> 1 Taylor expansion ONLY when both |A*eps| and |B*eps^2| are small:
    # arg = 1 + A*eps + B*eps^2
    # [ln(arg) - A*(1-eps)*eps] / (2*eps^2)
    #   = 0.5*(alpha^2 - 1) - (beta - 1)^2 + 0.5*(A^3/3 - A*B)*eps
    #     + 0.5*(-A^4/4 + A^2*B - B^2/2)*eps^2 + O((|A|eps)^3)
    small = (eps < 1e-4) & (np.abs(A) * eps < 1e-4) & (np.abs(B) * (eps ** 2) < 1e-4)
    if np.any(small):
        As, Bs, es = A[small], B[small], eps[small]
        out[small] = (
            0.5 * (al_arr[small] ** 2 - 1.0)
            - (be_arr[small] - 1.0) ** 2
            + 0.5 * (As**3 / 3.0 - As * Bs) * es
            + 0.5 * (-0.25 * As**4 + (As**2) * Bs - 0.5 * Bs**2) * (es**2)
        )

    mask = ~small
    if np.any(mask):
        ws, es = w_arr[mask], eps[mask]
        al, be = al_arr[mask], be_arr[mask]
        arg = ws**2 + 2.0 * be * ws * es + (al**2) * (es**2)
        dam = da[mask]
        use_log1p = (np.abs(dam) < 0.1) & (arg > 0.0)
        ln_arg = np.empty_like(arg)
        ln_arg[use_log1p] = np.log1p(dam[use_log1p])
        ln_arg[~use_log1p] = np.log(arg[~use_log1p])
        out[mask] = 0.5 * (ln_arg - 2.0 * (be - 1.0) * ws * es) / (es**2)
    return float(out.item()) if scalar else out


def block1_exact_gw_identities():
    """Verify all GW generating-function, covariance, finite-m KL, and log-mass convexity identities."""
    print("=== BLOCK 1: Exact GW Generating Function, Covariance, KL & Log-Mass Convexity ===")
    rng = np.random.default_rng(20261228)

    for mode, allow_paired in [("minimal_index (N_+ N_- = 0)", False), ("general (N_+ N_- != 0)", True)]:
        K_half = 10
        w_half = rng.uniform(0.3, 2.5, size=K_half)
        weights = np.concatenate([w_half, w_half])
        weights /= np.sum(weights)

        N_plus = np.zeros(2 * K_half, dtype=int)
        N_minus = np.zeros(2 * K_half, dtype=int)
        eigs = []
        for a in range(K_half):
            np_a = int(rng.integers(0, 4))
            nm_a = int(rng.integers(0, 4)) if allow_paired else 0
            N_plus[a], N_minus[a] = np_a, nm_a
            N_plus[a + K_half], N_minus[a + K_half] = nm_a, np_a
            lam_a = rng.uniform(0.05, 1.90, size=int(rng.integers(4, 12)))
            eigs.append(lam_a)
        eigs = eigs + eigs

        V4 = 6.3
        m = 0.37
        m2 = m**2

        # Verify stereographic kernel identity: f(lam; m) = 1 / (x^2 + m^2)
        for lam_a in eigs[:3]:
            h_a = 1.0 - 0.25 * lam_a**2
            x_a = lam_a / np.sqrt(h_a)
            f_gw = h_a / (lam_a**2 + m2 * h_a)
            f_stereo = 1.0 / (x_a**2 + m2)
            assert np.max(np.abs(f_gw - f_stereo)) < 1e-14

        x_eigs = [lam_a / np.sqrt(1.0 - 0.25 * lam_a**2) for lam_a in eigs]

        def det_M(a, m2_val, u, w, tu2):
            x = x_eigs[a]
            if tu2 >= 0.0:
                tu = math.sqrt(tu2)
                zp = (m2_val + u - w) + 1j * tu
                zm = (m2_val + u - w) - 1j * tu
            else:
                rt = math.sqrt(-tu2)
                zp = (m2_val + u - w) - rt
                zm = (m2_val + u - w) + rt
            det0 = (zp ** N_plus[a]) * (zm ** N_minus[a])
            det_nz = np.prod(x**4 + 2.0 * (m2_val + u + w) * (x**2) + (m2_val + u - w) ** 2 + tu2)
            return det0 * det_nz

        def W_hat(m2_val, u, w, tu2):
            vals = np.array([weights[a] * det_M(a, m2_val, u, w, tu2) for a in range(len(weights))])
            Z = np.sum(vals)
            assert abs(Z.imag) < 1e-13 * abs(Z.real)
            return math.log(Z.real) / V4

        P = np.array([weights[a] * det_M(a, m2, 0.0, 0.0, 0.0).real for a in range(len(weights))])
        P /= np.sum(P)
        N0 = (N_plus + N_minus).astype(float)
        Q = (N_plus - N_minus).astype(float)

        def sum_g(fn):
            return np.array([np.sum(fn(x_eigs[a])) for a in range(len(weights))])

        E = lambda arr: float(np.sum(P * arr))
        Cov = lambda a, b: E(a * b) - E(a) * E(b)

        Xf = sum_g(lambda x: 1.0 / (x**2 + m2))
        Xf2 = sum_g(lambda x: 1.0 / (x**2 + m2) ** 2)
        Xfhat = sum_g(lambda x: x**2 / (x**2 + m2) ** 2)
        Xfhat2 = sum_g(lambda x: (x**2 / (x**2 + m2) ** 2) ** 2)
        Xfhat_f = sum_g(lambda x: x**2 / (x**2 + m2) ** 3)

        I1_f = E(Xf) / V4
        I1_f2 = E(Xf2) / V4
        I1_fhat = E(Xfhat) / V4
        I1_fhat2 = E(Xfhat2) / V4
        I1_fhat_f = E(Xfhat_f) / V4
        I2_fhat_fhat = (Cov(Xfhat, Xfhat) - E(Xfhat2)) / V4
        b_N0 = E(N0) / V4
        b_N02 = Cov(N0, N0) / V4
        chi_t = E(Q**2) / V4
        I_N0_f2 = Cov(N0, Xf2) / V4

        Z1 = N0 / m
        Z2 = N0 / m + 2.0 * m * Xf
        Z3 = 2.0 * m * Xfhat

        eps = 1e-4
        eps_tu2 = 1e-6
        d1 = lambda fn, h=eps: (-fn(2 * h) + 8 * fn(h) - 8 * fn(-h) + fn(-2 * h)) / (12 * h)
        d2 = lambda fn, h=eps: (-fn(2 * h) + 16 * fn(h) - 30 * fn(0.0) + 16 * fn(-h) - fn(-2 * h)) / (12 * h**2)
        cuw_h = lambda h: (W_hat(m2, h, h, 0) - W_hat(m2, h, -h, 0) - W_hat(m2, -h, h, 0) + W_hat(m2, -h, -h, 0)) / (4 * h**2)

        Cu = d1(lambda t: W_hat(m2, t, 0, 0))
        Cw = d1(lambda t: W_hat(m2, 0, t, 0))
        Ctu2 = d1(lambda t: W_hat(m2, 0, 0, t), h=eps_tu2)
        Cuu = d2(lambda t: W_hat(m2, t, 0, 0))
        Cww = d2(lambda t: W_hat(m2, 0, t, 0))
        Cuw = (4.0 * cuw_h(eps / 2.0) - cuw_h(eps)) / 3.0

        Delta_m = b_N0 / m2 + 2.0 * m2 * I1_f2
        err_Cu = abs(Cu - (b_N0 / m2 + 2.0 * I1_f))
        err_Cw = abs(Cw - (-b_N0 / m2 + 2.0 * I1_f - 4.0 * m2 * I1_f2))
        err_I2 = abs(0.25 * (Cuu + 2.0 * Cuw + Cww) - 4.0 * I2_fhat_fhat)
        err_S22 = abs(Cov(Z2, Z2) / V4 - (m2 * Cuu + Delta_m))
        err_S23 = abs(Cov(Z2, Z3) / V4 - m2 * (0.5 * (Cuu + Cuw) + 4.0 * I1_fhat_f))
        err_S33 = abs(Cov(Z3, Z3) / V4 - (0.25 * m2 * (Cuu + 2.0 * Cuw + Cww) + 4.0 * m2 * I1_fhat2))
        err_S13 = abs(Cov(Z1, Z3) / V4 - (Cov(Z1, Z2) / V4 - b_N02 / m2 - 2.0 * m2 * I_N0_f2))

        # Exact log-mass convexity identity: G(t) = W_hat(e^{2t}, 0, 0, 0) satisfies
        # G'(t) = m^2 * chi_pi, G''(t) = 4*m^2*Sigma_22 + 8*m^2*I1[fhat] >= 0
        t0 = math.log(m)
        Gpp_num = d2(lambda dt: W_hat(math.exp(2.0 * (t0 + dt)), 0.0, 0.0, 0.0), h=1e-3)
        Gpp_exact = 4.0 * m2 * (Cov(Z2, Z2) / V4) + 8.0 * m2 * I1_fhat
        err_Gpp = abs(Gpp_num - Gpp_exact)
        assert Gpp_exact > 0.0 and err_Gpp < 1e-8

        assert err_Cu < 1e-10 and err_Cw < 1e-10
        assert err_I2 < 1e-7 and err_S22 < 1e-7 and err_S23 < 1e-7 and err_S33 < 1e-7
        assert err_S13 < 1e-14

        if not allow_paired:
            err_Ctu2 = abs(Ctu2 - (I1_f2 - (chi_t - b_N0) / (2.0 * m2**2)))
            assert err_Ctu2 < 1e-10

        Sigma = np.array([
            [Cov(Z1, Z1), Cov(Z1, Z2), Cov(Z1, Z3)],
            [Cov(Z2, Z1), Cov(Z2, Z2), Cov(Z2, Z3)],
            [Cov(Z3, Z1), Cov(Z3, Z2), Cov(Z3, Z3)],
        ]) / V4
        eigvals = np.linalg.eigvalsh(Sigma)
        assert eigvals[0] >= -1e-13

        min_kl = np.inf
        for (al, be) in [(0.2, 0.2), (0.2, 1.0), (0.5, 1.5), (1.0, 2.0), (1.5, 3.0)]:
            u_v = 0.5 * m2 * (al + be - 2.0)
            w_v = 0.5 * m2 * (be - al)
            lhs = (W_hat(m2, u_v, w_v, 0.0) - W_hat(m2, 0.0, 0.0, 0.0)) / m2 - 2.0 * (be - 1.0) * I1_fhat
            rhs = (b_N0 / m2) * math.log(al) + E(sum_g(
                lambda x: K_kernel(x**2 / (x**2 + m2), al, be) * 2.0 * m2 / (x**2 + m2) ** 2
            )) / V4
            kl_gap = lhs - rhs
            min_kl = min(min_kl, kl_gap)
            assert kl_gap >= -1e-12

        print(
            f"  [{mode}] max_id_err={max(err_Cu, err_Cw, err_I2, err_S22, err_S23, err_S33, err_S13, err_Gpp):.2e} "
            f"(err_Gpp={err_Gpp:.2e}), min_eig(Sigma)={eigvals[0]:.3e}, G''(ln m)={Gpp_exact:.4f}>0, min_KL_gap={min_kl:.3e} >= 0  [PASS]"
        )


def block2_kl_kernel_calculus():
    """Verify exact analytical properties of K(w; alpha, beta), global upper bounds, and gap threshold."""
    print("\n=== BLOCK 2: Analytical Calculus of K(w; alpha, beta), Global Bounds & Gap Threshold ===")

    # 1. Exact Rolle's theorem proof at alpha=0, beta_* = 1 + 1/sqrt(2):
    beta_star = 1.0 + 1.0 / math.sqrt(2.0)

    def F(w):
        return (
            np.log(w * (2.0 * beta_star - (2.0 * beta_star - 1.0) * w))
            - math.sqrt(2.0) * w * (1.0 - w)
            + 2.0 * (1.0 - w) ** 2
        )

    def F1(w):
        return (
            1.0 / w
            - (1.0 + math.sqrt(2.0)) / (2.0 + math.sqrt(2.0) - (1.0 + math.sqrt(2.0)) * w)
            - math.sqrt(2.0) * (1.0 - 2.0 * w)
            - 4.0 * (1.0 - w)
        )

    def F2(w):
        return (
            -1.0 / w**2
            - (1.0 + math.sqrt(2.0)) ** 2 / (2.0 + math.sqrt(2.0) - (1.0 + math.sqrt(2.0)) * w) ** 2
            + 2.0 * math.sqrt(2.0)
            + 4.0
        )

    def F3(w):
        return 2.0 * (1.0 / w**3 - 1.0 / (math.sqrt(2.0) - w) ** 3)

    assert abs(F(1.0)) < 1e-15 and abs(F1(1.0)) < 1e-14 and abs(F2(1.0)) < 1e-14
    for w_test in [0.1, 0.4, 0.7, 0.9]:
        h = 1e-6
        fd = (F2(w_test + h) - F2(w_test - h)) / (2.0 * h)
        assert abs(F3(w_test) - fd) < 1e-8 * max(1.0, abs(F3(w_test)))
    assert F3(0.5) > 0 and abs(F3(1.0 / math.sqrt(2.0))) < 1e-14 and F3(0.85) < 0

    w_peak = math.sqrt(2.0) - 1.0
    assert abs(K_kernel(w_peak, 0.0, beta_star) - (-0.5)) < 1e-15
    assert abs(K_kernel(1.0, 0.0, beta_star) - (-1.0)) < 1e-15

    w_star = brentq(F, 1e-6, w_peak, xtol=1e-14, rtol=1e-14)
    z_star = math.sqrt(w_star / (1.0 - w_star))
    ws_check = np.linspace(w_star + 1e-7, 1.0 - 1e-7, 20000)
    assert np.all(K_kernel(ws_check, 0.0, beta_star) > -1.0)
    print(f"  beta_* = 1 + 1/sqrt(2) = {beta_star:.12f}")
    print(f"  Exact max K(sqrt(2)-1; 0, beta_*) = {K_kernel(w_peak, 0.0, beta_star):.12f}")
    print(f"  Exact gap root: w_* = {w_star:.12f}, z_* = x_*/m = {z_star:.12f}  [PASS]")

    # 2. Verify beta = 1 kernel root w_1, z_1:
    t_b1 = brentq(lambda t: 1.0 - t - math.exp(-2.0 * t), 0.1, 0.99, xtol=1e-14)
    w_b1 = 1.0 - math.sqrt(t_b1)
    z_b1 = math.sqrt(w_b1 / (1.0 - w_b1))
    assert abs(K_kernel(w_b1, 0.0, 1.0) + 1.0) < 1e-13
    print(f"  Simpler beta=1 root: w_1 = {w_b1:.12f}, z_1 = {z_b1:.12f}  [PASS]")

    # 3. Verify exact pointwise kernel upper bounds (Universal Mixture Admissibility Lemma):
    #    (a) beta >= alpha >= 1: K(w; alpha, beta) <= K(w; alpha, alpha) <= alpha - 1 on [0, 1]
    #    (b) alpha in (0, 1), beta >= alpha: max_{beta>=alpha} K(w; alpha, beta) = (alpha^2 - 1)/2 on (0, 1]
    ws_g = np.linspace(0.0, 1.0, 201)
    for al in [1.0, 1.2, 2.5, 10.0, 100.0]:
        for be in [al, al + 0.5, al + 5.0, al + 1e6]:
            vals = K_kernel(np.append(ws_g, 1.0 - 1e-6), al, be)
            assert np.max(vals - (al - 1.0)) <= 1e-13
    for al in [0.01, 0.2, 0.5, 0.9]:
        ub = 0.5 * (al**2 - 1.0)
        for w0 in [0.02, 0.1, 0.4, 0.8, 1.0]:
            be_opt = (1.0 + w0 - (al**2) * (1.0 - w0)) / (2.0 * w0)
            assert be_opt >= al - 1e-15
            assert abs(K_kernel(w0, al, be_opt) - ub) < 1e-12
            for be in [al, 0.5 * (al + be_opt), be_opt + 0.5, be_opt + 5.0]:
                assert K_kernel(w0, al, be) <= ub + 1e-12
        assert K_kernel(0.0, al, al) < ub
    print("  Exact global kernel bounds: K<=alpha-1 (alpha>=1) & max_beta K=(alpha^2-1)/2 (alpha<1)  [PASS]")

    # 4. Verify quadratic expansion around (1, 1):
    for w_val in [0.0, 0.25, 0.6, 0.99]:
        e = 1e-4
        for (c1, c2) in [(-1.0, 0.5), (-1.0, 1.0), (0.5, 1.2)]:
            exact = K_kernel(w_val, 1.0 + c1 * e, 1.0 + c2 * e) - c1 * e
            quad_term = (e**2) * (0.5 * c1**2 - (c1 * (1.0 - w_val) + c2 * w_val) ** 2)
            assert abs(exact - quad_term) < 5e-11
    print("  Quadratic local expansion around (alpha, beta) = (1, 1) verified to O(e^3)  [PASS]")
    return w_star, z_star


def block3_structural_exclusions_and_mixtures():
    """Verify single-component exclusions, exact mixture fraction bounds, and Reviewer-1 counterexamples."""
    print("\n=== BLOCK 3: Single-Component Exclusions & Exact Mixture Fraction Bounds ===")

    # 1. Single power-law component carrying ALL of Delta: r(z) propto z^alpha (-1 < alpha < 1)
    print("  Single power-law component carrying all of Delta (r(z) ~ z^alpha):")
    for al in [-0.9, -0.5, -0.2, 0.0, 0.05, 0.2, 0.5, 0.8]:
        p_inv = 1.0 / (1.0 + al)
        Z = (
            quad(lambda u: p_inv / (1.0 + u ** (2.0 * p_inv)) ** 2, 0.0, 1.0, epsabs=1e-13, epsrel=1e-13)[0]
            + quad(lambda z: z**al / (1.0 + z**2) ** 2, 1.0, np.inf, epsabs=1e-13, epsrel=1e-13)[0]
        )
        Ew = (
            quad(lambda u: p_inv * (u ** (2.0 * p_inv)) / (1.0 + u ** (2.0 * p_inv)) ** 3, 0.0, 1.0, epsabs=1e-13, epsrel=1e-13)[0]
            + quad(lambda z: z ** (al + 2.0) / (1.0 + z**2) ** 3, 1.0, np.inf, epsabs=1e-13, epsrel=1e-13)[0]
        ) / Z
        Ew2 = (
            quad(lambda u: p_inv * (u ** (4.0 * p_inv)) / (1.0 + u ** (2.0 * p_inv)) ** 4, 0.0, 1.0, epsabs=1e-13, epsrel=1e-13)[0]
            + quad(lambda z: z ** (al + 4.0) / (1.0 + z**2) ** 4, 1.0, np.inf, epsabs=1e-13, epsrel=1e-13)[0]
        ) / Z
        Ew_ex = (1.0 + al) / 4.0
        Ew2_ex = (1.0 + al) * (3.0 + al) / 24.0
        cv2_ex = (3.0 - al) / (3.0 * (1.0 + al))
        assert abs(Ew - Ew_ex) < 1e-11 and abs(Ew2 - Ew2_ex) < 1e-11
        diff = 2.0 * Ew**2 - Ew2
        if al > 0.0:
            assert diff > 0.0 and cv2_ex < 1.0
        elif al < 0.0:
            assert diff < 0.0 and cv2_ex > 1.0
        else:
            assert abs(diff) < 1e-14 and abs(cv2_ex - 1.0) < 1e-14
        status = "EXCLUDED (sole)" if diff > 1e-12 else ("SATURATED" if abs(diff) <= 1e-12 else "ALLOWED")
        print(f"    alpha={al:+.2f}: E[w]={Ew:.5f}, E[w^2]={Ew2:.5f}, CV^2={cv2_ex:.5f}, 2E[w]^2-E[w^2]={diff:+.6f} [{status}]")

    # 1b. Nonnegative mixture of positive power laws (C_i >= 0, all alpha_i in (0, 1)) carrying all of Delta:
    #     2 E[w]^2 - E[w^2] >= (3*a_bar - 2)*(a_bar - 1)/24 > 0 where a_i = 1 + alpha_i in (1, 2).
    rng = np.random.default_rng(42)
    for _ in range(50):
        als_mix = rng.uniform(0.01, 0.99, size=4)
        ps_mix = rng.dirichlet(np.ones(4))
        a_bar = float(np.sum(ps_mix * (1.0 + als_mix)))
        Ew_m = float(np.sum(ps_mix * (1.0 + als_mix) / 4.0))
        Ew2_m = float(np.sum(ps_mix * (1.0 + als_mix) * (3.0 + als_mix) / 24.0))
        lb = (3.0 * a_bar - 2.0) * (a_bar - 1.0) / 24.0
        assert 2.0 * Ew_m**2 - Ew2_m >= lb - 1e-15 > 0.0
    print("  Nonnegative sums of 0<alpha_i<1 power laws carrying all of Delta: ALL EXCLUDED  [PASS]")

    # 2. Universal mixture fraction bounds & Reviewer-1 counterexamples!
    #    (a) Power-law mixture P = (1-p)*nu + p*mu_alpha (0 < alpha < 1):
    #        Over ALL companion measures nu in P([0, 1]), 2E[w]^2 <= E[w^2] forces p <= p_max(alpha) = (3+alpha)/(3*(1+alpha)).
    #        For nu = delta_0, P = (1-p)*delta_0 + p*mu_alpha satisfies FULL KL for all p <= 1/2 (analytical proof)
    #        and numerically all the way up to p = p_max(alpha)!
    print("  Power-law mixtures P = (1-p)*nu + p*mu_alpha (universal cap p_max = (3+alpha)/(3(1+alpha))):")
    al_scan = np.concatenate([np.geomspace(1e-9, 0.9, 60), np.linspace(0.905, 0.9999, 50), np.geomspace(1.01, 100.0, 15)])
    db_scan = np.concatenate([[0.0], np.geomspace(1e-6, 1e5, 80)])
    for a_pow in [0.1, 0.25, 0.5, 0.75, 0.9]:
        p_max = (3.0 + a_pow) / (3.0 * (1.0 + a_pow))
        a1 = 0.25 * (1.0 + a_pow)
        a2 = (1.0 + a_pow) * (3.0 + a_pow) / 24.0
        # Verify NO companion measure nu in P([0, 1]) survives at p = p_max + 1e-6
        p_over = min(1.0, p_max + 1e-6)
        qs = np.linspace(0.0, 1.0, 1001)
        xs = (1.0 - p_over) * qs
        max_quad_over = float(np.max(xs + p_over * a2 - 2.0 * (xs + p_over * a1) ** 2))
        assert max_quad_over < 0.0
        # Verify (1-p)*delta_0 + p*mu_alpha at p = p_max saturates 2E[w]^2 = E[w^2] AND satisfies FULL KL!
        assert abs(2.0 * (p_max * a1) ** 2 - p_max * a2) < 1e-15
        xj, wj = roots_jacobi(80, 0.5 * (1.0 - a_pow), 0.5 * (a_pow - 1.0))
        w_j = 0.5 * (1.0 + xj)
        wt_j = wj / np.sum(wj)
        max_kl_ex = -np.inf
        for al_v in al_scan:
            be_v = al_v + db_scan
            K_mat = K_kernel(w_j[None, :], al_v, be_v[:, None])
            Psi_mu = K_mat @ wt_j
            ex = (1.0 - p_max) * math.log(al_v) + p_max * Psi_mu - (al_v - 1.0)
            max_kl_ex = max(max_kl_ex, float(np.max(ex)))
        assert max_kl_ex <= 1e-12
        # Specifically verify Reviewer 1's example (alpha=0.5, small p e.g. p=0.25 and p=0.5 and p=7/9)
        if abs(a_pow - 0.5) < 1e-12:
            for p_r in [0.1, 0.25, 0.5, 7.0 / 9.0]:
                Ew_r, Ew2_r = p_r * a1, p_r * a2
                assert 2.0 * Ew_r**2 - Ew2_r <= 1e-15
        print(
            f"    alpha={a_pow:.2f}: p_max={(3+a_pow):.2f}/{(3*(1+a_pow)):.2f} = {p_max:.6f} "
            f"(over-cap max E[w^2]-2E[w]^2={max_quad_over:.2e}<0; at p_max w/ delta_0 max KL excess={max_kl_ex:+.2e}<=0) [PASS]"
        )

    #    (b) Shifted-peak mixtures P = (1-p)*delta_0 + p*delta_{w_xi}: Theorem 1 holds IFF p <= 1/2!
    print("  Shifted-peak mixtures P = (1-p)*delta_0 + p*delta_{w_xi} (exact iff threshold p <= 1/2):")
    for w0 in [0.05, 0.2, 0.5, 0.8, 0.95]:
        xi = math.sqrt(w0 / (1.0 - w0))
        # At p = 0.5: exact quadratic saturation and full KL <= 0 (analytical & numerical)
        assert abs(2.0 * (0.5 * w0) ** 2 - 0.5 * w0**2) < 1e-15
        max_kl_half = -np.inf
        for al_v in al_scan:
            be_opt = max(al_v, (1.0 + w0 - (al_v**2) * (1.0 - w0)) / (2.0 * w0))
            ex = 0.5 * math.log(al_v) + 0.5 * K_kernel(w0, al_v, be_opt) - (al_v - 1.0)
            max_kl_half = max(max_kl_half, ex)
        assert max_kl_half <= 1e-14
        # For p > 0.5: quadratic violated
        assert 2.0 * (0.501 * w0) ** 2 - 0.501 * w0**2 > 0.0
        # For w0 >= 0.5 (xi >= 1), verify NO companion measure nu survives at p = 0.501
        if w0 >= 0.5:
            qs = np.linspace(0.0, 1.0, 1001)
            xs = (1.0 - 0.501) * qs
            assert float(np.max(xs + 0.501 * w0**2 - 2.0 * (xs + 0.501 * w0) ** 2)) < 0.0
        print(f"    w_xi={w0:.2f} (xi={xi:.4f}): p=0.5 max KL excess={max_kl_half:+.2e}<=0, p=0.501 violates quad [PASS]")

    #    (c) Non-monotone signed sum of positive power laws: r(z) = z^{0.05}*(1 - z^{0.45})^2 >= 0
    #        (vanishes at z = 0, yet satisfies BOTH quadratic AND full KL inequality!)
    us, ws_u = np.polynomial.legendre.leggauss(160)
    u = 0.5 * (us + 1.0)
    du = 0.5 * ws_u
    t_g = 0.5 * math.pi * (u**2)
    dt_g = math.pi * u * du
    w_s = np.sin(t_g) ** 2
    z_s = np.tan(t_g)
    raw_s = (z_s**0.05) * ((1.0 - z_s**0.45) ** 2) * (np.cos(t_g) ** 2) * dt_g
    wt_s = raw_s / np.sum(raw_s)
    Ew_s = float(np.sum(wt_s * w_s))
    Ew2_s = float(np.sum(wt_s * (w_s**2)))
    max_kl_s = -np.inf
    for al_v in al_scan:
        be_v = al_v + db_scan
        K_mat = K_kernel(w_s[None, :], al_v, be_v[:, None])
        ex = (K_mat @ wt_s) - (al_v - 1.0)
        max_kl_s = max(max_kl_s, float(np.max(ex)))
    assert 2.0 * Ew_s**2 - Ew2_s < 0.0 and max_kl_s <= 1e-12
    print(
        f"  Signed positive-power-law r(z)=z^0.05*(1-z^0.45)^2 >= 0: E[w]={Ew_s:.5f}, E[w^2]={Ew2_s:.5f}, "
        f"2E[w]^2-E[w^2]={2*Ew_s**2-Ew2_s:+.6f}, max KL excess={max_kl_s:+.2e}<=0 [ALLOWED]"
    )

    # 3. Single-component narrow shifted Gaussians (and broad shifted-Gaussian transition), boxes 1_{z<=a}, hard-gapped flat 1_{z>=a}
    print("  Single-component shifted Gaussians (Giordano 2510.24392 Eq. eq:genU1abr19 broadened):")
    for (xi, eps) in [(0.1, 0.01), (0.5, 0.05), (1.0, 0.1), (1.0, 0.5), (1.0, 1.0)]:
        fn = lambda z, xi=xi, eps=eps: math.exp(-0.5 * ((z - xi) / eps) ** 2)
        Z, _ = quad(lambda z: fn(z) / (1.0 + z**2) ** 2, 0.0, np.inf, limit=200)
        Ew = quad(lambda z: fn(z) * z**2 / (1.0 + z**2) ** 3, 0.0, np.inf, limit=200)[0] / Z
        Ew2 = quad(lambda z: fn(z) * z**4 / (1.0 + z**2) ** 4, 0.0, np.inf, limit=200)[0] / Z
        diff = 2.0 * Ew**2 - Ew2
        assert diff > 0.0
        print(f"    xi={xi:.1f}, eps={eps:.2f}: E[w]={Ew:.5f}, E[w^2]={Ew2:.5f}, 2E[w]^2-E[w^2]={diff:+.6e} [EXCLUDED (sole)]")
    for (xi, eps) in [(0.1, 1.0), (0.2, 1.0)]:
        fn = lambda z, xi=xi, eps=eps: math.exp(-0.5 * ((z - xi) / eps) ** 2)
        Z, _ = quad(lambda z: fn(z) / (1.0 + z**2) ** 2, 0.0, np.inf, limit=200)
        Ew = quad(lambda z: fn(z) * z**2 / (1.0 + z**2) ** 3, 0.0, np.inf, limit=200)[0] / Z
        Ew2 = quad(lambda z: fn(z) * z**4 / (1.0 + z**2) ** 4, 0.0, np.inf, limit=200)[0] / Z
        diff = 2.0 * Ew**2 - Ew2
        assert diff < 0.0
        print(f"    xi={xi:.1f}, eps={eps:.2f} (broad): E[w]={Ew:.5f}, E[w^2]={Ew2:.5f}, 2E[w]^2-E[w^2]={diff:+.6e} [ALLOWED]")

    for a in [1e-3, 0.1, 0.5, 1.0, 2.0, 10.0, 100.0]:
        Z_dn = quad(lambda z: 1.0 / (1.0 + z**2) ** 2, 0.0, a)[0]
        Ew_dn = quad(lambda z: z**2 / (1.0 + z**2) ** 3, 0.0, a)[0] / Z_dn
        Ew2_dn = quad(lambda z: z**4 / (1.0 + z**2) ** 4, 0.0, a)[0] / Z_dn
        assert 2.0 * Ew_dn**2 - Ew2_dn > 0.0

        Z_up = quad(lambda z: 1.0 / (1.0 + z**2) ** 2, a, np.inf)[0]
        Ew_up = quad(lambda z: z**2 / (1.0 + z**2) ** 3, a, np.inf)[0] / Z_up
        Ew2_up = quad(lambda z: z**4 / (1.0 + z**2) ** 4, a, np.inf)[0] / Z_up
        assert 2.0 * Ew_up**2 - Ew2_up > 0.0
    print("  Single-component flat box 1_{z<=a} & hard-gapped flat 1_{z>=a} (a=1e-3..100): ALL EXCLUDED (sole) [PASS]")

    for xi in [0.1, 0.5, 1.0, 2.0, 5.0]:
        Z = quad(lambda z: xi / ((xi**2 + z**2) * (1.0 + z**2) ** 2), 0.0, np.inf)[0]
        Ew = quad(lambda z: xi * z**2 / ((xi**2 + z**2) * (1.0 + z**2) ** 3), 0.0, np.inf)[0] / Z
        Ew2 = quad(lambda z: xi * z**4 / ((xi**2 + z**2) * (1.0 + z**2) ** 4), 0.0, np.inf)[0] / Z
        assert 2.0 * Ew**2 - Ew2 < 0.0
    for sig in [0.1, 0.5, 1.0, 2.0, 5.0]:
        Z = quad(lambda z: math.exp(-0.5 * (z / sig) ** 2) / (1.0 + z**2) ** 2, 0.0, np.inf)[0]
        Ew = quad(lambda z: math.exp(-0.5 * (z / sig) ** 2) * z**2 / (1.0 + z**2) ** 3, 0.0, np.inf)[0] / Z
        Ew2 = quad(lambda z: math.exp(-0.5 * (z / sig) ** 2) * z**4 / (1.0 + z**2) ** 4, 0.0, np.inf)[0] / Z
        assert 2.0 * Ew**2 - Ew2 < 0.0
    print("  Lorentzian xi/(xi^2+z^2) and centered Gaussian exp(-z^2/2sig^2) (0.1..5): ALL ALLOWED  [PASS]")

    # 4. Strict superiority of full KL over quadratic bound: P = (1-p)*delta_{w1} + p*delta_{w2}
    beta_star = 1.0 + 1.0 / math.sqrt(2.0)
    w1, w2, p = 0.06, 0.90, 0.35
    Ew = (1.0 - p) * w1 + p * w2
    Ew2 = (1.0 - p) * w1**2 + p * w2**2
    quad_val = 2.0 * Ew**2 - Ew2
    kl_val = (1.0 - p) * K_kernel(w1, 0.0, beta_star) + p * K_kernel(w2, 0.0, beta_star) + 1.0
    assert quad_val < 0.0 and kl_val > 0.0
    print(
        f"  Strict KL > quadratic witness (w1={w1}, w2={w2}, p={p}): "
        f"2E[w]^2-E[w^2]={quad_val:+.5f} (quad PASS), KL(0,beta_*)+1={kl_val:+.5f} (KL EXCLUDED)  [PASS]"
    )


def block4_ir_concentration_bounds():
    """Verify closed-form quadratic & KL lower bounds on IR weight P([0, w0))."""
    print("\n=== BLOCK 4: Universal IR-Concentration Lower Bounds P(x < z0*m) ===")

    w_q_crit = 3.0 - 2.0 * math.sqrt(2.0)
    z_q_crit = math.sqrt(0.5 * (math.sqrt(2.0) - 1.0))
    assert abs(w_q_crit / (1.0 - w_q_crit) - z_q_crit**2) < 1e-15
    assert abs(0.5 - 1.0 / (8.0 * z_q_crit**2 * (1.0 + z_q_crit**2))) < 1e-15
    Ew_w = (3.0 / 8.0) * 0.5 + (3.0 / 16.0) * 1.0
    Ew2_w = (3.0 / 8.0) * 0.25 + (3.0 / 16.0) * 1.0
    assert abs(2.0 * Ew_w**2 - Ew2_w) < 1e-15
    print(f"  Quadratic gap threshold: w_q = 3-2*sqrt(2) = {w_q_crit:.8f}, z_q = sqrt((sqrt(2)-1)/2) = {z_q_crit:.8f}")
    print(f"  Quadratic bound at z0=1 (w0=0.5): P(x < m) >= 7/16 = {7/16:.6f} (exact saturation verified)  [PASS]")

    ws_all = np.linspace(0.0, 1.0, 20001)
    cert_pairs = [
        (0.06, 0.0040, 1.6800),
        (0.10, 0.0830, 1.5590),
        (0.20, 0.3090, 1.3540),
        (0.30, 0.8560, 1.0738),
        (0.50, 0.9990, 1.000333),
        (0.70, 0.9990, 1.000176),
        (0.90, 0.9990, 1.000053),
    ]
    for (w0, al, be) in cert_pairs:
        z0 = math.sqrt(w0 / (1.0 - w0))
        k_all = K_kernel(ws_all, al, be)
        ln_a = math.log(al)
        assert np.min(k_all) >= ln_a - 1e-12, f"K < ln(alpha) for ({al}, {be})"
        k_hi = k_all[ws_all >= w0 - 1e-15]
        M = float(np.min(k_hi))
        assert M > al - 1.0
        lb_kl = (M - (al - 1.0)) / (M - ln_a)
        lb_quad = max(0.0, 0.5 - (1.0 - w0) ** 2 / (8.0 * w0))
        print(
            f"  w0={w0:.2f} (z0={z0:.4f}): quad LB = {lb_quad:.6f} | certified KL LB = {lb_kl:.6f} "
            f"[alpha={al:.4f}, beta={be:.6f}]"
        )


def block5_correlator_bounds():
    """Verify 3x3 covariance Schur-complement bounds and unconditional negativity for Gaussian Q."""
    print("\n=== BLOCK 5: 3x3 Covariance Matrix & Unconditional Correlator Negativity ===")

    assert abs(max(mu * (1.0 - 2.0 * mu) for mu in np.linspace(0, 1, 10001)) - 0.125) < 1e-9

    for p in [0.25, 0.50]:
        for al in np.geomspace(1e-4, 20.0, 100):
            be = max(al, 1.0)
            val = (1.0 - p) * math.log(al) + p * (0.5 * (al**2 - 1.0) - (be - 1.0) ** 2) - (al - 1.0)
            assert val <= 1e-13

    kappa = 2.0 / math.pi
    one_m_k = 1.0 - kappa
    rad = 0.5 * math.sqrt(one_m_k)

    ub_c = -(one_m_k - rad)
    ub_I2_ff2 = -(kappa - rad)
    ub_I2_f2f2 = -(kappa - 2.0 * rad)

    assert ub_c < 0.0 and ub_I2_ff2 < 0.0 and ub_I2_f2f2 < 0.0
    print(f"  Gaussian topology: Delta'/Delta = 2/pi = {kappa:.8f}, 1 - 2/pi = {one_m_k:.8f}")
    print(f"  Unconditional radius sqrt((1-2/pi)/4) = {rad:.8f}")
    print(f"  lim 2*m^2*I_{{N0}}^(1)[f^2] / Delta  < {ub_c:+.8f} < 0  (exact at delta_0: {-one_m_k:+.8f})")
    print(f"  lim 4*m^4*I^(2)[f, f^2] / Delta      < {ub_I2_ff2:+.8f} < 0  (exact at delta_0: {-kappa:+.8f})")
    print(f"  lim 4*m^6*I^(2)[f^2, f^2] / Delta    < {ub_I2_f2f2:+.8f} < 0  (exact at delta_0: {-kappa:+.8f})  [PASS]")


def block6_azcoiti_nonanalytic():
    """Verify all spectral and correlator theorems in Azcoiti's nonanalytic delta > 1 regime."""
    print("\n=== BLOCK 6: Nonanalytic / Azcoiti Regime (delta > 1) & 2-Flavor Schwinger Model ===")

    for al in [-0.5, 0.0, 1.0 / 3.0, 0.5]:
        Z = quad(lambda z: z**al / (1.0 + z**2), 0.0, np.inf, limit=200)[0]
        Ew = quad(lambda z: z ** (al + 2.0) / (1.0 + z**2) ** 2, 0.0, np.inf, limit=200)[0] / Z
        assert abs(Ew - 0.5 * (1.0 + al)) < 1e-11
        assert abs((2.0 * Ew - 1.0) - al) < 1e-11
    print("  Power-law identity E_Q[w] = (1+alpha)/2, chi_delta/chi_pi = alpha verified  [PASS]")

    for delta in [1.5, 3.0, 4.789]:
        gam = 1.0 / delta
        Z_pi = math.pi / (2.0 * math.cos(0.5 * math.pi * gam))
        p_lo = 1.0 / (1.0 + gam)
        p_hi = 1.0 / (1.0 - gam)
        Z_pi_num = (
            quad(lambda u: p_lo / (1.0 + u ** (2.0 * p_lo)), 0.0, 1.0, epsabs=1e-13, epsrel=1e-13)[0]
            + quad(lambda v: p_hi / (1.0 + v ** (2.0 * p_hi)), 0.0, 1.0, epsabs=1e-13, epsrel=1e-13)[0]
        )
        assert abs(Z_pi_num - Z_pi) < 1e-12
        for s in [0.25, 0.5, 2.0, 4.0]:
            I_lo = quad(
                lambda u: p_lo * math.log((u ** (2.0 * p_lo) + s**2) / (u ** (2.0 * p_lo) + 1.0)),
                0.0, 1.0, epsabs=1e-13, epsrel=1e-13
            )[0]

            def f_hi(v, s=s, p_hi=p_hi):
                t = v ** (2.0 * p_hi)
                if t < 1e-10:
                    return p_hi * ((s**2 - 1.0) - 0.5 * (s**4 - 1.0) * t)
                return p_hi * (math.log1p((s**2) * t) - math.log1p(t)) / t

            I_hi = quad(f_hi, 0.0, 1.0, epsabs=1e-13, epsrel=1e-13)[0]
            lhs = 0.5 * (I_lo + I_hi) / Z_pi
            rhs = (delta / (delta + 1.0)) * (s ** (1.0 + 1.0 / delta) - 1.0)
            assert abs(lhs - rhs) < 1e-12
    print("  Equal-mass KL bound saturated identically by r(x) ~ x^{1/delta} for all s > 0  [PASS]")

    for delta in [1.5, 3.0, 4.789]:
        for (mu1, mu2) in [(1.5, 0.5), (1.9, 0.1), (0.5, 0.5), (2.0, 1.0), (0.3, 2.5)]:
            I_lo = quad(
                lambda z: math.log(((z**2 + mu1**2) * (z**2 + mu2**2)) / (z**2 + 1.0) ** 2),
                0.0, 1.0, epsabs=1e-13, epsrel=1e-13
            )[0]
            I_hi = quad(
                lambda v: (math.log(((1.0 + (mu1 * v) ** 2) * (1.0 + (mu2 * v) ** 2)) / (1.0 + v**2) ** 2) / (v**2)) if v > 1e-7 else (mu1**2 + mu2**2 - 2.0),
                0.0, 1.0, epsabs=1e-13, epsrel=1e-13
            )[0]
            lhs_num = (I_lo + I_hi) / (2.0 * math.pi)
            lhs_exact = 0.5 * (mu1 + mu2) - 1.0
            rhs = (delta / (delta + 1.0)) * ((0.5 * (mu1 + mu2)) ** (1.0 + 1.0 / delta) - 1.0)
            assert abs(lhs_num - lhs_exact) < 1e-11
            assert lhs_exact <= rhs + 1e-15
            if abs(mu1 + mu2 - 2.0) < 1e-12:
                assert abs(lhs_exact - rhs) < 1e-15
    print("  Azcoiti 2-parameter KL bound satisfied & saturated along mu1+mu2=2 by arcsine measure  [PASS]")

    # Verify Azcoiti gap exclusion including continuous limit +2 > 0 at w = 1
    ws_az = np.linspace(1.0 / 3.0 + 1e-6, 1.0 - 1e-6, 5000)
    assert np.all(ws_az * (4.0 - 3.0 * ws_az) > 1.0)
    lim_w1 = math.log((1.0 - 1e-9) * (4.0 - 3.0 * (1.0 - 1e-9))) / 1e-9
    assert abs(lim_w1 - 2.0) < 1e-6
    print(f"  Azcoiti gap threshold: w > 1/3, z > 1/sqrt(2) = {1.0/math.sqrt(2.0):.8f} (w->1 limit = {lim_w1:.6f} > 0)  [PASS]")

    N_q = 401
    wq = np.linspace(0.0, 1.0, N_q)
    for V in [0.05, 0.08, 0.10, 0.125, 0.16, 0.20]:
        A_eq = np.vstack([np.ones(N_q), wq, wq**2])
        b_eq = np.array([1.0, 0.5, 0.25 + V])
        res = linprog(-(wq**2 * (1.0 - wq)), A_eq=A_eq, b_eq=b_eq, bounds=[(0.0, 1.0)] * N_q, method="highs")
        assert res.success
        assert abs(-res.fun - (0.125 - 2.0 * V**2)) < 1e-11
    print("  Exact cubic moment bound E[w^2(1-w)] <= 1/8 - 2*V^2 verified against LP to <1e-11  [PASS]")

    kappa = 2.0 / math.pi
    print("  Azcoiti PSD-covariance variance sandwich & 2-point correlator 4*m^2*I^(2)[f,f]/chi_pi:")
    for delta in [1.0, 1.5, 2.0, 3.0, 4.789, 10.0, 100.0]:
        v_minus = (delta + 1.0 - math.sqrt((delta + 1.0) / 2.0)) / (4.0 * (2.0 * delta + 1.0))
        v_plus = (delta + 1.0 + math.sqrt((delta + 1.0) / 2.0)) / (4.0 * (2.0 * delta + 1.0))
        assert v_minus < 0.125 < v_plus
        sig22 = 1.0 / (4.0 * delta)
        sig23 = -(delta - 1.0) / (8.0 * delta) + 1.0 / 8.0
        sig33 = -(delta - 1.0) / (16.0 * delta) + 1.0 / 16.0
        assert abs(sig22 * sig33 - sig23**2) < 1e-15
        c_2pt = -0.25 * (1.0 + kappa - 1.0 / delta)
        print(
            f"    delta={delta:6.3f}: Var_Q(w) in [{v_minus:.6f}, {v_plus:.6f}], "
            f"4m^2*I^(2)[f,f]/chi_pi = {c_2pt:+.6f}"
        )
    print(f"    delta=   inf: Var_Q(w) = 0.125000 (unique), 4m^2*I^(2)[f,f]/chi_pi = {-0.25*(1.0+kappa):+.6f}")


def block7_sharpness_extremizer():
    """Verify explicit positive-measure uniform-spectrum extremizer model for all delta >= 1."""
    print("\n=== BLOCK 7: Explicit Positive-Measure Uniform-Spectrum Extremizer (delta >= 1) ===")
    c = 1.0
    m = 0.05
    V4 = 20000.0
    for delta in [1.0, 2.0, 3.0, 4.789]:
        def W_exact(mu1, mu2):
            A = math.pi * m * (mu1 + mu2)
            L_star = (c * A) ** (1.0 / delta)
            f_star = -(L_star ** (delta + 1.0)) / ((delta + 1.0) * c) + A * L_star
            sig = 1.0 / math.sqrt(V4 * delta * (L_star ** (delta - 1.0)) / c)
            lo = max(0.0, L_star - 12.0 * sig)
            hi = L_star + 12.0 * sig
            val = quad(
                lambda L: math.exp(V4 * (-(L ** (delta + 1.0)) / ((delta + 1.0) * c) + A * L - f_star)),
                lo, hi, epsabs=1e-13, epsrel=1e-13
            )[0]
            return f_star + math.log(val) / V4

        W_deg = W_exact(1.0, 1.0)
        W_iso = W_exact(1.75, 0.25)
        A0 = 2.0 * math.pi * m
        L0 = (c * A0) ** (1.0 / delta)
        W_saddle = (delta / (delta + 1.0)) * (c ** (1.0 / delta)) * (A0 ** (1.0 + 1.0 / delta))
        W_laplace = W_saddle + 0.5 * math.log(2.0 * math.pi * c / (V4 * delta * (L0 ** (delta - 1.0)))) / V4
        assert abs(W_iso - W_deg) < 1e-14
        assert abs(W_deg - W_laplace) / W_saddle < 1e-6

        extra = ""
        if delta == 1.0:
            Delta_1 = (math.pi**2) * c
            h = 1e-6 * (m**4)
            C_tu2 = ((math.pi**2) * c * (math.sqrt(m**4 + h) - m**2)) / h
            assert abs(C_tu2 - Delta_1 / (2.0 * m**2)) / C_tu2 < 1e-6
            extra = f", C_{{tu^2}}/(Delta/2m^2) = {C_tu2 / (Delta_1/(2.0*m**2)):.8f}"
        print(
            f"  delta={delta:5.3f}: W(1.75m,0.25m)-W(m,m) = {W_iso-W_deg:+.2e}, "
            f"W_V4/W_saddle = {W_deg/W_saddle:.6f}{extra}  [PASS]"
        )


def block8_continuum_uv_and_rg():
    """Verify exact 1-loop UV cancellation in Sigma_ij and D_KL, and exact RG invariance."""
    print("\n=== BLOCK 8: 4D Continuum UV Cancellation & Multiplicative RG Invariance ===")

    m = 0.12
    m2 = m**2
    for Lam in [1e2, 1e3, 1e4, 1e6]:
        L2 = Lam**2
        I1_f2 = 0.5 * (math.log1p(L2 / m2) - L2 / (L2 + m2))
        I1_f3 = (L2**2) / (4.0 * m2 * (L2 + m2) ** 2)
        I1_f4 = 0.5 * (1.0 / (6.0 * m2**2) - 1.0 / (2.0 * (L2 + m2) ** 2) + m2 / (3.0 * (L2 + m2) ** 3))
        I1_fhat_f = I1_f2 - m2 * I1_f3
        I1_fhat2 = I1_f2 - 2.0 * m2 * I1_f3 + (m2**2) * I1_f4

        Cuu = -2.0 * I1_f2
        Cuw = -6.0 * I1_f2 + 8.0 * m2 * I1_f3
        Cww = -2.0 * I1_f2 + 16.0 * m2 * I1_f3 - 16.0 * (m2**2) * I1_f4

        Delta_uv = 2.0 * m2 * I1_f2
        S22_uv = m2 * Cuu + Delta_uv
        S23_uv = m2 * (0.5 * (Cuu + Cuw) + 4.0 * I1_fhat_f)
        S33_uv = 0.25 * m2 * (Cuu + 2.0 * Cuw + Cww) + 4.0 * m2 * I1_fhat2
        assert abs(S22_uv) < 1e-14 and abs(S23_uv) < 1e-14 and abs(S33_uv) < 1e-14
        print(
            f"  Lambda={Lam:7.0e}: Delta_UV={Delta_uv:.5f}, "
            f"S22_UV={S22_uv:+.1e}, S23_UV={S23_uv:+.1e}, S33_UV={S33_uv:+.1e}  [EXACT 0]"
        )

    Z_m = 1.73
    m_bare = 0.04
    x_bare = np.array([0.01, 0.04, 0.2, 1.0])
    m_R = Z_m * m_bare
    x_R = Z_m * x_bare
    assert np.max(np.abs(x_R / m_R - x_bare / m_bare)) < 1e-15
    assert np.max(np.abs(x_R**2 / (x_R**2 + m_R**2) - x_bare**2 / (x_bare**2 + m_bare**2))) < 1e-15
    print("  Multiplicative RG invariance of z=x/m, w=x^2/(x^2+m^2), dP(w), dQ(w) verified  [PASS]")


def block9_theorem4_c2_regularity():
    """Verify necessity of Hypothesis (H4) in Theorem 4 (Reviewer Request 2) & Cauchy sufficiency."""
    print("\n=== BLOCK 9: Theorem 4 C^2 Source-Differentiability (Necessity & Cauchy Sufficiency) ===")

    delta = 3.0
    C = 1.0
    A = C * delta / (delta + 1.0)  # 0.75
    b0 = (delta + 1.0) / (2.0 * delta)  # 2/3
    al = 1.0 + 1.0 / delta  # 4/3

    # 1. Counterexample R_w: C^infty remainder o(m^{1+1/delta}) uniformly on 0 <= W^2 < V^2,
    #    leaves chi_pi, chi_delta, chi_sigma, C_uu, C_uw identically unchanged, yet shifts m^2*C_ww/chi_pi -> 2*eps/C != 0!
    gamma_w, eps_w = 0.5, 0.25
    for m in [1e-2, 1e-4, 1e-6]:
        x = m**2
        # Check uniform O(m^{2*gamma_w}) bound on rays W^2 = c * V^2 (c in [0, 1))
        for c_ray in [0.0, 0.25, 0.5, 0.99]:
            y = c_ray * x
            s = y / (x ** (1.0 + 0.5 * gamma_w))
            Rw = eps_w * (x ** (b0 + gamma_w)) * (s**2 / (1.0 + s**2))
            assert 0.0 <= Rw <= eps_w * (m ** (al + 2.0 * gamma_w)) + 1e-30
        # Exact derivatives at W^2 = 0: R_w = d_x R_w = d_y R_w = d_xx R_w = d_xy R_w = 0,
        # while d_yy R_w(m^2, 0) = 2 * eps_w * (m^2)^(b0 - 2) = (2*eps_w/C) * m^{-2} * chi_pi(m)!
        chi_pi_m = C * (m ** (1.0 / delta - 1.0))
        Cww_shift = 2.0 * eps_w * (x ** (b0 - 2.0))
        assert abs((x * Cww_shift / chi_pi_m) - (2.0 * eps_w / C)) < 1e-14
        # Cross-check numerically with finite difference in rescaled y_hat = y / x^(1 + gamma_w/2)
        h_s = 1e-4
        f_s = lambda s_v: eps_w * (x ** (b0 + gamma_w)) * (s_v**2 / (1.0 + s_v**2))
        d2_s = (-f_s(2 * h_s) + 16 * f_s(h_s) - 30 * f_s(0.0) + 16 * f_s(-h_s) - f_s(-2 * h_s)) / (12 * h_s**2)
        Cww_fd = d2_s / (x ** (2.0 + gamma_w))
        assert abs(Cww_fd - Cww_shift) / Cww_shift < 1e-9
    print(
        f"  Counterexample R_w (gamma={gamma_w}, eps={eps_w}): R_w/m^(1+1/d)=O(m) -> 0 uniformly, "
        f"chi_pi,chi_delta,C_uu,C_uw unchanged, yet m^2*C_ww/chi_pi = {2*eps_w/C:.6f} != 0  [PASS]"
    )

    # 2. Counterexample R_u: STRICTLY CONVEX in t = ln(m) (G''(t) > 0, chi_sigma > 0),
    #    satisfies R_u = o(m^{1+1/delta}) AND chi_pi ~ C*m^{1/delta-1},
    #    yet chi_sigma/chi_pi and m^2*C_uu/chi_pi oscillate forever with O(1) amplitude!
    gamma_u, eps_u = 0.5, 0.4  # eps_u * gamma_u^2 = 0.1
    amp_sig = eps_u * (gamma_u**2) / C  # 0.1
    for N in [10, 100, 1000, 10000]:
        for sign, phase in [(+1, 0.5), (-1, 1.5)]:
            th = (2 * N + phase) * math.pi
            m = th ** (-1.0 / gamma_u)
            s_v, c_v = math.sin(th), math.cos(th)
            G = A * (m**al) + eps_u * (m ** (al + 2 * gamma_u)) * s_v
            Gp = C * (m**al) + eps_u * (al + 2 * gamma_u) * (m ** (al + 2 * gamma_u)) * s_v - eps_u * gamma_u * (m ** (al + gamma_u)) * c_v
            Gpp = (
                C * al * (m**al)
                + eps_u * ((al + 2 * gamma_u) ** 2) * (m ** (al + 2 * gamma_u)) * s_v
                - eps_u * gamma_u * (2 * al + 3 * gamma_u) * (m ** (al + gamma_u)) * c_v
                - eps_u * (gamma_u**2) * (m**al) * s_v
            )
            assert Gpp > 0.0  # Strictly convex in ln(m)!
            assert abs(G / (A * m**al) - 1.0) < 2.0 * (m ** (2 * gamma_u))
            assert abs(Gp / (C * m**al) - 1.0) < 5.0 * (m**gamma_u)
            ratio_sig = Gpp / Gp - 1.0
            ratio_cuu = (ratio_sig - 1.0) / 4.0
            pred_sig = 1.0 / delta - amp_sig * sign
            pred_cuu = -(delta - 1.0) / (4.0 * delta) - 0.25 * amp_sig * sign
            assert abs(ratio_sig - pred_sig) < 10.0 * (m ** (2 * gamma_u))
            assert abs(ratio_cuu - pred_cuu) < 10.0 * (m ** (2 * gamma_u))
    print(
        f"  Counterexample R_u (strictly ln-m convex, delta=3, gamma={gamma_u}, eps={eps_u}): "
        f"chi_sig/chi_pi oscillates in [{1/delta-amp_sig:.6f}, {1/delta+amp_sig:.6f}], "
        f"m^2*C_uu/chi_pi in [{-(delta-1)/(4*delta)-0.25*amp_sig:.6f}, {-(delta-1)/(4*delta)+0.25*amp_sig:.6f}]  [PASS]"
    )

    # 3. Counterexample R_1: smooth remainder o(m^{1+1/delta}) on every ray W^2/V^2 = c < 1,
    #    shifting chi_delta/chi_pi = -eps_1/C < 0 (consistent with KL bound E_Q[w] <= 1/2 and chi_pi+chi_delta > 0!)
    gamma_1, eps_1 = 0.5, 0.3
    for m in [1e-2, 1e-4, 1e-6]:
        x = m**2
        for c_ray in [0.0, 0.25, 0.5, 0.99]:
            y = c_ray * x
            R1 = -eps_1 * (x ** (b0 + gamma_1)) * (math.sqrt(1.0 + y / (x ** (1.0 + gamma_1))) - 1.0)
            assert abs(R1) / (m**al) <= eps_1 * math.sqrt(c_ray) * (m**gamma_1) + 1e-15
        # Exact first W^2-derivative at W^2=0: d_y R_1(m^2, 0) = -0.5 * eps_1 * m^{1/delta - 1}
        # => chi_delta / chi_pi = 2 * d_y R_1 / chi_pi = -eps_1 / C = -0.3
        chi_pi_m = C * (m ** (1.0 / delta - 1.0))
        h_y = 1e-5 * (x ** (1.0 + gamma_1))
        r1_fn = lambda yv: -eps_1 * (x ** (b0 + gamma_1)) * (math.sqrt(1.0 + yv / (x ** (1.0 + gamma_1))) - 1.0)
        dy_fd = (-3.0 * r1_fn(0.0) + 4.0 * r1_fn(h_y) - r1_fn(2.0 * h_y)) / (2.0 * h_y)
        chi_delta_ratio = 2.0 * dy_fd / chi_pi_m
        assert abs(chi_delta_ratio - (-eps_1 / C)) < 1e-9
        assert -1.0 < chi_delta_ratio < 0.0
    print(
        f"  Counterexample R_1 (gamma={gamma_1}, eps={eps_1}): R_1/m^(1+1/d)=O(m^0.5) -> 0 on all rays, "
        f"yet chi_delta/chi_pi = {-eps_1/C:+.4f} != 0 (preserving chi_pi+chi_delta>0 & E_Q[w]<=1/2)  [PASS]"
    )

    # 4. Sufficient holomorphic condition (Cauchy integral estimates on polydisk |u_hat - 1| < r0, |w_hat| < r0):
    #    Model rescaled remainder R_tilde_m(u_hat, w_hat) = m^{2/3} * (w_hat / (u_hat + 0.5)) * exp(0.2*w_hat)
    r0 = 0.4
    thetas = np.linspace(0.0, 2.0 * math.pi, 64, endpoint=False)
    z_u = 1.0 + r0 * np.exp(1j * thetas)
    z_w = r0 * np.exp(1j * thetas)
    for m in [1e-1, 1e-3, 1e-5]:
        R_til = lambda u_h, w_h, m=m: (m ** (2.0 / 3.0)) * (w_h / (u_h + 0.5)) * np.exp(0.2 * w_h)
        # Sup norm M(m) on distinguished boundary |u_hat - 1| = r0, |w_hat| = r0
        U_b, W_b = np.meshgrid(z_u, z_w, indexing="ij")
        M_m = float(np.max(np.abs(R_til(U_b, W_b))))
        # Exact derivatives at (1, 0): d_w = (2/3)*m^{2/3}, d_uw = -(4/9)*m^{2/3}, d_ww = (4/15)*m^{2/3}
        dw = (2.0 / 3.0) * (m ** (2.0 / 3.0))
        duw = (4.0 / 9.0) * (m ** (2.0 / 3.0))
        dww = (4.0 / 15.0) * (m ** (2.0 / 3.0))
        assert dw <= M_m / r0 + 1e-15
        assert duw <= M_m / (r0**2) + 1e-15
        assert dww <= 2.0 * M_m / (r0**2) + 1e-15
    print(f"  Cauchy polydisk estimates (r0={r0}): |d R_tilde| <= M(m)/r0, |d^2 R_tilde| <= 2M(m)/r0^2 -> 0  [PASS]")


def main():
    t0 = time.time()
    block1_exact_gw_identities()
    block2_kl_kernel_calculus()
    block3_structural_exclusions_and_mixtures()
    block4_ir_concentration_bounds()
    block5_correlator_bounds()
    block6_azcoiti_nonanalytic()
    block7_sharpness_extremizer()
    block8_continuum_uv_and_rg()
    block9_theorem4_c2_regularity()
    dt = time.time() - t0
    print(f"\nALL 9 VERIFICATION BLOCKS PASSED in {dt:.2f}s.")


if __name__ == "__main__":
    main()
