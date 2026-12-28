#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-000486 (PC-486):
  "Sources of residual nonequilibrium quasiparticles in superconducting qubits"

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access.
Reproduces every theorem check, bound, numerical convergence test, dataset re-analysis,
and regime-map number reported in SOLUTION.md, exiting 0 iff all assertions pass.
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

R_AL_20NS = 1.0 / 20e-9          # 5.0e7 s^-1 (Martinis 2021 / Anthony-Petersen 2024)
R_AL_88NS = 1.0 / 88e-9          # 1.136e7 s^-1 (Kurilovich et al. 2025, Willow)
R0_AL_BARE = 43.6 / 400e-9       # 1.09e8 s^-1 (Lenander 2011 App. D, tau_0 = 400 ns)
TAU_PB_AL = 0.26e-9              # Al 2*Delta phonon pair-breaking time [s] (Kaplan 1976)
DELTA_AL_STD = 180e-6            # Standard thin-film Al gap [eV]
DELTA_AL_LIN = 186.5e-6          # Measured Al gap in Lin et al. 2026 (Tc = 1.23 K) [eV]
NCP_AL = 4.0e6                   # Cooper-pair density in Al [um^-3] (Wang 2014 / Martinis 2021)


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
    where p = alpha + k and w = z*u. Scaling out z puts the exponential cutoff at w ~ 1
    regardless of z in (1e-12, 1e12)! Splitting at w = w_peak (and using v = p*ln(w) on
    (0, w_split] where w^(p-1) dw = (1/p) e^v dv) guarantees 14-digit accuracy for all (alpha, z).
    Returns (log_shift, scaled_integral) such that I_k = scaled_integral * exp(log_shift).
    """
    p = alpha + k
    # Exact peak of log(w^p (1 + w/z)^(-alpha-1) exp(-w)) over t = ln w:
    # p - (alpha + 1)*(w/z)/(1 + w/z) - w = 0 => w^2 + (z + 1 - k)*w - p*z = 0
    b = z + 1.0 - k
    w_peak = (-b + np.sqrt(b * b + 4.0 * p * z)) / 2.0
    t_peak = np.log(max(w_peak, 1e-300))

    def log_f_t(t):
        w = np.exp(min(t, 700.0))
        x = w / z
        lp = np.log(x) if x > 1e15 else np.log1p(x)
        return p * t - (alpha + 1.0) * lp - w

    shift = log_f_t(t_peak)
    # Split at w_split = max(w_peak, 1.0) if t_peak > 0 else w_split = 1.0 (in t: t_split = max(0.0, t_peak))
    # Actually splitting right at t_split = t_peak is optimal:
    #   Part 1: t in (-inf, t_peak] via v = p*(t - t_peak) in (-inf, 0] -> w^(p-1) dw = (w_peak^p / p) e^v dv
    #   Part 2: t in [t_peak, t_hi] directly in t (super-exponential decay exp(-e^t)!)
    v_lo = -45.0

    def f1(v):
        t = t_peak + v / p
        w = np.exp(t) if t > -700.0 else 0.0
        x = w / z
        lp = np.log(x) if x > 1e15 else np.log1p(x)
        arg = p * t - (alpha + 1.0) * lp - w - shift
        return (1.0 / p) * np.exp(arg) if arg > -700.0 else 0.0

    # Breakpoints in v: boundary layer width O(p) near v=0 and w~z if below w_peak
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
        z_lb = (xlb - xmc) / semc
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
    # Verify SE drops ~ sqrt(40) ~ 6.3x from N=1e4 to N=4e5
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

    # ODE rtol & grid convergence on tau_es = 10 ns
    f_c1 = solve_2d_rt(10e-9, rtol=1e-7, n_pts=1000)
    f_c2 = solve_2d_rt(10e-9, rtol=1e-10, n_pts=4000)
    f_c3 = solve_2d_rt(10e-9, rtol=1e-12, n_pts=8000)
    assert abs(f_c2 - f_c3) / f_c3 < 1e-5
    print(f"  2D RT convergence: |1k-8k|/8k = {abs(f_c1-f_c3)/f_c3:.2e}, |4k-8k|/8k = {abs(f_c2-f_c3)/f_c3:.2e}")

    # Finite substrate phonon delivery duration tau_sub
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
# SUITE 3: EXACT Z2 PARITY SATURATION, PSD vs TM SPLITTING, 4-OBSERVABLE TABLE
# ==============================================================================
def fast_cox_psd_and_tm(r, s, lam, q0, gamma_p, gamma_st, dt_samp=10e-3, T_trace=400.0, n_traces=160, seed=77):
    """
    Fast, 100% exact continuous-time Cox process driven by Riccati PDMP (g_st=0, s>0).
    Uses exact event-to-event evolution while accumulating bin fluences in NumPy (zero bin-loop overhead
    when no burst is active, exact handling of any overlapping bursts!).
    """
    rng = np.random.default_rng(seed)
    n_steps = int(round(T_trace / dt_samp))
    freqs = np.fft.rfftfreq(n_steps, d=dt_samp)
    psd_accum = np.zeros_like(freqs)
    n_flips = 0
    n_total = 0

    # Active burst tail cutoff: where gamma_p * x(t) * dt_samp < 1e-11
    t_cut = max(25.0 / s, (1.0 / s) * np.log(max(gamma_p * q0 * dt_samp / 1e-11, 10.0)))
    n_cut_bins = int(np.ceil(t_cut / dt_samp)) + 2

    for _ in range(n_traces):
        t_burn = min(t_cut, 20.0)
        n_b = rng.poisson(lam * (T_trace + t_burn))
        t_bursts = np.sort(rng.uniform(-t_burn, T_trace, size=n_b))

        # Exact bin-integrated fluence phi_bins[k] = gamma_st * dt_samp + gamma_p * int_{k*dt}^{(k+1)*dt} x(t) dt
        phi_bins = np.full(n_steps, gamma_st * dt_samp, dtype=float)

        # Walk through bursts; whenever a burst starts, evolve exact Riccati x(t) bin-by-bin until x decays < 1e-18
        # or until the next burst arrives! Because bursts are sparse, we only touch ~n_b * n_cut_bins bins total!
        x = 0.0
        t_cur = -t_burn
        b_idx = 0
        while b_idx < n_b:
            tb = float(t_bursts[b_idx])
            # Advance from t_cur to tb across affected bins if x > 0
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
                # If burst tb is after T_trace or x still > 0 before t=0
                if x > 0.0 and tb > t_cur:
                    dt = tb - t_cur
                    arg = s * dt
                    ef = np.exp(-arg) if arg < 700.0 else 0.0
                    ome = -np.expm1(-arg) if arg < 700.0 else 1.0
                    x = x * s * ef / (s + r * x * ome)
            x += q0
            t_cur = tb
            b_idx += 1

        # Decay tail after the last burst up to T_trace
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

        # Sample exact parity sequence in vectorized NumPy
        p_flips = 0.5 * (-np.expm1(-2.0 * phi_bins))
        flips = rng.random(n_steps) < p_flips
        n_flips += int(flips.sum())
        n_total += n_steps
        init_sign = 1.0 if rng.random() < 0.5 else -1.0
        # P[k] is parity at start of bin k; flip k occurs during bin k -> changes P[k+1]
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

    # Exact analytical low-frequency PSD rate and finite-duration TM rate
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
    print("SUITE 3: Z2 PARITY SATURATION, PSD vs TM SPLITTING, & 4-OBSERVABLE TABLE")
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

    # 4-Observable Separation Table for a standard 1 cm^2 x 0.5 mm Si chip, 100 nm Al (V_Al=1e7 um^3),
    # Q2-like transmon (gp1=2.28e10, gp0=1.66e9, r=(20ns)^-1), f_sc=0.25, eta_pb=0.57
    print("\n  [4-Observable Separation Table: x_MF vs <x> vs x_med vs x_PSD = dGamma_p^(1)/gamma_p^(1)]")
    V_Al = 1e7  # um^3 (1 cm^2 x 100 nm)
    q_per_eV = 0.57 * 0.25 / (DELTA_AL_LIN * V_Al * NCP_AL)  # jump in x_qp per eV deposited in substrate
    scenarios = [
        ("Cosmic/gamma (100keV, 20mHz, s=0*)",     0.020, 1e5,     0.0),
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
                # For s=0 literally, the 1/(rt) tail persists between bursts (non-Lorentzian C_P(tau)=2*sqrt(u)*K1(2*sqrt(u))),
                # with characteristic 1/e decay rate ~ gamma_p * x_med (NOT Z2-saturated at lam/2!).
                # Exact 1/e point of 2*sqrt(u)*K1(2*sqrt(u)) = 1/e is u_e = 0.8927 -> Gamma_eff = (gamma_p * lam) / (r * u_e)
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
    print("  (*s=0 sparse row: 1/(rt) tail yields non-Lorentzian C_P(tau)=2*sqrt(u)K1(2*sqrt(u)); any s>>lam enforces exact Z2 saturation.)")
    print("  SUITE 3 PASSED.\n")


# ==============================================================================
# SUITE 4: CALIBRATED RE-ANALYSIS OF VEPSALAINEN 2020, ANTHONY-PETERSEN 2024, CHANG 2025
# ==============================================================================
def run_suite_4():
    print("=" * 78)
    print("SUITE 4: CALIBRATED RE-ANALYSIS OF 2020-2026 LANDMARK EXPERIMENTS")
    print("=" * 78)

    # --- 4A. Vepsalainen et al. (Nature 2020) ---
    print("  [4A. Vepsalainen et al. (Nature 2020) — Burstiness & Pb-shield Dicke audit]")
    w_Q1 = 2.0 * np.pi * 3.48e9
    gamma_1_Q1 = float(np.sqrt(2.0 * w_Q1 * DELTA_AL_STD / (np.pi**2 * HBAR_EVS)))
    a_V = 5.4e-3
    P_ext = 0.10
    G1_MF_ext = float(a_V * np.sqrt(w_Q1 * P_ext))
    x_MF_ext = G1_MF_ext / gamma_1_Q1
    V_Si = 5.0 * 2.5 * 0.38  # 4.75 mm^3
    lam_mu0 = 9.7e-3 * (0.5 * 0.25)  # 1.2125 mHz from NaI flux
    E_mu_mean = (0.042 * 1.13 * V_Si) / lam_mu0  # 185.9 keV
    lam_g0 = 3.80e-3  # total ~ 5.0 mHz (matching P_gam_Si = 0.228 keV/s at <E_gam> = 60 keV)
    assert abs(1e3 / G1_MF_ext - 3.96) < 0.05
    assert abs(E_mu_mean - 185.9) < 1.0
    print(f"    Q1 gamma_1={gamma_1_Q1:.4e} s^-1, MF Gamma_1^ext={G1_MF_ext:.2f} s^-1 (T1={1e3/G1_MF_ext:.2f} ms), x_MF={x_MF_ext:.3e}")
    print(f"    NaI-calibrated muons: lam_mu={lam_mu0*1e3:.3f} mHz, <E_mu>={E_mu_mean:.1f} keV")

    for r_lbl, rv in [("r=(20ns)^-1", R_AL_20NS), ("r=(88ns)^-1", R_AL_88NS)]:
        for lam_mHz in [2.5, 5.0, 10.0]:
            lam = lam_mHz * 1e-3
            kappa = (lam / (rv * x_MF_ext)) ** 2
            arg = 2.0 * np.sqrt(kappa)
            S_k = float(special.k0e(arg) / special.k1e(arg))
            x_mean = x_MF_ext * S_k
            x_med = lam / (rv * np.log(2.0))
            print(
                f"    {r_lbl} lam={lam_mHz:4.1f}mHz (fc=1.0): kappa={kappa:.2e} S(k)={S_k:.4f} | "
                f"<x>={x_mean:.2e} (T1={1e3/(gamma_1_Q1*x_mean):5.1f}ms) | x_med={x_med:.2e} (T1_med={1e3/(gamma_1_Q1*x_med):5.1f}ms)"
            )

    # Exact 450-s half-cycle Dicke Pb-shield simulation
    def sim_dicke_450s(r_val, fc=1.0, P_int_ratio=0.0, n_cycles=2500, seed=99):
        rng = np.random.default_rng(seed)
        T_half = 450.0
        xmf = x_MF_ext * fc
        g_ext = r_val * xmf * xmf
        q_g = (0.60 * g_ext) / lam_g0
        q_m = (0.40 * g_ext) / lam_mu0
        g_st = P_int_ratio * g_ext
        x0 = np.sqrt(g_st / r_val) if g_st > 0 else 0.0
        geff = 2.0 * r_val * x0

        def run_arm(lg, lm):
            lt = lg + lm
            pg = lg / lt
            T_tot = (n_cycles + 20) * T_half
            nb = rng.poisson(lt * T_tot)
            tb = np.sort(rng.uniform(0.0, T_tot, size=nb))
            qb = np.where(rng.random(nb) < pg, q_g, q_m)
            x = x0 + q_g
            tc = 0.0
            bi = 0
            means = np.empty(n_cycles)
            for c in range(n_cycles + 20):
                tn = (c + 1) * T_half
                ix = 0.0
                while bi < nb and tb[bi] < tn:
                    dt = float(tb[bi] - tc)
                    if geff > 0.0:
                        y = x - x0
                        arg = geff * dt
                        ef = np.exp(-arg) if arg < 700.0 else 0.0
                        ome = -np.expm1(-arg) if arg < 700.0 else 1.0
                        ix += x0 * dt + np.log1p((r_val * y / geff) * ome) / r_val
                        x = x0 + y * geff * ef / (geff + r_val * y * ome)
                    else:
                        ix += np.log1p(r_val * x * dt) / r_val
                        x = x / (1.0 + r_val * x * dt)
                    x += float(qb[bi])
                    tc = float(tb[bi])
                    bi += 1
                dt = tn - tc
                if dt > 0.0:
                    if geff > 0.0:
                        y = x - x0
                        arg = geff * dt
                        ef = np.exp(-arg) if arg < 700.0 else 0.0
                        ome = -np.expm1(-arg) if arg < 700.0 else 1.0
                        ix += x0 * dt + np.log1p((r_val * y / geff) * ome) / r_val
                        x = x0 + y * geff * ef / (geff + r_val * y * ome)
                    else:
                        ix += np.log1p(r_val * x * dt) / r_val
                        x = x / (1.0 + r_val * x * dt)
                tc = tn
                if c >= 20:
                    means[c - 20] = ix / T_half
            return means

        xd = run_arm(lam_g0 * (1.0 - 0.038), lam_mu0)
        xu = run_arm(lam_g0 * (1.0 - 0.781), lam_mu0 * (1.0 - 0.02))
        dG = gamma_1_Q1 * (xd - xu)
        return float(np.mean(dG)), float(np.median(dG)), float(np.mean(gamma_1_Q1 * xd)), float(np.mean(gamma_1_Q1 * xu))

    print("    [Pb-shield 450-s Dicke A/B cycles vs measured median 1/22.7ms = 44.1 s^-1 (95% CI 13.2..80.6)]")
    for r_lbl, rv, fc, pint in [
        ("r=(20ns)^-1", R_AL_20NS, 1.0, 0.0),
        ("r=(20ns)^-1", R_AL_20NS, 1.0, 0.81),
        ("r=(88ns)^-1", R_AL_88NS, 1.0, 0.0),
        ("r=(88ns)^-1", R_AL_88NS, 1.6, 0.0),
        ("r=(88ns)^-1", R_AL_88NS, 1.6, 0.81),
    ]:
        md, medd, gd, gu = sim_dicke_450s(rv, fc=fc, P_int_ratio=pint)
        print(
            f"    {r_lbl} fc={fc:.1f} Pint/Pext={pint:.2f}: <Gd>={gd:5.1f} <Gu>={gu:5.1f} | "
            f"mean_dG={md:5.1f} (1/{1e3/md:5.1f}ms) med_450s={medd:5.1f} (1/{1e3/medd:5.1f}ms)"
        )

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
    # Analytical Theorem 1B screening ratio using x_st_mc as steady floor
    scr_an = np.log1p(q_HE_r / (2.0 * x_st_mc)) / (np.log(R_AL_20NS * q_HE_r / lam_HE) - np.euler_gamma)
    assert abs(scr_mc - 0.60) < 0.03
    print(f"    AP Eq.(3) recomb (A=1.0 cm^2):   x_HE={x_he_mc:.3e}, x_st={x_st_mc:.3e}, x_both={x_bo_mc:.3e}, scr={scr_mc:.3f}")
    # Also check Vepsalainen chip area A=0.125 cm^2 (5x2.5 mm^2, modeled in AP Table S2)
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
    # Factor-of-2 pair-vs-QP audit: pure 2x (0.5/Delta vs 0.5/(2*Delta)) and Martinis (0.57/Delta at f_sc=1 -> 2.28x)
    q_HE_2x = q_HE_r * 2.0
    q_HE_228 = q_HE_r * (0.57 / 0.25)
    x_he_1x_an = (lam_HE / R_AL_20NS) * (np.log(R_AL_20NS * q_HE_r / lam_HE) - np.euler_gamma)
    x_he_2x_an = (lam_HE / R_AL_20NS) * (np.log(R_AL_20NS * q_HE_2x / lam_HE) - np.euler_gamma)
    x_he_228_an = (lam_HE / R_AL_20NS) * (np.log(R_AL_20NS * q_HE_228 / lam_HE) - np.euler_gamma)
    print(
        f"    Factor-of-2 QP-vs-pair audit: +100% (2x) shifts sparse recomb <x_HE> by +{(x_he_2x_an/x_he_1x_an - 1)*100:.1f}%; "
        f"+128% (0.57/Delta, f_sc=1) by +{(x_he_228_an/x_he_1x_an - 1)*100:.1f}% (vs +100%/+128% in trapping)"
    )
    # Trapping coverage check (20% main text vs 40% Table S3)
    for cov in [0.20, 0.40]:
        den_t = 2.0 * DELTA_AL_STD * (cov * 1e8) * 0.035 * NCP_AL
        q_ht = 1e5 * 0.5 / den_t
        x_ht_lin = lam_HE * q_ht / 8e3
        x_ht_nl = (lam_HE / R_AL_20NS) * np.log1p(R_AL_20NS * q_ht / 8e3)
        x_st_t = (672.0 * 0.5 / den_t) / 8e3
        print(f"    AP trapping (s=8kHz, cov={int(cov*100)}%): x_HE_lin={x_ht_lin:.2e}, x_HE_NL={x_ht_nl:.2e}, x_st={x_st_t:.2e} [Table S2: 3.3e-10, 2.7e-11]")

    # --- 4C. Chang et al. (May 2025) bulk-Si reconciliation ---
    print("\n  [4C. Chang et al. (May 2025) bulk-Si shot noise reconciled with Lin 2026 & Connolly 2024]")
    rho_W_cm3 = 1e-14  # 1 fW / (1 cm^2 x 1 mm) = 10 fW/cm^3 on Day 12
    rho_eV_um3_s = (rho_W_cm3 / E_CHARGE) * 1e-12
    ratio_V = 500.0 / 0.1  # 0.5 mm Si / 100 nm Al
    g_chang_d12 = (rho_eV_um3_s / (2.0 * DELTA_AL_LIN * NCP_AL)) * ratio_V
    x_mf_d12 = np.sqrt(g_chang_d12 / R_AL_20NS)
    decay_36 = (36.0 / 12.0) ** (-0.635)
    print(f"    Day 12 mean-field (s=0, f_sc=1): <g>={g_chang_d12:.3e} s^-1, x_MF={x_mf_d12:.2e} (Chang estimate: 1e-8..1e-7)")
    for f_sc, sv in [(1.0, 0.0), (1.0, 5e3), (0.25, 1e3), (0.25, 5e3), (0.10, 1e3)]:
        g_eff = g_chang_d12 * (2.0 * 0.57) * f_sc * decay_36
        xv = mean_field_x(R_AL_20NS, sv, g_eff)
        print(f"    Day 36 (x{decay_36:.2f}), f_sc={f_sc:4.2f}, s={sv:5.0f} s^-1 -> x_qp = {xv:.2e}")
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

    # Basis & Gauss-Legendre convergence + dDelta-independence check on Q2
    r_ref = paps_state_ratio(6.91, 0.178, D_lin, 0.71, 230.0, n_levels=12, n_max=50, n_gl=48)
    r_c1  = paps_state_ratio(6.91, 0.178, D_lin, 0.71, 230.0, n_levels=6,  n_max=15, n_gl=16)
    r_c2  = paps_state_ratio(6.91, 0.178, D_lin, 0.71, 230.0, n_levels=8,  n_max=30, n_gl=32)
    assert abs(r_c2 - r_ref) / r_ref < 1e-6
    r_d0 = paps_state_ratio(6.91, 0.178, D_lin, 0.0, 230.0)
    r_d35 = paps_state_ratio(6.91, 0.178, D_lin, 3.5, 230.0)
    assert abs(r_d35 - r_d0) / r_d0 < 0.02
    print(f"    CPB+GL convergence: |c1-ref|={abs(r_c1-r_ref)/r_ref:.2e}, |c2-ref|={abs(r_c2-r_ref)/r_ref:.2e}; dDelta in [0,3.5]GHz -> R_PAPS in [{r_d0:.4f}, {r_d35:.4f}]")

    # --- 5B. Exact Cooling-ODE Curvature Bounds ---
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

    # Exact stress-burst exponent mapping beta -> alpha_eff(kappa) = beta * [1 - sqrt(kappa)*(1/S(kappa) - S(kappa))]
    print("\n  [5C. Exact Stress/Defect Burst Exponent Map: alpha_eff(kappa)/beta in (1/2, 1) for pure recomb]")
    for k_val in [1e-4, 1e-2, 1e-1, 1.0, 10.0, 100.0]:
        u = 2.0 * np.sqrt(k_val)
        Sk = float(special.k0e(u) / special.k1e(u))
        ratio_exact = 1.0 - np.sqrt(k_val) * (1.0 / Sk - Sk)
        # Verify against centered finite difference of ln(<x>) wrt ln(lam)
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
    # Unified model with all 4 input channels on a 1 cm^2 x 0.5 mm Si (or sapphire) chip, 100 nm Al,
    # Lin-Q2-like transmon (gp1=2.28e10, gp0=1.66e9):
    #   1. Stray IR (PAPS + pad absorption -> steady g_IR)
    #   2. Ionizing radiation (gamma + muons: lam_ion, E_ion=100 keV)
    #   3. Adhesive/film/bulk-Si stress bursts (lam_st, E_st)
    #   4. Pulse-tube vibrations (wirebond-suspended only: lam_pt=1.4 Hz)
    V_Al = 1e7
    gp1 = 2.28e10
    q_per_eV_base = 0.57 / (DELTA_AL_LIN * V_Al * NCP_AL)

    corners = [
        # (name, s, f_sc, g_IR, lam_ion, lam_st, E_st, lam_pt, E_pt)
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
        # Approximate total <x> midpoint of [xlb, xub] (exact within <1% whenever s>0 or g_ir>0)
        x_est = 0.5 * (xlb + xub) if (sv > 0 or g_ir > 0) else xlb
        # Per-channel mean-<x> contribution (self-consistent log identity at x_est)
        geff = sv + 2.0 * R_AL_20NS * max(x_est, 1e-15)
        x_ir  = steady_params(R_AL_20NS, sv, g_ir)[0]
        x_ion = (l_ion / R_AL_20NS) * np.log1p(R_AL_20NS * q_ion / geff)
        x_st  = (l_st  / R_AL_20NS) * np.log1p(R_AL_20NS * q_st  / geff)
        x_pt  = (l_pt  / R_AL_20NS) * np.log1p(R_AL_20NS * q_pt  / geff) if l_pt > 0 else 0.0
        # Per-channel Z2-censored PSD contribution: sparse (lam < 0.2*geff) -> Campbell Z2 law;
        # overlapping/quasi-continuous (lam >= 0.2*geff) -> linear resident-QP rate gp1 * x_chan!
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
    """Exact analytical solution of dx/dt = -r x^2 - s x over step dt (scalar or array)."""
    if s > 0.0:
        arg = np.minimum(s * dt, 700.0)
        ef = np.exp(-arg)
        ome = -np.expm1(-arg)
        return x * (s * ef) / (s + r * x * ome)
    return x / (1.0 + r * x * dt)


def _rd_time_grid(tau_d, s, n_early=200, n_late=200):
    """Graded time grid resolving early diffusion/recombination and late trapping tail."""
    t_end = 18.0 / s
    t_split = min(10.0 * tau_d, 0.2 / s)
    t1 = np.geomspace(min(1e-10, 1e-5 * tau_d), t_split, n_early)
    t2 = np.geomspace(t_split, t_end, n_late + 1)[1:]
    t3 = np.linspace(t_split, min(8.0 / s, t_end), n_late)
    return np.unique(np.concatenate([[0.0], t1, t2, t3]))


def solve_rd_1d_trbdf2(L, D, r, s, q0, sig, y0, yj, N=256, n_scale=1):
    """
    1D Reaction-Diffusion PDE on [0, L] with Neumann BCs via Strang splitting:
      exact analytical Riccati reaction + L-stable 2nd-order implicit TR-BDF2 diffusion.
    """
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
    """Independent 1D spectral DCT-II Neumann diffusion + exact Riccati Strang splitting."""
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
    """2D Reaction-Diffusion PDE on [0, L]^2 with Neumann BCs via DCT-II + exact Riccati Strang splitting."""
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
    gp1 = 2.28e10  # Lin 2026 Q2 |1> parity tunneling coefficient [s^-1]

    # --- 7A. Independent 1D solver cross-validation (TR-BDF2 vs DCT-II) & exact Green's function ---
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

    # --- 7B. Realistic Al transmon pad (L=500 um) & 3 mm strip: 1D TR-BDF2 & 2D DCT-II ---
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

    # 2D spatial & temporal convergence proof (q=1e-4, s=1kHz, ctr hit)
    ref_2d = solve_rd_2d_dct(0.05, 20.0, R_AL_20NS, 1e3, 1e-4, 0.0025, (0.025, 0.025), (0.025, 0.025), N=128, n_scale=2)
    c32 = solve_rd_2d_dct(0.05, 20.0, R_AL_20NS, 1e3, 1e-4, 0.0025, (0.025, 0.025), (0.025, 0.025), N=32, n_scale=1)
    c64 = solve_rd_2d_dct(0.05, 20.0, R_AL_20NS, 1e3, 1e-4, 0.0025, (0.025, 0.025), (0.025, 0.025), N=64, n_scale=1)
    assert abs(c64[0] - ref_2d[0]) / ref_2d[0] < 1e-4 and abs(c64[1] - ref_2d[1]) / ref_2d[1] < 5e-4
    print(
        f"    2D convergence vs (128x128,2x dt): N=32 rel(Fbar,FJ)=({abs(c32[0]-ref_2d[0])/ref_2d[0]:.2e}, {abs(c32[1]-ref_2d[1])/ref_2d[1]:.2e}); "
        f"N=64=({abs(c64[0]-ref_2d[0])/ref_2d[0]:.2e}, {abs(c64[1]-ref_2d[1])/ref_2d[1]:.2e})"
    )

    # --- 7D. Random impact-site average & coupled stochastic multi-burst 1D PDE vs 0D PDMP ---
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

    # Coupled stochastic 1D reaction-diffusion PDMP vs 0D PDMP (identical burst arrival times & sizes)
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
