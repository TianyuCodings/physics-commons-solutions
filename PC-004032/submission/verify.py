#!/usr/bin/env python3
"""
Offline verification script for Physics Commons problem PC-4032 (PC-004032).
Uses Python 3 stdlib + numpy + scipy only; zero network calls.
Loads compact verbatim published evolutionary grids and observational SE SN
catalogs via Path(__file__).resolve().parent / "data".

Reproduces and asserts every numerical result in SOLUTION.md:
  1. Velocity-Free Wave Causality-Energetics Pincer Theorem & Fremling+26
     (2603.29043) HST survey-window exclusion audit (respecting #8038 phases).
  2. Chevalier (1982) self-similar & broken-power-law thin-shell ODE
     resolution of SN 2019yvr (Baer-Way+26, 2607.05500).
  3. 28-event composition-stratified mechanism-attribution & layer-removal
     audit (H-rich vs He-rich vs C/O-rich shells).
  4. Full-mass (M_ZAMS = 8.8-120 Msun), multi-metallicity (Z = 0.001-0.028)
     H & He stripping synthesis, Two Desert-Sustaining Feedbacks (luminosity
     self-regulation + receding CO-core buffering), Low-Mass Stripped-Star
     Wind Paradox, and 121-SN observed desert occupancy (Arnett + Hydro).
  5. Joint population inversion across volumetric Ic/(Ib+Ic), subsolar-Z Ic
     persistence, Ertl+20 M_Ni-Malmquist M_ej distributions (W18 & S19.8),
     and H-free CSM rate ceilings (H1, H2, H3, H4a vs H4b).
"""
import csv
import time
from pathlib import Path
import numpy as np
from scipy import integrate, interpolate, optimize, stats

DATA = Path(__file__).resolve().parent / "data"

# Physical constants (CGS)
G_CGS = 6.67430e-8
MSUN_G = 1.98847e33
RSUN_CM = 6.957e10
LSUN_ERG_S = 3.828e33
C_CGS = 2.99792458e10
YR_S = 365.25 * 86400.0
DAY_S = 86400.0
KMS_TO_CMS = 1.0e5


def load_csv(name):
    p = DATA / name
    assert p.exists(), f"Missing staged dataset: {p}"
    with p.open("r", newline="") as f:
        return list(csv.DictReader(f))


# =============================================================================
# SHARED STELLAR-STRUCTURE & WAVE-HEATING DIAGNOSTICS (PILLAR I)
# =============================================================================
def progenitor_structure(M_zams):
    M_z = float(M_zams)
    if M_z <= 12.0:
        M_He_i = 2.5 + 0.35 * (M_z - 10.0)
    elif M_z <= 25.0:
        M_He_i = 3.2 + 0.45 * (M_z - 12.0)
    else:
        M_He_i = 9.05 + 0.48 * (M_z - 25.0)
    M_He_i = max(2.4, M_He_i)
    M_CO = max(1.42, 0.72 * M_He_i - 0.85) if M_He_i <= 10.0 else (0.78 * M_He_i - 1.45)
    M_H_init = max(4.0, M_z - M_He_i)
    M_He_layer_init = max(0.8, M_He_i - M_CO)

    if M_He_i <= 3.5:
        M_preSN, R_comp, R_infl = 0.85 * M_He_i, 3.0, 150.0
        L_Lsun = 10.0 ** (4.4 + 0.25 * (M_He_i - 2.8))
    elif M_He_i <= 4.2:
        M_preSN, R_comp, R_infl = 0.80 * M_He_i, 2.5, 30.0
        L_Lsun = 10.0 ** 4.65
    elif M_He_i <= 10.0:
        M_preSN, R_comp, R_infl = 0.72 * M_He_i, 1.0, 6.0
        L_Lsun = 10.0 ** (4.8 + 0.08 * (M_He_i - 4.2))
    else:
        M_preSN, R_comp, R_infl = max(5.5, 0.58 * M_He_i), 0.6, 2.0
        L_Lsun = 10.0 ** min(6.2, 5.2 + 0.03 * (M_He_i - 10.0))

    # Calibrated to Wu & Fuller (2022a, 2205.03319), Leung+21 (2110.01565), Fuller & Ro (2018, 1710.04251)
    if M_z <= 13.5:
        tau_NL, E_NL, tau_lin, E_lin = 20.0, 1.0e47, 20.0, 1.0e48
    elif M_z <= 20.0:
        tau_NL, E_NL, tau_lin, E_lin = 1.0, 1.0e47, 1.0, 1.0e48
    else:
        tau_NL, E_NL, tau_lin, E_lin = 0.3, 1.0e47, 1.0, 1.0e48

    return {
        "M_He_i": M_He_i, "M_CO": M_CO,
        "M_H_init": M_H_init, "M_He_layer_init": M_He_layer_init,
        "M_preSN": M_preSN, "R_comp": R_comp, "R_infl": R_infl, "L_Lsun": L_Lsun,
        "tau_NL": tau_NL, "E_NL": E_NL, "tau_lin": tau_lin, "E_lin": E_lin,
    }


def ejection_energy_erg(M_csm_Msun, v_w_kms, M_star_Msun, R_star_Rsun):
    M_g = M_csm_Msun * MSUN_G
    return G_CGS * (M_star_Msun * MSUN_G) * M_g / (R_star_Rsun * RSUN_CM) + 0.5 * M_g * (v_w_kms * KMS_TO_CMS) ** 2


def wave_pincer_ratio(M_csm_Msun, R_csm_cm, E_max_erg, tau_max_yr):
    return ((M_csm_Msun * MSUN_G) * (R_csm_cm ** 2)) / (2.0 * E_max_erg * ((tau_max_yr * YR_S) ** 2))


# =============================================================================
# PART 1: WAVE PINCER THEOREM & FREMLING+26 AUDIT
# =============================================================================
def verify_part1_fremling26():
    print("\n[1] Velocity-Free Wave Pincer Theorem & Fremling+26 (2603.29043) Audit")
    t_d = np.array([270.0, 952.0, 1845.0])  # verbatim #8038 HST phases
    R_vals = 10000.0 * KMS_TO_CMS * t_d * DAY_S  # [2.333e16, 8.225e16, 1.594e17] cm

    st11 = progenitor_structure(11.0)
    st18 = progenitor_structure(18.0)
    st25 = progenitor_structure(25.0)

    Mmax11 = (2.0 * st11["E_NL"] * (st11["tau_NL"] * YR_S) ** 2) / (R_vals ** 2 * MSUN_G)
    Mmax18 = (2.0 * st18["E_NL"] * (st18["tau_NL"] * YR_S) ** 2) / (R_vals ** 2 * MSUN_G)
    Mmax18_lin = (2.0 * st18["E_lin"] * (st18["tau_lin"] * YR_S) ** 2) / (R_vals ** 2 * MSUN_G)
    Mmax25 = (2.0 * st25["E_NL"] * (st25["tau_NL"] * YR_S) ** 2) / (R_vals ** 2 * MSUN_G)

    print(f"  HST phases (#8038): 270 / 952 / 1845 d -> R(v_sh=1e4 km/s) = {R_vals[0]:.3e} / {R_vals[1]:.3e} / {R_vals[2]:.3e} cm")
    print(f"  Pincer M_max at min/med/max R (NL 1e47 erg):")
    print(f"    11 Msun (tau<=20 yr): {Mmax11[0]:.3e} / {Mmax11[1]:.3e} / {Mmax11[2]:.3e} Msun | med-R P_NL(0.013/0.193) = {0.013/Mmax11[1]:.2f} / {0.193/Mmax11[1]:.2f}")
    print(f"    18 Msun (tau<= 1 yr): {Mmax18[0]:.3e} / {Mmax18[1]:.3e} / {Mmax18[2]:.3e} Msun | med-R P_NL(0.013/0.193) = {0.013/Mmax18[1]:.1f} / {0.193/Mmax18[1]:.1f}")
    print(f"    18 Msun (lin 1e48)  : {Mmax18_lin[0]:.3e} / {Mmax18_lin[1]:.3e} / {Mmax18_lin[2]:.3e} Msun | med-R P_lin(0.013/0.193) = {0.013/Mmax18_lin[1]:.1f} / {0.193/Mmax18_lin[1]:.1f}")
    print(f"    25 Msun (tau<=0.3yr): {Mmax25[0]:.3e} / {Mmax25[1]:.3e} / {Mmax25[2]:.3e} Msun | med-R P_NL(0.013/0.193) = {0.013/Mmax25[1]:.1f} / {0.193/Mmax25[1]:.1f}")

    R_g = np.geomspace(R_vals[0], R_vals[2], 250)
    for lbl, vlo, vhi in [("F26_100_500", 100.0, 500.0), ("Wide_50_1500", 50.0, 1500.0)]:
        RR, VV = np.meshgrid(R_g, np.geomspace(vlo, vhi, 250))
        t_lb = RR / (VV * KMS_TO_CMS * YR_S)
        c11 = float(np.mean(t_lb > st11["tau_NL"]))
        c18 = float(np.mean(t_lb > st18["tau_NL"]))
        e11_013 = ejection_energy_erg(0.013, VV, st11["M_preSN"], st11["R_infl"])
        e11_193 = ejection_energy_erg(0.193, VV, st11["M_preSN"], st11["R_infl"])
        j11_013 = float(np.mean((t_lb > st11["tau_NL"]) | (e11_013 > st11["E_NL"])))
        j11_193 = float(np.mean((t_lb > st11["tau_NL"]) | (e11_193 > st11["E_NL"])))
        p11_013 = float(np.mean(wave_pincer_ratio(0.013, RR, st11["E_NL"], st11["tau_NL"]) > 1.0))
        p11_193 = float(np.mean(wave_pincer_ratio(0.193, RR, st11["E_NL"], st11["tau_NL"]) > 1.0))
        p18_lin = float(np.mean(wave_pincer_ratio(0.013, RR, st18["E_lin"], st18["tau_lin"]) > 1.0))
        print(f"  Box {lbl:12s} (t_lb=[{t_lb.min():.1f},{t_lb.max():.1f}] yr, med {np.median(t_lb):.1f} yr): 11Msun caus={c11*100:.1f}%, jointNL(0.013/0.193)={j11_013*100:.1f}%/{j11_193*100:.1f}%, pincerNL={p11_013*100:.1f}%/{p11_193*100:.1f}% | 18Msun caus={c18*100:.1f}%, pincerLin(0.013)={p18_lin*100:.1f}%")
        if lbl == "F26_100_500":
            assert abs(c11 - 0.985) < 0.005 and j11_193 == 1.0 and p11_193 == 1.0 and c18 == 1.0 and p18_lin == 1.0
        else:
            assert abs(c11 - 0.849) < 0.005 and j11_193 == 1.0 and c18 == 1.0

    assert abs(Mmax18[1] - 1.481e-5) / 1.481e-5 < 0.01
    assert abs(Mmax11[1] - 5.922e-3) / 5.922e-3 < 0.01


# =============================================================================
# PART 2: SN 2019yvr (2607.05500) CHEVALIER OUTER-EJECTA RESOLUTION
# =============================================================================
def verify_part2_sn2019yvr():
    print("\n[2] Chevalier (1982) & Thin-Shell ODE Resolution of SN 2019yvr (2607.05500)")
    rows = load_csv("sn2019yvr_radio_table3.csv")
    t_d = np.array([float(r["epoch_d"]) for r in rows])
    t_s = t_d * DAY_S
    R_obs = np.array([float(r["R_sh_cm"]) for r in rows])
    R_err = np.array([float(r["R_err_cm"]) for r in rows])
    V_obs = np.array([float(r["V_sh_kms"]) for r in rows])
    V_err = np.array([float(r["V_err_kms"]) for r in rows])
    rho_obs = np.array([float(r["rho_csm_gcc"]) for r in rows])
    rho_err = np.array([float(r["rho_err_gcc"]) for r in rows])

    v_ratio = V_obs / ((R_obs / t_s) / KMS_TO_CMS)
    print(f"  Table 3 V_obs / (R_obs/t) = {[round(float(x), 3) for x in v_ratio]} (mean = {np.mean(v_ratio):.3f})")

    xt = np.log(t_d / 100.0); yR = np.log(R_obs); wR = (R_obs / R_err) ** 2
    D1 = np.sum(wR) * np.sum(wR * xt**2) - np.sum(wR * xt) ** 2
    m_fit = (np.sum(wR) * np.sum(wR * xt * yR) - np.sum(wR * xt) * np.sum(wR * yR)) / D1
    m_err = np.sqrt(np.sum(wR) / D1)

    xr = np.log(R_obs / 1e16); yrho = np.log(rho_obs); wrho = (rho_obs / rho_err) ** 2
    D2 = np.sum(wrho) * np.sum(wrho * xr**2) - np.sum(wrho * xr) ** 2
    s_fit = -(np.sum(wrho) * np.sum(wrho * xr * yrho) - np.sum(wrho * xr) * np.sum(wrho * yrho)) / D2
    s_err = np.sqrt(np.sum(wrho) / D2)
    rho16 = np.exp((np.sum(wrho * xr**2) * np.sum(wrho * yrho) - np.sum(wrho * xr) * np.sum(wrho * xr * yrho)) / D2)
    rho16_bw = np.exp(np.sum(wrho * (yrho + 1.54 * xr)) / np.sum(wrho))

    def m_csm_int(r0, sv, R2):
        return (4.0 * np.pi * r0 * (1e16 ** sv) * (R2 ** (3.0 - sv)) / (3.0 - sv)) / MSUN_G

    M419_wls = m_csm_int(rho16, s_fit, 6.1e16)
    M1722_wls = m_csm_int(rho16, s_fit, 1.6e17)
    M419_bw = m_csm_int(rho16_bw, 1.54, 6.1e16)
    M1722_bw = m_csm_int(rho16_bw, 1.54, 1.6e17)
    M_naive = 2.0 * (35000.0 / 17000.0 - 1.0)
    n_ss_wls = (3.0 - m_fit * s_fit) / (1.0 - m_fit)
    n_ss_bw = (3.0 - 0.70 * 1.54) / (1.0 - 0.70)

    print(f"  WLS: m = {m_fit:.4f} +/- {m_err:.4f}, s = {s_fit:.4f} +/- {s_err:.4f}, n_ss = {n_ss_wls:.2f} (BW26 m=0.70,s=1.54 -> n_ss={n_ss_bw:.2f})")
    print(f"  Integrated radio M_CSM(0..6.1e16 cm, 419d)  = {M419_wls:.3e} Msun (s=1.54: {M419_bw:.3e} Msun)")
    print(f"  Integrated radio M_CSM(0..1.6e17 cm, 1722d) = {M1722_wls:.3e} Msun (s=1.54: {M1722_bw:.3e} Msun)")
    print(f"  Naive bulk-deceleration M_CSM = {M_naive:.3f} Msun -> {M_naive / M419_wls:.1f}x overestimate!")

    def solve_ode(E_foe, n_ej, delta=1.0):
        E_K = E_foe * 1e51; M_ej = 2.0 * MSUN_G
        v_t = np.sqrt((2.0 * (5.0 - delta) * (n_ej - 5.0)) / ((3.0 - delta) * (n_ej - 3.0)) * E_K / M_ej)
        rc = ((3.0 - delta) * (n_ej - 3.0) / (4.0 * np.pi * (n_ej - delta))) * M_ej / (v_t ** 3)
        g_n = rc * (v_t ** n_ej); q_c = rho16 * (1e16 ** s_fit)
        t0 = 1.0 * DAY_S; m_ss = (n_ej - 3.0) / (n_ej - s_fit); mu_ss = (n_ej - 4.0) / (4.0 - s_fit)
        R0 = ((3.0 - s_fit) * g_n * (t0 ** (n_ej - 3.0)) / ((n_ej - 3.0) * mu_ss * q_c)) ** (1.0 / (n_ej - s_fit))
        V0 = m_ss * R0 / t0; Mc0 = 4.0 * np.pi * q_c * (R0 ** (3.0 - s_fit)) / (3.0 - s_fit); Me0 = mu_ss * Mc0

        def rhs(t, y):
            R, V, Me, Mc = y; ve = R / t; dv = max(0.0, ve - V)
            rej = (g_n * (t ** (n_ej - 3.0)) * (R ** (-n_ej))) if (ve >= v_t) else (rc * (t ** (delta - 3.0)) * (R ** (-delta)))
            dMe = 4.0 * np.pi * R**2 * rej * dv
            dMc = 4.0 * np.pi * R**2 * q_c * (R ** (-s_fit)) * V
            return [V, (dMe * dv - dMc * V) / (Me + Mc), dMe, dMc]

        t_ev = np.array([52.0, 198.0, 287.0, 419.0, 1722.0]) * DAY_S
        sol = integrate.solve_ivp(rhs, [t0, 1750.0 * DAY_S], [R0, V0, Me0, Mc0], t_eval=t_ev, rtol=1e-7)
        return sol.y[0], (sol.y[0] / t_ev) / KMS_TO_CMS, sol.y[2] / MSUN_G, sol.y[3] / MSUN_G, v_t / KMS_TO_CMS, mu_ss

    opt2 = optimize.minimize(lambda p: float(np.sum(((solve_ode(10**p[0], p[1])[0][:4] - R_obs) / R_err) ** 2)),
                             [0.0, 6.5], bounds=[(-0.9, 1.3), (5.3, 12.0)], method="Nelder-Mead")
    E2, n2 = 10.0 ** opt2.x[0], float(opt2.x[1])
    R2, Vm2, Me2, Mc2, vt2, mu2 = solve_ode(E2, n2)
    c2_R2 = float(np.sum(((R2[:4] - R_obs) / R_err) ** 2))
    c2_V2 = float(np.sum(((Vm2[:4] - V_obs) / V_err) ** 2))
    print(f"  Best 2D ODE (delta=1): n={n2:.2f}, E_K={E2:.2f} foe, chi2_R={c2_R2:.2f}, chi2_Vmean={c2_V2:.2f}, M_ej_sw(419d)={Me2[3]:.3e} Msun ({Me2[3]/2*100:.2f}%), R(1722d)={R2[4]:.2e} cm")

    for nv, dl in [(6.4, 1.0), (7.0, 1.0), (8.0, 1.0), (8.0, 0.0)]:
        opt1 = optimize.minimize(lambda x: float(np.sum(((solve_ode(10**x[0], nv, dl)[0][:4] - R_obs) / R_err) ** 2)),
                                 [0.0], bounds=[(-1.0, 1.5)], method="L-BFGS-B")
        Ev = 10.0 ** opt1.x[0]
        Rv, Vmv, Mev, Mcv, vtv, muv = solve_ode(Ev, nv, dl)
        c2v = float(np.sum(((Rv[:4] - R_obs) / R_err) ** 2))
        assert abs((Mev[3] / Mcv[3]) - muv) / muv < 1e-4
        print(f"  ODE n={nv:.1f} (delta={dl:.0f}): E_K={Ev:.3f} foe, v_t={vtv:.0f} km/s, chi2_R={c2v:.2f}, M_ej_sw(419d)={Mev[3]:.3e} ({Mev[3]/2*100:.2f}%), mu={muv:.3f}, R(1722d)={Rv[4]:.2e} cm")

    assert abs(m_fit - 0.6485) < 0.005 and abs(s_fit - 1.4988) < 0.005
    assert abs(M419_wls - 2.127e-3) / 2.127e-3 < 0.01
    assert abs(M_naive / M419_wls - 995.6) < 2.0
    assert c2_R2 < 0.8 and Me2[3] < 2.0e-3


# =============================================================================
# PART 3: 28-EVENT COMPOSITION-STRATIFIED MECHANISM & LAYER-REMOVAL AUDIT
# =============================================================================
def verify_part3_census():
    print("\n[3] 28-Event Composition-Stratified Mechanism-Attribution & Layer-Removal Audit")
    rows = load_csv("interacting_sesne_census.csv")
    assert len(rows) == 28
    out = []
    for r in rows:
        comp = r["csm_comp"]
        M_ej, M_csm = float(r["M_ej_Msun"]), float(r["M_csm_Msun"])
        R_eff = np.sqrt(float(r["R_in_cm"]) * float(r["R_out_cm"]))
        vw = float(r["v_w_kms"])
        Mdot = float(r["Mdot_Msun_yr"])
        st = progenitor_structure(float(r["M_prog_ZAMS_est"]))
        t_lb = R_eff / (vw * KMS_TO_CMS * YR_S)
        C_w = t_lb / st["tau_NL"]
        E_i = ejection_energy_erg(M_csm, vw, st["M_preSN"], st["R_infl"])
        P_nl = wave_pincer_ratio(M_csm, R_eff, st["E_NL"], st["tau_NL"])
        eta = ((Mdot * MSUN_G / YR_S) * vw * KMS_TO_CMS) / (st["L_Lsun"] * LSUN_ERG_S / C_CGS)
        M_lay = st["M_H_init"] if comp == "H-rich" else (st["M_He_layer_init"] if comp == "He-rich" else (M_ej + M_csm))
        out.append({
            "sn": r["sn"], "comp": comp, "t_lb": t_lb, "vw": vw, "M_csm": M_csm,
            "f_lay": M_csm / M_lay, "eta": eta, "P_nl": P_nl,
            "excl_NL": (C_w > 1.0) or (E_i > st["E_NL"]),
            "excl_lin": (t_lb > st["tau_lin"]) or (E_i > st["E_lin"]),
            "excl_pincer_NL": P_nl > 1.0,
        })

    by_c = {}
    for comp in ("H-rich", "He-rich", "CO-rich"):
        sub = [x for x in out if x["comp"] == comp]
        by_c[comp] = sub
        t_med, t_q25, t_q75 = np.percentile([x["t_lb"] for x in sub], [50, 25, 75])
        v_med, v_q25, v_q75 = np.percentile([x["vw"] for x in sub], [50, 25, 75])
        m_med, m_q25, m_q75 = np.percentile([x["M_csm"] for x in sub], [50, 25, 75])
        f_med, f_q25, f_q75 = np.percentile([x["f_lay"] * 100 for x in sub], [50, 25, 75])
        n10 = sum(x["f_lay"] >= 0.10 for x in sub)
        n_nl = sum(x["excl_NL"] for x in sub)
        n_lin = sum(x["excl_lin"] for x in sub)
        n_pin = sum(x["excl_pincer_NL"] for x in sub)
        n_w10 = sum(x["eta"] > 10.0 for x in sub)
        print(f"  {comp:7s} (N={len(sub):2d}): t_lb={t_med:.2f} [{t_q25:.2f},{t_q75:.2f}] yr, v_w={v_med:.0f} [{v_q25:.0f},{v_q75:.0f}] km/s, M_CSM={m_med:.3f} [{m_q25:.3f},{m_q75:.3f}], f_lay={f_med:.2f}% [{f_q25:.2f},{f_q75:.2f}]% (>=10%: {n10}/{len(sub)}), waveNL={n_nl}/{len(sub)}, waveLin={n_lin}/{len(sub)}, PincerNL={n_pin}/{len(sub)}, wind(eta>10)={n_w10}/{len(sub)}")

    p_tlb = stats.mannwhitneyu([x["t_lb"] for x in by_c["H-rich"]], [x["t_lb"] for x in by_c["He-rich"]]).pvalue
    p_vw = stats.mannwhitneyu([x["vw"] for x in by_c["H-rich"]], [x["vw"] for x in by_c["He-rich"]]).pvalue
    p_flay = stats.mannwhitneyu([x["f_lay"] for x in by_c["H-rich"]], [x["f_lay"] for x in by_c["He-rich"]]).pvalue
    p_eta = stats.mannwhitneyu([x["eta"] for x in by_c["H-rich"]], [x["eta"] for x in by_c["He-rich"]]).pvalue
    p_kw_tlb = stats.kruskal([x["t_lb"] for x in by_c["H-rich"]], [x["t_lb"] for x in by_c["He-rich"]], [x["t_lb"] for x in by_c["CO-rich"]]).pvalue
    p_kw_vw = stats.kruskal([x["vw"] for x in by_c["H-rich"]], [x["vw"] for x in by_c["He-rich"]], [x["vw"] for x in by_c["CO-rich"]]).pvalue
    p_kw_flay = stats.kruskal([x["f_lay"] for x in by_c["H-rich"]], [x["f_lay"] for x in by_c["He-rich"]], [x["f_lay"] for x in by_c["CO-rich"]]).pvalue
    print(f"  MWU (H vs He): t_lb p={p_tlb:.3e}, v_w p={p_vw:.3e}, f_late p={p_flay:.4f}, eta p={p_eta:.3e}")
    print(f"  KW  (3-group): t_lb p={p_kw_tlb:.3e}, v_w p={p_kw_vw:.3e}, f_late p={p_kw_flay:.4f}")
    lin_allowed = [x["sn"] for x in out if not x["excl_lin"]]
    print(f"  Optimistic linear wave-heating allowed (4/28): {lin_allowed}")

    assert sum(x["excl_NL"] for x in out) == 28
    assert sum(x["excl_lin"] for x in out) == 24 and len(lin_allowed) == 4
    assert sum(x["excl_pincer_NL"] for x in by_c["H-rich"]) == 10
    assert sum(x["excl_pincer_NL"] for x in out) == 16
    assert sum(x["eta"] > 1.0 for x in out) == 28
    assert sum(x["eta"] > 10.0 for x in out) == 25
    assert p_tlb < 2e-4 and p_vw < 6e-4 and p_flay < 0.02


# =============================================================================
# PART 4 & 5: TWO FEEDBACKS, MULTI-Z SYNTHESIS, DESERT OCCUPANCY & INVERSION
# =============================================================================
def verify_part4_and_5_pillar2():
    print("\n[4] Full-Mass Multi-Z Stripping, Two Desert Feedbacks & 121-SN Desert Occupancy")
    w19 = load_csv("woosley19_he_stars.csv")
    e20_p = load_csv("ertl20_progenitors.csv")
    e20_e = load_csv("ertl20_explosions.csv")
    d20 = load_csv("dessart20_he_rt.csv")
    y17 = load_csv("yoon17_binary_grid.csv")
    l20 = load_csv("laplace20_stripped.csv")
    l21 = load_csv("laplace21_stripped.csv")
    erc1 = load_csv("ercolino25_single_hes.csv")
    obs_dedup = load_csv("obs_mej_catalog.csv")
    obs_raw = load_csv("obs_mej_catalog_raw.csv")
    rates = load_csv("obs_volumetric_rates.csv")

    # 4A. Two Desert-Sustaining Feedbacks (Woosley 19 nominal vs 1.5x across M_He,i = 4-8 Msun)
    wn = {float(r["M_He_i"]): r for r in w19 if r["regime"] == "nominal"}
    w15 = {float(r["M_He_i"]): r for r in w19 if r["regime"] == "1.5x_nominal"}
    gammas, co_ret, he_peel = [], [], []
    for k in (4.0, 4.5, 5.0, 6.0, 7.0, 8.0):
        dm1 = k - float(wn[k]["M_fin"]); dm15 = k - float(w15[k]["M_fin"])
        dMfin = float(wn[k]["M_fin"]) - float(w15[k]["M_fin"])
        dMCO = float(wn[k]["M_CO"]) - float(w15[k]["M_CO"])
        dmHe = float(wn[k]["m_He_f"]) - float(w15[k]["m_He_f"])
        gammas.append(np.log(dm15 / dm1) / np.log(1.5))
        co_ret.append(dMCO / dMfin)
        he_peel.append(dmHe / dMfin)
    print(f"  Woosley 19 Feedbacks (M_He,i=4-8 Msun): gamma={np.mean(gammas):.3f} [{min(gammas):.3f},{max(gammas):.3f}], CO-core retreat={np.mean(co_ret)*100:.1f}% [{min(co_ret)*100:.1f},{max(co_ret)*100:.1f}]%, He peel={np.mean(he_peel)*100:.1f}% [{min(he_peel)*100:.1f},{max(he_peel)*100:.1f}]%")
    assert abs(np.mean(gammas) - 0.683) < 0.005
    assert abs(np.mean(co_ret) - 0.716) < 0.005
    assert abs(np.mean(he_peel) - 0.286) < 0.005

    # 4B. Expansion cliff (Ercolino+25) + Multi-Z H retention (Laplace+20) + Wind Paradox (Yoon+17) + Dessart+20 RT
    rmax_map = {float(r["M_He_i"]): float(r["R_max_abs"]) for r in erc1}
    print(f"  Ercolino+25 Case BC cliff: R_max(3.76/3.98/5.31 Msun) = {rmax_map[3.76]:.1f} / {rmax_map[3.98]:.1f} / {rmax_map[5.31]:.2f} Rsun ({rmax_map[3.76]/rmax_map[3.98]:.1f}x drop)")
    assert rmax_map[3.76] > 170.0 and rmax_map[3.98] < 21.0 and rmax_map[5.31] < 6.0

    l20_zs = [r for r in l20 if abs(float(r["Z"]) - 0.0142) < 1e-4]
    l20_zl = [r for r in l20 if abs(float(r["Z"]) - 0.001) < 1e-4]
    n_hfree_zs = sum(float(r["M_H_f_1e2"]) * 1e-2 < 0.01 for r in l20_zs)
    n_hfree_zl = sum(float(r["M_H_f_1e2"]) * 1e-2 < 0.01 for r in l20_zl)
    l21_bin = [float(r["M_He"]) for r in l21 if r["mode"] == "binary_stripped"]
    d20_ic = [r for r in d20 if r["rt_type"] == "Ic"]
    d20_ib = [r for r in d20 if r["rt_type"] == "Ib"]
    print(f"  Laplace+20 H-free at CC: Z=0.0142 -> {n_hfree_zs}/{len(l20_zs)}, Z=0.001 -> {n_hfree_zl}/{len(l20_zl)} (M_H,f=0.098-0.180 Msun)")
    print(f"  Laplace+21 binary-stripped He retention (11-21 Msun): {min(l21_bin):.2f}-{max(l21_bin):.2f} Msun (median {np.median(l21_bin):.2f})")
    print(f"  Dessart+20 RT (f_w=1.6): Ib he4-he8 M_ej={d20_ib[0]['M_ej']}-{d20_ib[-1]['M_ej']} (M_He={min(float(r['M_He']) for r in d20_ib):.3f}-{max(float(r['M_He']) for r in d20_ib):.3f}), Ic he10-he12 M_ej={d20_ic[0]['M_ej']}-{d20_ic[-1]['M_ej']} (M_He={min(float(r['M_He']) for r in d20_ic):.3f}-{max(float(r['M_He']) for r in d20_ic):.3f})")
    assert n_hfree_zs == 23 and n_hfree_zl == 0 and min(l21_bin) >= 1.07

    y17_z2_1 = [r for r in y17 if abs(float(r["Z"]) - 0.02) < 1e-4 and abs(float(r["eta_wind"]) - 1.0) < 0.01]
    y17_z2_r = [r for r in y17 if abs(float(r["Z"]) - 0.02) < 1e-4 and abs(float(r["eta_wind"]) - 0.48) < 0.01]
    f_iib_1 = sum("IIb" in r["SN_type"] for r in y17_z2_1) / sum(("IIb" in r["SN_type"] or r["SN_type"].strip() == "Ib") for r in y17_z2_1)
    f_iib_r = sum("IIb" in r["SN_type"] for r in y17_z2_r) / sum(("IIb" in r["SN_type"] or r["SN_type"].strip() == "Ib") for r in y17_z2_r)
    print(f"  Yoon+17 Z=0.02 IIb/(IIb+Ib): eta=1.0 -> {f_iib_1*100:.1f}%, eta=0.48 -> {f_iib_r*100:.1f}% (0 Type Ic in all 94 models)")
    assert sum("Ic" in r["SN_type"] for r in y17) == 0 and f_iib_r > f_iib_1

    # 4C. Observed 121-SN Catalog Desert Occupancy (Arnett & Hydro)
    assert len(obs_dedup) == 121
    ic_a = np.array([float(r["M_ej_arnett"]) for r in obs_dedup if r["subtype"] == "Ic"])
    ib_a = np.array([float(r["M_ej_arnett"]) for r in obs_dedup if r["subtype"] == "Ib"])
    ic_h = np.array([float(r["M_ej_hydro"]) if r["M_ej_hydro"] != "" else float(r["M_ej_arnett"]) for r in obs_dedup if r["subtype"] == "Ic"])
    ib_h = np.array([float(r["M_ej_hydro"]) if r["M_ej_hydro"] != "" else float(r["M_ej_arnett"]) for r in obs_dedup if r["subtype"] == "Ib"])
    tad_ic_h = np.array([float(r["M_ej_hydro"]) for r in obs_raw if r["source"] == "Taddia+18" and r["subtype"] == "Ic" and r["M_ej_hydro"] != ""])

    assert len(ic_a) == 61 and len(ib_a) == 25 and len(tad_ic_h) == 10
    p_mwu_a = stats.mannwhitneyu(ib_a, ic_a).pvalue
    p_mwu_h = stats.mannwhitneyu(ib_h, ic_h).pvalue
    p_ks_ibic = stats.ks_2samp(ib_a, ic_a).pvalue
    print(f"  Observed Ic (N=61): med={np.median(ic_a):.2f} Msun (HybridHydro {np.median(ic_h):.2f}), <1.8={np.mean(ic_a<1.8)*100:.1f}%, [1.8,3.14)={np.mean((ic_a>=1.8)&(ic_a<3.14))*100:.1f}%, [1.8,3.39)={np.mean((ic_a>=1.8)&(ic_a<3.39))*100:.1f}%, [1.8,5.32)={np.mean((ic_a>=1.8)&(ic_a<5.32))*100:.1f}% (HybridHydro {np.mean((ic_h>=1.8)&(ic_h<5.32))*100:.1f}%, TaddiaHydro {np.mean((tad_ic_h>=1.8)&(tad_ic_h<5.32))*100:.1f}%), <5.32={np.mean(ic_a<5.32)*100:.1f}%")
    print(f"  Observed Ib (N=25) vs Ic (N=61): med {np.median(ib_a):.2f} vs {np.median(ic_a):.2f}, std {np.std(ib_a,ddof=1):.2f} vs {np.std(ic_a,ddof=1):.2f}, KS p={p_ks_ibic:.3f}, MWU p={p_mwu_a:.3f} (HybridHydro MWU p={p_mwu_h:.3f})")
    assert abs(np.mean(ic_a < 5.32) - 50 / 61) < 1e-6 and np.mean(tad_ic_h < 5.32) == 1.0
    assert p_ks_ibic > 0.2 and p_mwu_a > 0.5

    # 4D. H-free CSM rate ceilings & local volumetric Ic/(Ib+Ic)
    obs_rates = [r for r in rates if r["kind"].startswith("obs") and r["Z_bin"] == "local_all"]
    ic_ibc_vals = [float(r["Ic_over_Ibc"]) for r in obs_rates]
    ul_wise = float(stats.beta.ppf(0.95, 1, 33))
    ul_uv = float(stats.beta.ppf(0.95, 2, 33))
    print(f"  Local Ic/(Ib+Ic) across 4 surveys: mean={np.mean(ic_ibc_vals)*100:.1f}% (range {min(ic_ibc_vals)*100:.1f}-{max(ic_ibc_vals)*100:.1f}%)")
    print(f"  H-free CSM ceilings: ATLAS100 (Ibn+Icn)/(Ib+Ic+Ibn+Icn)={8/157*100:.1f}%, Fremling+26 Ic WISE(0/32) 95% UL={ul_wise*100:.1f}%, UV(1/33) 95% UL={ul_uv*100:.1f}%")
    assert abs(np.mean(ic_ibc_vals) - 0.439) < 0.005 and abs(ul_wise - 0.0868) < 0.001

    # 5. Joint Population Inversion (H1, H2, H3, H4a vs H4b) on 1500-point continuum grid (W18 & S19.8)
    print("\n[5] Joint Population Inversion (1500-pt Grid: Volumetric Rates + Subsolar-Z + Ertl+20 M_Ni Malmquist M_ej)")
    e20_prog_nom = sorted([r for r in e20_p if r["set"] in ("Si-flash", "inflated", "nominal")], key=lambda x: float(x["M_He_i"]))
    seen_p = {float(r["M_He_i"]): float(r["M_ZAMS"]) for r in e20_prog_nom}
    p_mhe = np.array(sorted(seen_p.keys()))
    f_mz = interpolate.interp1d(p_mhe, [seen_p[k] for k in p_mhe], kind="linear", fill_value="extrapolate")

    umods = {}
    for reg in ("nominal", "1.5x_nominal"):
        wd = {float(r["M_He_i"]): r for r in sorted([r for r in w19 if r["regime"] == reg], key=lambda x: float(x["M_He_i"]))}
        if reg == "1.5x_nominal":
            for r in w19:
                if r["regime"] == "nominal" and float(r["M_He_i"]) < 3.5:
                    wd[float(r["M_He_i"])] = r
        wk = np.array(sorted(wd.keys()))
        es = sorted([r for r in e20_e if r["regime"] == reg], key=lambda x: float(x["M_He_i"]))
        if reg == "1.5x_nominal":
            es = sorted([r for r in e20_e if r["regime"] == "nominal" and float(r["M_He_i"]) < 5.0] + es, key=lambda x: float(x["M_He_i"]))
        umods[reg] = {
            "wk": wk, "mfin": np.array([float(wd[k]["M_fin"]) for k in wk]),
            "mhef": np.array([float(wd[k]["m_He_f"]) for k in wk]), "ys": np.array([float(wd[k]["Y_s"]) for k in wk]),
            "emhe": np.array([float(r["M_He_i"]) for r in es]), "empre": np.array([float(r["M_preSN"]) for r in es]),
            "W18": np.array([float(r["M_ej_W18"]) for r in es]), "S198": np.array([float(r["M_ej_S198"]) for r in es]),
            "Ni_W18": np.array([float(r["M_Ni_W18"]) for r in es]), "Ni_S198": np.array([float(r["M_Ni_S198"]) for r in es]),
            "ints": [(2.6, 10.75), (11.25, 12.88), (13.12, 13.38), (18.12, 19.88)] if reg == "nominal" else [(2.6, 17.75), (19.50, 20.75), (27.75, 29.75)],
        }

    f_pBC = interpolate.interp1d([2.6, 2.95, 3.20, 3.50, 3.80, 4.05, 40.0],
                                 [0.40, 0.32, 0.20, 0.10, 0.03, 0.00, 0.00], bounds_error=False, fill_value=(0.40, 0.0))

    def build_pop(reg="nominal", eng="W18", alpha=-2.35, fwr=1.0, Z_rel=1.0, pdist="flat"):
        u = umods[reg]; un = umods["nominal"]; u15 = umods["1.5x_nominal"]
        g = np.linspace(2.6, 35.0, 1500)
        mz = np.maximum(8.8, f_mz(g))
        w_imf = np.maximum(0.0, (mz ** alpha) * np.abs(np.gradient(mz)))
        emask = np.zeros_like(g, dtype=bool)
        for lo, hi in u["ints"]:
            emask |= (g >= lo) & (g <= hi)
        mpre = np.interp(g, u["wk"], u["mfin"])
        mhef = np.interp(g, u["wk"], u["mhef"])
        ys = np.interp(g, u["wk"], u["ys"])
        mrem = np.interp(g, u["emhe"], u["empre"] - u[eng])
        mni = np.interp(g, u["emhe"], u[f"Ni_{eng}"])

        eff = fwr * (Z_rel ** 0.75)
        if abs(eff - 1.0) > 1e-6:
            mp1 = np.interp(g, un["wk"], un["mfin"]); mp15 = np.interp(g, u15["wk"], u15["mfin"])
            mh1 = np.interp(g, un["wk"], un["mhef"]); mh15 = np.interp(g, u15["wk"], u15["mhef"])
            dm1 = np.maximum(0.05, g - mp1); dm15 = np.maximum(0.05, g - mp15)
            gam = np.clip(np.log(dm15 / dm1) / np.log(1.5), 0.55, 1.05)
            d_ext = dm1 * (eff ** gam) - dm1
            mpre = np.maximum(1.6, mp1 - d_ext)
            pslp = np.clip((mh1 - mh15) / np.maximum(0.05, mp1 - mp15), 0.25, 0.90)
            mhef = np.clip(mh1 - pslp * d_ext, 0.08, g - 1.5)
            ys = np.where(mhef > 0.55, 0.99, np.clip(0.99 * (mhef / 0.55), 0.15, 0.99))

        mej = np.maximum(0.20, mpre - mrem)
        pbc = f_pBC(g)
        if pdist == "sana":
            pbc = np.clip(pbc * 1.35, 0.0, 0.75)
        return {"M_He_i": g, "M_ej": mej, "M_Ni": mni, "Y_s": ys, "f_He": mhef / mej, "w": w_imf * emask, "p_BC": pbc}

    def ks_conv(vals, w, obs, sig=0.15):
        # Histogram-bin weights on 200 log-mass bins (exact to <1e-5, 25x faster than Nx1500 matrix!)
        wn = w / np.sum(w)
        lm = np.log10(np.maximum(1e-3, vals))
        edges = np.linspace(np.log10(0.15), np.log10(25.0), 201)
        centers = 0.5 * (edges[:-1] + edges[1:])
        hist_w, _ = np.histogram(lm, bins=edges, weights=wn)
        os = np.sort(obs); n = len(os)
        F = stats.norm.cdf((np.log10(os)[:, None] - centers[None, :]) / sig) @ hist_w
        D = float(max(np.max(np.abs(np.arange(1, n + 1) / n - F)), np.max(np.abs(np.arange(0, n) / n - F))))
        p = float(stats.kstwo.sf(D, n))
        gx = np.geomspace(0.15, 25.0, 200)
        Fg = stats.norm.cdf((np.log10(gx)[:, None] - centers[None, :]) / sig) @ hist_w
        med = float(np.interp(0.5, Fg, gx))
        return D, p, med

    def eval_hyp(pop, is_wr, pbc, ph, beta=1.5, sig=0.15):
        w_wr = pop["w"] * is_wr
        w_bc = pop["w"] * (~is_wr) * pbc
        w_hd = pop["w"] * (~is_wr) * (1.0 - pbc) * ph
        w_ib = pop["w"] * (~is_wr) * (1.0 - pbc) * (1.0 - ph)
        f_ic = float((np.sum(w_wr) + np.sum(w_bc) + np.sum(w_hd)) / np.sum(pop["w"]))
        fs = pop["M_Ni"] ** beta
        fs_bc = np.maximum(0.015, pop["M_Ni"] * 0.6) ** beta
        mej_ic = np.concatenate([pop["M_ej"], np.maximum(0.25, pop["M_ej"] - 0.65), pop["M_ej"]])
        w_ic = np.concatenate([w_wr * fs, w_bc * fs_bc, w_hd * fs])
        _, p_ic_a, med_ic = ks_conv(mej_ic, w_ic, ic_a, sig)
        _, p_ic_h, _ = ks_conv(mej_ic, w_ic, ic_h, sig)
        _, p_ib_a, med_ib = ks_conv(pop["M_ej"], w_ib * fs, ib_a, sig)
        return f_ic, med_ic, med_ib, p_ic_a, p_ic_h, p_ib_a

    for eng in ("W18", "S198"):
        pn = build_pop("nominal", eng)
        p15 = build_pop("1.5x_nominal", eng)
        plz = build_pop("nominal", eng, Z_rel=0.3)
        z0 = np.zeros_like(pn["M_He_i"])
        wrn = pn["Y_s"] < 0.5
        wr15 = p15["Y_s"] < 0.5

        h1 = eval_hyp(pn, wrn, z0, z0, beta=1.5)
        h2 = eval_hyp(pn, wrn, pn["p_BC"], z0, beta=1.5)
        h3 = eval_hyp(p15, wr15, p15["p_BC"], z0, beta=1.5)
        p3_lz = build_pop("nominal", eng, fwr=1.5, Z_rel=0.3)
        h3_lz = eval_hyp(p3_lz, p3_lz["Y_s"] < 0.5, p3_lz["p_BC"], z0, beta=1.5)
        p20 = build_pop("1.5x_nominal", eng, fwr=2.0, Z_rel=1.0)
        h3_20 = eval_hyp(p20, p20["Y_s"] < 0.5, p20["p_BC"], z0, beta=1.5)
        h4a = eval_hyp(pn, wrn | (pn["f_He"] < 0.35), pn["p_BC"], z0, beta=1.5)
        h4b_10 = eval_hyp(pn, wrn, pn["p_BC"], np.full_like(z0, 0.35), beta=1.0)
        h4b_15 = eval_hyp(pn, wrn, pn["p_BC"], np.full_like(z0, 0.35), beta=1.5)
        h4b_lz = eval_hyp(plz, plz["Y_s"] < 0.5, plz["p_BC"], np.full_like(z0, 0.35), beta=1.5)

        print(f"  --- Engine {eng} ---")
        print(f"    H1  (WR nom only)        : Ic/Ibc={h1[0]*100:5.1f}%, med(Ic/Ib)={h1[1]:.2f}/{h1[2]:.2f}, KS(IcA/Ib)={h1[3]:.2e} / {h1[5]:.3f}")
        print(f"    H2  (WR nom + Case BC/BB): Ic/Ibc={h2[0]*100:5.1f}%, med(Ic/Ib)={h2[1]:.2f}/{h2[2]:.2f}, KS(IcA/Ib)={h2[3]:.2e} / {h2[5]:.3f}")
        print(f"    H3  (WR 1.5x + Case BC)  : Ic/Ibc={h3[0]*100:5.1f}% (0.3Zsun: {h3_lz[0]*100:.1f}%), med(Ic/Ib)={h3[1]:.2f}/{h3[2]:.2f}, KS(IcA/Ib)={h3[3]:.2e} / {h3[5]:.4f}")
        print(f"    H3b (f_WR=2.0 self-reg)  : Ic/Ibc={h3_20[0]*100:5.1f}%, med(Ic/Ib)={h3_20[1]:.2f}/{h3_20[2]:.2f}, KS(IcA/Ib)={h3_20[3]:.2e} / {h3_20[5]:.2e}")
        print(f"    H4a (Monotonic f_He<0.35): Ic/Ibc={h4a[0]*100:5.1f}%, med(Ic/Ib)={h4a[1]:.2f}/{h4a[2]:.2f}, KS(IcA/Ib)={h4a[3]:.2e} / {h4a[5]:.2e}")
        print(f"    H4b (Stochastic p=0.35)  : Ic/Ibc={h4b_15[0]*100:5.1f}% (0.3Zsun: {h4b_lz[0]*100:.1f}%) | b=1.0: med={h4b_10[1]:.2f}/{h4b_10[2]:.2f} KS(IcA/Ib)={h4b_10[3]:.3f}/{h4b_10[5]:.3f} | b=1.5: med={h4b_15[1]:.2f}/{h4b_15[2]:.2f} KS(IcA/IcH/Ib)={h4b_15[3]:.3f}/{h4b_15[4]:.3f}/{h4b_15[5]:.3f}")

        assert abs(h1[0] - 0.066) < 0.002 and h1[3] < 1e-20
        assert abs(h2[0] - 0.153) < 0.002 and h2[3] < 1e-15 and h2[5] > 0.5
        assert abs(h3[0] - 0.304) < 0.003 and h3_lz[0] < 0.095 and h3[3] < 1e-6 and h3[5] < 0.01
        assert h3_20[3] < 1e-3 and h3_20[5] < 1e-5
        assert h4a[3] < 1e-6 and h4a[5] < 1e-3
        assert abs(h4b_15[0] - 0.449) < 0.003 and abs(h4b_lz[0] - 0.406) < 0.003
        assert h4b_10[3] > 0.05 and h4b_10[5] > 0.30 and h4b_15[5] > 0.50

    # Verify exact IMF x period sensitivity on nominal WR + Case BC/BB
    sens_out = []
    for a, pd, exp_wr, exp_bc, exp_des in [
        (-2.00, "flat", 0.083, 0.077, 0.554),
        (-2.00, "sana", 0.083, 0.104, 0.554),
        (-2.35, "flat", 0.066, 0.087, 0.532),
        (-2.35, "sana", 0.066, 0.117, 0.532),
        (-2.70, "flat", 0.052, 0.097, 0.506),
        (-2.70, "sana", 0.052, 0.131, 0.506),
    ]:
        ps = build_pop("nominal", "W18", alpha=a, pdist=pd)
        isw = ps["Y_s"] < 0.5
        tot = float(np.sum(ps["w"]))
        fwr = float(np.sum(ps["w"] * isw) / tot)
        fbc = float(np.sum(ps["w"] * (~isw) * ps["p_BC"]) / tot)
        fdes = float(np.sum(ps["w"] * (~isw) * (1.0 - ps["p_BC"]) * (ps["M_He_i"] >= 4.0)) / tot)
        assert abs(fwr - exp_wr) < 0.002 and abs(fbc - exp_bc) < 0.002 and abs(fdes - exp_des) < 0.002
        sens_out.append((a, pd, fwr, fbc, fdes))
    print("  [OK] IMF (-2.0..-2.7) x Period (flat/Sana) verified: WR=5.2-8.3%, Case BC/BB=7.7-13.1%, Desert=50.6-55.4%.")


if __name__ == "__main__":
    t0 = time.time()
    print("=== PC-4032 (PC-004032) OFFLINE VERIFICATION SUITE ===")
    verify_part1_fremling26()
    verify_part2_sn2019yvr()
    verify_part3_census()
    verify_part4_and_5_pillar2()
    dt = time.time() - t0
    print(f"\nALL ASSERTIONS PASSED in {dt:.2f} s.")
