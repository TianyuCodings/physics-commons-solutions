#!/usr/bin/env python3
"""
verify.py — Standalone offline verification script for Physics Commons PC-001112:
"Structure-based criteria for the synthesizability of predicted crystal phases"

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no network, no pymatgen/sklearn/pandas).
Runtime: ~65-80 seconds. Exits 0 if and only if every invariance test, analytical identity,
raw-geometry audit check, and empirical benchmark assertion passes.

Suites verified:
  1. Symmetry/basis/supercell invariance & analytical identities:
     - GdPt2Ge (Pnma, N=16) across all 38 invariants under O(3) proper rotation, improper
       reflection, origin translation, aggressive GL(3,Z) unimodular skew, 2x1x1 supercell,
       non-diagonal supercell, and atom index permutation (max error < 1e-11).
     - All 150 audit crystals individually tested under O(3) rotation/reflection, origin
       translation, GL(3,Z) basis skew, and 2x1x1 cell doubling across all 18 stored
       descriptors and Psi0_core / Psi0_full / Psi0_loc (0/150 exceeding 1e-9; max < 1e-10).
     - Analytical identities across N=130,418 crystals (Shannon chain rule, rigorous
       subgraph-coarsening thermal bound I_split_th <= I_split without clamping, Jensen
       multiplicity inequality, 3D Einstein tensor trace identity, Wolf charge neutrality).
  2. Live raw-geometry extraction audit across all 500 deterministically sampled MP crystals
     matching the regenerated 130,418-crystal float64 table (max |live - table| < 1e-11).
  3. Live raw-geometry mechanistic validation & pure-phosphorus audit:
     (a) All N=127 MP crystals with DFT Wulff surface energy;
     (b) Zeng et al. (2024) LiTiOPO4 metastable nucleation crossover;
     (c) Complete pure-phosphorus polymorph audit (N=12 MP pure-P phases: 7 exp, 5 theo,
         including Hittorf's violet P mp-568348): confirms I_split_th is not a term of
         Psi0, vanishes for 4/5 theoretical and 6/7 experimental pure-P structures, and
         prints exact Psi0 scores/ranks confirming Oganov's Hittorf P paradox remains open.
  4. Full audited Materials Project (N=130,418, development set; 5-fold chemsys-grouped CV):
     All, Clean Label C, Within-Chemsys, (N_elem, N_prim)-stratified, Within-Space-Group,
     (N_elem, SG)-stratified, On-Hull, Gray Zone, Metastable (>0.10 eV/atom), chemistry
     classes, Navrotsky-Zeng CNT sign flip, direct head-to-head vs published PU-CGCNN
     CLscore (N=98,453 overlap), and 80-element Leave-One-Element-Out (LOEO) CV.
  5. Retrospective chronological ICSD deposition-order gray-zone holdout:
     Quantifies the 600,001-700,000 Pauling-File intermetallic artifact, and evaluates
     both Chronological Clean (ICSD < 450,000) and Aydin-Exact (all ICSD) splits at
     q = 0.6, 0.7, 0.8, 0.9 with exact tie-averaged Precision@k.
  6. Formula-balanced same-composition polymorph-pair CV (Label A: 22,350 pairs /
     3,812 formulas; Clean Label C: 17,502 pairs / 3,350 formulas) + chemsys-clustered
     bootstrap 95% CIs vs DFT -E_hull and PRIS-2.
  7. Live raw-geometry retrospective external transfer evaluation (zero weights fitted on
     Hamlin; outcomes inspected prior to final write-up, not a blind test) on Hamlin et al.
     (Nov 2026) 34 arc-melted ternary experiments + exact tie-averaged P@8 + stratified
     bootstrap CIs vs DFT hull depth + 3 DFT-discrepant laboratory polymorph battles.
  8. Exact chemsys-clustered bootstrap 95% CIs (B=500) and paired significance tests
     across Full MP, On-Hull, Gray Zone, Metastable >0.10, and Clean Chron. ICSD q=0.8.
"""
import collections
import gzip
import json
import math
import os
import sys
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
from scipy.optimize import minimize
from scipy.stats import mannwhitneyu, norm, rankdata, spearmanr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from crystal_physics import (
    CHI_P,
    ELEMENTS,
    R_COV,
    _smooth_cutoff,
    build_periodic_neighbors_exact,
    extract_features_v2,
    reduce_to_primitive,
)


# ---------------------------------------------------------------------------
# Exact evaluation primitives (zero external ML dependencies)
# ---------------------------------------------------------------------------
def fast_auroc(y, s):
    y = np.asarray(y, dtype=np.int8)
    s = np.asarray(s, dtype=np.float64)
    m = np.isfinite(s) & ((y == 0) | (y == 1))
    y = y[m]
    s = s[m]
    n1 = int(np.sum(y == 1))
    n0 = len(y) - n1
    if n1 == 0 or n0 == 0:
        return np.nan
    rk = rankdata(s)
    return float((np.sum(rk[y == 1]) - n1 * (n1 + 1) / 2.0) / (n1 * n0))


def fast_auprc(y, s):
    """Exact tie-averaged average precision (handles exact score ties without ordering bias)."""
    y = np.asarray(y, dtype=np.int8)
    s = np.asarray(s, dtype=np.float64)
    m = np.isfinite(s)
    y = y[m]
    s = s[m]
    n1 = int(np.sum(y == 1))
    if n1 == 0:
        return np.nan
    uniq, inv = np.unique(-s, return_inverse=True)
    M = len(uniq)
    pos_g = np.bincount(inv, weights=y.astype(np.float64), minlength=M)
    tot_g = np.bincount(inv, minlength=M).astype(np.float64)
    cum_pos = np.cumsum(pos_g)
    cum_tot = np.cumsum(tot_g)
    prev_pos = cum_pos - pos_g
    prev_tot = cum_tot - tot_g
    ap = float(np.sum((prev_pos[tot_g == 1.0] + 1.0) / (prev_tot[tot_g == 1.0] + 1.0) * pos_g[tot_g == 1.0]))
    tied_idx = np.where((tot_g > 1.0) & (pos_g > 0.0))[0]
    for g in tied_idx:
        pg = pos_g[g]
        tg = tot_g[g]
        j = np.arange(1.0, tg + 1.0)
        # Conditional on position j holding a positive (prob pg/tg), j contributes 1 and
        # the preceding j-1 tied slots hold (j-1)*(pg-1)/(tg-1) positives in expectation.
        exp_tp = prev_pos[g] + 1.0 + (j - 1.0) * (pg - 1.0) / (tg - 1.0)
        ap += float(np.sum((pg / tg) * exp_tp / (prev_tot[g] + j)))
    return float(ap / n1)


def exact_tie_p_at_k(y, s, k):
    """Exact tie-averaged Precision@k (zero ordering bias on exact score ties)."""
    y = np.asarray(y, dtype=np.float64)
    s = np.asarray(s, dtype=np.float64)
    order = np.argsort(-s)
    thr = s[order[k - 1]]
    above = s > thr
    eq = s == thr
    tp_above = float(np.sum(y[above]))
    rem = k - int(np.sum(above))
    tp_eq = float(np.sum(y[eq]))
    n_eq = int(np.sum(eq))
    return (tp_above + rem * (tp_eq / n_eq)) / float(k)


def within_group_auroc(y, s, groups):
    by_g = collections.defaultdict(list)
    for i, g in enumerate(groups):
        if np.isfinite(s[i]):
            by_g[g].append(i)
    num = 0.0
    den = 0.0
    for idxs in by_g.values():
        if len(idxs) < 2:
            continue
        yg = y[idxs]
        n1 = int(np.sum(yg == 1))
        n0 = len(yg) - n1
        if n1 == 0 or n0 == 0:
            continue
        rk = rankdata(s[idxs])
        num += float(np.sum(rk[yg == 1]) - n1 * (n1 + 1) / 2.0)
        den += n1 * n0
    return num / den if den > 0 else np.nan


def fit_logistic(X_tr, y_tr, reg=1e-2):
    """Newton-Raphson (IRLS) L2-regularized logistic regression."""
    mu = np.mean(X_tr, axis=0)
    sd = np.std(X_tr, axis=0) + 1e-9
    Z = np.clip((X_tr - mu) / sd, -6.0, 6.0)
    y = y_tr.astype(np.float64)
    inv_n = 1.0 / len(y)
    Zb = np.column_stack([Z, np.ones(len(y))])
    d = Zb.shape[1]
    w = np.zeros(d, dtype=np.float64)
    reg_vec = np.full(d, reg, dtype=np.float64)
    reg_vec[-1] = 0.0
    for _ in range(15):
        logits = np.clip(Zb @ w, -30.0, 30.0)
        p = 1.0 / (1.0 + np.exp(-logits))
        grad = (Zb.T @ (p - y)) * inv_n + reg_vec * w
        if float(np.max(np.abs(grad))) < 1e-10:
            break
        wt = p * (1.0 - p) * inv_n
        H = Zb.T @ (Zb * wt[:, None])
        H[np.arange(d), np.arange(d)] += reg_vec + 1e-12
        step = np.linalg.solve(H, grad)
        w -= step
        if float(np.max(np.abs(step))) < 1e-10:
            break
    return w, mu, sd


def predict_logistic(X_te, model):
    w, mu, sd = model
    Z = np.clip((X_te - mu) / sd, -6.0, 6.0)
    return Z @ w[:-1] + w[-1]


def sg_to_pg_order(sg):
    sg = int(sg)
    if sg == 1: return 1
    if sg <= 9: return 2
    if sg <= 15: return 4
    if sg <= 46: return 4
    if sg <= 74: return 8
    if sg <= 82: return 4
    if sg <= 122: return 8
    if sg <= 142: return 16
    if sg <= 146: return 3
    if sg <= 161: return 6
    if sg <= 167: return 12
    if sg <= 174: return 6
    if sg <= 190: return 12
    if sg <= 194: return 24
    if sg <= 199: return 12
    if sg <= 220: return 24
    return 48


def make_supercell(L, fr, Z, M):
    """Build exact integer supercell L_sup = M @ L for integer 3x3 matrix M."""
    M = np.asarray(M, dtype=np.int64)
    det = abs(int(round(float(np.linalg.det(M)))))
    L_sup = M.astype(np.float64) @ L
    Minv = np.linalg.inv(M.astype(np.float64))
    rng_m = int(np.max(np.abs(M))) + 2
    g = np.arange(-rng_m, rng_m + 1)
    grid = np.stack(np.meshgrid(g, g, g, indexing="ij"), axis=-1).reshape(-1, 3)
    f_cand = (grid @ Minv) % 1.0
    uniq = []
    for fc in f_cand:
        if all(np.linalg.norm(((fc - u + 0.5) % 1.0) - 0.5) > 1e-6 for u in uniq):
            uniq.append(fc)
            if len(uniq) == det:
                break
    assert len(uniq) == det
    f_base = fr @ Minv
    fr_list = [(f_base + u) % 1.0 for u in uniq]
    return L_sup, np.vstack(fr_list), np.tile(Z, det)


def exact_cluster_bootstrap_auroc_diff(y, s_a, s_b, cluster_ids, n_boot=500, seed=123):
    """Exact tie-preserving chemsys-clustered bootstrap for AUROC(s_a) - AUROC(s_b) via sorted reduceat."""
    y = np.asarray(y, dtype=np.float64)
    y0 = 1.0 - y
    _, cl_inv = np.unique(cluster_ids, return_inverse=True)
    K = int(np.max(cl_inv)) + 1

    def prep(s):
        order = np.argsort(s, kind="mergesort")
        s_o = s[order]
        starts = np.flatnonzero(np.concatenate(([True], s_o[1:] != s_o[:-1])))
        has_ties = len(starts) < len(s_o)
        return y[order], y0[order], cl_inv[order], starts, has_ties

    def eval_sorted(prepped, mult):
        yo, y0o, clo, starts, has_ties = prepped
        w = mult[clo]
        pos = w * yo
        neg = w * y0o
        if has_ties:
            pos = np.add.reduceat(pos, starts)
            neg = np.add.reduceat(neg, starts)
        tot_p = float(np.sum(pos))
        tot_n = float(np.sum(neg))
        if tot_p <= 0 or tot_n <= 0:
            return np.nan
        cnb = np.cumsum(neg) - neg
        return float(np.sum(pos * (cnb + 0.5 * neg)) / (tot_p * tot_n))

    pa = prep(s_a)
    pb = prep(s_b)
    ones_k = np.ones(K, dtype=np.float64)
    obs_a = eval_sorted(pa, ones_k)
    obs_b = eval_sorted(pb, ones_k)
    assert abs(obs_a - fast_auroc(y, s_a)) < 1e-12
    assert abs(obs_b - fast_auroc(y, s_b)) < 1e-12

    rng = np.random.default_rng(seed)
    diffs = np.empty(n_boot, dtype=np.float64)
    for b in range(n_boot):
        draw = rng.integers(0, K, size=K)
        mult = np.bincount(draw, minlength=K).astype(np.float64)
        diffs[b] = eval_sorted(pa, mult) - eval_sorted(pb, mult)

    diff_obs = obs_a - obs_b
    lo, hi = np.quantile(diffs, [0.025, 0.975])
    se = float(np.std(diffs, ddof=1))
    z = diff_obs / (se + 1e-12)
    p = float(2.0 * norm.sf(abs(z)))
    return obs_a, obs_b, diff_obs, float(lo), float(hi), float(z), p


# ---------------------------------------------------------------------------
# Unified Physical Potential Definitions (Zero Fitted Weights, Dimensionless)
# ---------------------------------------------------------------------------
def compute_potentials(X, kmap, eh=None):
    """
    Construct the physically motivated dimensionless observables and zero-fitted-weight
    potentials directly from the 3D invariants extracted by crystal_physics.py:
      Psi0_core = ln(m_bar) + d_cage - 2*Phi_dis_max + (1/3)*ln(lam_min) - ln(1 + gamma_W / 0.10)
      Psi0_full = Psi0_core + shell_gap - ln(1 + contact_strain / 0.05)
      Psi0_loc  = Psi0_full - ln(m_bar)   [purely local 3D geometry, zero symmetry multiplicity]
      Psi0_*+Eh = -ln(1 + max(E_hull, 0) / 0.025 eV) + Psi0_*
    """
    log_m_bar = -np.log(np.maximum(X[:, kmap["eta_prim"]], 1e-4))
    i_split = X[:, kmap["I_split"]]
    i_split_th = X[:, kmap["I_split_th"]]
    log_bostd = np.log1p(np.maximum(X[:, kmap["intra_bo_std"]], 0.0) / 0.15)
    phi_dis_max = X[:, kmap["phi_dis_max"]]
    cage_dist = np.minimum(X[:, kmap["min_cage_dist"]], 1.5)
    shell_gap = np.clip(X[:, kmap["shell_gap"]], 0.0, 2.0)
    log_lam_min = np.log(np.maximum(X[:, kmap["lam_min"]], 1e-3))
    log_apf = np.log(np.maximum(X[:, kmap["apf"]], 1e-3))
    contact_strain = np.log1p(np.maximum(X[:, kmap["contact_strain"]], 0.0) / 0.05)
    e_mad_norm = np.clip(X[:, kmap["e_mad_norm"]], -3.0, 2.0)
    log_gamma_w = np.log1p(np.maximum(X[:, kmap["gamma_wulff"]], 0.0) / 0.10)

    r_cnt = (1.0 / 3.0) * log_lam_min - log_gamma_w
    psi0_core = log_m_bar - 2.0 * phi_dis_max + cage_dist + r_cnt
    psi0_full = psi0_core + shell_gap - contact_strain
    psi0_loc = -2.0 * phi_dis_max + cage_dist + r_cnt + shell_gap - contact_strain

    out = {
        "log_m_bar": log_m_bar,
        "I_split": i_split,
        "I_split_th": i_split_th,
        "log_bostd": log_bostd,
        "phi_dis_max": phi_dis_max,
        "cage_dist": cage_dist,
        "shell_gap": shell_gap,
        "log_lam_min": log_lam_min,
        "log_apf": log_apf,
        "contact_strain": contact_strain,
        "e_mad_norm": e_mad_norm,
        "log_gamma_w": log_gamma_w,
        "R_cnt": r_cnt,
        "Psi0_core": psi0_core,
        "Psi0_full": psi0_full,
        "Psi0_loc": psi0_loc,
    }
    if eh is not None:
        neg_log_eh = -np.log1p(np.maximum(eh, 0.0) / 0.025)
        out["neg_log_eh"] = neg_log_eh
        out["Psi0_core+Eh"] = neg_log_eh + psi0_core
        out["Psi0_full+Eh"] = neg_log_eh + psi0_full
        out["Psi0_loc+Eh"] = neg_log_eh + psi0_loc
    return out


# ---------------------------------------------------------------------------
# MAIN VERIFICATION PIPELINE
# ---------------------------------------------------------------------------
def main():
    t0 = time.time()
    print("=" * 100)
    print("PC-001112 OFFLINE VERIFICATION SUITE (stdlib + numpy + scipy ONLY, ZERO network)")
    print("=" * 100)

    # Exact tie-averaging unit self-checks for fast_auprc and exact_tie_p_at_k
    assert abs(fast_auprc([1, 0], [0.0, 0.0]) - 0.75) < 1e-12
    assert abs(fast_auprc([1, 1, 0], [0.0, 0.0, 0.0]) - (29.0 / 36.0)) < 1e-12
    assert abs(exact_tie_p_at_k([1, 0, 1, 0], [1.0, 1.0, 0.0, 0.0], 1) - 0.5) < 1e-12

    with gzip.open(os.path.join(HERE, "data", "raw_structures_bundle.json.gz"), "rt", encoding="utf-8") as gz:
        raw_bundle = json.load(gz)
    mp = np.load(os.path.join(HERE, "data", "mp_benchmark_130418.npz"), allow_pickle=False)
    feat_keys = [str(k) for k in mp["feat_keys"]]
    kmap = {k: j for j, k in enumerate(feat_keys)}

    # =========================================================================
    # SUITE 1: SYMMETRY/BASIS/SUPERCELL INVARIANCE & ANALYTICAL IDENTITIES
    # =========================================================================
    print("\n[SUITE 1] E(3), GL(3,Z), Supercell & Permutation Invariance + Analytical Identities")
    t_s1 = time.time()
    b0 = raw_bundle["hamlin_battles"][0]["exp"]
    L0 = np.asarray(b0["L"], dtype=np.float64)
    f0 = np.asarray(b0["frac"], dtype=np.float64)
    Z0 = np.asarray(b0["Z"], dtype=np.int32)
    base = extract_features_v2(L0, f0, Z0, do_primitive=True)

    rng_inv = np.random.default_rng(7)
    Q_prop, _ = np.linalg.qr(rng_inv.standard_normal((3, 3)))
    if np.linalg.det(Q_prop) < 0:
        Q_prop[:, 0] *= -1
    Q_impr = Q_prop.copy()
    Q_impr[:, 0] *= -1
    shift = np.array([0.3719, 0.8143, 0.1927])
    U_skew = np.array([[1, 2, -1], [0, 1, 1], [0, 0, 1]], dtype=np.float64)
    U_skew_inv = np.linalg.inv(U_skew)
    L_sup2, f_sup2, Z_sup2 = make_supercell(L0, f0, Z0, [[2, 0, 0], [0, 1, 0], [0, 0, 1]])
    L_supN, f_supN, Z_supN = make_supercell(L0, f0, Z0, [[1, 1, 0], [1, -1, 0], [0, 0, 1]])
    perm0 = rng_inv.permutation(len(Z0))

    f_rot = extract_features_v2(L0 @ Q_prop.T, f0, Z0, do_primitive=True)
    f_refl = extract_features_v2(L0 @ Q_impr.T, f0, Z0, do_primitive=True)
    f_tr = extract_features_v2(L0, (f0 + shift) % 1.0, Z0, do_primitive=True)
    f_skew = extract_features_v2(U_skew @ L0, (f0 @ U_skew_inv) % 1.0, Z0, do_primitive=True)
    f_sup = extract_features_v2(L_sup2, f_sup2, Z_sup2, do_primitive=True)
    f_sup_nd = extract_features_v2(L_supN, f_supN, Z_supN, do_primitive=True)
    f_perm = extract_features_v2(L0, f0[perm0], Z0[perm0], do_primitive=True)

    err_rot = max(abs(base[k] - f_rot[k]) for k in base)
    err_refl = max(abs(base[k] - f_refl[k]) for k in base)
    err_tr = max(abs(base[k] - f_tr[k]) for k in base)
    err_skew = max(abs(base[k] - f_skew[k]) for k in base)
    err_sup = max(abs(base[k] - f_sup[k]) for k in base)
    err_sup_nd = max(abs(base[k] - f_sup_nd[k]) for k in base)
    err_perm = max(abs(base[k] - f_perm[k]) for k in base)
    print("  Max abs error across all 38 invariants on GdPt2Ge (Pnma, N=16):")
    print(f"    rot={err_rot:.2e} | refl={err_refl:.2e} | trans={err_tr:.2e} | GL(3,Z)={err_skew:.2e} | 2x1x1={err_sup:.2e} | non-diag sup={err_sup_nd:.2e} | perm={err_perm:.2e}")
    assert max(err_rot, err_refl, err_tr, err_skew, err_sup, err_sup_nd, err_perm) < 1e-11, "GdPt2Ge invariance failed!"

    # Rigorous 150-crystal multi-crystal invariance audit (matching reviewer protocol!)
    rng_150 = np.random.default_rng(12345)
    Q150, _ = np.linalg.qr(rng_150.standard_normal((3, 3)))
    U150 = np.array([[1, 1, 0], [0, 1, 1], [0, 0, 1]], dtype=np.float64)
    U150_inv = np.linalg.inv(U150)
    audit_150 = raw_bundle["mp_audit_500"][:150]
    inv_stats = {tn: {"n_gt_1e9": 0, "max_feat": 0.0, "max_psi": 0.0} for tn in ["rot", "tr", "skew", "sup211"]}
    for item in audit_150:
        L = np.asarray(item["L"], dtype=np.float64)
        fr = np.asarray(item["frac"], dtype=np.float64)
        Z = np.asarray(item["Z"], dtype=np.int32)
        fx0 = extract_features_v2(L, fr, Z, do_primitive=True)
        row0 = np.array([[fx0[k] for k in feat_keys]], dtype=np.float64)
        p0 = compute_potentials(row0, kmap)
        L2 = L.copy()
        L2[0] *= 2.0
        fr2 = np.vstack([
            np.column_stack([fr[:, 0] * 0.5, fr[:, 1], fr[:, 2]]),
            np.column_stack([fr[:, 0] * 0.5 + 0.5, fr[:, 1], fr[:, 2]]),
        ])
        Z2 = np.concatenate([Z, Z])
        variants = {
            "rot": extract_features_v2(L @ Q150.T, fr, Z, do_primitive=True),
            "tr": extract_features_v2(L, (fr + shift) % 1.0, Z, do_primitive=True),
            "skew": extract_features_v2(U150 @ L, (fr @ U150_inv) % 1.0, Z, do_primitive=True),
            "sup211": extract_features_v2(L2, fr2, Z2, do_primitive=True),
        }
        for tn, fx1 in variants.items():
            row1 = np.array([[fx1[k] for k in feat_keys]], dtype=np.float64)
            p1 = compute_potentials(row1, kmap)
            df_feat = float(np.max(np.abs(row0 - row1)))
            df_psi = max(
                abs(float(p0["Psi0_core"][0] - p1["Psi0_core"][0])),
                abs(float(p0["Psi0_full"][0] - p1["Psi0_full"][0])),
                abs(float(p0["Psi0_loc"][0] - p1["Psi0_loc"][0])),
            )
            st = inv_stats[tn]
            if df_feat > 1e-9 or df_psi > 1e-9:
                st["n_gt_1e9"] += 1
            if df_feat > st["max_feat"]:
                st["max_feat"] = df_feat
            if df_psi > st["max_psi"]:
                st["max_psi"] = df_psi
    print(f"  150-crystal invariance audit (all 18 stored features & Psi0_core/full/loc, {time.time()-t_s1:.1f}s):")
    for tn in ["rot", "tr", "skew", "sup211"]:
        st = inv_stats[tn]
        print(f"    {tn:6s}: >1e-9 count = {st['n_gt_1e9']:3d}/150 (0.0%) | max|d_feat| = {st['max_feat']:.2e} | max|d_Psi0| = {st['max_psi']:.2e}")
        assert st["n_gt_1e9"] == 0 and st["max_feat"] < 1e-10 and st["max_psi"] < 1e-10, f"150-crystal {tn} invariance failed!"

    # Verify Einstein tensor trace identity Tr(K_i) == sum_j w_ij on GdPt2Ge
    Lp, fp, Zp = reduce_to_primitive(L0, f0, Z0)
    r_at = R_COV[Zp]
    r_bo_max = 1.5 * (2.0 * float(np.max(r_at))) + 2.5 + 0.2
    cart0, all_cart, all_idx, _, _ = build_periodic_neighbors_exact(Lp, fp, r_bo_max)
    max_trace_err = 0.0
    for i in range(len(Zp)):
        dv = all_cart - cart0[i]
        ds = np.linalg.norm(dv, axis=1)
        m = ds > 1e-6
        ds, dv, jz = ds[m], dv[m], Zp[all_idx[m]]
        rs = r_at[i] + R_COV[jz]
        ron, roff = 1.5 * rs + 1.5, 1.5 * rs + 2.5
        mb = ds < roff
        w = np.exp(np.clip((rs[mb] - ds[mb]) / 0.37, -15.0, 5.0)) * _smooth_cutoff(ds[mb], ron[mb], roff[mb])
        u = dv[mb] / ds[mb, None]
        K_mat = (u * w[:, None]).T @ u
        max_trace_err = max(max_trace_err, abs(float(np.trace(K_mat)) - float(np.sum(w))))

    # Verify analytical identities across ALL 130,418 MP crystals:
    X_mp = mp["X"]
    chain_err = float(np.max(np.abs(X_mp[:, kmap["I_G"]] - (X_mp[:, kmap["h_stoich"]] + X_mp[:, kmap["I_split"]]))))
    coarsen_viol = float(np.max(X_mp[:, kmap["I_split_th"]] - X_mp[:, kmap["I_split"]]))
    lhs_jensen = np.log(np.maximum(X_mp[:, kmap["n_prim"]], 1.0)) - X_mp[:, kmap["I_G"]] * math.log(2.0)
    rhs_jensen = -np.log(np.maximum(X_mp[:, kmap["eta_prim"]], 1e-12))
    jensen_viol = float(np.max(rhs_jensen - lhs_jensen))
    q0 = np.mean(CHI_P[Z0]) - CHI_P[Z0]
    q_sum_err = abs(float(np.sum(q0)))
    print(f"  Analytical identities across N={len(X_mp)} crystals:")
    print(f"    Shannon chain rule max|I_G - (H_stoich + I_split)| = {chain_err:.2e}")
    print(f"    Thermal coarsening max(I_split_th - I_split)       = {coarsen_viol:.2e} (<= 0, unclamped)")
    print(f"    Jensen multiplicity max(ln(m_bar) - E[ln m_i])     = {jensen_viol:.2e} (<= 0)")
    print(f"    3D Einstein trace max|Tr(K_i) - sum w_ij|          = {max_trace_err:.2e}")
    print(f"    Wolf Madelung exact charge neutrality |sum q_i|    = {q_sum_err:.2e}")
    assert chain_err < 1e-12
    assert coarsen_viol <= 1e-12
    assert jensen_viol <= 1e-12
    assert max_trace_err < 1e-13
    assert q_sum_err < 1e-14

    # =========================================================================
    # SUITE 2: LIVE RAW-GEOMETRY EXTRACTION INTEGRITY AUDIT (500 MP CRYSTALS)
    # =========================================================================
    print("\n[SUITE 2] Live Raw-Geometry Extraction Audit (500 MP Crystals vs 130,418-Row Table)")
    t_s2 = time.time()
    max_audit_diff = 0.0
    n_audit_gt_1e11 = 0
    for item in raw_bundle["mp_audit_500"]:
        vi = item["valid_idx"]
        L = np.asarray(item["L"], dtype=np.float64)
        fr = np.asarray(item["frac"], dtype=np.float64)
        Z = np.asarray(item["Z"], dtype=np.int32)
        f = extract_features_v2(L, fr, Z, do_primitive=True)
        row_live = np.array([f[k] for k in feat_keys], dtype=np.float64)
        diff = float(np.max(np.abs(row_live - X_mp[vi])))
        if diff > 1e-11:
            n_audit_gt_1e11 += 1
        if diff > max_audit_diff:
            max_audit_diff = diff
    print(f"  500/500 raw MP crystals extracted live in {time.time()-t_s2:.1f}s; max|live - table| = {max_audit_diff:.2e} (>1e-11: {n_audit_gt_1e11}/500)")
    assert max_audit_diff < 1e-11, f"Raw-geometry audit mismatch: {max_audit_diff}"

    # =========================================================================
    # SUITE 3: LIVE MECHANISTIC VALIDATION (DFT WULFF, LiTiOPO4) & PURE-P AUDIT
    # =========================================================================
    print("\n[SUITE 3] Live Raw-Geometry Mechanistic Validation (DFT Wulff Slabs, LiTiOPO4) & Pure-P Audit")
    dft_wse = []
    pred_gw = []
    for item in raw_bundle["mp_dft_wulff"]:
        f = extract_features_v2(np.asarray(item["L"]), np.asarray(item["frac"]), np.asarray(item["Z"], dtype=np.int32), do_primitive=True)
        dft_wse.append(item["dft_wulff_eV_A2"])
        pred_gw.append(f["gamma_wulff"])
    dft_wse = np.asarray(dft_wse)
    pred_gw = np.asarray(pred_gw)
    rho_w, p_w = spearmanr(dft_wse, pred_gw)
    r_w = float(np.corrcoef(dft_wse, pred_gw)[0, 1])
    print(f"  MP DFT Wulff surface energy (N={len(dft_wse)} live): Spearman rho = {rho_w:.4f} (p = {p_w:.2e}), Pearson r = {r_w:.4f}")
    assert len(dft_wse) == 127 and rho_w > 0.88

    classic_out = {}
    for item in raw_bundle["classic_cases"]:
        f = extract_features_v2(np.asarray(item["L"]), np.asarray(item["frac"]), np.asarray(item["Z"], dtype=np.int32), do_primitive=True)
        classic_out[item["material_id"]] = f
        mbar = 1.0 / max(f["eta_prim"], 1e-4)
        print(f"  {item['material_id']:10s} ({item['note']:44s}): Np={int(f['n_prim']):2d} "
              f"I_G={f['I_G']:.2f} I_th={f['I_split_th']:.2f} mbar={mbar:4.1f} gm={f['gamma_min']:.4f} gw={f['gamma_wulff']:.4f}")
    hp = classic_out["mp-568348"]
    hyp_p = classic_out["mp-1094075"]
    assert abs(hp["I_G"] - 4.392317) < 1e-3 and hp["I_split_th"] < 1e-9 and hyp_p["I_split_th"] > 2.0
    o_ltopo = classic_out["mp-6668"]
    t_ltopo = classic_out["mp-559441"]
    ratio_ltopo = t_ltopo["gamma_min"] / o_ltopo["gamma_min"]
    print(f"  Zeng et al. (2024) LiTiOPO4 ratio gamma_min(t)/gamma_min(o) = {ratio_ltopo:.4f} (DFT: 44.85/58.65 = 0.7647)")
    assert t_ltopo["gamma_min"] < o_ltopo["gamma_min"] and t_ltopo["gamma_wulff"] < o_ltopo["gamma_wulff"]

    # Complete MP pure-phosphorus polymorph audit (N=12: 7 exp, 5 theo)
    y = (mp["theoretical"] == 0).astype(np.int8)
    eh = mp["ehull"]
    sg = mp["sg_num"].astype(np.int32)
    min_icsd = mp["min_icsd"]
    elem_lo = mp["elem_lo"]
    elem_hi = mp["elem_hi"]
    P = compute_potentials(X_mp, kmap, eh=eh)

    m_P = (elem_lo == np.uint64(1 << 15)) & (elem_hi == np.uint64(0))
    idx_P = np.where(m_P)[0]
    y_P = y[idx_P]
    n_exp_P = int(np.sum(y_P == 1))
    n_theo_P = int(np.sum(y_P == 0))
    ith_P = X_mp[idx_P, kmap["I_split_th"]]
    n_ith0_exp = int(np.sum(ith_P[y_P == 1] < 1e-12))
    n_ith0_theo = int(np.sum(ith_P[y_P == 0] < 1e-12))
    au_ith_P = fast_auroc(y_P, -ith_P)
    au_ith_all = fast_auroc(y, -X_mp[:, kmap["I_split_th"]])
    f_ith0_exp_all = float(np.mean(X_mp[y == 1, kmap["I_split_th"]] < 1e-12))
    f_ith0_theo_all = float(np.mean(X_mp[y == 0, kmap["I_split_th"]] < 1e-12))

    # Match bundled classic pure-P IDs to their exact rows in X_mp
    p_id_notes = {}
    for mid in ["mp-568348", "mp-1198724", "mp-157", "mp-1094075"]:
        row_c = np.array([classic_out[mid][k] for k in feat_keys], dtype=np.float64)
        dists_c = [float(np.max(np.abs(X_mp[i] - row_c))) for i in idx_P]
        best_pos = int(np.argmin(dists_c))
        assert dists_c[best_pos] < 1e-11
        p_id_notes[int(idx_P[best_pos])] = mid

    idx_hittorf = [k for k, v in p_id_notes.items() if v == "mp-568348"][0]
    idx_theo53 = int(idx_P[(y_P == 0) & (sg[idx_P] == 53)][0])
    p_id_notes[idx_theo53] = "theo-SG53 (Pmna)"

    def rank_in_P(score_arr, target_idx):
        order_p = sorted(idx_P.tolist(), key=lambda i: -float(score_arr[i]))
        return order_p.index(target_idx) + 1

    r_hit_c = rank_in_P(P["Psi0_core"], idx_hittorf)
    r_hit_f = rank_in_P(P["Psi0_full"], idx_hittorf)
    r_hit_l = rank_in_P(P["Psi0_loc"], idx_hittorf)
    r_hit_ce = rank_in_P(P["Psi0_core+Eh"], idx_hittorf)
    r_hit_fe = rank_in_P(P["Psi0_full+Eh"], idx_hittorf)
    r_t53_c = rank_in_P(P["Psi0_core"], idx_theo53)
    r_t53_f = rank_in_P(P["Psi0_full"], idx_theo53)
    r_t53_l = rank_in_P(P["Psi0_loc"], idx_theo53)

    print(f"\n  Pure-phosphorus polymorph audit (N={len(idx_P)} MP pure-P: {n_exp_P} exp, {n_theo_P} theo; Hittorf paradox NOT resolved):")
    print(f"    I_split_th == 0 (not a term in Psi0): {n_ith0_exp}/{n_exp_P} exp and {n_ith0_theo}/{n_theo_P} theo "
          f"(pure-P AUROC(-I_split_th)={au_ith_P:.4f}; full-MP={au_ith_all:.4f}, zeros {100*f_ith0_exp_all:.1f}% exp / {100*f_ith0_theo_all:.1f}% theo)")
    print(f"    Pure-P AUROC (N=12): -E_hull={fast_auroc(y_P, -eh[idx_P]):.4f} | "
          f"Psi0_core={fast_auroc(y_P, P['Psi0_core'][idx_P]):.4f} | "
          f"Psi0_full={fast_auroc(y_P, P['Psi0_full'][idx_P]):.4f} | "
          f"Psi0_loc={fast_auroc(y_P, P['Psi0_loc'][idx_P]):.4f} | "
          f"Psi0_core+Eh={fast_auroc(y_P, P['Psi0_core+Eh'][idx_P]):.4f} | "
          f"Psi0_full+Eh={fast_auroc(y_P, P['Psi0_full+Eh'][idx_P]):.4f}")
    print(f"    Hittorf violet P (mp-568348) rank/12: Psi0_core=#{r_hit_c} ({P['Psi0_core'][idx_hittorf]:+.3f}), "
          f"Psi0_full=#{r_hit_f} ({P['Psi0_full'][idx_hittorf]:+.3f}), "
          f"Psi0_loc=#{r_hit_l} ({P['Psi0_loc'][idx_hittorf]:+.3f}) -- behind theo SG53 Pmna "
          f"(#{r_t53_c} {P['Psi0_core'][idx_theo53]:+.3f} / #{r_t53_f} {P['Psi0_full'][idx_theo53]:+.3f} / #{r_t53_l} {P['Psi0_loc'][idx_theo53]:+.3f});")
    print(f"      ranks #{r_hit_ce} on Psi0_core+Eh ({P['Psi0_core+Eh'][idx_hittorf]:+.3f}) & #{r_hit_fe} on Psi0_full+Eh ({P['Psi0_full+Eh'][idx_hittorf]:+.3f}) ONLY because MP PBE assigns Ehull=0.0000.")
    print(f"    {'Rk':>2s} {'Type':4s} {'SG':>3s} {'Np':>2s} {'Ehull':>6s} {'I_G':>4s} {'I_th':>4s} {'mbar':>4s} {'g_w':>6s} "
          f"{'PsiC':>6s} {'PsiF':>6s} {'PsiL':>6s} {'PsiF+E':>6s}  Note")
    for rk, i in enumerate(sorted(idx_P.tolist(), key=lambda ii: -float(P["Psi0_core"][ii])), 1):
        tp = "EXP" if y[i] == 1 else "THEO"
        mbar_i = 1.0 / max(float(X_mp[i, kmap["eta_prim"]]), 1e-4)
        note_i = p_id_notes.get(i, f"ICSD={int(min_icsd[i])}" if int(min_icsd[i]) > 0 else f"idx={i}")
        print(f"    {rk:2d} {tp:4s} {int(sg[i]):3d} {int(round(X_mp[i, kmap['n_prim']])):2d} {eh[i]:6.4f} "
              f"{abs(X_mp[i, kmap['I_G']]):4.2f} {X_mp[i, kmap['I_split_th']]:4.2f} {mbar_i:4.1f} {X_mp[i, kmap['gamma_wulff']]:6.4f} "
              f"{P['Psi0_core'][i]:+6.3f} {P['Psi0_full'][i]:+6.3f} {P['Psi0_loc'][i]:+6.3f} {P['Psi0_full+Eh'][i]:+6.3f}  {note_i}")
    assert len(idx_P) == 12 and n_exp_P == 7 and n_theo_P == 5
    assert n_ith0_exp == 6 and n_ith0_theo == 4
    assert r_hit_c == 3 and r_hit_f == 3 and r_hit_l == 5 and r_hit_ce == 1 and r_hit_fe == 1
    assert r_t53_c < r_hit_c and r_t53_f < r_hit_f and r_t53_l < r_hit_l

    # =========================================================================
    # SUITE 4: FULL AUDITED MATERIALS PROJECT (DEVELOPMENT SET, 5-FOLD CS CV)
    # =========================================================================
    print("\n[SUITE 4] Full Audited Materials Project (N=130,418 valid / 135,193 total; 4,756 corrupt excluded)")
    has_id = mp["has_id"]
    ns_raw = mp["nsites_raw"].astype(np.float64)
    ne = mp["nelements"].astype(np.float64)
    cs_id = mp["chemsys_id"]
    form_id = mp["formula_id"]
    chem_cls = mp["chem_cls"]
    clscore = mp["clscore"].astype(np.float64)
    N = len(y)
    assert N == 130418 and int(np.sum(y)) == 35648 and int(np.sum(1 - y)) == 94770

    m_on = eh == 0.0
    m_gray = (eh > 0.0) & (eh <= 0.10)
    m_abv = eh > 0.10
    m_clean = (y == 1) | ((y == 0) & (has_id == 0))

    n_uniq_cs = int(np.max(cs_id)) + 1
    rng_f = np.random.default_rng(42)
    perm_cs = rng_f.permutation(n_uniq_cs)
    cs_fold_lut = np.empty(n_uniq_cs, dtype=np.int8)
    cs_fold_lut[perm_cs] = np.arange(n_uniq_cs, dtype=np.int32) % 5
    folds = cs_fold_lut[cs_id]

    n_prim = X_mp[:, kmap["n_prim"]]
    np_bin = np.digitize(n_prim, [4, 8, 16, 32, 64])
    strat_ne_np = np.minimum(ne.astype(np.int32), 5) * 10 + np_bin
    strat_sg = sg
    strat_ne_sg = np.minimum(ne.astype(np.int32), 5) * 300 + sg

    COLS_TRIV = ["sg_num", "nsites_raw", "nelements", "v_atom", "I_G"]
    COLS_PRIS2 = ["v_atom", "eta_prim"]
    COLS_LOC = ["phi_dis_max", "cage_dist", "log_lam_min", "log_gamma_w", "shell_gap", "contact_strain"]
    COLS_PHYS6 = ["log_m_bar", "phi_dis_max", "cage_dist", "log_lam_min", "log_gamma_w", "shell_gap"]
    COLS_PHYS10 = ["log_m_bar", "I_split_th", "log_bostd", "phi_dis_max", "cage_dist",
                   "log_lam_min", "log_apf", "contact_strain", "e_mad_norm", "log_gamma_w"]

    def make_X(cols, add_eh=False, idx=None):
        sl = slice(None) if idx is None else idx
        arrs = []
        for c in cols:
            if c == "sg_num": arrs.append(np.log1p(sg[sl].astype(np.float64)))
            elif c == "nsites_raw": arrs.append(np.log1p(ns_raw[sl]))
            elif c == "nelements": arrs.append(ne[sl])
            elif c == "v_atom": arrs.append(np.log(np.maximum(X_mp[sl, kmap["v_atom"]], 1.0)))
            elif c == "I_G": arrs.append(X_mp[sl, kmap["I_G"]])
            elif c == "eta_prim": arrs.append(X_mp[sl, kmap["eta_prim"]])
            else: arrs.append(P[c][sl])
        if add_eh:
            arrs.append(P["neg_log_eh"][sl])
        return np.column_stack(arrs)

    def run_cv(cols, add_eh=False):
        Xm = make_X(cols, add_eh=add_eh)
        oof = np.empty(N, dtype=np.float64)
        for f in range(5):
            tr = folds != f
            te = folds == f
            mdl = fit_logistic(Xm[tr], y[tr], reg=1e-2)
            oof[te] = predict_logistic(Xm[te], mdl)
        return oof

    sc_eh = -eh
    sc_pg = np.log(np.array([sg_to_pg_order(s) for s in sg], dtype=np.float64))
    sc_mbar = P["log_m_bar"]
    sc_pris2 = run_cv(COLS_PRIS2, False)
    sc_pris2e = run_cv(COLS_PRIS2, True)
    sc_triv5 = run_cv(COLS_TRIV, False)
    sc_triv5e = run_cv(COLS_TRIV, True)
    sc_loc_cv = run_cv(COLS_LOC, False)
    sc_loc_e = run_cv(COLS_LOC, True)
    sc_p6_cv = run_cv(COLS_PHYS6, False)
    sc_p6_e = run_cv(COLS_PHYS6, True)

    print(f"  {'Criterion':34s} | {'All':6s} {'CleanC':6s} {'W-CS':6s} {'(ne,N)':6s} {'W-SG':6s} {'(ne,SG)':7s} | {'OnHul':6s} {'Gray':6s} {'Abv.1':6s}")
    print("  " + "-" * 112)
    rows_s4 = [
        ("-E_hull (DFT baseline)", sc_eh),
        ("ln|P| (point-group order)", sc_pg),
        ("ln(m_bar) = -ln(eta_prim) [0-fit]", sc_mbar),
        ("PRIS-2 (v_atom, eta_site) [CV]", sc_pris2),
        ("PRIS-2 + E_hull [CV]", sc_pris2e),
        ("Trivial-5 (sg,ns,ne,v,IG) [CV]", sc_triv5),
        ("Trivial-5 + E_hull [CV]", sc_triv5e),
        ("Psi0_loc (NO m_bar, 0-fit)", P["Psi0_loc"]),
        ("Psi0_core (4-mech, 0-fit)", P["Psi0_core"]),
        ("Psi0_full (6-term, 0-fit)", P["Psi0_full"]),
        ("Psi0_core + E_hull [0-fit]", P["Psi0_core+Eh"]),
        ("Psi0_full + E_hull [0-fit]", P["Psi0_full+Eh"]),
        ("Local-6 (NO m_bar, struct CV)", sc_loc_cv),
        ("Local-6 + E_hull (NO m_bar, CV)", sc_loc_e),
        ("Phys-6 (struct ONLY, CV)", sc_p6_cv),
        ("Phys-6 + E_hull (CV)", sc_p6_e),
    ]
    res_s4 = {}
    for nm, sc in rows_s4:
        vals = (
            fast_auroc(y, sc),
            fast_auroc(y[m_clean], sc[m_clean]),
            within_group_auroc(y, sc, cs_id),
            within_group_auroc(y, sc, strat_ne_np),
            within_group_auroc(y, sc, strat_sg),
            within_group_auroc(y, sc, strat_ne_sg),
            fast_auroc(y[m_on], sc[m_on]),
            fast_auroc(y[m_gray], sc[m_gray]),
            fast_auroc(y[m_abv], sc[m_abv]),
        )
        res_s4[nm] = vals
        print(f"  {nm:34s} | {vals[0]:.4f} {vals[1]:.4f} {vals[2]:.4f} {vals[3]:.4f} {vals[4]:.4f} {vals[5]:.4f}  | {vals[6]:.4f} {vals[7]:.4f} {vals[8]:.4f}")

    print("\n  Chemistry-class AUROC (0=Intermetallics, 1=Oxides/Halides, 2=Chalc/Pnict/Carb/Sil):")
    for nm, sc in [("-E_hull", sc_eh), ("Psi0_core (0-fit)", P["Psi0_core"]), ("Psi0_full (0-fit)", P["Psi0_full"]),
                   ("Psi0_full+Eh (0-fit)", P["Psi0_full+Eh"]), ("Phys-6+Eh (CV)", sc_p6_e)]:
        c0 = fast_auroc(y[chem_cls == 0], sc[chem_cls == 0])
        c1 = fast_auroc(y[chem_cls == 1], sc[chem_cls == 1])
        c2 = fast_auroc(y[chem_cls == 2], sc[chem_cls == 2])
        print(f"    {nm:24s} | Metal={c0:.4f}  OxHal={c1:.4f}  ChPn={c2:.4f}")
    au_neg_gw_abv = fast_auroc(y[m_abv], -P["log_gamma_w"][m_abv])
    w_all_p6e = fit_logistic(make_X(COLS_PHYS6, True), y, reg=1e-2)[0][:-1]
    w_gz_p6e = fit_logistic(make_X(COLS_PHYS6, True, idx=m_gray), y[m_gray], reg=1e-2)[0][:-1]
    print(f"  CNT sign flip: -log_gamma_w AUROC on Eh>0.10 = {au_neg_gw_abv:.4f} (vs -E_hull {res_s4['-E_hull (DFT baseline)'][8]:.4f});")
    print("    Standardized Phys-6+Eh weights (All / Gray): " + ", ".join(
        f"{c}={wa:+.3f}/{wg:+.3f}" for c, wa, wg in zip(COLS_PHYS6 + ["neg_log_eh"], w_all_p6e, w_gz_p6e)
    ))
    assert au_neg_gw_abv > 0.62 and w_all_p6e[4] < -0.25 and w_all_p6e[3] > 0.25

    m_cl = np.isfinite(clscore)
    def poly_acc_mask(sc_arr, mask_idx, clean_only=False):
        by_f = collections.defaultdict(lambda: [[], []])
        for i in mask_idx:
            if clean_only and y[i] == 0 and has_id[i] == 1:
                continue
            by_f[int(form_id[i])][0 if y[i] == 1 else 1].append(i)
        tot_w = 0.0
        tot_win = 0.0
        for el, tl in by_f.values():
            if not el or not tl:
                continue
            w = 1.0 / (len(el) * len(tl))
            for ie in el:
                for it in tl:
                    df = sc_arr[ie] - sc_arr[it]
                    tot_win += w * (1.0 if df > 0 else (0.5 if df == 0 else 0.0))
                    tot_w += w
        return tot_win / tot_w

    cl_idx = np.where(m_cl)[0]
    print(f"\n  Head-to-head vs Published PU-CGCNN CLscore (overlap N={len(cl_idx)}):")
    for nm, sc in [
        ("-E_hull (DFT baseline)", sc_eh),
        ("Published PU-CGCNN CLscore (in-sample!)", clscore),
        ("PRIS-2 (v_atom, eta_site) [CV]", sc_pris2),
        ("Psi0_core (0-fit struct ONLY)", P["Psi0_core"]),
        ("Psi0_core + E_hull (0-fit)", P["Psi0_core+Eh"]),
        ("Phys-6 + E_hull (CV)", sc_p6_e),
    ]:
        pa = poly_acc_mask(sc, cl_idx, False)
        pc = poly_acc_mask(sc, cl_idx, True)
        print(f"    {nm:40s} | All={fast_auroc(y[m_cl], sc[m_cl]):.4f} Gray={fast_auroc(y[m_cl&m_gray], sc[m_cl&m_gray]):.4f} PolyF(A)={100*pa:5.2f}% PolyF(C)={100*pc:5.2f}%")

    elem_lo = mp["elem_lo"]
    elem_hi = mp["elem_hi"]
    qual_z = []
    for z_num in range(1, 104):
        if z_num < 64:
            mz = (elem_lo & np.uint64(1 << z_num)) != 0
        else:
            mz = (elem_hi & np.uint64(1 << (z_num - 64))) != 0
        if int(np.sum(y[mz] == 1)) >= 50 and int(np.sum(y[mz] == 0)) >= 50:
            qual_z.append((z_num, mz))
    Xm_triv = make_X(COLS_TRIV, False)
    Xm_p6 = make_X(COLS_PHYS6, False)
    Xm_p6e = make_X(COLS_PHYS6, True)
    loeo = collections.defaultdict(list)
    for z_num, te_m in qual_z:
        tr_m = ~te_m
        yte = y[te_m]
        loeo["-E_hull"].append(fast_auroc(yte, sc_eh[te_m]))
        loeo["Psi0_core (0-fit)"].append(fast_auroc(yte, P["Psi0_core"][te_m]))
        loeo["Psi0_full (0-fit)"].append(fast_auroc(yte, P["Psi0_full"][te_m]))
        loeo["Psi0_core+Eh (0-fit)"].append(fast_auroc(yte, P["Psi0_core+Eh"][te_m]))
        loeo["Psi0_full+Eh (0-fit)"].append(fast_auroc(yte, P["Psi0_full+Eh"][te_m]))
        loeo["Trivial-5 (LOEO)"].append(fast_auroc(yte, predict_logistic(Xm_triv[te_m], fit_logistic(Xm_triv[tr_m], y[tr_m], reg=1e-2))))
        loeo["Phys-6 (LOEO)"].append(fast_auroc(yte, predict_logistic(Xm_p6[te_m], fit_logistic(Xm_p6[tr_m], y[tr_m], reg=1e-2))))
        loeo["Phys-6+Eh (LOEO)"].append(fast_auroc(yte, predict_logistic(Xm_p6e[te_m], fit_logistic(Xm_p6e[tr_m], y[tr_m], reg=1e-2))))
    eh_loeo = np.array(loeo["-E_hull"])
    print(f"\n  Leave-One-Element-Out (LOEO) CV across {len(qual_z)} periodic-table elements:")
    for nm, vals in loeo.items():
        arr = np.array(vals)
        beats = int(np.sum(arr > eh_loeo))
        print(f"    {nm:24s} | mean={np.mean(arr):.4f} med={np.median(arr):.4f} min={np.min(arr):.4f} beats -E_hull={beats}/{len(arr)}")
    assert len(qual_z) == 80 and int(np.sum(np.array(loeo["Psi0_core+Eh (0-fit)"]) > eh_loeo)) == 80

    # =========================================================================
    # SUITE 5: RETROSPECTIVE CHRONOLOGICAL ICSD GRAY-ZONE HOLDOUT + 600k ARTIFACT
    # =========================================================================
    print("\n[SUITE 5] Retrospective Chronological ICSD Deposition-Order Gray-Zone Holdout (0 < E_hull <= 0.10 eV/atom)")
    m_pf_blk = (y == 1) & (min_icsd >= 600001) & (min_icsd <= 700000)
    m_std_blk = (y == 1) & (min_icsd >= 1) & (min_icsd <= 450000)
    print(f"  ICSD block audit: [1..450k] N={int(np.sum(m_std_blk))}, med_APF={np.median(X_mp[m_std_blk, kmap['apf']]):.3f} | "
          f"[600k..700k Pauling File] N={int(np.sum(m_pf_blk))}, med_APF={np.median(X_mp[m_pf_blk, kmap['apf']]):.3f}")
    assert np.median(X_mp[m_pf_blk, kmap["apf"]]) > 0.75

    gz_idx = np.where(m_gray)[0]
    y_gz = y[gz_idx]
    eh_gz = eh[gz_idx]
    icsd_gz = min_icsd[gz_idx]
    f_gz = folds[gz_idx]
    cs_gz = cs_id[gz_idx]

    prosp_q80_clean = {}
    for mode_lbl, max_cut in [("Chronological Clean (ICSD < 450,000)", 450000), ("Aydin Exact (All ICSD)", 10**9)]:
        print(f"\n  --- {mode_lbl} ---")
        vp = (y_gz == 1) & (icsd_gz > 0) & (icsd_gz < max_cut)
        pos_codes = icsd_gz[vp]
        for q in [0.6, 0.7, 0.8, 0.9]:
            thr = int(np.quantile(pos_codes, q))
            is_known = vp & (icsd_gz <= thr)
            is_future = vp & (icsd_gz > thr)
            is_pool = (y_gz == 0) | is_future
            y_fut = is_future[is_pool].astype(np.int8)
            scs = {
                "-E_hull": -eh_gz[is_pool],
                "Psi0_core (0-fit)": P["Psi0_core"][gz_idx][is_pool],
                "Psi0_full (0-fit)": P["Psi0_full"][gz_idx][is_pool],
                "Psi0_core+Eh (0-fit)": P["Psi0_core+Eh"][gz_idx][is_pool],
                "Psi0_full+Eh (0-fit)": P["Psi0_full+Eh"][gz_idx][is_pool],
            }
            for nm, cols, add_eh in [
                ("Trivial-5 (OOF-CS)", COLS_TRIV, False),
                ("Trivial-5+Eh (OOF-CS)", COLS_TRIV, True),
                ("PRIS-2 (OOF-CS)", COLS_PRIS2, False),
                ("PRIS-2+Eh (OOF-CS)", COLS_PRIS2, True),
                ("Phys-6 (OOF-CS)", COLS_PHYS6, False),
                ("Phys-6+Eh (OOF-CS)", COLS_PHYS6, True),
            ]:
                Xm = make_X(cols, add_eh=add_eh, idx=gz_idx)
                y_pu = is_known.astype(np.int8)
                sc_all = np.empty(len(gz_idx), dtype=np.float64)
                for f in range(5):
                    tr = (f_gz != f) & (is_known | is_pool)
                    te = f_gz == f
                    mdl = fit_logistic(Xm[tr], y_pu[tr], reg=1e-2)
                    sc_all[te] = predict_logistic(Xm[te], mdl)
                scs[nm] = sc_all[is_pool]
            if max_cut == 450000 and q == 0.8:
                prosp_q80_clean = {"y_fut": y_fut, "cs": cs_gz[is_pool], "scs": scs}
            print(f"    q={q:.1f} (ICSD<={thr:6d}, hidden={int(np.sum(y_fut)):4d}/{len(y_fut):5d}): "
                  f"-Eh={fast_auroc(y_fut, scs['-E_hull']):.4f} | "
                  f"Triv5={fast_auroc(y_fut, scs['Trivial-5 (OOF-CS)']):.4f} | "
                  f"PRIS2+Eh={fast_auroc(y_fut, scs['PRIS-2+Eh (OOF-CS)']):.4f} | "
                  f"Psi0_full={fast_auroc(y_fut, scs['Psi0_full (0-fit)']):.4f} | "
                  f"Psi0_full+Eh={fast_auroc(y_fut, scs['Psi0_full+Eh (0-fit)']):.4f} | "
                  f"Phys6+Eh={fast_auroc(y_fut, scs['Phys-6+Eh (OOF-CS)']):.4f} "
                  f"(AUPRC {fast_auprc(y_fut, scs['Phys-6+Eh (OOF-CS)']):.4f} vs {fast_auprc(y_fut, scs['-E_hull']):.4f}, "
                  f"P@500 {exact_tie_p_at_k(y_fut, scs['Phys-6+Eh (OOF-CS)'], 500):.3f} vs {exact_tie_p_at_k(y_fut, scs['-E_hull'], 500):.3f})")

    # =========================================================================
    # SUITE 6: SAME-COMPOSITION POLYMORPH PAIRS (FORMULA-BALANCED CV)
    # =========================================================================
    print("\n[SUITE 6] Formula-Balanced Same-Composition Polymorph Pairs (5-Fold Chemsys CV)")
    for clean_only in [False, True]:
        by_f = collections.defaultdict(lambda: [[], []])
        for i in range(N):
            if clean_only and y[i] == 0 and has_id[i] == 1:
                continue
            by_f[int(form_id[i])][0 if y[i] == 1 else 1].append(i)
        re_l, rt_l, pcs_l, pw_l = [], [], [], []
        n_forms = 0
        for el, tl in by_f.values():
            if not el or not tl:
                continue
            n_forms += 1
            w = 1.0 / (len(el) * len(tl))
            for ie in el:
                for it in tl:
                    re_l.append(ie)
                    rt_l.append(it)
                    pcs_l.append(int(cs_id[ie]))
                    pw_l.append(w)
        re_i = np.asarray(re_l, dtype=np.int32)
        rt_i = np.asarray(rt_l, dtype=np.int32)
        p_cs = np.asarray(pcs_l, dtype=np.int32)
        p_folds = cs_fold_lut[p_cs]
        p_w = np.asarray(pw_l, dtype=np.float64)
        d_eh = eh[rt_i] - eh[re_i]

        def run_pair_cv(cols, add_eh=False):
            Xm = make_X(cols, add_eh=add_eh)
            D = Xm[re_i] - Xm[rt_i]
            oof_d = np.empty(len(re_i), dtype=np.float64)
            for f in range(5):
                tr = p_folds != f
                te = p_folds == f
                sw = p_w[tr] / np.sum(p_w[tr])
                sc = np.sqrt(np.sum(sw[:, None] * (D[tr] ** 2), axis=0)) + 1e-9
                Dtr = np.clip(D[tr] / sc, -5.0, 5.0)
                Dte = np.clip(D[te] / sc, -5.0, 5.0)
                def fg(w):
                    z = np.clip(Dtr @ w, -30.0, 30.0)
                    loss = float(np.sum(sw * np.logaddexp(0.0, -z))) + 1e-3 * float(np.sum(w * w))
                    sig = 1.0 / (1.0 + np.exp(z))
                    grad = -(Dtr.T @ (sw * sig)) + 2e-3 * w
                    return loss, grad
                res = minimize(fg, np.zeros(Dtr.shape[1]), jac=True, method="L-BFGS-B")
                oof_d[te] = Dte @ res.x
            return oof_d

        lbl = "Clean Label C (exp&id vs theo&noid)" if clean_only else "Label A (all exp vs theo)"
        print(f"\n  --- {lbl}: {len(re_i)} pairs across {n_forms} unique compositions ---")
        def show_pair(name, diff_arr):
            wins = (diff_arr > 0).astype(np.float64) + 0.5 * (diff_arr == 0).astype(np.float64)
            f_acc = float(np.sum(wins * p_w) / np.sum(p_w))
            p_acc = float(np.mean(wins))
            q80 = np.quantile(np.abs(diff_arr), 0.80)
            m20 = np.abs(diff_arr) >= q80
            f20 = float(np.sum(wins[m20] * p_w[m20]) / np.sum(p_w[m20]))
            m_n = np.abs(d_eh) <= 0.05
            fn = float(np.sum(wins[m_n] * p_w[m_n]) / np.sum(p_w[m_n]))
            print(f"    {name:32s} | Form={100*f_acc:5.2f}%  Pair={100*p_acc:5.2f}%  Top20F={100*f20:5.2f}%  |dE|<=50={100*fn:5.2f}%")
            return wins, f_acc

        w_eh, fa_eh = show_pair("-E_hull (DFT baseline)", d_eh)
        w_pr2, fa_pr2 = show_pair("PRIS-2 (v_atom, eta_site) [CV]", run_pair_cv(COLS_PRIS2, False))
        w_p0c, _ = show_pair("Psi0_core (0-fit struct ONLY)", P["Psi0_core"][re_i] - P["Psi0_core"][rt_i])
        w_p0ce, fa_p0ce = show_pair("Psi0_core + E_hull (0-fit)", P["Psi0_core+Eh"][re_i] - P["Psi0_core+Eh"][rt_i])
        w_p10, fa_p10 = show_pair("Phys-10 (struct ONLY, pair CV)", run_pair_cv(COLS_PHYS10, False))
        w_p10e, fa_p10e = show_pair("Phys-10 + E_hull (pair CV)", run_pair_cv(COLS_PHYS10, True))
        assert fa_p0ce > fa_eh + 0.02 and fa_p10e > fa_eh + 0.035

        cl_map = collections.defaultdict(list)
        for k, c in enumerate(p_cs):
            cl_map[int(c)].append(k)
        cl_idx = list(cl_map.values())
        K = len(cl_idx)
        rng_b = np.random.default_rng(77)
        for nm, wa, wb in [
            ("Psi0_core+Eh (0-fit) vs -E_hull", w_p0ce, w_eh),
            ("Phys-10+Eh vs -E_hull", w_p10e, w_eh),
            ("Phys-10 (struct) vs PRIS-2", w_p10, w_pr2),
        ]:
            cs_wa = np.array([np.sum(wa[ix] * p_w[ix]) for ix in cl_idx])
            cs_wb = np.array([np.sum(wb[ix] * p_w[ix]) for ix in cl_idx])
            cs_ww = np.array([np.sum(p_w[ix]) for ix in cl_idx])
            obs = float(np.sum(cs_wa) / np.sum(cs_ww) - np.sum(cs_wb) / np.sum(cs_ww))
            draw = rng_b.integers(0, K, size=(2000, K))
            df = np.sum(cs_wa[draw], axis=1) / np.sum(cs_ww[draw], axis=1) - np.sum(cs_wb[draw], axis=1) / np.sum(cs_ww[draw], axis=1)
            lo, hi = np.quantile(df, [0.025, 0.975])
            z = obs / (float(np.std(df, ddof=1)) + 1e-12)
            p = float(2.0 * norm.sf(abs(z)))
            print(f"      Bootstrap {nm:32s}: d={100*obs:+5.2f} pp [{100*lo:+5.2f}, {100*hi:+5.2f}] z={z:+.1f} p={p:.2e}")

    # =========================================================================
    # SUITE 7: RETROSPECTIVE EXTERNAL TRANSFER EVALUATION ON HAMLIN ET AL. (NOV 2026)
    # =========================================================================
    print("\n[SUITE 7] Live Raw-Geometry Retrospective Transfer on Hamlin et al. (Nov 2026, 34 Lab Tests; no Hamlin fit, not blind)")
    Xh_list, yh_l, cath_l, dhh_l, sgh_l = [], [], [], [], []
    for item in raw_bundle["hamlin_34"]:
        f = extract_features_v2(np.asarray(item["L"]), np.asarray(item["frac"]), np.asarray(item["Z"], dtype=np.int32), do_primitive=True)
        Xh_list.append([f[k] for k in feat_keys])
        yh_l.append(1 if item["category"] in (1, 2) else 0)
        cath_l.append(item["category"])
        dhh_l.append(item["hull_rest_meV"])
        sgh_l.append(item["spg"])
    Xh = np.asarray(Xh_list, dtype=np.float64)
    yh = np.asarray(yh_l, dtype=np.int8)
    cath = np.asarray(cath_l, dtype=np.int32)
    dhh = np.asarray(dhh_l, dtype=np.float64)
    sgh = np.asarray(sgh_l, dtype=np.float64)
    m_hdis = (cath == 1) | (cath == 2) | (cath == 3)
    Ph = compute_potentials(Xh, kmap, eh=np.maximum(dhh / 1000.0, 0.0))

    def make_Xh(cols):
        arrs = []
        for c in cols:
            if c == "sg_num": arrs.append(np.log1p(sgh))
            elif c == "nsites_raw": arrs.append(np.log1p(Xh[:, kmap["n_prim"]]))
            elif c == "nelements": arrs.append(Xh[:, kmap["n_elem"]])
            elif c == "v_atom": arrs.append(np.log(np.maximum(Xh[:, kmap["v_atom"]], 1.0)))
            elif c == "I_G": arrs.append(Xh[:, kmap["I_G"]])
            elif c == "eta_prim": arrs.append(Xh[:, kmap["eta_prim"]])
            else: arrs.append(Ph[c])
        return np.column_stack(arrs)

    mdl_triv = fit_logistic(make_X(COLS_TRIV, False), y, reg=1e-2)
    mdl_pris2 = fit_logistic(make_X(COLS_PRIS2, False), y, reg=1e-2)
    mdl_loc = fit_logistic(make_X(COLS_LOC, False), y, reg=1e-2)
    mdl_p6 = fit_logistic(make_X(COLS_PHYS6, False), y, reg=1e-2)
    dh_boltz = -dhh / 25.0

    ham_eval = [
        ("-E_hull_clipped (0 K MP standard)", -np.maximum(dhh, 0.0)),
        ("-hull_rest_meV (DFT hull depth)", -dhh),
        ("MP-trained Trivial-5 (sg,ns,ne,v,IG)", predict_logistic(make_Xh(COLS_TRIV), mdl_triv)),
        ("MP-trained PRIS-2 (v_atom, eta_site)", predict_logistic(make_Xh(COLS_PRIS2), mdl_pris2)),
        ("MP-trained Phys-6 (struct ONLY)", predict_logistic(make_Xh(COLS_PHYS6), mdl_p6)),
        ("MP-trained Local-6 (NO m_bar)", predict_logistic(make_Xh(COLS_LOC), mdl_loc)),
        ("Psi0_core (0-fit struct ONLY)", Ph["Psi0_core"]),
        ("Psi0_full (0-fit struct ONLY)", Ph["Psi0_full"]),
        ("Psi0_loc (0-fit, NO m_bar)", Ph["Psi0_loc"]),
        ("DFT hull_depth/25meV + Psi0_full (0-fit)", dh_boltz + Ph["Psi0_full"]),
        ("DFT hull_depth/25meV + Psi0_loc (0-fit)", dh_boltz + Ph["Psi0_loc"]),
        ("[Diag] Order-Disorder (-2*Phi+dc+sh)", -2.0 * Ph["phi_dis_max"] + Ph["cage_dist"] + Ph["shell_gap"]),
        ("[Diag] shell_gap alone (0-fit)", Ph["shell_gap"]),
        ("[Diag] DFT hull_depth/25 + Order-Dis", dh_boltz - 2.0 * Ph["phi_dis_max"] + Ph["cage_dist"] + Ph["shell_gap"]),
    ]
    print(f"  {'Criterion (no Hamlin fit, tie-avg P@8)':42s} | {'All34':7s} {'p(All)':8s} | {'vsDisord':8s} {'p(Dis)':8s} | {'P@8':6s}")
    print("  " + "-" * 92)
    ham_au = {}
    for nm, sc in ham_eval:
        a1 = fast_auroc(yh, sc)
        p1 = float(mannwhitneyu(sc[yh == 1], sc[yh == 0], alternative="greater").pvalue)
        a2 = fast_auroc(yh[m_hdis], sc[m_hdis])
        p2 = float(mannwhitneyu(sc[m_hdis & (yh == 1)], sc[m_hdis & (yh == 0)], alternative="greater").pvalue)
        p8 = exact_tie_p_at_k(yh, sc, 8)
        ham_au[nm] = (a1, a2)
        print(f"  {nm:42s} | {a1:.4f}  {p1:.2e} | {a2:.4f}   {p2:.2e} | {p8:.3f}")
    assert ham_au["MP-trained Trivial-5 (sg,ns,ne,v,IG)"][0] < 0.50
    assert ham_au["MP-trained PRIS-2 (v_atom, eta_site)"][0] < 0.50
    assert ham_au["Psi0_loc (0-fit, NO m_bar)"][0] > 0.70
    assert ham_au["DFT hull_depth/25meV + Psi0_full (0-fit)"][0] > ham_au["-hull_rest_meV (DFT hull depth)"][0]

    # Paired stratified bootstrap (B=5000) vs DFT hull depth on N=34 (8 pos, 26 neg)
    rng_h = np.random.default_rng(42)
    h1 = np.where(yh == 1)[0]
    h0 = np.where(yh == 0)[0]
    for nm, sc in [("DFT hull_depth/25 + Psi0_full", dh_boltz + Ph["Psi0_full"]),
                   ("DFT hull_depth/25 + Psi0_loc", dh_boltz + Ph["Psi0_loc"])]:
        diffs = np.empty(5000, dtype=np.float64)
        for b in range(5000):
            bi = np.concatenate([rng_h.choice(h1, len(h1), replace=True), rng_h.choice(h0, len(h0), replace=True)])
            diffs[b] = fast_auroc(yh[bi], sc[bi]) - fast_auroc(yh[bi], (-dhh)[bi])
        obs_h = fast_auroc(yh, sc) - fast_auroc(yh, -dhh)
        lo_h, hi_h = np.quantile(diffs, [0.025, 0.975])
        print(f"  Paired bootstrap ({nm} - hull_depth, N=34): d={obs_h:+.4f} 95% CI [{lo_h:+.4f}, {hi_h:+.4f}]")

    print("\n  Live 3/3 DFT-discrepant laboratory polymorph battles in Hamlin et al. (2026):")
    for b in raw_bundle["hamlin_battles"]:
        scores_b = {}
        for role in ["exp", "dft_gs"]:
            r = b[role]
            f = extract_features_v2(np.asarray(r["L"]), np.asarray(r["frac"]), np.asarray(r["Z"], dtype=np.int32), do_primitive=True)
            row = np.array([[f[k] for k in feat_keys]], dtype=np.float64)
            pb = compute_potentials(row, kmap, eh=np.array([r["e_above_hull_meV"] / 1000.0]))
            scores_b[role] = (float(pb["Psi0_full"][0]), float(pb["Psi0_full+Eh"][0]), f["gamma_wulff"], 1.0 / max(f["eta_prim"], 1e-4))
        pe, pe_th, gwe, me = scores_b["exp"]
        pg, pg_th, gwg, mg = scores_b["dft_gs"]
        print(f"    {b['formula']:8s} ({b['description']:46s}): Psi0 exp={pe:+.3f} vs GS={pg:+.3f} (d={pe-pg:+.3f}; gw {gwe:.4f} vs {gwg:.4f})")
        assert pe > pg, f"Battle {b['formula']} failed!"

    # =========================================================================
    # SUITE 8: EXACT CHEMSYS-CLUSTERED BOOTSTRAP 95% CIs (B=500)
    # =========================================================================
    print("\n[SUITE 8] Exact Chemsys-Clustered Bootstrap 95% CIs (B=500) & Paired Significance")
    boot_specs = [
        ("Full MP: Psi0_core (0-fit) vs -E_hull", y, P["Psi0_core"], sc_eh, cs_id),
        ("Full MP: Psi0_full (0-fit) vs -E_hull", y, P["Psi0_full"], sc_eh, cs_id),
        ("Full MP: Psi0_core+Eh (0-fit) vs -E_hull", y, P["Psi0_core+Eh"], sc_eh, cs_id),
        ("Full MP: Psi0_full+Eh (0-fit) vs -E_hull", y, P["Psi0_full+Eh"], sc_eh, cs_id),
        ("Full MP: Phys-6 (CV) vs -E_hull", y, sc_p6_cv, sc_eh, cs_id),
        ("Full MP: Phys-6+Eh (CV) vs -E_hull", y, sc_p6_e, sc_eh, cs_id),
        ("Full MP: Phys-6+Eh (CV) vs Trivial-5+Eh", y, sc_p6_e, sc_triv5e, cs_id),
        ("Full MP: Phys-6+Eh (CV) vs PRIS-2+Eh", y, sc_p6_e, sc_pris2e, cs_id),
        ("On-Hull: Psi0_core (0-fit) vs -E_hull", y[m_on], P["Psi0_core"][m_on], sc_eh[m_on], cs_id[m_on]),
        ("Gray Zone: Psi0_core (0-fit) vs -E_hull", y[m_gray], P["Psi0_core"][m_gray], sc_eh[m_gray], cs_id[m_gray]),
        ("Gray Zone: Psi0_full (0-fit) vs -E_hull", y[m_gray], P["Psi0_full"][m_gray], sc_eh[m_gray], cs_id[m_gray]),
        ("Gray Zone: Psi0_full+Eh (0-fit) vs -E_hull", y[m_gray], P["Psi0_full+Eh"][m_gray], sc_eh[m_gray], cs_id[m_gray]),
        ("Gray Zone: Phys-6+Eh (CV) vs -E_hull", y[m_gray], sc_p6_e[m_gray], sc_eh[m_gray], cs_id[m_gray]),
        ("Metastable >0.10: Psi0_full (0-fit) vs -E_hull", y[m_abv], P["Psi0_full"][m_abv], sc_eh[m_abv], cs_id[m_abv]),
        ("Clean Chron. ICSD q=0.8: Psi0_full (0-fit) vs -E_hull", prosp_q80_clean["y_fut"], prosp_q80_clean["scs"]["Psi0_full (0-fit)"], prosp_q80_clean["scs"]["-E_hull"], prosp_q80_clean["cs"]),
        ("Clean Chron. ICSD q=0.8: Psi0_full+Eh (0-fit) vs -E_hull", prosp_q80_clean["y_fut"], prosp_q80_clean["scs"]["Psi0_full+Eh (0-fit)"], prosp_q80_clean["scs"]["-E_hull"], prosp_q80_clean["cs"]),
        ("Clean Chron. ICSD q=0.8: Phys-6+Eh vs -E_hull", prosp_q80_clean["y_fut"], prosp_q80_clean["scs"]["Phys-6+Eh (OOF-CS)"], prosp_q80_clean["scs"]["-E_hull"], prosp_q80_clean["cs"]),
        ("Clean Chron. ICSD q=0.8: Phys-6+Eh vs PRIS-2+Eh", prosp_q80_clean["y_fut"], prosp_q80_clean["scs"]["Phys-6+Eh (OOF-CS)"], prosp_q80_clean["scs"]["PRIS-2+Eh (OOF-CS)"], prosp_q80_clean["cs"]),
    ]
    for title, yy, sa, sb, cl in boot_specs:
        oa, ob, df, lo, hi, z, p = exact_cluster_bootstrap_auroc_diff(yy, sa, sb, cl, n_boot=500, seed=123)
        print(f"  {title:50s} | {oa:.4f} vs {ob:.4f} | d={df:+.4f} [{lo:+.4f}, {hi:+.4f}] z={z:+.1f} p={p:.2e}")
        if "vs -E_hull" in title and not title.startswith("Full MP: Psi0_core (0-fit)") and not title.startswith("Full MP: Psi0_full (0-fit)"):
            assert lo > 0.0 and p < 1e-3, f"Bootstrap failed on {title}"
        if "Phys-6+Eh" in title:
            assert lo > 0.0 and p < 1e-5, f"Bootstrap failed on {title}"

    elapsed = time.time() - t0
    print("\n" + "=" * 100)
    print(f"ALL 8 VERIFICATION SUITES PASSED SUCCESSFULLY in {elapsed:.1f}s (exit 0).")
    print("=" * 100)


if __name__ == "__main__":
    main()
