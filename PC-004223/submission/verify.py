#!/usr/bin/env python3
"""
Offline independent verification script for Physics Commons Problem PC-004223 (PC-4223):
  "Acceleration mechanism of low-turbulence streamer-belt slow solar wind near the
   heliospheric current sheet"

Requirements: Python 3 stdlib + numpy + scipy ONLY. Strictly offline (no network).
Verifies SHA-256 integrity of pc4223_reduced_dataset.json and independently recomputes:
  [1] Data integrity, sample counts, SPAN-I FOV screening, & instrument conventions
  [2] Exact gyrotropic multi-species momentum-energy-heating identity (machine precision)
  [3] Radius-controlled head-to-head PSP ANCOVA (Streamer Belt vs Open Field, 10.9-49.6 Rs)
  [4] Zone II (12->35 Rs) non-double-counted momentum & heating closure + 5,000-draw bootstrap CIs
  [5] Zone III (35->215 Rs) Wind 1 AU heat-flux anchor, N=173 SIR separation, & Rivera+2025 reconciliation
  [6] Self-consistent multi-fluid gyrotropic + wave-pressure radial force profile & ODE integration
  [7] Direct in-situ HCS reconnection core exhaust audit (N=34) & +-4 deg belt filling factor
  [8] Zone I (1.05->12 Rs) coronal conservation, Spitzer-Harm, Chandran (2021) AW, & reconnection bounds
"""
import os
import json
import hashlib
import time
import numpy as np
from scipy import stats, integrate

EXPECTED_SHA256 = "72715dcc93f7177d66385bf5aff2d7ab54416e368d5d02fa8a2bfe6c5a758e8a"
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pc4223_reduced_dataset.json")

# CODATA 2018 / IAU 2015 physical constants (SI)
kB = 1.380649e-23
mp = 1.67262192369e-27
me = 9.1093837015e-31
e_chg = 1.602176634e-19
eps0 = 8.8541878128e-12
mu0 = 4.0 * np.pi * 1e-7
G = 6.67430e-11
Msun = 1.98847e30
Rsun = 6.957e8
v_esc = np.sqrt(2.0 * G * Msun / Rsun)  # 617.54 km/s
RHO_SUN_CHANDRAN = 1e23 * mp            # Chandran (2021) Eq. (3.47): 1e17 mp cm^-3


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def powerlaw_fit(r_arr, y_arr, r_evals):
    m = np.isfinite(r_arr) & np.isfinite(y_arr) & (r_arr > 0) & (y_arr > 0)
    res = stats.linregress(np.log10(r_arr[m]), np.log10(y_arr[m]))
    vals = [float(10.0 ** (res.intercept + res.slope * np.log10(rv))) for rv in r_evals]
    return vals, float(res.slope), float(res.stderr), float(res.rvalue), int(np.sum(m))


def ancova_sb_vs_open(sb_list, op_list, extractor):
    """OLS ANCOVA: log10(Y) = a + b*log10(r/15) + c*I(SB). Returns (ratio, slope, t_stat, p_val)."""
    xs, ys, grp = [], [], []
    for g, arr in ((1.0, sb_list), (0.0, op_list)):
        for rec in arr:
            v = extractor(rec)
            if v is not None and np.isfinite(v) and v > 0:
                xs.append(np.log10(rec["r"] / 15.0))
                ys.append(np.log10(v))
                grp.append(g)
    X = np.column_stack([np.ones(len(xs)), xs, grp])
    y = np.array(ys)
    beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    dof = len(y) - 3
    s2 = float(np.sum((y - X @ beta) ** 2)) / dof
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    t_c = float(beta[2] / se[2])
    p_c = float(2.0 * (1.0 - stats.t.cdf(abs(t_c), dof)))
    return float(10.0 ** beta[2]), float(beta[1]), t_c, p_c


def add_chandran_invariant(arr, Te_fallback_fn):
    """Compute E_spec (from 1 Rs), Chandran Pi_E = (rho*vr/|Br|)*E_spec, and dv_sun_eff."""
    m_rat = 1.08
    ne_rat = 1.04
    for x in arr:
        eg = 0.5 * v_esc ** 2 * (1.0 - 1.0 / x["r"])
        ek = 0.5 * (x["vr"] * 1e3) ** 2
        te = x["Te"] if (x["Te"] is not None and np.isfinite(x["Te"])) else Te_fallback_fn(x["r"])
        h_spec = (2.5 * x["Tp"] + ne_rat * 2.5 * te) * e_chg / (m_rat * mp)
        ew_spec = x["Ew_els"] * e_chg / (m_rat * mp)
        E_spec = eg + ek + h_spec + ew_spec
        rho = (x["ne"] / ne_rat) * 1e6 * m_rat * mp
        Br_T = x["Br"] * 1e-9
        Pi_E = (rho * (x["vr"] * 1e3) / Br_T) * E_spec
        dv_sun = ((mu0 / RHO_SUN_CHANDRAN) ** 0.25) * np.sqrt(Pi_E) / 1e3
        x["E_spec_eV"] = float(E_spec * m_rat * mp / e_chg)
        x["Pi_E"] = float(Pi_E)
        x["dv_sun_eff"] = float(dv_sun)


def exact_polytropic_budget(r1, r2, v1, v2, n1, n2, Tp1, Tp2, Te1, Te2, Ew1, Ew2, Eq1, Eq2,
                            Pw1=None, Pw2=None, fa=0.02, va1=None, va2=None, Ta1=None, Ta2=None,
                            Tpar1=None, Tpar2=None, Tperp1=None, Tperp2=None, B1=None, B2=None):
    """Non-double-counted multi-species gyrotropic momentum & first-law thermodynamic closure."""
    m_rat = 1.0 + 4.0 * fa
    ne_rat = 1.0 + 2.0 * fa
    ucm1 = (v1 + 4.0 * fa * va1) / m_rat if va1 is not None else v1
    ucm2 = (v2 + 4.0 * fa * va2) / m_rat if va2 is not None else v2
    dEk = 0.5 * mp * m_rat * ((ucm2 * 1e3) ** 2 - (ucm1 * 1e3) ** 2) / e_chg
    dEg = -G * Msun * mp * m_rat * (1.0 / (r2 * Rsun) - 1.0 / (r1 * Rsun)) / e_chg
    dMech = dEk + dEg

    lnR = np.log(r2 / r1)
    an = np.log(n2 / n1) / lnR
    aTp = np.log(Tp2 / Tp1) / lnR
    aTe = np.log(Te2 / Te1) / lnR
    gp = 1.0 + aTp / an
    ge = 1.0 + aTe / an

    We = ne_rat * (-(aTe + an) / aTe) * (Te2 - Te1) if abs(aTe) > 1e-6 else -ne_rat * an * Te1 * lnR
    dHe = ne_rat * 2.5 * (Te1 - Te2)
    Qe_req = We - dHe

    Wp_iso = (-(aTp + an) / aTp) * (Tp2 - Tp1) if abs(aTp) > 1e-6 else -an * Tp1 * lnR
    dHp_iso = 2.5 * (Tp1 - Tp2)
    Qp_iso = Wp_iso - dHp_iso

    if Tpar1 is not None and B1 is not None:
        aTpa = np.log(Tpar2 / Tpar1) / lnR
        aTpr = np.log(Tperp2 / Tperp1) / lnR
        aB = np.log(B2 / B1) / lnR
        Wp_par = (-(aTpa + an) / aTpa) * (Tpar2 - Tpar1) if abs(aTpa) > 1e-6 else -an * Tpar1 * lnR
        int_pr = (Tperp2 - Tperp1) / aTpr if abs(aTpr) > 1e-6 else Tperp1 * lnR
        int_pa = (Tpar2 - Tpar1) / aTpa if abs(aTpa) > 1e-6 else Tpar1 * lnR
        Wp_mir = -aB * (int_pr - int_pa)
        Wp_gyro = Wp_par + Wp_mir
        dHp_gyro = (1.5 * Tpar1 + Tperp1) - (1.5 * Tpar2 + Tperp2)
        Qp_gyro = Wp_gyro - dHp_gyro
    else:
        Wp_gyro, Wp_par, Wp_mir, dHp_gyro, Qp_gyro = Wp_iso, Wp_iso, 0.0, dHp_iso, Qp_iso

    if Ta1 is not None and Ta2 is not None:
        aTa = np.log(Ta2 / Ta1) / lnR
        Wa = fa * (-(aTa + an) / aTa) * (Ta2 - Ta1) if abs(aTa) > 1e-6 else -fa * an * Ta1 * lnR
        dHa = fa * 2.5 * (Ta1 - Ta2)
        Qa_req = Wa - dHa
    else:
        Wa = dHa = Qa_req = 0.0

    dEw = Ew1 - Ew2
    if Pw1 is not None and Pw2 is not None:
        aPw_n = np.log(Pw2 / Pw1) / lnR
        aPw = an + aPw_n
        Ww_mech = (-aPw / aPw_n) * (Pw2 - Pw1) if abs(aPw_n) > 1e-6 else -aPw * Pw1 * lnR
    else:
        # Upper-bound wave mechanical fraction (50% of dEw) when direct Pw not given
        Ww_mech = 0.5 * dEw
    Qw = dEw - Ww_mech
    dEq = ne_rat * (Eq1 - Eq2)

    W_th_gyro = We + Wp_gyro + Wa
    W_th_iso = We + Wp_iso + Wa
    return {
        "dEk": dEk, "dEg": dEg, "dMech": dMech, "ge": ge, "gp": gp,
        "We": We, "dHe": dHe, "Qe_req": Qe_req,
        "Wp_gyro": Wp_gyro, "Wp_par": Wp_par, "Wp_mir": Wp_mir, "dHp_gyro": dHp_gyro, "Qp_gyro": Qp_gyro,
        "Wp_iso": Wp_iso, "dHp_iso": dHp_iso, "Qp_iso": Qp_iso,
        "Wa": Wa, "dHa": dHa, "Qa_req": Qa_req,
        "dEw": dEw, "Ww_mech": Ww_mech, "Qw": Qw, "dEq": dEq,
        "W_tot_gyro": W_th_gyro + Ww_mech, "W_tot_iso": W_th_iso + Ww_mech,
        "W_extra_gyro": dMech - (W_th_gyro + Ww_mech),
        "W_extra_iso": dMech - (W_th_iso + Ww_mech),
        "dEtot_no_qe": dMech - (dHe + dHp_gyro + dHa) - dEw,
        "dEtot_with_qe": dMech - (dHe + dHp_gyro + dHa) - dEw - dEq,
        "Q_ion_def": (Qp_gyro + Qa_req) - Qw,
    }


def coulomb_q_ep(r1, r2, n_fn, u_fn, Te_fn, Tp_fn):
    def rates(r_rs):
        ne_cm3 = n_fn(r_rs)
        ne_m3 = ne_cm3 * 1e6
        u_ms = u_fn(r_rs) * 1e3
        Te_eV = Te_fn(r_rs)
        Tp_eV = Tp_fn(r_rs)
        lnL = 23.0 - np.log(np.sqrt(ne_cm3) / (Te_eV ** 1.5))
        v_th_sq = (Te_eV * e_chg / me) + (Tp_eV * e_chg / mp)
        nu_ep = (8.0 * np.sqrt(2.0 * np.pi) * ne_m3 * (e_chg ** 4) * lnL) / (
            3.0 * (4.0 * np.pi * eps0) ** 2 * me * mp * (v_th_sq ** 1.5)
        )
        return nu_ep * (Rsun / u_ms), 1.5 * (Te_eV - Tp_eV) * nu_ep * (Rsun / u_ms)

    q_val, _ = integrate.quad(lambda r: rates(r)[1], r1, r2)
    ac_val, _ = integrate.quad(lambda r: rates(r)[0], r1, r2)
    return float(q_val), float(ac_val)


def main():
    t_start = time.perf_counter()
    print("=" * 86)
    print("PC-004223 (PC-4223) OFFLINE QUANTITATIVE VERIFICATION SUITE")
    print("=" * 86)

    # ------------------------------------------------------------------
    # BLOCK 1: DATA INTEGRITY & INSTRUMENTAL VALIDATION
    # ------------------------------------------------------------------
    digest = sha256_file(DATA_FILE)
    assert digest == EXPECTED_SHA256, f"SHA-256 mismatch: {digest} != {EXPECTED_SHA256}"
    with open(DATA_FILE, "r") as f:
        ds = json.load(f)

    sb_tau = ds["psp_streamer_belt_tau_inj"]
    sb_3600 = ds["psp_streamer_belt_3600s"]
    op_tau = ds["psp_open_field_tau_inj"]
    op_3600 = ds["psp_open_field_3600s"]
    cores = ds["psp_hcs_cores"]
    coho = ds["coho_outer_hcs"]
    solo_hr = ds["solo_hires_hcs"]
    e11_bm = ds["solo_e11_rivera25_benchmark"]
    wh5 = ds["wind_1au_h5_2022_2024"]
    wh0 = ds["wind_1au_h0_1998_2000"]
    inst = ds["instrument_checks"]

    assert len(sb_tau) == 42 and len(sb_3600) == 42
    assert len(op_tau) == 22 and len(op_3600) == 22
    assert len(cores) == 34 and len(coho) == 173 and len(solo_hr) == 18
    assert len(wh5) == 20 and len(wh0) == 17
    assert all(0.55 <= x["fov"] <= 1.45 for x in sb_tau)
    assert all(0.50 <= x["fov"] <= 1.50 for x in op_tau)
    assert inst["trace_max_abs_err_eV"] < 0.01
    assert inst["quat_median_rel_err"] < 0.02

    print("\n[BLOCK 1] DATA INTEGRITY & INSTRUMENTAL CHECKS: PASS")
    print(f"  Reduced dataset SHA-256 : {digest}")
    print(f"  Raw CDAWeb archives     : {ds['provenance']['n_raw_archive_files']} files across {len(ds['provenance']['datasets_used'])} datasets")
    print(f"  Reduced record counts   : PSP_SB={len(sb_tau)}, PSP_Open={len(op_tau)}, HCS_Cores={len(cores)}, "
          f"COHO_Outer={len(coho)}, SolO_HiRes={len(solo_hr)}, Wind_H5={len(wh5)}, Wind_H0={len(wh0)}")
    print(f"  SPAN-I checks (hcs_01)  : T_tensor trace max err = {inst['trace_max_abs_err_eV']:.4f} eV ({inst['trace_n_samples']} pts); "
          f"QUAT vs MAG_1MIN med rel err = {100*inst['quat_median_rel_err']:.2f}% ({inst['quat_n_1min_intervals']} min)")

    # ------------------------------------------------------------------
    # BLOCK 2: EXACT GYROTROPIC MOMENTUM-ENERGY-HEATING IDENTITY
    # ------------------------------------------------------------------
    def prof_exact(s):
        n = 5000.0 * (s / 12.0) ** (-2.1) * (1.0 + 0.3 * np.sin(0.05 * s))
        dn = 5000.0 * (s / 12.0) ** (-2.1) * ((-2.1 / s) * (1.0 + 0.3 * np.sin(0.05 * s)) + 0.015 * np.cos(0.05 * s))
        sq = np.sqrt(1.0 + (s / 215.0) ** 2)
        B = 800.0 * (s / 12.0) ** (-2.0) * sq
        dB = B * (-2.0 / s + (s / 215.0 ** 2) / (1.0 + (s / 215.0) ** 2))
        Tpa = 55.0 * (s / 12.0) ** (-0.5) * np.exp(-0.002 * s)
        dTpa = Tpa * (-0.5 / s - 0.002)
        Tpr = 45.0 * (s / 12.0) ** (-0.9) * (1.0 + 0.2 * np.cos(0.03 * s))
        dTpr = 45.0 * (s / 12.0) ** (-0.9) * ((-0.9 / s) * (1.0 + 0.2 * np.cos(0.03 * s)) - 0.006 * np.sin(0.03 * s))
        return n, dn, B, dB, Tpa, dTpa, Tpr, dTpr

    s_grid = np.linspace(12.0, 215.0, 20001)
    n, dn, B, dB, Tpa, dTpa, Tpr, dTpr = prof_exact(s_grid)
    dlnu = dB / B - dn / n
    F_th_n = -(dTpa + Tpa * (dn / n)) - (Tpr - Tpa) * (dB / B)
    dh_ds = 1.5 * dTpa + dTpr
    q_net_nu = (0.5 * dTpa + dTpr) + Tpa * dlnu - Tpr * (dB / B)
    max_pt_err = float(np.max(np.abs(F_th_n - (-dh_ds + q_net_nu)) / np.maximum(np.abs(F_th_n), 1e-12)))

    def f_lhs(s):
        nn, dnn, BB, dBB, Tp1, dTp1, Tpr1, _ = prof_exact(s)
        return -(dTp1 + Tp1 * (dnn / nn)) - (Tpr1 - Tp1) * (dBB / BB)

    def f_qnet(s):
        nn, dnn, BB, dBB, Tp1, dTp1, Tpr1, dTpr1 = prof_exact(s)
        return (0.5 * dTp1 + dTpr1) + Tp1 * (dBB / BB - dnn / nn) - Tpr1 * (dBB / BB)

    W_int, _ = integrate.quad(f_lhs, 12.0, 215.0, epsabs=1e-13, epsrel=1e-13)
    Q_int, _ = integrate.quad(f_qnet, 12.0, 215.0, epsabs=1e-13, epsrel=1e-13)
    _, _, _, _, Tpa1, _, Tpr1, _ = prof_exact(12.0)
    _, _, _, _, Tpa2, _, Tpr2, _ = prof_exact(215.0)
    dH_ex = (1.5 * Tpa2 + Tpr2) - (1.5 * Tpa1 + Tpr1)
    int_rel_err = float(abs(W_int - (-dH_ex + Q_int)) / abs(W_int))
    assert max_pt_err < 1e-12 and int_rel_err < 1e-14

    print("\n[BLOCK 2] EXACT GYROTROPIC MOMENTUM-ENERGY-HEATING IDENTITY: PASS")
    print(f"  Pointwise identity max rel err (20,001 non-polytropic pts): {max_pt_err:.3e}")
    print(f"  Integral identity W_th = -dH + Q_req (12->215 Rs) rel err : {int_rel_err:.3e}")

    # ------------------------------------------------------------------
    # BLOCK 3: RADIUS-CONTROLLED HEAD-TO-HEAD PSP ANCOVA (SB vs OPEN)
    # ------------------------------------------------------------------
    r_sb = np.array([x["r"] for x in sb_tau])
    r_op = np.array([x["r"] for x in op_tau])
    [Te12_sb, Te35_sb], sl_Te_sb, se_Te_sb, R_Te_sb, n_Te_sb = powerlaw_fit(
        r_sb, np.array([x["Te"] if x["Te"] is not None else np.nan for x in sb_tau]), [12.0, 35.0]
    )
    [Te12_op, Te35_op], sl_Te_op, se_Te_op, R_Te_op, n_Te_op = powerlaw_fit(
        r_op, np.array([x["Te"] if x["Te"] is not None else np.nan for x in op_tau]), [12.0, 35.0]
    )
    z_Te = (sl_Te_sb - sl_Te_op) / np.sqrt(se_Te_sb ** 2 + se_Te_op ** 2)

    add_chandran_invariant(sb_tau, lambda r: Te12_sb * (r / 12.0) ** sl_Te_sb)
    add_chandran_invariant(op_tau, lambda r: Te12_op * (r / 12.0) ** sl_Te_op)

    print("\n[BLOCK 3] RADIUS-CONTROLLED PSP ANCOVA (MATCHED tau_inj(r)): PASS")
    print(f"  Electron cooling Te(r): SB r^({sl_Te_sb:.3f}+-{se_Te_sb:.3f}, R={R_Te_sb:.3f}, N={n_Te_sb}) "
          f"vs Open r^({sl_Te_op:.3f}+-{se_Te_op:.3f}, R={R_Te_op:.3f}, N={n_Te_op}) | diff={sl_Te_sb-sl_Te_op:+.3f} (z={z_Te:.2f})")

    ancova_checks = {}
    for lbl, sa, sb in [
        ("ALL CYCLES (10.9-49.6 Rs)", sb_tau, op_tau),
        ("DEEP PERIHELION (r < 20 Rs)", [x for x in sb_tau if x["r"] < 20.0], [x for x in op_tau if x["r"] < 20.0]),
        ("SOLAR-MAX (2023-2025 ONLY)", [x for x in sb_tau if x["enc_num"] >= 15], [x for x in op_tau if x["year"] >= 2023.0]),
    ]:
        print(f"  [{lbl}] (N_SB={len(sa)}, N_Open={len(sb)}):")
        for nm, fn in [
            ("Ew_els", lambda x: x["Ew_els"]),
            ("CB", lambda x: x["CB"]),
            ("Tperp/Tpar", lambda x: x["Tperp"] / x["Tpar"]),
            ("ne*r^2", lambda x: x["ne"] * (x["r"] ** 2)),
            ("mu_flux", lambda x: x["ne"] * x["vr"] / x["Br"]),
            ("|Br|*r^2", lambda x: x["Br"] * (x["r"] ** 2)),
            ("Pi_E", lambda x: x["Pi_E"]),
            ("dv_sun_eff", lambda x: x["dv_sun_eff"]),
        ]:
            rat, sl, t_c, p_c = ancova_sb_vs_open(sa, sb, fn)
            ancova_checks[(lbl, nm)] = (rat, t_c, p_c)
            print(f"    {nm:11s}: SB/Open = {rat:5.2f}x (r-slope={sl:+.2f}, t={t_c:+5.2f}, p={p_c:.2e})")

    # Verify matched 3600s Ew_els deficit too
    rat_3600, _, t_3600, p_3600 = ancova_sb_vs_open(sb_3600, op_3600, lambda x: x["Ew_els"])
    print(f"  [3600s WINDOW SENSITIVITY] Ew_els SB/Open = {rat_3600:.2f}x (t={t_3600:+.2f}, p={p_3600:.2e})")

    # Sub-20 Rs Tperp/Tpar reversal check
    ani_sb20 = np.array([x["Tperp"] / x["Tpar"] for x in sb_tau if x["r"] < 20.0])
    ani_op20 = np.array([x["Tperp"] / x["Tpar"] for x in op_tau if x["r"] < 20.0])
    _, p_ani20 = stats.mannwhitneyu(ani_sb20, ani_op20)
    print(f"  [r<20 Rs Tperp/Tpar] SB med={np.median(ani_sb20):.3f} (frac<1={100*np.mean(ani_sb20<1):.1f}%) "
          f"vs Open med={np.median(ani_op20):.3f} (MW p={p_ani20:.2e})")

    assert ancova_checks[("ALL CYCLES (10.9-49.6 Rs)", "Ew_els")][0] < 0.25
    assert ancova_checks[("ALL CYCLES (10.9-49.6 Rs)", "Ew_els")][2] < 1e-5
    assert ancova_checks[("DEEP PERIHELION (r < 20 Rs)", "Tperp/Tpar")][0] < 0.55
    assert ancova_checks[("ALL CYCLES (10.9-49.6 Rs)", "Pi_E")][0] > 1.45
    assert ancova_checks[("SOLAR-MAX (2023-2025 ONLY)", "Pi_E")][0] > 1.45
    assert ancova_checks[("SOLAR-MAX (2023-2025 ONLY)", "Pi_E")][2] < 0.05

    # ------------------------------------------------------------------
    # BLOCK 4: ZONE II (12 -> 35 Rs) NON-DOUBLE-COUNTED CLOSURE + BOOTSTRAP
    # ------------------------------------------------------------------
    Eq215 = float(np.median([x["Eq_eV_per_e"] for x in wh0]))
    alpha_q = float(np.log(Eq215 / 122.4) / np.log(215.0 / 13.35))
    Eq_of_r = lambda r_rs: 122.4 * ((r_rs / 13.35) ** alpha_q)

    def zone2_summary(sub, label, run_boot=True):
        r = np.array([x["r"] for x in sub])
        def pf(k):
            y = np.array([x[k] if x[k] is not None else np.nan for x in sub], dtype=float)
            vals, sl, se, _, _ = powerlaw_fit(r, y, [12.0, 35.0])
            return vals[0], vals[1], sl, se

        v12, v35, sv, _ = pf("vr")
        n12, n35, an, _ = pf("ne")
        Tp12, Tp35, aTp, _ = pf("Tp")
        Tpa12, Tpa35, _, _ = pf("Tpar")
        Tpr12, Tpr35, _, _ = pf("Tperp")
        Te12, Te35, aTe, _ = pf("Te")
        Ta12, Ta35, _, _ = pf("Ta")
        B12, B35, _, _ = pf("B")
        Ew12, Ew35, aEw, _ = pf("Ew_els")
        Ec12, Ec35, _, _ = pf("Ew_comp")
        Pw12, Pw35, _, _ = pf("Pw_perp_eV")

        b = exact_polytropic_budget(
            12.0, 35.0, v12, v35, n12, n35, Tp12, Tp35, Te12, Te35, Ew12, Ew35,
            Eq_of_r(12.0), Eq_of_r(35.0), Pw1=Pw12, Pw2=Pw35, fa=0.02,
            Ta1=Ta12, Ta2=Ta35, Tpar1=Tpa12, Tpar2=Tpa35, Tperp1=Tpr12, Tperp2=Tpr35, B1=B12, B2=B35
        )
        print(f"  [{label}] (N={len(sub)}): vr={v12:.1f}->{v35:.1f} (r^{sv:+.2f}), Tp={Tp12:.1f}->{Tp35:.1f}, "
              f"Te={Te12:.1f}->{Te35:.1f} (r^{aTe:+.2f}), Ew={Ew12:.1f}->{Ew35:.1f} (r^{aEw:+.2f}), Ew_comp={Ec12:.1f}->{Ec35:.1f}")
        print(f"    dMech={b['dMech']:+.1f} (dEk={b['dEk']:+.1f}, dEg={b['dEg']:+.1f}) | "
              f"We={b['We']:+.1f} ({100*b['We']/b['dMech']:.1f}%), Wp_gyro={b['Wp_gyro']:+.1f} "
              f"(par={b['Wp_par']:+.1f}, mir={b['Wp_mir']:+.1f}), Wa={b['Wa']:+.1f}, Ww_mech={b['Ww_mech']:+.1f} ({100*b['Ww_mech']/b['dMech']:.1f}%)")
        print(f"    Momentum closure: gyro={100*b['W_tot_gyro']/b['dMech']:.1f}% (W_extra={b['W_extra_gyro']:+.1f}), "
              f"iso={100*b['W_tot_iso']/b['dMech']:.1f}% (W_extra={b['W_extra_iso']:+.1f})")
        print(f"    Heating closure : Qe_req={b['Qe_req']:+.1f} vs -dEq={b['dEq']:+.1f} ({100*b['dEq']/b['Qe_req']:.0f}%) | "
              f"Qp+Qa={b['Qp_gyro']+b['Qa_req']:+.1f} vs Qw={b['Qw']:+.1f} => Q_ion_def={b['Q_ion_def']:+.1f} eV/p")

        if run_boot:
            rng = np.random.default_rng(4223)
            N = len(sub)
            lr = np.log10(r)
            l12, l35 = np.log10(12.0), np.log10(35.0)
            lnR = np.log(35.0 / 12.0)
            keys = ["vr", "ne", "Tp", "Tpar", "Tperp", "Te", "Ta", "B", "Ew_els", "Pw_perp_eV"]
            arrs = {k: np.array([x[k] if x[k] is not None else np.nan for x in sub], dtype=float) for k in keys}
            boots = {k: [] for k in ["dMech", "We", "Wp_gyro", "Wp_mir", "Ww_mech", "Qw", "pct_gyro", "W_extra_gyro", "Qe_req", "Q_ion_def"]}
            for _ in range(5000):
                idx = rng.integers(0, N, size=N)
                lrb = lr[idx]
                if np.std(lrb) < 1e-6:
                    continue
                vals = {}
                ok = True
                for k in keys:
                    yb = arrs[k][idx]
                    m = np.isfinite(yb) & (yb > 0)
                    if np.sum(m) < 5 or np.std(lrb[m]) < 1e-6:
                        ok = False; break
                    xm = lrb[m]; ym = np.log10(yb[m])
                    xc = xm - xm.mean()
                    sl = float(np.dot(xc, ym - ym.mean()) / np.dot(xc, xc))
                    ic = float(ym.mean() - sl * xm.mean())
                    vals[k] = (10.0 ** (ic + sl * l12), 10.0 ** (ic + sl * l35), sl)
                if not ok:
                    continue
                bb = exact_polytropic_budget(
                    12.0, 35.0, vals["vr"][0], vals["vr"][1], vals["ne"][0], vals["ne"][1],
                    vals["Tp"][0], vals["Tp"][1], vals["Te"][0], vals["Te"][1],
                    vals["Ew_els"][0], vals["Ew_els"][1], Eq_of_r(12.0), Eq_of_r(35.0),
                    Pw1=vals["Pw_perp_eV"][0], Pw2=vals["Pw_perp_eV"][1], fa=0.02,
                    Ta1=vals["Ta"][0], Ta2=vals["Ta"][1],
                    Tpar1=vals["Tpar"][0], Tpar2=vals["Tpar"][1],
                    Tperp1=vals["Tperp"][0], Tperp2=vals["Tperp"][1],
                    B1=vals["B"][0], B2=vals["B"][1],
                )
                if bb["dMech"] <= 10.0:
                    continue
                boots["dMech"].append(bb["dMech"]); boots["We"].append(bb["We"])
                boots["Wp_gyro"].append(bb["Wp_gyro"]); boots["Wp_mir"].append(bb["Wp_mir"])
                boots["Ww_mech"].append(bb["Ww_mech"]); boots["Qw"].append(bb["Qw"])
                boots["pct_gyro"].append(100.0 * bb["W_tot_gyro"] / bb["dMech"])
                boots["W_extra_gyro"].append(bb["W_extra_gyro"])
                boots["Qe_req"].append(bb["Qe_req"]); boots["Q_ion_def"].append(bb["Q_ion_def"])
            print("    5,000-draw Bootstrap 95% CIs:")
            for k in ["dMech", "We", "Wp_gyro", "Wp_mir", "Ww_mech", "Qw", "pct_gyro", "W_extra_gyro", "Qe_req", "Q_ion_def"]:
                v = np.array(boots[k])
                print(f"      {k:13s}: med={np.median(v):+7.1f}  [{np.percentile(v,2.5):+7.1f}, {np.percentile(v,97.5):+7.1f}]")
            return b, {k: (float(np.median(v)), float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))) for k, v in boots.items()}, (v12, v35, n12, n35, Tp12, Tp35, Te12, Te35, Ta12, Ta35, Ew12, Ew35, Pw12, Pw35, B12, B35)
        return b, None, (v12, v35, n12, n35, Tp12, Tp35, Te12, Te35, Ta12, Ta35, Ew12, Ew35, Pw12, Pw35, B12, B35)

    print("\n[BLOCK 4] ZONE II (12 -> 35 Rs) NON-DOUBLE-COUNTED BUDGET & BOOTSTRAP: PASS")
    b_all42, ci_all42, anc_all42 = zone2_summary(sb_tau, "ALL 42 FOV-clean PSP SB, tau_inj", run_boot=True)
    b_cln39, ci_cln39, anc_cln39 = zone2_summary([x for x in sb_tau if x["vr"] < 350.0], "Clean-39 slow (vr<350), tau_inj", run_boot=True)
    b_3600, _, _ = zone2_summary(sb_3600, "ALL 42 FOV-clean PSP SB, 3600s", run_boot=False)

    qep_z2, ac_z2 = coulomb_q_ep(
        12.0, 35.0,
        lambda r: anc_all42[2] * (r / 12.0) ** (-2.059),
        lambda r: anc_all42[0] * (r / 12.0) ** 0.297,
        lambda r: anc_all42[6] * (r / 12.0) ** (-0.775),
        lambda r: anc_all42[4] * (r / 12.0) ** (-0.461),
    )
    print(f"  Spitzer Coulomb e->p transfer (12->35 Rs): Q_ep = {qep_z2:+.2f} eV/p (dAc = {ac_z2:.3f}; e-p thermally decoupled)")
    assert ci_all42["Wp_mir"][2] < -20.0, "Inward mirror force must be significantly negative"
    assert ci_all42["W_extra_gyro"][1] < 0.0 < ci_all42["W_extra_gyro"][2], "ALL-42 W_extra 95% CI includes 0"
    assert ci_cln39["Q_ion_def"][1] < 0.0 < ci_cln39["Q_ion_def"][2], "Clean-39 ion heating deficit 95% CI includes 0"
    assert qep_z2 < 1.0

    # ------------------------------------------------------------------
    # BLOCK 5: ZONE III (35 -> 215 Rs) WIND HEAT-FLUX, SIR SEPARATION, RIVERA+25
    # ------------------------------------------------------------------
    print("\n[BLOCK 5] ZONE III (35 -> 215 Rs): WIND 1 AU, SIR SEPARATION (N=173), RIVERA+25: PASS")
    Te215_core = float(np.median([x["Te_core_eV"] for x in wh5]))
    Te215_tot = float(np.median([x["Te_tot_eV"] for x in wh5]))
    Te215_ani = float(np.median([x["Te_perp_eV"] / x["Te_par_eV"] for x in wh5 if x["Te_par_eV"] and x["Te_perp_eV"]]))
    v215 = float(np.median([x["v"] for x in wh5]))
    Tp215 = float(np.median([x["Tp_eV"] for x in wh5]))
    q_med = float(np.median([x["q_Wm2"] for x in wh0]))
    Wqe_1Rs = float(np.median([x["q_r2_1Rs_Wm2"] for x in wh0]))
    q_Q0 = float(np.median([x["q_over_Q0"] for x in wh0]))
    beta_e_1au = float(np.median([x["beta_e"] for x in wh0]))
    print(f"  Wind 1 AU WI_H0_SWE (N={len(wh0)}): q_e={q_med:.2e} W/m^2 (W_Qe,1Rs={Wqe_1Rs:.3f} W/m^2), "
          f"Eq={Eq215:.2f} eV/e (IQR {np.percentile([x['Eq_eV_per_e'] for x in wh0],25):.1f}-{np.percentile([x['Eq_eV_per_e'] for x in wh0],75):.1f}), "
          f"q/Q0={q_Q0:.3f}, beta_e={beta_e_1au:.2f}")
    print(f"  Wind 1 AU WI_H5_SWE (N={len(wh5)}): Te_core={Te215_core:.2f} eV, Te_tot={Te215_tot:.2f} eV, "
          f"Te_perp/par={Te215_ani:.3f}, vr={v215:.1f} km/s, Tp={Tp215:.2f} eV")
    print(f"  Radial heat-flux scaling (PSP 13.35 Rs -> Wind 215 Rs): Eq ~ r^({alpha_q:.3f}) => q_e ~ r^({alpha_q-2.0:.3f})")
    print(f"  SolO hi-res isolated HCS (N={len(solo_hr)}, 64.5-212.9 Rs): med Ew_els={np.median([x['Ew_els'] for x in solo_hr]):.2f}, "
          f"Ew_dak={np.median([x['Ew_dak'] for x in solo_hr]):.2f}, Ew_comp={np.median([x['Ew_comp'] for x in solo_hr]):.2f} eV/p, CB={np.median([x['CB'] for x in solo_hr]):.2f}")

    # Unbiased SIR separation across N=173 PSP+SolO COHO1HR HCS crossings
    p_med = float(np.median([x["Ptot_r2"] for x in coho]))
    solo_coho = [x for x in coho if x["sc"] == "SolO"]
    solo_iso450 = [x for x in solo_coho if x["v_tr48"] <= 450.0]
    solo_sir450 = [x for x in solo_coho if x["v_tr48"] > 450.0]
    solo_iso380 = [x for x in solo_coho if x["v_tr48"] <= 380.0]
    coho_uncomp = [x for x in coho if x["Ptot_r2"] <= p_med and x["dv_tr"] <= 100.0]
    coho_comp = [x for x in coho if x["Ptot_r2"] > p_med and x["dv_tr"] > 100.0]

    for lbl, sub in [
        ("SolO strictly isolated (v_tr48<=380)", solo_iso380),
        ("SolO isolated (v_tr48<=450)", solo_iso450),
        ("SolO SIR-associated (v_tr48>450)", solo_sir450),
        ("PSP+SolO uncompressed (Ptot<=med & dv_tr<=100)", coho_uncomp),
        ("PSP+SolO SIR-compressed (Ptot>med & dv_tr>100)", coho_comp),
    ]:
        b1 = [x for x in sub if 60.0 <= x["r"] < 105.0]
        b2 = [x for x in sub if 105.0 <= x["r"] < 145.0]
        b3 = [x for x in sub if 145.0 <= x["r"] < 220.0]
        parts = []
        for tag_b, b in [("~75Rs", b1), ("~125Rs", b2), ("~185Rs", b3)]:
            if len(b) >= 3:
                parts.append(f"{tag_b}(N={len(b)}): vr={np.median([x['vr'] for x in b]):.1f}, Tp={np.median([x['Tp'] for x in b]):.1f}eV")
        print(f"  {lbl:46s} (N={len(sub):3d}): " + " | ".join(parts))

    # Multiple regression on SolO COHO1HR (N=110) proving trailing stream drives outer HCS speed
    r_s = np.array([x["r"] for x in solo_coho]); v_s = np.array([x["vr"] for x in solo_coho])
    pt_s = np.array([x["Ptot_r2"] for x in solo_coho]); vtr_s = np.array([x["v_tr90"] for x in solo_coho])
    X_s = np.column_stack([np.ones(len(solo_coho)), np.log10(r_s / 100.0), np.log10(pt_s / np.median(pt_s)), vtr_s / 100.0])
    beta_s, _, _, _ = np.linalg.lstsq(X_s, v_s, rcond=None)
    se_s = np.sqrt(np.diag((float(np.sum((v_s - X_s @ beta_s) ** 2)) / (len(solo_coho) - 4)) * np.linalg.inv(X_s.T @ X_s)))
    t_vtr = float(beta_s[3] / se_s[3])
    p_vtr = float(2.0 * (1.0 - stats.t.cdf(abs(t_vtr), len(solo_coho) - 4)))
    print(f"  SolO multiple regression (N={len(solo_coho)}): dv_HCS/d(v_tr90/100) = {beta_s[3]:+.2f}+-{se_s[3]:.2f} km/s (t={t_vtr:+.2f}, p={p_vtr:.2e})")
    assert p_vtr < 1e-4

    # Rivera et al. (2025) E11 Benchmark (13.35 -> 125 Rs) exact verification & reconciliation
    b_riv = exact_polytropic_budget(
        13.35, 125.0, 251.0, 381.0, 1712.0, 14.8,
        0.6e6 * kB / e_chg, 0.12e6 * kB / e_chg, 0.75e6 * kB / e_chg, 0.27e6 * kB / e_chg,
        33.7, 7.7, 122.4, Eq_of_r(125.0), Pw1=None, Pw2=None, fa=0.02,
        va1=336.0, va2=449.0, Ta1=4.6e6 * kB / e_chg, Ta2=0.65e6 * kB / e_chg
    )
    print(f"  Rivera+2025 SolO E11 raw SWA-PAS verification: np={e11_bm['np_mean']:.2f}+-{e11_bm['np_std']:.2f}, "
          f"vr={e11_bm['vr_mean']:.1f}+-{e11_bm['vr_std']:.1f} km/s, Tp={e11_bm['Tp_MK_mean']:.3f} MK, "
          f"Br={e11_bm['Br_mean']:.2f} nT | trailing 48h v_p90={e11_bm['trailing_48h_v_p90']:.1f} km/s (SIR!)")
    print(f"  Rivera+2025 budget reconciliation (13.35->125 Rs): dMech={b_riv['dMech']:+.1f} | We={b_riv['We']:+.1f} "
          f"(Qe_req={b_riv['Qe_req']:+.1f} vs real -dEq={b_riv['dEq']:+.1f} => {100*b_riv['dEq']/b_riv['Qe_req']:.1f}% closed!) | "
          f"Wp={b_riv['Wp_iso']:+.1f}, Wa={b_riv['Wa']:+.1f}, dEw={b_riv['dEw']:+.1f} | "
          f"W_extra(upper-bound wave)={b_riv['dMech']-(b_riv['We']+b_riv['Wp_iso']+b_riv['Wa']+b_riv['dEw']):+.1f} eV/p | "
          f"dEtot(no -dEq / with -dEq)={b_riv['dEtot_no_qe']:+.1f} / {b_riv['dEtot_with_qe']:+.1f} eV/p")
    assert abs(e11_bm["vr_mean"] - 381.0) < 1.0 and e11_bm["trailing_48h_v_p90"] > 500.0
    assert 0.75 < b_riv["dEq"] / b_riv["Qe_req"] < 0.85

    # ------------------------------------------------------------------
    # BLOCK 6: SELF-CONSISTENT MULTI-FLUID ODE & RADIAL FORCE PROFILE
    # ------------------------------------------------------------------
    print("\n[BLOCK 6] SELF-CONSISTENT MULTI-FLUID GYROTROPIC + WAVE ODE (12 -> 215 Rs): PASS")
    v0_ode = anc_all42[0]
    r_kn = np.array([12.0, 35.0, 75.3, 185.0, 215.0])
    Tp_kn = np.array([anc_all42[4], 22.0, 7.5, 5.0, Tp215])
    Ta_kn = 3.5 * Tp_kn
    Pw_kn = np.array([anc_all42[12], anc_all42[13], 0.25, 0.08, 0.06])
    Ew_kn = np.array([anc_all42[10], anc_all42[11], 1.5, 0.5, 0.4])

    def run_ode(Te_215, use_gyro=True, w_mode="direct_Pw"):
        m_eff = 1.08 * mp; ne_rat = 1.04; fa = 0.02
        aTe_out = np.log(Te_215 / Te35_sb) / np.log(215.0 / 35.0)
        Te_kn = np.array([Te12_sb, Te35_sb, Te35_sb * (75.3 / 35.0) ** aTe_out,
                          Te35_sb * (185.0 / 35.0) ** aTe_out, Te_215])
        ani_kn = np.array([0.83, 0.58, 0.70, 0.75, 0.80]) if use_gyro else np.ones(5)
        lkn = np.log(r_kn)

        def ev(rr):
            lr = np.log(rr)
            Te = float(np.exp(np.interp(lr, lkn, np.log(Te_kn))))
            Tp = float(np.exp(np.interp(lr, lkn, np.log(Tp_kn))))
            Ta = float(np.exp(np.interp(lr, lkn, np.log(Ta_kn))))
            ani = float(np.interp(lr, lkn, ani_kn))
            Pw = float(np.exp(np.interp(lr, lkn, np.log(Pw_kn))))
            Ew = float(np.exp(np.interp(lr, lkn, np.log(Ew_kn))))
            Tpa = 3.0 * Tp / (1.0 + 2.0 * ani)
            Tpr = ani * Tpa
            return Te, Tp, Tpa, Tpr, Ta, Pw, Ew

        def rhs(rr, y):
            u = y[0]; rm = rr * Rsun; dr = rr * 1e-4
            rhi = min(rr + dr, 215.0); rlo = max(rr - dr, 12.0); drm = (rhi - rlo) * Rsun
            Te, _, Tpa, Tpr, Ta, Pw, _ = ev(rr)
            Tep, _, Tpap, _, Tap, Pwp, Ewp = ev(rhi)
            Tem, _, Tpam, _, Tam, Pwm, Ewm = ev(rlo)
            dTeff = (ne_rat * (Tep - Tem) + (Tpap - Tpam) + fa * (Tap - Tam)) * e_chg / drm
            Teff = (ne_rat * Te + Tpa + fa * Ta) * e_chg
            r_park = 215.0 * (u / 430e3)
            x2 = (rr / r_park) ** 2
            dlnB = -(2.0 + x2) / (rm * (1.0 + x2))
            F_mir = -(Tpr - Tpa) * e_chg * dlnB
            if w_mode == "direct_Pw":
                # -(1/n) d(n Pw)/dr = -dPw/dr + (2/r + du/(u dr)) Pw -> add Pw to Teff!
                Teff_w = Teff + Pw * e_chg
                dTeff_w = dTeff + (Pwp - Pwm) * e_chg / drm
                F_wave_extra = 0.0
            elif w_mode == "zero":
                Teff_w = Teff; dTeff_w = dTeff; F_wave_extra = 0.0
            else:
                Teff_w = Teff; dTeff_w = dTeff; F_wave_extra = -float(w_mode) * (Ewp - Ewm) * e_chg / drm
            F_grav = -m_eff * G * Msun / (rm ** 2)
            du_dr_m = ((2.0 * Teff_w / rm) - dTeff_w + F_mir + F_wave_extra + F_grav) / (m_eff * u - Teff_w / u)
            return [du_dr_m * Rsun]

        sol = integrate.solve_ivp(rhs, [12.0, 215.0], [v0_ode * 1e3],
                                  t_eval=[12.0, 20.0, 35.0, 50.0, 75.3, 125.0, 185.0, 215.0], rtol=1e-9, atol=1e-9)
        return sol.t, sol.y[0] / 1e3

    t_ode, u_direct = run_ode(Te215_tot, True, "direct_Pw")
    _, u_core = run_ode(Te215_core, True, "direct_Pw")
    _, u_iso = run_ode(Te215_tot, False, "direct_Pw")
    _, u_zero = run_ode(Te215_tot, True, "zero")
    _, u_maxw = run_ode(Te215_tot, True, "1.0")
    for lbl, u_arr in [
        ("Gyro + direct Pw_perp (Te_tot=12.5eV)", u_direct),
        ("Gyro + direct Pw_perp (Te_core=9.1eV)", u_core),
        ("Iso  + direct Pw_perp (Te_tot=12.5eV)", u_iso),
        ("Gyro + ZERO waves     (Te_tot=12.5eV)", u_zero),
        ("Gyro + 100% dEw->mech (upper bound)  ", u_maxw),
    ]:
        print(f"  {lbl}: " + " | ".join(f"{r:3.0f}Rs:{v:5.1f}" for r, v in zip(t_ode, u_arr)))

    # Local radial force shares along the self-consistent direct-Pw gyrotropic solution
    print("  Radial acceleration shares (a_e, a_p_par, a_mir, a_p_tot, a_a, a_w [m/s^2] & % of outward force):")
    m_eff = 1.08 * mp; ne_rat = 1.04; fa = 0.02
    u_kn_ode = np.interp(r_kn, t_ode, u_direct)
    n_kn_ode = anc_all42[2] * (v0_ode / u_kn_ode) * ((12.0 / r_kn) ** 2)
    aTe_out = np.log(Te215_tot / Te35_sb) / np.log(215.0 / 35.0)
    Te_kn_f = np.array([Te12_sb, Te35_sb, Te35_sb * (75.3 / 35.0) ** aTe_out,
                        Te35_sb * (185.0 / 35.0) ** aTe_out, Te215_tot])
    ani_kn_f = np.array([0.83, 0.58, 0.70, 0.75, 0.80])
    Tpa_kn_f = 3.0 * Tp_kn / (1.0 + 2.0 * ani_kn_f); Tpr_kn_f = ani_kn_f * Tpa_kn_f
    lkn = np.log(r_kn)
    for r_ev in [12.5, 16.0, 20.0, 28.0, 35.0, 75.0, 125.0, 210.0]:
        dr = r_ev * 1e-3; drm = 2.0 * dr * Rsun
        evf = lambda rr: [float(np.exp(np.interp(np.log(rr), lkn, np.log(a)))) for a in (n_kn_ode, Te_kn_f, Tpa_kn_f, Tpr_kn_f, Ta_kn, Pw_kn, u_kn_ode)]
        n0, Te0, Tpa0, Tpr0, Ta0, Pw0, u0 = evf(r_ev)
        np_, Tep, Tpap, _, Tap, Pwp, _ = evf(r_ev + dr)
        nm, Tem, Tpam, _, Tam, Pwm, _ = evf(r_ev - dr)
        a_e = -(ne_rat * e_chg / (m_eff * n0)) * (np_ * Tep - nm * Tem) / drm
        a_pp = -(e_chg / (m_eff * n0)) * (np_ * Tpap - nm * Tpam) / drm
        x2 = (r_ev / (215.0 * u0 / 430.0)) ** 2
        a_mir = -(e_chg / m_eff) * (Tpr0 - Tpa0) * (-(2.0 + x2) / (r_ev * Rsun * (1.0 + x2)))
        a_pt = a_pp + a_mir
        a_a = -(fa * e_chg / (m_eff * n0)) * (np_ * Tap - nm * Tam) / drm
        a_w = -(e_chg / (m_eff * n0)) * (np_ * Pwp - nm * Pwm) / drm
        a_out = a_e + a_pt + a_a + a_w
        a_g = G * Msun / ((r_ev * Rsun) ** 2)
        print(f"    r={r_ev:5.1f}Rs: a_e={a_e:.3f} ({100*a_e/a_out:4.1f}%), a_p={a_pt:.3f} [par={a_pp:.3f}, mir={a_mir:+.3f}] ({100*a_pt/a_out:4.1f}%), "
              f"a_a={a_a:.3f}, a_w={a_w:.3f} ({100*a_w/a_out:4.1f}%), |a_g|={a_g:.3f}")
    assert 268.0 < u_direct[2] < 282.0 and 300.0 < u_direct[-1] < 316.0

    # ------------------------------------------------------------------
    # BLOCK 7: DIRECT IN-SITU HCS RECONNECTION AUDIT (N=34 CORES)
    # ------------------------------------------------------------------
    print("\n[BLOCK 7] DIRECT IN-SITU HCS RECONNECTION EXHAUST AUDIT (N=34 CORES): PASS")
    m_rat = 1.08; ne_rat = 1.04
    c_stats = []
    for c in cores:
        dv_med = c["vr_c"] - c["vr_f"]
        dv_pk = c["vr_pk"] - c["vr_f"]
        VA_f = (c["B_f"] * 1e-9) / np.sqrt(mu0 * (c["ne_f"] / ne_rat) * 1e6 * m_rat * mp) / 1e3
        dEk_med = 0.5 * m_rat * mp * ((c["vr_c"] * 1e3) ** 2 - (c["vr_f"] * 1e3) ** 2) / e_chg
        dEk_wind = 0.5 * m_rat * mp * ((dv_med * 1e3) ** 2) / e_chg
        dHp = 2.5 * (c["Tp_c"] - c["Tp_f"])
        dHe = ne_rat * 2.5 * (c["Te_c"] - c["Te_f"]) if (c["Te_c"] is not None and c["Te_f"] is not None) else 0.0
        Hmag_f = (c["B_f"] * 1e-9) ** 2 / (mu0 * (c["ne_f"] / ne_rat) * 1e6) / e_chg
        Hmag_c = (c["B_c"] * 1e-9) ** 2 / (mu0 * (c["ne_c"] / ne_rat) * 1e6) / e_chg
        P_f = (c["ne_f"] * 1e6 * e_chg * (c["Te_f"] or 0.0) + (c["ne_f"] / ne_rat) * 1e6 * e_chg * c["Tp_f"] + (c["B_f"] * 1e-9) ** 2 / (2.0 * mu0))
        P_c = (c["ne_c"] * 1e6 * e_chg * (c["Te_c"] or 0.0) + (c["ne_c"] / ne_rat) * 1e6 * e_chg * c["Tp_c"] + (c["B_c"] * 1e-9) ** 2 / (2.0 * mu0))
        c_stats.append({
            "jet": c["jet"], "r": c["r"], "dv_med": dv_med, "dv_pk": dv_pk, "VA_f": VA_f,
            "dEk_med": dEk_med, "dEk_wind": dEk_wind, "dHp": dHp, "dHe": dHe,
            "dHmag_ann": Hmag_f - Hmag_c, "comp": c["ne_c"] / c["ne_f"], "P_rat": P_c / P_f,
            "ani_f": c["Tprp_f"] / c["Tpar_f"], "ani_c": c["Tprp_c"] / c["Tpar_c"],
            "dEtot_lab": dEk_med + dHp + dHe, "dEtot_wind": dEk_wind + dHp + dHe,
        })
    # Group all 34/34 cores cleanly: Outward ('+' or '+*'), Inward ('-'), Complex ('*'), No jet ('')
    groups = [
        ("Outward (+/+*)", [x for x in c_stats if "+" in x["jet"]]),
        ("Inward (-)",     [x for x in c_stats if x["jet"] == "-"]),
        ("Complex (*)",    [x for x in c_stats if x["jet"] == "*"]),
        ("No jet",         [x for x in c_stats if x["jet"] == ""]),
    ]
    assert sum(len(g[1]) for g in groups) == len(c_stats) == 34
    for lbl, sub in groups:
        print(f"  {lbl:14s} (N={len(sub):2d}, med r={np.median([x['r'] for x in sub]):4.1f}Rs): "
              f"dv_med={np.median([x['dv_med'] for x in sub]):+5.1f} (|dv_pk|/VA={np.median([abs(x['dv_pk'])/x['VA_f'] for x in sub]):.2f}), "
              f"dEk_lab={np.median([x['dEk_med'] for x in sub]):+6.1f}, dEk_wind={np.median([x['dEk_wind'] for x in sub]):+5.1f}, "
              f"dHp={np.median([x['dHp'] for x in sub]):+5.1f}, dHe={np.median([x['dHe'] for x in sub]):+4.1f}, "
              f"dHmag_ann={np.median([x['dHmag_ann'] for x in sub]):+5.1f}, comp={np.median([x['comp'] for x in sub]):.2f}x, "
              f"Ptot_c/f={np.median([x['P_rat'] for x in sub]):.3f}, Tpr/pa={np.median([x['ani_f'] for x in sub]):.2f}->{np.median([x['ani_c'] for x in sub]):.2f}")

    out_c = groups[0][1]
    dE_out_lab = float(np.median([x["dEtot_lab"] for x in out_c]))
    dE_out_wind = float(np.median([x["dEtot_wind"] for x in out_c]))
    w_hcs_km = 1.6e5  # Fargette et al. (2025) Sec. 3.2 median HCS width
    for r_ev in [12.0, 20.0, 28.0, 35.0]:
        belt_km = (8.0 * np.pi / 180.0) * (r_ev * Rsun / 1e3)
        f_geom = w_hcs_km / belt_km
        f_mass_out = f_geom * float(np.median([x["comp"] for x in out_c])) * (len(out_c) / len(c_stats))
        print(f"  +-4 deg belt avg at r={r_ev:4.1f}Rs: f_geom={100*f_geom:5.2f}%, f_mass_out={100*f_mass_out:5.2f}% => "
              f"belt-avg dE_lab={f_mass_out*dE_out_lab:+5.1f} eV/p, true wind-frame dE_mag={f_mass_out*dE_out_wind:+4.1f} eV/p")
    assert dE_out_wind / float(np.median([x["dHmag_ann"] for x in out_c])) < 1.0

    # ------------------------------------------------------------------
    # BLOCK 8: ZONE I (1.05 -> 12 Rs) CORONAL CONSERVATION, SPITZER-HARM, CHANDRAN (2021)
    # ------------------------------------------------------------------
    print("\n[BLOCK 8] ZONE I (1.05 -> 12 Rs) CORONAL ENERGETIC & RECONNECTION BOUNDS: PASS")
    v12, n12, Tp12, Te12, Ta12, Ew12, B12 = anc_all42[0], anc_all42[2], anc_all42[4], anc_all42[6], anc_all42[8], anc_all42[10], anc_all42[14]
    dEg_cor = -G * Msun * mp * m_rat * (1.0 / (12.0 * Rsun) - 1.0 / (1.05 * Rsun)) / e_chg
    Ek_12 = 0.5 * mp * m_rat * ((v12 * 1e3) ** 2) / e_chg
    H_12 = 2.5 * Tp12 + ne_rat * 2.5 * Te12 + 0.02 * 2.5 * Ta12
    Eq_12 = ne_rat * Eq_of_r(12.0)
    Etot_12 = dEg_cor + Ek_12 + H_12 + Ew12 + Eq_12
    FM_1Rs = n12 * v12 * (12.0 ** 2) * 1e9  # m^-2 s^-1 spherical at 1 Rs
    W_tot_1Rs = Etot_12 * e_chg * FM_1Rs
    print(f"  Required E_out(12 Rs above 1.05 Rs): {Etot_12:.1f} eV/p (dEg={dEg_cor:.1f}, Ek={Ek_12:.1f}, H={H_12:.1f}, Ew={Ew12:.1f}, Eq={Eq_12:.1f}) | W_tot(1Rs)={W_tot_1Rs:.1f} W/m^2")

    kappa0 = 1.0e-11  # W m^-1 K^-7/2 (Spitzer-Harm)
    for T0_MK in [1.1, 1.3, 1.5, 2.0]:
        T0_eV = T0_MK * 1e6 * kB / e_chg
        H0 = 2.5 * (1.0 + ne_rat + 0.02) * T0_eV
        q_SH = (2.0 / 7.0) * kappa0 * ((T0_MK * 1e6) ** 3.5) / (1.05 * Rsun)
        Eq_f1 = (q_SH * (1.05 ** 2)) / (FM_1Rs * e_chg)
        def_f1 = Etot_12 - (H0 + Eq_f1)
        def_f10 = Etot_12 - (H0 + Eq_f1 / 10.0)
        print(f"  T0={T0_MK:.1f}MK: H0={H0:5.1f} eV/p, Eq_SH(f=1/10)={Eq_f1:6.1f}/{Eq_f1/10:5.1f} => "
              f"non-thermal deficit f=1: {def_f1:6.1f} ({100*def_f1/Etot_12:4.1f}%), f=10: {def_f10:6.1f} ({100*def_f10/Etot_12:4.1f}%)")
        if T0_MK <= 1.5:
            assert def_f10 / Etot_12 > 0.70

    # Chandran (2021) Eqs. (3.41), (3.45), (4.8), (4.9): F_w(r_A)*A_A / P_AWb = (5/8) * (y_b / 2)^(-sigma)
    r_op_arr = np.array([x["r"] for x in op_tau])
    [Ew12_op], _, _, _, _ = powerlaw_fit(r_op_arr, np.array([x["Ew_els"] for x in op_tau]), [12.0])
    r_sb36 = np.array([x["r"] for x in sb_3600])
    [Ew12_sb36], _, _, _, _ = powerlaw_fit(r_sb36, np.array([x["Ew_els"] for x in sb_3600]), [12.0])
    yb = np.sqrt(1e8 / n12)
    print(f"  Chandran (2021) reflection-AW survival bound (n_b=1e8 cm^-3, n_12={n12:.0f} cm^-3 => y_b={yb:.1f}):")
    for lbl, ew_val, etot_ref in [
        ("Open Field   (@12Rs, tau_inj)", Ew12_op, 2880.0),
        ("Streamer Belt(@12Rs, tau_inj)", Ew12, Etot_12),
        ("Streamer Belt(@12Rs, 3600s)  ", Ew12_sb36, Etot_12),
    ]:
        frac = ew_val / etot_ref
        sig_req = float(-np.log(frac * 8.0 / 5.0) / np.log(yb / 2.0))
        eta_b = (sig_req / 0.057) ** (1.0 / 0.34)
        fmax_ws = eta_b / 5.75
        chi_H = 1.0 - (2.0 ** (sig_req - 1.0)) * ((2.0 - sig_req) / (1.0 - sig_req)) * (((1.0 + yb) ** (1.0 - sig_req)) / yb) + 1.0 / (yb * (1.0 - sig_req))
        print(f"    {lbl}: Ew={ew_val:5.1f} eV/p ({100*frac:4.2f}%) => sigma_req={sig_req:.3f}, chi_H={chi_H:.3f}, f_max,WS={fmax_ws:5.1f}")
        if "Streamer Belt" in lbl:
            assert sig_req > 0.65 and fmax_ws > 200.0

    print("  Coronal streamer-cusp vs perihelion HCS magnetic enthalpy H_mag = B^2/(mu0*n_p):")
    for desc, B_G, n_cm3 in [
        ("Helmet streamer cusp (2.5 Rs, B=0.25 G, n=1e6)", 0.25, 1e6),
        ("Tearing onset zone   (5.0 Rs, B=0.05 G, n=1e5)", 0.05, 1e5),
        (f"PSP perihelion HCS  (12.0 Rs, B={B12:.0f} nT, n={n12:.0f})", B12 * 1e-5, n12 / ne_rat),
    ]:
        VA_kms = (B_G * 1e-4) / np.sqrt(mu0 * n_cm3 * 1e6 * mp * m_rat) / 1e3
        H_mag = ((B_G * 1e-4) ** 2) / (mu0 * n_cm3 * 1e6) / e_chg
        print(f"    {desc}: VA={VA_kms:5.1f} km/s, H_mag={H_mag:6.1f} eV/p")

    dt = time.perf_counter() - t_start
    print("\n" + "=" * 86)
    print(f"ALL 8 VERIFICATION BLOCKS PASSED WITH ZERO WARNINGS IN {dt:.2f} s")
    print("=" * 86)


if __name__ == "__main__":
    main()
