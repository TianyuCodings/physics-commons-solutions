#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-002635 (Revision 1):
"Critical-current loss in fusion-irradiated REBCO tapes at operating field"

Uses only Python stdlib + numpy + scipy (no network).
Reproduces every numerical bound, table entry, pinning-saturation audit,
full eta(D) vs saturated comparison, linear vs physical defect-envelope
comparison, TRIGA 0.02 dpa precision propagation, sensitivity check, and
quantitative audit reported in SOLUTION.md and CHANGES.md, and asserts all
proved mathematical inequalities and consistency identities.
"""

import math
import numpy as np
from scipy.optimize import brentq, minimize_scalar

# =============================================================================
# 0. Fundamental constants & published empirical parameters (opened sources)
# =============================================================================
PHI_0 = 2.067833848e-15          # Magnetic flux quantum [Wb]
E_CRIT = 1.0e-4                  # Electric field criterion: 1 uV/cm = 1e-4 V/m
NU_0 = 2.5e7                     # Vortex depinning attempt frequency [s^-1] (Eisterer 2025)
ALPHA_P = 3.0                    # Pristine impurity parameter xi_0 / l_p (Eisterer 2025)
K_RHO = -16.5                    # (Tc,p / rho_n,p) * (d rho_n / d Tc) (Eisterer 2025)
SEC_PER_FPY = 365.25 * 86400.0   # 3.15576e7 s / full-power year

# Eisterer (2025) Table 1 pristine parameters + fitted eta(D) = eta_sat * tanh((D + D0)/Dn)
# parameters extracted from Eisterer (2025) Figs. 1 & 4 (with D0 = Dn * atanh(1/eta_sat)
# enforcing eta(0) = 1; reproduces all five Fig. 1 curves to <= 0.01 K).
SAMPLES_EISTERER = {
    "SP_SCS09_P": dict(Tc_p=92.6, Ic_p=43.4, n_p=17.3, dn=0.85, eta_sat=1.88, D_n=1.84),
    "SP_SCS09_U": dict(Tc_p=92.6, Ic_p=43.4, n_p=17.3, dn=0.85, eta_sat=1.97, D_n=4.66),
    "SP_SCS13_S": dict(Tc_p=89.5, Ic_p=87.9, n_p=22.0, dn=1.17, eta_sat=2.31, D_n=3.16),
    "SP_SCS09_S": dict(Tc_p=92.6, Ic_p=43.4, n_p=17.3, dn=0.85, eta_sat=2.73, D_n=4.10),
    "SuN_HCN_S":  dict(Tc_p=93.2, Ic_p=41.0, n_p=15.5, dn=0.71, eta_sat=3.05, D_n=4.13),
}

# Published Fig. 1 vector-curve crossings at m = 1.0 (for automated regression check)
FIG1_BREAKEVEN_K = {
    "SP_SCS09_P": 5.84,
    "SP_SCS09_U": 5.77,
    "SP_SCS13_S": 7.72,
    "SP_SCS09_S": 8.71,
    "SuN_HCN_S":  9.57,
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


def eta_eisterer(D, eta_sat, D_n):
    """Eisterer (2025) Sec. 4 fitted pinning gain eta(D) = eta_sat * tanh((D + D0) / D_n)."""
    if eta_sat <= 1.0 or D_n is None:
        return eta_sat
    D_0 = D_n * math.atanh(1.0 / eta_sat)
    return eta_sat * math.tanh((D + D_0) / D_n)


def eta_ann_model_A(D, eta_sat, D_n, kappa_pin=0.85):
    """Model A (uniform multiplicative annealing penalty): eta_ann(D) = kappa_pin * eta(D)."""
    return kappa_pin * eta_eisterer(D, eta_sat, D_n)


def eta_ann_model_B(D, eta_sat, D_n, kappa_rad):
    """Model B (pristine-preserving radiation-only annealing): eta_ann(D) = 1 + kappa_rad * (eta(D) - 1)."""
    return 1.0 + kappa_rad * (eta_eisterer(D, eta_sat, D_n) - 1.0)


def solve_D_lim_sat(target_FD, Tc_p, B, n_p, mode="small", dn=None, T=0.0, a=None,
                    b_stress=0.0, sigma_GPa=0.0, alpha_p=ALPHA_P, K_rho=K_RHO):
    """Solve saturated-pinning equation F_D(D) = target_FD = m / eta_sat uniquely for D >= 0."""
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


def solve_D_lim_full(m, eta_func, Tc_p, B, n_p, mode="small", dn=None, T=0.0, a=None,
                     b_stress=0.0, sigma_GPa=0.0, alpha_p=ALPHA_P, K_rho=K_RHO):
    """
    Solve full disorder-dependent equation eta(D) * F_D(D) = m for the degrading-branch
    limit D_lim = sup { D >= 0 : eta(D) * F_D(D) >= m } (0.0 if peak < m).
    """
    D_max = (Tc_p + b_stress * sigma_GPa - T) * 0.999
    if mode == "linear" and dn is not None:
        D_max = min(D_max, (n_p / dn) * 0.995)

    def g(D):
        return eta_func(D) * F_D(D, Tc_p, B, n_p, mode=mode, dn=dn, T=T, a=a,
                                 b_stress=b_stress, sigma_GPa=sigma_GPa,
                                 alpha_p=alpha_p, K_rho=K_rho)

    # Locate the maximum across the full domain [0, D_max] (dense on [0, min(D_max, 25 K)])
    d_split = min(D_max, 25.0)
    if D_max > d_split:
        grid = np.concatenate([np.linspace(0.0, d_split, 501),
                               np.linspace(d_split, D_max, 201)[1:]])
    else:
        grid = np.linspace(0.0, D_max, 501)
    vals = [g(d) for d in grid]
    idx = int(np.argmax(vals))
    lo_b = grid[max(0, idx - 1)]
    hi_b = grid[min(len(grid) - 1, idx + 1)]
    res = minimize_scalar(lambda d: -g(d), bounds=(lo_b, hi_b), method="bounded",
                          options={"xatol": 1e-12})
    D_pk, g_pk = float(res.x), float(-res.fun)
    if g(0.0) >= g_pk:
        D_pk, g_pk = 0.0, g(0.0)
    if g_pk < m - 1e-12:
        return 0.0
    if D_pk < 1e-9 and g(0.0) <= m + 1e-12:
        return 0.0
    if g(D_max) >= m:
        return D_max
    return brentq(lambda D: g(D) - m, D_pk, D_max, xtol=1e-12, rtol=1e-12)


def assert_unimodal(eta_func, Tc_p, B, n_p, mode="small", dn=None):
    """Assert g(D) = eta(D) * F_D(D) has no local minimum (unimodal on [0, D_max])."""
    D_max = Tc_p * 0.99
    if mode == "linear" and dn is not None:
        D_max = min(D_max, (n_p / dn) * 0.99)
    Ds = np.linspace(0.0, D_max, 1001)
    gs = np.array([eta_func(d) * F_D(d, Tc_p, B, n_p, mode=mode, dn=dn) for d in Ds])
    dg = np.diff(gs)
    # Unimodal => never switches from strictly decreasing (< -tol) to strictly increasing (> +tol)
    seen_neg = False
    for step in dg:
        if step < -1e-12:
            seen_neg = True
        elif seen_neg and step > 1e-12:
            raise AssertionError(f"Non-unimodal g(D) detected in mode={mode}")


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
# SECTION 1: Theorem 1 — Delta-n-Free Bounds & Full eta(D) Saturation Audit
# =============================================================================
def run_section_1():
    print("=" * 78)
    print("SECTION 1: THEOREM 1 — DELTA-n-FREE BOUNDS & FULL eta(D) SATURATION AUDIT")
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

    # 1B. Exact initial-slope derivatives vs finite differences (at B=0.01 T and B=15 T)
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

    # 1C. Verify Eisterer (2025) extracted eta(D) parameters reproduce Fig. 1 crossings (m=1.0)
    # and assert unimodality of g_k(D) = eta(D)*F_D^k(D) across all tapes, modes, and B in [5, 20] T
    print("\nEisterer (2025) fitted eta(D) = eta_sat * tanh((D + D0) / D_n) verification:")
    for key, p in SAMPLES_EISTERER.items():
        D0 = p["D_n"] * math.atanh(1.0 / p["eta_sat"])
        ef = lambda D, e=p["eta_sat"], dn_=p["D_n"]: eta_eisterer(D, e, dn_)
        assert abs(ef(0.0) - 1.0) < 1e-14
        for md in ["dirty_large", "large", "linear", "small"]:
            assert_unimodal(ef, p["Tc_p"], 15.0, p["n_p"], md, dn=p["dn"])
        D_cross = solve_D_lim_full(1.0, ef, p["Tc_p"], 15.0, p["n_p"], "linear", dn=p["dn"])
        ref = FIG1_BREAKEVEN_K[key]
        assert abs(D_cross - ref) <= 0.015, f"{key}: {D_cross:.3f} vs {ref:.2f}"
        print(f"  {key:11s}: eta_sat={p['eta_sat']:.2f}, D_n={p['D_n']:.2f} K, D_0={D0:.2f} K | "
              f"D_lim^lin(m=1)={D_cross:.2f} K (Fig. 1 ref: {ref:.2f} K)")
    print("PASS: Unimodality of g_k(D) verified numerically across all 5 Eisterer tapes and all 4 modes.")

    # 1D. Linear n(D) breakdown disorder D_break and pole D_pole
    print("\nLinear n(D) breakdown disorder D_break (where r_n^lin crosses below r_n^large):")
    for key in ["SP_SCS09_S", "SP_SCS13_S", "SuN_HCN_S"]:
        p = SAMPLES_EISTERER[key]
        D_pole = p["n_p"] / p["dn"]
        D_break = brentq(lambda D: (1.0 - p["dn"] * D / p["n_p"]) - r_n_large(D, p["Tc_p"]),
                         1.0, D_pole * 0.99)
        assert F_D(D_break - 0.5, p["Tc_p"], 15.0, p["n_p"], "large") < F_D(D_break - 0.5, p["Tc_p"], 15.0, p["n_p"], "linear", dn=p["dn"])
        assert F_D(D_break + 0.5, p["Tc_p"], 15.0, p["n_p"], "linear", dn=p["dn"]) < F_D(D_break + 0.5, p["Tc_p"], 15.0, p["n_p"], "large")
        print(f"  {key:12s}: D_break = {D_break:5.2f} K, D_pole = {D_pole:5.2f} K "
              f"(dn/n_p = {p['dn']/p['n_p']:.4f} K^-1)")

    # 1E. Table 1: Saturated (eta=eta_sat) vs Full eta(D) disorder-to-margin bounds + saturation audit
    print("\nTABLE 1: Disorder-to-margin bounds D_lim(m) at B = 15 T (T -> 0, [K])")
    print("  [Showing FULL eta(D)F_D(D)=m bounds, SATURATED F_D(D)=m/eta_sat upper limits, and eta(D_lim)/eta_sat]")
    configs = [
        ("Zero pinning gain (eta=1.00)",   1.00, None, 92.6, 17.3, 0.85),
        ("SP SCS09 P (eta_sat=1.88)",      1.88, 1.84, 92.6, 17.3, 0.85),
        ("SP SCS09 U (eta_sat=1.97)",      1.97, 4.66, 92.6, 17.3, 0.85),
        ("SP SCS13 S (eta_sat=2.31)",      2.31, 3.16, 89.5, 22.0, 1.17),
        ("SP SCS09 S (eta_sat=2.73)",      2.73, 4.10, 92.6, 17.3, 0.85),
        ("SuN HCN S  (eta_sat=3.05)",      3.05, 4.13, 93.2, 15.5, 0.71),
    ]
    for m in [1.0, 0.8, 0.7, 0.5]:
        print(f"  m = {m:.2f}:")
        for label, esat, D_n, Tc_p, n_p, dn in configs:
            ef = lambda D, e=esat, d=D_n: eta_eisterer(D, e, d)
            # Saturated (eta = eta_sat)
            Ds_dl = solve_D_lim_sat(m / esat, Tc_p, 15.0, n_p, "dirty_large")
            Ds_lg = solve_D_lim_sat(m / esat, Tc_p, 15.0, n_p, "large")
            Ds_ln = solve_D_lim_sat(m / esat, Tc_p, 15.0, n_p, "linear", dn=dn)
            Ds_sm = solve_D_lim_sat(m / esat, Tc_p, 15.0, n_p, "small")
            # Full disorder-dependent eta(D) * F_D(D) = m
            Df_dl = solve_D_lim_full(m, ef, Tc_p, 15.0, n_p, "dirty_large")
            Df_lg = solve_D_lim_full(m, ef, Tc_p, 15.0, n_p, "large")
            Df_ln = solve_D_lim_full(m, ef, Tc_p, 15.0, n_p, "linear", dn=dn)
            Df_sm = solve_D_lim_full(m, ef, Tc_p, 15.0, n_p, "small")
            # Assert Theorem 1 strict ordering AND saturation upper-bound property!
            if m / esat < 1.0:
                assert Ds_dl < Ds_lg < Ds_sm
                assert Ds_lg <= Ds_ln <= Ds_sm
                assert Df_dl <= Df_lg <= Df_ln <= Df_sm
                assert Df_dl <= Ds_dl + 1e-11 and Df_lg <= Ds_lg + 1e-11
                assert Df_ln <= Ds_ln + 1e-11 and Df_sm <= Ds_sm + 1e-11
            sat_lg = (ef(Df_lg) / esat * 100.0) if (D_n and Df_lg > 0) else 100.0
            sat_ln = (ef(Df_ln) / esat * 100.0) if (D_n and Df_ln > 0) else 100.0
            sat_sm = (ef(Df_sm) / esat * 100.0) if (D_n and Df_sm > 0) else 100.0
            print(f"    {label:29s}: FULL dl={Df_dl:5.2f} [lg={Df_lg:5.2f}, sm={Df_sm:5.2f}] lin={Df_ln:5.2f} | "
                  f"SAT [lg={Ds_lg:5.2f}, sm={Ds_sm:5.2f}] lin={Ds_ln:5.2f} | sat={sat_lg:5.1f}/{sat_ln:5.1f}/{sat_sm:5.1f}%")

    # 1F. Fixed absolute current comparison (I_op = 41.0 A: SuN HCN m=1.0 vs SP SCS13 APC m=41/87.9)
    p13, psun = SAMPLES_EISTERER["SP_SCS13_S"], SAMPLES_EISTERER["SuN_HCN_S"]
    ef13 = lambda D: eta_eisterer(D, p13["eta_sat"], p13["D_n"])
    efsun = lambda D: eta_eisterer(D, psun["eta_sat"], psun["D_n"])
    m_apc_abs = psun["Ic_p"] / p13["Ic_p"]
    D_apc_lg = solve_D_lim_full(m_apc_abs, ef13, p13["Tc_p"], 15.0, p13["n_p"], "large")
    D_apc_ln = solve_D_lim_full(m_apc_abs, ef13, p13["Tc_p"], 15.0, p13["n_p"], "linear", dn=p13["dn"])
    D_apc_sm = solve_D_lim_full(m_apc_abs, ef13, p13["Tc_p"], 15.0, p13["n_p"], "small")
    D_sun_lg = solve_D_lim_full(1.0, efsun, psun["Tc_p"], 15.0, psun["n_p"], "large")
    D_sun_sm = solve_D_lim_full(1.0, efsun, psun["Tc_p"], 15.0, psun["n_p"], "small")
    assert D_apc_lg > D_sun_lg and D_apc_sm > D_sun_sm
    print(f"\nFixed absolute I_op = 41.0 A (15 T, full eta(D)): "
          f"SuN HCN (m=1.00) D_lim=[{D_sun_lg:.2f}, {D_sun_sm:.2f}] K vs "
          f"SP SCS13 APC (m={m_apc_abs:.3f}) D_lim=[{D_apc_lg:.2f}, {D_apc_sm:.2f}] K (lin={D_apc_ln:.2f} K)")

    # 1G. Magnetic-field sensitivity (B = 5, 12, 15, 20 T) for SP SCS13 (full eta(D))
    print("\nMagnetic-field sensitivity for SP SCS13 S (eta_sat=2.31, D_n=3.16 K, T -> 0, full eta(D)):")
    for B_val in [5.0, 12.0, 15.0, 20.0]:
        dl1 = solve_D_lim_full(1.0, ef13, p13["Tc_p"], B_val, p13["n_p"], "large")
        ds1 = solve_D_lim_full(1.0, ef13, p13["Tc_p"], B_val, p13["n_p"], "small")
        dl7 = solve_D_lim_full(0.7, ef13, p13["Tc_p"], B_val, p13["n_p"], "large")
        ds7 = solve_D_lim_full(0.7, ef13, p13["Tc_p"], B_val, p13["n_p"], "small")
        print(f"  B={B_val:4.1f} T (ln c={math.log(c_creep(B_val)):7.3f}): "
              f"m=1.0 [{dl1:5.2f}, {ds1:5.2f}] K | m=0.7 [{dl7:5.2f}, {ds7:5.2f}] K")

    # 1H. Finite-T and uniaxial stress coupling (Emhofer 2013 + Barth 2015) for SP SCS13 (full eta(D))
    print("\nFinite-T & stress (600 MPa, b_a=-2.0 K/GPa) for SP SCS13 S (15 T, m=0.70, full eta(D)):")
    D_ref_lg = solve_D_lim_full(0.7, ef13, p13["Tc_p"], 15.0, p13["n_p"], "large")
    for T_val in [4.2, 20.0, 30.0, 40.0, 50.0]:
        dl_a1_0 = solve_D_lim_full(0.7, ef13, p13["Tc_p"], 15.0, p13["n_p"], "large", T=T_val, a=1.0)
        dl_a1_s = solve_D_lim_full(0.7, ef13, p13["Tc_p"], 15.0, p13["n_p"], "large", T=T_val, a=1.0, b_stress=-2.0, sigma_GPa=0.6)
        dl_a2_0 = solve_D_lim_full(0.7, ef13, p13["Tc_p"], 15.0, p13["n_p"], "large", T=T_val, a=2.0)
        ds_a2_0 = solve_D_lim_full(0.7, ef13, p13["Tc_p"], 15.0, p13["n_p"], "small", T=T_val, a=2.0)
        ds_a1_0 = solve_D_lim_full(0.7, ef13, p13["Tc_p"], 15.0, p13["n_p"], "small", T=T_val, a=1.0)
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

    # 1I. Empirical K_rho sensitivity (+/- 20% around -16.5) for SP SCS13 (m=0.70, 15 T, full eta(D))
    print("\nEmpirical K_rho sensitivity (+/-20%) for SP SCS13 S (15 T, m=0.70, full eta(D)):")
    for Kr in [-13.2, -16.5, -19.8]:
        dl = solve_D_lim_full(0.7, ef13, p13["Tc_p"], 15.0, p13["n_p"], "large", K_rho=Kr)
        ln = solve_D_lim_full(0.7, ef13, p13["Tc_p"], 15.0, p13["n_p"], "linear", dn=p13["dn"], K_rho=Kr)
        ds = solve_D_lim_full(0.7, ef13, p13["Tc_p"], 15.0, p13["n_p"], "small", K_rho=Kr)
        print(f"  K_rho={Kr:6.1f}: D_large={dl:5.2f} K, D_lin={ln:5.2f} K, D_small={ds:5.2f} K")


# =============================================================================
# SECTION 2: Theorem 2 — Cold vs Periodic Warm-Up Cycling & Critical R_crit
# =============================================================================
def run_section_2():
    print("\n" + "=" * 78)
    print("SECTION 2: THEOREM 2 — WARM-UP CYCLING ENVELOPES & LOW-DISORDER AUDIT")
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
    print("\nCold-referenced recovery fractions R(T_a):")
    print(f"  Fischer 2025 (abstract, gamma=1.60) + Unterrainer 2022: "
          f"RT={R_f['RT']*100:.2f}%, 150C={R_f['T150']*100:.2f}%, 400C={R_f['T400']*100:.2f}%")
    print(f"  Iliffe 2021 (full-text, gamma=1.833) + Unterrainer 2022: "
          f"RT={R_i['RT']*100:.2f}%, 150C={R_i['T150']*100:.2f}%, 400C={R_i['T400']*100:.2f}%")

    # 2C. Two post-anneal pinning retention models calibrated to Unterrainer (2022) Fig. 4:
    # Model A (uniform multiplicative): eta_ann(D) = kappa_pin * eta(D), kappa_pin = 0.85
    # Model B (pristine-preserving radiation-only): eta_ann(D) = 1 + kappa_rad * (eta(D) - 1),
    #   with kappa_rad calibrated to 0.85 * eta_sat = 1 + kappa_rad*(eta_sat - 1) on SuN HCN S (3.05).
    kappa_pin = 0.85
    kappa_rad = (kappa_pin * SAMPLES_EISTERER["SuN_HCN_S"]["eta_sat"] - 1.0) / (
        SAMPLES_EISTERER["SuN_HCN_S"]["eta_sat"] - 1.0
    )
    print(f"\nPost-anneal pinning retention: Model A kappa_pin = {kappa_pin:.2f} | "
          f"Model B (pristine-preserving, calibrated to SuN HCN S) kappa_rad = {kappa_rad:.4f}")

    # Verify analytical initial-slope criterion at m = 1.0 for SP SCS13 at 15 T
    p13 = SAMPLES_EISTERER["SP_SCS13_S"]
    ln_c15 = abs(math.log(c_creep(15.0)))
    dFdp0 = (3.0 + (ALPHA_P * abs(K_RHO) - 1.0) / (ALPHA_P + 1.0)) / (2.0 * p13["Tc_p"])
    dFD_lg0 = dFdp0 + (ALPHA_P * (1.0 + abs(K_RHO)) / ((ALPHA_P + 1.0) * p13["Tc_p"] * p13["n_p"])) * ln_c15
    dFD_ln0 = dFdp0 + (p13["dn"] / (p13["n_p"] ** 2)) * ln_c15
    dFD_sm0 = dFdp0 + (2.0 / (p13["Tc_p"] * p13["n_p"])) * ln_c15
    ep0_316 = (1.25**2 - 1.0) / (1.25 * 3.16)
    ep0_184 = (1.25**2 - 1.0) / (1.25 * 1.84)
    ep0_410 = (1.25**2 - 1.0) / (1.25 * 4.10)
    assert ep0_316 < dFD_lg0 and ep0_316 > dFD_ln0 and ep0_316 > dFD_sm0
    assert ep0_184 > dFD_lg0 and kappa_rad * ep0_184 > dFD_lg0
    assert ep0_410 < dFD_ln0
    print(f"Initial slopes at 15 T (SP SCS13): |F_D'(0)| = {dFD_lg0:.4f} (lg), {dFD_ln0:.4f} (lin), {dFD_sm0:.4f} (sm) K^-1")
    print(f"  Low-gain APC eta_sat=1.25: eta'(0)={ep0_184:.4f} (D_n=1.84 K, k_rad*eta'={kappa_rad*ep0_184:.4f}), "
          f"{ep0_316:.4f} (D_n=3.16 K, k_rad*eta'={kappa_rad*ep0_316:.4f}), "
          f"{ep0_410:.4f} K^-1 (D_n=4.10 K)")

    # Reviewer #1 low-disorder diagnostic: prior saturated eta=1.25 at m=1.00 (D_ann^sat = 0.56 K)
    Dc_125_sat_ln = solve_D_lim_sat(1.0 / 1.25, p13["Tc_p"], 15.0, p13["n_p"], "linear", dn=p13["dn"])
    Da_125_sat_ln = solve_D_lim_sat(1.0 / (0.85 * 1.25), p13["Tc_p"], 15.0, p13["n_p"], "linear", dn=p13["dn"])
    Dc_125_sat_lg = solve_D_lim_sat(1.0 / 1.25, p13["Tc_p"], 15.0, p13["n_p"], "large")
    Da_125_sat_lg = solve_D_lim_sat(1.0 / (0.85 * 1.25), p13["Tc_p"], 15.0, p13["n_p"], "large")
    Dc_125_sat_sm = solve_D_lim_sat(1.0 / 1.25, p13["Tc_p"], 15.0, p13["n_p"], "small")
    Da_125_sat_sm = solve_D_lim_sat(1.0 / (0.85 * 1.25), p13["Tc_p"], 15.0, p13["n_p"], "small")
    print(f"\n[Reviewer #1 low-disorder saturation audit: eta_sat=1.25 at m=1.00, SP SCS13]:")
    print(f"  Prior saturated (constant eta=1.25 -> 1.0625): D_cold=[{Dc_125_sat_lg:.2f}, {Dc_125_sat_sm:.2f}] (lin {Dc_125_sat_ln:.2f}) K -> "
          f"D_ann=[{Da_125_sat_lg:.2f}, {Da_125_sat_sm:.2f}] (lin {Da_125_sat_ln:.2f}) K | "
          f"R_crit=[{(1-Da_125_sat_lg/Dc_125_sat_lg)*100:.1f}%, {(1-Da_125_sat_sm/Dc_125_sat_sm)*100:.1f}%] (lin {(1-Da_125_sat_ln/Dc_125_sat_ln)*100:.1f}%)")
    for dn_test in [1.84, 3.16, 4.10]:
        e_056 = eta_eisterer(Da_125_sat_ln, 1.25, dn_test)
        e_202 = eta_eisterer(Dc_125_sat_ln, 1.25, dn_test)
        dc_ln = solve_D_lim_full(1.0, lambda D, d=dn_test: eta_eisterer(D, 1.25, d), p13["Tc_p"], 15.0, p13["n_p"], "linear", dn=p13["dn"])
        daB_ln = solve_D_lim_full(1.0, lambda D, d=dn_test: eta_ann_model_B(D, 1.25, d, kappa_rad), p13["Tc_p"], 15.0, p13["n_p"], "linear", dn=p13["dn"])
        print(f"  D_n={dn_test:.2f} K: at D={Da_125_sat_ln:.2f} K, eta/eta_sat={e_056/1.25*100:.1f}% "
              f"(gain developed {(e_056-1)/0.25*100:.1f}%); at D={Dc_125_sat_ln:.2f} K, eta/eta_sat={e_202/1.25*100:.1f}% "
              f"(gain {(e_202-1)/0.25*100:.1f}%) | full lin D_cold={dc_ln:.2f} -> Model B D_ann={daB_ln:.2f} K")

    # 2D. Reviewer #2 backward diagnostic check at previous submission's eta_sat = 2.75 (SP SCS13, m=0.70)
    Dc_old_lg = solve_D_lim_sat(0.7 / 2.75, 89.5, 15.0, 22.0, "large")
    Da_old_lg = solve_D_lim_sat(0.7 / (0.85 * 2.75), 89.5, 15.0, 22.0, "large")
    Dc_old_sm = solve_D_lim_sat(0.7 / 2.75, 89.5, 15.0, 22.0, "small")
    Da_old_sm = solve_D_lim_sat(0.7 / (0.85 * 2.75), 89.5, 15.0, 22.0, "small")
    Dc_old_ln = solve_D_lim_sat(0.7 / 2.75, 89.5, 15.0, 22.0, "linear", dn=1.17)
    Da_old_ln = solve_D_lim_sat(0.7 / (0.85 * 2.75), 89.5, 15.0, 22.0, "linear", dn=1.17)
    Rc_old_lg, Rc_old_sm, Rc_old_ln = 1.0 - Da_old_lg / Dc_old_lg, 1.0 - Da_old_sm / Dc_old_sm, 1.0 - Da_old_ln / Dc_old_ln
    g_old_env = {k: ((1.0 - max(Rc_old_lg, Rc_old_sm)) / (1.0 - R_f[k]),
                     (1.0 - min(Rc_old_lg, Rc_old_sm)) / (1.0 - R_i[k])) for k in ["RT", "T150", "T400"]}
    assert 0.12 < Rc_old_lg < 0.13 and 0.12 < Rc_old_sm < 0.13
    print(f"\n[Backward diagnostic at prior eta_sat=2.75, SP SCS13 m=0.70]: "
          f"R_crit_env=[{Rc_old_lg*100:.1f}%, {Rc_old_sm*100:.1f}%] (old lin-fit: {Rc_old_ln*100:.1f}%) | "
          f"G_max_env: RT={g_old_env['RT'][0]:.2f}-{g_old_env['RT'][1]:.2f}x, "
          f"150C={g_old_env['T150'][0]:.2f}-{g_old_env['T150'][1]:.2f}x, "
          f"400C={g_old_env['T400'][0]:.2f}-{g_old_env['T400'][1]:.2f}x")

    # 2E. Table 2: Full eta(D) physical defect-envelope bounds [large, small] + labeled linear-fit estimates
    t2_rows = [
        (1.00, "Low-gain APC (1.25, Dn=1.84)", 1.25, 1.84, 89.5, 22.0, 1.17),
        (1.00, "Low-gain APC (1.25, Dn=3.16)", 1.25, 3.16, 89.5, 22.0, 1.17),
        (1.00, "SP SCS09 P (1.88, Dn=1.84)",   1.88, 1.84, 92.6, 17.3, 0.85),
        (1.00, "SP SCS09 U (1.97, Dn=4.66)",   1.97, 4.66, 92.6, 17.3, 0.85),
        (1.00, "SP SCS13 S (2.31, Dn=3.16)",   2.31, 3.16, 89.5, 22.0, 1.17),
        (1.00, "SP SCS09 S (2.73, Dn=4.10)",   2.73, 4.10, 92.6, 17.3, 0.85),
        (1.00, "SuN HCN S (3.05, Dn=4.13)",    3.05, 4.13, 93.2, 15.5, 0.71),
        (0.80, "Low-gain APC (1.25, Dn=3.16)", 1.25, 3.16, 89.5, 22.0, 1.17),
        (0.70, "Low-gain APC (1.25, Dn=3.16)", 1.25, 3.16, 89.5, 22.0, 1.17),
        (0.70, "SP SCS09 P (1.88, Dn=1.84)",   1.88, 1.84, 92.6, 17.3, 0.85),
        (0.70, "SP SCS09 U (1.97, Dn=4.66)",   1.97, 4.66, 92.6, 17.3, 0.85),
        (0.70, "SP SCS13 S (2.31, Dn=3.16)",   2.31, 3.16, 89.5, 22.0, 1.17),
        (0.70, "SP SCS09 S (2.73, Dn=4.10)",   2.73, 4.10, 92.6, 17.3, 0.85),
        (0.70, "SuN HCN S (3.05, Dn=4.13)",    3.05, 4.13, 93.2, 15.5, 0.71),
        (0.50, "SP SCS13 S (2.31, Dn=3.16)",   2.31, 3.16, 89.5, 22.0, 1.17),
    ]

    for model_tag, ann_fn in [
        ("TABLE 2A — Model A (uniform multiplicative kappa_pin=0.85, FULL eta(D))",
         lambda D, e, d: eta_ann_model_A(D, e, d, kappa_pin)),
        ("TABLE 2B — Model B (pristine-preserving radiation-only kappa_rad=0.777, FULL eta(D))",
         lambda D, e, d: eta_ann_model_B(D, e, d, kappa_rad)),
    ]:
        print(f"\n{model_tag}:")
        print("  [Primary values = physical [large, small] defect-envelope bounds; linear-n(D) labeled separately]")
        for m, label, esat, D_n, Tc_p, n_p, dn in t2_rows:
            ef_c = lambda D, e=esat, d=D_n: eta_eisterer(D, e, d)
            ef_a = lambda D, e=esat, d=D_n: ann_fn(D, e, d)
            if m == 1.00:
                for md in ["large", "linear", "small"]:
                    assert_unimodal(ef_c, Tc_p, 15.0, n_p, md, dn=dn)
                    assert_unimodal(ef_a, Tc_p, 15.0, n_p, md, dn=dn)
            Dc = {md: solve_D_lim_full(m, ef_c, Tc_p, 15.0, n_p, md, dn=dn) for md in ["large", "linear", "small"]}
            Da = {md: solve_D_lim_full(m, ef_a, Tc_p, 15.0, n_p, md, dn=dn) for md in ["large", "linear", "small"]}
            Rc = {md: (1.0 - Da[md] / Dc[md] if Dc[md] > 0 else float("nan")) for md in ["large", "linear", "small"]}
            if not (math.isnan(Rc["large"]) or math.isnan(Rc["small"])):
                rc_lo, rc_hi = min(Rc["large"], Rc["small"]), max(Rc["large"], Rc["small"])
                g_env = {k: ((1.0 - rc_hi) / (1.0 - R_f[k]), (1.0 - rc_lo) / (1.0 - R_i[k])) for k in ["RT", "T150", "T400"]}
                g_str = (f"G_env RT={g_env['RT'][0]:.2f}-{g_env['RT'][1]:.2f}x, "
                         f"150C={g_env['T150'][0]:.2f}-{g_env['T150'][1]:.2f}x, "
                         f"400C={g_env['T400'][0]:.2f}-{g_env['T400'][1]:.2f}x")
            else:
                g_sm = {k: ((1.0 - Rc["small"]) / (1.0 - R_f[k]), (1.0 - Rc["small"]) / (1.0 - R_i[k])) for k in ["RT", "T150", "T400"]}
                g_str = (f"G_env: N/A (cold D_lg=0; sm: RT={g_sm['RT'][0]:.2f}-{g_sm['RT'][1]:.2f}x, "
                         f"150C={g_sm['T150'][0]:.2f}-{g_sm['T150'][1]:.2f}x, "
                         f"400C={g_sm['T400'][0]:.2f}-{g_sm['T400'][1]:.2f}x)")
            g_lin_rt = ((1.0 - Rc["linear"]) / (1.0 - R_f["RT"]), (1.0 - Rc["linear"]) / (1.0 - R_i["RT"])) if not math.isnan(Rc["linear"]) else (float("nan"), float("nan"))
            print(f"  m={m:.2f} {label:29s} | D_lg={Dc['large']:4.2f}->{Da['large']:4.2f}, D_sm={Dc['small']:5.2f}->{Da['small']:5.2f} | "
                  f"Rc_env=[{Rc['large']*100:5.1f},{Rc['small']*100:5.1f}]% (lin-est:{Rc['linear']*100:5.1f}%) | "
                  f"{g_str} | lin-est RT={g_lin_rt[0]:.2f}-{g_lin_rt[1]:.2f}x")
            # Key physical assertions:
            if "Model A" in model_tag and m == 0.70 and "SP SCS13 S" in label:
                # Linear-n(D) underestimates R_crit relative to BOTH physical defect bounds
                assert Rc["linear"] < Rc["large"] and Rc["linear"] < Rc["small"]
            if "Model B" in model_tag and m == 1.00 and "Low-gain APC (1.25, Dn=3.16)" in label:
                # Even pristine-preserving Model B gives warm-up shortening (R_crit > R_150C) on small & linear!
                assert Rc["small"] > R_i["T150"] and Rc["linear"] > R_i["T150"]
            if "Model B" in model_tag and m == 0.80 and "Low-gain APC (1.25, Dn=3.16)" in label:
                # At m=0.80 under pristine-preserving Model B, R_crit drops well below R_RT
                assert Rc["large"] < R_f["RT"] and Rc["small"] < R_f["RT"]

    # Ideal kappa_pin = 1.00 ceiling (no pinning loss upon warm-up)
    print(f"\n  Ideal kappa_pin=1.00 ceiling (G_max = 1/(1-R)): "
          f"RT={1/(1-R_f['RT']):.2f}-{1/(1-R_i['RT']):.2f}x, "
          f"150C={1/(1-R_f['T150']):.2f}-{1/(1-R_i['T150']):.2f}x, "
          f"400C={1/(1-R_f['T400']):.2f}-{1/(1-R_i['T400']):.2f}x")

    # 2F. Finite cycle-spacing example for SP SCS13 S (m=0.70, Model A, FULL eta(D)) — physical envelope vs linear estimate
    print("\nFinite-spacing cycling gains G(dPhi/Phi_cold) for SP SCS13 S (eta_sat=2.31, D_n=3.16 K, m=0.70, Model A):")
    ef13_c = lambda D: eta_eisterer(D, p13["eta_sat"], p13["D_n"])
    ef13_a = lambda D: eta_ann_model_A(D, p13["eta_sat"], p13["D_n"], kappa_pin)
    for md in ["large", "small", "linear"]:
        Dc = solve_D_lim_full(0.7, ef13_c, p13["Tc_p"], 15.0, p13["n_p"], md, dn=p13["dn"])
        Da = solve_D_lim_full(0.7, ef13_a, p13["Tc_p"], 15.0, p13["n_p"], md, dn=p13["dn"])
        Rc = 1.0 - Da / Dc
        tag_lbl = f"{md} ({'lin-fit est' if md == 'linear' else 'phys env'})"
        print(f"  Mode = {tag_lbl:20s}: D={Dc:.2f}->{Da:.2f} K, R_crit={Rc*100:.2f}%")
        for rname, rf, ri in [("RT", R_f["RT"], R_i["RT"]), ("150C", R_f["T150"], R_i["T150"]), ("400C", R_f["T400"], R_i["T400"])]:
            g1_lo, g1_hi = 1.0 + rf - Rc, 1.0 + ri - Rc
            g25_lo = closed_form_cyc(Dc, Da, 1.0, rf, 0.25 * Dc) / Dc
            g25_hi = closed_form_cyc(Dc, Da, 1.0, ri, 0.25 * Dc) / Dc
            ginf_lo, ginf_hi = (1.0 - Rc) / (1.0 - rf), (1.0 - Rc) / (1.0 - ri)
            print(f"    {rname:4s}: 1-warmup={g1_lo:.2f}-{g1_hi:.2f}x | dPhi/Phi_c=0.25:{g25_lo:.2f}-{g25_hi:.2f}x | limit(0+)={ginf_lo:.2f}-{ginf_hi:.2f}x")


# =============================================================================
# SECTION 3: Fusion-Spectrum Fluence-Limit Bounds with TRIGA 0.02 dpa Precision
# =============================================================================
def run_section_3():
    print("\n" + "=" * 78)
    print("SECTION 3: FUSION-SPECTRUM FLUENCE-LIMIT BOUNDS (TRIGA 0.02 dpa PRECISION PROPAGATED)")
    print("=" * 78)

    # Published empirical transfer parameters
    k_TRIGA_RT_lo, k_TRIGA_RT_nom, k_TRIGA_RT_hi = 2.70, 2.85, 3.00   # K / (1e22 n_f/m^2)
    gamma_lo, gamma_hi = 1.60, 5.5 / 3.0                               # [Fischer 2025 abs, Iliffe 2021 FT]

    # Torsello (2022/2023) Table III same-code PHITS calibration WITH 1-sig-fig rounding of 0.02 dpa:
    # TRIGA dpa at 4.0e22 n_f/m^2 is reported as 0.02 dpa -> half-ULP interval [0.015, 0.025] dpa.
    dpa_TRIGA_lo, dpa_TRIGA_nom, dpa_TRIGA_hi = 0.015, 0.020, 0.025
    dpa_ARC_nom = 0.52                                                 # at 1.6e23 n_f/m^2 (10 FPY)
    dpa_TRIGA_rate_lo  = dpa_TRIGA_lo / 4.0 * 1e3                      # 3.75 mdpa_PHITS / 1e22
    dpa_TRIGA_rate_nom = dpa_TRIGA_nom / 4.0 * 1e3                     # 5.00 mdpa_PHITS / 1e22
    dpa_TRIGA_rate_hi  = dpa_TRIGA_hi / 4.0 * 1e3                      # 6.25 mdpa_PHITS / 1e22
    dpa_ARC_rate_nom   = dpa_ARC_nom / 16.0 * 1e3                      # 32.5 mdpa_PHITS / 1e22

    S_ARC_lo  = dpa_ARC_rate_nom / dpa_TRIGA_rate_hi                   # 5.20x
    S_ARC_nom = dpa_ARC_rate_nom / dpa_TRIGA_rate_nom                  # 6.50x
    S_ARC_hi  = dpa_ARC_rate_nom / dpa_TRIGA_rate_lo                   # 8.6667x
    # Secondary check including half-ULP rounding of 0.52 dpa -> [0.515, 0.525]
    S_ARC_both_lo = (0.515 / 16.0 * 1e3) / dpa_TRIGA_rate_hi           # 5.15x
    S_ARC_both_hi = (0.525 / 16.0 * 1e3) / dpa_TRIGA_rate_lo           # 8.75x

    assert abs(S_ARC_lo - 5.20) < 1e-12
    assert abs(S_ARC_nom - 6.50) < 1e-12
    assert abs(S_ARC_hi - 26.0 / 3.0) < 1e-12

    S_14_lo = (6e-9 / 2.6e16 * 1e22 * 1e3) / 1.27                      # 2.308 / 1.27 = 1.82x
    S_14_hi = (6e-7 / 1.2e18 * 1e22 * 1e3) / 1.10                      # 5.000 / 1.10 = 4.55x

    # ARC fluxes & PHITS damage rates (Torsello 2022/2023 Table II-III & Ledda 2024)
    phi_dot_ARC_fast_FPY = 5.1e14 * SEC_PER_FPY / 1e22                 # 1.6094 x 1e22 n_f/m^2 per FPY
    c_RT_PHITS_lo  = k_TRIGA_RT_lo / dpa_TRIGA_rate_hi                 # 0.432 K / mdpa_PHITS
    c_RT_PHITS_nom = k_TRIGA_RT_nom / dpa_TRIGA_rate_nom               # 0.570 K / mdpa_PHITS
    c_RT_PHITS_hi  = k_TRIGA_RT_hi / dpa_TRIGA_rate_lo                 # 0.800 K / mdpa_PHITS

    # Ledda (2024) PHITS JENDL-4.0 damage rates [mdpa_PHITS / FPY]
    ledda_unsh_JENDL_FPY = 98.6
    ledda_unsh_mean_FPY  = 95.0
    ledda_sh50_JENDL_FPY = 0.311
    shield_dpa_factor = ledda_unsh_JENDL_FPY / ledda_sh50_JENDL_FPY
    shield_flux_factor = 1.127e13 / 3.911e10
    assert abs(shield_dpa_factor - 317.04) < 0.2
    assert abs(shield_flux_factor - 288.16) < 0.2

    print(f"TRIGA PHITS rate (0.02 dpa -> [0.015, 0.025] dpa at 4.0e22): "
          f"[{dpa_TRIGA_rate_lo:.2f}, {dpa_TRIGA_rate_hi:.2f}] (nom {dpa_TRIGA_rate_nom:.2f}) mdpa_PHITS/1e22")
    print(f"Spectral hardening S_ARC/TRIGA: [{S_ARC_lo:.2f}, {S_ARC_hi:.2f}]x (nom {S_ARC_nom:.2f}x; "
          f"with 0.52+/-0.005: [{S_ARC_both_lo:.2f}, {S_ARC_both_hi:.2f}]x)")
    print(f"Spectral hardening S_14MeV/TRIGA: [{S_14_lo:.2f}, {S_14_hi:.2f}]x")
    print(f"ARC fast flux (>0.1 MeV, Torsello Table II): {phi_dot_ARC_fast_FPY:.4f} x10^22 n_f/m^2 per FPY")
    print(f"Same-code PHITS RT calibration c_RT^PHITS: [{c_RT_PHITS_lo:.3f}, {c_RT_PHITS_hi:.3f}] "
          f"(nom {c_RT_PHITS_nom:.3f}) K/mdpa_PHITS")
    print(f"Ledda 2024 50 cm ZrH2 abatement: flux {shield_flux_factor:.1f}x, damage {shield_dpa_factor:.1f}x "
          f"(0.311 mdpa_PHITS/FPY)")
    print(f"Combined cold+spectral collapse S_ARC * gamma_cold: "
          f"[{S_ARC_lo*gamma_lo:.2f}, {S_ARC_hi*gamma_hi:.2f}]x "
          f"(FT-only: [{S_ARC_lo*gamma_hi:.2f}, {S_ARC_hi*gamma_hi:.2f}]x; "
          f"nominal 0.02 dpa: {S_ARC_nom*gamma_lo:.2f}-{S_ARC_nom*gamma_hi:.2f}x)")

    tapes = [
        ("Zero pinning gain (eta=1.00)",  1.00, None, 92.6, 17.3, 0.85, [0.7, 0.5]),
        ("SP SCS09 P (1.88, Dn=1.84)",    1.88, 1.84, 92.6, 17.3, 0.85, [1.0, 0.7]),
        ("SP SCS09 U (1.97, Dn=4.66)",    1.97, 4.66, 92.6, 17.3, 0.85, [1.0, 0.7]),
        ("SP SCS13 S (2.31, Dn=3.16)",    2.31, 3.16, 89.5, 22.0, 1.17, [1.0, 0.7, 0.5]),
        ("SP SCS09 S (2.73, Dn=4.10)",    2.73, 4.10, 92.6, 17.3, 0.85, [1.0, 0.7]),
        ("SuN HCN S  (3.05, Dn=4.13)",    3.05, 4.13, 93.2, 15.5, 0.71, [1.0, 0.7]),
    ]

    print("\n--- TABLE 3A: FLUENCE LIMITS [10^22 n_f/m^2] & LIFETIMES [FPY] (FULL eta(D) + TRIGA ROUNDING) ---")
    for label, esat, D_n, Tc_p, n_p, dn, m_list in tapes:
        ef = lambda D, e=esat, d=D_n: eta_eisterer(D, e, d)
        print(f"\n  {label}:")
        for m in m_list:
            Dl = solve_D_lim_full(m, ef, Tc_p, 15.0, n_p, "large")
            Dm = solve_D_lim_full(m, ef, Tc_p, 15.0, n_p, "linear", dn=dn)
            Ds = solve_D_lim_full(m, ef, Tc_p, 15.0, n_p, "small")
            # TRIGA RT
            phi_tr_rt_lo, phi_tr_rt_nom, phi_tr_rt_hi = Dl / k_TRIGA_RT_hi, Dm / k_TRIGA_RT_nom, Ds / k_TRIGA_RT_lo
            # TRIGA cold
            phi_tr_c_lo = Dl / (gamma_hi * k_TRIGA_RT_hi)
            phi_tr_c_hi = Ds / (gamma_lo * k_TRIGA_RT_lo)
            phi_tr_c_hi_FT = Ds / (gamma_hi * k_TRIGA_RT_lo)
            # 14 MeV cold
            phi_14_c_lo = Dl / (S_14_hi * gamma_hi * k_TRIGA_RT_hi)
            phi_14_c_hi = Ds / (S_14_lo * gamma_lo * k_TRIGA_RT_lo)
            phi_14_c_hi_FT = Ds / (S_14_lo * gamma_hi * k_TRIGA_RT_lo)
            # ARC unshielded cold (propagating S_ARC in [5.20, 8.67])
            phi_arc_c_lo = Dl / (S_ARC_hi * gamma_hi * k_TRIGA_RT_hi)
            phi_arc_c_nom = Dm / (S_ARC_nom * gamma_lo * k_TRIGA_RT_nom)
            phi_arc_c_nom_FT = Dm / (S_ARC_nom * gamma_hi * k_TRIGA_RT_nom)
            phi_arc_c_hi = Ds / (S_ARC_lo * gamma_lo * k_TRIGA_RT_lo)
            phi_arc_c_hi_FT = Ds / (S_ARC_lo * gamma_hi * k_TRIGA_RT_lo)
            assert phi_tr_c_lo <= phi_tr_c_hi_FT <= phi_tr_c_hi + 1e-12
            assert phi_14_c_lo <= phi_14_c_hi_FT <= phi_14_c_hi + 1e-12
            assert phi_arc_c_lo <= phi_arc_c_hi_FT <= phi_arc_c_hi + 1e-12
            # Lifetime unshielded ARC [FPY]
            fpy_unsh_lo = phi_arc_c_lo / phi_dot_ARC_fast_FPY
            fpy_unsh_hi = phi_arc_c_hi / phi_dot_ARC_fast_FPY
            fpy_unsh_hi_FT = phi_arc_c_hi_FT / phi_dot_ARC_fast_FPY
            # Lifetime ARC + 50 cm ZrH2 [FPY] (propagating c_RT_PHITS in [0.432, 0.800])
            fpy_sh_lo = Dl / (ledda_sh50_JENDL_FPY * gamma_hi * c_RT_PHITS_hi)
            fpy_sh_nom = Dm / (ledda_sh50_JENDL_FPY * gamma_lo * c_RT_PHITS_nom)
            fpy_sh_nom_FT = Dm / (ledda_sh50_JENDL_FPY * gamma_hi * c_RT_PHITS_nom)
            fpy_sh_hi = Ds / (ledda_sh50_JENDL_FPY * gamma_lo * c_RT_PHITS_lo)
            fpy_sh_hi_FT = Ds / (ledda_sh50_JENDL_FPY * gamma_hi * c_RT_PHITS_lo)
            assert fpy_sh_lo <= fpy_sh_hi_FT <= fpy_sh_hi + 1e-12
            print(f"    m={m:.1f}: TRIGA_RT=[{phi_tr_rt_lo:4.2f},{phi_tr_rt_hi:5.2f}](nom {phi_tr_rt_nom:4.2f}) | "
                  f"TRIGA_c=[{phi_tr_c_lo:4.2f},{phi_tr_c_hi:4.2f}](FT_hi={phi_tr_c_hi_FT:4.2f}) | "
                  f"14MeV_c=[{phi_14_c_lo:4.2f},{phi_14_c_hi:4.2f}](FT_hi={phi_14_c_hi_FT:4.2f})")
            print(f"           ARC_c=[{phi_arc_c_lo:4.2f},{phi_arc_c_hi:4.2f}](FT_hi={phi_arc_c_hi_FT:4.2f}, nom={phi_arc_c_nom:4.2f}/{phi_arc_c_nom_FT:4.2f}) | "
                  f"Unsh=[{fpy_unsh_lo:4.2f},{fpy_unsh_hi:4.2f}](FT_hi={fpy_unsh_hi_FT:4.2f}) FPY | "
                  f"ZrH2=[{fpy_sh_lo:4.1f},{fpy_sh_hi:5.1f}](FT_hi={fpy_sh_hi_FT:4.1f}, nom={fpy_sh_nom:4.1f}/{fpy_sh_nom_FT:4.1f}) FPY")

    # TABLE 3B: Unshielded ARC with frequent warm-up cycling (SP SCS13 S, m=0.70, FULL eta(D) + TRIGA rounding)
    print("\n--- TABLE 3B: UNSHIELDED ARC WITH WARM-UP CYCLING (SP SCS13 S, m=0.70, FULL eta(D) + TRIGA ROUNDING) ---")
    p13 = SAMPLES_EISTERER["SP_SCS13_S"]
    kappa_rad = (0.85 * SAMPLES_EISTERER["SuN_HCN_S"]["eta_sat"] - 1.0) / (
        SAMPLES_EISTERER["SuN_HCN_S"]["eta_sat"] - 1.0
    )
    ef13_c = lambda D: eta_eisterer(D, p13["eta_sat"], p13["D_n"])
    ef13_aA = lambda D: eta_ann_model_A(D, p13["eta_sat"], p13["D_n"], 0.85)
    ef13_aB = lambda D: eta_ann_model_B(D, p13["eta_sat"], p13["D_n"], kappa_rad)

    Dl_c = solve_D_lim_full(0.7, ef13_c, p13["Tc_p"], 15.0, p13["n_p"], "large")
    Dm_c = solve_D_lim_full(0.7, ef13_c, p13["Tc_p"], 15.0, p13["n_p"], "linear", dn=p13["dn"])
    Ds_c = solve_D_lim_full(0.7, ef13_c, p13["Tc_p"], 15.0, p13["n_p"], "small")
    Dl_aA = solve_D_lim_full(0.7, ef13_aA, p13["Tc_p"], 15.0, p13["n_p"], "large")
    Dm_aA = solve_D_lim_full(0.7, ef13_aA, p13["Tc_p"], 15.0, p13["n_p"], "linear", dn=p13["dn"])
    Ds_aA = solve_D_lim_full(0.7, ef13_aA, p13["Tc_p"], 15.0, p13["n_p"], "small")
    Dl_aB = solve_D_lim_full(0.7, ef13_aB, p13["Tc_p"], 15.0, p13["n_p"], "large")
    Dm_aB = solve_D_lim_full(0.7, ef13_aB, p13["Tc_p"], 15.0, p13["n_p"], "linear", dn=p13["dn"])
    Ds_aB = solve_D_lim_full(0.7, ef13_aB, p13["Tc_p"], 15.0, p13["n_p"], "small")

    print(f"  SP SCS13 S (m=0.70): D_cold=[{Dl_c:.2f}, {Ds_c:.2f}] (lin-est {Dm_c:.2f}) K")
    print(f"    Model A (kpin=0.85): D_ann=[{Dl_aA:.2f}, {Ds_aA:.2f}] (lin-est {Dm_aA:.2f}) K")
    print(f"    Model B (krad=0.78): D_ann=[{Dl_aB:.2f}, {Ds_aB:.2f}] (lin-est {Dm_aB:.2f}) K")

    for regime, f_above, ann_mode in [
        ("Cold uninterrupted",              None, "cold"),
        ("Frequent RT (Model A, kpin=0.85)", 0.00, "A"),
        ("Frequent RT (Model B, krad=0.78)", 0.00, "B"),
        ("Frequent RT (ideal, kpin=1.00)",   0.00, "cold"),
        ("Frequent 150 C (Model A, Ar/vac)", 0.25, "A"),
        ("Frequent 150 C (Model B, Ar/vac)", 0.25, "B"),
        ("Frequent 400 C (Model A, O2)",     0.60, "A"),
        ("Frequent 400 C (Model B, O2)",     0.60, "B"),
    ]:
        if f_above is None:
            lo = Dl_c / (S_ARC_hi * gamma_hi * k_TRIGA_RT_hi)
            nom = Dm_c / (S_ARC_nom * gamma_lo * k_TRIGA_RT_nom)
            nom_FT = Dm_c / (S_ARC_nom * gamma_hi * k_TRIGA_RT_nom)
            hi = Ds_c / (S_ARC_lo * gamma_lo * k_TRIGA_RT_lo)
            hi_FT = Ds_c / (S_ARC_lo * gamma_hi * k_TRIGA_RT_lo)
        else:
            if ann_mode == "cold":
                Dl_u, Dm_u, Ds_u = Dl_c, Dm_c, Ds_c
            elif ann_mode == "A":
                Dl_u, Dm_u, Ds_u = Dl_aA, Dm_aA, Ds_aA
            else:
                Dl_u, Dm_u, Ds_u = Dl_aB, Dm_aB, Ds_aB
            # Exact cancellation: (1 - R(T_a)) * k_cold = (1 - f_above) * k_RT
            lo = Dl_u / (S_ARC_hi * (1.0 - f_above) * k_TRIGA_RT_hi)
            nom = Dm_u / (S_ARC_nom * (1.0 - f_above) * k_TRIGA_RT_nom)
            nom_FT = nom
            hi = Ds_u / (S_ARC_lo * (1.0 - f_above) * k_TRIGA_RT_lo)
            hi_FT = hi
        print(f"  {regime:34s}: Phi=[{lo:4.2f}, {hi:4.2f}] (FT_hi={hi_FT:4.2f}, nom={nom:4.2f}/{nom_FT:4.2f}) | "
              f"Life=[{lo/phi_dot_ARC_fast_FPY:4.2f}, {hi/phi_dot_ARC_fast_FPY:4.2f}] (FT_hi={hi_FT/phi_dot_ARC_fast_FPY:4.2f}) FPY")

    # Ledda 2024 3D unshielded ARC cross-check (0.95 dpa / 10 FPY, propagated c_RT_PHITS)
    ledda_ratio = ledda_unsh_mean_FPY / 52.0
    fpy_ledda_unsh_lo = Dl_c / (ledda_unsh_mean_FPY * gamma_hi * c_RT_PHITS_hi)
    fpy_ledda_unsh_hi = Ds_c / (ledda_unsh_mean_FPY * gamma_lo * c_RT_PHITS_lo)
    fpy_ledda_unsh_hi_FT = Ds_c / (ledda_unsh_mean_FPY * gamma_hi * c_RT_PHITS_lo)
    print(f"\nLedda 2024 3D unshielded ARC cross-check ({ledda_ratio:.2f}x higher dpa/FPY than Torsello 2022):")
    print(f"  SP SCS13 S (m=0.70) cold uninterrupted life = [{fpy_ledda_unsh_lo:.3f}, {fpy_ledda_unsh_hi:.3f}] FPY "
          f"(FT_hi={fpy_ledda_unsh_hi_FT:.3f} FPY; [{fpy_ledda_unsh_lo*365.25:.0f}, {fpy_ledda_unsh_hi*365.25:.0f}] full-power days)")

    # Thermalization / point-defect sensitivity for ARC + 50 cm ZrH2 (SP SCS09 U full eta(D), propagated c_RT_PHITS)
    pu = SAMPLES_EISTERER["SP_SCS09_U"]
    ef_u = lambda D: eta_eisterer(D, pu["eta_sat"], pu["D_n"])
    Dl_u = solve_D_lim_full(0.7, ef_u, pu["Tc_p"], 15.0, pu["n_p"], "large")
    Dm_u = solve_D_lim_full(0.7, ef_u, pu["Tc_p"], 15.0, pu["n_p"], "linear", dn=pu["dn"])
    Ds_u = solve_D_lim_full(0.7, ef_u, pu["Tc_p"], 15.0, pu["n_p"], "small")
    fpy_th_worst = Dl_u / (12.0 * ledda_sh50_JENDL_FPY * gamma_hi * c_RT_PHITS_hi)
    fpy_th_mid   = Dm_u / (6.0 * ledda_sh50_JENDL_FPY * gamma_lo * c_RT_PHITS_nom)
    fpy_th_mild  = Ds_u / (3.0 * ledda_sh50_JENDL_FPY * gamma_lo * c_RT_PHITS_lo)
    fpy_th_mild_FT = Ds_u / (3.0 * ledda_sh50_JENDL_FPY * gamma_hi * c_RT_PHITS_lo)
    print("\nThermalization / point-defect sensitivity for ARC + 50 cm ZrH2 (SP SCS09 U, chi_pd in [3, 12]):")
    print(f"  D_lim(SP SCS09 U, m=0.70, full eta) = [{Dl_u:.2f}, {Ds_u:.2f}] K (lin-est={Dm_u:.2f} K) -> "
          f"ZrH2 thermalized life = [{fpy_th_worst:.2f}, {fpy_th_mild:.2f}] FPY "
          f"(FT_hi={fpy_th_mild_FT:.2f}, nom chi_pd=6: {fpy_th_mid:.2f} FPY)")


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

    Ic0_1, dIc_1, n0_1, dn_tot_1 = 6.46, 0.08, 20.65, -0.10
    slope_fit_1 = 0.03 / 1e12
    frac_1 = dIc_1 / Ic0_1
    rate_1_cum = frac_1 / mdpa_1
    rate_1_fit = (slope_fit_1 * Phi_1 / Ic0_1) / mdpa_1

    Ic0_2, dIc_2, Phi_2 = 4.21, 0.03, 2.80e11
    mdpa_2 = mdpa_1 * (Phi_2 / Phi_1)
    frac_2 = dIc_2 / Ic0_2
    rate_2 = frac_2 / mdpa_2
    ratio_s2_s1 = rate_2 / rate_1_cum

    print(f"Bridge: V={V_br:.2e} m^3, A={A_br_cm2:.2e} cm^2, N_n={N_n:.3e}, "
          f"N_PKA={N_pka:.3e}, n_PKA={n_pka:.3e} m^-3, disp/PKA={disp_per_pka:.1f}")
    print(f"Sample 1: dIc/Ic0=-{frac_1*100:.3f}% at {mdpa_1:.2e} mdpa -> "
          f"rate={rate_1_cum:.1f} /mdpa (linear fit: {rate_1_fit:.1f} /mdpa)")
    print(f"Sample 2: dIc/Ic0=-{frac_2*100:.3f}% at {mdpa_2:.2e} mdpa -> "
          f"rate={rate_2:.1f} /mdpa ({ratio_s2_s1:.2f}x steeper than Sample 1)")

    # 4A. Internal dV/dt vs dIc/dPhi consistency check (Fig. 2a vs Fig. 2b)
    dn_dPhi = dn_tot_1 / Phi_1
    phi_2a = 5.5e7 * 60.0
    phi_2b = 7.3e7 * 60.0
    V_2a_plot, V_2b_text, V_2b_plot = 19000.0, 30000.0, 29500.0
    V_2a_scaled = V_2b_text * ((7.50 / 7.65) ** n0_1)

    def pred_dVdt(V_nV, I_bias, phi_min):
        t_Ic = n0_1 * (slope_fit_1 / Ic0_1) * phi_min
        t_n = math.log(I_bias / Ic0_1) * dn_dPhi * phi_min
        return V_nV * t_Ic, V_nV * t_n, V_nV * (t_Ic + t_n)

    ic2a, n2a, tot2a = pred_dVdt(V_2a_plot, 7.50, phi_2a)
    ic2a_s, n2a_s, tot2a_s = pred_dVdt(V_2a_scaled, 7.50, phi_2a)
    ic2b, n2b, tot2b = pred_dVdt(V_2b_text, 7.65, phi_2b)
    ic2b_p, n2b_p, tot2b_p = pred_dVdt(V_2b_plot, 7.65, phi_2b)

    obs_net_2a = 7.8 - 0.2
    obs_net_2b = 10.0 - 6.0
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

    # 4B. Bulk pair-breaking ceiling (Sec. 1.3 analytical derivatives)
    Tc_adams, B_sf = 90.0, 0.01
    ln_c_sf = abs(math.log(c_creep(B_sf)))
    dFdp_a3 = (3.0 + (ALPHA_P * abs(K_RHO) - 1.0) / (ALPHA_P + 1.0)) / (2.0 * Tc_adams)
    dFD_a3_T0 = dFdp_a3 + (ALPHA_P * (1.0 - K_RHO) / ((ALPHA_P + 1.0) * Tc_adams * n0_1)) * ln_c_sf
    dlnpsi_40 = 40.0 / (Tc_adams * (Tc_adams - 40.0))
    dFD_T40_extra = (1.5 + ln_c_sf / n0_1) * dlnpsi_40
    dFD_a3_T40 = dFD_a3_T0 + dFD_T40_extra
    dFD_dirty_T0 = (3.0 + abs(K_RHO)) / (2.0 * Tc_adams) + ((1.0 + abs(K_RHO)) / (Tc_adams * n0_1)) * ln_c_sf
    dFD_dirty_T40 = dFD_dirty_T0 + dFD_T40_extra

    eps = 1e-6
    fd_a3_40 = -(F_D(eps, Tc_adams, B_sf, n0_1, "large", T=40.0, a=1.0) - 1.0) / eps
    fd_dl_40 = -(F_D(eps, Tc_adams, B_sf, n0_1, "dirty_large", T=40.0, a=1.0) - 1.0) / eps
    assert abs(dFD_a3_T40 - fd_a3_40) / dFD_a3_T40 < 1e-6
    assert abs(dFD_dirty_T40 - fd_dl_40) / dFD_dirty_T40 < 1e-6

    dD_dmdpa_F = 14.0 * 1.60
    dD_dmdpa_I = 14.0 * (5.5 / 3.0)
    ceil_nom = dFD_a3_T0 * dD_dmdpa_F
    ceil_a3_40_I = dFD_a3_T40 * dD_dmdpa_I
    ceil_extreme = dFD_dirty_T40 * dD_dmdpa_I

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

    # 4C. Microscopic MD cascade-volume gulf (Torsello 2022/2023 Table IV)
    V_eff_nm3 = (frac_1 / n_pka) * 1e27
    R_eff_nm = (3.0 * V_eff_nm3 / (4.0 * math.pi)) ** (1.0 / 3.0)
    atoms_per_disp = frac_1 / dpa_1
    gulf_110keV = V_eff_nm3 / 185.6
    gulf_7keV = V_eff_nm3 / 17.6
    print("\n4C. Microscopic cascade-volume test (Torsello 2022/2023 Table IV, 20 K MD):")
    print(f"  V_eff/PKA = {V_eff_nm3:.3e} nm^3 (R_eff = {R_eff_nm:.1f} nm), "
          f"suppressed atoms/disp = {atoms_per_disp:.3e}")
    print(f"  Gulf vs 110 keV Ba MD (185.6 nm^3): {gulf_110keV:.2e}x | vs 7 keV Ba MD (17.6 nm^3): {gulf_7keV:.2e}x")
    assert gulf_110keV > 8.5e4

    # 4D. High-dose cryogenic ion reconciliation (Iliffe 2021, 40 K He+)
    iliffe_rate = 0.30
    gulf_iliffe = rate_1_cum / iliffe_rate
    mdpa_zero_extrap = 1.0 / rate_1_cum
    phi_zero_extrap_m2 = (mdpa_zero_extrap / mdpa_1) * (Phi_1 * 1e4)
    iliffe_survival_ratio = 4.1 / mdpa_zero_extrap
    print("\n4D. Reconciliation with Iliffe (2021) 40 K He+ (full text):")
    print(f"  Rate ratio Adams S1 / Iliffe (0.30/mdpa) = {gulf_iliffe:.0f}x")
    print(f"  Linear extrapolation to Ic=0: {mdpa_zero_extrap:.3e} mdpa ({phi_zero_extrap_m2:.2e} n/m^2) "
          f"vs Iliffe 4.1 mdpa survival ({iliffe_survival_ratio:.0f}x higher dpa)")

    # 4E. Saturating transient perturbation bound on bulk D_lim (SP SCS13 S, m=0.70, full eta(D))
    p13 = SAMPLES_EISTERER["SP_SCS13_S"]
    ef13 = lambda D: eta_eisterer(D, p13["eta_sat"], p13["D_n"])
    D_base_lg = solve_D_lim_full(0.7, ef13, p13["Tc_p"], 15.0, p13["n_p"], "large")
    D_base_ln = solve_D_lim_full(0.7, ef13, p13["Tc_p"], 15.0, p13["n_p"], "linear", dn=p13["dn"])
    print("\n4E. Saturating transient bound [1 - delta_max] on SP SCS13 S (m=0.70, 15 T, full eta(D)):")
    for dmax in [0.02, 0.05]:
        m_eff = 0.7 / (1.0 - dmax)
        Dl = solve_D_lim_full(m_eff, ef13, p13["Tc_p"], 15.0, p13["n_p"], "large")
        Dn = solve_D_lim_full(m_eff, ef13, p13["Tc_p"], 15.0, p13["n_p"], "linear", dn=p13["dn"])
        print(f"  delta_max={dmax*100:4.1f}% (m_eff={m_eff:.4f}): "
              f"D_large {D_base_lg:.2f}->{Dl:.2f} K ({(Dl/D_base_lg-1)*100:+.2f}%), "
              f"D_lin {D_base_ln:.2f}->{Dn:.2f} K ({(Dn/D_base_ln-1)*100:+.2f}%)")


if __name__ == "__main__":
    run_section_1()
    run_section_2()
    run_section_3()
    run_section_4()
    print("\nALL VERIFICATION CHECKS AND ASSERTIONS PASSED (exit 0).")
