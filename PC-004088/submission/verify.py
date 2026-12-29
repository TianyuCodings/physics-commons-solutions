#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-004088:
"Low-FPR Ensemble-Aggregation Laws for Structure-Based TCR-pMHC Prediction
 and Cross-Allele Identifiability Limits of Canonical Contact Potentials"

Uses ONLY Python 3 stdlib + numpy + scipy, strictly offline (<3 MB bundled data).
Reproduces every theorem check, empirical metric, bootstrap 95% CI, p-value,
LOTO cross-validation, seed-scaling curve, and diagnostic reported in SOLUTION.md.
Exits 0 iff all assertions pass.
"""

import csv
import gzip
import json
import os
import time
from collections import Counter, defaultdict
from itertools import combinations
from math import comb

import numpy as np
from scipy.optimize import minimize
from scipy.special import betainc
from scipy.stats import mannwhitneyu, norm, pearsonr, rankdata, wilcoxon

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")


# ==========================================================================
# Exact Metrics & Helpers
# ==========================================================================
def compute_metrics(y_true, scores, max_fpr=0.1):
    """Exact AUROC (midrank ties), McClish-standardized AUC@max_fpr (exact match
    to sklearn.metrics.roc_auc_score(max_fpr=0.1) / IMMREP25), and TPR@5%/10%."""
    y = np.asarray(y_true, dtype=int)
    s = np.asarray(scores, dtype=float)
    n1 = int(y.sum())
    n0 = len(y) - n1
    if n1 == 0 or n0 == 0:
        return dict(auroc=np.nan, auc01=np.nan, tpr05=np.nan, tpr10=np.nan)
    r = rankdata(s)
    auroc = (r[y == 1].sum() - n1 * (n1 + 1) / 2.0) / (n1 * n0)
    order = np.argsort(-s, kind="mergesort")
    ss = s[order]
    ys = y[order]
    distinct = np.where(np.diff(ss) != 0)[0]
    tidx = np.r_[distinct, len(ys) - 1]
    tps = np.cumsum(ys)[tidx]
    fps = (1 + tidx) - tps
    fpr = np.r_[0.0, fps / n0]
    tpr = np.r_[0.0, tps / n1]
    idx = np.searchsorted(fpr, max_fpr, side="right")
    fs, ts = fpr[:idx], tpr[:idx]
    if fs[-1] < max_fpr:
        f0, f1 = fpr[idx - 1], fpr[idx]
        t0, t1 = tpr[idx - 1], tpr[idx]
        fs = np.r_[fs, max_fpr]
        ts = np.r_[ts, t0 + (t1 - t0) * (max_fpr - f0) / (f1 - f0)]
    pauc = float(np.trapezoid(ts, fs))
    auc01 = 0.5 * (1.0 + (pauc - 0.5 * max_fpr ** 2) / (max_fpr - 0.5 * max_fpr ** 2))
    return dict(
        auroc=float(auroc),
        auc01=float(auc01),
        tpr05=float(np.interp(0.05, fpr, tpr)),
        tpr10=float(np.interp(0.10, fpr, tpr)),
    )


def compute_single_metric(y_true, scores, metric, max_fpr=0.1):
    """Exact bit-for-bit fast path for a single ROC metric (auroc or auc01)."""
    y = np.asarray(y_true, dtype=int)
    s = np.asarray(scores, dtype=float)
    n1 = int(y.sum())
    n0 = len(y) - n1
    if n1 == 0 or n0 == 0:
        return np.nan
    if metric == "auroc":
        r = rankdata(s)
        return float((r[y == 1].sum() - n1 * (n1 + 1) / 2.0) / (n1 * n0))
    order = np.argsort(-s, kind="mergesort")
    ss = s[order]
    ys = y[order]
    distinct = np.where(np.diff(ss) != 0)[0]
    tidx = np.r_[distinct, len(ys) - 1]
    tps = np.cumsum(ys)[tidx]
    fps = (1 + tidx) - tps
    fpr = np.r_[0.0, fps / n0]
    tpr = np.r_[0.0, tps / n1]
    if metric == "auc01":
        idx = np.searchsorted(fpr, max_fpr, side="right")
        fs, ts = fpr[:idx], tpr[:idx]
        if fs[-1] < max_fpr:
            f0, f1 = fpr[idx - 1], fpr[idx]
            t0, t1 = tpr[idx - 1], tpr[idx]
            fs = np.r_[fs, max_fpr]
            ts = np.r_[ts, t0 + (t1 - t0) * (max_fpr - f0) / (f1 - f0)]
        pauc = float(np.trapezoid(ts, fs))
        return float(0.5 * (1.0 + (pauc - 0.5 * max_fpr ** 2) / (max_fpr - 0.5 * max_fpr ** 2)))
    return compute_metrics(y, s, max_fpr=max_fpr)[metric]


def boltzmann_score(E, beta=1.0):
    """Negative Boltzmann free energy -F_beta = (1/beta) * log(mean(exp(-beta * E)))."""
    mn = E.min(axis=1, keepdims=True)
    return -mn.ravel() + (1.0 / beta) * np.log(np.mean(np.exp(-beta * (E - mn)), axis=1))


def lev_dist(a, b):
    if a == b:
        return 0
    la, lb = len(a), len(b)
    if abs(la - lb) >= 4:
        return abs(la - lb)
    prev = list(range(lb + 1))
    for i, ca in enumerate(a, 1):
        curr = [i] + [0] * lb
        for j, cb in enumerate(b, 1):
            curr[j] = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + (ca != cb))
        prev = curr
    return prev[lb]


def dcenter(M):
    return M - M.mean(axis=0, keepdims=True) - M.mean(axis=1, keepdims=True) + M.mean()


def fit_logreg_l2(Xtr, ytr, C=1.0, bounds=None, weights=None):
    mu = Xtr.mean(axis=0)
    sd = Xtr.std(axis=0)
    sd[sd < 1e-12] = 1.0
    Xs = (Xtr - mu) / sd
    d = Xs.shape[1]
    lam = 1.0 / C
    w_sample = np.ones(len(ytr), dtype=float) if weights is None else weights

    def f_and_g(theta):
        z = Xs @ theta[:d] + theta[d]
        ll = np.sum(w_sample * (np.logaddexp(0.0, z) - ytr * z))
        reg = 0.5 * lam * np.dot(theta[:d], theta[:d])
        p = 1.0 / (1.0 + np.exp(-np.clip(z, -40.0, 40.0)))
        diff = w_sample * (p - ytr)
        return ll + reg, np.r_[Xs.T @ diff + lam * theta[:d], np.sum(diff)]

    res = minimize(
        f_and_g,
        np.zeros(d + 1),
        jac=True,
        method="L-BFGS-B",
        bounds=(bounds + [(None, None)]) if bounds is not None else None,
        options={"maxiter": 500, "ftol": 1e-10},
    )
    return mu, sd, res.x[:d], res.x[d]


def fit_weighted_logreg_raw(X, y, w, lam=10.0):
    d = X.shape[1]

    def f_and_g(theta):
        z = X @ theta[:d] + theta[d]
        ll = np.sum(w * (np.logaddexp(0.0, z) - y * z))
        reg = 0.5 * lam * np.dot(theta[:d], theta[:d])
        p = 1.0 / (1.0 + np.exp(-np.clip(z, -40.0, 40.0)))
        diff = w * (p - y)
        return ll + reg, np.r_[X.T @ diff + lam * theta[:d], np.sum(diff)]

    res = minimize(f_and_g, np.zeros(d + 1), jac=True, method="L-BFGS-B", options={"maxiter": 500})
    return res.x[:d], res.x[d]


# ==========================================================================
# CHECK 0: Provenance & Strict Zero-Leakage Audit
# ==========================================================================
def verify_zero_leakage():
    print("=" * 74)
    print("CHECK 0: OFFLINE BUNDLE INTEGRITY & ZERO-LEAKAGE AUDIT")
    print("=" * 74)
    with open(os.path.join(DATA_DIR, "provenance_sha256.json")) as f:
        prov = json.load(f)
    assert len(prov) == 18, f"Expected 18 provenance entries, got {len(prov)}"

    with gzip.open(os.path.join(DATA_DIR, "immrep25_compact.tsv.gz"), "rt") as f:
        imm25 = list(csv.DictReader(f, delimiter="\t"))
    with gzip.open(os.path.join(DATA_DIR, "immrep23_compact.tsv.gz"), "rt") as f:
        imm23 = list(csv.DictReader(f, delimiter="\t"))
    with gzip.open(os.path.join(DATA_DIR, "vdjdb2026_clean_s1.tsv.gz"), "rt") as f:
        vdj_s1 = list(csv.DictReader(f, delimiter="\t"))
    with gzip.open(os.path.join(DATA_DIR, "vdjdb2026_clean_bg_peps.txt.gz"), "rt") as f:
        bg_peps = [line.strip() for line in f if line.strip()]

    assert len(imm25) == 10000
    assert len(imm23) == 3484
    assert len(vdj_s1) == 1884
    assert len(bg_peps) == 1848

    held_peps = {r["peptide"] for r in imm25} | {r["peptide"] for r in imm23}
    held_a = {r["cdr3a"] for r in imm25} | {r["cdr3a"] for r in imm23}
    held_b = {r["cdr3b"] for r in imm25} | {r["cdr3b"] for r in imm23}

    # Verify strict Lev >= 4 and zero CDR3a/b overlap
    min_lev_bg = min(lev_dist(p, hp) for p in bg_peps for hp in held_peps)
    vdj_peps = sorted({r["peptide"] for r in vdj_s1})
    min_lev_s1 = min(lev_dist(p, hp) for p in vdj_peps for hp in held_peps)
    ov_a = len({r["cdr3a"] for r in vdj_s1} & held_a)
    ov_b = len({r["cdr3b"] for r in vdj_s1} & held_b)
    assert min_lev_bg >= 4 and min_lev_s1 >= 4, f"Leakage detected: min_lev={min_lev_bg},{min_lev_s1}"
    assert ov_a == 0 and ov_b == 0, f"CDR3 overlap detected: {ov_a}, {ov_b}"
    print(f"  IMMREP25={len(imm25)}, IMMREP23={len(imm23)}, VDJdb-clean-s1={len(vdj_s1)} ({len(vdj_peps)} peps), BG-peps={len(bg_peps)}")
    print(f"  Zero-leakage verified: min Levenshtein(train/bg, test) = {min_lev_bg} >= 4, CDR3a/b overlap = {ov_a}/{ov_b}")
    return imm25, imm23, vdj_s1, bg_peps


# ==========================================================================
# CHECK 1: Theorem 1 (Hierarchical Contaminated-Seed Low-FPR Elasticity Law)
# ==========================================================================
def verify_theorem1():
    print("\n" + "=" * 74)
    print("CHECK 1: THEOREM 1 — HIERARCHICAL CONTAMINATED-SEED LOW-FPR ELASTICITY LAW")
    print("=" * 74)
    # 1a. Closed-form elasticity theorem: symmetric, empirical, AND counter-intuitive eps1 < eps0 regime!
    d = 1.25
    alpha = 0.10
    for tag, e1, e0 in [
        ("Symmetric eps1=eps0=0.16", 0.16, 0.16),
        ("Empirical-like eps1=0.16, eps0=0.14", 0.16, 0.14),
        ("Counter-intuitive eps1=0.12 < eps0=0.16", 0.12, 0.16),
    ]:
        tprs = []
        ratio = float(np.log(1.0 - e1) / np.log(1.0 - e0))
        print(f"  [{tag}, d={d}, alpha={alpha}, ln(1-e1)/ln(1-e0)={ratio:.4f}]")
        for S in [1, 2, 3, 4, 5]:
            u = alpha / ((1.0 - e0) ** S)
            assert u < 1.0
            z0 = norm.ppf(u)
            R_u = norm.cdf(z0 + d)
            R_prime = norm.pdf(z0 + d) / norm.pdf(z0)
            eta = float(u * R_prime / R_u)
            dln_dS = float(np.log(1.0 - e1) - eta * np.log(1.0 - e0))
            tpr_s = float(((1.0 - e1) ** S) * R_u)
            tprs.append(tpr_s)
            p_ev_mean = 1.0 - (1.0 - e1) ** S
            # Unified exact median eviction probability for BOTH odd and even S: I_e(ceil(S/2), floor(S/2)+1)
            k_min = (S + 1) // 2
            p_ev_med = float(betainc(k_min, S - k_min + 1, e1))
            p_ev_binom = sum(comb(S, j) * (e1 ** j) * ((1.0 - e1) ** (S - j)) for j in range(k_min, S + 1))
            assert abs(p_ev_med - p_ev_binom) < 1e-14
            assert 0.0 < eta < 1.0, f"ROC elasticity must be in (0,1), got {eta}"
            assert ratio > eta and dln_dS < 0.0, f"Expected sharp threshold ratio>{eta}, got dln_dS={dln_dS}"
            print(f"    S={S}: eta(u)={eta:.4f}, d ln(TPR)/dS={dln_dS:+.4f}, TPR_mean={tpr_s:.4f}, "
                  f"p_evict(mean)={p_ev_mean:.4f} vs p_evict(med)={p_ev_med:.4f}")
        # Strictly monotone decline of TPR_mean(alpha; S) in S
        assert all(tprs[i + 1] < tprs[i] for i in range(len(tprs) - 1))

    # 1a-ii. Exact negative-hallucination inequality: u_hall(S) < u_0(S) when h_0(S) < alpha < (1-e0_mis)^S
    e0_m_chk, e0_h_chk = 0.14, 0.015
    for S in [1, 2, 3, 4, 5]:
        q_s = (1.0 - e0_m_chk) ** S
        p_s = (1.0 - e0_m_chk - e0_h_chk) ** S
        h0_s = q_s - p_s
        if h0_s < alpha < q_s:
            assert (alpha - h0_s) / p_s < alpha / q_s

    # 1a-iii. Exact even-vs-odd median breakdown jump & Chernoff-Sanov bound for ALL eps in (0, 1/2)
    for eps_chk in [0.16, 0.35, 0.45]:
        for m in [1, 2, 3]:
            p_even = float(betainc(m, m + 1, eps_chk))
            p_odd = float(betainc(m + 1, m + 1, eps_chk))
            step_exact = comb(2 * m, m) * (eps_chk ** m) * ((1.0 - eps_chk) ** (m + 1))
            assert abs((p_even - p_odd) - step_exact) < 1e-14
            assert p_even <= (4.0 * eps_chk * (1.0 - eps_chk)) ** (2 * m / 2.0) + 1e-14
            assert p_odd <= (4.0 * eps_chk * (1.0 - eps_chk)) ** ((2 * m + 1) / 2.0) + 1e-14
    print(f"  Median even->odd jump verified (eps=0.16): S=2->3 drops {betainc(1,2,0.16):.4f}->{betainc(2,2,0.16):.4f} "
          f"(-{betainc(1,2,0.16)-betainc(2,2,0.16):.4f}, {betainc(1,2,0.16)/betainc(2,2,0.16):.1f}x); "
          f"S=4->5 drops {betainc(2,3,0.16):.4f}->{betainc(3,3,0.16):.4f} (Chernoff bound verified for eps up to 0.45)")

    # 1b. Exact Boltzmann bounded-influence identity check (BOTH zero-dispersion AND finite-dispersion delta!)
    S_chk, beta_chk = 5, 1.0
    for Delta in [10.0, 20.0, 50.0, 1000.0]:
        E_clean = np.array([[5.0, 5.0, 5.0, 5.0, 5.0]])
        E_1out = np.array([[5.0, 5.0, 5.0, 5.0, 5.0 + Delta]])
        E_1hall = np.array([[5.0, 5.0 + Delta, 5.0 + Delta, 5.0 + Delta, 5.0 + Delta]])
        shift_1out = float((-boltzmann_score(E_1out, beta_chk) + boltzmann_score(E_clean, beta_chk))[0])
        bound_1out = np.log(S_chk / (S_chk - 1)) / beta_chk
        barrier_1hall = float((-boltzmann_score(E_1hall, beta_chk) + boltzmann_score(E_clean, beta_chk))[0])
        bound_1hall = np.log(S_chk / 1.0) / beta_chk
        assert shift_1out <= bound_1out + 1e-12
        assert barrier_1hall >= bound_1hall - np.log(1.0 + (S_chk - 1) * np.exp(-beta_chk * Delta)) / beta_chk - 1e-12
        # General finite-dispersion docked seeds E_D in [theta - delta, theta + delta]
        delta = 0.4
        E_disp_clean = np.array([[5.0 - delta, 4.9, 5.1, 5.0 + delta, 5.0 - delta]])
        E_disp_D = E_disp_clean[:, :4]
        E_disp_out = np.array([[5.0 - delta, 4.9, 5.1, 5.0 + delta, 5.0 + Delta]])
        assert float((-boltzmann_score(E_disp_out, beta_chk) + boltzmann_score(E_disp_D, beta_chk))[0]) <= bound_1out + 1e-12
        assert float((-boltzmann_score(E_disp_out, beta_chk) + boltzmann_score(E_disp_clean, beta_chk))[0]) <= bound_1out + 2.0 * delta + 1e-12
    print(f"  Boltzmann bounded-influence verified (S=5, beta=1, Delta up to 1000A): 1-outlier shift <= ln(5/4)={np.log(5/4):.4f}A "
          f"(+2*delta for dispersed clean seeds); 1-hallucination barrier = ln(5)={np.log(5):.4f}A (vs 0 for Best-1)")

    # 1c. Two-sided finite-Delta hierarchical simulation (M=80,000 per class, fixed seed)
    mu1, tau_c, sig_d = 4.5, 2.0, 0.4
    mu0 = mu1 + d * tau_c
    mu_u, sig_u = 16.0, 2.0
    mu_h, sig_h = 3.5, 1.0
    e1_m, e0_m, e0_h = 0.16, 0.14, 0.06
    rng = np.random.default_rng(2026)
    M = 80000
    th1 = rng.normal(mu1, tau_c, M)
    th0 = rng.normal(mu0, tau_c, M)
    u1 = rng.random((M, 5))
    u0 = rng.random((M, 5))
    E1 = np.where(u1 < e1_m, rng.normal(mu_u, sig_u, (M, 5)), th1[:, None] + rng.normal(0, sig_d, (M, 5)))
    E0 = np.where(
        u0 < e0_m,
        rng.normal(mu_u, sig_u, (M, 5)),
        np.where(u0 < e0_m + e0_h, rng.normal(mu_h, sig_h, (M, 5)), th0[:, None] + rng.normal(0, sig_d, (M, 5))),
    )
    yt = np.r_[np.ones(M, int), np.zeros(M, int)]
    sim = {k: [] for k in ("best1", "mean", "med", "boltz")}
    print("  Two-sided hierarchical simulation (AUROC / AUC0.1):")
    for S in [1, 2, 3, 4, 5]:
        e1s, e0s = E1[:, :S], E0[:, :S]
        r_b1 = compute_metrics(yt, np.r_[-e1s.min(1), -e0s.min(1)])
        r_mn = compute_metrics(yt, np.r_[-e1s.mean(1), -e0s.mean(1)])
        r_md = compute_metrics(yt, np.r_[-np.median(e1s, 1), -np.median(e0s, 1)])
        r_bo = compute_metrics(yt, np.r_[boltzmann_score(e1s, 1.0), boltzmann_score(e0s, 1.0)])
        sim["best1"].append((r_b1["auroc"], r_b1["auc01"]))
        sim["mean"].append((r_mn["auroc"], r_mn["auc01"]))
        sim["med"].append((r_md["auroc"], r_md["auc01"]))
        sim["boltz"].append((r_bo["auroc"], r_bo["auc01"]))
        print(f"    S={S}: Best1[{r_b1['auroc']:.4f}/{r_b1['auc01']:.4f}] | Mean[{r_mn['auroc']:.4f}/{r_mn['auc01']:.4f}] | "
              f"Med[{r_md['auroc']:.4f}/{r_md['auc01']:.4f}] | Boltz[{r_bo['auroc']:.4f}/{r_bo['auc01']:.4f}]")
    # Assert key qualitative laws of Theorem 1:
    # (i) Mean AUROC rises from S=2->5 while Mean AUC0.1 falls from S=2->5
    assert sim["mean"][4][0] > sim["mean"][1][0] and sim["mean"][4][1] < sim["mean"][1][1]
    # (ii) Best-1 AUC0.1 declines from S=1->5
    assert sim["best1"][4][1] < sim["best1"][0][1]
    # (iii) Median and Boltzmann AUC0.1 strictly rise from S=1->5 and beat Mean & Best-1 at S=5
    assert sim["med"][4][1] > sim["med"][0][1] and sim["med"][4][1] > sim["mean"][4][1] + 0.03
    assert sim["boltz"][4][1] > sim["boltz"][0][1] and sim["boltz"][4][1] > sim["mean"][4][1] + 0.01


# ==========================================================================
# CHECK 2: AF3 30,100-Structure Ensemble Audit & Empirical Improvement over enFoldX
# ==========================================================================
def verify_af3_ensembles():
    print("\n" + "=" * 74)
    print("CHECK 2: AF3 ENSEMBLE AUDIT (30,100 CROSS-REACTIVITY + 1,100 10-SEED AUX)")
    print("=" * 74)
    d = np.load(os.path.join(DATA_DIR, "af3_crossreactivity_compact.npz"), allow_pickle=False)
    X_best = d["X_best"].astype(np.float64)
    X_mean = d["X_mean"].astype(np.float64)
    X_std1 = d["X_std1"].astype(np.float64)
    X_med = d["X_med"].astype(np.float64)
    X_iqr = d["X_iqr"].astype(np.float64)
    X_25 = d["X_25_key"].astype(np.float64)
    k25 = list(d["key_25_cols"])
    rankings = d["rankings"].astype(np.float64)
    y = d["y"].astype(int)
    tcrs = d["tcrs"]
    hlas = d["hlas"]
    mut_pos = d["mut_pos"]
    fcols = list(d["fcols"])
    dup_pairs = d["dup_pairs"]
    col_map = {c: i for i, c in enumerate(fcols)}
    k25_map = {c: i for i, c in enumerate(k25)}
    unique_tcrs = sorted(set(tcrs))
    N = len(y)
    assert N == 1204 and X_25.shape == (1204, 25, 10)

    # 2a. Forensic audit: exact duplicate std_plddt == max_plddt columns & pretrained enFoldX sign-inversions
    std_dups = [tuple(str(x) for x in p) for p in dup_pairs if "std_plddt" in p[1]]
    assert len(std_dups) == 4, f"Expected 4 duplicate std_plddt cols, got {std_dups}"
    dp_feats = list(d["dp_features"])
    dp_mu = d["dp_mean"]
    dp_sc = d["dp_scale"]
    dp_coef = d["dp_coef"]
    z_shifts = {}
    for ch in ("A", "B", "M", "P"):
        js, jm = col_map[f"std_plddt_{ch}"], col_map[f"max_plddt_{ch}"]
        for arr_k in ("X_mean", "X_std1", "X_med", "X_iqr", "X_best"):
            assert float(np.max(np.abs(d[arr_k][:, js] - d[arr_k][:, jm]))) == 0.0
        jdp = dp_feats.index(f"std_plddt_{ch}")
        z_shifts[ch] = float(np.mean((X_mean[:, js] - dp_mu[jdp]) / dp_sc[jdp]))
    assert z_shifts["P"] > 25.0 and z_shifts["B"] > 80.0
    c_3b = float(dp_coef[dp_feats.index("avg_pae_interaction_cdr3b_P")])
    c_3a = float(dp_coef[dp_feats.index("avg_pae_interaction_cdr3a_P")])
    c_ap = float(dp_coef[dp_feats.index("avg_pae_interaction_A_P")])
    c_mp = float(dp_coef[dp_feats.index("avg_pae_interaction_M_P")])
    assert c_3b > 2.0 and c_3a > 1.9, "Expected sign-inverted positive coefs on CDR3 PAEs!"
    print(f"  Forensic check 1 (CSV bug, max|diff|=0.0): 4 duplicate columns verified: {std_dups}")
    print(f"    DecoyPerm z-score distortion from bug: A={z_shifts['A']:+.1f}s, B={z_shifts['B']:+.1f}s, M={z_shifts['M']:+.1f}s, P={z_shifts['P']:+.1f}s")
    print(f"  Forensic check 2 (Multicollinearity sign-flip in enFoldX DecoyPerm.pkl): "
          f"coef(A_P)={c_ap:+.4f}, coef(M_P)={c_mp:+.4f}, coef(cdr3b_P)={c_3b:+.4f}, coef(cdr3a_P)={c_3a:+.4f}")

    # 2b. Within-complex ANOVA between-seed variance & asymmetric seed residuals
    pae_mp = X_25[:, :, k25_map["avg_pae_interaction_M_P"]]
    pae_3b = X_25[:, :, k25_map["avg_pae_interaction_cdr3b_P"]]
    pae_3a = X_25[:, :, k25_map["avg_pae_interaction_cdr3a_P"]]
    pae_bp = X_25[:, :, k25_map["avg_pae_interaction_B_P"]]
    pae_ap = X_25[:, :, k25_map["avg_pae_interaction_A_P"]]
    plddt_p = X_25[:, :, k25_map["avg_plddt_P"]]
    iptm_mp = X_25[:, :, k25_map["chain_pair_iptm_M_P"]]

    print("  Within-complex ANOVA between-seed variance share (5 seeds x 5 samples, N=1,204):")
    for fname, E in [("M_P", pae_mp), ("cdr3b_P", pae_3b), ("cdr3a_P", pae_3a), ("B_P", pae_bp), ("A_P", pae_ap)]:
        E55 = E.reshape(N, 5, 5)
        bv = E55.mean(axis=2).var(axis=1)
        tv = np.maximum(E.var(axis=1), 1e-12)
        frac = float(np.mean(bv / tv))
        print(f"    {fname:8s}: between-seed variance = {100*frac:5.1f}%")
        if fname != "M_P":
            assert 0.79 <= frac <= 0.86

    # Asymmetric seed-level residuals & empirical tau_c / sigma_d on CDR3b_P
    sm_3b = pae_3b.reshape(N, 5, 5).mean(axis=2)
    res_pos = (sm_3b[y == 1] - np.median(sm_3b[y == 1], axis=1, keepdims=True)).ravel()
    res_neg = (sm_3b[y == 0] - np.median(sm_3b[y == 0], axis=1, keepdims=True)).ravel()
    p_pos_r5 = float(np.mean(res_pos > 5.0))
    p_pos_l5 = float(np.mean(res_pos < -5.0))
    p_neg_l5 = float(np.mean(res_neg < -5.0))
    ratio_pos_tail = p_pos_r5 / p_pos_l5
    ratio_neg_hall = p_neg_l5 / p_pos_l5
    assert p_pos_r5 > 4.0 * p_pos_l5 and p_neg_l5 > 2.5 * p_pos_l5
    print(f"  Asymmetric seed residuals (CDR3b_P): Pos P(r>+5A)={100*p_pos_r5:.1f}% vs P(r<-5A)={100*p_pos_l5:.1f}% "
          f"(ratio={ratio_pos_tail:.1f}x); Neg P(r<-5A)={100*p_neg_l5:.1f}% (ratio vs Pos={ratio_neg_hall:.1f}x; "
          f"Q05={np.quantile(res_neg,0.05):.2f}A vs Pos Q05={np.quantile(res_pos,0.05):.2f}A)")
    tau_sig_ratios = {}
    for t in unique_tcrs:
        mt = tcrs == t
        sm_t = sm_3b[mt]
        med_t = np.median(sm_t, axis=1)
        tau_c_t = float(np.std(med_t))
        sig_d_t = float(1.4826 * np.median(np.abs(sm_t - med_t[:, None])))
        tau_sig_ratios[t] = tau_c_t / sig_d_t
    assert 7.0 < tau_sig_ratios["tcr6"] < 8.0 and 7.0 < tau_sig_ratios["tcr2"] < 8.0
    print(f"  Empirical tau_c/sigma_d (seed-median SD / pooled-MAD docked SD, CDR3b_P): "
          f"tcr2={tau_sig_ratios['tcr2']:.2f}, tcr6={tau_sig_ratios['tcr6']:.2f} "
          f"(range across 7 TCRs: {min(tau_sig_ratios.values()):.2f}-{max(tau_sig_ratios.values()):.2f})")

    # 2c. Pretrained enFoldX, LOTO CV (Mean+Std, Med+IQR, Phys7-NonNeg), and Zero-Shot aggregators
    dup_drop = {"max_pae_M", "max_pae_interaction_B_M", "min_pae_B", "min_pae_M", "min_pae_P",
                "std_plddt_A", "std_plddt_B", "std_plddt_M", "std_plddt_P"}
    clean_idx = [i for i, c in enumerate(fcols) if c not in dup_drop]

    def score_pretrained(tag, impute=True):
        feats = list(d[f"{tag}_features"])
        mu = d[f"{tag}_mean"]
        sc = d[f"{tag}_scale"]
        cf = d[f"{tag}_coef"]
        ic = float(d[f"{tag}_intercept"][0])
        X = np.zeros((N, len(feats)))
        broken = {"std_plddt_A", "std_plddt_B", "std_plddt_M", "std_plddt_P"}
        for j, fn in enumerate(feats):
            if impute and (fn in broken or (fn.endswith("_std") and fn[:-4] in broken)):
                X[:, j] = mu[j]
            elif fn.endswith("_std") and fn[:-4] in col_map:
                X[:, j] = X_std1[:, col_map[fn[:-4]]]
            else:
                X[:, j] = X_mean[:, col_map[fn]]
        return ((X - mu) / sc) @ cf + ic

    def run_loto(X_mat, C_grid=(1.0,), bounds=None, nested=False):
        oof = np.zeros(N)
        for t in unique_tcrs:
            tr = tcrs != t
            te = tcrs == t
            if nested:
                best_c, best_val = C_grid[0], -1.0
                inner = [u for u in unique_tcrs if u != t]
                for c in C_grid:
                    vals = []
                    for it in inner:
                        itr = tr & (tcrs != it)
                        ite = tr & (tcrs == it)
                        mu, sd, w, b = fit_logreg_l2(X_mat[itr], y[itr], C=c, bounds=bounds)
                        vals.append(compute_metrics(y[ite], ((X_mat[ite] - mu) / sd) @ w + b)["auroc"])
                    if np.mean(vals) > best_val:
                        best_val = np.mean(vals)
                        best_c = c
                C_use = best_c
            else:
                C_use = C_grid[0]
            mu, sd, w, b = fit_logreg_l2(X_mat[tr], y[tr], C=C_use, bounds=bounds)
            oof[te] = ((X_mat[te] - mu) / sd) @ w + b
        return oof

    X_ms = np.hstack([X_mean[:, clean_idx], X_std1[:, clean_idx]])
    X_mi = np.hstack([X_med[:, clean_idx], X_iqr[:, clean_idx]])
    X_phys_med = np.column_stack([
        -np.median(pae_mp, 1), -np.median(pae_3a, 1), -np.median(pae_3b, 1),
        np.median(plddt_p, 1), np.median(iptm_mp, 1), -np.median(pae_ap, 1), -np.median(pae_bp, 1),
    ])

    scores = {
        "Pretrained DecoyPerm (raw)": score_pretrained("dp", False),
        "Pretrained DecoyPerm (fixed)": score_pretrained("dp", True),
        "Pretrained Decoy (raw)": score_pretrained("dec", False),
        "Pretrained Decoy (fixed)": score_pretrained("dec", True),
        "LOTO enFoldX-194 Mean+Std (C=1)": run_loto(X_ms, (1.0,)),
        "LOTO enFoldX-194 Mean+Std (nested C)": run_loto(X_ms, (0.001, 0.01, 0.1, 1.0), nested=True),
        "LOTO Robust-194 Med+IQR (nested C)": run_loto(X_mi, (0.001, 0.01, 0.1, 1.0), nested=True),
        "LOTO Phys7-Med NonNeg (nested C)": run_loto(X_phys_med, (0.01, 0.1, 1.0), bounds=[(0.0, None)] * 7, nested=True),
        "ZS Best-1: -CDR3b_P": -X_best[:, col_map["avg_pae_interaction_cdr3b_P"]],
        "ZS Mean-25: -CDR3b_P": -pae_3b.mean(1),
        "ZS Median-25: -CDR3b_P": -np.median(pae_3b, 1),
        "ZS Boltz(1.0): CDR3b_P": boltzmann_score(pae_3b, 1.0),
        "ZS Mean-25: -(CDR3a_P+CDR3b_P)/2": -0.5 * (pae_3a.mean(1) + pae_3b.mean(1)),
        "ZS Median-25: -(CDR3a_P+CDR3b_P)/2": -0.5 * (np.median(pae_3a, 1) + np.median(pae_3b, 1)),
        "ZS Boltz(1.0): -(CDR3a_P+CDR3b_P)/2": 0.5 * (boltzmann_score(pae_3a, 1.0) + boltzmann_score(pae_3b, 1.0)),
        "ZS Mean-25: -(M_P+CDR3a+CDR3b)/3": -(pae_mp.mean(1) + pae_3a.mean(1) + pae_3b.mean(1)) / 3.0,
        "ZS Median-25: -(M_P+CDR3a+CDR3b)/3": -(np.median(pae_mp, 1) + np.median(pae_3a, 1) + np.median(pae_3b, 1)) / 3.0,
        "ZS Mean-25: +pLDDT_P": plddt_p.mean(1),
        "ZS Median-25: +pLDDT_P": np.median(plddt_p, 1),
    }

    mask_all = np.ones(N, dtype=bool)
    mask_face = np.isin(mut_pos, ["4", "5", "6", "7", "8"])
    mask_anc = np.isin(mut_pos, ["2", "9"])

    summary = {}
    print("\n  Cross-Reactivity Benchmark (Macro across 7 TCRs, N=1,204):")
    for name, sc in scores.items():
        ra, r01, rt05, fa, f01, ft05, anca = [], [], [], [], [], [], []
        for t in unique_tcrs:
            m = tcrs == t
            m1 = compute_metrics(y[m], sc[m])
            m2 = compute_metrics(y[m & mask_face], sc[m & mask_face])
            m3 = compute_metrics(y[m & mask_anc], sc[m & mask_anc])
            ra.append(m1["auroc"]); r01.append(m1["auc01"]); rt05.append(m1["tpr05"])
            fa.append(m2["auroc"]); f01.append(m2["auc01"]); ft05.append(m2["tpr05"])
            if not np.isnan(m3["auroc"]):
                anca.append(m3["auroc"])
        summary[name] = (np.mean(ra), np.mean(r01), np.mean(rt05), np.mean(fa), np.mean(f01), np.mean(ft05), np.mean(anca))
        print(f"    {name:38s} | ALL={np.mean(ra):.4f} (0.1={np.mean(r01):.4f}, t05={np.mean(rt05):.3f}) | "
              f"FACE={np.mean(fa):.4f} (0.1={np.mean(f01):.4f}, t05={np.mean(ft05):.3f}) | ANC={np.mean(anca):.4f}")

    # Assert headline improvements!
    assert summary["ZS Median-25: -(CDR3a_P+CDR3b_P)/2"][1] > summary["LOTO enFoldX-194 Mean+Std (C=1)"][1] + 0.06
    assert summary["ZS Median-25: -(CDR3a_P+CDR3b_P)/2"][4] > summary["LOTO enFoldX-194 Mean+Std (C=1)"][4] + 0.09
    assert summary["ZS Median-25: -(CDR3a_P+CDR3b_P)/2"][3] > summary["Pretrained DecoyPerm (fixed)"][3] + 0.07
    assert summary["ZS Median-25: -CDR3b_P"][1] > summary["ZS Mean-25: -CDR3b_P"][1] + 0.035
    tpr05_ratio = summary["ZS Median-25: -(CDR3a_P+CDR3b_P)/2"][5] / summary["LOTO enFoldX-194 Mean+Std (C=1)"][5]
    assert tpr05_ratio > 3.55
    print(f"    Headline P4-P8 TPR@5% ratio (ZS Median -(3a+3b)/2 vs LOTO C=1): {tpr05_ratio:.2f}x")

    # Sensitivity checks: stricter AUC0.05, Boltzmann beta in {0.5, 1.0, 2.0}, and 6 HLA-A*02 TCRs alone
    a02_tcrs = [t for t in unique_tcrs if t != "tcr7"]
    b05 = np.mean([compute_metrics(y[tcrs == t], boltzmann_score(pae_3b, 0.5)[tcrs == t])["auc01"] for t in unique_tcrs])
    b10 = summary["ZS Boltz(1.0): CDR3b_P"][1]
    b20 = np.mean([compute_metrics(y[tcrs == t], boltzmann_score(pae_3b, 2.0)[tcrs == t])["auc01"] for t in unique_tcrs])
    mn_005 = np.mean([compute_metrics(y[tcrs == t], scores["ZS Mean-25: -(CDR3a_P+CDR3b_P)/2"][tcrs == t], 0.05)["auc01"] for t in unique_tcrs])
    md_005 = np.mean([compute_metrics(y[tcrs == t], scores["ZS Median-25: -(CDR3a_P+CDR3b_P)/2"][tcrs == t], 0.05)["auc01"] for t in unique_tcrs])
    mn_6a02 = np.mean([compute_metrics(y[tcrs == t], scores["ZS Mean-25: -(CDR3a_P+CDR3b_P)/2"][tcrs == t])["auc01"] for t in a02_tcrs])
    md_6a02 = np.mean([compute_metrics(y[tcrs == t], scores["ZS Median-25: -(CDR3a_P+CDR3b_P)/2"][tcrs == t])["auc01"] for t in a02_tcrs])
    assert b05 > summary["ZS Mean-25: -CDR3b_P"][1] + 0.02 and b20 > summary["ZS Mean-25: -CDR3b_P"][1] + 0.03
    assert md_005 > mn_005 + 0.04 and md_6a02 > mn_6a02 + 0.045
    print(f"  Sensitivity checks: Boltz(beta=0.5/1.0/2.0) CDR3b_P AUC0.1 = {b05:.4f}/{b10:.4f}/{b20:.4f} (all >> Mean {summary['ZS Mean-25: -CDR3b_P'][1]:.4f}); "
          f"AUC0.05 -(3a+3b)/2 Med={md_005:.4f} vs Mean={mn_005:.4f}; 6 HLA-A*02 TCRs AUC0.1 Med={md_6a02:.4f} vs Mean={mn_6a02:.4f}")

    # 2d. Exact seed-scaling curve (all C(5, S) subsets of 5 seeds on CDR3b_P & (CDR3a+CDR3b)/2)
    print("\n  Exact Seed-Scaling Curve across all C(5, S) subsets of 5 AF3 seeds:")
    E3b_55 = pae_3b.reshape(N, 5, 5)
    E3ab_55 = 0.5 * (pae_3a + pae_3b).reshape(N, 5, 5)
    R_55 = rankings.reshape(N, 5, 5)
    for label, E55 in [("CDR3b_P", E3b_55), ("(CDR3a+CDR3b)/2", E3ab_55)]:
        print(f"    [{label}]")
        mean_all_auc, mean_all_01, mean_f_01, med_all_01, med_f_01, bol_all_01, b1_all_01 = [], [], [], [], [], [], []
        for S in [1, 2, 3, 4, 5]:
            acc = {k: [] for k in ("best1", "mean", "med", "boltz")}
            for comb in combinations(range(5), S):
                sub = E55[:, comb, :].reshape(N, S * 5)
                rsub = R_55[:, comb, :].reshape(N, S * 5)
                bk = np.argmax(rsub, axis=1)
                cands = {
                    "best1": -sub[np.arange(N), bk],
                    "mean": -sub.mean(axis=1),
                    "med": -np.median(sub, axis=1),
                    "boltz": boltzmann_score(sub, 1.0),
                }
                for k, sc in cands.items():
                    a1 = np.mean([compute_metrics(y[tcrs == t], sc[tcrs == t])["auroc"] for t in unique_tcrs])
                    a2 = np.mean([compute_metrics(y[tcrs == t], sc[tcrs == t])["auc01"] for t in unique_tcrs])
                    f2 = np.mean([compute_metrics(y[(tcrs == t) & mask_face], sc[(tcrs == t) & mask_face])["auc01"] for t in unique_tcrs])
                    acc[k].append((a1, a2, f2))
            v = {k: np.mean(acc[k], axis=0) for k in acc}
            mean_all_auc.append(v["mean"][0]); mean_all_01.append(v["mean"][1]); mean_f_01.append(v["mean"][2])
            med_all_01.append(v["med"][1]); med_f_01.append(v["med"][2])
            bol_all_01.append(v["boltz"][1]); b1_all_01.append(v["best1"][1])
            print(f"      S={S}: Best1[{v['best1'][0]:.4f}/{v['best1'][1]:.4f}/{v['best1'][2]:.4f}] | "
                  f"Mean[{v['mean'][0]:.4f}/{v['mean'][1]:.4f}/{v['mean'][2]:.4f}] | "
                  f"Med[{v['med'][0]:.4f}/{v['med'][1]:.4f}/{v['med'][2]:.4f}] | "
                  f"Boltz[{v['boltz'][0]:.4f}/{v['boltz'][1]:.4f}/{v['boltz'][2]:.4f}]")
        # Assert exact empirical divergence predicted by Theorem 1!
        assert mean_all_auc[4] > mean_all_auc[0], "Mean full AUROC must rise S=1->5"
        assert mean_all_01[4] < mean_all_01[0] and mean_f_01[4] < mean_f_01[0] - 0.025, "Mean low-FPR AUC0.1 must fall S=1->5"
        assert med_all_01[4] > med_all_01[0] + 0.02 and med_f_01[4] > med_f_01[0] + 0.02, "Median low-FPR AUC0.1 must rise S=1->5"
        assert bol_all_01[4] > bol_all_01[0] + 0.015, "Boltzmann low-FPR AUC0.1 must rise S=1->5"
        # Assert odd-S step jump at S=2->3 for Median!
        assert med_all_01[2] - med_all_01[1] > 0.015

    # 2e. Stratified Paired Bootstrap 95% CIs & Two-Sided p-values (B=2000)
    print("\n  Stratified Paired Bootstrap Tests (B=2000, two-sided, within each TCR x class):")
    rng = np.random.default_rng(2026)
    B = 2000

    def paired_boot(sc_a, sc_b, mask, metric):
        tcr_idx = []
        for t in unique_tcrs:
            m = (tcrs == t) & mask
            tcr_idx.append((np.where(m & (y == 1))[0], np.where(m & (y == 0))[0]))
        pa = np.mean([compute_single_metric(y[np.r_[i1, i0]], sc_a[np.r_[i1, i0]], metric) for i1, i0 in tcr_idx])
        pb = np.mean([compute_single_metric(y[np.r_[i1, i0]], sc_b[np.r_[i1, i0]], metric) for i1, i0 in tcr_idx])
        diffs = np.empty(B)
        for b in range(B):
            da, db = 0.0, 0.0
            for i1, i0 in tcr_idx:
                idx = np.r_[rng.choice(i1, len(i1), True), rng.choice(i0, len(i0), True)]
                yt = y[idx]
                da += compute_single_metric(yt, sc_a[idx], metric)
                db += compute_single_metric(yt, sc_b[idx], metric)
            diffs[b] = (da - db) / len(tcr_idx)
        lo, hi = np.quantile(diffs, [0.025, 0.975])
        p = 2.0 * min(np.mean(diffs <= 0.0), np.mean(diffs >= 0.0))
        return pa, pb, pa - pb, float(lo), float(hi), float(p)

    boot_pairs = [
        ("ZS Median-25: -CDR3b_P", "ZS Mean-25: -CDR3b_P", mask_all, "auc01", "ALL AUC0.1", 0.005),
        ("ZS Median-25: -CDR3b_P", "ZS Mean-25: -CDR3b_P", mask_face, "auc01", "FACE AUC0.1", 0.005),
        ("ZS Median-25: -(CDR3a_P+CDR3b_P)/2", "ZS Mean-25: -(CDR3a_P+CDR3b_P)/2", mask_all, "auc01", "ALL AUC0.1", 0.005),
        ("ZS Median-25: -(CDR3a_P+CDR3b_P)/2", "ZS Mean-25: -(CDR3a_P+CDR3b_P)/2", mask_face, "auc01", "FACE AUC0.1", 0.005),
        ("ZS Median-25: -(CDR3a_P+CDR3b_P)/2", "LOTO enFoldX-194 Mean+Std (C=1)", mask_all, "auc01", "ALL AUC0.1", 0.005),
        ("ZS Median-25: -(CDR3a_P+CDR3b_P)/2", "LOTO enFoldX-194 Mean+Std (C=1)", mask_face, "auroc", "FACE AUROC", 0.005),
        ("ZS Median-25: -(CDR3a_P+CDR3b_P)/2", "LOTO enFoldX-194 Mean+Std (C=1)", mask_face, "auc01", "FACE AUC0.1", 0.005),
        ("ZS Median-25: -(CDR3a_P+CDR3b_P)/2", "Pretrained DecoyPerm (fixed)", mask_face, "auroc", "FACE AUROC", 0.005),
        ("ZS Median-25: -(CDR3a_P+CDR3b_P)/2", "Pretrained DecoyPerm (fixed)", mask_face, "auc01", "FACE AUC0.1", 0.02),
        ("ZS Median-25: -(M_P+CDR3a+CDR3b)/3", "LOTO enFoldX-194 Mean+Std (nested C)", mask_all, "auc01", "ALL AUC0.1", 0.005),
        ("ZS Median-25: -(M_P+CDR3a+CDR3b)/3", "LOTO enFoldX-194 Mean+Std (nested C)", mask_face, "auc01", "FACE AUC0.1", 0.005),
        ("LOTO Phys7-Med NonNeg (nested C)", "LOTO enFoldX-194 Mean+Std (nested C)", mask_all, "auc01", "ALL AUC0.1", 0.025),
        ("ZS Median-25: -(CDR3a_P+CDR3b_P)/2", "Pretrained DecoyPerm (fixed)", mask_all, "auc01", "ALL AUC0.1", 0.005),
    ]
    for a, b, msk, met, tag, p_max in boot_pairs:
        pa, pb, diff, lo, hi, p = paired_boot(scores[a], scores[b], msk, met)
        print(f"    {tag:11s} | {a:34s} ({pa:.4f}) vs {b:36s} ({pb:.4f}) | diff={diff:+.4f} [{lo:+.4f}, {hi:+.4f}] p={p:.4g}")
        assert diff > 0.0 and lo > 0.0 and p <= p_max, f"Failed significance check: {a} vs {b} p={p}"

    # Per-TCR outlier diagnostics & Median-vs-Mean AUC0.1 gain on CDR3b_P
    print("  Per-TCR right-tail contamination & Median-vs-Mean AUC0.1 gain (CDR3b_P):")
    for t in unique_tcrs:
        mt = tcrs == t
        sm_t = sm_3b[mt]
        rng5_p = float(np.mean((sm_t[y[mt] == 1].max(1) - sm_t[y[mt] == 1].min(1)) > 5.0))
        exc_p = float(np.mean(pae_3b[mt & (y == 1)].mean(1) - np.median(pae_3b[mt & (y == 1)], 1)))
        exc_n = float(np.mean(pae_3b[mt & (y == 0)].mean(1) - np.median(pae_3b[mt & (y == 0)], 1)))
        rm = compute_metrics(y[mt], -pae_3b[mt].mean(1))
        rd = compute_metrics(y[mt], -np.median(pae_3b[mt], 1))
        print(f"    {t} ({hlas[mt][0]}): range>5A(pos)={100*rng5_p:4.1f}%, mean-med(pos/neg)={exc_p:+.2f}/{exc_n:+.2f}A | "
              f"AUROC {rm['auroc']:.4f}->{rd['auroc']:.4f} ({rd['auroc']-rm['auroc']:+.4f}) | "
              f"AUC0.1 {rm['auc01']:.4f}->{rd['auc01']:.4f} ({rd['auc01']-rm['auc01']:+.4f})")

    # 2f. All-7-TCR Positional-Baseline Audit & HLA-B*27:05 (tcr7) Simpson's Paradox
    a02_r_mp, a02_r_pl = [], []
    for t in unique_tcrs:
        mt = tcrs == t
        sc_mpt = -np.median(pae_mp[mt], 1)
        sc_plt = np.median(plddt_p[mt], 1)
        prs, pms_mp, pms_pl = [], [], []
        for p in ["1", "2", "3", "4", "5", "6", "7", "8", "9"]:
            mp = mut_pos[mt] == p
            prs.append(y[mt][mp].mean())
            pms_mp.append(sc_mpt[mp].mean())
            pms_pl.append(sc_plt[mp].mean())
        r_m = float(pearsonr(prs, pms_mp)[0])
        r_p = float(pearsonr(prs, pms_pl)[0])
        if t != "tcr7":
            a02_r_mp.append(r_m)
            a02_r_pl.append(r_p)
    assert min(a02_r_mp) > 0.15 and min(a02_r_pl) > 0.09, "All 6 HLA-A*02 TCRs should have positive pos-rate correlation"

    m7 = tcrs == "tcr7"
    sc_mp7 = -np.median(pae_mp[m7], 1)
    sc_pl7 = np.median(plddt_p[m7], 1)
    pool_mp7 = compute_metrics(y[m7], sc_mp7)["auroc"]
    pool_pl7 = compute_metrics(y[m7], sc_pl7)["auroc"]
    sc_mp7_c, sc_pl7_c = sc_mp7.copy(), sc_pl7.copy()
    for p in sorted(set(mut_pos[m7])):
        mp = mut_pos[m7] == p
        sc_mp7_c[mp] = sc_mp7[mp] - np.median(sc_mp7[mp])
        sc_pl7_c[mp] = sc_pl7[mp] - np.median(sc_pl7[mp])
    cent_mp7 = compute_metrics(y[m7], sc_mp7_c)["auroc"]
    cent_pl7 = compute_metrics(y[m7], sc_pl7_c)["auroc"]
    wp_mp7, wp_pl7, pos_rates, pos_means, pos_means_pl = [], [], [], [], []
    for p in ["1", "2", "3", "4", "5", "6", "7", "8", "9"]:
        mp = mut_pos[m7] == p
        pos_rates.append(y[m7][mp].mean())
        pos_means.append(sc_mp7[mp].mean())
        pos_means_pl.append(sc_pl7[mp].mean())
        if 0 < y[m7][mp].sum() < mp.sum():
            wp_mp7.append(compute_metrics(y[m7][mp], sc_mp7[mp])["auroc"])
            wp_pl7.append(compute_metrics(y[m7][mp], sc_pl7[mp])["auroc"])
    r_pos7 = float(pearsonr(pos_rates, pos_means)[0])
    r_pos7_pl = float(pearsonr(pos_rates, pos_means_pl)[0])
    assert np.mean(wp_mp7) > 0.78 and pool_mp7 < 0.55 and r_pos7 < -0.55 and r_pos7_pl < -0.60
    assert cent_mp7 > pool_mp7 + 0.13 and cent_pl7 > pool_pl7 + 0.13
    print(f"\n  Positional-Baseline Audit: all 6 HLA-A*02 TCRs positive r(M_P)=[{min(a02_r_mp):+.3f}, {max(a02_r_mp):+.3f}] "
          f"(pLDDT_P=[{min(a02_r_pl):+.3f}, {max(a02_r_pl):+.3f}])")
    print(f"  HLA-B*27:05 (tcr7) Simpson's Paradox verified: M_P within-pos AUROC={np.mean(wp_mp7):.4f} "
          f"(pLDDT_P={np.mean(wp_pl7):.4f}) vs pooled={pool_mp7:.4f} ({pool_pl7:.4f}); "
          f"pos-rate r={r_pos7:+.3f} (pLDDT_P r={r_pos7_pl:+.3f}); unsupervised pos-centering lifts pooled to {cent_mp7:.4f} ({cent_pl7:.4f})")

    # 2g. Independent 10-seed AF3 auxiliary datasets (MEL5/8 900 structs, M5K 50, TCR1 150)
    aux = np.load(os.path.join(DATA_DIR, "af3_aux_10seed.npz"), allow_pickle=False)
    mel_y = aux["mel_y"].astype(int)
    mel_enf = aux["mel_enf"]
    mel_arr = aux["mel_arr"].astype(np.float64)
    mel_cols = list(aux["mel_cols"])
    e3b_m = mel_arr[:, :, mel_cols.index("avg_pae_interaction_cdr3b_P")]
    e3a_m = mel_arr[:, :, mel_cols.index("avg_pae_interaction_cdr3a_P")]
    emp_m = mel_arr[:, :, mel_cols.index("avg_pae_interaction_M_P")]
    erk_m = mel_arr[:, :, mel_cols.index("af3_ranking")]
    epl_m = mel_arr[:, :, mel_cols.index("avg_plddt_P")]

    r_enf = compute_metrics(mel_y, mel_enf)
    r_b1m = compute_metrics(mel_y, -e3b_m[np.arange(len(mel_y)), np.argmax(erk_m, 1)])
    r_mdm = compute_metrics(mel_y, -np.median(e3b_m, 1))
    r_plm = compute_metrics(mel_y, np.median(epl_m, 1))
    bv_mel3b = float(np.mean(e3b_m.reshape(18, 10, 5).mean(2).var(1) / np.maximum(e3b_m.var(1), 1e-12)))
    bv_mel3a = float(np.mean(e3a_m.reshape(18, 10, 5).mean(2).var(1) / np.maximum(e3a_m.var(1), 1e-12)))
    assert r_mdm["auc01"] > r_enf["auc01"] and r_mdm["auc01"] > r_b1m["auc01"] + 0.15
    assert 0.74 <= bv_mel3b <= 0.75 and 0.77 <= bv_mel3a <= 0.78

    m5k = aux["m5k_arr"].astype(np.float64)
    m5k_cols = list(aux["m5k_cols"])
    m5k_3b = m5k[:, :, m5k_cols.index("avg_pae_interaction_cdr3b_P")]
    m5k_am = m5k[:, :, m5k_cols.index("avg_pae_interaction_A_M")]
    m5k_bv = float(m5k_3b.mean(1).var() / m5k_3b.var())
    m5k_bv_am = float(m5k_am.mean(1).var() / m5k_am.var())
    m5k_shift = float(np.median(m5k_3b) - m5k_3b.mean())
    assert 0.98 <= m5k_bv <= 0.995 and 0.985 <= m5k_bv_am <= 0.995 and m5k_shift > 5.5
    t1_arr = aux["t1_arr"].astype(np.float64)
    t1_names = list(aux["t1_names"])
    t1_meds = {nm: float(np.median(t1_arr[i])) for i, nm in enumerate(t1_names)}
    t1_bvs = [float(t1_arr[i].mean(1).var() / t1_arr[i].var()) for i in range(len(t1_names))]
    assert t1_meds["V3L"] < t1_meds["V3"] < t1_meds["V3E"]
    print(f"  10-seed MEL5/8 (18x50=900 structs): between-seed var(CDR3b_P/CDR3a_P)={100*bv_mel3b:.1f}%/{100*bv_mel3a:.1f}% | "
          f"AUC0.1 (AUROC): enFoldX={r_enf['auc01']:.4f} ({r_enf['auroc']:.4f}), Best-1={r_b1m['auc01']:.4f} ({r_b1m['auroc']:.4f}), "
          f"ZS Med-50(-CDR3b_P)={r_mdm['auc01']:.4f} ({r_mdm['auroc']:.4f}), ZS Med-50(pLDDT_P)={r_plm['auc01']:.4f} ({r_plm['auroc']:.4f})")
    print(f"  10-seed M5K non-cognate (50 structs): between-seed var(CDR3b_P..A_M)={100*m5k_bv:.1f}%-{100*m5k_bv_am:.1f}% | "
          f"mean={m5k_3b.mean():.2f}A vs median={np.median(m5k_3b):.2f}A (left-tail hallucination shift={m5k_shift:+.2f}A)")
    print(f"  10-seed TCR1 examples (3x50=150 structs): between-seed var={100*min(t1_bvs):.1f}%-{100*max(t1_bvs):.1f}% | "
          f"median CDR3b_P: V3L(cog)={t1_meds['V3L']:.2f}A < V3(WT)={t1_meds['V3']:.2f}A < V3E(non)={t1_meds['V3E']:.2f}A")


# ==========================================================================
# CHECK 3: Sequence / Contact-Matrix Cross-Allele Audit (TACO + PDB 316 + IMMREP25/23 + VDJdb)
# ==========================================================================
def verify_sequence_and_contact(imm25, imm23, vdj_s1, bg_peps):
    print("\n" + "=" * 74)
    print("CHECK 3: TACO CROSS-ALLELE COLLAPSE, PDB-316 FALSIFICATION & VDJdb BOTTLENECK")
    print("=" * 74)
    with open(os.path.join(DATA_DIR, "taco_model.json")) as f:
        taco = json.load(f)
    ALPH = taco["alphabet"]
    AA_I = {a: i for i, a in enumerate(ALPH)}

    pot = np.load(os.path.join(DATA_DIR, "potentials_and_pdb.npz"), allow_pickle=False)
    M_MJ = pot["M_MJ"]
    M_BT = pot["M_BT"]
    M_TCRen = pot["M_TCRen"]
    M_TCRen2 = pot["M_TCRen2"]
    pdb_cats = list(pot["pdb_cats"])
    pdb_counts = pot["pdb_counts"]

    # 3a. PDB 316 crystal structure contact distribution
    tot_contacts = int(pdb_counts.sum())
    n_pdbs = pdb_counts.shape[0]
    assert n_pdbs == 316 and tot_contacts == 11419
    per_pdb_tot = pdb_counts.sum(axis=1, keepdims=True)
    cat_stats = {}
    for j, cat in enumerate(pdb_cats):
        pooled_pct = 100.0 * pdb_counts[:, j].sum() / tot_contacts
        mean_pct = 100.0 * float(np.mean(pdb_counts[:, j] / per_pdb_tot[:, 0]))
        pres_pct = 100.0 * float(np.mean(pdb_counts[:, j] > 0))
        cat_stats[cat] = (int(pdb_counts[:, j].sum()), pooled_pct, mean_pct, pres_pct)
    cdr3_mean = cat_stats["TRA_CDR3"][2] + cat_stats["TRB_CDR3"][2]
    assert abs(cdr3_mean - 67.89) < 0.1
    assert cat_stats["TRB_CDR2"][1] < 3.1 and cat_stats["TRA_CDR2"][1] < 1.0
    print(f"  PDB 316 crystals ({tot_contacts} TCR-peptide contacts): "
          f"CDR3a+b={cdr3_mean:.2f}% per-PDB ({cat_stats['TRA_CDR3'][1]+cat_stats['TRB_CDR3'][1]:.2f}% pooled) | "
          f"CDR2b={cat_stats['TRB_CDR2'][2]:.2f}% per-PDB ({cat_stats['TRB_CDR2'][1]:.2f}% pooled, absent in {100-cat_stats['TRB_CDR2'][3]:.1f}%) | "
          f"CDR2a={cat_stats['TRA_CDR2'][2]:.2f}% per-PDB ({cat_stats['TRA_CDR2'][1]:.2f}% pooled, absent in {100-cat_stats['TRA_CDR2'][3]:.1f}%)")

    # Physical scales in TACO alphabet
    CHARGE = {a: 0.0 for a in ALPH}; CHARGE["D"] = -1.0; CHARGE["E"] = -1.0; CHARGE["K"] = 1.0; CHARGE["R"] = 1.0
    KD = {"A":1.8,"C":2.5,"D":-3.5,"E":-3.5,"F":2.8,"G":-0.4,"H":-3.2,"I":4.5,"K":-3.9,
          "L":3.8,"M":1.9,"N":-3.5,"P":-1.6,"Q":-3.5,"R":-4.5,"S":-0.8,"T":-0.7,"V":4.2,"W":-0.9,"Y":-1.3}
    VOL = {"A":88.6,"C":108.5,"D":111.1,"E":138.4,"F":189.9,"G":60.1,"H":153.2,"I":166.7,"K":168.6,
           "L":166.7,"M":162.9,"N":114.1,"P":112.7,"Q":143.8,"R":173.4,"S":89.0,"T":116.1,"V":140.0,"W":227.8,"Y":193.6}
    AROM = {a: (1.0 if a in "FWY" else 0.0) for a in ALPH}
    HBOND = {a: (1.0 if a in "DEHKNQRSTWY" else 0.0) for a in ALPH}
    zvec = lambda d_: (np.array([d_[a] for a in ALPH]) - np.mean([d_[a] for a in ALPH])) / np.std([d_[a] for a in ALPH])
    q_v = np.array([CHARGE[a] for a in ALPH])
    M_COUL = -np.outer(q_v, q_v)
    M_HYDRO = np.outer(zvec(KD), zvec(KD))
    M_STER = -np.outer(zvec(VOL), zvec(VOL))
    M_AROM = np.outer(zvec(AROM), zvec(AROM))
    M_HB = np.outer(zvec(HBOND), zvec(HBOND))

    # 3b. TACO 5-surface SVD & symmetry audit
    taco_surf = {su["name"]: (np.array(su["M"], float), np.array(su["w9"], float), su["loops"]) for su in taco["surfaces"]}
    print("  TACO 5-surface matrix audit:")
    for sn in ["cdr1a", "cdr2a", "cdr1b", "cdr2b", "cdr3"]:
        M = taco_surf[sn][0]
        _, sv, _ = np.linalg.svd(M)
        sv2 = sv ** 2 / np.sum(sv ** 2)
        sym = float(np.corrcoef(M.ravel(), M.T.ravel())[0, 1])
        rc = float(np.corrcoef(dcenter(M).ravel(), dcenter(M_COUL).ravel())[0, 1])
        rmj = float(np.corrcoef(dcenter(M).ravel(), dcenter(M_MJ).ravel())[0, 1])
        print(f"    {sn:6s}: sym={sym:+.3f} | top3_var={100*sv2[:3].sum():5.1f}% ({100*sv2[0]:.1f}/{100*sv2[1]:.1f}/{100*sv2[2]:.1f}%) | "
              f"r_dc(Coul={rc:+.3f}, MJ={rmj:+.3f})")
        if sn == "cdr3":
            assert sv2[:3].sum() > 0.90 and rc > 0.65 and rmj > 0.38
        else:
            assert sym < 0.25 and rmj < 0.20

    # Exact TACO encoder
    def taco_w(w9, Lp):
        if Lp == 9:
            return w9
        x9 = (np.arange(1, 10) - 0.5) / 9.0
        return np.interp((np.arange(1, Lp + 1) - 0.5) / Lp, x9, w9)

    def encode_loop_tensor(seqs, geo, Lp, kappa=1.0):
        n = len(seqs)
        Lmax = max((len(s) for s in seqs), default=1)
        I = np.full((n, Lmax), -1, dtype=np.int16)
        L = np.array([len(s) for s in seqs], dtype=float)
        for r, s in enumerate(seqs):
            for j, ch in enumerate(s):
                I[r, j] = AA_I.get(ch, -1)
        i = np.arange(1, Lmax + 1, dtype=float)[None, :]
        j = np.arange(1, Lp + 1, dtype=float)[None, None, :]
        Lb = np.maximum(L[:, None], 1.0)
        ctr = (Lb + 1.0) / 2.0
        u = np.exp(-kappa * (i - ctr) ** 2 / Lb) * (i <= L[:, None])
        s = (geo["centre"] + geo["slope"] * (i - ctr)) * (Lp / 9.0)
        C = u[:, :, None] * np.exp(-((s[:, :, None] - j) ** 2) / (2.0 * geo["sigma"] ** 2))
        T = np.zeros((n, Lp, 20), dtype=float)
        for l in range(Lmax):
            col = I[:, l]
            for a in range(20):
                m = col == a
                if m.any():
                    T[m, :, a] += C[m, l, :]
        return T

    # 3c. IMMREP25 Cross-Allele Collapse & Zero-Parameter Physical Potentials
    loop_T25 = {ln: encode_loop_tensor([r[ln] for r in imm25], geo, 9) for ln, geo in taco["loops"].items()}
    P25 = np.zeros((len(imm25), 9, 20), dtype=float)
    for k, r in enumerate(imm25):
        for p, ch in enumerate(r["peptide"]):
            P25[k, p, AA_I[ch]] = 1.0
    S_cdr3_25 = loop_T25["cdr3a"] + loop_T25["cdr3b"]
    w_cdr3 = taco_surf["cdr3"][1]

    # Clean inductive background peptide matrix (1,848 zero-leakage 9-mers!)
    P_bg = np.zeros((len(bg_peps), 9, 20), dtype=float)
    for k, pep in enumerate(bg_peps):
        for p, ch in enumerate(pep):
            P_bg[k, p, AA_I[ch]] = 1.0
    Pbg_flat = P_bg.reshape(len(bg_peps), -1)

    def score_25_surfs(snames):
        tot = np.zeros(len(imm25), dtype=float)
        for sn in snames:
            M, w9, loops = taco_surf[sn]
            S = sum(loop_T25[c] for c in loops)
            tot += np.einsum("npa,ab,npb,p->n", S, M, P25, w9)
        return tot

    def score_25_cdr3(M, ind_z=False):
        SM = np.einsum("npa,ab,p->npb", S_cdr3_25, M, w_cdr3)
        raw = np.einsum("npb,npb->n", SM, P25)
        if not ind_z:
            return raw
        bg_sc = SM.reshape(len(imm25), -1) @ Pbg_flat.T
        return (raw - bg_sc.mean(axis=1)) / np.maximum(bg_sc.std(axis=1), 1e-8)

    y25 = np.array([int(r["label"]) for r in imm25])
    p25 = np.array([r["peptide"] for r in imm25])
    hla25 = {r["peptide"]: r["hla"] for r in imm25}
    a02_peps = sorted(p for p, h in hla25.items() if "A*02" in h)
    b40_peps = sorted(p for p, h in hla25.items() if "B*40" in h)
    assert len(a02_peps) == 10 and len(b40_peps) == 10

    # IMMREP25 design & cross-allele background controls: 100% 9-mers, zero cross-allele TCR overlap, opposite P2 anchors
    assert all(len(r["peptide"]) == 9 for r in imm25)
    a02_tcrs = {(r["cdr3a"], r["cdr3b"]) for r in imm25 if "A*02" in r["hla"]}
    b40_tcrs = {(r["cdr3a"], r["cdr3b"]) for r in imm25 if "B*40" in r["hla"]}
    assert len(a02_tcrs) == 500 and len(b40_tcrs) == 500 and len(a02_tcrs & b40_tcrs) == 0
    assert all(p[1] == "E" for p in b40_peps) and all(p[1] != "E" for p in a02_peps)
    p2_bg_hyd = sum(p[1] in "LMVI" for p in bg_peps) / len(bg_peps)
    p2_bg_glu = sum(p[1] == "E" for p in bg_peps) / len(bg_peps)
    print(f"  IMMREP25 background control: 100% 9-mers, 500+500 disjoint TCRs (cross-allele overlap=0), "
          f"P2=Glu in 10/10 B*40 vs 0/10 A*02; VDJdb-BG P2={100*p2_bg_hyd:.1f}% L/M/V/I vs {100*p2_bg_glu:.1f}% E")

    U3, sv3, Vt3 = np.linalg.svd(taco_surf["cdr3"][0])
    M_c3_r1 = (U3[:, :1] * sv3[:1]) @ Vt3[:1, :]

    print("\n  IMMREP25 Cross-Allele Audit (10 HLA-A*02:01 vs 10 unseen HLA-B*40:01 viral 9-mers; all p-values two-sided):")
    sc_taco_full = score_25_surfs(["cdr1a", "cdr2a", "cdr1b", "cdr2b", "cdr3"])
    imm25_res = {}
    for name, sc in [
        ("TACO Full (5 surfaces, 2019p)", sc_taco_full),
        ("TACO CDR1+2 only (1600p)", score_25_surfs(["cdr1a", "cdr2a", "cdr1b", "cdr2b"])),
        ("TACO cdr2b only (400p)", score_25_surfs(["cdr2b"])),
        ("TACO CDR3 only (400p)", score_25_surfs(["cdr3"])),
        ("TACO CDR3 Rank-1 SVD", score_25_cdr3(M_c3_r1, False)),
        ("ZS Coulomb (-q_i q_j) [raw, 0p]", score_25_cdr3(M_COUL, False)),
        ("ZS MJ1996 [raw, 0p]", score_25_cdr3(M_MJ, False)),
        ("ZS MJ1996 [indZ clean-VDJdb, 0p]", score_25_cdr3(M_MJ, True)),
        ("ZS BT1999 [raw, 0p]", score_25_cdr3(M_BT, False)),
        ("ZS BT1999 [indZ clean-VDJdb, 0p]", score_25_cdr3(M_BT, True)),
    ]:
        ra02 = [compute_metrics(y25[p25 == p], sc[p25 == p]) for p in a02_peps]
        rb40 = [compute_metrics(y25[p25 == p], sc[p25 == p]) for p in b40_peps]
        a02_a = np.array([x["auroc"] for x in ra02]); b40_a = np.array([x["auroc"] for x in rb40])
        a02_01 = np.array([x["auc01"] for x in ra02]); b40_01 = np.array([x["auc01"] for x in rb40])
        _, p_mw = mannwhitneyu(a02_a, b40_a, alternative="two-sided")
        _, p_w02 = wilcoxon(a02_a - 0.5, alternative="two-sided")
        _, p_w40 = wilcoxon(b40_a - 0.5, alternative="two-sided")
        imm25_res[name] = (a02_a.mean(), b40_a.mean(), a02_01.mean(), b40_01.mean(), p_mw, p_w02, p_w40)
        print(f"    {name:34s} | ALL20={0.5*(a02_a.mean()+b40_a.mean()):.4f} (0.1={0.5*(a02_01.mean()+b40_01.mean()):.4f}) | "
              f"A*02={a02_a.mean():.4f} (p={p_w02:.4f}, 0.1={a02_01.mean():.4f}) | "
              f"B*40={b40_a.mean():.4f} (p={p_w40:.4f}, 0.1={b40_01.mean():.4f}) | drop={b40_a.mean()-a02_a.mean():+.4f} (MW p={p_mw:.4f})")

    # Assert cross-allele collapse of TACO & CDR2b, zero-shot Coulomb beating TACO on B*40, and inductive Z rescuing MJ1996!
    assert imm25_res["TACO Full (5 surfaces, 2019p)"][0] > 0.67 and imm25_res["TACO Full (5 surfaces, 2019p)"][1] < 0.53
    assert imm25_res["TACO Full (5 surfaces, 2019p)"][4] < 0.005
    assert imm25_res["TACO cdr2b only (400p)"][0] > 0.61 and abs(imm25_res["TACO cdr2b only (400p)"][1] - 0.5) < 0.01
    assert imm25_res["TACO cdr2b only (400p)"][4] < 0.01
    assert imm25_res["ZS Coulomb (-q_i q_j) [raw, 0p]"][1] > imm25_res["TACO Full (5 surfaces, 2019p)"][1]
    assert imm25_res["ZS MJ1996 [indZ clean-VDJdb, 0p]"][0] - imm25_res["ZS MJ1996 [raw, 0p]"][0] > 0.035

    # 3d. IMMREP25 Private Leaderboard (exact 18p) AF3 Cross-Allele Symmetry vs TACO Full on same 18p
    with open(os.path.join(DATA_DIR, "immrep25_scored_leaderboard.csv")) as f:
        lb = list(csv.DictReader(f))
    a02_cols = [c for c in lb[0].keys() if c.startswith("A*02:01+")]
    b40_cols = [c for c in lb[0].keys() if c.startswith("B*40:01+")]
    top1 = lb[0]
    af3_a02 = np.array([float(top1[c]) for c in a02_cols])
    af3_b40 = np.array([float(top1[c]) for c in b40_cols])
    af3_all18 = float(np.r_[af3_a02, af3_b40].mean())
    _, p_af3 = mannwhitneyu(af3_a02, af3_b40, alternative="two-sided")
    assert abs(af3_b40.mean() - af3_a02.mean()) < 0.005 and p_af3 > 0.2
    priv_a02 = [c.split("+")[1] for c in a02_cols]
    priv_b40 = [c.split("+")[1] for c in b40_cols]
    taco_p18_a = np.array([compute_metrics(y25[p25 == p], sc_taco_full[p25 == p])["auroc"] for p in priv_a02])
    taco_p18_b = np.array([compute_metrics(y25[p25 == p], sc_taco_full[p25 == p])["auroc"] for p in priv_b40])
    _, p_taco18 = mannwhitneyu(taco_p18_a, taco_p18_b, alternative="two-sided")
    assert taco_p18_b.mean() - taco_p18_a.mean() < -0.15 and p_taco18 < 0.002
    print(f"  IMMREP25 #1 AF3 ({top1['model']}, 18p={af3_all18:.4f}) symmetry: A*02(8p)={af3_a02.mean():.4f} vs B*40(10p)={af3_b40.mean():.4f} "
          f"(diff={af3_b40.mean()-af3_a02.mean():+.4f}, two-sided MW p={p_af3:.3f})")
    print(f"  Apples-to-apples TACO Full on same 18 private epitopes: A*02(8p)={taco_p18_a.mean():.4f} vs B*40(10p)={taco_p18_b.mean():.4f} "
          f"(drop={taco_p18_b.mean()-taco_p18_a.mean():+.4f}, two-sided MW p={p_taco18:.4f})")

    # 3e. IMMREP23 Cross-HLA Artifact Audit
    tcr_true_hla = {(r["cdr3a"], r["cdr3b"]): r["hla"] for r in imm23 if int(r["label"]) == 1}
    y23 = np.array([int(r["label"]) for r in imm23])
    mhc23 = np.array([r["hla"] for r in imm23])
    thla23 = np.array([tcr_true_hla.get((r["cdr3a"], r["cdr3b"]), "UNK") for r in imm23])
    frac_cross = float(np.mean(thla23[y23 == 0] != mhc23[y23 == 0]))
    assert frac_cross > 0.85

    def score_varlen(rows_list, surf_map):
        by_lp = defaultdict(list)
        for i, r in enumerate(rows_list):
            by_lp[len(r["peptide"])].append(i)
        out = np.zeros(len(rows_list), dtype=float)
        for Lp, idxs in by_lp.items():
            sub = [rows_list[i] for i in idxs]
            lt = {ln: encode_loop_tensor([r[ln] for r in sub], geo, Lp) for ln, geo in taco["loops"].items()}
            P = np.zeros((len(sub), Lp, 20), dtype=float)
            for k, r in enumerate(sub):
                for pos, ch in enumerate(r["peptide"]):
                    if ch in AA_I:
                        P[k, pos, AA_I[ch]] = 1.0
            tot = np.zeros(len(sub), dtype=float)
            for sn, M_use in surf_map.items():
                _, w9, loops = taco_surf[sn]
                w = taco_w(w9, Lp)
                S = sum(lt[c] for c in loops)
                tot += np.einsum("npa,ab,npb,p->n", S, M_use, P, w)
            out[idxs] = tot
        return out

    sc23_c12 = score_varlen(imm23, {k: taco_surf[k][0] for k in ["cdr1a", "cdr2a", "cdr1b", "cdr2b"]})
    sc23_coul = score_varlen(imm23, {"cdr3": M_COUL})
    p23 = np.array([r["peptide"] for r in imm23])
    peps23_a01 = sorted({r["peptide"] for r in imm23 if "A*01" in r["hla"]})
    a01_c12_cross = float(np.mean([compute_metrics(y23[p23 == p], sc23_c12[p23 == p])["auroc"] for p in peps23_a01]))
    all23_coul = float(np.mean([compute_metrics(y23[p23 == p], sc23_coul[p23 == p])["auroc"] for p in sorted(set(p23))]))
    assert a01_c12_cross > 0.62 and all23_coul > 0.56
    print(f"  IMMREP23 audit: {100*frac_cross:.1f}% mismatched-HLA negatives; TACO CDR1+2 A*01 cross-HLA={a01_c12_cross:.4f}; "
          f"ZS Coulomb ALL20={all23_coul:.4f}")

    # 3f. Clean Zero-Leakage VDJdb-2026 (score>=1) Open-Data Sample-Complexity Bottleneck
    rng = np.random.default_rng(42)
    uniq_t = sorted({(r["cdr3a"], r["cdr3b"]) for r in vdj_s1})
    t_map = {t: i for i, t in enumerate(uniq_t)}
    S_tr = encode_loop_tensor([t[0] for t in uniq_t], taco["loops"]["cdr3a"], 9) + \
           encode_loop_tensor([t[1] for t in uniq_t], taco["loops"]["cdr3b"], 9)
    pep_cnt = Counter(r["peptide"] for r in vdj_s1)
    by_hla_peps = defaultdict(set)
    for r in vdj_s1:
        by_hla_peps[r["hla"]].add(r["peptide"])
    all_tr_peps = sorted(pep_cnt.keys())
    pep_oh = {}
    for pep in all_tr_peps:
        oh = np.zeros((9, 20), dtype=float)
        for pos, ch in enumerate(pep):
            oh[pos, AA_I[ch]] = 1.0
        pep_oh[pep] = oh

    tr_ti, tr_p, tr_y, tr_w = [], [], [], []
    for r in vdj_s1:
        ti = t_map[(r["cdr3a"], r["cdr3b"])]
        p, h = r["peptide"], r["hla"]
        wt = 1.0 / (pep_cnt[p] ** 0.75)
        tr_ti.append(ti); tr_p.append(p); tr_y.append(1.0); tr_w.append(wt)
        pool = [q for q in sorted(by_hla_peps[h]) if q != p]
        if len(pool) < 4:
            pool = [q for q in all_tr_peps if q != p]
        for np_ in rng.choice(pool, size=4, replace=False):
            tr_ti.append(ti); tr_p.append(str(np_)); tr_y.append(0.0); tr_w.append(wt / 4.0)
    tr_ti = np.array(tr_ti); tr_y = np.array(tr_y); tr_w = np.array(tr_w); tr_w /= tr_w.mean()
    X400 = np.zeros((len(tr_y), 20, 20), dtype=float)
    by_p = defaultdict(list)
    for i, p in enumerate(tr_p):
        by_p[p].append(i)
    for p, idxs in by_p.items():
        idxs = np.array(idxs)
        X400[idxs] = np.einsum("mpa,pb,p->mab", S_tr[tr_ti[idxs]], pep_oh[p], w_cdr3)
    B_list = [dcenter(M) / np.linalg.norm(dcenter(M)) for M in (M_COUL, M_HYDRO, M_STER, M_AROM, M_HB, M_MJ, M_BT, M_TCRen, M_TCRen2)]
    B_stack = np.stack(B_list, axis=0)
    X9 = np.einsum("nab,kab->nk", X400, B_stack)

    th9, _ = fit_weighted_logreg_raw(X9, tr_y, tr_w, lam=10.0)
    M9 = np.tensordot(th9, B_stack, axes=1)
    th400, _ = fit_weighted_logreg_raw(X400.reshape(len(tr_y), 400), tr_y, tr_w, lam=10.0)
    M400 = th400.reshape(20, 20)

    def eval_all20_full(M):
        sc = score_25_cdr3(M, False)
        r02 = [compute_metrics(y25[p25 == p], sc[p25 == p]) for p in a02_peps]
        r40 = [compute_metrics(y25[p25 == p], sc[p25 == p]) for p in b40_peps]
        a02_a = np.array([x["auroc"] for x in r02]); b40_a = np.array([x["auroc"] for x in r40])
        a02_01 = np.array([x["auc01"] for x in r02]); b40_01 = np.array([x["auc01"] for x in r40])
        _, pmw = mannwhitneyu(a02_a, b40_a, alternative="two-sided")
        _, pw02 = wilcoxon(a02_a - 0.5, alternative="two-sided")
        _, pw40 = wilcoxon(b40_a - 0.5, alternative="two-sided")
        return (0.5 * (a02_a.mean() + b40_a.mean()), 0.5 * (a02_01.mean() + b40_01.mean()),
                a02_a.mean(), a02_01.mean(), pw02, b40_a.mean(), b40_01.mean(), pw40, pmw)

    v9 = eval_all20_full(M9)
    v400 = eval_all20_full(M400)
    vcoul = eval_all20_full(M_COUL)
    assert vcoul[0] > v400[0] and vcoul[0] > v9[0] and vcoul[1] > v400[1] and vcoul[1] > v9[1]
    print(f"  Clean VDJdb-2026 (s>=1, n=1,884) transfer to IMMREP25 (all p-values two-sided):")
    print(f"    Phys9   | ALL20={v9[0]:.4f} (0.1={v9[1]:.4f}) | A*02={v9[2]:.4f} (p={v9[4]:.4f}, 0.1={v9[3]:.4f}) | "
          f"B*40={v9[5]:.4f} (p={v9[7]:.4f}, 0.1={v9[6]:.4f}) | drop={v9[5]-v9[2]:+.4f} (MW p={v9[8]:.4f})")
    print(f"    Full400 | ALL20={v400[0]:.4f} (0.1={v400[1]:.4f}) | A*02={v400[2]:.4f} (p={v400[4]:.4f}, 0.1={v400[3]:.4f}) | "
          f"B*40={v400[5]:.4f} (p={v400[7]:.4f}, 0.1={v400[6]:.4f}) | drop={v400[5]-v400[2]:+.4f} (MW p={v400[8]:.4f})")

    # 3g. Additive sequence-potential ceiling across 8 experimental mutational scan datasets (9,911 rows)
    with gzip.open(os.path.join(DATA_DIR, "mutational_scan_datasets.csv.gz"), "rt") as f:
        ms_rows = list(csv.DictReader(f))
    assert len(ms_rows) == 9911
    ms_clean = [
        {"cdr3a": r["TRA_CDR3"], "cdr3b": r["TRB_CDR3"], "peptide": r["peptide"],
         "dataset": r["dataset"], "tcr": r["TCR_name"],
         "y": 1 if r["label"].lower() in ("true", "1") else 0}
        for r in ms_rows
    ]
    # Score CDR3-only additive potentials across all 8 datasets (macro across datasets, matching enFoldX Fig 4c)
    def eval_mut8(M):
        by_lp = defaultdict(list)
        for i, r in enumerate(ms_clean):
            by_lp[len(r["peptide"])].append(i)
        sc = np.zeros(len(ms_clean), dtype=float)
        for Lp, idxs in by_lp.items():
            sub = [ms_clean[i] for i in idxs]
            S = encode_loop_tensor([r["cdr3a"] for r in sub], taco["loops"]["cdr3a"], Lp) + \
                encode_loop_tensor([r["cdr3b"] for r in sub], taco["loops"]["cdr3b"], Lp)
            P = np.zeros((len(sub), Lp, 20), dtype=float)
            for k, r in enumerate(sub):
                for pos, ch in enumerate(r["peptide"]):
                    if ch in AA_I:
                        P[k, pos, AA_I[ch]] = 1.0
            sc[idxs] = np.einsum("npa,ab,npb,p->n", S, M, P, taco_w(w_cdr3, Lp))
        ds_aucs = []
        ds_arr = np.array([r["dataset"] for r in ms_clean])
        y_arr = np.array([r["y"] for r in ms_clean])
        for ds in sorted(set(ds_arr)):
            m = ds_arr == ds
            ds_aucs.append(compute_metrics(y_arr[m], sc[m])["auroc"])
        return float(np.mean(ds_aucs)), len(ds_aucs)

    m_taco3, nds = eval_mut8(taco_surf["cdr3"][0])
    m_mj_dc, _ = eval_mut8(dcenter(M_MJ))
    m_bt_dc, _ = eval_mut8(dcenter(M_BT))
    m_coul, _ = eval_mut8(M_COUL)
    assert nds == 8 and max(m_taco3, m_mj_dc, m_bt_dc, m_coul) < 0.56
    print(f"  8 Mutational Scan Datasets (n={len(ms_clean)}): additive CDR3 macro-AUROC: "
          f"TACO_CDR3={m_taco3:.4f}, MJ1996(dc)={m_mj_dc:.4f}, BT1999(dc)={m_bt_dc:.4f}, Coulomb={m_coul:.4f} (vs AF3 ensembles ~0.71-0.73)")


def main():
    t0 = time.time()
    imm25, imm23, vdj_s1, bg_peps = verify_zero_leakage()
    verify_theorem1()
    verify_af3_ensembles()
    verify_sequence_and_contact(imm25, imm23, vdj_s1, bg_peps)
    elapsed = time.time() - t0
    print("\n" + "=" * 74)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.1f}s.")
    print("=" * 74)


if __name__ == "__main__":
    main()
