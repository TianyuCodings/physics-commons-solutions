#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-006311:
  "Probability that Atlantic overturning starts to collapse before 2100"

Self-contained (Python 3 standard library + numpy + scipy only; zero network,
zero external file reads). Reproduces every theorem, model-expected 5-parameter
Strang-splitting likelihood audit (maximizing over all nuisances including
sigma^2), leave-one-model-out cross-validation, dynamical bifurcation/rate-
tipping threshold, PlaSim-LSG [360, 460] ppm sensitivity analysis, and
observation-constrained SSP probability interval in SOLUTION.md and CHANGES.md.
"""
import time
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.linalg import solve_banded
from scipy.optimize import brentq, minimize, root
from scipy.stats import chi2, gamma as gamma_dist, linregress, norm, t as student_t


def main():
    t0_wall = time.time()
    print("=" * 78)
    print("PC-006311 VERIFICATION SUITE (REVISED)")
    print("=" * 78)

    # =========================================================================
    # SECTION 1: THEOREMS 1 & 2 — MODEL-EXPECTED LIKELIHOOD AUDIT OF
    #            DITLEVSEN ET AL. (2026, Research Square rs-9180655)
    #            NOTE: Cited ERDA archive e3cfe2b5af4a73c148bac99cc6ee333c
    #            returns HTTP 404 (unfrozen draft), so Theorem 1 evaluates
    #            model-expected (Asimov) likelihood-ratio approximations under
    #            the published Table 1 MLE rather than empirical data CIs.
    # =========================================================================
    print("\n[SECTION 1] Theorems 1 & 2: Model-Expected Audit of Ditlevsen et al. (2026)")
    print("-" * 78)

    # Published Table 1 MLE parameters (rs-9180655, manuscript p. 6 / PDF p. 7)
    A_hat = 0.064
    m_hat = -19.84
    lam0_hat = -30.47
    co2_c_hat = 714.8
    CO2_ref = 280.0
    beta_hat = co2_c_hat / CO2_ref
    lb0 = np.log(beta_hat)
    sig2_hat = 22.54

    # Historical (1870-2025) & Meinshausen et al. (2020, GMD Table 5) SSP CO2 (ppm)
    hist_years = np.array([
        1870, 1880, 1890, 1900, 1910, 1920, 1930, 1940, 1950,
        1959, 1965, 1970, 1975, 1980, 1985, 1990, 1995, 2000,
        2005, 2010, 2015, 2020, 2025,
    ], dtype=float)
    hist_co2 = np.array([
        287.5, 290.8, 294.4, 295.8, 299.7, 303.0, 307.2, 310.5, 311.3,
        315.98, 320.04, 325.68, 331.13, 338.76, 346.12, 354.39, 360.82, 369.55,
        379.80, 389.90, 399.9, 412.5, 426.0,
    ], dtype=float)
    ssp_years = np.array([2015, 2025, 2050, 2075, 2100, 2150, 2200, 2250, 2300], dtype=float)
    ssp_co2_table5 = {
        "SSP1-1.9": np.array([399.9, 426.5, 437.6, 419.7, 393.5, 349.0, 343.4, 343.3, 342.0]),
        "SSP1-2.6": np.array([399.9, 427.7, 469.3, 471.0, 445.6, 411.1, 403.2, 399.7, 396.0]),
        "SSP2-4.5": np.array([399.9, 429.0, 506.9, 575.5, 602.8, 626.3, 643.1, 637.0, 621.3]),
        "SSP3-7.0": np.array([399.9, 432.3, 540.6, 683.0, 867.2, 1235.3, 1456.8, 1513.7, 1482.8]),
        "SSP4-6.0": np.array([399.9, 428.3, 515.6, 606.9, 668.4, 741.0, 783.9, 786.2, 768.7]),
        "SSP5-8.5": np.array([399.9, 431.8, 562.8, 801.7, 1135.2, 1737.3, 2108.3, 2206.4, 2161.7]),
    }

    def get_co2_fn(ssp=None):
        if ssp is None:
            return PchipInterpolator(hist_years, hist_co2)
        yrs = np.concatenate([hist_years[:-3], ssp_years])
        vals = np.concatenate([hist_co2[:-3], ssp_co2_table5[ssp]])
        return PchipInterpolator(yrs, vals)

    co2_hist_fn = get_co2_fn(None)
    dt_m = 1.0 / 12.0
    h_half = 0.5 * dt_m
    t_m = np.arange(1870.0, 2025.0 + 1e-9, dt_m)
    u_m = np.log(co2_hist_fn(t_m) / CO2_ref)
    n_steps = len(u_m) - 1  # 1860 monthly transitions

    # 1A. Chang-Cooper Forward Fokker-Planck over 1870-2025 (monthly step dt_m=1/12 yr)
    #     for non-Gaussian moments (CT Gram matrix G_fp), Theorem 2 KL divergence,
    #     and zero-MC-noise 5-parameter discrete monthly Strang-splitting quadrature.
    nx_fp = 400
    x_grid = np.linspace(m_hat - 15.0, m_hat + 40.0, nx_fp)
    dx_fp = x_grid[1] - x_grid[0]
    D_diff = 0.5 * sig2_hat

    def fp_step(p_vec, x_vec, dx_val, dt_val, A_p, m_p, lam_p, D_val):
        xh = 0.5 * (x_vec[:-1] + x_vec[1:])
        fh = -(A_p * (xh - m_p) ** 2 + lam_p)
        w = -fh * dx_val / D_val
        delta = np.empty_like(w)
        small = np.abs(w) < 1e-5
        large_pos = w > 50.0
        large_neg = w < -50.0
        mid = ~(small | large_pos | large_neg)
        delta[small] = 0.5 - w[small] / 12.0
        delta[large_pos] = 1.0 / w[large_pos]
        delta[large_neg] = 1.0 + 1.0 / w[large_neg]
        delta[mid] = 1.0 / w[mid] - 1.0 / np.expm1(w[mid])
        a_plus = fh * (1.0 - delta) - D_val / dx_val
        a_minus = fh * delta + D_val / dx_val
        c = dt_val / dx_val
        nx_l = len(x_vec)
        ab = np.zeros((3, nx_l))
        ab[1, 0] = 1.0
        ab[2, 0:nx_l - 2] = -c * a_minus[0:nx_l - 2]
        ab[1, 1:nx_l - 1] = 1.0 + c * (a_minus[1:nx_l - 1] - a_plus[0:nx_l - 2])
        ab[0, 2:nx_l] = c * a_plus[1:nx_l - 1]
        ab[2, nx_l - 2] = -c * a_minus[nx_l - 2]
        ab[1, nx_l - 1] = 1.0 - c * a_plus[nx_l - 2]
        rhs = p_vec.copy()
        rhs[0] = 0.0
        return solve_banded((1, 1), ab, rhs)

    lam_m = lam0_hat * (1.0 - u_m[:-1] / lb0)
    al_m = 2.0 * np.sqrt(A_hat * np.abs(lam_m))
    mu_m = m_hat + np.sqrt(np.abs(lam_m) / A_hat)
    p_cur = norm.pdf(x_grid, loc=mu_m[0], scale=np.sqrt(sig2_hat / (2.0 * al_m[0])))
    p_cur /= float(np.sum(p_cur) * dx_fp)

    G_fp = np.zeros((4, 4))
    p_all = np.empty((n_steps, nx_fp))
    dkl_unshift = 0.0
    dkl_cubic = 0.0
    c3_mono = 1.0e-4  # strictly positive globally stabilizing cubic term
    Z_g = x_grid - m_hat
    mass_cur = 1.0

    for i in range(n_steps):
        mass_cur = float(np.sum(p_cur) * dx_fp)
        p_norm = p_cur / mass_cur
        p_all[i] = p_norm

        u = float(u_m[i])
        eps = x_grid - mu_m[i]
        E_eps2 = float(np.sum(p_norm * eps**2) * dx_fp)
        dkl_unshift += (0.5 / sig2_hat) * float(np.sum(p_norm * (A_hat * eps**2) ** 2) * dx_fp) * dt_m
        dkl_cubic += (0.5 / sig2_hat) * float(
            np.sum(p_norm * (-A_hat * (eps**2 - E_eps2) + c3_mono * eps**3) ** 2) * dx_fp
        ) * dt_m

        EZ1 = float(np.sum(p_norm * Z_g) * dx_fp)
        EZ2 = float(np.sum(p_norm * Z_g**2) * dx_fp)
        EZ3 = float(np.sum(p_norm * Z_g**3) * dx_fp)
        EZ4 = float(np.sum(p_norm * Z_g**4) * dx_fp)
        G_fp += np.array([
            [EZ4, EZ3, EZ2, u * EZ2],
            [EZ3, EZ2, EZ1, u * EZ1],
            [EZ2, EZ1, 1.0, u],
            [u * EZ2, u * EZ1, u, u * u],
        ]) * dt_m / sig2_hat

        p_cur = fp_step(p_cur, x_grid, dx_fp, dt_m, A_hat, m_hat, lam_m[i], D_diff)

    assert mass_cur > 0.99999, f"Unexpected historical tipping mass: {1.0 - mass_cur}"

    # Algebraic bijection Jacobian: c = (-A, 2*A*dm, -A*dm^2 - lam0, lam0/ln(beta))
    J_bi = np.array([
        [0.0, -1.0, 0.0, 0.0],
        [0.0, 0.0, 2.0 * A_hat, 0.0],
        [0.0, 0.0, 0.0, -1.0],
        [-lam0_hat / (beta_hat * lb0**2), 0.0, 0.0, 1.0 / lb0],
    ])
    I_fp_4 = J_bi.T @ G_fp @ J_bi
    cov_fp_4 = np.linalg.inv(I_fp_4)
    vif_fp_4 = np.diag(I_fp_4) * np.diag(cov_fp_4)

    # Deterministic quadrature (zero MC noise) for the 5-parameter discrete monthly
    # Strang-splitting pseudo-likelihood (Eqs. 15-17 of rs-9180655), including sigma^2!
    # Unbinned spatial density (bin=1) on active support + 7-pt Gauss-Hermite in W_i,
    # sampled at 62 evenly spaced monthly strata (stride=30; verified <0.05% vs stride=15).
    stride_q = 30
    idx_q = np.arange(stride_q // 2, n_steps, stride_q)
    p_sub = p_all[idx_q]
    active_x = np.max(p_sub, axis=0) * dx_fp > 1e-10
    ia = np.where(active_x)[0]
    i0_x, i1_x = ia[0], ia[-1] + 1
    y0_nodes = x_grid[i0_x:i1_x]
    w_y = p_sub[:, i0_x:i1_x] * dx_fp
    w_y /= w_y.sum(axis=1, keepdims=True)
    gh_x, gh_w = np.polynomial.hermite.hermgauss(7)
    z_gh = np.sqrt(2.0) * gh_x
    w_gh = gh_w / np.sqrt(np.pi)

    u_sub = u_m[idx_q]
    al0_q = al_m[idx_q][:, None, None]
    mu0_q = mu_m[idx_q][:, None, None]
    ea0_q = np.exp(-al0_q * dt_m)
    sd0_q = np.sqrt((sig2_hat / (2.0 * al0_q)) * (1.0 - np.exp(-2.0 * al0_q * dt_m)))
    Y0_q = y0_nodes[None, :, None]
    p0_q = (mu0_q * A_hat * h_half * (Y0_q - mu0_q) + Y0_q) / (A_hat * h_half * (Y0_q - mu0_q) + 1.0)
    p1_q = ea0_q * p0_q + mu0_q * (1.0 - ea0_q) + sd0_q * z_gh[None, None, :]
    Y1_q = (mu0_q * A_hat * h_half * (p1_q - mu0_q) + p1_q) / (A_hat * h_half * (p1_q - mu0_q) + 1.0)
    W_q = w_y[:, :, None] * w_gh[None, None, :]
    w_scale = float(n_steps) / len(idx_q)

    def strang_nll_grid(theta):
        b_p, A_p, m_p, l0_p, s2_p = theta
        lb_p = np.log(b_p)
        lam_a = l0_p * (1.0 - u_sub / lb_p)
        al_a = 2.0 * np.sqrt(A_p * np.abs(lam_a))
        mu_a = m_p + np.sqrt(np.abs(lam_a) / A_p)
        ea = np.exp(-al_a * dt_m)
        om = s2_p * (1.0 - np.exp(-2.0 * al_a * dt_m)) / (2.0 * al_a)
        mu3 = mu_a[:, None, None]
        ea3 = ea[:, None, None]
        om3 = om[:, None, None]
        d0 = A_p * h_half * (Y0_q - mu3) + 1.0
        d1 = -A_p * h_half * (Y1_q - mu3) + 1.0
        phi0 = (mu3 * A_p * h_half * (Y0_q - mu3) + Y0_q) / d0
        inv1 = (-mu3 * A_p * h_half * (Y1_q - mu3) + Y1_q) / d1
        Z_a = inv1 - ea3 * phi0 - mu3 * (1.0 - ea3)
        return 0.5 * np.log(om3) + 0.5 * (Z_a**2 / om3) + 2.0 * np.log(d1)

    def exp_strang_nll(b_p, A_p, m_p, l0_p, s2_fix=None):
        lb_p = np.log(b_p)
        lam_a = l0_p * (1.0 - u_sub / lb_p)
        if np.any(lam_a >= -1e-9) or A_p <= 1e-9:
            return 1e12, np.nan
        al_a = 2.0 * np.sqrt(A_p * np.abs(lam_a))
        mu_a = m_p + np.sqrt(np.abs(lam_a) / A_p)
        ea = np.exp(-al_a * dt_m)
        tw = (1.0 - np.exp(-2.0 * al_a * dt_m)) / (2.0 * al_a)
        mu3 = mu_a[:, None, None]
        ea3 = ea[:, None, None]
        d0 = A_p * h_half * (Y0_q - mu3) + 1.0
        d1 = -A_p * h_half * (Y1_q - mu3) + 1.0
        if np.any(d0 <= 1e-6) or np.any(d1 <= 1e-6):
            return 1e12, np.nan
        phi0 = (mu3 * A_p * h_half * (Y0_q - mu3) + Y0_q) / d0
        inv1 = (-mu3 * A_p * h_half * (Y1_q - mu3) + Y1_q) / d1
        Z_a = inv1 - ea3 * phi0 - mu3 * (1.0 - ea3)
        Ez2 = np.sum(W_q * (Z_a * Z_a), axis=(1, 2))
        Eld1 = np.sum(W_q * np.log(d1), axis=(1, 2))
        s2_opt = float(np.mean(Ez2 / tw))  # exact closed-form concentrated sigma^2 (Eq. 17)
        if s2_fix is None:
            nll = 0.5 * n_steps * (1.0 + np.log(s2_opt)) + 0.5 * w_scale * float(np.sum(np.log(tw))) + 2.0 * w_scale * float(np.sum(Eld1))
            return nll, s2_opt
        nll = 0.5 * n_steps * np.log(s2_fix) + 0.5 * n_steps * (s2_opt / s2_fix) + 0.5 * w_scale * float(np.sum(np.log(tw))) + 2.0 * w_scale * float(np.sum(Eld1))
        return nll, s2_fix

    # Verify exact stationarity at published Table 1 MLE and build 5x5 Fisher matrix
    theta_mle = np.array([beta_hat, A_hat, m_hat, lam0_hat, sig2_hat])
    eps_sc = np.array([1e-6, 1e-7, 1e-6, 1e-6, 1e-5])
    G_q = np.empty((5,) + Y1_q.shape)
    for k in range(5):
        ek = np.zeros(5)
        ek[k] = eps_sc[k]
        G_q[k] = (strang_nll_grid(theta_mle + ek) - strang_nll_grid(theta_mle - ek)) / (2.0 * eps_sc[k])
    score_mean = np.array([w_scale * float(np.sum(W_q * G_q[k])) for k in range(5)])
    assert np.max(np.abs(score_mean)) < 1e-6, f"Nonzero score at MLE: {score_mean}"

    I_st_5 = np.zeros((5, 5))
    for i in range(5):
        for j in range(5):
            I_st_5[i, j] = w_scale * float(np.sum(W_q * G_q[i] * G_q[j]))
    I_st_4 = I_st_5[:4, :4]
    cov_st_5 = np.linalg.inv(I_st_5)
    cov_st_4 = np.linalg.inv(I_st_4)
    se_slice_st = 1.0 / np.sqrt(np.diag(I_st_5))
    se_joint_st = np.sqrt(np.diag(cov_st_5))
    vif_st_5 = np.diag(I_st_5) * np.diag(cov_st_5)
    vif_st_4 = np.diag(I_st_4) * np.diag(cov_st_4)
    corr_beta_sig2 = float(cov_st_5[0, 4] / np.sqrt(cov_st_5[0, 0] * cov_st_5[4, 4]))

    q66 = float(chi2.ppf(0.66, 1))
    q90 = float(chi2.ppf(0.90, 1))
    z66 = np.sqrt(q66)
    z90 = np.sqrt(q90)

    t1_hw90 = np.array([
        (2.85 - 2.33) / 2.0,
        (0.066 - 0.063) / 2.0,
        (-19.59 - (-20.08)) / 2.0,
        (-29.73 - (-31.21)) / 2.0,
        (25.03 - 20.37) / 2.0,
    ])
    pnames = ["beta", "A", "m", "lam0", "sig2"]
    print("  1A. Model-Expected 5x5 Discrete Strang Fisher (incl. sigma^2) vs 4x4 CT-FP:")
    for k, nm in enumerate(pnames):
        st_hw90 = z90 * se_slice_st[k]
        if k < 4:
            rel_err = abs(st_hw90 - t1_hw90[k]) / t1_hw90[k]
            assert rel_err < 0.03, f"Slice Fisher mismatch on {nm}: {st_hw90} vs {t1_hw90[k]}"
            assert abs(np.sqrt(vif_fp_4[k]) - np.sqrt(vif_st_5[k])) / np.sqrt(vif_fp_4[k]) < 0.02
            fp_str = f"CT-FP sqrt(VIF)={np.sqrt(vif_fp_4[k]):5.2f}x (VIF={vif_fp_4[k]:6.1f})"
            v4_str = f"4x4={vif_st_4[k]:6.1f}"
        else:
            fp_str = "CT-FP N/A (fixed in CT)"
            v4_str = "4x4=   N/A"
        print(
            f"    {nm:4s}: Table1 90%-hw={t1_hw90[k]:.4f} vs Strang-slice={st_hw90:.4f} | "
            f"Strang-5x5 sqrt(VIF)={np.sqrt(vif_st_5[k]):5.2f}x (VIF={vif_st_5[k]:6.1f}, {v4_str}) | {fp_str}"
        )

    cov66_st = 2.0 * norm.cdf(z66 / np.sqrt(vif_st_5[0])) - 1.0
    cov90_st = 2.0 * norm.cdf(z90 / np.sqrt(vif_st_5[0])) - 1.0
    cov66_fp = 2.0 * norm.cdf(z66 / np.sqrt(vif_fp_4[0])) - 1.0
    cov90_fp = 2.0 * norm.cdf(z90 / np.sqrt(vif_fp_4[0])) - 1.0
    assert vif_st_5[0] > 60.0 and vif_fp_4[0] > 60.0 and abs(corr_beta_sig2) < 0.01
    print(f"    Fisher-inverse Corr(beta, sigma^2) = {corr_beta_sig2:+.4f} (near-orthogonal: VIF_beta 5x5={vif_st_5[0]:.2f} vs 4x4={vif_st_4[0]:.2f})")
    print(f"    Model-expected asymptotic coverage of nominal 66% / 90% slice CI for CO2_c:")
    print(f"      5-param discrete Strang: {100*cov66_st:.1f}% / {100*cov90_st:.1f}% | 4-param CT-FP: {100*cov66_fp:.1f}% / {100*cov90_fp:.1f}%")

    # 1B. Model-Expected Profile Log-Likelihood:
    #     (i) 4-param continuous-time non-Gaussian FP Girsanov quadratic form (fixed sigma^2)
    #     (ii) 5-param discrete monthly Strang-splitting maximizing over (A, m, lam0, sigma^2)
    c_true = np.array([-A_hat, 0.0, -lam0_hat, lam0_hat / lb0])

    def profile_ct_fp(co2_c):
        B = np.log(co2_c / CO2_ref)
        def obj(p3):
            c2, c1, c0 = p3
            if c2 >= -1e-7:
                return 1e12
            l0 = -c0 + c1**2 / (4.0 * c2)
            if l0 >= -1e-7:
                return 1e12
            dc = np.array([c2, c1, c0, l0 / B]) - c_true
            return float(dc @ G_fp @ dc)
        res = minimize(obj, c_true[:3], method="BFGS", options={"gtol": 1e-10})
        c2, c1, c0 = res.x
        A_p = -c2
        m_p = m_hat + c1 / (2.0 * A_p)
        l0_p = -c0 + c1**2 / (4.0 * c2)
        return float(res.fun), (co2_c / CO2_ref, A_p, m_p, l0_p, sig2_hat), res.x

    nll_st_mle, s2_st_mle = exp_strang_nll(beta_hat, A_hat, m_hat, lam0_hat, None)
    assert abs(s2_st_mle - sig2_hat) < 1e-8

    def profile_strang_5p(co2_c, prof_sigma2=True):
        b_p = co2_c / CO2_ref
        _, _, c_init = profile_ct_fp(co2_c)  # warm start from CT-FP solution
        def obj(p3):
            c2, c1, c0 = p3
            if c2 >= -1e-7:
                return 1e12
            A_p = -c2
            m_p = m_hat + c1 / (2.0 * A_p)
            l0_p = -c0 + c1**2 / (4.0 * c2)
            if l0_p >= -1e-7:
                return 1e12
            return exp_strang_nll(b_p, A_p, m_p, l0_p, None if prof_sigma2 else sig2_hat)[0]
        res = minimize(obj, c_init, method="BFGS", options={"gtol": 1e-6})
        c2, c1, c0 = res.x
        A_p = -c2
        m_p = m_hat + c1 / (2.0 * A_p)
        l0_p = -c0 + c1**2 / (4.0 * c2)
        val, s2_opt = exp_strang_nll(b_p, A_p, m_p, l0_p, None if prof_sigma2 else sig2_hat)
        return 2.0 * (val - nll_st_mle), (b_p, A_p, m_p, l0_p, s2_opt)

    # Pure linear non-tipping OU limit (A -> 0, CO2_c -> +infinity) in both CT-FP and 5-param discrete Strang
    G_ff = G_fp[1:, 1:]
    G_f0 = G_fp[1:, 0]
    dc_free = -np.linalg.solve(G_ff, G_f0 * A_hat)
    dc_lin = np.array([A_hat, dc_free[0], dc_free[1], dc_free[2]])
    two_dkl_ou_ct = float(dc_lin @ G_fp @ dc_lin)

    def exp_ou_nll(p3, s2_fix=None):
        al_p, mu0_p, sl_u = p3
        if al_p <= 1e-7:
            return 1e12, np.nan
        mu_a = mu0_p + sl_u * u_sub
        ea = np.exp(-al_p * dt_m)
        tw = (1.0 - np.exp(-2.0 * al_p * dt_m)) / (2.0 * al_p)
        Z_a = Y1_q - ea * Y0_q - mu_a[:, None, None] * (1.0 - ea)
        s2_opt = float(np.mean(np.sum(W_q * (Z_a * Z_a), axis=(1, 2)) / tw))
        if s2_fix is None:
            return 0.5 * n_steps * (1.0 + np.log(s2_opt)) + 0.5 * n_steps * np.log(tw), s2_opt
        return 0.5 * n_steps * np.log(s2_fix) + 0.5 * n_steps * (s2_opt / s2_fix) + 0.5 * n_steps * np.log(tw), s2_fix

    res_ou_5p = minimize(lambda p: exp_ou_nll(p, None)[0], [2.4, 2.0, -11.0], method="BFGS")
    nll_ou_5p, s2_ou_5p = exp_ou_nll(res_ou_5p.x, None)
    two_dlr_ou_5p = 2.0 * (nll_ou_5p - nll_st_mle)
    res_ou_4p = minimize(lambda p: exp_ou_nll(p, sig2_hat)[0], res_ou_5p.x, method="BFGS")
    nll_ou_4p, _ = exp_ou_nll(res_ou_4p.x, sig2_hat)
    two_dlr_ou_4p = 2.0 * (nll_ou_4p - nll_st_mle)
    assert two_dlr_ou_5p < q90 and two_dlr_ou_4p < q90 and two_dkl_ou_ct < q90

    # Slice vs profile at Table 1 90% slice bounds (653.4 / 798.7 ppm)
    slice_st_lo = 2.0 * (exp_strang_nll(653.4 / CO2_ref, A_hat, m_hat, lam0_hat, sig2_hat)[0] - nll_st_mle)
    slice_st_hi = 2.0 * (exp_strang_nll(798.7 / CO2_ref, A_hat, m_hat, lam0_hat, sig2_hat)[0] - nll_st_mle)
    prof5_653, pars5_653 = profile_strang_5p(653.4, True)
    prof5_799, pars5_799 = profile_strang_5p(798.7, True)
    slice_ct_lo = float(((lam0_hat / np.log(653.4 / CO2_ref) - lam0_hat / lb0) ** 2) * G_fp[3, 3])
    slice_ct_hi = float(((lam0_hat / np.log(798.7 / CO2_ref) - lam0_hat / lb0) ** 2) * G_fp[3, 3])
    profct_653, _, _ = profile_ct_fp(653.4)
    profct_799, _, _ = profile_ct_fp(798.7)

    # 66% and 90% model-expected profile intervals (5-param discrete Strang incl. sigma^2, and 4-param CT-FP)
    co2_66_lo_5p = brentq(lambda c: profile_strang_5p(c, True)[0] - q66, 530.0, 545.0, xtol=0.02)
    co2_66_hi_5p = brentq(lambda c: profile_strang_5p(c, True)[0] - q66, 2100.0, 2600.0, xtol=0.5)
    co2_90_lo_5p = brentq(lambda c: profile_strang_5p(c, True)[0] - q90, 480.0, 495.0, xtol=0.02)
    _, pars5_66_lo = profile_strang_5p(co2_66_lo_5p, True)
    _, pars5_66_hi = profile_strang_5p(co2_66_hi_5p, True)
    _, pars5_90_lo = profile_strang_5p(co2_90_lo_5p, True)
    co2_90_lo_4p = brentq(lambda c: profile_strang_5p(c, False)[0] - q90, 480.0, 495.0, xtol=0.02)

    co2_66_lo_ct = brentq(lambda c: profile_ct_fp(c)[0] - q66, 520.0, 560.0, xtol=0.01)
    co2_66_hi_ct = brentq(lambda c: profile_ct_fp(c)[0] - q66, 2000.0, 3000.0, xtol=0.1)
    co2_90_lo_ct = brentq(lambda c: profile_ct_fp(c)[0] - q90, 470.0, 510.0, xtol=0.01)

    print("  1B. Model-Expected Profile Log-Likelihood Ratio (NOT empirical data CIs):")
    print(f"    Table 1 90% slice bounds (653.4 / 798.7 ppm):")
    print(f"      5-param discrete Strang slice 2*dE[ell] = {slice_st_lo:.3f} / {slice_st_hi:.3f} (chi2_90={q90:.3f})")
    print(f"      5-param discrete Strang prof (incl. sigma^2) = {prof5_653:.4f} / {prof5_799:.4f} ({slice_st_lo/prof5_653:.0f}x / {slice_st_hi/prof5_799:.0f}x smaller)")
    print(f"      4-param CT-FP slice = {slice_ct_lo:.3f} / {slice_ct_hi:.3f} | CT-FP prof = {profct_653:.4f} / {profct_799:.4f}")
    print(f"    Non-tipping Linear OU limit (CO2_c -> +inf):")
    print(f"      5-param Strang (sigma^2 profiled): 2*dE[ell] = {two_dlr_ou_5p:.3f} (s2*={s2_ou_5p:.3f}) < {q90:.3f}")
    print(f"      4-param Strang (sigma^2 fixed):    2*dE[ell] = {two_dlr_ou_4p:.3f} | CT-FP: 2*D_KL = {two_dkl_ou_ct:.3f}")
    print(f"    Model-expected 66% profile interval for CO2_c:")
    print(f"      5-param Strang (incl. sigma^2): [{co2_66_lo_5p:.1f}, {co2_66_hi_5p:.1f}] ppm (s2*={pars5_66_lo[4]:.3f}, {pars5_66_hi[4]:.3f}) | CT-FP: [{co2_66_lo_ct:.1f}, {co2_66_hi_ct:.1f}] ppm")
    print(f"    Model-expected 90% profile interval for CO2_c:")
    print(f"      5-param Strang (incl. sigma^2): [{co2_90_lo_5p:.1f}, +infinity) ppm (s2*={pars5_90_lo[4]:.3f}; fix s2: {co2_90_lo_4p:.1f}) | CT-FP: [{co2_90_lo_ct:.1f}, +infinity) ppm")

    # 1C. Theorem 2: Girsanov KL & Bretagnolle-Huber bound vs globally monostable cubic drift
    tv_cubic = np.sqrt(1.0 - np.exp(-dkl_cubic))
    bayes_lb_cubic = 0.5 * (1.0 - tv_cubic)
    assert dkl_cubic < 0.70 and bayes_lb_cubic > 0.15
    print("  1C. Theorem 2 — Girsanov KL vs Globally Monostable Cubic Drift (1870-2025):")
    print(f"    Unshifted (-alpha*eps):            D_KL = {dkl_unshift:.4f} nats (2*D_KL = {2*dkl_unshift:.4f})")
    print(f"    Mean-matched cubic (c3=1e-4 > 0):  D_KL = {dkl_cubic:.4f} nats (2*D_KL = {2*dkl_cubic:.4f} < {q90:.3f})")
    print(f"    Bretagnolle-Huber TV <= {tv_cubic:.4f}  =>  Optimal Bayes error >= {100*bayes_lb_cubic:.1f}%")

    # 1D. Forward Fokker-Planck SSP probabilities at Table 1 slice vs 5-param model-expected profile endpoints
    def tipping_prob_pde(ssp, beta_p, A_p, m_p, lam0_p, sig2_p, dt_p=0.5, nx_p=240):
        co2_f = get_co2_fn(ssp)
        lb_p = np.log(beta_p)
        u0 = float(np.log(co2_f(2025.0) / CO2_ref))
        lam_i = lam0_p * (1.0 - u0 / lb_p)
        if lam_i >= -1e-6:
            return 1.0, 1.0
        mu_i = m_p + np.sqrt(abs(lam_i) / A_p)
        al_i = 2.0 * np.sqrt(A_p * abs(lam_i))
        sd_i = np.sqrt(sig2_p / (2.0 * al_i))
        xv = np.linspace(m_p - max(15.0, 6.0 * sd_i), mu_i + max(18.0, 8.0 * sd_i), nx_p)
        dxv = xv[1] - xv[0]
        pv = norm.pdf(xv, loc=mu_i, scale=sd_i)
        pv /= float(np.sum(pv) * dxv)
        n_s = int(round((2200.0 - 2025.0) / dt_p))
        p2100 = 0.0
        for st in range(n_s):
            tm = 2025.0 + (st + 0.5) * dt_p
            lam_m_s = lam0_p * (1.0 - float(np.log(co2_f(tm) / CO2_ref)) / lb_p)
            pv = fp_step(pv, xv, dxv, dt_p, A_p, m_p, lam_m_s, 0.5 * sig2_p)
            if abs(2025.0 + (st + 1) * dt_p - 2100.0) < 1e-6:
                p2100 = float(np.clip(1.0 - np.sum(pv) * dxv, 0.0, 1.0))
        return p2100, float(np.clip(1.0 - np.sum(pv) * dxv, 0.0, 1.0))

    print("  1D. Fokker-Planck SSP Probabilities: Table 1 Slice vs 5-Param Model-Expected Profile (<2100 | <2200):")
    for ssp in ["SSP1-1.9", "SSP1-2.6", "SSP2-4.5", "SSP3-7.0", "SSP5-8.5"]:
        p1_m, p2_m = tipping_prob_pde(ssp, beta_hat, A_hat, m_hat, lam0_hat, sig2_hat)
        p1_sl_lo, _ = tipping_prob_pde(ssp, 798.7 / CO2_ref, A_hat, m_hat, lam0_hat, sig2_hat)
        p1_sl_hi, _ = tipping_prob_pde(ssp, 653.4 / CO2_ref, A_hat, m_hat, lam0_hat, sig2_hat)
        p1_pr66_lo, _ = tipping_prob_pde(ssp, *pars5_66_hi)
        p1_pr66_hi, _ = tipping_prob_pde(ssp, *pars5_66_lo)
        p1_pr90_hi, _ = tipping_prob_pde(ssp, *pars5_90_lo)
        if ssp == "SSP2-4.5":
            assert 0.002 < p1_m < 0.008 and 0.11 < p1_sl_hi < 0.15
            assert p1_pr66_hi > 0.99 and p1_pr90_hi > 0.99
        if ssp == "SSP3-7.0":
            assert p1_m > 0.999 and 0.85 < p1_sl_lo < 0.92 and p1_pr66_lo < 1e-4
        print(
            f"    {ssp}: MLE={100*p1_m:5.2f}% | Slice90=[{100*p1_sl_lo:5.2f}%,{100*p1_sl_hi:6.2f}%] | "
            f"ExpProf66=[{100*p1_pr66_lo:5.2f}%,{100*p1_pr66_hi:6.2f}%] | ExpProf90=[ 0.00%,{100*p1_pr90_hi:6.2f}%] "
            f"(<2200 MLE={100*p2_m:5.1f}%)"
        )

    # =========================================================================
    # SECTION 2: OBSERVATION-CONSTRAINED HIERARCHICAL BAYESIAN EMERGENT
    #            CONSTRAINT ON 24 CMIP6 MODELS (van Westen et al. 2024/2025)
    #            + PHYSICAL GREENLAND MELTWATER BUOYANCY FORCING
    # =========================================================================
    print("\n[SECTION 2] CMIP6 24-Model B_surf Emergent Constraint + GrIS Meltwater")
    print("-" * 78)

    # Table S1 of van Westen et al. (2024, arXiv:2407.19909, p. 30)
    CMIP6_T1 = [
        ("NESM3",            0.151, -0.17,  6.8, 1855, 1855,  0.31, 0.18, 0.21),
        ("IPSL-CM6A-LR",     0.111, -0.17, 10.2, 1855, 1855,  0.18, 0.12, 0.17),
        ("UKESM1-0-LL",      0.053,  0.02, 12.9, 1855, 1855,  0.22, 0.31, 0.38),
        ("CNRM-CM6-1-HR",    0.021, -0.18, 12.2, 1855, 1855,  0.17, 0.28, 0.39),
        ("CanESM5",          0.017, -0.08, 10.1, 1855, 1855,  0.14, 0.12, 0.29),
        ("MRI-ESM2-0",      -0.015, -0.24, 15.3, 1886, 1886,  0.34, 0.47, 0.58),
        ("CNRM-CM6-1",      -0.032, -0.10, 14.6, 1909, 1909,  0.19, 0.32, 0.42),
        ("MIROC6",          -0.056, -0.08, 13.9, 1927, 1927,  0.28, 0.27, 0.35),
        ("CNRM-ESM2-1",     -0.071, -0.11, 15.6, 1895, 1895,  0.20, 0.35, 0.44),
        ("CMCC-CM2-SR5",    -0.115, -0.08, 18.1, 2026, 2017,  0.07, 0.19, 0.30),
        ("CMCC-ESM2",       -0.122, -0.08, 17.7, 2012, 2011,  0.12, 0.14, 0.28),
        ("MPI-ESM1-2-HR",   -0.130, -0.07, 14.5, 2015, 2023,  0.15, 0.19, 0.26),
        ("EC-Earth3-Veg",   -0.139, -0.02, 12.3, 2058, 2055, -0.04, 0.23, 0.36),
        ("EC-Earth3-Veg-LR",-0.146,  0.00, 13.5, 2055, 2052,  0.09, 0.19, 0.33),
        ("MPI-ESM1-2-LR",   -0.180,  0.11, 17.5, 2014, 2013,  0.10, 0.20, 0.23),
        ("EC-Earth3-CC",    -0.193,  0.01, 12.9, 2066, 2047,  0.06, 0.19, 0.35),
        ("EC-Earth3",       -0.211, -0.03, 14.7, 2066, 2065, -0.02, 0.24, 0.34),
        ("GFDL-CM4",        -0.228,  0.03, 16.8, 2053, 2044,  0.06, 0.28, 0.45),
        ("ACCESS-CM2",      -0.249,  0.06, 16.9, None, 2072, -0.07, 0.20, 0.41),
        ("FGOALS-f3-L",     -0.279,  0.44, 14.3, None, None, -0.21, 0.17, 0.21),
        ("ACCESS-ESM1-5",   -0.340,  0.10, 16.2, None, None, -0.16, 0.21, 0.28),
        ("NorESM2-MM",      -0.380,  0.17, 22.0, None, 2067,  0.03, 0.39, 0.63),
        ("NorESM2-LM",      -0.383,  0.20, 21.1, 2083, 2061,  0.13, 0.49, 0.76),
        ("FGOALS-g3",       -0.468,  0.36, 24.3, None, None, -0.15, 0.23, 0.46),
    ]
    N_cm = len(CMIP6_T1)
    B0 = np.array([r[1] for r in CMIP6_T1])
    FovS = np.array([r[2] for r in CMIP6_T1])
    AMOC = np.array([r[3] for r in CMIP6_T1])
    sw245 = np.array([1 if r[4] is not None else 0 for r in CMIP6_T1])
    sw585 = np.array([1 if r[5] is not None else 0 for r in CMIP6_T1])
    B3_585 = np.array([r[6] for r in CMIP6_T1])
    dB245 = np.array([r[7] for r in CMIP6_T1])
    dB585 = np.array([r[8] for r in CMIP6_T1])
    kappa_post = (B3_585 - B0) / (3.0 - 0.7)

    assert abs(B0.mean() - (-0.141)) < 0.002
    assert abs(AMOC.mean() - 15.2) < 0.1
    assert abs(dB245.mean() - 0.25) < 0.005 and abs(dB585.mean() - 0.37) < 0.005
    r2_fov = linregress(FovS, B0).rvalue ** 2
    r2_amoc = linregress(AMOC, B0).rvalue ** 2
    assert abs(r2_fov - 0.66) < 0.01 and abs(r2_amoc - 0.69) < 0.01

    def fit_ols(X, y):
        b, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
        res = y - X @ b
        dof = len(y) - X.shape[1]
        s = float(np.sqrt(np.sum(res**2) / dof))
        C = np.linalg.inv(X.T @ X)
        R2 = float(1.0 - np.sum(res**2) / np.sum((y - y.mean()) ** 2))
        return b, s, C, R2, dof, res

    X_f = np.column_stack([np.ones(N_cm), FovS, AMOC])
    X_a = np.column_stack([np.ones(N_cm), AMOC])
    b_B0, s_B0, C_B0, R2_B0, dof_B0, r_B0 = fit_ols(X_f, B0)
    b_kp, s_kp, C_kp, R2_kp, dof_kp, r_kp = fit_ols(X_a, kappa_post)
    assert R2_B0 > 0.84 and R2_kp > 0.44

    # Leave-One-Model-Out Cross-Validation (LOMOCV) on all 24 CMIP6 models
    b0_loo_err = np.zeros(N_cm)
    p_loo_245 = np.zeros(N_cm)
    p_loo_585 = np.zeros(N_cm)
    for i in range(N_cm):
        msk = np.arange(N_cm) != i
        b0_i, s0_i, C0_i, _, _, r0_m = fit_ols(X_f[msk], B0[msk])
        bd2_i, sd2_i, Cd2_i, _, _, rd2_m = fit_ols(X_a[msk], dB245[msk])
        bd5_i, sd5_i, Cd5_i, _, _, rd5_m = fit_ols(X_a[msk], dB585[msk])
        cov02 = float(np.sum(r0_m * rd2_m) / (N_cm - 4))
        cov05 = float(np.sum(r0_m * rd5_m) / (N_cm - 4))
        mu0 = float(X_f[i] @ b0_i)
        b0_loo_err[i] = B0[i] - mu0
        v0 = (s0_i**2) * (1.0 + float(X_f[i] @ C0_i @ X_f[i]))
        mu2 = float(X_a[i] @ bd2_i)
        v2 = (sd2_i**2) * (1.0 + float(X_a[i] @ Cd2_i @ X_a[i]))
        mu5 = float(X_a[i] @ bd5_i)
        v5 = (sd5_i**2) * (1.0 + float(X_a[i] @ Cd5_i @ X_a[i]))
        p_loo_245[i] = float(1.0 - student_t.cdf(0.0, df=N_cm - 4, loc=mu0 + mu2, scale=np.sqrt(max(v0 + v2 + 2.0 * cov02, 1e-9))))
        p_loo_585[i] = float(1.0 - student_t.cdf(0.0, df=N_cm - 4, loc=mu0 + mu5, scale=np.sqrt(max(v0 + v5 + 2.0 * cov05, 1e-9))))

    loo_r2_B0 = float(1.0 - np.sum(b0_loo_err**2) / np.sum((B0 - B0.mean()) ** 2))
    brier_245 = float(np.mean((p_loo_245 - sw245) ** 2))
    brier_585 = float(np.mean((p_loo_585 - sw585) ** 2))
    bss_245 = 1.0 - brier_245 / float(np.mean((sw245.mean() - sw245) ** 2))
    bss_585 = 1.0 - brier_585 / float(np.mean((sw585.mean() - sw585) ** 2))
    acc_245 = float(np.mean((p_loo_245 > 0.5) == sw245))
    acc_585 = float(np.mean((p_loo_585 > 0.5) == sw585))
    assert loo_r2_B0 > 0.79 and bss_245 > 0.40 and bss_585 > 0.35

    print(f"  2A. Joint Regression B_surf,0 ~ 1 + F_ovS + AMOC: R^2 = {R2_B0:.3f} (univariate: F_ovS {r2_fov:.3f}, AMOC {r2_amoc:.3f})")
    print(f"      LOMOCV B_surf,0: R^2_LOO = {loo_r2_B0:.3f}, RMSE = {np.sqrt(np.mean(b0_loo_err**2)):.4f} J/kg (raw SD = {B0.std(ddof=1):.4f})")
    print(f"      LOMOCV Sign-Change Classification: SSP2-4.5 Acc={100*acc_245:.1f}% (BSS={bss_245:+.3f}), SSP5-8.5 Acc={100*acc_585:.1f}% (BSS={bss_585:+.3f})")
    print(f"      Post-2000 sensitivity kappa_post ~ 1 + AMOC: R^2 = {R2_kp:.3f}, slope = {b_kp[1]:+.4f} J/kg/K/Sv")

    # Physical GrIS meltwater surface buoyancy factor (arXiv:2407.19909 Eq. 3b, p. 15)
    c_buoy_Sv = 8.0e-4 * 9.8 * 35.0 * 1.0e6 * (365.25 * 86400.0) / 8.5e12  # 1.019 J/kg per Sv
    assert abs(0.135 * c_buoy_Sv - 0.132) < 0.01

    GMT_M20_end = {
        "SSP1-2.6": (1.6, 1.0, 2.4),
        "SSP2-4.5": (2.6, 1.7, 3.8),
        "SSP3-7.0": (3.8, 2.6, 5.7),
        "SSP5-8.5": (5.0, 3.3, 7.6),
    }
    GrIS_Sv = {
        "SSP1-2.6": (0.005, 0.015),
        "SSP2-4.5": (0.012, 0.035),
        "SSP3-7.0": (0.020, 0.060),
        "SSP5-8.5": (0.025, 0.077),
    }

    rng_p2 = np.random.default_rng(2026)
    M_mc = 100000
    Fov_d = rng_p2.normal(-0.15, 0.09, M_mc)
    AMOC_d = rng_p2.normal(16.9, 1.2, M_mc)
    X_of = np.column_stack([np.ones(M_mc), Fov_d, AMOC_d])
    X_oa = np.column_stack([np.ones(M_mc), AMOC_d])
    lev_f = np.einsum("ij,jk,ik->i", X_of, C_B0, X_of)
    lev_a = np.einsum("ij,jk,ik->i", X_oa, C_kp, X_oa)
    rho_0k = float(np.corrcoef(r_B0, r_kp)[0, 1])
    z1 = rng_p2.standard_t(dof_B0, M_mc)
    z2_t = rho_0k * z1 + np.sqrt(1.0 - rho_0k**2) * rng_p2.standard_t(dof_kp, M_mc)

    B2000_A_raw = X_of @ b_B0 + s_B0 * np.sqrt(1.0 + lev_f) * z1
    keep_A = B2000_A_raw < 0.0
    B2000_A = B2000_A_raw[keep_A]
    kap_A = np.maximum(0.01, (X_oa @ b_kp + s_kp * np.sqrt(1.0 + lev_a) * z2_t)[keep_A])
    B2000_B = rng_p2.normal(-0.23, 0.05, M_mc)
    kap_B = np.maximum(0.01, X_oa @ b_kp + s_kp * np.sqrt(1.0 + lev_a) * z2_t)

    print(f"  2B. Observational B_surf(2000) Priors: (A) Indirect (F_ovS,AMOC)|B<0 = {B2000_A.mean():.3f}+/-{B2000_A.std():.3f} | (B) SODA3.15.2 = {B2000_B.mean():.3f}+/-{B2000_B.std():.3f} J/kg")
    print("  2C. Observation-Constrained P(B_surf sign-change onset < 2100) [No GrIS -> +GrIS]:")
    cmip6_probs = {}
    for ssp in ["SSP1-2.6", "SSP2-4.5", "SSP3-7.0", "SSP5-8.5"]:
        gm, gl, gh = GMT_M20_end[ssp]
        zg = rng_p2.normal(0.0, 1.0, M_mc)
        gmt = np.maximum(0.75, gm + np.where(zg >= 0, (gh - gm) / 1.645 * zg, (gm - gl) / 1.645 * zg))
        dT_post = gmt - 0.70
        fl, fh = GrIS_Sv[ssp]
        dB_g = c_buoy_Sv * rng_p2.uniform(0.5, 1.0, M_mc) * rng_p2.uniform(1.0, 1.5, M_mc) * rng_p2.uniform(fl, fh, M_mc)
        dB_rA = kap_A * dT_post[: len(B2000_A)]
        dB_rB = kap_B * dT_post
        pA0, pAg = float(np.mean(B2000_A + dB_rA > 0)), float(np.mean(B2000_A + dB_rA + dB_g[: len(B2000_A)] > 0))
        pB0, pBg = float(np.mean(B2000_B + dB_rB > 0)), float(np.mean(B2000_B + dB_rB + dB_g > 0))
        assert pAg > pA0 and pBg > pB0
        cmip6_probs[ssp] = (pB0, pBg, pA0, pAg)
        print(
            f"    {ssp}: (B) SODA3.15.2 = {100*pB0:5.1f}% -> {100*pBg:5.1f}% | "
            f"(A) F_ovS+AMOC EC = {100*pA0:5.1f}% -> {100*pAg:5.1f}% | "
            f"dB_rad=+{dB_rB.mean():.3f}, dB_GrIS=+{dB_g.mean():.3f} J/kg"
        )
    for idx_m in range(4):
        vals_m = [cmip6_probs[s][idx_m] for s in ["SSP1-2.6", "SSP2-4.5", "SSP3-7.0", "SSP5-8.5"]]
        assert all(vals_m[i] < vals_m[i + 1] for i in range(3))

    # =========================================================================
    # SECTION 3: THEOREM 3 — CALIBRATED E-CCM 5-BOX (B/R/N-TIPPING) &
    #            WOOD (2019) / CHAPMAN (2024) / VAN WESTEN ESD EQ. (15)
    # =========================================================================
    print("\n[SECTION 3] Theorem 3 & Process-Based Dynamical-Stochastic Hierarchy")
    print("-" * 78)

    V_0, V_n, V_s = 3.0e17, 3.0e15, 9.0e15
    A_pyc, L_xA, L_y, L_xS = 1.0e14, 1.0e7, 1.0e6, 3.0e7
    tau_w, A_GM, f_s, rho_0, kappa_v = 0.1, 1700.0, -1.0e-4, 1027.5, 1.0e-5
    S_0, T_0, eta_h, alpha_e, beta_e = 35.0, 5.0, 3.0e4, 2.0e-4, 8.0e-4
    r_S, r_N, E_S, lambda_a = 1.0e7, 5.0e6, 0.17e6, 3.5e-6
    A_t, A_ts, A_s, A_n = A_pyc, L_y * L_xA, L_y * L_xS, L_y * L_xA
    SEC_YR = 365.0 * 86400.0
    q_Ek = (tau_w * L_xS) / (rho_0 * abs(f_s))

    T_ts_a0 = 1.667740676229534813e01
    T_n_a0 = -2.096541343133797142e00
    T_t_a0, T_s_a0 = T_ts_a0, T_n_a0
    y_init_0 = np.array([
        3.527536430278689039e01,
        3.490908589796521255e01,
        3.491113439861306489e01,
        3.478363554431695803e01,
        1.602718674635684692e01,
        1.000000000000000000e01,
        5.000000000000000000e00,
        -6.885281692876787929e-02,
        5.000000004842490850e00,
        7.636657947843409602e02,
    ], dtype=float)

    def eccm_rhs_vec(Y, E_A_Sv, dT_n_a):
        S_t, S_ts, S_n, S_s, T_t, T_ts, T_n, T_s, T_d, D = Y
        D_s = np.maximum(D, 30.0)
        V_t, V_ts = A_pyc * D_s, 0.5 * L_xA * L_y * D_s
        V_d = V_0 - V_n - V_s - V_t - V_ts
        S_d = (V_0 * S_0 - V_t * S_t - V_ts * S_ts - V_n * S_n - V_s * S_s) / V_d
        rho_n = rho_0 * (1.0 - alpha_e * (T_n - T_0) + beta_e * (S_n - S_0))
        rho_ts = rho_0 * (1.0 - alpha_e * (T_ts - T_0) + beta_e * (S_ts - S_0))
        q_e, q_U = A_GM * L_xA * D_s / L_y, kappa_v * A_pyc / D_s
        q_N = eta_h * (rho_n - rho_ts) * (D_s**2) / rho_0
        q_S = q_Ek - q_e
        E_A = E_A_Sv * 1.0e6
        qNp = np.where(q_N > 0.0, q_N, 0.0)
        HqS = (q_S > 0.0).astype(float)
        S_qS = HqS * S_ts + (1.0 - HqS) * S_t
        T_qS = HqS * (T_ts + 273.15) + (1.0 - HqS) * (T_t + 273.15)
        S_qSd = HqS * S_d + (1.0 - HqS) * S_s
        T_qSd = HqS * (T_d + 273.15) + (1.0 - HqS) * (T_s + 273.15)
        dD = (q_U + q_Ek - q_e - qNp) / (A_pyc + 0.5 * L_xA * L_y)
        dV_t, dV_ts = A_pyc * dD, 0.5 * L_xA * L_y * dD
        dV_d = -(dV_t + dV_ts)
        dVS_t = q_S * S_qS + q_U * S_d - qNp * S_t + r_S * (S_ts - S_t) + r_N * (S_n - S_t) + 2.0 * E_S * S_0
        dVS_ts = q_Ek * S_s - q_e * S_ts - q_S * S_qS + r_S * (S_t - S_ts)
        dVS_n = qNp * (S_t - S_n) + r_N * (S_t - S_n) - (E_S + E_A) * S_0
        dVS_s = q_S * S_qSd + q_e * S_ts - q_Ek * S_s - (E_S - E_A) * S_0
        dOHC_t = q_S * T_qS + q_U * (T_d + 273.15) - qNp * (T_t + 273.15) + r_S * (T_ts - T_t) + r_N * (T_n - T_t) - A_t * lambda_a * (T_t - T_t_a0)
        dOHC_ts = q_Ek * (T_s + 273.15) - q_e * (T_ts + 273.15) - q_S * T_qS + r_S * (T_t - T_ts) - A_ts * lambda_a * (T_ts - T_ts_a0)
        dOHC_n = qNp * (T_t - T_n) + r_N * (T_t - T_n) - A_n * lambda_a * (T_n - (T_n_a0 + dT_n_a))
        dOHC_s = q_S * T_qSd + q_e * (T_ts + 273.15) - q_Ek * (T_s + 273.15) - A_s * lambda_a * (T_s - (T_s_a0 + dT_n_a))
        dOHC_d = qNp * (T_n + 273.15) - q_S * T_qSd - q_U * (T_d + 273.15)
        out = np.empty_like(Y)
        out[0] = (dVS_t - S_t * dV_t) / V_t
        out[1] = (dVS_ts - S_ts * dV_ts) / V_ts
        out[2] = dVS_n / V_n
        out[3] = dVS_s / V_s
        out[4] = (dOHC_t - (T_t + 273.15) * dV_t) / V_t
        out[5] = (dOHC_ts - (T_ts + 273.15) * dV_ts) / V_ts
        out[6] = dOHC_n / V_n
        out[7] = dOHC_s / V_s
        out[8] = (dOHC_d - (T_d + 273.15) * dV_d) / V_d
        out[9] = dD
        return SEC_YR * out

    def eccm_qN_Mov(Y):
        S_t, S_ts, S_n, S_s, T_t, T_ts, T_n, T_s, T_d, D = Y
        D_s = np.maximum(D, 30.0)
        V_t, V_ts = A_pyc * D_s, 0.5 * L_xA * L_y * D_s
        V_d = V_0 - V_n - V_s - V_t - V_ts
        S_d = (V_0 * S_0 - V_t * S_t - V_ts * S_ts - V_n * S_n - V_s * S_s) / V_d
        rho_n = rho_0 * (1.0 - alpha_e * (T_n - T_0) + beta_e * (S_n - S_0))
        rho_ts = rho_0 * (1.0 - alpha_e * (T_ts - T_0) + beta_e * (S_ts - S_0))
        q_e = A_GM * L_xA * D_s / L_y
        q_N = eta_h * (rho_n - rho_ts) * (D_s**2) / rho_0
        return np.maximum(0.0, q_N / 1.0e6), (-(q_Ek - q_e) / S_0 * (S_ts - S_d)) / 1.0e6

    def find_eq_on(ea_sv, dTa=0.0, yg=None):
        sol = root(lambda y: eccm_rhs_vec(y, ea_sv, dTa), y_init_0 if yg is None else yg, method="hybr", tol=1e-11)
        if sol.success and np.max(np.abs(eccm_rhs_vec(sol.x, ea_sv, dTa))) < 1e-7 and float(eccm_qN_Mov(sol.x)[0]) > 1.0:
            return sol.x
        return None

    def trace_sn(dTa):
        yc = find_eq_on(0.0, dTa, y_init_0)
        ea, st = 0.0, 0.02
        while st > 1e-6:
            yn = find_eq_on(ea + st, dTa, yc)
            if yn is not None:
                ea += st
                yc = yn
            else:
                st *= 0.5
        return ea

    ea_sn0 = trace_sn(0.0)
    ea_sn5 = trace_sn(5.0)
    assert abs(ea_sn0 - 0.48612) < 5e-5 and abs(ea_sn5 - 0.34205) < 5e-4
    lambda_T = -(ea_sn5 - ea_sn0) / 5.0
    ea_tab = np.linspace(0.0, 0.484, 97)
    mov_tab = np.empty(len(ea_tab))
    y_tab = np.empty((len(ea_tab), 10))
    yc = y_init_0.copy()
    for i, ea in enumerate(ea_tab):
        yc = find_eq_on(ea, 0.0, yc)
        y_tab[i] = yc
        mov_tab[i] = float(eccm_qN_Mov(yc)[1])
    idx_min_mov = int(np.argmin(mov_tab))
    mov_to_ea = PchipInterpolator(-mov_tab[: idx_min_mov + 1], ea_tab[: idx_min_mov + 1])
    ea_to_y = PchipInterpolator(ea_tab, y_tab, axis=0)

    bar_ea_obs = float(mov_to_ea(0.15))
    y_obs = ea_to_y(bar_ea_obs)
    qN_obs_eccm = float(eccm_qN_Mov(y_obs)[0])
    dist_sn_eccm = ea_sn0 - bar_ea_obs
    sol_c5 = root(lambda y: eccm_rhs_vec(y, bar_ea_obs - 0.05 * (y[6] - y_obs[6]), 5.0), y_obs, method="hybr", tol=1e-11)
    alpha_n_obs = float((sol_c5.x[6] - y_obs[6]) / 5.0)
    gamma_crit_obs = lambda_T / alpha_n_obs
    assert abs(gamma_crit_obs - 0.0456) < 0.001

    # arXiv:2602.09964 Fig. 6 R-tipping benchmark
    y45 = ea_to_y(0.45)
    Tn45 = float(y45[6])
    q_fig6 = []
    for rate in (0.01, 0.05):
        yr = y45.copy()
        for k in range(1000):
            dta = min(5.0, rate * (k + 0.5))
            k1 = eccm_rhs_vec(yr, 0.45 - 0.04 * (yr[6] - Tn45), dta)
            y2 = yr + 0.5 * k1
            k2 = eccm_rhs_vec(y2, 0.45 - 0.04 * (y2[6] - Tn45), dta)
            y3 = yr + 0.5 * k2
            k3 = eccm_rhs_vec(y3, 0.45 - 0.04 * (y3[6] - Tn45), dta)
            y4 = yr + k3
            k4 = eccm_rhs_vec(y4, 0.45 - 0.04 * (y4[6] - Tn45), dta)
            yr = yr + (k1 + 2.0 * k2 + 2.0 * k3 + k4) / 6.0
        q_fig6.append(float(eccm_qN_Mov(yr)[0]))
    assert q_fig6[0] > 9.0 and q_fig6[1] < 1.0

    print(f"  3A. E-CCM Saddle-Nodes: E_A^1(0C)={ea_sn0:.5f} Sv, E_A^1(+5C)={ea_sn5:.5f} Sv (pub: 0.486, 0.342 Sv)")
    print(f"      Theorem 3a Competition Law: lambda_T={lambda_T:.5f} Sv/K, alpha_n={alpha_n_obs:.4f} => gamma_crit={gamma_crit_obs:.4f} Sv/K")
    print(f"      arXiv:2602.09964 Fig. 6 check (bar_E_A=0.45, gamma=0.04): +0.01 K/yr -> {q_fig6[0]:.2f} Sv (ON); +0.05 K/yr -> {q_fig6[1]:.2f} Sv (R-tipped)")

    # 3B. Theorem 3b — Triple observational margin convergence
    c1_e, c2_e, g1_e, n1_e, S0_e, eff_e = 0.52, 20.0, 0.032, 0.025, 35.0, 0.86
    def FHc_eq15(Psi0, FovS0):
        num = Psi0**2 + c2_e * (1.0 - c1_e) * S0_e * FovS0 + (n1_e + g1_e) * S0_e * Psi0
        fh = (num / (2.0 * Psi0)) ** 2 / (c2_e * (1.0 - c1_e) * S0_e) / eff_e
        dfh = (num / (2.0 * Psi0**2)) / eff_e
        return fh, dfh

    fhc_cesm, _ = FHc_eq15(16.0, +0.22)
    fhc_obs, dfh_obs = FHc_eq15(16.9, -0.15)
    assert abs(fhc_cesm - 0.4425) < 0.002 and abs(fhc_obs - 0.2191) < 0.002

    WOOD_T1 = {
        "DePreSys_1999_2008": dict(VN=4.854e16, VT=7.583e16, VS=17.247e16, VIP=38.856e16, VB=73.55e16, AN=0.194, AT=0.608, AS=-0.282, AIP=-0.519, FN=0.531, FS=0.849, FT=-0.743, FIP=-0.637, TS=4.385, T0=2.12, mu=2.7e-8, lam=3.53e7, KN=17.07, KS=3.546, KIP=192.649, eta=19.689, gam=0.33),
        "FAMOUS_B_1xCO2":     dict(VN=3.261e16, VT=7.777e16, VS=8.897e16,  VIP=22.02e16,  VB=86.49e16, AN=0.070, AT=0.752, AS=-0.257, AIP=-0.565, FN=0.384, FS=1.078, FT=-0.723, FIP=-0.739, TS=4.773, T0=2.65, mu=5.5e-8, lam=2.79e7, KN=5.456, KS=5.447, KIP=96.817,  eta=74.492, gam=0.39),
        "FAMOUS_B_2xCO2":     dict(VN=3.683e16, VT=5.418e16, VS=6.097e16,  VIP=14.86e16,  VB=99.25e16, AN=0.131, AT=0.696, AS=-0.263, AIP=-0.564, FN=0.486, FS=1.265, FT=-0.997, FIP=-0.754, TS=7.919, T0=3.87, mu=22.0e-8,lam=1.62e7, KN=1.762, KS=1.872, KIP=99.977,  eta=33.264, gam=0.36),
        "HadGEM2_1xCO2":      dict(VN=3.557e16, VT=8.908e16, VS=10.330e16, VIP=19.219e16, VB=90.23e16, AN=0.117, AT=0.703, AS=-0.303, AIP=-0.517, FN=0.453, FS=0.901, FT=-0.798, FIP=-0.556, TS=6.456, T0=2.71, mu=1.4e-8, lam=2.17e7, KN=5.601, KS=7.169, KIP=459.095, eta=3.758,  gam=0.85),
        "HadGEM2_2xCO2":      dict(VN=5.259e16, VT=7.400e16, VS=9.336e16,  VIP=19.220e16, VB=89.90e16, AN=0.285, AT=0.522, AS=-0.299, AIP=-0.508, FN=0.496, FS=1.021, FT=-0.921, FIP=-0.596, TS=7.424, T0=3.29, mu=16.0e-8,lam=1.66e7, KN=15.890,KS=6.828, KIP=1029.641,eta=9.871,  gam=0.73),
        "HadGEM2_4xCO2":      dict(VN=5.257e16, VT=7.454e16, VS=9.462e16,  VIP=19.155e16, VB=90.78e16, AN=0.197, AT=0.620, AS=-0.326, AIP=-0.491, FN=0.577, FS=1.114, FT=-1.099, FIP=-0.592, TS=8.710, T0=3.70, mu=28.0e-8,lam=1.28e7, KN=20.954,KS=8.384, KIP=477.332, eta=6.773,  gam=0.39),
    }

    def wood_rhs(S, p, H=0.0):
        SN, ST, SS, SIP = S
        Vtot = p["VN"] + p["VT"] + p["VS"] + p["VIP"] + p["VB"]
        SB = (35.0 * Vtot - p["VN"] * SN - p["VT"] * ST - p["VS"] * SS - p["VIP"] * SIP) / p["VB"]
        q = (p["lam"] * (0.12 * (p["TS"] - p["T0"]) + 0.79 * (SN - SS)) / (1.0 + p["lam"] * 0.12 * p["mu"])) / 1.0e6
        FN, FT, FS, FIP = p["FN"] + H * p["AN"], p["FT"] + H * p["AT"], p["FS"] + H * p["AS"], p["FIP"] + H * p["AIP"]
        g = p["gam"]
        if q >= 0.0:
            dN = q * (ST - SN) + p["KN"] * (ST - SN) - FN * 35.0
            dT = q * (g * SS + (1.0 - g) * SIP - ST) + p["KS"] * (SS - ST) + p["KN"] * (SN - ST) - FT * 35.0
            dS = g * q * (SB - SS) + p["KIP"] * (SIP - SS) + p["KS"] * (ST - SS) + p["eta"] * (SB - SS) - FS * 35.0
            dIP = (1.0 - g) * q * (SB - SIP) + p["KIP"] * (SS - SIP) - FIP * 35.0
        else:
            aq = abs(q)
            dN = aq * (SB - SN) + p["KN"] * (ST - SN) - FN * 35.0
            dT = aq * (SN - ST) + p["KS"] * (SS - ST) + p["KN"] * (SN - ST) - FT * 35.0
            dS = g * aq * (ST - SS) + p["KIP"] * (SIP - SS) + p["KS"] * (ST - SS) + p["eta"] * (SB - SS) - FS * 35.0
            dIP = (1.0 - g) * aq * (ST - SIP) + p["KIP"] * (SS - SIP) - FIP * 35.0
        fac = 1.0e6 * SEC_YR
        return fac * np.array([dN / p["VN"], dT / p["VT"], dS / p["VS"], dIP / p["VIP"]]), q

    def wood_sn(p):
        sc = root(lambda s: wood_rhs(s, p, 0.0)[0], np.array([35.0, 35.5, 34.4, 34.8]), method="hybr", tol=1e-12).x
        q0 = wood_rhs(sc, p, 0.0)[1]
        H, st = 0.0, 0.05
        s_init = sc.copy()
        while st > 1e-5:
            sol = root(lambda s: wood_rhs(s, p, H + st)[0], sc, method="hybr", tol=1e-11)
            if sol.success and np.max(np.abs(wood_rhs(sol.x, p, H + st)[0])) < 1e-7 and wood_rhs(sol.x, p, H + st)[1] > 0.5:
                H += st
                sc = sol.x
            else:
                st *= 0.5
        return q0, H, s_init

    wood_res = {k: wood_sn(v) for k, v in WOOD_T1.items()}
    q0_dep, hsn_dep, s0_dep = wood_res["DePreSys_1999_2008"]
    assert abs(hsn_dep - 0.2098) < 0.002 and abs(dist_sn_eccm - 0.2552) < 0.002
    print("  3B. Theorem 3b — Triple Observational Margin Convergence (F_ovS=-0.15 Sv, Psi=16.9 Sv):")
    print(f"      Wood (2019) DePreSys 1999-2008 5-box:       H_usn = {hsn_dep:.4f} Sv (q0 = {q0_dep:.2f} Sv)")
    print(f"      van Westen et al. (2025 ESD Eq. 15):        F_H^c = {fhc_obs:.4f} Sv (CESM PI: {fhc_cesm:.4f} Sv; dF_H^c/dF_ovS = {dfh_obs:.3f})")
    print(f"      E-CCM 5-box direct M_ov=-0.15 Sv calib:     dE_A^c= {dist_sn_eccm:.4f} Sv (q_N = {qN_obs_eccm:.2f} Sv)")
    print(f"      Equilibrium CO2 stabilization in Wood AOGCMs: FAMOUS_B {wood_res['FAMOUS_B_1xCO2'][1]:.3f}->{wood_res['FAMOUS_B_2xCO2'][1]:.3f} Sv; HadGEM2 {wood_res['HadGEM2_1xCO2'][1]:.3f}->{wood_res['HadGEM2_2xCO2'][1]:.3f}->{wood_res['HadGEM2_4xCO2'][1]:.3f} Sv")

    # 3C. Vectorized E-CCM B-, R-, and N-tipping commitment onset ensembles (<2100)
    ssp_gmt_2100 = {
        "SSP1-2.6": (1.6, 0.9, 2.4),
        "SSP2-4.5": (2.8, 1.8, 4.1),
        "SSP3-7.0": (4.4, 3.0, 6.5),
        "SSP5-8.5": (5.8, 3.8, 8.6),
    }
    ssp_shape = {
        "SSP1-2.6": (0.95, 1.05),
        "SSP2-4.5": (0.50, 0.82),
        "SSP3-7.0": (0.36, 0.68),
        "SSP5-8.5": (0.30, 0.64),
    }

    def run_eccm_ens(ssp, N_ens=1500, calib="direct_Mov", gamma_mode="mix", use_gris=True, sigma_E=0.10, seed=42):
        rng_e = np.random.default_rng(seed)
        f_min = -0.355 if calib == "direct_Mov" else -0.210
        fovs = []
        while len(fovs) < N_ens:
            cand = rng_e.normal(-0.15, 0.09, N_ens * 2)
            cand = cand[(cand > f_min) & (cand < 0.055)]
            fovs.extend(cand.tolist())
        fov = np.array(fovs[:N_ens])
        if calib == "direct_Mov":
            bar_ea = mov_to_ea(-fov)
        else:
            dist_sn = np.clip(0.075 + (fov + 0.15) / 0.84, 0.012, 0.480)
            bar_ea = np.clip(0.4861 - dist_sn, 0.005, 0.474)
        Y0 = ea_to_y(bar_ea).T
        T_n_ref = Y0[6].copy()
        gm, gl, gh = ssp_gmt_2100[ssp]
        zg = rng_e.normal(0.0, 1.0, N_ens)
        gmt2100 = np.maximum(0.5, gm + np.where(zg >= 0, (gh - gm) / 1.645 * zg, (gm - gl) / 1.645 * zg))
        c_pol = rng_e.uniform(1.0, 1.2, N_ens)
        fl, fh = GrIS_Sv[ssp]
        fgris = rng_e.uniform(fl, fh, N_ens) if use_gris else np.zeros(N_ens)
        gam = np.zeros(N_ens) if gamma_mode == "zero" else rng_e.uniform(0.0, 0.069, N_ens)

        dt_e = 1.0
        t_arr = np.arange(1950.0, 2100.0 + 1e-9, dt_e)
        f50, f75 = ssp_shape[ssp]
        tk = np.array([1850.0, 1950.0, 2000.0, 2020.0, 2050.0, 2075.0, 2100.0])
        Th = PchipInterpolator(tk, [0.0, 0.2, 0.7, 1.15, 1.15, 1.15, 1.15])(t_arr)
        Tf = PchipInterpolator(tk, [0.0, 0.0, 0.0, 0.0, f50, f75, 1.0])(t_arr)
        Gf = PchipInterpolator(tk, [0.0, 0.0, 0.0, 0.05, 0.25, 0.60, 1.0])(t_arr)

        def rk4_step(Ys, ea_b, dta0, dtam, dta1, fg0, fgm, fg1, ns_val, dt_s):
            k1 = eccm_rhs_vec(Ys, ea_b - gam * (Ys[6] - T_n_ref) + fg0 + ns_val, dta0)
            Y2 = Ys + 0.5 * dt_s * k1
            k2 = eccm_rhs_vec(Y2, ea_b - gam * (Y2[6] - T_n_ref) + fgm + ns_val, dtam)
            Y3 = Ys + 0.5 * dt_s * k2
            k3 = eccm_rhs_vec(Y3, ea_b - gam * (Y3[6] - T_n_ref) + fgm + ns_val, dtam)
            Y4 = Ys + dt_s * k3
            k4 = eccm_rhs_vec(Y4, ea_b - gam * (Y4[6] - T_n_ref) + fg1 + ns_val, dta1)
            return Ys + (dt_s / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)

        Y = Y0.copy()
        Yd = Y0.copy()
        for k in range(len(t_arr) - 1):
            d0 = c_pol * (Th[k] + Tf[k] * (gmt2100 - 1.15))
            d1 = c_pol * (Th[k + 1] + Tf[k + 1] * (gmt2100 - 1.15))
            dm = 0.5 * (d0 + d1)
            g0, g1 = Gf[k] * fgris, Gf[k + 1] * fgris
            gm_v = 0.5 * (g0 + g1)
            ns = rng_e.normal(0.0, sigma_E / np.sqrt(dt_e), N_ens) if sigma_E > 0.0 else 0.0
            Y = rk4_step(Y, bar_ea, d0, dm, d1, g0, gm_v, g1, ns, dt_e)
            if sigma_E > 0.0:
                Yd = rk4_step(Yd, bar_ea, d0, dm, d1, g0, gm_v, g1, 0.0, dt_e)
        if sigma_E == 0.0:
            Yd = Y.copy()

        dTa21, fG21 = c_pol * gmt2100, fgris
        def relax(Yin, n_yr=300):
            Yr = Yin.copy()
            for _ in range(n_yr // 2):
                Yr = rk4_step(Yr, bar_ea, dTa21, dTa21, dTa21, fG21, fG21, fG21, 0.0, 2.0)
            return eccm_qN_Mov(Yr)[0]

        q_fin = relax(Y, 300)
        q_dfin = relax(Yd, 300) if sigma_E > 0.0 else q_fin

        Ys = Y0.copy()
        for k in range(200):
            f0, f1 = k / 200.0, (k + 1) / 200.0
            fm = 0.5 * (f0 + f1)
            Ys = rk4_step(Ys, bar_ea, f0 * dTa21, fm * dTa21, f1 * dTa21, f0 * fG21, fm * fG21, f1 * fG21, 0.0, 2.0)
        q_sfin = relax(Ys, 240)

        comm = q_fin < 2.0
        comm_d = q_dfin < 2.0
        b_tip = q_sfin < 2.0
        r_tip = comm_d & (~b_tip)
        n_tip = comm & (~comm_d)
        return float(np.mean(comm)), float(np.mean(b_tip)), float(np.mean(r_tip)), float(np.mean(n_tip))

    print("  3C. Observation-Constrained E-CCM Commitment Onset Probabilities (<2100, N=1500):")
    eccm_summary = {}
    for calib, gmode, gris, sig, tag in [
        ("direct_Mov",   "mix",  False, 0.10, "direct_Mov | gam~U[0,0.069], RAPID noise, no GrIS"),
        ("direct_Mov",   "mix",  True,  0.10, "direct_Mov | gam~U[0,0.069], RAPID noise, +GrIS"),
        ("direct_Mov",   "zero", True,  0.00, "direct_Mov | gam=0 (upper B/R bound), +GrIS"),
        ("cesm_aligned", "mix",  True,  0.10, "cesm_align | gam~U[0,0.069], RAPID noise, +GrIS"),
        ("cesm_aligned", "zero", True,  0.00, "cesm_align | gam=0 (upper B/R bound), +GrIS"),
    ]:
        print(f"    [{tag}]")
        row = {}
        for ssp in ["SSP1-2.6", "SSP2-4.5", "SSP3-7.0", "SSP5-8.5"]:
            pt, pb, pr, pn = run_eccm_ens(ssp, 1500, calib, gmode, gris, sig, seed=42)
            row[ssp] = (pt, pb, pr, pn)
            print(f"      {ssp}: Total={100*pt:5.1f}%  (B={100*pb:5.1f}%, R={100*pr:4.1f}%, N={100*pn:4.1f}%)")
        eccm_summary[(calib, gmode, gris)] = row
        pts = [row[s][0] for s in ["SSP1-2.6", "SSP2-4.5", "SSP3-7.0", "SSP5-8.5"]]
        assert all(pts[i] <= pts[i + 1] + 0.015 for i in range(3))

    assert eccm_summary[("direct_Mov", "mix", True)]["SSP5-8.5"][0] > eccm_summary[("direct_Mov", "mix", False)]["SSP5-8.5"][0] + 0.05

    # 3D. Wood (2019) DePreSys + Chapman (2024) RAPID-scaled freshwater-only lower bound
    p_dep = WOOD_T1["DePreSys_1999_2008"]
    B_chap_rapid = {
        "HadGEM3MM x RAPID": np.array([[0.1263e-2, 0.0], [-0.0869e-2, 0.1088e-2]]) * np.sqrt(3.0 / 0.71),
        "CanESM5 x RAPID":   np.array([[0.3860e-2, 0.0], [-0.1579e-2, 0.2792e-2]]) * np.sqrt(3.0 / 0.71),
        "MPI x RAPID":       np.array([[0.8686e-2, 0.0], [-0.0443e-2, 0.3543e-2]]) * np.sqrt(3.0 / 0.71),
    }
    rng_w = np.random.default_rng(77)
    print("  3D. Wood (2019) DePreSys + Chapman (2024) RAPID-Scaled Noise (Freshwater-Only Lower Bound):")
    Vtot_d = p_dep["VN"] + p_dep["VT"] + p_dep["VS"] + p_dep["VIP"] + p_dep["VB"]
    fac_w = 1.0e6 * SEC_YR
    for b_lbl, Bs in B_chap_rapid.items():
        N_m = 1000
        S_st = np.tile(s0_dep[:, None], (1, N_m))
        H_test = 0.09
        FN = p_dep["FN"] + H_test * p_dep["AN"]
        FT = p_dep["FT"] + H_test * p_dep["AT"]
        FS = p_dep["FS"] + H_test * p_dep["AS"]
        FIP = p_dep["FIP"] + H_test * p_dep["AIP"]
        g = p_dep["gam"]
        dt_w = 0.5
        for _ in range(200):
            SN, ST, SS, SIP = S_st
            SB = (35.0 * Vtot_d - p_dep["VN"] * SN - p_dep["VT"] * ST - p_dep["VS"] * SS - p_dep["VIP"] * SIP) / p_dep["VB"]
            q = (p_dep["lam"] * (0.12 * (p_dep["TS"] - p_dep["T0"]) + 0.79 * (SN - SS)) / (1.0 + p_dep["lam"] * 0.12 * p_dep["mu"])) / 1.0e6
            pos = q >= 0.0
            aq = np.abs(q)
            dN = np.where(pos, q * (ST - SN), aq * (SB - SN)) + p_dep["KN"] * (ST - SN) - FN * 35.0
            dT = np.where(pos, q * (g * SS + (1.0 - g) * SIP - ST), aq * (SN - ST)) + p_dep["KS"] * (SS - ST) + p_dep["KN"] * (SN - ST) - FT * 35.0
            dS = np.where(pos, g * q * (SB - SS), g * aq * (ST - SS)) + p_dep["KIP"] * (SIP - SS) + p_dep["KS"] * (ST - SS) + p_dep["eta"] * (SB - SS) - FS * 35.0
            dIP = np.where(pos, (1.0 - g) * q * (SB - SIP), (1.0 - g) * aq * (ST - SIP)) + p_dep["KIP"] * (SS - SIP) - FIP * 35.0
            noise_NT = Bs @ rng_w.normal(0.0, np.sqrt(dt_w), (2, N_m))
            S_st[0] += dt_w * fac_w * dN / p_dep["VN"] + noise_NT[0]
            S_st[1] += dt_w * fac_w * dT / p_dep["VT"] + noise_NT[1]
            S_st[2] += dt_w * fac_w * dS / p_dep["VS"]
            S_st[3] += dt_w * fac_w * dIP / p_dep["VIP"]
        q_end = (p_dep["lam"] * (0.12 * (p_dep["TS"] - p_dep["T0"]) + 0.79 * (S_st[0] - S_st[2])) / (1.0 + p_dep["lam"] * 0.12 * p_dep["mu"])) / 1.0e6
        p_fw = float(np.mean(q_end < 5.0))
        assert p_fw < 0.02
        print(f"    {b_lbl:18s} | H_GrIS=0.09 Sv (100 yr): P(q<5 Sv) = {100*p_fw:5.2f}%, SD(q) = {np.std(q_end):.2f} Sv")

    # =========================================================================
    # SECTION 4: THEOREM 4 — ONSET-VS-ARRIVAL INEQUALITY & PLASIM-LSG FULL
    #            [360, 460] PPM SENSITIVITY ANALYSIS (REVISED FOR REQUEST 2)
    # =========================================================================
    print("\n[SECTION 4] Theorem 4: Onset-vs-Arrival Inequality & PlaSim-LSG [360, 460] ppm Sensitivity")
    print("-" * 78)

    co2_ssp = {s: get_co2_fn(s) for s in ["SSP1-2.6", "SSP2-4.5", "SSP4-6.0", "SSP5-8.5"]}
    p1_c, p2_c, p3_c = 4.10e-5, 0.205, 0.955  # Cini et al. (2026) Table 1 SSP5-8.5 (<2100, <2150, <2200)
    z2_c, z3_c = norm.ppf(p2_c), norm.ppf(p3_c)
    w2_c, w3_c = np.log(-np.log(1.0 - p2_c)), np.log(-np.log(1.0 - p3_c))

    # 4A. Model-free centennial delay ratios directly from Cini et al. (2026) Table 1
    tau_500 = -150.0 / np.log(1.0 - 0.013)
    tau_600 = -150.0 / np.log(1.0 - 0.075)
    t_500_585 = float(brentq(lambda t: float(co2_ssp["SSP5-8.5"](t)) - 500.0, 2020.0, 2060.0))
    ratio_460 = 0.0369 / p1_c
    ratio_245 = 0.022 / p1_c
    ratio_c500 = 0.013 / p1_c
    print("  4A. Model-Free Direct Delay Evidence in Cini et al. (2026) Table 1:")
    print(f"    Constant-CO2 ghost escape times (150-yr TAMS): 500 ppm (1.3%) -> {tau_500:.0f} yr; 600 ppm (7.5%) -> {tau_600:.0f} yr")
    print(f"    SSP5-8.5 (<2100): CO2(2100)=1135.2 ppm (exceeds 500 ppm in {t_500_585:.1f}), P_TAMS = 4.10e-05")
    print(f"    SSP4-6.0 (<2200): CO2(2200)= 783.9 ppm (-351.3 ppm lower), P_TAMS = 3.69e-02 ({ratio_460:.0f}x higher)")
    print(f"    SSP2-4.5 (<2200): CO2(2200)= 643.1 ppm (-492.1 ppm lower), P_TAMS = 2.20e-02 ({ratio_245:.0f}x higher)")
    print(f"    Const 500 ppm (150 yr):                                     P_TAMS = 1.30e-02 ({ratio_c500:.0f}x higher)")

    # 4B. Full [360, 460] ppm crisis-bracket sensitivity across 4 parametric lag families
    print("  4B. Full [360, 460] ppm Crisis-Bracket Sensitivity (2-pt fit to SSP5-8.5 2150=20.5%, 2200=95.5%):")
    print("    CO2_c | t_c(585) | t_c(460) | t_c(245) | Med_LN | P_LN(<2100) [vs Cini] | P_Gam(<2100) [vs Cini] | P_Norm(<2100) | P_Weib(<2100)")
    p_ln_list, p_gam_list, p_wb_list = [], [], []
    for co2c in [360.0, 380.0, 400.0, 420.0, 440.0, 460.0]:
        tc5 = float(brentq(lambda t: float(co2_ssp["SSP5-8.5"](t)) - co2c, 1980.0, 2060.0))
        tc4 = float(brentq(lambda t: float(co2_ssp["SSP4-6.0"](t)) - co2c, 1980.0, 2060.0))
        tc2 = float(brentq(lambda t: float(co2_ssp["SSP2-4.5"](t)) - co2c, 1980.0, 2060.0))
        dt1, dt2, dt3 = 2100.0 - tc5, 2150.0 - tc5, 2200.0 - tc5
        # Lognormal
        s_ln = (np.log(dt3) - np.log(dt2)) / (z3_c - z2_c)
        mu_ln = np.log(dt2) - s_ln * z2_c
        med_ln = float(np.exp(mu_ln))
        p_ln = float(norm.cdf((np.log(dt1) - mu_ln) / s_ln))
        # Gamma
        a_g = brentq(lambda a: gamma_dist.ppf(p3_c, a) / gamma_dist.ppf(p2_c, a) - dt3 / dt2, 1.0, 500.0)
        sc_g = dt2 / gamma_dist.ppf(p2_c, a_g)
        p_gam = float(gamma_dist.cdf(dt1, a_g, scale=sc_g))
        # Gaussian (t_c-independent arrival time distribution!)
        sig_n = (dt3 - dt2) / (z3_c - z2_c)
        mu_n = dt2 - sig_n * z2_c
        p_norm = float(norm.cdf((dt1 - mu_n) / sig_n))
        # Weibull
        k_w = (w3_c - w2_c) / (np.log(dt3) - np.log(dt2))
        lam_w = dt2 / ((-np.log(1.0 - p2_c)) ** (1.0 / k_w))
        p_wb = float(1.0 - np.exp(-((dt1 / lam_w) ** k_w)))
        p_ln_list.append(p_ln)
        p_gam_list.append(p_gam)
        p_wb_list.append(p_wb)
        print(
            f"    {co2c:5.0f} | {tc5:8.1f} | {tc4:8.1f} | {tc2:8.1f} | {med_ln:6.1f} | "
            f"{p_ln:11.2e} ({p1_c/p_ln:4.1f}x lo) | {p_gam:12.2e} ({p1_c/p_gam:3.1f}x lo) | "
            f"{p_norm:13.2e} | {p_wb:13.2e}"
        )
    tc126_460 = float(brentq(lambda t: float(co2_ssp["SSP1-2.6"](t)) - 460.0, 2025.0, 2060.0))
    print(f"    SSP1-2.6 crosses [360, 460] ppm in [1994.4, {tc126_460:.1f}] (brief peak 471.0 ppm in 2075, 445.6 ppm in 2100)")
    assert max(p_ln_list) < p1_c / 5.0 and min(p_ln_list) < p1_c / 35.0
    assert min(p_wb_list) > 90.0 * p1_c

    # 4C. Quasi-steady power-law crisis hazard h(C) = A*(C - C_c)^gamma matched to 500 & 600 ppm
    h500 = -np.log(1.0 - 0.013) / 150.0
    h600 = -np.log(1.0 - 0.075) / 150.0
    t_haz = np.linspace(1994.0, 2200.0, 2061)
    dt_haz = t_haz[1] - t_haz[0]
    c5_h = co2_ssp["SSP5-8.5"](t_haz)
    c4_h = co2_ssp["SSP4-6.0"](t_haz)
    c2_h = co2_ssp["SSP2-4.5"](t_haz)
    print("  4C. Quasi-Steady Crisis Hazard h(C)=A*(C-C_c)^gamma Matched to Const 500 & 600 ppm (Zero Transit Lag):")
    for cc in [360.0, 400.0, 430.0, 460.0]:
        gam_h = np.log(h600 / h500) / np.log((600.0 - cc) / (500.0 - cc))
        A_h = h500 / ((500.0 - cc) ** gam_h)
        def p_qs(c_arr, yr):
            m = t_haz <= yr
            return float(1.0 - np.exp(-np.sum(A_h * (np.maximum(0.0, c_arr[m] - cc) ** gam_h)) * dt_haz))
        p5_2100, p5_2150, p5_2200 = p_qs(c5_h, 2100.0), p_qs(c5_h, 2150.0), p_qs(c5_h, 2200.0)
        p4_2200, p2_2200 = p_qs(c4_h, 2200.0), p_qs(c2_h, 2200.0)
        assert p5_2100 > 0.10  # >2500x above Cini's 4.10e-5, proving transit lag is essential
        print(
            f"    C_c={cc:3.0f} ppm (gamma={gam_h:.2f}): SSP5-8.5 P(<2100)={100*p5_2100:5.1f}% ({p5_2100/p1_c:5.0f}x Cini), "
            f"P(<2150)={100*p5_2150:5.1f}%, P(<2200)={100*p5_2200:5.1f}% | SSP4-6.0(<2200)={100*p4_2200:4.1f}%, SSP2-4.5(<2200)={100*p2_2200:4.1f}%"
        )

    # =========================================================================
    # SECTION 5: UNIFIED OBSERVATION-CONSTRAINED SYNTHESIS SUMMARY
    # =========================================================================
    print("\n[SECTION 5] Unified Observation-Constrained SSP Synthesis (<2100)")
    print("-" * 78)
    print(f"  {'SSP':9s} | {'E-CCM B+R+N (+GrIS)':22s} | {'CMIP6 B_surf (+GrIS)':22s} | {'Combined Physics Range':22s}")
    print("  " + "-" * 84)
    for ssp in ["SSP1-2.6", "SSP2-4.5", "SSP3-7.0", "SSP5-8.5"]:
        e_lo = eccm_summary[("direct_Mov", "mix", True)][ssp][0]
        e_hi = eccm_summary[("cesm_aligned", "zero", True)][ssp][0]
        c_lo = cmip6_probs[ssp][1]
        c_hi = cmip6_probs[ssp][3]
        env_lo = min(e_lo, c_lo)
        env_hi = max(e_hi, c_hi)
        print(
            f"  {ssp:9s} | {100*e_lo:5.1f}% - {100*e_hi:5.1f}%       | "
            f"{100*c_lo:5.1f}% - {100*c_hi:5.1f}%       | "
            f"{100*env_lo:5.1f}% - {100*env_hi:5.1f}%"
        )

    elapsed = time.time() - t0_wall
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY. Runtime: {elapsed:.2f} s")
    print("=" * 78)


if __name__ == "__main__":
    main()
