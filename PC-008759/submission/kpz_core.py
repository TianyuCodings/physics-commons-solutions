#!/usr/bin/env python3
"""
Core library for Physics Commons problem PC-008759:
  "Height fluctuation laws in two-dimensional strong-coupling KPZ growth"

Dependencies: Python 3 standard library + numpy + scipy ONLY (NO numba, NO network).
Used by both `run_production.py` (which generates all saved per-run outputs in `outputs/`)
and `verify.py` (which runs fast live checks + full independent recomputation & verification
from saved raw samples and summary tables in under 5 minutes).
"""
import math
import sys
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq, minimize, minimize_scalar
from scipy.special import airy, beta as beta_fn, gamma as gamma_fn, logsumexp, polygamma, gammaln

assert "numba" not in sys.modules, "kpz_core.py must not import numba"

NEG = -1e30
BETA_1D = 1.0 / 3.0
ETA_P_1D = 1.0 / (1.0 - BETA_1D)   # 1.5
ETA_M_1D = 2.0 / (1.0 - BETA_1D)   # 3.0

BETA_2D = 0.2405
ETA_P_2D = 1.0 / (1.0 - BETA_2D)   # 1.316655694535879
ETA_M_2D = 3.0 / (1.0 - BETA_2D)   # 3.9499670836076365


# ==============================================================================
# GENERALIZED GUMBEL DISTRIBUTION G(m) UTILITIES
# ==============================================================================
def gumbel_cumulants(m):
    """Exact standardized cumulants (S, K, C5, C6) of positive-skew generalized Gumbel G(m)."""
    k2 = float(polygamma(1, m))
    S = float(-polygamma(2, m) / (k2 ** 1.5))
    K = float(polygamma(3, m) / (k2 ** 2))
    C5 = float(-polygamma(4, m) / (k2 ** 2.5))
    C6 = float(polygamma(5, m) / (k2 ** 3))
    return {"m": m, "S": S, "K": K, "C5": C5, "C6": C6}


def gumbel_neg_log_pdf_std(z, m):
    """
    Exact -ln P_{G(m)}(z) for standardized (mean 0, var 1, positive-skew) generalized
    Gumbel distribution G(m):
      With X ~ Gamma(m, 1) and Y = -ln X, Y has mean -psi(m), variance psi_1(m),
      positive skewness -psi_2(m)/psi_1(m)^{3/2}, and PDF f_Y(y) = exp(-m y - e^{-y}) / Gamma(m).
      Setting Z = (Y + psi(m)) / sigma (so Y = sigma * z - psi(m)) gives
      f_Z(z) = sigma * f_Y(sigma * z - psi(m)).
    """
    z_arr = np.asarray(z, dtype=float)
    psi0 = float(polygamma(0, m))
    sig = math.sqrt(float(polygamma(1, m)))
    y = sig * z_arr - psi0
    log_p = math.log(sig) - float(gammaln(m)) - m * y - np.exp(-y)
    return -log_p


# ==============================================================================
# PART 1: EXACT (1+1)D TRACY-WIDOM BENCHMARK & SUBLEADING-TERM CONTROL CHECK
# ==============================================================================
def run_part1_tw_benchmark(verbose=True):
    """Bornemann Fredholm determinant benchmark for TW-GOE (flat) and TW-GUE (curved)."""
    t0 = time.time()
    m = 48
    nodes, weights = np.polynomial.legendre.leggauss(m)
    Lmap = 6.0
    t = Lmap * (1.0 + nodes) / (1.0 - nodes)
    dt = weights * 2.0 * Lmap / (1.0 - nodes) ** 2
    sqw = np.sqrt(dt)

    sg = np.linspace(-11.0, 11.0, 601)
    ds = sg[1] - sg[0]
    F1 = np.empty_like(sg)
    F2 = np.empty_like(sg)
    for idx, s in enumerate(sg):
        x = s + t
        ai, aip, _, _ = airy(x)
        diff = x[:, None] - x[None, :]
        with np.errstate(divide="ignore", invalid="ignore"):
            K = (ai[:, None] * aip[None, :] - aip[:, None] * ai[None, :]) / diff
        np.fill_diagonal(K, aip ** 2 - x * ai ** 2)
        s2, ld2 = np.linalg.slogdet(np.eye(m) - sqw[:, None] * K * sqw[None, :])
        F2[idx] = s2 * np.exp(ld2) if s2 > 0 else 0.0

        ai_m, _, _, _ = airy(0.5 * (t[:, None] + t[None, :]) + s)
        s1, ld1 = np.linalg.slogdet(np.eye(m) - sqw[:, None] * (0.5 * ai_m) * sqw[None, :])
        F1[idx] = s1 * np.exp(ld1) if s1 > 0 else 0.0

    # Cubic-spline differentiation of the smooth Fredholm CDFs eliminates O(ds^2) finite-difference bias
    p1 = np.maximum(CubicSpline(sg, F1)(sg, 1), 0.0)
    p1 /= np.sum(p1) * ds
    p2 = np.maximum(CubicSpline(sg, F2)(sg, 1), 0.0)
    p2 /= np.sum(p2) * ds

    stats = {}
    for key, p, scale in [("flat", p1, 2.0 ** (-2.0 / 3.0)), ("curv", p2, 1.0)]:
        x = sg * scale
        px = p / scale
        dx = ds * scale
        mu1 = float(np.sum(x * px) * dx)
        d = x - mu1
        mu = [float(np.sum(d ** k * px) * dx) for k in range(2, 7)]
        k2, k3 = mu[0], mu[1]
        k4 = mu[2] - 3.0 * k2 ** 2
        k5 = mu[3] - 10.0 * k3 * k2
        k6 = mu[4] - 15.0 * mu[2] * k2 - 10.0 * k3 ** 2 + 30.0 * k2 ** 3
        sig = math.sqrt(k2)
        stats[key] = {
            "mean": mu1, "var": k2, "std": sig, "R": mu1 / sig,
            "S": k3 / sig ** 3, "K": k4 / k2 ** 2,
            "C5": k5 / sig ** 5, "C6": k6 / k2 ** 3,
        }

    assert abs(stats["flat"]["mean"] - (-0.76007)) < 1e-4
    assert abs(stats["curv"]["mean"] - (-1.77109)) < 1e-4
    vr_1d = stats["curv"]["var"] / stats["flat"]["var"]
    mr_1d = stats["curv"]["mean"] / stats["flat"]["mean"]
    assert abs(vr_1d - 1.27450) < 1e-4
    assert abs(mr_1d - 2.33017) < 1e-4
    assert mr_1d > 2.0 ** (2.0 / 3.0)

    # Theorem 2 CGF inequalities & R_CGF(w) on Bornemann distributions
    x1 = sg * (2.0 ** (-2.0 / 3.0))
    lw1 = np.log(p1 * ds + 1e-300)
    x2 = sg
    lw2 = np.log(p2 * ds + 1e-300)
    cgf_left = []
    r_prev = np.inf
    for w in [0.5, 1.0, 2.0, 4.0, 8.0]:
        lc = float(logsumexp(lw2 - w * x2))
        lf2 = 2.0 * float(logsumexp(lw1 - (2.0 ** (-BETA_1D)) * w * x1))
        lc2 = 2.0 * float(logsumexp(lw2 - (2.0 ** (-BETA_1D)) * w * x2))
        lf = float(logsumexp(lw1 - w * x1))
        assert lf <= lf2 + 1e-9 and lf2 <= lc + 1e-9 and lc <= lc2 + 1e-9
        r_cgf = lc / lf2
        assert r_cgf >= 1.0 and r_cgf < r_prev
        r_prev = r_cgf
        cgf_left.append({"w": w, "Lam_flat": lf, "2Lam_flat": lf2, "Lam_curv": lc, "2Lam_curv": lc2, "R_CGF": r_cgf})

    for s in [0.5, 1.5, 3.0]:
        lc = float(logsumexp(lw2 + s * x2))
        lf = float(logsumexp(lw1 + s * x1))
        lc2 = 2.0 * float(logsumexp(lw2 + (2.0 ** (-BETA_1D)) * s * x2))
        assert lc2 <= lc + 1e-9 and lc <= lf + 1e-9

    # Subleading-term finite-window control check on exact 1D TW PDF asymptotics (-ln P in [10, 65],
    # matching the exact production left-tail window used in Stage 0 and Stage 2):
    # Common-Gamma scaling: chi_flat = 2^{-2/3} xi_1, chi_curv = xi_2.
    # Exact CDF left-tail asymptotics (Baik-Buckingham-DiFranco 2008):
    #   -ln F_curv(-x) = (1/12) x^3 + (1/8) ln(x) + C2_cdf
    #   -ln F_flat(-x) = (1/6) x^3 + (sqrt(2)/3) x^{3/2} + (1/16) ln(x) + C1_cdf
    # Differentiating p(-x) = d/dx[-F(-x)] = F(-x) * d/dx[-ln F(-x)] yields the exact PDF:
    #   -ln p_curv(-x) = -ln F_curv(-x) - ln(x^2/4 + 1/(8x))
    #   -ln p_flat(-x) = -ln F_flat(-x) - ln(x^2/2 + x^{1/2}/sqrt(2) + 1/(16x))
    # Match CDF additive constants C1_cdf, C2_cdf directly to Bornemann Fredholm CDFs at x=6.0:
    def _bornemann_log_F(s_val):
        xv = s_val + t
        aiv, aipv, _, _ = airy(xv)
        df = xv[:, None] - xv[None, :]
        with np.errstate(divide="ignore", invalid="ignore"):
            Kv = (aiv[:, None] * aipv[None, :] - aipv[:, None] * aiv[None, :]) / df
        np.fill_diagonal(Kv, aipv ** 2 - xv * aiv ** 2)
        _, ld2v = np.linalg.slogdet(np.eye(m) - sqw[:, None] * Kv * sqw[None, :])
        aim, _, _, _ = airy(0.5 * (t[:, None] + t[None, :]) + s_val)
        _, ld1v = np.linalg.slogdet(np.eye(m) - sqw[:, None] * (0.5 * aim) * sqw[None, :])
        return float(ld1v), float(ld2v)

    _, ld2_6 = _bornemann_log_F(-6.0)
    c2_cdf = -ld2_6 - (6.0 ** 3 / 12.0 + 0.125 * math.log(6.0))
    ld1_6, _ = _bornemann_log_F(-6.0 * (2.0 ** (2.0 / 3.0)))
    c1_cdf = -ld1_6 - (6.0 ** 3 / 6.0 + (math.sqrt(2.0) / 3.0) * (6.0 ** 1.5) + 0.0625 * math.log(6.0))

    xc_grid = np.linspace(3.5, 11.0, 600)
    yc_grid = (xc_grid ** 3) / 12.0 + 0.125 * np.log(xc_grid) - np.log(xc_grid ** 2 / 4.0 + 1.0 / (8.0 * xc_grid)) + c2_cdf
    mc = (yc_grid >= 10.0) & (yc_grid <= 65.0)
    xf_grid = np.linspace(2.5, 9.0, 600)
    yf_grid = (
        (xf_grid ** 3) / 6.0 + (math.sqrt(2.0) / 3.0) * (xf_grid ** 1.5) + 0.0625 * np.log(xf_grid)
        - np.log(xf_grid ** 2 / 2.0 + (1.0 / math.sqrt(2.0)) * (xf_grid ** 0.5) + 1.0 / (16.0 * xf_grid)) + c1_cdf
    )
    mf = (yf_grid >= 10.0) & (yf_grid <= 65.0)

    c_curv_2p = float(np.linalg.lstsq(np.column_stack([np.ones(mc.sum()), xc_grid[mc] ** 3]), yc_grid[mc], rcond=None)[0][1])
    c_flat_2p = float(np.linalg.lstsq(np.column_stack([np.ones(mf.sum()), xf_grid[mf] ** 3]), yf_grid[mf], rcond=None)[0][1])
    eta_f_free_tw = _fit_power_law_varproj(xf_grid[mf], yf_grid[mf], 1.5, 5.0)
    eta_c_free_tw = _fit_power_law_varproj(xc_grid[mc], yc_grid[mc], 1.5, 5.0)

    # CGF R_CGF(w) extrapolation on exact Bornemann w in [3.0, 8.0] with w^{-1/(eta_- - 1)} = w^{-0.5}:
    ws_ext = np.linspace(3.0, 8.0, 26)
    rc_ext = np.array([
        float(logsumexp(lw2 - w * x2)) / (2.0 * float(logsumexp(lw1 - (2.0 ** (-BETA_1D)) * w * x1)))
        for w in ws_ext
    ])
    r_inf_1d = float(np.linalg.lstsq(np.column_stack([np.ones_like(ws_ext), ws_ext ** (-0.5)]), rc_ext, rcond=None)[0][0])

    subleading = {
        "window_neg_lnP": [10.0, 65.0],
        "c_flat_2param": c_flat_2p,
        "c_flat_exact": 1.0 / 6.0,
        "c_flat_bias_pct": 100.0 * (c_flat_2p / (1.0 / 6.0) - 1.0),
        "c_curv_2param": c_curv_2p,
        "c_curv_exact": 1.0 / 12.0,
        "c_curv_bias_pct": 100.0 * (c_curv_2p / (1.0 / 12.0) - 1.0),
        "ratio_2param": c_curv_2p / c_flat_2p,
        "ratio_exact": 0.5,
        "ratio_bias_pct": 100.0 * ((c_curv_2p / c_flat_2p) / 0.5 - 1.0),
        "eta_flat_free": eta_f_free_tw,
        "eta_curv_free": eta_c_free_tw,
        "R_CGF_extrap_w3_8": r_inf_1d,
    }

    dt_s = time.time() - t0
    if verbose:
        print("=" * 78)
        print("PART 1: Exact (1+1)D Tracy-Widom GOE & GUE Benchmark (Bornemann Nystrom)")
        print("=" * 78)
        for k in ("flat", "curv"):
            st = stats[k]
            print(f"  TW {k.upper():4s}: mean={st['mean']:+.5f}, var={st['var']:.5f}, R={st['R']:+.4f}, "
                  f"S={st['S']:.4f}, K={st['K']:.4f}, C5={st['C5']:.4f}, C6={st['C6']:.4f}")
        print(f"  1D ratios: Var_curv/Var_flat={vr_1d:.5f}, <chi_c>/<chi_f>={mr_1d:.5f} > 2^(2/3)={2**(2/3):.4f}")
        for row in cgf_left:
            print(f"  1D Left CGF w={row['w']:4.1f}: 2Lam_f={row['2Lam_flat']:7.3f} <= Lam_c={row['Lam_curv']:7.3f} "
                  f"<= 2Lam_c={row['2Lam_curv']:7.3f} | R_CGF={row['R_CGF']:.4f}")
        print(f"  Subleading-term PDF check [-lnP in [10,65]]: c_f_2p bias={subleading['c_flat_bias_pct']:+.2f}%, "
              f"c_c_2p bias={subleading['c_curv_bias_pct']:+.2f}%, ratio={subleading['ratio_2param']:.4f} "
              f"(bias {subleading['ratio_bias_pct']:+.2f}%), free eta_f/c={subleading['eta_flat_free']:.3f}/{subleading['eta_curv_free']:.3f}, "
              f"R_CGF_inf={subleading['R_CGF_extrap_w3_8']:.4f}")
        print(f"  [PASS] Part 1 complete ({dt_s:.1f}s)\n")
    return {
        "stats": stats, "var_ratio": vr_1d, "mean_ratio": mr_1d,
        "cgf_left": cgf_left, "subleading_check": subleading, "runtime_s": dt_s,
    }


# ==============================================================================
# PART 2: ANALYTICAL CONVEXITY, HOLDER BOUND & ANISOTROPIC INVISCID KK ODE
# ==============================================================================
def run_part2_analytical(verbose=True):
    t0 = time.time()
    zs = np.linspace(-10.0, 10.0, 1001)
    dz = zs[1] - zs[0]
    g = np.logaddexp(0.0, zs)
    g2_num = (g[2:] - 2.0 * g[1:-1] + g[:-2]) / (dz * dz)
    sig_z = 1.0 / (1.0 + np.exp(-zs[1:-1]))
    g2_exact = sig_z * (1.0 - sig_z)
    softplus_err = float(np.max(np.abs(g2_num - g2_exact)))
    assert np.all(g2_exact > 0.0) and softplus_err < 1e-5

    holder_results = []
    for d, beta_d in [(1, BETA_1D), (2, BETA_2D)]:
        eta_m = (d + 1.0) / (1.0 - beta_d)
        gam_m = eta_m / (eta_m - 1.0)
        taus = np.linspace(0.01, 0.99, 981)
        f_tau = taus ** (beta_d * gam_m) + (1.0 - taus) ** (beta_d * gam_m)
        idx_max = int(np.argmax(f_tau))
        tau_star = float(taus[idx_max])
        bound_ratio = float((f_tau[idx_max]) ** (-(eta_m - 1.0)))
        assert abs(tau_star - 0.5) < 1e-3 and abs(bound_ratio - 2.0 ** (-d)) < 1e-12
        holder_results.append({"d": d, "beta": beta_d, "eta_m": eta_m, "tau_star": tau_star, "bound": bound_ratio})

    def exact_IA_flat(d):
        Bp = beta_fn(1.0 / d + 0.5, 0.5)
        Bm = beta_fn(1.0 / d - 0.5, 0.5)
        q0 = (math.sqrt(2.0 * d) / Bp) ** (2.0 / (d + 2.0))
        return float((q0 ** (1.0 - 0.5 * d) / math.sqrt(2.0 * d)) * Bm)

    max_kd_err = 0.0
    max_iso_ode_err = 0.0
    for d_chk in [1.0, 1.2, 1.5, 1.8, 1.95]:
        ia_ex = exact_IA_flat(d_chk)
        omega_d = 2.0 * (math.pi ** (0.5 * d_chk)) / gamma_fn(0.5 * d_chk)
        const_d = 8.0 * omega_d / (d_chk * (d_chk + 2.0) * (d_chk + 4.0))
        K_ia = (2.0 ** (0.5 * d_chk - 1.0)) * const_d * (ia_ex ** (-(1.0 + 0.5 * d_chk)))
        K_66b = (8.0 * ((2.0 - d_chk) ** (1.0 + 0.5 * d_chk)) * ((2.0 * d_chk) ** (0.5 * d_chk - 1.0)) /
                 ((d_chk + 2.0) * (d_chk + 4.0) * gamma_fn(0.5 * d_chk))) * (
                 (gamma_fn(1.0 / d_chk + 1.0) / gamma_fn(1.0 / d_chk + 0.5)) ** d_chk)
        max_kd_err = max(max_kd_err, float(abs(K_ia - K_66b) / K_66b))

        def iso_rhs(s, y, _d=d_chk):
            q, v, ia = y
            if q <= 1e-12:
                return [0.0, 0.0, 0.0]
            ip = q ** (-_d)
            return [v, -ip / q, ip]

        def hit_q(s, y):
            return y[0] - 1e-7
        hit_q.terminal = True
        hit_q.direction = -1
        sol_i = solve_ivp(iso_rhs, (0.0, 10.0), [1.0, 0.0, 0.0], method="DOP853", rtol=1e-11, atol=1e-13, events=hit_q)
        p_i = 2.0 / (d_chk + 2.0)
        b_i = (p_i * (1.0 - p_i)) ** (-1.0 / (d_chk + 2.0))
        du_i = (sol_i.y[0, -1] / b_i) ** (1.0 / p_i)
        T_i = sol_i.t[-1] + du_i
        ia_num = (T_i ** ((d_chk - 2.0) / (d_chk + 2.0))) * (
            sol_i.y[2, -1] + (b_i ** (-d_chk)) * (du_i ** ((2.0 - d_chk) / (d_chk + 2.0))) * (d_chk + 2.0) / (2.0 - d_chk))
        max_iso_ode_err = max(max_iso_ode_err, float(abs(ia_num - ia_ex) / ia_ex))
    assert max_kd_err < 1e-12 and max_iso_ode_err < 1e-9

    def solve_cyl_kk(d):
        s0 = 1e-6
        c1 = 4.5 ** (1.0 / 3.0)

        def rhs(s, y):
            q1, v1, q2, v2, ia = y
            if q1 <= 1e-12 or q2 <= 1e-12:
                return [0.0, 0.0, 0.0, 0.0, 0.0]
            ip = 1.0 / (q1 * (q2 ** (d - 1.0)))
            return [v1, -ip / q1, v2, -ip / q2, ip]

        def run(alpha):
            q1_0 = c1 * s0 ** (2.0 / 3.0) * (1.0 + alpha * s0 ** (2.0 / 3.0))
            v1_0 = (2.0 / 3.0) * c1 * s0 ** (-1.0 / 3.0) * (1.0 + 2.0 * alpha * s0 ** (2.0 / 3.0))
            q2_0 = 1.0 - (9.0 / (4.0 * c1)) * s0 ** (4.0 / 3.0)
            v2_0 = -(3.0 / c1) * s0 ** (1.0 / 3.0)
            ia_0 = (3.0 / c1) * s0 ** (1.0 / 3.0)

            def h1(s, y): return y[0] - 1e-7
            def h2(s, y): return y[2] - 1e-7
            h1.terminal = True; h1.direction = -1
            h2.terminal = True; h2.direction = -1
            sol = solve_ivp(rhs, (s0, 10.0), [q1_0, v1_0, q2_0, v2_0, ia_0],
                            method="DOP853", rtol=1e-10, atol=1e-12, events=[h1, h2])
            return sol.y[0, -1] - sol.y[2, -1], sol.t[-1], sol.y[4, -1], 0.5 * (sol.y[0, -1] + sol.y[2, -1])

        lo, hi = -2.0, 2.0
        while run(lo)[0] >= 0: lo *= 2.0
        while run(hi)[0] <= 0: hi *= 2.0
        astar = brentq(lambda a: run(a)[0], lo, hi, xtol=1e-11)
        _, Te, ia_e, q_end = run(astar)
        p = 2.0 / (d + 2.0)
        b = (p * (1.0 - p)) ** (-1.0 / (d + 2.0))
        du = (q_end / b) ** (1.0 / p)
        T = Te + du
        return float((T ** ((d - 2.0) / (d + 2.0))) * (
            ia_e + (b ** (-d)) * (du ** ((2.0 - d) / (d + 2.0))) * (d + 2.0) / (2.0 - d)))

    kk_cyl = []
    for d in [1.01, 1.2, 1.5, 1.8, 1.95, 1.99, 1.995]:
        IA_f = exact_IA_flat(d)
        IA_c = solve_cyl_kk(d)
        rcyl = float((IA_c / IA_f) ** (-(1.0 + 0.5 * d)))
        kk_cyl.append({"d": d, "S_curv_over_S_flat": float(2.0 ** (-d)), "S_cyl_over_S_flat": rcyl})
    assert kk_cyl[-1]["S_cyl_over_S_flat"] > 0.995 and kk_cyl[0]["S_cyl_over_S_flat"] < kk_cyl[-1]["S_cyl_over_S_flat"]

    dt_s = time.time() - t0
    if verbose:
        print("=" * 78)
        print("PART 2: Analytical Convexity, Holder Bound & Anisotropic KK ODE (d in (1,2))")
        print("=" * 78)
        print(f"  Softplus convexity verified: max |g''_num - sigma(1-sigma)| = {softplus_err:.2e}")
        for h in holder_results:
            print(f"  d={h['d']} (beta={h['beta']:.4f}, eta_-={h['eta_m']:.4f}): tau*={h['tau_star']:.3f} => "
                  f"c_-^curv/c_-^flat <= {h['bound']:.6f} = 2^(-{h['d']})")
        print(f"  Isotropic KK09 Eq.(66b) K_d check: analytic rel_err={max_kd_err:.2e}, DOP853 rel_err={max_iso_ode_err:.2e}")
        for row in kk_cyl:
            print(f"  Inviscid KK d={row['d']:5.3f}: S_curv/S_flat={row['S_curv_over_S_flat']:.6f}, "
                  f"S_cyl/S_flat={row['S_cyl_over_S_flat']:.6f}")
        print(f"  [PASS] Part 2 complete ({dt_s:.1f}s)\n")
    return {
        "softplus_err": softplus_err, "holder": holder_results,
        "kk_kd_err": max_kd_err, "kk_iso_ode_err": max_iso_ode_err,
        "kk_cyl": kk_cyl, "runtime_s": dt_s,
    }


# ==============================================================================
# LATTICE STEP PRIMITIVES (2D SITE & BOND MODELS)
# ==============================================================================
def _fill_halo(a):
    a[:, 0, 1:-1] = a[:, -2, 1:-1]
    a[:, -1, 1:-1] = a[:, 1, 1:-1]
    a[:, :, 0] = a[:, :, -2]
    a[:, :, -1] = a[:, :, 1]


def _max5_pad(p):
    return np.maximum(
        p[:, 1:-1, 1:-1],
        np.maximum(
            np.maximum(p[:, :-2, 1:-1], p[:, 2:, 1:-1]),
            np.maximum(p[:, 1:-1, :-2], p[:, 1:-1, 2:]),
        ),
    )


def _max9_pad(p):
    m = p[:, 1:-1, 1:-1].copy()
    nx = p.shape[1] - 2
    ny = p.shape[2] - 2
    for dx in (0, 1, 2):
        for dy in (0, 1, 2):
            if dx == 1 and dy == 1:
                continue
            np.maximum(m, p[:, dx:dx + nx, dy:dy + ny], out=m)
    return m


def _lse5_norm_pad(p, invT):
    a0 = p[:, 1:-1, 1:-1]
    a1 = p[:, :-2, 1:-1]
    a2 = p[:, 2:, 1:-1]
    a3 = p[:, 1:-1, :-2]
    a4 = p[:, 1:-1, 2:]
    m = np.maximum(a0, np.maximum(np.maximum(a1, a2), np.maximum(a3, a4)))
    safe = m > -0.5e30
    out = np.full_like(m, NEG)
    if np.any(safe):
        ms = m[safe]
        s = (
            np.exp((a0[safe] - ms) * invT)
            + np.exp((a1[safe] - ms) * invT)
            + np.exp((a2[safe] - ms) * invT)
            + np.exp((a3[safe] - ms) * invT)
            + np.exp((a4[safe] - ms) * invT)
        )
        out[safe] = ms + (np.log(s) - math.log(5.0)) / invT
    return out


def _bcc_step_vec(arr, e, sh, T, invT):
    a0 = arr[:, 1:-1, 1:-1]
    ax = np.roll(a0, sh, axis=1)
    ay = np.roll(a0, sh, axis=2)
    axy = np.roll(ax, sh, axis=2)
    v0 = a0 + e[:, :, :, 0]
    v1 = ax + e[:, :, :, 1]
    v2 = ay + e[:, :, :, 2]
    v3 = axy + e[:, :, :, 3]
    if T == 0.0:
        return np.maximum(np.maximum(v0, v1), np.maximum(v2, v3))
    m = np.maximum(np.maximum(v0, v1), np.maximum(v2, v3))
    safe = m > -0.5e30
    out = np.full_like(m, NEG)
    if np.any(safe):
        ms = m[safe]
        s = (
            np.exp((v0[safe] - ms) * invT)
            + np.exp((v1[safe] - ms) * invT)
            + np.exp((v2[safe] - ms) * invT)
            + np.exp((v3[safe] - ms) * invT)
        )
        out[safe] = ms + (np.log(s) - math.log(4.0)) / invT
    return out


# ==============================================================================
# PART 3: EXACT THEOREM 1 POINTWISE DOMINANCE & STAGE 1 BULK KERNELS
# ==============================================================================
def test_theorem1_vectorized(model, T, L=16, M=20, B=150, seed=101):
    """Exact pointwise check of all four Theorem 1 inequalities + site midpoint factorization."""
    assert L % 4 == 0, "Use L divisible by 4 so half = L//2 is even for bipartite BCC parity"
    rng = np.random.default_rng(seed)
    half = L // 2
    invT = 1.0 / T if T > 0.0 else 0.0
    cf = np.zeros((B, M + 2, M + 2))
    cy = np.full((B, M + 2, M + 2), NEG)
    cc = np.full((B, M + 2, M + 2), NEG)
    cf2 = np.zeros((B, M + 2, M + 2))
    cc2 = np.full((B, M + 2, M + 2), NEG)
    cy[:, 1, 1:-1] = 0.0
    cc[:, 1, 1] = 0.0
    cc2[:, 1, 1] = 0.0
    for arr in (cf, cy, cc, cf2, cc2):
        _fill_halo(arr)

    hf1 = np.zeros(B)
    hf1_lo = np.zeros(B)
    hy1_lo = np.zeros(B)
    hc1_lo = np.zeros(B)
    mid_fac_err = 0.0

    for t in range(L):
        if model == "bcc_bond":
            sh = 1 if (t & 1) == 0 else -1
            e = rng.standard_normal((B, M, M, 4))
            cf[:, 1:-1, 1:-1] = _bcc_step_vec(cf, e, sh, T, invT)
            cy[:, 1:-1, 1:-1] = _bcc_step_vec(cy, e, sh, T, invT)
            cc[:, 1:-1, 1:-1] = _bcc_step_vec(cc, e, sh, T, invT)
            if t >= half:
                cf2[:, 1:-1, 1:-1] = _bcc_step_vec(cf2, e, sh, T, invT)
                cc2[:, 1:-1, 1:-1] = _bcc_step_vec(cc2, e, sh, T, invT)
        else:
            z = rng.standard_normal((B, M, M))
            eta = np.logaddexp(0.0, z) if model == "softplus5" else z
            op = _max9_pad if model == "moore9" else (_max5_pad if T == 0.0 else (lambda p: _lse5_norm_pad(p, invT)))
            if t == half - 1:
                hc_prev_end = op(cc)[:, 0, 0]
                eta_mid0 = eta[:, 0, 0]
            for arr in (cf, cy, cc):
                v = op(arr)
                arr[:, 1:-1, 1:-1] = np.where(v > -0.5e30, v + eta, NEG)
                _fill_halo(arr)
            if t >= half:
                for arr in (cf2, cc2):
                    v = op(arr)
                    arr[:, 1:-1, 1:-1] = np.where(v > -0.5e30, v + eta, NEG)
                    _fill_halo(arr)
        if t == half - 1:
            inner = cc[:, 1:-1, 1:-1].reshape(B, -1)
            if T == 0.0:
                hf1 = np.max(inner, axis=1)
            else:
                m = np.max(inner, axis=1)
                hf1 = m + np.log(np.sum(np.exp((inner - m[:, None]) * invT), axis=1)) / invT
            hf1_lo = cf[:, 1, 1].copy()
            hy1_lo = cy[:, 1, 1].copy()
            hc1_lo = cc[:, 1, 1].copy()
            if model != "bcc_bond":
                mid_fac_err = float(np.max(np.abs(hc1_lo - (hc_prev_end + eta_mid0))))

    if model == "bcc_bond":
        vf, vy, vc, vf2, vc2 = cf[:, 1, 1], cy[:, 1, 1], cc[:, 1, 1], cf2[:, 1, 1], cc2[:, 1, 1]
    else:
        op = _max9_pad if model == "moore9" else (_max5_pad if T == 0.0 else (lambda p: _lse5_norm_pad(p, invT)))
        vf, vy, vc, vf2, vc2 = [op(a)[:, 0, 0] for a in (cf, cy, cc, cf2, cc2)]

    gaps = (
        float(np.min(vf - vy)),
        float(np.min(vy - vc)),
        float(np.min((hf1 + vf2) - vc)),
        float(min(np.min(vf - (hf1_lo + vc2)), np.min(vy - (hy1_lo + vc2)), np.min(vc - (hc1_lo + vc2)))),
    )
    return gaps, mid_fac_err


def run_bulk_chunk(model, T, L, M, B, seed, h_ref_est=None):
    """
    Run B coupled (flat, cyl, curv) realizations of (model, T, L, M) and return
    exact realization-level spatial raw moments (orders 1..6) around a shared reference
    shift h_ref so realization-level bootstrap preserves exact spatial correlations.
    """
    rng = np.random.default_rng(seed)
    invT = 1.0 / T if T > 0.0 else 0.0
    cf = np.zeros((B, M + 2, M + 2))
    cy = np.full((B, M + 2, M + 2), NEG)
    cc = np.full((B, M + 2, M + 2), NEG)
    cy[:, 1, 1:-1] = 0.0
    cc[:, 1, 1] = 0.0
    for a in (cf, cy, cc):
        _fill_halo(a)

    for t in range(L):
        if model == "bcc_bond":
            sh = 1 if (t & 1) == 0 else -1
            e = rng.standard_normal((B, M, M, 4))
            cf[:, 1:-1, 1:-1] = _bcc_step_vec(cf, e, sh, T, invT)
            cy[:, 1:-1, 1:-1] = _bcc_step_vec(cy, e, sh, T, invT)
            cc[:, 1:-1, 1:-1] = _bcc_step_vec(cc, e, sh, T, invT)
        else:
            z = rng.standard_normal((B, M, M))
            eta = np.logaddexp(0.0, z) if model == "softplus5" else z
            op = _max9_pad if model == "moore9" else (_max5_pad if T == 0.0 else (lambda p: _lse5_norm_pad(p, invT)))
            for a in (cf, cy, cc):
                v = op(a)
                a[:, 1:-1, 1:-1] = np.where(v > -0.5e30, v + eta, NEG)
                _fill_halo(a)

    if model == "bcc_bond":
        hf = cf[:, 1:-1, 1:-1]   # (B, M, M)
        hy = cy[:, 1, 1:-1]      # (B, M)
        hc = cc[:, 1, 1]         # (B,)
    else:
        op = _max9_pad if model == "moore9" else (_max5_pad if T == 0.0 else (lambda p: _lse5_norm_pad(p, invT)))
        hf = op(cf)              # (B, M, M)
        hy = op(cy)[:, 0, :]     # (B, M)
        hc = op(cc)[:, 0, 0]     # (B,)

    if h_ref_est is None:
        h_ref = float(hf.mean())
    else:
        h_ref = float(h_ref_est)

    def raw_moments_6(arr, axes):
        d = arr - h_ref
        out = np.empty((B, 6), dtype=np.float64)
        p = d
        for k in range(6):
            out[:, k] = np.mean(p, axis=axes) if axes is not None else p
            if k < 5:
                p = p * d
        return out

    return h_ref, raw_moments_6(hf, (1, 2)), raw_moments_6(hy, (1,)), raw_moments_6(hc, None)


def cumulants_from_raw_moments(m_vec, h_ref):
    """Exact (mean, k2, S, K, C5, C6) from shifted raw moments m_k = E[(h - h_ref)^k], k=1..6."""
    m1, m2, m3, m4, m5, m6 = [float(x) for x in m_vec]
    mu1 = h_ref + m1
    # Central moments from raw moments around h_ref: E[(d - m1)^k]
    c2 = m2 - m1 ** 2
    c3 = m3 - 3.0 * m2 * m1 + 2.0 * m1 ** 3
    c4 = m4 - 4.0 * m3 * m1 + 6.0 * m2 * m1 ** 2 - 3.0 * m1 ** 4
    c5 = m5 - 5.0 * m4 * m1 + 10.0 * m3 * m1 ** 2 - 10.0 * m2 * m1 ** 3 + 4.0 * m1 ** 5
    c6 = m6 - 6.0 * m5 * m1 + 15.0 * m4 * m1 ** 2 - 20.0 * m3 * m1 ** 3 + 15.0 * m2 * m1 ** 4 - 5.0 * m1 ** 6
    k2 = c2
    k3 = c3
    k4 = c4 - 3.0 * k2 ** 2
    k5 = c5 - 10.0 * k3 * k2
    k6 = c6 - 15.0 * c4 * k2 - 10.0 * k3 ** 2 + 30.0 * k2 ** 3
    sig = math.sqrt(max(k2, 1e-30))
    return mu1, k2, k3 / sig ** 3, k4 / k2 ** 2, k5 / sig ** 5, k6 / k2 ** 3


def summarize_bulk_realizations(mf, my, mc, h_ref, n_boot=400, boot_seed=999):
    """Compute point estimates and realization-level bootstrap SEs for flat, cyl, curv."""
    N = mf.shape[0]
    rng = np.random.default_rng(boot_seed)

    def eval_pool(pf, py, pc):
        sf = cumulants_from_raw_moments(pf, h_ref)
        sy = cumulants_from_raw_moments(py, h_ref)
        sc = cumulants_from_raw_moments(pc, h_ref)
        return np.array([
            sf[0], sf[1], sf[2], sf[3], sf[4], sf[5],
            sy[0], sy[1], sy[2], sy[3], sy[4], sy[5],
            sc[0], sc[1], sc[2], sc[3], sc[4], sc[5],
            sy[1] / sf[1], sc[1] / sf[1],
        ], dtype=np.float64)

    pt = eval_pool(mf.mean(axis=0), my.mean(axis=0), mc.mean(axis=0))
    boot = np.empty((n_boot, len(pt)), dtype=np.float64)
    for b in range(n_boot):
        idx = rng.integers(0, N, size=N)
        boot[b] = eval_pool(mf[idx].mean(axis=0), my[idx].mean(axis=0), mc[idx].mean(axis=0))
    se = boot.std(axis=0, ddof=1)

    def pack(off):
        return {
            "mean": float(pt[off]), "mean_se": float(se[off]),
            "var": float(pt[off + 1]), "var_se": float(se[off + 1]),
            "S": float(pt[off + 2]), "S_se": float(se[off + 2]),
            "K": float(pt[off + 3]), "K_se": float(se[off + 3]),
            "C5": float(pt[off + 4]), "C5_se": float(se[off + 4]),
            "C6": float(pt[off + 5]), "C6_se": float(se[off + 5]),
        }

    return {
        "N_real": int(N),
        "flat": pack(0),
        "cyl": pack(6),
        "curv": pack(12),
        "vr_cyl": float(pt[18]), "vr_cyl_se": float(se[18]),
        "vr_curv": float(pt[19]), "vr_curv_se": float(se[19]),
    }


def fit_stage1_model(per_L_list, beta=BETA_2D, L_min_avg=32):
    """
    Joint 3-geometry weighted fit: <h_g(L)>/L = v_inf + a_g L^(beta-1) + b_g L^(-1)
    plus inverse-variance weighted averages over L >= L_min_avg for variance ratios and cumulants.
    """
    rows_A, rows_y, rows_w = [], [], []
    for rec in per_L_list:
        L = rec["L"]
        for gi, g in enumerate(("flat", "cyl", "curv")):
            row = np.zeros(7)
            row[0] = 1.0
            row[1 + gi] = L ** (beta - 1.0)
            row[4 + gi] = L ** (-1.0)
            rows_A.append(row)
            rows_y.append(rec[g]["mean"] / L)
            rows_w.append(1.0 / (rec[g]["mean_se"] / L))

    A = np.array(rows_A)
    y = np.array(rows_y)
    w = np.array(rows_w)
    Aw = A * w[:, None]
    yw = y * w
    coef = np.linalg.lstsq(Aw, yw, rcond=None)[0]
    resid = yw - Aw @ coef
    dof = max(len(y) - 7, 1)
    chi2_red = float(np.sum(resid ** 2) / dof)
    # Parameter covariance (scaled by max(1, chi2_red) for honest uncertainty!)
    cov = np.linalg.inv(Aw.T @ Aw) * max(1.0, chi2_red)
    se = np.sqrt(np.diag(cov))

    v_inf = float(coef[0])
    v_inf_se = float(se[0])
    a_g = {g: float(coef[1 + i]) for i, g in enumerate(("flat", "cyl", "curv"))}
    a_se = {g: float(se[1 + i]) for i, g in enumerate(("flat", "cyl", "curv"))}
    b_g = {g: float(coef[4 + i]) for i, g in enumerate(("flat", "cyl", "curv"))}
    b_se = {g: float(se[4 + i]) for i, g in enumerate(("flat", "cyl", "curv"))}

    # Inverse-variance weighted averages over L >= L_min_avg
    sub = [r for r in per_L_list if r["L"] >= L_min_avg]

    def ivw(vals, ses):
        vs = np.array(vals, dtype=float)
        ss = np.array(ses, dtype=float)
        wt = 1.0 / (ss ** 2)
        mu = float(np.sum(wt * vs) / np.sum(wt))
        err = float(1.0 / math.sqrt(np.sum(wt)))
        return mu, err

    vr_cyl, vr_cyl_se = ivw([r["vr_cyl"] for r in sub], [r["vr_cyl_se"] for r in sub])
    vr_curv, vr_curv_se = ivw([r["vr_curv"] for r in sub], [r["vr_curv_se"] for r in sub])

    # Estimate R_g = a_g / sigma_0_g where sigma_g(L) / L^beta gives sigma_0_g (IVW over L >= L_min_avg)
    sig0 = {}
    R_g = {}
    cum_avg = {}
    for g in ("flat", "cyl", "curv"):
        s_vals = [math.sqrt(r[g]["var"]) / (r["L"] ** beta) for r in sub]
        s_ses = [0.5 * r[g]["var_se"] / math.sqrt(r[g]["var"]) / (r["L"] ** beta) for r in sub]
        s0, s0_se = ivw(s_vals, s_ses)
        sig0[g] = s0
        R_g[g] = float(a_g[g] / s0)
        cum_avg[g] = {}
        for ck in ("S", "K", "C5", "C6"):
            m_ck, e_ck = ivw([r[g][ck] for r in sub], [r[g][ck + "_se"] for r in sub])
            cum_avg[g][ck] = m_ck
            cum_avg[g][ck + "_se"] = e_ck

    # Propagate correlated ratio uncertainties for a_cyl/a_flat and a_curv/a_flat
    def ratio_se(i_num, i_den):
        num, den = coef[i_num], coef[i_den]
        r = num / den
        var_r = (cov[i_num, i_num] / den ** 2 + (num ** 2 / den ** 4) * cov[i_den, i_den]
                 - 2.0 * (num / den ** 3) * cov[i_num, i_den])
        return float(r), float(math.sqrt(max(var_r, 0.0)))

    a_cyl_f, a_cyl_f_se = ratio_se(2, 1)
    a_curv_f, a_curv_f_se = ratio_se(3, 1)

    return {
        "beta_fit": beta,
        "L_min_avg": L_min_avg,
        "chi2_red": chi2_red,
        "v_inf": v_inf, "v_inf_se": v_inf_se,
        "a_g": a_g, "a_se": a_se,
        "b_g": b_g, "b_se": b_se,
        "a_cyl_over_a_flat": a_cyl_f, "a_cyl_over_a_flat_se": a_cyl_f_se,
        "a_curv_over_a_flat": a_curv_f, "a_curv_over_a_flat_se": a_curv_f_se,
        "vr_cyl": vr_cyl, "vr_cyl_se": vr_cyl_se,
        "vr_curv": vr_curv, "vr_curv_se": vr_curv_se,
        "sig0": sig0,
        "R_g": R_g,
        "cumulants_Lge32": cum_avg,
    }


# ==============================================================================
# BFGS-MBAR SOLVER
# ==============================================================================
def solve_mbar(thetas, samples, lam_init=None):
    """Strictly convex BFGS-MBAR solver returning (all_h, log_w0, grad_norm, lam_c)."""
    thetas = np.asarray(thetas, dtype=np.float64)
    samples = np.asarray(samples, dtype=np.float64)
    K, N = samples.shape
    all_h = samples.ravel()
    idx0 = int(np.argmin(np.abs(thetas)))
    h_shift = float(all_h.mean())
    hc = all_h - h_shift
    if lam_init is None:
        means = samples.mean(axis=1) - h_shift
        lam0 = np.zeros(K)
        for k in range(idx0 + 1, K):
            lam0[k] = lam0[k - 1] + 0.5 * (means[k] + means[k - 1]) * (thetas[k] - thetas[k - 1])
        for k in range(idx0 - 1, -1, -1):
            lam0[k] = lam0[k + 1] + 0.5 * (means[k] + means[k + 1]) * (thetas[k] - thetas[k + 1])
    else:
        lam0 = np.asarray(lam_init, dtype=np.float64).copy()

    TH = thetas[:, None] * hc[None, :]

    def obj_grad(lam):
        A = TH - lam[:, None]
        m = np.max(A, axis=0)
        E = np.exp(A - m[None, :])
        s = np.sum(E, axis=0)
        lse = m + np.log(s)
        W = E / s[None, :]
        return float(np.mean(lse) + np.mean(lam)), (1.0 / K) - np.mean(W, axis=1)

    res = minimize(obj_grad, lam0, jac=True, method="BFGS", options={"gtol": 1e-10, "maxiter": 400})
    lam_c = res.x - res.x[idx0]
    A = TH - lam_c[:, None]
    log_w0 = -logsumexp(A, axis=0)
    log_w0 -= float(logsumexp(log_w0))
    return all_h, log_w0, float(np.max(np.abs(res.jac))), lam_c


# ==============================================================================
# STAGE 0: (1+1)D GAUSSIAN BOND DPRM PT-pCN ENGINE
# ==============================================================================
def run_pt_1d_bond(L, M, thetas, geom, n_tune=100, n_burn=200, n_meas=1400, seed=1001):
    """
    Exact forward-backward slice-sweep pCN + Parallel Tempering for (1+1)D alternating
    2-neighbor Gaussian bond DPRM (T=0). geom: 0=flat, 2=curved.
    """
    t0 = time.time()
    thetas = np.asarray(thetas, dtype=np.float64)
    K = len(thetas)
    c = M // 2
    rng = np.random.default_rng(seed)
    e = rng.standard_normal((L, K, M, 2))
    fwd = np.full((L + 1, K, M), NEG)
    bwd = np.full((L + 1, K, M), NEG)

    if geom == 0:
        fwd[0, :, :] = 0.0
    else:
        fwd[0, :, c] = 0.0

    for t in range(L):
        sh = 1 if (t & 1) == 0 else -1
        a0 = fwd[t]
        a1 = np.roll(a0, sh, axis=1)
        fwd[t + 1] = np.maximum(a0 + e[t, :, :, 0], a1 + e[t, :, :, 1])
    h_direct = fwd[L, :, c].copy()

    bwd[L, :, c] = 0.0
    for t in range(L - 1, -1, -1):
        sh = 1 if (t & 1) == 0 else -1
        bn = bwd[t + 1]
        bwd[t] = np.maximum(e[t, :, :, 0] + bn, np.roll(e[t, :, :, 1] + bn, -sh, axis=1))

    init_slice_err = 0.0
    for t in range(L):
        sh = 1 if (t & 1) == 0 else -1
        a0 = fwd[t]
        a1 = np.roll(a0, sh, axis=1)
        nxt = np.maximum(a0 + e[t, :, :, 0], a1 + e[t, :, :, 1])
        hsl = np.max(nxt + bwd[t + 1], axis=1)
        init_slice_err = max(init_slice_err, float(np.max(np.abs(hsl - h_direct))))
    assert init_slice_err < 1e-11, f"1D initial slice identity failed: {init_slice_err}"

    h_cur = h_direct.copy()
    slot = np.arange(K)
    deltas = np.where(np.abs(thetas) < 0.2, 0.90, np.where(np.abs(thetas) < 1.0, 0.50, 0.22))
    samples = np.empty((K, n_meas), dtype=np.float64)
    acc_tune = np.zeros(K)
    acc_meas = np.zeros(K)
    sw_acc = np.zeros(K - 1, dtype=int)
    sw_tot = np.zeros(K - 1, dtype=int)

    n_total = n_tune + n_burn + n_meas
    for step in range(n_total):
        th_slot = np.empty(K)
        dl_slot = np.empty(K)
        th_slot[slot] = thetas
        dl_slot[slot] = deltas
        c_prev = np.sqrt(1.0 - dl_slot * dl_slot)[:, None, None]
        d_col = dl_slot[:, None, None]
        step_acc = np.zeros(K)

        # Forward sweep
        for t in range(L):
            sh = 1 if (t & 1) == 0 else -1
            pe = c_prev * e[t] + d_col * rng.standard_normal((K, M, 2))
            a0 = fwd[t]
            a1 = np.roll(a0, sh, axis=1)
            nxt = np.maximum(a0 + pe[:, :, 0], a1 + pe[:, :, 1])
            hp = np.max(nxt + bwd[t + 1], axis=1)
            dlogp = th_slot * (hp - h_cur)
            acc = (dlogp >= 0.0) | (np.log(rng.random(K) + 1e-300) < dlogp)
            if np.any(acc):
                e[t, acc] = pe[acc]
                h_cur[acc] = hp[acc]
                step_acc[acc] += 1.0
            fwd[t + 1] = np.maximum(a0 + e[t, :, :, 0], a1 + e[t, :, :, 1])

        # Backward sweep
        for t in range(L - 1, -1, -1):
            sh = 1 if (t & 1) == 0 else -1
            pe = c_prev * e[t] + d_col * rng.standard_normal((K, M, 2))
            a0 = fwd[t]
            a1 = np.roll(a0, sh, axis=1)
            nxt = np.maximum(a0 + pe[:, :, 0], a1 + pe[:, :, 1])
            hp = np.max(nxt + bwd[t + 1], axis=1)
            dlogp = th_slot * (hp - h_cur)
            acc = (dlogp >= 0.0) | (np.log(rng.random(K) + 1e-300) < dlogp)
            if np.any(acc):
                e[t, acc] = pe[acc]
                h_cur[acc] = hp[acc]
                step_acc[acc] += 1.0
            bn = bwd[t + 1]
            bwd[t] = np.maximum(e[t, :, :, 0] + bn, np.roll(e[t, :, :, 1] + bn, -sh, axis=1))

        rate_by_k = step_acc[slot] / (2.0 * L)
        if step < n_tune:
            acc_tune += rate_by_k
            if (step + 1) % 20 == 0:
                r_avg = acc_tune / 20.0
                acc_tune[:] = 0.0
                deltas = np.where(r_avg < 0.35, np.maximum(0.03, deltas * 0.78),
                         np.where(r_avg > 0.65, np.minimum(0.99, deltas * 1.22), deltas))
        elif step >= n_tune + n_burn:
            idx_m = step - n_tune - n_burn
            samples[:, idx_m] = h_cur[slot]
            acc_meas += rate_by_k

        for k in range(step & 1, K - 1, 2):
            s0, s1 = slot[k], slot[k + 1]
            dlog = (thetas[k + 1] - thetas[k]) * (h_cur[s0] - h_cur[s1])
            if step >= n_tune + n_burn:
                sw_tot[k] += 1
            if dlog >= 0.0 or np.log(rng.random() + 1e-300) < dlog:
                slot[k], slot[k + 1] = s1, s0
                if step >= n_tune + n_burn:
                    sw_acc[k] += 1

    # End-of-run fresh forward check
    fchk = np.full((K, M), NEG)
    if geom == 0: fchk[:, :] = 0.0
    else: fchk[:, c] = 0.0
    for t in range(L):
        sh = 1 if (t & 1) == 0 else -1
        fchk = np.maximum(fchk + e[t, :, :, 0], np.roll(fchk, sh, axis=1) + e[t, :, :, 1])
    end_err = float(np.max(np.abs(fchk[:, c] - h_cur)))
    assert end_err < 1e-11, f"1D end drift error: {end_err}"

    sw_rates = (sw_acc / np.maximum(sw_tot, 1)).tolist()
    diag = {
        "init_h_direct_first4": [float(x) for x in h_direct[:4]],
        "init_slice_err": init_slice_err,
        "end_drift_err": end_err,
        "acc_rates": (acc_meas / n_meas).tolist(),
        "swap_rates": sw_rates,
        "min_swap_rate": float(min(sw_rates)),
        "median_swap_rate": float(np.median(sw_rates)),
        "max_swap_rate": float(max(sw_rates)),
        "final_deltas": deltas.tolist(),
        "runtime_s": float(time.time() - t0),
    }
    return samples, diag


def verify_pt_1d_init_seed(L, M, K, geom, seed):
    """Fast (<0.05s) deterministic seed & exact slice-identity check for (1+1)D bond DPRM."""
    c = M // 2
    rng = np.random.default_rng(seed)
    e = rng.standard_normal((L, K, M, 2))
    fwd = np.full((L + 1, K, M), NEG)
    bwd = np.full((L + 1, K, M), NEG)
    if geom == 0: fwd[0, :, :] = 0.0
    else: fwd[0, :, c] = 0.0
    for t in range(L):
        sh = 1 if (t & 1) == 0 else -1
        a0 = fwd[t]
        fwd[t + 1] = np.maximum(a0 + e[t, :, :, 0], np.roll(a0, sh, axis=1) + e[t, :, :, 1])
    h_direct = fwd[L, :, c].copy()
    bwd[L, :, c] = 0.0
    for t in range(L - 1, -1, -1):
        sh = 1 if (t & 1) == 0 else -1
        bn = bwd[t + 1]
        bwd[t] = np.maximum(e[t, :, :, 0] + bn, np.roll(e[t, :, :, 1] + bn, -sh, axis=1))
    slice_err = 0.0
    for t in range(L):
        sh = 1 if (t & 1) == 0 else -1
        a0 = fwd[t]
        nxt = np.maximum(a0 + e[t, :, :, 0], np.roll(a0, sh, axis=1) + e[t, :, :, 1])
        hsl = np.max(nxt + bwd[t + 1], axis=1)
        slice_err = max(slice_err, float(np.max(np.abs(hsl - h_direct))))
    assert slice_err < 1e-11, f"1D seed slice identity failed: {slice_err}"
    return [float(x) for x in h_direct[:4]], float(slice_err)


# ==============================================================================
# STAGE 2: UNIFIED (2+1)D ACTIVE-CONE FORWARD-BACKWARD PT-pCN ENGINE
# ==============================================================================
def _active_box_site(L, M, geom, t):
    c = M // 2
    if geom == 0:
        rx = min(M // 2, L - t)
        ry = min(M // 2, L - t)
    elif geom == 1:
        rx = min(M // 2, t + 1, L - t)
        ry = min(M // 2, L - t)
    else:
        rx = min(M // 2, t + 1, L - t)
        ry = min(M // 2, t + 1, L - t)
    if 2 * rx + 1 >= M:
        x0, x1, wx = 0, M, True
    else:
        x0, x1 = c - rx, c + rx + 1
        wx = (x0 == 0) or (x1 == M)
    if 2 * ry + 1 >= M:
        y0, y1, wy = 0, M, True
    else:
        y0, y1 = c - ry, c + ry + 1
        wy = (y0 == 0) or (y1 == M)
    return x0, x1, y0, y1, wx, wy


def _init_2d_state(model, T, L, M, K, geom, seed):
    """Deterministic initial state & exact slice identity check (also used by verify.py)."""
    c = M // 2
    invT = 1.0 / T if T > 0.0 else 0.0
    rng = np.random.default_rng(seed)

    if model == "bcc_bond":
        assert T == 0.0, "PT-pCN for bcc_bond implemented for T=0"
        e = rng.standard_normal((L, K, M, M, 4))
        fwd = np.full((L + 1, K, M, M), NEG)
        bwd = np.full((L + 1, K, M, M), NEG)
        if geom == 0: fwd[0, :, :, :] = 0.0
        elif geom == 1: fwd[0, :, c, :] = 0.0
        else: fwd[0, :, c, c] = 0.0

        for t in range(L):
            sh = 1 if (t & 1) == 0 else -1
            a0 = fwd[t]
            ax = np.roll(a0, sh, axis=1)
            ay = np.roll(a0, sh, axis=2)
            axy = np.roll(ax, sh, axis=2)
            fwd[t + 1] = np.maximum(
                np.maximum(a0 + e[t, :, :, :, 0], ax + e[t, :, :, :, 1]),
                np.maximum(ay + e[t, :, :, :, 2], axy + e[t, :, :, :, 3]),
            )
        h_direct = fwd[L, :, c, c].copy()

        bwd[L, :, c, c] = 0.0
        for t in range(L - 1, -1, -1):
            sh = 1 if (t & 1) == 0 else -1
            bn = bwd[t + 1]
            v0 = e[t, :, :, :, 0] + bn
            v1 = np.roll(e[t, :, :, :, 1] + bn, -sh, axis=1)
            v2 = np.roll(e[t, :, :, :, 2] + bn, -sh, axis=2)
            v3 = np.roll(np.roll(e[t, :, :, :, 3] + bn, -sh, axis=1), -sh, axis=2)
            bwd[t] = np.maximum(np.maximum(v0, v1), np.maximum(v2, v3))

        slice_err = 0.0
        for t in range(L):
            sh = 1 if (t & 1) == 0 else -1
            a0 = fwd[t]
            ax = np.roll(a0, sh, axis=1)
            ay = np.roll(a0, sh, axis=2)
            axy = np.roll(ax, sh, axis=2)
            nxt = np.maximum(
                np.maximum(a0 + e[t, :, :, :, 0], ax + e[t, :, :, :, 1]),
                np.maximum(ay + e[t, :, :, :, 2], axy + e[t, :, :, :, 3]),
            )
            hsl = np.max(nxt + bwd[t + 1], axis=(1, 2))
            slice_err = max(slice_err, float(np.max(np.abs(hsl - h_direct))))
        assert slice_err < 1e-11, f"bcc_bond slice identity error {slice_err}"
        active = (fwd[1:, 0] > -0.5e30) & (bwd[1:, 0] > -0.5e30)
        return rng, {"e": e, "fwd": fwd, "bwd": bwd, "active": active}, h_direct, slice_err

    # Site models: softplus5 (T=0 or T>0) or moore9 (T=0)
    z = rng.standard_normal((L, K, M, M))
    eta = np.logaddexp(0.0, z) if model == "softplus5" else z.copy()
    fwd_pad = np.full((L + 1, K, M + 2, M + 2), NEG)
    fwd_in = np.full((L, K, M, M), NEG)
    bwd_pad = np.full((L, K, M + 2, M + 2), NEG)
    tmp = np.full((K, M + 2, M + 2), NEG)

    if geom == 0: fwd_pad[0, :, 1:-1, 1:-1] = 0.0
    elif geom == 1: fwd_pad[0, :, c + 1, 1:-1] = 0.0
    else: fwd_pad[0, :, c + 1, c + 1] = 0.0
    _fill_halo(fwd_pad[0])

    op = _max9_pad if model == "moore9" else (_max5_pad if T == 0.0 else (lambda p: _lse5_norm_pad(p, invT)))
    for t in range(L):
        fwd_in[t] = op(fwd_pad[t])
        fwd_pad[t + 1, :, 1:-1, 1:-1] = np.where(fwd_in[t] > -0.5e30, fwd_in[t] + eta[t], NEG)
        _fill_halo(fwd_pad[t + 1])
    h_direct = op(fwd_pad[L])[:, c, c].copy()

    # Backward init: noiseless final collection into (c, c)
    if model == "moore9":
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                bwd_pad[L - 1, :, c + 1 + dx, c + 1 + dy] = 0.0
    else:
        val_end = 0.0 if T == 0.0 else -math.log(5.0) * T
        for dx, dy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
            bwd_pad[L - 1, :, c + 1 + dx, c + 1 + dy] = val_end
    _fill_halo(bwd_pad[L - 1])

    for t in range(L - 1, 0, -1):
        b = bwd_pad[t, :, 1:-1, 1:-1]
        tmp[:, 1:-1, 1:-1] = np.where(b > -0.5e30, eta[t] + b, NEG)
        _fill_halo(tmp)
        bwd_pad[t - 1, :, 1:-1, 1:-1] = op(tmp)
        _fill_halo(bwd_pad[t - 1])

    slice_err = 0.0
    for t in range(L):
        if T == 0.0:
            hsl = np.max(fwd_in[t] + eta[t] + bwd_pad[t, :, 1:-1, 1:-1], axis=(1, 2))
        else:
            b = bwd_pad[t, :, 1:-1, 1:-1]
            tot = np.where((fwd_in[t] > -0.5e30) & (b > -0.5e30), fwd_in[t] + eta[t] + b, NEG)
            vm = np.max(tot, axis=(1, 2))
            hsl = vm + np.log(np.sum(np.exp((tot - vm[:, None, None]) * invT), axis=(1, 2))) / invT
        slice_err = max(slice_err, float(np.max(np.abs(hsl - h_direct))))
    assert slice_err < 1e-11, f"{model} T={T} slice identity error {slice_err}"

    active = (fwd_in[:, 0] > -0.5e30) & (bwd_pad[:, 0, 1:-1, 1:-1] > -0.5e30)
    return rng, {
        "z": z, "eta": eta, "fwd_pad": fwd_pad, "fwd_in": fwd_in,
        "bwd_pad": bwd_pad, "tmp": tmp, "active": active,
    }, h_direct, slice_err


def verify_pt_2d_init_seed(model, T, L, M, K, geom, seed):
    """Fast (<0.1s) deterministic seed & exact slice-identity check for verify.py."""
    _, _, h_direct, slice_err = _init_2d_state(model, T, L, M, K, geom, seed)
    return [float(x) for x in h_direct[:4]], float(slice_err)


def run_pt_2d(model, T, L, M, thetas, geom, n_tune=100, n_burn=200, n_meas=1600, seed=2026):
    """
    Unified exact active-cone forward-backward slice-sweep pCN + Parallel Tempering
    for (2+1)D KPZ models: softplus5 (T=0 and T>0), moore9 (T=0), bcc_bond (T=0).
    """
    t0 = time.time()
    thetas = np.asarray(thetas, dtype=np.float64)
    K = len(thetas)
    c = M // 2
    invT = 1.0 / T if T > 0.0 else 0.0

    rng, state, h_direct, init_slice_err = _init_2d_state(model, T, L, M, K, geom, seed)
    active = state["active"]  # (L, M, M)

    h_cur = h_direct.copy()
    slot = np.arange(K)
    deltas = np.where(np.abs(thetas) < 0.3, 0.90, np.where(np.abs(thetas) < 1.5, 0.55, 0.25))
    samples = np.empty((K, n_meas), dtype=np.float64)
    acc_tune = np.zeros(K)
    acc_meas = np.zeros(K)
    sw_acc = np.zeros(K - 1, dtype=int)
    sw_tot = np.zeros(K - 1, dtype=int)
    prof_neg = np.zeros((L, M, M), dtype=np.float64)
    n_prof = 0
    n_total = n_tune + n_burn + n_meas

    if model == "bcc_bond":
        e = state["e"]
        fwd = state["fwd"]
        bwd = state["bwd"]
        for step in range(n_total):
            th_slot = np.empty(K)
            dl_slot = np.empty(K)
            th_slot[slot] = thetas
            dl_slot[slot] = deltas
            c_prev = np.sqrt(1.0 - dl_slot * dl_slot)[:, None, None, None]
            d_col = dl_slot[:, None, None, None]
            step_acc = np.zeros(K)

            for t in range(L):
                sh = 1 if (t & 1) == 0 else -1
                pe = c_prev * e[t] + d_col * rng.standard_normal((K, M, M, 4))
                a0 = fwd[t]
                ax = np.roll(a0, sh, axis=1)
                ay = np.roll(a0, sh, axis=2)
                axy = np.roll(ax, sh, axis=2)
                nxt = np.maximum(
                    np.maximum(a0 + pe[:, :, :, 0], ax + pe[:, :, :, 1]),
                    np.maximum(ay + pe[:, :, :, 2], axy + pe[:, :, :, 3]),
                )
                hp = np.max(nxt + bwd[t + 1], axis=(1, 2))
                dlogp = th_slot * (hp - h_cur)
                acc = (dlogp >= 0.0) | (np.log(rng.random(K) + 1e-300) < dlogp)
                if np.any(acc):
                    e[t, acc] = pe[acc]
                    h_cur[acc] = hp[acc]
                    step_acc[acc] += 1.0
                fwd[t + 1] = np.maximum(
                    np.maximum(a0 + e[t, :, :, :, 0], ax + e[t, :, :, :, 1]),
                    np.maximum(ay + e[t, :, :, :, 2], axy + e[t, :, :, :, 3]),
                )

            for t in range(L - 1, -1, -1):
                sh = 1 if (t & 1) == 0 else -1
                pe = c_prev * e[t] + d_col * rng.standard_normal((K, M, M, 4))
                a0 = fwd[t]
                ax = np.roll(a0, sh, axis=1)
                ay = np.roll(a0, sh, axis=2)
                axy = np.roll(ax, sh, axis=2)
                nxt = np.maximum(
                    np.maximum(a0 + pe[:, :, :, 0], ax + pe[:, :, :, 1]),
                    np.maximum(ay + pe[:, :, :, 2], axy + pe[:, :, :, 3]),
                )
                hp = np.max(nxt + bwd[t + 1], axis=(1, 2))
                dlogp = th_slot * (hp - h_cur)
                acc = (dlogp >= 0.0) | (np.log(rng.random(K) + 1e-300) < dlogp)
                if np.any(acc):
                    e[t, acc] = pe[acc]
                    h_cur[acc] = hp[acc]
                    step_acc[acc] += 1.0
                bn = bwd[t + 1]
                v0 = e[t, :, :, :, 0] + bn
                v1 = np.roll(e[t, :, :, :, 1] + bn, -sh, axis=1)
                v2 = np.roll(e[t, :, :, :, 2] + bn, -sh, axis=2)
                v3 = np.roll(np.roll(e[t, :, :, :, 3] + bn, -sh, axis=1), -sh, axis=2)
                bwd[t] = np.maximum(np.maximum(v0, v1), np.maximum(v2, v3))

            rate_by_k = step_acc[slot] / (2.0 * L)
            if step < n_tune:
                acc_tune += rate_by_k
                if (step + 1) % 20 == 0:
                    r_avg = acc_tune / 20.0
                    acc_tune[:] = 0.0
                    deltas = np.where(r_avg < 0.35, np.maximum(0.03, deltas * 0.78),
                             np.where(r_avg > 0.65, np.minimum(0.99, deltas * 1.22), deltas))
            elif step >= n_tune + n_burn:
                idx_m = step - n_tune - n_burn
                samples[:, idx_m] = h_cur[slot]
                acc_meas += rate_by_k
                if idx_m % 5 == 0:
                    prof_neg += np.where(active, np.mean(e[:, slot[0]], axis=-1), 0.0)
                    n_prof += 1

            for k in range(step & 1, K - 1, 2):
                s0, s1 = slot[k], slot[k + 1]
                dlog = (thetas[k + 1] - thetas[k]) * (h_cur[s0] - h_cur[s1])
                if step >= n_tune + n_burn:
                    sw_tot[k] += 1
                if dlog >= 0.0 or np.log(rng.random() + 1e-300) < dlog:
                    slot[k], slot[k + 1] = s1, s0
                    if step >= n_tune + n_burn:
                        sw_acc[k] += 1

        # End-of-run fresh forward check
        fchk = np.full((K, M, M), NEG)
        if geom == 0: fchk[:, :, :] = 0.0
        elif geom == 1: fchk[:, c, :] = 0.0
        else: fchk[:, c, c] = 0.0
        for t in range(L):
            sh = 1 if (t & 1) == 0 else -1
            a0 = fchk
            ax = np.roll(a0, sh, axis=1)
            ay = np.roll(a0, sh, axis=2)
            axy = np.roll(ax, sh, axis=2)
            fchk = np.maximum(
                np.maximum(a0 + e[t, :, :, :, 0], ax + e[t, :, :, :, 1]),
                np.maximum(ay + e[t, :, :, :, 2], axy + e[t, :, :, :, 3]),
            )
        end_err = float(np.max(np.abs(fchk[:, c, c] - h_cur)))
        assert end_err < 1e-11, f"bcc_bond end drift error: {end_err}"
    else:
        # Site models with exact active-cone box optimization
        z = state["z"]
        eta = state["eta"]
        fwd_pad = state["fwd_pad"]
        fwd_in = state["fwd_in"]
        bwd_pad = state["bwd_pad"]
        tmp = state["tmp"]
        boxes = [_active_box_site(L, M, geom, t) for t in range(L)]
        op = _max9_pad if model == "moore9" else (_max5_pad if T == 0.0 else (lambda p: _lse5_norm_pad(p, invT)))
        is_sp = (model == "softplus5")

        for step in range(n_total):
            th_slot = np.empty(K)
            dl_slot = np.empty(K)
            th_slot[slot] = thetas
            dl_slot[slot] = deltas
            c_prev = np.sqrt(1.0 - dl_slot * dl_slot)[:, None, None]
            d_col = dl_slot[:, None, None]
            step_acc = np.zeros(K)

            # Forward sweep
            for t in range(L):
                x0, x1, y0, y1, wx, wy = boxes[t]
                nx, ny = x1 - x0, y1 - y0
                pz = c_prev * z[t, :, x0:x1, y0:y1] + d_col * rng.standard_normal((K, nx, ny))
                pe = np.logaddexp(0.0, pz) if is_sp else pz
                fi = fwd_in[t, :, x0:x1, y0:y1]
                bi = bwd_pad[t, :, x0 + 1:x1 + 1, y0 + 1:y1 + 1]
                if T == 0.0:
                    hp = np.max(fi + pe + bi, axis=(1, 2))
                else:
                    tot = np.where((fi > -0.5e30) & (bi > -0.5e30), fi + pe + bi, NEG)
                    vm = np.max(tot, axis=(1, 2))
                    hp = vm + np.log(np.sum(np.exp((tot - vm[:, None, None]) * invT), axis=(1, 2))) / invT
                dlogp = th_slot * (hp - h_cur)
                acc = (dlogp >= 0.0) | (np.log(rng.random(K) + 1e-300) < dlogp)
                if np.any(acc):
                    z[t, acc, x0:x1, y0:y1] = pz[acc]
                    eta[t, acc, x0:x1, y0:y1] = pe[acc]
                    h_cur[acc] = hp[acc]
                    step_acc[acc] += 1.0
                if T == 0.0:
                    fwd_pad[t + 1, :, x0 + 1:x1 + 1, y0 + 1:y1 + 1] = fi + eta[t, :, x0:x1, y0:y1]
                else:
                    fwd_pad[t + 1, :, x0 + 1:x1 + 1, y0 + 1:y1 + 1] = np.where(fi > -0.5e30, fi + eta[t, :, x0:x1, y0:y1], NEG)
                if wx or wy:
                    _fill_halo(fwd_pad[t + 1])
                if t + 1 < L:
                    nx0, nx1, ny0, ny1, _, _ = boxes[t + 1]
                    fwd_in[t + 1, :, nx0:nx1, ny0:ny1] = op(fwd_pad[t + 1, :, nx0:nx1 + 2, ny0:ny1 + 2])

            # Backward sweep
            for t in range(L - 1, -1, -1):
                x0, x1, y0, y1, wx, wy = boxes[t]
                nx, ny = x1 - x0, y1 - y0
                pz = c_prev * z[t, :, x0:x1, y0:y1] + d_col * rng.standard_normal((K, nx, ny))
                pe = np.logaddexp(0.0, pz) if is_sp else pz
                fi = fwd_in[t, :, x0:x1, y0:y1]
                bi = bwd_pad[t, :, x0 + 1:x1 + 1, y0 + 1:y1 + 1]
                if T == 0.0:
                    hp = np.max(fi + pe + bi, axis=(1, 2))
                else:
                    tot = np.where((fi > -0.5e30) & (bi > -0.5e30), fi + pe + bi, NEG)
                    vm = np.max(tot, axis=(1, 2))
                    hp = vm + np.log(np.sum(np.exp((tot - vm[:, None, None]) * invT), axis=(1, 2))) / invT
                dlogp = th_slot * (hp - h_cur)
                acc = (dlogp >= 0.0) | (np.log(rng.random(K) + 1e-300) < dlogp)
                if np.any(acc):
                    z[t, acc, x0:x1, y0:y1] = pz[acc]
                    eta[t, acc, x0:x1, y0:y1] = pe[acc]
                    h_cur[acc] = hp[acc]
                    step_acc[acc] += 1.0
                if t > 0:
                    px0, px1, py0, py1, pwx, pwy = boxes[t - 1]
                    tmp[:, px0:px1 + 2, py0:py1 + 2] = NEG
                    if T == 0.0:
                        tmp[:, x0 + 1:x1 + 1, y0 + 1:y1 + 1] = eta[t, :, x0:x1, y0:y1] + bi
                    else:
                        tmp[:, x0 + 1:x1 + 1, y0 + 1:y1 + 1] = np.where(bi > -0.5e30, eta[t, :, x0:x1, y0:y1] + bi, NEG)
                    if wx or wy or pwx or pwy:
                        _fill_halo(tmp)
                    bwd_pad[t - 1, :, px0 + 1:px1 + 1, py0 + 1:py1 + 1] = op(tmp[:, px0:px1 + 2, py0:py1 + 2])
                    if pwx or pwy:
                        _fill_halo(bwd_pad[t - 1])

            rate_by_k = step_acc[slot] / (2.0 * L)
            if step < n_tune:
                acc_tune += rate_by_k
                if (step + 1) % 20 == 0:
                    r_avg = acc_tune / 20.0
                    acc_tune[:] = 0.0
                    deltas = np.where(r_avg < 0.35, np.maximum(0.03, deltas * 0.78),
                             np.where(r_avg > 0.65, np.minimum(0.99, deltas * 1.22), deltas))
            elif step >= n_tune + n_burn:
                idx_m = step - n_tune - n_burn
                samples[:, idx_m] = h_cur[slot]
                acc_meas += rate_by_k
                if idx_m % 5 == 0:
                    prof_neg += np.where(active, z[:, slot[0]], 0.0)
                    n_prof += 1

            for k in range(step & 1, K - 1, 2):
                s0, s1 = slot[k], slot[k + 1]
                dlog = (thetas[k + 1] - thetas[k]) * (h_cur[s0] - h_cur[s1])
                if step >= n_tune + n_burn:
                    sw_tot[k] += 1
                if dlog >= 0.0 or np.log(rng.random() + 1e-300) < dlog:
                    slot[k], slot[k + 1] = s1, s0
                    if step >= n_tune + n_burn:
                        sw_acc[k] += 1

        # End-of-run fresh full forward pass verification
        fp = np.full((K, M + 2, M + 2), NEG)
        if geom == 0: fp[:, 1:-1, 1:-1] = 0.0
        elif geom == 1: fp[:, c + 1, 1:-1] = 0.0
        else: fp[:, c + 1, c + 1] = 0.0
        _fill_halo(fp)
        for t in range(L):
            fi2 = op(fp)
            fp[:, 1:-1, 1:-1] = np.where(fi2 > -0.5e30, fi2 + eta[t], NEG)
            _fill_halo(fp)
        h_end_chk = op(fp)[:, c, c]
        end_err = float(np.max(np.abs(h_end_chk - h_cur)))
        assert end_err < 1e-11, f"{model} T={T} end drift error: {end_err}"

    # 3D instanton diagnostics (centered at c = M // 2)
    prof = prof_neg / max(n_prof, 1)
    dx_arr = np.abs(np.arange(M) - c)
    dx_arr = np.minimum(dx_arr, M - dx_arr)
    ac1 = float(np.sum(prof[:L // 2] ** 2))
    ac2 = float(np.sum(prof[L // 2:] ** 2))
    half_ratio = float(ac1 / max(ac2, 1e-30))
    t_early = max(2, L // 8)
    w_early = prof[:t_early] ** 2
    wt_e = float(np.sum(w_early))
    rms_x_early = float(math.sqrt(np.sum(w_early * (dx_arr[None, :, None] ** 2)) / max(wt_e, 1e-30)))
    rms_y_early = float(math.sqrt(np.sum(w_early * (dx_arr[None, None, :] ** 2)) / max(wt_e, 1e-30)))
    w_t0 = prof[0] ** 2
    wt_0 = float(np.sum(w_t0))
    r_t0 = float(math.sqrt(np.sum(w_t0 * (dx_arr[:, None] ** 2 + dx_arr[None, :] ** 2)) / max(wt_0, 1e-30)))
    # Boundary magnitude at |x-c|=M//2 or |y-c|=M//2 (index 0 since c = M//2)
    bnd_t0 = float(max(np.max(np.abs(prof[0, 0, :])), np.max(np.abs(prof[0, :, 0]))))
    bnd_mid = float(max(np.max(np.abs(prof[L // 2, 0, :])), np.max(np.abs(prof[L // 2, :, 0]))))

    # Unbiased linear disorder-depression diagnostics (zero variance floor from squaring MC noise)
    act0 = active[0]
    act_end = active[L - 1]
    lin_t0_mean = float(np.mean(prof[0][act0])) if np.any(act0) else 0.0
    lin_tEnd_mean = float(np.mean(prof[L - 1][act_end])) if np.any(act_end) else 0.0
    y_in_mask = act0 & (dx_arr[None, :] <= max(2, M // 6))
    y_out_mask = act0 & (dx_arr[None, :] > max(2, M // 6))
    lin_t0_y_in = float(np.mean(prof[0][y_in_mask])) if np.any(y_in_mask) else float("nan")
    lin_t0_y_out = float(np.mean(prof[0][y_out_mask])) if np.any(y_out_mask) else float("nan")

    instanton = {
        "half1_over_half2_action": half_ratio,
        "early_t_slices": int(t_early),
        "early_rms_x": rms_x_early,
        "early_rms_y": rms_y_early,
        "early_aspect_x_over_y": float(rms_x_early / max(rms_y_early, 1e-30)),
        "t0_rms_radius": r_t0,
        "boundary_max_abs_t0": bnd_t0,
        "boundary_max_abs_mid": bnd_mid,
        "lin_t0_active_mean": lin_t0_mean,
        "lin_tEnd_active_mean": lin_tEnd_mean,
        "lin_t0_y_inner_mean": lin_t0_y_in,
        "lin_t0_y_outer_mean": lin_t0_y_out,
        "n_profiles": int(n_prof),
    }

    sw_rates = (sw_acc / np.maximum(sw_tot, 1)).tolist()
    diag = {
        "init_h_direct_first4": [float(x) for x in h_direct[:4]],
        "init_slice_err": init_slice_err,
        "end_drift_err": end_err,
        "acc_rates": (acc_meas / n_meas).tolist(),
        "swap_rates": sw_rates,
        "min_swap_rate": float(min(sw_rates)),
        "median_swap_rate": float(np.median(sw_rates)),
        "max_swap_rate": float(max(sw_rates)),
        "final_deltas": deltas.tolist(),
        "runtime_s": float(time.time() - t0),
    }
    return samples, diag, instanton


# ==============================================================================
# STANDARDIZED ANALYSIS ENGINE FOR STAGE 0 (1D) AND STAGE 2 (2D) PT-MBAR SAMPLES
# ==============================================================================
DEFAULT_FIT_WINDOWS_2D = {
    "n_bins": 90,
    "min_bin_count": 25,
    "left_neg_lnP": [10.0, 65.0],
    "left_min_offset_from_mean_u": 1.2,
    "right_u": [2.2, 14.0],
    "right_neg_lnP": [4.0, 38.0],
    "n_jackknife_blocks": 4,
}

DEFAULT_FIT_WINDOWS_1D = {
    "n_bins": 90,
    "min_bin_count": 25,
    "left_neg_lnP": [10.0, 65.0],
    "left_min_offset_from_mean_u": 1.0,
    "right_u": [1.8, 12.0],
    "right_neg_lnP": [4.0, 38.0],
    "n_jackknife_blocks": 4,
}


def _mbar_moments(h, lw0):
    w = np.exp(lw0)
    mu = float(np.sum(w * h))
    d = h - mu
    k2 = float(np.sum(w * d ** 2))
    k3 = float(np.sum(w * d ** 3))
    m4 = float(np.sum(w * d ** 4))
    m5 = float(np.sum(w * d ** 5))
    m6 = float(np.sum(w * d ** 6))
    k4 = m4 - 3.0 * k2 ** 2
    k5 = m5 - 10.0 * k3 * k2
    k6 = m6 - 15.0 * m4 * k2 - 10.0 * k3 ** 2 + 30.0 * k2 ** 3
    sig = math.sqrt(max(k2, 1e-30))
    return {
        "mean": mu, "var": k2, "std": sig,
        "S": k3 / sig ** 3, "K": k4 / k2 ** 2,
        "C5": k5 / sig ** 5, "C6": k6 / k2 ** 3,
    }


def _fit_power_law_varproj(x, y, lo, hi):
    """Exact 1D variable-projection least squares for y ~ a0 + c * x^eta (eliminating a0, c analytically)."""
    ones = np.ones_like(x)

    def sse(eta):
        X = np.column_stack([ones, x ** eta])
        coef = np.linalg.lstsq(X, y, rcond=None)[0]
        if coef[1] <= 0.0:
            return 1e30
        r = y - X @ coef
        return float(np.dot(r, r))

    res = minimize_scalar(sse, bounds=(lo, hi), method="bounded", options={"xatol": 1e-8})
    return float(res.x)


def _fit_tails_on_mbar(u_map, lw_map, mu_u_map, var_ratio_map, eta_p_th, eta_m_th, fw):
    """Fit free exponents (exact 1D variable projection) & fixed-exponent amplitudes on MBAR histograms."""
    geoms = list(u_map.keys())
    u_lo = min(float(u_map[g].min()) for g in geoms)
    u_hi = max(float(u_map[g].max()) for g in geoms)
    edges = np.linspace(u_lo, u_hi, fw["n_bins"] + 1)
    ctrs = 0.5 * (edges[:-1] + edges[1:])
    du = float(edges[1] - edges[0])

    out = {"du": du, "u_range": [u_lo, u_hi], "geoms": {}}
    for g in geoms:
        ug = u_map[g]
        lwg = lw_map[g]
        idx = np.searchsorted(edges, ug) - 1
        lp = np.full(len(ctrs), -np.inf)
        cnts = np.zeros(len(ctrs), dtype=int)
        for b in range(len(ctrs)):
            m = (idx == b)
            nb = int(m.sum())
            cnts[b] = nb
            if nb >= fw["min_bin_count"]:
                lp[b] = float(logsumexp(lwg[m])) - math.log(du)

        # Left steep tail
        ml = (
            np.isfinite(lp)
            & (ctrs < mu_u_map[g] - fw["left_min_offset_from_mean_u"])
            & (-lp >= fw["left_neg_lnP"][0])
            & (-lp <= fw["left_neg_lnP"][1])
        )
        n_l = int(ml.sum())
        if n_l >= 4:
            xl = -ctrs[ml]
            yl = -lp[ml]
            eta_m_free = _fit_power_law_varproj(xl, yl, 1.5, 6.5)
            cm_fix = float(np.linalg.lstsq(np.column_stack([np.ones_like(xl), xl ** eta_m_th]), yl, rcond=None)[0][1])
            cm_std = float(cm_fix * (var_ratio_map[g] ** (0.5 * eta_m_th)))
            l_u_span = [float(-xl.max()), float(-xl.min())]
            l_nlp_span = [float(yl.min()), float(yl.max())]
        else:
            eta_m_free = cm_fix = cm_std = float("nan")
            l_u_span = l_nlp_span = [float("nan"), float("nan")]

        # Right tail
        mr = (
            np.isfinite(lp)
            & (ctrs >= fw["right_u"][0])
            & (ctrs <= fw["right_u"][1])
            & (-lp >= fw["right_neg_lnP"][0])
            & (-lp <= fw["right_neg_lnP"][1])
        )
        n_r = int(mr.sum())
        if n_r >= 4:
            xr = ctrs[mr]
            yr = -lp[mr]
            eta_p_free = _fit_power_law_varproj(xr, yr, 0.6, 2.5)
            cp_fix = float(np.linalg.lstsq(np.column_stack([np.ones_like(xr), xr ** eta_p_th]), yr, rcond=None)[0][1])
            cp_std = float(cp_fix * (var_ratio_map[g] ** (0.5 * eta_p_th)))
            r_u_span = [float(xr.min()), float(xr.max())]
            r_nlp_span = [float(yr.min()), float(yr.max())]
        else:
            eta_p_free = cp_fix = cp_std = float("nan")
            r_u_span = r_nlp_span = [float("nan"), float("nan")]

        out["geoms"][g] = {
            "n_left_bins": n_l, "left_u_span": l_u_span, "left_neg_lnP_span": l_nlp_span,
            "eta_m_free": eta_m_free, "c_m_fix": cm_fix, "c_m_std": cm_std,
            "n_right_bins": n_r, "right_u_span": r_u_span, "right_neg_lnP_span": r_nlp_span,
            "eta_p_free": eta_p_free, "c_p_fix": cp_fix, "c_p_std": cp_std,
            "max_neg_lnP_left": float(-np.min(lp[np.isfinite(lp) & (ctrs < mu_u_map[g])])) if np.any(np.isfinite(lp) & (ctrs < mu_u_map[g])) else float("nan"),
            "max_neg_lnP_right": float(-np.min(lp[np.isfinite(lp) & (ctrs > mu_u_map[g])])) if np.any(np.isfinite(lp) & (ctrs > mu_u_map[g])) else float("nan"),
        }

    # Geometric amplitude ratios
    ratios = {}
    if "curv" in geoms and "flat" in geoms:
        ratios["c_m_curv_over_flat"] = float(out["geoms"]["curv"]["c_m_fix"] / out["geoms"]["flat"]["c_m_fix"])
        ratios["c_p_curv_over_flat"] = float(out["geoms"]["curv"]["c_p_fix"] / out["geoms"]["flat"]["c_p_fix"])
    if "cyl" in geoms and "flat" in geoms:
        ratios["c_m_cyl_over_flat"] = float(out["geoms"]["cyl"]["c_m_fix"] / out["geoms"]["flat"]["c_m_fix"])
        ratios["c_p_cyl_over_flat"] = float(out["geoms"]["cyl"]["c_p_fix"] / out["geoms"]["flat"]["c_p_fix"])
    out["ratios"] = ratios
    return out


def _eval_cgf_and_bounds(u_map, lw_map, thetas_map, sig_f, beta, w_eval_target=10.0):
    """Evaluate CGF curves, Theorem 2 inequalities, R_CGF(w), and effective CGF exponent."""
    geoms = list(u_map.keys())
    # Maximum safely supported w across geometries: 0.90 * min_g (-theta_min_g * sig_f)
    w_max_safe = min(float(-thetas_map[g][0] * sig_f) for g in geoms) * 0.92
    s_max_safe = min(float(thetas_map[g][-1] * sig_f) for g in geoms) * 0.90
    w_grid = np.linspace(1.5, max(2.0, w_max_safe), 18)
    s_grid = np.linspace(0.4, max(0.8, s_max_safe), 8)

    left_viol = 0
    right_viol = 0
    left_curve = []
    for w in w_grid:
        lf = float(logsumexp(lw_map["flat"] - w * u_map["flat"]))
        lf2 = 2.0 * float(logsumexp(lw_map["flat"] - (2.0 ** (-beta)) * w * u_map["flat"]))
        lc = float(logsumexp(lw_map["curv"] - w * u_map["curv"]))
        lc2 = 2.0 * float(logsumexp(lw_map["curv"] - (2.0 ** (-beta)) * w * u_map["curv"]))
        row = {"w": float(w), "Lam_flat": lf, "2Lam_flat": lf2, "Lam_curv": lc, "2Lam_curv": lc2}
        if "cyl" in geoms:
            ly = float(logsumexp(lw_map["cyl"] - w * u_map["cyl"]))
            row["Lam_cyl"] = ly
            if not (lf <= ly + 1e-9 and ly <= lc + 1e-9):
                left_viol += 1
        else:
            if not (lf <= lc + 1e-9):
                left_viol += 1
        if not (lf2 <= lc + 1e-9 and lc <= lc2 + 1e-9):
            left_viol += 1
        row["R_CGF"] = float(lc / lf2) if lf2 > 0.0 else float("nan")
        left_curve.append(row)

    for s in s_grid:
        lf = float(logsumexp(lw_map["flat"] + s * u_map["flat"]))
        lc = float(logsumexp(lw_map["curv"] + s * u_map["curv"]))
        lc2 = 2.0 * float(logsumexp(lw_map["curv"] + (2.0 ** (-beta)) * s * u_map["curv"]))
        if "cyl" in geoms:
            ly = float(logsumexp(lw_map["cyl"] + s * u_map["cyl"]))
            if not (lc2 <= lc + 1e-9 and lc <= ly + 1e-9 and ly <= lf + 1e-9):
                right_viol += 1
        else:
            if not (lc2 <= lc + 1e-9 and lc <= lf + 1e-9):
                right_viol += 1

    # R_CGF at min(w_eval_target, w_max_safe)
    w_ref = float(min(w_eval_target, w_max_safe))
    lf2_ref = 2.0 * float(logsumexp(lw_map["flat"] - (2.0 ** (-beta)) * w_ref * u_map["flat"]))
    lc_ref = float(logsumexp(lw_map["curv"] - w_ref * u_map["curv"]))
    r_cgf_ref = float(lc_ref / lf2_ref) if lf2_ref > 0 else float("nan")

    # CGF effective exponent eta_-^CGF = gamma / (gamma - 1) from upper third of w_grid
    cgf_eta_m = {}
    w_hi = w_grid[len(w_grid) // 2:]
    for g in geoms:
        lam_hi = np.array([float(logsumexp(lw_map[g] - w * u_map[g])) for w in w_hi])
        # Fit slope of log(Lam) vs log(w) using local finite differences on positive values
        pos = lam_hi > 1.0
        if pos.sum() >= 3:
            gam = float(np.polyfit(np.log(w_hi[pos]), np.log(lam_hi[pos]), 1)[0])
            cgf_eta_m[g] = float(gam / (gam - 1.0)) if gam > 1.05 else float("nan")
        else:
            cgf_eta_m[g] = float("nan")

    return {
        "w_max_safe": float(w_max_safe),
        "s_max_safe": float(s_max_safe),
        "w_ref": w_ref,
        "R_CGF_ref": r_cgf_ref,
        "left_violations": int(left_viol),
        "right_violations": int(right_viol),
        "cgf_eta_m": cgf_eta_m,
        "left_curve": left_curve,
    }


def analyze_pt_run_from_samples(
    samples_map, thetas_map, L, v_inf, b_g, beta, eta_p_th, eta_m_th,
    fit_windows, v_inf_se=0.0, w_eval_target=10.0,
):
    """
    Full deterministic MBAR + 4-block jackknife analysis of a PT-MBAR run (1D or 2D)
    under BOTH raw (v_inf * L) and shift-corrected (v_inf * L + b_g) centering.
    """
    geoms = list(samples_map.keys())
    full_mbar = {}
    for g in geoms:
        h, lw, gn, lam_c = solve_mbar(thetas_map[g], samples_map[g])
        mom = _mbar_moments(h, lw)
        full_mbar[g] = {"h": h, "lw": lw, "grad_norm": gn, "moments": mom, "lam_c": lam_c}

    sig_f = full_mbar["flat"]["moments"]["std"]
    var_ratios = {g: full_mbar[g]["moments"]["var"] / full_mbar["flat"]["moments"]["var"] for g in geoms}

    def run_single_dataset(mbar_dict):
        sf = mbar_dict["flat"]["moments"]["std"]
        vr = {g: mbar_dict[g]["moments"]["var"] / mbar_dict["flat"]["moments"]["var"] for g in geoms}
        res_modes = {}
        for mode, use_bg in [("raw", False), ("shift_corr", True)]:
            u_m = {}
            lw_m = {}
            mu_u_m = {}
            for g in geoms:
                shift = v_inf * L + (b_g[g] if use_bg else 0.0)
                u_m[g] = (mbar_dict[g]["h"] - shift) / sf
                lw_m[g] = mbar_dict[g]["lw"]
                mu_u_m[g] = (mbar_dict[g]["moments"]["mean"] - shift) / sf
            tails = _fit_tails_on_mbar(u_m, lw_m, mu_u_m, vr, eta_p_th, eta_m_th, fit_windows)
            cgf = _eval_cgf_and_bounds(u_m, lw_m, thetas_map, sf, beta, w_eval_target=w_eval_target)
            res_modes[mode] = {"tails": tails, "cgf": cgf}
        return res_modes

    point = run_single_dataset(full_mbar)

    # 4-block jackknife over measurement sweeps
    n_blk = int(fit_windows["n_jackknife_blocks"])
    jk_modes = []
    jk_moms = {g: [] for g in geoms}
    for blk in range(n_blk):
        sub_mbar = {}
        for g in geoms:
            smp = samples_map[g]
            n_m = smp.shape[1]
            b0 = (blk * n_m) // n_blk
            b1 = ((blk + 1) * n_m) // n_blk
            keep = np.concatenate([smp[:, :b0], smp[:, b1:]], axis=1)
            h, lw, _, _ = solve_mbar(thetas_map[g], keep, lam_init=full_mbar[g]["lam_c"])
            mom = _mbar_moments(h, lw)
            sub_mbar[g] = {"h": h, "lw": lw, "moments": mom}
            jk_moms[g].append(mom)
        jk_modes.append(run_single_dataset(sub_mbar))

    def jk_se(vals):
        arr = np.array(vals, dtype=float)
        if not np.all(np.isfinite(arr)):
            return float("nan")
        n = len(arr)
        return float(math.sqrt(((n - 1.0) / n) * np.sum((arr - arr.mean()) ** 2)))

    # Attach jackknife SEs to moments, tail fits, ratios, and R_CGF_ref
    mbar_summary = {}
    for g in geoms:
        mbar_summary[g] = {
            "grad_norm": full_mbar[g]["grad_norm"],
            "var_ratio": float(var_ratios[g]),
            "moments": dict(full_mbar[g]["moments"]),
            "moments_se": {
                k: jk_se([jk_moms[g][b][k] for b in range(n_blk)])
                for k in ("mean", "var", "std", "S", "K", "C5", "C6")
            },
        }

    for mode in ("raw", "shift_corr"):
        for g in geoms:
            g_se = {}
            for key in ("eta_m_free", "c_m_fix", "c_m_std", "eta_p_free", "c_p_fix", "c_p_std"):
                g_se[key + "_se"] = jk_se([jk_modes[b][mode]["tails"]["geoms"][g][key] for b in range(n_blk)])
            point[mode]["tails"]["geoms"][g].update(g_se)
        r_se = {}
        for rk in list(point[mode]["tails"]["ratios"].keys()):
            r_se[rk + "_se"] = jk_se([jk_modes[b][mode]["tails"]["ratios"][rk] for b in range(n_blk)])
        point[mode]["tails"]["ratios"].update(r_se)
        point[mode]["cgf"]["R_CGF_ref_se"] = jk_se([jk_modes[b][mode]["cgf"]["R_CGF_ref"] for b in range(n_blk)])

    # v_inf +/- 2*sigma sensitivity (raw centering)
    v_sens = None
    if v_inf_se > 0.0:
        v_sens = {}
        for tag, dv in [("minus_2sig", -2.0 * v_inf_se), ("plus_2sig", +2.0 * v_inf_se)]:
            u_m = {g: (full_mbar[g]["h"] - (v_inf + dv) * L) / sig_f for g in geoms}
            lw_m = {g: full_mbar[g]["lw"] for g in geoms}
            mu_u_m = {g: (full_mbar[g]["moments"]["mean"] - (v_inf + dv) * L) / sig_f for g in geoms}
            t_s = _fit_tails_on_mbar(u_m, lw_m, mu_u_m, var_ratios, eta_p_th, eta_m_th, fit_windows)
            v_sens[tag] = t_s["ratios"]

    # Gumbel comparison in standardized variable z = (h - mean) / std at z = -6.0 and z = +10.0
    gumbel_cmp = {}
    gumbel_m_map = {"flat": 6.0, "cyl": 7.0, "curv": 9.5}
    for g in geoms:
        z_s = (full_mbar[g]["h"] - full_mbar[g]["moments"]["mean"]) / full_mbar[g]["moments"]["std"]
        lwg = full_mbar[g]["lw"]
        m_g = gumbel_m_map[g]
        g_entry = {"m": m_g}
        for z_pt, tag in [(-6.0, "z_m6"), (+10.0, "z_p10")]:
            dz = 0.25
            sel = (z_s >= z_pt - dz) & (z_s <= z_pt + dz)
            if int(sel.sum()) >= 20:
                nlp_kpz = float(-(logsumexp(lwg[sel]) - math.log(2.0 * dz)))
                nlp_gum = float(gumbel_neg_log_pdf_std(z_pt, m_g))
                g_entry[tag] = {
                    "neg_lnP_kpz": nlp_kpz,
                    "neg_lnP_gumbel": nlp_gum,
                    "delta_neg_lnP": nlp_gum - nlp_kpz,
                    "log_P_ratio_kpz_over_gumbel": nlp_gum - nlp_kpz,
                    "n_samples_in_bin": int(sel.sum()),
                }
        gumbel_cmp[g] = g_entry

    return {
        "mbar": mbar_summary,
        "raw": point["raw"],
        "shift_corr": point["shift_corr"],
        "v_inf_2sig_sensitivity": v_sens,
        "gumbel_comparison": gumbel_cmp,
    }


def compute_zero_param_cgf_test(h_curv_2L, lw_curv_2L, th_curv_2L, h_flat_L, lw_flat_L, th_flat_L, L_half, v_inf):
    """
    Exact beta- and b_g-free finite-L Theorem 2 CGF ratio test:
      R_exact(theta) = Lam_curv^(2L)(-theta) / [2 * Lam_flat^(L)(-theta)]
    using zero beta and zero b_g inputs. Note that v_inf cancels identically in the
    inequality Lam_curv^(2L)(-theta) - 2*Lam_flat^(L)(-theta) >= 0 (hence in R >= 1),
    while entering the ratio value itself only through centering h - v_inf*L.
    """
    th_max = min(float(-th_curv_2L[0]), float(-th_flat_L[0])) * 0.90
    th_grid = np.linspace(0.5, th_max, 8)
    rows = []
    for th in th_grid:
        lc = float(logsumexp(lw_curv_2L - th * (h_curv_2L - v_inf * (2 * L_half))))
        lf2 = 2.0 * float(logsumexp(lw_flat_L - th * (h_flat_L - v_inf * L_half)))
        rows.append({
            "theta": float(-th),
            "Lam_curv_2L": lc,
            "2Lam_flat_L": lf2,
            "ratio": float(lc / lf2) if lf2 > 0 else float("nan"),
        })
    # Power-law extrapolations R(theta) = R_inf + A |theta|^{-p} for p in [0.34, 0.45, 0.50]
    # Note: theoretical leading subleading exponent is p = 1/(eta_- - 1) ~ 0.339 for eta_-=3.95
    # and p ~ 0.45-0.50 for effective pre-asymptotic decay. Report full sensitivity!
    ths = np.array([-r["theta"] for r in rows])
    rats = np.array([r["ratio"] for r in rows])
    extraps = {}
    for p in (0.34, 0.40, 0.45, 0.50):
        coef = np.linalg.lstsq(np.column_stack([np.ones_like(ths), ths ** (-p)]), rats, rcond=None)[0]
        r_inf = float(coef[0])
        c_ratio_implied = float(0.25 * (r_inf ** (-(ETA_M_2D - 1.0)))) if r_inf > 0 else float("nan")
        extraps[f"p={p:.2f}"] = {"R_inf": r_inf, "implied_c_m_ratio": c_ratio_implied}
    return {"L_half": int(L_half), "L_full": int(2 * L_half), "curve": rows, "extrapolations": extraps}
