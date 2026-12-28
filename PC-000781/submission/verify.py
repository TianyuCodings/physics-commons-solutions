#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-000781 (PC-781):
Quantitative mechanism of antigen discrimination by alpha-beta T cells.

Dependencies: Python 3 standard library + numpy + scipy ONLY (no network, no external paths).
Deterministic: all Monte Carlo and optimization routines use fixed np.random.default_rng seeds.

Provenance of bundled/embedded published datasets and model parameters:
  1. Huhn et al., EMBO J. (2026), DOI 10.1038/s44318-025-00644-5 / PMC12811252:
     Table 1 (37 C 3D active KD geometric mean, geometric SD, replicate count n; kon = 0.13 uM^-1 s^-1).
  2. Kondo et al., Cell (2025), DOI 10.1016/j.cell.2025.03.017 / PMC12107475,
     codebase Zenodo DOI 10.5281/zenodo.14838283 & data Zenodo DOI 10.5281/zenodo.14837936:
     - data/potencies_df_2021.json (Daniels 2006, Zehn 2009, Achar 2020, Achar 2021 OT-I relative EC50s)
     - Published MCMC MAP parameters for Revised AKPR (TCR/TCR & TCR/CAR).
  3. Pettmann et al., eLife 10, e67092 (2021), DOI 10.7554/eLife.67092 / PMC8219380:
     - data/pettmann_1g4/fig1_data2.csv (37 C Bmax-constrained KD mean, SD, n for NY-ESO-1 1G4 peptides)
     - data/pettmann_1g4/naive/*.csv & blasts/*.csv (raw APC CD69 dose-response curves, Fig. 2-source data 1).
  4. Francois et al., PNAS 110, E888-E897 (2013), DOI 10.1073/pnas.1300752110 / PMC3593884:
     - Published SHP-1 implicit-feedback AKPR parameters (N=5, m=1).
  5. Lever et al., PNAS 113, E6630-E6638 (2016), DOI 10.1073/pnas.1608820113 / PMC5087047:
     - KPL-IFF (rank-1 kinetic proofreading with limited signaling + incoherent feedforward) structure.
"""

import csv
import glob
import json
import os
import time
import numpy as np
from scipy.integrate import quad
from scipy.linalg import solve
from scipy.optimize import brentq, minimize, minimize_scalar
from scipy.stats import norm

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(SCRIPT_DIR, "data")


# ==============================================================================
# PUBLISHED DATA TABLES & EXACT MODEL SOLVERS
# ==============================================================================

# Huhn et al. (EMBO J 2026, PMC12811252, Table 1): active 37 C KD (uM), geom SD, n
HUHN_2026_TABLE1 = {
    "N4":     (34.46, 1.189, 24),
    "A2":     (97.50, 1.084,  4),
    "Q4":    (194.30, 1.235,  5),
    "Q4R7":  (252.00, 1.325,  3),
    "T4":    (388.70, 1.166,  4),
    "Q7":    (523.70, 1.284,  3),
    "Q4H7":  (556.90, 1.245,  3),
    "V4":    (794.10, 1.183,  4),
    "G4":    (941.80, 1.114,  4),
    "Catnb":(2024.00, 1.088,  6),
    "Mapk1":(2335.00, 1.494,  3),
    "VSV":  (3103.00, 1.357,  6),
    "Null": (3361.00, 1.403,  3),
    "Stat3":(3435.00, 1.451,  3),
    "E1":   (3637.00, 1.809,  9),
    "Cappa1":(3956.0, 1.789,  6),
    "R4":   (5066.00, 1.313,  6),
}
KON_OTI = 0.13  # uM^-1 s^-1 (Huhn et al. 2026, Fig. 6C caption)
TAU_OTI = {p: 1.0 / (KON_OTI * v[0]) for p, v in HUHN_2026_TABLE1.items()}

# Kondo et al. (Cell 2025, Zenodo 14838283) published MCMC MAP parameters
KONDO_2025_TCR = dict(
    phi=0.11882304439087531,
    kappa=1e-4,
    Cm_th=1965.156312364633,
    I_th=5.742594822090548e-5,
    k_I=1,
    psi0=2.9109786444190947e-6,
    Rtot=121793.30786718402,
    N=6,
    m=4,
    f=1,
)
KONDO_2025_CAR = dict(
    phi_C=0.11882304439087531 * 0.005,
    kappa_C=1e-3,
    Cm_th_C=10**5.6941604751337405,
    I_th_C=10**(-2.908996123583728),
    gamma_TC=10**(-0.36682379188573544),
    gamma_CT=10**(2.2128223813848478),
    tau_c_T=10**0.6105367600834984,
    tau_c_C=10**2.4810919464974157,
    psi0_C=8.025388579019567e-5,
    Rtot_C=981184.8823272954,
    L_C_E2aPBX=106510.143849,
    tau_C=500.0,
)
# Francois et al. (PNAS 2013, PMC3593884) published SHP-1 parameters
FRANCOIS_2013_SHP1 = dict(
    phi=0.09, b=0.04, gamma=1.2e-6, ST=6e5, Cstar=500.0,
    kappa=1e-4, Rtot=3e4, N=5, m=1,
)


def rb_1lig(L, tau, Rtot, kappa):
    b = L + Rtot + 1.0 / (kappa * tau)
    return 0.5 * (b - np.sqrt(max(0.0, b * b - 4.0 * Rtot * L)))


def rb_2lig(L1, tau1, L2, tau2, Rtot, kappa):
    kt1, kt2 = kappa * tau1, kappa * tau2
    def eq(F):
        return F + L1 * (kt1 * F) / (1.0 + kt1 * F) + L2 * (kt2 * F) / (1.0 + kt2 * F) - Rtot
    F = brentq(eq, 0.0, Rtot, xtol=1e-14, rtol=1e-14)
    q1 = (kt1 * F) / (1.0 + kt1 * F)
    q2 = (kt2 * F) / (1.0 + kt2 * F)
    return L1 * q1, L2 * q2, F, q1, q2


def solve_akpr_2lig(L1, tau1, L2, tau2, phi, kappa, Cm_th, I_th, k_I, psi0, Rtot, N, m, f):
    """Exact steady-state solver for Revised AKPR (explicit m < N-f AND implicit m >= N-f)."""
    Rb1, Rb2, F, q1, q2 = rb_2lig(L1, tau1, L2, tau2, Rtot, kappa)
    Phi1 = (phi * tau1) / (phi * tau1 + 1.0)
    Phi2 = (phi * tau2) / (phi * tau2 + 1.0)

    def eval_given_I(I):
        psi = phi * (I_th**k_I) / (I_th**k_I + I**k_I) + psi0
        PhiI1 = (psi * tau1) / (psi * tau1 + 1.0)
        PhiI2 = (psi * tau2) / (psi * tau2 + 1.0)
        if m < N - f:
            g1 = (Phi1**m) / (phi * tau1 + 1.0)
            g2 = (Phi2**m) / (phi * tau2 + 1.0)
        else:
            g1 = (Phi1**(N - f)) * (PhiI1**(m - (N - f))) / (psi * tau1 + 1.0)
            g2 = (Phi2**(N - f)) * (PhiI2**(m - (N - f))) / (psi * tau2 + 1.0)
        f1 = (Phi1**(N - f)) * (PhiI1**f)
        f2 = (Phi2**(N - f)) * (PhiI2**f)
        return f1, f2, g1, g2, psi

    if m < N - f:
        _, _, g1, g2, _ = eval_given_I(0.0)
        M = Rb1 * g1 + Rb2 * g2
        I = M / (Cm_th + M)
    else:
        def eqI(Iv):
            _, _, g1, g2, _ = eval_given_I(Iv)
            M = Rb1 * g1 + Rb2 * g2
            return Iv - M / (Cm_th + M)
        I = brentq(eqI, 0.0, 1.0, xtol=1e-14, rtol=1e-14)
    f1, f2, g1, g2, psi = eval_given_I(I)
    O = Rb1 * f1 + Rb2 * f2
    return O, I, F, q1, q2, f1, f2, g1, g2, psi


def exact_Lec50_f1k1(tau, Theta, phi, kappa, Cm_th, I_th, psi0, Rtot, N, m):
    """Exact closed-form quadratic inversion for single-ligand EC50 in explicit Revised AKPR (f=1, k_I=1, m < N-1)."""
    Phi = (phi * tau) / (phi * tau + 1.0)
    Am = (Phi**m) / (phi * tau + 1.0)
    p0 = (phi + psi0) * I_th
    p1 = phi * I_th + psi0 * (I_th + 1.0)
    q0, q1 = I_th, I_th + 1.0
    Kt = Theta * Am / ((Phi**(N - 1)) * Cm_th)
    a = p1 * tau
    b = p0 * tau - Kt * (p1 * tau + q1)
    c = -Kt * (p0 * tau + q0)
    u = (-b + np.sqrt(max(0.0, b * b - 4.0 * a * c))) / (2.0 * a)
    Rb = u * Cm_th / Am
    if Rb >= Rtot:
        return np.inf
    return Rb + Rb / (kappa * tau * (Rtot - Rb))


def exact_Lec50_6F(tau, Theta, phi, kappa, Rtot, N):
    """Exact single-ligand EC50 for 6F-CD3zeta (pure KPR, I=0, exact finite R_tot)."""
    Phi = (phi * tau) / (phi * tau + 1.0)
    Rb = Theta / (Phi**N)
    if Rb >= Rtot:
        return np.inf
    return Rb + Rb / (kappa * tau * (Rtot - Rb))


def shp1_profile(tau, S, phi, b, gamma, N):
    """Exact steady-state fractions C_n / R_b for Francois et al. (2013) SHP-1 model."""
    B = b + gamma * S
    A = np.zeros((N + 1, N + 1))
    rhs = np.zeros(N + 1)
    rhs[0] = 1.0 / tau
    A[0, 0] = phi + 1.0 / tau
    A[0, 1] = -B
    for n in range(1, N):
        A[n, n - 1] = -phi
        A[n, n] = phi + B + 1.0 / tau
        A[n, n + 1] = -B
    A[N, N - 1] = -phi
    A[N, N] = B + 1.0 / tau
    return np.linalg.solve(A, rhs)


def solve_shp1_2lig(L1, tau1, L2, tau2, phi, b, gamma, ST, Cstar, kappa, Rtot, N, m):
    Rb1, Rb2, F, q1, q2 = rb_2lig(L1, tau1, L2, tau2, Rtot, kappa)
    def eqS(S):
        c1 = shp1_profile(tau1, S, phi, b, gamma, N)
        c2 = shp1_profile(tau2, S, phi, b, gamma, N)
        M = Rb1 * c1[m] + Rb2 * c2[m]
        return S - ST * M / (Cstar + M)
    S = brentq(eqS, 0.0, ST, xtol=1e-14, rtol=1e-14)
    c1 = shp1_profile(tau1, S, phi, b, gamma, N)
    c2 = shp1_profile(tau2, S, phi, b, gamma, N)
    O = Rb1 * c1[N] + Rb2 * c2[N]
    return O, S, F, q1, q2, c1[N], c2[N], c1[m], c2[m]


# ==============================================================================
# BLOCK 1: THEOREM 1 — EXACT FINITE-ALPHA & FINITE-RTOT ELASTICITY-ANTAGONISM IDENTITY
# ==============================================================================
def verify_block1():
    print("=" * 78)
    print("BLOCK 1: THEOREM 1 (EXACT FINITE-ALPHA & FINITE-RTOT ELASTICITY-ANTAGONISM)")
    print("=" * 78)

    k = KONDO_2025_TCR
    k_exp = (k["phi"], k["kappa"], k["Cm_th"], k["I_th"], k["k_I"], k["psi0"], k["Rtot"], k["N"], k["m"], k["f"])
    k_imp = (k["phi"], k["kappa"], k["Cm_th"], k["I_th"], k["k_I"], k["psi0"], k["Rtot"], 6, 5, 2)
    s = FRANCOIS_2013_SHP1
    s_par = (s["phi"], s["b"], s["gamma"], s["ST"], s["Cstar"], s["kappa"], s["Rtot"], s["N"], s["m"])

    max_err = 0.0
    for name, fn, par, L1_list in [
        ("Kondo2025-explicit(N6,m4,f1)", solve_akpr_2lig, k_exp, [10.0, 500.0, 50000.0]),
        ("Kondo2025-implicit(N6,m5,f2)", solve_akpr_2lig, k_imp, [10.0, 500.0, 50000.0]),
        ("Francois2013-SHP1(N5,m1)",     solve_shp1_2lig, s_par, [10.0, 500.0, 20000.0]),
    ]:
        for L1 in L1_list:
            tau1, tau2 = 10.0, 3.0
            O1, I1, F1, q1, q2, f1, f2, g1, g2 = fn(L1, tau1, 0.0, tau2, *par)[:9]
            h = 1e-6
            O_Lp = fn(L1 * (1 + h), tau1, 0.0, tau2, *par)[0]
            O_Lm = fn(L1 * (1 - h), tau1, 0.0, tau2, *par)[0]
            eps_L = (np.log(O_Lp) - np.log(O_Lm)) / (np.log(1 + h) - np.log(1 - h))
            q1_p = fn(L1 * (1 + h), tau1, 0.0, tau2, *par)[3]
            q1_m = fn(L1 * (1 - h), tau1, 0.0, tau2, *par)[3]
            theta_R = -(np.log(q1_p) - np.log(q1_m)) / (np.log(1 + h) - np.log(1 - h))
            Gamma_0 = 1.0 - eps_L / (1.0 - theta_R)
            dL2 = L1 * 1e-7
            O_mix = fn(L1, tau1, dL2, tau2, *par)[0]
            lhs = (L1 / O1) * (O_mix - O1) / dL2
            rhs = (q2 / q1) * ((f2 / f1) - Gamma_0 * (g2 / g1) - theta_R * (1.0 - Gamma_0))
            err = abs(lhs - rhs)
            max_err = max(max_err, err)
            print(f"  {name:30s} L1={L1:7.0f}: eps_L={eps_L:+.5f}, theta_R={theta_R:.5f}, Gamma_0={Gamma_0:.5f}, |err|={err:.2e}")
            assert err < 1e-6, f"Theorem 1 failed: {err}"

    # Verify Francois 2013 asymptotic bell-shaped slope eps_L -> 1 - N/2 = -1.5 (N=5, unsaturated S << ST, gamma*S >> b+1/tau)
    h = 1e-5
    L_hi = 1e4
    O_a = solve_shp1_2lig(L_hi, 10.0, 0.0, 1.0, 0.09, 0.04, 1.2e-6, 1e14, 1e8, 1e-4, 1e12, 5, 1)[0]
    O_b = solve_shp1_2lig(L_hi * (1 + h), 10.0, 0.0, 1.0, 0.09, 0.04, 1.2e-6, 1e14, 1e8, 1e-4, 1e12, 5, 1)[0]
    eps_shp1_hi = (np.log(O_b) - np.log(O_a)) / np.log(1 + h)
    print(f"  Francois 2013 unsaturated feedback-dominated slope (N=5): eps_L = {eps_shp1_hi:.4f} (asymptote 1 - N/2 = -1.5000)")
    assert abs(eps_shp1_hi - (-1.5)) < 0.02
    print(f"  [PASS] Block 1 max identity error = {max_err:.2e}\n")


# ==============================================================================
# BLOCK 2: THEOREM 2 — RANK-1 IMPOSSIBILITY & GLOBAL MONOTONICITY ANTAGONISM FLOOR
# ==============================================================================
def verify_block2():
    print("=" * 78)
    print("BLOCK 2: THEOREM 2 (RANK-1 IMPOSSIBILITY & GLOBAL MONOTONICITY FLOOR)")
    print("=" * 78)
    rng = np.random.default_rng(2026)

    # Part A: Lever et al. (2016) KPL-IFF (rank-1 unimodal F(S) = S/(K1+S) * K2/(K2+S))
    def F_kpl_iff(S, K1, K2):
        return (S / (K1 + S)) * (K2 / (K2 + S))

    n_antag_kpl = 0
    n_selective_viol = 0
    for _ in range(1000):
        K1 = 10**rng.uniform(-1, 2)
        K2 = 10**rng.uniform(0, 4)
        S1 = 10**rng.uniform(-1, 3)
        S2_weak = 10**rng.uniform(-1, 3)
        S2_strong = S2_weak * 10**rng.uniform(0.05, 2.0)  # f(tau2') > f(tau2)
        F1 = F_kpl_iff(S1, K1, K2)
        F_weak = F_kpl_iff(S1 + S2_weak, K1, K2)
        F_strong = F_kpl_iff(S1 + S2_strong, K1, K2)
        if F_weak < F1:
            n_antag_kpl += 1
            if F_strong > F_weak + 1e-15:
                n_selective_viol += 1
    print(f"  Part A (Lever 2016 KPL-IFF, 1000 random trials): {n_antag_kpl} antagonizing weak mixtures, {n_selective_viol} selective-antagonism exceptions")
    assert n_antag_kpl > 100 and n_selective_viol == 0

    # Part B: Finite-Rtot Global Monotonicity Floor for explicit Revised AKPR (f=1, k_I=1)
    n_neg_dO = 0
    n_floor_viol = 0
    min_dO_rel = np.inf
    min_margin = np.inf
    for _ in range(2000):
        N = int(rng.integers(2, 7))
        m = int(rng.integers(0, N - 1))
        phi = 10**rng.uniform(-1, 3)
        kap = 10**rng.uniform(-6, -1)
        Cm_th = 10**rng.uniform(-2, 5)
        I_th = 10**rng.uniform(-5, 0)
        psi0 = phi * 10**rng.uniform(-5, -0.1)
        Rtot = 10**rng.uniform(2, 6)
        tau2 = 10**rng.uniform(-3, 1)
        tau1 = tau2 * 10**rng.uniform(0.05, 2.5)
        L1 = 10**rng.uniform(-1, 6.5)
        L2 = 10**rng.uniform(-1, 6.5)
        O_mix = solve_akpr_2lig(L1, tau1, L2, tau2, phi, kap, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0]
        O_mix_p = solve_akpr_2lig(L1 * (1 + 1e-5), tau1, L2, tau2, phi, kap, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0]
        O_2only = solve_akpr_2lig(0.0, tau1, L2, tau2, phi, kap, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0]
        O_1only = solve_akpr_2lig(L1, tau1, 0.0, tau2, phi, kap, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0]
        dO_rel = (O_mix_p - O_mix) / (1e-5 * O_mix)
        min_dO_rel = min(min_dO_rel, dO_rel)
        if dO_rel < -1e-10:
            n_neg_dO += 1
        margin = (O_mix - O_2only) / max(O_1only, 1e-300)
        min_margin = min(min_margin, margin)
        if margin < -1e-12:
            n_floor_viol += 1
    print(f"  Part B (Finite-Rtot Global Monotonicity Floor, 2000 random trials): neg dO/dL1 = {n_neg_dO}/2000 (min={min_dO_rel:.3e}), floor violations = {n_floor_viol}/2000 (min margin={min_margin:.3e})")
    assert n_neg_dO == 0 and n_floor_viol == 0
    print("  [PASS] Block 2 verified\n")


# ==============================================================================
# BLOCK 3: THEOREM 3 — SUB-ADAPTIVE SCALE-FREE BOUND & SATURABLE CHORD IDENTITY
# ==============================================================================
def verify_block3():
    print("=" * 78)
    print("BLOCK 3: THEOREM 3 (SUB-ADAPTIVE BOUND & EXACT QUADRATIC/CHORD IDENTITIES)")
    print("=" * 78)

    def fc_sf(x, rho, pf, pg, G):
        return (1.0 + rho * (x**pf)) / ((1.0 + rho * (x**pg))**G)

    print("  Part A: Scale-free sub-adaptive antagonism exponent eta_max = (sqrt(a)-sqrt(pg))/(sqrt(a)+sqrt(pg)):")
    for alpha_v, pg in [(2.0, 1.0), (2.4, 1.0), (4.0, 1.0), (4.0, 2.0), (6.0, 2.0)]:
        pf_opt = np.sqrt(alpha_v * pg)
        G_opt = np.sqrt(alpha_v) / (np.sqrt(alpha_v) + np.sqrt(pg))
        eta_th = (np.sqrt(alpha_v) - np.sqrt(pg)) / (np.sqrt(alpha_v) + np.sqrt(pg))
        r_phys = minimize_scalar(lambda lx: fc_sf(10**lx, 1e4, pf_opt, pg, G_opt), bounds=(-12, 0), method="bounded")
        fcs_hi = []
        for rho in [1e14, 1e18]:
            r = minimize_scalar(lambda lx: fc_sf(10**lx, rho, pf_opt, pg, G_opt), bounds=(-24, 0), method="bounded")
            fcs_hi.append(r.fun)
        eta_num = -(np.log(fcs_hi[1]) - np.log(fcs_hi[0])) / np.log(1e4)
        C_ant = (pf_opt / (pf_opt - G_opt * pg)) * ((pf_opt - G_opt * pg) / (G_opt * pg))**(G_opt * pg / pf_opt)
        fc_asymp = C_ant * (1e4)**(-eta_th)
        print(f"    alpha={alpha_v:.1f}, pg={pg:.1f}: pf*={pf_opt:.4f}, Gamma*={G_opt:.4f}, eta_max={eta_th:.5f} (asymp num={eta_num:.5f}), FC_min(rho=1e4)={r_phys.fun:.4f} (asymp={fc_asymp:.4f})")
        assert abs(eta_num - eta_th) < 5e-4

    # Verify exact no-go when pg >= alpha
    r_nogo = minimize_scalar(lambda lx: fc_sf(10**lx, 1e6, 2.0, 2.0, 0.5), bounds=(-8, 0), method="bounded")
    assert r_nogo.fun >= 1.0 - 1e-12
    print(f"    No-go check (alpha=2.0, pg=2.0, rho=1e6): min FC = {r_nogo.fun:.6f} >= 1.0")

    # Part B: Exact closed-form quadratic EC50 inversion & Regime I -> III chord decomposition
    phi, kap, Cm_th, I_th, psi0, Rtot, N, m = 50.0, 1e-4, 1e3, 1e-3, 0.5, 1e8, 4, 2
    tau1, tau2 = 0.223, 0.00817
    L1 = 10.0
    Th = solve_akpr_2lig(L1, tau1, 0.0, tau2, phi, kap, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0]
    L2_exact = exact_Lec50_f1k1(tau2, Th, phi, kap, Cm_th, I_th, psi0, Rtot, N, m)
    Th_check = solve_akpr_2lig(L2_exact, tau2, 0.0, tau2, phi, kap, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0]
    rel_err_inv = abs(Th_check - Th) / Th
    assert rel_err_inv < 1e-11
    # Verify exact chord identity between Regime-I (I1 << I_th) and Regime-III (I2 ~ 1) in unsaturated limit
    # With N=4, m=2, phi=50, tau1=0.223, tau2=5e-4: M2/M1 > 1e5, so L1=1e-9, Cm_th=1e-10, I_th=1e-1 gives I1 << I_th and I2 > 0.999!
    I_th_ch, Cm_ch, L1_ch, tau2_ch = 1e-1, 1e-10, 1e-12, 2e-4
    psi_min = phi * I_th_ch / (I_th_ch + 1.0) + psi0
    Th_u, I1_u = solve_akpr_2lig(L1_ch, tau1, 0.0, tau2_ch, phi, 1e-14, Cm_ch, I_th_ch, 1, psi0, 1e14, N, m, 1)[:2]
    L2_u = exact_Lec50_f1k1(tau2_ch, Th_u, phi, 1e-14, Cm_ch, I_th_ch, psi0, 1e14, N, m)
    _, I2_u = solve_akpr_2lig(L2_u, tau2_ch, 0.0, tau2_ch, phi, 1e-14, Cm_ch, I_th_ch, 1, psi0, 1e14, N, m, 1)[:2]
    alpha_tot = np.log(L2_u / L1_ch) / np.log(tau1 / tau2_ch)
    q1_u, q2_u = tau1 / (1.0 + tau1), tau2_ch / (1.0 + tau2_ch)
    Phi1, Phi2 = (phi * tau1) / (1 + phi * tau1), (phi * tau2_ch) / (1 + phi * tau2_ch)
    alpha_kpr = np.log((q1_u / q2_u) * (Phi1 / Phi2)**N) / np.log(tau1 / tau2_ch)
    psi1_u = phi * I_th_ch / (I_th_ch + I1_u) + psi0
    psi2_u = phi * I_th_ch / (I_th_ch + I2_u) + psi0
    G1 = ((psi1_u * tau1) / (1 + psi1_u * tau1)) / Phi1
    G2 = ((psi2_u * tau2_ch) / (1 + psi2_u * tau2_ch)) / Phi2
    alpha_exact_gen = alpha_kpr + np.log(G1 / G2) / np.log(tau1 / tau2_ch)
    R_inh_tau2 = Phi2 / ((psi_min * tau2_ch) / (1 + psi_min * tau2_ch))
    alpha_reg13 = alpha_kpr + np.log(R_inh_tau2) / np.log(tau1 / tau2_ch)
    print(f"  Part B: Exact quadratic EC50 inversion rel_err = {rel_err_inv:.2e}")
    print(f"          Exact general chord identity (I1={I1_u:.2e}, I2={I2_u:.6f}): alpha_tot={alpha_tot:.6f}, exact={alpha_exact_gen:.6f} (|err|={abs(alpha_tot-alpha_exact_gen):.2e})")
    print(f"          Regime I->III limit: alpha_KPR={alpha_kpr:.5f} + delta_fb={np.log(R_inh_tau2)/np.log(tau1/tau2_ch):.5f} = {alpha_reg13:.5f} (|err|={abs(alpha_tot-alpha_reg13):.2e})")
    assert abs(alpha_tot - alpha_exact_gen) < 1e-10
    assert abs(alpha_tot - alpha_reg13) < 5e-3
    print("  [PASS] Block 3 verified\n")


# ==============================================================================
# BLOCK 4: THEOREM 4 — UNIVERSAL COLLAPSE, FALLING-BRANCH BREAKDOWN & KONDO 2025 AUDIT
# ==============================================================================
def verify_block4():
    print("=" * 78)
    print("BLOCK 4: THEOREM 4 (UNIVERSAL COLLAPSE, BREAKDOWN & KONDO 2025 AUDIT)")
    print("=" * 78)

    # 4A: Exact parameter-free Regime-III rising-branch collapse (TCR/TCR & TCR/CAR)
    N, m, phi, Rtot, kap = 6, 2, 2.0, 1e22, 1e-22
    Cm_th, I_th, psi0 = 1e-5, 0.02, 1e-6
    tau1, L1 = 2.0, 1e-9  # M1 << Cm_th*I_th => I1 ~ 8.5e-6 << I_th; L2=1e3..1e5 => I2 > 0.9969
    O1 = solve_akpr_2lig(L1, tau1, 0.0, tau1, phi, kap, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0]
    psi_min = phi * I_th / (I_th + 1.0) + psi0
    Rb1 = L1 * (kap * Rtot * tau1) / (1.0 + kap * Rtot * tau1)
    Phi1 = (phi * tau1) / (1.0 + phi * tau1)
    FC_floor = (Rb1 * (Phi1**(N - 1)) * (psi_min * tau1) / (psi_min * tau1 + 1.0)) / O1
    Th_III = O1 * 1e6  # guarantees I ~ 1 at single-ligand EC50 while Rb << Rtot

    max_err_tcr = 0.0
    print(f"  4A-TCR/TCR (strong antagonism FC_floor={FC_floor:.6f}, non-power-law finite q0(tau) & Phi(phi*tau)):")
    for L2 in [1e3, 1e4, 1e5]:
        tc = brentq(lambda t: solve_akpr_2lig(L1, tau1, L2, t, phi, kap, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0] / O1 - 1.0, 1e-4, 1.99)
        ec_c = exact_Lec50_f1k1(tc, Th_III, phi, kap, Cm_th, I_th, psi0, Rtot, N, m)
        errs = []
        for w in [0.5, 1.0, 2.0, 5.0, 10.0, 20.0]:
            tw = brentq(lambda t: np.log(exact_Lec50_f1k1(t, Th_III, phi, kap, Cm_th, I_th, psi0, Rtot, N, m) / (w * ec_c)), 1e-5, 1.99)
            fc_n = solve_akpr_2lig(L1, tau1, L2, tw, phi, kap, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0] / O1
            errs.append(abs(fc_n - (FC_floor + (1.0 - FC_floor) / w)))
        max_err_tcr = max(max_err_tcr, max(errs))
        print(f"    L2={L2:.0e}: tau_cross={tc:.5f}s, max|FC_num - FC_master| = {max(errs):.2e}")
    assert max_err_tcr < 1e-3

    # 4A-TCR/CAR collapse (exact Hill h=2, N=4, m=2)
    N_c, m_c, phi_c, Rtot_c, kap_c = 4, 2, 2.0, 1e18, 1e-18
    Cm_c, Ith_c, psi0_c = 1e-4, 1e-3, 0.04
    O1_c = solve_akpr_2lig(1e-8, 2.0, 0.0, 2.0, phi_c, kap_c, Cm_c, Ith_c, 1, psi0_c, Rtot_c, N_c, m_c, 1)[0]
    Th_c = O1_c * 1e9
    Z_C0, Z_C_sat, h_T, eps_p = 0.8, 0.16, 2.0, 0.1
    FC_floor_C = Z_C_sat / Z_C0
    max_err_car = 0.0
    print(f"  4A-TCR/CAR (FC_floor^C={FC_floor_C:.3f}, h={h_T:.0f}, eps_part={eps_p:.1f}):")
    for L2 in [1e5, 1e6, 1e7]:
        cn_target = Th_c * (eps_p / (1.0 - eps_p))**(1.0 / h_T)
        tp = brentq(lambda t: solve_akpr_2lig(0.0, 2.0, L2, t, phi_c, kap_c, Cm_c, Ith_c, 1, psi0_c, Rtot_c, N_c, m_c, 1)[0] - cn_target, 1e-4, 5.0)
        ec_p = exact_Lec50_f1k1(tp, Th_c, phi_c, kap_c, Cm_c, Ith_c, psi0_c, Rtot_c, N_c, m_c)
        errs_c = []
        for wp in [0.2, 0.5, 1.0, 2.0, 5.0, 10.0]:
            tw = brentq(lambda t: np.log(exact_Lec50_f1k1(t, Th_c, phi_c, kap_c, Cm_c, Ith_c, psi0_c, Rtot_c, N_c, m_c) / (wp * ec_p)), 1e-5, 5.0)
            CN2, I2 = solve_akpr_2lig(0.0, 2.0, L2, tw, phi_c, kap_c, Cm_c, Ith_c, 1, psi0_c, Rtot_c, N_c, m_c, 1)[:2]
            ZT = (CN2**h_T) / (CN2**h_T + Th_c**h_T)
            f_I = Ith_c / (Ith_c + I2)
            ZC = Z_C_sat + (Z_C0 - Z_C_sat) * (f_I - Ith_c / (1.0 + Ith_c)) / (1.0 - Ith_c / (1.0 + Ith_c))
            fc_num = (ZT + ZC) / Z_C0
            fc_mas = FC_floor_C + (1.0 / Z_C0) * (wp**(-h_T)) / (wp**(-h_T) + (1.0 / eps_p - 1.0))
            errs_c.append(abs(fc_num - fc_mas))
        max_err_car = max(max_err_car, max(errs_c))
        print(f"    L2={L2:.0e}: tau_part={tp:.5f}s, max|FC_CAR - master| = {max(errs_c):.2e}")
    assert max_err_car < 1e-5

    # 4B: Exact falling-branch scaling violation w_onset(L2) ~ L2^((N+1)/(m+1) - 1) = L2^(2/3) (N=4, m=2)
    N, m = 4, 2
    phi_p, Rtot_p, kap_p, Cm_p, Ith_p, psi0_p = 0.01, 1e20, 1e-20, 1e-6, 1e-2, 1e-3
    O1_p = solve_akpr_2lig(1e-4, 1.0, 0.0, 1.0, phi_p, kap_p, Cm_p, Ith_p, 1, psi0_p, Rtot_p, N, m, 1)[0]
    Th_p = O1_p * 100.0
    L2s = [1e6, 1e7, 1e8]
    w_ons = []
    for L2 in L2s:
        grid = np.geomspace(1e-5, 0.99, 800)
        fcs = np.array([solve_akpr_2lig(1e-4, 1.0, L2, t, phi_p, kap_p, Cm_p, Ith_p, 1, psi0_p, Rtot_p, N, m, 1)[0] / O1_p for t in grid])
        imin = np.argmin(fcs)
        fc_mid = 0.5 * (1.0 + fcs[imin])
        tc = brentq(lambda t: solve_akpr_2lig(1e-4, 1.0, L2, t, phi_p, kap_p, Cm_p, Ith_p, 1, psi0_p, Rtot_p, N, m, 1)[0] / O1_p - 1.0, grid[imin], 0.999)
        to = brentq(lambda t: solve_akpr_2lig(1e-4, 1.0, L2, t, phi_p, kap_p, Cm_p, Ith_p, 1, psi0_p, Rtot_p, N, m, 1)[0] / O1_p - fc_mid, grid[0], grid[imin])
        w_ons.append(exact_Lec50_f1k1(to, Th_p, phi_p, kap_p, Cm_p, Ith_p, psi0_p, Rtot_p, N, m) /
                     exact_Lec50_f1k1(tc, Th_p, phi_p, kap_p, Cm_p, Ith_p, psi0_p, Rtot_p, N, m))
    emp_exp = np.log(w_ons[-1] / w_ons[0]) / np.log(L2s[-1] / L2s[0])
    pred_exp = (N + 1.0) / (m + 1.0) - 1.0
    print(f"  4B-Falling-branch violation: w_onset(1e6..1e8)={[f'{v:.2e}' for v in w_ons]} => exp={emp_exp:.5f} vs exact (N+1)/(m+1)-1 = {pred_exp:.5f} (rel err={abs(emp_exp-pred_exp)/pred_exp:.2e})")
    assert abs(emp_exp - pred_exp) / pred_exp < 0.01

    # 4C: Audit of Kondo et al. (2025) published MCMC TCR & TCR/CAR model
    k = KONDO_2025_TCR
    c = KONDO_2025_CAR
    def CN_k(L, tau):
        return solve_akpr_2lig(L, tau, 0.0, tau, k["phi"], k["kappa"], k["Cm_th"], k["I_th"], 1, k["psi0"], k["Rtot"], k["N"], k["m"], 1)[0]

    Th_T = CN_k(1e12, c["tau_c_T"])
    L_N4_ThT = exact_Lec50_f1k1(10.0, Th_T, k["phi"], k["kappa"], k["Cm_th"], k["I_th"], k["psi0"], k["Rtot"], k["N"], k["m"])
    # Kondo 2025 OT-I tau map (from EC50*tau^6 = const, N4=10s): Q4=5.65, T4=4.48, V4=2.67, G4=1.77
    L_Q4_ThT = exact_Lec50_f1k1(5.65, Th_T, k["phi"], k["kappa"], k["Cm_th"], k["I_th"], k["psi0"], k["Rtot"], k["N"], k["m"])
    L_T4_ThT = exact_Lec50_f1k1(4.48, Th_T, k["phi"], k["kappa"], k["Cm_th"], k["I_th"], k["psi0"], k["Rtot"], k["N"], k["m"])
    L_V4_ThT = exact_Lec50_f1k1(2.67, Th_T, k["phi"], k["kappa"], k["Cm_th"], k["I_th"], k["psi0"], k["Rtot"], k["N"], k["m"])
    L_G4_ThT = exact_Lec50_f1k1(1.77, Th_T, k["phi"], k["kappa"], k["Cm_th"], k["I_th"], k["psi0"], k["Rtot"], k["N"], k["m"])
    alpha_k_ThT = np.log(L_T4_ThT / L_N4_ThT) / np.log(10.0 / 4.48)
    # Also at L_EC50(N4) = 10:
    Th_10 = CN_k(10.0, 10.0)
    L_Q4_10 = exact_Lec50_f1k1(5.65, Th_10, k["phi"], k["kappa"], k["Cm_th"], k["I_th"], k["psi0"], k["Rtot"], k["N"], k["m"])
    alpha_k_10 = np.log(L_Q4_10 / 10.0) / np.log(10.0 / 5.65)

    # Full Kondo 2025 TCR/CAR density-shift audit across 100x L_T = [1e5, 1e4, 1e3]
    RbC_inf = rb_1lig(1e12, c["tau_c_C"], c["Rtot_C"], c["kappa_C"])
    PhiC_c = (c["phi_C"] * c["tau_c_C"]) / (c["phi_C"] * c["tau_c_C"] + 1.0)
    sc0 = brentq(lambda sc: sc - (RbC_inf / ((c["phi_C"] * c["I_th_C"] / (c["I_th_C"] + sc / (1 + sc)) + c["psi0_C"]) * c["tau_c_C"] + 1.0) * PhiC_c**2) / c["Cm_th_C"], 0.0, 1e6)
    pC0 = c["phi_C"] * c["I_th_C"] / (c["I_th_C"] + sc0 / (1 + sc0)) + c["psi0_C"]
    Th_C = RbC_inf * (PhiC_c**2) * (pC0 * c["tau_c_C"]) / (pC0 * c["tau_c_C"] + 1.0)

    def Z_tc(L_T, tau_T):
        RbT = rb_1lig(L_T, tau_T, k["Rtot"], k["kappa"])
        RbC = rb_1lig(c["L_C_E2aPBX"], c["tau_C"], c["Rtot_C"], c["kappa_C"])
        PhiT = (k["phi"] * tau_T) / (k["phi"] * tau_T + 1.0)
        PhiC = (c["phi_C"] * c["tau_C"]) / (c["phi_C"] * c["tau_C"] + 1.0)
        sigT = (RbT / (k["phi"] * tau_T + 1.0) * PhiT**4) / k["Cm_th"]
        def eq_sC(sigC):
            d = 1.0 + sigT + sigC
            pC = c["phi_C"] * c["I_th_C"] / (c["I_th_C"] + c["gamma_CT"] * (sigT / d) + (sigC / d)) + c["psi0_C"]
            return sigC - (RbC / (pC * c["tau_C"] + 1.0) * PhiC**2) / c["Cm_th_C"]
        sigC = brentq(eq_sC, 0.0, 1e6)
        d = 1.0 + sigT + sigC
        IT, IC = sigT / d, sigC / d
        psiT = k["phi"] * k["I_th"] / (k["I_th"] + IT + c["gamma_TC"] * IC) + k["psi0"]
        psiC = c["phi_C"] * c["I_th_C"] / (c["I_th_C"] + c["gamma_CT"] * IT + IC) + c["psi0_C"]
        CNT = RbT * (PhiT**5) * (psiT * tau_T) / (psiT * tau_T + 1.0)
        CNC = RbC * (PhiC**2) * (psiC * c["tau_C"]) / (psiC * c["tau_C"] + 1.0)
        return (CNT**2) / (CNT**2 + Th_T**2), (CNC**2) / (CNC**2 + Th_C**2)

    ZC0 = Z_tc(0.0, 0.001)[1]
    t_parts, t_peaks = {}, {}
    print(f"  4C-Kondo 2025 Audit: Theta_T={Th_T:.4e}, L_EC50(N4)={L_N4_ThT:.2f}, alpha(N4->T4 @Th_T)={alpha_k_ThT:.2f}, alpha(N4->Q4 @L0=10)={alpha_k_10:.2f}")
    print(f"     L_EC50(V4@Th_T)={L_V4_ThT}, L_EC50(G4@Th_T)={L_G4_ThT} (non-activatable!)")
    for LT in [1e5, 1e4, 1e3]:
        tp = brentq(lambda t: (CN_k(LT, t)**2 / (CN_k(LT, t)**2 + Th_T**2)) - 0.1, 0.5, 20.0)
        tc = brentq(lambda t: (sum(Z_tc(LT, t)) / ZC0) - 1.0, 2.0, 20.0)
        rp = minimize_scalar(lambda t: sum(Z_tc(LT, t)) / ZC0, bounds=(0.1, tc), method="bounded")
        t_parts[LT], t_peaks[LT] = tp, rp.x
        print(f"     TCR/CAR L_T={LT:7.0e}: tau_part={tp:.3f}s, tau_cross={tc:.3f}s, tau_peak={rp.x:.3f}s, FC_min={rp.fun:.4f}, peak/part={rp.x/tp:.3f}")
    shift_part = t_parts[1e3] / t_parts[1e5]
    shift_peak = t_peaks[1e3] / t_peaks[1e5]
    print(f"     100x L_T shift (1e5->1e3): tau_part shifts {shift_part:.2f}x vs tau_peak shifts {shift_peak:.2f}x (adaptive-plateau collapse breakdown!)")
    assert np.isinf(L_V4_ThT) and np.isinf(L_G4_ThT)
    assert alpha_k_ThT > 11.0 and shift_part < 1.2 and shift_peak > 2.2
    print("  [PASS] Block 4 verified\n")


# ==============================================================================
# BLOCK 5: THEOREM 5 — EXACT HETEROGENEOUS-RATE MFPT & CUI-MEHTA SPEED RESOLUTION
# ==============================================================================
def compute_exact_mfpt(N, phi, psi_last, kappa, Rtot, tau, K=10):
    kbind = kappa * Rtot
    koff = 1.0 / tau
    Q = np.zeros((N + 1, N + 1))
    Q[0, 0] = -kbind
    Q[0, 1] = kbind
    for s in range(N):
        rf = psi_last if s == N - 1 else phi
        Q[s + 1, 0] = koff
        Q[s + 1, s + 1] = -(koff + rf)
        if s < N - 1:
            Q[s + 1, s + 2] = rf
    T1_ctmc = solve(Q, -np.ones(N + 1))[0]
    P_pass = ((phi * tau) / (1.0 + phi * tau))**(N - 1) * ((psi_last * tau) / (1.0 + psi_last * tau))
    T1_analytic = (1.0 / kbind + tau) / P_pass - tau
    evals, evecs = np.linalg.eig(Q)
    c_vec = evecs[0, :] * np.linalg.solve(evecs, np.ones(N + 1))
    def S1(t):
        return float(np.real(np.dot(c_vec, np.exp(evals * t))))
    TK_exact, _ = quad(lambda t: max(0.0, S1(t))**K, 0.0, 20.0 * T1_analytic / K + 5.0 * tau, limit=250)
    return T1_analytic, T1_ctmc, TK_exact, P_pass


def verify_block5(recal_N4m2):
    print("=" * 78)
    print("BLOCK 5: THEOREM 5 (EXACT HETEROGENEOUS-RATE MFPT & SPEED-PARADOX RESOLUTION)")
    print("=" * 78)
    k = KONDO_2025_TCR
    psi_min_k = k["phi"] * k["I_th"] / (1.0 + k["I_th"]) + k["psi0"]
    tau_N4_true = TAU_OTI["N4"]

    phi_r, Cm_r, Ith_r, psi0_r = recal_N4m2
    psi_min_r = phi_r * Ith_r / (1.0 + Ith_r) + psi0_r

    cases = [
        ("Kondo 2025 (alone, tau=10s)",         6, k["phi"], k["phi"],   k["kappa"], k["Rtot"], 10.0),
        ("Kondo 2025 (saturated, tau=10s)",     6, k["phi"], psi_min_k,  k["kappa"], k["Rtot"], 10.0),
        ("Recal N=4,m=2 (alone, tau=0.223s)",   4, phi_r,    phi_r,      1e-4,       k["Rtot"], tau_N4_true),
        ("Recal N=4,m=2 (saturated, 0.223s)",   4, phi_r,    psi_min_r,  1e-4,       k["Rtot"], tau_N4_true),
    ]
    res_map = {}
    for label, N, phi, psi_last, kap, Rtot, tau in cases:
        T1_an, T1_ctmc, T10, P_pass = compute_exact_mfpt(N, phi, psi_last, kap, Rtot, tau, K=10)
        rel_err = abs(T1_ctmc - T1_an) / T1_ctmc
        res_map[label] = (T1_an, T10, P_pass)
        print(f"  {label:36s}: P_pass={P_pass:.3e} | T1={T1_an:.4e}s (CTMC err={rel_err:.1e}) | T10_exact={T10:.4e}s (T1/10={T1_an/10:.4e}s)")
        assert rel_err < 1e-9

    # Verify exact slowdown identity (T1(sat)+tau)/(T1(0)+tau) == Phi(phi*tau)/Phi(psi_min*tau)
    sd_k = (res_map["Kondo 2025 (saturated, tau=10s)"][0] + 10.0) / (res_map["Kondo 2025 (alone, tau=10s)"][0] + 10.0)
    sd_k_th = ((k["phi"] * 10.0) / (1 + k["phi"] * 10.0)) / ((psi_min_k * 10.0) / (1 + psi_min_k * 10.0))
    sd_r = (res_map["Recal N=4,m=2 (saturated, 0.223s)"][0] + tau_N4_true) / (res_map["Recal N=4,m=2 (alone, tau=0.223s)"][0] + tau_N4_true)
    sd_r_th = ((phi_r * tau_N4_true) / (1 + phi_r * tau_N4_true)) / ((psi_min_r * tau_N4_true) / (1 + psi_min_r * tau_N4_true))
    Rinh_r = phi_r / psi_min_r
    speedup_T10 = res_map["Kondo 2025 (saturated, tau=10s)"][1] / res_map["Recal N=4,m=2 (saturated, 0.223s)"][1]
    print(f"  Exact slowdown factor: Kondo={sd_k:.2f} (theory={sd_k_th:.2f}, R_inh={k['phi']/psi_min_k:.1f})")
    print(f"                         Recal={sd_r:.2f} (theory={sd_r_th:.2f}, R_inh={Rinh_r:.1f}, fast-step suppression={(1+phi_r*tau_N4_true):.1f}x!)")
    print(f"  Saturated T10 speedup (Kondo 2025 / Recal N=4,m=2): {speedup_T10:.2e}x")
    assert abs(sd_k - sd_k_th) / sd_k_th < 1e-12
    assert abs(sd_r - sd_r_th) / sd_r_th < 1e-12
    assert speedup_T10 > 1e5
    print("  [PASS] Block 5 verified\n")


# ==============================================================================
# BLOCK 6: EMPIRICAL S-CURVE ANALYSIS ON OT-I (2026) & HUMAN 1G4 (PETTMANN 2021)
# ==============================================================================
def exact_Lrel_3param(tau, tau0, phi, beta, Rinf, N, m):
    def eval_cn(Lrel, t):
        Phi = (phi * t) / (phi * t + 1.0)
        Am = (Phi**m) / (phi * t + 1.0)
        v = beta * Lrel * t * Am
        psi = phi * (1.0 / (1.0 + v) + 1.0 / Rinf)
        return Lrel * t * (Phi**(N - 1)) * (psi * t) / (psi * t + 1.0)
    Th = eval_cn(1.0, tau0)
    Phi = (phi * tau) / (phi * tau + 1.0)
    Am = (Phi**m) / (phi * tau + 1.0)
    K = Th * beta * Am / (Phi**(N - 1))
    pt = phi * tau
    a = pt
    b = pt * (Rinf + 1.0) - K * (pt + Rinf)
    c = -K * (pt * (Rinf + 1.0) + Rinf)
    v = (-b + np.sqrt(max(0.0, b * b - 4.0 * a * c))) / (2.0 * a)
    return v / (beta * tau * Am)


def fit_3models(taus, y_obs, nm_list, seed):
    n_fit = len(y_obs)
    lx = np.log10(taus[0] / taus[1:])
    alpha_pl = float(np.dot(lx, y_obs) / np.dot(lx, lx))
    mse_pl = float(np.mean((alpha_pl * lx - y_obs)**2))

    # Pure KPR (k=2: continuous N, phi)
    best_k = (np.inf, None)
    for N0 in [1.0, 2.0, 4.0, 6.0, 8.0]:
        for lp0 in [-1.0, 0.0, 1.0, 2.0]:
            def lk(x):
                Nn, pp = x[0], 10**x[1]
                if not (0.0 <= Nn <= 10.0 and -4.0 <= x[1] <= 4.0):
                    return 1e9
                P0 = (pp * taus[0]) / (pp * taus[0] + 1.0)
                Ps = (pp * taus[1:]) / (pp * taus[1:] + 1.0)
                return float(np.mean((np.log10((taus[0] / taus[1:]) * (P0 / Ps)**Nn) - y_obs)**2))
            rk = minimize(lk, [N0, lp0], method="Nelder-Mead")
            if rk.fun < best_k[0]:
                best_k = (float(rk.fun), rk.x)

    # 3-param Saturable AKPR (k=3: phi, beta, Rinf)
    rng = np.random.default_rng(seed)
    best_a = (np.inf, None)
    for (Nn, mm) in nm_list:
        for _ in range(30):
            x0 = np.array([rng.uniform(-1.5, 2.8), rng.uniform(-5.0, 2.5), rng.uniform(0.5, 4.5)])
            def la(x):
                lp, lb, lR = x
                if not (-3.0 <= lp <= 3.5 and -8.0 <= lb <= 5.0 and 0.1 <= lR <= 5.5):
                    return 1e9
                ps = np.array([exact_Lrel_3param(t, taus[0], 10**lp, 10**lb, 10**lR, Nn, mm) for t in taus[1:]])
                return float(np.mean((np.log10(ps) - y_obs)**2))
            ra = minimize(la, x0, method="Nelder-Mead", options={"maxiter": 1500})
            if ra.fun < best_a[0]:
                best_a = (float(ra.fun), (Nn, mm, ra.x))

    def ic(mse, k):
        return n_fit * np.log(mse) + 2 * k, n_fit * np.log(mse) + k * np.log(n_fit)

    aic_pl, bic_pl = ic(mse_pl, 1)
    aic_k, bic_k = ic(best_k[0], 2)
    aic_a, bic_a = ic(best_a[0], 3)
    return dict(
        alpha_pl=alpha_pl, rmse_pl=np.sqrt(mse_pl), aic_pl=aic_pl, bic_pl=bic_pl,
        kpr_N=best_k[1][0], kpr_phi=10**best_k[1][1], rmse_kpr=np.sqrt(best_k[0]), aic_kpr=aic_k, bic_kpr=bic_k,
        akpr_N=best_a[1][0], akpr_m=best_a[1][1], akpr_Rinf=10**best_a[1][2][2],
        rmse_akpr=np.sqrt(best_a[0]), aic_akpr=aic_a, bic_akpr=bic_a,
        dAIC=aic_a - aic_k, dBIC=bic_a - bic_k,
    )


def verify_block6():
    print("=" * 78)
    print("BLOCK 6: EMPIRICAL S-CURVE ANALYSIS (OT-I 2026 & HUMAN 1G4 PETTMANN 2021)")
    print("=" * 78)

    # 6A: Load OT-I potencies_df_2021.json from bundled data/
    with open(os.path.join(DATA_DIR, "potencies_df_2021.json")) as f:
        pot_oti = json.load(f)

    # OLS slopes against Huhn 2026 active KD
    print("  6A: OT-I OLS discrimination power alpha against Huhn et al. (2026) active KD:")
    for ds_name, peps in [
        ("Daniels 2006", ["N4", "Q4", "T4", "Q7", "V4", "G4", "E1"]),
        ("Zehn 2009",    ["N4", "A2", "Q4", "T4", "V4"]),
        ("Achar 2020",   ["N4", "A2", "Q4", "T4", "V4", "G4"]),
        ("Achar 2021",   ["N4", "A2", "Q4", "T4", "V4", "G4", "E1"]),
    ]:
        xs = np.log10([HUHN_2026_TABLE1[p][0] for p in peps])
        ys = np.log10([pot_oti[ds_name][p] for p in peps])
        slope, _ = np.polyfit(xs, ys, 1)
        r2 = np.corrcoef(xs, ys)[0, 1]**2
        print(f"    {ds_name:14s} (n={len(peps)}): alpha_OLS = {slope:.3f}, R^2 = {r2:.4f}")

    # Monte Carlo KD error propagation on OT-I local slopes
    rng = np.random.default_rng(2026)
    n_mc = 10000
    kd_mc = {p: HUHN_2026_TABLE1[p][0] * np.exp(rng.normal(0.0, np.log(HUHN_2026_TABLE1[p][1]) / np.sqrt(HUHN_2026_TABLE1[p][2]), n_mc))
             for p in ("N4", "T4", "V4", "G4", "E1")}
    print("  6B: OT-I local slopes with 10,000-draw MC KD uncertainty propagation:")
    for ds_name in ("Achar 2021", "Daniels 2006"):
        ds = pot_oti[ds_name]
        a1 = np.log10(ds["T4"] / ds["N4"]) / np.log10(kd_mc["T4"] / kd_mc["N4"])
        a2 = np.log10(ds["G4"] / ds["T4"]) / np.log10(kd_mc["G4"] / kd_mc["T4"])
        a3 = np.log10(ds["E1"] / ds["G4"]) / np.log10(kd_mc["E1"] / kd_mc["G4"])
        p_nonmono = float(np.mean(a2 > a3))
        print(f"    {ds_name:14s}: N4->T4={np.median(a1):.2f} [{np.percentile(a1,2.5):.2f},{np.percentile(a1,97.5):.2f}] | "
              f"T4->G4={np.median(a2):.2f} [{np.percentile(a2,2.5):.2f},{np.percentile(a2,97.5):.2f}] | "
              f"G4->E1={np.median(a3):.2f} [{np.percentile(a3,2.5):.2f},{np.percentile(a3,97.5):.2f}] | P(T4->G4 > G4->E1)={p_nonmono:.5f}")
        assert p_nonmono > 0.999

    # Model selection on Achar 2021 (N4..G4 and N4..E1)
    print("  6C: OT-I Achar 2021 IL-2 model selection (PowerLaw k=1 vs Pure KPR k=2 vs Sat AKPR k=3):")
    for tag, pnames, sd in [
        ("Achar 2021 (N4..G4, n_fit=5)", ["N4", "A2", "Q4", "T4", "V4", "G4"], 601),
        ("Achar 2021 (N4..E1, n_fit=6)", ["N4", "A2", "Q4", "T4", "V4", "G4", "E1"], 602),
    ]:
        taus = np.array([TAU_OTI[p] for p in pnames])
        y_obs = np.log10([pot_oti["Achar 2021"][p] for p in pnames[1:]])
        r = fit_3models(taus, y_obs, [(2, 0), (3, 1), (4, 2)], sd)
        print(f"    {tag}:")
        print(f"      Pure KPR (k=2): N={r['kpr_N']:.2f}, phi={r['kpr_phi']:.2f} s^-1, RMSE={r['rmse_kpr']:.4f} dec")
        print(f"      Sat AKPR (k=3): N={r['akpr_N']},m={r['akpr_m']}, Rinf={r['akpr_Rinf']:.1f}, RMSE={r['rmse_akpr']:.4f} dec, dAIC={r['dAIC']:+.2f}, dBIC={r['dBIC']:+.2f}")
        assert r["dAIC"] < -5.0 and r["dBIC"] < -5.0

    # 6D: Parse raw Pettmann 2021 1G4 CSVs from bundled data/pettmann_1g4/
    kd_1g4, kd_1g4_sd, kd_1g4_n = {}, {}, {}
    with open(os.path.join(DATA_DIR, "pettmann_1g4", "fig1_data2.csv"), encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
        for row in rows[2:]:
            if not row or not row[0].strip():
                continue
            name = row[0].strip().replace("NYE ", "")
            kd_1g4[name] = float(row[6])
            kd_1g4_sd[name] = float(row[7])
            kd_1g4_n[name] = int(row[9])
    tau_1g4 = {p: 1.0 / (0.05 * v) for p, v in kd_1g4.items()}

    def fit_p15(concs, resps, rel=False):
        mask = (concs > 0) & np.isfinite(resps)
        c, r = concs[mask], resps[mask]
        order = np.argsort(c)
        c, r = c[order], r[order]
        target = np.min(resps[np.isfinite(resps)]) + 15.0 if rel else 15.0
        if np.max(r) < target or np.min(r) > target:
            return np.nan
        for i in range(len(c) - 1):
            if r[i] <= target <= r[i + 1] and r[i + 1] > r[i]:
                frac = (target - r[i]) / (r[i + 1] - r[i])
                return 10**(np.log10(c[i]) + frac * (np.log10(c[i + 1]) - np.log10(c[i])))
        return np.nan

    cohorts = {}
    for cname, sub, rel in [("Naive+DC", "naive", False), ("Blasts+U87", "blasts", True)]:
        exps = []
        alphas_e = []
        for fp in sorted(glob.glob(os.path.join(DATA_DIR, "pettmann_1g4", sub, "*.csv"))):
            with open(fp, encoding="utf-8-sig") as f:
                rows = list(csv.reader(f))
            hdr = [h.strip() for h in rows[0]]
            concs = np.array([float(r[0]) for r in rows[1:] if r and r[0]])
            d = {}
            for j, p in enumerate(hdr[1:], 1):
                if p not in kd_1g4:
                    continue
                vals = []
                for r in rows[1:]:
                    if not r or not r[0]:
                        continue
                    try:
                        vals.append(float(r[j]))
                    except ValueError:
                        vals.append(np.nan)
                p15 = fit_p15(concs, np.array(vals), rel=rel)
                if np.isfinite(p15):
                    d[p] = p15
            if "9V" in d and len(d) >= 4:
                kds_e = [kd_1g4[k] for k in d]
                p15_e = [d[k] for k in d]
                alphas_e.append(np.polyfit(np.log10(kds_e), np.log10(p15_e), 1)[0])
                exps.append({k: v / d["9V"] for k, v in d.items()})
        cohorts[cname] = (exps, alphas_e)

    print("  6D: Human 1G4 TCR (Pettmann 2021 raw APC CSVs, n=5 Naive+DC, n=5 Blasts+U87):")
    print(f"    Per-experiment OLS alpha: Naive+DC = {np.mean(cohorts['Naive+DC'][1]):.3f} +/- {np.std(cohorts['Naive+DC'][1]):.3f} (n={len(cohorts['Naive+DC'][1])}), "
          f"Blasts+U87 = {np.mean(cohorts['Blasts+U87'][1]):.3f} +/- {np.std(cohorts['Blasts+U87'][1]):.3f} (n={len(cohorts['Blasts+U87'][1])})")

    peps_1g4 = ["9V", "6V", "3Y", "4D", "6T", "4A", "5Y", "5F"]
    for gname, exps, sd in [
        ("1G4 Naive+DC (n=5)", cohorts["Naive+DC"][0], 701),
        ("1G4 Blasts+U87 (n=5)", cohorts["Blasts+U87"][0], 702),
        ("1G4 Pooled Naive+Blasts (n=10)", cohorts["Naive+DC"][0] + cohorts["Blasts+U87"][0], 703),
    ]:
        peps = [p for p in peps_1g4 if sum(p in e for e in exps) >= 3]
        ym = {p: float(np.mean([np.log10(e[p]) for e in exps if p in e])) for p in peps}
        yse = {p: float(np.std([np.log10(e[p]) for e in exps if p in e], ddof=1) / np.sqrt(sum(p in e for e in exps))) if p != "9V" else 0.0 for p in peps}
        taus = np.array([tau_1g4[p] for p in peps])
        y_obs = np.array([ym[p] for p in peps[1:]])
        r = fit_3models(taus, y_obs, [(1, 0), (2, 0), (3, 1)], sd)
        print(f"    {gname} (n_fit={len(y_obs)}): PowerLaw RMSE={r['rmse_pl']:.4f} | Pure KPR RMSE={r['rmse_kpr']:.4f} (N={r['kpr_N']:.2f}) | "
              f"Sat AKPR (N={r['akpr_N']},m={r['akpr_m']}) RMSE={r['rmse_akpr']:.4f}, dAIC={r['dAIC']:+.2f}, dBIC={r['dBIC']:+.2f}")
        if "Pooled" in gname:
            assert r["dAIC"] < -4.0 and r["dBIC"] < -4.0
            # MC KD + P15 uncertainty propagation on 1G4 Pooled
            kd_m = np.array([kd_1g4[p] for p in peps_1g4])
            kd_se = np.array([kd_1g4_sd[p] / np.sqrt(kd_1g4_n[p]) for p in peps_1g4])
            ym_arr = np.array([ym[p] for p in peps_1g4])
            yse_arr = np.array([yse[p] for p in peps_1g4])
            kd_draw = np.maximum(0.1, rng.normal(kd_m, kd_se, size=(n_mc, len(peps_1g4))))
            y_draw = rng.normal(ym_arr, yse_arr, size=(n_mc, len(peps_1g4)))
            a_6t4a = (y_draw[:, 5] - y_draw[:, 4]) / np.log10(kd_draw[:, 5] / kd_draw[:, 4])
            a_4d4a = (y_draw[:, 5] - y_draw[:, 3]) / np.log10(kd_draw[:, 5] / kd_draw[:, 3])
            a_4a5f = (y_draw[:, 7] - y_draw[:, 5]) / np.log10(kd_draw[:, 7] / kd_draw[:, 5])
            p_6t = float(np.mean(a_6t4a > a_4a5f))
            p_4d = float(np.mean(a_4d4a > a_4a5f))
            print(f"    1G4 Pooled MC local slopes (10,000 draws, KD SE + P15 SE):")
            print(f"      6T->4A: median={np.median(a_6t4a):.2f} 95% CI=[{np.percentile(a_6t4a,2.5):.2f}, {np.percentile(a_6t4a,97.5):.2f}] (P > 4A->5F: {p_6t:.4f})")
            print(f"      4D->4A: median={np.median(a_4d4a):.2f} 95% CI=[{np.percentile(a_4d4a,2.5):.2f}, {np.percentile(a_4d4a,97.5):.2f}] (P > 4A->5F: {p_4d:.4f})")
            print(f"      4A->5F: median={np.median(a_4a5f):.2f} 95% CI=[{np.percentile(a_4a5f,2.5):.2f}, {np.percentile(a_4a5f,97.5):.2f}]")
            assert p_6t > 0.995 and p_4d > 0.95
    print("  [PASS] Block 6 verified\n")


# ==============================================================================
# BLOCK 7: JOINT 4-PARAM RECALIBRATION ON HUHN 2026 + SELF DARK-MATTER m-LAW
# ==============================================================================
def verify_block7():
    print("=" * 78)
    print("BLOCK 7: 4-PARAM RECALIBRATION (EXACT KONDO kappa=1e-4, Rtot) & SELF m-LAW")
    print("=" * 78)
    with open(os.path.join(DATA_DIR, "potencies_df_2021.json")) as f:
        achar21 = json.load(f)["Achar 2021"]

    Rtot = KONDO_2025_TCR["Rtot"]
    kappa = KONDO_2025_TCR["kappa"]  # 1e-4 s^-1
    L0 = 18.4   # Kondo 2025 E2aPBX N4 EC50 molecule count (57980 * 34.3pM / 108nM)
    L1 = 184.0  # 10x EC50 (~0.3 nM N4)
    L2_hi = 5e4
    pnames = ["N4", "A2", "Q4", "T4", "V4", "G4"]
    taus = np.array([TAU_OTI[p] for p in pnames])
    y_obs = np.log10([achar21[p] for p in pnames[1:]])

    # Baseline Pure KPR with exact Rb (kappa=1e-4, Rtot=121793.3)
    best_kpr = (np.inf, None)
    for N in [1, 2, 3, 4, 5, 6]:
        def lk(x):
            phi = 10**x[0]
            Rb0 = rb_1lig(L0, taus[0], Rtot, kappa)
            Th = Rb0 * ((phi * taus[0]) / (1.0 + phi * taus[0]))**N
            ps = [exact_Lec50_6F(t, Th, phi, kappa, Rtot, N) / L0 for t in taus[1:]]
            if not np.all(np.isfinite(ps)):
                return 1e9
            return float(np.mean((np.log10(ps) - y_obs)**2))
        rk = minimize(lk, [1.2], method="Nelder-Mead")
        if rk.fun < best_kpr[0]:
            best_kpr = (float(rk.fun), (N, 10**rk.x[0]))
    print(f"  Pure KPR baseline (exact Rb, kappa=1e-4): N={best_kpr[1][0]}, phi={best_kpr[1][1]:.2f} s^-1, RMSE={np.sqrt(best_kpr[0]):.4f} dec (FC=1.0 always)")

    # Distributed self-pMHC repertoire (200 deterministic lognormal quantiles, median 10 mM, truncated >= Catnb 2024 uM, sum L_self = 1e5)
    u_q = (np.arange(200) + 0.5) / 200.0
    kd_dist = np.maximum(2024.0, 10000.0 * np.exp(0.9 * norm.ppf(u_q)))
    L_dist = np.full(200, 1e5 / 200.0)
    tau_dist = 1.0 / (KON_OTI * kd_dist)

    recal_results = {}
    fc_self_list = []
    snr_list = []
    for (N, m) in [(2, 0), (3, 1), (4, 2), (5, 3)]:
        best = (np.inf, None)
        rng = np.random.default_rng(700 + 10 * N + m + len(pnames))
        for _ in range(30):
            x0 = np.array([rng.uniform(0.5, 2.5), rng.uniform(1.5, 4.8), rng.uniform(-4.5, -1.5), rng.uniform(-3.5, -1.0)])
            def loss(x):
                lphi, lCm, lIth, lrat = x
                if not (-0.5 <= lphi <= 3.5 and -4.0 <= lCm <= 6.0 and -6.0 <= lIth <= 0.0 and -4.5 <= lrat <= -0.2):
                    return 1e9
                phi, Cm_th, I_th = 10**lphi, 10**lCm, 10**lIth
                psi0 = phi * (10**lrat)
                Th = solve_akpr_2lig(L0, taus[0], 0.0, taus[0], phi, kappa, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0]
                errs = []
                for t, y in zip(taus[1:], y_obs):
                    Lp = exact_Lec50_f1k1(t, Th, phi, kappa, Cm_th, I_th, psi0, Rtot, N, m)
                    errs.append(4.0 if (not np.isfinite(Lp) or Lp > 1e12) else (np.log10(Lp / L0) - y))
                mse = float(np.mean(np.array(errs)**2))
                CN_ag = solve_akpr_2lig(L1, taus[0], 0.0, taus[0], phi, kappa, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0]
                fc_g4 = solve_akpr_2lig(L1, taus[0], L2_hi, TAU_OTI["G4"], phi, kappa, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0] / CN_ag
                fc_v4 = solve_akpr_2lig(L1, taus[0], L2_hi, TAU_OTI["V4"], phi, kappa, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0] / CN_ag
                psi_min = phi * I_th / (I_th + 1.0) + psi0
                kbind = kappa * Rtot
                Psat = (((phi * taus[0]) / (phi * taus[0] + 1.0))**(N - 1)) * ((psi_min * taus[0]) / (psi_min * taus[0] + 1.0))
                T10_sat = ((1.0 / kbind + taus[0]) / Psat - taus[0]) / 10.0
                pen = (4.0 * max(0.0, np.log10(max(fc_g4, 1e-6) / 0.15))**2
                       + 2.0 * max(0.0, np.log10(max(fc_v4, 1e-6) / 0.25))**2
                       + 2.0 * max(0.0, np.log10(max(T10_sat, 1e-3) / 30.0))**2)
                return mse + pen
            res = minimize(loss, x0, method="Nelder-Mead", options={"maxiter": 1400})
            if res.fun < best[0]:
                best = (float(res.fun), res.x)

        x = best[1]
        phi, Cm_th, I_th = 10**x[:3]
        psi0 = phi * (10**x[3])
        psi_min = phi * I_th / (1.0 + I_th) + psi0
        Rinh = phi / psi_min

        Th = solve_akpr_2lig(L0, taus[0], 0.0, taus[0], phi, kappa, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0]
        preds = [exact_Lec50_f1k1(t, Th, phi, kappa, Cm_th, I_th, psi0, Rtot, N, m) / L0 for t in taus]
        Th6f = rb_1lig(L0, taus[0], Rtot, kappa) * ((phi * taus[0]) / (1.0 + phi * taus[0]))**N
        preds6f = [exact_Lec50_6F(t, Th6f, phi, kappa, Rtot, N) / L0 for t in taus]
        rmse = float(np.sqrt(np.mean([(np.log10(p) - y)**2 for p, y in zip(preds[1:], y_obs)])))

        CN_ag = solve_akpr_2lig(L1, taus[0], 0.0, taus[0], phi, kappa, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0]
        fcs_hi = {p: solve_akpr_2lig(L1, taus[0], L2_hi, TAU_OTI[p], phi, kappa, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0] / CN_ag
                  for p in ("T4", "V4", "G4", "Catnb", "E1")}
        fcs_lo = {p: solve_akpr_2lig(L1, taus[0], 5e2, TAU_OTI[p], phi, kappa, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0] / CN_ag
                  for p in ("Q4", "T4", "V4", "G4", "Catnb")}

        # Multi-ligand distributed self background (1e5 total self-pMHCs)
        kt1 = kappa * taus[0]
        kts = kappa * tau_dist
        F_d = brentq(lambda Fv: Fv + L1 * (kt1 * Fv) / (1 + kt1 * Fv) + np.sum(L_dist * (kts * Fv) / (1 + kts * Fv)) - Rtot, 0.0, Rtot, xtol=1e-13)
        Rb1_d = L1 * (kt1 * F_d) / (1 + kt1 * F_d)
        Rbs_d = L_dist * (kts * F_d) / (1 + kts * F_d)
        Phi1 = (phi * taus[0]) / (phi * taus[0] + 1.0)
        Phis = (phi * tau_dist) / (phi * tau_dist + 1.0)
        M_tot = Rb1_d / (phi * taus[0] + 1.0) * (Phi1**m) + np.sum(Rbs_d / (phi * tau_dist + 1.0) * (Phis**m))
        I_d = M_tot / (Cm_th + M_tot)
        psi_d = phi * I_th / (I_th + I_d) + psi0
        CN_mix_d = Rb1_d * (Phi1**(N - 1)) * (psi_d * taus[0]) / (psi_d * taus[0] + 1.0) + np.sum(Rbs_d * (Phis**(N - 1)) * (psi_d * tau_dist) / (psi_d * tau_dist + 1.0))
        CN_self_only = float(np.sum(Rbs_d * (Phis**(N - 1)) * (psi_d * tau_dist) / (psi_d * tau_dist + 1.0)))
        fc_dist = float(CN_mix_d / CN_ag)
        # 10 N4 ligands on 1e5 distributed self background -> S/B & Poisson SNR
        F_10 = brentq(lambda Fv: Fv + 10.0 * (kt1 * Fv) / (1 + kt1 * Fv) + np.sum(L_dist * (kts * Fv) / (1 + kts * Fv)) - Rtot, 0.0, Rtot, xtol=1e-13)
        Rb10 = 10.0 * (kt1 * F_10) / (1 + kt1 * F_10)
        Rbs10 = L_dist * (kts * F_10) / (1 + kts * F_10)
        M10 = Rb10 / (phi * taus[0] + 1.0) * (Phi1**m) + np.sum(Rbs10 / (phi * tau_dist + 1.0) * (Phis**m))
        I10 = M10 / (Cm_th + M10)
        psi10 = phi * I_th / (I_th + I10) + psi0
        CN_sig10 = Rb10 * (Phi1**(N - 1)) * (psi10 * taus[0]) / (psi10 * taus[0] + 1.0)
        CN_bg10 = float(np.sum(Rbs10 * (Phis**(N - 1)) * (psi10 * tau_dist) / (psi10 * tau_dist + 1.0)))
        snr10 = float(CN_sig10 / np.sqrt(CN_sig10 + CN_bg10))
        sb10 = float(CN_sig10 / CN_bg10)

        T1_0, _, T10_0, _ = compute_exact_mfpt(N, phi, phi, kappa, Rtot, taus[0], K=10)
        T1_s, _, T10_s, _ = compute_exact_mfpt(N, phi, psi_min, kappa, Rtot, taus[0], K=10)

        fc_self_list.append(fc_dist)
        snr_list.append(snr10)
        recal_results[(N, m)] = (phi, Cm_th, I_th, psi0)
        print(f"  N={N},m={m}: RMSE={rmse:.4f} dec | phi={phi:.2f}, Cm_th={Cm_th:.2e}, I_th={I_th:.2e}, R_inh={Rinh:.1f}")
        print(f"           FC(5e4): T4={fcs_hi['T4']:.3f}, V4={fcs_hi['V4']:.3f}, G4={fcs_hi['G4']:.3f}, Catnb={fcs_hi['Catnb']:.3f}, E1={fcs_hi['E1']:.3f}")
        print(f"           FC(5e2): Q4={fcs_lo['Q4']:.3f}, T4={fcs_lo['T4']:.3f}, V4={fcs_lo['V4']:.3f}, G4={fcs_lo['G4']:.3f}, Catnb={fcs_lo['Catnb']:.3f}")
        print(f"           Self(1e5 dist): FC={fc_dist:.3f}, S/B(10 N4)={sb10:.1f}, SNR={snr10:.2f} | T10_exact={T10_0:.3f}s -> {T10_s:.3f}s")
        if (N, m) == (4, 2):
            print("           N=4,m=2 WT vs 6F-CD3zeta (Gaud 2023 prediction):")
            for p, pr, p6 in zip(pnames, preds, preds6f):
                print(f"             {p:4s}: obs={achar21[p]:9.1f}  WT={pr:9.1f}  6F={p6:7.1f}  (6F boost={pr/p6:6.1f}x)")
            # Assert all key empirical reconciliations for N=4, m=2
            assert rmse < 0.42 and rmse < np.sqrt(best_kpr[0]) - 0.20
            assert fcs_hi["V4"] < 0.20 and fcs_hi["G4"] < 0.20 and fcs_hi["E1"] > fcs_hi["G4"] * 2.0
            assert fcs_lo["T4"] < fcs_lo["G4"]  # rightward density shift of peak!
            assert (preds[4] / preds6f[4]) > 100.0 and (preds[5] / preds6f[5]) > 200.0 and abs(preds[1] / preds6f[1] - 1.0) < 0.2
            assert T10_s < 2.0

    # Assert strict monotonic improvement in self-background immunity & SNR with m = 0 -> 1 -> 2 -> 3
    for i in range(len(fc_self_list) - 1):
        assert fc_self_list[i + 1] > fc_self_list[i], f"Self immunity not increasing in m: {fc_self_list}"
        assert snr_list[i + 1] > snr_list[i], f"SNR not increasing in m: {snr_list}"
    print(f"  Self-background m-selection law verified: FC(1e5 dist-self) = {[round(x,3) for x in fc_self_list]}, SNR = {[round(x,2) for x in snr_list]}")
    print("  [PASS] Block 7 verified\n")
    return recal_results[(4, 2)]


def main():
    t0 = time.time()
    verify_block1()
    verify_block2()
    verify_block3()
    verify_block4()
    recal_N4m2 = verify_block7()
    verify_block5(recal_N4m2)
    verify_block6()
    print("=" * 78)
    print(f"ALL 7 VERIFICATION BLOCKS PASSED SUCCESSFULLY in {time.time() - t0:.2f} s")
    print("=" * 78)


if __name__ == "__main__":
    main()
