#!/usr/bin/env python3
"""
Verification script for PC-000060 (Revised):
Population-Agnostic Energetic, Spectral-Slope, Curvature, Eccentricity, and
Shot-Noise Anisotropy Bounds Separating Astrophysical and Cosmological
Nanohertz Gravitational-Wave Backgrounds.

Uses only Python stdlib, numpy, and scipy. Deterministic (fixed RNG seeds).
No network access.
"""

import time
import numpy as np
from scipy.special import jv, kv, zeta, eval_legendre
from scipy.optimize import brentq, minimize_scalar, linprog
from scipy.integrate import quad, solve_ivp
from scipy.interpolate import PchipInterpolator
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
    fac_rich = 2.0 ** (4.0 / 3.0)
    R_rich_1 = (fac_rich * R_pk_4000 - R_pk_2000) / (fac_rich - 1.0)
    R_rich_2 = (fac_rich * R_pk_8000 - R_pk_4000) / (fac_rich - 1.0)
    assert abs(R_pk_8000 - R_pk_4000) < 1e-5
    assert abs(R_rich_2 - R_rich_1) < 2e-6
    R_peters_max = R_rich_2

    xs_p = np.geomspace(0.05, 100.0, 260)
    Rs_p = np.array([R_peters_exact(x, nmax=2500) for x in xs_p])
    logx_p = np.log(xs_p)
    dR_p = np.gradient(Rs_p, logx_p)
    dbeta_p = dR_p / np.maximum(Rs_p, 1e-30)
    m_main = (xs_p >= 0.3) & (xs_p <= 60.0)
    idx_red = int(np.where(m_main)[0][np.argmin(dbeta_p[m_main])])
    idx_blue = int(np.where(m_main)[0][np.argmax(dbeta_p[m_main])])
    print(f"Universal Peters peak: R_Peters^max = {R_peters_max:.6f} "
          f"(sqrt = {np.sqrt(R_peters_max):.6f}) at x_peak = {x_peak:.4f}")
    print(f"Reddest Peters shoulder: dbeta_min = {dbeta_p[idx_red]:+.4f} "
          f"(gamma_max = {13.0/3.0 - dbeta_p[idx_red]:.4f}) at x = {xs_p[idx_red]:.4f}")
    print(f"Bluest Peters rising edge: dbeta_max = {dbeta_p[idx_blue]:+.4f} "
          f"(gamma_min = {13.0/3.0 - dbeta_p[idx_blue]:.4f}) at x = {xs_p[idx_blue]:.4f}")

    # Spectral-moment inequality check at delta = 0.25, X = 60
    delta_test = 0.25
    xs_int = np.geomspace(1e-2, 60.0, 240)
    Rs_int = np.array([R_peters_exact(x, nmax=1500) for x in xs_int])
    lhs_mom = float(np.trapezoid(Rs_int * (xs_int ** (2.0 / 3.0 - delta_test)), np.log(xs_int)))
    rhs_mom = (60.0 ** (2.0 / 3.0 - delta_test)) / (2.0 / 3.0 - delta_test)
    assert lhs_mom < rhs_mom
    print(f"Spectral-moment check (delta=0.25, X=60): Peters={lhs_mom:.5f} <= CircVac={rhs_mom:.5f} (ratio={lhs_mom/rhs_mom:.5f})")

    # 1d. Absolute trajectory-free ceiling R_abs and optimal harmonic eccentricities e_n^*
    N_cut = 300
    Ms = np.zeros(N_cut)
    e_stars = np.zeros(N_cut)
    for n in range(1, N_cut + 1):
        if n == 2:
            Ms[n - 1] = 1.0
            e_stars[n - 1] = 0.0
        elif n == 1:
            res = minimize_scalar(
                lambda e: -g_peters(1, e) / F_peters(e), bounds=(0.0, 0.99),
                method="bounded", options={"xatol": 1e-12}
            )
            Ms[n - 1] = -res.fun
            e_stars[n - 1] = res.x
        else:
            lu_c = (-2.0 / 3.0) * np.log(n)
            res = minimize_scalar(
                lambda lu: -g_peters(n, 1.0 - np.exp(lu)) / F_peters(1.0 - np.exp(lu)),
                bounds=(max(-20.0, lu_c - 3.0), min(-1e-7, lu_c + 3.0)),
                method="bounded", options={"xatol": 1e-12}
            )
            Ms[n - 1] = -res.fun
            e_stars[n - 1] = 1.0 - np.exp(res.x)

    # Verify strict monotonicity of e_n^* for n >= 2
    assert np.all(np.diff(e_stars[1:]) > 0.0), "e_n^* must be strictly increasing for n >= 2"

    ns_cut = np.arange(1, N_cut + 1, dtype=float)
    partial_abs = float(np.sum((2.0 / ns_cut) ** (2.0 / 3.0) * Ms))
    c_N = float(N_cut * Ms[-1])
    tail_asymp = (2.0 ** (2.0 / 3.0)) * c_Mn_asymp * float(zeta(5.0 / 3.0, N_cut + 1))
    tail_upper = (2.0 ** (2.0 / 3.0)) * c_N * float(zeta(5.0 / 3.0, N_cut + 1))
    R_abs = partial_abs + 0.5 * (tail_asymp + tail_upper)
    R_dec_sup = R_abs - (2.0 ** (2.0 / 3.0)) * Ms[0]
    assert abs(tail_upper - tail_asymp) < 5e-4
    print(f"Absolute trajectory-free ceiling: R_abs = {R_abs:.6f} "
          f"(sqrt = {np.sqrt(R_abs):.6f}; tail bracket [{partial_abs+tail_asymp:.6f}, {partial_abs+tail_upper:.6f}])")
    print(f"Circularizing (de/df_orb <= 0) supremum: R_dec^sup = R_abs - 2^(2/3)*M_1 = {R_dec_sup:.6f} "
          f"(sqrt = {np.sqrt(R_dec_sup):.6f})")

    # 1e. Constructive smooth C^1 arbitrary and circularizing e(f_orb) realizing R > 2.16 at dbeta = 0
    #     AND realizing arbitrary tilt dbeta in R (addressing Reviewer Request 2!)
    N_int = 200
    us_nodes = 1.0 / np.arange(N_int, 0, -1, dtype=float)  # strictly increasing u_n = f*/n
    es_all = e_stars[:N_int][::-1]
    e_arb_fn = PchipInterpolator(
        np.concatenate([[0.0], us_nodes, [2.0]]),
        np.concatenate([[es_all[0]], es_all, [es_all[-1]]]),
    )
    es_dec = es_all.copy()
    es_dec[-1] = 0.0  # e(f*/1) = 0 so e(u) is monotonically non-increasing (circularizing)
    e_dec_fn = PchipInterpolator(
        np.concatenate([[0.0], us_nodes, [2.0]]),
        np.concatenate([[es_dec[0]], es_dec, [0.0]]),
    )
    # Verify e_dec_fn is strictly non-increasing everywhere on (0, 2)
    u_chk = np.linspace(1e-4, 1.5, 5000)
    assert np.all(np.diff(e_dec_fn(u_chk)) <= 1e-12), "Circularizing e(u) must be non-increasing!"

    def eval_R_db(e_fn, n_eval=250):
        ns_e = np.arange(1, n_eval + 1, dtype=float)
        def R_at(f):
            es = np.clip(e_fn(f / ns_e), 0.0, 1.0 - 1e-12)
            return float(np.sum((2.0 / ns_e) ** (2.0 / 3.0) * g_peters(ns_e, es) / F_peters(es)))
        R0 = R_at(1.0)
        h = 1e-5
        dR = (R_at(np.exp(h)) - R_at(np.exp(-h))) / (2.0 * h)
        return R0, dR / R0

    R_arb_c1, db_arb_c1 = eval_R_db(e_arb_fn)
    R_dec_c1, db_dec_c1 = eval_R_db(e_dec_fn)
    assert R_arb_c1 > 2.16 and abs(db_arb_c1) < 1e-7
    assert R_dec_c1 > 2.15 and abs(db_dec_c1) < 1e-7
    print(f"Smooth C^1 arbitrary e(f_orb) (N={N_int}):       R(f*) = {R_arb_c1:.6f}, dbeta(f*) = {db_arb_c1:+.2e}")
    print(f"Smooth C^1 circularizing (de/df<=0, N={N_int}): R(f*) = {R_dec_c1:.6f}, dbeta(f*) = {db_dec_c1:+.2e}")

    # Demonstrate smooth circularizing e(f_orb) realizing R > 2.14 at ANY desired tilt (e.g. gamma=3.2 & gamma=5.33)
    # Perturb n=3: e(u_3) = e_3^* +/- delta with a smooth monotone tanh ramp at u_3 inside (u_4, u_2)
    def build_tilted_circularizing(delta_e3, target_db):
        u3 = 1.0 / 3.0
        e3_val = e_stars[2] + delta_e3
        # Compute p_3'(e3_val) numerically
        he = 1e-6
        dp3 = (g_peters(3, e3_val + he) / F_peters(e3_val + he)
               - g_peters(3, e3_val - he) / F_peters(e3_val - he)) / (2.0 * he)
        # Estimate R0 with perturbed e3
        R_est = R_dec_c1 + (2.0 / 3.0) ** (2.0 / 3.0) * (
            g_peters(3, e3_val) / F_peters(e3_val) - Ms[2]
        )
        # Need (2/3)^(2/3) * dp3 * u3 * e'(u3) = target_db * R_est
        req_eprime = (target_db * R_est) / (((2.0 / 3.0) ** (2.0 / 3.0)) * dp3 * u3)
        assert req_eprime < 0.0, "Must have negative slope for circularizing trajectory"
        # Smooth monotone step inside [u3 - du, u3 + du] jumping from e_hi to e_lo across u3
        e_hi = min(e_stars[3] - 1e-3, e3_val + 0.04)
        e_lo = max(1e-3, e3_val - 0.04)
        amp = min(e_hi - e3_val, e3_val - e_lo)
        # On [u3 - du, u3 + du]: e(u) = e3_val - amp * tanh(alpha * (u - u3))
        # Slope at u3 is -amp * alpha = req_eprime => alpha = -req_eprime / amp
        alpha = -req_eprime / amp
        # Base nodes for n != 3; replace interval around u3 cleanly
        du = min(0.03, 12.0 / alpha)
        u_L, u_R = u3 - du, u3 + du
        assert u_L > 0.25 + 1e-3 and u_R < 0.5 - 1e-3
        # Build piecewise-smooth monotone function: PCHIP outside [u_L, u_R], tanh inside
        us_sub = np.delete(us_nodes, -3)  # remove n=3 node (index -3)
        es_sub = np.delete(es_dec, -3)
        us_aug = np.sort(np.concatenate([[0.0], us_sub, [u_L, u_R, 2.0]]))
        es_aug = np.zeros_like(us_aug)
        for j, u in enumerate(us_aug):
            if u == u_L:
                es_aug[j] = e3_val + amp * np.tanh(alpha * du)
            elif u == u_R:
                es_aug[j] = e3_val - amp * np.tanh(alpha * du)
            elif u == 0.0:
                es_aug[j] = es_dec[0]
            elif u == 2.0:
                es_aug[j] = 0.0
            else:
                k_idx = np.argmin(np.abs(us_sub - u))
                es_aug[j] = es_sub[k_idx]
        pchip_outer = PchipInterpolator(us_aug, es_aug)

        def e_tilted(u):
            u_a = np.asarray(u, dtype=float)
            out = pchip_outer(u_a)
            m = (u_a >= u_L) & (u_a <= u_R)
            if np.any(m):
                out[m] = e3_val - amp * np.tanh(alpha * (u_a[m] - u3))
            return out

        # Verify monotonicity across the whole domain
        assert np.all(np.diff(e_tilted(np.linspace(1e-4, 1.5, 8000))) <= 1e-12)
        return eval_R_db(e_tilted)

    R_blue_c1, db_blue_c1 = build_tilted_circularizing(+0.02, 13.0 / 3.0 - 3.2)
    R_red_c1, db_red_c1 = build_tilted_circularizing(-0.02, -1.0)
    assert R_blue_c1 > 2.14 and abs(db_blue_c1 - (13.0 / 3.0 - 3.2)) < 2e-3
    assert R_red_c1 > 2.14 and abs(db_red_c1 - (-1.0)) < 2e-3
    print(f"Smooth circularizing blue tilt (gamma=3.20):    R(f*) = {R_blue_c1:.6f}, dbeta(f*) = {db_blue_c1:+.4f}")
    print(f"Smooth circularizing red tilt  (gamma=5.33):    R(f*) = {R_red_c1:.6f}, dbeta(f*) = {db_red_c1:+.4f}")

    # 1f. Monotone non-decreasing eccentricity bound (e_1 >= e_2 >= e_3 >= ...) via DP + tail bound
    es_dp = np.concatenate([np.linspace(0.0, 0.94, 471), np.linspace(0.942, 0.99, 25)])
    N_dp = 250
    tail_dp_ub = (2.0 ** (2.0 / 3.0)) * float(N_cut * Ms[-1]) * float(zeta(5.0 / 3.0, N_dp + 1))
    dp = np.zeros(len(es_dp))
    ns_tail_check = np.arange(N_dp + 1, 1500, dtype=float)
    for j, ee in enumerate(es_dp):
        if ee == 0.0:
            dp[j] = 0.0
        elif ee <= 0.94:
            dp[j] = float(np.sum((2.0 / ns_tail_check) ** (2.0 / 3.0) * g_peters(ns_tail_check, ee) / F_peters(ee)))
        else:
            dp[j] = tail_dp_ub
    for n in range(N_dp, 0, -1):
        w_n = (2.0 / n) ** (2.0 / 3.0) * g_peters(n, es_dp) / F_peters(es_dp)
        dp = np.maximum.accumulate(w_n + dp)
    R_nondec_dp = float(dp[-1])
    R_nondec_ref = 1.0 + (2.0 ** (2.0 / 3.0)) * Ms[0]
    assert abs(R_nondec_dp - R_nondec_ref) < 1e-7
    print(f"Monotone non-decreasing e(f_orb) ceiling (DP + tail): R_nondec = 1 + 2^(2/3)*M_1 = "
          f"{R_nondec_ref:.7f} (sqrt = {np.sqrt(R_nondec_ref):.7f})")

    # 1g. Tightened trajectory-free broadband logarithmic average bound over [f1, f2]
    # Exact step-envelope constant: C_band = sum_{k=2}^inf (2/k)^(2/3) * ln(k/(k-1))
    N_cb = 200000
    ks_cb = np.arange(2, N_cb + 1, dtype=float)
    C_band_tight = float(
        np.sum((2.0 / ks_cb) ** (2.0 / 3.0) * np.log(ks_cb / (ks_cb - 1.0)))
        + (2.0 ** (2.0 / 3.0)) * float(zeta(5.0 / 3.0, N_cb + 1))
    )
    rho_cross = float(np.exp(C_band_tight / (R_abs - 1.0)))
    print(f"Tightened trajectory-free broadband constant: C_band = {C_band_tight:.6f} "
          f"(beats R_abs={R_abs:.4f} for f2/f1 > {rho_cross:.3f})")
    print("Broadband logarithmic-average Peters ceiling vs tightened trajectory-free bound:")
    for ratio in [2.0, 5.0, 10.0, 14.0, 30.0]:
        w = np.log(ratio)
        best_avg = 0.0
        for x1 in np.geomspace(0.5, 15.0, 200):
            grid = np.linspace(np.log(x1), np.log(x1) + w, 250)
            vals = np.interp(grid, logx_p, Rs_p, left=0.0, right=1.0)
            avg = float(np.trapezoid(vals, grid) / w)
            if avg > best_avg:
                best_avg = avg
        bound_free = 1.0 + C_band_tight / w
        assert best_avg <= bound_free
        print(f"  f2/f1={ratio:4.1f}: R_bar_Peters^max = {best_avg:.5f} (sqrt={np.sqrt(best_avg):.5f}), "
              f"trajectory-free <= {bound_free:.5f} (sqrt={np.sqrt(bound_free):.5f})")

    # 1h. Phinney-Mingarelli exact identity & Mingarelli (2026 v2) scaling consistency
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
    # Mingarelli v2 (arXiv:2601.18859v2, Eqs. 10-11 & Table IV):
    A_bench_v2 = 2.11
    A_1gen_v2 = A_bench_v2 * np.sqrt(1.05 * 1.12)
    A_ceil_v2 = A_bench_v2 * np.sqrt(1.05 * 1.12 * 2.70)
    assert abs(A_1gen_v2 - 2.29) < 0.01
    assert abs(A_ceil_v2 - 3.76) < 0.01
    print(f"Phinney-Mingarelli exact identity (M=1e9 Msun, q=1, eps=1/48): A = {A_ming:.6e} "
          f"(rel diff = {abs(A_ming-A_phin)/A_phin:.2e})")
    print(f"Mingarelli v2 (arXiv:2601.18859v2) consistency: bench={A_bench_v2:.2f}e-15, "
          f"1-gen max={A_1gen_v2:.2f}e-15, ceiling={A_ceil_v2:.2f}e-15")

    return xs_p, Rs_p, dR_p, R_abs, R_arb_c1


# =============================================================================
# Section 2: Theorem 2 — Slope-Dependent Ceilings, Sampled Dynamical Hull vs
#            Arbitrary-e Bounds, and Mingarelli v2 Observational Tables
# =============================================================================

def verify_theorem_2(xs_p, Rs_p, dR_p, R_abs, R_arb_c1):
    print("\n" + "=" * 78)
    print("THEOREM 2: SLOPE-DEPENDENT CEILINGS, DYNAMICAL HULL vs ARB-e, MINGARELLI v2")
    print("=" * 78)

    # 2a. Verify single-frequency & finite-band logistic bounds on 1,500 random mixtures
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
            assert eta1 <= 1.0 - db1 / kappa_max + 1e-12
            db_bar = np.log(eta2 / eta1) / np.log(f2 / f1)
            q_max = (f2 / f1) ** kappa_max
            q_obs = (f2 / f1) ** db_bar
            eta1_ub = (q_max - q_obs) / (q_obs * (q_max - 1.0))
            eta2_ub = (q_max - q_obs) / (q_max - 1.0)
            eta_geom_ub = ((f2 / f1) ** (-0.5 * db_bar)) * (q_max - q_obs) / (q_max - 1.0)
            assert eta1 <= eta1_ub + 1e-12
            assert eta2 <= eta2_ub + 1e-12
            assert np.sqrt(eta1 * eta2) <= eta_geom_ub + 1e-12

    # Exact saturation check
    f1, f2 = 1.0, 5.0
    kappa_s = 10.0 / 3.0
    db_32 = 13.0 / 3.0 - 3.2
    q_max = (f2 / f1) ** kappa_s
    q_obs = (f2 / f1) ** db_32
    ft_sat = f1 * ((q_obs - 1.0) / (1.0 - q_obs / q_max)) ** (1.0 / kappa_s)
    eta1_sat = 1.0 / (1.0 + (ft_sat / f1) ** kappa_s)
    eta2_sat = 1.0 / (1.0 + (ft_sat / f2) ** kappa_s)
    eta_geom_5_103 = ((f2 / f1) ** (-0.5 * db_32)) * (q_max - q_obs) / (q_max - 1.0)
    assert abs(np.sqrt(eta1_sat * eta2_sat) - eta_geom_5_103) < 1e-12
    print("Verified single-freq and finite-band logistic bounds across 1,500 random mixtures + exact saturation.")

    # Circular environmentally hardened ceilings scaled to Mingarelli v2 (A_ceil = 3.76e-15, A_bench = 2.11e-15)
    A_ceil_v2 = 3.76
    A_bench_v2 = 2.11
    A_szq24 = 2.05
    for g_label, gam in [("gamma = 3.20 (NG15 DMX median)", 3.20),
                         ("gamma = 3.51 (NG15 CNM median)", 3.51)]:
        db_t = 13.0 / 3.0 - gam
        print(f"\nCircular environmentally hardened strain ceiling at {g_label} "
              f"[A_ceil={A_ceil_v2:.2f}e-15 | A_bench={A_bench_v2:.2f}e-15]:")
        for label, kap in [("Gas disk (kappa=7/3)", 7.0 / 3.0),
                           ("Const t_env (kappa=8/3)", 8.0 / 3.0),
                           ("Stellar scattering (kappa=10/3)", 10.0 / 3.0)]:
            s_pt = np.sqrt(1.0 - db_t / kap)
            qm5, qo5 = 5.0**kap, 5.0**db_t
            s_5 = np.sqrt((5.0 ** (-0.5 * db_t)) * (qm5 - qo5) / (qm5 - 1.0))
            qm14, qo14 = 14.0**kap, 14.0**db_t
            s_14 = np.sqrt((14.0 ** (-0.5 * db_t)) * (qm14 - qo14) / (qm14 - 1.0))
            print(f"  {label:32s}: 1-freq={s_pt:.4f} ({A_ceil_v2*s_pt:.2f}/{A_bench_v2*s_pt:.2f}), "
                  f"5-bin={s_5:.4f} ({A_ceil_v2*s_5:.2f}/{A_bench_v2*s_5:.2f}), "
                  f"14-bin={s_14:.4f} ({A_ceil_v2*s_14:.2f}/{A_bench_v2*s_14:.2f})")

    # 2b. Sampled Dynamical Convex Hull H_dyn (pure Peters + circular env + coupled ODEs with K_* in [-2, +1])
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

    m_p = (xs_p >= 0.3) & (xs_p <= 60.0)
    pts_peters = np.vstack([[0.0, 0.0], [1.0, 0.0], np.column_stack([Rs_p[m_p], dR_p[m_p]])])
    R_c = np.linspace(0.0, 1.0, 200)
    pts_list = [pts_peters, np.column_stack([R_c, (10.0 / 3.0) * R_c * (1.0 - R_c)])]
    for e_init in [0.5, 0.9, 0.99, 0.999]:
        for K_star in [-2.0, -0.5, 0.0, 0.2, 0.4, 1.0]:
            Rc, dRc = solve_coupled(10.0 / 3.0, K_star, e_init)
            assert np.max(Rc) <= 1.6335, f"Coupled ODE exceeded Peters peak at K*={K_star}, e0={e_init}"
            pts_list.append(np.column_stack([Rc, dRc]))
    for e_init in [0.9, 0.99]:
        for K_star in [-1.0, 0.0, 0.4]:
            Rc, dRc = solve_coupled(7.0 / 3.0, K_star, e_init)
            assert np.max(Rc) <= 1.6335
            pts_list.append(np.column_stack([Rc, dRc]))

    hull_peters = ConvexHull(pts_peters)
    hull_dyn = ConvexHull(np.vstack(pts_list))

    def max_R_ray(hull, db):
        rmax = np.inf
        for A, B, C in hull.equations:
            denom = A + B * db
            if denom > 1e-12:
                rmax = min(rmax, -C / denom)
        return max(0.0, float(rmax))

    print("\nSampled Dynamical Convex-Hull Frontier R_max(dbeta) vs Arbitrary-e Ceiling R_abs:")
    print("  dbeta  | gamma | Circ(7/3) | Circ(10/3) | PurePeters | DynHull(ODE) | Arb-e(R_abs)")
    for db in [-0.4, 0.0, 0.5, 13.0 / 3.0 - 3.51, 1.0, 13.0 / 3.0 - 3.2, 1.5, 2.0, 2.5, 3.0]:
        rc73 = max(0.0, 1.0 - max(0.0, db) / (7.0 / 3.0)) if db >= 0 else np.nan
        rc103 = max(0.0, 1.0 - max(0.0, db) / (10.0 / 3.0)) if db >= 0 else np.nan
        rp = max_R_ray(hull_peters, db)
        rj = max_R_ray(hull_dyn, db)
        if -0.4 <= db <= 2.5:
            assert abs(rp - rj) < 2e-3, f"DynHull departed from Peters at dbeta={db}: {rp} vs {rj}"
        rc73_s = f"{rc73:9.5f}" if not np.isnan(rc73) else "      ---"
        rc103_s = f"{rc103:10.5f}" if not np.isnan(rc103) else "       ---"
        print(f"  {db:+6.3f} | {13/3-db:5.2f} | {rc73_s} | {rc103_s} | {rp:10.5f} | {rj:12.5f} | {R_abs:12.5f}")

    # 2c. Exact minimum cosmological fraction f_cosmo^min (over ALL causal spectra beta_c <= 3)
    def f_cosmo_min_circ(r_tot, db_tot, kappa, db_c_max=7.0 / 3.0):
        if r_tot <= 1.0 + 1e-12 and db_tot <= kappa * (1.0 - r_tot) + 1e-12:
            return 0.0
        u_hi = min(1.0, 1.0 / r_tot)
        a_q = kappa * r_tot
        b_q = -(kappa - db_c_max)
        c_q = db_tot - db_c_max
        disc = b_q**2 - 4.0 * a_q * c_q
        if disc < 0.0:
            return 1.0
        u_plus = (-b_q + np.sqrt(disc)) / (2.0 * a_q)
        u_max = max(0.0, min(u_hi, u_plus))
        fc_sol = 1.0 - u_max
        x_sol = u_max * r_tot
        assert x_sol <= 1.0 + 1e-10
        assert r_tot * (db_tot - fc_sol * db_c_max) <= kappa * x_sol * (1.0 - x_sol) + 1e-9
        return float(fc_sol)

    def f_cosmo_min_hull(r_tot, db_tot, hull, db_c_max=7.0 / 3.0):
        def feasible(fc):
            x = (1.0 - fc) * r_tot
            y_lo = r_tot * (db_tot - fc * db_c_max)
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

    def f_cosmo_min_arbe(r_tot):
        # For arbitrary smooth e(f_orb), closure of achievable (R, dbeta) is [0, R_abs] x R,
        # so SMBHBs can supply up to R_abs at any tilt!
        return float(max(0.0, 1.0 - R_abs / r_tot))

    # Frequency conversion helper: A_eff(f) = A_yr * (f / f_yr)^(dbeta / 2)
    f_yr_nHz = 1e9 / (365.25 * 86400.0)  # 31.6881 nHz
    def Aeff_at(A_yr, gam, f_nHz):
        return A_yr * ((f_nHz / f_yr_nHz) ** (0.5 * (13.0 / 3.0 - gam)))

    f_ng15_24 = f_yr_nHz * ((2.40 / 6.40) ** (2.0 / (13.0 / 3.0 - 3.20)))
    A_cnm_yr = 10.0 ** (-14.33 + 15.0)   # 4.677e-15 (Agarwal et al. 2026)
    f_cnm_21 = f_yr_nHz * ((2.10 / A_cnm_yr) ** (2.0 / (13.0 / 3.0 - 3.51)))
    A_ppta_yr = 10.0 ** (-14.50 + 15.0)  # 3.162e-15 (Reardon et al. 2023)
    f_ppta_204 = f_yr_nHz * ((2.04 / A_ppta_yr) ** (2.0 / (13.0 / 3.0 - 3.87)))
    assert abs(f_ng15_24 - 5.613) < 0.01
    print(f"\nExact pivot frequencies: NG15 DMX (A_yr=6.40, g=3.20) -> A_eff=2.40 at f={f_ng15_24:.3f} nHz; "
          f"NG15 CNM (A_yr={A_cnm_yr:.2f}, g=3.51) -> A_eff=2.10 at f={f_cnm_21:.3f} nHz; "
          f"PPTA DR3 (A_yr={A_ppta_yr:.2f}, g=3.87) -> A_eff=2.04 at f={f_ppta_204:.3f} nHz")

    print("\nSingle-Frequency f_cosmo^min (ALL causal beta_c <= 3) — UPDATED TO MINGARELLI v2:")
    print("  Scenario                               |   f_*   | A_eff | gamma | A_ref | r_tot | C(7/3) | C(10/3) | DynHull | Arb-e")
    scenarios = [
        # Block A: Mingarelli v2 LM24 Physical Ceiling (3.76e-15; 90% CI lower bound 3.20e-15)
        ("NG15 DMX fixed (LM24 ceil)",            "all f",  2.40, 13/3, 3.76),
        ("NG15 DMX free (LM24 ceil)",             "5.61nHz", 2.40, 3.20, 3.76),
        ("NG15 DMX free (LM24 ceil, 5b-geom)",    "4.47nHz", Aeff_at(6.40, 3.20, np.sqrt(20.0)), 3.20, 3.76),
        ("NG15 DMX free (LM24 ceil, f5)",         "10.0nHz", Aeff_at(6.40, 3.20, 10.0), 3.20, 3.76),
        ("NG15 DMX free (LM24 ceil, f_yr)",       "31.7nHz", 6.40, 3.20, 3.76),
        ("NG15 DMX fixed (LM24 -90% ceil)",       "all f",  2.40, 13/3, 3.20),
        ("NG15 DMX free (LM24 -90% ceil)",        "5.61nHz", 2.40, 3.20, 3.20),
        ("NG15 CNM fixed (LM24 ceil)",            "all f",  2.10, 13/3, 3.76),
        ("NG15 CNM free (LM24 ceil)",             "4.53nHz", 2.10, 3.51, 3.76),
        ("NG15 CNM free (LM24 ceil, f5)",         "10.0nHz", Aeff_at(A_cnm_yr, 3.51, 10.0), 3.51, 3.76),
        ("NG15 CNM free (LM24 ceil, f_yr)",       "31.7nHz", A_cnm_yr, 3.51, 3.76),
        ("PPTA DR3 fixed (LM24 ceil)",            "all f",  2.04, 13/3, 3.76),
        ("PPTA DR3 free (LM24 ceil)",             "4.78nHz", 2.04, 3.87, 3.76),
        ("Dai+26 unif-A^2 fixed (LM24 ceil)",     "all f",  1.70, 13/3, 3.76),
        # Block B: Mingarelli v2 LM24 Benchmark (2.11e-15, f_merge=1) & SZQ24 VDF Ceiling (2.05e-15)
        ("NG15 DMX fixed (LM24 bench, fm=1)",     "all f",  2.40, 13/3, 2.11),
        ("NG15 DMX free (LM24 bench, fm=1)",      "5.61nHz", 2.40, 3.20, 2.11),
        ("NG15 CNM fixed (LM24 bench, fm=1)",     "all f",  2.10, 13/3, 2.11),
        ("NG15 CNM free (LM24 bench, fm=1)",      "4.53nHz", 2.10, 3.51, 2.11),
        ("NG15 DMX fixed (SZQ24 VDF ceil)",       "all f",  2.40, 13/3, 2.05),
        ("NG15 DMX free (SZQ24 VDF ceil)",        "5.61nHz", 2.40, 3.20, 2.05),
        ("NG15 CNM fixed (SZQ24 VDF ceil)",       "all f",  2.10, 13/3, 2.05),
        ("NG15 CNM free (SZQ24 VDF ceil)",        "4.53nHz", 2.10, 3.51, 2.05),
    ]
    for name, fstr, Aeff, gam, Ac in scenarios:
        r = (Aeff / Ac) ** 2
        db = 13.0 / 3.0 - gam
        fc73 = f_cosmo_min_circ(r, db, 7.0 / 3.0)
        fc103 = f_cosmo_min_circ(r, db, 10.0 / 3.0)
        fcdyn = f_cosmo_min_hull(r, db, hull_dyn)
        fcarb = f_cosmo_min_arbe(r)
        assert fcarb <= fcdyn + 1e-6 <= fc103 + 1e-6 <= fc73 + 1e-6
        print(f"  {name:38s} | {fstr:7s} | {Aeff:5.2f} | {gam:5.2f} | {Ac:5.2f} | {r:5.2f} | "
              f"{fc73:6.3f} | {fc103:7.3f} | {fcdyn:7.3f} | {fcarb:5.3f}")

    # Assert Reviewer Request 1 key check: with 3.76e-15 and A_eff = 2.40e-15, all single-freq f_cosmo^min == 0
    for gam in [13.0 / 3.0, 3.20]:
        r_chk = (2.40 / 3.76) ** 2
        db_chk = 13.0 / 3.0 - gam
        assert f_cosmo_min_circ(r_chk, db_chk, 7.0 / 3.0) == 0.0
        assert f_cosmo_min_circ(r_chk, db_chk, 10.0 / 3.0) == 0.0
        assert f_cosmo_min_hull(r_chk, db_chk, hull_dyn) == 0.0
        assert f_cosmo_min_arbe(r_chk) == 0.0

    # Assert Reviewer Request 2 historical v1 comparison check (A_ceil=1.60, A_eff=2.40, gamma=13/3)
    r_v1 = (2.40 / 1.60) ** 2
    fc_v1_dyn = f_cosmo_min_hull(r_v1, 0.0, hull_dyn)
    fc_v1_arbe = f_cosmo_min_arbe(r_v1)
    fc_v1_c1 = max(0.0, 1.0 - R_arb_c1 / r_v1)
    assert abs(fc_v1_dyn - 0.274) < 2e-3
    assert fc_v1_c1 < 0.04 and abs(fc_v1_arbe - 0.0154) < 1e-3
    print(f"\nHistorical v1 diagnostic check (A_ceil=1.60, A_eff=2.40, g=13/3): "
          f"DynHull={fc_v1_dyn:.3f}, SmoothArb(N=200)={fc_v1_c1:.3f}, Arb-e(R_abs)={fc_v1_arbe:.3f}")

    # 2d. Finite-band circular comparison & slope-dependent inflation of Mingarelli v2 f_merge
    print("\nFinite-Band Circular Analysis & Merger-Factor Inflation (relative to LM24 A_bench=2.11e-15):")
    for label, A_yr, gam, f1, f2 in [
        ("NG15 DMX 5-bin [2,10] nHz (g=3.20)", 6.40, 3.20, 2.0, 10.0),
        ("NG15 DMX 14-bin [2,28] nHz (g=3.20)", 6.40, 3.20, 2.0, 28.0),
        ("NG15 CNM 5-bin [2,10] nHz (g=3.51)", A_cnm_yr, 3.51, 2.0, 10.0),
        ("NG15 CNM 14-bin [2,28] nHz (g=3.51)", A_cnm_yr, 3.51, 2.0, 28.0),
    ]:
        rho = f2 / f1
        fg = np.sqrt(f1 * f2)
        Ag = Aeff_at(A_yr, gam, fg)
        db = 13.0 / 3.0 - gam
        r_ceil = (Ag / A_ceil_v2) ** 2
        r_bench = (Ag / A_bench_v2) ** 2
        eta_g_73 = (rho ** (-0.5 * db)) * (rho ** (7.0 / 3.0) - rho**db) / (rho ** (7.0 / 3.0) - 1.0)
        eta_g_103 = (rho ** (-0.5 * db)) * (rho ** (10.0 / 3.0) - rho**db) / (rho ** (10.0 / 3.0) - 1.0)
        fm_73 = r_bench / eta_g_73
        fm_103 = r_bench / eta_g_103
        viol_ceil_73 = r_ceil > eta_g_73
        viol_ceil_103 = r_ceil > eta_g_103
        print(f"  {label:38s}: f_geom={fg:4.2f}nHz, A_geom={Ag:4.2f}e-15, r_ceil={r_ceil:.3f} vs "
              f"eta_max(7/3,10/3)=({eta_g_73:.3f},{eta_g_103:.3f}) [viol=({viol_ceil_73},{viol_ceil_103})], "
              f"f_merge^min=({fm_73:.2f},{fm_103:.2f})")

    return hull_dyn


# =============================================================================
# Section 3: Theorem 3 — 2D Poisson-Chernoff & 3D Euclidean Pareto-Cone Bounds
# =============================================================================

def verify_theorem_3():
    print("\n" + "=" * 78)
    print("THEOREM 3: POISSON-CHERNOFF & 3D EUCLIDEAN PARETO-CONE ANISOTROPY BOUNDS")
    print("=" * 78)

    # 3a. Verify analytical tangency lemma
    us = np.concatenate([np.linspace(0.0, 3.0, 5000), np.geomspace(3.0, 200.0, 1000)])
    for R in [1.05, 1.29, 1.37, 1.5, 2.0, 2.25, 3.0, 5.0, 10.0]:
        a = 2.0 * np.log(R) - 1.0 + 1.0 / R
        b = np.log(R) - 1.0 + 1.0 / R
        gs = np.expm1(a * us - b * us**2) - (R - 1.0) * us
        assert np.max(gs) <= 1e-13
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
    print("  [Note: R=1.294 = (2.40/2.11)^2 (LM24 bench); R=1.371 = (2.40/2.05)^2 (SZQ24 ceil);")
    print("         R=2.25-4.00 = environmentally suppressed or high-f blue-tilted regimes]")
    print("  A_UL |    R  | sqrt(R) | WorstAtom(Exact) | Thm3a(GenPois) | Thm3b(3D-Eucl)")
    for A_ul in [0.20, 0.10, 0.05]:
        Nmin = int(np.ceil(1.0 / A_ul))
        for R in [1.294, 1.371, 1.50, 2.00, 2.25, 3.00, 4.00]:
            p_atom = float(poisson.sf(Nmin - 1, Nmin / R))
            p_gen = bound_general_poisson(R, A_ul)
            p_eucl = bound_eucl_cone(R, A_ul)
            assert p_atom <= p_gen + 1e-12
            assert p_eucl <= p_gen + 1e-12
            print(f"  {A_ul:4.2f} | {R:5.3f} | {np.sqrt(R):7.3f} | "
                  f"{p_atom:16.4e} | {p_gen:14.4e} | {p_eucl:14.4e}")

    # 3c. Flat-LCDM check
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

    # 3d. Monte Carlo verification (R = 2.25 and R = 1.371 at A_UL = 0.20) + sky-variance identity
    rng = np.random.default_rng(42)
    n_mc = 100000
    for R_mc, r_tag in [(1.371, "SZQ24"), (2.25, "Env/Suppr")]:
        p_eucl_mc = bound_eucl_cone(R_mc, 0.20)
        print(f"\nMonte Carlo verification (N_mc = 100,000; R = {R_mc:.3f} [{r_tag}], A_UL = 0.20):")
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
            p_X = float(np.mean(X >= R_mc))
            p_j = float(np.mean((X >= R_mc) & (A_shot <= 0.20)))
            assert p_j < p_eucl_mc
            print(f"  x_min={x_min:5.3f} (N0={1/(3*x_min):6.1f}): P(X>={R_mc:.3f})={p_X:.4e}, "
                  f"P(joint)={p_j:.4e} < Thm3b({p_eucl_mc:.4e})")

    # Exact sky-position variance identity
    xs_fix = np.array([0.45, 0.25, 0.15, 0.10, 0.05])
    X_f, Y_f, Z4_f = np.sum(xs_fix), np.sum(xs_fix**2), np.sum(xs_fix**4)
    M_modes = 48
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
    print(f"\nExact sky-variance check (l=1..6, M=48): E[A_bb]={mean_mc:.5f} (exact {Y_f/X_f**2:.5f}), "
          f"Var[A_bb]={var_mc:.6f} (exact {var_exact:.6f})")


# =============================================================================
# Section 4: Theorem 4 — Exact Spectral Curvature Ceiling, Stieltjes
#            Obstruction, and Primal-Dual LP Power-Law Mimicry Frontier
# =============================================================================

def verify_theorem_4(xs_p, Rs_p):
    print("\n" + "=" * 78)
    print("THEOREM 4: EXACT CURVATURE CEILING & PRIMAL-DUAL LP POWER-LAW FRONTIER")
    print("=" * 78)

    # 4a. Exact variable-kappa single-frequency curvature bound & zero-curvature ceiling
    #     d^2(ln eta_bar)/d(ln f)^2 <= kappa_max * dbeta * (1 - s - (1 + s)*eta_bar)/(1 - eta_bar)
    rng = np.random.default_rng(777)
    for kappa_max in [7.0 / 3.0, 10.0 / 3.0]:
        max_gap = -1e9
        for _ in range(2500):
            m = 10
            ws = rng.dirichlet(np.ones(m))
            etas = rng.uniform(0.0, 1.0, size=m)
            ks = rng.uniform(0.0, kappa_max, size=m)
            eta_bar = float(np.sum(ws * etas))
            db = float(np.sum(ws * ks * etas * (1.0 - etas)) / eta_bar)
            d2eta = float(np.sum(ws * (ks**2) * etas * (1.0 - etas) * (1.0 - 2.0 * etas)))
            curv = d2eta / eta_bar - db**2
            s = db / kappa_max
            ub = kappa_max * db * (1.0 - s - (1.0 + s) * eta_bar) / (1.0 - eta_bar)
            assert curv <= ub + 1e-11, f"Curvature bound violated: {curv} > {ub}"
            max_gap = max(max_gap, curv - ub)
        assert max_gap <= 1e-11

    print("Verified exact variable-kappa curvature bound across 5,000 random mixtures.")
    print("\nExact Single-Frequency Zero-Curvature Ceiling eta_max^zc = (1-s)/(1+s) vs Thm 2 (1-s):")
    print("  Case                              | Thm2 (1-s) | ZeroCurv | sqrt(ZC) | A_zc (3.76) | Curv_max(mid)")
    for label, db, kap in [
        ("NG15 CNM g=3.51, stellar k=10/3", 13.0 / 3.0 - 3.51, 10.0 / 3.0),
        ("NG15 DMX g=3.20, stellar k=10/3", 13.0 / 3.0 - 3.20, 10.0 / 3.0),
        ("NG15 DMX g=3.20, gas k=7/3",      13.0 / 3.0 - 3.20, 7.0 / 3.0),
        ("Causal FOPT b=3.0, stellar 10/3", 7.0 / 3.0,         10.0 / 3.0),
    ]:
        s = db / kap
        eta_t2 = 1.0 - s
        eta_zc = (1.0 - s) / (1.0 + s)
        # Verify exact 2-atom saturation at eta_zc AND at midpoint eta_mid = 0.5*(eta_zc + eta_t2)
        for eta_target, expected_curv_zero in [(eta_zc, True), (0.5 * (eta_zc + eta_t2), False)]:
            eta_star = s * eta_target / (1.0 - eta_target)
            w2 = (1.0 - eta_target) / (1.0 - eta_star)
            w1 = 1.0 - w2
            assert 0.0 <= w1 <= 1.0 and 0.0 < eta_star < 1.0
            m1 = w1 + w2 * eta_star
            db_chk = kap * w2 * eta_star * (1.0 - eta_star) / m1
            curv_chk = (kap**2) * w2 * eta_star * (1.0 - eta_star) * (1.0 - 2.0 * eta_star) / m1 - db_chk**2
            ub_chk = kap * db * (1.0 - s - (1.0 + s) * eta_target) / (1.0 - eta_target)
            assert abs(m1 - eta_target) < 1e-13
            assert abs(db_chk - db) < 1e-13
            assert abs(curv_chk - ub_chk) < 1e-12
            if expected_curv_zero:
                assert abs(curv_chk) < 1e-12
            else:
                curv_mid = curv_chk
                assert curv_mid < 0.0
        print(f"  {label:33s} | {eta_t2:10.4f} | {eta_zc:8.4f} | {np.sqrt(eta_zc):8.4f} | "
              f"{3.76*np.sqrt(eta_zc):7.2f}e-15 | {curv_mid:+13.4f}")

    # 4b. Verify exact Stieltjes probability representation (variable-kappa subordination):
    #     For any 0 < k' < k_max, [1 + (ft/f)^k']^(-1) is an exact convex mixture of [1 + (ft'/f)^k_max]^(-1)
    for k_prime, k_max in [(7.0 / 3.0, 10.0 / 3.0), (1.0, 10.0 / 3.0), (2.0, 7.0 / 3.0)]:
        a = k_prime / k_max
        c_s = 1.7
        def stieltjes_dens(x):
            ta = np.exp(a * x)
            return (c_s * np.sin(np.pi * a) / np.pi) * ta / (ta**2 + 2.0 * c_s * ta * np.cos(np.pi * a) + c_s**2)
        norm_s, _ = quad(stieltjes_dens, -120.0, 120.0, epsabs=1e-13, epsrel=1e-12, limit=250)
        assert abs(norm_s - 1.0) < 1e-12
        for z_s in [0.1, 1.0, 5.0, 20.0]:
            lhs_s = (z_s**a) / (z_s**a + c_s)
            rhs_s, _ = quad(lambda x: (z_s / (z_s + np.exp(x))) * stieltjes_dens(x),
                            -120.0, 120.0, epsabs=1e-13, epsrel=1e-12, limit=250)
            assert abs(lhs_s - rhs_s) < 1e-12
    print("Verified exact Stieltjes probability subordination for variable kappa in (0, kappa_max] (< 1e-12).")

    # Primal-Dual LP Frontier for Finite-Band eps-Power-Law Mimicry (Circular Env; valid for all kappa <= kappa_max)
    def solve_circular_pl_lp(rho, db, kappa, eps, n_f=50, n_ft=600):
        fs = np.geomspace(1.0, rho, n_f)
        f_geom = np.sqrt(rho)
        target = (fs / f_geom) ** db
        fts = np.concatenate([[0.0], np.geomspace(1e-3, 1e4 * rho, n_ft - 2), [1e20]])
        K = 1.0 / (1.0 + (fts[None, :] / fs[:, None]) ** kappa)
        M = len(fts)
        # Maximize eta_geom = (K[0] @ w) / target[0] subject to exact endpoint ratio & eps-band
        c_obj = np.zeros(M + 1)
        c_obj[:M] = -K[0] / target[0]
        A_ub = np.vstack([
            np.hstack([K, -(1.0 + eps) * target[:, None]]),
            np.hstack([-K, (1.0 - eps) * target[:, None]]),
            np.hstack([np.ones((1, M)), [[0.0]]]),
        ])
        b_ub = np.zeros(2 * n_f + 1)
        b_ub[-1] = 1.0
        A_eq = np.hstack([(K[-1] - (rho**db) * K[0])[None, :], [[0.0]]])
        b_eq = np.array([0.0])
        res = linprog(c_obj, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=(0, None), method="highs")
        assert res.success
        w = res.x[:-1]
        C_val = float(res.x[-1])
        etas = K @ w
        eta_geom = float(np.sqrt(etas[0] * etas[-1]))
        # Continuum dual upper-bound certificate checked on 20,000 f_t points in [0, inf)
        y_ub = -res.ineqlin.marginals
        y_u = y_ub[:n_f]
        y_l = y_ub[n_f:2 * n_f]
        mu = -res.eqlin.marginals[0]
        assert np.all(y_u >= -1e-12) and np.all(y_l >= -1e-12)
        dual_C = float(np.dot((1.0 - eps) * target, y_l) - np.dot((1.0 + eps) * target, y_u))
        assert abs(dual_C) < 1e-9
        fts_dense = np.concatenate([[0.0], np.geomspace(1e-6, 1e7 * rho, 20000), [1e30]])
        K_d = 1.0 / (1.0 + (fts_dense[None, :] / fs[:, None]) ** kappa)
        phi_dense = (K_d[0] / target[0]) + (y_l - y_u) @ K_d - mu * (K_d[-1] - (rho**db) * K_d[0])
        dual_ub = float(np.max(phi_dense))
        assert dual_ub >= eta_geom - 1e-10 and (dual_ub - eta_geom) < 3e-4
        # Dense-frequency check of primal solution on 400 frequency points
        fs_d = np.geomspace(1.0, rho, 400)
        target_d = (fs_d / f_geom) ** db
        idx_s = np.where(w > 1e-9)[0]
        etas_d = (1.0 / (1.0 + (fts[None, idx_s] / fs_d[:, None]) ** kappa)) @ w[idx_s]
        err_d = float(np.max(np.abs(etas_d - C_val * target_d) / (C_val * target_d)))
        assert err_d <= eps * 1.02 + 1e-4
        return eta_geom, dual_ub, err_d, len(idx_s)

    print("\nPrimal-Dual LP Finite-Band Power-Law Mimicry Frontier (Circular Env; exact endpoint slope):")
    print("  Case                              | Thm2  | eps=1% (dual UB, A@3.76) | eps=5% (dual UB, A@3.76) | eps=10% (A@3.76)")
    for label, rho, db, kap in [
        ("NG15 g=3.20, k=10/3, 5-bin",       5.0,  13.0 / 3.0 - 3.20, 10.0 / 3.0),
        ("NG15 g=3.20, k=7/3,  5-bin",       5.0,  13.0 / 3.0 - 3.20, 7.0 / 3.0),
        ("NG15 g=3.20, k=10/3, 14-bin",     14.0,  13.0 / 3.0 - 3.20, 10.0 / 3.0),
        ("NG15 CNM g=3.51, k=10/3, 5-bin",   5.0,  13.0 / 3.0 - 3.51, 10.0 / 3.0),
        ("FOPT b=3.0 (g=2.0), k=10/3, 5b",   5.0,  7.0 / 3.0,         10.0 / 3.0),
    ]:
        qm, qo = rho**kap, rho**db
        eta_t2 = (rho ** (-0.5 * db)) * (qm - qo) / (qm - 1.0)
        p1, u1, _, _ = solve_circular_pl_lp(rho, db, kap, 0.01)
        p5, u5, _, _ = solve_circular_pl_lp(rho, db, kap, 0.05)
        p10, u10, _, _ = solve_circular_pl_lp(rho, db, kap, 0.10)
        assert p1 < p5 < p10 < eta_t2
        print(f"  {label:33s} | {eta_t2:.3f} | "
              f"{p1:.4f} ({u1:.4f}, {3.76*np.sqrt(p1):.2f}) | "
              f"{p5:.4f} ({u5:.4f}, {3.76*np.sqrt(p5):.2f}) | "
              f"{p10:.4f} ({3.76*np.sqrt(p10):.2f})")

    # Verify NG15 5-bin geometric-mean amplitude (2.11e-15, r_geom = 0.3149 at A_ceil=3.76) IS reached at eps=5%!
    p5_ng15, _, _, _ = solve_circular_pl_lp(5.0, 13.0 / 3.0 - 3.20, 10.0 / 3.0, 0.05)
    f_yr_nHz = 1e9 / (365.25 * 86400.0)
    r_ng15_5b = (6.40 * ((np.sqrt(20.0) / f_yr_nHz) ** (0.5 * (13.0 / 3.0 - 3.20))) / 3.76) ** 2
    assert p5_ng15 > r_ng15_5b, "Optimal LP 5% mimic must exceed NG15 5-bin r_geom under A_ceil=3.76"
    print(f"\nKey observational comparison (5-bin [2,10] nHz, gamma=3.20, A_ceil=3.76e-15):")
    print(f"  NG15 5-bin r_geom = {r_ng15_5b:.4f} (A_geom = {3.76*np.sqrt(r_ng15_5b):.2f}e-15) "
          f"< LP circular stellar 5%-mimic = {p5_ng15:.4f} ({3.76*np.sqrt(p5_ng15):.2f}e-15)")

    # 4c. Peters (1964) eccentric power-law mimicry LP (pure-GR eccentric population mixtures)
    lxs_tab = np.log(xs_p)
    def solve_peters_pl_lp(rho, db, eps, n_f=45, n_fc=320):
        fs = np.geomspace(1.0, rho, n_f)
        f_geom = np.sqrt(rho)
        target = (fs / f_geom) ** db
        fcs = np.concatenate([[0.0], np.geomspace(1e-2, 50.0 * rho, n_fc - 1)])
        K = np.zeros((n_f, len(fcs)))
        K[:, 0] = 1.0
        for j in range(1, len(fcs)):
            x = fs / fcs[j]
            vals = np.interp(np.log(x), lxs_tab, Rs_p, left=-1.0, right=1.0)
            m_lo = x < xs_p[0]
            if np.any(m_lo):
                vals[m_lo] = Rs_p[0] * (x[m_lo] / xs_p[0]) ** (7.0 / 3.0)
            K[:, j] = vals
        M = len(fcs)
        c_obj = np.zeros(M + 1)
        c_obj[:M] = -K[0] / target[0]
        A_ub = np.vstack([
            np.hstack([K, -(1.0 + eps) * target[:, None]]),
            np.hstack([-K, (1.0 - eps) * target[:, None]]),
            np.hstack([np.ones((1, M)), [[0.0]]]),
        ])
        b_ub = np.zeros(2 * n_f + 1)
        b_ub[-1] = 1.0
        A_eq = np.hstack([(K[-1] - (rho**db) * K[0])[None, :], [[0.0]]])
        b_eq = np.array([0.0])
        res = linprog(c_obj, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=(0, None), method="highs")
        assert res.success
        w = res.x[:-1]
        etas = K @ w
        return float(np.sqrt(etas[0] * etas[-1]))

    print("\nPeters (1964) Eccentric Mixture Power-Law Mimicry Frontier R_geom^PL (A@3.76e-15):")
    for label, rho, db in [
        ("NG15 g=3.20, 5-bin",          5.0,  13.0 / 3.0 - 3.20),
        ("NG15 g=3.20, 14-bin",        14.0,  13.0 / 3.0 - 3.20),
        ("NG15 CNM g=3.51, 5-bin",      5.0,  13.0 / 3.0 - 3.51),
        ("FOPT b=3.0 (g=2.0), 5-bin",   5.0,  7.0 / 3.0),
    ]:
        r1 = solve_peters_pl_lp(rho, db, 0.01)
        r5 = solve_peters_pl_lp(rho, db, 0.05)
        r10 = solve_peters_pl_lp(rho, db, 0.10)
        assert r1 < r5 < r10
        print(f"  {label:28s}: eps=1%: {r1:.4f} ({3.76*np.sqrt(r1):.2f}), "
              f"eps=5%: {r5:.4f} ({3.76*np.sqrt(r5):.2f}), "
              f"eps=10%: {r10:.4f} ({3.76*np.sqrt(r10):.2f})")

    # 4d. Closed-form Euler-reflection analytical lower bound (low-amplitude asymptotic construction)
    for db, kappa in [(13.0 / 3.0 - 3.2, 10.0 / 3.0), (7.0 / 3.0, 10.0 / 3.0), (13.0 / 3.0 - 3.2, 7.0 / 3.0)]:
        lhs, _ = quad(lambda u: (u ** (db - 1.0)) / (1.0 + u**kappa), 0.0, np.inf, epsabs=1e-12, epsrel=1e-11)
        rhs = np.pi / (kappa * np.sin(np.pi * db / kappa))
        assert abs(lhs - rhs) / rhs < 1e-10
    fs_er = np.geomspace(1.0, 5.0, 60)
    db_er, kap_er, ftmax_er = 13.0 / 3.0 - 3.2, 10.0 / 3.0, 25.0
    etas_er = np.array([
        db_er * ((f / ftmax_er) ** db_er)
        * quad(lambda u: (u ** (db_er - 1.0)) / (1.0 + u**kap_er), 0.0, ftmax_er / f, epsabs=1e-12, epsrel=1e-11)[0]
        for f in fs_er
    ])
    C_er = np.exp(np.mean(np.log(etas_er) - db_er * np.log(fs_er)))
    err_er = float(np.max(np.abs(etas_er - C_er * fs_er**db_er) / (C_er * fs_er**db_er)))
    eta_mid_er = float(etas_er[len(fs_er) // 2])
    print(f"\nClosed-form Euler-reflection baseline (g=3.20, k=10/3, 5-bin, f_tmax/f2=5): "
          f"max_err={err_er:.3%}, eta_mid={eta_mid_er:.4f} (sqrt={np.sqrt(eta_mid_er):.4f}) "
          f"[vs LP-optimal 0.2736 at 1%: {0.2736/eta_mid_er:.2f}x higher in power]")


def main():
    t0 = time.time()
    xs_p, Rs_p, dR_p, R_abs, R_arb_c1 = verify_theorem_1()
    verify_theorem_2(xs_p, Rs_p, dR_p, R_abs, R_arb_c1)
    verify_theorem_3()
    verify_theorem_4(xs_p, Rs_p)
    elapsed = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
