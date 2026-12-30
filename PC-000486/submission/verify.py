#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-000486 (PC-486):
  "Sources of residual nonequilibrium quasiparticles in superconducting qubits"

Revision (Round 2) addressing Reviewers' Requests 1 and 2 on Issue #11571.
Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access.
Reproduces every theorem check, bound, numerical convergence test, dataset re-analysis,
consistent Vepsalainen parameter audit (mean & median conditional ranges), full parameter-box
Vepsalainen trapping-rate bound on s (with exact coupling-theorem upper bound & interior r*
optimum), updated parity-localization crossover, Chang-Lin conditional feasibility map,
and regime-map number reported in SOLUTION.md and CHANGES.md, exiting 0 iff all assertions pass.
"""
import time
import numpy as np
from scipy import special, integrate, optimize, linalg, fft

T_START = time.perf_counter()

# ==============================================================================
# PHYSICAL CONSTANTS & CANONICAL MATERIAL PARAMETERS
# ==============================================================================
H_EVS = 4.135667696e-15          # Planck constant [eV s]
HBAR_EVS = H_EVS / (2.0 * np.pi) # Reduced Planck constant [eV s]
KB_EVK = 8.617333262e-5          # Boltzmann constant [eV / K]
E_CHARGE = 1.602176634e-19       # Elementary charge [J / eV]

R_AL_20NS = 1.0 / 20e-9          # 5.0e7 s^-1 (Martinis 2021 / Anthony-Petersen 2024 / Chang 2025)
R_AL_88NS = 1.0 / 88e-9          # 1.136e7 s^-1 (Kurilovich et al. 2025, Willow Al/Si)
R_AL_170NS = 1.0 / 170e-9        # 5.882e6 s^-1 (Wang et al. 2014 Device B1, Al/sapphire)
R0_AL_BARE = 43.6 / 400e-9       # 1.09e8 s^-1 (Lenander 2011 App. D, tau_0 = 400 ns)
TAU_PB_AL = 0.26e-9              # Al 2*Delta phonon pair-breaking time [s] (Kaplan 1976)
DELTA_AL_STD = 180e-6            # Standard thin-film Al gap [eV]
DELTA_AL_LIN = 186.5e-6          # Measured Al gap in Lin et al. 2026 (Tc = 1.23 K) [eV]
NCP_AL = 4.0e6                   # Cooper-pair density in Al [um^-3] (Wang 2014 / Vepsalainen 2020)


# ==============================================================================
# CORE KINETIC HELPERS (PILLAR 1)
# ==============================================================================
def steady_params(r, s, g_st):
    """Return (x0, x_minus, gamma_eff) for dx/dt = -r x^2 - s x + g_st = -r(x-x0)(x+x_minus)."""
    gamma_eff = np.sqrt(s * s + 4.0 * r * g_st)
    x0 = (gamma_eff - s) / (2.0 * r)
    xm = (gamma_eff + s) / (2.0 * r)
    return float(x0), float(xm), float(gamma_eff)


def mean_field_x(r, s, g_tot):
    return float((np.sqrt(s * s + 4.0 * r * g_tot) - s) / (2.0 * r))


def _eval_Ik_quad(alpha, z, k, epsrel=1e-12):
    """
    Machine-precision evaluation of
      I_k(alpha, z) = int_0^inf u^(alpha - 1 + k) (1 + u)^(-alpha - 1) exp(-z u) du
                    = z^(-(alpha + k)) * int_0^inf w^(p - 1) (1 + w/z)^(-alpha - 1) exp(-w) dw,
    where p = alpha + k and w = z*u.
    Returns (log_shift, scaled_integral) such that I_k = scaled_integral * exp(log_shift).
    """
    p = alpha + k
    b = z + 1.0 - k
    w_peak = (-b + np.sqrt(b * b + 4.0 * p * z)) / 2.0
    t_peak = np.log(max(w_peak, 1e-300))

    def log_f_t(t):
        w = np.exp(min(t, 700.0))
        x = w / z
        lp = np.log(x) if x > 1e15 else np.log1p(x)
        return p * t - (alpha + 1.0) * lp - w

    shift = log_f_t(t_peak)
    v_lo = -45.0

    def f1(v):
        t = t_peak + v / p
        w = np.exp(t) if t > -700.0 else 0.0
        x = w / z
        lp = np.log(x) if x > 1e15 else np.log1p(x)
        arg = p * t - (alpha + 1.0) * lp - w - shift
        return (1.0 / p) * np.exp(arg) if arg > -700.0 else 0.0

    v_z = p * (np.log(z) - t_peak)
    pts1 = sorted(set(v for v in (v_z, -20.0 * p, -5.0 * p, -1.0 * p) if v_lo < v < 0.0)) or None
    val1, _ = integrate.quad(f1, v_lo, 0.0, points=pts1, epsabs=1e-15, epsrel=epsrel, limit=250)

    t_hi = t_peak + 1.0
    while log_f_t(t_hi) - shift > -50.0 and t_hi < t_peak + 200.0:
        t_hi += 1.5
    t_z = np.log(z)
    pts2 = [t_z] if (t_peak < t_z < t_hi) else None

    def f2(t):
        arg = log_f_t(t) - shift
        return np.exp(arg) if arg > -700.0 else 0.0

    val2, _ = integrate.quad(f2, t_peak, t_hi, points=pts2, epsabs=1e-15, epsrel=epsrel, limit=250)
    return shift - p * np.log(z), val1 + val2


def exact_exp_moments_quad(r, s, g_st, lam, qbar, epsrel=1e-12):
    """Exact (<x>, <x^2>) for exponential jumps via split quadrature."""
    x0, xm, gamma_eff = steady_params(r, s, g_st)
    if lam == 0.0 or qbar == 0.0:
        return x0, x0 * x0
    if gamma_eff == 0.0:
        kappa = lam / (r * qbar)
        x_mf = np.sqrt(lam * qbar / r)
        arg = 2.0 * np.sqrt(kappa)
        x1 = x_mf * (special.k0e(arg) / special.k1e(arg))
        x2 = lam * qbar / r
        return float(x1), float(x2)
    alpha = lam / gamma_eff
    z = gamma_eff / (r * qbar)
    s0, v0 = _eval_Ik_quad(alpha, z, 0, epsrel=epsrel)
    s1, v1 = _eval_Ik_quad(alpha, z, 1, epsrel=epsrel)
    s2, v2 = _eval_Ik_quad(alpha, z, 2, epsrel=epsrel)
    eu1 = (v1 / v0) * np.exp(s1 - s0)
    eu2 = (v2 / v0) * np.exp(s2 - s0)
    dx1 = (gamma_eff / r) * eu1
    dx2 = (gamma_eff / r) ** 2 * eu2
    return float(x0 + dx1), float(x0 * x0 + 2.0 * x0 * dx1 + dx2)


def exact_exp_mean_kummer(r, s, g_st, lam, qbar):
    """
    Exact Tricomi U closed-form mean using Kummer identity U(a, 0, z) = z * U(a+1, 2, z),
    avoiding SciPy's loss of precision in hyperu(a, 0, z) at small a, z.
    """
    x0, xm, gamma_eff = steady_params(r, s, g_st)
    if lam == 0.0 or qbar == 0.0:
        return x0
    if gamma_eff == 0.0:
        kappa = lam / (r * qbar)
        x_mf = np.sqrt(lam * qbar / r)
        arg = 2.0 * np.sqrt(kappa)
        return float(x_mf * (special.k0e(arg) / special.k1e(arg)))
    alpha = lam / gamma_eff
    z = gamma_eff / (r * qbar)
    return float(x0 + (lam / r) * (special.hyperu(alpha + 1.0, 1.0, z) / (z * special.hyperu(alpha + 1.0, 2.0, z))))


def E_ln_exp(qbar):
    """For q ~ Exp(qbar), E[ln(1 + q/c)] = exp(c/qbar) * E_1(c/qbar)."""
    def fn(c):
        z = c / qbar
        if z > 500.0:
            return (1.0 / z) * (1.0 - 1.0 / z + 2.0 / z**2 - 6.0 / z**3 + 24.0 / z**4)
        if z < 1e-12:
            return float(np.exp(z) * (-np.log(z) - np.euler_gamma))
        return float(np.exp(z) * special.exp1(z))
    return fn


def E_ln_det(q0):
    return lambda c: float(np.log1p(q0 / c))


def E_ln_powerlaw(qmin, qmax, eta):
    norm = (qmax**(1.0 - eta) - qmin**(1.0 - eta)) / (1.0 - eta)
    def fn(c):
        val, _ = integrate.quad(
            lambda u: np.log1p(np.exp(u) / c) * np.exp((1.0 - eta) * u),
            np.log(qmin), np.log(qmax), epsabs=1e-13, epsrel=1e-11
        )
        return float(val / norm)
    return fn


def universal_bounds(r, s, g_st, species):
    """
    Theorem 1B universal bounds for arbitrary multi-species burst distributions:
      x_LB <= <x> <= x_UB <= x_MF(g_tot).
    """
    x0, xm, gamma_eff = steady_params(r, s, g_st)
    g_tot = g_st + sum(sp["lam"] * sp["qbar"] for sp in species)
    x_mf = mean_field_x(r, s, g_tot)
    if gamma_eff > 0.0:
        c0 = gamma_eff / r
        x_sparse = x0 + (1.0 / r) * sum(sp["lam"] * sp["E_ln"](c0) for sp in species)
        x_ub = min(x_mf, x_sparse)
    else:
        x_ub = x_mf
    if sum(sp["lam"] for sp in species) == 0.0:
        return x0, x0, x0

    def resid(x):
        return (x - x0) - (1.0 / r) * sum(sp["lam"] * sp["E_ln"](x + xm) for sp in species)

    lo = x0 + 1e-30 if gamma_eff == 0.0 else x0
    hi = x_ub * 1.0001 + 1e-18
    while resid(hi) < 0.0:
        hi *= 2.0
    x_lb = float(optimize.brentq(resid, lo, hi, xtol=1e-24, rtol=1e-13))
    return x_lb, float(x_ub), float(x_mf)


def exact_pdmp_mc(r, s, g_st, species_mc, n_jumps=200000, n_burn=15000, seed=42):
    """
    Exact event-driven PDMP Monte Carlo with ZERO ODE time-discretization error.
    Uses exact analytical Riccati flow and exact analytical integrals between jumps.
    By PASTA, pre-jump states X(t_k^-) follow the exact stationary distribution.
    Returns (mean_x, se_mean_x, mean_x2, med_x).
    """
    rng = np.random.default_rng(seed)
    x0, xm, gamma_eff = steady_params(r, s, g_st)
    lams = np.array([sp[0] for sp in species_mc], dtype=float)
    lam_tot = float(lams.sum())
    probs = lams / lam_tot

    n_tot = n_burn + n_jumps
    dts = rng.exponential(1.0 / lam_tot, size=n_tot)
    if len(species_mc) == 1:
        qs = species_mc[0][1](rng, n_tot)
    else:
        kinds = rng.choice(len(species_mc), size=n_tot, p=probs)
        qs = np.empty(n_tot)
        for idx, (_, sampler) in enumerate(species_mc):
            m = (kinds == idx)
            qs[m] = sampler(rng, int(m.sum()))

    x = x0 + float(qs[0])
    n_blocks = 20
    blk_sz = n_jumps // n_blocks
    blk_t = np.zeros(n_blocks)
    blk_ix = np.zeros(n_blocks)
    blk_ix2 = np.zeros(n_blocks)
    pre_jump = np.empty(n_jumps)

    if gamma_eff == 0.0:
        for k in range(n_tot):
            dt = float(dts[k])
            denom = 1.0 + r * x * dt
            x_end = x / denom
            if k >= n_burn:
                j = k - n_burn
                b = min(j // blk_sz, n_blocks - 1)
                blk_t[b] += dt
                blk_ix[b] += np.log(denom) / r
                blk_ix2[b] += (x - x_end) / r
                pre_jump[j] = x_end
            x = x_end + float(qs[k])
    else:
        for k in range(n_tot):
            dt = float(dts[k])
            y = x - x0
            arg = gamma_eff * dt
            ef = np.exp(-arg) if arg < 700.0 else 0.0
            ome = -np.expm1(-arg) if arg < 700.0 else 1.0
            denom = gamma_eff + r * y * ome
            y_end = y * gamma_eff * ef / denom
            x_end = x0 + y_end
            if k >= n_burn:
                j = k - n_burn
                b = min(j // blk_sz, n_blocks - 1)
                int_x = x0 * dt + np.log1p((r * y / gamma_eff) * ome) / r
                int_x2 = ((x - x_end) - s * int_x + g_st * dt) / r
                blk_t[b] += dt
                blk_ix[b] += int_x
                blk_ix2[b] += int_x2
                pre_jump[j] = x_end
            x = x_end + float(qs[k])

    blk_means = blk_ix / blk_t
    mean_x = float(blk_ix.sum() / blk_t.sum())
    se_mean_x = float(np.std(blk_means, ddof=1) / np.sqrt(n_blocks))
    mean_x2 = float(blk_ix2.sum() / blk_t.sum())
    med_x = float(np.median(pre_jump))
    return mean_x, se_mean_x, mean_x2, med_x


# ==============================================================================
# SUITE 1: EXACT STOCHASTIC KINETIC THEORY (THEOREMS 1A, 1B, 1C) & CONVERGENCE
# ==============================================================================
def run_suite_1():
    print("=" * 78)
    print("SUITE 1: EXACT RICCATI PDMP KINETIC THEORY (THEOREMS 1A-1C) & CONVERGENCE")
    print("=" * 78)
    cases = [
        ("Pure recomb sparse (k=1e-4)",   R_AL_20NS, 0.0,  0.0,                    0.05,  1e-5),
        ("Pure recomb intermed (k=1)",    R_AL_20NS, 0.0,  0.0,                    50.0,  1e-6),
        ("Pure recomb dense (k=100)",     R_AL_20NS, 0.0,  0.0,                    5000., 1e-6),
        ("Steady bg x0=4e-8 + HE bursts", R_AL_20NS, 0.0,  R_AL_20NS * (4e-8)**2,  0.058, 1.75e-6),
        ("Trapping s=8kHz + HE bursts",   R_AL_20NS, 8e3,  0.0,                    0.058, 1e-5),
        ("Trapping s=8kHz + stress",      R_AL_20NS, 8e3,  0.0,                    15.0,  1e-8),
        ("Combined s=1kHz + g_st + b",    R_AL_20NS, 1e3,  1e-7,                   1.0,   5e-6),
    ]
    for name, r, s, g_st, lam, qbar in cases:
        x1q, x2q = exact_exp_moments_quad(r, s, g_st, lam, qbar, epsrel=1e-12)
        x1k = exact_exp_mean_kummer(r, s, g_st, lam, qbar)
        g_tot = g_st + lam * qbar
        cons_err = abs(r * x2q + s * x1q - g_tot) / g_tot
        rel_qk = abs(x1q - x1k) / x1q
        xmc, semc, x2mc, xmed = exact_pdmp_mc(
            r, s, g_st, [(lam, lambda rng, n, qb=qbar: rng.exponential(qb, n))],
            n_jumps=200000, n_burn=15000, seed=101
        )
        xlb, xub, xmf = universal_bounds(r, s, g_st, [{"lam": lam, "qbar": qbar, "E_ln": E_ln_exp(qbar)}])
        z_mc = abs(xmc - x1q) / max(semc, 1e-30)
        assert rel_qk < 2e-6, f"Kummer mismatch: {rel_qk}"
        assert cons_err < 2e-6, f"Conservation error: {cons_err}"
        assert xlb <= x1q * (1.0 + 1e-10) and x1q <= xub * (1.0 + 1e-10), "Universal bound failed"
        assert z_mc < 4.5 and abs(xmc - x1q) / x1q < 5e-3, f"MC mismatch: z={z_mc}"
        print(
            f"  {name:31s} | <x>={x1q:.5e} | kum={rel_qk:.1e} cons={cons_err:.1e} "
            f"MC_err={abs(xmc-x1q)/x1q:.2e} ({z_mc:.1f}sig) | LB/ex={xlb/x1q:.4f} UB/ex={xub/x1q:.4f} ex/MF={x1q/xmf:.4f}"
        )

    # Non-exponential distributions: deterministic & power-law LEE (eta=2.5)
    print("\n  [Non-exponential universal bounds & sparse pure-recombination check]")
    for k_t in [1e-4, 1e-2, 1.0, 100.0]:
        q0 = 1e-6
        lam = k_t * R_AL_20NS * q0
        xmc, semc, _, xmed = exact_pdmp_mc(
            R_AL_20NS, 0.0, 0.0, [(lam, lambda rng, n, q=q0: np.full(n, q))],
            n_jumps=200000, n_burn=10000, seed=202
        )
        xlb, xub, xmf = universal_bounds(R_AL_20NS, 0.0, 0.0, [{"lam": lam, "qbar": q0, "E_ln": E_ln_det(q0)}])
        assert xlb <= xmc + 4 * semc and xmc - 4 * semc <= xub
        x_sp = (lam / R_AL_20NS) * np.exp(k_t) * special.exp1(k_t) if k_t < 1.0 else np.nan
        med_an = lam / (R_AL_20NS * np.log(2.0))
        if k_t == 1e-4:
            assert abs(xmc - x_sp) / x_sp < 5e-3
            assert abs(xmed - med_an) / med_an < 2e-2
        print(
            f"  Deterministic k={k_t:7.1e} | MC={xmc:.5e} LB/MC={xlb/xmc:.4f} UB/MC={xub/xmc:.4f} "
            f"| sparse_an={x_sp:.5e} med/med_an={xmed/med_an:.3f}"
        )

    qmin, qmax, eta = 1e-8, 1e-5, 2.5
    norm_pl = (qmax**(1.0 - eta) - qmin**(1.0 - eta)) / (1.0 - eta)
    qbar_pl = (qmax**(2.0 - eta) - qmin**(2.0 - eta)) / (2.0 - eta) / norm_pl
    def samp_pl(rng, n):
        u = rng.random(n)
        return (qmin**(1.0 - eta) + u * (qmax**(1.0 - eta) - qmin**(1.0 - eta)))**(1.0 / (1.0 - eta))
    for s_val in [0.0, 100.0, 8000.0]:
        xmc, semc, _, _ = exact_pdmp_mc(R_AL_20NS, s_val, 0.0, [(5.0, samp_pl)], n_jumps=300000, seed=303)
        xlb, xub, xmf = universal_bounds(
            R_AL_20NS, s_val, 0.0, [{"lam": 5.0, "qbar": qbar_pl, "E_ln": E_ln_powerlaw(qmin, qmax, eta)}]
        )
        z_ub = (xmc - xub) / semc
        assert xlb <= xmc + 4.0 * semc and xmc - 4.0 * semc <= xub
        print(
            f"  Power-law(eta=2.5) s={s_val:5.0f} | MC={xmc:.5e}+/-{semc:.1e} "
            f"LB/UB={xlb/xub:.4f} z_ub={z_ub:+.1f}sig MC/MF={xmc/xmf:.4f}"
        )

    # Numerical convergence proof: quadrature tolerance + MC N^(-1/2) convergence
    print("\n  [Convergence checks: quadrature epsrel & MC sample size N]")
    x_ref, _ = exact_exp_moments_quad(R_AL_20NS, 1e3, 1e-7, 1.0, 5e-6, epsrel=1e-13)
    for tol in [1e-6, 1e-9, 1e-12]:
        xt, _ = exact_exp_moments_quad(R_AL_20NS, 1e3, 1e-7, 1.0, 5e-6, epsrel=tol)
        err_q = abs(xt - x_ref) / x_ref
        assert err_q < 50.0 * tol
        print(f"    Quad epsrel={tol:.0e}: rel_diff vs 1e-13 = {err_q:.2e}")
    x_ex_mc, _ = exact_exp_moments_quad(R_AL_20NS, 0.0, 0.0, 0.05, 1e-5)
    mc_ses = []
    for nj in [10000, 100000, 400000]:
        xm_c, se_c, _, _ = exact_pdmp_mc(
            R_AL_20NS, 0.0, 0.0, [(0.05, lambda rng, n: rng.exponential(1e-5, n))],
            n_jumps=nj, n_burn=5000, seed=404
        )
        mc_ses.append(se_c)
        print(f"    MC N={nj:7d}: rel_err={abs(xm_c-x_ex_mc)/x_ex_mc:.2e}, rel_SE={se_c/x_ex_mc:.2e}")
    assert mc_ses[0] / mc_ses[2] > 4.0, "MC SE did not scale as N^-1/2"
    print("  SUITE 1 PASSED.\n")


# ==============================================================================
# SUITE 2: 2D ROTHWARF-TAYLOR ADIABATIC REDUCTION & FINITE SUBSTRATE PULSE
# ==============================================================================
def run_suite_2():
    print("=" * 78)
    print("SUITE 2: 2D ROTHWARF-TAYLOR REDUCTION & FINITE SUBSTRATE DELIVERY DURATION")
    print("=" * 78)
    beta = 1.0 / TAU_PB_AL
    s_test = 1e3
    q_init = 1e-5

    def solve_2d_rt(tau_es, rtol=1e-10, n_pts=4000):
        def ode(t, u):
            x, y = u
            return [-R0_AL_BARE * x * x - s_test * x + 2.0 * beta * y,
                    0.5 * R0_AL_BARE * x * x - (beta + 1.0 / tau_es) * y]
        def jac(t, u):
            x, y = u
            return [[-2.0 * R0_AL_BARE * x - s_test, 2.0 * beta],
                    [R0_AL_BARE * x, -(beta + 1.0 / tau_es)]]
        t_end = 20.0 / s_test
        t_grid = np.concatenate([[0.0], np.geomspace(1e-12, t_end, n_pts)])
        sol = integrate.solve_ivp(ode, [0.0, t_end], [q_init, 0.0], method="Radau",
                                  jac=jac, t_eval=t_grid, rtol=rtol, atol=1e-18)
        return float(integrate.trapezoid(sol.y[0], sol.t))

    for tau_es_ns in [0.1, 1.0, 10.0, 100.0]:
        tau_es = tau_es_ns * 1e-9
        r_eff = R0_AL_BARE / (1.0 + beta * tau_es)
        fl_2d = solve_2d_rt(tau_es)
        fl_1d = (1.0 / r_eff) * np.log1p(r_eff * q_init / s_test)
        rel = (fl_2d - fl_1d) / fl_1d
        assert abs(rel) < 5e-5, f"2D RT reduction diff too large: {rel}"
        print(f"  2D RT tau_es={tau_es_ns:5.1f} ns (r_eff=1/{1e9/r_eff:6.1f} ns): fl_2D={fl_2d:.6e} fl_1D={fl_1d:.6e} rel={rel:+.2e}")

    f_c1 = solve_2d_rt(10e-9, rtol=1e-7, n_pts=1000)
    f_c2 = solve_2d_rt(10e-9, rtol=1e-10, n_pts=4000)
    f_c3 = solve_2d_rt(10e-9, rtol=1e-12, n_pts=8000)
    assert abs(f_c2 - f_c3) / f_c3 < 1e-5
    print(f"  2D RT convergence: |1k-8k|/8k = {abs(f_c1-f_c3)/f_c3:.2e}, |4k-8k|/8k = {abs(f_c2-f_c3)/f_c3:.2e}")

    print("\n  [Finite substrate phonon delivery duration tau_sub (q=1e-5, r=(20ns)^-1, s=1kHz)]")
    fl_inst = (1.0 / R_AL_20NS) * np.log1p(R_AL_20NS * q_init / s_test)
    for tau_us in [1.0, 10.0, 50.0, 200.0, 1000.0]:
        tau_sub = tau_us * 1e-6
        def f_ode(t, u):
            x = u[0]
            g = (q_init / tau_sub) * np.exp(-t / tau_sub) if t / tau_sub < 500.0 else 0.0
            return [-R_AL_20NS * x * x - s_test * x + g]
        t_end = max(20.0 / s_test, 20.0 * tau_sub)
        t_g = np.concatenate([[0.0], np.geomspace(1e-9, t_end, 4000)])
        sol = integrate.solve_ivp(f_ode, [0.0, t_end], [0.0], method="Radau", t_eval=t_g, rtol=1e-10, atol=1e-18)
        fl_fin = float(integrate.trapezoid(sol.y[0], sol.t))
        ratio = fl_fin / fl_inst
        assert ratio >= 1.0 - 1e-5
        print(f"    tau_sub={tau_us:6.1f} us (r*q*tau_sub={R_AL_20NS*q_init*tau_sub:5.3f}): fl_fin/fl_inst={ratio:.4f}, x_peak/q={sol.y[0].max()/q_init:.4f}")
    print("  SUITE 2 PASSED.\n")


# ==============================================================================
# SUITE 3: EXACT Z2 PARITY SATURATION, PSD vs TM SPLITTING, s-LOCALIZATION CROSSOVER
# ==============================================================================
def fast_cox_psd_and_tm(r, s, lam, q0, gamma_p, gamma_st, dt_samp=10e-3, T_trace=400.0, n_traces=160, seed=77):
    """Exact continuous-time Cox process driven by Riccati PDMP (g_st=0, s>0)."""
    rng = np.random.default_rng(seed)
    n_steps = int(round(T_trace / dt_samp))
    freqs = np.fft.rfftfreq(n_steps, d=dt_samp)
    psd_accum = np.zeros_like(freqs)
    n_flips = 0
    n_total = 0

    t_cut = max(25.0 / s, (1.0 / s) * np.log(max(gamma_p * q0 * dt_samp / 1e-11, 10.0)))
    n_cut_bins = int(np.ceil(t_cut / dt_samp)) + 2

    for _ in range(n_traces):
        t_burn = min(t_cut, 20.0)
        n_b = rng.poisson(lam * (T_trace + t_burn))
        t_bursts = np.sort(rng.uniform(-t_burn, T_trace, size=n_b))
        phi_bins = np.full(n_steps, gamma_st * dt_samp, dtype=float)

        x = 0.0
        t_cur = -t_burn
        b_idx = 0
        while b_idx < n_b:
            tb = float(t_bursts[b_idx])
            if x > 0.0:
                k_start = max(0, int(np.floor(t_cur / dt_samp)))
                k_end = min(n_steps, int(np.floor(tb / dt_samp)) + 1)
                for k in range(k_start, k_end):
                    t_a = max(t_cur, k * dt_samp)
                    t_b = min(tb, (k + 1) * dt_samp)
                    dt = t_b - t_a
                    if dt <= 0.0:
                        continue
                    arg = s * dt
                    ef = np.exp(-arg) if arg < 700.0 else 0.0
                    ome = -np.expm1(-arg) if arg < 700.0 else 1.0
                    phi_bins[k] += (gamma_p / r) * np.log1p((r * x / s) * ome)
                    x = x * s * ef / (s + r * x * ome)
                    t_cur = t_b
                    if x * gamma_p * dt_samp < 1e-12:
                        x = 0.0
                        break
                if x > 0.0 and tb > t_cur:
                    dt = tb - t_cur
                    arg = s * dt
                    ef = np.exp(-arg) if arg < 700.0 else 0.0
                    ome = -np.expm1(-arg) if arg < 700.0 else 1.0
                    x = x * s * ef / (s + r * x * ome)
            x += q0
            t_cur = tb
            b_idx += 1

        if x > 0.0 and t_cur < T_trace:
            k_start = max(0, int(np.floor(t_cur / dt_samp)))
            k_end = min(n_steps, k_start + n_cut_bins)
            for k in range(k_start, k_end):
                t_a = max(t_cur, k * dt_samp)
                t_b = (k + 1) * dt_samp
                dt = t_b - t_a
                if dt <= 0.0:
                    continue
                arg = s * dt
                ef = np.exp(-arg) if arg < 700.0 else 0.0
                ome = -np.expm1(-arg) if arg < 700.0 else 1.0
                phi_bins[k] += (gamma_p / r) * np.log1p((r * x / s) * ome)
                x = x * s * ef / (s + r * x * ome)
                t_cur = t_b
                if x * gamma_p * dt_samp < 1e-12:
                    break

        p_flips = 0.5 * (-np.expm1(-2.0 * phi_bins))
        flips = rng.random(n_steps) < p_flips
        n_flips += int(flips.sum())
        n_total += n_steps
        init_sign = 1.0 if rng.random() < 0.5 else -1.0
        cum_flips = np.empty(n_steps, dtype=np.int64)
        cum_flips[0] = 0
        cum_flips[1:] = np.cumsum(flips[:-1])
        P = np.where((cum_flips & 1) == 0, init_sign, -init_sign)

        fft_P = np.fft.rfft(P)
        psd_accum += (np.abs(fft_P) ** 2) * (dt_samp / n_steps)

    psd = psd_accum / n_traces

    def fit_band(f_lo, f_hi):
        m = (freqs >= f_lo) & (freqs <= f_hi)
        def loss(lg):
            G = np.exp(lg[0])
            mod = 4.0 * G / ((2.0 * np.pi * freqs[m]) ** 2 + (2.0 * G) ** 2)
            return float(np.mean((np.log(psd[m]) - np.log(mod)) ** 2))
        res = optimize.minimize(loss, [np.log(0.15)], method="Nelder-Mead")
        return float(np.exp(res.x[0]))

    G_low = fit_band(0.005, 1.5)
    G_wide = fit_band(0.005, 20.0)
    p_emp = n_flips / n_total
    G_tm = float(-0.5 * np.log(1.0 - 2.0 * p_emp) / dt_samp)

    G_psd_an = float(gamma_st + 0.5 * lam * (1.0 - (1.0 + r * q0 / s) ** (-2.0 * gamma_p / r)))
    us = np.linspace(1e-6, dt_samp - 1e-6, 500)
    sum_p = 0.0
    for u in us:
        F_prev = 0.0
        for m in range(40):
            T_hi = (m + 1) * dt_samp - u
            F_cur = (gamma_p / r) * np.log1p((r * q0 / s) * (-np.expm1(-s * T_hi)))
            phi_m = F_cur - F_prev
            F_prev = F_cur
            if phi_m < 1e-12:
                break
            sum_p += 0.5 * (-np.expm1(-2.0 * phi_m))
    mfpb = sum_p / len(us)
    G_tm_an = float(gamma_st + lam * mfpb)
    return G_psd_an, G_low, G_wide, G_tm_an, G_tm, float(mfpb)


def run_suite_3():
    print("=" * 78)
    print("SUITE 3: Z2 PARITY SATURATION, PSD vs TM SPLITTING, & s-LOCALIZATION BOUNDARY")
    print("=" * 78)
    gp1 = 2.28e10  # Lin 2026 Q2 |1> tunneling coeff [s^-1]
    gp0 = 1.66e9   # Lin 2026 Q2 |0> tunneling coeff [s^-1]

    test_cases = [
        ("Unsaturated (Phi=0.05)",         1e3, 10e-3, 2.2e-9, gp1),
        ("Crossover   (Phi=0.52)",         1e3, 10e-3, 2.3e-8, gp1),
        ("Fast decay  (s=5kHz,dt=20ms)",   5e3, 20e-3, 1.9e-6, gp1),
        ("Mid decay   (s=1kHz,dt=10ms)",   1e3, 10e-3, 1.9e-6, gp1),
        ("Slow decay  (s=200Hz,dt=10ms)", 200., 10e-3, 1.9e-6, gp1),
        ("Saturated |0> (s=1kHz,dt=10ms)", 1e3, 10e-3, 1.9e-6, gp0),
    ]
    for label, sv, dts, q0, gp in test_cases:
        phi = (gp / R_AL_20NS) * np.log1p(R_AL_20NS * q0 / sv)
        G_naive = 0.05 + gp * (0.20 / R_AL_20NS) * np.log1p(R_AL_20NS * q0 / sv)
        gpa, glo, gwi, gta, gtm, mfpb = fast_cox_psd_and_tm(
            R_AL_20NS, sv, 0.20, q0, gp, 0.05, dt_samp=dts, T_trace=400.0, n_traces=160, seed=77
        )
        assert abs(glo - gpa) / gpa < 0.08, f"Low-freq PSD mismatch: {glo} vs {gpa}"
        assert abs(gtm - gta) / gta < 0.05, f"TM mismatch: {gtm} vs {gta}"
        print(
            f"  {label:30s} | Phi={phi:6.2f} Naive={G_naive:6.2f} | "
            f"PSD_an={gpa:.4f} low={glo:.4f} wide={gwi:.4f} | TM_an={gta:.4f} sim={gtm:.4f} (fl/b={mfpb:.2f})"
        )

    # Exact s-localization boundary for Campbell Z2 saturation across 1/r in [20, 170] ns:
    # Remaining parity fluence after time t is Phi_rem(t) = (gp/r)*ln(1/(1-exp(-s*t))) for r*q>>s,
    # dropping below 1/2 at t_tail = (1/s) * ln(1 / (1 - exp(-r/(2*gp)))) ~ (1/s) * ln(2*gp/r).
    print("\n  [Z2 Burst-Localization Threshold vs Trapping Rate s across 1/r in [20, 170] ns]")
    V_Al = 1e7
    q_per_eV = 0.57 * 0.25 / (DELTA_AL_LIN * V_Al * NCP_AL)
    q_100keV = 1e5 * q_per_eV
    for r_ns in [20.0, 36.3, 88.0, 170.0]:
        rv = 1.0 / (r_ns * 1e-9)
        ln_f = float(np.log(1.0 / (-np.expm1(-rv / (2.0 * gp1)))))
        print(
            f"    1/r={r_ns:5.1f} ns: ln(2*gp1/r)={ln_f:.3f} | "
            f"s_ov = lam*ln(2*gp1/r): 5mHz->{5e-3*ln_f:.4f}, 10mHz->{10e-3*ln_f:.4f}, 20mHz->{20e-3*ln_f:.4f} s^-1"
        )
        assert (20e-3 * ln_f / 33.0) < 0.01
    print("    Duty cycle lam*t_tail = s_ov/s at representative s (for 1/r=20ns / 88ns / 170ns):")
    for lam_ion in [5e-3, 10e-3, 20e-3]:
        print(f"      lam_ion = {lam_ion*1e3:4.1f} mHz:")
        for sv in [0.1, 0.3, 0.5, 1.0, 1.8, 5.0, 33.0, 100.0]:
            duties = []
            for r_ns in [20.0, 88.0, 170.0]:
                rv = 1.0 / (r_ns * 1e-9)
                ln_f = float(np.log(1.0 / (-np.expm1(-rv / (2.0 * gp1)))))
                duties.append(lam_ion * ln_f / sv)
            phi_88 = (gp1 / R_AL_88NS) * np.log1p(R_AL_88NS * q_100keV / sv)
            regime = "OVERLAPPING" if duties[1] >= 0.20 else ("MARGINAL" if duties[1] >= 0.05 else "LOCALIZED Z2-SAT")
            print(
                f"        s={sv:5.1f} s^-1: lam*t_tail = {duties[0]:.4f} / {duties[1]:.4f} / {duties[2]:.4f} "
                f"(Phi1@88ns={phi_88:6.1f}) -> {regime}"
            )

    print("\n  [4-Observable Separation Table: x_MF vs <x> vs x_med vs x_PSD = dGamma_p^(1)/gamma_p^(1)]")
    scenarios = [
        ("Cosmic/gamma (100keV, 20mHz, s=0*)",     0.020, 1e5,     0.0),
        ("Cosmic/gamma (100keV, 20mHz, s=10Hz)",   0.020, 1e5,    10.0),
        ("Cosmic/gamma (100keV, 20mHz, s=33Hz)",   0.020, 1e5,    33.0),
        ("Cosmic/gamma (100keV, 20mHz, s=100Hz)",  0.020, 1e5,   100.0),
        ("Cosmic/gamma (100keV, 20mHz, s=1kHz)",   0.020, 1e5,    1e3),
        ("Cosmic/gamma (100keV, 20mHz, s=10kHz)",  0.020, 1e5,    1e4),
        ("Glue stress  (60eV, 11Hz, s=0)",        11.0,   60.0,    0.0),
        ("Glue stress  (60eV, 11Hz, s=1kHz)",     11.0,   60.0,   1e3),
        ("Bulk-Si shot (0.68meV, 5e6Hz, s=0)",     5e6,   0.68e-3, 0.0),
        ("Bulk-Si shot (0.68meV, 5e6Hz, s=1kHz)",  5e6,   0.68e-3, 1e3),
    ]
    for name, lam, E_eV, sv in scenarios:
        q = E_eV * q_per_eV
        g_tot = lam * q
        x_mf = mean_field_x(R_AL_20NS, sv, g_tot)
        x_mean, _ = exact_exp_moments_quad(R_AL_20NS, sv, 0.0, lam, q)
        kappa = lam / (R_AL_20NS * q)
        if sv == 0.0:
            x_med = lam / (R_AL_20NS * np.log(2.0)) if kappa < 0.05 else x_mean
            phi1 = (gp1 / R_AL_20NS) * np.log1p(R_AL_20NS * q / lam)
            phi0 = (gp0 / R_AL_20NS) * np.log1p(R_AL_20NS * q / lam)
            if kappa < 0.05:
                u_e = float(optimize.brentq(lambda u: 2.0 * np.sqrt(u) * special.k1(2.0 * np.sqrt(u)) - np.exp(-1.0), 0.1, 5.0))
                Gp1_psd = (gp1 * lam) / (R_AL_20NS * u_e)
                Gp0_psd = (gp0 * lam) / (R_AL_20NS * u_e)
            else:
                Gp1_psd = gp1 * x_mean
                Gp0_psd = gp0 * x_mean
        else:
            if lam < 0.5 * sv:
                x_med = q * np.exp(-sv * np.log(2.0) / lam) if (sv * np.log(2.0) / lam) < 500 else 0.0
            else:
                x_med = x_mean
            phi1 = (gp1 / R_AL_20NS) * np.log1p(R_AL_20NS * q / sv)
            phi0 = (gp0 / R_AL_20NS) * np.log1p(R_AL_20NS * q / sv)
            if lam < 0.1 * sv:
                Gp1_psd = 0.5 * lam * (-np.expm1(-2.0 * phi1))
                Gp0_psd = 0.5 * lam * (-np.expm1(-2.0 * phi0))
            else:
                Gp1_psd = gp1 * x_mean
                Gp0_psd = gp0 * x_mean
        x_psd = Gp1_psd / gp1
        ratio_10 = Gp1_psd / max(Gp0_psd, 1e-30)
        print(
            f"  {name:39s} | x_MF={x_mf:.2e} <x>={x_mean:.2e} med={x_med:.2e} "
            f"x_PSD={x_psd:.2e} | G1/G0={ratio_10:5.2f} (Phi1={phi1:.1e})"
        )
    print("  (*s=0 sparse row: 1/(rt) tail yields non-Lorentzian C_P(tau)=2*sqrt(u)K1(2*sqrt(u)); s >> lam*ln(2*gp/r) enforces Z2 saturation.)")
    u_e_val = float(optimize.brentq(lambda u: 2.0 * np.sqrt(u) * special.k1(2.0 * np.sqrt(u)) - np.exp(-1.0), 0.1, 5.0))
    ratio_ue = float(np.log(2.0) / u_e_val)
    gtail_5mHz = (gp1 * 5e-3) / (R_AL_20NS * u_e_val)
    gtail_20mHz = (gp1 * 20e-3) / (R_AL_20NS * u_e_val)
    lin_q2_d36_gp1 = gp1 * 4.11e-11
    print(f"  [s=0 non-Lorentzian tail] u_e={u_e_val:.4f}, ln(2)/u_e={ratio_ue:.4f} | "
          f"Gamma_p^tail(5mHz,r20)={gtail_5mHz:.2f} Hz, (20mHz,r20)={gtail_20mHz:.2f} Hz vs Lin Q2 Day-36 gp1*4.11e-11={lin_q2_d36_gp1:.2f} Hz")
    print("  SUITE 3 PASSED.\n")


# ==============================================================================
# SUITE 4: CALIBRATED RE-ANALYSIS OF VEPSALAINEN 2020, ANTHONY-PETERSEN 2024, CHANG 2025
# ==============================================================================
def run_suite_4():
    print("=" * 78)
    print("SUITE 4: CONSISTENT VEPSALAINEN AUDIT (POINT 2), s-RECONCILIATION & CHANG-LIN MAP (POINT 1)")
    print("=" * 78)

    # --- 4A. Vepsalainen et al. (Nature 2020): Consistent Parameter Sets & s-Constraint ---
    print("  [4A. Vepsalainen et al. (Nature 2020) — Consistent (r, s, fc, Pint/Pext, lam_ext) Audit]")
    w_Q1 = 2.0 * np.pi * 3.48e9
    gamma_1_Q1 = float(np.sqrt(2.0 * w_Q1 * DELTA_AL_STD / (np.pi**2 * HBAR_EVS)))
    a_V = 5.4e-3
    P_ext = 0.10
    G1_MF_ext = float(a_V * np.sqrt(w_Q1 * P_ext))
    x_MF_ext = G1_MF_ext / gamma_1_Q1
    V_Si = 5.0 * 2.5 * 0.38             # 4.75 mm^3
    lam_mu0 = 9.7e-3 * (0.5 * 0.25)     # 1.2125 mHz from NaI flux
    E_mu_mean = (0.042 * 1.13 * V_Si) / lam_mu0  # 185.9 keV
    lam_g0 = 3.80e-3                    # total 5.0125 mHz (P_gam_Si = 0.228 keV/s at <E_gam> = 60 keV)
    lam_ext0 = lam_mu0 + lam_g0
    assert abs(1e3 / G1_MF_ext - 3.96) < 0.05
    assert abs(E_mu_mean - 185.9) < 1.0
    print(f"    Q1 gamma_1={gamma_1_Q1:.4e} s^-1, Al-MF Gamma_1^ext={G1_MF_ext:.2f} s^-1 (T1={1e3/G1_MF_ext:.2f} ms), x_MF={x_MF_ext:.3e}")
    print(f"    NaI-calibrated muons: lam_mu={lam_mu0*1e3:.3f} mHz, <E_mu>={E_mu_mean:.1f} keV; default lam_ext={lam_ext0*1e3:.3f} mHz")
    print(f"    Measured Pb-shield shift (median): dG1 = 44.1 s^-1 (1/22.7 ms), 95% CI [13.2, 80.6] s^-1")

    def veps_consistent_eval(r_val, s_val=0.0, fc=1.0, P_int_ratio=0.0, lam_g=lam_g0,
                             dist="det2", cal_corr=False, n_jumps=120000, n_cycles=4000, seed=99,
                             compute_med450=True, compute_ext=True):
        """
        Evaluate BOTH the external-only revision factor (mean & median) AND the Pb-shield Dicke shift
        (exact stationary mean via event-driven PDMP + 450-s half-cycle median) for
        ONE consistent parameter set (r_val, s_val, fc, P_int_ratio, lam_g, dist).
        """
        xmf = x_MF_ext * fc
        x_cal = 4.2e-6  # peak 64Cu calibration density (Gamma_1 ~ 1/5.7 us - 1/35 us)
        corr = (1.0 + s_val / (r_val * x_cal)) if cal_corr else 1.0
        g_ext = r_val * xmf * xmf * corr
        q_g = (0.60 * g_ext) / lam_g
        q_m = (0.40 * g_ext) / lam_mu0
        g_st = P_int_ratio * g_ext

        # 1. High-precision stationary means via exact_pdmp_mc (block SE < 0.2 s^-1)
        def mk_species(lg, lm):
            if dist == "det2":
                return [(lg, lambda rng, n, q=q_g: np.full(n, q)),
                        (lm, lambda rng, n, q=q_m: np.full(n, q))]
            return [(lg, lambda rng, n, q=q_g: rng.exponential(q, n)),
                    (lm, lambda rng, n, q=q_m: rng.exponential(q, n))]

        if compute_ext:
            x_ext_mean, se_ext, _, x_ext_med = exact_pdmp_mc(
                r_val, s_val, 0.0, mk_species(lam_g, lam_mu0), n_jumps=n_jumps, n_burn=8000, seed=seed
            )
        else:
            x_ext_mean, se_ext, x_ext_med = np.nan, np.nan, np.nan
        xd_mean, se_d, _, _ = exact_pdmp_mc(
            r_val, s_val, g_st, mk_species(lam_g * (1.0 - 0.038), lam_mu0),
            n_jumps=n_jumps, n_burn=8000, seed=seed + 1
        )
        xu_mean, se_u, _, _ = exact_pdmp_mc(
            r_val, s_val, g_st, mk_species(lam_g * (1.0 - 0.781), lam_mu0 * (1.0 - 0.02)),
            n_jumps=n_jumps, n_burn=8000, seed=seed + 2
        )
        mean_dG = gamma_1_Q1 * (xd_mean - xu_mean)
        se_dG = gamma_1_Q1 * float(np.hypot(se_d, se_u))

        # 2. Exact 450-s half-cycle Dicke A/B median (optional for fast grid scans)
        med_dG, se_med = np.nan, np.nan
        if compute_med450:
            rng = np.random.default_rng(seed + 10)
            T_half = 450.0
            ge = np.sqrt(s_val * s_val + 4.0 * r_val * g_st)
            x0 = (ge - s_val) / (2.0 * r_val)

            def run_dicke_arm(lg, lm):
                lt = lg + lm
                pg = lg / lt
                T_tot = (n_cycles + 20) * T_half
                nb = rng.poisson(lt * T_tot)
                tb = np.sort(rng.uniform(0.0, T_tot, size=nb))
                is_g = rng.random(nb) < pg
                qb = (np.where(is_g, q_g, q_m) if dist == "det2"
                      else np.where(is_g, rng.exponential(q_g, size=nb), rng.exponential(q_m, size=nb)))
                x = x0 + q_g
                tc = 0.0
                bi = 0
                means = np.empty(n_cycles)
                for c in range(n_cycles + 20):
                    tn = (c + 1) * T_half
                    ix = 0.0
                    while bi < nb and tb[bi] < tn:
                        dt = float(tb[bi] - tc)
                        if ge > 0.0:
                            y = x - x0
                            arg = ge * dt
                            ef = np.exp(-arg) if arg < 700.0 else 0.0
                            ome = -np.expm1(-arg) if arg < 700.0 else 1.0
                            ix += x0 * dt + np.log1p((r_val * y / ge) * ome) / r_val
                            x = x0 + y * ge * ef / (ge + r_val * y * ome)
                        else:
                            ix += np.log1p(r_val * x * dt) / r_val
                            x = x / (1.0 + r_val * x * dt)
                        x += float(qb[bi])
                        tc = float(tb[bi])
                        bi += 1
                    dt = tn - tc
                    if dt > 0.0:
                        if ge > 0.0:
                            y = x - x0
                            arg = ge * dt
                            ef = np.exp(-arg) if arg < 700.0 else 0.0
                            ome = -np.expm1(-arg) if arg < 700.0 else 1.0
                            ix += x0 * dt + np.log1p((r_val * y / ge) * ome) / r_val
                            x = x0 + y * ge * ef / (ge + r_val * y * ome)
                        else:
                            ix += np.log1p(r_val * x * dt) / r_val
                            x = x / (1.0 + r_val * x * dt)
                    tc = tn
                    if c >= 20:
                        means[c - 20] = ix / T_half
                return means

            xd_c = run_dicke_arm(lam_g * (1.0 - 0.038), lam_mu0)
            xu_c = run_dicke_arm(lam_g * (1.0 - 0.781), lam_mu0 * (1.0 - 0.02))
            dG_c = gamma_1_Q1 * (xd_c - xu_c)
            med_dG = float(np.median(dG_c))
            n_bmed = 10
            blk_meds = [float(np.median(b)) for b in np.array_split(dG_c, n_bmed)]
            se_med = float(np.std(blk_meds, ddof=1) / np.sqrt(n_bmed))

        # Single-species exponential Theorem 1C benchmark at same (r_val, fc, lam_tot) when s=0
        lam_tot = lam_g + lam_mu0
        kappa = (lam_tot / (r_val * xmf)) ** 2
        S_exp1 = float(special.k0e(2.0 * np.sqrt(kappa)) / special.k1e(2.0 * np.sqrt(kappa)))
        med_rev_self = float(xmf / x_ext_med) if x_ext_med > 1e-30 else np.inf
        med_rev_Al = float(x_MF_ext / x_ext_med) if x_ext_med > 1e-30 else np.inf
        return {
            "x_ext": x_ext_mean, "x_med": x_ext_med,
            "T1_ms": 1e3 / (gamma_1_Q1 * x_ext_mean),
            "rev_self": xmf / x_ext_mean,
            "rev_Al": x_MF_ext / x_ext_mean,
            "med_rev_self": med_rev_self,
            "med_rev_Al": med_rev_Al,
            "rev_exp1": 1.0 / S_exp1,
            "mean_dG": mean_dG, "se_dG": se_dG, "med_dG": med_dG, "se_med": se_med,
        }

    def dG_coupling_ub(r_ns, s_val, fc=1.0, lam_ext_mHz=5.0125, P_int_ratio=0.0,
                       dist="det2", cal_corr=False, P_ext_scale=1.0):
        """
        Rigorous pathwise-coupling + Theorem 1B upper bound on <delta Gamma_1> for s > 0:
          <dG1> <= (gamma_1 / r) * [d_eta_g * lam_g * E[ln(1 + r*q_g/gamma_eff)]
                                    + eta_mu_u * lam_mu * E[ln(1 + r*q_m/gamma_eff)]].
        Maximized over all distributions rho(q) by deterministic jumps ('det2') via Jensen's
        inequality and over all P_int >= 0 by P_int = 0 (since gamma_eff >= s).
        """
        r_val = 1.0 / (r_ns * 1e-9)
        lam_g = lam_ext_mHz * 1e-3 - lam_mu0
        xmf = x_MF_ext * fc * np.sqrt(P_ext_scale)
        corr = (1.0 + s_val / (r_val * 4.2e-6)) if cal_corr else 1.0
        g_ext = r_val * xmf * xmf * corr
        q_g = (0.60 * g_ext) / lam_g
        q_m = (0.40 * g_ext) / lam_mu0
        g_st = P_int_ratio * g_ext
        ge = np.sqrt(s_val * s_val + 4.0 * r_val * g_st)
        if ge <= 0.0:
            return np.inf
        fg = E_ln_det(q_g)(ge / r_val) if dist == "det2" else E_ln_exp(q_g)(ge / r_val)
        fm = E_ln_det(q_m)(ge / r_val) if dist == "det2" else E_ln_exp(q_m)(ge / r_val)
        return float((gamma_1_Q1 / r_val) * ((0.781 - 0.038) * lam_g * fg + 0.02 * lam_mu0 * fm))

    def smax_coupling(r_ns, fc=1.0, lam_ext_mHz=5.0125, P_int_ratio=0.0,
                      dist="det2", cal_corr=False, target=13.2, P_ext_scale=1.0):
        f = lambda sv: dG_coupling_ub(r_ns, sv, fc, lam_ext_mHz, P_int_ratio, dist, cal_corr, P_ext_scale) - target
        if f(1e-6) <= 0.0:
            return 0.0
        return float(optimize.brentq(f, 1e-6, 1e4, xtol=1e-9, rtol=1e-9))

    print("\n    --- Consistent Parameter-Set Benchmark Table (s=0, lam_ext=5.01 mHz) ---")
    consistent_sets = [
        ("r=(20ns)^-1  fc=1.0 Pint=0.00 det2", R_AL_20NS,  0.0, 1.0, 0.00, "det2", False),
        ("r=(20ns)^-1  fc=1.0 Pint=0.00 exp2", R_AL_20NS,  0.0, 1.0, 0.00, "exp2", False),
        ("r=(20ns)^-1  fc=1.0 Pint=0.81 det2", R_AL_20NS,  0.0, 1.0, 0.81, "det2", False),
        ("r=(20ns)^-1  fc=1.6 Pint=0.00 det2", R_AL_20NS,  0.0, 1.6, 0.00, "det2", False),
        ("r=(40ns)^-1  fc=1.0 Pint=0.00 det2", 1.0/40e-9,  0.0, 1.0, 0.00, "det2", False),
        ("r=(88ns)^-1  fc=1.0 Pint=0.00 det2", R_AL_88NS,  0.0, 1.0, 0.00, "det2", False),
        ("r=(88ns)^-1  fc=1.0 Pint=0.00 exp2", R_AL_88NS,  0.0, 1.0, 0.00, "exp2", False),
        ("r=(88ns)^-1  fc=1.0 Pint=0.81 det2", R_AL_88NS,  0.0, 1.0, 0.81, "det2", False),
        ("r=(88ns)^-1  fc=1.6 Pint=0.00 det2", R_AL_88NS,  0.0, 1.6, 0.00, "det2", False),
        ("r=(88ns)^-1  fc=1.6 Pint=0.00 exp2", R_AL_88NS,  0.0, 1.6, 0.00, "exp2", False),
        ("r=(88ns)^-1  fc=1.6 Pint=0.81 det2", R_AL_88NS,  0.0, 1.6, 0.81, "det2", False),
        ("r=(170ns)^-1 fc=1.0 Pint=0.00 det2", R_AL_170NS, 0.0, 1.0, 0.00, "det2", False),
        ("r=(170ns)^-1 fc=1.0 Pint=0.00 exp2", R_AL_170NS, 0.0, 1.0, 0.00, "exp2", False),
        ("r=(170ns)^-1 fc=1.0 Pint=0.81 det2", R_AL_170NS, 0.0, 1.0, 0.81, "det2", False),
        ("r=(170ns)^-1 fc=1.6 Pint=0.00 det2", R_AL_170NS, 0.0, 1.6, 0.00, "det2", False),
    ]
    res_map = {}
    for lbl, rv, sv, fc, pint, dist, cc in consistent_sets:
        res = veps_consistent_eval(rv, s_val=sv, fc=fc, P_int_ratio=pint, dist=dist, cal_corr=cc,
                                   n_jumps=120000, n_cycles=4000, seed=99)
        res_map[lbl] = res
        ci_m = "IN_CI" if 13.2 <= res["mean_dG"] <= 80.6 else "OUT_CI"
        ci_d = "IN_CI" if 13.2 <= res["med_dG"] <= 80.6 else "OUT_CI"
        print(
            f"    {lbl} | <x>={res['x_ext']:.2e} (T1={res['T1_ms']:4.1f}ms) "
            f"rev={res['rev_self']:4.2f}x (Al:{res['rev_Al']:4.2f}x, med:{res['med_rev_self']:4.1f}x) | "
            f"mean_dG={res['mean_dG']:5.1f}+/-{res['se_dG']:.1f}({ci_m}) med450={res['med_dG']:5.1f}+/-{res['se_med']:.1f}({ci_d})"
        )

    # Assert key consistency benchmarks cited in SOLUTION.md and CHANGES.md
    xmed_r20 = res_map["r=(20ns)^-1  fc=1.0 Pint=0.00 det2"]["x_med"]
    xmed_r88 = res_map["r=(88ns)^-1  fc=1.0 Pint=0.00 det2"]["x_med"]
    print(f"    Single-shot medians (s=0, fc=1.0, det2): x_med(r20)={xmed_r20:.2e}, x_med(r88)={xmed_r88:.2e} (sparse an: {lam_ext0/(R_AL_88NS*np.log(2.0)):.2e})")
    assert res_map["r=(20ns)^-1  fc=1.0 Pint=0.81 det2"]["med_dG"] < 7.0
    assert 12.0 < res_map["r=(20ns)^-1  fc=1.0 Pint=0.00 det2"]["med_dG"] < 15.0
    assert 34.0 < res_map["r=(88ns)^-1  fc=1.0 Pint=0.00 det2"]["mean_dG"] < 40.0
    assert 42.0 < res_map["r=(88ns)^-1  fc=1.6 Pint=0.00 det2"]["mean_dG"] < 48.0
    assert 3.1 < res_map["r=(88ns)^-1  fc=1.0 Pint=0.00 det2"]["rev_self"] < 3.5
    assert 3.5 < res_map["r=(88ns)^-1  fc=1.0 Pint=0.00 exp2"]["rev_self"] < 3.8

    # Scan across lam_ext in [2.5, 5.01, 10.0] mHz and 1/r in [20, 88, 170] ns for BOTH det2 & exp2 (mean & median!)
    print("\n    --- Conditional Mean & Median Revision Ranges Over CI-Consistent Domain (s=0, Pint=0) ---")
    for dist_g in ["det2", "exp2"]:
        ci_m_s, ci_m_a, ci_med_s, ci_med_a = [], [], [], []
        ct_m_s, ct_m_a, ct_med_s, ct_med_a = [], [], [], []
        for r_ns in [20, 88, 170]:
            rv = 1.0 / (r_ns * 1e-9)
            for lam_mHz in [2.5, 5.0125, 10.0]:
                lg = lam_mHz * 1e-3 - lam_mu0
                for fc in [1.0, 1.6]:
                    key_match = f"r=({r_ns}ns)^-1"
                    matches = [k for k in res_map if key_match in k and f"fc={fc:.1f}" in k and f"Pint=0.00 {dist_g}" in k]
                    if abs(lam_mHz - 5.0125) < 1e-3 and matches:
                        res = res_map[matches[0]]
                    else:
                        res = veps_consistent_eval(rv, s_val=0.0, fc=fc, P_int_ratio=0.0, lam_g=lg,
                                                   dist=dist_g, n_jumps=120000, seed=99, compute_med450=False)
                    in_ci = (13.2 <= res["mean_dG"] <= 80.6)
                    in_cent = (30.0 <= res["mean_dG"] <= 60.0)
                    if in_ci:
                        ci_m_s.append(res["rev_self"]); ci_m_a.append(res["rev_Al"])
                        ci_med_s.append(res["med_rev_self"]); ci_med_a.append(res["med_rev_Al"])
                    if in_cent:
                        ct_m_s.append(res["rev_self"]); ct_m_a.append(res["rev_Al"])
                        ct_med_s.append(res["med_rev_self"]); ct_med_a.append(res["med_rev_Al"])
                    if dist_g == "det2":
                        tag = "CENTRAL" if in_cent else ("IN_CI  " if in_ci else "OUT_CI ")
                        print(
                            f"      [det2] 1/r={r_ns:3d}ns lam={lam_mHz:5.2f}mHz fc={fc:.1f} | "
                            f"mean_rev={res['rev_self']:5.2f}x (Al:{res['rev_Al']:4.2f}x) med_rev={res['med_rev_self']:5.1f}x | "
                            f"mean_dG={res['mean_dG']:5.1f} [{tag}]"
                        )
        print(
            f"    [{dist_g}] CI [13.2,80.6]s^-1: mean self=[{min(ci_m_s):.2f},{max(ci_m_s):.2f}]x Al=[{min(ci_m_a):.2f},{max(ci_m_a):.2f}]x | "
            f"med self=[{min(ci_med_s):.1f},{max(ci_med_s):.1f}]x Al=[{min(ci_med_a):.1f},{max(ci_med_a):.1f}]x"
        )
        print(
            f"    [{dist_g}] Central [30,60]s^-1: mean self=[{min(ct_m_s):.2f},{max(ct_m_s):.2f}]x Al=[{min(ct_m_a):.2f},{max(ct_m_a):.2f}]x | "
            f"med self=[{min(ct_med_s):.1f},{max(ct_med_s):.1f}]x Al=[{min(ct_med_a):.1f},{max(ct_med_a):.1f}]x"
        )

    # FULL PARAMETER-BOX TRAPPING-RATE s BOUND (Round-2 Reviewer Request 1!)
    print("\n    --- Full Parameter-Box Vepsalainen Trapping Bound on s (Exact Coupling Theorem + PDMP MC) ---")
    u_star = float(optimize.brentq(lambda u: 2.0 * u / (1.0 + u) - np.log1p(u), 1.0, 10.0))
    h_star = float(np.log1p(u_star) / np.sqrt(u_star))
    lam_g10 = 10.0e-3 - lam_mu0
    s_g10 = float(0.60 * lam_g10 * (gamma_1_Q1 * (0.781 - 0.038) * 1.6 * x_MF_ext * h_star / 13.2) ** 2)
    r_ns_g10 = float(1e9 / np.sqrt(u_star * lam_g10 * s_g10 / (0.60 * (1.6 * x_MF_ext) ** 2)))
    print(f"    Universal interior-r optimum: u*={u_star:.6f}, h(u*)=ln(1+u*)/sqrt(u*)={h_star:.6f}, ln(1+u*)={np.log1p(u_star):.6f}")
    print(f"    Pure-gamma vs gamma+mu peak (fc=1.6, 10 mHz): pure-gamma 1/r*={r_ns_g10:.2f} ns, s_max={s_g10:.4f} s^-1")

    # Global max over all 1/r in [20, 170] ns (and verify interior optimum equals global max over all r > 0)
    opt_specs = [
        ("Baseline (fc=1.0, lam=5.01mHz, det2, no-cal, dG>=13.2)",      1.0, 5.0125, "det2", False, 13.2, 1.0),
        ("Baseline (fc=1.0, lam=5.01mHz, exp2, no-cal, dG>=13.2)",      1.0, 5.0125, "exp2", False, 13.2, 1.0),
        ("Full box (fc=1.6, lam=10.0mHz, det2, no-cal, dG>=13.2)",      1.6, 10.0,   "det2", False, 13.2, 1.0),
        ("Full box (fc=1.6, lam=10.0mHz, det2, +cal,   dG>=13.2)",      1.6, 10.0,   "det2", True,  13.2, 1.0),
        ("Full box (fc=1.6, lam=10.0mHz, exp2, no-cal, dG>=13.2)",      1.6, 10.0,   "exp2", False, 13.2, 1.0),
        ("Full box (fc=1.6, lam=10.0mHz, exp2, +cal,   dG>=13.2)",      1.6, 10.0,   "exp2", True,  13.2, 1.0),
        ("Full box +20% P_ext=0.12 (fc=1.6, lam=10mHz, det2, no-cal)",  1.6, 10.0,   "det2", False, 13.2, 1.2),
        ("Full box +20% P_ext=0.12 (fc=1.6, lam=10mHz, det2, +cal)",    1.6, 10.0,   "det2", True,  13.2, 1.2),
        ("Central band dG>=30 (fc=1.0, lam=5.01mHz, det2, no-cal)",     1.0, 5.0125, "det2", False, 30.0, 1.0),
        ("Central band dG>=30 (fc=1.6, lam=10.0mHz, det2, no-cal)",     1.6, 10.0,   "det2", False, 30.0, 1.0),
        ("Central band dG>=30 (fc=1.6, lam=10.0mHz, exp2, no-cal)",     1.6, 10.0,   "exp2", False, 30.0, 1.0),
    ]
    global_opt = {}
    for lbl, fc, lam, dist, cc, targ, psc in opt_specs:
        opt_r = optimize.minimize_scalar(
            lambda rns: -smax_coupling(rns, fc, lam, 0.0, dist, cc, targ, psc),
            bounds=(20.0, 170.0), method="bounded"
        )
        r_opt, s_opt = float(opt_r.x), float(-opt_r.fun)
        global_opt[lbl] = (r_opt, s_opt)
        print(f"      {lbl:60s} -> 1/r*={r_opt:5.1f} ns, s_max={s_opt:.4f} s^-1")
    # Verify global box peak matches unconstrained r in [1, 1000] ns
    opt_uncon = optimize.minimize_scalar(
        lambda rns: -smax_coupling(rns, 1.6, 10.0, 0.0, "det2", False, 13.2, 1.0),
        bounds=(1.0, 1000.0), method="bounded"
    )
    assert abs(-opt_uncon.fun - global_opt["Full box (fc=1.6, lam=10.0mHz, det2, no-cal, dG>=13.2)"][1]) < 1e-6
    assert 1.78 < global_opt["Full box (fc=1.6, lam=10.0mHz, det2, no-cal, dG>=13.2)"][1] < 1.80

    # 2D/3D table of s_max(1/r, fc, lam_ext) across box
    print("\n    --- Coupling-Theorem s_max(1/r, fc, lam_ext) [s^-1] at Pint=0, det2 / exp2 ---")
    for r_ns in [20.0, 36.3, 88.0, 170.0]:
        parts = []
        for fc in [1.0, 1.6]:
            for lam in [2.5, 5.0125, 10.0]:
                sd = smax_coupling(r_ns, fc, lam, 0.0, "det2", False, 13.2)
                se = smax_coupling(r_ns, fc, lam, 0.0, "exp2", False, 13.2)
                parts.append(f"fc={fc}/l={lam:4.1f}:{sd:4.2f}/{se:4.2f}")
        print(f"      1/r={r_ns:5.1f}ns | " + " | ".join(parts))

    # High-precision exact_pdmp_mc + 450-s median verification of reviewer diagnostic & global boundary!
    print("\n    --- High-Precision PDMP MC & 450-s Median Check of Reviewer Diagnostic & Global s-Bound ---")
    s_check_rows = [
        ("Reviewer diag: 88ns fc=1.6 l=10 s=1.00 Pint=0    det2",   88.0, 1.00,  1.6, 10.0,   0.00, "det2", False),
        ("Reviewer diag: 88ns fc=1.6 l=10 s=1.00 Pint=0.81 det2",   88.0, 1.00,  1.6, 10.0,   0.81, "det2", False),
        ("Reviewer diag: 88ns fc=1.6 l=10 s=1.00 Pint=0    exp2",   88.0, 1.00,  1.6, 10.0,   0.00, "exp2", False),
        ("Nominal edge:  88ns fc=1.0 l=5.01 s=0.20 Pint=0  det2",   88.0, 0.20,  1.0, 5.0125, 0.00, "det2", False),
        ("Nominal edge:  88ns fc=1.0 l=5.01 s=0.305 Pint=0 det2",   88.0, 0.305, 1.0, 5.0125, 0.00, "det2", False),
        ("Nominal edge:  88ns fc=1.0 l=5.01 s=0.21 Pint=0  exp2",   88.0, 0.21,  1.0, 5.0125, 0.00, "exp2", False),
        ("Nominal s=1:   88ns fc=1.0 l=5.01 s=1.00 Pint=0  det2",   88.0, 1.00,  1.0, 5.0125, 0.00, "det2", False),
        ("Nominal s=100: 88ns fc=1.0 l=5.01 s=100  Pint=0  det2",   88.0, 100.0, 1.0, 5.0125, 0.00, "det2", False),
        ("Nominal s=100c:88ns fc=1.0 l=5.01 s=100  Pint=0  det2+c", 88.0, 100.0, 1.0, 5.0125, 0.00, "det2", True),
        ("Nominal s=100: 20ns fc=1.0 l=5.01 s=100  Pint=0  det2",   20.0, 100.0, 1.0, 5.0125, 0.00, "det2", False),
        ("Nominal s=100c:20ns fc=1.0 l=5.01 s=100  Pint=0  det2+c", 20.0, 100.0, 1.0, 5.0125, 0.00, "det2", True),
        ("Global peak:   36.3ns fc=1.6 l=10 s=1.79 Pint=0  det2",   36.3, 1.79,  1.6, 10.0,   0.00, "det2", False),
        ("Global peak m: 36.3ns fc=1.6 l=10 s=1.85 Pint=0  det2",   36.3, 1.85,  1.6, 10.0,   0.00, "det2", False),
        ("Global peak+c: 36.8ns fc=1.6 l=10 s=1.82 Pint=0  det2+c", 36.8, 1.82,  1.6, 10.0,   0.00, "det2", True),
        ("Global exp2:   44.0ns fc=1.6 l=10 s=1.24 Pint=0  exp2",   44.0, 1.24,  1.6, 10.0,   0.00, "exp2", False),
        ("Global s=2:    36.3ns fc=1.6 l=10 s=2.00 Pint=0  det2",   36.3, 2.00,  1.6, 10.0,   0.00, "det2", False),
        ("Global s=5:    36.3ns fc=1.6 l=10 s=5.00 Pint=0  det2",   36.3, 5.00,  1.6, 10.0,   0.00, "det2", False),
        ("Global s=33:   36.3ns fc=1.6 l=10 s=33.0 Pint=0  det2",   36.3, 33.0,  1.6, 10.0,   0.00, "det2", False),
        ("Global s=100c: 36.8ns fc=1.6 l=10 s=100  Pint=0  det2+c", 36.8, 100.0, 1.6, 10.0,   0.00, "det2", True),
        ("Corner 20ns:   20.0ns fc=1.6 l=10 s=1.36 Pint=0  det2",   20.0, 1.36,  1.6, 10.0,   0.00, "det2", False),
        ("Corner 170ns: 170.0ns fc=1.6 l=10 s=0.79 Pint=0  det2",  170.0, 0.79,  1.6, 10.0,   0.00, "det2", False),
    ]
    s_diag_res = {}
    for lbl, rns, sv, fc, lam, pint, dist, cc in s_check_rows:
        rv = 1.0 / (rns * 1e-9)
        lg = lam * 1e-3 - lam_mu0
        ub = dG_coupling_ub(rns, sv, fc, lam, pint, dist, cc)
        res = veps_consistent_eval(rv, s_val=sv, fc=fc, P_int_ratio=pint, lam_g=lg,
                                   dist=dist, cal_corr=cc, n_jumps=160000, n_cycles=5000, seed=99,
                                   compute_ext=False)
        s_diag_res[lbl] = (ub, res)
        # Verify rigorous coupling theorem: exact PDMP mean <= coupling UB (within 3 MC SE)
        assert res["mean_dG"] <= ub + 3.0 * res["se_dG"], f"Coupling UB violated: {res['mean_dG']} > {ub}"
        st = "IN_CI" if res["mean_dG"] >= 13.2 else "BELOW_CI"
        print(
            f"      {lbl:55s} | UB={ub:5.2f} | MC={res['mean_dG']:5.2f}+/-{res['se_dG']:.2f} "
            f"| med450={res['med_dG']:5.2f}+/-{res['se_med']:.2f} [{st}]"
        )
    # Key assertions verifying Reviewer Request 1 & global exclusions:
    rev_d = s_diag_res["Reviewer diag: 88ns fc=1.6 l=10 s=1.00 Pint=0    det2"][1]["mean_dG"]
    rev_p = s_diag_res["Reviewer diag: 88ns fc=1.6 l=10 s=1.00 Pint=0.81 det2"][1]["mean_dG"]
    assert 15.4 < rev_d < 16.0, f"Reviewer diagnostic mismatch: {rev_d}"
    assert rev_p < rev_d and rev_p >= 13.2, "Pint>0 must tighten shift yet stay inside CI at diagnostic point"
    assert s_diag_res["Global s=2:    36.3ns fc=1.6 l=10 s=2.00 Pint=0  det2"][1]["mean_dG"] < 13.2
    assert s_diag_res["Global s=33:   36.3ns fc=1.6 l=10 s=33.0 Pint=0  det2"][1]["mean_dG"] < 2.0
    assert s_diag_res["Global s=100c: 36.8ns fc=1.6 l=10 s=100  Pint=0  det2+c"][1]["mean_dG"] < 1.2

    # Direct MC check of pathwise difference bound W(t) = X_d - X_u <= Z(t) under BURSTY internal radiation g_int(t) >= 0:
    print("    --- Bursty Internal-Radiation Pathwise-Coupling Check (P_int/P_ext=0.81 as Poisson bursts) ---")
    for blbl, rns, sv, fc, lam, lam_int_mHz in [
        ("Bursty P_int (10mHz):  88ns fc=1.6 l=10 s=1.00 det2", 88.0, 1.00, 1.6, 10.0, 10.0),
        ("Bursty P_int (100mHz): 36.3ns fc=1.6 l=10 s=1.79 det2", 36.3, 1.79, 1.6, 10.0, 100.0),
    ]:
        rv = 1.0 / (rns * 1e-9)
        lg = lam * 1e-3 - lam_mu0
        xmf = x_MF_ext * fc
        g_ext = rv * xmf * xmf
        qg = 0.60 * g_ext / lg
        qm = 0.40 * g_ext / lam_mu0
        li = lam_int_mHz * 1e-3
        qi = (0.81 * g_ext) / li
        sp_d = [(lg * (1.0 - 0.038), lambda rng, n, q=qg: np.full(n, q)),
                (lam_mu0,            lambda rng, n, q=qm: np.full(n, q)),
                (li,                 lambda rng, n, q=qi: np.full(n, q))]
        sp_u = [(lg * (1.0 - 0.781), lambda rng, n, q=qg: np.full(n, q)),
                (lam_mu0 * (1.0 - 0.02), lambda rng, n, q=qm: np.full(n, q)),
                (li,                 lambda rng, n, q=qi: np.full(n, q))]
        xd_b, sed_b, _, _ = exact_pdmp_mc(rv, sv, 0.0, sp_d, n_jumps=160000, n_burn=8000, seed=199)
        xu_b, seu_b, _, _ = exact_pdmp_mc(rv, sv, 0.0, sp_u, n_jumps=160000, n_burn=8000, seed=200)
        dG_b = gamma_1_Q1 * (xd_b - xu_b)
        se_b = gamma_1_Q1 * float(np.hypot(sed_b, seu_b))
        ub0 = dG_coupling_ub(rns, sv, fc, lam, 0.0, "det2", False)
        assert dG_b <= ub0 + 3.0 * se_b, f"Bursty P_int violated coupling UB: {dG_b} > {ub0}"
        print(f"      {blbl:55s} | UB(Pint=0)={ub0:5.2f} | MC_bursty={dG_b:5.2f}+/-{se_b:.2f}")

    # --- 4B. Anthony-Petersen et al. (Nature Comm 2024) ---
    print("\n  [4B. Anthony-Petersen et al. (Nature Comm 2024) — Mutual screening & factor-of-2 audit]")
    denom_rec = 2.0 * DELTA_AL_STD * 1e8 * 0.20 * NCP_AL  # 2.88e10 eV (AP Eq. 3, A=1 cm^2)
    q_HE_r = 1e5 * 0.5 / denom_rec
    lam_HE = 5800.0 / 1e5  # 0.058 Hz
    q_st_r = 60.0 * 0.5 / denom_rec
    lam_st = 672.0 / 60.0  # 11.2 Hz
    x_he_mc, _, _, _ = exact_pdmp_mc(R_AL_20NS, 0.0, 0.0, [(lam_HE, lambda rng, n: np.full(n, q_HE_r))], n_jumps=150000, seed=505)
    x_st_mc, _, _, _ = exact_pdmp_mc(R_AL_20NS, 0.0, 0.0, [(lam_st, lambda rng, n: rng.exponential(q_st_r, n))], n_jumps=150000, seed=506)
    x_bo_mc, _, _, _ = exact_pdmp_mc(
        R_AL_20NS, 0.0, 0.0,
        [(lam_HE, lambda rng, n: np.full(n, q_HE_r)), (lam_st, lambda rng, n: rng.exponential(q_st_r, n))],
        n_jumps=200000, seed=507
    )
    scr_mc = (x_bo_mc - x_st_mc) / x_he_mc
    scr_an = np.log1p(q_HE_r / (2.0 * x_st_mc)) / (np.log(R_AL_20NS * q_HE_r / lam_HE) - np.euler_gamma)
    assert abs(scr_mc - 0.60) < 0.03
    print(f"    AP Eq.(3) recomb (A=1.0 cm^2):   x_HE={x_he_mc:.3e}, x_st={x_st_mc:.3e}, x_both={x_bo_mc:.3e}, scr={scr_mc:.3f}")
    q_HE_v, q_st_v = 8.0 * q_HE_r, 8.0 * q_st_r
    x_he_v, _, _, _ = exact_pdmp_mc(R_AL_20NS, 0.0, 0.0, [(lam_HE, lambda rng, n: np.full(n, q_HE_v))], n_jumps=150000, seed=508)
    x_st_v, _, _, _ = exact_pdmp_mc(R_AL_20NS, 0.0, 0.0, [(lam_st, lambda rng, n: rng.exponential(q_st_v, n))], n_jumps=150000, seed=509)
    x_bo_v, _, _, _ = exact_pdmp_mc(
        R_AL_20NS, 0.0, 0.0,
        [(lam_HE, lambda rng, n: np.full(n, q_HE_v)), (lam_st, lambda rng, n: rng.exponential(q_st_v, n))],
        n_jumps=200000, seed=510
    )
    scr_v = (x_bo_v - x_st_v) / x_he_v
    assert abs(x_st_v - 4.1e-8) / 4.1e-8 < 0.05
    print(f"    AP Eq.(3) recomb (A=0.125 cm^2): x_HE={x_he_v:.3e}, x_st={x_st_v:.3e}, x_both={x_bo_v:.3e}, scr={scr_v:.3f} [Table S2: 1.5e-8, 4.1e-8, 5.0e-8]")
    print(f"    Sub-additive screening ratio (x_both-x_st)/x_HE: MC={scr_mc:.3f} (1cm^2) / {scr_v:.3f} (0.125cm^2), Analyt={scr_an:.3f} [AP observed: 0.600]")
    q_HE_2x = q_HE_r * 2.0
    q_HE_228 = q_HE_r * (0.57 / 0.25)
    x_he_1x_an = (lam_HE / R_AL_20NS) * (np.log(R_AL_20NS * q_HE_r / lam_HE) - np.euler_gamma)
    x_he_2x_an = (lam_HE / R_AL_20NS) * (np.log(R_AL_20NS * q_HE_2x / lam_HE) - np.euler_gamma)
    x_he_228_an = (lam_HE / R_AL_20NS) * (np.log(R_AL_20NS * q_HE_228 / lam_HE) - np.euler_gamma)
    print(
        f"    Factor-of-2 QP-vs-pair audit: +100% (2x) shifts sparse recomb <x_HE> by +{(x_he_2x_an/x_he_1x_an - 1)*100:.1f}%; "
        f"+128% (0.57/Delta, f_sc=1) by +{(x_he_228_an/x_he_1x_an - 1)*100:.1f}% (vs +100%/+128% in trapping)"
    )
    for cov in [0.20, 0.40]:
        den_t = 2.0 * DELTA_AL_STD * (cov * 1e8) * 0.035 * NCP_AL
        q_ht = 1e5 * 0.5 / den_t
        x_ht_lin = lam_HE * q_ht / 8e3
        x_ht_nl = (lam_HE / R_AL_20NS) * np.log1p(R_AL_20NS * q_ht / 8e3)
        x_st_t = (672.0 * 0.5 / den_t) / 8e3
        print(f"    AP trapping (s=8kHz, cov={int(cov*100)}%): x_HE_lin={x_ht_lin:.2e}, x_HE_NL={x_ht_nl:.2e}, x_st={x_st_t:.2e} [Table S2: 3.3e-10, 2.7e-11]")

    # --- 4C. Chang et al. (May 2025) vs Lin et al. (June 2026) Conditional Scenario Map (Point 1A) ---
    print("\n  [4C. Chang et al. (2025) vs Lin et al. (2026) — Untrapped Baseline & Conditional (s, f_sc) Feasibility]")
    rho_W_cm3 = 1e-14  # 1 fW / (1 cm^2 x 1 mm) = 10 fW/cm^3 on Day 12
    rho_eV_um3_s = (rho_W_cm3 / E_CHARGE) * 1e-12
    ratio_V = 500.0 / 0.1  # 0.5 mm Si / 100 nm Al (assumed Si substrate!)
    g_chang_d12 = (rho_eV_um3_s / (2.0 * DELTA_AL_LIN * NCP_AL)) * ratio_V
    decay_36 = (36.0 / 12.0) ** (-0.635)
    g_d36_eta = g_chang_d12 * (2.0 * 0.57) * decay_36
    g_d36_2D = g_chang_d12 * decay_36
    x_lin_bound = 4.11e-11

    x_mf_d12_20 = float(np.sqrt(g_chang_d12 / R_AL_20NS))
    x_mf_d36_20_eta = float(np.sqrt(g_d36_eta / R_AL_20NS))
    x_mf_d36_20_2D = float(np.sqrt(g_d36_2D / R_AL_20NS))
    x_mf_d36_88_eta = float(np.sqrt(g_d36_eta / R_AL_88NS))
    assert abs(x_mf_d36_20_eta - 4.87e-8) / 4.87e-8 < 0.01
    print(f"    Day 12 baseline (s=0, f_sc=1, 2*Delta): <g>={g_chang_d12:.3e} s^-1, x_MF={x_mf_d12_20:.2e} (r=(20ns)^-1)")
    print(
        f"    Day 36 untrapped baseline (s=0, f_sc=1, decay x{decay_36:.3f}): "
        f"x_qp = {x_mf_d36_20_eta:.2e} (eta_pb/Delta, r20; {x_mf_d36_20_eta/x_lin_bound:.0f}x > Lin bound), "
        f"{x_mf_d36_20_2D:.2e} (1/(2Delta), r20), {x_mf_d36_88_eta:.2e} (eta_pb/Delta, r88)"
    )
    # Exact conditional ratio s / f_sc required for x_qp <= 4.11e-11 (assuming 0.5 mm Si chip with Chang-level LEE)
    s_over_f_req_eta = g_d36_eta / x_lin_bound - R_AL_20NS * x_lin_bound
    s_over_f_req_2D = g_d36_2D / x_lin_bound - R_AL_20NS * x_lin_bound
    assert abs(s_over_f_req_eta - 2888.0) < 5.0
    print(
        f"    Conditional compatibility constraint (if Lin chip is 0.5mm Si with Chang-level LEE): "
        f"s / f_sc >= {s_over_f_req_eta:.1f} s^-1 (eta_pb/Delta) or >= {s_over_f_req_2D:.1f} s^-1 (2*Delta)"
    )
    for f_sc, sv in [(1.0, 0.0), (1.0, 1e3), (1.0, 3e3), (1.0, 5e3), (0.50, 1.5e3),
                     (0.25, 1e3), (0.25, 5e3), (0.10, 300.0), (0.10, 1e3), (0.01, 30.0)]:
        g_eff = g_d36_eta * f_sc
        xv = mean_field_x(R_AL_20NS, sv, g_eff)
        s_min = f_sc * g_d36_eta / x_lin_bound - R_AL_20NS * x_lin_bound
        ok = "COMPATIBLE" if xv <= x_lin_bound else "EXCEEDS_LIN"
        print(f"      Day 36, f_sc={f_sc:4.2f}, s={sv:6.0f} s^-1 (s_min={s_min:6.1f} s^-1) -> x_qp = {xv:.2e} [{ok}]")
    print("  SUITE 4 PASSED.\n")


# ==============================================================================
# SUITE 5: COOLDOWN DECAY DISCRIMINATOR (EXACT CPB PAPS BOUND + COOLING ODE)
# ==============================================================================
def cpb_matrix_elements(EJ, EC, ng=0.0, n_levels=8, n_max=50):
    ns = np.arange(-n_max, n_max + 1, dtype=float)
    def solve(g):
        H = np.diag(4.0 * EC * (ns - g) ** 2)
        off = -0.5 * EJ * np.ones(len(ns) - 1)
        H += np.diag(off, 1) + np.diag(off, -1)
        return linalg.eigh(H)
    Ee, Ve = solve(ng)
    Eo, Vo = solve(ng - 0.5)
    cos2 = np.zeros((n_levels, n_levels))
    sin2 = np.zeros((n_levels, n_levels))
    fij = np.zeros((n_levels, n_levels))
    for i in range(n_levels):
        ci = Ve[:, i]
        for j in range(n_levels):
            cj = Vo[:, j]
            Mp = float(np.dot(cj, ci))
            Mm = float(np.dot(cj[:-1], ci[1:]))
            cos2[i, j] = (0.5 * (Mp + Mm)) ** 2
            sin2[i, j] = (0.5 * (Mp - Mm)) ** 2
            fij[i, j] = Eo[j] - Ee[i]
    return cos2, sin2, fij


def qp_fgr_rates(EJ, EC, D_GHz, dD_GHz, T_mK, x_qp=1.0, n_levels=8, n_max=50):
    cos2, sin2, fij = cpb_matrix_elements(EJ, EC, ng=0.0, n_levels=n_levels, n_max=n_max)
    kBT = (KB_EVK * T_mK * 1e-3) / (H_EVS * 1e9)
    Dbar = D_GHz + 0.5 * dD_GHz
    out = np.zeros(2)
    for i in (0, 1):
        tot = 0.0
        for j in range(n_levels):
            f = fij[i, j]
            a = (dD_GHz + f) / (2.0 * kBT)
            b = (dD_GHz - f) / (2.0 * kBT)
            def eK0(aa, xx):
                arg = -aa - abs(xx)
                return float(np.exp(arg) * special.k0e(abs(xx))) if arg > -700 else 0.0
            def exK1(aa, xx):
                arg = -aa - abs(xx)
                return float(np.exp(arg) * abs(xx) * special.k1e(abs(xx))) if arg > -700 else 0.0
            pref = x_qp * np.sqrt(D_GHz / (2.0 * np.pi * kBT))
            Sp = pref * (eK0(a, a) + eK0(a, b))
            Sm = pref * (kBT / Dbar) * (exK1(a, a) + exK1(a, b))
            tot += 16.0 * (EJ * 1e9) * (Sm * cos2[i, j] + Sp * sin2[i, j])
        out[i] = tot
    return float(out[0]), float(out[1])


def K_pm_exact(E, D1, D2, n_gl=48):
    dE = E - D1 - D2
    if dE <= 0.0:
        return 0.0, 0.0
    x_gl, w_gl = np.polynomial.legendre.leggauss(n_gl)
    th = 0.25 * np.pi * (x_gl + 1.0)
    wt = 0.25 * np.pi * w_gl
    eps = D1 + dE * np.sin(th) ** 2
    e2 = E - eps
    den = np.sqrt((eps + D1) * (e2 + D2))
    Kp = float(2.0 * np.sum(wt * (eps * e2 + D1 * D2) / den))
    Km = float(2.0 * np.sum(wt * (eps * e2 - D1 * D2) / den))
    return Kp, Km


def paps_state_ratio(EJ, EC, D_GHz, dD_GHz, T_mK, ec_mode="flat", n_levels=8, n_max=50, n_gl=48):
    cos2, sin2, fij = cpb_matrix_elements(EJ, EC, ng=0.0, n_levels=n_levels, n_max=n_max)
    kBT = (KB_EVK * T_mK * 1e-3) / (H_EVS * 1e9)
    D1, D2 = D_GHz, D_GHz + dD_GHz
    def ec_fn(f):
        if ec_mode == "dipole_peak_100GHz":
            return 1.0 / (1.0 + ((f - 100.0) / 30.0) ** 2)
        if ec_mode == "omega_sq":
            return (f / 90.0) ** 2
        return 1.0
    tots = np.zeros(2)
    for i in (0, 1):
        for j in range(n_levels):
            f_th = D1 + D2 + fij[i, j]
            def integ(u):
                f_ph = f_th + u * kBT
                Kp, Km = K_pm_exact(D1 + D2 + u * kBT, D1, D2, n_gl=n_gl)
                arg = f_ph / kBT
                nbar = np.exp(-arg) / (-np.expm1(-arg)) if arg < 700.0 else 0.0
                return ec_fn(f_ph) * nbar * (Km * cos2[i, j] + Kp * sin2[i, j]) * kBT
            val, _ = integrate.quad(integ, 0.0, 40.0, epsabs=1e-25, epsrel=1e-10, limit=100)
            tots[i] += val
    return float(tots[1] / tots[0])


def exact_T_of_t(t_grid, p, m, T1, k, T_bath, t1=1.0):
    if abs(m - p) < 1e-12:
        mp1 = m + 1.0
        arg = -mp1 * k * (t_grid - t1)
        return (T_bath**mp1 + (T1**mp1 - T_bath**mp1) * np.exp(np.clip(arg, -700.0, 0.0))) ** (1.0 / mp1)
    if T_bath <= 1e-9 and m > p:
        d = m - p
        return T1 * (1.0 + d * k * (T1**d) * (t_grid - t1)) ** (-1.0 / d)
    d1 = T1 - T_bath
    d_grid = np.geomspace(d1 * 1e-7, d1, 300)[::-1]
    T_pts = T_bath + d_grid
    s_pts = np.log(d_grid)
    denom = T_pts**(m + 1.0) - T_bath**(m + 1.0)
    integrand_s = d_grid * (T_pts**p) / denom
    ds = -np.diff(s_pts)
    dt_k = np.concatenate([[0.0], np.cumsum(0.5 * (integrand_s[:-1] + integrand_s[1:]) * ds)])
    t_pts = t1 + dt_k / k
    return np.interp(t_grid, t_pts, T_pts)


def fit_cooling_ode(t_min, t_max, alpha_target, T_th, T_end_fixed, p, m, T_bath_fixed=None):
    t_grid = np.geomspace(t_min, t_max, 50)
    y_target = -alpha_target * np.log(t_grid / t_min)

    def eval_given(T1, Tb):
        if T1 <= T_end_fixed * 1.0001 or Tb < 0.016 or Tb >= T_end_fixed * 0.9999:
            return 1e9, None
        val, _ = integrate.quad(
            lambda u: (u**p) / (u**(m + 1.0) - Tb**(m + 1.0)),
            T_end_fixed, T1, epsabs=1e-12, epsrel=1e-10
        )
        k = val / (t_max - t_min)
        T = exact_T_of_t(t_grid, p, m, T1, k, Tb, t1=t_min)
        u = T_th / T
        lg = np.where(u > 30.0, np.log(T) - u, np.log(T) + np.log(-np.log(-np.expm1(-u))))
        off = float(np.mean(lg - y_target))
        resid = (lg - off) - y_target
        return float(np.sqrt(np.mean(resid**2))), (T, lg - off, Tb)

    if T_bath_fixed is not None:
        d_grid = np.geomspace(1e-4, 4.0, 80)
        vals = [eval_given(T_end_fixed + d, T_bath_fixed)[0] for d in d_grid]
        i0 = int(np.argmin(vals))
        lo, hi = d_grid[max(0, i0 - 2)], d_grid[min(len(d_grid) - 1, i0 + 2)]
        res = optimize.minimize_scalar(
            lambda ld: eval_given(T_end_fixed + np.exp(ld), T_bath_fixed)[0],
            bounds=(np.log(lo), np.log(hi)), method="bounded"
        )
        rms, info = eval_given(T_end_fixed + np.exp(res.x), T_bath_fixed)
    else:
        best = (1e9, None)
        for fb in [0.08, 0.3, 0.6, 0.85, 0.93, 0.97, 0.99]:
            Tb0 = max(0.017, fb * T_end_fixed)
            for d0 in [0.02, 0.06, 0.15, 0.5, 1.5]:
                rt, _ = eval_given(T_end_fixed + d0, Tb0)
                if rt < best[0]:
                    best = (rt, (T_end_fixed + d0, Tb0))
        T1_0, Tb_0 = best[1]
        res = optimize.minimize(
            lambda z: eval_given(T_end_fixed + np.exp(z[0]), T_end_fixed - np.exp(z[1]))[0],
            [np.log(T1_0 - T_end_fixed), np.log(T_end_fixed - Tb_0)],
            method="Nelder-Mead", options={"xatol": 1e-6, "fatol": 1e-6}
        )
        rms, info = eval_given(T_end_fixed + np.exp(res.x[0]), T_end_fixed - np.exp(res.x[1]))

    T_sol, lg_sol, Tb_sol = info
    slopes = -np.diff(lg_sol) / np.diff(np.log(t_grid))
    se = float(np.mean(slopes[:8]))
    sl = float(np.mean(slopes[-8:]))
    max_fac = float(np.exp(np.max(np.abs(lg_sol - y_target))))
    return rms, max_fac, se, sl, float(T_sol[0]), float(T_sol[-1]), float(Tb_sol)


def run_suite_5():
    print("=" * 78)
    print("SUITE 5: COOLDOWN POWER-LAW DECAY DISCRIMINATOR (LIN 2026 & KERSCHBAUM 2026)")
    print("=" * 78)
    D_lin = DELTA_AL_LIN / (H_EVS * 1e9)  # 45.095 GHz
    lin_q = [
        ("Q1", 6.80, 0.199, 0.130, 3.34,  0.97, 14.8e-11),
        ("Q2", 6.91, 0.178, 0.149, 2.04,  0.71, 8.93e-11),
        ("Q3", 7.98, 0.199, 0.328, 13.03, 1.19, 56.0e-11),
    ]
    print("  [5A. Exact CPB diagonalization reproducing Lin 2026 Table S2 & exact PAPS state-ratio bound]")
    for qn, EJ, EC, G0e, G1e, dDp, xp in lin_q:
        dD_fit = float(optimize.brentq(
            lambda dD: qp_fgr_rates(EJ, EC, D_lin, dD, 17.2)[1] / qp_fgr_rates(EJ, EC, D_lin, dD, 17.2)[0] - G1e / G0e,
            0.1, 2.5
        ))
        g0u, g1u = qp_fgr_rates(EJ, EC, D_lin, dD_fit, 17.2, x_qp=1.0)
        x_fit = G1e / g1u
        assert abs(dD_fit - dDp) < 0.01 and abs(x_fit - xp) / xp < 0.01
        r_paps_230 = paps_state_ratio(EJ, EC, D_lin, dD_fit, 230.0, ec_mode="flat")
        r_paps_dip = paps_state_ratio(EJ, EC, D_lin, dD_fit, 230.0, ec_mode="dipole_peak_100GHz")
        r_paps_w2  = paps_state_ratio(EJ, EC, D_lin, dD_fit, 230.0, ec_mode="omega_sq")
        max_share_G1 = max(r_paps_230, r_paps_dip, r_paps_w2) / (G1e / G0e)
        print(
            f"    {qn}: dD={dD_fit:.3f}GHz (paper {dDp:.2f}), x_qp={x_fit:.3e} (paper {xp:.2e}) | "
            f"R_obs={G1e/G0e:4.1f} vs R_PAPS(230mK)={r_paps_230:.2f}/{r_paps_dip:.2f}/{r_paps_w2:.2f} -> PAPS<= {max_share_G1*100:.1f}% of G1"
        )

    r_ref = paps_state_ratio(6.91, 0.178, D_lin, 0.71, 230.0, n_levels=12, n_max=50, n_gl=48)
    r_c1  = paps_state_ratio(6.91, 0.178, D_lin, 0.71, 230.0, n_levels=6,  n_max=15, n_gl=16)
    r_c2  = paps_state_ratio(6.91, 0.178, D_lin, 0.71, 230.0, n_levels=8,  n_max=30, n_gl=32)
    assert abs(r_c2 - r_ref) / r_ref < 1e-6
    r_d0 = paps_state_ratio(6.91, 0.178, D_lin, 0.0, 230.0)
    r_d35 = paps_state_ratio(6.91, 0.178, D_lin, 3.5, 230.0)
    assert abs(r_d35 - r_d0) / r_d0 < 0.02
    print(f"    CPB+GL convergence: |c1-ref|={abs(r_c1-r_ref)/r_ref:.2e}, |c2-ref|={abs(r_c2-r_ref)/r_ref:.2e}; dDelta in [0,3.5]GHz -> R_PAPS in [{r_d0:.4f}, {r_d35:.4f}]")

    print("\n  [5B. Exact Thermal-Cooling ODE Curvature Bounds vs Lin 2026 / Mannila 2022 / Yelton 2025 / Kerschbaum 2026]")
    T_th_Al = (2.0 * DELTA_AL_LIN + 0.71 * H_EVS * 1e9) / KB_EVK  # 4.363 K
    T_th_Ta = (340e9 * H_EVS) / KB_EVK                             # 16.317 K

    cooling_tests = [
        ("Lin 2026 (1-36d,a=1.04) (1,1) Tb=17mK",       1.0,  36.0, 1.04, T_th_Al, 0.226, 1, 1, 0.017),
        ("Lin 2026 (1-36d,a=1.04) (3,3) Tb=17mK",       1.0,  36.0, 1.04, T_th_Al, 0.226, 3, 3, 0.017),
        ("Lin 2026 (1-36d,a=1.04) (1,3) Tb=17mK",       1.0,  36.0, 1.04, T_th_Al, 0.226, 1, 3, 0.017),
        ("Lin 2026 (1-36d,a=1.04) (0,3) Tb=17mK",       1.0,  36.0, 1.04, T_th_Al, 0.226, 0, 3, 0.017),
        ("Lin 2026 (1-36d,a=1.04) (1,3) free Teq",      1.0,  36.0, 1.04, T_th_Al, 0.226, 1, 3, None),
        ("Mannila  (1-130d,a=0.9) (1,3) Tb=17mK",       1.0, 130.0, 0.90, T_th_Al, 0.250, 1, 3, 0.017),
        ("Mannila  (1-130d,a=0.9) (1,3) free Teq",      1.0, 130.0, 0.90, T_th_Al, 0.250, 1, 3, None),
        ("Yelton   (1-100d,a=0.67)(1,3) Tb=17mK",       1.0, 100.0, 0.67, T_th_Al, 0.250, 1, 3, 0.017),
        ("Kerschbaum Ta(Al JJ)    (1,3) free Teq",      1.0,  21.0, 0.50, T_th_Al, 0.450, 1, 3, None),
        ("Kerschbaum Ta(Ta pad)   (1,3) free Teq",      1.0,  21.0, 0.50, T_th_Ta, 1.300, 1, 3, None),
    ]
    for lbl, t1, t2, at, Tth, Tend, p, m, Tbf in cooling_tests:
        rms, mfac, se, sl, T1, T2, Teq = fit_cooling_ode(t1, t2, at, Tth, Tend, p, m, T_bath_fixed=Tbf)
        if "Lin 2026" in lbl and Tbf is not None:
            assert rms > 0.40 and sl / se > 15.0
        if "Kerschbaum" in lbl and Tbf is None:
            assert rms < 0.05
        print(f"    {lbl:40s} | RMS={rms:.3f} (max {mfac:.2f}x) alpha:{se:.2f}->{sl:.2f} | T:{T1*1e3:.0f}->{T2*1e3:.0f}mK Teq={Teq*1e3:.1f}mK")

    print("\n  [5C. Exact Stress/Defect Burst Exponent Map: alpha_eff(kappa)/beta in (1/2, 1) for pure recomb]")
    for k_val in [1e-4, 1e-2, 1e-1, 1.0, 10.0, 100.0]:
        u = 2.0 * np.sqrt(k_val)
        Sk = float(special.k0e(u) / special.k1e(u))
        ratio_exact = 1.0 - np.sqrt(k_val) * (1.0 / Sk - Sk)
        eps = 1e-5
        def ln_x(k):
            uu = 2.0 * np.sqrt(k)
            return 0.5 * np.log(k) + np.log(special.k0e(uu) / special.k1e(uu))
        ratio_fd = (ln_x(k_val * np.exp(eps)) - ln_x(k_val * np.exp(-eps))) / (2.0 * eps)
        assert abs(ratio_exact - ratio_fd) < 1e-8 and 0.5 < ratio_exact < 1.0
        print(f"    kappa={k_val:7.1e}: S(kappa)={Sk:.4f} | alpha_eff/beta = {ratio_exact:.6f} (FD err={abs(ratio_exact-ratio_fd):.1e})")
    print("  SUITE 5 PASSED.\n")


# ==============================================================================
# SUITE 6: QUANTITATIVE SOURCE-ATTRIBUTION REGIME MAP
# ==============================================================================
def run_suite_6():
    print("=" * 78)
    print("SUITE 6: QUANTITATIVE SOURCE-ATTRIBUTION REGIME MAP (8 OPERATING CORNERS)")
    print("=" * 78)
    V_Al = 1e7
    gp1 = 2.28e10
    q_per_eV_base = 0.57 / (DELTA_AL_LIN * V_Al * NCP_AL)

    corners = [
        ("1. Unshielded surface (no MXC sh.)",      1e3, 0.25, 1e-6,  0.030, 11.0,  60.0,    0.0, 0.0),
        ("2. IR-filtered, glued, s=0 (Day 1)",      0.0, 0.25, 0.0,   0.030, 11.0,  60.0,    0.0, 0.0),
        ("3. IR-filtered, glued, s=1kHz (Day 1)",   1e3, 0.25, 0.0,   0.030, 11.0,  60.0,    0.0, 0.0),
        ("4. IR-filtered, glued, s=8kHz (Day 36)",  8e3, 0.25, 0.0,   0.030, 0.30,  60.0,    0.0, 0.0),
        ("5. Low-stress wirebond, PT ON (surface)", 1e3, 0.25, 0.0,   0.030, 0.10,  60.0,    1.4, 2e3),
        ("6. Low-stress wirebond, PT OFF (Day 36)", 5e3, 0.25, 0.0,   0.030, 0.03,  60.0,    0.0, 0.0),
        ("7. Backside Cu traps (f_sc=0.01, surf.)", 5e3, 0.01, 0.0,   0.030, 0.30,  60.0,    0.0, 0.0),
        ("8. Underground LNGS + Cu traps (Day 36)", 5e3, 0.01, 0.0,   0.002, 0.03,  60.0,    0.0, 0.0),
    ]
    for name, sv, fsc, g_ir, l_ion, l_st, E_st, l_pt, E_pt in corners:
        q_eV = fsc * q_per_eV_base
        q_ion = 1e5 * q_eV
        q_st = E_st * q_eV
        q_pt = E_pt * q_eV
        sp_list = []
        if l_ion > 0: sp_list.append({"lam": l_ion, "qbar": q_ion, "E_ln": E_ln_det(q_ion)})
        if l_st > 0:  sp_list.append({"lam": l_st,  "qbar": q_st,  "E_ln": E_ln_exp(q_st)})
        if l_pt > 0:  sp_list.append({"lam": l_pt,  "qbar": q_pt,  "E_ln": E_ln_det(q_pt)})
        xlb, xub, xmf = universal_bounds(R_AL_20NS, sv, g_ir, sp_list)
        x_est = 0.5 * (xlb + xub) if (sv > 0 or g_ir > 0) else xlb
        geff = sv + 2.0 * R_AL_20NS * max(x_est, 1e-15)
        x_ir  = steady_params(R_AL_20NS, sv, g_ir)[0]
        x_ion = (l_ion / R_AL_20NS) * np.log1p(R_AL_20NS * q_ion / geff)
        x_st  = (l_st  / R_AL_20NS) * np.log1p(R_AL_20NS * q_st  / geff)
        x_pt  = (l_pt  / R_AL_20NS) * np.log1p(R_AL_20NS * q_pt  / geff) if l_pt > 0 else 0.0
        def chan_psd(lam_c, q_c, x_c):
            if lam_c <= 0.0:
                return 0.0
            if lam_c < 0.2 * geff:
                phi_c = (gp1 / R_AL_20NS) * np.log1p(R_AL_20NS * q_c / geff)
                return 0.5 * lam_c * (-np.expm1(-2.0 * phi_c))
            return gp1 * x_c

        g1_ir  = gp1 * x_ir
        g1_ion = chan_psd(l_ion, q_ion, x_ion)
        g1_st  = chan_psd(l_st,  q_st,  x_st)
        g1_pt  = chan_psd(l_pt,  q_pt,  x_pt)
        g1_tot = g1_ir + g1_ion + g1_st + g1_pt
        x_psd = g1_tot / gp1
        chans = {"IR": g1_ir, "Ion": g1_ion, "Stress": g1_st, "PT": g1_pt}
        dom_psd = max(chans, key=chans.get)
        x_chans = {"IR": x_ir, "Ion": x_ion, "Stress": x_st, "PT": x_pt}
        dom_x = max(x_chans, key=x_chans.get)
        print(
            f"  {name:41s} | <x>~{x_est:.2e} (dom:{dom_x:6s}) | "
            f"G1_PSD={g1_tot:7.3f}Hz x_PSD={x_psd:.2e} (dom:{dom_psd:6s})"
        )
    print("  SUITE 6 PASSED.\n")


# ==============================================================================
# SUITE 7: 1D/2D REACTION-DIFFUSION PDE, SPATIAL-JENSEN BOUND & JUNCTION FLUENCE
# ==============================================================================
def _riccati_step(x, r, s, dt):
    if s > 0.0:
        arg = np.minimum(s * dt, 700.0)
        ef = np.exp(-arg)
        ome = -np.expm1(-arg)
        return x * (s * ef) / (s + r * x * ome)
    return x / (1.0 + r * x * dt)


def _rd_time_grid(tau_d, s, n_early=200, n_late=200):
    t_end = 18.0 / s
    t_split = min(10.0 * tau_d, 0.2 / s)
    t1 = np.geomspace(min(1e-10, 1e-5 * tau_d), t_split, n_early)
    t2 = np.geomspace(t_split, t_end, n_late + 1)[1:]
    t3 = np.linspace(t_split, min(8.0 / s, t_end), n_late)
    return np.unique(np.concatenate([[0.0], t1, t2, t3]))


def solve_rd_1d_trbdf2(L, D, r, s, q0, sig, y0, yj, N=256, n_scale=1):
    dx = L / N
    y = (np.arange(N) + 0.5) * dx
    x = np.exp(-0.5 * ((y - y0) / sig) ** 2)
    x *= q0 / np.mean(x)
    j_idx = int(np.argmin(np.abs(y - yj)))

    main_L = np.full(N, -2.0 / (dx * dx))
    main_L[0] = -1.0 / (dx * dx)
    main_L[-1] = -1.0 / (dx * dx)
    off_L = np.full(N - 1, 1.0 / (dx * dx))

    g = 2.0 - np.sqrt(2.0)
    c1 = 1.0 / (g * (2.0 - g))
    c2 = ((1.0 - g) ** 2) / (g * (2.0 - g))
    f1 = 0.5 * g
    f2 = (1.0 - g) / (2.0 - g)

    tau_d = L * L / (np.pi ** 2 * D)
    t_grid = _rd_time_grid(tau_d, s, 200 * n_scale, 200 * n_scale)
    dts = np.diff(t_grid)

    x_bar = np.empty(len(t_grid))
    x_j = np.empty(len(t_grid))
    x_bar[0] = np.mean(x)
    x_j[0] = x[j_idx]

    for k, dt in enumerate(dts):
        x = _riccati_step(x, r, s, 0.5 * dt)
        a1 = f1 * dt * D
        rhs1 = x.copy()
        rhs1[0] += a1 * (x[1] - x[0]) / (dx * dx)
        rhs1[-1] += a1 * (x[-2] - x[-1]) / (dx * dx)
        rhs1[1:-1] += a1 * (x[:-2] - 2.0 * x[1:-1] + x[2:]) / (dx * dx)
        ab1 = np.zeros((3, N))
        ab1[0, 1:] = -a1 * off_L
        ab1[1, :] = 1.0 - a1 * main_L
        ab1[2, :-1] = -a1 * off_L
        ug = linalg.solve_banded((1, 1), ab1, rhs1, overwrite_ab=True, overwrite_b=True)
        a2 = f2 * dt * D
        rhs2 = c1 * ug - c2 * x
        ab2 = np.zeros((3, N))
        ab2[0, 1:] = -a2 * off_L
        ab2[1, :] = 1.0 - a2 * main_L
        ab2[2, :-1] = -a2 * off_L
        x = np.maximum(linalg.solve_banded((1, 1), ab2, rhs2, overwrite_ab=True, overwrite_b=True), 0.0)
        x = _riccati_step(x, r, s, 0.5 * dt)
        x_bar[k + 1] = np.mean(x)
        x_j[k + 1] = x[j_idx]

    fl_bar = float(integrate.trapezoid(x_bar, t_grid))
    fl_j = float(integrate.trapezoid(x_j, t_grid))
    x_0d = _riccati_step(q0, r, s, t_grid)
    fl_0d_grid = float(integrate.trapezoid(x_0d, t_grid))
    fl_0d = float((1.0 / r) * np.log1p(r * q0 / s))
    max_jviol = float(np.max(x_bar - x_0d))
    return fl_bar, fl_j, fl_0d, fl_0d_grid, max_jviol


def solve_rd_1d_dct(L, D, r, s, q0, sig, y0, yj, N=256, n_scale=1):
    dx = L / N
    y = (np.arange(N) + 0.5) * dx
    x = np.exp(-0.5 * ((y - y0) / sig) ** 2)
    x *= q0 / np.mean(x)
    j_idx = int(np.argmin(np.abs(y - yj)))

    k_idx = np.arange(N)
    lam = -4.0 * np.sin(np.pi * k_idx / (2.0 * N)) ** 2 / (dx * dx)
    tau_d = L * L / (np.pi ** 2 * D)
    t_grid = _rd_time_grid(tau_d, s, 200 * n_scale, 200 * n_scale)
    dts = np.diff(t_grid)

    x_bar = np.empty(len(t_grid))
    x_j = np.empty(len(t_grid))
    x_bar[0] = np.mean(x)
    x_j[0] = x[j_idx]
    for k, dt in enumerate(dts):
        x = _riccati_step(x, r, s, 0.5 * dt)
        xh = fft.dct(x, type=2, norm="ortho")
        xh *= np.exp(D * lam * dt)
        x = fft.idct(xh, type=2, norm="ortho")
        x = _riccati_step(x, r, s, 0.5 * dt)
        x_bar[k + 1] = np.mean(x)
        x_j[k + 1] = x[j_idx]

    fl_bar = float(integrate.trapezoid(x_bar, t_grid))
    fl_j = float(integrate.trapezoid(x_j, t_grid))
    x_0d = _riccati_step(q0, r, s, t_grid)
    fl_0d_grid = float(integrate.trapezoid(x_0d, t_grid))
    fl_0d = float((1.0 / r) * np.log1p(r * q0 / s))
    max_jviol = float(np.max(x_bar - x_0d))
    return fl_bar, fl_j, fl_0d, fl_0d_grid, max_jviol


def solve_rd_2d_dct(L, D, r, s, q0, sig, r0, rj, N=64, n_scale=1):
    dx = L / N
    coords = (np.arange(N) + 0.5) * dx
    X, Y = np.meshgrid(coords, coords, indexing="ij")
    x = np.exp(-((X - r0[0]) ** 2 + (Y - r0[1]) ** 2) / (2.0 * sig ** 2))
    x *= q0 / np.mean(x)
    ix_j = int(np.argmin(np.abs(coords - rj[0])))
    iy_j = int(np.argmin(np.abs(coords - rj[1])))

    k_idx = np.arange(N)
    lam_1d = -4.0 * np.sin(np.pi * k_idx / (2.0 * N)) ** 2 / (dx * dx)
    lam_2d = lam_1d[:, None] + lam_1d[None, :]
    tau_d = L * L / (np.pi ** 2 * D)
    t_grid = _rd_time_grid(tau_d, s, 200 * n_scale, 200 * n_scale)
    dts = np.diff(t_grid)

    x_bar = np.empty(len(t_grid))
    x_j = np.empty(len(t_grid))
    x_bar[0] = np.mean(x)
    x_j[0] = x[ix_j, iy_j]
    for k, dt in enumerate(dts):
        x = _riccati_step(x, r, s, 0.5 * dt)
        xh = fft.dctn(x, type=2, norm="ortho")
        xh *= np.exp(D * lam_2d * dt)
        x = fft.idctn(xh, type=2, norm="ortho")
        x = _riccati_step(x, r, s, 0.5 * dt)
        x_bar[k + 1] = np.mean(x)
        x_j[k + 1] = x[ix_j, iy_j]

    fl_bar = float(integrate.trapezoid(x_bar, t_grid))
    fl_j = float(integrate.trapezoid(x_j, t_grid))
    x_0d = _riccati_step(q0, r, s, t_grid)
    fl_0d_grid = float(integrate.trapezoid(x_0d, t_grid))
    fl_0d = float((1.0 / r) * np.log1p(r * q0 / s))
    max_jviol = float(np.max(x_bar - x_0d))
    return fl_bar, fl_j, fl_0d, fl_0d_grid, max_jviol


def run_suite_7():
    print("=" * 78)
    print("SUITE 7: 1D/2D REACTION-DIFFUSION PDE, SPATIAL-JENSEN BOUND & JUNCTION FLUENCE")
    print("=" * 78)
    gp1 = 2.28e10

    print("  [7A. Independent solver cross-check (TR-BDF2 vs DCT-II) & exact 1D Neumann Green's function]")
    fb_tr, fj_tr, _, _, jv_tr = solve_rd_1d_trbdf2(0.05, 20.0, R_AL_20NS, 1e3, 1e-4, 0.0025, 0.0, 0.0, N=256)
    fb_dc, fj_dc, _, _, jv_dc = solve_rd_1d_dct(0.05, 20.0, R_AL_20NS, 1e3, 1e-4, 0.0025, 0.0, 0.0, N=256)
    diff_fb = abs(fb_tr - fb_dc) / fb_dc
    diff_fj = abs(fj_tr - fj_dc) / fj_dc
    assert diff_fb < 1e-5 and diff_fj < 1e-4
    print(f"    1D TR-BDF2 vs DCT-II (L=500um, q=1e-4, s=1kHz): Fbar diff={diff_fb:.2e}, FJ diff={diff_fj:.2e}")

    for y0, yj, tag in [(0.0, 0.0, "edge on-JJ"), (0.025, 0.025, "ctr on-JJ"), (0.05, 0.0, "remote")]:
        _, fj_l, _, f0_lg, _ = solve_rd_1d_dct(0.05, 20.0, 1e-3, 1e3, 1e-8, 0.0005, y0, yj, N=256)
        lD = np.sqrt(20.0 / 1e3)
        g_ex = float((0.05 / lD) * np.cosh(min(y0, yj) / lD) * np.cosh((0.05 - max(y0, yj)) / lD) / np.sinh(0.05 / lD))
        err_g = abs(fj_l / f0_lg - g_ex)
        assert err_g < 1.5e-3
        print(f"    1D linear Green ({tag:10s}): PDE={fj_l/f0_lg:.6f} vs Exact={g_ex:.6f} (abs diff={err_g:.2e})")

    print("\n  [7B. 1D TR-BDF2 localized bursts (L=500um Al pad & 3mm strip; D=20-60 cm^2/s)]")
    cases_1d = [
        ("Pad ctr  (D=20,r20,s=100,q=1e-5)", 0.05, 20.0, R_AL_20NS, 100.0, 1e-5, 0.0025, 0.025, 0.025),
        ("Pad edge (D=20,r20,s=100,q=1e-5)", 0.05, 20.0, R_AL_20NS, 100.0, 1e-5, 0.0025, 0.0,   0.0),
        ("Pad rem  (D=20,r20,s=100,q=1e-5)", 0.05, 20.0, R_AL_20NS, 100.0, 1e-5, 0.0025, 0.05,  0.0),
        ("Pad ctr  (D=20,r20,s=1k, q=1e-5)", 0.05, 20.0, R_AL_20NS, 1e3,   1e-5, 0.0025, 0.025, 0.025),
        ("Pad ctr  (D=60,r20,s=1k, q=1e-5)", 0.05, 60.0, R_AL_20NS, 1e3,   1e-5, 0.0025, 0.025, 0.025),
        ("Pad edge (D=20,r88,s=1k, q=1e-5)", 0.05, 20.0, R_AL_88NS, 1e3,   1e-5, 0.0025, 0.0,   0.0),
        ("Pad hi-q (D=20,r20,s=1k, q=5e-4)", 0.05, 20.0, R_AL_20NS, 1e3,   5e-4, 0.0025, 0.0,   0.0),
        ("3mm onJJ (D=20,r20,s=1k, q=1e-5)", 0.30, 20.0, R_AL_20NS, 1e3,   1e-5, 0.0050, 0.0,   0.0),
        ("3mm rem  (D=20,r20,s=1k, q=1e-5)", 0.30, 20.0, R_AL_20NS, 1e3,   1e-5, 0.0050, 0.30,  0.0),
        ("Stress   (D=20,r20,s=1k, q=2e-8)", 0.05, 20.0, R_AL_20NS, 1e3,   2e-8, 0.0025, 0.0,   0.0),
    ]
    for lbl, L, D, rv, sv, q0, sig, y0, yj in cases_1d:
        fb, fj, f0, f0g, jv = solve_rd_1d_trbdf2(L, D, rv, sv, q0, sig, y0, yj, N=256)
        assert jv <= 1e-15 * q0, f"Spatial-Jensen violated: {jv}"
        assert fb <= f0g * (1.0 + 1e-12), f"Mean fluence exceeded 0D: {fb} > {f0g}"
        p_j = 0.5 * (-np.expm1(-2.0 * gp1 * fj))
        p_0 = 0.5 * (-np.expm1(-2.0 * gp1 * f0))
        if q0 >= 1e-5:
            assert abs(p_j - 0.5) < 1e-12 and abs(p_0 - 0.5) < 1e-12
        tau_d_us = 1e6 * L * L / (np.pi ** 2 * D)
        print(
            f"    {lbl:34s} | tauD={tau_d_us:5.1f}us | Fbar/F0={fb/f0g:.5f} FJ/F0={fj/f0g:.5f} "
            f"| P_Z2={p_j:.5f} vs {p_0:.5f} | Jv={jv:.1e}"
        )

    print("\n  [7C. 2D DCT-II localized bursts (500x500 um^2 Al pad) & spatial/temporal convergence]")
    cases_2d = [
        ("2D ctr (D=20,s=100,q=1e-5)",    0.05, 20.0, R_AL_20NS, 100.0, 1e-5, 0.0025, (0.025, 0.025), (0.025, 0.025)),
        ("2D ctr (D=20,s=1k, q=1e-5)",    0.05, 20.0, R_AL_20NS, 1e3,   1e-5, 0.0025, (0.025, 0.025), (0.025, 0.025)),
        ("2D ctr (D=60,s=1k, q=1e-5)",    0.05, 60.0, R_AL_20NS, 1e3,   1e-5, 0.0025, (0.025, 0.025), (0.025, 0.025)),
        ("2D cor (D=20,s=1k, q=1e-5)",    0.05, 20.0, R_AL_20NS, 1e3,   1e-5, 0.0025, (0.0,   0.0),   (0.0,   0.0)),
        ("2D rem (D=20,s=1k, q=1e-5)",    0.05, 20.0, R_AL_20NS, 1e3,   1e-5, 0.0025, (0.05,  0.05),  (0.0,   0.0)),
        ("2D hiQ (D=20,s=1k, q=5e-4,ctr)",0.05, 20.0, R_AL_20NS, 1e3,   5e-4, 0.0015, (0.025, 0.025), (0.025, 0.025)),
        ("2D hiQ (D=20,s=1k, q=5e-4,rem)",0.05, 20.0, R_AL_20NS, 1e3,   5e-4, 0.0015, (0.05,  0.05),  (0.0,   0.0)),
        ("2D str (D=20,s=1k, q=2e-8,ctr)",0.05, 20.0, R_AL_20NS, 1e3,   2e-8, 0.0025, (0.025, 0.025), (0.025, 0.025)),
    ]
    for lbl, L, D, rv, sv, q0, sig, r0, rj in cases_2d:
        fb, fj, f0, f0g, jv = solve_rd_2d_dct(L, D, rv, sv, q0, sig, r0, rj, N=64)
        assert jv <= 1e-14 * q0, f"2D Spatial-Jensen violated: {jv}"
        assert fb <= f0g * (1.0 + 1e-12), f"2D mean fluence exceeded 0D: {fb} > {f0g}"
        p_j = 0.5 * (-np.expm1(-2.0 * gp1 * fj))
        p_0 = 0.5 * (-np.expm1(-2.0 * gp1 * f0))
        if q0 >= 1e-5:
            assert abs(p_j - 0.5) < 1e-12
        print(
            f"    {lbl:34s} | Fbar/F0={fb/f0g:.5f} FJ/F0={fj/f0g:.5f} "
            f"| P_Z2={p_j:.5f} vs {p_0:.5f} | Jv={jv:.1e}"
        )

    ref_2d = solve_rd_2d_dct(0.05, 20.0, R_AL_20NS, 1e3, 1e-4, 0.0025, (0.025, 0.025), (0.025, 0.025), N=128, n_scale=2)
    c32 = solve_rd_2d_dct(0.05, 20.0, R_AL_20NS, 1e3, 1e-4, 0.0025, (0.025, 0.025), (0.025, 0.025), N=32, n_scale=1)
    c64 = solve_rd_2d_dct(0.05, 20.0, R_AL_20NS, 1e3, 1e-4, 0.0025, (0.025, 0.025), (0.025, 0.025), N=64, n_scale=1)
    assert abs(c64[0] - ref_2d[0]) / ref_2d[0] < 1e-4 and abs(c64[1] - ref_2d[1]) / ref_2d[1] < 5e-4
    print(
        f"    2D convergence vs (128x128,2x dt): N=32 rel(Fbar,FJ)=({abs(c32[0]-ref_2d[0])/ref_2d[0]:.2e}, {abs(c32[1]-ref_2d[1])/ref_2d[1]:.2e}); "
        f"N=64=({abs(c64[0]-ref_2d[0])/ref_2d[0]:.2e}, {abs(c64[1]-ref_2d[1])/ref_2d[1]:.2e})"
    )

    print("\n  [7D. Random impact-site average & coupled multi-burst stochastic 1D PDE vs 0D PDMP]")
    for L_v, q_v, yj_v, tag in [
        (0.05, 1e-4, 0.0,   "500um pad yJ=0"),
        (0.05, 1e-4, 0.025, "500um pad yJ=L/2"),
        (0.30, 1e-5, 0.0,   "3mm strip yJ=0"),
    ]:
        y0s = np.linspace(0.0, L_v, 17)
        fjs, fbs = [], []
        for y0 in y0s:
            fb, fj, f0, f0g, _ = solve_rd_1d_dct(L_v, 20.0, R_AL_20NS, 1e3, q_v, 0.0025, y0, yj_v, N=128)
            fbs.append(fb / f0g)
            fjs.append(fj / f0g)
        avg_fj = float(integrate.trapezoid(fjs, y0s) / L_v)
        avg_fb = float(integrate.trapezoid(fbs, y0s) / L_v)
        assert avg_fb < 1.0 and avg_fj < 1.0
        print(f"    Random-site avg ({tag:16s}, q={q_v:.0e}): E[FJ]/F0={avg_fj:.5f}, E[Fbar]/F0={avg_fb:.5f} (range FJ/F0: [{min(fjs):.3f}, {max(fjs):.3f}])")

    rng = np.random.default_rng(777)
    L_s, D_s, r_s, s_s, lam_s, q_s, sig_s = 0.30, 20.0, R_AL_20NS, 1e3, 200.0, 5e-5, 0.005
    N_s = 64
    dx_s = L_s / N_s
    y_s = (np.arange(N_s) + 0.5) * dx_s
    k_idx = np.arange(N_s)
    lam_k = -4.0 * np.sin(np.pi * k_idx / (2.0 * N_s)) ** 2 / (dx_s * dx_s)
    x_pde = np.zeros(N_s)
    x_0d = 0.0
    T_sim = 2.0
    n_b = int(rng.poisson(lam_s * T_sim))
    t_b = np.sort(rng.uniform(0.0, T_sim, size=n_b))
    y_b = rng.uniform(0.0, L_s, size=n_b)
    q_b = rng.exponential(q_s, size=n_b)
    int_bar = int_0d = int_j0 = int_jc = 0.0
    max_path_viol = -1.0
    t_cur = 0.0
    j_ctr = N_s // 2
    for k in range(n_b + 1):
        t_next = float(t_b[k]) if k < n_b else T_sim
        dt_seg = t_next - t_cur
        if dt_seg > 0.0:
            n_sub = max(4, int(np.ceil(dt_seg / 2e-4)))
            sub_t = np.linspace(0.0, dt_seg, n_sub + 1)
            xb_a = np.empty(n_sub + 1); x0_a = np.empty(n_sub + 1)
            xj0_a = np.empty(n_sub + 1); xjc_a = np.empty(n_sub + 1)
            xb_a[0] = np.mean(x_pde); x0_a[0] = x_0d
            xj0_a[0] = x_pde[0]; xjc_a[0] = x_pde[j_ctr]
            for j in range(n_sub):
                h = sub_t[j + 1] - sub_t[j]
                x_pde = _riccati_step(x_pde, r_s, s_s, 0.5 * h)
                xh = fft.dct(x_pde, type=2, norm="ortho")
                xh *= np.exp(D_s * lam_k * h)
                x_pde = fft.idct(xh, type=2, norm="ortho")
                x_pde = _riccati_step(x_pde, r_s, s_s, 0.5 * h)
                x_0d = float(_riccati_step(x_0d, r_s, s_s, h))
                xb_a[j + 1] = np.mean(x_pde); x0_a[j + 1] = x_0d
                xj0_a[j + 1] = x_pde[0]; xjc_a[j + 1] = x_pde[j_ctr]
                max_path_viol = max(max_path_viol, xb_a[j + 1] - x0_a[j + 1])
            int_bar += float(integrate.trapezoid(xb_a, sub_t))
            int_0d += float(integrate.trapezoid(x0_a, sub_t))
            int_j0 += float(integrate.trapezoid(xj0_a, sub_t))
            int_jc += float(integrate.trapezoid(xjc_a, sub_t))
        if k < n_b:
            prof = np.exp(-0.5 * ((y_s - y_b[k]) / sig_s) ** 2)
            prof *= q_b[k] / np.mean(prof)
            x_pde += prof
            x_0d += float(q_b[k])
        t_cur = t_next

    assert max_path_viol <= 1e-14 and int_bar < int_0d
    print(
        f"    Coupled stochastic 1D PDE ({n_b} bursts, L=3mm): <x_bar>={int_bar/T_sim:.4e} < <x_0D>={int_0d/T_sim:.4e} "
        f"(ratio={int_bar/int_0d:.4f}, <x(0)>={int_j0/T_sim:.4e}, <x(L/2)>={int_jc/T_sim:.4e}, max_viol={max_path_viol:.1e})"
    )
    print("  SUITE 7 PASSED.\n")


if __name__ == "__main__":
    run_suite_1()
    run_suite_2()
    run_suite_3()
    run_suite_4()
    run_suite_5()
    run_suite_6()
    run_suite_7()
    elapsed = time.perf_counter() - T_START
    print(f"ALL 7 VERIFICATION SUITES PASSED SUCCESSFULLY in {elapsed:.2f} s.")
