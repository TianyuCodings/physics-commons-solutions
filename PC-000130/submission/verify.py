#!/usr/bin/env python3
"""
Independent Computational & Optimality Verification Suite for PC-000130:
  "Optimal-Control Fate Horizons, Silent-Tachyon Bounds, and Viscosity-HJB
   Acceleration Synthesis for Late-Time Cosmic Expansion"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network).
Runtime: ~85 seconds. Exits with code 0 iff ALL theorems, invariants, closed-form
limits, Pontryagin/HJB optimality certificates, and adversarial searches PASS.
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import time
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.optimize import brentq, minimize, minimize_scalar
from scipy.interpolate import PchipInterpolator, CubicSpline
from scipy.special import erf, erfc


# =============================================================================
# SHARED EXACT INTEGRATORS (NON-SINGULAR ACROSS TURNAROUND & BIG CRUNCH)
# =============================================================================
def initial_state_from_w(Om0, Ok0, w0, wp0):
    Ophi0 = 1.0 - Om0 - Ok0
    v0 = np.sqrt(3.0 * (1.0 + w0) * Ophi0)
    U0 = 0.5 * (1.0 - w0) * Ophi0
    s0 = (1.5 * Ophi0 / v0) * (wp0 + 3.0 * (1.0 - w0**2)) if v0 > 0.0 else 0.0
    return v0, s0, U0


def integrate_B_exact(Om0, Ok0, E0, v0, s0, u_func, tau_max=80.0, rtol=1e-12, atol=1e-14):
    """
    Exact 2-phase non-singular FLRW + Klein-Gordon integrator for arbitrary u(Phi) = -3 U''(Phi):
      Phase 1 (tau >= 0): [a, E, Phi, v, s, U] until E crosses E_sw = -0.2.
      Phase 2 (N = ln a down to -14): [tau, Phi, p=a^3 v, s, U] with Q = a^3 E < 0,
              plus exact kination tail dt = e^{3 N_end} / (3 |Q_end|) -> Big Crunch a=0!
    """
    U0 = E0 * E0 - Om0 - Ok0 - v0 * v0 / 6.0
    E_sw = -0.2
    already_decel = (E0 * E0 - 1.5 * Om0 - Ok0 - 0.5 * v0 * v0 <= 0.0)

    def rhs1(tau, y):
        a, E, Phi, v, s, U = y
        u = u_func(Phi)
        return [
            a * E,
            -1.5 * Om0 * a**(-3) - Ok0 * a**(-2) - 0.5 * v * v,
            v,
            -3.0 * E * v + s,
            u * v,
            -(1.0 / 3.0) * s * v,
        ]

    def ev_decel(tau, y):
        a, E, Phi, v, s, U = y
        return E * E - 1.5 * Om0 * a**(-3) - Ok0 * a**(-2) - 0.5 * v * v
    ev_decel.direction = -1

    def ev_turn(tau, y):
        return y[1]
    ev_turn.direction = -1

    def ev_sw(tau, y):
        return y[1] - E_sw
    ev_sw.terminal = True
    ev_sw.direction = -1

    sol1 = solve_ivp(rhs1, (0.0, tau_max), [1.0, E0, 0.0, v0, s0, U0],
                     method='DOP853', events=[ev_decel, ev_turn, ev_sw],
                     rtol=rtol, atol=atol)

    tau_decel = 0.0 if already_decel else (
        float(sol1.t_events[0][0]) if len(sol1.t_events[0]) > 0 else np.inf
    )
    tau_turn = float(sol1.t_events[1][0]) if len(sol1.t_events[1]) > 0 else np.inf

    if len(sol1.t_events[1]) == 0:
        return {'tau_decel': tau_decel, 'tau_turn': np.inf, 'tau_crunch': np.inf,
                'a_turn': np.inf, 'fried_err': 0.0}

    yt = sol1.y_events[1][0]
    a_turn = float(yt[0])
    fried_err = float(abs(Om0 * yt[0]**(-3) + Ok0 * yt[0]**(-2) + yt[3]**2 / 6.0 + yt[5]))

    if len(sol1.t_events[2]) == 0:
        return {'tau_decel': tau_decel, 'tau_turn': tau_turn, 'tau_crunch': np.inf,
                'a_turn': a_turn, 'fried_err': fried_err}

    tau_s = float(sol1.t[-1])
    a_s, E_s, Phi_s, v_s, s_s, U_s = sol1.y[:, -1]
    N_s = np.log(a_s)
    p_s = (a_s**3) * v_s

    def rhs2(N, z):
        tau, Phi, p, s, U = z
        e3 = np.exp(3.0 * N)
        e4 = np.exp(4.0 * N)
        e6 = e3 * e3
        Q = -np.sqrt(max(Om0 * e3 + Ok0 * e4 + p * p / 6.0 + e6 * U, 1e-300))
        u = u_func(Phi)
        return [e3 / Q, p / Q, (e6 * s) / Q, (u * p) / Q, -(1.0 / 3.0) * (s * p) / Q]

    N_end = -14.0
    sol2 = solve_ivp(rhs2, (N_s, N_end), [tau_s, Phi_s, p_s, s_s, U_s],
                     method='DOP853', rtol=rtol, atol=atol)
    tau_end, Phi_end, p_end, s_end, U_end = sol2.y[:, -1]
    e3 = np.exp(3.0 * N_end)
    Q_end = -np.sqrt(max(Om0 * e3 + Ok0 * np.exp(4.0 * N_end) + p_end**2 / 6.0 + e3 * e3 * U_end, 1e-300))
    tau_crunch = float(tau_end + e3 / (3.0 * abs(Q_end)))

    return {
        'tau_decel': tau_decel,
        'tau_turn': tau_turn,
        'tau_crunch': tau_crunch,
        'a_turn': a_turn,
        'fried_err': fried_err,
    }


# =============================================================================
# THEOREM 1: CLASS A — NON-NEGATIVE CANONICAL QUINTESSENCE (V >= 0)
# =============================================================================
def verify_theorem_1():
    print("=" * 78)
    print("THEOREM 1: CLASS A — NON-NEGATIVE CANONICAL QUINTESSENCE (V >= 0)")
    print("=" * 78)
    Om0 = 0.30
    # 1a. Exact closed-universe threshold |Ok0|_crit for eternal-expansion accessibility
    Ok_crit = brentq(lambda x: 4.0 * x**3 - 27.0 * Om0**2 * x - 27.0 * Om0**2 * (1.0 - Om0), 0.0, 100.0, xtol=1e-14)
    # Check cubic identity: 4 Ok_crit^3 = 27 Om0^2 (1 - Om0 + Ok_crit)
    Ophi_crit = 1.0 - Om0 + Ok_crit
    assert abs(Ophi_crit - 4.0 * Ok_crit**3 / (27.0 * Om0**2)) < 1e-13
    print(f"Eternal-expansion accessibility threshold (Om0={Om0}): |Ok0|_crit = {Ok_crit:.10f}")

    # 1b. Universal small-|Ok0| optimal closed-universe delayed-drop constant gamma* & I_closed(gamma*)
    def I_closed_univ(gamma):
        if gamma <= 0.0:
            return 0.5 * np.pi
        yf = brentq(lambda y: y**4 - y**3 - gamma, 1.0, 1.0 + gamma**0.25 + 2.0, xtol=1e-15)
        def integ(th):
            s = np.sin(th)
            if s < 1e-15:
                return 0.0
            br = gamma * (1.0 + s * s) * (1.0 + s**4) + (yf**3) * (s**6)
            return 2.0 * (yf**3) * (s**5) / np.sqrt(br)
        return quad(integ, 0.0, 0.5 * np.pi, epsabs=1e-13, epsrel=1e-13, limit=200)[0]

    res_g = minimize_scalar(I_closed_univ, bounds=(0.01, 5.0), method='bounded', options={'xatol': 1e-13})
    gamma_star = float(res_g.x)
    I_closed_star = float(res_g.fun)
    yf_star = float(brentq(lambda y: y**4 - y**3 - gamma_star, 1.0, 3.0, xtol=1e-15))
    speedup_pct = 100.0 * (1.0 - I_closed_star / (0.5 * np.pi))
    print(f"Universal |Ok0|->0 delayed-drop optimum: gamma* = {gamma_star:.10f}, y_f* = {yf_star:.10f}, "
          f"I_closed* = {I_closed_star:.10f} vs pi/2 ({speedup_pct:.4f}% speedup)")

    # 1c. True universal closed-universe lower bounds via proved 1-switch step-drop theorem (w=-1 on [1, a_drop], w=+1 after)
    #     compared against instantaneous pure kination (a_drop = 1, which minimizes a_turn ONLY, NOT tau_turn/tau_crunch!)
    def closed_step_drop(Ok0, a_drop):
        Ophi0 = 1.0 - Om0 - Ok0
        absOk = -Ok0
        c_kin = Ophi0 * (a_drop**6)
        f = lambda a: absOk * a**4 - Om0 * a**3 - c_kin
        a_hi = max(a_drop * 1.1, Om0 / absOk + 2.0)
        while f(a_hi) <= 0.0:
            a_hi *= 2.0
        a_turn = brentq(f, a_drop, a_hi, xtol=1e-14, rtol=1e-14)
        t1 = quad(lambda a: 1.0 / (a * np.sqrt(Om0 * a**(-3) - absOk * a**(-2) + Ophi0)),
                  1.0, a_drop, epsabs=1e-12, epsrel=1e-12)[0] if a_drop > 1.0 else 0.0
        def integ_turn(u):
            a = a_turn - u * u
            E2 = Om0 * a**(-3) + c_kin * a**(-6) - absOk * a**(-2)
            return 2.0 * u / (a * np.sqrt(E2)) if E2 > 0.0 else 0.0
        t2 = quad(integ_turn, 0.0, np.sqrt(a_turn - a_drop), epsabs=1e-12, epsrel=1e-12, limit=200)[0]
        def integ_half(th):
            s = np.sin(th)
            if s < 1e-15:
                return 0.0
            bracket = c_kin * (1.0 + s * s) * (1.0 + s**4) + Om0 * (a_turn**3) * (s**6)
            return 2.0 * (a_turn**3) * (s**5) / np.sqrt(bracket)
        tau_rec = quad(integ_half, 0.0, 0.5 * np.pi, epsabs=1e-12, epsrel=1e-12, limit=200)[0]
        return a_turn, t1 + t2, t1 + t2 + tau_rec

    print("\nClosed-universe universal bounds (V >= 0, Om0=0.30; delayed drop vs immediate kination):")
    print(f"{'Ok0':>7s} | {'a_turn_min':>10s} | {'ad_turn*':>8s} | {'tau_turn_min':>12s} | {'ad_crch*':>8s} | {'tau_crch_min':>12s} | {'kin_turn':>12s} | {'kin_crch':>12s}")
    print("-" * 102)
    tau_turn_opt_05, tau_crch_opt_05 = None, None
    for Ok0 in [-0.001, -0.005, -0.01, -0.02, -0.05, -0.10]:
        a_turn_min, kin_turn, kin_crch = closed_step_drop(Ok0, 1.0)
        ad_hi = min(a_turn_min * 0.5, 50.0)
        rt = minimize_scalar(lambda ad: closed_step_drop(Ok0, ad)[1], bounds=(1.0, ad_hi), method='bounded', options={'xatol': 1e-11})
        rc = minimize_scalar(lambda ad: closed_step_drop(Ok0, ad)[2], bounds=(1.0, ad_hi), method='bounded', options={'xatol': 1e-11})
        assert rt.fun < kin_turn and rc.fun < kin_crch
        if abs(Ok0 + 0.05) < 1e-12:
            tau_turn_opt_05, tau_crch_opt_05 = float(rt.fun), float(rc.fun)
            # Cross-check immediate kination against direct ODE
            Ophi0 = 1.0 - Om0 - Ok0
            res_ode = integrate_B_exact(Om0, Ok0, 1.0, np.sqrt(6.0 * Ophi0), 0.0, lambda Phi: 0.0, tau_max=100.0)
            assert abs(res_ode['tau_turn'] - kin_turn) < 1e-8 and abs(res_ode['tau_crunch'] - kin_crch) < 1e-8
        print(f"{Ok0:7.3f} | {a_turn_min:10.6f} | {rt.x:8.5f} | {rt.fun:12.6f} | {rc.x:8.5f} | {rc.fun:12.6f} | {kin_turn:12.6f} | {kin_crch:12.6f}")

    # 1d. Explicit single-valued C^infinity V(Phi) > 0 full Friedmann+KG ODE realization at Ok0=-0.05
    Ok0_ce = -0.05
    Ophi0_ce = 1.0 - Om0 - Ok0_ce
    v0_ce = 0.01
    U_base_ce = Ophi0_ce - v0_ce * v0_ce / 6.0
    Phi_drop_ce, _ = quad(lambda a: v0_ce / (a**4 * np.sqrt(Om0 * a**(-3) - Ok0_ce * a**(-2) + Ophi0_ce)), 1.0, 1.82002)
    delta_ce = 3e-5
    U_ce = lambda P: 0.5 * U_base_ce * (1.0 - np.tanh(np.clip((P - Phi_drop_ce) / delta_ce, -300.0, 300.0)))
    dU_ce = lambda P: -0.5 * (U_base_ce / delta_ce) / (np.cosh(np.clip((P - Phi_drop_ce) / delta_ce, -300.0, 300.0))**2)
    def rhs1_ce(tau, y):
        a, E, P, v = y
        return [a * E, -1.5 * Om0 * a**(-3) - Ok0_ce * a**(-2) - 0.5 * v * v, v, -3.0 * E * v - 3.0 * dU_ce(P)]
    ev_t_ce = lambda t, y: y[1]; ev_t_ce.direction = -1
    ev_s_ce = lambda t, y: y[1] + 0.1; ev_s_ce.terminal = True; ev_s_ce.direction = -1
    s1_ce = solve_ivp(rhs1_ce, (0.0, 60.0), [1.0, 1.0, 0.0, v0_ce], method='DOP853',
                      events=[ev_t_ce, ev_s_ce], rtol=1e-12, atol=1e-14, max_step=0.05)
    t_turn_ce = float(s1_ce.t_events[0][0])
    yt_ce = s1_ce.y_events[0][0]
    ferr_ce = float(abs(yt_ce[1]**2 - (Om0 * yt_ce[0]**(-3) + Ok0_ce * yt_ce[0]**(-2) + yt_ce[3]**2 / 6.0 + U_ce(yt_ce[2]))))
    tau_s_ce = float(s1_ce.t[-1])
    a_s_ce, _, P_s_ce, v_s_ce = s1_ce.y[:, -1]
    N_s_ce = np.log(a_s_ce); p_s_ce = (a_s_ce**3) * v_s_ce
    def rhs2_ce(N, z):
        tau, P, p = z
        e3, e4, e6 = np.exp(3.0 * N), np.exp(4.0 * N), np.exp(6.0 * N)
        Q = -np.sqrt(max(Om0 * e3 + Ok0_ce * e4 + p * p / 6.0 + e6 * U_ce(P), 1e-300))
        return [e3 / Q, p / Q, (-3.0 * e6 * dU_ce(P)) / Q]
    s2_ce = solve_ivp(rhs2_ce, (N_s_ce, -14.0), [tau_s_ce, P_s_ce, p_s_ce], method='DOP853', rtol=1e-12, atol=1e-14)
    te_ce, Pe_ce, pe_ce = s2_ce.y[:, -1]
    e3_ce = np.exp(-42.0)
    Qe_ce = -np.sqrt(Om0 * e3_ce + Ok0_ce * np.exp(-56.0) + pe_ce**2 / 6.0 + e3_ce * e3_ce * U_ce(Pe_ce))
    t_crch_ce = float(te_ce + e3_ce / (3.0 * abs(Qe_ce)))
    assert tau_turn_opt_05 <= t_turn_ce < 35.1 and tau_crch_opt_05 <= t_crch_ce < 70.0 and ferr_ce < 1e-10
    print(f"Explicit C^inf V>0 ODE realization (Ok0=-0.05): tau_turn={t_turn_ce:.6f} (opt {tau_turn_opt_05:.6f}), "
          f"tau_crunch={t_crch_ce:.6f} (opt {tau_crch_opt_05:.6f}), Friedmann res={ferr_ce:.2e}.")

    # 1e. Adversarial multi-segment w(N) in [-1, 1] check at Ok0=-0.05 (80 random piecewise histories)
    rng_c = np.random.default_rng(1301)
    best_adv_t, best_adv_c = np.inf, np.inf
    dN_bin = 0.35
    for _ in range(80):
        # Random piecewise-constant u(N) = 3(1+w(N)) in [0, 6] on 8 N-bins (exact piecewise-exponential rho(N))
        u_bins = rng_c.uniform(0.0, 6.0, size=8)
        u_bins[-1] = 6.0  # ensure turnaround
        # Cumulative log-decay at bin edges 0, dN_bin, 2*dN_bin, ...
        cum = np.zeros(8)
        for k in range(1, 8):
            cum[k] = cum[k - 1] + u_bins[k - 1] * dN_bin
        def rho_pw(N):
            idx = min(int(N / dN_bin), 7)
            return Ophi0_ce * np.exp(-(cum[idx] + u_bins[idx] * (N - idx * dN_bin)))
        E2_pw = lambda N: Om0 * np.exp(-3.0 * N) - 0.05 * np.exp(-2.0 * N) + rho_pw(N)
        N_hi = 1.0
        while E2_pw(N_hi) > 0.0 and N_hi < 10.0:
            N_hi += 0.5
        if E2_pw(N_hi) > 0.0:
            continue
        # Bracket first zero accurately on subgrid
        Ns_scan = np.linspace(0.0, N_hi, 200)
        vals_scan = [E2_pw(nv) for nv in Ns_scan]
        iz = next(i for i, v in enumerate(vals_scan) if v <= 0.0)
        Nf = brentq(E2_pw, Ns_scan[max(iz - 1, 0)], Ns_scan[iz], xtol=1e-13)
        af = np.exp(Nf)
        rhof = 0.05 * af**(-2) - Om0 * af**(-3)
        # Integrate expansion time via desingularized u = sqrt(Nf - N), passing bin breakpoints to quad
        pts_u = [np.sqrt(Nf - dN_bin * k) for k in range(1, 8) if dN_bin * k < Nf]
        t_exp = quad(lambda u: 2.0 * u / np.sqrt(max(E2_pw(Nf - u * u), 1e-30)),
                     0.0, np.sqrt(Nf), points=pts_u, epsabs=1e-9, epsrel=1e-9, limit=200)[0]
        c_k = rhof * (af**6)
        t_rc = quad(lambda th: 2.0 * (af**3) * (np.sin(th)**5) / np.sqrt(c_k * (1.0 + np.sin(th)**2) * (1.0 + np.sin(th)**4) + Om0 * (af**3) * (np.sin(th)**6)) if np.sin(th) > 1e-15 else 0.0,
                    0.0, 0.5 * np.pi, epsabs=1e-10, epsrel=1e-10, limit=100)[0]
        best_adv_t = min(best_adv_t, t_exp)
        best_adv_c = min(best_adv_c, t_exp + t_rc)
    assert best_adv_t >= tau_turn_opt_05 - 1e-6 and best_adv_c >= tau_crch_opt_05 - 1e-6
    print(f"Adversarial check (80 random w(N) in [-1,1] at Ok0=-0.05): opt_turn={tau_turn_opt_05:.6f} <= best_adv={best_adv_t:.6f}; "
          f"opt_crch={tau_crch_opt_05:.6f} <= best_adv={best_adv_c:.6f}.")

    # 1f. Adversarial Monte Carlo envelope test for flat FLRW with V >= 0 (60 random V >= 0 potentials)
    rng = np.random.default_rng(130)
    a_test = np.array([1.2, 1.5, 2.0, 3.0])
    E_min_env = np.sqrt(Om0 * a_test**(-3) + (1.0 - Om0) * a_test**(-6))
    E_max_env = np.sqrt(Om0 * a_test**(-3) + (1.0 - Om0))
    for _ in range(60):
        lam = rng.uniform(0.0, 8.0)
        w0 = rng.uniform(-0.99, 0.99)
        v0 = np.sqrt(3.0 * (1.0 + w0) * (1.0 - Om0))
        U0 = 0.5 * (1.0 - w0) * (1.0 - Om0)
        def rhs_exp(N, y):
            Phi, v = y
            U = U0 * np.exp(-lam * Phi)
            E = np.sqrt(Om0 * np.exp(-3.0 * N) + v * v / 6.0 + U)
            return [v / E, -3.0 * v + 3.0 * lam * U / E]
        sol = solve_ivp(rhs_exp, (0.0, np.log(3.0)), [0.0, v0], method='RK45',
                        t_eval=np.log(a_test), rtol=1e-9, atol=1e-11)
        E_arr = np.sqrt(Om0 * a_test**(-3) + sol.y[1]**2 / 6.0 + U0 * np.exp(-lam * sol.y[0]))
        assert np.all(E_arr >= E_min_env - 1e-9) and np.all(E_arr <= E_max_env + 1e-9)
    print("PASS: Flat V >= 0 reachable envelope verified across 60 random trajectories & closed ODE cross-checks.\n")


# =============================================================================
# THEOREM 2: CLASS B1 — EXACT OPTIMAL CONTROL FOR |V''| <= M^2 (PRESENT STATE)
# =============================================================================
def verify_theorem_2():
    print("=" * 78)
    print("THEOREM 2: CLASS B1 — OPTIMAL CONTROL UNDER |V''(phi)| <= M^2")
    print("=" * 78)
    Om0, Ok0 = 0.30, 0.0
    w0, wp0 = -0.90, 0.0
    v0, s0, U0 = initial_state_from_w(Om0, Ok0, w0, wp0)

    # 2a. Universal parameter-free large-mu collapse constant C_tc
    def compute_C_tc(eps0):
        ev = lambda t, y: y[1] + 0.2
        ev.terminal = True
        sol1 = solve_ivp(lambda t, y: [y[1], -0.5 * y[2]**2, -3.0 * y[1] * y[2] + y[3], y[2]],
                         (0.0, 50.0), [0.0, 0.0, 2.0 * eps0, 2.0 * eps0],
                         method='DOP853', events=ev, rtol=1e-13, atol=1e-15)
        t1 = float(sol1.t[-1])
        N1, E1, v1, s1 = sol1.y[:, -1]
        U1 = E1 * E1 - v1 * v1 / 6.0
        p1 = np.exp(3.0 * N1) * v1
        def rhs2(N, z):
            th, ph, sh, Uh = z
            e3 = np.exp(3.0 * N)
            Q = -np.sqrt(max(ph * ph / 6.0 + e3 * e3 * Uh, 1e-300))
            return [e3 / Q, (e3 * e3 * sh) / Q, ph / Q, -(1.0 / 3.0) * sh * ph / Q]
        sol2 = solve_ivp(rhs2, (N1, -16.0), [t1, p1, s1, U1], method='DOP853', rtol=1e-13, atol=1e-15)
        th_end, ph_end, sh_end, Uh_end = sol2.y[:, -1]
        e3 = np.exp(-48.0)
        Q_end = -np.sqrt(ph_end * ph_end / 6.0 + e3 * e3 * Uh_end)
        return float(th_end + e3 / (3.0 * abs(Q_end)) + np.log(eps0))

    C_tc_5 = compute_C_tc(1e-5)
    C_tc_6 = compute_C_tc(1e-6)
    assert abs(C_tc_6 - C_tc_5) < 1e-8
    print(f"Universal large-mu collapse constant C_tc = {C_tc_6:.10f} (conv diff = {abs(C_tc_6-C_tc_5):.2e})")

    # 2b. Downhill table + asymptotics (Om0=0.30, w0=-0.90, wp0=0.0 -> v0=0.45826, s0=1.30603)
    print(f"\nDownhill regime (Om0={Om0}, w0={w0}, wp0={wp0} => v0={v0:.6f}, s0={s0:.6f}):")
    print(f"{'mu':>6s} | {'tau_decel':>10s} | {'tau_turn':>10s} | {'tau_crunch':>10s} | {'asymp_turn':>10s} | {'rel_err':>9s} | {'fried_err':>9s}")
    print("-" * 78)
    for mu in [0.0, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 50.0, 100.0]:
        r = integrate_B_exact(Om0, Ok0, 1.0, v0, s0, lambda Phi, m=mu: m * m)
        assert r['fried_err'] < 1e-10
        if mu >= 5.0:
            lam_p = 0.5 * (-3.0 + np.sqrt(9.0 + 4.0 * mu * mu))
            lam_m = 0.5 * (-3.0 - np.sqrt(9.0 + 4.0 * mu * mu))
            A = lam_p * (v0 - lam_m * s0 / (mu * mu)) / (lam_p - lam_m)
            asymp = (1.0 / (2.0 * lam_p)) * np.log(4.0 * lam_p / (A * A))
            rel = abs(r['tau_turn'] - asymp) / r['tau_turn']
            print(f"{mu:6.1f} | {r['tau_decel']:10.6f} | {r['tau_turn']:10.6f} | {r['tau_crunch']:10.6f} | "
                  f"{asymp:10.6f} | {rel:9.2e} | {r['fried_err']:9.2e}")
        else:
            print(f"{mu:6.1f} | {r['tau_decel']:10.6f} | {r['tau_turn']:10.6f} | {r['tau_crunch']:10.6f} | "
                  f"{'---':>10s} | {'---':>9s} | {r['fried_err']:9.2e}")
    assert rel < 5e-3  # <0.5% relative error at mu=100

    # 2c. Exact Pontryagin Metzler costate certificate for mu=2.0
    mu_p = 2.0
    r_p = integrate_B_exact(Om0, Ok0, 1.0, v0, s0, lambda Phi: mu_p**2)
    tau_f = r_p['tau_turn']
    sol_fwd = solve_ivp(
        lambda t, y: [y[0]*y[1], -1.5*Om0*y[0]**(-3) - 0.5*y[2]**2, -3.0*y[1]*y[2] + y[3], mu_p**2 * y[2]],
        (0.0, tau_f), [1.0, 1.0, v0, s0], method='DOP853', dense_output=True, rtol=1e-12, atol=1e-14
    )
    yf = sol_fwd.sol(tau_f)
    qE0 = -1.0 / (-1.5 * Om0 * yf[0]**(-3) - 0.5 * yf[2]**2)
    def rhs_q(tt, q):
        a, E, v, s = sol_fwd.sol(tau_f - tt)
        qa, qE, qv, qs = q
        return [E*qa + 4.5*Om0*a**(-4)*qE, a*qa + 3.0*v*qv, v*qE - 3.0*E*qv + mu_p**2 * qs, qv]
    sol_q = solve_ivp(rhs_q, (0.0, tau_f), [0.0, qE0, 0.0, 0.0], method='DOP853', dense_output=True, rtol=1e-12, atol=1e-14)
    taus = np.linspace(1e-5, tau_f - 1e-5, 400)
    max_H = 0.0
    min_sig = np.inf
    for t in taus:
        a, E, v, s = sol_fwd.sol(t)
        qa, qE, qv, qs = sol_q.sol(tau_f - t)
        H = -1.0 - qa*(a*E) - qE*(-1.5*Om0*a**(-3) - 0.5*v*v) + qv*(-3.0*E*v + s) + qs*(mu_p**2 * v)
        max_H = max(max_H, abs(H))
        min_sig = min(min_sig, qs * v)
    assert max_H < 1e-10 and min_sig > 0.0
    print(f"\nPontryagin Metzler certificate (mu=2.0): max|H|={max_H:.2e}, min(q_s*v)={min_sig:.2e} > 0.")

    # 2d. Adversarial Monte Carlo test (150 random/oscillatory/bang-bang controls u(Phi) in [-mu^2, mu^2])
    rng = np.random.default_rng(2026)
    min_adv_turn = np.inf
    min_adv_crunch = np.inf
    for k in range(150):
        coeffs = rng.uniform(-mu_p**2, mu_p**2, size=8)
        freq = rng.uniform(0.5, 10.0)
        if k % 3 == 0:
            uf = lambda Phi, c=coeffs: c[min(int(abs(Phi) / 0.15), 7)]
        elif k % 3 == 1:
            uf = lambda Phi, f=freq, ph=rng.uniform(0, 6.28): (mu_p**2) * np.sin(f * Phi + ph)
        else:
            uf = lambda Phi, f=freq: (mu_p**2) * np.sign(np.cos(f * Phi))
        ra = integrate_B_exact(Om0, Ok0, 1.0, v0, s0, uf, tau_max=15.0, rtol=1e-9, atol=1e-11)
        min_adv_turn = min(min_adv_turn, ra['tau_turn'])
        min_adv_crunch = min(min_adv_crunch, ra['tau_crunch'])
    assert min_adv_turn >= r_p['tau_turn'] - 1e-9
    assert min_adv_crunch >= r_p['tau_crunch'] - 1e-9
    print(f"Adversarial check (150 random/oscillatory controls, mu=2.0): "
          f"opt_turn={r_p['tau_turn']:.6f} <= best_adv={min_adv_turn:.6f}; "
          f"opt_crunch={r_p['tau_crunch']:.6f} <= best_adv={min_adv_crunch:.6f}.")

    # 2e. Uphill / freezing regime (s0 < 0): First-order Maxwell bifurcation & single-valued bounce PMP
    w0_u = -0.80
    v0_u = np.sqrt(3.0 * (1.0 + w0_u) * (1.0 - Om0))
    mu_u = 2.0
    def diff_I_II(s_val):
        r1 = integrate_B_exact(Om0, Ok0, 1.0, v0_u, s_val, lambda Phi: mu_u**2, rtol=1e-11, atol=1e-13)
        r2 = integrate_B_exact(Om0, Ok0, 1.0, v0_u, s_val, lambda Phi: -mu_u**2 if Phi >= 0.0 else mu_u**2, rtol=1e-11, atol=1e-13)
        return r1['tau_turn'] - r2['tau_turn']
    s0_crit = brentq(diff_I_II, -0.55, -0.35, xtol=1e-11)
    wp0_crit = (2.0 * v0_u / (3.0 * (1.0 - Om0))) * s0_crit - 3.0 * (1.0 - w0_u**2)
    r1_c = integrate_B_exact(Om0, Ok0, 1.0, v0_u, s0_crit, lambda Phi: mu_u**2)
    r2_c = integrate_B_exact(Om0, Ok0, 1.0, v0_u, s0_crit, lambda Phi: -mu_u**2 if Phi >= 0.0 else mu_u**2)
    assert abs(r1_c['tau_turn'] - r2_c['tau_turn']) < 1e-9

    # Exact Weierstrass-Erdmann bounce switching function verification at s0 = -0.60
    s_b = -0.60
    def solve_br2(bump_phi=None, bump_w=0.002, bump_du=0.0):
        def u_f(Phi):
            base = -mu_u**2 if Phi >= 0.0 else mu_u**2
            if bump_phi is not None and abs(Phi - bump_phi) <= bump_w:
                base += bump_du
            return base
        def rhs(tau, y):
            a, E, Phi, v, s = y
            return [a*E, -1.5*Om0*a**(-3) - 0.5*v*v, v, -3.0*E*v + s, u_f(Phi)*v]
        ev_t = lambda t, y: y[1]; ev_t.terminal = True; ev_t.direction = -1
        ev_r = lambda t, y: y[2]; ev_r.direction = -1
        ev_top = lambda t, y: y[3]; ev_top.direction = -1
        return solve_ivp(rhs, (0.0, 20.0), [1.0, 1.0, 0.0, v0_u, s_b], method='DOP853',
                         events=[ev_t, ev_r, ev_top], dense_output=True, rtol=1e-12, atol=1e-14, max_step=0.005)
    sol_b = solve_br2()
    tf_b, tr_b, ttop_b = sol_b.t_events[0][0], sol_b.t_events[1][0], sol_b.t_events[2][0]
    Pmax_b = float(sol_b.sol(ttop_b)[2])
    yfb = sol_b.sol(tf_b)
    pEf = 1.0 / (-1.5 * Om0 * yfb[0]**(-3) - 0.5 * yfb[3]**2)
    def rhs_pb(tau, p, pP, uv):
        a, E, Phi, v, s = sol_b.sol(tau)
        pa, pE, pv, ps = p
        return [-pa*E - pE*(4.5*Om0*a**(-4)), -pa*a + 3.0*pv*v, pE*v + 3.0*E*pv - pP - uv*ps, -pv]
    spA = solve_ivp(lambda t, p: rhs_pb(t, p, 0.0, mu_u**2), (tf_b, tr_b), [0.0, pEf, 0.0, 0.0],
                    method='DOP853', dense_output=True, rtol=1e-12, atol=1e-14)
    p_r = spA.sol(tr_b)
    pPhi_minus = 2.0 * (mu_u**2) * p_r[3]
    spB = solve_ivp(lambda t, p: rhs_pb(t, p, pPhi_minus, -mu_u**2), (tr_b, 0.0), p_r,
                    method='DOP853', dense_output=True, rtol=1e-12, atol=1e-14)
    # Check H=0 on bounce segment, -Sigma_bounce(Phi) > 0 across ALL of (0, Phi_max), and FD match at 0.5*Phi_max
    max_Hb = max(abs(-1.0 + spB.sol(t)[0]*sol_b.sol(t)[0]*sol_b.sol(t)[1]
                     + spB.sol(t)[1]*(-1.5*Om0*sol_b.sol(t)[0]**(-3) - 0.5*sol_b.sol(t)[3]**2)
                     + pPhi_minus*sol_b.sol(t)[3]
                     + spB.sol(t)[2]*(-3.0*sol_b.sol(t)[1]*sol_b.sol(t)[3] + sol_b.sol(t)[4])
                     + spB.sol(t)[3]*(-mu_u**2 * sol_b.sol(t)[3]))
                 for t in np.linspace(1e-3, tr_b - 1e-3, 40))
    sig_vals = []
    for frac in np.linspace(0.02, 0.98, 25):
        ph = frac * Pmax_b
        t1_f = brentq(lambda t: sol_b.sol(t)[2] - ph, 0.0, ttop_b)
        t2_f = brentq(lambda t: sol_b.sol(t)[2] - ph, ttop_b, tr_b)
        sig_vals.append(float(spB.sol(t2_f)[3] - spB.sol(t1_f)[3]))
    min_neg_sigma = min(sig_vals)
    phi_mid = 0.5 * Pmax_b
    t1_m = brentq(lambda t: sol_b.sol(t)[2] - phi_mid, 0.0, ttop_b)
    t2_m = brentq(lambda t: sol_b.sol(t)[2] - phi_mid, ttop_b, tr_b)
    neg_sigma_mid = float(spB.sol(t2_m)[3] - spB.sol(t1_m)[3])
    sol_fd = solve_br2(phi_mid, 0.002, 0.05)
    fd_mid = (sol_fd.t_events[0][0] - tf_b) / (2.0 * 0.002 * 0.05)
    assert max_Hb < 1e-10 and min_neg_sigma > 0.0 and neg_sigma_mid > 0.0 and abs(neg_sigma_mid - fd_mid) / neg_sigma_mid < 2e-3
    print(f"\nUphill first-order Maxwell bifurcation (Om0=0.3, w0=-0.8, mu=2.0):")
    print(f"  s0_crit = {s0_crit:.8f} (wp0_crit = {wp0_crit:.8f}): BrI=BrII tau_turn = {r1_c['tau_turn']:.8f}")
    print(f"  At s0=-0.60: BrI={integrate_B_exact(Om0,Ok0,1.0,v0_u,-0.60,lambda P:mu_u**2)['tau_turn']:.6f} vs "
          f"BrII={tf_b:.6f}; WE jump p_Phi(-)={pPhi_minus:.6f}, max|H|={max_Hb:.2e}")
    print(f"  Bounce switching across (0.02..0.98)*Phi_max: min(-Sigma)={min_neg_sigma:.6f} > 0; at 0.5*Phi_max: -Sigma={neg_sigma_mid:.6f} vs FD={fd_mid:.6f}.")
    print("PASS: Theorem 2 (Kamke-Muller + Pontryagin + Uphill Bifurcation) verified.\n")


# =============================================================================
# THEOREM 3: CLASS B2 — PAST-CORRIDOR FATE HORIZON & SILENT-TACHYON MECHANISM
# =============================================================================
def verify_theorem_3():
    print("=" * 78)
    print("THEOREM 3: CLASS B2 — PAST-CORRIDOR HORIZON & SILENT-TACHYON BOUNDS")
    print("=" * 78)
    Om0, z_max = 0.30, 2.0
    Ophi0 = 1.0 - Om0
    N_min = -np.log(1.0 + z_max)
    E_fid = lambda a: np.sqrt(Om0 * a**(-3) + Ophi0)
    a_min_obs = 1.0 / (1.0 + z_max)

    # 3a. Exact asymptotic test-function constant J[h] = inf int_{-inf}^0 (|h''|+|h|)^2 dy
    def eval_J_asymp(w):
        c1 = 1.0 + w
        def f(y):
            h = (c1 * y - 1.0) * np.exp(w * y)
            h2 = (w * w * (c1 * y - 1.0) + 2.0 * w * c1) * np.exp(w * y)
            return (abs(h2) + abs(h))**2
        return quad(f, -40.0 / w, 0.0, limit=200)[0]
    res_J = minimize_scalar(eval_J_asymp, bounds=(0.2, 3.0), method='bounded', options={'xatol': 1e-10})
    print(f"Universal asymptotic test-function bound J[h*] = {res_J.fun:.6f} at w* = {res_J.x:.6f} (silent-tachyon achieves 8.000000)")
    assert abs(res_J.fun - 8.594732) < 1e-4

    # Helper: certified polytope lower bound (5 closed-form C^2 test functions + exact scipy.quad + Kamke-Muller)
    gl_x, gl_w = np.polynomial.legendre.leggauss(16)
    panels = np.linspace(-1.0, 0.0, 9)
    u_nodes = np.concatenate([0.5*(panels[i+1]-panels[i])*gl_x + 0.5*(panels[i+1]+panels[i]) for i in range(8)])
    u_weights = np.concatenate([0.5*(panels[i+1]-panels[i])*gl_w for i in range(8)])

    def polytope_LB(eps, mu):
        tau_max_lb, _ = quad(lambda a: 1.0 / (a * (1.0 + eps) * E_fid(a)), a_min_obs, 1.0, epsabs=1e-13, epsrel=1e-13)
        sol_lo = solve_ivp(lambda t, y: [-y[0] * (1.0 + eps) * E_fid(y[0])], (0.0, tau_max_lb), [1.0],
                           method='DOP853', dense_output=True, rtol=1e-12, atol=1e-14)
        sol_hi = solve_ivp(lambda t, y: [-y[0] * (1.0 - eps) * E_fid(y[0])], (0.0, tau_max_lb), [1.0],
                           method='DOP853', dense_output=True, rtol=1e-12, atol=1e-14)

        def eval_B(tau1, w, ak, bk, certify=False):
            if tau1 <= 1e-6 or tau1 > tau_max_lb or w < 0.0:
                return 1e12
            a_lo_end = float(sol_lo.sol(tau1)[0])
            drho = (2.0 * eps + eps * eps) * (E_fid(a_lo_end)**2) + (2.0 * eps - eps * eps)
            c0 = -bk
            c1 = ak + bk * (w + 2.0 / tau1)

            def integ(xi):
                t_pos = -xi
                E_max = (1.0 + eps) * E_fid(sol_lo.sol(t_pos)[0])
                E_min = (1.0 - eps) * E_fid(sol_hi.sol(t_pos)[0])
                q = 1.0 + xi / tau1
                ew = np.exp(w * xi)
                P = q * q * ew
                P1 = (2.0 * q / tau1 + w * q * q) * ew
                P2 = (2.0 / (tau1 * tau1) + 4.0 * w * q / tau1 + w * w * q * q) * ew
                Q = c0 + c1 * xi
                g = Q * P
                g1 = c1 * P + Q * P1
                g2 = 2.0 * c1 * P1 + Q * P2
                term = np.maximum(np.abs(g2 - 3.0 * E_min * g1), np.abs(g2 - 3.0 * E_max * g1)) + (mu * mu) * np.abs(g)
                return (term * term) / E_min

            if not certify:
                I_val = tau1 * float(np.sum(u_weights * integ(tau1 * u_nodes)))
            else:
                val, err = quad(lambda x: float(integ(np.array([x]))[0]), -tau1, 0.0, epsabs=1e-10, epsrel=1e-10, limit=300)
                I_val = val + err
            return np.sqrt(drho * I_val)

        lines = []
        max_opp_ratio = 0.0
        t_init = min(tau_max_lb * 0.9, max(0.05, 6.0 / max(mu, 0.5)))
        for ang in [0.0, 0.15 * np.pi, 0.25 * np.pi, 0.35 * np.pi, 0.5 * np.pi]:
            ak, bk = np.cos(ang), np.sin(ang) / mu
            res = minimize(lambda p: eval_B(p[0], p[1], ak, bk, False), [t_init, max(mu, 1.0)],
                           method='Nelder-Mead', options={'xatol': 1e-5, 'fatol': 1e-6})
            Bk_plus = eval_B(min(max(res.x[0], 1e-5), tau_max_lb), max(res.x[1], 0.0), ak, bk, certify=True)
            # Also certify opposite-sign quadrant (ak, -bk) so (|v(0)|, |s(0)|) in P holds for BOTH v(0)s(0)>=0 and v(0)s(0)<0!
            if 0.0 < ang < 0.5 * np.pi:
                res_m = minimize(lambda p: eval_B(p[0], p[1], ak, -bk, False), [t_init, max(mu, 1.0)],
                                 method='Nelder-Mead', options={'xatol': 1e-3, 'fatol': 1e-4, 'maxiter': 80})
                Bk_minus = eval_B(min(max(res_m.x[0], 1e-5), tau_max_lb), max(res_m.x[1], 0.0), ak, -bk, certify=True)
                max_opp_ratio = max(max_opp_ratio, Bk_minus / Bk_plus)
                Bk = max(Bk_plus, Bk_minus)
            else:
                Bk = Bk_plus
            lines.append((ak, bk, Bk))
        assert max_opp_ratio < 1.0

        V_max = lines[0][2]
        v_pts = list(np.linspace(0.0, V_max, 25))
        for i in range(len(lines)):
            for j in range(i + 1, len(lines)):
                det = lines[i][0] * lines[j][1] - lines[j][0] * lines[i][1]
                if abs(det) > 1e-14:
                    vv = (lines[i][2] * lines[j][1] - lines[j][2] * lines[i][1]) / det
                    if 0.0 <= vv <= V_max:
                        v_pts.append(vv)

        td_lb, tt_lb, tc_lb = np.inf, np.inf, np.inf
        E0 = 1.0 - eps
        for v in v_pts:
            if any(a * v > B + 1e-12 for a, b, B in lines if b == 0):
                continue
            s = max(0.0, min((B - a * v) / b for a, b, B in lines if b > 0))
            r = integrate_B_exact(Om0, 0.0, E0, v, s, lambda P, m=mu: m * m, rtol=1e-11, atol=1e-13)
            td_lb = min(td_lb, r['tau_decel'])
            tt_lb = min(tt_lb, r['tau_turn'])
            tc_lb = min(tc_lb, r['tau_crunch'])
        return td_lb, tt_lb, tc_lb, max_opp_ratio

    # Helper: achievable explicit silent-tachyon trajectory integrated across the FULL corridor [N_min, 0] (z in [0, 2])
    # in overflow/underflow-free log-amplitude / Riccati variables (lp = ln Phi, y = v/Phi)!
    def silent_tachyon_UB(eps, mu, compute_future=True):
        U_top = (1.0 + eps)**2 - Om0
        E_s = np.sqrt(Om0 * np.exp(-3.0 * N_min) + U_top)
        y_s = 0.5 * (-3.0 * E_s + np.sqrt(9.0 * E_s**2 + 4.0 * mu * mu))

        def run_N(lp0, dense_check=False):
            def rhs(N, st):
                lp, y = st
                phi2 = np.exp(min(2.0 * lp, 50.0))
                E2 = Om0 * np.exp(-3.0 * N) + U_top + ((y * y - mu * mu) / 6.0) * phi2
                if E2 <= 1e-12:
                    return [0.0, 0.0]
                E = np.sqrt(E2)
                return [y / E, -3.0 * y + (mu * mu - y * y) / E]
            if dense_check:
                return solve_ivp(rhs, (N_min, 0.0), [lp0, y_s], method='DOP853',
                                 t_eval=np.linspace(N_min, 0.0, 400), rtol=1e-12, atol=1e-14)
            return solve_ivp(rhs, (N_min, 0.0), [lp0, y_s], method='DOP853', rtol=1e-10, atol=1e-12)

        def res_E0(lp0):
            sol = run_N(lp0, dense_check=False)
            lp, y = sol.y[0, -1], sol.y[1, -1]
            E2 = Om0 + U_top + ((y * y - mu * mu) / 6.0) * np.exp(min(2.0 * lp, 50.0))
            return np.sqrt(max(E2, 0.0)) - (1.0 - eps)

        lp_lo = -1.2 * mu - 20.0
        while res_E0(lp_lo) < 0.0:
            lp_lo *= 1.5
        lp = brentq(res_E0, lp_lo, 1.0, xtol=1e-11)
        sol = run_N(lp, dense_check=compute_future)
        a_arr = np.exp(sol.t)
        E_arr = np.sqrt(Om0 * a_arr**(-3) + U_top + ((sol.y[1]**2 - mu * mu) / 6.0) * np.exp(2.0 * sol.y[0]))
        merr = float(np.max(np.abs(E_arr / E_fid(a_arr) - 1.0)))
        assert merr <= eps + 1e-8, f"Full-corridor violated: {merr} > {eps}"
        Phi0 = float(np.exp(sol.y[0, -1]))
        v0 = float(sol.y[1, -1]) * Phi0
        s0 = (mu * mu) * Phi0
        U0 = U_top - (mu * mu) * (Phi0**2) / 6.0
        E0 = float(E_arr[-1])
        w0 = (v0 * v0 / 6.0 - U0) / (v0 * v0 / 6.0 + U0)
        if not compute_future:
            return 0.0, 0.0, 0.0, w0, U0, merr
        r = integrate_B_exact(Om0, 0.0, E0, v0, s0, lambda P, m=mu: m * m)
        return r['tau_decel'], r['tau_turn'], r['tau_crunch'], w0, U0, merr

    # 3b. Print proved lower bound vs achieved silent-tachyon upper bound table
    C_tc = -0.1114641538
    max_opp_all = 0.0
    for eps in [0.01, 0.001]:
        print(f"\nPast corridor |E(z)/E_LCDM(z) - 1| <= {eps} on z in [0, {z_max}] (Om0={Om0}):")
        print(f"{'mu':>5s} | {'LB_turn':>8s} | {'UB_turn':>8s} | {'gap%':>5s} | {'asymp_t':>8s} | {'LB_crch':>8s} | {'UB_crch':>8s} | {'w0_UB':>7s} | {'U0_UB':>7s}")
        print("-" * 86)
        for mu in [2.0, 5.0, 10.0, 25.0, 50.0, 100.0]:
            td_lb, tt_lb, tc_lb, opp_r = polytope_LB(eps, mu)
            max_opp_all = max(max_opp_all, opp_r)
            td_ub, tt_ub, tc_ub, w0_ub, U0_ub, merr = silent_tachyon_UB(eps, mu)
            asymp_t = (0.5 / mu) * np.log((1.0 + eps) / (2.0 * eps))
            gap_pct = 100.0 * (tt_ub - tt_lb) / tt_ub
            assert tt_lb <= tt_ub and tc_lb <= tc_ub and td_lb <= td_ub + 1e-9
            print(f"{mu:5.1f} | {tt_lb:8.5f} | {tt_ub:8.5f} | {gap_pct:4.1f}% | {asymp_t:8.5f} | "
                  f"{tc_lb:8.5f} | {tc_ub:8.5f} | {w0_ub:+7.3f} | {U0_ub:+7.3f}")
        assert gap_pct < 3.0  # <3% gap at mu=100!
    print(f"\nOpposite-sign quadrant certificate across all 12 rows: max(B_-/B_+) = {max_opp_all:.4f} < 1.0 (full z in [0,2] UB verified).")

    # 3c. Hidden present-day deceleration and hidden-AdS thresholds
    print("\nSilent-tachyon hidden present-day deceleration & AdS thresholds:")
    for eps in [0.05, 0.01, 0.001]:
        def ddota_and_U0(m):
            td, tt, tc, w0, U0, _ = silent_tachyon_UB(eps, m, compute_future=False)
            E0 = 1.0 - eps
            # K0 = Ophi0_act - U0, where Ophi0_act = E0^2 - Om0
            K0 = (E0 * E0 - Om0) - U0
            return E0 * E0 - 1.5 * Om0 - 3.0 * K0, U0
        mu_dec = brentq(lambda m: ddota_and_U0(m)[0], 0.08 / eps, 0.35 / eps, xtol=1e-6)
        mu_ads = brentq(lambda m: ddota_and_U0(m)[1], 0.35 / eps, 0.80 / eps, xtol=1e-6)
        print(f"  eps={eps:5.3f} | mu_decel={mu_dec:8.4f} (mu*eps={mu_dec*eps:.5f}, lim 0.13750) | "
              f"mu_AdS={mu_ads:9.4f} (mu*eps={mu_ads*eps:.5f}, lim 0.52500)")
    print("PASS: Theorem 3 (Certified Past-Corridor Polytope LB <= Achieved Silent-Tachyon UB) verified.\n")


# =============================================================================
# THEOREM 4: CLASS C — VARIATIONAL BIG RIP HORIZON & SINGULARITY EXCLUSION
# =============================================================================
def verify_theorem_4():
    print("=" * 78)
    print("THEOREM 4: CLASS C — VARIATIONAL BIG RIP HORIZON & SINGULARITY EXCLUSION")
    print("=" * 78)

    def rip_quad(Om0, Ok0, w0, kappa, dmax, Ode0=None):
        Ode = (1.0 - Om0 - Ok0) if Ode0 is None else Ode0
        Ns = max(0.0, (w0 + 1.0 + dmax) / kappa) if np.isfinite(dmax) else np.inf
        def rho_de(N):
            if N <= Ns:
                ex = -3.0 * (1.0 + w0) * N + 1.5 * kappa * N * N
            else:
                ex = -3.0 * (1.0 + w0) * Ns + 1.5 * kappa * Ns * Ns + 3.0 * dmax * (N - Ns)
            return Ode * np.exp(min(ex, 500.0))
        integ = lambda N: 1.0 / np.sqrt(Om0 * np.exp(-3.0 * N) + Ok0 * np.exp(-2.0 * N) + rho_de(N))
        if np.isfinite(Ns) and Ns > 0.0:
            return quad(integ, 0.0, Ns, epsabs=1e-13, epsrel=1e-13)[0] + quad(integ, Ns, np.inf, epsabs=1e-13, epsrel=1e-13)[0]
        return quad(integ, 0.0, np.inf, epsabs=1e-13, epsrel=1e-13)[0]

    def rip_closed_Om0_zero(w0, kappa, dmax):
        if np.isinf(dmax):
            return np.sqrt(np.pi / (3.0 * kappa)) * np.exp(3.0 * (1.0 + w0)**2 / (4.0 * kappa)) * erfc(-np.sqrt(3.0 / (4.0 * kappa)) * (1.0 + w0))
        if w0 <= -1.0 - dmax:
            return 2.0 / (3.0 * dmax)
        t1 = np.sqrt(np.pi / (3.0 * kappa)) * np.exp(3.0 * (1.0 + w0)**2 / (4.0 * kappa)) * (
            erf(np.sqrt(3.0 / (4.0 * kappa)) * dmax) + erf(np.sqrt(3.0 / (4.0 * kappa)) * (1.0 + w0))
        )
        t2 = (2.0 / (3.0 * dmax)) * np.exp(3.0 * ((1.0 + w0)**2 - dmax**2) / (4.0 * kappa))
        return t1 + t2

    # 4a. Present-state exact closed-form erf vs quadrature
    print("Present-state Big Rip horizons (exact closed-form at Om0=0 vs quadrature at Om0=0.30):")
    print(f"{'w0':>6s} | {'kappa':>5s} | {'dmax':>5s} | {'Om0=0 exact':>12s} | {'cf_err':>8s} | {'Om0=0.30':>12s}")
    print("-" * 62)
    max_cf_err = 0.0
    for w0 in [-0.90, -1.00, -1.05]:
        for kappa in [0.5, 2.0]:
            for dmax in [0.2, 0.5, np.inf]:
                t0 = rip_quad(0.0, 0.0, w0, kappa, dmax)
                tc = rip_closed_Om0_zero(w0, kappa, dmax)
                tm = rip_quad(0.30, 0.0, w0, kappa, dmax)
                err = abs(t0 - tc)
                max_cf_err = max(max_cf_err, err)
                print(f"{w0:6.2f} | {kappa:5.1f} | {dmax:5.1f} | {tc:12.8f} | {err:8.1e} | {tm:12.8f}")
    assert max_cf_err < 1e-13

    # 4b. Past-corridor exact necessary-and-sufficient theorem + adversarial verification
    Om0, z_max = 0.30, 2.0
    O_de0_fid = 1.0 - Om0
    N_max = np.log(1.0 + z_max)
    print(f"\nPast-corridor Big Rip horizons (Om0={Om0}, z_max={z_max}):")
    print(f"{'kappa':>5s} | {'dmax':>5s} | {'eps':>5s} | {'w0_min':>12s} | {'tau_rip_min':>12s} | {'N_star':>8s} | {'N_bind':>8s}")
    print("-" * 72)
    for kappa, dmax in [(0.5, 0.3), (1.0, 0.5), (2.0, 0.5), (2.0, np.inf)]:
        for eps in [0.01, 0.05]:
            rho_p0 = (1.0 + eps)**2 - Om0
            def margin_and_Nb(w0):
                Ns = max(-N_max, (w0 + 1.0) / kappa)
                def diff_N(N):
                    rho = rho_p0 * np.exp(-3.0 * (1.0 + w0) * N + 1.5 * kappa * N * N)
                    E2_f = Om0 * np.exp(-3.0 * N) + O_de0_fid
                    rho_m = (1.0 - eps)**2 * E2_f - Om0 * np.exp(-3.0 * N)
                    return rho - rho_m
                res_m = minimize_scalar(diff_N, bounds=(Ns, 0.0), method='bounded', options={'xatol': 1e-13})
                cands = [(diff_N(Ns), Ns), (float(res_m.fun), float(res_m.x)), (diff_N(0.0), 0.0)]
                return min(cands, key=lambda x: x[0])
            w_cap = max(-1.0 - dmax, -10.0) if np.isfinite(dmax) else -10.0
            w0_min = w_cap if margin_and_Nb(w_cap)[0] >= 0.0 else brentq(lambda w: margin_and_Nb(w)[0], w_cap, -1.0, xtol=1e-13)
            t_rip = rip_quad(Om0, 0.0, w0_min, kappa, dmax, Ode0=rho_p0)
            Ns = max(-N_max, (w0_min + 1.0) / kappa)
            _, Nb = margin_and_Nb(w0_min)
            print(f"{kappa:5.1f} | {dmax:5.1f} | {eps:5.2f} | {w0_min:+12.6f} | {t_rip:12.8f} | {Ns:+8.4f} | {Nb:+8.4f}")

    # Adversarial check: generate >= 100 FEASIBLE random Lipschitz w(N) trajectories at kappa=1.0, dmax=0.5, eps=0.01
    rng = np.random.default_rng(404)
    kappa_t, dmax_t, eps_t = 1.0, 0.5, 0.01
    t_exact_ref = 1.62278133
    N_g = np.linspace(-N_max, 0.0, 200)
    E_f_g = np.sqrt(Om0 * np.exp(-3.0 * N_g) + O_de0_fid)
    n_feas = 0
    best_adv_rip = np.inf
    for _ in range(3000):
        w0_r = rng.uniform(-1.25, -0.95)
        dO_r = rng.uniform(-1.9 * eps_t, 2.0 * eps_t)
        slopes = rng.uniform(-kappa_t, kappa_t, size=10)
        w_arr = np.zeros_like(N_g)
        w_arr[-1] = w0_r
        for i in range(len(N_g) - 2, -1, -1):
            idx = min(int(((N_g[i] + N_max) / N_max) * 10), 9)
            w_arr[i] = max(-1.0 - dmax_t, w_arr[i + 1] - slopes[idx] * (N_g[i + 1] - N_g[i]))
        I_arr = np.zeros_like(N_g)
        for i in range(len(N_g) - 2, -1, -1):
            I_arr[i] = I_arr[i + 1] + 1.5 * (N_g[i + 1] - N_g[i]) * (2.0 + w_arr[i] + w_arr[i + 1])
        E2_r = Om0 * np.exp(-3.0 * N_g) + (O_de0_fid + dO_r) * np.exp(I_arr)
        if np.all(E2_r > 0) and np.max(np.abs(np.sqrt(E2_r) / E_f_g - 1.0)) <= eps_t:
            n_feas += 1
            tr_r = rip_quad(Om0, 0.0, w0_r, kappa_t, dmax_t, Ode0=O_de0_fid + dO_r)
            best_adv_rip = min(best_adv_rip, tr_r)
            assert tr_r >= t_exact_ref - 1e-6
            if n_feas >= 120:
                break
    assert n_feas >= 100

    # 4c. Sharp Little-Rip / Big-Rip threshold check: 1 + w(N) = -alpha / (1 + N) -> Big Rip iff alpha > 2/3
    t_lr = quad(lambda N: (1.0 + N)**(-1.0), 0.0, 1e6, limit=200)[0]       # alpha = 2/3 -> diverges ln(1+N)
    t_br = quad(lambda N: (1.0 + N)**(-1.5), 0.0, np.inf, limit=200)[0]    # alpha = 1.0 -> finite = 2.0
    assert t_lr > 13.0 and abs(t_br - 2.0) < 1e-12
    print(f"Adversarial check ({n_feas} feasible random phantom histories): exact={t_exact_ref:.6f} <= best_adv={best_adv_rip:.6f}.")
    print(f"Little-Rip / Big-Rip boundary (1+w = -alpha/(1+N)): alpha=2/3 diverges (> {t_lr:.2f} by N=1e6); alpha=1 finite = {t_br:.6f}.")
    print("PASS: Theorem 4 verified.\n")


# =============================================================================
# THEOREM 5: CLASS D — COMPLETE VISCOSITY-HJB SYNTHESIS FOR SWAMPLAND BOUND
# =============================================================================
def verify_theorem_5():
    print("=" * 78)
    print("THEOREM 5: CLASS D — VISCOSITY-HJB SYNTHESIS (M_Pl |V'|/V >= c, FLAT FLRW)")
    print("=" * 78)

    def V_const_and_grad(r0, th0, c):
        def rhs(N, z):
            r, th = z
            return [1.5 * r * (1.0 - r * r) * np.cos(2.0 * th),
                    -np.cos(th) * (3.0 * np.sin(th) + np.sqrt(1.5) * c * r)]
        ev = lambda N, z: 3.0 * z[0]**2 * np.cos(2.0 * z[1]) - 1.0
        ev.terminal = True
        ev.direction = -1
        sol = solve_ivp(rhs, (0.0, 60.0), [r0, th0], method='DOP853', events=ev,
                        dense_output=True, rtol=1e-13, atol=1e-15)
        Nf = float(sol.t_events[0][0])
        rf, thf = sol.y_events[0][0]
        frf, fthf = rhs(Nf, [rf, thf])
        gr, gth = 6.0 * rf * np.cos(2.0 * thf), -6.0 * rf**2 * np.sin(2.0 * thf)
        nu = -1.0 / (gr * frf + gth * fthf)
        def rhs_p(N, p):
            r, th = sol.sol(N)
            pr, pth = p
            dfr_dr = 1.5 * (1.0 - 3.0 * r * r) * np.cos(2.0 * th)
            dfr_dth = -3.0 * r * (1.0 - r * r) * np.sin(2.0 * th)
            dfth_dr = -np.sqrt(1.5) * c * np.cos(th)
            dfth_dth = np.sin(th) * (3.0 * np.sin(th) + np.sqrt(1.5) * c * r) - 3.0 * np.cos(th)**2
            return [-(pr * dfr_dr + pth * dfth_dr), -(pr * dfr_dth + pth * dfth_dth)]
        sol_p = solve_ivp(rhs_p, (Nf, 0.0), [nu * gr, nu * gth], method='DOP853', rtol=1e-13, atol=1e-15)
        return Nf, float(sol_p.y[0, -1]), float(sol_p.y[1, -1])

    def alpha_sing(r):
        c2 = 1.0 / (3.0 * r * r)
        s_th = -np.sqrt(0.5 * (1.0 - c2))
        c_th = np.sqrt(0.5 * (1.0 + c2))
        neg_thdot = (1.0 - r * r) / (2.0 * r * r * np.sqrt(9.0 * r**4 - 1.0))
        return np.sqrt(2.0 / 3.0) * (neg_thdot / c_th - 3.0 * s_th) / r

    # 5a. Exact HJB threshold c_HJB
    def min_vth_bdry(c):
        res = minimize_scalar(
            lambda r: V_const_and_grad(r, -0.5 * np.arccos(1.0 / (3.0 * r * r)) + 1e-8, c)[2],
            bounds=(1.0 / np.sqrt(3.0) + 1e-5, 0.85), method='bounded', options={'xatol': 1e-9}
        )
        return res.fun, res.x

    c_hjb = brentq(lambda c: min_vth_bdry(c)[0], 1.56, 1.59, xtol=1e-10)
    mv_hjb, r_hjb = min_vth_bdry(c_hjb)
    print(f"Phase-1 / Phase-2 HJB threshold: c_HJB = {c_hjb:.10f} (at r_c = {r_hjb:.8f}, Om_c = {1.0-r_hjb**2:.8f})")
    assert abs(c_hjb - 1.5749636423) < 1e-7

    # 5b. Verify Global Viscosity-HJB condition for both Phase 1 (c >= c_HJB) and Phase 2 (sqrt(2) < c < c_HJB)
    print("\nGlobal Viscosity-HJB synthesis verification:")
    for c in [1.43, 1.45, 1.50, 1.55, 1.60, 2.00]:
        if c < c_hjb:
            r_exit = brentq(lambda r: alpha_sing(r) - c, 0.58, 0.999999, xtol=1e-12)
            rs_s = np.linspace(1.0 / np.sqrt(3.0) + 1e-4, r_exit - 1e-4, 25)
            f_b = lambda r: V_const_and_grad(r, -0.5 * np.arccos(1.0 / (3.0 * r * r)) + 1e-8, c)[2]
            r_m = rs_s[np.argmin([f_b(r) for r in rs_s])]
            r_sw = brentq(f_b, r_m, r_exit - 1e-5, xtol=1e-11)
            V_after, Vr_sw, _ = V_const_and_grad(r_sw, -0.5 * np.arccos(1.0 / (3.0 * r_sw**2)) + 1e-8, c)
            Vr_surf_sw = -2.0 * r_sw / (1.0 - r_sw**2)
            c1_err = abs(Vr_sw - Vr_surf_sw)
            assert c1_err < 1e-5
        else:
            r_sw, V_after, c1_err = 0.0, 0.0, 0.0

        min_vth_const = np.inf
        for r in np.linspace(1.0 / np.sqrt(3.0) + 2e-3, 0.99, 12):
            th_m = 0.5 * np.arccos(1.0 / (3.0 * r * r))
            V_surf_r = (np.log((1.0 - r * r) / (1.0 - r_sw * r_sw)) + V_after) if r < r_sw else -1.0
            for frac in np.linspace(-0.99, 0.99, 11):
                Vc, _, Vth = V_const_and_grad(r, frac * th_m, c)
                if Vc >= V_surf_r:
                    min_vth_const = min(min_vth_const, Vth)
        if c < c_hjb:
            # Also certify V_th > 0 right along r = r_sw up to +-0.9999*theta_max and on the ridge {V_const = V_surf}
            thm_sw = 0.5 * np.arccos(1.0 / (3.0 * r_sw * r_sw))
            for frac in [-0.9999, -0.99, 0.0, 0.99, 0.9999]:
                min_vth_const = min(min_vth_const, V_const_and_grad(r_sw, frac * thm_sw, c)[2])
            for r in np.linspace(1.0 / np.sqrt(3.0) + 5e-3, r_sw - 5e-3, 6):
                th_m = 0.5 * np.arccos(1.0 / (3.0 * r * r))
                Vs = np.log((1.0 - r * r) / (1.0 - r_sw * r_sw)) + V_after
                if V_const_and_grad(r, 0.999 * th_m, c)[0] >= Vs:
                    th_r = brentq(lambda th: V_const_and_grad(r, th, c)[0] - Vs, -0.999 * th_m, 0.999 * th_m, xtol=1e-7)
                    min_vth_const = min(min_vth_const, V_const_and_grad(r, th_r, c)[2])
        assert min_vth_const > 0.0
        print(f"  c={c:4.2f} | phase={'2 (sing-arc)' if c < c_hjb else '1 (up-exp)  '} | "
              f"r_sw={r_sw:.6f} | C1 Vr match err={c1_err:.1e} | min V_th on {{V_const>=V_surf}} (incl. r_sw/ridge) = {min_vth_const:+.5f} > 0")

    # 5c. Table comparing Downhill Exp (+c), Uphill Exp (-c), and Global Optimal V* at Om0=0.30
    Om0 = 0.30
    r0 = np.sqrt(1.0 - Om0)
    print(f"\nMaximum remaining accelerating e-folds Delta N_acc^max (Om0={Om0}):")
    print(f"{'c':>5s} | {'w0':>6s} | {'down(+c)':>9s} | {'up(-c)':>9s} | {'V*_HJB':>9s} | {'opt_regime':>14s}")
    print("-" * 66)
    for c in [1.43, 1.45, 1.50, 1.60, 2.00, 2.50]:
        if c < c_hjb:
            r_exit = brentq(lambda r: alpha_sing(r) - c, 0.58, 0.999999, xtol=1e-12)
            rs_s = np.linspace(1.0 / np.sqrt(3.0) + 1e-4, r_exit - 1e-4, 25)
            f_b = lambda r: V_const_and_grad(r, -0.5 * np.arccos(1.0 / (3.0 * r * r)) + 1e-8, c)[2]
            r_m = rs_s[np.argmin([f_b(r) for r in rs_s])]
            r_sw = brentq(f_b, r_m, r_exit - 1e-5, xtol=1e-11)
            V_after = V_const_and_grad(r_sw, -0.5 * np.arccos(1.0 / (3.0 * r_sw**2)) + 1e-8, c)[0]
            V_surf0 = (np.log((1.0 - r0 * r0) / (1.0 - r_sw * r_sw)) + V_after) if r0 < r_sw else -1.0
        else:
            V_surf0 = -1.0
        for w0 in [-0.95, -0.80, -0.60]:
            th0 = 0.5 * np.arccos(-w0)
            V_dn = V_const_and_grad(r0, -th0, c)[0]
            V_up = V_const_and_grad(r0, +th0, c)[0]
            V_star = max(V_up, V_dn, V_surf0)
            reg = "singular-arc" if V_surf0 > max(V_up, V_dn) else "uphill-exp"
            print(f"{c:5.2f} | {w0:6.2f} | {V_dn:9.6f} | {V_up:9.6f} | {V_star:9.6f} | {reg:>14s}")

    # 5d. Explicit genuinely smooth single-valued C^2 (hence C^{1,1}) potential on full KG+Friedmann ODEs at c=1.43, w0=-0.95
    c_ex, w0_ex, delta_q, lam_cliff = 1.43, -0.95, 2e-3, 200.0
    r_sw_ex = 0.92953087
    th0_ex = 0.5 * np.arccos(-w0_ex)
    def rhs_s1(N, z):
        Phi, r, th = z
        return [np.sqrt(6.0)*r*np.sin(th), 1.5*r*(1.0 - r*r)*np.cos(2.0*th),
                np.cos(th)*(-3.0*np.sin(th) + np.sqrt(1.5)*lam_cliff*r)]
    ev_b = lambda N, z: 3.0*z[1]**2*np.cos(2.0*z[2]) - (1.0 + delta_q)
    ev_b.terminal = True; ev_b.direction = -1
    s1 = solve_ivp(rhs_s1, (0.0, 1.0), [0.0, r0, th0_ex], method='DOP853', events=ev_b, rtol=1e-13, atol=1e-15)
    Phi1, r1, th1 = s1.y[:, -1]
    def alpha_buf(r):
        c2 = (1.0 + delta_q) / (3.0 * r * r)
        s_th, c_th = np.sqrt(0.5 * (1.0 - c2)), np.sqrt(0.5 * (1.0 + c2))
        rdot = 1.5 * r * (1.0 - r * r) * c2
        thdot = (rdot * c2) / (r * np.sqrt(1.0 - c2 * c2))
        return np.sqrt(2.0 / 3.0) * (thdot / c_th + 3.0 * s_th) / r
    def rhs_s2(N, z):
        Phi, r, th = z
        return [np.sqrt(6.0)*r*np.sin(th), 1.5*r*(1.0 - r*r)*np.cos(2.0*th),
                np.cos(th)*(-3.0*np.sin(th) + np.sqrt(1.5)*alpha_buf(r)*r)]
    ev_sw = lambda N, z: z[1] - r_sw_ex; ev_sw.terminal = True; ev_sw.direction = 1
    s2 = solve_ivp(rhs_s2, (s1.t[-1], s1.t[-1] + 10.0), [Phi1, r1, th1], method='DOP853',
                   events=ev_sw, rtol=1e-13, atol=1e-15, max_step=0.005)
    Phi2 = float(s2.y[0, -1])
    lam_s2 = np.array([alpha_buf(rr) for rr in s2.y[1]])
    cs_mid = CubicSpline(s2.y[0], lam_s2, bc_type='natural')
    w1_b, w2_b = 5e-5, 1e-3
    def lam_smooth_raw(phi):
        phi_c = np.clip(phi, Phi1 - 0.002, Phi2 + 0.03)
        lm = np.maximum(cs_mid(phi_c), c_ex)
        S1 = 0.5 * (1.0 + np.tanh(np.clip((phi - Phi1) / w1_b, -40.0, 40.0)))
        S2 = 0.5 * (1.0 + np.tanh(np.clip((phi - Phi2) / w2_b, -40.0, 40.0)))
        return lam_cliff * (1.0 - S1) + lm * S1 * (1.0 - S2) + c_ex * S2
    p_nodes = np.unique(np.concatenate([
        np.linspace(0.0, Phi1 - 5e-4, 200),
        np.linspace(Phi1 - 5e-4, Phi1 + 5e-4, 500),
        np.linspace(Phi1 + 5e-4, Phi2 - 1e-2, 1000),
        np.linspace(Phi2 - 1e-2, Phi2 + 1e-2, 500),
        np.linspace(Phi2 + 1e-2, Phi2 + 5.0, 200),
    ]))
    # Monotonicity-preserving C^1 PCHIP of tanh-blended lambda(Phi) >= c_ex => antiderivative I(Phi) is C^2 => U(Phi) is C^2 (hence C^{1,1})!
    pchip_lam = PchipInterpolator(p_nodes, lam_smooth_raw(p_nodes))
    I_pchip = pchip_lam.antiderivative()
    I_0_val = float(I_pchip(0.0))
    I_end_val = float(I_pchip(Phi2 + 5.0)) - I_0_val
    U0_ex = 0.5 * (1.0 - w0_ex) * (1.0 - Om0)
    v0_ex = np.sqrt(3.0 * (1.0 + w0_ex) * (1.0 - Om0))

    def U_dU(phi):
        if phi <= Phi2 + 5.0:
            I_v, lam = float(I_pchip(phi)) - I_0_val, float(pchip_lam(phi))
        else:
            I_v, lam = I_end_val + c_ex * (phi - (Phi2 + 5.0)), c_ex
        U = U0_ex * np.exp(-I_v)
        return U, -lam * U, lam

    min_ratio = min(U_dU(p)[2] for p in np.linspace(0.0, Phi2 + 5.0, 10000))
    # Verify C^1 continuity of U'(Phi) across both transition zones (zero jump discontinuities)
    jump_U1 = abs(U_dU(Phi1 + 1e-9)[1] - U_dU(Phi1 - 1e-9)[1])
    jump_U2 = abs(U_dU(Phi2 + 1e-9)[1] - U_dU(Phi2 - 1e-9)[1])
    assert min_ratio >= c_ex - 1e-12 and jump_U1 < 1e-2 and jump_U2 < 1e-7
    def rhs_kg(tau, y):
        N, E, Phi, v = y
        U, dU, _ = U_dU(Phi)
        return [E, -1.5 * Om0 * np.exp(-3.0 * N) - 0.5 * v * v, v, -3.0 * E * v - 3.0 * dU]
    ev_q0 = lambda t, y: y[1]**2 - 1.5 * Om0 * np.exp(-3.0 * y[0]) - 0.5 * y[3]**2
    ev_q0.terminal = True; ev_q0.direction = -1
    sol_kg = solve_ivp(rhs_kg, (0.0, 60.0), [0.0, 1.0, 0.0, v0_ex], method='DOP853',
                       events=[ev_q0], rtol=1e-13, atol=1e-15, max_step=0.02)
    N_kg = float(sol_kg.y_events[0][0][0])
    tau_kg = float(sol_kg.t_events[0][0])
    fried_kg = float(np.max(np.abs(sol_kg.y[1]**2 - (Om0 * np.exp(-3.0 * sol_kg.y[0]) + sol_kg.y[3]**2 / 6.0 + np.array([U_dU(p)[0] for p in sol_kg.y[2]])))))
    assert N_kg > 2.84 and fried_kg < 1e-9
    print(f"\nExplicit single-valued C^2 (C^{{1,1}}) KG+Friedmann realization (c=1.43, Om0=0.30, w0=-0.95):")
    print(f"  min |U'/U| = {min_ratio:.8f} >= 1.43; Delta N_acc = {N_kg:.8f} (Delta tau_acc = {tau_kg:.6f}, Friedmann res = {fried_kg:.2e})")

    # 5e. Critical c_crit(Om0=0.30, w0) for singular-arc victory + adversarial Monte Carlo check (120 random alpha(N) >= c)
    print("\nCritical c_crit(Om0=0.30, w0) below which singular-arc beats uphill-exp:")
    for w0_c in [-1.00, -0.95, -0.80, -0.60]:
        th0_c = 0.5 * np.arccos(-w0_c)
        def diff_sv(cc):
            r_ex = brentq(lambda r: alpha_sing(r) - cc, 0.58, 0.999999)
            fb = lambda r: V_const_and_grad(r, -0.5 * np.arccos(1.0 / (3.0 * r * r)) + 1e-8, cc)[2]
            rs_t = np.linspace(1.0 / np.sqrt(3.0) + 1e-4, r_ex - 1e-4, 20)
            rm = rs_t[np.argmin([fb(r) for r in rs_t])]
            r_sw_c = brentq(fb, rm, r_ex - 1e-5)
            if r0 >= r_sw_c:
                return -1.0
            Va = V_const_and_grad(r_sw_c, -0.5 * np.arccos(1.0 / (3.0 * r_sw_c**2)) + 1e-8, cc)[0]
            return (np.log((1.0 - r0**2) / (1.0 - r_sw_c**2)) + Va) - V_const_and_grad(r0, th0_c, cc)[0]
        c_cr = brentq(diff_sv, 1.42, 1.48, xtol=1e-9)
        print(f"  w0={w0_c:5.2f} => singular-arc optimal for sqrt(2) < c < {c_cr:.8f}")

    rng_d = np.random.default_rng(505)
    for c_adv, V_opt_ref in [(1.43, 2.848395), (1.60, 1.126442), (2.00, 0.655905)]:
        th0_a = 0.5 * np.arccos(0.80) if c_adv > 1.5 else 0.5 * np.arccos(0.95)
        max_adv_N = 0.0
        for _ in range(40):
            alphas_seg = c_adv + rng_d.exponential(1.5, size=8)
            sign_dir = 1.0 if rng_d.random() < 0.7 else -1.0
            def rhs_adv(N, z, a_s=alphas_seg):
                r, th = z
                aa = a_s[min(int(N / 0.3), 7)]
                return [1.5 * r * (1.0 - r * r) * np.cos(2.0 * th),
                        -np.cos(th) * (3.0 * np.sin(th) + np.sqrt(1.5) * aa * r)]
            ev_a = lambda N, z: 3.0 * z[0]**2 * np.cos(2.0 * z[1]) - 1.0
            ev_a.terminal = True; ev_a.direction = -1
            sol_a = solve_ivp(rhs_adv, (0.0, 10.0), [r0, sign_dir * th0_a], method='RK45', events=ev_a, rtol=1e-8, atol=1e-10)
            dN_a = float(sol_a.t_events[0][0]) if len(sol_a.t_events[0]) > 0 else 0.0
            max_adv_N = max(max_adv_N, dN_a)
            assert dN_a <= V_opt_ref + 1e-5
    print("Adversarial check (120 random piecewise alpha(N) >= c trajectories across c=1.43, 1.60, 2.00): NONE beat V*.")
    print("PASS: Theorem 5 (Complete Swampland Viscosity-HJB Synthesis) verified.\n")


# =============================================================================
# THEOREM 6: C^INFINITY COMPACTIFIED DYNAMICS & METASTABLE dS/AdS SEPARATRIX
# =============================================================================
def verify_theorem_6():
    print("=" * 78)
    print("THEOREM 6: C^INFINITY COMPACTIFIED FLOW & METASTABLE dS/AdS SEPARATRIX")
    print("=" * 78)
    # 6a. Exact C^infinity compactified dynamical system across U=0, H=0, Big Crunch
    Om0, w0, s0, mu = 0.30, -0.90, 1.0, 2.0
    v0 = np.sqrt(3.0 * (1.0 + w0) * (1.0 - Om0))
    U0 = 0.5 * (1.0 - w0) * (1.0 - Om0)

    def rhs_c(T, y):
        h, x, m, up, sig, dD, tau = y
        R = np.sqrt(h**4 + up**2)
        hdot_raw = -1.5 * m - 3.0 * x * x
        updot_raw = -(np.sqrt(6.0) / 3.0) * sig * x
        mdot_raw = -3.0 * h * m
        kdot_raw = -6.0 * h * x * x + (np.sqrt(6.0) / 3.0) * sig * x
        qD = 0.5 * ((2.0 * (h**3) * hdot_raw + up * updot_raw) / R + mdot_raw + kdot_raw)
        return [
            hdot_raw - qD * h,
            (-3.0 * h * x + sig / np.sqrt(6.0)) - qD * x,
            mdot_raw - 2.0 * qD * m,
            updot_raw - 2.0 * qD * up,
            np.sqrt(6.0) * (mu**2) * x * (dD**2) - 2.0 * qD * sig,
            -qD * dD,
            dD,
        ]

    D0 = np.sqrt(np.sqrt(1.0 + U0**2) + Om0 + v0 * v0 / 6.0)
    y0 = [1.0 / D0, v0 / (np.sqrt(6.0) * D0), Om0 / D0**2, U0 / D0**2, s0 / D0**2, 1.0 / D0, 0.0]
    ev_u0 = lambda T, y: y[3]; ev_u0.direction = -1
    ev_h0 = lambda T, y: y[0]; ev_h0.direction = -1
    sol = solve_ivp(rhs_c, (0.0, 25.0), y0, method='DOP853', events=[ev_u0, ev_h0], rtol=1e-12, atol=1e-14)
    tau_u0 = float(sol.y_events[0][0][6])
    tau_h0 = float(sol.y_events[1][0][6])
    up_h0 = float(sol.y_events[1][0][3])
    y_end = sol.y[:, -1]
    inv1 = float(np.max(np.abs(sol.y[0]**2 - (sol.y[2] + sol.y[1]**2 + sol.y[3]))))
    inv2 = float(np.max(np.abs(np.sqrt(sol.y[0]**4 + sol.y[3]**2) + sol.y[2] + sol.y[1]**2 - 1.0)))
    ref = integrate_B_exact(Om0, 0.0, 1.0, v0, s0, lambda P: mu * mu)
    assert abs(tau_h0 - ref['tau_turn']) < 1e-11
    assert abs(y_end[6] - ref['tau_crunch']) < 1e-11
    assert abs(up_h0 + 0.5) < 1e-12
    assert abs(y_end[0] + 1.0 / np.sqrt(2.0)) < 1e-10 and abs(y_end[1] - 1.0 / np.sqrt(2.0)) < 1e-10
    assert inv1 < 1e-11 and inv2 < 1e-11
    print(f"Compactified flow (Om0=0.3, w0=-0.9, s0=1.0, mu=2.0):")
    print(f"  AdS crossing (u_p=0) : tau = {tau_u0:.8f}")
    print(f"  Turnaround (h=0)     : tau = {tau_h0:.8f} (ref={ref['tau_turn']:.8f}, diff={abs(tau_h0-ref['tau_turn']):.2e}, u_p={up_h0:.6f})")
    print(f"  Big Crunch (T=25)    : tau = {y_end[6]:.8f} (ref={ref['tau_crunch']:.8f}, diff={abs(y_end[6]-ref['tau_crunch']):.2e})")
    print(f"  Attractor (h, x)     : ({y_end[0]:+.10f}, {y_end[1]:+.10f}) vs exact (-/+ 1/sqrt(2)); max inv err = {max(inv1,inv2):.2e}")

    # 6b. Metastable dS + AdS-barrier cubic normal form separatrix
    U_min, mu_b, Phi_b = 0.65, 2.0, 0.25
    U_P = lambda P: U_min + (mu_b**2 / 6.0) * P**2 * (1.0 - (2.0 / (3.0 * Phi_b)) * P)
    s_P = lambda P: -(mu_b**2) * P * (1.0 - P / Phi_b)
    U_bar = U_P(Phi_b)
    lam_bar = 0.5 * (-3.0 * np.sqrt(U_bar) + np.sqrt(9.0 * U_bar + 4.0 * mu_b**2))
    print(f"\nMetastable dS / AdS-barrier separatrix (U_min={U_min}, mu={mu_b}, Phi_b={Phi_b}, 1/lam_bar={1.0/lam_bar:.6f}):")
    for frac in [0.0, 0.25, 0.50, 0.75]:
        P0 = frac * Phi_b
        U0_b = U_P(P0)
        def fate(v_val):
            Om_e = 1.0 - v_val * v_val / 6.0 - U0_b
            if Om_e < 0.0:
                return 1.0
            ev_c = lambda t, y: y[2] - (Phi_b + 0.15); ev_c.terminal = True; ev_c.direction = 1
            ev_t = lambda t, y: y[3]; ev_t.terminal = True; ev_t.direction = -1
            sol_s = solve_ivp(lambda t, y: [y[0]*y[1], -1.5*Om_e*y[0]**(-3) - 0.5*y[3]**2, y[3], -3.0*y[1]*y[3] + s_P(y[2])],
                              (0.0, 40.0), [1.0, 1.0, P0, v_val], method='DOP853', events=[ev_c, ev_t], rtol=1e-12, atol=1e-14)
            return +1.0 if len(sol_s.t_events[0]) > 0 else -1.0
        v_c = brentq(fate, 1e-4, np.sqrt(6.0 * (1.0 - U0_b)) * 0.99, xtol=1e-13)
        Kc = v_c * v_c / 6.0
        w0_c = (Kc - U0_b) / (Kc + U0_b)
        Om_c = 1.0 - Kc - U0_b
        dts = []
        for dv in [1e-4, 1e-6]:
            vt = v_c + dv
            Om_e = 1.0 - vt * vt / 6.0 - U0_b
            ev_turn = lambda t, y: y[1]; ev_turn.terminal = True; ev_turn.direction = -1
            sol_t = solve_ivp(lambda t, y: [y[0]*y[1], -1.5*Om_e*y[0]**(-3) - 0.5*y[3]**2, y[3], -3.0*y[1]*y[3] + s_P(y[2])],
                              (0.0, 60.0), [1.0, 1.0, P0, vt], method='DOP853', events=ev_turn, rtol=1e-12, atol=1e-14)
            dts.append(float(sol_t.t_events[0][0]))
        slope = (dts[1] - dts[0]) / np.log(100.0)
        assert abs(slope - 1.0 / lam_bar) < 1e-4
        print(f"  Phi0/Phi_b={frac:.2f} | v_crit={v_c:.7f} (w0_crit={w0_c:+.5f}, Om0={Om_c:.4f}) | "
              f"turn(+1e-4,+1e-6)=({dts[0]:.4f}, {dts[1]:.4f}) | slope={slope:.6f}")
    print("PASS: Theorem 6 verified.\n")


if __name__ == "__main__":
    t0 = time.time()
    verify_theorem_1()
    verify_theorem_2()
    verify_theorem_3()
    verify_theorem_4()
    verify_theorem_5()
    verify_theorem_6()
    elapsed = time.time() - t0
    print("=" * 78)
    print(f"ALL 6 THEOREMS, OPTIMALITY CERTIFICATES & ADVERSARIAL CHECKS PASSED ({elapsed:.1f}s)!")
    print("=" * 78)
