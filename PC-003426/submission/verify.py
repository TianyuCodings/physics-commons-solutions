#!/usr/bin/env python3
"""
Verification script for PC-003426:
Effect of applied mechanical stress on microstructural hydrogen trap binding strength.

Uses only Python stdlib, numpy, and scipy (no network access).
Reproduces every analytical identity and numerical value reported in SOLUTION.md,
grounded strictly in published DFT/atomistic and validated continuum HEDE parameters.
"""

import math
import numpy as np
from scipy import integrate, optimize

# =============================================================================
# Physical Constants (CODATA 2018 exact)
# =============================================================================
EV_TO_J = 1.602176634e-19
KB_EV_K = 8.617333262e-5               # eV / K
N_A = 6.02214076e23                    # 1 / mol
R_GAS = 8.314462618                    # J / (mol K)
GPA_TO_EV_A3 = 1e9 * 1e-30 / EV_TO_J   # 0.006241509074460763 eV / A^3
KJMOL_TO_EV = 1000.0 / (N_A * EV_TO_J) # 0.010364269656262174 eV / (kJ/mol)


def main():
    print("=" * 84)
    print("PC-003426 VERIFICATION SUITE")
    print("=" * 84)

    # =========================================================================
    # PART 1: EXACT THERMODYNAMIC & ELASTIC IDENTITIES
    # =========================================================================
    print("\n[PART 1] Verifying Dilute-Limit Legendre Transform & Elastic Identities")
    # Alpha-Fe cubic constants, H dipole & polarizability from Lucas et al. (2026), arXiv:2606.26782
    C11_Fe_GPa, C12_Fe_GPa, C44_Fe_GPa = 296.0, 147.0, 96.0
    C11_Fe, C12_Fe, C44_Fe = np.array([C11_Fe_GPa, C12_Fe_GPa, C44_Fe_GPa]) * GPA_TO_EV_A3
    C_voigt = np.array([
        [C11_Fe, C12_Fe, C12_Fe, 0.0, 0.0, 0.0],
        [C12_Fe, C11_Fe, C12_Fe, 0.0, 0.0, 0.0],
        [C12_Fe, C12_Fe, C11_Fe, 0.0, 0.0, 0.0],
        [0.0, 0.0, 0.0, C44_Fe, 0.0, 0.0],
        [0.0, 0.0, 0.0, 0.0, C44_Fe, 0.0],
        [0.0, 0.0, 0.0, 0.0, 0.0, C44_Fe],
    ])
    S_voigt = np.linalg.inv(C_voigt)

    # Tetragonal H dipole variants (arXiv:2606.26782 Eqs. 10-12) & polarizability (Eq. 6)
    p1, p2 = 5.87, 5.44  # eV
    P_variants = {
        "x": np.array([p2, p1, p1, 0.0, 0.0, 0.0]),
        "y": np.array([p1, p2, p1, 0.0, 0.0, 0.0]),
        "z": np.array([p1, p1, p2, 0.0, 0.0, 0.0]),
    }
    Om_variants = {k: S_voigt @ P for k, P in P_variants.items()}
    a11, a12, a44 = 7.52, 9.55, -9.08  # eV (arXiv:2606.26782 Eq. 6)
    alpha_voigt = np.array([
        [a11, a12, a12, 0.0, 0.0, 0.0],
        [a12, a11, a12, 0.0, 0.0, 0.0],
        [a12, a12, a11, 0.0, 0.0, 0.0],
        [0.0, 0.0, 0.0, a44, 0.0, 0.0],
        [0.0, 0.0, 0.0, 0.0, a44, 0.0],
        [0.0, 0.0, 0.0, 0.0, 0.0, a44],
    ])
    A_voigt = S_voigt @ alpha_voigt @ S_voigt  # Stress-form diaelastic tensor A = S : alpha : S

    # Verify Legendre transform G_def - G_perf = -sig:Om - 0.5*sig:A:sig - (1/2V)*P:S:P + O(1/V^2)
    sig_test = np.array([3.0, -1.0, 0.5, 1.2, -0.7, 0.4]) * GPA_TO_EV_A3
    V_test = 1.0e7  # A^3
    C_eff = C_voigt - alpha_voigt / V_test
    eps_eq = np.linalg.solve(C_eff, sig_test + P_variants["z"] / V_test)
    G_def = 0.5 * V_test * eps_eq @ C_eff @ eps_eq - P_variants["z"] @ eps_eq - V_test * sig_test @ eps_eq
    eps_perf = S_voigt @ sig_test
    G_perf = 0.5 * V_test * eps_perf @ C_voigt @ eps_perf - V_test * sig_test @ eps_perf
    dG_num = G_def - G_perf
    dG_dilute = -sig_test @ Om_variants["z"] - 0.5 * sig_test @ A_voigt @ sig_test
    # Complete O(1/V) finite-size correction from expanding (C - alpha/V)^-1 = S + (1/V)SAS + (1/V^2)SASAS
    corr_invV = (
        -0.5 * (P_variants["z"] @ S_voigt @ P_variants["z"])
        - (sig_test @ A_voigt @ P_variants["z"])
        - 0.5 * (sig_test @ (A_voigt @ alpha_voigt @ S_voigt) @ sig_test)
    ) / V_test
    leg_err = abs(dG_num - (dG_dilute + corr_invV))
    print(f"  Legendre transform check (V=1e7 A^3): |num - (dilute + O(1/V))| = {leg_err:.3e} eV")
    assert leg_err < 1e-11, f"Legendre transform mismatch: {leg_err}"

    # Verify Cottrell linear-dipole cancellation + exact bilinear cross-coupling
    eps_d_test = np.array([0.015, 0.015, 0.015, 0.03, -0.02, 0.01])
    eps_ext_test = S_voigt @ sig_test
    eps_tot = eps_d_test + eps_ext_test
    E_trap = -P_variants["z"] @ eps_tot - 0.5 * eps_tot @ alpha_voigt @ eps_tot
    E_bulk = -P_variants["z"] @ eps_ext_test - 0.5 * eps_ext_test @ alpha_voigt @ eps_ext_test
    Eb_full = E_bulk - E_trap
    Eb_zero = P_variants["z"] @ eps_d_test + 0.5 * eps_d_test @ alpha_voigt @ eps_d_test
    Eb_cross_ana = eps_d_test @ alpha_voigt @ S_voigt @ sig_test
    cott_err = abs((Eb_full - Eb_zero) - Eb_cross_ana)
    print(f"  Cottrell cross-coupling identity residual = {cott_err:.3e} eV")
    assert cott_err < 1e-15

    # =========================================================================
    # PART 2: BCC TUNGSTEN (W) — VASP DFT MULTI-OCCUPANCY TRAPS
    # Sources: Mason et al. 2023 (2305.10814 Tabs 1, 4), Mason et al. 2018 (1812.06874 Tabs 2, 4),
    #          Tirumala & Mason 2025 (2509.22012 Tab 4), Mason et al. 2026 (2607.06122 Sec 2.2)
    # =========================================================================
    print("\n[PART 2] BCC Tungsten (W) VASP DFT Multi-Occupancy Traps")
    a0_W = 3.186  # A (2305.10814 Table 1)
    Omega0_W = a0_W**3 / 2.0  # 16.169916 A^3
    C11_W, C12_W, C44_W = 3.229, 1.224, 0.888  # eV/A^3 (2305.10814 Table 1)
    B_W_eV = (C11_W + 2.0 * C12_W) / 3.0
    B_W_GPa = B_W_eV / GPA_TO_EV_A3
    Omega_L_W = 0.15 * Omega0_W  # 2.425487 A^3 (De Backer 2018 / 2305.10814 Table 4)
    Omega_rel_vHn = np.array([-0.32, -0.24, -0.205, -0.170, -0.131, -0.094, -0.055]) * Omega0_W
    dOm_add_vHn = np.diff(Omega_rel_vHn)
    dOm_b_vHn = dOm_add_vHn - Omega_L_W
    eta_vHn = dOm_add_vHn / Omega_L_W
    slope_vHn_meV = dOm_b_vHn * GPA_TO_EV_A3 * 1000.0
    Eb_W_stat = np.array([1.28, 1.25, 1.11, 1.00, 0.91, 0.32])  # eV (Heinola 2010b / 2305.10814 Tab 4)
    Eb_W_zpe  = np.array([1.43, 1.41, 1.22, 1.11, 1.00, 0.47])  # eV (with ZPE, 2305.10814 Tab 4)
    W_deg_mason = np.array([1, 6, 3, 12, 12, 3, 1], dtype=float)  # 2607.06122 Sec 2.2
    W_deg_sym   = np.array([1, 6, 3, 12, 12, 6, 1], dtype=float)  # hole-particle symmetry check
    Omega_v_form = Omega0_W + Omega_rel_vHn[0]  # +0.68 Omega0_W

    print(f"  W DFT: Omega0 = {Omega0_W:.4f} A^3, B = {B_W_GPa:.2f} GPa, Omega_L = {Omega_L_W:.4f} A^3 (+{Omega_L_W*GPA_TO_EV_A3*1e3:.3f} meV/GPa)")
    assert abs(Omega0_W - 16.1699) < 1e-3
    assert abs(B_W_GPa - 303.19) < 0.05
    assert np.all(eta_vHn < 1.0) and np.all(slope_vHn_meV < 0.0)

    print("  Monovacancy VH_n (n=1..6) DFT slopes (2305.10814 Tab 4):")
    for i in range(6):
        eb5 = Eb_W_stat[i] + 5.0 * slope_vHn_meV[i] / 1000.0
        eb10 = Eb_W_stat[i] + 10.0 * slope_vHn_meV[i] / 1000.0
        boost5 = math.exp(-5.0 * slope_vHn_meV[i] / (1000.0 * KB_EV_K * 300.0))
        print(f"    n={i+1}: Eb0={Eb_W_stat[i]:.2f}({Eb_W_zpe[i]:.2f} ZPE) eV, dOm_add={dOm_add_vHn[i]/Omega0_W:+.3f}Om0, "
              f"eta={eta_vHn[i]:.3f}, dEb/ds_h={slope_vHn_meV[i]:+.2f} meV/GPa, Eb(5GPa)={eb5:.3f}, Eb(10GPa)={eb10:.3f} eV, xL_crit_boost(300K,5GPa)={boost5:.2f}x")
    cum_slope_W = np.sum(slope_vHn_meV)
    print(f"    Cumulative 6H: sum(dOm_add)={np.sum(dOm_add_vHn)/Omega0_W:+.3f}Om0, sum(dOm_b)={np.sum(dOm_b_vHn)/Omega0_W:+.3f}Om0, slope={cum_slope_W:+.2f} meV/GPa")
    assert abs(cum_slope_W - (-64.088)) < 0.02

    # SIA crowdion iH (2305.10814 Tabs 1, 4 & text)
    dOm_add_iH = (1.719 - 1.57) * Omega0_W
    eta_iH = dOm_add_iH / Omega_L_W
    slope_iH_meV = (dOm_add_iH - Omega_L_W) * GPA_TO_EV_A3 * 1000.0
    print(f"  SIA crowdion iH: Eb0=0.33 eV, dOm_add=+0.149 Om0, eta={eta_iH:.3f}, dEb/ds_h={slope_iH_meV:+.3f} meV/GPa")
    assert abs(eta_iH - 0.9933) < 1e-3

    # Sign reversal across W DFT complexes in Tirumala & Mason 2025 (2509.22012 Table 4, Omega_L=0.18 Om0)
    Omega_L_W25 = 0.18 * Omega0_W
    Ef_H_25 = 0.93
    complexes_25 = [
        ("V -> VH1",         3.49,  3.21, -0.32, -0.27),
        ("VHe1 -> VHe1H1",   5.09,  5.00, -0.23, -0.11),
        ("VHe1H1 -> VHe1H2", 5.00,  4.99, -0.11,  0.01),
        ("VHe1H2 -> VHe1H3", 4.99,  5.01,  0.01,  0.10),
        ("VHe1H3 -> VHe1H4", 5.01,  5.07,  0.10,  0.30),
        ("VHe2H1 -> VHe2H2", 8.12,  8.13,  0.09,  0.27),
        ("VHe3 -> VHe3H1",  11.22, 11.22,  0.14,  0.37),
        ("He1 -> He1H1",     6.22,  7.00,  0.36,  0.59),
        ("He1H2 -> He1H3",   7.64,  8.35,  0.77,  0.96),
        ("V2He1H1->V2He1H2", 8.17,  7.65, -0.43, -0.37),
    ]
    print("  Sign-reversal proof (2509.22012 Tab 4, Omega_L=0.18 Om0):")
    n_weaken, n_neutral, n_strengthen = 0, 0, 0
    for name, Ep, Ec, Op, Oc in complexes_25:
        eb0 = Ep + Ef_H_25 - Ec
        dO = Oc - Op
        eta = dO / 0.18
        sl = (dO - 0.18) * Omega0_W * GPA_TO_EV_A3 * 1000.0
        if sl < -1e-6:
            n_weaken += 1
            tag = "WEAKEN"
        elif sl > 1e-6:
            n_strengthen += 1
            tag = "STRENGTHEN"
        else:
            n_neutral += 1
            tag = "NEUTRAL"
        print(f"    {name:<18}: Eb0={eb0:.2f} eV, dOm_add={dO:+.2f}Om0, eta={eta:.3f}, slope={sl:+6.2f} meV/GPa [{tag}]")
    assert n_weaken > 0 and n_neutral > 0 and n_strengthen > 0

    # Grand-canonical W monovacancy statistics & exact path-integrated 3-way decomposition
    def w_vac_state(sh_GPa, mu_rel, T, Eb0=Eb_W_stat, W_deg=W_deg_mason, Om_L=Omega_L_W, const_Eb=False):
        beta = 1.0 / (KB_EV_K * T)
        sh = sh_GPa * GPA_TO_EV_A3
        ln_lam = beta * (mu_rel + sh * Om_L)
        if const_Eb:
            Bn = np.concatenate(([0.0], np.cumsum(Eb0)))
            dBn = np.zeros(7)
        else:
            dOb = dOm_add_vHn - Om_L
            Bn = np.concatenate(([0.0], np.cumsum(Eb0 + sh * dOb)))
            dBn = np.concatenate(([0.0], np.cumsum(dOb)))
        n = np.arange(7, dtype=float)
        lw = np.log(W_deg) + n * ln_lam + beta * Bn
        lw -= np.max(lw)
        y = np.exp(lw)
        y /= np.sum(y)
        mn = float(np.sum(n * y))
        vn = float(np.sum((n - mn) ** 2 * y))
        cov_dB = float(np.sum((n - mn) * (dBn - np.sum(dBn * y)) * y))
        lam = math.exp(ln_lam)
        x_L = 6.0 * lam / (1.0 + lam)
        return dict(y=y, mean_n=mn, var_n=vn, cov_dB=cov_dB, x_L=x_L, ln_lam=ln_lam)

    # Verify exact differential identity vs central finite difference
    T_fd, mu_fd, sh_fd, h_fd = 600.0, -0.807, 2.5, 1e-5
    st_p = w_vac_state(sh_fd + h_fd, mu_fd, T_fd)
    st_m = w_vac_state(sh_fd - h_fd, mu_fd, T_fd)
    st_0 = w_vac_state(sh_fd, mu_fd, T_fd)
    dn_dsh_fd = (st_p["mean_n"] - st_m["mean_n"]) / (2.0 * h_fd)
    beta_fd = 1.0 / (KB_EV_K * T_fd)
    dn_dsh_ana = beta_fd * (st_0["var_n"] * Omega_L_W + st_0["cov_dB"]) * GPA_TO_EV_A3
    fd_err = abs(dn_dsh_fd - dn_dsh_ana)
    print(f"  Exact differential covariance identity residual = {fd_err:.3e} GPa^-1")
    assert fd_err < 1e-9

    print("  Open-system (fixed mu_H) 3-way path-integrated decomposition (0 -> 5 GPa):")
    for T, xL0, sh_t in [(600.0, 1e-6, 5.0), (1000.0, 1e-5, 5.0)]:
        beta = 1.0 / (KB_EV_K * T)
        lam0 = (xL0 / 6.0) / (1.0 - xL0 / 6.0)
        mu_rel = math.log(lam0) / beta
        s0 = w_vac_state(0.0, mu_rel, T)
        s1 = w_vac_state(sh_t, mu_rel, T)
        s1_c = w_vac_state(sh_t, mu_rel, T, const_Eb=True)
        dI, _ = integrate.quad(lambda u: beta * w_vac_state(u * sh_t, mu_rel, T)["var_n"] * Omega_L_W * (sh_t * GPA_TO_EV_A3), 0, 1, epsabs=1e-13, epsrel=1e-13)
        dII, _ = integrate.quad(lambda u: beta * w_vac_state(u * sh_t, mu_rel, T)["cov_dB"] * (sh_t * GPA_TO_EV_A3), 0, 1, epsabs=1e-13, epsrel=1e-13)
        dn_exact = s1["mean_n"] - s0["mean_n"]
        dn_const = s1_c["mean_n"] - s0["mean_n"]
        resid = abs((dI + dII) - dn_exact)
        assert resid < 1e-13
        # Logarithmic decomposition for equilibrated vacancy concentration C_T = rho_v(sh) * <n>(sh)
        I1, _ = integrate.quad(lambda u: (beta * w_vac_state(u * sh_t, mu_rel, T)["var_n"] * Omega_L_W * (sh_t * GPA_TO_EV_A3)) / w_vac_state(u * sh_t, mu_rel, T)["mean_n"], 0, 1, epsabs=1e-13, epsrel=1e-13)
        I2, _ = integrate.quad(lambda u: (beta * w_vac_state(u * sh_t, mu_rel, T)["cov_dB"] * (sh_t * GPA_TO_EV_A3)) / w_vac_state(u * sh_t, mu_rel, T)["mean_n"], 0, 1, epsabs=1e-13, epsrel=1e-13)
        I3 = beta * Omega_v_form * (sh_t * GPA_TO_EV_A3)
        ln_CT_exact = math.log(s1["mean_n"] / s0["mean_n"]) + I3
        assert abs((I1 + I2 + I3) - ln_CT_exact) < 1e-13
        cancel_pct = 100.0 * (-dII) / dI
        overest = dn_const / dn_exact
        # Stress-rate detrapping coefficient chi_sigma = d<n>/dsigma_h |_{lambda_L} at 0 GPa
        chi_sig0 = beta * s0["cov_dB"] * GPA_TO_EV_A3
        print(f"    T={T:.0f}K, xL(0)={xL0:.0e}: <n>: {s0['mean_n']:.4f}->{s1['mean_n']:.4f} (const-Eb: {s1_c['mean_n']:.4f}), "
              f"dn={dn_exact:+.4f} = dI({dI:+.4f}) + dII({dII:+.4f}) [cancel={cancel_pct:.1f}%, const-Eb overest={overest:.2f}x, resid={resid:.1e}]")
        print(f"      Var(n): {s0['var_n']:.4f}->{s1['var_n']:.4f} (const-Eb: {s1_c['var_n']:.4f}); "
              f"ln(CT/CT0)={ln_CT_exact:.3f} = I1({I1:+.4f}) + I2({I2:+.4f}) + I3({I3:+.4f}, rho_v boost={math.exp(I3):.1f}x); chi_sig(0)={chi_sig0:+.4f} GPa^-1")

    # Sensitivity check at T=600 K: W_5=6, ZPE binding energies, Omega_L=0.18 Om0
    beta600 = 1.0 / (KB_EV_K * 600.0)
    mu600 = math.log((1e-6 / 6.0) / (1.0 - 1e-6 / 6.0)) / beta600
    s0_sym, s1_sym = w_vac_state(0.0, mu600, 600.0, W_deg=W_deg_sym), w_vac_state(5.0, mu600, 600.0, W_deg=W_deg_sym)
    s1_sym_c = w_vac_state(5.0, mu600, 600.0, W_deg=W_deg_sym, const_Eb=True)
    s0_zpe, s1_zpe = w_vac_state(0.0, mu600, 600.0, Eb0=Eb_W_zpe), w_vac_state(5.0, mu600, 600.0, Eb0=Eb_W_zpe)
    s1_zpe_c = w_vac_state(5.0, mu600, 600.0, Eb0=Eb_W_zpe, const_Eb=True)
    s0_18, s1_18 = w_vac_state(0.0, mu600, 600.0, Om_L=Omega_L_W25), w_vac_state(5.0, mu600, 600.0, Om_L=Omega_L_W25)
    s1_18_c = w_vac_state(5.0, mu600, 600.0, Om_L=Omega_L_W25, const_Eb=True)
    print(f"  Sensitivity at T=600K (0->5 GPa, overestimation factor of const-Eb):")
    print(f"    Base (W5=3, static, 0.15Om0): 3.03x | W5=6: {(s1_sym_c['mean_n']-s0_sym['mean_n'])/(s1_sym['mean_n']-s0_sym['mean_n']):.2f}x "
          f"| ZPE: {(s1_zpe_c['mean_n']-s0_zpe['mean_n'])/(s1_zpe['mean_n']-s0_zpe['mean_n']):.2f}x "
          f"| Om_L=0.18Om0: {(s1_18_c['mean_n']-s0_18['mean_n'])/(s1_18['mean_n']-s0_18['mean_n']):.2f}x")

    # Closed-system W monovacancy detrapping & effective diffusivity (T=300K, 600K)
    print("  Closed-system (fixed C_tot) W monovacancy detrapping (rho_v=1e-4):")
    rho_v = 1.0e-4
    for T, C_tot in [(300.0, 5.1e-4), (300.0, 5.5e-4), (600.0, 5.5e-4)]:
        def solve_closed(sh, const_Eb=False):
            f = lambda mu: w_vac_state(sh, mu, T, const_Eb=const_Eb)["x_L"] + rho_v * w_vac_state(sh, mu, T, const_Eb=const_Eb)["mean_n"] - C_tot
            mu = optimize.brentq(f, -2.5, 0.5, xtol=1e-14)
            return w_vac_state(sh, mu, T, const_Eb=const_Eb)
        c0 = solve_closed(0.0)
        c5 = solve_closed(5.0)
        c10 = solve_closed(10.0)
        c5_const = solve_closed(5.0, const_Eb=True)
        # Verify exact cancellation of Term I in closed system when const_Eb=True
        assert abs(c5_const["x_L"] - c0["x_L"]) < 1e-12
        assert abs(c5_const["mean_n"] - c0["mean_n"]) < 1e-12
        Dtil0 = 1.0 / (1.0 + rho_v * c0["var_n"] / c0["x_L"])
        Dtil5 = 1.0 / (1.0 + rho_v * c5["var_n"] / c5["x_L"])
        Dtil10 = 1.0 / (1.0 + rho_v * c10["var_n"] / c10["x_L"])
        print(f"    T={T:.0f}K, C_tot/rho_v={C_tot/rho_v:.1f}: xL(0)={c0['x_L']:.3e} -> 5GPa:{c5['x_L']:.3e} ({c5['x_L']/c0['x_L']:.2f}x) -> 10GPa:{c10['x_L']:.3e} ({c10['x_L']/c0['x_L']:.2f}x) | "
              f"Dtilde/D0: {Dtil0:.3f} -> {Dtil5:.3f} ({Dtil5/Dtil0:.2f}x) -> {Dtil10:.3f} ({Dtil10/Dtil0:.2f}x)")

    # =========================================================================
    # PART 3: BCC alpha-Fe ANISOTROPIC LOADING PATHS, SNOEK & DIAELASTIC SHIFT
    # Sources: Lucas et al. 2026 (2606.26782), Clouet et al. 2018 (1802.04062)
    # =========================================================================
    print("\n[PART 3] BCC alpha-Fe Anisotropic Loading Paths, Snoek Lifting & Diaelasticity")
    a0_Fe = 2.83  # A
    Omega0_Fe = a0_Fe**3 / 2.0
    b_Fe = a0_Fe * math.sqrt(3.0) / 2.0
    B_Fe_GPa = (C11_Fe_GPa + 2.0 * C12_Fe_GPa) / 3.0
    B_Fe = B_Fe_GPa * GPA_TO_EV_A3
    Om1, Om2 = Om_variants["z"][0], Om_variants["z"][2]
    Om_iso_Fe = 2.0 * Om1 + Om2
    dOm_tet = Om1 - Om2
    print(f"  Fe (2606.26782): Om1={Om1:.4f}, Om2={Om2:.4f}, Om_iso={Om_iso_Fe:.4f} A^3 ({Om_iso_Fe/Omega0_Fe:.3f} Om0), dOm={dOm_tet:.4f} A^3")

    def loading_stress(path, mag_GPa):
        s = mag_GPa * GPA_TO_EV_A3
        if path == "Hydrostatic":        return np.array([s, s, s, 0, 0, 0])
        if path == "Uniaxial [100]":     return np.array([s, 0, 0, 0, 0, 0])
        if path == "Uniaxial [110]":     return np.array([s/2, s/2, 0, 0, 0, s/2])
        if path == "Uniaxial [111]":     return np.array([s/3, s/3, s/3, s/3, s/3, s/3])
        if path == "Pure shear (110)":   return np.array([s, -s, 0, 0, 0, 0])
        if path == "Pure shear (100)":   return np.array([0, 0, 0, 0, 0, s])
        if path == "Crack-tip [100]":    return np.array([3.0/3.25*s, 4.5/3.25*s, 2.25/3.25*s, 0, 0, 0])
        raise ValueError(path)

    def bulk_H_fe(sig_v, T):
        beta = 1.0 / (KB_EV_K * T)
        sh = np.sum(sig_v[:3]) / 3.0
        dG_iso = -sh * Om_iso_Fe
        dG_dia = -0.5 * sig_v @ A_voigt @ sig_v
        u_dev = np.array([-sig_v @ Om_variants[k] for k in ("x", "y", "z")]) - dG_iso
        u_min = np.min(u_dev)
        dG_snoek = u_min - (1.0 / beta) * math.log(np.mean(np.exp(-beta * (u_dev - u_min))))
        assert dG_snoek <= 1e-15, f"Jensen inequality violated: {dG_snoek}"
        w = np.exp(-beta * (u_dev - u_min))
        p_nu = w / np.sum(w)
        return dict(dG_iso=dG_iso, dG_snoek=dG_snoek, dG_dia=dG_dia, dG_eff=dG_iso + dG_snoek + dG_dia,
                    split=float(np.max(u_dev) - np.min(u_dev)), p_nu=p_nu)

    paths = ["Hydrostatic", "Uniaxial [100]", "Uniaxial [110]", "Uniaxial [111]",
             "Pure shear (110)", "Pure shear (100)", "Crack-tip [100]"]
    print("  7 Loading paths at T=300K, magnitude=5.0 GPa (energies in meV):")
    res_5 = {}
    for p in paths:
        sv = loading_stress(p, 5.0)
        r = bulk_H_fe(sv, 300.0)
        res_5[p] = r
        sh_GPa = (np.sum(sv[:3]) / 3.0) / GPA_TO_EV_A3
        px, py, pz = r["p_nu"]
        print(f"    {p:<18}: s_h={sh_GPa:4.2f} GPa | dG_iso={r['dG_iso']*1e3:+8.3f}, dG_Snoek={r['dG_snoek']*1e3:+7.3f}, "
              f"dG_dia={r['dG_dia']*1e3:+7.3f}, dG_eff={r['dG_eff']*1e3:+8.3f} | split={r['split']*1e3:5.2f} | p=({px:.2f},{py:.2f},{pz:.2f})")

    diff_111_100 = (res_5["Uniaxial [111]"]["dG_eff"] - res_5["Uniaxial [100]"]["dG_eff"]) * 1e3
    print(f"  Anisotropic [111]-[100] shift at equal s_h=1.67 GPa (5 GPa uniaxial): +{diff_111_100:.3f} meV")
    assert abs(diff_111_100 - 4.176) < 0.01

    # Sensitivity check with DFT Fe elastic constants from 2606.26782 Tab 1 (C11=299, C12=153, C44=103 GPa)
    C_dft = np.array([
        [299, 153, 153, 0, 0, 0],
        [153, 299, 153, 0, 0, 0],
        [153, 153, 299, 0, 0, 0],
        [0, 0, 0, 103, 0, 0],
        [0, 0, 0, 0, 103, 0],
        [0, 0, 0, 0, 0, 103],
    ], dtype=float) * GPA_TO_EV_A3
    S_dft = np.linalg.inv(C_dft)
    A_dft = S_dft @ alpha_voigt @ S_dft
    Om_dft_z = S_dft @ P_variants["z"]
    dG_shear100_dft = -0.5 * loading_stress("Pure shear (100)", 5.0) @ A_dft @ loading_stress("Pure shear (100)", 5.0)
    print(f"  DFT elastic-constant sensitivity (299/153/103 GPa): Om_iso={2*Om_dft_z[0]+Om_dft_z[2]:.4f} A^3, pure-shear(100)@5GPa={dG_shear100_dft*1e3:+.3f} meV")

    # Pure shear (110)[1-10] exact temperature crossover T_x = (p1-p2)^2 / [3 kB (a12 - a11)]
    Tx_shear = (p1 - p2) ** 2 / (3.0 * KB_EV_K * (a12 - a11))
    # Verify numerically at small stress tau = 0.1 GPa
    sv_small = loading_stress("Pure shear (110)", 0.1)
    r_below = bulk_H_fe(sv_small, Tx_shear - 5.0)
    r_above = bulk_H_fe(sv_small, Tx_shear + 5.0)
    assert r_below["dG_eff"] < 0.0 and r_above["dG_eff"] > 0.0
    print(f"  Exact pure-shear (110)[1-10] Snoek/diaelastic crossover T_x = {Tx_shear:.2f} K "
          f"(net@Tx-5K={r_below['dG_eff']*1e6:+.3f} ueV, net@Tx+5K={r_above['dG_eff']*1e6:+.3f} ueV)")
    assert abs(Tx_shear - 352.33) < 0.05

    # Exact cubic uniaxial-strain hydrostatic-to-normal stress ratio for Sigma5(310) and Sigma3(112) GBs (2403.04741)
    H_aniso = C11_Fe_GPa - C12_Fe_GPa - 2.0 * C44_Fe_GPa  # -43 GPa
    n_s5 = np.array([3.0, 1.0, 0.0]) / math.sqrt(10.0)
    n_s3 = np.array([1.0, 1.0, 2.0]) / math.sqrt(6.0)
    def M_long(n):
        return C11_Fe_GPa - 2.0 * H_aniso * (n[0]**2*n[1]**2 + n[1]**2*n[2]**2 + n[2]**2*n[0]**2)
    ratio_s5 = B_Fe_GPa / M_long(n_s5)
    ratio_s3 = B_Fe_GPa / M_long(n_s3)
    print(f"  Uniaxial-strain s_h/s_nn in cubic Fe: Sigma5(310)={ratio_s5:.4f}, Sigma3(112)={ratio_s3:.4f} (iso nu=0.3: {(1+0.3)/(3*(1-0.3)):.4f})")
    assert abs(ratio_s5 - 0.6475) < 1e-3 and abs(ratio_s3 - 0.6194) < 1e-3

    # =========================================================================
    # PART 4: BCC alpha-Fe DISLOCATION TRAPS — COTTRELL CROSS-COUPLING & EC<->HC TRANSITION
    # Sources: Lucas et al. 2026 (2606.26782 Tabs 1-3), Clouet et al. 2018 (1802.04062)
    # =========================================================================
    print("\n[PART 4] BCC alpha-Fe Dislocations: Cottrell Diaelastic Coupling & EC<->HC Transition")
    nu_Fe = 0.30
    alpha_h = a11 + 2.0 * a12  # +26.62 eV
    for r_b in [1.5, 2.0, 3.0, 5.0]:
        r = r_b * b_Fe
        eps_kk = b_Fe * (1.0 - 2.0 * nu_Fe) / (2.0 * math.pi * (1.0 - nu_Fe) * r)
        eps_d_v = np.array([eps_kk/3, eps_kk/3, eps_kk/3, 0, 0, 0])
        sig_3 = loading_stress("Hydrostatic", 3.0)
        Eb0 = P_variants["z"] @ eps_d_v + 0.5 * eps_d_v @ alpha_voigt @ eps_d_v
        dEb_cross = eps_d_v @ alpha_voigt @ S_voigt @ sig_3
        dEb_closed = eps_kk * alpha_h * (3.0 * GPA_TO_EV_A3) / (3.0 * B_Fe)
        assert abs(dEb_cross - dEb_closed) < 1e-15
        print(f"  Edge dislo r={r_b:.1f}b (eps_kk={eps_kk:.4f}): Eb_Cott(0)={Eb0*1e3:.2f} meV, cross@3GPa={dEb_cross*1e3:+.3f} meV ({100*dEb_cross/Eb0:+.2f}%)")

    for r_b in [1.5, 2.0, 3.0]:
        r = r_b * b_Fe
        gam = b_Fe / (2.0 * math.pi * r)
        dEb_05 = gam * a44 * (0.5 * GPA_TO_EV_A3 / C44_Fe)
        dEb_10 = gam * a44 * (1.0 * GPA_TO_EV_A3 / C44_Fe)
        print(f"  Screw dislo r={r_b:.1f}b (gam={gam:.4f}): anti-sym shear coupling = +/-{abs(dEb_05)*1e3:.3f} meV (@0.5GPa), +/-{abs(dEb_10)*1e3:.3f} meV (@1.0GPa)")

    # Screw core steric-excluded (0 or 1 H/b in central core triangle) EC <-> HC transition (2606.26782 Tabs 1-3)
    dE_HC_EC = 0.040  # eV/b (DFT & NNIP, Table 1)
    T_sc = 300.0
    beta_sc = 1.0 / (KB_EV_K * T_sc)
    for label, E_H0, E_E1 in [("Itakura DFT (Tab 2-3)", 0.286, 0.193), ("Zheng/Itakura DFT", 0.300, 0.193)]:
        lam_crit = (1.0 - math.exp(-beta_sc * dE_HC_EC)) / (
            math.exp(beta_sc * (E_H0 - dE_HC_EC)) - 3.0 * math.exp(beta_sc * E_E1)
        )
        x_crit_appm = 6.0 * lam_crit * 1e6
        th_EC_c = (3.0 * lam_crit * math.exp(beta_sc * E_E1)) / (1.0 + 3.0 * lam_crit * math.exp(beta_sc * E_E1))
        th_HC_c = (lam_crit * math.exp(beta_sc * E_H0)) / (1.0 + lam_crit * math.exp(beta_sc * E_H0))
        print(f"  Screw EC<->HC ({label}): x_L^crit(300K) = {x_crit_appm:.1f} appm ({x_crit_appm/55.4:.2f} wt ppm), "
              f"occupancy jump at transition: {th_EC_c:.3f} -> {th_HC_c:.3f} H/b (+{th_HC_c-th_EC_c:.3f} H/b)")
        assert th_HC_c > th_EC_c

    # =========================================================================
    # PART 5: VALIDATED CONTINUUM HEDE MODEL PROPAGATION (AISI 4135 STEEL)
    # Source: Isfandbod & Martinez-Paneda 2021 (arXiv:2108.00856 Table 1, Sec 2.3 & 4)
    # =========================================================================
    print("\n[PART 5] Continuum HEDE Model Propagation (AISI 4135 Steel, arXiv:2108.00856)")
    T_hede = 293.0
    RT_J = R_GAS * T_hede
    V_H = 2.0e-6          # m^3/mol (Omega_L = 3.321 A^3/at)
    N_L = 8.46e28         # Fe atoms / m^3
    beta_L = 6.0          # T-sites / Fe atom
    rho_Fe = 7870.0       # kg/m^3
    M_H = 1.008e-3        # kg/mol
    sigma_Y = 1235.0e6    # Pa
    WB_gb = 24700.0       # J/mol (0.2560 eV)
    WB_d  = 35200.0       # J/mol (0.3648 eV)
    NT_gb = 5.06e25       # sites/m^3
    NT_d  = 5.06e25       # sites/m^3
    chi_hede = 0.89       # atomistic HEDE degradation slope (Eq. 29)
    wtppm_to_m3 = 1e-6 * rho_Fe / M_H * N_A

    sigma_H_ct = 4.5e9    # Pa (3.64 * sigma_Y)
    sh_dimless = sigma_H_ct * V_H / RT_J
    C0_ppm = 0.1
    theta_L0 = (C0_ppm * wtppm_to_m3) / (beta_L * N_L)
    print(f"  Crack tip s_H=4.5 GPa ({sigma_H_ct/sigma_Y:.2f} s_Y), T=293K: s_H*V_H/RT = {sh_dimless:.4f} (bulk boost = {math.exp(sh_dimless):.2f}x)")

    print(f"  Open system (fixed mu_H, C0={C0_ppm} wt ppm):")
    hede_open = {}
    for eta in [-0.25, 0.0, 0.25, 0.50, 1.00, 1.25]:
        lam_gb_ct = theta_L0 * math.exp((WB_gb + eta * sigma_H_ct * V_H) / RT_J)
        th_ct = lam_gb_ct / (1.0 + lam_gb_ct)
        Gc_rat = 1.0 - chi_hede * th_ct
        KIc_rat = math.sqrt(Gc_rat)
        dEb_meV = (eta - 1.0) * sigma_H_ct * V_H * 1e-3 * KJMOL_TO_EV * 1000.0
        c0_crit_ratio = math.exp((1.0 - eta) * sh_dimless)
        hede_open[eta] = dict(th_ct=th_ct, Gc_rat=Gc_rat, KIc_rat=KIc_rat, dEb_meV=dEb_meV, c0_crit_ratio=c0_crit_ratio)
        print(f"    eta_gb={eta:+5.2f}: dEb={dEb_meV:+7.2f} meV, th_gb={th_ct:.4f}, Gc/Gc0={Gc_rat:.4f} (drop {(1-Gc_rat)*100:5.2f}%), "
              f"KIc/KIc0={KIc_rat:.4f}, C0_crit/C0_crit(1)={c0_crit_ratio:6.2f}x")
    # Verify exact analytical ratio of critical C0 for Gc/Gc0 = 0.50
    th_50 = 0.5 / chi_hede
    C0_crit_1 = (th_50 / (1.0 - th_50)) * math.exp(-(WB_gb + 1.0 * sigma_H_ct * V_H) / RT_J) * (beta_L * N_L / wtppm_to_m3)
    C0_crit_025 = (th_50 / (1.0 - th_50)) * math.exp(-(WB_gb + 0.25 * sigma_H_ct * V_H) / RT_J) * (beta_L * N_L / wtppm_to_m3)
    assert abs(C0_crit_025 / C0_crit_1 - hede_open[0.25]["c0_crit_ratio"]) < 1e-12
    drop_ratio_025 = (1.0 - hede_open[1.0]["Gc_rat"]) / (1.0 - hede_open[0.25]["Gc_rat"])
    print(f"  Damage overestimate of const-Eb (eta=1) vs open trap (eta=0.25): {drop_ratio_025:.2f}x; C0_crit(eta=1)={C0_crit_1:.4f} ppm -> C0_crit(eta=0.25)={C0_crit_025:.3f} ppm")
    assert abs(drop_ratio_025 - 8.71) < 0.05

    # Closed system (fixed C_tot, AISI 4135 GB + Dislocation ONLY from 2108.00856 Table 1)
    def eq_steel(sh_Pa, u, eta_gb, eta_d):
        lam_L = math.exp(u + sh_Pa * V_H / RT_J)
        lam_gb = math.exp(u + (WB_gb + eta_gb * sh_Pa * V_H) / RT_J)
        lam_d = math.exp(u + (WB_d + eta_d * sh_Pa * V_H) / RT_J)
        return lam_L / (1.0 + lam_L), lam_gb / (1.0 + lam_gb), lam_d / (1.0 + lam_d)

    print("  Closed system (pre-charged fast loading at fixed C_tot, s_H=0 -> 4.5 GPa, 2108.00856 Tab 1 traps):")
    for C_L0_ppm in [0.1, 0.5]:
        thL0 = (C_L0_ppm * wtppm_to_m3) / (beta_L * N_L)
        u0 = math.log(thL0 / (1.0 - thL0))
        _, thgb0, thd0 = eq_steel(0.0, u0, 1.0, 1.0)
        C_tot = beta_L * N_L * thL0 + NT_gb * thgb0 + NT_d * thd0
        Gc0 = 1.0 - chi_hede * thgb0
        print(f"    Pre-charge C_L(0)={C_L0_ppm} ppm (C_tot={C_tot/wtppm_to_m3:.2f} ppm, th_gb0={thgb0:.4f}, th_d0={thd0:.4f}, Gc/Gc0={Gc0:.4f}):")
        for tag, egb, ed in [
            ("const-Eb (1.0, 1.0)", 1.0, 1.0),
            ("open GB (0.25, 1.0)", 0.25, 1.0),
            ("Sigma5-like (0.0, 1.0)", 0.0, 1.0),
            ("close GB vs open trap (1.25, 0.25)", 1.25, 0.25),
        ]:
            u_sol = optimize.brentq(
                lambda u: beta_L * N_L * eq_steel(4.5e9, u, egb, ed)[0]
                          + NT_gb * eq_steel(4.5e9, u, egb, ed)[1]
                          + NT_d * eq_steel(4.5e9, u, egb, ed)[2] - C_tot,
                -50.0, 20.0, xtol=1e-14
            )
            tl, tgb, td = eq_steel(4.5e9, u_sol, egb, ed)
            Gc = 1.0 - chi_hede * tgb
            if egb == 1.0 and ed == 1.0:
                assert abs(tgb - thgb0) < 1e-13 and abs(Gc - Gc0) < 1e-13
            print(f"      {tag:<36}: th_gb={tgb:.4f}, th_d={td:.4f}, C_L={tl*beta_L*N_L/wtppm_to_m3:.3f} ppm, Gc/Gc0={Gc:.4f} (dGc={Gc-Gc0:+.4f})")

    # Verify exact two-trap crossover stress formula sigma_h^* = (W_B1 - W_B2) / [V_H * (eta2 - eta1)]
    # Example: AISI 4135 Trap 1 (35.2 kJ/mol, eta1=0.25) vs Trap 2 (24.7 kJ/mol, eta2=1.25)
    sigma_cross_GPa = (WB_d - WB_gb) / (V_H * (1.25 - 0.25)) * 1e-9
    # Check that at sigma_cross_GPa, the two traps have identical effective binding free energies and equal occupancy!
    Eb1_at_x = WB_d + (0.25 - 1.0) * sigma_cross_GPa * 1e9 * V_H
    Eb2_at_x = WB_gb + (1.25 - 1.0) * sigma_cross_GPa * 1e9 * V_H
    assert abs(Eb1_at_x - Eb2_at_x) < 1e-10
    print(f"  Exact two-trap crossover stress (35.2 kJ/mol @ eta=0.25 vs 24.7 kJ/mol @ eta=1.25): sigma_h^* = {sigma_cross_GPa:.2f} GPa (Eb1=Eb2={Eb1_at_x/1e3:.3f} kJ/mol)")

    print("\nALL ASSERTIONS PASSED SUCCESSFULLY.")


if __name__ == "__main__":
    main()
