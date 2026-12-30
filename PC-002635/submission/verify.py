#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-002635:
"Critical-current loss in fusion-irradiated REBCO tapes at operating field"

Uses only Python stdlib + numpy + scipy (no network).
Reproduces every numerical bound, table entry, sensitivity check, and
quantitative audit reported in SOLUTION.md, and asserts all proved
mathematical inequalities and consistency identities.
"""

import math
import numpy as np
from scipy.optimize import brentq

# =============================================================================
# 0. Fundamental constants & published empirical parameters (opened sources)
# =============================================================================
PHI_0 = 2.067833848e-15      # Magnetic flux quantum [Wb]
E_CRIT = 1.0e-4              # Electric field criterion: 1 uV/cm = 1e-4 V/m
NU_0 = 2.5e7                 # Vortex depinning attempt frequency [s^-1] (Eisterer 2025)
ALPHA_P = 3.0                # Pristine impurity parameter xi_0 / l_p (Eisterer 2025)
K_RHO = -16.5                # (Tc,p / rho_n,p) * (d rho_n / d Tc) (Eisterer 2025)
SEC_PER_FPY = 365.25 * 86400.0  # 3.15576e7 s / full-power year

# Eisterer (2025) Table 1 & Fig. 3-4 parameters at 15 T, 30 K
SAMPLES_EISTERER = {
    "SP_SCS09_S": dict(Tc_p=92.6, Ic_p=43.4, n_p=17.3, dn=0.85, eta_sat=2.85),
    "SP_SCS09_U": dict(Tc_p=92.6, Ic_p=43.4, n_p=17.3, dn=0.85, eta_sat=1.95),
    "SP_SCS09_P": dict(Tc_p=92.6, Ic_p=43.4, n_p=17.3, dn=0.85, eta_sat=1.85),
    "SP_SCS13_S": dict(Tc_p=89.5, Ic_p=87.9, n_p=22.0, dn=1.17, eta_sat=2.75),
    "SuN_HCN_S":  dict(Tc_p=93.2, Ic_p=41.0, n_p=15.5, dn=0.71, eta_sat=3.25),
}

# =============================================================================
# Core physics & proved envelope functions (Theorem 1)
# =============================================================================
def c_creep(B):
    """Dimensionless creep base E_crit / (sqrt(Phi_0 * B) * nu_0)."""
    return E_CRIT / (math.sqrt(PHI_0 * B) * NU_0)


def psi_T(D, Tc_p, T=0.0, a=None, b_stress=0.0, sigma_GPa=0.0):
    """Reduced-temperature factor [1 - (T / Tc_eff)^a] / [1 - (T / Tc_p)^a]."""
    if T <= 0.0 or a is None:
        return 1.0
    Tc_eff = Tc_p - D + b_stress * sigma_GPa
    if Tc_eff <= T:
        return 0.0
    t0 = T / Tc_p
    tD = T / Tc_eff
    return (1.0 - tD**a) / (1.0 - t0**a)


def F_dp(D, Tc_p, alpha_p=ALPHA_P, K_rho=K_RHO):
    """Depairing current density ratio J_dp(D)/J_dp,p (Eisterer 2025 Eq. 8)."""
    tc = 1.0 - D / Tc_p
    g = 1.0 - K_rho * (1.0 - tc)
    return math.sqrt((alpha_p + 1.0) * (tc**3) / (alpha_p * g + tc))


def F_dp_dirty(D, Tc_p, K_rho=K_RHO):
    """Dirty-limit (alpha_p -> inf) lower bound on J_dp(D)/J_dp,p."""
    tc = 1.0 - D / Tc_p
    g = 1.0 - K_rho * (1.0 - tc)
    return math.sqrt((tc**3) / g)


def r_n_small(D, Tc_p):
    """Small-defect (d << xi) upper envelope on n(D)/n_p: tc^2."""
    tc = 1.0 - D / Tc_p
    return tc**2


def r_n_large(D, Tc_p, alpha_p=ALPHA_P, K_rho=K_RHO):
    """Large-defect (d >= xi) lower envelope on n(D)/n_p: lambda_p^2 / lambda^2."""
    tc = 1.0 - D / Tc_p
    g = 1.0 - K_rho * (1.0 - tc)
    return (alpha_p + 1.0) * tc / (alpha_p * g + tc)


def r_n_dirty_large(D, Tc_p, K_rho=K_RHO):
    """Dirty-limit (alpha_p -> inf) large-defect lower envelope: tc / g(tc)."""
    tc = 1.0 - D / Tc_p
    g = 1.0 - K_rho * (1.0 - tc)
    return tc / g


def F_D(D, Tc_p, B, n_p, mode="small", dn=None, T=0.0, a=None,
        b_stress=0.0, sigma_GPa=0.0, alpha_p=ALPHA_P, K_rho=K_RHO):
    """Degradation function F_D(D, B, T, sigma) for mode in {'dirty_large','large','linear','small'}."""
    psi = psi_T(D, Tc_p, T=T, a=a, b_stress=b_stress, sigma_GPa=sigma_GPa)
    if psi <= 0.0:
        return 0.0
    if mode == "dirty_large":
        fdp = F_dp_dirty(D, Tc_p, K_rho=K_rho) * (psi ** 1.5)
        rn = r_n_dirty_large(D, Tc_p, K_rho=K_rho) * psi
    else:
        fdp = F_dp(D, Tc_p, alpha_p=alpha_p, K_rho=K_rho) * (psi ** 1.5)
        if mode == "small":
            rn = r_n_small(D, Tc_p) * (psi ** 2)
        elif mode == "large":
            rn = r_n_large(D, Tc_p, alpha_p=alpha_p, K_rho=K_rho) * psi
        elif mode == "linear":
            assert dn is not None
            rn = (1.0 - dn * D / n_p) * psi
            if rn <= 0.0:
                return 0.0
        else:
            raise ValueError(f"Unknown mode: {mode}")
    nu_D = (1.0 / rn - 1.0) / n_p
    return fdp * (c_creep(B) ** nu_D)


def solve_D_lim(target_FD, Tc_p, B, n_p, mode="small", dn=None, T=0.0, a=None,
                b_stress=0.0, sigma_GPa=0.0, alpha_p=ALPHA_P, K_rho=K_RHO):
    """Solve F_D(D) = target_FD uniquely for D in [0, Tc_p + b*sigma - T)."""
    if target_FD >= 1.0:
        return 0.0
    D_max = (Tc_p + b_stress * sigma_GPa - T) * 0.999
    if mode == "linear" and dn is not None:
        D_max = min(D_max, (n_p / dn) * 0.995)
    def f(D):
        return F_D(D, Tc_p, B, n_p, mode=mode, dn=dn, T=T, a=a,
                   b_stress=b_stress, sigma_GPa=sigma_GPa,
                   alpha_p=alpha_p, K_rho=K_rho) - target_FD
    if f(0.0) <= 0.0:
        return 0.0
    if f(D_max) >= 0.0:
        return D_max
    return brentq(f, 0.0, D_max, xtol=1e-12, rtol=1e-12)


# =============================================================================
# Periodic warm-up cycling functions (Theorem 2)
# =============================================================================
def simulate_sawtooth(D_cold_lim, D_ann_lim, k_cold, R, dPhi):
    """Direct cycle-by-cycle simulation under static activation-energy partitioning."""
    if k_cold * dPhi >= D_cold_lim:
        return D_cold_lim / k_cold
    D_surv = (1.0 - R) * k_cold * dPhi
    j = 1
    while True:
        if D_surv >= D_ann_lim:
            return j * dPhi
        if D_surv + k_cold * dPhi >= D_ann_lim:
            return j * dPhi + (D_ann_lim - D_surv) / k_cold
        D_surv += (1.0 - R) * k_cold * dPhi
        j += 1


def closed_form_cyc(D_cold_lim, D_ann_lim, k_cold, R, dPhi):
    """Exact closed-form fluence limit under periodic warm-up cycling (Theorem 2)."""
    if k_cold * dPhi >= D_cold_lim:
        return D_cold_lim / k_cold
    x = D_ann_lim / (k_cold * dPhi)
    if x <= 1.0 - R:
        return dPhi
    j_star = max(1, int(math.ceil((x - 1.0) / (1.0 - R))))
    while j_star > 1 and (j_star - 1) * (1.0 - R) + 1.0 >= x - 1e-12:
        j_star -= 1
    while j_star * (1.0 - R) + 1.0 < x - 1e-12:
        j_star += 1
    delta = max(0.0, D_ann_lim / k_cold - j_star * (1.0 - R) * dPhi)
    return j_star * dPhi + delta


# =============================================================================
# SECTION 1: Theorem 1 verification & Disorder-to-Margin Bounds
# =============================================================================
def run_section_1():
    print("=" * 78)
    print("SECTION 1: THEOREM 1 — PARAMETER-FREE DISORDER-TO-MARGIN BOUNDS D_lim")
    print("=" * 78)

    # 1A. Verify exact algebraic identity for r_n^small - r_n^large and tc*
    tc_star = (ALPHA_P + 1.0) / (ALPHA_P * abs(K_RHO) - 1.0)
    B_creep_min = (E_CRIT ** 2) / (PHI_0 * (NU_0 ** 2))
    print(f"Threshold t_c* = (alpha_p+1)/(alpha_p|K_rho|-1) = {tc_star:.6f} "
          f"(D* = {(1.0 - tc_star)*100:.2f}% of Tc,p)")
    print(f"Minimum B for c_creep(B) < 1: B_min = {B_creep_min:.3e} T")
    print(f"c_creep(15 T) = {c_creep(15.0):.4e}, ln c(15 T) = {math.log(c_creep(15.0)):.4f}")
    assert abs(tc_star - 4.0 / 48.5) < 1e-15

    # Check exact identity and alpha_p monotonicity on dense grid
    Tc_test = 92.6
    for D in np.linspace(0.01, (1.0 - tc_star) * Tc_test - 0.05, 500):
        tc = 1.0 - D / Tc_test
        g = 1.0 - K_RHO * (1.0 - tc)
        lhs = r_n_small(D, Tc_test) - r_n_large(D, Tc_test)
        rhs = tc * (1.0 - tc) * ((ALPHA_P * abs(K_RHO) - 1.0) * tc - (ALPHA_P + 1.0)) / (ALPHA_P * g + tc)
        assert abs(lhs - rhs) < 1e-14
        assert r_n_dirty_large(D, Tc_test) < r_n_large(D, Tc_test) < r_n_small(D, Tc_test) < 1.0
        assert F_dp_dirty(D, Tc_test) < F_dp(D, Tc_test) < tc
        assert (F_D(D, Tc_test, 15.0, 17.3, "dirty_large")
                < F_D(D, Tc_test, 15.0, 17.3, "large")
                < F_D(D, Tc_test, 15.0, 17.3, "small"))

    # Check psi_T monotonicity in exponent a >= 1
    for T in [4.2, 20.0, 30.0, 40.0, 50.0]:
        for D in [1.0, 5.0, 10.0, 15.0]:
            p1 = psi_T(D, 92.6, T=T, a=1.0)
            p2 = psi_T(D, 92.6, T=T, a=2.0)
            p4 = psi_T(D, 92.6, T=T, a=4.0)
            assert 0.0 < p1 < p2 < p4 < 1.0
    print("PASS: Theorem 1(a-d) identities & monotonicities verified across dense grids.")

    # 1B. Exact initial-slope derivatives vs finite differences
    Tc_0, n_0, B_0 = 90.0, 20.65, 0.01
    eps = 1e-6
    dFdp_ana = (3.0 + (ALPHA_P * abs(K_RHO) - 1.0) / (ALPHA_P + 1.0)) / (2.0 * Tc_0)
    dFdp_fd = -(F_dp(eps, Tc_0) - 1.0) / eps
    dFD_lg_ana = dFdp_ana + (ALPHA_P * (1.0 - K_RHO) / ((ALPHA_P + 1.0) * Tc_0 * n_0)) * abs(math.log(c_creep(B_0)))
    dFD_lg_fd = -(F_D(eps, Tc_0, B_0, n_0, "large") - 1.0) / eps
    dFD_dl_ana = (3.0 + abs(K_RHO)) / (2.0 * Tc_0) + ((1.0 + abs(K_RHO)) / (Tc_0 * n_0)) * abs(math.log(c_creep(B_0)))
    dFD_dl_fd = -(F_D(eps, Tc_0, B_0, n_0, "dirty_large") - 1.0) / eps
    assert abs(dFdp_ana - dFdp_fd) / dFdp_ana < 1e-6
    assert abs(dFD_lg_ana - dFD_lg_fd) / dFD_lg_ana < 1e-6
    assert abs(dFD_dl_ana - dFD_dl_fd) / dFD_dl_ana < 1e-6
    print(f"PASS: Initial slopes verified (rel err < 1e-6): "
          f"|dF_dp/dD|={dFdp_ana:.5f}, |dF_D^lg/dD|={dFD_lg_ana:.5f}, |dF_D^dl/dD|={dFD_dl_ana:.5f} K^-1")

    # 1C. Linear n(D) breakdown disorder D_break and pole D_pole
    print("\nLinear n(D) breakdown disorder D_break (where r_n^lin crosses below r_n^large):")
    for key in ["SP_SCS09_S", "SP_SCS13_S", "SuN_HCN_S"]:
        p = SAMPLES_EISTERER[key]
        D_pole = p["n_p"] / p["dn"]
        D_break = brentq(lambda D: (1.0 - p["dn"] * D / p["n_p"]) - r_n_large(D, p["Tc_p"]),
                         1.0, D_pole * 0.99)
        # Verify ordering holds strictly below D_break and fails above D_break
        assert F_D(D_break - 0.5, p["Tc_p"], 15.0, p["n_p"], "large") < F_D(D_break - 0.5, p["Tc_p"], 15.0, p["n_p"], "linear", dn=p["dn"])
        assert F_D(D_break + 0.5, p["Tc_p"], 15.0, p["n_p"], "linear", dn=p["dn"]) < F_D(D_break + 0.5, p["Tc_p"], 15.0, p["n_p"], "large")
        print(f"  {key:12s}: D_break = {D_break:5.2f} K, D_pole = {D_pole:5.2f} K "
              f"(dn/n_p = {p['dn']/p['n_p']:.4f} K^-1)")

    # 1D. Disorder-to-margin table D_lim(m) at B = 15 T (T -> 0 basis)
    print("\nDisorder-to-margin bounds D_lim(m) at B = 15 T (T -> 0, [K]):")
    configs = [
        ("Zero pinning gain (eta=1.00)",   1.00, 92.6, 17.3, 0.85),
        ("Small-defect / P (eta=1.85)",    1.85, 92.6, 17.3, 0.85),
        ("APC fast-n SP SCS13 (eta=2.75)", 2.75, 89.5, 22.0, 1.17),
        ("Plain fast-n SP SCS09 (eta=2.85)", 2.85, 92.6, 17.3, 0.85),
        ("Plain fast-n SuN HCN (eta=3.25)",  3.25, 93.2, 15.5, 0.71),
    ]
    for m in [1.0, 0.8, 0.7, 0.5]:
        print(f"  m = {m:.2f}:")
        for label, eta, Tc_p, n_p, dn in configs:
            y = m / eta
            D_dl = solve_D_lim(y, Tc_p, 15.0, n_p, "dirty_large")
            D_lg = solve_D_lim(y, Tc_p, 15.0, n_p, "large")
            D_ln = solve_D_lim(y, Tc_p, 15.0, n_p, "linear", dn=dn)
            D_sm = solve_D_lim(y, Tc_p, 15.0, n_p, "small")
            if y < 1.0:
                assert D_dl < D_lg < D_sm
                assert D_lg <= D_ln <= D_sm
            print(f"    {label:33s}: dirty_lg={D_dl:5.2f} | [large={D_lg:5.2f}, small={D_sm:5.2f}] | lin={D_ln:5.2f} K")

    # 1E. Fixed absolute current comparison (I_op = 41.0 A: SuN HCN m=1.0 vs SP SCS13 APC m=41/87.9)
    m_apc_abs = 41.0 / 87.9
    D_apc_lg = solve_D_lim(m_apc_abs / 2.75, 89.5, 15.0, 22.0, "large")
    D_apc_ln = solve_D_lim(m_apc_abs / 2.75, 89.5, 15.0, 22.0, "linear", dn=1.17)
    D_apc_sm = solve_D_lim(m_apc_abs / 2.75, 89.5, 15.0, 22.0, "small")
    D_sun_lg = solve_D_lim(1.0 / 3.25, 93.2, 15.0, 15.5, "large")
    D_sun_sm = solve_D_lim(1.0 / 3.25, 93.2, 15.0, 15.5, "small")
    assert D_apc_lg > D_sun_lg and D_apc_sm > D_sun_sm
    print(f"\nFixed absolute I_op = 41.0 A (15 T): "
          f"SuN HCN (m=1.00) D_lim=[{D_sun_lg:.2f}, {D_sun_sm:.2f}] K vs "
          f"SP SCS13 APC (m={m_apc_abs:.3f}) D_lim=[{D_apc_lg:.2f}, {D_apc_sm:.2f}] K (lin={D_apc_ln:.2f} K)")

    # 1F. Magnetic-field sensitivity (B = 5, 12, 15, 20 T) for SP SCS13 (eta=2.75)
    print("\nMagnetic-field sensitivity for SP SCS13 (eta=2.75, T -> 0):")
    for B_val in [5.0, 12.0, 15.0, 20.0]:
        dl1 = solve_D_lim(1.0 / 2.75, 89.5, B_val, 22.0, "large")
        ds1 = solve_D_lim(1.0 / 2.75, 89.5, B_val, 22.0, "small")
        dl7 = solve_D_lim(0.7 / 2.75, 89.5, B_val, 22.0, "large")
        ds7 = solve_D_lim(0.7 / 2.75, 89.5, B_val, 22.0, "small")
        print(f"  B={B_val:4.1f} T (ln c={math.log(c_creep(B_val)):7.3f}): "
              f"m=1.0 [{dl1:5.2f}, {ds1:5.2f}] K | m=0.7 [{dl7:5.2f}, {ds7:5.2f}] K")

    # 1G. Finite-T and uniaxial stress coupling (Emhofer 2013 + Barth 2015)
    print("\nFinite-T & stress (600 MPa, b_a=-2.0 K/GPa) for SP SCS13 (eta=2.75, 15 T, m=0.7):")
    D_ref_lg = solve_D_lim(0.7 / 2.75, 89.5, 15.0, 22.0, "large")
    for T_val in [4.2, 20.0, 30.0, 40.0, 50.0]:
        dl_a1_0 = solve_D_lim(0.7 / 2.75, 89.5, 15.0, 22.0, "large", T=T_val, a=1.0)
        dl_a1_s = solve_D_lim(0.7 / 2.75, 89.5, 15.0, 22.0, "large", T=T_val, a=1.0, b_stress=-2.0, sigma_GPa=0.6)
        dl_a2_0 = solve_D_lim(0.7 / 2.75, 89.5, 15.0, 22.0, "large", T=T_val, a=2.0)
        ds_a2_0 = solve_D_lim(0.7 / 2.75, 89.5, 15.0, 22.0, "small", T=T_val, a=2.0)
        ds_a1_0 = solve_D_lim(0.7 / 2.75, 89.5, 15.0, 22.0, "small", T=T_val, a=1.0)
        assert dl_a1_s < dl_a1_0 < dl_a2_0 < D_ref_lg
        print(f"  T={T_val:4.1f} K: lg(a=1,600MPa)={dl_a1_s:5.2f} ({(dl_a1_s/D_ref_lg-1)*100:+5.1f}%), "
              f"lg(a=1,0)={dl_a1_0:5.2f}, lg(a=2,0)={dl_a2_0:5.2f} | sm(a=1)={ds_a1_0:5.2f}, sm(a=2)={ds_a2_0:5.2f} K")

    # Reversible Emhofer stress ratio Ic(600 MPa)/Ic(0) at Tc_p=92.6 K
    print("\nReversible a-axis stress factor (sigma=600 MPa, b_a=-2.0 K/GPa, Tc_p=92.6 K):")
    for T_val in [4.2, 20.0, 40.0, 77.0]:
        for D_val in [0.0, 10.0]:
            r_sig = (psi_T(D_val, 92.6, T=T_val, a=1.0, b_stress=-2.0, sigma_GPa=0.6)
                     / psi_T(D_val, 92.6, T=T_val, a=1.0)) ** 1.5
            print(f"  T={T_val:4.1f} K, D={D_val:4.1f} K: Ic(600 MPa)/Ic(0) = {r_sig:.4f} ({(r_sig-1)*100:+6.2f}%)")

    # 1H. Empirical K_rho sensitivity (+/- 20% around -16.5) for SP SCS13 (m=0.7, 15 T)
    print("\nEmpirical K_rho sensitivity (+/-20%) for SP SCS13 (eta=2.75, 15 T, m=0.7):")
    for Kr in [-13.2, -16.5, -19.8]:
        dl = solve_D_lim(0.7 / 2.75, 89.5, 15.0, 22.0, "large", K_rho=Kr)
        ln = solve_D_lim(0.7 / 2.75, 89.5, 15.0, 22.0, "linear", dn=1.17, K_rho=Kr)
        ds = solve_D_lim(0.7 / 2.75, 89.5, 15.0, 22.0, "small", K_rho=Kr)
        print(f"  K_rho={Kr:6.1f}: D_large={dl:5.2f} K, D_lin={ln:5.2f} K, D_small={ds:5.2f} K")


# =============================================================================
# SECTION 2: Theorem 2 — Cold vs Periodic Warm-Up Cycling & Critical R_crit
# =============================================================================
def run_section_2():
    print("\n" + "=" * 78)
    print("SECTION 2: THEOREM 2 — WARM-UP CYCLING BOUNDS & CRITICAL THRESHOLD R_crit")
    print("=" * 78)

    # 2A. Verify closed-form formula, two-sided envelope, and iff R_crit theorem on 1000 random cases
    rng = np.random.default_rng(2026)
    max_err = 0.0
    for _ in range(1000):
        D_c = rng.uniform(1.5, 15.0)
        D_a = rng.uniform(0.2, D_c)
        k_c = rng.uniform(5.0, 40.0)
        R = rng.uniform(0.05, 0.85)
        dPhi = rng.uniform(0.01, 1.2) * (D_c / k_c)
        sim = simulate_sawtooth(D_c, D_a, k_c, R, dPhi)
        cf = closed_form_cyc(D_c, D_a, k_c, R, dPhi)
        max_err = max(max_err, abs(sim - cf))
        if k_c * dPhi <= D_a:
            lo = (D_a / k_c - R * dPhi) / (1.0 - R)
            hi = (D_a / k_c - (R**2) * dPhi) / (1.0 - R)
            assert lo - 1e-12 <= sim <= hi + 1e-12
        # Verify iff R_crit theorem
        R_crit = 1.0 - D_a / D_c
        Phi_cold = D_c / k_c
        if R <= R_crit + 1e-12 and dPhi < Phi_cold:
            assert sim <= Phi_cold + 1e-11
        if R > R_crit and dPhi < (1.0 - R_crit / R) * Phi_cold and k_c * dPhi <= D_a:
            assert sim >= Phi_cold - 1e-11
    assert max_err < 1e-12
    print(f"PASS: 1000 random sawtooth trials verified (max |sim - exact| = {max_err:.2e}), "
          "two-sided envelope and iff R_crit theorem PASSED.")

    # 2B. Cold-referenced recovery fractions R(T_a)
    gamma_fischer = 1.60             # Fischer 2025 (abstract)
    gamma_iliffe = 5.5 / 3.0         # Iliffe 2021 (full text): 1.8333
    f_150 = 0.25                     # Unterrainer 2022 (full text): ~25% at 150 C
    f_400 = 0.60                     # Unterrainer 2022 (full text): ~60% at 400 C

    def R_of(gamma, f_above):
        return 1.0 - (1.0 / gamma) * (1.0 - f_above)

    R_f = dict(RT=R_of(gamma_fischer, 0.0), T150=R_of(gamma_fischer, f_150), T400=R_of(gamma_fischer, f_400))
    R_i = dict(RT=R_of(gamma_iliffe, 0.0),  T150=R_of(gamma_iliffe, f_150),  T400=R_of(gamma_iliffe, f_400))
    print(f"\nCold-referenced recovery fractions R(T_a):")
    print(f"  Fischer 2025 (abstract, gamma=1.60) + Unterrainer 2022: "
          f"RT={R_f['RT']*100:.2f}%, 150C={R_f['T150']*100:.2f}%, 400C={R_f['T400']*100:.2f}%")
    print(f"  Iliffe 2021 (full-text, gamma=1.833) + Unterrainer 2022: "
          f"RT={R_i['RT']*100:.2f}%, 150C={R_i['T150']*100:.2f}%, 400C={R_i['T400']*100:.2f}%")

    # 2C. Critical recovery threshold R_crit & frequent-cycle gain G_max (kappa_pin = 0.85)
    kappa_pin = 0.85  # Unterrainer 2022 Fig. 4 & Sec. 4
    print(f"\nCritical recovery threshold R_crit and frequent-cycle gain G_max (kappa_pin={kappa_pin}, 15 T):")
    print("  [Reported for linear n(D), and parameter-free large / small envelopes]")
    cases = [
        ("Low-gain APC (eta=1.25)", 1.25, 89.5, 22.0, 1.17),
        ("Small-def / P (eta=1.85)", 1.85, 92.6, 17.3, 0.85),
        ("APC fast-n (eta=2.75)",    2.75, 89.5, 22.0, 1.17),
        ("Plain fast-n (eta=3.25)",  3.25, 93.2, 15.5, 0.71),
    ]
    for m in [1.0, 0.8, 0.7, 0.5]:
        print(f"  m = {m:.2f}:")
        for label, eta, Tc_p, n_p, dn in cases:
            Dc_ln = solve_D_lim(m / eta, Tc_p, 15.0, n_p, "linear", dn=dn)
            Da_ln = solve_D_lim(m / (kappa_pin * eta), Tc_p, 15.0, n_p, "linear", dn=dn)
            Dc_lg = solve_D_lim(m / eta, Tc_p, 15.0, n_p, "large")
            Da_lg = solve_D_lim(m / (kappa_pin * eta), Tc_p, 15.0, n_p, "large")
            Dc_sm = solve_D_lim(m / eta, Tc_p, 15.0, n_p, "small")
            Da_sm = solve_D_lim(m / (kappa_pin * eta), Tc_p, 15.0, n_p, "small")
            Rc_ln = 1.0 - Da_ln / Dc_ln
            Rc_lg = 1.0 - Da_lg / Dc_lg
            Rc_sm = 1.0 - Da_sm / Dc_sm
            # Frequent-cycle gains with Fischer (lower R) and Iliffe (higher R)
            g_RT_f, g_150_f, g_400_f = [(1.0 - Rc_ln) / (1.0 - R_f[k]) for k in ["RT", "T150", "T400"]]
            g_RT_i, g_150_i, g_400_i = [(1.0 - Rc_ln) / (1.0 - R_i[k]) for k in ["RT", "T150", "T400"]]
            # Assert the key negative-gain case: m=1.0, eta=1.25 hurts at BOTH RT and 150C!
            if m == 1.0 and eta == 1.25:
                assert Rc_ln > R_i["T150"] and g_RT_i < 1.0 and g_150_i < 1.0
            print(f"    {label:25s}: D_cold={Dc_ln:5.2f}->{Da_ln:5.2f} K | "
                  f"R_crit={Rc_ln*100:5.1f}% (lg:{Rc_lg*100:4.1f}%, sm:{Rc_sm*100:4.1f}%) | "
                  f"G_max[F->I] RT={g_RT_f:.2f}-{g_RT_i:.2f}x, "
                  f"150C={g_150_f:.2f}-{g_150_i:.2f}x, 400C={g_400_f:.2f}-{g_400_i:.2f}x")

    # Also print ideal kappa_pin = 1.00 ceiling (no pinning loss upon RT warm-up)
    print(f"  Ideal kappa_pin=1.00 ceiling (G_max = 1/(1-R)): "
          f"RT={1/(1-R_f['RT']):.2f}-{1/(1-R_i['RT']):.2f}x, "
          f"150C={1/(1-R_f['T150']):.2f}-{1/(1-R_i['T150']):.2f}x, "
          f"400C={1/(1-R_f['T400']):.2f}-{1/(1-R_i['T400']):.2f}x")

    # 2D. Finite cycle-spacing example: SP SCS13 APC (m=0.7, eta=2.75, kappa_pin=0.85, linear D_lim)
    Dc = solve_D_lim(0.7 / 2.75, 89.5, 15.0, 22.0, "linear", dn=1.17)
    Da = solve_D_lim(0.7 / (0.85 * 2.75), 89.5, 15.0, 22.0, "linear", dn=1.17)
    Rc = 1.0 - Da / Dc
    print(f"\nFinite-spacing cycling gains G(dPhi/Phi_cold) for SP SCS13 APC (m=0.7, R_crit={Rc*100:.2f}%):")
    for tag, R_val in [("RT (37.5%, F)", R_f["RT"]), ("RT (45.5%, I)", R_i["RT"]),
                       ("150C (53.1%, F)", R_f["T150"]), ("150C (59.1%, I)", R_i["T150"]),
                       ("400C (75.0%, F)", R_f["T400"]), ("400C (78.2%, I)", R_i["T400"])]:
        dPhi_safe = 1.0 - Rc / R_val
        g_single = 1.0 + R_val - Rc
        g_050 = closed_form_cyc(Dc, Da, 1.0, R_val, 0.50 * Dc) / Dc
        g_025 = closed_form_cyc(Dc, Da, 1.0, R_val, 0.25 * Dc) / Dc
        g_005 = closed_form_cyc(Dc, Da, 1.0, R_val, 0.05 * Dc) / Dc
        g_inf = (1.0 - Rc) / (1.0 - R_val)
        print(f"  {tag:16s}: dPhi_safe/Phi_c={dPhi_safe:.3f} | "
              f"1-warmup={g_single:.2f}x | dPhi/Phi_c=0.50:{g_050:.2f}x, "
              f"0.25:{g_025:.2f}x, 0.05:{g_005:.2f}x | limit(0+)={g_inf:.2f}x")


# =============================================================================
# SECTION 3: Fusion-Spectrum Fluence-Limit Bounds across 4 Environments
# =============================================================================
def run_section_3():
    print("\n" + "=" * 78)
    print("SECTION 3: FUSION-SPECTRUM FLUENCE-LIMIT & LIFETIME BOUNDS")
    print("=" * 78)

    # Published empirical transfer parameters
    k_TRIGA_RT_lo, k_TRIGA_RT_nom, k_TRIGA_RT_hi = 2.70, 2.85, 3.00  # K / (1e22 n_f/m^2)
    gamma_lo, gamma_hi = 1.60, 5.5 / 3.0                              # [Fischer 2025 abs, Iliffe 2021 FT]
    S_ARC = (0.52 / 1.6e23) / (0.02 / 4.0e22)                         # Torsello 2022 Table III same-code PHITS
    assert abs(S_ARC - 6.50) < 1e-12
    S_14_lo = (6e-9 / 2.6e16 * 1e22 * 1e3) / 1.27                     # Adams 2026 / Adams 2023 = 2.308 / 1.27
    S_14_hi = (6e-7 / 1.2e18 * 1e22 * 1e3) / 1.10                     # Pinto 2024 / Iliffe 2021 = 5.000 / 1.10

    # ARC fluxes & PHITS damage rates (Torsello 2022 Table II-III & Ledda 2024)
    phi_dot_ARC_fast_FPY = 5.1e14 * SEC_PER_FPY / 1e22                # 1.6094 x 1e22 n_f/m^2 per FPY
    dpa_TRIGA_PHITS_per_1e22 = 0.02 / 4.0 * 1e3                       # 5.0 mdpa_PHITS / (1e22 n_f/m^2)
    c_RT_PHITS_lo = k_TRIGA_RT_lo / dpa_TRIGA_PHITS_per_1e22          # 0.54 K / mdpa_PHITS
    c_RT_PHITS_nom = k_TRIGA_RT_nom / dpa_TRIGA_PHITS_per_1e22        # 0.57 K / mdpa_PHITS
    c_RT_PHITS_hi = k_TRIGA_RT_hi / dpa_TRIGA_PHITS_per_1e22          # 0.60 K / mdpa_PHITS

    # Ledda (2024) PHITS JENDL-4.0 damage rates [mdpa_PHITS / FPY]
    ledda_unsh_JENDL_FPY = 98.6       # 0.986 dpa / 10 FPY
    ledda_unsh_mean_FPY  = 95.0       # 0.95 +/- 0.04 dpa / 10 FPY
    ledda_sh50_JENDL_FPY = 0.311      # 3.11 mdpa / 10 FPY (50 cm ZrH2)
    shield_dpa_factor = ledda_unsh_JENDL_FPY / ledda_sh50_JENDL_FPY
    shield_flux_factor = 1.127e13 / 3.911e10
    assert abs(shield_dpa_factor - 317.04) < 0.2
    assert abs(shield_flux_factor - 288.16) < 0.2

    print(f"Spectral hardening ratios: S_ARC/TRIGA = {S_ARC:.2f}x (same-code PHITS), "
          f"S_14MeV/TRIGA = [{S_14_lo:.2f}, {S_14_hi:.2f}]x")
    print(f"ARC fast flux (>0.1 MeV, Torsello 2022 Table II): {phi_dot_ARC_fast_FPY:.4f} x10^22 n_f/m^2 per FPY")
    print(f"Same-code PHITS RT disorder calibration: c_RT^PHITS = [{c_RT_PHITS_lo:.2f}, {c_RT_PHITS_hi:.2f}] K/mdpa_PHITS "
          f"(nom {c_RT_PHITS_nom:.2f})")
    print(f"Ledda 2024 50 cm ZrH2 abatement: flux {shield_flux_factor:.1f}x, damage {shield_dpa_factor:.1f}x "
          f"(0.311 mdpa_PHITS/FPY)")
    print(f"Combined cold+spectral collapse factor S_ARC * gamma_cold: "
          f"[{S_ARC*gamma_lo:.2f}, {S_ARC*gamma_hi:.2f}]x (full-text-only: {S_ARC*gamma_hi:.2f}x)")

    tapes = [
        ("Zero pinning gain (eta=1.00)",   1.00, 92.6, 17.3, 0.85),
        ("Small-defect / P (eta=1.85)",    1.85, 92.6, 17.3, 0.85),
        ("APC fast-n SP SCS13 (eta=2.75)", 2.75, 89.5, 22.0, 1.17),
        ("Plain fast-n SuN HCN (eta=3.25)", 3.25, 93.2, 15.5, 0.71),
    ]

    print("\n--- TABLE 3A: FLUENCE LIMITS [10^22 n_f/m^2] (FULL LITERATURE: gamma in [1.60, 1.833]) ---")
    for label, eta, Tc_p, n_p, dn in tapes:
        print(f"\n  {label}:")
        for m in [1.0, 0.7, 0.5]:
            Dl = solve_D_lim(m / eta, Tc_p, 15.0, n_p, "large")
            Dm = solve_D_lim(m / eta, Tc_p, 15.0, n_p, "linear", dn=dn)
            Ds = solve_D_lim(m / eta, Tc_p, 15.0, n_p, "small")
            # TRIGA RT (ex-situ)
            phi_triga_rt_lo = Dl / k_TRIGA_RT_hi
            phi_triga_rt_nom = Dm / k_TRIGA_RT_nom
            phi_triga_rt_hi = Ds / k_TRIGA_RT_lo
            # TRIGA cold (full-text-only uses gamma_hi = 5.5/3.0)
            phi_triga_c_lo = Dl / (gamma_hi * k_TRIGA_RT_hi)
            phi_triga_c_hi = Ds / (gamma_lo * k_TRIGA_RT_lo)
            phi_triga_c_hi_FT = Ds / (gamma_hi * k_TRIGA_RT_lo)
            # 14 MeV cold
            phi_14_c_lo = Dl / (S_14_hi * gamma_hi * k_TRIGA_RT_hi)
            phi_14_c_hi = Ds / (S_14_lo * gamma_lo * k_TRIGA_RT_lo)
            phi_14_c_hi_FT = Ds / (S_14_lo * gamma_hi * k_TRIGA_RT_lo)
            # ARC unshielded cold (full literature vs full-text-only)
            phi_arc_c_lo = Dl / (S_ARC * gamma_hi * k_TRIGA_RT_hi)
            phi_arc_c_nom = Dm / (S_ARC * gamma_lo * k_TRIGA_RT_nom)
            phi_arc_c_nom_FT = Dm / (S_ARC * gamma_hi * k_TRIGA_RT_nom)
            phi_arc_c_hi = Ds / (S_ARC * gamma_lo * k_TRIGA_RT_lo)
            phi_arc_c_hi_FT = Ds / (S_ARC * gamma_hi * k_TRIGA_RT_lo)
            # Verify full-text-only brackets are strict subsets of full-literature brackets
            assert phi_triga_c_lo <= phi_triga_c_hi_FT <= phi_triga_c_hi + 1e-12
            assert phi_14_c_lo <= phi_14_c_hi_FT <= phi_14_c_hi + 1e-12
            assert phi_arc_c_lo <= phi_arc_c_hi_FT <= phi_arc_c_hi + 1e-12
            # Lifetime in unshielded ARC [FPY] (Torsello flux)
            fpy_unsh_lo = phi_arc_c_lo / phi_dot_ARC_fast_FPY
            fpy_unsh_hi = phi_arc_c_hi / phi_dot_ARC_fast_FPY
            fpy_unsh_hi_FT = phi_arc_c_hi_FT / phi_dot_ARC_fast_FPY
            # Lifetime in ARC + 50 cm ZrH2 [FPY] (Ledda 0.311 mdpa_PHITS/FPY, dpa-scaled chi_pd=1)
            fpy_sh_lo = Dl / (ledda_sh50_JENDL_FPY * gamma_hi * c_RT_PHITS_hi)
            fpy_sh_nom = Dm / (ledda_sh50_JENDL_FPY * gamma_lo * c_RT_PHITS_nom)
            fpy_sh_nom_FT = Dm / (ledda_sh50_JENDL_FPY * gamma_hi * c_RT_PHITS_nom)
            fpy_sh_hi = Ds / (ledda_sh50_JENDL_FPY * gamma_lo * c_RT_PHITS_lo)
            fpy_sh_hi_FT = Ds / (ledda_sh50_JENDL_FPY * gamma_hi * c_RT_PHITS_lo)
            print(f"    m={m:.1f}: TRIGA_RT=[{phi_triga_rt_lo:4.2f},{phi_triga_rt_hi:5.2f}](nom {phi_triga_rt_nom:4.2f}) | "
                  f"TRIGA_c=[{phi_triga_c_lo:4.2f},{phi_triga_c_hi:4.2f}](FT_hi={phi_triga_c_hi_FT:4.2f}) | "
                  f"14MeV_c=[{phi_14_c_lo:4.2f},{phi_14_c_hi:4.2f}](FT_hi={phi_14_c_hi_FT:4.2f})")
            print(f"           ARC_c=[{phi_arc_c_lo:4.2f},{phi_arc_c_hi:4.2f}](nom={phi_arc_c_nom:4.2f}, FT_hi={phi_arc_c_hi_FT:4.2f}, FT_nom={phi_arc_c_nom_FT:4.2f}) | "
                  f"Unsh={fpy_unsh_lo:4.2f}-{fpy_unsh_hi:4.2f}(FT_hi={fpy_unsh_hi_FT:4.2f}) FPY | "
                  f"ZrH2={fpy_sh_lo:5.1f}-{fpy_sh_hi:5.1f}(FT_hi={fpy_sh_hi_FT:5.1f}, nom={fpy_sh_nom:5.1f}, FT_nom={fpy_sh_nom_FT:5.1f}) FPY")

    # TABLE 3B: Effect of frequent warm-up cycling in unshielded ARC (SP SCS13 APC, m=0.7)
    print("\n--- TABLE 3B: UNSHIELDED ARC WITH WARM-UP CYCLING (SP SCS13 APC, m=0.7, eta=2.75) ---")
    # Cold uninterrupted vs frequent RT, 150C, 400C (kappa_pin = 0.85, and 1.00 upper for RT)
    Tc_p, n_p, dn, eta = 89.5, 22.0, 1.17, 2.75
    Dl_c = solve_D_lim(0.7 / eta, Tc_p, 15.0, n_p, "large")
    Dm_c = solve_D_lim(0.7 / eta, Tc_p, 15.0, n_p, "linear", dn=dn)
    Ds_c = solve_D_lim(0.7 / eta, Tc_p, 15.0, n_p, "small")
    Dl_a = solve_D_lim(0.7 / (0.85 * eta), Tc_p, 15.0, n_p, "large")
    Dm_a = solve_D_lim(0.7 / (0.85 * eta), Tc_p, 15.0, n_p, "linear", dn=dn)
    Ds_a = solve_D_lim(0.7 / (0.85 * eta), Tc_p, 15.0, n_p, "small")
    print(f"  SP SCS13 (m=0.7) D_cold=[{Dl_c:.2f}, {Ds_c:.2f}] (lin={Dm_c:.2f}) K -> "
          f"D_ann(kpin=0.85)=[{Dl_a:.2f}, {Ds_a:.2f}] (lin={Dm_a:.2f}) K")

    for regime, f_above, kpin_hi in [
        ("Cold uninterrupted",       None, 1.00),
        ("Frequent RT (kpin=0.85)",  0.00, 0.85),
        ("Frequent RT (kpin=1.00)",  0.00, 1.00),
        ("Frequent 150 C (Ar/vac)",  0.25, 0.85),
        ("Frequent 400 C (O2)",      0.60, 0.85),
    ]:
        if f_above is None:
            lo = Dl_c / (S_ARC * gamma_hi * k_TRIGA_RT_hi)
            nom = Dm_c / (S_ARC * gamma_lo * k_TRIGA_RT_nom)
            hi = Ds_c / (S_ARC * gamma_lo * k_TRIGA_RT_lo)
            hi_FT = Ds_c / (S_ARC * gamma_hi * k_TRIGA_RT_lo)
        else:
            # Exact cancellation: (1 - R(T_a)) * k_cold = (1 - f_above) * k_RT !
            Dl_use = Dl_c if kpin_hi == 1.00 else Dl_a
            Dm_use = Dm_c if kpin_hi == 1.00 else Dm_a
            Ds_use = Ds_c if kpin_hi == 1.00 else Ds_a
            lo = Dl_use / (S_ARC * (1.0 - f_above) * k_TRIGA_RT_hi)
            nom = Dm_use / (S_ARC * (1.0 - f_above) * k_TRIGA_RT_nom)
            hi = Ds_use / (S_ARC * (1.0 - f_above) * k_TRIGA_RT_lo)
            hi_FT = hi
        print(f"  {regime:26s}: Phi_lim = [{lo:4.2f}, {hi:4.2f}] x10^22 n_f/m^2 (nom={nom:4.2f}, FT_hi={hi_FT:4.2f}) | "
              f"Life = [{lo/phi_dot_ARC_fast_FPY:4.2f}, {hi/phi_dot_ARC_fast_FPY:4.2f}] FPY")

    # Verify Ledda 2024 unshielded 3D VIPER comparison (0.95 dpa / 10 FPY vs Torsello 0.52 dpa / 10 FPY)
    ledda_ratio = ledda_unsh_mean_FPY / 52.0
    fpy_ledda_unsh_lo = Dl_c / (ledda_unsh_mean_FPY * gamma_hi * c_RT_PHITS_hi)
    fpy_ledda_unsh_hi = Ds_c / (ledda_unsh_mean_FPY * gamma_lo * c_RT_PHITS_lo)
    print(f"\nLedda 2024 3D unshielded ARC cross-check ({ledda_ratio:.2f}x higher dpa/FPY than Torsello 2022):")
    print(f"  SP SCS13 (m=0.7) cold uninterrupted life = [{fpy_ledda_unsh_lo:.3f}, {fpy_ledda_unsh_hi:.3f}] FPY "
          f"([{fpy_ledda_unsh_lo*365.25:.0f}, {fpy_ledda_unsh_hi*365.25:.0f}] full-power days)")

    # Thermalization / point-defect sensitivity for ARC + 50 cm ZrH2 (Ledda 2024 + Unterrainer 2024)
    print("\nThermalization / point-defect sensitivity for ARC + 50 cm ZrH2 (chi_pd in [3, 12], eta->1.95):")
    Dl_u = solve_D_lim(0.7 / 1.95, 92.6, 15.0, 17.3, "large")
    Dm_u = solve_D_lim(0.7 / 1.95, 92.6, 15.0, 17.3, "linear", dn=0.85)
    Ds_u = solve_D_lim(0.7 / 1.95, 92.6, 15.0, 17.3, "small")
    fpy_th_worst = Dl_u / (12.0 * ledda_sh50_JENDL_FPY * gamma_hi * c_RT_PHITS_hi)
    fpy_th_mid   = Dm_u / (6.0 * ledda_sh50_JENDL_FPY * gamma_lo * c_RT_PHITS_nom)
    fpy_th_mild  = Ds_u / (3.0 * ledda_sh50_JENDL_FPY * gamma_lo * c_RT_PHITS_lo)
    print(f"  D_lim(eta=1.95, m=0.7) = [{Dl_u:.2f}, {Ds_u:.2f}] K (lin={Dm_u:.2f} K) -> "
          f"ZrH2 thermalized life = [{fpy_th_worst:.2f}, {fpy_th_mild:.2f}] FPY (mid chi_pd=6: {fpy_th_mid:.2f} FPY)")


# =============================================================================
# SECTION 4: Quantitative Consistency / Impossibility Audit of Adams (2026)
# =============================================================================
def run_section_4():
    print("\n" + "=" * 78)
    print("SECTION 4: QUANTITATIVE CONSISTENCY / IMPOSSIBILITY AUDIT OF ADAMS (2026)")
    print("=" * 78)

    # Bridge & irradiation parameters (Adams 2026 Sec. 2-4)
    L_br, w_br, h_br = 4.0e-3, 20.0e-6, 2.0e-6     # m
    V_br = L_br * w_br * h_br                       # 1.60e-13 m^3
    A_br_cm2 = (L_br * 1e2) * (w_br * 1e2)          # 8.00e-4 cm^2
    Phi_1 = 2.60e12                                 # n/cm^2
    dpa_1 = 6.0e-9                                  # dpa (FISPACT-II)
    mdpa_1 = dpa_1 * 1e3                            # 6.0e-6 mdpa
    p_pka = 6.0e-5                                  # PKA / neutron in 2 um REBCO
    n_at = 7.416e28                                 # atoms / m^3 (Iliffe 2021)

    N_n = Phi_1 * A_br_cm2
    N_pka = N_n * p_pka
    n_pka = N_pka / V_br
    disp_per_pka = (dpa_1 * n_at) / n_pka

    # Sample 1 & Sample 2 rates
    Ic0_1, dIc_1, n0_1, dn_tot_1 = 6.46, 0.08, 20.65, -0.10
    slope_fit_1 = 0.03 / 1e12                       # A / (n/cm^2)
    frac_1 = dIc_1 / Ic0_1                          # 1.2384%
    rate_1_cum = frac_1 / mdpa_1                    # 2064.0 /mdpa
    rate_1_fit = (slope_fit_1 * Phi_1 / Ic0_1) / mdpa_1  # 2012.4 /mdpa

    Ic0_2, dIc_2, Phi_2 = 4.21, 0.03, 2.80e11
    mdpa_2 = mdpa_1 * (Phi_2 / Phi_1)               # 6.462e-7 mdpa
    frac_2 = dIc_2 / Ic0_2                          # 0.7126%
    rate_2 = frac_2 / mdpa_2                        # 11028.2 /mdpa
    ratio_s2_s1 = rate_2 / rate_1_cum

    print(f"Bridge: V={V_br:.2e} m^3, A={A_br_cm2:.2e} cm^2, N_n={N_n:.3e}, "
          f"N_PKA={N_pka:.3e}, n_PKA={n_pka:.3e} m^-3, disp/PKA={disp_per_pka:.1f}")
    print(f"Sample 1: dIc/Ic0=-{frac_1*100:.3f}% at {mdpa_1:.2e} mdpa -> "
          f"rate={rate_1_cum:.1f} /mdpa (linear fit: {rate_1_fit:.1f} /mdpa)")
    print(f"Sample 2: dIc/Ic0=-{frac_2*100:.3f}% at {mdpa_2:.2e} mdpa -> "
          f"rate={rate_2:.1f} /mdpa ({ratio_s2_s1:.2f}x steeper than Sample 1)")

    # 4A. Internal dV/dt vs dIc/dPhi consistency check (Fig. 2a vs Fig. 2b)
    # Exact power-law derivative: dV/dt = V * [ -n*(1/Ic)*(dIc/dPhi) + ln(I/Ic)*(dn/dPhi) ] * phi
    dn_dPhi = dn_tot_1 / Phi_1                      # per (n/cm^2)
    phi_2a = 5.5e7 * 60.0                           # n/cm^2/min
    phi_2b = 7.3e7 * 60.0                           # n/cm^2/min
    V_2a_plot, V_2b_text, V_2b_plot = 19000.0, 30000.0, 29500.0  # nV
    V_2a_scaled = V_2b_text * ((7.50 / 7.65) ** n0_1)

    def pred_dVdt(V_nV, I_bias, phi_min):
        t_Ic = n0_1 * (slope_fit_1 / Ic0_1) * phi_min
        t_n = math.log(I_bias / Ic0_1) * dn_dPhi * phi_min
        return V_nV * t_Ic, V_nV * t_n, V_nV * (t_Ic + t_n)

    ic2a, n2a, tot2a = pred_dVdt(V_2a_plot, 7.50, phi_2a)
    ic2a_s, n2a_s, tot2a_s = pred_dVdt(V_2a_scaled, 7.50, phi_2a)
    ic2b, n2b, tot2b = pred_dVdt(V_2b_text, 7.65, phi_2b)
    ic2b_p, n2b_p, tot2b_p = pred_dVdt(V_2b_plot, 7.65, phi_2b)

    obs_net_2a = 7.8 - 0.2                          # 7.6 nV/min
    obs_net_2b = 10.0 - 6.0                         # 4.0 nV/min
    expected_ratio_pow = ((7.65 / 7.50) ** n0_1) * (7.3 / 5.5)
    expected_ratio_plot = (V_2b_text / V_2a_plot) * (7.3 / 5.5)
    obs_ratio = obs_net_2b / obs_net_2a
    decel_factor_pow = expected_ratio_pow / obs_ratio
    decel_factor_plot = expected_ratio_plot / obs_ratio

    print("\n4A. Internal voltage-drift scaling check (Fig. 2a vs Fig. 2b):")
    print(f"  Fig. 2a (7.50 A, 5.5e7): V=19.0 uV -> pred={ic2a:.2f} (Ic) {n2a:+.2f} (n) = {tot2a:.2f} nV/min "
          f"[scaled V={V_2a_scaled/1e3:.2f} uV -> {tot2a_s:.2f}] vs obs net = {obs_net_2a:.1f} nV/min")
    print(f"  Fig. 2b (7.65 A, 7.3e7): V=30.0 uV -> pred={ic2b:.2f} (Ic) {n2b:+.2f} (n) = {tot2b:.2f} nV/min "
          f"[plot V=29.5 uV -> {tot2b_p:.2f}] vs obs net = {obs_net_2b:.1f} nV/min (tot 10.0, off 6.0)")
    print(f"  Dimensionless ratio (2b/2a): expected={expected_ratio_pow:.2f}x (power-law) / {expected_ratio_plot:.2f}x (30/19) "
          f"vs obs={obs_ratio:.2f}x -> deceleration shortfall = {decel_factor_pow:.2f}x - {decel_factor_plot:.2f}x")

    # 4B. Bulk pair-breaking ceiling (corrected derivative from Theorem 1)
    Tc_adams, B_sf = 90.0, 0.01
    ln_c_sf = abs(math.log(c_creep(B_sf)))
    dFdp_a3 = (3.0 + (ALPHA_P * abs(K_RHO) - 1.0) / (ALPHA_P + 1.0)) / (2.0 * Tc_adams)
    dFD_a3_T0 = dFdp_a3 + (ALPHA_P * (1.0 - K_RHO) / ((ALPHA_P + 1.0) * Tc_adams * n0_1)) * ln_c_sf
    dlnpsi_40 = 40.0 / (Tc_adams * (Tc_adams - 40.0))  # a = 1 at T = 40 K
    dFD_T40_extra = (1.5 + ln_c_sf / n0_1) * dlnpsi_40
    dFD_a3_T40 = dFD_a3_T0 + dFD_T40_extra
    dFD_dirty_T0 = (3.0 + abs(K_RHO)) / (2.0 * Tc_adams) + ((1.0 + abs(K_RHO)) / (Tc_adams * n0_1)) * ln_c_sf
    dFD_dirty_T40 = dFD_dirty_T0 + dFD_T40_extra

    # Verify finite-T=40K derivatives numerically!
    eps = 1e-6
    fd_a3_40 = -(F_D(eps, Tc_adams, B_sf, n0_1, "large", T=40.0, a=1.0) - 1.0) / eps
    fd_dl_40 = -(F_D(eps, Tc_adams, B_sf, n0_1, "dirty_large", T=40.0, a=1.0) - 1.0) / eps
    assert abs(dFD_a3_T40 - fd_a3_40) / dFD_a3_T40 < 1e-6
    assert abs(dFD_dirty_T40 - fd_dl_40) / dFD_dirty_T40 < 1e-6

    # Max bulk cold dD/d(mdpa): Unterrainer 2024 (14 K/mdpa) * gamma_cold
    dD_dmdpa_F = 14.0 * 1.60          # 22.40 K/mdpa (Fischer 2025 abs)
    dD_dmdpa_I = 14.0 * (5.5 / 3.0)   # 25.67 K/mdpa (Iliffe 2021 FT)
    ceil_nom = dFD_a3_T0 * dD_dmdpa_F          # 3.00 /mdpa
    ceil_a3_40_I = dFD_a3_T40 * dD_dmdpa_I     # 3.85 /mdpa
    ceil_extreme = dFD_dirty_T40 * dD_dmdpa_I  # 4.90 /mdpa

    print("\n4B. Bulk pair-breaking ceiling at B=0.01 T, n_p=20.65, Tc,p=90 K:")
    print(f"  |dF_D/dD|_0: a3(T->0)={dFD_a3_T0:.4f}, a3(40K,a=1)={dFD_a3_T40:.4f}, "
          f"dirty(40K,a=1)={dFD_dirty_T40:.4f} K^-1")
    print(f"  Ceilings: nominal(a3,T->0,22.4 K/mdpa)={ceil_nom:.2f} /mdpa -> "
          f"S1={rate_1_cum/ceil_nom:.0f}x, S2={rate_2/ceil_nom:.0f}x")
    print(f"            full-text(a3,40K,25.7 K/mdpa)={ceil_a3_40_I:.2f} /mdpa -> "
          f"S1={rate_1_cum/ceil_a3_40_I:.0f}x, S2={rate_2/ceil_a3_40_I:.0f}x")
    print(f"            extreme(dirty,40K,25.7 K/mdpa)={ceil_extreme:.2f} /mdpa -> "
          f"S1={rate_1_cum/ceil_extreme:.0f}x, S2={rate_2/ceil_extreme:.0f}x")
    assert rate_1_cum / ceil_extreme > 400.0
    assert rate_2 / ceil_extreme > 2200.0

    # 4C. Microscopic MD cascade-volume gulf (Torsello 2022 Table IV)
    V_eff_nm3 = (frac_1 / n_pka) * 1e27
    R_eff_nm = (3.0 * V_eff_nm3 / (4.0 * math.pi)) ** (1.0 / 3.0)
    atoms_per_disp = frac_1 / dpa_1
    gulf_110keV = V_eff_nm3 / 185.6
    gulf_7keV = V_eff_nm3 / 17.6
    print("\n4C. Microscopic cascade-volume test (Torsello 2022 Table IV, 20 K MD):")
    print(f"  V_eff/PKA = {V_eff_nm3:.3e} nm^3 (R_eff = {R_eff_nm:.1f} nm), "
          f"suppressed atoms/disp = {atoms_per_disp:.3e}")
    print(f"  Gulf vs 110 keV Ba MD (185.6 nm^3): {gulf_110keV:.2e}x | vs 7 keV Ba MD (17.6 nm^3): {gulf_7keV:.2e}x")
    assert gulf_110keV > 8.5e4

    # 4D. High-dose cryogenic ion reconciliation (Iliffe 2021, 40 K He+)
    iliffe_rate = 0.30                             # /mdpa over 0-2 mdpa
    gulf_iliffe = rate_1_cum / iliffe_rate
    mdpa_zero_extrap = 1.0 / rate_1_cum            # 4.845e-4 mdpa
    phi_zero_extrap_m2 = (mdpa_zero_extrap / mdpa_1) * (Phi_1 * 1e4)
    iliffe_survival_ratio = 4.1 / mdpa_zero_extrap
    print("\n4D. Reconciliation with Iliffe (2021) 40 K He+ (full text):")
    print(f"  Rate ratio Adams S1 / Iliffe (0.30/mdpa) = {gulf_iliffe:.0f}x")
    print(f"  Linear extrapolation to Ic=0: {mdpa_zero_extrap:.3e} mdpa ({phi_zero_extrap_m2:.2e} n/m^2) "
          f"vs Iliffe 4.1 mdpa survival ({iliffe_survival_ratio:.0f}x higher dpa)")

    # 4E. Saturating transient perturbation bound on bulk D_lim (SP SCS13, m=0.7)
    D_base_lg = solve_D_lim(0.7 / 2.75, 89.5, 15.0, 22.0, "large")
    D_base_ln = solve_D_lim(0.7 / 2.75, 89.5, 15.0, 22.0, "linear", dn=1.17)
    print("\n4E. Saturating transient bound [1 - delta_max] on SP SCS13 (m=0.7, 15 T):")
    for dmax in [0.02, 0.05]:
        m_eff = 0.7 / (1.0 - dmax)
        Dl = solve_D_lim(m_eff / 2.75, 89.5, 15.0, 22.0, "large")
        Dn = solve_D_lim(m_eff / 2.75, 89.5, 15.0, 22.0, "linear", dn=1.17)
        print(f"  delta_max={dmax*100:4.1f}% (m_eff={m_eff:.4f}): "
              f"D_large {D_base_lg:.2f}->{Dl:.2f} K ({(Dl/D_base_lg-1)*100:+.2f}%), "
              f"D_lin {D_base_ln:.2f}->{Dn:.2f} K ({(Dn/D_base_ln-1)*100:+.2f}%)")


if __name__ == "__main__":
    run_section_1()
    run_section_2()
    run_section_3()
    run_section_4()
    print("\nALL VERIFICATION CHECKS AND ASSERTIONS PASSED (exit 0).")
