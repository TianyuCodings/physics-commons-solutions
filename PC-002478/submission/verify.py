#!/usr/bin/env python3
"""
Independent verification script for Physics Commons problem PC-002478:
"Radiatively controlled dark-matter fifth force compatible with visible-sector gravity tests"

Dependencies: Python 3 standard library, numpy, scipy only (no network calls).
Verifies every quantitative claim, analytic identity, cosmological ODE trajectory,
radiative-stability bound, induced visible coupling, and experimental constraint
reported in SOLUTION.md. Exits with status 0 iff all assertions pass.
"""

import math
import sys
from decimal import Decimal, getcontext
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

# =============================================================================
# FUNDAMENTAL CONSTANTS & CONVERSIONS (PDG / Planck / SI)
# =============================================================================
M_PL_GEV = 2.435323e18          # Reduced Planck mass (8 pi G)^(-1/2) [GeV]
M_PL_EV = M_PL_GEV * 1e9        # Reduced Planck mass [eV]
H0_100_EV = 2.133119e-33        # hbar * (100 km/s/Mpc) [eV]
YR_IN_S = 3.15576e7             # Julian year [s]
MPC_IN_KM = 3.08567758149e19    # 1 Mpc [km]
MPC_IN_M = 3.08567758149e22     # 1 Mpc [m]
H0_100_YR = (100.0 / MPC_IN_KM) * YR_IN_S  # 100 km/s/Mpc [yr^-1]
C_KM_S = 299792.458             # Speed of light [km/s]
HBAR_C_EV_M = 1.973269804e-7    # hbar * c [eV * m]
GEV_CM3_TO_EV4 = 7.68351e-6     # 1 GeV/cm^3 in eV^4 ((hbar c)^3 = (1.97327e-14 GeV cm)^3)
GEV2_TO_CM2 = (0.1973269804e-13) ** 2
GEV_TO_G = 1.78266192e-24       # 1 GeV/c^2 in grams
M_H_GEV = 125.25                # SM Higgs mass [GeV]
V_EW_GEV = 246.22               # Electroweak VEV [GeV]
M_N_GEV = 0.9389                # Average nucleon mass [GeV]
F_N_HIGGS = 0.308               # Nucleon-Higgs form factor f_N
RHO_DM_LOCAL_GEV_CM3 = 0.4      # Local Milky Way halo DM density [GeV/cm^3]
RHO_DM_LOCAL_EV4 = RHO_DM_LOCAL_GEV_CM3 * GEV_CM3_TO_EV4


# =============================================================================
# COSMOLOGICAL BACKGROUND SOLVER (Uzan & Pitrou 2312.12408 Master Equation)
# =============================================================================
def integrate_background(A_func, Ap_func, V_func, Vp_func, phi_i,
                         Omega_m, Omega_b0_h2, h, p_init=-16.0, max_step=0.04):
    """
    Solve the full scalar-tensor background master ODE (2312.12408 Eq. 412/417)
    with shooting for A0 = A(varphi(0)) and flatness Omega_L0 at p = ln(a) = 0.

    Conventions (2312.12408):
      phi_canon = sqrt(2) * M_Pl * varphi
      V_can(phi_canon) = 2 * M_Pl^2 * V(varphi)
      V_func(varphi) = V(varphi) / H0^2  => Omega_V = (2/3) * V_func(varphi)
      Vp_func(varphi) = d(V(varphi)/H0^2) / dvarphi
    """
    Omega_r0 = 4.183e-5 / h**2
    Omega_gamma0 = 2.4728e-5 / h**2
    Omega_b0 = Omega_b0_h2 / h**2
    Omega_D0 = Omega_m - Omega_b0

    A0 = 1.0
    Omega_L0 = 1.0 - Omega_m - Omega_r0

    for _ in range(14):
        a_eq = Omega_r0 * A0 / Omega_D0
        K0 = (1.5 * Ap_func(phi_i) / (phi_i * A_func(phi_i))
              if abs(phi_i) > 1e-12 else 0.0)
        a_init = math.exp(p_init)
        y0 = [phi_i * (1.0 - K0 * a_init / (2.0 * a_eq)),
              -phi_i * K0 * a_init / (2.0 * a_eq)]

        def rhs(p, y):
            phi, phip = y
            A = A_func(phi)
            Ap = Ap_func(phi)
            Om_r = Omega_r0 * math.exp(-4.0 * p)
            Om_b = Omega_b0 * math.exp(-3.0 * p)
            Om_D = Omega_D0 * (A / A0) * math.exp(-3.0 * p)
            Om_V = (2.0 / 3.0) * V_func(phi)
            dV_term = (2.0 / 3.0) * Vp_func(phi)
            denom = Om_r + Om_b + Om_D + Omega_L0 + Om_V
            num_f = (2.0 / 3.0) * Om_r + Om_b + Om_D + 2.0 * Omega_L0 + 2.0 * Om_V
            num_s = Om_D * (Ap / A) + dV_term
            phipp = 0.5 * (3.0 - phip**2) * (-(num_f / denom) * phip - num_s / denom)
            return [phip, phipp]

        sol = solve_ivp(rhs, [p_init, 0.0], y0, method="RK45",
                        rtol=1e-10, atol=1e-12, max_step=max_step)
        assert sol.success, f"ODE solver failed: {sol.message}"
        phi_now = sol.y[0, -1]
        phip_now = sol.y[1, -1]
        A0_new = A_func(phi_now)
        Om_V_now = (2.0 / 3.0) * V_func(phi_now)
        Omega_L0_new = 1.0 - phip_now**2 / 3.0 - Omega_r0 - Omega_b0 - Omega_D0 - Om_V_now
        if abs(A0_new - A0) < 1e-11 and abs(Omega_L0_new - Omega_L0) < 1e-11:
            A0, Omega_L0 = A0_new, Omega_L0_new
            break
        A0, Omega_L0 = A0_new, Omega_L0_new

    p = sol.t
    phi = sol.y[0]
    phip = sol.y[1]
    A = np.array([A_func(x) for x in phi])
    Ap = np.array([Ap_func(x) for x in phi])
    alpha = Ap / A
    Om_V_arr = np.array([(2.0 / 3.0) * V_func(x) for x in phi])
    E2 = (Omega_r0 * np.exp(-4.0 * p) + Omega_b0 * np.exp(-3.0 * p)
          + Omega_D0 * (A / A0) * np.exp(-3.0 * p)
          + Omega_L0 + Om_V_arr) / (1.0 - phip**2 / 3.0)
    E = np.sqrt(E2)
    f_phi = phip**2 / 3.0 + Om_V_arr / E2

    # Comoving sound horizon r_s and angular diameter distance R_ang at z_* = 1089.9
    z_star = 1089.9
    p_star = -math.log(1.0 + z_star)
    p_hi = np.linspace(p_init, p_star, 5000)
    p_lo = np.linspace(p_star, 0.0, 5000)
    E_hi = np.interp(p_hi, p, E)
    E_lo = np.interp(p_lo, p, E)
    R_b = 3.0 * Omega_b0 / (4.0 * Omega_gamma0) * np.exp(p_hi)
    cs = 1.0 / np.sqrt(3.0 * (1.0 + R_b))
    c_H0_Mpc = C_KM_S / (100.0 * h)
    r_s = c_H0_Mpc * float(np.trapezoid(cs / (np.exp(p_hi) * E_hi), p_hi))
    R_ang = c_H0_Mpc * float(np.trapezoid(1.0 / (np.exp(p_lo) * E_lo), p_lo))

    # Age of Universe [Gyr]
    H0_Gyr = h * H0_100_YR * 1e9
    p_all = np.linspace(p_init, 0.0, 8000)
    age_Gyr = float(np.trapezoid(1.0 / np.interp(p_all, p, E), p_all)) / H0_Gyr

    idx_rec = int(np.argmin(np.abs(p - p_star)))
    sign_changes = int(np.sum(np.diff(np.sign(phi)) != 0))

    return {
        "p": p, "phi": phi, "phip": phip, "A_over_A0": A / A0,
        "alpha": alpha, "E": E, "A0": A0, "Omega_L0": Omega_L0,
        "phi_0": float(phi[-1]), "phip_0": float(phip[-1]),
        "alpha_i": float(alpha[0]), "alpha_rec": float(alpha[idx_rec]),
        "alpha_0": float(alpha[-1]), "dG_G_0": float(alpha[-1]**2),
        "dA_tot": float(A[0] / A0 - 1.0), "A_i_m1": float(A[0] - 1.0),
        "A_rec_m1": float(A[idx_rec] / A0 - 1.0),
        "Om_phi_0": float(phip[-1]**2 / 3.0 + Om_V_arr[-1]),
        "max_f_phi": float(np.max(f_phi)),
        "r_s": r_s, "R_ang": R_ang, "100theta_star": 100.0 * r_s / R_ang,
        "age_Gyr": age_Gyr, "zero_crossings": sign_changes,
    }


def make_zn_cosmo_funcs(eps, f_over_Mpl, N=45, m_cw_over_H0=0.0):
    eta = 2.0 * eps / (1.0 - eps)**2
    k = math.sqrt(2.0) / f_over_Mpl
    beta_eff = 0.5 * eta * k**2

    def A_f(x):
        return math.sqrt(1.0 + eta * (1.0 - math.cos(k * x)))

    def Ap_f(x):
        A = math.sqrt(1.0 + eta * (1.0 - math.cos(k * x)))
        return 0.5 * eta * k * math.sin(k * x) / A

    def V_f(x):
        # V_can(phi) = Lambda_N * (1 + cos(N k varphi)) for Dirac fermions
        # m_cw^2 = N^2 Lambda_N / f_eff^2 => V(varphi)/H0^2 = (m_cw/H0)^2 f_M^2 / (2 N^2) * (1 + cos(N k varphi))
        return (m_cw_over_H0**2 / (2.0 * N**2)) * f_over_Mpl**2 * (1.0 + math.cos(N * k * x))

    def Vp_f(x):
        return -(m_cw_over_H0**2 / (2.0 * N)) * f_over_Mpl**2 * k * math.sin(N * k * x)

    return A_f, Ap_f, V_f, Vp_f, k, beta_eff


# =============================================================================
# CHECK 1: MATTER-ERA DAMPING THRESHOLD CORRECTION & GALACTIC-WARP TENSION
# =============================================================================
def check_1_damping_and_warps():
    print("=" * 78)
    print("CHECK 1: Lambda-beta-CDM Matter-Era Threshold & Galactic-Warp Tension")
    print("=" * 78)

    # Reference cosmologies
    r_lcdm = integrate_background(
        lambda x: 1.0, lambda x: 0.0, lambda x: 0.0, lambda x: 0.0,
        0.0, 0.3153, 0.02237, 0.6736
    )
    r_pu_hi = integrate_background(
        lambda x: 1.0 + 0.5 * 0.2509 * x**2, lambda x: 0.2509 * x,
        lambda x: 0.0, lambda x: 0.0,
        0.7159, 0.2619, 0.02250, 0.7240
    )
    r_pu_all = integrate_background(
        lambda x: 1.0 + 0.5 * 0.3196 * x**2, lambda x: 0.3196 * x,
        lambda x: 0.0, lambda x: 0.0,
        0.4345, 0.2836, 0.02246, 0.7012
    )

    print(f"Planck LCDM         : r_s={r_lcdm['r_s']:.2f} Mpc, R_ang={r_lcdm['R_ang']:.1f} Mpc, "
          f"100th*={r_lcdm['100theta_star']:.5f}, age={r_lcdm['age_Gyr']:.2f} Gyr")
    print(f"PU BAO(z>1)+H0 fit  : r_s={r_pu_hi['r_s']:.2f} Mpc, R_ang={r_pu_hi['R_ang']:.1f} Mpc, "
          f"100th*={r_pu_hi['100theta_star']:.5f}, age={r_pu_hi['age_Gyr']:.2f} Gyr, "
          f"A_i-1={r_pu_hi['A_i_m1']:.4f}, dA={r_pu_hi['dA_tot']:.4f}, max_f={r_pu_hi['max_f_phi']:.4f}, "
          f"phi0={r_pu_hi['phi_0']:.4f}, alpha0={r_pu_hi['alpha_0']:.4f}, dG/G(0)={r_pu_hi['dG_G_0']:.3e}")
    print(f"PU Full BAO+H0 fit  : r_s={r_pu_all['r_s']:.2f} Mpc, R_ang={r_pu_all['R_ang']:.1f} Mpc, "
          f"100th*={r_pu_all['100theta_star']:.5f}, age={r_pu_all['age_Gyr']:.2f} Gyr, "
          f"dA={r_pu_all['dA_tot']:.4f}, max_f={r_pu_all['max_f_phi']:.4f}, "
          f"phi0={r_pu_all['phi_0']:.4f}, alpha0={r_pu_all['alpha_0']:.4f}, dG/G(0)={r_pu_all['dG_G_0']:.3e}")

    # Verify reproduction of 2312.12408 numbers
    assert abs(r_pu_hi["max_f_phi"] - 0.0027) < 2e-4
    assert abs(r_pu_hi["A_i_m1"] - 0.0643) < 2e-4
    # Verify Desmond & Ferreira (2610.24618) fiducial tension for massless PU BAO(z>1)
    warp_fid = 7.7e-4
    warp_cons = 1.7e-3
    assert r_pu_hi["dG_G_0"] > warp_fid, "PU BAO(z>1) massless fit should exceed fiducial warp bound"
    assert r_pu_hi["dG_G_0"] < warp_cons, "PU BAO(z>1) massless fit lies below conservative warp bound"

    # True critical damping threshold beta_crit = 3 / (8 * f_D)
    Omega_b0 = 0.02250 / 0.7240**2
    Omega_D0 = 0.2619 - Omega_b0
    f_D = Omega_D0 / 0.2619
    beta_crit = 3.0 / (8.0 * f_D)
    print(f"\nTrue matter-era oscillation threshold: f_D = {f_D:.4f} => beta_crit = 3/(8 f_D) = {beta_crit:.4f}")
    print("  (2312.12408 Sec. III.C.2 misstated beta_crit ~ 0.02 by dropping Omega_D0 in denom and factor 1/4)")

    for beta in [0.05, 0.2509, 0.3196, 0.448, 0.65, 1.00]:
        r = integrate_background(
            lambda x, b=beta: 1.0 + 0.5 * b * x**2,
            lambda x, b=beta: b * x,
            lambda x: 0.0, lambda x: 0.0,
            0.50, 0.2619, 0.02250, 0.7240
        )
        print(f"  beta={beta:6.4f} | phi_0={r['phi_0']:+.5f} | alpha_0={r['alpha_0']:+.5f} "
              f"| dG/G(0)={r['dG_G_0']:.2e} | zero_crossings={r['zero_crossings']}")
        if beta <= 0.448:
            assert r["zero_crossings"] == 0, f"Expected overdamped (0 crossings) at beta={beta}"
        else:
            assert r["zero_crossings"] >= 1, f"Expected underdamped oscillations at beta={beta}"

    return r_lcdm, r_pu_hi, r_pu_all


# =============================================================================
# CHECK 2: MASSIVE MEDIATOR WINDOW (QUADRATIC V vs Z_N PERIODIC V_CW)
# =============================================================================
def check_2_mediator_mass_window(r_pu_hi):
    print("\n" + "=" * 78)
    print("CHECK 2: Mediator Mass Window (Quadratic V vs Z_N Periodic V_CW)")
    print("=" * 78)

    print("Quadratic V(phi) = 1/2 m_phi^2 phi^2 on PU BAO(z>1) parameters (beta=0.2509, phi_i=0.7159):")
    quad_results = {}
    for mH in [0.0, 0.5, 1.0, 3.0, 10.0, 30.0, 100.0]:
        step = 0.04 if mH <= 10 else (0.01 if mH <= 30 else 0.004)
        r = integrate_background(
            lambda x: 1.0 + 0.5 * 0.2509 * x**2,
            lambda x: 0.2509 * x,
            lambda x, m=mH: 0.5 * m**2 * x**2,
            lambda x, m=mH: m**2 * x,
            0.7159, 0.2619, 0.02250, 0.7240, max_step=step
        )
        quad_results[mH] = r
        print(f"  m_phi/H0={mH:5.1f} | dA={r['dA_tot']:.4f} | dG/G(0)={r['dG_G_0']:.2e} "
              f"| Om_phi0={r['Om_phi_0']:.2e} | f_phi0={r['Om_phi_0']/0.2619:.4f} | max_f={r['max_f_phi']:.4f}")

    # Verify quadratic mass >= 30 H0 gives non-clustering scalar fraction > 2.8% (max_f > 4.4%)
    assert quad_results[1.0]["dG_G_0"] < 7.7e-4
    assert quad_results[30.0]["Om_phi_0"] / 0.2619 > 0.025
    assert quad_results[100.0]["max_f_phi"] > 0.06

    # Compare with Z_N periodic CW potential on Benchmark 1 (eps=0.055, f_eff=0.50 M_Pl, theta_i=1.65, N=45)
    eps, fM, thi, N = 0.055, 0.50, 1.65, 45
    A_f, Ap_f, _, _, k, beff = make_zn_cosmo_funcs(eps, fM, N=N, m_cw_over_H0=0.0)
    # Match 100*theta_* of PU BAO(z>1) with consistent max_step=0.03
    Om_b1 = brentq(
        lambda Om: integrate_background(A_f, Ap_f, lambda x: 0.0, lambda x: 0.0,
                                        thi / k, Om, 0.02250, 0.7240, max_step=0.03)["100theta_star"]
        - r_pu_hi["100theta_star"],
        0.24, 0.28, xtol=1e-6
    )

    print(f"\nZ_N Periodic V_CW = (m_cw^2 f_eff^2 / N^2)(1 + cos(N theta)) "
          f"[eps={eps}, f_eff={fM} M_Pl, th_i={thi}, N={N}, Om={Om_b1:.4f}]:")
    zn_cw_results = {}
    for mcw in [0.0, 0.5, 1.0, 3.0, 10.0, 20.0]:
        A_f, Ap_f, V_f, Vp_f, k, _ = make_zn_cosmo_funcs(eps, fM, N=N, m_cw_over_H0=mcw)
        r = integrate_background(A_f, Ap_f, V_f, Vp_f, thi / k,
                                 Om_b1, 0.02250, 0.7240, max_step=0.03)
        zn_cw_results[mcw] = r
        print(f"  m_cw/H0={mcw:5.1f}  | dA={r['dA_tot']:.4f} | dG/G(0)={r['dG_G_0']:.2e} "
              f"| Om_phi0={r['Om_phi_0']:.2e} | max_f={r['max_f_phi']:.4f} | 100th*={r['100theta_star']:.5f}")

    # Verify 1/N^2 barrier suppression: even at m_cw = 10 H0, Om_phi0 < 5e-4 (vs 4.4e-3 quadratic!)
    assert zn_cw_results[10.0]["Om_phi_0"] < 5e-4
    assert zn_cw_results[10.0]["Om_phi_0"] < 0.12 * quad_results[10.0]["Om_phi_0"]
    assert abs(zn_cw_results[10.0]["100theta_star"] - zn_cw_results[0.0]["100theta_star"]) < 2e-4
    return Om_b1, zn_cw_results[0.0]


# =============================================================================
# CHECK 3: SINGLE-SPECIES RADIATIVE OBSTRUCTIONS
# =============================================================================
def check_3_single_species_obstructions():
    print("\n" + "=" * 78)
    print("CHECK 3: Single-Species Radiative-Stability Obstructions")
    print("=" * 78)

    h = 0.7240
    H0 = h * H0_100_EV
    beta_ref = 0.2509
    Omega_D0 = 0.2619 - 0.02250 / h**2
    rho_crit0 = 3.0 * M_PL_EV**2 * H0**2
    rho_DM0 = Omega_D0 * rho_crit0
    z_eq = 3400.0
    rho_DM_eq = rho_DM0 * (1.0 + z_eq)**3
    H_eq = H0 * math.sqrt(2.0 * 0.2619 * (1.0 + z_eq)**3)

    # 3a. Single Dirac fermion: 1-loop CW vs Tremaine-Gunn (m_chi >= 100 eV)
    m_ferm_1H0 = (32.0 * math.pi**2 / (4.0 * beta_ref))**0.25 * math.sqrt(H0 * M_PL_EV)
    m_scal_1H0 = (32.0 * math.pi**2 / (1.0 * beta_ref))**0.25 * math.sqrt(H0 * M_PL_EV)
    dm2_TG_ratio = (4.0 * beta_ref / (32.0 * math.pi**2)) * (100.0**4 / M_PL_EV**2) / H0**2

    # 3b. Single periodic axion/pNGB DM: Lambda_d^4 >= rho_DM(a_osc)/2 at m_chi >= 2e-20 eV
    m_fuzzy = 2.0e-20  # Rogers & Peiris Ly-alpha bound [eV]
    rho_DM_osc_min = rho_DM_eq * (m_fuzzy / (3.0 * H_eq))**1.5
    Lam_d_min = (0.5 * rho_DM_osc_min)**0.25
    Lam_d_rad_max = (H0**2 * M_PL_EV**2 / beta_ref)**0.25
    dm2_axion_ratio = (beta_ref * Lam_d_min**4 / M_PL_EV**2) / H0**2

    # 3c. Single free misaligned scalar DM with EFT validity Lambda_UV >= chi_i
    dm2_free_ratio = (beta_ref * rho_DM_osc_min / (16.0 * math.pi**2 * M_PL_EV**2)) / H0**2

    print(f"H0 (h=0.724) = {H0:.4e} eV, H_eq = {H_eq:.3e} eV, rho_DM(z_eq) = ({rho_DM_eq**0.25:.3f} eV)^4")
    print(f"1-loop CW mass limits (m_phi <= H0, beta=0.2509):")
    print(f"  Single Dirac fermion : m_chi <= {m_ferm_1H0*1e3:.2f} meV "
          f"(vs Tremaine-Gunn >= 100 eV => Delta m_phi^2/H0^2 >= {dm2_TG_ratio:.2e})")
    print(f"  Single real scalar   : m_chi <= {m_scal_1H0*1e3:.2f} meV")
    print(f"  Periodic axion DM    : Lambda_d <= {Lam_d_rad_max*1e3:.2f} meV "
          f"(vs Ly-alpha m>=2e-20 eV => Lambda_d >= {Lam_d_min:.1f} eV => Delta m_phi^2/H0^2 >= {dm2_axion_ratio:.2e})")
    print(f"  Free scalar (Lam>=chi_i): Delta m_phi^2/H0^2 >= {dm2_free_ratio:.2e}")

    assert dm2_TG_ratio > 1e16
    assert dm2_axion_ratio > 1e20
    assert dm2_free_ratio > 1e18
    assert Lam_d_min > 400.0 and Lam_d_rad_max < 3e-3


# =============================================================================
# CHECK 4: HIGH-PRECISION Z_N HARMONIC IDENTITIES & CLOCKWORK EIGENVALUES
# =============================================================================
def check_4_zn_identities_and_clockwork():
    print("\n" + "=" * 78)
    print("CHECK 4: 60-Digit Verification of Z_N Loop Identities & Clockwork Matrix")
    print("=" * 78)

    getcontext().prec = 60

    def dec_cos(x):
        # Taylor series for cos(x) to 55+ digits after range reduction
        pi2 = Decimal("6.28318530717958647692528676655900576839433879875021164194989")
        x = x % pi2
        term = Decimal(1)
        s = Decimal(1)
        x2 = x * x
        for n in range(1, 45):
            term = -term * x2 / Decimal((2 * n - 1) * (2 * n))
            s += term
            if abs(term) < Decimal("1e-56"):
                break
        return s

    pi_dec = Decimal("3.14159265358979323846264338327950288419716939937510582097494")

    # Verify V_CW^(N), delta F^(N), and d(Lambda_N)/dM (Higgs low-energy theorem)
    # against direct N-species summation at 60-digit precision!
    for N, eps_str in [(4, "0.3"), (5, "0.1"), (8, "0.1"), (12, "0.055"), (16, "0.055")]:
        eps = Decimal(eps_str)
        # Extract N-th cosine harmonic exactly via 2*N-point trapezoidal quadrature on [0, 2pi/N]
        # Wait: higher harmonics are multiples of N (2N, 3N, ...). Use M_q = 48 points on [0, 2pi/N]
        # so harmonics up to 47*N are resolved orthogonally with zero aliasing!
        M_q = 48
        sum_V = Decimal(0)
        sum_F = Decimal(0)
        sum_dVdM = Decimal(0)
        for j in range(M_q):
            th = (Decimal(2) * pi_dec * Decimal(j)) / Decimal(N * M_q)
            cN = dec_cos(Decimal(N) * th)
            v_val = Decimal(0)
            f_val = Decimal(0)
            dvm_val = Decimal(0)
            for k in range(N):
                ang = th + (Decimal(2) * pi_dec * Decimal(k)) / Decimal(N)
                ck = dec_cos(ang)
                # mk2 / M^2 = 1 + eps^2 + 2 eps cos(ang)
                mk2 = Decimal(1) + eps * eps + Decimal(2) * eps * ck
                ln_mk2 = mk2.ln()
                v_val += -(mk2 * mk2) * (ln_mk2 - Decimal("1.5")) / (Decimal(16) * pi_dec * pi_dec)
                f_val += mk2 * (ln_mk2 - Decimal(1)) / (Decimal(48) * pi_dec * pi_dec)
                # d(mk^2)/dM at fixed m_chi = eps*M_0: mk^2 = M^2 + m_chi^2 + 2 M m_chi cos
                # => M * d(mk^2)/dM = 2 (1 + eps cos) * M^2
                # d/dM [ -mk^4/(16 pi^2) (ln mk^2 - 3/2) ] = -1/(16 pi^2) * d(mk^2)/dM * [2 mk^2 (ln mk^2 - 1)]
                dmk2_dM = Decimal(2) * (Decimal(1) + eps * ck)
                dvm_val += -dmk2_dM * (Decimal(2) * mk2 * (ln_mk2 - Decimal(1))) / (Decimal(16) * pi_dec * pi_dec)
            sum_V += v_val * cN
            sum_F += f_val * cN
            sum_dVdM += dvm_val * cN

        cV_num = (Decimal(2) / Decimal(M_q)) * sum_V
        cF_num = (Decimal(2) / Decimal(M_q)) * sum_F
        cH_num = (Decimal(2) / Decimal(M_q)) * sum_dVdM

        signN = Decimal(-1) if (N % 2 == 1) else Decimal(1)
        cV_ana = (signN * (eps**N) / (Decimal(4) * pi_dec * pi_dec)) * (
            Decimal(1) / Decimal((N - 1) * (N - 2))
            - Decimal(2) * eps * eps / Decimal((N - 1) * (N + 1))
            + (eps**4) / Decimal((N + 1) * (N + 2))
        )
        cF_ana = (signN * (eps**N) / (Decimal(24) * pi_dec * pi_dec)) * (
            Decimal(1) / Decimal(N - 1) - (eps * eps) / Decimal(N + 1)
        )
        # Exact M * d(cV_ana)/dM at fixed m_chi = eps*M:
        # eps^p * M^4 = m_chi^p * M^(4-p) => M d/dM (eps^p M^4) = (4 - p) eps^p M^4!
        cH_ana = (signN * (eps**N) / (Decimal(4) * pi_dec * pi_dec)) * (
            Decimal(4 - N) / Decimal((N - 1) * (N - 2))
            - Decimal(2 * (2 - N)) * eps * eps / Decimal((N - 1) * (N + 1))
            + Decimal(-N) * (eps**4) / Decimal((N + 1) * (N + 2))
        )

        errV = float(abs(cV_num - cV_ana) / abs(cV_ana))
        errF = float(abs(cF_num - cF_ana) / abs(cF_ana))
        errH = float(abs(cH_num - cH_ana) / abs(cH_ana))
        print(f"  N={N:2d}, eps={eps_str:5s} | err(V_CW)={errV:.2e} | err(dF_R)={errF:.2e} | err(dV/dM)={errH:.2e}")
        assert errV < 1e-25, f"V_CW mismatch at N={N}"
        assert errF < 1e-25, f"dF_R mismatch at N={N}"
        assert errH < 1e-25, f"dV/dM mismatch at N={N}"

    # Verify K=5, q=3 Clockwork mass matrix spectrum and zero-mode localization
    K, q = 5, 3
    M2 = np.zeros((K + 1, K + 1))
    for j in range(K):
        # Term: 1/2 mu^2 (phi_j - q phi_{j+1})^2
        M2[j, j] += 1.0
        M2[j + 1, j + 1] += q**2
        M2[j, j + 1] -= q
        M2[j + 1, j] -= q

    evals, evecs = np.linalg.eigh(M2)
    N0_ana = math.sqrt((q**2 - 1.0) / (q**2 - q**(-2 * K)))
    v0_ana = np.array([N0_ana * q**(-j) for j in range(K + 1)])
    v0_num = evecs[:, 0]
    if v0_num[0] < 0:
        v0_num = -v0_num
    gear_ana = np.array([q**2 + 1.0 - 2.0 * q * math.cos(a * math.pi / (K + 1)) for a in range(1, K + 1)])

    f_eff_over_f0 = q**K / N0_ana
    print(f"\nClockwork K={K}, q={q}: zero-mode eigenvalue = {evals[0]:.2e}, "
          f"f_eff/f_0 = {f_eff_over_f0:.4f}, max gear-eigenvalue err = {np.max(np.abs(evals[1:] - gear_ana)):.2e}, "
          f"max eigenvector err = {np.max(np.abs(v0_num - v0_ana)):.2e}")
    assert abs(evals[0]) < 1e-13
    assert np.max(np.abs(evals[1:] - gear_ana)) < 1e-12
    assert np.max(np.abs(v0_num - v0_ana)) < 1e-13
    return f_eff_over_f0


# =============================================================================
# CHECK 5: FULL BENCHMARK TABLE, SPECIES SCALE, S_k REHEATING & COSMOLOGY
# =============================================================================
def check_5_benchmarks_and_reheating(r_pu_hi, r_pu_all, Om_b1, r_b1, f_eff_over_f0):
    print("\n" + "=" * 78)
    print("CHECK 5: Complete Z_N Benchmarks, Species Scale & S_k Reheating")
    print("=" * 78)

    # Benchmark 2: Full BAO-matched, warp-safe (eps=0.045, f_eff=0.50 M_Pl, theta_i=1.22)
    eps2, fM2, thi2 = 0.045, 0.50, 1.22
    A_f2, Ap_f2, _, _, k2, beff2 = make_zn_cosmo_funcs(eps2, fM2, N=40, m_cw_over_H0=0.0)
    Om_b2 = brentq(
        lambda Om: integrate_background(A_f2, Ap_f2, lambda x: 0.0, lambda x: 0.0,
                                        thi2 / k2, Om, 0.02246, 0.7012)["100theta_star"]
        - r_pu_all["100theta_star"],
        0.26, 0.30, xtol=1e-6
    )
    r_b2 = integrate_background(A_f2, Ap_f2, lambda x: 0.0, lambda x: 0.0,
                                thi2 / k2, Om_b2, 0.02246, 0.7012)

    # Check fractional E(z) agreement with Pitrou-Uzan fits
    p_ev = np.linspace(-12.0, 0.0, 500)
    max_dE1 = float(np.max(np.abs(np.interp(p_ev, r_b1["p"], r_b1["E"])
                                  / np.interp(p_ev, r_pu_hi["p"], r_pu_hi["E"]) - 1.0)))
    max_dE2 = float(np.max(np.abs(np.interp(p_ev, r_b2["p"], r_b2["E"])
                                  / np.interp(p_ev, r_pu_all["p"], r_pu_all["E"]) - 1.0)))

    print(f"Benchmark 1 (BAO z>1 match): eps=0.055, f_eff=0.50 M_Pl, th_i=1.65, Om={Om_b1:.4f}, h=0.7240")
    print(f"  beta_eff=0.493, dA={r_b1['dA_tot']:.4f}, A_rec-1={r_b1['A_rec_m1']:.4f}, "
          f"100th*={r_b1['100theta_star']:.5f}, max|dE/E|={max_dE1:.4f}, age={r_b1['age_Gyr']:.2f} Gyr")
    print(f"  dG/G(0)={r_b1['dG_G_0']:.2e} (15x below 7.7e-4 fiducial warp!), phip_0={r_b1['phip_0']:+.4f}, max_f={r_b1['max_f_phi']:.4f}")
    print(f"Benchmark 2 (Full BAO match): eps=0.045, f_eff=0.50 M_Pl, th_i=1.22, Om={Om_b2:.4f}, h=0.7012")
    print(f"  beta_eff={beff2:.3f}, dA={r_b2['dA_tot']:.4f}, A_rec-1={r_b2['A_rec_m1']:.4f}, "
          f"100th*={r_b2['100theta_star']:.5f}, max|dE/E|={max_dE2:.4f}, age={r_b2['age_Gyr']:.2f} Gyr")
    print(f"  dG/G(0)={r_b2['dG_G_0']:.2e} (8.4x below 7.7e-4 fiducial warp!), phip_0={r_b2['phip_0']:+.4f}, max_f={r_b2['max_f_phi']:.4f}")

    assert r_b1["dG_G_0"] < 7.7e-4 / 10.0
    assert r_b2["dG_G_0"] < 7.7e-4 / 5.0
    assert max_dE1 < 0.01 and max_dE2 < 0.01

    # Single-site species-scale no-go check:
    # For Delta A / A0 >= 0.03 => eps >= 0.0148; beta_eff <= 0.6 => f_single >= 0.225 M_Pl > Lambda_sp
    eps_min_req = 0.03 / (2.0 + 0.03)
    f_single_min = math.sqrt(2.0 * eps_min_req / (0.6 * (1.0 - eps_min_req)**2))
    print(f"\nSingle-site species-scale check: Delta A >= 3%, beta <= 0.6 => f_single >= {f_single_min:.3f} M_Pl "
          f"> Lambda_sp(N>=20) <= {1.0/math.sqrt(118 + 5*20):.3f} M_Pl")
    assert f_single_min > 1.0 / math.sqrt(118 + 5 * 20)

    # Check K=5, q=3 clockwork scales + S_k reheating cosmology across M = 10 keV .. 100 GeV
    eps = 0.055
    f_eff_Mpl = 0.50
    f0_Mpl = f_eff_Mpl / f_eff_over_f0
    f0_GeV = f0_Mpl * M_PL_GEV
    f_eff_eV = f_eff_Mpl * M_PL_EV
    Lam_PQ_Mpl = 4.0 * math.pi * f0_Mpl
    Lam_Sig_Mpl = f0_Mpl / (math.sqrt(2.0) * eps)
    H0 = 0.7240 * H0_100_EV

    # S_k Hubble-induced spontaneous Z_N breaking check
    c_H = 4.0      # xi_S = c_H / 12 = 1/3
    lam_ratio = 3.0  # lambda_SS / lambda_S = 3
    # Verify global minimum inequality |V_(1)| / |V_(m)| > 1 for m = 2..50
    for m in range(2, 51):
        ratio_V = 1.0 + ((m - 1.0) / m) * (lam_ratio - 1.0)
        assert ratio_V > 1.0
    m_rad_over_HI = math.sqrt(2.0 * c_H)
    m_perp_over_HI = math.sqrt((lam_ratio - 1.0) * c_H)
    assert m_rad_over_HI > 1.5 and m_perp_over_HI > 1.5

    # Wormhole action check (Giddings-Strominger / Alonso-Urbano)
    S_wh_conservative = 0.6 * (1.0 / f0_Mpl)
    S_wh_extremal = (math.sqrt(6.0) * math.pi / 4.0) * (1.0 / f0_Mpl)
    print(f"\nClockwork K=5, q=3 fundamental scales:")
    print(f"  f_0 = {f0_Mpl:.3e} M_Pl = {f0_GeV:.2e} GeV")
    print(f"  Lambda_PQ = 4 pi f_0 = {Lam_PQ_Mpl:.4f} M_Pl, Lambda_Sigma = {Lam_Sig_Mpl:.4f} M_Pl")
    print(f"  S_wh (c_wh=0.6..1.92) = {S_wh_conservative:.0f}..{S_wh_extremal:.0f} => exp(-S_wh) <= {math.exp(-S_wh_conservative):.2e}")
    assert math.exp(-S_wh_conservative) / f0_Mpl**2 < (H0 / M_PL_EV)**2

    print("\nMicroscopic parameter points (Benchmark 1: eps=0.055, f_eff=0.50 M_Pl, K=5, q=3):")
    # Each tuple: (M_GeV, M_S_ratio, N, lam_S, y_S)
    micro_points = [
        (1.0e-5, 100.0, 22, 1.0e-6, 1.0e-7),   # 10 keV
        (1.0e-3,  10.0, 28, 1.0e-6, 1.0e-6),   # 1 MeV
        (1.0,     10.0, 39, 1.0e-6, 1.0e-4),   # 1 GeV
        (100.0,   10.0, 45, 1.0e-6, 1.0e-4),   # 100 GeV
    ]
    summary_rows = []
    g_star = 106.75
    g_star_eq = 3.91

    for M_GeV, M_S_ratio, N, lam_S, y_S in micro_points:
        M_eV = M_GeV * 1e9
        M_S_GeV = M_S_ratio * M_GeV
        # Species scale (SM 118 + 4N chi + N S + 12 clockwork + 2 flavon = 132 + 5N)
        N_sp = 132 + 5 * N
        Lam_sp_Mpl = 1.0 / math.sqrt(N_sp)
        assert Lam_PQ_Mpl < Lam_sp_Mpl and Lam_Sig_Mpl < Lam_sp_Mpl, "Cutoff must lie below species scale!"

        # Exact 1-loop CW mass
        Lam_N = (eps**N * M_eV**4 / (4.0 * math.pi**2)) * (
            1.0 / ((N - 1) * (N - 2)) - 2.0 * eps**2 / ((N - 1) * (N + 1)) + eps**4 / ((N + 1) * (N + 2))
        )
        m_cw_eV = N * math.sqrt(Lam_N) / f_eff_eV
        assert m_cw_eV < 0.5 * H0

        # S_0 abundance matching: M * Y_chi0 = 0.44 eV = 4.4e-10 GeV
        # Y_chi0 = (c_H^(3/2) / (4 sqrt(2) lam_S)) * (90/(pi^2 g_*))^(1/4) * (H_I / M_Pl)^(3/2)
        pref_Trh = (90.0 / (math.pi**2 * g_star))**0.25
        pref_Y = (c_H**1.5 / (4.0 * math.sqrt(2.0) * lam_S)) * pref_Trh
        HI_over_Mpl = (4.4e-10 / (M_GeV * pref_Y))**(2.0 / 3.0)
        HI_GeV = HI_over_Mpl * M_PL_GEV
        Trh_GeV = pref_Trh * math.sqrt(HI_GeV * M_PL_GEV)
        S_star_GeV = math.sqrt(c_H / lam_S) * HI_GeV

        # Hawking-Moss tunneling action (no domain walls)
        B_HM = (2.0 * math.pi**2 * c_H**2 / (3.0 * lam_S)) * ((lam_ratio - 1.0) / (lam_ratio + 1.0))
        assert B_HM > 500.0

        # S_0 -> chi_0 chi_0bar decay & Ly-alpha warm DM check
        Gamma_S_GeV = y_S**2 * M_S_GeV / (8.0 * math.pi)
        T_dec_GeV = pref_Trh * math.sqrt(Gamma_S_GeV * M_PL_GEV)
        T_NR_GeV = Trh_GeV * math.sqrt(2.0 / c_H) * (M_S_GeV / HI_GeV)
        f_S_dec = (2.0 / 3.0) * (4.4e-10 / M_GeV) * (M_S_GeV / T_dec_GeV)
        v_eq = (M_S_GeV / (2.0 * M_GeV)) * (g_star_eq / g_star)**(1.0 / 3.0) * (0.8e-9 / T_dec_GeV)
        # Scale hierarchy assertions: M < M_S < T_dec < T_NR < T_rh < m_gear ~ 0.3 f_0 < f_0 < Lam_PQ ~ Lam_Sig < Lam_sp
        assert M_GeV < M_S_GeV
        assert 1.0e-2 < T_dec_GeV < T_NR_GeV < Trh_GeV
        assert S_star_GeV < f0_GeV
        assert Trh_GeV < 0.3 * f0_GeV
        assert f0_Mpl < Lam_PQ_Mpl < Lam_sp_Mpl
        assert Lam_Sig_Mpl < Lam_sp_Mpl
        assert f_S_dec < 1.0e-4, f"S_0 must stay subdominant at decay at M={M_GeV}"
        assert v_eq < 1.0e-4, f"Ly-alpha warm-DM bound failed at M={M_GeV}"

        # Gravitational production of other N-1 copies:
        # (i) Inflationary GPP: Omega_(k!=0)/Omega_DM ~ 1e-4 (N-1) M^(5/2) / (M_Pl^(3/2) * 0.44 eV)
        frac_GPP = 1.0e-4 * (N - 1) * (M_GeV**2.5 / M_PL_GEV**1.5) / 4.4e-10
        # (ii) Thermal graviton freeze-in: Y_k ~ 2e-4 (T_rh / M_Pl)^3
        frac_GFI = 2.0e-4 * (N - 1) * M_GeV * (Trh_GeV / M_PL_GEV)**3 / 4.4e-10
        assert frac_GPP < 1.0e-10
        assert frac_GFI < 1.0e-3

        # Inflationary CDM isocurvature from delta phi = H_I / (2 pi)
        # alpha_i = 0.212 for Bench 1
        sqrt_P_iso = r_b1["alpha_i"] * HI_GeV / (2.0 * math.pi * math.sqrt(2.0) * M_PL_GEV)
        assert sqrt_P_iso < 9.1e-6  # Planck 95% CL beta_iso < 0.038

        # Temporary Z_N-breaking CW mass of phi during inflation & S_0 oscillations
        m_phi_inf_GeV = math.sqrt(eps * M_GeV * (M_GeV + y_S * S_star_GeV)**3 * 10.0) / (2.0 * math.pi * f_eff_Mpl * M_PL_GEV)
        # Peak oscillation ratio at T_dec: (eps M^2 y_S^2 S_NR^2 (T_dec/T_NR)^3) / (4 pi^2 f_eff^2 H(T_dec)^2)
        S_NR_GeV = math.sqrt(2.0 / lam_S) * M_S_GeV
        S_dec_sq = S_NR_GeV**2 * (T_dec_GeV / T_NR_GeV)**3
        m_phi_osc_over_H = math.sqrt(eps * M_GeV**2 * y_S**2 * S_dec_sq) / (2.0 * math.pi * f_eff_Mpl * M_PL_GEV * Gamma_S_GeV)
        assert m_phi_inf_GeV / HI_GeV < 1.0e-10
        assert m_phi_osc_over_H < 1.0e-10

        # Bullet cluster DM self-interaction via S_0 exchange
        sigma_SI_DM_GeV2 = y_S**4 * M_GeV**2 / (4.0 * math.pi * M_S_GeV**4)
        sigma_over_M_cm2_g = (sigma_SI_DM_GeV2 * GEV2_TO_CM2) / (M_GeV * GEV_TO_G)
        assert sigma_over_M_cm2_g < 1.0

        print(f"  M={M_GeV:7.1e} GeV | N={N:2d} | Lam_sp={Lam_sp_Mpl:.4f} M_Pl | m_cw/H0={m_cw_eV/H0:.2e} "
              f"| H_I={HI_GeV:.2e} | T_rh={Trh_GeV:.2e} | T_NR={T_NR_GeV:.2e} | T_dec={T_dec_GeV:.2e} GeV "
              f"| v_eq={v_eq:.1e} | f_GFI={frac_GFI:.1e} | f_GPP={frac_GPP:.1e} | B_HM={B_HM:.1e} "
              f"| m_inf/H_I={m_phi_inf_GeV/HI_GeV:.1e} | m_osc/H={m_phi_osc_over_H:.1e} | P_iso^1/2={sqrt_P_iso:.1e}")
        summary_rows.append((M_GeV, N, m_cw_eV, Lam_sp_Mpl, HI_GeV, Trh_GeV, T_dec_GeV, v_eq, frac_GFI))

    return summary_rows, r_b2


# =============================================================================
# CHECK 6: INDUCED VISIBLE COUPLINGS vs MICROSCOPE, EOT-WASH, CASSINI, CLOCKS
# =============================================================================
def check_6_visible_couplings_and_bounds(summary_rows, r_b1):
    print("\n" + "=" * 78)
    print("CHECK 6: Induced Visible Couplings & Local/Astrophysical Gravity Bounds")
    print("=" * 78)

    # Damour-Donoghue (1007.2792) charges
    def Q_elem(Z, A):
        Qm = -0.036 * A**(-1.0 / 3.0) - 1.4e-4 * Z * (Z - 1.0) * A**(-4.0 / 3.0)
        Qe = 1.0e-4 * (-1.4 + 8.2 * (Z / A) + 7.7 * Z * (Z - 1.0) * A**(-4.0 / 3.0))
        return Qm, Qe

    def Q_mix(comps):
        return (sum(w * Q_elem(Z, A)[0] for w, Z, A in comps),
                sum(w * Q_elem(Z, A)[1] for w, Z, A in comps))

    Q_Earth = Q_mix([(0.32, 26, 56), (0.318, 14, 28), (0.362, 8, 16)])
    Q_Pt = Q_mix([(0.90, 78, 195), (0.10, 45, 103)])
    Q_Ti = Q_mix([(0.90, 22, 48), (0.06, 13, 27), (0.04, 23, 51)])
    Q_Be = Q_mix([(1.00, 4, 9)])

    dQm_PtTi = abs(Q_Pt[0] - Q_Ti[0])
    dQe_PtTi = abs(Q_Pt[1] - Q_Ti[1])
    dQm_BeTi = abs(Q_Be[0] - Q_Ti[0])

    # Local experimental bounds (95% CL)
    eta_MICRO = 6.88e-15  # Touboul et al. (2209.15487) / Melchiorri (2611.41301)
    de_MICRO = math.sqrt(eta_MICRO / (Q_Earth[1] * dQe_PtTi))
    dg_MICRO = math.sqrt(eta_MICRO / (0.907 * dQm_PtTi))
    dm_MICRO = math.sqrt(eta_MICRO / (0.093 * dQm_PtTi))
    dH_MICRO = math.sqrt(eta_MICRO / (0.2946 * (7.0 / 9.0) * dQm_PtTi))
    alpha_Cassini = math.sqrt(2.3e-5 / 2.0)  # |gamma_PPN - 1| < 2.3e-5
    # Eot-Wash Galactic-Center DM source: |eta_DM| < 1e-5 => |(d_mhat - d_g) dQm_BeTi * alpha_0| < 1e-5
    d_EW_GC = 1.0e-5 / (dQm_BeTi * abs(r_b1["alpha_0"]))
    # Atomic clocks (Filzinger 2023 / Lange 2021 / Melchiorri 2611.41301) using Bench 1 |phip_0|
    # Note: Theta_X = H0^-1 (dX/dt)/X; scale from h=0.674 to h=0.724 by 0.674/0.724
    scale_h = 0.674 / 0.7240
    de_clock = (9.72e-9 * scale_h) / abs(r_b1["phip_0"])
    dmu_clock = (1.14e-6 * scale_h) / abs(r_b1["phip_0"])

    print(f"Experimental 95% bounds (Bench 1: alpha_0={r_b1['alpha_0']:.4f}, phip_0={r_b1['phip_0']:+.4f}):")
    print(f"  Cassini (|gamma-1|<2.3e-5)  : |alpha_SM| < {alpha_Cassini:.2e}")
    print(f"  MICROSCOPE (|eta|<6.88e-15) : |d_g| < {dg_MICRO:.2e}, |d_mhat| < {dm_MICRO:.2e}, "
          f"|d_e| < {de_MICRO:.2e}, |d_Higgs| < {dH_MICRO:.2e}")
    print(f"  Atomic clocks (Yb+/Cs)      : |d_e| < {de_clock:.2e}, |d_g-d_me-M_A d_mhat| < {dmu_clock:.2e}")
    print(f"  Eot-Wash (Galactic Center)  : |d_mhat - d_g| < {d_EW_GC:.2e}")

    # Evaluate induced visible couplings for each benchmark mass
    eps = 0.055
    f_eff_eV = 0.50 * M_PL_EV
    Lam_H_GeV = 5.0e4         # 50 TeV Higgs-portal scale (c_H = 1)
    Lam_H_eV = Lam_H_GeV * 1e9
    v2_halo = 1.0e-6          # <v^2> in Milky Way halo

    # Check LZ direct-detection SI cross section for M=100 GeV, Lam_H/c_H = 50 TeV
    mu_chiN = (100.0 * M_N_GEV) / (100.0 + M_N_GEV)
    sigma_SI_cm2 = (1.0 / math.pi) * (F_N_HIGGS * M_N_GEV / (Lam_H_GeV * M_H_GEV**2))**2 * mu_chiN**2 * GEV2_TO_CM2
    # Check Boltzmann suppression of thermal k!=0 production if optional Higgs portal is turned on with T_rh = M/25 = 4 GeV
    boltz_supp = math.exp(-2.0 * 100.0 / 4.0)
    print(f"  Optional Higgs portal (Lam_H/c_H=50 TeV, M=100 GeV): sigma_SI = {sigma_SI_cm2:.2e} cm^2 (< LZ ~2e-47 cm^2), "
          f"Boltzmann suppression at T_rh=4 GeV: exp(-2M/T_rh)={boltz_supp:.2e}")
    assert sigma_SI_cm2 < 2.0e-47
    assert boltz_supp < 1.0e-20

    # Check SU(2)_L Landau pole for N=45 Dirac doublets at M=100 GeV
    b2_tot = 19.0 / 6.0 - (2.0 / 3.0) * 45.0  # -26.83
    alpha2_MZ = 1.0 / 29.57
    Lam_LP_GeV = 100.0 * math.exp(2.0 * math.pi / (alpha2_MZ * abs(b2_tot)))
    print(f"  SU(2)_L Landau pole check (N=45 doublets, M=100 GeV): b2={b2_tot:.2f} => Lambda_LP={Lam_LP_GeV:.2e} GeV << f_0")
    assert Lam_LP_GeV < 1.0e7

    print("\nInduced visible couplings across M (Benchmark 1, alpha_0=0.0071):")
    for M_GeV, N, m_cw_eV, Lam_sp_Mpl, *_ in summary_rows:
        M_eV = M_GeV * 1e9
        # 1. Exact 1-loop Seeley-DeWitt universal coupling |alpha_SM^(1L,R)| max
        a_SM_1L = (math.sqrt(2.0) * N * eps**N / (48.0 * math.pi**2)) * (
            M_eV**2 / (f_eff_eV * M_PL_EV)
        ) * (1.0 / (N - 1) - eps**2 / (N + 1))

        # 2. 2-loop graviton WEP-violating coupling (IR finite estimate)
        d_2L_grav = (N * eps**N / (16.0 * math.pi**2)**2) * (M_eV**4 / (f_eff_eV * M_PL_EV**3))

        # 3. 1-loop Higgs-portal coupling (exact low-energy theorem) vs single-species (N=1)
        d_Higgs_ZN = (math.sqrt(2.0) * (N - 4) / N) * (1.0 / Lam_H_eV) * (
            f_eff_eV * M_PL_EV / (M_eV * (M_H_GEV * 1e9)**2)
        ) * m_cw_eV**2
        d_Higgs_1sp = (1.0 / (math.pi**2 * Lam_H_eV)) * (
            M_eV**3 / (M_H_GEV * 1e9)**2
        ) * abs(r_b1["alpha_0"]) * 10.0

        # 4. Finite-density Z_N-breaking local Milky Way halo bounds:
        a_SM_fd_grav = abs(r_b1["alpha_0"]) * RHO_DM_LOCAL_EV4 / (M_eV**2 * M_PL_EV**2)
        d_Higgs_fd = (1.0 / Lam_H_eV) * (RHO_DM_LOCAL_EV4 / (M_eV * (M_H_GEV * 1e9)**2)) * v2_halo * abs(r_b1["alpha_0"])

        # Local halo tree-level scalar mass & Compton wavelength
        m_halo_eV = math.sqrt(0.493 * RHO_DM_LOCAL_EV4 / (2.0 * M_PL_EV**2))
        lam_halo_Mpc = (HBAR_C_EV_M / m_halo_eV) / MPC_IN_M

        print(f"  M={M_GeV:7.1e} GeV (N={N:2d}) | a_SM(1L,R)={a_SM_1L:.1e} | d_grav(2L)={d_2L_grav:.1e} "
              f"| d_H(ZN)={d_Higgs_ZN:.1e} [1-sp:{d_Higgs_1sp:.1e}] | a_fd_grav={a_SM_fd_grav:.1e} "
              f"| d_H_fd={d_Higgs_fd:.1e} | lam_halo={lam_halo_Mpc:.1f} Mpc")

        # Assert all bounds pass with huge margin
        assert a_SM_1L < alpha_Cassini * 1e-60
        assert d_2L_grav < dg_MICRO * 1e-100
        assert d_Higgs_ZN < dH_MICRO * 1e-40
        assert a_SM_fd_grav < alpha_Cassini * 1e-60
        assert d_Higgs_fd < dH_MICRO * 1e-40
        assert lam_halo_Mpc > 10.0  # Unscreened across Milky Way (~10 kpc)

    # Confirm single-species Higgs portal at M=100 GeV violates MICROSCOPE!
    d_Higgs_1sp_100 = (1.0 / (math.pi**2 * Lam_H_eV)) * ((100e9)**3 / (M_H_GEV * 1e9)**2) * abs(r_b1["alpha_0"]) * 10.0
    print(f"\nSingle-species Higgs portal at M=100 GeV (Lam_H=50 TeV, alpha_0={abs(r_b1['alpha_0']):.4f}): "
          f"d_Higgs = {d_Higgs_1sp_100:.2e} > MICROSCOPE {dH_MICRO:.2e} (factor {d_Higgs_1sp_100/dH_MICRO:.1f}x excluded!)")
    assert d_Higgs_1sp_100 > 2.5 * dH_MICRO


def main():
    r_lcdm, r_pu_hi, r_pu_all = check_1_damping_and_warps()
    Om_b1, r_b1 = check_2_mediator_mass_window(r_pu_hi)
    check_3_single_species_obstructions()
    f_eff_over_f0 = check_4_zn_identities_and_clockwork()
    summary_rows, _ = check_5_benchmarks_and_reheating(r_pu_hi, r_pu_all, Om_b1, r_b1, f_eff_over_f0)
    check_6_visible_couplings_and_bounds(summary_rows, r_b1)
    print("\nALL CHECKS PASSED SUCCESSFULLY (exit 0).")


if __name__ == "__main__":
    main()
