#!/usr/bin/env python3
"""Deterministic turnover extraction, goodness-of-fit audit, and MWH-vs-R3BP
decomposition directly from raw H_1(v) data files.

Uses ONLY Python standard library, numpy, and scipy (NO numba, NO network calls).
Can be invoked standalone OR imported by `verify.py` so every number in the
eight-mass-ratio table and every statistical test is reproduced directly from raw
simulated H_1(v) points and their uncertainties (zero hardcoded benchmark arrays).
"""
import argparse
import csv
import json
import math
import os
import numpy as np
from scipy.optimize import curve_fit
from scipy.stats import chi2 as chi2_dist

Q_ORDER = ["1", "1/2", "1/4", "1/8", "1/16", "1/64", "1/256", "1/1024"]


def load_raw_r3bp(csv_paths):
    """Load and merge one or more raw R3BP CSV files; combine independent runs at
    identical (q_label, round(v_tilde, 6)) via orbit-count weighting (unbiased
    theoretical inverse-variance weighting under Var ~ c/N, immune to heavy-tail
    sample 1/s^2 variance-correlation bias)."""
    grouped = {}
    for p in csv_paths:
        if not os.path.exists(p):
            continue
        with open(p, newline="") as f:
            for r in csv.DictReader(f):
                qlab = r["q_label"].strip()
                vt = float(r["v_tilde"])
                key = (qlab, round(vt, 6))
                grouped.setdefault(key, []).append(r)

    combined = []
    for (qlab, _), items in grouped.items():
        if len(items) == 1:
            r = items[0]
            combined.append({k: (r[k] if k == "q_label" else float(r[k])) for k in r})
            combined[-1]["n_orbits"] = int(round(combined[-1]["n_orbits"]))
            combined[-1]["max_steps_total"] = int(round(combined[-1]["max_steps_total"]))
        else:
            # Combine independent seeds by orbit-count weights for H1 and all auxiliary
            # decompositions & diagnostics: since Var ~ c / n_orbits, orbit-count weighting
            # is exact theoretical inverse-variance weighting while remaining unbiased
            # (immune to heavy-tail 1/s^2 downward variance-correlation bias!).
            ns = np.array([float(x["n_orbits"]) for x in items])
            w_n = ns / np.sum(ns)
            out = {"q_label": qlab}
            for col in ["q", "x_m2", "v_tilde", "v_over_Vbin", "r_p_max", "r_jump", "r_sph"]:
                out[col] = float(items[0][col])
            for val_col, err_col in [
                ("H1", "H1_err"), ("H_dir", "H_dir_err"), ("H_cap", "H_cap_err"),
                ("H_1pass", "H_1pass_err"), ("H_cap_hard", "H_cap_hard_err"),
                ("H_deep_ej", "H_deep_ej_err")
            ]:
                vals = np.array([float(x[val_col]) for x in items])
                errs = np.array([float(x[err_col]) for x in items])
                out[val_col] = float(np.sum(w_n * vals))
                out[err_col] = float(math.sqrt(np.sum((w_n * errs) ** 2)))
            out["n_orbits"] = int(round(np.sum(ns)))
            out["ab_frac"] = float(np.sum(w_n * np.array([float(x["ab_frac"]) for x in items])))
            out["ab_deep_frac"] = float(np.sum(w_n * np.array([float(x["ab_deep_frac"]) for x in items])))
            out["med_dJc"] = float(max(float(x["med_dJc"]) for x in items))
            out["p99_dJc"] = float(max(float(x["p99_dJc"]) for x in items))
            out["max_steps_total"] = int(max(int(round(float(x["max_steps_total"]))) for x in items))
            out["seed"] = int(round(float(items[0]["seed"])))
            combined.append(out)

    q_rank = {ql: i for i, ql in enumerate(Q_ORDER)}
    combined.sort(key=lambda d: (q_rank.get(d["q_label"], 99), d["v_tilde"]))
    return combined


def load_mwh(data_dir):
    csv_path = os.path.join(data_dir, "mwh_exact_curve.csv")
    json_path = os.path.join(data_dir, "mwh_summary.json")
    npz_path = os.path.join(data_dir, "mwh_jackknife_blocks.npz")
    rows = []
    with open(csv_path, newline="") as f:
        for r in csv.DictReader(f):
            rows.append({k: float(v) for k, v in r.items()})
    with open(json_path) as f:
        summary = json.load(f)
    jk = np.load(npz_path) if os.path.exists(npz_path) else None
    return rows, summary, jk


def solve_poly_root(vt, H, target, deg=2, weights=None, v_ref=0.88):
    if weights is None:
        coeffs = np.polyfit(vt, H, deg)
    else:
        coeffs = np.polyfit(vt, H, deg, w=weights)
    c = coeffs.copy()
    c[-1] -= target
    roots = np.roots(c)
    real_r = np.real(roots[np.abs(np.imag(roots)) < 1e-7])
    in_win = real_r[(real_r >= vt.min() - 0.15) & (real_r <= vt.max() + 0.15)]
    if len(in_win) > 0:
        return float(in_win[np.argmin(np.abs(in_win - v_ref))])
    if len(real_r) > 0:
        return float(real_r[np.argmin(np.abs(real_r - v_ref))])
    return float("nan")


def extract_one_q(q_rows, rng_seed=2026):
    """Extract plateau H0, model-independent v_{1/sqrt(2)}, method spread, Quinlan fit,
    and log-shoulder fit from raw H1(v) points for a single mass ratio."""
    vt = np.array([r["v_tilde"] for r in q_rows])
    H = np.array([r["H1"] for r in q_rows])
    He = np.array([r["H1_err"] for r in q_rows])
    Hdir = np.array([r["H_dir"] for r in q_rows])
    Hhard = np.array([r["H_cap_hard"] for r in q_rows])
    H1p = np.array([r["H_1pass"] for r in q_rows])
    H1pe = np.array([r["H_1pass_err"] for r in q_rows])
    q = q_rows[0]["q"]
    x_m2 = q_rows[0]["x_m2"]
    qlab = q_rows[0]["q_label"]
    v2 = math.sqrt(x_m2)

    # 1. Plateau H0: orbit-count weighted mean of deep-plateau points vt <= 0.05
    #    (unbiased under heavy-tail variance fluctuations; also check vt=0.02 alone and vt<=0.10)
    m_plat = vt <= 0.055
    n_plat = np.array([q_rows[i]["n_orbits"] for i in range(len(q_rows)) if m_plat[i]], dtype=float)
    wp = n_plat / np.sum(n_plat)
    H0 = float(np.sum(wp * H[m_plat]))
    H0_err = float(math.sqrt(np.sum((wp * He[m_plat]) ** 2)))
    H0_dir = float(np.sum(wp * Hdir[m_plat]))
    H0_hard = float(np.sum(wp * Hhard[m_plat]))
    H0_1p = float(np.sum(wp * H1p[m_plat]))
    H0_1p_err = float(math.sqrt(np.sum((wp * H1pe[m_plat]) ** 2)))

    # Plateau sensitivity check: vt = 0.02 alone vs vt <= 0.05 vs vt <= 0.10
    H0_02 = float(H[vt <= 0.025][0]) if np.any(vt <= 0.025) else H0
    m_p10 = vt <= 0.105
    n_p10 = np.array([q_rows[i]["n_orbits"] for i in range(len(q_rows)) if m_p10[i]], dtype=float)
    w10 = n_p10 / np.sum(n_p10)
    H0_10 = float(np.sum(w10 * H[m_p10]))

    target = H0 / math.sqrt(2.0)

    # 2. Primary model-independent turnover v_{1/sqrt(2)}:
    #    Unweighted local quadratic fit over crossover window vt in [0.64, 1.10]
    m_win = (vt >= 0.64) & (vt <= 1.10)
    vw, Hw, Hew = vt[m_win], H[m_win], He[m_win]
    v_quad_unw = solve_poly_root(vw, Hw, target, deg=2, weights=None)

    # Parametric Monte Carlo error propagation (10,000 draws) propagating BOTH H0_err and Hew
    rng = np.random.default_rng(rng_seed)
    n_mc = 10000
    H0_draws = rng.normal(H0, H0_err, n_mc)
    Hw_draws = rng.normal(Hw[None, :], Hew[None, :], (n_mc, len(vw)))
    # Vectorized unweighted quadratic polyfit: design matrix X = [v^2, v, 1], pinv P = (X^T X)^{-1} X^T
    X = np.vstack([vw ** 2, vw, np.ones_like(vw)]).T
    P = np.linalg.pinv(X)
    C = Hw_draws @ P.T  # shape (n_mc, 3): [c2, c1, c0]
    c2 = C[:, 0]; c1 = C[:, 1]; c0 = C[:, 2] - H0_draws / math.sqrt(2.0)
    disc = c1 * c1 - 4.0 * c2 * c0
    valid = disc >= 0.0
    sd = np.sqrt(np.maximum(disc, 0.0))
    # Two roots; pick the one closest to v_quad_unw
    r1 = np.where(np.abs(c2) > 1e-12, (-c1 + sd) / (2.0 * np.where(np.abs(c2) > 1e-12, c2, 1.0)), -c0 / c1)
    r2 = np.where(np.abs(c2) > 1e-12, (-c1 - sd) / (2.0 * np.where(np.abs(c2) > 1e-12, c2, 1.0)), -c0 / c1)
    v_mc = np.where(np.abs(r1 - v_quad_unw) < np.abs(r2 - v_quad_unw), r1, r2)
    v_mc = v_mc[valid & np.isfinite(v_mc)]
    v_err_stat = float(np.std(v_mc, ddof=1))

    # Cross-check estimators for method-independence audit
    v_quad_w = solve_poly_root(vw, Hw, target, deg=2, weights=1.0 / Hew)
    m_cub = (vt >= 0.48) & (vt <= 1.30)
    v_cub_unw = solve_poly_root(vt[m_cub], H[m_cub], target, deg=3, weights=None) if np.sum(m_cub) >= 5 else v_quad_unw
    # Direct piecewise linear interpolation on smoothed/monotone bracket
    idx_hi = np.where((vt >= 0.5) & (H <= target))[0]
    if len(idx_hi) > 0 and idx_hi[0] > 0:
        j = idx_hi[0]
        v_lin = float(vt[j - 1] + (vt[j] - vt[j - 1]) * (H[j - 1] - target) / (H[j - 1] - H[j]))
    else:
        v_lin = v_quad_unw
    method_spread = float(max(abs(v_quad_w - v_quad_unw), abs(v_cub_unw - v_quad_unw)))

    # 3. Global Quinlan empirical fit: H_1(v) = H_0^Q / sqrt(1 + (v/w_Q)^4)
    #    Restrict to vt <= 3.0 (matching Quinlan's main crossover range; also compute full range)
    m_qfit = vt <= 3.05
    pQ, covQ = curve_fit(lambda v, h0, w: h0 / np.sqrt(1.0 + (v / w) ** 4),
                         vt[m_qfit], H[m_qfit], p0=[H0, 0.90], sigma=He[m_qfit], absolute_sigma=True)
    H_qpred = pQ[0] / np.sqrt(1.0 + (vt[m_qfit] / pQ[1]) ** 4)
    chi2_Q = float(np.sum(((H[m_qfit] - H_qpred) / He[m_qfit]) ** 2))
    dof_Q = int(np.sum(m_qfit) - 2)

    # 4. Phenomenological log-shoulder rational crossover fit on vt <= 3.05:
    #    H(v) = H0 * (1 + b1*v^2) / (1 + a1*v^2*(ln(1+1/v))^(2/3) + a2*v^2 + b2*v^4)
    def f_lograt(v, h0, a1, a2, b1, b2):
        L = np.log(1.0 + 1.0 / np.maximum(v, 1e-6))
        return h0 * (1.0 + b1 * v * v) / (1.0 + a1 * v * v * (L ** (2.0 / 3.0)) + a2 * v * v + b2 * (v ** 4))
    try:
        pL, _ = curve_fit(f_lograt, vt[m_qfit], H[m_qfit], p0=[H0, 0.5, 0.2, 0.5, 0.7],
                          sigma=He[m_qfit], absolute_sigma=True, maxfev=15000,
                          bounds=([10.0, 0.0, -2.0, 0.0, 0.01], [35.0, 10.0, 10.0, 10.0, 10.0]))
        chi2_L = float(np.sum(((H[m_qfit] - f_lograt(vt[m_qfit], *pL)) / He[m_qfit]) ** 2))
        dof_L = int(np.sum(m_qfit) - 5)
    except Exception:
        chi2_L, dof_L = float("nan"), 1

    return {
        "q_label": qlab,
        "q": q,
        "x_m2": x_m2,
        "n_points": len(q_rows),
        "n_orbits_total": int(sum(r["n_orbits"] for r in q_rows)),
        "max_ab_frac": float(max(r["ab_frac"] for r in q_rows)),
        "max_ab_deep_frac": float(max(r["ab_deep_frac"] for r in q_rows)),
        "max_med_dJc": float(max(r["med_dJc"] for r in q_rows)),
        "H0": H0,
        "H0_err": H0_err,
        "H0_vt002": H0_02,
        "H0_vt_le_010": H0_10,
        "H0_dir": H0_dir,
        "H0_cap_hard": H0_hard,
        "H0_1pass": H0_1p,
        "H0_1pass_err": H0_1p_err,
        "v_rt2_over_v2": v_quad_unw,
        "v_rt2_err": v_err_stat,
        "v_rt2_over_Vbin": v_quad_unw * v2,
        "v_rt2_over_Vbin_err": v_err_stat * v2,
        "v_rt2_over_vmu": v_quad_unw * math.sqrt(1.0 + q),
        "v_rt2_over_vmu_err": v_err_stat * math.sqrt(1.0 + q),
        "v_quad_weighted": v_quad_w,
        "v_cubic_unweighted": v_cub_unw,
        "v_linear_interp": v_lin,
        "method_spread": method_spread,
        "w_Quinlan_over_v2": float(pQ[1]),
        "w_Quinlan_err": float(math.sqrt(covQ[1, 1])),
        "H0_Quinlan": float(pQ[0]),
        "H0_Quinlan_err": float(math.sqrt(covQ[0, 0])),
        "chi2_Quinlan": chi2_Q,
        "dof_Quinlan": dof_Q,
        "chi2_lograt": chi2_L,
        "dof_lograt": dof_L,
    }


def run_extraction(data_dir, write_outputs=True, verbose=True):
    raw_paths = [
        os.path.join(data_dir, "r3bp_survey_raw.csv"),
        os.path.join(data_dir, "r3bp_smallq_boost_raw.csv"),
    ]
    all_raw = load_raw_r3bp(raw_paths)
    if not all_raw:
        raise FileNotFoundError(f"No raw R3BP CSV files found in {data_dir}")

    # Write merged clean raw table of all (q, v_tilde) points
    if write_outputs:
        merged_csv = os.path.join(data_dir, "r3bp_all_raw_H1.csv")
        cols = [
            "q_label", "q", "x_m2", "v_tilde", "v_over_Vbin",
            "H1", "H1_err", "H_dir", "H_dir_err", "H_cap", "H_cap_err",
            "H_1pass", "H_1pass_err", "H_cap_hard", "H_cap_hard_err",
            "H_deep_ej", "H_deep_ej_err",
            "n_orbits", "ab_frac", "ab_deep_frac", "med_dJc", "p99_dJc",
            "r_p_max", "r_jump", "r_sph", "max_steps_total", "seed"
        ]
        with open(merged_csv, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            for r in all_raw:
                w.writerow({k: (f"{r[k]:.8g}" if isinstance(r[k], float) else r[k]) for k in cols})

    by_q = {}
    for r in all_raw:
        by_q.setdefault(r["q_label"], []).append(r)

    table = []
    for idx, qlab in enumerate(Q_ORDER):
        if qlab not in by_q:
            continue
        table.append(extract_one_q(by_q[qlab], rng_seed=20260 + idx))

    # Load MWH curve and re-extract MWH turnover & exact jackknife SE directly from saved blocks
    mwh_rows, mwh_sum, mwh_jk = load_mwh(data_dir)
    vt_m = np.array([r["v_tilde"] for r in mwh_rows])
    H_m = np.array([r["H_MWH"] for r in mwh_rows])
    He_m = np.array([r["H_MWH_err"] for r in mwh_rows])
    Hdir_m = np.array([r["H_dir"] for r in mwh_rows])
    HG1_m = np.array([r["H_G1"] for r in mwh_rows])
    m_win_m = (vt_m >= 0.70) & (vt_m <= 1.10)
    vc_mwh = solve_poly_root(vt_m[m_win_m], H_m[m_win_m], H_m[0] / math.sqrt(2.0), deg=2)
    if mwh_jk is not None:
        Hb = mwh_jk["H_blocks"]
        nb = Hb.shape[0]
        Hsum = np.sum(Hb, axis=0)
        v_loo = np.array([
            solve_poly_root(vt_m[m_win_m], ((Hsum - Hb[b]) / (nb - 1))[m_win_m],
                            ((Hsum[0] - Hb[b, 0]) / (nb - 1)) / math.sqrt(2.0), deg=2)
            for b in range(nb)
        ])
        vc_mwh_err = float(math.sqrt((nb - 1.0) / nb * np.sum((v_loo - np.mean(v_loo)) ** 2)))
    else:
        vc_mwh_err = float(mwh_sum.get("v_rt2_MWH_err_jk", 0.005))

    # Statistical tests & honest empirical parameterizations across all available mass ratios
    qs = np.array([t["q"] for t in table])
    xs = np.array([t["x_m2"] for t in table])
    H0 = np.array([t["H0"] for t in table])
    H0e = np.array([t["H0_err"] for t in table])
    vt_rt2 = np.array([t["v_rt2_over_v2"] for t in table])
    vt_err = np.array([t["v_rt2_err"] for t in table])

    # A. Plateau H0(q) empirical fits: Hill-radius scaling x^(1/3) vs previous sqrt(x) vs free power x^p
    def f_H0_sqrt(x, a, b): return a - b * np.sqrt(x)
    def f_H0_cbrt(x, a, b): return a - b * (x ** (1.0 / 3.0))
    def f_H0_pow(x, a, b, p): return a - b * (x ** p)
    pH, covH = curve_fit(f_H0_sqrt, xs, H0, p0=[24.5, 9.0], sigma=H0e, absolute_sigma=True)
    chi2_H0 = float(np.sum(((H0 - f_H0_sqrt(xs, *pH)) / H0e) ** 2))
    dof_H0 = len(xs) - 2
    p_H0 = float(chi2_dist.sf(chi2_H0, dof_H0))

    pH3, covH3 = curve_fit(f_H0_cbrt, xs, H0, p0=[26.2, 10.1], sigma=H0e, absolute_sigma=True)
    chi2_H0_3 = float(np.sum(((H0 - f_H0_cbrt(xs, *pH3)) / H0e) ** 2))
    p_H0_3 = float(chi2_dist.sf(chi2_H0_3, dof_H0))

    pHp, covHp = curve_fit(f_H0_pow, xs, H0, p0=[26.0, 10.0, 0.34], sigma=H0e, absolute_sigma=True, maxfev=10000)
    chi2_H0_p = float(np.sum(((H0 - f_H0_pow(xs, *pHp)) / H0e) ** 2))
    p_H0_p = float(chi2_dist.sf(chi2_H0_p, len(xs) - 3))

    # B. Hypothesis tests on constant v_{1/sqrt(2)} / v_2
    w_mean = float(np.sum(vt_rt2 / vt_err ** 2) / np.sum(1.0 / vt_err ** 2))
    w_mean_err = float(1.0 / math.sqrt(np.sum(1.0 / vt_err ** 2)))
    chi2_const = float(np.sum(((vt_rt2 - w_mean) / vt_err) ** 2))
    dof_const = len(xs) - 1
    p_const = float(chi2_dist.sf(chi2_const, dof_const))

    chi2_085 = float(np.sum(((vt_rt2 - 0.85) / vt_err) ** 2))
    dof_085 = len(xs)
    p_085 = float(chi2_dist.sf(chi2_085, dof_085))

    # C. Direct non-monotonicity tests: q=1 -> q=1/4 rise AND q=1/4 -> small-q (q<=1/16) relaxation
    by_qlab = {t["q_label"]: t for t in table}
    rise_1_to_14 = None
    if "1" in by_qlab and "1/4" in by_qlab:
        d = by_qlab["1/4"]["v_rt2_over_v2"] - by_qlab["1"]["v_rt2_over_v2"]
        de = math.sqrt(by_qlab["1/4"]["v_rt2_err"] ** 2 + by_qlab["1"]["v_rt2_err"] ** 2)
        rise_1_to_14 = {"diff": d, "err": de, "z": d / de}

    smallq_mask = qs <= 1.0 / 16.0 + 1e-9
    v_sq_mean = float(np.sum(vt_rt2[smallq_mask] / vt_err[smallq_mask] ** 2) / np.sum(1.0 / vt_err[smallq_mask] ** 2))
    v_sq_err = float(1.0 / math.sqrt(np.sum(1.0 / vt_err[smallq_mask] ** 2)))
    chi2_sq_const = float(np.sum(((vt_rt2[smallq_mask] - v_sq_mean) / vt_err[smallq_mask]) ** 2))
    p_sq_const = float(chi2_dist.sf(chi2_sq_const, max(1, int(np.sum(smallq_mask) - 1))))

    relax_14_to_sq = None
    if "1/4" in by_qlab:
        d2 = v_sq_mean - by_qlab["1/4"]["v_rt2_over_v2"]
        de2 = math.sqrt(v_sq_err ** 2 + by_qlab["1/4"]["v_rt2_err"] ** 2)
        relax_14_to_sq = {"diff": d2, "err": de2, "z": d2 / de2}

    # D. Honest empirical mass-ratio parameterizations of v_{1/sqrt(2)}(x) / v_2 (x = m2/M12):
    #    1) Smooth 3-parameter empirical interpolation (respects flat small-q behavior):
    #       v/v2 = v0 + c2 * x^2 - c3 * x^3
    def f_emp_x23(x, v0, c2, c3):
        return v0 + c2 * x * x - c3 * (x ** 3)
    p_x23, cov_x23 = curve_fit(f_emp_x23, xs, vt_rt2, p0=[0.87, 1.0, 2.6], sigma=vt_err, absolute_sigma=True)
    v_pred_x23 = f_emp_x23(xs, *p_x23)
    chi2_x23 = float(np.sum(((vt_rt2 - v_pred_x23) / vt_err) ** 2))
    dof_x23 = len(xs) - 3
    p_x23_val = float(chi2_dist.sf(chi2_x23, dof_x23))

    #    2) Legacy 1-parameter MWH-anchored empirical formula (reported strictly for comparison
    #       with issue #12950, NOT claimed as a first-principles derivation):
    Phi0_MWH = vc_mwh / math.sqrt(16.0 * math.pi / (3.0 * H_m[0]))
    p_1p, cov_1p = curve_fit(
        lambda x, c: np.sqrt(16.0 * math.pi / (3.0 * f_H0_sqrt(x, *pH))) * (Phi0_MWH - c * x * x),
        xs, vt_rt2, p0=[0.7], sigma=vt_err, absolute_sigma=True
    )
    v_pred_1p = np.sqrt(16.0 * math.pi / (3.0 * f_H0_sqrt(xs, *pH))) * (Phi0_MWH - p_1p[0] * xs * xs)
    chi2_1p = float(np.sum(((vt_rt2 - v_pred_1p) / vt_err) ** 2))
    dof_1p = len(xs) - 1
    p_1p_val = float(chi2_dist.sf(chi2_1p, dof_1p))

    p_1p3, cov_1p3 = curve_fit(
        lambda x, c: np.sqrt(16.0 * math.pi / (3.0 * f_H0_cbrt(x, *pH3))) * (Phi0_MWH - c * x * x),
        xs, vt_rt2, p0=[0.7], sigma=vt_err, absolute_sigma=True
    )
    v_pred_1p3 = np.sqrt(16.0 * math.pi / (3.0 * f_H0_cbrt(xs, *pH3))) * (Phi0_MWH - p_1p3[0] * xs * xs)
    chi2_1p3 = float(np.sum(((vt_rt2 - v_pred_1p3) / vt_err) ** 2))
    p_1p3_val = float(chi2_dist.sf(chi2_1p3, dof_1p))

    # F. MWH vs small-q R3BP gap across v_tilde (using q = 1/64 and q = 1/256 where available)
    gap_comp = {}
    for qlab in ["1/64", "1/256", "1/1024"]:
        if qlab not in by_q:
            continue
        pts_g = []
        for r in by_q[qlab]:
            v = r["v_tilde"]
            # Interpolate exact MWH curve at v
            hm = float(np.interp(v, vt_m, H_m))
            hdm = float(np.interp(v, vt_m, Hdir_m))
            hg1m = float(np.interp(v, vt_m, HG1_m))
            pts_g.append({
                "v_tilde": v,
                "H1_R3BP": r["H1"], "H1_err": r["H1_err"],
                "H_MWH": hm, "diff_R3BP_minus_MWH": r["H1"] - hm,
                "H_dir_R3BP": r["H_dir"], "H_dir_MWH": hdm,
                "H_cap_hard": r["H_cap_hard"], "H_G1_MWH": hg1m,
            })
        gap_comp[qlab] = pts_g

    summary = {
        "table_8q": table,
        "mwh": {
            "H_MWH_0": float(H_m[0]),
            "H_MWH_0_err": float(He_m[0]),
            "H_Spitzer_0": float(mwh_sum["H_Spitzer_0"]),
            "H_Spitzer_0_err": float(mwh_sum["H_Spitzer_0_err"]),
            "H_dir_0": float(Hdir_m[0]),
            "H_dir_0_err": float(mwh_rows[0]["H_dir_err"]),
            "v_rt2_MWH": vc_mwh,
            "v_rt2_MWH_err_jk": vc_mwh_err,
            "w_match_MWH": math.sqrt(16.0 * math.pi / (3.0 * float(H_m[0]))),
            "Phi_MWH": Phi0_MWH,
            "n_orbits_total": int(mwh_sum["n_orbits_total"]),
        },
        "fits": {
            "H0_cbrt_x": {
                "a": float(pH3[0]), "a_err": float(math.sqrt(covH3[0, 0])),
                "b": float(pH3[1]), "b_err": float(math.sqrt(covH3[1, 1])),
                "chi2": chi2_H0_3, "dof": dof_H0, "p_value": p_H0_3,
            },
            "H0_sqrt_x": {
                "a": float(pH[0]), "a_err": float(math.sqrt(covH[0, 0])),
                "b": float(pH[1]), "b_err": float(math.sqrt(covH[1, 1])),
                "chi2": chi2_H0, "dof": dof_H0, "p_value": p_H0,
            },
            "H0_power_x": {
                "a": float(pHp[0]), "a_err": float(math.sqrt(covHp[0, 0])),
                "b": float(pHp[1]), "b_err": float(math.sqrt(covHp[1, 1])),
                "p": float(pHp[2]), "p_err": float(math.sqrt(covHp[2, 2])),
                "chi2": chi2_H0_p, "dof": len(xs) - 3, "p_value": p_H0_p,
            },
            "const_fit": {
                "mean": w_mean, "err": w_mean_err,
                "chi2": chi2_const, "dof": dof_const, "p_value": p_const,
            },
            "quinlan_085": {
                "chi2": chi2_085, "dof": dof_085, "p_value": p_085,
            },
            "rise_q1_to_q14": rise_1_to_14,
            "relax_q14_to_smallq": relax_14_to_sq,
            "smallq_le_1over16_mean": {
                "mean": v_sq_mean, "err": v_sq_err,
                "chi2": chi2_sq_const, "dof": int(np.sum(smallq_mask) - 1),
                "p_value": p_sq_const,
            },
            "empirical_x23": {
                "v0": float(p_x23[0]), "v0_err": float(math.sqrt(cov_x23[0, 0])),
                "c2": float(p_x23[1]), "c2_err": float(math.sqrt(cov_x23[1, 1])),
                "c3": float(p_x23[2]), "c3_err": float(math.sqrt(cov_x23[2, 2])),
                "chi2": chi2_x23, "dof": dof_x23, "p_value": p_x23_val,
                "preds": [float(x) for x in v_pred_x23],
            },
            "legacy_mwh_anchored_sqrtH0": {
                "Phi0_MWH": Phi0_MWH,
                "c_ov": float(p_1p[0]), "c_ov_err": float(math.sqrt(cov_1p[0, 0])),
                "v_q0_pred": float(math.sqrt(16.0 * math.pi / (3.0 * pH[0])) * Phi0_MWH),
                "chi2": chi2_1p, "dof": dof_1p, "p_value": p_1p_val,
                "preds": [float(x) for x in v_pred_1p],
            },
            "legacy_mwh_anchored_cbrtH0": {
                "Phi0_MWH": Phi0_MWH,
                "c_ov": float(p_1p3[0]), "c_ov_err": float(math.sqrt(cov_1p3[0, 0])),
                "v_q0_pred": float(math.sqrt(16.0 * math.pi / (3.0 * pH3[0])) * Phi0_MWH),
                "chi2": chi2_1p3, "dof": dof_1p, "p_value": p_1p3_val,
                "preds": [float(x) for x in v_pred_1p3],
            },
        },
        "gap_comparison": gap_comp,
    }

    if write_outputs:
        with open(os.path.join(data_dir, "summary_8q.json"), "w") as f:
            json.dump(summary, f, indent=2)

    if verbose:
        print("=" * 102)
        print("TURNOVER EXTRACTION FROM RAW H1(v) DATA")
        print("=" * 102)
        print(f"{'q':>6s} | {'x=m2/M':>6s} | {'H0':>13s} | {'v_rt2/v2':>13s} | {'sprd':>6s} | "
              f"{'v_rt2/Vbin':>13s} | {'v_rt2/v_mu':>13s} | {'w_Q/v2':>6s} | {'chi2_Q':>9s} | {'ab_max':>7s}")
        print("-" * 102)
        for t in table:
            print(f"{t['q_label']:>6s} | {t['x_m2']:6.4f} | {t['H0']:6.3f}+/-{t['H0_err']:5.3f} | "
                  f"{t['v_rt2_over_v2']:6.4f}+/-{t['v_rt2_err']:6.4f} | {t['method_spread']:6.4f} | "
                  f"{t['v_rt2_over_Vbin']:6.4f}+/-{t['v_rt2_over_Vbin_err']:6.4f} | "
                  f"{t['v_rt2_over_vmu']:6.4f}+/-{t['v_rt2_over_vmu_err']:6.4f} | "
                  f"{t['w_Quinlan_over_v2']:6.4f} | {t['chi2_Quinlan']:5.1f}/{t['dof_Quinlan']:2d} | {t['max_ab_frac']:7.1e}")
        print("-" * 102)
        print(f"MWH    | 0.0000 | {H_m[0]:6.3f}+/-{He_m[0]:5.3f} | {vc_mwh:6.4f}+/-{vc_mwh_err:6.4f} (jackknife)")
        print(f"\nH0(x) [Hill x^(1/3)]: ({pH3[0]:.3f}+/-{math.sqrt(covH3[0,0]):.3f}) - ({pH3[1]:.3f}+/-{math.sqrt(covH3[1,1]):.3f})*x^(1/3) "
              f"| chi2={chi2_H0_3:.2f}/{dof_H0} (p={p_H0_3:.3f})")
        print(f"H0(x) [free x^p]:     ({pHp[0]:.3f}+/-{math.sqrt(covHp[0,0]):.3f}) - ({pHp[1]:.3f}+/-{math.sqrt(covHp[1,1]):.3f})*x^({pHp[2]:.3f}+/-{math.sqrt(covHp[2,2]):.3f}) "
              f"| chi2={chi2_H0_p:.2f}/{len(xs)-3} (p={p_H0_p:.3f})")
        print(f"H0(x) [old sqrt(x)]:  ({pH[0]:.3f}+/-{math.sqrt(covH[0,0]):.3f}) - ({pH[1]:.3f}+/-{math.sqrt(covH[1,1]):.3f})*sqrt(x) "
              f"| chi2={chi2_H0:.2f}/{dof_H0} (p={p_H0:.3g})")
        print(f"Constant v_rt2/v2 ({w_mean:.4f}+/-{w_mean_err:.4f}): chi2={chi2_const:.2f}/{dof_const} (p={p_const:.2e})")
        print(f"Quinlan 0.85: chi2={chi2_085:.2f}/{dof_085} (p={p_085:.2e})")
        if rise_1_to_14:
            print(f"Rise q=1 -> q=1/4:         +{rise_1_to_14['diff']:.4f} +/- {rise_1_to_14['err']:.4f} ({rise_1_to_14['z']:+.2f} sigma)")
        if relax_14_to_sq:
            print(f"Relaxation q=1/4 -> q<=1/16: {relax_14_to_sq['diff']:+.4f} +/- {relax_14_to_sq['err']:.4f} ({relax_14_to_sq['z']:+.2f} sigma)")
        print(f"Small-q (q<=1/16) weighted mean: {v_sq_mean:.4f} +/- {v_sq_err:.4f} (chi2={chi2_sq_const:.2f}/{int(np.sum(smallq_mask)-1)}, p={p_sq_const:.3f})")
        print(f"Empirical 3-param fit v0 + c2*x^2 - c3*x^3: ({p_x23[0]:.4f}+/-{math.sqrt(cov_x23[0,0]):.4f}) + ({p_x23[1]:.4f}+/-{math.sqrt(cov_x23[1,1]):.4f})*x^2 - ({p_x23[2]:.4f}+/-{math.sqrt(cov_x23[2,2]):.4f})*x^3 | chi2={chi2_x23:.2f}/{dof_x23} (p={p_x23_val:.3f})")
        print(f"Legacy 1-param MWH-anchored (sqrt H0): c_ov={p_1p[0]:.4f}+/-{math.sqrt(cov_1p[0,0]):.4f} | v(0)={summary['fits']['legacy_mwh_anchored_sqrtH0']['v_q0_pred']:.4f} | chi2={chi2_1p:.2f}/{dof_1p} (p={p_1p_val:.3f})")
        print(f"Legacy 1-param MWH-anchored (cbrt H0): c_ov={p_1p3[0]:.4f}+/-{math.sqrt(cov_1p3[0,0]):.4f} | v(0)={summary['fits']['legacy_mwh_anchored_cbrtH0']['v_q0_pred']:.4f} | chi2={chi2_1p3:.2f}/{dof_1p} (p={p_1p3_val:.3f})")
    return summary


if __name__ == "__main__":
    _script_dir = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=str, default=os.path.join(_script_dir, "data"))
    args = ap.parse_args()
    run_extraction(args.data_dir, write_outputs=True, verbose=True)
