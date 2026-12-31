#!/usr/bin/env python3
"""
Standalone statistical analysis module for Physics Commons problem PC-004463.

Loads the shipped per-configuration .npz archives in data/ and calibrated vector
curves in data/charbonneau_curves.json, verifies internal structural invariants
and SHA-256 digests, and computes EVERY summary statistic, WLS exponent, bootstrap
and jackknife error bar, global CDF collapse model selection (chi^2, RMS, BIC),
rolling-window drift, internal and external out-of-sample cross-validation,
4-ensemble 2D universality check, 3D comparison, contact-force exponents
(theta_e, theta_l), and exact contact-opening floppy-mode IPR scaling directly
from per-configuration data.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
"""

import argparse
import hashlib
import json
import math
import os
from pathlib import Path

for _env in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_env, "1")

import numpy as np
from scipy.optimize import minimize_scalar

GAMMA_MF = 0.41269
A_MF = 1.0 - GAMMA_MF
THETA_E_MF = 0.42311
THETA_L_LIT = 0.17462

PRIMARY_SIZES = [32, 64, 128, 256, 512, 1024, 2048]
CTRL_ENSEMBLES = ["lognormal10", "lognormal30", "bidisperse14"]
CTRL_SIZES = [64, 128, 256, 512]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def wls_fit(x, y, s):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    s = np.asarray(s, dtype=float)
    w = 1.0 / (s * s)
    W = float(np.sum(w))
    wx = float(np.sum(w * x))
    wy = float(np.sum(w * y))
    wxx = float(np.sum(w * x * x))
    wxy = float(np.sum(w * x * y))
    det = W * wxx - wx * wx
    sl = (W * wxy - wx * wy) / det
    se = math.sqrt(W / det)
    ic = (wxx * wy - wx * wxy) / det
    c2 = float(np.sum(w * (y - (ic + sl * x)) ** 2))
    return sl, se, ic, c2


def bootstrap_se_log10_median(vals, rng, n_boot=4000):
    vals = np.asarray(vals, dtype=float)
    n = len(vals)
    idx = rng.integers(0, n, size=(n_boot, n))
    meds = np.median(vals[idx], axis=1)
    return float(np.std(np.log10(meds), ddof=1))


def bootstrap_se_log10_g0(h1, ngaps, rng, n_boot=4000):
    h1 = np.asarray(h1, dtype=float)
    ngaps = np.asarray(ngaps, dtype=float)
    n = len(h1)
    idx = rng.integers(0, n, size=(n_boot, n))
    med_h1 = np.median(h1[idx], axis=1)
    mean_ng = np.mean(ngaps[idx], axis=1)
    g0 = math.log(2.0) / (mean_ng * med_h1)
    return float(np.std(np.log10(g0), ddof=1))


def bootstrap_se_median(vals, rng, n_boot=4000):
    vals = np.asarray(vals, dtype=float)
    n = len(vals)
    idx = rng.integers(0, n, size=(n_boot, n))
    meds = np.median(vals[idx], axis=1)
    return float(np.std(meds, ddof=1))


def jackknife_log10_cdf(hist, n_tot_per_cfg, n_blocks=20, min_count=20):
    """
    Compute empirical log10 CDF and delete-one-block jackknife SE directly from
    per-configuration histograms.
    hist: (n_ok, n_bins) uint16/int
    n_tot_per_cfg: (n_ok,) total items per configuration
    """
    n_ok, n_bins = hist.shape
    K = min(n_blocks, n_ok)
    cum = np.cumsum(hist.astype(np.int64), axis=1)
    tot_cum = np.sum(cum, axis=0)
    tot_n = float(np.sum(n_tot_per_cfg))

    log10_cdf = np.full(n_bins, np.nan, dtype=np.float64)
    se_log10 = np.full(n_bins, np.nan, dtype=np.float64)

    # Balanced strided blocks (seeds are independent i.i.d.)
    block_ids = np.arange(n_ok) % K
    blk_cum = np.zeros((K, n_bins), dtype=np.int64)
    blk_n = np.zeros(K, dtype=np.float64)
    for b in range(K):
        m = block_ids == b
        blk_cum[b] = np.sum(cum[m], axis=0)
        blk_n[b] = float(np.sum(n_tot_per_cfg[m]))

    loo_cum = tot_cum[None, :] - blk_cum
    loo_n = (tot_n - blk_n)[:, None]
    valid = (tot_cum >= min_count) & np.all(loo_cum > 0, axis=0) & (tot_cum < tot_n)

    if np.any(valid):
        log10_cdf[valid] = np.log10(tot_cum[valid] / tot_n)
        y_loo = np.log10(loo_cum[:, valid] / loo_n)
        y_bar = np.mean(y_loo, axis=0)
        var = ((K - 1.0) / K) * np.sum((y_loo - y_bar[None, :]) ** 2, axis=0)
        se_log10[valid] = np.sqrt(var)

    # Right endpoint (CDF == 1.0)
    if tot_cum[-1] == int(tot_n):
        log10_cdf[-1] = 0.0
        se_log10[-1] = 0.0

    return log10_cdf, se_log10, tot_cum


def load_and_verify_data(data_dir: Path, check_hashes: bool = True):
    """Load all .npz per-configuration files and verify every structural invariant."""
    manifest_path = data_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else None
    charb = json.loads((data_dir / "charbonneau_curves.json").read_text())

    manifest_map = {}
    if manifest is not None:
        for entry in manifest["datasets"]:
            manifest_map[(entry["ensemble"], int(entry["N"]))] = entry

    primary = {}
    controls = {ens: {} for ens in CTRL_ENSEMBLES}

    def _load_one(ens, N, prefix):
        p = data_dir / f"{prefix}_{ens}_N{N:04d}.npz"
        assert p.exists(), f"Missing dataset file: {p}"
        if check_hashes and (ens, N) in manifest_map:
            exp = manifest_map[(ens, N)]
            got_hash = sha256_file(p)
            assert got_hash == exp["sha256"], f"SHA-256 mismatch for {p.name}"
        d = dict(np.load(p))
        n_ok = int(d["n_ok"])
        n_tot = int(d["n_tot"])
        assert n_ok == len(d["seed_ok"]) == int(np.sum(d["ok_mask"]))
        assert n_tot == len(d["seeds_all"]) == len(d["ok_mask"])
        assert len(np.unique(d["seeds_all"])) == n_tot, f"Duplicate seeds in {p.name}"
        assert float(np.max(d["max_cerr"])) < 1e-13, f"Contact error >= 1e-13 in {p.name}"
        assert float(np.max(d["max_fberr"])) < 1e-9, f"Force balance error >= 1e-9 in {p.name}"
        assert float(np.min(d["min_f"])) > 0.0, f"Non-positive force in {p.name}"
        assert float(np.min(d["h_top_ss"][:, 0])) > 0.0, f"Non-positive gap in {p.name}"
        assert np.array_equal(d["hist_ss"].sum(axis=1), d["n_gaps_ss"]), f"Gap hist sum mismatch in {p.name}"
        if bool(d["record_micro"]):
            assert np.array_equal(d["hist_bulk"] + d["hist_buck"], d["hist_ss"]), f"Bulk+buck mismatch in {p.name}"
            assert np.array_equal(d["hist_fe"].sum(axis=1), d["n_fe"]), f"f_e hist sum mismatch in {p.name}"
            assert np.array_equal(d["hist_fl"].sum(axis=1), d["n_fl"]), f"f_l hist sum mismatch in {p.name}"
            assert np.array_equal(d["n_fe"] + d["n_fl"], 2 * d["Ns"] - 1), f"Isostatic force count mismatch in {p.name}"
        return d

    for N in PRIMARY_SIZES:
        primary[N] = _load_one("lognormal20", N, "primary")
    for ens in CTRL_ENSEMBLES:
        for N in CTRL_SIZES:
            controls[ens][N] = _load_one(ens, N, "ctrl")

    return {"primary": primary, "controls": controls, "charb": charb, "manifest": manifest}


def summarize_primary_size(N: int, d: dict):
    rng = np.random.default_rng(20264463 + N)
    n_ok = int(d["n_ok"])
    n_tot = int(d["n_tot"])
    Ns = d["Ns"].astype(float)
    n_buck = d["n_buck"].astype(float)
    phi_J = d["phi_J"]
    ng_ss = d["n_gaps_ss"].astype(float)
    ng_bulk = d["n_gaps_bulk"].astype(float)
    ng_buck = d["n_gaps_buck"].astype(float)

    h1 = d["h_top_ss"][:, 0]
    h2 = d["h_top_ss"][:, 1]
    h3 = d["h_top_ss"][:, 2]
    h5 = d["h_top_ss"][:, 4]
    hbulk1 = d["h_top_bulk"][:, 0]
    hbuck1 = d["h_top_buck"][:, 0]

    lh1 = np.log10(h1)
    lh5 = np.log10(h5)
    lhbulk = np.log10(hbulk1)
    lhbuck = np.log10(hbuck1)

    med_h1 = float(np.median(h1))
    se_log_med_h1 = bootstrap_se_log10_median(h1, rng)
    g0_med = math.log(2.0) / (float(np.mean(ng_ss)) * med_h1)
    se_log_g0 = bootstrap_se_log10_g0(h1, ng_ss, rng)

    # Exponential Weibull shape diagnostic: for Exp(lambda), std(ln X) = pi/sqrt(6)
    k_std = (math.pi / math.sqrt(6.0)) / float(np.std(np.log(h1), ddof=1))

    lh_grid = d["gap_lh_edges"].astype(float)
    log10_cdf, se_log10, tot_cum = jackknife_log10_cdf(d["hist_ss"], d["n_gaps_ss"], n_blocks=20, min_count=20)

    # Evaluate <N_gaps> * c_N(med_h1) directly from per-config CDF
    m_v = np.isfinite(log10_cdf)
    cdf_at_med = 10.0 ** float(np.interp(math.log10(med_h1), lh_grid[m_v], log10_cdf[m_v]))
    rank_at_med = float(np.mean(ng_ss)) * cdf_at_med

    # Small-gap buckler participation fraction for h <= 10^-2 (edge index where lh == -2.0)
    idx_m2 = int(np.argmin(np.abs(lh_grid - (-2.0))))
    idx_m15 = int(np.argmin(np.abs(lh_grid - (-1.5))))
    cum_ss_m2 = int(np.sum(d["hist_ss"][:, : idx_m2 + 1]))
    cum_buck_m2 = int(np.sum(d["hist_buck"][:, : idx_m2 + 1]))
    buck_gap_frac_001 = cum_buck_m2 / cum_ss_m2 if cum_ss_m2 > 0 else math.nan
    cum_ss_m15 = int(np.sum(d["hist_ss"][:, : idx_m15 + 1]))
    cum_buck_m15 = int(np.sum(d["hist_buck"][:, : idx_m15 + 1]))
    buck_gap_frac_003 = cum_buck_m15 / cum_ss_m15 if cum_ss_m15 > 0 else math.nan

    # Direct 0.20-dex PDF bin counts on [-6.0, 0.0]:
    # lh_grid[120] == -6.0; bins 121..360 are 240 bins of width 0.025 -> 30 bins of width 0.20
    cnt_ss_02 = np.sum(d["hist_ss"][:, 121:361].astype(np.int64), axis=0).reshape(30, 8).sum(axis=1)

    # Contact force CDFs (extended f_e and localized f_l)
    lf_edges = d["force_lf_edges"].astype(float)  # 161 edges [-7.0 .. 1.0]
    lc_fe, se_fe, _ = jackknife_log10_cdf(d["hist_fe"], d["n_fe"], n_blocks=20, min_count=20)
    lc_fl, se_fl, _ = jackknife_log10_cdf(d["hist_fl"], d["n_fl"], n_blocks=20, min_count=20)

    # Contact-opening floppy-mode IPR and median displacement
    ipr_ext = d["ipr_ext_med"]
    ipr_all = d["ipr_all_med"]
    raw_ext = d["medu_raw_ext_med"]
    rms_ext = d["medu_rms_ext_med"]
    raw_all = d["medu_raw_all_med"]
    rms_all = d["medu_rms_all_med"]

    return {
        "N": N,
        "n_ok": n_ok,
        "n_tot": n_tot,
        "phi_mean": float(np.mean(phi_J)),
        "phi_std": float(np.std(phi_J, ddof=1)),
        "Ns_mean": float(np.mean(Ns)),
        "rat_frac": float(1.0 - np.mean(Ns) / N),
        "buck_frac": float(np.mean(n_buck / Ns)),
        "gaps_per_Ns": float(np.mean(ng_ss / Ns)),
        "max_cerr": float(np.max(d["max_cerr"])),
        "max_fberr": float(np.max(d["max_fberr"])),
        "tot_gaps_ss": int(np.sum(d["n_gaps_ss"])),
        "tot_gaps_bulk": int(np.sum(d["n_gaps_bulk"])),
        "tot_gaps_buck": int(np.sum(d["n_gaps_buck"])),
        "buck_gap_frac_001": buck_gap_frac_001,
        "buck_gap_frac_003": buck_gap_frac_003,
        "med_h1": med_h1,
        "se_log_med_h1": se_log_med_h1,
        "mean_log10_h1": float(np.mean(lh1)),
        "se_log10_h1": float(np.std(lh1, ddof=1) / math.sqrt(n_ok)),
        "mean_log10_h5": float(np.mean(lh5)),
        "se_log10_h5": float(np.std(lh5, ddof=1) / math.sqrt(n_ok)),
        "mean_log10_hbulk": float(np.mean(lhbulk)),
        "se_log10_hbulk": float(np.std(lhbulk, ddof=1) / math.sqrt(n_ok)),
        "mean_log10_hbuck": float(np.mean(lhbuck)),
        "se_log10_hbuck": float(np.std(lhbuck, ddof=1) / math.sqrt(n_ok)),
        "g0_med": g0_med,
        "se_log_g0": se_log_g0,
        "k_std": k_std,
        "rank_at_med": rank_at_med,
        "med_h2_over_h1": float(np.median(h2 / h1)),
        "med_h3_over_h2": float(np.median(h3 / h2)),
        "lh_grid": lh_grid,
        "log10_cdf": log10_cdf,
        "se_log10": se_log10,
        "cnt_ss_02": cnt_ss_02,
        "lf_edges": lf_edges,
        "log10_cdf_fe": lc_fe[:-1],  # aligned with lf_edges
        "se_log10_fe": se_fe[:-1],
        "log10_cdf_fl": lc_fl[:-1],
        "se_log10_fl": se_fl[:-1],
        "tot_fe": int(np.sum(d["n_fe"])),
        "tot_fl": int(np.sum(d["n_fl"])),
        "ipr_ext_med": float(np.median(ipr_ext)),
        "ipr_ext_se": bootstrap_se_median(ipr_ext, rng),
        "ipr_all_med": float(np.median(ipr_all)),
        "ipr_all_se": bootstrap_se_median(ipr_all, rng),
        "medu_raw_ext": float(np.median(raw_ext)),
        "medu_raw_ext_se": bootstrap_se_median(raw_ext, rng),
        "medu_rms_ext": float(np.median(rms_ext)),
        "medu_rms_ext_se": bootstrap_se_median(rms_ext, rng),
        "medu_raw_all": float(np.median(raw_all)),
        "medu_raw_all_se": bootstrap_se_median(raw_all, rng),
        "medu_rms_all": float(np.median(rms_all)),
        "medu_rms_all_se": bootstrap_se_median(rms_all, rng),
    }


def summarize_control_size(N: int, d: dict):
    n_ok = int(d["n_ok"])
    n_tot = int(d["n_tot"])
    h1 = d["h_top_ss"][:, 0]
    h5 = d["h_top_ss"][:, 4]
    lh1 = np.log10(h1)
    lh5 = np.log10(h5)
    lh_grid = d["gap_lh_edges"].astype(float)
    log10_cdf, se_log10, _ = jackknife_log10_cdf(d["hist_ss"], d["n_gaps_ss"], n_blocks=20, min_count=20)
    return {
        "N": N,
        "n_ok": n_ok,
        "n_tot": n_tot,
        "phi_mean": float(np.mean(d["phi_J"])),
        "rat_frac": float(1.0 - np.mean(d["Ns"]) / N),
        "buck_frac": float(np.mean(d["n_buck"] / d["Ns"])),
        "mean_log10_h1": float(np.mean(lh1)),
        "se_log10_h1": float(np.std(lh1, ddof=1) / math.sqrt(n_ok)),
        "mean_log10_h5": float(np.mean(lh5)),
        "se_log10_h5": float(np.std(lh5, ddof=1) / math.sqrt(n_ok)),
        "n_degenerate_h1": int(np.sum(h1 < 1e-10)),
        "lh_grid": lh_grid,
        "log10_cdf": log10_cdf,
        "se_log10": se_log10,
    }


def run_full_analysis(data_dir: Path, verbose: bool = True, check_hashes: bool = True):
    raw = load_and_verify_data(data_dir, check_hashes=check_hashes)
    sdict = {N: summarize_primary_size(N, raw["primary"][N]) for N in PRIMARY_SIZES}
    cdict = {
        ens: {N: summarize_control_size(N, raw["controls"][ens][N]) for N in CTRL_SIZES}
        for ens in CTRL_ENSEMBLES
    }

    prim_ok = sum(sdict[N]["n_ok"] for N in PRIMARY_SIZES)
    prim_tot = sum(sdict[N]["n_tot"] for N in PRIMARY_SIZES)
    prim_particles = sum(N * sdict[N]["n_ok"] for N in PRIMARY_SIZES)
    ctrl_ok = {ens: sum(cdict[ens][N]["n_ok"] for N in CTRL_SIZES) for ens in CTRL_ENSEMBLES}
    ctrl_tot = {ens: sum(cdict[ens][N]["n_tot"] for N in CTRL_SIZES) for ens in CTRL_ENSEMBLES}
    grand_ok = prim_ok + sum(ctrl_ok.values())
    grand_tot = prim_tot + sum(ctrl_tot.values())

    if verbose:
        print(f"\nLoaded & verified {grand_ok:,}/{grand_tot:,} exact machine-precision packings from {data_dir.name}/:")
        print(f"  Primary 20% log-normal (N=32..2048): {prim_ok:,}/{prim_tot:,} ({prim_particles/1e6:.2f}M particles)")
        for N in PRIMARY_SIZES:
            s = sdict[N]
            print(
                f"    N={N:4d}: {s['n_ok']:4d}/{s['n_tot']:4d} ({100*s['n_ok']/s['n_tot']:5.1f}%) | "
                f"phi_J={s['phi_mean']:.5f} | rat={s['rat_frac']:.4f} | buck={s['buck_frac']:.4f} | "
                f"gaps/Ns={s['gaps_per_Ns']:.3f} | buck_gaps(h<=0.01)={100*s['buck_gap_frac_001']:.1f}% | "
                f"k_std={s['k_std']:.3f} | rank(med_h1)={s['rank_at_med']:.3f}"
            )
        for ens in CTRL_ENSEMBLES:
            c_str = ", ".join(f"N={N}:{cdict[ens][N]['n_ok']}/{cdict[ens][N]['n_tot']}" for N in CTRL_SIZES)
            print(f"  Control {ens:12s}: {ctrl_ok[ens]:,}/{ctrl_tot[ens]:,} ({c_str})")

    # 3a. Extreme-value & microscopic bulk-vs-buckler WLS fits
    lN = np.log10(PRIMARY_SIZES)
    tests_ev = [
        ("gmean(h_1) [all ss]",  [sdict[N]["mean_log10_h1"] for N in PRIMARY_SIZES],    [sdict[N]["se_log10_h1"] for N in PRIMARY_SIZES],    -1.0 / A_MF),
        ("median(h_1) [all ss]", [math.log10(sdict[N]["med_h1"]) for N in PRIMARY_SIZES], [sdict[N]["se_log_med_h1"] for N in PRIMARY_SIZES], -1.0 / A_MF),
        ("gmean(h_5) [all ss]",  [sdict[N]["mean_log10_h5"] for N in PRIMARY_SIZES],    [sdict[N]["se_log10_h5"] for N in PRIMARY_SIZES],    -1.0 / A_MF),
        ("g_0(N) [linear core]", [math.log10(sdict[N]["g0_med"]) for N in PRIMARY_SIZES], [sdict[N]["se_log_g0"] for N in PRIMARY_SIZES],     GAMMA_MF / A_MF),
        ("gmean(h_min) [BULK]",  [sdict[N]["mean_log10_hbulk"] for N in PRIMARY_SIZES], [sdict[N]["se_log10_hbulk"] for N in PRIMARY_SIZES], -1.0 / A_MF),
        ("gmean(h_min) [BUCK]",  [sdict[N]["mean_log10_hbuck"] for N in PRIMARY_SIZES], [sdict[N]["se_log10_hbuck"] for N in PRIMARY_SIZES], -1.0 / A_MF),
    ]
    ev_res = {}
    if verbose:
        print(f"\n3a. Exact extreme-value & linear-core scaling (N = 32..2048, {prim_ok:,} exact packings):")
    for lab, y, se, mf in tests_ev:
        sl, s_sl, _, c2 = wls_fit(lN, y, se)
        z = (sl - mf) / s_sl
        g_imp = (sl / (1.0 + sl)) if mf > 0 else (1.0 + 1.0 / sl)
        g_se = (s_sl / ((1.0 + sl) ** 2)) if mf > 0 else (s_sl / (sl * sl))
        ev_res[lab] = {"slope": sl, "se": s_sl, "z_mf": z, "gamma": g_imp, "gamma_se": g_se, "chi2": c2}
        if verbose:
            print(f"  {lab:22s} | slope = {sl:+.4f} +- {s_sl:.4f} (MF={mf:+.4f}, {z:+5.1f} sig) | gamma_eff = {g_imp:.4f} +- {g_se:.4f} | chi2/5 = {c2:.2f}")

    gb, sb = ev_res["gmean(h_min) [BULK]"]["gamma"], ev_res["gmean(h_min) [BULK]"]["gamma_se"]
    gk, sk = ev_res["gmean(h_min) [BUCK]"]["gamma"], ev_res["gmean(h_min) [BUCK]"]["gamma_se"]
    split_diff = gb - gk
    split_se = math.hypot(sb, sk)
    z_split = split_diff / split_se
    if verbose:
        print(f"  --> Bulk-vs-buckler splitting: gamma_bulk - gamma_buck = {split_diff:+.4f} +- {split_se:.4f} ({z_split:+.2f} sigma)")

    # 3b. Direct bulk PDF g(h) exponent at N=512, 1024, 2048
    edges = np.linspace(-6.0, 0.0, 31)
    h_lo = 10.0 ** edges[:-1]
    h_hi = 10.0 ** edges[1:]
    dh = h_hi - h_lo
    h_mid = np.sqrt(h_lo * h_hi)
    pdf_res = {}
    if verbose:
        print("\n3b. Direct bulk PDF g(h) exponent gamma_PDF = -d(ln g)/d(ln h) (h in [20*med_h1, 0.03]):")
    for N in [512, 1024, 2048]:
        cnt = sdict[N]["cnt_ss_02"].astype(float)
        g_est = cnt / (sdict[N]["tot_gaps_ss"] * dh)
        mask = (h_mid >= 20.0 * sdict[N]["med_h1"]) & (h_mid <= 0.03) & (cnt >= 20)
        sl, se, _, c2 = wls_fit(np.log10(h_mid[mask]), np.log10(g_est[mask]), 1.0 / (np.sqrt(cnt[mask]) * math.log(10.0)))
        z_mf = (-sl - GAMMA_MF) / se
        pdf_res[N] = {"gamma_pdf": -sl, "se": se, "z_mf": z_mf, "n_bins": int(np.sum(mask)), "chi2": c2}
        if verbose:
            print(f"  N={N:4d} ({int(np.sum(mask)):2d} bins): gamma_PDF = {-sl:.4f} +- {se:.4f} (diff vs MF = {z_mf:+.1f} sigma)")

    # Helper for CDF interpolation from per-config summaries
    def interp_dict(dmap, N, lh):
        g = dmap[N]["lh_grid"]
        c = dmap[N]["log10_cdf"]
        s = dmap[N]["se_log10"]
        m = np.isfinite(c) & np.isfinite(s) & (s > 0)
        xs = g[m]
        if len(xs) == 0 or lh < xs[0] or lh > xs[-1]:
            return math.nan, math.nan
        return float(np.interp(lh, xs, c[m])), float(np.interp(lh, xs, s[m]))

    t_grid = np.linspace(-0.5, 2.0, 51)

    def eval_cdf_collapse(dmap, fn, sub_N, a_eff=A_MF, h_cut=-1.5):
        c2 = 0.0
        dof = 0
        sq = []
        for t in t_grid:
            ys, ws = [], []
            for N in sub_N:
                b, c = fn(N)
                lh = t - (math.log10(N) + b) / a_eff
                if lh > h_cut:
                    continue
                lc, se = interp_dict(dmap, N, lh)
                if math.isnan(lc) or math.isnan(se) or se <= 0 or se > 0.15:
                    continue
                ys.append(lc + math.log10(N) + c)
                ws.append(1.0 / (se * se))
            if len(ys) < 2:
                continue
            ys = np.array(ys)
            ws = np.array(ws)
            mu = float(np.sum(ws * ys) / np.sum(ws))
            c2 += float(np.sum(ws * (ys - mu) ** 2))
            dof += len(ys) - 1
            sq.extend(((ys - np.mean(ys)) ** 2).tolist())
        return c2, dof, math.sqrt(np.mean(sq)) if sq else math.nan

    # 3c. Global model selection on our N=32..2048 (h <= 0.0316)
    Nref = 256.0
    ln_ref = math.log(Nref)
    r_m0 = eval_cdf_collapse(sdict, lambda N: (0.0, 0.0), PRIMARY_SIZES)
    r_m2f = eval_cdf_collapse(
        sdict,
        lambda N: (-2.5 * math.log10(math.log(N) / ln_ref), -2.5 * math.log10(math.log(N) / ln_ref)),
        PRIMARY_SIZES,
    )
    o_m1 = minimize_scalar(
        lambda xi: eval_cdf_collapse(sdict, lambda N: (xi * math.log10(math.log(N) / ln_ref), 0.0), PRIMARY_SIZES)[0],
        bounds=(-3, 1),
        method="bounded",
    )
    o_m2 = minimize_scalar(
        lambda xi: eval_cdf_collapse(
            sdict,
            lambda N: (xi * math.log10(math.log(N) / ln_ref), xi * math.log10(math.log(N) / ln_ref)),
            PRIMARY_SIZES,
        )[0],
        bounds=(-5, 1),
        method="bounded",
    )
    o_m3 = minimize_scalar(
        lambda p: eval_cdf_collapse(
            sdict, lambda N: (p * math.log10(N / Nref), p * math.log10(N / Nref)), PRIMARY_SIZES
        )[0],
        bounds=(-0.7, 0.1),
        method="bounded",
    )
    o_m4 = minimize_scalar(
        lambda g: eval_cdf_collapse(sdict, lambda N: (0.0, 0.0), PRIMARY_SIZES, a_eff=1.0 - g)[0],
        bounds=(0.25, 0.48),
        method="bounded",
    )

    c_m1 = eval_cdf_collapse(sdict, lambda N: (o_m1.x * math.log10(math.log(N) / ln_ref), 0.0), PRIMARY_SIZES)
    c_m2 = eval_cdf_collapse(
        sdict,
        lambda N: (o_m2.x * math.log10(math.log(N) / ln_ref), o_m2.x * math.log10(math.log(N) / ln_ref)),
        PRIMARY_SIZES,
    )
    c_m3 = eval_cdf_collapse(
        sdict, lambda N: (o_m3.x * math.log10(N / Nref), o_m3.x * math.log10(N / Nref)), PRIMARY_SIZES
    )
    c_m4 = eval_cdf_collapse(sdict, lambda N: (0.0, 0.0), PRIMARY_SIZES, a_eff=1.0 - o_m4.x)

    models = {}
    if verbose:
        print("\n3c. Global collapse model selection on OUR N=[32..2048] (h <= 0.0316, jackknife SE weights):")
    for key, nm, par, val, res, kpar in [
        ("M0",    "M0: Pure MF Eq. (8) [xi=0]",            "fixed      ", 0.0,           r_m0,  0),
        ("M2_Ch", "M2_Ch: Charb Eq. (12) [xi=-2.5]",       "xi=-2.5000 ", -2.5,          r_m2f, 0),
        ("M2",    "M2: Charb Eq. (12) [free xi]",          f"xi={o_m2.x:+.4f}", float(o_m2.x), c_m2,  1),
        ("M3",    "M3: Paired power [B=C=N^p]",            f"p={o_m3.x:+.4f} ", float(o_m3.x), c_m3,  1),
        ("M1",    "M1: Matched bulk log [B=(lnN)^xi,C=1]", f"xi={o_m1.x:+.4f}", float(o_m1.x), c_m1,  1),
        ("M4",    "M4: Standard Eq. (8) [C=1, gamma_eff]", f"g={o_m4.x:.4f}  ", float(o_m4.x), c_m4,  1),
    ]:
        dof = res[1] - kpar
        bic = res[0] + kpar * math.log(max(res[1], 1))
        models[key] = {"param": val, "chi2": res[0], "dof": dof, "chi2_dof": res[0] / dof, "rms": res[2], "bic": bic}
        if verbose:
            print(f"  {nm:40s} | {par} | chi2/dof = {res[0]:8.1f}/{dof:3d} ({res[0]/dof:5.2f}) | rms={res[2]:.5f} | BIC={bic:8.1f}")

    # 3d. Rolling-window drift of Eq. (12) xi across N (h <= 0.1)
    rolling = []
    if verbose:
        print("\n3d. Rolling-window drift of Charbonneau Eq. (12) xi across N (h <= 0.1):")
    for i in range(len(PRIMARY_SIZES) - 2):
        ws = PRIMARY_SIZES[i : i + 3]
        Nmid = math.exp(float(np.mean(np.log(ws))))
        lnm = math.log(Nmid)
        rw2 = minimize_scalar(
            lambda xi: eval_cdf_collapse(
                sdict,
                lambda N: (xi * math.log10(math.log(N) / lnm), xi * math.log10(math.log(N) / lnm)),
                ws,
                h_cut=-1.0,
            )[0],
            bounds=(-5, 1),
            method="bounded",
        )
        rw4 = minimize_scalar(
            lambda g: eval_cdf_collapse(sdict, lambda N: (0.0, 0.0), ws, a_eff=1.0 - g, h_cut=-1.0)[0],
            bounds=(0.25, 0.48),
            method="bounded",
        )
        rolling.append({"window": ws, "mean_lnN": lnm, "xi_eq12": float(rw2.x), "ratio": float(rw2.x) / lnm, "gamma_m4": float(rw4.x)})
        if verbose:
            print(f"  {str(ws):18s} (<ln N>={lnm:.2f}): best xi_Eq12 = {rw2.x:+.3f} (xi/<ln N>={rw2.x/lnm:+.3f}) | best g_M4 = {rw4.x:.4f}")

    # 3e. Zero-shot OOS on Charbonneau Fig. 4(a) (all 5 Issue #12064 windows)
    ch2 = {int(k): np.array(v, dtype=float) for k, v in raw["charb"]["charb2d"].items()}
    N0 = 2048.0
    ln0 = math.log(N0)
    windows = [(0.5, 2.0), (0.0, 2.0), (0.5, 3.0), (0.0, 3.0), (-0.375, 2.0)]

    def eval_ch2(fn, lo, hi, a_eff=A_MF):
        ts = np.linspace(lo, hi, 61)
        sq = []
        for t in ts:
            ys = []
            for n in [256, 1024, 4096, 16384]:
                b, c = fn(n)
                lh = t - (math.log10(n) + b) / a_eff
                arr = ch2[n]
                ys.append(float(np.interp(lh, arr[:, 0], arr[:, 1])) + math.log10(n) + c)
            m = float(np.mean(ys))
            sq.extend((y - m) ** 2 for y in ys)
        return math.sqrt(float(np.mean(sq)))

    ch_rows = [
        ("M0_MF",     "M0: Pure MF Eq. (8) [xi=0]",             lambda n: (0.0, 0.0), A_MF),
        ("M2_Ch_IS",  "M2: Charb Eq. (12) [xi=-2.5 in-sample]", lambda n: (-2.5 * math.log10(math.log(n) / ln0), -2.5 * math.log10(math.log(n) / ln0)), A_MF),
        ("M3_12064",  "M3: #12064 power [p=-0.367 in-sample]",  lambda n: (-0.367 * math.log10(n / N0), -0.367 * math.log10(n / N0)), A_MF),
        ("M2_OOS",    "M2: Charb Eq. (12) [OOS xi from ours]",  lambda n: (o_m2.x * math.log10(math.log(n) / ln0), o_m2.x * math.log10(math.log(n) / ln0)), A_MF),
        ("M1_OOS",    "M1: Matched log [OOS xi from ours]",     lambda n: (o_m1.x * math.log10(math.log(n) / ln0), 0.0), A_MF),
        ("M4_OOS",    "M4: Eq. (8) g_eff [OOS g from ours]",    lambda n: (0.0, 0.0), 1.0 - o_m4.x),
    ]
    res_ch = {}
    if verbose:
        print("\n3e. Apples-to-apples Charbonneau Fig. 4(a) comparison (Issue #12064 5 windows, N0=2048):")
        print("  Model                                    | [0.5,2]  | [0,2]    | [0.5,3]  | [0,3]    | [-0.375,2]")
    for key, nm, fn, ae in ch_rows:
        vs = [eval_ch2(fn, lo, hi, ae) for lo, hi in windows]
        res_ch[key] = vs
        if verbose:
            print(f"  {nm:40s} | " + " | ".join(f"{v:.6f}" for v in vs))

    # 3f. Internal large-N extrapolation: Train N=[32..512], Test N=[1024, 2048]
    trN, teN = [32, 64, 128, 256, 512], [1024, 2048]
    Ntr = 128.0
    lntr = math.log(Ntr)

    def run_extrap(nm, mk, bounds, is_g=False):
        if bounds is None:
            fn = mk(None)
            ae = A_MF
            par = None
            pstr = "fixed"
        else:
            o = minimize_scalar(
                lambda p: eval_cdf_collapse(sdict, mk(p), trN, a_eff=(1.0 - p if is_g else A_MF))[0],
                bounds=bounds,
                method="bounded",
            )
            par = float(o.x)
            fn = mk(par)
            ae = (1.0 - par) if is_g else A_MF
            pstr = f"{par:+.4f}"
        c2_te = 0.0
        n_te = 0
        for t in t_grid:
            ytr, wtr = [], []
            for N in trN:
                b, c = fn(N)
                lh = t - (math.log10(N) + b) / ae
                if lh > -1.5:
                    continue
                lc, se = interp_dict(sdict, N, lh)
                if math.isnan(lc) or math.isnan(se) or se <= 0 or se > 0.15:
                    continue
                ytr.append(lc + math.log10(N) + c)
                wtr.append(1.0 / (se * se))
            if len(ytr) < 2:
                continue
            mu = float(np.sum(np.array(wtr) * np.array(ytr)) / np.sum(wtr))
            vtr = 1.0 / float(np.sum(wtr))
            for N in teN:
                b, c = fn(N)
                lh = t - (math.log10(N) + b) / ae
                if lh > -1.5:
                    continue
                lc, se = interp_dict(sdict, N, lh)
                if math.isnan(lc) or math.isnan(se) or se <= 0 or se > 0.15:
                    continue
                c2_te += ((lc + math.log10(N) + c) - mu) ** 2 / (se * se + vtr)
                n_te += 1
        if verbose:
            print(f"  {nm:36s} | par={pstr:8s} | TEST chi2/n = {c2_te:7.1f}/{n_te:3d} ({c2_te/n_te:5.2f})")
        return {"param": par, "chi2": c2_te, "n": n_te, "chi2_n": c2_te / n_te}

    if verbose:
        print("\n3f. Internal large-N extrapolation: Train N=[32..512], predict N=[1024, 2048] (h <= 0.0316):")
    extrap = {
        "M0": run_extrap("M0: Pure MF Eq. (8)", lambda _: (lambda N: (0, 0)), None),
        "M2": run_extrap("M2: Charb Eq. (12) [free xi]", lambda xi: (lambda N: (xi * math.log10(math.log(N) / lntr), xi * math.log10(math.log(N) / lntr))), (-5, 1)),
        "M3": run_extrap("M3: Paired power [B=C=N^p]", lambda p: (lambda N: (p * math.log10(N / Ntr), p * math.log10(N / Ntr))), (-0.7, 0.1)),
        "M1": run_extrap("M1: Matched log [B=(lnN)^xi, C=1]", lambda xi: (lambda N: (xi * math.log10(math.log(N) / lntr), 0.0)), (-3, 1)),
        "M4": run_extrap("M4: Eq. (8) gamma_eff [C=1]", lambda g: (lambda N: (0, 0)), (0.25, 0.48), is_g=True),
    }

    # 3g. 2D Ensemble universality controls & 3D control
    ctrl_res = {}
    if verbose:
        print("\n3g. 2D ensemble universality (N=64..512 h_5 scaling & M4 CDF collapse) & 3D control:")
    for ens in CTRL_ENSEMBLES:
        cd = cdict[ens]
        sl5, se5, _, c2_5 = wls_fit(
            np.log10(CTRL_SIZES),
            [cd[N]["mean_log10_h5"] for N in CTRL_SIZES],
            [cd[N]["se_log10_h5"] for N in CTRL_SIZES],
        )
        g5 = 1.0 + 1.0 / sl5
        sg5 = se5 / (sl5 * sl5)
        ndeg = sum(cd[N]["n_degenerate_h1"] for N in CTRL_SIZES)
        o_c4 = minimize_scalar(
            lambda g: eval_cdf_collapse(cd, lambda N: (0.0, 0.0), CTRL_SIZES, a_eff=1.0 - g)[0],
            bounds=(0.25, 0.48),
            method="bounded",
        )
        ctrl_res[ens] = {
            "n_ok": ctrl_ok[ens],
            "n_tot": ctrl_tot[ens],
            "per_N_ok": {N: cd[N]["n_ok"] for N in CTRL_SIZES},
            "per_N_tot": {N: cd[N]["n_tot"] for N in CTRL_SIZES},
            "h5_slope": sl5,
            "h5_se": se5,
            "gamma_h5": g5,
            "gamma_h5_se": sg5,
            "gamma_m4": float(o_c4.x),
            "n_degenerate_h1": ndeg,
            "per_N_deg": {N: cd[N]["n_degenerate_h1"] for N in CTRL_SIZES},
        }
        if verbose:
            print(
                f"  2D {ens:12s} (n_ok={ctrl_ok[ens]:4d}/{ctrl_tot[ens]:4d}): "
                f"h_5 slope={sl5:+.4f}+-{se5:.4f} => gamma_eff={g5:.4f}+-{sg5:.4f} | "
                f"M4_g={o_c4.x:.4f} | deg(h1<1e-10)={ndeg}"
            )

    ch3 = {int(k): np.array(v, dtype=float) for k, v in raw["charb"]["charb3d"].items()}

    def eval_ch3(a_eff=A_MF):
        ts = np.linspace(0.5, 2.0, 61)
        sq = []
        for t in ts:
            ys = []
            for n in [256, 1024, 4096, 16384]:
                lh = t - math.log10(n) / a_eff
                arr = ch3[n]
                ys.append(float(np.interp(lh, arr[:, 0], arr[:, 1])) + math.log10(n))
            m = float(np.mean(ys))
            sq.extend((y - m) ** 2 for y in ys)
        return math.sqrt(float(np.mean(sq)))

    r3_mf = eval_ch3(A_MF)
    o3 = minimize_scalar(lambda g: eval_ch3(1.0 - g), bounds=(0.25, 0.48), method="bounded")
    if verbose:
        print(
            f"  3D Charb Fig. 2(b) [0.5,2.0]: pure MF Eq.(8) rms = {r3_mf:.5f} dex "
            f"(vs 2D {res_ch['M0_MF'][0]:.5f} dex) | free gamma = {o3.x:.4f} (rms = {o3.fun:.5f} dex)"
        )

    # 3h. Derivation §4: Contact force distributions (theta_e & theta_l) and contact-opening IPR
    force_res = {}
    if verbose:
        print("\n3h. Microscopic contact-force CDF exponents (extended f_e in [-2.0,-0.5], localized f_l in [-4.0,-2.0], jackknife WLS):")
    for N in [256, 512, 1024, 2048]:
        s = sdict[N]
        lf = s["lf_edges"]
        # Extended forces: log10(f_e) in [-2.0, -0.5] (above N^{-1/(1+theta_e)} linear cutoff, below f~1 exp cutoff)
        m_e = (lf >= -2.0) & (lf <= -0.5) & np.isfinite(s["log10_cdf_fe"]) & np.isfinite(s["se_log10_fe"]) & (s["se_log10_fe"] > 0)
        sl_e, se_e, _, _ = wls_fit(lf[m_e], s["log10_cdf_fe"][m_e], s["se_log10_fe"][m_e])
        # Localized forces (buckler-adjacent): log10(f_l) in [-4.0, -2.0] (below O(1) antiparallel-contact shoulder)
        m_l = (lf >= -4.0) & (lf <= -2.0) & np.isfinite(s["log10_cdf_fl"]) & np.isfinite(s["se_log10_fl"]) & (s["se_log10_fl"] > 0)
        sl_l, se_l, _, _ = wls_fit(lf[m_l], s["log10_cdf_fl"][m_l], s["se_log10_fl"][m_l])
        force_res[N] = {
            "slope_fe": sl_e, "se_fe": se_e, "theta_e": sl_e - 1.0,
            "slope_fl": sl_l, "se_fl": se_l, "theta_l": sl_l - 1.0,
        }
        if verbose:
            print(
                f"  N={N:4d}: 1+theta_e = {sl_e:.4f} +- {se_e:.4f} (theta_e = {sl_e-1:.4f}, MF={THETA_E_MF:.4f}) | "
                f"1+theta_l = {sl_l:.4f} +- {se_l:.4f} (theta_l = {sl_l-1:.4f}, lit={THETA_L_LIT:.4f})"
            )

    ipr_res = {}
    lnN = np.log(PRIMARY_SIZES)
    ipr_ext_vals = [sdict[N]["ipr_ext_med"] for N in PRIMARY_SIZES]
    ipr_ext_ses = [sdict[N]["ipr_ext_se"] for N in PRIMARY_SIZES]
    ipr_all_vals = [sdict[N]["ipr_all_med"] for N in PRIMARY_SIZES]
    ipr_all_ses = [sdict[N]["ipr_all_se"] for N in PRIMARY_SIZES]
    sl_ipr_ext, se_ipr_ext, ic_ipr_ext, _ = wls_fit(lnN, ipr_ext_vals, ipr_ext_ses)
    sl_ipr_all, se_ipr_all, ic_ipr_all, _ = wls_fit(lnN, ipr_all_vals, ipr_all_ses)
    if verbose:
        print("\n3i. Exact contact-opening floppy-mode spatial structure (J w^(e) = e_e, N=32..2048):")
        print("     N | med(Ns*IPR)[ext] | med(Ns*IPR)[all] | med(|u|/u_rms)[ext] | med(|u_raw|)[ext]")
        for N in PRIMARY_SIZES:
            s = sdict[N]
            print(
                f"  {N:4d} | {s['ipr_ext_med']:6.3f} +- {s['ipr_ext_se']:.3f}  | "
                f"{s['ipr_all_med']:6.3f} +- {s['ipr_all_se']:.3f}  | "
                f"{s['medu_rms_ext']:7.4f} +- {s['medu_rms_ext_se']:.4f}   | "
                f"{s['medu_raw_ext']:7.4f} +- {s['medu_raw_ext_se']:.4f}"
            )
        print(
            f"  WLS vs ln(N): d[Ns*IPR_ext]/d(ln N) = {sl_ipr_ext:+.4f} +- {se_ipr_ext:.4f} ({sl_ipr_ext/se_ipr_ext:+.1f} sigma) | "
            f"d[Ns*IPR_all]/d(ln N) = {sl_ipr_all:+.4f} +- {se_ipr_all:.4f} ({sl_ipr_all/se_ipr_all:+.1f} sigma)"
        )

    ipr_res = {
        "per_N": {
            N: {
                "ipr_ext_med": sdict[N]["ipr_ext_med"], "ipr_ext_se": sdict[N]["ipr_ext_se"],
                "ipr_all_med": sdict[N]["ipr_all_med"], "ipr_all_se": sdict[N]["ipr_all_se"],
                "medu_rms_ext": sdict[N]["medu_rms_ext"], "medu_rms_ext_se": sdict[N]["medu_rms_ext_se"],
                "medu_raw_ext": sdict[N]["medu_raw_ext"], "medu_raw_ext_se": sdict[N]["medu_raw_ext_se"],
            }
            for N in PRIMARY_SIZES
        },
        "slope_lnN_ext": sl_ipr_ext, "se_lnN_ext": se_ipr_ext,
        "slope_lnN_all": sl_ipr_all, "se_lnN_all": se_ipr_all,
    }

    return {
        "counts": {
            "primary_ok": prim_ok, "primary_tot": prim_tot, "primary_particles": prim_particles,
            "ctrl_ok": ctrl_ok, "ctrl_tot": ctrl_tot,
            "grand_ok": grand_ok, "grand_tot": grand_tot,
        },
        "primary": sdict,
        "controls": cdict,
        "ev": ev_res,
        "split": {"diff": split_diff, "se": split_se, "z": z_split},
        "pdf": pdf_res,
        "models": models,
        "rolling": rolling,
        "charb2d_oos": res_ch,
        "extrap": extrap,
        "ctrl_res": ctrl_res,
        "charb3d": {"mf_rms": r3_mf, "free_gamma": float(o3.x), "free_rms": float(o3.fun)},
        "forces": force_res,
        "ipr": ipr_res,
        "charb_raw": raw["charb"],
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-dir", type=Path, default=Path(__file__).resolve().parent / "data")
    ap.add_argument("--no-hash-check", action="store_true")
    args = ap.parse_args()
    run_full_analysis(args.data_dir, verbose=True, check_hashes=not args.no_hash_check)


if __name__ == "__main__":
    main()
