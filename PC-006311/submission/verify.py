#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-006311:
  "Probability that Atlantic overturning starts to collapse before 2100"

Self-contained (Python 3 standard library + numpy + scipy only; zero network,
zero external file reads). Reproduces every theorem, statistical audit,
leave-one-model-out cross-validation, dynamical bifurcation/rate-tipping
threshold, and observation-constrained SSP probability interval in SOLUTION.md.
"""
import time
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.linalg import solve_banded
from scipy.optimize import brentq, minimize, root
from scipy.stats import chi2, linregress, norm, t as student_t


def main():
    t0_wall = time.time()
    print("=" * 78)
    print("PC-006311 VERIFICATION SUITE")
    print("=" * 78)

    # =========================================================================
    # SECTION 1: THEOREMS 1 & 2 — EXACT MATHEMATICAL AUDIT OF DITLEVSEN ET AL.
    #            (2026, Research Square rs-9180655)
    # =========================================================================
    print("\n[SECTION 1] Theorems 1 & 2: Ditlevsen et al. (2026, rs-9180655) Audit")
    print("-" * 78)

    # Published Table 1 MLE parameters (rs-9180655, manuscript p. 6)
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

    # 1A. Chang-Cooper Forward Fokker-Planck over 1870-2025 for EXACT non-Gaussian
    #     moments (Gram matrix G_fp) and exact Girsanov KL divergence (Theorem 2).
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

    u_1870 = float(np.log(co2_hist_fn(1870.0) / CO2_ref))
    lam_1870 = lam0_hat * (1.0 - u_1870 / lb0)
    mu_1870 = m_hat + np.sqrt(abs(lam_1870) / A_hat)
    al_1870 = 2.0 * np.sqrt(A_hat * abs(lam_1870))
    p_cur = norm.pdf(x_grid, loc=mu_1870, scale=np.sqrt(sig2_hat / (2.0 * al_1870)))
    p_cur /= float(np.sum(p_cur) * dx_fp)

    dt_hist = 0.25
    n_hist_fp = int(round((2025.0 - 1870.0) / dt_hist))
    G_fp = np.zeros((4, 4))
    G_gauss = np.zeros((4, 4))
    dkl_unshift = 0.0
    dkl_meanm = 0.0
    dkl_cubic = 0.0
    c3_mono = 1.0e-4  # strictly positive globally stabilizing cubic term

    for step in range(n_hist_fp):
        t_mid = 1870.0 + (step + 0.5) * dt_hist
        u = float(np.log(co2_hist_fn(t_mid) / CO2_ref))
        lam = lam0_hat * (1.0 - u / lb0)
        r = np.sqrt(abs(lam) / A_hat)
        mu_t = m_hat + r
        al_t = 2.0 * np.sqrt(A_hat * abs(lam))
        v_t = sig2_hat / (2.0 * al_t)

        p_cur = fp_step(p_cur, x_grid, dx_fp, dt_hist, A_hat, m_hat, lam, D_diff)
        mass_cur = float(np.sum(p_cur) * dx_fp)
        p_norm = p_cur / mass_cur

        eps = x_grid - mu_t
        E_eps2 = float(np.sum(p_norm * eps**2) * dx_fp)
        dkl_unshift += (0.5 / sig2_hat) * float(np.sum(p_norm * (A_hat * eps**2) ** 2) * dx_fp) * dt_hist
        dkl_meanm += (0.5 / sig2_hat) * float(np.sum(p_norm * (A_hat * (eps**2 - E_eps2)) ** 2) * dx_fp) * dt_hist
        dkl_cubic += (0.5 / sig2_hat) * float(
            np.sum(p_norm * (-A_hat * (eps**2 - E_eps2) + c3_mono * eps**3) ** 2) * dx_fp
        ) * dt_hist

        Z = x_grid - m_hat
        EZ1 = float(np.sum(p_norm * Z) * dx_fp)
        EZ2 = float(np.sum(p_norm * Z**2) * dx_fp)
        EZ3 = float(np.sum(p_norm * Z**3) * dx_fp)
        EZ4 = float(np.sum(p_norm * Z**4) * dx_fp)
        G_fp += np.array([
            [EZ4, EZ3, EZ2, u * EZ2],
            [EZ3, EZ2, EZ1, u * EZ1],
            [EZ2, EZ1, 1.0, u],
            [u * EZ2, u * EZ1, u, u * u],
        ]) * dt_hist / sig2_hat

        g2 = r**2 + v_t
        g3 = r**3 + 3.0 * r * v_t
        g4 = r**4 + 6.0 * (r**2) * v_t + 3.0 * (v_t**2)
        G_gauss += np.array([
            [g4, g3, g2, u * g2],
            [g3, g2, r, u * r],
            [g2, r, 1.0, u],
            [u * g2, u * r, u, u * u],
        ]) * dt_hist / sig2_hat

    assert mass_cur > 0.99999, f"Unexpected historical tipping mass: {1.0 - mass_cur}"

    # Verify exact algebraic bijection Jacobian: c = (-A, 2*A*dm, -A*dm^2 - lam0, lam0/ln(beta))
    # at dm = 0 -> J = d(c)/d(beta, A, m, lam0)
    J_bi = np.array([
        [0.0, -1.0, 0.0, 0.0],
        [0.0, 0.0, 2.0 * A_hat, 0.0],
        [0.0, 0.0, 0.0, -1.0],
        [-lam0_hat / (beta_hat * lb0**2), 0.0, 0.0, 1.0 / lb0],
    ])
    I_fp_theta = J_bi.T @ G_fp @ J_bi
    I_gauss_theta = J_bi.T @ G_gauss @ J_bi
    cov_fp_theta = np.linalg.inv(I_fp_theta)
    cov_gauss_theta = np.linalg.inv(I_gauss_theta)
    se_slice_fp = 1.0 / np.sqrt(np.diag(I_fp_theta))
    se_joint_fp = np.sqrt(np.diag(cov_fp_theta))
    vif_fp = np.diag(I_fp_theta) * np.diag(cov_fp_theta)
    vif_gauss = np.diag(I_gauss_theta) * np.diag(cov_gauss_theta)

    # Verify discrete monthly Strang-splitting Fisher information (Eq. 16 of rs-9180655)
    dt_m = 1.0 / 12.0
    t_m = np.arange(1870.0, 2025.0 + 1e-9, dt_m)
    u_m = np.log(co2_hist_fn(t_m) / CO2_ref)

    def strang_nll_vec(theta, y_arr):
        b_p, A_p, m_p, l0_p, s2_p = theta
        lb_p = np.log(b_p)
        lam_a = l0_p * (1.0 - u_m[:-1] / lb_p)
        al_a = 2.0 * np.sqrt(A_p * np.abs(lam_a))
        mu_a = m_p + np.sqrt(np.abs(lam_a) / A_p)
        h = 0.5 * dt_m
        y0, y1 = y_arr[:-1], y_arr[1:]
        d0 = A_p * h * (y0 - mu_a) + 1.0
        d1 = -A_p * h * (y1 - mu_a) + 1.0
        phi0 = (mu_a * A_p * h * (y0 - mu_a) + y0) / d0
        inv1 = (-mu_a * A_p * h * (y1 - mu_a) + y1) / d1
        eadt = np.exp(-al_a * dt_m)
        om = (s2_p / (2.0 * al_a)) * (1.0 - np.exp(-2.0 * al_a * dt_m))
        Z_a = inv1 - eadt * phi0 - mu_a * (1.0 - eadt)
        return 0.5 * np.log(om) + 0.5 * (Z_a**2 / om) + 2.0 * np.log(d1)

    # Exact Bartlett outer-product-of-gradients (OPG) Fisher info: E[sum_t g_t g_t^T]
    rng_st = np.random.default_rng(42)
    theta_mle = np.array([beta_hat, A_hat, m_hat, lam0_hat, sig2_hat])
    eps_sc = np.array([1e-6, 1e-7, 1e-6, 1e-6, 1e-6])
    I_opg = np.zeros((5, 5))
    n_fi_paths = 200
    h_half = 0.5 * dt_m
    lam_sim = lam0_hat * (1.0 - u_m[:-1] / lb0)
    al_sim = 2.0 * np.sqrt(A_hat * np.abs(lam_sim))
    mu_sim = m_hat + np.sqrt(np.abs(lam_sim) / A_hat)
    eadt_sim = np.exp(-al_sim * dt_m)
    sd_sim = np.sqrt((sig2_hat / (2.0 * al_sim)) * (1.0 - np.exp(-2.0 * al_sim * dt_m)))
    for _ in range(n_fi_paths):
        y_s = np.empty(len(u_m))
        y_s[0] = mu_sim[0] + rng_st.normal(0.0, np.sqrt(sig2_hat / (2.0 * al_sim[0])))
        z_n = rng_st.normal(0.0, 1.0, len(u_m) - 1)
        for i in range(len(u_m) - 1):
            p0 = (mu_sim[i] * A_hat * h_half * (y_s[i] - mu_sim[i]) + y_s[i]) / (A_hat * h_half * (y_s[i] - mu_sim[i]) + 1.0)
            p1 = eadt_sim[i] * p0 + mu_sim[i] * (1.0 - eadt_sim[i]) + sd_sim[i] * z_n[i]
            y_s[i + 1] = (mu_sim[i] * A_hat * h_half * (p1 - mu_sim[i]) + p1) / (A_hat * h_half * (p1 - mu_sim[i]) + 1.0)
        G_step = np.empty((len(u_m) - 1, 5))
        for k in range(5):
            ek = np.zeros(5)
            ek[k] = eps_sc[k]
            G_step[:, k] = (strang_nll_vec(theta_mle + ek, y_s) - strang_nll_vec(theta_mle - ek, y_s)) / (2.0 * eps_sc[k])
        I_opg += G_step.T @ G_step
    I_strang = I_opg / n_fi_paths
    cov_strang = np.linalg.inv(I_strang)
    se_slice_st = 1.0 / np.sqrt(np.diag(I_strang))
    se_joint_st = np.sqrt(np.diag(cov_strang))
    vif_st = np.diag(I_strang) * np.diag(cov_strang)

    z66 = np.sqrt(chi2.ppf(0.66, 1))
    z90 = np.sqrt(chi2.ppf(0.90, 1))
    q66 = float(chi2.ppf(0.66, 1))
    q90 = float(chi2.ppf(0.90, 1))

    # Table 1 reported half-widths vs Strang-splitting fixed-nuisance slice Fisher
    t1_hw90 = np.array([(2.85 - 2.33) / 2.0, (0.066 - 0.063) / 2.0, (-19.59 - (-20.08)) / 2.0, (-29.73 - (-31.21)) / 2.0])
    pnames = ["beta", "A", "m", "lam0"]
    print("  1A. Fixed-Nuisance Slice vs Joint Fisher Info (Reproducing Table 1 of rs-9180655):")
    for k, nm in enumerate(pnames):
        st_hw90 = z90 * se_slice_st[k]
        rel_err = abs(st_hw90 - t1_hw90[k]) / t1_hw90[k]
        assert rel_err < 0.05, f"Slice Fisher mismatch on {nm}: {st_hw90} vs {t1_hw90[k]}"
        # Verify < 2% agreement between continuous-time non-Gaussian FP and discrete monthly Strang OPG!
        assert abs(np.sqrt(vif_fp[k]) - np.sqrt(vif_st[k])) / np.sqrt(vif_fp[k]) < 0.02
        print(
            f"    {nm:4s}: Table1 90%-hw={t1_hw90[k]:.4f} vs Strang-slice={st_hw90:.4f} | "
            f"CT-FP sqrt(VIF)={np.sqrt(vif_fp[k]):6.2f}x (VIF={vif_fp[k]:7.1f}) | "
            f"Strang-OPG sqrt(VIF)={np.sqrt(vif_st[k]):6.2f}x (VIF={vif_st[k]:7.1f})"
        )

    cov66_fp = 2.0 * norm.cdf(z66 / np.sqrt(vif_fp[0])) - 1.0
    cov90_fp = 2.0 * norm.cdf(z90 / np.sqrt(vif_fp[0])) - 1.0
    cov66_st = 2.0 * norm.cdf(z66 / np.sqrt(vif_st[0])) - 1.0
    cov90_st = 2.0 * norm.cdf(z90 / np.sqrt(vif_st[0])) - 1.0
    assert vif_fp[0] > 60.0 and vif_st[0] > 60.0
    print(f"    True asymptotic coverage of nominal 66% / 90% slice CI for CO2_c:")
    print(f"      Exact non-Gaussian CT-FP: {100*cov66_fp:.1f}% / {100*cov90_fp:.1f}%")
    print(f"      Discrete monthly Strang:  {100*cov66_st:.1f}% / {100*cov90_st:.1f}%")

    # 1B. Exact nonlinear profile likelihood using G_fp (exact non-Gaussian FP Gram matrix!)
    c_true = np.array([-A_hat, 0.0, -lam0_hat, lam0_hat / lb0])

    def profile_2dkl_fp(co2_c):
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
        return float(res.fun), (co2_c / CO2_ref, A_p, m_p, l0_p)

    # Exact slice 2*D_KL at Table 1 90% bounds
    slice_lo = float(((lam0_hat / np.log(653.4 / CO2_ref) - lam0_hat / lb0) ** 2) * G_fp[3, 3])
    slice_hi = float(((lam0_hat / np.log(798.7 / CO2_ref) - lam0_hat / lb0) ** 2) * G_fp[3, 3])
    prof_at_653, _ = profile_2dkl_fp(653.4)
    prof_at_799, _ = profile_2dkl_fp(798.7)
    # Pure linear OU (c2 = 0, CO2_c -> +infinity) exact limit
    G_ff = G_fp[1:, 1:]
    G_f0 = G_fp[1:, 0]
    dc_free = -np.linalg.solve(G_ff, G_f0 * A_hat)
    dc_lin = np.array([A_hat, dc_free[0], dc_free[1], dc_free[2]])
    two_dkl_ou = float(dc_lin @ G_fp @ dc_lin)
    assert two_dkl_ou < q90, f"Expected linear OU within 90% profile CI: {two_dkl_ou} >= {q90}"

    co2_66_lo = brentq(lambda c: profile_2dkl_fp(c)[0] - q66, 440.0, 714.0)
    co2_66_hi = brentq(lambda c: profile_2dkl_fp(c)[0] - q66, 715.0, 20000.0)
    co2_90_lo = brentq(lambda c: profile_2dkl_fp(c)[0] - q90, 440.0, 714.0)
    _, pars_66_lo = profile_2dkl_fp(co2_66_lo)
    _, pars_66_hi = profile_2dkl_fp(co2_66_hi)
    _, pars_90_lo = profile_2dkl_fp(co2_90_lo)

    print("  1B. Exact Nonlinear Profile-Likelihood Ratio 2*D_KL (Exact Non-Gaussian FP):")
    print(f"    At Table 1 90% slice bounds (653.4 / 798.7 ppm): slice 2*D_KL = {slice_lo:.3f} / {slice_hi:.3f} (chi2_90={q90:.3f})")
    print(f"      True profile 2*D_KL at same bounds: {prof_at_653:.4f} / {prof_at_799:.4f} ({slice_lo/prof_at_653:.0f}x / {slice_hi/prof_at_799:.0f}x smaller!)")
    print(f"    Pure Linear Non-Tipping OU limit (CO2_c -> +inf): 2*D_KL = {two_dkl_ou:.3f} < chi2_90 = {q90:.3f}!")
    print(f"    Valid 66% expected profile CI for CO2_c: [{co2_66_lo:.1f}, {co2_66_hi:.1f}] ppm (Table 1 slice: [677.1, 760.0])")
    print(f"    Valid 90% expected profile CI for CO2_c: [{co2_90_lo:.1f}, +infinity) ppm (Table 1 slice: [653.4, 798.7])")

    # 1C. Theorem 2: Girsanov KL & Bretagnolle-Huber bound vs globally monostable cubic drift
    tv_cubic = np.sqrt(1.0 - np.exp(-dkl_cubic))
    bayes_lb_cubic = 0.5 * (1.0 - tv_cubic)
    assert dkl_cubic < 0.70 and bayes_lb_cubic > 0.15
    print("  1C. Theorem 2 — Girsanov KL vs Globally Monostable Cubic Drift (1870-2025):")
    print(f"    Unshifted (-alpha*eps):            D_KL = {dkl_unshift:.4f} nats (2*D_KL = {2*dkl_unshift:.4f})")
    print(f"    Mean-matched cubic (c3=1e-4 > 0):  D_KL = {dkl_cubic:.4f} nats (2*D_KL = {2*dkl_cubic:.4f} < {q90:.3f})")
    print(f"    Bretagnolle-Huber TV <= {tv_cubic:.4f}  =>  Optimal Bayes error >= {100*bayes_lb_cubic:.1f}%")

    # 1D. Forward Fokker-Planck replication of Table 1 + Profile-Corrected SSP Probabilities
    def tipping_prob_pde(ssp, beta_p, A_p, m_p, lam0_p, dt_p=0.5, nx_p=240):
        co2_f = get_co2_fn(ssp)
        lb_p = np.log(beta_p)
        u0 = float(np.log(co2_f(2025.0) / CO2_ref))
        lam_i = lam0_p * (1.0 - u0 / lb_p)
        if lam_i >= -1e-6:
            return 1.0, 1.0
        mu_i = m_p + np.sqrt(abs(lam_i) / A_p)
        al_i = 2.0 * np.sqrt(A_p * abs(lam_i))
        sd_i = np.sqrt(sig2_hat / (2.0 * al_i))
        xv = np.linspace(m_p - max(15.0, 6.0 * sd_i), mu_i + max(18.0, 8.0 * sd_i), nx_p)
        dxv = xv[1] - xv[0]
        pv = norm.pdf(xv, loc=mu_i, scale=sd_i)
        pv /= float(np.sum(pv) * dxv)
        n_s = int(round((2200.0 - 2025.0) / dt_p))
        p2100 = 0.0
        for st in range(n_s):
            tm = 2025.0 + (st + 0.5) * dt_p
            lam_m = lam0_p * (1.0 - float(np.log(co2_f(tm) / CO2_ref)) / lb_p)
            pv = fp_step(pv, xv, dxv, dt_p, A_p, m_p, lam_m, 0.5 * sig2_hat)
            if abs(2025.0 + (st + 1) * dt_p - 2100.0) < 1e-6:
                p2100 = float(np.clip(1.0 - np.sum(pv) * dxv, 0.0, 1.0))
        return p2100, float(np.clip(1.0 - np.sum(pv) * dxv, 0.0, 1.0))

    print("  1D. Fokker-Planck Replication of Table 1 Slice vs Valid Profile-Likelihood CIs (<2100 | <2200):")
    for ssp in ["SSP1-1.9", "SSP1-2.6", "SSP2-4.5", "SSP3-7.0", "SSP5-8.5"]:
        p1_m, p2_m = tipping_prob_pde(ssp, beta_hat, A_hat, m_hat, lam0_hat)
        p1_sl_lo, p2_sl_lo = tipping_prob_pde(ssp, 798.7 / CO2_ref, A_hat, m_hat, lam0_hat)
        p1_sl_hi, p2_sl_hi = tipping_prob_pde(ssp, 653.4 / CO2_ref, A_hat, m_hat, lam0_hat)
        p1_pr66_lo, _ = tipping_prob_pde(ssp, *pars_66_hi)
        p1_pr66_hi, _ = tipping_prob_pde(ssp, *pars_66_lo)
        p1_pr90_hi, p2_pr90_hi = tipping_prob_pde(ssp, *pars_90_lo)
        if ssp == "SSP2-4.5":
            assert 0.002 < p1_m < 0.008 and 0.11 < p1_sl_hi < 0.15
            assert p1_pr66_hi > 0.99 and p1_pr90_hi > 0.99
        if ssp == "SSP3-7.0":
            assert p1_m > 0.999 and 0.85 < p1_sl_lo < 0.92 and p1_pr66_lo < 1e-4
        print(
            f"    {ssp}: MLE={100*p1_m:5.2f}% | Slice90=[{100*p1_sl_lo:5.2f}%,{100*p1_sl_hi:6.2f}%] | "
            f"Prof66=[{100*p1_pr66_lo:5.2f}%,{100*p1_pr66_hi:6.2f}%] | Prof90=[ 0.00%,{100*p1_pr90_hi:6.2f}%] "
            f"(<2200 MLE={100*p2_m:5.1f}%)"
        )

    # =========================================================================
    # SECTION 2: OBSERVATION-CONSTRAINED HIERARCHICAL BAYESIAN EMERGENT
    #            CONSTRAINT ON 24 CMIP6 MODELS (van Westen et al. 2024/2025)
    #            + PHYSICAL GREENLAND MELTWATER BUOYANCY FORCING
    # =========================================================================
    print("\n[SECTION 2] CMIP6 24-Model B_surf Emergent Constraint + GrIS Meltwater")
    print("-" * 78)

    # Exact Table S1 of van Westen et al. (2024, arXiv:2407.19909)
    # (name, B_hist, FovS_hist, AMOC_hist, yr_245, yr_585, B_3C_585, dB_245, dB_585)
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
    kappa_post = (B3_585 - B0) / (3.0 - 0.7)  # post-2000 slope (B_surf flat pre-2000; dT_2000=0.7 K)

    # Verify Table S1 summary row & published univariate R^2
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

    # Physical GrIS meltwater surface buoyancy factor (arXiv:2407.19909 Eq. 645 / JGR 2025 Eq. 5)
    # B_surf^S = beta * g * S_surf * Q_fresh, Q_fresh = f_NA * F_GrIS * 1e6 * sec_yr / A_NA
    c_buoy_Sv = 8.0e-4 * 9.8 * 35.0 * 1.0e6 * (365.25 * 86400.0) / 8.5e12  # 1.019 J/kg per Sv
    # Verify CESM hosing calibration (arXiv:2407.19909 line 256: 0.45 Sv over 20-50N -> ~30% in 40-60N -> 0.132 J/kg)
    assert abs(0.135 * c_buoy_Sv - 0.132) < 0.01

    # Meinshausen et al. (2020, GMD Table 7) 2081-2100 GMSAT (K rel. PI: median, 5%, 95%)
    GMT_M20_end = {
        "SSP1-2.6": (1.6, 1.0, 2.4),
        "SSP2-4.5": (2.6, 1.7, 3.8),
        "SSP3-7.0": (3.8, 2.6, 5.7),
        "SSP5-8.5": (5.0, 3.3, 7.6),
    }
    # GrIS 2080-2100 meltwater anomaly (Sv above historical 13.2 mSv): ISMIP6 (Goelzer 2020) to CESM2-CISM2 (Mehling 2025)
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
    z2 = rho_0k * z1 + np.sqrt(1.0 - rho_0k**2) * rng_p2.standard_t(dof_kp, M_mc)

    B2000_A_raw = X_of @ b_B0 + s_B0 * np.sqrt(1.0 + lev_f) * z1
    keep_A = B2000_A_raw < 0.0  # physical admissibility: present-day B_surf < 0
    B2000_A = B2000_A_raw[keep_A]
    kap_A = np.maximum(0.01, (X_oa @ b_kp + s_kp * np.sqrt(1.0 + lev_a) * z2)[keep_A])
    B2000_B = rng_p2.normal(-0.23, 0.05, M_mc)  # SODA3.15.2 (1980-2022) direct constraint
    kap_B = np.maximum(0.01, X_oa @ b_kp + s_kp * np.sqrt(1.0 + lev_a) * z2)

    print(f"  2B. Observational B_surf(2000) Priors: (A) Indirect (F_ovS,AMOC)|B<0 = {B2000_A.mean():.3f}±{B2000_A.std():.3f} | (B) SODA3.15.2 = {B2000_B.mean():.3f}±{B2000_B.std():.3f} J/kg")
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
    # Monotonicity across SSPs
    for idx_m in range(4):
        vals_m = [cmip6_probs[s][idx_m] for s in ["SSP1-2.6", "SSP2-4.5", "SSP3-7.0", "SSP5-8.5"]]
        assert all(vals_m[i] < vals_m[i + 1] for i in range(3))

    # =========================================================================
    # SECTION 3: THEOREM 3 — CALIBRATED E-CCM 5-BOX (B/R/N-TIPPING) &
    #            WOOD (2019) / CHAPMAN (2024) / VAN WESTEN ESD EQ. (15)
    # =========================================================================
    print("\n[SECTION 3] Theorem 3 & Process-Based Dynamical-Stochastic Hierarchy")
    print("-" * 78)

    # Exact E-CCM physical constants (van Westen et al. 2024b, 2025a, 2026 arXiv:2602.09964)
    V_0, V_n, V_s = 3.0e17, 3.0e15, 9.0e15
    A_pyc, L_xA, L_y, L_xS = 1.0e14, 1.0e7, 1.0e6, 3.0e7
    tau_w, A_GM, f_s, rho_0, kappa_v = 0.1, 1700.0, -1.0e-4, 1027.5, 1.0e-5
    S_0, T_0, eta_h, alpha_e, beta_e = 35.0, 5.0, 3.0e4, 2.0e-4, 8.0e-4
    r_S, r_N, E_S, lambda_a = 1.0e7, 5.0e6, 0.17e6, 3.5e-6
    A_t, A_ts, A_s, A_n = A_pyc, L_y * L_xA, L_y * L_xS, L_y * L_xA
    SEC_YR = 365.0 * 86400.0
    q_Ek = (tau_w * L_xS) / (rho_0 * abs(f_s))

    # Exact baseline steady state at E_A=0, Delta T_n^a=0 (published eccm_init.txt, van Westen et al. 2024b/2025a)
    T_ts_a0 = 1.667740676229534813e01
    T_n_a0 = -2.096541343133797142e00
    T_t_a0, T_s_a0 = T_ts_a0, T_n_a0
    y_init_0 = np.array([
        3.527536430278689039e01,  # S_t
        3.490908589796521255e01,  # S_ts
        3.491113439861306489e01,  # S_n
        3.478363554431695803e01,  # S_s
        1.602718674635684692e01,  # T_t
        1.000000000000000000e01,  # T_ts
        5.000000000000000000e00,  # T_n
        -6.885281692876787929e-02,  # T_s
        5.000000004842490850e00,  # T_d
        7.636657947843409602e02,  # D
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

    # 3A. Verify E-CCM saddle-node bifurcations & Theorem 3a competition threshold gamma_crit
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

    # Verify arXiv:2602.09964 Fig. 6 R-tipping benchmark (bar_E_A=0.45, gamma=0.04: +0.01 K/yr tracks ON, +0.05 K/yr R-tips)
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
    assert q_fig6[0] > 9.0 and q_fig6[1] < 1.0, f"Fig. 6 R-tipping reproduction failed: {q_fig6}"

    print(f"  3A. E-CCM Saddle-Nodes: E_A^1(0C)={ea_sn0:.5f} Sv, E_A^1(+5C)={ea_sn5:.5f} Sv (pub: 0.486, 0.342 Sv)")
    print(f"      Theorem 3a Competition Law: lambda_T={lambda_T:.5f} Sv/K, alpha_n={alpha_n_obs:.4f} => gamma_crit={gamma_crit_obs:.4f} Sv/K")
    print(f"      arXiv:2602.09964 Fig. 6 check (bar_E_A=0.45, gamma=0.04): +0.01 K/yr -> {q_fig6[0]:.2f} Sv (ON); +0.05 K/yr -> {q_fig6[1]:.2f} Sv (R-tipped)")

    # 3B. Theorem 3b — Triple observational convergence of PI freshwater stability margin
    # (1) van Westen et al. (2025 ESD, Eq. 15), (2) E-CCM direct M_ov, (3) Wood (2019) DePreSys 1999-2008 5-box
    c1_e, c2_e, g1_e, n1_e, S0_e, eff_e = 0.52, 20.0, 0.032, 0.025, 35.0, 0.86
    def FHc_eq15(Psi0, FovS0):
        num = Psi0**2 + c2_e * (1.0 - c1_e) * S0_e * FovS0 + (n1_e + g1_e) * S0_e * Psi0
        fh = (num / (2.0 * Psi0)) ** 2 / (c2_e * (1.0 - c1_e) * S0_e) / eff_e
        dfh = (num / (2.0 * Psi0**2)) / eff_e
        return fh, dfh

    fhc_cesm, dfh_cesm = FHc_eq15(16.0, +0.22)
    fhc_obs, dfh_obs = FHc_eq15(16.9, -0.15)
    assert abs(fhc_cesm - 0.4425) < 0.002 and abs(fhc_obs - 0.2191) < 0.002

    # Wood (2019) Table 1 exact parameters for DePreSys 1999-2008, FAMOUS_B (1x, 2x), HadGEM2-AO (1x, 2x, 4x)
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

        # Slow adiabatic twin (400 yr ramp + 240 yr relax) to separate B-tipping from R-tipping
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
        # Monotonicity across SSPs
        pts = [row[s][0] for s in ["SSP1-2.6", "SSP2-4.5", "SSP3-7.0", "SSP5-8.5"]]
        assert all(pts[i] <= pts[i + 1] + 0.015 for i in range(3))

    # Verify GrIS increases SSP5-8.5 onset probability significantly in direct_Mov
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
        H_test = 0.09  # CESM2-CISM2 SSP5-8.5 high-end GrIS meltwater (Mehling et al. 2025)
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
    # SECTION 4: THEOREM 4 — ONSET-VS-ARRIVAL LAG RECONCILIATION OF
    #            CINI ET AL. (2026) & BORNER ET AL. (2025/2026) PLASIM-LSG
    # =========================================================================
    print("\n[SECTION 4] Theorem 4: PlaSim-LSG Onset-vs-Arrival Lag Reconciliation")
    print("-" * 78)

    t_cross_460 = {}
    for ssp in ["SSP1-2.6", "SSP2-4.5", "SSP4-6.0", "SSP5-8.5"]:
        fn = PchipInterpolator(ssp_years, ssp_co2_table5[ssp])
        t_cross_460[ssp] = float(brentq(lambda t: float(fn(t)) - 460.0, 2025.0, 2055.0))
        print(f"  {ssp}: crosses PlaSim-LSG 460 ppm boundary crisis at year {t_cross_460[ssp]:.1f} (2100 CO2 = {ssp_co2_table5[ssp][4]:.1f} ppm)")

    tau_500 = -150.0 / np.log(1.0 - 0.013)
    tau_600 = -150.0 / np.log(1.0 - 0.075)
    dt_2100 = 2100.0 - t_cross_460["SSP5-8.5"]
    dt_2150 = 2150.0 - t_cross_460["SSP5-8.5"]
    dt_2200 = 2200.0 - t_cross_460["SSP5-8.5"]
    z2, z3 = norm.ppf(0.205), norm.ppf(0.955)
    s_ln = (np.log(dt_2200) - np.log(dt_2150)) / (z3 - z2)
    mu_ln = np.log(dt_2150) - s_ln * z2
    med_lag = float(np.exp(mu_ln))
    p_2100_oos = float(norm.cdf((np.log(dt_2100) - mu_ln) / s_ln))
    assert 120.0 < med_lag < 145.0 and p_2100_oos < 1e-4
    print(f"  Constant-CO2 ghost escape times (Cini Table 1): 500 ppm -> {tau_500:.0f} yr; 600 ppm -> {tau_600:.0f} yr")
    print(f"  SSP5-8.5 post-crisis (t_c={t_cross_460['SSP5-8.5']:.1f}) transit-lag fit to (2150: 20.5%, 2200: 95.5%):")
    print(f"    Median arrival lag = {med_lag:.1f} yr (sigma_ln = {s_ln:.3f}) => OOS P(arr < 2100) = {p_2100_oos:.2e} (Cini TAMS: 4.10e-5)")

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
        c_lo = cmip6_probs[ssp][1]  # SODA3.15.2 + GrIS
        c_hi = cmip6_probs[ssp][3]  # F_ovS+AMOC EC (B<0) + GrIS
        # Combined calibrated physics envelope (excluding degenerate freshwater-only & unidentifiable univariate proxy)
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
