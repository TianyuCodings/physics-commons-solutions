"""
Standalone pure-NumPy/SciPy analysis script for PC-002654.
Reads all per-run production PIC outputs from outputs/*.json and computes:
  - Table 1: Series A upstream (beta_i, beta_e) scaling & 1D / joint 2D power-law fits
  - Table 2: Series B guide-field (Bg/B0) scaling & 3-way decomposition percentages
  - Table 3: Series C inflow-asymmetry scaling & direct Eq. (7) control-volume budget
             (including Delta_Sigma_flux, Delta_Sigma_unsteady, and coarse-graining)
  - Table 4: Temporal evolution at fixed corresponding stages (Onset -> Growth -> Peak -> Developed)
  - Table 5: Series D convergence & mass-ratio checks + Global Eq. (6) sign verification

Uses Python 3 stdlib + numpy + scipy ONLY (no numba, no network).
"""

import os
import json
import math
import numpy as np
from scipy.integrate import quad
from scipy.signal import savgol_filter

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUTDIR = os.path.join(SCRIPT_DIR, "outputs")


def load_all_runs(outdir=DEFAULT_OUTDIR):
    """Load all per-run JSON outputs indexed by case name."""
    runs = {}
    if not os.path.isdir(outdir):
        return runs
    for fn in sorted(os.listdir(outdir)):
        if fn.endswith(".json") and fn != "manifest.json":
            with open(os.path.join(outdir, fn)) as f:
                d = json.load(f)
            runs[d["config"]["name"]] = d
    return runs


def compute_reconnection_stages(run):
    """Compute onset time t0, peak reconnection rate R_peak, and peak time t_peak
    directly from the raw flux_ts time series using a uniform-grid Savitzky-Golay
    derivative (window ~2.2 Omega_ci1^-1, excluding any irregular final sub-step)."""
    c = run["config"]
    fts = run["flux_ts"]
    ts = np.array([r["t"] for r in fts], dtype=float)
    dpsi = np.array([r["dpsi"] for r in fts], dtype=float)
    dt_med = float(np.median(np.diff(ts)))
    if len(ts) > 3 and (ts[-1] - ts[-2]) < 0.5 * dt_med:
        ts = ts[:-1]
        dpsi = dpsi[:-1]
    win = 11 if len(ts) >= 11 else (len(ts) | 1)
    dpsi_s = savgol_filter(dpsi, window_length=win, polyorder=2)
    dpsi_dt = savgol_filter(dpsi, window_length=win, polyorder=2, deriv=1, delta=dt_med)
    R = dpsi_dt / (c["B_eff"] * c["VA_asym"])

    onset_thresh = 0.08 * c["B_bar"]
    idx_on = np.where(dpsi_s >= onset_thresh)[0]
    t0 = float(ts[idx_on[0]]) if len(idx_on) > 0 else float(ts[0])

    # Search for peak R(t) at t >= t0, excluding the final 1.0 Omega_ci^-1 edge window
    mask = (ts >= t0) & (ts <= ts[-1] - 1.0)
    if not np.any(mask):
        mask = ts >= t0
    idx_pk = int(np.argmax(np.where(mask, R, -1e9)))
    tpk = float(ts[idx_pk])
    Rpk = float(R[idx_pk])
    return t0, tpk, Rpk


def active_window_records(run):
    """Select diagnostic snapshots inside the fixed active reconnection window
    [t0 + 2.0, min(max(t_peak + 6.0, t0 + 8.0), t_max)]."""
    t0, tpk, _ = compute_reconnection_stages(run)
    diags = run["diagnostics"]
    if not diags:
        return []
    t_lo = t0 + 2.0
    t_hi = min(max(tpk + 6.0, t0 + 8.0), diags[-1]["t"] + 1e-9)
    sel = [r for r in diags if t_lo - 1e-6 <= r["t"] <= t_hi + 1e-6]
    if not sel:
        sel = [r for r in diags if r["t"] >= t0 - 1e-6]
    return sel if sel else diags[-3:]


def active_mean(run, species, region, key):
    recs = active_window_records(run)
    vals = [r[species][region][key] for r in recs if key in r[species].get(region, {})]
    return float(np.mean(vals)) if vals else 0.0


def active_sem(run, species, region, key):
    recs = active_window_records(run)
    vals = [r[species][region][key] for r in recs if key in r[species].get(region, {})]
    if len(vals) < 2:
        return 0.0
    return float(np.std(vals, ddof=1) / math.sqrt(len(vals)))


def stage_snapshots(run):
    """Extract the four corresponding stage snapshots:
      Onset (t0), Growth (t0 + 0.5*tau_g), Peak (t_peak), Developed (t_peak + 0.6*tau_g),
    where tau_g = max(t_peak - t0, 2.0)."""
    t0, tpk, _ = compute_reconnection_stages(run)
    tau_g = max(tpk - t0, 2.0)
    diags = run["diagnostics"]
    t_max = diags[-1]["t"]
    targets = [
        ("Onset", t0),
        ("Growth", t0 + 0.5 * tau_g),
        ("Peak", tpk),
        ("Developed", min(tpk + 0.6 * tau_g, t_max)),
    ]
    out = []
    for label, tt in targets:
        best = min(diags, key=lambda r: abs(r["t"] - tt))
        out.append((label, best))
    return out


def power_law_fit_1d(xs, ys):
    """OLS fit log(y) = log(A) + p * log(x). Returns (A, p, se_p, R2)."""
    lx = np.log(np.asarray(xs, dtype=float))
    ly = np.log(np.asarray(ys, dtype=float))
    n = len(lx)
    X = np.column_stack([np.ones(n), lx])
    coef, _, _, _ = np.linalg.lstsq(X, ly, rcond=None)
    pred = X @ coef
    ss_res = float(np.sum((ly - pred) ** 2))
    ss_tot = float(np.sum((ly - np.mean(ly)) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    dof = max(n - 2, 1)
    cov = (ss_res / dof) * np.linalg.inv(X.T @ X)
    se_p = float(np.sqrt(cov[1, 1]))
    return float(np.exp(coef[0])), float(coef[1]), se_p, r2


def power_law_fit_2d(bi, be, ys):
    """Joint OLS fit log(y) = log(A) + p_i * log(beta_i) + p_e * log(beta_e).
    Returns (A, p_i, se_pi, p_e, se_pe, R2)."""
    lbi = np.log(np.asarray(bi, dtype=float))
    lbe = np.log(np.asarray(be, dtype=float))
    ly = np.log(np.asarray(ys, dtype=float))
    n = len(ly)
    X = np.column_stack([np.ones(n), lbi, lbe])
    coef, _, _, _ = np.linalg.lstsq(X, ly, rcond=None)
    pred = X @ coef
    ss_res = float(np.sum((ly - pred) ** 2))
    ss_tot = float(np.sum((ly - np.mean(ly)) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    dof = max(n - 3, 1)
    cov = (ss_res / dof) * np.linalg.inv(X.T @ X)
    return (float(np.exp(coef[0])), float(coef[1]), float(np.sqrt(cov[1, 1])),
            float(coef[2]), float(np.sqrt(cov[2, 2])), r2)


def theoretical_asym_mixing(beta_i1, beta_e1, B2, n2):
    """Compute fine-grained Cassak-Shay mixing terms (Delta S_mix,T, Delta S_mix,n = D_KL(eta||phi))
    and exact coarse-grained isotropic zero-drift mixing KL divergence (Delta S_mix,T - J)."""
    B1, n1 = 1.0, 1.0
    P1 = 0.5 * (beta_i1 + beta_e1)
    P2 = P1 + 0.5 * (B1 * B1 - B2 * B2)
    T1 = P1 / n1
    T2 = P2 / n2
    eta1 = (n1 * B2) / (n1 * B2 + n2 * B1)
    eta2 = 1.0 - eta1
    phi1 = B2 / (B1 + B2)
    phi2 = 1.0 - phi1
    n_out = (n1 * B2 + n2 * B1) / (B1 + B2)
    T_mix = eta1 * T1 + eta2 * T2
    mix_T = 1.5 * math.log(T_mix / (T1 ** eta1 * T2 ** eta2))
    mix_n = -math.log(n_out / (n1 ** eta1 * n2 ** eta2))
    # Verify exact identity mix_n == D_KL(eta || phi)
    dkl_eta_phi = eta1 * math.log(eta1 / phi1) + eta2 * math.log(eta2 / phi2)
    # Exact isotropic zero-drift coarse-grained KL divergence D_KL(eta1 N(0,T1)+eta2 N(0,T2) || N(0,T_mix))
    if abs(T1 - T2) < 1e-12:
        kl_cg_iso = 0.0
        js_vel = 0.0
    else:
        def integrand(v):
            f = (eta1 * (2.0 * math.pi * T1) ** (-1.5) * math.exp(-0.5 * v * v / T1)
                 + eta2 * (2.0 * math.pi * T2) ** (-1.5) * math.exp(-0.5 * v * v / T2))
            return -4.0 * math.pi * v * v * f * math.log(max(f, 1e-300))
        h_mix, _ = quad(integrand, 0.0, 22.0 * math.sqrt(max(T1, T2)), limit=200)
        h_M = 1.5 * math.log(2.0 * math.pi * math.e * T_mix)
        kl_cg_iso = max(0.0, h_M - h_mix)
        h1 = 1.5 * math.log(2.0 * math.pi * math.e * T1)
        h2 = 1.5 * math.log(2.0 * math.pi * math.e * T2)
        js_vel = h_mix - (eta1 * h1 + eta2 * h2)
    return {
        "eta1": eta1, "phi1": phi1, "T1": T1, "T2": T2, "n_out": n_out,
        "mix_T": mix_T, "mix_n": mix_n, "dkl_eta_phi": dkl_eta_phi,
        "mix_total_fine": mix_T + mix_n,
        "js_vel": js_vel, "kl_cg_iso": kl_cg_iso,
    }


def eval_eq6_summary(run, species="i"):
    """Summarize Global Eq. (6) balance across active times (t >= max(4.0, t0 - 2.0))."""
    diags = run["diagnostics"]
    t_cut = max(4.0, run["summary"]["t0"] - 2.0)
    sel = [r[f"eq6_{species}"] for r in diags if r["t"] >= t_cut - 1e-6]
    if len(sel) < 3:
        sel = [r[f"eq6_{species}"] for r in diags]
    lhs = np.array([q["neg_dSM_dt"] for q in sel])
    dSrel = np.array([q["dSrel_dt"] for q in sel])
    rhs_ok = np.array([q["rhs_eq6_correct"] for q in sel])
    rhs_bad = np.array([q["rhs_eq6_wrong_sign"] for q in sel])
    piD_t = np.array([-q["int_PiD_over_T"] for q in sel])
    q_t = np.array([-q["int_q_grad_invT_cons"] for q in sel])
    ibp_err = float(max(abs(q["int_neg_divq_over_T"] - q["int_q_grad_invT_cons"]) for q in sel))
    corr_ok = float(np.corrcoef(lhs, rhs_ok)[0, 1]) if np.std(lhs) > 1e-12 and np.std(rhs_ok) > 1e-12 else 0.0
    corr_bad = float(np.corrcoef(lhs, rhs_bad)[0, 1]) if np.std(lhs) > 1e-12 and np.std(rhs_bad) > 1e-12 else 0.0
    dt_d = diags[1]["t"] - diags[0]["t"] if len(diags) > 1 else 1.0
    return {
        "corr_correct": corr_ok, "corr_wrong": corr_bad, "max_ibp_err": ibp_err,
        "int_neg_dSM": float(np.sum(lhs) * dt_d),
        "int_dSrel": float(np.sum(dSrel) * dt_d),
        "int_neg_PiD_T": float(np.sum(piD_t) * dt_d),
        "int_neg_q_grad_invT": float(np.sum(q_t) * dt_d),
        "int_rhs_correct": float(np.sum(rhs_ok) * dt_d),
        "int_rhs_wrong": float(np.sum(rhs_bad) * dt_d),
    }


def eval_eq7_time_integrated(run, species="i"):
    """Evaluate exact time-integrated control-volume Eq. (7) budget over the active window."""
    recs = active_window_records(run)
    diags = run["diagnostics"]
    dt_d = diags[1]["t"] - diags[0]["t"] if len(diags) > 1 else 1.0
    N_out = sum(r[f"eq7_{species}"]["Phi_N_out"] for r in recs) * dt_d
    N_in1 = sum(r[f"eq7_{species}"]["Phi_N_in1"] for r in recs) * dt_d
    N_in2 = sum(r[f"eq7_{species}"]["Phi_N_in2"] for r in recs) * dt_d
    N_in = N_in1 + N_in2
    dN = sum(r[f"eq7_{species}"]["dN_dt"] for r in recs) * dt_d
    S_M_out = sum(r[f"eq7_{species}"]["Phi_sM_out"] for r in recs) * dt_d
    S_rel_out = sum(r[f"eq7_{species}"]["Phi_srel_out"] for r in recs) * dt_d
    S_in = sum(r[f"eq7_{species}"]["Phi_s_in"] for r in recs) * dt_d
    S_Jth = sum(r[f"eq7_{species}"]["Phi_Jth"] for r in recs) * dt_d
    S_qT = sum(r[f"eq7_{species}"]["Phi_qT"] for r in recs) * dt_d
    dStot = sum(r[f"eq7_{species}"]["dStot_cv_dt"] for r in recs) * dt_d

    out = {
        "N_out": N_out, "N_in1": N_in1, "N_in2": N_in2, "N_in": N_in, "dN": dN,
        "cont_err": dN + N_out - N_in,
        "valid_outflow": (N_out > 0.25 and N_in > 0.25),
    }
    if out["valid_outflow"]:
        s_in_avg = S_in / N_in
        neg_srel_out = -S_rel_out / N_out
        dsM_meas = S_M_out / N_out - s_in_avg
        dSig_flux = S_Jth / N_out
        dSig_qT = S_qT / N_out
        dSig_unst = (dStot - s_in_avg * dN) / N_out
        dSig_cg = dsM_meas + dSig_flux + dSig_unst - neg_srel_out
        out.update({
            "eta1_meas": N_in1 / N_in,
            "neg_srel_out": neg_srel_out,
            "dsM_meas": dsM_meas,
            "dSigma_flux": dSig_flux,
            "dSigma_flux_qT": dSig_qT,
            "dSigma_unsteady": dSig_unst,
            "dSigma_cg": dSig_cg,
        })
    return out


def analyze_all(outdir=DEFAULT_OUTDIR, verbose=True):
    """Run complete analysis and return structured dictionary of all tables, fits, and budgets."""
    runs = load_all_runs(outdir)
    if not runs:
        raise FileNotFoundError(f"No production JSON files found in {outdir}")

    # Series lists
    series_A = ["A1_lowbeta", "A5_lowBi", "A7_lowBe", "R0_base", "A2_medbeta",
                "A6_highBi", "A4_highBe", "C0_sym", "A3_highbeta"]
    series_B = ["R0_base", "B1_Bg05", "B2_Bg10", "B2b_Bg15", "B3_Bg20"]
    series_C = ["C0_sym", "C1_asym_n", "C2_asym_B", "C3_asym_mp", "C4_asym_mp_Bg"]
    series_D = ["R0_base", "D1_ppc96", "D2_hires", "D3_mr25"]

    series_A = [k for k in series_A if k in runs]
    series_B = [k for k in series_B if k in runs]
    series_C = [k for k in series_C if k in runs]
    series_D = [k for k in series_D if k in runs]

    # Table 1: Series A
    t1_rows = []
    for k in series_A:
        r = runs[k]; c = r["config"]; s = r["summary"]
        t0, tpk, Rpk = compute_reconnection_stages(r)
        e_rat = active_mean(r, "e", "EDR", "dE_rel_abs") / max(active_mean(r, "e", "EDR", "dE_int_abs"), 1e-12)
        i_rat = active_mean(r, "i", "EDR", "dE_rel_abs") / max(active_mean(r, "i", "EDR", "dE_int_abs"), 1e-12)
        e_dg_net = active_mean(r, "e", "EDR", "dE_gauss_abs") - active_mean(r, "e", "Up", "dE_gauss_abs")
        i_dg_net = active_mean(r, "i", "EDR", "dE_gauss_abs") - active_mean(r, "i", "Up", "dE_gauss_abs")
        e_rat_g = e_dg_net / max(active_mean(r, "e", "EDR", "dE_int_abs"), 1e-12)
        i_rat_g = i_dg_net / max(active_mean(r, "i", "EDR", "dE_int_abs"), 1e-12)
        t1_rows.append({
            "name": k, "beta_i1": c["beta_i1"], "beta_e1": c["beta_e1"],
            "beta_tot": c["beta_i1"] + c["beta_e1"],
            "t0": t0, "t_peak": tpk, "R_peak": Rpk, "dU_pct": s["dU_pct"],
            "e_EDR": active_mean(r, "e", "EDR", "s_rel"),
            "e_EDR_sem": active_sem(r, "e", "EDR", "s_rel"),
            "e_EDR_an": active_mean(r, "e", "EDR", "s_aniso"),
            "e_EDR_ag": active_mean(r, "e", "EDR", "s_agyro"),
            "e_EDR_ho": active_mean(r, "e", "EDR", "s_ho"),
            "e_IDR": active_mean(r, "e", "IDR", "s_rel"),
            "e_Exh": active_mean(r, "e", "Exh", "s_rel"),
            "e_Up": active_mean(r, "e", "Up", "s_rel"),
            "e_ratio": e_rat, "e_ratio_G": e_rat_g, "e_dEg_net": e_dg_net,
            "i_EDR": active_mean(r, "i", "EDR", "s_rel"),
            "i_EDR_sem": active_sem(r, "i", "EDR", "s_rel"),
            "i_EDR_an": active_mean(r, "i", "EDR", "s_aniso"),
            "i_EDR_ag": active_mean(r, "i", "EDR", "s_agyro"),
            "i_EDR_ho": active_mean(r, "i", "EDR", "s_ho"),
            "i_IDR": active_mean(r, "i", "IDR", "s_rel"),
            "i_Exh": active_mean(r, "i", "Exh", "s_rel"),
            "i_Up": active_mean(r, "i", "Up", "s_rel"),
            "i_ratio": i_rat, "i_ratio_G": i_rat_g, "i_dEg_net": i_dg_net,
        })

    # Power-law fits across Series A (both 1D own-beta, 1D total-beta, and 2D joint (beta_i, beta_e))
    fits = {}
    bi_arr = [row["beta_i1"] for row in t1_rows]
    be_arr = [row["beta_e1"] for row in t1_rows]
    bt_arr = [row["beta_tot"] for row in t1_rows]
    for sp, own_arr in [("i", bi_arr), ("e", be_arr)]:
        for reg in ["EDR", "IDR", "Exh"]:
            vals = [max(abs(row[f"{sp}_{reg}"]), 1e-4) for row in t1_rows]
            A1, p1, sep1, r2_1 = power_law_fit_1d(own_arr, vals)
            At, pt, sept, r2_t = power_law_fit_1d(bt_arr, vals)
            A2, pi2, sepi2, pe2, sepe2, r2_2 = power_law_fit_2d(bi_arr, be_arr, vals)
            fits[f"{sp}_{reg}"] = {
                "own_1d": {"A": A1, "p": p1, "se": sep1, "R2": r2_1},
                "tot_1d": {"A": At, "p": pt, "se": sept, "R2": r2_t},
                "joint_2d": {"A": A2, "p_i": pi2, "se_i": sepi2, "p_e": pe2, "se_e": sepe2, "R2": r2_2},
            }

    # Table 2: Series B
    t2_rows = []
    for k in series_B:
        r = runs[k]; c = r["config"]; s = r["summary"]
        t0, tpk, Rpk = compute_reconnection_stages(r)
        def shares(sp, reg):
            an = active_mean(r, sp, reg, "s_aniso")
            ag = active_mean(r, sp, reg, "s_agyro")
            ho = active_mean(r, sp, reg, "s_ho")
            tot = an + ag + ho
            denom = tot if abs(tot) > 1e-12 else -1e-12
            return 100.0 * an / denom, 100.0 * ag / denom, 100.0 * ho / denom
        t2_rows.append({
            "name": k, "Bg": c["Bg"], "t0": t0, "t_peak": tpk, "R_peak": Rpk,
            "e_EDR": active_mean(r, "e", "EDR", "s_rel"),
            "e_EDR_pct": shares("e", "EDR"),
            "e_IDR": active_mean(r, "e", "IDR", "s_rel"),
            "e_Exh": active_mean(r, "e", "Exh", "s_rel"),
            "e_Exh_pct": shares("e", "Exh"),
            "i_EDR": active_mean(r, "i", "EDR", "s_rel"),
            "i_EDR_pct": shares("i", "EDR"),
            "i_IDR": active_mean(r, "i", "IDR", "s_rel"),
            "i_Exh": active_mean(r, "i", "Exh", "s_rel"),
            "i_Exh_pct": shares("i", "Exh"),
        })

    # Table 3: Series C + direct Eq. (7) budgets
    t3_rows = []
    for k in series_C:
        r = runs[k]; c = r["config"]; s = r["summary"]
        t0, tpk, Rpk = compute_reconnection_stages(r)
        th = theoretical_asym_mixing(c["beta_i1"], c["beta_e1"], c["B2"], c["n2"])
        recs = active_window_records(r)
        yX_bar = float(np.mean([rc["yX"] for rc in recs]))
        eq7_i = eval_eq7_time_integrated(r, "i")
        eq7_e = eval_eq7_time_integrated(r, "e")
        t3_rows.append({
            "name": k, "B2": c["B2"], "n2": c["n2"], "Bg": c["Bg"],
            "t0": t0, "t_peak": tpk, "R_peak": Rpk, "dpsi_end": s["dpsi_end"],
            "yX_bar": yX_bar, "theory": th,
            "e_EDR": active_mean(r, "e", "EDR", "s_rel"),
            "e_EDR_an": active_mean(r, "e", "EDR", "s_aniso"),
            "e_EDR_ag": active_mean(r, "e", "EDR", "s_agyro"),
            "e_EDR_ho": active_mean(r, "e", "EDR", "s_ho"),
            "e_s1": active_mean(r, "e", "Side1", "s_rel"),
            "e_s2": active_mean(r, "e", "Side2", "s_rel"),
            "e_Exh": active_mean(r, "e", "Exh", "s_rel"),
            "i_EDR": active_mean(r, "i", "EDR", "s_rel"),
            "i_EDR_an": active_mean(r, "i", "EDR", "s_aniso"),
            "i_EDR_ag": active_mean(r, "i", "EDR", "s_agyro"),
            "i_EDR_ho": active_mean(r, "i", "EDR", "s_ho"),
            "i_s1": active_mean(r, "i", "Side1", "s_rel"),
            "i_s2": active_mean(r, "i", "Side2", "s_rel"),
            "i_Exh": active_mean(r, "i", "Exh", "s_rel"),
            "eq7_i": eq7_i, "eq7_e": eq7_e,
        })

    # Table 4: Temporal evolution for representative runs
    t4_cases = [k for k in ["R0_base", "A1_lowbeta", "B3_Bg20", "C3_asym_mp"] if k in runs]
    t4_rows = []
    for k in t4_cases:
        r = runs[k]; B_bar = r["config"]["B_bar"]
        for label, snap in stage_snapshots(r):
            t4_rows.append({
                "name": k, "stage": label, "t": snap["t"], "dpsi_norm": snap["dpsi"] / B_bar,
                "e_EDR": snap["e"]["EDR"]["s_rel"], "e_EDR_dE": snap["e"]["EDR"]["dE_rel_mean"],
                "e_IDR": snap["e"]["IDR"]["s_rel"],
                "e_Exh": snap["e"]["Exh"]["s_rel"], "e_Exh_dE": snap["e"]["Exh"]["dE_rel_mean"],
                "i_EDR": snap["i"]["EDR"]["s_rel"], "i_EDR_dE": snap["i"]["EDR"]["dE_rel_mean"],
                "i_IDR": snap["i"]["IDR"]["s_rel"],
                "i_Exh": snap["i"]["Exh"]["s_rel"], "i_Exh_dE": snap["i"]["Exh"]["dE_rel_mean"],
            })

    # Table 5: Series D convergence + Eq. (6) global sign checks
    t5_rows = []
    for k in series_D:
        r = runs[k]; c = r["config"]; s = r["summary"]
        t0, tpk, Rpk = compute_reconnection_stages(r)
        t5_rows.append({
            "name": k, "nx": c["nx"], "ny": c["ny"], "ppc_bg": c["ppc_bg"],
            "mass_ratio": c["mass_ratio"], "Np": c["Np_per_species"],
            "t0": t0, "t_peak": tpk, "R_peak": Rpk,
            "dU_pct": s["dU_pct"], "max_divB": s["max_divB"], "max_gauss": s["max_gauss"],
            "liouv_i": s["liouville_drift_i_per_particle"],
            "thm2_r_i_layer": s.get("thm2_pearson_i_layer", s["thm2_pearson_i"]),
            "thm2_r_e_layer": s.get("thm2_pearson_e_layer", s["thm2_pearson_e"]),
            "e_EDR": active_mean(r, "e", "EDR", "s_rel"),
            "e_Exh": active_mean(r, "e", "Exh", "s_rel"),
            "i_EDR": active_mean(r, "i", "EDR", "s_rel"),
            "i_Exh": active_mean(r, "i", "Exh", "s_rel"),
            "eq6_i": eval_eq6_summary(r, "i"),
            "eq7_i": eval_eq7_time_integrated(r, "i"),
        })

    # Eq. (6) verification across all runs
    eq6_all = {k: {"i": eval_eq6_summary(runs[k], "i"), "e": eval_eq6_summary(runs[k], "e")}
               for k in sorted(runs.keys())}

    res = {
        "table1": t1_rows, "fits": fits, "table2": t2_rows,
        "table3": t3_rows, "table4": t4_rows, "table5": t5_rows,
        "eq6_all": eq6_all,
    }

    if verbose:
        print_report(res)
    return res


def print_report(res):
    print("\n" + "=" * 96)
    print("TABLE 1: Series A -- Upstream (beta_i, beta_e) Scaling (Symmetric, Bg=0, Active-Stage Avg)")
    print("=" * 96)
    print(f"{'Case':12s} {'bi':>4s} {'be':>4s} {'t0':>4s} {'tpk':>4s} {'Rpk':>5s} {'dU%':>5s} | "
          f"{'eEDR (an/ag/HO)':>24s} {'eIDR':>6s} {'eExh':>6s} {'eRat(G)':>12s} | "
          f"{'iEDR (an/ag/HO)':>24s} {'iIDR':>6s} {'iExh':>6s} {'iRat(G)':>12s}")
    for r in res["table1"]:
        e_brk = f"{r['e_EDR']:+.3f}({r['e_EDR_an']:+.2f}/{r['e_EDR_ag']:+.2f}/{r['e_EDR_ho']:+.2f})"
        i_brk = f"{r['i_EDR']:+.3f}({r['i_EDR_an']:+.2f}/{r['i_EDR_ag']:+.2f}/{r['i_EDR_ho']:+.2f})"
        e_rs = f"{r['e_ratio']:.2f}({r['e_ratio_G']:+.2f})"
        i_rs = f"{r['i_ratio']:.2f}({r['i_ratio_G']:+.2f})"
        print(f"{r['name']:12s} {r['beta_i1']:4.2f} {r['beta_e1']:4.2f} {r['t0']:4.1f} {r['t_peak']:4.1f} "
              f"{r['R_peak']:5.3f} {r['dU_pct']:+5.2f} | {e_brk:>24s} {r['e_IDR']:+6.3f} {r['e_Exh']:+6.3f} {e_rs:>12s} | "
              f"{i_brk:>24s} {r['i_IDR']:+6.3f} {r['i_Exh']:+6.3f} {i_rs:>12s}")

    print("\nPower-law fits across Series A (own-beta 1D vs total-beta 1D vs joint 2D beta_i^p_i beta_e^p_e):")
    for key, f in res["fits"].items():
        o = f["own_1d"]; t = f["tot_1d"]; j = f["joint_2d"]
        print(f"  {key:6s}: own={o['A']:.4f}*b^({o['p']:+.3f}+-{o['se']:.3f}) [R2={o['R2']:.3f}] | "
              f"tot=b_tot^({t['p']:+.3f}) [R2={t['R2']:.3f}] | "
              f"joint=bi^({j['p_i']:+.3f}+-{j['se_i']:.3f})*be^({j['p_e']:+.3f}+-{j['se_e']:.3f}) [R2={j['R2']:.3f}]")

    print("\n" + "=" * 96)
    print("TABLE 2: Series B -- Guide Field Bg/B0 Scaling (beta_i1=0.50, beta_e1=0.10)")
    print("=" * 96)
    for r in res["table2"]:
        ep = r["e_EDR_pct"]; exp = r["e_Exh_pct"]; ip = r["i_EDR_pct"]; ixp = r["i_Exh_pct"]
        print(f"{r['name']:11s} Bg={r['Bg']:3.1f} | eEDR={r['e_EDR']:+.3f} ({ep[0]:4.1f}/{ep[1]:4.1f}/{ep[2]:4.1f}%) "
              f"eIDR={r['e_IDR']:+.3f} eExh={r['e_Exh']:+.3f} ({exp[0]:4.1f}/{exp[1]:4.1f}/{exp[2]:4.1f}%) | "
              f"iEDR={r['i_EDR']:+.3f} ({ip[0]:4.1f}/{ip[1]:4.1f}/{ip[2]:4.1f}%) iIDR={r['i_IDR']:+.3f} "
              f"iExh={r['i_Exh']:+.3f} ({ixp[0]:4.1f}/{ixp[1]:4.1f}/{ixp[2]:4.1f}%)")

    print("\n" + "=" * 96)
    print("TABLE 3: Series C -- Inflow Asymmetry (beta_i1=2.00, beta_e1=0.30) + Direct Eq. (7) Budget")
    print("=" * 96)
    for r in res["table3"]:
        th = r["theory"]; q7 = r["eq7_i"]
        print(f"{r['name']:13s} B2={r['B2']:.1f} n2={r['n2']:.2f} Bg={r['Bg']:.1f} | "
              f"fineMix={th['mix_total_fine']:+.3f} (T:{th['mix_T']:.3f},n:{th['mix_n']:.3f}) cgIso={th['kl_cg_iso']:+.3f} | "
              f"yX={r['yX_bar']:.2f} dpsi={r['dpsi_end']:.2f} | "
              f"eEDR={r['e_EDR']:+.3f} s1/s2={r['e_s1']:+.3f}/{r['e_s2']:+.3f} | "
              f"iEDR={r['i_EDR']:+.3f}({r['i_EDR_an']:+.2f}/{r['i_EDR_ag']:+.2f}/{r['i_EDR_ho']:+.2f}) "
              f"s1/s2={r['i_s1']:+.3f}/{r['i_s2']:+.3f} iExh={r['i_Exh']:+.3f}")
        if q7["valid_outflow"]:
            print(f"    Eq.7(i) CV [N_out={q7['N_out']:+.2f}, N_in={q7['N_in']:+.2f}, eta1={q7['eta1_meas']:.2f}]: "
                  f"-<srel>_out={q7['neg_srel_out']:+.3f} | dsM={q7['dsM_meas']:+.3f} "
                  f"dSig_flux={q7['dSigma_flux']:+.3f} (q/T={q7['dSigma_flux_qT']:+.3f}) "
                  f"dSig_unst={q7['dSigma_unsteady']:+.3f} => dSig_cg={q7['dSigma_cg']:+.3f}")
        else:
            print(f"    Eq.7(i) CV: weak/stalled outflow (N_out={q7['N_out']:+.2f}, N_in={q7['N_in']:+.2f}, dN={q7['dN']:+.2f}) -- non-stationary interpenetration regime")

    print("\n" + "=" * 96)
    print("TABLE 4: Temporal Evolution (Onset -> Growth -> Peak -> Developed)")
    print("=" * 96)
    for r in res["table4"]:
        print(f"{r['name']:11s} {r['stage']:9s} (t={r['t']:4.1f}, dpsi/B={r['dpsi_norm']:.2f}) | "
              f"eEDR={r['e_EDR']:+.3f}({r['e_EDR_dE']:+.4f}) eIDR={r['e_IDR']:+.3f} eExh={r['e_Exh']:+.3f}({r['e_Exh_dE']:+.4f}) | "
              f"iEDR={r['i_EDR']:+.3f}({r['i_EDR_dE']:+.4f}) iIDR={r['i_IDR']:+.3f} iExh={r['i_Exh']:+.3f}({r['i_Exh_dE']:+.4f})")

    print("\n" + "=" * 96)
    print("TABLE 5: Series D -- Convergence, Conservation, Theorem 2 & Eq. (6) Global Sign Check")
    print("=" * 96)
    for r in res["table5"]:
        q6 = r["eq6_i"]
        print(f"{r['name']:10s} {r['nx']}x{r['ny']} ppc={r['ppc_bg']:2d} mr={r['mass_ratio']:2.0f} | "
              f"t0={r['t0']:4.1f} tpk={r['t_peak']:4.1f} Rpk={r['R_peak']:.3f} dU={r['dU_pct']:+.2f}% "
              f"g={r['max_gauss']:.1e} liouv_i={r['liouv_i']:.4f} thm2_i={r['thm2_r_i_layer']:.3f} | "
              f"eEDR/Exh={r['e_EDR']:+.3f}/{r['e_Exh']:+.3f} iEDR/Exh={r['i_EDR']:+.3f}/{r['i_Exh']:+.3f} | "
              f"Eq6 r_ok={q6['corr_correct']:+.3f} vs r_bad={q6['corr_wrong']:+.3f}")

    print("\nGlobal Eq. (6) Sign Verification Across All Runs (ions):")
    for k, eq in res["eq6_all"].items():
        qi = eq["i"]
        print(f"  {k:13s}: corr_correct={qi['corr_correct']:+.3f} vs corr_wrong={qi['corr_wrong']:+.3f} | "
              f"IBP_err={qi['max_ibp_err']:.1e} | int(-PiD/T)={qi['int_neg_PiD_T']:+.2f} int(-q.g(1/T))={qi['int_neg_q_grad_invT']:+.2f}")


if __name__ == "__main__":
    analyze_all(DEFAULT_OUTDIR, verbose=True)
