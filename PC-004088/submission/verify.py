#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-004088 (Revision addressing issue #12882):
"Conditional Low-FPR Ensemble-Aggregation Analysis for Structure-Based TCR-pMHC
 Prediction and Cross-Allele Identifiability Limits of Canonical Contact Potentials"

Uses ONLY Python 3 stdlib + numpy + scipy, strictly offline (<3 MB bundled data).
Sets OPENBLAS_NUM_THREADS=1 before importing numpy.
Reproduces every conditional theorem check, empirical macro and per-TCR metric,
candidate search-space audit (F11 / F242 / F824), strict LOTO nested zero-parameter
selection, B=10,000 simultaneous stratified paired bootstrap (Hall-Wilson null-centered
raw, Westfall-Young variance-standardized max-|T| & max-|Delta| FWER-adjusted,
paired-contrast AllAgg-Mean FWER, and Bonferroni p-values), cluster-level (n=7)
Wilcoxon/sign tests, 10-seed MEL5/MEL8 out-of-sample evaluation, and sequence/contact
cross-allele diagnostics reported in SOLUTION.md.
Exits 0 iff all assertions pass.
"""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import csv
import gzip
import json
import time
from collections import Counter, defaultdict
from itertools import combinations
from math import comb

import numpy as np
from scipy.optimize import minimize
from scipy.special import betainc
from scipy.stats import binomtest, mannwhitneyu, norm, pearsonr, rankdata, wilcoxon

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")


# ==========================================================================
# Exact Metrics & Fast Tie-Aware Weighted-ROC Bootstrap Engine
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
    """Exact single-metric path for verification against vectorized engine."""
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


class WeightedROCEngine:
    """Bit-for-bit exact, tie-aware batched AUROC & McClish AUC@max_fpr
    for arbitrary non-negative bootstrap multiplicity weights W_batch (K, n)
    on fixed score matrix S_sub (n, M)."""

    def __init__(self, y_sub, S_sub, max_fpr=0.1):
        self.y = np.asarray(y_sub, dtype=np.int32)
        self.ny = 1 - self.y
        self.n, self.M = S_sub.shape
        self.n1 = float(self.y.sum())
        self.n0 = float(self.n - self.n1)
        self.max_fpr = float(max_fpr)
        self.c_fp = self.max_fpr * self.n0
        order = np.argsort(-S_sub, axis=0, kind="mergesort")
        ss = S_sub[order, np.arange(self.M)[None, :]]
        ys = self.y[order]
        # A score tie only affects ROC area if a tied block contains BOTH y=1 and y=0
        cross_tie = np.zeros(self.M, dtype=bool)
        self.tied_groups = []
        for j in range(self.M):
            sj = ss[:, j]
            if not np.any(np.diff(sj) == 0.0):
                continue
            breaks = np.r_[0, np.where(np.diff(sj) != 0.0)[0] + 1, self.n]
            yj = ys[:, j]
            has_x = False
            for g in range(len(breaks) - 1):
                blk = yj[breaks[g]:breaks[g + 1]]
                if len(blk) > 1 and (0 < blk.sum() < len(blk)):
                    has_x = True
                    break
            if has_x:
                cross_tie[j] = True
                oj = np.ascontiguousarray(order[:, j])
                tidx = np.ascontiguousarray(breaks[1:] - 1)
                self.tied_groups.append((j, oj, tidx))
        self.nt_cols = np.where(~cross_tie)[0]
        self.t_cols = np.where(cross_tie)[0]
        self.order_nt_T = np.ascontiguousarray(order[:, self.nt_cols].T)

    def eval_batch(self, W_batch, need_auroc=True):
        """Return (auroc_mat, auc01_mat) each shape (K, M) for weights W_batch (K, n).
        Uses exact int16 cumsums when n <= 30000 to minimize memory bandwidth with zero rounding."""
        K = W_batch.shape[0]
        W_i16 = W_batch.astype(np.int16, copy=False)
        y_i16 = self.y.astype(np.int16)
        ny_i16 = self.ny.astype(np.int16)
        WP = W_i16 * y_i16[None, :]
        WN = W_i16 * ny_i16[None, :]
        auroc = np.empty((K, self.M), dtype=np.float64) if need_auroc else None
        auc01 = np.empty((K, self.M), dtype=np.float64)
        inv_n0n1 = 1.0 / (self.n0 * self.n1)
        a = self.max_fpr
        half_a2 = 0.5 * a * a
        denom_mc = a - half_a2
        # Integer cutoff floor and fractional remainder: exact for integer fp_end!
        c_fp_int = int(np.floor(self.c_fp))
        c_fp_frac = self.c_fp - c_fp_int

        if len(self.nt_cols) > 0:
            step = 16
            for s in range(0, K, step):
                e = min(K, s + step)
                wp = WP[s:e][:, self.order_nt_T]
                wn = WN[s:e][:, self.order_nt_T]
                tp_end = np.cumsum(wp, axis=2, dtype=np.int16)
                fp_end = np.cumsum(wn, axis=2, dtype=np.int16)
                if need_auroc:
                    auroc[s:e, self.nt_cols] = np.sum(wn.astype(np.int32) * tp_end, axis=2, dtype=np.float64) * inv_n0n1
                fp_start = fp_end - wn
                # Exact clipped step width inside [0, c_fp]:
                # full integer steps inside [0, c_fp_int] + fractional straddle at c_fp_int
                if c_fp_frac == 0.0:
                    w_clip = np.maximum(np.minimum(fp_end, c_fp_int) - fp_start, 0)
                    pauc = np.sum(w_clip.astype(np.int32) * tp_end, axis=2, dtype=np.float64) * inv_n0n1
                else:
                    w_clip = np.clip(np.minimum(fp_end, self.c_fp) - fp_start, 0.0, None)
                    pauc = np.sum(w_clip * tp_end, axis=2) * inv_n0n1
                auc01[s:e, self.nt_cols] = 0.5 * (1.0 + (pauc - half_a2) / denom_mc)

        if self.tied_groups:
            for j, oj, tidx in self.tied_groups:
                tp1 = np.cumsum(WP[:, oj], axis=1, dtype=np.int16)[:, tidx].astype(np.float64)
                fp1 = np.cumsum(WN[:, oj], axis=1, dtype=np.int16)[:, tidx].astype(np.float64)
                dp = np.diff(tp1, axis=1, prepend=0.0)
                dn = np.diff(fp1, axis=1, prepend=0.0)
                tp0 = tp1 - dp
                fp0 = fp1 - dn
                if need_auroc:
                    auroc[:, j] = np.sum(dn * 0.5 * (tp0 + tp1), axis=1) * inv_n0n1
                full_area = np.sum(np.where(fp1 <= self.c_fp, dn * 0.5 * (tp0 + tp1), 0.0), axis=1)
                part = (fp0 < self.c_fp) & (fp1 > self.c_fp)
                w_rem = np.where(part, self.c_fp - fp0, 0.0)
                safe_dn = np.where(part, dn, 1.0)
                tp_cut = tp0 + (w_rem / safe_dn) * dp
                part_area = np.sum(w_rem * 0.5 * (tp0 + tp_cut), axis=1)
                pauc = (full_area + part_area) * inv_n0n1
                auc01[:, j] = 0.5 * (1.0 + (pauc - half_a2) / denom_mc)
        return auroc, auc01

    def eval_both(self, W_int):
        a, c = self.eval_batch(W_int[None, :])
        return a[0], c[0]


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
    print("=" * 78)
    print("CHECK 0: OFFLINE BUNDLE INTEGRITY & ZERO-LEAKAGE AUDIT")
    print("=" * 78)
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

    min_lev_bg = min(lev_dist(p, hp) for p in bg_peps for hp in held_peps)
    vdj_peps = sorted({r["peptide"] for r in vdj_s1})
    min_lev_s1 = min(lev_dist(p, hp) for p in vdj_peps for hp in held_peps)
    ov_a = len({r["cdr3a"] for r in vdj_s1} & held_a)
    ov_b = len({r["cdr3b"] for r in vdj_s1} & held_b)
    assert min_lev_bg >= 4 and min_lev_s1 >= 4
    assert ov_a == 0 and ov_b == 0
    print(f"  IMMREP25={len(imm25)}, IMMREP23={len(imm23)}, VDJdb-clean-s1={len(vdj_s1)} ({len(vdj_peps)} peps), BG-peps={len(bg_peps)}")
    print(f"  Zero-leakage verified: min Levenshtein(train/bg, test) = {min_lev_bg} >= 4, CDR3a/b overlap = {ov_a}/{ov_b}")
    return imm25, imm23, vdj_s1, bg_peps


# ==========================================================================
# CHECK 1: Theorem 1 (Conditional Hierarchical Contaminated-Seed Elasticity Result)
# ==========================================================================
def verify_theorem1():
    print("\n" + "=" * 78)
    print("CHECK 1: THEOREM 1 — CONDITIONAL CONTAMINATED-SEED LOW-FPR ELASTICITY RESULT")
    print("=" * 78)
    d = 1.25
    alpha = 0.10
    # 1a. Regimes where Mean degrades (ratio > eta) AND counter-regime where Mean improves (ratio < eta)!
    for tag, e1, e0, expect_decline in [
        ("Symmetric eps1=eps0=0.16 (degrading regime)", 0.16, 0.16, True),
        ("Asymmetric eps1=0.16, eps0=0.14 (degrading regime)", 0.16, 0.14, True),
        ("Counter-intuitive eps1=0.12 < eps0=0.16 (ratio > eta, degrading)", 0.12, 0.16, True),
        ("Low-pos-contam counter-regime eps1=0.04 < eps0=0.16 (ratio < eta, improving)", 0.04, 0.16, False),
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
            k_min = (S + 1) // 2
            p_ev_med = float(betainc(k_min, S - k_min + 1, e1))
            p_ev_binom = sum(comb(S, j) * (e1 ** j) * ((1.0 - e1) ** (S - j)) for j in range(k_min, S + 1))
            assert abs(p_ev_med - p_ev_binom) < 1e-14
            assert 0.0 < eta < 1.0
            if expect_decline:
                assert ratio > eta and dln_dS < 0.0
            else:
                assert ratio < eta and dln_dS > 0.0
            print(f"    S={S}: eta(u)={eta:.4f}, d ln(TPR)/dS={dln_dS:+.4f}, TPR_mean={tpr_s:.4f}, "
                  f"p_evict(mean)={p_ev_mean:.4f} vs p_evict(med)={p_ev_med:.4f}")
        if expect_decline:
            assert all(tprs[i + 1] < tprs[i] for i in range(len(tprs) - 1))
        else:
            assert all(tprs[i + 1] > tprs[i] for i in range(len(tprs) - 1))

    # 1a-ii. Negative hallucination inequality
    e0_m_chk, e0_h_chk = 0.14, 0.015
    for S in [1, 2, 3, 4, 5]:
        q_s = (1.0 - e0_m_chk) ** S
        p_s = (1.0 - e0_m_chk - e0_h_chk) ** S
        h0_s = q_s - p_s
        if h0_s < alpha < q_s:
            assert (alpha - h0_s) / p_s < alpha / q_s

    # 1a-iii. Exact even->odd median breakdown drop & Chernoff-Sanov bound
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
          f"S=4->5 drops {betainc(2,3,0.16):.4f}->{betainc(3,3,0.16):.4f}")

    # 1b. Exact Boltzmann bounded-influence identity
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
        delta = 0.4
        E_disp_clean = np.array([[5.0 - delta, 4.9, 5.1, 5.0 + delta, 5.0 - delta]])
        E_disp_D = E_disp_clean[:, :4]
        E_disp_out = np.array([[5.0 - delta, 4.9, 5.1, 5.0 + delta, 5.0 + Delta]])
        assert float((-boltzmann_score(E_disp_out, beta_chk) + boltzmann_score(E_disp_D, beta_chk))[0]) <= bound_1out + 1e-12
        assert float((-boltzmann_score(E_disp_out, beta_chk) + boltzmann_score(E_disp_clean, beta_chk))[0]) <= bound_1out + 2.0 * delta + 1e-12
    print(f"  Boltzmann bounded-influence verified (S=5, beta=1, Delta<=1000A): 1-outlier shift <= ln(5/4)={np.log(5/4):.4f}A; "
          f"1-hallucination barrier = ln(5)={np.log(5):.4f}A")

    # 1c. Two-sided finite-Delta hierarchical simulation (contaminated vs uncontaminated control)
    mu1, tau_c, sig_d = 4.5, 2.0, 0.4
    mu0 = mu1 + d * tau_c
    mu_u, sig_u = 16.0, 2.0
    mu_h, sig_h = 3.5, 1.0
    rng = np.random.default_rng(2026)
    M = 80000
    th1 = rng.normal(mu1, tau_c, M)
    th0 = rng.normal(mu0, tau_c, M)
    u1 = rng.random((M, 5))
    u0 = rng.random((M, 5))
    e1_m, e0_m, e0_h = 0.16, 0.14, 0.06
    E1 = np.where(u1 < e1_m, rng.normal(mu_u, sig_u, (M, 5)), th1[:, None] + rng.normal(0, sig_d, (M, 5)))
    E0 = np.where(
        u0 < e0_m,
        rng.normal(mu_u, sig_u, (M, 5)),
        np.where(u0 < e0_m + e0_h, rng.normal(mu_h, sig_h, (M, 5)), th0[:, None] + rng.normal(0, sig_d, (M, 5))),
    )
    yt = np.r_[np.ones(M, int), np.zeros(M, int)]
    sim = {k: [] for k in ("best1", "mean", "med", "boltz")}
    print("  Contaminated hierarchical simulation (e1=0.16, e0=0.14, h0=0.06; AUROC / AUC0.1):")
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
    assert sim["mean"][4][0] > sim["mean"][1][0] and sim["mean"][4][1] < sim["mean"][1][1]
    assert sim["best1"][4][1] < sim["best1"][0][1]
    assert sim["med"][4][1] > sim["med"][0][1] and sim["med"][4][1] > sim["mean"][4][1] + 0.03
    assert sim["boltz"][4][1] > sim["boltz"][0][1] and sim["boltz"][4][1] > sim["mean"][4][1] + 0.01

    # Uncontaminated Gaussian control (e1=e0=h0=0, sigma_d=1.0 so seed averaging matters): Mean >= Median!
    E1_clean = th1[:, None] + rng.normal(0, 1.0, (M, 5))
    E0_clean = th0[:, None] + rng.normal(0, 1.0, (M, 5))
    r_mn_c1 = compute_metrics(yt, np.r_[-E1_clean[:, :1].mean(1), -E0_clean[:, :1].mean(1)])["auc01"]
    r_mn_c5 = compute_metrics(yt, np.r_[-E1_clean.mean(1), -E0_clean.mean(1)])["auc01"]
    r_md_c5 = compute_metrics(yt, np.r_[-np.median(E1_clean, 1), -np.median(E0_clean, 1)])["auc01"]
    assert r_mn_c5 > r_mn_c1 and r_mn_c5 >= r_md_c5
    print(f"  Uncontaminated Gaussian control (eps=0, sig_d=1.0): Mean AUC0.1 rises S=1->5 ({r_mn_c1:.4f}->{r_mn_c5:.4f}) "
          f"and slightly exceeds Median ({r_md_c5:.4f})")


# ==========================================================================
# CHECK 2: AF3 30,100-Structure Ensemble Audit, Per-TCR Breakdown, Selection
#          Rigour (F11 / F242 / F824, LOTO, Westfall-Young FWER), & MEL5/MEL8
# ==========================================================================
def verify_af3_ensembles():
    print("\n" + "=" * 78)
    print("CHECK 2: AF3 ENSEMBLE AUDIT, PER-TCR BREAKDOWN, SELECTION RIGOR & MEL5/8")
    print("=" * 78)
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

    # 2a. Forensic audit: duplicate std_plddt == max_plddt & pretrained sign-inversions
    std_dups = [tuple(str(x) for x in p) for p in dup_pairs if "std_plddt" in p[1]]
    assert len(std_dups) == 4
    dp_feats = list(d["dp_features"])
    dp_mu, dp_sc, dp_coef = d["dp_mean"], d["dp_scale"], d["dp_coef"]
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
    assert c_3b > 2.0 and c_3a > 1.9
    print(f"  Forensic check 1 (CSV bug, max|diff|=0.0): 4 duplicate columns: {std_dups}")
    print(f"    DecoyPerm z-score distortion: A={z_shifts['A']:+.1f}s, B={z_shifts['B']:+.1f}s, M={z_shifts['M']:+.1f}s, P={z_shifts['P']:+.1f}s")
    print(f"  Forensic check 2 (DecoyPerm.pkl sign-flip): coef(A_P)={c_ap:+.4f}, coef(M_P)={c_mp:+.4f}, "
          f"coef(cdr3b_P)={c_3b:+.4f}, coef(cdr3a_P)={c_3a:+.4f}")

    # 2b. Within-complex ANOVA & per-TCR contamination diagnostics
    E_map = {
        "M_P": X_25[:, :, k25_map["avg_pae_interaction_M_P"]],
        "CDR3b_P": X_25[:, :, k25_map["avg_pae_interaction_cdr3b_P"]],
        "CDR3a_P": X_25[:, :, k25_map["avg_pae_interaction_cdr3a_P"]],
        "B_P": X_25[:, :, k25_map["avg_pae_interaction_B_P"]],
        "A_P": X_25[:, :, k25_map["avg_pae_interaction_A_P"]],
        "A_M": X_25[:, :, k25_map["avg_pae_interaction_A_M"]],
        "B_M": X_25[:, :, k25_map["avg_pae_interaction_B_M"]],
        "pLDDT_P": X_25[:, :, k25_map["avg_plddt_P"]],
        "ipTM_M_P": X_25[:, :, k25_map["chain_pair_iptm_M_P"]],
        "ipTM_B_P": X_25[:, :, k25_map["chain_pair_iptm_B_P"]],
    }
    sign_map = {
        "M_P": -1, "CDR3b_P": -1, "CDR3a_P": -1, "B_P": -1, "A_P": -1,
        "A_M": -1, "B_M": -1, "pLDDT_P": +1, "ipTM_M_P": +1, "ipTM_B_P": +1,
    }
    pae_mp, pae_3b, pae_3a = E_map["M_P"], E_map["CDR3b_P"], E_map["CDR3a_P"]
    pae_bp, pae_ap, plddt_p, iptm_mp = E_map["B_P"], E_map["A_P"], E_map["pLDDT_P"], E_map["ipTM_M_P"]

    print("  Within-complex ANOVA between-seed variance share (5 seeds x 5 samples, N=1,204):")
    for fname in ("M_P", "CDR3b_P", "CDR3a_P", "B_P", "A_P"):
        E = E_map[fname]
        E55 = E.reshape(N, 5, 5)
        frac = float(np.mean(E55.mean(axis=2).var(axis=1) / np.maximum(E.var(axis=1), 1e-12)))
        print(f"    {fname:8s}: between-seed variance = {100*frac:5.1f}%")
        if fname != "M_P":
            assert 0.79 <= frac <= 0.86

    sm_3b = pae_3b.reshape(N, 5, 5).mean(axis=2)
    res_pos = (sm_3b[y == 1] - np.median(sm_3b[y == 1], axis=1, keepdims=True)).ravel()
    res_neg = (sm_3b[y == 0] - np.median(sm_3b[y == 0], axis=1, keepdims=True)).ravel()
    p_pos_r5 = float(np.mean(res_pos > 5.0))
    p_pos_l5 = float(np.mean(res_pos < -5.0))
    p_neg_l5 = float(np.mean(res_neg < -5.0))
    assert p_pos_r5 > 4.0 * p_pos_l5 and p_neg_l5 > 2.5 * p_pos_l5
    print(f"  Pooled asymmetric seed residuals (CDR3b_P): Pos P(r>+5A)={100*p_pos_r5:.1f}% vs P(r<-5A)={100*p_pos_l5:.1f}% "
          f"({p_pos_r5/p_pos_l5:.1f}x); Neg P(r<-5A)={100*p_neg_l5:.1f}% ({p_neg_l5/p_pos_l5:.1f}x; "
          f"Q05={np.quantile(res_neg,0.05):.2f}A vs Pos Q05={np.quantile(res_pos,0.05):.2f}A)")

    print("  Per-TCR contamination profile (CDR3b_P seed means; 5 seeds/complex):")
    tau_sig_ratios = {}
    for t in unique_tcrs:
        mt = tcrs == t
        sm_t = sm_3b[mt]
        yt = y[mt]
        med_t = np.median(sm_t, axis=1)
        res_t = sm_t - med_t[:, None]
        tau_c_t = float(np.std(med_t))
        sig_d_t = float(1.4826 * np.median(np.abs(res_t)))
        tau_sig_ratios[t] = tau_c_t / sig_d_t
        e1_m = float(np.mean(res_t[yt == 1] > 5.0))
        e0_m = float(np.mean(res_t[yt == 0] > 5.0))
        e0_h = float(np.mean(res_t[yt == 0] < -5.0))
        rng5_p = float(np.mean((sm_t[yt == 1].max(1) - sm_t[yt == 1].min(1)) > 5.0))
        big_r = res_t[res_t > 5.0]
        med_j = float(np.median(big_r)) if len(big_r) > 0 else 0.0
        print(f"    {t} ({hlas[mt][0]:9s}, n={mt.sum()}, +={yt.sum():2d}/-={(1-yt).sum():3d}): "
              f"tau_c/sig_d={tau_sig_ratios[t]:4.2f} | seed r>+5A pos/neg={100*e1_m:4.1f}%/{100*e0_m:4.1f}% | "
              f"neg r<-5A={100*e0_h:4.1f}% | pos rng>5A={100*rng5_p:4.1f}% | med_jump={med_j:4.1f}A")
    assert 7.0 < tau_sig_ratios["tcr2"] < 8.0 and 7.0 < tau_sig_ratios["tcr6"] < 8.0

    # 2c. Pretrained enFoldX, LOTO Ridge models, and Explicit Candidate Search Spaces (F11, F242, F824)
    dup_drop = {"max_pae_M", "max_pae_interaction_B_M", "min_pae_B", "min_pae_M", "min_pae_P",
                "std_plddt_A", "std_plddt_B", "std_plddt_M", "std_plddt_P"}
    clean_idx = [i for i, c in enumerate(fcols) if c not in dup_drop]
    best_rk_idx = np.argmax(rankings, axis=1)

    def score_pretrained(tag, impute=True):
        feats = list(d[f"{tag}_features"])
        mu, sc, cf = d[f"{tag}_mean"], d[f"{tag}_scale"], d[f"{tag}_coef"]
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
            tr, te = tcrs != t, tcrs == t
            if nested:
                best_c, best_val = C_grid[0], -1.0
                for c in C_grid:
                    vals = []
                    for it in [u for u in unique_tcrs if u != t]:
                        itr, ite = tr & (tcrs != it), tr & (tcrs == it)
                        mu, sd, w, b = fit_logreg_l2(X_mat[itr], y[itr], C=c, bounds=bounds)
                        vals.append(compute_metrics(y[ite], ((X_mat[ite] - mu) / sd) @ w + b)["auroc"])
                    if np.mean(vals) > best_val:
                        best_val, best_c = np.mean(vals), c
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

    sc_dp_raw = score_pretrained("dp", False)
    sc_dp_fix = score_pretrained("dp", True)
    sc_dec_fix = score_pretrained("dec", True)
    sc_loto_c1 = run_loto(X_ms, (1.0,))
    sc_loto_nc = run_loto(X_ms, (0.001, 0.01, 0.1, 1.0), nested=True)
    sc_rob_nc = run_loto(X_mi, (0.001, 0.01, 0.1, 1.0), nested=True)
    sc_phys7_nc = run_loto(X_phys_med, (0.01, 0.1, 1.0), bounds=[(0.0, None)] * 7, nested=True)

    # Construct full biophysical zero-parameter search space F242 (M=242)
    def agg_single(arr, sgn, agg):
        if agg == "Best1":
            return sgn * arr[np.arange(N), best_rk_idx]
        if agg == "Mean":
            return sgn * arr.mean(axis=1)
        if agg == "Med":
            return sgn * np.median(arr, axis=1)
        if agg.startswith("Boltz"):
            beta = float(agg.split("(")[1][:-1])
            return boltzmann_score(-sgn * arr, beta)
        raise ValueError(agg)

    aggs_6 = ["Best1", "Mean", "Med", "Boltz(0.5)", "Boltz(1.0)", "Boltz(2.0)"]
    pae5 = ["M_P", "CDR3a_P", "CDR3b_P", "A_P", "B_P"]
    F_bio = {}
    for fn in E_map:
        for ag in aggs_6:
            F_bio[f"{ag}:{fn}"] = agg_single(E_map[fn], sign_map[fn], ag)
    for k in range(2, 6):
        for comb_f in combinations(pae5, k):
            cname = "(" + "+".join(comb_f) + f")/{k}"
            for ag in aggs_6:
                F_bio[f"{ag}:{cname}"] = np.mean([agg_single(E_map[c], -1, ag) for c in comb_f], axis=0)
    for k in range(2, 6):
        for comb_f in combinations(pae5, k):
            cname = "(" + "+".join(comb_f) + f")/{k}"
            avg_e = np.mean([E_map[c] for c in comb_f], axis=0)
            F_bio[f"JointMed:{cname}"] = -np.median(avg_e, axis=1)

    orig11_names = [
        "Best1:CDR3b_P", "Mean:CDR3b_P", "Med:CDR3b_P", "Boltz(1.0):CDR3b_P",
        "Mean:(CDR3a_P+CDR3b_P)/2", "Med:(CDR3a_P+CDR3b_P)/2", "Boltz(1.0):(CDR3a_P+CDR3b_P)/2",
        "Mean:(M_P+CDR3a_P+CDR3b_P)/3", "Med:(M_P+CDR3a_P+CDR3b_P)/3",
        "Mean:pLDDT_P", "Med:pLDDT_P",
    ]
    bio_names = list(F_bio.keys())
    M_bio = len(bio_names)
    assert M_bio == 242
    orig11_idx = np.array([bio_names.index(nm) for nm in orig11_names])
    bio_mat = np.column_stack([F_bio[k] for k in bio_names])

    mask_all = np.ones(N, dtype=bool)
    mask_face = np.isin(mut_pos, ["4", "5", "6", "7", "8"])
    mask_anc = np.isin(mut_pos, ["2", "9"])

    # Compute per-TCR metrics for all 242 candidates
    per_t_all_auc = np.zeros((M_bio, len(unique_tcrs)))
    per_t_all_01 = np.zeros((M_bio, len(unique_tcrs)))
    per_t_face_auc = np.zeros((M_bio, len(unique_tcrs)))
    per_t_face_01 = np.zeros((M_bio, len(unique_tcrs)))
    for ti, t in enumerate(unique_tcrs):
        m = tcrs == t
        mf = m & mask_face
        eng_a = WeightedROCEngine(y[m], bio_mat[m])
        eng_f = WeightedROCEngine(y[mf], bio_mat[mf])
        per_t_all_auc[:, ti], per_t_all_01[:, ti] = eng_a.eval_both(np.ones(m.sum(), dtype=np.int32))
        per_t_face_auc[:, ti], per_t_face_01[:, ti] = eng_f.eval_both(np.ones(mf.sum(), dtype=np.int32))

    ord_a01 = np.argsort(-per_t_all_01.mean(axis=1))
    ord_f01 = np.argsort(-per_t_face_01.mean(axis=1))
    rk_3ab_a = int(np.where(ord_a01 == bio_names.index("Med:(CDR3a_P+CDR3b_P)/2"))[0][0]) + 1
    rk_3ab_f = int(np.where(ord_f01 == bio_names.index("Med:(CDR3a_P+CDR3b_P)/2"))[0][0]) + 1
    rk_3t_a = int(np.where(ord_a01 == bio_names.index("Med:(M_P+CDR3a_P+CDR3b_P)/3"))[0][0]) + 1
    rk_3b_a = int(np.where(ord_a01 == bio_names.index("Med:CDR3b_P"))[0][0]) + 1
    assert rk_3ab_a == 1 and rk_3ab_f == 3 and rk_3t_a == 17 and rk_3b_a == 6
    print(f"\n  Candidate Search Space Audit (F11: M=11, F242: M=242):")
    print(f"    Rank in F242 (ALL AUC0.1 / FACE AUC0.1): Med:(CDR3a_P+CDR3b_P)/2 = #{rk_3ab_a}/#{rk_3ab_f}, "
          f"Med:CDR3b_P = #{rk_3b_a}/#{int(np.where(ord_f01 == bio_names.index('Med:CDR3b_P'))[0][0])+1}, "
          f"Med:(M_P+CDR3a_P+CDR3b_P)/3 = #{rk_3t_a}/#{int(np.where(ord_f01 == bio_names.index('Med:(M_P+CDR3a_P+CDR3b_P)/3'))[0][0])+1}")

    # Strict LOTO nested selection across F11, F242 (by ALL AUC0.1, FACE AUC0.1, ALL AUROC), and negative control F824
    def loto_select(names_list, mat, crit_per_tcr):
        oof = np.zeros(N)
        picks = []
        for ti, t in enumerate(unique_tcrs):
            tr = [j for j in range(len(unique_tcrs)) if j != ti]
            bi = int(np.argmax(crit_per_tcr[:, tr].mean(axis=1)))
            picks.append((t, names_list[bi]))
            oof[tcrs == t] = mat[tcrs == t, bi]
        return oof, picks

    oof_o11_01, picks_o11 = loto_select(orig11_names, bio_mat[:, orig11_idx], per_t_all_01[orig11_idx])
    oof_bio_01, picks_bio01 = loto_select(bio_names, bio_mat, per_t_all_01)
    oof_bio_f01, picks_biof01 = loto_select(bio_names, bio_mat, per_t_face_01)
    oof_bio_auc, picks_bioauc = loto_select(bio_names, bio_mat, per_t_all_auc)

    assert all(p == "Med:(CDR3a_P+CDR3b_P)/2" for _, p in picks_o11)
    assert sum(p == "Med:(CDR3a_P+CDR3b_P)/2" for _, p in picks_bio01) == 6
    assert dict(picks_bio01)["tcr4"] == "JointMed:(CDR3a_P+CDR3b_P)/2"

    # Negative-control exhaustive F824 (242 biophysical + 97*3*2 = 582 unguided single features x sign x agg)
    wide_cols, wide_names = [bio_mat], list(bio_names)
    extra_w = []
    for i in clean_idx:
        fn = fcols[i]
        for ag_nm, arr in (("Best1", X_best[:, i]), ("Mean", X_mean[:, i]), ("Med", X_med[:, i])):
            for sgn_lbl, sgn in (("+", 1.0), ("-", -1.0)):
                wide_names.append(f"All97_{ag_nm}:{sgn_lbl}{fn}")
                extra_w.append(sgn * arr)
    wide_mat = np.column_stack([bio_mat] + extra_w)
    assert wide_mat.shape[1] == 824
    per_t_wide_01 = np.zeros((wide_mat.shape[1], len(unique_tcrs)))
    for ti, t in enumerate(unique_tcrs):
        m = tcrs == t
        _, per_t_wide_01[:, ti] = WeightedROCEngine(y[m], wide_mat[m]).eval_both(np.ones(m.sum(), dtype=np.int32))
    oof_wide_01, picks_wide = loto_select(wide_names, wide_mat, per_t_wide_01)
    wide_loto_auc = float(np.mean([compute_metrics(y[tcrs == t], oof_wide_01[tcrs == t])["auroc"] for t in unique_tcrs]))
    wide_loto_a01 = float(np.mean([compute_metrics(y[tcrs == t], oof_wide_01[tcrs == t])["auc01"] for t in unique_tcrs]))
    wide_loto_fauc = float(np.mean([compute_metrics(y[(tcrs == t) & mask_face], oof_wide_01[(tcrs == t) & mask_face])["auroc"] for t in unique_tcrs]))
    wide_loto_f01 = float(np.mean([compute_metrics(y[(tcrs == t) & mask_face], oof_wide_01[(tcrs == t) & mask_face])["auc01"] for t in unique_tcrs]))
    assert wide_loto_a01 < 0.56
    print(f"    Strict LOTO (F11, ALL AUC0.1): selects Med:(CDR3a_P+CDR3b_P)/2 in 7/7 folds")
    print(f"    Strict LOTO (F242, ALL AUC0.1): selects Med:(CDR3a_P+CDR3b_P)/2 in 6/7 folds + JointMed in tcr4")
    print(f"    Strict LOTO negative-control F824 (M=824 unguided): ALL AUROC={wide_loto_auc:.4f}, ALL AUC0.1={wide_loto_a01:.4f}, "
          f"FACE AUROC={wide_loto_fauc:.4f}, FACE AUC0.1={wide_loto_f01:.4f}")

    # Leave-(tcr2, tcr6)-out selection test
    tr5 = [unique_tcrs.index(t) for t in ("tcr1", "tcr3", "tcr4", "tcr5", "tcr7")]
    te2 = [unique_tcrs.index(t) for t in ("tcr2", "tcr6")]
    best_f11_tr5 = orig11_idx[int(np.argmax(per_t_all_01[orig11_idx][:, tr5].mean(axis=1)))]
    ord_f242_tr5 = np.argsort(-per_t_all_01[:, tr5].mean(axis=1))
    mean_3ab_idx = bio_names.index("Mean:(CDR3a_P+CDR3b_P)/2")
    assert bio_names[best_f11_tr5] == "Med:(CDR3a_P+CDR3b_P)/2"
    assert bio_names[ord_f242_tr5[0]] == "Best1:(CDR3a_P+CDR3b_P)/2"
    assert bio_names[ord_f242_tr5[1]] == "Med:(CDR3a_P+CDR3b_P)/2"
    print(f"    Leave-(tcr2,tcr6)-out: F11 #1={bio_names[best_f11_tr5]} (train5={per_t_all_01[best_f11_tr5,tr5].mean():.4f} -> "
          f"held-out {{tcr2,tcr6}}={per_t_all_01[best_f11_tr5,te2].mean():.4f} vs Mean={per_t_all_01[mean_3ab_idx,te2].mean():.4f}); "
          f"F242 #1={bio_names[ord_f242_tr5[0]]} ({per_t_all_01[ord_f242_tr5[0],tr5].mean():.4f}->{per_t_all_01[ord_f242_tr5[0],te2].mean():.4f}), "
          f"#2={bio_names[ord_f242_tr5[1]]} ({per_t_all_01[ord_f242_tr5[1],tr5].mean():.4f}->{per_t_all_01[ord_f242_tr5[1],te2].mean():.4f})")

    # Summary table (Macro across 7 TCRs)
    scores = {
        "Pretrained DecoyPerm (raw)": sc_dp_raw,
        "Pretrained DecoyPerm (fixed)": sc_dp_fix,
        "Pretrained Decoy (fixed)": sc_dec_fix,
        "LOTO enFoldX-194 Mean+Std (C=1)": sc_loto_c1,
        "LOTO enFoldX-194 Mean+Std (nested C)": sc_loto_nc,
        "LOTO Robust-194 Med+IQR (nested C)": sc_rob_nc,
        "LOTO Phys7-Med NonNeg (nested C)": sc_phys7_nc,
        "ZS Best-1: -CDR3b_P": F_bio["Best1:CDR3b_P"],
        "ZS Mean-25: -CDR3b_P": F_bio["Mean:CDR3b_P"],
        "ZS Median-25: -CDR3b_P": F_bio["Med:CDR3b_P"],
        "ZS Boltz(1.0): CDR3b_P": F_bio["Boltz(1.0):CDR3b_P"],
        "ZS Mean-25: -(CDR3a_P+CDR3b_P)/2": F_bio["Mean:(CDR3a_P+CDR3b_P)/2"],
        "ZS Median-25: -(CDR3a_P+CDR3b_P)/2": F_bio["Med:(CDR3a_P+CDR3b_P)/2"],
        "ZS Boltz(1.0): -(CDR3a_P+CDR3b_P)/2": F_bio["Boltz(1.0):(CDR3a_P+CDR3b_P)/2"],
        "ZS Mean-25: -(M_P+CDR3a+CDR3b)/3": F_bio["Mean:(M_P+CDR3a_P+CDR3b_P)/3"],
        "ZS Median-25: -(M_P+CDR3a+CDR3b)/3": F_bio["Med:(M_P+CDR3a_P+CDR3b_P)/3"],
        "ZS Mean-25: +pLDDT_P": F_bio["Mean:pLDDT_P"],
        "ZS Median-25: +pLDDT_P": F_bio["Med:pLDDT_P"],
        "Strict LOTO ZS (F242, ALL AUC0.1)": oof_bio_01,
        "Strict LOTO ZS (F242, FACE AUC0.1)": oof_bio_f01,
        "Strict LOTO ZS (F242, ALL AUROC)": oof_bio_auc,
    }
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

    assert summary["Strict LOTO ZS (F242, ALL AUC0.1)"][1] > summary["LOTO enFoldX-194 Mean+Std (nested C)"][1] + 0.05
    assert summary["Strict LOTO ZS (F242, ALL AUC0.1)"][4] > summary["LOTO enFoldX-194 Mean+Std (nested C)"][4] + 0.085
    tpr05_ratio = summary["ZS Median-25: -(CDR3a_P+CDR3b_P)/2"][5] / summary["LOTO enFoldX-194 Mean+Std (C=1)"][5]
    assert tpr05_ratio > 3.55

    # Full Per-TCR Breakdown (ALL AUROC / AUC0.1 | FACE AUC0.1 | Boltz & FACE deltas)
    print("\n  Full Per-TCR Breakdown (ALL AUROC / AUC0.1 | FACE AUC0.1):")
    key_cols = [
        ("DP_fix", sc_dp_fix), ("LOTO_C1", sc_loto_c1), ("LOTO_nC", sc_loto_nc),
        ("Mean_3b", F_bio["Mean:CDR3b_P"]), ("Med_3b", F_bio["Med:CDR3b_P"]),
        ("Mean_3ab", F_bio["Mean:(CDR3a_P+CDR3b_P)/2"]), ("Med_3ab", F_bio["Med:(CDR3a_P+CDR3b_P)/2"]),
        ("LOTO_ZS", oof_bio_01),
    ]
    for t in unique_tcrs:
        m = tcrs == t
        mf = m & mask_face
        mn3b = compute_metrics(y[m], F_bio["Mean:CDR3b_P"][m])["auc01"]
        md3b = compute_metrics(y[m], F_bio["Med:CDR3b_P"][m])["auc01"]
        bo3b = compute_metrics(y[m], F_bio["Boltz(1.0):CDR3b_P"][m])["auc01"]
        mn3ab = compute_metrics(y[m], F_bio["Mean:(CDR3a_P+CDR3b_P)/2"][m])["auc01"]
        md3ab = compute_metrics(y[m], F_bio["Med:(CDR3a_P+CDR3b_P)/2"][m])["auc01"]
        bo3ab = compute_metrics(y[m], F_bio["Boltz(1.0):(CDR3a_P+CDR3b_P)/2"][m])["auc01"]
        f_d3ab = compute_metrics(y[mf], F_bio["Med:(CDR3a_P+CDR3b_P)/2"][mf])["auc01"] - compute_metrics(y[mf], F_bio["Mean:(CDR3a_P+CDR3b_P)/2"][mf])["auc01"]
        parts = [f"{nm}={compute_metrics(y[m], sc[m])['auroc']:.3f}/{compute_metrics(y[m], sc[m])['auc01']:.4f}({compute_metrics(y[mf], sc[mf])['auc01']:.4f})"
                 for nm, sc in key_cols]
        print(f"    {t} ({hlas[m][0]}): dMed-Mean(3b/3ab)={md3b-mn3b:+.4f}/{md3ab-mn3ab:+.4f} | "
              f"dBoltz-Mean(3b/3ab)={bo3b-mn3b:+.4f}/{bo3ab-mn3ab:+.4f} | dFACE(3ab)={f_d3ab:+.4f}")
        print(f"      {'':15s}  " + " | ".join(parts[:4]))
        print(f"      {'':15s}  " + " | ".join(parts[4:]))

    # Sensitivity checks (Boltzmann beta, AUC0.05, 6 HLA-A*02 TCRs)
    a02_tcrs = [t for t in unique_tcrs if t != "tcr7"]
    b05 = float(np.mean([compute_metrics(y[tcrs == t], F_bio["Boltz(0.5):CDR3b_P"][tcrs == t])["auc01"] for t in unique_tcrs]))
    b10 = summary["ZS Boltz(1.0): CDR3b_P"][1]
    b20 = float(np.mean([compute_metrics(y[tcrs == t], F_bio["Boltz(2.0):CDR3b_P"][tcrs == t])["auc01"] for t in unique_tcrs]))
    mn_005 = float(np.mean([compute_metrics(y[tcrs == t], F_bio["Mean:(CDR3a_P+CDR3b_P)/2"][tcrs == t], 0.05)["auc01"] for t in unique_tcrs]))
    md_005 = float(np.mean([compute_metrics(y[tcrs == t], F_bio["Med:(CDR3a_P+CDR3b_P)/2"][tcrs == t], 0.05)["auc01"] for t in unique_tcrs]))
    mn_6a02 = float(np.mean([compute_metrics(y[tcrs == t], F_bio["Mean:(CDR3a_P+CDR3b_P)/2"][tcrs == t])["auc01"] for t in a02_tcrs]))
    md_6a02 = float(np.mean([compute_metrics(y[tcrs == t], F_bio["Med:(CDR3a_P+CDR3b_P)/2"][tcrs == t])["auc01"] for t in a02_tcrs]))
    assert b05 > summary["ZS Mean-25: -CDR3b_P"][1] + 0.02 and b20 > summary["ZS Mean-25: -CDR3b_P"][1] + 0.03
    assert md_005 > mn_005 + 0.04 and md_6a02 > mn_6a02 + 0.045
    print(f"  Sensitivity: Boltz(0.5/1.0/2.0) CDR3b_P AUC0.1 = {b05:.4f}/{b10:.4f}/{b20:.4f}; "
          f"AUC0.05 Med={md_005:.4f} vs Mean={mn_005:.4f}; 6 A*02 TCRs AUC0.1 Med={md_6a02:.4f} vs Mean={mn_6a02:.4f}")

    # 2d. Exact seed-scaling curve (macro AND per-TCR for CDR3b_P)
    print("\n  Exact Seed-Scaling Curve across all C(5, S) subsets of 5 AF3 seeds:")
    E3b_55 = pae_3b.reshape(N, 5, 5)
    E3ab_55 = 0.5 * (pae_3a + pae_3b).reshape(N, 5, 5)
    R_55 = rankings.reshape(N, 5, 5)
    for label, E55 in [("CDR3b_P", E3b_55), ("(CDR3a+CDR3b)/2", E3ab_55)]:
        print(f"    [{label} — Macro across 7 TCRs (ALL AUROC / ALL AUC0.1 / FACE AUC0.1)]")
        mean_a, mean_01, mean_f01, med_01, med_f01, bol_01 = [], [], [], [], [], []
        for S in [1, 2, 3, 4, 5]:
            acc = {k: [] for k in ("best1", "mean", "med", "boltz")}
            for cb in combinations(range(5), S):
                sub = E55[:, cb, :].reshape(N, S * 5)
                rsub = R_55[:, cb, :].reshape(N, S * 5)
                bk = np.argmax(rsub, axis=1)
                for k, sc in (
                    ("best1", -sub[np.arange(N), bk]),
                    ("mean", -sub.mean(axis=1)),
                    ("med", -np.median(sub, axis=1)),
                    ("boltz", boltzmann_score(sub, 1.0)),
                ):
                    a1 = np.mean([compute_metrics(y[tcrs == t], sc[tcrs == t])["auroc"] for t in unique_tcrs])
                    a2 = np.mean([compute_metrics(y[tcrs == t], sc[tcrs == t])["auc01"] for t in unique_tcrs])
                    f2 = np.mean([compute_metrics(y[(tcrs == t) & mask_face], sc[(tcrs == t) & mask_face])["auc01"] for t in unique_tcrs])
                    acc[k].append((a1, a2, f2))
            v = {k: np.mean(acc[k], axis=0) for k in acc}
            mean_a.append(v["mean"][0]); mean_01.append(v["mean"][1]); mean_f01.append(v["mean"][2])
            med_01.append(v["med"][1]); med_f01.append(v["med"][2]); bol_01.append(v["boltz"][1])
            print(f"      S={S}: Best1[{v['best1'][0]:.4f}/{v['best1'][1]:.4f}/{v['best1'][2]:.4f}] | "
                  f"Mean[{v['mean'][0]:.4f}/{v['mean'][1]:.4f}/{v['mean'][2]:.4f}] | "
                  f"Med[{v['med'][0]:.4f}/{v['med'][1]:.4f}/{v['med'][2]:.4f}] | "
                  f"Boltz[{v['boltz'][0]:.4f}/{v['boltz'][1]:.4f}/{v['boltz'][2]:.4f}]")
        assert mean_a[4] > mean_a[0] and mean_01[4] < mean_01[0] and mean_f01[4] < mean_f01[0] - 0.025
        assert med_01[4] > med_01[0] + 0.02 and med_f01[4] > med_f01[0] + 0.02 and bol_01[4] > bol_01[0] + 0.015
        assert med_01[2] - med_01[1] > 0.015

    print("    [Per-TCR Seed-Scaling S=1 -> S=5 on CDR3b_P (ALL AUC0.1)]")
    d_mn_all, d_md_all = [], []
    for t in unique_tcrs:
        m = tcrs == t
        mn_s, md_s = [], []
        for S in (1, 5):
            a_mn, a_md = [], []
            for cb in combinations(range(5), S):
                sub = E3b_55[m][:, cb, :].reshape(m.sum(), S * 5)
                a_mn.append(compute_single_metric(y[m], -sub.mean(1), "auc01"))
                a_md.append(compute_single_metric(y[m], -np.median(sub, 1), "auc01"))
            mn_s.append(np.mean(a_mn)); md_s.append(np.mean(a_md))
        d_mn_all.append(mn_s[1] - mn_s[0]); d_md_all.append(md_s[1] - md_s[0])
        print(f"      {t} ({hlas[m][0]}): Mean {mn_s[0]:.4f}->{mn_s[1]:.4f} ({mn_s[1]-mn_s[0]:+.4f}) | "
              f"Med {md_s[0]:.4f}->{md_s[1]:.4f} ({md_s[1]-md_s[0]:+.4f})")
        if t in ("tcr2", "tcr6"):
            assert mn_s[1] < mn_s[0] - 0.04 and md_s[1] > md_s[0] + 0.04
        elif t in ("tcr3", "tcr5"):
            assert mn_s[1] > mn_s[0] + 0.015
    print(f"      Macro (all 7 TCRs): Mean delta={np.mean(d_mn_all):+.4f} | Med delta={np.mean(d_md_all):+.4f}")

    # 2e. B=10,000 Simultaneous Stratified Paired Bootstrap (Raw, Westfall-Young FWER, Bonferroni, LOTO, Cluster n=7)
    extra_names = [
        "BASE:DP_fix", "BASE:LOTO_C1", "BASE:LOTO_nC",
        "LOTO_ZS:F_bio_AUC01", "LOTO_ZS:F_bio_AUROC", "LOTO_ZS:F_bio_FACE01",
    ]
    all_names = bio_names + extra_names
    all_mat = np.column_stack([bio_mat, sc_dp_fix, sc_loto_c1, sc_loto_nc, oof_bio_01, oof_bio_auc, oof_bio_f01])
    M_all = len(all_names)
    idx_of = {nm: i for i, nm in enumerate(all_names)}

    # Bit-for-bit verification of WeightedROCEngine on actual bootstrap draws with ties across ALL 7 TCRs
    rng_chk = np.random.default_rng(999)
    for t in unique_tcrs:
        m = tcrs == t
        eng = WeightedROCEngine(y[m], all_mat[m])
        i1, i0 = np.where(y[m] == 1)[0], np.where(y[m] == 0)[0]
        bidx = np.r_[rng_chk.choice(i1, len(i1), True), rng_chk.choice(i0, len(i0), True)]
        W = np.bincount(bidx, minlength=m.sum()).astype(np.int32)
        v_auc, v_01 = eng.eval_both(W)
        ref_auc = np.array([compute_single_metric(y[m][bidx], all_mat[m][bidx, j], "auroc") for j in range(M_all)])
        ref_01 = np.array([compute_single_metric(y[m][bidx], all_mat[m][bidx, j], "auc01") for j in range(M_all)])
        assert float(np.max(np.abs(v_auc - ref_auc))) < 1e-13
        assert float(np.max(np.abs(v_01 - ref_01))) < 1e-13

    B = 10000
    rng = np.random.default_rng(2026)

    def run_sim_boot(mask, tag, need_auroc=True):
        t1 = time.time()
        obs_auc = np.zeros(M_all, dtype=np.float64)
        obs_01 = np.zeros(M_all, dtype=np.float64)
        boot_auc = np.zeros((B, M_all), dtype=np.float64) if need_auroc else None
        boot_01 = np.zeros((B, M_all), dtype=np.float64)
        per_t_01 = np.zeros((B, len(unique_tcrs), M_bio), dtype=np.float64)
        for ti, t in enumerate(unique_tcrs):
            m = (tcrs == t) & mask
            nt = int(m.sum())
            eng = WeightedROCEngine(y[m], all_mat[m])
            va0, v00 = eng.eval_both(np.ones(nt, dtype=np.int32))
            obs_auc += va0; obs_01 += v00
            i1, i0 = np.where(y[m] == 1)[0], np.where(y[m] == 0)[0]
            W_batch = np.zeros((B, nt), dtype=np.int32)
            W_batch[:, i1] = rng.multinomial(len(i1), np.full(len(i1), 1.0 / len(i1)), size=B)
            W_batch[:, i0] = rng.multinomial(len(i0), np.full(len(i0), 1.0 / len(i0)), size=B)
            ba, b0 = eng.eval_batch(W_batch, need_auroc=need_auroc)
            if need_auroc:
                boot_auc += ba
            boot_01 += b0
            per_t_01[:, ti, :] = b0[:, :M_bio]
        n_t = float(len(unique_tcrs))
        obs_auc /= n_t; obs_01 /= n_t
        if need_auroc:
            boot_auc /= n_t
        boot_01 /= n_t
        print(f"  [{tag}] B={B} exact simultaneous bootstrap completed in {time.time()-t1:.1f}s")
        return obs_auc, obs_01, boot_auc, boot_01, per_t_01

    print("\n  Selection-Corrected Stratified Paired Bootstrap Tests (B=10,000, two-sided, within TCR x class):")
    _, obs_a01, _, boot_a01, per_t_boot_a01 = run_sim_boot(mask_all, "ALL", need_auroc=False)
    obs_fauc, obs_f01, boot_fauc, boot_f01, _ = run_sim_boot(mask_face, "FACE", need_auroc=True)

    fams = {"F11": orig11_idx, "F242": np.arange(M_bio)}

    def eval_test(obs, boot, cname, bname, use_fams):
        ic, ib = idx_of[cname], idx_of[bname]
        diff = float(obs[ic] - obs[ib])
        db = boot[:, ic] - boot[:, ib]
        lo, hi = np.quantile(db, [0.025, 0.975])
        # Hall-Wilson null-centered two-sided bootstrap p-value (exact M=1 special case of Westfall-Young)
        p_raw = float((1.0 + np.sum(np.abs(db - diff) >= abs(diff))) / (B + 1.0))
        # Uncentered percentile two-sided bootstrap p-value for cross-check
        p_pct = float(min(1.0, 2.0 * min((1.0 + np.sum(db <= 0.0)) / (B + 1.0), (1.0 + np.sum(db >= 0.0)) / (B + 1.0))))
        t_obs = diff / max(float(np.std(db, ddof=1)), 1e-12)
        res = {"diff": diff, "lo": float(lo), "hi": float(hi), "p_raw": p_raw, "p_pct": p_pct, "z": float(t_obs)}
        for fnm, fidx in use_fams.items():
            D_obs = obs[fidx] - obs[ib]
            D_boot = boot[:, fidx] - boot[:, ib:ib + 1]
            D_cent = D_boot - D_obs[None, :]
            SE_f = np.maximum(np.std(D_boot, axis=0, ddof=1), 1e-12)
            max_T = np.max(np.abs(D_cent) / SE_f[None, :], axis=1)
            max_D = np.max(np.abs(D_cent), axis=1)
            res[f"{fnm}_wyt"] = float((1.0 + np.sum(max_T >= abs(t_obs))) / (B + 1.0))
            res[f"{fnm}_wyd"] = float((1.0 + np.sum(max_D >= abs(diff))) / (B + 1.0))
            res[f"{fnm}_bonf"] = float(min(1.0, len(fidx) * p_raw))
        return res

    test_spec = [
        ("ALL AUC0.1", obs_a01, boot_a01, "Med:(CDR3a_P+CDR3b_P)/2", "BASE:LOTO_C1", True, 0.002),
        ("ALL AUC0.1", obs_a01, boot_a01, "Med:(CDR3a_P+CDR3b_P)/2", "BASE:LOTO_nC", True, 0.002),
        ("ALL AUC0.1", obs_a01, boot_a01, "Med:(CDR3a_P+CDR3b_P)/2", "BASE:DP_fix", True, 0.05),
        ("ALL AUC0.1", obs_a01, boot_a01, "Med:(CDR3a_P+CDR3b_P)/2", "Mean:(CDR3a_P+CDR3b_P)/2", True, 0.01),
        ("ALL AUC0.1", obs_a01, boot_a01, "Med:(M_P+CDR3a_P+CDR3b_P)/3", "BASE:LOTO_nC", True, 0.01),
        ("ALL AUC0.1", obs_a01, boot_a01, "Med:(M_P+CDR3a_P+CDR3b_P)/3", "BASE:DP_fix", True, 0.20),
        ("ALL AUC0.1", obs_a01, boot_a01, "Med:CDR3b_P", "Mean:CDR3b_P", True, 0.05),
        ("ALL AUC0.1", obs_a01, boot_a01, "LOTO_ZS:F_bio_AUC01", "BASE:LOTO_C1", False, 0.001),
        ("ALL AUC0.1", obs_a01, boot_a01, "LOTO_ZS:F_bio_AUC01", "BASE:LOTO_nC", False, 0.001),
        ("ALL AUC0.1", obs_a01, boot_a01, "LOTO_ZS:F_bio_AUC01", "BASE:DP_fix", False, 0.01),
        ("ALL AUC0.1", obs_a01, boot_a01, "LOTO_ZS:F_bio_AUC01", "Mean:(CDR3a_P+CDR3b_P)/2", False, 0.001),
        ("ALL AUC0.1", obs_a01, boot_a01, "LOTO_ZS:F_bio_AUROC", "BASE:LOTO_nC", False, 0.01),
        ("FACE AUC0.1", obs_f01, boot_f01, "Med:(CDR3a_P+CDR3b_P)/2", "BASE:LOTO_C1", True, 0.001),
        ("FACE AUC0.1", obs_f01, boot_f01, "Med:(CDR3a_P+CDR3b_P)/2", "BASE:LOTO_nC", True, 0.001),
        ("FACE AUC0.1", obs_f01, boot_f01, "Med:(CDR3a_P+CDR3b_P)/2", "BASE:DP_fix", True, 0.20),
        ("FACE AUC0.1", obs_f01, boot_f01, "Med:(CDR3a_P+CDR3b_P)/2", "Mean:(CDR3a_P+CDR3b_P)/2", True, 0.01),
        ("FACE AUC0.1", obs_f01, boot_f01, "Med:(M_P+CDR3a_P+CDR3b_P)/3", "BASE:LOTO_nC", True, 0.001),
        ("FACE AUC0.1", obs_f01, boot_f01, "Med:CDR3b_P", "Mean:CDR3b_P", True, 0.02),
        ("FACE AUC0.1", obs_f01, boot_f01, "LOTO_ZS:F_bio_AUC01", "BASE:LOTO_C1", False, 0.001),
        ("FACE AUC0.1", obs_f01, boot_f01, "LOTO_ZS:F_bio_AUC01", "BASE:LOTO_nC", False, 0.001),
        ("FACE AUC0.1", obs_f01, boot_f01, "LOTO_ZS:F_bio_AUC01", "BASE:DP_fix", False, 0.02),
        ("FACE AUC0.1", obs_f01, boot_f01, "LOTO_ZS:F_bio_AUROC", "BASE:LOTO_nC", False, 0.001),
        ("FACE AUROC", obs_fauc, boot_fauc, "Med:(CDR3a_P+CDR3b_P)/2", "BASE:LOTO_C1", True, 0.02),
        ("FACE AUROC", obs_fauc, boot_fauc, "Med:(CDR3a_P+CDR3b_P)/2", "BASE:DP_fix", True, 0.02),
        ("FACE AUROC", obs_fauc, boot_fauc, "LOTO_ZS:F_bio_AUC01", "BASE:LOTO_C1", False, 0.01),
        ("FACE AUROC", obs_fauc, boot_fauc, "LOTO_ZS:F_bio_AUC01", "BASE:DP_fix", False, 0.005),
    ]
    for tag, obs, boot, cn, bn, do_fam, p_bound in test_spec:
        r = eval_test(obs, boot, cn, bn, fams if do_fam else {})
        if do_fam:
            print(f"    {tag:11s} | {cn:27s} vs {bn:24s} | d={r['diff']:+.4f} [{r['lo']:+.4f},{r['hi']:+.4f}] "
                  f"p_raw={r['p_raw']:.4f} (pct={r['p_pct']:.4f}) | WY11={r['F11_wyt']:.4f} WY242={r['F242_wyt']:.4f} "
                  f"(WYd242={r['F242_wyd']:.4f}, Bonf11={r['F11_bonf']:.4f}, Bonf242={r['F242_bonf']:.4f})")
            assert r["diff"] > 0.0 and r["lo"] > 0.0 and r["F242_wyt"] <= p_bound
            # Exact monotonicity: centered p_raw (M=1) <= WY11 (M=11) <= WY242 (M=242)
            assert r["p_raw"] <= r["F11_wyt"] + 1e-12 and r["F11_wyt"] <= r["F242_wyt"] + 1e-12
        else:
            print(f"    {tag:11s} | {cn:27s} vs {bn:24s} | d={r['diff']:+.4f} [{r['lo']:+.4f},{r['hi']:+.4f}] "
                  f"p={r['p_raw']:.4f} (pct={r['p_pct']:.4f})")
            assert r["diff"] > 0.0 and r["lo"] > 0.0 and r["p_raw"] <= p_bound

    # Paired-contrast Westfall-Young check across all 36 Med-Mean and 206 (Agg-Mean) feature-matched contrasts
    feat36 = list(E_map.keys()) + ["(" + "+".join(c) + f")/{k}" for k in range(2, 6) for c in combinations(pae5, k)]
    med36_idx = np.array([bio_names.index(f"Med:{f}") for f in feat36])
    mean36_idx = np.array([bio_names.index(f"Mean:{f}") for f in feat36])
    cp_pairs = []
    for f in feat36:
        im = bio_names.index(f"Mean:{f}")
        for ag in ("Best1", "Med", "Boltz(0.5)", "Boltz(1.0)", "Boltz(2.0)"):
            cp_pairs.append((bio_names.index(f"{ag}:{f}"), im))
        if f"JointMed:{f}" in F_bio:
            cp_pairs.append((bio_names.index(f"JointMed:{f}"), im))
    cp_a = np.array([p[0] for p in cp_pairs])
    cp_b = np.array([p[1] for p in cp_pairs])
    print("  Paired-contrast FWER check (all 36 Med-Mean & all 206 Agg-Mean feature-matched contrasts):")
    for tag, obs, boot in (("ALL AUC0.1", obs_a01, boot_a01), ("FACE AUC0.1", obs_f01, boot_f01)):
        for cn, bn in (("Med:(CDR3a_P+CDR3b_P)/2", "Mean:(CDR3a_P+CDR3b_P)/2"), ("Med:CDR3b_P", "Mean:CDR3b_P")):
            ic, ib = idx_of[cn], idx_of[bn]
            t_obs = (obs[ic] - obs[ib]) / max(float(np.std(boot[:, ic] - boot[:, ib], ddof=1)), 1e-12)
            wy_out = {}
            for fnm, a_idx, b_idx in (("Med36", med36_idx, mean36_idx), ("Agg206", cp_a, cp_b)):
                D_obs = obs[a_idx] - obs[b_idx]
                D_boot = boot[:, a_idx] - boot[:, b_idx]
                SE_c = np.maximum(np.std(D_boot, axis=0, ddof=1), 1e-12)
                wy_out[fnm] = float((1.0 + np.sum(np.max(np.abs(D_boot - D_obs[None, :]) / SE_c[None, :], axis=1) >= abs(t_obs))) / (B + 1.0))
            print(f"    {tag:11s} | {cn:24s} vs {bn:24s} | WY_Med36={wy_out['Med36']:.4f} | WY_Agg206={wy_out['Agg206']:.4f}")

    # Nested-reselection bootstrap check (re-selecting inside F242 on every bootstrap draw)
    loto_resel_b = np.zeros(B)
    for ti in range(len(unique_tcrs)):
        tr = [j for j in range(len(unique_tcrs)) if j != ti]
        best_j = np.argmax(per_t_boot_a01[:, tr, :].mean(axis=1), axis=1)
        loto_resel_b += per_t_boot_a01[np.arange(B), ti, best_j]
    loto_resel_b /= len(unique_tcrs)
    print("  Nested-reselection bootstrap check (re-running F242 argmax inside each bootstrap, ALL AUC0.1):")
    for bn in ("BASE:LOTO_C1", "BASE:LOTO_nC", "BASE:DP_fix", "Mean:(CDR3a_P+CDR3b_P)/2"):
        ib = idx_of[bn]
        db = loto_resel_b - boot_a01[:, ib]
        lo, hi = np.quantile(db, [0.025, 0.975])
        p_re = min(1.0, 2.0 * min((1.0 + np.sum(db <= 0.0)) / (B + 1.0), (1.0 + np.sum(db >= 0.0)) / (B + 1.0)))
        print(f"    Reselect-LOTO(F242) vs {bn:24s}: boot_mean={db.mean():+.4f} [{lo:+.4f},{hi:+.4f}], p={p_re:.4f}")

    # Cluster-level (n=7 TCRs) Wilcoxon & exact binomial sign tests
    print("  Cluster-level (n=7 TCRs) two-sided Wilcoxon & Sign tests:")
    for tag, msk, met in (("ALL AUC0.1", mask_all, "auc01"), ("FACE AUC0.1", mask_face, "auc01"), ("FACE AUROC", mask_face, "auroc")):
        for cn, bn in (
            ("Med:CDR3b_P", "Mean:CDR3b_P"),
            ("Med:(CDR3a_P+CDR3b_P)/2", "Mean:(CDR3a_P+CDR3b_P)/2"),
            ("Med:(CDR3a_P+CDR3b_P)/2", "BASE:LOTO_C1"),
            ("Med:(CDR3a_P+CDR3b_P)/2", "BASE:LOTO_nC"),
            ("Med:(CDR3a_P+CDR3b_P)/2", "BASE:DP_fix"),
            ("Med:(M_P+CDR3a_P+CDR3b_P)/3", "BASE:LOTO_nC"),
            ("Med:(M_P+CDR3a_P+CDR3b_P)/3", "BASE:DP_fix"),
            ("LOTO_ZS:F_bio_AUC01", "BASE:LOTO_C1"),
            ("LOTO_ZS:F_bio_AUC01", "BASE:LOTO_nC"),
            ("LOTO_ZS:F_bio_AUC01", "BASE:DP_fix"),
            ("LOTO_ZS:F_bio_AUC01", "Mean:(CDR3a_P+CDR3b_P)/2"),
        ):
            ic, ib = idx_of[cn], idx_of[bn]
            ds = np.array([compute_single_metric(y[(tcrs == t) & msk], all_mat[(tcrs == t) & msk, ic], met) -
                           compute_single_metric(y[(tcrs == t) & msk], all_mat[(tcrs == t) & msk, ib], met) for t in unique_tcrs])
            nz = ds[np.abs(ds) > 1e-12]
            npos = int(np.sum(nz > 0))
            pw = float(wilcoxon(nz, alternative="two-sided")[1]) if len(nz) > 0 else 1.0
            ps = float(binomtest(npos, len(nz), 0.5).pvalue) if len(nz) > 0 else 1.0
            print(f"    {tag:11s} | {cn:24s} vs {bn:24s}: wins={npos}/{len(nz)} | macro={ds.mean():+.4f} | Wilcoxon p={pw:.4f}, Sign p={ps:.4f}")

    # 2f. Positional-Baseline Audit & HLA-B*27:05 (tcr7) Simpson's Paradox
    a02_r_mp, a02_r_pl = [], []
    for t in unique_tcrs:
        mt = tcrs == t
        sc_mpt, sc_plt = -np.median(pae_mp[mt], 1), np.median(plddt_p[mt], 1)
        prs, pms_mp, pms_pl = [], [], []
        for p in ("1", "2", "3", "4", "5", "6", "7", "8", "9"):
            mp = mut_pos[mt] == p
            prs.append(y[mt][mp].mean()); pms_mp.append(sc_mpt[mp].mean()); pms_pl.append(sc_plt[mp].mean())
        if t != "tcr7":
            a02_r_mp.append(float(pearsonr(prs, pms_mp)[0]))
            a02_r_pl.append(float(pearsonr(prs, pms_pl)[0]))
    assert min(a02_r_mp) > 0.15 and min(a02_r_pl) > 0.09

    m7 = tcrs == "tcr7"
    sc_mp7, sc_pl7 = -np.median(pae_mp[m7], 1), np.median(plddt_p[m7], 1)
    pool_mp7, pool_pl7 = compute_metrics(y[m7], sc_mp7)["auroc"], compute_metrics(y[m7], sc_pl7)["auroc"]
    sc_mp7_c, sc_pl7_c = sc_mp7.copy(), sc_pl7.copy()
    for p in sorted(set(mut_pos[m7])):
        mp = mut_pos[m7] == p
        sc_mp7_c[mp] -= np.median(sc_mp7[mp])
        sc_pl7_c[mp] -= np.median(sc_pl7[mp])
    cent_mp7, cent_pl7 = compute_metrics(y[m7], sc_mp7_c)["auroc"], compute_metrics(y[m7], sc_pl7_c)["auroc"]
    wp_mp7, wp_pl7, prs7, pms7_mp, pms7_pl = [], [], [], [], []
    for p in ("1", "2", "3", "4", "5", "6", "7", "8", "9"):
        mp = mut_pos[m7] == p
        prs7.append(y[m7][mp].mean()); pms7_mp.append(sc_mp7[mp].mean()); pms7_pl.append(sc_pl7[mp].mean())
        if 0 < y[m7][mp].sum() < mp.sum():
            wp_mp7.append(compute_metrics(y[m7][mp], sc_mp7[mp])["auroc"])
            wp_pl7.append(compute_metrics(y[m7][mp], sc_pl7[mp])["auroc"])
    r_pos7, r_pos7_pl = float(pearsonr(prs7, pms7_mp)[0]), float(pearsonr(prs7, pms7_pl)[0])
    assert np.mean(wp_mp7) > 0.78 and pool_mp7 < 0.55 and r_pos7 < -0.55 and r_pos7_pl < -0.60
    assert cent_mp7 > pool_mp7 + 0.13 and cent_pl7 > pool_pl7 + 0.13
    print(f"\n  Positional-Baseline Audit: 6 HLA-A*02 TCRs r(M_P)=[{min(a02_r_mp):+.3f},{max(a02_r_mp):+.3f}], "
          f"r(pLDDT_P)=[{min(a02_r_pl):+.3f},{max(a02_r_pl):+.3f}]")
    print(f"  HLA-B*27:05 (tcr7) Simpson's Paradox: M_P within-pos={np.mean(wp_mp7):.4f} (pLDDT={np.mean(wp_pl7):.4f}) "
          f"vs pooled={pool_mp7:.4f} ({pool_pl7:.4f}); r={r_pos7:+.3f}/{r_pos7_pl:+.3f}; "
          f"unsupervised pos-centering lifts pooled to {cent_mp7:.4f} ({cent_pl7:.4f})")

    # 2g. Complete Independent 10-Seed AF3 Out-of-Sample Check (MEL5/MEL8, M5K, TCR1)
    aux = np.load(os.path.join(DATA_DIR, "af3_aux_10seed.npz"), allow_pickle=False)
    mel_y = aux["mel_y"].astype(int)
    mel_tcr = aux["mel_tcr"]
    mel_enf = aux["mel_enf"]
    mel_arr = aux["mel_arr"].astype(np.float64)
    mel_cols = list(aux["mel_cols"])
    e3b_m = mel_arr[:, :, mel_cols.index("avg_pae_interaction_cdr3b_P")]
    e3a_m = mel_arr[:, :, mel_cols.index("avg_pae_interaction_cdr3a_P")]
    emp_m = mel_arr[:, :, mel_cols.index("avg_pae_interaction_M_P")]
    erk_m = mel_arr[:, :, mel_cols.index("af3_ranking")]
    epl_m = mel_arr[:, :, mel_cols.index("avg_plddt_P")]

    bv_mel3b = float(np.mean(e3b_m.reshape(18, 10, 5).mean(2).var(1) / np.maximum(e3b_m.var(1), 1e-12)))
    bv_mel3a = float(np.mean(e3a_m.reshape(18, 10, 5).mean(2).var(1) / np.maximum(e3a_m.var(1), 1e-12)))
    assert 0.74 <= bv_mel3b <= 0.75 and 0.77 <= bv_mel3a <= 0.78

    sm_mel3b = e3b_m.reshape(18, 10, 5).mean(2)
    res_mel = sm_mel3b - np.median(sm_mel3b, axis=1, keepdims=True)
    mel_pos_r5 = float(np.mean(res_mel[mel_y == 1] > 5.0))
    mel_neg_r5 = float(np.mean(res_mel[mel_y == 0] > 5.0))
    assert mel_pos_r5 == 0.0

    mel_scores = {
        "Pretrained enFoldX": mel_enf,
        "Best-1: -CDR3b_P": -e3b_m[np.arange(18), np.argmax(erk_m, 1)],
        "Mean-50: -CDR3b_P": -e3b_m.mean(1),
        "Median-50: -CDR3b_P": -np.median(e3b_m, 1),
        "Mean-50: -(CDR3a_P+CDR3b_P)/2": -0.5 * (e3a_m.mean(1) + e3b_m.mean(1)),
        "Median-50: -(CDR3a_P+CDR3b_P)/2": -0.5 * (np.median(e3a_m, 1) + np.median(e3b_m, 1)),
        "Mean-50: -(M_P+CDR3a_P+CDR3b_P)/3": -(emp_m.mean(1) + e3a_m.mean(1) + e3b_m.mean(1)) / 3.0,
        "Median-50: -(M_P+CDR3a_P+CDR3b_P)/3": -(np.median(emp_m, 1) + np.median(e3a_m, 1) + np.median(e3b_m, 1)) / 3.0,
        "Median-50: +pLDDT_P": np.median(epl_m, 1),
    }
    rng_m = np.random.default_rng(2026)
    i1_m, i0_m = np.where(mel_y == 1)[0], np.where(mel_y == 0)[0]
    B_m = 5000
    b_mel = [np.r_[rng_m.choice(i1_m, len(i1_m), True), rng_m.choice(i0_m, len(i0_m), True)] for _ in range(B_m)]
    r_enf = compute_metrics(mel_y, mel_enf)

    print(f"\n  Independent 10-seed MEL5/MEL8 (n=18: 6 pos, 12 neg; 900 structs; "
          f"between-seed var={100*bv_mel3b:.1f}%/{100*bv_mel3a:.1f}%, Pos seed r>+5A={100*mel_pos_r5:.1f}%, Neg={100*mel_neg_r5:.1f}%):")
    for nm, sc in mel_scores.items():
        rp = compute_metrics(mel_y, sc)
        r5 = compute_metrics(mel_y[mel_tcr == "MEL5"], sc[mel_tcr == "MEL5"])
        r8 = compute_metrics(mel_y[mel_tcr == "MEL8"], sc[mel_tcr == "MEL8"])
        mac_a, mac_01 = 0.5 * (r5["auroc"] + r8["auroc"]), 0.5 * (r5["auc01"] + r8["auc01"])
        if nm != "Pretrained enFoldX":
            diffs = np.array([compute_single_metric(mel_y[ix], sc[ix], "auc01") -
                              compute_single_metric(mel_y[ix], mel_enf[ix], "auc01") for ix in b_mel])
            lo, hi = np.quantile(diffs, [0.025, 0.975])
            pb = min(1.0, 2.0 * min((1.0 + np.sum(diffs <= 0.0)) / (B_m + 1.0), (1.0 + np.sum(diffs >= 0.0)) / (B_m + 1.0)))
            print(f"    {nm:35s} | Pool={rp['auroc']:.4f}/{rp['auc01']:.4f} | Macro={mac_a:.4f}/{mac_01:.4f} "
                  f"| vs enFoldX Pool0.1={rp['auc01']-r_enf['auc01']:+.4f} [{lo:+.4f},{hi:+.4f}] p={pb:.4f}")
        else:
            print(f"    {nm:35s} | Pool={rp['auroc']:.4f}/{rp['auc01']:.4f} | Macro={mac_a:.4f}/{mac_01:.4f}")
    # Assert honest MEL5/MEL8 facts: headline Med_3ab does NOT beat enFoldX or Mean_3ab on MEL5/8
    assert compute_metrics(mel_y, mel_scores["Median-50: -(CDR3a_P+CDR3b_P)/2"])["auc01"] < r_enf["auc01"]
    assert abs(compute_metrics(mel_y, mel_scores["Median-50: -(CDR3a_P+CDR3b_P)/2"])["auc01"] -
               compute_metrics(mel_y, mel_scores["Mean-50: -(CDR3a_P+CDR3b_P)/2"])["auc01"]) < 1e-12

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
    print(f"  10-seed M5K non-cognate (50 structs): between-seed var={100*m5k_bv:.1f}%-{100*m5k_bv_am:.1f}% | "
          f"mean={m5k_3b.mean():.2f}A vs median={np.median(m5k_3b):.2f}A (shift={m5k_shift:+.2f}A)")
    print(f"  10-seed TCR1 examples (150 structs): between-seed var={100*min(t1_bvs):.1f}%-{100*max(t1_bvs):.1f}% | "
          f"median CDR3b_P: V3L={t1_meds['V3L']:.2f}A < V3={t1_meds['V3']:.2f}A < V3E={t1_meds['V3E']:.2f}A")


# ==========================================================================
# CHECK 3: Sequence / Contact-Matrix Cross-Allele Audit (TACO + PDB 316 + IMMREP25/23 + VDJdb)
# ==========================================================================
def verify_sequence_and_contact(imm25, imm23, vdj_s1, bg_peps):
    print("\n" + "=" * 78)
    print("CHECK 3: TACO CROSS-ALLELE COLLAPSE, PDB-316 FALSIFICATION & VDJdb BOTTLENECK")
    print("=" * 78)
    with open(os.path.join(DATA_DIR, "taco_model.json")) as f:
        taco = json.load(f)
    ALPH = taco["alphabet"]
    AA_I = {a: i for i, a in enumerate(ALPH)}

    pot = np.load(os.path.join(DATA_DIR, "potentials_and_pdb.npz"), allow_pickle=False)
    M_MJ, M_BT, M_TCRen, M_TCRen2 = pot["M_MJ"], pot["M_BT"], pot["M_TCRen"], pot["M_TCRen2"]
    pdb_cats, pdb_counts = list(pot["pdb_cats"]), pot["pdb_counts"]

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

    loop_T25 = {ln: encode_loop_tensor([r[ln] for r in imm25], geo, 9) for ln, geo in taco["loops"].items()}
    P25 = np.zeros((len(imm25), 9, 20), dtype=float)
    for k, r in enumerate(imm25):
        for p, ch in enumerate(r["peptide"]):
            P25[k, p, AA_I[ch]] = 1.0
    S_cdr3_25 = loop_T25["cdr3a"] + loop_T25["cdr3b"]
    w_cdr3 = taco_surf["cdr3"][1]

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
    assert all(len(r["peptide"]) == 9 for r in imm25)
    a02_tcrs = {(r["cdr3a"], r["cdr3b"]) for r in imm25 if "A*02" in r["hla"]}
    b40_tcrs = {(r["cdr3a"], r["cdr3b"]) for r in imm25 if "B*40" in r["hla"]}
    assert len(a02_tcrs) == 500 and len(b40_tcrs) == 500 and len(a02_tcrs & b40_tcrs) == 0
    assert all(p[1] == "E" for p in b40_peps) and all(p[1] != "E" for p in a02_peps)
    p2_bg_hyd = sum(p[1] in "LMVI" for p in bg_peps) / len(bg_peps)
    p2_bg_glu = sum(p[1] == "E" for p in bg_peps) / len(bg_peps)
    print(f"  IMMREP25 background control: 100% 9-mers, 500+500 disjoint TCRs, "
          f"P2=Glu in 10/10 B*40 vs 0/10 A*02; VDJdb-BG P2={100*p2_bg_hyd:.1f}% L/M/V/I vs {100*p2_bg_glu:.1f}% E")

    U3, sv3, Vt3 = np.linalg.svd(taco_surf["cdr3"][0])
    M_c3_r1 = (U3[:, :1] * sv3[:1]) @ Vt3[:1, :]

    print("\n  IMMREP25 Cross-Allele Audit (10 HLA-A*02:01 vs 10 unseen HLA-B*40:01; two-sided p):")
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

    assert imm25_res["TACO Full (5 surfaces, 2019p)"][0] > 0.67 and imm25_res["TACO Full (5 surfaces, 2019p)"][1] < 0.53
    assert imm25_res["TACO Full (5 surfaces, 2019p)"][4] < 0.005
    assert imm25_res["TACO cdr2b only (400p)"][0] > 0.61 and abs(imm25_res["TACO cdr2b only (400p)"][1] - 0.5) < 0.01
    assert imm25_res["TACO cdr2b only (400p)"][4] < 0.01
    assert imm25_res["ZS Coulomb (-q_i q_j) [raw, 0p]"][1] > imm25_res["TACO Full (5 surfaces, 2019p)"][1]
    assert imm25_res["ZS MJ1996 [indZ clean-VDJdb, 0p]"][0] - imm25_res["ZS MJ1996 [raw, 0p]"][0] > 0.035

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
    taco_p18_a01 = np.array([compute_metrics(y25[p25 == p], sc_taco_full[p25 == p])["auc01"] for p in priv_a02])
    taco_p18_b01 = np.array([compute_metrics(y25[p25 == p], sc_taco_full[p25 == p])["auc01"] for p in priv_b40])
    _, p_taco18_01 = mannwhitneyu(taco_p18_a01, taco_p18_b01, alternative="two-sided")
    assert taco_p18_b.mean() - taco_p18_a.mean() < -0.15 and p_taco18 < 0.002
    print(f"  IMMREP25 #1 AF3 ({top1['model']}, 18p={af3_all18:.4f}) symmetry (AUC0.1): A*02(8p)={af3_a02.mean():.4f} vs B*40(10p)={af3_b40.mean():.4f} "
          f"(diff={af3_b40.mean()-af3_a02.mean():+.4f}, MW p={p_af3:.3f})")
    print(f"  Apples-to-apples TACO Full on same 18 private epitopes: AUROC A*02(8p)={taco_p18_a.mean():.4f} vs B*40(10p)={taco_p18_b.mean():.4f} "
          f"(drop={taco_p18_b.mean()-taco_p18_a.mean():+.4f}, MW p={p_taco18:.4f}); "
          f"AUC0.1 A*02={taco_p18_a01.mean():.4f} vs B*40={taco_p18_b01.mean():.4f} (drop={taco_p18_b01.mean()-taco_p18_a01.mean():+.4f}, MW p={p_taco18_01:.4f})")

    # IMMREP23 cross-HLA audit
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

    # Clean zero-leakage VDJdb-2026 (s>=1) open-data sample-complexity bottleneck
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

    v9, v400, vcoul = eval_all20_full(M9), eval_all20_full(M400), eval_all20_full(M_COUL)
    assert vcoul[0] > v400[0] and vcoul[0] > v9[0] and vcoul[1] > v400[1] and vcoul[1] > v9[1]
    print("  Clean VDJdb-2026 (s>=1, n=1,884) transfer to IMMREP25 (two-sided p):")
    print(f"    Phys9   | ALL20={v9[0]:.4f} (0.1={v9[1]:.4f}) | A*02={v9[2]:.4f} (p={v9[4]:.4f}, 0.1={v9[3]:.4f}) | "
          f"B*40={v9[5]:.4f} (p={v9[7]:.4f}, 0.1={v9[6]:.4f}) | drop={v9[5]-v9[2]:+.4f} (MW p={v9[8]:.4f})")
    print(f"    Full400 | ALL20={v400[0]:.4f} (0.1={v400[1]:.4f}) | A*02={v400[2]:.4f} (p={v400[4]:.4f}, 0.1={v400[3]:.4f}) | "
          f"B*40={v400[5]:.4f} (p={v400[7]:.4f}, 0.1={v400[6]:.4f}) | drop={v400[5]-v400[2]:+.4f} (MW p={v400[8]:.4f})")

    # 8 Mutational scan datasets (9,911 rows)
    with gzip.open(os.path.join(DATA_DIR, "mutational_scan_datasets.csv.gz"), "rt") as f:
        ms_rows = list(csv.DictReader(f))
    assert len(ms_rows) == 9911
    ms_clean = [
        {"cdr3a": r["TRA_CDR3"], "cdr3b": r["TRB_CDR3"], "peptide": r["peptide"],
         "dataset": r["dataset"], "tcr": r["TCR_name"],
         "y": 1 if r["label"].lower() in ("true", "1") else 0}
        for r in ms_rows
    ]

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
        ds_arr = np.array([r["dataset"] for r in ms_clean])
        y_arr = np.array([r["y"] for r in ms_clean])
        ds_aucs = [compute_metrics(y_arr[ds_arr == ds], sc[ds_arr == ds])["auroc"] for ds in sorted(set(ds_arr))]
        return float(np.mean(ds_aucs)), len(ds_aucs)

    m_taco3, nds = eval_mut8(taco_surf["cdr3"][0])
    m_mj_dc, _ = eval_mut8(dcenter(M_MJ))
    m_bt_dc, _ = eval_mut8(dcenter(M_BT))
    m_coul, _ = eval_mut8(M_COUL)
    assert nds == 8 and max(m_taco3, m_mj_dc, m_bt_dc, m_coul) < 0.56
    print(f"  8 Mutational Scan Datasets (n={len(ms_clean)}): additive CDR3 macro-AUROC: "
          f"TACO_CDR3={m_taco3:.4f}, MJ1996(dc)={m_mj_dc:.4f}, BT1999(dc)={m_bt_dc:.4f}, Coulomb={m_coul:.4f}")


def main():
    t0 = time.time()
    imm25, imm23, vdj_s1, bg_peps = verify_zero_leakage()
    verify_theorem1()
    verify_af3_ensembles()
    verify_sequence_and_contact(imm25, imm23, vdj_s1, bg_peps)
    elapsed = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.1f}s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
