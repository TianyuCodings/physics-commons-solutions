#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-002021:
Microscopic pathway for X-ray quenching of the 229Th isomer in CaF2.

Uses Python 3 stdlib, numpy, and scipy ONLY (no network calls).
Reproduces every quantitative bound, theorem check, kinetic fit, AIC/BIC comparison,
flux-scaling test, and falsifiable prediction reported in SOLUTION.md, and asserts
all key claims.
"""

import math
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, curve_fit, minimize
from scipy.stats import chi2 as chi2_dist


def loglog_interp(E, E1, y1, E2, y2):
    return y1 * (E / E1) ** (np.log(y2 / y1) / np.log(E2 / E1))


def main():
    print("=" * 78)
    print("PC-002021 VERIFICATION SUITE")
    print("=" * 78)

    # Physical constants (CODATA 2018)
    kB = 8.617333262e-5        # eV / K
    e_J = 1.602176634e-19      # J / eV
    N_A = 6.02214076e23        # mol^-1
    m_e_keV = 510.99895        # keV / c^2
    u_keV = 931494.10242       # keV / c^2 per atomic mass unit
    M_F_keV = 18.998403163 * u_keV  # 19F nuclear rest energy in keV

    # CaF2 crystal properties
    rho_CaF2 = 3.18            # g / cm^3
    M_Ca = 40.078              # g / mol
    M_F = 18.9984              # g / mol
    M_CaF2 = M_Ca + 2.0 * M_F  # 78.0748 g / mol
    w_Ca = M_Ca / M_CaF2
    w_F = (2.0 * M_F) / M_CaF2
    n_Ca = rho_CaF2 * N_A / M_CaF2     # 2.453e22 cm^-3
    n_F = 2.0 * n_Ca                   # 4.906e22 cm^-3
    Z_CaF2 = 20 + 2 * 9                # 38 electrons per formula unit
    Z_Th = 90
    eps_s_CaF2 = 6.81          # static dielectric constant of CaF2
    e2_4pieps0 = 1.4399645     # eV * nm

    # 229Th isomer parameters (Hiraki 2024; Zhang 2024; Guan 2026)
    E_X_eV = 29189.89          # eV (Hiraki 2024 Sec. 3: 29189.89 +/- 0.07 eV)
    E_X_MeV = E_X_eV * 1e-6
    E_iso_eV = 8.355734        # eV (Schaden 2025 / Zhang 2024)
    tau0_JILA = 641.0          # s (Zhang 2024; adopted by Guan 2026)
    W0_JILA = 1.0 / tau0_JILA  # 1.56006e-3 s^-1
    T12_Hiraki = 447.0         # s (Hiraki 2024 Eq. 3: 447 +/- 16 +/- 20 s)
    W0_Hiraki = np.log(2.0) / T12_Hiraki

    # =========================================================================
    # SECTION 1: NIST X-RAY ATTENUATION & ENERGY ABSORPTION AT 29.1899 keV
    # =========================================================================
    # Verbatim NIST SRD 126 (Hubbell & Seltzer) tabular values:
    # Z=90 (Th): L1+ at 2.04721E-02 MeV: mu/rho=1.018E+02, mu_en/rho=7.259E+01 cm^2/g
    #            at 3.00000E-02 MeV:     mu/rho=3.892E+01, mu_en/rho=3.032E+01 cm^2/g
    # Z=20 (Ca): at 2.00000E-02 MeV:     mu/rho=1.306E+01, mu_en/rho=1.220E+01 cm^2/g
    #            at 3.00000E-02 MeV:     mu/rho=4.080E+00, mu_en/rho=3.665E+00 cm^2/g
    # Z=09 (F):  at 2.00000E-02 MeV:     mu/rho=1.133E+00, mu_en/rho=8.796E-01 cm^2/g
    #            at 3.00000E-02 MeV:     mu/rho=4.487E-01, mu_en/rho=2.451E-01 cm^2/g
    mu_Th = loglog_interp(E_X_MeV, 0.0204721, 101.8, 0.030, 38.92)
    mu_en_Th = loglog_interp(E_X_MeV, 0.0204721, 72.59, 0.030, 30.32)
    mu_Ca = loglog_interp(E_X_MeV, 0.020, 13.06, 0.030, 4.080)
    mu_en_Ca = loglog_interp(E_X_MeV, 0.020, 12.20, 0.030, 3.665)
    mu_F = loglog_interp(E_X_MeV, 0.020, 1.133, 0.030, 0.4487)
    mu_en_F = loglog_interp(E_X_MeV, 0.020, 0.8796, 0.030, 0.2451)

    mu_CaF2 = w_Ca * mu_Ca + w_F * mu_F
    mu_en_CaF2 = w_Ca * mu_en_Ca + w_F * mu_en_F
    n_Th_nom = 4.0e18  # cm^-3 (Basso in Hiraki 2024; X2 in Guan 2026)
    rho_Th = n_Th_nom * 229.0 / N_A

    mu_lin_tot = mu_CaF2 * rho_CaF2 + mu_Th * rho_Th
    mu_lin_en = mu_en_CaF2 * rho_CaF2 + mu_en_Th * rho_Th
    l_X_tot_mm = 10.0 / mu_lin_tot
    l_X_en_mm = 10.0 / mu_lin_en

    frac_en_Ca = (w_Ca * mu_en_Ca * rho_CaF2) / mu_lin_en
    frac_en_F = (w_F * mu_en_F * rho_CaF2) / mu_lin_en
    frac_en_Th = (mu_en_Th * rho_Th) / mu_lin_en
    sigma_Th_tot = mu_Th * 229.0 / N_A  # cm^2

    print("\n[1] NIST X-RAY CROSS SECTIONS AT E_X = 29.1899 keV")
    print(f"    Th: mu/rho = {mu_Th:.3f}, mu_en/rho = {mu_en_Th:.3f} cm^2/g, sigma_tot = {sigma_Th_tot:.3e} cm^2 ({sigma_Th_tot*1e24:.0f} b)")
    print(f"    Ca: mu/rho = {mu_Ca:.3f}, mu_en/rho = {mu_en_Ca:.3f} cm^2/g")
    print(f"    F : mu/rho = {mu_F:.3f}, mu_en/rho = {mu_en_F:.3f} cm^2/g")
    print(f"    Doped CaF2 (n_Th=4e18 cm^-3): l_tot = {l_X_tot_mm:.3f} mm, l_en = {l_X_en_mm:.3f} mm (published l_X = 1.34 mm)")
    print(f"    Energy absorption split: Ca = {frac_en_Ca:.4%}, F = {frac_en_F:.4%}, Th = {frac_en_Th:.4%}")

    assert 1.20 < l_X_tot_mm < 1.35 and 1.35 < l_X_en_mm < 1.50
    assert frac_en_Ca > 0.92 and frac_en_Th < 0.01

    # =========================================================================
    # SECTION 2: PROMPT X-RAY CASCADE UPPER BOUNDS & BULK CARRIER BUDGET
    # =========================================================================
    # Elastic knock-on kinematic maximum energy transfer from 25.15 keV Ca K-shell photoelectron to 19F:
    E_pe_keV = 29.19 - 4.038  # Ca K-edge = 4.038 keV -> 25.15 keV photoelectron
    T_max_F_eV = 1e3 * (2.0 * E_pe_keV * (E_pe_keV + 2.0 * m_e_keV)) / M_F_keV

    print("\n[2] PROMPT CASCADE BOUNDS & BULK CARRIER BUDGET (W_eh = 30 eV [25..36 eV])")
    print(f"    Max elastic knock-on transfer (25.15 keV e^- -> 19F): T_max = {T_max_F_eV:.2f} eV (< E_d ~ 10-20 eV)")
    assert T_max_F_eV < 3.5

    # Experimental cases: (label, flux [s^-1], spot area [cm^2], L [cm], n_Th [cm^-3], W_q^obs [s^-1])
    cases = [
        ("Hiraki 2024 Basso (f=18.6e10)", 18.6e10, 0.10 * 0.05, 0.08, 4.0e18, np.log(2) / 39.2 - W0_Hiraki),
        ("Hiraki 2024 Basso (f=95e10)",   95.0e10, 0.10 * 0.05, 0.08, 4.0e18, 49.5 * W0_Hiraki),
        ("Guan 2026 X2 36C (Tab. III)",   16.7e10, 0.12 * 0.08, 0.12, 4.0e18, 1.0 / 54.2 - W0_JILA),
        ("Guan 2026 X2 36C (Fig. 2a)",    16.7e10, 0.12 * 0.08, 0.12, 4.0e18, 1.0 / 98.0 - W0_JILA),
        ("Guan 2026 X2 -164C (Tab. III)", 16.7e10, 0.12 * 0.08, 0.12, 4.0e18, 1.0 / 318.1 - W0_JILA),
    ]

    eta_effs = {}
    for label, flux, area, L_cm, nTh, Wq_obs in cases:
        Phi0 = flux / area
        Phi_avg = Phi0 * (1.0 / (mu_lin_tot * L_cm)) * (1.0 - np.exp(-mu_lin_tot * L_cm))
        # Volumetric energy absorption rate (eV / cm^3 / s):
        dEdt = Phi_avg * mu_lin_en * E_X_eV
        # Hard model-independent (P_q <= 1) upper bounds on prompt channels:
        W_P1 = Phi_avg * sigma_Th_tot                    # Direct on-site Th core photoionization
        G_eh_30 = dEdt / 30.0                            # Central W_eh = 30 eV (~2.5 Eg)
        G_eh_25 = dEdt / 25.0
        G_eh_36 = dEdt / 36.0
        W_P2 = (G_eh_30 / n_Ca) * (Z_Th / Z_CaF2)        # Prompt cascade direct hit on Th ion
        W_P3 = 8.0 * G_eh_30 / n_F                       # Prompt F-vacancy in 1st coordination shell (8 F)
        W_bud_30 = G_eh_30 / nTh
        W_bud_25 = G_eh_25 / nTh
        W_bud_36 = G_eh_36 / nTh
        eta_30 = Wq_obs / W_bud_30
        eta_25 = Wq_obs / W_bud_25
        eta_36 = Wq_obs / W_bud_36
        eta_effs[label] = (eta_30, eta_25, eta_36, W_P1 / Wq_obs, W_P2 / Wq_obs, W_P3 / Wq_obs)

        print(f"    {label}:")
        print(f"      Phi_avg={Phi_avg:.3e} cm^-2 s^-1, P_abs={dEdt*e_J:.3f} W/cm^3, G_eh(30eV)={G_eh_30:.3e} cm^-3 s^-1")
        print(f"      W_q^obs = {Wq_obs:.4e} s^-1 | G_eh/n_Th = {W_bud_30:.4e} [{W_bud_36:.4e}..{W_bud_25:.4e}] s^-1")
        print(f"      P1 (direct Th PI) <= {W_P1:.3e} ({W_P1/Wq_obs:.2e} of obs)")
        print(f"      P2 (prompt hit)   <= {W_P2:.3e} ({W_P2/Wq_obs:.2e} of obs)")
        print(f"      P3 (prompt V_F)   <= {W_P3:.3e} ({W_P3/Wq_obs:.2e} of obs)")
        print(f"      eta_eff = W_q^obs/(G_eh/n_Th) = {eta_30:.3f} [{eta_25:.3f}..{eta_36:.3f}]")

    # Channel P4: Self-photoquenching by internal 280 nm STE scintillation photons (Hiraki 2024 Basso)
    # Absorbed power in illuminated crystal volume (0.5 mm^2 x 0.8 mm = 4e-4 cm^3):
    V_Basso = 0.10 * 0.05 * 0.08  # 4.0e-4 cm^3
    Phi0_H = 18.6e10 / (0.10 * 0.05)
    Phi_avg_H = Phi0_H * (1.0 / (mu_lin_tot * 0.08)) * (1.0 - np.exp(-mu_lin_tot * 0.08))
    P_abs_W = Phi_avg_H * mu_lin_en * E_X_eV * e_J * V_Basso  # W
    # Pure CaF2 RT scintillation yield ~ 13,000 ph/MeV at 4.4 eV -> power conversion ~ 5.72%
    eta_scint = 13000.0 * 4.4 / 1.0e6
    P_STE_W = P_abs_W * eta_scint
    # Compare with Schaden 2025 (2412.12339): 20 mW of 280 nm laser in 0.5 mm diameter spot (A = 1.96e-3 cm^2)
    # gives I_laser = 10.2 W/cm^2 and 3x reduction in tau (W_q = 2 / 618 = 3.24e-3 s^-1):
    I_laser_Sch = 0.020 / (np.pi * (0.025) ** 2)  # W/cm^2
    Wq_laser_Sch = 2.0 / 618.0
    # Internal STE intensity in a 1 mm cube (effective radiating surface ~ 6 * 0.01 cm^2, or 4*pi*R^2 with R=0.05 cm -> 0.0314 cm^2):
    I_STE_int = P_STE_W / (4.0 * np.pi * (0.05) ** 2)
    W_P4 = Wq_laser_Sch * (I_STE_int / I_laser_Sch)
    # Channel P5: Transient STE-mediated IC (tau_STE ~ 1 us at RT, Gamma_IC ~ 1e3 s^-1):
    P_IC_STE = 1.0e3 * 1.0e-6
    W_P5 = P_IC_STE * (Phi_avg_H * mu_lin_en * E_X_eV / 30.0) / 4.0e18

    print(f"    P4 (internal 280 nm STE photons): P_abs={P_abs_W*1e3:.3f} mW, P_STE={P_STE_W*1e6:.1f} uW, "
          f"I_STE={I_STE_int*1e3:.3f} mW/cm^2 vs Schaden 280 nm {I_laser_Sch:.1f} W/cm^2 -> W_P4 = {W_P4:.2e} s^-1")
    print(f"    P5 (transient STE at Th, tau_STE=1 us, Gamma_IC=1e3 s^-1): W_P5 <= {W_P5:.2e} s^-1")

    # Assert ALL 5 prompt/non-carrier channels are < 0.25% of Hiraki 2024 W_q^obs:
    h_res = eta_effs["Hiraki 2024 Basso (f=18.6e10)"]
    Wq_H = np.log(2) / 39.2 - W0_Hiraki
    assert h_res[3] < 5e-5, "P1 must be < 5e-5 of observed"
    assert h_res[4] < 2e-3, "P2 must be < 2e-3 of observed"
    assert h_res[5] < 2.5e-3, "P3 must be < 2.5e-3 of observed"
    assert W_P4 / Wq_H < 1e-4, "P4 must be < 1e-4 of observed"
    assert W_P5 / Wq_H < 5e-3, "P5 must be < 5e-3 of observed"
    assert (h_res[3] + h_res[4] + h_res[5] + W_P4 / Wq_H) < 0.004, "Sum of P1-P4 < 0.4% even at unit prob"
    # Assert carrier budget eta_eff is O(0.3-0.9) at room temperature:
    assert 0.25 < h_res[0] < 0.45
    assert 0.70 < eta_effs["Guan 2026 X2 36C (Tab. III)"][0] < 1.15

    # =========================================================================
    # SECTION 3: ELECTRONIC STATES, IC RATE (M1+E2), AND SITE-SELECTIVE CAPTURE
    # =========================================================================
    # Onsager radius in CaF2 (eps_s = 6.81):
    r_O_309 = e2_4pieps0 / (eps_s_CaF2 * kB * 309.15)  # nm for Z=1
    r_O_109 = e2_4pieps0 / (eps_s_CaF2 * kB * 109.15)  # nm for Z=1
    d_ThTh = (4.0e18) ** (-1.0 / 3.0) * 1e7            # nm

    # Nalikowski 2025 (2410.00230 Table I) CASPT2 excitation energies (eV) relative to VBM (Eg = 11.8-12.1 eV):
    E_CT_sites = {
        "Double F-vac [ThF6Ca12]+22": 6.19,
        "Single F-vac [ThF7Ca12]+21": 8.07,
        "Ca-vac [ThF8Ca11]+18":       10.02,
        "Site 1 [ThF8Ca12]+20":       10.39,
        "Site 2 [ThF10Ca12]+18":      11.35,
    }
    E_R = 0.50  # eV (Morgan 2025 line 272)

    # Bilous 2018 (1802.08482 Table I) 5f atomic IC rates:
    Gamma_5f52 = 130.0 + 79.0   # 209 s^-1 (E2/M1 = 0.61)
    Gamma_5f72 = 65.0 + 61.0    # 126 s^-1 (E2/M1 = 0.94)
    # Morgan 2025 (2411.15641 Eq. 14) M1 solid-state IC coefficient: 1.2e4 * rho_5f (states/eV)
    # Including E2 enhancement (~1.61-1.94x from Bilous 2018):
    Gamma_Morgan_M1 = 1.2e4 * 0.1  # 1200 s^-1 at rho_5f = 0.1 states/eV
    Gamma_Morgan_tot = Gamma_Morgan_M1 * 1.7

    # Hiraki 2026 Science (2509.00041) site-dependent 405 nm LIQ on X2 (tau_0 = 630 s):
    # Table I X2 fractions: [34.8, 58.6, 3.6, 3.0]%
    # Fig. 3b inset quenched lifetimes: Site 1 ~ 105 s, Site 2 ~ 395 s, Site 3 ~ 165 s, Site 4 ~ 108 s
    p_X2 = np.array([0.348, 0.586, 0.036, 0.030])
    tau_q_sites = np.array([105.0, 395.0, 165.0, 108.0])
    Wq_sites = 1.0 / tau_q_sites - 1.0 / 630.0
    ratio_S1_S2 = Wq_sites[0] / Wq_sites[1]

    print("\n[3] ELECTRONIC STATES, IC ENERGETICS, AND SITE-SELECTIVE CAPTURE")
    print(f"    Mean Th-Th spacing (n_Th=4e18): d_Th-Th = {d_ThTh:.2f} nm")
    print(f"    Onsager radius (Z=1): r_O(309 K) = {r_O_309:.2f} nm (Z=+2 Site 1: {2*r_O_309:.2f} nm), r_O(109 K) = {r_O_109:.2f} nm")
    for k, ect in E_CT_sites.items():
        eb_lo, eb_hi = 11.8 - ect, 12.1 - ect
        vb_ic_open = (ect - E_R) <= E_iso_eV
        cb_ic_kin = (E_iso_eV - eb_hi, E_iso_eV - eb_lo)
        print(f"    {k:28s}: E_CT={ect:5.2f} eV | VB->d IC open? {str(vb_ic_open):5s} | "
              f"Th3+ E_b=[{eb_lo:.2f},{eb_hi:.2f}] eV -> CB IC E_kin=[{cb_ic_kin[0]:.2f},{cb_ic_kin[1]:.2f}] eV")
    print(f"    IC rates: Bilous 5f(M1+E2) = {Gamma_5f72:.0f}-{Gamma_5f52:.0f} s^-1; Morgan M1(rho=0.1) = {Gamma_Morgan_M1:.0f} s^-1 (M1+E2 ~ {Gamma_Morgan_tot:.0f} s^-1)")
    print(f"    Site-selective LIQ W_q ratio (Site 1 / Site 2) = {ratio_S1_S2:.2f}x (supports +2e Site 1 vs 0e Site 2)")

    # Assert clock-active sites (Ca-vac, Site 1, Site 2) have VB->d IC closed and Th3+->CB IC open:
    for k in ["Ca-vac [ThF8Ca11]+18", "Site 1 [ThF8Ca12]+20", "Site 2 [ThF10Ca12]+18"]:
        ect = E_CT_sites[k]
        assert (ect - E_R) > E_iso_eV
        assert (E_iso_eV - (12.1 - ect)) > 6.0
    assert ratio_S1_S2 > 7.0

    # =========================================================================
    # SECTION 4: RANDALL-WILKINS TL KINETICS & ZERO-PARAMETER AFTERGLOW MATCH
    # =========================================================================
    # Verbatim Guan 2026b (2609.38843) Table II (heating rate beta = 0.2 K/s):
    beta_heat = 0.2
    tl_measured = [
        ("P1",  128.4, 25.7, 0.115),
        ("P3",  159.1, 16.1, 0.125),
        ("P5",  217.6, 22.2, 0.372),
        ("P8",  297.0, 28.3, 0.503),
        ("P11", 369.7, 32.3, 0.535),
    ]
    print("\n[4] RANDALL-WILKINS TL TRAP KINETICS (Guan 2026b Table II, beta = 0.2 K/s)")
    rw_params = {}
    for name, Tm, fwhm, E in tl_measured:
        gamma_Tm = beta_heat * E / (kB * Tm ** 2)
        s_val = gamma_Tm * np.exp(E / (kB * Tm))
        rw_params[name] = (Tm, E, s_val)
        tau_m80 = np.exp(E / (kB * 193.15)) / s_val
        tau_m60 = np.exp(E / (kB * 213.15)) / s_val
        tau_p25 = np.exp(E / (kB * 298.15)) / s_val
        tau_p36 = np.exp(E / (kB * 309.15)) / s_val
        print(f"    {name:3s} (Tm={Tm:5.1f} K, E={E:.3f} eV): s={s_val:.3e} s^-1 | "
              f"tau(-80C)={tau_m80:.2e} s, tau(-60C)={tau_m60:.2e} s, tau(+25C)={tau_p25:.2e} s, tau(+36C)={tau_p36:.2e} s")

    # Zero-parameter afterglow lifetime checks against Guan 2026b Fig. 6(d, g):
    _, E5, s5 = rw_params["P5"]
    _, E8, s8 = rw_params["P8"]
    tau_P5_m80 = np.exp(E5 / (kB * 193.15)) / s5   # 676.0 s vs Fig 6(g) 600-715 s jump in Region (ii)!
    tau_P5_m60 = np.exp(E5 / (kB * 213.15)) / s5   # 83.0 s
    tau_P8_p25 = np.exp(E8 / (kB * 298.15)) / s8   # 70.6 s vs Fig 6(d) tau_slow(25 C) = 66(1) s!
    print(f"    Zero-param AG checks: tau_P5(-80 C) = {tau_P5_m80:.1f} s (Fig. 6g: 600-715 s); "
          f"tau_P8(+25 C) = {tau_P8_p25:.1f} s (Fig. 6d: 66(1) s, 7% agreement!)")
    assert 600.0 < tau_P5_m80 < 750.0
    assert abs(tau_P8_p25 - 66.0) / 66.0 < 0.08

    # =========================================================================
    # SECTION 5: MONOTONICITY THEOREM & ISOTONIC LOWER BOUND FOR PURE e^- TRAPS
    # =========================================================================
    # Verbatim Guan 2026 (2505.03852) Table III (9 pts) and Table I cryo scan (11 pts):
    T_C_tau = np.array([36.5, 36.0, -15.0, -38.0, -60.0, -80.0, -100.0, -120.0, -164.0])
    T_K_tau = T_C_tau + 273.15
    tau_obs = np.array([60.9, 45.9, 106.6, 122.0, 215.2, 139.2, 172.0, 194.2, 318.1])
    tau_err = np.array([19.5, 21.8, 34.5, 36.0, 57.4, 48.3, 70.0, 82.3, 64.6])

    T_C_N0 = np.array([-50, -60, -70, -80, -90, -100, -110, -120, -130, -140, -150], dtype=float)
    T_K_N0 = T_C_N0 + 273.15
    N0_obs = np.array([62.4, 65.6, 55.2, 44.2, 46.1, 52.3, 59.8, 65.04, 79.4, 102.6, 113.4])
    N0_err = np.array([5.6, 5.8, 6.2, 6.2, 6.6, 7.2, 8.2, 10.0, 12.1, 13.8, 15.4])

    # Check overlapping cryogenic consistency: eps*R = N0 / [tau_ir*(1 - exp(-900/tau_ir))]
    epsR_overlaps = []
    for tc, n0 in zip(T_C_N0, N0_obs):
        idx = np.where(np.isclose(T_C_tau, tc, atol=0.5))[0]
        if len(idx) == 1:
            t_val = tau_obs[idx[0]]
            epsR_overlaps.append(n0 / (t_val * (1.0 - np.exp(-900.0 / t_val))))
    epsR_overlaps = np.array(epsR_overlaps)

    # 5a. Numerical verification of Theorem 1 (steady-state monotonicity of M=11 pure electron traps):
    def solve_E(Tm, s):
        rhs = s * Tm / beta_heat
        x = np.log(rhs)
        for _ in range(30):
            x -= (x * np.exp(x) - rhs) / ((1.0 + x) * np.exp(x))
        return x * kB * Tm

    _, _, s1 = rw_params["P1"]
    _, _, s3 = rw_params["P3"]
    _, _, s11 = rw_params["P11"]
    Es_11 = np.array([0.115, solve_E(137.3, s1), 0.125, solve_E(167.6, s3),
                      0.372, solve_E(243.6, s5), solve_E(263.4, s5),
                      0.503, solve_E(312.8, s8), solve_E(332.1, s8), 0.535])
    ss_11 = np.array([s1, s1, s3, s3, s5, s5, s5, s8, s8, s8, s11])

    # Check exact steady-state monotonicity across 50 random 11-trap parameter sets (Theorem 1 check)
    # and transient monotonicity across 100 random 11-trap parameter sets:
    rng = np.random.default_rng(2026)
    T_grid_mono = np.linspace(110.0, 320.0, 43)
    for _ in range(50):
        M_i = 10.0 ** rng.uniform(0.5, 3.5, size=11)
        c_i = 10.0 ** rng.uniform(-3.0, 0.0, size=11)
        R0 = 10.0 ** rng.uniform(-1.0, 1.0)
        alpha = 10.0 ** rng.uniform(-3.0, 0.0)
        G = 10.0 ** rng.uniform(-1.0, 2.0)
        ne_prev = -1.0
        S_prev = 1e99
        for tk in T_grid_mono:
            gams = ss_11 * np.exp(-Es_11 / (kB * tk))
            def F_eq(ne):
                return (R0 + alpha * np.sum(M_i * c_i * ne / (c_i * ne + gams))) * ne - G
            ne_star = brentq(F_eq, 1e-12, G / R0 * 2.0 + 1.0, rtol=1e-12)
            S_star = np.sum(M_i * c_i * ne_star / (c_i * ne_star + gams))
            assert ne_star >= ne_prev - 1e-11, "Steady-state n_e must be non-decreasing in T!"
            assert S_star <= S_prev + 1e-9, "Steady-state S_trap must be non-increasing in T!"
            ne_prev, S_prev = ne_star, S_star

    # Transient sweep (100 random 11-trap pure electron-trap models at -80 C vs -60 C, t_ir = 900 s):
    n_transient_dips = 0
    for trial in range(100):
        M_cap = 10.0 ** rng.uniform(1.0, 4.0, size=11)
        c_cap = (10.0 ** rng.uniform(-1.0, 2.0, size=11)) / M_cap
        alpha = 0.0 if trial < 50 else 10.0 ** rng.uniform(-4.0, -1.0)
        n_pair = []
        for tc in [-80.0, -60.0]:
            gam = ss_11 * np.exp(-Es_11 / (kB * (tc + 273.15)))
            def rhs(t, m):
                rec = 1.0 + alpha * np.sum(m)
                n = (1.0 + np.sum(gam * m)) / (rec + np.sum(c_cap * (M_cap - m)))
                return c_cap * (M_cap - m) * n - gam * m
            ts = np.linspace(0.0, 900.0, 35)
            sol = solve_ivp(rhs, [0.0, 900.0], np.zeros(11), t_eval=ts, method="BDF", rtol=1e-5, atol=1e-8)
            ms = sol.y
            ns = [(1.0 + np.sum(gam * ms[:, j])) / (1.0 + alpha * np.sum(ms[:, j]) + np.sum(c_cap * (M_cap - ms[:, j])))
                  for j in range(len(ts))]
            n_pair.append(np.mean(ns))
        if n_pair[1] < n_pair[0]:
            n_transient_dips += 1
    assert n_transient_dips == 0, "No pure electron-trap model produced a dip at -60 C vs -80 C"

    # 5b. Non-parametric isotonic regression lower bound on Table I (any monotonically non-increasing N0(T)):
    # Note T_C_N0 is ordered from -50 C down to -150 C, so non-increasing in T means non-decreasing along index!
    def iso_chi2(x):
        vals = np.cumsum(np.concatenate([[x[0]], x[1:] ** 2]))
        return np.sum(((N0_obs - vals) / N0_err) ** 2)
    res_iso = minimize(iso_chi2, np.ones(len(N0_obs)) * 2.0, method="BFGS")
    chi2_iso = res_iso.fun
    # Direct pairwise significance of (-60, -50 C) peak vs (-80, -90 C) trough in Table I:
    w_hi = 1.0 / N0_err[0] ** 2 + 1.0 / N0_err[1] ** 2
    mean_hi = (N0_obs[0] / N0_err[0] ** 2 + N0_obs[1] / N0_err[1] ** 2) / w_hi
    err_hi = 1.0 / np.sqrt(w_hi)
    w_lo = 1.0 / N0_err[3] ** 2 + 1.0 / N0_err[4] ** 2
    mean_lo = (N0_obs[3] / N0_err[3] ** 2 + N0_obs[4] / N0_err[4] ** 2) / w_lo
    err_lo = 1.0 / np.sqrt(w_lo)
    z_dip_peak = (mean_hi - mean_lo) / np.hypot(err_hi, err_lo)

    print("\n[5] MONOTONICITY THEOREM & NON-PARAMETRIC LOWER BOUND ON PURE e^- TRAPS")
    print(f"    Overlapping cryo eps*R (-60,-80,-100,-120 C): {np.round(epsR_overlaps, 3)} -> mean = {np.mean(epsR_overlaps):.3f} +/- {np.std(epsR_overlaps):.3f} cts/s")
    print("    Theorem 1 steady-state monotonicity verified across 50 random 11-trap sets (0 violations).")
    print(f"    Transient 900s pure e^- trap sweep: {n_transient_dips}/100 models showed dip at -60 C vs -80 C.")
    print(f"    Isotonic lower bound on Table I (11 pts): chi2_iso = {chi2_iso:.2f}")
    print(f"    Table I (-50,-60 C) mean = {mean_hi:.2f}+/-{err_hi:.2f} vs (-80,-90 C) mean = {mean_lo:.2f}+/-{err_lo:.2f} -> {z_dip_peak:.2f} sigma non-monotonicity")
    assert chi2_iso > 10.0 and z_dip_peak > 3.0

    # =========================================================================
    # SECTION 6: TWO-CARRIER SCHON-KLASENS HOLE-TRAP MODEL & AIC/BIC COMPARISON
    # =========================================================================
    # Fixed optical STE parameters from Guan 2026b (2609.38843 Eq. 2, line 290):
    C_trip, E_trip = 1.39e6, 0.3767
    C_sing, E_sing = 775.0, 0.102

    def p_trip(T_K):
        return 1.0 / (1.0 + C_trip * np.exp(-E_trip / (kB * T_K)))

    def ste_dissoc(T_K):
        p_tr = p_trip(T_K)
        p_sg = 1.0 / (1.0 + C_sing * np.exp(-E_sing / (kB * T_K)))
        return 1.0 - (7.0 * p_tr + 1.0 * p_sg) / 8.0

    def solve_x_SK(T_K, g_esc, K2):
        g5 = s5 * np.exp(-E5 / (kB * T_K))
        b = g5 - g_esc
        c = -g_esc * (g5 + K2)
        return 0.5 * (-b + np.sqrt(b * b - 4.0 * c))

    def pm_frac_transient(T_K, eta_h, t_pump=900.0):
        g5 = s5 * np.exp(-E5 / (kB * T_K))
        x = (1.0 - eta_h) * g5 * t_pump
        phi = np.where(x < 1e-7, 1.0 - 0.5 * x, (1.0 - np.exp(-x)) / x)
        return 1.0 - eta_h * phi

    # Refit Guan 2026 Table III alone (reproducing Guan 2026 Eq. 3):
    popt_G, pcov_G = curve_fit(lambda T, b, Ea: tau0_JILA / (1.0 + b * np.exp(-Ea / (kB * T))),
                               T_K_tau, tau_obs, sigma=tau_err, absolute_sigma=True, p0=[28.0, 0.033])
    perr_G = np.sqrt(np.diag(pcov_G))

    # Refit Schaden 2025 Fig. 4 C10 148 nm LIQ (digitized points from F4_tau_vs_T_fit_all.pdf):
    T_c10 = np.array([98, 123, 148, 173, 193, 223, 253, 293, 323], dtype=float)
    tau_c10 = np.array([573, 518, 402, 378, 368, 358, 345, 207, 216], dtype=float)
    err_c10 = np.full_like(tau_c10, 52.0)
    popt_Sch, pcov_Sch = curve_fit(lambda T, b, Ea: 618.0 / (1.0 + b * np.exp(-Ea / (kB * T))),
                                   T_c10, tau_c10, sigma=err_c10, absolute_sigma=True, p0=[5.5, 0.034])
    perr_Sch = np.sqrt(np.diag(pcov_Sch))
    Ea_Sch = popt_Sch[1]  # 0.0337 eV

    # Joint 20-point dataset fits (Table III 9 pts + Table I cryo 11 pts):
    N_tot = len(tau_obs) + len(N0_obs)

    # M0: Monotonic Arrhenius (3 params: beta, Ea, epsR)
    def loss_M0(p):
        b, Ea, er = p
        if b <= 0 or Ea <= 0 or er <= 0: return 1e12
        tt = tau0_JILA / (1.0 + b * np.exp(-Ea / (kB * T_K_tau)))
        tn = tau0_JILA / (1.0 + b * np.exp(-Ea / (kB * T_K_N0)))
        np_ = er * tn * (1.0 - np.exp(-900.0 / tn))
        return np.sum(((tau_obs - tt) / tau_err) ** 2) + np.sum(((N0_obs - np_) / N0_err) ** 2)
    r_M0 = minimize(loss_M0, [20.0, 0.025, 0.44], method="Nelder-Mead", options={"maxiter": 20000})

    # M1: True Steady-State SK (P5 + STE fixed, A_Th = 1, 4 params: log_g0, alpha_ste, log_K2, epsR)
    def loss_M1(p):
        lg0, a_s, lK2, er = p
        if a_s < 0 or er <= 0 or lg0 < -8 or lK2 < -6: return 1e12
        g0, K2 = 10.0 ** lg0, 10.0 ** lK2
        Wt = solve_x_SK(T_K_tau, g0 * (1.0 + a_s * ste_dissoc(T_K_tau)), K2)
        Wn = solve_x_SK(T_K_N0,  g0 * (1.0 + a_s * ste_dissoc(T_K_N0)),  K2)
        tt = 1.0 / (W0_JILA + Wt); tn = 1.0 / (W0_JILA + Wn)
        np_ = er * tn * (1.0 - np.exp(-900.0 / tn))
        return np.sum(((tau_obs - tt) / tau_err) ** 2) + np.sum(((N0_obs - np_) / N0_err) ** 2)
    r_M1 = minimize(loss_M1, [-4.0, 200.0, -2.0, 0.40], method="Nelder-Mead", options={"maxiter": 30000})

    # M2: True Steady-State SK (P5 + Triplet STE + Schaden Ea_Sch=0.0337 eV ALL FIXED, 5 params, 0 fitted activation energies)
    def loss_M2(p):
        lg0, lK2, lA, a_tr, er = p
        if a_tr < 0 or a_tr > 20 or er <= 0 or lg0 < -8 or lK2 < -6: return 1e12
        g0, K2, A = 10.0 ** lg0, 10.0 ** lK2, 10.0 ** lA
        Wt = A * np.exp(-Ea_Sch / (kB * T_K_tau)) * solve_x_SK(T_K_tau, g0 * (1.0 + a_tr * (1.0 - p_trip(T_K_tau))), K2)
        Wn = A * np.exp(-Ea_Sch / (kB * T_K_N0))  * solve_x_SK(T_K_N0,  g0 * (1.0 + a_tr * (1.0 - p_trip(T_K_N0))),  K2)
        tt = 1.0 / (W0_JILA + Wt); tn = 1.0 / (W0_JILA + Wn)
        np_ = er * tn * (1.0 - np.exp(-900.0 / tn))
        return np.sum(((tau_obs - tt) / tau_err) ** 2) + np.sum(((N0_obs - np_) / N0_err) ** 2)
    r_M2 = minimize(loss_M2, [-3.0, -2.4, 1.3, 2.5, 0.42], method="Nelder-Mead", options={"maxiter": 30000})

    # M3: True Steady-State SK + free classical Ea (no STE, 5 params)
    def loss_M3(p):
        lg0, lK2, lA, Ea, er = p
        if Ea < 0 or Ea > 0.2 or er <= 0 or lg0 < -8 or lK2 < -6: return 1e12
        g0, K2, A = 10.0 ** lg0, 10.0 ** lK2, 10.0 ** lA
        Wt = A * np.exp(-Ea / (kB * T_K_tau)) * solve_x_SK(T_K_tau, g0, K2)
        Wn = A * np.exp(-Ea / (kB * T_K_N0))  * solve_x_SK(T_K_N0,  g0, K2)
        tt = 1.0 / (W0_JILA + Wt); tn = 1.0 / (W0_JILA + Wn)
        np_ = er * tn * (1.0 - np.exp(-900.0 / tn))
        return np.sum(((tau_obs - tt) / tau_err) ** 2) + np.sum(((N0_obs - np_) / N0_err) ** 2)
    r_M3 = minimize(loss_M3, [-3.3, -2.5, 2.2, 0.048, 0.48], method="Nelder-Mead", options={"maxiter": 30000})

    # M4: Transient Hole-Trap P5 + STE fixed (4 params)
    def loss_M4(p):
        b0, a_s, er, eh = p
        if b0 <= 0 or a_s < 0 or er <= 0 or not (0.01 < eh < 0.995): return 1e12
        Wt = W0_JILA * b0 * (1.0 + a_s * ste_dissoc(T_K_tau)) / pm_frac_transient(T_K_tau, eh, 900.0)
        Wn = W0_JILA * b0 * (1.0 + a_s * ste_dissoc(T_K_N0))  / pm_frac_transient(T_K_N0,  eh, 900.0)
        tt = 1.0 / (W0_JILA + Wt); tn = 1.0 / (W0_JILA + Wn)
        np_ = er * tn * (1.0 - np.exp(-900.0 / tn))
        return np.sum(((tau_obs - tt) / tau_err) ** 2) + np.sum(((N0_obs - np_) / N0_err) ** 2)
    r_M4 = minimize(loss_M4, [0.32, 75.0, 0.39, 0.59], method="Nelder-Mead", options={"maxiter": 30000})

    # M5: True Steady-State SK + Quantum Multiphonon capture via CaF2 TO phonon (32 meV, no STE, 5 params)
    hw_TO = 0.032
    def kTe_TO(T_K): return 0.5 * hw_TO / np.tanh(hw_TO / (2.0 * kB * T_K))
    def loss_M5(p):
        lg0, lK2, lA, EB, er = p
        if EB < 0 or EB > 1.0 or er <= 0 or lg0 < -8 or lK2 < -6: return 1e12
        g0, K2, A = 10.0 ** lg0, 10.0 ** lK2, 10.0 ** lA
        Wt = A * np.exp(-EB / kTe_TO(T_K_tau)) * solve_x_SK(T_K_tau, g0, K2)
        Wn = A * np.exp(-EB / kTe_TO(T_K_N0))  * solve_x_SK(T_K_N0,  g0, K2)
        tt = 1.0 / (W0_JILA + Wt); tn = 1.0 / (W0_JILA + Wn)
        np_ = er * tn * (1.0 - np.exp(-900.0 / tn))
        return np.sum(((tau_obs - tt) / tau_err) ** 2) + np.sum(((N0_obs - np_) / N0_err) ** 2)
    r_M5 = minimize(loss_M5, [-3.0, -2.5, 3.0, 0.17, 0.45], method="Nelder-Mead", options={"maxiter": 30000})

    print("\n[6] TEMPERATURE KINETICS: CROSS-PLATFORM Ea & JOINT 20-POINT MODEL COMPARISON")
    print(f"    Guan 2026 Table III Arrhenius refit: beta = {popt_G[0]:.2f} +/- {perr_G[0]:.2f}, Ea = {popt_G[1]:.4f} +/- {perr_G[1]:.4f} eV")
    print(f"    Schaden 2025 C10 148 nm LIQ refit:   beta = {popt_Sch[0]:.2f} +/- {perr_Sch[0]:.2f}, Ea = {popt_Sch[1]:.4f} +/- {perr_Sch[1]:.4f} eV")
    models = [
        ("M0: Monotonic Arrhenius (Guan Eq.3)", r_M0.fun, 3, r_M0.x),
        ("M1: Steady-State SK (P5+STE fixed, A_Th=1)", r_M1.fun, 4, r_M1.x),
        ("M2: Steady-State SK (P5+TripSTE+LIQ Ea fixed)", r_M2.fun, 5, r_M2.x),
        ("M3: Steady-State SK (P5 fixed + free Ea, no STE)", r_M3.fun, 5, r_M3.x),
        ("M4: Transient Hole-Trap P5 + STE fixed", r_M4.fun, 4, r_M4.x),
        ("M5: Steady-State SK + QMP (CaF2 TO 32 meV)", r_M5.fun, 5, r_M5.x),
    ]
    for name, c2, k, px in models:
        dof = N_tot - k
        pval = chi2_dist.sf(c2, dof)
        aic = c2 + 2 * k
        bic = c2 + k * np.log(N_tot)
        print(f"    {name:48s}: chi2={c2:5.2f}/{dof:2d} (p={pval:.4f}), AIC={aic:5.2f}, BIC={bic:5.2f}")

    # Print M2 fitted parameters, fixed-epsR sensitivity check, and flux-shift prediction:
    lg0_2, lK2_2, lA_2, atr_2, er_2 = r_M2.x
    g0_2, K2_2, A_2 = 10.0 ** lg0_2, 10.0 ** lK2_2, 10.0 ** lA_2
    r_M2_fix = minimize(lambda p: loss_M2([p[0], p[1], p[2], p[3], 0.318]),
                        [-3.0, -2.4, 1.3, 2.5], method="Nelder-Mead", options={"maxiter": 30000})
    print(f"    M2 params (0 fitted Ea): g0={g0_2:.3e} s^-1, K2={K2_2:.3e} s^-1, A_Th={A_2:.2f}, alpha_trip={atr_2:.2f}, epsR={er_2:.3f}")
    print(f"    M2 fixed epsR=0.318 check: chi2={r_M2_fix.fun:.2f}/16 (p={chi2_dist.sf(r_M2_fix.fun, 16):.4f})")
    print(f"    M5 params (CaF2 TO 32 meV): E_B={r_M5.x[3]:.3f} eV -> implied E_b = 0.5 + sqrt(2*E_B) = {0.5 + np.sqrt(2.0*r_M5.x[3]):.2f} eV below CBM")

    # Flux-shift prediction in M2:
    T_fine_C = np.linspace(-150.0, -10.0, 1401)
    T_fine_K = T_fine_C + 273.15
    shifts = {}
    for fm in [0.1, 0.3, 1.0, 3.0]:
        gf = fm * g0_2 * (1.0 + atr_2 * (1.0 - p_trip(T_fine_K)))
        Wqf = A_2 * np.exp(-Ea_Sch / (kB * T_fine_K)) * solve_x_SK(T_fine_K, gf, K2_2)
        tf = 1.0 / (W0_JILA + Wqf)
        N0f = er_2 * tf * (1.0 - np.exp(-900.0 / tf))
        dN = np.diff(N0f)
        mins = np.where((dN[:-1] < 0) & (dN[1:] >= 0))[0] + 1
        maxs = np.where((dN[:-1] > 0) & (dN[1:] <= 0))[0] + 1
        shifts[fm] = (T_fine_C[mins[0]], T_fine_C[maxs[0]], N0f[maxs[0]] / N0f[mins[0]])
        print(f"    M2 Flux x{fm:3.1f}: T_dip = {shifts[fm][0]:6.1f} C, T_peak = {shifts[fm][1]:6.1f} C (peak/dip = {shifts[fm][2]:.3f})")

    assert abs(popt_G[1] - 0.033) < 0.002
    assert abs(popt_Sch[1] - popt_G[1]) < 0.005
    assert r_M0.fun > 35.0 and r_M2.fun < 8.0 and r_M2_fix.fun < 14.0
    assert (r_M0.fun - r_M2.fun) > 25.0
    assert (r_M0.fun + 3 * np.log(N_tot)) - (r_M2.fun + 5 * np.log(N_tot)) > 20.0  # Delta BIC > 20!
    assert shifts[3.0][0] - shifts[1.0][0] > 8.0  # > +8 K upward dip shift for 3x flux!

    # =========================================================================
    # SECTION 7: FLUX-SCALING DISCREPANCY & SUBLINEAR RECOMBINATION + 4-SITE X2
    # =========================================================================
    # Verbatim Guan 2026 Eq. 2 (line 183): b_yield = 1.5(4)e-4 s^-1 / (10^10 ph/s)
    b_yield, b_yield_err = 1.5e-4, 0.4e-4
    f_guan = 16.7
    tau_pred_byield = 1.0 / (W0_JILA + b_yield * f_guan)

    # Verbatim Guan 2026 Table II (12 points at 36 C):
    t_tab2 = np.array([5, 10, 20, 30, 40, 50, 60, 80, 100, 150, 300, 600], dtype=float)
    N0_tab2 = np.array([4.4, 20.4, 14.4, 17.4, 22.1, 28.6, 17.2, 40.4, 40.5, 42.3, 40.1, 41.3])
    e_tab2 = np.array([5.6, 5.8, 5.9, 6.0, 5.9, 6.0, 6.1, 6.1, 6.1, 6.1, 6.1, 6.2])
    p_bu, c_bu = curve_fit(lambda t, A, tau: A * (1.0 - np.exp(-t / tau)), t_tab2, N0_tab2,
                           sigma=e_tab2, absolute_sigma=True, p0=[42.0, 50.0])
    tau_bu_36, tau_bu_36_err = p_bu[1], np.sqrt(c_bu[1, 1])

    # Weighted mean of Table III 36.5 C and 36.0 C:
    w_t3 = 1.0 / 19.5 ** 2 + 1.0 / 21.8 ** 2
    tau_t3_36 = (60.9 / 19.5 ** 2 + 45.9 / 21.8 ** 2) / w_t3
    tau_t3_36_err = 1.0 / np.sqrt(w_t3)

    b_fig2a = (1.0 / 98.0 - W0_JILA) / f_guan
    b_fig2a_err = (25.0 / 98.0 ** 2) / f_guan
    b_tab2 = (1.0 / tau_bu_36 - W0_JILA) / f_guan
    b_tab2_err = (tau_bu_36_err / tau_bu_36 ** 2) / f_guan
    b_tab3 = (1.0 / tau_t3_36 - W0_JILA) / f_guan
    b_tab3_err = (tau_t3_36_err / tau_t3_36 ** 2) / f_guan

    tau_hir = 39.2 / np.log(2.0)
    tau_hir_err = np.hypot(4.9, 5.8) / np.log(2.0)
    b_hir = (1.0 / tau_hir - W0_Hiraki) / 18.6
    b_hir_err = (tau_hir_err / tau_hir ** 2) / 18.6

    z_tab2 = (b_tab2 - b_yield) / np.hypot(b_tab2_err, b_yield_err)
    z_hir = (b_hir - b_yield) / np.hypot(b_hir_err, b_yield_err)

    # Corroborating test on Hiraki 2024 Fig. 4 & Guan 2026 Fig. 2(b) three fluxes [9.0, 18.6, 95.0] x10^10 ph/s:
    f_pts = np.array([9.0, 18.6, 95.0])
    QF_obs = np.array([7.1, 11.4, 50.5])
    QF_err = np.array([1.3, 1.7, 13.5])
    N0_f_obs = np.array([44.5, 62.0, 87.0])
    N0_f_err = np.array([2.5, 2.5, 10.5])

    # Linear model (alpha = 1):
    b_lin = np.sum((QF_obs - 1.0) * W0_JILA * f_pts / (QF_err * W0_JILA) ** 2) / np.sum((f_pts / (QF_err * W0_JILA)) ** 2)
    shape_lin = f_pts / (W0_JILA + b_lin * f_pts)
    sc_lin = np.sum(N0_f_obs * shape_lin / N0_f_err ** 2) / np.sum((shape_lin / N0_f_err) ** 2)
    chi2_lin_N0 = np.sum(((N0_f_obs - sc_lin * shape_lin) / N0_f_err) ** 2)
    chi2_lin_QF = np.sum(((QF_obs - (1.0 + b_lin * f_pts / W0_JILA)) / QF_err) ** 2)

    # Sublinear power-law W_q = b_a * f^alpha (modeling An + Bn^2 recombination crossover):
    def joint_sublin(p):
        ba, alpha, sc = p
        if ba <= 0 or not (0.3 < alpha < 1.2) or sc <= 0: return 1e12
        Wq_f = ba * (f_pts ** alpha)
        qf_p = 1.0 + Wq_f / W0_JILA
        n0_p = sc * f_pts / (W0_JILA + Wq_f)
        return np.sum(((QF_obs - qf_p) / QF_err) ** 2) + np.sum(((N0_f_obs - n0_p) / N0_f_err) ** 2)
    r_sub = minimize(joint_sublin, [0.002, 0.78, 0.04], method="Nelder-Mead", options={"maxiter": 20000})
    ba_opt, alpha_opt, sc_opt = r_sub.x

    # 4-site X2 active-quench vs buildup enrichment calculation (Hiraki 2026 Science ratios):
    rel_s = Wq_sites / Wq_sites[1]  # [8.41, 1.0, 4.74, 8.13]
    Wq2_rep = 0.008  # s^-1 -> Site 2 tau = 104.6 s
    W_s = W0_JILA + Wq2_rep * rel_s
    N_300 = (p_X2 / W_s) * (1.0 - np.exp(-W_s * 300.0))
    frac_S2_300 = N_300[1] / np.sum(N_300)
    t_aq = np.array([0, 10, 20, 40, 60, 90, 120, 180, 240], dtype=float)
    N_bu_4 = np.array([np.sum((p_X2 / W_s) * (1.0 - np.exp(-W_s * t))) for t in t_tab2])
    N_aq_4 = np.array([np.sum(N_300 * np.exp(-W_s * t)) for t in t_aq])
    tau_bu_4 = curve_fit(lambda t, A, tau: A * (1.0 - np.exp(-t / tau)), t_tab2, N_bu_4, p0=[N_bu_4[-1], 80.0])[0][1]
    tau_aq_4 = curve_fit(lambda t, A, tau: A * np.exp(-t / tau), t_aq, N_aq_4, p0=[N_aq_4[0], 95.0])[0][1]

    print("\n[7] FLUX-SLOPE DISCREPANCY, SUBLINEAR RECOMBINATION & 4-SITE ENRICHMENT")
    print(f"    Guan Eq.(2) b_yield = {b_yield*1e4:.2f}+/-{b_yield_err*1e4:.2f}e-4 -> predicts tau_ir(16.7) = {tau_pred_byield:.1f} s")
    print(f"    Guan Table II buildup (36C): tau_ir = {tau_bu_36:.1f}+/-{tau_bu_36_err:.1f} s -> b = {b_tab2*1e4:.2f}+/-{b_tab2_err*1e4:.2f}e-4 ({b_tab2/b_yield:.2f}x, {z_tab2:.2f} sigma)")
    print(f"    Guan Table III (36C avg):    tau_ir = {tau_t3_36:.1f}+/-{tau_t3_36_err:.1f} s -> b = {b_tab3*1e4:.2f}+/-{b_tab3_err*1e4:.2f}e-4 ({b_tab3/b_yield:.2f}x)")
    print(f"    Guan Fig. 2a active quench:  tau_ir = 98.0+/-25.0 s -> b = {b_fig2a*1e4:.2f}+/-{b_fig2a_err*1e4:.2f}e-4 ({b_fig2a/b_yield:.2f}x)")
    print(f"    Hiraki 2024 Basso (f=18.6):  tau_ir = {tau_hir:.1f}+/-{tau_hir_err:.1f} s -> b = {b_hir*1e4:.2f}+/-{b_hir_err*1e4:.2f}e-4 ({b_hir/b_yield:.2f}x, {z_hir:.2f} sigma)")
    print(f"    Joint 6-pt flux test (QF + N0): linear chi2 = {chi2_lin_QF + chi2_lin_N0:.2f} (N0 alone: {chi2_lin_N0:.2f}/2 dof)")
    print(f"                                    sublinear chi2 = {r_sub.fun:.2f} (alpha = {alpha_opt:.3f}, Delta chi2 = {chi2_lin_QF+chi2_lin_N0-r_sub.fun:.2f})")
    print(f"    4-site X2 enrichment after 300s pump: Site-2 share rises from 58.6% -> {frac_S2_300:.1%}; tau_active/tau_buildup = {tau_aq_4/tau_bu_4:.2f}")

    assert z_tab2 > 3.0 and z_hir > 3.5
    assert chi2_lin_N0 > 18.0 and r_sub.fun < 4.5
    assert 0.65 < alpha_opt < 0.85
    assert frac_S2_300 > 0.88

    print("\n" + "=" * 78)
    print("ALL VERIFICATION CHECKS AND ASSERTIONS PASSED (EXIT 0).")
    print("=" * 78)


if __name__ == "__main__":
    main()
