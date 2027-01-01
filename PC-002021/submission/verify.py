#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-002021 (PC-2021, Issue #12751 revision):
Quantitative bounds, carrier-budget dwell-time constraints, statistical monotonicity
audit, and kinetic modeling for X-ray-induced quenching of 229mTh in CaF2.

Uses Python 3 stdlib, numpy, and scipy ONLY (no network calls).
Reproduces every numerical bound, theorem check, isotonic bootstrap p-value,
kinetic fit, AIC/BIC comparison, flux-scaling test, and prediction in SOLUTION.md,
and asserts all key quantitative claims.
"""

import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, curve_fit, minimize, minimize_scalar
from scipy.stats import chi2 as chi2_dist


def loglog_interp(E, E1, y1, E2, y2):
    return y1 * (E / E1) ** (np.log(y2 / y1) / np.log(E2 / E1))


def pava_nondecreasing(y, w):
    """Exact weighted Pool Adjacent Violators Algorithm (non-decreasing)."""
    n = len(y)
    blocks = []
    for i in range(n):
        blocks.append([w[i] * y[i], w[i], i, i])
        while len(blocks) >= 2 and blocks[-2][0] / blocks[-2][1] > blocks[-1][0] / blocks[-1][1]:
            b2 = blocks.pop()
            b1 = blocks.pop()
            blocks.append([b1[0] + b2[0], b1[1] + b2[1], b1[2], b2[3]])
    fit = np.empty(n)
    for swy, sw, s, e in blocks:
        fit[s:e + 1] = swy / sw
    return fit, len(blocks)


def max_warm_minus_cold_z_matrix(err):
    """Precompute linear contrast rows for all warm-block minus cold-block z-scores."""
    n = len(err)
    w = 1.0 / (err ** 2)
    rows = []
    pairs = []
    for i1 in range(n):
        for i2 in range(i1, n):
            w1 = np.sum(w[i1:i2 + 1])
            for j1 in range(i2 + 1, n):
                for j2 in range(j1, n):
                    w2 = np.sum(w[j1:j2 + 1])
                    denom = np.sqrt(1.0 / w1 + 1.0 / w2)
                    row = np.zeros(n)
                    row[i1:i2 + 1] = (w[i1:i2 + 1] / w1) / denom
                    row[j1:j2 + 1] = -(w[j1:j2 + 1] / w2) / denom
                    rows.append(row)
                    pairs.append(((i1, i2), (j1, j2)))
    return np.array(rows), pairs


def main():
    t0_wall = time.time()
    print("=" * 80)
    print("PC-002021 VERIFICATION SUITE (REVISION ADDRESSING ISSUE #12751)")
    print("=" * 80)

    # Physical constants (CODATA 2018)
    kB = 8.617333262e-5        # eV / K
    e_J = 1.602176634e-19      # J / eV
    N_A = 6.02214076e23        # mol^-1
    m_e_keV = 510.99895        # keV / c^2
    u_keV = 931494.10242       # keV / c^2 per u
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

    # 229Th isomer parameters (Hiraki 2024; Zhang 2024; Guan 2026a)
    E_X_eV = 29189.89          # eV (Hiraki 2024 Sec. 3: 29189.89 +/- 0.07 eV)
    E_X_MeV = E_X_eV * 1e-6
    E_iso_eV = 8.355734        # eV (Schaden 2025 / Zhang 2024)
    tau0_JILA = 641.0          # s (Zhang 2024; adopted by Guan 2026a)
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
    n_Th_nom = 4.0e18  # cm^-3 (Basso in Hiraki 2024; X2 in Guan 2026a)
    rho_Th = n_Th_nom * 229.0 / N_A

    mu_lin_tot = mu_CaF2 * rho_CaF2 + mu_Th * rho_Th
    mu_lin_en = mu_en_CaF2 * rho_CaF2 + mu_en_Th * rho_Th
    l_X_tot_mm = 10.0 / mu_lin_tot
    l_X_en_mm = 10.0 / mu_lin_en

    frac_en_Ca = (w_Ca * mu_en_Ca * rho_CaF2) / mu_lin_en
    frac_en_F = (w_F * mu_en_F * rho_CaF2) / mu_lin_en
    frac_en_Th = (mu_en_Th * rho_Th) / mu_lin_en
    sigma_Th_tot = mu_Th * 229.0 / N_A  # cm^2

    print("\n[1] NIST SRD 126 X-RAY CROSS SECTIONS AT E_X = 29.1899 keV")
    print(f"    Th: mu/rho = {mu_Th:.3f}, mu_en/rho = {mu_en_Th:.3f} cm^2/g, sigma_tot = {sigma_Th_tot:.3e} cm^2 ({sigma_Th_tot*1e24:.0f} b)")
    print(f"    Ca: mu/rho = {mu_Ca:.3f}, mu_en/rho = {mu_en_Ca:.3f} cm^2/g")
    print(f"    F : mu/rho = {mu_F:.3f}, mu_en/rho = {mu_en_F:.3f} cm^2/g")
    print(f"    Doped CaF2 (n_Th=4e18 cm^-3): l_tot = {l_X_tot_mm:.3f} mm, l_en = {l_X_en_mm:.3f} mm (published l_X = 1.34 mm)")
    print(f"    Energy absorption split: Ca = {frac_en_Ca:.4%}, F = {frac_en_F:.4%}, Th = {frac_en_Th:.4%}")

    assert 1.20 < l_X_tot_mm < 1.35 and 1.35 < l_X_en_mm < 1.50
    assert frac_en_Ca > 0.92 and frac_en_Th < 0.01

    # =========================================================================
    # SECTION 2: COMPLETE P1-P5 ACCOUNTING & BULK CARRIER BUDGET
    # =========================================================================
    E_pe_CaK_keV = 29.1899 - 4.038  # Ca K-edge = 4.038 keV -> 25.15 keV photoelectron
    T_max_F_CaK = 1e3 * (2.0 * E_pe_CaK_keV * (E_pe_CaK_keV + 2.0 * m_e_keV)) / M_F_keV
    T_max_F_full = 1e3 * (2.0 * 29.1899 * (29.1899 + 2.0 * m_e_keV)) / M_F_keV

    print("\n[2] COMPLETE CHANNEL ACCOUNTING (P1-P4, P5a LOCAL vs P5b BULK-CONCENTRATED) & CARRIER BUDGET")
    print(f"    Elastic knock-on max transfer to 19F: {T_max_F_CaK:.2f} eV (25.15 keV Ca-K e^-), "
          f"{T_max_F_full:.2f} eV (29.19 keV ceiling) — both < E_d ~ 10-20 eV")
    assert T_max_F_CaK < 3.1 and T_max_F_full < 3.6

    cases = [
        ("Hiraki 2024 Basso (f=18.6e10)", 18.6e10, 0.10 * 0.05, 0.08, 4.0e18, np.log(2) / 39.2 - W0_Hiraki),
        ("Hiraki 2024 Basso (f=95e10)",   95.0e10, 0.10 * 0.05, 0.08, 4.0e18, 49.5 * W0_Hiraki),
        ("Guan 2026a X2 36C (Tab. S3)",   16.7e10, 0.12 * 0.08, 0.12, 4.0e18, 1.0 / 54.2 - W0_JILA),
        ("Guan 2026a X2 36C (Fig. 2a)",   16.7e10, 0.12 * 0.08, 0.12, 4.0e18, 1.0 / 98.0 - W0_JILA),
        ("Guan 2026a X2 -164C (Tab. S3)", 16.7e10, 0.12 * 0.08, 0.12, 4.0e18, 1.0 / 318.1 - W0_JILA),
    ]

    case_results = {}
    for label, flux, area, L_cm, nTh, Wq_obs in cases:
        Phi0 = flux / area
        att_fac = (1.0 - np.exp(-mu_lin_tot * L_cm)) / (mu_lin_tot * L_cm)
        Phi_avg = Phi0 * att_fac
        dEdt = Phi_avg * mu_lin_en * E_X_eV  # eV / cm^3 / s
        G_eh_30 = dEdt / 30.0
        G_eh_25 = dEdt / 25.0
        G_eh_36 = dEdt / 36.0
        G_eh_Eg = dEdt / 12.0  # all excitations down to bandgap E_g = 12 eV

        # Local / non-migrating channels (unit quenching probability P_q = 1):
        W_P1 = Phi_avg * sigma_Th_tot
        W_P1_face = Phi0 * sigma_Th_tot
        W_P2_30 = (G_eh_30 / n_Ca) * (Z_Th / Z_CaF2)
        W_P2_25 = (G_eh_25 / n_Ca) * (Z_Th / Z_CaF2)
        W_P2_Eg = (G_eh_Eg / n_Ca) * (Z_Th / Z_CaF2)
        W_P3_30 = 8.0 * G_eh_30 / n_F
        W_P3_25 = 8.0 * G_eh_25 / n_F
        W_P5a_30 = W_P3_30  # immobile first-shell STE without migration (same 8/n_F geometric dilution)

        # Bulk pair-generation budget per Th ion (= P5b rate at P_q = 1!):
        W_bud_30 = G_eh_30 / nTh
        W_bud_25 = G_eh_25 / nTh
        W_bud_36 = G_eh_36 / nTh
        eta_30 = Wq_obs / W_bud_30
        eta_25 = Wq_obs / W_bud_25
        eta_36 = Wq_obs / W_bud_36
        # Required interaction radius for immobile STEs (no carrier transport) to supply Wq_obs at P_q=1:
        N_fu_req = n_Ca * Wq_obs / G_eh_30
        R_immob_nm = (3.0 * N_fu_req / (4.0 * np.pi * n_Ca)) ** (1.0 / 3.0) * 1e7

        case_results[label] = {
            "Wq_obs": Wq_obs, "Phi_avg": Phi_avg, "Phi0": Phi0, "dEdt": dEdt,
            "G_eh_30": G_eh_30, "W_bud_30": W_bud_30, "W_bud_25": W_bud_25, "W_bud_36": W_bud_36,
            "eta_30": eta_30, "eta_25": eta_25, "eta_36": eta_36,
            "W_P1": W_P1, "W_P1_face": W_P1_face,
            "W_P2_30": W_P2_30, "W_P2_25": W_P2_25, "W_P2_Eg": W_P2_Eg,
            "W_P3_30": W_P3_30, "W_P3_25": W_P3_25, "W_P5a_30": W_P5a_30,
            "N_fu_req": N_fu_req, "R_immob_nm": R_immob_nm,
        }

        print(f"    {label}:")
        print(f"      Phi_avg={Phi_avg:.3e} (face {Phi0:.3e}) cm^-2 s^-1, P_abs={dEdt*e_J:.3f} W/cm^3, G_eh(30eV)={G_eh_30:.3e} cm^-3 s^-1")
        print(f"      W_q^obs = {Wq_obs:.4e} s^-1 | G_eh/n_Th = {W_bud_30:.4e} [{W_bud_36:.4e}..{W_bud_25:.4e}] s^-1 ({W_bud_30/Wq_obs:.2f}x obs)")
        print(f"      P1 (direct Th, Pq=1)   <= {W_P1:.3e} ({W_P1/Wq_obs:.3e} of obs; face: {W_P1_face/Wq_obs:.3e})")
        print(f"      P2 (prompt hit, Pq=1)  <= {W_P2_30:.3e} ({W_P2_30/Wq_obs:.3e}; W=25eV: {W_P2_25/Wq_obs:.3e}; Eg=12eV: {W_P2_Eg/Wq_obs:.3e})")
        print(f"      P3 (1st-shell V_F, Y=1)<= {W_P3_30:.3e} ({W_P3_30/Wq_obs:.3e}; W=25eV: {W_P3_25/Wq_obs:.3e})")
        print(f"      eta_eff = W_q^obs/(G_eh/n_Th) = {eta_30:.3f} [{eta_25:.3f}..{eta_36:.3f}] | R_immob(Pq=1) = {R_immob_nm:.2f} nm ({N_fu_req:.0f} f.u.)")

    # Channel P4 (empirical scaling to Schaden 2025 280 nm LIQ) and Channel P5b (bulk-concentrated transient STE)
    # on Hiraki 2024 Basso benchmark (f = 18.6e10 ph/s):
    hr = case_results["Hiraki 2024 Basso (f=18.6e10)"]
    Wq_H = hr["Wq_obs"]
    V_Basso = 0.10 * 0.05 * 0.08  # 4.0e-4 cm^3
    P_abs_W = hr["dEdt"] * e_J * V_Basso
    eta_scint = 13000.0 * 4.4 / 1.0e6  # 5.72% (pure CaF2 RT yield ~ 13,000 ph/MeV at 4.4 eV)
    P_STE_W = P_abs_W * eta_scint
    I_laser_Sch = 0.020 / (np.pi * (0.025) ** 2)  # 10.19 W/cm^2 (20 mW in 0.5 mm dia spot, Schaden 2025)
    Wq_laser_Sch = 2.0 / 618.0  # 3x reduction of tau0 = 618 s (Schaden 2025 abstract)
    I_STE_int = P_STE_W / (4.0 * np.pi * (0.05) ** 2)  # 0.650 mW/cm^2 (R = 0.5 mm)
    W_P4_nom = Wq_laser_Sch * (I_STE_int / I_laser_Sch)
    # Conservative sensitivity: 3x internal reflection trapping + 50% Schaden overlap loss (6x total):
    W_P4_cons = W_P4_nom * 6.0
    # Unphysical thermodynamic ceiling (eta_scint = 100%, 3x TIR, 50% overlap loss):
    W_P4_ceil = W_P4_cons / eta_scint

    # Channel P5b (bulk-concentrated transient STE at Th, tau_STE = 1 us at RT per Guan 2026b Fig. 3e):
    W_P5b_unit = hr["W_bud_30"]  # AT UNIT PROBABILITY P_q = 1: 4.645e-2 s^-1 = 2.88 * W_q^obs!
    tau_STE_RT = 1.0e-6  # s
    Gamma_IC_M1 = 1.0e3  # s^-1 (Morgan 2025 Eq. 19 order-of-magnitude benchmark at rho_5f ~ 0.1)
    Gamma_IC_M1E2 = 1.2e4 * 0.1 * 1.7  # 2040 s^-1 (including Bilous 2018 5f E2/M1 enhancement)
    P_IC_STE_1e3 = Gamma_IC_M1 * tau_STE_RT / (1.0 + Gamma_IC_M1 * tau_STE_RT)
    P_IC_STE_M1E2 = Gamma_IC_M1E2 * tau_STE_RT / (1.0 + Gamma_IC_M1E2 * tau_STE_RT)
    W_P5b_1e3 = P_IC_STE_1e3 * W_P5b_unit
    W_P5b_M1E2 = P_IC_STE_M1E2 * W_P5b_unit
    # Minimum IC rate required if a tau_STE = 1 us transient STE supplied 100% of Hiraki W_q^obs:
    Gamma_IC_req_P5b = (hr["eta_30"] / (1.0 - hr["eta_30"])) / tau_STE_RT

    sum_P1_P4_30 = (hr["W_P1"] + hr["W_P2_30"] + hr["W_P3_30"] + W_P4_nom) / Wq_H
    sum_P1_P4_25 = (hr["W_P1"] + hr["W_P2_25"] + hr["W_P3_25"] + W_P4_nom) / Wq_H
    sum_local_all_30 = sum_P1_P4_30 + hr["W_P5a_30"] / Wq_H
    sum_local_all_25 = sum_P1_P4_25 + hr["W_P3_25"] / Wq_H
    sum_P1_P5b_1e3 = sum_P1_P4_30 + W_P5b_1e3 / Wq_H
    sum_P1_P5b_M1E2 = sum_P1_P4_30 + W_P5b_M1E2 / Wq_H

    print(f"    P4 (internal 280 nm STE photons, empirical scaling to Schaden 2025):")
    print(f"      P_abs={P_abs_W*1e3:.3f} mW, P_STE={P_STE_W*1e6:.2f} uW, I_STE={I_STE_int*1e3:.3f} mW/cm^2 vs {I_laser_Sch:.2f} W/cm^2")
    print(f"      W_P4(nom, eta=5.72%)  = {W_P4_nom:.3e} s^-1 ({W_P4_nom/Wq_H:.3e} of obs)")
    print(f"      W_P4(3x TIR, 50% ovlp)= {W_P4_cons:.3e} s^-1 ({W_P4_cons/Wq_H:.3e} of obs)")
    print(f"      W_P4(eta=100% ceiling)= {W_P4_ceil:.3e} s^-1 ({W_P4_ceil/Wq_H:.3e} of obs)")
    print(f"    P5b (bulk-concentrated transient STE, tau_STE = 1 us):")
    print(f"      AT UNIT PROBABILITY (P_q=1): W_P5b = G_eh/n_Th = {W_P5b_unit:.4e} s^-1 = {W_P5b_unit/Wq_H:.2f}x W_q^obs (NOT excluded at P_q=1!)")
    print(f"      Required for P5b=100% obs:   P_IC >= {hr['eta_30']:.3f} => Gamma_IC >= {Gamma_IC_req_P5b:.2e} s^-1 at tau_STE=1 us")
    print(f"      Conditional (Gamma_IC=1e3):  P_q={P_IC_STE_1e3:.3e} => W_P5b <= {W_P5b_1e3:.3e} s^-1 ({W_P5b_1e3/Wq_H:.4%})")
    print(f"      Conditional (Gamma_IC=2040): P_q={P_IC_STE_M1E2:.3e} => W_P5b <= {W_P5b_M1E2:.3e} s^-1 ({W_P5b_M1E2/Wq_H:.4%})")
    print(f"    EXACT CHANNEL SUMS (Hiraki 2024 Basso, f=18.6e10):")
    print(f"      Sum P1..P4 (W_eh=30 eV / 25 eV)       = {sum_P1_P4_30:.4%} / {sum_P1_P4_25:.4%}")
    print(f"      Sum P1..P4 + P5a local (30 / 25 eV)   = {sum_local_all_30:.4%} / {sum_local_all_25:.4%}")
    print(f"      Sum P1..P4 + P5b (Gamma_IC=1e3 s^-1)  = {sum_P1_P5b_1e3:.4%} (note: 0.59%, NOT <0.4%!)")
    print(f"      Sum P1..P4 + P5b (Gamma_IC=2040 s^-1) = {sum_P1_P5b_M1E2:.4%}")

    # Consistent assertions covering ALL channels P1-P5 (no P5 omission!):
    assert abs(W_P5b_unit / Wq_H - 2.88) < 0.05, "P5b at unit probability must equal ~2.88x observed"
    assert abs(sum_P1_P4_30 - 0.00303) < 0.0001
    assert abs(sum_local_all_30 - 0.00491) < 0.0001
    assert abs(sum_P1_P5b_1e3 - 0.00591) < 0.0001, "P1..P5b at P_q=1e-3 must sum to ~0.59%"
    assert Gamma_IC_req_P5b > 5.0e5
    assert 0.28 < hr["eta_30"] < 0.42
    assert 0.74 < case_results["Guan 2026a X2 36C (Tab. S3)"]["eta_30"] < 1.08

    # =========================================================================
    # SECTION 3: ELECTRONIC STATES, IC RATE (M1+E2), AND SITE-SELECTIVE CAPTURE
    # =========================================================================
    r_O_309 = e2_4pieps0 / (eps_s_CaF2 * kB * 309.15)  # nm for Z=1
    r_O_109 = e2_4pieps0 / (eps_s_CaF2 * kB * 109.15)  # nm for Z=1
    d_ThTh = (4.0e18) ** (-1.0 / 3.0) * 1e7            # 6.30 nm
    d_S1_X2 = (0.348 * 4.0e18) ** (-1.0 / 3.0) * 1e7   # 8.96 nm

    E_CT_sites = {
        "Double F-vac [ThF6Ca12]+22": 6.19,
        "Single F-vac [ThF7Ca12]+21": 8.07,
        "Ca-vac [ThF8Ca11]+18":       10.02,
        "Site 1 [ThF8Ca12]+20":       10.39,
        "Site 2 [ThF10Ca12]+18":      11.35,
    }
    E_R = 0.50  # eV (Morgan 2025)
    Gamma_5f52 = 130.0 + 79.0   # 209 s^-1 (Bilous 2018 Table 1, E2/M1 = 0.61)
    Gamma_5f72 = 65.0 + 61.0    # 126 s^-1 (Bilous 2018 Table 1, E2/M1 = 0.94)
    Gamma_Morgan_M1 = 1.2e4 * 0.1  # 1200 s^-1 (Morgan 2025 Eq. 19 at rho_5f = 0.1)
    Gamma_Morgan_tot = Gamma_Morgan_M1 * 1.7  # 2040 s^-1

    # Hiraki 2026 Science (2509.00041) X2 site fractions (Table 1) and 405 nm LIQ (Fig. 3b inset, tau0=630 s):
    p_X2 = np.array([0.348, 0.586, 0.036, 0.030])
    tau_q_sites = np.array([105.0, 395.0, 165.0, 108.0])
    Wq_sites = 1.0 / tau_q_sites - 1.0 / 630.0
    ratio_S1_S2 = Wq_sites[0] / Wq_sites[1]

    print("\n[3] ELECTRONIC STATES, IC ENERGETICS (M1+E2), AND SITE-SELECTIVE COULOMB CAPTURE")
    print(f"    Mean Th-Th spacing (n_Th=4e18): d_Th-Th = {d_ThTh:.2f} nm (Site-1-only in X2: {d_S1_X2:.2f} nm)")
    print(f"    Onsager radius (Z=1): r_O(309 K) = {r_O_309:.2f} nm (Z=+2 Site 1: {2*r_O_309:.2f} nm), r_O(109 K) = {r_O_109:.2f} nm")
    for k, ect in E_CT_sites.items():
        eb_lo, eb_hi = 11.8 - ect, 12.1 - ect
        vb_ic_open = (ect - E_R) <= E_iso_eV
        cb_ic_kin = (E_iso_eV - eb_hi, E_iso_eV - eb_lo)
        print(f"    {k:28s}: E_CT={ect:5.2f} eV | VB->d IC open? {str(vb_ic_open):5s} | "
              f"Th3+ E_b=[{eb_lo:.2f},{eb_hi:.2f}] eV -> CB IC E_kin=[{cb_ic_kin[0]:.2f},{cb_ic_kin[1]:.2f}] eV")
    print(f"    IC rates: Bilous 5f(M1+E2) = {Gamma_5f72:.0f}-{Gamma_5f52:.0f} s^-1; "
          f"Morgan Eq.(19) M1(rho=0.1) = {Gamma_Morgan_M1:.0f} s^-1 (M1+E2 ~ {Gamma_Morgan_tot:.0f} s^-1)")
    print(f"    Site-selective 405 nm LIQ W_q ratio (Site 1 / Site 2) = {ratio_S1_S2:.2f}x")
    for k in ["Ca-vac [ThF8Ca11]+18", "Site 1 [ThF8Ca12]+20", "Site 2 [ThF10Ca12]+18"]:
        assert (E_CT_sites[k] - E_R) > E_iso_eV
        assert (E_iso_eV - (12.1 - E_CT_sites[k])) > 6.0
    assert ratio_S1_S2 > 7.0 and 2.0 * r_O_309 > d_S1_X2

    # =========================================================================
    # SECTION 4: ZERO-PARAMETER RANDALL-WILKINS TL -> AFTERGLOW BRIDGE
    # =========================================================================
    beta_heat = 0.2  # K/s (Guan 2026b Sec. V, Table III)
    tl_measured = [
        ("P1",  128.4, 25.7, 0.115),
        ("P3",  159.1, 16.1, 0.125),
        ("P5",  217.6, 22.2, 0.372),
        ("P8",  297.0, 28.3, 0.503),
        ("P11", 369.7, 32.3, 0.535),
    ]
    print("\n[4] ZERO-PARAMETER RANDALL-WILKINS TL KINETICS (Guan 2026b Table III, beta = 0.2 K/s)")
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

    _, E5, s5 = rw_params["P5"]
    _, E8, s8 = rw_params["P8"]
    tau_P5_m80 = np.exp(E5 / (kB * 193.15)) / s5
    tau_P5_m60 = np.exp(E5 / (kB * 213.15)) / s5
    tau_P8_p25 = np.exp(E8 / (kB * 298.15)) / s8
    rel_err_P8 = abs(tau_P8_p25 - 66.0) / 66.0
    print(f"    Zero-param AG checks: tau_P5(-80 C) = {tau_P5_m80:.1f} s (Fig. 6g: 600-715 s); "
          f"tau_P8(+25 C) = {tau_P8_p25:.1f} s (Fig. 6d: 66(1) s, {rel_err_P8:.1%} diff)")
    assert 600.0 < tau_P5_m80 < 750.0 and rel_err_P8 < 0.08

    # =========================================================================
    # SECTION 5: SCOPED THEOREM 1 & VALID ISOTONIC PARAMETRIC BOOTSTRAP AUDIT
    # =========================================================================
    # Verbatim Guan 2026a (2505.03852) Table S3 (9 pts) and Table S1 cryo scan (11 pts):
    T_C_tau = np.array([36.5, 36.0, -15.0, -38.0, -60.0, -80.0, -100.0, -120.0, -164.0])
    T_K_tau = T_C_tau + 273.15
    tau_obs = np.array([60.9, 45.9, 106.6, 122.0, 215.2, 139.2, 172.0, 194.2, 318.1])
    tau_err = np.array([19.5, 21.8, 34.5, 36.0, 57.4, 48.3, 70.0, 82.3, 64.6])

    T_C_N0 = np.array([-50, -60, -70, -80, -90, -100, -110, -120, -130, -140, -150], dtype=float)
    T_K_N0 = T_C_N0 + 273.15
    N0_obs = np.array([62.4, 65.6, 55.2, 44.2, 46.1, 52.3, 59.8, 65.04, 79.4, 102.6, 113.4])
    N0_err = np.array([5.6, 5.8, 6.2, 6.2, 6.6, 7.2, 8.2, 10.0, 12.1, 13.8, 15.4])

    epsR_overlaps = []
    for tc, n0 in zip(T_C_N0, N0_obs):
        idx = np.where(np.isclose(T_C_tau, tc, atol=0.5))[0]
        if len(idx) == 1:
            tv = tau_obs[idx[0]]
            epsR_overlaps.append(n0 / (tv * (1.0 - np.exp(-900.0 / tv))))
    epsR_overlaps = np.array(epsR_overlaps)

    # 5a. Numerical verification of Theorem 1 (steady state of specific T-independent c_i, R_0, alpha, G model):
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

    rng = np.random.default_rng(2026)
    T_grid_mono = np.linspace(110.0, 320.0, 43)
    for _ in range(50):
        M_i = 10.0 ** rng.uniform(0.5, 3.5, size=11)
        c_i = 10.0 ** rng.uniform(-3.0, 0.0, size=11)
        R0 = 10.0 ** rng.uniform(-1.0, 1.0)
        alpha = 10.0 ** rng.uniform(-3.0, 0.0)
        G = 10.0 ** rng.uniform(-1.0, 2.0)
        ne_prev, S_prev = -1.0, 1e99
        for tk in T_grid_mono:
            gams = ss_11 * np.exp(-Es_11 / (kB * tk))
            ne_star = brentq(lambda ne: (R0 + alpha * np.sum(M_i * c_i * ne / (c_i * ne + gams))) * ne - G,
                             1e-12, G / R0 * 2.0 + 1.0, rtol=1e-12)
            S_star = np.sum(M_i * c_i * ne_star / (c_i * ne_star + gams))
            assert ne_star >= ne_prev - 1e-11 and S_star <= S_prev + 1e-9
            ne_prev, S_prev = ne_star, S_star

    # 5b. Scope boundary demonstration: transient 1-electron-trap with a thermally activated capture barrier
    # c(T) = c0 * exp(-E_cap / kT) CAN produce a transient dip in mean n_e(T) during t_pump = 900 s!
    def mean_ne_transient_barrier(T_K, E_cap=0.25, c0=2.0e6, M_cap=500.0, E_detrap=0.50, s_detrap=5.0e6):
        cT = c0 * np.exp(-E_cap / (kB * T_K))
        gT = s_detrap * np.exp(-E_detrap / (kB * T_K))
        def rhs(t, m):
            n = (1.0 + gT * m[0]) / (1.0 + cT * (M_cap - m[0]))
            return [cT * (M_cap - m[0]) * n - gT * m[0]]
        ts = np.linspace(0.0, 900.0, 91)
        sol = solve_ivp(rhs, [0.0, 900.0], [0.0], t_eval=ts, method="BDF", rtol=1e-6, atol=1e-9)
        ms = sol.y[0]
        ns = (1.0 + gT * ms) / (1.0 + cT * (M_cap - ms))
        return float(np.mean(ns))

    ne_tr_m80 = mean_ne_transient_barrier(193.15)
    ne_tr_m60 = mean_ne_transient_barrier(213.15)
    assert ne_tr_m60 < ne_tr_m80, "Scope-boundary check: thermally activated capture barrier produces transient dip!"

    # 5c. Exact PAVA isotonic regression + parametric bootstrap on 11-pt N0(T), 9-pt tau_ir(T), and joint 20-pt dataset
    w_N0 = 1.0 / (N0_err ** 2)
    fit_iso_N0, nb_N0 = pava_nondecreasing(N0_obs, w_N0)
    chi2_iso_N0 = float(np.sum(((N0_obs - fit_iso_N0) / N0_err) ** 2))
    fit_const_N0 = np.full_like(N0_obs, np.sum(w_N0 * N0_obs) / np.sum(w_N0))

    # Parametric bootstrap (N = 20,000) under isotonic MLE null and least-favorable flat null:
    N_boot_11 = 20000
    rng_b = np.random.default_rng(42)
    c2_boot_mle = np.empty(N_boot_11)
    c2_boot_flat = np.empty(N_boot_11)
    for k in range(N_boot_11):
        y1 = fit_iso_N0 + rng_b.normal(0.0, N0_err)
        f1, _ = pava_nondecreasing(y1, w_N0)
        c2_boot_mle[k] = np.sum(((y1 - f1) / N0_err) ** 2)
        y2 = fit_const_N0 + rng_b.normal(0.0, N0_err)
        f2, _ = pava_nondecreasing(y2, w_N0)
        c2_boot_flat[k] = np.sum(((y2 - f2) / N0_err) ** 2)
    p_iso_mle = float(np.mean(c2_boot_mle >= chi2_iso_N0))
    p_iso_flat = float(np.mean(c2_boot_flat >= chi2_iso_N0))

    # Post-hoc max-z look-elsewhere audit (N = 10,000, vectorized):
    Z_mat, Z_pairs = max_warm_minus_cold_z_matrix(N0_err)
    z_obs_all = Z_mat @ N0_obs
    idx_best = int(np.argmax(z_obs_all))
    z_max_obs, pair_obs = float(z_obs_all[idx_best]), Z_pairs[idx_best]
    N_boot_z = 10000
    Y_z_mle = fit_iso_N0 + rng_b.normal(0.0, N0_err, size=(N_boot_z, len(N0_obs)))
    Y_z_flat = fit_const_N0 + rng_b.normal(0.0, N0_err, size=(N_boot_z, len(N0_obs)))
    z_boot_mle = np.max(Y_z_mle @ Z_mat.T, axis=1)
    z_boot_flat = np.max(Y_z_flat @ Z_mat.T, axis=1)
    p_z_mle = float(np.mean(z_boot_mle >= z_max_obs))
    p_z_flat = float(np.mean(z_boot_flat >= z_max_obs))

    # 9-pt tau_ir(T) PAVA isotonic fit + bootstrap:
    w_tau = 1.0 / (tau_err ** 2)
    fit_iso_tau, nb_tau = pava_nondecreasing(tau_obs, w_tau)
    chi2_iso_tau = float(np.sum(((tau_obs - fit_iso_tau) / tau_err) ** 2))
    c2_boot_tau = np.array([
        np.sum(((y - pava_nondecreasing(y, w_tau)[0]) / tau_err) ** 2)
        for y in (fit_iso_tau + rng_b.normal(0.0, tau_err, size=(10000, len(tau_obs))))
    ])
    p_iso_tau = float(np.mean(c2_boot_tau >= chi2_iso_tau))

    # Joint 20-pt nonparametric monotone fit (16 unique T descending, common epsR) + parametric bootstrap (N = 1000):
    T_all = np.unique(np.concatenate([T_C_tau, T_C_N0]))[::-1]
    idx_tau = np.array([np.where(T_all == t)[0][0] for t in T_C_tau])
    idx_N0 = np.array([np.where(T_all == t)[0][0] for t in T_C_N0])

    def joint_monotone_fit(t_data, n_data):
        t_at = [[] for _ in range(len(T_all))]
        n_at = [[] for _ in range(len(T_all))]
        for k, i in enumerate(idx_tau):
            t_at[i].append((t_data[k], tau_err[k]))
        for k, i in enumerate(idx_N0):
            n_at[i].append((n_data[k], N0_err[k]))

        def eval_er(er):
            def block_opt(s, e):
                ts = [x for m in range(s, e + 1) for x in t_at[m]]
                ns = [x for m in range(s, e + 1) for x in n_at[m]]
                if not ns:
                    w = sum(1.0 / err ** 2 for _, err in ts)
                    val = min(max(sum(v / err ** 2 for v, err in ts) / w, 1.0), 641.0)
                    return val, sum(((v - val) / err) ** 2 for v, err in ts)
                if not ts:
                    w = sum(1.0 / err ** 2 for _, err in ns)
                    g_tgt = (sum(v / err ** 2 for v, err in ns) / w) / er
                    g_max = 641.0 * (1.0 - np.exp(-900.0 / 641.0))
                    if g_tgt <= 1.0:
                        val = 1.0
                    elif g_tgt >= g_max:
                        val = 641.0
                    else:
                        val = max(1.0, min(641.0, g_tgt * 1.1))
                        for _ in range(8):
                            e9 = np.exp(-900.0 / val)
                            gv = val * (1.0 - e9)
                            gp = 1.0 - e9 * (1.0 + 900.0 / val)
                            val = max(1.0, min(641.0, val - (gv - g_tgt) / gp))
                    gv = val * (1.0 - np.exp(-900.0 / val))
                    return val, sum(((v - er * gv) / err) ** 2 for v, err in ns)

                def f_blk(tau):
                    gv = tau * (1.0 - np.exp(-900.0 / tau))
                    return (sum(((v - tau) / err) ** 2 for v, err in ts)
                            + sum(((v - er * gv) / err) ** 2 for v, err in ns))
                r = minimize_scalar(f_blk, bounds=(1.0, 641.0), method="bounded", options={"xatol": 1e-2})
                return float(r.x), float(r.fun)

            blocks = []
            for m in range(len(T_all)):
                val, c2 = block_opt(m, m)
                blocks.append([m, m, val, c2])
                while len(blocks) >= 2 and blocks[-2][2] > blocks[-1][2]:
                    b2 = blocks.pop()
                    b1 = blocks.pop()
                    val, c2 = block_opt(b1[0], b2[1])
                    blocks.append([b1[0], b2[1], val, c2])
            return sum(b[3] for b in blocks), blocks

        r_er = minimize_scalar(lambda er: eval_er(er)[0], bounds=(0.15, 0.80), method="bounded", options={"xatol": 1e-3})
        c2, blks = eval_er(float(r_er.x))
        taus = np.empty(len(T_all))
        for s, e, val, _ in blks:
            taus[s:e + 1] = val
        return float(c2), float(r_er.x), taus

    chi2_iso_joint, er_iso_joint, taus_iso_joint = joint_monotone_fit(tau_obs, N0_obs)
    tt_j = taus_iso_joint[idx_tau]
    tn_j = taus_iso_joint[idx_N0]
    n0_j = er_iso_joint * tn_j * (1.0 - np.exp(-900.0 / tn_j))
    N_boot_j = 1000
    c2_boot_joint = np.array([
        joint_monotone_fit(tt_j + rng_b.normal(0.0, tau_err), n0_j + rng_b.normal(0.0, N0_err))[0]
        for _ in range(N_boot_j)
    ])
    p_iso_joint = float(np.mean(c2_boot_joint >= chi2_iso_joint))

    print("\n[5] SCOPED THEOREM 1 & VALID ISOTONIC PARAMETRIC BOOTSTRAP AUDIT")
    print(f"    Overlapping cryo eps*R (-60,-80,-100,-120 C): {np.round(epsR_overlaps, 3)} -> mean = {np.mean(epsR_overlaps):.3f} +/- {np.std(epsR_overlaps):.3f} cts/s")
    print("    Theorem 1 steady-state monotonicity verified across 50 random 11-trap sets (0 violations).")
    print(f"    Scope-boundary check (transient 1-e-trap with E_cap=0.25 eV): <n_e(-80C)>={ne_tr_m80:.4f} > <n_e(-60C)>={ne_tr_m60:.4f} (dip possible outside Thm 1 scope!)")
    print(f"    11-pt N0(T) weighted PAVA isotonic fit: chi2_iso = {chi2_iso_N0:.2f} ({nb_N0} blocks)")
    print(f"      Parametric bootstrap (N={N_boot_11}): p = {p_iso_mle:.4f} (isotonic MLE null), p = {p_iso_flat:.4f} (least-favorable flat null)")
    print(f"    Look-elsewhere max warm-vs-cold dip: z_max = {z_max_obs:.3f} at indices {pair_obs} ((-50,-60C) vs (-80,-90C))")
    print(f"      Look-elsewhere corrected p (N={N_boot_z}): p = {p_z_mle:.4f} (isotonic MLE null), p = {p_z_flat:.4f} (flat null)")
    print(f"    9-pt tau_ir(T) weighted PAVA isotonic fit: chi2_iso = {chi2_iso_tau:.2f} ({nb_tau} blocks), bootstrap p = {p_iso_tau:.4f}")
    print(f"    Joint 20-pt nonparametric monotone fit: chi2_iso,joint = {chi2_iso_joint:.2f} (epsR={er_iso_joint:.3f}), bootstrap p = {p_iso_joint:.4f} (N={N_boot_j})")
    print("    -> HONEST VERDICT: Current yield & joint datasets do NOT reject a general monotone curve at 95% CL!")

    assert abs(chi2_iso_N0 - 10.08) < 0.02
    assert 0.05 < p_iso_mle < 0.08 and 0.23 < p_iso_flat < 0.28
    assert p_z_flat > 0.05, "Look-elsewhere corrected max-dip test does not reject flat monotone null at 95% CL"
    assert abs(chi2_iso_joint - 11.66) < 0.05 and p_iso_joint > 0.20

    # =========================================================================
    # SECTION 6: CROSS-PLATFORM Ea & JOINT 20-POINT MODEL COMPARISON
    # =========================================================================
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

    def solve_ne_etrap_ss(T_K, g_esc, K, x0, E):
        """Exact steady-state solution of (1 + K * n / (n + x_c)) * n = g_esc (Theorem 1 monotone)."""
        xc = x0 * np.exp(-E / (kB * T_K))
        a = 1.0 + K
        b = xc - g_esc
        c = -g_esc * xc
        return (-b + np.sqrt(b * b - 4.0 * a * c)) / (2.0 * a)

    def pm_frac_transient(T_K, eta_h, t_pump=900.0):
        g5 = s5 * np.exp(-E5 / (kB * T_K))
        x = (1.0 - eta_h) * g5 * t_pump
        phi = np.where(x < 1e-7, 1.0 - 0.5 * x, (1.0 - np.exp(-x)) / x)
        return 1.0 - eta_h * phi

    # Refit Guan 2026a Table S3 alone:
    popt_G, pcov_G = curve_fit(lambda T, b, Ea: tau0_JILA / (1.0 + b * np.exp(-Ea / (kB * T))),
                               T_K_tau, tau_obs, sigma=tau_err, absolute_sigma=True, p0=[28.0, 0.033])
    perr_G = np.sqrt(np.diag(pcov_G))

    # Refit Schaden 2025 Fig. 4 C10 148 nm LIQ (exact vector-extracted coordinates from F4_tau_vs_T_fit_all.pdf):
    T_c10 = np.array([98.0, 123.0, 148.0, 173.0, 193.0, 223.0, 253.0, 293.0, 323.0])
    tau_c10 = np.array([572.12, 517.07, 401.83, 378.55, 368.43, 358.16, 344.54, 206.82, 216.29])
    err_c10 = np.array([56.50, 60.56, 51.76, 54.34, 54.34, 54.66, 53.83, 50.40, 50.57])
    popt_Sch, pcov_Sch = curve_fit(lambda T, b, Ea: 618.0 / (1.0 + b * np.exp(-Ea / (kB * T))),
                                   T_c10, tau_c10, sigma=err_c10, absolute_sigma=True, p0=[5.5, 0.034])
    perr_Sch = np.sqrt(np.diag(pcov_Sch))
    Ea_Sch = float(popt_Sch[1])
    z_Ea_diff = abs(popt_Sch[1] - popt_G[1]) / np.hypot(perr_Sch[1], perr_G[1])

    N_tot = len(tau_obs) + len(N0_obs)

    # M0: Monotonic single-Arrhenius (Guan Eq. 3, 3 params)
    def loss_M0(p):
        b, Ea, er = p
        if b <= 0 or Ea <= 0 or er <= 0:
            return 1e12
        tt = tau0_JILA / (1.0 + b * np.exp(-Ea / (kB * T_K_tau)))
        tn = tau0_JILA / (1.0 + b * np.exp(-Ea / (kB * T_K_N0)))
        np_ = er * tn * (1.0 - np.exp(-900.0 / tn))
        return np.sum(((tau_obs - tt) / tau_err) ** 2) + np.sum(((N0_obs - np_) / N0_err) ** 2)
    r_M0 = minimize(loss_M0, [20.0, 0.025, 0.44], method="Nelder-Mead", options={"maxiter": 20000})

    # M0a / M0b / M0c: Strictly monotonic steady-state 1-electron-trap models (obeying Theorem 1!) + fixed Triplet STE:
    def fit_monotone_etrap(E_fix=None):
        def loss_fn(p):
            if E_fix is None:
                lg0, lK, T_tr, E, a_tr, er = p
            else:
                lg0, lK, T_tr, a_tr, er = p
                E = E_fix
            if (a_tr < 0 or a_tr > 200 or er <= 0.05 or E < 0.02 or E > 1.5
                    or T_tr < 80 or T_tr > 300 or lg0 < -5 or lg0 > 1 or lK < -2 or lK > 4):
                return 1e12
            g0, K = 10.0 ** lg0, 10.0 ** lK
            x0 = g0 * np.exp(E / (kB * T_tr))
            Wt = solve_ne_etrap_ss(T_K_tau, g0 * (1.0 + a_tr * (1.0 - p_trip(T_K_tau))), K, x0, E)
            Wn = solve_ne_etrap_ss(T_K_N0,  g0 * (1.0 + a_tr * (1.0 - p_trip(T_K_N0))),  K, x0, E)
            tt = 1.0 / (W0_JILA + Wt)
            tn = 1.0 / (W0_JILA + Wn)
            np_ = er * tn * (1.0 - np.exp(-900.0 / tn))
            return np.sum(((tau_obs - tt) / tau_err) ** 2) + np.sum(((N0_obs - np_) / N0_err) ** 2)
        best = 1e9
        best_r = None
        for T0 in [110.0, 140.0, 170.0]:
            p0 = [-2.2, 0.5, T0, 0.30, 3.0, 0.38] if E_fix is None else [-2.2, 1.0, T0, 3.0, 0.40]
            r = minimize(loss_fn, p0, method="Powell", options={"maxiter": 20000})
            r = minimize(loss_fn, r.x, method="Nelder-Mead", options={"maxiter": 20000})
            if r.fun < best:
                best, best_r = r.fun, r
        return best_r

    r_M0a = fit_monotone_etrap(0.125)  # P3 fixed (0.125 eV) + Triplet STE (5p)
    r_M0b = fit_monotone_etrap(0.115)  # P1 fixed (0.115 eV) + Triplet STE (5p)
    r_M0c = fit_monotone_etrap(None)   # Free E_t + Triplet STE (6p)

    # M1: Steady-State SK (P5 + STE fixed, A_Th = 1, 4p)
    def loss_M1(p):
        lg0, a_s, lK2, er = p
        if a_s < 0 or er <= 0 or lg0 < -8 or lK2 < -6:
            return 1e12
        g0, K2 = 10.0 ** lg0, 10.0 ** lK2
        Wt = solve_x_SK(T_K_tau, g0 * (1.0 + a_s * ste_dissoc(T_K_tau)), K2)
        Wn = solve_x_SK(T_K_N0,  g0 * (1.0 + a_s * ste_dissoc(T_K_N0)),  K2)
        tt = 1.0 / (W0_JILA + Wt)
        tn = 1.0 / (W0_JILA + Wn)
        np_ = er * tn * (1.0 - np.exp(-900.0 / tn))
        return np.sum(((tau_obs - tt) / tau_err) ** 2) + np.sum(((N0_obs - np_) / N0_err) ** 2)
    r_M1 = minimize(loss_M1, [-4.0, 200.0, -2.0, 0.40], method="Nelder-Mead", options={"maxiter": 30000})

    # M2: Steady-State SK (P5 + Triplet STE + Schaden Ea_Sch ALL FIXED, 5p, 0 fitted Ea)
    def loss_M2(p):
        lg0, lK2, lA, a_tr, er = p
        if a_tr < 0 or a_tr > 20 or er <= 0 or lg0 < -8 or lK2 < -6:
            return 1e12
        g0, K2, A = 10.0 ** lg0, 10.0 ** lK2, 10.0 ** lA
        Wt = A * np.exp(-Ea_Sch / (kB * T_K_tau)) * solve_x_SK(T_K_tau, g0 * (1.0 + a_tr * (1.0 - p_trip(T_K_tau))), K2)
        Wn = A * np.exp(-Ea_Sch / (kB * T_K_N0))  * solve_x_SK(T_K_N0,  g0 * (1.0 + a_tr * (1.0 - p_trip(T_K_N0))),  K2)
        tt = 1.0 / (W0_JILA + Wt)
        tn = 1.0 / (W0_JILA + Wn)
        np_ = er * tn * (1.0 - np.exp(-900.0 / tn))
        return np.sum(((tau_obs - tt) / tau_err) ** 2) + np.sum(((N0_obs - np_) / N0_err) ** 2)
    r_M2 = minimize(loss_M2, [-3.0, -2.4, 1.3, 2.5, 0.42], method="Nelder-Mead", options={"maxiter": 30000})

    # M3: Steady-State SK (P5 fixed + free Ea, no STE, 5p)
    def loss_M3(p):
        lg0, lK2, lA, Ea, er = p
        if Ea < 0 or Ea > 0.2 or er <= 0 or lg0 < -8 or lK2 < -6:
            return 1e12
        g0, K2, A = 10.0 ** lg0, 10.0 ** lK2, 10.0 ** lA
        Wt = A * np.exp(-Ea / (kB * T_K_tau)) * solve_x_SK(T_K_tau, g0, K2)
        Wn = A * np.exp(-Ea / (kB * T_K_N0))  * solve_x_SK(T_K_N0,  g0, K2)
        tt = 1.0 / (W0_JILA + Wt)
        tn = 1.0 / (W0_JILA + Wn)
        np_ = er * tn * (1.0 - np.exp(-900.0 / tn))
        return np.sum(((tau_obs - tt) / tau_err) ** 2) + np.sum(((N0_obs - np_) / N0_err) ** 2)
    r_M3 = minimize(loss_M3, [-3.3, -2.5, 2.2, 0.048, 0.48], method="Nelder-Mead", options={"maxiter": 30000})

    # M4: Transient Hole-Trap P5 + STE fixed (4p)
    def loss_M4(p):
        b0, a_s, er, eh = p
        if b0 <= 0 or a_s < 0 or er <= 0 or not (0.01 < eh < 0.995):
            return 1e12
        Wt = W0_JILA * b0 * (1.0 + a_s * ste_dissoc(T_K_tau)) / pm_frac_transient(T_K_tau, eh, 900.0)
        Wn = W0_JILA * b0 * (1.0 + a_s * ste_dissoc(T_K_N0))  / pm_frac_transient(T_K_N0,  eh, 900.0)
        tt = 1.0 / (W0_JILA + Wt)
        tn = 1.0 / (W0_JILA + Wn)
        np_ = er * tn * (1.0 - np.exp(-900.0 / tn))
        return np.sum(((tau_obs - tt) / tau_err) ** 2) + np.sum(((N0_obs - np_) / N0_err) ** 2)
    r_M4 = minimize(loss_M4, [0.32, 75.0, 0.39, 0.59], method="Nelder-Mead", options={"maxiter": 30000})

    # M5: Steady-State SK + Quantum Multiphonon capture via CaF2 TO phonon (32 meV, 5p)
    hw_TO = 0.032
    def kTe_TO(T_K):
        return 0.5 * hw_TO / np.tanh(hw_TO / (2.0 * kB * T_K))

    def loss_M5(p):
        lg0, lK2, lA, EB, er = p
        if EB < 0 or EB > 1.0 or er <= 0 or lg0 < -8 or lK2 < -6:
            return 1e12
        g0, K2, A = 10.0 ** lg0, 10.0 ** lK2, 10.0 ** lA
        Wt = A * np.exp(-EB / kTe_TO(T_K_tau)) * solve_x_SK(T_K_tau, g0, K2)
        Wn = A * np.exp(-EB / kTe_TO(T_K_N0))  * solve_x_SK(T_K_N0,  g0, K2)
        tt = 1.0 / (W0_JILA + Wt)
        tn = 1.0 / (W0_JILA + Wn)
        np_ = er * tn * (1.0 - np.exp(-900.0 / tn))
        return np.sum(((tau_obs - tt) / tau_err) ** 2) + np.sum(((N0_obs - np_) / N0_err) ** 2)
    r_M5 = minimize(loss_M5, [-3.0, -2.5, 3.0, 0.17, 0.45], method="Nelder-Mead", options={"maxiter": 30000})

    print("\n[6] CROSS-PLATFORM Ea & JOINT 20-POINT MODEL COMPARISON (MONOTONE vs. TWO-CARRIER SK)")
    print(f"    Guan 2026a Table S3 Arrhenius refit:      beta = {popt_G[0]:.2f} +/- {perr_G[0]:.2f}, Ea = {popt_G[1]:.4f} +/- {perr_G[1]:.4f} eV")
    print(f"    Schaden 2025 Fig. 4 C10 148 nm LIQ refit: beta = {popt_Sch[0]:.2f} +/- {perr_Sch[0]:.2f}, Ea = {popt_Sch[1]:.4f} +/- {perr_Sch[1]:.4f} eV (diff: {z_Ea_diff:.2f} sigma)")
    models = [
        ("M0:  Monotone single-Arrhenius (Guan Eq.3)", r_M0.fun, 3),
        ("M0a: Monotone 1-e-trap (P3 fixed) + TripSTE", r_M0a.fun, 5),
        ("M0b: Monotone 1-e-trap (P1 fixed) + TripSTE", r_M0b.fun, 5),
        ("M0c: Monotone 1-e-trap (free E_t) + TripSTE", r_M0c.fun, 6),
        ("M1:  Steady-State SK (P5+STE fixed, A_Th=1)", r_M1.fun, 4),
        ("M2:  Steady-State SK (P5+TripSTE+LIQ Ea fix)", r_M2.fun, 5),
        ("M3:  Steady-State SK (P5 fixed + free Ea)", r_M3.fun, 5),
        ("M4:  Transient Hole-Trap P5 + STE fixed", r_M4.fun, 4),
        ("M5:  Steady-State SK + QMP (CaF2 TO 32 meV)", r_M5.fun, 5),
    ]
    for name, c2, k in models:
        dof = N_tot - k
        pval = chi2_dist.sf(c2, dof)
        aic = c2 + 2 * k
        bic = c2 + k * np.log(N_tot)
        print(f"    {name:45s}: chi2={c2:5.2f}/{dof:2d} (p={pval:.4f}), AIC={aic:5.2f}, BIC={bic:5.2f}")

    lg0_2, lK2_2, lA_2, atr_2, er_2 = r_M2.x
    g0_2, K2_2, A_2 = 10.0 ** lg0_2, 10.0 ** lK2_2, 10.0 ** lA_2
    r_M2_fix = minimize(lambda p: loss_M2([p[0], p[1], p[2], p[3], 0.318]),
                        [-3.0, -2.4, 1.3, 2.5], method="Nelder-Mead", options={"maxiter": 30000})
    print(f"    M2 params (0 fitted Ea): g0={g0_2:.3e} s^-1, K2={K2_2:.3e} s^-1, A_Th={A_2:.2f}, alpha_trip={atr_2:.2f}, epsR={er_2:.3f}")
    print(f"    M2 fixed epsR=0.318 check: chi2={r_M2_fix.fun:.2f}/16 (p={chi2_dist.sf(r_M2_fix.fun, 16):.4f})")
    print(f"    M5 params (CaF2 TO 32 meV): E_B={r_M5.x[3]:.3f} eV -> implied E_b = 0.5 + sqrt(2*E_B) = {0.5 + np.sqrt(2.0*r_M5.x[3]):.2f} eV below CBM")

    # Flux-shift falsifiable prediction in M2:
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

    assert z_Ea_diff < 0.2
    assert r_M0b.fun < 20.0 and chi2_dist.sf(r_M0b.fun, 15) > 0.15  # Monotone pure e-trap IS acceptable!
    assert r_M2.fun < 8.0 and r_M2_fix.fun < 14.0
    assert (r_M0b.fun - r_M2.fun) > 10.0  # BIC preference for M2 over equal-complexity monotone P1+STE
    assert shifts[3.0][0] - shifts[1.0][0] > 8.0

    # =========================================================================
    # SECTION 7: INTERNAL X2 FLUX-SLOPE DISCREPANCY, SUBLINEAR RECOMBINATION & 4-SITE X2
    # =========================================================================
    b_yield, b_yield_err = 1.5e-4, 0.4e-4
    f_guan = 16.7
    tau_pred_byield = 1.0 / (W0_JILA + b_yield * f_guan)

    # Verbatim Guan 2026a Table S2 (12 points at 36 C):
    t_tab2 = np.array([5, 10, 20, 30, 40, 50, 60, 80, 100, 150, 300, 600], dtype=float)
    N0_tab2 = np.array([4.4, 20.4, 14.4, 17.4, 22.1, 28.6, 17.2, 40.4, 40.5, 42.3, 40.1, 41.3])
    e_tab2 = np.array([5.6, 5.8, 5.9, 6.0, 5.9, 6.0, 6.1, 6.1, 6.1, 6.1, 6.1, 6.2])
    p_bu, c_bu = curve_fit(lambda t, A, tau: A * (1.0 - np.exp(-t / tau)), t_tab2, N0_tab2,
                           sigma=e_tab2, absolute_sigma=True, p0=[42.0, 50.0])
    tau_bu_36, tau_bu_36_err = float(p_bu[1]), float(np.sqrt(c_bu[1, 1]))

    w_t3 = 1.0 / 19.5 ** 2 + 1.0 / 21.8 ** 2
    tau_t3_36 = (60.9 / 19.5 ** 2 + 45.9 / 21.8 ** 2) / w_t3
    tau_t3_36_err = 1.0 / np.sqrt(w_t3)

    b_fig2a = (1.0 / 98.0 - W0_JILA) / f_guan
    b_fig2a_err = (25.0 / 98.0 ** 2) / f_guan
    b_tab2 = (1.0 / tau_bu_36 - W0_JILA) / f_guan
    b_tab2_err = (tau_bu_36_err / tau_bu_36 ** 2) / f_guan
    b_tab3 = (1.0 / tau_t3_36 - W0_JILA) / f_guan
    b_tab3_err = (tau_t3_36_err / tau_t3_36 ** 2) / f_guan

    z_tab2 = (b_tab2 - b_yield) / np.hypot(b_tab2_err, b_yield_err)
    z_tab3 = (b_tab3 - b_yield) / np.hypot(b_tab3_err, b_yield_err)
    z_fig2a = (b_fig2a - b_yield) / np.hypot(b_fig2a_err, b_yield_err)

    # Exact vector-extracted Guan 2026a Fig. 2(b) points (X2 crystal ONLY — no Basso spot-size mixing!):
    f_G = np.array([8.90, 18.60, 95.30])
    N0_G = np.array([44.60, 62.10, 87.46])
    e_G = np.array([3.00, 2.50, 10.44])

    # Bandwidth-matched two-point ratio (8.90 vs 18.60 x10^10 ph/s, both sigma_X = 13.4 meV):
    rat_obs = N0_G[1] / N0_G[0]
    rat_err = rat_obs * np.hypot(e_G[1] / N0_G[1], e_G[0] / N0_G[0])
    rat_lin_t3 = (f_G[1] / (W0_JILA + b_tab3 * f_G[1])) / (f_G[0] / (W0_JILA + b_tab3 * f_G[0]))
    z_rat_2pt = (rat_obs - rat_lin_t3) / rat_err

    # Internal X2 linear vs. sublinear fits (Fig. 2b + X2 lifetime at f=16.7):
    x2_flux_fits = {}
    for lbl, tv, ev in [("Tab. S2 buildup (47.7+/-11.3 s)", tau_bu_36, tau_bu_36_err),
                        ("Tab. S3 36C avg (54.2+/-14.5 s)", tau_t3_36, tau_t3_36_err),
                        ("Fig. 2a active (98.0+/-25.0 s)",  98.0, 25.0)]:
        def l_lin(p):
            ea, b = p
            if ea <= 0 or b <= 0:
                return 1e12
            return np.sum(((N0_G - ea * f_G / (W0_JILA + b * f_G)) / e_G) ** 2) + ((tv - 1.0 / (W0_JILA + b * f_guan)) / ev) ** 2

        def l_sub(p):
            ea, b, a = p
            if ea <= 0 or b <= 0 or not (0.2 < a < 1.5):
                return 1e12
            return np.sum(((N0_G - ea * f_G / (W0_JILA + b * (f_G ** a))) / e_G) ** 2) + ((tv - 1.0 / (W0_JILA + b * (f_guan ** a))) / ev) ** 2

        rl = minimize(l_lin, [0.04, 6e-4], method="Nelder-Mead", options={"maxiter": 20000})
        rs = minimize(l_sub, [0.06, 1.5e-3, 0.76], method="Nelder-Mead", options={"maxiter": 20000})
        x2_flux_fits[lbl] = (rl.fun, rs.fun, rs.x[2], rl.fun - rs.fun)

    # Separate check on Hiraki 2024 Basso Fig. 4 alone (A = 0.50 mm^2):
    f_H = np.array([9.0, 18.6, 95.0])
    QF_H = np.array([7.1, 11.4, 50.5])
    eQF_H = np.array([1.3, 1.7, 13.5])
    rHl = minimize(lambda p: 1e12 if p[0] <= 0 else np.sum(((QF_H - (1.0 + p[0] * f_H / W0_Hiraki)) / eQF_H) ** 2), [8e-4], method="Nelder-Mead")
    rHs = minimize(lambda p: 1e12 if (p[0] <= 0 or not 0.2 < p[1] < 1.5) else np.sum(((QF_H - (1.0 + p[0] * (f_H ** p[1]) / W0_Hiraki)) / eQF_H) ** 2), [1e-3, 0.88], method="Nelder-Mead")

    # 4-site X2 enrichment after 300 s pumping (Hiraki 2026 Science Table 1 & Fig. 3b ratios):
    rel_s = Wq_sites / Wq_sites[1]
    Wq2_rep = 0.008  # s^-1
    W_s = W0_JILA + Wq2_rep * rel_s
    N_300 = (p_X2 / W_s) * (1.0 - np.exp(-W_s * 300.0))
    frac_S2_300 = N_300[1] / np.sum(N_300)
    t_aq = np.array([0, 10, 20, 40, 60, 90, 120, 180, 240], dtype=float)
    N_bu_4 = np.array([np.sum((p_X2 / W_s) * (1.0 - np.exp(-W_s * t))) for t in t_tab2])
    N_aq_4 = np.array([np.sum(N_300 * np.exp(-W_s * t)) for t in t_aq])
    tau_bu_4 = curve_fit(lambda t, A, tau: A * (1.0 - np.exp(-t / tau)), t_tab2, N_bu_4, p0=[N_bu_4[-1], 80.0])[0][1]
    tau_aq_4 = curve_fit(lambda t, A, tau: A * np.exp(-t / tau), t_aq, N_aq_4, p0=[N_aq_4[0], 95.0])[0][1]

    print("\n[7] INTERNAL GUAN X2 FLUX-SLOPE DISCREPANCY, SUBLINEAR RECOMBINATION & 4-SITE ENRICHMENT")
    print(f"    Guan Eq.(2) b_yield = {b_yield*1e4:.2f}+/-{b_yield_err*1e4:.2f}e-4 -> predicts tau_ir(16.7) = {tau_pred_byield:.1f} s")
    print(f"    Guan Tab. S2 buildup (36C): tau_ir = {tau_bu_36:.1f}+/-{tau_bu_36_err:.1f} s -> b = {b_tab2*1e4:.2f}+/-{b_tab2_err*1e4:.2f}e-4 ({b_tab2/b_yield:.2f}x, {z_tab2:.2f} sigma)")
    print(f"    Guan Tab. S3 (36C avg):     tau_ir = {tau_t3_36:.1f}+/-{tau_t3_36_err:.1f} s -> b = {b_tab3*1e4:.2f}+/-{b_tab3_err*1e4:.2f}e-4 ({b_tab3/b_yield:.2f}x, {z_tab3:.2f} sigma)")
    print(f"    Guan Fig. 2a active quench: tau_ir = 98.0+/-25.0 s -> b = {b_fig2a*1e4:.2f}+/-{b_fig2a_err*1e4:.2f}e-4 ({b_fig2a/b_yield:.2f}x, {z_fig2a:.2f} sigma)")
    print(f"    Bandwidth-matched 2-pt ratio N0(18.6)/N0(8.9) = {rat_obs:.3f}+/-{rat_err:.3f} vs linear Tab.S3 pred {rat_lin_t3:.3f} ({z_rat_2pt:.2f} sigma)")
    for lbl, (cl, cs, al, dc) in x2_flux_fits.items():
        print(f"    X2-only fit [{lbl}]: linear chi2={cl:.2f}/2 -> sublinear chi2={cs:.2f}/1 (alpha={al:.3f}, Dchi2={dc:.2f})")
    print(f"    Hiraki 2024 Basso Fig. 4 alone (A=0.50 mm^2): linear chi2={rHl.fun:.2f}/2 (b={rHl.x[0]*1e4:.2f}e-4), sublinear chi2={rHs.fun:.2f}/1 (alpha={rHs.x[1]:.3f})")
    print(f"    4-site X2 enrichment after 300s pump: Site-2 share rises from 58.6% -> {frac_S2_300:.1%}; tau_active/tau_buildup = {tau_aq_4/tau_bu_4:.2f}")

    assert z_tab2 > 3.0
    assert x2_flux_fits["Tab. S2 buildup (47.7+/-11.3 s)"][0] > 17.0
    assert x2_flux_fits["Tab. S2 buildup (47.7+/-11.3 s)"][1] < 2.5
    assert 0.70 < x2_flux_fits["Tab. S2 buildup (47.7+/-11.3 s)"][2] < 0.80
    assert frac_S2_300 > 0.88

    elapsed = time.time() - t0_wall
    print("\n" + "=" * 80)
    print(f"ALL VERIFICATION CHECKS AND ASSERTIONS PASSED (EXIT 0, runtime = {elapsed:.1f} s).")
    print("=" * 80)


if __name__ == "__main__":
    main()
