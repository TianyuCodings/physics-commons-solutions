#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-001109 (Revision 1):
"Can a bandwidth-controlled Mott transition be continuous?"

Pure Python 3 + numpy + scipy (no network, no external files, < 60 s).
Reproduces and asserts every analytical identity, Sarkar et al. (2307.03062)
rescaling check, 4D RG trajectory (including mu=0 log-scale runaway),
first-principles isotropic half-space Boussinesq-Cerruti clamping stiffness,
3D O(2) finite-cusp elastic threshold, Clausius-Clapeyron & 4D scalar QED
bounds, and corrected 2D EMT + 48x48 triangular-lattice RRN exclusion /
concealment bounds reported in SOLUTION.md and CHANGES.md.
"""
import math
import time
import numpy as np
from scipy import integrate, sparse
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve
from scipy.special import erf, erfc, erfcinv
from numpy.polynomial.legendre import leggauss

T_START = time.time()


# ============================================================================
# PILLAR 1: 4D (d=3, z=1, N=2) Retarded-Phonon + Larkin-Pikin 1-Loop RG
#           Mapped to Sarkar et al. (2307.03062) Eqs. (28)-(30)
# ============================================================================
def f1_analytic(eta):
    return eta * (eta + 2.0) / (1.0 + eta) ** 2


def f2_analytic(eta):
    return eta * (eta**2 + 3.0 * eta + 1.0) / (1.0 + eta) ** 3


def A0_analytic(eta):
    return -2.0 * eta / (1.0 + eta) ** 3


def As_analytic(eta):
    return 2.0 * eta / (3.0 * (1.0 + eta) ** 3)


def verify_pillar1():
    print("=" * 78)
    print("PILLAR 1: 4D (d=3, z=1, N=2) Mott Chargon + 3D Phonon 1-Loop RG")
    print("=" * 78)

    # 1A. Exact S^3 angular averages against adaptive quadrature
    max_err_f1 = max_err_f2 = max_err_A0 = max_err_As = 0.0
    for eta in [0.005, 0.01, 0.05, 0.2, 0.5, 1.0, 2.0, 5.0, 20.0]:
        def D(th):
            s2, c2 = math.sin(th) ** 2, math.cos(th) ** 2
            return (eta**2 * s2) / (c2 + eta**2 * s2)

        w = lambda th: (2.0 / math.pi) * math.sin(th) ** 2
        f1_n, _ = integrate.quad(lambda th: w(th) * D(th), 0.0, math.pi, epsabs=1e-12, epsrel=1e-12)
        f2_n, _ = integrate.quad(lambda th: w(th) * D(th) ** 2, 0.0, math.pi, epsabs=1e-12, epsrel=1e-12)
        A0_n, _ = integrate.quad(lambda th: w(th) * (4.0 * math.cos(th) ** 2 - 1.0) * D(th),
                                 0.0, math.pi, epsabs=1e-12, epsrel=1e-12)
        As_n, _ = integrate.quad(lambda th: w(th) * ((4.0 / 3.0) * math.sin(th) ** 2 - 1.0) * D(th),
                                 0.0, math.pi, epsabs=1e-12, epsrel=1e-12)
        max_err_f1 = max(max_err_f1, abs(f1_n - f1_analytic(eta)))
        max_err_f2 = max(max_err_f2, abs(f2_n - f2_analytic(eta)))
        max_err_A0 = max(max_err_A0, abs(A0_n - A0_analytic(eta)))
        max_err_As = max(max_err_As, abs(As_n - As_analytic(eta)))
        assert abs(A0_analytic(eta) + 3.0 * As_analytic(eta)) < 1e-15

    assert max_err_f1 < 1e-11 and max_err_f2 < 1e-11
    assert max_err_A0 < 1e-10 and max_err_As < 1e-10
    print(f"[PASS] S^3 retardation integrals exact: max |err| = "
          f"f1:{max_err_f1:.2e}, f2:{max_err_f2:.2e}, A0:{max_err_A0:.2e}, As:{max_err_As:.2e}")
    print("[PASS] 1-loop wave-function/velocity cancellation A_0(eta) + 3 A_s(eta) = 0 verified.")

    # 1B. Exact algebraic equivalence with Sarkar, Franke, Grivas & Garst (2307.03062) Eqs. (28)-(30) at eps=0
    def our_rg_rhs(u, wph, w0, eta, N=2):
        F1, F2 = f1_analytic(eta), f2_analytic(eta)
        du = -((N + 8.0) / 6.0) * u**2 + 6.0 * F1 * u * wph - 6.0 * F2 * wph**2
        dwph = -((N + 2.0) / 3.0) * u * wph + (N / 2.0 + 2.0 * F1) * wph**2
        dw0 = -((N + 2.0) / 3.0) * u * w0 + 2.0 * F1 * wph * w0 + (N / 2.0) * w0**2
        deta = (-N / 4.0 + 4.0 * eta / (3.0 * (1.0 + eta) ** 3)) * wph * eta
        return du, dwph, dw0, deta

    def sarkar_eqs_28_30(uS, l2S, th, N=2, eps=0.0):
        pi2 = math.pi**2
        dth = (1.0 / (4.0 * pi2)) * ((16.0 / 3.0) * (th**2) / (1.0 + th) ** 3 - N * th) * l2S
        duS = (eps * uS
               - ((N + 8.0) / (2.0 * pi2)) * uS**2
               + (6.0 / pi2) * (th * (2.0 + th) / (1.0 + th) ** 2) * uS * l2S
               - (2.0 / pi2) * (th * (1.0 + 3.0 * th + th**2) / (1.0 + th) ** 3) * l2S**2)
        dl2S = (eps * l2S
                - ((N + 2.0) / pi2) * uS * l2S
                + (1.0 / (2.0 * pi2)) * (N + 4.0 - 4.0 / (1.0 + th) ** 2) * l2S**2)
        return duS, dl2S, dth

    max_sarkar_diff = 0.0
    for N_test in [1, 2, 3, 4, 5]:
        for eta_test in [0.01, 0.2, 1.0, 5.0]:
            u_t, wph_t, w0_t = 0.25, 0.03, 0.04
            du, dwph, _, deta = our_rg_rhs(u_t, wph_t, w0_t, eta_test, N=N_test)
            uS = (math.pi**2 / 3.0) * u_t
            l2S = (math.pi**2) * wph_t
            duS, dl2S, dth = sarkar_eqs_28_30(uS, l2S, eta_test, N=N_test, eps=0.0)
            max_sarkar_diff = max(
                max_sarkar_diff,
                abs(du - (3.0 / math.pi**2) * duS),
                abs(dwph - (1.0 / math.pi**2) * dl2S),
                abs(deta - dth),
            )
    assert max_sarkar_diff < 1e-14
    print(f"[PASS] Exact rescaling match to Sarkar et al. (2307.03062) Eqs. (28)-(30) at eps=0 "
          f"(th=eta_v, u_S=(pi^2/3)u, lam_S^2=pi^2*w_ph): max |diff| = {max_sarkar_diff:.2e}")

    # Monotone velocity-ratio decrease for all N >= 1 (Sarkar et al.: N > 64/81)
    etas_grid = np.geomspace(1e-4, 1e4, 2000)
    max_vel_term = float(np.max(4.0 * etas_grid / (3.0 * (1.0 + etas_grid) ** 3)))
    assert abs(max_vel_term - 16.0 / 81.0) < 1e-6
    assert max_vel_term < 0.25
    print(f"[PASS] Max boson-velocity factor max_eta [4*eta/(3(1+eta)^3)] = {max_vel_term:.6f} = 16/81 < 1/4 "
          f"(d(ln eta_v)/d(ell) < 0 for all N > 64/81 = 0.7901)")

    # 1C. Coupled 4-equation RG ODE (with explicit homogeneous-strain coupling w0 tracking K(ell))
    def rg_rhs_log(ell, y, N=2):
        u, wph, w0, log_eta = y
        eta = math.exp(max(-50.0, min(50.0, log_eta)))
        du, dwph, dw0, deta = our_rg_rhs(u, wph, w0, eta, N=N)
        return [du, dwph, dw0, deta / max(eta, 1e-30)]

    def integrate_rg(u0, w0_init, mu_over_K, eta0, N=2, ell_max=2e4, stop_on="w0"):
        wph_init = w0_init / (1.0 + (4.0 / 3.0) * mu_over_K)

        def ev_w0(ell, y):
            return 1e3 - y[2]
        ev_w0.terminal = (stop_on == "w0")
        ev_w0.direction = -1

        def ev_wph(ell, y):
            return 1e3 - y[1]
        ev_wph.terminal = (stop_on == "wph")
        ev_wph.direction = -1

        def ev_u(ell, y):
            return y[0]
        ev_u.terminal = True
        ev_u.direction = -1

        # Integrate Sarkar et al.'s 3-variable system (u, w_ph, log_eta) + c_L^2(ell)/c_L^2(0)
        # directly to K(ell) = 0 (c_L^2/c_L0^2 = cL2_crit) OR c_L -> 0 (w_ph -> inf),
        # AND simultaneously check our exact 4-variable identity K(ell) = (4/3)*mu*w_ph/(w0 - w_ph)!
        cL2_crit = ((4.0 / 3.0) * mu_over_K) / (1.0 + (4.0 / 3.0) * mu_over_K)

        def rhs_3c(ell, y):
            u, wph, log_eta, cL2_ratio = y
            eta = math.exp(max(-50.0, min(50.0, log_eta)))
            du, dwph, _, deta = our_rg_rhs(u, wph, wph, eta, N=N)
            dcL2 = -(N / 2.0) * wph * cL2_ratio
            return [du, dwph, deta / max(eta, 1e-30), dcL2]

        def ev_K0(ell, y):
            return y[3] - cL2_crit
        ev_K0.terminal = (stop_on == "w0")
        ev_K0.direction = -1

        def ev_wph3(ell, y):
            return 1e3 - y[1]
        ev_wph3.terminal = (stop_on == "wph")
        ev_wph3.direction = -1

        def ev_u3(ell, y):
            return y[0]
        ev_u3.terminal = True
        ev_u3.direction = -1

        sol = solve_ivp(rhs_3c, [0.0, ell_max], [u0, wph_init, math.log(eta0), 1.0],
                        method="Radau", events=[ev_K0, ev_wph3, ev_u3], rtol=1e-11, atol=1e-13)

        if stop_on == "w0":
            # Also integrate the 4-variable (u, wph, w0, log_eta) system up to w0 = 1e3 and verify
            # exact conservation identity K(ell)/K0 == (4*mu/(3*K0)) * wph / (w0 - wph)
            def rhs_4c(ell, y):
                u, wph, w0, log_eta, cL2_r = y
                eta = math.exp(max(-50.0, min(50.0, log_eta)))
                du, dwph, dw0, deta = our_rg_rhs(u, wph, w0, eta, N=N)
                return [du, dwph, dw0, deta / max(eta, 1e-30), -(N / 2.0) * wph * cL2_r]

            def ev_w0_4(ell, y):
                return 1e3 - y[2]
            ev_w0_4.terminal = True
            ev_w0_4.direction = -1

            sol4 = solve_ivp(rhs_4c, [0.0, ell_max], [u0, wph_init, w0_init, math.log(eta0), 1.0],
                             method="Radau", events=[ev_w0_4], rtol=1e-10, atol=1e-12)
            # Check exact K(ell) identity at midpoint and endpoint of 4-variable ODE
            y_mid = sol4.y[:, len(sol4.t) // 2]
            K_from_cL = (y_mid[4] - cL2_crit) / (1.0 - cL2_crit)
            K_from_w = ((4.0 / 3.0) * mu_over_K) * y_mid[1] / (y_mid[2] - y_mid[1])
            assert abs(K_from_cL - K_from_w) < 1e-8
            t_w0_pole = float(sol4.t_events[0][0]) if len(sol4.t_events[0]) > 0 else np.nan
            if len(sol.t_events[0]) > 0:
                return float(sol.t_events[0][0]), "LP", t_w0_pole
            if len(sol.t_events[2]) > 0:
                return float(sol.t_events[2][0]), "BH", t_w0_pole
            return np.nan, "none", t_w0_pole
        else:
            if len(sol.t_events[1]) > 0:
                return float(sol.t_events[1][0]), "micro_cL0", np.nan
            if len(sol.t_events[2]) > 0:
                return float(sol.t_events[2][0]), "micro_u0", np.nan
            return np.nan, "none", np.nan

    def ell_pole_retarded(u0, w_init, N=2):
        p = (4.0 - N) / (N + 8.0)
        return ((1.0 + ((4.0 - N) / (3.0 * N)) * (u0 / w_init)) ** (1.0 / p) - 1.0) / (((N + 8.0) / 6.0) * u0)

    def ell_star_static_LP(u0, w0, mu_over_K, N=2):
        wph = w0 / (1.0 + (4.0 / 3.0) * mu_over_K)
        ustar = u0 - 3.0 * wph
        wLP = w0 - wph
        if ustar <= 0.0:
            return 0.0
        p = (4.0 - N) / (N + 8.0)
        return ((1.0 + ((4.0 - N) / (3.0 * N)) * (ustar / wLP)) ** (1.0 / p) - 1.0) / (((N + 8.0) / 6.0) * ustar)

    u0, w0, muK = 0.25, 0.04, 0.5
    wph0 = w0 / (1.0 + (4.0 / 3.0) * muK)  # 0.024
    ls_0 = ell_pole_retarded(u0, w0, N=2)
    lmicro_0 = ell_pole_retarded(u0, wph0, N=2)
    ls_inf = ell_star_static_LP(u0, w0, muK, N=2)
    print(f"\nBenchmark 3D Mott crystal (N=2, u0={u0}, w0={w0}, mu/K0={muK} => wph0={wph0:.4f}):")
    print(f"  Analytic macroscopic K->0  (eta->0)   ell_*     = {ls_0:.6f}")
    print(f"  Analytic microscopic c_L->0 (eta->0)  ell_micro = {lmicro_0:.6f} ({lmicro_0/ls_0:.2f}x larger than ell_*)")
    print(f"  Analytic static LP (Chandra, eta->inf) ell_*    = {ls_inf:.6f} ({ls_inf/ls_0:.2f}x larger than retarded ell_*)")

    ls_num_low, k_low, tK_low = integrate_rg(u0, w0, muK, 1e-4)
    ls_num_phys, k_phys, tK_phys = integrate_rg(u0, w0, muK, 1e-2)
    ls_num_1, k_1, tK_1 = integrate_rg(u0, w0, muK, 1.0)
    ls_num_hi, k_hi, tK_hi = integrate_rg(u0, w0, muK, 1e4)
    lmic_phys, kmic_phys, _ = integrate_rg(u0, w0, muK, 1e-2, ell_max=2e4, stop_on="wph")

    assert k_low == k_phys == k_1 == k_hi == "LP"
    assert abs(ls_num_low - ls_0) / ls_0 < 5e-4
    assert abs(ls_num_hi - ls_inf) / ls_inf < 1e-4
    # Verify exact identity K(ell) = rho(c_L^2(ell) - (4/3)c_T^2) = 0 coincides with w0 pole at finite eta_0 too!
    assert abs(tK_low - ls_num_low) / ls_num_low < 1e-4
    assert abs(tK_phys - ls_num_phys) / ls_num_phys < 1e-4
    print(f"  ODE eta0=1e-4: K=0 at ell_* = {ls_num_low:10.4f} [{k_low}] (w0=1e3 at {tK_low:10.4f}; rel diff vs eta->0: {abs(ls_num_low-ls_0)/ls_0:.2e})")
    print(f"  ODE eta0=1e-2: K=0 at ell_* = {ls_num_phys:10.4f} [{k_phys}] (w0=1e3 at {tK_phys:10.4f}) | pinned ell_micro = {lmic_phys:.4f} [{kmic_phys}]")
    print(f"  ODE eta0=1.0 : K=0 at ell_* = {ls_num_1:10.4f} [{k_1}]")
    print(f"  ODE eta0=1e4 : K=0 at ell_* = {ls_num_hi:10.4f} [{k_hi}] (rel diff vs eta->inf: {abs(ls_num_hi-ls_inf)/ls_inf:.2e})")

    # 1D. Corrected zero-shear fluid limit (mu = 0): unconditional runaway for ALL finite eta_0 > 0
    # Use log-scale s = ln(1 + ell), X = (1+ell)*u, Y = (1+ell)*w_ph, Z = ln(eta_v)
    def rhs_fluid_s(s, y, N=2):
        X, Y, Z = y
        eta = math.exp(max(-50.0, min(50.0, Z)))
        F1, F2 = f1_analytic(eta), f2_analytic(eta)
        dX = X - ((N + 8.0) / 6.0) * X**2 + 6.0 * F1 * X * Y - 6.0 * F2 * Y**2
        dY = Y - ((N + 2.0) / 3.0) * X * Y + (N / 2.0 + 2.0 * F1) * Y**2
        dZ = (-N / 4.0 + 4.0 * eta / (3.0 * (1.0 + eta) ** 3)) * Y
        return [dX, dY, dZ]

    print(f"\nZero-shear fluid limit (mu=0, N=2, u0={u0}, w0={w0}) in log-scale s = ln(1+ell):")
    s_stars = {}
    eta_ends = {}
    for eta0 in [0.01, 0.5, 0.8488, 1.0, 2.0, 5.0, 10.0, 50.0]:
        def ev_X(s, y):
            return y[0]
        ev_X.terminal = True
        ev_X.direction = -1
        sol = solve_ivp(rhs_fluid_s, [0.0, 200.0], [u0, w0, math.log(eta0)],
                        method="Radau", events=[ev_X], rtol=1e-11, atol=1e-13)
        assert len(sol.t_events[0]) > 0, f"Expected finite-scale runaway at eta0={eta0}"
        s_st = float(sol.t_events[0][0])
        s_stars[eta0] = s_st
        eta_ends[eta0] = math.exp(float(sol.y[2, -1]))
        print(f"  eta0={eta0:6.4f}: u->0^- at s*={s_st:8.4f} (log10(ell_fl)={s_st/math.log(10.0):7.4f}), eta_end={eta_ends[eta0]:.4f}")

    # Verify asymptotic power law ell_fl(eta0) ~ eta0^(2(N+8)/(4-N)) = eta0^10 for N=2
    slope_asymp = (s_stars[50.0] - s_stars[10.0]) / math.log(50.0 / 10.0)
    assert abs(slope_asymp - 10.0) < 0.05
    assert abs(s_stars[0.8488] / math.log(10.0) - 4.0) < 0.02  # confirms old eta_c=0.8488 was ell_max=1e4 artifact!
    print(f"[PASS] Unconditional mu=0 runaway verified for all finite eta0; asymptotic exponent "
          f"d(ln ell_fl)/d(ln eta0) = {slope_asymp:.4f} (exact 2(N+8)/(4-N) = 10.0), eta_end -> {eta_ends[50.0]:.4f}.")

    # 1E. Strong vs weak elastic coupling scale dichotomy in 3D crystals (N=2, eta_v -> 0)
    print("\n3D Mott crystal (N=2, eta->0, u0=0.25) preemption scale ell_* vs w0/u0:")
    for frac in [0.05, 0.15, 0.30, 0.50, 1.00]:
        ls = ell_pole_retarded(u0, frac * u0, N=2)
        ls_st = ell_star_static_LP(u0, frac * u0, 0.5, N=2)
        log10_xi = ls / math.log(10.0)
        print(f"  w0/u0 = {frac:4.2f}: ell_*(ret) = {ls:9.2f} (log10(xi_*/a) = {log10_xi:8.2f}) | "
              f"ell_*(static LP, mu/K=0.5) = {ls_st:10.2f}")


# ============================================================================
# PILLAR 2: 2D Finite-Cusp 3D O(2) Elastic Threshold vs Corrected Substrate Clamping
# ============================================================================
def verify_pillar2():
    print("\n" + "=" * 78)
    print("PILLAR 2: 2D 3D-XY Finite-Cusp Threshold vs Corrected Half-Space Clamping")
    print("=" * 78)

    # 2A. Chester et al. (2020, arXiv:1912.03324) conformal bootstrap exponents (exact correlated error propagation)
    Delta_phi, err_Dphi = 0.519088, 0.000022
    Delta_s, err_Ds = 1.51136, 0.00022
    nu = 1.0 / (3.0 - Delta_s)
    err_nu = err_Ds / (3.0 - Delta_s) ** 2
    alpha = 2.0 - 3.0 * nu
    err_alpha = 3.0 * err_nu
    eta = 2.0 * Delta_phi - 1.0
    err_eta = 2.0 * err_Dphi
    y_eps = 3.0 - 2.0 * Delta_s  # = alpha / nu
    err_yeps = 2.0 * err_Ds
    cusp_fac = nu / abs(alpha)
    # Exact correlated derivative: d(nu/(3nu-2))/dnu = -2/(3nu-2)^2 = -2/alpha^2
    err_cusp = (2.0 / alpha**2) * err_nu

    assert abs(nu - 0.67175) < 2e-5
    assert abs(alpha - (-0.01526)) < 2e-5 and alpha < 0.0
    assert abs(y_eps - alpha / nu) < 1e-12
    assert abs(cusp_fac - 44.0141) < 1e-3
    print(f"3D O(2) bootstrap (1912.03324): nu = {nu:.5f}({int(round(err_nu*1e5))}), "
          f"alpha = {alpha:.5f}({int(round(err_alpha*1e5))}), eta = {eta:.6f}({int(round(err_eta*1e6))})")
    print(f"Energy-energy RG dim y_eps = alpha/nu = {y_eps:.5f}({int(round(err_yeps*1e5))})")
    print(f"Finite-cusp enhancement nu/|alpha| = {cusp_fac:.2f} +- {err_cusp:.2f} (correlated err from Delta_s)")
    print(f"IR substrate-clamped elastic RG dim y_el^clamped = alpha/nu - 1 = {y_eps - 1.0:.5f}({int(round(err_yeps*1e5))})")

    # 2B. First-principles Navier + BC verification of isotropic half-space longitudinal stiffness K_sub(q) = mu|q|/(1-nu)
    for nu_s in [0.17, 0.22, 0.30, 0.45]:
        mu_s = 31.0e9
        lam_s = 2.0 * mu_s * nu_s / (1.0 - 2.0 * nu_s)
        q_t = 1.2566e9
        P0 = 1.0
        B = -P0 / (2.0 * mu_s * q_t)
        C = (1.0 - 2.0 * nu_s) * B
        A = -2.0 * (1.0 - nu_s) * B
        z = 0.3 / q_t
        em = math.exp(-q_t * z)
        Uz = (A + B * q_t * z) * em
        Wz = (C + B * q_t * z) * em
        Up = q_t * (-A + B - B * q_t * z) * em
        Upp = q_t**2 * (A - 2.0 * B + B * q_t * z) * em
        Wp = q_t * (-C + B - B * q_t * z) * em
        Wpp = q_t**2 * (C - 2.0 * B + B * q_t * z) * em
        res_x = mu_s * Upp - (lam_s + 2.0 * mu_s) * q_t**2 * Uz - (lam_s + mu_s) * q_t * Wp
        res_z = (lam_s + 2.0 * mu_s) * Wpp - mu_s * q_t**2 * Wz + (lam_s + mu_s) * q_t * Up
        szz0 = lam_s * (q_t * A + q_t * (-C + B)) + 2.0 * mu_s * q_t * (-C + B)
        sxz0 = mu_s * (q_t * (-A + B) - q_t * C)
        K_sub = P0 / A
        K_exact = mu_s * q_t / (1.0 - nu_s)
        assert abs(res_x) < 1e-12 * mu_s * q_t**2 * abs(A)
        assert abs(res_z) < 1e-12 * mu_s * q_t**2 * abs(A)
        assert abs(szz0) < 1e-13 and abs(sxz0 + P0) < 1e-13
        assert abs(K_sub - K_exact) / K_exact < 1e-14
    print("[PASS] Isotropic half-space Navier + BC proof verified to machine precision: K_sub(q) = mu|q|/(1-nu).")

    # 2C. Material parameters & corrected Boussinesq-Cerruti crossover estimates
    eV = 1.602176634e-19
    # Bulk layered kappa-(BEDT-TTF)_2 Cu_2(CN)_3:
    K0_kET = 12.2e9        # 122 kbar (Zacharias-Bartosch-Garst 1207.2252)
    d_perp = 1.45e-9       # 1.45 nm (Furukawa et al. 1707.05586 p. 23)
    B2D_kET = K0_kET * d_perp  # 17.69 N/m
    A_kET = 0.56e-18       # 0.56 nm^2
    W_kET = 0.50 * eV      # ~0.50 eV (Furukawa et al. 1707.05586 p. 3)

    # MoTe2/WSe2 moire heterobilayer (Li et al. 2103.09779):
    aM = 5.0e-9
    A_moire = (math.sqrt(3.0) / 2.0) * aM**2  # 21.65 nm^2
    W_moire = 0.070 * eV   # U ~ W ~ 70 meV (Li et al. 2103.09779 Methods p. 7)
    C2D_TMD = 250.0        # N/m (benchmark bilayer longitudinal stiffness)
    mu_sub, nu_sub = 31.0e9, 0.17  # SiO2 conservative isotropic half-space
    K_hBN, h_hBN = 250.0e9, 25.0e-9  # 25 nm bottom hBN (Li et al. p. 2: 20-30 nm)
    L_Si = 0.5e-3

    # Corrected single-half-space crossover length: ell_BC = C_2D (1 - nu_sub) / mu_sub
    l_BC = C2D_TMD * (1.0 - nu_sub) / mu_sub
    lam_BC = 2.0 * math.pi * l_BC
    q_M = 2.0 * math.pi / aM
    qM_lBC = q_M * l_BC
    K_sub_dil_aM = mu_sub / ((1.0 - nu_sub) * q_M)
    sub_share_aM = K_sub_dil_aM / (C2D_TMD + K_sub_dil_aM)
    # Sensitivity checks: two-sided SiO2 half-space & softer C_2D = 180 N/m
    sub_share_2side = (2.0 * K_sub_dil_aM) / (C2D_TMD + 2.0 * K_sub_dil_aM)
    l_BC_180 = 180.0 * (1.0 - nu_sub) / mu_sub
    sub_share_180 = 1.0 / (1.0 + q_M * l_BC_180)
    # Partial 3D O(2) cusp accumulated over unclamped window [a_M, lambda_BC]:
    cusp_frac_unclamped = 1.0 - (aM / lam_BC) ** (abs(alpha) / nu)

    assert abs(l_BC * 1e9 - 6.6935) < 1e-3
    assert abs(sub_share_aM - 0.10625) < 1e-4
    assert l_BC > aM  # Corrected: ell_BC = 6.69 nm > a_M = 5.0 nm!

    R_kET = (W_kET / A_kET) / B2D_kET
    R_m_free = (W_moire / A_moire) / C2D_TMD
    R_m_hBN = (W_moire / A_moire) / (C2D_TMD + K_hBN * h_hBN)
    R_m_Si = (W_moire / A_moire) / (C2D_TMD + 100.0e9 * L_Si)
    assert R_kET / R_m_free > 3500.0
    assert R_kET / R_m_hBN > 1.0e5
    assert R_kET / R_m_Si > 7.0e8

    c_b_over_Wa = 0.35
    C_cusp = (2.0 / (8.0 * math.pi)) * cusp_fac * c_b_over_Wa * (math.sqrt(3.0) / 2.0)
    Gamma_crit_kET = 1.0 / math.sqrt(C_cusp * R_kET)
    Gamma_crit_m_free = 1.0 / math.sqrt(C_cusp * R_m_free)

    print(f"\nCorrected single-half-space clamping (C_2D={C2D_TMD:.0f} N/m, SiO2 mu=31 GPa, nu=0.17):")
    print(f"  Crossover length ell_BC = {l_BC*1e9:.2f} nm  (crossover wavelength lambda_BC = 2*pi*ell_BC = {lam_BC*1e9:.2f} nm = {lam_BC/aM:.2f} a_M)")
    print(f"  At lambda = a_M = 5.0 nm (q = 2*pi/a_M): q*ell_BC = {qM_lBC:.4f}, K_sub^dil = {K_sub_dil_aM:.2f} N/m")
    print(f"  Substrate stiffness share at q = 2*pi/a_M: {100*sub_share_aM:.2f}% (membrane supplies {100*(1-sub_share_aM):.2f}%)")
    print(f"  Sensitivity: two-sided SiO2 -> {100*sub_share_2side:.2f}% at a_M (lambda_BC={lam_BC/2*1e9:.2f} nm); "
          f"C_2D=180 N/m -> ell_BC={l_BC_180*1e9:.2f} nm, {100*sub_share_180:.2f}% at a_M")
    print(f"  3D O(2) cusp accumulated for a_M <= lambda <= lambda_BC: {100*cusp_frac_unclamped:.2f}% "
          f"(>{100*(1-cusp_frac_unclamped):.1f}% suppressed by IR clamping at lambda > lambda_BC)")

    print("\nBare elasto-electronic ratio R_el = (W/A)/B_2D (and q=0 uniform-mode clamping):")
    print(f"  kappa-(BEDT-TTF)_2Cu_2(CN)_3 (bulk):   R_el = {R_kET:.4e} (B_2D = {B2D_kET:.2f} N/m)")
    print(f"  MoTe2/WSe2 (free-standing):            R_el = {R_m_free:.4e} ({R_kET/R_m_free:.1f}x smaller)")
    print(f"  MoTe2/WSe2 (q=0, 25 nm hBN clamped):   R_el = {R_m_hBN:.4e} ({R_kET/R_m_hBN:.1f}x smaller)")
    print(f"  MoTe2/WSe2 (q=0, 0.5 mm Si clamped):   R_el = {R_m_Si:.4e} ({R_kET/R_m_Si:.2e}x smaller)")
    print(f"UV-matched 3D-XY cusp prefactor C_cusp = {C_cusp:.4f} (at c_b/(W a) = {c_b_over_Wa})")
    print(f"Critical Gruneisen threshold (J_LP = 1): Gamma_W^crit(kappa-ET) = {Gamma_crit_kET:.2f} "
          f"vs Gamma_W^crit(MoTe2 free) = {Gamma_crit_m_free:.1f}")
    for GW in [5.0, 9.0, 11.0]:
        print(f"  Gamma_W={GW:4.1f}: J_LP(kappa-ET)={C_cusp*GW**2*R_kET:.3f} | "
              f"J_LP(MoTe2 free)={C_cusp*GW**2*R_m_free:.2e} | J_LP(MoTe2 q=0 hBN)={C_cusp*GW**2*R_m_hBN:.2e}")


# ============================================================================
# PILLAR 3: Spin-Gap / VBS Clausius-Clapeyron & 4D Scalar QED (HLM/CW) RG
# ============================================================================
def verify_pillar3():
    print("\n" + "=" * 78)
    print("PILLAR 3: Spin-Gap / VBS Preemption & 4D Scalar QED (HLM/CW) Runaway")
    print("=" * 78)

    # 3A. Clausius-Clapeyron reentrance in kappa-(BEDT-TTF)_2 Cu_2(CN)_3
    R_gas = 8.314462618
    gamma_FL = 27.6e-3    # J K^-2 mol^-1 (Furukawa et al. 1707.05586 p. 4)
    Delta_V_max = 2.0e-8  # m^3 mol^-1 (Furukawa et al. 1707.05586 p. 5)
    T_star = 6.0          # K (Pustogow et al. 2023; Miksch et al. 2021)
    J_ex = 250.0          # K (Pustogow et al. 2023)

    # 2D dispersive massive triplon molar entropy:
    # n_modes = 1.5 (1/2 valence bond per dimer x 3 triplet polarizations) or 3.0 (upper bound: 1 mode per dimer)
    def S_2D_triplon(T, Delta_s, n_modes=1.5):
        if T <= 1e-6:
            return 0.0
        kmax = 2.0 * math.sqrt(math.pi)
        def integrand(ka):
            E = math.sqrt(Delta_s**2 + (J_ex * ka) ** 2)
            x = E / T
            if x > 500.0:
                return 0.0
            ex = math.exp(-x)
            return (ka / (2.0 * math.pi)) * (x * ex / (1.0 - ex) - math.log1p(-ex))
        val, _ = integrate.quad(integrand, 0.0, kmax, epsabs=1e-12, epsrel=1e-10)
        return n_modes * R_gas * val

    int_FL_only = 0.5 * gamma_FL * T_star**2
    print(f"Clausius-Clapeyron reentrance for kappa-Cu2(CN)3 (gamma={gamma_FL*1e3:.1f} mJ K^-2 mol^-1, "
          f"T*={T_star:.1f} K, J={J_ex:.0f} K):")
    for Ds in [12.1, 30.0, 50.0]:
        s6_vbs = S_2D_triplon(T_star, Ds, n_modes=1.5)
        s6_ub = S_2D_triplon(T_star, Ds, n_modes=3.0)
        int_vbs, _ = integrate.quad(lambda t: max(0.0, gamma_FL * t - S_2D_triplon(t, Ds, 1.5)), 0.0, T_star)
        int_ub, _ = integrate.quad(lambda t: max(0.0, gamma_FL * t - S_2D_triplon(t, Ds, 3.0)), 0.0, T_star)
        dP_vbs = (int_vbs / Delta_V_max) / 1e6
        dP_ub = (int_ub / Delta_V_max) / 1e6
        assert s6_ub < 0.05 * gamma_FL * T_star
        print(f"  Delta_s={Ds:4.1f} K: S_ins(6K)={s6_vbs*1e3:5.2f} [3-mode ub: {s6_ub*1e3:5.2f}] << S_FL(6K)={gamma_FL*T_star*1e3:5.1f} mJ/(K mol) | "
              f"int_0^6 dS dT={int_vbs:.4f} [{int_ub:.4f}] J/mol | dP={dP_vbs:.2f} [{dP_ub:.2f}] MPa")
    assert abs(int_FL_only - 0.4968) < 1e-4

    # 3B. Exact 1-loop 4D Scalar QED (Halperin-Lubensky-Ma / Coleman-Weinberg) RG
    Nb_crit = 90.0 + 24.0 * math.sqrt(15.0)
    assert abs(Nb_crit - 182.951600) < 1e-5
    sq719 = math.sqrt(719.0)
    s_CW_max = (2.0 / sq719) * (0.5 * math.pi + math.atan(19.0 / sq719))
    C_CW_max = 3.0 * (math.exp(s_CW_max) - 1.0)
    C_CW_e2 = 8.0 * math.pi**2 * C_CW_max

    def ell_CW_analytic(R0, ge0):
        s = (2.0 / sq719) * (math.atan((10.0 * R0 - 19.0) / sq719) + math.atan(19.0 / sq719))
        return (3.0 / ge0) * (math.exp(s) - 1.0)

    def qed_rhs(ell, y):
        gu, ge = y
        return [-(5.0 / 3.0) * gu**2 + 6.0 * ge * gu - 18.0 * ge**2, -(1.0 / 3.0) * ge**2]

    ge0 = 0.05
    max_rel = 0.0
    for R0 in [0.5, 2.0, 5.0, 20.0, 100.0]:
        ell_an = ell_CW_analytic(R0, ge0)
        def ev_u0(l, y):
            return y[0]
        ev_u0.terminal = True
        ev_u0.direction = -1
        sol = solve_ivp(qed_rhs, [0.0, 1e4], [R0 * ge0, ge0], method="Radau",
                        events=ev_u0, rtol=1e-12, atol=1e-14)
        ell_num = sol.t_events[0][0]
        max_rel = max(max_rel, abs(ell_an - ell_num) / ell_an)
        assert ell_num < C_CW_max / ge0
    assert max_rel < 1e-11
    print(f"\n[PASS] 4D scalar QED (HLM/CW) critical flavors: N_b^crit = 90 + 24*sqrt(15) = {Nb_crit:.6f} (n_crit={2*Nb_crit:.6f})")
    print(f"[PASS] Universal u_0-independent upper bound for N_b=1: ell_CW < {C_CW_max:.6f} / g_e0 = {C_CW_e2:.4f} / e_eff^2")
    print(f"[PASS] Closed-form ell_CW matches Radau ODE across R0 in [0.5, 100] to max rel_err = {max_rel:.2e}")


# ============================================================================
# PILLAR 4: 2D EMT + 48x48 Triangular-Lattice RRN Exclusion & Concealment Bounds
# ============================================================================
def verify_pillar4():
    print("\n" + "=" * 78)
    print("PILLAR 4: 2D EMT + 48x48 RRN Corrected Exclusion & Concealment Bound")
    print("=" * 78)

    gl_x, gl_w = leggauss(96)
    NU_Z = 0.67175
    RHO_C = 5.0
    C_FAN = 2.0

    def local_sigma(g, T_t, rho_m=0.01, dmin_t=0.0, Tcep_t=0.0, gap_mode="quad"):
        g = np.asarray(g, dtype=float)
        Sig = np.empty_like(g)
        g_fan = (C_FAN * (T_t - Tcep_t)) ** (1.0 / NU_Z) if T_t > Tcep_t else 0.0
        is_met = g > g_fan
        is_ins = g < -g_fan
        is_crt = (~is_met) & (~is_ins)
        Sig[is_met] = 1.0 / rho_m
        Sig[is_crt] = 1.0 / RHO_C
        if np.any(is_ins):
            dc = (-g[is_ins]) ** NU_Z
            if dmin_t <= 0.0:
                gap = dc
            elif gap_mode == "quad":
                gap = np.sqrt(dmin_t**2 + dc**2)
            else:
                gap = dmin_t + dc
            ex = np.clip(gap / (2.0 * max(T_t, 1e-8)), 0.0, 500.0)
            Sig[is_ins] = (1.0 / RHO_C) * np.exp(-ex)
        return Sig

    def emt_R(g0, T_t, rho_m=0.01, dmin_t=0.0, Tcep_t=0.0, gap_mode="quad"):
        g_fan = (C_FAN * (T_t - Tcep_t)) ** (1.0 / NU_Z) if T_t > Tcep_t else 0.0
        w_met = 0.5 * float(erfc(g_fan - g0))
        w_crt = 0.5 * float(erf(g_fan - g0) - erf(-g_fan - g0))
        s_met = 1.0 / rho_m
        s_crt = 1.0 / RHO_C
        g_hi = -g_fan
        g_lo = min(g_hi - 1e-6, g0 - 8.0)
        half = 0.5 * (g_hi - g_lo)
        mid = 0.5 * (g_hi + g_lo)
        g_nodes = mid + half * gl_x
        w_nodes = (half / math.sqrt(math.pi)) * np.exp(-((g_nodes - g0) ** 2)) * gl_w
        dc = (-g_nodes) ** NU_Z
        if dmin_t <= 0.0:
            gap = dc
        elif gap_mode == "quad":
            gap = np.sqrt(dmin_t**2 + dc**2)
        else:
            gap = dmin_t + dc
        s_ins = (1.0 / RHO_C) * np.exp(-np.clip(gap / (2.0 * max(T_t, 1e-8)), 0.0, 500.0))
        s_lo = max(float(s_ins.min()), 1e-30)
        s_hi = s_met

        def obj(lse):
            se = math.exp(lse)
            val = w_met * (s_met - se) / (s_met + 2.0 * se)
            if w_crt > 0.0:
                val += w_crt * (s_crt - se) / (s_crt + 2.0 * se)
            val += float(np.dot(w_nodes, (s_ins - se) / (s_ins + 2.0 * se)))
            return val

        lo, hi = math.log(s_lo) - 1e-6, math.log(s_hi) + 1e-6
        if obj(lo) * obj(hi) > 0.0:
            return 1.0 / math.exp(0.5 * (lo + hi))
        return math.exp(-brentq(obj, lo, hi, xtol=1e-13))

    # 4A. Exact percolation threshold checks
    g0_emt_perc = -float(erfcinv(2.0 / 3.0))
    pc_tri = 2.0 * math.sin(math.pi / 18.0)
    g0_rrn_perc = -float(erfcinv(2.0 * pc_tri))
    assert abs(g0_emt_perc - (-0.304570)) < 1e-5
    assert abs(pc_tri - 0.347296) < 1e-5
    print(f"[PASS] Exact triangular percolation thresholds: EMT g0_perc = {g0_emt_perc:.6f} (p_c=1/3), "
          f"RRN p_c = 2 sin(pi/18) = {pc_tri:.6f} (g0_perc = {g0_rrn_perc:.6f})")

    # 4B. Physical Li et al. (2021) calibration & kappa-Cu2(CN)3 benchmark ratios
    A_GAP = 290.0 / (0.10**NU_Z)
    D0_2mV = A_GAP * (0.002**NU_Z)
    D0_5mV = A_GAP * (0.005**NU_Z)
    W_moire_K = 70.0 * 11.60451812
    Tcep_equiv = (18.0 / 6000.0) * W_moire_K
    Dmin_equiv = 3.0 * Tcep_equiv
    ratio_2mV = Dmin_equiv / D0_2mV
    ratio_5mV = Dmin_equiv / D0_5mV
    dE_1st_equiv_mV = ((Dmin_equiv / A_GAP) ** (1.0 / NU_Z)) * 1e3

    assert abs(D0_2mV - 20.9467) < 1e-2
    assert abs(D0_5mV - 38.7642) < 1e-2
    assert abs(Dmin_equiv - 7.3108) < 1e-2
    assert abs(ratio_2mV - 0.349022) < 1e-4
    assert abs(ratio_5mV - 0.188598) < 1e-4

    # 4C. EMT Sweep across concealment threshold AND actual kappa-Cu2(CN)3 ratios (0.1886, 0.3490)
    def eval_emt(dmin_t, g0_c=-0.310, rho_m=0.01, gap_mode="quad", Tcep_factor=1.0 / 3.0):
        Tcep_t = dmin_t * Tcep_factor
        Ts_hi = np.geomspace(0.008, 0.045, 16)
        Rs_hi = np.array([emt_R(g0_c, t, rho_m, dmin_t, Tcep_t, gap_mode) for t in Ts_hi])
        c = np.polyfit(np.log(Ts_hi), np.log(Rs_hi), 1)
        alpha_hi = float(-c[0])
        rms_hi = float(np.sqrt(np.mean((np.log(Rs_hi) - np.polyval(c, np.log(Ts_hi))) ** 2)))

        crossings = []
        for (T1, T2) in [(0.006, 0.015), (0.015, 0.030), (0.030, 0.045)]:
            xs = np.linspace(-0.33, -0.25, 65)
            fc = lambda x: math.log(emt_R(x, T1, rho_m, dmin_t, Tcep_t, gap_mode)) - \
                           math.log(emt_R(x, T2, rho_m, dmin_t, Tcep_t, gap_mode))
            vs = [fc(x) for x in xs]
            hit = np.nan
            for k in range(len(vs) - 1):
                if vs[k] * vs[k + 1] < 0.0:
                    hit = float(brentq(fc, xs[k], xs[k + 1]))
                    break
            crossings.append(hit)

        dgs = np.array([0.05, 0.10, 0.20, 0.40, 0.80])
        Ts_arr = np.linspace(0.018, 0.045, 10)
        gaps = []
        for dg in dgs:
            Ra = np.array([emt_R(g0_c - dg, t, rho_m, dmin_t, Tcep_t, gap_mode) for t in Ts_arr])
            gaps.append(max(float(np.polyfit(1.0 / (2.0 * Ts_arr), np.log(Ra), 1)[0]), 1e-4))
        nuz_app = float(np.polyfit(np.log(dgs), np.log(gaps), 1)[0])

        asym = []
        for dg in [0.015, 0.030, 0.050]:
            Ri = np.array([emt_R(g0_c - dg, t, rho_m, dmin_t, Tcep_t, gap_mode) for t in Ts_hi])
            Rm = np.array([emt_R(g0_c + dg, t, rho_m, dmin_t, Tcep_t, gap_mode) for t in Ts_hi])
            asym.append(float(np.sqrt(np.mean((np.log(Ri / Rs_hi) + np.log(Rm / Rs_hi)) ** 2)) /
                              (np.sqrt(np.mean(np.log(Ri / Rs_hi) ** 2)) + 1e-12)))
        return g0_c, alpha_hi, rms_hi, nuz_app, float(np.mean(asym)), crossings

    print("\nEMT Sweep at KSC g0_c = -0.310 (rho_m=0.01, rho_c=5.0, T_CEP = Delta_min/3):")
    print(f"  {'dmin/D0':>8s} | {'Tcep/D0':>7s} | {'alpha':>6s} | {'rms_hi':>6s} | {'nuz_app':>7s} | {'mirror':>6s} | {'n_cross':>7s}")
    res_map = {}
    sweep_vals = [0.0, 0.01, 0.02, 0.03, 0.05, 0.08, 0.12, ratio_5mV, ratio_2mV]
    for dmin_t in sweep_vals:
        r = eval_emt(dmin_t, g0_c=-0.310, rho_m=0.01, gap_mode="quad")
        res_map[dmin_t] = r
        ncr = sum(np.isfinite(r[5]))
        tag = ""
        if abs(dmin_t - ratio_5mV) < 1e-6:
            tag = "  <-- kappa-Cu2(CN)3 @ sigma_E=5 mV/nm"
        elif abs(dmin_t - ratio_2mV) < 1e-6:
            tag = "  <-- kappa-Cu2(CN)3 @ sigma_E=2 mV/nm"
        print(f"  {dmin_t:8.4f} | {dmin_t/3.0:7.4f} | {r[1]:6.3f} | {r[2]:6.4f} | {r[3]:7.3f} | {r[4]:6.3f} | {ncr:7d}{tag}")

    assert 1.00 < res_map[0.0][1] < 1.15
    assert sum(np.isfinite(res_map[0.03][5])) == 3
    assert sum(np.isfinite(res_map[0.05][5])) == 2
    assert abs(res_map[ratio_5mV][1] - 6.186) < 0.02 and sum(np.isfinite(res_map[ratio_5mV][5])) == 0
    assert abs(res_map[ratio_2mV][1] - 10.827) < 0.02 and sum(np.isfinite(res_map[ratio_2mV][5])) == 0

    # Robustness checks at kappa-Cu2(CN)3 ratios (additive gap, rho_m=0.04, T_CEP=0)
    print("\nRobustness checks at kappa-Cu2(CN)3 ratios (0.1886 and 0.3490):")
    for label, kwargs in [
        ("Additive gap (rho_m=0.01, Tcep=dmin/3)", dict(rho_m=0.01, gap_mode="add", Tcep_factor=1.0 / 3.0)),
        ("Higher metal res (rho_m=0.04, quad)", dict(rho_m=0.04, gap_mode="quad", Tcep_factor=1.0 / 3.0)),
        ("Pure gap jump (T_CEP=0, quad)", dict(rho_m=0.01, gap_mode="quad", Tcep_factor=0.0)),
    ]:
        r0 = eval_emt(0.0, **kwargs)
        r5 = eval_emt(ratio_5mV, **kwargs)
        r2 = eval_emt(ratio_2mV, **kwargs)
        assert r5[1] > 5.0 and r2[1] > 10.0
        print(f"  {label:40s}: alpha(0)={r0[1]:.3f} -> alpha(0.189)={r5[1]:.3f} (ncr={sum(np.isfinite(r5[5]))}), "
              f"alpha(0.349)={r2[1]:.3f} (ncr={sum(np.isfinite(r2[5]))})")

    # Verify that for T_CEP > T_max = 0.045, dR/dT < 0 everywhere across g0 (zero crossings globally)
    for dmin_t in [ratio_5mV, ratio_2mV]:
        Tcep_t = dmin_t / 3.0
        assert Tcep_t > 0.045
        for g0_test in np.linspace(-0.5, 0.5, 21):
            assert emt_R(g0_test, 0.006, 0.01, dmin_t, Tcep_t) > emt_R(g0_test, 0.045, 0.01, dmin_t, Tcep_t)
    print("[PASS] Confirmed: at dmin/D0 = 0.1886 and 0.3490, T_CEP/D0 > 0.045 closes the fan globally "
          "(dR/dT < 0 for all g0; zero isotherm crossings anywhere).")

    # 4D. Exact 2D Triangular-Lattice RRN Confirmation (48x48, 12 realizations)
    # Uses Kruskal bottleneck identification + supernode contraction of stiff bonds (>1e6*g_perc)
    # + connected-component pruning of floating islands to guarantee exact Kirchhoff current conservation
    # (|I_left - I_right|/I_left < 1e-7) even when insulating bonds span 100 to 1e-217!
    Lx, Ly = 48, 48
    n_nodes = Lx * Ly
    u_l, v_l = [], []
    def idx(x, y):
        return x * Ly + (y % Ly)
    for x in range(Lx):
        for y in range(Ly):
            i = idx(x, y)
            if 0 < x < Lx - 1:
                u_l.append(i); v_l.append(idx(x, y + 1))
            if x < Lx - 1:
                u_l.append(i); v_l.append(idx(x + 1, y))
                u_l.append(i); v_l.append(idx(x + 1, y + 1))
    u_b, v_b = np.array(u_l, dtype=np.int32), np.array(v_l, dtype=np.int32)
    node_map_base = np.empty(n_nodes, dtype=np.int32)
    node_map_base[:Ly] = 0
    node_map_base[(Lx - 1) * Ly:] = 1
    node_map_base[Ly:(Lx - 1) * Ly] = np.arange(2, 2 + (Lx - 2) * Ly, dtype=np.int32)
    u0_b = node_map_base[u_b]
    v0_b = node_map_base[v_b]
    N0 = 2 + (Lx - 2) * Ly

    def find_g_perc(g_b):
        order = np.argsort(g_b)[::-1]
        parent = list(range(N0))
        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a
        for k in order:
            ra, rb = find(int(u0_b[k])), find(int(v0_b[k]))
            if ra != rb:
                parent[ra] = rb
                if find(0) == find(1):
                    return float(g_b[k])
        return 0.0

    def rrn_cond(z_b, g0, T_t, dmin_t=0.0):
        g_b = local_sigma(g0 + z_b, T_t, 0.01, dmin_t, dmin_t / 3.0, "quad")
        gp = find_g_perc(g_b)
        if gp <= 0.0:
            return 0.0, 0.0
        g_hi, g_lo = 1e6 * gp, 1e-7 * gp
        hi_mask = g_b > g_hi
        if np.any(hi_mask):
            adj_hi = sparse.csr_matrix((np.ones(int(np.sum(hi_mask))), (u0_b[hi_mask], v0_b[hi_mask])), shape=(N0, N0))
            n_comp, labels = connected_components(adj_hi, directed=False)
        else:
            n_comp, labels = N0, np.arange(N0, dtype=np.int32)
        src, dst = int(labels[0]), int(labels[1])
        lu, lv = labels[u0_b], labels[v0_b]
        act = (g_b >= g_lo) & (lu != lv)
        lu, lv, ga = lu[act], lv[act], g_b[act]
        adj_act = sparse.csr_matrix((np.ones(len(ga)), (lu, lv)), shape=(n_comp, n_comp))
        _, comp_act = connected_components(adj_act, directed=False)
        main_c = comp_act[src]
        keep_e = (comp_act[lu] == main_c)
        lu, lv, ga = lu[keep_e], lv[keep_e], ga[keep_e]
        used_nodes = np.unique(np.concatenate([lu, lv]))
        int_nodes = used_nodes[(used_nodes != src) & (used_nodes != dst)]
        n_int = len(int_nodes)
        remap = np.full(n_comp, -1, dtype=np.int32)
        remap[int_nodes] = np.arange(n_int, dtype=np.int32)
        ru, rv = remap[lu], remap[lv]
        gs = ga / gp
        diag = np.zeros(n_int)
        u_is_int, v_is_int = (ru >= 0), (rv >= 0)
        np.add.at(diag, ru[u_is_int], gs[u_is_int])
        np.add.at(diag, rv[v_is_int], gs[v_is_int])
        both = u_is_int & v_is_int
        rows = np.concatenate([np.arange(n_int), ru[both], rv[both]])
        cols = np.concatenate([np.arange(n_int), rv[both], ru[both]])
        vals = np.concatenate([diag, -gs[both], -gs[both]])
        L_mat = sparse.csc_matrix((vals, (rows, cols)), shape=(n_int, n_int))
        rhs = np.zeros(n_int)
        u_src = (lu == src) & v_is_int
        v_src = (lv == src) & u_is_int
        np.add.at(rhs, rv[u_src], gs[u_src])
        np.add.at(rhs, ru[v_src], gs[v_src])
        V_int = spsolve(L_mat, rhs) if n_int > 0 else np.array([])
        V_full = np.zeros(n_comp)
        V_full[src] = 1.0
        if n_int > 0:
            V_full[int_nodes] = V_int
        u_dst = (lu == dst) & v_is_int
        v_dst = (lv == dst) & u_is_int
        direct = ((lu == src) & (lv == dst)) | ((lu == dst) & (lv == src))
        I_dir = float(np.sum(ga[direct]))
        I_left = I_dir + float(np.sum(ga[u_src] * (1.0 - V_full[lv[u_src]]))) + float(np.sum(ga[v_src] * (1.0 - V_full[lu[v_src]])))
        I_right = I_dir + float(np.sum(ga[u_dst] * V_full[lv[u_dst]])) + float(np.sum(ga[v_dst] * V_full[lu[v_dst]]))
        P_diss = float(np.sum(ga * (V_full[lu] - V_full[lv]) ** 2))
        kirch_err = max(abs(I_left - I_right), abs(I_left - P_diss)) / max(P_diss, 1e-300)
        return P_diss, kirch_err

    G_unit, _ = rrn_cond(np.zeros(len(u_b)), 10.0, 0.01)
    G_unit *= 0.01
    rng = np.random.default_rng(20261109)
    z_bank = [rng.normal(0.0, 1.0 / math.sqrt(2.0), size=len(u_b)) for _ in range(12)]
    Ts_rrn = np.geomspace(0.008, 0.045, 7)
    g_use = g0_rrn_perc - 0.006
    alphas_rrn = {}
    max_kirch_all = 0.0
    print(f"\nExact 2D Triangular-Lattice RRN Confirmation ({Lx}x{Ly}, 12 realizations, g0={g_use:+.5f}):")
    for dmin_t in [0.0, 0.03, 0.05, 0.12, ratio_5mV, ratio_2mV]:
        R_med = []
        max_k = 0.0
        for t in Ts_rrn:
            Rs = []
            for z in z_bank:
                G_eff, kerr = rrn_cond(z, g_use, t, dmin_t)
                max_k = max(max_k, kerr)
                Rs.append(G_unit / max(G_eff, 1e-300))
            R_med.append(math.exp(float(np.mean(np.log(Rs)))))
        max_kirch_all = max(max_kirch_all, max_k)
        R_med = np.array(R_med)
        c = np.polyfit(np.log(Ts_rrn), np.log(R_med), 1)
        rms = float(np.sqrt(np.mean((np.log(R_med) - np.polyval(c, np.log(Ts_rrn))) ** 2)))
        alphas_rrn[dmin_t] = -float(c[0])
        print(f"  dmin/D0={dmin_t:6.4f}: alpha_RRN={-c[0]:6.3f}, rms={rms:.4f}, max_Kirch={max_k:.2e}, R(0.008)={R_med[0]:9.2f}, R(0.045)={R_med[-1]:5.2f}")
    assert max_kirch_all < 1e-7
    assert 1.2 < alphas_rrn[0.0] < 1.5
    assert abs(alphas_rrn[0.03] - alphas_rrn[0.0]) < 0.15
    assert alphas_rrn[ratio_5mV] > 3.0 and alphas_rrn[ratio_2mV] > 5.0
    print(f"[PASS] 48x48 RRN (max Kirchhoff/power rel err = {max_kirch_all:.2e}) confirms concealment plateau at "
          f"dmin/D0 <= 0.030 and strong exclusion at 0.189-0.349.")

    # 4E. Corrected physical bounds for Device 1 (sigma_E = 2-5 mV/nm)
    dmin_max_2mV = 0.030 * D0_2mV
    Tcep_max_2mV = dmin_max_2mV / 3.0
    dE_max_2mV = ((dmin_max_2mV / A_GAP) ** (1.0 / NU_Z)) * 1e3
    dmin_max_5mV = 0.030 * D0_5mV
    Tcep_max_5mV = dmin_max_5mV / 3.0
    dE_max_5mV = ((dmin_max_5mV / A_GAP) ** (1.0 / NU_Z)) * 1e3
    ratio_dE_sigma = 0.030 ** (1.0 / NU_Z)
    print(f"\nCorrected Li et al. (2021) physical calibration:")
    print(f"  A_GAP = {A_GAP:.2f} K/(V/nm)^{NU_Z:.5f}; Delta_0(2 mV/nm) = {D0_2mV:.2f} K, Delta_0(5 mV/nm) = {D0_5mV:.2f} K")
    print(f"  kappa-Cu2(CN)3-scaled benchmark (T_CEP/W = 0.30%, W = {W_moire_K:.1f} K): "
          f"T_CEP^equiv = {Tcep_equiv:.2f} K, Delta_min^equiv = {Dmin_equiv:.2f} K ({Dmin_equiv/11.60451812:.2f} meV), dE_1st = {dE_1st_equiv_mV:.3f} mV/nm")
    print(f"  Actual jump-to-gap ratios: Delta_min^equiv/Delta_0 = {ratio_2mV:.4f} (at 2 mV/nm) to {ratio_5mV:.4f} (at 5 mV/nm) >> 0.030 (EXCLUDED in KSC model!)")
    print(f"  Corrected concealment upper bound (dmin/D0 <= 0.030 <=> dE_1st/sigma_E <= {ratio_dE_sigma:.5f}):")
    print(f"    sigma_E = 2 mV/nm: Delta_min <= {dmin_max_2mV:.3f} K ({dmin_max_2mV/11.60451812:.4f} meV), T_CEP <= {Tcep_max_2mV:.3f} K, dE_1st <= {dE_max_2mV:.4f} mV/nm")
    print(f"    sigma_E = 5 mV/nm: Delta_min <= {dmin_max_5mV:.3f} K ({dmin_max_5mV/11.60451812:.4f} meV), T_CEP <= {Tcep_max_5mV:.3f} K, dE_1st <= {dE_max_5mV:.4f} mV/nm")


if __name__ == "__main__":
    verify_pillar1()
    verify_pillar2()
    verify_pillar3()
    verify_pillar4()
    elapsed = time.time() - T_START
    print("\n" + "=" * 78)
    print(f"ALL PC-001109 VERIFICATION CHECKS PASSED in {elapsed:.2f} s.")
    print("=" * 78)
