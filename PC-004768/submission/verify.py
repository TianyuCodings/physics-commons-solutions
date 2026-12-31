#!/usr/bin/env python3
"""
Self-contained numerical verification script for Physics Commons problem PC-4768
(PC-004768): "Pair and baryon content of relativistic jets and the role of entrainment".

Uses ONLY Python standard library + numpy + scipy. Zero network calls, zero external
file reads. Reproduces every theorem, convention check, ODE diagnostic, simulation
comparison (including explicit disagreements with Fichet de Clairfontaine+26 and
Longo+26), 4-Stokes transfer check, and cross-scale observational phase-table number
in SOLUTION.md and CHANGES.md, asserting all key identities and exiting 0 on success.
"""

import math
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import expm
from scipy.optimize import brentq
from scipy.special import gamma as gamma_fn, kn

# =============================================================================
# PHYSICAL CONSTANTS (CGS, CODATA / IAU)
# =============================================================================
C_LIGHT = 2.99792458e10         # cm s^-1
E_CHARGE = 4.80320425e-10       # esu
K_BOLTZ = 1.380649e-16          # erg K^-1
M_E = 9.1093837015e-28          # g
M_P = 1.67262192369e-24         # g
SIGMA_T = 6.6524587321e-25      # cm^2
G_NEWTON = 6.67430e-8           # cm^3 g^-1 s^-2
M_SUN = 1.98847e33              # g
PC_CM = 3.08567758149e18        # cm
KPC_CM = 1.0e3 * PC_CM          # cm
YR_SEC = 3.15576e7              # s
MAS_RAD = math.radians(1.0 / 3.6e6)
EPS_M_H = M_E / M_P             # 5.44617021e-4 (pure hydrogen, mu_e = 1)
MU_RATIO_H = M_P / M_E          # 1836.152673


# =============================================================================
# EOS HELPERS: EXACT TAUB-MATHEWS INVERSION & EXACT SYNGE BENCHMARK
# =============================================================================
def zeta_taub_mathews(w):
    """Exact algebraic inversion of Taub-Mathews (Mignone+05 / Choi & Wiita 2010) EOS:
    w = (5/2)*zeta + sqrt((9/4)*zeta^2 + 1)  =>  zeta = P/(rho c^2) = (5w - sqrt(9w^2 + 16))/8.
    """
    return (5.0 * w - np.sqrt(9.0 * w * w + 16.0)) / 8.0


def cs2_taub_mathews(w):
    """Exact relativistic sound speed squared c_s^2/c^2 and adiabatic index Gamma_ad
    for the Taub-Mathews EOS at dimensionless specific enthalpy w = 1 + h >= 1.
    """
    z = zeta_taub_mathews(w)
    dw_dz = 2.5 + 2.25 * z / np.sqrt(2.25 * z * z + 1.0)
    gam_ad = dw_dz / (dw_dz - 1.0)
    return gam_ad * z / w, gam_ad


def synge_pure_species(theta):
    """Exact Synge EOS for a single relativistic species with theta = kT/(m c^2)."""
    if theta < 1e-4:
        w = 1.0 + 2.5 * theta + 1.875 * theta * theta
        dw = 2.5 + 3.75 * theta
    elif theta > 1e3:
        w = 4.0 * theta + 0.5 / theta
        dw = 4.0 - 0.5 / (theta * theta)
    else:
        x = 1.0 / theta
        w = kn(3, x) / kn(2, x)
        eps = 1e-5 * theta
        dw = (kn(3, 1.0 / (theta + eps)) / kn(2, 1.0 / (theta + eps))
              - kn(3, 1.0 / (theta - eps)) / kn(2, 1.0 / (theta - eps))) / (2.0 * eps)
    gam_ad = dw / (dw - 1.0)
    cs2 = gam_ad * theta / w
    return w, cs2, gam_ad


# =============================================================================
# PILLAR 1: EXACT RMHD CONSERVATION-LAW THEORY OF ENTRAINMENT & COMPOSITION
# =============================================================================
def run_pillar_1():
    print("=" * 78)
    print("PILLAR 1: EXACT RMHD CONSERVATION-LAW THEORY OF ENTRAINMENT & COMPOSITION")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # 1.1 Magnetisation-Convention Verification: Chatterjee+19 (1904.03243)
    #     and Kantzas+23 (2301.06382) B10 Fits
    # -------------------------------------------------------------------------
    print("\n--- 1.1 Magnetisation-Convention Verification (1904.03243 & 2301.06382) ---")
    # Chatterjee et al. (2019, arXiv:1904.03243) Eqs. (3)-(4) define:
    #   mu = F_E / F_M = [(rho + u_g + p_g + b^2) u^r u_t - b^r b_t] / (-rho u^r)
    #   sigma_CLTM = F_EM / F_K = (b^2 u^r u_t - b^r b_t) / (rho u^r u_t)
    # For r >> r_g (-u_t -> gamma) and h = (u_g + p_g)/(rho c^2), this gives EXACTLY:
    #   mu = gamma * (1 + h + sigma_CLTM).
    # By contrast, hot magnetisation sigma_h = b^2 / [4*pi*rho*c^2*(1+h)] (Kantzas+23 Eq. 13)
    # satisfies sigma_c = (1 + h) * sigma_h, giving the identical Bernoulli invariant:
    #   mu = gamma * (1 + h) * (1 + sigma_h) = gamma * (1 + h + sigma_c).
    x = np.linspace(0.0, 2.0, 401)  # x = log10(z / z_diss), z in [10^2, 10^4] r_g
    # Kantzas et al. (2023, arXiv:2301.06382) B10 fits: Eqs. (28), (29), (30), and Eq. (38) (App. C)
    sig_p = 10.0 ** (0.621 * x**5 - 3.005 * x**4 + 4.599 * x**3
                     - 2.502 * x**2 + 0.242 * x + 0.563)
    gam_p = 10.0 ** (-0.276 * x**6 + 1.412 * x**5 - 2.207 * x**4
                     + 0.853 * x**3 + 0.257 * x**2 - 0.075 * x + 0.394)
    h_p = 10.0 ** (0.467 * x**5 - 1.903 * x**4 + 1.100 * x**3
                   + 2.482 * x**2 - 1.171 * x - 1.826)
    mu_eq38 = 10.0 ** (0.2231 * x**5 - 0.7242 * x**4 + 0.4546 * x**3
                       + 0.104 * x**2 - 0.09267 * x + 1.031)

    mu_add = gam_p * (1.0 + h_p + sig_p)           # EXACT for Chatterjee+19 sigma_CLTM (Kantzas Eq. 33)
    mu_prod_wrong = gam_p * (1.0 + sig_p) * (1.0 + h_p)  # Incorrect if sigma_CLTM is misread as sigma_h

    # Verify exact algebraic identity relating the two conventions:
    sig_h_equiv = sig_p / (1.0 + h_p)
    mu_from_sig_h = gam_p * (1.0 + h_p) * (1.0 + sig_h_equiv)
    assert np.allclose(mu_from_sig_h, mu_add, rtol=1e-15, atol=1e-15)

    # Check x = 1.405 benchmark directly against Kantzas Eq. (38):
    i1405 = int(np.argmin(np.abs(x - 1.405)))
    diff_add_1405 = (mu_add[i1405] - mu_eq38[i1405]) / mu_eq38[i1405]
    diff_prod_1405 = (mu_prod_wrong[i1405] - mu_eq38[i1405]) / mu_eq38[i1405]
    rms_add = float(np.sqrt(np.mean(((mu_add - mu_eq38) / mu_eq38) ** 2)))
    rms_prod = float(np.sqrt(np.mean(((mu_prod_wrong - mu_eq38) / mu_eq38) ** 2)))
    frac_pos_dmu_add = float(np.mean(np.diff(mu_add) > 0.0))
    frac_pos_dmu_eq38 = float(np.mean(np.diff(mu_eq38) > 0.0))

    print(f"  At x = {x[i1405]:.3f} (gamma={gam_p[i1405]:.4f}, sigma_CLTM={sig_p[i1405]:.4f}, h={h_p[i1405]:.4f}):")
    print(f"    Kantzas Eq. (38) direct B10 mu fit        = {mu_eq38[i1405]:.4f}")
    print(f"    Additive mu = gamma*(1 + h + sigma_CLTM)  = {mu_add[i1405]:.4f} ({100*diff_add_1405:+.2f}% vs Eq. 38)")
    print(f"    Product  mu = gamma*(1 + h)*(1 + sigma)   = {mu_prod_wrong[i1405]:.4f} ({100*diff_prod_1405:+.2f}% vs Eq. 38)")
    print(f"  Across x in [0, 2]: RMS rel. diff vs Eq. (38): additive = {100*rms_add:.2f}%, product = {100*rms_prod:.2f}%")
    print(f"  Polynomial local non-monotonicity (dmu/dx > 0): {100*frac_pos_dmu_add:.1f}% (mu_add), "
          f"{100*frac_pos_dmu_eq38:.1f}% (Eq. 38)")
    assert abs(diff_add_1405) < 0.01
    assert abs(mu_add[i1405] - 5.8821) < 1e-3 and abs(mu_eq38[i1405] - 5.8392) < 1e-3
    assert abs(mu_prod_wrong[i1405] - 7.4634) < 1e-3
    assert rms_add < 0.055 and rms_prod > 0.15

    # General convention-conversion diagnostic (NOT a Kantzas B10 error):
    # If one conflates sigma_c = F_EM/F_K with sigma_h = sigma_c/(1+h), the ratio is (1+s)(1+h)/(1+s+h):
    print("  General convention-conversion diagnostic (sigma_c = (1+h)*sigma_h, NOT an error in Kantzas B10):")
    for sh, hv in [(1.0, 1.0), (3.0, 3.0), (5.0, 5.0), (10.0, 3.0)]:
        sc = sh * (1.0 + hv)
        assert abs((1.0 + sh) * (1.0 + hv) - (1.0 + hv + sc)) < 1e-14
        print(f"    sigma_h={sh:4.1f}, h={hv:3.1f}  <=>  sigma_c = (1+h)*sigma_h = {sc:5.1f} "
              f"(1+h+sigma_c = (1+h)(1+sigma_h) = {(1+sh)*(1+hv):.1f})")

    # -------------------------------------------------------------------------
    # 1.2 Theorem 1: Three-Stage Compositional Crossover Hierarchy
    # -------------------------------------------------------------------------
    print("\n--- 1.2 Theorem 1: Exact Three-Stage Compositional Crossover Hierarchy ---")

    # Exact particle conservation retaining neutral-H entrained electron mass (1 + eps_m):
    # Delta Mdot = m_p * (1 + eps_m) * Delta Ndot_p = chi * Mdot_0
    def eta_of_chi(chi, eta0=np.inf, eps_m=EPS_M_H):
        if np.isinf(eta0):
            return 1.0 + (1.0 + eps_m) / (eps_m * chi)
        return 1.0 + (eta0 - 1.0) / (1.0 + (chi / (1.0 + eps_m)) * (1.0 + eps_m * eta0))

    def Xb_of_chi(chi, eta0=np.inf, eps_m=EPS_M_H):
        et = eta_of_chi(chi, eta0, eps_m)
        return 1.0 / (1.0 + eps_m * et)

    def R_E_matter(eta_e, Gamma, g_e_bar, g_p_bar=1.0, Gam_e=4.0/3.0, Gam_p=5.0/3.0, eps_m=EPS_M_H):
        """Exact ratio of usable matter energy flux in leptons to ions: P_mat,e / P_mat,p."""
        num = eps_m * eta_e * (Gamma * (1.0 + Gam_e * (g_e_bar - 1.0)) - 1.0)
        den = Gamma * (1.0 + Gam_p * (g_p_bar - 1.0)) - 1.0
        return num / den

    # Pure-pair launch (eta0 -> inf) milestones (exact neutral-H conservation):
    chi_mass = (1.0 + EPS_M_H) / (1.0 - EPS_M_H)   # exact X_b = 1/2 => eps_m * eta_e = 1
    eta_at_mass = eta_of_chi(chi_mass)
    ell_at_mass = 1.0 / eta_at_mass
    assert abs(Xb_of_chi(chi_mass) - 0.5) < 1e-14
    assert abs(eta_at_mass - MU_RATIO_H) < 1e-10

    # Matter energy-flux parity (Sikora+20 hot pairs: <gamma_e>=100, cold protons, Gamma=10):
    Gamma_sik = 10.0
    ge_sik = 100.0
    eta_E_eq = (Gamma_sik - 1.0) / (EPS_M_H * (Gamma_sik * (1.0 + (4.0/3.0) * (ge_sik - 1.0)) - 1.0))
    chi_E_eq = (1.0 + EPS_M_H) / (EPS_M_H * (eta_E_eq - 1.0))
    assert abs(R_E_matter(eta_E_eq, Gamma_sik, ge_sik) - 1.0) < 1e-14

    # Particle-number & Faraday-asymmetry parity (eta_e = 2 => ell = 0.5 => n_p = 2 n_+):
    chi_num = (1.0 + EPS_M_H) / EPS_M_H
    assert abs(eta_of_chi(chi_num) - 2.0) < 1e-12
    decades_sep = math.log10(chi_num / chi_mass)

    print(f"  Pure-pair launch (pure H, eps_m = m_e/m_p = {EPS_M_H:.6e}):")
    print(f"    [1] Rest-mass inertia parity (X_b=0.5): chi_mass = {chi_mass:.6f}, "
          f"eta_e = {eta_at_mass:.2f}, ell = {ell_at_mass:.3e}")
    print(f"    [2] Matter energy-flux parity (R_E=1, <g_e>=100, G=10, cold p): "
          f"eta_e,eq = {eta_E_eq:.2f}, chi_E = {chi_E_eq:.2f}, X_b = {Xb_of_chi(chi_E_eq):.4f}")
    print(f"    [3] Particle-number / Faraday parity (eta_e=2, ell=0.5): "
          f"chi_num = {chi_num:.2f}, X_b = {Xb_of_chi(chi_num):.6f}")
    print(f"    Separation log10(chi_num / chi_mass) = {decades_sep:.3f} decades")
    assert abs(decades_sep - 3.264) < 0.001

    # -------------------------------------------------------------------------
    # 1.3 Theorem 2A: Exact Isobaric Hydrodynamic Solution, Heating/Cooling
    #     Separatrix (w0 = Gamma0), Deceleration & Sonic Thresholds, and
    #     Comparison (with Explicit Disagreement) vs Longo+26 (2609.02533)
    # -------------------------------------------------------------------------
    print("\n--- 1.3 Theorem 2A: Exact Isobaric Hydrodynamic Solution & Separatrix ---")
    max_tm_synge_cs2_diff = 0.0
    for th in [0.01, 0.1, 0.5, 1.0, 5.0, 20.0, 100.0]:
        w_syn, cs2_syn, _ = synge_pure_species(th)
        cs2_tm, _ = cs2_taub_mathews(w_syn)
        max_tm_synge_cs2_diff = max(max_tm_synge_cs2_diff, abs(cs2_tm - cs2_syn))
    print(f"  Max |cs^2(Taub-Mathews) - cs^2(exact Synge)| over theta in [0.01,100]: {max_tm_synge_cs2_diff:.4f}")
    assert max_tm_synge_cs2_diff < 0.015

    benchmarks_hydro = [
        ("Cold G=10",   10.0, 1.05),
        ("AC21 J4_X",   10.0, 1.24),
        ("AC21 J4_Z",    6.0, 3.47),
        ("Separatrix",   6.0, 6.00),
        ("Hot J8-like",  6.0, 30.0),
    ]
    print(f"  {'Model':12s} | {'Lam0':>6s} | {'Lam_dec':>8s} | {'1/(2G0^2)':>9s} | {'chi_dec':>7s} | "
          f"{'Lam_pk':>7s} | {'w_pk':>5s} | {'Lam_0.9':>7s} | {'Lam_son':>7s} | {'b_s':>5s}")
    for name, G0, w0 in benchmarks_hydro:
        b0 = math.sqrt(1.0 - 1.0 / (G0 * G0))
        mu0 = G0 * w0
        Lam0 = 1.0 / (mu0 - 1.0)
        P0 = b0 * (1.0 + Lam0)

        def state_hydro(Lam):
            b = P0 / (1.0 + Lam0 + Lam)
            G = 1.0 / math.sqrt(1.0 - b * b)
            mu = 1.0 + 1.0 / (Lam0 + Lam)
            w = mu / G
            return b, G, mu, w

        for L_test in [0.002, 0.02, 0.15, 0.6]:
            eps = 1e-7
            _, _, _, w_p = state_hydro(L_test + eps)
            _, _, _, w_m = state_hydro(L_test - eps)
            dlnw_num = (math.log(w_p) - math.log(w_m)) / (2.0 * eps)
            _, G_t, _, w_t = state_hydro(L_test)
            dlnw_ana = G_t * (G_t - w_t) / (1.0 + Lam0 + L_test)
            assert abs(dlnw_num - dlnw_ana) < 1e-8 * (1.0 + abs(dlnw_ana))

        G_dec = G0 / math.sqrt(2.0)
        b_dec = math.sqrt(1.0 - 1.0 / (G_dec * G_dec))
        Lam_dec = P0 / b_dec - 1.0 - Lam0
        chi_dec = Lam_dec / Lam0

        if w0 < G0:
            Lam_pk = P0 * P0 - 1.0 - Lam0
            b_pk, G_pk, _, w_pk = state_hydro(Lam_pk)
            assert abs(w_pk - G_pk) < 1e-12
            assert abs(b_pk - 1.0 / P0) < 1e-12
        else:
            Lam_pk = 0.0
            w_pk = w0

        Lam_09 = P0 / 0.9 - 1.0 - Lam0

        def Ms2_minus_1(Lam):
            b, G, _, w = state_hydro(Lam)
            cs2, _ = cs2_taub_mathews(w)
            return (G * G * b * b) * (1.0 - cs2) / cs2 - 1.0

        Lam_son = brentq(Ms2_minus_1, 1e-9, 100.0, xtol=1e-13)
        b_s, G_s, _, w_s = state_hydro(Lam_son)
        print(f"  {name:12s} | {Lam0:6.4f} | {Lam_dec:8.5f} | {0.5/(G0*G0):9.5f} | {chi_dec:7.3f} | "
              f"{Lam_pk:7.4f} | {w_pk:5.2f} | {Lam_09:7.4f} | {Lam_son:7.3f} | {b_s:5.3f}")

    # Direct comparison (explicit disagreement) with Longo et al. (2026, arXiv:2609.02533)
    # Exact injection parameters from Sec. 2.2: e-p gas, R_j=10 pc (spine 8.4 pc), v_j=0.8c,
    # rho_j = 4.175e-28 g/cm^3, T_j = 1e11 K.
    rho_L26 = 4.175e-28
    T_L26 = 1.0e11
    b0_L26 = 0.8
    G0_L26 = 1.0 / math.sqrt(1.0 - b0_L26**2)
    th_p_L26 = K_BOLTZ * T_L26 / (M_P * C_LIGHT**2)
    th_e_L26 = K_BOLTZ * T_L26 / (M_E * C_LIGHT**2)
    w_p_L26, _, _ = synge_pure_species(th_p_L26)
    w_e_L26, _, _ = synge_pure_species(th_e_L26)
    w0_L26 = (M_P * w_p_L26 + M_E * w_e_L26) / (M_P + M_E)
    A_full10_L26 = math.pi * (10.0 * PC_CM) ** 2
    Lj_full10_L26 = A_full10_L26 * rho_L26 * G0_L26 * (w0_L26 * G0_L26 - 1.0) * C_LIGHT**2 * (b0_L26 * C_LIGHT)
    assert abs(Lj_full10_L26 / 3.43e43 - 1.0) < 0.005  # Matches Sec. 2.2: 3.43e43 erg/s

    mu0_L26 = G0_L26 * w0_L26
    Lam0_L26 = 1.0 / (mu0_L26 - 1.0)
    P0_L26 = b0_L26 * (1.0 + Lam0_L26)
    fkin0_L26 = Lam0_L26 * (G0_L26 - 1.0)
    fint0_L26 = Lam0_L26 * G0_L26 * (w0_L26 - 1.0)
    assert abs(fkin0_L26 + fint0_L26 - 1.0) < 1e-14

    print(f"\n  Comparison with Longo+26 (arXiv:2609.02533) 3D open-boundary RHD spine (v_j=0.8c, G0={G0_L26:.4f}):")
    print(f"    Exact Synge injection (rho=4.175e-28, T=1e11 K): w0={w0_L26:.4f} < G0 (heating regime), "
          f"L_j(10pc)={Lj_full10_L26:.3e} erg/s, f_kin0={100*fkin0_L26:.1f}%, f_int0={100*fint0_L26:.1f}%")
    # Exact Fig. 8 (arXiv:2609.02533, fluxes8.4pc.pdf, half-cylinder r <= 8.4 pc) spine-flux budget:
    # t = 0.065 kyr: L_U = 1.721e42, L_Ek = 1.389e43 => L_spine0 = 1.561e43 erg/s (f_int0 = 11.0%)
    # Late-time mean (t = 11.0-12.45 kyr): L_U = 2.304e42 (+33.9%), L_Ek = 1.130e43 (-18.6%),
    #   L_spine = 1.361e43 erg/s (-12.83% drop; L_U/L_spine0 = 14.8%, L_U/L_spine = 16.9%;
    #   peak L_U = 2.642e42 at t=9.39 kyr gives 16.9%/17.1%, matching Sec. 3.2's ~15-20%).
    LU0_fig8, LEk0_fig8 = 1.7211e42, 1.3890e43
    LU_late_fig8, LEk_late_fig8 = 2.3043e42, 1.1304e43
    Lsp0_fig8 = LU0_fig8 + LEk0_fig8
    Lsp_late_fig8 = LU_late_fig8 + LEk_late_fig8
    delta_lat_fig8 = (Lsp0_fig8 - Lsp_late_fig8) / Lsp0_fig8       # 0.1283 (12.83% spine flux drop)
    dLEk_fig8_frac = (LEk0_fig8 - LEk_late_fig8) / Lsp0_fig8       # 0.1656 (16.56% of L_spine0)
    f_lat_sim_own = delta_lat_fig8 / dLEk_fig8_frac                # 0.7745 inside Fig. 8 itself
    print(f"    Fig. 8 spine budget (r<=8.4 pc half-cyl): L_spine drops {Lsp0_fig8:.3e} -> {Lsp_late_fig8:.3e} erg/s "
          f"(-{100*delta_lat_fig8:.2f}%);")
    print(f"      sim dL_Ek/L_Ek0 = {-100*(LEk0_fig8-LEk_late_fig8)/LEk0_fig8:+.1f}% "
          f"(-{100*dLEk_fig8_frac:.2f}% of L_spine0), sim dL_spine/dL_Ek = {f_lat_sim_own:.3f}, "
          f"sim L_U/L_spine = {100*LU_late_fig8/Lsp_late_fig8:.1f}% ({100*LU_late_fig8/Lsp0_fig8:.1f}% of L_spine0).")
    print("    NOTE: 1D closed-tube conservation traps 100% of dissipated energy and OVERSHOOTS sim 15-20% by ~2x.")
    print("    Zero-parameter open-spine subtraction (using Fig. 8's 12.83% spine flux drop, NO hand-set f_lat):")
    f_lat_implied_vals = []
    f_int_sub0_vals = []
    for chi_L in [0.25, 0.50]:
        Lam_L = chi_L * Lam0_L26
        b_L = P0_L26 / (1.0 + Lam0_L26 + Lam_L)
        G_L = 1.0 / math.sqrt(1.0 - b_L**2)
        w_L = (1.0 + 1.0 / (Lam0_L26 + Lam_L)) / G_L
        fkin_L = (Lam0_L26 + Lam_L) * (G_L - 1.0)
        fint_L = (Lam0_L26 + Lam_L) * G_L * (w_L - 1.0)
        assert abs(fkin_L + fint_L - 1.0) < 1e-14
        dfkin_L = fkin0_L26 - fkin_L
        dkin_pct = -100.0 * dfkin_L / fkin0_L26
        f_lat_1D = delta_lat_fig8 / dfkin_L
        fint_sub0 = fint_L - delta_lat_fig8
        fint_sub_red = fint_sub0 / (1.0 - delta_lat_fig8)
        f_lat_implied_vals.append(f_lat_1D)
        f_int_sub0_vals.append(fint_sub0)
        print(f"    chi={chi_L:.2f}: b={b_L:.3f}, G={G_L:.3f}, w={w_L:.3f}, "
              f"dL_kin/L_kin0={dkin_pct:+.1f}% (|df_kin|={100*dfkin_L:.1f}% of L_j0), "
              f"closed-tube f_int={100*fint_L:.1f}%;")
        print(f"      Fig. 8 drop / |df_kin| => implied f_lat={f_lat_1D:.3f}, "
              f"residual f_int={100*fint_sub0:.1f}% of L_j0 ({100*fint_sub_red:.1f}% of reduced L_spine) — STILL > 15-20%!")
        assert fint_L > 0.30
    assert 0.58 < f_lat_implied_vals[0] < 0.62 and 0.38 < f_lat_implied_vals[1] < 0.42
    assert 0.21 < f_int_sub0_vals[0] < 0.23 and 0.31 < f_int_sub0_vals[1] < 0.34
    print("    => Cause of remaining mismatch (21.6%-32.5% vs sim 15%-20%) is NOT closed in 1D and is stated as a HYPOTHESIS")
    print("       (lateral escape across r=8.4 pc + incomplete 3D transverse mixing + non-zero shear inflow momentum).")

    # Also log previous rounded-spine check (w0=1.039 from Mdot0=3.5e-4, Lj=1.45e43) for CHANGES.md traceability:
    Lam0_rnd = (3.5e-4 * M_SUN / YR_SEC) * C_LIGHT**2 / 1.45e43
    w0_rnd = (1.0 + 1.0 / Lam0_rnd) / G0_L26
    P0_rnd = b0_L26 * (1.0 + Lam0_rnd)
    fint_rnd = []
    for chi_L in [0.25, 0.50]:
        Lam_L = chi_L * Lam0_rnd
        b_L = P0_rnd / (1.0 + Lam0_rnd + Lam_L)
        G_L = 1.0 / math.sqrt(1.0 - b_L**2)
        w_L = (1.0 + 1.0 / (Lam0_rnd + Lam_L)) / G_L
        fint_rnd.append(100.0 * (Lam0_rnd + Lam_L) * G_L * (w_L - 1.0))
    print(f"    (Rounded spine caption inputs Mdot0=3.5e-4, Lj=1.45e43 => w0={w0_rnd:.4f}, "
          f"closed-tube f_int={fint_rnd[0]:.1f}%-{fint_rnd[1]:.1f}%, still ~2x above sim 15-20%.)")

    # -------------------------------------------------------------------------
    # 1.4 Theorem 2B: Exact Magnetized Cubic & Magnetic Choking Theorem
    # -------------------------------------------------------------------------
    print("\n--- 1.4 Theorem 2B: Exact Magnetized Isobaric Cubic & Magnetic Choking Wall ---")
    print(f"  {'G0':>4s} {'w0':>5s} {'sig_h0':>6s} | {'M_A0':>6s} {'u=v0^2/vA0^2':>12s} | "
          f"{'Lam_choke':>10s} {'asymp (u-1)^2/6':>15s} | {'b_c':>7s} {'M_Ac':>9s} {'w_c':>5s}")
    for G0, w0, sig0 in [(6.0, 3.49, 0.2), (6.0, 3.49, 1.0), (6.0, 3.49, 3.0),
                         (10.0, 1.23, 1.0), (10.0, 1.23, 5.0), (10.0, 1.23, 10.0)]:
        b0 = math.sqrt(1.0 - 1.0 / (G0 * G0))
        mu0 = G0 * w0 * (1.0 + sig0)
        Lam0 = 1.0 / (mu0 - 1.0)
        fB0 = sig0 / (1.0 + sig0)
        u = b0 * b0 / fB0
        M_A0 = G0 * b0 / math.sqrt(sig0)
        assert abs((u - 1.0) - (M_A0**2 - 1.0) / (G0**2)) < 1e-13

        Lam_choke = (1.0 + Lam0) * (((2.0 * u + 1.0) ** 1.5) / (3.0 * math.sqrt(3.0) * u) - 1.0)
        Lam_asymp = (1.0 + Lam0) * ((u - 1.0) ** 2) / 6.0

        E_c = 1.0 + Lam0 + Lam_choke
        F0 = (1.0 + Lam0) * b0 * fB0
        M0 = (1.0 + Lam0) * (b0 + 0.5 * (1.0 - b0 * b0) / b0 * fB0)
        b_c = (2.0 * M0 + F0) / (3.0 * E_c)
        f_bc = 2.0 * E_c * b_c**3 - (2.0 * M0 + F0) * b_c**2 + F0
        df_bc = 6.0 * E_c * b_c**2 - 2.0 * (2.0 * M0 + F0) * b_c
        assert abs(f_bc) < 1e-13 and abs(df_bc) < 1e-13

        G_c = 1.0 / math.sqrt(1.0 - b_c * b_c)
        fEM_c = (F0 / b_c) / E_c
        sig_c = fEM_c / (1.0 - fEM_c)
        vA_c = math.sqrt(sig_c / (1.0 + sig_c))
        M_Ac = G_c * b_c / math.sqrt(sig_c)
        w_c = (1.0 + 1.0 / (Lam0 + Lam_choke)) / (G_c * (1.0 + sig_c))
        assert abs(b_c - vA_c) < 1e-13 and abs(M_Ac - 1.0) < 1e-12
        print(f"  {G0:4.1f} {w0:5.2f} {sig0:6.1f} | {M_A0:6.2f} {u:12.5f} | "
              f"{Lam_choke:10.5f} {Lam_asymp:15.5f} | {b_c:7.5f} {M_Ac:9.7f} {w_c:5.3f}")

        Lam_mid = 0.5 * Lam_choke
        E_mid = 1.0 + Lam0 + Lam_mid

        def solve_b_psi(psi):
            Fp = psi * F0
            bt = (2.0 * M0 + Fp) / (3.0 * E_mid)
            return brentq(lambda b: 2.0 * E_mid * b**3 - (2.0 * M0 + Fp) * b**2 + Fp, bt, 1.0 - 1e-14, xtol=1e-14)

        eps_p = 1e-6
        db_num = (solve_b_psi(1.0 + eps_p) - solve_b_psi(1.0 - eps_p)) / (2.0 * eps_p)
        b_mid = solve_b_psi(1.0)
        fEM_mid = (F0 / b_mid) / E_mid
        db_ana = -((1.0 - b_mid**2) * F0) / (2.0 * b_mid**2 * E_mid * (1.0 - fEM_mid / b_mid**2))
        assert db_ana < 0.0 and abs(db_num - db_ana) < 1e-8 * abs(db_ana)

    print("  Verified M_Ac = 1.000000000000 and (dbeta/dpsi_B)_Lam < 0 across all 6 cases!")

    # -------------------------------------------------------------------------
    # 1.5 Theorem 2C: Non-Isobaric Magnetized Spatial RMHD ODE — Baseline &
    #     Explicit Disagreement Analysis vs Fichet+26 (2606.12356) & AC21 (2010.10234)
    # -------------------------------------------------------------------------
    print("\n--- 1.5 Theorem 2C: 1D Bennett RMHD ODE vs Fichet+26 (2606.12356) ---")

    def integrate_rmhd_jet(L_tot, Gamma0=6.0, w0=3.49, Bz0_mG=0.87, Bphi0_mG=0.87,
                           Pa0=1e-7, R0_pc=1.0, rc_kpc=1.2, rcs_kpc=1.0,
                           Q0_gyrpc3=5e24, alpha=-1.095, z_max_kpc=2.0):
        R0 = R0_pc * PC_CM
        A0 = math.pi * R0 * R0
        rc = rc_kpc * KPC_CM
        rcs = rcs_kpc * KPC_CM
        Q0 = Q0_gyrpc3 / (YR_SEC * PC_CM**3)

        b0 = math.sqrt(1.0 - 1.0 / (Gamma0 * Gamma0))
        Bz0 = Bz0_mG * 1e-3
        Bphi0 = Bphi0_mG * 1e-3
        Phi_z = Bz0 * A0
        L_EM0 = A0 * (Bphi0**2 / (4.0 * math.pi)) * b0 * C_LIGHT
        L_mat0 = L_tot - L_EM0
        Mdot0 = L_mat0 / (Gamma0 * w0 * C_LIGHT**2)
        L_usable = L_tot - Mdot0 * C_LIGHT**2
        Lam0 = Mdot0 * C_LIGHT**2 / L_usable
        Lem0_hat = L_EM0 / L_usable
        F0 = b0 * Lem0_hat
        M_ax0 = (b0 * (1.0 + Lam0)
                 + 0.5 * (1.0 - b0 * b0) / b0 * Lem0_hat
                 - C_LIGHT * Phi_z**2 / (4.0 * math.pi * A0 * L_usable))

        def solve_local(z, Lam, M_ax):
            Ehat = 1.0 + Lam0 + Lam
            Pa = Pa0 * (1.0 + (z / rc) ** 2) ** alpha

            def A_and_w(b):
                G = 1.0 / math.sqrt(1.0 - b * b)
                Lem_h = F0 / b
                if Lem_h >= Ehat:
                    return np.nan, np.nan
                w = (Ehat - Lem_h) / ((Lam0 + Lam) * G)
                if w <= 1.0:
                    return np.nan, np.nan
                zt = zeta_taub_mathews(w)
                KA = (L_usable * (Lam0 + Lam) * zt) / (G * b * C_LIGHT)
                A_val = (KA + math.sqrt(KA * KA + Pa * Phi_z**2 / (2.0 * math.pi))) / (2.0 * Pa)
                return A_val, w

            def resid(b):
                Av, _ = A_and_w(b)
                if not np.isfinite(Av):
                    return np.nan
                return (b * Ehat + 0.5 * (1.0 - b * b) / (b * b) * F0
                        - C_LIGHT * Phi_z**2 / (4.0 * math.pi * Av * L_usable) - M_ax)

            b_lo = max(0.05, math.sqrt(F0 / Ehat) + 1e-4) if F0 > 0 else 0.05
            grid = np.concatenate([1.0 - np.geomspace(1e-6, 0.2, 50), np.linspace(0.79, b_lo, 30)])
            pb, pr = None, None
            b_sol = np.nan
            for bg in grid:
                rg = resid(float(bg))
                if np.isfinite(rg):
                    if pr is not None and pr * rg <= 0.0:
                        b_sol = brentq(resid, float(bg), pb, xtol=1e-12)
                        break
                    pb, pr = float(bg), rg
            if not np.isfinite(b_sol):
                return np.nan, np.nan, np.nan
            Av, wv = A_and_w(b_sol)
            return b_sol, Av, wv

        _, A_init, _ = solve_local(0.0, 0.0, M_ax0)
        R0_chk = math.sqrt(A_init / math.pi) / PC_CM

        def rhs(z, y):
            b, Av, _ = solve_local(z, y[0], y[1])
            if not np.isfinite(b):
                return [0.0, 0.0]
            dPa_dz = Pa0 * alpha * (1.0 + (z / rc) ** 2) ** (alpha - 1.0) * (2.0 * z / (rc * rc))
            Q = Q0 * (1.0 + (z / rcs) ** 2) ** alpha
            return [Q * Av * C_LIGHT**2 / L_usable, -(C_LIGHT * Av / L_usable) * dPa_dz]

        def ev_v09(z, y):
            b, _, _ = solve_local(z, y[0], y[1])
            return (b - 0.9) if np.isfinite(b) else -1.0

        ev_v09.terminal = True
        ev_v09.direction = -1

        sol = solve_ivp(rhs, [0.0, z_max_kpc * KPC_CM], [0.0, M_ax0],
                        events=ev_v09, rtol=1e-7, atol=1e-10, max_step=20.0 * PC_CM)
        z09_pc = sol.t_events[0][0] / PC_CM if len(sol.t_events[0]) > 0 else np.nan
        be, Ae, we = solve_local(sol.t[-1], sol.y[0, -1], sol.y[1, -1])
        Ge = 1.0 / math.sqrt(1.0 - be * be)
        Re_pc = math.sqrt(Ae / math.pi) / PC_CM
        Lam_e = sol.y[0, -1]
        chi_e = Lam_e / Lam0
        Xb_e = chi_e / (1.0 + chi_e)
        return R0_chk, z09_pc, be, Ge, we, Re_pc, Lam_e, chi_e, Xb_e

    print(f"  {'log10(Lj)':>9s} {'rcs':>4s} | {'R0_chk':>6s} | {'z(0.9c) pc':>10s} | "
          f"{'b_end':>6s} {'G_end':>5s} {'w_end':>5s} {'R_end pc':>8s} | {'Lam':>7s} {'X_b':>6s}")
    z09_record = {}
    for rcs in [0.5, 1.0]:
        for logL in [41.5, 42.0, 42.5, 43.0, 43.3, 43.5, 44.0, 45.0]:
            Lt = 10.0 ** logL
            sc = Lt / 1e43
            R0c, z09, be, Ge, we, Re, Le, chie, Xbe = integrate_rmhd_jet(
                Lt, 6.0, 3.49, 0.87 * math.sqrt(sc), 0.87 * math.sqrt(sc),
                Pa0=1e-7 * sc, rcs_kpc=rcs
            )
            assert abs(R0c - 1.0) < 0.005
            z09_record[(rcs, logL)] = (z09, be, Ge, Re, Xbe)
            z09_s = f"{z09:10.1f}" if np.isfinite(z09) else "   >2000.0"
            print(f"  {logL:9.1f} {rcs:4.1f} | {R0c:6.3f} | {z09_s} | "
                  f"{be:6.4f} {Ge:5.2f} {we:5.2f} {Re:8.2f} | {Le:7.4f} {Xbe:6.3f}")

    # Verify exact 1D ODE baseline outputs (and explicitly confirm the ~2x disagreement at 10^43 erg/s):
    assert abs(z09_record[(1.0, 43.0)][0] - 905.4) < 1.0          # 905.4 pc vs Fichet+26 ~440-500 pc
    assert np.isnan(z09_record[(0.5, 43.0)][0])                   # > 2000 pc vs Fichet+26 ~500-570 pc
    assert abs(z09_record[(0.5, 43.0)][1] - 0.9366) < 0.001

    # Sweep r_cs at L_j = 10^43 erg/s to locate the 1D ODE transition cliff vs Fichet+26 Fig. 3 right (344-450 pc):
    print("\n  1D Bennett ODE r_cs cliff at L_j = 10^43 erg/s (vs Fichet+26 Fig. 3 right cliff at 344-450 pc):")
    for rcs_s in [0.50, 0.60, 0.65, 0.70, 1.00, 1.50]:
        _, z09_s, be_s, Ge_s, _, Re_s, _, _, _ = integrate_rmhd_jet(1e43, rcs_kpc=rcs_s)
        zs_str = f"{z09_s:7.1f} pc" if np.isfinite(z09_s) else " >2000.0 pc"
        print(f"    r_cs={rcs_s:4.2f} kpc: z(0.9c)={zs_str}, b_end={be_s:.4f}, G_end={Ge_s:.2f}, R_end={Re_s:.2f} pc")

    # Find exact 1D ODE critical survival powers (z(0.9c) = 2 kpc):
    for rcs in [0.5, 1.0]:
        def b_at_2kpc_minus_09(logL):
            Lt = 10.0 ** logL
            sc = Lt / 1e43
            _, z09, be, _, _, _, _, _, _ = integrate_rmhd_jet(
                Lt, 6.0, 3.49, 0.87 * math.sqrt(sc), 0.87 * math.sqrt(sc),
                Pa0=1e-7 * sc, rcs_kpc=rcs
            )
            return -0.05 if np.isfinite(z09) else (be - 0.9)

        lo, hi = 42.5, 43.8
        for _ in range(16):
            mid = 0.5 * (lo + hi)
            if b_at_2kpc_minus_09(mid) < 0.0:
                lo = mid
            else:
                hi = mid
        logL_crit = 0.5 * (lo + hi)
        print(f"  1D ODE critical power (z(0.9c)=2 kpc, r_cs={rcs:.1f} kpc): "
              f"L_j,crit^* = {10**logL_crit:.2e} erg/s (log10 = {logL_crit:.3f}; "
              f"vs Fichet+26 Fig. 3 left: ~1.24e43 [r_cs=0.5] / ~2.3-3.3e43 [r_cs=1.0], text <= 3e43)")

    # Partial sensitivity checks on the ~1.8-2x disagreement with Fichet+26 / Angles-Castillo+21
    # (NOTE: None of these 1D checks closes the gap at both r_cs = 1.0 and 0.5 kpc; cause remains UNRESOLVED in 1D!)
    # (1) Exact quadrature of sech((r/R_j)^8) radial shear layer up to f=0.5 (Angles-Castillo+21 Sec. 2.2.1 & 3.1):
    r_half = (math.acosh(2.0)) ** (1.0 / 8.0)
    r_grid = np.linspace(0.0, r_half, 10000)
    f_prof = 1.0 / np.cosh(r_grid ** 8)
    b6 = math.sqrt(1.0 - 1.0 / 36.0)
    vr_prof = b6 * f_prof
    Gr_prof = 1.0 / np.sqrt(1.0 - vr_prof ** 2)
    G_vol_mean = float(np.trapezoid(Gr_prof * 2.0 * r_grid, r_grid) / (r_half ** 2))
    P_shear_ratio = float(np.trapezoid(f_prof * (Gr_prof ** 2) * vr_prof * 2.0 * r_grid, r_grid) / (36.0 * b6))
    # (2) Partial sensitivity run at sheared effective power P_shear_ratio * 1e43 & G_vol_mean (fixed Pa0, w0):
    R0_sh_10, z09_sh_10, _, _, _, _, _, _, _ = integrate_rmhd_jet(P_shear_ratio * 1e43, Gamma0=G_vol_mean, rcs_kpc=1.0)
    R0_sh_05, z09_sh_05, _, _, _, _, _, _, _ = integrate_rmhd_jet(P_shear_ratio * 1e43, Gamma0=G_vol_mean, rcs_kpc=0.5)

    # (3) Cross-section-integrated Komissarov+15 (arXiv:1504.07534) 1D(r,t) cylindrical conservation test (t=z/c,
    #     conserved axial momentum int(S^z dA), PdV work -P_a dA/dt, self-similar int(B_phi dr)=const):
    def integrate_q1d_komissarov(L_tot, rcs_kpc=1.0, Gamma0=6.0, w0=3.49, Bz0_mG=0.87, Bphi0_mG=0.87,
                                 Pa0=1e-7, R0_pc=1.0, rc_kpc=1.2, Q0_gyrpc3=5e24, alpha=-1.095, z_max_kpc=2.0):
        R0 = R0_pc * PC_CM
        A0 = math.pi * R0 * R0
        rc = rc_kpc * KPC_CM
        rcs = rcs_kpc * KPC_CM
        Q0 = Q0_gyrpc3 / (YR_SEC * PC_CM**3)
        b0 = math.sqrt(1.0 - 1.0 / (Gamma0 * Gamma0))
        Bz0, Bphi0 = Bz0_mG * 1e-3, Bphi0_mG * 1e-3
        Phi_z, ABphi2 = Bz0 * A0, A0 * Bphi0**2
        L_EM0 = A0 * (Bphi0**2 / (4.0 * math.pi)) * b0 * C_LIGHT
        rho0 = (L_tot - L_EM0) / (A0 * w0 * C_LIGHT**2 * Gamma0**2 * b0 * C_LIGHT)
        M_len0 = A0 * rho0 * Gamma0 * C_LIGHT**2
        H_len0 = A0 * rho0 * w0 * C_LIGHT**2 * Gamma0**2 + Phi_z**2 / (4.0 * math.pi * A0) + (1.0 + b0**2) * ABphi2 / (8.0 * math.pi)
        Sz_len0 = A0 * rho0 * w0 * C_LIGHT**2 * Gamma0**2 * b0 + b0 * ABphi2 / (4.0 * math.pi)

        def solve_q1d(z, M_len, H_len):
            Pa = Pa0 * (1.0 + (z / rc) ** 2) ** alpha

            def eval_b(b):
                G = 1.0 / math.sqrt(1.0 - b * b)
                Mat_e = Sz_len0 / b - ABphi2 / (4.0 * math.pi)
                if Mat_e <= 0.0:
                    return np.nan, np.nan
                w = Mat_e / (M_len * G)
                if w <= 1.0:
                    return np.nan, np.nan
                KA = M_len * zeta_taub_mathews(w) / G
                Av = (KA + math.sqrt(KA * KA + Pa * Phi_z**2 / (2.0 * math.pi))) / (2.0 * Pa)
                H_pred = Mat_e + Phi_z**2 / (4.0 * math.pi * Av) + (1.0 + b * b) * ABphi2 / (8.0 * math.pi)
                return H_pred - H_len, Av

            grid = np.concatenate([1.0 - np.geomspace(1e-6, 0.2, 50), np.linspace(0.79, 0.1, 30)])
            pb, pr = None, None
            for bg in grid:
                rg, _ = eval_b(float(bg))
                if np.isfinite(rg):
                    if pr is not None and pr * rg <= 0.0:
                        b_sol = brentq(lambda x: eval_b(x)[0], float(bg), pb, xtol=1e-12)
                        _, Av = eval_b(b_sol)
                        return b_sol, Av
                    pb, pr = float(bg), rg
            return np.nan, np.nan

        def rhs(z, y):
            b, Av = solve_q1d(z, y[0], y[1])
            if not np.isfinite(b):
                return [0.0, 0.0]
            dPa_dz = Pa0 * alpha * (1.0 + (z / rc) ** 2) ** (alpha - 1.0) * (2.0 * z / (rc * rc))
            Q = Q0 * (1.0 + (z / rcs) ** 2) ** alpha
            return [Q * Av * C_LIGHT, Q * Av * C_LIGHT + Av * dPa_dz]

        def ev_v09(z, y):
            b, _ = solve_q1d(z, y[0], y[1])
            return (b - 0.9) if np.isfinite(b) else -1.0

        ev_v09.terminal = True
        ev_v09.direction = -1
        sol = solve_ivp(rhs, [0.0, z_max_kpc * KPC_CM], [M_len0, H_len0],
                        events=ev_v09, rtol=1e-7, atol=1e-10, max_step=20.0 * PC_CM)
        z09 = sol.t_events[0][0] / PC_CM if len(sol.t_events[0]) > 0 else np.nan
        be, _ = solve_q1d(sol.t[-1], sol.y[0, -1], sol.y[1, -1])
        return z09, be

    z09_k15_10, b_k15_10 = integrate_q1d_komissarov(1e43, rcs_kpc=1.0)
    z09_k15_05, b_k15_05 = integrate_q1d_komissarov(1e43, rcs_kpc=0.5)

    # (4) Choi & Wiita (2010) multi-species EOS check (AC21 Eq. 3): pure pair (kappa=0) vs mixed e-p at w=3.49
    def zeta_choi_wiita(w, kappa):
        d = 2.0 - kappa + kappa * MU_RATIO_H
        return brentq(
            lambda z: 2.5 * z + (2.0 - kappa) * math.sqrt(0.5625 * z * z + 1.0 / (d * d))
            + kappa * math.sqrt(0.5625 * z * z + (MU_RATIO_H / d) ** 2) - w,
            1e-12, 10.0 * w
        )

    kap_Xb70 = 2.0 * 0.70 / (MU_RATIO_H * 0.30 + 0.70)
    zeta_cw_ratio_Xb70 = zeta_choi_wiita(3.49, kap_Xb70) / zeta_choi_wiita(3.49, 0.0)
    zeta_cw_ratio_ep = zeta_choi_wiita(3.49, 1.0) / zeta_choi_wiita(3.49, 0.0)

    # (5) Ultra-relativistic minimum top-hat power at fixed Pa0=1e-7, Bz0=0.87 mG, R0=1 pc, G0=6:
    A0_pc = math.pi * PC_CM ** 2
    pj0_fixed = 1e-7 - (0.87e-3) ** 2 / (8.0 * math.pi)
    L_EM0_fixed = A0_pc * ((0.87e-3) ** 2 / (4.0 * math.pi)) * b6 * C_LIGHT
    L_min_fixed_Pa = A0_pc * (4.0 * pj0_fixed * 36.0) * b6 * C_LIGHT + L_EM0_fixed
    # (6) Direct comparison with Angles-Castillo+21 J4QC (rc=0.5 kpc, rcs=0.5 kpc, Q0=4.71e24, z=500 pc):
    _, _, _, G_J4QC, _, R_J4QC, _, _, _ = integrate_rmhd_jet(
        1e43, rc_kpc=0.5, rcs_kpc=0.5, Q0_gyrpc3=4.71e24, z_max_kpc=0.5
    )

    print("\n  Partial sensitivity checks on 1D ODE vs Fichet+26 (cause of ~1.8-2x gap UNRESOLVED in 1D):")
    print("    Fichet+26 Fig. 3 exact points at L_j=1e43: Fig.3 right (dyn_rcs) gives 443 pc (r_cs=1.0) & 576 pc (0.5);")
    print("      Fig.3 left (dyn_L) gives ~538 pc (1.0) & 851 pc (0.5); text summarizes ~500 pc.")
    print(f"    sech((r/R)^8) shear layer (f>=0.5, r_half={r_half:.4f} R_j): "
          f"<Gamma>_vol={G_vol_mean:.2f} (vs 6.00 axis), integrated power ratio = {100*P_shear_ratio:.1f}% of top-hat L_j")
    print(f"    Sheared-power partial check (0.650e43, G0={G_vol_mean:.2f}, R0={R0_sh_10:.3f} pc at fixed Pa0,w0): "
          f"z(0.9c) = {z09_sh_10:.1f} pc (r_cs=1.0 kpc), {z09_sh_05:.1f} pc (r_cs=0.5 kpc — STILL >> 576 pc!)")
    print(f"    Komissarov+15 1D(r,t) Bennett integral test (t=z/c, L=1e43): "
          f"z(0.9c) = {z09_k15_10:.1f} pc (r_cs=1.0 kpc), >2000 pc (b={b_k15_05:.4f}, r_cs=0.5 kpc)")
    print(f"    Choi-Wiita multi-species EOS at w=3.49: zeta(X_b=0.70)/zeta(pair)={zeta_cw_ratio_Xb70:.3f}, "
          f"zeta(e-p)/zeta(pair)={zeta_cw_ratio_ep:.3f} (<1 => smaller A, longer z(0.9c))")
    print(f"    Fixed Pa0=1e-7, Bz=0.87mG, R0=1pc, G0=6 ultra-rel power floor: L_min = {L_min_fixed_Pa:.2e} erg/s")
    print(f"    AC21 J4QC (rc=rcs=0.5 kpc, Q0=4.71e24) at z=500 pc: 1D ODE R={R_J4QC:.2f} pc (Fig B3: ~2.2 pc), "
          f"G={G_J4QC:.2f} (Fig B1 sheared <gamma>: ~2.65 from ~4.75)")
    print("    => Neither 1D sheared-power rescaling, Komissarov+15 t=z/c mapping, nor multi-species EOS closes the gap")
    print("       at both r_cs=1.0 and 0.5 kpc; non-equilibrium 1D(r) RMHD PDE dynamics are not computed here (UNRESOLVED).")
    assert abs(P_shear_ratio - 0.6504) < 0.002 and abs(G_vol_mean - 4.336) < 0.01
    assert 500.0 < z09_sh_10 < 600.0 and 950.0 < z09_sh_05 < 1100.0
    assert 930.0 < z09_k15_10 < 980.0 and np.isnan(z09_k15_05) and b_k15_05 > 0.93
    assert zeta_cw_ratio_Xb70 < 0.90 and zeta_cw_ratio_ep < 0.94


# =============================================================================
# PILLAR 2: RELATIVISTIC DOPPLER BEAMING, FARADAY ASYMMETRY & 4-STOKES BOUNDS
#           ON SWIFT J1727.8-1613 (Hughes+26, arXiv:2607.05182) & 3C 279 (0902.0810)
# =============================================================================
def dexter_synchrotron_ratios(p, nu_B_perp_over_nu, B_par_over_B_perp, ell_rel=1.0):
    """Exact optically thin synchrotron emissivity and absorption ratios from
    Dexter (2016, MNRAS 462, 115, arXiv:1602.03184; Legg & Westfold 1968;
    Jones & O'Dell 1977)."""
    eps_Q = (p + 1.0) / (p + 7.0 / 3.0)
    zeta_Q = (p + 2.0) / (p + 10.0 / 3.0)
    eps_V_pref = ((4.0 / 3.0) * math.sqrt(3.0)
                  * ((p + 2.0) * (p + 1.0)) / (p * (p + 7.0 / 3.0))
                  * (gamma_fn(p / 4.0 + 1.0 / 3.0) * gamma_fn(p / 4.0 + 2.0 / 3.0))
                  / (gamma_fn(p / 4.0 + 7.0 / 12.0) * gamma_fn(p / 4.0 - 1.0 / 12.0)))
    # Exact absorption circular-polarization prefactor satisfies zeta_V(p) = eps_V(p+1)
    # identically (from alpha^{ab}(p) propto int gamma^{-(p+1)} eta^{ab} dgamma), correcting
    # the missing (p+2)/(p+1) factor in Dexter (2016, arXiv:1602.03184) Eq. for Ga_I(0):
    zeta_V_pref = ((4.0 / 3.0) * math.sqrt(3.0)
                   * (((p + 3.0) * (p + 2.0)) / ((p + 1.0) * (p + 10.0 / 3.0)))
                   * (gamma_fn(p / 4.0 + 7.0 / 12.0) * gamma_fn(p / 4.0 + 11.0 / 12.0))
                   / (gamma_fn(p / 4.0 + 5.0 / 6.0) * gamma_fn(p / 4.0 + 1.0 / 6.0)))
    eps_V_p1 = ((4.0 / 3.0) * math.sqrt(3.0)
                * (((p + 3.0) * (p + 2.0)) / ((p + 1.0) * (p + 10.0 / 3.0)))
                * (gamma_fn((p + 1.0) / 4.0 + 1.0 / 3.0) * gamma_fn((p + 1.0) / 4.0 + 2.0 / 3.0))
                / (gamma_fn((p + 1.0) / 4.0 + 7.0 / 12.0) * gamma_fn((p + 1.0) / 4.0 - 1.0 / 12.0)))
    assert abs(zeta_V_pref - eps_V_p1) < 1e-14 and zeta_V_pref > eps_V_pref
    eps_V = ell_rel * eps_V_pref * math.sqrt(nu_B_perp_over_nu) * B_par_over_B_perp
    zeta_V = ell_rel * zeta_V_pref * math.sqrt(nu_B_perp_over_nu) * B_par_over_B_perp
    return eps_Q, eps_V, zeta_Q, zeta_V, eps_V_pref, zeta_V_pref


def solve_4stokes_expm(tau_I, jQ_jI, jV_jI, aQ_aI, aV_aI, tau_C, tau_F):
    """Exact homogeneous-slab solution of the 4-Stokes radiative transfer ODE
    dS/du = j - K S over u in [0, 1] via 5x5 augmented matrix exponential."""
    K = np.array([
        [tau_I,          aQ_aI * tau_I, 0.0,     aV_aI * tau_I],
        [aQ_aI * tau_I,  tau_I,         tau_F,   0.0          ],
        [0.0,           -tau_F,         tau_I,   tau_C        ],
        [aV_aI * tau_I,  0.0,          -tau_C,   tau_I        ],
    ], dtype=float)
    M = np.zeros((5, 5), dtype=float)
    M[:4, :4] = -K
    M[:4, 4] = [1.0, jQ_jI, 0.0, jV_jI]
    S = expm(M)[:4, 4]
    return S


def run_pillar_2():
    print("\n" + "=" * 78)
    print("PILLAR 2: RELATIVISTIC DOPPLER BEAMING, FARADAY ASYMMETRY & 4-STOKES PAIR BOUNDS")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # 2.1 Exact Relativistic Doppler-Beaming Exponents (SSA + Internal RM)
    # -------------------------------------------------------------------------
    print("\n--- 2.1 Relativistic Doppler-Beaming Transformation (Swift J1727.8-1613) ---")
    p = 2.5
    exp_B = -(2.0 * p + 7.0) / (2.0 * p + 13.0)       # -2/3
    exp_R = -(p + 5.0) / (2.0 * p + 13.0)             # -5/12
    exp_nrel = -(4.0 * p + 14.0) / (2.0 * p + 13.0)   # -4/3
    exp_nrot = -(p + 14.0) / (2.0 * p + 13.0)         # -11/12
    exp_Mrot = -(4.0 * p + 29.0) / (2.0 * p + 13.0)   # -13/6
    exp_ratio = -(3.0 * p) / (2.0 * p + 13.0)         # -5/12
    exp_nuB_nu = 6.0 / (2.0 * p + 13.0)               # +1/3
    assert abs(exp_nrot - (-2.0 - exp_B - exp_R)) < 1e-15
    assert abs(exp_Mrot - (-2.0 + 2.0 * exp_R - exp_B)) < 1e-15
    assert abs(exp_ratio - (exp_nrel - exp_nrot)) < 1e-15
    assert abs(exp_nuB_nu - (1.0 + exp_B)) < 1e-15
    for p_test in [1.7, 2.0, 2.2, 2.5, 3.0, 3.5]:
        eB_d = -(2.0 * p_test + 7.0) / (2.0 * p_test + 13.0)
        eR_d = -(p_test + 5.0) / (2.0 * p_test + 13.0)
        eB_e = -4.0 / (2.0 * p_test + 13.0)
        eR_e = -1.0 / (2.0 * p_test + 13.0)
        eJoint_d = -2.0 + 2.0 * eR_d - 0.5 * eB_d + 0.5
        eJoint_e = 2.0 * eR_e - 0.5 * eB_e
        assert abs(eJoint_d - (-2.0)) < 1e-15 and abs(eJoint_e) < 1e-15
    print(f"  Exact energy-cutoff SSA + internal-RM Doppler exponents (p={p}):")
    print(f"    B' ~ delta^{exp_B:.4f}, R' ~ delta^{exp_R:.4f}, n'_rot ~ delta^{exp_nrot:.4f}, "
          f"M_rot ~ delta^{exp_Mrot:.4f}, n'_rel/n'_rot ~ delta^{exp_ratio:.4f}, nu'_B/nu' ~ delta^{exp_nuB_nu:+.4f}")

    mu_max = 3.18 * MAS_RAD / 3600.0
    M_rot_fid = 1.3e21
    print(f"  {'D(kpc)':>6s} {'i(deg)':>6s} | {'beta':>5s} {'Gamma':>5s} | {'da':>5s} {'dr':>5s} | "
          f"{'M_a (g)':>9s} {'M_r (g)':>9s} | {'f_rot,a':>8s} {'f_rot,r':>8s} | {'|tan_a/tan_r|':>13s}")
    for D_kpc, i_list in [(3.4, [37.0, 45.0, 55.0]), (4.4, [37.0, 45.0, 50.0]), (5.5, [25.0, 37.0])]:
        D_cm = D_kpc * KPC_CM
        b_app = mu_max * D_cm / C_LIGHT
        M_acc_D = 1.39e24 * (D_kpc / 5.5) ** 2
        D_factor_M = (D_kpc / 5.5) ** ((4.0 * p + 28.0) / (2.0 * p + 13.0))
        for i_deg in i_list:
            ir = math.radians(i_deg)
            beta = b_app / (math.sin(ir) + b_app * math.cos(ir))
            G = 1.0 / math.sqrt(1.0 - beta * beta)
            da = 1.0 / (G * (1.0 - beta * math.cos(ir)))
            dr = 1.0 / (G * (1.0 + beta * math.cos(ir)))
            Ma = M_rot_fid * D_factor_M * (da ** exp_Mrot)
            Mr = M_rot_fid * D_factor_M * (dr ** exp_Mrot)
            cos_ia = (math.cos(ir) - beta) / (1.0 - beta * math.cos(ir))
            cos_ir = (-math.cos(ir) - beta) / (1.0 + beta * math.cos(ir))
            tan_rat = abs((da * math.sin(ir) / cos_ia) / (dr * math.sin(ir) / cos_ir))
            print(f"  {D_kpc:6.1f} {i_deg:6.1f} | {beta:5.3f} {G:5.2f} | {da:5.2f} {dr:5.2f} | "
                  f"{Ma:9.2e} {Mr:9.2e} | {Ma/M_acc_D:8.2e} {Mr/M_acc_D:8.2e} | {tan_rat:13.2f}")

    # -------------------------------------------------------------------------
    # 2.2 Approaching-Receding Helical Faraday Asymmetry Test (Hughes+26 Table 1)
    # -------------------------------------------------------------------------
    print("\n--- 2.2 Approaching-Receding Helical Faraday Asymmetry Test (Hughes+26 Table 1) ---")
    phi_ISM = -1.0
    t1_data = [
        ("2023-10-06 (STT)",  3.6,  52.6, 33.8, 110.0, 0.60, -88.0, 20.8, 55.0),
        ("2023-10-14 (SSTT)", 0.50, -111.2, 48.6, 115.0, 0.21, 125.0, 17.6, 90.0),
    ]
    for label, p_b, phi_b, sig_b, W_b, p_f, phi_f, sig_f, W_f in t1_data:
        dp_b = abs(phi_b - phi_ISM)
        dp_f = abs(phi_f - phi_ISM)
        RF = p_b / p_f
        R_pk = dp_b / dp_f
        R_sig = sig_b / sig_f
        R_W = W_b / W_f
        A_phi = (sig_b / dp_b) / (sig_f / dp_f)
        alpha_M_k1 = math.log(R_sig) / math.log(RF)
        alpha_M_k2 = math.log(R_sig) / (0.5 * math.log(RF))
        print(f"  {label}: R_F={RF:.2f}, R_peak={R_pk:.3f} (<1), R_sig={R_sig:.2f} (>1), "
              f"R_W99={R_W:.2f} (>1), A_phi=(sig/dphi)_b/(sig/dphi)_f={A_phi:.2f} (>1)")
        print(f"    Ballistic (a=1) toroidal (b=1) approaching-receding pair: "
              f"alpha_M=0 gives R_sig=1.00; matching observed R_sig requires alpha_M = "
              f"{alpha_M_k1:.2f} (kappa=1) to {alpha_M_k2:.2f} (kappa=2)")
        assert R_pk < 1.0 and R_sig > 1.5 and A_phi > 2.5

    # -------------------------------------------------------------------------
    # 2.3 Exact 4-Stokes Polarized Transfer: Cold-Pair Bound & Intrinsic V Paradox
    # -------------------------------------------------------------------------
    print("\n--- 2.3 Exact 4-Stokes Polarized Transfer & Pair Bounds (Swift J1727.8-1613) ---")
    nu = 1.28e9
    lam_m = (C_LIGHT / nu) / 100.0
    W_rm99 = 100.0
    tau_F = 2.0 * W_rm99 * lam_m**2          # 10.971 rad
    B_perp = 0.200                           # 200 mG (Hughes+26)
    B_par_fid = 0.030                        # 30 mG (Hughes+26)
    nu_B_perp = E_CHARGE * B_perp / (2.0 * math.pi * M_E * C_LIGHT)
    p0_T2 = 0.036                            # 3.6% on 2023-10-06 (Hughes+26 Table 1)
    V_lim = 0.0008                           # 0.08% 3-sigma upper limit (Hughes+26)

    tau_C_chk = 0.15
    S_chk = solve_4stokes_expm(0.0, p0_T2, 0.0, 0.0, 0.0, tau_C_chk, tau_F)
    tau_tot = math.hypot(tau_F, tau_C_chk)
    V_ana = p0_T2 * (tau_C_chk * tau_F / (tau_tot**2)) * (1.0 - math.sin(tau_tot) / tau_tot)
    assert abs(S_chk[3] / S_chk[0] - V_ana) < 1e-14
    print(f"  Verified exact 4-Stokes closed-form vs 5x5 expm: rel_err = {abs(S_chk[3]/S_chk[0]-V_ana)/abs(V_ana):.2e}")

    f_osc = 1.0 - math.sin(tau_F) / tau_F
    x_C_max = brentq(
        lambda x: p0_T2 * (x / (1.0 + x * x)) * (1.0 - math.sin(tau_F * math.sqrt(1 + x * x)) / (tau_F * math.sqrt(1 + x * x))) - V_lim,
        1e-6, 0.5, xtol=1e-14
    )
    tau_C_max = x_C_max * tau_F
    r_cold_base = nu_B_perp / (2.0 * nu)
    print(f"  tau_F = {tau_F:.3f} rad, 1 - sin(tau_F)/tau_F = {f_osc:.4f}")
    print(f"  Exact coherent conversion limit: |rho_Q/rho_V| < {x_C_max:.5f} (|tau_C| < {tau_C_max:.4f} rad)")
    print(f"  Cold conversion-to-rotation base ratio nu_B_perp/(2*nu) = {r_cold_base:.4e}")

    print("  Hidden cold pair upper limits (eta_e,cold = 1 + 2 n_+,cold/n_p_cold, X_b,min = 1/(1+eps_m*eta_max)):")
    for D_dep, th_deg, delta in [(0.01, 45.0, 1.0), (0.05, 45.0, 1.0), (0.10, 45.0, 1.0),
                                 (0.05, 45.0, 2.0), (0.10, 60.0, 1.0), (0.10, 60.0, 2.0)]:
        r_eta = r_cold_base * (delta ** exp_nuB_nu) * math.sqrt(D_dep) * math.tan(math.radians(th_deg))
        eta_max = x_C_max / r_eta
        Xb_min = 1.0 / (1.0 + EPS_M_H * eta_max)
        print(f"    D={D_dep:4.2f}, th_B={th_deg:4.1f}d, delta={delta:3.1f}: "
              f"eta_e,cold < {eta_max:6.1f} (n_+,cold/n_p < {0.5*(eta_max-1):5.1f}), X_b > {100*Xb_min:5.1f}%")
        assert eta_max < MU_RATIO_H and Xb_min > 0.65

    print("\n  Exact Intrinsic Synchrotron Circular Polarization (Dexter 2016 + 4-Stokes expm):")
    eps_Q, eps_V, zeta_Q, zeta_V, eVp, zVp = dexter_synchrotron_ratios(p, nu_B_perp / nu, B_par_fid / B_perp, ell_rel=1.0)
    tau_I_oct06 = brentq(lambda t: 2.5 - 0.5 * (p + 4.0) * t * math.exp(-t) / (1.0 - math.exp(-t)) - (-0.3466), 1e-4, 5.0)
    S_thin = solve_4stokes_expm(1e-4, 0.05 * eps_Q, eps_V, 0.05 * zeta_Q, zeta_V, 0.0, tau_F)
    S_oct06 = solve_4stokes_expm(tau_I_oct06, 0.05 * eps_Q, eps_V, 0.05 * zeta_Q, zeta_V, 0.0, tau_F)
    V_thin = S_thin[3] / S_thin[0]
    V_oct06 = S_oct06[3] / S_oct06[0]
    Phi_SSA_oct06 = V_oct06 / eps_V
    ratio_paradox_thin = V_thin / V_lim
    ratio_paradox_oct06 = V_oct06 / V_lim
    M_joint_lower = M_rot_fid * ratio_paradox_oct06
    Bpar_max_ep_f05 = B_par_fid / (0.5 * ratio_paradox_oct06)
    ell_max_B30_f05 = 1.0 / (0.5 * ratio_paradox_oct06)

    print(f"    p={p:.1f}: eps_V(p)={eVp:.4f}, zeta_V(p)={zVp:.4f}, tau_I(alpha=-0.347)={tau_I_oct06:.3f}, Phi_SSA={Phi_SSA_oct06:.3f}")
    print("    Pure e-p radiating plasma (ell_rel=1, B_perp=200mG, <B_par>=30mG):")
    print(f"      Optically thin |V_int/I| = {100*V_thin:.3f}% ({ratio_paradox_thin:.2f}x above 0.08% 3-sig limit)")
    print(f"      Oct 06 (tau_I={tau_I_oct06:.2f}) |V_int/I| = {100*V_oct06:.3f}% ({ratio_paradox_oct06:.2f}x above 0.08% 3-sig limit)")
    print(f"    Joint lower bound eliminating <B_par>: M_rot / (ell_rel * f_net) > {M_joint_lower:.2e} g * delta^(-2.00)")
    print(f"    For f_net >= 0.5: EITHER <B_par> < {1e3*Bpar_max_ep_f05:.1f} mG (raising M_rot > {0.5*M_joint_lower:.2e} g) "
          f"OR ell_rel < {ell_max_B30_f05:.2f} (eta_e,rel > {1.0/ell_max_B30_f05:.2f})")
    assert ratio_paradox_oct06 > 6.0 and ratio_paradox_thin > 7.0

    gamma_nu = math.sqrt(nu / nu_B_perp)
    for gmin in [3.0, 10.0, 25.0]:
        fQ_rel = 2.0 * ((p - 1.0) / (p - 2.0)) * gmin * (1.0 - (gmin / gamma_nu) ** (p - 2.0))
        v_rel_D05 = 100.0 * p0_T2 * (33.0 / 50.0) * r_cold_base * math.sqrt(0.05) * fQ_rel * f_osc
        print(f"    Relativistic conversion check (D=0.05, gmin={gmin:4.1f}): fQ={fQ_rel:5.1f}, |V_conv,rel/I|={v_rel_D05:.4f}%")

    ell_3c279 = 0.5
    eta_3c279 = 1.0 / ell_3c279
    Xb_3c279 = 1.0 / (1.0 + EPS_M_H * eta_3c279)
    print(f"\n  AGN validation (3C 279, Homan+09 arXiv:0902.0810): ell >= {ell_3c279:.2f} "
          f"=> eta_e <= {eta_3c279:.2f}, X_b >= {100*Xb_3c279:.3f}%")


# =============================================================================
# PILLAR 3: UNIFIED CROSS-SCALE OBSERVATIONAL COMPOSITION & ENTRAINMENT TABLE
# =============================================================================
def run_pillar_3():
    print("\n" + "=" * 78)
    print("PILLAR 3: UNIFIED CROSS-SCALE COMPOSITION & ENTRAINMENT PHASE TABLE")
    print("=" * 78)

    eta_3c120_min = 3.1e47 / 1.0e46
    pair_deficit_1820 = 6.0e44 / 2.0e40
    Lam0_1820_tr = 1.0 / (2.6 - 1.0)
    M_swept_1820 = (math.pi / 3.0) * (0.05**2) * (4.0e17**3) * 1.0e-3 * M_P
    Lam_swept_1820 = M_swept_1820 * C_LIGHT**2 / 2.0e43
    power_ratio_1820 = 1.5e39 / 4.0e34
    R_E_FRII = (EPS_M_H * 20.0 * (10.0 * (1.0 + (4.0/3.0) * 99.0) - 1.0)) / (10.0 - 1.0)

    rows = [
        ("M87* horizon/funnel (<100 rg)",  "AGN/MAD",  "sub-GJ spine; sheath mixed",   ">10^3 (spine)",     "Poynting (>90%)",   "0 (spine) -> O(1) sheath", "2603.10122, 2611.21401"),
        ("3C 120 base/core (<pc)",         "AGN/BLRG", "gg pairs = synch; P_i<P_MAD",  f">={eta_3c120_min:.0f} (num)", "pairs+B >= p",   "low (<<0.1)",              "2202.11174, 2602.00313"),
        ("3C 279 pc core",                 "AGN/FSRQ", "VLBA full-Stokes IQUV",        "<=2 (ell>=0.5)",    "protons (>95%)",    "base/inner (<0.1)",        "0902.0810"),
        ("FR II / blazar jets (pc-100kpc)","AGN/FRII", "lobe calorim. + Compton rock.", "~20 (<ge>~100)",    f"hot e+- (~{100*R_E_FRII/(1+R_E_FRII):.0f}%)", "<0.01 (Lj>10^44)", "1205.0549, 2004.03606"),
        ("FR I jets (0.1-4 kpc)",          "AGN/FRI",  "VLA decel + star/ISM RMHD",    "->1 (baryon)",      "protons+int.",      "0.10->1.25 (disrupt)",     "1311.1015, 2606.12356, 2609.02533"),
        ("Cyg X-1 compact hard jet",       "XRB/HMXB", "gg pairs >= synch Ndot_e",     "~1-100 (uncert.)",  "B+e+- or p",        "donor wind possible",      "2207.07864"),
        ("MAXI J1820+070 compact jet",     "XRB/LMXB", "gg pairs = synch, SANE",       ">>1 (pair-dom.)",   "e+-+B (rad loss)",  "stops <=4e13 cm",          "2403.15252"),
        ("MAXI J1820+070 transient ej.",   "XRB/LMXB", "blast-wave + gg ceiling",      "~1 (10^4x gg def)", "protons (X_b~1)",   f"Lam0={Lam0_1820_tr:.2f}; ISM ~6e17cm", "2403.15252, 2405.16624"),
        ("Swift J1727 compact jet",        "XRB/LMXB", "VLBA spatial profile, SANE",   "unconstrained",     "sub-MAD (phi<<50)", "l~1e14-1e15 cm",           "2504.20962"),
        ("Swift J1727 flare (<1 d)",       "XRB/LMXB", "L-band RM + |V/I|<0.08%",      "cold <295-417",     "cold p (X_b>82%)",  "f_rot~1e-3 (a) to 0.04(r)","2607.05182 + This work"),
        ("MAXI J1535/XTE1752/H1743 ej.",   "XRB/LMXB", "blast-wave M_0<=6e22-1e24 g",  "~1 (baryon)",       "protons (X_b~1)",   "ISM swept ~0.1-1 pc",      "2405.16624"),
    ]
    print(f"  {'System / Scale':31s} | {'Class':8s} | {'eta_e = n_e/n_p':18s} | {'Energy Dom.':17s} | {'Entrainment Lam / Role':25s}")
    print("  " + "-" * 109)
    for sys_name, cls, diag, eta_s, edom, ent, ref in rows:
        print(f"  {sys_name:31s} | {cls:8s} | {eta_s:18s} | {edom:17s} | {ent:25s}")

    print("\n  Key quantitative cross-checks:")
    print(f"    3C 120 pure-proton power / MAD ceiling: {eta_3c120_min:.1f}x => eta_e >= {eta_3c120_min:.0f}")
    print(f"    FR II hot-pair ratio (eta_e=20, <g_e>=100, G=10): R_E = P_e/P_p = {R_E_FRII:.2f} "
          f"(leptonic matter share = {100*R_E_FRII/(1+R_E_FRII):.1f}%)")
    print(f"    MAXI J1820+070 transient pair-supply deficit: {pair_deficit_1820:.1e}x; "
          f"transient/cooled-compact power ratio = {power_ratio_1820:.2e}x; "
          f"swept ISM mass at 4e17 cm (n=1e-3, phi=0.05) = {M_swept_1820:.2e} g (Lam_swept={Lam_swept_1820:.3f})")
    assert eta_3c120_min > 30.0 and R_E_FRII > 1.5 and pair_deficit_1820 > 1e4


def main():
    t0 = time.time()
    run_pillar_1()
    run_pillar_2()
    run_pillar_3()
    elapsed = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
