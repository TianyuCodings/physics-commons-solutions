#!/usr/bin/env python3
"""
Verification script for PC-000777:
Coupled Osmotic-Reannealing-Hydrolysis-Fidelity Bounds and Architectural
Phase Diagram for Evolvable Protocells.

Uses only Python standard library, numpy, and scipy. No network access.
Reproduces every analytical quantity, ODE check, mixed-ion Donnan check,
sensitivity sweep, and Monte Carlo check in SOLUTION.md.
"""

import time
import numpy as np
from scipy.special import lambertw
from scipy.optimize import brentq, minimize_scalar
from scipy.integrate import solve_ivp


# =============================================================================
# 1. PHYSICAL CONSTANTS & PUBLISHED EXPERIMENTAL ANCHORS
# =============================================================================
R_GAS = 8.314462618      # J / (mol K)
K_B   = 1.380649e-23     # J / K
N_A   = 6.02214076e23    # mol^-1
KCAL_TO_J = 4184.0

T_COLD   = 298.15        # 25 C (K)
T_REF    = 348.15        # 75 C (K) — Adamala & Szostak (2013), Science 342:1098
T_HOT_75 = 348.15        # 75 C (K) — direct measurement (zero Arrhenius extrapolation on k_hyd_h)
T_HOT_90 = 363.15        # 90 C (K) — thermal strand separation inside vesicles (Mansy & Szostak 2008)

# RNA cleavage rates at 75 C (Adamala & Szostak 2013, Science 342:1098-1100)
K_HYD_75_MG  = 0.074 / 3600.0  # s^-1 (50 mM Mg2+, unchelated)
K_HYD_75_CIT = 0.004 / 3600.0  # s^-1 (50 mM Mg2+ + 200 mM citrate, 4 eq)
EA_STD_KCAL  = 29.0            # kcal/mol (~121.3 kJ/mol; Oivanen et al. 1998; Li & Breaker 1999)
EA_LOW_KCAL  = 20.0            # kcal/mol (~83.7 kJ/mol; lower-bound sensitivity)

# Nonenzymatic primer extension rates (s^-1)
K_EXT_CIT_2MI = 0.67 / 3600.0          # Adamala & Szostak 2013 (50 mM Mg2+ + 200 mM citrate, 2-MeImpG)
K_EXT_MG_2MI  = 1.40 / 3600.0          # Adamala & Szostak 2013 (50 mM Mg2+, unchelated, 2-MeImpG)
CITRATE_COST  = 1.40 / 0.67            # 2.08955... catalytic slowdown of 4 eq citrate
# 2-AI reference rate: Jin et al. 2018 JACS (6.3 h^-1 for 2-AIpG at pH 7.5; Li et al. 2017 JACS)
K_EXT_2AI_REF = 6.30 / 3600.0
K_EXT_CIT_2AI = K_EXT_2AI_REF / CITRATE_COST  # 3.015 h^-1 (citrate-adjusted 2-AI benchmark)
# Upper-bound single-step Watson-Crick U:A rate: Acikgoz, Nisler, Essex, & Szostak 2026 bioRxiv
K_EXT_2AI_MAX = 26.0 / 3600.0

# RNA duplex reannealing rate constant (Todisco, Ding, & Szostak 2024 NAR: 10^6 - 10^7 M^-1 s^-1)
K_ANN_LOW  = 1.0e6   # M^-1 s^-1 (conservative lower bound for unstructured duplexes)
K_ANN_FOLD = 1.0e5   # M^-1 s^-1 (sensitivity: 10x slowed by intramolecular folding)
K_ANN_TYP  = 1.0e7   # M^-1 s^-1 (typical upper value in Todisco et al. 2024)

# dsRNA helical cleavage protection (Soukup & Breaker 1999 RNA: ~10x measured, <=100x conformational limit)
BETA_DS_STD = 0.10
BETA_DS_OPT = 0.01

# Minimum functional self-copying polymerase ribozyme length & copying error rates
L_QT45       = 45    # Gianni et al. 2026 Science (QT45 polymerase ribozyme)
MU_QT45      = 0.059 # Gianni et al. 2026 Science (94.1% per-nt fidelity)
MU_DUZ_3H    = 0.073 # Duzdevich et al. 2021 NAR (3 h standard / MeNC bridged-dinucleotide pool)
MU_DUZ_1H    = 0.085 # Duzdevich et al. 2021 NAR (1 h standard 2-AI pool)
MU_LEU_MEAN  = 0.179 # Leu et al. 2011 NAR (mean across C:99.4%, U:83%, A:75%, G:71% templates)

# Polyelectrolyte & fatty-acid vesicle parameters
PHI_SSRNA = 0.30     # Manning (1969) osmotic coefficient for ssRNA (xi ~ 1.65)
PHI_STRETCH = 0.50   # Optimistic stretched ssRNA Manning limit (xi ~ 1.0)
PHI_DSRNA = 0.12     # dsRNA helical Manning osmotic coefficient (xi ~ 4.2)
PHI_MG_COND = 0.15   # Divalent Mg2+ counterion condensation (half monovalent uncondensed charge)
A0_OA     = 0.35e-18 # m^2 (oleic acid headgroup area ~0.30-0.35 nm^2; Kindt et al. 2020)
SIGMA_STD = 1.0e-3   # N/m (1 mN/m ~ 10% of ~10 mN/m lysis tension; Chen & Szostak 2004)
SIGMA_LOW = 0.1e-3   # N/m (0.1 mN/m sensitivity: weak 0.85% chemical-potential bias)
SIGMA_CRS = 5.0e-3   # N/m (5 mN/m ~ 50% of ~10 mN/m lysis tension)


# =============================================================================
# 2. CORE ANALYTICAL & NUMERICAL FUNCTIONS
# =============================================================================
def k_hyd_T(T_K, k_ref, Ea_kcal=EA_STD_KCAL):
    return k_ref * np.exp(-(Ea_kcal * KCAL_TO_J / R_GAS) * (1.0 / T_K - 1.0 / T_REF))


def euler_lotka_H_crit(Q=1.0, include_daughter_cleavage=True):
    """Discrete-renewal survival threshold H_crit solving Q e^{-3H/2} + e^{-H} = 1."""
    if not include_daughter_cleavage:
        return float(np.log(1.0 + Q))
    return float(brentq(lambda H: Q * np.exp(-1.5 * H) + np.exp(-H) - 1.0, 1e-12, 2.0))


def optimal_cycle_hazard(L_strand, c0_M, k_ext, k_ann, k_hyd_c, k_hyd_h,
                         tau_h, beta_ds=BETA_DS_STD, L_copy=None):
    """
    Theorem 1A: Closed-form global minimum cleavage hazard H_min over all
    cold-phase durations tau_c > 0 via the principal Lambert W_0 branch.
    """
    if L_copy is None:
        L_copy = float(L_strand)
    chi = (k_ann * c0_M * k_hyd_h * tau_h) / (beta_ds * k_hyd_c)
    w = float(np.real(lambertw((chi - 1.0) / np.e)))
    u_star = 1.0 + w
    tau_eff_star = u_star / (k_ann * c0_M)
    N_cyc_unc = L_copy / (k_ext * tau_eff_star)

    if N_cyc_unc >= 1.0:
        x_star = np.expm1(u_star)
        tau_c_star = x_star / (k_ann * c0_M)
        g_min = np.exp(u_star)
        H_min = (L_copy * (L_strand - 1.0) / k_ext) * (
            (1.0 - beta_ds) * k_hyd_c + beta_ds * k_hyd_c * g_min
        )
        N_cyc = N_cyc_unc
        T_rep = N_cyc * (tau_h + tau_c_star)
        regime = "multi-cycle"
    else:
        u_1 = (k_ann * c0_M * L_copy) / k_ext
        x_1 = np.expm1(u_1)
        tau_c_star = x_1 / (k_ann * c0_M)
        N_cyc = 1.0
        h_cyc = k_hyd_h * tau_h + k_hyd_c * (
            beta_ds * tau_c_star + (1.0 - beta_ds) * (L_copy / k_ext)
        )
        H_min = (L_strand - 1.0) * h_cyc
        T_rep = tau_h + tau_c_star
        regime = "single-cycle"

    return {
        "H_min": float(H_min),
        "N_cyc": float(N_cyc),
        "tau_c_star": float(tau_c_star),
        "T_rep_s": float(T_rep),
        "T_rep_h": float(T_rep / 3600.0),
        "chi": float(chi),
        "u_star": float(u_star),
        "regime": regime,
    }


def solve_c0_max(L_strand, k_ext, k_ann, k_hyd_c, k_hyd_h, tau_h, H_crit,
                 beta_ds=BETA_DS_STD, L_copy=None):
    Lc = float(L_strand) if L_copy is None else float(L_copy)
    H_floor = (L_strand - 1.0) * (k_hyd_h * tau_h + k_hyd_c * Lc / k_ext)
    if H_crit <= H_floor:
        return 0.0

    def f(log10_c0):
        return optimal_cycle_hazard(
            L_strand, 10.0**log10_c0, k_ext, k_ann, k_hyd_c, k_hyd_h,
            tau_h, beta_ds, Lc
        )["H_min"] - H_crit

    return float(10.0**brentq(f, -18.0, 2.0))


def c_tot_donnan_manning(R_m, sigma_Nm, L, phi=PHI_SSRNA, c_s_M=0.0, T=T_COLD):
    """
    Theorem 2A: Exact cancellation-free inversion of the coupled 1:1 Manning-Donnan
    and Young-Laplace osmotic equation for internal RNA strand molarity c_tot (M).
    """
    delta_M = (2.0 * sigma_Nm) / (R_m * R_GAS * T * 1000.0)
    alpha = phi * L
    num = delta_M * (delta_M + 4.0 * c_s_M)
    den = (delta_M + 2.0 * c_s_M) + np.sqrt(
        (alpha**2) * delta_M * (delta_M + 4.0 * c_s_M) + 4.0 * (c_s_M**2)
    )
    return float(num / den)


def c_tot_donnan_mixed(R_m, sigma_Nm, L, phi=PHI_SSRNA, c1_M=0.0, c2_M=0.0, T=T_COLD):
    """
    Mixed 1:1 (NaCl, c1_M) + 2:1 (MgCl2, c2_M) Donnan equilibrium solver.
    Solves electroneutrality alpha*c_tot = 2*c2*x^2 + c1*x - (c1 + 2*c2)/x
    coupled to Young-Laplace osmotic balance for Donnan Boltzmann factor x >= 1.
    """
    if c2_M == 0.0:
        return c_tot_donnan_manning(R_m, sigma_Nm, L, phi, c1_M, T)
    delta_M = (2.0 * sigma_Nm) / (R_m * R_GAS * T * 1000.0)
    alpha = phi * L
    c_minus = c1_M + 2.0 * c2_M

    def excess_osm(x):
        c_tot = (2.0 * c2_M * x * x + c1_M * x - c_minus / x) / alpha
        return (
            c_tot
            + c1_M * (x - 1.0)
            + c2_M * (x * x - 1.0)
            + c_minus * (1.0 / x - 1.0)
            - delta_M
        )

    hi = 1.0 + 1e-6
    while excess_osm(hi) < 0.0:
        hi *= 2.0
    x_sol = brentq(excess_osm, 1.0, hi, xtol=1e-14, rtol=1e-14)
    return float((2.0 * c2_M * x_sol * x_sol + c1_M * x_sol - c_minus / x_sol) / alpha)


def c_tot_quantization(R_m, N_strands=2.0):
    V_L = (4.0 / 3.0) * np.pi * (R_m**3) * 1000.0
    return float(N_strands / (N_A * V_L))


def solve_R_crit_osmotic(c0_max, sigma_Nm, L, phi=PHI_SSRNA, c_s_M=0.0,
                         M_eff=1.0, N_min_strands=2.0, c2_M=0.0):
    if c0_max <= 0.0:
        return float(np.inf)

    def f(log10_R):
        R = 10.0**log10_R
        c_tot = max(
            c_tot_donnan_mixed(R, sigma_Nm, L, phi, c_s_M, c2_M),
            c_tot_quantization(R, N_min_strands),
        )
        return c_tot / (2.0 * M_eff) - c0_max

    return float(10.0**brentq(f, -9.0, 3.0))


# =============================================================================
# 3. MAIN VERIFICATION SUITE
# =============================================================================
def main():
    t_start = time.time()
    kc_cit      = k_hyd_T(T_COLD,   K_HYD_75_CIT, EA_STD_KCAL)
    kh75_cit    = K_HYD_75_CIT
    kh90_cit    = k_hyd_T(T_HOT_90, K_HYD_75_CIT, EA_STD_KCAL)
    kc_mg       = k_hyd_T(T_COLD,   K_HYD_75_MG,  EA_STD_KCAL)
    kh75_mg     = K_HYD_75_MG
    kh90_mg     = k_hyd_T(T_HOT_90, K_HYD_75_MG,  EA_STD_KCAL)
    kc_cit_20   = k_hyd_T(T_COLD,   K_HYD_75_CIT, EA_LOW_KCAL)
    kh90_cit_20 = k_hyd_T(T_HOT_90, K_HYD_75_CIT, EA_LOW_KCAL)

    print("==========================================================================")
    print("PC-000777 VERIFICATION SUITE")
    print("==========================================================================")

    # -------------------------------------------------------------------------
    # CHECK 1: Arrhenius Hydrolysis Anchors (Adamala & Szostak 2013; Oivanen 1998)
    # -------------------------------------------------------------------------
    print("\n[CHECK 1] Hydrolysis rates anchored to Adamala & Szostak (2013) at 75 C")
    print(f"  50 mM Mg2+ unchelated (Ea=29 kcal/mol): k(25C)={kc_mg*3600:.2e}/h, "
          f"k(75C)={kh75_mg*3600:.4f}/h, k(90C)={kh90_mg*3600:.4f}/h")
    print(f"  50 mM Mg2+ + 200 mM citrate (Ea=29):    k(25C)={kc_cit*3600:.2e}/h, "
          f"k(75C)={kh75_cit*3600:.4f}/h, k(90C)={kh90_cit*3600:.4f}/h")
    print(f"  50 mM Mg2+ + 200 mM citrate (Ea=20):    k(25C)={kc_cit_20*3600:.2e}/h, "
          f"k(75C)={kh75_cit*3600:.4f}/h, k(90C)={kh90_cit_20*3600:.4f}/h")
    assert abs((kh75_mg / kh75_cit) - 18.5) < 1e-12
    assert abs((kh90_cit / kh75_cit) - 5.649) < 0.01

    # -------------------------------------------------------------------------
    # CHECK 2: Theorem 1A — Lambert-W Minimax, Curvature g'', & Direct ODE (Radau)
    # -------------------------------------------------------------------------
    print("\n[CHECK 2] Theorem 1A: Closed-Form Lambert-W Minimax, g''(x*), & Direct Coupled ODE")
    # Verify exact curvature identity g''(x*; chi) = 1 / ((1 + x*) * u*)
    max_g2_err = 0.0
    for chi_t in [0.05, 0.5, 1.0, 10.0, 1e4]:
        u_s = 1.0 + float(np.real(lambertw((chi_t - 1.0) / np.e)))
        x_s = np.expm1(u_s)
        g_prime = lambda x: (np.log1p(x) - (x + chi_t) / (1.0 + x)) / (np.log1p(x)**2)
        dx = 1e-6 * max(x_s, 1.0)
        g2_num = (g_prime(x_s + dx) - g_prime(x_s - dx)) / (2.0 * dx)
        g2_ana = 1.0 / ((1.0 + x_s) * u_s)
        max_g2_err = max(max_g2_err, abs(g2_num - g2_ana) / g2_ana)
    print(f"  Curvature identity g''(x*;chi) = 1/((1+x*)u*) max rel err (FD): {max_g2_err:.2e}")
    assert max_g2_err < 1e-9

    for c0 in [1e-4, 1e-6, 3.2588e-8, 1e-9]:
        res = optimal_cycle_hazard(L_QT45, c0, K_EXT_CIT_2AI, K_ANN_LOW, kc_cit, kh90_cit, 10.0, BETA_DS_STD)
        H_ana, tc_ana = res["H_min"], res["tau_c_star"]

        def ode_H(tc):
            S0 = c0 * np.exp(-(L_QT45 - 1.0) * kh90_cit * 10.0)
            k_ss = (L_QT45 - 1.0) * kc_cit
            k_ds = (L_QT45 - 1.0) * BETA_DS_STD * kc_cit

            def rhs(_t, y):
                S, Ids, _intS = y
                return [-K_ANN_LOW * S * S - k_ss * S, K_ANN_LOW * S * S - k_ds * Ids, S]

            sol = solve_ivp(rhs, [0.0, tc], [S0, 0.0, 0.0], method="Radau", rtol=1e-11, atol=1e-24)
            S_end, Ids_end, intS_end = sol.y[:, -1]
            surv = (S_end + Ids_end) / c0
            h_tot = -np.log(surv)
            dl_cyc = K_EXT_CIT_2AI * (intS_end / c0)
            return h_tot * max(1.0, L_QT45 / dl_cyc)

        opt = minimize_scalar(
            lambda ltc: ode_H(10.0**ltc),
            bounds=(np.log10(tc_ana) - 1.5, np.log10(tc_ana) + 1.5),
            method="bounded",
        )
        H_ode = float(opt.fun)
        tc_ode = float(10.0**opt.x)
        rel_diff = abs(H_ana - H_ode) / H_ode
        print(f"  c0={c0:.4e} M | H_ana={H_ana:.6e} (tc*={tc_ana:.3e}s) | "
              f"H_ode={H_ode:.6e} (tc_ode={tc_ode:.3e}s) | rel_diff={rel_diff:.2e}")
        assert H_ana <= H_ode * (1.0 + 1e-9)
        assert rel_diff < 2.0e-3

    # -------------------------------------------------------------------------
    # CHECK 3: Theorem 1B — Strand-Symmetry Attraction & Asymmetric-Rate Monotonicity
    # -------------------------------------------------------------------------
    print("\n[CHECK 3] Theorem 1B: Strand-Symmetry Global Attraction & Asymmetric-Rate Monotonicity")
    for eps in [0.01, 0.10, 0.50, 0.90, 0.99]:
        c0_t = 1e-5
        tc_t = 4.0e4
        W0, C0 = (1.0 + eps) * c0_t, (1.0 - eps) * c0_t
        Delta = W0 - C0
        z = K_ANN_LOW * Delta * tc_t
        int_C = (np.log(W0 / Delta) if z > 500 else np.log1p((C0 / Delta) * (-np.expm1(-z)))) / K_ANN_LOW
        int_W = Delta * tc_t + int_C
        h_W = kh90_cit * 10.0 + kc_cit * (BETA_DS_STD * tc_t + (1.0 - BETA_DS_STD) * (int_W / W0))
        h_C = kh90_cit * 10.0 + kc_cit * (BETA_DS_STD * tc_t + (1.0 - BETA_DS_STD) * (int_C / C0))
        b_W = (K_EXT_CIT_2AI / L_QT45) * (int_C / W0)
        b_C = (K_EXT_CIT_2AI / L_QT45) * (int_W / C0)
        assert b_C > b_W and h_W > h_C

    def max_c0_asym(rho):
        def max_ratio(c0):
            def neg_r(log_tc):
                tc = 10.0**log_tc

                def rdiff(eps):
                    W0, C0 = (1.0 + eps) * c0, (1.0 - eps) * c0
                    Delta = W0 - C0
                    if eps < 1e-12:
                        int_C = np.log1p(K_ANN_LOW * c0 * tc) / K_ANN_LOW
                        int_W = int_C
                    else:
                        z = K_ANN_LOW * Delta * tc
                        int_C = (np.log(W0 / Delta) if z > 500 else np.log1p((C0 / Delta) * (-np.expm1(-z)))) / K_ANN_LOW
                        int_W = Delta * tc + int_C
                    h_W = kh90_cit * 10.0 + kc_cit * (BETA_DS_STD * tc + (1.0 - BETA_DS_STD) * (int_W / W0))
                    h_C = kh90_cit * 10.0 + kc_cit * (BETA_DS_STD * tc + (1.0 - BETA_DS_STD) * (int_C / C0))
                    r_W = (K_EXT_CIT_2AI / L_QT45) * (int_C / W0) / ((L_QT45 - 1.0) * h_W)
                    r_C = ((K_EXT_CIT_2AI / rho) / L_QT45) * (int_W / C0) / ((L_QT45 - 1.0) * h_C)
                    return r_W - r_C

                eps_s = 0.0 if rdiff(0.0) <= 0.0 else brentq(rdiff, 0.0, 1.0 - 1e-12)
                W0, C0 = (1.0 + eps_s) * c0, (1.0 - eps_s) * c0
                Delta = W0 - C0
                if eps_s < 1e-12:
                    int_C = np.log1p(K_ANN_LOW * c0 * tc) / K_ANN_LOW
                    int_W = int_C
                else:
                    z = K_ANN_LOW * Delta * tc
                    int_C = (np.log(W0 / Delta) if z > 500 else np.log1p((C0 / Delta) * (-np.expm1(-z)))) / K_ANN_LOW
                    int_W = Delta * tc + int_C
                h_W = kh90_cit * 10.0 + kc_cit * (BETA_DS_STD * tc + (1.0 - BETA_DS_STD) * (int_W / W0))
                return -((K_EXT_CIT_2AI / L_QT45) * (int_C / W0) / ((L_QT45 - 1.0) * h_W))

            opt = minimize_scalar(neg_r, bounds=(1.5, 7.5), method="bounded")
            return -float(opt.fun)

        return float(10.0**brentq(lambda lc: max_ratio(10.0**lc) - 1.0, -10.0, -5.0))

    prev_c0m = np.inf
    for rho in [1.0, 2.0, 5.0, 10.0, 50.0, 100.0]:
        c0m = max_c0_asym(rho)
        print(f"  Asymmetry rho={rho:5.1f} -> balanced c0_max (H_eff=1) = {c0m*1e9:7.3f} nM")
        assert c0m < prev_c0m
        prev_c0m = c0m

    # -------------------------------------------------------------------------
    # CHECK 4: Theorem 1C — Euler-Lotka Thresholds + Branching MC + Rajamani-Eigen
    # -------------------------------------------------------------------------
    print("\n[CHECK 4] Theorem 1C: Euler-Lotka Survival Thresholds & Rajamani-Eigen Error Catastrophe")
    H_EL_1     = euler_lotka_H_crit(1.0, True)
    H_NOD_1    = euler_lotka_H_crit(1.0, False)
    Q_QT45     = (1.0 - MU_QT45)**L_QT45
    Q_QT45_30  = (1.0 - MU_QT45)**30   # Neutral-site sensitivity: 1/3 of sites neutral (L_eff=30)
    Q_DUZ_3H   = (1.0 - MU_DUZ_3H)**L_QT45
    Q_DUZ_1H   = (1.0 - MU_DUZ_1H)**L_QT45
    Q_LEU      = (1.0 - MU_LEU_MEAN)**L_QT45
    H_EL_QT45  = euler_lotka_H_crit(Q_QT45, True)
    H_EL_QT30  = euler_lotka_H_crit(Q_QT45_30, True)
    H_EL_DUZ3H = euler_lotka_H_crit(Q_DUZ_3H, True)
    H_EL_DUZ1H = euler_lotka_H_crit(Q_DUZ_1H, True)
    H_EL_LEU   = euler_lotka_H_crit(Q_LEU, True)
    H_FLOOR_0  = (L_QT45 - 1.0) * (kh90_cit * 10.0 + kc_cit * L_QT45 / K_EXT_CIT_2AI)
    print(f"  Q=1.00000: H_EL(w/ daughter)={H_EL_1:.6f}, H_noD=ln(2)={H_NOD_1:.6f}, H_cont=1.000000")
    print(f"  Q_QT45    ={Q_QT45:.5f} (mu=0.059) -> H_EL={H_EL_QT45:.5f} ({H_EL_1/H_EL_QT45:.2f}x tighter)")
    print(f"  Q_QT45(30)={Q_QT45_30:.5f} (1/3 neutral) -> H_EL={H_EL_QT30:.5f} ({H_EL_1/H_EL_QT30:.2f}x tighter)")
    print(f"  Q_Duzd3h  ={Q_DUZ_3H:.5f} (mu=0.073) -> H_EL={H_EL_DUZ3H:.5f} ({H_EL_1/H_EL_DUZ3H:.2f}x tighter)")
    print(f"  Q_Duzd1h  ={Q_DUZ_1H:.5f} (mu=0.085) -> H_EL={H_EL_DUZ1H:.5f} ({H_EL_1/H_EL_DUZ1H:.2f}x tighter)")
    print(f"  Q_Leu2011 ={Q_LEU:.5f} (mu=0.179) -> H_EL={H_EL_LEU:.5f} < H_floor(c0->0)={H_FLOOR_0:.5f} (c0_max=0)")
    assert H_EL_LEU < H_FLOOR_0

    rng = np.random.default_rng(20260777)

    def mc_renewal_R0(H, Q=1.0, include_d=True, n=250000):
        completed = rng.geometric(-np.expm1(-H), size=n) - 1
        p_d = Q * (np.exp(-0.5 * H) if include_d else 1.0)
        return float(np.mean(rng.binomial(completed, p_d)))

    for label, H_th, Q, inc_d in [
        ("Q=1 (with daughter cleavage)", H_EL_1, 1.0, True),
        ("Q=1 (no daughter cleavage)",   H_NOD_1, 1.0, False),
        ("Q_QT45 (with daughter)",       H_EL_QT45, Q_QT45, True),
    ]:
        r_lo = mc_renewal_R0(0.90 * H_th, Q, inc_d)
        r_eq = mc_renewal_R0(1.00 * H_th, Q, inc_d)
        r_hi = mc_renewal_R0(1.10 * H_th, Q, inc_d)
        print(f"  MC {label:28s}: R0(0.9H)={r_lo:.4f} > 1, R0(H)={r_eq:.4f} ~= 1, R0(1.1H)={r_hi:.4f} < 1")
        assert r_lo > 1.05 and abs(r_eq - 1.0) < 0.015 and r_hi < 0.95

    for name, mu in [
        ("Leu 2011 mean (0.179)",    MU_LEU_MEAN),
        ("Duzdevich 2021 1h (0.085)", MU_DUZ_1H),
        ("Duzdevich 2021 3h (0.073)", MU_DUZ_3H),
        ("QT45 2026 (0.059)",         MU_QT45),
    ]:
        L_eig = np.log(10.0) / mu
        L30   = np.log(10.0 + mu * 30.0 * 9.0) / mu
        L100  = np.log(10.0 + mu * 100.0 * 9.0) / mu
        print(f"  Rajamani-Eigen (r=10) {name:26s}: L_Eigen(no-stall)={L_eig:4.1f}, L*(S=30)={L30:4.1f}, L*(S=100)={L100:4.1f} nt")
        assert L_eig < L_QT45

    # -------------------------------------------------------------------------
    # CHECK 5: Theorem 2A — Manning-Donnan Inversion, CRS 2004, & Mixed-Ion Sensitivity
    # -------------------------------------------------------------------------
    print("\n[CHECK 5] Theorem 2A: Manning-Donnan Inversion, CRS (2004) Calibration, & Divalent/Freshwater Checks")
    max_rel_res = 0.0
    for d in np.logspace(-8, 0, 20):
        for cs in [0.0, 1e-4, 1e-2, 0.2, 0.5, 3.0]:
            for alpha in [0.0, 0.5, 1.0, 3.6, 13.5, 22.8]:
                num = d * (d + 4.0 * cs)
                den = (d + 2.0 * cs) + np.sqrt(alpha**2 * d * (d + 4.0 * cs) + 4.0 * cs**2)
                c = num / den
                donnan_term = (alpha * c)**2 / (np.sqrt((alpha * c)**2 + 4.0 * cs**2) + 2.0 * cs) if (alpha * c > 0 or cs > 0) else 0.0
                lhs = c + donnan_term
                max_rel_res = max(max_rel_res, abs(lhs - d) / d)
    print(f"  Max relative algebraic residual across 720 (Delta, c_s, alpha) triples: {max_rel_res:.2e}")
    assert max_rel_res < 1e-14

    c_crs = c_tot_donnan_manning(50e-9, SIGMA_CRS, 76, PHI_SSRNA, 0.0)
    c_nt_crs_mM = c_crs * 76.0 * 1e3
    sigma_for_260 = 5.0 * (260.0 / c_nt_crs_mM)
    sigma_th_mNm = (K_B * T_COLD / A0_OA) * 1e3
    print(f"  CRS (2004) check (impermeable buffer c_s=0, phi=0.30): R=50nm, L=76, sigma=5.0 mN/m -> c_nt={c_nt_crs_mM:.1f} mM")
    print(f"  Exp 260 mM tRNA maps to sigma={sigma_for_260:.3f} mN/m (~50% of ~10 mN/m lysis); k_B T / a_0 = {sigma_th_mNm:.2f} mN/m")
    assert abs(c_nt_crs_mM - 260.0) / 260.0 < 0.015

    # Donnan screening & mixed-ion (divalent Mg2+, dsRNA phi, freshwater) checks at R=5um, L=45
    c_sf = c_tot_donnan_manning(5e-6, SIGMA_STD, L_QT45, PHI_SSRNA, 0.0)
    c_dn = c_tot_donnan_manning(5e-6, SIGMA_STD, L_QT45, PHI_SSRNA, 0.2)
    donnan_boost = c_dn / c_sf
    print(f"  Donnan screening boost at R=5um, L=45, c_s=0.2M: c_tot={c_sf*1e6:.2f} uM -> {c_dn*1e6:.2f} uM ({donnan_boost:.2f}x; max 1+phi*L={1+PHI_SSRNA*L_QT45:.1f}x)")
    assert 13.5 < donnan_boost < 14.5

    c_fw1   = c_tot_donnan_mixed(5e-6, SIGMA_STD, L_QT45, PHI_SSRNA, 0.001, 0.0)
    c_fw1s  = c_tot_donnan_mixed(5e-6, SIGMA_STD, L_QT45, PHI_STRETCH, 0.001, 0.0)
    c_mg50  = c_tot_donnan_mixed(5e-6, SIGMA_STD, L_QT45, PHI_SSRNA, 0.0, 0.05)
    c_mg50c = c_tot_donnan_mixed(5e-6, SIGMA_STD, L_QT45, PHI_MG_COND, 0.0, 0.05)
    c_ds200 = c_tot_donnan_mixed(5e-6, SIGMA_STD, L_QT45, PHI_DSRNA, 0.2, 0.0)
    c_sea_m = c_tot_donnan_mixed(5e-6, SIGMA_STD, L_QT45, PHI_SSRNA, 0.5, 0.0)
    c_sea_d = c_tot_donnan_mixed(5e-6, SIGMA_STD, L_QT45, PHI_MG_COND, 0.5, 0.05)
    c_carb  = c_tot_donnan_mixed(5e-6, SIGMA_STD, L_QT45, PHI_SSRNA, 1.0, 0.0)
    print(f"  Mixed-ion & phi check (R=5um, L=45, sigma=1 mN/m):")
    print(f"    Freshwater 1mM NaCl (phi=0.30 / 0.50):    c_tot = {c_fw1*1e6:6.2f} / {c_fw1s*1e6:6.2f} uM ({c_fw1/c_sf:.2f}x vs salt-free)")
    print(f"    Zero-NaCl + 50mM MgCl2 (phi=0.30 / 0.15): c_tot = {c_mg50*1e6:6.2f} / {c_mg50c*1e6:6.2f} uM")
    print(f"    0.2M NaCl dsRNA (phi=0.12):               c_tot = {c_ds200*1e6:6.2f} uM (> ssRNA {c_dn*1e6:.2f} uM)")
    print(f"    Seawater 0.5M NaCl vs +50mM Mg2+(phi=0.15): {c_sea_m*1e6:6.2f} -> {c_sea_d*1e6:6.2f} uM")
    print(f"    Carbonate lake 1.0M NaCl (phi=0.30):      c_tot = {c_carb*1e6:6.2f} uM ({c_carb/c_sf:.2f}x vs salt-free)")
    assert c_ds200 > c_dn and c_sea_d > c_sea_m and c_mg50c > c_mg50 > c_fw1 > c_sf

    # -------------------------------------------------------------------------
    # CHECK 6: Theorem 2B — Clonal L=45 Osmotic No-Go & Sensitivity Table
    # -------------------------------------------------------------------------
    print("\n[CHECK 6] Theorem 2B: Clonal Full-Length (L=45) Osmotic No-Go & Parameter Sensitivity")
    # Tuple: (label, k_ext, k_ann, k_hyd_c, k_hyd_h, tau_h, beta_ds, sigma, phi, c1_M, c2_M, H_crit)
    regimes = [
        ("Citrate 2-MI (0.67/h), 90C, c_s=0.2M",              K_EXT_CIT_2MI, K_ANN_LOW,  kc_cit,    kh90_cit,    10.0, BETA_DS_STD, SIGMA_STD, PHI_SSRNA,   0.2,   0.0,  H_NOD_1),
        ("Citrate 2-MI (0.67/h), 75C [direct], c_s=0.2M",     K_EXT_CIT_2MI, K_ANN_LOW,  kc_cit,    kh75_cit,    10.0, BETA_DS_STD, SIGMA_STD, PHI_SSRNA,   0.2,   0.0,  H_NOD_1),
        ("Citrate 2-AI (3.015/h), 90C, c_s=0.2M [BENCHMARK]", K_EXT_CIT_2AI, K_ANN_LOW,  kc_cit,    kh90_cit,    10.0, BETA_DS_STD, SIGMA_STD, PHI_SSRNA,   0.2,   0.0,  H_NOD_1),
        ("Citrate 2-AI (3.015/h), 75C [direct], c_s=0.2M",    K_EXT_CIT_2AI, K_ANN_LOW,  kc_cit,    kh75_cit,    10.0, BETA_DS_STD, SIGMA_STD, PHI_SSRNA,   0.2,   0.0,  H_NOD_1),
        ("Citrate 2-AI, 90C, H_EL(Q=1)=0.562, c_s=0.2M",      K_EXT_CIT_2AI, K_ANN_LOW,  kc_cit,    kh90_cit,    10.0, BETA_DS_STD, SIGMA_STD, PHI_SSRNA,   0.2,   0.0,  H_EL_1),
        ("Citrate 2-AI, 90C, c_s=0.0M [salt-free]",           K_EXT_CIT_2AI, K_ANN_LOW,  kc_cit,    kh90_cit,    10.0, BETA_DS_STD, SIGMA_STD, PHI_SSRNA,   0.0,   0.0,  H_NOD_1),
        ("Citrate 2-AI, 75C [direct], c_s=0.0M [salt-free]",  K_EXT_CIT_2AI, K_ANN_LOW,  kc_cit,    kh75_cit,    10.0, BETA_DS_STD, SIGMA_STD, PHI_SSRNA,   0.0,   0.0,  H_NOD_1),
        ("Freshwater 1mM NaCl (phi=0.50), 90C, 2-AI",         K_EXT_CIT_2AI, K_ANN_LOW,  kc_cit,    kh90_cit,    10.0, BETA_DS_STD, SIGMA_STD, PHI_STRETCH, 0.001, 0.0,  H_NOD_1),
        ("Freshwater 1mM NaCl (phi=0.50), 75C [direct]",      K_EXT_CIT_2AI, K_ANN_LOW,  kc_cit,    kh75_cit,    10.0, BETA_DS_STD, SIGMA_STD, PHI_STRETCH, 0.001, 0.0,  H_NOD_1),
        ("Citrate 2-AI, 90C, Ea=20 kcal/mol, c_s=0.2M",       K_EXT_CIT_2AI, K_ANN_LOW,  kc_cit_20, kh90_cit_20, 10.0, BETA_DS_STD, SIGMA_STD, PHI_SSRNA,   0.2,   0.0,  H_NOD_1),
        ("Low tension sigma=0.1 mN/m, 90C, c_s=0.2M",         K_EXT_CIT_2AI, K_ANN_LOW,  kc_cit,    kh90_cit,    10.0, BETA_DS_STD, SIGMA_LOW, PHI_SSRNA,   0.2,   0.0,  H_NOD_1),
        ("Low tension sigma=0.1 mN/m, 75C [direct], 0.2M",    K_EXT_CIT_2AI, K_ANN_LOW,  kc_cit,    kh75_cit,    10.0, BETA_DS_STD, SIGMA_LOW, PHI_SSRNA,   0.2,   0.0,  H_NOD_1),
        ("Folded-RNA k_ann=1e5 (10x slower), 90C, 0.2M",      K_EXT_CIT_2AI, K_ANN_FOLD, kc_cit,    kh90_cit,    10.0, BETA_DS_STD, SIGMA_STD, PHI_SSRNA,   0.2,   0.0,  H_NOD_1),
        ("Typical k_ann=1e7 (Todisco 2024), 90C, 0.2M",       K_EXT_CIT_2AI, K_ANN_TYP,  kc_cit,    kh90_cit,    10.0, BETA_DS_STD, SIGMA_STD, PHI_SSRNA,   0.2,   0.0,  H_NOD_1),
        ("Citrate 2-AI + QT45 errors (mu=0.059), 90C, 0.2M",  K_EXT_CIT_2AI, K_ANN_LOW,  kc_cit,    kh90_cit,    10.0, BETA_DS_STD, SIGMA_STD, PHI_SSRNA,   0.2,   0.0,  H_EL_QT45),
        ("Citrate 2-AI + Duzd 3h (mu=0.073), 90C, 0.2M",      K_EXT_CIT_2AI, K_ANN_LOW,  kc_cit,    kh90_cit,    10.0, BETA_DS_STD, SIGMA_STD, PHI_SSRNA,   0.2,   0.0,  H_EL_DUZ3H),
        ("Citrate 2-AI + Duzd 1h (mu=0.085), 90C, 0.2M",      K_EXT_CIT_2AI, K_ANN_LOW,  kc_cit,    kh90_cit,    10.0, BETA_DS_STD, SIGMA_STD, PHI_SSRNA,   0.2,   0.0,  H_EL_DUZ1H),
        ("Unchelated seawater 2-AI (6.3/h), 90C, 0.5M NaCl",  K_EXT_2AI_REF, K_ANN_LOW,  kc_mg,     kh90_mg,     10.0, BETA_DS_STD, SIGMA_STD, PHI_SSRNA,   0.5,   0.0,  H_NOD_1),
        ("Seawater + 50mM Mg2+ mixed Donnan (phi=0.15), 90C", K_EXT_2AI_REF, K_ANN_LOW,  kc_mg,     kh90_mg,     10.0, BETA_DS_STD, SIGMA_STD, PHI_MG_COND, 0.5,   0.05, H_NOD_1),
        ("Unchelated seawater 2-AI (6.3/h), 75C [direct]",    K_EXT_2AI_REF, K_ANN_LOW,  kc_mg,     kh75_mg,     10.0, BETA_DS_STD, SIGMA_STD, PHI_SSRNA,   0.5,   0.0,  H_NOD_1),
        ("Extreme 5-way opt (26/h, 75C, b=0.01, 1s), 0.2M",   K_EXT_2AI_MAX, K_ANN_LOW,  kc_cit,    kh75_cit,     1.0, BETA_DS_OPT, SIGMA_STD, PHI_SSRNA,   0.2,   0.0,  H_NOD_1),
        ("Extreme 5-way opt + QT45 errors (mu=0.059), 0.2M",  K_EXT_2AI_MAX, K_ANN_LOW,  kc_cit,    kh75_cit,     1.0, BETA_DS_OPT, SIGMA_STD, PHI_SSRNA,   0.2,   0.0,  H_EL_QT45),
    ]
    c0_bench = None
    c0_sea = None
    for name, ke, ka, kc_v, kh_v, th, bd, sig, phi_v, c1_v, c2_v, hc in regimes:
        c0m = solve_c0_max(L_QT45, ke, ka, kc_v, kh_v, th, hc, bd)
        Rc = solve_R_crit_osmotic(c0m, sig, L_QT45, phi_v, c1_v, M_eff=1.0, c2_M=c2_v)
        c50 = max(c_tot_donnan_mixed(50e-9, sig, L_QT45, phi_v, c1_v, c2_v), c_tot_quantization(50e-9)) / 2.0
        H50 = optimal_cycle_hazard(L_QT45, c50, ke, ka, kc_v, kh_v, th, bd)["H_min"]
        print(f"  {name:51s} | c0_max={c0m*1e9:9.3f} nM | R_crit={Rc*1e3:9.4f} mm | H(50nm)={H50:.2e}")
        assert H50 > hc * 10.0
        if "[BENCHMARK]" in name:
            c0_bench = c0m
            assert abs(Rc * 1e3 - 12.3784) < 0.01
        if "Unchelated seawater 2-AI (6.3/h), 90C" in name:
            c0_sea = c0m
            assert abs(Rc * 1e3 - 163.826) < 0.1
    citrate_gain = c0_bench / c0_sea
    print(f"  Citrate chelation net expansion of c0_max vs unchelated 2-AI: {citrate_gain:.2f}x")
    assert abs(citrate_gain - 13.23) < 0.05

    # -------------------------------------------------------------------------
    # CHECK 7: Theorem 3 — Loophole Audit (Diversity, Non-Thermal, Viscosity, Coacervates)
    # -------------------------------------------------------------------------
    print("\n[CHECK 7] Theorem 3: Loophole Audit (Diversity, Non-Thermal, Viscosity, Coacervates)")
    print("  (3A) Sequence Diversity M_req vs. Physical Packing Limit M_max_pack (Benchmark c_s=0.2M):")
    R_pack_crit = (3.0 / (4.0 * np.pi * N_A * 1000.0 * c0_bench))**(1.0 / 3.0)
    print(f"    Packing crossover R_pack_crit = R_min_quant = {R_pack_crit*1e6:.4f} um (independent of c_osm)")
    for R_um in [0.05, 0.10, 0.20, 0.50, 5.0, 50.0]:
        R = R_um * 1e-6
        c_osm = c_tot_donnan_manning(R, SIGMA_STD, L_QT45, PHI_SSRNA, 0.2)
        V_L = (4.0 / 3.0) * np.pi * (R**3) * 1000.0
        N_tot = V_L * N_A * c_osm
        M_pack = N_tot / 2.0
        M_req = c_osm / (2.0 * c0_bench)
        f_osm = min(1.0, 1.0 / M_req)
        fits = M_req <= M_pack
        print(f"    R={R_um:5.2f} um | N_tot={N_tot:12.1f} | M_pack={M_pack:11.1f} | M_req={M_req:9.1f} | fits={str(fits):5s} | f_osm={f_osm:.2e}")
        if R < R_pack_crit:
            assert not fits
        else:
            assert fits and f_osm < 5.0e-3

    print("  (3B) Non-Thermal / Zero-Thermal-Penalty Denaturation (k_hyd_h = k_hyd_c):")
    for tau_iso in [10.0, 1.0]:
        c0_iso = solve_c0_max(L_QT45, K_EXT_CIT_2AI, K_ANN_LOW, kc_cit, kc_cit, tau_iso, H_NOD_1, BETA_DS_STD)
        R_iso_0 = solve_R_crit_osmotic(c0_iso, SIGMA_STD, L_QT45, PHI_SSRNA, 0.0)
        R_iso_2 = solve_R_crit_osmotic(c0_iso, SIGMA_STD, L_QT45, PHI_SSRNA, 0.2)
        T_iso_h = optimal_cycle_hazard(L_QT45, c0_iso, K_EXT_CIT_2AI, K_ANN_LOW, kc_cit, kc_cit, tau_iso, BETA_DS_STD)["T_rep_h"]
        print(f"    tau_h={tau_iso:4.1f}s -> c0_max={c0_iso*1e6:7.2f} uM | R_crit(0M)={R_iso_0*1e6:5.3f} um | "
              f"R_crit(0.2M)={R_iso_2*1e6:5.3f} um | T_rep={T_iso_h:.1f} h ({T_iso_h/8760:.2f} yr)")
        assert T_iso_h > 9000.0

    print("  (3C) Viscous-Solvent Reannealing Slowdown Factor Gamma_min = c0(R)/c0_max (Benchmark c_s=0.2M):")
    for R_um in [0.05, 0.50, 5.0, 50.0]:
        R = R_um * 1e-6
        c0 = max(c_tot_donnan_manning(R, SIGMA_STD, L_QT45, PHI_SSRNA, 0.2), c_tot_quantization(R)) / 2.0
        Gamma_ana = c0 / c0_bench
        logG_num = brentq(
            lambda lG: optimal_cycle_hazard(L_QT45, c0, K_EXT_CIT_2AI, K_ANN_LOW / (10.0**lG), kc_cit, kh90_cit, 10.0, BETA_DS_STD)["H_min"] - H_NOD_1,
            0.0, 8.0,
        )
        Gamma_num = 10.0**logG_num
        print(f"    R={R_um:5.2f} um | c0={c0:.2e} M -> Gamma_min = {Gamma_ana:.2e}x (num={Gamma_num:.2e}x)")
        assert abs(Gamma_ana - Gamma_num) / Gamma_num < 1e-6

    print("  (3D) Phase-Separated Coacervate Dense-Phase RNA Check (L=45, Citrate 2-AI 3.015/h, 90C):")
    for c_nt_mM in [1.0, 10.0, 100.0]:
        c0_coac = (c_nt_mM * 1e-3 / L_QT45) / 2.0
        H_coac = optimal_cycle_hazard(L_QT45, c0_coac, K_EXT_CIT_2AI, K_ANN_LOW, kc_cit, kh90_cit, 10.0, BETA_DS_STD)["H_min"]
        Gamma_coac = c0_coac / c0_bench
        print(f"    c_nt={c_nt_mM:5.1f} mM -> c0={c0_coac*1e6:7.2f} uM | H_min={H_coac:7.1f} >> ln(2) | Gamma_min/M_req={Gamma_coac:7.1f}x")
        assert H_coac > 100.0

    # -------------------------------------------------------------------------
    # CHECK 8: Theorem 4A — Non-Osmotic Giant Vesicle Window (R_min, R_{N=1}, R_weak)
    # -------------------------------------------------------------------------
    print("\n[CHECK 8] Theorem 4A: Non-Osmotic / Catalytic Coupling Window (Quantization Floor)")
    for name, ke, kc_v, kh_v in [
        ("Citrate 2-MI (0.67/h), 90C",   K_EXT_CIT_2MI, kc_cit, kh90_cit),
        ("Citrate 2-AI (3.015/h), 90C",  K_EXT_CIT_2AI, kc_cit, kh90_cit),
        ("Citrate 2-AI (3.015/h), 75C",  K_EXT_CIT_2AI, kc_cit, kh75_cit),
        ("Unchelated 2-AI (6.3/h), 90C", K_EXT_2AI_REF, kc_mg,  kh90_mg),
    ]:
        c0m = solve_c0_max(L_QT45, ke, K_ANN_LOW, kc_v, kh_v, 10.0, H_NOD_1, BETA_DS_STD)
        R_q1 = (3.0 / (4.0 * np.pi * N_A * 1000.0 * c0m))**(1.0 / 3.0)
        R_q8 = R_q1 * 2.0
        # Exact N_cyc = 1 transition solving u_1(c0) = u*(chi(c0))
        def u_diff(log_c0):
            c0_v = 10.0**log_c0
            chi_v = (K_ANN_LOW * c0_v * kh_v * 10.0) / (BETA_DS_STD * kc_v)
            u_s = 1.0 + float(np.real(lambertw((chi_v - 1.0) / np.e)))
            u_1 = (K_ANN_LOW * c0_v * L_QT45) / ke
            return u_1 - u_s
        c0_N1 = 10.0**brentq(u_diff, -15.0, -2.0)
        R_N1_1 = (3.0 / (4.0 * np.pi * N_A * 1000.0 * c0_N1))**(1.0 / 3.0)
        R_N1_8 = R_N1_1 * 2.0
        # Weak-reannealing boundary u_1 = 1 (reannealing delay <= e - 1 ~= 1.72x)
        c0_wk = ke / (K_ANN_LOW * L_QT45)
        R_wk_1 = (3.0 / (4.0 * np.pi * N_A * 1000.0 * c0_wk))**(1.0 / 3.0)
        R_wk_8 = R_wk_1 * 2.0
        r5_1 = optimal_cycle_hazard(L_QT45, c_tot_quantization(5e-6, 2.0) / 2.0, ke, K_ANN_LOW, kc_v, kh_v, 10.0, BETA_DS_STD)
        r5_8 = optimal_cycle_hazard(L_QT45, c_tot_quantization(5e-6, 16.0) / 2.0, ke, K_ANN_LOW, kc_v, kh_v, 10.0, BETA_DS_STD)
        print(f"  {name:30s} | R_min(1/8dup)={R_q1*1e6:.3f}/{R_q8*1e6:.3f}um | "
              f"R_N1(1/8dup)={R_N1_1*1e6:.2f}/{R_N1_8*1e6:.2f}um | R_weak(1/8dup)={R_wk_1*1e6:.2f}/{R_wk_8*1e6:.2f}um")
        print(f"     at R=5um: 1dup -> H={r5_1['H_min']:.3e}, T_rep={r5_1['T_rep_h']:.1f}h ({r5_1['regime']}); "
              f"8dup -> H={r5_8['H_min']:.3e}, T_rep={r5_8['T_rep_h']:.1f}h ({r5_8['regime']})")
        if "Citrate 2-AI (3.015/h), 90C" in name:
            assert R_q8 < R_N1_8 < 5e-6 < R_wk_8
            assert r5_8["regime"] == "single-cycle"
            assert r5_8["H_min"] < H_EL_DUZ1H < H_EL_DUZ3H < H_EL_QT45 < H_EL_1
            assert r5_8["T_rep_h"] < 35.0
            H50_q = optimal_cycle_hazard(L_QT45, c_tot_quantization(50e-9, 2.0) / 2.0, ke, K_ANN_LOW, kc_v, kh_v, 10.0, BETA_DS_STD)["H_min"]
            print(f"     50nm single-duplex (zero-osmotic) check: c0={c_tot_quantization(50e-9, 2.0)/2.0*1e6:.2f} uM -> H_min={H50_q:.2f} >> ln(2)")
            assert H50_q > 20.0

    # -------------------------------------------------------------------------
    # CHECK 9: Theorem 4B — VCG Osmotic Corridor, kappa-Sensitivity & Assortment
    # -------------------------------------------------------------------------
    print("\n[CHECK 9] Theorem 4B: VCG Osmotic Corridor & Galton-Watson Stochastic Assortment")
    for M_r in [1, 9, 45]:
        k_min = -np.log2(1.0 - 2.0**(-1.0 / M_r))
        k_int = int(np.floor(k_min)) + 1
        n_div = 100000
        d1 = rng.binomial(k_int, 0.5, size=(n_div, M_r))
        d2 = k_int - d1
        v1 = np.all(d1 >= 1, axis=1)
        v2 = np.all(d2 >= 1, axis=1)
        mean_viable_mc = float(np.mean(v1.astype(float) + v2.astype(float)))
        mean_viable_ex = 2.0 * (1.0 - 2.0**(-k_int))**M_r
        p_both_ex = (1.0 - 2.0**(1 - k_int))**M_r
        print(f"  Assortment M_r={M_r:2d}: k_min={k_min:.3f} -> k>={k_int} (N>={2*k_int*M_r} strands) | "
              f"E[viable]={mean_viable_ex:.4f} (MC={mean_viable_mc:.4f}) | P_both={p_both_ex:.4f}")
        assert mean_viable_ex > 1.0 and abs(mean_viable_mc - mean_viable_ex) < 0.015

    # Representative T_hot(l) ~ T_m(l) + 10 C and half-register blocking kappa = l/2
    vcg_grid = [(8, 55.0), (10, 62.0), (12, 68.0), (15, 76.0), (20, 84.0)]
    for l_ol, T_h_C in vcg_grid:
        kh_v = k_hyd_T(T_h_C + 273.15, K_HYD_75_CIT, EA_STD_KCAL)
        kappa = l_ol / 2.0
        M_eff = L_QT45 / kappa
        c0m_v = solve_c0_max(l_ol, K_EXT_CIT_2AI, K_ANN_LOW, kc_cit, kh_v, 10.0, H_NOD_1, BETA_DS_STD, L_copy=float(l_ol))
        R_vcg = solve_R_crit_osmotic(c0m_v, SIGMA_STD, l_ol, PHI_SSRNA, 0.2, M_eff=M_eff, N_min_strands=630.0)
        c_tot_rc = max(c_tot_donnan_manning(R_vcg, SIGMA_STD, l_ol, PHI_SSRNA, 0.2), c_tot_quantization(R_vcg, 630.0))
        r_rc = optimal_cycle_hazard(l_ol, c_tot_rc / (2.0 * M_eff), K_EXT_CIT_2AI, K_ANN_LOW, kc_cit, kh_v, 10.0, BETA_DS_STD, L_copy=float(l_ol))
        c_tot_5 = max(c_tot_donnan_manning(5e-6, SIGMA_STD, l_ol, PHI_SSRNA, 0.2), c_tot_quantization(5e-6, 630.0))
        r5 = optimal_cycle_hazard(l_ol, c_tot_5 / (2.0 * M_eff), K_EXT_CIT_2AI, K_ANN_LOW, kc_cit, kh_v, 10.0, BETA_DS_STD, L_copy=float(l_ol))
        print(f"  VCG l={l_ol:2d} nt (T_hot={T_h_C:4.0f}C, M_eff={M_eff:4.1f}) | R_crit={R_vcg*1e6:7.2f} um "
              f"(T_rep@Rcrit={r_rc['T_rep_h']:8.1f}h) | @5um: c_tot={c_tot_5*1e6:5.1f} uM, H={r5['H_min']:.3e}, T_rep={r5['T_rep_h']:8.1f}h")
        if l_ol == 10:
            assert 1.0 < R_vcg * 1e6 < 2.0
            assert r5["H_min"] < H_NOD_1 and r5["T_rep_h"] > 5000.0
        if l_ol == 20:
            assert R_vcg * 1e6 > 200.0

    # Blocking-register sensitivity kappa in {1, l/2, l} at l=10 nt
    kh62 = k_hyd_T(62.0 + 273.15, K_HYD_75_CIT, EA_STD_KCAL)
    c0m_10 = solve_c0_max(10, K_EXT_CIT_2AI, K_ANN_LOW, kc_cit, kh62, 10.0, H_NOD_1, BETA_DS_STD, L_copy=10.0)
    print("  VCG blocking-width sensitivity at l=10 nt (T_hot=62C):")
    for kap in [1.0, 5.0, 10.0]:
        Meff = L_QT45 / kap
        Rc_k = solve_R_crit_osmotic(c0m_10, SIGMA_STD, 10, PHI_SSRNA, 0.2, M_eff=Meff, N_min_strands=630.0)
        c5_k = max(c_tot_donnan_manning(5e-6, SIGMA_STD, 10, PHI_SSRNA, 0.2), c_tot_quantization(5e-6, 630.0))
        r5_k = optimal_cycle_hazard(10, c5_k / (2.0 * Meff), K_EXT_CIT_2AI, K_ANN_LOW, kc_cit, kh62, 10.0, BETA_DS_STD, L_copy=10.0)
        print(f"    kappa={kap:4.1f} (M_eff={Meff:4.1f}) | R_crit={Rc_k*1e6:5.2f} um | @5um: H={r5_k['H_min']:.3e}, T_rep={r5_k['T_rep_h']:7.1f}h")
        assert r5_k["T_rep_h"] > 2000.0

    P_both_8 = 1.0 - 2.0**(1 - 8)
    print(f"\n  Clonal 8-duplex dual-daughter inheritance P_both(1, 8) = {P_both_8:.5f} ({P_both_8*100:.2f}%)")
    assert abs(P_both_8 - 0.9921875) < 1e-12

    print(f"\nALL ASSERTIONS PASSED in {time.time() - t_start:.2f} s.")


if __name__ == "__main__":
    main()
