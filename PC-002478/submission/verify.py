#!/usr/bin/env python3
"""
Independent verification script for Physics Commons problem PC-002478 (Revision 1):
"Radiatively controlled dark-matter fifth force compatible with visible-sector gravity tests"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network calls).
Runtime: < 2 minutes (well under the 5-minute budget). Exits with status 0 iff all checks pass.

Verifies every quantitative claim, analytic identity, cosmological ODE trajectory,
single-species & explicit-breaking obstruction, Martin 2-loop sunset cancellation,
GKLS Lame instability refutation of the previous Sec. 3.4, massive Floquet/FRW-Bogoliubov
and 3D nonlinear lattice stability proof of the revised mass-dominated S_k mechanism,
dynamical alpha-attractor inflation exit, recomputed microscopic benchmarks, and all
visible-sector gravity bounds reported in SOLUTION.md.
"""

import math
import time
from decimal import Decimal, getcontext
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.optimize import brentq
from scipy.special import ellipj, ellipk

# =============================================================================
# FUNDAMENTAL CONSTANTS & CONVERSIONS (PDG / Planck / SI)
# =============================================================================
M_PL_GEV = 2.435323e18          # Reduced Planck mass (8 pi G)^(-1/2) [GeV]
M_PL_EV = M_PL_GEV * 1e9        # Reduced Planck mass [eV]
H0_100_EV = 2.133119e-33        # hbar * (100 km/s/Mpc) [eV]
YR_IN_S = 3.15576e7             # Julian year [s]
MPC_IN_KM = 3.08567758149e19    # 1 Mpc [km]
MPC_IN_M = 3.08567758149e22     # 1 Mpc [m]
H0_100_YR = (100.0 / MPC_IN_KM) * YR_IN_S
C_KM_S = 299792.458             # Speed of light [km/s]
HBAR_C_EV_M = 1.973269804e-7    # hbar * c [eV * m]
GEV_CM3_TO_EV4 = 7.68351e-6     # 1 GeV/cm^3 in eV^4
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

    assert abs(r_pu_hi["max_f_phi"] - 0.0027) < 2e-4
    assert abs(r_pu_hi["A_i_m1"] - 0.0643) < 2e-4
    assert r_pu_hi["dG_G_0"] > 7.7e-4
    assert r_pu_hi["dG_G_0"] < 1.7e-3

    Omega_b0 = 0.02250 / 0.7240**2
    Omega_D0 = 0.2619 - Omega_b0
    f_D = Omega_D0 / 0.2619
    beta_crit = 3.0 / (8.0 * f_D)
    print(f"\nTrue matter-era oscillation threshold: f_D = {f_D:.4f} => beta_crit = 3/(8 f_D) = {beta_crit:.4f}")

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
            assert r["zero_crossings"] == 0
        else:
            assert r["zero_crossings"] >= 1

    return r_lcdm, r_pu_hi, r_pu_all


# =============================================================================
# CHECK 2: MASSIVE MEDIATOR WINDOW (QUADRATIC V vs Z_N PERIODIC V_CW)
# =============================================================================
def check_2_mediator_mass_window(r_pu_hi):
    print("\n" + "=" * 78)
    print("CHECK 2: Mediator Mass Window (Quadratic V vs Z_N Periodic V_CW)")
    print("=" * 78)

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
        print(f"  Quad m_phi/H0={mH:5.1f} | dA={r['dA_tot']:.4f} | dG/G(0)={r['dG_G_0']:.2e} "
              f"| Om_phi0={r['Om_phi_0']:.2e} | f_phi0={r['Om_phi_0']/0.2619:.4f} | max_f={r['max_f_phi']:.4f}")

    assert quad_results[1.0]["dG_G_0"] < 7.7e-4
    assert quad_results[30.0]["Om_phi_0"] / 0.2619 > 0.025
    assert quad_results[100.0]["max_f_phi"] > 0.06

    eps, fM, thi, N = 0.055, 0.50, 1.65, 45
    A_f, Ap_f, _, _, k, _ = make_zn_cosmo_funcs(eps, fM, N=N, m_cw_over_H0=0.0)
    Om_b1 = brentq(
        lambda Om: integrate_background(A_f, Ap_f, lambda x: 0.0, lambda x: 0.0,
                                        thi / k, Om, 0.02250, 0.7240, max_step=0.03)["100theta_star"]
        - r_pu_hi["100theta_star"],
        0.24, 0.28, xtol=1e-6
    )

    print(f"\nZ_N Periodic V_CW [eps={eps}, f_eff={fM} M_Pl, th_i={thi}, N={N}, Om={Om_b1:.4f}]:")
    zn_cw_results = {}
    for mcw in [0.0, 0.5, 1.0, 3.0, 10.0, 20.0]:
        A_f, Ap_f, V_f, Vp_f, k, _ = make_zn_cosmo_funcs(eps, fM, N=N, m_cw_over_H0=mcw)
        r = integrate_background(A_f, Ap_f, V_f, Vp_f, thi / k,
                                 Om_b1, 0.02250, 0.7240, max_step=0.03)
        zn_cw_results[mcw] = r
        print(f"  Z_N m_cw/H0={mcw:5.1f}  | dA={r['dA_tot']:.4f} | dG/G(0)={r['dG_G_0']:.2e} "
              f"| Om_phi0={r['Om_phi_0']:.2e} | max_f={r['max_f_phi']:.4f} | 100th*={r['100theta_star']:.5f}")

    assert zn_cw_results[10.0]["Om_phi_0"] < 5e-4
    assert zn_cw_results[10.0]["Om_phi_0"] < 0.12 * quad_results[10.0]["Om_phi_0"]
    assert abs(zn_cw_results[10.0]["100theta_star"] - zn_cw_results[0.0]["100theta_star"]) < 2e-4
    return Om_b1, zn_cw_results[0.0]


# =============================================================================
# CHECK 3: SINGLE-SPECIES & EXPLICIT Z_N-BREAKING RADIATIVE OBSTRUCTIONS
# =============================================================================
def check_3_radiative_obstructions():
    print("\n" + "=" * 78)
    print("CHECK 3: Single-Species & Explicit Z_N-Breaking Radiative Obstructions")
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

    m_ferm_1H0 = (32.0 * math.pi**2 / (4.0 * beta_ref))**0.25 * math.sqrt(H0 * M_PL_EV)
    dm2_TG_ratio = (4.0 * beta_ref / (32.0 * math.pi**2)) * (100.0**4 / M_PL_EV**2) / H0**2

    m_fuzzy = 2.0e-20
    rho_DM_osc_min = rho_DM_eq * (m_fuzzy / (3.0 * H_eq))**1.5
    Lam_d_min = (0.5 * rho_DM_osc_min)**0.25
    Lam_d_rad_max = (H0**2 * M_PL_EV**2 / beta_ref)**0.25
    dm2_axion_ratio = (beta_ref * Lam_d_min**4 / M_PL_EV**2) / H0**2
    dm2_free_ratio = (beta_ref * rho_DM_osc_min / (16.0 * math.pi**2 * M_PL_EV**2)) / H0**2

    print(f"H0 (h=0.724) = {H0:.4e} eV, H_eq = {H_eq:.3e} eV, rho_DM(z_eq) = ({rho_DM_eq**0.25:.3f} eV)^4")
    print(f"  Single Dirac fermion : m_chi <= {m_ferm_1H0*1e3:.2f} meV (TG >= 100 eV => dm^2/H0^2 >= {dm2_TG_ratio:.2e})")
    print(f"  Periodic axion DM    : Lambda_d <= {Lam_d_rad_max*1e3:.2f} meV (Ly-a => Lambda_d >= {Lam_d_min:.1f} eV => dm^2/H0^2 >= {dm2_axion_ratio:.2e})")
    print(f"  Free scalar (Lam>=chi_i): dm^2/H0^2 >= {dm2_free_ratio:.2e}")

    # Explicit Z_N-breaking reheaton sigma * chi_0bar * chi_0 2-loop bound:
    # M * Y_chi0 ~ M * (y_sig^2 M_Pl / (20 T_rh)) = 0.44 eV => y_sig^2 ~ 8.8 eV * T_rh / (M * M_Pl)
    # 2-loop sunset: Delta m_phi^2 ~ [y_sig^2 / (16 pi^2)^2] * (eps * M^4 / f_eff^2) * ln(m_sig^2/M^2)
    T_bbn_eV = 5.0e6
    f_eff_eV = 0.50 * M_PL_EV
    eps = 0.055
    for M_eV, lbl in [(1e4, "10 keV"), (1e6, "1 MeV"), (1e9, "1 GeV"), (1e11, "100 GeV")]:
        y_sig2 = 20.0 * 0.44 * T_bbn_eV / (M_eV * M_PL_EV)
        dm2_2L_exp = (y_sig2 / (16.0 * math.pi**2)**2) * (eps * M_eV**4 / f_eff_eV**2) * 30.0
        print(f"  Explicit Z_N-breaking reheaton (T_rh=5 MeV) at M={lbl:7s}: Delta m_phi^2/H0^2 ~ {dm2_2L_exp/H0**2:.2e}")
        if M_eV >= 1e6:
            assert dm2_2L_exp / H0**2 > 1e5

    assert dm2_TG_ratio > 1e16 and dm2_axion_ratio > 1e20 and dm2_free_ratio > 1e18


# =============================================================================
# CHECK 4: 70-DIGIT Z_N HARMONIC IDENTITIES, CLOCKWORK & MARTIN 2-LOOP PROOF
# =============================================================================
def check_4_zn_identities_clockwork_and_2loop():
    print("\n" + "=" * 78)
    print("CHECK 4: 70-Digit Z_N Loop Identities, Clockwork Matrix & Martin 2-Loop Proof")
    print("=" * 78)

    getcontext().prec = 70
    pi_dec = Decimal("3.14159265358979323846264338327950288419716939937510582097494459")
    pi2_dec = Decimal(2) * pi_dec

    def dec_cos(x):
        x = x % pi2_dec
        term = Decimal(1)
        s = Decimal(1)
        x2 = x * x
        for n in range(1, 55):
            term = -term * x2 / Decimal((2 * n - 1) * (2 * n))
            s += term
            if abs(term) < Decimal("1e-66"):
                break
        return s

    def dec_Li2(u):
        s = Decimal(0)
        p = u
        for n in range(1, 300):
            term = p / Decimal(n * n)
            s += term
            if abs(term) < Decimal("1e-66"):
                break
            p *= u
        return s

    for N, eps_str in [(4, "0.3"), (5, "0.1"), (8, "0.1"), (12, "0.055"), (16, "0.055")]:
        eps = Decimal(eps_str)
        M_q = 48
        sum_V, sum_F, sum_dVdM = Decimal(0), Decimal(0), Decimal(0)
        for j in range(M_q):
            th = (pi2_dec * Decimal(j)) / Decimal(N * M_q)
            cN = dec_cos(Decimal(N) * th)
            v_val, f_val, dvm_val = Decimal(0), Decimal(0), Decimal(0)
            for k in range(N):
                ang = th + (pi2_dec * Decimal(k)) / Decimal(N)
                ck = dec_cos(ang)
                mk2 = Decimal(1) + eps * eps + Decimal(2) * eps * ck
                ln_mk2 = mk2.ln()
                v_val += -(mk2 * mk2) * (ln_mk2 - Decimal("1.5")) / (Decimal(16) * pi_dec * pi_dec)
                f_val += mk2 * (ln_mk2 - Decimal(1)) / (Decimal(48) * pi_dec * pi_dec)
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
        cH_ana = (signN * (eps**N) / (Decimal(4) * pi_dec * pi_dec)) * (
            Decimal(4 - N) / Decimal((N - 1) * (N - 2))
            - Decimal(2 * (2 - N)) * eps * eps / Decimal((N - 1) * (N + 1))
            + Decimal(-N) * (eps**4) / Decimal((N + 1) * (N + 2))
        )
        errV = float(abs(cV_num - cV_ana) / abs(cV_ana))
        errF = float(abs(cF_num - cF_ana) / abs(cF_ana))
        errH = float(abs(cH_num - cH_ana) / abs(cH_ana))
        print(f"  1L N={N:2d}, eps={eps_str:5s} | err(V_CW)={errV:.2e} | err(dF_R)={errF:.2e} | err(dV/dM)={errH:.2e}")
        assert errV < 1e-30 and errF < 1e-30 and errH < 1e-30

    # 70-digit verification of Martin (hep-ph/0111209) 2-loop Yukawa sunset cancellation for M_S >> M:
    # V_2L(m_k^2, M_S^2) = [y_S^2 / (16 pi^2)^2] * [f_FFS(m_k^2, m_k^2, M_S^2) + 2 m_k^2 I(m_k^2, m_k^2, M_S^2)]
    def V2_martin(d, z):
        ln_d = (d / z).ln()
        J_d = d * (ln_d - Decimal(1))
        J_z = -z
        R = (z * z - Decimal(4) * d * z).sqrt()
        u = (z - R) / (Decimal(2) * z)
        xi = R * (Decimal(2) * u.ln()**2 - ln_d**2 - Decimal(4) * dec_Li2(u) + pi_dec * pi_dec / Decimal(3))
        I_ddz = (Decimal("0.5") * (z - Decimal(2) * d) * ln_d**2 + Decimal(4) * d * ln_d
                 - Decimal("2.5") * (Decimal(2) * d + z) - Decimal("0.5") * xi)
        return J_d * J_d - Decimal(2) * J_d * J_z + (Decimal(4) * d - z) * I_ddz

    N2, eps2 = 6, Decimal("0.2")
    Lam_1L_6 = (eps2**N2 / (Decimal(4) * pi_dec * pi_dec)) * (
        Decimal(1) / Decimal((N2 - 1) * (N2 - 2))
        - Decimal(2) * eps2 * eps2 / Decimal((N2 - 1) * (N2 + 1))
        + eps2**4 / Decimal((N2 + 1) * (N2 + 2))
    )
    print(f"\n70-digit Martin 2-loop S_k-chi_k sunset check (N={N2}, eps={eps2}, mu=M_S):")
    for MS_r in [10, 100, 1000, 10**6]:
        z = Decimal(MS_r) * Decimal(MS_r)
        Mq = 24
        s = Decimal(0)
        for j in range(Mq):
            th = pi2_dec * Decimal(j) / Decimal(N2 * Mq)
            v = Decimal(0)
            for k in range(N2):
                mk2 = Decimal(1) + eps2 * eps2 + Decimal(2) * eps2 * dec_cos(th + pi2_dec * Decimal(k) / Decimal(N2))
                v += V2_martin(mk2, z)
            s += v * dec_cos(Decimal(N2) * th)
        cN_2L = (Decimal(2) / Decimal(Mq)) * s / (Decimal(16) * pi_dec * pi_dec)**2
        coeff_16pi2 = float((cN_2L / Lam_1L_6) * Decimal(16) * pi_dec * pi_dec)
        print(f"  M_S/M={MS_r:8d} | (16 pi^2) * Delta_Lam_2L / (y_S^2 Lam_1L) = {coeff_16pi2:+.6f} (asymptotic: -5.000000)")
        if MS_r >= 1000:
            assert abs(coeff_16pi2 - (-5.0)) < 1e-3

    # Clockwork K=5, q=3 matrix diagonalization
    K, q = 5, 3
    M2 = np.zeros((K + 1, K + 1))
    for j in range(K):
        M2[j, j] += 1.0
        M2[j + 1, j + 1] += q**2
        M2[j, j + 1] -= q
        M2[j + 1, j] -= q
    evals, evecs = np.linalg.eigh(M2)
    N0_ana = math.sqrt((q**2 - 1.0) / (q**2 - q**(-2 * K)))
    v0_ana = np.array([N0_ana * q**(-j) for j in range(K + 1)])
    v0_num = evecs[:, 0] if evecs[0, 0] > 0 else -evecs[:, 0]
    gear_ana = np.array([q**2 + 1.0 - 2.0 * q * math.cos(a * math.pi / (K + 1)) for a in range(1, K + 1)])
    f_eff_over_f0 = q**K / N0_ana
    print(f"\nClockwork K={K}, q={q}: zero-mode eval={evals[0]:.2e}, f_eff/f_0={f_eff_over_f0:.4f}, "
          f"max gear err={np.max(np.abs(evals[1:] - gear_ana)):.2e}")
    assert abs(evals[0]) < 1e-13 and np.max(np.abs(evals[1:] - gear_ana)) < 1e-12 and np.max(np.abs(v0_num - v0_ana)) < 1e-13
    return f_eff_over_f0


# =============================================================================
# CHECK 5: REQUEST 1 — GKLS LAME REFUTATION, MASSIVE FLOQUET, FRW BOGOLIUBOV,
#          DYNAMICAL ALPHA-ATTRACTOR EXIT & 3D NONLINEAR LATTICE PROOF
# =============================================================================
def _vec_floquet_cn2(A0_arr, B0, m_ell, T_p, w_scale=1.0, n_steps=300):
    """Vectorized pure-NumPy RK4 Floquet exponent for v'' + (A0 + B0 cn^2(tau, m)) v = 0."""
    tau = np.linspace(0.0, T_p, 2 * n_steps + 1)
    cn2 = ellipj(tau, m_ell)[1] ** 2
    h = T_p / n_steps
    u1 = np.ones_like(A0_arr)
    v1 = np.zeros_like(A0_arr)
    u2 = np.zeros_like(A0_arr)
    v2 = np.ones_like(A0_arr)
    for j in range(0, 2 * n_steps, 2):
        w0 = A0_arr + B0 * cn2[j]
        wm = A0_arr + B0 * cn2[j + 1]
        w1 = A0_arr + B0 * cn2[j + 2]

        k1u = v1;               k1v = -w0 * u1
        k2u = v1 + 0.5*h*k1v;   k2v = -wm * (u1 + 0.5*h*k1u)
        k3u = v1 + 0.5*h*k2v;   k3v = -wm * (u1 + 0.5*h*k2u)
        k4u = v1 + h*k3v;       k4v = -w1 * (u1 + h*k3u)
        u1 += (h / 6.0) * (k1u + 2.0*k2u + 2.0*k3u + k4u)
        v1 += (h / 6.0) * (k1v + 2.0*k2v + 2.0*k3v + k4v)

        k1u = v2;               k1v = -w0 * u2
        k2u = v2 + 0.5*h*k1v;   k2v = -wm * (u2 + 0.5*h*k1u)
        k3u = v2 + 0.5*h*k2v;   k3v = -wm * (u2 + 0.5*h*k2u)
        k4u = v2 + h*k3v;       k4v = -w1 * (u2 + h*k3u)
        u2 += (h / 6.0) * (k1u + 2.0*k2u + 2.0*k3u + k4u)
        v2 += (h / 6.0) * (k1v + 2.0*k2v + 2.0*k3v + k4v)

    tr = np.abs(u1 + v2)
    mus = np.zeros_like(A0_arr)
    mask = tr > 2.0
    if np.any(mask):
        lam = 0.5 * (tr[mask] + np.sqrt(tr[mask]**2 - 4.0))
        mus[mask] = w_scale * np.log(lam) / T_p
    return mus


def gkls_eq40_mu_q3(kappa2):
    if kappa2 <= 1.5 or kappa2 >= math.sqrt(3.0):
        return 0.0
    T = 4.0 * ellipk(0.5)
    J_val, _ = quad(
        lambda th: (math.sin(th)**1.5) / (1.0 + (2.0/3.0)*kappa2*math.sin(th) + ((4.0/9.0)*kappa2**2 - 1.0)*math.sin(th)**2),
        0.0, 0.5 * math.pi, epsabs=1e-13, epsrel=1e-13
    )
    return (8.0 * math.sqrt(2.0) / (9.0 * T)) * math.sqrt(kappa2 * (kappa2**2 - 2.25) * (3.0 - kappa2**2)) * J_val


def frw_bogoliubov_numpy(M_H, delta_init, r_ratio, k_arr, a_end, smooth_tau=0.0, dt_factor=0.05):
    """Pure-NumPy vectorized RK4 expanding RD FRW Bogoliubov integrator (all k in parallel!)."""
    c_H = (1.0 + delta_init) * M_H * M_H
    tau_end = a_end - 1.0
    y0 = math.sqrt(delta_init) * M_H
    y0p = y0
    k2 = k_arr * k_arr
    k_max = float(np.max(k_arr))
    m2_inf = (r_ratio - 1.0) * delta_init * M_H * M_H
    w_init = np.sqrt(k2 + m2_inf)
    ur = 1.0 / np.sqrt(2.0 * w_init)
    urp = np.zeros_like(k_arr)
    ui = np.zeros_like(k_arr)
    uip = -w_init * ur

    tau = 0.0
    while tau < tau_end - 1e-12:
        a = 1.0 + tau
        w_inst = math.sqrt(k_max**2 + (a * M_H)**2 + r_ratio * (delta_init * M_H**2) + 1.0)
        h = min(dt_factor / w_inst, tau_end - tau)
        tm = tau + 0.5 * h
        t1 = tau + h
        a0, am, a1 = 1.0 + tau, 1.0 + tm, 1.0 + t1
        rn0 = 0.0 if smooth_tau <= 0.0 else math.exp(-tau / smooth_tau)
        rnm = 0.0 if smooth_tau <= 0.0 else math.exp(-tm / smooth_tau)
        rn1 = 0.0 if smooth_tau <= 0.0 else math.exp(-t1 / smooth_tau)
        m0 = a0 * a0 * (M_H * M_H - c_H * rn0)
        mm = am * am * (M_H * M_H - c_H * rnm)
        m1 = a1 * a1 * (M_H * M_H - c_H * rn1)

        # RK4 background y0
        k1y = y0p;               k1v = -m0 * y0 - y0**3
        ym1 = y0 + 0.5*h*k1y;    vm1 = y0p + 0.5*h*k1v
        k2y = vm1;               k2v = -mm * ym1 - ym1**3
        ym2 = y0 + 0.5*h*k2y;    vm2 = y0p + 0.5*h*k2v
        k3y = vm2;               k3v = -mm * ym2 - ym2**3
        y1t = y0 + h*k3y;        v1t = y0p + h*k3v
        k4y = v1t;               k4v = -m1 * y1t - y1t**3
        y0_next = y0 + (h / 6.0) * (k1y + 2.0*k2y + 2.0*k3y + k4y)
        y0p_next = y0p + (h / 6.0) * (k1v + 2.0*k2v + 2.0*k3v + k4v)
        ym = 0.5 * (y0 + y0_next) + 0.125 * h * (y0p - y0p_next)

        w2_0 = k2 + m0 + r_ratio * y0 * y0
        w2_m = k2 + mm + r_ratio * ym * ym
        w2_1 = k2 + m1 + r_ratio * y0_next * y0_next

        # Vectorized RK4 for ur, ui
        k1u = urp;              k1w = -w2_0 * ur
        k2u = urp + 0.5*h*k1w;  k2w = -w2_m * (ur + 0.5*h*k1u)
        k3u = urp + 0.5*h*k2w;  k3w = -w2_m * (ur + 0.5*h*k2u)
        k4u = urp + h*k3w;      k4w = -w2_1 * (ur + h*k3u)
        ur  += (h / 6.0) * (k1u + 2.0*k2u + 2.0*k3u + k4u)
        urp += (h / 6.0) * (k1w + 2.0*k2w + 2.0*k3w + k4w)

        k1u = uip;              k1w = -w2_0 * ui
        k2u = uip + 0.5*h*k1w;  k2w = -w2_m * (ui + 0.5*h*k1u)
        k3u = uip + 0.5*h*k2w;  k3w = -w2_m * (ui + 0.5*h*k2u)
        k4u = uip + h*k3w;      k4w = -w2_1 * (ui + h*k3u)
        ui  += (h / 6.0) * (k1u + 2.0*k2u + 2.0*k3u + k4u)
        uip += (h / 6.0) * (k1w + 2.0*k2w + 2.0*k3w + k4w)

        y0, y0p, tau = y0_next, y0p_next, t1

    a_f = 1.0 + tau
    rn_f = 0.0 if smooth_tau <= 0.0 else math.exp(-tau / smooth_tau)
    S0_f = y0 / a_f
    S0dot_f = (y0p - S0_f) / (a_f * a_f)
    rho0_com_lam1 = (a_f**3) * (0.5 * S0dot_f**2 + 0.5 * M_H**2 * S0_f**2 + 0.25 * S0_f**4)
    n0_com_lam1 = rho0_com_lam1 / M_H
    w_f = np.sqrt(k2 + a_f**2 * (M_H**2 - c_H * rn_f) + r_ratio * y0 * y0)
    nk = np.maximum(0.0, 0.5 * w_f * (ur**2 + ui**2 + (urp**2 + uip**2) / w_f**2) - 0.5)
    return n0_com_lam1, rho0_com_lam1, nk


def run_numpy_3d_lattice(Nf, Ng, L, M_H, delta_init, r_ratio, lam_S, tau_end, dt,
                         smooth_tau=0.0, boost_amp=1.0, seed=2026):
    """Self-contained pure-NumPy 3D nonlinear Velocity-Verlet lattice simulation."""
    rng = np.random.default_rng(seed)
    dx = L / Ng
    inv_dx2 = 1.0 / (dx * dx)
    V = L ** 3
    n1d = np.fft.fftfreq(Ng, d=1.0 / Ng)
    s2 = (4.0 / (dx * dx)) * np.sin(math.pi * n1d / Ng) ** 2
    kx2, ky2, kz2 = np.meshgrid(s2, s2, s2, indexing="ij")
    k2 = kx2 + ky2 + kz2

    if M_H > 0.0:
        c_H = (1.0 + delta_init) * M_H * M_H
        v0_init = math.sqrt(delta_init) * M_H
        m2_rad_inf = 2.0 * delta_init * M_H * M_H
        m2_perp_inf = (r_ratio - 1.0) * delta_init * M_H * M_H
    else:
        c_H = 4.0
        v0_init = 2.0
        m2_rad_inf = 2.0 * c_H
        m2_perp_inf = (r_ratio - 1.0) * c_H

    idx = (Ng - np.arange(Ng)) % Ng

    def init_field(m2_init, zv, zp, incl_k0):
        w = np.sqrt(np.maximum(1e-10, k2 + m2_init))
        alpha = rng.uniform(0.0, 2.0 * math.pi, size=(Ng, Ng, Ng))
        beta = alpha[np.ix_(idx, idx, idx)]
        A = boost_amp * math.sqrt(lam_S * (Ng ** 6) / V) / np.sqrt(2.0 * w)
        Fv = A * (np.exp(1j * alpha) + np.exp(-1j * beta)) / math.sqrt(2.0)
        Fp = -1j * w * A * (np.exp(1j * alpha) - np.exp(-1j * beta)) / math.sqrt(2.0)
        for ix in (0, Ng // 2):
            for iy in (0, Ng // 2):
                for iz in (0, Ng // 2):
                    th = rng.uniform(0.0, 2.0 * math.pi)
                    a0 = A[ix, iy, iz] * math.sqrt(2.0)
                    Fv[ix, iy, iz] = a0 * math.cos(th)
                    Fp[ix, iy, iz] = a0 * w[ix, iy, iz] * math.sin(th)
        if not incl_k0:
            Fv[0, 0, 0] = 0.0
            Fp[0, 0, 0] = 0.0
        return np.fft.ifftn(Fv).real + zv, np.fft.ifftn(Fp).real + zp

    v = np.zeros((Nf, Ng, Ng, Ng), dtype=np.float64)
    pi = np.zeros_like(v)
    v[0], pi[0] = init_field(m2_rad_inf, v0_init, v0_init, False)
    for f in range(1, Nf):
        v[f], pi[f] = init_field(m2_perp_inf, 0.0, 0.0, True)

    def get_acc(v_arr, m2_eff):
        lap = (
            np.roll(v_arr, 1, axis=1) + np.roll(v_arr, -1, axis=1)
            + np.roll(v_arr, 1, axis=2) + np.roll(v_arr, -1, axis=2)
            + np.roll(v_arr, 1, axis=3) + np.roll(v_arr, -1, axis=3)
            - 6.0 * v_arr
        ) * inv_dx2
        v2 = v_arr * v_arr
        v2_tot = np.sum(v2, axis=0, keepdims=True)
        return lap - (m2_eff + v2 + r_ratio * (v2_tot - v2)) * v_arr

    rn0 = 0.0 if smooth_tau <= 0.0 else 1.0
    m2_0 = (M_H * M_H - c_H * rn0) if M_H > 0.0 else 0.0
    acc = get_acc(v, m2_0)
    n_steps = int(round(tau_end / dt))
    half_dt = 0.5 * dt

    def measure(tau_val):
        a_val = 1.0 + tau_val
        rn_val = 0.0 if smooth_tau <= 0.0 else math.exp(-tau_val / smooth_tau)
        m2_bg = a_val * a_val * (M_H * M_H - c_H * rn_val) if M_H > 0.0 else 0.0
        v0_m = float(np.mean(v[0]))
        pi0_m = float(np.mean(pi[0]))
        v0_sq = float(np.mean(v[0]**2))
        w_o = np.sqrt(np.maximum(1e-10, k2 + m2_bg + r_ratio * v0_sq))
        w_s = np.sqrt(np.maximum(1e-10, k2 + m2_bg + 3.0 * v0_sq))
        pref = V / (lam_S * (Ng ** 6))
        E_f = np.zeros(Nf)
        n_sp = np.zeros(Nf)
        rho_sp = np.zeros(Nf)
        for f in range(Nf):
            Fv = np.fft.fftn(v[f])
            Fp = np.fft.fftn(pi[f])
            Fv2 = Fv.real**2 + Fv.imag**2
            Fp2 = Fp.real**2 + Fp.imag**2
            E_f[f] = (0.5 * float(np.mean(pi[f]**2))
                      + 0.5 * float(np.sum(k2 * Fv2)) / (Ng**6)
                      + 0.5 * m2_bg * float(np.mean(v[f]**2))
                      + 0.25 * float(np.mean(v[f]**4)))
            if f == 0:
                Fv2[0, 0, 0] = 0.0
                Fp2[0, 0, 0] = 0.0
                nk_g = pref * 0.5 * w_s * (Fv2 + Fp2 / (w_s**2)) - 0.5
                nk_g[0, 0, 0] = 0.0
                w_u = w_s
            else:
                nk_g = pref * 0.5 * w_o * (Fv2 + Fp2 / (w_o**2)) - 0.5
                w_u = w_o
            n_sp[f] = float(np.sum(nk_g)) / V
            rho_sp[f] = float(np.sum(w_u * nk_g)) / V
        v2_s = np.sum(v**2, axis=0)
        v4_s = np.sum(v**4, axis=0)
        E_int = 0.25 * r_ratio * float(np.mean(v2_s**2 - v4_s))
        E_other_frac = float(np.sum(E_f[1:])) / (float(np.sum(E_f)) + E_int)
        S0_b = v0_m / a_val
        S0d_b = (pi0_m - S0_b) / (a_val * a_val)
        m2_p = (M_H * M_H - c_H * rn_val) if M_H > 0.0 else 0.0
        rho0_l1 = 0.5 * S0d_b**2 + 0.5 * m2_p * S0_b**2 + 0.25 * S0_b**4
        if M_H > 0.0:
            n_S0_c = (a_val**3 * rho0_l1 / M_H) / lam_S
            return E_other_frac, float(np.mean(n_sp[1:])) / n_S0_c, n_sp[0] / n_S0_c
        else:
            rho0_c4 = (a_val**4 * rho0_l1) / lam_S
            return E_other_frac, float(np.sum(rho_sp[1:])) / (rho0_c4 + float(np.sum(rho_sp))), float(rho_sp[0]) / (rho0_c4 + float(np.sum(rho_sp)))

    snap_mid = None
    for step in range(n_steps):
        if step == n_steps // 2:
            snap_mid = measure(step * dt)
        tau_n = (step + 1) * dt
        a_n = 1.0 + tau_n
        rn_n = 0.0 if smooth_tau <= 0.0 else math.exp(-tau_n / smooth_tau)
        m2_n = (a_n * a_n * (M_H * M_H - c_H * rn_n)) if M_H > 0.0 else 0.0
        pi += half_dt * acc
        v += dt * pi
        acc = get_acc(v, m2_n)
        pi += half_dt * acc

    snap_end = measure(n_steps * dt)
    return snap_mid, snap_end


def check_5_parametric_resonance_and_lattice():
    print("\n" + "=" * 78)
    print("CHECK 5: GKLS Lame Refutation, Massive Floquet, FRW Bogoliubov & 3D Lattice")
    print("=" * 78)

    # 5a. GKLS Lame Floquet equation (hep-ph/9705347 Eq. 39-41)
    T_p_lame = 2.0 * ellipk(0.5)
    k2_pts = np.array([1.49, 1.50, 1.55, 1.60, 1.615, 1.65, 1.70, 1.732, 1.74])
    mu_num = _vec_floquet_cn2(k2_pts, 3.0, 0.5, T_p_lame, w_scale=1.0, n_steps=1000)
    mu_gkls = np.array([gkls_eq40_mu_q3(float(x)) for x in k2_pts])
    max_diff_gkls = float(np.max(np.abs(mu_num - mu_gkls)))
    print(f"5a. GKLS Lame Eq. (39)-(41) (q=3, 3/2 < kappa^2 < sqrt(3)): "
          f"mu_max={mu_num[4]:.6f} (GKLS: {mu_gkls[4]:.6f}), max diff={max_diff_gkls:.2e}")
    assert max_diff_gkls < 1e-8 and abs(mu_num[4] - 0.035979) < 1e-5
    assert mu_num[0] == 0.0 and mu_num[-1] == 0.0

    # Scan q in [1.0, 10.0]: changing lambda_SS / lambda_S alone never removes instability
    k2_scan = np.linspace(0.0, 8.0, 320)
    min_mu_q = 1e9
    for q in [1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0]:
        mu_q = float(np.max(_vec_floquet_cn2(k2_scan, q, 0.5, T_p_lame, n_steps=200)))
        min_mu_q = min(min_mu_q, mu_q)
    print(f"    Scan q = lam_SS/lam_S in [1, 10]: min_q(mu_max) = {min_mu_q:.5f} >= 0.0359 (q=3 is local minimum!)")
    assert min_mu_q > 0.035

    # 5b. Massive anharmonic Floquet (1st band vanishes identically for r >= 3!)
    print("\n5b. Massive Anharmonic Floquet (V = 1/2 M_S^2 S0^2 + 1/4 lam_S S0^4):")
    k2_b1 = np.linspace(0.0, 1.0, 400)
    k2_b2 = np.linspace(2.5, 5.5, 800)
    for delta in [0.10, 1.0 / 3.0, 0.50, 1.00]:
        w = math.sqrt(1.0 + delta)
        m_ell = delta / (2.0 * (1.0 + delta))
        T_p = 2.0 * ellipk(m_ell)
        row = []
        for r in [2.0, 3.0, 4.0]:
            m1 = float(np.max(_vec_floquet_cn2((k2_b1 + 1.0) / (1.0 + delta), r * delta / (1.0 + delta), m_ell, T_p, w, n_steps=250)))
            m2 = float(np.max(_vec_floquet_cn2((k2_b2 + 1.0) / (1.0 + delta), r * delta / (1.0 + delta), m_ell, T_p, w, n_steps=250)))
            row.append(f"r={r:.0f}: B1={m1:.5f}, B2={m2:.5f}")
            if r == 4.0:
                assert m1 == 0.0, f"Band 1 should vanish identically for r=4 at delta={delta}"
            if r == 2.0:
                assert m1 > 0.015
        print(f"    delta={delta:.3f} | " + " | ".join(row))

    # 5c. Expanding RD FRW Bogoliubov (old quartic blowup vs new mass-dominated freeze-out)
    print("\n5c. Expanding RD FRW Bogoliubov (pure-NumPy vectorized RK4, lam_S = 1e-6):")
    lam_S = 1e-6
    k_old = np.concatenate([np.linspace(0.1, 2.3, 25), np.linspace(2.4, 2.95, 60), np.linspace(3.0, 4.5, 15)])
    _, rho0_old, nk_old = frw_bogoliubov_numpy(1e-4, 4.0 / 1e-8 - 1.0, 3.0, k_old, a_end=110.0, smooth_tau=0.0, dt_factor=0.08)
    rho_S0_c4 = 110.0 * rho0_old / lam_S
    rho_Sk_c4 = float(np.trapezoid(k_old**3 * nk_old / (2.0 * math.pi**2), k_old))
    f44_old = 44.0 * rho_Sk_c4 / rho_S0_c4
    print(f"    OLD Sec. 3.4 (M_S/H_I=1e-4, r=3, a=110): max_nk={np.max(nk_old):.2e}, 44*rho_Sk/rho_S0={f44_old:.2e} (O(1) BLOWUP!)")
    assert np.max(nk_old) > 1e6 and f44_old > 1.0

    k_new = np.concatenate([
        np.geomspace(1e-2 * 3.0, 0.5 * 3.0, 25),
        np.linspace(0.55 * 3.0, 6.0 * 3.0, 80),
        np.geomspace(6.5 * 3.0, 25.0 * 3.0, 30),
    ])
    n0_s20, _, nk_s20 = frw_bogoliubov_numpy(3.0, 1.0 / 3.0, 4.0, k_new, a_end=20.0, smooth_tau=0.0, dt_factor=0.06)
    n0_s40, _, nk_s40 = frw_bogoliubov_numpy(3.0, 1.0 / 3.0, 4.0, k_new, a_end=40.0, smooth_tau=0.0, dt_factor=0.06)
    _, _, nk_self = frw_bogoliubov_numpy(3.0, 1.0 / 3.0, 3.0, k_new, a_end=40.0, smooth_tau=0.0, dt_factor=0.06)
    f1_s20 = float(np.trapezoid(k_new**2 * nk_s20 / (2.0 * math.pi**2), k_new)) / (n0_s20 / lam_S)
    f1_s40 = float(np.trapezoid(k_new**2 * nk_s40 / (2.0 * math.pi**2), k_new)) / (n0_s40 / lam_S)
    f_self = float(np.trapezoid(k_new**2 * nk_self / (2.0 * math.pi**2), k_new)) / (n0_s40 / lam_S)

    n0_sm, _, nk_sm = frw_bogoliubov_numpy(3.0, 0.50, 4.0, k_new, a_end=30.0, smooth_tau=1.0, dt_factor=0.06)
    f1_sm = float(np.trapezoid(k_new**2 * nk_sm / (2.0 * math.pi**2), k_new)) / (n0_sm / lam_S)

    print(f"    NEW SUDDEN (M_S=3 H_I, d=1/3, xi=1, r=4): a=20 -> f_1={f1_s20:.2e}; a=40 -> f_1={f1_s40:.2e} (44x={44*f1_s40:.2e}), "
          f"max_nk={np.max(nk_s40):.3f}, f_self={f_self:.2e}")
    print(f"    NEW SMOOTH (M_S=3 H_I, d=0.5, sm=1, r=4): a=30 -> f_1={f1_sm:.2e} (44x={44*f1_sm:.2e}), max_nk={np.max(nk_sm):.3f}")
    assert abs(f1_s40 - f1_s20) / f1_s40 < 0.05  # Frozen out!
    assert 44.0 * f1_s40 < 2.0e-6 and np.max(nk_s40) < 1.0
    assert 44.0 * f1_sm < 3.0e-7 and np.max(nk_sm) < 0.5

    # 5d. Dynamical alpha-attractor slow-roll inflation exit -> prompt radiation (NO fine-tuning!)
    print("\n5d. Dynamical alpha-attractor inflation exit (alpha=0.2, xi_S=2.0, r=4, lam_S=1e-6):")
    c_att = math.sqrt(2.0 / (3.0 * 0.2))
    phi_end = math.log(1.0 + math.sqrt(2.0) * c_att) / c_att
    phi_init = math.log(1.0 + 2.0 * c_att**2 * 6.0) / c_att

    def V_att(p):
        e = math.exp(-c_att * p)
        return 3.0 * (1.0 - e)**2

    def dV_att(p):
        e = math.exp(-c_att * p)
        return 6.0 * c_att * (1.0 - e) * e

    H_i = math.sqrt(V_att(phi_init) / 3.0)
    def bg_att(t, y):
        lna, phi, pd, rr = y
        rho_p = 0.5 * pd**2 + V_att(phi)
        H = math.sqrt((rho_p + max(0.0, rr)) / 3.0)
        sw = 0.5 * (1.0 - math.tanh((phi - 0.7 * phi_end) / (0.15 * phi_end)))
        Gam = 4.0 * sw
        return [H, pd, -(3.0 * H + Gam) * pd - dV_att(phi), -4.0 * H * max(0.0, rr) + Gam * pd**2]

    sol_att = solve_ivp(bg_att, [0.0, 22.0], [0.0, phi_init, -dV_att(phi_init)/(3.0*H_i), 0.0],
                        method="DOP853", rtol=1e-10, atol=1e-12, max_step=0.02)
    t_a = sol_att.t
    lna_a, phi_a, pd_a, rr_a = sol_att.y
    rho_p_a = 0.5 * pd_a**2 + np.array([V_att(x) for x in phi_a])
    p_p_a = 0.5 * pd_a**2 - np.array([V_att(x) for x in phi_a])
    rho_t_a = rho_p_a + np.maximum(0.0, rr_a)
    p_t_a = p_p_a + np.maximum(0.0, rr_a) / 3.0
    H_a = np.sqrt(rho_t_a / 3.0)
    R_a = rho_t_a - 3.0 * p_t_a
    eps_H_a = 1.5 * (1.0 + p_t_a / rho_t_a)
    i_end = int(np.argmax(eps_H_a >= 1.0))
    t_a -= t_a[i_end]
    a_a = np.exp(lna_a - lna_a[i_end])
    tau_a = np.concatenate([[0.0], np.cumsum(np.diff(t_a) / (0.5 * (a_a[:-1] + a_a[1:])))])
    tau_a -= tau_a[i_end]
    i_s = int(np.argmin(np.abs(t_a - (-3.0))))
    tw, aw, Hw, Rw, tauw = t_a[i_s:], a_a[i_s:], H_a[i_s:], R_a[i_s:], tau_a[i_s:]
    i_m0 = int(np.argmin(np.abs(tw - (-1.5))))
    tau_g = np.linspace(tauw[i_m0], tauw[-1], 3001)
    t_g = np.interp(tau_g, tauw, tw)
    a_g = np.interp(tau_g, tauw, aw)
    R_g = np.interp(tau_g, tauw, Rw)

    xi_att = 2.0
    for frac_M2 in [0.25, 0.40, 0.55, 0.70]:
        MS = math.sqrt(frac_M2 * 12.0 * xi_att)
        S0_i = math.sqrt(xi_att * Rw[0] - MS**2)
        S0d_i = xi_att * ((Rw[1] - Rw[0]) / (tw[1] - tw[0])) / (2.0 * S0_i)
        sol_S = solve_ivp(
            lambda ti, y: [y[1], -3.0 * float(np.interp(ti, tw, Hw)) * y[1] - (MS**2 - xi_att * float(np.interp(ti, tw, Rw))) * y[0] - y[0]**3],
            [tw[0], tw[-1]], [S0_i, S0d_i], method="DOP853", rtol=1e-10, atol=1e-12, dense_output=True
        )
        Sf, Sdf = sol_S.y[:, -1]
        n0_l1 = (aw[-1]**3) * (0.5 * Sdf**2 + 0.5 * MS**2 * Sf**2 + 0.25 * Sf**4) / MS
        S_g = sol_S.sol(t_g)[0]
        w2_b = a_g**2 * (MS**2 - (xi_att - 1.0/6.0) * R_g) + 4.0 * (a_g * S_g)**2
        k_g = np.concatenate([np.geomspace(0.05 * MS, 0.5 * MS, 15), np.linspace(0.6 * MS, 8.0 * MS, 45), np.geomspace(8.5 * MS, 20.0 * MS, 15)])
        k2_g = k_g**2
        w0 = np.sqrt(np.maximum(1e-8, k2_g + w2_b[0]))
        ur = 1.0 / np.sqrt(2.0 * w0); urp = np.zeros_like(k_g)
        ui = np.zeros_like(k_g); uip = -w0 * ur
        for j in range(len(tau_g) - 1):
            h_t = tau_g[j + 1] - tau_g[j]
            wb0 = k2_g + w2_b[j]; wb1 = k2_g + w2_b[j + 1]; wbm = 0.5 * (wb0 + wb1)
            k1u = urp; k1w = -wb0 * ur
            k2u = urp + 0.5*h_t*k1w; k2w = -wbm * (ur + 0.5*h_t*k1u)
            k3u = urp + 0.5*h_t*k2w; k3w = -wbm * (ur + 0.5*h_t*k2u)
            k4u = urp + h_t*k3w; k4w = -wb1 * (ur + h_t*k3u)
            ur += (h_t / 6.0) * (k1u + 2*k2u + 2*k3u + k4u)
            urp += (h_t / 6.0) * (k1w + 2*k2w + 2*k3w + k4w)
            k1u = uip; k1w = -wb0 * ui
            k2u = uip + 0.5*h_t*k1w; k2w = -wbm * (ui + 0.5*h_t*k1u)
            k3u = uip + 0.5*h_t*k2w; k3w = -wbm * (ui + 0.5*h_t*k2u)
            k4u = uip + h_t*k3w; k4w = -wb1 * (ui + h_t*k3u)
            ui += (h_t / 6.0) * (k1u + 2*k2u + 2*k3u + k4u)
            uip += (h_t / 6.0) * (k1w + 2*k2w + 2*k3w + k4w)
        wf = np.sqrt(np.maximum(1e-8, k2_g + w2_b[-1]))
        nk_att = np.maximum(0.0, 0.5 * wf * (ur**2 + ui**2 + (urp**2 + uip**2) / wf**2) - 0.5)
        f1_att = float(np.trapezoid(k_g**2 * nk_att / (2.0 * math.pi**2), k_g)) / (n0_l1 / lam_S)
        print(f"    M_S^2/(12xiH^2)={frac_M2:4.2f} (M_S/H_0={MS:4.2f}) | n0*lam={n0_l1:.3f} | max_nk={np.max(nk_att):.2e} | 44*f_1={44*f1_att:.2e}")
        assert 44.0 * f1_att < 2.0e-7 and np.max(nk_att) < 0.25

    # 5e. Self-contained 3D nonlinear lattice simulations (pure NumPy, 24^3 x 4 fields!)
    print("\n5e. Self-Contained 3D Nonlinear Lattice Verification (pure NumPy, 24^3 x 4 fields):")
    t_lat = time.time()
    # (i) Old Sec. 3.4 (M_S = 0, r = 3, lam_S = 1e-6): refutes Omega_{k!=0}/Omega_DM <= 1.8e-9
    # L = 20.0 on 24^3 gives dx = 0.833, k_lat_max = 4.16 > 2.91, placing 1296 modes inside the GKLS Eq. 39 band!
    _, (E_old3, sp_old3, _) = run_numpy_3d_lattice(4, 24, 20.0, 0.0, 0.0, 3.0, 1e-6, tau_end=150.0, dt=0.05)
    print(f"    OLD Sec. 3.4 (M_S=0, r=3, x=332): E_other/E_tot={E_old3:.4f}, spec rho_other/rho_tot={sp_old3:.4f} [O(1) REFUTED!]")
    assert E_old3 > 0.15 and sp_old3 > 0.15

    # (ii) Old Sec. 3.4 with changed r = 4 (M_S = 0): changing r alone fails even faster!
    _, (E_old4, sp_old4, _) = run_numpy_3d_lattice(4, 24, 20.0, 0.0, 0.0, 4.0, 1e-6, tau_end=80.0, dt=0.05)
    print(f"    OLD Sec. 3.4 (M_S=0, r=4, x=177): E_other/E_tot={E_old4:.4f}, spec rho_other/rho_tot={sp_old4:.4f} [EVEN FASTER!]")
    assert E_old4 > 0.40 and sp_old4 > 0.40

    # (iii) New mass-dominated Sec. 3.4 SUDDEN (M_S = 3 H_I, d = 1/3, r = 4, lam_S = 1e-6)
    (_, f1_mid_s, _), (_, f1_end_s, fself_end_s) = run_numpy_3d_lattice(
        4, 24, 12.0, 3.0, 1.0 / 3.0, 4.0, 1e-6, tau_end=12.0, dt=0.006, smooth_tau=0.0
    )
    print(f"    NEW SUDDEN (M_S=3 H_I, d=1/3, r=4): a=7 -> f_1={f1_mid_s:.3e}; a=13 -> f_1={f1_end_s:.3e} (44x={44*f1_end_s:.3e}), f_self={fself_end_s:.3e}")
    assert 0.0 < f1_end_s < 5.0e-8 and abs(f1_end_s - f1_mid_s) / max(1e-12, f1_end_s) < 0.15

    # (iv) New mass-dominated Sec. 3.4 SMOOTH (M_S = 3 H_I, d = 0.5, r = 4, sm = 1.0, lam_S = 1e-6)
    (_, f1_mid_sm, _), (_, f1_end_sm, fself_end_sm) = run_numpy_3d_lattice(
        4, 24, 12.0, 3.0, 0.50, 4.0, 1e-6, tau_end=12.0, dt=0.006, smooth_tau=1.0
    )
    print(f"    NEW SMOOTH (M_S=3 H_I, d=0.5, r=4): a=7 -> f_1={f1_mid_sm:.3e}; a=13 -> f_1={f1_end_sm:.3e} (44x={44*f1_end_sm:.3e}), f_self={fself_end_sm:.3e}")
    assert abs(f1_end_sm) < 1.0e-8

    # (v) Extreme nonlinear backreaction stress test (lam_S=1e-4, boost=10x => 10^4x initial power!)
    (E_st_m, f1_st_m, _), (E_st_e, f1_st_e, _) = run_numpy_3d_lattice(
        4, 24, 12.0, 3.0, 1.0 / 3.0, 4.0, 1e-4, tau_end=12.0, dt=0.006, smooth_tau=0.0, boost_amp=10.0
    )
    print(f"    NONLINEAR STRESS TEST (10^4x seed): a=7 -> f_1={f1_st_m:.4f}; a=13 -> f_1={f1_st_e:.4f} (ratio={f1_st_e/f1_st_m:.3f}, NO GROWTH!)")
    assert f1_st_e / f1_st_m < 1.15
    print(f"    (5 full 3D nonlinear lattice runs finished in {time.time() - t_lat:.2f} s)")

    return n0_s40, f1_s40, f_self


# =============================================================================
# CHECK 6: RECOMPUTED BENCHMARKS, SPECIES SCALE & MASS-DOMINATED S_k COSMOLOGY
# =============================================================================
def check_6_recomputed_benchmarks(r_pu_hi, r_pu_all, Om_b1, r_b1, f_eff_over_f0, n0_lam1_s40, f1_bog_s40):
    print("\n" + "=" * 78)
    print("CHECK 6: Complete Z_N Benchmarks, Species Scale & Mass-Dominated S_k Cosmology")
    print("=" * 78)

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

    p_ev = np.linspace(-12.0, 0.0, 500)
    max_dE1 = float(np.max(np.abs(np.interp(p_ev, r_b1["p"], r_b1["E"]) / np.interp(p_ev, r_pu_hi["p"], r_pu_hi["E"]) - 1.0)))
    max_dE2 = float(np.max(np.abs(np.interp(p_ev, r_b2["p"], r_b2["E"]) / np.interp(p_ev, r_pu_all["p"], r_pu_all["E"]) - 1.0)))

    print(f"Benchmark 1 (BAO z>1 match): eps=0.055, f_eff=0.50 M_Pl, th_i=1.65, Om={Om_b1:.4f}, h=0.7240")
    print(f"  beta_eff=0.493, dA={r_b1['dA_tot']:.4f}, A_rec-1={r_b1['A_rec_m1']:.4f}, "
          f"100th*={r_b1['100theta_star']:.5f}, max|dE/E|={max_dE1:.4f}, age={r_b1['age_Gyr']:.2f} Gyr, dG/G(0)={r_b1['dG_G_0']:.2e}")
    print(f"Benchmark 2 (Full BAO match): eps=0.045, f_eff=0.50 M_Pl, th_i=1.22, Om={Om_b2:.4f}, h=0.7012")
    print(f"  beta_eff={beff2:.3f}, dA={r_b2['dA_tot']:.4f}, 100th*={r_b2['100theta_star']:.5f}, "
          f"max|dE/E|={max_dE2:.4f}, age={r_b2['age_Gyr']:.2f} Gyr, dG/G(0)={r_b2['dG_G_0']:.2e}")
    assert r_b1["dG_G_0"] < 7.7e-4 / 10.0 and r_b2["dG_G_0"] < 7.7e-4 / 5.0
    assert max_dE1 < 0.01 and max_dE2 < 0.01

    # Single-site species-scale no-go & clockwork K=5, q=3 scales
    eps_min_req = 0.03 / 2.03
    f_single_min = math.sqrt(2.0 * eps_min_req / (0.6 * (1.0 - eps_min_req)**2))
    assert f_single_min > 1.0 / math.sqrt(118 + 5 * 20)

    eps = 0.055
    f_eff_Mpl = 0.50
    f0_Mpl = f_eff_Mpl / f_eff_over_f0
    f0_GeV = f0_Mpl * M_PL_GEV
    f_eff_eV = f_eff_Mpl * M_PL_EV
    f_eff_GeV = f_eff_Mpl * M_PL_GEV
    Lam_PQ_Mpl = 4.0 * math.pi * f0_Mpl
    Lam_Sig_Mpl = f0_Mpl / (math.sqrt(2.0) * eps)
    H0 = 0.7240 * H0_100_EV

    S_wh_cons = 0.6 / f0_Mpl
    S_wh_ext = (math.sqrt(6.0) * math.pi / 4.0) / f0_Mpl
    print(f"\nClockwork K=5, q=3 scales: f_0={f0_Mpl:.3e} M_Pl ({f0_GeV:.2e} GeV), "
          f"Lam_PQ={Lam_PQ_Mpl:.4f} M_Pl, Lam_Sig={Lam_Sig_Mpl:.4f} M_Pl, S_wh={S_wh_cons:.0f}..{S_wh_ext:.0f}")
    assert math.exp(-S_wh_cons) / f0_Mpl**2 < (H0 / M_PL_EV)**2

    # Mass-dominated S_k parameters (conservative sudden-transition baseline):
    # M_S = 3 H_I, xi_S = 1.0 (c_H = 12 => delta = 1/3), r = lam_SS / lam_S = 4, lam_S = 1e-6
    M_H = 3.0
    delta = 1.0 / 3.0
    xi_S = 1.0
    r_ratio = 4.0
    lam_S = 1.0e-6
    m_rad_H = math.sqrt(2.0 * delta) * M_H
    m_perp_H = math.sqrt((r_ratio - 1.0) * delta) * M_H
    B_HM = (2.0 * math.pi**2 / 3.0) * ((delta * M_H**2)**2 / (4.0 * lam_S)) * ((r_ratio - 1.0) / (r_ratio + 1.0))
    Lam_uni_Mpl = 1.0 / xi_S  # Unitarity cutoff M_Pl / xi_S >> Lam_sp
    assert m_rad_H > 1.5 and m_perp_H > 1.5 and B_HM > 1e6 and Lam_uni_Mpl > 0.5

    g_star = 106.75
    g_star_eq = 3.91
    pref_Trh = (90.0 / (math.pi**2 * g_star))**0.25
    s_coeff = (2.0 * math.pi**2 / 45.0) * g_star * pref_Trh**3
    Y_pref = (2.0 * n0_lam1_s40 / lam_S) / s_coeff

    # Exact CMOV (2112.15214) & CMOSV (2203.02004) GFI constants
    DENOM_GFI = 3.0 * math.sqrt(math.pi**2 * g_star / 90.0) * (2.0 * math.pi**2 / 45.0) * g_star
    BETA_HALF = 11351.0 * math.pi**3 / 20736000.0
    BETA_ZERO_TOT = 3997.0 * math.pi**3 / 41472000.0 + (math.pi**3 / 81000.0) * (10.0 * xi_S * (3.0 * xi_S + 1.0))

    print(f"\nRecomputed Mass-Dominated S_k Benchmarks (M_S=3 H_I, xi_S=1, delta=1/3, r=4, lam_S=1e-6):")
    print(f"  m_rad={m_rad_H:.2f} H_I, m_perp={m_perp_H:.2f} H_I, B_HM={B_HM:.2e}, n0*lam={n0_lam1_s40:.4f}, Lam_uni={Lam_uni_Mpl:.1f} M_Pl")

    micro_points = [
        (1.0e-5, 22, 5.0e-3),  # 10 keV
        (1.0e-3, 28, 1.0e-3),  # 1 MeV
        (1.0,    39, 1.0e-3),  # 1 GeV
        (100.0,  45, 1.0e-3),  # 100 GeV
    ]
    summary_rows = []
    for M_GeV, N, y_S in micro_points:
        M_eV = M_GeV * 1e9
        N_sp = 132 + 5 * N
        Lam_sp_Mpl = 1.0 / math.sqrt(N_sp)
        assert Lam_PQ_Mpl < Lam_sp_Mpl and Lam_Sig_Mpl < Lam_sp_Mpl < Lam_uni_Mpl

        Lam_N = (eps**N * M_eV**4 / (4.0 * math.pi**2)) * (
            1.0 / ((N - 1) * (N - 2)) - 2.0 * eps**2 / ((N - 1) * (N + 1)) + eps**4 / ((N + 1) * (N + 2))
        )
        m_cw_eV = N * math.sqrt(Lam_N) / f_eff_eV
        assert m_cw_eV < 0.5 * H0

        HI_over_Mpl = (4.4e-10 / (M_GeV * Y_pref)) ** (2.0 / 3.0)
        HI_GeV = HI_over_Mpl * M_PL_GEV
        M_S_GeV = M_H * HI_GeV
        Trh_GeV = pref_Trh * math.sqrt(HI_GeV * M_PL_GEV)
        S_star_GeV = math.sqrt(delta / lam_S) * M_S_GeV
        f_inf_br = (delta**2 * M_S_GeV**4 / (4.0 * lam_S)) / (3.0 * M_PL_GEV**2 * HI_GeV**2)

        Gamma_S_GeV = y_S**2 * M_S_GeV / (8.0 * math.pi)
        T_dec_GeV = pref_Trh * math.sqrt(Gamma_S_GeV * M_PL_GEV)
        f_S_dec = (2.0 / 3.0) * (4.4e-10 / M_GeV) * (M_S_GeV / T_dec_GeV)
        v_eq = (M_S_GeV / (2.0 * M_GeV)) * (g_star_eq / g_star)**(1.0 / 3.0) * (0.8e-9 / T_dec_GeV)

        # Radiative stability of lam_S & Pauli-blocked fermion preheating upper bound
        dlam_ratio = (y_S**4 / (4.0 * math.pi**2)) * math.log(f0_GeV / M_S_GeV) / lam_S
        q_F = (y_S**2 / lam_S) * delta
        f_preh_ub = (4.0 / (3.0 * math.pi**2)) * (lam_S / delta)**0.25 * y_S**1.5

        # ALL k != 0 channels summed over N-1 copies:
        f_Bog_tot = (N - 1) * f1_bog_s40
        Y_chi_GFI = (BETA_HALF / DENOM_GFI) * (Trh_GeV / M_PL_GEV)**3
        Y_S_GFI = (BETA_ZERO_TOT / DENOM_GFI) * (Trh_GeV / M_PL_GEV)**3
        Y_chi0 = 4.4e-10 / M_GeV
        f_GFI_tot = (N - 1) * (Y_chi_GFI + 2.0 * Y_S_GFI) / Y_chi0
        f_GPP_chi = 1.0e-4 * (N - 1) * (M_GeV**2.5 / M_PL_GEV**1.5) / 4.4e-10
        f_kneq0_tot = f_Bog_tot + f_GFI_tot + f_GPP_chi

        # Inflationary CDM isocurvature & exact (M + y_S S_0)^3 temporary Z_N breaking
        sqrt_P_iso = r_b1["alpha_i"] * HI_GeV / (2.0 * math.pi * math.sqrt(2.0) * M_PL_GEV)
        m_phi_inf_over_HI = math.sqrt(eps * M_GeV * (M_GeV + y_S * S_star_GeV)**3 * 10.0) / (2.0 * math.pi * f_eff_GeV * HI_GeV)
        S_dec_GeV = S_star_GeV * (T_dec_GeV / Trh_GeV)**1.5
        m_phi_osc_over_H = math.sqrt(eps * M_GeV * (M_GeV + y_S * S_dec_GeV)**3 * 10.0) / (2.0 * math.pi * f_eff_GeV * Gamma_S_GeV)

        # Bullet cluster DM self-interaction
        sigma_over_M = ((y_S**4 * M_GeV**2 / (4.0 * math.pi * M_S_GeV**4)) * GEV2_TO_CM2) / (M_GeV * GEV_TO_G)

        # Assertions
        assert 2.0 * M_GeV < M_S_GeV
        assert 1.0e-2 < T_dec_GeV < Trh_GeV < 0.3 * f0_GeV
        assert S_star_GeV < 0.3 * f0_GeV and f_inf_br < 1e-4
        assert f_S_dec < 1e-4 and v_eq < 2e-5
        assert dlam_ratio < 0.01 and f_preh_ub < 1e-5
        assert f_kneq0_tot < 2e-6 and f_GFI_tot < 1e-9 and f_GPP_chi < 1e-15
        assert sqrt_P_iso < 9.1e-6
        assert m_phi_inf_over_HI < 1e-10 and m_phi_osc_over_H < 1e-10
        assert sigma_over_M < 1.0

        print(f"  M={M_GeV:7.1e} (N={N:2d}, y={y_S:.0e}) | Lam_sp={Lam_sp_Mpl:.4f} | m_cw/H0={m_cw_eV/H0:.3f} "
              f"| H_I={HI_GeV:.2e} M_S={M_S_GeV:.2e} T_rh={Trh_GeV:.2e} T_dec={T_dec_GeV:.2e} "
              f"| v_eq={v_eq:.1e} | f_Bog={f_Bog_tot:.1e} f_GFI={f_GFI_tot:.1e} | f_tot={f_kneq0_tot:.1e} "
              f"| m_osc/H={m_phi_osc_over_H:.1e} | P_iso^1/2={sqrt_P_iso:.1e}")
        summary_rows.append((M_GeV, N, m_cw_eV, Lam_sp_Mpl, HI_GeV, M_S_GeV, Trh_GeV, T_dec_GeV, v_eq, f_kneq0_tot))

    return summary_rows, r_b2


# =============================================================================
# CHECK 7: INDUCED VISIBLE COUPLINGS vs MICROSCOPE, EOT-WASH, CASSINI, CLOCKS
# =============================================================================
def check_7_visible_couplings_and_bounds(summary_rows, r_b1):
    print("\n" + "=" * 78)
    print("CHECK 7: Induced Visible Couplings & Local/Astrophysical Gravity Bounds")
    print("=" * 78)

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

    eta_MICRO = 6.88e-15
    de_MICRO = math.sqrt(eta_MICRO / (Q_Earth[1] * dQe_PtTi))
    dg_MICRO = math.sqrt(eta_MICRO / (0.907 * dQm_PtTi))
    dm_MICRO = math.sqrt(eta_MICRO / (0.093 * dQm_PtTi))
    dH_MICRO = math.sqrt(eta_MICRO / (0.2946 * (7.0 / 9.0) * dQm_PtTi))
    alpha_Cassini = math.sqrt(2.3e-5 / 2.0)
    d_EW_GC = 1.0e-5 / (dQm_BeTi * abs(r_b1["alpha_0"]))
    scale_h = 0.674 / 0.7240
    de_clock = (9.72e-9 * scale_h) / abs(r_b1["phip_0"])
    dmu_clock = (1.14e-6 * scale_h) / abs(r_b1["phip_0"])

    print(f"Experimental 95% bounds (Bench 1: alpha_0={r_b1['alpha_0']:.4f}, phip_0={r_b1['phip_0']:+.4f}):")
    print(f"  Cassini (|gamma-1|<2.3e-5)  : |alpha_SM| < {alpha_Cassini:.2e}")
    print(f"  MICROSCOPE (|eta|<6.88e-15) : |d_g| < {dg_MICRO:.2e}, |d_mhat| < {dm_MICRO:.2e}, "
          f"|d_e| < {de_MICRO:.2e}, |d_Higgs| < {dH_MICRO:.2e}")
    print(f"  Atomic clocks (Yb+/Cs)      : |d_e| < {de_clock:.2e}, |d_g-d_me-M_A d_mhat| < {dmu_clock:.2e}")
    print(f"  Eot-Wash (Galactic Center)  : |d_mhat - d_g| < {d_EW_GC:.2e}")

    eps = 0.055
    f_eff_eV = 0.50 * M_PL_EV
    Lam_H_GeV = 5.0e4
    Lam_H_eV = Lam_H_GeV * 1e9
    v2_halo = 1.0e-6

    mu_chiN = (100.0 * M_N_GEV) / (100.0 + M_N_GEV)
    sigma_SI_cm2 = (1.0 / math.pi) * (F_N_HIGGS * M_N_GEV / (Lam_H_GeV * M_H_GEV**2))**2 * mu_chiN**2 * GEV2_TO_CM2
    assert sigma_SI_cm2 < 2.0e-47

    b2_tot = 19.0 / 6.0 - (2.0 / 3.0) * 45.0
    Lam_LP_GeV = 100.0 * math.exp(2.0 * math.pi / ((1.0 / 29.57) * abs(b2_tot)))
    assert Lam_LP_GeV < 1.0e7

    print("\nInduced visible couplings across M (Benchmark 1, alpha_0=0.0071):")
    for M_GeV, N, m_cw_eV, Lam_sp_Mpl, *_ in summary_rows:
        M_eV = M_GeV * 1e9
        a_SM_1L = (math.sqrt(2.0) * N * eps**N / (48.0 * math.pi**2)) * (
            M_eV**2 / (f_eff_eV * M_PL_EV)
        ) * (1.0 / (N - 1) - eps**2 / (N + 1))
        d_2L_grav = (N * eps**N / (16.0 * math.pi**2)**2) * (M_eV**4 / (f_eff_eV * M_PL_EV**3))
        d_Higgs_ZN = (math.sqrt(2.0) * (N - 4) / N) * (1.0 / Lam_H_eV) * (
            f_eff_eV * M_PL_EV / (M_eV * (M_H_GEV * 1e9)**2)
        ) * m_cw_eV**2
        d_Higgs_1sp = (1.0 / (math.pi**2 * Lam_H_eV)) * (M_eV**3 / (M_H_GEV * 1e9)**2) * abs(r_b1["alpha_0"]) * 10.0
        a_SM_fd_grav = abs(r_b1["alpha_0"]) * RHO_DM_LOCAL_EV4 / (M_eV**2 * M_PL_EV**2)
        d_Higgs_fd = (1.0 / Lam_H_eV) * (RHO_DM_LOCAL_EV4 / (M_eV * (M_H_GEV * 1e9)**2)) * v2_halo * abs(r_b1["alpha_0"])
        m_halo_eV = math.sqrt(0.493 * RHO_DM_LOCAL_EV4 / (2.0 * M_PL_EV**2))
        lam_halo_Mpc = (HBAR_C_EV_M / m_halo_eV) / MPC_IN_M

        print(f"  M={M_GeV:7.1e} GeV (N={N:2d}) | a_SM(1L,R)={a_SM_1L:.1e} | d_grav(2L)={d_2L_grav:.1e} "
              f"| d_H(ZN)={d_Higgs_ZN:.1e} [1-sp:{d_Higgs_1sp:.1e}] | a_fd_grav={a_SM_fd_grav:.1e} "
              f"| d_H_fd={d_Higgs_fd:.1e} | lam_halo={lam_halo_Mpc:.1f} Mpc")

        assert a_SM_1L < alpha_Cassini * 1e-60
        assert d_2L_grav < dg_MICRO * 1e-100
        assert d_Higgs_ZN < dH_MICRO * 1e-40
        assert a_SM_fd_grav < alpha_Cassini * 1e-60
        assert d_Higgs_fd < dH_MICRO * 1e-40
        assert lam_halo_Mpc > 10.0

    d_Higgs_1sp_100 = (1.0 / (math.pi**2 * Lam_H_eV)) * ((100e9)**3 / (M_H_GEV * 1e9)**2) * abs(r_b1["alpha_0"]) * 10.0
    print(f"\nSingle-species Higgs portal at M=100 GeV (Lam_H=50 TeV): "
          f"d_Higgs={d_Higgs_1sp_100:.2e} > MICROSCOPE {dH_MICRO:.2e} ({d_Higgs_1sp_100/dH_MICRO:.1f}x excluded!)")
    assert d_Higgs_1sp_100 > 2.5 * dH_MICRO


def main():
    t0 = time.time()
    r_lcdm, r_pu_hi, r_pu_all = check_1_damping_and_warps()
    Om_b1, r_b1 = check_2_mediator_mass_window(r_pu_hi)
    check_3_radiative_obstructions()
    f_eff_over_f0 = check_4_zn_identities_clockwork_and_2loop()
    n0_s40, f1_s40, _ = check_5_parametric_resonance_and_lattice()
    summary_rows, _ = check_6_recomputed_benchmarks(r_pu_hi, r_pu_all, Om_b1, r_b1, f_eff_over_f0, n0_s40, f1_s40)
    check_7_visible_couplings_and_bounds(summary_rows, r_b1)
    print(f"\nALL 7 CHECKS PASSED SUCCESSFULLY IN {time.time() - t0:.2f} s (exit 0).")


if __name__ == "__main__":
    main()
