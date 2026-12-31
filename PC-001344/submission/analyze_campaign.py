#!/usr/bin/env python3
"""
Pure-NumPy/SciPy analysis script for PC-001344 production campaign (campaign_N4000_data.npz).

Loads the raw per-configuration cluster records produced by run_campaign.py,
verifies exact equivalence between raw per-cluster OLS and sufficient-statistics
power-law fits, and computes:
  1. Thermodynamic equilibration diagnostics (Z_h1, Z_h2 vs BMCSL, zero overlaps, AC1)
  2. Replica-level jackknife + WLS trends for a(phi) and b(phi) across matched windows,
     unmatched all-n fits, and exact 7-point Zenodo-nmax fits, under all weighting schemes
  3. Microscopic morphology trends (r_nn, z_int, Rg/r_nn, kappa^2, ln Rg, xi_xt, xi_fl)
  4. Window-bias decompositions (all-n natural cutoff and 7-point Zenodo-observed cutoff)

Dependencies: Python 3 standard library, NumPy, SciPy ONLY (no Numba, no network).
"""
import math
import os
import sys
import numpy as np
from scipy.optimize import curve_fit
from scipy.special import ndtri

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# Exact 7 Zenodo packing fractions (doi:10.5281/zenodo.18317644) and their observed
# cleaned stored-label maximum cluster sizes n_max(phi) from XtalFighterZenodo.zip
ZENODO_PHIS = np.array([0.495, 0.500, 0.505, 0.520, 0.530, 0.535, 0.540], dtype=np.float64)
ZENODO_GT_NMAX = [7, 8, 10, 11, 21, 19, 23]


def bmcsl_Z(phi, diams):
    m1 = float(np.mean(diams))
    m2 = float(np.mean(diams ** 2))
    m3 = float(np.mean(diams ** 3))
    o1 = m1 * m2 / m3
    o2 = (m2 ** 3) / (m3 ** 2)
    om = 1.0 - phi
    return (1.0 + (3.0 * o1 - 2.0) * phi + (3.0 * o2 - 3.0 * o1 + 1.0) * phi * phi - o2 * phi ** 3) / (om ** 3)


def power_law(n, a, b):
    return a * (n - 1.0) ** b


def reduce_clusters_to_ss(clusters):
    """
    Reduce raw per-cluster array (columns: phi_idx, rep, snap, n, Rg, ...)
    into exact sufficient-statistics tuples (phi_idx, rep, n, cnt, sum_Rg, sum_Rg2).
    """
    acc = {}
    if len(clusters) == 0:
        return []
    pi_arr = clusters[:, 0].astype(np.int64)
    rep_arr = clusters[:, 1].astype(np.int64)
    n_arr = clusters[:, 3].astype(np.int64)
    rg_arr = clusters[:, 4].astype(np.float64)
    for pi, rep, n, rg in zip(pi_arr, rep_arr, n_arr, rg_arr):
        key = (int(pi), int(rep), int(n))
        c, s1, s2 = acc.get(key, (0, 0.0, 0.0))
        acc[key] = (c + 1, s1 + float(rg), s2 + float(rg * rg))
    return [(k[0], k[1], k[2], v[0], v[1], v[2]) for k, v in sorted(acc.items())]


def reduce_tr_morphology(tr_clusters):
    """
    Reduce raw tr_clusters (phi_idx, rep, snap, n, Rg, z_int, r_nn, kap2, xi_xt, xi_fl)
    into per-(phi_idx, rep, n) morphology sums:
      (pi, rep, n, cnt, sum_lnRg, sum_z_int, sum_r_nn, sum_Rg_over_rnn, sum_kap2, sum_xi_xt, sum_xi_fl).
    """
    acc = {}
    for row in tr_clusters:
        pi, rep, n = int(row[0]), int(row[1]), int(row[3])
        rg, z_int, r_nn, kap2, x_xt, x_fl = float(row[4]), float(row[5]), float(row[6]), float(row[7]), float(row[8]), float(row[9])
        if not (np.isfinite(rg) and rg > 0.0 and np.isfinite(r_nn) and r_nn > 0.0):
            continue
        key = (pi, rep, n)
        cur = acc.get(key)
        ln_rg = math.log(rg)
        rgr = rg / r_nn
        if cur is None:
            acc[key] = [1, ln_rg, z_int, r_nn, rgr, kap2, x_xt, x_fl]
        else:
            cur[0] += 1
            cur[1] += ln_rg
            cur[2] += z_int
            cur[3] += r_nn
            cur[4] += rgr
            cur[5] += kap2
            cur[6] += x_xt
            cur[7] += x_fl
    return [(k[0], k[1], k[2]) + tuple(v) for k, v in sorted(acc.items())]


def pooled_weights_map(ss_list, nmin, nmax):
    """Compute phi-independent pooled cluster counts per n in [nmin, nmax] for fixed-weight fits."""
    w = {}
    for _, _, n, cnt, _, _ in ss_list:
        if nmin <= n <= nmax:
            w[n] = w.get(n, 0) + cnt
    return w


def pooled_sd_map(ss_list, nmin, nmax):
    """Compute phi-independent pooled SD(Rg|n) for each n in [nmin, nmax]."""
    acc = {}
    for _, _, n, cnt, sr, sr2 in ss_list:
        if nmin <= n <= nmax:
            c, s1, s2 = acc.get(n, (0, 0.0, 0.0))
            acc[n] = (c + cnt, s1 + sr, s2 + sr2)
    out = {}
    for n, (c, s1, s2) in acc.items():
        if c > 1:
            out[n] = math.sqrt(max((s2 - s1 * s1 / c) / (c - 1.0), 1e-12))
        else:
            out[n] = 0.10
    return out


def fit_ss(tuples, nmin, nmax, mode="unbinned", fixed_w=None, pooled_sd=None):
    """
    Exact power-law fit Rg(n) = a * (n - 1)^b from sufficient statistics
    (phi_idx, unit_id, n, cnt, sum_Rg, sum_Rg2).

    Modes:
      - 'unbinned'          : exact cluster-level OLS (weights bin n by count C_n)
      - 'binned_pooled_sem' : Gauss-Markov WLS weighted by C_n / sigma_pool(n)^2 (all bins, no dropping)
      - 'binned_sem'        : bin-mean WLS weighted by 1/SEM_n^2 (bins with C_n >= 3; fallback if <2 bins)
      - 'binned_unw'        : unweighted nonlinear least squares on bin means <Rg|n>
      - 'log_binned_unw'    : unweighted linear OLS on log<Rg|n> vs log(n-1)
      - 'binned_rms_unw'    : unweighted nonlinear least squares on bin RMS sqrt(<Rg^2|n>)
      - 'fixed_weight'      : bin-mean WLS using fixed phi-independent weights fixed_w[n]
    """
    by_n = {}
    for _, _, n, cnt, sr, sr2 in tuples:
        if nmin <= n <= nmax:
            c, s1, s2 = by_n.get(n, (0, 0.0, 0.0))
            by_n[n] = (c + cnt, s1 + sr, s2 + sr2)
    if len(by_n) < 2:
        return np.nan, np.nan
    ns = np.array(sorted(by_n.keys()), dtype=np.float64)
    cnts = np.array([by_n[int(n)][0] for n in ns], dtype=np.float64)
    means = np.array([by_n[int(n)][1] / by_n[int(n)][0] for n in ns], dtype=np.float64)

    if mode == "unbinned":
        p, _ = curve_fit(power_law, ns, means, p0=[0.55, 0.35], sigma=1.0 / np.sqrt(cnts), absolute_sigma=False, maxfev=5000)
        return float(p[0]), float(p[1])
    elif mode == "binned_pooled_sem":
        assert pooled_sd is not None, "binned_pooled_sem mode requires pooled_sd map"
        sems = np.array([pooled_sd[int(n)] / math.sqrt(by_n[int(n)][0]) for n in ns], dtype=np.float64)
        p, _ = curve_fit(power_law, ns, means, p0=[0.55, 0.35], sigma=sems, absolute_sigma=False, maxfev=5000)
        return float(p[0]), float(p[1])
    elif mode == "binned_unw":
        p, _ = curve_fit(power_law, ns, means, p0=[0.55, 0.35], maxfev=5000)
        return float(p[0]), float(p[1])
    elif mode == "log_binned_unw":
        sl, ic = np.polyfit(np.log(ns - 1.0), np.log(means), 1)
        return float(math.exp(ic)), float(sl)
    elif mode == "binned_rms_unw":
        rms = np.array([math.sqrt(by_n[int(n)][2] / by_n[int(n)][0]) for n in ns], dtype=np.float64)
        p, _ = curve_fit(power_law, ns, rms, p0=[0.55, 0.35], maxfev=5000)
        return float(p[0]), float(p[1])
    elif mode == "fixed_weight":
        assert fixed_w is not None, "fixed_weight mode requires fixed_w map"
        ws = np.array([fixed_w[int(n)] for n in ns], dtype=np.float64)
        p, _ = curve_fit(power_law, ns, means, p0=[0.55, 0.35], sigma=1.0 / np.sqrt(ws), absolute_sigma=False, maxfev=5000)
        return float(p[0]), float(p[1])
    elif mode == "binned_sem":
        un_ok, m_ok, s_ok = [], [], []
        for n in ns:
            c, s1, s2 = by_n[int(n)]
            if c >= 3:
                var = max((s2 - s1 * s1 / c) / (c - 1.0), 1e-12)
                un_ok.append(n)
                m_ok.append(s1 / c)
                s_ok.append(math.sqrt(var / c))
        if len(un_ok) < 2:
            un_ok, m_ok, s_ok = [], [], []
            for n in ns:
                c, s1, s2 = by_n[int(n)]
                un_ok.append(n)
                m_ok.append(s1 / c)
                if c > 1:
                    var = max((s2 - s1 * s1 / c) / (c - 1.0), 1e-12)
                    s_ok.append(max(math.sqrt(var / c), 1e-4))
                else:
                    s_ok.append(0.05)
        p, _ = curve_fit(
            power_law, np.array(un_ok), np.array(m_ok),
            p0=[0.55, 0.35], sigma=np.array(s_ok), absolute_sigma=False, maxfev=5000,
        )
        return float(p[0]), float(p[1])
    else:
        raise ValueError(f"Unknown fit mode: {mode}")


def jackknife_ss_phi(ss_list, phi_idx, n_units, nmin, nmax, mode="unbinned", fixed_w=None, pooled_sd=None):
    """Exact leave-one-independent-unit-out jackknife at a single packing fraction."""
    sub = [t for t in ss_list if t[0] == phi_idx]
    a0, b0 = fit_ss(sub, nmin, nmax, mode, fixed_w=fixed_w, pooled_sd=pooled_sd)
    ja, jb = [], []
    for u in range(n_units):
        ai, bi = fit_ss([t for t in sub if t[1] != u], nmin, nmax, mode, fixed_w=fixed_w, pooled_sd=pooled_sd)
        if np.isfinite(ai) and np.isfinite(bi):
            ja.append(ai)
            jb.append(bi)
    M = len(ja)
    if M < 2:
        return a0, np.nan, b0, np.nan
    ja, jb = np.array(ja), np.array(jb)
    fac = (M - 1.0) / M
    return a0, math.sqrt(fac * float(np.sum((ja - ja.mean()) ** 2))), b0, math.sqrt(fac * float(np.sum((jb - jb.mean()) ** 2)))


def wls_linear_trend(phis, y, ey):
    """Inverse-variance weighted linear regression y(phi) = y0 + slope * (phi - phi_bar)."""
    m = np.isfinite(y) & np.isfinite(ey) & (ey > 0)
    if np.sum(m) < 2:
        return np.nan, np.nan, np.nan, 0
    x, y, ey = phis[m], y[m], ey[m]
    w = 1.0 / (ey ** 2)
    W = float(np.sum(w))
    xm = float(np.sum(w * x) / W)
    ym = float(np.sum(w * y) / W)
    sxx = float(np.sum(w * (x - xm) ** 2))
    sl = float(np.sum(w * (x - xm) * (y - ym)) / sxx)
    se = math.sqrt(1.0 / sxx)
    c2 = float(np.sum(w * (y - (ym + sl * (x - xm))) ** 2))
    return sl, se, c2, int(len(x) - 2)


def paired_window_bias(ss_list, phis, pidx_list, n_units, nmax_list, mode="unbinned"):
    """
    Compare unmatched window [2, nmax(phi)] vs fixed window [2, 7] via both:
      - Difference of WLS trends: Db_unm - Db_27 and share (Db_unm - Db_27) / Db_unm
      - Paired replica-jackknife WLS trend of per-phi shift delta_b(phi) = b_unm(phi) - b_27(phi).
    """
    b_unms, eb_unms, b_27s, eb_27s, diffs, ediffs = [], [], [], [], [], []
    for j, pi in enumerate(pidx_list):
        nm = nmax_list[j]
        sub = [t for t in ss_list if t[0] == pi]
        _, bu0 = fit_ss(sub, 2, nm, mode)
        _, b70 = fit_ss(sub, 2, 7, mode)
        jbu, jb7, jd = [], [], []
        for u in range(n_units):
            s_u = [t for t in sub if t[1] != u]
            _, buu = fit_ss(s_u, 2, nm, mode)
            _, b7u = fit_ss(s_u, 2, 7, mode)
            if np.isfinite(buu) and np.isfinite(b7u):
                jbu.append(buu); jb7.append(b7u); jd.append(buu - b7u)
        jbu, jb7, jd = map(np.array, (jbu, jb7, jd))
        fac = (len(jd) - 1.0) / len(jd)
        b_unms.append(bu0); eb_unms.append(math.sqrt(fac * float(np.sum((jbu - jbu.mean()) ** 2))))
        b_27s.append(b70); eb_27s.append(math.sqrt(fac * float(np.sum((jb7 - jb7.mean()) ** 2))))
        diffs.append(bu0 - b70); ediffs.append(math.sqrt(fac * float(np.sum((jd - jd.mean()) ** 2))))
    p_sub = phis[pidx_list]
    b_unms, eb_unms, b_27s, eb_27s, diffs, ediffs = map(np.array, (b_unms, eb_unms, b_27s, eb_27s, diffs, ediffs))
    su, seu, _, _ = wls_linear_trend(p_sub, b_unms, eb_unms)
    s7, se7, _, _ = wls_linear_trend(p_sub, b_27s, eb_27s)
    sd, sed, _, _ = wls_linear_trend(p_sub, diffs, ediffs)
    db_unm, edb_unm = su * 0.045, seu * 0.045
    db_27, edb_27 = s7 * 0.045, se7 * 0.045
    db_pair, edb_pair = sd * 0.045, sed * 0.045
    return {
        "db_unm": db_unm, "edb_unm": edb_unm,
        "db_27": db_27, "edb_27": edb_27,
        "diff": db_unm - db_27, "share_pct": 100.0 * (db_unm - db_27) / db_unm,
        "paired_diff": db_pair, "epaired_diff": edb_pair,
        "paired_share_pct": 100.0 * db_pair / db_unm,
        "paired_z": db_pair / edb_pair if edb_pair > 0 else np.nan,
    }


def analyze_campaign_file(npz_path, verbose=True):
    """Load campaign_N4000_data.npz and run full thermodynamic, power-law, and morphology audit."""
    data = np.load(npz_path)
    phis = data["phis"].astype(np.float64)
    N = int(data["N"])
    poly = float(data["polydispersity"])
    n_reps = int(data["n_reps"])
    n_snaps = int(data["n_snaps"])
    eq_sweeps = int(data["eq_sweeps"])
    samp_sweeps = int(data["samp_sweeps"])
    chains_per_axis = int(data["chains_per_axis"])
    chain_len_mult = float(data["chain_len_mult"])
    swaps_per_sweep = int(data["swaps_per_sweep"])
    obs_delete_frac = float(data["obs_delete_frac"])

    tr_cl = data["tr_clusters"]
    tu_cl = data["tu_clusters"]
    ob_cl = data["ob_clusters"]
    snap_meta = data["snap_meta"]  # (n_phi, n_reps, n_snaps, 10)
    rep_meta = data["rep_meta"]    # (n_phi, n_reps, 21)

    d_ref = 1.0 + poly * ndtri((np.arange(N, dtype=np.float64) + 0.5) / float(N))
    tr_ss = reduce_clusters_to_ss(tr_cl)
    tu_ss = reduce_clusters_to_ss(tu_cl)
    ob_ss = reduce_clusters_to_ss(ob_cl)
    tr_morph = reduce_tr_morphology(tr_cl)

    # Check exact equivalence between raw per-cluster OLS and sufficient-statistics fit
    max_raw_ss_diff = 0.0
    for pi in range(len(phis)):
        m_raw = (tr_cl[:, 0] == pi) & (tr_cl[:, 3] >= 2) & (tr_cl[:, 3] <= 7)
        p_raw, _ = curve_fit(power_law, tr_cl[m_raw, 3], tr_cl[m_raw, 4], p0=[0.55, 0.35], maxfev=5000)
        a_ss, b_ss = fit_ss([t for t in tr_ss if t[0] == pi], 2, 7, "unbinned")
        max_raw_ss_diff = max(max_raw_ss_diff, abs(float(p_raw[0]) - a_ss), abs(float(p_raw[1]) - b_ss))

    # Per-phi thermodynamic summary
    thermo_rows = []
    tot_samples = len(phis) * n_reps * n_snaps * N
    if verbose:
        print(f"Loaded {npz_path}: {len(phis)} phis x {n_reps} reps x {n_snaps} snaps x N={N} ({tot_samples:.2e} particle-samples)")
        print(f"Protocol: eq={eq_sweeps} sweeps, samp_interval={samp_sweeps} sweeps ({chains_per_axis} chains/axis x 3 axes, L_ch={chain_len_mult}*L, {swaps_per_sweep} swaps/sweep)")
        print(f"Raw-cluster vs sufficient-statistics max |diff| on [2,7]: {max_raw_ss_diff:.2e}")
        print("    phi  | eq_c/N pr_c/N |   Z_h1   Z_h2 Z_BMCSL   dZ%  err% | AC1_n1 max_n | <xi>_fl | dG1_tr dG1_ob | Ncl_tr Ncl_ob | max_n_tr max_n_ob")
    for pi, phi in enumerate(phis):
        rm = rep_meta[pi]
        sm = snap_meta[pi]
        zbm = bmcsl_Z(phi, d_ref)
        eq_c = float(np.mean(rm[:, 4]))
        pr_c = float(np.mean(rm[:, 5]))
        zh1 = float(np.mean(rm[:, 11]))
        zh2 = float(np.mean(rm[:, 12]))
        dz = 100.0 * (zh2 - zh1) / zh2
        zerr = 100.0 * (0.5 * (zh1 + zh2) - zbm) / zbm
        nov_tot = int(np.sum(rm[:, 13:16]))
        ac1_n1 = float(np.mean(rm[:, 16]))
        max_n_tr = int(np.max(rm[:, 18]))
        max_n_ob = int(np.max(rm[:, 19]))
        xfl = float(np.mean(sm[:, :, 1]))
        n1_tr = int(np.sum(sm[:, :, 2]))
        n1_ob = int(np.sum(sm[:, :, 4]))
        snaps_phi = n_reps * n_snaps
        dg1_tr = -math.log(n1_tr / float(snaps_phi * N))
        dg1_ob = -math.log(n1_ob / float(snaps_phi * N * (1.0 - obs_delete_frac)))
        ntr = int(np.sum(tr_cl[:, 0] == pi))
        nob = int(np.sum(ob_cl[:, 0] == pi))
        thermo_rows.append({
            "phi": phi, "eq_c_per_N": eq_c, "prod_c_per_N": pr_c,
            "Z_h1": zh1, "Z_h2": zh2, "Z_BMCSL": zbm, "dZ_pct": dz, "zerr_pct": zerr,
            "nov": nov_tot, "ac1_n1": ac1_n1, "xfl": xfl,
            "dg1_tr": dg1_tr, "dg1_ob": dg1_ob,
            "ncl_tr": ntr, "ncl_ob": nob, "max_n_tr": max_n_tr, "max_n_ob": max_n_ob,
        })
        if verbose:
            print(
                f"   {phi:.3f} | {eq_c:6.0f} {pr_c:6.0f} | {zh1:6.3f} {zh2:6.3f} {zbm:7.3f} {dz:+5.2f} {zerr:+5.2f} "
                f"| {ac1_n1:+6.3f} {max_n_tr:5d} |  {xfl:.4f} |  {dg1_tr:5.3f}  {dg1_ob:5.3f} "
                f"| {ntr:6d} {nob:6d} | {max_n_tr:8d} {max_n_ob:8d}"
            )
    if verbose:
        print(f"  Total clusters: N_tr={len(tr_cl)}, N_tu={len(tu_cl)}, N_ob={len(ob_cl)}")

    # Power-law fits across all 10 phis AND on exact 7 Zenodo phis (with exact Zenodo n_max!)
    zen_idx_map = [int(np.argmin(np.abs(phis - pz))) for pz in ZENODO_PHIS]
    camp_res = {}
    for dlabel, ss_data in [
        ("TRUE SANN-raw (tr)", tr_ss),
        ("TRUE SANN-union (tu)", tu_ss),
        ("EXP-ERROR MATCHED (ob)", ob_ss),
    ]:
        ap, bp = fit_ss(ss_data, 2, 1000, "unbinned")
        w27 = pooled_weights_map(ss_data, 2, 7)
        sd27 = pooled_sd_map(ss_data, 2, 7)
        if verbose:
            print(f"\n  [{dlabel} — Pooled all-n: a={ap:.4f}, b={bp:.4f} | {n_reps}-replica jackknife + WLS]")
        specs = [
            ("UNMATCHED all-n (unbinned)",       "all",      "unbinned",          list(range(len(phis))), None, None),
            ("UNMATCHED all-n (binned_unw)",     "all",      "binned_unw",        list(range(len(phis))), None, None),
            ("7-phi Zenodo nmax (unbinned)",     "zen_nmax", "unbinned",          zen_idx_map,            None, None),
            ("7-phi Zenodo nmax (binned_unw)",   "zen_nmax", "binned_unw",        zen_idx_map,            None, None),
            ("7-phi MATCHED [2, 7] (unbinned)",  (2, 7),     "unbinned",          zen_idx_map,            None, None),
            ("MATCHED [2, 6]  (unbinned)",       (2, 6),     "unbinned",          list(range(len(phis))), None, None),
            ("MATCHED [2, 7]  (unbinned)",       (2, 7),     "unbinned",          list(range(len(phis))), None, None),
            ("MATCHED [2, 8]  (unbinned)",       (2, 8),     "unbinned",          list(range(len(phis))), None, None),
            ("MATCHED [2, 10] (unbinned)",       (2, 10),    "unbinned",          list(range(len(phis))), None, None),
            ("MATCHED [2, 7]  (binned_p_sem)",   (2, 7),     "binned_pooled_sem", list(range(len(phis))), None, sd27),
            ("MATCHED [2, 7]  (binned_sem)",     (2, 7),     "binned_sem",        list(range(len(phis))), None, None),
            ("MATCHED [2, 10] (binned_sem)",     (2, 10),    "binned_sem",        list(range(len(phis))), None, None),
            ("MATCHED [2, 7]  (binned_unw)",     (2, 7),     "binned_unw",        list(range(len(phis))), None, None),
            ("MATCHED [2, 7]  (log_bin_unw)",    (2, 7),     "log_binned_unw",    list(range(len(phis))), None, None),
            ("MATCHED [2, 7]  (bin_rms_unw)",    (2, 7),     "binned_rms_unw",    list(range(len(phis))), None, None),
            ("MATCHED [2, 7]  (fixed_weight)",   (2, 7),     "fixed_weight",      list(range(len(phis))), w27,  None),
            ("MATCHED [3, 8]  (unbinned)",       (3, 8),     "unbinned",          list(range(len(phis))), None, None),
            ("MATCHED [3, 10] (unbinned)",       (3, 10),    "unbinned",          list(range(len(phis))), None, None),
            ("MATCHED [4, 12] (b_sem,p>=.505)",  (4, 12),    "binned_sem",        list(range(2, len(phis))), None, None),
        ]
        for wlabel, wspec, fmode, pidx_list, fw, psd in specs:
            aa, ea, bb, eb = [], [], [], []
            for j_pos, pi in enumerate(pidx_list):
                if wspec == "all":
                    nmin, nmax = 2, 1000
                elif wspec == "zen_nmax":
                    nmin, nmax = 2, ZENODO_GT_NMAX[j_pos]
                else:
                    nmin, nmax = wspec
                a0, sea, b0, seb = jackknife_ss_phi(ss_data, pi, n_reps, nmin, nmax, fmode, fixed_w=fw, pooled_sd=psd)
                aa.append(a0); ea.append(sea); bb.append(b0); eb.append(seb)
            aa, ea, bb, eb = map(np.array, (aa, ea, bb, eb))
            sub_phis = phis[pidx_list]
            sa, sea_sl, c2a, dfa = wls_linear_trend(sub_phis, aa, ea)
            sb, seb_sl, c2b, dfb = wls_linear_trend(sub_phis, bb, eb)
            da, eda = sa * 0.045, sea_sl * 0.045
            db, edb = sb * 0.045, seb_sl * 0.045
            if verbose:
                print(
                    f"    {wlabel:32s} | a:{aa[0]:.4f}->{aa[-1]:.4f} Da={da:+.4f}+/-{eda:.4f} (z={sa/sea_sl:+.1f}) "
                    f"| b:{bb[0]:.4f}->{bb[-1]:.4f} Db={db:+.4f}+/-{edb:.4f} (db/dphi={sb:+.3f}+/-{seb_sl:.3f}, z={sb/seb_sl:+.2f}, c2/df={c2b:.1f}/{dfb})"
                )
            camp_res[(dlabel, wlabel)] = {
                "phis": sub_phis, "a": aa, "ea": ea, "b": bb, "eb": eb,
                "sa": sa, "sea": sea_sl, "c2a": c2a, "dfa": dfa,
                "sb": sb, "seb": seb_sl, "c2b": c2b, "dfb": dfb,
                "da": da, "eda": eda, "db": db, "edb": edb,
                "pooled": (ap, bp),
            }

    # Microscopic morphology trends across 10 phis (exact n_reps-replica SEs)
    morph_by = {}
    for row in tr_morph:
        morph_by.setdefault((row[0], row[2]), []).append(row)
    morph_slopes = {}
    obs_names = ["lnRg", "z_int", "r_nn", "Rg/rnn", "kap2", "xi_xt", "xi_fl"]
    if verbose:
        print(f"\n  Microscopic Mechanism (TRUE SANN-raw, {n_reps}-replica SEs across {len(phis)} phis):")
    for nv in (2, 3, 4, 5, 6, 8):
        vals_m = {k: [] for k in obs_names}
        vals_e = {k: [] for k in obs_names}
        for pi in range(len(phis)):
            recs = morph_by.get((pi, nv), [])
            tot_c = sum(r[3] for r in recs)
            if tot_c >= 15 and len(recs) >= 3:
                for idx_o, k in enumerate(obs_names):
                    col_i = idx_o + 4
                    tot_sum = sum(r[col_i] for r in recs)
                    rep_means = np.array([r[col_i] / r[3] for r in recs], dtype=np.float64)
                    vals_m[k].append(tot_sum / tot_c)
                    vals_e[k].append(float(rep_means.std(ddof=1) / math.sqrt(len(rep_means))))
            else:
                for k in obs_names:
                    vals_m[k].append(np.nan)
                    vals_e[k].append(np.nan)
        parts = []
        for k in obs_names[:5]:
            ym, ye = np.array(vals_m[k]), np.array(vals_e[k])
            sl, se, _, _ = wls_linear_trend(phis, ym, ye)
            morph_slopes[(nv, k)] = (float(ym[0]), float(ym[-1]), sl, se)
            if np.isfinite(sl):
                parts.append(f"{k}:{ym[0]:.4f}->{ym[-1]:.4f}(d/dphi={sl:+.3f}+/-{se:.3f},z={sl/se:+.1f})")
        for k in obs_names[5:]:
            ym, ye = np.array(vals_m[k]), np.array(vals_e[k])
            sl, se, _, _ = wls_linear_trend(phis, ym, ye)
            morph_slopes[(nv, k)] = (float(ym[0]), float(ym[-1]), sl, se)
        if verbose:
            print(f"    n={nv}: " + " | ".join(parts))

    # Window-bias decompositions (unpaired WLS difference + paired replica-jackknife WLS)
    wb = {}
    all_idx = list(range(len(phis)))
    for key_short, ss_data in [("tr", tr_ss), ("tu", tu_ss), ("ob", ob_ss)]:
        wb[key_short] = {
            "all_n": paired_window_bias(ss_data, phis, all_idx, n_reps, [1000] * len(phis), "unbinned"),
            "zen_7": paired_window_bias(ss_data, phis, zen_idx_map, n_reps, ZENODO_GT_NMAX, "unbinned"),
            "all_n_sem": paired_window_bias(ss_data, phis, all_idx, n_reps, [1000] * len(phis), "binned_sem"),
        }
    if verbose:
        print("\n  Window-Bias Decomposition (0.495 -> 0.540, unbinned):")
        for tag, name in [("tr", "TRUE-raw (tr)"), ("tu", "TRUE-uni (tu)"), ("ob", "OBS-err  (ob)")]:
            a = wb[tag]["all_n"]
            z = wb[tag]["zen_7"]
            print(
                f"    {name} 10-phi all-n  : Db_all={a['db_unm']:+.4f}+/-{a['edb_unm']:.4f} = [2,7] {a['db_27']:+.4f}+/-{a['edb_27']:.4f} "
                f"+ {a['diff']:+.4f} ({a['share_pct']:.1f}%) | paired_WLS(b_all-b_27)={a['paired_diff']:+.4f}+/-{a['epaired_diff']:.4f} (z={a['paired_z']:+.2f}, {a['paired_share_pct']:.1f}%)"
            )
            print(
                f"    {name}  7-phi Zen-nm : Db_zen={z['db_unm']:+.4f}+/-{z['edb_unm']:.4f} = [2,7] {z['db_27']:+.4f}+/-{z['edb_27']:.4f} "
                f"+ {z['diff']:+.4f} ({z['share_pct']:.1f}%) | paired_WLS(b_zen-b_27)={z['paired_diff']:+.4f}+/-{z['epaired_diff']:.4f} (z={z['paired_z']:+.2f}, {z['paired_share_pct']:.1f}%)"
            )

    return {
        "phis": phis,
        "N": N,
        "n_reps": n_reps,
        "n_snaps": n_snaps,
        "eq_sweeps": eq_sweeps,
        "samp_sweeps": samp_sweeps,
        "max_raw_ss_diff": max_raw_ss_diff,
        "thermo": thermo_rows,
        "tr_ss": tr_ss,
        "tu_ss": tu_ss,
        "ob_ss": ob_ss,
        "tr_morph": tr_morph,
        "camp_res": camp_res,
        "morph_slopes": morph_slopes,
        "window_bias": wb,
        "n_clusters": (len(tr_cl), len(tu_cl), len(ob_cl)),
    }


def main():
    npz_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(SCRIPT_DIR, "campaign_N4000_data.npz")
    analyze_campaign_file(npz_path, verbose=True)


if __name__ == "__main__":
    main()
