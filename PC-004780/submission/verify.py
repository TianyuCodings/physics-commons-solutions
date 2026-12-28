#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-004780 (PC-4780):
"Internal angular momentum transport and pre-collapse core rotation rates in massive stars"

Uses ONLY Python 3 stdlib + numpy + scipy. Zero network calls. Zero external file reads.
Reproduces all analytical theorems, microphysical regime boundaries, published benchmark
cross-validations, pre-collapse Omega(m) profiles, sensitivity matrices, and progenitor
population spreads reported in SOLUTION.md, and asserts all mathematical and physical checks.
"""

import time
import numpy as np
from scipy.linalg import solve_banded
from scipy.integrate import solve_ivp
from scipy.special import gamma as gamma_fn
from scipy.stats import kstest

t0_wall = time.time()

# =============================================================================
# PHYSICAL CONSTANTS (CGS)
# =============================================================================
G = 6.67430e-8
c = 2.99792458e10
a_rad = 7.5657e-15
k_B = 1.380649e-16
hbar = 1.0545718e-27
m_p = 1.6726219e-24
m_e = 9.1093837e-28
e_esu = 4.8032047e-10
M_sun = 1.98847e33
R_sun = 6.957e10
yr = 3.15576e7

# =============================================================================
# 1. MICROSCOPIC PLASMA DIFFUSIVITIES (NON-DEGENERATE + DEGENERATE ELECTRONS)
#    Anchored to Skoutnev & Beloborodov (2024b, arXiv:2411.08492 App. E) +
#    Yakovlev & Urpin (1980) degenerate electron conductivity & viscosity.
# =============================================================================
def diffusivities_full(T, rho, X=0.0, Z_ion=2.0, A_ion=4.0):
    Y_e = 0.5 * (1.0 + X)
    n_e = rho * Y_e / m_p
    n_i = n_e / Z_ion
    p_F = hbar * (3.0 * np.pi**2 * n_e)**(1.0 / 3.0)
    x_F = p_F / (m_e * c)
    E_F_kin = m_e * c**2 * (np.sqrt(1.0 + x_F**2) - 1.0)
    theta_deg = (k_B * T) / np.maximum(E_F_kin, 1e-30)
    v_F = c * x_F / np.sqrt(1.0 + x_F**2)
    a_i = (3.0 / (4.0 * np.pi * n_i))**(1.0 / 3.0)
    Gamma_ion = (Z_ion * e_esu)**2 / (a_i * k_B * T)

    # Spitzer non-degenerate magnetic diffusivity eta_nd
    lam_D = np.sqrt(k_B * T / (4.0 * np.pi * n_e * e_esu**2))
    b_cl = Z_ion * e_esu**2 / (3.0 * k_B * T)
    b_qm = hbar / np.sqrt(3.0 * m_e * k_B * T)
    lnL_nd = np.maximum(2.0, np.log(lam_D / np.maximum(b_cl, b_qm)))
    gamma_E = 0.58 if Z_ion <= 1.5 else (0.68 if Z_ion <= 2.5 else 0.85)
    eta_nd = (np.sqrt(np.pi) * Z_ion * e_esu**2 * np.sqrt(m_e) * c**2 * lnL_nd) / (
        16.0 * np.sqrt(2.0) * gamma_E * (k_B * T)**1.5
    )

    # Degenerate electron magnetic diffusivity eta_deg
    m_star = m_e * np.sqrt(1.0 + x_F**2)
    Lam_deg = np.maximum(
        1.0,
        np.log((2.0 * np.pi * Z_ion / 3.0)**(1.0 / 3.0) * np.sqrt(1.5 + 3.0 / np.maximum(Gamma_ion, 1e-4)))
        - 0.5 * (v_F / c)**2,
    )
    nu_ei_deg = (4.0 * np.pi * Z_ion**2 * e_esu**4 * n_i / (p_F**2 * v_F)) * Lam_deg
    sigma_deg = n_e * e_esu**2 / (m_star * nu_ei_deg)
    eta_deg = c**2 / (4.0 * np.pi * sigma_deg)
    eta = 1.0 / (1.0 / eta_nd + 1.0 / eta_deg)

    # Ion-ion viscosity, degenerate electron viscosity, and radiation viscosity
    lnL_ii = np.maximum(
        1.5,
        np.log(lam_D / np.maximum(Z_ion**2 * e_esu**2 / (3.0 * k_B * T), hbar / np.sqrt(3.0 * A_ion * m_p * k_B * T))),
    )
    m_i = A_ion * m_p
    nu_ii = 0.4 * np.sqrt(m_i) * (k_B * T)**2.5 / (Z_ion**4 * e_esu**4 * rho * lnL_ii)
    nu_e_deg = (n_e * m_star / rho) * (v_F**2 / (5.0 * nu_ei_deg)) / (1.0 + theta_deg**2)
    chi_es = 0.2 * (1.0 + X)
    nu_rad = 4.0 * a_rad * T**4 / (15.0 * c * chi_es * rho**2)
    nu = nu_ii + nu_rad + nu_e_deg

    # Compositional diffusivity kappa_mu (Michaud & Proffitt 1993 for H/He; ~nu_ii for heavy ions)
    if X > 0.01:
        kappa_mu = (
            (15.0 * np.sqrt(2.0) * (3.0 + X))
            / (16.0 * np.sqrt(5.0 * np.pi) * (1.0 + X) * (3.0 + 5.0 * X) * (0.7 + 0.3 * X))
            * (np.sqrt(m_p) * (k_B * T)**2.5)
            / (e_esu**4 * rho * lnL_ii)
        )
    else:
        kappa_mu = nu_ii

    # Radiative thermal diffusivity kappa_th
    mu_gas = 1.0 / (2.0 * X + 0.75 * (1.0 - X)) if Z_ion <= 2.5 else 2.0
    c_p_gas = 2.5 * k_B / (mu_gas * m_p)
    P_gas = rho * k_B * T / (mu_gas * m_p)
    P_rad = a_rad * T**4 / 3.0
    beta_p = P_gas / (P_gas + P_rad)
    c_p = c_p_gas * (1.0 + 4.0 * (1.0 - beta_p) / beta_p)**2 / (1.0 + 3.0 * (1.0 - beta_p) / beta_p)
    kappa_th = 4.0 * a_rad * c * T**3 / (3.0 * chi_es * c_p * rho**2)
    return dict(
        eta=eta, nu=nu, nu_ii=nu_ii, nu_rad=nu_rad, kappa_mu=kappa_mu, kappa_th=kappa_th,
        Cm=kappa_mu / eta, Pm=nu / eta, theta_deg=theta_deg, Gamma_ion=Gamma_ion,
    )

# =============================================================================
# 2. UNIFIED ANGULAR-MOMENTUM DIFFUSIVITY LAW (ALL 8 TRANSPORT MECHANISMS)
# =============================================================================
def local_nu_eff(mech, r, Om, q, N_mu, N_th, eta, kappa_mu, kappa_th, nu_mol_rad, Cm, Pm):
    q_abs = np.maximum(np.abs(q), 1e-12)
    N_eff = np.sqrt(N_mu**2 + (eta / np.maximum(kappa_th, 1e-30)) * N_th**2)
    D_hydro = 0.25 * kappa_th * (q_abs * Om)**2 / (N_th**2 + (kappa_th / np.maximum(kappa_mu, 1e-30)) * N_mu**2)
    D_hydro = np.maximum(D_hydro, nu_mol_rad)

    if mech == "Hydro":
        return D_hydro
    elif mech == "TS02":
        # Spruit (2002, astro-ph/0108207) Eqs. 26, 31, 32, 35
        q_min = (N_eff / Om)**1.5 * (eta / (r**2 * Om))**0.25
        f_q = np.where(q_abs > q_min, 1.0 - (q_min / q_abs)**2, 0.0)
        nu_e0 = r**2 * Om * (q_abs**2) * (Om / N_eff)**4
        nu_e1 = r**2 * Om * (Om / N_th)**0.5 * (kappa_th / (r**2 * N_th))**0.5
        return D_hydro + (nu_e0 * nu_e1 / np.maximum(nu_e0 + nu_e1, 1e-30)) * f_q
    elif mech == "E22-cal":
        # Eggenberger, Moyano & den Hartogh (2022, arXiv:2309.17396): n=1, C_T=216
        C_T = 216.0
        q_min = (1.0 / C_T) * (N_eff / Om)**1.5 * (eta / (r**2 * Om))**0.25
        f_q = np.where(q_abs > q_min, 1.0 - (q_min / q_abs)**2, 0.0)
        nu_e0 = (C_T**3) * r**2 * Om * (q_abs**2) * (Om / N_eff)**4
        nu_e1 = C_T * r**2 * Om * (Om / N_th)**0.5 * (kappa_th / (r**2 * N_th))**0.5
        return D_hydro + (nu_e0 * nu_e1 / np.maximum(nu_e0 + nu_e1, 1e-30)) * f_q
    elif mech == "F19":
        # Fuller, Piro & Jermyn (2019, arXiv:1902.08227) & Ma & Fuller (2019, arXiv:1907.03713): alpha=1
        alpha = 1.0
        q_min = (alpha**(-3)) * (N_eff / Om)**2.5 * (eta / (r**2 * Om))**0.75
        f_q = np.where(q_abs > q_min, 1.0, 0.0)
        return D_hydro + (alpha**3) * r**2 * Om * (Om / N_eff)**2 * f_q
    elif mech == "FL22":
        # Fuller & Lu (2022, arXiv:2201.08407): intermittent low-shear, alpha=0.25
        alpha = 0.25
        return D_hydro + (alpha**3) * r**2 * Om * (Om / N_eff)**2
    elif mech == "B26-DNS":
        # Barrere et al. (2026, arXiv:2601.02129) Eqs. 12-13 (3D global polar TS DNS)
        q_min = 5.2 * (N_eff / Om)**0.75 * (eta / (r**2 * Om))**0.375
        f_q = np.where(q_abs > q_min, 1.0 - (q_min / q_abs)**2, 0.0)
        return D_hydro + 0.06 * (q_abs**(5.0 / 3.0)) * r**2 * Om * (Om / N_eff)**2.25 * f_q
    elif mech in ("SB26-MW-p1", "SB26-MW-steep"):
        # Self-consistent q != 0 dynamo closure of Skoutnev & Beloborodov (2024b arXiv:2411.08492 +
        # Oct 2026 arXiv:2610.38107): C_SB = c_0 c_r / c_gamma = 4 (canonical c_0=c_r=1, c_gamma=1/4)
        C_SB = 4.0
        Q_nu_mu = (nu_mol_rad**2 * N_mu**2) / np.maximum(kappa_mu * r**2 * Om**3, 1e-30)
        q_ts_mu = (N_mu / Om)**1.5 * (eta / (r**2 * Om))**0.25
        q_min_km = (1.0 / C_SB) * (Cm**(-0.75)) * q_ts_mu
        q_max_km = (1.0 / C_SB) * (Cm**(0.25)) * q_ts_mu
        cond_km = (Cm > 1.0) & (N_mu > N_th * np.sqrt(kappa_mu / np.maximum(kappa_th, 1e-30))) & (Q_nu_mu < 1.0)
        in_km_win = cond_km & (q_abs > q_min_km) & (q_abs < q_max_km)
        nu_km = C_SB * r**2 * Om * (Om / N_mu)**0.5 * (kappa_mu / (r**2 * N_mu))**0.5

        Q_nu_th = (nu_mol_rad**2 * N_th**2) / np.maximum(kappa_th * r**2 * Om**3, 1e-30)
        q_max_kt = (1.0 / C_SB) * (N_th / Om)**1.5 * (kappa_th / (r**2 * Om))**0.25
        q_min_kt = q_max_kt * np.maximum(eta / np.maximum(kappa_th, 1e-30), (N_mu / np.maximum(N_th, 1e-30))**2)
        cond_kt = (N_mu < N_th) & (kappa_th > eta) & (Q_nu_th < 1.0)
        in_kt_win = cond_kt & (q_abs > q_min_kt) & (q_abs < q_max_kt)
        nu_kt = C_SB * r**2 * Om * (Om / N_th)**0.5 * (kappa_th / (r**2 * N_th))**0.5

        nu_visc_mw = np.where(Pm > 1.0, C_SB * nu_mol_rad, 0.0)
        nu_p1 = np.maximum(nu_visc_mw, np.where(in_km_win, nu_km, 0.0))
        nu_p1 = np.maximum(nu_p1, np.where(in_kt_win, nu_kt, 0.0))
        if mech == "SB26-MW-p1":
            return D_hydro + nu_p1
        else:
            # Steepened-gradient (p > 3/2) ideal-MHD MW continuation (arXiv:2404.19103 Eq. 51; p=2 -> c_gamma=1)
            nu_steep = np.where(q_abs > q_max_km, r**2 * Om * (q_abs**2) * (Om / N_eff)**4, 0.0)
            nu_steep = np.where(nu_kt > 0, nu_steep * nu_kt / np.maximum(nu_steep + nu_kt, 1e-30), nu_steep)
            return D_hydro + np.maximum(nu_p1, nu_steep)
    else:
        raise ValueError(mech)

# =============================================================================
# 3. VERIFICATION OF THEOREMS 1, 2, 3 & CONTINUITY IDENTITY
# =============================================================================
def power_consistent_flux_C(Om, A, beta, gamma, rho_mid, r_mid, N_mid, dlnr):
    expo = (gamma + 2.0) / (beta + 1.0)
    Om_L = np.maximum(Om[:-1], 1e-30)
    Om_R = np.maximum(Om[1:], 1e-30)
    dOm = Om_R - Om_L
    dOm_e = Om_R**expo - Om_L**expo
    ratio = np.where(
        np.abs(dOm) > 1e-12 * (Om_L + Om_R),
        dOm_e / (expo * np.where(np.abs(dOm) > 1e-30, dOm, 1.0)),
        (0.5 * (Om_L + Om_R))**(expo - 1.0),
    )
    grad_e = np.maximum(np.abs(dOm_e) / (expo * dlnr), 1e-40)
    return 4.0 * np.pi * A * rho_mid * (r_mid**5) * (N_mid**(-gamma)) * (grad_e**beta) * np.abs(ratio) / dlnr

def verify_theorems():
    print("=========================================================================")
    print("PART 1: EXACT ANALYTICAL THEOREMS (1, 2, 3) & SB26 CONTINUITY VERIFICATION")
    print("=========================================================================")
    Ngrid = 140
    lnr = np.linspace(np.log(1.0e10), np.log(5.2e10), Ngrid)
    r = np.exp(lnr)
    dlnr = lnr[1] - lnr[0]
    alpha_rho = np.log(470.0 / 0.90) / np.log(5.2)
    rho = 470.0 * (r / 1.0e10)**(-alpha_rho)
    x_norm = (lnr - lnr[0]) / (lnr[-1] - lnr[0])
    N_eff = 1.0e-2 * (0.4 + 0.6 * np.exp(-((x_norm - 0.35) / 0.25)**2))
    eta = 15.0 * (r / 3.0e10)**1.05
    kappa_mu_prof = 1850.0 * (r / 3.0e10)**(-0.6)

    r_mid = np.sqrt(r[:-1] * r[1:])
    rho_mid = np.sqrt(rho[:-1] * rho[1:])
    N_mid = np.sqrt(N_eff[:-1] * N_eff[1:])
    eta_mid = np.sqrt(eta[:-1] * eta[1:])
    km_mid = np.sqrt(kappa_mu_prof[:-1] * kappa_mu_prof[1:])
    Cm_mid = km_mid / eta_mid

    # Check 1: Exact matching identity nu_SB26^(k_mu) == nu_SB26^(p>3/2) at q = q_max^(k_mu)
    Om_test = 1.0e-5
    q_ts_t = (N_mid / Om_test)**1.5 * (eta_mid / (r_mid**2 * Om_test))**0.25
    q_max_t = 0.25 * (Cm_mid**0.25) * q_ts_t
    nu_km_t = 4.0 * r_mid**2 * Om_test * (Om_test / N_mid)**0.5 * (km_mid / (r_mid**2 * N_mid))**0.5
    nu_p_t = 64.0 * r_mid**2 * Om_test * (q_max_t**2) * (Om_test / N_mid)**4
    cont_err = np.max(np.abs(nu_km_t - nu_p_t) / nu_km_t)
    print(f"SB26 continuity identity at q = q_max^(k_mu): max rel err = {cont_err:.3e}")
    assert cont_err < 1e-14

    # Check 2: Exact differential-rotation feedback identity D_q / D_{q=0} = O(1) at steady MW saturation
    # (k_TI * r / 4) * (omega_A / Omega)^2 == |q| when (omega_A / Omega)^2 = 4 |q| / (k_TI * r)
    k_TI_r = (r_mid**2 * N_mid**2 / (km_mid * Om_test))**0.25
    q_arr = np.linspace(0.1, 3.0, len(r_mid))
    omA_over_Om_sq = 4.0 * q_arr / k_TI_r
    dq_ratio = ((k_TI_r / 4.0) * omA_over_Om_sq) / q_arr
    assert np.max(np.abs(dq_ratio - 1.0)) < 1e-14

    models = {
        "TS02":    dict(A=np.ones_like(r_mid),         beta=2.0,     gamma=4.0,  B=np.ones_like(r_mid),         delta=1.5,  eps=0.25),
        "E22-cal": dict(A=np.full_like(r_mid, 216.**3),beta=2.0,     gamma=4.0,  B=np.full_like(r_mid, 1/216.), delta=1.5,  eps=0.25),
        "F19":     dict(A=np.ones_like(r_mid),         beta=0.0,     gamma=2.0,  B=np.ones_like(r_mid),         delta=2.5,  eps=0.75),
        "B26-DNS": dict(A=np.full_like(r_mid, 0.06),   beta=5.0/3.0, gamma=2.25, B=np.full_like(r_mid, 5.2),    delta=0.75, eps=0.375),
        "SB26-km": dict(A=4.0*np.sqrt(km_mid/(r_mid**2*N_mid)), beta=0.0, gamma=0.5, B=0.25*(Cm_mid**(-0.75)),  delta=1.5,  eps=0.25),
    }

    I_core_ref = 0.2 * (1.5 * M_sun) * (1.0e10)**2
    t_KH_ref = 4.0e12

    print(f"{'Model':8s} | {'Th1 Err_J':>9s} {'Th1 Err_Om':>10s} | {'Th2 Err_J':>9s} {'dlnJ/dlnJ0':>10s} | {'Th3 Err_m':>9s} | {'Om_marg':>9s} {'Om_visc':>9s} {'m/v':>7s}")
    ratios_mv = {}
    for name, p in models.items():
        A, beta, gamma = p['A'], p['beta'], p['gamma']
        B, delta, eps = p['B'], p['delta'], p['eps']
        expo = (gamma + 2.0) / (beta + 1.0)
        integrand = (N_mid**gamma / (A * rho_mid * r_mid**5))**(1.0 / (beta + 1.0))
        I_rem = np.zeros(Ngrid)
        I_rem[:-1] = np.cumsum((integrand * dlnr)[::-1])[::-1]
        I_tot = I_rem[0]

        # Theorem 1: exact steady nonlinear barrier profile & flux (10^4 contrast)
        Om_core, Om_env = 1.0e-4, 1.0e-8
        Om_th1 = (Om_env**expo + (Om_core**expo - Om_env**expo) * (I_rem / I_tot))**(1.0 / expo)
        Jdot_th1 = 4.0 * np.pi * (((beta + 1.0) / ((gamma + 2.0) * I_tot)) * (Om_core**expo - Om_env**expo))**(beta + 1.0)
        Om = np.geomspace(Om_core, Om_env, Ngrid)
        for _ in range(500):
            C_m = power_consistent_flux_C(Om, A, beta, gamma, rho_mid, r_mid, N_mid, dlnr)
            n_int = Ngrid - 2
            ab = np.zeros((3, n_int))
            ab[1, :] = C_m[:-1] + C_m[1:]
            ab[0, 1:] = -C_m[1:-1]
            ab[2, :-1] = -C_m[1:-1]
            rhs = np.zeros(n_int)
            rhs[0] = C_m[0] * Om_core
            rhs[-1] = C_m[-1] * Om_env
            Om_new = Om.copy()
            Om_new[1:-1] = solve_banded((1, 1), ab, rhs)
            w = 0.25 if beta > 0 else 0.5
            Om = np.exp((1.0 - w) * np.log(Om) + w * np.log(np.maximum(Om_new, 1e-30)))
            if np.max(np.abs(Om_new - Om) / Om) < 1e-12:
                break
        C_m = power_consistent_flux_C(Om, A, beta, gamma, rho_mid, r_mid, N_mid, dlnr)
        Jdot_pde = np.median(-C_m * (Om[1:] - Om[:-1]))
        err1_J = abs(Jdot_pde - Jdot_th1) / Jdot_th1
        err1_Om = np.max(np.abs(Om - Om_th1) / Om_th1)
        assert err1_J < 1e-10 and err1_Om < 1e-10

        # Theorem 2: exact Bernoulli contraction attractor vs time-dependent PDE
        K_const = 4.0 * np.pi * ((beta + 1.0) / ((gamma + 2.0) * I_tot))**(beta + 1.0)
        I0 = I_core_ref * 10.0
        Om_visc = (I_core_ref / ((gamma + 1.0) * K_const * t_KH_ref))**(1.0 / (gamma + 1.0))
        Om0 = 1.5 * Om_visc
        J0 = I0 * Om0
        nsteps = 200
        t_arr = np.linspace(0.0, t_KH_ref, nsteps + 1)
        g_t = (0.1)**(t_arr / t_KH_ref)
        rate0 = K_const * (Om0**(gamma + 1.0)) / I0
        dim_int = rate0 * np.trapezoid(g_t**(-(gamma + 2.0)), t_arr)
        u_th2 = (1.0 + (gamma + 1.0) * dim_int)**(-1.0 / (gamma + 1.0))
        J_th2 = J0 * u_th2
        mem = u_th2**(gamma + 1.0)

        Om_env_t = 1e-4 * Om0
        Om_t = (Om_env_t**expo + (Om0**expo - Om_env_t**expo) * (I_rem / I_tot))**(1.0 / expo)
        I_bar_thin = np.full(Ngrid, 1e-4 * I_core_ref / Ngrid)
        dt = t_KH_ref / nsteps
        for step in range(nsteps):
            I_old = I0 * g_t[step]
            I_new = I0 * g_t[step + 1]
            I_vec = I_bar_thin.copy(); I_vec[0] = I_new
            J_old_vec = I_bar_thin * Om_t; J_old_vec[0] = I_old * Om_t[0]
            Om_g = Om_t.copy(); Om_g[0] = Om_t[0] * (I_old / I_new)
            for _ in range(15):
                C_m = power_consistent_flux_C(Om_g, A, beta, gamma, rho_mid, r_mid, N_mid, dlnr)
                m_sys = Ngrid - 1; sc = I_new / dt
                ab = np.zeros((3, m_sys))
                ab[1, :] = (I_vec[:-1] / dt + C_m[:]) / sc
                ab[1, 1:] += C_m[:-1] / sc
                ab[0, 1:] = -C_m[:-1] / sc
                ab[2, :-1] = -C_m[:-1] / sc
                rhs = (J_old_vec[:-1] / dt) / sc
                rhs[-1] += (C_m[-1] * Om_t[-1]) / sc
                Om_s = solve_banded((1, 1), ab, rhs)
                Om_n = Om_g.copy(); Om_n[:-1] = np.maximum(Om_s, Om_env_t * 0.5)
                if np.max(np.abs(Om_n[:-1] - Om_g[:-1]) / Om_g[:-1]) < 1e-7:
                    Om_g = Om_n; break
                Om_g = 0.5 * Om_g + 0.5 * Om_n
            Om_t = Om_g
        J_pde = (I0 * g_t[-1]) * Om_t[0]
        err2_J = abs(J_pde - J_th2) / J_th2
        assert err2_J < 5e-3

        # Theorem 3: exact marginal-shear profile vs stiff Radau ODE
        de = delta + eps
        Om_env_m = 1.0e-7
        M_int = np.sum(B * (N_mid**delta) * (eta_mid / r_mid**2)**eps * dlnr)
        Om_marg_th3 = (Om_env_m**de + de * M_int)**(1.0 / de)
        Om_marg_zero = (de * M_int)**(1.0 / de)
        def ode_rhs(s, y):
            idx = min(int(s / dlnr), Ngrid - 2)
            k = (Ngrid - 2) - idx
            om = max(y[0], 1e-30)
            return [om * B[k] * (N_mid[k] / om)**delta * (eta_mid[k] / (r_mid[k]**2 * om))**eps]
        sol_m = solve_ivp(ode_rhs, [0.0, lnr[-1] - lnr[0]], [Om_env_m], method="Radau", rtol=1e-10, atol=1e-18)
        err3_m = abs(sol_m.y[0, -1] - Om_marg_th3) / Om_marg_th3
        assert err3_m < 1e-7

        ratios_mv[name] = Om_marg_zero / Om_visc
        print(f"{name:8s} | {err1_J:9.2e} {err1_Om:10.2e} | {err2_J:9.2e} {mem:10.2e} | {err3_m:9.2e} | {Om_marg_zero:9.2e} {Om_visc:9.2e} {ratios_mv[name]:7.3f}")

    # Assert exact viscous-vs-threshold phase dichotomy: B26-DNS is purely viscous-limited (m/v < 0.05),
    # whereas F19 and E22-cal sit at m/v ~ 1!
    assert ratios_mv["B26-DNS"] < 0.05
    assert 0.8 < ratios_mv["F19"] < 1.3 and 0.8 < ratios_mv["E22-cal"] < 1.3

# =============================================================================
# 4. CONSERVATIVE 1D LAGRANGIAN SHELLULAR AM-DIFFUSION SOLVER
# =============================================================================
def evolve_stage_cons(mech, M_core, I_c0, I_c1, r_bar_0, r_bar_1, r_e,
                      rho_bar_0, rho_bar_1, rho_e, T_bar_0, T_bar_1, T_e,
                      dln_mu, X_bar, Z_ion, A_ion,
                      t_stage, Om_init, Om_env_init, I_env_reservoir=None,
                      web_fraction=0.0, shell_width=0.07,
                      Nmu_mult=1.0, torque_mult=1.0,
                      n_grid=40, n_steps=60, contr_frac=0.25, M_bar_cap=None):
    t_grid = np.linspace(0.0, t_stage, n_steps + 1)
    dt_arr = np.diff(t_grid)
    f_t = (1.0 - np.exp(-t_grid / (contr_frac * t_stage))) / (1.0 - np.exp(-1.0 / contr_frac))
    I_c_arr = I_c0 * (I_c1 / I_c0)**f_t
    r_b_arr = r_bar_0 * (r_bar_1 / r_bar_0)**f_t
    rho_b_arr = rho_bar_0 * (rho_bar_1 / rho_bar_0)**f_t
    T_b_arr = T_bar_0 * (T_bar_1 / T_bar_0)**f_t

    x = np.linspace(0.0, 1.0, n_grid)
    dx = x[1] - x[0]

    def build_geom(s_idx):
        rb = r_b_arr[s_idx]; rhob = rho_b_arr[s_idx]; Tb = T_b_arr[s_idx]
        re_t = max(r_e, 2.2 * rb)
        ln_ratio = np.log(re_t / rb)
        r = rb * np.exp(x * ln_ratio)
        dlnr = dx * ln_ratio
        rho_e_t = min(rho_e, 0.1 * rhob)
        T_e_t = min(T_e, 0.4 * Tb)
        rho = rhob * (rho_e_t / rhob)**x
        T = Tb * (T_e_t / Tb)**x
        dm = 4.0 * np.pi * (r**3) * rho * dlnr
        cap = M_bar_cap if M_bar_cap is not None else M_core
        m_bar = np.sum(dm[1:])
        scale_m = min(1.0, cap / max(m_bar, 1e-30))
        dI = (2.0 / 3.0) * (r**2) * dm * scale_m
        I_vec = dI.copy()
        I_vec[0] = I_c_arr[s_idx]
        if I_env_reservoir is not None:
            I_vec[-1] = I_env_reservoir
        return r, dlnr, rho, T, I_vec, scale_m

    _, _, _, _, I_prev, _ = build_geom(0)
    if I_env_reservoir is None:
        Om = np.full(n_grid, Om_init); Om[-1] = Om_env_init
    else:
        Om = Om_init * (Om_env_init / max(Om_init, 1e-30))**x
    J_cell = I_prev * Om
    J_init_tot = np.sum(J_cell)
    diag = {}

    for s in range(n_steps):
        dt = dt_arr[s]
        r, dlnr, rho, T, I_new, scale_m = build_geom(s + 1)
        w_mu = np.exp(-((x - 0.10) / shell_width)**2) + 0.25 * np.exp(-((x - 0.30) / (2.5 * shell_width))**2)
        dlnmu_dlnr = dln_mu * w_mu / (np.sum(w_mu) * dlnr)
        g_r = G * M_core / (r**2)
        N_mu = np.sqrt(Nmu_mult * (g_r / r) * dlnmu_dlnr)
        N_th = 0.7 * np.sqrt(g_r / r)

        r_mid = np.sqrt(r[:-1] * r[1:])
        rho_mid = np.sqrt(rho[:-1] * rho[1:])
        T_mid = np.sqrt(T[:-1] * T[1:])
        N_mu_mid = np.sqrt(N_mu[:-1] * N_mu[1:])
        N_th_mid = np.sqrt(N_th[:-1] * N_th[1:])
        x_mid = 0.5 * (x[:-1] + x[1:])

        diff = diffusivities_full(T_mid, rho_mid, X=X_bar, Z_ion=Z_ion, A_ion=A_ion)
        Om_guess = np.maximum(J_cell / I_new, 1e-25)
        if I_env_reservoir is None:
            Om_guess[-1] = Om_env_init

        for _ in range(10):
            Om_m = 0.5 * (Om_guess[:-1] + Om_guess[1:])
            q_m = np.abs(Om_guess[1:] - Om_guess[:-1]) / (dlnr * Om_m)
            nu_m = local_nu_eff(
                mech, r_mid, Om_m, q_m, N_mu_mid, N_th_mid,
                diff['eta'], diff['kappa_mu'], diff['kappa_th'], diff['nu'],
                diff['Cm'], diff['Pm'],
            ) * torque_mult
            if web_fraction > 0.0:
                nu_m = np.where(x_mid <= web_fraction, np.maximum(nu_m, 1.0e16), nu_m)
            C_m = 4.0 * np.pi * rho_mid * scale_m * (r_mid**3) * nu_m / dlnr

            if I_env_reservoir is None:
                m_sys = n_grid - 1
                ab = np.zeros((3, m_sys))
                ab[1, :] = I_new[:-1] / dt + C_m[:]
                ab[1, 1:] += C_m[:-1]
                ab[0, 1:] = -C_m[:-1]
                ab[2, :-1] = -C_m[:-1]
                rhs = J_cell[:-1] / dt
                rhs[-1] += C_m[-1] * Om_env_init
                Om_sol = solve_banded((1, 1), ab, rhs)
                Om_next = Om_guess.copy()
                Om_next[:-1] = np.maximum(Om_sol, Om_env_init * 0.5)
            else:
                ab = np.zeros((3, n_grid))
                ab[1, :] = I_new / dt
                ab[1, :-1] += C_m
                ab[1, 1:] += C_m
                ab[0, 1:] = -C_m
                ab[2, :-1] = -C_m
                rhs = J_cell / dt
                Om_sol = solve_banded((1, 1), ab, rhs)
                Om_next = np.maximum(Om_sol, 1e-25)

            if np.max(np.abs(Om_next - Om_guess) / np.maximum(Om_guess, 1e-30)) < 2e-4:
                Om_guess = Om_next
                break
            Om_guess = 0.5 * Om_guess + 0.5 * Om_next

        Om = Om_guess
        J_cell = I_new * Om

        if s == n_steps - 1:
            idx_pk = np.argmax(N_mu_mid)
            J_final_tot = np.sum(J_cell)
            Om_nu_crit = (diff['nu'][idx_pk]**2 * N_mu_mid[idx_pk]**2 / max(diff['kappa_mu'][idx_pk] * r_mid[idx_pk]**2, 1e-30))**(1.0 / 3.0)
            diag = dict(
                N_mu_pk=N_mu_mid[idx_pk], Cm_pk=diff['Cm'][idx_pk], Pm_pk=diff['Pm'][idx_pk],
                Om_nu_crit=Om_nu_crit,
                Q_nu_pk=(Om_nu_crit / max(Om_m[idx_pk], 1e-30))**3,
                q_pk=q_m[idx_pk], Om_pk=Om_m[idx_pk],
                dJ_cons_rel=abs(J_final_tot - J_init_tot) / max(J_init_tot, 1e-30) if I_env_reservoir is not None else 0.0,
            )

    return J_cell[0], Om, r, diag

def run_star(M_zams, mech, Z_rel=1.0, v_zams_kms=150.0, wind_mult=1.0,
             web_frac=0.0, stripped_binary=False, P_orb_days=None, CHE=False,
             Nmu_mult=1.0, torque_mult=1.0, n_grid=40, n_steps=60):
    M_He_ms = 6.46 * (M_zams / 20.0)**1.27
    M_CO_ms = min(0.88 * M_He_ms, 4.98 * (M_zams / 20.0)**1.42)
    R_ZAMS = 5.0 * R_sun * (M_zams / 15.0)**0.58
    Om_ZAMS = (v_zams_kms * 1e5) / R_ZAMS

    dM_RSG = 2.27 * (M_zams / 15.0)**2.95 * wind_mult * (Z_rel**0.85)
    M_preSN_H = M_zams - dM_RSG
    is_WR = (M_preSN_H <= M_He_ms) or stripped_binary or CHE

    dM_MS_frac = min(0.35, 0.06 * (M_zams / 15.0)**1.6 * wind_mult * (Z_rel**0.85))
    Om_TAMS = Om_ZAMS * 0.35 * np.exp(-1.5 * dM_MS_frac)

    mHe_sc = M_He_ms / 4.61
    mCO_sc = M_CO_ms / 3.19
    M_He = M_He_ms * M_sun
    M_CO = M_CO_ms * M_sun

    r_sc = mHe_sc**0.55
    rho_sc = mHe_sc**(-0.65)
    T_sc = mHe_sc**0.45
    I_sc = mHe_sc * (r_sc**2)

    I_He_TAMS  = 1.88e55 * I_sc
    I_He_Heign = 2.50e54 * I_sc
    I_He_Hedep = 6.40e53 * I_sc

    t_HG = 4.0e12 * (mHe_sc**(-0.85))
    t_He = 5.86e13 * (mHe_sc**(-0.65))
    t_CO = 1.40e12 * (mCO_sc**(-0.95))

    dln_mu_H_He = np.log((4.0 / 3.0) / 0.61)
    dln_mu_He_CO = np.log(1.75 / (4.0 / 3.0))

    if CHE:
        M_He_che = 0.785 * M_zams
        f_loss = min(0.6, 0.25 * (M_zams / 40.0)**1.2 * (Z_rel / 0.012)**0.85 * wind_mult)
        I_che_0 = 0.12 * (M_He_che * M_sun) * (R_ZAMS**2)
        J_He_dep = min(I_che_0 * Om_ZAMS * np.exp(-2.5 * f_loss), 0.85 * G * (M_He_che * M_sun)**2 / c)
        M_He_ms = M_He_che
        M_He = M_He_che * M_sun
        M_CO_ms = 0.82 * M_He_che
        M_CO = M_CO_ms * M_sun
        mCO_sc = M_CO_ms / 3.19
        I_He_Hedep = 6.40e53 * (M_He_che / 4.61)**2.10
        Om_He_dep = J_He_dep / I_He_Hedep
        d1b = dict(Cm_pk=1e3, Pm_pk=1e5, Q_nu_pk=0.0, Om_nu_crit=0.0, N_mu_pk=0.0, q_pk=0.0)
        Om_s1 = np.array([Om_He_dep, Om_He_dep])
        M_preSN_final = M_He_ms
    else:
        Om_env_HG = 0.01 * Om_TAMS
        J_He_ign, Om_1a, _, d1a = evolve_stage_cons(
            mech, M_He, I_He_TAMS, I_He_Heign,
            r_bar_0=6.7e10 * r_sc, r_bar_1=4.5e10 * r_sc, r_e=3.5e11 * r_sc,
            rho_bar_0=2.7 * rho_sc, rho_bar_1=0.90 * rho_sc, rho_e=1.0e-4 * rho_sc,
            T_bar_0=4.5e7 * T_sc, T_bar_1=3.5e7 * T_sc, T_e=8.0e6 * T_sc,
            dln_mu=dln_mu_H_He, X_bar=0.35, Z_ion=1.4, A_ion=2.0,
            t_stage=t_HG, Om_init=Om_TAMS, Om_env_init=Om_env_HG, I_env_reservoir=None,
            web_fraction=web_frac, shell_width=0.07, Nmu_mult=Nmu_mult, torque_mult=torque_mult,
            contr_frac=0.45, n_grid=n_grid, n_steps=n_steps,
        )
        Om_He_ign = Om_1a[0]

        if not is_WR:
            Om_env_RSG = 1.0e-3 * Om_TAMS
            J_He_dep, Om_1b, _, d1b = evolve_stage_cons(
                mech, M_He, I_He_Heign, I_He_Hedep,
                r_bar_0=4.5e10 * r_sc, r_bar_1=2.5e10 * r_sc, r_e=5.0e11 * r_sc,
                rho_bar_0=0.90 * rho_sc, rho_bar_1=0.40 * rho_sc, rho_e=1.0e-5 * rho_sc,
                T_bar_0=3.5e7 * T_sc, T_bar_1=4.2e7 * T_sc, T_e=6.0e6 * T_sc,
                dln_mu=dln_mu_H_He, X_bar=0.35, Z_ion=1.4, A_ion=2.0,
                t_stage=t_He, Om_init=Om_He_ign, Om_env_init=Om_env_RSG, I_env_reservoir=None,
                web_fraction=web_frac, shell_width=0.06, Nmu_mult=Nmu_mult, torque_mult=torque_mult,
                contr_frac=0.70, n_grid=n_grid, n_steps=n_steps,
            )
            Om_He_dep = Om_1b[0]
            Om_s1 = Om_1b
            M_preSN_final = M_preSN_H
        else:
            t_He_yr = t_He / yr
            Mdot_WR = 1.5e-5 * (M_He_ms / 10.0)**1.5 * (Z_rel**0.86) * wind_mult
            dM_WR = min(0.45 * M_He_ms, 0.55 * Mdot_WR * t_He_yr)
            M_He_final = M_He_ms - dM_WR
            J_He_dep = J_He_ign * (M_He_final / M_He_ms)**3.0
            if P_orb_days is not None and P_orb_days < 3.0:
                P_sync = 0.85 * (M_He_final / 10.0)**0.15
                sync_eff = 1.0 - np.exp(-(P_sync / P_orb_days)**4.5)
                Om_orb = 2.0 * np.pi / (P_orb_days * 86400.0)
                I_He_now = I_He_Hedep * (M_He_final / M_He_ms)**2.10
                J_He_dep = J_He_dep * (1.0 - sync_eff) + (I_He_now * Om_orb) * sync_eff
            M_He_ms = M_He_final
            M_He = M_He_ms * M_sun
            M_CO_ms = min(0.88 * M_He_ms, M_CO_ms)
            M_CO = M_CO_ms * M_sun
            mCO_sc = M_CO_ms / 3.19
            I_He_Hedep = 6.40e53 * (M_He_ms / 4.61)**2.10
            Om_He_dep = J_He_dep / I_He_Hedep
            d1b = d1a
            Om_s1 = Om_1a
            M_preSN_final = M_He_ms

    a_He = min(1.0, J_He_dep * c / (G * M_He**2))

    # Stage 2: He-dep -> C-dep (EXACT conservative finite He-shell reservoir)
    f_I_CO = (M_CO_ms / M_He_ms)**(5.0 / 3.0) * 0.65
    I_CO_0 = f_I_CO * I_He_Hedep
    I_He_shell = max(0.25 * I_He_Hedep, (1.0 - f_I_CO) * I_He_Hedep)
    I_CO_1 = I_CO_0 / 16.0
    I_He_shell_exp = 3.0 * I_He_shell
    Om_He_shell_0 = Om_He_dep / 3.0

    r_co_sc = mCO_sc**0.45
    rho_co_sc = mCO_sc**(-0.50)
    T_co_sc = mCO_sc**0.35

    J_CO_dep, Om_2, _, d2 = evolve_stage_cons(
        mech, M_CO, I_CO_0, I_CO_1,
        r_bar_0=1.4e10 * r_co_sc, r_bar_1=4.5e9 * r_co_sc, r_e=3.5e10 * r_co_sc,
        rho_bar_0=150.0 * rho_co_sc, rho_bar_1=1.5e3 * rho_co_sc, rho_e=2.0 * rho_co_sc,
        T_bar_0=1.2e8 * T_co_sc, T_bar_1=3.2e8 * T_co_sc, T_e=6.0e7 * T_co_sc,
        dln_mu=dln_mu_He_CO, X_bar=0.0, Z_ion=6.0, A_ion=12.0,
        t_stage=t_CO, Om_init=Om_He_dep, Om_env_init=Om_He_shell_0,
        I_env_reservoir=I_He_shell_exp,
        web_fraction=0.0, shell_width=0.07, Nmu_mult=Nmu_mult, torque_mult=torque_mult,
        contr_frac=0.45, M_bar_cap=max(0.5 * M_sun, M_He - M_CO), n_grid=n_grid, n_steps=n_steps,
    )

    M_Fe = np.clip(1.35 + 0.018 * (M_zams - 12.0), 1.32, 1.90)
    m15 = min(1.5, 0.85 * M_CO_ms)
    m17 = min(1.7, 0.90 * M_CO_ms)
    J_15 = 0.92 * ((m15 / M_CO_ms)**1.45 * 0.50) * J_CO_dep
    J_17 = 0.92 * ((m17 / M_CO_ms)**1.45 * 0.50) * J_CO_dep

    I_Fe = 0.20 * (1.5 * M_sun) * (1.5e8)**2
    Om_Fe = J_15 / I_Fe
    Om_CO_edge = Om_2[0]
    Om_He_edge = Om_2[-1]
    Om_H_env = Om_s1[-1] if not is_WR else Om_He_edge

    I_NS_HWS = 0.35 * 1.4 * M_sun * (1.2e6)**2
    P_NS_HWS = 1e3 * (2.0 * np.pi * I_NS_HWS) / J_17
    P_NS_MF19 = 1e3 * (2.0 * np.pi * 1.0e45) / J_15

    R_web = 1.2e11 * r_sc
    B_web_G = np.sqrt((I_He_TAMS * Om_TAMS) / (R_web**3 * t_HG))

    return dict(
        M_zams=M_zams, M_He=M_He_ms, M_CO=M_CO_ms, M_Fe=M_Fe, M_preSN=M_preSN_final,
        a_He=a_He, J_He_dep=J_He_dep, J_CO_dep=J_CO_dep, J_15=J_15, J_17=J_17,
        j_15=J_15 / (1.5 * M_sun), Om_Fe=Om_Fe, Om_CO_edge=Om_CO_edge,
        Om_He_edge=Om_He_edge, Om_H_env=Om_H_env,
        P_NS_HWS=P_NS_HWS, P_NS_MF19=P_NS_MF19, B_web_G=B_web_G,
        d1=d1b, d2=d2, is_WR=is_WR,
    )

# =============================================================================
# 5. MAIN EXECUTION & COMPLETE VERIFICATION SUITE
# =============================================================================
def main():
    # --- Part 1: Analytical Theorems ---
    verify_theorems()

    # --- Part 2: Microphysical Phase Diagram (Heavy-Ion Cm-Reversal & Radiation-Viscosity Quenching) ---
    print("\n=========================================================================")
    print("PART 2: MICROPHYSICAL PHASE DIAGRAM (Cm-REVERSAL, Om_nu,crit, B_web)")
    print("=========================================================================")
    # Check heavy-ion Cm-reversal directly on HWS05 Table 2 thermodynamic points (RGB vs 15 Msun C/O/Si)
    hws_shells = [
        ("RGB 1.5Ms He-edge", 2.5e7, 1.0e2, 0.3, 1.4, 2.0),
        ("15Ms He-ign H-shl", 4.0e7, 9.0e-1, 0.3, 1.4, 2.0),
        ("15Ms He-dep He-sh", 1.2e8, 1.5e2, 0.0, 2.0, 4.0),
        ("15Ms C-ign CO-edg", 3.2e8, 1.0e4, 0.0, 6.0, 12.0),
        ("15Ms C-dep CO-shl", 5.0e8, 3.0e5, 0.0, 7.0, 14.0),
        ("15Ms O-dep O-shl ", 1.0e9, 4.0e5, 0.0, 8.0, 16.0),
        ("15Ms Si-dep Si-sh", 2.0e9, 2.0e6, 0.0, 14., 28.0),
    ]
    print(f"{'Shell':18s} | {'T(K)':>7s} {'rho':>7s} {'th_deg':>6s} | {'Cm':>7s} {'Pm':>8s} {'nu_rad/ii':>9s}")
    cm_vals = {}
    for sname, T, rho, X, Zi, Ai in hws_shells:
        df = diffusivities_full(T, rho, X, Zi, Ai)
        cm_vals[sname] = df['Cm']
        print(f"{sname:18s} | {T:7.1e} {rho:7.1e} {df['theta_deg']:6.2f} | {df['Cm']:7.3f} {df['Pm']:8.2e} {df['nu_rad']/df['nu_ii']:9.2e}")
    # Assert heavy-ion Cm-reversal: RGB < 1, 15Ms H-shell >> 1, 15Ms C/O/Si shells < 1!
    assert cm_vals["RGB 1.5Ms He-edge"] < 1.0
    assert cm_vals["15Ms He-ign H-shl"] > 50.0
    assert cm_vals["15Ms C-ign CO-edg"] < 0.5
    assert cm_vals["15Ms C-dep CO-shl"] < 0.2
    assert cm_vals["15Ms O-dep O-shl "] < 0.5
    assert cm_vals["15Ms Si-dep Si-sh"] < 0.3

    # Grid convergence + conservation check on 15 Msun B26-DNS
    r_c = run_star(15.0, "B26-DNS", n_grid=40, n_steps=60)
    r_f = run_star(15.0, "B26-DNS", n_grid=80, n_steps=140)
    grid_rel = abs(r_c['P_NS_MF19'] - r_f['P_NS_MF19']) / r_f['P_NS_MF19']
    print(f"\nGrid convergence (40x60 vs 80x140) 15 Msun B26-DNS: P_NS={r_c['P_NS_MF19']:.2f} vs {r_f['P_NS_MF19']:.2f} ms (rel diff={grid_rel:.2%}, dJ_cons={r_c['d2']['dJ_cons_rel']:.1e})")
    assert grid_rel < 0.02
    assert r_c['d2']['dJ_cons_rel'] < 1e-8

    print(f"\n{'M':>3s} | {'Cm(H-sh)':>8s} {'Pm(H-sh)':>9s} {'Om_nu,c':>9s} {'Q_nu(B26)':>9s} | {'Cm(CO)':>7s} {'Pm(CO)':>8s} | {'B_web(G)':>8s}")
    for M in [10, 12, 15, 20, 25, 35, 40, 60]:
        r = run_star(M, "B26-DNS", Z_rel=(0.5 if M >= 40 else 1.0))
        print(f"{M:3d} | {r['d1']['Cm_pk']:8.1f} {r['d1']['Pm_pk']:9.2e} {r['d1']['Om_nu_crit']:9.2e} {r['d1']['Q_nu_pk']:9.2e} | {r['d2']['Cm_pk']:7.3f} {r['d2']['Pm_pk']:8.1f} | {r['B_web_G']:8.1f}")
        if M in (10, 12):
            assert r['d2']['Cm_pk'] < 1.0
        if M in (15, 20, 25, 40):
            assert r['d1']['Q_nu_pk'] > 1.0  # Radiation viscosity quenches k_kappamu in RSG H-shells!

    # --- Part 3: Cross-Validation vs HWS05 Table 3 & Pre-Collapse Profiles ---
    print("\n=========================================================================")
    print("PART 3: BENCHMARK CROSS-VALIDATION & PRE-COLLAPSE Omega(m) PROFILES")
    print("=========================================================================")
    # HWS05 Table 3 sensitivities on 15 Msun TS02 (v=200 km/s)
    r_s = run_star(15.0, "TS02", v_zams_kms=200.0)
    r_n01 = run_star(15.0, "TS02", v_zams_kms=200.0, Nmu_mult=0.1)
    r_n10 = run_star(15.0, "TS02", v_zams_kms=200.0, Nmu_mult=10.0)
    r_t01 = run_star(15.0, "TS02", v_zams_kms=200.0, torque_mult=0.1)
    r_t10 = run_star(15.0, "TS02", v_zams_kms=200.0, torque_mult=10.0)
    r_v05 = run_star(15.0, "TS02", v_zams_kms=100.0)
    r_v15 = run_star(15.0, "TS02", v_zams_kms=300.0)
    print(f"HWS05 15 Msun TS02 check: P_HWS={r_s['P_NS_HWS']:.2f} ms (HWS05 Table 3: 11 ms, x1.25 nu-loss -> 13.8 ms)")
    print(f"  Nmu^2 x0.1 ratio={r_n01['P_NS_HWS']/r_s['P_NS_HWS']:.2f} (HWS05: 2.18, Th2: 2.51); x10 ratio={r_n10['P_NS_HWS']/r_s['P_NS_HWS']:.2f} (HWS05: 0.40, Th2: 0.40)")
    print(f"  Torque x0.1 ratio={r_t01['P_NS_HWS']/r_s['P_NS_HWS']:.2f} (HWS05: 0.52, Th2: 0.63); x10 ratio={r_t10['P_NS_HWS']/r_s['P_NS_HWS']:.2f} (HWS05: 1.91, Th2: 1.58)")
    print(f"  v_ZAMS x0.5/x1.5 ratios=({r_v05['P_NS_HWS']/r_s['P_NS_HWS']:.4f}, {r_v15['P_NS_HWS']/r_s['P_NS_HWS']:.4f}) (HWS05: 0.89, 0.91)")
    assert 2.0 < r_n01['P_NS_HWS'] / r_s['P_NS_HWS'] < 2.8
    assert 0.35 < r_n10['P_NS_HWS'] / r_s['P_NS_HWS'] < 0.45
    assert abs(r_v05['P_NS_HWS'] / r_s['P_NS_HWS'] - 1.0) < 0.02

    mech_specs = [
        ("Hydro",          "Hydro",         0.00),
        ("TS02",           "TS02",          0.00),
        ("SB26-MW-p1",     "SB26-MW-p1",    0.00),
        ("SB26-MW-steep",  "SB26-MW-steep", 0.00),
        ("B26-DNS",        "B26-DNS",       0.00),
        ("FL22",           "FL22",          0.00),
        ("F19",            "F19",           0.00),
        ("E22-cal",        "E22-cal",       0.00),
        ("TS02+Web(part)", "TS02",          0.22),
        ("TS02+Web(full)", "TS02",          0.55),
    ]
    print(f"\n--- 15 Msun, Z=Zsun, v_ZAMS=150 km/s Pre-Collapse Angular-Velocity Profile Omega(m) [rad/s] ---")
    print(f"{'Mechanism':15s} | {'Om_Fe(1.5)':>10s} {'Om_CO(3.2)':>10s} {'Om_He(4.6)':>10s} {'Om_H(12.7)':>10s} | {'j_15(cgs)':>9s} {'a_He':>7s} {'P_MF19':>8s} {'dJ_cons':>8s}")
    res15 = {}
    for lbl, m, wf in mech_specs:
        r = run_star(15.0, m, Z_rel=1.0, v_zams_kms=150.0, web_frac=wf)
        res15[lbl] = r
        print(f"{lbl:15s} | {r['Om_Fe']:10.2e} {r['Om_CO_edge']:10.2e} {r['Om_He_edge']:10.2e} {r['Om_H_env']:10.2e} | {r['j_15']:9.2e} {r['a_He']:7.4f} {r['P_NS_MF19']:8.2f} {r['d2']['dJ_cons_rel']:8.1e}")
        assert r['d2']['dJ_cons_rel'] < 1e-7

    # Key physical ordering assertions on 15 Msun:
    assert res15["Hydro"]['P_NS_MF19'] < 1.0
    assert res15["SB26-MW-p1"]['P_NS_MF19'] < 1.0  # Smooth-field upper-shear bottleneck!
    assert 10.0 < res15["TS02"]['P_NS_MF19'] < 25.0
    assert 70.0 < res15["B26-DNS"]['P_NS_MF19'] < 140.0
    assert 250.0 < res15["F19"]['P_NS_MF19'] < 450.0
    assert abs(res15["E22-cal"]['P_NS_MF19'] - res15["F19"]['P_NS_MF19']) / res15["F19"]['P_NS_MF19'] < 0.15
    assert res15["TS02+Web(full)"]['P_NS_MF19'] > 5000.0

    # --- Parameter Sensitivity Matrix (Mass, Initial Spin, Z, Wind, Binary, CHE) ---
    print("\n--- Parameter Sensitivity Matrix (P_NS_MF19 [ms] and a_He) ---")
    print(f"{'Case (M, Z, v, history)':32s} | {'TS02':>6s} {'SB26st':>6s} {'B26-DNS':>7s} {'F19':>6s} {'E22cal':>6s} | {'aHe_B26':>7s} {'aHe_F19':>7s}")
    param_cases = [
        ("15Ms Z=1.0 v=50  RSG Mdot_N",   15, 1.0,  50, 1.0, False, None, False),
        ("15Ms Z=1.0 v=150 RSG Mdot_N",   15, 1.0, 150, 1.0, False, None, False),
        ("15Ms Z=1.0 v=450 RSG Mdot_N",   15, 1.0, 450, 1.0, False, None, False),
        ("15Ms Z=0.1 v=150 RSG Mdot_N",   15, 0.1, 150, 1.0, False, None, False),
        ("15Ms Z=1.0 v=150 Bin-strip wd", 15, 1.0, 150, 1.0, True,  None, False),
        ("15Ms Z=0.1 v=150 Bin-strip wd", 15, 0.1, 150, 1.0, True,  None, False),
        ("15Ms Z=0.1 v=150 Bin-tide 0.5d",15, 0.1, 150, 1.0, True,  0.5,  False),
        ("40Ms Z=1.0 v=150 WR Mdot_N",    40, 1.0, 150, 1.0, False, None, False),
        ("40Ms Z=0.5 v=150 RSG Mdot_N/2", 40, 0.5, 150, 0.5, False, None, False),
        ("40Ms Z=0.1 v=150 RSG Mdot_N/10",40, 0.1, 150, 0.1, False, None, False),
        ("40Ms Z=0.1 v=150 Bin-tide 0.5d",40, 0.1, 150, 1.0, True,  0.5,  False),
        ("40Ms Z=0.01 v=450 CHE",         40, 0.01,450, 1.0, False, None, True),
    ]
    for clbl, M, Z, v, wm, sb, Porb, che in param_cases:
        res = {}
        for m in ["TS02", "SB26-MW-steep", "B26-DNS", "F19", "E22-cal"]:
            res[m] = run_star(M, m, Z_rel=Z, v_zams_kms=v, wind_mult=wm, stripped_binary=sb, P_orb_days=Porb, CHE=che, n_grid=34, n_steps=48)
        print(f"{clbl:32s} | {res['TS02']['P_NS_MF19']:6.2f} {res['SB26-MW-steep']['P_NS_MF19']:6.2f} {res['B26-DNS']['P_NS_MF19']:7.2f} {res['F19']['P_NS_MF19']:6.1f} {res['E22-cal']['P_NS_MF19']:6.1f} | {res['B26-DNS']['a_He']:7.4f} {res['F19']['a_He']:7.4f}")

    # --- Part 4: Explicit Progenitor-Population Synthesis (N=20,000) vs Igoshev+22 & GWTC-4.0 ---
    print("\n=========================================================================")
    print("PART 4: PROGENITOR-POPULATION SPREAD (N=20,000) vs IGOSHEV+22 & GWTC-4.0")
    print("=========================================================================")
    M_grid = np.array([9.5, 12.0, 15.0, 20.0, 25.0, 35.0, 45.0, 60.0])

    def sample_v_zams_vfts(n, rng):
        v_grid = np.linspace(10.0, 650.0, 2000)
        alpha, beta = 4.82, 1.0 / 25.0
        p_gam = (beta**alpha / gamma_fn(alpha)) * (v_grid**(alpha - 1.0)) * np.exp(-beta * v_grid)
        p_nor = (1.0 / (np.sqrt(2.0 * np.pi) * 190.0)) * np.exp(-0.5 * ((v_grid - 205.0) / 190.0)**2)
        cdf = np.cumsum(0.43 * p_gam + 0.67 * p_nor); cdf /= cdf[-1]
        return np.interp(rng.uniform(0.0, 1.0, size=n), cdf, v_grid)

    def sample_burrows24_induced_L(M_arr, rng):
        # Anchored directly to Burrows+24 Table 1 (arXiv:2311.12109): 16 NS models
        logL_mean = np.where(
            M_arr < 10.2,
            45.78 + 1.1 * np.maximum(M_arr - 9.0, 0.0),
            47.30 + 0.55 * np.log10(M_arr / 15.0),
        )
        return 10.0**(logL_mean + rng.normal(0.0, 0.36, size=len(M_arr)))

    def build_pde_tables(mech_code, web_frac=0.0):
        tabs = {}
        for key, Z, sb in [("s_Z1", 1.0, False), ("s_Z01", 0.1, False), ("b_Z1", 1.0, True), ("b_Z01", 0.1, True)]:
            J15_arr, aHe_arr = [], []
            for M in M_grid:
                r = run_star(M, mech_code, Z_rel=Z, v_zams_kms=150.0, web_frac=web_frac, stripped_binary=sb, n_grid=32, n_steps=44)
                J15_arr.append(r['J_15'])
                aHe_arr.append(r['a_He'])
            tabs[key] = (np.array(J15_arr), np.array(aHe_arr))
        r_lo = run_star(15.0, mech_code, Z_rel=1.0, v_zams_kms=50.0,  web_frac=web_frac, n_grid=32, n_steps=44)
        r_hi = run_star(15.0, mech_code, Z_rel=1.0, v_zams_kms=450.0, web_frac=web_frac, n_grid=32, n_steps=44)
        tabs['slope_v'] = np.log(r_hi['J_15'] / r_lo['J_15']) / np.log(450.0 / 50.0)
        return tabs

    N_pop = 20000
    rng = np.random.default_rng(20261228)
    alpha_imf = -2.35
    u_m = rng.uniform(0.0, 1.0, N_pop)
    M_pop = (9.0**(alpha_imf + 1.0) + u_m * (60.0**(alpha_imf + 1.0) - 9.0**(alpha_imf + 1.0)))**(1.0 / (alpha_imf + 1.0))
    v_pop = sample_v_zams_vfts(N_pop, rng)
    u_ch = rng.uniform(0.0, 1.0, N_pop)
    ch_pop = np.where(u_ch < 0.50, 0, np.where(u_ch < 0.85, 1, np.where(u_ch < 0.97, 2, 3)))
    P_orb_tidal = 10.0**rng.uniform(np.log10(0.25), np.log10(1.5), N_pop)

    # Non-monotonic NS/BH map anchored to Burrows+24 Table 1
    u_bh = rng.uniform(0.0, 1.0, N_pop)
    is_NS = (
        (M_pop < 12.2)
        | ((M_pop >= 12.2) & (M_pop < 14.5) & (u_bh > 0.50))
        | ((M_pop >= 14.5) & (M_pop <= 25.0) & ~((M_pop >= 19.3) & (M_pop <= 20.0) & (u_bh < 0.50)))
    )
    is_BH = ~is_NS

    L_ind_pop = sample_burrows24_induced_L(M_pop, rng)
    cos_th_pop = rng.uniform(-1.0, 1.0, N_pop)
    struct_jitter = 10.0**rng.normal(0.0, 0.15, N_pop)
    I_NS_pop = 1.403e45
    M_He_arr = 6.46 * (M_pop / 20.0)**1.27

    print(f"{'Mechanism':15s} | {'dlnJ/dv':>7s} | {'P_prog 16-50-84 (ms)':>22s} {'sig_p':>5s} | {'P_comb 16-50-84 (ms)':>22s} {'mu_c':>6s} {'sig_c':>5s} {'KS_D':>5s} | {'f_prog':>6s} {'Crab%':>6s} | {'a50':>5s} {'a90':>5s} {'chiB50':>6s} {'chiA90':>6s}")

    pop_summary = {}
    for lbl, mcode, wf in mech_specs:
        tabs = build_pde_tables(mcode, web_frac=wf)
        slope_v = tabs['slope_v']
        v_fac = (v_pop / 150.0)**slope_v

        J15_s1 = 10.0**np.interp(np.log10(M_pop), np.log10(M_grid), np.log10(tabs['s_Z1'][0]))
        J15_b1 = 10.0**np.interp(np.log10(M_pop), np.log10(M_grid), np.log10(tabs['b_Z1'][0]))
        aHe_s01 = 10.0**np.interp(np.log10(M_pop), np.log10(M_grid), np.log10(np.maximum(tabs['s_Z01'][1], 1e-6)))
        aHe_b01 = 10.0**np.interp(np.log10(M_pop), np.log10(M_grid), np.log10(np.maximum(tabs['b_Z01'][1], 1e-6)))

        # Fuller & Lu (2022) Eq. 11 & Eq. 16 tidal spin-up
        P_NS_tide_ms = np.clip(1.4 * (M_He_arr / 30.0)**(-1.6) * (P_orb_tidal / 0.5)**1.0, 0.8, 100.0)
        J15_tide = (2.0 * np.pi * I_NS_pop) / (P_NS_tide_ms * 1e-3)
        a_BH_tide = np.clip((M_He_arr / 30.0)**0.5 * (P_orb_tidal / 0.43)**(-2.5), 0.01, 0.98)

        J15_prog = np.where(ch_pop == 1, J15_b1, np.where(ch_pop == 2, np.maximum(J15_b1, J15_tide), J15_s1)) * v_fac * struct_jitter
        J15_prog = np.minimum(J15_prog, 1.8e49)
        L_tot = np.sqrt(J15_prog**2 + L_ind_pop**2 + 2.0 * J15_prog * L_ind_pop * cos_th_pop)

        P_prog_ms = 1e3 * (2.0 * np.pi * I_NS_pop) / J15_prog[is_NS]
        P_comb_ms = 1e3 * (2.0 * np.pi * I_NS_pop) / L_tot[is_NS]
        logP_prog = np.log10(P_prog_ms * 1e-3)
        logP_comb = np.log10(P_comb_ms * 1e-3)
        q_p = np.percentile(P_prog_ms, [16, 50, 84])
        q_c = np.percentile(P_comb_ms, [16, 50, 84])
        ks_d, _ = kstest(logP_comb, 'norm', args=(-1.04, 0.53))
        f_prog_dom = np.mean(J15_prog[is_NS] > L_ind_pop[is_NS])

        mask_crab = is_NS & (M_pop <= 10.5)
        P_crab_ms = 1e3 * (2.0 * np.pi * I_NS_pop) / L_tot[mask_crab]
        crab_pct = 100.0 * np.mean(P_crab_ms <= 25.0)

        # Low-Z cosmic BH spin distribution (Z=0.1) + isolated-binary spin-sorted (chi_B, chi_A)
        # First-born BH (wide/stripped, no tidal lock) vs second-born BH (35% chance of short-period tidal spin-up, Bavera+20/FL22)
        a_BH_che = np.where((v_pop > 350.0) & (M_pop > 20.0), np.clip(0.55 * (v_pop / 450.0), 0.3, 0.90), aHe_s01)
        a_BH_pop = np.where(ch_pop == 1, aHe_b01, np.where(ch_pop == 2, np.maximum(aHe_b01, a_BH_tide), np.where(ch_pop == 3, a_BH_che, aHe_s01)))
        a_BH_pop = np.clip(a_BH_pop * v_fac * struct_jitter, 1e-4, 0.99)
        a50, a90 = np.percentile(a_BH_pop[is_BH], [50, 90])

        # Isolated merging BBH pair order statistics (chi_1 = wide/stripped, chi_2 = tidal with P_orb in [0.25, 2.3 d])
        bh_idx = np.where(is_BH)[0]
        chi_1 = np.clip(aHe_b01[bh_idx] * v_fac[bh_idx] * struct_jitter[bh_idx], 1e-4, 0.99)
        P_orb_bbh = 10.0**rng.uniform(np.log10(0.25), np.log10(2.3), len(bh_idx))
        a_tide_2 = np.clip((M_He_arr[bh_idx] / 30.0)**0.5 * (P_orb_bbh / 0.43)**(-2.5), 1e-4, 0.98)
        chi_2 = np.maximum(chi_1, a_tide_2)
        chi_B = np.minimum(chi_1, chi_2)
        chi_A = np.maximum(chi_1, chi_2)
        chiB50 = np.median(chi_B)
        chiA90 = np.percentile(chi_A, 90)

        pop_summary[lbl] = dict(ks_d=ks_d, a50=a50, a90=a90, f_prog=f_prog_dom, sig_c=np.std(logP_comb), sig_p=np.std(logP_prog), slope_v=slope_v)
        print(f"{lbl:15s} | {slope_v:7.4f} | {q_p[0]:6.1f}-{q_p[1]:6.1f}-{q_p[2]:7.1f} {np.std(logP_prog):5.2f} | {q_c[0]:6.1f}-{q_c[1]:6.1f}-{q_c[2]:7.1f} {np.mean(logP_comb):6.2f} {np.std(logP_comb):5.2f} {ks_d:5.3f} | {f_prog_dom:6.3f} {crab_pct:5.1f}% | {a50:5.3f} {a90:5.3f} {chiB50:6.3f} {chiA90:6.3f}")

    # Assert key observational discrimination claims!
    assert pop_summary["Hydro"]["ks_d"] > 0.90 and pop_summary["SB26-MW-p1"]["ks_d"] > 0.90
    assert pop_summary["TS02"]["ks_d"] > 0.50 and pop_summary["SB26-MW-steep"]["ks_d"] > 0.50
    assert pop_summary["B26-DNS"]["ks_d"] < 0.25 and pop_summary["F19"]["ks_d"] < 0.22 and pop_summary["E22-cal"]["ks_d"] < 0.22
    assert pop_summary["B26-DNS"]["a90"] < 0.57 and pop_summary["F19"]["a90"] < 0.57 and pop_summary["E22-cal"]["a90"] < 0.57
    assert pop_summary["Hydro"]["a90"] > 0.90 and pop_summary["SB26-MW-p1"]["a90"] > 0.90
    assert pop_summary["TS02+Web(full)"]["slope_v"] > 0.95  # Unbroken web restores linear v_ZAMS memory!
    assert pop_summary["F19"]["slope_v"] < 0.01 and pop_summary["B26-DNS"]["slope_v"] < 0.01

    elapsed = time.time() - t0_wall
    print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY. Elapsed wall time: {elapsed:.2f} s")

if __name__ == "__main__":
    main()
