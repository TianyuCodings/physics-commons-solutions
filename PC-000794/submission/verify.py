#!/usr/bin/env python3
"""
Self-contained offline verification script for Physics Commons PC-000794:
"Mechanistic origin of basal metabolic scaling and its curvature in endotherms"

Dependencies: Python 3 stdlib + numpy + scipy ONLY (no network, no external paths).
Reproduces and asserts every theorem, bound, counterexample, and empirical statistic in SOLUTION.md.
"""

import csv
import math
import re
import time
from pathlib import Path

import numpy as np
from scipy import stats
from scipy.integrate import solve_ivp
from scipy.linalg import cho_factor, cho_solve
from scipy.optimize import brentq, minimize, minimize_scalar

DATA_DIR = Path(__file__).resolve().parent / "data"
LN2 = math.log(2.0)
LN10 = math.log(10.0)
B2_FACTOR = LN10 / 2.0  # beta2_eff = (ln 10 / 2) * kappa
NC_SHREW = float(2 ** 25)  # 33,554,432 capillaries (Savage, Deeds & Fontana 2008: N_S = 25, n = 2)


# ============================================================================
# Helper functions: OLS, Ballesteros, FWL decomposition, Newick & Pagel-lambda PGLS
# ============================================================================

def ols_fit(X, y):
    n, p = X.shape
    beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    rss = float(np.sum(resid ** 2))
    s2 = rss / (n - p)
    XtX_inv = np.linalg.inv(X.T @ X)
    se = np.sqrt(np.diag(s2 * XtX_inv))
    meat = (X * resid[:, None]).T @ (X * resid[:, None])
    se_hc0 = np.sqrt(np.diag(XtX_inv @ meat @ XtX_inv))
    tvals = beta / se
    pvals = 2.0 * stats.t.sf(np.abs(tvals), df=n - p)
    return {
        "beta": beta, "se": se, "se_hc0": se_hc0,
        "t": tvals, "p": pvals, "rss": rss, "n": n
    }


def fit_ballesteros(M, y10):
    """Exact profile least-squares fit of Ballesteros et al. (2018): B = a*M + b*M^(2/3)."""
    x10 = np.log10(M)
    M13 = M ** (1.0 / 3.0)

    def rss_log_r(log_r):
        r = math.exp(log_r)
        shape = (2.0 / 3.0) * x10 + np.log10(1.0 + r * M13)
        logb = float(np.mean(y10 - shape))
        return float(np.sum((y10 - (logb + shape)) ** 2))

    res = minimize_scalar(rss_log_r, bounds=(-25.0, 15.0), method="bounded", options={"xatol": 1e-10})
    rss_0 = float(np.sum((y10 - (np.mean(y10 - (2.0 / 3.0) * x10) + (2.0 / 3.0) * x10)) ** 2))
    if rss_0 <= res.fun:
        return rss_0, 0.0, float("inf")
    r_opt = math.exp(res.x)
    return float(res.fun), r_opt, (1.0 / r_opt) ** 3


def simpson_fwl_decomp(x, y, groups):
    """Exact Frisch-Waugh-Lovell decomposition of pooled OLS beta2 into within-group + grade shifts."""
    n = len(x)
    X1 = np.column_stack([np.ones(n), x])
    zt = x ** 2 - X1 @ np.linalg.lstsq(X1, x ** 2, rcond=None)[0]
    Szz = float(np.sum(zt ** 2))
    b2_pool = float(np.sum(zt * y) / Szz)

    ug = sorted(set(groups))
    G = len(ug)
    gmap = {g: i for i, g in enumerate(ug)}
    gidx = np.array([gmap[g] for g in groups], dtype=int)
    D = np.zeros((n, G))
    D[np.arange(n), gidx] = 1.0

    # Group fixed-intercept quadratic model
    X_fe = np.column_stack([D, x, x ** 2])
    coef_fe = np.linalg.lstsq(X_fe, y, rcond=None)[0]
    a_hat = coef_fe[:G]
    b1_fe = float(coef_fe[G])
    b2_fe = float(coef_fe[G + 1])
    resid_fe = y - X_fe @ coef_fe
    s2_fe = float(np.sum(resid_fe ** 2)) / (n - G - 2)
    cov_fe = s2_fe * np.linalg.pinv(X_fe.T @ X_fe)
    se_b2_fe = float(np.sqrt(cov_fe[G + 1, G + 1]))

    a_mean = float(np.mean(a_hat[gidx]))
    contribs = {}
    counts = {}
    mean_x = {}
    mean_zt = {}
    for j, g in enumerate(ug):
        mk = (gidx == j)
        counts[g] = int(np.sum(mk))
        mean_x[g] = float(np.mean(x[mk]))
        mean_zt[g] = float(np.mean(zt[mk]))
        contribs[g] = float((a_hat[j] - a_mean) * np.sum(zt[mk]) / Szz)
    delta_grade = sum(contribs.values())
    assert abs((b2_fe + delta_grade) - b2_pool) < 1e-11, "FWL identity failed"

    # Group fixed-intercept + fixed-slope quadratic model
    cols = [D]
    for j in range(G):
        mk = (gidx == j)
        if np.sum(mk) >= 2 and np.std(x[mk]) > 1e-10:
            col = np.zeros(n)
            col[mk] = x[mk]
            cols.append(col[:, None])
    cols.append((x ** 2)[:, None])
    X_fe2 = np.hstack(cols)
    coef_fe2 = np.linalg.lstsq(X_fe2, y, rcond=None)[0]
    b2_fe2 = float(coef_fe2[-1])
    resid_fe2 = y - X_fe2 @ coef_fe2
    s2_fe2 = float(np.sum(resid_fe2 ** 2)) / max(n - X_fe2.shape[1], 1)
    se_b2_fe2 = float(np.sqrt(s2_fe2 * np.linalg.pinv(X_fe2.T @ X_fe2)[-1, -1]))

    return {
        "b2_pool": b2_pool, "b1_fe": b1_fe, "b2_fe": b2_fe, "se_b2_fe": se_b2_fe,
        "t_b2_fe": b2_fe / se_b2_fe,
        "delta_grade": delta_grade, "frac_grade": delta_grade / b2_pool,
        "b2_fe2": b2_fe2, "se_b2_fe2": se_b2_fe2, "t_b2_fe2": b2_fe2 / se_b2_fe2,
        "contribs": contribs, "a_hat": {g: float(a_hat[j] - a_mean) for j, g in enumerate(ug)},
        "counts": counts, "mean_x": mean_x, "mean_zt": mean_zt,
    }


def parse_newick_file(path):
    raw_txt = Path(path).read_text(encoding="utf-8")
    txt = re.sub(r"\[[^\]]*\]", "", raw_txt)
    start = txt.find("(")
    end = txt.find(";", start)
    s = txt[start:end] if end != -1 else txt[start:]
    tokens = re.findall(r"\(|\)|,|;|:[+-]?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?|[^\s(),;:]+", s)
    parent, length, name, children = [-1], [0.0], [""], [[]]
    cur = 0
    for tok in tokens:
        if tok == "(":
            nid = len(parent)
            parent.append(cur); length.append(0.0); name.append(""); children.append([])
            children[cur].append(nid); cur = nid
        elif tok == ",":
            cur = parent[cur]
            nid = len(parent)
            parent.append(cur); length.append(0.0); name.append(""); children.append([])
            children[cur].append(nid); cur = nid
        elif tok == ")":
            cur = parent[cur]
        elif tok == ";":
            break
        elif tok.startswith(":"):
            length[cur] = float(tok[1:])
        else:
            name[cur] = tok.strip("'\"")
    return parent, length, name, children


def build_vcv(parent, length, name, children, target_tips):
    tip_to_node = {nm: idx for idx, nm in enumerate(name) if nm and len(children[idx]) == 0}
    k = len(target_tips)
    node_tips = {}
    for idx, t in enumerate(target_tips):
        u = tip_to_node[t]
        while u != -1:
            node_tips.setdefault(u, []).append(idx)
            u = parent[u]
    C = np.zeros((k, k), dtype=float)
    for u, tlist in node_tips.items():
        if u == 0 or length[u] == 0.0:
            continue
        arr = np.array(tlist, dtype=np.int32)
        C[np.ix_(arr, arr)] += length[u]
    return C


def pagel_pgls(X, y, C, reml=True):
    n, p = X.shape
    diagC = np.diag(C).copy()
    offC = C - np.diag(diagC)

    def neg_loglik(lam):
        V = np.diag(diagC) + lam * offC
        try:
            cf = cho_factor(V, lower=True, check_finite=False)
        except np.linalg.LinAlgError:
            return 1e15
        logdetV = 2.0 * float(np.sum(np.log(np.diag(cf[0]))))
        VinvX = cho_solve(cf, X, check_finite=False)
        Vinvy = cho_solve(cf, y, check_finite=False)
        XtVinvX = X.T @ VinvX
        try:
            cf_x = cho_factor(XtVinvX, lower=True, check_finite=False)
        except np.linalg.LinAlgError:
            return 1e15
        beta = cho_solve(cf_x, X.T @ Vinvy, check_finite=False)
        r = y - X @ beta
        quad = float(r @ cho_solve(cf, r, check_finite=False))
        if quad <= 0.0:
            return 1e15
        if reml:
            logdet_x = 2.0 * float(np.sum(np.log(np.diag(cf_x[0]))))
            return 0.5 * (logdetV + logdet_x + (n - p) * (math.log(quad / (n - p)) + 1.0))
        return 0.5 * (logdetV + n * (math.log(quad / n) + 1.0))

    grid = np.linspace(0.0, 1.0, 11)
    vals = [neg_loglik(g) for g in grid]
    bi = int(np.argmin(vals))
    res = minimize_scalar(
        neg_loglik, bounds=(grid[max(0, bi - 1)], grid[min(10, bi + 1)]),
        method="bounded", options={"xatol": 1e-6}
    )
    lam_hat, best_nll = float(res.x), float(res.fun)
    for ep in (0.0, 1.0):
        v = neg_loglik(ep)
        if v < best_nll:
            best_nll, lam_hat = v, ep

    V = np.diag(diagC) + lam_hat * offC
    cf = cho_factor(V, lower=True, check_finite=False)
    VinvX = cho_solve(cf, X, check_finite=False)
    Vinvy = cho_solve(cf, y, check_finite=False)
    XtVinvX_inv = np.linalg.inv(X.T @ VinvX)
    beta = XtVinvX_inv @ (X.T @ Vinvy)
    r = y - X @ beta
    s2 = float(r @ cho_solve(cf, r, check_finite=False)) / (n - p)
    se = np.sqrt(np.diag(s2 * XtVinvX_inv))
    tvals = beta / se
    pvals = 2.0 * stats.t.sf(np.abs(tvals), df=n - p)
    return {"lam": lam_hat, "beta": beta, "se": se, "t": tvals, "p": pvals, "n": n}


def load_csv(name):
    with open(DATA_DIR / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ============================================================================
# SECTION 1: Theorem 1 — Physical-Capillary Curvature Ceiling (Proved Classes)
#            & Sharp Concave-Transition Boundary Counterexample
# ============================================================================

def verify_theorem1(mcnab_rows):
    print("=" * 88)
    print("SECTION 1: THEOREM 1 — CURVATURE CEILING (STANDARD & AFFINE/CONVEX RULES) & COUNTEREXAMPLE")
    print("=" * 88)

    # 1A. Verify Canonical / RG Fixed-Nbar exact phase-space identity (strictly concave)
    max_id_err = 0.0
    for n in [2.0, 3.0, 4.0]:
        for q in [0.15, 1.0 / 3.0, 0.5, 0.8]:
            nbar_thresh = 1.0 / (n ** q - 1.0)
            for nbar in [nbar_thresh + 0.5, 10.0, 24.0]:
                if nbar <= nbar_thresh:
                    continue
                A = (n ** (q * (1.0 - nbar))) / (n ** q - 1.0)
                B0 = nbar - 1.0 / (n ** q - 1.0)
                for Nc in [1e6, NC_SHREW, 1e11]:
                    y = math.log(Nc)
                    S = A * math.exp(q * y) + B0
                    Sp = A * q * math.exp(q * y)
                    Spp = A * (q ** 2) * math.exp(q * y)
                    phi = Sp / S
                    neg_phip = (Sp ** 2 - Spp * S) / (S ** 2)
                    alpha = 1.0 / (1.0 + phi)
                    kappa = neg_phip * (alpha ** 3)
                    kappa_id = -alpha * (1.0 - alpha) * ((1.0 + q) * alpha - 1.0)
                    max_id_err = max(max_id_err, abs(kappa - kappa_id))
                    assert kappa < 0.0, "Canonical/RG fixed-Nbar must be strictly concave"
    print(f"[1A] Canonical/RG Fixed-Nbar exact phase-space identity max error: {max_id_err:.2e} (all kappa < 0)")
    assert max_id_err < 1e-14

    # 1B. Exhaustive verification of Theorem 1A across the three standard transition rules
    # (fixed distal count Nbar >= 0, fixed proximal count kbar >= 0, proportional transition kbar = gamma*N)
    # for all 0 <= q2 <= q1 (symmetric and asymmetric WBE networks)
    print("\n[1B] Theorem 1A Ceiling (Fixed-Nbar, FH, PT; 0 <= q2 <= q1): kappa <= min(a^3/y^2, a(1-a)^2) <= y/(y+1)^3 (strict on a^3/y^2 & y/(y+1)^3)")
    for Nc in [1e6, 1e7, NC_SHREW, 1e8]:
        y = math.log(Nc)
        bound_uncond = y / ((y + 1.0) ** 3)
        bound_a75 = (0.75 ** 3) / (y ** 2)
        max_k_pt = -1.0
        max_k_pt_a85 = -1.0
        max_k_pt_a75 = -1.0
        max_y2nphip = 0.0
        for n in [2.0, 3.0, 4.0]:
            lnn = math.log(n)
            for q2 in [0.0, 1e-5, 0.05, 0.2, 0.5]:
                for q1 in np.geomspace(max(q2, 1e-5), 20.0, 40):
                    for gamma in np.concatenate([[0.0], np.geomspace(1e-4, 1.0, 35)]):
                        p1 = (1.0 - gamma) * q2
                        p2 = p1 + gamma * q1
                        if p2 * y > 350.0:
                            continue
                        v1 = q1 * lnn
                        if q2 == 0.0:
                            e_v1m1 = math.expm1(v1)
                            C = math.exp(v1) / e_v1m1
                            D = 1.0 / e_v1m1
                            s = (1.0 - gamma) / lnn
                            ea = math.exp(p2 * y)
                            S = C * ea - D + s * y
                            Sp = C * p2 * ea + s
                            Spp = C * (p2 ** 2) * ea
                        else:
                            v2 = q2 * lnn
                            e_v1m1 = math.expm1(v1)
                            e_v2m1 = math.expm1(v2)
                            ep1 = math.exp(p1 * y)
                            ep2 = math.exp(p2 * y)
                            S = math.expm1(p1 * y) / e_v2m1 + ep1 * math.expm1(v1 + gamma * q1 * y) / e_v1m1
                            A = math.exp(v1) / e_v1m1
                            B = (math.exp(v2) * math.expm1(v1 - v2)) / (e_v1m1 * e_v2m1)
                            Sp = A * p2 * ep2 + B * p1 * ep1
                            Spp = A * (p2 ** 2) * ep2 + B * (p1 ** 2) * ep1
                        phi = Sp / S
                        neg_phip = (Sp * Sp - Spp * S) / (S * S)
                        alpha = 1.0 / (1.0 + phi)
                        kappa = neg_phip * (alpha ** 3)
                        assert neg_phip < 1.0 / (y * y) + 1e-15, "Theorem 1 core inequality violated"
                        assert neg_phip <= phi * phi + 1e-15, "Convexity inequality violated"
                        assert kappa < bound_uncond + 1e-15, "Unconditional Theorem 1 ceiling violated"
                        if neg_phip > 0:
                            max_y2nphip = max(max_y2nphip, neg_phip * y * y)
                        if kappa > max_k_pt:
                            max_k_pt = kappa
                        if alpha <= 0.85 and kappa > max_k_pt_a85:
                            max_k_pt_a85 = kappa
                        if alpha <= 0.75 and kappa > max_k_pt_a75:
                            max_k_pt_a75 = kappa

        # Also check Small-Nbar (Nbar >= 0) & FH (kbar >= 0)
        for n in [2.0, 3.0]:
            lnn = math.log(n)
            for q1 in np.geomspace(1e-4, 2.0, 25):
                v1 = q1 * lnn
                nbar_lim = min(1.0 / math.expm1(v1), y / lnn)
                for frac in [0.0, 0.25, 0.5, 0.9]:
                    nbar = frac * nbar_lim
                    A = math.exp(q1 * (1.0 - nbar) * lnn) / math.expm1(v1)
                    B0 = 1.0 / math.expm1(v1) - nbar
                    S = A * math.exp(q1 * y) - B0
                    Sp = A * q1 * math.exp(q1 * y)
                    Spp = q1 * Sp
                    phi = Sp / S
                    neg_phip = (Sp * Sp - Spp * S) / (S * S)
                    kappa = neg_phip / ((1.0 + phi) ** 3)
                    assert neg_phip < 1.0 / (y * y) + 1e-15
                    assert kappa < bound_uncond + 1e-15
                for kbar in [0.0, 2.0, 5.0, 10.0]:
                    A0 = math.expm1((kbar + 1.0) * v1) / math.expm1(v1) - kbar
                    assert A0 >= 1.0 - 1e-12
                    u = y + A0 * lnn
                    kappa_fh = u / ((u + 1.0) ** 3)
                    assert kappa_fh < bound_uncond

        print(
            f"  Nc={Nc:10.3e} (y={y:6.3f}): thm ceiling={bound_uncond:.6f} (b2_eff={bound_uncond*B2_FACTOR:.6f}) | "
            f"grid max={max_k_pt:.6f} | a<=0.85 max={max_k_pt_a85:.6f} | "
            f"a<=0.75 thm={bound_a75:.6f} (grid={max_k_pt_a75:.6f})"
        )
        assert max_y2nphip < 1.0
        if abs(Nc - NC_SHREW) < 1.0:
            assert abs(bound_uncond - 0.002814) < 1e-5
            assert max_k_pt < 0.00265
            assert max_k_pt_a75 < 0.00012

    # 1B-ext. Verify Theorem 1B: Exact curvature decomposition for general C^2 kbar(N) at q2 = 0
    # and strict extension of Theorem 1 ceiling to ALL affine or convex kbar(N) (kbar''(N) >= 0)
    print("\n[1B-ext] Theorem 1B Extension (q2=0, general C^2 affine/convex kbar(N), kbar''(N) >= 0):")
    min_d0 = float("inf")
    min_d1 = float("inf")
    max_R_aff = 0.0
    for v in np.geomspace(1e-5, 20.0, 60):
        ex = math.expm1(v)
        D0 = 1.0 / ex
        for K in [0.0, 0.05, 0.5, 2.0, 10.0, 25.0]:
            if v * (K + 1.0) > 150.0:
                continue
            X = math.exp(v * (K + 1.0)) / ex
            M0 = math.expm1(v * (K + 1.0)) / ex
            assert v * X - 1.0 > 0.0
            d0 = M0 * (2.0 * v * X - 1.0 - v * v * X * D0) - (K * K) * (v * v * X)
            d1 = (2.0 * v * X - 1.0) + v * v * X * (M0 - D0 - 2.0 * K)
            min_d0 = min(min_d0, d0)
            min_d1 = min(min_d1, d1)
            assert d0 > 0.0 and d1 > 0.0
            for L in [0.0, 0.5, 5.0, 25.0, 100.0]:
                N_val = K + L
                if N_val == 0.0:
                    continue
                S = M0 + L
                W = 2.0 * v * X - 1.0 + v * v * X * (L - D0)
                assert W > 0.0
                g_star = (v * X - 1.0) / W
                assert 0.0 < g_star < 1.0
                R_star = (N_val * N_val * v * v * X) / (S * W)
                max_R_aff = max(max_R_aff, R_star)
                assert R_star < 1.0
    # Spot-check explicit strictly convex nonlinear rules (kbar''(N) > 0), including positive-kappa regimes
    max_conv_ratio = -1e9
    saw_pos_conv = False
    for q1, a2 in [(1.0 / 3.0, 0.01), (2.0 / 3.0, 0.01), (0.05, 0.0005), (0.2, 0.0002)]:
        v = q1 * LN2
        ex = math.expm1(v)
        D0 = 1.0 / ex
        for N_val in np.linspace(25.0, 45.0, 41):
            y = N_val * LN2
            K = a2 * ((N_val - 25.0) ** 2)
            g = 2.0 * a2 * (N_val - 25.0)
            kpp = 2.0 * a2
            assert 0.0 <= K <= N_val and 0.0 <= g <= 1.0
            X = math.exp(v * (K + 1.0)) / ex
            S = (X - D0) + (N_val - K)
            Sp = (v * g / LN2) * X + (1.0 - g) / LN2
            Spp_aff = ((v * g / LN2) ** 2) * X
            Spp = Spp_aff + (kpp / (LN2 ** 2)) * (v * X - 1.0)
            phi = Sp / S
            alpha = 1.0 / (1.0 + phi)
            kappa = ((Sp * Sp - Spp * S) / (S * S)) * (alpha ** 3)
            cu = y / ((y + 1.0) ** 3)
            assert kappa < cu
            if kappa > 0.0:
                saw_pos_conv = True
            max_conv_ratio = max(max_conv_ratio, kappa / cu)
    assert saw_pos_conv
    print(
        f"  Exact affine discriminant positivity: min Delta_0={min_d0:.2e} > 0, min Delta_1={min_d1:.2e} > 0 | "
        f"max Q(gamma_*)/S^2 = {max_R_aff:.6f} < 1 | convex-rule max kappa/ceiling = {max_conv_ratio:.4f}"
    )

    # 1C. Self-consistent Womersley fluid transition (W = 1, omega ~ Nc / Vb = 1 / S(y))
    print("\n[1C] Self-Consistent Womersley Transition (n=2, q=1/3, Nbar = 1.5*log2(S) + N0):")
    q = 1.0 / 3.0
    y_shrew = math.log(NC_SHREW)
    for nbar0 in [10.0, 15.0, 20.0, 24.0]:
        N_s = y_shrew / LN2
        S_s = (2.0 ** (q * (N_s - nbar0 + 1.0)) - 1.0) / (2.0 ** q - 1.0) + nbar0
        N0 = nbar0 - 1.5 * math.log(S_s) / LN2

        def solve_logS(yy):
            N = yy / LN2
            def f(nb):
                S = (2.0 ** (q * (N - nb + 1.0)) - 1.0) / (2.0 ** q - 1.0) + nb
                return nb - (1.5 * math.log(S) / LN2 + N0)
            nb = brentq(f, -20.0, N + 20.0)
            S = (2.0 ** (q * (N - nb + 1.0)) - 1.0) / (2.0 ** q - 1.0) + nb
            return math.log(S)

        h = 1e-4
        res_pts = []
        for dec in [0.0, 3.0, 6.0]:
            yy = y_shrew + dec * LN10
            lm, l0, lp = solve_logS(yy - h), solve_logS(yy), solve_logS(yy + h)
            phi = (lp - lm) / (2.0 * h)
            phip = (lp - 2.0 * l0 + lm) / (h * h)
            al = 1.0 / (1.0 + phi)
            ka = -phip * (al ** 3)
            res_pts.append((al, ka))
            assert ka < 0.0, "Womersley transition for physiological Nbar >= 10 must be concave"
            assert al > 9.0 / 11.0 - 1e-3, "Womersley slope must exceed asymptotic 9/11 = 0.8182"
        print(
            f"  Nbar(shrew)={nbar0:4.1f}: alpha(0,3,6 dec)={[round(p[0],4) for p in res_pts]}, "
            f"kappa={[round(p[1],6) for p in res_pts]}"
        )

    # 1D. Replication of Kolokotrones et al. (2010) Unconstrained vs. Physically-Constrained PT/Affine Fit on McNab
    print("\n[1D] Kolokotrones et al. (2010) Unconstrained vs. Physically-Constrained PT/Affine Fit (McNab N=636):")
    M = np.array([float(r["mass_g"]) for r in mcnab_rows])
    B = np.array([float(r["bmr_w"]) for r in mcnab_rows])
    x10, y10 = np.log10(M), np.log10(B)
    N_sp = len(M)
    lin_res = ols_fit(np.column_stack([np.ones(N_sp), x10]), y10)
    quad_res = ols_fit(np.column_stack([np.ones(N_sp), x10, x10 ** 2]), y10)

    def rss_unconstrained_c1_zero(params):
        c0, log_c2, log_pm1 = params
        c2 = math.exp(log_c2)
        p = 1.0 + math.exp(log_pm1)
        lnB = (np.column_stack([np.ones(N_sp), x10, x10 ** 2]) @ quad_res["beta"]) * LN10
        for _ in range(40):
            Bc = np.exp(np.clip(lnB, -30, 30))
            val = c0 * Bc + c2 * (Bc ** p) - M
            dval = Bc * (c0 + c2 * p * (Bc ** (p - 1.0)))
            if np.any(dval <= 0.0):
                return 1e9
            step = val / dval
            lnB -= np.clip(step, -2.0, 2.0)
            if np.max(np.abs(step)) < 1e-12:
                break
        Bc = np.exp(np.clip(lnB, -30, 30))
        if np.max(np.abs(c0 * Bc + c2 * (Bc ** p) - M) / M) > 1e-7:
            return 1e9
        return float(np.sum((y10 - lnB / LN10) ** 2))

    r_nm = minimize(
        rss_unconstrained_c1_zero, [-15.0, math.log(80.0), math.log(0.25)],
        method="Nelder-Mead", options={"maxiter": 20000, "xatol": 1e-12, "fatol": 1e-12}
    )
    r_opt = minimize(rss_unconstrained_c1_zero, r_nm.x, method="BFGS")
    c0, c2, p_fit = float(r_opt.x[0]), math.exp(r_opt.x[1]), 1.0 + math.exp(r_opt.x[2])
    q_fit = p_fit - 1.0
    nbar_upper_koko = 1.0 / (2.0 ** q_fit - 1.0)

    M_min = float(M.min())
    idx_min = int(np.argmin(M))
    lnB_min = math.log(B[idx_min])
    for _ in range(40):
        b = math.exp(lnB_min)
        lnB_min -= (c0 * b + c2 * (b ** p_fit) - M_min) / (b * (c0 + c2 * p_fit * (b ** (p_fit - 1.0))))
    B_hat_min = math.exp(lnB_min)
    R_fit = abs(c0) * (B_hat_min ** (-q_fit)) / c2
    nNc_upper = R_fit ** (-1.0 / q_fit)
    Nc_min_upper = nNc_upper / 2.0  # for n >= 2
    violation_factor = NC_SHREW / Nc_min_upper

    M_max = float(M.max())
    idx_max = int(np.argmax(M))
    lnB_max = math.log(B[idx_max])
    for _ in range(40):
        b = math.exp(lnB_max)
        lnB_max -= (c0 * b + c2 * (b ** p_fit) - M_max) / (b * (c0 + c2 * p_fit * (b ** (p_fit - 1.0))))
    B_hat_max = math.exp(lnB_max)
    Nc_max_upper = Nc_min_upper * (B_hat_max / B_hat_min)

    # Physically constrained fit across PT / fixed-Nbar / FH / general affine q2=0 (Nc(M_min) >= 2^25)
    logM_ratio = np.log(M / M_min)

    def rss_phys_pt_boundary(log_q, Nc_floor=NC_SHREW):
        qv = math.exp(log_q)
        y_min = math.log(Nc_floor)
        v = qv * LN2
        C = math.exp(v) / math.expm1(v)
        D = 1.0 / math.expm1(v)
        F0 = y_min + math.log(C * math.exp(qv * y_min) - D)
        F_target = F0 + logM_ratio
        y_arr = y_min + (1.0 / (1.0 + qv)) * logM_ratio
        for _ in range(30):
            ea = np.exp(qv * y_arr)
            S = C * ea - D
            Sp = C * qv * ea
            y_arr -= (y_arr + np.log(S) - F_target) / (1.0 + Sp / S)
        y_shape = y_arr / LN10
        intercept = float(np.mean(y10 - y_shape))
        return float(np.sum((y10 - (intercept + y_shape)) ** 2))

    res_phys = minimize_scalar(rss_phys_pt_boundary, bounds=(-4.0, 2.0), method="bounded", options={"xatol": 1e-10})
    rss_phys = float(res_phys.fun)
    q_phys = math.exp(res_phys.x)

    # Also check general affine (gamma in [0,1], k0 in [0,25], q1 > 0, q2 = 0) grid to verify boundary is global optimum
    best_aff_rss = rss_phys
    y_min_25 = math.log(NC_SHREW)
    for gamma in [0.0, 0.25, 0.5, 0.75, 0.9, 1.0]:
        for k0 in [0.0, 12.5, 25.0]:
            delta = k0 - gamma * 25.0
            for q1 in [0.2, 0.39247, 0.6, 1.0]:
                v = q1 * LN2
                if v * (k0 + 1.0 + gamma * 20.0) > 200.0:
                    continue
                ex = math.expm1(v)
                D0 = 1.0 / ex
                X0 = math.exp(v * (k0 + 1.0)) / ex
                F0 = y_min_25 + math.log((X0 - D0) + (25.0 - k0))
                F_target = F0 + logM_ratio
                y_arr = y_min_25 + 0.72 * logM_ratio
                for _ in range(30):
                    Nv = y_arr / LN2
                    kb = gamma * Nv + delta
                    X = np.exp(v * (kb + 1.0)) / ex
                    S = (X - D0) + (Nv - kb)
                    Sp = (v * gamma / LN2) * X + (1.0 - gamma) / LN2
                    step = (y_arr + np.log(S) - F_target) / (1.0 + Sp / S)
                    y_arr -= step
                    if np.max(np.abs(step)) < 1e-12:
                        break
                sh = y_arr / LN10
                r_aff = float(np.sum((y10 - (float(np.mean(y10 - sh)) + sh)) ** 2))
                best_aff_rss = min(best_aff_rss, r_aff)

    dRSS_quad = lin_res["rss"] - quad_res["rss"]
    dRSS_phys = lin_res["rss"] - rss_phys
    dAIC_phys_quad = N_sp * math.log(rss_phys / quad_res["rss"])  # lower bound (ignoring extra WBE params)

    print(f"  Linear OLS RSS = {lin_res['rss']:.6f} | Quadratic OLS RSS = {quad_res['rss']:.6f} (Delta RSS = {dRSS_quad:.6f})")
    print(f"  Unconstrained PT (c1=0): c0={c0:.4f}, c2={c2:.4f}, p={p_fit:.5f} (q={q_fit:.5f}, 1/(2^q-1)={nbar_upper_koko:.3f}), RSS={r_opt.fun:.6f}")
    print(f"  Smallest mammal ({mcnab_rows[idx_min]['species']}, M_min={M_min:.2f} g): B_hat={B_hat_min:.5f} W, |c0|B/(c2 B^p)={R_fit:.6f}")
    print(f"  Implied UPPER BOUND: n*Nc(M_min) <= {nNc_upper:.4f} => Nc(M_min) <= {Nc_min_upper:.4f} capillaries (for n>=2)")
    print(f"  Implied UPPER BOUND at M_max={M_max/1000:.1f} kg ({mcnab_rows[idx_max]['species']}): Nc(M_max) <= {Nc_max_upper:.1f} capillaries")
    print(f"  Physical violation factor vs shrew Nc=2^25 ({NC_SHREW:.3e}): {violation_factor:.2e}x!")
    print(
        f"  Physically constrained PT/affine (Nc_min>=2^25): q={q_phys:.5f}, RSS={rss_phys:.6f} (affine grid min={best_aff_rss:.6f}), "
        f"Delta RSS vs Lin={dRSS_phys:.6f} ({100*dRSS_phys/dRSS_quad:.3f}% of quad gain), Delta AIC vs Quad >= {dAIC_phys_quad:+.2f}"
    )

    assert abs(nbar_upper_koko - 6.181) < 0.05
    assert Nc_min_upper < 1.15
    assert violation_factor > 3.0e7
    assert abs(best_aff_rss - rss_phys) < 1e-6
    assert dAIC_phys_quad > 47.0

    # 1E. Sharpness / Nonlinear Concave Transition Counterexample (Theorem 1C)
    # kbar(N) = 13.17 - 2.21 * ln(1 + exp(-(N - 32.14)/2.21)), n=2, q2=0, q1=2/3 (and q1=1/3 analog), Nc(M_min) = 2^25
    print("\n[1E] Theorem 1C Sharpness — Concave Transition Rule Counterexample (kbar''(N) < 0, Nc(M_min) = 2^25):")

    def kbar_ce(N_arr):
        arg = -(N_arr - 32.14) / 2.21
        sp = np.where(arg > 30.0, arg, np.log1p(np.exp(np.clip(arg, -100.0, 30.0))))
        return 13.17 - 2.21 * sp

    def dkbar_ce(N_arr):
        arg = (N_arr - 32.14) / 2.21
        return 1.0 / (1.0 + np.exp(np.clip(arg, -100.0, 100.0)))

    def d2kbar_ce(N_arr):
        p = dkbar_ce(N_arr)
        return -p * (1.0 - p) / 2.21

    def eval_ce(N_arr, q1_val):
        y_arr = N_arr * LN2
        v = q1_val * LN2
        ex = math.expm1(v)
        D0 = 1.0 / ex
        kb = kbar_ce(N_arr)
        g = dkbar_ce(N_arr)
        kpp = d2kbar_ce(N_arr)
        X = np.exp(v * (kb + 1.0)) / ex
        S = (X - D0) + (N_arr - kb)
        Sp = (v * g / LN2) * X + (1.0 - g) / LN2
        Spp_aff = ((v * g / LN2) ** 2) * X
        Spp = Spp_aff + (kpp / (LN2 ** 2)) * (v * X - 1.0)
        phi = Sp / S
        alpha = 1.0 / (1.0 + phi)
        kappa = ((Sp * Sp - Spp * S) / (S * S)) * (alpha ** 3)
        kappa_aff = ((Sp * Sp - Spp_aff * S) / (S * S)) * (alpha ** 3)
        kappa_nl = (alpha ** 3) * (-kpp / (LN2 ** 2)) * ((v * X - 1.0) / S)
        assert np.max(np.abs(kappa - (kappa_aff + kappa_nl))) < 1e-14
        # Cross-check analytic curvature against central finite differences of ln S(y)
        h = 1e-4
        def logS_only(yy):
            Nv = yy / LN2
            k = kbar_ce(Nv)
            return np.log(np.expm1(v * (k + 1.0)) / ex + (Nv - k))
        lp, l0, lm = logS_only(y_arr + h), logS_only(y_arr), logS_only(y_arr - h)
        al_fd = 1.0 / (1.0 + (lp - lm) / (2.0 * h))
        ka_fd = -((lp - 2.0 * l0 + lm) / (h * h)) * (al_fd ** 3)
        assert np.max(np.abs(alpha - al_fd)) < 1e-7
        assert np.max(np.abs(kappa - ka_fd)) < 1e-6
        return alpha, kappa, kappa_aff, kappa_nl, S

    def fit_ce_mcnab(q1_val):
        v = q1_val * LN2
        ex = math.expm1(v)
        D0 = 1.0 / ex
        def F_and_dF(yy):
            Nv = yy / LN2
            kb = kbar_ce(Nv)
            g = dkbar_ce(Nv)
            X = np.exp(v * (kb + 1.0)) / ex
            S = (X - D0) + (Nv - kb)
            Sp = (v * g / LN2) * X + (1.0 - g) / LN2
            return yy + np.log(S), 1.0 + Sp / S
        F_min, _ = F_and_dF(np.array([y_min_25]))
        F_target = float(F_min[0]) + logM_ratio
        y_sol = y_min_25 + 0.75 * logM_ratio
        for _ in range(30):
            Fv, dFv = F_and_dF(y_sol)
            step = (Fv - F_target) / dFv
            y_sol -= step
            if np.max(np.abs(step)) < 1e-12:
                break
        F_chk, _ = F_and_dF(y_sol)
        assert np.max(np.abs(F_chk - F_target)) < 1e-11
        sh = y_sol / LN10
        intercept = float(np.mean(y10 - sh))
        rss_val = float(np.sum((y10 - (intercept + sh)) ** 2))
        return rss_val, y_sol / LN2

    for q1_lbl, q1_val in [("q1=2/3 (non-canonical beta_< = 2^(-2/3))", 2.0 / 3.0),
                           ("q1=1/3 (canonical area-preserving beta_< = 2^(-1/2))", 1.0 / 3.0)]:
        rss_ce, N_mcnab = fit_ce_mcnab(q1_val)
        Ns = np.linspace(float(N_mcnab.min()), float(N_mcnab.max()), 1500)
        ys = Ns * LN2
        g_vals = dkbar_ce(Ns)
        kpp_vals = d2kbar_ce(Ns)
        assert np.all((g_vals > 0.0) & (g_vals < 1.0))
        assert np.all(kpp_vals < 0.0)
        al, ka, ka_aff, ka_nl, _ = eval_ce(Ns, q1_val)
        cu = ys / ((ys + 1.0) ** 3)
        cs = np.minimum((al ** 3) / (ys ** 2), al * ((1.0 - al) ** 2))
        ip = int(np.argmax(ka))
        ir = int(np.argmax(ka / cs))
        print(
            f"  {q1_lbl}:\n"
            f"    McNab N in [{N_mcnab.min():.3f}, {N_mcnab.max():.3f}], kbar in [{kbar_ce(N_mcnab.min()):.3f}, {kbar_ce(N_mcnab.max()):.3f}], "
            f"alpha in [{al.min():.4f}, {al.max():.4f}]\n"
            f"    Peak kappa = {ka[ip]:.5f} (b2_eff={ka[ip]*B2_FACTOR:.5f}) at N={Ns[ip]:.2f}, alpha={al[ip]:.4f} "
            f"[kappa_aff={ka_aff[ip]:+.5f}, kappa_nonlin={ka_nl[ip]:+.5f}]\n"
            f"    Exceeds ceiling by {ka[ip]/cu[ip]:.2f}x (uncond) and {ka[ip]/cs[ip]:.2f}x (slope-cond at peak; max {ka[ir]/cs[ir]:.2f}x at N={Ns[ir]:.2f})\n"
            f"    McNab RSS (Nc(M_min)=2^25) = {rss_ce:.6f} vs Quadratic OLS RSS = {quad_res['rss']:.6f}"
        )
        if abs(q1_val - 2.0 / 3.0) < 1e-9:
            assert abs(rss_ce - 16.0580) < 1e-3
            assert rss_ce < quad_res["rss"]
            assert ka[ip] / cs[ip] > 49.0
        else:
            assert ka[ip] / cs[ip] > 20.0
            assert al.min() > 0.82


# ============================================================================
# SECTION 2: Theorem 2 — Cumulant Bounds, Ballesteros, & Organ Composition
# ============================================================================

def verify_theorem2(mcnab_rows):
    print("\n" + "=" * 88)
    print("SECTION 2: THEOREM 2 — CUMULANT ENVELOPE, BALLESTEROS [2/3,1], & ORGAN COMPOSITION")
    print("=" * 88)

    # 2A. Ballesteros exact Bhatia-Davis & finite-window integral curvature ceiling
    L_mcnab = math.log(407000.0 / 2.2)
    Delta = 1.0 / 3.0
    kbar_max = (Delta / L_mcnab) * math.tanh(Delta * L_mcnab / 4.0)
    b2_eff_max = kbar_max * B2_FACTOR
    k_pop = (Delta ** 2) / 4.0  # 1/36
    M_mid = math.sqrt(2.2 * 407000.0)
    x1, x2 = math.log(2.2), math.log(407000.0)
    a_bal = M_mid ** (-Delta)

    def alpha_2term(x):
        r = a_bal * math.exp(Delta * x)
        return (2.0 / 3.0) + Delta * (r / (1.0 + r))

    kbar_num = (alpha_2term(x2) - alpha_2term(x1)) / (x2 - x1)
    assert abs(kbar_num - kbar_max) < 1e-14
    print("[2A] Ballesteros [2/3, 1] exact bounds:")
    print(f"  Pointwise Popoviciu ceiling: kappa <= 1/36 = {k_pop:.5f} (beta2_eff <= {k_pop*B2_FACTOR:.5f}, at alpha=5/6)")
    print(f"  Window-averaged ceiling on [2.2g, 407kg] (L={L_mcnab:.3f}): kbar <= {kbar_max:.5f} (beta2_eff <= {b2_eff_max:.5f})")

    # 2B. Literature-parameterized organ-composition + cellular specific-rate model
    # Choices/assumptions explicitly enumerated:
    #  - Reference shares at M0=70 kg human (Gallagher et al. 1998 via Antol & Kozlowski 2020 p. 156):
    #    liver 21.6%, brain 20.2%, heart 8.7%, kidneys 8.2%, skeletal muscle 22.0%, lumped adipose(15%)+residual(4.3%) 19.3%
    #  - Mammalian PGLS organ-mass slopes vs fat-free mass (Antol & Kozlowski 2020 Fig. 1): [0.89, 0.71, 0.92, 0.84, 1.00, 0.99]
    #  - Visceral mass-specific MR slopes (Wang et al. 2001 / Karbowski 2007 via Antol & Kozlowski p. 156): [-0.27, -0.14, -0.12, -0.08]
    #  - Free swept assumption: common cellular slope gamma_m in [-0.20, 0.00] for skeletal muscle and adipose+residual
    print("\n[2B] Literature-Parameterized Organ-Composition + Cellular Model (Swept gamma_m in [-0.20, 0.00]):")
    w_hum = np.array([0.216, 0.202, 0.087, 0.082, 0.220, 0.193])
    M0 = 70000.0
    M_unif = np.geomspace(2.2, 4.0e6, 500)
    M_mcnab = np.array([float(r["mass_g"]) for r in mcnab_rows])

    def eval_org(w, alphas, M_arr):
        w = np.asarray(w, float) / np.sum(w)
        alphas = np.asarray(alphas, float)
        x = np.log(M_arr / M0)[:, None]
        terms = w[None, :] * np.exp(x * alphas[None, :])
        B = terms.sum(axis=1)
        p = terms / B[:, None]
        al = (p * alphas[None, :]).sum(axis=1)
        ka = (p * (alphas[None, :] - al[:, None]) ** 2).sum(axis=1)
        bd = (alphas.max() - al) * (al - alphas.min())
        assert np.all(ka <= bd + 1e-14) and np.all(ka >= -1e-15)
        x10, y10 = np.log10(M_arr), np.log10(B)
        b_lin = np.linalg.lstsq(np.column_stack([np.ones(len(x10)), x10]), y10, rcond=None)[0]
        b_q = np.linalg.lstsq(np.column_stack([np.ones(len(x10)), x10, x10 ** 2]), y10, rcond=None)[0]
        return al, ka, float(b_lin[1]), float(b_q[1]), float(b_q[2])

    _, _, sl_mm, _, b2_mm = eval_org(w_hum, [0.89, 0.71, 0.92, 0.84, 1.00, 0.99], M_unif)
    w_bird = np.array([0.25, 0.08, 0.12, 0.10, 0.30, 0.15])
    _, _, sl_bm, _, b2_bm = eval_org(w_bird, [1.02, 0.69, 0.97, 0.99, 0.96, 0.95], M_unif)
    print(f"  Mammal organ-mass ONLY (PGLS, uniform 2.2g-4t): lin={sl_mm:.4f}, b2={b2_mm:+.4f} (far too steep)")
    print(f"  Bird   organ-mass ONLY (PGLS, uniform 2.2g-4t): lin={sl_bm:.4f}, b2={b2_bm:+.4f} (far too steep)")
    assert sl_mm > 0.84 and sl_bm > 0.90

    print("  Mammal PGLS organ mass + visceral cellular decline (McNab N=636 masses & local slope at 1 kg):")
    b2_preds, lin_preds, al1kg_exact_list, al1kg_quad_list = [], [], [], []
    for gm in [0.00, -0.05, -0.10, -0.11, -0.15, -0.20]:
        alphas = [0.62, 0.57, 0.80, 0.76, 1.00 + gm, 0.99 + gm]
        al_u, _, sl_u, _, b2_u = eval_org(w_hum, alphas, M_unif)
        _, _, sl_m, b1_m, b2_m = eval_org(w_hum, alphas, M_mcnab)
        al_1kg_arr, _, _, _, _ = eval_org(w_hum, alphas, np.array([1000.0, 2000.0]))
        al_1kg_exact = float(al_1kg_arr[0])
        al_1kg_quad = b1_m + 6.0 * b2_m  # local slope at log10(1000 g) = 3
        b2_preds.append(b2_m)
        lin_preds.append(sl_m)
        al1kg_exact_list.append(al_1kg_exact)
        al1kg_quad_list.append(al_1kg_quad)
        print(
            f"    gamma_m={gm:+.2f}: alpha(2.2g)={al_u[0]:.4f}, alpha(1kg)={al_1kg_exact:.4f} (quad:{al_1kg_quad:.4f}), "
            f"alpha(4t)={al_u[-1]:.4f} | McNab-dist(lin={sl_m:.4f}, b1={b1_m:.4f}, b2={b2_m:+.4f})"
        )
    # Assert curvature range AND explicit baseline-slope mismatch (Point 3)
    assert 0.010 < min(b2_preds) < max(b2_preds) < 0.025
    assert 0.663 < min(lin_preds) and max(lin_preds) < 0.672  # well below McNab 0.7181
    assert 0.667 < min(al1kg_exact_list) and max(al1kg_quad_list) < 0.683  # well below terrestrial PGLS 0.711-0.741


# ============================================================================
# SECTION 3: Theorem 3 — Thermal Coupling & White et al. (2022) Invariance
# ============================================================================

def verify_theorem3():
    print("\n" + "=" * 88)
    print("SECTION 3: THEOREM 3B — WHITE ET AL. (2022) EXACT GAUGE & SCALE INVARIANCE")
    print("=" * 88)
    rho0 = 0.01
    rhomat = 0.61 ** 3
    b_repro = 1.137
    eta = float(np.mean([0.5, 0.48, 0.45, 0.29, 0.42, 0.46]))
    Lambda_ref = eta * 120.0 / 100.0
    k_surv = math.log(1000.0)

    def repro_dimless(b, Lambda=Lambda_ref):
        pref = Lambda * (rho0 ** (-0.5 * b))
        u_mat = (rhomat ** (1.0 - b) - rho0 ** (1.0 - b)) / ((1.0 - b) * pref)
        if u_mat >= 1.0:
            return 0.0, u_mat
        def rhs(u, y):
            z = max(y[0], 1e-12)
            dz = pref * (z ** b - z ** b_repro)
            dR = math.exp(-k_surv * u) * pref * (z ** b_repro)
            return [dz, dR]
        sol = solve_ivp(rhs, [u_mat, 1.0], [rhomat, 0.0], rtol=1e-11, atol=1e-13)
        return float(sol.y[1, -1]), u_mat

    opt = minimize_scalar(lambda b: -repro_dimless(b)[0], bounds=(0.1, b_repro - 1e-4), method="bounded", options={"xatol": 1e-9})
    b_star = float(opt.x)
    R_star, umat_star = repro_dimless(b_star)
    print(f"  Dimensionless optimum (Lambda={Lambda_ref:.4f}): b* = {b_star:.5f}, R_tot/M_inf = {R_star:.10f}, u_mat = {umat_star:.5f}")

    def repro_dimensional(b, Lm, Minf, L0):
        M0 = rho0 * Minf
        Mmat = rhomat * Minf
        Mmid = math.sqrt(M0 * Minf)
        a = Lm / (Mmid ** b)
        Tmax = L0 / Lm
        a_repro = eta * a * (Minf ** (b - b_repro))
        t_mat = (Mmat ** (1.0 - b) - M0 ** (1.0 - b)) / ((1.0 - b) * eta * a)
        if t_mat >= Tmax:
            return 0.0
        def rhs(t, y):
            m = max(y[0], 1e-12)
            dm = eta * a * (m ** b) - a_repro * (m ** b_repro)
            dR = math.exp(-k_surv * (t / Tmax)) * a_repro * (m ** b_repro)
            return [dm, dR]
        sol = solve_ivp(rhs, [t_mat, Tmax], [Mmat, 0.0], rtol=1e-11, atol=1e-13)
        return float(sol.y[1, -1]) / Minf

    max_inv_err = 0.0
    for Lm, Minf in [(1.0, 100.0), (1e4, 100.0), (1e7, 100.0), (50.0, 10.0), (50.0, 1e5), (1e6, 1e6)]:
        r_dim = repro_dimensional(b_star, Lm, Minf, 1.2 * Minf)
        err = abs(r_dim - R_star)
        max_inv_err = max(max_inv_err, err)
        print(f"  Dimensional (Lm={Lm:.1e}, Minf={Minf:.1e}, L0=1.2*Minf): R_tot/Minf={r_dim:.10f}, |diff|={err:.2e}")
    assert abs(b_star - 0.75985) < 1e-4
    assert max_inv_err < 1e-11


# ============================================================================
# SECTION 4 & 5: Cross-Dataset Summary, Ballesteros AIC, Tb Curvature, & FWL Decomp
# ============================================================================

def verify_empirical_and_fwl(datasets):
    print("\n" + "=" * 88)
    print("SECTION 4: CROSS-DATASET REGRESSIONS, BALLESTEROS [2/3,1] AIC, & Tb(M) CURVATURE")
    print("=" * 88)

    for label, rows, b_col, has_tb in [
        ("McNab (2008) Mammals", datasets["mcnab"], "bmr_w", True),
        ("Sieg (2009) Mammals", datasets["sieg"], "bmr_mlo2_h", True),
        ("Genoud (2018) Mammals", datasets["genoud"], "bmr_mlo2_h", False),
        ("Clarke (2010) Mammals", datasets["clarke"], "bmr_w", True),
        ("Londono (2015) Birds", datasets["londono"], "bmr_w", False),
        ("Fristoe (2015) Birds", datasets["fristoe"], "bmr_mlo2_h", True),
    ]:
        M = np.array([float(r["mass_g"]) for r in rows])
        B = np.array([float(r[b_col]) for r in rows])
        x, y = np.log10(M), np.log10(B)
        n = len(M)
        lin = ols_fit(np.column_stack([np.ones(n), x]), y)
        quad = ols_fit(np.column_stack([np.ones(n), x, x ** 2]), y)
        rss_bal, _, Mstar = fit_ballesteros(M, y)
        dAIC_bal_lin = n * math.log(rss_bal / lin["rss"])
        dAIC_bal_quad = n * math.log(rss_bal / quad["rss"]) - 2.0
        dAIC_quad_lin = n * math.log(quad["rss"] / lin["rss"]) + 2.0
        print(f"\n{label} (N={n}, M=[{M.min():.1f}, {M.max():.1f}] g):")
        print(f"  Linear:    alpha = {lin['beta'][1]:.4f} +/- {lin['se'][1]:.4f}")
        print(
            f"  Quadratic: b0={quad['beta'][0]:.4f}, b1={quad['beta'][1]:.4f}, "
            f"b2={quad['beta'][2]:+.4f} +/- {quad['se'][2]:.4f} (HC0:{quad['se_hc0'][2]:.4f}, "
            f"t={quad['t'][2]:.2f}, p={quad['p'][2]:.2e})"
        )
        print(
            f"  Ballesteros [2/3,1]: M*={Mstar/1000:.1f} kg, "
            f"dAIC(Bal-Lin)={dAIC_bal_lin:+.2f}, dAIC(Bal-Quad)={dAIC_bal_quad:+.2f}, dAIC(Quad-Lin)={dAIC_quad_lin:+.2f}"
        )

        if "McNab" in label:
            assert n == 636
            assert abs(lin["beta"][1] - 0.7181) < 2e-4
            assert abs(quad["beta"][0] - (-1.5078)) < 2e-4
            assert abs(quad["beta"][1] - 0.5400) < 2e-4
            assert abs(quad["beta"][2] - 0.0322) < 2e-4
            assert dAIC_bal_quad > 6.0
        elif "Sieg" in label:
            assert n == 695
            assert abs(lin["beta"][1] - 0.7152) < 2e-4
            assert abs(quad["beta"][1] - 0.5262) < 2e-4
            assert abs(quad["beta"][2] - 0.0340) < 2e-4
            assert dAIC_bal_quad > 9.0
        elif "Genoud" in label:
            assert n == 817
            assert abs(lin["beta"][1] - 0.7346) < 3e-4
            assert abs(quad["beta"][2] - 0.0213) < 2e-4
            assert dAIC_bal_quad < -5.0
        elif "Londono" in label:
            assert n == 526
            assert lin["beta"][1] < 2.0 / 3.0 - 0.04
            assert dAIC_bal_quad > 32.0

        if has_tb:
            tb_rows = [r for r in rows if r["tb_c"] != ""]
            xt = np.log10(np.array([float(r["mass_g"]) for r in tb_rows]))
            yt = np.log10(np.array([float(r[b_col]) for r in tb_rows]))
            Tb = np.array([float(r["tb_c"]) for r in tb_rows])
            nt = len(tb_rows)
            rtb = ols_fit(np.column_stack([np.ones(nt), xt, xt ** 2]), Tb)
            r_noT = ols_fit(np.column_stack([np.ones(nt), xt, xt ** 2]), yt)
            r_wT = ols_fit(np.column_stack([np.ones(nt), xt, xt ** 2, 1.0 / (Tb + 273.15)]), yt)
            print(
                f"  Tb (n={nt}): Tb(x) c1={rtb['beta'][1]:+.3f}, c2={rtb['beta'][2]:+.4f} +/- {rtb['se'][2]:.4f} (t={rtb['t'][2]:+.2f}) | "
                f"BMR b2: {r_noT['beta'][2]:+.4f} -> {r_wT['beta'][2]:+.4f} (with 1/T, bT={r_wT['beta'][3]:.1f})"
            )
            assert rtb["beta"][2] < 0.01, "Tb(x) must not be strongly convex"
            if "McNab" in label:
                assert nt == 447
                assert abs(r_wT["beta"][2] - 0.0294) < 2e-4
                assert r_wT["beta"][2] > r_noT["beta"][2]
            if "Sieg" in label:
                assert nt == 535
                assert abs(r_wT["beta"][2] - 0.0279) < 2e-4
                assert r_wT["beta"][2] > r_noT["beta"][2]

    # Section 5: Separate reporting of (a) exact full-dataset FWL clade intercept-shift terms,
    # (b) marine-removal-only drops, and (c) combined marine-removal + clade-FE drops (Reviewer Point 2)
    print("\n" + "=" * 88)
    print("SECTION 5: THEOREM 4 — SEPARATED FWL CLADE INTERCEPT-SHIFT vs. MARINE+FE CURVATURE REDUCTION")
    print("=" * 88)

    expected_fwl = {"McNab": 39.4, "Sieg": 23.7, "Genoud": 44.8, "Clarke": 42.9}
    expected_tot = {"McNab": 59.1, "Sieg": 49.0, "Genoud": 71.6, "Clarke": 56.0}

    for key, label, rows, b_col, g_col in [
        ("McNab", "McNab (N=636)", datasets["mcnab"], "bmr_w", "order"),
        ("Sieg", "Sieg (N=695)", datasets["sieg"], "bmr_mlo2_h", "order"),
        ("Genoud", "Genoud (N=817)", datasets["genoud"], "bmr_mlo2_h", "taxon"),
        ("Clarke", "Clarke (N=634)", datasets["clarke"], "bmr_w", "ord_id"),
    ]:
        x = np.log10(np.array([float(r["mass_g"]) for r in rows]))
        y = np.log10(np.array([float(r[b_col]) for r in rows]))
        grps = [r[g_col] for r in rows]
        dec = simpson_fwl_decomp(x, y, grps)

        terr_rows = [r for r in rows if int(r["marine"]) == 0]
        xt = np.log10(np.array([float(r["mass_g"]) for r in terr_rows]))
        yt = np.log10(np.array([float(r[b_col]) for r in terr_rows]))
        qt = ols_fit(np.column_stack([np.ones(len(xt)), xt, xt ** 2]), yt)
        dec_t = simpson_fwl_decomp(xt, yt, [r[g_col] for r in terr_rows])

        pct_fwl = 100.0 * dec["frac_grade"]
        pct_mar_only = 100.0 * (1.0 - float(qt["beta"][2]) / dec["b2_pool"])
        pct_tot = 100.0 * (1.0 - dec_t["b2_fe"] / dec["b2_pool"])

        print(f"\n--- {label} ({len(set(grps))} groups, {len(rows)-len(terr_rows)} marine) ---")
        print(
            f"  [Full-dataset exact FWL] Pooled b2 = {dec['b2_pool']:+.4f} -> Full FE-int b2 = {dec['b2_fe']:+.4f} +/- {dec['se_b2_fe']:.4f} (t={dec['t_b2_fe']:.2f}) | "
            f"Exact clade intercept-shift = {dec['delta_grade']:+.4f} ({pct_fwl:.1f}%)"
        )
        print(
            f"  [Marine removal only]    Terrestrial pooled (N={len(terr_rows)}) b2 = {qt['beta'][2]:+.4f} (t={qt['t'][2]:.2f}) "
            f"[Marine-only drop: {pct_mar_only:.1f}%]"
        )
        print(
            f"  [Marine + Clade FE-int]  Terrestrial FE-int b2 = {dec_t['b2_fe']:+.4f} +/- {dec_t['se_b2_fe']:.4f} (t={dec_t['t_b2_fe']:.2f}) "
            f"[Combined drop vs full pooled: {pct_tot:.1f}%; within-terr FWL: {100*dec_t['frac_grade']:.1f}%]"
        )
        if "Clarke" not in label:
            top = sorted(dec["contribs"].items(), key=lambda kv: -abs(kv[1]))[:6]
            for g, c in top:
                print(
                    f"    FWL {g:20s} (n={dec['counts'][g]:3d}, mean_x={dec['mean_x'][g]:.2f}, "
                    f"zt={dec['mean_zt'][g]:+.2f}, a={dec['a_hat'][g]:+.3f}): {c:+.5f}"
                )
        assert abs(pct_fwl - expected_fwl[key]) < 0.15
        assert abs(pct_tot - expected_tot[key]) < 0.15
        if key == "Genoud":
            assert abs(dec_t["b2_fe"] - 0.0060) < 5e-4
            assert abs(dec_t["t_b2_fe"]) < 1.3

    # Marsupialia vs Terrestrial Eutheria
    print("\n--- Marsupialia vs. Terrestrial Eutheria (OLS) ---")
    MARS_ORDS = {
        "dasyuromorphia", "diprotodontia", "didelphimorphia", "peramelemorphia",
        "paucituberculata", "microbiotheria", "notoryctemorphia", "marsupialia"
    }
    for label, rows, b_col in [
        ("McNab", datasets["mcnab"], "bmr_w"),
        ("Sieg", datasets["sieg"], "bmr_mlo2_h"),
        ("Genoud", datasets["genoud"], "bmr_mlo2_h"),
    ]:
        if label == "Genoud":
            mars = [r for r in rows if r["infraclass"] == "Marsupialia"]
            euth = [r for r in rows if r["infraclass"] == "Eutheria" and int(r["marine"]) == 0]
        else:
            mars = [r for r in rows if r["order"].lower() in MARS_ORDS]
            euth = [r for r in rows if r["order"].lower() not in MARS_ORDS and r["order"].lower() != "monotremata" and int(r["marine"]) == 0]
        for cl, sub in [("Marsupialia", mars), ("Eutheria-terr", euth)]:
            x = np.log10(np.array([float(r["mass_g"]) for r in sub]))
            y = np.log10(np.array([float(r[b_col]) for r in sub]))
            rl = ols_fit(np.column_stack([np.ones(len(x)), x]), y)
            rq = ols_fit(np.column_stack([np.ones(len(x)), x, x ** 2]), y)
            print(f"  {label:6s} {cl:14s} (n={len(sub):3d}): lin={rl['beta'][1]:.4f}+/-{rl['se'][1]:.4f} | b2={rq['beta'][2]:+.4f}+/-{rq['se'][2]:.4f} (t={rq['t'][2]:+.2f}, p={rq['p'][2]:.2e})")
            if cl == "Marsupialia":
                assert abs(rq["t"][2]) < 0.6, "Marsupialia must be linear"
            else:
                assert rq["t"][2] > 4.0, "Terrestrial Eutheria pooled OLS must remain convex"

    # Carnivora marine vs terrestrial check (McNab & Genoud)
    print("\n--- Carnivora Marine vs. Terrestrial Audit ---")
    for label, rows, b_col, g_col in [
        ("McNab", datasets["mcnab"], "bmr_w", "order"),
        ("Genoud", datasets["genoud"], "bmr_mlo2_h", "taxon"),
    ]:
        c_all = [r for r in rows if r[g_col].lower() == "carnivora"]
        c_ter = [r for r in c_all if int(r["marine"]) == 0]
        for tag, sub in [("ALL", c_all), ("TERR", c_ter)]:
            x = np.log10(np.array([float(r["mass_g"]) for r in sub]))
            y = np.log10(np.array([float(r[b_col]) for r in sub]))
            rq = ols_fit(np.column_stack([np.ones(len(x)), x, x ** 2]), y)
            print(f"  {label:6s} Carnivora {tag:4s} (n={len(sub):2d}): b2={rq['beta'][2]:+.4f}+/-{rq['se'][2]:.4f} (t={rq['t'][2]:+.2f})")

    # McNab windowed slopes (small vs large mammals)
    M_mc = np.array([float(r["mass_g"]) for r in datasets["mcnab"]])
    x_mc = np.log10(M_mc)
    y_mc = np.log10(np.array([float(r["bmr_w"]) for r in datasets["mcnab"]]))
    print("\n--- McNab (2008) Windowed Linear Slopes (Small vs. Large Mammals) ---")
    for wlbl, mk in [("M <= 1 kg", M_mc <= 1000.0), ("M <= 10 kg", M_mc <= 10000.0), ("M > 10 kg", M_mc > 10000.0)]:
        rw = ols_fit(np.column_stack([np.ones(mk.sum()), x_mc[mk]]), y_mc[mk])
        print(f"  {wlbl:12s} (n={mk.sum():3d}): slope = {rw['beta'][1]:.4f} +/- {rw['se'][1]:.4f}")

    # Scholander-Irving decomposition in Fristoe birds (OLS) + Passerine/Non-Passerine split
    print("\n--- Scholander-Irving Conductance Decomposition (Fristoe Birds N=211, OLS) ---")
    fr = datasets["fristoe"]
    xf = np.log10(np.array([float(r["mass_g"]) for r in fr]))
    nf = len(xf)
    Bf = np.array([float(r["bmr_mlo2_h"]) for r in fr])
    Cf = np.array([float(r["cmin"]) for r in fr])
    dTf = np.array([float(r["tb_c"]) - float(r["tlc_c"]) for r in fr])
    for lbl, vec in [("BMR", Bf), ("Cmin", Cf), ("Tb - Tlc", dTf)]:
        yl = np.log10(vec)
        rl = ols_fit(np.column_stack([np.ones(nf), xf]), yl)
        rq = ols_fit(np.column_stack([np.ones(nf), xf, xf ** 2]), yl)
        print(f"  {lbl:10s}: lin={rl['beta'][1]:+.4f}+/-{rl['se'][1]:.4f} | b2={rq['beta'][2]:+.4f}+/-{rq['se'][2]:.4f} (t={rq['t'][2]:+.2f})")
    for cl, pred in [("Passeriformes (CSV)", lambda r: r["order"].lower() == "passeriformes"),
                     ("Non-Passeriformes (CSV)", lambda r: r["order"].lower() != "passeriformes")]:
        mk = np.array([pred(r) for r in fr])
        rl = ols_fit(np.column_stack([np.ones(mk.sum()), xf[mk]]), np.log10(Bf[mk]))
        rq = ols_fit(np.column_stack([np.ones(mk.sum()), xf[mk], xf[mk] ** 2]), np.log10(Bf[mk]))
        print(f"  Fristoe {cl:24s} (n={mk.sum():3d}): lin={rl['beta'][1]:.4f}+/-{rl['se'][1]:.4f} | b2={rq['beta'][2]:+.4f}+/-{rq['se'][2]:.4f} (t={rq['t'][2]:+.2f})")


# ============================================================================
# SECTION 6: Pure-SciPy Pagel-lambda REML PGLS on Mammals & Birds
# ============================================================================

def verify_pgls(datasets):
    print("\n" + "=" * 88)
    print("SECTION 6: EXACT PAGEL-LAMBDA REML PGLS ON MAMMALS (FritzTree) & BIRDS (bird.tre)")
    print("=" * 88)

    fp, fl, fn, fc = parse_newick_file(DATA_DIR / "FritzTree.tre")
    ftips = {nm for idx, nm in enumerate(fn) if nm and len(fc[idx]) == 0}

    # McNab on FritzTree
    seen = set(); mc_u = []
    for r in datasets["mcnab"]:
        sp = f"{r['genus']}_{r['species'].split()[-1]}"
        tip = r["tree_name"] if r["tree_name"] in ftips else (sp if sp in ftips else None)
        if tip and tip not in seen:
            seen.add(tip)
            mc_u.append((tip, float(r["mass_g"]), float(r["bmr_w"]),
                         float(r["tb_c"]) if r["tb_c"] != "" else np.nan, int(r["marine"])))
    C_mc = build_vcv(fp, fl, fn, fc, [d[0] for d in mc_u])
    xm = np.log10(np.array([d[1] for d in mc_u]))
    ym = np.log10(np.array([d[2] for d in mc_u]))
    tbm = np.array([d[3] for d in mc_u])
    terr = np.array([d[4] == 0 for d in mc_u])
    mt = np.isfinite(tbm)

    r_mc_all = pagel_pgls(np.column_stack([np.ones(len(xm)), xm, xm ** 2]), ym, C_mc)
    r_mc_wT = pagel_pgls(np.column_stack([np.ones(mt.sum()), xm[mt], xm[mt] ** 2, 1.0 / (tbm[mt] + 273.15)]), ym[mt], C_mc[np.ix_(mt, mt)])
    r_mc_terr = pagel_pgls(np.column_stack([np.ones(terr.sum()), xm[terr], xm[terr] ** 2]), ym[terr], C_mc[np.ix_(terr, terr)])
    mtt = mt & terr
    r_mc_tT = pagel_pgls(np.column_stack([np.ones(mtt.sum()), xm[mtt], xm[mtt] ** 2, 1.0 / (tbm[mtt] + 273.15)]), ym[mtt], C_mc[np.ix_(mtt, mtt)])
    print(f"McNab/Fritz ALL no Tb  (N={r_mc_all['n']}): lam={r_mc_all['lam']:.4f}, b1={r_mc_all['beta'][1]:.4f}, b2={r_mc_all['beta'][2]:+.4f}+/-{r_mc_all['se'][2]:.4f} (t={r_mc_all['t'][2]:.2f}, p={r_mc_all['p'][2]:.3e})")
    print(f"McNab/Fritz ALL w/ Tb  (N={r_mc_wT['n']}): lam={r_mc_wT['lam']:.4f}, b1={r_mc_wT['beta'][1]:.4f}, b2={r_mc_wT['beta'][2]:+.4f}+/-{r_mc_wT['se'][2]:.4f} (t={r_mc_wT['t'][2]:.2f}, p={r_mc_wT['p'][2]:.3e})")
    print(f"McNab/Fritz TERR no Tb (N={r_mc_terr['n']}): lam={r_mc_terr['lam']:.4f}, b1={r_mc_terr['beta'][1]:.4f}, b2={r_mc_terr['beta'][2]:+.4f}+/-{r_mc_terr['se'][2]:.4f} (t={r_mc_terr['t'][2]:.2f}, p={r_mc_terr['p'][2]:.3e}) | alpha(1kg)={r_mc_terr['beta'][1]+6*r_mc_terr['beta'][2]:.4f}")
    print(f"McNab/Fritz TERR w/ Tb (N={r_mc_tT['n']}): lam={r_mc_tT['lam']:.4f}, b1={r_mc_tT['beta'][1]:.4f}, b2={r_mc_tT['beta'][2]:+.4f}+/-{r_mc_tT['se'][2]:.4f} (t={r_mc_tT['t'][2]:.2f}, p={r_mc_tT['p'][2]:.3e}) | alpha(1kg)={r_mc_tT['beta'][1]+6*r_mc_tT['beta'][2]:.4f}")
    assert abs(r_mc_all["beta"][2] - 0.0126) < 2e-4
    assert abs(r_mc_wT["beta"][2] - 0.0216) < 3e-4

    # Sieg on FritzTree
    seen = set(); sg_u = []
    for r in datasets["sieg"]:
        tip = r["species"].replace(" ", "_")
        if tip in ftips and tip not in seen:
            seen.add(tip)
            sg_u.append((tip, float(r["mass_g"]), float(r["bmr_mlo2_h"]),
                         float(r["tb_c"]) if r["tb_c"] != "" else np.nan, int(r["marine"])))
    C_sg = build_vcv(fp, fl, fn, fc, [d[0] for d in sg_u])
    xs = np.log10(np.array([d[1] for d in sg_u]))
    ys = np.log10(np.array([d[2] for d in sg_u]))
    tbs = np.array([d[3] for d in sg_u])
    ts = np.array([d[4] == 0 for d in sg_u])
    mts = np.isfinite(tbs)
    r_sg_all = pagel_pgls(np.column_stack([np.ones(len(xs)), xs, xs ** 2]), ys, C_sg)
    r_sg_terr = pagel_pgls(np.column_stack([np.ones(ts.sum()), xs[ts], xs[ts] ** 2]), ys[ts], C_sg[np.ix_(ts, ts)])
    mtts = mts & ts
    r_sg_tT = pagel_pgls(np.column_stack([np.ones(mtts.sum()), xs[mtts], xs[mtts] ** 2, 1.0 / (tbs[mtts] + 273.15)]), ys[mtts], C_sg[np.ix_(mtts, mtts)])
    print(f"Sieg/Fritz  ALL no Tb  (N={r_sg_all['n']}): lam={r_sg_all['lam']:.4f}, b1={r_sg_all['beta'][1]:.4f}, b2={r_sg_all['beta'][2]:+.4f}+/-{r_sg_all['se'][2]:.4f} (t={r_sg_all['t'][2]:.2f}, p={r_sg_all['p'][2]:.3e})")
    print(f"Sieg/Fritz  TERR no Tb (N={r_sg_terr['n']}): lam={r_sg_terr['lam']:.4f}, b1={r_sg_terr['beta'][1]:.4f}, b2={r_sg_terr['beta'][2]:+.4f}+/-{r_sg_terr['se'][2]:.4f} (t={r_sg_terr['t'][2]:.2f}, p={r_sg_terr['p'][2]:.3e}) | alpha(1kg)={r_sg_terr['beta'][1]+6*r_sg_terr['beta'][2]:.4f}")
    print(f"Sieg/Fritz  TERR w/ Tb (N={r_sg_tT['n']}): lam={r_sg_tT['lam']:.4f}, b1={r_sg_tT['beta'][1]:.4f}, b2={r_sg_tT['beta'][2]:+.4f}+/-{r_sg_tT['se'][2]:.4f} (t={r_sg_tT['t'][2]:.2f}, p={r_sg_tT['p'][2]:.3e}) | alpha(1kg)={r_sg_tT['beta'][1]+6*r_sg_tT['beta'][2]:.4f}")

    # Genoud on FritzTree
    seen = set(); gn_u = []
    for r in datasets["genoud"]:
        tip = r["species"].replace(" ", "_")
        if tip in ftips and tip not in seen:
            seen.add(tip)
            gn_u.append((tip, r["infraclass"], float(r["mass_g"]), float(r["bmr_mlo2_h"]), int(r["marine"])))
    C_gn = build_vcv(fp, fl, fn, fc, [d[0] for d in gn_u])
    xg = np.log10(np.array([d[2] for d in gn_u]))
    yg = np.log10(np.array([d[3] for d in gn_u]))
    gt = np.array([d[4] == 0 for d in gn_u])
    gmars = np.array([d[1] == "Marsupialia" for d in gn_u])
    geuth = np.array([d[1] == "Eutheria" for d in gn_u]) & gt
    r_gn_lin = pagel_pgls(np.column_stack([np.ones(len(xg)), xg]), yg, C_gn)
    r_gn_all = pagel_pgls(np.column_stack([np.ones(len(xg)), xg, xg ** 2]), yg, C_gn)
    r_gn_terr = pagel_pgls(np.column_stack([np.ones(gt.sum()), xg[gt], xg[gt] ** 2]), yg[gt], C_gn[np.ix_(gt, gt)])
    r_gn_mars = pagel_pgls(np.column_stack([np.ones(gmars.sum()), xg[gmars], xg[gmars] ** 2]), yg[gmars], C_gn[np.ix_(gmars, gmars)])
    r_gn_euth = pagel_pgls(np.column_stack([np.ones(geuth.sum()), xg[geuth], xg[geuth] ** 2]), yg[geuth], C_gn[np.ix_(geuth, geuth)])
    print(f"Genoud/Fritz LIN ALL   (N={r_gn_lin['n']}): lam={r_gn_lin['lam']:.4f}, slope={r_gn_lin['beta'][1]:.4f}+/-{r_gn_lin['se'][1]:.4f}")
    print(f"Genoud/Fritz QUAD ALL  (N={r_gn_all['n']}): lam={r_gn_all['lam']:.4f}, b1={r_gn_all['beta'][1]:.4f}, b2={r_gn_all['beta'][2]:+.4f}+/-{r_gn_all['se'][2]:.4f} (t={r_gn_all['t'][2]:.2f}, p={r_gn_all['p'][2]:.3e})")
    print(f"Genoud/Fritz QUAD TERR (N={r_gn_terr['n']}): lam={r_gn_terr['lam']:.4f}, b1={r_gn_terr['beta'][1]:.4f}, b2={r_gn_terr['beta'][2]:+.4f}+/-{r_gn_terr['se'][2]:.4f} (t={r_gn_terr['t'][2]:.2f}, p={r_gn_terr['p'][2]:.3e}) | alpha(1kg)={r_gn_terr['beta'][1]+6*r_gn_terr['beta'][2]:.4f}")
    print(f"Genoud/Fritz QUAD MARS (N={r_gn_mars['n']}): lam={r_gn_mars['lam']:.4f}, b1={r_gn_mars['beta'][1]:.4f}, b2={r_gn_mars['beta'][2]:+.4f}+/-{r_gn_mars['se'][2]:.4f} (t={r_gn_mars['t'][2]:.2f}, p={r_gn_mars['p'][2]:.3e})")
    print(f"Genoud/Fritz QUAD EUTH (N={r_gn_euth['n']}): lam={r_gn_euth['lam']:.4f}, b1={r_gn_euth['beta'][1]:.4f}, b2={r_gn_euth['beta'][2]:+.4f}+/-{r_gn_euth['se'][2]:.4f} (t={r_gn_euth['t'][2]:.2f}, p={r_gn_euth['p'][2]:.3e}) | alpha(1kg)={r_gn_euth['beta'][1]+6*r_gn_euth['beta'][2]:.4f}")
    assert abs(r_gn_mars["t"][2]) < 0.5
    assert 0.009 < r_mc_terr["beta"][2] < 0.012
    assert 0.010 < r_gn_terr["beta"][2] < 0.013
    assert 0.013 < r_sg_terr["beta"][2] < 0.016
    # Assert terrestrial PGLS local slopes at 1 kg all lie in [0.71, 0.745] (Point 3 slope-mismatch comparison)
    terr_1kg_slopes = [
        float(r["beta"][1] + 6.0 * r["beta"][2])
        for r in (r_mc_terr, r_mc_tT, r_sg_terr, r_sg_tT, r_gn_terr, r_gn_euth)
    ]
    assert min(terr_1kg_slopes) > 0.710 and max(terr_1kg_slopes) < 0.745

    # 6B. Avian PGLS & phylogenetic clade extraction on bird.tre
    bp, bl, bn, bc = parse_newick_file(DATA_DIR / "bird.tre")
    btip_to_node = {nm: idx for idx, nm in enumerate(bn) if nm and len(bc[idx]) == 0}

    def get_anc(u):
        a = []
        while u != -1:
            a.append(u); u = bp[u]
        a.reverse()
        return a

    def get_desc(root_u):
        out = set(); stk = [root_u]
        while stk:
            u = stk.pop()
            if len(bc[u]) == 0:
                out.add(bn[u])
            else:
                stk.extend(bc[u])
        return out

    order_nodes = []
    stk = [0]
    while stk:
        u = stk.pop(); order_nodes.append(u); stk.extend(bc[u])
    tip_cnt = np.zeros(len(bp), dtype=int)
    for u in reversed(order_nodes):
        tip_cnt[u] = 1 if len(bc[u]) == 0 else sum(tip_cnt[v] for v in bc[u])
    pal_root = [v for v in bc[0] if tip_cnt[v] < 200][0]
    pal_clade = get_desc(pal_root)

    h_anc = get_anc(btip_to_node["Phaethornis_hispidus"])
    for sp in ["Ocreatus_underwoodii", "Colibri_thalassinus", "Sephanoides_sephaniodes"]:
        a2 = get_anc(btip_to_node[sp])
        k = 0
        while k < len(h_anc) and k < len(a2) and h_anc[k] == a2[k]:
            k += 1
        h_anc = h_anc[:k]
    troch_clade = get_desc(h_anc[-1])

    fr_rows = datasets["fristoe"]
    pass_set = {r["species"].replace(" ", "_") for r in fr_rows if r["order"].lower() == "passeriformes"}
    nonp_set = {r["species"].replace(" ", "_") for r in fr_rows if r["order"].lower() != "passeriformes"}
    p_cnt = np.zeros(len(bp), dtype=int)
    np_cnt = np.zeros(len(bp), dtype=int)
    for u in reversed(order_nodes):
        if len(bc[u]) == 0:
            if bn[u] in pass_set: p_cnt[u] = 1
            elif bn[u] in nonp_set: np_cnt[u] = 1
        else:
            p_cnt[u] = sum(p_cnt[v] for v in bc[u])
            np_cnt[u] = sum(np_cnt[v] for v in bc[u])
    pass_root = max((u for u in range(len(bp)) if np_cnt[u] == 0 and p_cnt[u] >= 50), key=lambda u: (p_cnt[u], tip_cnt[u]))
    pass_clade = get_desc(pass_root)
    print(f"\nbird.tre monophyletic clades: Passeriformes={len(pass_clade)}, Trochilidae={len(troch_clade)}, Palaeognathae={len(pal_clade)}")
    assert len(pass_clade) == 5966 and len(troch_clade) == 334 and len(pal_clade) == 58

    C_fr = build_vcv(bp, bl, bn, bc, [r["species"].replace(" ", "_") for r in fr_rows])
    xf = np.log10(np.array([float(r["mass_g"]) for r in fr_rows]))
    for lbl, vec in [
        ("BMR", [float(r["bmr_mlo2_h"]) for r in fr_rows]),
        ("Cmin", [float(r["cmin"]) for r in fr_rows]),
        ("Tb-Tlc", [float(r["tb_c"]) - float(r["tlc_c"]) for r in fr_rows]),
    ]:
        yf = np.log10(np.array(vec))
        rl = pagel_pgls(np.column_stack([np.ones(len(xf)), xf]), yf, C_fr)
        rq = pagel_pgls(np.column_stack([np.ones(len(xf)), xf, xf ** 2]), yf, C_fr)
        print(
            f"Fristoe/bird PGLS {lbl:6s} (N=211): lin={rl['beta'][1]:+.4f}+/-{rl['se'][1]:.4f} (lam={rl['lam']:.3f}) | "
            f"b2={rq['beta'][2]:+.4f}+/-{rq['se'][2]:.4f} (t={rq['t'][2]:+.2f}, p={rq['p'][2]:.3e})"
        )
        if lbl == "BMR":
            assert abs(rl["beta"][1] - 0.7098) < 5e-4
            assert abs(rq["t"][2]) < 0.5
        if lbl == "Cmin":
            assert abs(rl["beta"][1] - 0.5102) < 5e-4

    seen = set(); ln_u = []
    for r in datasets["londono"]:
        tip = r["species"].replace(" ", "_")
        if tip in btip_to_node and tip not in seen:
            seen.add(tip)
            cl = "Passeriformes" if tip in pass_clade else ("Palaeognathae" if tip in pal_clade else "Non-Passeriformes")
            ln_u.append((tip, cl, tip in troch_clade, float(r["mass_g"]), float(r["bmr_w"]), r["habitat"], r["source"]))
    C_ln = build_vcv(bp, bl, bn, bc, [d[0] for d in ln_u])
    xl = np.log10(np.array([d[3] for d in ln_u]))
    yl = np.log10(np.array([d[4] for d in ln_u]))
    is_nonp = np.array([d[1] == "Non-Passeriformes" for d in ln_u])
    is_troch = np.array([d[2] for d in ln_u])
    is_lit = np.array([d[6] != "This Study" for d in ln_u])

    rl_lin = pagel_pgls(np.column_stack([np.ones(len(xl)), xl]), yl, C_ln)
    rl_all = pagel_pgls(np.column_stack([np.ones(len(xl)), xl, xl ** 2]), yl, C_ln)
    rl_np = pagel_pgls(np.column_stack([np.ones(is_nonp.sum()), xl[is_nonp], xl[is_nonp] ** 2]), yl[is_nonp], C_ln[np.ix_(is_nonp, is_nonp)])
    mk_npt = is_nonp & (~is_troch)
    rl_npt = pagel_pgls(np.column_stack([np.ones(mk_npt.sum()), xl[mk_npt], xl[mk_npt] ** 2]), yl[mk_npt], C_ln[np.ix_(mk_npt, mk_npt)])
    rl_lit = pagel_pgls(np.column_stack([np.ones(is_lit.sum()), xl[is_lit], xl[is_lit] ** 2]), yl[is_lit], C_ln[np.ix_(is_lit, is_lit)])
    this_rows = [r for r in datasets["londono"] if r["source"] == "This Study"]
    xth = np.log10(np.array([float(r["mass_g"]) for r in this_rows]))
    yth = np.log10(np.array([float(r["bmr_w"]) for r in this_rows]))
    rth_l = ols_fit(np.column_stack([np.ones(len(xth)), xth]), yth)
    rth_q = ols_fit(np.column_stack([np.ones(len(xth)), xth, xth ** 2]), yth)

    print(f"Londono/bird PGLS ALL             (N={rl_all['n']}): lin={rl_lin['beta'][1]:.4f}+/-{rl_lin['se'][1]:.4f} | b2={rl_all['beta'][2]:+.4f}+/-{rl_all['se'][2]:.4f} (t={rl_all['t'][2]:+.2f}, p={rl_all['p'][2]:.3e}, lam={rl_all['lam']:.3f})")
    print(f"Londono/bird PGLS Non-Pass ALL    (N={rl_np['n']}): b2={rl_np['beta'][2]:+.4f}+/-{rl_np['se'][2]:.4f} (t={rl_np['t'][2]:+.2f}, p={rl_np['p'][2]:.3e})")
    print(f"Londono/bird PGLS Non-Pass -Troch (N={rl_npt['n']}): b2={rl_npt['beta'][2]:+.4f}+/-{rl_npt['se'][2]:.4f} (t={rl_npt['t'][2]:+.2f}, p={rl_npt['p'][2]:.3e})")
    print(f"Londono/bird PGLS Excl This Study (N={rl_lit['n']}): b2={rl_lit['beta'][2]:+.4f}+/-{rl_lit['se'][2]:.4f} (t={rl_lit['t'][2]:+.2f}, p={rl_lit['p'][2]:.3e}, lam={rl_lit['lam']:.3f})")
    print(f"Londono OLS  This Study ONLY      (N={len(xth)}): lin={rth_l['beta'][1]:.4f}+/-{rth_l['se'][1]:.4f} | b2={rth_q['beta'][2]:+.4f}+/-{rth_q['se'][2]:.4f} (t={rth_q['t'][2]:+.2f})")
    assert rl_npt["p"][2] > 0.05
    assert rl_lit["p"][2] > 0.05
    assert rth_q["beta"][2] < 0.0


def main():
    t0 = time.time()
    datasets = {
        "mcnab": load_csv("mcnab2008.csv"),
        "sieg": load_csv("sieg2009.csv"),
        "genoud": load_csv("genoud2018.csv"),
        "clarke": load_csv("clarke2010.csv"),
        "londono": load_csv("londono2015.csv"),
        "fristoe": load_csv("fristoe2015.csv"),
    }
    verify_theorem1(datasets["mcnab"])
    verify_theorem2(datasets["mcnab"])
    verify_theorem3()
    verify_empirical_and_fwl(datasets)
    verify_pgls(datasets)
    elapsed = time.time() - t0
    print("\n" + "=" * 88)
    print(f"ALL THEOREMS, BOUNDS, COUNTEREXAMPLES, AND MULTI-DATASET ASSERTIONS PASSED in {elapsed:.2f}s.")
    print("=" * 88)


if __name__ == "__main__":
    main()
