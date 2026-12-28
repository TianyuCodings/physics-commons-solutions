#!/usr/bin/env python3
"""
Verification script for PC-000060:
Population-Agnostic Energetic, Spectral-Slope, Eccentricity, and Shot-Noise
Anisotropy Bounds Separating Astrophysical and Cosmological Nanohertz GWBs.

Uses only Python stdlib, numpy, and scipy. Deterministic (fixed RNG seeds).
"""

import time
import numpy as np
from scipy.special import jv, kv, zeta, eval_legendre
from scipy.optimize import brentq, minimize_scalar
from scipy.integrate import quad, solve_ivp
from scipy.spatial import ConvexHull
from scipy.stats import poisson


# =============================================================================
# Core GR Quadrupole & Peters (1963, 1964) Functions
# =============================================================================

def F_peters(e):
    """Peters & Mathews (1963) eccentricity enhancement factor F(e)."""
    e2 = np.asarray(e, dtype=float) ** 2
    return (1.0 + (73.0 / 24.0) * e2 + (37.0 / 96.0) * e2**2) / (1.0 - e2) ** 3.5


def g_peters(n, e):
    """Peters & Mathews (1963) Eq. (20) harmonic power weight g(n, e)."""
    n_arr = np.asarray(n, dtype=float)
    e_arr = np.asarray(e, dtype=float)
    ne = n_arr * e_arr
    jnm2 = jv(n_arr - 2.0, ne)
    jnm1 = jv(n_arr - 1.0, ne)
    jn = jv(n_arr, ne)
    jnp1 = jv(n_arr + 1.0, ne)
    jnp2 = jv(n_arr + 2.0, ne)
    t1 = jnm2 - 2.0 * e_arr * jnm1 + (2.0 / n_arr) * jn + 2.0 * e_arr * jnp1 - jnp2
    t2 = jnm2 - 2.0 * jn + jnp2
    return (n_arr**4 / 32.0) * (
        t1**2 + (1.0 - e_arr**2) * t2**2 + (4.0 / (3.0 * n_arr**2)) * jn**2
    )


def sigma_peters(e):
    """Peters (1964) Eq. (5.11) dimensionless semi-major axis track a(e)/c0."""
    e_arr = np.asarray(e, dtype=float)
    e2 = e_arr**2
    return (e_arr ** (12.0 / 19.0) / (1.0 - e2)) * (
        1.0 + (121.0 / 304.0) * e2
    ) ** (870.0 / 2299.0)


C_INF_PETERS = 0.5 * (1.0 + 121.0 / 304.0) ** (870.0 / 2299.0)


def P_parabolic(z):
    """Exact parabolic (e -> 1) normalized harmonic spectral density P(z)."""
    z_arr = np.asarray(z, dtype=float)
    k13 = kv(1.0 / 3.0, z_arr)
    k23 = kv(2.0 / 3.0, z_arr)
    return (1296.0 / (425.0 * np.pi**2)) * (z_arr**4) * (
        (k23 - k13 / (6.0 * z_arr)) ** 2
        + (1.0 + 1.0 / (108.0 * z_arr**2)) * (k13**2)
    )


# Precompute high-precision lookup table for inverting sigma_peters(e) = u^(-2/3)
_E_GRID = np.unique(
    np.concatenate(
        [
            np.geomspace(1e-12, 1e-2, 600),
            np.linspace(1e-2, 0.99, 1500),
            1.0 - np.geomspace(1e-2, 1e-11, 800),
        ]
    )
)
_LSIG_GRID = np.log(sigma_peters(_E_GRID))


def e_from_u_vec(u):
    """Invert sigma_peters(e) = u^(-2/3) on the universal Peters track."""
    lsig = (-2.0 / 3.0) * np.log(u)
    e = np.interp(lsig, _LSIG_GRID, _E_GRID)
    mask_hi = lsig > _LSIG_GRID[-1]
    if np.any(mask_hi):
        e[mask_hi] = 1.0 - C_INF_PETERS * np.exp(-lsig[mask_hi])
    mask_lo = lsig < _LSIG_GRID[0]
    if np.any(mask_lo):
        e[mask_lo] = 0.0
    return e


def R_peters_exact(x, nmax=3000):
    """
    Universal Peters (1964) GR eccentric transfer function R_Peters(x),
    summing exact Bessel terms n=1..nmax plus exact parabolic Hurwitz-zeta tail.
    """
    ns = np.arange(1, nmax + 1, dtype=float)
    es = e_from_u_vec(x / ns)
    s = np.sum((2.0 / ns) ** (2.0 / 3.0) * g_peters(ns, es) / F_peters(es))
    z_inf = (1.0 / 3.0) * ((2.0 * C_INF_PETERS) ** 1.5) * x
    c_tail = (2.0 ** (2.0 / 3.0)) * 3.0 * z_inf * P_parabolic(z_inf)
    s += c_tail * float(zeta(5.0 / 3.0, nmax + 1))
    return float(s)


# =============================================================================
# Section 1: Theorem 1 — Eccentricity-Environment Transfer & Spectral Moments
# =============================================================================

def verify_theorem_1():
    print("=" * 78)
    print("THEOREM 1: ECCENTRICITY-ENVIRONMENT TRANSFER & SPECTRAL-MOMENT CEILINGS")
    print("=" * 78)

    # 1a. Exact small-e rational coefficients of g(n,e)/F(e) and critical delta_*
    e_tiny = 1e-4
    c1_num = g_peters(1, e_tiny) / F_peters(e_tiny) / (e_tiny**2)
    c3_num = g_peters(3, e_tiny) / F_peters(e_tiny) / (e_tiny**2)
    c2_num = (g_peters(2, e_tiny) / F_peters(e_tiny) - 1.0) / (e_tiny**2)
    c1_exact = 29.0 / 192.0
    c3_exact = 729.0 / 64.0
    c2_exact = -277.0 / 24.0
    assert abs(c1_num - c1_exact) < 1e-6
    assert abs(c3_num - c3_exact) < 1e-5
    assert abs(c2_num - c2_exact) < 1e-5

    delta_star = brentq(
        lambda d: c1_exact * (2.0**d - 1.0) + c3_exact * ((2.0 / 3.0) ** d - 1.0),
        0.5,
        10.0,
        xtol=1e-13,
    )
    phi_c2 = -(
        c3_exact * (1.0 - (2.0 / 3.0) ** (2.0 / 3.0))
        - c1_exact * (2.0 ** (2.0 / 3.0) - 1.0)
    )
    print(f"Exact small-e coefficients: c1 = 29/192 = {c1_exact:.8f}, "
          f"c3 = 729/64 = {c3_exact:.8f}, c2 = -277/24 = {c2_exact:.8f}")
    print(f"Phi(e) = 1 + ({phi_c2:.6f}) e^2 + O(e^4)")
    print(f"Critical spectral-moment exponent delta_* = {delta_star:.8f}")

    # Verify Psi_delta(e) <= 1 for delta in [0, delta_*] and monotonicity of Phi(e)
    e_checks = [0.0, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 0.85, 0.95, 0.99]
    phi_vals = []
    for ee in e_checks:
        if ee == 0.0:
            phi_vals.append(1.0)
            continue
        nmax = max(80, int(15.0 / (1.0 - ee) ** 1.5) + 80)
        ns = np.arange(1, nmax + 1, dtype=float)
        w = g_peters(ns, ee) / F_peters(ee)
        assert abs(np.sum(w) - 1.0) < 1e-5, f"Sum g/F failed at e={ee}"
        phi = float(np.sum((2.0 / ns) ** (2.0 / 3.0) * w))
        phi_vals.append(phi)
        for d in [2.0 / 3.0, 1.0, 2.0, 3.0, delta_star]:
            psi = float(np.sum((2.0 / ns) ** d * w))
            assert psi <= 1.0 + 1e-9, f"Psi_{d}({ee}) = {psi} > 1"
    for i in range(len(phi_vals) - 1):
        assert phi_vals[i] > phi_vals[i + 1], "Phi(e) must be strictly decreasing"
    print("Phi(e) check: " + ", ".join(
        f"Phi({e:.2f})={p:.5f}" for e, p in zip(e_checks[::2], phi_vals[::2])
    ))

    # 1b. Exact parabolic Bessel-K normalization & asymptotic constants
    norm_P, _ = quad(lambda z: 3.0 * P_parabolic(z), 0.0, np.inf, epsabs=1e-12, epsrel=1e-11)
    assert abs(norm_P - 1.0) < 1e-10
    I_phi, _ = quad(
        lambda z: (z ** (-2.0 / 3.0)) * P_parabolic(z), 0.0, np.inf, epsabs=1e-11, epsrel=1e-10
    )
    C_phi_asymp = (2.0 ** (5.0 / 3.0)) * (3.0 ** (1.0 / 3.0)) * I_phi
    assert abs(phi_vals[-1] / 0.01 - C_phi_asymp) < 1e-3

    res_z = minimize_scalar(
        lambda z: -3.0 * z * P_parabolic(z), bounds=(0.05, 5.0), method="bounded",
        options={"xatol": 1e-12}
    )
    z_max_parab = float(res_z.x)
    c_Mn_asymp = float(-res_z.fun)
    print(f"Parabolic P(z) norm = {norm_P:.10f}; lim_{{e->1}} Phi(e)/(1-e) = {C_phi_asymp:.8f}")
    print(f"Parabolic harmonic peak: lim_{{n->inf}} n*M_n = {c_Mn_asymp:.8f} at z_max = {z_max_parab:.8f}")

    # 1c. Exact universal Peters (1964) peak, reddest shoulder, and rising slope
    res_pk = minimize_scalar(
        lambda x: -R_peters_exact(x, nmax=4000), bounds=(6.0, 8.5), method="bounded",
        options={"xatol": 1e-5}
    )
    x_peak = float(res_pk.x)
    R_pk_2000 = R_peters_exact(x_peak, nmax=2000)
    R_pk_4000 = float(-res_pk.fun)
    R_pk_8000 = R_peters_exact(x_peak, nmax=8000)
    # Richardson extrapolation for O(N^(-4/3)) subleading parabolic tail correction
    fac_rich = 2.0 ** (4.0 / 3.0)
    R_rich_1 = (fac_rich * R_pk_4000 - R_pk_2000) / (fac_rich - 1.0)
    R_rich_2 = (fac_rich * R_pk_8000 - R_pk_4000) / (fac_rich - 1.0)
    assert abs(R_pk_8000 - R_pk_4000) < 1e-5
    assert abs(R_rich_2 - R_rich_1) < 2e-6
    R_peters_max = R_rich_2

    xs_p = np.geomspace(0.3, 60.0, 220)
    Rs_p = np.array([R_peters_exact(x, nmax=2500) for x in xs_p])
    logx_p = np.log(xs_p)
    dR_p = np.gradient(Rs_p, logx_p)
    dbeta_p = dR_p / np.maximum(Rs_p, 1e-30)
    idx_red = int(np.argmin(dbeta_p))
    idx_blue = int(np.argmax(dbeta_p))
    print(f"Universal Peters peak: R_Peters^max = {R_peters_max:.6f} "
          f"(sqrt = {np.sqrt(R_peters_max):.6f}) at x_peak = {x_peak:.4f}")
    print(f"Reddest Peters shoulder: dbeta_min = {dbeta_p[idx_red]:+.4f} "
          f"(gamma_max = {13.0/3.0 - dbeta_p[idx_red]:.4f}) at x = {xs_p[idx_red]:.4f}")
    print(f"Bluest Peters rising edge: dbeta_max = {dbeta_p[idx_blue]:+.4f} "
          f"(gamma_min = {13.0/3.0 - dbeta_p[idx_blue]:.4f}) at x = {xs_p[idx_blue]:.4f}")

    # Verify spectral-moment inequality on [0, X] for Peters trajectory (delta = 0.25)
    # Since R_Peters(x) -> 1 for large x, int_0^X R_Peters(x) x^(-1/3 - delta) dx <= X^(2/3 - delta)/(2/3 - delta)
    # Check at X = 60 using log-grid quadrature:
    delta_test = 0.25
    xs_int = np.geomspace(1e-2, 60.0, 240)
    Rs_int = np.array([R_peters_exact(x, nmax=1500) for x in xs_int])
    lhs_mom = float(np.trapezoid(Rs_int * (xs_int ** (2.0 / 3.0 - delta_test)), np.log(xs_int)))
    rhs_mom = (60.0 ** (2.0 / 3.0 - delta_test)) / (2.0 / 3.0 - delta_test)
    assert lhs_mom < rhs_mom, f"Spectral moment inequality failed: {lhs_mom} vs {rhs_mom}"
    print(f"Spectral-moment check (delta=0.25, X=60): Peters={lhs_mom:.5f} <= CircVac={rhs_mom:.5f} (ratio={lhs_mom/rhs_mom:.5f})")

    # 1d. Absolute trajectory-free ceiling R_abs = sum (2/n)^(2/3) M_n
    N_cut = 300
    Ms = np.zeros(N_cut)
    for n in range(1, N_cut + 1):
        if n == 2:
            Ms[n - 1] = 1.0
        elif n == 1:
            res = minimize_scalar(
                lambda e: -g_peters(1, e) / F_peters(e), bounds=(0.0, 0.99),
                method="bounded", options={"xatol": 1e-11}
            )
            Ms[n - 1] = -res.fun
        else:
            lu_c = (-2.0 / 3.0) * np.log(n)
            res = minimize_scalar(
                lambda lu: -g_peters(n, 1.0 - np.exp(lu)) / F_peters(1.0 - np.exp(lu)),
                bounds=(max(-20.0, lu_c - 3.0), min(-1e-6, lu_c + 3.0)),
                method="bounded", options={"xatol": 1e-11}
            )
            Ms[n - 1] = -res.fun
    ns_cut = np.arange(1, N_cut + 1, dtype=float)
    partial_abs = float(np.sum((2.0 / ns_cut) ** (2.0 / 3.0) * Ms))
    # Tail bounded cleanly using exact asymptotic c_Mn_asymp and n*M_n at N_cut
    c_N = float(N_cut * Ms[-1])
    tail_asymp = (2.0 ** (2.0 / 3.0)) * c_Mn_asymp * float(zeta(5.0 / 3.0, N_cut + 1))
    tail_upper = (2.0 ** (2.0 / 3.0)) * c_N * float(zeta(5.0 / 3.0, N_cut + 1))
    R_abs = partial_abs + 0.5 * (tail_asymp + tail_upper)
    assert abs(tail_upper - tail_asymp) < 5e-4
    print(f"Absolute trajectory-free ceiling: R_abs = {R_abs:.6f} "
          f"(sqrt = {np.sqrt(R_abs):.6f}; tail bracket [{partial_abs+tail_asymp:.6f}, {partial_abs+tail_upper:.6f}])")

    # 1e. Monotone non-decreasing eccentricity bound (e_1 >= e_2 >= e_3 >= ...) via DP + infinite tail bound
    es_dp = np.concatenate([np.linspace(0.0, 0.94, 471), np.linspace(0.942, 0.99, 25)])
    N_dp = 250
    # Unconstrained tail bound for n > N_dp: sum_{n=N_dp+1}^inf (2/n)^(2/3) M_n <= 0.055
    tail_dp_ub = (2.0 ** (2.0 / 3.0)) * float(N_cut * Ms[-1]) * float(zeta(5.0 / 3.0, N_dp + 1))
    # Initialize dp with exact tail for e <= 0.94 (where g(n,e)/F(e) is increasing in e for all n > N_dp),
    # and conservative unconstrained tail_dp_ub for e > 0.94
    dp = np.zeros(len(es_dp))
    ns_tail_check = np.arange(N_dp + 1, 1500, dtype=float)
    for j, ee in enumerate(es_dp):
        if ee == 0.0:
            dp[j] = 0.0
        elif ee <= 0.94:
            # For n > 250, e_n^peak > 0.957 > 0.94, so max_{e_n <= ee} g(n,e_n)/F(e_n) = g(n,ee)/F(ee)
            dp[j] = float(np.sum((2.0 / ns_tail_check) ** (2.0 / 3.0) * g_peters(ns_tail_check, ee) / F_peters(ee)))
        else:
            dp[j] = tail_dp_ub
    for n in range(N_dp, 0, -1):
        w_n = (2.0 / n) ** (2.0 / 3.0) * g_peters(n, es_dp) / F_peters(es_dp)
        dp = np.maximum.accumulate(w_n + dp)
    R_nondec_dp = float(dp[-1])
    R_nondec_ref = 1.0 + (2.0 ** (2.0 / 3.0)) * Ms[0]
    assert abs(R_nondec_dp - R_nondec_ref) < 1e-7
    print(f"Monotone non-decreasing e(f_orb) ceiling (DP + tail bound): R_nondec = 1 + 2^(2/3)*M_1 = "
          f"{R_nondec_ref:.7f} (sqrt = {np.sqrt(R_nondec_ref):.7f})")

    # 1f. Broadband logarithmic average ceiling over [f1, f2]
    print("Broadband logarithmic-average Peters ceiling vs analytic trajectory-free bound:")
    C_band_analytic = 3.0 / (2.0 ** (1.0 / 3.0))
    for ratio in [2.0, 5.0, 10.0, 14.0, 30.0]:
        w = np.log(ratio)
        best_avg = 0.0
        for x1 in np.geomspace(0.5, 15.0, 200):
            grid = np.linspace(np.log(x1), np.log(x1) + w, 250)
            vals = np.interp(grid, logx_p, Rs_p, left=0.0, right=1.0)
            avg = float(np.trapezoid(vals, grid) / w)
            if avg > best_avg:
                best_avg = avg
        bound_free = 1.0 + C_band_analytic / w
        assert best_avg <= bound_free
        print(f"  f2/f1={ratio:4.1f}: R_bar_Peters^max = {best_avg:.5f} (sqrt={np.sqrt(best_avg):.5f}), "
              f"trajectory-free <= {bound_free:.5f}")

    # 1g. Exact equivalence of Phinney (2001) and Mingarelli (2026) energetic ceiling & H0 cancellation
    G = 6.67430e-11
    c = 2.99792458e8
    M_sun = 1.98847e30
    Mpc = 3.085677581491367e22
    f_yr = 1.0 / (365.25 * 86400.0)
    rho_LM24 = 1.80e6 * M_sun / (Mpc**3)
    M_ref = 1e9 * M_sun
    Mc_ref = (0.25**0.6) * M_ref
    f_isco_ref = c**3 / (6.0**1.5 * np.pi * G * M_ref)
    A_ming = np.sqrt(8.0 * G / (3.0 * np.pi)) * (f_yr ** (-2.0 / 3.0)) * (
        f_isco_ref ** (-1.0 / 3.0)
    ) * np.sqrt((1.0 / 48.0) * rho_LM24)
    A_phin = np.sqrt(
        (4.0 / (3.0 * (np.pi ** (1.0 / 3.0)) * c**2))
        * (G ** (5.0 / 3.0))
        * (rho_LM24 / M_ref)
        * (Mc_ref ** (5.0 / 3.0))
        * (f_yr ** (-4.0 / 3.0))
    )
    assert abs(A_ming - A_phin) / A_phin < 1e-13
    print(f"Phinney-Mingarelli exact identity check (M=1e9 Msun, q=1, eps=1/48): "
          f"A = {A_ming:.6e} (rel diff = {abs(A_ming-A_phin)/A_phin:.2e})")

    return xs_p, Rs_p, dR_p


# =============================================================================
# Section 2: Theorem 2 — Slope-Dependent Ceilings, Convex Hull & f_cosmo^min
# =============================================================================

def verify_theorem_2(xs_p, Rs_p, dR_p):
    print("\n" + "=" * 78)
    print("THEOREM 2: SLOPE-DEPENDENT CEILINGS, CONVEX HULL & MINIMUM COSMO FRACTION")
    print("=" * 78)

    # 2a. Verify single-frequency & finite-band logistic bounds on 500 random mixtures
    rng = np.random.default_rng(2026)
    for kappa_max in [7.0 / 3.0, 8.0 / 3.0, 10.0 / 3.0]:
        for _ in range(500):
            m = 10
            ws = rng.dirichlet(np.ones(m))
            fts = 10.0 ** rng.uniform(-1.5, 1.5, size=m)
            kappas = rng.uniform(0.5, kappa_max, size=m)
            f1, f2 = 1.0, 5.0
            eta1 = float(np.sum(ws / (1.0 + (fts / f1) ** kappas)))
            eta2 = float(np.sum(ws / (1.0 + (fts / f2) ** kappas)))
            deta1 = float(
                np.sum(
                    ws * kappas * (1.0 / (1.0 + (fts / f1) ** kappas))
                    * (1.0 - 1.0 / (1.0 + (fts / f1) ** kappas))
                )
            )
            db1 = deta1 / eta1
            # Single-frequency Cauchy-Schwarz/Jensen bound
            assert eta1 <= 1.0 - db1 / kappa_max + 1e-12
            # Finite-band logistic bound
            db_bar = np.log(eta2 / eta1) / np.log(f2 / f1)
            q_max = (f2 / f1) ** kappa_max
            q_obs = (f2 / f1) ** db_bar
            eta1_ub = (q_max - q_obs) / (q_obs * (q_max - 1.0))
            eta2_ub = (q_max - q_obs) / (q_max - 1.0)
            eta_geom_ub = ((f2 / f1) ** (-0.5 * db_bar)) * (q_max - q_obs) / (q_max - 1.0)
            assert eta1 <= eta1_ub + 1e-12
            assert eta2 <= eta2_ub + 1e-12
            assert np.sqrt(eta1 * eta2) <= eta_geom_ub + 1e-12

    # Check exact saturation of finite-band logistic bound by monochromatic f_t
    f1, f2 = 1.0, 5.0
    kappa_s = 10.0 / 3.0
    db_target = 13.0 / 3.0 - 3.2
    q_max = (f2 / f1) ** kappa_s
    q_obs = (f2 / f1) ** db_target
    ft_sat = f1 * ((q_obs - 1.0) / (1.0 - q_obs / q_max)) ** (1.0 / kappa_s)
    eta1_sat = 1.0 / (1.0 + (ft_sat / f1) ** kappa_s)
    eta2_sat = 1.0 / (1.0 + (ft_sat / f2) ** kappa_s)
    eta_geom_bound_5_103 = ((f2 / f1) ** (-0.5 * db_target)) * (q_max - q_obs) / (q_max - 1.0)
    assert abs(np.sqrt(eta1_sat * eta2_sat) - eta_geom_bound_5_103) < 1e-12
    print("Verified single-freq and finite-band logistic bounds across 1,500 random mixtures + exact saturation!")

    # Print key circular environmental ceilings at gamma = 3.2 (NANOGrav median)
    print("\nCircular environmentally hardened strain ceiling factor sqrt(eta_bar_max) at gamma = 3.2:")
    for label, kap in [("Gas disk (kappa=7/3)", 7.0 / 3.0),
                       ("Const t_env (kappa=8/3)", 8.0 / 3.0),
                       ("Stellar scattering (kappa=10/3)", 10.0 / 3.0)]:
        s_pt = np.sqrt(1.0 - db_target / kap)
        qm5 = 5.0**kap
        qo5 = 5.0**db_target
        s_5 = np.sqrt((5.0 ** (-0.5 * db_target)) * (qm5 - qo5) / (qm5 - 1.0))
        qm14 = 14.0**kap
        qo14 = 14.0**db_target
        s_14 = np.sqrt((14.0 ** (-0.5 * db_target)) * (qm14 - qo14) / (qm14 - 1.0))
        print(f"  {label:32s}: 1-freq={s_pt:.4f} ({1.6*s_pt:.2f}e-15), "
              f"5-bin={s_5:.4f} ({1.6*s_5:.2f}e-15), 14-bin={s_14:.4f} ({1.6*s_14:.2f}e-15)")

    # 2b. Exact joint convex hull in (R, R*dbeta) including pure Peters + circular env + coupled ODEs
    def solve_coupled(kappa, K_star, e_init):
        y_init, y_max = -6.0, 5.0
        def rhs(y, state):
            e = np.clip(state[0], 0.0, 1.0 - 1e-12)
            u = np.exp(y)
            Fe = F_peters(e)
            eta = Fe / (Fe + u ** (-kappa))
            gw_t = -(19.0 / 12.0) * e * (1.0 - e**2) * (
                1.0 + (121.0 / 304.0) * e**2
            ) / (1.0 + (73.0 / 24.0) * e**2 + (37.0 / 96.0) * e**4)
            return [(2.0 / 3.0) * (eta * gw_t + (1.0 - eta) * K_star * e * (1.0 - e**2))]

        sol = solve_ivp(rhs, [y_init, y_max], [e_init], method="Radau", dense_output=True,
                        rtol=1e-8, atol=1e-10)
        lxs = np.linspace(y_init + 1.0, y_max - 0.5, 140)
        Rs = np.zeros_like(lxs)
        ns = np.arange(1, 1201, dtype=float)
        ln_ns = np.log(ns)
        for i, lx in enumerate(lxs):
            ly = lx - ln_ns
            m = (ly >= y_init) & (ly <= y_max)
            if not np.any(m):
                continue
            es_m = np.clip(sol.sol(ly[m])[0], 0.0, 1.0 - 1e-12)
            Fes = F_peters(es_m)
            etas = Fes / (Fes + np.exp(ly[m]) ** (-kappa))
            Rs[i] = np.sum(etas * (2.0 / ns[m]) ** (2.0 / 3.0) * g_peters(ns[m], es_m) / Fes)
        return Rs, np.gradient(Rs, lxs)

    pts_peters = np.vstack([[0.0, 0.0], [1.0, 0.0], np.column_stack([Rs_p, dR_p])])
    R_c = np.linspace(0.0, 1.0, 200)
    pts_list = [pts_peters, np.column_stack([R_c, (10.0 / 3.0) * R_c * (1.0 - R_c)])]
    for e_init in [0.5, 0.9, 0.99, 0.999]:
        for K_star in [0.0, 0.2, 0.4]:
            Rc, dRc = solve_coupled(10.0 / 3.0, K_star, e_init)
            pts_list.append(np.column_stack([Rc, dRc]))
    for e_init in [0.9, 0.99]:
        Rc, dRc = solve_coupled(7.0 / 3.0, 0.0, e_init)
        pts_list.append(np.column_stack([Rc, dRc]))

    hull_peters = ConvexHull(pts_peters)
    hull_joint = ConvexHull(np.vstack(pts_list))

    def max_R_ray(hull, db):
        rmax = np.inf
        for A, B, C in hull.equations:
            denom = A + B * db
            if denom > 1e-12:
                rmax = min(rmax, -C / denom)
        return max(0.0, float(rmax))

    print("\nConvex-Hull Frontier R_max(dbeta) [numerical; gamma = 13/3 - dbeta]:")
    print("  dbeta  | gamma | Circ(7/3) | Circ(10/3) | PurePeters | Joint(P+Env) | sqrt(Joint)")
    for db in [-0.4, 0.0, 0.5, 1.0, 13.0 / 3.0 - 3.2, 1.5, 2.0, 2.5, 3.0]:
        rc73 = max(0.0, 1.0 - max(0.0, db) / (7.0 / 3.0)) if db >= 0 else np.nan
        rc103 = max(0.0, 1.0 - max(0.0, db) / (10.0 / 3.0)) if db >= 0 else np.nan
        rp = max_R_ray(hull_peters, db)
        rj = max_R_ray(hull_joint, db)
        if -0.4 <= db <= 2.5:
            assert abs(rp - rj) < 1e-3, f"Expected PurePeters to dominate at dbeta={db}: {rp} vs {rj}"
        rc73_s = f"{rc73:9.5f}" if not np.isnan(rc73) else "      ---"
        rc103_s = f"{rc103:10.5f}" if not np.isnan(rc103) else "       ---"
        print(f"  {db:+6.3f} | {13/3-db:5.2f} | {rc73_s} | {rc103_s} | {rp:10.5f} | {rj:12.5f} | {np.sqrt(rj):11.5f}")

    # 2c. Exact minimum cosmological fraction f_cosmo^min across ALL causal spectra (beta_c <= 3, i.e. dbeta_c <= 7/3)
    def f_cosmo_min_circ_any_causal(r_tot, db_tot, kappa, db_c_max=7.0 / 3.0):
        # Need fc in [0, 1] such that x = (1-fc)*r_tot <= 1 AND r_tot*(db_tot - fc*db_c_max) <= kappa*x*(1-x)
        # Check fc = 0 first:
        if r_tot <= 1.0 + 1e-12 and db_tot <= kappa * (1.0 - r_tot) + 1e-12:
            return 0.0
        # Quadratic in u = 1 - fc in [0, min(1, 1/r_tot)]:
        # kappa*r_tot*u^2 - (kappa + db_c_max)*u + (db_tot - db_c_max) <= 0
        # Wait: when u = 1/r_tot (fc = 1 - 1/r_tot), LHS = -(db_c_max)/r_tot + (db_tot - db_c_max) = db_tot - db_c_max*(1 - 1/r_tot)?
        # Let's check directly: db_tot - (1 - u)*db_c_max <= kappa*u*(1 - r_tot*u)
        # Rearranging: kappa*r_tot*u^2 - (kappa + db_c_max)*u + (db_tot - db_c_max) <= 0 -- Wait: check sign!
        # db_tot - db_c_max + u*db_c_max <= kappa*u - kappa*r_tot*u^2
        # => kappa*r_tot*u^2 - (kappa - db_c_max)*u + (db_tot - db_c_max) <= 0 !!
        # THANK GOODNESS WE CHECKED THAT SIGN!
        u_hi = min(1.0, 1.0 / r_tot)
        a_q = kappa * r_tot
        b_q = -(kappa - db_c_max)
        c_q = db_tot - db_c_max
        disc = b_q**2 - 4.0 * a_q * c_q
        if disc < 0.0:
            return 1.0
        u_plus = (-b_q + np.sqrt(disc)) / (2.0 * a_q)
        u_max = min(u_hi, u_plus)
        u_max = max(0.0, u_max)
        # Verify numerically against grid!
        fc_sol = 1.0 - u_max
        x_sol = u_max * r_tot
        assert x_sol <= 1.0 + 1e-10
        assert r_tot * (db_tot - fc_sol * db_c_max) <= kappa * x_sol * (1.0 - x_sol) + 1e-9
        return float(fc_sol)

    def f_cosmo_min_hull_any_causal(r_tot, db_tot, hull, db_c_max=7.0 / 3.0):
        # Need fc in [0, 1] such that EXISTS y >= r_tot*(db_tot - fc*db_c_max) with ((1-fc)*r_tot, y) in hull!
        # Equivalently, at x = (1-fc)*r_tot, the upper boundary y_up(x) of the hull satisfies
        # y_up(x) >= r_tot*(db_tot - fc*db_c_max)!
        def feasible(fc):
            x = (1.0 - fc) * r_tot
            y_lo = r_tot * (db_tot - fc * db_c_max)
            # Find [y_min(x), y_max(x)] of hull at fixed x
            ymin, ymax = -np.inf, np.inf
            for A, B, C in hull.equations:
                if abs(B) < 1e-12:
                    if A * x + C > 1e-10:
                        return False
                elif B > 0:
                    ymax = min(ymax, -(A * x + C) / B)
                else:
                    ymin = max(ymin, -(A * x + C) / B)
            if ymin > ymax + 1e-10:
                return False
            return ymax >= y_lo - 1e-10

        if feasible(0.0):
            return 0.0
        return float(brentq(lambda fc: (1.0 if feasible(fc) else -1.0), 0.0, 1.0, xtol=1e-7))

    # Also finite-band (5-bin) minimum cosmological fraction for circular SMBHBs (any beta_c <= 3)
    # In a 5-bin band [f1, f2] with ratio 5, the geometric-mean circular SMBHB ceiling at tilt db_s is
    # eta_geom(db_s) <= 5^(-db_s/2) * (5^kappa - 5^db_s)/(5^kappa - 1)
    # Wait: even simpler, at f_mid, if pure power law with total r_tot and db_tot, check single-freq vs 5-bin!
    print("\nMinimum Cosmological Energy Fraction f_cosmo^min (over ALL causal spectra beta_c <= 3):")
    print("  Scenario                 | A_eff | gamma | A_ceil | r_tot | Circ(7/3) | Circ(10/3) | Ecc(Joint)")
    scenarios = [
        ("NG15 fid (gamma=13/3)", 2.40, 13.0 / 3.0, 1.60),
        ("NG15 fid (+1sig ceil)", 2.40, 13.0 / 3.0, 1.90),
        ("NG15 free-g (med)", 2.40, 3.20, 1.60),
        ("NG15 free-g (+1s ceil)", 2.40, 3.20, 1.90),
        ("PPTA DR3 (gamma=13/3)", 2.04, 13.0 / 3.0, 1.60),
        ("PPTA DR3 (gamma=3.87)", 2.04, 3.87, 1.60),
        ("Revised A=1.8, g=3.2", 1.80, 3.20, 1.60),
        ("Revised A=1.6, g=3.2", 1.60, 3.20, 1.60),
        ("Revised A=1.4, g=3.2", 1.40, 3.20, 1.60),
        ("Revised A=1.6, g=13/3", 1.60, 13.0 / 3.0, 1.60),
    ]
    for name, Aeff, gam, Ac in scenarios:
        r = (Aeff / Ac) ** 2
        db = 13.0 / 3.0 - gam
        fc73 = f_cosmo_min_circ_any_causal(r, db, 7.0 / 3.0)
        fc103 = f_cosmo_min_circ_any_causal(r, db, 10.0 / 3.0)
        fcecc = f_cosmo_min_hull_any_causal(r, db, hull_joint)
        assert fcecc <= fc103 + 1e-6 <= fc73 + 1e-6
        print(f"  {name:24s} | {Aeff:5.2f} | {gam:5.2f} | {Ac:6.2f} | {r:5.2f} | "
              f"{fc73:9.3f} | {fc103:10.3f} | {fcecc:10.3f}")

    return hull_joint


# =============================================================================
# Section 3: Theorem 3 — 2D Poisson-Chernoff & 3D Euclidean Pareto-Cone Bounds
# =============================================================================

def verify_theorem_3():
    print("\n" + "=" * 78)
    print("THEOREM 3: POISSON-CHERNOFF & 3D EUCLIDEAN PARETO-CONE ANISOTROPY BOUNDS")
    print("=" * 78)

    # 3a. Verify analytical tangency lemma: exp(a*u - b*u^2) - 1 <= (R - 1)*u for all u >= 0, R > 1
    us = np.concatenate([np.linspace(0.0, 3.0, 5000), np.geomspace(3.0, 200.0, 1000)])
    for R in [1.05, 1.25, 1.5, 2.0, 2.25, 3.0, 5.0, 10.0]:
        a = 2.0 * np.log(R) - 1.0 + 1.0 / R
        b = np.log(R) - 1.0 + 1.0 / R
        gs = np.expm1(a * us - b * us**2) - (R - 1.0) * us
        assert np.max(gs) <= 1e-13
        # Exact tangency at u = 1
        assert abs(np.expm1(a - b) - (R - 1.0)) < 1e-14
        assert abs((a - 2.0 * b) * np.exp(a - b) - (R - 1.0)) < 1e-14
    print("Verified exact tangency lemma g(u) <= 0, g(1) = g'(1) = 0 for all tested R > 1.")

    def bound_general_poisson(R, A_ul):
        prob = 0.0
        r = R
        for _ in range(80):
            b = np.log(r) - 1.0 + 1.0 / r
            p = np.exp(-b / A_ul)
            prob += p
            r = r * (np.log(r) / b)
            if p < 1e-15 * prob:
                break
        return min(1.0, float(prob))

    # 3b. Exact 3D Euclidean Pareto-cone function H_eucl(c) and critical constant c_crit
    def I_eucl(w0, c):
        if w0 >= 1.0:
            return 0.0
        def integrand(w):
            arg = c * (w - w * w)
            if arg < -500.0:
                return -(w ** (-2.5))
            return np.expm1(arg) * (w ** (-2.5))
        v1, _ = quad(integrand, w0, 1.0, epsabs=1e-12, epsrel=1e-11, limit=150)
        v2, _ = quad(integrand, 1.0, np.inf, epsabs=1e-12, epsrel=1e-11, limit=150)
        return 0.5 * np.sqrt(w0) * (v1 + v2)

    def H_eucl_exact(c):
        lws = np.linspace(-11.0, -0.02, 70)
        vals = [I_eucl(np.exp(lw), c) / c for lw in lws]
        idx = int(np.argmax(vals))
        res = minimize_scalar(
            lambda lw: -I_eucl(np.exp(lw), c) / c,
            bounds=(lws[max(0, idx - 2)], lws[min(len(lws) - 1, idx + 2)]),
            method="bounded", options={"xatol": 1e-7}
        )
        return max(1.0, float(-res.fun))

    def excess_c(c):
        lws = np.linspace(-8.0, -0.05, 55)
        vals = [I_eucl(np.exp(lw), c) / c for lw in lws]
        idx = int(np.argmax(vals))
        res = minimize_scalar(
            lambda lw: -I_eucl(np.exp(lw), c) / c,
            bounds=(lws[max(0, idx - 2)], lws[min(len(lws) - 1, idx + 2)]),
            method="bounded", options={"xatol": 1e-7}
        )
        return float(-res.fun) - 1.0

    c_crit = float(brentq(excess_c, 5.5, 7.0, xtol=1e-7))
    print(f"3D Euclidean Pareto-cone critical constant (numerical): c_crit = {c_crit:.6f}")

    cs_grid = np.concatenate([np.linspace(c_crit, 12.0, 60), np.geomspace(12.0, 28.0, 30)])
    Hs_grid = np.array([H_eucl_exact(c) for c in cs_grid])

    def bound_eucl_cone(R, A_ul):
        prob = 0.0
        r = R
        for _ in range(60):
            best_rate = c_crit * (1.0 - 1.0 / r) ** 2
            best_H = 1.0
            m = Hs_grid < r
            if np.any(m):
                objs = cs_grid[m] * (1.0 - Hs_grid[m] / r) ** 2
                idx = int(np.argmax(objs))
                if objs[idx] > best_rate:
                    best_rate = float(objs[idx])
                    best_H = float(Hs_grid[m][idx])
            p = np.exp(-best_rate / (4.0 * A_ul))
            prob += p
            r = r * (r + best_H) / (r - best_H)
            if p < 1e-15 * prob:
                break
        return min(1.0, float(prob))

    print("\nJoint Upward-Fluctuation & Anisotropy Tail Bounds P(X >= R*mu & A_shot <= A_UL):")
    print("  A_UL |   R  | sqrt(R) | WorstAtom(Exact) | Thm3a(GenPois) | Thm3b(3D-Eucl)")
    for A_ul in [0.20, 0.10, 0.05]:
        Nmin = int(np.ceil(1.0 / A_ul))
        for R in [1.50, 2.00, 2.25, 3.00, 4.00]:
            p_atom = float(poisson.sf(Nmin - 1, Nmin / R))
            p_gen = bound_general_poisson(R, A_ul)
            p_eucl = bound_eucl_cone(R, A_ul)
            assert p_atom <= p_gen + 1e-12
            assert p_eucl <= p_gen + 1e-12
            print(f"  {A_ul:4.2f} | {R:4.2f} | {np.sqrt(R):7.3f} | "
                  f"{p_atom:16.4e} | {p_gen:14.4e} | {p_eucl:14.4e}")

    # 3c. Verify flat-LCDM cosmological merger-rate populations satisfy H_LCDM(c) <= H_eucl(c)
    def E_lcdm(z):
        return np.sqrt(0.3 * (1.0 + z) ** 3 + 0.7)

    zs = np.geomspace(1e-4, 6.0, 1500)
    DMs = np.array([quad(lambda zp: 1.0 / E_lcdm(zp), 0.0, z)[0] for z in zs])
    x_z = ((1.0 + zs) ** (4.0 / 3.0)) / (DMs**2)
    c_chk = 8.174
    H_eucl_chk = H_eucl_exact(c_chk)
    print(f"\nFlat-LCDM check at c={c_chk:.3f} (H_eucl = {H_eucl_chk:.6f}):")
    for label, bz, z0 in [
        ("Constant comoving n(z)=1", 0.0, 100.0),
        ("Moderate evol (1+z)^2 exp(-z/1.5)", 2.0, 1.5),
        ("Strong evol (1+z)^3 exp(-z/1.0)", 3.0, 1.0),
    ]:
        dN_dz = (DMs**2 / E_lcdm(zs)) * ((1.0 + zs) ** (-14.0 / 3.0)) * (
            (1.0 + zs) ** bz
        ) * np.exp(-zs / z0)
        mu_raw = float(np.trapezoid(x_z * dN_dz, zs))
        best_H = 0.0
        for s in np.geomspace(1e-4, 1e8, 160):
            w = x_z / s
            arg = np.clip(c_chk * (w - w * w), -500.0, 50.0)
            val = float((s / (c_chk * mu_raw)) * np.trapezoid(np.expm1(arg) * dN_dz, zs))
            if val > best_H:
                best_H = val
        assert best_H <= H_eucl_chk + 1e-6
        print(f"  {label:36s}: max H_LCDM = {best_H:.6f} <= {H_eucl_chk:.6f}")

    # 3d. Monte Carlo verification of Euclidean 3D Pareto process + full-sky l=1..6 realizations
    rng = np.random.default_rng(42)
    n_mc = 100000
    p_eucl_225_20 = bound_eucl_cone(2.25, 0.20)
    print("\nMonte Carlo verification (N_mc = 100,000; R = 2.25, A_UL = 0.20):")
    for x_min in [0.1, 0.01, 1e-3]:
        x_split = max(x_min, 1e-3)
        N_hi = (1.0 / 3.0) * np.sqrt(x_min) * (x_split ** (-1.5))
        mu_lo = 1.0 - np.sqrt(x_min / x_split)
        var_lo = np.sqrt(x_min) * (np.sqrt(x_split) - np.sqrt(x_min))
        K_hi = rng.poisson(N_hi, size=n_mc)
        idx = np.repeat(np.arange(n_mc), K_hi)
        xs = x_split * (rng.uniform(0.0, 1.0, size=int(np.sum(K_hi))) ** (-2.0 / 3.0))
        X = np.bincount(idx, weights=xs, minlength=n_mc) + (
            np.maximum(0.0, rng.normal(mu_lo, np.sqrt(var_lo), size=n_mc)) if x_split > x_min else 0.0
        )
        Y = np.bincount(idx, weights=xs**2, minlength=n_mc) + (var_lo if x_split > x_min else 0.0)
        A_shot = Y / np.maximum(X**2, 1e-30)
        p_X = float(np.mean(X >= 2.25))
        p_j = float(np.mean((X >= 2.25) & (A_shot <= 0.20)))
        assert p_j < p_eucl_225_20
        print(f"  x_min={x_min:5.3f} (N0={1/(3*x_min):6.1f}): P(X>=2.25)={p_X:.4e}, "
              f"P(X>=2.25 & A_shot<=0.20)={p_j:.4e} < Thm3b({p_eucl_225_20:.4e})")

    # Verify exact sky-position variance identity Var[A_bb | {x_i}] = (2/M)*(Y^2 - Z_4)/X^4
    xs_fix = np.array([0.45, 0.25, 0.15, 0.10, 0.05])
    X_f, Y_f, Z4_f = np.sum(xs_fix), np.sum(xs_fix**2), np.sum(xs_fix**4)
    M_modes = 48  # l = 1..6 => sum(2l+1) = 48
    var_exact = (2.0 / M_modes) * (Y_f**2 - Z4_f) / (X_f**4)
    A_sky_samples = np.zeros(20000)
    for k in range(len(A_sky_samples)):
        vecs = rng.normal(size=(len(xs_fix), 3))
        vecs /= np.linalg.norm(vecs, axis=1, keepdims=True)
        cos_m = np.clip(vecs @ vecs.T, -1.0, 1.0)
        K_m = sum((2 * l + 1) * eval_legendre(l, cos_m) for l in range(1, 7))
        A_sky_samples[k] = float(xs_fix @ K_m @ xs_fix) / (M_modes * X_f**2)
    mean_mc = float(np.mean(A_sky_samples))
    var_mc = float(np.var(A_sky_samples))
    assert abs(mean_mc - Y_f / X_f**2) < 3e-3
    assert abs(var_mc - var_exact) / var_exact < 0.05
    print(f"Exact sky-variance check (l=1..6, M=48): E[A_bb]={mean_mc:.5f} (exact {Y_f/X_f**2:.5f}), "
          f"Var[A_bb]={var_mc:.6f} (exact {var_exact:.6f})")


# =============================================================================
# Section 4: Theorem 4 — Constructive Spectral-Only Non-Identifiability
# =============================================================================

def verify_theorem_4():
    print("\n" + "=" * 78)
    print("THEOREM 4: CONSTRUCTIVE SPECTRAL-ONLY NON-IDENTIFIABILITY (EULER REFLECTION)")
    print("=" * 78)

    # Verify Euler reflection identity for Stieltjes kernel
    for db, kappa in [(13.0 / 3.0 - 3.2, 10.0 / 3.0), (7.0 / 3.0, 10.0 / 3.0), (13.0 / 3.0 - 3.2, 7.0 / 3.0)]:
        lhs, _ = quad(lambda u: (u ** (db - 1.0)) / (1.0 + u**kappa), 0.0, np.inf, epsabs=1e-12, epsrel=1e-11)
        rhs = np.pi / (kappa * np.sin(np.pi * db / kappa))
        assert abs(lhs - rhs) / rhs < 1e-10

    print("Exact Euler-reflection power-law mimicry across 5x PTA core band [f1, f2 = 5*f1]:")
    fs = np.geomspace(1.0, 5.0, 60)
    for label, db, kappa, mult in [
        ("NG15 slope gamma=3.2 (beta=1.8), stellar k=10/3", 13.0 / 3.0 - 3.2, 10.0 / 3.0, 5.0),
        ("NG15 slope gamma=3.2 (beta=1.8), gas k=7/3", 13.0 / 3.0 - 3.2, 7.0 / 3.0, 5.0),
        ("Causal FOPT beta=3.0 (gamma=2.0), stellar k=10/3", 7.0 / 3.0, 10.0 / 3.0, 5.0),
        ("Causal FOPT beta=3.0 (gamma=2.0), stellar k=10/3 (wide)", 7.0 / 3.0, 10.0 / 3.0, 20.0),
    ]:
        ftmax = mult * 5.0
        etas = np.array([
            db * ((f / ftmax) ** db)
            * quad(lambda u: (u ** (db - 1.0)) / (1.0 + u**kappa), 0.0, ftmax / f, epsabs=1e-12, epsrel=1e-11)[0]
            for f in fs
        ])
        C_fit = np.exp(np.mean(np.log(etas) - db * np.log(fs)))
        max_rel_err = float(np.max(np.abs(etas - C_fit * fs**db) / (C_fit * fs**db)))
        eta_mid = float(etas[len(fs) // 2])
        # Verify exact single-freq bound holds at every frequency in the band!
        db_local = np.gradient(np.log(etas), np.log(fs))
        assert np.all(etas <= 1.0 - db_local / kappa + 1e-4)
        print(f"  {label:56s}: f_tmax/f2={mult:4.1f}, max_err={max_rel_err:6.3%}, "
              f"eta(f_mid)={eta_mid:.4f} (sqrt={np.sqrt(eta_mid):.4f})")


def main():
    t0 = time.time()
    xs_p, Rs_p, dR_p = verify_theorem_1()
    verify_theorem_2(xs_p, Rs_p, dR_p)
    verify_theorem_3()
    verify_theorem_4()
    elapsed = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
