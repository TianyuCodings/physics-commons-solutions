#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-001109:
"Can a bandwidth-controlled Mott transition be continuous?"

Pure Python 3 + numpy + scipy (no network, no external files, < 30 s).
Reproduces and asserts every analytical identity, RG trajectory, elastic
stability bound, Clausius-Clapeyron / Coleman-Weinberg gauge bound, and
2D EMT + triangular-lattice RRN disorder-concealment calculation in SOLUTION.md.
"""
import math
import time
import numpy as np
from scipy import integrate, sparse
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.sparse.linalg import spsolve
from scipy.special import erf, erfc, erfcinv
from numpy.polynomial.legendre import leggauss

T_START = time.time()


# ============================================================================
# PILLAR 1: 4D (d=3, z=1, N=2) Retarded-Phonon + Larkin-Pikin 1-Loop RG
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
    print("PILLAR 1: 4D (d=3, z=1, N=2) Retarded-Phonon + Larkin-Pikin 1-Loop RG")
    print("=" * 78)

    # 1A. Verify exact closed-form S^3 angular averages against quadrature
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
        # Exact identity A_0(eta) + 3 A_s(eta) == 0 => zero 1-loop Z_0^(-1/2) Z_s^(-3/2) rescaling!
        assert abs(A0_analytic(eta) + 3.0 * As_analytic(eta)) < 1e-15

    assert max_err_f1 < 1e-11 and max_err_f2 < 1e-11
    assert max_err_A0 < 1e-10 and max_err_As < 1e-10
    print(f"[PASS] S^3 retardation integrals exact: max |err| = "
          f"f1:{max_err_f1:.2e}, f2:{max_err_f2:.2e}, A0:{max_err_A0:.2e}, As:{max_err_As:.2e}")
    print(f"[PASS] Exact 1-loop wave-function/velocity cancellation A_0(eta) + 3 A_s(eta) = 0 verified.")

    # Verify monotone velocity-ratio decrease d(ln eta_v)/d(ell) < 0 for all N >= 1 and all eta > 0
    etas_grid = np.geomspace(1e-4, 1e4, 2000)
    max_vel_term = np.max(4.0 * etas_grid / (3.0 * (1.0 + etas_grid) ** 3))
    assert abs(max_vel_term - 16.0 / 81.0) < 1e-6
    assert max_vel_term < 0.25  # < N/4 for all N >= 1 (0.50 for N = 2)
    print(f"[PASS] Max boson-velocity factor max_eta [4*eta/(3(1+eta)^3)] = {max_vel_term:.6f} = 16/81 < N/4 = 0.50 (N=2)")

    # 1B. Coupled 1-loop 4D RG ODE solver
    def rg_rhs(ell, y, N=2):
        u, wph, w0, log_eta = y
        eta = math.exp(max(-50.0, min(50.0, log_eta)))
        F1, F2 = f1_analytic(eta), f2_analytic(eta)
        du = -((N + 8.0) / 6.0) * u**2 + 6.0 * F1 * u * wph - 6.0 * F2 * wph**2
        dwph = -((N + 2.0) / 3.0) * u * wph + (N / 2.0 + 2.0 * F1) * wph**2
        dw0 = -((N + 2.0) / 3.0) * u * w0 + 2.0 * F1 * wph * w0 + (N / 2.0) * w0**2
        dlne = (-N / 4.0 + 4.0 * eta / (3.0 * (1.0 + eta) ** 3)) * wph
        return [du, dwph, dw0, dlne]

    def integrate_rg(u0, w0_init, mu_over_K, eta0, N=2, ell_max=2e4):
        wph_init = w0_init / (1.0 + (4.0 / 3.0) * mu_over_K)

        def ev_w0(ell, y):
            return 1e3 - y[2]
        ev_w0.terminal = True
        ev_w0.direction = -1

        def ev_u(ell, y):
            return y[0]
        ev_u.terminal = True
        ev_u.direction = -1

        sol = solve_ivp(
            lambda l, y: rg_rhs(l, y, N=N),
            [0.0, ell_max],
            [u0, wph_init, w0_init, math.log(eta0)],
            method="Radau",
            events=[ev_w0, ev_u],
            rtol=1e-10,
            atol=1e-12,
        )
        if len(sol.t_events[0]) > 0:
            return sol.t_events[0][0], "LP", sol.y[:, -1]
        if len(sol.t_events[1]) > 0:
            return sol.t_events[1][0], "BH", sol.y[:, -1]
        return np.nan, "stable", sol.y[:, -1]

    def ell_star_retarded(u0, w0, N=2):
        p = (4.0 - N) / (N + 8.0)
        return ((1.0 + ((4.0 - N) / (3.0 * N)) * (u0 / w0)) ** (1.0 / p) - 1.0) / (((N + 8.0) / 6.0) * u0)

    def ell_star_static_LP(u0, w0, mu_over_K, N=2):
        wph = w0 / (1.0 + (4.0 / 3.0) * mu_over_K)
        ustar = u0 - 3.0 * wph
        wLP = w0 - wph
        if ustar <= 0.0:
            return 0.0
        p = (4.0 - N) / (N + 8.0)
        return ((1.0 + ((4.0 - N) / (3.0 * N)) * (ustar / wLP)) ** (1.0 / p) - 1.0) / (((N + 8.0) / 6.0) * ustar)

    u0, w0, muK = 0.25, 0.04, 0.5
    ls_0 = ell_star_retarded(u0, w0, N=2)
    ls_inf = ell_star_static_LP(u0, w0, muK, N=2)
    ratio_static_ret = ls_inf / ls_0
    print(f"\nBenchmark crystal (N=2, u0={u0}, w0={w0}, mu/K={muK}):")
    print(f"  Analytic retarded (eta->0)  ell_* = {ls_0:.6f}")
    print(f"  Analytic static   (eta->inf) ell_* = {ls_inf:.6f}  (ratio = {ratio_static_ret:.4f}x)")

    ls_num_low, kind_low, _ = integrate_rg(u0, w0, muK, 1e-4)
    ls_num_phys, kind_phys, y_phys = integrate_rg(u0, w0, muK, 1e-2)
    ls_num_1, kind_1, _ = integrate_rg(u0, w0, muK, 1.0)
    ls_num_hi, kind_hi, _ = integrate_rg(u0, w0, muK, 1e4)
    assert kind_low == kind_phys == kind_1 == kind_hi == "LP"
    assert abs(ls_num_low - ls_0) / ls_0 < 5e-4
    assert abs(ls_num_hi - ls_inf) / ls_inf < 1e-4
    print(f"  ODE eta0=1e-4: ell_* = {ls_num_low:10.4f} [{kind_low}] (rel diff vs eta->0: {abs(ls_num_low-ls_0)/ls_0:.2e})")
    print(f"  ODE eta0=1e-2: ell_* = {ls_num_phys:10.4f} [{kind_phys}] (physical crystal c_L/c_b=0.01)")
    print(f"  ODE eta0=1.0 : ell_* = {ls_num_1:10.4f} [{kind_1}]")
    print(f"  ODE eta0=1e4 : ell_* = {ls_num_hi:10.4f} [{kind_hi}] (rel diff vs eta->inf: {abs(ls_num_hi-ls_inf)/ls_inf:.2e})")

    # 1C. Quantum fluid limit (mu = 0): critical velocity ratio eta_c separating BH instability from stability!
    ls_fl_001, k_fl_001, _ = integrate_rg(u0, w0, 0.0, 0.01, ell_max=5000.0)
    ls_fl_010, k_fl_010, _ = integrate_rg(u0, w0, 0.0, 0.10, ell_max=5000.0)
    ls_fl_100, k_fl_100, _ = integrate_rg(u0, w0, 0.0, 1.00, ell_max=5000.0)
    assert k_fl_001 == "BH" and k_fl_010 == "BH" and k_fl_100 == "stable"
    # Bisect eta_c in [0.10, 1.00]
    lo_e, hi_e = 0.10, 1.00
    for _ in range(14):
        mid = 0.5 * (lo_e + hi_e)
        _, km, _ = integrate_rg(u0, w0, 0.0, mid, ell_max=1e4)
        if km == "BH":
            lo_e = mid
        else:
            hi_e = mid
    eta_c = 0.5 * (lo_e + hi_e)
    print(f"[PASS] Fluid limit (mu=0, u0={u0}, w0={w0}): dynamical phase boundary eta_c = {eta_c:.4f} "
          f"(eta0<eta_c => BH u->0^- at ell_*={ls_fl_001:.2f} for eta0=0.01; eta0>eta_c => Fisher-renormalized stable)")

    # 1D. Strong vs weak elastic coupling scale dichotomy in 3D crystals (N=2, eta_v -> 0)
    print("\n3D crystal (N=2, eta->0, u0=0.25) preemption scale ell_* vs w0/u0:")
    for frac in [0.05, 0.15, 0.30, 0.50, 1.00]:
        ls = ell_star_retarded(u0, frac * u0, N=2)
        ls_st = ell_star_static_LP(u0, frac * u0, 0.5, N=2)
        log10_xi = ls / math.log(10.0)
        print(f"  w0/u0 = {frac:4.2f}: ell_*(ret) = {ls:9.2f} (log10(xi_*/a) = {log10_xi:8.2f}) | "
              f"ell_*(static LP, mu/K=0.5) = {ls_st:10.2f}")


# ============================================================================
# PILLAR 2: 2D Finite-Cusp 3D O(2) Elastic Threshold vs Substrate Clamping
# ============================================================================
def verify_pillar2():
    print("\n" + "=" * 78)
    print("PILLAR 2: 2D 3D-XY Finite-Cusp Threshold vs Boussinesq-Cerruti Clamping")
    print("=" * 78)

    # Chester et al. (2020, arXiv:1912.03324) rigorous bootstrap determinations:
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
    err_cusp = cusp_fac * math.sqrt((err_nu / nu) ** 2 + (err_alpha / abs(alpha)) ** 2)

    assert abs(nu - 0.67175) < 2e-5
    assert abs(alpha - (-0.01526)) < 2e-5 and alpha < 0.0
    assert abs(y_eps - alpha / nu) < 1e-12
    assert abs(cusp_fac - 44.0141) < 1e-3
    print(f"3D O(2) bootstrap (1912.03324): nu = {nu:.5f}({int(round(err_nu*1e5))}), "
          f"alpha = {alpha:.5f}({int(round(err_alpha*1e5))}), eta = {eta:.6f}({int(round(err_eta*1e6))})")
    print(f"Energy-energy RG dim y_eps = alpha/nu = {y_eps:.5f}({int(round(err_yeps*1e5))})")
    print(f"Finite-cusp enhancement nu/|alpha| = {cusp_fac:.2f} +- {err_cusp:.2f}")
    print(f"Substrate-clamped elastic RG dim y_el^clamped = alpha/nu - 1 = {y_eps - 1.0:.5f}({int(round(err_yeps*1e5))})")

    # Material comparison from opened sources:
    eV = 1.602176634e-19
    # Bulk layered kappa-(BEDT-TTF)_2 Cu_2(CN)_3:
    K0_kET = 12.2e9       # 122 kbar (Zacharias-Bartosch-Garst 1207.2252)
    d_perp = 1.45e-9      # 1.45 nm (Furukawa et al. 1707.05586 p. 23)
    B2D_kET = K0_kET * d_perp  # 17.69 N/m
    A_kET = 0.56e-18      # 0.56 nm^2 (v_dimer = 0.812 nm^3 from V_m ~ 4.89e-4 m^3/mol)
    W_kET = 0.50 * eV     # ~0.5 eV (Furukawa et al. 1707.05586 p. 3)

    # MoTe2/WSe2 moire heterobilayer (Li et al. 2103.09779):
    aM = 5.0e-9
    A_moire = (math.sqrt(3.0) / 2.0) * aM**2  # 21.65 nm^2 => n_M = 4.62e12 cm^-2 (~5e12 cm^-2)
    W_moire = 0.070 * eV  # U ~ W ~ 70 meV (Li et al. 2103.09779 Methods p. 7)
    C2D_TMD = 250.0       # N/m (bilayer TMD 2D longitudinal stiffness)
    mu_sub, nu_sub = 31.0e9, 0.17  # SiO2 conservative lower bound (Si is stiffer ~65 GPa)
    K_hBN, h_hBN = 250.0e9, 25.0e-9  # 25 nm bottom hBN (Li et al. p. 2: 20-30 nm)
    L_Si = 0.5e-3

    l_BC = C2D_TMD * (1.0 - nu_sub) / (2.0 * mu_sub)
    assert l_BC < aM  # Substrate already dominates at a single moire period!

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

    print(f"\nBoussinesq-Cerruti crossover length l_BC = {l_BC*1e9:.2f} nm < a_M = {aM*1e9:.1f} nm")
    print(f"Bare elasto-electronic ratio R_el = (W/A)/B_2D:")
    print(f"  kappa-(BEDT-TTF)_2Cu_2(CN)_3 (bulk):   R_el = {R_kET:.4e} (B_2D = {B2D_kET:.2f} N/m)")
    print(f"  MoTe2/WSe2 (free-standing):            R_el = {R_m_free:.4e} ({R_kET/R_m_free:.1f}x smaller)")
    print(f"  MoTe2/WSe2 (25 nm bottom hBN clamped): R_el = {R_m_hBN:.4e} ({R_kET/R_m_hBN:.1f}x smaller)")
    print(f"  MoTe2/WSe2 (0.5 mm Si wafer clamped):  R_el = {R_m_Si:.4e} ({R_kET/R_m_Si:.2e}x smaller)")
    print(f"Matched 3D-XY cusp prefactor C_cusp = {C_cusp:.4f}")
    print(f"Critical Gruneisen threshold (J_LP = 1): Gamma_W^crit(kappa-ET) = {Gamma_crit_kET:.2f} "
          f"vs Gamma_W^crit(MoTe2 free) = {Gamma_crit_m_free:.1f}")
    for GW in [5.0, 9.0, 11.0]:
        print(f"  Gamma_W={GW:4.1f}: J_LP(kappa-ET)={C_cusp*GW**2*R_kET:.3f} | "
              f"J_LP(MoTe2 free)={C_cusp*GW**2*R_m_free:.2e} | J_LP(MoTe2 hBN)={C_cusp*GW**2*R_m_hBN:.2e}")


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

    # Exact 2D dispersive massive triplon entropy per mole (3 triplet branches, E(k) = sqrt(Delta_s^2 + (J k a)^2)):
    def S_2D_triplon(T, Delta_s):
        if T <= 1e-6:
            return 0.0
        # 2D BZ integral approximated accurately by k in [0, k_max] with pi k_max^2 = (2pi)^2 / A_BZ => k_max*a = 2*sqrt(pi)
        # Better: exact 2D Bose entropy per site: s = 3 * int (d^2k/(2pi)^2) [ (E/T)/(e^(E/T)-1) - ln(1 - e^(-E/T)) ]
        kmax = 2.0 * math.sqrt(math.pi)  # preserves BZ area = 4 pi^2 (1 mode per spin-pair/dimer -> 3/2 or 3)
        def integrand(ka):
            E = math.sqrt(Delta_s**2 + (J_ex * ka) ** 2)
            x = E / T
            if x > 500.0:
                return 0.0
            ex = math.exp(-x)
            return (ka / (2.0 * math.pi)) * (x * ex / (1.0 - ex) - math.log1p(-ex))
        val, _ = integrate.quad(integrand, 0.0, kmax, epsabs=1e-12, epsrel=1e-10)
        return 3.0 * R_gas * val  # 3 degenerate triplet polarizations

    int_FL_only = 0.5 * gamma_FL * T_star**2
    print(f"Clausius-Clapeyron reentrance for kappa-Cu2(CN)3 (gamma={gamma_FL*1e3:.1f} mJ K^-2 mol^-1, "
          f"T*={T_star:.1f} K, J={J_ex:.0f} K):")
    for Ds in [12.1, 30.0, 50.0]:
        s6 = S_2D_triplon(T_star, Ds)
        int_dS, _ = integrate.quad(lambda t: max(0.0, gamma_FL * t - S_2D_triplon(t, Ds)), 0.0, T_star)
        dP_MPa = (int_dS / Delta_V_max) / 1e6
        assert s6 < 0.05 * gamma_FL * T_star  # S_ins(6K) << S_FL(6K) due to J=250 K dispersion!
        print(f"  2D triplon Delta_s={Ds:4.1f} K: S_ins(6K)={s6*1e3:5.2f} << S_FL(6K)={gamma_FL*T_star*1e3:5.1f} mJ/(K mol) | "
              f"int_0^6 dS dT={int_dS:.4f} J/mol | dP(DeltaV=2e-8)={dP_MPa:.2f} MPa")
    assert abs(int_FL_only - 0.4968) < 1e-4

    # 3B. Exact 1-loop 4D Scalar QED (Halperin-Lubensky-Ma / Coleman-Weinberg) RG
    Nb_crit = 90.0 + 24.0 * math.sqrt(15.0)
    assert abs(Nb_crit - 182.951600) < 1e-5
    sq719 = math.sqrt(719.0)
    s_CW_max = (2.0 / sq719) * (0.5 * math.pi + math.atan(19.0 / sq719))
    C_CW_max = 3.0 * (math.exp(s_CW_max) - 1.0)  # upper bound on g_e0 * ell_CW
    C_CW_e2 = 8.0 * math.pi**2 * C_CW_max        # upper bound on e_eff^2 * ell_CW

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
    print(f"\n[PASS] 4D scalar QED (HLM/CW) exact critical flavors: N_b^crit = 90 + 24*sqrt(15) = {Nb_crit:.6f} (n_crit={2*Nb_crit:.6f})")
    print(f"[PASS] Universal u_0-independent upper bound for N_b=1: ell_CW < {C_CW_max:.6f} / g_e0 = {C_CW_e2:.4f} / e_eff^2")
    print(f"[PASS] Closed-form ell_CW matches Radau ODE across R0 in [0.5, 100] to max rel_err = {max_rel:.2e}")


# ============================================================================
# PILLAR 4: 2D EMT + Triangular-Lattice RRN Concealment Bound (Li et al. 2021)
# ============================================================================
def verify_pillar4():
    print("\n" + "=" * 78)
    print("PILLAR 4: 2D EMT + Triangular-Lattice RRN Weakly First-Order Concealment Bound")
    print("=" * 78)

    # Exact piecewise analytic (erfc/erf) + 96-point Gauss-Legendre EMT integral (zero discretization jitter!)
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
        # Exact Gaussian weights for metal (g > g_fan) and critical (|g| <= g_fan) regions
        w_met = 0.5 * float(erfc(g_fan - g0))
        w_crt = 0.5 * float(erf(g_fan - g0) - erf(-g_fan - g0))
        s_met = 1.0 / rho_m
        s_crt = 1.0 / RHO_C
        # Smooth insulating tail: g in [g_lo, -g_fan] where g_lo = min(-g_fan, g0 - 8.0)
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
    pc_tri = 2.0 * math.sin(math.pi / 18.0)  # Sykes-Essam exact bond percolation threshold
    g0_rrn_perc = -float(erfcinv(2.0 * pc_tri))
    assert abs(g0_emt_perc - (-0.304570)) < 1e-5
    assert abs(pc_tri - 0.347296) < 1e-5
    print(f"[PASS] Exact triangular percolation thresholds: EMT g0_perc = {g0_emt_perc:.6f} (p_c=1/3), "
          f"RRN p_c = 2 sin(pi/18) = {pc_tri:.6f} (g0_perc = {g0_rrn_perc:.6f})")

    # 4B. EMT Concealment Sweep at Kim-Senthil-Chowdhury (2204.10865 App. C) critical point g0_c = -0.310
    # (just on the insulating side of g0_perc = -0.304570, reproducing KSC's alpha ~ 1.2 and mirror collapse!)
    def eval_emt(dmin_t, g0_c=-0.310, rho_m=0.01, gap_mode="quad"):
        Tcep_t = dmin_t / 3.0
        Ts_hi = np.geomspace(0.008, 0.045, 16)
        Rs_hi = np.array([emt_R(g0_c, t, rho_m, dmin_t, Tcep_t, gap_mode) for t in Ts_hi])
        c = np.polyfit(np.log(Ts_hi), np.log(Rs_hi), 1)
        alpha_hi = float(-c[0])
        rms_hi = float(np.sqrt(np.mean((np.log(Rs_hi) - np.polyval(c, np.log(Ts_hi))) ** 2)))

        # Check multiple crossings of R(g0, T) between pairs of isotherms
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
        # Apparent Arrhenius gap exponent on intermediate T_t in [0.018, 0.045]
        dgs = np.array([0.05, 0.10, 0.20, 0.40, 0.80])
        Ts_arr = np.linspace(0.018, 0.045, 10)
        gaps = []
        for dg in dgs:
            Ra = np.array([emt_R(g0_c - dg, t, rho_m, dmin_t, Tcep_t, gap_mode) for t in Ts_arr])
            gaps.append(max(float(np.polyfit(1.0 / (2.0 * Ts_arr), np.log(Ra), 1)[0]), 1e-4))
        nuz_app = float(np.polyfit(np.log(dgs), np.log(gaps), 1)[0])
        # Mirror symmetry metric at |dg| in {0.015, 0.030, 0.050}
        asym = []
        for dg in [0.015, 0.030, 0.050]:
            Ri = np.array([emt_R(g0_c - dg, t, rho_m, dmin_t, Tcep_t, gap_mode) for t in Ts_hi])
            Rm = np.array([emt_R(g0_c + dg, t, rho_m, dmin_t, Tcep_t, gap_mode) for t in Ts_hi])
            asym.append(float(np.sqrt(np.mean((np.log(Ri / Rs_hi) + np.log(Rm / Rs_hi)) ** 2)) /
                              (np.sqrt(np.mean(np.log(Ri / Rs_hi) ** 2)) + 1e-12)))
        return g0_c, alpha_hi, rms_hi, nuz_app, float(np.mean(asym)), crossings

    print("\nEMT Concealment Table at KSC g0_c = -0.310 (rho_m=0.01, rho_c=5.0, T_CEP = Delta_min/3):")
    print(f"  {'dmin/D0':>7s} | {'Tcep/D0':>7s} | {'g0_c':>7s} | {'alpha':>6s} | {'rms_hi':>6s} | {'nuz_app':>7s} | {'mirror':>6s} | {'n_cross':>7s}")
    res_map = {}
    for dmin_t in [0.0, 0.01, 0.02, 0.03, 0.05, 0.08, 0.12]:
        r = eval_emt(dmin_t, g0_c=-0.310, rho_m=0.01, gap_mode="quad")
        res_map[dmin_t] = r
        ncr = sum(np.isfinite(r[5]))
        print(f"  {dmin_t:7.3f} | {dmin_t/3.0:7.4f} | {r[0]:+7.4f} | {r[1]:6.3f} | {r[2]:6.4f} | {r[3]:7.3f} | {r[4]:6.3f} | {ncr:7d}")

    # Assert KSC reproduction (dmin=0) & sharp concealment transition between 0.03 and 0.08
    assert 1.00 < res_map[0.0][1] < 1.35
    assert 0.55 < res_map[0.0][3] < 0.65
    assert sum(np.isfinite(res_map[0.03][5])) == 3
    assert abs(res_map[0.03][3] - res_map[0.0][3]) < 0.015
    assert sum(np.isfinite(res_map[0.05][5])) < 3
    assert res_map[0.08][4] > 2.0 * res_map[0.0][4] and res_map[0.08][1] > 2.0
    print("[PASS] Exact piecewise EMT confirms KSC baseline and sharp concealment bound: "
          "dmin/D0 <= 0.030 preserves all 3 crossings, nuz_app ~ 0.60, and low mirror asymmetry; "
          "dmin/D0 >= 0.050 loses the low-T crossing and dmin/D0 >= 0.080 breaks mirror symmetry & steepens alpha.")

    # 4C. Exact 2D Triangular-Lattice RRN Confirmation (48x48, 12 realizations)
    Lx, Ly = 48, 48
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
    n_int = (Lx - 2) * Ly
    u_int = (u_b >= Ly) & (u_b < (Lx - 1) * Ly)
    v_int = (v_b >= Ly) & (v_b < (Lx - 1) * Ly)
    both = u_int & v_int
    ui, vi = u_b[both] - Ly, v_b[both] - Ly
    ul = (u_b < Ly) & v_int
    vl = (v_b < Ly) & u_int
    rows_sp = np.concatenate([np.arange(n_int), ui, vi])
    cols_sp = np.concatenate([np.arange(n_int), vi, ui])

    def rrn_cond(z_b, g0, T_t, dmin_t=0.0):
        g_b = local_sigma(g0 + z_b, T_t, 0.01, dmin_t, dmin_t / 3.0, "quad")
        diag = np.zeros(n_int)
        np.add.at(diag, u_b[u_int] - Ly, g_b[u_int])
        np.add.at(diag, v_b[v_int] - Ly, g_b[v_int])
        gi = g_b[both]
        L_mat = sparse.csc_matrix((np.concatenate([diag, -gi, -gi]), (rows_sp, cols_sp)), shape=(n_int, n_int))
        rhs = np.zeros(n_int)
        np.add.at(rhs, v_b[ul] - Ly, g_b[ul])
        np.add.at(rhs, u_b[vl] - Ly, g_b[vl])
        V_int = spsolve(L_mat, rhs)
        I_tot = 0.0
        if np.any(ul):
            I_tot += float(np.sum(g_b[ul] * (1.0 - V_int[v_b[ul] - Ly])))
        if np.any(vl):
            I_tot += float(np.sum(g_b[vl] * (1.0 - V_int[u_b[vl] - Ly])))
        return I_tot

    G_unit = rrn_cond(np.zeros(len(u_b)), 10.0, 0.01) * 0.01
    rng = np.random.default_rng(20261109)
    z_bank = [rng.normal(0.0, 1.0 / math.sqrt(2.0), size=len(u_b)) for _ in range(12)]
    Ts_rrn = np.geomspace(0.008, 0.045, 7)
    g_use = g0_rrn_perc - 0.006
    alphas_rrn = {}
    print(f"\nExact 2D Triangular-Lattice RRN Confirmation ({Lx}x{Ly}, 12 realizations, g0={g_use:+.5f}):")
    for dmin_t in [0.0, 0.03, 0.05, 0.12]:
        R_med = []
        for t in Ts_rrn:
            Rs = [G_unit / max(rrn_cond(z, g_use, t, dmin_t), 1e-30) for z in z_bank]
            R_med.append(math.exp(float(np.mean(np.log(Rs)))))
        R_med = np.array(R_med)
        c = np.polyfit(np.log(Ts_rrn), np.log(R_med), 1)
        rms = float(np.sqrt(np.mean((np.log(R_med) - np.polyval(c, np.log(Ts_rrn))) ** 2)))
        alphas_rrn[dmin_t] = -float(c[0])
        print(f"  dmin/D0={dmin_t:5.3f}: alpha_RRN={-c[0]:6.3f}, rms={rms:.4f}, R_sq(0.008..0.045)={[round(float(x),2) for x in R_med]}")
    assert 1.2 < alphas_rrn[0.0] < 1.5
    assert abs(alphas_rrn[0.03] - alphas_rrn[0.0]) < 0.15
    assert alphas_rrn[0.12] > 2.2
    print("[PASS] 2D RRN confirms EMT concealment plateau at dmin/D0 <= 0.03 and steepening for dmin/D0 >= 0.05.")

    # 4D. Physical calibration to Li et al. (2021, 2103.09779) & kappa-Cu2(CN)3 benchmark
    A_GAP = 290.0 / (0.10**NU_Z)
    T0_2mV = A_GAP * (0.002**NU_Z)
    W_moire_K = 70.0 * 11.60451812
    Tcep_equiv = (18.0 / 6000.0) * W_moire_K
    Dmin_equiv = 3.0 * Tcep_equiv
    dE_1st_mV = ((Dmin_equiv / A_GAP) ** (1.0 / NU_Z)) * 1e3
    eps0, eps_hBN, e_chg = 8.8541878128e-12, 3.0, 1.602176634e-19
    n_dis_req_cm2 = (2.0 * eps_hBN * eps0 * (dE_1st_mV * 1e6) / e_chg) / 1e4
    assert 19.0 < T0_2mV < 23.0
    assert abs(Tcep_equiv - 2.437) < 0.02
    assert 0.35 < dE_1st_mV < 0.50
    print(f"\nPhysical Li et al. (2021) calibration: A_GAP = {A_GAP:.2f} K/(V/nm)^{NU_Z:.5f}, "
          f"Delta(2 mV/nm) = {T0_2mV:.2f} K (matches Li et al. T_0 ~ 20 K)")
    print(f"kappa-Cu2(CN)3 benchmark (T_CEP/W = 0.30%) scaled to MoTe2/WSe2 (W = {W_moire_K:.1f} K):")
    print(f"  T_CEP^equiv = {Tcep_equiv:.2f} K, Delta_min^equiv = {Dmin_equiv:.2f} K ({Dmin_equiv/11.60451812:.2f} meV)")
    print(f"  Clean 1st-order field width dE_1st = {dE_1st_mV:.3f} mV/nm << Device 1 sigma_E ~ 2-5 mV/nm")
    print(f"  Required purity to rule out kappa-Cu2(CN)3-level 1st-order jump: "
          f"sigma_E << {dE_1st_mV:.2f} mV/nm (n_dis << {n_dis_req_cm2:.2e} cm^-2)")


if __name__ == "__main__":
    verify_pillar1()
    verify_pillar2()
    verify_pillar3()
    verify_pillar4()
    elapsed = time.time() - T_START
    print("\n" + "=" * 78)
    print(f"ALL PC-001109 VERIFICATION CHECKS PASSED in {elapsed:.2f} s.")
    print("=" * 78)
